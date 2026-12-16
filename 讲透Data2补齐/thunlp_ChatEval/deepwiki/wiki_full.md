# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/demo_narrow.gif](FastChat/assets/demo_narrow.gif)
- [FastChat/assets/screenshot_cli.png](FastChat/assets/screenshot_cli.png)
- [FastChat/assets/screenshot_gui.png](FastChat/assets/screenshot_gui.png)

</details>



## Purpose and Scope

This page documents FastChat's core capabilities and features. For installation and setup instructions, see [Getting Started](#2). For detailed architecture information, see [Core Architecture](#3). For specific model support details, see [Model Support](#4).

FastChat provides an end-to-end platform for training, serving, and evaluating large language model-based chatbots. The system is built around a distributed serving architecture with multiple user interfaces, evaluation tools, and integration points.

---

## Distributed Model Serving System

FastChat implements a hub-and-spoke architecture where a central controller coordinates multiple model workers across nodes.

### Architecture Components

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["fastchat.serve.cli<br/>CLI Interface"]
        GradioWeb["fastchat.serve.gradio_web_server<br/>Web UI"]
        OpenAIAPI["fastchat.serve.openai_api_server<br/>OpenAI-Compatible API"]
    end
    
    subgraph "Control Plane"
        Controller["fastchat.serve.controller<br/>Worker Registry & Router<br/>Port: 21001"]
    end
    
    subgraph "Data Plane - Workers"
        ModelWorker["fastchat.serve.model_worker<br/>Standard Worker<br/>Port: 31000+"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>vLLM High-Performance Worker"]
        MultiModelWorker["fastchat.serve.multi_model_worker<br/>PEFT Multi-Model Worker"]
    end
    
    CLI --> Controller
    GradioWeb --> Controller
    OpenAIAPI --> Controller
    
    Controller -->|"RPC: generate_stream"| ModelWorker
    Controller -->|"RPC: get_worker_address"| VLLMWorker
    Controller -->|"RPC: list_models"| MultiModelWorker
    
    ModelWorker -.->|"register_worker"| Controller
    VLLMWorker -.->|"send_heart_beat"| Controller
    MultiModelWorker -.->|"worker_info"| Controller
```

**Key Components:**

| Component | File Path | Default Port | Purpose |
|-----------|-----------|--------------|---------|
| Controller | `fastchat/serve/controller.py` | 21001 | Worker registry, load balancing, model routing |
| Model Worker | `fastchat/serve/model_worker.py` | 31000 | Standard model inference worker |
| vLLM Worker | `fastchat/serve/vllm_worker.py` | 31000 | High-performance worker with continuous batching |
| Multi-Model Worker | `fastchat/serve/multi_model_worker.py` | 31000 | Serves multiple PEFT models with shared base |

**Sources:** [FastChat/README.md:4-6](), [FastChat/README.md:179-224]()

---

## OpenAI-Compatible RESTful API

FastChat provides a drop-in replacement for OpenAI's API, enabling seamless integration with existing tools and libraries.

### API Endpoints

```mermaid
graph LR
    subgraph "Client SDKs"
        OpenAIPython["openai-python"]
        LangChain["langchain"]
        CustomClient["curl / HTTP clients"]
    end
    
    subgraph "fastchat.serve.openai_api_server"
        ChatCompletions["/v1/chat/completions"]
        Completions["/v1/completions"]
        Embeddings["/v1/embeddings"]
        Models["/v1/models"]
    end
    
    subgraph "Backend"
        Controller2["Controller<br/>dispatch_worker"]
    end
    
    OpenAIPython --> ChatCompletions
    LangChain --> ChatCompletions
    CustomClient --> Completions
    
    ChatCompletions --> Controller2
    Completions --> Controller2
    Embeddings --> Controller2
    Models --> Controller2
```

### Supported Endpoints

| Endpoint | Method | Purpose | Streaming Support |
|----------|--------|---------|-------------------|
| `/v1/chat/completions` | POST | Multi-turn chat with message history | ✓ (SSE) |
| `/v1/completions` | POST | Single-turn text completion | ✓ (SSE) |
| `/v1/embeddings` | POST | Text embeddings generation | ✗ |
| `/v1/models` | GET | List available models | ✗ |

The API server is compatible with the official `openai-python` library (versions 0.x and 1.x), allowing existing OpenAI code to work with minimal changes by simply changing the `api_base` parameter.

**Sources:** [FastChat/README.md:226-235](), [FastChat/docs/openai_api.md]()

---

## Web User Interfaces

FastChat provides multiple Gradio-based web interfaces for different use cases.

### Interface Types

| Interface | Launch Command | File Path | Features |
|-----------|---------------|-----------|----------|
| Single Model UI | `python3 -m fastchat.serve.gradio_web_server` | `fastchat/serve/gradio_web_server.py` | Basic chat interface, model selection |
| Multi-Model UI | `python3 -m fastchat.serve.gradio_web_server_multi` | `fastchat/serve/gradio_web_server_multi.py` | Multiple tabs, Arena integration |
| CLI Interface | `python3 -m fastchat.serve.cli` | `fastchat/serve/cli.py` | Terminal-based chat, rich text support |

### Gradio Web Server Flow

```mermaid
graph TD
    User["User Browser"]
    
    subgraph "gradio_web_server.py"
        GradioUI["Gradio Interface"]
        HTTPHandler["HTTP Request Handler"]
    end
    
    subgraph "Communication"
        ControllerClient["get_worker_address<br/>list_models"]
        WorkerClient["worker_api_generate_stream"]
    end
    
    User -->|"Submit prompt"| GradioUI
    GradioUI --> HTTPHandler
    HTTPHandler --> ControllerClient
    ControllerClient -->|"Worker address"| WorkerClient
    WorkerClient -->|"Streaming response"| GradioUI
    GradioUI -->|"Display"| User
```

**Key Features:**
- **Rich Text Support**: Optional `--style rich` flag for better Unicode rendering
- **Model Hot-Swapping**: Change models without restarting the server
- **Conversation History**: Maintains multi-turn context
- **External Model Integration**: Supports OpenAI GPT-4, Claude via API

**Sources:** [FastChat/README.md:175-210](), [FastChat/README.md:220-223]()

---

## Evaluation System

FastChat includes comprehensive evaluation tools for assessing chatbot quality through both human and automated methods.

### Chatbot Arena

An anonymous LLM battle platform where users compare model outputs without knowing model identities.

```mermaid
graph TB
    subgraph "Arena Frontend"
        ArenaTab["Chatbot Arena Tab<br/>gradio_web_server_multi.py"]
        VoteUI["Anonymous Voting Interface"]
    end
    
    subgraph "Battle System"
        ModelA["Model A<br/>(Anonymous)"]
        ModelB["Model B<br/>(Anonymous)"]
    end
    
    subgraph "Data Collection"
        BattleLogs["Battle Logs<br/>gs://fastchat_logs"]
        CleanData["clean_battle_data.py"]
    end
    
    subgraph "Analysis"
        ELOCalc["elo_analysis.py<br/>Bradley-Terry Model"]
        Leaderboard["leaderboard_table.csv<br/>ELO Rankings"]
    end
    
    ArenaTab --> ModelA
    ArenaTab --> ModelB
    VoteUI -.->|"User votes"| BattleLogs
    BattleLogs --> CleanData
    CleanData --> ELOCalc
    ELOCalc --> Leaderboard
```

**Arena Features:**
- Anonymous model battles to eliminate bias
- ELO rating system adapted from chess
- Public dataset: 33k+ conversations with human preferences
- Live leaderboard at `arena.lmsys.org`

### MT-bench

Automated multi-turn evaluation using GPT-4 as a judge.

**MT-bench Components:**

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Question Set | `fastchat/llm_judge/data/mt_bench/` | 80 multi-turn questions across 8 categories |
| Judge Prompts | `fastchat/llm_judge/data/judge_prompts.jsonl` | GPT-4 evaluation prompts |
| Gen Answer | `fastchat/llm_judge/gen_model_answer.py` | Generate model responses |
| Gen Judgment | `fastchat/llm_judge/gen_judgment.py` | GPT-4 scoring (1-10 scale) |
| Show Result | `fastchat/llm_judge/show_result.py` | Aggregate and display scores |

**Sources:** [FastChat/README.md:237-242](), [FastChat/README.md:11](), [FastChat/README.md:15-18]()

---

## Model Support

FastChat supports 50+ open-source models through a flexible adapter system.

### Supported Model Families

```mermaid
graph LR
    subgraph "Model Registry"
        ConversationTemplate["Conversation<br/>Template System<br/>fastchat/conversation.py"]
        ModelAdapter["Model Adapter<br/>Registry<br/>fastchat/model/model_adapter.py"]
    end
    
    subgraph "First-Class Models"
        Vicuna["Vicuna v1.5<br/>7B/13B/33B<br/>4K/16K context"]
        LongChat["LongChat v1.5<br/>7B 32K context"]
        FastChatT5["FastChat-T5<br/>3B"]
    end
    
    subgraph "Community Models"
        LLaMA["LLaMA / Llama 2"]
        Alpaca["Alpaca"]
        ChatGLM["ChatGLM"]
        Falcon["Falcon"]
        Others["50+ others"]
    end
    
    ConversationTemplate --> Vicuna
    ConversationTemplate --> LongChat
    ConversationTemplate --> FastChatT5
    
    ModelAdapter --> LLaMA
    ModelAdapter --> Alpaca
    ModelAdapter --> ChatGLM
    ModelAdapter --> Falcon
    ModelAdapter --> Others
```

### Vicuna Models (Official)

| Model | HuggingFace Repo | Context Length | Command |
|-------|------------------|----------------|---------|
| Vicuna-7B v1.5 | `lmsys/vicuna-7b-v1.5` | 4K | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5` |
| Vicuna-7B-16K v1.5 | `lmsys/vicuna-7b-v1.5-16k` | 16K | Requires `transformers>=4.31` |
| Vicuna-13B v1.5 | `lmsys/vicuna-13b-v1.5` | 4K | ~28GB GPU memory |
| Vicuna-13B-16K v1.5 | `lmsys/vicuna-13b-v1.5-16k` | 16K | Requires `transformers>=4.31` |
| Vicuna-33B v1.3 | `lmsys/vicuna-33b-v1.3` | 2K | Older version |

### Hardware Requirements

| Model Size | Standard | 8-bit Quantized | CPU Only |
|------------|----------|-----------------|----------|
| 7B | ~14GB GPU | ~8GB GPU | ~30GB RAM |
| 13B | ~28GB GPU | ~16GB GPU | ~60GB RAM |
| 33B | ~70GB GPU | ~35GB GPU | ~140GB RAM |

**Adding New Models**: See [Adding New Model Support](#4.3) for instructions on implementing custom conversation templates and model adapters.

**Sources:** [FastChat/README.md:61-92](), [FastChat/README.md:100-104](), [FastChat/README.md:106-168]()

---

## Training and Fine-tuning Infrastructure

FastChat provides complete training pipelines for creating custom chatbots.

### Training Methods

```mermaid
graph TD
    subgraph "Data Pipeline"
        RawData["ShareGPT Raw Data<br/>~125K conversations"]
        CleanHTML["clean_sharegpt.py<br/>HTML to Markdown"]
        FilterLang["optional_clean.py<br/>Language filtering"]
        SplitConv["split_long_conversation.py<br/>Segment by length"]
        CleanedData["Cleaned JSON<br/>data/dummy_conversation.json"]
    end
    
    subgraph "Training Methods"
        FSDP["FSDP Full Training<br/>train_mem.py<br/>FastChat-T5"]
        LoRA["LoRA/QLoRA<br/>train_lora.py<br/>Parameter Efficient"]
    end
    
    subgraph "Output"
        FullModel["Full Model Weights<br/>FP16"]
        PEFTAdapters["PEFT Adapters<br/>LoRA weights"]
    end
    
    RawData --> CleanHTML --> FilterLang --> SplitConv --> CleanedData
    CleanedData --> FSDP
    CleanedData --> LoRA
    FSDP --> FullModel
    LoRA --> PEFTAdapters
```

### Training Scripts

| Script | File Path | Method | Hardware Requirement |
|--------|-----------|--------|---------------------|
| Standard FSDP | `fastchat/train/train_mem.py` | Full parameter tuning | 4x A100 40GB |
| xFormers | `fastchat/train/train_xformers.py` | Memory-efficient attention | 4x V100 32GB |
| LoRA | `fastchat/train/train_lora.py` | Low-rank adaptation | Consumer GPUs |

### Hyperparameters (Vicuna-13B)

| Parameter | Value |
|-----------|-------|
| Global Batch Size | 128 |
| Learning Rate | 2e-5 |
| Epochs | 3 |
| Max Length | 2048 |
| Weight Decay | 0 |
| FSDP Strategy | `full_shard auto_wrap` |
| Transformer Layer | `LlamaDecoderLayer` |

**Command Example:**
```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_mem.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 2 \
    --gradient_accumulation_steps 16
```

**Sources:** [FastChat/README.md:244-305](), [FastChat/README.md:255-292]()

---

## Performance Optimizations

FastChat supports multiple optimization strategies for reducing memory usage and improving inference speed.

### vLLM Integration

High-performance serving with continuous batching and PagedAttention.

**Launch Command:**
```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller http://localhost:21001
```

**Features:**
- Continuous batching for improved throughput
- PagedAttention for efficient KV cache management
- Support for multiple GPUs via tensor parallelism
- Significantly faster than standard worker for high-traffic scenarios

### Quantization Support

| Method | File Reference | Bit Width | Speed | Memory Savings |
|--------|---------------|-----------|-------|----------------|
| **GPTQ** | `docs/gptq.md` | 4-bit | Fast | ~75% reduction |
| **AWQ** | `docs/awq.md` | 4-bit | Faster | ~75% reduction, activation-aware |
| **bitsandbytes** | `--load-8bit` flag | 8-bit | Moderate | ~50% reduction |

**8-bit Quantization Example:**
```bash
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-13b-v1.5 \
    --load-8bit
```

Enables Vicuna-13B to run on 16GB GPUs (RTX 3090, RTX 4080, T4, V100).

**CPU Offloading:**
```bash
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-13b-v1.5 \
    --load-8bit \
    --cpu-offloading
```

Offloads weights that don't fit on GPU to CPU memory (Linux only).

### Device-Specific Optimizations

| Device | Flag | Requirements | Use Case |
|--------|------|-------------|----------|
| Mac (Apple Silicon) | `--device mps` | PyTorch >= 2.0 | M1/M2 GPU acceleration |
| Intel XPU | `--device xpu` | Intel Extension for PyTorch | Arc A-Series GPUs |
| AMD ROCm | Standard | ROCm PyTorch build | MI200, RX 6800 XT |
| CPU | `--device cpu` | None | No GPU available |

**Sources:** [FastChat/README.md:155-173](), [FastChat/README.md:135-153](), [FastChat/docs/gptq.md](), [FastChat/docs/awq.md]()

---

## Integration and Deployment

FastChat integrates with popular frameworks and deployment platforms.

### LangChain Integration

FastChat serves as a drop-in replacement for OpenAI in LangChain applications.

**Example:**
```python
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings

# Point to FastChat API server
llm = ChatOpenAI(
    model_name="vicuna-7b-v1.5",
    openai_api_base="http://localhost:8000/v1",
    openai_api_key="EMPTY"
)
```

Supports:
- `ChatOpenAI` for chat models
- `OpenAIEmbeddings` for embeddings
- All LangChain chains, agents, and tools
- RAG (Retrieval-Augmented Generation) pipelines

### Docker Deployment

Multi-container deployment with GPU support.

```mermaid
graph TB
    subgraph "Docker Compose"
        Controller3["controller<br/>Port 21001"]
        Worker["model-worker<br/>Port 31000<br/>GPU access"]
        API["openai-api-server<br/>Port 8000"]
        WebServer["gradio-web-server<br/>Port 7860"]
    end
    
    Worker --> Controller3
    API --> Controller3
    WebServer --> Controller3
```

**Launch:**
```bash
docker-compose up
```

**Configuration:** Container definitions in `docker-compose.yml` with GPU passthrough support via `nvidia-docker`.

### Cloud Deployment

| Platform | Method | File Reference |
|----------|--------|---------------|
| SkyPilot | Managed spot instances | Cost-effective multi-cloud training |
| Kubernetes | Custom manifests | Production-scale serving |
| Cloud VMs | Manual setup | Direct instance deployment |

**Sources:** [FastChat/README.md:234-235](), [FastChat/docs/langchain_integration.md](), [FastChat/README.md:303-304]()

---

## Installation Options

FastChat offers flexible installation methods for different use cases.

### Package Installation

**Method 1: pip install**
```bash
pip3 install "fschat[model_worker,webui]"
```

**Method 2: From source**
```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
pip3 install --upgrade pip
pip3 install -e ".[model_worker,webui]"
```

### Optional Dependencies

| Feature | Installation Flag | Purpose |
|---------|------------------|---------|
| Model Worker | `[model_worker]` | Run inference workers |
| Web UI | `[webui]` | Gradio interfaces |
| Training | `[train]` | Fine-tuning capabilities |
| All | `[model_worker,webui,train]` | Complete installation |

**macOS Requirements:**
```bash
brew install rust cmake
```

Required for building certain dependencies on macOS systems.

**Sources:** [FastChat/README.md:34-59]()

---

## Summary

FastChat provides a comprehensive platform with:

1. **Distributed Serving**: Controller-worker architecture supporting multiple models across nodes
2. **API Compatibility**: OpenAI-compatible endpoints for seamless integration
3. **Multiple Interfaces**: CLI, web UI, and programmatic access
4. **Evaluation Tools**: Chatbot Arena and MT-bench for quality assessment
5. **Broad Model Support**: 50+ models with simple adapter system
6. **Training Pipeline**: Complete data processing and fine-tuning workflows
7. **Performance Options**: vLLM, quantization, and device-specific optimizations
8. **Integration Ready**: LangChain, Docker, and cloud deployment support

The system is designed for both research and production use cases, from local development on consumer hardware to distributed deployment at scale.

**Sources:** [FastChat/README.md:1-6]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FastChat/.gitignore](FastChat/.gitignore)
- [FastChat/.pylintrc](FastChat/.pylintrc)

</details>



This document explains the organization of the FastChat repository, including its directory structure, major modules, and development conventions. Understanding this structure is essential for navigating the codebase, contributing to the project, or integrating FastChat into other systems.

For information about installing and setting up FastChat, see [Installation](#2.1). For details on the distributed serving architecture, see [Core Architecture](#3).

---

## Repository Overview

The FastChat repository is organized as a Python package (`fastchat`) with clearly separated concerns for serving, training, evaluation, and model support. The codebase follows a modular architecture where each major subsystem (serving, evaluation, training) is contained within its own subpackage.

The repository consists of two main organizational units:
- **Core Package** (`fastchat/`): The main Python package containing all serving, training, and evaluation code
- **Supporting Files**: Configuration files, documentation, deployment scripts, and test infrastructure

**Directory Organization Diagram**

```mermaid
graph TB
    subgraph "Repository Root"
        Root["FastChat/"]
    end
    
    subgraph "Core Package"
        FastChat["fastchat/"]
        Serve["fastchat/serve/"]
        Model["fastchat/model/"]
        Train["fastchat/train/"]
        Eval["fastchat/eval/"]
        Data["fastchat/data/"]
        Protocol["fastchat/protocol/"]
    end
    
    subgraph "Serving Infrastructure"
        Controller["controller.py<br/>Worker Registry"]
        ModelWorker["model_worker.py<br/>Standard Worker"]
        VLLMWorker["vllm_worker.py<br/>High-Performance Worker"]
        MultiWorker["multi_model_worker.py<br/>PEFT Worker"]
        APIServer["openai_api_server.py<br/>RESTful API"]
        CLI["cli.py<br/>Command-Line Interface"]
        Gradio["gradio_web_server.py<br/>Web UI"]
    end
    
    subgraph "Model Support"
        ModelAdapter["model_adapter.py<br/>Model Loading"]
        Conversation["conversation.py<br/>Prompt Templates"]
        Compression["compression.py<br/>Quantization"]
    end
    
    subgraph "Evaluation System"
        MTBench["mt_bench/<br/>Automated Evaluation"]
        Arena["arena/<br/>Battle Platform"]
        ELO["elo_rating.py<br/>Rankings"]
    end
    
    subgraph "Training Pipeline"
        TrainScript["train.py<br/>Fine-tuning Entry"]
        TrainLora["train_lora.py<br/>LoRA Training"]
        TrainFLAN["train_flant5.py<br/>T5 Training"]
    end
    
    subgraph "Configuration"
        Pylintrc[".pylintrc<br/>Code Standards"]
        Gitignore[".gitignore<br/>Ignored Files"]
        Setup["setup.py<br/>Package Definition"]
    end
    
    Root --> FastChat
    FastChat --> Serve
    FastChat --> Model
    FastChat --> Train
    FastChat --> Eval
    FastChat --> Data
    FastChat --> Protocol
    
    Serve --> Controller
    Serve --> ModelWorker
    Serve --> VLLMWorker
    Serve --> MultiWorker
    Serve --> APIServer
    Serve --> CLI
    Serve --> Gradio
    
    Model --> ModelAdapter
    Model --> Conversation
    Model --> Compression
    
    Eval --> MTBench
    Eval --> Arena
    Eval --> ELO
    
    Train --> TrainScript
    Train --> TrainLora
    Train --> TrainFLAN
    
    Root --> Pylintrc
    Root --> Gitignore
    Root --> Setup
```

Sources: [FastChat/.gitignore](), [FastChat/.pylintrc]()

---

## Core Package Structure

The `fastchat` package is divided into six primary subpackages, each serving a distinct functional area:

| Subpackage | Purpose | Key Components |
|------------|---------|----------------|
| `fastchat.serve` | Distributed serving infrastructure | Controller, workers, API server, web UI |
| `fastchat.model` | Model loading and adaptation | Model adapters, conversation templates, quantization |
| `fastchat.train` | Fine-tuning and training | Training scripts, data processing, optimizer configs |
| `fastchat.eval` | Evaluation frameworks | MT-bench, Chatbot Arena, ELO calculation |
| `fastchat.data` | Data preprocessing | HTML cleaning, conversation splitting, filtering |
| `fastchat.protocol` | Communication protocols | API request/response schemas, worker messages |

---

## Serving Infrastructure (`fastchat.serve`)

The serving subsystem implements the distributed architecture for hosting and routing requests to language models. This is the most frequently used part of the codebase for production deployments.

**Serving Module Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["cli.py<br/>Interactive CLI"]
        GradioWeb["gradio_web_server.py<br/>Web Interface Port 7860"]
        GradioMulti["gradio_web_server_multi.py<br/>Arena Interface"]
        APIServer["openai_api_server.py<br/>RESTful API Port 8000"]
    end
    
    subgraph "Control Plane"
        Controller["controller.py<br/>worker registry<br/>dispatch_method<br/>Port 21001"]
    end
    
    subgraph "Data Plane Workers"
        ModelWorker["model_worker.py<br/>ModelWorker class<br/>generate_stream_gate<br/>Port 31000+"]
        VLLMWorker["vllm_worker.py<br/>VLLMWorker class<br/>AsyncLLMEngine<br/>Port 31000+"]
        MultiModelWorker["multi_model_worker.py<br/>BaseMultiModelWorker<br/>LoRA adapters<br/>Port 31000+"]
    end
    
    subgraph "Inference Backends"
        HFInference["Hugging Face<br/>AutoModelForCausalLM<br/>generate"]
        VLLMEngine["vLLM Engine<br/>AsyncLLMEngine<br/>continuous batching"]
        PEFTBackend["PEFT Backend<br/>PeftModel<br/>adapter switching"]
    end
    
    CLI --> Controller
    GradioWeb --> Controller
    GradioMulti --> Controller
    APIServer --> Controller
    
    Controller -->|"RPC register_worker<br/>get_worker_address"| ModelWorker
    Controller -->|"RPC"| VLLMWorker
    Controller -->|"RPC"| MultiModelWorker
    
    ModelWorker --> HFInference
    VLLMWorker --> VLLMEngine
    MultiModelWorker --> PEFTBackend
```

### Key Serving Modules

**Controller** [`fastchat/serve/controller.py`]()
- Implements `Controller` class with worker registry
- Manages worker heartbeats and health checks
- Routes requests using `dispatch_method` (shortest_queue, lottery)
- Listens on port 21001 (default)

**Model Worker** [`fastchat/serve/model_worker.py`]()
- Implements `ModelWorker` class for standard serving
- Uses Hugging Face `transformers` for inference
- Method `generate_stream_gate` handles streaming generation
- Registers with controller via RPC

**vLLM Worker** [`fastchat/serve/vllm_worker.py`]()
- Implements `VLLMWorker` class for high-performance serving
- Wraps `vllm.AsyncLLMEngine` for continuous batching
- Optimized for throughput via PagedAttention
- Compatible with same controller interface

**Multi-Model Worker** [`fastchat/serve/multi_model_worker.py`]()
- Implements `BaseMultiModelWorker` for PEFT adapter serving
- Efficient memory usage through shared base weights
- Dynamic adapter loading and unloading
- Supports LoRA, QLoRA, and other PEFT methods

**OpenAI API Server** [`fastchat/serve/openai_api_server.py`]()
- Provides OpenAI-compatible endpoints:
  - `/v1/chat/completions`
  - `/v1/completions`
  - `/v1/embeddings`
  - `/v1/models`
- Translates OpenAI request format to FastChat protocol
- Enables drop-in replacement for OpenAI API

Sources: [FastChat/.gitignore:9-11](), [FastChat/.pylintrc:11]()

---

## Model Support (`fastchat.model`)

The model subsystem handles loading models, applying conversation templates, and managing model-specific configurations.

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `model_adapter.py` | Model loading and inference configuration | `BaseModelAdapter`, `load_model`, adapter registry |
| `conversation.py` | Prompt template management | `Conversation`, template definitions (Vicuna, Alpaca, etc.) |
| `compression.py` | Quantization support | GPTQ, AWQ integration |
| `model_registry.py` | Model metadata and paths | Model name mapping, HuggingFace paths |

**Model Adapter Pattern**

The adapter pattern allows FastChat to support 50+ models through a unified interface. Each model type has a corresponding adapter class that handles:
- Tokenizer loading
- Model weight loading
- Generation parameter defaults
- Context length limits

Sources: [FastChat/.gitignore]()

---

## Training Infrastructure (`fastchat.train`)

Training modules support fine-tuning language models using various techniques:

| Module | Training Method | Key Features |
|--------|----------------|--------------|
| `train.py` | Full parameter fine-tuning | FSDP, DeepSpeed ZeRO integration |
| `train_lora.py` | LoRA/QLoRA fine-tuning | Parameter-efficient, 4/8-bit quantization |
| `train_flant5.py` | T5-specific training | Encoder-decoder architecture |
| `llama_flash_attn_monkey_patch.py` | Flash Attention optimization | Memory-efficient attention |

**Training Configuration Files**

The repository includes DeepSpeed configuration templates:
- [`playground/deepspeed_config_s2.json`]() - DeepSpeed Stage 2 config
- [`playground/deepspeed_config_s3.json`]() - DeepSpeed Stage 3 config (ZeRO optimizer)

These files are explicitly tracked in version control [FastChat/.gitignore:12-13](), indicating their importance for reproducible training.

Sources: [FastChat/.gitignore:12-13]()

---

## Evaluation System (`fastchat.eval`)

The evaluation subsystem implements automated benchmarking and the Chatbot Arena crowdsourced evaluation platform.

**Evaluation Architecture**

```mermaid
graph LR
    subgraph "Automated Evaluation"
        MTBench["mt_bench/<br/>gen_model_answer.py<br/>gen_judgment.py<br/>show_result.py"]
        Questions["question.jsonl<br/>Multi-turn prompts<br/>80 questions"]
        Judgments["GPT-4 as judge<br/>ratings 1-10"]
    end
    
    subgraph "Human Evaluation"
        Arena["arena/<br/>elo_analysis.py<br/>clean_battle_data.py"]
        BattleLogs["Battle logs<br/>user votes<br/>gs://fastchat_logs"]
        ELOCalc["elo_rating.py<br/>Bradley-Terry model<br/>rankings"]
    end
    
    subgraph "Results"
        Results["Results files<br/>elo_results_*.pkl<br/>leaderboard_table.csv"]
    end
    
    MTBench --> Questions
    Questions --> Judgments
    Judgments --> Results
    
    Arena --> BattleLogs
    BattleLogs --> ELOCalc
    ELOCalc --> Results
```

**Key Evaluation Components**

- **MT-bench**: Automated multi-turn conversation evaluation using GPT-4 as judge
- **Chatbot Arena**: Anonymous pairwise battles with crowdsourced voting
- **ELO Analysis**: Statistical ranking system adapted from chess ratings
- **Battle Logs**: Stored in Google Cloud Storage, processed via data cleaning pipelines

Sources: [FastChat/.gitignore:26-28]()

---

## Data Processing (`fastchat.data`)

Data preprocessing tools for cleaning training datasets:

| Module | Purpose | Processing Steps |
|--------|---------|------------------|
| `clean_sharegpt.py` | ShareGPT data cleaning | HTML→Markdown, invalid entry removal |
| `optional_clean.py` | Language filtering | Non-English conversation removal |
| `split_long_conversation.py` | Conversation segmentation | Split conversations exceeding token limits |

Output format: JSON/JSONL files suitable for training, with conversations in turn-based structure.

Sources: [FastChat/.gitignore:11]()

---

## Protocol Definitions (`fastchat.protocol`)

Structured API contracts for inter-component communication:

- **API Schemas**: Pydantic models for request/response validation
- **Worker Messages**: RPC message definitions for controller↔worker communication
- **OpenAI Compatibility**: Schema definitions matching OpenAI API format

---

## Development Conventions

### Code Style Standards

The project enforces Google Python style guide through Pylint configuration [FastChat/.pylintrc:1-7]():

| Standard | Value | Location |
|----------|-------|----------|
| Line Length | 100 characters | [FastChat/.pylintrc:270]() |
| Indentation | 4 spaces | [FastChat/.pylintrc:296]() |
| String Quotes | Single quotes (`'`) | [FastChat/.pylintrc:447]() |
| Docstring Quotes | Double quotes (`"`) | [FastChat/.pylintrc:449]() |
| Function Naming | snake_case | [FastChat/.pylintrc:201]() |
| Class Naming | PascalCase | [FastChat/.pylintrc:222]() |

### Ignored Patterns

Development artifacts excluded from version control [FastChat/.gitignore]():

**Python Artifacts**
- Bytecode: `__pycache__/`, `*.pyc`
- Packaging: `*.egg-info`, `dist/`, `build/`
- Virtual environments: `.venv`, `venv/`

**Experiment Artifacts**
- Training checkpoints: `checkpoints_flant5_3b/` [FastChat/.gitignore:23]()
- Experiment tracking: `wandb/` [FastChat/.gitignore:21]()
- Output files: `output/` [FastChat/.gitignore:22]()

**Data Files**
- Logs: `*.log`, `*.log.*` [FastChat/.gitignore:9-10]()
- Results: `*.pkl`, `*.csv` [FastChat/.gitignore:26-27]()
- JSON data: `*.json` (with specific exceptions for DeepSpeed configs) [FastChat/.gitignore:11-13]()

### Pylint Configuration

The project uses a customized Pylint configuration based on Google's style guide [FastChat/.pylintrc:1-7](). Key configurations:

**Ignored Directories** [FastChat/.pylintrc:11]()
```
third_party, ray_patches, providers
```

**Parallel Execution** [FastChat/.pylintrc:25]()
```
jobs=4
```

**Disabled Checks** [FastChat/.pylintrc:53-150]()
The configuration disables many checks for pragmatic development, including:
- `too-many-arguments`, `too-many-locals` - Common in ML code
- `import-error`, `no-member` - Frequent false positives with dynamic imports
- `missing-function-docstring` - Allows concise utility functions

Sources: [FastChat/.pylintrc:1-450](), [FastChat/.gitignore:1-32]()

---

## Build and Distribution

### Package Structure

FastChat is distributed as a Python package via PyPI and supports multiple installation configurations:

- **Standard Install**: Core serving functionality
- **Model Training**: Additional dependencies for fine-tuning (DeepSpeed, Flash Attention)
- **WebUI**: Gradio dependencies for web interface
- **Evaluation**: MT-bench and Arena dependencies

### Docker Support

The repository provides Docker configurations for containerized deployment, with images supporting:
- GPU acceleration (NVIDIA CUDA)
- Multi-container orchestration (docker-compose)
- Distributed worker deployment across nodes

**Excluded from Version Control** [FastChat/.gitignore:167]()
```
frontend
```
This suggests the Gradio web UI assets are built separately or served dynamically.

Sources: [FastChat/.gitignore:167](), [.gitignore:13-15]()

---

## Summary Table: Key Directories

| Directory | Purpose | Primary Use Case | Key Files |
|-----------|---------|------------------|-----------|
| `fastchat/serve/` | Production serving | Model deployment | `controller.py`, `model_worker.py`, `openai_api_server.py` |
| `fastchat/model/` | Model support | Adding new models | `model_adapter.py`, `conversation.py` |
| `fastchat/train/` | Model fine-tuning | Training workflows | `train.py`, `train_lora.py` |
| `fastchat/eval/` | Evaluation | Benchmarking | `mt_bench/`, `arena/`, `elo_rating.py` |
| `fastchat/data/` | Data preprocessing | Training data prep | `clean_sharegpt.py`, `split_long_conversation.py` |
| `playground/` | Example configs | Quick start | `deepspeed_config_s2.json` |

This modular structure allows developers to:
- Use only serving components without training dependencies
- Extend model support without modifying serving logic
- Deploy evaluation systems independently
- Contribute to specific subsystems without understanding the entire codebase

Sources: [FastChat/.gitignore](), [FastChat/.pylintrc]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docker/Dockerfile](FastChat/docker/Dockerfile)
- [FastChat/docker/docker-compose.yml](FastChat/docker/docker-compose.yml)

</details>



This page provides an overview of how to install FastChat and start using it for the first time. It covers the basic workflow for getting a language model up and running, either via command-line interface (CLI) or web interface. For detailed installation steps, see [Installation](#2.1). For hands-on tutorials, see [Quick Start - CLI](#2.2) and [Quick Start - Web UI](#2.3).

## Prerequisites and System Requirements

FastChat requires Python 3.8 or later and can run on various hardware configurations:

| Hardware Configuration | Minimum Memory | Recommended For | Notes |
|------------------------|----------------|-----------------|-------|
| Single GPU (CUDA) | 14GB VRAM | Vicuna-7B full precision | 28GB for Vicuna-13B |
| Single GPU (8-bit) | 8GB VRAM | Vicuna-7B quantized | Uses `--load-8bit` flag |
| Multiple GPUs | Varies | Large models, higher throughput | Model parallelism via `--num-gpus` |
| CPU Only | 30GB RAM | Vicuna-7B (slow) | 60GB for Vicuna-13B |
| Apple Silicon (MPS) | 32GB unified memory | Vicuna-7B on Mac | 1-2 words/second |
| Intel XPU | 16GB VRAM | Arc A770 GPUs | Requires Intel Extension for PyTorch |

Sources: [FastChat/README.md:106-153]()

## Deployment Modes Overview

FastChat supports three primary deployment modes, each suited for different use cases:

```mermaid
graph TB
    subgraph "Mode 1: CLI Direct Inference"
        CLI["fastchat.serve.cli"]
        CLIModel["Model Loaded<br/>Directly in Process"]
        CLIUser["Interactive Terminal<br/>Session"]
        
        CLIUser -->|"python3 -m fastchat.serve.cli"| CLI
        CLI -->|loads| CLIModel
    end
    
    subgraph "Mode 2: Web UI (Distributed)"
        WebUser["Web Browser<br/>User Interface"]
        Gradio["fastchat.serve.gradio_web_server"]
        Controller["fastchat.serve.controller<br/>Port 21001"]
        Worker["fastchat.serve.model_worker<br/>Port 31000+"]
        ModelDist["Model Loaded<br/>on Worker"]
        
        WebUser -->|HTTP| Gradio
        Gradio -->|"HTTP API"| Controller
        Controller -->|"Worker RPC"| Worker
        Worker -->|loads| ModelDist
    end
    
    subgraph "Mode 3: OpenAI-Compatible API"
        APIClient["OpenAI SDK<br/>or cURL"]
        OpenAIAPI["fastchat.serve.openai_api_server<br/>Port 8000"]
        ControllerAPI["fastchat.serve.controller<br/>Port 21001"]
        WorkerAPI["fastchat.serve.model_worker<br/>Port 31000+"]
        ModelAPI["Model Loaded<br/>on Worker"]
        
        APIClient -->|"/v1/chat/completions"| OpenAIAPI
        OpenAIAPI -->|"HTTP API"| ControllerAPI
        ControllerAPI -->|"Worker RPC"| WorkerAPI
        WorkerAPI -->|loads| ModelAPI
    end
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Controller fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ControllerAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Deployment Mode Comparison**

| Mode | Components Required | Best For | Complexity |
|------|---------------------|----------|------------|
| CLI | `fastchat.serve.cli` | Quick testing, local experimentation | Low |
| Web UI | `controller` + `model_worker` + `gradio_web_server` | Interactive use, demos, multiple users | Medium |
| OpenAI API | `controller` + `model_worker` + `openai_api_server` | Integration with existing tools, production | Medium |

Sources: [FastChat/README.md:94-112](), [FastChat/README.md:175-224]()

## Installation Methods

FastChat can be installed via pip or from source. The installation includes optional extras for different components:

**Installation via pip:**
```bash
pip3 install "fschat[model_worker,webui]"
```

**Installation from source:**
```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
pip3 install --upgrade pip
pip3 install -e ".[model_worker,webui]"
```

The extras `[model_worker,webui]` install dependencies for:
- `model_worker`: Dependencies for running model workers (tokenizers, model loading)
- `webui`: Gradio and related UI dependencies

For training models, use `[train]` instead. For detailed installation instructions including platform-specific requirements, see [Installation](#2.1).

Sources: [FastChat/README.md:34-59]()

## Quick Start Workflow

The following diagram illustrates the typical workflow for getting started with FastChat:

```mermaid
flowchart TD
    Start["Start: Choose Deployment Mode"]
    
    Start --> Decision{"Deployment Mode?"}
    
    Decision -->|CLI| InstallCLI["Install FastChat<br/>pip3 install fschat"]
    Decision -->|"Web UI / API"| InstallFull["Install FastChat<br/>pip3 install 'fschat[model_worker,webui]'"]
    
    InstallCLI --> RunCLI["Run CLI Command<br/>python3 -m fastchat.serve.cli<br/>--model-path MODEL_PATH"]
    
    InstallFull --> LaunchController["Step 1: Launch Controller<br/>python3 -m fastchat.serve.controller"]
    LaunchController --> LaunchWorker["Step 2: Launch Worker<br/>python3 -m fastchat.serve.model_worker<br/>--model-path MODEL_PATH"]
    LaunchWorker --> TestWorker["Step 3: Test Connection<br/>python3 -m fastchat.serve.test_message"]
    
    TestWorker --> ServerChoice{"Server Type?"}
    ServerChoice -->|"Web UI"| LaunchGradio["Launch Gradio Server<br/>python3 -m fastchat.serve.gradio_web_server"]
    ServerChoice -->|API| LaunchAPI["Launch OpenAI API Server<br/>python3 -m fastchat.serve.openai_api_server"]
    
    RunCLI --> UseCLI["Interact via Terminal"]
    LaunchGradio --> UseWeb["Open Browser to localhost:7860"]
    LaunchAPI --> UseAPI["Send requests to localhost:8000/v1/*"]
    
    UseCLI --> End["Ready to Use"]
    UseWeb --> End
    UseAPI --> End
```

Sources: [FastChat/README.md:94-112](), [FastChat/README.md:175-209](), [FastChat/README.md:225-229]()

## Component Architecture

When running FastChat in distributed mode (Web UI or API), three core components work together:

```mermaid
graph LR
    subgraph "Entry Points"
        CLI_Entry["python3 -m fastchat.serve.cli"]
        Controller_Entry["python3 -m fastchat.serve.controller"]
        Worker_Entry["python3 -m fastchat.serve.model_worker"]
        Gradio_Entry["python3 -m fastchat.serve.gradio_web_server"]
        API_Entry["python3 -m fastchat.serve.openai_api_server"]
    end
    
    subgraph "Core Modules"
        ControllerModule["fastchat/serve/controller.py<br/>Worker Registry<br/>Load Balancing"]
        WorkerModule["fastchat/serve/model_worker.py<br/>Model Loading<br/>Inference Execution"]
        GradioModule["fastchat/serve/gradio_web_server.py<br/>Web Interface<br/>Chat UI"]
        APIModule["fastchat/serve/openai_api_server.py<br/>RESTful Endpoints<br/>OpenAI Compatibility"]
    end
    
    subgraph "Network Communication"
        Port21001["Controller<br/>Port 21001<br/>HTTP API"]
        Port31000["Worker<br/>Port 31000+<br/>Worker API"]
        Port7860["Gradio<br/>Port 7860<br/>Web UI"]
        Port8000["OpenAI API<br/>Port 8000<br/>REST API"]
    end
    
    Controller_Entry --> ControllerModule
    Worker_Entry --> WorkerModule
    Gradio_Entry --> GradioModule
    API_Entry --> APIModule
    
    ControllerModule --> Port21001
    WorkerModule --> Port31000
    GradioModule --> Port7860
    APIModule --> Port8000
    
    GradioModule -.->|"HTTP requests"| Port21001
    APIModule -.->|"HTTP requests"| Port21001
    Port21001 -.->|"Worker RPC"| Port31000
```

**Component Responsibilities:**

| Component | Module Path | Default Port | Role |
|-----------|-------------|--------------|------|
| Controller | `fastchat.serve.controller` | 21001 | Worker registry, request routing, load balancing |
| Model Worker | `fastchat.serve.model_worker` | 31000+ | Model loading, inference execution, GPU management |
| Gradio Server | `fastchat.serve.gradio_web_server` | 7860 | Web UI for interactive chat |
| OpenAI API Server | `fastchat.serve.openai_api_server` | 8000 | RESTful API endpoints (`/v1/chat/completions`, etc.) |

Sources: [FastChat/README.md:179-209](), [FastChat/docker/docker-compose.yml:4-34]()

## Docker Deployment Option

FastChat can be deployed using Docker Compose, which automatically orchestrates all components:

```mermaid
graph TB
    subgraph "Docker Compose Services"
        DCFile["docker-compose.yml<br/>Service Definitions"]
        
        subgraph "Container: fastchat-controller"
            CtrlContainer["Image: fastchat:latest<br/>Entrypoint: fastchat.serve.controller<br/>Port: 21001:21001"]
        end
        
        subgraph "Container: fastchat-model-worker"
            WorkerContainer["Image: fastchat:latest<br/>Entrypoint: fastchat.serve.model_worker<br/>GPU: nvidia, count=1<br/>Volume: huggingface cache"]
        end
        
        subgraph "Container: fastchat-api-server"
            APIContainer["Image: fastchat:latest<br/>Entrypoint: fastchat.serve.openai_api_server<br/>Port: 8000:8000"]
        end
    end
    
    DCFile -->|defines| CtrlContainer
    DCFile -->|defines| WorkerContainer
    DCFile -->|defines| APIContainer
    
    WorkerContainer -.->|"--controller-address"| CtrlContainer
    APIContainer -.->|"--controller-address"| CtrlContainer
```

The Docker setup defined in [FastChat/docker/docker-compose.yml:1-37]() automatically configures:
- Network connectivity between services
- GPU allocation for the model worker
- Volume mounting for Hugging Face model cache
- Environment variable configuration (e.g., `FASTCHAT_WORKER_MODEL_PATH`)

To use Docker deployment:
```bash
cd docker
docker-compose up
```

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docker/Dockerfile:1-6]()

## Model Auto-Download

FastChat automatically downloads model weights from Hugging Face Hub when you specify a model path. For example:

```bash
# Automatically downloads lmsys/vicuna-7b-v1.5 from Hugging Face
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

**Common Model Paths:**

| Model | Size | HuggingFace Path | Context Length |
|-------|------|------------------|----------------|
| Vicuna v1.5 | 7B | `lmsys/vicuna-7b-v1.5` | 4K |
| Vicuna v1.5 | 7B | `lmsys/vicuna-7b-v1.5-16k` | 16K |
| Vicuna v1.5 | 13B | `lmsys/vicuna-13b-v1.5` | 4K |
| Vicuna v1.5 | 13B | `lmsys/vicuna-13b-v1.5-16k` | 16K |
| LongChat v1.5 | 7B | `lmsys/longchat-7b-32k-v1.5` | 32K |
| FastChat-T5 | 3B | `lmsys/fastchat-t5-3b-v1.0` | N/A |

You can also use local paths if you've already downloaded model weights:
```bash
python3 -m fastchat.serve.cli --model-path /path/to/local/model
```

Sources: [FastChat/README.md:62-93]()

## Memory and Performance Considerations

FastChat provides several options to reduce memory usage when GPU memory is limited:

**8-bit Quantization:**
```bash
# Reduces memory by ~50% with slight quality degradation
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit
```

**CPU Offloading:**
```bash
# Offload weights that don't fit on GPU to CPU memory (Linux only)
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit --cpu-offloading
```

**Multi-GPU Parallelism:**
```bash
# Aggregate memory from multiple GPUs
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2
```

**GPU Memory Limits:**
```bash
# Control per-GPU memory allocation for better balance
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2 --max-gpu-memory 8GiB
```

For additional performance optimizations including GPTQ 4-bit quantization, AWQ quantization, and vLLM integration, see the relevant documentation sections.

Sources: [FastChat/README.md:106-173]()

## Next Steps

After completing the basic setup, you can:

1. **For CLI usage**: See [Quick Start - CLI](#2.2) for detailed command-line options and hardware-specific configurations
2. **For Web UI**: See [Quick Start - Web UI](#2.3) for launching the Gradio interface and serving multiple models
3. **For API integration**: See [OpenAI-Compatible API Server](#3.3) for RESTful API usage
4. **For model support**: See [Model Support](#4) to learn about all supported models and how to add new ones
5. **For training**: See [Training & Fine-tuning](#5) to fine-tune your own models
6. **For evaluation**: See [Chatbot Arena & Evaluation](#6) to evaluate model performance

Sources: [FastChat/README.md:24-32]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/pypi.md](FastChat/docs/commands/pypi.md)

</details>



This document provides detailed instructions for installing FastChat on your system. It covers both standard pip installation and installation from source, along with platform-specific requirements and optional dependencies.

For instructions on running your first model after installation, see [Quick Start - CLI](#2.2) and [Quick Start - Web UI](#2.3). For training-specific setup, see [Training Configuration](#5.4). For development environment setup, see [Development Setup](#10.1).

## Overview

FastChat can be installed via pip from PyPI or from source. The package uses optional dependency groups to allow users to install only the components they need, minimizing the installation footprint for specific use cases.

**Sources:** [FastChat/README.md:34-59]()

## Prerequisites

Before installing FastChat, ensure your system meets the following requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Python | 3.8+ | Python 3.9+ recommended |
| pip | 21.3+ | Required for PEP 660 support (editable installs) |
| Operating System | Linux, macOS, Windows | Some features (e.g., `--cpu-offloading`) are Linux-only |
| CUDA (for GPU) | 11.0+ | Optional, for NVIDIA GPU acceleration |
| PyTorch | 2.0+ | Installed automatically; 2.0+ required for Metal backend |

### Platform-Specific Prerequisites

#### macOS
For installation from source on macOS, Rust and CMake are required:
```bash
brew install rust cmake
```

#### Linux with CPU Offloading
The `--cpu-offloading` feature requires the `bitsandbytes` package, which is only available on Linux operating systems.

#### AMD ROCm GPUs
For AMD GPU users, install ROCm and the ROCm version of PyTorch before installing FastChat. See the [PyTorch ROCm installation guide](https://pytorch.org/get-started/locally/).

#### Intel XPU (Arc/Data Center GPUs)
Install the Intel Extension for PyTorch and set up the OneAPI environment variables:
```bash
source /opt/intel/oneapi/setvars.sh
```

**Sources:** [FastChat/README.md:50-53](), [FastChat/README.md:144-153](), [FastChat/README.md:166-173]()

## Installation Methods

### Installation Method Decision Flow

```mermaid
flowchart TD
    Start["Installation Decision"] --> UseCase{"Use Case?"}
    
    UseCase -->|"Just Inference"| BasicPip["pip install fschat"]
    UseCase -->|"Serving & Web UI"| FullPip["pip install 'fschat[model_worker,webui]'"]
    UseCase -->|"Training"| TrainPip["pip install 'fschat[train]'"]
    UseCase -->|"Development/Contributing"| Source["Install from Source"]
    
    BasicPip --> Verify["Verify Installation"]
    FullPip --> Verify
    TrainPip --> Verify
    
    Source --> Clone["git clone github.com/lm-sys/FastChat"]
    Clone --> PlatformCheck{"Platform?"}
    
    PlatformCheck -->|"macOS"| Brew["brew install rust cmake"]
    PlatformCheck -->|"Linux/Windows"| UpgradePip["pip3 install --upgrade pip"]
    
    Brew --> EditableInstall["pip3 install -e '.[extras]'"]
    UpgradePip --> EditableInstall
    
    EditableInstall --> Verify
    
    Verify --> Done["Installation Complete"]
    
    style FullPip fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Source fill:#f0e1ff,stroke:#333,stroke-width:2px
    style Verify fill:#d4edda,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/README.md:34-59]()

### Method 1: Install with pip (Recommended for Users)

The simplest installation method uses pip to install FastChat from PyPI:

```bash
pip3 install "fschat[model_worker,webui]"
```

This command installs FastChat with the most commonly used optional dependencies:
- `model_worker`: Dependencies for running model workers
- `webui`: Dependencies for the Gradio web interface

**When to use:** For most users who want to serve models and use the web UI. This is the recommended installation for production deployments.

**Sources:** [FastChat/README.md:36-40]()

### Method 2: Install from Source (Recommended for Development)

Installing from source is necessary for development, testing unreleased features, or making modifications to the codebase.

#### Step 1: Clone the Repository

```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
```

#### Step 2: Platform-Specific Setup

On macOS, install Rust and CMake build dependencies:
```bash
brew install rust cmake
```

On Linux/Windows, ensure pip is up-to-date:
```bash
pip3 install --upgrade pip  # enable PEP 660 support
```

#### Step 3: Install in Editable Mode

```bash
pip3 install -e ".[model_worker,webui]"
```

The `-e` flag installs the package in "editable" mode, meaning changes to the source code are immediately reflected without reinstalling.

**When to use:** For contributors, developers adding new features, or users who need unreleased functionality.

**Sources:** [FastChat/README.md:42-59]()

## Optional Dependency Groups

FastChat uses setuptools extras to organize optional dependencies. You can mix and match these groups based on your needs:

```mermaid
graph TB
    Base["fschat<br/>(Core Package)"]
    
    Base --> MW["model_worker<br/>Model Serving"]
    Base --> Web["webui<br/>Gradio Interface"]
    Base --> Train["train<br/>Fine-tuning"]
    Base --> Dev["dev<br/>Development Tools"]
    
    MW --> MWDeps["uvicorn<br/>requests<br/>httpx"]
    Web --> WebDeps["gradio<br/>sse-starlette"]
    Train --> TrainDeps["deepspeed<br/>flash-attn<br/>wandb"]
    Dev --> DevDeps["black<br/>pylint<br/>pytest"]
    
    Combined["Combined Install<br/>'fschat[model_worker,webui,train]'"]
    MW -.-> Combined
    Web -.-> Combined
    Train -.-> Combined
    
    style Base fill:#e1f5ff,stroke:#333,stroke-width:3px
    style Combined fill:#fff3cd,stroke:#333,stroke-width:2px
```

### Available Extras

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `model_worker` | Run model workers for serving | `uvicorn`, `fastapi`, `requests` |
| `webui` | Gradio web interface | `gradio`, `sse-starlette` |
| `train` | Fine-tuning and training | `deepspeed`, `flash-attn`, `wandb` |
| `dev` | Development and testing tools | `black`, `pylint`, `pytest` |

### Installation Examples

**Minimal installation (CLI inference only):**
```bash
pip3 install fschat
```

**Serving with web UI (most common):**
```bash
pip3 install "fschat[model_worker,webui]"
```

**Training models:**
```bash
pip3 install "fschat[train]"
```

**Development environment:**
```bash
pip3 install -e ".[model_worker,webui,train,dev]"
```

**Sources:** [FastChat/README.md:36-59](), [FastChat/README.md:261-263]()

## Verifying Installation

After installation, verify that FastChat is correctly installed by checking the version and testing basic functionality:

### Check Installation

```bash
python3 -c "import fastchat; print(fastchat.__version__)"
```

### Test CLI Access

```bash
python3 -m fastchat.serve.cli --help
```

This should display the help message for the CLI interface without errors.

### Test Model Worker

```bash
python3 -m fastchat.serve.model_worker --help
```

This verifies that the model worker dependencies are correctly installed.

### Test Gradio Web Server

```bash
python3 -m fastchat.serve.gradio_web_server --help
```

This confirms that Gradio and web UI dependencies are available.

**Sources:** [FastChat/README.md:94-224]()

## Special Installation Scenarios

### Quantization Support

FastChat supports multiple quantization methods for memory-efficient inference. These require additional setup:

#### GPTQ 4-bit Quantization
```bash
pip3 install auto-gptq
```
For detailed GPTQ setup, see [GPTQ 4-bit Quantization](#4.4.1).

#### AWQ 4-bit Quantization
```bash
pip3 install autoawq
```
For detailed AWQ setup, see [AWQ 4-bit Quantization](#4.4.2).

**Sources:** [FastChat/README.md:171-172]()

### vLLM High-Performance Serving

For high-throughput serving with vLLM workers:
```bash
pip3 install vllm
```

vLLM provides continuous batching and optimized inference. See [vLLM Integration](#4.5) for details.

**Sources:** [FastChat/README.md:169-173]()

### Transformers Version for 16K Context Models

Vicuna v1.5 16K context models require a recent version of the `transformers` library:
```bash
pip3 install "transformers>=4.31"
```

**Note:** This is critical for models like `lmsys/vicuna-7b-v1.5-16k` and `lmsys/vicuna-13b-v1.5-16k`.

**Sources:** [FastChat/README.md:68]()

## Post-Installation Configuration

### Model Weights Location

By default, Hugging Face models are cached in `~/.cache/huggingface/hub/`. To use a different location, set the environment variable:
```bash
export HF_HOME=/path/to/your/cache
```

### GPU Configuration

To specify which GPUs to use:
```bash
export CUDA_VISIBLE_DEVICES=0,1  # Use GPUs 0 and 1
```

This is particularly important when running multiple model workers on different GPUs. See [Model Workers](#3.2) for multi-GPU serving configurations.

## Troubleshooting Installation Issues

### Common Issues

**Issue:** `error: Microsoft Visual C++ 14.0 or greater is required` (Windows)
**Solution:** Install Microsoft C++ Build Tools from the Visual Studio installer.

**Issue:** `OSError: libcudnn.so.8: cannot open shared object file`
**Solution:** Install CUDA and cuDNN libraries matching your PyTorch CUDA version.

**Issue:** Out of memory during package installation
**Solution:** Install packages one at a time, or use `pip install --no-cache-dir`.

**Issue:** `No module named 'fastchat'` after installation
**Solution:** Ensure you're using the correct Python environment. Check with `which python3` and `pip3 list | grep fschat`.

For model loading and runtime issues, see [Model Loading Issues](#11.1) and [Performance Issues](#11.3).

## Next Steps

After successful installation:

1. **Run your first model:** Follow [Quick Start - CLI](#2.2) to chat with a model via command line
2. **Launch the web UI:** See [Quick Start - Web UI](#2.3) for the Gradio interface
3. **Set up distributed serving:** Learn about the architecture in [Core Architecture](#3)
4. **Explore supported models:** Check [Supported Models List](#4.1)

**Sources:** [FastChat/README.md:34-224]()

---

# Page: Quick Start - CLI

# Quick Start - CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/screenshot_cli.png](FastChat/assets/screenshot_cli.png)

</details>



This page provides a tutorial for running FastChat models via the command-line interface (CLI). The CLI provides a simple, interactive chat interface directly in your terminal, ideal for quick testing, development, and environments without GUI support.

This page assumes you have already installed FastChat (see [Installation](#2.1)). For running models via web interface, see [Quick Start - Web UI](#2.3). For production API deployments, see [OpenAI-Compatible API Server](#3.3).

## Overview

The CLI mode runs the `fastchat.serve.cli` module, which loads a model into memory and provides an interactive chat interface. Unlike the distributed serving architecture (controller + workers), CLI mode runs everything in a single process, making it the simplest way to interact with models.

```mermaid
graph LR
    User["User<br/>(Terminal)"]
    CLI["fastchat.serve.cli<br/>CLI Module"]
    Inference["fastchat.serve.inference<br/>ChatIO + generate_stream"]
    Model["Model<br/>(HuggingFace Transformers)"]
    
    User -->|"text input"| CLI
    CLI -->|"loads and manages"| Model
    CLI -->|"uses"| Inference
    Inference -->|"generate_stream()"| Model
    Model -->|"token stream"| Inference
    Inference -->|"formatted output"| User
```

**Sources:** [FastChat/README.md:94-174]()

## Basic Usage

The most basic command to start chatting with a model:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

The `--model-path` argument can be either:
- A Hugging Face Hub repository name (e.g., `lmsys/vicuna-7b-v1.5`)
- A local directory path containing model weights

When using a Hugging Face repository name, the model will be automatically downloaded to your cache directory on first use.

### Command-Line Arguments

The following diagram maps common CLI requirements to their corresponding command-line flags:

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["fastchat.serve.cli module"]
    end
    
    subgraph "Model Configuration"
        ModelPath["--model-path<br/>Model location"]
        ModelName["--model-name<br/>Override model name"]
        Revision["--revision<br/>Model revision/branch"]
    end
    
    subgraph "Hardware Options"
        Device["--device<br/>cpu|cuda|mps|xpu"]
        NumGPUs["--num-gpus<br/>Model parallelism"]
        MaxGPUMem["--max-gpu-memory<br/>Per-GPU memory limit"]
    end
    
    subgraph "Memory Optimization"
        Load8bit["--load-8bit<br/>8-bit compression"]
        CPUOffload["--cpu-offloading<br/>Offload to CPU RAM"]
    end
    
    subgraph "Generation Parameters"
        Temp["--temperature<br/>Sampling temperature"]
        MaxTokens["--max-new-tokens<br/>Response length"]
        Style["--style<br/>Output formatting"]
    end
    
    CLI --> ModelPath
    CLI --> ModelName
    CLI --> Revision
    CLI --> Device
    CLI --> NumGPUs
    CLI --> MaxGPUMem
    CLI --> Load8bit
    CLI --> CPUOffload
    CLI --> Temp
    CLI --> MaxTokens
    CLI --> Style
```

**Sources:** [FastChat/README.md:94-174]()

## Hardware Configurations

FastChat CLI supports multiple hardware backends and configurations. Each configuration has different memory requirements and performance characteristics.

### Single GPU

The default configuration runs on a single GPU:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

**Memory Requirements:**
- Vicuna-7B: ~14 GB VRAM
- Vicuna-13B: ~28 GB VRAM
- Vicuna-33B: ~66 GB VRAM

The model is loaded in FP16 (16-bit floating point) by default, which provides a good balance between memory usage and quality.

**Sources:** [FastChat/README.md:106-112]()

### Multiple GPUs (Model Parallelism)

For models that don't fit on a single GPU, use the `--num-gpus` flag to split the model across multiple GPUs on the same machine:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2
```

This uses model parallelism (tensor parallelism) to distribute model layers across GPUs. The distribution strategy is handled automatically by the Hugging Face `accelerate` library.

#### Fine-Tuning Memory Distribution

The automatic device mapping may not optimally balance memory across GPUs. Use `--max-gpu-memory` to specify the maximum memory per GPU for model weights, leaving more room for activations:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2 --max-gpu-memory 8GiB
```

This allows:
- Longer context lengths (more KV cache)
- Larger batch sizes (for future batched inference support)

**Sources:** [FastChat/README.md:114-127]()

### CPU Only

Run entirely on CPU without requiring a GPU:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device cpu
```

**Memory Requirements:**
- Vicuna-7B: ~30 GB RAM
- Vicuna-13B: ~60 GB RAM

**Performance:** Significantly slower than GPU inference (typically 0.5-2 tokens/second on modern CPUs).

**Sources:** [FastChat/README.md:129-133]()

### Metal Backend (macOS with Apple Silicon)

For Mac computers with Apple Silicon (M1, M2, M3) or AMD GPUs, use the Metal Performance Shaders (MPS) backend:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device mps --load-8bit
```

**Requirements:**
- PyTorch >= 2.0
- macOS with Apple Silicon or AMD GPU

**Performance:**
- Vicuna-7B on 32GB M1 MacBook: 1-2 tokens/second

The `--load-8bit` flag is recommended for Mac to reduce memory usage (see [Memory Optimization](#memory-optimization) below).

**Sources:** [FastChat/README.md:135-141]()

### Intel XPU (Intel Arc GPUs and Data Center GPUs)

For Intel Arc A-Series GPUs and Intel Data Center GPUs:

```bash
# First, set up OneAPI environment
source /opt/intel/oneapi/setvars.sh

# Run with XPU backend
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device xpu
```

**Requirements:**
- Intel Extension for PyTorch
- OneAPI libraries

**Supported Hardware:**
- Intel Arc A770 (16GB) - can run Vicuna-7B
- Intel Data Center Max Series GPUs

**Sources:** [FastChat/README.md:143-153]()

## Memory Optimization

When GPU/system memory is insufficient, FastChat provides several optimization techniques:

```mermaid
graph TB
    subgraph "Memory Optimization Strategies"
        Full["Full Precision FP16<br/>Default: ~14GB for 7B"]
        Bit8["8-bit Compression<br/>--load-8bit<br/>~7GB for 7B<br/>Slight quality loss"]
        Offload["CPU Offloading<br/>--cpu-offloading<br/>Requires --load-8bit<br/>Linux only"]
        Quant4["4-bit Quantization<br/>GPTQ/AWQ<br/>~4GB for 7B<br/>See docs"]
    end
    
    Full -->|"OOM Error"| Bit8
    Bit8 -->|"Still OOM"| Offload
    Full -.->|"Advanced"| Quant4
    
    subgraph "Hardware Compatibility"
        GPUCompat["GPU: ✓ All"]
        CPUCompat["CPU: ✓ All"]
        MetalCompat["Metal: ✓ macOS"]
    end
    
    Bit8 --> GPUCompat
    Bit8 --> CPUCompat
    Bit8 --> MetalCompat
```

### 8-bit Compression

Enable 8-bit quantization using the `bitsandbytes` library:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit
```

**Benefits:**
- Reduces memory usage by approximately 50%
- Minimal quality degradation
- Compatible with GPU, CPU, and Metal backends

**Example:** Vicuna-13B with 8-bit compression can run on a single GPU with 16GB VRAM (e.g., NVIDIA RTX 3090, RTX 4080, T4, V100 16GB, AMD RX 6800 XT).

**Sources:** [FastChat/README.md:155-164]()

### CPU Offloading

For models that still don't fit in GPU memory even with 8-bit compression, offload some weights to CPU RAM:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit --cpu-offloading
```

**Requirements:**
- `--load-8bit` must be enabled
- `bitsandbytes` package (Linux only)
- Sufficient CPU RAM

**Trade-offs:**
- Slower inference (weights are transferred between CPU and GPU)
- Enables running larger models on smaller GPUs

**Sources:** [FastChat/README.md:166-167]()

## Model Selection

FastChat supports a wide range of models. Here are commonly used models with their CLI commands:

| Model Family | Command Example |
|--------------|-----------------|
| Vicuna-7B (v1.5) | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5` |
| Vicuna-7B-16K (v1.5) | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k` |
| Vicuna-13B (v1.5) | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5` |
| Vicuna-13B-16K (v1.5) | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5-16k` |
| Vicuna-33B (v1.3) | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-33b-v1.3` |
| LongChat-7B-32K | `python3 -m fastchat.serve.cli --model-path lmsys/longchat-7b-32k-v1.5` |
| FastChat-T5-3B | `python3 -m fastchat.serve.cli --model-path lmsys/fastchat-t5-3b-v1.0` |

**Note:** Models with 16K or 32K context require `transformers>=4.31`.

For a complete list of supported models (50+), see [Supported Models List](#4.1). For details on specific model families:
- Vicuna models: [Vicuna Models](#4.2)
- Adding custom models: [Adding New Model Support](#4.3)

**Sources:** [FastChat/README.md:62-92](), [FastChat/README.md:100-104]()

## Advanced Options

### Output Formatting

Enable rich text output for better rendering of non-ASCII content:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --style rich
```

**Note:** This is an experimental feature and may not work properly on all terminals.

**Sources:** [FastChat/README.md:98]()

### Generation Parameters

Control the model's generation behavior:

```bash
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-7b-v1.5 \
    --temperature 0.7 \
    --max-new-tokens 512
```

Common parameters:
- `--temperature`: Controls randomness (0.0 = deterministic, higher = more creative)
- `--max-new-tokens`: Maximum length of generated responses
- `--repetition-penalty`: Penalty for repeating tokens (default: 1.0)

## Quantization Options

For extreme memory reduction, FastChat supports 4-bit quantization:

```mermaid
graph LR
    subgraph "4-bit Quantization Methods"
        GPTQ["GPTQ<br/>GPTQ-for-LLaMa"]
        AWQ["AWQ<br/>Activation-Aware<br/>Weight Quantization"]
    end
    
    subgraph "Memory Savings"
        GPTQ --> M1["~4GB for 7B model"]
        AWQ --> M2["~4GB for 7B model<br/>Better quality"]
    end
    
    subgraph "Documentation"
        GPTQ -.-> D1["docs/gptq.md"]
        AWQ -.-> D2["docs/awq.md"]
    end
```

- **GPTQ 4-bit**: See [GPTQ 4-bit Quantization](#4.4.1)
- **AWQ 4-bit**: See [AWQ 4-bit Quantization](#4.4.2)

Both methods reduce memory usage to approximately 25% of the original model size with manageable quality trade-offs.

**Sources:** [FastChat/README.md:169-173]()

## Platform-Specific Considerations

### AMD GPUs

For AMD GPU users:
1. Install ROCm
2. Install the ROCm version of PyTorch (see [PyTorch installation guide](https://pytorch.org/get-started/locally/))
3. Run FastChat normally with `--device cuda`

**Sources:** [FastChat/README.md:170]()

### Additional Platforms

FastChat also supports:
- **MLC LLM**: Native deployment on phones, consumer GPUs, and web browsers via Vulkan, Metal, CUDA, and WebGPU
- **Mobile devices**: Through MLC LLM integration
- **Web browsers**: Through WebGPU backend

**Sources:** [FastChat/README.md:173]()

## CLI Architecture

The following diagram shows how the CLI module integrates with FastChat's core components:

```mermaid
graph TB
    subgraph "User Layer"
        Terminal["Terminal/Shell"]
    end
    
    subgraph "fastchat.serve.cli"
        Main["main()<br/>Entry point"]
        ChatIO["SimpleChatIO<br/>RichChatIO"]
        Generate["chat_loop()<br/>Inference loop"]
    end
    
    subgraph "fastchat.serve.inference"
        LoadModel["load_model()<br/>Model loading"]
        GenerateStream["generate_stream()<br/>Token generation"]
    end
    
    subgraph "fastchat.model"
        Adapter["model_adapter.py<br/>Model-specific logic"]
        Conversation["conversation.py<br/>Prompt templates"]
    end
    
    subgraph "Model Backend"
        Transformers["HuggingFace<br/>Transformers"]
        ModelWeights["Model Weights<br/>FP16/INT8/INT4"]
    end
    
    Terminal --> Main
    Main --> ChatIO
    Main --> Generate
    Generate --> GenerateStream
    GenerateStream --> LoadModel
    LoadModel --> Adapter
    LoadModel --> Conversation
    Adapter --> Transformers
    Transformers --> ModelWeights
    ChatIO -.->|"formats"| Terminal
```

Key components:
- `fastchat.serve.cli`: Entry point and interaction loop
- `fastchat.serve.inference`: Core inference logic with streaming support
- `fastchat.model.model_adapter`: Model-specific adapters for loading and configuration
- `fastchat.model.conversation`: Conversation templates for different models

**Sources:** [FastChat/README.md:94-174]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Out of Memory (OOM) | Add `--load-8bit` flag |
| Still OOM with 8-bit | Add `--cpu-offloading` (Linux only) |
| Tokenizer errors | Ensure model path is correct and accessible |
| Slow inference on CPU | Use GPU if available, or consider lighter models |
| Model not found | Check model path; for HF repos, ensure network access |

For more detailed troubleshooting:
- Model loading issues: [Model Loading Issues](#11.1)
- Performance problems: [Performance Issues](#11.3)

## Next Steps

After exploring the CLI interface:
- **Web UI**: Launch a browser-based interface with [Quick Start - Web UI](#2.3)
- **API Server**: Deploy production APIs with [OpenAI-Compatible API Server](#3.3)
- **Model Workers**: Learn about distributed serving with [Model Workers](#3.2)
- **vLLM**: Optimize performance with [vLLM Integration](#4.5)

---

# Page: Quick Start - Web UI

# Quick Start - Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/screenshot_gui.png](FastChat/assets/screenshot_gui.png)
- [FastChat/docs/commands/webserver.md](FastChat/docs/commands/webserver.md)

</details>



This page provides a step-by-step tutorial for launching FastChat's Gradio-based web interface. The web UI provides an interactive browser-based chat interface for conversing with language models served by FastChat.

**Scope**: This guide covers launching the distributed serving architecture required for the web UI, including the controller, model workers, and Gradio web server. For CLI-based inference, see [Quick Start - CLI](#2.2). For detailed architecture information, see [Core Architecture](#3) and [Web Server (Gradio)](#3.4).

## Architecture Overview

FastChat's web serving system uses a distributed three-component architecture. Each component runs as a separate process that communicates over HTTP/RPC.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Browser["Web Browser<br/>(localhost:7860)"]
    end
    
    subgraph "fastchat.serve.gradio_web_server"
        GradioServer["Gradio Web Server<br/>Port 7860<br/>UI Component"]
    end
    
    subgraph "fastchat.serve.controller"
        Controller["Controller<br/>Port 21001<br/>Worker Registry & Router"]
    end
    
    subgraph "fastchat.serve.model_worker"
        Worker["Model Worker<br/>Port 21002<br/>Model Inference"]
        ModelWeights[("Model Weights<br/>e.g., vicuna-7b-v1.3")]
    end
    
    Browser -->|"HTTP requests"| GradioServer
    GradioServer -->|"HTTP: get_worker_address<br/>generate_stream"| Controller
    Controller -->|"RPC: generate_stream"| Worker
    Worker -->|"registers on startup"| Controller
    Worker -->|"loads"| ModelWeights
    
    style Controller fill:#f5f5f5,stroke:#333,stroke-width:2px
    style GradioServer fill:#f5f5f5,stroke:#333,stroke-width:2px
    style Worker fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Component Roles:**

| Component | Module | Default Port | Purpose |
|-----------|--------|--------------|---------|
| Controller | `fastchat.serve.controller` | 21001 | Central registry that tracks available model workers and routes requests |
| Model Worker | `fastchat.serve.model_worker` | 21002 | Hosts the actual language model and performs inference |
| Gradio Web Server | `fastchat.serve.gradio_web_server` | 7860 | Provides the browser-based user interface |

**Sources:** [FastChat/README.md:175-224]()

## Basic Setup

Launch the three components in separate terminal sessions. Each process must remain running for the web UI to function.

### Step 1: Launch the Controller

The controller must be started first as it manages worker registration.

```bash
python3 -m fastchat.serve.controller
```

**Expected output:**
```
Uvicorn running on http://0.0.0.0:21001
```

The controller listens on port 21001 by default and maintains a registry of all connected model workers.

**Sources:** [FastChat/README.md:183-188]()

### Step 2: Launch the Model Worker

In a new terminal, start a model worker that will load and serve a specific model.

```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```

**Key parameters:**
- `--model-path`: Can be a Hugging Face repo name (downloaded automatically) or local path to model weights
- Default worker port: 21002
- Default controller address: `http://localhost:21001`

**Expected behavior:**
1. Downloads model weights from Hugging Face Hub (if not cached locally)
2. Loads model into GPU/CPU memory
3. Registers with controller
4. Displays "Uvicorn running on ..." when ready

**Memory requirements:**
- Vicuna-7B: ~14GB GPU memory
- Vicuna-13B: ~28GB GPU memory
- For insufficient memory, see [Quick Start - CLI](#2.2) for quantization options (`--load-8bit`)

**Sources:** [FastChat/README.md:190-200](), [FastChat/README.md:106-108]()

### Step 3: Verify Worker Registration

Before launching the web server, verify the worker successfully connected to the controller:

```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.3
```

**Expected output:**
A short test response from the model confirms the controller can communicate with the worker.

**Sources:** [FastChat/README.md:196-200](), [FastChat/docs/commands/webserver.md:23]()

### Step 4: Launch the Gradio Web Server

Start the web interface:

```bash
python3 -m fastchat.serve.gradio_web_server
```

**Expected output:**
```
Running on local URL:  http://127.0.0.1:7860
```

The Gradio interface is now accessible at `http://localhost:7860` in your web browser.

**Sources:** [FastChat/README.md:202-210]()

## Component Startup Sequence

```mermaid
sequenceDiagram
    participant User
    participant Controller as fastchat.serve.controller
    participant Worker as fastchat.serve.model_worker
    participant Gradio as fastchat.serve.gradio_web_server
    participant Browser
    
    User->>Controller: python3 -m fastchat.serve.controller
    activate Controller
    Controller->>Controller: Listen on port 21001
    
    User->>Worker: python3 -m fastchat.serve.model_worker
    activate Worker
    Worker->>Worker: Load model weights
    Worker->>Controller: Register worker<br/>(POST /register_worker)
    Controller->>Worker: ACK
    Worker->>Worker: Listen on port 21002
    
    User->>Gradio: python3 -m fastchat.serve.gradio_web_server
    activate Gradio
    Gradio->>Gradio: Start Gradio UI
    Gradio->>Gradio: Listen on port 7860
    
    User->>Browser: Open http://localhost:7860
    activate Browser
    Browser->>Gradio: Load UI
    Gradio->>Browser: Render chat interface
    
    Browser->>Gradio: Send chat message
    Gradio->>Controller: Get worker address
    Controller->>Gradio: Return worker URL
    Gradio->>Worker: Generate response (RPC)
    Worker->>Gradio: Stream response tokens
    Gradio->>Browser: Display response
    deactivate Browser
```

**Sources:** [FastChat/README.md:175-210]()

## Using the Web Interface

Once all components are running:

1. **Open browser**: Navigate to `http://localhost:7860`
2. **Select model**: The model dropdown shows all registered workers
3. **Enter message**: Type in the chat input box
4. **Submit**: Click send or press Enter
5. **View response**: The model's response streams in real-time

**Troubleshooting**: If models don't appear in the dropdown, restart the Gradio web server. The server caches the model list from the controller on startup.

**Sources:** [FastChat/README.md:209-211]()

## Advanced Features

### Multiple Model Workers

Register multiple workers to serve different models simultaneously or increase throughput for a single model.

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Worker 0 (Vicuna-7B on GPU 0)
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000

# Terminal 3: Worker 1 (FastChat-T5 on GPU 1)
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/fastchat-t5-3b-v1.0 \
    --controller http://localhost:21001 \
    --port 31001 \
    --worker http://localhost:31001

# Terminal 4: Gradio Server
python3 -m fastchat.serve.gradio_web_server
```

**Key parameters for multi-worker setup:**

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | Assign specific GPU | `CUDA_VISIBLE_DEVICES=0` |
| `--port` | Worker's listening port | `--port 31000` |
| `--worker` | Worker's address for controller | `--worker http://localhost:31000` |
| `--controller` | Controller address | `--controller http://localhost:21001` |

```mermaid
graph TB
    subgraph "Multi-Worker Architecture"
        Controller["fastchat.serve.controller<br/>Port 21001"]
        
        subgraph "GPU 0"
            W0["Worker 0<br/>Port 31000<br/>Vicuna-7B"]
        end
        
        subgraph "GPU 1"
            W1["Worker 1<br/>Port 31001<br/>FastChat-T5"]
        end
        
        Gradio["fastchat.serve.gradio_web_server<br/>Port 7860"]
    end
    
    Gradio -->|"routes requests"| Controller
    Controller -->|"RPC"| W0
    Controller -->|"RPC"| W1
    W0 -.->|"registers"| Controller
    W1 -.->|"registers"| Controller
```

**Sources:** [FastChat/README.md:212-219]()

### Multi-Tab Gradio Server (Chatbot Arena)

The `gradio_web_server_multi` module provides an enhanced interface with multiple tabs including the Chatbot Arena.

```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

**Additional features:**
- **Chatbot Arena**: Anonymous battles between two models
- **Single Model Chat**: Standard chat interface
- **About**: Information about the models

**Advanced configuration example:**

```bash
export OPENAI_API_KEY=your_key_here
export ANTHROPIC_API_KEY=your_key_here

python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --concurrency 10 \
    --add-chatgpt \
    --add-claude \
    --add-palm
```

**Configuration options:**

| Flag | Purpose |
|------|---------|
| `--concurrency` | Maximum concurrent requests |
| `--add-chatgpt` | Include OpenAI GPT models in arena |
| `--add-claude` | Include Anthropic Claude models |
| `--add-palm` | Include Google PaLM models |
| `--anony-only` | Show only anonymous arena mode |
| `--elo` | Path to ELO results for leaderboard |
| `--leaderboard-table-file` | Path to leaderboard CSV |

**Sources:** [FastChat/README.md:220-223](), [FastChat/docs/commands/webserver.md:27-30]()

## Configuration Reference

### Controller Options

Launch the controller with custom configuration:

```bash
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 21001
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--host` | 127.0.0.1 | Bind address |
| `--port` | 21001 | Controller port |

**Sources:** [FastChat/docs/commands/webserver.md:20-21]()

### Model Worker Options

Common model worker parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--model-path` | Path or HF repo name | `lmsys/vicuna-7b-v1.3` |
| `--model-names` | Override model name | `--model-names vicuna-7b` |
| `--controller` | Controller URL | `http://localhost:21001` |
| `--host` | Worker bind address | `0.0.0.0` |
| `--port` | Worker port | `31000` |
| `--worker` | Worker address for registration | `http://localhost:31000` |
| `--num-gpus` | Number of GPUs for model parallelism | `2` |
| `--max-gpu-memory` | Max GPU memory per device | `8GiB` |
| `--load-8bit` | Enable 8-bit quantization | Flag |
| `--cpu-offloading` | Offload weights to CPU | Flag |
| `--device` | Device type | `cuda`, `cpu`, `mps`, `xpu` |

**Sources:** [FastChat/README.md:115-153]()

### Gradio Web Server Options

```bash
python3 -m fastchat.serve.gradio_web_server \
    --controller-url http://localhost:21001 \
    --port 7860 \
    --share
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--controller-url` | http://localhost:21001 | Controller address |
| `--port` | 7860 | Web server port |
| `--share` | False | Create public Gradio share link |
| `--moderate` | False | Enable moderation |

**Sources:** [FastChat/README.md:202-210]()

## Typical Deployment Flow

```mermaid
flowchart TD
    Start["User starts deployment"]
    
    Start --> CheckInstall["Check: FastChat installed?"]
    CheckInstall -->|No| Install["pip3 install 'fschat[model_worker,webui]'"]
    CheckInstall -->|Yes| LaunchController
    Install --> LaunchController
    
    LaunchController["Launch Controller<br/>python3 -m fastchat.serve.controller"]
    LaunchController --> ControllerRunning{"Controller running?"}
    ControllerRunning -->|No| CheckPort["Check: Port 21001 available?"]
    ControllerRunning -->|Yes| LaunchWorker
    CheckPort --> LaunchController
    
    LaunchWorker["Launch Model Worker<br/>python3 -m fastchat.serve.model_worker"]
    LaunchWorker --> WorkerLoading["Wait for model to load..."]
    WorkerLoading --> WorkerRunning{"Worker registered?"}
    WorkerRunning -->|No| CheckWorkerPort["Check: Worker port available?<br/>Check: Controller reachable?"]
    WorkerRunning -->|Yes| TestWorker
    CheckWorkerPort --> LaunchWorker
    
    TestWorker["Test: python3 -m fastchat.serve.test_message"]
    TestWorker --> TestSuccess{"Test passed?"}
    TestSuccess -->|No| CheckWorkerConnection["Debug worker-controller connection"]
    TestSuccess -->|Yes| LaunchGradio
    CheckWorkerConnection --> TestWorker
    
    LaunchGradio["Launch Gradio<br/>python3 -m fastchat.serve.gradio_web_server"]
    LaunchGradio --> GradioRunning{"Gradio running?"}
    GradioRunning -->|No| CheckGradioPort["Check: Port 7860 available?"]
    GradioRunning -->|Yes| OpenBrowser
    CheckGradioPort --> LaunchGradio
    
    OpenBrowser["Open http://localhost:7860"]
    OpenBrowser --> ModelsVisible{"Models visible in dropdown?"}
    ModelsVisible -->|No| RestartGradio["Restart Gradio server"]
    ModelsVisible -->|Yes| Success["Ready to chat!"]
    RestartGradio --> LaunchGradio
```

**Sources:** [FastChat/README.md:175-211]()

## Common Issues and Solutions

### Issue: Models not appearing in dropdown

**Solution**: The Gradio server caches the model list on startup. Restart the Gradio web server after ensuring workers are registered:

```bash
# In Gradio terminal, press Ctrl+C, then:
python3 -m fastchat.serve.gradio_web_server
```

**Sources:** [FastChat/README.md:209-211]()

### Issue: Worker fails to register

**Symptoms**: Worker runs but doesn't appear in controller registry.

**Solution**: Verify controller address is correct and reachable:

```bash
# Check controller is running
curl http://localhost:21001

# Launch worker with explicit controller URL
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21001
```

### Issue: Out of memory when loading model

**Solution**: Use quantization or CPU offloading:

```bash
# 8-bit quantization
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --load-8bit

# CPU offloading (requires 8-bit)
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --load-8bit \
    --cpu-offloading
```

**Sources:** [FastChat/README.md:155-168]()

### Issue: Port already in use

**Solution**: Change the default ports:

```bash
# Controller on custom port
python3 -m fastchat.serve.controller --port 21101

# Worker with custom controller port
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21101 \
    --port 31100

# Gradio with custom port
python3 -m fastchat.serve.gradio_web_server \
    --controller-url http://localhost:21101 \
    --port 8000
```

**Sources:** [FastChat/README.md:183-223]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/server_arch.png](FastChat/assets/server_arch.png)
- [FastChat/docs/server_arch.md](FastChat/docs/server_arch.md)

</details>



FastChat implements a distributed, multi-component serving architecture designed to efficiently host and serve large language models at scale. This document describes the core architectural patterns, component interactions, and communication protocols that enable FastChat's distributed serving capabilities.

**Scope:** This page covers the overall system architecture, component relationships, and communication patterns. For detailed documentation of individual components, see:
- [Controller](#3.1) - Worker registry and request routing
- [Model Workers](#3.2) - Model hosting and inference execution
- [OpenAI-Compatible API Server](#3.3) - RESTful API endpoints
- [Web Server (Gradio)](#3.4) - Interactive web interface

For deployment and production configurations, see [Deployment](#7).

---

## Architectural Overview

FastChat employs a **hub-and-spoke distributed architecture** where a central `Controller` coordinates multiple `Model Worker` processes. This design enables horizontal scaling, multi-model serving, and flexible deployment across heterogeneous hardware.

### System Components

The architecture consists of three primary component types:

| Component | Module Path | Purpose | Network Port |
|-----------|-------------|---------|--------------|
| Controller | `fastchat.serve.controller` | Worker registry, health monitoring, request routing | 21001 (default) |
| Model Worker | `fastchat.serve.model_worker` | Model loading, inference execution, GPU management | 31000+ (configurable) |
| API Server | `fastchat.serve.openai_api_server` | OpenAI-compatible REST endpoints | 8000 (default) |
| Web Server | `fastchat.serve.gradio_web_server` | Gradio-based user interface | 7860 (default) |

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["CLI Interface<br/>fastchat.serve.cli"]
        Browser["Web Browser<br/>(User)"]
        APIClient["API Clients<br/>(openai-python, curl)"]
    end
    
    subgraph "Frontend Layer"
        GradioServer["Gradio Web Server<br/>fastchat.serve.gradio_web_server<br/>Port: 7860"]
        OpenAIServer["OpenAI API Server<br/>fastchat.serve.openai_api_server<br/>Port: 8000"]
    end
    
    subgraph "Control Plane"
        Controller["Controller<br/>fastchat.serve.controller<br/>Port: 21001<br/><br/>- Worker Registry<br/>- Health Monitoring<br/>- Request Router"]
    end
    
    subgraph "Data Plane"
        Worker1["Model Worker 1<br/>fastchat.serve.model_worker<br/>Port: 31000<br/>Model: vicuna-7b"]
        Worker2["Model Worker 2<br/>fastchat.serve.model_worker<br/>Port: 31001<br/>Model: vicuna-13b"]
        WorkerN["Model Worker N<br/>fastchat.serve.vllm_worker<br/>Port: 3100N<br/>Model: llama-2-13b"]
    end
    
    CLI -.->|Direct Connection| Worker1
    Browser --> GradioServer
    APIClient --> OpenAIServer
    
    GradioServer -->|HTTP| Controller
    OpenAIServer -->|HTTP| Controller
    
    Controller -->|RPC/HTTP| Worker1
    Controller -->|RPC/HTTP| Worker2
    Controller -->|RPC/HTTP| WorkerN
    
    Worker1 -.->|Heartbeat<br/>Registration| Controller
    Worker2 -.->|Heartbeat<br/>Registration| Controller
    WorkerN -.->|Heartbeat<br/>Registration| Controller
```

**Sources:** [FastChat/README.md:175-223](), [FastChat/docs/server_arch.md:1-3]()

---

## Component Launch Sequence

FastChat components must be started in a specific order to establish proper registration and connectivity:

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Ctrl as Controller<br/>:21001
    participant W1 as Worker 1<br/>:31000
    participant W2 as Worker 2<br/>:31001
    participant API as API Server<br/>:8000
    participant Web as Web Server<br/>:7860
    
    Admin->>Ctrl: 1. Launch Controller<br/>python3 -m fastchat.serve.controller
    activate Ctrl
    Note over Ctrl: Initialize worker registry<br/>Start HTTP server
    
    Admin->>W1: 2. Launch Worker 1<br/>--model-path vicuna-7b<br/>--controller http://localhost:21001
    activate W1
    W1->>W1: Load model weights<br/>Initialize inference engine
    W1->>Ctrl: Register worker<br/>POST /register_worker<br/>{model_names, speed, queue_length}
    Ctrl-->>W1: Registration confirmed
    
    Admin->>W2: 3. Launch Worker 2<br/>--model-path vicuna-13b<br/>--controller http://localhost:21001
    activate W2
    W2->>W2: Load model weights
    W2->>Ctrl: Register worker
    Ctrl-->>W2: Registration confirmed
    
    Admin->>API: 4. Launch API Server<br/>--controller-address http://localhost:21001
    activate API
    API->>Ctrl: Verify connectivity
    Note over API: Start FastAPI server<br/>Mount OpenAI routes
    
    Admin->>Web: 5. Launch Web Server<br/>--controller-url http://localhost:21001
    activate Web
    Web->>Ctrl: Verify connectivity
    Note over Web: Start Gradio interface
```

**Sources:** [FastChat/README.md:183-210]()

---

## Communication Patterns

### Worker Registration and Heartbeat

Workers maintain connectivity with the Controller through a registration and heartbeat protocol:

```mermaid
sequenceDiagram
    participant Worker as Model Worker
    participant Ctrl as Controller
    
    Note over Worker: Worker startup
    Worker->>Worker: Load model<br/>Initialize GPU
    
    Worker->>Ctrl: POST /register_worker
    Note over Worker,Ctrl: Payload:<br/>{<br/>  "model_names": ["vicuna-7b-v1.3"],<br/>  "speed": 1,<br/>  "queue_length": 0,<br/>  "worker_addr": "http://localhost:31000"<br/>}
    
    Ctrl->>Ctrl: Add to worker_info dict<br/>Key: worker_addr<br/>Value: metadata
    Ctrl-->>Worker: 200 OK
    
    loop Every 15 seconds
        Worker->>Ctrl: POST /receive_heart_beat
        Note over Worker,Ctrl: Payload:<br/>{<br/>  "worker_addr": "http://localhost:31000",<br/>  "queue_length": current_queue_length<br/>}
        Ctrl->>Ctrl: Update worker status<br/>Record timestamp
        Ctrl-->>Worker: 200 OK
    end
    
    Note over Ctrl: If no heartbeat for 60s,<br/>mark worker as dead
```

**Communication Protocol:**
- **Transport:** HTTP/1.1 with JSON payloads
- **Worker → Controller:** Registration and heartbeat (push model)
- **Controller → Worker:** Inference requests (pull model via RPC)

**Sources:** [FastChat/README.md:190-200]()

---

## Request Routing and Inference Flow

### Synchronous Request Flow

```mermaid
sequenceDiagram
    participant Client as API Client
    participant API as OpenAI API Server
    participant Ctrl as Controller
    participant Worker as Model Worker
    
    Client->>API: POST /v1/chat/completions<br/>{model: "vicuna-7b-v1.3", messages: [...]}
    
    API->>Ctrl: POST /get_worker_address<br/>{model: "vicuna-7b-v1.3"}
    
    Ctrl->>Ctrl: Select worker:<br/>1. Filter by model name<br/>2. Check worker health<br/>3. Select least loaded
    
    Ctrl-->>API: {address: "http://localhost:31000"}
    
    API->>Worker: POST /worker_generate_stream<br/>{model, prompt, params, ...}
    
    Worker->>Worker: Tokenize input<br/>Run inference<br/>Generate tokens
    
    loop For each token (streaming)
        Worker-->>API: SSE: data: {text: "token", ...}
        API-->>Client: SSE: data: {choices: [...]}
    end
    
    Worker-->>API: SSE: data: [DONE]
    API-->>Client: SSE: data: [DONE]
```

**Routing Strategy:**
The Controller implements a **least-loaded routing** algorithm that considers:
1. **Model name matching** - Filter workers hosting the requested model
2. **Worker health** - Exclude workers with stale heartbeats
3. **Queue length** - Select worker with shortest queue for load balancing

**Sources:** [FastChat/README.md:225-229]()

---

## Worker Types and Specializations

FastChat supports multiple worker implementations optimized for different use cases:

| Worker Type | Module | Specialization | Use Case |
|-------------|--------|----------------|----------|
| Standard Worker | `fastchat.serve.model_worker` | General-purpose serving | Development, multi-model deployments |
| vLLM Worker | `fastchat.serve.vllm_worker` | High-throughput optimization | Production, high-load scenarios |
| Multi-Model Worker | `fastchat.serve.multi_model_worker` | PEFT adapter switching | LoRA/QLoRA model serving |

### Worker Architecture Comparison

```mermaid
graph TB
    subgraph "Standard Worker"
        SW["ModelWorker<br/>fastchat.serve.model_worker"]
        SWModel["HF Transformers<br/>Model Loading"]
        SWGPU["Single GPU<br/>or Model Parallel"]
        
        SW --> SWModel
        SWModel --> SWGPU
    end
    
    subgraph "vLLM Worker"
        VW["VLLMWorker<br/>fastchat.serve.vllm_worker"]
        VWEngine["vLLM Engine<br/>Continuous Batching<br/>PagedAttention"]
        VWGPU["Optimized GPU<br/>Memory Management"]
        
        VW --> VWEngine
        VWEngine --> VWGPU
    end
    
    subgraph "Multi-Model Worker"
        MW["MultiModelWorker<br/>fastchat.serve.multi_model_worker"]
        MWBase["Base Model<br/>(Shared Weights)"]
        MWAdapters["PEFT Adapters<br/>(LoRA/QLoRA)"]
        MWGPU["Efficient GPU<br/>Adapter Switching"]
        
        MW --> MWBase
        MW --> MWAdapters
        MWBase --> MWGPU
        MWAdapters --> MWGPU
    end
```

**Sources:** [FastChat/README.md:213-219]()

---

## Deployment Topology Patterns

### Single-Node Multi-GPU Configuration

FastChat supports model parallelism across multiple GPUs on a single machine:

```mermaid
graph TB
    Controller["Controller<br/>localhost:21001"]
    
    subgraph "Single Node - Multiple GPUs"
        Worker1["Worker 1<br/>CUDA_VISIBLE_DEVICES=0<br/>Port: 31000<br/>vicuna-7b"]
        Worker2["Worker 2<br/>CUDA_VISIBLE_DEVICES=1<br/>Port: 31001<br/>fastchat-t5-3b"]
        
        GPU0["GPU 0<br/>Vicuna-7B Weights"]
        GPU1["GPU 1<br/>FastChat-T5 Weights"]
        
        Worker1 --> GPU0
        Worker2 --> GPU1
    end
    
    Controller --> Worker1
    Controller --> Worker2
```

**Launch Commands:**
```bash
# Worker 0 on GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000

# Worker 1 on GPU 1
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/fastchat-t5-3b-v1.0 \
    --controller http://localhost:21001 \
    --port 31001 \
    --worker http://localhost:31001
```

**Sources:** [FastChat/README.md:213-219]()

### Multi-Node Distributed Configuration

For production deployments, workers can be distributed across multiple physical nodes:

```mermaid
graph TB
    Client["API Client"]
    
    subgraph "Control Node"
        Controller["Controller<br/>control.example.com:21001"]
        APIServer["API Server<br/>control.example.com:8000"]
    end
    
    subgraph "Worker Node 1 - 4x A100"
        W1["Worker 1<br/>worker1.example.com:31000<br/>vicuna-13b<br/>GPU 0,1"]
    end
    
    subgraph "Worker Node 2 - 8x A100"
        W2["vLLM Worker 2<br/>worker2.example.com:31000<br/>llama-2-70b<br/>GPU 0-7"]
    end
    
    subgraph "Worker Node 3 - 2x A100"
        W3["Multi-Model Worker 3<br/>worker3.example.com:31000<br/>Base + 10 LoRA Adapters<br/>GPU 0,1"]
    end
    
    Client --> APIServer
    APIServer --> Controller
    
    Controller --> W1
    Controller --> W2
    Controller --> W3
    
    W1 -.->|Heartbeat| Controller
    W2 -.->|Heartbeat| Controller
    W3 -.->|Heartbeat| Controller
```

**Configuration Parameters:**
- `--controller`: URL of the controller (e.g., `http://control.example.com:21001`)
- `--worker`: Public address of this worker (e.g., `http://worker1.example.com:31000`)
- `--port`: Local port for the worker to listen on

**Sources:** [FastChat/README.md:213-219]()

---

## Interface Modes

FastChat provides three primary interfaces for model interaction, each utilizing the core architecture differently:

### CLI Mode (Direct Worker Connection)

```mermaid
graph LR
    CLI["CLI Process<br/>fastchat.serve.cli"]
    Worker["In-Process Worker<br/>(No Controller)"]
    Model["Model Weights"]
    
    CLI --> Worker
    Worker --> Model
```

The CLI mode bypasses the controller and runs the model worker in the same process for simplicity.

**Launch:**
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Sources:** [FastChat/README.md:94-174]()

### Web UI Mode (Controller-Mediated)

```mermaid
graph TB
    Browser["Web Browser"]
    GradioServer["Gradio Server<br/>gradio_web_server.py<br/>Port: 7860"]
    Controller["Controller<br/>Port: 21001"]
    Worker["Model Worker<br/>Port: 31000"]
    
    Browser --> GradioServer
    GradioServer --> Controller
    Controller --> Worker
```

**Launch Sequence:**
```bash
# 1. Start controller
python3 -m fastchat.serve.controller

# 2. Start worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# 3. Start web server
python3 -m fastchat.serve.gradio_web_server
```

**Sources:** [FastChat/README.md:175-210]()

### API Mode (OpenAI-Compatible)

```mermaid
graph TB
    APIClient["OpenAI Python SDK<br/>or cURL"]
    APIServer["OpenAI API Server<br/>openai_api_server.py<br/>Port: 8000"]
    Controller["Controller<br/>Port: 21001"]
    Worker["Model Worker<br/>Port: 31000"]
    
    APIClient -->|POST /v1/chat/completions| APIServer
    APIServer --> Controller
    Controller --> Worker
```

**Launch Sequence:**
```bash
# 1. Start controller
python3 -m fastchat.serve.controller

# 2. Start worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# 3. Start API server
python3 -m fastchat.serve.openai_api_server
```

**Sources:** [FastChat/README.md:225-229]()

---

## Component Communication Summary

| Communication Path | Protocol | Direction | Purpose |
|-------------------|----------|-----------|---------|
| Worker → Controller | HTTP POST | Push | Registration, heartbeat, status updates |
| Controller → Worker | HTTP POST | Pull | Inference requests |
| API Server → Controller | HTTP POST | Request/Response | Worker address lookup |
| Web Server → Controller | HTTP POST | Request/Response | Worker address lookup |
| Client → API Server | HTTP POST | Request/Response | OpenAI-compatible endpoints |
| Client → Web Server | HTTP GET/POST | Request/Response | Gradio interface interaction |

---

## Scalability Characteristics

**Horizontal Scaling:**
- Add workers for the same model to increase throughput
- Controller automatically load-balances across available workers
- No shared state between workers (stateless design)

**Vertical Scaling:**
- Use `--num-gpus` for model parallelism within a worker
- Use `--max-gpu-memory` to control memory allocation per GPU

**Multi-Model Serving:**
- Register workers with different models to the same controller
- Single controller can manage heterogeneous model fleet
- Clients specify model name in requests for automatic routing

**Sources:** [FastChat/README.md:114-127](), [FastChat/README.md:213-219]()

---

## Summary

FastChat's core architecture implements a **distributed hub-and-spoke pattern** that separates concerns across three layers:

1. **Control Plane** (Controller) - Worker registry, health monitoring, request routing
2. **Data Plane** (Workers) - Model hosting and inference execution
3. **Interface Layer** (API Server, Web Server) - Client-facing endpoints

This design enables:
- **Horizontal scalability** through worker addition
- **Multi-model serving** with automatic routing
- **Flexible deployment** across varied hardware topologies
- **High availability** through worker health monitoring
- **OpenAI compatibility** for seamless integration

For component-specific details, see child pages: [Controller](#3.1), [Model Workers](#3.2), [OpenAI-Compatible API Server](#3.3), [Web Server (Gradio)](#3.4).

---

# Page: Controller

# Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/server_arch.png](FastChat/assets/server_arch.png)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)

</details>



## Overview

The **Controller** is the central orchestration component in FastChat's distributed serving architecture. It acts as a registry and router, managing model workers and coordinating request distribution across the system. The Controller maintains a real-time registry of available workers, their hosted models, and their health status, enabling dynamic load balancing and fault tolerance.

For information about model workers that connect to the Controller, see [Model Workers](#3.2). For the web and API servers that query the Controller, see [OpenAI-Compatible API Server](#3.3) and [Web Server (Gradio)](#3.4).

**Sources:** [FastChat/README.md:179-189](), [FastChat/docs/commands/local_cluster.md:1-38]()

## Purpose and Responsibilities

The Controller serves as the hub in FastChat's hub-and-spoke architecture with the following core responsibilities:

| Responsibility | Description |
|---------------|-------------|
| **Worker Registry** | Maintains a live registry of all model workers, including their addresses, hosted models, and metadata |
| **Health Monitoring** | Tracks worker availability and automatically removes unresponsive workers |
| **Request Routing** | Routes inference requests from web/API servers to appropriate workers based on model name |
| **Load Distribution** | Distributes requests across multiple workers hosting the same model |
| **Service Discovery** | Provides endpoint discovery for web servers and API servers to find available models |

**Sources:** [FastChat/README.md:179-189]()

## Architecture Overview

The following diagram illustrates the Controller's position in the FastChat serving stack and its interactions with other components:

### FastChat Serving Stack with Controller

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
        APIClient["API Clients<br/>(openai-python, cURL)"]
    end
    
    subgraph "Frontend Layer"
        GradioServer["fastchat.serve.gradio_web_server<br/>Port 7860"]
        GradioMulti["fastchat.serve.gradio_web_server_multi<br/>Port 7860"]
        OpenAIAPI["fastchat.serve.openai_api_server<br/>Port 8000"]
    end
    
    subgraph "Control Plane"
        Controller["fastchat.serve.controller<br/>Default Port 21001<br/><br/>Responsibilities:<br/>- Worker Registry<br/>- Health Checks<br/>- Request Routing"]
    end
    
    subgraph "Data Plane"
        Worker1["fastchat.serve.model_worker<br/>Port 31000<br/>Model: vicuna-7b-v1.3"]
        Worker2["fastchat.serve.vllm_worker<br/>Port 31001<br/>Model: vicuna-13b-v1.5"]
        Worker3["fastchat.serve.multi_model_worker<br/>Port 31002<br/>Models: multiple"]
    end
    
    Browser --> GradioServer
    Browser --> GradioMulti
    APIClient --> OpenAIAPI
    
    GradioServer -->|"HTTP: Get available models<br/>Get worker address"| Controller
    GradioMulti -->|"HTTP: Get available models<br/>Get worker address"| Controller
    OpenAIAPI -->|"HTTP: Get available models<br/>Get worker address"| Controller
    
    Worker1 -.->|"Register:<br/>POST /register_worker"| Controller
    Worker2 -.->|"Register:<br/>POST /register_worker"| Controller
    Worker3 -.->|"Register:<br/>POST /register_worker"| Controller
    
    Worker1 -.->|"Heartbeat:<br/>POST /receive_heart_beat"| Controller
    Worker2 -.->|"Heartbeat:<br/>POST /receive_heart_beat"| Controller
    Worker3 -.->|"Heartbeat:<br/>POST /receive_heart_beat"| Controller
    
    GradioServer -.->|"Direct HTTP/RPC"| Worker1
    OpenAIAPI -.->|"Direct HTTP/RPC"| Worker2
```

**Sources:** [FastChat/README.md:179-211](), [FastChat/docs/commands/local_cluster.md:1-38]()

## Worker Registration and Discovery

Workers register themselves with the Controller at startup and maintain their registration through periodic heartbeats.

### Worker Registration Flow

```mermaid
sequenceDiagram
    participant W as Model Worker<br/>fastchat.serve.model_worker
    participant C as Controller<br/>fastchat.serve.controller
    participant F as Frontend<br/>(gradio/openai_api_server)
    participant User as User Request
    
    Note over W: Worker starts up
    W->>W: Load model weights
    Note over W: Model loaded successfully
    
    W->>C: POST /register_worker<br/>{worker_name, model_names,<br/>worker_addr, limits}
    C->>C: Add to worker registry
    C-->>W: 200 OK
    
    loop Every 15 seconds
        W->>C: POST /receive_heart_beat<br/>{worker_name}
        C->>C: Update last_heartbeat timestamp
        C-->>W: 200 OK
    end
    
    User->>F: Request to chat with "vicuna-7b-v1.3"
    F->>C: POST /get_worker_address<br/>{model: "vicuna-7b-v1.3"}
    C->>C: Lookup workers for model
    C->>C: Check worker health
    C->>C: Select worker (load balancing)
    C-->>F: {address: "http://node-01:31000"}
    
    F->>W: POST /worker_generate_stream<br/>{prompt, params}
    W-->>F: Stream response tokens
    F-->>User: Display chat response
```

**Sources:** [FastChat/README.md:190-199](), [FastChat/docs/commands/local_cluster.md:1-38]()

## Controller HTTP API

The Controller exposes a RESTful HTTP API for workers and frontend services to interact with it:

### Endpoints

| Endpoint | Method | Purpose | Called By |
|----------|--------|---------|-----------|
| `/register_worker` | POST | Register a new worker with model information | Workers |
| `/refresh_all_workers` | POST | Force refresh of all worker states | Admin/Frontend |
| `/list_models` | POST | Get list of all available models | Frontend |
| `/get_worker_address` | POST | Get worker address for specific model | Frontend |
| `/receive_heart_beat` | POST | Receive heartbeat from worker | Workers |
| `/test_connection` | GET | Test if controller is reachable | Admin/Testing |

### Request/Response Examples

**Worker Registration Request:**
```json
{
  "worker_name": "http://node-01:31000",
  "check_heart_beat": true,
  "worker_status": {
    "model_names": ["vicuna-7b-v1.3"],
    "speed": 1,
    "queue_length": 0
  }
}
```

**Get Worker Address Request:**
```json
{
  "model": "vicuna-7b-v1.3"
}
```

**Get Worker Address Response:**
```json
{
  "address": "http://node-01:31000"
}
```

**Sources:** [FastChat/README.md:190-199](), [FastChat/docs/commands/local_cluster.md:1-38]()

## Deployment Configuration

### Basic Controller Launch

The Controller is launched as a standalone process using Python's module execution:

```bash
python3 -m fastchat.serve.controller
```

**Sources:** [FastChat/README.md:184-186]()

### Multi-Node Cluster Configuration

In a distributed deployment, the Controller runs on a designated node and workers on other nodes connect to it:

#### Controller Node Configuration

```bash
# Launch controller with external access
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

#### Worker Node Configuration

Workers specify the Controller's address during startup:

```bash
# Worker on node-02 connecting to controller on node-01
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path meta-llama/Llama-2-13b-chat-hf \
    --model-name llama-2-13b-chat \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000
```

**Sources:** [FastChat/docs/commands/local_cluster.md:1-38]()

### Controller Command-Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `localhost` | Hostname to bind the controller server |
| `--port` | `21001` | Port number for the controller service |
| `--dispatch-method` | `lottery` | Method for selecting workers: `lottery` or `shortest_queue` |

**Sources:** [FastChat/README.md:184-186](), [FastChat/docs/commands/local_cluster.md:4]()

## Multi-Model Support

The Controller supports multiple deployment scenarios:

### Single Model, Multiple Workers

Multiple workers can host the same model for horizontal scaling:

```bash
# Node 1
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --port 31000 \
    --worker-address http://$(hostname):31000

# Node 1, different GPU
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --port 31001 \
    --worker-address http://$(hostname):31001
```

The Controller distributes requests across both workers.

**Sources:** [FastChat/docs/commands/local_cluster.md:5-11]()

### Multiple Models, Multiple Workers

Different workers can host different models, all managed by a single Controller:

```bash
# Worker 1: Vicuna-7B
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000

# Worker 2: FastChat-T5
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/fastchat-t5-3b-v1.0 \
    --controller http://localhost:21001 \
    --port 31001 \
    --worker http://localhost:31001
```

**Sources:** [FastChat/README.md:213-219]()

### Multi-Model Workers

A single worker can host multiple models using `multi_model_worker`:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.5 --model-name vicuna-7b \
    --model-path THUDM/chatglm-6b --model-name chatglm-6b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker http://$(hostname):31002 \
    --limit 4
```

The Controller treats each model as a separate service endpoint.

**Sources:** [FastChat/docs/commands/local_cluster.md:29-32]()

## Health Monitoring and Fault Tolerance

### Worker Health Check Mechanism

```mermaid
graph LR
    W1["Worker 1<br/>Last heartbeat: now"]
    W2["Worker 2<br/>Last heartbeat: 10s ago"]
    W3["Worker 3<br/>Last heartbeat: 120s ago"]
    
    C["Controller<br/><br/>Health Check Logic:<br/>- Check heartbeat age<br/>- Timeout threshold: 90s<br/>- Remove stale workers"]
    
    F["Frontend Request<br/>for model X"]
    
    W1 -.->|"Heartbeat every 15s"| C
    W2 -.->|"Heartbeat every 15s"| C
    W3 -.->|"No heartbeat (failed)"| C
    
    F -->|"Request worker"| C
    C -->|"Return W1 or W2<br/>(W3 excluded)"| F
    
    C -->|"Automatically removed<br/>from registry"| W3
```

**Features:**
- Workers send heartbeats every 15 seconds
- Controller marks workers as unhealthy if no heartbeat received for 90+ seconds
- Unhealthy workers are automatically excluded from routing
- Failed workers can rejoin by sending a new registration request

**Sources:** [FastChat/README.md:190-199]()

## Request Routing Strategies

The Controller implements configurable dispatch methods for distributing requests across workers:

### Dispatch Methods

#### Lottery Method (Default)

Workers are selected randomly with weighted probability based on their advertised speed:

```
P(worker_i) = speed_i / Σ(speed_j for all workers)
```

#### Shortest Queue Method

Workers are selected based on current queue length:

```
selected_worker = argmin(queue_length_i for all workers)
```

### Routing Decision Flow

```mermaid
flowchart TD
    Request["Frontend Request<br/>{model: 'vicuna-7b-v1.3'}"]
    
    Request --> Lookup["Controller: Lookup workers<br/>for 'vicuna-7b-v1.3'"]
    
    Lookup --> CheckWorkers{"Workers<br/>available?"}
    
    CheckWorkers -->|No| Error["Return error:<br/>Model not available"]
    CheckWorkers -->|Yes| Filter["Filter healthy workers<br/>(heartbeat within 90s)"]
    
    Filter --> CheckHealthy{"Healthy workers<br/>exist?"}
    
    CheckHealthy -->|No| Error
    CheckHealthy -->|Yes| SelectMethod{"Dispatch<br/>method?"}
    
    SelectMethod -->|lottery| Lottery["Weighted random selection<br/>based on worker speed"]
    SelectMethod -->|shortest_queue| Queue["Select worker with<br/>minimum queue_length"]
    
    Lottery --> Return["Return worker address"]
    Queue --> Return
    
    Return --> Response["Response:<br/>{address: 'http://node:port'}"]
```

**Sources:** [FastChat/README.md:179-189]()

## Testing Controller Connectivity

FastChat provides a test utility to verify Controller and worker connectivity:

```bash
# Test connection to a specific model
python3 -m fastchat.serve.test_message \
    --model-name vicuna-7b-v1.3 \
    --controller http://localhost:21001
```

This command:
1. Queries the Controller for workers hosting the specified model
2. Obtains a worker address
3. Sends a test message to the worker
4. Verifies the response

**Expected output:** A short test response from the model, confirming the complete request flow works.

**Sources:** [FastChat/README.md:196-200](), [FastChat/docs/commands/local_cluster.md:36-38]()

## Common Deployment Patterns

### Pattern 1: Single-Node Development Setup

```
Controller (localhost:21001)
├── Worker 1 (localhost:31000) - Vicuna-7B
└── Web UI (localhost:7860)
```

**Use case:** Local development and testing

**Sources:** [FastChat/README.md:183-211]()

### Pattern 2: Multi-Node Production Cluster

```
Node 1 (Control Node):
├── Controller (node-01:10002)
└── vLLM Worker (node-01:31000) - Vicuna-13B

Node 2 (Worker Node):
├── vLLM Worker (node-02:31000) - LLaMA-2-13B
├── vLLM Worker (node-02:31001) - LLaMA-2-7B
└── vLLM Worker (node-02:31002) - WizardLM-13B

Node 3 (Worker Node):
└── vLLM Worker (node-03:31000) - MPT-30B (2 GPUs)

API Server:
└── OpenAI API Server (api-node:8000) → Controller
```

**Use case:** Production serving with multiple models and high availability

**Sources:** [FastChat/docs/commands/local_cluster.md:1-38]()

### Pattern 3: Hybrid Worker Types

```
Controller (controller:21001)
├── Standard Worker - CPU-only models
├── vLLM Worker - High-throughput GPU models
└── Multi-Model Worker - Multiple PEFT adapters
```

**Use case:** Optimized resource utilization with different worker types

**Sources:** [FastChat/README.md:213-219](), [FastChat/docs/commands/local_cluster.md:29-32]()

## Integration with Frontend Services

### Gradio Web Server Integration

[fastchat/serve/gradio_web_server.py]() and [fastchat/serve/gradio_web_server_multi.py]() integrate with the Controller:

1. On startup, query Controller for available models
2. Populate model selection dropdown
3. When user selects a model, request worker address from Controller
4. Establish direct connection to worker for inference

**Sources:** [FastChat/README.md:202-211]()

### OpenAI API Server Integration

[fastchat/serve/openai_api_server.py]() integrates with the Controller:

1. Maintain cached list of available models (refresh periodically)
2. For each API request, query Controller for worker address
3. Forward request to worker using internal RPC
4. Stream response back to API client

**Sources:** [FastChat/README.md:225-229]()

## Controller Implementation Details

The Controller is implemented in [fastchat/serve/controller.py]() and uses the following architecture:

### Key Components

| Component | Purpose |
|-----------|---------|
| `FastAPI` application | HTTP server for RESTful API endpoints |
| Worker registry | In-memory dictionary of worker states |
| Heartbeat monitor | Background thread checking worker health |
| Dispatch logic | Algorithm for selecting workers |

### State Management

The Controller maintains ephemeral state (lost on restart):
- No persistent storage required
- Workers re-register on Controller restart
- Simple operational model

**Note:** In high-availability deployments, consider using multiple Controller instances behind a load balancer, though this requires implementing state synchronization.

**Sources:** [FastChat/README.md:179-189]()

## Summary

The Controller is FastChat's central orchestration component, providing:

- **Service Registry:** Dynamic registration and discovery of model workers
- **Health Monitoring:** Automatic detection and exclusion of failed workers
- **Load Balancing:** Intelligent request distribution across workers
- **Simplicity:** Stateless design with automatic recovery
- **Scalability:** Supports distributed multi-node clusters with dozens of workers

The Controller's hub-and-spoke architecture enables FastChat to scale horizontally while maintaining a simple operational model, making it suitable for both development and production deployments.

**Sources:** [FastChat/README.md:1-320](), [FastChat/docs/commands/local_cluster.md:1-38]()

---

# Page: Model Workers

# Model Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/server_arch.png](FastChat/assets/server_arch.png)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)
- [FastChat/docs/vllm_integration.md](FastChat/docs/vllm_integration.md)

</details>



## Purpose and Scope

Model Workers are the computational backend components in FastChat's distributed serving architecture. They load and host language models, execute inference requests, and serve as the primary compute layer. Each worker process manages one or more LLM instances and registers itself with the [Controller](#3.1) to receive and process requests from frontend services.

This document covers worker types, architecture, configuration, and deployment patterns. For information about the Controller that orchestrates workers, see [Controller](#3.1). For details about the OpenAI-compatible API that routes requests to workers, see [OpenAI-Compatible API Server](#3.3).

---

## Worker Types

FastChat provides three distinct worker implementations, each optimized for different use cases:

### Standard Model Worker

The standard worker (`fastchat.serve.model_worker`) is the default implementation that loads models using the Hugging Face Transformers library. It provides broad model compatibility and supports various quantization schemes.

**Key characteristics:**
- Direct integration with Hugging Face `transformers`
- Support for 8-bit quantization via `--load-8bit`
- CPU offloading capability via `--cpu-offloading`
- Model parallelism across multiple GPUs via `--num-gpus`
- Device flexibility: CUDA, CPU, Metal (Mac), XPU (Intel)

**Usage:**
```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.5
```

Sources: [FastChat/README.md:190-193](), [FastChat/README.md:106-173]()

### vLLM Worker

The vLLM worker (`fastchat.serve.vllm_worker`) leverages the [vLLM engine](https://vllm.ai/) for high-performance inference with continuous batching and PagedAttention. It offers approximately 10x higher throughput compared to the standard worker.

**Key characteristics:**
- Continuous batching for improved GPU utilization
- PagedAttention memory optimization
- Significantly higher throughput (~10x)
- Drop-in replacement for standard worker
- Limited to models supported by vLLM

**Usage:**
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.3
```

Sources: [FastChat/docs/vllm_integration.md:1-21](), [FastChat/README.md:190-193]()

### Multi-Model Worker

The multi-model worker (`fastchat.serve.multi_model_worker`) hosts multiple models within a single worker process. This is particularly efficient for serving multiple PEFT (Parameter-Efficient Fine-Tuning) adapters that share base model weights.

**Key characteristics:**
- Hosts multiple models in one process
- Shared base weights for PEFT models
- Resource-efficient for model variants
- Configurable request limits per model via `--limit`

**Usage:**
```bash
python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 --model-name vicuna-7b \
  --model-path lmsys/fastchat-t5-3b-v1.0 --model-name fastchat-t5-3b \
  --controller http://localhost:21001
```

Sources: [FastChat/docs/commands/local_cluster.md:29-33](), [FastChat/README.md:213-219]()

---

## Worker Architecture

### Worker Lifecycle and Registration

The following diagram illustrates the complete lifecycle of a model worker from startup to request processing:

```mermaid
sequenceDiagram
    participant W as "Model Worker<br/>(model_worker.py)"
    participant C as "Controller<br/>(controller.py)"
    participant M as "Model<br/>(HuggingFace/vLLM)"
    participant API as "API Server"
    
    Note over W: Startup Phase
    W->>W: "Parse CLI arguments<br/>(--model-path, --port, etc)"
    W->>M: "Load model from disk/HF"
    M-->>W: "Model loaded in memory"
    
    Note over W,C: Registration Phase
    W->>C: "POST /register_worker<br/>{model_names, worker_addr, status}"
    C-->>W: "Registration confirmed"
    W->>C: "Periodic heartbeat<br/>(every 15s)"
    
    Note over W,API: Request Processing Phase
    API->>C: "Query available workers"
    C-->>API: "Return worker address"
    API->>W: "POST /worker_generate_stream<br/>{prompt, params}"
    W->>M: "Execute inference"
    M-->>W: "Generated tokens"
    W-->>API: "Stream response chunks"
```

**Registration Details:**

Workers register with the Controller by sending a POST request to the `/register_worker` endpoint. The registration payload includes:
- `worker_name`: Unique identifier for the worker instance
- `check_heart_beat`: Boolean indicating health check support
- `worker_status`: Current worker state and capabilities
- `model_names`: List of models hosted by this worker

Sources: [FastChat/README.md:183-210](), [FastChat/docs/commands/local_cluster.md:1-39]()

### Communication Protocol

Workers communicate with the Controller and API servers using HTTP-based RPC. The protocol supports both synchronous and streaming responses.

**Key Endpoints:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/worker_generate` | POST | Synchronous text generation |
| `/worker_generate_stream` | POST | Streaming text generation |
| `/worker_get_status` | GET | Retrieve worker health and load |
| `/model_details` | GET | Query model metadata |
| `/count_token` | POST | Token counting utility |
| `/worker_get_embeddings` | POST | Generate embeddings |

Sources: [FastChat/README.md:225-236]()

### Worker Types Comparison

```mermaid
graph TB
    subgraph "Worker Implementation Hierarchy"
        BaseWorker["Base Worker Interface"]
        
        StandardWorker["fastchat.serve.model_worker<br/>Standard Worker"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>vLLM Worker"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>Multi-Model Worker"]
        
        BaseWorker --> StandardWorker
        BaseWorker --> VLLMWorker
        BaseWorker --> MultiWorker
    end
    
    subgraph "Model Loading"
        HFLoader["HuggingFace Transformers<br/>AutoModelForCausalLM"]
        VLLMEngine["vLLM Engine<br/>LLM class"]
        
        StandardWorker --> HFLoader
        VLLMWorker --> VLLMEngine
        MultiWorker --> HFLoader
    end
    
    subgraph "Optimization Features"
        Quant["8-bit Quantization<br/>--load-8bit"]
        CPUOff["CPU Offloading<br/>--cpu-offloading"]
        MPar["Model Parallelism<br/>--num-gpus"]
        CBatch["Continuous Batching<br/>PagedAttention"]
        SharedWeights["Shared Base Weights<br/>PEFT Adapters"]
        
        StandardWorker -.-> Quant
        StandardWorker -.-> CPUOff
        StandardWorker -.-> MPar
        VLLMWorker -.-> CBatch
        MultiWorker -.-> SharedWeights
    end
```

Sources: [FastChat/README.md:190-219](), [FastChat/docs/vllm_integration.md:1-21]()

---

## Configuration

### Basic Configuration Options

All worker types share a common set of configuration parameters:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--model-path` | Path to model weights (local or HF repo) | Required | `lmsys/vicuna-7b-v1.5` |
| `--model-names` | Model identifier(s) for routing | Inferred from path | `vicuna-7b,vicuna-7b-v1.5` |
| `--controller` | Controller HTTP address | `http://localhost:21001` | `http://node-01:10002` |
| `--host` | Worker bind address | `localhost` | `0.0.0.0` |
| `--port` | Worker HTTP port | `21002` | `31000` |
| `--worker-address` | Public worker address for registration | `http://localhost:PORT` | `http://$(hostname):31000` |

Sources: [FastChat/README.md:190-219](), [FastChat/docs/commands/local_cluster.md:1-39]()

### GPU Allocation Strategies

Workers can be configured to use GPUs in several ways:

**Single GPU:**
```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5
```

**Model Parallelism (Multiple GPUs):**
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --num-gpus 2
```

**Explicit GPU Memory Limits:**
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --num-gpus 2 \
  --max-gpu-memory 8GiB
```

**vLLM with Multiple GPUs:**
```bash
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --num-gpus 2
```

Sources: [FastChat/README.md:114-127](), [FastChat/docs/commands/local_cluster.md:9-11]()

### Network Configuration

When deploying workers in a distributed environment, proper network configuration is critical:

**Worker Address Resolution:**
Workers must advertise an address that the Controller and API servers can reach. Use `--worker-address` to specify the public address:

```bash
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000
```

The `$(hostname)` substitution ensures the worker registers with its actual network hostname rather than `localhost`.

Sources: [FastChat/docs/commands/local_cluster.md:6-7]()

### Device-Specific Configuration

**CPU-Only Mode:**
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --device cpu
```

**Apple Metal (Mac):**
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --device mps \
  --load-8bit
```

**Intel XPU:**
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --device xpu
```

Sources: [FastChat/README.md:129-153]()

---

## Deployment Patterns

### Single-Node Multi-Worker Deployment

Multiple workers can run on a single machine, each serving different models or model variants:

```mermaid
graph TB
    subgraph "Single Node: GPU Server"
        Controller["Controller Process<br/>port 21001"]
        
        subgraph "GPU 0"
            W1["Worker 1<br/>vicuna-7b<br/>port 31000"]
        end
        
        subgraph "GPU 1"
            W2["Worker 2<br/>fastchat-t5-3b<br/>port 31001"]
        end
        
        subgraph "GPU 2 + 3"
            W3["Worker 3<br/>vicuna-33b<br/>port 31002<br/>--num-gpus 2"]
        end
    end
    
    W1 -.->|"Register & Heartbeat"| Controller
    W2 -.->|"Register & Heartbeat"| Controller
    W3 -.->|"Register & Heartbeat"| Controller
```

**Example Commands:**

```bash
# Controller
python3 -m fastchat.serve.controller

# Worker 1: GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --port 31000 --worker http://localhost:31000

# Worker 2: GPU 1  
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --port 31001 --worker http://localhost:31001

# Worker 3: GPU 2,3
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --num-gpus 2 \
  --port 31002 --worker http://localhost:31002
```

Sources: [FastChat/README.md:213-219]()

### Multi-Node Distributed Deployment

In production environments, workers are typically distributed across multiple GPU nodes for scalability:

```mermaid
graph TB
    subgraph "Control Plane: node-01"
        Controller["Controller<br/>node-01:10002"]
    end
    
    subgraph "Data Plane: node-01"
        W1_1["vLLM Worker<br/>vicuna-13b<br/>:31000 GPU0"]
        W1_2["vLLM Worker<br/>vicuna-13b<br/>:31001 GPU1"]
        W1_3["vLLM Worker<br/>vicuna-33b<br/>:31002 GPU2-3"]
    end
    
    subgraph "Data Plane: node-02"
        W2_1["vLLM Worker<br/>llama-2-13b<br/>:31000 GPU0"]
        W2_2["vLLM Worker<br/>llama-2-7b<br/>:31002 GPU2"]
        W2_3["vLLM Worker<br/>wizardlm-13b<br/>:31003 GPU3"]
    end
    
    subgraph "Data Plane: node-03"
        W3_1["vLLM Worker<br/>mpt-30b<br/>:31000 GPU0-1"]
        W3_2["vLLM Worker<br/>guanaco-33b<br/>:31002 GPU2-3"]
    end
    
    subgraph "Data Plane: node-04"
        W4_1["Multi-Model Worker<br/>RWKV-14B + fastchat-t5<br/>:31000 GPU0"]
        W4_2["Multi-Model Worker<br/>oasst-12b + mpt-7b<br/>:31001 GPU1"]
        W4_3["Multi-Model Worker<br/>vicuna-7b + chatglm-6b<br/>:31002 GPU2"]
    end
    
    W1_1 -.->|"http://node-01:10002"| Controller
    W1_2 -.->|"http://node-01:10002"| Controller
    W1_3 -.->|"http://node-01:10002"| Controller
    W2_1 -.->|"http://node-01:10002"| Controller
    W2_2 -.->|"http://node-01:10002"| Controller
    W2_3 -.->|"http://node-01:10002"| Controller
    W3_1 -.->|"http://node-01:10002"| Controller
    W3_2 -.->|"http://node-01:10002"| Controller
    W4_1 -.->|"http://node-01:10002"| Controller
    W4_2 -.->|"http://node-01:10002"| Controller
    W4_3 -.->|"http://node-01:10002"| Controller
```

**Key Implementation Details:**

1. **Controller Placement:** Single controller on node-01 acts as central registry
2. **Worker Distribution:** Workers spread across 4 nodes with different model configurations
3. **Network Addressing:** All workers use `--worker-address http://$(hostname):PORT` for proper registration
4. **GPU Allocation:** Explicit via `CUDA_VISIBLE_DEVICES` or `--num-gpus`
5. **Model Variety:** Mix of standard workers, vLLM workers, and multi-model workers

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

### Multi-Model Worker Configuration

Multi-model workers are particularly useful for serving multiple model variants or PEFT adapters:

```bash
python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4
```

The `--limit 4` parameter restricts each model to 4 concurrent requests, ensuring fair resource distribution.

Sources: [FastChat/docs/commands/local_cluster.md:29-33]()

---

## Testing Worker Connectivity

After deploying workers, verify proper registration and connectivity:

```bash
python3 -m fastchat.serve.test_message \
  --model-name vicuna-13b \
  --controller http://localhost:10002
```

This command sends a test message through the Controller to the specified model worker and displays the response, confirming the entire request path is functional.

Sources: [FastChat/docs/commands/local_cluster.md:35-38](), [FastChat/README.md:196-200]()

---

## Performance Considerations

### Worker Type Selection

| Use Case | Recommended Worker | Rationale |
|----------|-------------------|-----------|
| High throughput serving | vLLM Worker | ~10x throughput via continuous batching |
| Broad model compatibility | Standard Worker | Supports all Hugging Face models |
| Multiple PEFT adapters | Multi-Model Worker | Shared base weights, memory efficient |
| Limited GPU memory | Standard Worker with quantization | `--load-8bit` reduces memory by ~50% |
| Multi-GPU inference | vLLM Worker or Standard Worker | vLLM for throughput, Standard for flexibility |

### Memory Optimization

**8-bit Quantization:**
Reduces memory usage by approximately 50% with minimal quality degradation:
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --load-8bit
```

**CPU Offloading:**
Offloads weights that don't fit in GPU VRAM to CPU RAM (Linux only):
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --load-8bit \
  --cpu-offloading
```

Sources: [FastChat/README.md:155-167]()

---

## Advanced Topics

### Custom Tokenizers

Some models require specific tokenizer configurations. Override the default tokenizer:

```bash
python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --tokenizer hf-internal-testing/llama-tokenizer
```

Sources: [FastChat/docs/vllm_integration.md:17-20](), [FastChat/docs/commands/local_cluster.md:15-16]()

### Ray Integration for Multi-GPU vLLM

For vLLM workers using multiple GPUs on the same node, Ray must be initialized:

```bash
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --num-gpus 2
```

Sources: [FastChat/docs/commands/local_cluster.md:9-11]()

### Model Name Aliases

Workers can register multiple names for the same model to support different API conventions:

```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-names vicuna-7b,vicuna-7b-v1.5,vicuna
```

This allows clients to request the model using any of these names.

Sources: [FastChat/README.md:190-219]()

---

# Page: OpenAI-Compatible API Server

# OpenAI-Compatible API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/server_arch.png](FastChat/assets/server_arch.png)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



## Purpose and Scope

The OpenAI-Compatible API Server (`fastchat.serve.openai_api_server`) is a RESTful API service that provides drop-in replacement functionality for OpenAI's API endpoints. It allows external clients to interact with FastChat-hosted models using the same interface as OpenAI's API, enabling compatibility with tools like the `openai-python` SDK, LangChain, and other applications built for OpenAI's API.

This document covers the architecture, implementation, and configuration of the API server component. For information about the Controller that manages model workers, see [Controller](#3.1). For details on model worker implementations, see [Model Workers](#3.2). For complete API endpoint specifications and usage examples, see [OpenAI-Compatible API](#8.1). For integration with specific frameworks, see [LangChain Integration](#9.1) and [OpenAI SDK Compatibility](#9.2).

---

## Architecture Overview

The OpenAI-Compatible API Server functions as a translation layer between external API clients and FastChat's internal serving infrastructure. It exposes HTTP endpoints that mimic OpenAI's API format while internally routing requests through the Controller to appropriate model workers.

### API Server in the Serving Stack

```mermaid
graph TB
    subgraph "External Clients"
        OpenAISDK["openai-python SDK"]
        cURL["cURL / HTTP Clients"]
        LangChain["LangChain Applications"]
    end
    
    subgraph "FastChat API Server"
        APIServer["openai_api_server.py<br/>:8000"]
        
        subgraph "Endpoint Handlers"
            ModelsEP["/v1/models"]
            ChatEP["/v1/chat/completions"]
            CompletionEP["/v1/completions"]
            EmbedEP["/v1/embeddings"]
        end
    end
    
    subgraph "Control Plane"
        Controller["Controller<br/>:21001<br/>Worker Registry"]
    end
    
    subgraph "Model Workers"
        Worker1["model_worker<br/>Model A<br/>:31000"]
        Worker2["model_worker<br/>Model B<br/>:31001"]
        WorkerN["vllm_worker<br/>Model N<br/>:31002"]
    end
    
    OpenAISDK --> APIServer
    cURL --> APIServer
    LangChain --> APIServer
    
    APIServer --> ModelsEP
    APIServer --> ChatEP
    APIServer --> CompletionEP
    APIServer --> EmbedEP
    
    ModelsEP -->|"list_models()"| Controller
    ChatEP -->|"get_worker_address()"| Controller
    CompletionEP -->|"get_worker_address()"| Controller
    EmbedEP -->|"get_worker_address()"| Controller
    
    ChatEP -->|HTTP POST| Worker1
    CompletionEP -->|HTTP POST| Worker2
    EmbedEP -->|HTTP POST| WorkerN
    
    Worker1 -.->|"register_worker()"| Controller
    Worker2 -.->|"register_worker()"| Controller
    WorkerN -.->|"register_worker()"| Controller
```

**Sources:** [FastChat/README.md:226-229](), [FastChat/docs/openai_api.md:11-28]()

---

## Component Structure

The API server is implemented as a FastAPI application that provides RESTful endpoints. The server architecture consists of request handlers, protocol adapters, and client interfaces for communicating with the Controller and model workers.

### Core Components

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| **FastAPI Application** | HTTP server framework | Route handling, request validation, response serialization |
| **Protocol Adapters** | Format conversion | Translate OpenAI API format ↔ FastChat internal format |
| **Controller Client** | Control plane communication | Query available models, obtain worker addresses |
| **Worker Client** | Data plane communication | Send generation/embedding requests to workers |
| **Streaming Handler** | Server-sent events | Stream token-by-token responses for chat/completion endpoints |

### Main Entry Point

```mermaid
graph LR
    CLI["python3 -m fastchat.serve.openai_api_server"]
    
    subgraph "fastchat/serve/openai_api_server.py"
        Main["main()"]
        ArgParser["ArgumentParser"]
        AppInit["create_app()"]
        UvicornServer["uvicorn.run()"]
    end
    
    CLI --> Main
    Main --> ArgParser
    ArgParser -->|"--host<br/>--port<br/>--controller-address<br/>--api-keys"| AppInit
    AppInit --> UvicornServer
    
    UvicornServer -->|"Listens on<br/>host:port"| HTTPServer["HTTP Server<br/>Default: localhost:8000"]
```

**Sources:** [FastChat/docs/openai_api.md:24-28]()

---

## Request Flow

The API server processes requests through a multi-stage pipeline that validates input, discovers the appropriate worker, forwards the request, and streams or returns the response.

### Request Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as External Client
    participant API as openai_api_server
    participant Controller as Controller
    participant Worker as model_worker
    
    Client->>API: POST /v1/chat/completions<br/>{model, messages, stream}
    
    Note over API: 1. Validate Request<br/>Parse JSON, check auth
    
    API->>Controller: GET /get_worker_address<br/>?model=vicuna-7b-v1.3
    Controller-->>API: {"address": "http://localhost:31000"}
    
    Note over API: 2. Select Worker<br/>Based on model name
    
    API->>Worker: POST /worker_generate_stream<br/>{prompt, params}
    
    alt Streaming Response (stream=true)
        Worker-->>API: SSE: data: {text: "Hello"}
        API-->>Client: SSE: data: {choices: [...]}
        Worker-->>API: SSE: data: {text: " world"}
        API-->>Client: SSE: data: {choices: [...]}
        Worker-->>API: SSE: data: [DONE]
        API-->>Client: SSE: data: [DONE]
    else Non-Streaming (stream=false)
        Worker-->>API: {text: "Hello world", usage: {...}}
        Note over API: 3. Format Response<br/>Convert to OpenAI format
        API-->>Client: {choices: [...], usage: {...}}
    end
```

**Sources:** [FastChat/docs/openai_api.md:41-63]()

---

## Endpoint Implementations

The API server implements four primary OpenAI-compatible endpoints. Each endpoint translates the OpenAI request format to FastChat's internal protocol and converts responses back to OpenAI format.

### Supported Endpoints

#### 1. List Models: `/v1/models`

Returns a list of available models registered with the Controller.

**Request Format:**
```http
GET /v1/models
```

**Response Format (OpenAI-compatible):**
```json
{
  "object": "list",
  "data": [
    {
      "id": "vicuna-7b-v1.3",
      "object": "model",
      "created": 1686935002,
      "owned_by": "fastchat"
    }
  ]
}
```

#### 2. Chat Completions: `/v1/chat/completions`

Processes multi-turn conversations with messages in OpenAI's chat format.

**Key Parameters:**
- `model`: Model identifier (e.g., "vicuna-7b-v1.3")
- `messages`: Array of message objects with `role` and `content`
- `temperature`, `top_p`, `max_tokens`: Generation parameters
- `stream`: Boolean flag for token-by-token streaming

**Example Request:**
```json
{
  "model": "vicuna-7b-v1.3",
  "messages": [
    {"role": "user", "content": "Hello! What is your name?"}
  ],
  "temperature": 0.7,
  "stream": false
}
```

#### 3. Text Completions: `/v1/completions`

Generates completions for text prompts without conversation structure.

**Key Parameters:**
- `model`: Model identifier
- `prompt`: Text string or array of strings
- `temperature`, `top_p`, `max_tokens`: Generation parameters
- `stream`: Boolean flag for streaming

**Example Request:**
```json
{
  "model": "vicuna-7b-v1.3",
  "prompt": "Once upon a time",
  "max_tokens": 64,
  "temperature": 0.5
}
```

#### 4. Embeddings: `/v1/embeddings`

Generates vector embeddings for input text.

**Key Parameters:**
- `model`: Model identifier
- `input`: String or array of strings to embed

**Example Request:**
```json
{
  "model": "vicuna-7b-v1.3",
  "input": "Hello world!"
}
```

### Endpoint Summary Table

| Endpoint | Method | Streaming Support | Primary Use Case |
|----------|--------|-------------------|------------------|
| `/v1/models` | GET | No | Model discovery |
| `/v1/chat/completions` | POST | Yes | Multi-turn conversations |
| `/v1/completions` | POST | Yes | Single-turn text generation |
| `/v1/embeddings` | POST | No | Vector embeddings for RAG/search |

**Sources:** [FastChat/docs/openai_api.md:6-9](), [FastChat/docs/openai_api.md:70-105]()

---

## Protocol Translation

The API server performs bidirectional translation between OpenAI's API format and FastChat's internal worker protocol.

### Format Conversion Flow

```mermaid
graph LR
    subgraph "Client → Worker"
        OpenAIReq["OpenAI Request<br/>{messages: [...],<br/>temperature: 0.7}"]
        Adapter1["Protocol Adapter"]
        WorkerReq["Worker Request<br/>{prompt: '...',<br/>params: {...}}"]
        
        OpenAIReq --> Adapter1
        Adapter1 -->|"apply_chat_template()<br/>extract_params()"| WorkerReq
    end
    
    subgraph "Worker → Client"
        WorkerResp["Worker Response<br/>{text: '...',<br/>usage: {...}}"]
        Adapter2["Response Formatter"]
        OpenAIResp["OpenAI Response<br/>{choices: [...],<br/>usage: {...}}"]
        
        WorkerResp --> Adapter2
        Adapter2 -->|"format_response()<br/>add_metadata()"| OpenAIResp
    end
```

### Key Translation Tasks

1. **Message Format Conversion**: Convert OpenAI's `messages` array to a single prompt string using the model's conversation template
2. **Parameter Mapping**: Map OpenAI parameter names to FastChat worker parameters
3. **Response Structuring**: Wrap worker outputs in OpenAI's `choices` array format
4. **Metadata Addition**: Add fields like `id`, `object`, `created`, `model` to match OpenAI format
5. **Usage Statistics**: Calculate and format token usage information

**Sources:** [FastChat/docs/openai_api.md:41-63]()

---

## Configuration and Deployment

The API server accepts multiple command-line arguments for configuration. It must be deployed alongside a running Controller and at least one model worker.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Standard Deployment"
        Step1["1. Launch Controller<br/>python3 -m fastchat.serve.controller"]
        Step2["2. Launch Model Worker(s)<br/>python3 -m fastchat.serve.model_worker<br/>--model-path MODEL"]
        Step3["3. Launch API Server<br/>python3 -m fastchat.serve.openai_api_server<br/>--host HOST --port PORT"]
    end
    
    subgraph "Runtime Components"
        Controller21001["Controller :21001"]
        Worker31000["Worker :31000"]
        APIServer8000["API Server :8000"]
    end
    
    Step1 -.-> Controller21001
    Step2 -.-> Worker31000
    Step3 -.-> APIServer8000
    
    APIServer8000 -->|HTTP| Controller21001
    APIServer8000 -->|HTTP| Worker31000
```

### Command-Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | `localhost` | Hostname to bind the API server |
| `--port` | `8000` | Port number for the API server |
| `--controller-address` | `http://localhost:21001` | Controller URL for worker discovery |
| `--api-keys` | `None` | Optional API keys for authentication (comma-separated) |
| `--allow-credentials` | `False` | Enable CORS credentials |
| `--allowed-origins` | `["*"]` | CORS allowed origins |
| `--allowed-methods` | `["*"]` | CORS allowed methods |
| `--allowed-headers` | `["*"]` | CORS allowed headers |

### Basic Deployment Example

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Model Worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# Terminal 3: API Server
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

### Multi-Model Deployment

For serving multiple models, register additional workers with different model paths:

```bash
# Worker 1
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --port 31000 --worker http://localhost:31000

# Worker 2
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --port 31001 --worker http://localhost:31001
```

**Sources:** [FastChat/docs/openai_api.md:12-28](), [FastChat/README.md:214-219]()

---

## Environment Variables

The API server's behavior can be tuned using environment variables to handle specific deployment scenarios.

### Available Environment Variables

#### `FASTCHAT_WORKER_API_TIMEOUT`

Controls the maximum time (in seconds) the API server waits for a worker response before timing out.

**Default:** `100` seconds

**Usage:**
```bash
export FASTCHAT_WORKER_API_TIMEOUT=200
python3 -m fastchat.serve.openai_api_server
```

**When to Adjust:** Increase this value for:
- Slower hardware configurations
- Large models with high latency
- Long-context generation requests
- Initial model loading delays

#### `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE`

Sets the batch size for embedding generation requests to manage GPU memory usage.

**Default:** System-dependent (typically larger batches)

**Usage:**
```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
python3 -m fastchat.serve.openai_api_server
```

**When to Adjust:** Reduce this value when:
- Encountering OOM (Out of Memory) errors during embedding generation
- Working with limited GPU memory
- Processing very long input texts

### Environment Variable Summary

| Variable | Purpose | When to Modify |
|----------|---------|----------------|
| `FASTCHAT_WORKER_API_TIMEOUT` | Request timeout duration | Slow models, limited hardware, long generations |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Embedding batch size | OOM errors, memory constraints |

**Sources:** [FastChat/docs/openai_api.md:129-143]()

---

## Authentication

The API server supports optional API key authentication to restrict access to authorized clients.

### Configuring API Keys

API keys are specified at server startup using the `--api-keys` flag:

```bash
python3 -m fastchat.serve.openai_api_server \
    --host localhost \
    --port 8000 \
    --api-keys sk-key1,sk-key2,sk-key3
```

### Client Authentication

When API keys are configured, clients must include the key in their requests:

**Using openai-python SDK:**
```python
import openai

openai.api_key = "sk-key1"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

**Using cURL:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-key1" \
  -d '{"model": "vicuna-7b-v1.3", "messages": [...]}'
```

### Authentication Behavior

| Scenario | Behavior |
|----------|----------|
| No `--api-keys` flag | Authentication disabled; all requests accepted |
| `--api-keys` provided | Authentication required; requests without valid keys rejected |
| Invalid or missing key | HTTP 401 Unauthorized response |

**Sources:** [FastChat/docs/openai_api.md:43-46]()

---

## Streaming Implementation

The API server supports Server-Sent Events (SSE) for streaming token-by-token responses, enabling real-time output display in client applications.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as API Server
    participant Worker
    
    Client->>APIServer: POST /v1/chat/completions<br/>{stream: true}
    
    Note over APIServer: Set response headers<br/>Content-Type: text/event-stream
    
    APIServer->>Worker: POST /worker_generate_stream
    
    loop Token Generation
        Worker-->>APIServer: SSE chunk: {text: "token"}
        Note over APIServer: Wrap in OpenAI format
        APIServer-->>Client: data: {"choices":[{"delta":{"content":"token"}}]}<br/>
    end
    
    Worker-->>APIServer: SSE: [DONE]
    APIServer-->>Client: data: [DONE]<br/>
    
    Note over Client: Connection closed
```

### Streaming Response Format

Each SSE chunk follows OpenAI's streaming format:

```
data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1234567890,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":"Hello"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1234567890,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":" world"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1234567890,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}

data: [DONE]
```

### Streaming Support by Endpoint

| Endpoint | Streaming Supported | SSE Format |
|----------|---------------------|------------|
| `/v1/chat/completions` | ✓ Yes | OpenAI chat completion chunks |
| `/v1/completions` | ✓ Yes | OpenAI completion chunks |
| `/v1/embeddings` | ✗ No | N/A (single response) |
| `/v1/models` | ✗ No | N/A (list response) |

**Sources:** [FastChat/docs/openai_api.md:65]()

---

## Integration with Controller

The API server maintains a stateless connection to the Controller, querying it for worker addresses on each request. This design enables dynamic worker registration and load balancing.

### Controller Communication Pattern

```mermaid
graph TB
    subgraph "API Server Operations"
        ListModels["List Models Request"]
        GenRequest["Generation Request"]
    end
    
    subgraph "Controller Queries"
        Q1["GET /list_models"]
        Q2["GET /get_worker_address?model=MODEL"]
    end
    
    subgraph "Controller State"
        Registry["Worker Registry<br/>{model: worker_addr, ...}"]
    end
    
    ListModels --> Q1
    Q1 --> Registry
    Registry -->|"Return all models"| ListModels
    
    GenRequest --> Q2
    Q2 --> Registry
    Registry -->|"Return worker address"| GenRequest
    GenRequest -->|"Forward request"| Worker["Selected Worker"]
```

### Worker Discovery Process

1. **Client Request**: API server receives request with `model` parameter
2. **Controller Query**: API server queries Controller for worker address: `GET /get_worker_address?model={model_name}`
3. **Address Resolution**: Controller returns worker URL from its registry
4. **Request Forwarding**: API server forwards generation request to worker
5. **Response Relay**: API server receives worker response and formats for client

### Stateless Design Benefits

- **Dynamic Scaling**: Workers can be added/removed without restarting API server
- **Fault Tolerance**: Failed workers automatically deregistered by Controller
- **Load Distribution**: Controller can implement load balancing across multiple workers serving the same model
- **Simplified Deployment**: API server requires no persistent state or configuration updates

**Sources:** [FastChat/docs/openai_api.md:12-22]()

---

## Error Handling

The API server implements comprehensive error handling to provide meaningful feedback for various failure scenarios.

### Common Error Scenarios

| Error Type | HTTP Status | Cause | Resolution |
|------------|-------------|-------|------------|
| Invalid API Key | 401 Unauthorized | Missing or incorrect authentication | Provide valid API key in request |
| Model Not Found | 404 Not Found | Requested model not registered | Check available models via `/v1/models` |
| Worker Timeout | 504 Gateway Timeout | Worker response exceeds timeout | Increase `FASTCHAT_WORKER_API_TIMEOUT` |
| Invalid Request | 400 Bad Request | Malformed JSON or missing required fields | Validate request format |
| Worker Unavailable | 503 Service Unavailable | No workers available for model | Start model worker for requested model |
| OOM Error | 500 Internal Server Error | Worker memory exceeded | Reduce batch size or use quantization |

### Error Response Format

Errors follow OpenAI's error response structure:

```json
{
  "error": {
    "message": "Model 'unknown-model' not found",
    "type": "invalid_request_error",
    "param": "model",
    "code": "model_not_found"
  }
}
```

**Sources:** [FastChat/docs/openai_api.md:129-143]()

---

## Performance Considerations

The API server's performance depends on proper configuration and understanding of the request flow bottlenecks.

### Performance Factors

```mermaid
graph LR
    subgraph "Performance Bottlenecks"
        Network["Network Latency<br/>API ↔ Controller ↔ Worker"]
        ModelLoad["Model Inference Time<br/>Worker GPU processing"]
        Serialization["Request/Response<br/>JSON serialization"]
        Streaming["SSE Overhead<br/>Token-by-token transmission"]
    end
    
    subgraph "Optimization Strategies"
        O1["Use vLLM workers<br/>Continuous batching"]
        O2["Enable model quantization<br/>GPTQ/AWQ 4-bit"]
        O3["Co-locate components<br/>Reduce network hops"]
        O4["Tune batch sizes<br/>Balance throughput/latency"]
    end
    
    Network -.->|"Reduce hops"| O3
    ModelLoad -.->|"Faster inference"| O1
    ModelLoad -.->|"Lower memory"| O2
    Streaming -.->|"Larger chunks"| O4
```

### Best Practices

1. **Use vLLM Workers**: For high-throughput scenarios, use `fastchat.serve.vllm_worker` instead of standard workers (see [vLLM Integration](#4.5))
2. **Co-locate Services**: Deploy API server, Controller, and workers on the same network to minimize latency
3. **Configure Timeouts**: Set `FASTCHAT_WORKER_API_TIMEOUT` based on expected model response times
4. **Monitor Resource Usage**: Track GPU memory, CPU usage, and network bandwidth
5. **Enable Quantization**: Use GPTQ or AWQ quantization for memory-constrained deployments (see [Model Quantization](#4.4))

### Throughput vs Latency Tradeoffs

| Configuration | Throughput | Latency | Use Case |
|---------------|------------|---------|----------|
| Standard Worker | Low-Medium | Medium | Development, small-scale |
| vLLM Worker | High | Low | Production, high concurrency |
| Multi-Worker | High | Medium | Multiple models, load distribution |
| Quantized Models | Medium-High | Low-Medium | Memory-limited hardware |

**Sources:** [FastChat/docs/openai_api.md:129-143]()

---

## Testing the API Server

The FastChat repository includes test utilities to verify API server functionality.

### Test Script Location

The main test script is located at [tests/test_openai_api.py]() and demonstrates both non-streaming and streaming API usage.

### Running Tests

```bash
# Ensure all components are running:
# 1. Controller
# 2. At least one model worker
# 3. API server

# Run the test suite
python3 tests/test_openai_api.py
```

### Manual Testing with cURL

```bash
# Test models endpoint
curl http://localhost:8000/v1/models

# Test chat completion
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Hello!"}],
    "stream": false
  }'

# Test streaming chat completion
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Count to 5"}],
    "stream": true
  }'
```

**Sources:** [FastChat/docs/openai_api.md:65](), [FastChat/docs/openai_api.md:70-95]()

---

## Future Enhancements

The FastChat team has identified several features for future implementation to achieve fuller OpenAI API compatibility.

### Planned Features

| Feature | Status | Description |
|---------|--------|-------------|
| `logprobs` parameter | Planned | Return log probabilities for generated tokens |
| `logit_bias` parameter | Planned | Bias specific tokens during generation |
| `user` parameter | Planned | User identification for tracking |
| `presence_penalty` | Planned | Penalty for token repetition |
| `frequency_penalty` | Planned | Penalty for frequent tokens |
| Model details API | Planned | Enhanced model metadata (permissions, owner, creation time) |
| Edits API | Planned | `/v1/edits` endpoint for text editing |
| Rate limiting | Planned | Per-user/per-key rate limits |

**Sources:** [FastChat/docs/openai_api.md:145-151]()

---

# Page: Web Server (Gradio)

# Web Server (Gradio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/screenshot_gui.png](FastChat/assets/screenshot_gui.png)
- [FastChat/docs/commands/webserver.md](FastChat/docs/commands/webserver.md)

</details>



The Gradio Web Server provides a browser-based user interface for interacting with language models served by FastChat. It acts as the frontend layer that communicates with the Controller to route user requests to appropriate model workers.

This page covers the Gradio-based web interface implementation. For information about the programmatic API interface, see [OpenAI-Compatible API Server](#3.3). For details on the Controller that coordinates web servers and workers, see [Controller](#3.1). For the arena-specific evaluation interface, see [Chatbot Arena](#6.1).

## Purpose and Scope

The Gradio Web Server (`fastchat.serve.gradio_web_server`) converts user browser interactions into model inference requests. It handles:

- Rendering chat interfaces using the Gradio library
- Managing conversation state and history
- Communicating with the Controller to discover and invoke models
- Streaming model responses back to the browser
- Supporting both single-model chat and multi-model comparison interfaces

Sources: [FastChat/README.md:175-210](), [FastChat/docs/commands/webserver.md:1-83]()

## Architecture Overview

The Gradio Web Server operates as an independent service that sits between users and the FastChat backend infrastructure:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
    end
    
    subgraph "Gradio Web Server"
        GradioSingle["gradio_web_server<br/>Port: 7860<br/>Single Model Chat"]
        GradioMulti["gradio_web_server_multi<br/>Port: 7860<br/>Multi-Model + Arena"]
    end
    
    subgraph "Backend Services"
        Controller["Controller<br/>Port: 21001<br/>Worker Registry"]
    end
    
    subgraph "Model Workers"
        Worker1["model_worker<br/>Port: 31000"]
        Worker2["model_worker<br/>Port: 31001"]
        WorkerN["..."]
    end
    
    subgraph "External APIs"
        OpenAI["OpenAI GPT-4<br/>OPENAI_API_KEY"]
        Anthropic["Anthropic Claude<br/>ANTHROPIC_API_KEY"]
    end
    
    Browser -->|"HTTP"| GradioSingle
    Browser -->|"HTTP"| GradioMulti
    
    GradioSingle -->|"get_worker_address<br/>generate_stream"| Controller
    GradioMulti -->|"get_worker_address<br/>generate_stream"| Controller
    
    Controller -->|"RPC"| Worker1
    Controller -->|"RPC"| Worker2
    Controller -->|"RPC"| WorkerN
    
    GradioMulti -.->|"--add-chatgpt<br/>--add-claude"| OpenAI
    GradioMulti -.->|"--add-chatgpt<br/>--add-claude"| Anthropic
```

**Web Server Communication Flow**

The Gradio server does not communicate directly with model workers. Instead, it queries the Controller to obtain worker addresses and then makes streaming requests to those workers through the Controller's routing layer.

Sources: [FastChat/README.md:179-180](), [FastChat/docs/commands/webserver.md:20-30]()

## Web Server Variants

FastChat provides two Gradio web server implementations:

| Module | Primary Use Case | Key Features |
|--------|------------------|--------------|
| `fastchat.serve.gradio_web_server` | Single-model chat interface | Simple chat UI, model selection dropdown, conversation history |
| `fastchat.serve.gradio_web_server_multi` | Multi-model comparison and Arena | Multiple tabs, side-by-side comparison, anonymous battles, leaderboard integration |

### Single-Model Web Server

The basic web server (`gradio_web_server`) provides a straightforward chat interface:

```mermaid
graph LR
    User["User Input"]
    Gradio["gradio_web_server"]
    Dropdown["Model Selector"]
    Controller["Controller API"]
    
    User -->|"Enter message"| Gradio
    Dropdown -->|"Select model"| Gradio
    Gradio -->|"POST /get_worker_address"| Controller
    Gradio -->|"POST /worker_generate_stream"| Controller
    Controller -->|"Streamed tokens"| Gradio
    Gradio -->|"Display response"| User
```

**Launch Command:**
```bash
python3 -m fastchat.serve.gradio_web_server
```

Sources: [FastChat/README.md:202-210]()

### Multi-Model Web Server with Arena

The multi-model server (`gradio_web_server_multi`) extends the single-model interface with additional tabs for model comparison and competitive evaluation:

```mermaid
graph TB
    subgraph "gradio_web_server_multi Tabs"
        SingleTab["Single Model Tab<br/>One model at a time"]
        ChatbotTab["Chatbot Arena Tab<br/>Anonymous A/B battles"]
        SideBySideTab["Side-by-Side Tab<br/>Named model comparison"]
        LeaderboardTab["Leaderboard Tab<br/>ELO rankings display"]
    end
    
    subgraph "Data Sources"
        ELOFile["--elo<br/>elo_results.pkl"]
        LeaderboardCSV["--leaderboard-table-file<br/>leaderboard_table.csv"]
    end
    
    LeaderboardTab -->|"Reads"| ELOFile
    LeaderboardTab -->|"Reads"| LeaderboardCSV
    ChatbotTab -.->|"Logs battles"| BattleLogs["Battle Logs<br/>gs://fastchat_logs"]
```

**Launch Command:**
```bash
python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --concurrency 10 \
    --elo ~/elo_results/elo_results_20230619.pkl \
    --leaderboard-table-file ~/elo_results/leaderboard_table_20230619.csv
```

Sources: [FastChat/README.md:220-223](), [FastChat/docs/commands/webserver.md:30]()

## Launch Process

### Prerequisites

Before launching the Gradio web server, ensure the following components are running:

1. **Controller** - Must be running and accessible at its designated port (default: 21001)
2. **Model Workers** - At least one worker must be registered with the Controller

```mermaid
sequenceDiagram
    participant Admin
    participant Controller
    participant Worker
    participant GradioServer
    participant Browser
    
    Admin->>Controller: python3 -m fastchat.serve.controller
    Note over Controller: Listening on port 21001
    
    Admin->>Worker: python3 -m fastchat.serve.model_worker
    Worker->>Controller: Register worker with model metadata
    Note over Controller: Worker registered
    
    Admin->>GradioServer: python3 -m fastchat.serve.gradio_web_server
    Note over GradioServer: Initialize Gradio interface
    GradioServer->>Controller: Query available models
    Controller->>GradioServer: Return model list
    Note over GradioServer: Running on port 7860
    
    Browser->>GradioServer: Open http://localhost:7860
    GradioServer->>Browser: Render chat interface
```

### Step-by-Step Launch

1. **Launch Controller:**
```bash
python3 -m fastchat.serve.controller
```
Wait for message: "Uvicorn running on http://0.0.0.0:21001"

2. **Launch Model Worker:**
```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```
Wait for message: "Uvicorn running on ..." and successful registration to controller

3. **Verify Worker Registration:**
```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.3
```
You should see a successful response from the model

4. **Launch Gradio Web Server:**
```bash
python3 -m fastchat.serve.gradio_web_server
```
Wait for message: "Running on local URL: http://127.0.0.1:7860"

5. **Access Interface:**
Open browser to `http://localhost:7860`

Sources: [FastChat/README.md:182-210](), [FastChat/docs/commands/webserver.md:20-30]()

## Configuration Options

### Common Command-Line Arguments

Both `gradio_web_server` and `gradio_web_server_multi` support various command-line arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--controller` | str | `http://localhost:21001` | Controller URL |
| `--host` | str | `0.0.0.0` | Host to bind the web server |
| `--port` | int | `7860` | Port to serve on |
| `--concurrency` | int | `10` | Maximum concurrent requests |
| `--share` | flag | `False` | Create public Gradio share link |
| `--model-list-mode` | str | `once` | Model list refresh mode: `once`, `reload` |
| `--moderate` | flag | `False` | Enable moderation filtering |

### Multi-Model Server Specific Options

The `gradio_web_server_multi` module accepts additional arguments for external model integration and arena features:

| Argument | Type | Description |
|----------|------|-------------|
| `--add-chatgpt` | flag | Add OpenAI ChatGPT models (requires `OPENAI_API_KEY`) |
| `--add-claude` | flag | Add Anthropic Claude models (requires `ANTHROPIC_API_KEY`) |
| `--add-palm` | flag | Add Google PaLM models (requires API key) |
| `--anony-only` | flag | Enable anonymous-only mode for arena |
| `--elo` | path | Path to ELO results pickle file |
| `--leaderboard-table-file` | path | Path to leaderboard CSV file |
| `--register-openai-compatible-models` | str | Register additional OpenAI-compatible models |

### Example: Full Production Configuration

```bash
# Set API keys for external models
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

# Launch multi-model server with all features
python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --host 0.0.0.0 \
    --port 7860 \
    --concurrency 10 \
    --add-chatgpt \
    --add-claude \
    --add-palm \
    --anony-only \
    --elo ~/elo_results/elo_results_20230619.pkl \
    --leaderboard-table-file ~/elo_results/leaderboard_table_20230619.csv
```

Sources: [FastChat/docs/commands/webserver.md:27-30]()

## Integration with External Models

The `gradio_web_server_multi` module can integrate external proprietary models alongside local FastChat models, providing a unified interface for comparing open-source and commercial models.

```mermaid
graph TB
    subgraph "Gradio Multi Server"
        ModelRegistry["Model Registry"]
    end
    
    subgraph "Local Models"
        Controller["FastChat Controller"]
        Worker1["Vicuna-7B"]
        Worker2["Vicuna-13B"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API<br/>gpt-3.5-turbo<br/>gpt-4"]
        ClaudeAPI["Anthropic API<br/>claude-2<br/>claude-instant"]
        PaLMAPI["Google PaLM API<br/>chat-bison"]
    end
    
    ModelRegistry -->|"Query workers"| Controller
    Controller --> Worker1
    Controller --> Worker2
    
    ModelRegistry -->|"OPENAI_API_KEY"| OpenAIAPI
    ModelRegistry -->|"ANTHROPIC_API_KEY"| ClaudeAPI
    ModelRegistry -->|"API Key"| PaLMAPI
```

### Environment Variables Required

To enable external model integration, set the appropriate environment variables before launching:

```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
export GOOGLE_API_KEY=...
```

### External Model Behavior

When external models are added:
- They appear in model selection dropdowns alongside local models
- Requests to external models bypass the FastChat Controller
- The web server makes direct API calls to external services
- Response streaming behavior matches local models where supported
- External models participate in Arena battles and comparisons

Sources: [FastChat/docs/commands/webserver.md:27-30]()

## Advanced Features

### Concurrency Control

The `--concurrency` parameter limits the number of simultaneous requests the Gradio server processes:

```bash
python3 -m fastchat.serve.gradio_web_server --concurrency 10
```

This prevents resource exhaustion when many users access the interface simultaneously. Requests exceeding the concurrency limit queue until capacity becomes available.

### Public Sharing

The `--share` flag creates a temporary public URL via Gradio's sharing infrastructure:

```bash
python3 -m fastchat.serve.gradio_web_server --share
```

This generates a URL like `https://xxxxxx.gradio.live` accessible from anywhere, useful for demos and remote collaboration.

### File Upload Limits

For production deployments, system administrators may need to increase file descriptor limits to handle many concurrent connections:

```bash
# Temporary (current process only)
sudo prlimit --nofile=1048576:1048576 --pid=$PID

# Permanent (requires reboot)
# Add to /etc/security/limits.conf:
* hard nofile 65535
* soft nofile 65535
```

Sources: [FastChat/docs/commands/webserver.md:42-54]()

### Customizing Gradio Interface

The Gradio interface can be customized by editing the installed Gradio package files. For example, adding analytics tracking:

**Location:** `<python_env>/lib/python3.9/site-packages/gradio/templates/frontend/index.html`

```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXX');
</script>
```

Sources: [FastChat/docs/commands/webserver.md:57-72]()

## Request Flow

Understanding how user requests flow through the system helps with debugging and optimization:

```mermaid
sequenceDiagram
    participant Browser
    participant GradioServer as gradio_web_server
    participant Controller
    participant Worker as model_worker
    
    Browser->>GradioServer: Submit message via UI
    Note over GradioServer: Validate input, prepare request
    
    GradioServer->>Controller: POST /get_worker_address<br/>{model_name}
    Controller->>GradioServer: {worker_addr, worker_status}
    
    alt Worker available
        GradioServer->>Controller: POST /worker_generate_stream<br/>{prompt, params, worker_addr}
        Controller->>Worker: Forward generation request
        
        loop Stream tokens
            Worker->>Controller: Yield token chunk
            Controller->>GradioServer: Forward token
            GradioServer->>Browser: Update UI with token
        end
        
        Worker->>Controller: Stream complete signal
        Controller->>GradioServer: Complete signal
        GradioServer->>Browser: Finalize response display
    else No worker available
        Controller->>GradioServer: Error: No available worker
        GradioServer->>Browser: Display error message
    end
```

**Key Steps:**

1. **Model Selection:** Gradio queries the Controller for the list of available models
2. **Worker Discovery:** When user submits a message, Gradio requests the worker address for the selected model
3. **Streaming Generation:** Gradio requests token streaming from the Controller, which routes to the appropriate worker
4. **UI Updates:** Each token chunk is immediately displayed in the browser as it arrives
5. **Completion:** Final response is stored in conversation history

Sources: [FastChat/README.md:179-180]()

## Multi-Model Server Architecture

The `gradio_web_server_multi` module implements a tabbed interface with distinct functionality per tab:

```mermaid
graph TB
    subgraph "Tab Implementations"
        SingleModelTab["Single Model Tab<br/>Standard chat interface"]
        ArenaTab["Chatbot Arena Tab<br/>Anonymous A/B testing"]
        DirectTab["Side-by-Side Tab<br/>Direct model comparison"]
        LeaderboardTab["Leaderboard Tab<br/>Static ELO display"]
    end
    
    subgraph "Shared Components"
        ModelList["Model List Manager"]
        StateManager["Conversation State"]
        LogWriter["Battle Log Writer"]
    end
    
    subgraph "Backend"
        Controller["FastChat Controller"]
    end
    
    subgraph "Data Files"
        ELOResults["elo_results.pkl<br/>Bradley-Terry coefficients"]
        LeaderboardCSV["leaderboard_table.csv<br/>Formatted rankings"]
    end
    
    SingleModelTab --> ModelList
    ArenaTab --> ModelList
    DirectTab --> ModelList
    
    ArenaTab --> StateManager
    DirectTab --> StateManager
    
    ArenaTab --> LogWriter
    DirectTab --> LogWriter
    
    ModelList --> Controller
    
    LeaderboardTab --> ELOResults
    LeaderboardTab --> LeaderboardCSV
```

### Arena Tab Specifics

The Arena tab implements anonymous model battles:
- Two models are selected randomly from the pool
- Model identities are hidden from the user (shown as "Model A" and "Model B")
- User interacts with both models and votes for the better response
- Battle results are logged for ELO calculation
- The `--anony-only` flag restricts the interface to arena-only mode

### Leaderboard Tab

The Leaderboard tab displays pre-computed ELO rankings:
- Reads from pickle file specified by `--elo`
- Displays CSV table from `--leaderboard-table-file`
- Shows model rankings, confidence intervals, and metadata
- Updates only when server restarts with new data files

Sources: [FastChat/README.md:220-223](), [FastChat/docs/commands/webserver.md:30]()

## Operational Monitoring

### Launch Time Verification

Check when web servers started across multiple instances:

```bash
for i in $(seq 0 11); do 
    cat fastchat_logs/server$i/gradio_web_server.log | grep "Running on local URL" | tail -n 1
done
```

This command is useful when operating multiple web server replicas behind a load balancer.

### Log Management

Production deployments should implement log rotation and backup:

```bash
python3 backup_logs.py
```

Logs typically include:
- Request timestamps and user identifiers
- Selected models and conversation history
- Error messages and exceptions
- Performance metrics (response times, token counts)

Sources: [FastChat/docs/commands/webserver.md:36-39](), [FastChat/docs/commands/webserver.md:32]()

## Relationship to Other Components

The Gradio Web Server depends on and interacts with several other FastChat components:

| Component | Relationship | See Also |
|-----------|--------------|----------|
| **Controller** | Required dependency. Web server queries Controller for model discovery and worker routing. | [Controller](#3.1) |
| **Model Workers** | Indirect dependency. Web server never communicates directly with workers, only through Controller. | [Model Workers](#3.2) |
| **OpenAI API Server** | Alternative interface. Both provide user-facing access but serve different use cases (UI vs API). | [OpenAI-Compatible API Server](#3.3) |
| **Chatbot Arena** | Integrated feature. Arena functionality is part of `gradio_web_server_multi`. | [Chatbot Arena](#6.1) |
| **ELO Leaderboard** | Data consumer. Leaderboard tab displays rankings computed from arena battles. | [ELO Leaderboard](#6.3) |

## Troubleshooting

### Models Not Appearing

If models don't appear in the dropdown:
1. Verify Controller is running and accessible
2. Confirm at least one worker is registered: `python3 -m fastchat.serve.test_message`
3. Restart the Gradio web server
4. Check `--model-list-mode` parameter (try `reload` instead of `once`)

### Connection Refused

If browser can't connect to the web server:
1. Verify the server started successfully (look for "Running on local URL")
2. Check firewall rules if accessing remotely
3. Ensure `--host 0.0.0.0` is set for external access (default `127.0.0.1` only allows localhost)
4. Verify port 7860 is not in use by another process

### Slow Response Times

If the UI feels sluggish:
1. Increase `--concurrency` limit
2. Deploy multiple Gradio server replicas behind a load balancer
3. Check Controller and worker health
4. Monitor system resources (CPU, memory, GPU utilization)
5. Consider using vLLM workers for better throughput (see [vLLM Integration](#4.5))

### External Models Not Working

If `--add-chatgpt` or `--add-claude` flags don't add models:
1. Verify environment variables are set: `echo $OPENAI_API_KEY`
2. Check API key validity by testing with `curl`
3. Ensure API keys have appropriate permissions and credits
4. Review logs for authentication errors

Sources: [FastChat/README.md:210]()

---

# Page: Model Support

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of model support in FastChat, covering the architecture for loading and serving large language models, the 50+ models currently supported, and the mechanisms for extending support to new models. 

For specific topics, see:
- Detailed model catalog: [Supported Models List](#4.1)
- Vicuna model weights and versions: [Vicuna Models](#4.2)
- Adding custom model support: [Adding New Model Support](#4.3)
- Memory optimization techniques: [Model Quantization](#4.4)
- High-performance serving: [vLLM Integration](#4.5)

For information about deploying and serving models, see [Core Architecture](#3). For training and fine-tuning models, see [Training & Fine-tuning](#5).

## Model Support Architecture

FastChat's model support is built on two primary abstraction layers that enable broad compatibility across different model architectures and formats:

### Core Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Entry Point<br/>fastchat.serve.cli"]
        WebUI["Web Interface<br/>fastchat.serve.gradio_web_server"]
        API["OpenAI API<br/>fastchat.serve.openai_api_server"]
    end
    
    subgraph "Model Loading Pipeline"
        Adapter["BaseModelAdapter<br/>fastchat/model/model_adapter.py"]
        Registry["Model Registry<br/>get_model_adapter()<br/>register_model_adapter()"]
        Loader["Model Loading<br/>load_model()<br/>AutoTokenizer, AutoModel"]
    end
    
    subgraph "Conversation Management"
        ConvTemplate["Conversation Template<br/>fastchat/conversation.py"]
        ConvRegistry["Template Registry<br/>get_conv_template()<br/>register_conv_template()"]
        PromptBuilder["Prompt Construction<br/>get_prompt(), append_message()"]
    end
    
    subgraph "Worker Types"
        StandardWorker["Standard Worker<br/>fastchat/serve/model_worker.py<br/>ModelWorker class"]
        VLLMWorker["vLLM Worker<br/>fastchat/serve/vllm_worker.py<br/>VLLMWorker class"]
        MultiModelWorker["Multi-Model Worker<br/>fastchat/serve/multi_model_worker.py<br/>PEFT support"]
    end
    
    subgraph "Model Storage"
        HFModels["Hugging Face Hub<br/>lmsys/vicuna-*<br/>meta-llama/Llama-2-*"]
        LocalWeights["Local Model Weights<br/>File System"]
        PEFTAdapters["PEFT Adapters<br/>LoRA weights"]
    end
    
    CLI --> Adapter
    WebUI --> Adapter
    API --> Adapter
    
    Adapter --> Registry
    Registry --> Loader
    Adapter --> ConvTemplate
    ConvTemplate --> ConvRegistry
    ConvRegistry --> PromptBuilder
    
    Loader --> StandardWorker
    Loader --> VLLMWorker
    Loader --> MultiModelWorker
    
    StandardWorker --> HFModels
    StandardWorker --> LocalWeights
    MultiModelWorker --> PEFTAdapters
    VLLMWorker --> HFModels
    
    style Adapter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConvTemplate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/fastchat/conversation.py](), [FastChat/fastchat/serve/model_worker.py](), [FastChat/fastchat/serve/vllm_worker.py]()

### Model Adapter System

The `BaseModelAdapter` class in [fastchat/model/model_adapter.py]() defines the interface for loading and configuring models. Each supported model family has a corresponding adapter that handles:

| Adapter Responsibility | Implementation Detail |
|------------------------|----------------------|
| **Model Loading** | Specifies how to load weights via `load_model()` method |
| **Model Path Matching** | Pattern matching on model paths to auto-detect model type |
| **Device Configuration** | GPU allocation, CPU offloading, quantization setup |
| **Generation Parameters** | Default temperature, max tokens, stop sequences |
| **Conversation Template** | Links to the appropriate prompt template |

**Key Model Adapters:**

```mermaid
graph LR
    BaseAdapter["BaseModelAdapter<br/>(Abstract Base)"]
    
    VicunaAdapter["VicunaAdapter<br/>match: vicuna, llama, alpaca"]
    Llama2Adapter["Llama2Adapter<br/>match: Llama-2-*-chat"]
    T5Adapter["T5Adapter<br/>match: fastchat-t5"]
    ChatGLMAdapter["ChatGLMAdapter<br/>match: chatglm"]
    MPTAdapter["MPTChatAdapter<br/>match: mpt-*-chat"]
    FalconAdapter["FalconAdapter<br/>match: falcon"]
    
    BaseAdapter --> VicunaAdapter
    BaseAdapter --> Llama2Adapter
    BaseAdapter --> T5Adapter
    BaseAdapter --> ChatGLMAdapter
    BaseAdapter --> MPTAdapter
    BaseAdapter --> FalconAdapter
    
    style BaseAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/docs/model_support.md:49-72]()

### Conversation Template System

The `Conversation` class in [fastchat/conversation.py]() manages prompt formatting for different models. Each template defines:

- **System message**: Initial instruction to the model
- **Roles**: User and assistant role names (e.g., "USER"/"ASSISTANT", "Human"/"Assistant")
- **Separators**: Tokens between turns (e.g., `</s>`, `###`)
- **Stop tokens**: Sequences that signal end of generation

**Example Conversation Templates:**

| Template Name | Model Family | User Role | Assistant Role | Separator | Stop Token |
|---------------|-------------|-----------|----------------|-----------|------------|
| `vicuna_v1.1` | Vicuna v1.1+ | USER | ASSISTANT | `</s>` | `</s>` |
| `llama-2` | Llama 2 Chat | [INST] | [/INST] | `</s>` | `</s>` |
| `chatglm` | ChatGLM | 问 | 答 | `\n` | `</s>` |
| `dolly` | Dolly | ### Instruction | ### Response | `\n\n` | `### End` |
| `oasst_pythia` | OpenAssistant | <\|prompter\|> | <\|assistant\|> | `<\|endoftext\|>` | `<\|endoftext\|>` |

**Sources:** [FastChat/fastchat/conversation.py](), [FastChat/docs/vicuna_weights_version.md:23-48]()

## Supported Model Categories

FastChat supports 50+ models across multiple categories. Models are identified by their Hugging Face repository path or local file system path.

### Primary Model Families

```mermaid
graph TB
    subgraph "LLaMA-Based Models"
        LLaMA["LLaMA/Llama 2<br/>Base Models<br/>7B, 13B, 33B, 70B"]
        Vicuna["Vicuna<br/>v1.5, v1.3, v1.1<br/>4K/16K context"]
        Alpaca["Alpaca<br/>Stanford Alpaca"]
        Guanaco["Guanaco<br/>QLoRA trained"]
        WizardLM["WizardLM<br/>Evol-Instruct"]
        LongChat["LongChat<br/>32K context"]
    end
    
    subgraph "T5-Based Models"
        FastChatT5["FastChat-T5<br/>FLAN-T5 fine-tuned<br/>3B parameter"]
    end
    
    subgraph "Independent Architectures"
        ChatGLM["ChatGLM/ChatGLM2<br/>6B bilingual model"]
        MPT["MPT-7B-Chat<br/>MosaicML"]
        Falcon["Falcon-40B<br/>TII UAE"]
        RWKV["RWKV-4-Raven<br/>RNN architecture"]
        Pythia["Pythia Models<br/>EleutherAI"]
        StableLM["StableLM<br/>Stability AI"]
    end
    
    subgraph "Specialized Models"
        Dolly["Dolly-v2<br/>Databricks"]
        RedPajama["RedPajama-INCITE<br/>Together"]
        Baichuan["Baichuan-7B<br/>Chinese focus"]
        Qwen["Qwen-7B-Chat<br/>Alibaba"]
    end
    
    LLaMA --> Vicuna
    LLaMA --> Alpaca
    LLaMA --> Guanaco
    LLaMA --> WizardLM
    LLaMA --> LongChat
    
    style Vicuna fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FastChatT5 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [FastChat/docs/model_support.md:3-47](), [FastChat/README.md:100-104]()

### PEFT Adapter Support

FastChat supports Parameter-Efficient Fine-Tuning (PEFT) adapters such as LoRA. Models with `peft` in their path are automatically detected and loaded with the PEFT library. Multiple adapters can share base model weights by setting the environment variable `PEFT_SHARE_BASE_WEIGHTS=true`.

**Usage:**
```bash
# Load a LoRA adapter on top of a base model
python3 -m fastchat.serve.cli --model-path /path/to/lora-adapter-with-peft-in-name
```

**Sources:** [FastChat/docs/model_support.md:43-47]()

## Model Loading Mechanisms

FastChat provides multiple strategies for loading models based on hardware constraints and performance requirements:

### Standard Loading Options

| Method | Command Flag | Memory Requirement | Use Case |
|--------|-------------|-------------------|----------|
| **Single GPU** | Default | 14GB (7B), 28GB (13B) | Standard deployment |
| **Multi-GPU** | `--num-gpus N` | Distributed across GPUs | Large models |
| **CPU Only** | `--device cpu` | 30GB RAM (7B), 60GB RAM (13B) | No GPU available |
| **8-bit Quantization** | `--load-8bit` | ~50% reduction | Memory-constrained GPUs |
| **Metal Backend** | `--device mps` | Mac M1/M2 | Apple Silicon |
| **Intel XPU** | `--device xpu` | Intel Arc GPUs | Intel hardware |

**Example Commands:**

```bash
# Multi-GPU with memory limits
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --num-gpus 2 --max-gpu-memory 8GiB

# CPU with 8-bit compression and offloading
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --device cpu --load-8bit --cpu-offloading
```

**Sources:** [FastChat/README.md:106-168]()

### Advanced Quantization

For 4-bit quantization, see [GPTQ 4-bit Quantization](#4.4.1) and [AWQ 4-bit Quantization](#4.4.2). These methods can run 7B models on GPUs with as little as 6GB VRAM.

**Sources:** [FastChat/README.md:169-173]()

## Model Registration and Discovery

### Registration Flow

```mermaid
graph TB
    Start["Model Path Specified<br/>--model-path MODEL_PATH"]
    
    GetAdapter["get_model_adapter()<br/>fastchat/model/model_adapter.py"]
    
    MatchLoop["Iterate Registered Adapters<br/>for adapter in model_adapters"]
    
    CheckMatch{"adapter.match()<br/>Pattern matches path?"}
    
    ReturnAdapter["Return Adapter Instance"]
    
    LoadModel["adapter.load_model()<br/>Load weights + tokenizer"]
    
    GetConv["adapter.get_conv_template()<br/>Get prompt template"]
    
    Ready["Model Ready for Inference"]
    
    Start --> GetAdapter
    GetAdapter --> MatchLoop
    MatchLoop --> CheckMatch
    CheckMatch -->|"Yes"| ReturnAdapter
    CheckMatch -->|"No"| MatchLoop
    ReturnAdapter --> LoadModel
    LoadModel --> GetConv
    GetConv --> Ready
    
    style GetAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ReturnAdapter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Functions:**

- `register_model_adapter()` in [fastchat/model/model_adapter.py](): Registers a new adapter
- `get_model_adapter()` in [fastchat/model/model_adapter.py](): Finds appropriate adapter for a model path
- `register_conv_template()` in [fastchat/conversation.py](): Registers a conversation template
- `get_conv_template()` in [fastchat/conversation.py](): Retrieves a template by name

**Sources:** [FastChat/fastchat/model/model_adapter.py](), [FastChat/fastchat/conversation.py](), [FastChat/docs/model_support.md:49-72]()

## Vicuna Model Family

Vicuna is FastChat's flagship model family, fine-tuned from LLaMA base models. Multiple versions exist with different capabilities:

### Version Overview

| Version | Base Model | Context Length | Release Date | Training Data | Hugging Face Repos |
|---------|-----------|----------------|--------------|---------------|-------------------|
| **v1.5** | Llama 2 | 4K, 16K | Aug 2023 | 370M tokens | 7B, 7B-16k, 13B, 13B-16k |
| **v1.3** | LLaMA 1 | 4K | Jun 2023 | 370M tokens | 7B, 13B, 33B |
| **v1.1** | LLaMA 1 | 4K | Apr 2023 | - | 7B, 13B |
| **v0** | LLaMA 1 | 4K | Mar 2023 | - | Delta weights only |

**Key Changes Across Versions:**

- **v1.5**: Llama 2 base, 16K context support via linear RoPE scaling, requires `transformers>=4.31`
- **v1.3**: 2x training data, direct merged weights (no delta)
- **v1.1**: EOS token separator `</s>` instead of `###`, improved loss computation
- **v0**: Delta weights only, requires manual merging with base LLaMA

**Usage:**
```bash
# Vicuna v1.5 with 16K context
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k
```

For detailed information, see [Vicuna Models](#4.2).

**Sources:** [FastChat/docs/vicuna_weights_version.md:1-9](), [FastChat/README.md:62-78]()

## Conversation Template Details

### Template Structure

Each conversation template contains these core components:

```python
# Conceptual structure from fastchat/conversation.py
class Conversation:
    name: str                    # Template identifier
    system_template: str         # System prompt format
    system_message: str          # Default system content
    roles: Tuple[str, str]      # (user_role, assistant_role)
    messages: List              # Conversation history
    offset: int                 # Starting index
    sep_style: SeparatorStyle   # Separator format type
    sep: str                    # Primary separator
    sep2: str                   # Secondary separator
    stop_str: str               # Generation stop string
    stop_token_ids: List[int]   # Token IDs to stop on
```

### Vicuna Template Example

The Vicuna v1.1+ template structure:

```
System: A chat between a curious user and an artificial intelligence assistant. 
        The assistant gives helpful, detailed, and polite answers to the user's questions.

USER: {user_message_1}
ASSISTANT: {assistant_message_1}</s>
USER: {user_message_2}
ASSISTANT: {assistant_message_2}</s>
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:23-35](), [FastChat/fastchat/conversation.py]()

## Worker Types and Model Serving

FastChat supports multiple worker implementations for different performance characteristics:

### Worker Comparison

| Worker Type | Class | Performance | Memory | Use Case |
|------------|-------|-------------|---------|----------|
| **Standard** | `ModelWorker` | Baseline | Standard | General purpose |
| **vLLM** | `VLLMWorker` | 10-20x throughput | Optimized | Production serving |
| **Multi-Model** | PEFT support | Efficient switching | Shared base | Multiple LoRA adapters |

### Standard Model Worker

The `ModelWorker` class in [fastchat/serve/model_worker.py]() implements the basic serving interface:

```bash
# Launch a standard worker
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000
```

**Key Methods:**
- `generate_stream()`: Streaming token generation
- `generate_stream_gate()`: Request handling with conversation template
- `get_status()`: Worker health and model info

**Sources:** [FastChat/fastchat/serve/model_worker.py](), [FastChat/README.md:190-219]()

### vLLM Worker

For high-performance serving, the `VLLMWorker` in [fastchat/serve/vllm_worker.py]() integrates the vLLM engine with PagedAttention and continuous batching. See [vLLM Integration](#4.5) for details.

**Sources:** [FastChat/fastchat/serve/vllm_worker.py]()

## Hardware Platform Support

FastChat is optimized for various hardware platforms:

### GPU Support

| Platform | Device Flag | Requirements | Notes |
|----------|-------------|--------------|-------|
| **NVIDIA CUDA** | Default or `--device cuda` | CUDA toolkit | Primary platform |
| **AMD ROCm** | Default | ROCm PyTorch build | See special installation |
| **Intel XPU** | `--device xpu` | Intel Extension for PyTorch | Arc A-Series GPUs |
| **Apple Metal** | `--device mps` | PyTorch >= 2.0 | M1/M2 Silicon |

### CPU and Memory Options

- **CPU-only inference**: `--device cpu` (30-60GB RAM required)
- **8-bit compression**: `--load-8bit` (~50% memory reduction)
- **CPU offloading**: `--cpu-offloading` (requires 8-bit mode on Linux)
- **Model parallelism**: `--num-gpus N` (aggregate GPU memory)

**Sources:** [FastChat/README.md:129-168]()

## Command-Line Usage Examples

### Basic Model Loading

```bash
# Auto-download and run Vicuna 7B
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Local model weights
python3 -m fastchat.serve.cli --model-path /path/to/local/model

# Debug mode to see prompt construction
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --debug
```

### Memory-Constrained Scenarios

```bash
# 8-bit quantization for 16GB GPU
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 --load-8bit

# Multiple GPUs with explicit memory limits
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 \
    --num-gpus 2 --max-gpu-memory 8GiB

# Mac M1 with 8-bit
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 \
    --device mps --load-8bit
```

**Sources:** [FastChat/README.md:94-164]()

## Extending Model Support

To add support for a new model, follow the process outlined in [Adding New Model Support](#4.3). The core steps involve:

1. **Create conversation template** in [fastchat/conversation.py]()
2. **Create model adapter** in [fastchat/model/model_adapter.py]()
3. **Register both components** using `register_conv_template()` and `register_model_adapter()`
4. **Test with CLI**: `python3 -m fastchat.serve.cli --model-path YOUR_MODEL_PATH`

**Sources:** [FastChat/docs/model_support.md:49-72]()

## Model Performance Optimizations

FastChat supports multiple optimization strategies for improved throughput and reduced memory:

### Available Optimizations

| Technique | Memory Savings | Speed Impact | Implementation |
|-----------|----------------|--------------|----------------|
| **8-bit Quantization** | ~50% | Slight decrease | `--load-8bit` flag |
| **GPTQ 4-bit** | ~75% | Minimal | See [GPTQ 4-bit](#4.4.1) |
| **AWQ 4-bit** | ~75% | Minimal | See [AWQ 4-bit](#4.4.2) |
| **vLLM Engine** | Optimized | 10-20x increase | See [vLLM Integration](#4.5) |
| **Model Parallelism** | Aggregated | Depends on network | `--num-gpus` |
| **CPU Offloading** | Extends capacity | Slower | `--cpu-offloading` |

For detailed information on each optimization, see their respective documentation pages.

**Sources:** [FastChat/README.md:155-173]()

## Related Documentation

- [Supported Models List](#4.1) - Complete catalog of all 50+ supported models
- [Vicuna Models](#4.2) - Detailed Vicuna weights, versions, and prompt templates
- [Adding New Model Support](#4.3) - Step-by-step guide for custom models
- [Model Quantization](#4.4) - Memory reduction techniques
- [vLLM Integration](#4.5) - High-performance serving with continuous batching
- [Core Architecture](#3) - Overall system architecture and components
- [Training & Fine-tuning](#5) - Model training and data preparation

---

# Page: Supported Models List

# Supported Models List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)

</details>



## Purpose and Scope

This page provides a comprehensive catalog of all models supported by FastChat for serving and inference. FastChat supports 50+ open-source large language models through a unified architecture based on conversation templates and model adapters.

For details about the Vicuna model family specifically, see [Vicuna Models](#4.2). For instructions on adding support for new models, see [Adding New Model Support](#4.3). For quantization options (GPTQ, AWQ), see [Model Quantization](#4.4). For high-performance serving with vLLM, see [vLLM Integration](#4.5).

---

## Overview

FastChat achieves broad model support through two key abstractions:

1. **Conversation Templates** - Define how to format prompts for each model's expected input structure
2. **Model Adapters** - Handle model-specific loading, tokenization, and inference configurations

All supported models can be served through FastChat's distributed architecture (Controller + Workers) and exposed via the OpenAI-compatible API.

**Sources:** [FastChat/README.md:100-104](), [FastChat/docs/model_support.md:1-48]()

---

## Model Support Architecture

```mermaid
graph TB
    subgraph "User Input"
        CLI["CLI Command<br/>python3 -m fastchat.serve.cli<br/>--model-path MODEL_PATH"]
        Worker["Model Worker<br/>python3 -m fastchat.serve.model_worker<br/>--model-path MODEL_PATH"]
    end
    
    subgraph "fastchat/model/model_adapter.py"
        GetAdapter["get_model_adapter()<br/>Factory Function"]
        BaseAdapter["BaseModelAdapter<br/>Abstract Base Class"]
        
        subgraph "Registered Adapters"
            VicunaAdapter["VicunaAdapter"]
            LlamaAdapter["LlamaAdapter"]
            T5Adapter["T5Adapter"]
            ChatGLMAdapter["ChatGLMAdapter"]
            FalconAdapter["FalconAdapter"]
            MPTAdapter["MPTAdapter"]
            OtherAdapters["50+ Other Adapters"]
        end
    end
    
    subgraph "fastchat/conversation.py"
        GetConv["get_conv_template()<br/>Factory Function"]
        ConvClass["Conversation<br/>Prompt Template Class"]
        
        subgraph "Registered Templates"
            VicunaConv["conv_vicuna_v1"]
            LlamaConv["conv_llama_2"]
            AlpacaConv["conv_alpaca"]
            ChatGLMConv["conv_chatglm"]
            OtherConvs["50+ Other Templates"]
        end
    end
    
    subgraph "fastchat/model/model_registry.py"
        Registry["Model Registry<br/>get_model_info()<br/>Model Metadata"]
    end
    
    subgraph "Inference Engine"
        HFTransformers["Hugging Face<br/>Transformers"]
        vLLMEngine["vLLM Engine<br/>(Optional)"]
    end
    
    CLI --> GetAdapter
    Worker --> GetAdapter
    
    GetAdapter --> BaseAdapter
    BaseAdapter --> VicunaAdapter
    BaseAdapter --> LlamaAdapter
    BaseAdapter --> T5Adapter
    BaseAdapter --> ChatGLMAdapter
    BaseAdapter --> FalconAdapter
    BaseAdapter --> MPTAdapter
    BaseAdapter --> OtherAdapters
    
    VicunaAdapter --> GetConv
    LlamaAdapter --> GetConv
    T5Adapter --> GetConv
    
    GetConv --> ConvClass
    ConvClass --> VicunaConv
    ConvClass --> LlamaConv
    ConvClass --> AlpacaConv
    ConvClass --> ChatGLMConv
    ConvClass --> OtherConvs
    
    VicunaAdapter --> Registry
    LlamaAdapter --> Registry
    
    VicunaAdapter --> HFTransformers
    LlamaAdapter --> vLLMEngine
    T5Adapter --> HFTransformers
```

**Diagram: Model Support Architecture - Linking User Commands to Code Entities**

This diagram shows how model paths provided by users are resolved to specific adapter implementations and conversation templates. The `get_model_adapter()` function in `model_adapter.py` performs pattern matching on model paths to select the appropriate adapter, which then loads the corresponding conversation template.

**Sources:** [FastChat/docs/model_support.md:49-72]()

---

## Complete Model List

The following table catalogs all models explicitly supported in FastChat, organized by model family. Each model can be loaded using the `--model-path` parameter pointing to either a local path or Hugging Face repository.

### Primary FastChat Models

| Model Name | Hugging Face Repository | Example Command | Context Length | Notes |
|------------|------------------------|-----------------|----------------|-------|
| Vicuna 7B v1.5 | lmsys/vicuna-7b-v1.5 | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5` | 4K | Primary model |
| Vicuna 7B v1.5 16K | lmsys/vicuna-7b-v1.5-16k | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k` | 16K | Extended context |
| Vicuna 13B v1.5 | lmsys/vicuna-13b-v1.5 | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5` | 4K | Primary model |
| Vicuna 13B v1.5 16K | lmsys/vicuna-13b-v1.5-16k | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5-16k` | 16K | Extended context |
| Vicuna 33B v1.3 | lmsys/vicuna-33b-v1.3 | `python3 -m fastchat.serve.cli --model-path lmsys/vicuna-33b-v1.3` | 2K | Older version |
| LongChat 7B 32K v1.5 | lmsys/longchat-7b-32k-v1.5 | `python3 -m fastchat.serve.cli --model-path lmsys/longchat-7b-32k-v1.5` | 32K | Long context |
| FastChat-T5 3B | lmsys/fastchat-t5-3b-v1.0 | `python3 -m fastchat.serve.cli --model-path lmsys/fastchat-t5-3b-v1.0` | - | T5-based |

**Sources:** [FastChat/README.md:62-93]()

### Meta LLaMA Family

| Model Name | Hugging Face Repository | Notes |
|------------|------------------------|-------|
| LLaMA 2 7B Chat | meta-llama/Llama-2-7b-chat-hf | Official Meta release |
| Alpaca | - | LLaMA fine-tuned on instruction data |
| Koala | - | LLaMA variant |
| Guanaco 33B | timdettmers/guanaco-33b-merged | QLoRA fine-tuned |

**Sources:** [FastChat/docs/model_support.md:4-7](), [FastChat/docs/model_support.md:37]()

### Chinese Language Models

| Model Name | Hugging Face Repository | Language |
|------------|------------------------|----------|
| ChatGLM 6B | THUDM/chatglm-6b | Chinese/English |
| ChatGLM2 6B | THUDM/chatglm2-6b | Chinese/English |
| Baichuan 7B | baichuan-inc/baichuan-7B | Chinese |
| LLaMA2-Chinese 13B | FlagAlpha/Llama2-Chinese-13b-Chat | Chinese |
| Qwen 7B Chat | Qwen/Qwen-7B-Chat | Chinese/English |
| InternLM Chat 7B | internlm/internlm-chat-7b | Chinese/English |
| Phoenix Inst Chat 7B | FreedomIntelligence/phoenix-inst-chat-7b | Multilingual |
| BiLLa 7B SFT | Neutralzz/BiLLa-7B-SFT | Chinese |
| Polyglot-Ko 12.8B | lcw99/polyglot-ko-12.8b-chang-instruct-chat | Korean |

**Sources:** [FastChat/docs/model_support.md:34-35](), [FastChat/docs/model_support.md:10](), [FastChat/docs/model_support.md:17](), [FastChat/docs/model_support.md:31](), [FastChat/docs/model_support.md:20](), [FastChat/docs/model_support.md:18](), [FastChat/docs/model_support.md:25](), [FastChat/docs/model_support.md:21]()

### French Language Models

| Model Name | Hugging Face Repository | Language |
|------------|------------------------|----------|
| Vigogne 2 7B Instruct | bofenghuang/vigogne-2-7b-instruct | French |
| Vigogne 2 7B Chat | bofenghuang/vigogne-2-7b-chat | French |

**Sources:** [FastChat/docs/model_support.md:13-14]()

### Instruction-Tuned Models

| Model Name | Hugging Face Repository | Base Model |
|------------|------------------------|------------|
| WizardLM 13B V1.0 | WizardLM/WizardLM-13B-V1.0 | LLaMA |
| WizardCoder 15B V1.0 | WizardLM/WizardCoder-15B-V1.0 | StarCoder |
| Nous-Hermes 13B | NousResearch/Nous-Hermes-13b | LLaMA |
| OpenAssistant Pythia 12B | OpenAssistant/oasst-sft-4-pythia-12b-epoch-3.5 | Pythia |
| Dolly v2 12B | databricks/dolly-v2-12b | Pythia |
| Baize v2 7B | project-baize/baize-v2-7b | LLaMA |
| CAMEL 13B | camel-ai/CAMEL-13B-Combined-Data | LLaMA |
| Manticore 13B Chat | openaccess-ai-collective/manticore-13b-chat-pyg | LLaMA |
| AquilaChat 7B | BAAI/AquilaChat-7B | Aquila |

**Sources:** [FastChat/docs/model_support.md:39-40](), [FastChat/docs/model_support.md:27](), [FastChat/docs/model_support.md:29](), [FastChat/docs/model_support.md:16](), [FastChat/docs/model_support.md:30](), [FastChat/docs/model_support.md:15](), [FastChat/docs/model_support.md:28](), [FastChat/docs/model_support.md:8]()

### Large-Scale Models

| Model Name | Hugging Face Repository | Parameters | Notes |
|------------|------------------------|------------|-------|
| Falcon 40B | tiiuae/falcon-40b | 40B | TII UAE |
| MPT 7B Chat | mosaicml/mpt-7b-chat | 7B | MosaicML |
| StarChat Beta | HuggingFaceH4/starchat-beta | 15B | Code-focused |

**Sources:** [FastChat/docs/model_support.md:36](), [FastChat/docs/model_support.md:23-24](), [FastChat/docs/model_support.md:41]()

### Specialized Models

| Model Name | Hugging Face Repository | Specialization |
|------------|------------------------|----------------|
| H2OGPT OpenLLaMA 7B | h2oai/h2ogpt-gm-oasst1-en-2048-open-llama-7b | H2O.ai variant |
| GPT4All 13B Snoozy | nomic-ai/gpt4all-13b-snoozy | GPT4All variant |
| RedPajama-INCITE 7B Chat | togethercomputer/RedPajama-INCITE-7B-Chat | Together Computer |
| StableLM Tuned Alpha 7B | stabilityai/stablelm-tuned-alpha-7b | Stability AI |
| RWKV-4-Raven 7B | BlinkDL/rwkv-4-raven | RNN-based architecture |
| CodeT5+ 6B | Salesforce/codet5p-6b | Code generation |
| BGE Large EN | BAAI/bge-large-en | Embeddings |

**Sources:** [FastChat/docs/model_support.md:19](), [FastChat/docs/model_support.md:26](), [FastChat/docs/model_support.md:38](), [FastChat/docs/model_support.md:33](), [FastChat/docs/model_support.md:11-12](), [FastChat/docs/model_support.md:32](), [FastChat/docs/model_support.md:9]()

### Generic Model Families

| Model Family | Example | Notes |
|--------------|---------|-------|
| EleutherAI Pythia | EleutherAI/pythia-6.9b | All Pythia variants supported |
| PEFT Adapters | Any model with `peft` in path | LoRA/QLoRA adapters on supported base models |

**Sources:** [FastChat/docs/model_support.md:42-47]()

---

## Model Adapter Registration System

```mermaid
graph LR
    subgraph "Model Path Matching"
        UserPath["Model Path<br/>(CLI or Worker)"]
        PathPatterns["Path Pattern Matching<br/>model_adapter.py"]
    end
    
    subgraph "Adapter Registry"
        RegisterFunc["register_model_adapter()<br/>Decorator Function"]
        AdapterList["model_adapters: List<br/>Global Registry"]
    end
    
    subgraph "Adapter Classes"
        BaseAdapter["BaseModelAdapter"]
        VicunaAdapter["VicunaAdapter<br/>match_keywords=['vicuna']"]
        Llama2Adapter["Llama2Adapter<br/>match_keywords=['llama-2']"]
        T5Adapter["T5Adapter<br/>match_keywords=['fastchat-t5']"]
        ChatGLMAdapter["ChatGLMAdapter<br/>match_keywords=['chatglm']"]
        DefaultAdapter["DefaultAdapter<br/>Fallback"]
    end
    
    subgraph "Conversation Template Selection"
        ConvTemplates["Conversation Templates<br/>conversation.py"]
        GetConvTemplate["get_conv_template(name)"]
    end
    
    UserPath --> PathPatterns
    PathPatterns --> AdapterList
    
    RegisterFunc --> AdapterList
    
    VicunaAdapter --> RegisterFunc
    Llama2Adapter --> RegisterFunc
    T5Adapter --> RegisterFunc
    ChatGLMAdapter --> RegisterFunc
    
    BaseAdapter --> VicunaAdapter
    BaseAdapter --> Llama2Adapter
    BaseAdapter --> T5Adapter
    BaseAdapter --> ChatGLMAdapter
    BaseAdapter --> DefaultAdapter
    
    VicunaAdapter --> GetConvTemplate
    Llama2Adapter --> GetConvTemplate
    GetConvTemplate --> ConvTemplates
```

**Diagram: Model Adapter Registration and Selection Mechanism**

This diagram illustrates how FastChat uses a registration pattern to map model paths to specific adapter implementations. Each adapter class is decorated with `register_model_adapter()` and specifies matching keywords. When a model path is provided, the system searches through registered adapters to find the best match based on keyword patterns in the path string.

**Sources:** [FastChat/docs/model_support.md:64-69]()

---

## Using Supported Models

### Command-Line Interface (CLI)

All supported models can be run directly via the CLI by specifying the model path:

```bash
# Run with Hugging Face repository (auto-downloads)
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Run with local path
python3 -m fastchat.serve.cli --model-path /path/to/local/model

# Run with debug mode to see prompt formatting
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --debug

# Run with specific device
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device cuda
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device cpu
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device mps  # Mac M1/M2
```

**Sources:** [FastChat/README.md:94-153](), [FastChat/docs/model_support.md:52-62]()

### Model Worker (Distributed Serving)

To serve models through the distributed architecture:

```bash
# Start controller
python3 -m fastchat.serve.controller

# Start model worker with any supported model
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.5

# Start worker with specific GPU and port
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller http://localhost:21001 \
    --port 31000 \
    --worker http://localhost:31000

# Multiple workers with different models
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --port 31000 --worker http://localhost:31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
    --model-path THUDM/chatglm2-6b \
    --port 31001 --worker http://localhost:31001
```

**Sources:** [FastChat/README.md:183-219]()

### PEFT Adapter Support

FastChat supports PEFT (Parameter-Efficient Fine-Tuning) adapters such as LoRA and QLoRA. To load a PEFT adapter:

```bash
# The model path must contain 'peft' keyword
python3 -m fastchat.serve.cli --model-path /path/to/peft-adapter

# For multiple PEFT models sharing base weights
export PEFT_SHARE_BASE_WEIGHTS=true
python3 -m fastchat.serve.model_worker --model-path /path/to/peft-adapter-1
python3 -m fastchat.serve.model_worker --model-path /path/to/peft-adapter-2
```

When `PEFT_SHARE_BASE_WEIGHTS=true` is set, multiple PEFT adapters can share the same base model weights in memory, significantly reducing memory usage when serving multiple fine-tuned variants.

**Sources:** [FastChat/docs/model_support.md:43-47]()

---

## Model Requirements

### Required Dependencies

Different model families may require specific dependencies:

| Requirement | Models Affected | Installation |
|-------------|-----------------|--------------|
| `transformers >= 4.31` | Vicuna v1.5 16K models | `pip install transformers>=4.31` |
| `peft` | All PEFT/LoRA adapters | `pip install peft` |
| `auto-gptq` | GPTQ quantized models | See [GPTQ 4-bit Quantization](#4.4.1) |
| `awq` | AWQ quantized models | See [AWQ 4-bit Quantization](#4.4.2) |
| `vllm` | vLLM-optimized serving | See [vLLM Integration](#4.5) |
| `xformers` | Memory-efficient attention (V100) | `pip install xformers` |

**Sources:** [FastChat/README.md:68]()

### Hardware Considerations

Approximate memory requirements for different model sizes:

| Model Size | FP16 Memory | 8-bit Memory | 4-bit Memory (GPTQ/AWQ) |
|------------|-------------|--------------|-------------------------|
| 7B | ~14 GB | ~7 GB | ~3.5 GB |
| 13B | ~28 GB | ~14 GB | ~7 GB |
| 33B | ~66 GB | ~33 GB | ~16.5 GB |
| 40B | ~80 GB | ~40 GB | ~20 GB |

**Sources:** [FastChat/README.md:107-108](), [FastChat/README.md:160]()

---

## Model Path Resolution

FastChat resolves model paths using the following priority:

1. **Local Directory Path** - If path exists on filesystem, load directly
2. **Hugging Face Repository** - If path matches HF format (e.g., `org/model-name`), download from Hugging Face Hub
3. **Model Name Lookup** - Some models can be referenced by short names (e.g., `vicuna-7b-v1.5`)

```mermaid
flowchart TD
    Start["Model Path Input<br/>--model-path PARAM"]
    CheckLocal{"Path exists<br/>locally?"}
    LoadLocal["Load from<br/>Local Directory"]
    CheckHF{"Matches HF<br/>format?"}
    DownloadHF["Download from<br/>Hugging Face Hub"]
    CheckRegistry{"In Model<br/>Registry?"}
    LoadRegistry["Resolve via<br/>model_registry.py"]
    Error["Error: Model<br/>Not Found"]
    
    AdapterMatch["Match to Adapter<br/>via Keywords"]
    LoadModel["Load Model with<br/>Adapter + Conv Template"]
    
    Start --> CheckLocal
    CheckLocal -->|Yes| LoadLocal
    CheckLocal -->|No| CheckHF
    CheckHF -->|Yes| DownloadHF
    CheckHF -->|No| CheckRegistry
    CheckRegistry -->|Yes| LoadRegistry
    CheckRegistry -->|No| Error
    
    LoadLocal --> AdapterMatch
    DownloadHF --> AdapterMatch
    LoadRegistry --> AdapterMatch
    AdapterMatch --> LoadModel
```

**Diagram: Model Path Resolution Flow**

**Sources:** [FastChat/docs/model_support.md:52-62](), [FastChat/docs/model_support.md:69]()

---

## Conversation Template System

Each supported model uses a specific conversation template that defines how to format multi-turn conversations. The template includes:

- System message format (if supported)
- User/assistant role markers
- Turn separators
- Stop tokens/strings

Example templates registered in `fastchat/conversation.py`:

| Template Name | Used By Models | System Role | Stop Strings |
|---------------|----------------|-------------|--------------|
| `vicuna_v1.1` | Vicuna v1.1, v1.3, v1.5 | Supported | `</s>` |
| `llama-2` | LLaMA 2 Chat | Supported | `[INST]`, `[/INST]` |
| `alpaca` | Alpaca, early LLaMA variants | Not supported | `###` |
| `chatglm` | ChatGLM, ChatGLM2 | Supported | - |
| `t5` | FastChat-T5 | Supported | `</s>` |
| `falcon` | Falcon models | Not supported | `User:` |

The conversation template is automatically selected by the model adapter based on the model type.

**Sources:** [FastChat/docs/model_support.md:67]()

---

## Notes on Specific Model Families

### RWKV Models

RWKV uses a unique RNN-based architecture. Model paths should point to the `.pth` weight file:

```bash
python3 -m fastchat.serve.cli --model-path ~/model_weights/RWKV-4-Raven-7B-v11x-Eng99%-Other1%-20230429-ctx8192.pth
```

**Sources:** [FastChat/docs/model_support.md:11-12]()

### MPT Models

MPT models from MosaicML can be served directly from Hugging Face:

```bash
python3 -m fastchat.serve.cli --model-path mosaicml/mpt-7b-chat
```

**Sources:** [FastChat/docs/model_support.md:23-24]()

### EleutherAI Pythia

All Pythia models from EleutherAI are supported with automatic template selection:

```bash
python3 -m fastchat.serve.cli --model-path EleutherAI/pythia-6.9b
```

**Sources:** [FastChat/docs/model_support.md:42]()

---

## Summary

FastChat's model support architecture provides:

- **50+ supported models** across multiple languages and model families
- **Automatic adapter selection** via keyword matching in model paths
- **Conversation template system** for correct prompt formatting
- **PEFT adapter support** with optional base weight sharing
- **Flexible loading** from local paths or Hugging Face Hub
- **Quantization compatibility** with GPTQ and AWQ for memory efficiency

For implementing support for new models, see [Adding New Model Support](#4.3). For production deployment considerations with multiple models, see [Production Best Practices](#7.3).

**Sources:** [FastChat/README.md:100-104](), [FastChat/docs/model_support.md:1-72]()

---

# Page: Vicuna Models

# Vicuna Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/assets/vicuna_logo.jpeg](FastChat/assets/vicuna_logo.jpeg)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



This page documents the Vicuna family of language models, which are state-of-the-art LLM-based chatbots fine-tuned on user-shared conversations. This includes version history, model variants, prompt templates, weight distribution, and usage instructions.

For information about training Vicuna models, see [Training & Fine-tuning](#5). For serving Vicuna models in production, see [Core Architecture](#3). For adding support for new models, see [Adding New Model Support](#4.3).

## Overview

Vicuna models are fine-tuned versions of LLaMA/Llama 2 base models, trained on approximately 125K user-shared conversations from ShareGPT.com. The models are designed to provide high-quality, helpful responses while maintaining compatibility with the FastChat serving infrastructure.

The Vicuna family includes multiple versions with different base models, training data amounts, and architectural improvements. All versions are released under LLaMA's model license.

**Sources:** [FastChat/README.md:3-6](), [FastChat/README.md:63](), [FastChat/docs/vicuna_weights_version.md:1-8]()

## Version History

### Version Comparison

| Version | Base Model | Release Date | Training Data | Context Length | Key Features |
|---------|-----------|--------------|---------------|----------------|--------------|
| v1.5 | Llama 2 | Aug 1, 2023 | 370M tokens | 4K / 16K | Extended context via linear RoPE scaling |
| v1.3 | LLaMA 1 | Jun 22, 2023 | 370M tokens | 4K | 2x training data, merged weights |
| v1.1 | LLaMA 1 | Apr 12, 2023 | - | 4K | Improved tokenization, fixed loss computation |
| v0 | LLaMA 1 | Mar 30, 2023 | - | 4K | Initial release (delta weights only) |

**Sources:** [FastChat/docs/vicuna_weights_version.md:3-8]()

```mermaid
graph LR
    subgraph "Version Evolution"
        V0["v0<br/>Mar 2023<br/>Delta Weights"]
        V1_1["v1.1<br/>Apr 2023<br/>Tokenization Fix"]
        V1_3["v1.3<br/>Jun 2023<br/>2x Data"]
        V1_5["v1.5<br/>Aug 2023<br/>Llama 2 + 16K"]
        
        V0 --> V1_1
        V1_1 --> V1_3
        V1_3 --> V1_5
    end
    
    subgraph "Base Models"
        LLAMA1["LLaMA 1"]
        LLAMA2["Llama 2"]
    end
    
    V0 -.->|based on| LLAMA1
    V1_1 -.->|based on| LLAMA1
    V1_3 -.->|based on| LLAMA1
    V1_5 -.->|based on| LLAMA2
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:3-8](), [FastChat/docs/vicuna_weights_version.md:10-21]()

### Major Updates by Version

#### v1.5 (Current Recommended)
- **Base Model:** Llama 2 instead of LLaMA 1
- **Extended Context:** 16K context length variants using linear RoPE scaling
- **Compatibility:** Requires `transformers>=4.31` for 16K versions
- **Variants:** 7B, 7B-16K, 13B, 13B-16K

**Sources:** [FastChat/docs/vicuna_weights_version.md:11-13](), [FastChat/README.md:68]()

#### v1.3
- **Training Data:** 2x ShareGPT data (370M tokens total)
- **Distribution:** Direct merged weights (no delta application needed)
- **Variants:** 7B, 13B, 33B

**Sources:** [FastChat/docs/vicuna_weights_version.md:15-17]()

#### v1.1
- **Tokenization:** Changed separator from `###` to EOS token `</s>`
- **Loss Computation:** Fixed supervised fine-tuning loss for better quality
- **Compatibility:** Better integration with other libraries

**Sources:** [FastChat/docs/vicuna_weights_version.md:19-21]()

#### v0 (Legacy)
- **Distribution:** Delta weights only (compliance with LLaMA license)
- **Status:** Deprecated, use v1.1+ for new deployments

**Sources:** [FastChat/docs/vicuna_weights_version.md:49-51]()

## Model Variants

```mermaid
graph TB
    subgraph "Vicuna v1.5 Family"
        V15_7B["vicuna-7b-v1.5<br/>7B parameters<br/>4K context<br/>lmsys/vicuna-7b-v1.5"]
        V15_7B_16K["vicuna-7b-v1.5-16k<br/>7B parameters<br/>16K context<br/>lmsys/vicuna-7b-v1.5-16k"]
        V15_13B["vicuna-13b-v1.5<br/>13B parameters<br/>4K context<br/>lmsys/vicuna-13b-v1.5"]
        V15_13B_16K["vicuna-13b-v1.5-16k<br/>13B parameters<br/>16K context<br/>lmsys/vicuna-13b-v1.5-16k"]
    end
    
    subgraph "Vicuna v1.3 Family"
        V13_7B["vicuna-7b-v1.3<br/>7B parameters<br/>lmsys/vicuna-7b-v1.3"]
        V13_13B["vicuna-13b-v1.3<br/>13B parameters<br/>lmsys/vicuna-13b-v1.3"]
        V13_33B["vicuna-33b-v1.3<br/>33B parameters<br/>lmsys/vicuna-33b-v1.3"]
    end
    
    subgraph "Hardware Requirements"
        GPU_14GB["~14GB VRAM<br/>7B models"]
        GPU_28GB["~28GB VRAM<br/>13B models"]
        GPU_60GB["~60GB VRAM<br/>33B models"]
        
        GPU_16GB_8BIT["~16GB VRAM<br/>13B with 8-bit"]
    end
    
    V15_7B -.-> GPU_14GB
    V15_7B_16K -.-> GPU_14GB
    V13_7B -.-> GPU_14GB
    
    V15_13B -.-> GPU_28GB
    V15_13B_16K -.-> GPU_28GB
    V13_13B -.-> GPU_28GB
    V13_13B -.-> GPU_16GB_8BIT
    
    V13_33B -.-> GPU_60GB
```

**Sources:** [FastChat/README.md:70-77](), [FastChat/README.md:107-108](), [FastChat/README.md:160]()

### Model Sizes and Memory Requirements

| Model Size | Standard Memory | 8-bit Compression | CPU-only |
|------------|----------------|-------------------|----------|
| 7B | ~14GB GPU | ~8GB GPU | ~30GB RAM |
| 13B | ~28GB GPU | ~16GB GPU | ~60GB RAM |
| 33B | ~60GB GPU | ~32GB GPU | ~120GB RAM |

**Sources:** [FastChat/README.md:107-108](), [FastChat/README.md:130](), [FastChat/README.md:160]()

### Context Length Variants

The 16K context variants use **linear RoPE scaling** to extend the context window from 4K to 16K tokens:

- **4K variants:** Standard context length, compatible with all `transformers` versions
- **16K variants:** Extended context using RoPE scaling, requires `transformers>=4.31`

**Sources:** [FastChat/README.md:68](), [FastChat/docs/vicuna_weights_version.md:11-13]()

## Prompt Templates

Vicuna uses conversation-style prompts with different templates for different versions.

### v1.1, v1.3, v1.5 Template

```
A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the user's questions.

USER: Hello!
ASSISTANT: Hello!</s>
USER: How are you?
ASSISTANT: I am good.</s>
```

**Key characteristics:**
- **System prompt:** "A chat between a curious user and an artificial intelligence assistant..."
- **User prefix:** `USER: `
- **Assistant prefix:** `ASSISTANT: `
- **Separator:** `</s>` (EOS token)

**Sources:** [FastChat/docs/vicuna_weights_version.md:25-33]()

### v0 Template (Legacy)

```
A chat between a curious human and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the human's questions.

### Human: Hello!
### Assistant: Hello!
### Human: How are you?
### Assistant: I am good.
```

**Key characteristics:**
- **System prompt:** "A chat between a curious human and an artificial intelligence assistant..."
- **User prefix:** `### Human: `
- **Assistant prefix:** `### Assistant: `
- **Separator:** `###`

**Sources:** [FastChat/docs/vicuna_weights_version.md:37-45]()

```mermaid
graph LR
    subgraph "Prompt Template Flow"
        SystemPrompt["System Prompt<br/>'A chat between a curious user...'"]
        UserMsg1["USER: {message}"]
        AssistantMsg1["ASSISTANT: {response}</s>"]
        UserMsg2["USER: {message}"]
        AssistantMsg2["ASSISTANT: {response}</s>"]
        
        SystemPrompt --> UserMsg1
        UserMsg1 --> AssistantMsg1
        AssistantMsg1 --> UserMsg2
        UserMsg2 --> AssistantMsg2
    end
    
    subgraph "Code References"
        ConvTemplate["fastchat/conversation.py<br/>Conversation Templates"]
        V1Template["conv_vicuna_v1_1<br/>Lines 286-299"]
        V0Template["conv_one_shot<br/>Lines 238-269"]
    end
    
    SystemPrompt -.->|defined in| ConvTemplate
    UserMsg1 -.->|v1.1+ format| V1Template
    UserMsg1 -.->|v0 format| V0Template
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:35-47]()

## Model Weights Distribution

### Hugging Face Repositories

All current Vicuna weights (v1.1+) are distributed as **merged weights** directly from Hugging Face:

| Version | Model Size | Hugging Face Repo |
|---------|-----------|-------------------|
| v1.5 | 7B | `lmsys/vicuna-7b-v1.5` |
| v1.5 | 7B-16K | `lmsys/vicuna-7b-v1.5-16k` |
| v1.5 | 13B | `lmsys/vicuna-13b-v1.5` |
| v1.5 | 13B-16K | `lmsys/vicuna-13b-v1.5-16k` |
| v1.3 | 7B | `lmsys/vicuna-7b-v1.3` |
| v1.3 | 13B | `lmsys/vicuna-13b-v1.3` |
| v1.3 | 33B | `lmsys/vicuna-33b-v1.3` |
| v1.1 | 7B | `lmsys/vicuna-7b-v1.1` |
| v1.1 | 13B | `lmsys/vicuna-13b-v1.1` |

**Sources:** [FastChat/README.md:70-77](), [FastChat/docs/vicuna_weights_version.md:3-8]()

### Delta Weights (v0 Only)

Version 0 requires applying delta weights to base LLaMA weights. This process is deprecated for new deployments:

```mermaid
graph LR
    subgraph "Delta Weight Application (v0 only)"
        LLaMABase["LLaMA Base Weights<br/>/path/to/llama-7b"]
        DeltaWeights["Delta Weights<br/>lmsys/vicuna-7b-delta-v0"]
        ApplyDelta["fastchat.model.apply_delta"]
        VicunaWeights["Vicuna Weights<br/>/path/to/vicuna-7b"]
        
        LLaMABase --> ApplyDelta
        DeltaWeights --> ApplyDelta
        ApplyDelta --> VicunaWeights
    end
    
    subgraph "Memory Requirements"
        RAM30GB["~30GB RAM<br/>7B conversion"]
        RAM60GB["~60GB RAM<br/>13B conversion"]
        LowMem["--low-cpu-mem flag<br/><16GB peak"]
    end
    
    ApplyDelta -.->|requires| RAM30GB
    ApplyDelta -.->|or use| LowMem
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:49-86]()

### Automatic Weight Download

When using FastChat CLI or serving commands, weights are automatically downloaded from Hugging Face:

```bash
# Automatic download example
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

The `--model-path` parameter accepts:
- **Hugging Face repo names:** `lmsys/vicuna-7b-v1.5`
- **Local paths:** `/path/to/vicuna-weights`

**Sources:** [FastChat/README.md:65-66](), [FastChat/README.md:109]()

## Usage Examples

### Command-Line Interface

```bash
# Latest 7B model with 4K context
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Extended 16K context version
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k

# 13B model
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5

# Legacy v1.3 33B model
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-33b-v1.3
```

**Sources:** [FastChat/README.md:72-76]()

### Multi-GPU Deployment

```bash
# Use model parallelism across 2 GPUs
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --num-gpus 2

# With memory limits per GPU
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 \
    --num-gpus 2 --max-gpu-memory 8GiB
```

**Sources:** [FastChat/README.md:115-127]()

### Memory-Constrained Environments

```bash
# 8-bit compression (reduces memory by ~50%)
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --load-8bit

# CPU-only mode
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --device cpu

# Mac with Metal acceleration
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 \
    --device mps --load-8bit

# CPU offloading for large models
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.3 \
    --load-8bit --cpu-offloading
```

**Sources:** [FastChat/README.md:130-168]()

### Distributed Serving

```bash
# Launch controller
python3 -m fastchat.serve.controller

# Launch model worker with Vicuna
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3

# Launch web UI
python3 -m fastchat.serve.gradio_web_server
```

**Sources:** [FastChat/README.md:184-205]()

```mermaid
graph TB
    subgraph "CLI Usage"
        CLICommand["fastchat.serve.cli"]
        ModelPath["--model-path lmsys/vicuna-7b-v1.5"]
        Options["Optional Flags<br/>--num-gpus<br/>--load-8bit<br/>--device"]
        
        CLICommand --> ModelPath
        CLICommand --> Options
    end
    
    subgraph "Serving Components"
        Controller["fastchat.serve.controller"]
        Worker["fastchat.serve.model_worker<br/>--model-path lmsys/vicuna-7b-v1.5"]
        WebUI["fastchat.serve.gradio_web_server"]
        
        Worker -->|registers with| Controller
        WebUI -->|queries| Controller
        Controller -->|routes to| Worker
    end
    
    subgraph "Model Loading"
        HFDownload["Hugging Face Download<br/>Auto-caching"]
        LocalWeights["Local Weight Files"]
        ModelLoad["Model Initialization"]
        
        ModelPath -.->|triggers| HFDownload
        ModelPath -.->|or reads| LocalWeights
        HFDownload --> ModelLoad
        LocalWeights --> ModelLoad
    end
```

**Sources:** [FastChat/README.md:94-112](), [FastChat/README.md:182-210]()

## Compatibility Requirements

### Software Dependencies

| Vicuna Version | FastChat Version | Transformers Version | Notes |
|----------------|------------------|---------------------|-------|
| v1.5 (16K) | `>=0.2.21` | `>=4.31` | Required for 16K context |
| v1.5 (4K) | `>=0.2.21` | `>=4.28.0` | Standard 4K context |
| v1.3 | `>=0.2.1` | `>=4.28.0` | Merged weights |
| v1.1 | `>=0.2.1` | `>=4.28.0` | Fixed tokenization |
| v0 | `<=0.1.10` | `>=4.28.0` | Delta weights only |

**Sources:** [FastChat/docs/vicuna_weights_version.md:3-8](), [FastChat/docs/vicuna_weights_version.md:58-59]()

### Installation

```bash
# Install FastChat with model serving capabilities
pip3 install "fschat[model_worker,webui]"

# For 16K context models, ensure transformers>=4.31
pip3 install transformers>=4.31
```

**Sources:** [FastChat/README.md:38-39]()

### Hardware Compatibility

| Platform | Device Flag | Memory Compression | Notes |
|----------|-------------|-------------------|-------|
| NVIDIA GPU | (default) | `--load-8bit` | Primary platform |
| AMD GPU | (default) | `--load-8bit` | Requires ROCm PyTorch |
| Intel XPU | `--device xpu` | No | Data Center/Arc GPUs |
| Apple Silicon | `--device mps` | `--load-8bit` | M1/M2 Macs, torch>=2.0 |
| CPU | `--device cpu` | `--load-8bit` | Slow inference |

**Sources:** [FastChat/README.md:135-168]()

## Tokenizer Configuration

### Special Tokens

All Vicuna versions require proper tokenizer configuration. The `special_tokens_map.json` file must be present in the model directory:

```json
{
  "bos_token": "<s>",
  "eos_token": "</s>",
  "unk_token": "<unk>"
}
```

**Sources:** [FastChat/docs/vicuna_weights_version.md:90-97]()

### Troubleshooting Tokenizer Issues

Common tokenizer problems and solutions:

1. **Missing `special_tokens_map.json`:** Copy from the Hugging Face repo to your local weights directory
2. **Incompatible transformers version:** Upgrade to `transformers>=4.28.0`
3. **Base LLaMA conversion issues:** Re-convert base LLaMA weights with updated transformers

Reference files:
- `special_tokens_map.json`: Required tokenizer configuration
- `tokenizer_config.json`: Tokenizer settings

**Sources:** [FastChat/docs/vicuna_weights_version.md:90-97]()

## Model Performance

### Inference Speed Examples

Approximate inference speeds for reference:

- **Vicuna-7B on RTX 3090 (24GB):** 15-20 tokens/sec
- **Vicuna-7B on Mac M1 32GB with 8-bit:** 1-2 tokens/sec
- **Vicuna-7B on Intel Arc A770 16GB:** Similar to RTX 3090
- **Vicuna-13B with 8-bit on single RTX 3090:** 8-12 tokens/sec

**Sources:** [FastChat/README.md:141](), [FastChat/README.md:153]()

### Quantization Options

For improved performance and reduced memory usage, see:
- [GPTQ 4-bit Quantization](#4.4.1)
- [AWQ 4-bit Quantization](#4.4.2)
- [vLLM Integration](#4.5) for high-throughput serving

**Sources:** [FastChat/README.md:169-173]()

## Training Details

Vicuna models are fine-tuned using conversation data from ShareGPT:

- **Dataset:** ~125K user-shared conversations
- **Data cleaning:** HTML→Markdown conversion, language filtering, conversation segmentation
- **Training method:** Supervised fine-tuning on conversation pairs
- **v1.3/v1.5 data volume:** 370M tokens

For detailed training instructions, see [Training & Fine-tuning](#5).

**Sources:** [FastChat/README.md:247](), [FastChat/docs/vicuna_weights_version.md:5-6]()

## Related Resources

- **Evaluation:** Vicuna models are evaluated using [MT-bench Evaluation](#6.2) and [Chatbot Arena](#6.1)
- **Serving:** See [OpenAI-Compatible API Server](#3.3) for production deployment
- **Training:** See [FSDP Training](#5.2) and [LoRA Training](#5.3) for fine-tuning
- **Quantization:** See [Model Quantization](#4.4) for memory optimization

**Sources:** [FastChat/README.md:238-242]()

---

# Page: Adding New Model Support

# Adding New Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/arena.md](FastChat/docs/arena.md)
- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)

</details>



## Purpose and Scope

This document provides a technical guide for implementing support for new language models in FastChat. It covers the two primary components required: conversation templates for prompt formatting and model adapters for model loading and initialization.

For information about the complete list of currently supported models, see [Supported Models List](#4.1). For model-specific details about Vicuna models, see [Vicuna Models](#4.2). For optimization techniques after adding model support, see [Model Quantization](#4.4) and [vLLM Integration](#4.5).

## Architecture Overview

FastChat uses a two-layer abstraction to support multiple models:

```mermaid
graph TB
    CLI["fastchat.serve.cli"]
    Worker["Model Worker"]
    API["OpenAI API Server"]
    
    subgraph "Model Support Layer"
        Conversation["Conversation Class<br/>fastchat.conversation"]
        Adapter["BaseModelAdapter<br/>fastchat.model.model_adapter"]
        Registry["Model Registry<br/>fastchat.model.model_registry"]
    end
    
    subgraph "Model Implementations"
        HF["Hugging Face Models"]
        Custom["Custom Model Loaders"]
        PEFT["PEFT Adapters"]
    end
    
    CLI --> Conversation
    Worker --> Conversation
    API --> Conversation
    
    CLI --> Adapter
    Worker --> Adapter
    API --> Adapter
    
    Conversation --> Registry
    Adapter --> Registry
    
    Adapter --> HF
    Adapter --> Custom
    Adapter --> PEFT
```

**Sources:** [fastchat/conversation.py](), [fastchat/model/model_adapter.py](), [FastChat/docs/model_support.md:49-72]()

The `Conversation` class manages prompt templates and message formatting, while `BaseModelAdapter` handles model instantiation, tokenizer loading, and generation parameters. This separation allows FastChat to support diverse model architectures without modifying core serving logic.

## Conversation Templates

### Template Structure

The `Conversation` class defines how user and assistant messages are formatted into prompts. Each conversation template specifies:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Unique identifier for the template | `"vicuna_v1.1"` |
| `system_template` | Format for system messages | `"{system_message}"` |
| `system_message` | Default system prompt | `"A chat between a curious user..."` |
| `roles` | List of role names | `["USER", "ASSISTANT"]` |
| `messages` | List of (role, message) tuples | `[("USER", "Hello")]` |
| `offset` | Number of messages to skip | `0` |
| `sep_style` | Separator formatting style | `SeparatorStyle.ADD_COLON_TWO` |
| `sep` | Primary separator | `" "` |
| `sep2` | Secondary separator | `"</s>"` |
| `stop_str` | String to stop generation | `"</s>"` |
| `stop_token_ids` | Token IDs to stop generation | `[2]` |

**Sources:** [fastchat/conversation.py]()

### Separator Styles

FastChat provides several predefined separator styles in the `SeparatorStyle` enum:

```mermaid
graph LR
    SeparatorStyle["SeparatorStyle Enum"]
    
    SINGLE["SINGLE<br/>Single separator only"]
    TWO["TWO<br/>Two different separators"]
    MPT["MPT<br/>MPT-specific format"]
    PLAIN["PLAIN<br/>No special separators"]
    LLAMA_2["LLAMA_2<br/>Llama 2 format"]
    CHATGLM["CHATGLM<br/>ChatGLM format"]
    CHATML["CHATML<br/>ChatML format"]
    CHATINTERN["CHATINTERN<br/>InternLM format"]
    DOLLY["DOLLY<br/>Dolly format"]
    RWKV["RWKV<br/>RWKV format"]
    PHOENIX["PHOENIX<br/>Phoenix format"]
    ROBIN["ROBIN<br/>Robin format"]
    FALCON_CHAT["FALCON_CHAT<br/>Falcon format"]
    ADD_COLON_SINGLE["ADD_COLON_SINGLE<br/>Single with colon"]
    ADD_COLON_TWO["ADD_COLON_TWO<br/>Two with colon"]
    ADD_COLON_SPACE_SINGLE["ADD_COLON_SPACE_SINGLE<br/>Single with colon and space"]
    
    SeparatorStyle --> SINGLE
    SeparatorStyle --> TWO
    SeparatorStyle --> MPT
    SeparatorStyle --> PLAIN
    SeparatorStyle --> LLAMA_2
    SeparatorStyle --> CHATGLM
    SeparatorStyle --> CHATML
    SeparatorStyle --> CHATINTERN
    SeparatorStyle --> DOLLY
    SeparatorStyle --> RWKV
    SeparatorStyle --> PHOENIX
    SeparatorStyle --> ROBIN
    SeparatorStyle --> FALCON_CHAT
    SeparatorStyle --> ADD_COLON_SINGLE
    SeparatorStyle --> ADD_COLON_TWO
    SeparatorStyle --> ADD_COLON_SPACE_SINGLE
```

**Sources:** [fastchat/conversation.py]()

### Implementing a Conversation Template

To add a new conversation template:

1. **Define the template** using the `Conversation` dataclass
2. **Register the template** using `register_conv_template(name, template)`
3. **Set default template** if the model should use it automatically

Example template registration pattern:

```python
# In fastchat/conversation.py
register_conv_template(
    Conversation(
        name="your_model_v1",
        system_template="[SYSTEM]{system_message}[/SYSTEM]",
        system_message="You are a helpful assistant.",
        roles=["[USER]", "[ASSISTANT]"],
        messages=[],
        offset=0,
        sep_style=SeparatorStyle.ADD_COLON_TWO,
        sep=" ",
        sep2="</s>",
        stop_str="</s>",
        stop_token_ids=[2],
    )
)
```

**Sources:** [FastChat/docs/model_support.md:67](), [fastchat/conversation.py]()

### Prompt Format Flow

```mermaid
graph TB
    Input["User Input:<br/>'What is the capital of France?'"]
    
    subgraph "Conversation.get_prompt()"
        System["Apply system_template<br/>with system_message"]
        Messages["Format each message<br/>with role prefix"]
        Separators["Add separators<br/>between messages"]
        Final["Append role for<br/>next response"]
    end
    
    Output["Final Prompt String:<br/>'SYSTEM: You are helpful\\n\\nUSER: What is the capital?\\nASSISTANT:'"]
    
    Input --> System
    System --> Messages
    Messages --> Separators
    Separators --> Final
    Final --> Output
```

**Sources:** [fastchat/conversation.py]()

## Model Adapters

### BaseModelAdapter Interface

The `BaseModelAdapter` class defines the interface for loading and using models. Key methods include:

| Method | Purpose | Returns |
|--------|---------|---------|
| `match(model_path)` | Determine if adapter handles this model | `bool` |
| `load_model(model_path, from_pretrained_kwargs)` | Load model and tokenizer | `(model, tokenizer)` |
| `get_default_conv_template(model_path)` | Get conversation template | `Conversation` |
| `get_generate_stream_function(model_path, ...)` | Get generation function | `callable` |

**Sources:** [fastchat/model/model_adapter.py]()

### Adapter Registration System

```mermaid
graph TB
    AdapterRegistry["model_adapters: List[BaseModelAdapter]"]
    
    subgraph "Adapter Implementations"
        VicunaAdapter["VicunaAdapter"]
        LlamaAdapter["LlamaAdapter"]
        ChatGLMAdapter["ChatGLMAdapter"]
        T5Adapter["T5Adapter"]
        CustomAdapter["YourCustomAdapter"]
    end
    
    subgraph "Registration Process"
        Register["register_model_adapter(adapter)"]
        Append["Append to model_adapters list"]
    end
    
    subgraph "Model Loading"
        GetAdapter["get_model_adapter(model_path)"]
        Match["Iterate and call match(model_path)"]
        Return["Return first matching adapter"]
    end
    
    VicunaAdapter --> Register
    LlamaAdapter --> Register
    ChatGLMAdapter --> Register
    T5Adapter --> Register
    CustomAdapter --> Register
    
    Register --> Append
    Append --> AdapterRegistry
    
    AdapterRegistry --> GetAdapter
    GetAdapter --> Match
    Match --> Return
```

**Sources:** [fastchat/model/model_adapter.py]()

### Implementing a Model Adapter

A model adapter implementation must:

1. **Inherit from `BaseModelAdapter`**
2. **Override `match(model_path)` method** to identify when to use this adapter
3. **Override `load_model(model_path, ...)` method** to handle model loading
4. **Override `get_default_conv_template(model_path)` method** to specify the conversation template
5. **Register the adapter** using `register_model_adapter(YourAdapter())`

Example adapter structure:

```python
# In fastchat/model/model_adapter.py
class YourModelAdapter(BaseModelAdapter):
    """Adapter for YourModel series"""
    
    def match(self, model_path: str):
        return "your-model" in model_path.lower()
    
    def load_model(self, model_path: str, from_pretrained_kwargs: dict):
        tokenizer = AutoTokenizer.from_pretrained(model_path, **from_pretrained_kwargs)
        model = AutoModelForCausalLM.from_pretrained(model_path, **from_pretrained_kwargs)
        return model, tokenizer
    
    def get_default_conv_template(self, model_path: str) -> Conversation:
        return get_conv_template("your_model_v1")

# Register the adapter
register_model_adapter(YourModelAdapter())
```

**Sources:** [FastChat/docs/model_support.md:68](), [fastchat/model/model_adapter.py]()

### Adapter Matching Priority

Adapters are matched in the order they are registered. The first adapter whose `match()` method returns `True` is used:

```mermaid
graph TB
    Start["get_model_adapter(model_path)"]
    
    Loop["For each adapter in model_adapters"]
    Match{"adapter.match(model_path)?"}
    Return["Return adapter"]
    Continue["Continue to next adapter"]
    Fallback["Return BaseModelAdapter<br/>(fallback)"]
    
    Start --> Loop
    Loop --> Match
    Match -->|True| Return
    Match -->|False| Continue
    Continue --> Loop
    Loop -->|No matches| Fallback
```

**Sources:** [fastchat/model/model_adapter.py]()

### Special Adapter Types

FastChat includes specialized adapters for common scenarios:

| Adapter Class | Purpose | Model Path Pattern |
|--------------|---------|-------------------|
| `PeftModelAdapter` | PEFT/LoRA adapters | Contains `"peft"` |
| `VllmAdapter` | vLLM acceleration | N/A (used by vllm_worker) |
| `AWQAdapter` | AWQ quantized models | Contains `"awq"` |
| `GptqAdapter` | GPTQ quantized models | Contains `"gptq"` |

**Sources:** [fastchat/model/model_adapter.py](), [FastChat/docs/model_support.md:43-47]()

## Model Registry (Optional)

The model registry in [fastchat/model/model_registry.py]() contains metadata for displaying models in the UI and API. This is optional but recommended for production deployments.

### Registry Entry Structure

```python
# In fastchat/model/model_registry.py
register_model_info(
    ["your-model-7b", "your-org/your-model-7b"],  # model path patterns
    "YourModel",  # display name
    "https://your-model-website.com",  # link
    "A brief description of the model",  # description
)
```

**Sources:** [FastChat/docs/model_support.md:69](), [fastchat/model/model_registry.py]()

## Testing New Model Support

### Command-Line Testing

The primary test is to run the CLI with your model:

```bash
# Basic test
python3 -m fastchat.serve.cli --model-path /path/to/your/model

# Debug mode to see actual prompts
python3 -m fastchat.serve.cli --model-path /path/to/your/model --debug
```

**Sources:** [FastChat/docs/model_support.md:52-62]()

### Testing Workflow

```mermaid
graph TB
    CLI["1. CLI Test<br/>python3 -m fastchat.serve.cli"]
    Worker["2. Model Worker Test<br/>python3 -m fastchat.serve.model_worker"]
    Controller["3. Full Stack Test<br/>Controller + Worker + UI"]
    API["4. API Test<br/>OpenAI-compatible endpoints"]
    
    Verify1["Verify prompt format<br/>using --debug flag"]
    Verify2["Verify model loads<br/>and generates responses"]
    Verify3["Verify web UI<br/>and multi-turn conversations"]
    Verify4["Verify API compatibility<br/>with OpenAI SDK"]
    
    CLI --> Verify1
    Verify1 --> Worker
    Worker --> Verify2
    Verify2 --> Controller
    Controller --> Verify3
    Verify3 --> API
    API --> Verify4
```

**Sources:** [FastChat/docs/model_support.md:71]()

### Distributed Serving Test

To test the full distributed setup:

1. **Start the controller:**
   ```bash
   python3 -m fastchat.serve.controller
   ```

2. **Start the model worker:**
   ```bash
   python3 -m fastchat.serve.model_worker --model-path /path/to/your/model
   ```

3. **Start the web server:**
   ```bash
   python3 -m fastchat.serve.gradio_web_server
   ```

4. **Test the OpenAI API:**
   ```bash
   python3 -m fastchat.serve.openai_api_server
   ```

**Sources:** [FastChat/docs/model_support.md:71]()

## Complete Implementation Example

### File Modification Checklist

| File | Action | Required |
|------|--------|----------|
| `fastchat/conversation.py` | Add conversation template | Yes |
| `fastchat/model/model_adapter.py` | Add model adapter | Yes |
| `fastchat/model/model_registry.py` | Add model metadata | Optional |
| `FastChat/docs/model_support.md` | Add to supported models list | Recommended |

**Sources:** [FastChat/docs/model_support.md:64-69]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Conv as "fastchat/conversation.py"
    participant Adapter as "fastchat/model/model_adapter.py"
    participant Registry as "fastchat/model/model_registry.py"
    participant CLI as "fastchat.serve.cli"
    
    Dev->>Conv: 1. Define Conversation template
    Dev->>Conv: 2. Call register_conv_template()
    
    Dev->>Adapter: 3. Implement YourModelAdapter
    Dev->>Adapter: 4. Override match(), load_model(), etc.
    Dev->>Adapter: 5. Call register_model_adapter()
    
    Dev->>Registry: 6. (Optional) Call register_model_info()
    
    Dev->>CLI: 7. Test: python3 -m fastchat.serve.cli --model-path ...
    CLI->>Adapter: 8. get_model_adapter(model_path)
    Adapter->>CLI: 9. Return YourModelAdapter instance
    CLI->>Adapter: 10. load_model(model_path)
    CLI->>Adapter: 11. get_default_conv_template()
    Adapter->>Conv: 12. get_conv_template("your_model_v1")
    Conv->>CLI: 13. Return Conversation instance
    CLI->>Dev: 14. Interactive chat ready
```

**Sources:** [FastChat/docs/model_support.md:49-72](), [fastchat/conversation.py](), [fastchat/model/model_adapter.py]()

## Common Implementation Patterns

### Pattern 1: Simple Hugging Face Model

For standard Hugging Face models with custom prompt format:

```python
# Conversation template (fastchat/conversation.py)
register_conv_template(
    Conversation(
        name="simple_model",
        roles=["User", "Assistant"],
        sep_style=SeparatorStyle.ADD_COLON_TWO,
        sep=" ",
        sep2="</s>",
    )
)

# Model adapter (fastchat/model/model_adapter.py)
class SimpleModelAdapter(BaseModelAdapter):
    def match(self, model_path: str):
        return "simple-model" in model_path.lower()
    
    def get_default_conv_template(self, model_path: str):
        return get_conv_template("simple_model")

register_model_adapter(SimpleModelAdapter())
```

**Sources:** [fastchat/conversation.py](), [fastchat/model/model_adapter.py]()

### Pattern 2: Model with Custom Tokenizer

For models requiring special tokenizer configuration:

```python
class CustomTokenizerAdapter(BaseModelAdapter):
    def match(self, model_path: str):
        return "custom-model" in model_path.lower()
    
    def load_model(self, model_path: str, from_pretrained_kwargs: dict):
        # Custom tokenizer loading
        tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            use_fast=False,
            trust_remote_code=True,
            **from_pretrained_kwargs
        )
        tokenizer.pad_token = tokenizer.eos_token
        
        # Standard model loading
        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            **from_pretrained_kwargs
        )
        return model, tokenizer
```

**Sources:** [fastchat/model/model_adapter.py]()

### Pattern 3: Model with Special System Message

For models that require specific system instructions:

```python
register_conv_template(
    Conversation(
        name="instructed_model",
        system_template="<|system|>\n{system_message}",
        system_message="You are an AI assistant specialized in technical questions.",
        roles=["<|user|>", "<|assistant|>"],
        sep_style=SeparatorStyle.CHATML,
        sep="<|end|>",
    )
)
```

**Sources:** [fastchat/conversation.py]()

## Integration with Chatbot Arena

Once a model is supported in FastChat, it can be added to the Chatbot Arena for evaluation. This requires:

1. **Successful implementation** of conversation template and model adapter
2. **Pull request submission** to the FastChat repository
3. **Resource allocation** by the LMSYS team (subject to availability)

The Arena team evaluates models based on popularity, quality, diversity, and resource constraints.

**Sources:** [FastChat/docs/arena.md:1-10]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `Conversation template not found` | Template not registered | Verify `register_conv_template()` is called |
| `No matching adapter` | Adapter `match()` returns False | Check model path pattern in `match()` |
| `Tokenizer errors` | Incompatible tokenizer config | Override `load_model()` with custom tokenizer setup |
| `Incorrect prompt format` | Wrong separator style | Use `--debug` flag to inspect prompts |
| `Generation doesn't stop` | Missing stop tokens | Set `stop_str` and `stop_token_ids` in template |

**Sources:** [fastchat/conversation.py](), [fastchat/model/model_adapter.py](), [FastChat/docs/model_support.md:62]()

### Debug Techniques

1. **Enable debug mode** to see actual prompts:
   ```bash
   python3 -m fastchat.serve.cli --model-path your-model --debug
   ```

2. **Test conversation template independently:**
   ```python
   from fastchat.conversation import get_conv_template
   conv = get_conv_template("your_model_v1")
   conv.append_message(conv.roles[0], "Hello")
   conv.append_message(conv.roles[1], None)
   print(conv.get_prompt())
   ```

3. **Verify adapter matching:**
   ```python
   from fastchat.model.model_adapter import get_model_adapter
   adapter = get_model_adapter("path/to/your-model")
   print(type(adapter).__name__)
   ```

**Sources:** [FastChat/docs/model_support.md:62](), [fastchat/conversation.py](), [fastchat/model/model_adapter.py]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/awq.md](FastChat/docs/awq.md)
- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)

</details>



## Purpose and Scope

This document provides a technical overview of model quantization support in FastChat, including supported quantization techniques, integration points, and configuration options. Quantization enables running large language models with reduced memory footprint and improved inference speed by representing model weights with fewer bits.

This page covers the general quantization architecture and configuration mechanisms. For detailed setup instructions and benchmarks for specific quantization methods, see [GPTQ 4-bit Quantization](#4.4.1) and [AWQ 4-bit Quantization](#4.4.2). For information about running models on different hardware backends, see [Quick Start - CLI](#2.2).

## Supported Quantization Methods

FastChat supports multiple quantization approaches with different trade-offs between accuracy, speed, and memory usage:

| Method | Bit Width | Implementation | Primary Use Case |
|--------|-----------|----------------|------------------|
| 8-bit (bitsandbytes) | 8-bit | Built-in (`--load-8bit`) | Memory reduction with minimal quality loss |
| GPTQ | 4-bit | GPTQ-for-LLaMa integration | Maximum memory reduction, Linux/Windows |
| AWQ | 4-bit | llm-awq integration | Efficient 4-bit with activation-aware quantization |
| CPU offloading | 8-bit + offload | bitsandbytes | Extended memory via CPU RAM |

**Sources:** [FastChat/README.md:156-173]()

## Quantization Architecture

The following diagram illustrates how quantization integrates into FastChat's model loading and inference pipeline:

### Model Loading Pipeline with Quantization

```mermaid
graph TB
    subgraph "CLI/Worker Entry Points"
        CLI["fastchat.serve.cli<br/>--load-8bit<br/>--gptq-wbits<br/>--awq-wbits"]
        Worker["fastchat.serve.model_worker<br/>--load-8bit<br/>--gptq-*<br/>--awq-*"]
    end
    
    subgraph "Model Adapter Layer"
        Adapter["model_adapter.py<br/>load_model()"]
        Config["Load config:<br/>--gptq-ckpt<br/>--gptq-groupsize<br/>--awq-groupsize"]
    end
    
    subgraph "Quantization Backends"
        B8bit["8-bit Quantization<br/>bitsandbytes<br/>LLM.from_pretrained()<br/>load_in_8bit=True"]
        GPTQ["GPTQ Backend<br/>GPTQ-for-LLaMa<br/>repositories/GPTQ-for-LLaMa<br/>quant-cuda package"]
        AWQ["AWQ Backend<br/>llm-awq<br/>repositories/llm-awq<br/>awq.kernels"]
    end
    
    subgraph "Model Inference"
        Inference["Model Worker<br/>generate_stream()<br/>Quantized inference"]
    end
    
    CLI --> Adapter
    Worker --> Adapter
    Adapter --> Config
    
    Config --> B8bit
    Config --> GPTQ
    Config --> AWQ
    
    B8bit --> Inference
    GPTQ --> Inference
    AWQ --> Inference
```

The quantization method is selected based on command-line arguments passed to the CLI or model worker. The model adapter layer [fastchat/model/model_adapter.py]() interprets these flags and configures the appropriate quantization backend during model loading.

**Sources:** [FastChat/README.md:156-173](), [FastChat/docs/gptq.md:1-60](), [FastChat/docs/awq.md:1-72]()

## Configuration Parameters

### 8-bit Quantization (Built-in)

The `--load-8bit` flag enables 8-bit quantization using the bitsandbytes library:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --load-8bit
```

**Additional options:**
- `--cpu-offloading`: Offload weights that don't fit on GPU to CPU memory (Linux only, requires 8-bit mode)
- `--device`: Hardware backend (`cpu`, `cuda`, `mps`, `xpu`)

**Memory impact:** Reduces memory usage by approximately 50% with slight quality degradation. Vicuna-13B with 8-bit compression runs on 16GB VRAM (e.g., RTX 3090, T4, V100).

**Sources:** [FastChat/README.md:156-167]()

### GPTQ 4-bit Quantization

GPTQ requires pre-quantized model weights and specific configuration flags:

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

**Configuration parameters:**
- `--gptq-wbits`: Bit width (typically 4)
- `--gptq-groupsize`: Quantization group size (128 or -1 for per-channel)
- `--gptq-ckpt`: Path to specific quantized checkpoint file (optional)
- `--gptq-act-order`: Enable activation order optimization (optional)

**Sources:** [FastChat/docs/gptq.md:22-49]()

### AWQ 4-bit Quantization

AWQ provides activation-aware 4-bit quantization:

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128
```

**Configuration parameters:**
- `--awq-wbits`: Bit width (4)
- `--awq-groupsize`: Quantization group size (typically 128)
- `--awq-ckpt`: Path to specific quantized checkpoint (optional)

**Sources:** [FastChat/docs/awq.md:23-36]()

## Integration with Serving Architecture

The following diagram shows how quantized models integrate with FastChat's distributed serving infrastructure:

### Quantized Model Serving Flow

```mermaid
graph LR
    subgraph "Controller"
        Ctrl["Controller<br/>:21001<br/>Worker registry"]
    end
    
    subgraph "Model Workers"
        W1["Worker 1<br/>--load-8bit<br/>Vicuna-7B<br/>~7GB VRAM"]
        W2["Worker 2<br/>--gptq-wbits 4<br/>Vicuna-13B<br/>~8.7GB VRAM"]
        W3["Worker 3<br/>--awq-wbits 4<br/>Llama2-13B<br/>~9.4GB VRAM"]
    end
    
    subgraph "API Layer"
        API["OpenAI API Server<br/>:8000<br/>Transparent quantization"]
        Gradio["Gradio Web Server<br/>:7860<br/>Multi-model support"]
    end
    
    API --> Ctrl
    Gradio --> Ctrl
    
    Ctrl --> W1
    Ctrl --> W2
    Ctrl --> W3
    
    W1 -.->|"register_worker()<br/>8-bit metadata"| Ctrl
    W2 -.->|"register_worker()<br/>GPTQ metadata"| Ctrl
    W3 -.->|"register_worker()<br/>AWQ metadata"| Ctrl
```

Quantization is transparent to the controller and API layers. Each model worker loads its model with the specified quantization method and registers with the controller. Clients interact with quantized models through the same OpenAI-compatible API endpoints without knowledge of the quantization backend.

**Sources:** [FastChat/README.md:179-224]()

## Memory and Performance Characteristics

### Memory Reduction

The following table summarizes memory requirements for different quantization methods:

| Model | FP16 VRAM | 8-bit VRAM | GPTQ 4-bit VRAM | AWQ 4-bit VRAM | Reduction |
|-------|-----------|------------|-----------------|----------------|-----------|
| Vicuna-7B | ~14 GB | ~7 GB | ~5.5 GB | ~5.5 GB | 60-62% |
| Vicuna-13B | ~28 GB | ~14 GB | ~8.7 GB | ~9.4 GB | 66-69% |
| LLaMA-13B | ~26 GB | ~13 GB | ~8.5 GB | ~9.4 GB | 64-67% |

**Sources:** [FastChat/README.md:107-164](), [FastChat/docs/gptq.md:52-60](), [FastChat/docs/awq.md:38-72]()

### Inference Speed

4-bit quantization methods provide significant speedup over FP16 on supported hardware:

**NVIDIA RTX A6000 (GPTQ):**

| Model | FP16 (ms/token) | GPTQ 4-bit (ms/token) | Speedup |
|-------|-----------------|----------------------|---------|
| Vicuna-7B | 26.06 | 12.43 | 2.1x |
| Vicuna-13B | 44.91 | 17.30 | 2.6x |
| LLaMA-2-13B | 47.28 | 20.28 | 2.3x |

**NVIDIA RTX A6000 (AWQ):**

| Model | FP16 (ms/token) | AWQ 4-bit (ms/token) | Speedup |
|-------|-----------------|---------------------|---------|
| Vicuna-7B | 26.06 | 12.43 | 2.1x |
| LLaMA-2-7B | 27.14 | 12.44 | 2.2x |
| Vicuna-13B | 44.91 | 17.30 | 2.6x |
| LLaMA-2-13B | 47.28 | 20.28 | 2.3x |

**NVIDIA RTX 4090 (AWQ):**

| Model | FP16 (ms/token) | AWQ 4-bit (ms/token) | Speedup |
|-------|-----------------|---------------------|---------|
| Vicuna-7B | 19.09 | 8.61 | 2.2x |
| LLaMA-2-7B | 19.97 | 8.66 | 2.3x |
| Vicuna-13B | OOM | 12.17 | N/A |
| LLaMA-2-13B | OOM | 13.54 | N/A |

The 4-bit quantization methods enable running larger models (13B parameters) on consumer GPUs that would otherwise encounter out-of-memory errors with FP16 weights.

**Sources:** [FastChat/docs/gptq.md:52-60](), [FastChat/docs/awq.md:38-72]()

## Command-Line Usage Patterns

### CLI Interface

Direct model interaction with quantization:

```bash
# 8-bit quantization
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-7b-v1.3 \
    --load-8bit

# 8-bit with CPU offloading (Linux only)
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-7b-v1.3 \
    --load-8bit \
    --cpu-offloading

# GPTQ 4-bit
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128

# AWQ 4-bit
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128
```

**Sources:** [FastChat/README.md:156-164](), [FastChat/docs/gptq.md:22-28](), [FastChat/docs/awq.md:23-36]()

### Model Worker

Distributed serving with quantized models:

```bash
# GPTQ worker
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128

# GPTQ with specific checkpoint and activation ordering
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-ckpt models/vicuna-7B-1.1-GPTQ-4bit-128g/vicuna-7B-1.1-GPTQ-4bit-128g.safetensors \
    --gptq-wbits 4 \
    --gptq-groupsize 128 \
    --gptq-act-order
```

**Sources:** [FastChat/docs/gptq.md:30-49]()

## Platform-Specific Considerations

### macOS (Metal Backend)

8-bit quantization is supported on Apple Silicon:

```bash
python3 -m fastchat.serve.cli \
    --model-path lmsys/vicuna-7b-v1.3 \
    --device mps \
    --load-8bit
```

Vicuna-7B achieves 1-2 tokens/second on a 32GB M1 MacBook with 8-bit compression.

**Sources:** [FastChat/README.md:135-141]()

### Linux Requirements

- **8-bit + CPU offloading:** Requires bitsandbytes package (Linux only)
- **GPTQ:** Requires CUDA setup and `quant-cuda` package installation
- **AWQ:** Requires CUDA setup and AWQ kernel compilation

**Sources:** [FastChat/README.md:166-167](), [FastChat/docs/gptq.md:8-20](), [FastChat/docs/awq.md:6-21]()

### Windows Support

GPTQ on Windows requires the `old-cuda` branch of GPTQ-for-LLaMa:

```bash
git clone https://github.com/qwopqwop200/GPTQ-for-LLaMa.git repositories/GPTQ-for-LLaMa
cd repositories/GPTQ-for-LLaMa
git switch old-cuda
```

**Sources:** [FastChat/docs/gptq.md:5-6]()

## Quality and Accuracy Trade-offs

### Perplexity Impact (GPTQ)

The following table shows perplexity (PPL) on the C4 dataset for LLaMA-13B with different GPTQ configurations:

| Configuration | Bits | Group Size | Act-Order | PPL (C4) | Quality vs FP16 |
|---------------|------|------------|-----------|----------|-----------------|
| FP16 baseline | 16 | N/A | N/A | 6.96 | 100% |
| GPTQ | 4 | 128 | true | 6.97 | 99.9% |
| GPTQ | 4 | 128 | false | 7.03 | 99.0% |
| GPTQ | 4 | -1 (per-channel) | false | 7.12 | 97.7% |

The `--gptq-act-order` flag provides better quality at a slight speed cost. Per-channel quantization (`--gptq-groupsize -1`) reduces memory further but with increased quality degradation.

**Sources:** [FastChat/docs/gptq.md:52-60]()

### 8-bit Quality

8-bit quantization provides "slightly degraded model quality" compared to FP16, making it suitable for most use cases where the ~2x memory reduction justifies the minor quality trade-off.

**Sources:** [FastChat/README.md:157]()

---

# Page: GPTQ 4-bit Quantization

# GPTQ 4-bit Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)

</details>



## Purpose and Scope

This document provides technical documentation for using GPTQ (Generalized Post-Training Quantization) 4-bit quantization in FastChat to reduce model memory requirements and improve inference performance. GPTQ enables running large language models like Vicuna-13B in approximately 8GB of VRAM compared to 26GB for FP16 weights, with minimal quality degradation.

For general information about quantization techniques, see [Model Quantization](#4.4). For alternative quantization methods, see [AWQ 4-bit Quantization](#4.4.2).

**Sources:** [FastChat/docs/gptq.md:1-60]()

## Overview

GPTQ is a post-training quantization technique that reduces model weights from 16-bit floating point to 4-bit integers. FastChat integrates with [GPTQ-for-LLaMa](https://github.com/qwopqwop200/GPTQ-for-LLaMa) to provide GPTQ inference support across its serving infrastructure.

### Key Benefits

| Aspect | FP16 Baseline | GPTQ 4-bit |
|--------|---------------|------------|
| Memory Usage (13B model) | 26,634 MiB | 8,448-8,699 MiB |
| Perplexity (C4 dataset) | 6.96 | 6.97-7.12 |
| Inference Speed | 1.0x | 0.89x-1.44x |
| Memory Reduction | - | ~67% |

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Integration Architecture

### GPTQ Components in FastChat

```mermaid
graph TB
    subgraph "FastChat Serving Layer"
        CLI["fastchat.serve.cli<br/>CLI Interface"]
        ModelWorker["fastchat.serve.model_worker<br/>Worker Process"]
        Controller["fastchat.serve.controller<br/>Controller"]
    end
    
    subgraph "GPTQ Integration"
        GPTQRepo["GPTQ-for-LLaMa<br/>repositories/GPTQ-for-LLaMa"]
        QuantCUDA["quant-cuda<br/>CUDA Kernels"]
        Branches["Branch Selection<br/>old-cuda (Windows)<br/>fastest-inference-4bit (Linux)"]
    end
    
    subgraph "Model Artifacts"
        QuantModel["Quantized Model Weights<br/>.safetensors or .pt"]
        ModelConfig["Model Configuration<br/>--gptq-wbits<br/>--gptq-groupsize<br/>--gptq-act-order"]
    end
    
    subgraph "Hardware"
        GPU["CUDA GPU<br/>Compute Capability 6.1+"]
    end
    
    CLI --> GPTQRepo
    ModelWorker --> GPTQRepo
    GPTQRepo --> QuantCUDA
    GPTQRepo --> Branches
    QuantCUDA --> GPU
    
    CLI --> ModelConfig
    ModelWorker --> ModelConfig
    ModelConfig --> QuantModel
    
    ModelWorker --> Controller
    
    QuantModel --> GPU
```

**Diagram: GPTQ Integration Architecture in FastChat**

The GPTQ integration consists of three main layers:

1. **FastChat Serving Layer**: Standard FastChat components (`cli` and `model_worker`) that provide the user-facing interface
2. **GPTQ Integration Layer**: The GPTQ-for-LLaMa repository cloned into `repositories/GPTQ-for-LLaMa` with platform-specific branches and CUDA kernel compilation
3. **Model Artifacts**: Quantized model files and runtime configuration parameters

**Sources:** [FastChat/docs/gptq.md:1-20]()

## Installation and Setup

### Environment Setup

GPTQ integration requires cloning the GPTQ-for-LLaMa repository and compiling CUDA kernels within the FastChat environment.

```bash
# Navigate to FastChat root directory
cd /path/to/FastChat

# Clone GPTQ-for-LLaMa into repositories directory
git clone https://github.com/qwopqwop200/GPTQ-for-LLaMa.git repositories/GPTQ-for-LLaMa
cd repositories/GPTQ-for-LLaMa
```

### Branch Selection

| Platform | Branch | Reason |
|----------|--------|--------|
| Windows | `old-cuda` | Compatible with older CUDA toolchains on Windows |
| Linux | `fastest-inference-4bit` | Optimized kernels for maximum performance |

```bash
# Linux users (recommended)
git switch fastest-inference-4bit

# Windows users
git switch old-cuda
```

### CUDA Kernel Compilation

```bash
# Install quant-cuda package in FastChat's virtualenv
python3 setup_cuda.py install

# Install additional dependencies
pip3 install texttable
```

The `setup_cuda.py` script compiles custom CUDA kernels (`quant-cuda` package) that provide optimized 4-bit matrix multiplication operations.

**Sources:** [FastChat/docs/gptq.md:8-20]()

## Configuration Parameters

### GPTQ Command-Line Arguments

FastChat exposes GPTQ configuration through command-line arguments accepted by both `fastchat.serve.cli` and `fastchat.serve.model_worker`:

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `--gptq-wbits` | int | Weight quantization bits | `4` |
| `--gptq-groupsize` | int | Group size for quantization | `128`, `-1` (channelwise) |
| `--gptq-ckpt` | str | Path to quantized checkpoint file | `.safetensors` or `.pt` path |
| `--gptq-act-order` | flag | Enable activation order for better accuracy | Present or absent |

### Parameter Trade-offs

```mermaid
graph LR
    subgraph "Groupsize Trade-offs"
        GS128["--gptq-groupsize 128<br/>Balanced"]
        GSMinus1["--gptq-groupsize -1<br/>Channelwise"]
        
        GS128 --> Accuracy1["Higher Accuracy<br/>PPL: 6.97"]
        GS128 --> Memory1["Higher Memory<br/>8699 MiB"]
        
        GSMinus1 --> Accuracy2["Lower Accuracy<br/>PPL: 7.12"]
        GSMinus1 --> Memory2["Lower Memory<br/>8448 MiB"]
    end
    
    subgraph "Activation Order Trade-offs"
        ActTrue["--gptq-act-order<br/>Enabled"]
        ActFalse["--gptq-act-order<br/>Disabled"]
        
        ActTrue --> Speed1["Slower Inference<br/>0.89x speed"]
        ActTrue --> Quality1["Better Quality<br/>PPL: 6.97"]
        
        ActFalse --> Speed2["Faster Inference<br/>1.33x speed"]
        ActFalse --> Quality2["Slightly Lower Quality<br/>PPL: 7.03"]
    end
```

**Diagram: GPTQ Parameter Configuration Trade-offs**

**Sources:** [FastChat/docs/gptq.md:22-49](), [FastChat/docs/gptq.md:51-60]()

## Usage Examples

### CLI Inference

```mermaid
graph LR
    User["User"] --> CLICommand["python3 -m fastchat.serve.cli"]
    CLICommand --> Args["Arguments<br/>--model-path<br/>--gptq-wbits<br/>--gptq-groupsize"]
    Args --> ModelLoad["Load Quantized Model"]
    ModelLoad --> Inference["4-bit Inference"]
    Inference --> Output["Chat Output"]
```

**Diagram: CLI Inference Flow**

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

This command loads the quantized Vicuna-7B model and starts an interactive CLI chat session using 4-bit weights with group size 128.

**Sources:** [FastChat/docs/gptq.md:22-28]()

### Model Worker Deployment

#### Basic Model Worker

```bash
# Download quantized model from Hugging Face
git lfs install
git clone https://huggingface.co/TheBloke/vicuna-7B-1.1-GPTQ-4bit-128g models/vicuna-7B-1.1-GPTQ-4bit-128g

# Start model worker with GPTQ
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

The model worker registers with the controller and serves the quantized model through FastChat's distributed serving architecture.

#### Advanced Configuration with Specific Checkpoint

```bash
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-ckpt models/vicuna-7B-1.1-GPTQ-4bit-128g/vicuna-7B-1.1-GPTQ-4bit-128g.safetensors \
    --gptq-wbits 4 \
    --gptq-groupsize 128 \
    --gptq-act-order
```

The `--gptq-ckpt` parameter explicitly specifies which quantized checkpoint file to load (useful when multiple checkpoint files exist in the model directory), and `--gptq-act-order` enables activation order quantization for improved accuracy at the cost of inference speed.

**Sources:** [FastChat/docs/gptq.md:30-49]()

### Integration with Distributed Serving

```mermaid
graph TB
    Controller["fastchat.serve.controller<br/>:21001"]
    
    Worker1["model_worker<br/>Vicuna-7B GPTQ<br/>--gptq-wbits 4<br/>--gptq-groupsize 128<br/>:31000"]
    
    Worker2["model_worker<br/>Vicuna-13B GPTQ<br/>--gptq-wbits 4<br/>--gptq-groupsize -1<br/>--gptq-act-order<br/>:31001"]
    
    APIServer["openai_api_server<br/>:8000"]
    
    GradioWeb["gradio_web_server<br/>:7860"]
    
    Controller --> Worker1
    Controller --> Worker2
    APIServer --> Controller
    GradioWeb --> Controller
    
    Worker1 --> GPU1["GPU 0<br/>~8.7 GB VRAM"]
    Worker2 --> GPU2["GPU 1<br/>~8.5 GB VRAM"]
```

**Diagram: GPTQ Workers in Distributed Architecture**

GPTQ-quantized models can be deployed as standard model workers in FastChat's distributed serving architecture. Multiple quantized models can run on different GPUs, managed by the central controller and accessible through the OpenAI API server or Gradio web interface.

**Sources:** [FastChat/docs/gptq.md:30-49]()

## Performance Benchmarks

### LLaMA-13B Benchmark Results

The following benchmark compares different GPTQ configurations against FP16 baseline for LLaMA-13B:

| Configuration | Branch | Bits | Group Size | Memory (MiB) | PPL (C4) | Median (s/token) | Act-Order | Speed |
|---------------|--------|------|------------|--------------|----------|------------------|-----------|-------|
| FP16 Baseline | fastest-inference-4bit | 16 | - | 26,634 | 6.96 | 0.0383 | - | 1.0x |
| GPTQ Triton | triton | 4 | 128 | 8,590 | 6.97 | 0.0551 | - | 0.69x |
| GPTQ (Act-Order) | fastest-inference-4bit | 4 | 128 | 8,699 | 6.97 | 0.0429 | true | 0.89x |
| GPTQ (Optimized) | fastest-inference-4bit | 4 | 128 | 8,699 | 7.03 | 0.0287 | false | 1.33x |
| GPTQ (Channelwise) | fastest-inference-4bit | 4 | -1 | 8,448 | 7.12 | 0.0284 | false | 1.44x |

### Key Observations

1. **Memory Reduction**: GPTQ achieves ~67% memory reduction (26,634 MiB → ~8,500 MiB) enabling deployment on consumer GPUs
2. **Quality Preservation**: Perplexity increases from 6.96 to 6.97-7.12 (0.1-2.3% degradation), indicating minimal quality loss
3. **Speed Variations**: 
   - Triton backend: 0.69x speed (slower than FP16)
   - Optimized CUDA kernels: 1.33x-1.44x speed (faster than FP16)
   - Activation order enabled: 0.89x speed (accuracy vs. speed trade-off)
4. **Optimal Configuration**: `--gptq-wbits 4 --gptq-groupsize -1` without activation order provides the best speed (1.44x) with minimal memory (8,448 MiB) and acceptable quality (PPL 7.12)

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Technical Details

### Quantization Process

```mermaid
graph LR
    FP16["FP16 Weights<br/>16 bits per parameter"]
    Calibration["Calibration Data<br/>C4 dataset samples"]
    Quantization["GPTQ Algorithm<br/>Layer-wise quantization<br/>Hessian matrix computation"]
    INT4["INT4 Weights<br/>4 bits per parameter"]
    Scales["Scaling Factors<br/>Per-group or per-channel"]
    
    FP16 --> Quantization
    Calibration --> Quantization
    Quantization --> INT4
    Quantization --> Scales
    
    INT4 --> Storage["Reduced Storage<br/>4x compression"]
    Scales --> Storage
```

**Diagram: GPTQ Quantization Process**

GPTQ performs layer-wise quantization using calibration data and Hessian matrix approximations to minimize quantization error. The process generates:
- 4-bit integer weights (INT4)
- Scaling factors (per-group or per-channel)
- Optionally, activation order metadata

**Sources:** [FastChat/docs/gptq.md:1-60]()

### Runtime Inference

During inference, the quantized weights are dequantized on-the-fly using custom CUDA kernels:

1. Load 4-bit weights from memory
2. Apply scaling factors per group/channel
3. Perform matrix multiplication using optimized kernels
4. Continue with standard transformer operations

The `quant-cuda` package provides optimized CUDA implementations for these operations, achieving speedups over FP16 despite the dequantization overhead.

### Group Size Impact

- **Group Size 128** (`--gptq-groupsize 128`): Weights are grouped into blocks of 128, with one scaling factor per group. Provides better accuracy with slightly higher memory.
- **Channelwise** (`--gptq-groupsize -1`): One scaling factor per output channel (entire weight vector). Minimizes memory overhead, slightly lower accuracy.

### Activation Order

The `--gptq-act-order` flag enables reordering of weights based on activation statistics during quantization, which:
- Improves quantization accuracy (lower perplexity)
- Requires additional metadata storage
- Slows down inference due to reordering overhead during runtime
- Recommended when quality is prioritized over speed

**Sources:** [FastChat/docs/gptq.md:51-60]()

## Platform-Specific Considerations

### Windows

```bash
cd repositories/GPTQ-for-LLaMa
git switch old-cuda
python3 setup_cuda.py install
```

Windows users must use the `old-cuda` branch due to compatibility with Windows CUDA toolchains. Performance may differ from Linux benchmarks.

### Linux

```bash
cd repositories/GPTQ-for-LLaMa
git switch fastest-inference-4bit
python3 setup_cuda.py install
```

Linux users should use the `fastest-inference-4bit` branch for optimal performance with the latest CUDA kernel optimizations.

### CUDA Requirements

- CUDA Toolkit 11.0 or higher
- GPU with Compute Capability 6.1 or higher (Pascal architecture or newer)
- Compatible PyTorch installation with CUDA support

**Sources:** [FastChat/docs/gptq.md:5-20]()

## Model Availability

Pre-quantized GPTQ models are available on Hugging Face, typically with naming patterns:
- `{model-name}-GPTQ-4bit-{groupsize}g`
- Example: `vicuna-7B-1.1-GPTQ-4bit-128g`

Common checkpoint file formats:
- `.safetensors` (recommended, faster loading)
- `.pt` (PyTorch pickle format)

Use `git lfs` to download these models efficiently:

```bash
git lfs install
git clone https://huggingface.co/TheBloke/vicuna-7B-1.1-GPTQ-4bit-128g
```

**Sources:** [FastChat/docs/gptq.md:30-36]()

## Comparison with Other Quantization Methods

| Method | Precision | Calibration | Speed | Memory | Quality |
|--------|-----------|-------------|-------|---------|---------|
| FP16 | 16-bit | None | Baseline | 100% | Baseline |
| GPTQ | 4-bit | Required | 0.89x-1.44x | ~33% | PPL +0.1-2.3% |
| AWQ | 4-bit | Required | ~1.5x | ~33% | PPL +0.1% |

For AWQ quantization details, see [AWQ 4-bit Quantization](#4.4.2).

**Sources:** [FastChat/docs/gptq.md:51-60]()

---

# Page: AWQ 4-bit Quantization

# AWQ 4-bit Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/awq.md](FastChat/docs/awq.md)

</details>



## Purpose and Scope

This document covers AWQ (Activation-aware Weight Quantization) 4-bit quantization in FastChat, which enables efficient inference of large language models with reduced memory footprint and accelerated token generation. AWQ is integrated from the [MIT Han Lab's llm-awq repository](https://github.com/mit-han-lab/llm-awq) and provides an alternative quantization approach to GPTQ (see [GPTQ 4-bit Quantization](#4.4.1) for comparison).

This page documents AWQ installation, configuration, usage patterns, and performance characteristics within FastChat's serving infrastructure.

Sources: [FastChat/docs/awq.md:1-3]()

## Overview

AWQ implements activation-aware weight quantization that reduces model weights from 16-bit to 4-bit precision while maintaining accuracy through careful handling of activation distributions. Unlike uniform quantization, AWQ analyzes activation patterns to protect salient weights from quantization error.

**Key characteristics:**
- **Memory reduction**: ~3x reduction compared to FP16 models
- **Speed improvement**: 2-3x faster token generation on NVIDIA GPUs
- **Group-based quantization**: Typically uses group size of 128 for weight clustering
- **Model compatibility**: Supports Vicuna, LLaMA 2, and other models in the FastChat ecosystem

```mermaid
graph TB
    subgraph "AWQ Integration Architecture"
        CLI["fastchat.serve.cli<br/>CLI Interface"]
        Worker["fastchat.serve.model_worker<br/>Model Worker"]
        
        subgraph "AWQ Components"
            AWQLoader["AWQ Model Loader<br/>--awq-wbits, --awq-groupsize"]
            AWQKernels["AWQ CUDA Kernels<br/>repositories/llm-awq/awq/kernels"]
            AWQPackage["llm-awq Package<br/>4-bit Weight Ops"]
        end
        
        subgraph "Model Artifacts"
            QuantizedWeights["Quantized Model Weights<br/>4-bit INT format<br/>e.g., vicuna-7b-v1.3-4bit-g128-awq"]
            GroupScales["Per-Group Scales<br/>FP16 scale factors"]
        end
        
        CLI -->|"--awq-wbits 4"| AWQLoader
        Worker -->|"loads quantized model"| AWQLoader
        AWQLoader --> AWQPackage
        AWQPackage --> AWQKernels
        AWQLoader --> QuantizedWeights
        AWQLoader --> GroupScales
    end
    
    subgraph "Inference Pipeline"
        Input["User Prompt"]
        Output["Generated Tokens"]
        
        Input --> CLI
        CLI --> Output
    end
```

**Diagram: AWQ Integration in FastChat**

Sources: [FastChat/docs/awq.md:1-5]()

## Installation

AWQ requires separate installation of the llm-awq package and compilation of CUDA kernels. The installation must be performed in a dedicated conda environment due to specific PyTorch dependencies.

### Installation Steps

```mermaid
graph LR
    Step1["1. Create Conda Env<br/>python=3.10"]
    Step2["2. Install FastChat<br/>pip install -e ."]
    Step3["3. Clone llm-awq<br/>repositories/llm-awq"]
    Step4["4. Install AWQ Package<br/>pip install -e ."]
    Step5["5. Build CUDA Kernels<br/>awq/kernels/setup.py"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

**Diagram: AWQ Installation Sequence**

### Detailed Installation Commands

| Step | Command | Purpose |
|------|---------|---------|
| 1. Environment | `conda create -n fastchat-awq python=3.10 -y` | Create isolated Python 3.10 environment |
| 2. Activate | `conda activate fastchat-awq` | Activate AWQ environment |
| 3. Update pip | `pip install --upgrade pip` | Enable PEP 660 editable installs |
| 4. FastChat | `pip install -e .` | Install FastChat in editable mode |
| 5. Clone AWQ | `git clone https://github.com/mit-han-lab/llm-awq repositories/llm-awq` | Clone AWQ source repository |
| 6. Install AWQ | `cd repositories/llm-awq && pip install -e .` | Install AWQ Python package |
| 7. Build Kernels | `cd awq/kernels && python setup.py install` | Compile CUDA kernels for 4-bit operations |

**Prerequisites:**
- CUDA toolkit compatible with your PyTorch installation
- GCC/G++ compiler for kernel compilation
- Git LFS for downloading quantized model weights

Sources: [FastChat/docs/awq.md:5-21]()

## Using AWQ Models

### CLI Inference

AWQ models are invoked through FastChat's CLI with specific command-line arguments that configure the quantization parameters.

**Basic usage pattern:**

```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128
```

**Command-line arguments:**

| Argument | Required | Description | Typical Value |
|----------|----------|-------------|---------------|
| `--model-path` | Yes | Path to quantized model directory | `models/vicuna-7b-v1.3-4bit-g128-awq` |
| `--awq-wbits` | Yes | Bit width for weights | `4` |
| `--awq-groupsize` | Yes | Group size for quantization | `128` |

### Downloading Pre-Quantized Models

FastChat supports AWQ models hosted on Hugging Face Hub. Models follow a naming convention indicating quantization configuration:

**Model naming pattern:** `{model-name}-{size}-{version}-{wbits}bit-g{groupsize}-awq`

**Example download:**

```bash
# Install git-lfs if not already present
git lfs install

# Clone pre-quantized model
git clone https://huggingface.co/mit-han-lab/vicuna-7b-v1.3-4bit-g128-awq
```

**Available pre-quantized models:**
- `vicuna-7b-v1.3-4bit-g128-awq`
- `llama2-7b-chat-4bit-g128-awq`
- `vicuna-13b-v1.3-4bit-g128-awq`
- `llama2-13b-chat-4bit-g128-awq`

Sources: [FastChat/docs/awq.md:23-36]()

## Performance Benchmarks

AWQ provides significant performance improvements through memory reduction and inference acceleration. All benchmarks use group size 128, which represents the optimal balance between accuracy and efficiency.

### Memory Consumption

Memory usage comparison shows ~3x reduction with AWQ quantization:

| Model | Precision | Memory (MiB) | Reduction |
|-------|-----------|--------------|-----------|
| vicuna-7b | FP16 | 13,543 | baseline |
| vicuna-7b | AWQ 4-bit | 5,547 | 2.4x |
| llama2-7b-chat | FP16 | 13,543 | baseline |
| llama2-7b-chat | AWQ 4-bit | 5,547 | 2.4x |
| vicuna-13b | FP16 | 25,647 | baseline |
| vicuna-13b | AWQ 4-bit | 9,355 | 2.7x |
| llama2-13b-chat | FP16 | 25,647 | baseline |
| llama2-13b-chat | AWQ 4-bit | 9,355 | 2.7x |

### Inference Speed - NVIDIA RTX A6000

Professional GPU workstation performance with detailed speed metrics:

| Model | Bits | Speed (ms/token) | Speedup |
|-------|------|------------------|---------|
| vicuna-7b | 16 | 26.06 | baseline |
| vicuna-7b | 4 | 12.43 | **2.1x** |
| llama2-7b-chat | 16 | 27.14 | baseline |
| llama2-7b-chat | 4 | 12.44 | **2.2x** |
| vicuna-13b | 16 | 44.91 | baseline |
| vicuna-13b | 4 | 17.30 | **2.6x** |
| llama2-13b-chat | 16 | 47.28 | baseline |
| llama2-13b-chat | 4 | 20.28 | **2.3x** |

### Inference Speed - NVIDIA RTX 4090

Consumer GPU performance showing ability to run larger models within 24GB VRAM:

| Model | AWQ 4-bit (ms/token) | FP16 (ms/token) | Speedup |
|-------|---------------------|-----------------|---------|
| vicuna-7b | 8.61 | 19.09 | **2.2x** |
| llama2-7b-chat | 8.66 | 19.97 | **2.3x** |
| vicuna-13b | 12.17 | OOM | **enables model** |
| llama2-13b-chat | 13.54 | OOM | **enables model** |

**Note:** 13B models cannot run in FP16 on RTX 4090's 24GB VRAM, demonstrating AWQ's critical role in enabling larger models on consumer hardware.

### Inference Speed - NVIDIA Jetson Orin

Edge device performance for deployment in resource-constrained environments:

| Model | AWQ 4-bit (ms/token) | FP16 (ms/token) | Speedup |
|-------|---------------------|-----------------|---------|
| vicuna-7b | 65.34 | 93.12 | **1.4x** |
| llama2-7b-chat | 75.11 | 104.71 | **1.4x** |
| vicuna-13b | 115.40 | OOM | **enables model** |
| llama2-13b-chat | 136.81 | OOM | **enables model** |

Sources: [FastChat/docs/awq.md:38-71]()

## Configuration Parameters

### Quantization Parameters

AWQ requires two primary configuration parameters that affect the quantization granularity and accuracy:

```mermaid
graph TB
    subgraph "AWQ Configuration Space"
        WBits["--awq-wbits<br/>Weight Bit Width"]
        GroupSize["--awq-groupsize<br/>Quantization Granularity"]
        
        subgraph "wbits Values"
            W4["4-bit<br/>Standard Configuration"]
            W3["3-bit<br/>Experimental"]
        end
        
        subgraph "groupsize Values"
            G32["32<br/>Fine-grained"]
            G64["64<br/>Balanced"]
            G128["128<br/>Standard<br/>Recommended"]
            G256["256<br/>Coarse-grained"]
        end
        
        WBits --> W4
        WBits --> W3
        GroupSize --> G32
        GroupSize --> G64
        GroupSize --> G128
        GroupSize --> G256
    end
    
    subgraph "Trade-offs"
        Accuracy["Model Accuracy"]
        Speed["Inference Speed"]
        Memory["Memory Usage"]
        
        G128 -.->|"optimal balance"| Accuracy
        W4 -.->|"3x reduction"| Memory
        W4 -.->|"2-3x faster"| Speed
    end
```

**Diagram: AWQ Parameter Configuration Space**

**Parameter details:**

| Parameter | Type | Range | Recommended | Impact |
|-----------|------|-------|-------------|--------|
| `--awq-wbits` | int | 2-8 | 4 | Lower values = more compression, faster inference |
| `--awq-groupsize` | int | 32, 64, 128, 256 | 128 | Smaller values = finer granularity, better accuracy |

**Group size trade-offs:**
- **32**: Highest accuracy, slower quantization, larger scale storage
- **64**: Good accuracy, moderate overhead
- **128**: **Recommended** - optimal accuracy/speed/memory balance
- **256**: Fastest quantization, reduced accuracy

### Model Compatibility

AWQ integration in FastChat works through the CLI and model worker infrastructure:

```mermaid
graph LR
    subgraph "FastChat Entry Points"
        CLI["fastchat.serve.cli"]
        Worker["fastchat.serve.model_worker"]
    end
    
    subgraph "AWQ Configuration"
        Args["Command-line Args<br/>--awq-wbits<br/>--awq-groupsize"]
    end
    
    subgraph "AWQ Backend"
        Loader["AWQ Model Loader"]
        Kernels["CUDA Kernels"]
        Inference["4-bit Inference Engine"]
    end
    
    CLI --> Args
    Worker --> Args
    Args --> Loader
    Loader --> Kernels
    Kernels --> Inference
```

**Diagram: AWQ Configuration Flow in FastChat**

Sources: [FastChat/docs/awq.md:31-36]()

## Integration with FastChat Architecture

AWQ integrates into FastChat's model serving infrastructure as a quantization backend, sitting between the model loading layer and the inference engine.

```mermaid
graph TB
    subgraph "User Layer"
        User["User Request"]
    end
    
    subgraph "FastChat Serving Layer"
        CLI["fastchat.serve.cli"]
        Worker["fastchat.serve.model_worker"]
        Controller["fastchat.serve.controller"]
    end
    
    subgraph "Model Loading Layer"
        Adapter["Model Adapter<br/>fastchat.model.model_adapter"]
        
        subgraph "Quantization Backends"
            AWQ["AWQ Backend<br/>llm-awq package"]
            GPTQ["GPTQ Backend"]
            FP16["Standard FP16"]
        end
    end
    
    subgraph "Hardware Layer"
        GPU["CUDA GPU<br/>AWQ Kernels"]
    end
    
    User --> CLI
    CLI --> Worker
    Worker --> Controller
    Controller --> Adapter
    
    Adapter -->|"--awq-wbits flag"| AWQ
    Adapter -->|"--gptq-wbits flag"| GPTQ
    Adapter -->|"default"| FP16
    
    AWQ --> GPU
    GPTQ --> GPU
    FP16 --> GPU
```

**Diagram: AWQ in FastChat Serving Stack**

**Integration points:**

1. **CLI layer** [fastchat/serve/cli.py](): Accepts AWQ configuration flags
2. **Model worker** [fastchat/serve/model_worker.py](): Initializes AWQ backend
3. **Model adapter**: Routes quantization requests to appropriate backend
4. **CUDA kernels**: Execute 4-bit matrix operations

Sources: [FastChat/docs/awq.md:1-36]()

## Comparison with Other Quantization Methods

### AWQ vs. GPTQ

Both AWQ and GPTQ provide 4-bit quantization, but differ in their approach and performance characteristics:

| Characteristic | AWQ | GPTQ |
|----------------|-----|------|
| **Quantization approach** | Activation-aware, protects salient weights | Layer-wise optimal brain quantization |
| **Speed** | 2-3x faster than FP16 | 2-3x faster than FP16 |
| **Memory** | ~3x reduction | ~3x reduction |
| **Accuracy preservation** | High (activation-based) | High (layer-wise optimization) |
| **Quantization time** | Faster | Slower |
| **Group size** | Typically 128 | Typically 128 |
| **CUDA kernel dependency** | Yes (custom kernels) | Yes (custom kernels) |

**When to use AWQ:**
- Fast quantization pipeline required
- Prioritize activation-aware weight protection
- Models with high activation variance

**When to use GPTQ (see [GPTQ 4-bit Quantization](#4.4.1)):**
- Maximum accuracy preservation needed
- Layer-wise optimization preferred
- Established production use cases

Sources: [FastChat/docs/awq.md:1-71]()

## Best Practices

### Environment Setup

1. **Dedicated environment**: Always use separate conda environment for AWQ to avoid dependency conflicts
2. **CUDA compatibility**: Ensure CUDA toolkit version matches PyTorch installation
3. **Git LFS**: Install before downloading quantized models to properly fetch large weight files

### Model Selection

1. **Group size 128**: Use recommended group size unless specific requirements dictate otherwise
2. **Pre-quantized models**: Download pre-quantized models from Hugging Face Hub rather than quantizing locally
3. **Model naming**: Follow naming convention to track quantization configuration

### Performance Optimization

1. **Batch size**: AWQ benefits from larger batch sizes due to reduced memory overhead
2. **Hardware selection**: AWQ shows best performance on NVIDIA GPUs with compute capability ≥ 7.0
3. **Context length**: Memory savings enable longer context windows within same VRAM budget

### Troubleshooting

**Common issues:**

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA kernel compilation fails | Incompatible GCC/CUDA versions | Use GCC 9-11 with CUDA 11.x |
| Import error: `llm_awq` not found | AWQ package not installed | Reinstall AWQ: `pip install -e .` in llm-awq directory |
| Slow inference despite quantization | CUDA kernels not built | Rebuild kernels: `python setup.py install` in awq/kernels |
| Model loading hangs | Git LFS weights not downloaded | Run `git lfs pull` in model directory |

Sources: [FastChat/docs/awq.md:5-71]()

## Summary

AWQ 4-bit quantization provides FastChat with efficient inference capabilities through:

- **Memory efficiency**: ~3x reduction enabling larger models on constrained hardware
- **Speed improvement**: 2-3x faster token generation across GPU platforms
- **Easy integration**: Simple command-line flags for AWQ activation
- **Production ready**: Pre-quantized models available for immediate deployment

For alternative quantization approaches, see [GPTQ 4-bit Quantization](#4.4.1). For high-performance serving without quantization, see [vLLM Integration](#4.5).

Sources: [FastChat/docs/awq.md:1-71]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)
- [FastChat/docs/vllm_integration.md](FastChat/docs/vllm_integration.md)

</details>



## Purpose and Scope

This document describes how to use vLLM workers in FastChat for high-performance model serving. The vLLM integration replaces the standard model worker with an optimized implementation that provides continuous batching and significantly higher throughput (~10x improvement over standard workers).

For information about standard model workers, see [Model Workers](#3.2). For general model support and configuration, see [Model Support](#4).

**Sources:** [FastChat/docs/vllm_integration.md:1-20]()

## What is vLLM?

vLLM is a high-performance inference engine that implements:
- **Continuous batching**: Dynamically batches incoming requests instead of static batching
- **PagedAttention**: Efficient memory management for key-value caches
- **Optimized CUDA kernels**: Faster attention and sampling operations

When integrated with FastChat, the `fastchat.serve.vllm_worker` module replaces `fastchat.serve.model_worker` while maintaining full compatibility with FastChat's controller and API server infrastructure.

**Performance Benefits:**
- ~10x higher throughput compared to standard workers
- Better GPU utilization through continuous batching
- Lower latency per request under load
- More efficient memory usage for concurrent requests

**Sources:** [FastChat/docs/vllm_integration.md:1-5](), [FastChat/README.md:6-7]()

## Architecture Integration

The following diagram shows how vLLM workers integrate into FastChat's distributed serving architecture:

```mermaid
graph TB
    subgraph "Control Plane"
        Controller["Controller<br/>fastchat.serve.controller<br/>Port: 21001"]
    end
    
    subgraph "Client Interfaces"
        CLI["CLI<br/>fastchat.serve.cli"]
        GradioWeb["Gradio Web<br/>fastchat.serve.gradio_web_server"]
        OpenAIAPI["OpenAI API<br/>fastchat.serve.openai_api_server<br/>Port: 8000"]
    end
    
    subgraph "Worker Types"
        StandardWorker["Standard Worker<br/>fastchat.serve.model_worker"]
        VLLMWorker["vLLM Worker<br/>fastchat.serve.vllm_worker<br/>Port: 31000-31XXX"]
        MultiWorker["Multi-Model Worker<br/>fastchat.serve.multi_model_worker"]
    end
    
    subgraph "vLLM Components"
        VLLMEngine["vLLM Engine<br/>Continuous Batching<br/>PagedAttention"]
        ModelWeights["Model Weights<br/>Hugging Face Format"]
    end
    
    CLI --> Controller
    GradioWeb --> Controller
    OpenAIAPI --> Controller
    
    Controller -->|"HTTP/RPC"| StandardWorker
    Controller -->|"HTTP/RPC"| VLLMWorker
    Controller -->|"HTTP/RPC"| MultiWorker
    
    VLLMWorker -->|"loads"| ModelWeights
    VLLMWorker -->|"uses"| VLLMEngine
    
    VLLMWorker -.->|"registers at startup"| Controller
```

**Key Components:**
- **`fastchat.serve.vllm_worker`**: Drop-in replacement for `model_worker` that wraps vLLM engine
- **Controller**: Routes requests to vLLM workers identically to standard workers
- **vLLM Engine**: External library providing optimized inference
- **Worker Registration**: vLLM workers register with controller using same protocol as standard workers

**Sources:** [FastChat/README.md:175-223](), [FastChat/docs/commands/local_cluster.md:1-38]()

## Installation

### Installing vLLM

vLLM must be installed separately from FastChat:

```bash
pip install vllm
```

**Supported Models:** vLLM supports a subset of FastChat's model catalog. Refer to [vLLM's supported models list](https://vllm.readthedocs.io/en/latest/models/supported_models.html) for compatibility information.

**System Requirements:**
- CUDA-compatible GPU
- Python 3.8+
- CUDA 11.8 or higher

**Sources:** [FastChat/docs/vllm_integration.md:7-10]()

## Basic Usage

### Single vLLM Worker

The minimal setup requires launching a controller and a vLLM worker:

**Step 1: Launch Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Launch vLLM Worker**
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.3
```

**Step 3: (Optional) Launch Web Interface**
```bash
python3 -m fastchat.serve.gradio_web_server
```

Or launch the OpenAI-compatible API server:
```bash
python3 -m fastchat.serve.openai_api_server --host 0.0.0.0 --port 8000
```

**Sources:** [FastChat/docs/vllm_integration.md:12-15](), [FastChat/README.md:183-223]()

## Configuration Options

### Command-Line Arguments

The `vllm_worker` module accepts the following key arguments:

| Argument | Description | Example |
|----------|-------------|---------|
| `--model-path` | Path or Hugging Face repo ID | `lmsys/vicuna-7b-v1.3` |
| `--model-name` | Name to register with controller | `vicuna-7b` |
| `--controller` | Controller URL | `http://localhost:21001` |
| `--host` | Worker bind host | `0.0.0.0` |
| `--port` | Worker bind port | `31000` |
| `--worker-address` | External worker address | `http://$(hostname):31000` |
| `--num-gpus` | Number of GPUs to use | `2` |
| `--tokenizer` | Override tokenizer path | `hf-internal-testing/llama-tokenizer` |

### Tokenizer Override

Some models may encounter tokenizer errors. Use the `--tokenizer` argument to specify an alternative tokenizer:

```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --tokenizer hf-internal-testing/llama-tokenizer
```

**Sources:** [FastChat/docs/vllm_integration.md:17-20](), [FastChat/docs/commands/local_cluster.md:6-33]()

## Multi-GPU Configuration

### Tensor Parallelism

To use multiple GPUs for a single model with tensor parallelism, use the `--num-gpus` argument:

```bash
# Ray must be initialized first for multi-GPU
CUDA_VISIBLE_DEVICES=2,3 ray start --head

# Launch worker with 2 GPUs
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-33b-v1.3 \
    --model-name vicuna-33b \
    --controller http://localhost:21001 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker-address http://$(hostname):31002 \
    --num-gpus 2
```

**Requirements:**
- Ray must be initialized when using `--num-gpus > 1`
- Use `ray start --head` before launching the worker
- All specified GPUs must be visible via `CUDA_VISIBLE_DEVICES`

**Sources:** [FastChat/docs/commands/local_cluster.md:9-10]()

### Multiple Single-GPU Workers

For serving the same model with higher throughput, launch multiple workers on different GPUs:

```bash
# Worker 0 on GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000

# Worker 1 on GPU 1
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31001 \
    --worker-address http://$(hostname):31001
```

The controller will load-balance requests across both workers serving `vicuna-13b`.

**Sources:** [FastChat/docs/commands/local_cluster.md:6-7]()

## Distributed Deployment

### Multi-Node Cluster Example

The following diagram illustrates a typical distributed deployment with vLLM workers across multiple nodes:

```mermaid
graph TB
    subgraph "Node-01: Control Node"
        Controller["Controller<br/>Port 10002<br/>python3 -m fastchat.serve.controller"]
        Worker1["vLLM Worker<br/>GPU 0, Port 31000<br/>vicuna-13b-v1.5"]
        Worker2["vLLM Worker<br/>GPU 1, Port 31001<br/>vicuna-13b-v1.5"]
        Worker3["vLLM Worker<br/>GPU 2-3, Port 31002<br/>vicuna-33b-v1.3<br/>--num-gpus 2"]
    end
    
    subgraph "Node-02: Worker Node"
        Worker4["vLLM Worker<br/>GPU 0, Port 31000<br/>llama-2-13b-chat"]
        Worker5["vLLM Worker<br/>GPU 1, Port 31001<br/>llama-2-13b-chat"]
        Worker6["vLLM Worker<br/>GPU 2, Port 31002<br/>llama-2-7b-chat"]
        Worker7["vLLM Worker<br/>GPU 3, Port 31003<br/>wizardlm-13b"]
    end
    
    subgraph "Node-03: Worker Node"
        Worker8["vLLM Worker<br/>GPU 0-1, Port 31000<br/>mpt-30b-chat<br/>--num-gpus 2"]
        Worker9["vLLM Worker<br/>GPU 2-3, Port 31002<br/>guanaco-33b<br/>--num-gpus 2"]
    end
    
    Worker1 -->|"registers"| Controller
    Worker2 -->|"registers"| Controller
    Worker3 -->|"registers"| Controller
    Worker4 -->|"registers over network"| Controller
    Worker5 -->|"registers over network"| Controller
    Worker6 -->|"registers over network"| Controller
    Worker7 -->|"registers over network"| Controller
    Worker8 -->|"registers over network"| Controller
    Worker9 -->|"registers over network"| Controller
```

### Node-01 Configuration

```bash
# Launch controller
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002

# Single-GPU workers
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31001 \
    --worker-address http://$(hostname):31001

# Multi-GPU worker with Ray
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-33b-v1.3 \
    --model-name vicuna-33b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker-address http://$(hostname):31002 \
    --num-gpus 2
```

### Node-02 Configuration

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path meta-llama/Llama-2-13b-chat-hf \
    --model-name llama-2-13b-chat \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000 \
    --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
    --model-path meta-llama/Llama-2-13b-chat-hf \
    --model-name llama-2-13b-chat \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31001 \
    --worker-address http://$(hostname):31001 \
    --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.vllm_worker \
    --model-path meta-llama/Llama-2-7b-chat-hf \
    --model-name llama-2-7b-chat \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker-address http://$(hostname):31002 \
    --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
    --model-path WizardLM/WizardLM-13B-V1.1 \
    --model-name wizardlm-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31003 \
    --worker-address http://$(hostname):31003
```

### Node-03 Configuration

```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path mosaicml/mpt-30b-chat \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000 \
    --num-gpus 2

python3 -m fastchat.serve.vllm_worker \
    --model-path timdettmers/guanaco-33b-merged \
    --model-name guanaco-33b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker-address http://$(hostname):31002 \
    --num-gpus 2 \
    --tokenizer hf-internal-testing/llama-tokenizer
```

**Key Configuration Points:**
- **Controller Address**: All workers specify `--controller http://node-01:10002` to register with the central controller
- **Worker Address**: The `--worker-address` must be network-accessible from the controller (use `$(hostname)` for automatic resolution)
- **Port Allocation**: Each worker on the same node must use a unique port
- **GPU Assignment**: `CUDA_VISIBLE_DEVICES` controls which GPUs are visible to each worker

**Sources:** [FastChat/docs/commands/local_cluster.md:1-33]()

## Worker Registration Flow

The following diagram shows the sequence of operations when a vLLM worker starts and registers with the controller:

```mermaid
sequenceDiagram
    participant VW as "vllm_worker<br/>fastchat.serve.vllm_worker"
    participant VE as "vLLM Engine"
    participant HF as "Hugging Face Hub"
    participant C as "Controller<br/>fastchat.serve.controller"
    
    VW->>VW: "Parse command-line args"
    VW->>HF: "Download model weights<br/>(if not cached)"
    HF-->>VW: "Model files"
    
    VW->>VE: "Initialize vLLM engine"
    Note over VE: "PagedAttention setup<br/>CUDA kernels loaded<br/>KV cache allocated"
    VE-->>VW: "Engine ready"
    
    VW->>VW: "Start HTTP server<br/>on --host:--port"
    
    VW->>C: "POST /register_worker<br/>{model_names, worker_addr, ...}"
    C-->>VW: "Registration confirmed"
    
    Note over VW: "Worker ready<br/>Listening for requests"
    
    C->>VW: "POST /worker_generate_stream<br/>{prompt, params}"
    VW->>VE: "Generate with continuous batching"
    VE-->>VW: "Stream tokens"
    VW-->>C: "Stream response"
```

**Registration Payload:**
- Model names supported by the worker
- Worker address (from `--worker-address`)
- Available generation parameters
- Model metadata

**Sources:** [FastChat/docs/commands/local_cluster.md:1-38](), [FastChat/README.md:190-200]()

## Testing Worker Connection

After launching workers, verify connectivity using the test message utility:

```bash
python3 -m fastchat.serve.test_message \
    --model vicuna-13b \
    --controller http://localhost:10002
```

This sends a test request through the controller to the specified model worker. A successful response confirms the worker is registered and functioning.

**Sources:** [FastChat/docs/commands/local_cluster.md:36-38](), [FastChat/README.md:196-200]()

## Performance Characteristics

### vLLM Worker vs Standard Worker

| Metric | Standard Worker | vLLM Worker |
|--------|----------------|-------------|
| **Batching Strategy** | Static batching | Continuous batching |
| **Throughput** | Baseline | ~10x higher |
| **Memory Efficiency** | Standard KV cache | PagedAttention |
| **Latency (single request)** | Similar | Similar |
| **Latency (under load)** | Higher | Lower |
| **GPU Utilization** | Variable | Higher |

**When to Use vLLM Workers:**
- High-throughput production deployments
- Serving multiple concurrent users
- Cost optimization (fewer GPUs for same throughput)
- Models supported by vLLM

**When to Use Standard Workers:**
- Models not supported by vLLM
- Development and debugging
- Special model architectures or custom code
- Minimal dependency environments

**Sources:** [FastChat/docs/vllm_integration.md:2-3]()

## Troubleshooting

### Common Issues

**Issue 1: Tokenizer Errors**

```
Error: tokenizer not found or incompatible
```

**Solution:** Specify an alternative tokenizer:
```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --tokenizer hf-internal-testing/llama-tokenizer
```

**Issue 2: Ray Initialization Required**

```
Error: Ray not initialized for multi-GPU
```

**Solution:** Initialize Ray before launching multi-GPU workers:
```bash
CUDA_VISIBLE_DEVICES=0,1 ray start --head
python3 -m fastchat.serve.vllm_worker --model-path ... --num-gpus 2
```

**Issue 3: Worker Not Registering**

**Symptoms:** Controller does not see the worker; requests fail

**Solution Checklist:**
1. Verify controller is running and accessible at specified address
2. Check `--worker-address` is network-accessible from controller
3. Ensure no firewall rules blocking the worker port
4. Confirm `--model-name` matches expected name

**Issue 4: Out of Memory (OOM)**

**Solution:** Use tensor parallelism with `--num-gpus` to distribute model across multiple GPUs, or use quantization (see [Model Quantization](#4.4)).

**Sources:** [FastChat/docs/vllm_integration.md:17-20](), [FastChat/docs/commands/local_cluster.md:9-10]()

## Integration with OpenAI API Server

vLLM workers integrate seamlessly with FastChat's OpenAI-compatible API server:

```bash
# Launch controller
python3 -m fastchat.serve.controller

# Launch vLLM worker
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-7b-v1.3

# Launch OpenAI API server
python3 -m fastchat.serve.openai_api_server \
    --host 0.0.0.0 \
    --port 8000
```

Clients can then use the OpenAI SDK to interact with the vLLM-powered backend:

```python
import openai

openai.api_base = "http://localhost:8000/v1"
openai.api_key = "EMPTY"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}],
    stream=True
)

for chunk in response:
    print(chunk.choices[0].delta.get("content", ""), end="")
```

The OpenAI API server automatically routes requests to available vLLM workers through the controller, benefiting from vLLM's continuous batching and high throughput.

For detailed API documentation, see [OpenAI-Compatible API](#8.1).

**Sources:** [FastChat/README.md:225-229]()

---

# Page: Training & Fine-tuning

# Training & Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/data_cleaning.md](FastChat/docs/commands/data_cleaning.md)
- [FastChat/docs/training.md](FastChat/docs/training.md)

</details>



This document covers the complete training and fine-tuning pipeline for creating models like Vicuna and FastChat-T5 using FastChat's training infrastructure. It includes data preparation, training methods (FSDP, LoRA, QLoRA), and configuration details.

For information about data preparation details, see [Data Preparation](#5.1). For FSDP training specifics, see [FSDP Training](#5.2). For parameter-efficient methods, see [LoRA and QLoRA Training](#5.3).

**Sources:** [FastChat/README.md:244-305](), [FastChat/docs/training.md:1-92]()

## Overview

FastChat's training system supports multiple fine-tuning approaches for different model families and hardware configurations. The training pipeline consists of three main phases:

1. **Data Preparation**: Converting raw conversation data (ShareGPT format) into clean, model-ready training samples
2. **Model Training**: Fine-tuning base models using FSDP, LoRA, or QLoRA
3. **Model Deployment**: Exporting trained models for serving via FastChat workers

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        ShareGPT["ShareGPT Dataset<br/>~125K conversations<br/>HTML format"]
        CustomData["Custom Data<br/>data/dummy_conversation.json"]
    end
    
    subgraph "Data Preparation Pipeline"
        CleanScript["fastchat.data.clean_sharegpt<br/>HTML → Markdown"]
        OptionalClean["fastchat.data.optional_clean<br/>Language filtering"]
        SplitScript["fastchat.data.split_long_conversation<br/>Segment long dialogs"]
        ProcessedData["Processed JSON<br/>Clean conversation data"]
        
        ShareGPT --> CleanScript
        CustomData --> CleanScript
        CleanScript --> OptionalClean
        OptionalClean --> SplitScript
        SplitScript --> ProcessedData
    end
    
    subgraph "Training Scripts"
        TrainMem["fastchat/train/train_mem.py<br/>FSDP + FlashAttention"]
        TrainXformers["fastchat/train/train_xformers.py<br/>FSDP + xFormers"]
        TrainFlant5["fastchat/train/train_flant5.py<br/>FSDP for T5"]
        TrainLoRA["fastchat/train/train_lora.py<br/>LoRA/QLoRA for LLaMA"]
        TrainLoRAT5["fastchat/train/train_lora_t5.py<br/>LoRA/QLoRA for T5"]
    end
    
    subgraph "Base Models"
        LLaMA["LLaMA Weights<br/>7B/13B/33B"]
        FlanT5["FLAN-T5<br/>XL/XXL"]
        Llama2["Llama 2<br/>7B/13B/70B"]
    end
    
    subgraph "Training Outputs"
        FullWeights["Full Model Weights<br/>output_vicuna/"]
        PEFTAdapters["LoRA Adapters<br/>checkpoints/"]
    end
    
    ProcessedData --> TrainMem
    ProcessedData --> TrainXformers
    ProcessedData --> TrainFlant5
    ProcessedData --> TrainLoRA
    ProcessedData --> TrainLoRAT5
    
    LLaMA --> TrainMem
    LLaMA --> TrainXformers
    LLaMA --> TrainLoRA
    FlanT5 --> TrainFlant5
    FlanT5 --> TrainLoRAT5
    Llama2 --> TrainLoRA
    
    TrainMem --> FullWeights
    TrainXformers --> FullWeights
    TrainFlant5 --> FullWeights
    TrainLoRA --> PEFTAdapters
    TrainLoRAT5 --> PEFTAdapters
```

**Sources:** [FastChat/README.md:244-305](), [FastChat/docs/training.md:1-92](), [FastChat/docs/commands/data_cleaning.md:1-20]()

### Training Methods Comparison

| Method | Memory Usage | Training Speed | Hardware Requirement | Use Case |
|--------|-------------|----------------|---------------------|----------|
| **FSDP** | Full parameter | Slower | 4x A100 (40GB) | Full fine-tuning, best quality |
| **LoRA** | 4-8x lower | Faster | 1x A100 (40GB) | Parameter-efficient, good quality |
| **QLoRA** | 10-16x lower | Faster | 1x RTX 3090 (24GB) | Consumer hardware, acceptable quality |

**Sources:** [FastChat/README.md:252-258](), [FastChat/docs/training.md:32-60]()

## Installation

Before training, install the training dependencies:

```bash
pip3 install -e ".[train]"
```

For QLoRA support, ensure you have compatible versions:
- `bitsandbytes>=0.39.0`
- `transformers>=4.30.0`

**Sources:** [FastChat/README.md:261-263](), [FastChat/docs/training.md:33]()

## Data Format

Training data must follow the conversation format with proper structure for multi-turn dialogues:

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "human",
        "value": "User message here"
      },
      {
        "from": "gpt",
        "value": "Assistant response here"
      }
    ]
  }
]
```

Example data is provided in [data/dummy_conversation.json]() for testing training scripts.

**Sources:** [FastChat/README.md:249-250]()

## Core Training Scripts

### Training Script Architecture

```mermaid
graph LR
    subgraph "Full Fine-tuning Scripts"
        TrainMem["train_mem.py<br/>FlashAttention<br/>A100/H100"]
        TrainXform["train_xformers.py<br/>Memory-efficient<br/>V100"]
        TrainT5["train_flant5.py<br/>T5 models<br/>FSDP"]
    end
    
    subgraph "PEFT Scripts"
        TrainLora["train_lora.py<br/>LLaMA/Llama2<br/>LoRA/QLoRA"]
        TrainLoraT5["train_lora_t5.py<br/>T5 models<br/>LoRA/QLoRA"]
    end
    
    subgraph "Infrastructure"
        FSDP["PyTorch FSDP<br/>ZeRO-3 equivalent"]
        DeepSpeed["DeepSpeed<br/>ZeRO-2/ZeRO-3"]
        BitsBytes["bitsandbytes<br/>Quantization"]
    end
    
    TrainMem --> FSDP
    TrainXform --> FSDP
    TrainT5 --> FSDP
    TrainLora --> DeepSpeed
    TrainLora --> BitsBytes
    TrainLoraT5 --> DeepSpeed
    TrainLoraT5 --> BitsBytes
```

**Sources:** [FastChat/README.md:268-301](), [FastChat/docs/training.md:1-92]()

### Script Selection Guide

| GPU Type | Memory | Recommended Script | Notes |
|----------|--------|-------------------|-------|
| A100/H100 | 40GB+ | `train_mem.py` | Best performance with FlashAttention |
| V100 | 32GB | `train_xformers.py` | xFormers for memory efficiency |
| RTX 3090 | 24GB | `train_lora.py` with QLoRA | Requires quantization |
| RTX 4090 | 24GB | `train_lora.py` with QLoRA | Requires quantization |

**Sources:** [FastChat/README.md:295]()

## Vicuna Training Hyperparameters

The Vicuna models were trained with the following configuration:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| **Global Batch Size** | 128 | Total samples per update across all devices |
| **Learning Rate** | 2e-5 | Initial learning rate |
| **Epochs** | 3 | Number of training passes |
| **Max Length** | 2048 | Maximum sequence length in tokens |
| **Weight Decay** | 0 | L2 regularization coefficient |
| **LR Scheduler** | cosine | Learning rate decay schedule |
| **Warmup Ratio** | 0.03 | Percentage of steps for warmup |
| **Per-device Batch Size** | 2 | Batch size per GPU |
| **Gradient Accumulation** | 16 | Steps to accumulate gradients |

**Sources:** [FastChat/README.md:255-257](), [FastChat/README.md:268-291]()

### Effective Batch Size Calculation

```
Effective Batch Size = per_device_batch_size × num_gpus × gradient_accumulation_steps
                     = 2 × 4 × 16 = 128
```

This configuration was used for training Vicuna-13B on 4x A100 (40GB) GPUs.

**Sources:** [FastChat/README.md:268-291]()

## FSDP Training Commands

### Training Vicuna-7B (Full Parameter)

The primary training script using FlashAttention:

```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_mem.py \
    --model_name_or_path ~/model_weights/llama-7b  \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 16 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 10 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --model_max_length 2048 \
    --gradient_checkpointing True \
    --lazy_preprocess True
```

**Key Parameters:**
- `--fsdp "full_shard auto_wrap"`: Enables FSDP with full parameter sharding
- `--fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer'`: Specifies which layers to wrap
- `--gradient_checkpointing True`: Trades compute for memory
- `--lazy_preprocess True`: Defers data preprocessing to reduce memory overhead
- `--tf32 True`: Uses TensorFloat-32 for faster training on Ampere GPUs

**Sources:** [FastChat/README.md:268-291]()

### Training with xFormers (V100 GPUs)

For GPUs without FlashAttention support:

```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_xformers.py \
    --model_name_or_path ~/model_weights/llama-7b  \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 16 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 10 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --model_max_length 2048 \
    --gradient_checkpointing True \
    --lazy_preprocess True
```

The script uses memory-efficient attention from xFormers instead of FlashAttention.

**Sources:** [FastChat/README.md:295]()

### Training FastChat-T5

For T5-based models using FSDP:

```bash
torchrun --nproc_per_node=4 --master_port=9778 fastchat/train/train_flant5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap T5Block \
    --tf32 True \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True
```

**Key Differences for T5:**
- `--fsdp_transformer_layer_cls_to_wrap T5Block`: T5-specific layer wrapping
- `--preprocessed_path`: Optional path for preprocessed data cache

**Post-processing Required:** After training T5 models, apply the post-processing function at [fastchat/utils.py:166-185]() to update the saved weights.

**Sources:** [FastChat/docs/training.md:1-30]()

## LoRA and QLoRA Training

### LoRA/QLoRA Training Flow

```mermaid
graph TB
    subgraph "Quantization Options"
        FP16["Full Precision<br/>FP16/BF16<br/>LoRA only"]
        INT4["4-bit Quantization<br/>NF4/INT4<br/>QLoRA"]
        INT8["8-bit Quantization<br/>INT8<br/>QLoRA"]
    end
    
    subgraph "Training Configuration"
        LoRAParams["LoRA Parameters<br/>--lora_r 8<br/>--lora_alpha 16<br/>--lora_dropout 0.05"]
        QLoRAFlag["QLoRA Flag<br/>--q_lora True"]
        DSConfig["DeepSpeed Config<br/>playground/deepspeed_config_s2.json<br/>ZeRO-2"]
    end
    
    subgraph "Training Scripts"
        TrainLoRA["train_lora.py<br/>LLaMA models"]
        TrainLoRAT5["train_lora_t5.py<br/>T5 models"]
    end
    
    subgraph "Outputs"
        Adapters["LoRA Adapters<br/>adapter_config.json<br/>adapter_model.bin"]
        BaseModel["Base Model<br/>Unchanged<br/>Shared across adapters"]
    end
    
    FP16 --> LoRAParams
    INT4 --> LoRAParams
    INT4 --> QLoRAFlag
    INT8 --> QLoRAFlag
    
    LoRAParams --> TrainLoRA
    LoRAParams --> TrainLoRAT5
    QLoRAFlag --> TrainLoRA
    QLoRAFlag --> TrainLoRAT5
    DSConfig --> TrainLoRA
    DSConfig --> TrainLoRAT5
    
    TrainLoRA --> Adapters
    TrainLoRAT5 --> Adapters
    Adapters --> BaseModel
```

**Sources:** [FastChat/docs/training.md:32-92]()

### QLoRA Training for LLaMA Models

QLoRA enables training on consumer GPUs by quantizing the base model to 4-bit:

```bash
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 100 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --tf32 True \
    --model_max_length 2048 \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**LoRA Hyperparameters:**
- `--lora_r 8`: LoRA rank (dimensionality of low-rank matrices)
- `--lora_alpha 16`: LoRA scaling factor (typically 2x the rank)
- `--lora_dropout 0.05`: Dropout probability for LoRA layers
- `--q_lora True`: Enables 4-bit quantization with QLoRA

**DeepSpeed Integration:**
- Uses ZeRO-2 optimization ([playground/deepspeed_config_s2.json]())
- ZeRO-3 is not currently compatible with QLoRA
- ZeRO-3 does work with regular LoRA ([playground/deepspeed_config_s3.json]())

**Sources:** [FastChat/docs/training.md:32-60]()

### QLoRA Training for T5 Models

```bash
deepspeed fastchat/train/train_lora_t5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**Sources:** [FastChat/docs/training.md:62-89]()

## Memory Optimization Techniques

### Memory Usage Comparison

| Configuration | Vicuna-7B | Vicuna-13B | Notes |
|---------------|-----------|------------|-------|
| **Full FSDP** | ~14GB | ~28GB | 4x A100 recommended |
| **FSDP + Gradient Checkpointing** | ~10GB | ~20GB | Slower training |
| **LoRA (FP16)** | ~8GB | ~16GB | Adapter training only |
| **QLoRA (4-bit)** | ~4GB | ~8GB | Consumer GPU friendly |

**Sources:** [FastChat/README.md:107-108]()

### Optimization Strategy Decision Tree

```mermaid
graph TD
    Start["Training Requirements"] --> Memory{"Available<br/>GPU Memory?"}
    
    Memory -->|"40GB+"| FullFSDP["FSDP Full Fine-tuning<br/>train_mem.py<br/>Best Quality"]
    Memory -->|"24-40GB"| LoRA["LoRA Training<br/>train_lora.py<br/>Good Quality"]
    Memory -->|"<24GB"| QLoRA["QLoRA Training<br/>train_lora.py --q_lora<br/>Acceptable Quality"]
    
    FullFSDP --> FlashAttn{"FlashAttention<br/>Support?"}
    FlashAttn -->|Yes| UseMem["Use train_mem.py"]
    FlashAttn -->|No| UseXform["Use train_xformers.py"]
    
    LoRA --> MultiGPU{"Multiple<br/>GPUs?"}
    QLoRA --> MultiGPU
    
    MultiGPU -->|Yes| DeepSpeed["Use DeepSpeed<br/>ZeRO-2/ZeRO-3"]
    MultiGPU -->|No| SingleGPU["Single GPU Training"]
    
    UseMem --> GradCheck["--gradient_checkpointing<br/>if needed"]
    UseXform --> GradCheck
    DeepSpeed --> Output["Training Output"]
    SingleGPU --> Output
    GradCheck --> Output
```

**Sources:** [FastChat/README.md:295-297](), [FastChat/docs/training.md:33]()

### Gradient Checkpointing

Enabled via `--gradient_checkpointing True`, this technique:
- Reduces memory by ~30-40% for activations
- Increases training time by ~20-30%
- Allows larger batch sizes or longer sequences
- Recommended when facing OOM errors

**Sources:** [FastChat/README.md:290]()

### FSDP Configuration

FSDP (Fully Sharded Data Parallel) provides memory efficiency through parameter sharding:

```
--fsdp "full_shard auto_wrap"
--fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer'
```

**Sharding Strategy:**
- `full_shard`: Parameters, gradients, and optimizer states are sharded
- `auto_wrap`: Automatically wraps specified transformer layers
- Equivalent to DeepSpeed ZeRO-3

**Sources:** [FastChat/README.md:286-287]()

## Troubleshooting

### Common Out-of-Memory Issues

#### FSDP Warning During Saving

**Error:** "FSDP Warning: When using FSDP, it is efficient and recommended..."

**Solution:** See solutions at [transformers issue #24724](https://github.com/huggingface/transformers/issues/24724#issuecomment-1645189539)

**Sources:** [FastChat/README.md:296]()

#### OOM During Model Saving

**Error:** Out-of-memory when saving model checkpoints

**Solution:** See solutions at [PyTorch issue #98823](https://github.com/pytorch/pytorch/issues/98823)

**Sources:** [FastChat/README.md:297]()

### Hardware-Specific Issues

| Issue | Solution |
|-------|----------|
| V100 no FlashAttention | Use `train_xformers.py` with xFormers |
| Consumer GPU OOM | Use QLoRA with `--q_lora True` |
| Multi-GPU memory imbalance | Set `--max-gpu-memory` per GPU |
| CPU memory issues | Reduce `--per_device_train_batch_size` |

**Sources:** [FastChat/README.md:295]()

## Cloud Training with SkyPilot

FastChat supports training on any cloud provider using SkyPilot:

- **Supported Clouds:** AWS, GCP, Azure, Lambda Labs
- **Features:** Automatic spot instance management, cost optimization
- **Documentation:** See [SkyPilot Vicuna training guide](https://github.com/skypilot-org/skypilot/tree/master/llm/vicuna)

SkyPilot handles:
- Cluster provisioning
- Spot instance interruption recovery
- Multi-cloud cost comparison
- Automatic data transfer

**Sources:** [FastChat/README.md:302-304]()

## Training Output Structure

### FSDP Training Output

```
output_vicuna/
├── pytorch_model.bin           # Full model weights
├── config.json                 # Model configuration
├── tokenizer_config.json       # Tokenizer settings
├── special_tokens_map.json     # Special token mappings
├── tokenizer.model             # Tokenizer model file
└── training_args.bin           # Training hyperparameters
```

### LoRA Training Output

```
checkpoints/
├── adapter_config.json         # LoRA configuration
├── adapter_model.bin           # LoRA adapter weights
└── README.md                   # Model card
```

**Note:** LoRA adapters require the base model for inference. Use the multi-model worker for serving multiple adapters efficiently (see [Model Workers](#3.2)).

**Sources:** [FastChat/docs/training.md:32-60]()

## Integration with Serving

After training, models can be deployed using FastChat's serving infrastructure:

1. **Full FSDP Models:** Load directly with `--model-path output_vicuna`
2. **LoRA Adapters:** Use multi-model worker for efficient serving
3. **Quantized Models:** Apply GPTQ or AWQ quantization for deployment (see [Model Quantization](#4.4))

For deployment details, see [Deployment](#7).

**Sources:** [FastChat/README.md:1-319]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/data_cleaning.md](FastChat/docs/commands/data_cleaning.md)

</details>



## Purpose and Scope

This document describes FastChat's data preparation pipeline for cleaning and preprocessing conversation datasets used in model fine-tuning. The primary focus is on processing ShareGPT data—a collection of approximately 125K user-shared conversations—through a three-stage pipeline that converts HTML to markdown, filters by language, and splits long conversations to fit model context limits.

For information about the actual training process using prepared data, see [Training Configuration](#5.4). For data-specific fine-tuning methods, see [LoRA and QLoRA Training](#5.3).

**Sources:** [FastChat/README.md:244-248](), [FastChat/docs/commands/data_cleaning.md]()

---

## Overview

The data preparation pipeline transforms raw conversation data into training-ready format through quality control and formatting operations. The pipeline addresses three key challenges:

1. **Format Inconsistency**: ShareGPT data contains HTML formatting that must be converted to clean markdown
2. **Language Diversity**: Conversations in multiple languages require filtering based on training objectives
3. **Length Constraints**: Long conversations exceed model context limits (e.g., 2048 tokens) and must be segmented

The output is a JSON file containing cleaned, properly formatted conversations ready for fine-tuning.

**Sources:** [FastChat/README.md:244-248]()

---

## Data Cleaning Pipeline

### Pipeline Architecture

```mermaid
graph LR
    Raw["Raw ShareGPT Data<br/>sharegpt_html.json<br/>(HTML format)"]
    Stage1["Stage 1: HTML Conversion<br/>fastchat.data.clean_sharegpt"]
    Clean1["sharegpt_clean.json<br/>(Markdown format)"]
    Stage2["Stage 2: Language Filter<br/>fastchat.data.optional_clean"]
    Clean2["sharegpt_clean_lang.json<br/>(Filtered conversations)"]
    Stage3["Stage 3: Conversation Split<br/>fastchat.data.split_long_conversation"]
    Final["sharegpt_clean_lang_split.json<br/>(Training-ready)"]
    
    Raw --> Stage1
    Stage1 --> Clean1
    Clean1 --> Stage2
    Stage2 --> Clean2
    Clean2 --> Stage3
    Stage3 --> Final
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:10-19]()

---

### Stage 1: HTML to Markdown Conversion

The `clean_sharegpt` module converts HTML content in conversations to clean markdown format and removes inappropriate or low-quality samples.

**Script Module**: `fastchat.data.clean_sharegpt`

**Key Operations**:
- Parse HTML content using BeautifulSoup (`bs4`)
- Convert to markdown using `markdownify` library
- Filter out low-quality or inappropriate conversations
- Preserve conversation structure (user/assistant turns)

**Command**:
```bash
python3 -m fastchat.data.clean_sharegpt \
    --in sharegpt_html.json \
    --out sharegpt_clean.json
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:11-12]()

---

### Stage 2: Language Filtering

The `optional_clean` module filters conversations by language, allowing retention or removal of specific language codes.

**Script Module**: `fastchat.data.optional_clean`

**Key Operations**:
- Language detection using `polyglot` with `pycld2` backend
- Filter conversations by ISO language codes
- Support for both inclusion and exclusion patterns
- Preserve multi-turn conversation integrity

**Command**:
```bash
python3 -m fastchat.data.optional_clean \
    --in sharegpt_clean.json \
    --out sharegpt_clean_lang.json \
    --skip-lang SOME_LANGUAGE_CODE
```

**Example Use Cases**:
- Training English-only models: `--skip-lang` all non-English codes
- Training multilingual models: Keep multiple language codes
- Removing specific problematic languages from dataset

**Sources:** [FastChat/docs/commands/data_cleaning.md:14-15]()

---

### Stage 3: Long Conversation Splitting

The `split_long_conversation` module segments conversations that exceed the model's maximum context length into multiple training examples.

**Script Module**: `fastchat.data.split_long_conversation`

**Key Operations**:
- Tokenize conversations using the target model's tokenizer
- Split conversations at turn boundaries when exceeding `model_max_length`
- Maintain conversation coherence within segments
- Preserve metadata for each split segment

**Command**:
```bash
python3 -m fastchat.data.split_long_conversation \
    --in sharegpt_clean_lang.json \
    --out sharegpt_clean_lang_split.json \
    --model-name /path/to/llama-7b/
```

**Important Notes**:
- Requires access to the target model's tokenizer (e.g., LLaMA-7B)
- Default context length for Vicuna training: 2048 tokens
- Splitting preserves conversation prefix for context continuity

**Sources:** [FastChat/docs/commands/data_cleaning.md:17-18](), [FastChat/README.md:289]()

---

## Data Format Specifications

### Input Format: Raw ShareGPT Data

Raw ShareGPT data is a JSON file containing conversation objects with HTML-formatted content:

```json
[
  {
    "id": "conversation_id",
    "conversations": [
      {
        "from": "human",
        "value": "<p>User question with <b>HTML</b> tags</p>"
      },
      {
        "from": "gpt",
        "value": "<p>Assistant response with <i>HTML</i> formatting</p>"
      }
    ]
  }
]
```

### Output Format: Cleaned Training Data

The final output format after all three stages:

```json
[
  {
    "id": "conversation_id_split_0",
    "conversations": [
      {
        "from": "human",
        "value": "User question in clean markdown"
      },
      {
        "from": "gpt",
        "value": "Assistant response in clean markdown"
      }
    ]
  }
]
```

**Key Characteristics**:
- Clean markdown formatting (no HTML)
- Language-filtered content
- Conversations segmented to fit context limits
- Each segment maintains multi-turn structure

**Sources:** [FastChat/README.md:244-248]()

---

## Script Dependencies and Installation

### Required Python Packages

The data cleaning pipeline requires the following dependencies:

| Package | Purpose | Stage |
|---------|---------|-------|
| `bs4` (BeautifulSoup) | HTML parsing | Stage 1 |
| `markdownify` | HTML to markdown conversion | Stage 1 |
| `polyglot` | Language detection | Stage 2 |
| `pyicu` | Unicode text processing (polyglot dependency) | Stage 2 |
| `pycld2` | Compact language detection (polyglot backend) | Stage 2 |

### Installation Commands

```bash
# Stage 1 dependencies
pip3 install bs4 markdownify

# Stage 2 dependencies
pip3 install polyglot pyicu pycld2
```

**Note**: `pyicu` and `pycld2` may require system-level ICU libraries on some platforms.

**Sources:** [FastChat/docs/commands/data_cleaning.md:3-7]()

---

## Complete Pipeline Execution

### Full Pipeline Example

```mermaid
graph TB
    subgraph "Setup"
        Install["pip3 install bs4 markdownify<br/>pip3 install polyglot pyicu pycld2"]
        Model["Download target model tokenizer<br/>(e.g., llama-7b)"]
    end
    
    subgraph "Execution Sequence"
        Step1["python3 -m fastchat.data.clean_sharegpt<br/>--in sharegpt_html.json<br/>--out sharegpt_clean.json"]
        Step2["python3 -m fastchat.data.optional_clean<br/>--in sharegpt_clean.json<br/>--out sharegpt_clean_lang.json<br/>--skip-lang CODE"]
        Step3["python3 -m fastchat.data.split_long_conversation<br/>--in sharegpt_clean_lang.json<br/>--out sharegpt_clean_lang_split.json<br/>--model-name /path/to/llama-7b/"]
    end
    
    subgraph "Output"
        Final["sharegpt_clean_lang_split.json<br/>Ready for training"]
        Verify["Verify with dummy_conversation.json format"]
    end
    
    Install --> Step1
    Model --> Step3
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Final
    Final --> Verify
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:10-19]()

---

## Dataset Statistics

### Vicuna Training Dataset

The cleaned dataset used for training Vicuna models:

| Metric | Value |
|--------|-------|
| **Source** | ShareGPT.com (public API) |
| **Raw conversations** | ~125,000 |
| **Data collection period** | Prior to March 2023 |
| **Languages** | Primarily English (after filtering) |
| **Format** | Multi-turn conversations |
| **Average turns per conversation** | Varies (split to fit context) |
| **Maximum context length** | 2048 tokens (training default) |

**Data Access**: The cleaned ShareGPT dataset is not publicly released. Users must prepare their own data following the same format or use the provided [data/dummy_conversation.json]() as a template.

**Sources:** [FastChat/README.md:244-249]()

---

## Alternative Data Sources

While the pipeline is designed for ShareGPT data, it can process any conversation dataset that follows the input format:

### Using Dummy Conversations

For testing the training pipeline without ShareGPT data:

```bash
# Located in the repository
data/dummy_conversation.json
```

This file demonstrates the expected JSON structure and can be used to:
- Test the training pipeline end-to-end
- Validate custom dataset formatting
- Debug training configurations

### Custom Dataset Integration

To use your own conversation data:

1. Format data as JSON array of conversation objects
2. Use `"from": "human"` and `"from": "gpt"` for speaker roles
3. Optionally include HTML content if using Stage 1 cleaning
4. Run through appropriate pipeline stages based on data quality

**Sources:** [FastChat/README.md:249]()

---

## Integration with Training

### Pipeline to Training Flow

```mermaid
graph LR
    subgraph "Data Preparation (This Document)"
        Raw["ShareGPT<br/>Raw Data"]
        Pipeline["3-Stage<br/>Cleaning Pipeline"]
        Clean["Cleaned<br/>Training Data"]
        Raw --> Pipeline --> Clean
    end
    
    subgraph "Training Process"
        Config["Training Script<br/>train_mem.py"]
        Train["FSDP/LoRA<br/>Fine-tuning"]
        Model["Vicuna Model<br/>Weights"]
        Config --> Train --> Model
    end
    
    Clean -->|"--data_path"| Config
```

### Training Command Reference

After preparing data, use it in training:

```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_mem.py \
    --model_name_or_path ~/model_weights/llama-7b  \
    --data_path sharegpt_clean_lang_split.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --model_max_length 2048 \
    --lazy_preprocess True
```

**Key Parameter**: `--data_path` points to the output of the data preparation pipeline.

**Sources:** [FastChat/README.md:268-291]()

---

## Summary

The data preparation pipeline is a critical preprocessing step that:

1. **Converts** HTML conversations to clean markdown (`clean_sharegpt`)
2. **Filters** conversations by language requirements (`optional_clean`)
3. **Splits** long conversations to fit model context (`split_long_conversation`)

The resulting cleaned dataset enables high-quality fine-tuning of models like Vicuna-7B/13B/33B. While the original ShareGPT dataset is not publicly available, the pipeline scripts can process any conversation data following the standard JSON format.

**Next Steps**:
- For FSDP full-parameter training: see [FSDP Training (FastChat-T5)](#5.2)
- For parameter-efficient training: see [LoRA and QLoRA Training](#5.3)
- For training hyperparameters: see [Training Configuration](#5.4)

**Sources:** [FastChat/README.md:244-301](), [FastChat/docs/commands/data_cleaning.md]()

---

# Page: FSDP Training (FastChat-T5)

# FSDP Training (FastChat-T5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/training.md](FastChat/docs/training.md)

</details>



This document describes the Fully Sharded Data Parallel (FSDP) training process for FastChat-T5 models, which are based on Google's FLAN-T5 architecture. FSDP training enables efficient multi-GPU training by sharding model parameters, gradients, and optimizer states across GPUs to reduce memory footprint while maintaining training throughput.

For LoRA-based parameter-efficient training of T5 models, see [5.3](#5.3). For general data preparation, see [5.1](#5.1). For training Vicuna models using FSDP, refer to the main README training instructions.

## Overview

FastChat-T5 is a family of encoder-decoder models fine-tuned from Google's FLAN-T5 base models for conversational tasks. The FSDP training approach implemented in FastChat allows training these models on multi-GPU setups with significantly reduced per-GPU memory requirements compared to standard distributed data parallel (DDP) training.

**Key Characteristics:**
- **Base Model**: `google/flan-t5-xl` (3B parameters)
- **Training Script**: [fastchat/train/train_flant5.py]()
- **Parallelism Strategy**: FSDP with full parameter sharding
- **Transformer Layer**: `T5Block` as the wrapping unit
- **Typical Setup**: 4 x A100 (40GB) GPUs

Sources: [FastChat/README.md:87-93](), [FastChat/docs/training.md:1-28]()

## FSDP Training Architecture

```mermaid
graph TB
    subgraph "Training Infrastructure"
        torchrun["torchrun launcher<br/>--nproc_per_node=4"]
        script["fastchat/train/train_flant5.py<br/>Main training script"]
    end
    
    subgraph "Data Pipeline"
        raw_data["data/dummy_conversation.json<br/>Raw conversations"]
        preprocessor["Preprocessing<br/>--preprocessed_path"]
        processed["processed.json<br/>Tokenized data"]
    end
    
    subgraph "Model Loading"
        base_model["google/flan-t5-xl<br/>Base FLAN-T5 model"]
        model_loader["Model initialization<br/>--model_name_or_path"]
        t5_model["T5ForConditionalGeneration<br/>Encoder-Decoder"]
    end
    
    subgraph "FSDP Configuration"
        fsdp_mode["--fsdp full_shard auto_wrap<br/>Sharding strategy"]
        wrap_class["--fsdp_transformer_layer_cls_to_wrap T5Block<br/>Granularity control"]
        fsdp_engine["FSDP Engine<br/>PyTorch native"]
    end
    
    subgraph "Multi-GPU Training - 4 GPUs"
        direction LR
        gpu0["GPU 0<br/>Rank 0<br/>Shard 1/4"]
        gpu1["GPU 1<br/>Rank 1<br/>Shard 2/4"]
        gpu2["GPU 2<br/>Rank 2<br/>Shard 3/4"]
        gpu3["GPU 3<br/>Rank 3<br/>Shard 4/4"]
    end
    
    subgraph "Training Loop"
        forward["Forward pass<br/>All-gather weights"]
        backward["Backward pass<br/>Reduce-scatter gradients"]
        optimizer["Optimizer step<br/>Sharded states"]
    end
    
    subgraph "Output"
        checkpoints["./checkpoints_flant5_3b<br/>Model weights"]
        postprocess["Post-processing<br/>fastchat.utils function"]
        final_model["Final FastChat-T5 model"]
    end
    
    torchrun --> script
    
    raw_data --> preprocessor
    preprocessor --> processed
    processed --> script
    
    base_model --> model_loader
    model_loader --> t5_model
    t5_model --> script
    
    script --> fsdp_mode
    script --> wrap_class
    fsdp_mode --> fsdp_engine
    wrap_class --> fsdp_engine
    
    fsdp_engine --> gpu0
    fsdp_engine --> gpu1
    fsdp_engine --> gpu2
    fsdp_engine --> gpu3
    
    gpu0 --> forward
    gpu1 --> forward
    gpu2 --> forward
    gpu3 --> forward
    
    forward --> backward
    backward --> optimizer
    optimizer -.->|checkpoint| checkpoints
    
    checkpoints --> postprocess
    postprocess --> final_model
```

**Architecture Description:**

The FSDP training pipeline consists of several key stages:

1. **Initialization**: `torchrun` launches multiple processes (one per GPU) that each execute the training script
2. **Data Loading**: Conversation data is preprocessed and tokenized
3. **Model Sharding**: The T5 model is automatically sharded at `T5Block` boundaries, with each GPU holding 1/4 of parameters
4. **Training Loop**: During forward pass, FSDP all-gathers required shards; during backward pass, it reduce-scatters gradients
5. **Checkpointing**: Model weights are saved periodically and require post-processing

Sources: [FastChat/docs/training.md:1-30]()

## Training Command Structure

```mermaid
graph LR
    subgraph "Launch Command"
        cmd["torchrun --nproc_per_node=4 --master_port=9778<br/>fastchat/train/train_flant5.py"]
    end
    
    subgraph "Model Arguments"
        model_path["--model_name_or_path<br/>google/flan-t5-xl"]
        max_length["--model_max_length<br/>2048 tokens"]
    end
    
    subgraph "Data Arguments"
        data_path["--data_path<br/>./data/dummy_conversation.json"]
        preprocessed["--preprocessed_path<br/>./preprocessed_data/processed.json"]
    end
    
    subgraph "Training Arguments"
        batch_size["--per_device_train_batch_size 1<br/>--gradient_accumulation_steps 4<br/>Effective batch = 4 GPUs × 1 × 4 = 16"]
        learning["--learning_rate 2e-5<br/>--warmup_ratio 0.03<br/>--lr_scheduler_type cosine"]
        epochs["--num_train_epochs 3"]
    end
    
    subgraph "FSDP Arguments"
        fsdp_strategy["--fsdp full_shard auto_wrap"]
        fsdp_wrap["--fsdp_transformer_layer_cls_to_wrap T5Block"]
    end
    
    subgraph "Optimization Arguments"
        precision["--bf16 True<br/>--tf32 True"]
        grad_ckpt["--gradient_checkpointing True"]
        weight_decay["--weight_decay 0."]
    end
    
    subgraph "Checkpoint Arguments"
        output["--output_dir ./checkpoints_flant5_3b"]
        save_strategy["--save_strategy steps<br/>--save_steps 300<br/>--save_total_limit 1"]
    end
    
    cmd --> model_path
    cmd --> data_path
    cmd --> batch_size
    cmd --> fsdp_strategy
    cmd --> precision
    cmd --> output
    
    model_path --> max_length
    data_path --> preprocessed
    batch_size --> learning
    learning --> epochs
    fsdp_strategy --> fsdp_wrap
    precision --> grad_ckpt
    grad_ckpt --> weight_decay
    output --> save_strategy
```

Sources: [FastChat/docs/training.md:3-28]()

## Complete Training Command

The following command trains FastChat-T5 using 4 A100 GPUs:

```bash
torchrun --nproc_per_node=4 --master_port=9778 fastchat/train/train_flant5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap T5Block \
    --tf32 True \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True
```

Sources: [FastChat/docs/training.md:3-28]()

## Key Configuration Parameters

### Core Training Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model_name_or_path` | `google/flan-t5-xl` | Base model to fine-tune (3B parameters) |
| `--data_path` | `./data/dummy_conversation.json` | Input conversation data in ShareGPT format |
| `--preprocessed_path` | `./preprocessed_data/processed.json` | Cached tokenized data for faster loading |
| `--output_dir` | `./checkpoints_flant5_3b` | Directory for saving model checkpoints |
| `--num_train_epochs` | `3` | Number of complete passes through dataset |
| `--model_max_length` | `2048` | Maximum sequence length for encoder + decoder |

Sources: [FastChat/docs/training.md:3-28]()

### Batch Size and Gradient Accumulation

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| `--per_device_train_batch_size` | `1` | Samples per GPU per step |
| `--gradient_accumulation_steps` | `4` | Steps before optimizer update |
| `--nproc_per_node` | `4` | Number of GPUs |
| **Effective Global Batch Size** | **16** | `1 × 4 × 4 = 16` |

The low per-device batch size (1) combined with gradient accumulation (4) allows training large T5 models within GPU memory constraints while maintaining a reasonable effective batch size.

Sources: [FastChat/docs/training.md:10-13]()

### Learning Rate and Optimization

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--learning_rate` | `2e-5` | Peak learning rate |
| `--weight_decay` | `0.` | No weight decay (following FLAN-T5 conventions) |
| `--warmup_ratio` | `0.03` | Linear warmup for 3% of total steps |
| `--lr_scheduler_type` | `"cosine"` | Cosine annealing after warmup |

Sources: [FastChat/docs/training.md:17-21]()

## FSDP-Specific Configuration

### Sharding Strategy

```mermaid
graph TB
    subgraph "FSDP Configuration"
        fsdp_arg["--fsdp 'full_shard auto_wrap'"]
        
        subgraph "Sharding Modes"
            full_shard["full_shard<br/>Shard parameters, gradients, optimizer states"]
            auto_wrap["auto_wrap<br/>Automatically wrap submodules"]
        end
        
        wrap_arg["--fsdp_transformer_layer_cls_to_wrap T5Block"]
    end
    
    subgraph "T5 Model Architecture"
        t5model["T5ForConditionalGeneration"]
        
        subgraph "Encoder"
            enc_block1["T5Block (layer 0)<br/>Wrapped as FSDP unit"]
            enc_block2["T5Block (layer 1)<br/>Wrapped as FSDP unit"]
            enc_blockn["T5Block (layer N)<br/>Wrapped as FSDP unit"]
        end
        
        subgraph "Decoder"
            dec_block1["T5Block (layer 0)<br/>Wrapped as FSDP unit"]
            dec_block2["T5Block (layer 1)<br/>Wrapped as FSDP unit"]
            dec_blockn["T5Block (layer N)<br/>Wrapped as FSDP unit"]
        end
    end
    
    subgraph "GPU Memory Distribution - 4 GPUs"
        gpu0_mem["GPU 0<br/>T5Blocks: [0, 4, 8, ...]<br/>~1/4 of total params"]
        gpu1_mem["GPU 1<br/>T5Blocks: [1, 5, 9, ...]<br/>~1/4 of total params"]
        gpu2_mem["GPU 2<br/>T5Blocks: [2, 6, 10, ...]<br/>~1/4 of total params"]
        gpu3_mem["GPU 3<br/>T5Blocks: [3, 7, 11, ...]<br/>~1/4 of total params"]
    end
    
    fsdp_arg --> full_shard
    fsdp_arg --> auto_wrap
    wrap_arg --> t5model
    
    t5model --> enc_block1
    t5model --> enc_block2
    t5model --> enc_blockn
    t5model --> dec_block1
    t5model --> dec_block2
    t5model --> dec_blockn
    
    enc_block1 -.-> gpu0_mem
    enc_block2 -.-> gpu1_mem
    enc_blockn -.-> gpu2_mem
    dec_block1 -.-> gpu3_mem
```

**FSDP Parameter Explanation:**

- `--fsdp "full_shard auto_wrap"`: Enables full parameter sharding with automatic module wrapping
  - **full_shard**: Each GPU stores only 1/N of model parameters, gradients, and optimizer states (where N = number of GPUs)
  - **auto_wrap**: Automatically wraps transformer layers into FSDP units based on `--fsdp_transformer_layer_cls_to_wrap`

- `--fsdp_transformer_layer_cls_to_wrap T5Block`: Specifies `T5Block` as the granularity for sharding
  - Each `T5Block` (self-attention + FFN + layer norms) becomes an independent FSDP unit
  - Provides good balance between communication overhead and memory savings

Sources: [FastChat/docs/training.md:22-23]()

### Memory Optimization Features

| Parameter | Value | Memory Impact |
|-----------|-------|---------------|
| `--bf16` | `True` | Reduces memory by 2× compared to FP32 |
| `--tf32` | `True` | Accelerates matrix multiplications on Ampere GPUs |
| `--gradient_checkpointing` | `True` | Trades compute for memory by recomputing activations during backward pass |

**Combined Effect**: These optimizations enable training 3B parameter T5 models on 4×40GB GPUs with batch size 1 per GPU.

Sources: [FastChat/docs/training.md:7-27]()

## Training Data Format

FastChat-T5 expects conversation data in the same format as Vicuna training. Each conversation should be structured as:

```json
{
  "id": "conversation_id",
  "conversations": [
    {
      "from": "human",
      "value": "User message"
    },
    {
      "from": "gpt",
      "value": "Assistant response"
    }
  ]
}
```

The training script processes multi-turn conversations by concatenating them with appropriate special tokens for T5's encoder-decoder architecture.

**Data Path Arguments:**
- `--data_path`: Path to raw conversation JSON file
- `--preprocessed_path`: Path to save/load preprocessed tokenized data (speeds up subsequent training runs)

For data preparation and cleaning, see [5.1](#5.1).

Sources: [FastChat/README.md:246-249](), [FastChat/docs/training.md:6-26]()

## Checkpoint Management

```mermaid
graph LR
    subgraph "Checkpointing Configuration"
        save_strategy["--save_strategy steps"]
        save_steps["--save_steps 300"]
        save_limit["--save_total_limit 1"]
    end
    
    subgraph "Training Progress"
        step1["Step 0-299"]
        step2["Step 300<br/>Checkpoint saved"]
        step3["Step 301-599"]
        step4["Step 600<br/>Checkpoint saved<br/>Previous deleted"]
    end
    
    subgraph "Output Directory"
        output_dir["./checkpoints_flant5_3b/"]
        checkpoint["checkpoint-600/<br/>pytorch_model.bin<br/>config.json<br/>trainer_state.json"]
    end
    
    subgraph "Post-Processing"
        raw_checkpoint["Raw checkpoint<br/>Needs processing"]
        postprocess_func["fastchat.utils<br/>Post-processing function"]
        final_weights["Final model weights<br/>Ready for inference"]
    end
    
    save_strategy --> step1
    step1 --> step2
    save_steps --> step2
    step2 --> step3
    step3 --> step4
    save_limit -.->|"keeps only latest"| step4
    
    step2 --> output_dir
    step4 --> output_dir
    output_dir --> checkpoint
    
    checkpoint --> raw_checkpoint
    raw_checkpoint --> postprocess_func
    postprocess_func --> final_weights
```

**Checkpoint Strategy:**

- `--save_strategy "steps"`: Save checkpoints at regular step intervals
- `--save_steps 300`: Create checkpoint every 300 optimizer steps
- `--save_total_limit 1`: Keep only the most recent checkpoint to save disk space

**Storage Estimate**: Each checkpoint for FLAN-T5-XL requires approximately 6-8 GB disk space (FP16 weights).

Sources: [FastChat/docs/training.md:14-16]()

## Post-Training Processing

**Critical Step**: After FSDP training completes, the saved model weights require post-processing before they can be used for inference.

```python
# Post-processing is required using fastchat.utils function
# Reference: fastchat/utils.py lines 166-185
```

The post-processing function handles:
1. Consolidating FSDP-sharded checkpoints into a single model file
2. Converting internal checkpoint format to standard Hugging Face format
3. Ensuring compatibility with FastChat serving infrastructure

**Implementation Details**: The post-processing function is located at [fastchat/utils.py:166-185](). Additional discussion and usage examples can be found in GitHub issue #643.

Sources: [FastChat/docs/training.md:30]()

## Hardware Requirements

### Recommended Configuration

| Component | Specification | Notes |
|-----------|--------------|-------|
| **GPUs** | 4 × NVIDIA A100 (40GB) | Tested configuration |
| **GPU Memory** | 40GB per GPU | 80GB variant allows larger batch sizes |
| **CPU Memory** | 128GB+ recommended | For data loading and preprocessing |
| **Storage** | 100GB+ free space | Model checkpoints + preprocessed data |
| **Interconnect** | NVLink preferred | Reduces FSDP communication overhead |

### Memory Breakdown (per GPU)

```mermaid
graph TB
    subgraph "GPU Memory Allocation - Single A100 40GB"
        total["Total: 40GB"]
        
        model_params["Model Parameters<br/>~2GB<br/>(1/4 of 3B params in bf16)"]
        
        gradients["Gradients<br/>~2GB<br/>(1/4 sharded)"]
        
        optimizer_states["Optimizer States<br/>~4GB<br/>(Adam: 2× gradients)"]
        
        activations["Activations<br/>~25GB<br/>(Batch=1, seq_len=2048)"]
        
        workspace["Workspace + CUDA Context<br/>~7GB<br/>(FSDP buffers, kernels)"]
        
        total --> model_params
        total --> gradients
        total --> optimizer_states
        total --> activations
        total --> workspace
    end
    
    subgraph "Memory Reduction Techniques"
        grad_ckpt["Gradient Checkpointing<br/>Reduces activations by ~50%"]
        bf16_training["BF16 Training<br/>Halves param memory"]
        fsdp_shard["FSDP Sharding<br/>Divides params/grads by N_GPUs"]
    end
    
    activations -.-> grad_ckpt
    model_params -.-> bf16_training
    model_params -.-> fsdp_shard
    gradients -.-> fsdp_shard
```

Sources: [FastChat/docs/training.md:1-28]()

## Training Script Reference

The FSDP training implementation is located at:

**Primary Script**: [fastchat/train/train_flant5.py]()

**Key Components**:
- Data loading and preprocessing for T5 encoder-decoder format
- FSDP configuration and initialization
- Custom training loop with gradient checkpointing
- Multi-turn conversation handling for T5 architecture
- Checkpoint saving with FSDP state management

**Related Scripts**:
- [fastchat/train/train_mem.py]() - FSDP training for decoder-only models (Vicuna/LLaMA)
- [fastchat/train/train_lora_t5.py]() - LoRA training for T5 models (see [5.3](#5.3))

Sources: [FastChat/docs/training.md:4]()

## Comparison: FSDP vs LoRA Training

| Aspect | FSDP Training (This Page) | LoRA Training ([5.3](#5.3)) |
|--------|---------------------------|------------------------------|
| **Script** | `train_flant5.py` | `train_lora_t5.py` |
| **Parameters Updated** | All 3B parameters | ~0.5% of parameters (adapters only) |
| **GPU Memory** | 4 × 40GB A100 | 4 × 24GB or fewer GPUs |
| **Training Time** | Longer (full backprop) | Faster (fewer parameters) |
| **Final Model Size** | ~6GB (full weights) | ~50MB (adapter weights) + base model |
| **Inference Speed** | Faster (no adapter merge) | Slightly slower (adapter merge) |
| **Use Case** | Maximum quality, production models | Experimentation, resource-constrained |

For LoRA training details, see [5.3](#5.3).

Sources: [FastChat/docs/training.md:1-90]()

## Common Issues and Solutions

### Out of Memory Errors

**Symptom**: CUDA OOM during training, especially during forward pass

**Solutions**:
1. Reduce `--per_device_train_batch_size` from 1 to dynamic batching
2. Reduce `--model_max_length` from 2048 to 1024 or 512
3. Ensure `--gradient_checkpointing True` is enabled
4. Verify FSDP wrapping is configured correctly with `T5Block`

### FSDP Wrapping Warnings

**Symptom**: Warning messages about FSDP efficiency during initialization

**Reference**: See solutions in [transformers issue #24724](https://github.com/huggingface/transformers/issues/24724#issuecomment-1645189539)

**Solution**: Ensure `--fsdp_transformer_layer_cls_to_wrap` exactly matches the transformer block class name in your model architecture.

### Checkpoint Saving Failures

**Symptom**: OOM errors during checkpoint saving

**Reference**: PyTorch issue #98823

**Solutions**:
1. Use `--save_total_limit 1` to keep only latest checkpoint
2. Ensure sufficient disk space in output directory
3. Consider saving to faster storage (NVMe SSD vs HDD)

Sources: [FastChat/README.md:296-297]()

## Performance Expectations

### Training Duration

For FLAN-T5-XL (3B parameters) on 4 × A100 (40GB):

| Dataset Size | Steps per Epoch | Time per Epoch | Total Training Time (3 epochs) |
|--------------|-----------------|----------------|--------------------------------|
| 125K conversations | ~7,800 steps | ~8-10 hours | ~24-30 hours |
| 50K conversations | ~3,100 steps | ~3-4 hours | ~9-12 hours |

**Note**: Times assume gradient accumulation = 4, per-device batch size = 1, and sequence length = 2048.

### Throughput Metrics

- **Samples per second**: ~1.5-2.0 (global batch of 16 processed every 10-15 seconds)
- **Tokens per second per GPU**: ~300-400 tokens/sec/GPU
- **GPU utilization**: 85-95% during training steps (with gradient checkpointing)

Sources: [FastChat/docs/training.md:1-28]()

## Example: Complete Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant torchrun
    participant train_flant5.py
    participant FSDP
    participant GPU0
    participant GPU1
    participant GPU2
    participant GPU3
    participant Checkpoint
    participant postprocess

    User->>Shell: Execute training command
    Shell->>torchrun: Launch with --nproc_per_node=4
    
    torchrun->>train_flant5.py: Spawn process on GPU 0
    torchrun->>train_flant5.py: Spawn process on GPU 1
    torchrun->>train_flant5.py: Spawn process on GPU 2
    torchrun->>train_flant5.py: Spawn process on GPU 3
    
    train_flant5.py->>FSDP: Initialize with full_shard, T5Block wrapping
    FSDP->>GPU0: Allocate shard 1/4
    FSDP->>GPU1: Allocate shard 2/4
    FSDP->>GPU2: Allocate shard 3/4
    FSDP->>GPU3: Allocate shard 4/4
    
    loop Training Loop (3 epochs)
        train_flant5.py->>GPU0: Forward pass (all-gather weights)
        train_flant5.py->>GPU1: Forward pass (all-gather weights)
        train_flant5.py->>GPU2: Forward pass (all-gather weights)
        train_flant5.py->>GPU3: Forward pass (all-gather weights)
        
        GPU0->>GPU0: Backward pass
        GPU1->>GPU1: Backward pass
        GPU2->>GPU2: Backward pass
        GPU3->>GPU3: Backward pass
        
        GPU0->>FSDP: Reduce-scatter gradients
        GPU1->>FSDP: Reduce-scatter gradients
        GPU2->>FSDP: Reduce-scatter gradients
        GPU3->>FSDP: Reduce-scatter gradients
        
        FSDP->>GPU0: Update shard 1/4
        FSDP->>GPU1: Update shard 2/4
        FSDP->>GPU2: Update shard 3/4
        FSDP->>GPU3: Update shard 4/4
        
        alt Every 300 steps
            train_flant5.py->>Checkpoint: Save model state
        end
    end
    
    train_flant5.py->>Checkpoint: Final checkpoint
    User->>postprocess: Run post-processing function
    postprocess->>Checkpoint: Convert to standard format
    Checkpoint->>User: Final FastChat-T5 model ready
```

Sources: [FastChat/docs/training.md:1-28]()

---

# Page: LoRA and QLoRA Training

# LoRA and QLoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/training.md](FastChat/docs/training.md)

</details>



## Purpose and Scope

This document covers parameter-efficient fine-tuning of language models using LoRA (Low-Rank Adaptation) and QLoRA (Quantized LoRA) within FastChat. These techniques enable training large language models on consumer hardware by updating only a small fraction of model parameters while maintaining the base model weights frozen and optionally quantized.

For full-parameter fine-tuning approaches, see [FSDP Training (FastChat-T5)](#5.2). For data preparation before training, see [Data Preparation](#5.1). For general training configuration options, see [Training Configuration](#5.4).

---

## Overview

**LoRA** reduces the number of trainable parameters by decomposing weight updates into low-rank matrices. Instead of updating the full weight matrix `W`, LoRA adds a trainable low-rank decomposition `ΔW = BA`, where `B ∈ R^(d×r)` and `A ∈ R^(r×k)` with rank `r << min(d,k)`. This dramatically reduces memory requirements and training time while achieving comparable performance to full fine-tuning.

**QLoRA** extends LoRA by quantizing the base model weights to 4-bit precision using techniques like NF4 (Normal Float 4), further reducing memory consumption. The quantized base weights remain frozen during training, while LoRA adapters are trained in full precision (16-bit or 32-bit), enabling fine-tuning of models like LLaMA-65B on a single consumer GPU.

### Key Benefits

| Feature | LoRA | QLoRA |
|---------|------|-------|
| **Trainable Parameters** | ~0.1-1% of base model | ~0.1-1% of base model |
| **Base Model Precision** | FP16/BF16 | 4-bit (NF4/INT4) |
| **Memory Reduction vs Full Fine-tuning** | ~2-3x | ~4-8x |
| **Training Speed** | Similar to full fine-tuning | Slightly slower due to quantization overhead |
| **Inference** | Requires merging adapters or separate loading | Requires merging adapters or separate loading |
| **Hardware Requirements** | Single GPU (7B models: 16GB VRAM) | Single GPU (7B models: 8GB VRAM) |

Sources: [FastChat/docs/training.md:32-60]()

---

## Training Scripts Architecture

FastChat provides specialized training scripts for LoRA/QLoRA fine-tuning, integrated with DeepSpeed for distributed training and memory optimization.

```mermaid
graph TB
    subgraph "Training Entry Points"
        TrainLora["train_lora.py<br/>LLaMA/Vicuna Models"]
        TrainLoraT5["train_lora_t5.py<br/>T5-based Models"]
    end
    
    subgraph "Configuration"
        CLIArgs["Command-Line Arguments<br/>--lora_r, --lora_alpha<br/>--q_lora, --model_max_length"]
        DeepSpeedS2["deepspeed_config_s2.json<br/>ZeRO Stage 2<br/>Compatible with QLoRA"]
        DeepSpeedS3["deepspeed_config_s3.json<br/>ZeRO Stage 3<br/>LoRA only (no QLoRA)"]
    end
    
    subgraph "Core Libraries"
        HFTrainer["HuggingFace Trainer<br/>Training Loop & Optimization"]
        PEFT["PEFT Library<br/>LoraConfig, get_peft_model"]
        BitsAndBytes["bitsandbytes>=0.39.0<br/>4-bit Quantization<br/>NF4, double quantization"]
        Transformers["transformers>=4.30.0<br/>Model Loading & Tokenization"]
    end
    
    subgraph "Data Pipeline"
        DataPath["data_path<br/>dummy_conversation.json<br/>ShareGPT format"]
        Preprocessing["Data Preprocessing<br/>Conversation formatting<br/>Tokenization"]
    end
    
    subgraph "Output"
        Checkpoints["output_dir<br/>LoRA Adapter Weights<br/>Checkpoint Management"]
    end
    
    TrainLora --> CLIArgs
    TrainLoraT5 --> CLIArgs
    CLIArgs --> DeepSpeedS2
    CLIArgs --> DeepSpeedS3
    
    TrainLora --> PEFT
    TrainLoraT5 --> PEFT
    PEFT --> HFTrainer
    
    CLIArgs -.->|"q_lora=True"| BitsAndBytes
    BitsAndBytes --> Transformers
    Transformers --> HFTrainer
    
    DataPath --> Preprocessing
    Preprocessing --> HFTrainer
    
    HFTrainer --> Checkpoints
    
    style TrainLora fill:#e1f5ff,stroke:#333,stroke-width:2px
    style BitsAndBytes fill:#fff3cd,stroke:#333,stroke-width:2px
    style PEFT fill:#d4edda,stroke:#333,stroke-width:2px
```

**Training Script Responsibilities:**
- **`fastchat/train/train_lora.py`**: Handles LoRA/QLoRA training for decoder-only models (LLaMA, Vicuna, etc.)
- **`fastchat/train/train_lora_t5.py`**: Handles LoRA/QLoRA training for encoder-decoder T5 models
- Both scripts inherit from HuggingFace's `Trainer` class and integrate PEFT library for adapter management

Sources: [FastChat/docs/training.md:32-89]()

---

## LoRA Configuration Parameters

### Core LoRA Hyperparameters

The following parameters control the LoRA adapter architecture and directly impact model capacity, training efficiency, and memory usage:

```mermaid
graph LR
    subgraph "LoRA Decomposition: ΔW = BA"
        Rank["--lora_r<br/>Rank dimension (r)<br/>Default: 8<br/>Typical: 8, 16, 32"]
        Alpha["--lora_alpha<br/>Scaling factor (α)<br/>Default: 16<br/>Scales ΔW by α/r"]
        Dropout["--lora_dropout<br/>Dropout probability<br/>Default: 0.05<br/>Regularization"]
    end
    
    subgraph "Quantization"
        QLora["--q_lora<br/>Enable QLoRA mode<br/>4-bit base model<br/>Requires bitsandbytes"]
    end
    
    subgraph "Target Modules"
        TargetModules["PEFT target_modules<br/>Which layers to adapt<br/>Default: query, value projections"]
    end
    
    Rank --> ComputedScale["Effective scaling: α/r<br/>Higher r = more capacity<br/>Lower relative scaling"]
    Alpha --> ComputedScale
    Dropout --> Regularization["Prevents overfitting<br/>on small datasets"]
    QLora --> MemorySaving["~50% memory reduction<br/>vs standard LoRA"]
    
    style Rank fill:#d4edda,stroke:#333,stroke-width:2px
    style QLora fill:#fff3cd,stroke:#333,stroke-width:2px
```

| Parameter | Purpose | Typical Values | Impact |
|-----------|---------|----------------|--------|
| `--lora_r` | Rank of low-rank decomposition | 8, 16, 32 | Higher = more trainable parameters, better capacity, slower training |
| `--lora_alpha` | Scaling factor for adapter outputs | 16, 32 | Controls magnitude of updates; typically set to 2× rank |
| `--lora_dropout` | Dropout probability in adapters | 0.05, 0.1 | Regularization to prevent overfitting |
| `--q_lora` | Enable 4-bit quantization | `True`, `False` | Reduces memory by ~50%, requires `bitsandbytes>=0.39.0` |

**Scaling Relationship:** The effective learning rate for LoRA adapters is scaled by `α/r`. Standard practice is `α = 2r`, which provides `2x` scaling. This compensates for the rank bottleneck and stabilizes training.

Sources: [FastChat/docs/training.md:36-39]()

---

## Training Configuration

### Standard Training Hyperparameters

These parameters control the optimization process and are consistent with full fine-tuning approaches:

```python
# Example command structure from train_lora.py
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --model_max_length 2048 \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--bf16 True` | BF16 mixed precision | Reduces memory, maintains numerical stability better than FP16 |
| `--num_train_epochs 3` | 3 epochs | Standard for conversational fine-tuning; avoid overfitting |
| `--learning_rate 2e-5` | 2e-5 | Same as Vicuna full fine-tuning; LoRA is less sensitive to LR |
| `--gradient_accumulation_steps 1` | 1-16 steps | Scale up for effective batch size without OOM |
| `--warmup_ratio 0.03` | 3% of steps | Gradual ramp-up prevents early instability |
| `--lr_scheduler_type "cosine"` | Cosine decay | Smooth learning rate decrease over training |
| `--model_max_length 2048` | 2048 tokens | Context window; increase for long-context models |
| `--tf32 True` | TF32 on Ampere GPUs | Hardware acceleration for matrix operations |

Sources: [FastChat/docs/training.md:34-60](), [FastChat/README.md:255-257]()

---

## DeepSpeed Integration

FastChat integrates DeepSpeed for memory-efficient distributed training. QLoRA requires specific DeepSpeed configurations due to quantization constraints.

```mermaid
graph TB
    subgraph "DeepSpeed ZeRO Stages"
        ZeRO2["ZeRO Stage 2<br/>playground/deepspeed_config_s2.json<br/>Partition optimizer states & gradients<br/>✓ Compatible with QLoRA"]
        ZeRO3["ZeRO Stage 3<br/>playground/deepspeed_config_s3.json<br/>Partition model parameters<br/>✓ Compatible with LoRA<br/>✗ NOT compatible with QLoRA"]
    end
    
    subgraph "Training Modes"
        LoRaMode["LoRA (No Quantization)<br/>FP16/BF16 base model"]
        QLoRaMode["QLoRA (4-bit Quantization)<br/>4-bit base model<br/>FP16/BF16 adapters"]
    end
    
    subgraph "Memory Distribution"
        ModelWeights["Model Weights<br/>Shared or Partitioned"]
        OptimizerStates["Optimizer States<br/>Adam: 2x model params<br/>Partitioned across GPUs"]
        Gradients["Gradients<br/>Same size as params<br/>Partitioned across GPUs"]
        LoRAParams["LoRA Adapters<br/>~1% of base model<br/>Replicated (small)"]
    end
    
    LoRaMode --> ZeRO2
    LoRaMode --> ZeRO3
    QLoRaMode --> ZeRO2
    QLoRaMode -.->|"Not Supported"| ZeRO3
    
    ZeRO2 --> ModelWeights
    ZeRO2 --> OptimizerStates
    ZeRO2 --> Gradients
    ZeRO3 --> ModelWeights
    ZeRO3 --> OptimizerStates
    ZeRO3 --> Gradients
    
    ModelWeights -.-> LoRAParams
    
    style ZeRO2 fill:#d4edda,stroke:#333,stroke-width:2px
    style QLoRaMode fill:#fff3cd,stroke:#333,stroke-width:2px
    style ZeRO3 fill:#f8d7da,stroke:#333,stroke-width:2px
```

### ZeRO Stage Comparison

| Feature | ZeRO-2 | ZeRO-3 |
|---------|--------|--------|
| **Optimizer State Partitioning** | ✓ | ✓ |
| **Gradient Partitioning** | ✓ | ✓ |
| **Parameter Partitioning** | ✗ | ✓ |
| **QLoRA Compatibility** | ✓ | ✗ |
| **LoRA Compatibility** | ✓ | ✓ |
| **Memory Efficiency** | Moderate | High |
| **Communication Overhead** | Lower | Higher |

**Important:** QLoRA requires ZeRO Stage 2 because 4-bit quantized parameters cannot be efficiently partitioned across GPUs. ZeRO-3's parameter partitioning mechanism is incompatible with the quantization format used by `bitsandbytes`.

Sources: [FastChat/docs/training.md:33-34]()

---

## Training Procedures

### Training Vicuna/LLaMA Models with QLoRA

The following procedure trains a Vicuna-7B model using 4-bit quantization on a single GPU or across multiple GPUs with DeepSpeed ZeRO-2:

```bash
# Install dependencies (if not already installed)
pip3 install "fschat[train]"
pip3 install bitsandbytes>=0.39.0
pip3 install transformers>=4.30.0

# Launch QLoRA training with DeepSpeed
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_qlora_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 100 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --tf32 True \
    --model_max_length 2048 \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**Key Points:**
- `--model_name_or_path`: Path to base LLaMA/Vicuna weights (not the fine-tuned version)
- `--q_lora True`: Enables 4-bit quantization of base model
- `--lora_r 8`: Rank-8 adapters provide good balance between capacity and efficiency
- `--per_device_train_batch_size 1`: Start with 1; increase if GPU memory allows
- `--gradient_accumulation_steps`: Increase for larger effective batch size without OOM
- `--save_steps 1200`: Save checkpoints every 1200 steps for recovery
- `--deepspeed playground/deepspeed_config_s2.json`: Required for multi-GPU; works on single GPU too

Sources: [FastChat/docs/training.md:34-60]()

---

### Training FastChat-T5 Models with QLoRA

For T5-based models (encoder-decoder architecture), use the specialized T5 training script:

```bash
deepspeed fastchat/train/train_lora_t5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_qlora_t5 \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**T5-Specific Considerations:**
- `--preprocessed_path`: Optional; caches preprocessed data for faster subsequent runs
- `--gradient_checkpointing True`: Trades compute for memory by recomputing activations
- Encoder-decoder architecture requires roughly 2x memory of decoder-only models
- `gradient_accumulation_steps 4`: Compensate for smaller per-device batch size

Sources: [FastChat/docs/training.md:62-89]()

---

## Training Workflow

The complete LoRA/QLoRA training process follows this flow:

```mermaid
graph TD
    subgraph "1. Preparation"
        BaseModel["Base Model<br/>LLaMA/Vicuna/T5<br/>HuggingFace format"]
        TrainingData["Training Data<br/>ShareGPT format<br/>JSON conversation pairs"]
        Dependencies["Dependencies<br/>bitsandbytes>=0.39.0<br/>transformers>=4.30.0<br/>peft library"]
    end
    
    subgraph "2. Model Loading"
        Quantization{"Enable QLoRA?"}
        Load4bit["Load model in 4-bit<br/>NF4 quantization<br/>bitsandbytes"]
        LoadFP16["Load model in FP16/BF16<br/>Standard precision"]
    end
    
    subgraph "3. Adapter Initialization"
        LoRAConfig["LoraConfig<br/>r, alpha, dropout<br/>target_modules"]
        GetPEFT["get_peft_model()<br/>Wraps base model<br/>Adds trainable adapters"]
    end
    
    subgraph "4. Training Loop"
        Forward["Forward pass<br/>Base model (frozen)<br/>+ LoRA adapters (trainable)"]
        Backward["Backward pass<br/>Gradients only for adapters<br/>~1% of parameters"]
        OptimizerStep["Optimizer step<br/>Update adapter weights<br/>DeepSpeed ZeRO-2"]
    end
    
    subgraph "5. Checkpoint Saving"
        SaveAdapters["Save LoRA adapters<br/>Separate from base model<br/>~100-500MB per checkpoint"]
        Merge["Optional: Merge adapters<br/>into base model<br/>For deployment"]
    end
    
    BaseModel --> Quantization
    TrainingData --> Forward
    Dependencies --> Quantization
    
    Quantization -->|"q_lora=True"| Load4bit
    Quantization -->|"q_lora=False"| LoadFP16
    
    Load4bit --> LoRAConfig
    LoadFP16 --> LoRAConfig
    LoRAConfig --> GetPEFT
    
    GetPEFT --> Forward
    Forward --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> Forward
    
    OptimizerStep -.->|"Every save_steps"| SaveAdapters
    SaveAdapters --> Merge
    
    style Load4bit fill:#fff3cd,stroke:#333,stroke-width:2px
    style GetPEFT fill:#d4edda,stroke:#333,stroke-width:2px
    style SaveAdapters fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Workflow Stages:**

1. **Preparation**: Ensure base model weights, training data, and dependencies are available
2. **Model Loading**: Load base model with optional 4-bit quantization; base weights are frozen
3. **Adapter Initialization**: PEFT library adds low-rank adapter matrices to target modules
4. **Training Loop**: Only adapter parameters are updated; base model remains frozen
5. **Checkpoint Saving**: Adapters are saved separately (small files); can be merged later

Sources: [FastChat/docs/training.md:32-89]()

---

## Hardware Requirements

### Memory Consumption Estimates

The following table provides approximate GPU memory requirements for training different model sizes:

| Model Size | Full Fine-tuning | LoRA (FP16) | QLoRA (4-bit) | Minimum GPU |
|------------|------------------|-------------|---------------|-------------|
| **7B** | 140GB+ | 28GB | 14GB | RTX 3090/4090 (24GB) |
| **13B** | 280GB+ | 52GB | 24GB | A100 40GB |
| **33B** | 700GB+ | 130GB | 60GB | A100 80GB or 2×A100 40GB |
| **65B** | 1.4TB+ | 260GB | 120GB | 2×A100 80GB |

**Memory Breakdown (QLoRA on 7B model, ~14GB total):**
- Base model (4-bit): ~3.5GB
- LoRA adapters (FP16): ~100MB
- Optimizer states (AdamW): ~200MB (only for adapters)
- Gradients: ~100MB (only for adapters)
- Activations: ~8GB (batch_size=1, seq_len=2048)
- Framework overhead: ~2GB

**Scaling Strategies:**
- **Gradient Accumulation**: Increase `--gradient_accumulation_steps` to achieve larger effective batch sizes without increasing memory
- **Gradient Checkpointing**: Use `--gradient_checkpointing True` to trade compute for memory (~30% more time, ~50% less memory)
- **Lower Precision**: Use `--bf16 True` instead of FP32 for activations
- **Shorter Sequences**: Reduce `--model_max_length` if long contexts aren't needed
- **Multi-GPU**: DeepSpeed ZeRO-2 distributes optimizer states and gradients across GPUs

Sources: [FastChat/docs/training.md:33-89]()

---

## Adapter Management

### Checkpoint Structure

LoRA training produces lightweight checkpoint files containing only the adapter weights:

```
checkpoints_qlora_vicuna/
├── checkpoint-1200/
│   ├── adapter_config.json      # LoRA configuration metadata
│   ├── adapter_model.bin         # Adapter weights (~100-500MB)
│   ├── optimizer.pt              # Optimizer state (DeepSpeed)
│   ├── scheduler.pt              # LR scheduler state
│   ├── trainer_state.json        # Training progress metadata
│   └── training_args.bin         # Hyperparameters used
├── checkpoint-2400/
│   └── ...
└── checkpoint-3600/
    └── ...
```

**Key Files:**
- `adapter_model.bin`: Contains trainable LoRA parameters (B and A matrices)
- `adapter_config.json`: Stores LoRA configuration (r, alpha, target_modules, etc.)
- Base model weights are **not** saved; must be loaded separately during inference

### Loading Trained Adapters

After training, load the adapters for inference:

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load base model
base_model = AutoModelForCausalLM.from_pretrained(
    "~/model_weights/llama-7b",
    load_in_4bit=True,  # Optional: use same quantization as training
    device_map="auto"
)

# Load LoRA adapters
model = PeftModel.from_pretrained(
    base_model,
    "./checkpoints_qlora_vicuna/checkpoint-3600"
)

# Optional: Merge adapters into base model for deployment
model = model.merge_and_unload()
```

For serving with FastChat workers, see [Multi-Model Worker](#3.2) documentation on PEFT adapter serving.

Sources: [FastChat/docs/training.md:32-89]()

---

## Best Practices

### Hyperparameter Selection

| Scenario | Recommended Settings | Rationale |
|----------|---------------------|-----------|
| **Small dataset (<10K samples)** | `lora_r=8, lora_dropout=0.1` | Lower rank prevents overfitting; higher dropout for regularization |
| **Medium dataset (10K-100K)** | `lora_r=16, lora_dropout=0.05` | Standard configuration; good balance |
| **Large dataset (>100K)** | `lora_r=32, lora_dropout=0.0` | Higher capacity; less need for regularization |
| **Long context (>2K tokens)** | Enable gradient checkpointing | Reduces memory for activations |
| **Limited VRAM** | `q_lora=True, gradient_accumulation_steps=4` | 4-bit quantization + accumulation for effective batch size |
| **Multi-GPU training** | `deepspeed_config_s2.json` | ZeRO-2 for optimizer state partitioning |

### Training Monitoring

Monitor these metrics during training to ensure convergence:

1. **Loss Curve**: Should decrease steadily; plateaus indicate learning rate may be too low
2. **Gradient Norms**: Large spikes indicate instability; consider lower learning rate
3. **Checkpoint Quality**: Periodically evaluate checkpoints on validation set
4. **Memory Usage**: Watch for OOM errors; reduce batch size or enable checkpointing

### Common Issues

**Issue: "CUDA out of memory" during training**
- Solution 1: Enable `--gradient_checkpointing True`
- Solution 2: Increase `--gradient_accumulation_steps` and reduce `--per_device_train_batch_size`
- Solution 3: Reduce `--model_max_length` to shorter sequence length
- Solution 4: Use QLoRA with `--q_lora True`

**Issue: "bitsandbytes not found" when using QLoRA**
- Solution: Install with `pip install bitsandbytes>=0.39.0`
- Note: Requires CUDA 11.1+ and specific Linux distributions

**Issue: "ZeRO-3 not compatible with QLoRA"**
- Solution: Use `playground/deepspeed_config_s2.json` instead of `s3`
- Reason: 4-bit quantized parameters cannot be partitioned across GPUs

**Issue: Adapters not improving over base model**
- Solution 1: Check data quality and formatting
- Solution 2: Increase `lora_r` for more model capacity
- Solution 3: Increase `learning_rate` (try 5e-5)
- Solution 4: Train for more epochs

Sources: [FastChat/docs/training.md:32-89](), [FastChat/README.md:295-297]()

---

## Integration with FastChat Serving

After training, LoRA adapters can be served using FastChat's multi-model worker, which efficiently loads multiple PEFT adapters on a shared base model. This enables serving multiple fine-tuned variants with minimal additional memory overhead.

For deployment instructions, see:
- [Model Workers](#3.2) - Overview of worker types including PEFT serving
- [Multi-Model Worker](#3.2) - Detailed multi-adapter serving setup
- [Production Best Practices](#7.3) - Deployment considerations

Sources: [FastChat/docs/training.md:32-89](), [FastChat/README.md:299-300]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/.gitignore](FastChat/.gitignore)
- [FastChat/docs/training.md](FastChat/docs/training.md)

</details>



## Purpose and Scope

This document explains the configuration parameters, hyperparameters, and optimization settings used for training models in FastChat. It covers command-line arguments, DeepSpeed configurations, and training optimization settings that apply across different training methods.

For information about preparing training data, see [Data Preparation](#5.1). For details on specific training methods, see [FSDP Training (FastChat-T5)](#5.2) and [LoRA and QLoRA Training](#5.3).

## Training Configuration Overview

FastChat training scripts accept configuration through command-line arguments and DeepSpeed configuration files. The training system uses Hugging Face Transformers' `TrainingArguments` as the base configuration interface, with additional FastChat-specific parameters for model architecture and data processing.

### Training Argument Flow

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>torchrun/deepspeed commands"]
    Script["Training Script<br/>train_flant5.py<br/>train_lora.py<br/>train_lora_t5.py"]
    
    subgraph "Configuration Sources"
        Args["TrainingArguments<br/>Hugging Face"]
        ModelArgs["ModelArguments<br/>FastChat-specific"]
        DataArgs["DataArguments<br/>FastChat-specific"]
        DeepSpeed["DeepSpeed Config<br/>deepspeed_config_s2.json<br/>deepspeed_config_s3.json"]
    end
    
    subgraph "Configuration Categories"
        Training["Training Parameters<br/>num_train_epochs<br/>per_device_train_batch_size<br/>gradient_accumulation_steps"]
        Optim["Optimization<br/>learning_rate<br/>weight_decay<br/>warmup_ratio<br/>lr_scheduler_type"]
        Saving["Save Strategy<br/>save_strategy<br/>save_steps<br/>save_total_limit<br/>output_dir"]
        Model["Model Config<br/>model_name_or_path<br/>model_max_length<br/>lora_r<br/>lora_alpha"]
        Data["Data Config<br/>data_path<br/>preprocessed_path"]
        Dist["Distributed Training<br/>fsdp<br/>deepspeed<br/>gradient_checkpointing"]
    end
    
    CLI --> Script
    Script --> Args
    Script --> ModelArgs
    Script --> DataArgs
    Script --> DeepSpeed
    
    Args --> Training
    Args --> Optim
    Args --> Saving
    ModelArgs --> Model
    DataArgs --> Data
    Args --> Dist
    DeepSpeed --> Dist
```

**Sources:** [FastChat/docs/training.md:1-92]()

## Core Training Parameters

### Batch Size and Gradient Accumulation

FastChat training configurations control the effective batch size through three related parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `per_device_train_batch_size` | Batch size per GPU/device | 1 |
| `gradient_accumulation_steps` | Steps to accumulate before optimizer update | 1-4 |
| `num_train_epochs` | Total training epochs | 3 |

The effective global batch size is calculated as:
```
global_batch_size = per_device_train_batch_size × num_devices × gradient_accumulation_steps
```

For FastChat-T5 training, the configuration uses `per_device_train_batch_size=1` with `gradient_accumulation_steps=4` on 4 GPUs, yielding an effective batch size of 16 [FastChat/docs/training.md:10-12]().

For LoRA/QLoRA training, the configuration typically uses `per_device_train_batch_size=1` with `gradient_accumulation_steps=1`, optimizing for memory efficiency [FastChat/docs/training.md:44-46]().

**Sources:** [FastChat/docs/training.md:10-12](), [FastChat/docs/training.md:44-46]()

### Training Duration and Checkpointing

```mermaid
graph LR
    Start["Training Start"]
    
    subgraph "Save Strategy Configuration"
        Strategy["save_strategy='steps'"]
        Steps["save_steps<br/>300 for T5<br/>1200 for LoRA"]
        Limit["save_total_limit<br/>1 for T5<br/>100 for LoRA"]
    end
    
    subgraph "Training Progress"
        E1["Epoch 1"]
        E2["Epoch 2"]
        E3["Epoch 3"]
        Ckpt1["Checkpoint 1"]
        Ckpt2["Checkpoint 2"]
        CkptN["Checkpoint N"]
    end
    
    Start --> Strategy
    Strategy --> Steps
    Steps --> Limit
    
    E1 --> Ckpt1
    E2 --> Ckpt2
    E3 --> CkptN
    
    Steps -.->|triggers| Ckpt1
    Steps -.->|triggers| Ckpt2
    Limit -.->|retains only| CkptN
```

Checkpointing parameters control when and how many model checkpoints are saved:

- **`save_strategy`**: Set to `"steps"` to save at regular step intervals [FastChat/docs/training.md:14]()
- **`save_steps`**: Number of update steps between checkpoints (300 for T5, 1200 for LoRA) [FastChat/docs/training.md:15](), [FastChat/docs/training.md:49]()
- **`save_total_limit`**: Maximum number of checkpoints to retain (1 for T5 to save disk space, 100 for LoRA) [FastChat/docs/training.md:16](), [FastChat/docs/training.md:50]()
- **`output_dir`**: Directory for saving checkpoints (e.g., `./checkpoints_flant5_3b`, `./checkpoints`) [FastChat/docs/training.md:8](), [FastChat/docs/training.md:42]()

**Sources:** [FastChat/docs/training.md:14-16](), [FastChat/docs/training.md:42](), [FastChat/docs/training.md:49-50]()

## Optimization Configuration

### Learning Rate and Scheduler

FastChat uses a cosine learning rate schedule with warmup for stable training:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `learning_rate` | 2e-5 | Base learning rate for optimizer |
| `lr_scheduler_type` | `"cosine"` | Cosine annealing schedule |
| `warmup_ratio` | 0.03 | Fraction of training for warmup (3%) |
| `weight_decay` | 0.0 | L2 regularization weight |

The learning rate schedule follows this pattern:

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        Warmup["Warmup Phase<br/>0% → 3% of training<br/>LR: 0 → 2e-5"]
        Cosine["Cosine Annealing<br/>3% → 100% of training<br/>LR: 2e-5 → ~0"]
    end
    
    Start["Training Start<br/>Step 0"] --> Warmup
    Warmup --> Cosine
    Cosine --> End["Training End"]
    
    Config["Configuration<br/>learning_rate=2e-5<br/>warmup_ratio=0.03<br/>lr_scheduler_type='cosine'"]
    Config -.->|defines| Warmup
    Config -.->|defines| Cosine
```

These settings are consistent across all training methods (FSDP, LoRA, QLoRA) [FastChat/docs/training.md:17-20](), [FastChat/docs/training.md:51-54](), [FastChat/docs/training.md:78-81]().

**Sources:** [FastChat/docs/training.md:17-20](), [FastChat/docs/training.md:51-54](), [FastChat/docs/training.md:78-81]()

### Precision and Performance Settings

FastChat leverages modern GPU capabilities for efficient training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `bf16` | `True` | Use bfloat16 precision for training |
| `tf32` | `True` | Enable TensorFloat-32 on Ampere GPUs |
| `gradient_checkpointing` | `True` | Trade computation for memory |
| `logging_steps` | 1 | Log training metrics every step |

**bfloat16 (`bf16`)** provides a wider dynamic range than float16, reducing numerical instability without requiring loss scaling [FastChat/docs/training.md:7](), [FastChat/docs/training.md:41]().

**TensorFloat-32 (`tf32`)** accelerates matrix operations on NVIDIA Ampere and newer GPUs while maintaining float32 accuracy for accumulation [FastChat/docs/training.md:24](), [FastChat/docs/training.md:56]().

**Gradient Checkpointing** reduces memory usage by recomputing activations during backward pass instead of storing them, enabling larger models or batch sizes [FastChat/docs/training.md:27](), [FastChat/docs/training.md:85]().

**Sources:** [FastChat/docs/training.md:7](), [FastChat/docs/training.md:24](), [FastChat/docs/training.md:27](), [FastChat/docs/training.md:41](), [FastChat/docs/training.md:56](), [FastChat/docs/training.md:85]()

## DeepSpeed Configuration

FastChat provides two DeepSpeed configuration presets for distributed training with ZeRO optimization:

### Configuration Files Structure

```mermaid
graph TB
    subgraph "playground/deepspeed_config_s2.json"
        S2["ZeRO Stage 2<br/>Optimizer State Partitioning"]
        S2Config["Configuration:<br/>- Partition optimizer states<br/>- Keep gradients partitioned<br/>- Compatible with QLoRA"]
    end
    
    subgraph "playground/deepspeed_config_s3.json"
        S3["ZeRO Stage 3<br/>Full Parameter Partitioning"]
        S3Config["Configuration:<br/>- Partition all parameters<br/>- Partition optimizer states<br/>- Partition gradients<br/>- Compatible with LoRA<br/>- NOT compatible with QLoRA"]
    end
    
    TrainLoRA["train_lora.py<br/>--deepspeed<br/>deepspeed_config_s2.json"]
    TrainLoRAT5["train_lora_t5.py<br/>--deepspeed<br/>deepspeed_config_s2.json"]
    
    TrainLoRA -.->|uses| S2
    TrainLoRAT5 -.->|uses| S2
    
    Note["Note: ZeRO3 supports LoRA<br/>but NOT QLoRA"]
    Note -.-> S3
```

**ZeRO Stage 2** (`deepspeed_config_s2.json`) partitions optimizer states and gradients across GPUs, reducing per-GPU memory usage while maintaining compatibility with QLoRA [FastChat/docs/training.md:33](), [FastChat/docs/training.md:59](), [FastChat/docs/training.md:87]().

**ZeRO Stage 3** (`deepspeed_config_s3.json`) additionally partitions model parameters, providing maximum memory savings. It supports LoRA but is currently incompatible with QLoRA [FastChat/docs/training.md:33]().

The configuration files are referenced in `.gitignore` to ensure they are tracked in version control [FastChat/.gitignore:12-13]().

**Sources:** [FastChat/docs/training.md:33](), [FastChat/docs/training.md:59](), [FastChat/docs/training.md:87](), [FastChat/.gitignore:12-13]()

### Usage with Training Scripts

DeepSpeed is invoked using the `deepspeed` launcher instead of `torchrun`:

**For LoRA/QLoRA training:**
```bash
deepspeed fastchat/train/train_lora.py \
    --deepspeed playground/deepspeed_config_s2.json \
    [other training arguments...]
```

**For T5 LoRA training:**
```bash
deepspeed fastchat/train/train_lora_t5.py \
    --deepspeed playground/deepspeed_config_s2.json \
    [other training arguments...]
```

**Sources:** [FastChat/docs/training.md:35](), [FastChat/docs/training.md:59](), [FastChat/docs/training.md:65](), [FastChat/docs/training.md:87]()

## FSDP Configuration

For FastChat-T5 training without DeepSpeed, Fully Sharded Data Parallel (FSDP) is configured directly through command-line arguments:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `fsdp` | `"full_shard auto_wrap"` | Enable FSDP with automatic module wrapping |
| `fsdp_transformer_layer_cls_to_wrap` | `T5Block` | Transformer layer class to wrap |

FSDP shards model parameters, gradients, and optimizer states across all GPUs. The `auto_wrap` policy automatically wraps specified transformer layers (e.g., `T5Block` for T5 models) to balance memory and communication efficiency [FastChat/docs/training.md:22-23]().

**Sources:** [FastChat/docs/training.md:22-23]()

## Model-Specific Configuration

### LoRA/QLoRA Parameters

When using LoRA or QLoRA, additional model-specific parameters control the adapter configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lora_r` | 8 | LoRA rank (dimension of low-rank matrices) |
| `lora_alpha` | 16 | LoRA scaling factor |
| `lora_dropout` | 0.05 | Dropout probability in LoRA layers |
| `q_lora` | `True` | Enable quantized LoRA (QLoRA) |

These parameters are passed to the `train_lora.py` script [FastChat/docs/training.md:37-39]() and control the size and behavior of the trainable adapter layers. See [LoRA and QLoRA Training](#5.3) for detailed explanations of these parameters.

**Sources:** [FastChat/docs/training.md:37-39]()

### Model and Data Paths

```mermaid
graph LR
    subgraph "Input Configuration"
        ModelPath["model_name_or_path<br/>google/flan-t5-xl<br/>~/model_weights/llama-7b"]
        DataPath["data_path<br/>./data/dummy_conversation.json"]
        PreprocessPath["preprocessed_path<br/>./preprocessed_data/processed.json"]
    end
    
    subgraph "Training Script"
        Script["train_flant5.py<br/>train_lora.py<br/>train_lora_t5.py"]
    end
    
    subgraph "Output Configuration"
        OutputDir["output_dir<br/>./checkpoints_flant5_3b<br/>./checkpoints"]
    end
    
    ModelPath --> Script
    DataPath --> Script
    PreprocessPath -.->|optional| Script
    Script --> OutputDir
```

- **`model_name_or_path`**: Hugging Face model identifier or local path to base model weights [FastChat/docs/training.md:5](), [FastChat/docs/training.md:36]()
- **`data_path`**: Path to training data JSON file [FastChat/docs/training.md:6](), [FastChat/docs/training.md:40]()
- **`preprocessed_path`**: Optional path to preprocessed data cache (used for T5 models) [FastChat/docs/training.md:26](), [FastChat/docs/training.md:84]()
- **`output_dir`**: Directory for saving model checkpoints [FastChat/docs/training.md:8](), [FastChat/docs/training.md:42]()

**Sources:** [FastChat/docs/training.md:5-6](), [FastChat/docs/training.md:8](), [FastChat/docs/training.md:26](), [FastChat/docs/training.md:36](), [FastChat/docs/training.md:40](), [FastChat/docs/training.md:42](), [FastChat/docs/training.md:84]()

### Context Length Configuration

The maximum sequence length is controlled by the `model_max_length` parameter:

- **FastChat-T5**: `model_max_length=2048` [FastChat/docs/training.md:25]()
- **LoRA/QLoRA**: `model_max_length=2048` [FastChat/docs/training.md:57](), [FastChat/docs/training.md:83]()

This parameter determines the maximum number of tokens in a single training example. Longer sequences require more memory but can capture longer conversational context.

**Sources:** [FastChat/docs/training.md:25](), [FastChat/docs/training.md:57](), [FastChat/docs/training.md:83]()

## Training Command Templates

### FastChat-T5 with FSDP

```bash
torchrun --nproc_per_node=4 --master_port=9778 fastchat/train/train_flant5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap T5Block \
    --tf32 True \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True
```

**Sources:** [FastChat/docs/training.md:4-28]()

### LoRA/QLoRA with DeepSpeed

```bash
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 100 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --tf32 True \
    --model_max_length 2048 \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**Sources:** [FastChat/docs/training.md:35-60]()

### T5 LoRA/QLoRA with DeepSpeed

```bash
deepspeed fastchat/train/train_lora_t5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**Sources:** [FastChat/docs/training.md:65-88]()

## Configuration Summary Table

| Category | Parameter | T5 FSDP | LoRA/QLoRA | T5 LoRA |
|----------|-----------|---------|------------|---------|
| **Batch** | `per_device_train_batch_size` | 1 | 1 | 1 |
| | `gradient_accumulation_steps` | 4 | 1 | 4 |
| **Optimization** | `learning_rate` | 2e-5 | 2e-5 | 2e-5 |
| | `lr_scheduler_type` | cosine | cosine | cosine |
| | `warmup_ratio` | 0.03 | 0.03 | 0.03 |
| | `weight_decay` | 0.0 | 0.0 | 0.0 |
| **Training** | `num_train_epochs` | 3 | 3 | 3 |
| | `model_max_length` | 2048 | 2048 | 2048 |
| **Checkpointing** | `save_strategy` | steps | steps | steps |
| | `save_steps` | 300 | 1200 | 300 |
| | `save_total_limit` | 1 | 100 | 1 |
| **Precision** | `bf16` | True | True | True |
| | `tf32` | True | True | False |
| **Memory** | `gradient_checkpointing` | True | False | True |
| **Distributed** | Method | FSDP | DeepSpeed ZeRO-2 | DeepSpeed ZeRO-2 |

**Sources:** [FastChat/docs/training.md:1-92]()

---

# Page: Chatbot Arena & Evaluation

# Chatbot Arena & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/arena.md](FastChat/docs/arena.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)

</details>



This document provides comprehensive technical documentation of FastChat's evaluation systems, including the Chatbot Arena crowdsourced evaluation platform and the MT-bench automated evaluation framework. These systems enable comparative assessment of large language models through both human preference collection and automated multi-turn benchmarking.

**Scope:** This page covers the evaluation infrastructure, data collection pipeline, statistical analysis methods, and leaderboard generation. For information about serving models to the Arena, see [Core Architecture](#3). For MT-bench evaluation procedures, see [MT-bench Evaluation](#6.2). For training models based on evaluation feedback, see [Training & Fine-tuning](#5).

---

## Overview

FastChat provides two complementary evaluation systems:

1. **Chatbot Arena**: A crowdsourced platform at https://arena.lmsys.org where users engage in anonymous "battles" between two models, voting for the better response. This captures human preferences at scale.

2. **MT-bench**: An automated evaluation framework using GPT-4 as a judge to assess model responses on a curated set of multi-turn questions.

Both systems generate ELO ratings that feed into a public leaderboard, providing standardized model comparison metrics.

```mermaid
graph TB
    subgraph "Evaluation Systems"
        Arena["Chatbot Arena<br/>arena.lmsys.org<br/>Anonymous Human Battles"]
        MTBench["MT-bench<br/>fastchat/llm_judge/<br/>Automated GPT-4 Judging"]
    end
    
    subgraph "Data Collection"
        BattleLogs["Battle Logs<br/>gs://fastchat_logs/<br/>User votes + conversations"]
        MTResults["MT-bench Results<br/>Model scores + judgments"]
    end
    
    subgraph "Processing Pipeline"
        CleanScript["clean_battle_data.py<br/>fastchat/serve/monitor/<br/>Data filtering + validation"]
        EloScript["elo_analysis.py<br/>fastchat/serve/monitor/<br/>Bradley-Terry ELO computation"]
    end
    
    subgraph "Outputs"
        Leaderboard["Public Leaderboard<br/>leaderboard_table.csv<br/>Model rankings"]
        Dataset["Chatbot Arena Conversations<br/>33K+ conversations<br/>HuggingFace dataset"]
    end
    
    Arena -->|logs battles| BattleLogs
    MTBench -->|outputs scores| MTResults
    
    BattleLogs --> CleanScript
    CleanScript --> EloScript
    MTResults --> EloScript
    
    EloScript --> Leaderboard
    BattleLogs --> Dataset
    
    style Arena fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MTBench fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EloScript fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Diagram: Evaluation Systems Overview**

This diagram shows the two primary evaluation methods and how they feed into the leaderboard generation pipeline. Arena battles produce raw logs that require cleaning, while MT-bench generates structured evaluation data directly.

Sources: [FastChat/README.md:237-241](), [FastChat/docs/arena.md:1-10](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

## Chatbot Arena Platform

### Architecture

Chatbot Arena operates as a web application that randomly pairs two models for anonymous comparison. Users submit prompts and receive responses from both models without knowing their identities, then vote for the preferred response.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Browser["Web Browser<br/>User interaction"]
        GradioMulti["gradio_web_server_multi<br/>fastchat/serve/gradio_web_server_multi.py<br/>Multi-tab interface"]
    end
    
    subgraph "Request Handling"
        Controller["Controller<br/>fastchat/serve/controller.py<br/>:21001<br/>Model selection + routing"]
    end
    
    subgraph "Model Workers"
        WorkerA["Model Worker A<br/>Random model<br/>Anonymous to user"]
        WorkerB["Model Worker B<br/>Random model<br/>Anonymous to user"]
        WorkerN["Additional Workers<br/>50+ models available"]
    end
    
    subgraph "Logging Infrastructure"
        LogCollector["Battle Logger<br/>Captures vote + context"]
        GCS["Google Cloud Storage<br/>gs://fastchat_logs/<br/>Persistent storage"]
    end
    
    Browser -->|user prompt| GradioMulti
    GradioMulti -->|request 2 models| Controller
    
    Controller -->|route prompt| WorkerA
    Controller -->|route prompt| WorkerB
    Controller -.->|may select| WorkerN
    
    WorkerA -->|response A| GradioMulti
    WorkerB -->|response B| GradioMulti
    
    GradioMulti -->|display responses| Browser
    Browser -->|vote decision| GradioMulti
    
    GradioMulti -->|log battle| LogCollector
    LogCollector -->|upload| GCS
    
    style GradioMulti fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Controller fill:#f0f0f0,stroke:#333,stroke-width:2px
    style GCS fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Arena Request Flow**

This diagram illustrates how a single battle proceeds from user prompt to logged vote. The controller randomly selects two workers, responses are presented anonymously, and the complete interaction is logged for later analysis.

Sources: [FastChat/README.md:220-223](), [FastChat/docs/arena.md:1-3]()

### Battle Log Structure

Each battle generates a log entry containing:

- **Metadata**: Timestamp, session ID, user language preference
- **Models**: Identities of model A and model B (hidden from user during battle)
- **Conversation**: Full multi-turn dialogue with both models
- **Vote**: User preference (A, B, or tie)
- **Context**: User agent, geographic region (if available)

These logs accumulate in `gs://fastchat_logs/` and serve as the raw data for ELO calculation.

Sources: [FastChat/docs/commands/leaderboard.md:1-4](), [FastChat/README.md:11]()

### Adding Models to Arena

To include a new model in the Arena:

1. **Add model support**: Implement conversation template and model adapter in FastChat following the instructions in [Adding New Model Support](#4.3).

2. **Submit pull request**: The model support code must be merged into FastChat.

3. **Resource allocation**: The LMSYS team evaluates models for Arena inclusion based on:
   - Popularity and community interest
   - Model quality and novelty
   - Resource availability (GPU compute, memory)
   - Diversity of model architectures

The selection process balances providing comprehensive model coverage with finite serving resources.

Sources: [FastChat/docs/arena.md:5-10]()

---

## Battle Data Processing Pipeline

### Data Collection

Battle logs are stored in Google Cloud Storage and retrieved using:

```bash
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/
```

This command syncs all battle data to a local directory for processing.

Sources: [FastChat/docs/commands/leaderboard.md:1-4]()

### Data Cleaning

The script `clean_battle_data.py` performs multi-stage data validation and filtering:

**Location**: [fastchat/serve/monitor/clean_battle_data.py]()

**Cleaning operations** include:
- Removing incomplete battles (missing votes or responses)
- Filtering out spam or abusive content
- Validating conversation structure
- Deduplicating entries
- Language detection and filtering (optional)
- Removing battles with identical model pairs

The script outputs a cleaned JSON file with validated battle records:

```bash
cd ~/FastChat/fastchat/serve/monitor
python3 clean_battle_data.py
```

Output format: `clean_battle_YYYYMMDD.json`

```mermaid
graph LR
    RawLogs["Raw Battle Logs<br/>gs://fastchat_logs/<br/>All user battles"]
    
    Sync["gsutil rsync<br/>Local sync"]
    
    CleanScript["clean_battle_data.py<br/>Validation + filtering"]
    
    subgraph "Cleaning Steps"
        ValidateStructure["Validate<br/>conversation structure"]
        FilterSpam["Filter spam<br/>+ abuse"]
        RemoveDupes["Remove<br/>duplicates"]
        ValidateVotes["Validate<br/>vote data"]
    end
    
    CleanOutput["clean_battle_YYYYMMDD.json<br/>Validated battles"]
    
    RawLogs --> Sync
    Sync --> CleanScript
    
    CleanScript --> ValidateStructure
    ValidateStructure --> FilterSpam
    FilterSpam --> RemoveDupes
    RemoveDupes --> ValidateVotes
    
    ValidateVotes --> CleanOutput
    
    style CleanScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style CleanOutput fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Battle Data Cleaning Pipeline**

Sources: [FastChat/docs/commands/leaderboard.md:6-10]()

### ELO Rating Computation

The `elo_analysis.py` script implements the Bradley-Terry model to compute ELO ratings from battle outcomes.

**Location**: [fastchat/serve/monitor/elo_analysis.py]()

**Execution**:
```bash
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Algorithm**: The Bradley-Terry model treats each battle as a pairwise comparison and estimates the relative skill of each model. The ELO rating system provides:

- **Single scalar metric**: Each model receives a numerical rating
- **Confidence intervals**: Statistical uncertainty in rankings
- **Temporal tracking**: Rating evolution over time as more battles occur

**Output**: The script generates:
- `elo_results_YYYYMMDD.pkl`: Pickled Python object with full analysis
- Statistical reports with confidence intervals
- Win-rate matrices between model pairs

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

---

## Leaderboard Generation

The leaderboard aggregates ELO ratings and presents them in a standardized format:

**Output file**: `leaderboard_table.csv`

**Contents**:
- Model names and versions
- ELO ratings (with confidence intervals)
- Number of battles participated
- Win rates against baseline models
- Rank ordering by ELO

The leaderboard is updated periodically as new battle data is collected and processed.

```mermaid
graph TB
    subgraph "Input Data"
        CleanBattles["clean_battle_YYYYMMDD.json<br/>Validated battles"]
        MTScores["MT-bench scores<br/>Automated evaluation"]
    end
    
    subgraph "Analysis"
        EloScript["elo_analysis.py<br/>Bradley-Terry model<br/>ELO computation"]
    end
    
    subgraph "Outputs"
        EloResults["elo_results_YYYYMMDD.pkl<br/>Full statistical analysis"]
        LeaderboardCSV["leaderboard_table.csv<br/>Public rankings"]
        Visualizations["Plots + Charts<br/>Rating trends"]
    end
    
    subgraph "Distribution"
        Website["arena.lmsys.org<br/>Public leaderboard"]
        Research["Research Papers<br/>Citeable rankings"]
        Dataset["HuggingFace Dataset<br/>lmsys/chatbot_arena_conversations"]
    end
    
    CleanBattles --> EloScript
    MTScores -.->|optional| EloScript
    
    EloScript --> EloResults
    EloScript --> LeaderboardCSV
    EloScript --> Visualizations
    
    LeaderboardCSV --> Website
    EloResults --> Research
    CleanBattles --> Dataset
    
    style EloScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style LeaderboardCSV fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Diagram: Leaderboard Generation and Distribution**

This diagram shows how cleaned battle data flows through ELO analysis to produce multiple output artifacts, including the public leaderboard, research datasets, and statistical reports.

Sources: [FastChat/README.md:11](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

## MT-bench Automated Evaluation

MT-bench provides automated evaluation using GPT-4 as a judge to assess model quality on multi-turn conversations.

**Location**: [fastchat/llm_judge/]()

**Methodology**:
1. **Question Set**: Curated multi-turn questions covering diverse capabilities
2. **Model Responses**: Each model generates responses to the question set
3. **GPT-4 Judging**: GPT-4 evaluates response quality using detailed rubrics
4. **Scoring**: Numerical scores (1-10) assigned to each response
5. **Aggregation**: Overall model score computed from individual question scores

**Key Features**:
- **Multi-turn evaluation**: Tests conversation coherence and context tracking
- **Diverse domains**: Questions span reasoning, writing, coding, math, and more
- **Automated pipeline**: Reproducible evaluation without human annotation
- **Correlation with human judgments**: MT-bench scores correlate with Arena ELO ratings

**Usage**: See [MT-bench Evaluation](#6.2) for detailed instructions on running evaluations.

Sources: [FastChat/README.md:237-241](), [FastChat/README.md:15]()

---

## Arena Dataset Release

The Chatbot Arena Conversations dataset contains 33,000+ real user interactions with anonymized votes:

**Dataset location**: `lmsys/chatbot_arena_conversations` on HuggingFace

**Contents**:
- Multi-turn conversations between users and models
- User preference votes (A, B, or tie)
- Model identities
- Conversation metadata

**Use cases**:
- Training preference models (RLHF)
- Studying user interaction patterns
- Developing better evaluation metrics
- Analyzing model failure modes

This dataset enables researchers to study real-world user preferences beyond controlled benchmarks.

Sources: [FastChat/README.md:11]()

---

## Integration with Serving Infrastructure

The evaluation systems integrate tightly with FastChat's serving infrastructure:

**Arena ↔ Controller**: The `gradio_web_server_multi` interface queries the controller for available models and routes battle requests to appropriate workers.

**Model Registration**: Workers register with the controller, making them available for both production serving and Arena battles.

**Resource Sharing**: Models served in Arena can simultaneously handle API requests through the OpenAI-compatible server.

This unified architecture ensures that evaluation results reflect actual production model performance.

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        Controller["Controller<br/>fastchat/serve/controller.py<br/>Unified model registry"]
    end
    
    subgraph "Production Serving"
        APIServer["OpenAI API Server<br/>fastchat/serve/openai_api_server.py<br/>/v1/chat/completions"]
        CLIInterface["CLI Interface<br/>fastchat/serve/cli.py"]
    end
    
    subgraph "Evaluation"
        ArenaWeb["Arena Web UI<br/>gradio_web_server_multi.py<br/>Battle interface"]
        MTBench["MT-bench Judge<br/>fastchat/llm_judge/<br/>Automated evaluation"]
    end
    
    subgraph "Model Workers"
        Worker1["Worker 1<br/>Model A"]
        Worker2["Worker 2<br/>Model B"]
        WorkerN["Worker N<br/>Model N"]
    end
    
    APIServer --> Controller
    CLIInterface --> Controller
    ArenaWeb --> Controller
    MTBench --> Controller
    
    Controller --> Worker1
    Controller --> Worker2
    Controller --> WorkerN
    
    Worker1 -.->|registers| Controller
    Worker2 -.->|registers| Controller
    WorkerN -.->|registers| Controller
    
    style Controller fill:#f0f0f0,stroke:#333,stroke-width:2px
    style ArenaWeb fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Evaluation Integration with Serving**

This diagram illustrates how evaluation systems (Arena and MT-bench) share the same controller and worker infrastructure as production serving, ensuring consistency between evaluated and deployed models.

Sources: [FastChat/README.md:179](), [FastChat/README.md:220-223]()

---

## Summary

FastChat's evaluation infrastructure provides:

| Component | Purpose | Output | Location |
|-----------|---------|--------|----------|
| **Chatbot Arena** | Crowdsourced human evaluation | Battle logs, user votes | arena.lmsys.org |
| **clean_battle_data.py** | Data validation and filtering | Cleaned JSON | fastchat/serve/monitor/ |
| **elo_analysis.py** | Statistical rating computation | ELO ratings, PKL files | fastchat/serve/monitor/ |
| **Leaderboard** | Public model rankings | CSV table | leaderboard_table.csv |
| **MT-bench** | Automated GPT-4 judging | Numerical scores | fastchat/llm_judge/ |
| **Arena Dataset** | Research dataset release | 33K+ conversations | HuggingFace |

This dual evaluation approach—combining human preferences (Arena) with automated metrics (MT-bench)—provides comprehensive model assessment that captures both quantitative performance and qualitative user satisfaction.

Sources: [FastChat/README.md:1-319](), [FastChat/docs/arena.md:1-10](), [FastChat/docs/commands/leaderboard.md:1-16]()

---

# Page: Chatbot Arena

# Chatbot Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/arena.md](FastChat/docs/arena.md)

</details>



## Purpose and Scope

This document describes **Chatbot Arena**, FastChat's anonymous LLM benchmark platform available at https://arena.lmsys.org. Chatbot Arena enables crowdsourced evaluation of large language models through randomized, blind battles where users compare responses from two anonymous models and vote for their preference. The system collects battle data, computes ELO ratings, and maintains a public leaderboard.

This page covers the Arena's architecture, battle mechanics, model serving integration, and data collection pipeline. For automated evaluation using MT-bench, see [MT-bench Evaluation](#6.2). For details on ELO rating computation and leaderboard generation, see [ELO Leaderboard](#6.3).

**Sources:** [FastChat/README.md:1-18](), [FastChat/docs/arena.md:1-10]()

---

## System Overview

Chatbot Arena is a web-based platform that serves multiple LLMs simultaneously through the FastChat distributed serving infrastructure. Users interact with two randomly selected models without knowing their identities, compare their responses, and vote for the better one. This anonymous evaluation approach eliminates human bias and provides robust preference data for model ranking.

**Sources:** [FastChat/README.md:2-3](), [FastChat/docs/arena.md:1-3]()

---

## Architecture Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        Browser["Web Browser<br/>arena.lmsys.org"]
        ArenaTab["Arena Battle Tab<br/>Gradio Interface"]
    end
    
    subgraph "FastChat Services"
        GradioMulti["gradio_web_server_multi<br/>fastchat.serve.gradio_web_server_multi<br/>Port 7860"]
        Controller["Controller<br/>fastchat.serve.controller<br/>Port 21001"]
    end
    
    subgraph "Model Workers"
        WorkerPool["Model Worker Pool<br/>fastchat.serve.model_worker<br/>fastchat.serve.vllm_worker<br/>Ports 31000+"]
    end
    
    subgraph "Data Storage"
        BattleLogs["Battle Logs<br/>gs://fastchat_logs<br/>Google Cloud Storage"]
    end
    
    subgraph "Analysis Pipeline"
        CleanData["clean_battle_data.py<br/>Data Cleaning"]
        ELOAnalysis["elo_analysis.py<br/>ELO Computation"]
        Leaderboard["leaderboard_table.csv<br/>Public Rankings"]
    end
    
    Browser --> ArenaTab
    ArenaTab --> GradioMulti
    GradioMulti --> Controller
    Controller --> WorkerPool
    
    ArenaTab -.->|logs votes| BattleLogs
    BattleLogs --> CleanData
    CleanData --> ELOAnalysis
    ELOAnalysis --> Leaderboard
    
    Leaderboard -.->|displays| ArenaTab
```

**Architecture Components:**

The Arena platform consists of:

1. **gradio_web_server_multi** - Multi-tab Gradio server that hosts the Arena interface along with other chat interfaces. This is the primary entry point for users.

2. **Controller** - Central orchestrator that maintains a registry of available model workers and routes inference requests.

3. **Model Worker Pool** - Distributed workers hosting various LLMs. Each worker can serve one or more models and registers with the controller.

4. **Battle Logs** - Cloud storage (`gs://fastchat_logs`) that persists all battle data including user prompts, model responses, and vote outcomes.

5. **Analysis Pipeline** - Processes raw battle logs through data cleaning and ELO computation to generate leaderboard rankings.

**Sources:** [FastChat/README.md:220-223](), [FastChat/README.md:179-189](), [FastChat/docs/arena.md:1-10]()

---

## Launching Arena Interface

To launch the multi-tab Gradio server with Chatbot Arena tabs:

```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

This command starts the web server on port 7860 (default) and includes:
- Chatbot Arena battle interface
- Single model chat interface
- Other evaluation tabs

**Prerequisites:**

The following services must be running before launching the Arena interface:

1. **Controller** - Manages worker registration and request routing:
   ```bash
   python3 -m fastchat.serve.controller
   ```

2. **Model Workers** - At least two workers with different models for battles:
   ```bash
   # Worker 1
   CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
       --model-path lmsys/vicuna-7b-v1.5 \
       --controller http://localhost:21001 \
       --port 31000 \
       --worker http://localhost:31000
   
   # Worker 2
   CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
       --model-path lmsys/vicuna-13b-v1.5 \
       --controller http://localhost:21001 \
       --port 31001 \
       --worker http://localhost:31001
   ```

**Sources:** [FastChat/README.md:220-223](), [FastChat/README.md:183-219]()

---

## Battle Flow and User Experience

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Gradio as "gradio_web_server_multi"
    participant Ctrl as "Controller"
    participant W1 as "Worker A<br/>(Model Identity Hidden)"
    participant W2 as "Worker B<br/>(Model Identity Hidden)"
    participant Storage as "Battle Logs<br/>Cloud Storage"
    
    User->>Gradio: Submit prompt in Arena tab
    Gradio->>Ctrl: Request 2 random models
    Ctrl->>Ctrl: Select 2 models randomly
    
    par Parallel Inference
        Ctrl->>W1: Generate response
        W1-->>Ctrl: Response A
    and
        Ctrl->>W2: Generate response
        W2-->>Ctrl: Response B
    end
    
    Ctrl-->>Gradio: Return both responses
    Gradio-->>User: Display responses side-by-side<br/>(Models labeled as "Model A" and "Model B")
    
    User->>Gradio: Vote for preferred response<br/>(A wins / B wins / Tie)
    
    Gradio->>Storage: Log battle data:<br/>prompt, responses, vote, model IDs
    Gradio-->>User: Reveal model identities
    
    Note over Storage: Accumulated battle logs<br/>used for ELO computation
```

**Battle Mechanics:**

1. **Anonymous Model Selection** - The controller randomly selects two different models from the available worker pool. Model identities are hidden from the user.

2. **Parallel Response Generation** - Both models generate responses to the user's prompt simultaneously. The Gradio interface displays responses side-by-side labeled only as "Model A" and "Model B".

3. **User Voting** - Users evaluate both responses and vote for:
   - Model A wins
   - Model B wins
   - Tie (both equally good/bad)

4. **Identity Revelation** - After voting, the system reveals the actual model identities to the user.

5. **Data Logging** - All battle data (prompt, responses, vote, timestamps, model identities) is logged to cloud storage for later analysis.

**Sources:** [FastChat/README.md:220-223](), [FastChat/docs/arena.md:1-3]()

---

## Model Registration and Availability

### Adding Models to Arena

Models become available in the Arena automatically when they are registered with the controller through model workers. The process is:

1. **Deploy Model Worker** - Start a model worker pointing to a specific model:
   ```bash
   python3 -m fastchat.serve.model_worker --model-path <model_path>
   ```

2. **Worker Registration** - The worker automatically registers with the controller on startup, providing metadata about the hosted model.

3. **Arena Availability** - Once registered, the model becomes part of the selection pool for Arena battles.

### Model Selection Criteria

According to [FastChat/docs/arena.md:5-9](), the Arena team selects which models to host based on:

| Criterion | Description |
|-----------|-------------|
| **Popularity** | Community interest and demand for the model |
| **Quality** | Model performance and capabilities |
| **Diversity** | Variety in model architectures, sizes, and training approaches |
| **Resources** | Computational requirements and availability |

### Contributing New Models

To request a model be added to the public Arena at arena.lmsys.org:

1. **Implement Model Support** - Submit a pull request to FastChat adding support for the model. See [Adding New Model Support](#4.3) for implementation details.

2. **Wait for Review** - The FastChat team will review and merge the model support code.

3. **Resource Allocation** - Due to limited GPU resources, the team will evaluate whether to host the model based on the criteria above.

**Sources:** [FastChat/docs/arena.md:5-10]()

---

## Battle Data Collection

### Data Storage Structure

Battle logs are stored in Google Cloud Storage at `gs://fastchat_logs`. Each battle record contains:

| Field | Description |
|-------|-------------|
| **Prompt** | User's input text |
| **Model A ID** | Internal identifier for first model |
| **Model B ID** | Internal identifier for second model |
| **Response A** | First model's generated response |
| **Response B** | Second model's generated response |
| **Vote** | User's preference (A wins / B wins / Tie) |
| **Timestamp** | Battle occurrence time |
| **User Metadata** | Anonymous session/user information |

### Released Datasets

The FastChat team has released processed Arena data for research purposes:

**Chatbot Arena Conversations** (Released July 2023)
- **Size:** 33,000+ conversations with human preferences
- **Format:** Structured conversation data with votes
- **Access:** Available on Hugging Face at `lmsys/chatbot_arena_conversations`
- **Usage:** Training preference models, analyzing human preferences, benchmark development

**Sources:** [FastChat/README.md:11]()

---

## Data Processing Pipeline

```mermaid
graph LR
    subgraph "Raw Data"
        RawLogs["Raw Battle Logs<br/>gs://fastchat_logs<br/>JSON format"]
    end
    
    subgraph "Cleaning Stage"
        CleanScript["clean_battle_data.py<br/>fastchat/llm_judge/data/"]
        Filters["Data Filters:<br/>- Invalid votes<br/>- Spam detection<br/>- Quality control"]
    end
    
    subgraph "Analysis Stage"
        ELOScript["elo_analysis.py<br/>fastchat/llm_judge/data/"]
        BradleyTerry["Bradley-Terry Model<br/>ELO Rating Computation"]
        Results["elo_results_YYYYMMDD.pkl<br/>Serialized Results"]
    end
    
    subgraph "Publication"
        LeaderboardCSV["leaderboard_table.csv<br/>Public Rankings"]
        Website["arena.lmsys.org<br/>Public Leaderboard"]
    end
    
    RawLogs --> CleanScript
    CleanScript --> Filters
    Filters --> ELOScript
    ELOScript --> BradleyTerry
    BradleyTerry --> Results
    Results --> LeaderboardCSV
    LeaderboardCSV --> Website
```

### Data Cleaning (`clean_battle_data.py`)

The cleaning script filters and preprocesses raw battle logs:

1. **Invalid Vote Removal** - Filters out battles with malformed votes or missing data
2. **Spam Detection** - Identifies and removes automated or spam submissions
3. **Quality Control** - Validates response formats and removes corrupted entries
4. **Anonymization** - Ensures user privacy by removing identifying information

### ELO Analysis (`elo_analysis.py`)

The analysis script computes model rankings using the ELO rating system:

1. **Bradley-Terry Model** - Statistical model for pairwise comparisons
2. **Rating Computation** - Iteratively updates model ratings based on battle outcomes
3. **Confidence Intervals** - Calculates uncertainty in ratings
4. **Result Serialization** - Stores results in pickle format (`elo_results_YYYYMMDD.pkl`)

### Leaderboard Generation

The final step produces public-facing leaderboard data:

1. **CSV Export** - Generates `leaderboard_table.csv` with model rankings
2. **Web Display** - Updates the public leaderboard at arena.lmsys.org
3. **Metadata** - Includes model information, ratings, confidence intervals, and battle counts

For detailed information on ELO computation algorithms and leaderboard structure, see [ELO Leaderboard](#6.3).

**Sources:** [FastChat/README.md:11]()

---

## Integration with FastChat Services

### Controller Integration

The Arena interface communicates with the FastChat controller for model routing:

1. **Worker Registry Query** - Arena requests list of available models from controller
2. **Random Selection** - Selects two different models randomly from available workers
3. **Load Balancing** - Controller distributes requests across workers hosting the same model
4. **Health Monitoring** - Tracks worker availability and removes failed workers from selection pool

### Worker Communication

Model workers serve Arena inference requests identically to regular chat requests:

- **Standard Workers** (`fastchat.serve.model_worker`) - CPU/GPU inference
- **vLLM Workers** (`fastchat.serve.vllm_worker`) - Optimized inference with continuous batching
- **Multi-Model Workers** (`fastchat.serve.multi_model_worker`) - PEFT adapter serving

See [Model Workers](#3.2) for detailed worker configuration and [vLLM Integration](#4.5) for performance optimization.

### API Server Integration

While the primary Arena interface uses the Gradio web server, the underlying infrastructure can also serve battles through the OpenAI-compatible API:

- **Chat Completions Endpoint** - `/v1/chat/completions` can route to Arena models
- **Model Selection** - API clients can request specific models that are part of Arena pool
- **Programmatic Access** - Enables automated testing and benchmarking workflows

See [OpenAI-Compatible API Server](#3.3) for API details.

**Sources:** [FastChat/README.md:179-223]()

---

## Research Impact

The Chatbot Arena platform has generated significant research contributions:

### Publications

1. **"Judging LLM-as-a-judge with MT-Bench and Chatbot Arena"** (2023)
   - Authors: Lianmin Zheng et al.
   - ArXiv: 2306.05685
   - Introduces both MT-bench automated evaluation and Arena human evaluation
   - Demonstrates correlation between human preferences and automated metrics

2. **Blog Posts**
   - "Chatbot Arena: Benchmarking LLMs in the Wild" (May 2023)
   - "MT-bench: Multi-turn Benchmark" (June 2023)

### Community Impact

- **Standard Benchmark** - Arena leaderboard has become a widely-cited reference for LLM comparison
- **Open Data** - Released datasets enable reproducible research on human preferences
- **Crowdsourced Evaluation** - Demonstrates viability of large-scale human evaluation
- **Model Development** - Provides feedback loop for model developers to improve their systems

**Sources:** [FastChat/README.md:8-18](), [FastChat/README.md:306-321]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **Purpose** | Anonymous, crowdsourced LLM evaluation through pairwise battles |
| **Access** | https://arena.lmsys.org |
| **Launch Command** | `python3 -m fastchat.serve.gradio_web_server_multi` |
| **Architecture** | Gradio web UI → Controller → Model Workers |
| **Data Storage** | Google Cloud Storage (`gs://fastchat_logs`) |
| **Analysis Tools** | `clean_battle_data.py`, `elo_analysis.py` |
| **Public Datasets** | 33k+ conversations released on Hugging Face |
| **Related Systems** | MT-bench (#6.2), ELO Leaderboard (#6.3) |

**Sources:** [FastChat/README.md:1-223](), [FastChat/docs/arena.md:1-10]()

---

# Page: MT-bench Evaluation

# MT-bench Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)

</details>



## Purpose and Scope

This document describes MT-bench, FastChat's automated multi-turn chatbot evaluation system. MT-bench evaluates models using challenging multi-turn conversations and LLM-as-a-judge methodology to assess response quality. 

For human preference evaluation through anonymous battles, see [Chatbot Arena](#6.1). For the ELO rating system and leaderboard generation, see [ELO Leaderboard](#6.3).

**Sources:** [FastChat/README.md:15](), [FastChat/README.md:237-242]()

## Overview

MT-bench is a benchmark designed to evaluate chatbots on multi-turn conversations. Unlike single-turn benchmarks that test isolated question-answering, MT-bench assesses a model's ability to maintain context, follow instructions across multiple turns, and provide coherent responses in extended dialogues.

The evaluation system uses **LLM-as-a-judge** methodology, where strong language models (primarily GPT-4) act as automated judges to assess the quality of model responses. This approach eliminates the need for manual human evaluation while maintaining high correlation with human preferences.

**Key Characteristics:**
- **Multi-turn questions**: Tests conversation coherence across 2+ turns
- **Automated judging**: Uses GPT-4 or other strong LLMs as evaluators
- **Challenging question set**: Covers diverse domains and reasoning types
- **Scalable evaluation**: Enables rapid benchmarking of new models

**Sources:** [FastChat/README.md:237-240]()

## System Architecture

```mermaid
graph TB
    subgraph "Question Bank"
        QuestionSet["Question Set<br/>fastchat/llm_judge/data/"]
        Categories["8 Categories:<br/>Writing, Roleplay, Reasoning,<br/>Math, Coding, Extraction,<br/>STEM, Humanities"]
    end
    
    subgraph "Model Under Evaluation"
        Controller["FastChat Controller"]
        ModelWorker["Model Worker<br/>Target Model"]
    end
    
    subgraph "Response Generation"
        GenScript["gen_model_answer.py<br/>Generate Model Responses"]
        Answers["Model Answers<br/>JSON Format"]
    end
    
    subgraph "Judge Evaluation"
        JudgeScript["gen_judgment.py<br/>LLM-as-a-Judge"]
        JudgeModel["Judge Model<br/>GPT-4, GPT-3.5, or Claude"]
        JudgePrompts["Judge Prompts<br/>Single/Pairwise"]
    end
    
    subgraph "Results Processing"
        ShowScript["show_result.py<br/>Compute Scores"]
        Leaderboard["MT-bench Scores<br/>1-10 Scale"]
    end
    
    QuestionSet --> GenScript
    Categories --> QuestionSet
    Controller --> GenScript
    ModelWorker --> Controller
    GenScript --> Answers
    
    Answers --> JudgeScript
    JudgePrompts --> JudgeScript
    JudgeModel --> JudgeScript
    JudgeScript --> ShowScript
    ShowScript --> Leaderboard
    
    style GenScript fill:#e1f5ff,stroke:#333,stroke-width:2px
    style JudgeScript fill:#f0e1ff,stroke:#333,stroke-width:2px
    style ShowScript fill:#d4edda,stroke:#333,stroke-width:2px
```

**Diagram: MT-bench Evaluation Pipeline**

The MT-bench pipeline consists of three main stages:

1. **Response Generation**: Models generate responses to multi-turn questions
2. **Judge Evaluation**: Strong LLMs evaluate response quality
3. **Score Aggregation**: Final scores computed across categories

**Sources:** [FastChat/README.md:237-240]()

## Question Structure

MT-bench questions follow a multi-turn structure where each question consists of two or more related turns. The first turn establishes context, and subsequent turns build upon the conversation, testing the model's ability to maintain coherence and follow evolving instructions.

### Category Breakdown

| Category | Description | Example Focus |
|----------|-------------|---------------|
| **Writing** | Creative and practical writing tasks | Drafting emails, essays, stories |
| **Roleplay** | Character simulation and dialogue | Acting as specific personas |
| **Reasoning** | Logic and analytical thinking | Problem-solving, inference |
| **Math** | Mathematical problem-solving | Calculations, proofs, word problems |
| **Coding** | Programming tasks | Code generation, debugging |
| **Extraction** | Information retrieval from text | Summarization, data extraction |
| **STEM** | Science and technical knowledge | Physics, chemistry, engineering |
| **Humanities** | Arts, history, and culture | Literature, philosophy, history |

Each category contains multiple questions designed to test different aspects of model capability within that domain.

**Sources:** [FastChat/README.md:237-240]()

## Evaluation Pipeline Components

```mermaid
graph LR
    subgraph "Stage 1: Generation"
        Q["question.jsonl<br/>Multi-turn Questions"]
        G["gen_model_answer.py"]
        A["model_answer/[model].jsonl<br/>Model Responses"]
        
        Q --> G
        G --> A
    end
    
    subgraph "Stage 2: Judgment"
        A2["model_answer/[model].jsonl"]
        J["gen_judgment.py"]
        JP["prompt.jsonl<br/>Judge Instructions"]
        JM["GPT-4 API"]
        JR["model_judgment/[judge]/[model].jsonl"]
        
        A2 --> J
        JP --> J
        JM --> J
        J --> JR
    end
    
    subgraph "Stage 3: Scoring"
        JR2["model_judgment/*.jsonl"]
        S["show_result.py"]
        R["Final Scores<br/>Per Category & Overall"]
        
        JR2 --> S
        S --> R
    end
    
    A --> A2
    JR --> JR2
```

**Diagram: MT-bench File Flow**

**Sources:** [FastChat/README.md:240]()

### Stage 1: Response Generation

The `gen_model_answer.py` script generates model responses to the MT-bench question set. This script:

- Loads questions from the question bank
- Connects to FastChat workers or uses API endpoints
- Generates responses for each turn of each question
- Saves responses in JSONL format with conversation history

**Key Parameters:**
- `--model-path`: Path to model or model name
- `--model-id`: Identifier for organizing results
- `--num-gpus`: GPU allocation for generation
- `--max-new-token`: Maximum response length

The output format preserves conversation context, allowing the judge to evaluate both individual turns and overall coherence.

**Sources:** [FastChat/README.md:240]()

### Stage 2: Judge Evaluation

The `gen_judgment.py` script implements the LLM-as-a-judge evaluation. This component:

- Loads model responses from Stage 1
- Formats responses according to judge prompts
- Sends evaluation requests to judge models (GPT-4, Claude, etc.)
- Collects numeric ratings and explanations
- Handles both single-answer and pairwise comparison modes

**Judgment Modes:**

| Mode | Description | Use Case |
|------|-------------|----------|
| **Single-answer** | Judge rates one model's response | Absolute quality assessment |
| **Pairwise** | Judge compares two models' responses | Relative ranking |

The judge provides ratings on a 1-10 scale for each turn, along with textual explanations justifying the scores.

**Sources:** [FastChat/README.md:238-239]()

### Stage 3: Score Aggregation

The `show_result.py` script computes final MT-bench scores by:

- Parsing judgment files
- Averaging scores across turns
- Computing per-category scores
- Calculating overall benchmark scores
- Generating comparative tables

The final MT-bench score is typically reported as a single number (1-10 scale) representing average performance across all categories and turns.

**Sources:** [FastChat/README.md:240]()

## Running MT-bench

### Directory Structure

```
fastchat/llm_judge/
├── data/
│   ├── question.jsonl          # MT-bench questions
│   └── judge_prompts.jsonl     # Judge instructions
├── gen_model_answer.py         # Generate responses
├── gen_judgment.py             # Run judge evaluation
├── show_result.py              # Compute scores
└── README.md                   # Detailed instructions
```

### Basic Workflow

**Step 1: Generate Model Responses**

```bash
cd fastchat/llm_judge
python gen_model_answer.py \
    --model-path lmsys/vicuna-7b-v1.5 \
    --model-id vicuna-7b-v1.5
```

This creates responses in `data/mt_bench/model_answer/vicuna-7b-v1.5.jsonl`.

**Step 2: Generate Judgments**

```bash
python gen_judgment.py \
    --model-list vicuna-7b-v1.5 \
    --judge-model gpt-4 \
    --mode single
```

This evaluates responses using GPT-4 and saves judgments to `data/mt_bench/model_judgment/gpt-4/vicuna-7b-v1.5.jsonl`.

**Step 3: Display Results**

```bash
python show_result.py \
    --model-list vicuna-7b-v1.5 \
    --judge-model gpt-4
```

This outputs formatted scores for each category and overall benchmark performance.

**Sources:** [FastChat/README.md:240]()

## Judge Model Configuration

MT-bench supports multiple judge models for evaluation flexibility:

### Supported Judge Models

| Judge Model | Characteristics | Cost Consideration |
|-------------|----------------|-------------------|
| **gpt-4** | Highest quality judgments | Most expensive |
| **gpt-3.5-turbo** | Good quality, faster | Cost-effective |
| **claude-2** | Alternative perspective | API access required |
| **vicuna-13b** | Open-source option | Local deployment |

### Judge Prompt Engineering

The judge prompts are carefully designed to:
- Provide clear evaluation criteria
- Request numeric scores (1-10 scale)
- Demand explanation of ratings
- Maintain consistency across evaluations
- Minimize position bias in pairwise comparisons

The prompts are stored in `data/judge_prompts.jsonl` and can be customized for specific evaluation needs.

**Sources:** [FastChat/README.md:238-239]()

## Evaluation Modes

```mermaid
graph TB
    subgraph "Single-Answer Mode"
        Q1["Question + Turn 1"]
        R1["Model Response 1"]
        Q2["Question + Turn 2"]
        R2["Model Response 2"]
        Judge1["Judge Model"]
        Score1["Score: 7.5/10<br/>Explanation"]
        
        Q1 --> R1
        R1 --> Q2
        Q2 --> R2
        R1 --> Judge1
        R2 --> Judge1
        Judge1 --> Score1
    end
    
    subgraph "Pairwise Mode"
        QP["Same Question"]
        MA["Model A Response"]
        MB["Model B Response"]
        Judge2["Judge Model<br/>Comparison"]
        Result["Winner: Model A<br/>Reasoning"]
        
        QP --> MA
        QP --> MB
        MA --> Judge2
        MB --> Judge2
        Judge2 --> Result
    end
```

**Diagram: MT-bench Evaluation Modes**

### Single-Answer Evaluation

In single-answer mode, the judge evaluates each model's response independently against the question. This provides absolute quality scores useful for:
- Tracking model improvements over versions
- Identifying strengths and weaknesses by category
- Establishing baseline performance

### Pairwise Comparison

In pairwise mode, the judge compares two models' responses side-by-side. This provides relative rankings useful for:
- Determining which model is better overall
- Reducing absolute scoring bias
- Generating comparative leaderboards

**Sources:** [FastChat/README.md:238-239]()

## Result Interpretation

### Score Scale

MT-bench uses a 1-10 scale for scoring:

| Score Range | Quality Level | Description |
|-------------|---------------|-------------|
| 9-10 | Excellent | Near-perfect responses, comprehensive |
| 7-8 | Good | High quality with minor issues |
| 5-6 | Adequate | Acceptable but with notable limitations |
| 3-4 | Poor | Significant errors or incompleteness |
| 1-2 | Very Poor | Mostly incorrect or unusable |

### Output Format

The `show_result.py` script outputs scores in tabular format:

```
########## First turn ##########
                 score
model                 
vicuna-7b-v1.5    7.2

########## Second turn ##########
                 score
model                 
vicuna-7b-v1.5    6.8

########## Average ##########
                 score
model                 
vicuna-7b-v1.5    7.0
```

Scores are broken down by:
- Individual turns (Turn 1, Turn 2)
- Category-specific performance
- Overall average across all questions

**Sources:** [FastChat/README.md:240]()

## Integration with Leaderboard

MT-bench scores feed into the broader FastChat evaluation ecosystem:

```mermaid
graph LR
    MT["MT-bench<br/>Automated Evaluation"]
    Arena["Chatbot Arena<br/>Human Preferences"]
    ELO["ELO Analysis<br/>Combined Rankings"]
    Board["Public Leaderboard<br/>leaderboard_table.csv"]
    
    MT --> ELO
    Arena --> ELO
    ELO --> Board
    
    style MT fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Arena fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Board fill:#fff3cd,stroke:#333,stroke-width:2px
```

**Diagram: MT-bench in the Evaluation Ecosystem**

MT-bench provides:
- **Rapid evaluation**: Quick assessment without human annotation
- **Consistent metrics**: Reproducible scores across models
- **Detailed diagnostics**: Per-category performance analysis
- **Baseline comparisons**: Standard reference for new models

These scores complement human preference data from Chatbot Arena (see [Chatbot Arena](#6.1)) to generate comprehensive rankings in the ELO leaderboard (see [ELO Leaderboard](#6.3)).

**Sources:** [FastChat/README.md:15](), [FastChat/README.md:237-242](), [FastChat/docs/commands/leaderboard.md:1-16]()

## Advanced Usage

### Custom Question Sets

To evaluate models on custom questions:

1. Create a `custom_question.jsonl` file following the MT-bench format
2. Each line contains a JSON object with question turns
3. Run `gen_model_answer.py` with `--question-file custom_question.jsonl`

### Alternative Judge Models

To use different judge models:

```bash
python gen_judgment.py \
    --model-list vicuna-7b-v1.5 \
    --judge-model gpt-3.5-turbo \
    --mode single
```

Or use local models as judges (requires sufficient model capability):

```bash
python gen_judgment.py \
    --model-list vicuna-7b-v1.5 \
    --judge-model vicuna-33b \
    --mode single
```

### Batch Evaluation

To evaluate multiple models efficiently:

```bash
python gen_model_answer.py --model-list vicuna-7b vicuna-13b vicuna-33b
python gen_judgment.py --model-list vicuna-7b vicuna-13b vicuna-33b
python show_result.py --model-list vicuna-7b vicuna-13b vicuna-33b
```

**Sources:** [FastChat/README.md:240]()

## Limitations and Considerations

### Judge Model Bias

- **Position bias**: Judge may favor first or second responses in pairwise mode
- **Length bias**: Longer responses may receive higher scores
- **Style preference**: Judge inherits biases from training data

### Cost Considerations

Using GPT-4 as judge incurs API costs:
- Approximately 80-160 questions in full MT-bench
- 2 turns per question = 160-320 evaluations
- Cost varies by judge model and prompt length

### Correlation with Human Judgment

MT-bench scores show strong correlation with human preferences but are not perfect substitutes. The benchmark should be used alongside human evaluation for comprehensive assessment.

**Sources:** [FastChat/README.md:237-240]()

---

# Page: ELO Leaderboard

# ELO Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/arena.md](FastChat/docs/arena.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)

</details>



This document explains the ELO rating system used to rank Large Language Models (LLMs) in the Chatbot Arena, the data processing pipeline from battle logs to leaderboard generation, and the tools used to compute and publish model rankings.

**Scope**: This page covers the technical implementation of the ELO leaderboard system, including data collection, cleaning, statistical analysis, and output generation. For information about the Chatbot Arena battle interface and user interactions, see [Chatbot Arena](#6.1). For automated evaluation methods, see [MT-bench Evaluation](#6.2).

## Overview

The ELO Leaderboard is the primary ranking system for models in the Chatbot Arena. It converts crowdsourced human preferences from anonymous model battles into a single scalar rating for each model, allowing objective comparison across the 50+ models supported by the platform.

The system implements a Bradley-Terry model adapted from chess ELO ratings, processing thousands of battle logs daily to maintain up-to-date rankings that reflect real-world model performance on diverse user queries.

Sources: [FastChat/docs/arena.md:1-10](), [FastChat/docs/commands/leaderboard.md:1-16]()

## ELO Rating System

FastChat uses the **Bradley-Terry model** to compute ELO ratings from pairwise comparisons. Unlike traditional benchmarks that test models on fixed datasets, this approach leverages human preferences from real conversations, capturing aspects of model quality that automated metrics may miss (helpfulness, coherence, safety, etc.).

**Key Properties**:
- **Initial Rating**: All models start at a baseline ELO score (typically 1000)
- **Rating Updates**: After each battle, both models' ratings are adjusted based on the outcome and expected win probability
- **Zero-sum**: Winner gains points while loser loses points
- **Confidence Intervals**: Bootstrap sampling provides uncertainty estimates

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

## Data Pipeline Architecture

The leaderboard generation follows a three-stage pipeline:

```mermaid
graph LR
    subgraph "Stage 1: Data Collection"
        Arena["Chatbot Arena<br/>arena.lmsys.org"]
        GCS["Google Cloud Storage<br/>gs://fastchat_logs"]
        Arena -->|"Battle logs<br/>(user queries + votes)"| GCS
    end
    
    subgraph "Stage 2: Data Cleaning"
        Sync["gsutil rsync<br/>Download logs"]
        Clean["clean_battle_data.py<br/>Filter & validate"]
        CleanJSON["clean_battle_YYYYMMDD.json<br/>Processed data"]
        
        GCS --> Sync
        Sync --> Clean
        Clean --> CleanJSON
    end
    
    subgraph "Stage 3: ELO Analysis"
        ELO["elo_analysis.py<br/>Bradley-Terry model"]
        Results["elo_results_YYYYMMDD.pkl<br/>Rating data"]
        CSV["leaderboard_table.csv<br/>Public rankings"]
        
        CleanJSON --> ELO
        ELO --> Results
        ELO --> CSV
    end
    
    subgraph "Stage 4: Publication"
        Web["arena.lmsys.org<br/>Leaderboard page"]
        Research["Research outputs<br/>Papers & analysis"]
        
        CSV --> Web
        Results --> Research
    end
```

**Pipeline Stages**:
1. **Collection**: Battle logs accumulate in `gs://fastchat_logs` as users vote
2. **Cleaning**: `clean_battle_data.py` filters invalid data and standardizes format
3. **Analysis**: `elo_analysis.py` computes ratings using Bradley-Terry model
4. **Publication**: Results exported to CSV for web display and research

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

## Battle Data Collection

### Storage Format

Battle logs are stored in Google Cloud Storage with the following characteristics:

**Location**: `gs://fastchat_logs/`

**Log Structure**: Each battle record contains:
- **Timestamp**: When the battle occurred
- **Models**: Anonymous identifiers for Model A and Model B
- **User Query**: The prompt submitted by the user
- **Responses**: Generated text from both models
- **Vote**: User's preference (Model A, Model B, or Tie)
- **Metadata**: Session info, model parameters, conversation length

### Downloading Logs

The `gsutil` command-line tool synchronizes logs from Google Cloud Storage to local storage for processing:

```bash
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/
```

**Parameters**:
- `-m`: Multi-threaded/parallel copying for faster downloads
- `rsync -r`: Recursive synchronization, only downloading new/changed files
- Source: `gs://fastchat_logs` (cloud bucket)
- Destination: `~/fastchat_logs/` (local directory)

Sources: [FastChat/docs/commands/leaderboard.md:1-4]()

## Data Cleaning Process

### clean_battle_data.py

The cleaning script [fastchat/serve/monitor/clean_battle_data.py]() performs validation and standardization:

**Execution**:
```bash
cd ~/FastChat/fastchat/serve/monitor
python3 clean_battle_data.py
```

**Cleaning Operations**:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| **Duplicate Removal** | Eliminate repeated battles from same session | Hash-based deduplication |
| **Invalid Vote Filter** | Remove battles with malformed votes | Vote validation rules |
| **Language Filter** | Focus on specific languages if needed | Language detection |
| **Length Filter** | Remove conversations that are too short/long | Token counting |
| **Model Validation** | Ensure both models are registered | Model registry check |
| **Timestamp Validation** | Filter out-of-range dates | Date parsing |

**Output**: `clean_battle_YYYYMMDD.json` - A JSON file containing validated battle records

Sources: [FastChat/docs/commands/leaderboard.md:6-10]()

## ELO Analysis

### elo_analysis.py

The analysis script [fastchat/serve/monitor/elo_analysis.py]() implements the Bradley-Terry model and computes ELO ratings:

```mermaid
graph TB
    subgraph "Input Processing"
        Input["clean_battle_YYYYMMDD.json"]
        Parser["Parse battle records"]
        Input --> Parser
    end
    
    subgraph "Bradley-Terry Model"
        Init["Initialize ratings<br/>All models start at 1000"]
        Iterate["Iterative rating updates"]
        Converge["Convergence check"]
        
        Parser --> Init
        Init --> Iterate
        Iterate --> Converge
        Converge -->|"Not converged"| Iterate
    end
    
    subgraph "Statistical Analysis"
        Bootstrap["Bootstrap sampling<br/>1000+ iterations"]
        CI["Confidence intervals<br/>95% CI calculation"]
        
        Converge -->|"Converged"| Bootstrap
        Bootstrap --> CI
    end
    
    subgraph "Output Generation"
        PKL["elo_results_YYYYMMDD.pkl<br/>Complete rating data"]
        CSV["leaderboard_table.csv<br/>Public rankings"]
        Stats["Statistics JSON<br/>Win rates, battles"]
        
        CI --> PKL
        CI --> CSV
        CI --> Stats
    end
```

**Command**:
```bash
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Parameters**:
- `--clean-battle-file`: Path to cleaned battle data JSON
- Additional optional parameters may include bootstrap iterations, initial ratings, convergence thresholds

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

### Bradley-Terry Model Implementation

The Bradley-Terry model calculates the probability that model `i` beats model `j`:

```
P(i beats j) = rating_i / (rating_i + rating_j)
```

**Rating Update Formula**:
```
new_rating_i = old_rating_i + K * (actual_score - expected_score)
```

Where:
- `K`: Learning rate (typically 32 for chess, may vary for LLMs)
- `actual_score`: 1 for win, 0.5 for tie, 0 for loss
- `expected_score`: Calculated probability of winning

**Convergence**: The algorithm iterates through all battles multiple times until rating changes fall below a threshold.

### Bootstrap Confidence Intervals

To estimate uncertainty in ratings:

1. **Resampling**: Randomly sample battles with replacement (1000+ iterations)
2. **Recomputation**: Calculate ELO for each bootstrap sample
3. **Distribution**: Analyze the distribution of ratings across samples
4. **Intervals**: Report 95% confidence intervals (2.5th and 97.5th percentiles)

This provides statistical rigor, showing which rating differences are significant.

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

## Output Files and Formats

### elo_results_YYYYMMDD.pkl

**Format**: Python pickle file

**Contents**:
- Complete rating history for all models
- Bootstrap samples (1000+ rating computations)
- Confidence intervals (95% CI)
- Convergence metrics
- Metadata (date, parameters, number of battles)

**Usage**: This file is used for in-depth analysis, research papers, and historical tracking.

### leaderboard_table.csv

**Format**: CSV (Comma-Separated Values)

**Schema**:

| Column | Type | Description |
|--------|------|-------------|
| `rank` | Integer | Current ranking position |
| `model` | String | Model name/identifier |
| `elo_rating` | Float | Current ELO score |
| `ci_lower` | Float | Lower bound of 95% CI |
| `ci_upper` | Float | Upper bound of 95% CI |
| `num_battles` | Integer | Total battles for this model |
| `win_rate` | Float | Overall win rate (0.0-1.0) |
| `organization` | String | Model creator/organization |

**Example**:
```csv
rank,model,elo_rating,ci_lower,ci_upper,num_battles,win_rate,organization
1,gpt-4,1225.3,1218.7,1231.9,45632,0.687,OpenAI
2,claude-2,1198.5,1192.1,1204.8,38291,0.652,Anthropic
3,vicuna-33b-v1.3,1089.2,1083.5,1094.9,29847,0.543,LMSYS
```

**Publication**: This CSV is uploaded to the Chatbot Arena website for public display.

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

### Statistics JSON

Additional statistics may be exported in JSON format:

```json
{
  "date": "2023-05-23",
  "total_battles": 156834,
  "total_models": 52,
  "date_range": {
    "start": "2023-03-01",
    "end": "2023-05-23"
  },
  "top_models": [...],
  "battle_counts": {...},
  "win_matrix": {...}
}
```

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

## Code Organization

```mermaid
graph TB
    subgraph "fastchat/serve/monitor/"
        Clean["clean_battle_data.py<br/>Data cleaning pipeline"]
        ELO["elo_analysis.py<br/>ELO computation engine"]
        Utils["monitor_utils.py<br/>Shared utilities"]
    end
    
    subgraph "Data Directories"
        Logs["~/fastchat_logs/<br/>Raw battle logs"]
        Cleaned["clean_battle_*.json<br/>Processed data"]
        Results["elo_results_*.pkl<br/>Rating outputs"]
        Public["leaderboard_table.csv<br/>Public rankings"]
    end
    
    subgraph "External Storage"
        GCS["gs://fastchat_logs<br/>Google Cloud Storage"]
    end
    
    GCS -->|"gsutil rsync"| Logs
    Logs --> Clean
    Utils -.->|"Import"| Clean
    Utils -.->|"Import"| ELO
    Clean --> Cleaned
    Cleaned --> ELO
    ELO --> Results
    ELO --> Public
```

**Key Modules**:

1. **[fastchat/serve/monitor/clean_battle_data.py]()**
   - Entry point for data cleaning
   - Implements filtering logic
   - Outputs cleaned JSON files

2. **[fastchat/serve/monitor/elo_analysis.py]()**
   - Implements Bradley-Terry model
   - Performs bootstrap sampling
   - Generates leaderboard outputs

3. **[fastchat/serve/monitor/monitor_utils.py]()** (if exists)
   - Shared utility functions
   - Common data structures
   - Configuration management

Sources: [FastChat/docs/commands/leaderboard.md:6-15]()

## Workflow Commands

### Complete Leaderboard Generation

To generate a fresh leaderboard from scratch:

```bash
# Step 1: Download latest battle logs from Google Cloud Storage
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/

# Step 2: Navigate to monitoring tools directory
cd ~/FastChat/fastchat/serve/monitor

# Step 3: Clean and validate battle data
python3 clean_battle_data.py

# Step 4: Run ELO analysis on cleaned data
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Notes**:
- Replace `20230523` with actual date generated by cleaning script
- Requires Google Cloud credentials for `gsutil` access
- Analysis may take several minutes for large datasets (100K+ battles)
- Results are written to current directory

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

### Automation

For continuous leaderboard updates, the pipeline can be automated:

```bash
#!/bin/bash
# update_leaderboard.sh - Daily leaderboard refresh

DATE=$(date +%Y%m%d)

# Download logs
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/

# Clean data
cd ~/FastChat/fastchat/serve/monitor
python3 clean_battle_data.py

# Find latest cleaned file
CLEAN_FILE=$(ls -t clean_battle_*.json | head -1)

# Run ELO analysis
python3 elo_analysis.py --clean-battle-file $CLEAN_FILE

# Upload results to web server (example)
# cp leaderboard_table.csv /var/www/arena/
```

This script can be scheduled via `cron` for daily execution.

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

## Data Flow Summary

```mermaid
flowchart LR
    A["User votes in<br/>Chatbot Arena"] --> B["Battle log written to<br/>gs://fastchat_logs"]
    B --> C["gsutil rsync<br/>downloads logs"]
    C --> D["clean_battle_data.py<br/>validates data"]
    D --> E["clean_battle_*.json<br/>processed battles"]
    E --> F["elo_analysis.py<br/>computes ratings"]
    F --> G["elo_results_*.pkl<br/>full statistics"]
    F --> H["leaderboard_table.csv<br/>public rankings"]
    H --> I["arena.lmsys.org<br/>displays leaderboard"]
    G --> J["Research & analysis"]
```

**Key Characteristics**:
- **Asynchronous**: Logs accumulate continuously; analysis runs periodically
- **Incremental**: Only new logs need to be downloaded between runs
- **Reproducible**: Same input data always produces same ELO scores
- **Scalable**: Bradley-Terry model handles 50+ models efficiently
- **Transparent**: All data and code are open for community inspection

Sources: [FastChat/docs/commands/leaderboard.md:1-16]()

## Integration with Chatbot Arena

The ELO Leaderboard is tightly integrated with the Chatbot Arena system:

1. **Data Source**: Every battle in the arena generates a log entry
2. **Real-time Updates**: Leaderboard refreshes daily/weekly as new battles accumulate
3. **Model Selection**: Popular models on the leaderboard attract more battles
4. **Feedback Loop**: Rankings inform which models should be prioritized for arena deployment

For details on the battle interface and voting mechanism, see [Chatbot Arena](#6.1).

Sources: [FastChat/docs/arena.md:1-10]()

## Statistical Considerations

### Sample Size Requirements

- **Minimum Battles**: Each model should have 100+ battles for reliable ratings
- **Confidence Intervals**: Wider CIs indicate insufficient data
- **New Models**: Start with provisional ratings, stabilize after ~500 battles

### Rating Interpretation

| ELO Difference | Win Probability | Interpretation |
|----------------|-----------------|----------------|
| 0 | 50% | Equal strength |
| 100 | 64% | Moderate advantage |
| 200 | 76% | Strong advantage |
| 400 | 91% | Dominant performance |

### Limitations

- **Query Distribution**: Ratings reflect the specific queries users ask in the arena
- **Language Bias**: Predominantly English queries may not reflect multilingual performance
- **Temporal Drift**: Model rankings may change as user expectations evolve
- **Strategic Voting**: Assumes honest voting; adversarial voting could skew results

Sources: [FastChat/docs/commands/leaderboard.md:12-15]()

## Comparison with Other Evaluation Methods

The ELO Leaderboard complements other evaluation approaches:

| Method | Strengths | Limitations | Use Case |
|--------|-----------|-------------|----------|
| **ELO Leaderboard** | Human preferences, real queries, crowdsourced | Slow, expensive, subject to bias | Overall quality ranking |
| **MT-bench** (see [#6.2](#6.2)) | Automated, fast, reproducible | Fixed test set, may miss nuances | Development benchmarking |
| **Academic Benchmarks** | Standardized, comparable | May not reflect real use | Research comparison |

The ELO system's key advantage is capturing **real-world performance** on diverse, unpredictable queries from actual users, rather than curated test sets.

Sources: [FastChat/docs/arena.md:1-10]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docker/Dockerfile](FastChat/docker/Dockerfile)
- [FastChat/docker/docker-compose.yml](FastChat/docker/docker-compose.yml)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)

</details>



This page provides comprehensive guidance for deploying FastChat in various environments. It covers containerized deployment using Docker, multi-node GPU cluster setup, and production deployment considerations. For information about the core architecture of FastChat components, see [Core Architecture](#3). For development setup, see [Development Setup](#10.1).

## Overview

FastChat supports multiple deployment topologies, from single-container development setups to distributed multi-node GPU clusters serving multiple models. All deployment methods share the same three-tier architecture:

1. **Controller** - Central orchestrator managing worker registration and request routing
2. **Model Workers** - Compute nodes hosting models and handling inference requests
3. **API/Web Servers** - User-facing interfaces exposing OpenAI-compatible APIs or web UIs

The deployment strategy depends on:
- Available hardware (single GPU, multi-GPU, multi-node cluster)
- Scale requirements (number of concurrent users, models served)
- Infrastructure constraints (containerized vs. bare metal, cloud vs. on-premises)

## Deployment Architecture

The following diagram shows the standard deployment topology with network ports and component relationships:

```mermaid
graph TB
    subgraph "External Traffic"
        Users["Users"]
        APIClients["API Clients<br/>(OpenAI SDK, cURL)"]
    end
    
    subgraph "Frontend Layer"
        APIServer["fastchat.serve.openai_api_server<br/>Port 8000<br/>--controller-address"]
        WebServer["fastchat.serve.gradio_web_server<br/>Port 7860<br/>--controller-url"]
    end
    
    subgraph "Control Plane"
        Controller["fastchat.serve.controller<br/>Port 21001<br/>--host 0.0.0.0"]
    end
    
    subgraph "Data Plane - Worker Nodes"
        Worker1["fastchat.serve.model_worker<br/>Port 21002<br/>--worker-address<br/>--controller-address"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>Port 31000-31003<br/>CUDA_VISIBLE_DEVICES"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>Multiple Models<br/>--limit flag"]
    end
    
    subgraph "Model Storage"
        HFCache["~/.cache/huggingface<br/>Model Weights"]
    end
    
    Users --> WebServer
    APIClients --> APIServer
    
    APIServer -->|"HTTP"| Controller
    WebServer -->|"HTTP"| Controller
    
    Controller -->|"RPC"| Worker1
    Controller -->|"RPC"| VLLMWorker
    Controller -->|"RPC"| MultiWorker
    
    Worker1 -.->|"loads"| HFCache
    VLLMWorker -.->|"loads"| HFCache
    MultiWorker -.->|"loads"| HFCache
```

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

### Component Communication

| Component | Default Port | Configuration Flag | Purpose |
|-----------|-------------|-------------------|---------|
| `controller` | 21001 | `--port 21001` | Worker registration and request routing |
| `model_worker` | 21002 | `--port 21002` | Standard model serving |
| `vllm_worker` | 31000-31003 | `--port 31000` | High-performance vLLM serving |
| `openai_api_server` | 8000 | `--port 8000` | OpenAI-compatible REST API |
| `gradio_web_server` | 7860 | `--server-port 7860` | Interactive web interface |

Workers register with the controller using the `--controller-address` flag, providing their own address via `--worker-address`. The controller maintains a registry of available workers and their hosted models.

Sources: [FastChat/docker/docker-compose.yml:10-34](), [FastChat/docs/commands/local_cluster.md:4-33]()

## Docker Deployment

Docker deployment containerizes all FastChat components, simplifying dependency management and enabling consistent deployments across environments. The official Docker setup uses `docker-compose` to orchestrate three services.

### Docker Image

The FastChat Docker image is built from the following configuration:

**Base Image**: `nvidia/cuda:11.7.1-runtime-ubuntu20.04`

The Dockerfile performs these steps:
1. Installs Python 3.9 and pip
2. Installs `fschat` package via pip

Sources: [FastChat/docker/Dockerfile:1-6]()

### Docker Compose Configuration

The `docker-compose.yml` defines a three-service architecture:

```mermaid
graph LR
    subgraph "Docker Compose Services"
        ControllerSvc["fastchat-controller<br/>Container<br/>Port 21001:21001"]
        WorkerSvc["fastchat-model-worker<br/>Container<br/>GPU Required<br/>Volume: huggingface:/root/.cache/huggingface"]
        APISvc["fastchat-api-server<br/>Container<br/>Port 8000:8000"]
    end
    
    subgraph "Host System"
        Port21001["Host Port 21001"]
        Port8000["Host Port 8000"]
        GPU["NVIDIA GPU"]
    end
    
    subgraph "Docker Volumes"
        HFVol["huggingface volume<br/>(persistent model cache)"]
    end
    
    Port21001 --> ControllerSvc
    Port8000 --> APISvc
    GPU -.->|"nvidia driver"| WorkerSvc
    HFVol --> WorkerSvc
    
    APISvc -->|"http://fastchat-controller:21001"| ControllerSvc
    WorkerSvc -->|"http://fastchat-controller:21001"| ControllerSvc
```

Sources: [FastChat/docker/docker-compose.yml:1-37]()

### Service Definitions

#### Controller Service

The controller runs with the following configuration:

```yaml
entrypoint: ["python3.9", "-m", "fastchat.serve.controller", 
             "--host", "0.0.0.0", "--port", "21001"]
ports:
  - "21001:21001"
```

The `--host 0.0.0.0` flag makes the controller accessible to other containers in the Docker network.

Sources: [FastChat/docker/docker-compose.yml:4-11]()

#### Model Worker Service

The model worker service includes GPU support and environment variable configuration:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
volumes:
  - huggingface:/root/.cache/huggingface
entrypoint: ["python3.9", "-m", "fastchat.serve.model_worker",
             "--model-names", "${FASTCHAT_WORKER_MODEL_NAMES:-vicuna-7b-v1.3}",
             "--model-path", "${FASTCHAT_WORKER_MODEL_PATH:-lmsys/vicuna-7b-v1.3}",
             "--worker-address", "http://fastchat-model-worker:21002",
             "--controller-address", "http://fastchat-controller:21001",
             "--host", "0.0.0.0", "--port", "21002"]
```

**Key configuration points**:
- `deploy.resources.reservations.devices` requests one NVIDIA GPU
- `volumes` mounts a persistent volume for Hugging Face model cache (avoids re-downloading)
- `FASTCHAT_WORKER_MODEL_NAMES` and `FASTCHAT_WORKER_MODEL_PATH` environment variables allow model customization
- `--worker-address` uses the Docker service name `fastchat-model-worker` for internal networking

Sources: [FastChat/docker/docker-compose.yml:12-26]()

#### API Server Service

The API server exposes the OpenAI-compatible REST API:

```yaml
ports:
  - "8000:8000"
entrypoint: ["python3.9", "-m", "fastchat.serve.openai_api_server",
             "--controller-address", "http://fastchat-controller:21001",
             "--host", "0.0.0.0", "--port", "8000"]
```

The API server connects to the controller using the internal Docker network address.

Sources: [FastChat/docker/docker-compose.yml:27-34]()

### Docker Deployment Steps

1. **Set environment variables** (optional):
   ```bash
   export FASTCHAT_WORKER_MODEL_NAMES="your-model-name"
   export FASTCHAT_WORKER_MODEL_PATH="path/to/model"
   ```

2. **Build and start services**:
   ```bash
   cd FastChat/docker
   docker-compose up -d
   ```

3. **Verify services**:
   ```bash
   docker-compose ps
   docker-compose logs fastchat-controller
   docker-compose logs fastchat-model-worker
   ```

4. **Test the deployment**:
   ```bash
   curl http://localhost:8000/v1/models
   ```

Sources: [FastChat/docker/docker-compose.yml:1-37]()

## Local GPU Cluster Deployment

For production deployments with multiple GPUs and nodes, FastChat supports distributed multi-node clusters. This setup allows horizontal scaling by adding worker nodes and load balancing across multiple models.

### Multi-Node Architecture

The following diagram shows a typical four-node cluster configuration:

```mermaid
graph TB
    subgraph "Node-01 (Controller + Workers)"
        N1Controller["controller<br/>Port 10002<br/>--host 0.0.0.0"]
        N1W1["vllm_worker<br/>vicuna-13b<br/>GPU 0 Port 31000<br/>CUDA_VISIBLE_DEVICES=0"]
        N1W2["vllm_worker<br/>vicuna-13b<br/>GPU 1 Port 31001<br/>CUDA_VISIBLE_DEVICES=1"]
        N1W3["vllm_worker<br/>vicuna-33b<br/>GPU 2,3 Port 31002<br/>CUDA_VISIBLE_DEVICES=2,3<br/>--num-gpus 2"]
    end
    
    subgraph "Node-02 (Workers)"
        N2W1["vllm_worker<br/>llama-2-13b-chat<br/>GPU 0 Port 31000"]
        N2W2["vllm_worker<br/>llama-2-13b-chat<br/>GPU 1 Port 31001"]
        N2W3["vllm_worker<br/>llama-2-7b-chat<br/>GPU 2 Port 31002"]
        N2W4["vllm_worker<br/>wizardlm-13b<br/>GPU 3 Port 31003"]
    end
    
    subgraph "Node-03 (Workers)"
        N3W1["vllm_worker<br/>mpt-30b-chat<br/>GPU 0,1 Port 31000<br/>--num-gpus 2"]
        N3W2["vllm_worker<br/>guanaco-33b<br/>GPU 2,3 Port 31002<br/>--num-gpus 2"]
    end
    
    subgraph "Node-04 (Multi-Model Workers)"
        N4W1["multi_model_worker<br/>RWKV-4, fastchat-t5<br/>GPU 0 Port 31000"]
        N4W2["multi_model_worker<br/>oasst-pythia, mpt-7b<br/>GPU 1 Port 31001"]
        N4W3["multi_model_worker<br/>vicuna-7b, chatglm-6b<br/>GPU 2 Port 31002"]
        N4W4["vllm_worker<br/>alpaca-13b<br/>GPU 3 Port 31003"]
    end
    
    N1W1 -.->|"--controller http://node-01:10002"| N1Controller
    N1W2 -.->|"--controller http://node-01:10002"| N1Controller
    N1W3 -.->|"--controller http://node-01:10002"| N1Controller
    
    N2W1 -.->|"--controller http://node-01:10002"| N1Controller
    N2W2 -.->|"--controller http://node-01:10002"| N1Controller
    N2W3 -.->|"--controller http://node-01:10002"| N1Controller
    N2W4 -.->|"--controller http://node-01:10002"| N1Controller
    
    N3W1 -.->|"--controller http://node-01:10002"| N1Controller
    N3W2 -.->|"--controller http://node-01:10002"| N1Controller
    
    N4W1 -.->|"--controller http://node-01:10002"| N1Controller
    N4W2 -.->|"--controller http://node-01:10002"| N1Controller
    N4W3 -.->|"--controller http://node-01:10002"| N1Controller
    N4W4 -.->|"--controller http://node-01:10002"| N1Controller
```

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

### Node-01: Controller + Workers

**Start Controller**:
```bash
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

The controller must use `--host 0.0.0.0` to accept connections from remote nodes.

**Start Workers**:

Single GPU per worker:
```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker-address http://$(hostname):31001
```

Multi-GPU worker (for larger models):
```bash
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

**Key parameters**:
- `CUDA_VISIBLE_DEVICES` - Selects which GPUs the worker can access
- `--controller` - Controller endpoint (must include hostname/IP for remote access)
- `--worker-address` - Worker's own address for controller registration (uses `$(hostname)` for dynamic resolution)
- `--num-gpus` - For models requiring tensor parallelism across multiple GPUs

Sources: [FastChat/docs/commands/local_cluster.md:1-11]()

### Node-02: Worker Nodes

Worker nodes run only worker processes, connecting to the controller on node-01:

```bash
# Llama-2 workers
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker-address http://$(hostname):31001 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# Additional model variants
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-7b-chat-hf \
  --model-name llama-2-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path WizardLM/WizardLM-13B-V1.1 \
  --model-name wizardlm-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31003 \
  --worker-address http://$(hostname):31003
```

**Note**: The `--tokenizer` flag allows using a different tokenizer than the model's default, useful for models with tokenizer compatibility issues.

Sources: [FastChat/docs/commands/local_cluster.md:13-19]()

### Node-03: Large Model Workers

Node-03 hosts larger models requiring multi-GPU parallelism:

```bash
# MPT-30B across 2 GPUs
python3 -m fastchat.serve.vllm_worker \
  --model-path mosaicml/mpt-30b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker-address http://$(hostname):31000 \
  --num-gpus 2

# Guanaco-33B across 2 GPUs
python3 -m fastchat.serve.vllm_worker \
  --model-path timdettmers/guanaco-33b-merged \
  --model-name guanaco-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2 \
  --tokenizer hf-internal-testing/llama-tokenizer
```

Sources: [FastChat/docs/commands/local_cluster.md:21-25]()

### Node-04: Multi-Model Workers

The `multi_model_worker` allows serving multiple models on a single GPU with request limits:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path ~/model_weights/RWKV-4-Raven-14B-v12-Eng98%25-Other2%25-20230523-ctx8192.pth \
  --model-name RWKV-4-Raven-14B \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --model-name fastchat-t5-3b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31000 \
  --worker http://$(hostname):31000 \
  --limit 4

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.multi_model_worker \
  --model-path OpenAssistant/oasst-sft-4-pythia-12b-epoch-3.5 \
  --model-name oasst-pythia-12b \
  --model-path mosaicml/mpt-7b-chat \
  --model-name mpt-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31001 \
  --worker http://$(hostname):31001 \
  --limit 4

CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4
```

**Multi-model configuration**:
- Multiple `--model-path` and `--model-name` pairs can be specified
- `--limit` flag sets the maximum concurrent requests per model
- Models share GPU memory, so choose models that fit together

Sources: [FastChat/docs/commands/local_cluster.md:27-33]()

### Testing the Cluster

Verify the cluster setup using the test utility:

```bash
python3 -m fastchat.serve.test_message \
  --model vicuna-13b \
  --controller http://localhost:10002
```

This sends a test message to the specified model through the controller, verifying the entire request path.

Sources: [FastChat/docs/commands/local_cluster.md:35-38]()

## Command-Line Flags Reference

### Common Worker Flags

| Flag | Required | Description | Example |
|------|----------|-------------|---------|
| `--controller-address` | Yes | Controller HTTP endpoint | `http://node-01:10002` |
| `--worker-address` | Yes | Worker's own address for registration | `http://$(hostname):31000` |
| `--model-path` | Yes | HuggingFace model path or local directory | `lmsys/vicuna-13b-v1.5` |
| `--model-name` | No | Model name for client requests (defaults to model path) | `vicuna-13b` |
| `--host` | No | Bind address (default: 127.0.0.1) | `0.0.0.0` |
| `--port` | No | Worker port (default: 21002) | `31000` |
| `--num-gpus` | No | Number of GPUs for tensor parallelism | `2` |
| `--tokenizer` | No | Override tokenizer path | `meta-llama/Llama-2-7b-chat-hf` |

### vLLM Worker Specific Flags

vLLM workers support additional performance optimization flags. See [vLLM Integration](#4.5) for details.

### Multi-Model Worker Specific Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--limit` | Max concurrent requests per model | `4` |
| `--worker` | Worker address (different syntax than standard worker) | `http://$(hostname):31000` |

Multiple model pairs are specified by repeating `--model-path` and `--model-name` flags.

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

## Production Deployment Considerations

### Network Configuration

**Port Requirements**:
- Controller: 1 port (default 21001 or 10002 in cluster examples)
- Workers: 1 port per worker process
- API Server: 1 port (default 8000)
- Web Server: 1 port (default 7860)

**Firewall Rules**:
- Workers must reach the controller
- API/Web servers must reach the controller
- External clients must reach API/Web servers
- Inter-worker communication not required (communication only through controller)

### Resource Allocation

**Memory Requirements**:
| Model Size | GPU Memory (FP16) | GPU Memory (GPTQ 4-bit) | CPU Memory |
|------------|------------------|------------------------|------------|
| 7B | ~14 GB | ~4 GB | ~20 GB |
| 13B | ~26 GB | ~8 GB | ~30 GB |
| 33B | ~66 GB | ~20 GB | ~70 GB |

Add 2-4 GB overhead for vLLM's PagedAttention KV cache.

**GPU Utilization**:
- Use `CUDA_VISIBLE_DEVICES` to isolate workers
- Multi-GPU models require `--num-gpus` flag
- vLLM workers provide better throughput than standard workers
- Multi-model workers optimize memory for multiple small models

### High Availability

**Controller Redundancy**:
The controller is a single point of failure. For production:
1. Deploy controller on a reliable node
2. Implement health checks and automatic restart
3. Workers will reconnect automatically on controller restart

**Worker Scaling**:
- Add workers dynamically without restarting controller
- Multiple workers can serve the same model (controller load balances)
- Workers register on startup and de-register on shutdown

**Model Replication**:
Deploy multiple workers with the same `--model-name` for horizontal scaling:
```bash
# Node-01
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
  --controller http://controller:10002 --port 31000

# Node-02
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
  --controller http://controller:10002 --port 31000
```

The controller distributes requests across both workers.

### Monitoring and Logging

**Worker Health**:
Workers send periodic heartbeats to the controller. Monitor controller logs for worker registration/deregistration events.

**Request Metrics**:
- Controller logs all routing decisions
- Workers log inference latency and throughput
- API server logs HTTP request statistics

**Log Locations**:
- Console output (stdout/stderr) for all components
- Use Docker logs for containerized deployments: `docker-compose logs -f`

### Security Considerations

**Network Isolation**:
- Controllers and workers should be on private networks
- Only API/Web servers need public exposure
- Use reverse proxy (nginx) for TLS termination and rate limiting

**Authentication**:
The OpenAI-compatible API server does not include built-in authentication. Implement authentication at the reverse proxy level or use API keys via custom middleware.

**Model Access Control**:
Workers load models from HuggingFace Hub or local filesystem. Ensure proper access controls on model weights and API tokens for private models.

### Performance Optimization

**vLLM Workers**:
Use `vllm_worker` instead of `model_worker` for 2-10x higher throughput on supported models. See [vLLM Integration](#4.5).

**Quantization**:
Deploy quantized models (GPTQ, AWQ) to reduce memory and increase batch size. See [Model Quantization](#4.4).

**Batch Processing**:
- vLLM automatically batches concurrent requests
- Standard workers process requests sequentially
- Use multiple worker replicas for parallelism

**Connection Pooling**:
For API clients, use persistent HTTP connections and connection pooling to reduce latency.

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

## Deployment Workflow Summary

The following diagram summarizes the deployment decision tree:

```mermaid
graph TD
    Start["Deployment Planning"]
    
    Start --> Q1{"Single Node<br/>or Multi-Node?"}
    
    Q1 -->|"Single Node"| Q2{"Container or<br/>Bare Metal?"}
    Q1 -->|"Multi-Node"| BareMetal["Bare Metal Setup<br/>Required"]
    
    Q2 -->|"Container"| Docker["Docker Compose<br/>FastChat/docker/docker-compose.yml<br/>- Build image<br/>- Configure env vars<br/>- Start services"]
    
    Q2 -->|"Bare Metal"| Manual["Manual Setup<br/>- Install Python 3.9+<br/>- pip install fschat<br/>- Start controller<br/>- Start workers<br/>- Start API server"]
    
    BareMetal --> Cluster["GPU Cluster Setup<br/>FastChat/docs/commands/local_cluster.md<br/>- Start controller on node-01<br/>- Start workers on all nodes<br/>- Configure network connectivity"]
    
    Docker --> Test["Testing"]
    Manual --> Test
    Cluster --> Test
    
    Test --> Verify["Verify Deployment<br/>- Check controller logs<br/>- Test API endpoints<br/>- Monitor worker health"]
    
    Verify --> Prod{"Production?"}
    
    Prod -->|"Yes"| ProdSetup["Production Hardening<br/>- Configure monitoring<br/>- Set up logging<br/>- Implement HA<br/>- Configure security"]
    
    Prod -->|"No"| Complete["Deployment Complete"]
    ProdSetup --> Complete
```

Sources: [FastChat/docker/docker-compose.yml:1-37](), [FastChat/docs/commands/local_cluster.md:1-39]()

---

For detailed information about specific deployment components:
- Controller architecture: [Controller](#3.1)
- Worker types and configuration: [Model Workers](#3.2)
- API server endpoints: [OpenAI-Compatible API Server](#3.3)
- Docker image customization: [Development Setup](#10.1)
- Production scaling strategies: [Production Best Practices](#7.3)

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docker/Dockerfile](FastChat/docker/Dockerfile)
- [FastChat/docker/docker-compose.yml](FastChat/docker/docker-compose.yml)

</details>



## Purpose and Scope

This document covers deploying FastChat using Docker containers and Docker Compose. The Docker deployment method provides an isolated, reproducible environment for running the FastChat distributed serving architecture with GPU support. This page focuses specifically on containerized deployment using the provided `Dockerfile` and `docker-compose.yml` configuration files.

For multi-node GPU cluster deployment without Docker, see [Local GPU Cluster](#7.2). For production optimization and monitoring strategies, see [Production Best Practices](#7.3).

## Overview

FastChat provides a Docker-based deployment that packages all three core services into separate containers: the controller, model worker, and OpenAI-compatible API server. The deployment uses Docker Compose to orchestrate these services with appropriate networking, GPU access, and volume mounts.

The Docker setup is located in the `docker/` directory and consists of:
- **Dockerfile**: Base image definition with CUDA support and FastChat installation
- **docker-compose.yml**: Multi-container orchestration configuration

**Sources:** [docker/Dockerfile:1-6](), [docker/docker-compose.yml:1-37]()

## Container Architecture

The following diagram shows how the three Docker services are configured and interconnected:

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "fastchat-controller Container"
            Controller["python3.9 -m fastchat.serve.controller<br/>--host 0.0.0.0<br/>--port 21001"]
            ControllerPort["Exposed Port<br/>21001:21001"]
        end
        
        subgraph "fastchat-model-worker Container"
            Worker["python3.9 -m fastchat.serve.model_worker<br/>--model-names $FASTCHAT_WORKER_MODEL_NAMES<br/>--model-path $FASTCHAT_WORKER_MODEL_PATH<br/>--worker-address http://fastchat-model-worker:21002<br/>--controller-address http://fastchat-controller:21001<br/>--host 0.0.0.0<br/>--port 21002"]
            GPU["NVIDIA GPU<br/>count: 1<br/>capability: gpu"]
            HFVolume["Volume Mount<br/>huggingface:/root/.cache/huggingface"]
        end
        
        subgraph "fastchat-api-server Container"
            APIServer["python3.9 -m fastchat.serve.openai_api_server<br/>--controller-address http://fastchat-controller:21001<br/>--host 0.0.0.0<br/>--port 8000"]
            APIPort["Exposed Port<br/>8000:8000"]
        end
        
        Worker -->|"Registers with"| Controller
        APIServer -->|"Routes through"| Controller
        GPU -.->|"Allocated to"| Worker
        HFVolume -.->|"Mounted in"| Worker
    end
    
    Client["External Clients<br/>OpenAI SDK, curl"] -->|"Port 8000"| APIPort
    Admin["Admin Interface"] -->|"Port 21001"| ControllerPort
    
    APIPort --> APIServer
    ControllerPort --> Controller
```

**Sources:** [docker/docker-compose.yml:3-37]()

## Dockerfile

The base image is built on NVIDIA CUDA 11.7.1 runtime with Ubuntu 20.04, providing GPU support for model inference. The image setup includes:

| Step | Component | Purpose |
|------|-----------|---------|
| Base Image | `nvidia/cuda:11.7.1-runtime-ubuntu20.04` | Provides CUDA runtime for GPU acceleration |
| System Packages | `python3.9`, `python3.9-distutils`, `curl` | Python runtime and package management tools |
| Pip Installation | `get-pip.py` from bootstrap.pypa.io | Latest pip package manager |
| FastChat Package | `pip3 install fschat` | Core FastChat library and dependencies |

The Dockerfile is minimal and focuses on installing FastChat from PyPI rather than building from source, making it suitable for running released versions.

**Sources:** [docker/Dockerfile:1-6]()

## Service Configuration

### Controller Service

The `fastchat-controller` service runs the central controller that manages model worker registration and request routing:

```yaml
fastchat-controller:
  ports: "21001:21001"
  entrypoint: python3.9 -m fastchat.serve.controller --host 0.0.0.0 --port 21001
```

- **Port Binding**: Exposes port 21001 to the host for external controller access
- **Host Binding**: `--host 0.0.0.0` allows connections from other containers
- **No GPU**: Controller performs routing logic and does not require GPU resources

**Sources:** [docker/docker-compose.yml:4-11]()

### Model Worker Service

The `fastchat-model-worker` service hosts the actual language models and performs inference:

```yaml
fastchat-model-worker:
  volumes: huggingface:/root/.cache/huggingface
  deploy.resources.reservations.devices:
    - driver: nvidia
      count: 1
      capabilities: [gpu]
  entrypoint: python3.9 -m fastchat.serve.model_worker [arguments]
```

Key configuration elements:

| Setting | Value | Purpose |
|---------|-------|---------|
| `--model-names` | `${FASTCHAT_WORKER_MODEL_NAMES:-vicuna-7b-v1.3}` | Model identifier for controller registration |
| `--model-path` | `${FASTCHAT_WORKER_MODEL_PATH:-lmsys/vicuna-7b-v1.3}` | Hugging Face model repository path |
| `--worker-address` | `http://fastchat-model-worker:21002` | Worker's own network address |
| `--controller-address` | `http://fastchat-controller:21001` | Controller endpoint for registration |
| GPU Allocation | 1 NVIDIA GPU | Required for model inference |
| Volume Mount | `huggingface:/root/.cache/huggingface` | Persists downloaded model weights |

The environment variables provide defaults (`vicuna-7b-v1.3`) but can be overridden at runtime to load different models.

**Sources:** [docker/docker-compose.yml:12-26]()

### API Server Service

The `fastchat-api-server` service exposes the OpenAI-compatible REST API:

```yaml
fastchat-api-server:
  ports: "8000:8000"
  entrypoint: python3.9 -m fastchat.serve.openai_api_server
              --controller-address http://fastchat-controller:21001
              --host 0.0.0.0 --port 8000
```

- **Port Binding**: Exposes port 8000 to the host for API access
- **Controller Connection**: Routes all requests through the controller
- **No GPU**: API server handles HTTP/REST logic only

**Sources:** [docker/docker-compose.yml:27-34]()

## Container Network Flow

The following diagram illustrates the request flow and inter-container communication:

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "fastchat-api-server<br/>:8000"
    participant Controller as "fastchat-controller<br/>:21001"
    participant Worker as "fastchat-model-worker<br/>:21002"
    participant GPU as "NVIDIA GPU"
    participant Volume as "huggingface volume"
    
    Note over Worker,Volume: Startup: Load model from cache or download
    Worker->>Volume: Read model weights
    Worker->>Controller: Register worker with model info
    Controller-->>Worker: Registration confirmed
    
    Client->>APIServer: POST /v1/chat/completions
    APIServer->>Controller: Request available worker
    Controller-->>APIServer: Return worker address
    APIServer->>Worker: Forward inference request
    Worker->>GPU: Execute model inference
    GPU-->>Worker: Generated tokens
    Worker-->>APIServer: Inference response
    APIServer-->>Client: JSON response
```

**Sources:** [docker/docker-compose.yml:11,26,34]()

## Running the Deployment

### Prerequisites

Ensure the following are installed on the host system:
- Docker Engine (with `docker compose` plugin)
- NVIDIA Docker runtime (`nvidia-docker2`) for GPU support
- NVIDIA drivers compatible with CUDA 11.7

### Basic Startup

Build and start all services with default configuration:

```bash
cd docker/
docker compose up --build
```

This command:
1. Builds the `fastchat:latest` image from the Dockerfile
2. Creates a Docker network for service communication
3. Starts all three services in dependency order
4. Streams logs from all containers to the console

### Detached Mode

Run services in the background:

```bash
docker compose up -d
```

View logs for a specific service:

```bash
docker compose logs -f fastchat-model-worker
```

### Stopping Services

```bash
docker compose down
```

To also remove the volume containing downloaded models:

```bash
docker compose down -v
```

**Sources:** [docker/docker-compose.yml:1-37]()

## Configuration via Environment Variables

The model worker service accepts configuration through environment variables, allowing deployment of different models without modifying the `docker-compose.yml` file:

| Environment Variable | Default | Purpose |
|---------------------|---------|---------|
| `FASTCHAT_WORKER_MODEL_NAMES` | `vicuna-7b-v1.3` | Model name registered with controller |
| `FASTCHAT_WORKER_MODEL_PATH` | `lmsys/vicuna-7b-v1.3` | Hugging Face model repository or local path |

### Example: Loading a Different Model

Create a `.env` file in the `docker/` directory:

```bash
FASTCHAT_WORKER_MODEL_NAMES=llama-2-7b-chat
FASTCHAT_WORKER_MODEL_PATH=meta-llama/Llama-2-7b-chat-hf
```

Docker Compose automatically reads this file. Alternatively, set variables inline:

```bash
FASTCHAT_WORKER_MODEL_NAMES=llama-2-7b-chat \
FASTCHAT_WORKER_MODEL_PATH=meta-llama/Llama-2-7b-chat-hf \
docker compose up
```

**Sources:** [docker/docker-compose.yml:26]()

## GPU Configuration

### Single GPU Allocation

The default configuration reserves one GPU for the model worker:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

This uses Docker Compose's GPU resource reservation syntax compatible with Docker Engine 19.03+.

### Multiple GPU Support

To allocate multiple GPUs to the worker, modify the `count` field:

```yaml
count: 2  # Allocate 2 GPUs
```

Or specify GPU indices:

```yaml
device_ids: ['0', '2']  # Use GPU 0 and GPU 2
```

### Verifying GPU Access

After starting the worker, verify GPU visibility:

```bash
docker compose exec fastchat-model-worker nvidia-smi
```

This should display the allocated GPU(s) inside the container.

**Sources:** [docker/docker-compose.yml:19-25]()

## Volume Management

### Hugging Face Cache Volume

The `huggingface` named volume persists downloaded model weights across container restarts:

```yaml
volumes:
  - huggingface:/root/.cache/huggingface
```

This volume is mounted at `/root/.cache/huggingface`, the default Hugging Face cache directory. On first run, models are downloaded from the Hugging Face Hub. Subsequent runs reuse cached weights, significantly reducing startup time.

### Volume Inspection

List volumes:

```bash
docker volume ls | grep huggingface
```

Inspect volume details:

```bash
docker volume inspect docker_huggingface
```

### Pre-populating the Cache

To pre-download models before starting services, mount the volume in a temporary container:

```bash
docker run --rm -v docker_huggingface:/root/.cache/huggingface \
  huggingface/transformers-pytorch-gpu \
  python -c "from transformers import AutoModel; AutoModel.from_pretrained('lmsys/vicuna-7b-v1.3')"
```

**Sources:** [docker/docker-compose.yml:16-17,35-36]()

## Service Dependencies and Health

The following diagram shows the dependency relationships and startup order:

```mermaid
graph TD
    Build["docker compose build<br/>Creates fastchat:latest image"]
    
    subgraph "Startup Sequence"
        Start["docker compose up"]
        Controller["fastchat-controller starts<br/>Listens on :21001"]
        Worker["fastchat-model-worker starts<br/>Downloads/loads model<br/>Registers with controller"]
        API["fastchat-api-server starts<br/>Connects to controller<br/>Ready on :8000"]
    end
    
    subgraph "Runtime State"
        Ready["System Ready<br/>Accept API requests"]
        Fail["Worker Failure<br/>Controller removes worker<br/>API returns 503"]
    end
    
    Build --> Start
    Start --> Controller
    Controller --> Worker
    Controller --> API
    Worker --> Ready
    API --> Ready
    
    Worker -.->|"Heartbeat failure"| Fail
    Fail -.->|"Auto-restart"| Worker
```

The services do not have explicit Docker dependencies defined, relying instead on the controller's worker registration mechanism. If the worker fails to start (e.g., OOM during model loading), the API server will return HTTP 503 errors for inference requests.

**Sources:** [docker/docker-compose.yml:3-37]()

## Accessing the Services

After successful startup, the following endpoints are available on the host:

| Service | URL | Purpose |
|---------|-----|---------|
| API Server | `http://localhost:8000` | OpenAI-compatible API |
| Controller | `http://localhost:21001` | Worker management (internal) |

### Testing the API

Using curl:

```bash
curl http://localhost:8000/v1/models
```

Using the OpenAI Python SDK:

```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "EMPTY"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

For detailed API usage, see [OpenAI-Compatible API](#8.1).

**Sources:** [docker/docker-compose.yml:10,33]()

## Scaling Workers

To run multiple model workers (e.g., different models or load distribution), create additional service definitions or use Docker Compose's scale functionality:

### Method 1: Multiple Service Definitions

Add a second worker in `docker-compose.yml`:

```yaml
fastchat-model-worker-2:
  image: fastchat:latest
  volumes:
    - huggingface:/root/.cache/huggingface
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
  entrypoint: ["python3.9", "-m", "fastchat.serve.model_worker",
               "--model-names", "llama-2-7b-chat",
               "--model-path", "meta-llama/Llama-2-7b-chat-hf",
               "--worker-address", "http://fastchat-model-worker-2:21003",
               "--controller-address", "http://fastchat-controller:21001",
               "--host", "0.0.0.0", "--port", "21003"]
```

### Method 2: Docker Compose Scale (Not Recommended)

The default configuration cannot use `docker compose up --scale` because:
- Worker address and port must be unique per instance
- GPU allocation conflicts without explicit device mapping

**Sources:** [docker/docker-compose.yml:12-26]()

## Troubleshooting

### Worker Fails to Start

**Symptoms:** Worker container exits immediately or logs show OOM errors.

**Common Causes:**
- Insufficient GPU memory for the selected model
- NVIDIA Docker runtime not installed
- GPU already in use by another process

**Solutions:**
1. Check GPU memory: `nvidia-smi` on host
2. Verify NVIDIA Docker runtime: `docker run --rm --gpus all nvidia/cuda:11.7.1-base-ubuntu20.04 nvidia-smi`
3. Use a smaller model or quantized variant (see [Model Quantization](#4.4))

### Controller Connection Refused

**Symptoms:** Worker or API server logs show connection errors to controller.

**Solutions:**
1. Ensure controller is running: `docker compose ps`
2. Check controller logs: `docker compose logs fastchat-controller`
3. Verify network connectivity: `docker compose exec fastchat-model-worker ping fastchat-controller`

### Model Download Failures

**Symptoms:** Worker hangs during startup or logs show HTTP errors from Hugging Face.

**Solutions:**
1. Check internet connectivity from container
2. Authenticate with Hugging Face (for gated models): Mount token file or set `HF_TOKEN` environment variable
3. Pre-download models to the volume (see Volume Management section above)

### Port Already in Use

**Symptoms:** `docker compose up` fails with "port is already allocated" error.

**Solutions:**
1. Change port mappings in `docker-compose.yml`: `"8001:8000"` instead of `"8000:8000"`
2. Stop conflicting services on host
3. Use different host ports for multiple FastChat deployments

**Sources:** [docker/docker-compose.yml:10,17,19-25,33]()

## Image Customization

To build from a local development copy instead of PyPI:

1. Modify the Dockerfile to copy source code:

```dockerfile
FROM nvidia/cuda:11.7.1-runtime-ubuntu20.04
RUN apt-get update -y && apt-get install -y python3.9 python3.9-distutils curl git
RUN curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
RUN python3.9 get-pip.py

COPY . /fastchat
WORKDIR /fastchat
RUN pip3 install -e .
```

2. Update the build context in `docker-compose.yml`:

```yaml
build:
  context: ..  # Parent directory containing FastChat source
  dockerfile: docker/Dockerfile
```

For development setup, see [Development Setup](#10.1).

**Sources:** [docker/Dockerfile:1-6](), [docker/docker-compose.yml:5-7]()

---

# Page: Local GPU Cluster

# Local GPU Cluster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)

</details>



## Purpose and Scope

This document provides technical guidance for deploying FastChat across multiple physical nodes in a local GPU cluster environment. It covers the configuration of a distributed controller-worker architecture where a single controller coordinates model workers running on multiple machines, each with one or more GPUs.

For Docker-based deployment, see [Docker Deployment](#7.1). For production deployment considerations including monitoring and scaling, see [Production Best Practices](#7.3). For details on individual worker types, see [Model Workers](#3.2).

## Overview

A local GPU cluster deployment distributes model serving workload across multiple physical machines, each equipped with GPUs. The controller runs on a designated head node and workers register themselves from any node that can reach the controller over the network. This architecture enables:

- **Horizontal scaling**: Add nodes to serve more models or handle higher throughput
- **Resource optimization**: Allocate different models to different GPU types
- **High availability**: Multiple workers can serve the same model for redundancy
- **Mixed workloads**: Combine vLLM workers, standard workers, and multi-model workers

Sources: [FastChat/README.md:179-223](), [FastChat/docs/commands/local_cluster.md:1-39]()

## Architecture Diagram

```mermaid
graph TB
    subgraph "External Clients"
        API["API Clients<br/>(OpenAI SDK, cURL)"]
        WebUI["Web UI<br/>(gradio_web_server)"]
    end
    
    subgraph "node-01 (Head Node)"
        Controller["fastchat.serve.controller<br/>--host 0.0.0.0<br/>--port 10002"]
        
        subgraph "node-01 GPUs"
            W1["vllm_worker<br/>GPU 0<br/>vicuna-13b<br/>:31000"]
            W2["vllm_worker<br/>GPU 1<br/>vicuna-13b<br/>:31001"]
            W3["vllm_worker<br/>GPU 2,3<br/>vicuna-33b<br/>:31002"]
        end
    end
    
    subgraph "node-02"
        subgraph "node-02 GPUs"
            W4["vllm_worker<br/>GPU 0<br/>llama-2-13b-chat<br/>:31000"]
            W5["vllm_worker<br/>GPU 1<br/>llama-2-13b-chat<br/>:31001"]
            W6["vllm_worker<br/>GPU 2<br/>llama-2-7b-chat<br/>:31002"]
            W7["vllm_worker<br/>GPU 3<br/>wizardlm-13b<br/>:31003"]
        end
    end
    
    subgraph "node-03"
        subgraph "node-03 GPUs"
            W8["vllm_worker<br/>GPU 0,1<br/>mpt-30b-chat<br/>:31000"]
            W9["vllm_worker<br/>GPU 2,3<br/>guanaco-33b<br/>:31002"]
        end
    end
    
    subgraph "node-04"
        subgraph "node-04 GPUs"
            W10["multi_model_worker<br/>GPU 0<br/>RWKV+fastchat-t5<br/>:31000"]
            W11["multi_model_worker<br/>GPU 1<br/>oasst+mpt-7b<br/>:31001"]
            W12["multi_model_worker<br/>GPU 2<br/>vicuna-7b+chatglm<br/>:31002"]
            W13["vllm_worker<br/>GPU 3<br/>alpaca-13b<br/>:31003"]
        end
    end
    
    API --> Controller
    WebUI --> Controller
    
    Controller -->|"HTTP RPC"| W1
    Controller -->|"HTTP RPC"| W2
    Controller -->|"HTTP RPC"| W3
    Controller -->|"HTTP RPC"| W4
    Controller -->|"HTTP RPC"| W5
    Controller -->|"HTTP RPC"| W6
    Controller -->|"HTTP RPC"| W7
    Controller -->|"HTTP RPC"| W8
    Controller -->|"HTTP RPC"| W9
    Controller -->|"HTTP RPC"| W10
    Controller -->|"HTTP RPC"| W11
    Controller -->|"HTTP RPC"| W12
    Controller -->|"HTTP RPC"| W13
    
    W1 -.->|"registers at startup"| Controller
    W4 -.->|"registers at startup"| Controller
    W8 -.->|"registers at startup"| Controller
    W10 -.->|"registers at startup"| Controller
```

**Multi-Node Distributed Serving Architecture**: The controller on node-01 coordinates workers across four physical nodes. Workers use `--controller http://node-01:10002` to register. Each worker binds to `--host 0.0.0.0` and publishes its address via `--worker-address http://$(hostname):PORT`.

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

## Controller Setup

The controller must be launched first on the head node, binding to all network interfaces to accept connections from remote workers.

### Controller Launch Command

```bash
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

**Command Parameters:**
- `--host 0.0.0.0`: Binds to all network interfaces, allowing remote worker connections
- `--port 10002`: Controller listens on port 10002 (default is 21001)

The controller maintains a registry of all connected workers and routes inference requests based on model name, worker load, and availability. All workers must be able to reach `http://node-01:10002` over the network.

Sources: [FastChat/docs/commands/local_cluster.md:3-4](), [FastChat/README.md:184-188]()

## Worker Deployment Patterns

Workers can be deployed using different strategies depending on model size, GPU memory, and performance requirements.

### Single-GPU Worker Deployment

The most common pattern allocates one model to one GPU using `CUDA_VISIBLE_DEVICES`:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000
```

**Key Parameters:**
- `CUDA_VISIBLE_DEVICES=0`: Restricts worker to GPU 0
- `--model-path`: Hugging Face model repo or local path
- `--model-name`: Logical name used by clients to request this model
- `--controller`: Network address where controller is listening
- `--worker-address`: Worker's advertised address using shell substitution `$(hostname)`
- `--port`: Worker's listening port

Each GPU on the same node must use a different port (31000, 31001, 31002, etc.).

Sources: [FastChat/docs/commands/local_cluster.md:6-7,15-18](), [FastChat/README.md:214-219]()

### Multi-GPU Worker Deployment

Large models (30B+ parameters) require multiple GPUs. FastChat supports two approaches:

#### Approach 1: vLLM Multi-GPU (Tensor Parallelism)

```bash
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-33b-v1.3 \
    --model-name vicuna-33b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31002 \
    --worker-address http://$(hostname):31002 \
    --num-gpus 2
```

**Requirements:**
- Ray must be started first: `ray start --head` (on head node) or `ray start --address=<head_node_ip>:6379` (on worker nodes)
- `CUDA_VISIBLE_DEVICES` specifies which GPUs Ray can use
- `--num-gpus 2` enables tensor parallelism across 2 GPUs

vLLM automatically shards the model across available GPUs using tensor parallelism for optimal throughput.

Sources: [FastChat/docs/commands/local_cluster.md:9-10,23-24]()

#### Approach 2: Standard Model Parallelism

Without vLLM, use the standard `model_worker`:

```bash
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-33b-v1.3 \
    --num-gpus 2 \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker http://localhost:31000
```

This uses Hugging Face Transformers' device map for automatic model sharding.

Sources: [FastChat/README.md:115-128]()

### Multi-Model Worker Deployment

The `multi_model_worker` enables GPU sharing between multiple smaller models that collectively fit in one GPU's memory:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
    --model-path ~/model_weights/RWKV-4-Raven-14B-v12.pth \
    --model-name RWKV-4-Raven-14B \
    --model-path lmsys/fastchat-t5-3b-v1.0 \
    --model-name fastchat-t5-3b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker http://$(hostname):31000 \
    --limit 4
```

**Parameters:**
- Multiple `--model-path` and `--model-name` pairs register multiple models to one worker
- `--limit 4`: Maximum concurrent requests across all models on this worker

The multi-model worker loads models on-demand and may evict less-used models to free memory for more popular ones.

Sources: [FastChat/docs/commands/local_cluster.md:29-32]()

## Network Configuration

### Hostname Resolution

Workers use `$(hostname)` in the `--worker-address` parameter. This requires:
1. DNS resolution or `/etc/hosts` entries mapping hostnames to IPs
2. All nodes can resolve each other's hostnames
3. Controller node hostname (e.g., `node-01`) resolves correctly

Example `/etc/hosts`:
```
192.168.1.101  node-01
192.168.1.102  node-02
192.168.1.103  node-03
192.168.1.104  node-04
```

### Port Allocation Strategy

| Node | Port Range | Purpose |
|------|------------|---------|
| node-01 | 10002 | Controller |
| All nodes | 31000-31003 | Worker endpoints |
| Ray (if used) | 6379, 8265 | Ray cluster coordination |

**Port Planning:**
- Controller: Single port per cluster (10002 in examples)
- Workers: One port per worker process (31000, 31001, 31002, 31003)
- Ray: Default ports 6379 (Redis), 8265 (Dashboard)

Ensure firewall rules allow TCP traffic on these ports between all nodes.

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

## Worker Registration Flow

```mermaid
sequenceDiagram
    participant Worker as "vllm_worker<br/>(node-02:31000)"
    participant Controller as "controller<br/>(node-01:10002)"
    participant Client as "API Client"
    
    Note over Worker: Start worker process
    Worker->>Worker: Load model into GPU memory
    Worker->>Controller: POST /register_worker<br/>{"model_name": "vicuna-13b",<br/>"worker_addr": "http://node-02:31000"}
    Controller->>Controller: Add to worker registry
    Controller-->>Worker: Registration confirmed
    
    Note over Worker,Controller: Worker sends periodic heartbeats
    
    Client->>Controller: POST /get_worker_address<br/>{"model": "vicuna-13b"}
    Controller->>Controller: Select worker (round-robin/load-based)
    Controller-->>Client: {"address": "http://node-02:31000"}
    Client->>Worker: POST /worker_generate<br/>{"prompt": "..."}
    Worker->>Worker: Run inference on GPU
    Worker-->>Client: {"text": "..."}
```

**Registration Protocol**: Workers register themselves by posting their address and supported model names to the controller. The controller maintains this registry and distributes it to API servers and web UIs.

Sources: [FastChat/README.md:194-195](), [FastChat/docs/commands/local_cluster.md:1-39]()

## Example Multi-Node Configuration

The following table summarizes a complete 4-node cluster configuration:

| Node | GPU | Worker Type | Model | Port | Command Reference |
|------|-----|-------------|-------|------|-------------------|
| node-01 | - | controller | - | 10002 | [local_cluster.md:4]() |
| node-01 | 0 | vllm_worker | vicuna-13b | 31000 | [local_cluster.md:6]() |
| node-01 | 1 | vllm_worker | vicuna-13b | 31001 | [local_cluster.md:7]() |
| node-01 | 2-3 | vllm_worker | vicuna-33b | 31002 | [local_cluster.md:9-10]() |
| node-02 | 0 | vllm_worker | llama-2-13b-chat | 31000 | [local_cluster.md:15]() |
| node-02 | 1 | vllm_worker | llama-2-13b-chat | 31001 | [local_cluster.md:16]() |
| node-02 | 2 | vllm_worker | llama-2-7b-chat | 31002 | [local_cluster.md:17]() |
| node-02 | 3 | vllm_worker | wizardlm-13b | 31003 | [local_cluster.md:18]() |
| node-03 | 0-1 | vllm_worker | mpt-30b-chat | 31000 | [local_cluster.md:23]() |
| node-03 | 2-3 | vllm_worker | guanaco-33b | 31002 | [local_cluster.md:24]() |
| node-04 | 0 | multi_model_worker | RWKV-14B + fastchat-t5-3b | 31000 | [local_cluster.md:29]() |
| node-04 | 1 | multi_model_worker | oasst-12b + mpt-7b-chat | 31001 | [local_cluster.md:30]() |
| node-04 | 2 | multi_model_worker | vicuna-7b + chatglm-6b | 31002 | [local_cluster.md:31]() |
| node-04 | 3 | vllm_worker | alpaca-13b | 31003 | [local_cluster.md:32]() |

This configuration demonstrates:
- **Load balancing**: Two vicuna-13b workers on node-01 for high availability
- **Multi-GPU models**: vicuna-33b, mpt-30b-chat, guanaco-33b use 2 GPUs each
- **GPU sharing**: Multi-model workers on node-04 serve multiple models per GPU
- **Mixed worker types**: Combination of vLLM and multi-model workers

Sources: [FastChat/docs/commands/local_cluster.md:1-39]()

## Testing and Verification

After deploying workers, verify connectivity using the test message utility:

```bash
python3 -m fastchat.serve.test_message \
    --model vicuna-13b \
    --controller http://localhost:10002
```

**Expected Output:**
```
Sending test message to model: vicuna-13b
Worker address: http://node-01:31000
Test message sent successfully
Response: [model's response text]
```

This verifies:
1. Controller is reachable
2. Model worker is registered
3. Worker can generate responses
4. Network routing is correct

Run this test for each model to ensure all workers are functioning correctly.

Sources: [FastChat/docs/commands/local_cluster.md:36-38](), [FastChat/README.md:196-200]()

## Startup Order and Dependencies

```mermaid
graph TD
    Start["Cluster Startup"] --> Controller["1. Launch controller<br/>on node-01:10002"]
    
    Controller --> RayCheck{"Using Ray for<br/>multi-GPU workers?"}
    RayCheck -->|Yes| RayStart["2a. Start Ray<br/>ray start --head"]
    RayCheck -->|No| Workers
    RayStart --> Workers
    
    Workers["3. Launch workers<br/>(any order)"]
    Workers --> W1["node-01 workers<br/>(31000-31002)"]
    Workers --> W2["node-02 workers<br/>(31000-31003)"]
    Workers --> W3["node-03 workers<br/>(31000,31002)"]
    Workers --> W4["node-04 workers<br/>(31000-31003)"]
    
    W1 --> Verify["4. Verify registration<br/>test_message"]
    W2 --> Verify
    W3 --> Verify
    W4 --> Verify
    
    Verify --> Frontend["5. Launch frontend<br/>(API server or Web UI)"]
    Frontend --> Ready["Cluster Ready"]
```

**Critical Dependencies:**
1. Controller must start first - workers cannot register without it
2. Ray must start before vLLM multi-GPU workers (if using Ray)
3. Workers can start in any order and independently
4. Frontend services (API/Web UI) should start after workers are registered

Sources: [FastChat/docs/commands/local_cluster.md:1-39](), [FastChat/README.md:182-210]()

## Advanced Configuration

### Custom Tokenizers

Some models require explicit tokenizer specification:

```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path meta-llama/Llama-2-13b-chat-hf \
    --model-name llama-2-13b-chat \
    --controller http://node-01:10002 \
    --tokenizer meta-llama/Llama-2-7b-chat-hf
```

The `--tokenizer` parameter overrides the default tokenizer path, useful when model weights and tokenizer are in different repositories.

Sources: [FastChat/docs/commands/local_cluster.md:15-17]()

### Worker Address Override

If hostname resolution fails, specify IP addresses explicitly:

```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://192.168.1.101:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://192.168.1.102:31000
```

Replace `$(hostname)` with the actual IP address of the worker node.

### GPU Memory Management

For fine-grained memory control when running multiple workers on the same node:

```bash
python3 -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --num-gpus 2 \
    --max-gpu-memory 8GiB
```

The `--max-gpu-memory` parameter limits memory allocated per GPU, useful when device mapping doesn't balance optimally.

Sources: [FastChat/README.md:122-127]()

## Monitoring and Maintenance

### Controller Logs

Monitor controller logs to track worker registrations and health:
```
INFO:     Uvicorn running on http://0.0.0.0:10002
INFO:     Register a new worker: http://node-01:31000
INFO:     Register model: vicuna-13b
INFO:     Register a new worker: http://node-02:31000
```

### Worker Health Checks

Workers send periodic heartbeats to the controller. If a worker fails, the controller automatically removes it from the registry after a timeout period.

### Process Management

Use process managers for production deployments:
- **systemd**: Service units for automatic restart
- **supervisord**: Process monitoring and control
- **tmux/screen**: Quick development setups (not recommended for production)

Example systemd service for controller:
```ini
[Unit]
Description=FastChat Controller
After=network.target

[Service]
Type=simple
User=fastchat
WorkingDirectory=/opt/fastchat
ExecStart=/usr/bin/python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
Restart=always

[Install]
WantedBy=multi-user.target
```

Sources: [FastChat/README.md:179-223]()

## Integration with API Server

Once the cluster is running, launch the OpenAI-compatible API server on any node that can reach the controller:

```bash
python3 -m fastchat.serve.openai_api_server \
    --controller-address http://node-01:10002 \
    --host 0.0.0.0 \
    --port 8000
```

The API server queries the controller for available workers and routes requests accordingly. Multiple API server instances can run simultaneously for load balancing.

For complete API server documentation, see [OpenAI-Compatible API Server](#3.3).

Sources: [FastChat/README.md:226-229]()

## Troubleshooting

### Worker Registration Failures

**Symptom**: Worker starts but doesn't appear in controller registry

**Causes and Solutions:**
- Controller unreachable: Verify network connectivity with `telnet node-01 10002`
- Firewall blocking: Check `iptables` or `ufw` rules
- Wrong controller address: Verify `--controller` parameter matches controller's `--host:--port`

### Hostname Resolution Issues

**Symptom**: `$(hostname)` expands to localhost or unresolvable name

**Solution**: Add entries to `/etc/hosts` or use `--worker-address` with explicit IP

### Ray Initialization Failures

**Symptom**: `RuntimeError: Failed to start Ray`

**Solution**: 
- Ensure ports 6379 and 8265 are available
- Check Ray dashboard at `http://node-01:8265`
- Stop existing Ray instances: `ray stop`

### Port Conflicts

**Symptom**: `OSError: [Errno 98] Address already in use`

**Solution**: Each worker needs unique port; check with `netstat -tulpn | grep PORT`

For additional troubleshooting, see [Troubleshooting](#11).

Sources: [FastChat/docs/commands/local_cluster.md:1-39](), [FastChat/README.md:179-223]()

---

# Page: Production Best Practices

# Production Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/.pylintrc](FastChat/.pylintrc)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)
- [FastChat/docs/commands/webserver.md](FastChat/docs/commands/webserver.md)

</details>



## Purpose and Scope

This document provides guidelines and best practices for deploying FastChat in production environments. It covers resource management, monitoring, scaling strategies, security considerations, and operational procedures for running FastChat at scale with high availability and reliability.

For information about initial deployment setup, see [Docker Deployment](#7.1) and [Local GPU Cluster](#7.2). For development and testing configurations, refer to [Development Setup](#10.1).

---

## Production Deployment Architecture

### Recommended Multi-Node Topology

A production FastChat deployment typically follows a distributed architecture with a central controller and multiple worker nodes across GPU clusters.

```mermaid
graph TB
    subgraph "Control Node (node-01)"
        Controller["Controller Process<br/>python3 -m fastchat.serve.controller<br/>--host 0.0.0.0 --port 10002"]
        APIServer["OpenAI API Server<br/>python3 -m fastchat.serve.openai_api_server<br/>--controller http://node-01:10002"]
        WebServer["Gradio Web Server<br/>python3 -m fastchat.serve.gradio_web_server_multi<br/>--controller http://localhost:21001"]
    end
    
    subgraph "Worker Node 1 (node-02)"
        W1["vLLM Worker (GPU 0)<br/>CUDA_VISIBLE_DEVICES=0<br/>--port 31000<br/>--worker-address http://$(hostname):31000"]
        W2["vLLM Worker (GPU 1)<br/>CUDA_VISIBLE_DEVICES=1<br/>--port 31001"]
        W3["vLLM Worker (GPU 2)<br/>CUDA_VISIBLE_DEVICES=2<br/>--port 31002"]
    end
    
    subgraph "Worker Node 2 (node-03)"
        W4["Multi-GPU Worker<br/>--num-gpus 2<br/>CUDA_VISIBLE_DEVICES=2,3"]
        W5["vLLM Worker<br/>--num-gpus 2"]
    end
    
    subgraph "Worker Node 3 (node-04)"
        W6["Multi-Model Worker<br/>fastchat.serve.multi_model_worker<br/>--limit 4"]
    end
    
    APIServer -->|HTTP| Controller
    WebServer -->|HTTP| Controller
    
    W1 -->|Register & RPC| Controller
    W2 -->|Register & RPC| Controller
    W3 -->|Register & RPC| Controller
    W4 -->|Register & RPC| Controller
    W5 -->|Register & RPC| Controller
    W6 -->|Register & RPC| Controller
    
    LoadBalancer["External Load Balancer"] --> APIServer
    LoadBalancer --> WebServer
```

**Sources:** [FastChat/docs/commands/local_cluster.md:1-39](), [FastChat/docs/commands/webserver.md:18-33]()

---

## Resource Management

### File Descriptor Limits

Production deployments require significantly increased file descriptor limits to handle concurrent connections, especially for the web server and API server components.

#### Per-Process Limit (No Reboot Required)

For immediate application without system restart:

```bash
# Increase limit for specific process
sudo prlimit --nofile=1048576:1048576 --pid=$PROCESS_ID

# Apply to all gradio_web_server processes
for id in $(ps -ef | grep gradio_web_server | awk '{print $2}'); do 
    echo $id
    prlimit --nofile=1048576:1048576 --pid=$id
done
```

**Sources:** [FastChat/docs/commands/webserver.md:42-48]()

#### System-Wide Limit (Requires Reboot)

For persistent configuration, add to `/etc/security/limits.conf`:

```
* hard nofile 65535
* soft nofile 65535
```

**Sources:** [FastChat/docs/commands/webserver.md:50-54]()

### GPU Allocation Strategy

| Strategy | Use Case | Configuration | Example |
|----------|----------|---------------|---------|
| **Single GPU per Worker** | Maximum isolation, dedicated resources | `CUDA_VISIBLE_DEVICES=N` | `CUDA_VISIBLE_DEVICES=0` for GPU 0 only |
| **Multi-GPU per Worker** | Large models requiring tensor parallelism | `--num-gpus N` | `--num-gpus 2` with `CUDA_VISIBLE_DEVICES=2,3` |
| **Multi-Model per GPU** | Efficient resource sharing with smaller models | `multi_model_worker` with `--limit N` | `--limit 4` for 4 concurrent model instances |
| **Ray Distributed** | Complex multi-GPU coordination | `ray start --head` | Required for certain vLLM multi-GPU configs |

**Sources:** [FastChat/docs/commands/local_cluster.md:1-39]()

```mermaid
graph LR
    subgraph "Single GPU Strategy"
        GPU0["GPU 0"] --> W1["Worker 1<br/>Model A"]
        GPU1["GPU 1"] --> W2["Worker 2<br/>Model B"]
    end
    
    subgraph "Multi-GPU Strategy"
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU2 --> W3["Worker 3<br/>Large Model<br/>Tensor Parallel"]
        GPU3 --> W3
    end
    
    subgraph "Multi-Model Strategy"
        GPU4["GPU 4"] --> MM["Multi-Model Worker"]
        MM --> M1["Model Slot 1"]
        MM --> M2["Model Slot 2"]
        MM --> M3["Model Slot 3"]
        MM --> M4["Model Slot 4"]
    end
```

**Sources:** [FastChat/docs/commands/local_cluster.md:1-39]()

---

## Controller Configuration

### Production Controller Setup

The controller is the central coordination service and represents a single point of failure. Production deployments should configure it appropriately:

```bash
# Controller with external accessibility
python3 -m fastchat.serve.controller \
    --host 0.0.0.0 \
    --port 21001
```

**Key Configuration Considerations:**

| Parameter | Production Setting | Rationale |
|-----------|-------------------|-----------|
| `--host` | `0.0.0.0` | Allow connections from all network interfaces |
| `--port` | Standard port (e.g., 21001, 10002) | Consistent addressing across deployment |
| Network | Private subnet preferred | Reduce attack surface; use reverse proxy for public access |

**Sources:** [FastChat/docs/commands/webserver.md:20-21](), [FastChat/docs/commands/local_cluster.md:4]()

### Worker Registration

Workers must register with the controller using consistent addressing:

```bash
# Worker with explicit address registration
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002 \
    --host 0.0.0.0 \
    --port 31000 \
    --worker-address http://$(hostname):31000
```

**Critical Parameters:**

- `--controller`: Must resolve to controller's network address from worker's perspective
- `--worker-address`: Must resolve to worker's address from controller's perspective
- Use `$(hostname)` or explicit IP addresses for reliable cross-node communication

**Sources:** [FastChat/docs/commands/local_cluster.md:6-7]()

---

## Web Server Configuration

### Gradio Web Server Production Settings

The `gradio_web_server_multi` is the production-grade multi-model interface supporting Chatbot Arena and anonymous battles.

```bash
# Production web server with full configuration
python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --concurrency 10 \
    --add-chatgpt \
    --add-claude \
    --add-palm \
    --anony-only \
    --elo ~/elo_results/elo_results_20230619.pkl \
    --leaderboard-table-file ~/elo_results/leaderboard_table_20230619.csv
```

**Production Parameters:**

| Parameter | Purpose | Recommendation |
|-----------|---------|----------------|
| `--concurrency` | Maximum concurrent requests | Start with 10, monitor and adjust based on load |
| `--add-chatgpt`, `--add-claude`, `--add-palm` | Integrate external APIs | Requires API keys in environment variables |
| `--anony-only` | Anonymous mode for battles | Enable for arena/evaluation use cases |
| `--elo` | ELO ratings file | Path to latest ELO results for leaderboard |
| `--leaderboard-table-file` | Leaderboard data | Path to leaderboard CSV |

**Sources:** [FastChat/docs/commands/webserver.md:30]()

### Environment Variables for External APIs

Production deployments integrating external LLM APIs should securely manage credentials:

```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
```

These environment variables must be set before launching the web server to enable external model integration.

**Sources:** [FastChat/docs/commands/webserver.md:27-28]()

---

## Process Management

### Using tmux for Production Processes

Production FastChat deployments should use process managers to ensure resilience and enable operational management.

```bash
# Install tmux for session management
sudo apt update
sudo apt install tmux htop
```

**tmux Session Strategy:**

```bash
# Create separate sessions for each component
tmux new-session -d -s controller 'cd fastchat_logs/controller && python3 -m fastchat.serve.controller --host 0.0.0.0 --port 21001'
tmux new-session -d -s worker1 'cd fastchat_logs/worker1 && CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker ...'
tmux new-session -d -s webserver 'cd fastchat_logs/server0 && python3 -m fastchat.serve.gradio_web_server_multi ...'

# Attach to session for monitoring
tmux attach -t controller
```

**Benefits:**
- Session persistence across SSH disconnections
- Easy process monitoring and log viewing
- Simple process restart without full redeployment

**Sources:** [FastChat/docs/commands/webserver.md:3-4]()

---

## Monitoring and Health Checks

### Service Health Verification

```mermaid
graph TB
    subgraph "Health Check Flow"
        HC["Health Check Script"]
        
        HC --> CheckController["Test Controller<br/>HTTP GET /"]
        HC --> CheckWorker["Test Worker Registration<br/>fastchat.serve.test_message"]
        HC --> CheckAPI["Test API Endpoint<br/>curl /v1/models"]
        
        CheckController --> ControllerOK{Controller<br/>Responding?}
        CheckWorker --> WorkersOK{Workers<br/>Registered?}
        CheckAPI --> APIOK{API<br/>Responding?}
        
        ControllerOK -->|No| Alert1["Alert: Controller Down"]
        WorkersOK -->|No| Alert2["Alert: Worker Issues"]
        APIOK -->|No| Alert3["Alert: API Server Down"]
        
        ControllerOK -->|Yes| Healthy
        WorkersOK -->|Yes| Healthy
        APIOK -->|Yes| Healthy
        
        Healthy["System Healthy"]
    end
```

**Sources:** [FastChat/docs/commands/local_cluster.md:35-38](), [FastChat/docs/commands/webserver.md:23]()

### Testing Worker Registration

Verify that workers are properly registered with the controller:

```bash
# Test specific model availability
python3 -m fastchat.serve.test_message \
    --model vicuna-13b \
    --controller http://localhost:21001
```

This command sends a test message to the specified model through the controller, verifying the complete request path.

**Sources:** [FastChat/docs/commands/local_cluster.md:36-38](), [FastChat/docs/commands/webserver.md:23]()

### Manual Worker Registration

In some deployment scenarios, workers may need manual registration:

```bash
# Manually register a worker with the controller
python3 -m fastchat.serve.register_worker \
    --controller http://localhost:21001 \
    --worker-name https://worker-node-address
```

**Sources:** [FastChat/docs/commands/webserver.md:22]()

### Log Management

Production deployments should implement structured log management:

```bash
# Organized log directory structure
fastchat_logs/
├── controller/
│   └── controller.log
├── server0/
│   └── gradio_web_server.log
├── worker1/
│   └── worker.log
└── worker2/
    └── worker.log
```

**Sources:** [FastChat/docs/commands/webserver.md:20](), [FastChat/docs/commands/webserver.md:25]()

### Checking Service Launch Times

Monitor when services were last restarted:

```bash
# Check launch times for all web server instances
for i in $(seq 0 11); do 
    cat fastchat_logs/server$i/gradio_web_server.log | grep "Running on local URL" | tail -n 1
done
```

This helps identify service interruptions and verify successful restarts.

**Sources:** [FastChat/docs/commands/webserver.md:36-39]()

---

## Scaling Strategies

### Horizontal Scaling Pattern

```mermaid
graph TB
    subgraph "Scaling Pattern"
        direction TB
        
        LB["Load Balancer<br/>nginx/HAProxy"]
        
        subgraph "API Layer (Scale Horizontally)"
            API1["API Server Instance 1"]
            API2["API Server Instance 2"]
            APIN["API Server Instance N"]
        end
        
        Controller["Controller<br/>(Single Instance)"]
        
        subgraph "Worker Pool (Scale by Adding Nodes)"
            subgraph "Node 1"
                W1["Worker 1-1"]
                W2["Worker 1-2"]
            end
            subgraph "Node 2"
                W3["Worker 2-1"]
                W4["Worker 2-2"]
            end
            subgraph "Node N"
                WN1["Worker N-1"]
                WN2["Worker N-2"]
            end
        end
        
        LB --> API1
        LB --> API2
        LB --> APIN
        
        API1 --> Controller
        API2 --> Controller
        APIN --> Controller
        
        Controller --> W1
        Controller --> W2
        Controller --> W3
        Controller --> W4
        Controller --> WN1
        Controller --> WN2
    end
```

**Scaling Dimensions:**

| Component | Scaling Strategy | Considerations |
|-----------|------------------|----------------|
| **API Server** | Horizontal (multiple instances) | Stateless; can scale freely behind load balancer |
| **Web Server** | Horizontal (multiple instances) | Session persistence may be required for battles |
| **Controller** | Vertical (single instance) | Central coordination; consider failover/HA for critical deployments |
| **Workers** | Horizontal (add GPU nodes) | Linear scaling with GPU availability; balance model distribution |

**Sources:** [FastChat/docs/commands/local_cluster.md:1-39]()

### Worker Distribution Strategy

For optimal resource utilization:

1. **Homogeneous Nodes**: Distribute same models across nodes for load balancing
2. **Heterogeneous Nodes**: Assign models based on GPU capacity (7B on smaller GPUs, 33B on larger)
3. **Multi-Model Workers**: Use for serving multiple small models efficiently on shared GPU

```bash
# Example: Multiple workers serving same model for load distribution
# Node 1
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
    --controller http://node-01:10002 --port 31000

# Node 2
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b \
    --controller http://node-01:10002 --port 31000
```

**Sources:** [FastChat/docs/commands/local_cluster.md:6-7](), [FastChat/docs/commands/local_cluster.md:15-16]()

---

## Code Quality and Standards

### Pylint Configuration

The codebase enforces code quality standards through pylint with a customized configuration based on Google's Python style guide.

**Key Standards:**

| Standard | Value | Purpose |
|----------|-------|---------|
| Max line length | 100 characters | Readability |
| String quotes | Single quotes (`'`) | Consistency |
| Docstring quotes | Double quotes (`"""`) | Python convention |
| Indentation | 4 spaces | PEP 8 compliance |
| Jobs | 4 parallel processes | Fast linting |

**Sources:** [FastChat/.pylintrc:1-450]()

### Ignored Directories

Production deployments should note that certain directories are excluded from linting:

- `third_party/`: External dependencies
- `ray_patches/`: Ray framework patches
- `providers/`: Provider-specific integrations

**Sources:** [FastChat/.pylintrc:11]()

---

## Security Best Practices

### API Key Management

```bash
# Environment-based API key configuration (RECOMMENDED)
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

# Launch server with environment variables
python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --add-chatgpt --add-claude
```

**Never:**
- Hardcode API keys in source code
- Commit API keys to version control
- Log API keys in application logs
- Include keys in command-line arguments (visible in process lists)

**Sources:** [FastChat/docs/commands/webserver.md:27-28]()

### Network Security

| Layer | Recommendation | Implementation |
|-------|---------------|----------------|
| **Controller** | Private network only | Bind to private IP or use firewall rules |
| **Workers** | Private network only | Workers should not be directly accessible |
| **API Server** | Reverse proxy + rate limiting | nginx/HAProxy with request throttling |
| **Web Server** | Public with DDoS protection | CDN + rate limiting + HTTPS |

### Input Validation

The controller and workers implement input validation through the conversation template system. Production deployments should:

1. Set appropriate `max_new_tokens` limits
2. Configure `temperature` bounds
3. Implement request size limits
4. Enable content filtering if required by use case

---

## Performance Optimization

### Concurrency Configuration

```bash
# Gradio server with concurrency limit
python3 -m fastchat.serve.gradio_web_server_multi \
    --controller http://localhost:21001 \
    --concurrency 10
```

**Tuning Guidelines:**

- **Start Conservative**: Begin with `--concurrency 10`
- **Monitor**: Track request queue depth and response times
- **Scale Gradually**: Increase in increments of 5-10
- **Watch Resources**: Monitor GPU memory and CPU usage
- **Consider Worker Capacity**: Ensure workers can handle concurrent load

**Sources:** [FastChat/docs/commands/webserver.md:30]()

### vLLM Worker Optimization

For maximum throughput, use vLLM workers with appropriate configuration:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-13b-v1.5 \
    --model-name vicuna-13b \
    --controller http://node-01:10002
```

**vLLM Benefits in Production:**
- Continuous batching for higher throughput
- PagedAttention for memory efficiency
- Better GPU utilization compared to standard workers

**Sources:** [FastChat/docs/commands/local_cluster.md:6]()

### Multi-Model Worker Limits

When using `multi_model_worker`, set appropriate concurrency limits per GPU:

```bash
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
    --model-path model1 --model-name name1 \
    --model-path model2 --model-name name2 \
    --controller http://node-01:10002 \
    --limit 4
```

The `--limit 4` parameter restricts concurrent model instances to prevent GPU OOM.

**Sources:** [FastChat/docs/commands/local_cluster.md:29]()

---

## Operational Procedures

### Deployment Checklist

```mermaid
graph TD
    Start["Start Deployment"] --> PreCheck["Pre-deployment Checks"]
    
    PreCheck --> CheckGPU["✓ Verify GPU availability<br/>nvidia-smi"]
    PreCheck --> CheckDeps["✓ Verify dependencies<br/>pip list"]
    PreCheck --> CheckLimits["✓ Set file descriptor limits<br/>ulimit -n"]
    PreCheck --> CheckNetwork["✓ Test network connectivity<br/>ping nodes"]
    
    CheckGPU --> StartController["1. Start Controller"]
    CheckDeps --> StartController
    CheckLimits --> StartController
    CheckNetwork --> StartController
    
    StartController --> VerifyController["2. Verify Controller<br/>curl http://controller:port/"]
    
    VerifyController --> StartWorkers["3. Start Workers<br/>(one per GPU/model)"]
    
    StartWorkers --> TestWorkers["4. Test Worker Registration<br/>fastchat.serve.test_message"]
    
    TestWorkers --> WorkersOK{Workers<br/>Healthy?}
    
    WorkersOK -->|No| DebugWorkers["Debug worker logs<br/>Check GPU memory<br/>Verify model paths"]
    DebugWorkers --> StartWorkers
    
    WorkersOK -->|Yes| StartServices["5. Start API/Web Servers"]
    
    StartServices --> VerifyServices["6. Verify Services<br/>Health checks<br/>Test requests"]
    
    VerifyServices --> Monitor["7. Enable Monitoring<br/>Set up alerts<br/>Log aggregation"]
    
    Monitor --> Complete["Deployment Complete"]
```

**Sources:** [FastChat/docs/commands/local_cluster.md:1-39](), [FastChat/docs/commands/webserver.md:18-33]()

### Backup and Recovery

```bash
# Implement log backup procedure
python3 backup_logs.py
```

Production deployments should implement automated log backup to prevent data loss and enable incident analysis.

**Sources:** [FastChat/docs/commands/webserver.md:32]()

### Graceful Shutdown

1. Stop accepting new requests (disable API endpoints)
2. Allow in-flight requests to complete (monitor queue)
3. Terminate workers first
4. Terminate controller last
5. Verify all processes terminated cleanly

### Rolling Updates

For zero-downtime deployments:

1. **Workers**: Stop and restart workers one at a time; controller routes to available workers
2. **API Servers**: Update behind load balancer; remove from pool, update, re-add
3. **Controller**: Requires brief downtime; schedule maintenance window

---

## Troubleshooting Production Issues

### Common Production Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **File descriptor exhaustion** | "Too many open files" error | Increase limits via `prlimit` or `/etc/security/limits.conf` |
| **Worker registration failure** | Workers not appearing in controller | Check network connectivity; verify `--worker-address` is reachable from controller |
| **GPU OOM** | CUDA out of memory errors | Reduce batch size, use quantization, or upgrade to larger GPU |
| **Controller unreachable** | Workers/API servers cannot connect | Verify controller is bound to `0.0.0.0`, check firewall rules |
| **Slow response times** | High latency | Check GPU utilization; consider vLLM workers; increase worker count |

**Sources:** [FastChat/docs/commands/webserver.md:42-54](), [FastChat/docs/commands/local_cluster.md:1-39]()

---

## Summary

Production FastChat deployments require careful attention to:

1. **Resource Management**: File descriptor limits, GPU allocation, memory management
2. **Architecture**: Distributed controller-worker topology with proper network configuration
3. **Monitoring**: Health checks, log management, performance metrics
4. **Security**: API key management, network isolation, input validation
5. **Scaling**: Horizontal scaling of API servers and workers; vertical scaling of controller
6. **Operations**: Process management with tmux, graceful shutdowns, rolling updates

For specific deployment scenarios, refer to [Docker Deployment](#7.1) for containerized setups or [Local GPU Cluster](#7.2) for bare-metal multi-node deployments.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This document provides a complete technical reference for all programmatic interfaces exposed by FastChat. It covers the OpenAI-compatible RESTful API endpoints, command-line interface modules, and additional APIs for model inference.

**Scope**: This page documents API contracts, request/response formats, and invocation patterns. For information about integrating FastChat with external frameworks, see [Integration Guides](#9). For deployment configurations, see [Deployment](#7).

## API Architecture Overview

FastChat exposes multiple interface layers to accommodate different usage patterns and client types.

```mermaid
graph TB
    subgraph Clients["Client Layer"]
        OpenAISDK["openai-python SDK"]
        HTTPClient["HTTP/cURL Clients"]
        CLI["Python CLI Modules"]
        HFClient["Hugging Face Pipeline"]
    end
    
    subgraph APILayer["API Server Layer"]
        OpenAIAPI["openai_api_server.py<br/>/v1/* endpoints"]
        HFAPI["huggingface_api.py"]
        CLIModules["fastchat.serve.cli<br/>fastchat.serve.model_worker<br/>fastchat.serve.controller"]
    end
    
    subgraph Core["Core Services"]
        Controller["Controller<br/>port 21001"]
        Workers["Model Workers<br/>ports 31000+"]
    end
    
    OpenAISDK -->|"POST /v1/chat/completions"| OpenAIAPI
    HTTPClient -->|"POST /v1/completions"| OpenAIAPI
    HFClient --> HFAPI
    CLI --> CLIModules
    
    OpenAIAPI -->|"HTTP RPC"| Controller
    HFAPI --> Workers
    CLIModules --> Workers
    
    Controller --> Workers
    
    style OpenAIAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLIModules fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [FastChat/README.md:225-232](), [FastChat/docs/openai_api.md:1-10]()

## OpenAI-Compatible RESTful API

FastChat implements an OpenAI-compatible HTTP API server that allows drop-in replacement of OpenAI services. The server is implemented in [fastchat/serve/openai_api_server.py]() and exposes endpoints matching the OpenAI API specification.

### Server Startup Sequence

The API server requires a multi-component architecture to be running:

```mermaid
sequenceDiagram
    participant User
    participant Controller as "Controller<br/>fastchat.serve.controller"
    participant Worker as "Model Worker<br/>fastchat.serve.model_worker"
    participant APIServer as "API Server<br/>fastchat.serve.openai_api_server"
    
    User->>Controller: python3 -m fastchat.serve.controller
    activate Controller
    Note over Controller: Listening on port 21001
    
    User->>Worker: python3 -m fastchat.serve.model_worker<br/>--model-path lmsys/vicuna-7b-v1.3
    activate Worker
    Worker->>Controller: Register worker metadata
    Note over Worker: Listening on port 31000
    
    User->>APIServer: python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000
    activate APIServer
    Note over APIServer: Listening on port 8000
    
    User->>APIServer: POST /v1/chat/completions
    APIServer->>Controller: Query available workers
    Controller-->>APIServer: Return worker addresses
    APIServer->>Worker: Forward inference request
    Worker-->>APIServer: Return completion
    APIServer-->>User: HTTP 200 + JSON response
```

**Sources**: [FastChat/docs/openai_api.md:11-28](), [FastChat/README.md:183-209]()

### Supported Endpoints

| Endpoint | Method | Purpose | OpenAI Reference |
|----------|--------|---------|------------------|
| `/v1/models` | GET | List available models | [Models API](https://platform.openai.com/docs/api-reference/models) |
| `/v1/chat/completions` | POST | Chat-based completions | [Chat Completions](https://platform.openai.com/docs/api-reference/chat) |
| `/v1/completions` | POST | Text completions | [Completions](https://platform.openai.com/docs/api-reference/completions) |
| `/v1/embeddings` | POST | Generate embeddings | [Embeddings](https://platform.openai.com/docs/api-reference/embeddings) |

**Sources**: [FastChat/docs/openai_api.md:6-9]()

### Endpoint: GET /v1/models

Lists all models currently registered with the controller.

**Request**:
```bash
curl http://localhost:8000/v1/models
```

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "vicuna-7b-v1.3",
      "object": "model",
      "created": 1677610602,
      "owned_by": "fastchat",
      "permission": [],
      "root": "vicuna-7b-v1.3",
      "parent": null
    }
  ]
}
```

**Sources**: [FastChat/docs/openai_api.md:70-73]()

### Endpoint: POST /v1/chat/completions

Generates chat-based completions using conversational message format.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier (e.g., "vicuna-7b-v1.3") |
| `messages` | array | Yes | - | Array of message objects with `role` and `content` |
| `temperature` | number | No | 0.7 | Sampling temperature (0.0 to 2.0) |
| `top_p` | number | No | 1.0 | Nucleus sampling parameter |
| `n` | integer | No | 1 | Number of completions to generate |
| `stream` | boolean | No | false | Whether to stream responses |
| `stop` | string/array | No | null | Sequences where generation stops |
| `max_tokens` | integer | No | inf | Maximum tokens to generate |

**Request Example**:
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello! What is your name?"}
    ],
    "temperature": 0.7,
    "max_tokens": 100
  }'
```

**Response Format**:
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! I'm Vicuna, an AI assistant created by LMSYS."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 20,
    "completion_tokens": 15,
    "total_tokens": 35
  }
}
```

**Python SDK Usage**:
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[
        {"role": "user", "content": "Hello! What is your name?"}
    ]
)

print(completion.choices[0].message.content)
```

**Sources**: [FastChat/docs/openai_api.md:75-83](), [FastChat/docs/openai_api.md:40-63]()

### Endpoint: POST /v1/completions

Generates text completions from a prompt string.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier |
| `prompt` | string/array | Yes | - | Text prompt(s) to complete |
| `max_tokens` | integer | No | 16 | Maximum tokens to generate |
| `temperature` | number | No | 1.0 | Sampling temperature |
| `top_p` | number | No | 1.0 | Nucleus sampling parameter |
| `n` | integer | No | 1 | Number of completions |
| `stream` | boolean | No | false | Whether to stream responses |
| `stop` | string/array | No | null | Stop sequences |

**Request Example**:
```bash
curl http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "prompt": "Once upon a time",
    "max_tokens": 41,
    "temperature": 0.5
  }'
```

**Response Format**:
```json
{
  "id": "cmpl-123",
  "object": "text_completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [
    {
      "text": " in a kingdom far away, there lived a brave knight...",
      "index": 0,
      "logprobs": null,
      "finish_reason": "length"
    }
  ],
  "usage": {
    "prompt_tokens": 4,
    "completion_tokens": 41,
    "total_tokens": 45
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:85-95]()

### Endpoint: POST /v1/embeddings

Generates vector embeddings for input text.

**Request Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model identifier |
| `input` | string/array | Yes | - | Text or array of texts to embed |

**Request Example**:
```bash
curl http://localhost:8000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "input": "Hello world!"
  }'
```

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.0023, -0.0012, ...],
      "index": 0
    }
  ],
  "model": "vicuna-7b-v1.3",
  "usage": {
    "prompt_tokens": 3,
    "total_tokens": 3
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:97-105]()

### Streaming Responses

Both `/v1/chat/completions` and `/v1/completions` support streaming via Server-Sent Events (SSE) when `stream=true`.

**Streaming Request Example**:
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.get("content"):
        print(chunk.choices[0].delta.content, end="")
```

**SSE Response Format**:
```
data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1677652288,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":"Once"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","object":"chat.completion.chunk","created":1677652288,"model":"vicuna-7b-v1.3","choices":[{"index":0,"delta":{"content":" upon"},"finish_reason":null}]}

data: [DONE]
```

**Sources**: [FastChat/docs/openai_api.md:65]()

### Authentication

The API server supports optional API key authentication via the `--api-keys` flag.

**Server Launch with Authentication**:
```bash
python3 -m fastchat.serve.openai_api_server \
  --host localhost \
  --port 8000 \
  --api-keys sk-key1 sk-key2
```

**Authenticated Request**:
```python
import openai

openai.api_key = "sk-key1"  # Must match a key from --api-keys
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources**: [FastChat/docs/openai_api.md:42-44]()

### Environment Configuration

The API server behavior can be adjusted via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `FASTCHAT_WORKER_API_TIMEOUT` | 100 | Request timeout in seconds for worker communication |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | - | Batch size for embedding generation (useful for OOM issues) |

**Usage Example**:
```bash
export FASTCHAT_WORKER_API_TIMEOUT=300
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
python3 -m fastchat.serve.openai_api_server --port 8000
```

**Sources**: [FastChat/docs/openai_api.md:129-143]()

### Multi-Model Worker Configuration

To serve multiple models in a single worker process, use `multi_model_worker`:

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

This is particularly efficient for PEFT (Parameter-Efficient Fine-Tuning) models that share base weights.

**Sources**: [FastChat/docs/openai_api.md:107-124]()

## Command-Line Interface

FastChat provides multiple Python modules that can be invoked via the command line for various serving and inference tasks.

### CLI Module Reference

```mermaid
graph LR
    subgraph CLIModules["fastchat.serve CLI Modules"]
        CLI["cli<br/>Interactive inference"]
        Controller["controller<br/>Worker registry"]
        ModelWorker["model_worker<br/>Single model serving"]
        VLLMWorker["vllm_worker<br/>High-performance serving"]
        MultiWorker["multi_model_worker<br/>Multiple models"]
        OpenAIServer["openai_api_server<br/>RESTful API"]
        GradioSingle["gradio_web_server<br/>Single chat UI"]
        GradioMulti["gradio_web_server_multi<br/>Arena UI"]
        TestMsg["test_message<br/>Worker connectivity test"]
    end
    
    CLI -.->|"direct inference"| LocalModel["Local Model"]
    
    ModelWorker -->|"registers with"| Controller
    VLLMWorker -->|"registers with"| Controller
    MultiWorker -->|"registers with"| Controller
    
    OpenAIServer -->|"queries"| Controller
    GradioSingle -->|"queries"| Controller
    GradioMulti -->|"queries"| Controller
    TestMsg -->|"tests"| Controller
    
    Controller -->|"routes to"| ModelWorker
    Controller -->|"routes to"| VLLMWorker
    Controller -->|"routes to"| MultiWorker
```

**Sources**: [FastChat/README.md:94-224]()

### Module: fastchat.serve.cli

Interactive command-line interface for single-model inference without requiring controller/worker architecture.

**Basic Usage**:
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Common Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--model-path` | string | Path to model weights (local or HuggingFace repo) |
| `--device` | string | Device: `cuda`, `cpu`, `mps`, `xpu` |
| `--num-gpus` | integer | Number of GPUs for model parallelism |
| `--max-gpu-memory` | string | Max memory per GPU (e.g., "8GiB") |
| `--load-8bit` | flag | Enable 8-bit quantization |
| `--cpu-offloading` | flag | Offload weights to CPU when needed |
| `--style` | string | Output style: `simple` or `rich` |

**Hardware-Specific Examples**:

**Single GPU**:
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Multiple GPUs** (model parallelism):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --num-gpus 2 \
  --max-gpu-memory 8GiB
```

**CPU Only**:
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device cpu
```

**Apple Silicon (MPS)**:
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device mps \
  --load-8bit
```

**Intel XPU** (Data Center GPUs):
```bash
source /opt/intel/oneapi/setvars.sh
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --device xpu
```

**8-bit Quantization** (reduces memory ~50%):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --load-8bit
```

**CPU Offloading** (requires 8-bit, Linux only):
```bash
python3 -m fastchat.serve.cli \
  --model-path lmsys/vicuna-7b-v1.3 \
  --load-8bit \
  --cpu-offloading
```

**Sources**: [FastChat/README.md:94-168]()

### Module: fastchat.serve.controller

Central registry and routing service for distributed model workers.

**Basic Usage**:
```bash
python3 -m fastchat.serve.controller
```

**Options**:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `0.0.0.0` | Host address to bind |
| `--port` | `21001` | Port number |
| `--dispatch-method` | `lottery` | Worker selection: `lottery` or `shortest_queue` |

**Default Endpoint**: `http://localhost:21001`

**Sources**: [FastChat/README.md:183-188](), [FastChat/docs/openai_api.md:12-16]()

### Module: fastchat.serve.model_worker

Standard model worker for serving a single model.

**Basic Usage**:
```bash
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.3
```

**Options**:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--model-path` | string | - | Model path (required) |
| `--model-names` | string | Auto | Model name(s) to register |
| `--controller-address` | string | `http://localhost:21001` | Controller URL |
| `--worker-address` | string | `http://localhost:31000` | This worker's URL |
| `--host` | string | `0.0.0.0` | Host to bind |
| `--port` | integer | `31000` | Port number |
| `--num-gpus` | integer | 1 | Number of GPUs |
| `--device` | string | `cuda` | Device type |

**Multi-Worker Setup** (distributed serving):
```bash
# Worker 0 - Vicuna-7B on GPU 0
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.3 \
  --controller http://localhost:21001 \
  --port 31000 \
  --worker http://localhost:31000

# Worker 1 - FastChat-T5 on GPU 1
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --controller http://localhost:21001 \
  --port 31001 \
  --worker http://localhost:31001
```

**Sources**: [FastChat/README.md:190-219](), [FastChat/docs/openai_api.md:18-22]()

### Module: fastchat.serve.vllm_worker

High-performance worker using vLLM engine for continuous batching and PagedAttention.

**Basic Usage**:
```bash
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-7b-v1.3
```

**Additional vLLM Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--tokenizer` | string | Tokenizer path (if different from model) |
| `--trust-remote-code` | flag | Trust remote code in model |
| `--gpu-memory-utilization` | float | GPU memory fraction (default: 0.9) |

**Sources**: [FastChat/README.md:169-173]()

### Module: fastchat.serve.multi_model_worker

Serves multiple models in a single process with shared resources.

**Basic Usage**:
```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

Particularly efficient for PEFT models sharing base weights.

**Sources**: [FastChat/docs/openai_api.md:107-124]()

### Module: fastchat.serve.openai_api_server

RESTful API server providing OpenAI-compatible endpoints.

**Basic Usage**:
```bash
python3 -m fastchat.serve.openai_api_server \
  --host localhost \
  --port 8000
```

**Options**:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | string | `localhost` | Host address |
| `--port` | integer | `8000` | Port number |
| `--controller-address` | string | `http://localhost:21001` | Controller URL |
| `--api-keys` | string[] | None | API keys for authentication |

**Sources**: [FastChat/docs/openai_api.md:24-28]()

### Module: fastchat.serve.gradio_web_server

Single-tab Gradio web interface for chatting with models.

**Basic Usage**:
```bash
python3 -m fastchat.serve.gradio_web_server
```

**Default URL**: `http://localhost:7860`

**Sources**: [FastChat/README.md:202-209]()

### Module: fastchat.serve.gradio_web_server_multi

Multi-tab Gradio interface including Chatbot Arena tabs.

**Basic Usage**:
```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

**Sources**: [FastChat/README.md:220-223]()

### Module: fastchat.serve.test_message

Tests connectivity between controller and model workers.

**Basic Usage**:
```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.3
```

**Options**:

| Option | Type | Description |
|--------|------|-------------|
| `--model-name` | string | Name of model to test |
| `--controller-address` | string | Controller URL |

**Expected Output**: Brief test completion message indicating successful communication.

**Sources**: [FastChat/README.md:196-200]()

## Hugging Face Generation API

FastChat provides a simpler Python API for direct model inference using Hugging Face conventions.

**Implementation**: [fastchat/serve/huggingface_api.py]()

This API bypasses the controller/worker architecture for direct local inference.

**Sources**: [FastChat/README.md:231-232]()

## API Command Execution Flow

The following diagram illustrates how different CLI commands interact with the FastChat architecture:

```mermaid
flowchart TB
    subgraph Commands["CLI Command Execution"]
        CLICmd["python3 -m fastchat.serve.cli"]
        ControllerCmd["python3 -m fastchat.serve.controller"]
        WorkerCmd["python3 -m fastchat.serve.model_worker"]
        APICmd["python3 -m fastchat.serve.openai_api_server"]
        GradioCmd["python3 -m fastchat.serve.gradio_web_server"]
    end
    
    subgraph Processes["Running Processes"]
        CLIProcess["CLI Process<br/>Direct model loading"]
        ControllerProcess["Controller Process<br/>port 21001"]
        WorkerProcess["Worker Process<br/>port 31000<br/>Model in memory"]
        APIProcess["API Server Process<br/>port 8000"]
        GradioProcess["Gradio Process<br/>port 7860"]
    end
    
    subgraph Communication["Inter-Process Communication"]
        RegisterRPC["Worker Registration<br/>HTTP RPC"]
        InferenceRPC["Inference Requests<br/>HTTP RPC"]
    end
    
    CLICmd -->|"starts"| CLIProcess
    ControllerCmd -->|"starts"| ControllerProcess
    WorkerCmd -->|"starts"| WorkerProcess
    APICmd -->|"starts"| APIProcess
    GradioCmd -->|"starts"| GradioProcess
    
    WorkerProcess -->|"register_worker()"| RegisterRPC
    RegisterRPC --> ControllerProcess
    
    APIProcess -->|"query workers"| ControllerProcess
    GradioProcess -->|"query workers"| ControllerProcess
    
    ControllerProcess -->|"return worker addr"| APIProcess
    ControllerProcess -->|"return worker addr"| GradioProcess
    
    APIProcess -->|"generate()"| InferenceRPC
    GradioProcess -->|"generate()"| InferenceRPC
    InferenceRPC --> WorkerProcess
    
    CLIProcess -.->|"standalone,<br/>no network"| LocalInference["Local Model Inference"]
```

**Sources**: [FastChat/README.md:175-224](), [FastChat/docs/openai_api.md:11-28]()

## Error Handling and Status Codes

The OpenAI-compatible API returns standard HTTP status codes:

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid parameters or malformed JSON |
| 401 | Unauthorized | Invalid or missing API key (when authentication enabled) |
| 404 | Not Found | Model not found or endpoint doesn't exist |
| 500 | Internal Server Error | Model inference failure or worker timeout |
| 503 | Service Unavailable | No workers available for requested model |

**Timeout Errors**: If workers don't respond within `FASTCHAT_WORKER_API_TIMEOUT` seconds (default: 100), the API returns a 500 error. Increase this for slower models/hardware.

**Sources**: [FastChat/docs/openai_api.md:129-136]()

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This page provides a comprehensive reference for FastChat's OpenAI-compatible RESTful API server. This API layer allows FastChat to serve as a drop-in replacement for OpenAI's API, enabling seamless integration with existing tools and libraries that depend on OpenAI's API format.

**Scope**: This document covers the OpenAI-compatible API endpoints (`/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/models`), request/response formats, authentication, and configuration options. For information about the broader serving architecture, see [Core Architecture](#3). For LangChain-specific integration patterns, see [LangChain Integration](#9.1).

---

## Overview

The OpenAI API server (`openai_api_server.py`) implements a RESTful API layer that translates OpenAI-formatted requests into FastChat's internal model worker protocol. This enables compatibility with the `openai-python` SDK and any other clients that follow OpenAI's API specifications.

**Key Features**:
- Full compatibility with OpenAI's Chat Completions, Completions, and Embeddings APIs
- Support for streaming responses
- Authentication via API keys (optional)
- Multi-model routing through the controller
- Configurable timeouts and batch sizes

**Sources**: [FastChat/docs/openai_api.md:1-10]()

---

## Architecture

### Component Interaction

The OpenAI API server operates as a frontend to FastChat's distributed serving infrastructure. It translates OpenAI-format API calls into internal RPC requests to model workers.

```mermaid
graph TB
    Client["Client<br/>(openai-python SDK, cURL)"]
    APIServer["OpenAI API Server<br/>fastchat.serve.openai_api_server<br/>:8000"]
    Controller["Controller<br/>fastchat.serve.controller<br/>:21001"]
    Worker1["Model Worker 1<br/>fastchat.serve.model_worker<br/>vicuna-7b-v1.3"]
    Worker2["Model Worker 2<br/>fastchat.serve.model_worker<br/>longchat-7b-16k"]
    
    Client -->|"HTTP POST /v1/chat/completions"| APIServer
    Client -->|"HTTP POST /v1/completions"| APIServer
    Client -->|"HTTP POST /v1/embeddings"| APIServer
    Client -->|"HTTP GET /v1/models"| APIServer
    
    APIServer -->|"get_worker_address(model)"| Controller
    Controller -->|"returns worker_addr"| APIServer
    APIServer -->|"generate_stream() RPC"| Worker1
    APIServer -->|"generate_stream() RPC"| Worker2
    
    Worker1 -->|"response chunks"| APIServer
    Worker2 -->|"response chunks"| APIServer
    APIServer -->|"OpenAI-format response"| Client
```
**OpenAI API Server Request Flow**: Client requests are received by the API server, which queries the controller for the appropriate worker address, then forwards the generation request via RPC and translates the response back to OpenAI format.

**Sources**: [FastChat/docs/openai_api.md:11-28]()

---

### Service Startup Sequence

The OpenAI-compatible API requires three services to be running in a specific order:

```mermaid
sequenceDiagram
    participant Admin
    participant Controller
    participant Worker
    participant APIServer
    participant Client
    
    Admin->>Controller: python3 -m fastchat.serve.controller
    Controller-->>Admin: Listening on :21001
    
    Admin->>Worker: python3 -m fastchat.serve.model_worker<br/>--model-path lmsys/vicuna-7b-v1.3
    Worker->>Controller: register_worker(model_name, worker_addr)
    Controller-->>Worker: Registration confirmed
    
    Admin->>APIServer: python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000
    APIServer->>Controller: Connect to controller
    APIServer-->>Admin: API server ready at localhost:8000
    
    Client->>APIServer: POST /v1/chat/completions
    APIServer->>Controller: get_worker_address("vicuna-7b-v1.3")
    Controller-->>APIServer: worker_addr
    APIServer->>Worker: generate_stream(prompt)
    Worker-->>APIServer: response_stream
    APIServer-->>Client: OpenAI-format response
```
**Service Initialization Sequence**: The controller must start first, followed by model workers that register themselves, and finally the API server that connects to the controller.

**Sources**: [FastChat/docs/openai_api.md:12-28]()

---

## Supported Endpoints

FastChat implements the following OpenAI API v1 endpoints:

| Endpoint | HTTP Method | Purpose | Reference |
|----------|-------------|---------|-----------|
| `/v1/models` | GET | List available models | [OpenAI Models API](https://platform.openai.com/docs/api-reference/models) |
| `/v1/chat/completions` | POST | Chat-based completions | [OpenAI Chat API](https://platform.openai.com/docs/api-reference/chat) |
| `/v1/completions` | POST | Text completions | [OpenAI Completions API](https://platform.openai.com/docs/api-reference/completions) |
| `/v1/embeddings` | POST | Generate embeddings | [OpenAI Embeddings API](https://platform.openai.com/docs/api-reference/embeddings) |

**Sources**: [FastChat/docs/openai_api.md:6-9]()

---

### Chat Completions

The `/v1/chat/completions` endpoint accepts a conversation history and generates a response from the model. This is the primary endpoint for chat-based interactions.

**Request Format**:
```json
{
  "model": "vicuna-7b-v1.3",
  "messages": [
    {"role": "user", "content": "Hello! What is your name?"}
  ],
  "temperature": 0.7,
  "max_tokens": 256,
  "stream": false
}
```

**Key Parameters**:
- `model` (string, required): Model identifier registered with the controller
- `messages` (array, required): Conversation history with `role` and `content` fields
- `temperature` (float, optional): Sampling temperature (0.0-2.0)
- `max_tokens` (integer, optional): Maximum tokens to generate
- `stream` (boolean, optional): Enable streaming responses

**Response Format**:
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "Hello! I'm Vicuna, a language model trained by researchers from Large Model Systems Organization (LMSYS)."
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:56-62](), [FastChat/docs/openai_api.md:75-83]()

---

### Completions

The `/v1/completions` endpoint provides text completion (non-chat format) for models that work better with raw prompts.

**Request Format**:
```json
{
  "model": "vicuna-7b-v1.3",
  "prompt": "Once upon a time",
  "max_tokens": 64,
  "temperature": 0.5,
  "top_p": 1.0,
  "n": 1,
  "stream": false
}
```

**Key Parameters**:
- `model` (string, required): Model identifier
- `prompt` (string or array, required): Text prompt(s) to complete
- `max_tokens` (integer, optional): Maximum tokens to generate
- `temperature` (float, optional): Sampling temperature
- `top_p` (float, optional): Nucleus sampling parameter
- `n` (integer, optional): Number of completions to generate

**Response Format**:
```json
{
  "id": "cmpl-123",
  "object": "text_completion",
  "created": 1677652288,
  "model": "vicuna-7b-v1.3",
  "choices": [{
    "text": " in a land far away, there lived a wise old wizard.",
    "index": 0,
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 4,
    "completion_tokens": 13,
    "total_tokens": 17
  }
}
```

**Sources**: [FastChat/docs/openai_api.md:51-54](), [FastChat/docs/openai_api.md:85-95]()

---

### Embeddings

The `/v1/embeddings` endpoint generates vector embeddings for input text, useful for semantic search and similarity tasks.

**Request Format**:
```json
{
  "model": "vicuna-7b-v1.3",
  "input": "Hello world!"
}
```

**Key Parameters**:
- `model` (string, required): Model identifier
- `input` (string or array, required): Input text(s) to embed

**Response Format**:
```json
{
  "object": "list",
  "data": [{
    "object": "embedding",
    "embedding": [0.023, -0.015, 0.089, ...],
    "index": 0
  }],
  "model": "vicuna-7b-v1.3",
  "usage": {
    "prompt_tokens": 3,
    "total_tokens": 3
  }
}
```

**Performance Note**: Embedding generation can be memory-intensive for large batches. Use the `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` environment variable to control batch size (see [Configuration](#configuration)).

**Sources**: [FastChat/docs/openai_api.md:97-105](), [FastChat/docs/openai_api.md:138-143]()

---

### List Models

The `/v1/models` endpoint returns all models currently registered with the controller.

**Request**:
```bash
curl http://localhost:8000/v1/models
```

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "vicuna-7b-v1.3",
      "object": "model",
      "created": 1677610602,
      "owned_by": "lmsys",
      "permission": [],
      "root": "vicuna-7b-v1.3",
      "parent": null
    },
    {
      "id": "longchat-7b-16k",
      "object": "model",
      "created": 1677610602,
      "owned_by": "lmsys",
      "permission": [],
      "root": "longchat-7b-16k",
      "parent": null
    }
  ]
}
```

**Sources**: [FastChat/docs/openai_api.md:70-73]()

---

## Launching the API Server

### Basic Launch Sequence

1. **Start the Controller**:
```bash
python3 -m fastchat.serve.controller
```
The controller listens on port `21001` by default and manages worker registration.

2. **Start Model Worker(s)**:
```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```
Each worker loads a model and registers with the controller. Workers listen on port `31000+` by default.

3. **Start the OpenAI API Server**:
```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```
The API server connects to the controller and exposes OpenAI-compatible endpoints on port `8000`.

**Sources**: [FastChat/docs/openai_api.md:12-28]()

---

### Command-Line Options

The `openai_api_server` module accepts the following key arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | `0.0.0.0` | API server bind address |
| `--port` | `8000` | API server port |
| `--controller-address` | `http://localhost:21001` | Controller URL |
| `--api-keys` | None | Comma-separated list of valid API keys |
| `--allow-credentials` | False | Enable CORS credentials |
| `--allowed-origins` | `["*"]` | CORS allowed origins |
| `--allowed-methods` | `["*"]` | CORS allowed methods |
| `--allowed-headers` | `["*"]` | CORS allowed headers |

**Example with API Key Authentication**:
```bash
python3 -m fastchat.serve.openai_api_server \
    --host 0.0.0.0 \
    --port 8000 \
    --api-keys sk-XXXXXX,sk-YYYYYY
```

When `--api-keys` is specified, clients must provide a valid key in the `Authorization` header.

**Sources**: [FastChat/docs/openai_api.md:24-28](), [FastChat/docs/openai_api.md:42-45]()

---

## Using the API

### OpenAI Python SDK

The API server is fully compatible with the official `openai-python` library. Install the library:

```bash
pip install --upgrade openai
```

**Example - Chat Completion**:
```python
import openai

# Set API base to FastChat server
openai.api_key = "EMPTY"  # or valid key if --api-keys is set
openai.api_base = "http://localhost:8000/v1"

model = "vicuna-7b-v1.3"

# Chat completion
completion = openai.ChatCompletion.create(
    model=model,
    messages=[{"role": "user", "content": "Hello! What is your name?"}]
)
print(completion.choices[0].message.content)
```

**Example - Text Completion**:
```python
# Text completion
prompt = "Once upon a time"
completion = openai.Completion.create(
    model=model,
    prompt=prompt,
    max_tokens=64
)
print(prompt + completion.choices[0].text)
```

**Authentication**: If the API server is launched with `--api-keys`, set `openai.api_key` to a valid key from that list. Otherwise, any value (including `"EMPTY"`) will work.

**Sources**: [FastChat/docs/openai_api.md:32-63]()

---

### Streaming Responses

Both chat completions and completions support streaming, allowing incremental response generation:

```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

# Streaming chat completion
for chunk in openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
):
    if chunk.choices[0].delta.get("content"):
        print(chunk.choices[0].delta.content, end="", flush=True)
```

The API server streams responses using Server-Sent Events (SSE) format, compatible with OpenAI's streaming protocol.

**Sources**: [FastChat/docs/openai_api.md:65-65]()

---

### cURL Examples

cURL provides a lightweight method to test the API server without SDK dependencies.

**List Models**:
```bash
curl http://localhost:8000/v1/models
```

**Chat Completions**:
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Hello! What is your name?"}]
  }'
```

**Text Completions**:
```bash
curl http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "prompt": "Once upon a time",
    "max_tokens": 41,
    "temperature": 0.5
  }'
```

**Embeddings**:
```bash
curl http://localhost:8000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "input": "Hello world!"
  }'
```

**With Authentication**:
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-XXXXXX" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**Sources**: [FastChat/docs/openai_api.md:67-105]()

---

## Configuration

### Environment Variables

The OpenAI API server behavior can be customized using environment variables:

#### FASTCHAT_WORKER_API_TIMEOUT

Controls the maximum time (in seconds) the API server waits for a worker response before timing out.

**Default**: 100 seconds

**Usage**:
```bash
export FASTCHAT_WORKER_API_TIMEOUT=300  # 5 minutes for slow models
python3 -m fastchat.serve.openai_api_server --port 8000
```

This is useful when serving large models on slower hardware or when generating long sequences.

**Sources**: [FastChat/docs/openai_api.md:131-136]()

---

#### FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE

Controls the batch size for embedding generation requests. Smaller batch sizes reduce memory usage but may increase latency.

**Default**: Implementation-dependent (typically 32 or more)

**Usage**:
```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1  # Process one embedding at a time
python3 -m fastchat.serve.openai_api_server --port 8000
```

Use this to prevent OOM (Out of Memory) errors when generating embeddings for large texts or with limited GPU memory.

**Sources**: [FastChat/docs/openai_api.md:138-143]()

---

### API Key Authentication

The API server supports optional API key authentication via the `--api-keys` flag:

```bash
python3 -m fastchat.serve.openai_api_server \
    --port 8000 \
    --api-keys sk-XXXXXX,sk-YYYYYY,sk-ZZZZZZ
```

When API keys are configured:
- Clients must include `Authorization: Bearer <key>` header
- Invalid or missing keys result in 401 Unauthorized responses
- Multiple keys can be specified as comma-separated values

**Client Configuration**:
```python
import openai

openai.api_key = "sk-XXXXXX"  # Must match one of the configured keys
openai.api_base = "http://localhost:8000/v1"
```

**Note**: If `--api-keys` is not specified, the API server accepts requests without authentication. The `api_key` parameter is ignored in this case.

**Sources**: [FastChat/docs/openai_api.md:42-45]()

---

## Multi-Model Serving

### Using Multi-Model Worker

For efficient serving of multiple models on the same hardware, FastChat provides `multi_model_worker`, which loads multiple models into a single process:

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

This configuration:
- Loads both models into the same GPU(s)
- Shares resources across models
- Registers both models with the controller
- Particularly efficient for PEFT models that share base weights

**Architecture with Multi-Model Worker**:

```mermaid
graph TB
    Client["Client"]
    APIServer["OpenAI API Server<br/>:8000"]
    Controller["Controller<br/>:21001"]
    MultiWorker["Multi-Model Worker<br/>:31000"]
    
    subgraph "Single Process"
        Model1["vicuna-7b-v1.3<br/>Model Instance"]
        Model2["longchat-7b-16k<br/>Model Instance"]
        SharedBase["Shared Base Weights<br/>(for PEFT models)"]
    end
    
    Client -->|"POST /v1/chat/completions<br/>model: vicuna-7b-v1.3"| APIServer
    APIServer --> Controller
    Controller -->|"route to multi_model_worker"| MultiWorker
    MultiWorker --> Model1
    MultiWorker --> Model2
    Model1 -.->|"uses"| SharedBase
    Model2 -.->|"uses"| SharedBase
    MultiWorker -->|"response"| APIServer
    APIServer -->|"response"| Client
```
**Multi-Model Worker Architecture**: Multiple models share a single worker process and can share base weights when using PEFT adapters, reducing memory footprint.

**Optimization Note**: Base model weight sharing is optimized for PEFT (Parameter-Efficient Fine-Tuning) models. Full fine-tuned models do not benefit from weight sharing.

**Sources**: [FastChat/docs/openai_api.md:107-125]()

---

## Integration Examples

### LangChain Integration

The OpenAI API server enables seamless FastChat integration with LangChain:

```python
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage

# Configure LangChain to use FastChat
llm = ChatOpenAI(
    model_name="vicuna-7b-v1.3",
    openai_api_key="EMPTY",
    openai_api_base="http://localhost:8000/v1",
    max_tokens=256
)

# Use as drop-in replacement for OpenAI
messages = [HumanMessage(content="What is the capital of France?")]
response = llm(messages)
print(response.content)
```

For detailed LangChain integration patterns, see [LangChain Integration](#9.1).

**Sources**: [FastChat/docs/openai_api.md:126-127]()

---

## Request/Response Format Details

### Common Response Fields

All API responses follow OpenAI's format conventions:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier for the completion |
| `object` | string | Object type (`chat.completion`, `text_completion`, `embedding`, etc.) |
| `created` | integer | Unix timestamp of creation |
| `model` | string | Model identifier used for generation |
| `choices` | array | Array of completion choices |
| `usage` | object | Token usage statistics |

### Token Usage

All completion endpoints return token usage information:

```json
{
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  }
}
```

- `prompt_tokens`: Number of tokens in the input
- `completion_tokens`: Number of tokens generated
- `total_tokens`: Sum of prompt and completion tokens

---

## Known Limitations and Future Work

The following OpenAI API features are not yet implemented:

| Feature | Status | Tracking |
|---------|--------|----------|
| `logprobs` parameter | Not implemented | Planned |
| `logit_bias` parameter | Not implemented | Planned |
| `user` parameter | Not implemented | Planned |
| `presence_penalty` parameter | Not implemented | Planned |
| `frequency_penalty` parameter | Not implemented | Planned |
| `/v1/edits` endpoint | Not implemented | Planned |
| `/v1/models/{model}` endpoint | Not implemented | Planned |
| Model permissions metadata | Not implemented | Planned |
| Rate limiting | Not implemented | Planned |

For the most current status, refer to the todos section in the implementation.

**Sources**: [FastChat/docs/openai_api.md:145-152]()

---

## Troubleshooting

### Timeout Errors

**Symptom**: Requests fail with timeout errors after 100 seconds.

**Solution**: Increase the timeout using the environment variable:
```bash
export FASTCHAT_WORKER_API_TIMEOUT=300
```

This commonly occurs with:
- Large models (30B+)
- Long sequence generation (>1000 tokens)
- Slower hardware (CPU inference, older GPUs)

---

### OOM During Embedding Generation

**Symptom**: Worker crashes or returns errors when generating embeddings.

**Solution**: Reduce the embedding batch size:
```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

This is particularly important when:
- Processing long documents
- Using models with large hidden states
- Running on GPUs with limited memory

---

### Connection Refused Errors

**Symptom**: API server cannot connect to controller.

**Solution**: Verify the controller is running and accessible:
```bash
curl http://localhost:21001/test_connection
```

Ensure the controller address is correctly specified:
```bash
python3 -m fastchat.serve.openai_api_server \
    --controller-address http://localhost:21001
```

---

### Model Not Found

**Symptom**: API returns error that model is not available.

**Solution**: 
1. List available models:
```bash
curl http://localhost:8000/v1/models
```

2. Verify worker is registered with controller:
```bash
curl http://localhost:21001/list_models
```

3. Ensure model name in request matches registered name exactly (case-sensitive).

**Sources**: [FastChat/docs/openai_api.md:131-143]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)

</details>



## Purpose and Scope

This page provides a complete reference for the FastChat command-line interface (CLI), which enables interactive inference with supported language models through a terminal-based interface. The CLI is implemented in the `fastchat.serve.cli` module and provides a straightforward way to chat with models without requiring a web server or API setup.

For information about the OpenAI-compatible API endpoints, see [OpenAI-Compatible API](#8.1). For web-based interaction, see [Quick Start - Web UI](#2.3). For production serving with distributed workers, see [Model Workers](#3.2).

## CLI Module Architecture

The CLI provides a direct interface to load and interact with language models through Python's module execution (`python3 -m fastchat.serve.cli`). The system handles model loading, conversation management, and streaming inference in a single process.

**Diagram: CLI Execution Flow**

```mermaid
graph TB
    User["User Terminal"]
    CLI["fastchat.serve.cli module"]
    ModelLoader["Model Loading System"]
    Conversation["Conversation Manager"]
    Inference["Inference Engine"]
    Output["Streaming Output Handler"]
    
    User -->|"python3 -m fastchat.serve.cli"| CLI
    CLI --> ModelLoader
    ModelLoader -->|"loads model from"| HFRepo["Hugging Face Hub<br/>or Local Path"]
    ModelLoader -->|"initializes"| Inference
    CLI --> Conversation
    Conversation -->|"manages turn history"| Templates["Conversation Templates"]
    User -->|"enters prompt"| Conversation
    Conversation --> Inference
    Inference --> Output
    Output -->|"displays tokens"| User
    
    Templates -.->|"formats prompts for"| Models["Vicuna, LLaMA, Alpaca<br/>ChatGLM, FastChat-T5, etc."]
```

Sources: [FastChat/README.md:94-174]()

## Basic Invocation

The CLI is invoked as a Python module with the `-m` flag. The minimum required argument is `--model-path`, which can be either a local directory containing model weights or a Hugging Face repository identifier.

```bash
python3 -m fastchat.serve.cli --model-path <model_path>
```

**Example invocations:**

```bash
# Using Hugging Face repository
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Using local weights
python3 -m fastchat.serve.cli --model-path /path/to/local/model

# With model name specification
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 --model-name vicuna-13b
```

Sources: [FastChat/README.md:72-76](), [FastChat/README.md:94-112]()

## Command-Line Arguments Reference

### Core Arguments

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--model-path` | string | Path to model weights (local or HF repo) | Required |
| `--model-name` | string | Override model name for conversation template | Auto-detected |
| `--device` | string | Device type: `cuda`, `cpu`, `mps`, `xpu` | `cuda` |
| `--gpus` | string | Comma-separated GPU IDs to use | All available |
| `--num-gpus` | int | Number of GPUs for model parallelism | 1 |
| `--max-gpu-memory` | string | Max memory per GPU (e.g., `13Gib`, `8GiB`) | None |
| `--load-8bit` | flag | Enable 8-bit quantization | False |
| `--cpu-offloading` | flag | Offload weights to CPU (requires 8-bit) | False |
| `--conv-template` | string | Conversation template name | Auto-detected |
| `--conv-system-msg` | string | Override system message | Template default |
| `--temperature` | float | Sampling temperature | 0.7 |
| `--repetition-penalty` | float | Penalty for repeated tokens | 1.0 |
| `--max-new-tokens` | int | Maximum tokens to generate | 512 |
| `--no-history` | flag | Disable conversation history | False |
| `--style` | string | Output style: `simple`, `rich` (experimental) | `simple` |
| `--debug` | flag | Enable debug logging | False |

Sources: [FastChat/README.md:94-174]()

## Hardware Configuration

### Single GPU Configuration

The default configuration uses a single GPU. Memory requirements vary by model size:
- **Vicuna-7B**: ~14GB GPU memory
- **Vicuna-13B**: ~28GB GPU memory
- **Vicuna-33B**: ~60GB+ GPU memory

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3
```

**Diagram: Hardware Configuration Options**

```mermaid
graph LR
    subgraph "Single GPU"
        S1["--model-path MODEL"]
        S2["Uses CUDA:0<br/>Full model on GPU"]
    end
    
    subgraph "Multi-GPU Parallelism"
        M1["--num-gpus 2"]
        M2["Model sharded<br/>across GPUs"]
        M3["--max-gpu-memory 8GiB"]
    end
    
    subgraph "CPU-Only"
        C1["--device cpu"]
        C2["No GPU required<br/>30GB+ RAM needed"]
    end
    
    subgraph "Metal Backend"
        MP1["--device mps"]
        MP2["Apple Silicon GPUs<br/>M1/M2 Macs"]
    end
    
    subgraph "Intel XPU"
        X1["--device xpu"]
        X2["Arc A-Series<br/>Data Center GPUs"]
    end
    
    S1 --> S2
    M1 --> M2
    M2 --> M3
    C1 --> C2
    MP1 --> MP2
    X1 --> X2
```

Sources: [FastChat/README.md:106-112]()

### Multiple GPU Configuration

Model parallelism distributes model weights across multiple GPUs on the same machine, aggregating memory. The `--num-gpus` argument controls the number of GPUs to use.

```bash
# Use 2 GPUs with automatic device mapping
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --num-gpus 2

# Specify maximum memory per GPU for better activation allocation
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --num-gpus 2 --max-gpu-memory 8GiB
```

The `--max-gpu-memory` argument limits memory allocated for model weights on each GPU, allowing more memory for activations and enabling longer context lengths or larger batch sizes.

Sources: [FastChat/README.md:114-127]()

### CPU-Only Configuration

Models can run entirely on CPU without GPU acceleration. This requires significantly more RAM:
- **Vicuna-7B**: ~30GB CPU memory
- **Vicuna-13B**: ~60GB CPU memory

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --device cpu
```

Sources: [FastChat/README.md:129-133]()

### Metal Backend (Apple Silicon)

Mac computers with Apple Silicon (M1/M2) or AMD GPUs can use the Metal Performance Shaders (MPS) backend for GPU acceleration. Requires PyTorch >= 2.0.

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --device mps --load-8bit
```

**Performance**: Vicuna-7B runs on 32GB M1 MacBook at 1-2 tokens/second.

Sources: [FastChat/README.md:135-141]()

### Intel XPU Backend

Intel Data Center and Arc A-Series GPUs are supported via Intel Extension for PyTorch. Requires environment setup:

```bash
source /opt/intel/oneapi/setvars.sh
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --device xpu
```

**Supported Hardware**: Intel Arc A770 16GB can run Vicuna-7B.

Sources: [FastChat/README.md:143-153]()

## Memory Management

**Diagram: Memory Optimization Strategies**

```mermaid
graph TB
    Model["Model Loading Strategy"]
    
    Full["Full Precision (FP16/FP32)<br/>Highest quality<br/>~28GB for 13B model"]
    Load8["--load-8bit<br/>8-bit quantization<br/>~14GB for 13B model<br/>Slight quality degradation"]
    CPUOff["--cpu-offloading<br/>(requires --load-8bit)<br/>Offload to CPU RAM<br/>Linux only, bitsandbytes"]
    MaxMem["--max-gpu-memory<br/>Limit weight memory<br/>More activation memory"]
    
    Model --> Full
    Model --> Load8
    Load8 --> CPUOff
    Model --> MaxMem
    
    Full -.->|"OOM error"| Load8
    Load8 -.->|"Still OOM"| CPUOff
```

Sources: [FastChat/README.md:155-167]()

### 8-bit Quantization

The `--load-8bit` flag enables 8-bit compression, reducing memory usage by approximately 50% with minimal quality degradation. Compatible with CPU, GPU, and Metal backends.

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --load-8bit
```

**Use Case**: Vicuna-13B with 8-bit compression runs on single GPU with 16GB VRAM (RTX 3090, RTX 4080, T4, V100 16GB, AMD RX 6800 XT).

Sources: [FastChat/README.md:155-164]()

### CPU Offloading

The `--cpu-offloading` flag offloads weights that don't fit on GPU to CPU memory. Requirements:
- Must be used with `--load-8bit`
- Requires `bitsandbytes` package
- **Linux only** (not available on Windows or macOS)

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --load-8bit --cpu-offloading
```

Sources: [FastChat/README.md:166-167]()

### Maximum GPU Memory Control

The `--max-gpu-memory` argument specifies the maximum memory per GPU for storing model weights, allowing more memory for activations:

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.3 --num-gpus 2 --max-gpu-memory 8GiB
```

This addresses cases where automatic device mapping doesn't perfectly balance memory across GPUs.

Sources: [FastChat/README.md:120-127]()

## Advanced Quantization Techniques

While the CLI's built-in `--load-8bit` provides basic quantization, FastChat supports additional 4-bit quantization methods through specialized configurations:

### GPTQ 4-bit Quantization

GPTQ provides 4-bit quantization for LLaMA models. Requires GPTQ-for-LLaMa installation. See [Model Quantization](#4.4) for detailed setup instructions.

Sources: [FastChat/README.md:171]()

### AWQ 4-bit Quantization

AWQ (Activation-aware Weight Quantization) provides 4-bit inference with improved quality. Requires mit-han-lab/llm-awq installation. See [AWQ 4-bit Quantization](#4.4.2) for detailed setup.

Sources: [FastChat/README.md:172]()

## Conversation Management

### Conversation Templates

The CLI automatically detects and applies appropriate conversation templates based on the model. Templates format prompts according to each model's training format (e.g., Vicuna uses a specific format with `USER:` and `ASSISTANT:` markers).

**Template Override**: Use `--conv-template` to manually specify a conversation template:

```bash
python3 -m fastchat.serve.cli --model-path <path> --conv-template vicuna_v1.1
```

Sources: [FastChat/README.md:100-104]()

### History Management

By default, the CLI maintains conversation history across turns. To disable history and treat each input independently:

```bash
python3 -m fastchat.serve.cli --model-path <path> --no-history
```

### System Message Override

The `--conv-system-msg` argument overrides the default system message for supported models:

```bash
python3 -m fastchat.serve.cli --model-path <path> --conv-system-msg "You are a helpful coding assistant."
```

## Generation Parameters

### Temperature and Sampling

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `--temperature` | Controls randomness in sampling. Higher = more random | 0.7 | 0.0 - 2.0 |
| `--repetition-penalty` | Penalty for repeating tokens | 1.0 | 1.0+ |
| `--max-new-tokens` | Maximum tokens to generate per response | 512 | 1+ |

Example:
```bash
python3 -m fastchat.serve.cli --model-path <path> --temperature 0.9 --repetition-penalty 1.2 --max-new-tokens 1024
```

## Output Formatting

### Rich Text Output (Experimental)

The `--style rich` flag enables enhanced text output with better streaming quality for non-ASCII content. This may not work properly on all terminal emulators.

```bash
python3 -m fastchat.serve.cli --model-path <path> --style rich
```

**Note**: This is an experimental feature and may have compatibility issues with certain terminal configurations.

Sources: [FastChat/README.md:98]()

## Model-Specific Examples

### Vicuna Models

```bash
# Vicuna 7B (v1.5)
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5

# Vicuna 7B with 16K context
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-16k

# Vicuna 13B
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5

# Vicuna 13B with 16K context (requires transformers>=4.31)
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5-16k

# Vicuna 33B
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-33b-v1.3
```

Sources: [FastChat/README.md:70-77]()

### LongChat Models

```bash
# LongChat 7B with 32K context
python3 -m fastchat.serve.cli --model-path lmsys/longchat-7b-32k-v1.5
```

Sources: [FastChat/README.md:80-86]()

### FastChat-T5

```bash
# FastChat-T5 3B
python3 -m fastchat.serve.cli --model-path lmsys/fastchat-t5-3b-v1.0
```

Sources: [FastChat/README.md:87-93]()

## Testing the CLI

The repository includes automated testing for CLI functionality:

```bash
python3 test_cli.py
```

This test script validates basic CLI operations including model loading, inference, and conversation management.

Sources: [FastChat/docs/commands/test_process.md:1-5]()

## Debug Mode

Enable debug logging for troubleshooting:

```bash
python3 -m fastchat.serve.cli --model-path <path> --debug
```

Debug mode provides detailed logging of:
- Model loading process
- Device mapping decisions
- Memory allocation
- Tokenization steps
- Generation parameters

## Comparison with Other Interfaces

| Feature | CLI | Web UI | API Server |
|---------|-----|--------|------------|
| Setup Complexity | Simple (single command) | Moderate (3 components) | Moderate (3 components) |
| Multi-user Support | No | Yes | Yes |
| Programmatic Access | No | No | Yes |
| Memory Overhead | Low | Medium | Medium |
| Use Case | Quick testing, personal use | Interactive demos, multiple users | Integration with apps |

For distributed serving with multiple users, see [Model Workers](#3.2) and [Web Server](#3.4).

For programmatic access and integration with external applications, see [OpenAI-Compatible API](#8.1).

Sources: [FastChat/README.md:175-224]()

---

# Page: Integration Guides

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This document provides an overview of FastChat's integration capabilities with external tools, frameworks, and applications. FastChat implements an OpenAI-compatible API layer that enables seamless integration with third-party tools designed for OpenAI's API, allowing FastChat to serve as a local, open-source replacement for OpenAI services.

**Scope:** This page covers the general integration architecture, API compatibility layer, environment configuration, and common integration patterns. For specific framework integrations, see [LangChain Integration](#9.1) and [OpenAI SDK Compatibility](#9.2).

Related pages:
- For API endpoint specifications and request/response formats, see [OpenAI-Compatible API](#8.1)
- For deployment configurations, see [Deployment](#7)
- For production considerations, see [Production Best Practices](#7.3)

---

## Integration Architecture

FastChat's integration strategy centers on **OpenAI API compatibility**. By implementing OpenAI's REST API specification, FastChat enables any tool or framework designed for OpenAI to work with locally-hosted open-source models without code modifications.

### High-Level Integration Flow

```mermaid
graph TB
    subgraph "External Applications"
        LangChain["LangChain Framework<br/>langchain.chat_models.ChatOpenAI"]
        OpenAISDK["openai-python SDK<br/>openai.ChatCompletion.create()"]
        CustomApp["Custom Applications<br/>HTTP Clients, cURL"]
    end
    
    subgraph "FastChat Integration Layer"
        APIServer["openai_api_server.py<br/>Port 8000<br/>Endpoints: /v1/chat/completions<br/>/v1/completions<br/>/v1/embeddings"]
    end
    
    subgraph "FastChat Core"
        Controller["controller.py<br/>Worker Registry<br/>Request Router"]
        Worker1["model_worker.py<br/>Model: vicuna-7b-v1.3<br/>Aliases: gpt-3.5-turbo"]
        Worker2["vllm_worker.py<br/>Model: llama-2-13b<br/>Aliases: text-davinci-003"]
    end
    
    subgraph "Models"
        Model1["Vicuna 7B v1.3<br/>HuggingFace Weights"]
        Model2["Llama 2 13B<br/>Local Weights"]
    end
    
    LangChain -->|"HTTP POST<br/>base_url=localhost:8000"| APIServer
    OpenAISDK -->|"openai.api_base<br/>openai.api_key"| APIServer
    CustomApp -->|"REST API Calls"| APIServer
    
    APIServer -->|"generate_completion_stream()<br/>generate_embeddings()"| Controller
    Controller -->|"RPC: generate_stream()"| Worker1
    Controller -->|"RPC: generate_stream()"| Worker2
    
    Worker1 --> Model1
    Worker2 --> Model2
```

**Diagram: FastChat Integration Architecture**

**Key Integration Points:**

| Component | Module | Purpose |
|-----------|--------|---------|
| OpenAI API Server | `fastchat.serve.openai_api_server` | HTTP server implementing OpenAI API specification |
| Controller | `fastchat.serve.controller` | Worker registry and request routing |
| Model Workers | `fastchat.serve.model_worker`, `fastchat.serve.vllm_worker` | Model inference engines with model name aliasing |
| Client Applications | External | Any tool supporting OpenAI API format |

**Sources:** [FastChat/docs/openai_api.md:1-152](), [FastChat/docs/langchain_integration.md:1-91]()

---

## OpenAI-Compatible API Layer

The `openai_api_server` module provides a FastAPI-based HTTP server that implements the OpenAI API specification. This compatibility layer is the primary integration mechanism for external applications.

### Supported API Endpoints

```mermaid
graph LR
    subgraph "OpenAI API Specification"
        ChatCompletions["/v1/chat/completions<br/>Chat-based interactions"]
        Completions["/v1/completions<br/>Text completion"]
        Embeddings["/v1/embeddings<br/>Vector embeddings"]
        Models["/v1/models<br/>List available models"]
    end
    
    subgraph "FastChat Implementation"
        APIServerModule["openai_api_server.py<br/>app = FastAPI()"]
    end
    
    subgraph "Handler Functions"
        ChatHandler["create_chat_completion()<br/>generate_completion_stream()"]
        CompHandler["create_completion()<br/>generate_completion()"]
        EmbedHandler["create_embeddings()<br/>get_embedding()"]
        ModelHandler["show_available_models()"]
    end
    
    ChatCompletions --> APIServerModule
    Completions --> APIServerModule
    Embeddings --> APIServerModule
    Models --> APIServerModule
    
    APIServerModule --> ChatHandler
    APIServerModule --> CompHandler
    APIServerModule --> EmbedHandler
    APIServerModule --> ModelHandler
```

**Diagram: OpenAI API Endpoint Mapping**

| Endpoint | OpenAI Equivalent | Request Format | Response Format |
|----------|-------------------|----------------|-----------------|
| `POST /v1/chat/completions` | Chat Completions API | `{"model": str, "messages": list}` | `{"choices": [...], "usage": {...}}` |
| `POST /v1/completions` | Completions API | `{"model": str, "prompt": str}` | `{"choices": [...], "usage": {...}}` |
| `POST /v1/embeddings` | Embeddings API | `{"model": str, "input": str\|list}` | `{"data": [...], "usage": {...}}` |
| `GET /v1/models` | Models API | N/A | `{"data": [{"id": str, ...}]}` |

**Sources:** [FastChat/docs/openai_api.md:1-152]()

---

## Integration Patterns

FastChat supports multiple integration patterns depending on the use case and existing infrastructure.

### Pattern 1: Direct OpenAI SDK Replacement

External applications using the `openai-python` SDK can integrate with FastChat by changing two configuration parameters:

```mermaid
graph LR
    subgraph "Configuration Change"
        OriginalConfig["Original:<br/>openai.api_key = 'sk-...'<br/>openai.api_base = 'https://api.openai.com/v1'"]
        FastChatConfig["FastChat:<br/>openai.api_key = 'EMPTY'<br/>openai.api_base = 'http://localhost:8000/v1'"]
    end
    
    subgraph "Application Code"
        AppCode["openai.ChatCompletion.create()<br/>openai.Completion.create()<br/>openai.Embedding.create()"]
    end
    
    OriginalConfig -.->|"No code changes"| AppCode
    FastChatConfig -.->|"No code changes"| AppCode
```

**Diagram: Drop-in Replacement Pattern**

**Implementation Steps:**

1. Set `openai.api_base` to FastChat server URL
2. Set `openai.api_key` to `"EMPTY"` (or any string if `--api-keys` not used)
3. Application code remains unchanged

**Example Configuration:**
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"
# All subsequent openai.* calls use FastChat
```

**Sources:** [FastChat/docs/openai_api.md:32-63]()

---

### Pattern 2: LangChain Framework Integration

LangChain applications can use FastChat models through its OpenAI integration classes. The key is using **model name aliasing** to map local models to LangChain's expected OpenAI model names.

```mermaid
graph TB
    subgraph "LangChain Application"
        ChatModel["ChatOpenAI(model='gpt-3.5-turbo')"]
        Embeddings["OpenAIEmbeddings(model='text-embedding-ada-002')"]
        CompletionModel["OpenAI(model='text-davinci-003')"]
    end
    
    subgraph "Model Name Aliasing"
        WorkerConfig["model_worker.py<br/>--model-names<br/>'gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002'"]
    end
    
    subgraph "Actual Model"
        ActualModel["--model-path<br/>lmsys/vicuna-7b-v1.3"]
    end
    
    ChatModel -->|"Requests model:<br/>gpt-3.5-turbo"| WorkerConfig
    Embeddings -->|"Requests model:<br/>text-embedding-ada-002"| WorkerConfig
    CompletionModel -->|"Requests model:<br/>text-davinci-003"| WorkerConfig
    
    WorkerConfig -->|"All aliases map to"| ActualModel
```

**Diagram: Model Name Aliasing for LangChain**

**Key Configuration:** The `--model-names` parameter in `model_worker` allows a single model to respond to multiple OpenAI-compatible model name requests.

**Sources:** [FastChat/docs/langchain_integration.md:16-23]()

---

### Pattern 3: REST API Integration (cURL/HTTP Clients)

Applications using raw HTTP clients can integrate by sending requests to FastChat's RESTful endpoints.

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant APIServer as openai_api_server
    participant Controller as controller
    participant Worker as model_worker
    
    Client->>APIServer: POST /v1/chat/completions<br/>{"model": "vicuna-7b-v1.3", "messages": [...]}
    APIServer->>Controller: get_worker_address(model_name)
    Controller-->>APIServer: worker_addr
    APIServer->>Worker: RPC: generate_stream(params)
    Worker-->>APIServer: Stream tokens
    APIServer-->>Client: {"choices": [...], "usage": {...}}
```

**Diagram: REST API Request Flow**

**Sources:** [FastChat/docs/openai_api.md:68-105]()

---

## Environment Configuration

FastChat provides environment variables to configure integration behavior without modifying code.

### Required Environment Variables

| Variable | Purpose | Example Value | Default |
|----------|---------|---------------|---------|
| `OPENAI_API_BASE` | Base URL for OpenAI SDK | `http://localhost:8000/v1` | N/A (OpenAI cloud) |
| `OPENAI_API_KEY` | API key (can be `EMPTY`) | `EMPTY` | N/A |

### Optional Tuning Variables

| Variable | Purpose | When to Use | Default |
|----------|---------|-------------|---------|
| `FASTCHAT_WORKER_API_TIMEOUT` | Model worker response timeout (seconds) | Slow models or hardware | 100 |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Batch size for embeddings | Out-of-memory errors | Model-dependent |

**Configuration Example:**
```bash
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY
export FASTCHAT_WORKER_API_TIMEOUT=200
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

**Sources:** [FastChat/docs/langchain_integration.md:31-53](), [FastChat/docs/openai_api.md:129-143]()

---

## Multi-Model Serving for Integrations

FastChat supports serving multiple models simultaneously through the `multi_model_worker`, enabling applications to switch between models via API calls.

```mermaid
graph TB
    subgraph "Client Requests"
        Req1["Request:<br/>model='vicuna-7b-v1.3'"]
        Req2["Request:<br/>model='longchat-7b-16k'"]
    end
    
    subgraph "Multi-Model Worker"
        MultiWorker["multi_model_worker.py<br/>--model-path lmsys/vicuna-7b-v1.3<br/>--model-names vicuna-7b-v1.3<br/>--model-path lmsys/longchat-7b-16k<br/>--model-names longchat-7b-16k"]
    end
    
    subgraph "Models in Same Process"
        Model1["Vicuna 7B v1.3<br/>Loaded in memory"]
        Model2["LongChat 7B 16K<br/>Loaded in memory"]
    end
    
    Req1 --> MultiWorker
    Req2 --> MultiWorker
    MultiWorker --> Model1
    MultiWorker --> Model2
```

**Diagram: Multi-Model Worker Architecture**

**Benefits:**
- Single accelerator shared across models
- Reduced memory overhead with PEFT models (shared base weights)
- Simplified deployment for multi-model scenarios

**Launch Command:**
```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

**Sources:** [FastChat/docs/openai_api.md:107-124]()

---

## Standard Integration Setup

The following sequence of commands establishes a FastChat server ready for external integrations:

```mermaid
graph LR
    Step1["1. Launch Controller<br/>python3 -m fastchat.serve.controller"]
    Step2["2. Launch Model Worker(s)<br/>python3 -m fastchat.serve.model_worker<br/>--model-path &lt;path&gt;<br/>--model-names &lt;aliases&gt;"]
    Step3["3. Launch API Server<br/>python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000"]
    Step4["4. Configure Client<br/>Set OPENAI_API_BASE<br/>Set OPENAI_API_KEY"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
```

**Diagram: Standard Integration Setup Sequence**

### Detailed Setup Commands

**Step 1: Controller**
```bash
python3 -m fastchat.serve.controller
```
Launches on default port 21001.

**Step 2: Model Worker with Aliases**
```bash
python3 -m fastchat.serve.model_worker \
    --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
    --model-path lmsys/vicuna-7b-v1.3
```
Allows single model to serve requests for multiple OpenAI model names.

**Step 3: API Server**
```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```
Launches OpenAI-compatible REST API on port 8000.

**Step 4: Client Configuration**
```bash
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY
```

**Sources:** [FastChat/docs/langchain_integration.md:8-29](), [FastChat/docs/openai_api.md:12-28]()

---

## Integration Verification

After setup, verify integration functionality using these tests:

### Test 1: List Models Endpoint
```bash
curl http://localhost:8000/v1/models
```
**Expected Response:** JSON listing available models.

### Test 2: Chat Completions
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "vicuna-7b-v1.3",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

### Test 3: OpenAI SDK
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

response = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```

**Sources:** [FastChat/docs/openai_api.md:68-105]()

---

## Common Integration Considerations

### API Key Authentication

FastChat's API server supports optional API key authentication via the `--api-keys` flag:

```bash
python3 -m fastchat.serve.openai_api_server \
    --host localhost --port 8000 \
    --api-keys sk-key1 sk-key2
```

When enabled, clients must provide a valid key via `openai.api_key` or `Authorization: Bearer <key>` header.

### Streaming Responses

FastChat supports streaming responses compatible with OpenAI's streaming format. This enables real-time token generation in client applications.

**Python SDK Example:**
```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

for chunk in openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
):
    print(chunk.choices[0].delta.get("content", ""), end="")
```

**Sources:** [FastChat/docs/openai_api.md:65-66]()

### Embeddings Batch Size

For embedding generation, large batch sizes may cause OOM errors. Reduce batch size via environment variable:

```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

**Error Scenario:** Large document sets passed to `OpenAIEmbeddings` in LangChain.

**Sources:** [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/openai_api.md:138-143]()

---

## Integration Limitations and Considerations

### Unsupported OpenAI Features

The following OpenAI API features are not currently implemented:

- `logprobs` parameter
- `logit_bias` parameter
- `user` parameter
- `presence_penalty` parameter
- `frequency_penalty` parameter
- Edits API
- Rate limiting

### Model Compatibility

Not all models support all endpoint types:
- **Chat Completions:** Models with chat templates
- **Completions:** All models
- **Embeddings:** Models with embedding capabilities (may require specific configuration)

### Performance Considerations

Integration performance depends on:
- Model size and quantization
- Worker type (`model_worker` vs `vllm_worker`)
- Hardware capabilities (GPU memory, compute)
- Request batching settings

**Recommendation:** For production integrations, see [Production Best Practices](#7.3) and [vLLM Integration](#4.5) for performance optimization strategies.

**Sources:** [FastChat/docs/openai_api.md:145-152]()

---

## Next Steps

For detailed framework-specific integration guides:
- **LangChain Applications:** See [LangChain Integration](#9.1) for RAG, agents, and chain examples
- **OpenAI SDK Migration:** See [OpenAI SDK Compatibility](#9.2) for migration patterns and code examples
- **API Specifications:** See [OpenAI-Compatible API](#8.1) for complete endpoint documentation
- **Deployment:** See [Docker Deployment](#7.1) for containerized integration setups

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



## Purpose and Scope

This document describes how to integrate FastChat with LangChain applications. FastChat's OpenAI-compatible API server enables LangChain to use locally-hosted open-source models as drop-in replacements for OpenAI models without code changes. This integration allows LangChain applications to leverage models like Vicuna, LLaMA, and others supported by FastChat.

For details about the OpenAI-compatible API server itself, see [OpenAI-Compatible API Server](#3.3). For general API usage without LangChain, see [OpenAI SDK Compatibility](#9.2).

Sources: [FastChat/docs/langchain_integration.md:1-5]()

## Architecture Overview

LangChain integration works by directing LangChain's OpenAI client calls to FastChat's OpenAI-compatible API server. The architecture consists of three core FastChat components that handle incoming LangChain requests:

```mermaid
graph TB
    subgraph "LangChain Application Layer"
        ChatOpenAI["ChatOpenAI<br/>langchain.chat_models"]
        OpenAIEmbeddings["OpenAIEmbeddings<br/>langchain.embeddings"]
        Completion["Completion APIs<br/>langchain.llms"]
    end
    
    subgraph "FastChat Server Components"
        OpenAIAPIServer["openai_api_server<br/>fastchat.serve.openai_api_server<br/>Port 8000<br/>/v1/chat/completions<br/>/v1/completions<br/>/v1/embeddings"]
        Controller["controller<br/>fastchat.serve.controller<br/>Port 21001<br/>Worker Registry"]
        ModelWorker["model_worker<br/>fastchat.serve.model_worker<br/>Port 31000+<br/>Model Inference"]
    end
    
    subgraph "Model Layer"
        LocalModel["Local Model<br/>lmsys/vicuna-7b-v1.3<br/>or other supported models"]
    end
    
    ChatOpenAI -->|"OPENAI_API_BASE=http://localhost:8000/v1<br/>model='gpt-3.5-turbo'"| OpenAIAPIServer
    OpenAIEmbeddings -->|"model='text-embedding-ada-002'"| OpenAIAPIServer
    Completion -->|"model='text-davinci-003'"| OpenAIAPIServer
    
    OpenAIAPIServer -->|"HTTP RPC"| Controller
    Controller -->|"Routes requests"| ModelWorker
    ModelWorker -->|"Loads and runs"| LocalModel
```

**Diagram: LangChain to FastChat Request Flow**

The key to this integration is model name aliasing. The `model_worker` can be configured with `--model-names` to respond to OpenAI model names like `gpt-3.5-turbo`, allowing LangChain code to remain unchanged while using local models.

Sources: [FastChat/docs/langchain_integration.md:1-29](), [FastChat/docs/openai_api.md:1-10]()

## Component Mapping

The following table maps LangChain classes to FastChat components and the actual code that handles them:

| LangChain Class | Model Name | FastChat Endpoint | Handler Code Path |
|----------------|------------|-------------------|-------------------|
| `ChatOpenAI` | `gpt-3.5-turbo` | `/v1/chat/completions` | `fastchat.serve.openai_api_server` |
| `OpenAI` (legacy) | `text-davinci-003` | `/v1/completions` | `fastchat.serve.openai_api_server` |
| `OpenAIEmbeddings` | `text-embedding-ada-002` | `/v1/embeddings` | `fastchat.serve.openai_api_server` |

Sources: [FastChat/docs/langchain_integration.md:16-23]()

## Setup Process

### Launch FastChat Server Components

The setup requires launching three separate processes in order:

```mermaid
sequenceDiagram
    participant User
    participant Controller as controller<br/>port 21001
    participant Worker as model_worker<br/>port 31000
    participant API as openai_api_server<br/>port 8000
    
    User->>Controller: 1. python3 -m fastchat.serve.controller
    Note over Controller: Starts worker registry
    
    User->>Worker: 2. python3 -m fastchat.serve.model_worker<br/>--model-names "gpt-3.5-turbo,text-davinci-003,<br/>text-embedding-ada-002"<br/>--model-path lmsys/vicuna-7b-v1.3
    Worker->>Controller: Registers with controller
    Note over Worker: Loads model weights
    
    User->>API: 3. python3 -m fastchat.serve.openai_api_server<br/>--host localhost --port 8000
    Note over API: Starts API server
    API->>Controller: Queries available workers
    
    Note over API: Ready to accept LangChain requests
```

**Diagram: FastChat Server Startup Sequence**

Sources: [FastChat/docs/langchain_integration.md:6-29]()

#### Step 1: Launch Controller

The controller manages the worker registry and routes requests:

```bash
python3 -m fastchat.serve.controller
```

Default controller port: `21001`

Sources: [FastChat/docs/langchain_integration.md:10-14]()

#### Step 2: Launch Model Worker with Aliased Names

The critical configuration for LangChain integration is the `--model-names` parameter. This allows a single model to respond to multiple OpenAI model identifiers:

```bash
python3 -m fastchat.serve.model_worker \
  --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
  --model-path lmsys/vicuna-7b-v1.3
```

**Parameter Breakdown:**
- `--model-names`: Comma-separated list of model aliases. LangChain will use these names
- `--model-path`: Local path or Hugging Face repository identifier
- Default worker port: `31000`

This configuration allows the same Vicuna model to handle chat completion requests (as `gpt-3.5-turbo`), text completion requests (as `text-davinci-003`), and embedding requests (as `text-embedding-ada-002`).

Sources: [FastChat/docs/langchain_integration.md:16-23]()

#### Step 3: Launch OpenAI API Server

The API server provides the OpenAI-compatible REST endpoints:

```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

The server exposes endpoints at `http://localhost:8000/v1/*`.

Sources: [FastChat/docs/langchain_integration.md:25-29]()

### Configure Environment Variables

LangChain uses the OpenAI SDK internally, which reads configuration from environment variables:

```bash
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY
```

**Environment Variable Details:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `OPENAI_API_BASE` | `http://localhost:8000/v1` | Redirects all OpenAI API calls to local FastChat server |
| `OPENAI_API_KEY` | `EMPTY` | FastChat does not require authentication by default |

Sources: [FastChat/docs/langchain_integration.md:31-45]()

#### Optional: Embedding Batch Size

If you encounter CUDA out-of-memory errors during embedding generation, reduce the batch size:

```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

This environment variable is read by [fastchat/serve/model_worker.py]() to control how many texts are embedded in a single GPU operation.

Sources: [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/openai_api.md:138-143]()

## LangChain Usage Patterns

### Basic Chat Completion

```python
from langchain.chat_models import ChatOpenAI

llm = ChatOpenAI(model="gpt-3.5-turbo")
response = llm.predict("What is the capital of France?")
```

The `model="gpt-3.5-turbo"` parameter matches the alias configured in `--model-names`, routing the request to the local Vicuna model.

### Embeddings

```python
from langchain.embeddings import OpenAIEmbeddings

embedding = OpenAIEmbeddings(model="text-embedding-ada-002")
vectors = embedding.embed_documents(["Hello world", "Goodbye world"])
```

The same model worker handles embedding requests when configured with the `text-embedding-ada-002` alias.

Sources: [FastChat/docs/langchain_integration.md:68-90]()

### Retrieval-Augmented Generation (RAG) Example

The following example demonstrates a complete RAG pipeline using FastChat-backed LangChain components:

```mermaid
graph LR
    Doc["Document<br/>state_of_the_union.txt"]
    Loader["TextLoader<br/>langchain.document_loaders"]
    Chunks["Document Chunks"]
    Embedder["OpenAIEmbeddings<br/>model='text-embedding-ada-002'"]
    VectorStore["VectorStore<br/>FAISS/Chroma"]
    Index["VectorstoreIndexCreator"]
    Query["User Query"]
    Retriever["Similarity Search"]
    Context["Retrieved Context"]
    LLM["ChatOpenAI<br/>model='gpt-3.5-turbo'"]
    Answer["Generated Answer"]
    
    Doc --> Loader --> Chunks
    Chunks --> Embedder --> VectorStore
    VectorStore --> Index
    Query --> Index
    Index --> Retriever --> Context
    Context --> LLM
    Query --> LLM --> Answer
```

**Diagram: RAG Pipeline with FastChat Components**

**Complete Example Code:**

```python
from langchain.chat_models import ChatOpenAI
from langchain.document_loaders import TextLoader
from langchain.embeddings import OpenAIEmbeddings
from langchain.indexes import VectorstoreIndexCreator

# Use FastChat-backed embedding model
embedding = OpenAIEmbeddings(model="text-embedding-ada-002")

# Load and index document
loader = TextLoader("state_of_the_union.txt")
index = VectorstoreIndexCreator(embedding=embedding).from_loaders([loader])

# Use FastChat-backed chat model
llm = ChatOpenAI(model="gpt-3.5-turbo")

# Query with retrieval-augmented generation
query = "What did the president say about Ketanji Brown Jackson"
answer = index.query(query, llm=llm)
```

**Request Flow:**
1. `TextLoader` reads the document
2. `VectorstoreIndexCreator` splits text into chunks
3. `OpenAIEmbeddings` calls `http://localhost:8000/v1/embeddings` → FastChat worker generates embeddings
4. Vector store indexes the embedded chunks
5. User query is embedded using the same endpoint
6. Similarity search retrieves relevant chunks
7. `ChatOpenAI` calls `http://localhost:8000/v1/chat/completions` → FastChat worker generates answer with context

Sources: [FastChat/docs/langchain_integration.md:57-90]()

## Advanced Configuration

### Multiple Model Support

To serve different models for different purposes (e.g., small model for embeddings, large model for chat), launch multiple workers with different aliases:

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Embedding worker
python3 -m fastchat.serve.model_worker \
  --model-names "text-embedding-ada-002" \
  --model-path sentence-transformers/all-MiniLM-L6-v2 \
  --worker-address http://localhost:31000

# Terminal 3: Chat worker
python3 -m fastchat.serve.model_worker \
  --model-names "gpt-3.5-turbo" \
  --model-path lmsys/vicuna-13b-v1.5 \
  --worker-address http://localhost:31001

# Terminal 4: API Server
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

The controller automatically routes requests based on the model name in the LangChain API call.

Sources: [FastChat/docs/openai_api.md:107-124]()

### Timeout Adjustment

For slower models or hardware, increase the API timeout:

```bash
export FASTCHAT_WORKER_API_TIMEOUT=300  # 300 seconds
```

This prevents timeout errors during long inference operations.

Sources: [FastChat/docs/openai_api.md:130-136]()

## Code Entity Reference

The following table maps high-level concepts to specific code locations:

| Concept | Primary Module | Key Classes/Functions |
|---------|---------------|----------------------|
| OpenAI API Server | `fastchat.serve.openai_api_server` | Main server implementation |
| Controller | `fastchat.serve.controller` | Worker registry and routing |
| Model Worker | `fastchat.serve.model_worker` | Model loading and inference |
| Multi-Model Worker | `fastchat.serve.multi_model_worker` | Multiple models in one process |
| Worker API Timeout | Environment variable | `FASTCHAT_WORKER_API_TIMEOUT` |
| Embedding Batch Size | Environment variable | `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` |

## Supported LangChain Components

FastChat's OpenAI-compatible API supports the following LangChain components out of the box:

| Component Category | LangChain Classes | Supported |
|-------------------|-------------------|-----------|
| Chat Models | `ChatOpenAI` | ✓ |
| LLMs | `OpenAI` | ✓ |
| Embeddings | `OpenAIEmbeddings` | ✓ |
| Agents | All agent types using OpenAI | ✓ |
| Chains | All chain types using OpenAI | ✓ |
| Tools | OpenAI-based tools | ✓ |
| Memory | All memory types | ✓ |

Any LangChain feature that uses OpenAI models will work with FastChat after environment variable configuration.

Sources: [FastChat/docs/langchain_integration.md:1-5](), [FastChat/docs/openai_api.md:6-9]()

## Limitations and Considerations

### Model Capabilities

Not all models support all tasks equally:
- **Chat models** (Vicuna, LLaMA-2-Chat) are optimized for conversational tasks
- **Base models** (LLaMA base) may not follow chat formatting properly
- **Embedding models** should be specifically trained for embedding tasks (e.g., sentence-transformers)

Using Vicuna for embeddings via the `text-embedding-ada-002` alias will work but may not produce optimal embeddings compared to dedicated embedding models.

### OpenAI API Parity

FastChat implements the core OpenAI API endpoints but not all optional parameters. The following are not yet supported:
- `logprobs`, `logit_bias` parameters
- `presence_penalty`, `frequency_penalty` (partially supported)
- `user` field
- Model permission and ownership metadata

Sources: [FastChat/docs/openai_api.md:145-152]()

### Memory Requirements

Running embeddings on large document collections can cause OOM errors. Solutions:
1. Reduce `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE`
2. Use quantized models (see [Model Quantization](#4.4))
3. Use smaller embedding models
4. Increase GPU memory

Sources: [FastChat/docs/langchain_integration.md:47-53]()

## Testing the Integration

To verify LangChain integration is working correctly:

```python
from langchain.chat_models import ChatOpenAI
import openai

# Verify environment is set
print(f"API Base: {openai.api_base}")
print(f"API Key: {openai.api_key}")

# Test chat completion
llm = ChatOpenAI(model="gpt-3.5-turbo")
response = llm.predict("Say 'Integration working' if you can hear me.")
print(response)
```

Expected output should confirm the API base is `http://localhost:8000/v1` and the model responds appropriately.

For more comprehensive tests, see [fastchat/tests/test_openai_api.py]() which includes streaming and other advanced features.

Sources: [FastChat/docs/openai_api.md:65-66]()

## Troubleshooting

### Common Issues

**Issue: Connection refused to localhost:8000**
- Verify `openai_api_server` is running: `curl http://localhost:8000/v1/models`
- Check that `OPENAI_API_BASE` environment variable is set

**Issue: Model not found**
- Confirm the model worker was launched with the correct `--model-names` aliases
- Query the controller to see registered workers: Check controller logs

**Issue: CUDA OOM during embeddings**
- Set `export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1`
- Consider using a smaller model or quantized variant

**Issue: Slow responses**
- Increase timeout: `export FASTCHAT_WORKER_API_TIMEOUT=300`
- Consider using vLLM worker for better performance (see [vLLM Integration](#4.5))

For additional troubleshooting, see [API and Integration Issues](#11.2).

Sources: [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/openai_api.md:130-143]()

---

# Page: OpenAI SDK Compatibility

# OpenAI SDK Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



## Purpose and Scope

This document explains how to use FastChat as a drop-in replacement for OpenAI APIs using the official `openai-python` SDK. FastChat implements OpenAI-compatible RESTful endpoints that allow you to use the same client code you would use with OpenAI's services, but pointed at your locally-hosted FastChat models.

For information about using LangChain with FastChat's OpenAI-compatible API, see [LangChain Integration](#9.1). For details on the RESTful API endpoints themselves (independent of the SDK), see [OpenAI-Compatible API](#8.1).

**Sources:** [FastChat/README.md:226-229](), [FastChat/docs/openai_api.md:1-5]()

## Compatibility Architecture

The OpenAI SDK compatibility layer consists of three core components that must be running simultaneously to handle requests from the `openai-python` library.

### Request Flow Diagram

```mermaid
graph TB
    subgraph "Client Application"
        SDK["openai-python SDK<br/>openai.ChatCompletion.create()"]
    end
    
    subgraph "FastChat Services"
        APIServer["openai_api_server.py<br/>Port 8000<br/>/v1/* endpoints"]
        Controller["controller.py<br/>Port 21001<br/>Worker Registry"]
        Worker["model_worker.py<br/>Port 31000<br/>Model Inference"]
    end
    
    subgraph "Model Infrastructure"
        Model["LLM Weights<br/>Vicuna, LLaMA, etc"]
    end
    
    SDK -->|"HTTP POST<br/>http://localhost:8000/v1/chat/completions"| APIServer
    APIServer -->|"get_worker_address()"| Controller
    Controller -->|"Returns worker URL"| APIServer
    APIServer -->|"HTTP RPC<br/>generate_stream() or generate()"| Worker
    Worker -->|"Load & Inference"| Model
    Worker -->|"Response tokens"| APIServer
    APIServer -->|"OpenAI-format JSON"| SDK
    
    style APIServer fill:#f0f0f0,stroke:#333,stroke-width:2px
    style SDK fill:#f0f0f0,stroke:#333,stroke-width:2px
```

The `openai_api_server.py` module translates OpenAI API requests into FastChat's internal RPC protocol, routes them through the controller to appropriate workers, and formats responses back into OpenAI-compatible JSON structures.

**Sources:** [FastChat/docs/openai_api.md:11-28](), [FastChat/README.md:179-180]()

## Setup Process

### Starting the Required Services

Three services must be launched in the following order:

#### 1. Launch Controller

```bash
python3 -m fastchat.serve.controller
```

The controller runs on port 21001 by default and maintains a registry of all available model workers.

#### 2. Launch Model Worker

```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```

The model worker loads the specified model and registers itself with the controller. Default port is 31000.

#### 3. Launch OpenAI API Server

```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

The API server exposes OpenAI-compatible endpoints at `http://localhost:8000/v1/*`.

**Sources:** [FastChat/docs/openai_api.md:12-28]()

### Service Dependency Diagram

```mermaid
graph LR
    Start["Launch Order"] --> Step1["1. controller.py<br/>--host 0.0.0.0<br/>--port 21001"]
    Step1 --> Step2["2. model_worker.py<br/>--controller http://localhost:21001<br/>--port 31000<br/>--worker http://localhost:31000"]
    Step2 --> Step3["3. openai_api_server.py<br/>--host localhost<br/>--port 8000"]
    Step3 --> Ready["Ready for SDK requests"]
    
    Step2 -.->|"Registers with"| Step1
    Step3 -.->|"Queries worker addresses"| Step1
```

**Sources:** [FastChat/docs/openai_api.md:11-28]()

## Using the openai-python SDK

### Installation and Configuration

First, install the official OpenAI Python library:

```bash
pip install --upgrade openai
```

Configure the SDK to point to your FastChat server:

```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

model = "vicuna-7b-v1.3"
```

The `api_key` field must be set but is ignored unless the API server is started with the `--api-keys` flag. The `api_base` URL must point to your running `openai_api_server` instance with the `/v1` path.

**Sources:** [FastChat/docs/openai_api.md:35-48]()

### Chat Completions API

The Chat Completions API (`/v1/chat/completions`) is the primary interface for conversational models:

```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[
        {"role": "user", "content": "Hello! What is your name?"}
    ]
)

print(completion.choices[0].message.content)
```

The API supports the standard OpenAI message format with `role` fields (`system`, `user`, `assistant`) and `content` fields.

**Sources:** [FastChat/docs/openai_api.md:56-62]()

### Text Completions API

The legacy Completions API (`/v1/completions`) is also supported:

```python
completion = openai.Completion.create(
    model="vicuna-7b-v1.3", 
    prompt="Once upon a time",
    max_tokens=64
)

print(completion.choices[0].text)
```

**Sources:** [FastChat/docs/openai_api.md:51-54]()

### Embeddings API

For models that support embeddings:

```python
response = openai.Embedding.create(
    model="vicuna-7b-v1.3",
    input="Hello world!"
)

embeddings = response.data[0].embedding
```

**Sources:** [FastChat/docs/openai_api.md:97-105]()

### Streaming Support

Streaming responses are supported for both Chat and Text Completions:

```python
completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)

for chunk in completion:
    if chunk.choices[0].delta.get("content"):
        print(chunk.choices[0].delta.content, end="")
```

The streaming implementation is tested in [fastchat/tests/test_openai_api.py]().

**Sources:** [FastChat/docs/openai_api.md:65-65]()

## Supported API Endpoints

The following table maps OpenAI API endpoints to their FastChat implementation status:

| OpenAI Endpoint | FastChat Support | Implementation |
|-----------------|------------------|----------------|
| `/v1/chat/completions` | ✅ Full | Chat interface with multi-turn support |
| `/v1/completions` | ✅ Full | Single-turn text completion |
| `/v1/embeddings` | ✅ Full | Vector embeddings generation |
| `/v1/models` | ✅ Full | List available models from controller |
| `/v1/edits` | ❌ Not implemented | Planned feature |
| `/v1/images/*` | ❌ Not supported | Not applicable for text models |
| `/v1/audio/*` | ❌ Not supported | Not applicable for text models |

**Sources:** [FastChat/docs/openai_api.md:6-9](), [FastChat/docs/openai_api.md:145-151]()

## API Parameter Support

### Supported Parameters

The following OpenAI API parameters are fully supported:

| Parameter | Support Status | Description |
|-----------|----------------|-------------|
| `model` | ✅ | Model name (must match worker registration) |
| `messages` | ✅ | Conversation history for chat completions |
| `prompt` | ✅ | Input text for completions |
| `max_tokens` | ✅ | Maximum tokens to generate |
| `temperature` | ✅ | Sampling temperature (0-2) |
| `top_p` | ✅ | Nucleus sampling probability |
| `n` | ✅ | Number of completions to generate |
| `stream` | ✅ | Enable streaming responses |
| `stop` | ✅ | Stop sequences |

### Unsupported Parameters

These OpenAI parameters are not yet implemented:

- `logprobs` - Token log probabilities
- `logit_bias` - Bias specific tokens
- `user` - End-user identifier
- `presence_penalty` - Penalty for token presence
- `frequency_penalty` - Penalty for token frequency

**Sources:** [FastChat/docs/openai_api.md:145-151]()

## Migration from OpenAI

### Code Migration Example

Migrating from OpenAI to FastChat requires only changing the `api_base` URL:

**Before (OpenAI):**
```python
import openai

openai.api_key = "sk-..."
# Default: openai.api_base = "https://api.openai.com/v1"

completion = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

**After (FastChat):**
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

The only changes required are:
1. Set `api_base` to your FastChat server URL
2. Change `model` to a FastChat-supported model name
3. Set `api_key` to any value (ignored unless authentication is enabled)

**Sources:** [FastChat/docs/openai_api.md:40-62]()

### Model Name Resolution

```mermaid
graph TB
    Request["SDK Request<br/>model='vicuna-7b-v1.3'"]
    APIServer["openai_api_server.py<br/>receive request"]
    Controller["controller.py<br/>worker registry"]
    ModelCheck{"Model exists?"}
    Worker["model_worker.py<br/>serves vicuna-7b-v1.3"]
    Error["Return 404<br/>Model not found"]
    
    Request --> APIServer
    APIServer --> Controller
    Controller --> ModelCheck
    ModelCheck -->|Yes| Worker
    ModelCheck -->|No| Error
    Worker --> Response["Generate response"]
    
    style Error fill:#f0f0f0,stroke:#333,stroke-width:1px
```

Model names in the SDK must exactly match the names registered by workers with the controller. Use `/v1/models` endpoint to list available models.

**Sources:** [FastChat/docs/openai_api.md:70-73]()

## Configuration and Environment Variables

### Timeout Configuration

By default, the API server enforces a 100-second timeout for model worker responses. For slower models or hardware, increase this timeout:

```bash
export FASTCHAT_WORKER_API_TIMEOUT=300
```

This environment variable must be set before starting `openai_api_server.py`.

**Sources:** [FastChat/docs/openai_api.md:131-136]()

### Embeddings Batch Size

If encountering out-of-memory errors during embedding generation, reduce the batch size:

```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
```

Default batch size is optimized for GPU inference but may need adjustment based on available VRAM.

**Sources:** [FastChat/docs/openai_api.md:138-143]()

### API Authentication

Enable API key authentication by starting the server with the `--api-keys` flag:

```bash
python3 -m fastchat.serve.openai_api_server \
    --host localhost \
    --port 8000 \
    --api-keys sk-key1 sk-key2
```

When authentication is enabled, the SDK's `api_key` field will be validated against the provided keys.

**Sources:** [FastChat/docs/openai_api.md:43-44]()

## Multi-Model Configuration

### Running Multiple Models

To serve multiple models simultaneously, use `multi_model_worker` instead of `model_worker`:

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

This loads multiple models into the same process and accelerator. The SDK can then target different models by name:

```python
# Request to first model
response1 = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Hello"}]
)

# Request to second model
response2 = openai.ChatCompletion.create(
    model="longchat-7b-16k",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources:** [FastChat/docs/openai_api.md:107-124]()

### Multi-Model Architecture

```mermaid
graph TB
    SDK["openai-python SDK"]
    APIServer["openai_api_server.py"]
    Controller["controller.py"]
    
    subgraph "multi_model_worker.py"
        MMW["Multi-Model Worker<br/>Port 31000"]
        Model1["vicuna-7b-v1.3<br/>In Memory"]
        Model2["longchat-7b-16k<br/>In Memory"]
    end
    
    SDK -->|"model='vicuna-7b-v1.3'"| APIServer
    SDK -->|"model='longchat-7b-16k'"| APIServer
    APIServer --> Controller
    Controller --> MMW
    MMW --> Model1
    MMW --> Model2
```

This configuration is particularly efficient when using PEFT (Parameter-Efficient Fine-Tuning) models that share base weights.

**Sources:** [FastChat/docs/openai_api.md:107-124]()

## Testing the Integration

### List Available Models

Verify the setup by listing available models:

**Python SDK:**
```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

models = openai.Model.list()
for model in models.data:
    print(model.id)
```

**cURL:**
```bash
curl http://localhost:8000/v1/models
```

**Sources:** [FastChat/docs/openai_api.md:70-73]()

### Test Message Endpoint

FastChat provides a dedicated test utility to verify worker connectivity:

```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.3
```

This sends a test message through the controller to the specified model worker and displays the response.

**Sources:** [FastChat/README.md:196-200]()

## Compatibility Differences

### Known Limitations

While FastChat aims for full OpenAI compatibility, some differences exist:

1. **Model Details**: The `/v1/models` endpoint returns basic model information but does not include all OpenAI metadata fields (permissions, owner, creation time)

2. **Unsupported Parameters**: Parameters like `logprobs`, `logit_bias`, `presence_penalty`, and `frequency_penalty` are accepted but ignored

3. **Rate Limiting**: No built-in rate limiting is implemented. Applications requiring rate limiting must implement it externally

4. **Function Calling**: OpenAI's function/tool calling features are not supported

5. **Response Format**: While structurally compatible, some optional response fields may differ from OpenAI's implementation

**Sources:** [FastChat/docs/openai_api.md:145-151]()

### Response Format Comparison

| Field | OpenAI | FastChat |
|-------|--------|----------|
| `id` | ✅ Unique request ID | ✅ Generated ID |
| `object` | ✅ "chat.completion" | ✅ "chat.completion" |
| `created` | ✅ Unix timestamp | ✅ Unix timestamp |
| `model` | ✅ Model used | ✅ Model used |
| `choices` | ✅ Array of completions | ✅ Array of completions |
| `usage` | ✅ Token counts | ✅ Token counts |
| `system_fingerprint` | ✅ | ❌ Not included |

## Integration with Development Tools

The OpenAI SDK compatibility enables FastChat to work seamlessly with development tools that support OpenAI:

```mermaid
graph LR
    subgraph "Development Tools"
        Tool1["LangChain<br/>ChatOpenAI"]
        Tool2["LlamaIndex<br/>OpenAI class"]
        Tool3["AutoGPT<br/>openai-python"]
        Tool4["Custom Apps<br/>openai-python"]
    end
    
    subgraph "FastChat"
        API["openai_api_server.py<br/>OpenAI-compatible"]
    end
    
    Tool1 -->|"Set api_base"| API
    Tool2 -->|"Set api_base"| API
    Tool3 -->|"Set api_base"| API
    Tool4 -->|"Set api_base"| API
```

Any tool or framework built on top of the `openai-python` SDK can use FastChat by simply configuring the base URL.

**Sources:** [FastChat/docs/openai_api.md:126-127](), [FastChat/README.md:234-235]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FastChat/.pylintrc](FastChat/.pylintrc)
- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)

</details>



This document provides comprehensive guidance for developers who wish to contribute to FastChat, extend its functionality, or understand its internal development practices. It covers development environment setup, coding standards, testing procedures, and contribution workflows.

For information about installing and using FastChat as an end-user, see [Installation](#2.1). For deployment to production environments, see [Production Best Practices](#7.3). For adding support for new models, see [Adding New Model Support](#4.3).

## Development Stack Overview

FastChat's development environment consists of multiple interacting components that developers need to understand when making changes to the codebase.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        IDE["Development IDE<br/>.vscode, .idea ignored"]
        Git[".gitignore<br/>Version Control Config"]
        Pylint[".pylintrc<br/>Code Quality Rules"]
    end
    
    subgraph "FastChat Core Modules"
        Serve["fastchat.serve<br/>Server Components"]
        Model["fastchat.model<br/>Model Adapters"]
        Train["fastchat.train<br/>Training Scripts"]
        Eval["fastchat.eval<br/>Evaluation Tools"]
    end
    
    subgraph "Testing Infrastructure"
        CLITest["test_cli.py<br/>CLI Testing"]
        APITest["test_openai_api.py<br/>API Server Testing"]
        LaunchTest["launch_openai_api_test_server.py<br/>Test Server Launcher"]
    end
    
    subgraph "Dependencies"
        PyTorch["PyTorch<br/>Deep Learning Framework"]
        Gradio["Gradio<br/>Web UI Framework"]
        FastAPI["FastAPI<br/>API Server Framework"]
        Transformers["Transformers<br/>Model Loading"]
        vLLM["vLLM (optional)<br/>Performance Optimization"]
    end
    
    IDE --> Git
    IDE --> Pylint
    
    Serve --> PyTorch
    Serve --> Gradio
    Serve --> FastAPI
    Model --> Transformers
    Train --> PyTorch
    
    CLITest --> Serve
    APITest --> Serve
    LaunchTest --> Serve
    
    Pylint -.->|validates| Serve
    Pylint -.->|validates| Model
    Pylint -.->|validates| Train
    Pylint -.->|validates| Eval
```

**Sources:** [.gitignore:1-181](), [FastChat/.pylintrc:1-450]()

### Development File Structure

The repository follows a specific structure that determines where different types of development work should be performed:

| Directory/File | Purpose | Key Files |
|---------------|---------|-----------|
| `fastchat/serve/` | Server components (controller, workers, API servers) | `controller.py`, `model_worker.py`, `openai_api_server.py` |
| `fastchat/model/` | Model adapters and conversation templates | `model_adapter.py`, `compression.py` |
| `fastchat/train/` | Training and fine-tuning scripts | `train.py`, `train_lora.py` |
| `fastchat/eval/` | Evaluation tools (MT-bench, Arena analysis) | `eval.py`, `gen_model_answer.py` |
| `fastchat/protocol/` | API protocol definitions | `openai_api_protocol.py` |
| `tests/` | Test scripts | `test_cli.py`, `test_openai_api.py` |
| `.pylintrc` | Linting configuration | Coding standards enforcement |
| `.gitignore` | Version control exclusions | Build artifacts, outputs, credentials |

**Sources:** [.gitignore:1-181]()

## Code Standards and Quality

FastChat enforces strict code quality standards to maintain consistency and readability across the codebase. The project uses Pylint for code quality checks, configured through `.pylintrc`.

### Pylint Configuration

The project uses a customized Pylint configuration based on Google's Python style guide with FastChat-specific adaptations.

```mermaid
graph LR
    subgraph "Pylint Configuration"
        Master["[MASTER]<br/>ignore: third_party, ray_patches, providers<br/>jobs: 4 parallel processes"]
        Messages["[MESSAGES CONTROL]<br/>Disabled checks for flexibility"]
        Format["[FORMAT]<br/>max-line-length: 100<br/>indent-string: 4 spaces"]
        Basic["[BASIC]<br/>Naming conventions<br/>function-rgx, variable-rgx"]
    end
    
    subgraph "Code Validation"
        Names["Variable Names<br/>snake_case: ^[a-z][a-z0-9_]*$"]
        Functions["Function Names<br/>snake_case or camelCase"]
        Classes["Class Names<br/>PascalCase: ^_?[A-Z][a-zA-Z0-9]*$"]
        Constants["Constants<br/>UPPER_CASE or lower_case"]
    end
    
    subgraph "Disabled Checks"
        TooMany["too-many-* checks<br/>Complex systems allowed"]
        NoElse["no-else-return<br/>Early returns allowed"]
        FixMe["fixme, logging-format-interpolation<br/>Pragmatic allowances"]
    end
    
    Master --> Names
    Master --> Functions
    Master --> Classes
    Master --> Constants
    
    Messages --> TooMany
    Messages --> NoElse
    Messages --> FixMe
    
    Format -.->|enforces| Names
    Basic -.->|defines| Functions
```

**Sources:** [FastChat/.pylintrc:1-450]()

### Key Coding Standards

#### Naming Conventions

Based on the Pylint configuration, FastChat enforces the following naming patterns:

| Entity Type | Pattern | Example | Regex |
|------------|---------|---------|-------|
| Variables | snake_case | `model_path`, `worker_addr` | `^[a-z][a-z0-9_]*$` |
| Functions | snake_case or camelCase | `load_model()`, `setUp()` | Complex pattern allowing both |
| Classes | PascalCase | `ModelWorker`, `Controller` | `^_?[A-Z][a-zA-Z0-9]*$` |
| Constants | UPPER_CASE or lower_case | `MAX_WORKERS`, `default_port` | `^(_?[A-Z][A-Z0-9_]*\|__[a-z0-9_]+__\|_?[a-z][a-z0-9_]*)$` |
| Private attributes | Leading underscore | `_internal_state` | `^_{0,2}[a-z][a-z0-9_]*$` |

**Sources:** [FastChat/.pylintrc:200-228]()

#### Formatting Rules

- **Maximum line length:** 100 characters
- **Indentation:** 4 spaces (not tabs)
- **Import line exemption:** Import statements can exceed line length
- **String quotes:** Single quotes for strings, double quotes for docstrings
- **Quote consistency:** Enforced via `check-quote-consistency=yes`

**Sources:** [FastChat/.pylintrc:269-315]()

#### Disabled Checks for Pragmatism

FastChat disables certain Pylint checks to accommodate the complexity of ML systems:

- **Complexity checks:** `too-many-arguments`, `too-many-branches`, `too-many-locals`, `too-many-statements`
- **Design patterns:** `no-else-return`, `no-else-raise` (early returns are allowed)
- **Documentation:** `missing-function-docstring`, `fixme` (TODOs allowed)
- **Import issues:** `import-error`, `no-name-in-module` (dynamic imports in ML frameworks)
- **Logging:** `logging-format-interpolation`, `logging-fstring-interpolation`

**Sources:** [FastChat/.pylintrc:53-151]()

### Git Version Control Standards

The `.gitignore` file defines what should not be committed to version control:

```mermaid
graph TB
    subgraph "Excluded from Version Control"
        Build["Build Artifacts<br/>__pycache__/, *.pyc<br/>build/, dist/, *.egg-info/"]
        Env["Virtual Environments<br/>.env, venv/<br/>ENV/, .venv/"]
        IDE["IDE Configuration<br/>.idea/, .vscode/<br/>.DS_Store"]
        Outputs["Development Outputs<br/>outputs/, scripts/<br/>*.json, *.jsonl"]
        Test["Test Artifacts<br/>.pytest_cache/<br/>.coverage, htmlcov/"]
    end
    
    subgraph "Included in Version Control"
        Source["Source Code<br/>*.py files<br/>fastchat/"]
        Config["Configuration<br/>.pylintrc<br/>pyproject.toml"]
        Docs["Documentation<br/>README.md<br/>docs/"]
        Tests["Test Scripts<br/>test_*.py<br/>launch_*_test_server.py"]
    end
    
    Build -.->|excluded| Git[".git repository"]
    Env -.->|excluded| Git
    IDE -.->|excluded| Git
    Outputs -.->|excluded| Git
    Test -.->|excluded| Git
    
    Source -->|included| Git
    Config -->|included| Git
    Docs -->|included| Git
    Tests -->|included| Git
```

**Notable exclusions:**
- **All JSON/JSONL files** except specific test data: `!agentverse/tasks/llm_eval/data/faireval/preprocessed_data/test.json`
- **Output directories:** `outputs/`, `scripts/`, `figs/`, `raw/`, `frontend/`
- **Custom scripts:** `g_push.sh`, `llm_eval_azure.py`

**Sources:** [.gitignore:1-181]()

## Testing Infrastructure

FastChat provides a comprehensive testing infrastructure to validate different components of the system. Tests are located in the repository root and cover CLI inference, API serving, GUI components, and PEFT functionality.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Execution Commands"
        CLICmd["python3 test_cli.py<br/>Direct CLI Testing"]
        APILaunch["python3 launch_openai_api_test_server.py<br/>Start Test Server"]
        APITest["python3 test_openai_api.py<br/>API Endpoint Testing"]
    end
    
    subgraph "Component Under Test"
        Controller["fastchat.serve.controller<br/>Port 21001<br/>Worker Registry"]
        Workers["Model Workers<br/>Ports 30000-30007<br/>Multiple GPUs"]
        GradioServer["fastchat.serve.gradio_web_server_multi<br/>Multi-Model Interface"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>PEFT_SHARE_BASE_WEIGHTS=true"]
    end
    
    subgraph "Test Scenarios"
        Inference["CLI Inference<br/>Single Model Testing"]
        APIEndpoints["OpenAI API Compatibility<br/>/v1/chat/completions<br/>/v1/completions"]
        MultiModel["Multi-Model GUI<br/>Arena + Chat Tabs"]
        PEFT["PEFT Adapter Serving<br/>Shared Base Weights"]
    end
    
    CLICmd --> Inference
    APILaunch --> Controller
    APITest --> APIEndpoints
    
    Controller --> Workers
    Workers --> GradioServer
    Controller --> MultiWorker
    
    Inference -.->|validates| CLI["CLI Interface"]
    APIEndpoints -.->|validates| API["OpenAI API Server"]
    MultiModel -.->|validates| GradioServer
    PEFT -.->|validates| MultiWorker
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

### Test Types and Execution

#### 1. CLI Inference Testing

Tests the command-line interface for basic model inference.

**Command:**
```bash
python3 test_cli.py
```

This test validates the `fastchat.serve.cli` module for interactive model usage without requiring a distributed setup.

**Sources:** [FastChat/docs/commands/test_process.md:1-5]()

#### 2. OpenAI API Server Testing

Tests the OpenAI-compatible API endpoints with a full server setup.

**Step 1 - Launch Test Server:**
```bash
python3 launch_openai_api_test_server.py
```

**Step 2 - Run API Tests:**
```bash
python3 test_openai_api.py
```

This validates the `fastchat.serve.openai_api_server` module and ensures compatibility with OpenAI SDK clients.

**Sources:** [FastChat/docs/commands/test_process.md:7-15]()

#### 3. GUI Serving Testing

Tests the distributed serving architecture with multiple model workers and the Gradio web interface.

**Setup Sequence:**

| Step | Component | Command Pattern |
|------|-----------|----------------|
| 1 | Controller | `python3 -m fastchat.serve.controller` |
| 2 | Model Workers | `CUDA_VISIBLE_DEVICES=<gpus> python3 -m fastchat.serve.model_worker --model-path <path> --port <port> --worker http://localhost:<port> --num-gpus <n>` |
| 3 | Web Server | `python3 -m fastchat.serve.gradio_web_server_multi` |

**Example Worker Configurations:**

```bash
# Multi-GPU worker for Vicuna-13B
CUDA_VISIBLE_DEVICES=4,5 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --port 30004 \
  --worker http://localhost:30004 \
  --num-gpus 2

# Single-GPU worker for ChatGLM-6B
CUDA_VISIBLE_DEVICES=4 python3 -m fastchat.serve.model_worker \
  --model-path THUDM/chatglm-6b \
  --port 30004 \
  --worker http://localhost:30004
```

**Tested Models:**
- Vicuna (7B, 13B, 33B variants)
- Alpaca, Koala
- OpenAssistant/Pythia
- StabilityAI/StableLM
- Databricks/Dolly
- THUDM/ChatGLM
- FastChat-T5
- Baize
- RWKV

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

#### 4. PEFT (Parameter-Efficient Fine-Tuning) Serving Testing

Tests the multi-model worker with shared base weights for PEFT adapters (LoRA, etc.).

**Setup:**

```bash
# Start controller
python3 -m fastchat.serve.controller

# Start multi-model worker with shared base weights
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Key Testing Points:**
- Validates `fastchat.serve.multi_model_worker` module
- Tests memory efficiency of shared base weights
- Verifies correct adapter loading and switching
- Environment variable: `PEFT_SHARE_BASE_WEIGHTS=true`

**Sources:** [FastChat/docs/commands/test_process.md:41-52]()

### Test Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as test_cli.py
    participant Launch as launch_openai_api_test_server.py
    participant API as test_openai_api.py
    participant Ctrl as Controller
    participant Worker as Model Workers
    participant Gradio as gradio_web_server_multi
    
    Note over Dev,Gradio: Test 1: CLI Inference
    Dev->>CLI: python3 test_cli.py
    CLI->>CLI: Load model directly
    CLI->>CLI: Run inference tests
    CLI-->>Dev: Test results
    
    Note over Dev,Gradio: Test 2: API Server
    Dev->>Launch: python3 launch_openai_api_test_server.py
    Launch->>Ctrl: Start controller
    Launch->>Worker: Start workers
    Launch->>Launch: Start OpenAI API server
    Dev->>API: python3 test_openai_api.py
    API->>Launch: HTTP requests to API endpoints
    API-->>Dev: Test results
    
    Note over Dev,Gradio: Test 3: GUI Serving
    Dev->>Ctrl: python3 -m fastchat.serve.controller
    Ctrl->>Ctrl: Listen on port 21001
    Dev->>Worker: Start multiple workers (ports 30000-30007)
    Worker->>Ctrl: Register with controller
    Dev->>Gradio: python3 -m fastchat.serve.gradio_web_server_multi
    Gradio->>Ctrl: Query available models
    Ctrl-->>Gradio: Model list
    Gradio-->>Dev: Web UI available for manual testing
    
    Note over Dev,Gradio: Test 4: PEFT Serving
    Dev->>Ctrl: python3 -m fastchat.serve.controller
    Dev->>Worker: PEFT_SHARE_BASE_WEIGHTS=true multi_model_worker
    Worker->>Worker: Load shared base model
    Worker->>Worker: Load multiple PEFT adapters
    Worker->>Ctrl: Register all model variants
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

## Development Workflow Best Practices

### Local Development Setup

1. **Create isolated environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

2. **Install in development mode:**
   ```bash
   pip3 install -e ".[dev]"  # Install with development dependencies
   ```

3. **Configure IDE:**
   - Ensure `.vscode` and `.idea` directories are git-ignored
   - Configure linting to use `.pylintrc`
   - Set line length to 100 characters
   - Use 4-space indentation

**Sources:** [.gitignore:163-164]()

### Code Quality Checks

Before committing code, developers should run:

1. **Pylint:**
   ```bash
   pylint fastchat --rcfile=FastChat/.pylintrc
   ```

2. **Test suite:**
   ```bash
   # Quick validation
   python3 test_cli.py
   
   # Full API testing
   python3 launch_openai_api_test_server.py
   python3 test_openai_api.py
   ```

3. **Clean up outputs:**
   Ensure no temporary files are committed:
   - Remove files matching `*.json`, `*.jsonl` patterns (except whitelisted test data)
   - Clean `outputs/`, `scripts/` directories
   - Remove custom development scripts like `g_push.sh`

**Sources:** [.gitignore:173-181](), [FastChat/docs/commands/test_process.md:1-15]()

### Multi-Process Development

When developing distributed components (controller, workers, API server), use multiple terminal sessions:

| Terminal | Purpose | Port | Command |
|----------|---------|------|---------|
| 1 | Controller | 21001 | `python3 -m fastchat.serve.controller` |
| 2 | Model Worker 1 | 30000 | `python3 -m fastchat.serve.model_worker --model-path <path> --port 30000` |
| 3 | Model Worker 2 | 30002 | `python3 -m fastchat.serve.model_worker --model-path <path> --port 30002` |
| 4 | API/Web Server | 8000/7860 | `python3 -m fastchat.serve.openai_api_server` or `gradio_web_server_multi` |
| 5 | Test client | N/A | `python3 test_openai_api.py` |

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

### GPU Management in Development

When testing with multiple workers on shared GPU hardware:

```bash
# Distribute workers across available GPUs
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker --num-gpus 2 --port 30000
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker --num-gpus 2 --port 30002
CUDA_VISIBLE_DEVICES=4 python3 -m fastchat.serve.model_worker --port 30004
```

**Best Practices:**
- Use `CUDA_VISIBLE_DEVICES` to isolate workers
- Test with both single-GPU and multi-GPU configurations
- Monitor GPU memory with `nvidia-smi`
- Test quantized models (GPTQ, AWQ) separately

**Sources:** [FastChat/docs/commands/test_process.md:24-34]()

## Related Documentation

For more specific development topics, see:
- **Development Setup:** [Development Setup](#10.1) - Detailed dependency installation and environment configuration
- **Code Standards:** [Code Standards](#10.2) - In-depth coding conventions and style guide
- **Testing:** [Testing](#10.3) - Comprehensive testing procedures and test writing guide
- **Contributing:** [Contributing](#10.4) - Contribution guidelines, PR process, and community standards
- **Adding Model Support:** [Adding New Model Support](#4.3) - How to implement support for new models
- **Deployment:** [Production Best Practices](#7.3) - Production deployment considerations

This development guide provides the foundation for contributing to FastChat. The testing infrastructure ensures code quality, while the code standards maintain consistency across the codebase.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FastChat/.pylintrc](FastChat/.pylintrc)
- [FastChat/docs/commands/pypi.md](FastChat/docs/commands/pypi.md)

</details>



This document covers the setup process for developers who want to contribute to FastChat or extend its functionality. It includes environment configuration, dependency installation, and development tool setup. For information about coding standards and linting rules, see [Code Standards](#10.2). For testing procedures, see [Testing](#10.3).

## Purpose and Scope

This guide enables developers to:
- Set up a local development environment for FastChat
- Install all required dependencies in editable mode
- Configure development tools (linters, formatters, type checkers)
- Verify the installation is working correctly

This page focuses on the initial setup. For deployment configurations, see [Deployment](#7). For running FastChat services, see [Getting Started](#2).

## Prerequisites

### System Requirements

**Python Version**: FastChat requires Python 3.8 or higher. Python 3.9 or 3.10 is recommended for development.

**Operating System**: 
- Linux (Ubuntu 20.04+ recommended)
- macOS (10.15+)
- Windows with WSL2

**Hardware**:
- **CPU**: Multi-core processor (4+ cores recommended)
- **RAM**: Minimum 16GB (32GB+ recommended for running models locally)
- **GPU**: Optional for development, but required for testing model serving functionality
  - NVIDIA GPU with CUDA support (compute capability 7.0+)
  - 8GB+ VRAM for small models, 24GB+ for larger models

**Software Dependencies**:
- Git
- pip (Python package manager)
- Build tools (gcc, make) for compiling certain dependencies

### Development Environment Setup Workflow

```mermaid
graph TB
    Start["Start Development Setup"]
    
    subgraph "System Preparation"
        CheckPython["Check Python Version<br/>(3.8+)"]
        InstallGit["Install Git"]
        InstallBuild["Install Build Tools<br/>(gcc, make)"]
    end
    
    subgraph "Repository Setup"
        CloneRepo["Clone Repository<br/>git clone https://github.com/thunlp/ChatEval"]
        CDRepo["cd ChatEval/FastChat"]
    end
    
    subgraph "Python Environment"
        CreateVenv["Create Virtual Environment<br/>python -m venv venv"]
        ActivateVenv["Activate Environment<br/>source venv/bin/activate"]
        UpgradePip["Upgrade pip<br/>pip install --upgrade pip"]
        InstallEditable["Install FastChat (editable)<br/>pip install -e ."]
        InstallDev["Install Dev Dependencies<br/>pip install -e .[dev]"]
    end
    
    subgraph "Development Tools"
        InstallPylint["Install pylint"]
        InstallTwine["Install twine<br/>(for package publishing)"]
        InstallBuild["Install build<br/>(for package building)"]
        ConfigurePylint["Configure .pylintrc"]
    end
    
    subgraph "Verification"
        RunImport["Test Import<br/>python -c 'import fastchat'"]
        RunCLI["Test CLI<br/>python -m fastchat.serve.cli --help"]
        RunLint["Run Linting<br/>pylint fastchat/"]
    end
    
    Start --> CheckPython
    CheckPython --> InstallGit
    InstallGit --> InstallBuild
    InstallBuild --> CloneRepo
    CloneRepo --> CDRepo
    CDRepo --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> UpgradePip
    UpgradePip --> InstallEditable
    InstallEditable --> InstallDev
    InstallDev --> InstallPylint
    InstallPylint --> InstallTwine
    InstallTwine --> InstallBuild
    InstallBuild --> ConfigurePylint
    ConfigurePylint --> RunImport
    RunImport --> RunCLI
    RunCLI --> RunLint
    RunLint --> End["Development Environment Ready"]
    
    style Start fill:#e1f5ff
    style End fill:#d4edda
```

Sources: [FastChat/docs/commands/pypi.md:1-12](), [.gitignore:124-131]()

## Repository Setup

### Cloning the Repository

Clone the ChatEval repository from GitHub:

```bash
git clone https://github.com/thunlp/ChatEval.git
cd ChatEval/FastChat
```

### Repository Structure

The FastChat component is located in the `FastChat/` subdirectory of the ChatEval repository. Key directories include:

| Directory | Purpose |
|-----------|---------|
| `fastchat/` | Main Python package containing all FastChat modules |
| `fastchat/serve/` | Server components (controller, workers, API server) |
| `fastchat/model/` | Model adapters and conversation templates |
| `fastchat/train/` | Training scripts and data processing |
| `fastchat/eval/` | Evaluation tools (MT-bench, Chatbot Arena) |
| `docs/` | Documentation and command references |
| `scripts/` | Utility scripts for deployment and testing |
| `tests/` | Test suite |

Sources: [.gitignore:1-181]()

## Python Environment Setup

### Creating a Virtual Environment

It is strongly recommended to use a virtual environment to isolate FastChat dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

The `.gitignore` file is configured to exclude common virtual environment directories: `.env`, `.venv`, `env/`, `venv/`, `ENV/`.

Sources: [.gitignore:124-131]()

### Installing Dependencies

#### Upgrade pip

First, ensure pip is up-to-date:

```bash
python3 -m pip install --upgrade pip
```

Sources: [FastChat/docs/commands/pypi.md:4]()

#### Editable Installation

Install FastChat in editable mode, which allows you to modify the code and see changes immediately without reinstalling:

```bash
# Basic installation
pip3 install -e .

# With development dependencies
pip3 install -e .[dev]

# With specific extras (model_worker, webui, etc.)
pip3 install -e .[model_worker,webui]
```

The `-e` flag (editable mode) creates a link to your local source code directory, so any changes you make are immediately reflected when importing the `fastchat` package.

### Development Dependencies

Install additional tools required for development:

```bash
# Linting and code quality
pip3 install pylint

# Package building and publishing
pip3 install twine
pip3 install build

# Type checking (optional)
pip3 install mypy

# Testing (optional, if not included in dev extras)
pip3 install pytest pytest-cov
```

Sources: [FastChat/docs/commands/pypi.md:1-6]()

## Development Tools Configuration

### Linting with Pylint

FastChat uses Pylint for code quality checks. The configuration is defined in `.pylintrc` following Google Python style guide principles.

#### Pylint Configuration Overview

```mermaid
graph LR
    subgraph "Pylint Configuration"
        PylintRC[".pylintrc"]
        
        subgraph "Key Settings"
            Jobs["jobs=4<br/>Parallel Processing"]
            MaxLine["max-line-length=100"]
            IndentSize["indent-string='    '<br/>(4 spaces)"]
            Ignores["ignore=third_party,<br/>ray_patches,providers"]
        end
        
        subgraph "Disabled Checks"
            Abstract["abstract-method"]
            ArgsDiffer["arguments-differ"]
            TooMany["too-many-*"]
            Imports["import-error,<br/>import-self"]
            Logging["logging-format-interpolation,<br/>logging-fstring-interpolation"]
        end
        
        subgraph "Naming Conventions"
            Functions["function-rgx:<br/>camelCase or snake_case"]
            Variables["variable-rgx:<br/>snake_case"]
            Classes["class-rgx:<br/>PascalCase"]
            Constants["const-rgx:<br/>UPPER_CASE"]
        end
    end
    
    PylintRC --> Jobs
    PylintRC --> MaxLine
    PylintRC --> IndentSize
    PylintRC --> Ignores
    PylintRC --> Abstract
    PylintRC --> ArgsDiffer
    PylintRC --> TooMany
    PylintRC --> Imports
    PylintRC --> Logging
    PylintRC --> Functions
    PylintRC --> Variables
    PylintRC --> Classes
    PylintRC --> Constants
```

Sources: [FastChat/.pylintrc:1-450]()

#### Running Pylint

To check your code against the project's style standards:

```bash
# Check entire fastchat package
pylint fastchat/

# Check specific module
pylint fastchat/serve/controller.py

# Check with 4 parallel jobs (as configured)
pylint -j 4 fastchat/

# Generate a detailed report
pylint --reports=y fastchat/
```

#### Key Pylint Rules

| Setting | Value | Description |
|---------|-------|-------------|
| `max-line-length` | 100 | Maximum characters per line |
| `indent-string` | 4 spaces | Indentation unit |
| `jobs` | 4 | Parallel processing for faster checks |
| `ignore` | `third_party`, `ray_patches`, `providers` | Directories to skip |

Sources: [FastChat/.pylintrc:8-30](), [FastChat/.pylintrc:269-270](), [FastChat/.pylintrc:25](), [FastChat/.pylintrc:11]()

#### Disabled Checks

The configuration disables several checks that are either too strict or not applicable to the project. Notable disabled checks include:

- **Structure checks**: `too-many-arguments`, `too-many-branches`, `too-many-locals`, `too-many-statements`
- **Import checks**: `import-error`, `import-self`, `wrong-import-order`
- **Logging checks**: `logging-format-interpolation`, `logging-fstring-interpolation`
- **Documentation**: `missing-function-docstring`

Sources: [FastChat/.pylintrc:53-151]()

### IDE Configuration

#### Ignored Files and Directories

The `.gitignore` file specifies patterns that should be excluded from version control. IDEs should respect these patterns:

**IDE-specific files** (already ignored):
- `.idea/` - JetBrains IDEs (PyCharm, IntelliJ)
- `.vscode/` - Visual Studio Code
- `.DS_Store` - macOS Finder metadata

**Build artifacts** (already ignored):
- `build/`, `dist/` - Package build outputs
- `*.egg-info/` - Package metadata
- `__pycache__/`, `*.pyc` - Python bytecode

**Development artifacts**:
- `outputs/` - Custom output directory
- `scripts/` - Personal development scripts
- `*.json`, `*.jsonl` - JSON files (with specific exceptions)

Sources: [.gitignore:163-181](), [.gitignore:9-29](), [.gitignore:1-4]()

#### Recommended IDE Settings

**PyCharm/IntelliJ IDEA**:
- Set Python interpreter to the virtual environment
- Configure code style to match Pylint rules (4-space indentation, 100-char line length)
- Enable Pylint integration via plugin
- Mark `fastchat/` as Sources Root

**Visual Studio Code**:
```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.linting.pylintPath": "pylint",
  "python.linting.pylintArgs": ["--rcfile=.pylintrc"],
  "python.formatting.provider": "black",
  "editor.rulers": [100],
  "python.analysis.extraPaths": ["./fastchat"]
}
```

## Package Building (Optional)

For developers who need to build and publish packages:

### Build Configuration

```mermaid
graph TB
    subgraph "Package Build Process"
        Source["Source Code<br/>fastchat/"]
        
        subgraph "Build Tools"
            Pip["pip (upgraded)"]
            BuildTool["build package"]
            Twine["twine"]
        end
        
        subgraph "Build Artifacts"
            SDist["Source Distribution<br/>dist/*.tar.gz"]
            Wheel["Wheel Distribution<br/>dist/*.whl"]
        end
        
        subgraph "Publishing"
            TestPyPI["TestPyPI<br/>(testing)"]
            PyPI["PyPI<br/>(production)"]
        end
        
        Upload["scripts/upload_pypi.sh"]
    end
    
    Source --> Pip
    Pip --> BuildTool
    BuildTool --> SDist
    BuildTool --> Wheel
    SDist --> Twine
    Wheel --> Twine
    Twine --> TestPyPI
    Twine --> PyPI
    Upload -.->|automates| Twine
```

Sources: [FastChat/docs/commands/pypi.md:1-12]()

### Building Packages

Required tools (already installed in development setup):
- `twine` - For uploading to PyPI
- `build` - For building distributions

To build packages locally:

```bash
# Build source distribution and wheel
python3 -m build

# Output will be in dist/
# - dist/fschat-*.tar.gz (source distribution)
# - dist/fschat-*.whl (wheel distribution)
```

To upload to PyPI (maintainers only):

```bash
bash scripts/upload_pypi.sh
```

Sources: [FastChat/docs/commands/pypi.md:8-11]()

## Verification

### Testing the Installation

After completing the setup, verify your environment:

#### 1. Import Test

```bash
python -c "import fastchat; print(fastchat.__version__)"
```

This should print the FastChat version without errors.

#### 2. CLI Test

```bash
python -m fastchat.serve.cli --help
```

This should display the CLI help message.

#### 3. Module Structure Test

```bash
python -c "
from fastchat.serve.controller import Controller
from fastchat.serve.model_worker import ModelWorker
from fastchat.serve.openai_api_server import app_settings
print('All core modules imported successfully')
"
```

#### 4. Linting Test

```bash
# Run pylint on a sample file
pylint fastchat/serve/controller.py

# Should complete without critical errors
```

### Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'fastchat'` | Package not installed or venv not activated | Ensure venv is activated and run `pip install -e .` |
| `ImportError: cannot import name 'xyz'` | Dependencies not fully installed | Run `pip install -e .[dev]` to install all dependencies |
| Pylint errors on valid code | Outdated pylint | Upgrade pylint: `pip install --upgrade pylint` |
| GPU not detected | CUDA/PyTorch installation issue | See [Installation](#2.1) for GPU-specific setup |
| Permission errors during install | Missing write permissions | Use virtual environment or add `--user` flag |

## Development Environment Structure

```mermaid
graph TB
    subgraph "Development Environment"
        Repo["Repository Root<br/>ChatEval/"]
        
        subgraph "FastChat Directory"
            FastChat["FastChat/"]
            
            subgraph "Source Code"
                Package["fastchat/<br/>(Python package)"]
                Serve["fastchat/serve/"]
                Model["fastchat/model/"]
                Train["fastchat/train/"]
                Eval["fastchat/eval/"]
            end
            
            subgraph "Configuration"
                Pylintrc[".pylintrc"]
                SetupPy["setup.py"]
                Requirements["requirements.txt"]
            end
            
            subgraph "Development Files"
                Docs["docs/"]
                Scripts["scripts/"]
                Tests["tests/"]
            end
            
            subgraph "Ignored (not tracked)"
                Venv["venv/<br/>(virtual environment)"]
                Build["build/"]
                Dist["dist/"]
                EggInfo["*.egg-info/"]
                Pycache["__pycache__/"]
                Idea[".idea/"]
                Vscode[".vscode/"]
            end
        end
    end
    
    Repo --> FastChat
    FastChat --> Package
    FastChat --> Pylintrc
    FastChat --> SetupPy
    FastChat --> Requirements
    FastChat --> Docs
    FastChat --> Scripts
    FastChat --> Tests
    FastChat -.->|ignored| Venv
    FastChat -.->|ignored| Build
    FastChat -.->|ignored| Dist
    FastChat -.->|ignored| EggInfo
    FastChat -.->|ignored| Pycache
    FastChat -.->|ignored| Idea
    FastChat -.->|ignored| Vscode
    
    Package --> Serve
    Package --> Model
    Package --> Train
    Package --> Eval
```

Sources: [.gitignore:1-181](), [FastChat/.pylintrc:1-450]()

## Next Steps

After completing the development setup:

1. **Review Code Standards**: See [Code Standards](#10.2) for detailed coding conventions
2. **Run Tests**: See [Testing](#10.3) to verify your changes don't break existing functionality
3. **Make Contributions**: See [Contributing](#10.4) for guidelines on submitting changes
4. **Understand Architecture**: Review [Core Architecture](#3) to understand system components

For specific development tasks:
- **Adding Model Support**: See [Adding New Model Support](#4.3)
- **Modifying Serving**: See [Model Workers](#3.2) and [OpenAI-Compatible API Server](#3.3)
- **Training Models**: See [Training & Fine-tuning](#5)
- **Evaluation**: See [Chatbot Arena & Evaluation](#6)

---

# Page: Code Standards

# Code Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/.gitignore](FastChat/.gitignore)
- [FastChat/.pylintrc](FastChat/.pylintrc)

</details>



This document describes the coding conventions, linting rules, and quality standards enforced by the FastChat project. These standards ensure code consistency, maintainability, and quality across the codebase. For information about setting up your development environment to work with these standards, see [Development Setup](#10.1). For guidelines on contributing code that meets these standards, see [Contributing](#10.4).

## Overview

FastChat enforces code quality through automated linting using Pylint with a configuration based on Google's Python Style Guide. The project maintains strict naming conventions, formatting rules, and import organization standards to ensure a consistent codebase that is easy to read and maintain.

**Sources:** [.pylintrc:1-6]()

## Linting Infrastructure

### Pylint Configuration

The project uses Pylint as its primary static analysis tool, configured through `.pylintrc` located at the repository root. The configuration is based on Google's Python Style Guide with project-specific customizations.

```mermaid
graph TB
    subgraph "Linting Pipeline"
        Code["Python Source Files<br/>fastchat/**/*.py"]
        Pylint["Pylint<br/>Static Analyzer"]
        Config[".pylintrc<br/>Configuration File"]
        Report["Linting Report<br/>Errors & Warnings"]
    end
    
    subgraph "Configuration Sections"
        Master["[MASTER]<br/>Execution Settings"]
        Messages["[MESSAGES CONTROL]<br/>Enabled/Disabled Checks"]
        Format["[FORMAT]<br/>Code Layout Rules"]
        Basic["[BASIC]<br/>Naming Conventions"]
        Imports["[IMPORTS]<br/>Import Organization"]
        String["[STRING]<br/>Quote Consistency"]
    end
    
    Code --> Pylint
    Config --> Pylint
    Pylint --> Report
    
    Config --> Master
    Config --> Messages
    Config --> Format
    Config --> Basic
    Config --> Imports
    Config --> String
```

**Diagram: Pylint Configuration Architecture**

**Sources:** [.pylintrc:1-450]()

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `jobs` | 4 | Use 4 parallel processes for faster analysis |
| `persistent` | no | Don't cache results between runs |
| `ignore` | `third_party,ray_patches,providers` | Skip external dependencies |
| `max-line-length` | 100 | Maximum characters per line |
| `indent-string` | 4 spaces | Indentation unit |

**Sources:** [.pylintrc:24-26](), [.pylintrc:18](), [.pylintrc:11](), [.pylintrc:270](), [.pylintrc:296]()

## Naming Conventions

FastChat follows strict naming patterns enforced through regular expressions in the Pylint configuration. The project supports both snake_case and CamelCase where appropriate.

### Naming Pattern Reference

```mermaid
graph LR
    subgraph "Variables & Attributes"
        Var["variable_rgx<br/>^[a-z][a-z0-9_]*$<br/>snake_case"]
        Attr["attr_rgx<br/>^_{0,2}[a-z][a-z0-9_]*$<br/>snake_case + underscores"]
    end
    
    subgraph "Functions & Methods"
        Func["function_rgx<br/>setUp/tearDown<br/>CamelCase<br/>snake_case"]
        Method["method_rgx<br/>Multiple patterns<br/>test_*, _private, public"]
    end
    
    subgraph "Classes & Constants"
        Class["class_rgx<br/>^_?[A-Z][a-zA-Z0-9]*$<br/>PascalCase"]
        Const["const_rgx<br/>UPPER_CASE<br/>__dunder__<br/>lowercase"]
    end
    
    subgraph "Modules"
        Module["module_rgx<br/>^(_?[a-z][a-z0-9_]*|__init__)$<br/>snake_case"]
    end
```

**Diagram: Naming Convention Patterns**

**Sources:** [.pylintrc:200-228]()

### Detailed Naming Rules

| Entity Type | Pattern | Examples |
|-------------|---------|----------|
| **Variables** | `^[a-z][a-z0-9_]*$` | `model_name`, `worker_id`, `device_count` |
| **Constants** | `^[A-Z][A-Z0-9_]*$` or `^[a-z][a-z0-9_]*$` | `MAX_WORKERS`, `API_VERSION`, `logger` |
| **Functions** | snake_case or CamelCase | `load_model()`, `setUp()`, `process_request()` |
| **Classes** | `^_?[A-Z][a-zA-Z0-9]*$` | `ModelWorker`, `Controller`, `_BaseAdapter` |
| **Methods** | snake_case, CamelCase, or test patterns | `get_worker()`, `test_api_server()`, `_private_helper()` |
| **Modules** | `^[a-z][a-z0-9_]*$` | `model_worker.py`, `conversation.py`, `__init__.py` |
| **Arguments** | `^[a-z][a-z0-9_]*$` | `model_path`, `device_map`, `temperature` |

**Sources:** [.pylintrc:204](), [.pylintrc:207](), [.pylintrc:201](), [.pylintrc:222](), [.pylintrc:228](), [.pylintrc:225](), [.pylintrc:213]()

### Good and Bad Names

The configuration explicitly defines acceptable and unacceptable names:

- **Good names:** `main`, `_` (for unused variables)
- **Dummy variables:** Match `^\*{0,2}(_$|unused_|dummy_)` pattern

**Sources:** [.pylintrc:184](), [.pylintrc:325]()

## Code Formatting Standards

### Line Length and Indentation

The project enforces consistent formatting to maintain readability:

| Rule | Value | Notes |
|------|-------|-------|
| Maximum line length | 100 characters | Exceptions for URLs and imports |
| Indentation | 4 spaces | Consistent with PEP 8 |
| Single-line if statements | Allowed | When no else clause exists |
| Indent after parenthesis | 4 spaces | For hanging/continued lines |

**Sources:** [.pylintrc:270](), [.pylintrc:296](), [.pylintrc:282](), [.pylintrc:299]()

### String Quote Conventions

FastChat enforces consistent quote usage throughout the codebase:

```python
# Single quotes for regular strings
string_quote='single'

# Double quotes for triple-quoted strings
triple_quote=double

# Double quotes for docstrings
docstring_quote=double
```

The configuration enables quote consistency checking to ensure uniform style.

**Sources:** [.pylintrc:447-449](), [.pylintrc:315]()

### Import Organization

Long lines are automatically excepted for import statements, allowing clear import declarations:

```python
ignore-long-lines=(?x)(
  ^\s*(\#\ )?<?https?://\S+>?$|
  ^\s*(from\s+\S+\s+)?import\s+.+$)
```

**Sources:** [.pylintrc:276-278]()

## Disabled Checks

The project disables numerous Pylint checks to balance code quality with practical development needs. These are intentionally disabled rather than representing code quality issues.

### Categories of Disabled Checks

```mermaid
graph TB
    subgraph "Architecture Decisions"
        Abstract["abstract-method<br/>Not required"]
        NoSelf["no-self-use<br/>Methods can be instance-bound"]
        TooMany["too-many-*<br/>Complexity checks relaxed"]
    end
    
    subgraph "Python 2/3 Compatibility"
        Builtin["*-builtin checks<br/>Legacy Python 2 constructs"]
        OldStyle["old-* checks<br/>Deprecated syntax"]
    end
    
    subgraph "Style Preferences"
        NoElse["no-else-return<br/>no-else-raise<br/>Style choice"]
        Logging["logging-format-interpolation<br/>logging-fstring-interpolation<br/>FIXME comments"]
    end
    
    subgraph "Documentation"
        Docstring["missing-function-docstring<br/>Not enforced everywhere"]
        NoDocstring["no-docstring-rgx<br/>Exemptions for tests"]
    end
    
    subgraph "Pragmatic Allowances"
        Import["import-error<br/>import-self<br/>Dynamic imports OK"]
        Global["global-statement<br/>Allowed when needed"]
        Fixme["fixme<br/>TODO comments allowed"]
    end
```

**Diagram: Disabled Check Categories**

**Sources:** [.pylintrc:53-150]()

### Notable Disabled Checks

| Check | Reason for Disabling |
|-------|---------------------|
| `too-many-arguments` | Common in ML/AI code with many hyperparameters |
| `too-many-locals` | Complex model serving logic requires many local variables |
| `too-many-instance-attributes` | Model workers and controllers need extensive configuration |
| `logging-format-interpolation` | Marked with FIXME, may be enabled in future |
| `logging-fstring-interpolation` | Marked with FIXME, may be enabled in future |
| `missing-function-docstring` | Not enforced project-wide |
| `import-error` | Dynamic imports and optional dependencies |
| `fixme` | TODO comments are acceptable for tracking work |

**Sources:** [.pylintrc:130-138](), [.pylintrc:88-89](), [.pylintrc:94](), [.pylintrc:80](), [.pylintrc:74]()

## Excluded Files and Directories

### Version Control Exclusions

The `.gitignore` file defines patterns for files that should never be committed:

```mermaid
graph TB
    subgraph "Python Artifacts"
        Pycache["__pycache__/<br/>Compiled bytecode"]
        Pyc["*.pyc<br/>Bytecode files"]
        EggInfo["*.egg-info<br/>Package metadata"]
        Dist["dist/<br/>Build distributions"]
        Venv[".venv<br/>Virtual environments"]
    end
    
    subgraph "Development Files"
        Logs["*.log, *.log.*<br/>Log files"]
        Json["*.json<br/>Except DeepSpeed configs"]
        Editor[".idea/, *.swp<br/>Editor files"]
        DS[".DS_Store<br/>macOS metadata"]
    end
    
    subgraph "ML Artifacts"
        Wandb["wandb/<br/>Experiment tracking"]
        Output["output/<br/>Model outputs"]
        Checkpoints["checkpoints_*<br/>Training checkpoints"]
    end
    
    subgraph "Data Files"
        Pkl["*.pkl<br/>Pickle files"]
        Csv["*.csv<br/>Data exports"]
        TestData["tests/state_of_the_union.txt<br/>Test fixtures"]
    end
    
    subgraph "Build Artifacts"
        Build["build/<br/>Build directory"]
    end
```

**Diagram: Git Ignored Patterns**

**Sources:** [.gitignore:1-32]()

### Linting Exclusions

The Pylint configuration excludes specific directories from analysis:

```python
ignore=third_party,ray_patches,providers
```

These directories typically contain:
- **third_party:** External dependencies vendored into the repository
- **ray_patches:** Monkey patches for the Ray framework
- **providers:** External provider integrations

**Sources:** [.pylintrc:11]()

### DeepSpeed Configuration Exception

While most JSON files are ignored, DeepSpeed configurations are explicitly included:

```
*.json
!playground/deepspeed_config_s2.json
!playground/deepspeed_config_s3.json
```

This ensures training configurations are version-controlled while excluding other JSON artifacts.

**Sources:** [.gitignore:11-13]()

## Code Quality Enforcement

### Logging Module Standards

The project recognizes multiple logging frameworks for format checking:

```python
logging-modules=logging,absl.logging,tensorflow.io.logging
```

This ensures proper logging practices across different dependencies.

**Sources:** [.pylintrc:344]()

### Docstring Requirements

Functions and classes require docstrings only when they exceed the minimum length threshold:

| Setting | Value |
|---------|-------|
| `docstring-min-length` | 10 lines |
| `no-docstring-rgx` | `(__.*__|main|test.*|.*test|.*Test)$` |

This means:
- Functions/classes with fewer than 10 lines are exempt
- Dunder methods, main functions, and test functions don't require docstrings
- Complex logic should be documented

**Sources:** [.pylintrc:236](), [.pylintrc:232]()

### Similarity Detection

To detect code duplication, Pylint analyzes code similarity:

| Parameter | Value |
|-----------|-------|
| Minimum similarity lines | 4 |
| Ignore comments | Yes |
| Ignore docstrings | Yes |
| Ignore imports | No |

**Sources:** [.pylintrc:350-359]()

## Best Practices Summary

### File Organization

```mermaid
graph LR
    subgraph "Module Structure"
        Imports["Imports<br/>Standard → Third-party → Local"]
        Constants["Module Constants<br/>UPPER_CASE"]
        Classes["Class Definitions<br/>PascalCase"]
        Functions["Functions<br/>snake_case"]
        Main["if __name__ == '__main__':<br/>Entry point"]
    end
    
    Imports --> Constants
    Constants --> Classes
    Classes --> Functions
    Functions --> Main
```

**Diagram: Standard Module Organization**

### Property Decorators

The configuration recognizes these property-producing decorators:

```python
property-classes=abc.abstractproperty,cached_property.cached_property,
                 cached_property.threaded_cached_property,
                 cached_property.cached_property_with_ttl,
                 cached_property.threaded_cached_property_with_ttl
```

**Sources:** [.pylintrc:198]()

### Context Manager Decorators

Recognized context manager decorators:

```python
contextmanager-decorators=contextlib.contextmanager,contextlib2.contextmanager
```

**Sources:** [.pylintrc:244]()

### Exception Handling

The configuration warns about overly broad exception catching:

```python
overgeneral-exceptions=StandardError,Exception,BaseException
```

Catch specific exceptions rather than broad base classes.

**Sources:** [.pylintrc:440-442]()

## Running Linting

To lint the codebase according to these standards:

```bash
# Lint all files
pylint fastchat/

# Lint specific module
pylint fastchat/serve/model_worker.py

# Lint with parallel processing (4 jobs)
pylint --jobs=4 fastchat/

# Generate detailed report
pylint --reports=yes fastchat/
```

The configuration disables full reports by default (`reports=no`) to focus on actionable messages.

**Sources:** [.pylintrc:24-26](), [.pylintrc:167]()

## Integration with Development Workflow

Code standards enforcement integrates with the development workflow at multiple points:

1. **Pre-commit:** Run linting before committing changes
2. **Continuous Integration:** Automated linting in CI pipelines
3. **Code Review:** Standards violations caught during review
4. **Development:** IDE integration for real-time feedback

For testing procedures that validate code standards compliance, see [Testing](#10.3). For the complete contribution workflow, see [Contributing](#10.4).

**Sources:** [.pylintrc:1-450](), [.gitignore:1-32]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)

</details>



## Purpose and Scope

This document describes the testing infrastructure and procedures for FastChat. It covers how to run tests for the various serving modes: CLI inference, OpenAI API server, GUI/web serving, and PEFT (Parameter-Efficient Fine-Tuning) serving. These tests validate end-to-end functionality of the distributed serving architecture.

For information about development environment setup, see [Development Setup](#10.1). For production deployment considerations, see [Production Best Practices](#7.3).

## Test Categories

FastChat's test suite validates four primary serving modes:

| Test Category | Purpose | Components Tested |
|--------------|---------|-------------------|
| CLI Inference | Validates direct model interaction via command-line | `fastchat.serve.cli`, model loading, inference |
| OpenAI API Server | Validates REST API compatibility | `fastchat.serve.openai_api_server`, controller, workers |
| GUI Serving | Validates distributed serving with web interface | Controller, multiple model workers, `gradio_web_server_multi` |
| PEFT Serving | Validates multi-model serving with shared base weights | `multi_model_worker`, PEFT adapters |

Each test category exercises different code paths and architectural components, providing comprehensive coverage of the serving infrastructure.

## Testing Architecture Overview

```mermaid
graph TB
    subgraph "Test Scripts"
        TestCLI["test_cli.py<br/>CLI Inference Test"]
        LaunchAPI["launch_openai_api_test_server.py<br/>Test Server Launcher"]
        TestAPI["test_openai_api.py<br/>API Integration Test"]
        ManualGUI["Manual GUI Test<br/>(test_process.md)"]
        ManualPEFT["Manual PEFT Test<br/>(test_process.md)"]
    end
    
    subgraph "FastChat Components Under Test"
        CLI["fastchat.serve.cli<br/>CLI Module"]
        Controller["fastchat.serve.controller<br/>Worker Registry"]
        ModelWorker["fastchat.serve.model_worker<br/>Standard Worker"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>PEFT Worker"]
        APIServer["fastchat.serve.openai_api_server<br/>REST API"]
        GradioMulti["fastchat.serve.gradio_web_server_multi<br/>Web Interface"]
    end
    
    subgraph "Test Validation Points"
        Inference["Model Inference<br/>Output Generation"]
        Registration["Worker Registration<br/>Heartbeats"]
        Routing["Request Routing<br/>Load Balancing"]
        APICompat["OpenAI API<br/>Compatibility"]
        SharedWeights["Shared Base Weights<br/>PEFT Switching"]
    end
    
    TestCLI --> CLI
    CLI --> Inference
    
    LaunchAPI --> Controller
    LaunchAPI --> ModelWorker
    LaunchAPI --> APIServer
    TestAPI --> APIServer
    APIServer --> Controller
    Controller --> ModelWorker
    APIServer --> APICompat
    ModelWorker --> Inference
    
    ManualGUI --> Controller
    ManualGUI --> ModelWorker
    ManualGUI --> GradioMulti
    GradioMulti --> Routing
    Controller --> Registration
    
    ManualPEFT --> Controller
    ManualPEFT --> MultiWorker
    MultiWorker --> SharedWeights
    MultiWorker --> Inference
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

This architecture shows how test scripts interact with FastChat's serving components. The CLI test validates standalone inference, while API and GUI tests validate the distributed architecture with the controller coordinating multiple workers.

## CLI Inference Testing

### Running CLI Tests

The CLI inference test validates standalone model loading and text generation without the distributed serving infrastructure.

```bash
python3 test_cli.py
```

**Test Scope:**
- Model loading from local paths or Hugging Face Hub
- Tokenizer initialization
- Single-turn and multi-turn conversation handling
- Text generation with various sampling parameters
- Conversation template application

The `test_cli.py` script exercises the `fastchat.serve.cli` module, which is also used for interactive command-line chatting. This test ensures that models can be loaded and generate coherent responses independently of the controller/worker architecture.

**Sources:** [FastChat/docs/commands/test_process.md:1-5]()

## OpenAI API Server Testing

### Test Server Architecture

```mermaid
graph LR
    subgraph "Test Setup"
        Launcher["launch_openai_api_test_server.py"]
        TestScript["test_openai_api.py"]
    end
    
    subgraph "Server Components"
        Ctrl["fastchat.serve.controller<br/>:21001"]
        Worker["fastchat.serve.model_worker<br/>Test Model<br/>:31000"]
        API["fastchat.serve.openai_api_server<br/>:8000"]
    end
    
    subgraph "Endpoints Tested"
        ChatComplete["/v1/chat/completions"]
        Complete["/v1/completions"]
        Models["/v1/models"]
        Embed["/v1/embeddings"]
    end
    
    Launcher -->|"Spawns"| Ctrl
    Launcher -->|"Spawns"| Worker
    Launcher -->|"Spawns"| API
    
    Worker -->|"Registers"| Ctrl
    API -->|"Queries"| Ctrl
    API -->|"Routes to"| Worker
    
    TestScript -->|"HTTP POST"| ChatComplete
    TestScript -->|"HTTP POST"| Complete
    TestScript -->|"HTTP GET"| Models
    TestScript -->|"HTTP POST"| Embed
    
    ChatComplete --> API
    Complete --> API
    Models --> API
    Embed --> API
```

**Sources:** [FastChat/docs/commands/test_process.md:7-15]()

### Running API Tests

The OpenAI API test is a two-step process:

**Step 1: Launch Test Server**
```bash
python3 launch_openai_api_test_server.py
```

This script spawns the three-component architecture:
1. Controller process on port 21001
2. Model worker process with a test model
3. OpenAI API server process on port 8000

**Step 2: Run API Tests**
```bash
python3 test_openai_api.py
```

This script sends HTTP requests to the API endpoints, validating:
- `/v1/chat/completions` - Chat-style completions with message history
- `/v1/completions` - Direct text completions
- `/v1/models` - Model listing endpoint
- `/v1/embeddings` - Text embedding generation (if supported)

The tests verify response formats match OpenAI's API specification, ensuring compatibility with OpenAI SDK clients and tools like LangChain.

**Sources:** [FastChat/docs/commands/test_process.md:7-15]()

## GUI Serving Testing

### Multi-Model GUI Test Configuration

GUI serving tests validate the full distributed architecture with multiple concurrent model workers serving different models. This is the most comprehensive integration test.

**Test Architecture:**

```mermaid
graph TB
    Controller["fastchat.serve.controller<br/>:21001"]
    Gradio["fastchat.serve.gradio_web_server_multi<br/>Multi-Model Interface<br/>:7860"]
    
    subgraph "Worker Pool - Configuration Set 1"
        W1["model_worker<br/>koala-13b<br/>GPU 0,1<br/>:30000"]
        W2["model_worker<br/>alpaca-13b<br/>GPU 2,3<br/>:30002"]
        W3["model_worker<br/>vicuna-13b<br/>GPU 4,5<br/>:30004"]
        W4["model_worker<br/>oasst-sft-1-pythia-12b<br/>GPU 6,7<br/>:30006"]
    end
    
    subgraph "Worker Pool - Configuration Set 2"
        W5["model_worker<br/>stablelm-tuned-alpha-7b<br/>GPU 0,1<br/>:30000"]
        W6["model_worker<br/>dolly-v2-12b<br/>GPU 2,3<br/>:30002"]
        W7["model_worker<br/>chatglm-6b<br/>GPU 4<br/>:30004"]
        W8["model_worker<br/>fastchat-t5-3b<br/>GPU 5<br/>:30005"]
        W9["model_worker<br/>baize-7b<br/>GPU 6<br/>:30006"]
        W10["model_worker<br/>RWKV-4-Raven-7B<br/>GPU 7<br/>:30007"]
    end
    
    W1 -->|"Register"| Controller
    W2 -->|"Register"| Controller
    W3 -->|"Register"| Controller
    W4 -->|"Register"| Controller
    W5 -->|"Register"| Controller
    W6 -->|"Register"| Controller
    W7 -->|"Register"| Controller
    W8 -->|"Register"| Controller
    W9 -->|"Register"| Controller
    W10 -->|"Register"| Controller
    
    Gradio -->|"Query Workers"| Controller
    Controller -->|"Route Requests"| W1
    Controller -->|"Route Requests"| W2
    Controller -->|"Route Requests"| W3
```

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

### Running GUI Tests

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

The controller must be started first as it serves as the registry for all workers.

**Step 2: Start Model Workers**

Two example configurations are provided in the test documentation, showcasing different model distributions across GPUs.

**Configuration Set 1** (lines 24-27):
```bash
# Koala-13B on GPUs 0,1
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/koala-13b \
  --num-gpus 2 --port 30000 --worker http://localhost:30000

# Alpaca-13B on GPUs 2,3
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/alpaca-13b \
  --num-gpus 2 --port 30002 --worker http://localhost:30002

# Vicuna-13B on GPUs 4,5
CUDA_VISIBLE_DEVICES=4,5 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --num-gpus 2 --port 30004 --worker http://localhost:30004

# OpenAssistant Pythia-12B on GPUs 6,7
CUDA_VISIBLE_DEVICES=6,7 python3 -m fastchat.serve.model_worker \
  --model-path OpenAssistant/oasst-sft-1-pythia-12b \
  --num-gpus 2 --port 30006 --worker http://localhost:30006
```

**Configuration Set 2** (lines 29-34):
```bash
# StableLM on GPUs 0,1
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path StabilityAI/stablelm-tuned-alpha-7b \
  --num-gpus 2 --port 30000 --worker http://localhost:30000

# Dolly v2-12B on GPUs 2,3
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker \
  --model-path databricks/dolly-v2-12b \
  --num-gpus 2 --port 30002 --worker http://localhost:30002

# ChatGLM-6B on GPU 4 (single GPU)
CUDA_VISIBLE_DEVICES=4 python3 -m fastchat.serve.model_worker \
  --model-path THUDM/chatglm-6b \
  --port 30004 --worker http://localhost:30004

# FastChat-T5-3B on GPU 5 (single GPU)
CUDA_VISIBLE_DEVICES=5 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --port 30005 --worker http://localhost:30005

# Baize-7B on GPU 6
CUDA_VISIBLE_DEVICES=6 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/baize-7b \
  --port 30006 --worker http://localhost:30006

# RWKV-4-Raven-7B on GPU 7
CUDA_VISIBLE_DEVICES=7 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/RWKV-4-Raven-7B-v11x-Eng99%-Other1%-20230429-ctx8192.pth \
  --port 30007 --worker http://localhost:30007
```

**Step 3: Launch Gradio Web Server**
```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

This launches the multi-model Gradio interface, which connects to the controller and provides a browser-based UI for interacting with all registered models.

### Test Validation Points

| Component | Validation |
|-----------|-----------|
| Worker Registration | All workers successfully register with controller and maintain heartbeats |
| Model Selection | Gradio interface correctly lists all registered models |
| Request Routing | Controller routes requests to appropriate workers based on model selection |
| Multi-GPU Handling | Workers correctly utilize specified GPUs (via `CUDA_VISIBLE_DEVICES` and `--num-gpus`) |
| Concurrent Serving | Multiple models can serve requests simultaneously |

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

## PEFT Serving Testing

### PEFT Multi-Model Architecture

PEFT (Parameter-Efficient Fine-Tuning) serving tests validate the `multi_model_worker` module's ability to serve multiple LoRA/adapter models while sharing a common base model in memory.

```mermaid
graph TB
    Controller["fastchat.serve.controller"]
    
    subgraph "multi_model_worker Process"
        BaseModel["Shared Base Model<br/>pythia-160m<br/>Loaded Once"]
        Adapter1["LoRA Adapter 1<br/>lora16_peft_chat<br/>~10MB"]
        Adapter2["LoRA Adapter 2<br/>lora8_peft_chat<br/>~5MB"]
        
        BaseModel -.->|"Shares Weights"| Adapter1
        BaseModel -.->|"Shares Weights"| Adapter2
    end
    
    Request1["Request for Model 1"]
    Request2["Request for Model 2"]
    
    Request1 --> Controller
    Request2 --> Controller
    Controller -->|"Routes to Adapter 1"| Adapter1
    Controller -->|"Routes to Adapter 2"| Adapter2
    
    Adapter1 -->|"Inference with<br/>Base + LoRA"| Response1["Response 1"]
    Adapter2 -->|"Inference with<br/>Base + LoRA"| Response2["Response 2"]
```

**Sources:** [FastChat/docs/commands/test_process.md:41-52]()

### Running PEFT Tests

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Start Multi-Model Worker with PEFT Sharing**
```bash
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Key Configuration:**
- `PEFT_SHARE_BASE_WEIGHTS=true` - Environment variable enabling base weight sharing
- Multiple `--model-path` arguments specify different PEFT adapter models
- Both adapters share the same base model (`pythia-160m`) in memory

### Memory Efficiency Benefits

| Configuration | Memory Usage | Models Served |
|--------------|--------------|---------------|
| Separate Workers | ~2x base model size + 2x adapter size | 2 |
| Multi-Model Worker (no sharing) | ~2x base model size + 2x adapter size | 2 |
| Multi-Model Worker (sharing) | ~1x base model size + 2x adapter size | 2 |

For large base models (e.g., 13B parameters), sharing base weights can save 10-20GB of GPU memory, enabling more models to be served on the same hardware.

**Sources:** [FastChat/docs/commands/test_process.md:41-52]()

## Test Execution Workflow

### Complete Test Sequence

```mermaid
graph TD
    Start["Start Testing"]
    
    TestCLI["1. Run CLI Test<br/>python3 test_cli.py"]
    ValidateCLI{"CLI Test<br/>Passes?"}
    
    LaunchAPI["2. Launch API Server<br/>launch_openai_api_test_server.py"]
    TestAPIScript["3. Run API Tests<br/>python3 test_openai_api.py"]
    ValidateAPI{"API Tests<br/>Pass?"}
    ShutdownAPI["Stop API Test Server"]
    
    StartController["4. Start Controller"]
    StartWorkers["5. Start Model Workers<br/>(Multiple Configurations)"]
    StartGradio["6. Start Gradio Web Server"]
    ManualValidate["7. Manual GUI Testing<br/>Browser Validation"]
    ShutdownGUI["Stop GUI Components"]
    
    StartControllerPEFT["8. Start Controller"]
    StartPEFT["9. Start Multi-Model Worker<br/>PEFT_SHARE_BASE_WEIGHTS=true"]
    ValidatePEFT["10. Test PEFT Switching<br/>Verify Shared Weights"]
    ShutdownPEFT["Stop PEFT Components"]
    
    Complete["All Tests Complete"]
    
    Start --> TestCLI
    TestCLI --> ValidateCLI
    ValidateCLI -->|"No"| FixCLI["Fix CLI Issues"]
    FixCLI --> TestCLI
    ValidateCLI -->|"Yes"| LaunchAPI
    
    LaunchAPI --> TestAPIScript
    TestAPIScript --> ValidateAPI
    ValidateAPI -->|"No"| FixAPI["Fix API Issues"]
    FixAPI --> ShutdownAPI
    ShutdownAPI --> LaunchAPI
    ValidateAPI -->|"Yes"| ShutdownAPI
    ShutdownAPI --> StartController
    
    StartController --> StartWorkers
    StartWorkers --> StartGradio
    StartGradio --> ManualValidate
    ManualValidate --> ShutdownGUI
    
    ShutdownGUI --> StartControllerPEFT
    StartControllerPEFT --> StartPEFT
    StartPEFT --> ValidatePEFT
    ValidatePEFT --> ShutdownPEFT
    
    ShutdownPEFT --> Complete
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

## Test Infrastructure File Locations

| Test Type | Script Location | Documentation |
|-----------|----------------|---------------|
| CLI Inference | `test_cli.py` | [FastChat/docs/commands/test_process.md:1-5]() |
| API Server Launch | `launch_openai_api_test_server.py` | [FastChat/docs/commands/test_process.md:7-11]() |
| API Tests | `test_openai_api.py` | [FastChat/docs/commands/test_process.md:13-15]() |
| GUI Serving | Manual test (documented) | [FastChat/docs/commands/test_process.md:17-39]() |
| PEFT Serving | Manual test (documented) | [FastChat/docs/commands/test_process.md:41-52]() |

## Best Practices for Testing

### Pre-Test Checklist

1. **Environment Setup**: Ensure all dependencies are installed (see [Development Setup](#10.1))
2. **Model Availability**: Download or have access to test models
3. **GPU Resources**: Verify sufficient GPU memory for multi-worker tests
4. **Port Availability**: Check that default ports (21001, 8000, 7860, 30000-30007) are free
5. **Clean State**: Stop any existing FastChat processes before starting tests

### Test Execution Guidelines

- **Sequential Testing**: Run tests in order (CLI → API → GUI → PEFT)
- **Isolation**: Each test category should run in isolation to avoid port conflicts
- **Resource Cleanup**: Always terminate processes after testing
- **Log Monitoring**: Monitor console output for errors and warnings
- **API Tests**: Verify HTTP response codes and payload structures
- **GUI Tests**: Perform manual testing in browser for all registered models

### Common Test Failures

| Issue | Cause | Resolution |
|-------|-------|------------|
| Model not found | Invalid `--model-path` | Verify model path or Hugging Face ID |
| Port already in use | Leftover processes | Kill existing processes on required ports |
| CUDA out of memory | Insufficient GPU memory | Reduce model size or `--num-gpus` |
| Worker registration fails | Controller not running | Start controller before workers |
| API 404 errors | API server not started | Verify API server is running on port 8000 |

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/LICENSE](FastChat/LICENSE)
- [FastChat/docs/arena.md](FastChat/docs/arena.md)
- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)

</details>



## Purpose and Scope

This page provides guidelines for contributing to the FastChat project, including how to submit code, add support for new models, and participate in the Chatbot Arena evaluation platform. For information about setting up your development environment, see [Development Setup](#10.1). For code quality standards, see [Code Standards](#10.2). For running tests before submitting contributions, see [Testing](#10.3).

## Contribution Types

FastChat accepts several types of contributions:

| Contribution Type | Description | Primary Files Affected |
|------------------|-------------|----------------------|
| **New Model Support** | Add support for new LLM architectures | `fastchat/conversation.py`, `fastchat/model/model_adapter.py`, `fastchat/model/model_registry.py` |
| **Bug Fixes** | Fix issues in serving, training, or evaluation | Various |
| **Feature Enhancements** | Improve existing functionality | Various |
| **Documentation** | Update guides, examples, or API docs | `docs/*.md` |
| **Arena Model Submissions** | Add models to Chatbot Arena | Requires model support + resources |

Sources: [FastChat/docs/model_support.md:1-72](), [FastChat/docs/arena.md:1-10]()

## License

All contributions to FastChat are made under the Apache License 2.0. By submitting a contribution, you agree that your work will be licensed under this license. The project uses the standard Apache 2.0 terms, which allow for:

- Commercial use
- Modification and distribution
- Patent rights grant
- Requirement to preserve copyright and license notices

Contributors retain copyright to their modifications but grant the project an irrevocable license to use, modify, and distribute the work.

Sources: [FastChat/LICENSE:1-202]()

## Contribution Workflow

### High-Level Process

```mermaid
graph TB
    subgraph "Contributor"
        Fork["Fork Repository<br/>github.com/lm-sys/FastChat"]
        Clone["Clone Fork<br/>git clone"]
        Branch["Create Feature Branch<br/>git checkout -b feature-name"]
        Develop["Implement Changes"]
        Test["Run Tests<br/>See Testing Page"]
        Commit["Commit Changes<br/>git commit"]
        Push["Push to Fork<br/>git push origin"]
    end
    
    subgraph "GitHub"
        PR["Create Pull Request<br/>Against main branch"]
        Review["Code Review<br/>By Maintainers"]
        CI["CI Checks<br/>Automated Tests"]
        Decision{"Approved?"}
        Merge["Merge to Main"]
        RequestChanges["Request Changes"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> Review
    PR --> CI
    Review --> Decision
    CI --> Decision
    Decision -->|Yes| Merge
    Decision -->|No| RequestChanges
    RequestChanges --> Develop
```

### Submission Guidelines

1. **Fork the repository** at https://github.com/lm-sys/FastChat
2. **Create a feature branch** from `main` with a descriptive name
3. **Implement your changes** following the project's code standards
4. **Run tests** to ensure nothing breaks (see [Testing](#10.3))
5. **Submit a pull request** with a clear description of the changes
6. **Respond to review feedback** promptly

Sources: [FastChat/docs/model_support.md:8](), [FastChat/docs/arena.md:8]()

## Adding New Model Support

Supporting a new model is the most common type of contribution. This requires implementing two core abstractions: a conversation template and a model adapter.

### Model Support Architecture

```mermaid
graph TB
    subgraph "User Command"
        CLI["python3 -m fastchat.serve.cli<br/>--model MODEL_PATH<br/>--debug (optional)"]
    end
    
    subgraph "FastChat Core Classes"
        Conversation["Conversation Class<br/>fastchat/conversation.py"]
        Registry["conv_templates dict<br/>register_conv_template()"]
        
        BaseAdapter["BaseModelAdapter<br/>fastchat/model/model_adapter.py"]
        AdapterRegistry["model_adapters list<br/>register_model_adapter()"]
    end
    
    subgraph "Implementation Steps"
        Step1["1. Create Conversation Template<br/>Define roles, separators, stops"]
        Step2["2. Register with register_conv_template<br/>Add to conv_templates dict"]
        Step3["3. Create Model Adapter Class<br/>Inherit from BaseModelAdapter"]
        Step4["4. Implement match() method<br/>Pattern matching for model path"]
        Step5["5. Implement load_model() method<br/>Model loading logic"]
        Step6["6. Register with register_model_adapter<br/>Add to model_adapters list"]
        Step7["7. Optional: Update model_registry.py<br/>Add metadata"]
    end
    
    subgraph "Runtime Behavior"
        LoadAdapter["get_model_adapter()<br/>Finds matching adapter"]
        LoadConv["get_conversation_template()<br/>Returns template"]
        ModelWorker["ModelWorker<br/>Uses adapter + template"]
    end
    
    CLI --> LoadAdapter
    LoadAdapter --> AdapterRegistry
    AdapterRegistry --> BaseAdapter
    
    CLI --> LoadConv
    LoadConv --> Registry
    Registry --> Conversation
    
    BaseAdapter --> ModelWorker
    Conversation --> ModelWorker
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
```

### Conversation Templates

A conversation template defines how to format multi-turn dialogues for a specific model. Each template specifies:

- **System message**: Optional system-level instructions
- **Role names**: Names for user and assistant roles (e.g., "USER", "ASSISTANT")
- **Separators**: Tokens between turns (sep, sep2)
- **Stop tokens**: Sequences that indicate end of generation

**Key components** in [fastchat/conversation.py]():

- `Conversation` class: Stores conversation state and formatting rules
- `register_conv_template(name, conv)`: Registers a new template
- `get_conv_template(name)`: Retrieves a registered template
- `conv_templates` dict: Global registry of all templates

**Example workflow:**

```python
# In fastchat/conversation.py, add:
register_conv_template(
    Conversation(
        name="my_model",
        system="System message here",
        roles=("User", "Assistant"),
        messages=[],
        offset=0,
        sep_style=SeparatorStyle.ADD_COLON_TWO,
        sep=" ",
        sep2="</s>",
    )
)
```

Sources: [FastChat/docs/model_support.md:49-72]()

### Model Adapters

A model adapter handles model-specific loading and inference logic. Each adapter:

- **Matches model paths**: Implements `match(model_path)` to identify compatible models
- **Loads models**: Implements `load_model()` to initialize the model and tokenizer
- **Provides metadata**: Returns model type, conversation template, context length

**Key components** in [fastchat/model/model_adapter.py]():

- `BaseModelAdapter` class: Abstract base class for all adapters
- `register_model_adapter(cls)`: Registers a new adapter class
- `get_model_adapter(model_path)`: Returns the first matching adapter
- `model_adapters` list: Global registry of adapter classes

**Example workflow:**

```python
# In fastchat/model/model_adapter.py, add:
class MyModelAdapter(BaseModelAdapter):
    def match(self, model_path: str):
        return "my-model" in model_path.lower()
    
    def load_model(self, model_path: str, from_pretrained_kwargs: dict):
        # Model loading logic
        pass
    
    def get_default_conv_template(self, model_path: str):
        return "my_model"

register_model_adapter(MyModelAdapter)
```

Sources: [FastChat/docs/model_support.md:49-72]()

### Step-by-Step Process

```mermaid
graph LR
    subgraph "Development Workflow"
        Define["Define Conversation<br/>Template"]
        Register1["Call register_conv_template<br/>in conversation.py"]
        
        Create["Create ModelAdapter<br/>Subclass"]
        Implement["Implement Methods:<br/>match, load_model,<br/>get_default_conv_template"]
        Register2["Call register_model_adapter<br/>in model_adapter.py"]
        
        Test["Test with CLI<br/>python3 -m fastchat.serve.cli<br/>--model MODEL_PATH<br/>--debug"]
        
        Verify["Verify:<br/>- Correct prompts<br/>- Model loads<br/>- Inference works"]
        
        Optional["Optional:<br/>Update model_registry.py<br/>Add to supported models list"]
        
        Submit["Submit PR"]
    end
    
    Define --> Register1
    Register1 --> Create
    Create --> Implement
    Implement --> Register2
    Register2 --> Test
    Test --> Verify
    Verify --> Optional
    Optional --> Submit
```

**Detailed steps:**

1. **Add conversation template** at [fastchat/conversation.py]()
   - Use `register_conv_template()` to add your template
   - Follow existing examples like `vicuna_v1.1`, `llama-2`, etc.

2. **Add model adapter** at [fastchat/model/model_adapter.py]()
   - Create a subclass of `BaseModelAdapter`
   - Implement `match()` to identify your model by path pattern
   - Implement `load_model()` with model initialization logic
   - Use `register_model_adapter()` to register your class

3. **Update model registry** (optional) at [fastchat/model/model_registry.py]()
   - Add model metadata like context length, default weights path

4. **Test your implementation:**
   ```bash
   python3 -m fastchat.serve.cli --model [YOUR_MODEL_PATH]
   python3 -m fastchat.serve.cli --model [YOUR_MODEL_PATH] --debug
   ```

5. **Test with other interfaces:**
   - Web UI: `python3 -m fastchat.serve.controller` + worker + gradio server
   - API Server: Test with OpenAI-compatible API endpoints
   - See [Testing](#10.3) for comprehensive testing

6. **Add to supported models list** in [FastChat/docs/model_support.md:3-47]()
   - Add your model name and example command

Sources: [FastChat/docs/model_support.md:49-72]()

## Adding Models to Chatbot Arena

To have a model featured in Chatbot Arena (https://arena.lmsys.org), contributors must:

### Arena Contribution Process

```mermaid
graph TB
    subgraph "Contributor Workflow"
        Impl["Implement Model Support<br/>Follow model support steps"]
        PR["Submit Pull Request<br/>With model adapter + template"]
        Review["Code Review<br/>By maintainers"]
        Merge["PR Merged"]
    end
    
    subgraph "LMSYS Team Process"
        Request["Request Arena Inclusion<br/>In PR or issue"]
        Evaluation["Evaluation by Team:<br/>- Popularity<br/>- Quality<br/>- Diversity<br/>- Resource availability"]
        Decision{"Resources<br/>Available?"}
        Schedule["Schedule Compute Resources<br/>Deploy to arena"]
        Decline["Decline (Limited Resources)<br/>Model still usable via FastChat"]
    end
    
    subgraph "Arena Deployment"
        Worker["Model Worker Running<br/>In Arena Infrastructure"]
        Arena["Appears in Arena UI<br/>Anonymous battles"]
        Leaderboard["Included in ELO Rankings<br/>Based on votes"]
    end
    
    Impl --> PR
    PR --> Review
    Review --> Merge
    Merge --> Request
    
    Request --> Evaluation
    Evaluation --> Decision
    Decision -->|Yes| Schedule
    Decision -->|No| Decline
    
    Schedule --> Worker
    Worker --> Arena
    Arena --> Leaderboard
```

**Requirements:**

1. **Code contribution**: Submit PR with model support (as described above)
2. **Model quality**: The model should be well-trained and produce reasonable outputs
3. **Resource availability**: LMSYS team has limited GPU resources
4. **Selection criteria** include:
   - Model popularity and community interest
   - Model quality and performance
   - Diversity of model architectures in the arena
   - Compute resource requirements

**Important notes:**

- Not all supported models can be hosted in the Arena due to resource constraints
- Even if not selected for Arena, your model support contribution is valuable for the FastChat community
- Users can self-host any supported model using FastChat's serving infrastructure

Sources: [FastChat/docs/arena.md:1-10]()

## Code File Locations

This table shows where to make changes for different contribution types:

| Contribution Type | Primary Files | Key Functions/Classes |
|------------------|---------------|---------------------|
| **Conversation Template** | `fastchat/conversation.py` | `register_conv_template()`, `Conversation` class |
| **Model Adapter** | `fastchat/model/model_adapter.py` | `register_model_adapter()`, `BaseModelAdapter`, `get_model_adapter()` |
| **Model Metadata** | `fastchat/model/model_registry.py` | Model registry entries |
| **Documentation** | `docs/model_support.md` | Supported models list |
| **Arena Instructions** | `docs/arena.md` | Arena contribution guide |
| **CLI Interface** | `fastchat/serve/cli.py` | CLI entry point for testing |
| **Model Workers** | `fastchat/serve/model_worker.py` | `ModelWorker` class |
| **Controller** | `fastchat/serve/controller.py` | Worker registration logic |
| **API Server** | `fastchat/serve/openai_api_server.py` | OpenAI-compatible endpoints |

Sources: [FastChat/docs/model_support.md:67-69]()

## Testing Your Contribution

Before submitting a pull request, thoroughly test your changes:

1. **CLI testing**: Verify the model works with the command-line interface
   ```bash
   python3 -m fastchat.serve.cli --model [MODEL_PATH] --debug
   ```

2. **Web UI testing**: Test with the Gradio interface
   - Start controller, model worker, and web server
   - Interact through browser

3. **API testing**: Verify OpenAI-compatible API endpoints work
   - Test `/v1/chat/completions` and other relevant endpoints

4. **Multi-feature testing**: Ensure compatibility with:
   - Standard workers
   - vLLM workers (if applicable)
   - Multi-model workers (if applicable)
   - Quantized versions (GPTQ, AWQ if applicable)

For detailed testing procedures, see [Testing](#10.3).

Sources: [FastChat/docs/model_support.md:71-72]()

## Pull Request Best Practices

When submitting your contribution:

1. **Clear description**: Explain what your PR does and why
2. **Reference issues**: Link to related GitHub issues if applicable
3. **Test evidence**: Include test outputs or screenshots demonstrating functionality
4. **Small, focused changes**: Keep PRs focused on a single feature or fix
5. **Follow code standards**: Adhere to the project's style guide (see [Code Standards](#10.2))
6. **Respond promptly**: Address reviewer feedback in a timely manner
7. **Update documentation**: Include doc updates if your change affects user-facing behavior

## Community Resources

- **GitHub Issues**: Report bugs or discuss features at https://github.com/lm-sys/FastChat/issues
- **GitHub Discussions**: Ask questions and share ideas
- **Pull Requests**: Browse existing PRs to understand contribution patterns
- **Model Support Documentation**: Reference guide at [docs/model_support.md]()
- **Arena Documentation**: Reference guide at [docs/arena.md]()

Sources: [FastChat/docs/model_support.md:1-72](), [FastChat/docs/arena.md:1-10]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/awq.md](FastChat/docs/awq.md)
- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)
- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



This document provides a comprehensive guide to diagnosing and resolving common issues in FastChat. It covers general troubleshooting approaches, diagnostic procedures, and quick fixes for frequently encountered problems.

For detailed information about specific issue categories, see:
- [Model Loading Issues](#11.1) - Tokenizer errors, weight compatibility, memory issues
- [API and Integration Issues](#11.2) - OpenAI API compatibility, LangChain integration problems
- [Performance Issues](#11.3) - OOM errors, slow inference, optimization strategies

## General Troubleshooting Approach

When encountering issues with FastChat, follow this systematic diagnostic process:

### 1. Identify the Component

FastChat consists of several independent components that communicate via HTTP/RPC. Issues typically originate in one of these components:

| Component | Module Path | Default Port | Common Issues |
|-----------|------------|--------------|---------------|
| Controller | `fastchat.serve.controller` | 21001 | Worker registration failures, routing errors |
| Model Worker | `fastchat.serve.model_worker` | 21002 | Model loading errors, OOM, inference failures |
| vLLM Worker | `fastchat.serve.vllm_worker` | 21002 | Installation issues, quantization errors |
| OpenAI API Server | `fastchat.serve.openai_api_server` | 8000 | Compatibility issues, request formatting |
| Gradio Web Server | `fastchat.serve.gradio_web_server` | 7860 | UI rendering, connection failures |
| CLI | `fastchat.serve.cli` | N/A | Model path errors, tokenizer issues |

### 2. Check Version Compatibility

Version mismatches are a common source of errors:

```bash
# Check FastChat version
python -m fastchat.serve.cli --version

# Verify transformers compatibility
pip show transformers

# Check CUDA/PyTorch compatibility
python -c "import torch; print(torch.cuda.is_available()); print(torch.version.cuda)"
```

**Compatibility Requirements:**
- Vicuna v1.1+ requires `transformers>=4.28.0` and `fschat>=0.2.0`
- Vicuna v1.5 requires `fschat>=0.2.21`
- GPTQ requires specific branch: `fastest-inference-4bit` (Linux) or `old-cuda` (Windows)
- AWQ requires Python 3.10+ and specific CUDA kernel installation

Sources: [FastChat/docs/vicuna_weights_version.md:58-59](), [FastChat/docs/gptq.md:5-6](), [FastChat/docs/awq.md:9-10]()

### 3. Enable Verbose Logging

Most FastChat components support debug logging:

```bash
# Enable debug logging for model worker
python -m fastchat.serve.model_worker \
    --model-path /path/to/model \
    --log-level debug

# Check controller logs
python -m fastchat.serve.controller --log-level debug
```

## Diagnostic Flow Diagram

```mermaid
flowchart TD
    Error["Error Encountered"]
    
    Error --> Identify{"Identify Component"}
    
    Identify -->|"Model loading fails"| ModelWorker["Model Worker Issue"]
    Identify -->|"API request fails"| APIServer["OpenAI API Server Issue"]
    Identify -->|"Worker not registered"| Controller["Controller Issue"]
    Identify -->|"Integration error"| Integration["External Integration Issue"]
    
    ModelWorker --> CheckModel{"Check Model"}
    CheckModel -->|"Tokenizer error"| TokenizerFix["Fix: fastchat/model/model_adapter.py<br/>Verify special_tokens_map.json"]
    CheckModel -->|"OOM error"| OOMFix["Fix: Reduce batch size<br/>Use quantization (GPTQ/AWQ)<br/>See page 11.3"]
    CheckModel -->|"Weight incompatibility"| WeightFix["Fix: Verify transformers version<br/>Redo weight conversion<br/>See page 11.1"]
    
    APIServer --> CheckAPI{"Check API"}
    CheckAPI -->|"OpenAI SDK error"| SDKFix["Fix: Set OPENAI_API_BASE<br/>Set OPENAI_API_KEY=EMPTY<br/>See page 11.2"]
    CheckAPI -->|"LangChain error"| LangChainFix["Fix: Export environment vars<br/>fastchat.serve.openai_api_server<br/>See page 9.1"]
    
    Controller --> CheckReg{"Check Registration"}
    CheckReg -->|"Worker not visible"| RegFix["Fix: Verify controller URL<br/>Check network connectivity<br/>Restart worker"]
    
    Integration --> CheckEnv{"Check Environment"}
    CheckEnv -->|"Embedding OOM"| EmbedFix["Fix: Export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1"]
    CheckEnv -->|"Quantization error"| QuantFix["Fix: Install GPTQ/AWQ kernels<br/>Verify CUDA version<br/>See page 4.4"]
    
    style Error fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModelWorker fill:#f9f9f9,stroke:#333,stroke-width:2px
    style APIServer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Controller fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Integration fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagnostic Flow for FastChat Issues**

This diagram maps common error symptoms to their likely components and resolution paths. Each terminal node references the specific code module or configuration that needs attention.

Sources: [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Component Communication Architecture

Understanding how components communicate helps isolate network and registration issues:

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["fastchat.serve.cli<br/>Direct model interaction"]
        WebUI["fastchat.serve.gradio_web_server<br/>Port: 7860"]
        APIClient["External API Clients<br/>openai-python SDK"]
    end
    
    subgraph "Service Layer"
        Controller["fastchat.serve.controller<br/>Port: 21001<br/>Worker Registry"]
        APIServer["fastchat.serve.openai_api_server<br/>Port: 8000<br/>RESTful API"]
    end
    
    subgraph "Worker Layer"
        StandardWorker["fastchat.serve.model_worker<br/>Port: 21002<br/>Standard inference"]
        VLLMWorker["fastchat.serve.vllm_worker<br/>Port: 21002<br/>vLLM engine"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>Port: 21002<br/>PEFT models"]
    end
    
    subgraph "Model Layer"
        ModelAdapter["fastchat.model.model_adapter<br/>Model loading & inference"]
        Tokenizer["transformers.AutoTokenizer<br/>special_tokens_map.json<br/>tokenizer_config.json"]
        Weights["Model Weights<br/>FP16/GPTQ/AWQ"]
    end
    
    CLI -.->|"Direct load"| ModelAdapter
    WebUI -->|"HTTP to :21001"| Controller
    APIClient -->|"HTTP to :8000"| APIServer
    APIServer -->|"HTTP to :21001"| Controller
    
    Controller -->|"RPC"| StandardWorker
    Controller -->|"RPC"| VLLMWorker
    Controller -->|"RPC"| MultiWorker
    
    StandardWorker -->|"Registers at startup"| Controller
    VLLMWorker -->|"Registers at startup"| Controller
    MultiWorker -->|"Registers at startup"| Controller
    
    StandardWorker --> ModelAdapter
    VLLMWorker --> ModelAdapter
    MultiWorker --> ModelAdapter
    
    ModelAdapter --> Tokenizer
    ModelAdapter --> Weights
    
    ErrorBox1["Common Error Point 1:<br/>Worker registration fails<br/>Check: controller URL, network"]
    ErrorBox2["Common Error Point 2:<br/>Tokenizer errors<br/>Check: special_tokens_map.json"]
    ErrorBox3["Common Error Point 3:<br/>OOM during model load<br/>Check: GPU memory, quantization"]
    ErrorBox4["Common Error Point 4:<br/>API incompatibility<br/>Check: OPENAI_API_BASE env var"]
    
    Controller -.->|"Troubleshoot"| ErrorBox1
    Tokenizer -.->|"Troubleshoot"| ErrorBox2
    Weights -.->|"Troubleshoot"| ErrorBox3
    APIServer -.->|"Troubleshoot"| ErrorBox4
    
    style ErrorBox1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ErrorBox4 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**FastChat Component Communication and Error Points**

This diagram shows the full communication path from clients to models, highlighting the four most common error points with their associated code entities. Use this to trace where requests fail in your setup.

Sources: [FastChat/docs/langchain_integration.md:10-29](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Quick Reference: Common Error Patterns

### Environment Variable Issues

FastChat relies on several environment variables for configuration:

| Variable | Purpose | Common Issue | Fix |
|----------|---------|--------------|-----|
| `OPENAI_API_BASE` | API endpoint URL | Not set, causing SDK to hit OpenAI | `export OPENAI_API_BASE=http://localhost:8000/v1` |
| `OPENAI_API_KEY` | API authentication | Using real key instead of placeholder | `export OPENAI_API_KEY=EMPTY` |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Embedding batch size | OOM during embedding generation | `export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1` |
| `CUDA_VISIBLE_DEVICES` | GPU selection | Wrong GPU or multi-GPU issues | `export CUDA_VISIBLE_DEVICES=0` |

Sources: [FastChat/docs/langchain_integration.md:31-53]()

### Command-Line Flag Issues

Common mistakes with command-line arguments:

| Component | Flag | Common Error | Correct Usage |
|-----------|------|--------------|---------------|
| Model Worker | `--model-path` | Invalid path or missing model | Use full path or HF repo name: `lmsys/vicuna-7b-v1.5` |
| GPTQ Worker | `--gptq-wbits`, `--gptq-groupsize` | Missing quantization flags | Both required: `--gptq-wbits 4 --gptq-groupsize 128` |
| AWQ Worker | `--awq-wbits`, `--awq-groupsize` | Missing quantization flags | Both required: `--awq-wbits 4 --awq-groupsize 128` |
| vLLM Worker | `--worker-class` | Not specified for vLLM | `python -m fastchat.serve.vllm_worker` (not model_worker) |

Sources: [FastChat/docs/gptq.md:22-28](), [FastChat/docs/awq.md:32-36]()

### File Location Issues

Critical files that must be present in model directories:

| File | Required For | Location | Troubleshooting |
|------|--------------|----------|-----------------|
| `special_tokens_map.json` | Tokenization | Model root directory | Copy from [HF repo](https://huggingface.co/lmsys/vicuna-13b-delta-v0/blob/main/special_tokens_map.json) if missing |
| `tokenizer_config.json` | Tokenization | Model root directory | Copy from [HF repo](https://huggingface.co/lmsys/vicuna-13b-delta-v0/tree/main) if missing |
| `config.json` | Model loading | Model root directory | Generated by transformers; redo conversion if missing |
| `*.safetensors` or `*.bin` | Model weights | Model root directory | Ensure weights are downloaded completely |

Sources: [FastChat/docs/vicuna_weights_version.md:90-97]()

## System Health Checks

Use these commands to verify your FastChat installation is healthy:

### 1. Check Controller Health

```bash
# Start controller
python -m fastchat.serve.controller

# In another terminal, check if controller is responding
curl http://localhost:21001/test_connection

# List registered workers
curl http://localhost:21001/list_models
```

### 2. Verify Worker Registration

```bash
# Start a worker
python -m fastchat.serve.model_worker \
    --model-path lmsys/vicuna-7b-v1.5 \
    --controller-address http://localhost:21001

# Check controller logs for registration message
# Should see: "Register a new worker: http://localhost:21002"
```

### 3. Test API Server Connectivity

```bash
# Start API server
python -m fastchat.serve.openai_api_server \
    --host localhost \
    --port 8000

# Test chat completion endpoint
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "vicuna-7b-v1.5",
        "messages": [{"role": "user", "content": "Hello"}]
    }'
```

Sources: [FastChat/docs/langchain_integration.md:10-29]()

## Installation-Specific Issues

### GPTQ Setup Issues

The GPTQ installation requires specific branches and CUDA compilation:

```bash
# Verify correct branch is checked out
cd repositories/GPTQ-for-LLaMa
git branch
# Should show: * fastest-inference-4bit (Linux)
# or: * old-cuda (Windows)

# Verify CUDA kernel installation
python -c "import quant_cuda"
# If ImportError, reinstall kernels:
python setup_cuda.py install
```

**Common GPTQ Errors:**
- `ModuleNotFoundError: No module named 'quant_cuda'` → CUDA kernels not installed
- Wrong branch → Performance degradation or compatibility issues
- Missing `texttable` package → Install with `pip install texttable`

Sources: [FastChat/docs/gptq.md:8-20]()

### AWQ Setup Issues

AWQ requires Python 3.10+ and proper kernel compilation:

```bash
# Verify Python version
python --version
# Should be 3.10 or higher

# Verify AWQ package installation
python -c "import awq"

# Verify CUDA kernels
cd repositories/llm-awq/awq/kernels
python setup.py install

# Test AWQ inference
python -c "from awq import AutoAWQForCausalLM; print('AWQ OK')"
```

**Common AWQ Errors:**
- Python version < 3.10 → AWQ requires Python 3.10+
- CUDA kernel compilation fails → Check CUDA toolkit version
- Missing git-lfs → Install with `apt-get install git-lfs` or `brew install git-lfs`

Sources: [FastChat/docs/awq.md:5-21]()

## Error Code Reference

### HTTP Status Codes from API Server

| Status Code | Meaning | Common Cause | Solution |
|-------------|---------|--------------|----------|
| 400 | Bad Request | Invalid request format | Check JSON formatting, required fields |
| 404 | Not Found | Model not registered | Verify worker is running and registered |
| 500 | Internal Server Error | Model inference failure | Check worker logs for OOM or CUDA errors |
| 50002 | Custom: Network Error | OOM during inference | Reduce batch size, use quantization (see [#11.3](#11.3)) |

### Common Python Exceptions

| Exception | Module | Common Cause | Solution |
|-----------|--------|--------------|----------|
| `OSError: Unable to load weights` | `transformers` | Missing or corrupt weight files | Re-download model weights |
| `RuntimeError: CUDA out of memory` | `torch` | GPU memory exhausted | See [Performance Issues](#11.3) |
| `ValueError: Tokenizer class not found` | `transformers` | Missing tokenizer files | Copy `special_tokens_map.json` and `tokenizer_config.json` |
| `ConnectionError` | `requests` | Controller not reachable | Verify controller is running on correct port |
| `ImportError: No module named 'quant_cuda'` | `fastchat` | GPTQ kernels not compiled | Run `python setup_cuda.py install` in GPTQ directory |

Sources: [FastChat/docs/langchain_integration.md:49-51](), [FastChat/docs/vicuna_weights_version.md:90-97]()

## Debugging Workflow

Follow this workflow when troubleshooting complex issues:

1. **Isolate the component**: Test each component independently
   ```bash
   # Test CLI directly (bypasses controller/API server)
   python -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
   ```

2. **Verify model loading**: Ensure the model loads without serving infrastructure
   ```python
   from fastchat.model.model_adapter import load_model
   model, tokenizer = load_model("/path/to/model")
   print("Model loaded successfully")
   ```

3. **Test worker registration**: Start controller and worker, verify connection
   ```bash
   # Terminal 1
   python -m fastchat.serve.controller --log-level debug
   
   # Terminal 2
   python -m fastchat.serve.model_worker \
       --model-path lmsys/vicuna-7b-v1.5 \
       --log-level debug
   ```

4. **Validate API endpoint**: Test the API server separately
   ```bash
   # Terminal 3
   python -m fastchat.serve.openai_api_server \
       --host localhost \
       --port 8000 \
       --log-level debug
   ```

5. **Check logs systematically**: Each component logs to stdout; search for:
   - `ERROR` messages
   - `CUDA out of memory`
   - `Connection refused`
   - `Model not found`
   - `Tokenizer` related errors

## Getting Help

When reporting issues:

1. **Provide version information**:
   ```bash
   pip show fschat transformers torch
   python -c "import torch; print(torch.version.cuda)"
   ```

2. **Include exact error messages**: Copy the full stack trace

3. **Specify your setup**:
   - Model name and version
   - Hardware (GPU model, VRAM, RAM)
   - Quantization method (if applicable)
   - Worker type (standard/vLLM/multi-model)

4. **Share command used**: Include the exact command that caused the error

5. **Check existing issues**: Search the [GitHub issues](https://github.com/lm-sys/FastChat/issues) for similar problems

## Next Steps

For detailed troubleshooting of specific categories:
- **Model loading problems** → See [Model Loading Issues](#11.1)
- **API integration failures** → See [API and Integration Issues](#11.2)
- **Performance and memory issues** → See [Performance Issues](#11.3)

For proactive optimization, see [Production Best Practices](#7.3) for deployment guidelines.

Sources: [FastChat/docs/langchain_integration.md](), [FastChat/docs/gptq.md](), [FastChat/docs/awq.md](), [FastChat/docs/vicuna_weights_version.md]()

---

# Page: Model Loading Issues

# Model Loading Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/model_support.md](FastChat/docs/model_support.md)
- [FastChat/docs/vicuna_weights_version.md](FastChat/docs/vicuna_weights_version.md)

</details>



## Purpose and Scope

This page documents common issues encountered when loading models in FastChat, including tokenizer errors, weight compatibility problems, and memory limitations. For issues related to API compatibility or LangChain integration, see [API and Integration Issues](#11.2). For runtime performance and inference optimization issues, see [Performance Issues](#11.3).

## Common Issues Overview

The following table categorizes the most frequently encountered model loading issues:

| Issue Category | Symptoms | Root Cause |
|----------------|----------|------------|
| Tokenizer Errors | `KeyError`, missing special tokens, incorrect token IDs | Missing `special_tokens_map.json`, incompatible `transformers` version |
| Weight Compatibility | Model fails to load, dimension mismatch, `safetensors` errors | Version mismatch between FastChat and model weights, delta weights not applied |
| Memory Issues | `torch.cuda.OutOfMemoryError`, system crashes, slow loading | Insufficient GPU/CPU RAM, attempting to load model without quantization |
| Model Recognition | `Model not found`, no adapter available | Model path not in registry, adapter not registered |
| PEFT/LoRA Issues | Base model not found, adapter loading fails | Incorrect path structure, missing base model weights |

---

## Tokenizer Errors

### Missing `special_tokens_map.json`

**Symptom**: Model loads but generates incorrect output, or raises `KeyError` when accessing special tokens.

**Root Cause**: The tokenizer configuration files are missing or incomplete after weight conversion. This is particularly common with Vicuna v0 and v1.1 models that were converted from LLaMA base models.

**Solution**:

1. Verify that `special_tokens_map.json` exists in your model directory:
   ```bash
   ls -la /path/to/model/special_tokens_map.json
   ```

2. If missing, copy the file from the official Vicuna weights:
   ```bash
   wget https://huggingface.co/lmsys/vicuna-13b-delta-v0/raw/main/special_tokens_map.json \
     -O /path/to/model/special_tokens_map.json
   wget https://huggingface.co/lmsys/vicuna-13b-delta-v0/raw/main/tokenizer_config.json \
     -O /path/to/model/tokenizer_config.json
   ```

3. The `special_tokens_map.json` should contain:
   ```json
   {
     "bos_token": "<s>",
     "eos_token": "</s>",
     "unk_token": "<unk>"
   }
   ```

**Diagram: Tokenizer File Dependencies**

```mermaid
graph TB
    ModelPath["Model Directory<br/>/path/to/vicuna-7b-v1.5"]
    
    ConfigFiles["Configuration Files"]
    WeightFiles["Weight Files"]
    TokenizerFiles["Tokenizer Files"]
    
    Config["config.json<br/>(model architecture)"]
    PyTorch["pytorch_model.bin<br/>or model.safetensors"]
    Tokenizer["tokenizer.model<br/>(sentencepiece)"]
    TokenizerConfig["tokenizer_config.json<br/>(HF tokenizer settings)"]
    SpecialTokens["special_tokens_map.json<br/>(BOS, EOS, UNK tokens)"]
    
    LoadAttempt["fastchat.serve.cli<br/>--model-path"]
    Adapter["BaseModelAdapter.load_model()"]
    TokenizerLoad["AutoTokenizer.from_pretrained()"]
    
    ModelPath --> ConfigFiles
    ModelPath --> WeightFiles
    ModelPath --> TokenizerFiles
    
    ConfigFiles --> Config
    WeightFiles --> PyTorch
    TokenizerFiles --> Tokenizer
    TokenizerFiles --> TokenizerConfig
    TokenizerFiles --> SpecialTokens
    
    LoadAttempt --> Adapter
    Adapter --> TokenizerLoad
    
    TokenizerLoad -.->|requires| Tokenizer
    TokenizerLoad -.->|requires| TokenizerConfig
    TokenizerLoad -.->|requires| SpecialTokens
    
    SpecialTokens -.->|missing causes| Error["KeyError or<br/>incorrect generation"]
    
    style SpecialTokens stroke:#333,stroke-width:3px
    style Error stroke:#333,stroke-width:2px
```

**Sources**: [FastChat/docs/vicuna_weights_version.md:90-98]()

---

### Wrong Transformers Version

**Symptom**: `ImportError`, `AttributeError`, or model fails to load with version-related errors.

**Root Cause**: FastChat and Vicuna models require specific versions of the `transformers` library. Vicuna v1.1 and later require `transformers>=4.28.0` and `fschat>=0.2.0`.

**Version Compatibility Matrix**:

| Vicuna Version | FastChat Version | Transformers Version | Base Model |
|----------------|------------------|---------------------|------------|
| v1.5 | `>=0.2.21` | `>=4.28.0` | Llama 2 |
| v1.3 | `>=0.2.1` | `>=4.28.0` | Llama 1 |
| v1.1 | `>=0.2.1` | `>=4.28.0` | Llama 1 |
| v0 | `<=0.1.10` | Any | Llama 1 |

**Solution**:

1. Check your installed versions:
   ```bash
   pip show transformers fastchat
   ```

2. Upgrade to compatible versions:
   ```bash
   pip install --upgrade "transformers>=4.28.0" "fschat>=0.2.21"
   ```

3. If using a specific Vicuna version, install the exact FastChat version:
   ```bash
   pip install "fschat==0.2.21"  # For Vicuna v1.5
   ```

**Sources**: [FastChat/docs/vicuna_weights_version.md:4-8](), [FastChat/docs/vicuna_weights_version.md:58-59]()

---

### Tokenizer Initialization Errors

**Symptom**: `ValueError: Tokenizer class LlamaTokenizer does not exist` or similar errors during model loading.

**Root Cause**: The tokenizer class cannot be found, often due to incorrect model conversion or missing dependencies.

**Diagnostic Steps**:

1. Test tokenizer loading directly:
   ```python
   from transformers import AutoTokenizer
   tokenizer = AutoTokenizer.from_pretrained("/path/to/model")
   print(tokenizer.special_tokens_map)
   ```

2. Check if the model was converted correctly:
   ```bash
   ls -la /path/to/model/*.json
   # Should see: config.json, tokenizer_config.json, special_tokens_map.json
   ```

3. Re-convert the base model if necessary (for Vicuna v0):
   ```bash
   python3 -m fastchat.model.apply_delta \
       --base-model-path /path/to/llama-7b \
       --target-model-path /path/to/output/vicuna-7b \
       --delta-path lmsys/vicuna-7b-delta-v1.1
   ```

**Sources**: [FastChat/docs/vicuna_weights_version.md:90-97]()

---

## Weight Compatibility Issues

### Delta Weights Not Applied

**Symptom**: Model fails to load or generates nonsensical output when using Vicuna v0 weights.

**Root Cause**: Vicuna v0 weights are released as delta weights (difference from LLaMA base model) to comply with LLaMA licensing. These must be combined with the base LLaMA weights.

**Diagram: Delta Weight Application Process**

```mermaid
graph LR
    LLaMABase["LLaMA Base Weights<br/>llama-7b<br/>(Hugging Face format)"]
    DeltaWeights["Vicuna Delta Weights<br/>lmsys/vicuna-7b-delta-v0<br/>(from Hugging Face)"]
    
    ApplyDelta["fastchat.model.apply_delta<br/>--base-model-path<br/>--delta-path<br/>--target-model-path"]
    
    Output["Vicuna Full Weights<br/>vicuna-7b-v0<br/>(merged weights)"]
    
    CLI["fastchat.serve.cli<br/>--model-path vicuna-7b-v0"]
    
    LLaMABase --> ApplyDelta
    DeltaWeights --> ApplyDelta
    ApplyDelta --> Output
    Output --> CLI
    
    Note["⚠️ Not needed for v1.1+<br/>Merged weights provided"]
    
    style Note stroke:#333,stroke-width:2px
```

**Solution for v0 Weights**:

```bash
# For Vicuna-7B (requires ~30GB CPU RAM)
python3 -m fastchat.model.apply_delta \
    --base-model-path /path/to/llama-7b \
    --target-model-path /path/to/output/vicuna-7b \
    --delta-path lmsys/vicuna-7b-delta-v1.1

# For Vicuna-13B (requires ~60GB CPU RAM)
python3 -m fastchat.model.apply_delta \
    --base-model-path /path/to/llama-13b \
    --target-model-path /path/to/output/vicuna-13b \
    --delta-path lmsys/vicuna-13b-delta-v1.1
```

**Note**: Vicuna v1.1, v1.3, and v1.5 provide merged weights directly and do not require delta weight application.

**Sources**: [FastChat/docs/vicuna_weights_version.md:49-81]()

---

### Version Mismatch Between FastChat and Weights

**Symptom**: Model loads but uses incorrect prompt template, or conversation formatting is wrong.

**Root Cause**: Different Vicuna weight versions have different prompt templates and separator tokens. Using the wrong FastChat version can result in incorrect prompts being sent to the model.

**Key Differences by Version**:

| Version | Separator | FastChat Version | Prompt System Message |
|---------|-----------|------------------|----------------------|
| v0 | `###` | `<=0.1.10` | "curious human" |
| v1.1+ | `</s>` (EOS token) | `>=0.2.1` | "curious user" |

**Example of v1.1+ Prompt Template**:
```
A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the user's questions.

USER: Hello!
ASSISTANT: Hello!</s>
USER: How are you?
ASSISTANT: I am good.</s>
```

**Example of v0 Prompt Template**:
```
A chat between a curious human and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the human's questions.

### Human: Hello!
### Assistant: Hello!
### Human: How are you?
### Assistant: I am good.
```

**Solution**:

1. Check your model version:
   ```bash
   # Look for version in model name or path
   ls /path/to/vicuna*
   ```

2. Install matching FastChat version:
   ```bash
   pip install "fschat==0.2.21"  # For v1.5
   pip install "fschat==0.2.1"   # For v1.3, v1.1
   pip install "fschat==0.1.10"  # For v0
   ```

3. Test with debug flag to verify prompt format:
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --debug
   ```

**Sources**: [FastChat/docs/vicuna_weights_version.md:23-47]()

---

## Memory Issues During Loading

### Out of Memory (OOM) Errors

**Symptom**: `torch.cuda.OutOfMemoryError` or system hangs during model loading.

**Root Cause**: Model weights exceed available GPU VRAM. Common memory requirements:

| Model Size | FP16 Memory | 8-bit Memory | 4-bit Memory |
|------------|-------------|--------------|--------------|
| 7B | ~14 GB | ~7 GB | ~4 GB |
| 13B | ~26 GB | ~13 GB | ~7 GB |
| 33B | ~66 GB | ~33 GB | ~17 GB |

**Diagram: Memory Optimization Strategies**

```mermaid
graph TB
    ModelLoad["Model Loading Attempt<br/>python3 -m fastchat.serve.cli"]
    
    CheckVRAM["Check Available VRAM<br/>nvidia-smi"]
    
    Decision{"VRAM Sufficient?"}
    
    FullPrecision["Load Full Precision<br/>--model-path MODEL"]
    
    Use8bit["8-bit Quantization<br/>--load-8bit"]
    
    Use4bit["4-bit Quantization<br/>GPTQ or AWQ"]
    
    CPUOffload["CPU Offloading<br/>--device cpu"]
    
    MultiGPU["Multi-GPU Loading<br/>--num-gpus N"]
    
    ModelLoad --> CheckVRAM
    CheckVRAM --> Decision
    
    Decision -->|Yes: 2x model size| FullPrecision
    Decision -->|Borderline| Use8bit
    Decision -->|No| Use4bit
    
    Use4bit --> GPTQ["GPTQ Worker<br/>AutoGPTQForCausalLM"]
    Use4bit --> AWQ["AWQ Worker<br/>--model-path MODEL-AWQ"]
    
    Decision -->|Very Limited| CPUOffload
    Decision -->|Multiple GPUs| MultiGPU
    
    style Decision stroke:#333,stroke-width:3px
```

**Solutions**:

1. **Use 8-bit quantization** (reduces memory by ~50%):
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit
   ```

2. **Use 4-bit quantization** (reduces memory by ~75%):
   ```bash
   # GPTQ
   python3 -m fastchat.serve.cli --model-path TheBloke/vicuna-7B-v1.5-GPTQ
   
   # AWQ
   python3 -m fastchat.serve.cli --model-path TheBloke/vicuna-7B-v1.5-AWQ
   ```
   See [GPTQ 4-bit Quantization](#4.4.1) and [AWQ 4-bit Quantization](#4.4.2) for detailed guides.

3. **Use CPU offloading** (slower but no VRAM limit):
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device cpu
   ```

4. **Use multiple GPUs**:
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-13b-v1.5 --num-gpus 2
   ```

**Sources**: [FastChat/docs/model_support.md:1-72]()

---

### Low CPU Memory During Weight Conversion

**Symptom**: System crashes or swaps excessively during delta weight application for Vicuna v0.

**Root Cause**: The `apply_delta` script loads entire model into CPU RAM. Vicuna-7B requires ~30GB RAM, Vicuna-13B requires ~60GB RAM.

**Solutions**:

1. **Use `--low-cpu-mem` flag** (splits files, uses disk storage):
   ```bash
   python3 -m fastchat.model.apply_delta \
       --base-model-path /path/to/llama-7b \
       --target-model-path /path/to/output/vicuna-7b \
       --delta-path lmsys/vicuna-7b-delta-v1.1 \
       --low-cpu-mem
   ```
   This keeps peak memory below 16GB by splitting large weight files and using disk as temporary storage.

2. **Create swap space**:
   ```bash
   # Create 64GB swap file
   sudo fallocate -l 64G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

3. **Use pre-merged weights** (recommended):
   Download Vicuna v1.1+ which provides merged weights directly:
   ```bash
   # No conversion needed
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
   ```

**Sources**: [FastChat/docs/vicuna_weights_version.md:83-86]()

---

## Model Recognition Issues

### Model Adapter Not Found

**Symptom**: Error message like `"Cannot find a valid model adapter for [model_path]"` or model defaults to base completion mode instead of chat mode.

**Root Cause**: FastChat uses model adapters (registered in [fastchat/model/model_adapter.py]()) to handle model-specific loading and configuration. If a model is not recognized, the system cannot load it properly.

**Diagram: Model Adapter Resolution**

```mermaid
graph TB
    ModelPath["Model Path<br/>--model-path MODEL"]
    
    GetAdapter["get_model_adapter()<br/>fastchat/model/model_adapter.py"]
    
    CheckPath{"Check Model Path<br/>against patterns"}
    
    VicunaAdapter["VicunaAdapter<br/>matches 'vicuna'"]
    LlamaAdapter["LlamaAdapter<br/>matches 'llama'"]
    T5Adapter["T5Adapter<br/>matches 't5'"]
    CustomAdapter["Custom Registered Adapter"]
    DefaultAdapter["BaseModelAdapter<br/>(fallback)"]
    
    ConvTemplate["Get Conversation Template<br/>get_conv_template()"]
    
    VicunaConv["conv_vicuna_v1<br/>'USER:' / 'ASSISTANT:'"]
    LlamaConv["conv_llama_2<br/>'[INST]' / '[/INST]'"]
    
    ModelPath --> GetAdapter
    GetAdapter --> CheckPath
    
    CheckPath -->|"'vicuna' in path"| VicunaAdapter
    CheckPath -->|"'llama-2' in path"| LlamaAdapter
    CheckPath -->|"'t5' in path"| T5Adapter
    CheckPath -->|"custom pattern"| CustomAdapter
    CheckPath -->|"no match"| DefaultAdapter
    
    VicunaAdapter --> ConvTemplate
    ConvTemplate --> VicunaConv
    
    LlamaAdapter --> ConvTemplate
    ConvTemplate --> LlamaConv
    
    style CheckPath stroke:#333,stroke-width:3px
    style DefaultAdapter stroke:#333,stroke-width:2px
```

**Solution**:

1. **Check if model is in supported list**:
   See [Supported Models List](#4.1) for the complete list of 50+ supported models.

2. **Verify model path matches expected patterns**:
   ```bash
   # These patterns are recognized automatically
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5  # ✓ matches 'vicuna'
   python3 -m fastchat.serve.cli --model-path meta-llama/Llama-2-7b-chat-hf  # ✓ matches 'llama-2'
   python3 -m fastchat.serve.cli --model-path my-custom-model  # ✗ no match
   ```

3. **Add custom model support**:
   To add support for a new model, you need to:
   - Register a conversation template in [fastchat/conversation.py]()
   - Register a model adapter in [fastchat/model/model_adapter.py]()
   
   See [Adding New Model Support](#4.3) for detailed instructions.

4. **Use explicit model name override** (if adapter exists but path doesn't match):
   ```bash
   python3 -m fastchat.serve.cli \
       --model-path /path/to/custom-vicuna \
       --model-name vicuna-7b-v1.5
   ```

**Sources**: [FastChat/docs/model_support.md:49-72]()

---

### Conversation Template Not Registered

**Symptom**: Model loads but generates responses with incorrect formatting, or throws `KeyError` when accessing conversation template.

**Root Cause**: Each model requires a registered conversation template that defines the prompt format (system message, user prefix, assistant prefix, separators).

**Solution**:

1. **Check available templates**:
   ```python
   from fastchat.conversation import get_conv_template
   
   # List all registered templates
   from fastchat.conversation import conv_templates
   print(conv_templates.keys())
   ```

2. **Use debug mode to see prompt format**:
   ```bash
   python3 -m fastchat.serve.cli --model-path MODEL --debug
   # This shows the actual prompt sent to the model
   ```

3. **Register a new conversation template**:
   Edit [fastchat/conversation.py]() and add a new template:
   ```python
   register_conv_template(
       Conversation(
           name="my_model",
           system_template="[SYSTEM]\n{system_message}\n",
           roles=("User", "Assistant"),
           sep_style=SeparatorStyle.ADD_COLON_SINGLE,
           sep="<|endoftext|>",
       )
   )
   ```

**Sources**: [FastChat/docs/model_support.md:65-68]()

---

## PEFT/LoRA Loading Issues

### Base Model Not Found

**Symptom**: Error loading PEFT adapter: `"Cannot find base model"` or `"Expected base_model_name_or_path in adapter_config.json"`.

**Root Cause**: PEFT/LoRA adapters are delta weights applied on top of a base model. The adapter directory must contain `adapter_config.json` that points to the base model, or the base model must be provided explicitly.

**Diagram: PEFT Adapter Loading Flow**

```mermaid
graph TB
    AdapterPath["PEFT Adapter Path<br/>/path/to/my-lora-adapter<br/>(must contain 'peft' in path)"]
    
    CheckPeft{"Path contains<br/>'peft'?"}
    
    PeftAdapter["PeftModelAdapter<br/>fastchat/model/model_adapter.py"]
    
    ReadConfig["Read adapter_config.json<br/>base_model_name_or_path"]
    
    BaseModel["Base Model<br/>(e.g., lmsys/vicuna-7b-v1.5)"]
    
    LoadBase["Load Base Model<br/>AutoModelForCausalLM"]
    
    LoadAdapter["Apply PEFT Adapter<br/>PeftModel.from_pretrained()"]
    
    ShareWeights{"PEFT_SHARE_BASE_WEIGHTS<br/>environment variable?"}
    
    SharedBase["Shared Base Weights<br/>(memory efficient)"]
    IndividualBase["Individual Base Weights<br/>(per adapter)"]
    
    AdapterPath --> CheckPeft
    CheckPeft -->|Yes| PeftAdapter
    CheckPeft -->|No| Error1["❌ Not recognized<br/>as PEFT adapter"]
    
    PeftAdapter --> ReadConfig
    ReadConfig --> BaseModel
    BaseModel --> LoadBase
    LoadBase --> LoadAdapter
    
    LoadBase --> ShareWeights
    ShareWeights -->|"true"| SharedBase
    ShareWeights -->|"false/unset"| IndividualBase
    
    style CheckPeft stroke:#333,stroke-width:3px
    style Error1 stroke:#333,stroke-width:2px
```

**Solutions**:

1. **Ensure 'peft' is in the adapter path**:
   ```bash
   # ✓ Correct - will be recognized as PEFT adapter
   python3 -m fastchat.serve.cli --model-path /path/to/my-peft-adapter
   
   # ✗ Wrong - won't be recognized
   python3 -m fastchat.serve.cli --model-path /path/to/my-adapter
   ```

2. **Check `adapter_config.json` has base model reference**:
   ```json
   {
     "base_model_name_or_path": "lmsys/vicuna-7b-v1.5",
     "peft_type": "LORA",
     ...
   }
   ```

3. **Use shared base weights for multiple adapters** (recommended for multi-model worker):
   ```bash
   export PEFT_SHARE_BASE_WEIGHTS=true
   python3 -m fastchat.serve.multi_model_worker \
       --model-path /path/to/adapter1-peft,/path/to/adapter2-peft \
       --model-names adapter1,adapter2
   ```
   This loads the base model once and applies different adapters, saving significant memory.

**Sources**: [FastChat/docs/model_support.md:43-47]()

---

### Adapter Weight Dimension Mismatch

**Symptom**: `RuntimeError: size mismatch` or dimension errors when loading PEFT adapter.

**Root Cause**: The adapter was trained on a different base model version or architecture than what you're trying to load it onto.

**Solution**:

1. **Verify base model compatibility**:
   ```python
   # Check adapter config
   import json
   with open("/path/to/adapter/adapter_config.json") as f:
       config = json.load(f)
       print("Base model:", config["base_model_name_or_path"])
   ```

2. **Use the exact base model specified**:
   ```bash
   # If adapter was trained on vicuna-7b-v1.3, use that exact version
   python3 -m fastchat.serve.cli --model-path /path/to/adapter-peft
   # The adapter_config.json should point to correct base
   ```

3. **Re-train adapter if necessary**:
   If the base model is incompatible, you'll need to re-train the LoRA adapter on the correct base model. See [LoRA and QLoRA Training](#5.3) for training instructions.

**Sources**: [FastChat/docs/model_support.md:43-47]()

---

## Diagnostic Steps

When encountering model loading issues, follow this systematic troubleshooting process:

### Step 1: Verify Installation

```bash
# Check FastChat version
pip show fschat

# Check transformers version
pip show transformers

# Check PyTorch and CUDA
python3 -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"

# Check available GPU memory
nvidia-smi
```

### Step 2: Test Model Files

```bash
# Check model directory contents
ls -lah /path/to/model/

# Required files:
# - config.json
# - pytorch_model.bin (or model.safetensors)
# - tokenizer.model
# - tokenizer_config.json
# - special_tokens_map.json

# Test tokenizer loading
python3 -c "from transformers import AutoTokenizer; tokenizer = AutoTokenizer.from_pretrained('/path/to/model'); print(tokenizer)"
```

### Step 3: Use Debug Mode

```bash
# Enable debug output to see exact prompts and loading sequence
python3 -m fastchat.serve.cli --model-path MODEL --debug
```

### Step 4: Test with Known Working Model

```bash
# Test with official Vicuna weights to rule out installation issues
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

### Step 5: Check Logs

```bash
# Model worker logs (if using distributed setup)
tail -f ~/.fastchat/model_worker.log

# Controller logs
tail -f ~/.fastchat/controller.log
```

### Common Diagnostic Commands

| Command | Purpose |
|---------|---------|
| `python3 -m fastchat.serve.cli --model-path MODEL --debug` | Show detailed loading and prompt info |
| `transformers-cli env` | Display transformers environment info |
| `nvidia-smi -l 1` | Monitor GPU memory usage during loading |
| `python3 -m fastchat.model.model_adapter --model-path MODEL` | Test model adapter detection |

---

## Quick Reference: Error Messages

| Error Message | Likely Cause | Section |
|---------------|--------------|---------|
| `KeyError: 'special_tokens_map'` | Missing tokenizer files | [Missing special_tokens_map.json](#missing-special_tokens_mapjson) |
| `torch.cuda.OutOfMemoryError` | Insufficient VRAM | [Out of Memory Errors](#out-of-memory-oom-errors) |
| `Cannot find a valid model adapter` | Model not in registry | [Model Adapter Not Found](#model-adapter-not-found) |
| `size mismatch for ...` | Weight dimension mismatch | [Adapter Weight Dimension Mismatch](#adapter-weight-dimension-mismatch) |
| `LlamaTokenizer does not exist` | Wrong transformers version | [Wrong Transformers Version](#wrong-transformers-version) |
| `Cannot find base model` | PEFT adapter issue | [Base Model Not Found](#base-model-not-found) |
| Model generates wrong format | Incorrect conversation template | [Conversation Template Not Registered](#conversation-template-not-registered) |
| `Delta weights not applied` | Using Vicuna v0 without merging | [Delta Weights Not Applied](#delta-weights-not-applied) |

**Sources**: [FastChat/docs/vicuna_weights_version.md:88-97](), [FastChat/docs/model_support.md:1-72]()

---

# Page: API and Integration Issues

# API and Integration Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/langchain_integration.md](FastChat/docs/langchain_integration.md)
- [FastChat/docs/openai_api.md](FastChat/docs/openai_api.md)

</details>



This document covers common troubleshooting scenarios for the OpenAI-compatible API server and third-party integrations, particularly LangChain. For model loading and inference issues, see [Model Loading Issues](#11.1). For performance optimization and OOM errors related to inference, see [Performance Issues](#11.3).

---

## Overview of API Integration Architecture

FastChat's API integration relies on three components working together: the Controller, Model Workers, and the OpenAI-compatible API Server. Understanding this architecture helps diagnose integration issues.

```mermaid
graph TB
    subgraph "Client Layer"
        OpenAI["openai-python SDK"]
        LangChain["LangChain Application"]
        cURL["cURL/HTTP Client"]
    end
    
    subgraph "FastChat API Server"
        APIServer["openai_api_server.py<br/>Port 8000<br/>/v1/chat/completions<br/>/v1/completions<br/>/v1/embeddings<br/>/v1/models"]
    end
    
    subgraph "FastChat Backend"
        Controller["controller.py<br/>Port 21001<br/>Worker Registry"]
        Worker["model_worker.py<br/>Port 21002<br/>Model Inference"]
    end
    
    OpenAI -->|"OPENAI_API_BASE=http://localhost:8000/v1"| APIServer
    LangChain -->|"Uses openai-python"| OpenAI
    cURL -->|"HTTP POST"| APIServer
    
    APIServer -->|"HTTP Request"| Controller
    Controller -->|"Routes to"| Worker
    Worker -->|"Response"| Controller
    Controller -->|"Response"| APIServer
    
    APIServer -->|"FASTCHAT_WORKER_API_TIMEOUT"| Worker
```

**Sources:** [FastChat/docs/openai_api.md:1-152](), [FastChat/docs/langchain_integration.md:1-91]()

---

## Connection and Service Startup Issues

### Symptom: Connection Refused or 404 Errors

**Problem:** Clients receive connection errors when attempting to access the API.

```bash
# Error examples
requests.exceptions.ConnectionError: HTTPConnectionPool(host='localhost', port=8000)
openai.error.APIConnectionError: Error communicating with OpenAI
```

**Root Cause:** The three-component architecture must be launched in the correct order, and each component must be running on its designated port.

**Solution:** Launch services in this specific order:

```bash
# Step 1: Launch controller (must be running first)
python3 -m fastchat.serve.controller
# Listens on port 21001 by default

# Step 2: Launch model worker (registers with controller)
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
# Listens on port 21002 by default

# Step 3: Launch API server (queries controller for workers)
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

Verify each service is running:

```bash
# Check controller
curl http://localhost:21001

# Check API server
curl http://localhost:8000/v1/models
```

**Sources:** [FastChat/docs/openai_api.md:12-28](), [FastChat/docs/langchain_integration.md:10-29]()

### Symptom: API Server Starts but Returns Empty Model List

**Problem:** `GET /v1/models` returns an empty list or the requested model is not available.

```json
{
  "object": "list",
  "data": []
}
```

**Root Cause:** The model worker either failed to register with the controller or is using a model name the API server doesn't recognize.

**Solution:** 

1. Check controller logs for worker registration messages
2. Verify the model worker is connected:

```bash
# The controller should show registered workers
curl http://localhost:21001/list_models
```

3. Wait 10-15 seconds after starting the worker for registration to complete
4. Restart services in order if registration failed

**Sources:** [FastChat/docs/openai_api.md:12-28]()

---

## Authentication Issues

### Symptom: API Key Validation Errors

**Problem:** Clients receive authentication errors despite setting `OPENAI_API_KEY`.

```python
openai.error.AuthenticationError: Incorrect API key provided
```

**Root Cause:** FastChat's API server supports optional API key authentication via the `--api-keys` flag. When this flag is not provided, any key (including "EMPTY") is accepted.

**Solution:**

**For development (no authentication):**

```bash
# Launch API server without --api-keys flag
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000

# Client code
import openai
openai.api_key = "EMPTY"  # Any value works
openai.api_base = "http://localhost:8000/v1"
```

```bash
# For LangChain
export OPENAI_API_KEY=EMPTY
export OPENAI_API_BASE=http://localhost:8000/v1
```

**For production (with authentication):**

```bash
# Launch API server with valid keys
python3 -m fastchat.serve.openai_api_server \
    --host localhost \
    --port 8000 \
    --api-keys sk-validkey1 sk-validkey2

# Client must use one of these keys
openai.api_key = "sk-validkey1"
```

**Sources:** [FastChat/docs/openai_api.md:43-46](), [FastChat/docs/langchain_integration.md:40-45]()

---

## Model Name Resolution Issues

### Symptom: Model Not Found Error

**Problem:** API requests fail with "model not found" despite the worker being registered.

```json
{
  "object": "error",
  "message": "Model 'gpt-3.5-turbo' not found",
  "code": 404
}
```

**Root Cause:** The model worker registers with the name derived from `--model-path` (e.g., "vicuna-7b-v1.3"), but clients request OpenAI model names (e.g., "gpt-3.5-turbo").

**Solution for LangChain Integration:**

Use `--model-names` to assign multiple aliases to the same model:

```bash
# Map local Vicuna model to OpenAI names that LangChain expects
python3 -m fastchat.serve.model_worker \
    --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
    --model-path lmsys/vicuna-7b-v1.3
```

This allows LangChain's default OpenAI model references to work:

```python
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings

# These now route to your local Vicuna model
llm = ChatOpenAI(model="gpt-3.5-turbo")
embedding = OpenAIEmbeddings(model="text-embedding-ada-002")
```

**Solution for Direct API Use:**

Query available models and use the actual registered name:

```bash
curl http://localhost:8000/v1/models
```

```python
import openai
openai.api_base = "http://localhost:8000/v1"

# Use the actual model name from /v1/models
model = "vicuna-7b-v1.3"
completion = openai.ChatCompletion.create(
    model=model,
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources:** [FastChat/docs/langchain_integration.md:16-23](), [FastChat/docs/openai_api.md:40-63]()

---

## Timeout Errors

### Symptom: Worker API Timeout

**Problem:** API requests fail with timeout errors, especially for large models or long-context requests.

```
TimeoutError: Worker API did not respond within 100 seconds
```

**Root Cause:** The default timeout is 100 seconds, defined in `FASTCHAT_WORKER_API_TIMEOUT`. Large models with long prompts may exceed this limit.

**Solution:**

Increase the timeout before starting the API server:

```bash
# Set timeout to 300 seconds
export FASTCHAT_WORKER_API_TIMEOUT=300

# Then start the API server
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

For embedding operations that timeout, also check [Embedding OOM Issues](#embedding-out-of-memory-issues).

**Sources:** [FastChat/docs/openai_api.md:132-136]()

---

## Embedding Out-of-Memory Issues

### Symptom: CUDA OOM Error During Embedding Generation

**Problem:** Embedding requests fail with CUDA out-of-memory errors, and the API returns a 400 error.

```bash
openai.APIError: Invalid response object from API: '{"object":"error",
"message":"**NETWORK ERROR DUE TO HIGH TRAFFIC. PLEASE REGENERATE OR REFRESH THIS PAGE.**\n\n
(CUDA out of memory. Tried to allocate xxx MiB...","code":50002}'
```

**Root Cause:** The embedding endpoint processes inputs in batches. The default batch size may be too large for available GPU memory, especially when processing many or long text inputs.

**Solution:**

Reduce the embedding batch size using an environment variable:

```bash
# Set before starting model worker
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1

# Then start worker
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```

For LangChain applications encountering this issue:

```bash
# Set environment variables
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
export OPENAI_API_BASE=http://localhost:8000/v1
export OPENAI_API_KEY=EMPTY

# Then run your LangChain application
python your_langchain_app.py
```

**Trade-offs:**
- Batch size 1: Slower throughput, minimal memory usage
- Batch size 8: Faster throughput, higher memory usage
- Test with your specific hardware and workload

**Sources:** [FastChat/docs/langchain_integration.md:47-53](), [FastChat/docs/openai_api.md:139-143]()

---

## LangChain-Specific Issues

### LangChain Integration Setup Checklist

```mermaid
graph TB
    Start["LangChain Application"] --> EnvCheck{"Environment Variables Set?"}
    
    EnvCheck -->|No| SetEnv["Set OPENAI_API_BASE<br/>and OPENAI_API_KEY"]
    EnvCheck -->|Yes| WorkerCheck{"Model Worker Running<br/>with OpenAI Aliases?"}
    
    SetEnv --> WorkerCheck
    
    WorkerCheck -->|No| StartWorker["Launch worker with:<br/>--model-names gpt-3.5-turbo,<br/>text-davinci-003,<br/>text-embedding-ada-002"]
    WorkerCheck -->|Yes| Import["Import from langchain"]
    
    StartWorker --> Import
    
    Import --> CreateLLM["ChatOpenAI(model='gpt-3.5-turbo')"]
    CreateLLM --> CreateEmbed["OpenAIEmbeddings(model='text-embedding-ada-002')"]
    CreateEmbed --> TestQuery["Test with simple query"]
    
    TestQuery --> Success{"Success?"}
    Success -->|Yes| Done["Application Working"]
    Success -->|No| Debug["Check logs:<br/>- API server<br/>- Controller<br/>- Worker"]
    
    Debug --> CheckOOM{"OOM Error?"}
    CheckOOM -->|Yes| ReduceBatch["Set FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1"]
    CheckOOM -->|No| CheckTimeout{"Timeout Error?"}
    
    ReduceBatch --> TestQuery
    
    CheckTimeout -->|Yes| IncreaseTimeout["Set FASTCHAT_WORKER_API_TIMEOUT=300"]
    CheckTimeout -->|No| CheckModels["Verify model names<br/>with /v1/models"]
    
    IncreaseTimeout --> TestQuery
    CheckModels --> TestQuery
```

**Sources:** [FastChat/docs/langchain_integration.md:1-91]()

### Complete LangChain Integration Example

This example demonstrates proper setup for a LangChain RAG application:

**Terminal 1 - Launch Services:**

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Worker with OpenAI-compatible names
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
python3 -m fastchat.serve.model_worker \
    --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
    --model-path lmsys/vicuna-7b-v1.3

# Terminal 3: API Server
export FASTCHAT_WORKER_API_TIMEOUT=300
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

**Python Application:**

```python
import os
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings
from langchain.document_loaders import TextLoader
from langchain.indexes import VectorstoreIndexCreator

# Configure FastChat as OpenAI replacement
os.environ["OPENAI_API_BASE"] = "http://localhost:8000/v1"
os.environ["OPENAI_API_KEY"] = "EMPTY"

# Use LangChain normally
embedding = OpenAIEmbeddings(model="text-embedding-ada-002")
loader = TextLoader("document.txt")
index = VectorstoreIndexCreator(embedding=embedding).from_loaders([loader])
llm = ChatOpenAI(model="gpt-3.5-turbo")

# Query
result = index.query("What is this document about?", llm=llm)
print(result)
```

**Sources:** [FastChat/docs/langchain_integration.md:55-90]()

---

## OpenAI SDK Compatibility Issues

### Version Compatibility

FastChat's API server is designed to work with `openai-python` library. Ensure you have a compatible version:

```bash
pip install --upgrade openai
```

**Supported API Endpoints:**

| Endpoint | OpenAI Path | FastChat Support | Notes |
|----------|-------------|------------------|-------|
| Chat Completions | `/v1/chat/completions` | ✅ Full | Streaming supported |
| Completions | `/v1/completions` | ✅ Full | Streaming supported |
| Embeddings | `/v1/embeddings` | ✅ Full | Batch size configurable |
| Models List | `/v1/models` | ✅ Full | Returns registered workers |
| Edits | `/v1/edits` | ❌ Not implemented | - |

**Unsupported Parameters:**

The following OpenAI parameters are not fully implemented in [fastchat/serve/openai_api_server.py]():
- `logprobs`
- `logit_bias`
- `user`
- `presence_penalty` (partially supported)
- `frequency_penalty` (partially supported)

If your application relies on these parameters, you may encounter unexpected behavior.

**Sources:** [FastChat/docs/openai_api.md:6-10](), [FastChat/docs/openai_api.md:145-151]()

### Streaming Issues

**Problem:** Streaming responses fail or return incomplete data.

**Solution:**

For `openai-python` library:

```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

# Enable streaming
stream = openai.ChatCompletion.create(
    model="vicuna-7b-v1.3",
    messages=[{"role": "user", "content": "Write a story"}],
    stream=True
)

for chunk in stream:
    if chunk.choices[0].delta.get("content"):
        print(chunk.choices[0].delta.content, end="")
```

For testing and debugging streaming, see [fastchat/tests/test_openai_api.py]() for complete examples.

**Common Issues:**
- Ensure network connections support streaming (some proxies buffer responses)
- Check that the client properly iterates through the stream
- Verify the model worker is not timing out (see [Timeout Errors](#timeout-errors))

**Sources:** [FastChat/docs/openai_api.md:65-66]()

---

## Multi-Model Worker Issues

### Running Multiple Models in Single Process

**Use Case:** Serving multiple PEFT models that share a base model to save memory.

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --model-names vicuna-7b-v1.3 \
    --model-path lmsys/longchat-7b-16k \
    --model-names longchat-7b-16k
```

**Known Issues:**

1. **Base model weight optimization**: Currently, base model weights are not fully deduplicated. This is tracked in the PEFT library. See the note at [FastChat/docs/openai_api.md:123-124]().

2. **Model name conflicts**: Each model must have a unique name in the `--model-names` parameter.

3. **Memory management**: Even with shared base weights, multiple PEFT adapters consume GPU memory.

**Best Practices:**
- Use `multi_model_worker` only for PEFT models (LoRA, etc.)
- Monitor GPU memory with `nvidia-smi` during operation
- For full models, run separate worker processes

**Sources:** [FastChat/docs/openai_api.md:107-124]()

---

## Debugging Workflow

```mermaid
graph TD
    Issue["API Integration Issue"] --> Category{"Issue Category"}
    
    Category -->|"Connection Error"| CheckServices["Verify all 3 services running:<br/>controller, worker, API server"]
    Category -->|"Model Not Found"| CheckNames["Check model names:<br/>curl localhost:8000/v1/models"]
    Category -->|"Timeout"| CheckTimeout["Increase timeout:<br/>FASTCHAT_WORKER_API_TIMEOUT"]
    Category -->|"OOM"| CheckMemory["Check embedding batch size:<br/>FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE"]
    Category -->|"Auth Error"| CheckAuth["Verify API key setup:<br/>OPENAI_API_KEY"]
    
    CheckServices --> TestController["curl localhost:21001"]
    TestController --> TestAPI["curl localhost:8000/v1/models"]
    TestAPI --> Resolved{"Fixed?"}
    
    CheckNames --> AliasCheck["Add aliases if needed:<br/>--model-names"]
    AliasCheck --> Resolved
    
    CheckTimeout --> SetTimeout["export FASTCHAT_WORKER_API_TIMEOUT=300"]
    SetTimeout --> RestartAPI["Restart API server"]
    RestartAPI --> Resolved
    
    CheckMemory --> SetBatch["export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1"]
    SetBatch --> RestartWorker["Restart model worker"]
    RestartWorker --> Resolved
    
    CheckAuth --> VerifySetup["Check --api-keys flag<br/>and OPENAI_API_KEY match"]
    VerifySetup --> Resolved
    
    Resolved -->|Yes| Done["Issue Resolved"]
    Resolved -->|No| Logs["Check logs:<br/>controller, worker, API server"]
    Logs --> GitHub["Search GitHub issues:<br/>github.com/lm-sys/FastChat/issues"]
```

**Sources:** [FastChat/docs/openai_api.md:1-152](), [FastChat/docs/langchain_integration.md:1-91]()

---

## Configuration Reference

### Environment Variables Summary

| Variable | Default | Purpose | Set Before Starting |
|----------|---------|---------|---------------------|
| `OPENAI_API_BASE` | N/A | FastChat API server URL for clients | Client application |
| `OPENAI_API_KEY` | N/A | API key (use "EMPTY" if no auth) | Client application |
| `FASTCHAT_WORKER_API_TIMEOUT` | 100 | Request timeout in seconds | API server |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Default in code | Embedding batch size | Model worker |

### Port Reference

| Component | Default Port | Override Flag | Purpose |
|-----------|--------------|---------------|---------|
| Controller | 21001 | `--port` | Worker registry |
| Model Worker | 21002 | `--port` | Model inference |
| API Server | 8000 | `--port` | OpenAI-compatible endpoints |

### Common Command Combinations

**Minimal Setup:**
```bash
python3 -m fastchat.serve.controller &
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3 &
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

**LangChain-Optimized Setup:**
```bash
export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1
export FASTCHAT_WORKER_API_TIMEOUT=300

python3 -m fastchat.serve.controller &
python3 -m fastchat.serve.model_worker \
    --model-names "gpt-3.5-turbo,text-davinci-003,text-embedding-ada-002" \
    --model-path lmsys/vicuna-7b-v1.3 &
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

**Production Setup with Authentication:**
```bash
python3 -m fastchat.serve.controller &
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3 &
python3 -m fastchat.serve.openai_api_server \
    --host 0.0.0.0 \
    --port 8000 \
    --api-keys sk-prod-key-1 sk-prod-key-2
```

**Sources:** [FastChat/docs/openai_api.md:12-28](), [FastChat/docs/langchain_integration.md:10-29]()

---

## Additional Resources

- For API endpoint specifications, see [OpenAI-Compatible API](#8.1)
- For LangChain usage examples, see [LangChain Integration](#9.1)
- For production deployment considerations, see [Production Best Practices](#7.3)
- For model worker configuration options, see [Model Workers](#3.2)

---

# Page: Performance Issues

# Performance Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/awq.md](FastChat/docs/awq.md)
- [FastChat/docs/gptq.md](FastChat/docs/gptq.md)
- [FastChat/docs/vllm_integration.md](FastChat/docs/vllm_integration.md)

</details>



## Purpose and Scope

This document addresses common performance problems in FastChat deployments, including out-of-memory (OOM) errors, slow inference speeds, and throughput bottlenecks. It provides concrete optimization strategies using FastChat's built-in performance features.

For model loading and compatibility issues, see [Model Loading Issues](#11.1). For production deployment configurations and scaling strategies, see [Production Best Practices](#7.3).

## Common Performance Problems

FastChat deployments typically encounter three categories of performance issues:

| Problem Category | Symptoms | Primary Causes |
|-----------------|----------|----------------|
| **Memory Exhaustion** | OOM errors, CUDA out of memory, worker crashes | Model size exceeds GPU VRAM, large batch sizes, long context lengths |
| **Slow Inference** | High latency per token (>100ms), poor user experience | Inefficient model loading, FP16 weights, suboptimal batching |
| **Low Throughput** | Cannot handle concurrent requests, request queuing | Single-request processing, no continuous batching, CPU bottlenecks |

## Memory Optimization Architecture

FastChat provides multiple strategies to reduce memory consumption, each implemented through specific worker configurations and model loading mechanisms.

```mermaid
graph TB
    Problem["Memory Exhaustion<br/>OOM Errors"]
    
    subgraph "Quantization Solutions"
        GPTQ["GPTQ 4-bit<br/>fastchat.serve.model_worker<br/>--gptq-wbits 4"]
        AWQ["AWQ 4-bit<br/>fastchat.serve.model_worker<br/>--awq-wbits 4"]
    end
    
    subgraph "Model Selection"
        SmallerModel["Use Smaller Model<br/>7B → 13B → 33B"]
        ShorterContext["Reduce Context Length<br/>--max-new-tokens"]
    end
    
    subgraph "Hardware Optimization"
        MultiGPU["Multi-GPU Splitting<br/>--num-gpus N"]
        CPUOffload["CPU Offloading<br/>--device cpu"]
    end
    
    Problem --> GPTQ
    Problem --> AWQ
    Problem --> SmallerModel
    Problem --> ShorterContext
    Problem --> MultiGPU
    Problem --> CPUOffload
    
    GPTQ --> Result["Memory Usage<br/>25GB → 6-9GB"]
    AWQ --> Result
    SmallerModel --> Result
    MultiGPU --> Result
```

**Diagram: Memory Optimization Decision Tree**

Sources: [FastChat/docs/gptq.md](), [FastChat/docs/awq.md]()

### 4-bit Quantization with GPTQ

GPTQ quantization reduces model memory usage by ~75% while maintaining most accuracy. FastChat integrates GPTQ through the `--gptq-wbits` and `--gptq-groupsize` parameters.

**Memory Reduction Benchmarks (LLaMA-13B on RTX A6000):**

| Configuration | Memory (MiB) | Speed (ms/token) | Speedup |
|--------------|--------------|------------------|---------|
| FP16 baseline | 26,634 | 38.3 | 1.0x |
| GPTQ 4-bit (group-size 128, act-order false) | 8,699 | 28.7 | 1.33x |
| GPTQ 4-bit (group-size -1, act-order false) | 8,448 | 28.4 | 1.44x |

**CLI Usage:**
```bash
python3 -m fastchat.serve.cli \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-wbits 4 \
    --gptq-groupsize 128
```

**Model Worker Usage:**
```bash
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7B-1.1-GPTQ-4bit-128g \
    --gptq-ckpt models/vicuna-7B-1.1-GPTQ-4bit-128g/vicuna-7B-1.1-GPTQ-4bit-128g.safetensors \
    --gptq-wbits 4 \
    --gptq-groupsize 128 \
    --gptq-act-order
```

The `--gptq-act-order` flag enables activation ordering for slightly better accuracy at minimal performance cost. For maximum speed, use `--gptq-groupsize -1` to disable grouping.

Sources: [FastChat/docs/gptq.md:1-60]()

### 4-bit Quantization with AWQ

AWQ (Activation-aware Weight Quantization) provides similar memory reduction to GPTQ but with better preserved accuracy through activation-aware calibration.

**Performance Comparison (Vicuna-7B):**

| Device | FP16 Memory | AWQ 4-bit Memory | FP16 Speed (ms/token) | AWQ Speed (ms/token) | Speedup |
|--------|-------------|------------------|----------------------|---------------------|---------|
| RTX A6000 | 13,543 MiB | 5,547 MiB | 26.06 | 12.43 | 2.1x |
| RTX 4090 | ~26 GB | ~6 GB | 19.09 | 8.61 | 2.2x |
| Jetson Orin | ~14 GB | ~6 GB | 93.12 | 65.34 | 1.4x |

**Usage with Model Worker:**
```bash
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128
```

AWQ enables running 13B models on consumer GPUs (RTX 4090, Jetson Orin) that would otherwise OOM with FP16 weights.

Sources: [FastChat/docs/awq.md:1-72]()

## Throughput Optimization with vLLM

For production deployments requiring high throughput and concurrent request handling, FastChat integrates vLLM as an optimized worker implementation.

```mermaid
graph LR
    subgraph "Standard Worker Flow"
        Req1["Request 1"] --> SW["fastchat.serve.model_worker<br/>Sequential Processing"]
        Req2["Request 2"] -.->|waits| SW
        Req3["Request 3"] -.->|waits| SW
        SW --> Resp1["Response 1"]
        SW -.-> Resp2["Response 2"]
    end
    
    subgraph "vLLM Worker Flow"
        Req4["Request 1"] --> VW["fastchat.serve.vllm_worker<br/>Continuous Batching<br/>PagedAttention"]
        Req5["Request 2"] --> VW
        Req6["Request 3"] --> VW
        VW --> Resp4["Response 1"]
        VW --> Resp5["Response 2"]
        VW --> Resp6["Response 3"]
    end
    
    SW -->|"1x throughput"| Perf1["Baseline"]
    VW -->|"~10x throughput"| Perf2["Optimized"]
```

**Diagram: Standard Worker vs vLLM Worker Request Processing**

Sources: [FastChat/docs/vllm_integration.md]()

### vLLM Integration Setup

Replace the standard `fastchat.serve.model_worker` with `fastchat.serve.vllm_worker` while keeping all other components (controller, API server) unchanged:

**Standard Worker (low throughput):**
```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.3
```

**vLLM Worker (high throughput):**
```bash
pip install vllm
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.3
```

If encountering tokenizer errors with certain models:
```bash
python3 -m fastchat.serve.vllm_worker \
    --model-path lmsys/vicuna-7b-v1.3 \
    --tokenizer hf-internal-testing/llama-tokenizer
```

### vLLM Performance Characteristics

vLLM achieves its ~10x throughput improvement through two key techniques:

1. **Continuous Batching**: Dynamically adds new requests to batches as soon as previous requests complete tokens, maximizing GPU utilization
2. **PagedAttention**: Efficiently manages KV cache memory using virtual memory paging, allowing much larger batch sizes

**When to Use vLLM:**
- Production deployments with >10 concurrent users
- API servers handling bursty traffic
- Scenarios requiring low latency under load

**When NOT to Use vLLM:**
- Single-user interactive sessions
- Scenarios requiring quantized models (vLLM has limited quantization support)
- Development/debugging (standard worker provides clearer error messages)

Sources: [FastChat/docs/vllm_integration.md:1-21]()

## Optimization Strategy Decision Tree

```mermaid
graph TD
    Start["Performance Issue"]
    
    Start --> CheckMemory{"GPU Memory<br/>Exhausted?"}
    
    CheckMemory -->|Yes| CheckModelSize{"Model > 13B?"}
    CheckModelSize -->|Yes| UseQuantization["Use GPTQ/AWQ 4-bit<br/>--gptq-wbits 4 or<br/>--awq-wbits 4"]
    CheckModelSize -->|No| CheckContext{"Context Length<br/>> 2048?"}
    CheckContext -->|Yes| ReduceContext["Reduce max_new_tokens<br/>--max-new-tokens 512"]
    CheckContext -->|No| MultiGPU["Enable Multi-GPU<br/>--num-gpus 2"]
    
    CheckMemory -->|No| CheckThroughput{"Need High<br/>Throughput?"}
    
    CheckThroughput -->|Yes| UseVLLM["Use vLLM Worker<br/>fastchat.serve.vllm_worker<br/>~10x throughput"]
    CheckThroughput -->|No| CheckLatency{"Latency > 50ms<br/>per token?"}
    
    CheckLatency -->|Yes| CheckHardware{"Using<br/>Consumer GPU?"}
    CheckHardware -->|Yes| QuantizeSpeed["Use AWQ Quantization<br/>2-3x faster inference"]
    CheckHardware -->|No| OptimizeBatch["Tune Batch Size<br/>and Context Length"]
    
    CheckLatency -->|No| Monitoring["Add Monitoring<br/>Profile Bottlenecks"]
    
    UseQuantization --> Validate["Test Accuracy<br/>Compare Outputs"]
    UseVLLM --> Validate
    QuantizeSpeed --> Validate
    ReduceContext --> Validate
    MultiGPU --> Validate
    OptimizeBatch --> Validate
    Monitoring --> Validate
```

**Diagram: Performance Troubleshooting Decision Tree**

## Hardware-Specific Recommendations

### Consumer GPUs (RTX 3090, RTX 4090)

**Memory Constraints:**
- RTX 3090: 24GB VRAM
- RTX 4090: 24GB VRAM

**Recommended Configuration:**

| Model Size | Quantization | Method | Expected Performance |
|-----------|-------------|--------|---------------------|
| 7B | None (FP16) | Standard worker | 15-20 ms/token |
| 7B | AWQ 4-bit | `--awq-wbits 4 --awq-groupsize 128` | 8-9 ms/token |
| 13B | AWQ 4-bit | `--awq-wbits 4 --awq-groupsize 128` | 12-14 ms/token |
| 13B | FP16 | Will OOM | N/A |
| 33B | AWQ 4-bit | Multi-GPU required | 25-30 ms/token |

Sources: [FastChat/docs/awq.md:55-63]()

### Data Center GPUs (A100, A6000)

**Memory Available:**
- A100 40GB/80GB
- A6000 48GB

**Recommended Configuration:**

| Use Case | Configuration | Rationale |
|----------|--------------|-----------|
| Production API | vLLM worker + FP16 | Maximum throughput, sufficient memory |
| Development | Standard worker + FP16 | Easier debugging |
| Large Models (>30B) | GPTQ 4-bit | Fits 65B models in 40GB |
| Maximum Throughput | vLLM + Tensor Parallelism | Distributed across multiple GPUs |

### Edge Devices (Jetson Orin)

**Memory Constraints:**
- Unified memory (shared CPU/GPU): 32GB

**Recommended Configuration:**
```bash
python3 -m fastchat.serve.model_worker \
    --model-path models/vicuna-7b-v1.3-4bit-g128-awq \
    --awq-wbits 4 \
    --awq-groupsize 128 \
    --max-new-tokens 256
```

AWQ quantization is essential for edge deployment. Expected performance: 65-75 ms/token for 7B models.

Sources: [FastChat/docs/awq.md:64-72]()

## Profiling and Monitoring

### Key Metrics to Track

1. **Memory Usage**: Peak GPU memory consumption during inference
2. **Token Generation Speed**: Milliseconds per token (ms/token)
3. **Throughput**: Requests per second under concurrent load
4. **Queue Depth**: Number of requests waiting for worker

### Diagnostic Commands

**Check GPU Memory:**
```bash
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

**Measure Inference Speed:**
```bash
python3 -m fastchat.serve.cli \
    --model-path <model> \
    --debug  # Prints timing information
```

**Profile Worker Performance:**
```bash
# Add debug logging to model worker
python3 -m fastchat.serve.model_worker \
    --model-path <model> \
    --debug
```

The worker logs will show timing breakdowns for model loading, tokenization, and generation phases.

## Performance Comparison Matrix

### Quantization Method Selection

| Criterion | GPTQ | AWQ | vLLM (No Quant) |
|-----------|------|-----|-----------------|
| Memory Reduction | 4x (75%) | 4x (75%) | None |
| Speed Improvement | 1.3-1.4x | 2.0-2.3x | 1.0x (per request) |
| Accuracy Degradation | Low | Very Low | None |
| Setup Complexity | Medium | Medium | Low |
| Throughput (Concurrent) | 1x | 1x | 10x |
| Hardware Requirements | CUDA kernels | CUDA kernels | Modern GPU |

**Decision Guidelines:**

- **Use GPTQ** for maximum memory efficiency with minimal accuracy loss
- **Use AWQ** for best balance of memory, speed, and accuracy
- **Use vLLM** for production deployments requiring high throughput
- **Combine AWQ + vLLM** for memory-constrained production deployments (check vLLM quantization support)

Sources: [FastChat/docs/gptq.md:52-60](), [FastChat/docs/awq.md:39-72](), [FastChat/docs/vllm_integration.md:1-21]()

## Common Performance Anti-Patterns

### 1. Running FP16 Models on Consumer GPUs

**Problem:** Attempting to run 13B+ FP16 models on 24GB GPUs causes OOM.

**Solution:** Always quantize to 4-bit for models >7B on consumer hardware.

### 2. Using Standard Worker for Production

**Problem:** Standard `fastchat.serve.model_worker` processes requests sequentially, limiting throughput to ~1 req/s.

**Solution:** Use `fastchat.serve.vllm_worker` for any deployment serving multiple users.

### 3. Not Tuning Context Length

**Problem:** Default context lengths (2048-4096 tokens) consume excessive memory for short conversations.

**Solution:** Set `--max-new-tokens` to realistic values (256-512) for typical chat interactions.

### 4. Ignoring Multi-GPU Options

**Problem:** Single GPU exhausted while additional GPUs idle.

**Solution:** Use `--num-gpus` flag to distribute model across available GPUs:
```bash
python3 -m fastchat.serve.model_worker \
    --model-path <model> \
    --num-gpus 2
```

### 5. Combining Incompatible Optimizations

**Problem:** Attempting to use vLLM with GPTQ/AWQ quantization may fail or provide no benefit.

**Solution:** Check vLLM's supported quantization methods before combining optimizations. As of writing, vLLM has limited quantization support.

## Troubleshooting Checklist

When experiencing performance issues, verify these items systematically:

- [ ] GPU memory usage during inference (`nvidia-smi dmon`)
- [ ] Model size relative to available VRAM
- [ ] Worker type (standard vs vLLM) matches use case
- [ ] Quantization properly configured with correct bit-width and group-size
- [ ] Context length appropriate for actual conversation lengths
- [ ] Multi-GPU distribution enabled if multiple GPUs available
- [ ] No CPU bottlenecks (check with `htop` during inference)
- [ ] Correct CUDA version and drivers for quantization kernels
- [ ] Tokenizer compatibility with quantized models

Sources: [FastChat/docs/gptq.md](), [FastChat/docs/awq.md](), [FastChat/docs/vllm_integration.md]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/commands/data_cleaning.md](FastChat/docs/commands/data_cleaning.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)
- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)
- [FastChat/docs/commands/webserver.md](FastChat/docs/commands/webserver.md)

</details>



This document provides a comprehensive quick reference for all command-line interface (CLI) commands available in FastChat. Commands are organized by functional area for easy lookup.

For detailed explanations of the underlying architecture, see [Core Architecture](#3). For API endpoints and programmatic interfaces, see [API Reference](#8).

## Command Organization

FastChat provides CLI commands through Python module execution using the `-m` flag. Commands fall into several functional categories:

```mermaid
graph TB
    subgraph "Core Serving Commands"
        Controller["fastchat.serve.controller"]
        ModelWorker["fastchat.serve.model_worker"]
        VLLMWorker["fastchat.serve.vllm_worker"]
        MultiWorker["fastchat.serve.multi_model_worker"]
        APIServer["fastchat.serve.openai_api_server"]
        GradioWeb["fastchat.serve.gradio_web_server"]
        GradioMulti["fastchat.serve.gradio_web_server_multi"]
    end
    
    subgraph "Data Processing Commands"
        CleanShareGPT["fastchat.data.clean_sharegpt"]
        OptionalClean["fastchat.data.optional_clean"]
        SplitConv["fastchat.data.split_long_conversation"]
    end
    
    subgraph "Evaluation Commands"
        CleanBattle["fastchat.serve.monitor.clean_battle_data"]
        ELOAnalysis["fastchat.serve.monitor.elo_analysis"]
        TestMessage["fastchat.serve.test_message"]
    end
    
    subgraph "Management Commands"
        RegisterWorker["fastchat.serve.register_worker"]
        CLI["fastchat.serve.cli"]
    end
    
    subgraph "Invocation Pattern"
        PyModule["python3 -m MODULE_NAME [ARGS]"]
    end
    
    PyModule -.->|executes| Controller
    PyModule -.->|executes| ModelWorker
    PyModule -.->|executes| VLLMWorker
    PyModule -.->|executes| CleanShareGPT
    PyModule -.->|executes| TestMessage
```

**Sources:** [FastChat/docs/commands/local_cluster.md](), [FastChat/docs/commands/test_process.md](), [FastChat/docs/commands/data_cleaning.md]()

---

## Core Serving Commands

These commands start the fundamental distributed serving infrastructure. Services must be started in order: controller first, then workers, then frontend interfaces.

### Controller

The controller acts as the central registry and load balancer for all model workers.

**Command:**
```bash
python3 -m fastchat.serve.controller [OPTIONS]
```

**Common Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--host` | Bind address | `localhost` |
| `--port` | Port number | `21001` |
| `--dispatch-method` | Worker selection strategy | `lottery` |

**Examples:**
```bash
# Basic controller on localhost
python3 -m fastchat.serve.controller

# Controller accessible from network
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

**Sources:** [FastChat/docs/commands/local_cluster.md:4](), [FastChat/docs/commands/webserver.md:21]()

---

### Model Worker (Standard)

Standard model worker using Hugging Face Transformers for model inference.

**Command:**
```bash
python3 -m fastchat.serve.model_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` | Path or HF model ID | Yes |
| `--model-name` | Name for registration | No (auto-detected) |
| `--controller` | Controller URL | No (uses default) |
| `--host` | Worker bind address | No |
| `--port` | Worker port | No |
| `--worker` / `--worker-address` | Worker public URL | Yes for multi-node |
| `--num-gpus` | Number of GPUs to use | No (default: 1) |

**Examples:**
```bash
# Single GPU worker
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --controller http://localhost:21001 \
  --port 31000 \
  --worker http://localhost:31000

# Multi-GPU worker
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --num-gpus 2 \
  --port 30004 \
  --worker http://localhost:30004

# Worker in distributed cluster
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000
```

**Sources:** [FastChat/docs/commands/test_process.md:24-27](), [FastChat/docs/commands/local_cluster.md:32]()

---

### vLLM Worker

High-performance worker using vLLM engine with continuous batching and PagedAttention.

**Command:**
```bash
python3 -m fastchat.serve.vllm_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` | Path or HF model ID | Yes |
| `--model-name` | Name for registration | Yes |
| `--controller` | Controller URL | Yes |
| `--host` | Worker bind address | No |
| `--port` | Worker port | No |
| `--worker-address` | Worker public URL | Yes for multi-node |
| `--num-gpus` | Number of GPUs | No (default: 1) |
| `--tokenizer` | Override tokenizer path | No |

**Examples:**
```bash
# Single GPU vLLM worker
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000

# Multi-GPU vLLM worker with custom tokenizer
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# Large model with tensor parallelism
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

**Sources:** [FastChat/docs/commands/local_cluster.md:6-10](), [FastChat/docs/commands/local_cluster.md:15-18]()

---

### Multi-Model Worker

Worker that serves multiple models on a single GPU, optimized for PEFT adapters with shared base weights.

**Command:**
```bash
python3 -m fastchat.serve.multi_model_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` (multiple) | Paths to models (repeatable) | Yes |
| `--model-name` (multiple) | Names for models (repeatable) | Yes |
| `--controller` | Controller URL | Yes |
| `--limit` | Max concurrent requests per model | No |
| `--worker` | Worker public URL | Yes |

**Environment Variables:**
- `PEFT_SHARE_BASE_WEIGHTS=true` - Enable base weight sharing for PEFT models

**Examples:**
```bash
# Multiple distinct models
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4

# PEFT models with shared base weights
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Sources:** [FastChat/docs/commands/local_cluster.md:29-32](), [FastChat/docs/commands/test_process.md:48-51]()

---

### OpenAI-Compatible API Server

RESTful API server providing OpenAI-compatible endpoints for chat completions, completions, and embeddings.

**Command:**
```bash
python3 -m fastchat.serve.openai_api_server [OPTIONS]
```

**Key Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--controller-address` | Controller URL | `http://localhost:21001` |
| `--host` | API server bind address | `localhost` |
| `--port` | API server port | `8000` |

**Example:**
```bash
python3 -m fastchat.serve.openai_api_server \
  --controller-address http://localhost:21001 \
  --host 0.0.0.0 \
  --port 8000
```

For detailed API endpoint documentation, see [OpenAI-Compatible API](#8.1).

**Sources:** Inferred from architecture documentation

---

### Gradio Web Server

Interactive web UI for single-model chat interface.

**Command:**
```bash
python3 -m fastchat.serve.gradio_web_server [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--controller-url` | Controller URL |
| `--model-list-mode` | Model selection mode |
| `--share` | Create public Gradio link |
| `--moderate` | Enable content moderation |

**Sources:** Architecture inference

---

### Gradio Multi-Model Web Server

Advanced web UI supporting Chatbot Arena, multiple models, and anonymous battles.

**Command:**
```bash
python3 -m fastchat.serve.gradio_web_server_multi [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--controller` | Controller URL |
| `--concurrency` | Max concurrent requests |
| `--add-chatgpt` | Add ChatGPT integration |
| `--add-claude` | Add Claude integration |
| `--add-palm` | Add PaLM integration |
| `--anony-only` | Anonymous mode only |
| `--elo` | Path to ELO results file |
| `--leaderboard-table-file` | Path to leaderboard CSV |

**Environment Variables Required:**
- `OPENAI_API_KEY` - For ChatGPT integration
- `ANTHROPIC_API_KEY` - For Claude integration

**Example:**
```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

python3 -m fastchat.serve.gradio_web_server_multi \
  --controller http://localhost:21001 \
  --concurrency 10 \
  --add-chatgpt \
  --add-claude \
  --add-palm \
  --anony-only \
  --elo ~/elo_results/elo_results_20230619.pkl \
  --leaderboard-table-file ~/elo_results/leaderboard_table_20230619.csv
```

**Sources:** [FastChat/docs/commands/webserver.md:30]()

---

### Command-Line Interface (CLI)

Interactive command-line chat interface for single-model conversations.

**Command:**
```bash
python3 -m fastchat.serve.cli [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--model-path` | Path or HF model ID |
| `--device` | Device (cpu/cuda/mps) |
| `--num-gpus` | Number of GPUs |
| `--load-8bit` | Use 8-bit quantization |
| `--conv-template` | Conversation template name |

For detailed CLI usage, see [Quick Start - CLI](#2.2).

**Sources:** Architecture inference

---

## Service Startup Sequence

The following diagram shows the typical order and dependencies for starting FastChat services:

```mermaid
graph TB
    Start["Start Deployment"]
    
    Controller["1. Start Controller<br/>python3 -m fastchat.serve.controller"]
    
    Workers["2. Start Workers<br/>(Standard/vLLM/Multi-Model)"]
    
    subgraph "Worker Registration"
        W1["Worker sends heartbeat"]
        W2["Controller registers worker"]
        W3["Worker available in registry"]
    end
    
    Verify["3. Verify Registration<br/>python3 -m fastchat.serve.test_message"]
    
    Frontend["4. Start Frontend<br/>(API Server or Web UI)"]
    
    subgraph "Frontend Options"
        API["OpenAI API Server<br/>fastchat.serve.openai_api_server"]
        WebSingle["Gradio Web Server<br/>fastchat.serve.gradio_web_server"]
        WebMulti["Gradio Multi-Model Server<br/>fastchat.serve.gradio_web_server_multi"]
    end
    
    Ready["System Ready"]
    
    Start --> Controller
    Controller --> Workers
    Workers --> W1
    W1 --> W2
    W2 --> W3
    W3 --> Verify
    Verify --> Frontend
    Frontend --> API
    Frontend --> WebSingle
    Frontend --> WebMulti
    API --> Ready
    WebSingle --> Ready
    WebMulti --> Ready
```

**Sources:** [FastChat/docs/commands/webserver.md:18-30](), [FastChat/docs/commands/test_process.md:20-39]()

---

## Data Processing Commands

Commands for preparing training data from raw sources like ShareGPT.

### Clean ShareGPT Data

Converts HTML-formatted ShareGPT data to clean markdown format.

**Command:**
```bash
python3 -m fastchat.data.clean_sharegpt [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |

**Prerequisites:**
```bash
pip3 install bs4 markdownify
```

**Example:**
```bash
python3 -m fastchat.data.clean_sharegpt \
  --in sharegpt_html.json \
  --out sharegpt_clean.json
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:12]()

---

### Optional Language Cleaning

Filters conversations by language, keeping or removing specific languages.

**Command:**
```bash
python3 -m fastchat.data.optional_clean [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |
| `--keep-lang` | Language codes to keep | No |
| `--skip-lang` | Language codes to skip | No |

**Prerequisites:**
```bash
pip3 install polyglot pyicu pycld2
```

**Example:**
```bash
python3 -m fastchat.data.optional_clean \
  --in sharegpt_clean.json \
  --out sharegpt_clean_lang.json \
  --skip-lang SOME_LANGUAGE_CODE
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:15]()

---

### Split Long Conversations

Segments conversations that exceed the model's maximum context length.

**Command:**
```bash
python3 -m fastchat.data.split_long_conversation [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |
| `--model-name` | Model path for tokenizer | Yes |

**Example:**
```bash
python3 -m fastchat.data.split_long_conversation \
  --in sharegpt_clean_lang.json \
  --out sharegpt_clean_lang_split.json \
  --model-name /home/ubuntu/model_weights/llama-7b/
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:18]()

---

### Complete Data Cleaning Pipeline

The typical data processing workflow follows this sequence:

```mermaid
graph LR
    Raw["Raw ShareGPT<br/>sharegpt_html.json<br/>(HTML format)"]
    
    Clean1["fastchat.data.clean_sharegpt<br/>HTML → Markdown"]
    
    Clean2["fastchat.data.optional_clean<br/>Language filtering"]
    
    Split["fastchat.data.split_long_conversation<br/>Segment long dialogs"]
    
    Final["Training Data<br/>sharegpt_clean_lang_split.json<br/>(Ready for fine-tuning)"]
    
    Raw -->|"--in/--out"| Clean1
    Clean1 -->|"--in/--out"| Clean2
    Clean2 -->|"--in/--out"| Split
    Split -->|"--in/--out"| Final
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:10-19]()

---

## Evaluation & Leaderboard Commands

Commands for managing Chatbot Arena data and generating ELO rankings.

### Download Battle Logs

Downloads battle logs from Google Cloud Storage.

**Command:**
```bash
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/
```

**Prerequisites:**
- Google Cloud SDK (`gcloud`) installed
- Appropriate GCS credentials configured

**Sources:** [FastChat/docs/commands/leaderboard.md:3]()

---

### Clean Battle Data

Processes raw battle logs into clean format for analysis.

**Command:**
```bash
python3 clean_battle_data.py
```

**Working Directory:**
```bash
cd ~/FastChat/fastchat/serve/monitor
```

**Output:**
Produces cleaned JSON file: `clean_battle_YYYYMMDD.json`

**Sources:** [FastChat/docs/commands/leaderboard.md:7-9]()

---

### ELO Analysis

Computes ELO ratings from cleaned battle data using Bradley-Terry model.

**Command:**
```bash
python3 elo_analysis.py [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--clean-battle-file` | Cleaned battle data JSON | Yes |

**Working Directory:**
```bash
cd ~/FastChat/fastchat/serve/monitor
```

**Example:**
```bash
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Output:**
Generates `elo_results_YYYYMMDD.pkl` file containing ELO ratings.

**Sources:** [FastChat/docs/commands/leaderboard.md:13-14]()

---

### Leaderboard Generation Pipeline

```mermaid
graph LR
    GCS["Google Cloud Storage<br/>gs://fastchat_logs"]
    
    Download["gsutil -m rsync -r"]
    
    Local["~/fastchat_logs/<br/>(Local battle logs)"]
    
    Clean["clean_battle_data.py<br/>Data cleaning"]
    
    CleanJSON["clean_battle_YYYYMMDD.json<br/>(Cleaned battles)"]
    
    ELO["elo_analysis.py<br/>Bradley-Terry model"]
    
    Results["elo_results_YYYYMMDD.pkl<br/>(ELO ratings)"]
    
    Leaderboard["leaderboard_table_YYYYMMDD.csv<br/>(Public rankings)"]
    
    GCS -->|download| Download
    Download --> Local
    Local --> Clean
    Clean --> CleanJSON
    CleanJSON -->|"--clean-battle-file"| ELO
    ELO --> Results
    Results --> Leaderboard
```

**Sources:** [FastChat/docs/commands/leaderboard.md]()

---

## Testing & Validation Commands

Commands for validating FastChat installations and testing different serving modes.

### Test Message

Sends a test message to verify worker registration and model availability.

**Command:**
```bash
python3 -m fastchat.serve.test_message [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model` | Model name to test | Yes |
| `--controller` | Controller URL | Yes |

**Example:**
```bash
python3 -m fastchat.serve.test_message \
  --model vicuna-13b \
  --controller http://localhost:10002
```

**Sources:** [FastChat/docs/commands/local_cluster.md:37](), [FastChat/docs/commands/webserver.md:23]()

---

### Test CLI Inference

Runs automated tests for CLI inference functionality.

**Command:**
```bash
python3 test_cli.py
```

**Working Directory:**
Tests should be run from the repository root or test directory.

**Sources:** [FastChat/docs/commands/test_process.md:4]()

---

### Test OpenAI API Server

Validates OpenAI-compatible API endpoints.

**Step 1: Launch Test Server**
```bash
python3 launch_openai_api_test_server.py
```

**Step 2: Run API Tests**
```bash
python3 test_openai_api.py
```

**Sources:** [FastChat/docs/commands/test_process.md:10-14]()

---

### Test GUI Serving

Comprehensive test setup for multi-model web UI serving.

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Start Multiple Workers**
```bash
# Worker 1: Koala-13B on GPUs 0,1
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/koala-13b \
  --num-gpus 2 \
  --port 30000 \
  --worker http://localhost:30000

# Worker 2: Alpaca-13B on GPUs 2,3
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/alpaca-13b \
  --num-gpus 2 \
  --port 30002 \
  --worker http://localhost:30002

# Worker 3: Vicuna-13B on GPUs 4,5
CUDA_VISIBLE_DEVICES=4,5 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --port 30004 \
  --worker http://localhost:30004 \
  --num-gpus 2

# Worker 4: OA Pythia-12B on GPUs 6,7
CUDA_VISIBLE_DEVICES=6,7 python3 -m fastchat.serve.model_worker \
  --model-path OpenAssistant/oasst-sft-1-pythia-12b \
  --port 30006 \
  --worker http://localhost:30006 \
  --num-gpus 2
```

**Step 3: Launch Web UI**
```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

**Sources:** [FastChat/docs/commands/test_process.md:20-39]()

---

### Test PEFT Serving

Tests Parameter-Efficient Fine-Tuning model serving with shared base weights.

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Start Multi-Model Worker with PEFT**
```bash
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Sources:** [FastChat/docs/commands/test_process.md:43-51]()

---

## Worker Management Commands

Commands for managing worker registration and configuration.

### Register Worker

Manually registers a worker with the controller.

**Command:**
```bash
python3 -m fastchat.serve.register_worker [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--controller` | Controller URL | Yes |
| `--worker-name` | Worker URL to register | Yes |

**Example:**
```bash
python3 -m fastchat.serve.register_worker \
  --controller http://localhost:21001 \
  --worker-name https://worker-hostname:31000
```

**Use Case:**
Manual worker registration is typically used for external workers that cannot auto-register or for testing worker discovery mechanisms.

**Sources:** [FastChat/docs/commands/webserver.md:22]()

---

## Multi-Node Cluster Deployment

Complete example of deploying FastChat across multiple GPU nodes.

### Example 4-Node Cluster Configuration

```mermaid
graph TB
    subgraph "Node 1 - Control Plane"
        Controller["fastchat.serve.controller<br/>Port 10002"]
        V13b_1["vLLM: vicuna-13b<br/>GPU 0, Port 31000"]
        V13b_2["vLLM: vicuna-13b<br/>GPU 1, Port 31001"]
        V33b["vLLM: vicuna-33b<br/>GPUs 2-3, Port 31002"]
    end
    
    subgraph "Node 2 - LLaMA Models"
        L2_13b_1["vLLM: llama-2-13b-chat<br/>GPU 0, Port 31000"]
        L2_13b_2["vLLM: llama-2-13b-chat<br/>GPU 1, Port 31001"]
        L2_7b["vLLM: llama-2-7b-chat<br/>GPU 2, Port 31002"]
        Wizard["vLLM: wizardlm-13b<br/>GPU 3, Port 31003"]
    end
    
    subgraph "Node 3 - Large Models"
        MPT30["vLLM: mpt-30b-chat<br/>GPUs 0-1, Port 31000"]
        Guanaco["vLLM: guanaco-33b<br/>GPUs 2-3, Port 31002"]
    end
    
    subgraph "Node 4 - Multi-Model"
        Multi1["Multi: RWKV-14B + fastchat-t5<br/>GPU 0, Port 31000"]
        Multi2["Multi: oasst-pythia + mpt-7b<br/>GPU 1, Port 31001"]
        Multi3["Multi: vicuna-7b + chatglm-6b<br/>GPU 2, Port 31002"]
        Alpaca["vLLM: alpaca-13b<br/>GPU 3, Port 31003"]
    end
    
    V13b_1 -.->|registers| Controller
    V13b_2 -.->|registers| Controller
    V33b -.->|registers| Controller
    L2_13b_1 -.->|registers| Controller
    L2_13b_2 -.->|registers| Controller
    L2_7b -.->|registers| Controller
    Wizard -.->|registers| Controller
    MPT30 -.->|registers| Controller
    Guanaco -.->|registers| Controller
    Multi1 -.->|registers| Controller
    Multi2 -.->|registers| Controller
    Multi3 -.->|registers| Controller
    Alpaca -.->|registers| Controller
```

### Node 1: Control Plane + Vicuna Models

```bash
# Controller
python3 -m fastchat.serve.controller \
  --host 0.0.0.0 \
  --port 10002

# Vicuna-13B workers (single GPU each)
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker-address http://$(hostname):31001

# Vicuna-33B (tensor parallel across 2 GPUs)
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

### Node 2: LLaMA 2 Family

```bash
# LLaMA 2 13B workers with custom tokenizer
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker-address http://$(hostname):31001 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# LLaMA 2 7B worker
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-7b-chat-hf \
  --model-name llama-2-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# WizardLM worker
CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path WizardLM/WizardLM-13B-V1.1 \
  --model-name wizardlm-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31003 \
  --worker-address http://$(hostname):31003
```

### Node 3: Large Models with Tensor Parallelism

```bash
# MPT-30B (tensor parallel)
python3 -m fastchat.serve.vllm_worker \
  --model-path mosaicml/mpt-30b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --num-gpus 2

# Guanaco-33B (tensor parallel, custom tokenizer)
python3 -m fastchat.serve.vllm_worker \
  --model-path timdettmers/guanaco-33b-merged \
  --model-name guanaco-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2 \
  --tokenizer hf-internal-testing/llama-tokenizer
```

### Node 4: Multi-Model Workers

```bash
# Multi-model worker 1: RWKV + FastChat-T5
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path ~/model_weights/RWKV-4-Raven-14B-v12-Eng98%25-Other2%25-20230523-ctx8192.pth \
  --model-name RWKV-4-Raven-14B \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --model-name fastchat-t5-3b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker http://$(hostname):31000 \
  --limit 4

# Multi-model worker 2: OA Pythia + MPT-7B
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.multi_model_worker \
  --model-path OpenAssistant/oasst-sft-4-pythia-12b-epoch-3.5 \
  --model-name oasst-pythia-12b \
  --model-path mosaicml/mpt-7b-chat \
  --model-name mpt-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker http://$(hostname):31001 \
  --limit 4

# Multi-model worker 3: Vicuna-7B + ChatGLM-6B
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4

# Standard worker for Alpaca
CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path ~/model_weights/alpaca-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31003 \
  --worker-address http://$(hostname):31003
```

**Sources:** [FastChat/docs/commands/local_cluster.md]()

---

## Environment Configuration

### CUDA Device Selection

Control GPU visibility using the `CUDA_VISIBLE_DEVICES` environment variable:

```bash
# Single GPU (device 0)
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker ...

# Multiple GPUs (devices 0 and 1)
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker --num-gpus 2 ...

# Specific GPU selection
CUDA_VISIBLE_DEVICES=2,5 python3 -m fastchat.serve.model_worker --num-gpus 2 ...
```

### API Keys for External Services

```bash
# OpenAI integration
export OPENAI_API_KEY=sk-...

# Anthropic Claude integration
export ANTHROPIC_API_KEY=sk-ant-...
```

### PEFT Base Weight Sharing

```bash
# Enable shared base weights for LoRA/QLoRA models
export PEFT_SHARE_BASE_WEIGHTS=true
```

**Sources:** [FastChat/docs/commands/webserver.md:27-28](), [FastChat/docs/commands/test_process.md:48]()

---

## System Resource Management

### Check Gradio Server Launch Times

```bash
for i in $(seq 0 11); do 
  cat fastchat_logs/server$i/gradio_web_server.log | grep "Running on local URL" | tail -n 1
done
```

### Increase File Descriptor Limits

**Per-Process (no reboot required):**
```bash
# Get process ID and increase limit
sudo prlimit --nofile=1048576:1048576 --pid=$id

# Apply to all Gradio servers
for id in $(ps -ef | grep gradio_web_server | awk '{print $2}'); do 
  echo $id
  prlimit --nofile=1048576:1048576 --pid=$id
done
```

**System-Wide (requires reboot):**

Add to `/etc/security/limits.conf`:
```
* hard nofile 65535
* soft nofile 65535
```

**Sources:** [FastChat/docs/commands/webserver.md:36-54]()

---

## Common Command Patterns

### Pattern: Starting a Basic Serving Stack

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Worker
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5

# Terminal 3: API Server
python3 -m fastchat.serve.openai_api_server
```

### Pattern: Multi-GPU Model Serving

```bash
# Use tensor parallelism for large models
CUDA_VISIBLE_DEVICES=0,1,2,3 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --num-gpus 4
```

### Pattern: Multiple Models on One GPU

```bash
# Use multi-model worker with concurrency limits
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --limit 4
```

### Pattern: Distributed Cluster with Public Addresses

```bash
# Each worker must specify its public address
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --controller http://controller-node:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000
```

**Sources:** Multiple command examples from all referenced files

---

## Quick Reference Table

### Core Service Commands

| Command | Module | Default Port | Purpose |
|---------|--------|--------------|---------|
| Controller | `fastchat.serve.controller` | 21001 | Worker registry and router |
| Model Worker | `fastchat.serve.model_worker` | 21002 | Standard HF Transformers serving |
| vLLM Worker | `fastchat.serve.vllm_worker` | 21002 | High-performance vLLM serving |
| Multi-Model Worker | `fastchat.serve.multi_model_worker` | 21002 | Multiple models per GPU |
| OpenAI API Server | `fastchat.serve.openai_api_server` | 8000 | OpenAI-compatible REST API |
| Gradio Web Server | `fastchat.serve.gradio_web_server` | 7860 | Single-model web UI |
| Gradio Multi-Model | `fastchat.serve.gradio_web_server_multi` | 7860 | Arena + multi-model UI |
| CLI | `fastchat.serve.cli` | N/A | Interactive command-line chat |

### Data Processing Commands

| Command | Module | Purpose |
|---------|--------|---------|
| Clean ShareGPT | `fastchat.data.clean_sharegpt` | HTML to Markdown conversion |
| Optional Clean | `fastchat.data.optional_clean` | Language filtering |
| Split Conversations | `fastchat.data.split_long_conversation` | Segment by context length |

### Evaluation Commands

| Command | Module/Script | Purpose |
|---------|---------------|---------|
| Test Message | `fastchat.serve.test_message` | Verify worker registration |
| Clean Battle Data | `clean_battle_data.py` | Process battle logs |
| ELO Analysis | `elo_analysis.py` | Compute ELO ratings |

### Management Commands

| Command | Module | Purpose |
|---------|--------|---------|
| Register Worker | `fastchat.serve.register_worker` | Manual worker registration |

**Sources:** Synthesized from all command documentation files