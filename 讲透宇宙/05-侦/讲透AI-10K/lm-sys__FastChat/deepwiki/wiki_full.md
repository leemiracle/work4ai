# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/server_arch.png](assets/server_arch.png)
- [docs/langchain_integration.md](docs/langchain_integration.md)
- [docs/server_arch.md](docs/server_arch.md)
- [fastchat/__init__.py](fastchat/__init__.py)
- [fastchat/utils.py](fastchat/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



FastChat is an open platform for training, serving, and evaluating large language model (LLM) based chatbots. This document provides a high-level introduction to the repository's architecture and core features. FastChat powers the [Chatbot Arena](https://lmarena.ai), serving millions of requests and maintaining a crowdsourced LLM leaderboard based on human preference votes [README.md:1-11]().

## High-Level System Architecture

FastChat is organized into four primary systems that bridge the gap from raw model weights to user-facing applications:

```mermaid
graph TD
    subgraph "Core Systems"
        FastChat["FastChat [fastchat/]"] --> ModelSystem["Model System"]
        FastChat --> ServingSystem["Serving System"]
        FastChat --> EvaluationSystem["Evaluation System"]
        FastChat --> TrainingSystem["Training System"]
    end

    subgraph "Model Components"
        ModelSystem --> ModelAdapter["BaseModelAdapter [fastchat.model.model_adapter]"]
        ModelSystem --> ConvTemplates["Conversation [fastchat.conversation]"]
    end
    
    subgraph "Serving Infrastructure"
        ServingSystem --> Controller["Controller [fastchat.serve.controller]"]
        ServingSystem --> ModelWorkers["ModelWorker [fastchat.serve.model_worker]"]
        ServingSystem --> WebUI["gradio_web_server [fastchat.serve.gradio_web_server]"]
    end

    subgraph "Evaluation & Training"
        EvaluationSystem --> LLMJudge["llm_judge [fastchat.llm_judge]"]
        TrainingSystem --> SFT["train.py [fastchat.train.train]"]
    end
```
Sources: [README.md:8-10](), [pyproject.toml:21-26](), [fastchat/serve/controller.py:1-20](), [fastchat/conversation.py:1-30]()

### Key Systems
- **Model System**: Manages model-specific logic, including weight loading via `load_model` and chat formatting through the `Conversation` dataclass.
- **Serving System**: A distributed three-tier architecture (Coordination, Worker, Presentation) that handles model inference and user requests.
- **Evaluation System**: Includes the `llm_judge` for automated benchmarking (MT-bench) and the Chatbot Arena for human-in-the-loop evaluation.
- **Training System**: Provides scripts for supervised fine-tuning (SFT) and Parameter-Efficient Fine-Tuning (LoRA).

For detailed architecture diagrams and tier descriptions, see [Architecture](#1.1).

## Distributed Serving Architecture

FastChat utilizes a controller-worker pattern to enable scalable model serving across heterogeneous hardware.

```mermaid
graph LR
    User["User / API Client"] <--> WebServer["gradio_web_server.py"]
    User <--> OpenAIServer["openai_api_server.py"]
    
    subgraph "Coordination Tier"
        WebServer <--> Controller["Controller.py"]
        OpenAIServer <--> Controller
    end
    
    subgraph "Worker Tier"
        Controller <--> Worker1["ModelWorker (Vicuna)"]
        Controller <--> Worker2["VLLMWorker (Llama-2)"]
        Controller <--> Worker3["SGLangWorker"]
    end

    subgraph "Model Adaptation"
        Worker1 --> Adapter["get_model_adapter()"]
        Adapter --> Conv["get_conv_template()"]
    end
```
Sources: [README.md:150-180](), [docs/server_arch.md:1-3](), [fastchat/serve/model_worker.py:1-50]()

This architecture supports:
- **Scalability**: Multiple `ModelWorker` instances can register with a single `Controller` [fastchat/serve/controller.py:140-160]().
- **Interoperability**: An OpenAI-compatible RESTful API server allows FastChat to serve as a drop-in replacement for proprietary backends [docs/langchain_integration.md:4-29]().
- **Efficiency**: Integration with optimized engines like `vLLM` and `SGLang` for high-throughput inference.

## Core Components Overview

### Model Adaptation and Conversation
The system uses a registry of `BaseModelAdapter` classes to handle the nuances of different LLMs (e.g., Llama, Falcon, ChatGLM). It ensures that the correct `Conversation` template is applied so that prompts are formatted exactly as the model was trained [fastchat/conversation.py:1-50]().

### Evaluation and Leaderboard
FastChat includes the `llm_judge` suite to compute MT-bench scores using an "LLM-as-a-judge" approach [README.md:22-24](). It also manages the data pipeline for the Chatbot Arena leaderboard, which uses Elo ratings to rank models based on 1.5M+ human comparisons [README.md:5-6]().

### Training Pipeline
The repository provides robust training scripts, including `train_mem.py` for memory-efficient FSDP training and `train_lora.py` for PEFT [pyproject.toml:24-25](). These scripts were used to train the original Vicuna models [README.md:25]().

## Getting Started

FastChat offers multiple installation paths depending on the desired use case (serving, training, or evaluation).

```bash
# Basic installation for model serving
pip install "fschat[model_worker,webui]"
```
Sources: [README.md:41-47](), [pyproject.toml:21-26]()

- For installation details and optional dependency groups, see [Installation & Setup](#1.2).
- To launch your first model or web server, see [Quick Start](#1.3).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/server_arch.png](assets/server_arch.png)
- [docs/server_arch.md](docs/server_arch.md)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



This document describes the overall architecture of FastChat, focusing on the core components that make up the system and how they interact with each other. It explains the distributed controller-worker pattern used for model serving, the model adaptation system, and the three-tier design (coordination, worker, presentation).

## Overview of FastChat Architecture

FastChat is designed as a modular, distributed system for training, serving, and evaluating large language model-based chatbots [README.md:4-11](). Its architecture is built around four main subsystems:

```mermaid
graph TD
    A["FastChat System"] --> B["Model System"]
    A --> C["Serving System"]
    A --> D["Evaluation System"]
    A --> E["Training System"]
    
    B --> B1["Model Adapter"]
    B --> B2["Conversation Templates"]
    B --> B3["Model Registry"]
    
    C --> C1["Controller"]
    C --> C2["Model Workers"]
    C --> C3["Web Interface"]
    C --> C4["OpenAI-compatible API"]
    
    D --> D1["Chatbot Arena"]
    D --> D2["MT-bench"]
    D --> D3["LLM Judge"]
    
    E --> E1["Supervised Fine-tuning"]
    E --> E2["LoRA Training"]
    E --> E3["Data Processing"]
    
    subgraph "Core Components"
        B1
        C1
        C2
    end
```

Sources: [README.md:4-11](), [fastchat/serve/controller.py:1-4](), [fastchat/serve/model_worker.py:1-3]()

The architecture enables:
1. **Flexibility**: Support for numerous LLM architectures through model adapters [fastchat/model/model_adapter.py:1-20]().
2. **Scalability**: Distributed serving with multiple workers across machines [fastchat/serve/controller.py:1-4]().
3. **Extensibility**: Modular design allowing easy integration of new models and features.
4. **Standardization**: Consistent interface for model interaction through conversation templates [fastchat/conversation.py:1-40]().

## Distributed Serving Architecture

FastChat uses a distributed controller-worker architecture for serving models, allowing for efficient resource allocation and horizontal scaling.

```mermaid
graph TD
    subgraph "Presentation Layer"
        User["User"]
        User --> WebUI["fastchat.serve.gradio_web_server"]
        User --> API["fastchat.serve.openai_api_server"]
    end

    subgraph "Coordination Layer"
        WebUI --> Controller["fastchat.serve.controller.Controller"]
        API --> Controller
    end

    subgraph "Execution Layer"
        Controller --> MW1["fastchat.serve.model_worker.ModelWorker (1)"]
        Controller --> MW2["fastchat.serve.vllm_worker.VLLMWorker (2)"]
        Controller --> MW3["fastchat.serve.model_worker.ModelWorker (3)"]
    end

    subgraph "Model Layer"
        MW1 --> Model1["HuggingFace Transformers"]
        MW2 --> Model2["vLLM Engine"]
        MW3 --> Model3["HuggingFace Transformers"]
    end
```

Sources: [fastchat/serve/controller.py:1-10](), [fastchat/serve/model_worker.py:1-17](), [fastchat/serve/openai_api_server.py:97-105](), [fastchat/serve/vllm_worker.py:31-43]()

### Coordination Layer: Controller

The `Controller` class ([fastchat/serve/controller.py:64]()) is responsible for:

1. **Worker Registration**: Maintains a registry of available model workers via `register_worker` [fastchat/serve/controller.py:75-102]().
2. **Worker Health Monitoring**: Tracks worker heartbeats to detect failures via `heart_beat_controller` [fastchat/serve/controller.py:58-62]().
3. **Load Balancing**: Distributes requests based on `DispatchMethod` (LOTTERY or SHORTEST_QUEUE) [fastchat/serve/controller.py:34-45]().
4. **Request Routing**: Directs client requests to appropriate workers using `get_worker_address` [fastchat/serve/controller.py:156-208]().

The controller exposes a FastAPI server with endpoints for:
- `/register_worker`: Worker registration [fastchat/serve/controller.py:228]().
- `/list_models`: Model listing [fastchat/serve/controller.py:246]().
- `/get_worker_address`: Worker address lookups [fastchat/serve/controller.py:251]().
- `/receive_heart_beat`: Heartbeat reception [fastchat/serve/controller.py:238]().

### Execution Layer: Model Workers

Model workers are responsible for model loading and inference. FastChat supports several worker types:

- **ModelWorker**: The default worker using HuggingFace `transformers` [fastchat/serve/model_worker.py:38]().
- **VLLMWorker**: Optimized worker using the vLLM engine for high-throughput inference [fastchat/serve/vllm_worker.py:31]().

The `ModelWorker` class inherits from `BaseModelWorker` and implements:
- **Streaming Generation**: Handled by `generate_stream_gate` which calls the specific adapter's stream function [fastchat/serve/model_worker.py:104-145]().
- **Embeddings**: Handled by `get_embeddings` [fastchat/serve/model_worker.py:185-230]().
- **Heartbeat**: Automatically initialized to notify the controller of its status [fastchat/serve/model_worker.py:102]().

Sources: [fastchat/serve/model_worker.py:38-103](), [fastchat/serve/vllm_worker.py:31-66]()

## Request Flow and Presentation

The Presentation layer (Web UI or API Server) interacts with the Coordination layer to locate workers and then proxies the inference request.

```mermaid
sequenceDiagram
    participant User
    participant API as fastchat.serve.openai_api_server
    participant Controller as fastchat.serve.controller.Controller
    participant Worker as fastchat.serve.model_worker.ModelWorker
    
    User->>API: POST /v1/chat/completions
    API->>Controller: GET /list_models
    Controller-->>API: ["vicuna-7b-v1.5"]
    API->>Controller: POST /get_worker_address {"model": "vicuna-7b-v1.5"}
    Controller-->>API: "http://worker-addr:21002"
    API->>Worker: POST /worker_generate_stream
    
    loop Stream Generation
        Worker-->>API: chunk (text/event-stream)
        API-->>User: OpenAI-compatible chunk
    end
```

Sources: [fastchat/serve/openai_api_server.py:142-152](), [fastchat/serve/openai_api_server.py:339-360](), [fastchat/serve/controller.py:156-208]()

### OpenAI-Compatible API Server
The `openai_api_server.py` provides a RESTful interface that maps OpenAI API calls to FastChat's internal worker protocols. It uses `pydantic` models defined in `fastchat.protocol.openai_api_protocol` to validate requests and responses [fastchat/serve/openai_api_server.py:36-57]().

## Model Adapter System

The model adapter system abstracts the differences between various LLM architectures (e.g., Llama, ChatGLM, T5).

```mermaid
graph TD
    subgraph "fastchat.model.model_adapter"
        Load["load_model()"] --> Registry["get_model_adapter()"]
        Registry --> Adapter["BaseModelAdapter Subclasses"]
        Adapter --> Template["get_default_conv_template()"]
    end
    
    Adapter --> Quant["Quantization (AWQ/GPTQ/ExLlama)"]
    Adapter --> Device["Device Dispatch (CUDA/MPS/XPU/NPU)"]
```

Sources: [fastchat/model/model_adapter.py:18-22](), [fastchat/serve/model_worker.py:77-91]()

Key components:
1. **Model Loading**: `load_model` handles multi-GPU allocation, quantization configs (AWQ, GPTQ, ExLlama), and device-specific logic [fastchat/serve/model_worker.py:77-91]().
2. **Conversation Templates**: The `Conversation` dataclass and `conv_templates` registry ensure prompts are formatted correctly for each model [fastchat/conversation.py:35]().
3. **Generation Logic**: `get_generate_stream_function` retrieves the optimized generation loop for the specific model type [fastchat/serve/model_worker.py:96]().

## Deployment Architecture

For production, FastChat is typically deployed as a set of microservices:

- **Controller**: Single instance (or HA pair) managing the cluster state [fastchat/serve/controller.py]().
- **Model Workers**: Multiple instances distributed across GPU nodes, each running one or more `ModelWorker` processes [fastchat/serve/model_worker.py]().
- **API/Web Servers**: Stateless frontends that can be scaled behind a load balancer [fastchat/serve/openai_api_server.py]().

Sources: [README.md:118-132](), [fastchat/serve/controller.py:1-4]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/langchain_integration.md](docs/langchain_integration.md)
- [docs/vllm_integration.md](docs/vllm_integration.md)
- [fastchat/__init__.py](fastchat/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through the installation process for FastChat and initial system setup. It covers different installation methods, system requirements, and configuration options for setting up the core components.

## System Requirements

FastChat runs on systems with the following requirements:

- **Python**: 3.8 or higher [pyproject.toml:10-10]()
- **GPU (Optional)**: CUDA-compatible GPU for faster inference. Specific optimizations exist for Apple Silicon (MPS), Intel XPU, and Ascend NPU [README.md:144-162]()
- **Memory**: Requirements vary significantly by model size and quantization.

### Memory Requirements Overview

| Model Size | Device | Quantization | Memory Required |
|------------|--------|--------------|-----------------|
| Vicuna-7B  | GPU    | None (FP16)  | ~14GB [README.md:111-112]() |
| Vicuna-13B | GPU    | None (FP16)  | ~28GB [README.md:111-112]() |
| Vicuna-7B  | CPU    | None         | ~30GB [README.md:134-135]() |
| Vicuna-13B | CPU    | None         | ~60GB [README.md:134-135]() |

```mermaid
graph TD
    subgraph "Hardware Support"
        A["NVIDIA CUDA"]
        B["Apple MPS"]
        C["Intel XPU"]
        D["Ascend NPU"]
        E["CPU Only"]
    end
    
    subgraph "Memory Optimization"
        Q1["8-bit (bitsandbytes)"]
        Q2["4-bit (AWQ/GPTQ)"]
        OFF["CPU Offloading"]
    end

    A --> Q1
    A --> Q2
    A --> OFF
    E --> AMX["Intel AMX/AVX512"]
```
Sources: [README.md:110-189]()

## Installation Methods

### Method 1: Using pip
The standard way to install FastChat is via PyPI. You should specify dependency groups based on your use case.

```bash
pip3 install "fschat[model_worker,webui]"
```

Sources: [README.md:46-47](), [pyproject.toml:21-26]()

### Method 2: From Source (Development)
For developers who wish to modify the code or use the latest features from the repository:

```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
pip3 install --upgrade pip
pip3 install -e ".[model_worker,webui,train,llm_judge]"
```

Sources: [README.md:52-66]()

### Method 3: Docker
FastChat provides a `Dockerfile` and `docker-compose.yml` for containerized environments. The image is based on `nvidia/cuda:12.2.0-runtime-ubuntu20.04` [docker/Dockerfile:1-1]().

```bash
# Build and run using docker-compose
docker-compose -f docker/docker-compose.yml up -d
```

Sources: [docker/Dockerfile:1-7](), [docker/docker-compose.yml:1-36]()

## Dependency Groups

FastChat categorizes its requirements into optional groups in `pyproject.toml` [pyproject.toml:21-26]():

| Group | Key Dependencies | Purpose |
|-------|------------------|---------|
| `model_worker` | `torch`, `transformers`, `accelerate`, `peft` | Local model inference and weight loading. |
| `webui` | `gradio`, `plotly` | Running the Gradio-based chat interface. |
| `train` | `flash-attn`, `wandb` | Fine-tuning models like Vicuna. |
| `llm_judge` | `openai`, `anthropic`, `ray` | Benchmarking models using MT-Bench. |

Sources: [pyproject.toml:15-26]()

## Component Architecture & Data Flow

FastChat operates on a distributed controller-worker architecture. The `Controller` acts as a registry and router, while `ModelWorkers` handle the actual tensor computations.

```mermaid
graph LR
    subgraph "Presentation Layer"
        GUI["gradio_web_server.py"]
        API["openai_api_server.py"]
    end

    subgraph "Coordination Layer"
        CTRL["controller.py"]
    end

    subgraph "Worker Layer"
        MW["model_worker.py"]
        VW["vllm_worker.py"]
    end

    GUI <--> CTRL
    API <--> CTRL
    CTRL <--> MW
    CTRL <--> VW
    
    MW --> HF["HuggingFace Transformers"]
    VW --> VLLM["vLLM Engine"]
```

### Registration Flow
1. **Controller Launch**: Starts a REST API to track workers [README.md:212-217]().
2. **Worker Launch**: The worker registers itself to the controller's address (e.g., `http://localhost:21001`) [README.md:218-229]().
3. **Heartbeat**: Workers send periodic heartbeats to the controller to remain in the active pool.

Sources: [README.md:207-239](), [docker/docker-compose.yml:11-34]()

## Environment Configuration

Key environment variables used for specialized setups:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_BASE` | Set to `http://localhost:8000/v1` for LangChain integration [docs/langchain_integration.md:38-38](). |
| `OPENAI_API_KEY` | Set to `EMPTY` when using local FastChat API servers [docs/langchain_integration.md:44-44](). |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Reduces batch size to avoid OOM during embedding generation [docs/langchain_integration.md:53-53](). |
| `CPU_ISA` | Set to `amx` to enable Intel AMX acceleration [README.md:140-141](). |

## Advanced Setup Options

### vLLM Integration
For high-throughput production environments, replace the standard `model_worker` with the `vllm_worker`.

```bash
pip install vllm
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.5
```
Sources: [docs/vllm_integration.md:1-15]()

### Multi-GPU Model Parallelism
To serve large models that exceed a single GPU's VRAM, use `--num-gpus` to enable automatic sharding via HuggingFace `accelerate`.

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2 --max-gpu-memory 8GiB
```
Sources: [README.md:118-131]()

### Quantization Backends
FastChat supports several quantization methods to reduce memory footprint:
- **8-bit**: Use `--load-8bit` (requires `bitsandbytes`) [README.md:176-182]().
- **4-bit (AWQ)**: Supported via `vllm_worker` using `--quantization awq` [docs/vllm_integration.md:22-25]().

Sources: [README.md:176-189](), [docs/vllm_integration.md:22-25]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastchat/serve/cli.py](fastchat/serve/cli.py)
- [fastchat/serve/gradio_web_server.py](fastchat/serve/gradio_web_server.py)
- [fastchat/serve/huggingface_api.py](fastchat/serve/huggingface_api.py)
- [fastchat/serve/inference.py](fastchat/serve/inference.py)
- [fastchat/serve/test_message.py](fastchat/serve/test_message.py)

</details>



This guide provides a fast track to get started with FastChat. It covers basic installation and running your first model, either with the command-line interface or the web UI. For more detailed information about the architecture, see [Architecture](#1.1), and for advanced setup options, refer to [Installation & Setup](#1.2).

## Installation

FastChat offers two installation methods:

### Method 1: With pip

The quickest way to install FastChat is using pip:

```bash
pip3 install "fschat[model_worker,webui]"
```

Sources: [README.md:43-47]()

### Method 2: From source

For the latest features or development purposes, install from source:

```bash
# Clone the repository
git clone https://github.com/lm-sys/FastChat.git
cd FastChat

# Install the package
pip3 install --upgrade pip  # enable PEP 660 support
pip3 install -e ".[model_worker,webui]"
```

For Mac users, you may need to install Rust and CMake first:
```bash
brew install rust cmake
```

Sources: [README.md:49-66]()

## Running a Model with Command Line Interface

After installation, you can immediately start chatting with a model using the CLI. FastChat will automatically download the model weights from Hugging Face repos.

```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

This command invokes `fastchat.serve.cli` which initializes a `chat_loop` using a `ChatIO` implementation (like `SimpleChatIO` or `RichChatIO`) to handle user input and stream output.

Sources: [README.md:110-116](), [fastchat/serve/cli.py:1-15](), [fastchat/serve/cli.py:40-150]()

### Hardware Options

FastChat supports different hardware configurations:

#### Single GPU
The basic command requires around 14GB of GPU memory for Vicuna-7B:
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5
```

#### Multiple GPUs
To use multiple GPUs with model parallelism, specify `--num-gpus`. You can also use `--max-gpu-memory` to balance the allocation across multiple devices.
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --num-gpus 2 --max-gpu-memory 8GiB
```

#### CPU Only
Run without a GPU (requires 30GB+ of RAM for Vicuna-7B):
```bash
python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --device cpu
```

Sources: [README.md:110-137]()

## Setting up the Web Interface

The web interface consists of three components: a controller, one or more model workers, and a web server. These need to be started separately.

### Component Relationship

```mermaid
flowchart TD
    subgraph "Presentation Layer"
        GWS["gradio_web_server.py"]
    end

    subgraph "Coordination Layer"
        CONT["controller.py"]
    end

    subgraph "Worker Layer"
        MW["model_worker.py"]
        INF["inference.py"]
    end

    GWS <-->|"REST API"| CONT
    CONT <-->|"Heartbeat / Register"| MW
    MW -->|"calls"| INF
    INF -->|"generate_stream()"| INF
```

Sources: [fastchat/serve/gradio_web_server.py:1-48](), [fastchat/serve/inference.py:61-70](), [README.md:203-207]()

### 1. Launch the Controller

The controller manages the distributed workers and handles routing:

```bash
python3 -m fastchat.serve.controller
```

Sources: [README.md:212-216]()

### 2. Launch the Model Worker(s)

Start a model worker to load a specific model. The worker registers itself with the controller upon startup.

```bash
python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.5
```

You can verify the connection by sending a test message using `test_message.py`, which queries the controller for the worker address and sends a generation request.

```bash
python3 -m fastchat.serve.test_message --model-name vicuna-7b-v1.5
```

Sources: [README.md:218-228](), [fastchat/serve/test_message.py:10-53]()

### 3. Launch the Web Server

Start the Gradio web server to provide the user interface:

```bash
python3 -m fastchat.serve.gradio_web_server
```

Sources: [README.md:230-238]()

## Request Flow Through the System

The following diagram illustrates how a user request flows through the FastChat system, associating logical steps with specific code entities.

```mermaid
sequenceDiagram
    participant U as User
    participant GWS as gradio_web_server.py
    participant C as controller.py
    participant MW as model_worker.py
    participant MA as model_adapter.py
    participant INF as inference.py

    U->>GWS: Input Text
    GWS->>C: get_worker_address(model_name)
    C-->>GWS: worker_addr
    GWS->>MW: worker_generate_stream(params)
    MW->>MA: get_conversation_template(model_path)
    MW->>INF: generate_stream(model, tokenizer, params)
    INF-->>MW: Yield Tokens
    MW-->>GWS: Streamed JSON Chunks
    GWS-->>U: Render via Gradio Chatbot
```

Sources: [fastchat/serve/gradio_web_server.py:114-154](), [fastchat/serve/test_message.py:23-53](), [fastchat/serve/inference.py:61-121](), [fastchat/model/model_adapter.py:32-37]()

## API Usage

FastChat provides an OpenAI-compatible API server. This allows you to use FastChat as a local drop-in replacement for OpenAI services.

```bash
# Launch the API server
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```

You can then use the `openai` python library to interact with it:

```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://localhost:8000/v1"

completion = openai.ChatCompletion.create(
  model="vicuna-7b-v1.5",
  messages=[{"role": "user", "content": "Hello!"}]
)
```

Sources: [README.md:330-350]()

## Memory Constraints

If you encounter memory issues (OOM), FastChat provides several optimization flags defined in the `model_adapter` and `inference` modules:

1. **8-bit Quantization**: Uses `bitsandbytes` to reduce memory usage.
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit
   ```

2. **CPU Offloading**: Offloads model weights to system RAM.
   ```bash
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5 --load-8bit --cpu-offloading
   ```

3. **Inference Engines**: FastChat integrates with specialized engines like `AWQ`, `GPTQ`, and `ExLlama` for compressed model weights.
   ```bash
   # Example for AWQ
   python3 -m fastchat.serve.cli --model-path lmsys/vicuna-7b-v1.5-awq
   ```

Sources: [README.md:176-196](), [fastchat/serve/inference.py:38-42](), [fastchat/serve/huggingface_api.py:18-27]()

## Next Steps

After you've set up the basic system, you can explore:

1. **Arena UI**: Launch the side-by-side battle interface.
2. **Fine-tuning**: Train your own models using the scripts in `fastchat/train/`.
3. **Evaluation**: Use `MT-Bench` to evaluate your model's performance.

Sources: [README.md:37-38](), [README.md:275-294]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/model_support.md](docs/model_support.md)
- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_registry.py](fastchat/model/model_registry.py)

</details>



The Model System is the core component of FastChat that enables working with diverse large language models (LLMs). It provides a flexible framework for loading models, handling their specific prompt templates, and customizing behavior across different model architectures. This system abstracts away the complexities of architecture-specific requirements, allowing FastChat to support a wide range of local and API-based models.

For information about serving models, see [Serving System](#3), and for model training, see [Training System](#6).

## Core Components Overview

The Model System consists of three primary components that work together to provide a unified interface:

```mermaid
flowchart TD
    subgraph ModelSystem["Model System"]
        MA["Model Adapter System"]
        CT["Conversation Templates"]
        MR["Model Registry"]
    end
    
    Client["Client Code"] --> ModelSystem
    MA --> |"load_model()"| Model["Model Instance"]
    CT --> |"get_conv_template()"| Prompt["Formatted Prompt"]
    MR --> |"get_model_info()"| Info["Model Information"]
    
    Model --> |"generate_stream()"| Response["Generated Text"]
    Prompt --> Response
```

Sources:
- [fastchat/model/model_adapter.py:97-149]()
- [fastchat/conversation.py:47-91]()
- [fastchat/model/model_registry.py:6-28]()

### 1. Model Adapter System
The Model Adapter System handles the loading and initialization of different model types. It uses a registration pattern to automatically match model paths to the appropriate architecture-specific adapter, handling quantization backends (AWQ, GPTQ, ExLlama) and device-specific optimizations. For details, see [Model Adapter](#2.1).

### 2. Conversation Templates
Conversation Templates define how to format prompts for each model type. Since different models require specific separators and role tags (e.g., `[INST]` for Llama 2 vs `<|im_start|>` for ChatML), this system ensures messages are structured correctly for the target architecture. For details, see [Conversation Templates](#2.2).

### 3. Model Registry
The Model Registry stores metadata about models, such as simple names, official links, and descriptions. This is primarily used for display purposes in the Web UI and Leaderboards. For details, see [Model Registry](#2.3).

## Model Adapter Architecture

The Model Adapter system is based on the `BaseModelAdapter` class, which provides default implementations for model and tokenizer loading using the Hugging Face `transformers` library.

```mermaid
classDiagram
    class BaseModelAdapter {
        +use_fast_tokenizer: bool
        +match(model_path: str) bool
        +load_model(model_path: str, from_pretrained_kwargs: dict) tuple
        +load_compress_model(model_path, device, torch_dtype, revision) tuple
        +get_default_conv_template(model_path: str) Conversation
    }
    
    BaseModelAdapter <|-- VicunaAdapter
    BaseModelAdapter <|-- ChatGLMAdapter
    BaseModelAdapter <|-- LlamaAdapter
    BaseModelAdapter <|-- PeftModelAdapter
    BaseModelAdapter <|-- GoogleT5Adapter
    BaseModelAdapter <|-- ChatGPTAdapter
    BaseModelAdapter <|-- ClaudeAdapter
    
    note for BaseModelAdapter "Default implementation that works with most HF models"
```

Sources:
- [fastchat/model/model_adapter.py:97-145]()

### Adapter Selection Logic
When `load_model` is called, the system uses `get_model_adapter(model_path)` to find the correct handler. It first attempts to match the `basename` of the path against registered adapters, falling back to the full path if no specific match is found.

Sources:
- [fastchat/model/model_adapter.py:157-172]()

## Model Loading Process

The `load_model` function in `fastchat/model/model_adapter.py` is the primary entry point for initializing models. It manages device mapping (CPU, CUDA, MPS, XPU, NPU) and integrates various quantization backends.

```mermaid
flowchart TD
    LoadModel["load_model()"] --> GetAdapter["get_model_adapter(model_path)"]
    GetAdapter --> HandleDevice["Configure device settings"]
    HandleDevice --> Optimization{"Optimization?"}
    
    Optimization -->|"8-bit"| Load8bit["adapter.load_compress_model()"]
    Optimization -->|"GPTQ"| LoadGPTQ["load_gptq_quantized()"]
    Optimization -->|"AWQ"| LoadAWQ["load_awq_quantized()"]
    Optimization -->|"Exllama"| LoadExllama["load_exllama_model()"]
    Optimization -->|"XFT"| LoadXFT["load_xft_model()"]
    Optimization -->|"None"| StandardLoad["adapter.load_model()"]
    
    Load8bit --> ReturnModel["Return model, tokenizer"]
    LoadGPTQ --> ReturnModel
    LoadAWQ --> ReturnModel
    LoadExllama --> ReturnModel
    LoadXFT --> ReturnModel
    StandardLoad --> ReturnModel
```

Sources:
- [fastchat/model/model_adapter.py:201-395]()

## Conversation Templates

The `Conversation` dataclass manages prompt construction. It uses a `SeparatorStyle` enum to determine how to join messages from different roles.

| Style | Description | Example Model |
|-------|-------------|---------------|
| `ADD_COLON_TWO` | Uses two different separators for User/Assistant | Vicuna v1.1 |
| `LLAMA2` | Implements the specific `[INST]` format | Llama-2-chat |
| `LLAMA3` | Implements header IDs and EOT tokens | Llama-3-instruct |
| `CHATML` | Standard ChatML format | Qwen, Mosaic MPT |

Sources:
- [fastchat/conversation.py:16-42]()
- [fastchat/conversation.py:47-91]()

## Model Registry

The registry is an `OrderedDict` of `ModelInfo` namedtuples. It distinguishes between local models (loaded via adapters) and API-based models (like OpenAI or Anthropic).

```python
ModelInfo = namedtuple("ModelInfo", ["simple_name", "link", "description"])
```

The registry includes entries for major model families including:
*   **OpenAI**: `gpt-4o`, `gpt-3.5-turbo` [fastchat/model/model_registry.py:45-54]()
*   **Meta**: `llama-3.2`, `llama-3.1` [fastchat/model/model_registry.py:77-90]()
*   **Google**: `gemini-1.5-pro`, `gemma-2` [fastchat/model/model_registry.py:94-109]()
*   **Anthropic**: `claude-3-5-sonnet`, `claude-3-opus` [fastchat/model/model_registry.py:157-167]()

Sources:
- [fastchat/model/model_registry.py:6-28]()

## Summary of Interaction

The following diagram illustrates the lifecycle of a model request within the system:

```mermaid
sequenceDiagram
    participant Client
    participant LoadFunc as load_model()
    participant Adapter as Model Adapter
    participant Templates as Conversation Templates
    participant Registry as Model Registry
    participant Model
    
    Client->>LoadFunc: load_model("lmsys/vicuna-7b-v1.5")
    LoadFunc->>LoadFunc: get_model_adapter("lmsys/vicuna-7b-v1.5")
    LoadFunc->>Adapter: VicunaAdapter.load_model()
    Adapter->>Model: AutoModelForCausalLM.from_pretrained()
    Model-->>Adapter: model instance
    Adapter-->>LoadFunc: model, tokenizer
    LoadFunc-->>Client: model, tokenizer
    
    Client->>Templates: get_conversation_template("vicuna_v1.1")
    Templates-->>Client: Conversation instance
    
    Client->>Registry: get_model_info("vicuna-7b-v1.5")
    Registry-->>Client: ModelInfo(simple_name, link, description)
```

Sources:
- [fastchat/model/model_adapter.py:201-395]()
- [fastchat/conversation.py:694-710]()
- [fastchat/model/model_registry.py:21-28]()

---

# Page: Model Adapter

# Model Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/awq.md](docs/awq.md)
- [docs/gptq.md](docs/gptq.md)
- [docs/xFasterTransformer.md](docs/xFasterTransformer.md)
- [fastchat/model/compression.py](fastchat/model/compression.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_chatglm.py](fastchat/model/model_chatglm.py)
- [fastchat/model/model_codet5p.py](fastchat/model/model_codet5p.py)
- [fastchat/model/model_falcon.py](fastchat/model/model_falcon.py)
- [fastchat/model/model_xfastertransformer.py](fastchat/model/model_xfastertransformer.py)
- [fastchat/model/monkey_patch_non_inplace.py](fastchat/model/monkey_patch_non_inplace.py)
- [fastchat/modules/awq.py](fastchat/modules/awq.py)
- [fastchat/modules/gptq.py](fastchat/modules/gptq.py)
- [fastchat/modules/xfastertransformer.py](fastchat/modules/xfastertransformer.py)
- [fastchat/train/llama_flash_attn_monkey_patch.py](fastchat/train/llama_flash_attn_monkey_patch.py)

</details>



The Model Adapter system is a core component of FastChat that provides a flexible interface for supporting different large language model (LLM) architectures and implementations. It enables FastChat to work with a wide variety of models by abstracting away model-specific details such as loading procedures, prompt formatting, and generation requirements.

## Purpose and Role

The Model Adapter pattern allows FastChat to:

1. Load different model architectures using a consistent interface.
2. Handle model-specific initialization requirements.
3. Apply the correct conversation template for each model.
4. Support various quantization and optimization techniques (AWQ, GPTQ, ExLlama).
5. Detect and use the proper generation function for each model architecture.

### Natural Language to Code Entity Mapping: Model Loading
The following diagram maps high-level model loading concepts to the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Request["Load Request"]
        Selection["Adapter Selection"]
        Quant["Quantization Backend"]
        Opt["Optimization"]
    end

    subgraph "Code Entity Space (fastchat/model/model_adapter.py)"
        LoadFn["load_model()"]
        GetAdapter["get_model_adapter()"]
        Registry["model_adapters (List)"]
        BaseAdapter["BaseModelAdapter"]
    end

    subgraph "Quantization & Optim Modules"
        AWQ["fastchat/modules/awq.py: load_awq_quantized()"]
        GPTQ["fastchat/modules/gptq.py: load_gptq_quantized()"]
        ExLlama["fastchat/modules/exllama.py: load_exllama_model()"]
        XFT["fastchat/modules/xfastertransformer.py: load_xft_model()"]
    end

    Request --> LoadFn
    LoadFn --> GetAdapter
    GetAdapter --> Registry
    Registry --> BaseAdapter
    
    LoadFn -- "if awq_config" --> AWQ
    LoadFn -- "if gptq_config" --> GPTQ
    LoadFn -- "if exllama_config" --> ExLlama
    LoadFn -- "if xft_config" --> XFT
```
Sources:
- [fastchat/model/model_adapter.py:149-172]()
- [fastchat/model/model_adapter.py:201-215]()
- [fastchat/modules/awq.py:1-5]()
- [fastchat/modules/gptq.py:29-31]()

## Core Components

### BaseModelAdapter
The `BaseModelAdapter` class [fastchat/model/model_adapter.py:97-145]() serves as the foundation for all model adapters. It provides default implementations for key methods:
*   `match(model_path)`: Returns `True` if the adapter can handle the given path [fastchat/model/model_adapter.py:102-103]().
*   `load_model(...)`: Uses Hugging Face `AutoModelForCausalLM` or `AutoModel` to load weights [fastchat/model/model_adapter.py:105-132]().
*   `load_compress_model(...)`: Interfaces with `fastchat/model/compression.py` for 8-bit weight compression [fastchat/model/model_adapter.py:134-141]().
*   `get_default_conv_template(...)`: Returns the default "one_shot" conversation template [fastchat/model/model_adapter.py:143-144]().

### Model Adapter Registry
FastChat maintains a global registry `model_adapters` [fastchat/model/model_adapter.py:149](). Adapters are added via `register_model_adapter(cls)` [fastchat/model/model_adapter.py:152-154](). 

The `get_model_adapter(model_path)` function performs the lookup [fastchat/model/model_adapter.py:158-172]():
1.  It first checks the basename of the model path against all registered adapters.
2.  If no match is found, it checks the full path.
3.  It prioritizes specific adapters over the `BaseModelAdapter`.

Sources:
- [fastchat/model/model_adapter.py:97-172]()
- [fastchat/model/compression.py:135-141]()

## Quantization and Backend Backends

FastChat supports multiple high-performance backends through the `load_model` function.

| Backend | Configuration Class | Loading Function |
| :--- | :--- | :--- |
| **AWQ** | `AWQConfig` [fastchat/modules/awq.py]() | `load_awq_quantized` [fastchat/model/model_adapter.py:269]() |
| **GPTQ** | `GptqConfig` [fastchat/modules/gptq.py:11-27]() | `load_gptq_quantized` [fastchat/model/model_adapter.py:262]() |
| **ExLlama** | `ExllamaConfig` [fastchat/modules/exllama.py]() | `load_exllama_model` [fastchat/model/model_adapter.py:276]() |
| **XFT** | `XftConfig` [fastchat/modules/xfastertransformer.py:6-16]() | `load_xft_model` [fastchat/model/model_adapter.py:283]() |

### Optimization & Device Specifics
*   **CPU Offloading**: Enabled via `cpu_offloading=True` in `load_model`. It requires 8-bit quantization and is currently restricted to Linux systems with CUDA devices [fastchat/model/model_adapter.py:175-198]().
*   **MPS (Metal Performance Shaders)**: For macOS, FastChat applies a monkey patch `replace_llama_attn_with_non_inplace_operations()` to avoid in-place operation bugs in the Llama implementation [fastchat/model/monkey_patch_non_inplace.py:117-119]().
*   **Flash Attention**: During training or specific inference paths, `replace_llama_attn_with_flash_attn()` is used to swap standard attention for the high-speed Flash Attention implementation [fastchat/train/llama_flash_attn_monkey_patch.py:97-108]().

Sources:
- [fastchat/model/model_adapter.py:175-283]()
- [fastchat/model/monkey_patch_non_inplace.py:1-120]()
- [fastchat/train/llama_flash_attn_monkey_patch.py:1-108]()

## Generation Functions
The system maps model architectures to specific streaming generation functions. This is handled by `get_generate_stream_function` [fastchat/model/model_adapter.py:404-485]().

### Natural Language to Code Entity Mapping: Inference Execution
This diagram shows how the system selects the correct execution path based on the loaded model type.

```mermaid
graph LR
    subgraph "Execution Logic"
        GetStream["get_generate_stream_function()"]
    end

    subgraph "Architecture-Specific Streams"
        GLM["generate_stream_chatglm"]
        Falcon["generate_stream_falcon"]
        XFT_Stream["generate_stream_xft"]
        CodeT5["generate_stream_codet5p"]
        Standard["generate_stream"]
    end

    subgraph "Files"
        F_GLM["fastchat/model/model_chatglm.py"]
        F_Falcon["fastchat/model/model_falcon.py"]
        F_XFT["fastchat/model/model_xfastertransformer.py"]
        F_T5["fastchat/model/model_codet5p.py"]
    end

    GetStream -- "ChatGLM" --> GLM
    GetStream -- "Falcon" --> Falcon
    GetStream -- "XFT" --> XFT_Stream
    GetStream -- "CodeT5" --> CodeT5
    GetStream -- "Default" --> Standard

    GLM --> F_GLM
    Falcon --> F_Falcon
    XFT_Stream --> F_XFT
    CodeT5 --> F_T5
```

Sources:
- [fastchat/model/model_adapter.py:404-485]()
- [fastchat/model/model_chatglm.py:66-74]()
- [fastchat/model/model_falcon.py:13-22]()
- [fastchat/model/model_xfastertransformer.py:9-17]()
- [fastchat/model/model_codet5p.py:14-22]()

## Data Flow: Model Initialization

The sequence of operations during model startup involves several layers of the adapter system:

1.  **Argument Parsing**: `add_model_args(parser)` adds CLI parameters like `--model-path`, `--load-8bit`, and backend configs [fastchat/model/model_adapter.py:488-618]().
2.  **Adapter Lookup**: `get_model_adapter(model_path)` identifies the correct `BaseModelAdapter` subclass [fastchat/model/model_adapter.py:220]().
3.  **Loading**: `load_model(...)` executes. It checks for specialized backends (GPTQ, AWQ, etc.). If none are specified, it calls `adapter.load_model(...)` [fastchat/model/model_adapter.py:201-395]().
4.  **Device Mapping**: The model is moved to the target device (e.g., `cuda`, `mps`, `cpu`). If multiple GPUs are present, `accelerate` handles the distribution [fastchat/model/model_adapter.py:321-365]().
5.  **Monkey Patching**: Architecture-specific patches (like Llama RoPE scaling or MPS fixes) are applied [fastchat/model/model_adapter.py:378-385]().

Sources:
- [fastchat/model/model_adapter.py:201-618]()
- [fastchat/model/monkey_patch_non_inplace.py:117-120]()

---

# Page: Conversation Templates

# Conversation Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/serve/cli.py](fastchat/serve/cli.py)
- [fastchat/serve/huggingface_api.py](fastchat/serve/huggingface_api.py)
- [fastchat/serve/inference.py](fastchat/serve/inference.py)
- [fastchat/serve/test_message.py](fastchat/serve/test_message.py)

</details>



## Purpose and Scope

This document explains Conversation Templates in FastChat, which are crucial for handling different model prompt formats. Conversation Templates standardize how user inputs are transformed into model-specific prompts, allowing FastChat to seamlessly work with a variety of language models regardless of their expected input format.

For information about the broader model system, see [Model System](#2). For specifics on Model Adapter implementation, see [Model Adapter](#2.1).

## Introduction to Conversation Templates

Conversation Templates solve a critical challenge in LLM development: different models expect different prompt formats. Some models require specific role names (like "USER" vs "Human"), system prompts, separators, or special tokens. Conversation Templates provide a unified way to define these formatting rules, enabling FastChat to automatically handle the conversion between a standard chat interface and model-specific prompts.

**Natural Language Space to Code Entity Space Mapping**
```mermaid
flowchart LR
    User["User Input"] --> Conv["Conversation Class"]
    Conv --> GetPrompt["get_prompt()"]
    GetPrompt --> ModelPrompt["Model-Specific Prompt (String)"]
    ModelPrompt --> LLM["Language Model (Inference)"]
    
    classDef entity font-family:monospace
    class Conv,GetPrompt entity
```

Sources: [fastchat/conversation.py:47-61](), [fastchat/model/model_adapter.py:143-144]()

## Conversation Template Architecture

Conversation Templates are implemented through the `Conversation` dataclass in FastChat. Each template integrates with the Model Adapter system to ensure the right template is used for each model.

```mermaid
flowchart TD
    subgraph "Template Registry"
        conv_templates["conv_templates registry<br>(Dict[str, Conversation])"]
    end
    
    subgraph "Model System"
        BaseModelAdapter["BaseModelAdapter"] --> |"get_default_conv_template()"| conv_templates
        BaseModelAdapter --> |"Instantiates"| Conversation["Conversation Dataclass"]
    end
    
    subgraph "Serving System"
        generate_stream["generate_stream()"] --> |"Uses Prompt String"| Conversation
        cli["serve.cli"] --> |"Calls"| get_conversation_template["get_conversation_template()"]
        huggingface_api["serve.huggingface_api"] --> |"Calls"| get_conversation_template
    end
    
    classDef codeEntity font-family:monospace
    class conv_templates,Conversation,BaseModelAdapter,get_conversation_template,generate_stream codeEntity
```

Sources: [fastchat/conversation.py:695-696](), [fastchat/model/model_adapter.py:397-401](), [fastchat/serve/inference.py:75-92](), [fastchat/serve/cli.py:36](), [fastchat/serve/huggingface_api.py:31]()

## The Conversation Class

The `Conversation` dataclass is the backbone of the template system, containing all the information needed to format prompts for a specific model.

```mermaid
classDiagram
    class Conversation {
        +name: str
        +system_template: str
        +system_message: str
        +system_message_vision: str
        +roles: Tuple[str]
        +messages: List[List[str]]
        +offset: int
        +sep_style: SeparatorStyle
        +sep: str
        +sep2: str
        +stop_str: Union[str, List[str]]
        +stop_token_ids: List[int]
        +max_image_size_mb: int
        +get_prompt() str
        +append_message(role, message)
        +update_last_message(message)
        +to_openai_api_messages()
        +copy()
    }
    
    class SeparatorStyle {
        <<enumeration>>
        ADD_COLON_SINGLE
        ADD_COLON_TWO
        ADD_COLON_SPACE_SINGLE
        NO_COLON_SINGLE
        NO_COLON_TWO
        ADD_NEW_LINE_SINGLE
        LLAMA2
        LLAMA3
        CHATGLM
        CHATML
        ...
    }
    
    Conversation --> SeparatorStyle
```

Sources: [fastchat/conversation.py:16-41](), [fastchat/conversation.py:47-75]()

### Key Components

1.  **Template Identification**:
    *   `name`: Uniquely identifies the template (e.g., "vicuna_v1.1") [fastchat/conversation.py:52]().
2.  **System Configuration**:
    *   `system_template`: Format for the system prompt (default: `"{system_message}"`) [fastchat/conversation.py:54]().
    *   `system_message`: The actual system message content [fastchat/conversation.py:56]().
3.  **Conversation Structure**:
    *   `roles`: Names of the participants (e.g., `("USER", "ASSISTANT")`) [fastchat/conversation.py:59]().
    *   `messages`: List of messages where each item is a `[role, message]` pair. Messages can be strings or tuples of `(string, List[image_url])` for multi-modal support [fastchat/conversation.py:60-62]().
4.  **Formatting Controls**:
    *   `sep_style`: Logic for combining messages, defined by `SeparatorStyle` [fastchat/conversation.py:66]().
    *   `sep` and `sep2`: Separator strings used between turns [fastchat/conversation.py:67-68]().
5.  **Multi-modal Support**:
    *   `IMAGE_PLACEHOLDER_STR`: A constant `$$<image>$$` used to denote image positions in the prompt [fastchat/conversation.py:44]().
    *   `max_image_size_mb`: Controls image resizing [fastchat/conversation.py:74]().

## Separator Styles

The `SeparatorStyle` enum defines the logic used in `get_prompt()` to concatenate roles and messages:

| Style | Logic Summary |
| :--- | :--- |
| `ADD_COLON_SINGLE` | `role + ": " + message + sep` [fastchat/conversation.py:79-89]() |
| `ADD_COLON_TWO` | Alternates `sep` and `sep2` between turns [fastchat/conversation.py:90-101]() |
| `LLAMA2` | Wraps system in `[INST] <<SYS>>` and user in `[INST]` [fastchat/conversation.py:148-163]() |
| `LLAMA3` | Uses `<|start_header_id|>{role}<|end_header_id|>` [fastchat/conversation.py:164-176]() |
| `CHATML` | Standard ChatML format with role headers [fastchat/conversation.py:28]() |

Sources: [fastchat/conversation.py:16-41](), [fastchat/conversation.py:76-328]()

## Using Conversation Templates

### Prompt Generation Workflow

The `get_prompt()` method iterates through `self.messages` and applies formatting based on `self.sep_style`.

```mermaid
flowchart TD
    Start["get_prompt()"] --> Sys["Format System Message"]
    Sys --> Loop["Iterate messages (role, message)"]
    Loop --> MultiModal{"Is message a tuple?"}
    MultiModal -- Yes --> Img["Prepend IMAGE_PLACEHOLDER_STR"]
    MultiModal -- No --> Style{"Check sep_style"}
    Img --> Style
    Style --> S1["ADD_COLON_SINGLE"]
    Style --> S2["LLAMA2"]
    Style --> S3["LLAMA3"]
    S1 --> Ret1["role + ': ' + message + sep"]
    S2 --> Ret2["[INST] + message"]
    S3 --> Ret3["header_id + role + eot_id"]
    Ret1 --> End["Return final string"]
    Ret2 --> End
    Ret3 --> End
```

Sources: [fastchat/conversation.py:76-176]()

### Practical Usage in Code

In `fastchat/serve/huggingface_api.py`, a template is retrieved and populated:

```python
# Build the prompt with a conversation template
conv = get_conversation_template(args.model_path)
conv.append_message(conv.roles[0], msg)
conv.append_message(conv.roles[1], None)
prompt = conv.get_prompt()
```

Sources: [fastchat/serve/huggingface_api.py:31-34]()

## Template Registry

FastChat maintains a global registry `conv_templates` and provides utility functions to manage it.

*   `conv_templates`: A dictionary mapping template names to `Conversation` objects [fastchat/conversation.py:696]().
*   `register_conv_template()`: Adds a new template to the registry [fastchat/conversation.py:698]().
*   `get_conv_template()`: Retrieves a deep copy of a template by name [fastchat/conversation.py:708]().

### Example: Vicuna v1.1 Template Definition
```python
register_conv_template(
    Conversation(
        name="vicuna_v1.1",
        system_message="A chat between a curious user and an artificial intelligence assistant. "
        "The assistant gives helpful, detailed, and polite answers to the user's questions.",
        roles=("USER", "ASSISTANT"),
        sep_style=SeparatorStyle.ADD_COLON_TWO,
        sep=" ",
        sep2="</s>",
    )
)
```

Sources: [fastchat/conversation.py:771-781]()

## Multi-Modal Support

The `Conversation` class handles images by detecting if a message is a tuple `(text, images)`. If images are present, it prepends the `IMAGE_PLACEHOLDER_STR` to the message text during prompt generation [fastchat/conversation.py:83-85]().

Sources: [fastchat/conversation.py:44](), [fastchat/conversation.py:83-86]()

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/model_support.md](docs/model_support.md)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_registry.py](fastchat/model/model_registry.py)

</details>



The Model Registry in FastChat is a lightweight system for maintaining metadata and descriptive information about the language models supported by the platform. It serves as a central repository for storing human-readable details such as simplified names, source links, and descriptions, bridging the gap between technical model identifiers and the user interface.

## Purpose and Scope

The Model Registry provides:

1.  **Model Identification**: Maps complex model paths (e.g., Hugging Face IDs) to human-readable names.
2.  **Model Attribution**: Stores URLs to original research papers or repositories for proper attribution.
3.  **UI Metadata**: Supplies the data displayed in the Chatbot Arena and Gradio web interfaces.
4.  **Classification**: Distinguishes between local models (run via FastChat workers) and API-based models (e.g., OpenAI, Anthropic).

This system works alongside the `Model Adapter` [fastchat/model/model_adapter.py:1-221]() and `Conversation Templates` [fastchat/conversation.py:1-695]() systems. While adapters handle loading and templates handle formatting, the registry manages the descriptive identity of the model.

Sources: [fastchat/model/model_registry.py:1-6](), [docs/model_support.md:1-30]()

## Core Components

The Model Registry is implemented in `fastchat/model/model_registry.py` using standard Python collections.

```mermaid
graph TD
    subgraph "Code Entity Space: fastchat/model/model_registry.py"
        A["model_info: OrderedDict"] --> B["ModelInfo: namedtuple"]
        B --> C["simple_name: str"]
        B --> D["link: str"]
        B --> E["description: str"]
        
        F["register_model_info()"] -->|Populates| A
        G["get_model_info()"] -->|Queries| A
    end

    subgraph "Natural Language Space"
        H["Human-Readable Name"] -.-> C
        I["Source URL"] -.-> D
        J["Model Capabilities"] -.-> E
    end
```

- **ModelInfo**: A `namedtuple` containing `simple_name`, `link`, and `description` [fastchat/model/model_registry.py:6]().
- **model_info**: A global `OrderedDict` that maps full model names/paths to their corresponding `ModelInfo` objects [fastchat/model/model_registry.py:9]().
- **register_model_info**: A helper function to populate the registry [fastchat/model/model_registry.py:12-19]().
- **get_model_info**: A retrieval function that returns a default entry if the model is not found [fastchat/model/model_registry.py:21-28]().

Sources: [fastchat/model/model_registry.py:6-28]()

## Implementation and Data Flow

The Model Registry acts as a metadata provider for the serving system and web interfaces.

```mermaid
sequenceDiagram
    participant UI as "Gradio Web Server"
    participant REG as "model_registry.py"
    participant ADAPT as "model_adapter.py"
    
    UI->>REG: get_model_info("gpt-4o-2024-05-13")
    REG-->>UI: returns ModelInfo("GPT-4o", "https://openai.com...", "The flagship model...")
    
    UI->>ADAPT: get_model_adapter("gpt-4o-2024-05-13")
    Note over ADAPT: Checks OPENAI_MODEL_LIST
    ADAPT-->>UI: returns OpenAIAdapter
```

### Local vs. API-Based Models
The registry handles both types of models identically for metadata purposes, but the `model_adapter.py` file maintains separate lists to determine execution logic:
- **API Models**: Identified via lists like `OPENAI_MODEL_LIST` [fastchat/model/model_adapter.py:70-94]() and `ANTHROPIC_MODEL_LIST` [fastchat/model/model_adapter.py:55-68]().
- **Local Models**: Handled via `BaseModelAdapter` subclasses that use `match()` logic on the model path [fastchat/model/model_adapter.py:97-103]().

Sources: [fastchat/model/model_adapter.py:55-94](), [fastchat/model/model_registry.py:45-54]()

## Model Registration

Models are added to the system by calling `register_model_info`. This function allows multiple "full names" (aliases or specific versions) to point to a single metadata entry.

```python
def register_model_info(
    full_names: List[str], simple_name: str, link: str, description: str
):
    info = ModelInfo(simple_name, link, description)

    for full_name in full_names:
        model_info[full_name] = info
```

### Example: Registering Llama 3.1
[fastchat/model/model_registry.py:76-90]()
```python
register_model_info(
    [
        "llama-3.2-vision-90b-instruct",
        "llama-3.1-405b-instruct",
        "llama-3.1-70b-instruct",
        "llama-3.1-8b-instruct",
    ],
    "Llama 3.1",
    "https://llama.meta.com/",
    "Open foundation and chat models by Meta",
)
```

Sources: [fastchat/model/model_registry.py:12-19](), [fastchat/model/model_registry.py:76-90]()

## API Reference

### `get_model_info(name: str) -> ModelInfo`
Retrieves metadata for a specific model string. If the name is not found in the `model_info` dict, it returns a placeholder `ModelInfo` asking the developer to register the description.

Sources: [fastchat/model/model_registry.py:21-28]()

### `ModelInfo` Namedtuple
| Field | Type | Description |
| :--- | :--- | :--- |
| `simple_name` | `str` | The display name used in UI dropdowns and headers. |
| `link` | `str` | URL to the model's source (Hugging Face, official blog, etc.). |
| `description` | `str` | A brief text summary of the model's architecture or purpose. |

Sources: [fastchat/model/model_registry.py:6]()

## Registry Table (Selected Models)

The registry contains hundreds of entries. Below is a subset illustrating how different model families are mapped.

| Full Names (Keys) | Simple Name | Source Link |
| :--- | :--- | :--- |
| `gpt-4o-2024-05-13`, `gpt-4o-mini...` | GPT-4o | [OpenAI](https://openai.com/index/hello-gpt-4o/) |
| `claude-3-5-sonnet-20240620` | Claude 3.5 | [Anthropic](https://www.anthropic.com/news/claude-3-5-sonnet) |
| `gemini-1.5-pro-api-0514`, `gemini-1.5-flash...` | Gemini | [Google DeepMind](https://deepmind.google/technologies/gemini/) |
| `qwen2.5-72b-instruct`, `qwen-max-0919` | Qwen Max | [Alibaba](https://help.aliyun.com/...) |
| `IEITYuan/Yuan2-2B-hf`, `IEITYuan/Yuan2-51B-hf` | IEIT-Yuan2 | [GitHub](https://github.com/IEIT-Yuan/Yuan-2.0) |

Sources: [fastchat/model/model_registry.py:31-211]()

---

# Page: Serving System

# Serving System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/cli.py](fastchat/serve/cli.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/huggingface_api.py](fastchat/serve/huggingface_api.py)
- [fastchat/serve/inference.py](fastchat/serve/inference.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/test_message.py](fastchat/serve/test_message.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



The FastChat Serving System provides the infrastructure to deploy, manage, and interact with large language models (LLMs) at scale. It enables hosting models as API services through a distributed architecture that supports features like model routing, load balancing, and streaming responses.

## Overview

The Serving System follows a controller-worker architecture that allows for efficient model deployment and scaling. It consists of several key components that work together to serve model inference requests:

```mermaid
graph TD
    subgraph "Presentation Layer"
        Client1["User/API Client"] --> API["openai_api_server.py"]
        Client2["User"] --> CLI["cli.py"]
    end
    
    subgraph "Coordination Layer"
        API --> Controller["controller.py"]
        CLI --> DirectLoading["inference.py"]
    end
    
    subgraph "Worker Layer"
        Controller --> MW1["model_worker.py"]
        Controller --> MW2["vllm_worker.py"]
        Controller --> MW3["multi_model_worker.py"]
        DirectLoading --> LocalModel["load_model"]
    end
    
    subgraph "Model Space"
        MW1 --> Model1["ModelAdapter"]
        MW2 --> Model2["AsyncLLMEngine"] 
        MW3 --> Model3["BaseModelWorker"]
    end
```

Sources:
- [fastchat/serve/controller.py:1-4]()
- [fastchat/serve/model_worker.py:1-3]()
- [fastchat/serve/vllm_worker.py:1-5]()
- [fastchat/serve/openai_api_server.py:1-9]()
- [fastchat/serve/cli.py:1-15]()

## Key Components

### Controller
The `Controller` serves as the central coordination unit. It manages a registry of available model workers and routes requests based on model availability and load. For details, see [Controller](#3.1).

Key features:
- Worker registration via `register_worker` [fastchat/serve/controller.py:75-102]().
- Health monitoring via `receive_heart_beat` [fastchat/serve/controller.py:209-217]().
- Request routing with `DispatchMethod` (LOTTERY, SHORTEST_QUEUE) [fastchat/serve/controller.py:34-45]().

```mermaid
classDiagram
    class Controller {
        +worker_info: Dict~str, WorkerInfo~
        +dispatch_method: DispatchMethod
        +register_worker(worker_name, check_heart_beat, worker_status, multimodal)
        +get_worker_address(model_name)
        +receive_heart_beat(worker_name, queue_length)
        +remove_stale_workers_by_expiration()
    }
    
    class WorkerInfo {
        +model_names: List~str~
        +speed: int
        +queue_length: int
        +last_heart_beat: float
    }
    
    Controller "1" --> "*" WorkerInfo : tracks
```

Sources:
- [fastchat/serve/controller.py:48-68]()
- [fastchat/serve/controller.py:156-207]()

### Model Workers
Model Workers are responsible for loading models and processing inference requests. FastChat supports multiple worker types to accommodate different inference engines. For details, see [Model Workers](#3.2).

- **ModelWorker**: The standard worker using Hugging Face Transformers [fastchat/serve/model_worker.py:38-65]().
- **VLLMWorker**: Optimized inference using the vLLM engine [fastchat/serve/vllm_worker.py:31-52]().

Sources:
- [fastchat/serve/model_worker.py:77-91]()
- [fastchat/serve/vllm_worker.py:15-18]()

### OpenAI API Server
The `openai_api_server.py` provides FastAPI endpoints compatible with the OpenAI API specification, including `/v1/chat/completions` and `/v1/embeddings` [fastchat/serve/openai_api_server.py:1-5](). For details, see [OpenAI API Server](#3.3).

```mermaid
flowchart TD
    Req["ChatCompletionRequest"] --> Server["openai_api_server.py"]
    Server --> Check["check_model()"]
    Check --> GetAddr["controller/get_worker_address"]
    GetAddr --> Forward["worker/worker_generate_stream"]
    Forward --> Resp["ChatCompletionResponse"]
```

Sources:
- [fastchat/serve/openai_api_server.py:142-152]()
- [fastchat/serve/openai_api_server.py:411-483]()

## Request Flow

The system handles requests by first resolving a worker address through the controller and then communicating directly with the model worker for generation.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as OpenAI API Server
    participant L as Controller
    participant W as Model Worker
    
    C->>S: POST /v1/chat/completions
    S->>L: GET /get_worker_address {model}
    L-->>S: return worker_addr
    S->>W: POST /worker_generate_stream
    W-->>S: yield {text, usage}
    S-->>C: stream SSE chunks
```

Sources:
- [fastchat/serve/openai_api_server.py:421-440]()
- [fastchat/serve/test_message.py:23-53]()

## Inference Process

The core generation logic resides in `inference.py`, which handles the token-by-token generation loop, logits processing, and stop sequence detection. For details, see [Inference Process](#3.4).

Key functions:
- `generate_stream`: The main generator function for model inference [fastchat/serve/inference.py:62-70]().
- `prepare_logits_processor`: Configures temperature, top-p, and penalties [fastchat/serve/inference.py:45-58]().

Sources:
- [fastchat/serve/inference.py:89-121]()
- [fastchat/serve/inference.py:185-193]()

## Command-Line Interface

The CLI provides a direct way to interact with models without the full distributed stack. It uses the `ChatIO` abstraction to handle input/output formatting [fastchat/serve/cli.py:36-40]().

- `SimpleChatIO`: Basic terminal I/O [fastchat/serve/cli.py:40-41]().
- `RichChatIO`: Enhanced terminal output using the `rich` library [fastchat/serve/cli.py:77-84]().

Sources:
- [fastchat/serve/cli.py:116-146]()
- [fastchat/serve/inference.py:337-340]()

---

# Page: Controller

# Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)

</details>



The Controller is a critical component of the FastChat serving system that manages distributed model workers. It serves as the central coordination point, routing client requests to appropriate model workers and providing essential management services like load balancing, worker registration, and health monitoring.

## Purpose and Responsibility

The Controller has several key responsibilities:

- **Worker management**: Tracking available model workers and their capabilities.
- **Request routing**: Directing client requests to appropriate model workers.
- **Load balancing**: Distributing workload efficiently across multiple workers.
- **Health monitoring**: Ensuring workers are healthy via a heartbeat mechanism.
- **Service discovery**: Providing clients with information about available models.

Sources: [fastchat/serve/controller.py:1-5]()

## Architecture Overview

The Controller maintains a registry of available workers, the models they serve, and their current status. It provides API endpoints for worker registration, model discovery, and request routing.

```mermaid
graph TD
    subgraph "Controller_System"
        C["Controller"] --> |"manages"| WR["worker_info: Dict[str, WorkerInfo]"]
        C --> |"provides"| API["FastAPI_Endpoints"]
        C --> |"monitors"| HB["heart_beat_thread"]
    end
    
    subgraph "Worker_Registry_Entities"
        WR --> WI["WorkerInfo (dataclass)"]
        WI --> |"contains"| MN["model_names: List[str]"]
        WI --> |"contains"| SP["speed: int"]
        WI --> |"contains"| QL["queue_length: int"]
        WI --> |"contains"| CHB["check_heart_beat: bool"]
        WI --> |"contains"| LHB["last_heart_beat: float"]
    end
    
    subgraph "FastAPI_Routes"
        API --> REG["/register_worker"]
        API --> LM["/list_models"]
        API --> GWA["/get_worker_address"]
        API --> RHB["/receive_heart_beat"]
        API --> WGS["/worker_generate_stream"]
    end
    
    HB --> |"calls"| HBC["heart_beat_controller"]
    HBC --> |"invokes"| RSW["remove_stale_workers_by_expiration"]
    RSW --> |"cleans"| WR
```

Diagram: Controller System Components and Code Entities

Sources: [fastchat/serve/controller.py:48-56](), [fastchat/serve/controller.py:64-73](), [fastchat/serve/controller.py:285-346]()

## Communication Flow

The Controller sits between clients and model workers. It receives requests from clients, determines which worker should handle the request, and forwards the request to that worker.

```mermaid
sequenceDiagram
    participant Client
    participant Controller
    participant ModelWorker

    ModelWorker->>Controller: POST /register_worker
    Controller-->>ModelWorker: HTTP 200 OK

    loop Every WORKER_HEART_BEAT_INTERVAL
        ModelWorker->>Controller: POST /receive_heart_beat (queue_length)
        Controller-->>ModelWorker: HTTP 200 OK
    end

    Client->>Controller: POST /list_models
    Controller-->>Client: ["vicuna-7b", "llama-2-7b"]

    Client->>Controller: POST /worker_generate_stream (model="vicuna-7b")
    Controller->>Controller: get_worker_address("vicuna-7b")
    Controller->>ModelWorker: POST /worker_generate_stream (params)
    
    loop Streaming
        ModelWorker-->>Controller: Chunked Data
        Controller-->>Client: Chunked Data
    end
```

Diagram: Controller Communication Flow and API Routes

Sources: [fastchat/serve/controller.py:258-282](), [fastchat/serve/model_worker.py:101-102](), [fastchat/constants.py:61]()

## Worker Registry and Management

The Controller maintains a registry of workers using a dictionary `self.worker_info` that maps worker addresses to `WorkerInfo` objects. Each `WorkerInfo` object contains details about the worker's state and capabilities.

```python
@dataclasses.dataclass
class WorkerInfo:
    model_names: List[str]
    speed: int
    queue_length: int
    check_heart_beat: bool
    last_heart_beat: str
    multimodal: bool
```

The `register_worker` method adds new workers to the registry or updates existing worker information. When a worker registers, the Controller can optionally call `get_worker_status` to retrieve its current status via the worker's `/worker_get_status` endpoint.

Sources: [fastchat/serve/controller.py:48-56](), [fastchat/serve/controller.py:75-102](), [fastchat/serve/controller.py:104-115]()

## Heartbeat Mechanism

To ensure worker availability, the Controller implements a heartbeat mechanism. Workers (subclasses of `BaseModelWorker`) periodically send heartbeat messages via `send_heart_beat`.

1.  **Thread Initialization**: The `Controller` starts a `heart_beat_thread` targeting `heart_beat_controller`.
2.  **Stale Worker Expiration**: Every `CONTROLLER_HEART_BEAT_EXPIRATION` seconds (default 90s), the controller calls `remove_stale_workers_by_expiration`.
3.  **Removal Logic**: Any worker whose `last_heart_beat` is older than the expiration threshold is deleted from `self.worker_info`.

Sources: [fastchat/serve/controller.py:58-62](), [fastchat/serve/controller.py:70-73](), [fastchat/serve/controller.py:219-227](), [fastchat/constants.py:58-60]()

## Dispatch Methods

The Controller supports two methods for dispatching requests to workers, defined in the `DispatchMethod` Enum:

### 1. Lottery (`DispatchMethod.LOTTERY`)
Selects workers probabilistically based on their reported processing speed. 
- It filters workers supporting the requested `model_name`.
- It normalizes their speeds to create a probability distribution.
- It uses `np.random.choice` to select a worker.

### 2. Shortest Queue (`DispatchMethod.SHORTEST_QUEUE`)
Selects the worker with the lowest effective queue length.
- The metric used is `worker_info.queue_length / worker_info.speed`.
- It uses `np.argmin` to find the worker with the minimum ratio.
- It proactively increments the `queue_length` of the selected worker to account for the incoming request before the next heartbeat.

Sources: [fastchat/serve/controller.py:34-46](), [fastchat/serve/controller.py:156-207]()

## REST API Endpoints

The Controller is implemented as a FastAPI application with the following key endpoints:

| Endpoint | Method | Function | Description |
| :--- | :--- | :--- | :--- |
| `/register_worker` | POST | `register_worker` | Called by workers during startup to join the cluster. |
| `/get_worker_address` | POST | `get_worker_address` | Returns a single worker address based on the dispatch method. |
| `/list_models` | POST | `list_models` | Returns a list of all unique model names available. |
| `/receive_heart_beat` | POST | `receive_heart_beat` | Updates `last_heart_beat` and `queue_length` for a worker. |
| `/worker_generate_stream` | POST | `worker_generate_stream` | Proxies a streaming generation request to a selected worker. |

Sources: [fastchat/serve/controller.py:285-346]()

## Error Handling

The Controller uses specific error codes defined in `fastchat.constants.ErrorCode` for common failure scenarios:

- **`CONTROLLER_NO_WORKER` (50005)**: Returned when `get_worker_address` fails to find any worker serving the requested model.
- **`CONTROLLER_WORKER_TIMEOUT` (50006)**: Returned when the proxied request to a model worker exceeds `WORKER_API_TIMEOUT`.

Sources: [fastchat/serve/controller.py:229-243](), [fastchat/constants.py:91-92]()

## Execution

The controller is typically launched via the command line. It parses arguments such as `--dispatch-method` and `--port`.

```python
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", type=str, default="localhost")
    parser.add_argument("--port", type=int, default=21001)
    parser.add_argument("--dispatch-method", type=str, choices=["lottery", "shortest_queue"], default="shortest_queue")
    args = parser.parse_argument()
    
    controller = Controller(args.dispatch_method)
    uvicorn.run(app, host=args.host, port=args.port)
```

Sources: [fastchat/serve/controller.py:353-389]()

---

# Page: Model Workers

# Model Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [docs/commands/webserver.md](docs/commands/webserver.md)
- [docs/dashinfer_integration.md](docs/dashinfer_integration.md)
- [docs/exllama_v2.md](docs/exllama_v2.md)
- [docs/lightllm_integration.md](docs/lightllm_integration.md)
- [docs/mlx_integration.md](docs/mlx_integration.md)
- [fastchat/model/model_exllama.py](fastchat/model/model_exllama.py)
- [fastchat/modules/exllama.py](fastchat/modules/exllama.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/base_model_worker.py](fastchat/serve/base_model_worker.py)
- [fastchat/serve/call_monitor.py](fastchat/serve/call_monitor.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/dashinfer_worker.py](fastchat/serve/dashinfer_worker.py)
- [fastchat/serve/huggingface_api_worker.py](fastchat/serve/huggingface_api_worker.py)
- [fastchat/serve/lightllm_worker.py](fastchat/serve/lightllm_worker.py)
- [fastchat/serve/mlx_worker.py](fastchat/serve/mlx_worker.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/multi_model_worker.py](fastchat/serve/multi_model_worker.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/register_worker.py](fastchat/serve/register_worker.py)
- [fastchat/serve/sglang_worker.py](fastchat/serve/sglang_worker.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)
- [tests/test_openai_vision_api.py](tests/test_openai_vision_api.py)

</details>



## Purpose and Scope

Model Workers are the execution engine of the FastChat distributed serving system. They are responsible for loading LLMs, managing GPU/CPU memory, and performing inference (text generation and embedding). Each worker registers itself with a central **Controller**, which then dispatches incoming requests to the appropriate worker based on model availability and current load.

This page details the implementation of the `BaseModelWorker` and its various specialized subclasses including `ModelWorker` (Hugging Face), `VLLMWorker`, `SGLangWorker`, `MLXWorker`, `LightLLMWorker`, `DashInferWorker`, `MultiModelWorker`, and `HuggingFaceAPIWorker`.

## Architecture and Data Flow

Model Workers operate as standalone FastAPI services. They maintain a persistent connection with the `Controller` through a heartbeat mechanism and use semaphores to manage local concurrency.

### System Interaction and Code Entities

The following diagram maps the logical components of the serving system to specific code entities and classes.

```mermaid
graph TD
    subgraph "Coordination Layer"
        CTRL["Controller<br/>(fastchat.serve.controller.Controller)"]
    end

    subgraph "Worker Layer (Code Entities)"
        BASE["BaseModelWorker<br/>(fastchat.serve.base_model_worker.BaseModelWorker)"]
        
        MW["Standard Worker<br/>(fastchat.serve.model_worker.ModelWorker)"]
        VW["vLLM Worker<br/>(fastchat.serve.vllm_worker.VLLMWorker)"]
        SW["SGLang Worker<br/>(fastchat.serve.sglang_worker.SGLWorker)"]
        HW["HF API Worker<br/>(fastchat.serve.huggingface_api_worker.HuggingfaceApiWorker)"]
        MMW["Multi-Model Worker<br/>(fastchat.serve.multi_model_worker.ModelWorker)"]
    end

    subgraph "Inference Engines"
        HF_INF["HuggingFace Transformers<br/>(fastchat.serve.inference.generate_stream)"]
        VLLM_ENG["vLLM AsyncLLMEngine"]
        SGL_RUN["SGLang Runtime"]
    end

    CTRL -- "Dispatch /worker_generate_stream" --> BASE
    BASE <|-- MW
    BASE <|-- VW
    BASE <|-- SW
    BASE <|-- HW

    MW --> HF_INF
    VW --> VLLM_ENG
    SW --> SGL_RUN
```
Sources: [fastchat/serve/base_model_worker.py:27-38](), [fastchat/serve/model_worker.py:38-65](), [fastchat/serve/vllm_worker.py:31-52](), [fastchat/serve/sglang_worker.py:43-67](), [fastchat/serve/controller.py:64-68]()

## Core Implementation: BaseModelWorker

The `BaseModelWorker` class defines the interface and common lifecycle management for all workers.

### Key Lifecycle Functions
- **`init_heart_beat()`**: Starts a daemon thread `heart_beat_worker` that periodically notifies the controller [fastchat/serve/base_model_worker.py:80-87]().
- **`register_to_controller()`**: Sends a POST request to `/register_worker` with the worker's address and status [fastchat/serve/base_model_worker.py:89-100]().
- **`get_queue_length()`**: Calculates load by checking the `asyncio.Semaphore` value and the number of waiters [fastchat/serve/base_model_worker.py:131-143]().

### API Endpoints
Every worker exposes the following standard routes via FastAPI:
- `POST /worker_generate_stream`: Primary entry point for streaming inference [fastchat/serve/base_model_worker.py:196-202]().
- `POST /worker_get_embeddings`: Endpoint for vector generation [fastchat/serve/base_model_worker.py:214-220]().
- `POST /worker_get_status`: Returns model names and current queue length [fastchat/serve/base_model_worker.py:223-225]().

Sources: [fastchat/serve/base_model_worker.py:27-178](), [fastchat/serve/base_model_worker.py:196-235]()

## Specialized Worker Types

### 1. ModelWorker (Standard Hugging Face)
The default worker for loading models using the `transformers` library. It uses `load_model` from the adapter system to initialize weights [fastchat/serve/model_worker.py:77-91]().
- **Generation**: Calls `generate_stream_func` (typically `fastchat.serve.inference.generate_stream`) [fastchat/serve/model_worker.py:96]().
- **Embeddings**: Implements logic to extract hidden states from BERT, T5, Llama, and ChatGLM architectures [fastchat/serve/model_worker.py:151-176]().

### 2. VLLMWorker
Optimized for high-throughput serving using the vLLM engine.
- **Implementation**: Wraps `vllm.AsyncLLMEngine` [fastchat/serve/vllm_worker.py:15-41]().
- **Logic**: Converts FastChat parameters into `vllm.SamplingParams` and iterates over the `results_generator` [fastchat/serve/vllm_worker.py:106-121]().

### 3. SGLangWorker
Designed for complex prompting and multimodal support.
- **Multimodal**: Detects multimodal models and handles image data by splitting prompts at `IMAGE_PLACEHOLDER_STR` [fastchat/serve/sglang_worker.py:114-126]().
- **Runtime**: Uses `sglang.Runtime` to execute a defined `pipeline` function [fastchat/serve/sglang_worker.py:33-40]().

### 4. MultiModelWorker
Allows running multiple models (e.g., different LoRA adapters) on a single worker instance, sharing the same GPU memory and semaphore [fastchat/serve/multi_model_worker.py:1-13]().
- **Mapping**: Maintains a `worker_map` to route requests to the correct sub-worker based on the `model` parameter in the payload [fastchat/serve/multi_model_worker.py:68-101]().

### 5. HuggingFaceAPIWorker
A "proxy" worker that does not load local weights but instead calls the Hugging Face Inference Endpoints.
- **Implementation**: Uses `huggingface_hub.InferenceClient` [fastchat/serve/huggingface_api_worker.py:157-160]().
- **Logic**: Translates FastChat parameters into Hugging Face API `gen_kwargs` [fastchat/serve/huggingface_api_worker.py:51-80]().

### 6. Other Engines
- **MLXWorker**: Optimized for Apple Silicon using the MLX framework.
- **LightLLMWorker**: Integration with the LightLLM inference engine.
- **DashInferWorker**: Integration with Alibaba's DashInfer.

Sources: [fastchat/serve/model_worker.py:38-65](), [fastchat/serve/vllm_worker.py:31-52](), [fastchat/serve/sglang_worker.py:43-67](), [fastchat/serve/multi_model_worker.py:14-23](), [fastchat/serve/huggingface_api_worker.py:90-115]()

## Inference Data Flow

The following diagram illustrates the internal processing of an inference request within a standard `ModelWorker`.

```mermaid
sequenceDiagram
    participant API as "FastAPI Endpoint"
    participant MW as "ModelWorker"
    participant SEM as "asyncio.Semaphore"
    participant INF as "fastchat.serve.inference"

    API->>MW: worker_generate_stream(params)
    MW->>SEM: acquire()
    activate SEM
    MW->>MW: generate_stream_gate(params)
    MW->>INF: generate_stream(model, tokenizer, params, ...)
    
    loop Token Generation
        INF-->>MW: yield output_dict
        MW-->>API: yield json_chunk
    end

    MW->>SEM: release()
    deactivate SEM
```
Sources: [fastchat/serve/base_model_worker.py:196-202](), [fastchat/serve/model_worker.py:104-132](), [fastchat/serve/inference.py:59]()

## Worker Comparison Table

| Worker Type | Backend Engine | Primary Use Case | Key Class |
| :--- | :--- | :--- | :--- |
| **Standard** | Transformers | General purpose, research | `ModelWorker` |
| **vLLM** | vLLM | High-throughput production | `VLLMWorker` |
| **SGLang** | SGLang | Complex prompts, Multimodal | `SGLWorker` |
| **Multi-Model** | Transformers | Serving LoRA adapters | `ModelWorker` (sub-instances) |
| **HF API** | Remote API | Proxying to HF Endpoints | `HuggingfaceApiWorker` |

Sources: [fastchat/serve/model_worker.py:38](), [fastchat/serve/vllm_worker.py:31](), [fastchat/serve/sglang_worker.py:43](), [fastchat/serve/multi_model_worker.py:60](), [fastchat/serve/huggingface_api_worker.py:90]()

## Configuration and Launching

Workers are typically launched via the module interface. For example, to launch a standard worker:

```bash
python3 -m fastchat.serve.model_worker --model-path /path/to/weights --controller-address http://localhost:21001 --worker-address http://localhost:21002
```

### Critical CLI Arguments
- `--limit-worker-concurrency`: Sets the semaphore value to prevent OOM [fastchat/serve/model_worker.py:72]().
- `--no-register`: Prevents the worker from contacting the controller (used for debugging) [fastchat/serve/model_worker.py:101]().
- `--conv-template`: Overrides the default conversation template for the model [fastchat/serve/model_worker.py:60]().

Sources: [fastchat/serve/model_worker.py:38-65](), [docs/commands/webserver.md:21-27]()

---

# Page: OpenAI API Server

# OpenAI API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [docs/langchain_integration.md](docs/langchain_integration.md)
- [docs/openai_api.md](docs/openai_api.md)
- [fastchat/__init__.py](fastchat/__init__.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/api_provider.py](fastchat/serve/api_provider.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)
- [playground/test_embedding/test_classification.py](playground/test_embedding/test_classification.py)
- [playground/test_embedding/test_semantic_search.py](playground/test_embedding/test_semantic_search.py)
- [playground/test_embedding/test_sentence_similarity.py](playground/test_embedding/test_sentence_similarity.py)
- [pyproject.toml](pyproject.toml)
- [tests/launch_openai_api_test_server.py](tests/launch_openai_api_test_server.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_openai_api.py](tests/test_openai_api.py)

</details>



The OpenAI API Server provides a RESTful API interface that is compatible with the OpenAI API specification, enabling applications to interact with FastChat's language models using the same interface as OpenAI's services. This server acts as a bridge between client applications and FastChat's model workers, translating standard API requests into FastChat's internal protocol.

For information about the overall serving system architecture, see [Serving System](#3). For details about model workers that handle inference, see [Model Workers](#3.2).

## Architecture Overview

The OpenAI API Server is a FastAPI-based service that implements OpenAI-compatible endpoints for chat completions, text completions, and embeddings. It serves as a translation layer that converts OpenAI API format requests to FastChat's internal format and routes them to appropriate model workers via the controller.

```mermaid
graph TD
    subgraph "Client_Applications"
        C1["OpenAI Python SDK"]
        C2["cURL/HTTP Clients"]
        C3["LangChain"]
    end

    subgraph "FastChat_OpenAI_API_Server"
        API["openai_api_server.py\n(FastAPI app)"]
        Auth["check_api_key"]
        Validation["check_requests"]
        Conv["get_conv"]
        GenParams["get_gen_params"]
    end

    subgraph "FastChat_Core"
        Controller["fastchat.serve.controller"]
        ModelWorker["fastchat.serve.model_worker"]
    end

    C1 --> API
    C2 --> API
    C3 --> API
    
    API --> Auth
    Auth --> Validation
    Validation --> Conv
    Conv --> GenParams
    GenParams --> Controller
    
    Controller --> ModelWorker
    ModelWorker --> API
    
    classDef server fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class API,Auth,Validation,ER,Conv server;
```

**Diagram: OpenAI API Server within FastChat Architecture**

Sources: [fastchat/serve/openai_api_server.py:1-9](), [docs/openai_api.md:1-9](), [fastchat/serve/openai_api_server.py:103-104]()

## Supported API Endpoints

The server implements three main OpenAI-compatible API endpoints using the `fastapi` framework:

| Endpoint | Route | Description | Implementation |
|----------|-------|-------------|---------------|
| Chat Completions | `/v1/chat/completions` | Generates conversational responses | [fastchat/serve/openai_api_server.py:411-483]() |
| Completions | `/v1/completions` | Generates text completions | [fastchat/serve/openai_api_server.py:542-618]() |
| Embeddings | `/v1/embeddings` | Creates vector representations of text | [fastchat/serve/openai_api_server.py:706-751]() |
| Model List | `/v1/models` | Lists available models from the controller | [fastchat/serve/openai_api_server.py:397-408]() |

The API Server also provides additional endpoints for utility and extended functionality:

| Endpoint | Route | Description | Implementation |
|----------|-------|-------------|---------------|
| Token Check | `/api/v1/token_check` | Checks token counts for prompts against model context limits | [fastchat/serve/openai_api_server.py:766-798]() |
| Custom Chat Completions | `/api/v1/chat/completions` | Extended chat completions with internal FastChat protocol | [fastchat/serve/openai_api_server.py:801-872]() |

Sources: [fastchat/serve/openai_api_server.py:3-5](), [fastchat/serve/openai_api_server.py:397-408](), [fastchat/serve/openai_api_server.py:411-483](), [fastchat/serve/openai_api_server.py:542-618](), [fastchat/serve/openai_api_server.py:706-751]()

## Request Lifecycle

The server follows a specific sequence to process requests, involving model discovery via the controller and parameter translation.

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "openai_api_server.py"
    participant Controller as "controller.py"
    participant ModelWorker as "model_worker.py"
    
    Client->>APIServer: POST /v1/chat/completions
    Note over APIServer: check_api_key()
    APIServer->>Controller: GET /get_worker_address
    Controller-->>APIServer: Return worker_addr
    
    APIServer->>ModelWorker: GET /worker_get_conv_template
    ModelWorker-->>APIServer: Return Conversation Template
    
    APIServer->>APIServer: get_gen_params()
    Note over APIServer: Construct prompt using Conversation.get_prompt()
    
    alt Stream=True
        APIServer->>ModelWorker: POST /worker_generate_stream
        loop Token Generation
            ModelWorker-->>APIServer: Stream chunks
            APIServer-->>Client: ChatCompletionStreamResponse
        end
    else Stream=False
        APIServer->>ModelWorker: POST /worker_generate
        ModelWorker-->>APIServer: Return text
        APIServer-->>Client: ChatCompletionResponse
    end
```

**Diagram: Request Flow Through OpenAI API Server**

Sources: [fastchat/serve/openai_api_server.py:411-483](), [fastchat/serve/openai_api_server.py:486-539](), [fastchat/serve/openai_api_server.py:387-394]()

## Key Implementation Components

### Protocol Schemas

FastChat defines OpenAI-compatible data structures using Pydantic in `fastchat.protocol.openai_api_protocol`.

| Schema | Purpose | Key Fields |
|--------|---------|------------|
| `ChatCompletionRequest` | Input for chat endpoint | `model`, `messages`, `temperature`, `stream` |
| `ChatCompletionResponse` | Output for non-streaming chat | `id`, `choices` (List of `ChatCompletionResponseChoice`), `usage` |
| `CompletionRequest` | Input for text completion | `model`, `prompt`, `max_tokens`, `logprobs` |
| `EmbeddingsRequest` | Input for embedding endpoint | `model`, `input` |
| `UsageInfo` | Token usage statistics | `prompt_tokens`, `total_tokens`, `completion_tokens` |

Sources: [fastchat/protocol/openai_api_protocol.py:58-75](), [fastchat/protocol/openai_api_protocol.py:88-95](), [fastchat/protocol/openai_api_protocol.py:151-169](), [fastchat/protocol/openai_api_protocol.py:45-49]()

### Authentication and Security

The server implements an optional API key check using FastAPI's `HTTPBearer` security dependency.

*   **`AppSettings`**: A `BaseSettings` class that holds `controller_address` and `api_keys` [fastchat/serve/openai_api_server.py:97-101]().
*   **`check_api_key`**: Validates the `Authorization: Bearer <token>` header against the configured keys [fastchat/serve/openai_api_server.py:109-129]().

### Request Validation and Prompt Construction

1.  **`check_model`**: Queries the controller's `/list_models` endpoint to ensure the requested model is currently registered and available [fastchat/serve/openai_api_server.py:142-152]().
2.  **`check_requests`**: Validates parameters like `temperature` (must be between 0 and 2) and `top_p` (must be between 0 and 1) [fastchat/serve/openai_api_server.py:180-225]().
3.  **`get_gen_params`**: This function is the core of the translation layer. It converts the list of `messages` into a single string prompt using the model's conversation template and packages generation settings into a dictionary for the model worker [fastchat/serve/openai_api_server.py:266-364]().

### Embedding Generation

The server handles embedding requests by batching inputs based on the `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` environment variable (defaulting to `WORKER_API_EMBEDDING_BATCH_SIZE`) to prevent Out-Of-Memory (OOM) errors [fastchat/serve/openai_api_server.py:706-751]().

Sources: [fastchat/serve/openai_api_server.py:31-32](), [fastchat/serve/openai_api_server.py:734-738]()

## LangChain Integration

The server's strict adherence to the OpenAI protocol allows it to serve as a drop-in replacement for LangChain's `ChatOpenAI` and `OpenAIEmbeddings` classes.

**Configuration for LangChain:**
*   Set `OPENAI_API_BASE` to `http://localhost:8000/v1` [docs/langchain_integration.md:38]().
*   Set `OPENAI_API_KEY` to `EMPTY` (or your configured key) [docs/langchain_integration.md:44]().

When using LangChain, model workers can be launched with "faux" OpenAI names (e.g., `gpt-3.5-turbo`) to satisfy LangChain's default requirements while actually running local models like Vicuna [docs/langchain_integration.md:22-23]().

Sources: [docs/langchain_integration.md:1-91](), [docs/openai_api.md:127-128]()

## Deployment and Configuration

### Execution
The server is typically launched after the controller and model workers:
```bash
python3 -m fastchat.serve.openai_api_server --host localhost --port 8000
```
Sources: [docs/openai_api.md:29](), [fastchat/serve/openai_api_server.py:8-9]()

### Key Command Line Arguments
*   `--controller-address`: URL of the controller [fastchat/serve/openai_api_server.py:887]().
*   `--api-keys`: Comma-separated list of valid tokens [fastchat/serve/openai_api_server.py:910]().
*   `--ssl`: Enables HTTPS support [fastchat/serve/openai_api_server.py:915]().

### Environment Variables
*   `FASTCHAT_WORKER_API_TIMEOUT`: Adjusts the `aiohttp` timeout (default 100s) for slow hardware [docs/openai_api.md:132-137]().
*   `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE`: Limits embedding batch size [docs/openai_api.md:139-144]().

Sources: [fastchat/serve/openai_api_server.py:925-940](), [docs/openai_api.md:130-145]()

---

# Page: Inference Process

# Inference Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/serve/cli.py](fastchat/serve/cli.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/huggingface_api.py](fastchat/serve/huggingface_api.py)
- [fastchat/serve/inference.py](fastchat/serve/inference.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/test_message.py](fastchat/serve/test_message.py)

</details>



This page documents the core inference pipeline in FastChat, which transforms user prompts into model-generated responses. It covers the token generation process, parameter handling, stop sequence detection, hardware-specific optimizations, and the `ChatIO` abstraction.

## Overview

The inference process in FastChat is designed to efficiently generate text from Large Language Models (LLMs) while providing a streaming response experience. It handles parameter processing, tokenization, incremental generation, and resource cleanup.

```mermaid
flowchart TD
    A["User Input (via ChatIO/API)"] --> B["Parameter Processing"]
    B --> C["Input Tokenization"]
    C --> D["Token Generation Loop (generate_stream)"]
    D --> E["Output Streaming"]
    E --> F["Resource Cleanup (GC/Cache)"]
    
    D -->|"Each Token"| G["Logits Processing (prepare_logits_processor)"]
    G --> H["Token Sampling (Greedy/Multinomial)"]
    H --> I["Check Stop Conditions (stop_str/stop_token_ids)"]
    I -->|"Continue"| D
    I -->|"Stop"| E
```

Sources:
- [fastchat/serve/inference.py:61-317]()
- [fastchat/serve/model_worker.py:104-144]()
- [fastchat/serve/cli.py:40-151]()

## Core Generation Stream Function

The primary entry point for inference is the `generate_stream` function. It supports both encoder-decoder (e.g., T5) and decoder-only (e.g., LLaMA) architectures.

### Function Signature
[fastchat/serve/inference.py:61-70]()
```python
@torch.inference_mode()
def generate_stream(
    model,
    tokenizer,
    params: Dict,
    device: str,
    context_len: int,
    stream_interval: int = 2,
    judge_sent_end: bool = False,
):
```

### Generation Parameters
Parameters are extracted from the `params` dictionary and used to configure the pipeline:

| Parameter | Description | Default | Source |
|-----------|-------------|---------|--------|
| `temperature` | Randomness control (higher = more creative) | 1.0 | [inference.py:77]() |
| `repetition_penalty` | Penalizes repeated tokens | 1.0 | [inference.py:78]() |
| `top_p` | Nucleus sampling threshold | 1.0 | [inference.py:79]() |
| `top_k` | Top-K sampling filter (-1 to disable) | -1 | [inference.py:80]() |
| `max_new_tokens` | Limit for generated output | 256 | [inference.py:81]() |
| `stop` | Custom stop strings | None | [inference.py:84]() |
| `stop_token_ids` | List of token IDs that trigger stop | `[eos_token_id]` | [inference.py:85-87]() |

Sources:
- [fastchat/serve/inference.py:74-92]()

## Logits Processing and Sampling

FastChat utilizes `transformers` logits processors to warp the model's output distribution before sampling.

```mermaid
flowchart LR
    subgraph "prepare_logits_processor"
    A["Raw Logits"] --> B["TemperatureLogitsWarper"]
    B --> C["RepetitionPenaltyLogitsProcessor"]
    C --> D["TopPLogitsWarper"]
    D --> E["TopKLogitsWarper"]
    end
    
    E --> F{"Greedy?"}
    F -->|"temp < 1e-5"| G["torch.topk(1)"]
    F -->|"temp >= 1e-5"| H["torch.multinomial"]
    G & H --> I["Next Token"]
```

The system includes a hardware-specific branch for **MPS (Metal Performance Shaders)**: if the device is `mps`, logits are moved to the CPU for sampling to avoid backend bugs [fastchat/serve/inference.py:181-183]().

Sources:
- [fastchat/serve/inference.py:45-58]()
- [fastchat/serve/inference.py:172-192]()

## Token Generation Pipeline

The generation loop manages the KV-cache (`past_key_values`) to optimize performance.

1.  **Prefill Phase**: The model processes the entire prompt in one forward pass to initialize the KV-cache [fastchat/serve/inference.py:123-144]().
2.  **Decoding Phase**: Tokens are generated one by one. If an interruption occurs (e.g., `sent_interrupt`), the cache is cleared and the sequence is re-processed [fastchat/serve/inference.py:145-170]().
3.  **Stop Sequence Detection**:
    *   **Token-based**: Checks if the generated ID is in `stop_token_ids` [fastchat/serve/inference.py:218-220]().
    *   **String-based**: Decodes the trailing window of generated text to check for custom `stop_str` [fastchat/serve/inference.py:230-259](). It uses `is_partial_stop` to avoid yielding text that might be part of a stop sequence [fastchat/serve/inference.py:252]().

Sources:
- [fastchat/serve/inference.py:122-268]()
- [fastchat/utils.py:42]()

## Hardware-Specific Branches

FastChat includes logic to handle diverse hardware backends within the inference loop and model worker:

*   **MPS (Apple Silicon)**: Logits sampling is offloaded to CPU [fastchat/serve/inference.py:181-183]().
*   **XPU (Intel)**: Handled via `torch.xpu` during model loading and inference if specified in the device string [fastchat/model/model_adapter.py:250-254]().
*   **NPU (Huawei Ascend)**: `ModelWorker` explicitly sets the NPU device before generation [fastchat/serve/model_worker.py:105-108]().
*   **CPU Offloading**: Supports offloading 8-bit weights to CPU using `bitsandbytes` (Linux only) [fastchat/model/model_adapter.py:175-198]().

Sources:
- [fastchat/serve/inference.py:181-183]()
- [fastchat/serve/model_worker.py:105-108]()
- [fastchat/model/model_adapter.py:175-254]()

## ChatIO Abstraction

The `ChatIO` class defines how the system interacts with the user in the CLI. This allows different UI implementations (Simple, Rich, Programmatic) to share the same `chat_loop`.

| Class | Description |
|-------|-------------|
| `SimpleChatIO` | Standard Python `input()` and `print()` [fastchat/serve/cli.py:40-75](). |
| `RichChatIO` | Uses `rich.live` and `Markdown` for formatted, flickering-free streaming [fastchat/serve/cli.py:77-151](). |
| `ProgrammaticChatIO` | Uses special end-of-message sequences for machine-to-machine communication [fastchat/serve/cli.py:152-192](). |

### The Chat Loop
The `chat_loop` function in `inference.py` coordinates the interaction between `ChatIO`, the model, and the conversation state.

```mermaid
sequenceDiagram
    participant U as User
    participant IO as ChatIO (Rich/Simple)
    participant CL as chat_loop
    participant GS as generate_stream
    
    U->>IO: Input Text
    IO->>CL: prompt_for_input()
    CL->>CL: Update Conversation State
    CL->>GS: Request Stream
    loop Generation
        GS-->>CL: Yield Token Chunk
        CL-->>IO: stream_output()
        IO-->>U: Display (Rich/Live)
    end
    CL->>CL: Append final response to history
```

Sources:
- [fastchat/serve/cli.py:40-192]()
- [fastchat/serve/inference.py:319-467]()

## Model-Specific Variants

FastChat identifies specialized models and routes them to optimized generation functions via `get_generate_stream_function` [fastchat/model/model_adapter.py:1050-1077]():

*   **ChatGLM**: `generate_stream_chatglm` [fastchat/model/model_chatglm.py:66]()
*   **Falcon**: `generate_stream_falcon` [fastchat/model/model_falcon.py:61]()
*   **ExLlama**: `generate_stream_exllama` [fastchat/model/model_exllama.py:14]()
*   **CLLM**: `generate_stream_cllm` [fastchat/model/model_cllm.py:32]()

Sources:
- [fastchat/model/model_adapter.py:1050-1077]()
- [fastchat/serve/model_worker.py:96]()

## Resource Management

After generation, FastChat performs explicit cleanup to prevent memory fragmentation and OOM errors:
1.  Deletes `past_key_values` and `out` references [fastchat/serve/inference.py:309-311]().
2.  Triggers `gc.collect()` [fastchat/serve/inference.py:312]().
3.  Clears hardware caches (e.g., `torch.cuda.empty_cache()`, `torch.xpu.empty_cache()`) [fastchat/serve/inference.py:313-317]().

Sources:
- [fastchat/serve/inference.py:309-317]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/arena.md](docs/arena.md)
- [fastchat/serve/gradio_block_arena_vision.py](fastchat/serve/gradio_block_arena_vision.py)
- [fastchat/serve/gradio_block_arena_vision_anony.py](fastchat/serve/gradio_block_arena_vision_anony.py)
- [fastchat/serve/gradio_block_arena_vision_named.py](fastchat/serve/gradio_block_arena_vision_named.py)
- [fastchat/serve/gradio_web_server.py](fastchat/serve/gradio_web_server.py)
- [fastchat/serve/gradio_web_server_multi.py](fastchat/serve/gradio_web_server_multi.py)

</details>



The Web Interface in FastChat provides the user-facing components for interacting with large language models through browser-based interfaces. This document covers the web UI implementation built using Gradio, a Python library for creating interactive interfaces for machine learning models.

For information about the controller and model workers that the web interface communicates with, see [Controller](#3.1) and [Model Workers](#3.2).

## Architecture Overview

The Web Interface is part of FastChat's serving system, following a controller-worker architecture where the UI layer communicates with language models through a central controller or external API providers.

### Web Interface Architecture Diagram

```mermaid
graph TD
    User(("User")) --> WebUI["Web Interface (Gradio)"]
    WebUI --> Controller["Controller\n(/get_worker_address)"]
    Controller --> MW1["Model Worker 1"]
    Controller --> MW2["Model Worker 2"]
    
    WebUI --> APIProv["API Providers\n(api_provider.py)"]
    APIProv --> OAI["OpenAI API"]
    APIProv --> ANT["Anthropic API"]
    APIProv --> GEM["Gemini API"]
    
    MW1 --> Model1["LLM 1"]
    MW2 --> Model2["LLM 2"]
    
    WebUI --> State["State Class"]
    WebUI --> ConvTemp["Conversation Templates"]
    WebUI --> Logger["Remote Logger"]
```

Sources: [fastchat/serve/gradio_web_server.py:1-123](), [fastchat/serve/api_provider.py:1-30]()

## Web Interface Types

FastChat provides multiple types of web interfaces to serve different needs:

### Single Model Interface
The single model interface (`gradio_web_server.py`) provides a straightforward chat experience with one language model. It handles the lifecycle of a single conversation, including model discovery via the controller and response streaming.

For details, see [Gradio Web Server](#4.1).

### Chatbot Arena
The multi-tab arena interface (`gradio_web_server_multi.py`) facilitates model comparison and benchmarking through several modes:

```mermaid
graph TD
    MultiUI["Multi-Tab UI\n(gradio_web_server_multi.py)"] --> AnonArena["Anonymous Arena\n(arena_anony.py)"]
    MultiUI --> NamedArena["Named Arena\n(arena_named.py)"]
    MultiUI --> DirectChat["Direct Chat Mode"]
    MultiUI --> VisionArena["Vision Model Interface"]
    MultiUI --> Leaderboard["Leaderboard"]
    MultiUI --> Visualizer["Data Visualizer"]
    
    AnonArena --> BattleMode["Battle Mode\n(Model A vs B, anonymous)"]
    NamedArena --> SideBySide["Side-by-Side Mode\n(user selected models)"]
```

For details, see [Chatbot Arena](#4.2).

### Vision Model Support
FastChat extends its web interface to support multimodal models. This includes handling image uploads, visual question answering (VQA) samples, and side-by-side vision model battles.

For details, see [Vision Models Support](#4.3).

## State Management

The conversation state is managed by the `State` class in `gradio_web_server.py`. This class is responsible for maintaining the `Conversation` object, tracking vision capabilities, and managing metadata for logging and voting.

```mermaid
classDiagram
    class State {
        +conv: Conversation
        +conv_id: str
        +skip_next: bool
        +model_name: str
        +oai_thread_id: str
        +is_vision: bool
        +has_csam_image: bool
        +regen_support: bool
        +ans_models: list
        +router_outputs: list
        +__init__(model_name, is_vision)
        +update_ans_models(ans)
        +update_router_outputs(outputs)
        +init_system_prompt(conv, is_vision)
        +to_gradio_chatbot()
        +dict()
    }
```

Sources: [fastchat/serve/gradio_web_server.py:114-181]()

## Request Processing Flow

The following diagram shows how a user request flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant State as "State Object"
    participant Controller
    participant Worker as "Model Worker"
    participant Model as "LLM"
    
    User->>GradioUI: Enter prompt
    GradioUI->>State: add_text()
    State->>State: Update conversation
    State->>State: Apply moderation
    GradioUI->>Controller: /get_worker_address
    Controller->>GradioUI: Return worker address
    
    alt Direct Worker Connection
        GradioUI->>Worker: /worker_generate_stream
        Worker->>Model: Generate response
        loop Token Streaming
            Model->>Worker: Generate token
            Worker->>GradioUI: Stream token
            GradioUI->>User: Update UI
        end
    else API Provider
        GradioUI->>API: Call external API (api_provider.py)
        API->>GradioUI: Stream response
        GradioUI->>User: Update UI
    end
    
    User->>GradioUI: Vote/feedback
    GradioUI->>Logger: Log conversation and feedback
```

Key functions in this flow:
- `add_text()`: Processes user input and updates state [fastchat/serve/gradio_web_server.py:355-385]().
- `bot_response()`: Handles the response generation process [fastchat/serve/gradio_web_server.py:444-646]().
- `get_api_provider_stream_iter()`: Interfaces with external API providers [fastchat/serve/api_provider.py:18-265]().

## UI Components and Features

The web interface is built using Gradio components and incorporates safety and analytical tools.

### Component Mapping
| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `gr.Chatbot` | Displays conversation history | [fastchat/serve/gradio_web_server.py:926-936]() |
| `gr.Textbox` | Text input for user prompts | [fastchat/serve/gradio_web_server.py:938-942]() |
| `gr.MultimodalTextbox` | Combined text/image input | [fastchat/serve/gradio_block_arena_vision.py:57-59]() |
| `gr.Tabs` | Navigation in multi-model UI | [fastchat/serve/gradio_web_server_multi.py:59-60]() |

### Content Moderation and Logging
FastChat implements content moderation to filter inappropriate content and records user interactions for evaluation:
- **Text Moderation**: Uses `moderation_filter()` to screen prompts [fastchat/utils.py:177-205]().
- **Image Moderation**: Implements NSFW and CSAM detection for vision models [fastchat/serve/gradio_block_arena_vision.py:194-217]().
- **Logging**: Saves conversation JSONs and user votes to `LOGDIR` for ELO calculation [fastchat/serve/gradio_web_server.py:630-646]().

Sources: [fastchat/serve/gradio_web_server.py:910-976](), [fastchat/serve/gradio_block_arena_vision.py:194-217](), [fastchat/utils.py:177-205]()

---

# Page: Gradio Web Server

# Gradio Web Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/serve/gradio_global_state.py](fastchat/serve/gradio_global_state.py)
- [fastchat/serve/gradio_web_server.py](fastchat/serve/gradio_web_server.py)
- [fastchat/serve/gradio_web_server_multi.py](fastchat/serve/gradio_web_server_multi.py)
- [fastchat/serve/remote_logger.py](fastchat/serve/remote_logger.py)
- [theme.json](theme.json)

</details>



The Gradio Web Server is the primary presentation layer of FastChat, providing a web-based interface for users to interact with LLMs. It handles session state, manages model discovery via the controller, processes user inputs with safety filters, and streams model responses.

## State Management

The `State` class in `fastchat/serve/gradio_web_server.py` is the core data structure for maintaining conversation context. Each user session is associated with a `State` object that encapsulates the conversation history and model-specific metadata.

```mermaid
classDiagram
    class State {
        +conv: Conversation
        +conv_id: str
        +model_name: str
        +is_vision: bool
        +ans_models: List
        +regen_support: bool
        +has_csam_image: bool
        +init_system_prompt()
        +to_gradio_chatbot()
        +dict()
    }
    class Context {
        +text_models: List[str]
        +vision_models: List[str]
        +all_models: List[str]
    }
    State --> Context : "Stored in Gradio Session"
```

- **Conversation Template**: Initialized via `get_conversation_template(model_name)` [fastchat/serve/gradio_web_server.py:116]().
- **System Prompts**: Dynamically updated with current dates using `init_system_prompt` [fastchat/serve/gradio_web_server.py:139-152]().
- **Vision Support**: Tracks image-related flags like `has_csam_image` for moderation [fastchat/serve/gradio_web_server.py:126]().

Sources: [fastchat/serve/gradio_web_server.py:114-181](), [fastchat/serve/gradio_global_state.py:5-13]()

## Model Discovery and UI Construction

The server dynamically builds the UI based on available models retrieved from the controller or static API configurations.

### Model Discovery Process
1. **Controller Query**: `get_model_list` sends a POST request to the controller's `list_models` endpoint [fastchat/serve/gradio_web_server.py:210-216]().
2. **API Integration**: API-based models (OpenAI, Anthropic, etc.) are loaded from a JSON file specified by `--register-api-endpoint-file` [fastchat/serve/gradio_web_server.py:221-236]().
3. **Filtering**: Models are categorized into `text_models` and `vision_models` [fastchat/serve/gradio_web_server.py:241-250]().

### UI Build Functions
- **`build_single_model_ui`**: Constructs the standard chat interface with model selection, chatbot display, and parameter sliders (Temperature, Top P, Max Tokens) [fastchat/serve/gradio_web_server.py:826-1026]().
- **`build_demo` (Multi-Tab)**: Used in `gradio_web_server_multi.py` to orchestrate multiple modes including Arena, Side-by-Side, and Leaderboards [fastchat/serve/gradio_web_server_multi.py:169-230]().

Sources: [fastchat/serve/gradio_web_server.py:208-252](), [fastchat/serve/gradio_web_server_multi.py:128-140]()

## The bot_response Lifecycle

The `bot_response` function manages the execution flow from user input to streamed output.

```mermaid
sequenceDiagram
    participant UI as "gradio_web_server"
    participant Mod as "moderation_filter"
    participant Prov as "api_provider"
    participant Work as "Model Worker"

    UI->>Mod: Check user input [moderation_filter]
    alt Is Flagged
        Mod-->>UI: Return MODERATION_MSG
    else Is Safe
        UI->>UI: Check Rate Limits
        alt Is API Model
            UI->>Prov: get_api_provider_stream_iter()
            Prov-->>UI: Stream Tokens
        else Is Worker Model
            UI->>Work: Request /worker_generate_stream
            Work-->>UI: Stream Tokens
        end
    end
    UI->>UI: log_event (Save to JSON)
```

### Key Implementation Details
- **Rate Limiting**: Uses a simple global dictionary `ip_expiration_dict` to track request timestamps per IP [fastchat/serve/gradio_web_server.py:465-484]().
- **Content Moderation**: Invokes `moderation_filter` to detect inappropriate content in both text and images [fastchat/serve/gradio_web_server.py:365-371]().
- **Streaming**: Uses `requests.post` with `stream=True` to iterate over chunks for real-time UI updates [fastchat/serve/gradio_web_server.py:560-575]().

Sources: [fastchat/serve/gradio_web_server.py:444-646](), [fastchat/serve/api_provider.py:36-40]()

## Conversation Logging

FastChat implements a robust logging system for research data collection.

- **Local Logging**: Conversations are saved as JSON files in `LOGDIR` using `get_conv_log_filename` [fastchat/serve/gradio_web_server.py:195-206]().
- **Remote Logging**: If `REMOTE_LOGGER_URL` is set, the `RemoteLogger` class sends logs to a remote endpoint via a background thread to avoid blocking the UI [fastchat/serve/remote_logger.py:34-60]().
- **Data Anonymization**: In Arena modes, model names are often hidden until a vote is cast to prevent bias [fastchat/serve/gradio_web_server_multi.py:152-157]().

Sources: [fastchat/serve/gradio_web_server.py:624-646](), [fastchat/serve/remote_logger.py:1-60]()

## Configuration and Deployment

The server is configured via `argparse` with critical parameters for production environments.

| Parameter | Function |
| :--- | :--- |
| `--controller-url` | Address of the controller for model discovery [fastchat/serve/gradio_web_server.py:1066]() |
| `--moderate` | Enables the moderation filter [fastchat/serve/gradio_web_server.py:1078]() |
| `--concurrency-count` | Limits simultaneous Gradio threads [fastchat/serve/gradio_web_server.py:1072]() |
| `--gradio-auth-path` | Enables basic auth via a CSV/JSON file [fastchat/serve/gradio_web_server.py:1086]() |

Sources: [fastchat/serve/gradio_web_server.py:1062-1118]()

---

# Page: Chatbot Arena

# Chatbot Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/arena.md](docs/arena.md)
- [fastchat/serve/api_provider.py](fastchat/serve/api_provider.py)
- [fastchat/serve/gradio_block_arena_anony.py](fastchat/serve/gradio_block_arena_anony.py)
- [fastchat/serve/gradio_block_arena_named.py](fastchat/serve/gradio_block_arena_named.py)
- [fastchat/serve/gradio_block_arena_vision.py](fastchat/serve/gradio_block_arena_vision.py)
- [fastchat/serve/gradio_block_arena_vision_anony.py](fastchat/serve/gradio_block_arena_vision_anony.py)
- [fastchat/serve/gradio_block_arena_vision_named.py](fastchat/serve/gradio_block_arena_vision_named.py)
- [fastchat/serve/gradio_web_server_multi.py](fastchat/serve/gradio_web_server_multi.py)

</details>



Chatbot Arena is a benchmarking platform for Large Language Models (LLMs) featuring anonymous, randomized side-by-side battles. It leverages human evaluation to crowd-source a leaderboard based on the Elo rating system. The platform supports text-based models as well as multimodal vision-language models (VLM).

## System Architecture

The Arena is implemented as a multi-tab Gradio application that interfaces with the FastChat serving stack (Controller and Workers) and external API providers.

```mermaid
graph TD
    subgraph "Presentation Layer"
        GWSM["gradio_web_server_multi.py"]
        Anony["gradio_block_arena_anony.py"]
        Named["gradio_block_arena_named.py"]
        VisionAnony["gradio_block_arena_vision_anony.py"]
        VisionNamed["gradio_block_arena_vision_named.py"]
    end

    subgraph "Logic & State"
        State["State Class (gradio_web_server.py)"]
        APIProv["api_provider.py"]
        Logger["remote_logger.py"]
    end

    subgraph "Serving Infrastructure"
        Controller["fastchat.serve.controller"]
        LocalWorker["ModelWorker / VLLMWorker"]
        ExtAPI["External API (OpenAI/Anthropic/etc)"]
    end

    GWSM --> Anony & Named & VisionAnony & VisionNamed
    Anony & Named --> State
    State --> Controller
    Controller --> LocalWorker
    Anony & Named --> APIProv
    APIProv --> ExtAPI
    Anony & Named --> Logger
```
Sources:
- [fastchat/serve/gradio_web_server_multi.py:9-30]()
- [fastchat/serve/gradio_web_server.py:23-41]()
- [fastchat/serve/api_provider.py:18-27]()

## Battle Modes

### 1. Anonymous Battle (Blind Test)
Users chat with two models identified only as "Model A" and "Model B". The actual model names are hidden until a vote is cast to prevent brand bias.

*   **Model Sampling**: Uses `get_battle_pair` to select two models based on `SAMPLING_WEIGHTS`.
*   **Weight Boosting**: Certain models can be boosted using `SAMPLING_BOOST_MODELS` (e.g., new models for faster data collection).
*   **Outage Handling**: `OUTAGE_MODELS` are excluded from the sampling pool.

### 2. Named Side-by-Side
Users manually select two models from a dropdown menu to compare specific capabilities.

### 3. Vision Arena
Extends the battle format to multimodal models. It supports image uploads and specialized moderation for visual content.

Sources:
- [fastchat/serve/gradio_block_arena_anony.py:2-4]()
- [fastchat/serve/gradio_block_arena_anony.py:212-250]()
- [fastchat/serve/gradio_block_arena_named.py:2-4]()
- [fastchat/serve/gradio_block_arena_vision.py:1-8]()

## Voting Mechanism and Data Flow

The voting process is the primary data source for the Arena leaderboard.

1.  **Input**: User submits a prompt via `add_text`.
2.  **Inference**: `bot_response_multi` triggers parallel generation for both models.
3.  **Vote**: User selects a winner via `leftvote_last_response`, `rightvote_last_response`, `tievote_last_response`, or `bothbad_vote_last_response`.
4.  **Logging**: The `vote_last_response` function writes the interaction to a local JSONL file via `get_conv_log_filename()` and sends it to a `RemoteLogger`.

```mermaid
sequenceDiagram
    participant U as User
    participant B as gradio_block_arena_anony
    participant S as State (gradio_web_server.py)
    participant L as remote_logger.py

    U->>B: Click Vote (e.g., Left)
    B->>B: vote_last_response()
    B->>S: x.dict() (Serialize Conversation)
    B->>L: log(data)
    Note over B: Reveal Model Names
    B-->>U: Display Model Identities
```

Sources:
- [fastchat/serve/gradio_block_arena_anony.py:69-79]()
- [fastchat/serve/gradio_block_arena_named.py:81-119]()
- [fastchat/serve/gradio_block_arena_vision_anony.py:130-142]()

## API Provider Integration

The Arena supports models not hosted on LMSYS infrastructure through `api_provider.py`. This module abstracts various vendor-specific protocols into a unified streaming interface.

| API Type | Function | Source |
| :--- | :--- | :--- |
| **OpenAI** | `openai_api_stream_iter` | [fastchat/serve/api_provider.py:333-333]() |
| **Anthropic** | `anthropic_message_api_stream_iter` | [fastchat/serve/api_provider.py:444-444]() |
| **Gemini** | `gemini_api_stream_iter` | [fastchat/serve/api_provider.py:588-588]() |
| **Mistral** | `mistral_api_stream_iter` | [fastchat/serve/api_provider.py:853-853]() |

The `get_api_provider_stream_iter` function acts as the main dispatcher, converting `Conversation` objects into provider-specific message formats (e.g., `to_openai_api_messages()`).

Sources:
- [fastchat/serve/api_provider.py:18-201]()
- [fastchat/serve/api_provider.py:28-32]()

## Multimodal Support (Vision Arena)

The Vision Arena introduces specialized components for handling images:

*   **Image Moderation**: Uses `image_moderation_filter` to check for NSFW or CSAM content.
*   **CSAM Detection**: Integrates with PhotoDNA via `PHOTODNA_API_KEY`.
*   **VQA Samples**: Provides random example images/questions using `get_vqa_sample`.
*   **Image Conversion**: The `convert_images_to_conversation_format` function prepares images for model workers.

```mermaid
flowchart LR
    Input["gradio.MultimodalTextbox"] --> AddText["add_text()"]
    AddText --> Mod["moderate_input()"]
    Mod --> NSFW["image_moderation_filter()"]
    NSFW -->|Pass| Conv["convert_images_to_conversation_format()"]
    Conv --> Bot["bot_response_multi()"]
```

Sources:
- [fastchat/serve/gradio_block_arena_vision.py:181-191]()
- [fastchat/serve/gradio_block_arena_vision.py:194-216]()
- [fastchat/serve/gradio_block_arena_vision_anony.py:100-105]()
- [docs/arena.md:32-44]()

## Arena Visualizer

The `build_visualizer` function in `gradio_web_server_multi.py` adds interactive tools to the UI:

1.  **Topic Explorer**: Uses topic clustering (BERTopic) to visualize user prompt distributions.
2.  **Price Explorer**: A scatterplot mapping Arena scores against model costs and parameter counts.

Sources:
- [fastchat/serve/gradio_web_server_multi.py:53-109]()

## Configuration and Deployment

The Arena server is launched using `gradio_web_server_multi.py`. Key flags include:
*   `--vision-arena`: Enables multimodal support.
*   `--register-api-endpoint-file`: Path to a JSON file containing external API keys and endpoints.
*   `--use-remote-storage`: For storing conversation images in remote directories.

Sources:
- [docs/arena.md:18-30]()
- [fastchat/serve/gradio_web_server_multi.py:280-320]()

---

# Page: Vision Models Support

# Vision Models Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/arena.md](docs/arena.md)
- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/serve/gradio_block_arena_vision.py](fastchat/serve/gradio_block_arena_vision.py)
- [fastchat/serve/gradio_block_arena_vision_anony.py](fastchat/serve/gradio_block_arena_vision_anony.py)
- [fastchat/serve/gradio_block_arena_vision_named.py](fastchat/serve/gradio_block_arena_vision_named.py)
- [fastchat/serve/vision/create_vqa_examples_dir.py](fastchat/serve/vision/create_vqa_examples_dir.py)
- [fastchat/serve/vision/create_vqa_examples_json.py](fastchat/serve/vision/create_vqa_examples_json.py)
- [fastchat/serve/vision/image.py](fastchat/serve/vision/image.py)

</details>



This page documents FastChat's support for multimodal vision-language models that can process both images and text. The system enables users to interact with models like LLaVA, GPT-4-Vision, Gemini, and other vision-capable LLMs through a web interface with image upload capabilities. This documentation covers the architecture, user interfaces, and configuration required to use the vision model features.

For information about the general web interface, see [Web Interface](#4) and for the evaluation system that uses these interfaces, see [Chatbot Arena](#4.2).

## Architecture Overview

The vision models support in FastChat builds on the existing model adapter and serving system, adding specialized components for image handling and processing. This enables seamless integration of vision capabilities into both single-model conversations and side-by-side comparison interfaces.

```mermaid
flowchart TD
    User["User"] --> WebUI["Vision-enabled Web Interface"]
    WebUI --> |"Image + Text"| Controller["Controller"]
    Controller --> |"Route request"| VisionWorker["Vision Model Worker"]
    
    VisionWorker --> |"Load model"| ModelAdapter["Model Adapter"]
    ModelAdapter --> ConvTemplate["Conversation Template"]
    ModelAdapter --> VisionModel["Vision-capable LLM"]
    
    VisionWorker --> ImageProcessor["Image Processor"]
    ImageProcessor --> |"Format image"| VisionModel
    
    WebUI --> ModerationSystem["Moderation System"]
    ModerationSystem --> |"Filter NSFW"| NSFWDetector["NSFW Detector"]
    ModerationSystem --> |"Filter CSAM"| CSAMDetector["CSAM Detector"]
    
    VisionModel --> |"Generate response"| VisionWorker
    VisionWorker --> |"Stream response"| Controller
    Controller --> |"Return response"| WebUI
    User --> |"View result"| WebUI
```

Sources: [fastchat/serve/gradio_block_arena_vision.py:42-50](), [fastchat/serve/gradio_block_arena_vision.py:175-190]()

## User Interfaces

FastChat provides three different user interfaces for interacting with vision models:

1. **Single Model Chat Interface** (`gradio_block_arena_vision.py`): For chatting with a single vision model.
2. **Named Side-by-Side Arena** (`gradio_block_arena_vision_named.py`): For comparing two selected vision models.
3. **Anonymous Arena** (`gradio_block_arena_vision_anony.py`): For blind testing between two randomly selected vision models.

Each interface allows users to upload images, enter text prompts, and view model responses. The Arena interfaces also enable users to vote on which model gives better responses.

```mermaid
flowchart LR
    subgraph "Vision User Interfaces"
        SingleModel["Single Model Chat\n(gradio_block_arena_vision.py)"]
        NamedArena["Named Arena\n(gradio_block_arena_vision_named.py)"]
        AnonyArena["Anonymous Arena\n(gradio_block_arena_vision_anony.py)"]
    end
    
    subgraph "Shared Components"
        ImageUpload["Image Upload"]
        ImageProcessing["Image Processing"]
        TextInput["Text Input"]
        Voting["Response Voting\n(Arena only)"]
        RandomExamples["Random Examples"]
        ModerationFilters["Moderation Filters"]
    end
    
    SingleModel --> ImageUpload
    NamedArena --> ImageUpload
    AnonyArena --> ImageUpload
    
    ImageUpload --> ImageProcessing
    ImageProcessing --> ModerationFilters
    
    SingleModel --> TextInput
    NamedArena --> TextInput
    AnonyArena --> TextInput
    
    NamedArena --> Voting
    AnonyArena --> Voting
    
    SingleModel --> RandomExamples
    NamedArena --> RandomExamples
    AnonyArena --> RandomExamples
```

Sources: [fastchat/serve/gradio_block_arena_vision.py:1-8](), [fastchat/serve/gradio_block_arena_vision_named.py:1-4](), [fastchat/serve/gradio_block_arena_vision_anony.py:1-4]()

### Core Interface Features

The vision model interfaces include several key features:

| Feature | Description |
|---------|-------------|
| Image Upload | Users can upload images via the `gr.MultimodalTextbox` component. |
| Image Preview | Uploaded images are displayed in a preview panel using `gr.Image`. |
| Image Moderation | NSFW and CSAM filtering via `image_moderation_filter`. |
| Random Examples | Pre-loaded examples from VQA datasets via `get_vqa_sample`. |
| Response Streaming | Responses are streamed via `bot_response` or `bot_response_multi`. |
| Regeneration | Option to regenerate via the `regenerate` function. |
| Voting (Arena only) | Compare responses via `leftvote_last_response`, `rightvote_last_response`, etc. |

Sources: [fastchat/serve/gradio_block_arena_vision.py:57-68](), [fastchat/serve/gradio_block_arena_vision.py:194-215](), [fastchat/serve/gradio_block_arena_vision.py:70-74]()

## Image Processing Flow

When a user uploads an image, it is encapsulated in an `Image` object defined in `fastchat/serve/vision/image.py`. The system processes the image through several stages before passing it to the vision model:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant Img as "Image Class (fastchat.serve.vision.image)"
    participant ModFilter as "Moderation Filter"
    participant Conv as "Conversation (fastchat.conversation)"
    participant VisionWorker as "Vision Worker"
    
    User->>UI: Upload image
    UI->>Img: Create Image instance
    Img->>Img: to_conversation_format()
    Img->>Img: resize_image_and_return_image_in_bytes()
    
    User->>UI: Submit prompt
    UI->>ModFilter: image_moderation_filter(image)
    
    alt Image passes moderation
        UI->>Conv: Update messages with (text, [images])
        Conv->>Conv: get_prompt()
        Conv->>Conv: Insert IMAGE_PLACEHOLDER_STR
        UI->>VisionWorker: Send formatted prompt
        VisionWorker-->>UI: Stream response
    end
```

### Key Processing Functions
*   `to_conversation_format`: Converts local or URL images to base64 bytes for internal handling [fastchat/serve/vision/image.py:118-127]().
*   `resize_image_and_return_image_in_bytes`: Ensures images do not exceed `max_image_size_mb` and maintains aspect ratios [fastchat/serve/vision/image.py:59-94]().
*   `get_prompt`: Multimodal templates use `IMAGE_PLACEHOLDER_STR` (`$$<image>$$`) to signal where images should be injected in the prompt [fastchat/conversation.py:44-46](), [fastchat/conversation.py:85-86]().

Sources: [fastchat/serve/vision/image.py:18-127](), [fastchat/conversation.py:76-101](), [fastchat/serve/gradio_block_arena_vision.py:181-191]()

## Image Moderation System

FastChat implements two types of moderation for images:

1. **NSFW Detection**: Uses Azure Content Moderator to detect adult or racy content.
2. **CSAM Detection**: Uses PhotoDNA to detect child sexual abuse material.

The system requires API keys to be set as environment variables:
*   `AZURE_IMG_MODERATION_ENDPOINT`: Endpoint for NSFW detection.
*   `AZURE_IMG_MODERATION_API_KEY`: API key for NSFW detection.
*   `PHOTODNA_API_KEY`: API key for CSAM detection.

Sources: [docs/arena.md:32-44](), [fastchat/serve/gradio_block_arena_vision.py:194-215]()

## Random Examples System (VQA)

FastChat includes a system for providing random visual question-answering (VQA) examples. This allows users to test vision models with pre-selected images and sample questions from datasets like Memes, Floorplan, Website, IllusionVQA, and NewYorker [fastchat/serve/vision/create_vqa_examples_dir.py:66-107]().

### Creating VQA Examples
The system includes utilities to download and prepare VQA examples:
1. `create_vqa_examples_dir.py`: Downloads images from Hugging Face datasets and creates `data.json` for each [fastchat/serve/vision/create_vqa_examples_dir.py:20-55]().
2. `create_vqa_examples_json.py`: Samples from the downloaded data to create a balanced `metadata_sampled.json` [fastchat/serve/vision/create_vqa_examples_json.py:13-38]().

To generate the examples, run:
```bash
python3 -m fastchat.serve.vision.create_vqa_examples_dir
```

Sources: [docs/arena.md:45-48](), [fastchat/serve/vision/create_vqa_examples_dir.py:15-121]()

## Launching Vision-Enabled Interfaces

To launch the vision-capable web UI, the controller and specialized vision workers must be running.

```bash
# 1. Start the controller
python3 -m fastchat.serve.controller

# 2. Start a vision model worker (e.g., LLaVA via SGLang)
python3 -m fastchat.serve.sglang_worker --model-path liuhaotian/llava-v1.5-7b --tokenizer-path llava-hf/llava-1.5-7b-hf

# 3. Launch the web UI with vision arena support
python3 -m fastchat.serve.gradio_web_server_multi --share --vision-arena --random-questions metadata_sampled.json
```

Sources: [docs/arena.md:18-30](), [fastchat/serve/gradio_block_arena_vision.py:1-8]()

## Limitations and Considerations

*   **Single Image Per Conversation**: Each conversation currently supports only one image. Uploading a new image triggers a reset of the conversation template [fastchat/serve/gradio_block_arena_vision.py:169-177]().
*   **Model Compatibility**: The UI checks if a model is vision-capable. If a user uploads an image to a text-only model, a warning is issued and the image is ignored [fastchat/serve/gradio_block_arena_vision_named.py:204-216]().
*   **Logging**: Conversation states, including image metadata and user votes, are logged to JSON files for leaderboard processing [fastchat/serve/gradio_block_arena_vision.py:101-112]().

Sources: [fastchat/serve/gradio_block_arena_vision.py:77-86](), [fastchat/serve/gradio_block_arena_vision_named.py:106-117]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/llm_judge/README.md](fastchat/llm_judge/README.md)
- [fastchat/llm_judge/common.py](fastchat/llm_judge/common.py)
- [fastchat/llm_judge/gen_api_answer.py](fastchat/llm_judge/gen_api_answer.py)
- [fastchat/llm_judge/gen_model_answer.py](fastchat/llm_judge/gen_model_answer.py)
- [fastchat/llm_judge/qa_browser.py](fastchat/llm_judge/qa_browser.py)
- [fastchat/serve/monitor/classify/README.md](fastchat/serve/monitor/classify/README.md)
- [fastchat/serve/monitor/classify/category.py](fastchat/serve/monitor/classify/category.py)
- [fastchat/serve/monitor/classify/config.yaml](fastchat/serve/monitor/classify/config.yaml)
- [fastchat/serve/monitor/classify/display_score.py](fastchat/serve/monitor/classify/display_score.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)

</details>



The FastChat Evaluation System provides robust mechanisms for assessing and comparing the quality of Large Language Models (LLMs). It combines automated LLM-as-judge evaluation, human crowdsourced assessment, and prompt classification to create comprehensive model benchmarks. This system is the engine behind the [Chatbot Arena Leaderboard](https://lmarena.ai).

For information about training models, see [Training System](#6), and for deploying and serving models, see [Serving System](#3).

## System Architecture Overview

The evaluation system consists of three primary pillars: human-centric crowdsourcing, automated benchmarking, and data classification for granular analysis.

```mermaid
flowchart TD
    subgraph "FastChat Evaluation System"
        direction TB
        subgraph "Human-in-the-loop"
            A["Chatbot Arena"] --> B["Battle Data Cleaning"]
            B --> C["Elo/Bradley-Terry Rating"]
            C --> D["Leaderboard System"]
        end
        
        subgraph "Automated Judge"
            E["MT-bench Questions"] --> F["gen_model_answer.py"]
            F --> G["gen_judgment.py (LLM Judge)"]
            G --> H["show_result.py"]
        end
        
        subgraph "Data Analysis"
            I["Prompt Classification"] --> J["Category Taxonomy"]
            J --> K["Leaderboard Filtering"]
        end
    end
    
    D -.-> K
    H -.-> D
```

Sources:
- [fastchat/llm_judge/README.md:1-14]()
- [fastchat/serve/monitor/monitor.py:82-100]()
- [fastchat/serve/monitor/classify/category.py:15-44]()

## Leaderboard System

The Leaderboard System processes human voting data from the Chatbot Arena to produce statistically significant model rankings. It uses the `report_elo_analysis_results` function to calculate relative model strengths based on pairwise battles [fastchat/serve/monitor/monitor.py:93-93]().

### Key Features
*   **Elo & Bradley-Terry Ratings**: Employs statistical models to convert win/loss data into numerical scores [fastchat/serve/monitor/elo_analysis.py:321-464]().
*   **Bootstrapping**: Calculates 95% confidence intervals to ensure ranking stability [fastchat/serve/monitor/monitor.py:57-67]().
*   **Live Updates**: A background `update_worker` periodically recomputes rankings from raw logs [fastchat/serve/monitor/monitor.py:125-136]().
*   **Style Control**: Adjusts for model verbosity and formatting biases to ensure fair comparison.

For details, see [Leaderboard System](#5.1).

Sources:
- [fastchat/serve/monitor/monitor.py:57-136]()
- [fastchat/serve/monitor/elo_analysis.py:321-464]()

## MT-bench & LLM Judge

MT-bench (Multi-Turn Benchmark) consists of 80 challenging multi-turn questions across domains like coding, math, and roleplay [fastchat/llm_judge/README.md:4-6](). The LLM Judge framework automates the grading of these questions by using strong models (e.g., GPT-4) as evaluators [fastchat/llm_judge/common.py:59-71]().

### Core Pipeline
1.  **`gen_model_answer.py`**: Generates responses from the target model [fastchat/llm_judge/gen_model_answer.py:74-191]().
2.  **`gen_judgment.py`**: Prompts a judge model to score responses (single-answer grading) or compare pairs (pairwise grading) [fastchat/llm_judge/common.py:135-189]().
3.  **`qa_browser.py`**: Provides a Gradio-based interface to visually inspect model answers and judge justifications [fastchat/llm_judge/qa_browser.py:196-240]().

For details, see [MT-bench & LLM Judge](#5.2).

Sources:
- [fastchat/llm_judge/README.md:38-120]()
- [fastchat/llm_judge/common.py:59-232]()
- [fastchat/llm_judge/gen_model_answer.py:74-191]()
- [fastchat/llm_judge/qa_browser.py:1-240]()

## Prompt Classification

The Prompt Classification system categorizes user queries to allow the leaderboard to be filtered by specific capabilities, such as "Coding" or "Hard Prompts" [fastchat/serve/monitor/classify/category.py:15-44]().

### Components
*   **Category Taxonomy**: Defined in `category.py`, including classes like `CategoryHardPrompt`, `CategoryMath`, and `CategoryIF` (Instruction Following) [fastchat/serve/monitor/classify/category.py:50-123]().
*   **Labeling Pipeline**: `label.py` uses the `config.yaml` settings to batch-process conversations and assign tags using LLM-based classifiers [fastchat/serve/monitor/classify/config.yaml:1-29]().
*   **Vision Support**: Specialized classifiers for multimodal inputs defined via `vision_config.yaml`.

For details, see [Prompt Classification](#5.3).

Sources:
- [fastchat/serve/monitor/classify/category.py:15-123]()
- [fastchat/serve/monitor/classify/config.yaml:1-29]()
- [fastchat/serve/monitor/classify/display_score.py:7-12]()

## Data Entity Mapping

This diagram bridges the conceptual evaluation tasks with the specific code entities and data structures used in the implementation.

```mermaid
classDiagram
    class MTBench {
        +gen_model_answer()
        +gen_judgment()
        +show_result()
    }
    class LLMJudge {
        +Judge dataclass
        +MatchSingle dataclass
        +MatchPair dataclass
        +run_judge_single()
    }
    class Leaderboard {
        +report_elo_analysis_results()
        +clean_battle_data()
        +recompute_final_ranking()
    }
    class Classifier {
        +CategoryFactory
        +CategoryHardPrompt
        +CategoryIF
        +CategoryMath
    }

    MTBench --|> LLMJudge : uses
    Leaderboard --|> MTBench : incorporates scores
    Classifier --|> Leaderboard : filters data
    
    style MTBench stroke-width:2px
    style LLMJudge stroke-width:2px
    style Leaderboard stroke-width:2px
    style Classifier stroke-width:2px
```

Sources:
- [fastchat/llm_judge/common.py:59-86]()
- [fastchat/serve/monitor/monitor.py:57-93]()
- [fastchat/serve/monitor/classify/category.py:15-44]()

## Usage Summary

| Task | Command / Module |
| :--- | :--- |
| **Run MT-bench** | `python gen_model_answer.py` & `python gen_judgment.py` |
| **Inspect Answers** | `python qa_browser.py` |
| **Update Leaderboard** | `python -m fastchat.serve.monitor.monitor` |
| **Classify Prompts** | `python label.py --config config.yaml` |

Sources:
- [fastchat/llm_judge/README.md:40-89]()
- [fastchat/serve/monitor/classify/README.md:25-30]()

---

# Page: Leaderboard System

# Leaderboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/leaderboard.md](docs/commands/leaderboard.md)
- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/serve/monitor/basic_stats.py](fastchat/serve/monitor/basic_stats.py)
- [fastchat/serve/monitor/classify/label.py](fastchat/serve/monitor/classify/label.py)
- [fastchat/serve/monitor/classify/vision_config.yaml](fastchat/serve/monitor/classify/vision_config.yaml)
- [fastchat/serve/monitor/clean_battle_data.py](fastchat/serve/monitor/clean_battle_data.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/dataset_release_scripts/arena_33k/count_unique_users.py](fastchat/serve/monitor/dataset_release_scripts/arena_33k/count_unique_users.py)
- [fastchat/serve/monitor/dataset_release_scripts/arena_33k/filter_bad_conv.py](fastchat/serve/monitor/dataset_release_scripts/arena_33k/filter_bad_conv.py)
- [fastchat/serve/monitor/dataset_release_scripts/arena_33k/merge_field.py](fastchat/serve/monitor/dataset_release_scripts/arena_33k/merge_field.py)
- [fastchat/serve/monitor/dataset_release_scripts/arena_33k/sample.py](fastchat/serve/monitor/dataset_release_scripts/arena_33k/sample.py)
- [fastchat/serve/monitor/dataset_release_scripts/arena_33k/upload_hf_dataset.py](fastchat/serve/monitor/dataset_release_scripts/arena_33k/upload_hf_dataset.py)
- [fastchat/serve/monitor/dataset_release_scripts/lmsys_chat_1m/compute_stats.py](fastchat/serve/monitor/dataset_release_scripts/lmsys_chat_1m/compute_stats.py)
- [fastchat/serve/monitor/dataset_release_scripts/lmsys_chat_1m/filter_bad_conv.py](fastchat/serve/monitor/dataset_release_scripts/lmsys_chat_1m/filter_bad_conv.py)
- [fastchat/serve/monitor/elo_analysis.py](fastchat/serve/monitor/elo_analysis.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)
- [fastchat/serve/monitor/monitor_md.py](fastchat/serve/monitor/monitor_md.py)
- [fastchat/serve/monitor/rating_systems.py](fastchat/serve/monitor/rating_systems.py)
- [fastchat/serve/monitor/vote_time_stats/README.md](fastchat/serve/monitor/vote_time_stats/README.md)
- [fastchat/serve/monitor/vote_time_stats/analyze_data.py](fastchat/serve/monitor/vote_time_stats/analyze_data.py)
- [fastchat/serve/monitor/vote_time_stats/plot.py](fastchat/serve/monitor/vote_time_stats/plot.py)

</details>



The Leaderboard System in FastChat provides a framework for ranking and comparing language models based on human feedback collected through the Chatbot Arena platform. This system processes user votes from model comparison battles, calculates performance ratings, and generates leaderboards that display model rankings across various categories. This page documents the technical implementation of the leaderboard functionality, including data processing, rating calculation, and visualization components.

For information about the MT-bench evaluation method and LLM Judge, see [MT-bench & LLM Judge](#5.2).

## System Architecture

The Leaderboard System consists of several interconnected components that transform raw user votes into comprehensive model rankings. The system follows a pipeline architecture where data flows through cleaning, analysis, and visualization stages.

```mermaid
flowchart TD
    A["User Votes from Chatbot Arena"] --> B["Log Collection"]
    B --> C["Battle Data Cleaning"]
    C --> D["Rating Calculation"]
    D --> E["Leaderboard Generation"]
    E --> F["Web Dashboard"]
    
    subgraph "Data Processing"
        C["clean_battle_data.py"]
    end
    
    subgraph "Rating Analysis"
        D["elo_analysis.py"]
    end
    
    subgraph "Visualization"
        E["monitor_md.py"]
        F["monitor.py (Gradio UI)"]
    end
```

Sources:
- [fastchat/serve/monitor/monitor.py:125-135]()
- [fastchat/serve/monitor/clean_battle_data.py:140-314]()
- [fastchat/serve/monitor/elo_analysis.py:321-464]()

## Data Flow and Processing

The leaderboard system follows a multi-stage data processing pipeline that transforms raw user votes into a structured leaderboard.

```mermaid
flowchart LR
    A["Log Files (*-conv.json)"] --> B["get_log_files()"]
    B --> C["clean_battle_data()"]
    C --> D["report_elo_analysis_results()"]
    D --> E1["compute_elo/compute_bt"]
    D --> E2["bootstrap_analysis"]
    E1 --> F["elo_results dict"]
    E2 --> F
    F --> G["make_leaderboard_md_live()"]
    F --> H["Visualization Plots"]
    G --> I["Gradio Web UI"]
    H --> I
```

Key statistics calculated during processing include:
- Pairwise win fractions between models via `compute_pairwise_win_fraction` [fastchat/serve/monitor/elo_analysis.py:37-76]()
- Battle counts for model combinations via `visualize_battle_count` [fastchat/serve/monitor/elo_analysis.py:124-145]()
- ELO/Bradley-Terry ratings with confidence intervals using `compute_bootstrap_elo` and `compute_bootstrap_bt` [fastchat/serve/monitor/rating_systems.py]()
- Model rankings based on statistical significance via `recompute_final_ranking` [fastchat/serve/monitor/monitor.py:57-67]()

Sources:
- [fastchat/serve/monitor/basic_stats.py:19-34]()
- [fastchat/serve/monitor/clean_battle_data.py:317-373]()
- [fastchat/serve/monitor/elo_analysis.py:321-464]()
- [fastchat/serve/monitor/monitor.py:82-103]()

## Battle Data Cleaning

Before calculating ratings, the system cleans the raw battle data in `process_data` [fastchat/serve/monitor/clean_battle_data.py:140-314]() to ensure quality and fairness.

```mermaid
flowchart TD
    A["Raw Battle Logs"] --> B["read_file_parallel()"]
    B --> C["process_data()"]
    
    subgraph "process_data Filters"
        C1["Detect Language (detect_language)"]
        C2["Filter Identity Leakage (IDENTITY_WORDS)"]
        C3["Filter Errors (ERROR_WORDS)"]
        C4["Filter Unfinished (UNFINISHED_WORDS)"]
        C5["Ban IP Filter (ban_ip_list)"]
    end
    
    C --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> D["Cleaned Battles DataFrame"]
```

The cleaning process includes:
- **Identity Leakage**: Filtering responses containing words like "openai", "anthropic", or "google" [fastchat/serve/monitor/clean_battle_data.py:25-59]().
- **Quality Control**: Removing "unfinished" responses containing cursor symbols or partial markdown [fastchat/serve/monitor/clean_battle_data.py:69-72]().
- **Integrity**: Filtering out system error messages [fastchat/serve/monitor/clean_battle_data.py:61-67]().

Sources:
- [fastchat/serve/monitor/clean_battle_data.py:140-314]()
- [fastchat/serve/monitor/monitor_md.py:7-55]()

## Rating Calculation System

The system calculates model ratings using the Bradley-Terry model and ELO ratings. Confidence intervals are derived through bootstrapping.

```mermaid
flowchart LR
    A["Cleaned Battle Data"] --> B["report_elo_analysis_results()"]
    
    B --> C1["compute_bt()"]
    B --> C2["compute_elo()"]
    B --> C3["compute_style_control()"]
    
    B --> D1["compute_bootstrap_bt()"]
    B --> D2["compute_bootstrap_elo()"]
    
    C1 --> E["Final Ratings"]
    D1 --> F["95% Confidence Intervals (q025, q975)"]
    
    E & F --> G["Leaderboard Table"]
```

The `recompute_final_ranking` function calculates the **Rank* (UB)**:
- It counts how many models have a lower-bound rating (`rating_q025`) higher than the target model's upper-bound rating (`rating_q975`) [fastchat/serve/monitor/monitor.py:58-67]().
- This provides a statistically conservative ranking.

Sources:
- [fastchat/serve/monitor/elo_analysis.py:321-464]()
- [fastchat/serve/monitor/monitor.py:57-67]()
- [fastchat/serve/monitor/elo_analysis.py:31-34]()

## Leaderboard Categories and Filtering

The system categorizes results using a mapping in `monitor_md.py` [fastchat/serve/monitor/monitor_md.py:60-92]().

| Category Key | Display Name | Explanation |
|--------------|--------------|-------------|
| `full` | Overall | All questions |
| `coding` | Coding | Conversations containing code snippets |
| `math` | Math | Mathematical reasoning tasks |
| `hard_6` | Hard Prompts | Challenging prompts (top difficulty) |
| `long_user` | Longer Query | Queries >= 500 tokens |
| `vision` | Vision Arena | Multimodal image-based tasks |

**Style Control**: The system includes `compute_style_control` [fastchat/serve/monitor/rating_systems.py]() to adjust for length bias and markdown usage in model responses.

Sources:
- [fastchat/serve/monitor/monitor_md.py:60-92]()
- [fastchat/serve/monitor/monitor_md.py:93-124]()

## Prompt Classification System

To categorize battles, FastChat uses an automated labeling pipeline in `fastchat/serve/monitor/classify/`.

```mermaid
flowchart LR
    A["Battle Log"] --> B["label.py"]
    B --> C["chat_completion_openai/gemini"]
    C --> D["Category Classes (category.py)"]
    D --> E["JSON Tags (category_tag)"]
    E --> F["Category-specific Leaderboards"]
```

The system uses LLMs (like `gemini-1.5-flash` or `gpt-4`) as judges to label prompts into categories such as `ocr_v0.1`, `humor_v0.1`, or `creative_writing_vision_v0.1` [fastchat/serve/monitor/classify/vision_config.yaml:9-16]().

Sources:
- [fastchat/serve/monitor/classify/label.py:181-226]()
- [fastchat/serve/monitor/classify/vision_config.yaml:1-34]()

## Web Dashboard Implementation

The UI is built with Gradio in `monitor.py`. It features several tabs:
- **Arena (Battle)**: Live leaderboard based on `elo_results` [fastchat/serve/monitor/monitor.py:95-99]().
- **Full Leaderboard**: Comprehensive table including MMLU and MT-bench scores [fastchat/serve/monitor/monitor.py:204-267]().
- **Basic Stats**: Visualizations of vote counts and model call histograms via `report_basic_stats` [fastchat/serve/monitor/basic_stats.py:89-206]().

### Live Update Pipeline
The `update_worker` function [fastchat/serve/monitor/monitor.py:125-136]() runs a continuous loop that:
1. Fetches new log files via `get_log_files`.
2. Cleans data via `clean_battle_data`.
3. Recomputes ELO and BT ratings.
4. Updates Gradio component values in `leader_component_values`.

Sources:
- [fastchat/serve/monitor/monitor.py:82-123]()
- [fastchat/serve/monitor/monitor.py:125-136]()
- [fastchat/serve/monitor/basic_stats.py:89-206]()

## Technical Implementation Details

### Key Data Structures

| Structure | Role | Source |
|-----------|------|--------|
| `battles` | Pandas DataFrame of cleaned battle records | [clean_battle_data.py:313]() |
| `elo_results` | Dictionary containing ratings, heatmaps, and plots | [elo_analysis.py:445-464]() |
| `leader_component_values` | Global list holding Gradio UI state for the leaderboard | [fastchat/serve/monitor/monitor.py:54]() |

### Key Functions

| Function | Description | Location |
|----------|-------------|----------|
| `clean_battle_data` | Filters logs and resolves model names | [clean_battle_data.py:317]() |
| `report_elo_analysis_results` | Orchestrates ELO/BT calculation and visualization | [elo_analysis.py:321]() |
| `compute_bootstrap_bt` | Runs bootstrap simulations for confidence intervals | [rating_systems.py]() |
| `visualize_pairwise_win_fraction` | Generates the RdBu win-rate heatmap | [elo_analysis.py:101-121]() |

Sources:
- [fastchat/serve/monitor/monitor.py:57-136]()
- [fastchat/serve/monitor/elo_analysis.py:321-464]()
- [fastchat/serve/monitor/clean_battle_data.py:317-373]()

---

# Page: MT-bench & LLM Judge

# MT-bench & LLM Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/qa_browser.png](assets/qa_browser.png)
- [fastchat/llm_judge/README.md](fastchat/llm_judge/README.md)
- [fastchat/llm_judge/clean_judgment.py](fastchat/llm_judge/clean_judgment.py)
- [fastchat/llm_judge/common.py](fastchat/llm_judge/common.py)
- [fastchat/llm_judge/compute_agreement.py](fastchat/llm_judge/compute_agreement.py)
- [fastchat/llm_judge/data/judge_prompts.jsonl](fastchat/llm_judge/data/judge_prompts.jsonl)
- [fastchat/llm_judge/data/mt_bench/question.jsonl](fastchat/llm_judge/data/mt_bench/question.jsonl)
- [fastchat/llm_judge/data/mt_bench/reference_answer/gpt-4.jsonl](fastchat/llm_judge/data/mt_bench/reference_answer/gpt-4.jsonl)
- [fastchat/llm_judge/data/vicuna_bench/question.jsonl](fastchat/llm_judge/data/vicuna_bench/question.jsonl)
- [fastchat/llm_judge/data/vicuna_bench/reference_answer/gpt-4.jsonl](fastchat/llm_judge/data/vicuna_bench/reference_answer/gpt-4.jsonl)
- [fastchat/llm_judge/download_mt_bench_pregenerated.py](fastchat/llm_judge/download_mt_bench_pregenerated.py)
- [fastchat/llm_judge/gen_api_answer.py](fastchat/llm_judge/gen_api_answer.py)
- [fastchat/llm_judge/gen_judgment.py](fastchat/llm_judge/gen_judgment.py)
- [fastchat/llm_judge/gen_model_answer.py](fastchat/llm_judge/gen_model_answer.py)
- [fastchat/llm_judge/qa_browser.py](fastchat/llm_judge/qa_browser.py)
- [fastchat/llm_judge/show_result.py](fastchat/llm_judge/show_result.py)
- [fastchat/serve/monitor/tag_openai_moderation.py](fastchat/serve/monitor/tag_openai_moderation.py)

</details>



## Purpose and Scope

This document describes the MT-bench benchmark and the LLM-as-judge evaluation system in FastChat. MT-bench is a challenging multi-turn benchmark for evaluating chat assistants, while LLM Judge uses powerful language models (like GPT-4) to automate the evaluation of model responses. Together, these systems provide a comprehensive framework for assessing LLM performance across diverse tasks.

For information about the Chatbot Arena for human evaluation, see [Leaderboard System](#5.1).

## System Overview

MT-bench and LLM Judge provide an automated framework for evaluating LLMs through a well-defined pipeline:

1. MT-bench presents challenging multi-turn questions from various categories.
2. Models generate answers to these questions via local inference or APIs.
3. A strong LLM (e.g., GPT-4) acts as a judge to evaluate the quality of answers.
4. Results are aggregated and visualized, providing automated model assessments.

```mermaid
flowchart TD
    subgraph "MT-bench & LLM Judge System"
        A["MT-bench Questions (data/mt_bench/question.jsonl)"] --> B["Model Answers (gen_model_answer.py / gen_api_answer.py)"]
        B --> C["LLM-as-Judge Evaluation (gen_judgment.py)"]
        C --> D["Result Aggregation & Visualization (show_result.py)"]
    end
    
    subgraph "Answer Generation"
        B1["Local Model Generation (get_model_answers)"] --> B
        B2["API-based Model Generation (get_answer)"] --> B
    end
    
    subgraph "Judge Modes"
        C1["Single-answer Grading (MatchSingle)"] --> C
        C2["Pairwise Comparison (MatchPair)"] --> C
        C3["Baseline Comparison (pairwise-baseline)"] --> C
    end
    
    subgraph "Result Analysis"
        D --> D1["Score Summaries"]
        D --> D2["QA Browser (qa_browser.py)"]
        D --> D3["Radar Charts"]
    end
```

Sources: [fastchat/llm_judge/README.md:1-174](), [fastchat/llm_judge/common.py:1-133](), [fastchat/llm_judge/gen_model_answer.py:1-207]()

## MT-bench: Multi-turn Benchmark

MT-bench is a benchmark consisting of 80 diverse, challenging multi-turn questions designed to evaluate chat models across various domains [fastchat/llm_judge/README.md:38-40]().

### Question Structure

Questions in MT-bench are organized by categories and follow a consistent format:

```mermaid
classDiagram
    class Question {
        question_id: string
        category: string
        turns: string[]
        reference: string[]
    }
    
    class Answer {
        question_id: string
        answer_id: string
        model_id: string
        choices: Choice[]
        tstamp: float
    }
    
    class Choice {
        index: int
        turns: string[]
    }
    
    Question "1" -- "many" Answer: answered by
    Answer "1" -- "many" Choice: contains
```

Each question can have multiple turns (typically 2), allowing for follow-up interactions to test the model's ability to maintain context [fastchat/llm_judge/common.py:135-156]().

### Question Categories

MT-bench covers diverse domains with category-specific temperature settings to optimize generation quality. Reference-based categories defined in `NEED_REF_CATS` include math, reasoning, and coding [fastchat/llm_judge/common.py:30-31]().

| Category     | Temperature | Description                       |
|--------------|-------------|-----------------------------------|
| writing      | 0.7         | Creative writing tasks            |
| roleplay     | 0.7         | Character simulation              |
| extraction   | 0.0         | Fact extraction tasks             |
| math         | 0.0         | Mathematical problem solving      |
| coding       | 0.0         | Programming challenges            |
| reasoning    | 0.0         | Logical reasoning problems        |
| stem         | 0.1         | Science/Technology/Engineering    |
| humanities   | 0.1         | History, literature, arts         |

Sources: [fastchat/llm_judge/common.py:30-50](), [fastchat/llm_judge/README.md:38-55]()

## Answer Generation Process

### Local Model Answer Generation

The `gen_model_answer.py` script generates answers using local weights. It uses `load_model` from the core FastChat model system [fastchat/llm_judge/gen_model_answer.py:86-96]().

- **Function**: `get_model_answers` [fastchat/llm_judge/gen_model_answer.py:74-191]()
- **Concurrency**: Supports Ray for distributed generation across multiple GPUs via `num_gpus_total` [fastchat/llm_judge/gen_model_answer.py:41-71]().
- **Workflow**: For each question, it initializes a conversation template, appends the turn, and calls `model.generate` [fastchat/llm_judge/gen_model_answer.py:107-128]().

### API-based Model Answer Generation

The `gen_api_answer.py` script targets external providers or local inference servers like vLLM [fastchat/llm_judge/gen_api_answer.py:1-5]().

- **Function**: `get_answer` [fastchat/llm_judge/gen_api_answer.py:27-78]()
- **Parallelism**: Uses `ThreadPoolExecutor` to handle concurrent API requests [fastchat/llm_judge/gen_api_answer.py:131-147]().
- **Backends**: Supports OpenAI, Anthropic, and PaLM-2 APIs [fastchat/llm_judge/gen_api_answer.py:52-59]().

Sources: [fastchat/llm_judge/gen_model_answer.py:1-207](), [fastchat/llm_judge/gen_api_answer.py:1-150]()

## LLM Judge Evaluation System

The evaluation is driven by `gen_judgment.py`, which prompts a "strong" model (typically GPT-4) to score or compare responses.

### Judgment Methods

1.  **Single-answer Grading (`MatchSingle`)**: The judge assigns a score (1-10) to a single model's response [fastchat/llm_judge/common.py:67-74]().
2.  **Pairwise Comparison (`MatchPair`)**: The judge compares two models' responses to determine which is better [fastchat/llm_judge/common.py:77-86]().

### Implementation Details

- **Prompting**: `run_judge_single` formats questions, answers, and references into a judge-specific template [fastchat/llm_judge/common.py:135-156]().
- **Score Extraction**: Uses regex patterns like `one_score_pattern` (`\[\[(\d+\.?\d*)\]\]`) to parse numerical scores from the judge's natural language output [fastchat/llm_judge/common.py:33-37](), [fastchat/llm_judge/common.py:175-184]().
- **Reference Support**: For math/coding, the judge receives a reference answer via `ref_answer` to improve grading accuracy [fastchat/llm_judge/common.py:138-142]().

```mermaid
sequenceDiagram
    participant J as gen_judgment.py
    participant C as common.py (run_judge_single)
    participant LLM as OpenAI/Anthropic API
    
    J->>C: play_a_match_single(match)
    C->>C: get_conversation_template(judge_model)
    C->>LLM: chat_completion(system_prompt, user_prompt)
    LLM-->>C: "The response is accurate... Score: [[9]]"
    C->>C: re.search(one_score_pattern)
    C-->>J: score=9, judgment="text..."
```

Sources: [fastchat/llm_judge/common.py:58-310](), [fastchat/llm_judge/gen_judgment.py:1-233]()

## Result Analysis and Visualization

### show_result.py
Aggregates judgments and prints statistics.
- **Single Mode**: Calculates mean scores for the first turn, second turn, and overall average [fastchat/llm_judge/show_result.py:9-37]().
- **Pairwise Mode**: Computes win rates and adjusted win rates (where a tie counts as 0.5 win) [fastchat/llm_judge/show_result.py:39-92]().

### QA Browser
A Gradio-based interface (`qa_browser.py`) for manual inspection of answers and judgments [fastchat/llm_judge/qa_browser.py:1-10]().
- **Key Functions**:
    - `display_single_answer`: Renders the conversation and the judge's explanation for a specific model [fastchat/llm_judge/qa_browser.py:84-110]().
    - `display_pairwise_answer`: Renders side-by-side comparisons of two models [fastchat/llm_judge/qa_browser.py:45-81]().
- **Data Loading**: Uses `load_questions`, `load_model_answers`, and `load_single_model_judgments` to populate the UI [fastchat/llm_judge/qa_browser.py:12-21]().

Sources: [fastchat/llm_judge/show_result.py:1-131](), [fastchat/llm_judge/qa_browser.py:1-240]()

## Agreement Computation
The script `compute_agreement.py` validates the LLM-as-judge approach by comparing its outputs against human judgments [fastchat/llm_judge/compute_agreement.py:1-7]().
- **Metrics**: Computes agreement ratios with and without ties [fastchat/llm_judge/compute_agreement.py:111-126]().
- **Human Data**: Typically uses the `mt_bench_human_judgments` dataset [fastchat/llm_judge/README.md:154-156]().

Sources: [fastchat/llm_judge/compute_agreement.py:1-140](), [fastchat/llm_judge/README.md:153-157]()

---

# Page: Prompt Classification

# Prompt Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/serve/monitor/classify/README.md](fastchat/serve/monitor/classify/README.md)
- [fastchat/serve/monitor/classify/category.py](fastchat/serve/monitor/classify/category.py)
- [fastchat/serve/monitor/classify/config.yaml](fastchat/serve/monitor/classify/config.yaml)
- [fastchat/serve/monitor/classify/display_score.py](fastchat/serve/monitor/classify/display_score.py)
- [fastchat/serve/monitor/clean_chat_data.py](fastchat/serve/monitor/clean_chat_data.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)
- [fastchat/serve/monitor/summarize_cluster.py](fastchat/serve/monitor/summarize_cluster.py)
- [fastchat/serve/monitor/topic_clustering.py](fastchat/serve/monitor/topic_clustering.py)

</details>



## Purpose and Scope

The Prompt Classification system is a specialized component within FastChat that automatically categorizes user queries from Chatbot Arena into different types (such as math, instruction following, or creative writing). This classification enables fine-grained analysis of model performance across different task categories on the Arena leaderboard, allowing for category-specific Elo ratings and filtering.

For information about the broader evaluation system, see [Evaluation System](#5), and for details on how these classifications are used in the leaderboard, see [Leaderboard System](#5.1).

## System Architecture

The system uses Large Language Models (LLMs) as automated judges to analyze prompts. It employs a factory pattern to instantiate specific category classifiers that handle different prompt engineering and parsing requirements.

### Classification System Overview

```mermaid
graph TD
    subgraph "Data Sources"
        A["Arena Log Files"] --> B["clean_battle_data.py"]
        B --> C["Cleaned Conversations"]
    end

    subgraph "Classification Logic (Code Entity Space)"
        C --> D["label.py (Main Entry)"]
        D --> E["Category (Base Class)"]
        E -- "factory" --> F["Category.create_category()"]
        
        F --> F1["CategoryHardPrompt"]
        F --> F2["CategoryIF"]
        F --> F3["CategoryMath"]
        F --> F4["CategoryCreativeWriting"]
        F --> F5["Vision Categories..."]
    end

    subgraph "External Integration"
        F1 & F2 & F3 & F4 --> G["LLM API (OpenAI/Anthropic)"]
        G --> D
        D --> H["output_file (JSONL)"]
    end

    subgraph "Presentation"
        H --> I["monitor.py"]
        I --> J["Gradio Leaderboard Filters"]
    end

    classDef default font-size:14px;
```
Sources: [fastchat/serve/monitor/classify/category.py:15-44](), [fastchat/serve/monitor/classify/config.yaml:1-29](), [fastchat/serve/monitor/monitor.py:28-40]()

## Category Taxonomy

The classification system supports both text-based and vision-based categories. Each is implemented as a specialized class with unique system prompts and regex-based parsing logic.

### Text Categories

| Category | Class Name | Purpose | Classification Criteria |
|----------|------------|---------|-------------------------|
| Hard Prompt | `CategoryHardPrompt` | Identifies high-complexity queries | Evaluates 7 criteria: Specificity, Domain Knowledge, Complexity, Problem-Solving, Creativity, Technical Accuracy, Real-world Application. [fastchat/serve/monitor/classify/category.py:50-88]() |
| Instruction Following | `CategoryIF` | Detects multi-step constraints | Rates 0-5; scores ≥4 are tagged as instruction-following. [fastchat/serve/monitor/classify/category.py:90-122]() |
| Math | `CategoryMath` | Identifies math/logic problems | Detects if prompt requires mathematical logic or reasoning. [fastchat/serve/monitor/classify/category.py:124-152]() |
| Creative Writing | `CategoryCreativeWriting` | Detects creative text requests | Identifies fiction, poetry, scripts, or roleplay. [fastchat/serve/monitor/classify/category.py:155-183]() |

### Vision Categories

| Category | Class Name | Purpose |
|----------|------------|---------|
| Captioning | `CategoryCaptioning` | Open-ended image description. [fastchat/serve/monitor/classify/category.py:186-214]() |
| OCR | `CategoryOpticalCharacterRecognition` | Reading text from images. [fastchat/serve/monitor/classify/category.py:274-302]() |
| Humor | `CategoryHumor` | Explaining memes or humor. [fastchat/serve/monitor/classify/category.py:305-333]() |
| Diagram | `CategoryDiagram` | Analyzing charts, diagrams, or figures. [fastchat/serve/monitor/classify/category.py:394-422]() |

Sources: [fastchat/serve/monitor/classify/category.py:15-443]()

## Classification Process Flow

The lifecycle of a prompt classification task moves from raw text to structured metadata.

```mermaid
sequenceDiagram
    participant Config as "config.yaml"
    participant Label as "label.py"
    participant Cat as "Category Object"
    participant API as "LLM API"

    Label->>Config: Read task_name & model_name
    Label->>Cat: create_category(name)
    
    loop For each prompt
        Label->>Cat: pre_process(prompt)
        Cat-->>Label: Returns List[Dict] (System + User messages)
        
        Label->>API: Call API (temperature=0.0)
        API-->>Label: Returns judgment string
        
        Label->>Cat: post_process(judgment)
        Cat->>Cat: get_score(judgment) via regex
        Cat-->>Label: Returns Dict[Tag, Bool]
    end
    
    Label->>Label: Write to output_file
```
Sources: [fastchat/serve/monitor/classify/category.py:50-88](), [fastchat/serve/monitor/classify/config.yaml:9-23]()

## Implementation Details

### Category Implementation
Every category must implement the `Category` interface. The `pre_process` method typically formats the user prompt into a specific conversation template for the LLM judge.

Example: `CategoryHardPrompt` uses a system prompt that explicitly lists 7 criteria and requests a Python array format as output.
[fastchat/serve/monitor/classify/category.py:55-64]()

### Data Extraction
Extraction is performed via the `get_score` method, which utilizes compiled regex patterns to find specific markers in the LLM response (e.g., `<score>X</score>` or `[...]`).
[fastchat/serve/monitor/classify/category.py:66-78](), [fastchat/serve/monitor/classify/category.py:98-106]()

## Integration with Arena Leaderboard

Classification results are integrated into the `monitor.py` dashboard. The `key_to_category_name` mapping in `monitor_md.py` translates internal `name_tag` values (like `if_v0.1`) into human-readable labels (like `Instruction Following`) for the Gradio UI.

| Internal Tag | Leaderboard Display Name |
|--------------|--------------------------|
| `math_v0.1` | "Math" |
| `if_v0.1` | "Instruction Following" |
| `criteria_v0.1` | "Hard Prompts" |

Sources: [fastchat/serve/monitor/monitor.py:28-40](), [fastchat/serve/monitor/monitor_md.py:57-121]()

## Usage and Evaluation

### Running the Classifier
Classification is triggered via `label.py`. For vision tasks, the `--vision` flag is required to handle image paths defined in the config.

```bash
# Text classification
python label.py --config config.yaml

# Vision classification
python label.py --config config.yaml --vision
```
Sources: [fastchat/serve/monitor/classify/README.md:27-32]()

### Evaluation
The `display_score.py` script compares classifier predictions against ground truth labels stored in `label_bench/`. It calculates Accuracy, Precision, and Recall to validate the LLM judge's performance.

```bash
python display_score.py --bench if_bench --display-conflict
```
Sources: [fastchat/serve/monitor/classify/display_score.py:15-45]()

## Clustering and Summarization
Beyond categorical classification, FastChat includes tools for discovery:
1. **topic_clustering.py**: Uses `SentenceTransformer` and `KMeans` to group similar prompts. [fastchat/serve/monitor/topic_clustering.py:107-123]()
2. **summarize_cluster.py**: Prompts an LLM to generate a concise title (less than 8 words) for each cluster. [fastchat/serve/monitor/summarize_cluster.py:44-53]()

Sources: [fastchat/serve/monitor/topic_clustering.py](), [fastchat/serve/monitor/summarize_cluster.py]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dummy_conversation.json](data/dummy_conversation.json)
- [fastchat/data/clean_sharegpt.py](fastchat/data/clean_sharegpt.py)
- [fastchat/data/hardcoded_questions.py](fastchat/data/hardcoded_questions.py)
- [fastchat/data/optional_clean.py](fastchat/data/optional_clean.py)
- [fastchat/data/split_long_conversation.py](fastchat/data/split_long_conversation.py)
- [fastchat/model/apply_lora.py](fastchat/model/apply_lora.py)
- [fastchat/serve/monitor/inspect_conv.py](fastchat/serve/monitor/inspect_conv.py)
- [fastchat/train/train.py](fastchat/train/train.py)
- [fastchat/train/train_flant5.py](fastchat/train/train_flant5.py)
- [fastchat/train/train_lora.py](fastchat/train/train_lora.py)
- [format.sh](format.sh)
- [playground/deepspeed_config_s2.json](playground/deepspeed_config_s2.json)
- [playground/deepspeed_config_s3.json](playground/deepspeed_config_s3.json)
- [scripts/test_readme_train.sh](scripts/test_readme_train.sh)
- [scripts/train_lora.sh](scripts/train_lora.sh)

</details>



The Training System in FastChat provides the infrastructure for fine-tuning large language models (LLMs). It supports multiple training methodologies including full supervised fine-tuning (SFT) and parameter-efficient techniques like LoRA/QLoRA. The system is designed to handle various architectures, including decoder-only models (LLaMA, Vicuna) and encoder-decoder models (FLAN-T5).

This page provides a high-level overview of the training components. For detailed technical information, please refer to the child pages listed below.

## Architecture Overview

The training infrastructure bridges raw conversation data with optimized model weights through a pipeline of data cleaning, template application, and distributed training execution.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw Data (ShareGPT)"] --> B["Data Processing Pipeline"]
        B --> C["Cleaned JSON"]
    end

    subgraph "Training Infrastructure"
        C --> D["make_supervised_data_module"]
        D --> E["SupervisedDataset / LazySupervisedDataset"]
        
        E --> F["Trainer (HuggingFace)"]
        
        subgraph "Optimization Engines"
            F --> G["DeepSpeed (ZeRO 2/3)"]
            F --> H["PyTorch FSDP"]
            F --> I["Flash Attention Patches"]
        end
    end

    subgraph "Training Methods"
        F --> J["Full SFT (train.py)"]
        F --> K["LoRA/QLoRA (train_lora.py)"]
        F --> L["Seq2Seq (train_flant5.py)"]
    end

    J --> M["Full Model Weights"]
    K --> N["LoRA Adapters"]
    N --> O["apply_lora.py"]
    O --> M
```
Sources: [fastchat/train/train.py:180-232](), [fastchat/train/train_lora.py:104-165](), [fastchat/model/apply_lora.py:17-38]()

## Core Components

### Supervised Fine-tuning (SFT)
FastChat's SFT implementation is based on the Stanford Alpaca pipeline but extended for multi-turn conversations. It utilizes `transformers.Trainer` and supports standard decoder-only models.
- **Entry points**: `train.py` for standard training and `train_mem.py` for memory-optimized training using FSDP.
- **Templates**: Uses `get_conversation_template` to ensure training data matches inference formatting.
- **For details, see [Supervised Fine-tuning](#6.1)**.

Sources: [fastchat/train/train.py:92-111](), [fastchat/train/train.py:256-318]()

### LoRA & QLoRA Training
For parameter-efficient fine-tuning, FastChat integrates the PEFT library to support LoRA. This allows training on consumer-grade hardware by updating only a small subset of weights.
- **Quantization**: Supports 4-bit and 8-bit training via `BitsAndBytesConfig`.
- **Merging**: Includes `apply_lora.py` to merge adapter weights back into the base model for deployment.
- **For details, see [LoRA Training](#6.2)**.

Sources: [fastchat/train/train_lora.py:56-66](), [fastchat/train/train_lora.py:138-145](), [fastchat/model/apply_lora.py:33-33]()

### Data Processing Pipeline
The system includes a robust pipeline for converting raw conversation data (like ShareGPT) into the tokenized format required for training.
- **Cleaning**: Scripts like `clean_sharegpt.py` handle HTML-to-markdown conversion and deduplication.
- **Formatting**: `preprocess()` masks user instructions so the model only learns to predict assistant responses (`IGNORE_TOKEN_ID`).
- **For details, see [Data Processing](#6.3)**.

Sources: [fastchat/data/clean_sharegpt.py:41-63](), [fastchat/train/train.py:125-157]()

## Training Configuration Space

The system maps high-level training requirements to specific code entities and configurations.

```mermaid
graph LR
    subgraph "Natural Language Requirements"
        Req1["'I need to train on 80GB A100s'"]
        Req2["'I need to train on 24GB RTX 3090s'"]
        Req3["'I have 100k multi-turn dialogues'"]
    end

    subgraph "Code Entity Space"
        Req1 --> FSDP["train_mem.py + --fsdp"]
        Req2 --> QLORA["train_lora.py + --q_lora True"]
        Req3 --> LAZY["LazySupervisedDataset"]
    end

    subgraph "Implementation"
        FSDP --> LlamaLayer["'LlamaDecoderLayer' wrapping"]
        QLORA --> BNB["BitsAndBytesConfig"]
        LAZY --> Preprocess["preprocess() on __getitem__"]
    end
```
Sources: [scripts/test_readme_train.sh:1-24](), [fastchat/train/train_lora.py:121-145](), [fastchat/train/train.py:205-232]()

## Optimization & Memory Efficiency

FastChat implements several state-of-the-art techniques to enable training of large models:

| Technique | Implementation | Benefit |
| :--- | :--- | :--- |
| **FSDP** | `FullyShardedDataParallel` in `train_mem.py` | Shards model states across GPUs to fit 7B+ models. |
| **DeepSpeed** | `deepspeed_config_s2/3.json` | ZeRO-2/3 optimizations for parameter/optimizer sharding. |
| **Flash Attention** | `llama_flash_attn_monkey_patch.py` | Replaces standard attention with memory-efficient kernels. |
| **Gradient Checkpointing** | `model.gradient_checkpointing_enable()` | Reduces activation memory at the cost of compute. |
| **Lazy Loading** | `LazySupervisedDataset` | Avoids loading the entire tokenized dataset into RAM. |

Sources: [fastchat/train/train.py:81-90](), [playground/deepspeed_config_s3.json:10-28](), [fastchat/train/llama_flash_attn_monkey_patch.py:13-107](), [fastchat/train/train.py:205-232]()

---

# Page: Supervised Fine-tuning

# Supervised Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dummy_conversation.json](data/dummy_conversation.json)
- [docs/commands/conv_release.md](docs/commands/conv_release.md)
- [docs/training.md](docs/training.md)
- [fastchat/model/model_chatglm.py](fastchat/model/model_chatglm.py)
- [fastchat/model/model_codet5p.py](fastchat/model/model_codet5p.py)
- [fastchat/model/model_falcon.py](fastchat/model/model_falcon.py)
- [fastchat/serve/monitor/inspect_conv.py](fastchat/serve/monitor/inspect_conv.py)
- [fastchat/train/llama2_flash_attn_monkey_patch.py](fastchat/train/llama2_flash_attn_monkey_patch.py)
- [fastchat/train/llama_flash_attn_monkey_patch.py](fastchat/train/llama_flash_attn_monkey_patch.py)
- [fastchat/train/llama_xformers_attn_monkey_patch.py](fastchat/train/llama_xformers_attn_monkey_patch.py)
- [fastchat/train/train.py](fastchat/train/train.py)
- [fastchat/train/train_lora_t5.py](fastchat/train/train_lora_t5.py)
- [fastchat/train/train_mem.py](fastchat/train/train_mem.py)
- [fastchat/train/train_with_template.py](fastchat/train/train_with_template.py)
- [fastchat/train/train_xformers.py](fastchat/train/train_xformers.py)
- [scripts/test_readme_train.sh](scripts/test_readme_train.sh)
- [scripts/train_vicuna_13b.sh](scripts/train_vicuna_13b.sh)
- [scripts/train_vicuna_7b.sh](scripts/train_vicuna_7b.sh)

</details>



This document explains the supervised fine-tuning (SFT) process in FastChat. Supervised fine-tuning enables training large language models (LLMs) on conversational data to improve their instruction-following capabilities and alignment with human preferences. This page covers the full SFT process, from data preparation to model training, including memory-efficient optimizations like Flash Attention and FSDP.

## 1. Overview

Supervised fine-tuning is a critical component in FastChat's training system. It takes a pre-trained language model and fine-tunes it on conversation data consisting of human prompts and assistant responses, allowing the model to learn the desired conversational style and behavior.

```mermaid
graph TD
    Base["Pre-trained Base Model"] --> SFT["Supervised Fine-tuning Process"]
    ConvData["Conversation Data"] --> SFT
    SFT --> Tuned["Fine-tuned Conversation Model"]
    Tuned --> Serving["Model Serving System"]
    
    subgraph "SFT Process Details"
        PreP["Data Preprocessing"] --> Train["Training Loop"]
        Train --> Save["Model Saving"]
    end
```

Sources: [fastchat/train/train.py:255-317](), [docs/training.md:1-28]()

## 2. System Architecture

The SFT system follows a modular design that handles data processing, model configuration, and training. It leverages HuggingFace's `Trainer` API but extends it with custom data handling and memory optimizations.

```mermaid
graph TD
    subgraph "Data Pipeline (fastchat/train/train.py)"
        DP1["raw_data (JSON)"] --> DP2["preprocess()"]
        DP2 --> DP3["apply_conversation_template()"]
        DP3 --> DP4["mask_targets()"]
    end

    subgraph "Model Configuration (fastchat/train/train.py)"
        MC1["ModelArguments"] --> MC4["transformers.AutoModel.from_pretrained"]
        MC2["DataArguments"] --> MC4
        MC3["TrainingArguments"] --> MC4
        MC4 --> MC5["Flash Attention Monkey Patch"]
    end

    subgraph "Training Loop (fastchat/train/train.py)"
        TL1["transformers.Trainer"] --> TL2["trainer.train()"]
        TL2 --> TL3["trainer_save_model_safe()"]
    end

    DP4 --> TL1
    MC5 --> TL1
```

Sources: [fastchat/train/train.py:36-72](), [fastchat/train/train.py:255-317](), [fastchat/train/train_mem.py:4-13]()

## 3. Data Format and Processing

### 3.1 Data Format
The training data consists of conversations between a human and an assistant. Each conversation is structured as a JSON object with an `id` field and a `conversations` array containing messages with `from` and `value` fields.

Sources: [data/dummy_conversation.json:1-168]()

### 3.2 Data Processing Pipeline
The data processing pipeline converts raw conversation data into tokenized input suitable for training. FastChat supports two dataset classes: `SupervisedDataset` (eager loading) and `LazySupervisedDataset` (on-the-fly processing for large datasets).

The `preprocess` function [fastchat/train/train.py:92-177]() performs:
1.  **Template Application**: Uses `get_conversation_template("vicuna")` to format the dialogue.
2.  **Tokenization**: Converts the prompt string into `input_ids`.
3.  **Target Masking**: Only the assistant's response tokens contribute to the loss. User instructions are masked with `IGNORE_TOKEN_ID` (default -100).

Sources: [fastchat/train/train.py:92-177](), [fastchat/train/train.py:180-233](), [fastchat/train/train_with_template.py:144-195]()

## 4. Memory-Efficient Training

FastChat implements several strategies to train large models on limited hardware.

### 4.1 Flash Attention Monkey Patching
To reduce memory consumption and increase speed, FastChat monkey-patches HuggingFace's Llama implementation to use Flash Attention. This is handled in `fastchat/train/llama_flash_attn_monkey_patch.py` for Llama-1 and `fastchat/train/llama2_flash_attn_monkey_patch.py` for Llama-2.

The `replace_llama_attn_with_flash_attn` function [fastchat/train/llama2_flash_attn_monkey_patch.py:132-142]() replaces the standard `LlamaAttention.forward` with a custom `forward` [fastchat/train/llama2_flash_attn_monkey_patch.py:32-103]() that calls `flash_attn_func`.

### 4.2 Distributed Training (FSDP & DeepSpeed)
FastChat supports PyTorch Fully Sharded Data Parallel (FSDP) and DeepSpeed.
-   **FSDP**: Enabled via `--fsdp`. The system includes `trainer_save_model_safe` [fastchat/train/train.py:81-89]() to correctly gather and save the model state dict when using FSDP with CPU offloading.
-   **DeepSpeed**: Supported for LoRA and QLoRA training [docs/training.md:32-60]().

### 4.3 Gradient Checkpointing
Enabled via `--gradient_checkpointing True`. This reduces memory usage by recomputing activations during the backward pass instead of storing them during the forward pass.

Sources: [fastchat/train/train_mem.py:4-8](), [fastchat/train/llama2_flash_attn_monkey_patch.py:132-142](), [fastchat/train/train.py:81-89](), [docs/training.md:27]()

## 5. Specialized Training Scripts

FastChat provides multiple entry points for different training scenarios:

| Script | Purpose |
| :--- | :--- |
| `train.py` | Standard supervised fine-tuning. |
| `train_mem.py` | SFT with Flash Attention monkey patches applied automatically. |
| `train_with_template.py` | SFT with support for custom conversation templates and system messages. |
| `train_flant5.py` | Specialized script for fine-tuning encoder-decoder models like T5. |
| `train_lora.py` | Parameter-efficient fine-tuning using LoRA/QLoRA. |

### 5.1 Template-Based Training
The `train_with_template.py` script allows for more flexible data formatting. It uses `apply_prompt_template` [fastchat/train/train_with_template.py:80-97]() to dynamically set system messages and handle different separator styles (e.g., `SeparatorStyle.LLAMA2`, `SeparatorStyle.CHATML`).

Sources: [fastchat/train/train_mem.py:1-13](), [fastchat/train/train_with_template.py:80-97](), [fastchat/train/train_lora_t5.py:109-202]()

## 6. Training Execution Examples

### 6.1 Vicuna Fine-tuning (Full Parameters)
Using `torchrun` for distributed training with FSDP:
```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_mem.py \
    --model_name_or_path meta-llama/Llama-2-7b-hf \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --gradient_checkpointing True \
    --lazy_preprocess True
```
Sources: [scripts/test_readme_train.sh:1-24]()

### 6.2 FastChat-T5 Fine-tuning
Fine-tuning Flan-T5 with specific FSDP wrapping for `T5Block`:
```bash
torchrun --nproc_per_node=4 fastchat/train/train_flant5.py \
    --model_name_or_path google/flan-t5-xl \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap T5Block \
    --gradient_checkpointing True 
```
Sources: [docs/training.md:4-28]()

## 7. Training Logic Flow

The following diagram bridges the high-level training request to the specific code entities involved in the supervised fine-tuning lifecycle.

```mermaid
sequenceDiagram
    participant CLI as torchrun/deepspeed
    participant Main as fastchat/train/train.py::train()
    participant Data as fastchat/train/train.py::SupervisedDataset
    participant Patch as fastchat/train/llama2_flash_attn_monkey_patch.py
    participant Trainer as transformers.Trainer

    CLI->>Main: Launch training script
    Main->>Patch: replace_llama_attn_with_flash_attn()
    Main->>Data: __init__(raw_data, tokenizer)
    Data->>Main: preprocess(sources, tokenizer)
    Main->>Trainer: Initialize with model, data, args
    Trainer->>Trainer: train()
    Trainer->>Main: trainer_save_model_safe()
```

Sources: [fastchat/train/train.py:255-317](), [fastchat/train/train_mem.py:4-13](), [fastchat/train/train.py:81-89]()

---

# Page: LoRA Training

# LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/model/apply_lora.py](fastchat/model/apply_lora.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/train/train_flant5.py](fastchat/train/train_flant5.py)
- [fastchat/train/train_lora.py](fastchat/train/train_lora.py)
- [playground/deepspeed_config_s2.json](playground/deepspeed_config_s2.json)
- [playground/deepspeed_config_s3.json](playground/deepspeed_config_s3.json)
- [scripts/train_lora.sh](scripts/train_lora.sh)

</details>



## Purpose and Scope

This document describes FastChat's implementation of LoRA (Low-Rank Adaptation) training, a parameter-efficient fine-tuning method for large language models. The LoRA approach reduces memory requirements and speeds up training by only updating a small number of adapter parameters instead of the entire model. This page covers the implementation details, configuration options, training process, and integration with DeepSpeed for distributed training.

For information about full model fine-tuning, see [Supervised Fine-tuning](#6.1).

## LoRA Overview

LoRA enables efficient fine-tuning of large language models by freezing the pre-trained model weights and injecting trainable rank decomposition matrices into each layer of the Transformer architecture. This dramatically reduces the number of trainable parameters while maintaining model quality.

```mermaid
graph LR
    Input["Input"] --> PretrainedModel["Pretrained Model Parameters\n(Frozen)"]
    Input --> LoRAAdapters["LoRA Adapters\n(Trainable)"]
    PretrainedModel --> Addition["+ (Addition)"]
    LoRAAdapters --> Addition
    Addition --> Output["Output"]
    
    subgraph "LoRA Adapter"
    Matrix["Weight Matrix W"] --> Low["Low-rank Matrix A\nr << d"]
    Low --> High["High-rank Matrix B\nr << d"]
    High --> Scaled["Scaled Output\n(W + AB × alpha/r)"]
    end
```

Sources: [fastchat/train/train_lora.py:147-165]().

## LoRA Architecture in FastChat

The following diagram illustrates how LoRA training is implemented in FastChat, bridging the training scripts to the underlying PEFT and Transformers entities.

```mermaid
graph TD
    "train_lora.py"["train_lora.py"] --> "LoraArguments"["LoraArguments (dataclass)"]
    "train_lora.py" --> "get_peft_model"["peft.get_peft_model()"]
    "LoraArguments" --> "LoraConfig"["peft.LoraConfig"]
    
    "LoraConfig" --> "get_peft_model"
    "AutoModelForCausalLM"["transformers.AutoModelForCausalLM"] --> "get_peft_model"
    
    "get_peft_model" --> "PeftModel"["peft.PeftModel"]
    
    "PeftModel" --> "Trainer"["transformers.Trainer"]
    "make_supervised_data_module"["fastchat.train.train.make_supervised_data_module"] --> "Trainer"
    
    "Trainer" --> "train_method"["Trainer.train()"]
    "train_method" --> "SavedAdapters"["Saved LoRA Adapters"]
    
    "SavedAdapters" --> "apply_lora"["fastchat.model.apply_lora.apply_lora()"]
    "apply_lora" --> "merge_and_unload"["PeftModel.merge_and_unload()"]
```

Sources: [fastchat/train/train_lora.py:56-66](), [fastchat/train/train_lora.py:104-191](), [fastchat/model/apply_lora.py:17-38]().

## Key Components

### LoRA Configuration

The `LoraArguments` dataclass defines the parameters for LoRA training:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `lora_r` | Rank of the low-rank matrices | 8 |
| `lora_alpha` | Scaling factor for the LoRA adapters | 16 |
| `lora_dropout` | Dropout probability for LoRA layers | 0.05 |
| `lora_target_modules` | Modules to apply LoRA to | `["q_proj", "v_proj"]` |
| `lora_bias` | How to handle bias parameters | `"none"` |
| `q_lora` | Whether to use quantized LoRA | `False` |

Sources: [fastchat/train/train_lora.py:56-66]()

### Training Configuration

FastChat extends the Hugging Face `TrainingArguments` with additional parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `cache_dir` | Directory to cache models | `None` |
| `optim` | Optimizer type | `"adamw_torch"` |
| `model_max_length` | Maximum sequence length | 512 |
| `flash_attn` | Whether to use Flash Attention | `False` |

Sources: [fastchat/train/train_lora.py:42-52]()

## Training Process

The LoRA training process in FastChat follows these steps:

```mermaid
sequenceDiagram
    participant Script as train_lora.py
    participant HF as transformers.AutoModel
    participant PEFT as peft.get_peft_model
    participant DS as deepspeed
    
    Script->>HF: from_pretrained(quantization_config=BitsAndBytesConfig)
    Note over HF: If q_lora=True, load in 4-bit
    
    Script->>PEFT: get_peft_model(model, LoraConfig)
    Note over PEFT: Wrap model with adapters
    
    alt ZeRO-3 Enabled
        Script->>DS: deepspeed.is_deepspeed_zero3_enabled()
        DS-->>Script: True
        Script->>Script: get_peft_state_maybe_zero_3()
        Note right of Script: Gathers params across ranks
    end
    
    Script->>Script: Trainer.train()
    Script->>Script: model.save_pretrained()
```

Sources: [fastchat/train/train_lora.py:104-222](), [fastchat/train/train_lora.py:79-101]().

## QLoRA Support

FastChat supports QLoRA (Quantized LoRA), which quantizes the base model to 4-bit precision using `BitsAndBytesConfig` while keeping LoRA adapters at higher precision. 

When `q_lora` is enabled:
1. The model is loaded with `load_in_4bit=True` [fastchat/train/train_lora.py:139]().
2. `prepare_model_for_kbit_training` is called to set up gradient checkpointing and input requirements [fastchat/train/train_lora.py:157-159]().
3. It uses `nf4` quantization type and double quantization [fastchat/train/train_lora.py:141-142]().

Sources: [fastchat/train/train_lora.py:121-165]().

## DeepSpeed Integration

FastChat integrates with DeepSpeed for efficient distributed training, supporting both ZeRO Stage 2 and Stage 3 optimizations. Configurations are provided in `playground/`.

| DeepSpeed Feature | Configuration File | Description |
|-------------------|-------------------|-------------|
| ZeRO Stage 2 | `playground/deepspeed_config_s2.json` | Partitions optimizer states across GPUs with CPU offloading [playground/deepspeed_config_s2.json:2-6](). |
| ZeRO Stage 3 | `playground/deepspeed_config_s3.json` | Partitions optimizer states, gradients, and parameters across GPUs [playground/deepspeed_config_s3.json:10-28](). |

Note: ZeRO Stage 3 requires special handling for saving weights via `get_peft_state_maybe_zero_3` to gather parameters from all ranks [fastchat/train/train_lora.py:79-101]().

Sources: [playground/deepspeed_config_s2.json](), [playground/deepspeed_config_s3.json](), [fastchat/train/train_lora.py:123-126]().

## Applying LoRA Weights

FastChat provides the `apply_lora.py` script to merge LoRA weights with a base model for deployment.

The function `apply_lora` in `fastchat/model/apply_lora.py` performs the following:
1. Loads the base model using `AutoModelForCausalLM.from_pretrained` [fastchat/model/apply_lora.py:19-21]().
2. Wraps it with the adapter using `PeftModel.from_pretrained` [fastchat/model/apply_lora.py:26-30]().
3. Merges the weights into the base model using `merge_and_unload()` [fastchat/model/apply_lora.py:33]().
4. Saves the resulting model [fastchat/model/apply_lora.py:36]().

Sources: [fastchat/model/apply_lora.py:17-48]().

## PEFT Weight Sharing

FastChat includes a mechanism to share base weights among multiple LoRA adapters in a serving environment. This is controlled by the `PEFT_SHARE_BASE_WEIGHTS` environment variable [fastchat/model/model_adapter.py:51-53](). When enabled, it allows more efficient memory usage when multiple fine-tuned versions of the same base model are hosted on the same worker.

Sources: [fastchat/model/model_adapter.py:49-53]().

## Example Usage

To train a model using LoRA with DeepSpeed integration as defined in the standard script:

```bash
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path lmsys/vicuna-7b-v1.5 \
    --lora_r 8 \
    --lora_alpha 16 \
    --data_path $DATA_PATH \
    --output_dir ./checkpoints \
    --q_lora False \
    --deepspeed $PATH_TO_DEEPSPEED_CONFIG
```

Sources: [scripts/train_lora.sh:1-30]().

## Supported Model Types

FastChat supports LoRA training for:

1. **Causal language models** (e.g., Llama, Vicuna) via `train_lora.py` [fastchat/train/train_lora.py:134]().
2. **Encoder-decoder models** (e.g., T5, Flan-T5) via `train_lora_t5.py`. Note that `fastchat/train/train_flant5.py` provides the standard fine-tuning logic for T5 architectures [fastchat/train/train_flant5.py:35-139]().

Sources: [fastchat/train/train_lora.py](), [fastchat/train/train_flant5.py]().

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commands/data_cleaning.md](docs/commands/data_cleaning.md)
- [docs/dataset_release.md](docs/dataset_release.md)
- [fastchat/data/clean_sharegpt.py](fastchat/data/clean_sharegpt.py)
- [fastchat/data/convert_alpaca.py](fastchat/data/convert_alpaca.py)
- [fastchat/data/extract_gpt4_only.py](fastchat/data/extract_gpt4_only.py)
- [fastchat/data/extract_single_round.py](fastchat/data/extract_single_round.py)
- [fastchat/data/filter_wrong_format.py](fastchat/data/filter_wrong_format.py)
- [fastchat/data/get_stats.py](fastchat/data/get_stats.py)
- [fastchat/data/hardcoded_questions.py](fastchat/data/hardcoded_questions.py)
- [fastchat/data/merge.py](fastchat/data/merge.py)
- [fastchat/data/optional_clean.py](fastchat/data/optional_clean.py)
- [fastchat/data/optional_replace.py](fastchat/data/optional_replace.py)
- [fastchat/data/prepare_all.py](fastchat/data/prepare_all.py)
- [fastchat/data/sample.py](fastchat/data/sample.py)
- [fastchat/data/split_long_conversation.py](fastchat/data/split_long_conversation.py)
- [fastchat/model/apply_delta.py](fastchat/model/apply_delta.py)
- [fastchat/model/make_delta.py](fastchat/model/make_delta.py)
- [fastchat/train/train_baichuan.py](fastchat/train/train_baichuan.py)
- [format.sh](format.sh)

</details>



## Purpose and Scope

This document details the data processing pipeline in FastChat used to transform raw conversation data (typically from sources like ShareGPT) into clean, properly formatted training data for language model fine-tuning. The system handles HTML conversion, cleaning, language filtering, conversation splitting, and proper formatting for training. 

For information about the actual training processes that use this processed data, refer to **6.1 Supervised Fine-tuning** and **6.2 LoRA Training**.

## Data Processing Pipeline Overview

FastChat provides a comprehensive pipeline for processing conversation data, primarily orchestrated by the `prepare_all.py` script. This pipeline takes raw HTML data (often from ShareGPT) and transforms it through multiple cleaning and formatting steps.

### Data Processing Workflow

The following diagram illustrates the sequential execution of the pipeline as defined in `fastchat/data/prepare_all.py`.

```mermaid
graph TD
    Raw["Raw HTML Data"] --> Clean["clean_sharegpt.py"]
    Clean --> LangFilter["optional_clean.py"]
    LangFilter --> Split["split_long_conversation.py"]
    Split --> FormatFilter["filter_wrong_format.py"]
    FormatFilter --> TrainTest["split_train_test.py"]
    
    HardcodedQ["hardcoded_questions.py"] --> Merge["merge.py"]
    TrainTest --> Merge
    
    Merge --> GPT4Only["extract_gpt4_only.py"]
    Merge --> SingleRound["extract_single_round.py"]
    
    GPT4Only & SingleRound --> FinalData["Final Processed Data"]
```

The complete pipeline executes these steps in sequence:

1. Clean ShareGPT data (HTML to markdown, deduplication).
2. Filter by language (e.g., skip Korean).
3. Split long conversations based on the model's max length (e.g., 4k, 8k).
4. Filter out conversations with wrong formats (e.g., broken list indices).
5. Split into train/test sets (default ratio 0.99).
6. Generate hardcoded identity questions for the model (e.g., "Who are you?").
7. Merge training data with hardcoded identity questions.
8. Extract GPT-4 only data and single-round conversations for specific training sets.

Sources: [fastchat/data/prepare_all.py:27-42]()

## Data Cleaning

### HTML to Markdown Conversion

The data cleaning process begins with `clean_sharegpt.py`, which handles the conversion of HTML content to clean markdown format using `markdownify` and `bs4`.

```mermaid
graph TD
    HTML["HTML Conversation"] --> Convert["html_to_markdown()"]
    Convert --> CodeFormat["reformat_code()"]
    CodeFormat --> RemoveNoise["Regenerate/Copy Patterns"]
    RemoveNoise --> BlockWords["contain_blocked_words()"]
    BlockWords --> Deduplicate["ID & Content Deduplication"]
    Deduplicate --> Validate["clean_html_one_sample()"]
    Validate --> CleanData["Clean Conversation Data"]
```

Key cleaning functions include:

- `html_to_markdown()`: Removes HTML tags (`div`, `span`) and converts to markdown format [fastchat/data/clean_sharegpt.py:41-63]().
- `reformat_code()`: Properly formats code blocks with language indicators by looking for "Copy code" strings [fastchat/data/clean_sharegpt.py:31-38]().
- `contain_blocked_words()`: Filters out content with unwanted terms like "openai" or "chatgpt" [fastchat/data/clean_sharegpt.py:66-71]().
- `contain_blocked_responses()`: Removes standard error responses such as "Too many requests" [fastchat/data/clean_sharegpt.py:74-83]().

The function `clean_html_all()` orchestrates these steps using a `ProcessPoolExecutor` for parallel processing and performs deduplication by checking both conversation IDs and the values of the first two turns [fastchat/data/clean_sharegpt.py:141-215]().

Sources: [fastchat/data/clean_sharegpt.py:20-215]()

### Language Filtering

After basic cleaning, `optional_clean.py` allows filtering based on language using the `polyglot` and `pycld2` libraries:

```bash
python3 -m fastchat.data.optional_clean --in sharegpt_clean.json --out sharegpt_clean_lang.json --skip-lang SOME_LANGUAGE_CODE
```

The script detects the language of the concatenated conversation text. It can:
- Keep only specific languages via `--keep-lang` [fastchat/data/optional_clean.py:30-31]().
- Skip specific languages via `--skip-lang` [fastchat/data/optional_clean.py:33-34]().
- Optionally filter out repetitive number patterns (e.g., more than 8 consecutive digits) with `--reduce-rep` [fastchat/data/optional_clean.py:37-42]().

Sources: [fastchat/data/optional_clean.py:21-44](), [docs/commands/data_cleaning.md:15]()

## Conversation Processing

### Splitting Long Conversations

The `split_long_conversation.py` script handles conversations that exceed the model's maximum context length.

The process:
1. Tokenizes each message using the target model's tokenizer [fastchat/data/split_long_conversation.py:35]().
2. Calculates the token length of each turn (human + assistant) [fastchat/data/split_long_conversation.py:46]().
3. If a conversation exceeds `max_length`, it is split into multiple samples [fastchat/data/split_long_conversation.py:47-50]().
4. Each split conversation maintains the correct turn structure using `make_sample()` [fastchat/data/split_long_conversation.py:18-24]().
5. `filter_invalid_roles()` ensures that the final sequences always alternate between "human" and "gpt" roles starting with "human" [fastchat/data/split_long_conversation.py:86-102]().

Sources: [fastchat/data/split_long_conversation.py:18-102]()

### Identity Question Generation

The `hardcoded_questions.py` script generates identity-related questions to define the model's persona (e.g., "Vicuna" trained by "LMSYS"). It generates combinations of multiple questions (e.g., "Who are you?") and predefined answers (e.g., "I am Vicuna...") to ensure the model responds consistently about its origin and creators [fastchat/data/hardcoded_questions.py:7-169]().

Sources: [fastchat/data/hardcoded_questions.py:7-169]()

## Data Formatting for Training

### Processing for Model Training

During training (as seen in `train_baichuan.py`), raw JSON data is converted into tensors.

```mermaid
graph TD
    Raw["Raw Conversation JSON"] --> Template["apply_prompt_template()"]
    Template --> Tokenize["tokenize_conversations()"]
    Tokenize --> MaskTargets["mask_targets()"]
    MaskTargets --> DataDict["Dataset Dict (input_ids, labels, mask)"]
```

Key implementation details:
- **`apply_prompt_template`**: Uses `get_conversation_template("vicuna")` to format the conversation with separators (`sep`, `sep2`) and role headers [fastchat/train/train_baichuan.py:80-97]().
- **`mask_targets`**: This is critical for Supervised Fine-Tuning (SFT). It identifies the prompt portions of the sequence and sets their corresponding label values to `IGNORE_TOKEN_ID` (-100). This ensures the loss is only calculated on the assistant's responses [fastchat/train/train_baichuan.py:112-148]().
- **`LazySupervisedDataset`**: Loads and preprocesses samples on-the-fly to save system memory during large-scale training [fastchat/train/train_baichuan.py:207]().

Sources: [fastchat/train/train_baichuan.py:80-237]()

## Model Delta Weight Processing

FastChat supports "delta weights" to distribute fine-tuned models without violating base model licenses (like the original LLaMA license).

### Creating and Applying Deltas

- **`make_delta.py`**: Subtracts base model weights from the target model weights (`param.data -= base.state_dict()[name]`) [fastchat/model/make_delta.py:27-29]().
- **`apply_delta.py`**: Adds delta weights back to a base model. It includes an `apply_delta_low_cpu_mem` function that splits large files and uses disk as swap to apply weights on machines with limited RAM (below 10GB) [fastchat/model/apply_delta.py:70-118]().

Sources: [fastchat/model/apply_delta.py:70-118](), [fastchat/model/make_delta.py:14-48]()

## Data Statistics Tools

The `get_stats.py` script analyzes the dataset to provide token-level insights. It calculates:
- Total sequences and tokens [fastchat/data/get_stats.py:72-73]().
- Average turns per conversation [fastchat/data/get_stats.py:74]().
- Histograms of sequence lengths (e.g., counts for 0-1024 tokens, 1024-2048 tokens, etc.) [fastchat/data/get_stats.py:78-82]().

Sources: [fastchat/data/get_stats.py:37-83]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [docs/gptq.md](docs/gptq.md)
- [fastchat/model/compression.py](fastchat/model/compression.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/modules/gptq.py](fastchat/modules/gptq.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



This page documents the advanced features and optimizations available in FastChat that allow users to achieve better performance, support specialized model architectures, and leverage optimized inference engines. For basic setup information, see [Installation & Setup](#1.2), and for information about training models, see [Training System](#6).

## Model Compression

FastChat includes built-in model compression capabilities that allow you to reduce the memory footprint of large language models while maintaining reasonable performance.

### Group-wise Quantization

Group-wise quantization is implemented in FastChat as a technique to reduce model memory usage. It works by quantizing weights in groups, allowing for efficient storage and computation.

```mermaid
flowchart TD
    subgraph "CompressionProcess"
        A["Original Model\n(FP16/FP32)"] --> B["Group Weights"]
        B --> C["Calculate Scale Factors"]
        C --> D["Quantize to Lower Precision\n(8-bit/INT8)"]
        D --> E["Compressed Model"]
    end
    
    subgraph "InferenceFlow"
        E --> F["Decompress weights on-the-fly\n(decompress function)"]
        F --> G["Model Inference"]
        G --> H["Generation Result"]
    end
```

The compression system in FastChat consists of these key components:

- `CompressionConfig`: Configuration class defining quantization parameters [fastchat/model/compression.py:23-31]().
- `CLinear`: A compressed linear layer that replaces standard `torch.nn.Linear` layers [fastchat/model/compression.py:39-56]().
- `compress`/`decompress`: Functions for quantizing and dequantizing weights [fastchat/model/compression.py:226-276]().

The default compression configuration uses 8-bit quantization with a group size of 256 [fastchat/model/compression.py:34-36]().

Sources: [fastchat/model/compression.py:22-56](), [fastchat/model/compression.py:226-276]()

### Loading Compressed Models

FastChat provides a specialized function `load_compress_model` for loading models with on-the-fly weight compression.

```mermaid
sequenceDiagram
    participant User
    participant LCM as "load_compress_model()"
    participant AC as "AutoConfig"
    participant EM as "init_empty_weights()"
    participant D as "Weight Files (.bin/.safetensors)"
    
    User->>LCM: Call with model_path, device, dtype
    LCM->>AC: Load model config
    AC-->>LCM: Return config
    LCM->>EM: Initialize empty model skeleton
    LCM->>LCM: get_compressed_list() identifies linear layers
    LCM->>D: Load weights from disk
    D-->>LCM: Return weight tensors
    LCM->>LCM: compress() weights to 8-bit
    LCM->>LCM: apply_compressed_weight() to model
    LCM-->>User: Return compressed model
```

This approach ensures memory efficiency by never loading the full uncompressed model into memory. The function handles different weight storage formats and supports various model architectures including `AutoModelForCausalLM` and `AutoModelForSeq2SeqLM` [fastchat/model/compression.py:109-140]().

For details, see [Model Compression](#7.1).

Sources: [fastchat/model/compression.py:59-106](), [fastchat/model/compression.py:109-223]()

## Integration with Inference Engines

FastChat integrates with specialized inference engines to improve performance and efficiency through optimized workers.

### Inference Engine Worker Mapping

The following diagram bridges the high-level inference engines to their specific implementation classes in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        vLLM["vLLM Engine"]
        GPTQ["GPTQ 4-bit"]
        XFT["xFasterTransformer"]
        CLLM["Consistency LLM"]
    end

    subgraph "Code Entity Space"
        VWorker["VLLMWorker"]
        GConfig["GptqConfig"]
        XFunc["generate_stream_xft"]
        CFunc["generate_stream_cllm"]
    end

    vLLM --> VWorker
    GPTQ --> GConfig
    XFT --> XFunc
    CLLM --> CFunc
```

### Supported Engines
*   **vLLM**: Integrated via `VLLMWorker`, utilizing `AsyncLLMEngine` for high-throughput serving [fastchat/serve/vllm_worker.py:15-31]().
*   **GPTQ**: Supports 4-bit inference via `GptqConfig` and `load_gptq_quantized`, which interfaces with the `GPTQ-for-LLaMa` repository [fastchat/modules/gptq.py:11-29]().
*   **xFasterTransformer (XFT)**: Optimized for CPU inference using `XftConfig` and `generate_stream_xft` [fastchat/model/model_adapter.py:37-45]().
*   **SGLang / LightLLM / DashInfer**: Supported through specialized worker implementations.

For details, see [Integration with Inference Engines](#7.2).

Sources: [fastchat/serve/vllm_worker.py:1-66](), [fastchat/modules/gptq.py:10-65](), [fastchat/model/model_adapter.py:30-47](), [docs/gptq.md:1-51]()

## Special Model Types

FastChat supports various specialized model architectures beyond standard decoder-only language models through its adapter system.

### Architecture Support Registry
The `model_adapters` registry allows FastChat to handle unique generation logic for different architectures [fastchat/model/model_adapter.py:149-154]().

| Model Type | Specialized Logic / Function | Code Reference |
| :--- | :--- | :--- |
| **ChatGLM** | `generate_stream_chatglm` | [fastchat/model/model_adapter.py:32]() |
| **Falcon** | `generate_stream_falcon` | [fastchat/model/model_adapter.py:34]() |
| **CodeT5+** | `generate_stream_codet5p` | [fastchat/model/model_adapter.py:33]() |
| **Yuan2** | `generate_stream_yuan2` | [fastchat/model/model_adapter.py:35]() |
| **CLLM** | `generate_stream_cllm` | [fastchat/model/model_adapter.py:38]() |

### Long Context and Consistency Models
*   **Long Context**: Support for models like LongChat is enabled via RoPE scaling monkey patches, such as `replace_llama_with_condense` [fastchat/model/model_adapter.py:31]().
*   **Consistency LLMs (CLLM)**: FastChat supports specialized generation streams for consistency models to speed up inference [fastchat/model/model_adapter.py:38]().

For details, see [Special Model Types](#7.3).

Sources: [fastchat/model/model_adapter.py:1-47](), [fastchat/model/model_adapter.py:149-172]()

---

# Page: Model Compression

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/awq.md](docs/awq.md)
- [docs/gptq.md](docs/gptq.md)
- [fastchat/model/compression.py](fastchat/model/compression.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/modules/awq.py](fastchat/modules/awq.py)
- [fastchat/modules/gptq.py](fastchat/modules/gptq.py)

</details>



## Purpose and Scope

This document describes the model compression techniques implemented in FastChat to reduce memory requirements and inference costs while maintaining model performance. FastChat offers several compression approaches: a built-in group-wise quantization system (`compression.py`), integration with **8-bit quantization** via `bitsandbytes`, **GPTQ 4-bit quantization**, and **AWQ (Activation-aware Weight Quantization)**.

For information about integration with specialized inference engines like vLLM that may provide additional optimization techniques, see [Integration with Inference Engines](#7.2).

## Compression Methods Overview

FastChat supports the following model compression techniques:

1.  **Built-in Group-wise Quantization**: A native implementation that quantizes model weights to 8-bit or lower precision [fastchat/model/compression.py:23-36]().
2.  **8-bit Quantization (bitsandbytes)**: Support for `load_in_8bit` via Hugging Face Transformers integration, including CPU offloading support [fastchat/model/model_adapter.py:175-198]().
3.  **GPTQ Integration**: Support for the GPTQ 4-bit quantization method through the `GPTQ-for-LLaMa` library [fastchat/modules/gptq.py:29-62]().
4.  **AWQ Integration**: Support for Activation-aware Weight Quantization via the `llm-awq` library [fastchat/modules/awq.py:24-72]().

### Natural Language to Code Entity Mapping: Loading Flow

The following diagram maps the high-level loading logic to specific code entities and functions within the `Model Adapter` and `Compression` modules.

```mermaid
flowchart TD
    Request["Model Loading Request"] --> Adapter["get_model_adapter(model_path)"]
    Adapter --> Match["adapter.load_model()"]
    
    subgraph "fastchat/model/model_adapter.py"
        Match --> IsCompress{"compression=True?"}
        IsCompress -->|Yes| LC["load_compress_model()"]
        IsCompress -->|No| CheckQuant{"Quantization Type?"}
        
        CheckQuant -->|8-bit| BNB["load_in_8bit=True"]
        CheckQuant -->|GPTQ| GPTQ["load_gptq_quantized()"]
        CheckQuant -->|AWQ| AWQ["load_awq_quantized()"]
    end

    subgraph "fastchat/model/compression.py"
        LC --> CLinear["Replace nn.Linear with CLinear"]
    end

    subgraph "fastchat/modules/"
        GPTQ --> GModule["gptq.py: load_gptq_quantized"]
        AWQ --> AModule["awq.py: load_awq_quantized"]
    end
```
Sources: [fastchat/model/model_adapter.py:201-220](), [fastchat/model/compression.py:109-141](), [fastchat/modules/gptq.py:29-30](), [fastchat/modules/awq.py:24-25]()

---

## Built-in Group-wise Quantization

The native compression system uses group-wise quantization to reduce memory usage. This approach divides weight matrices into groups and quantizes each group separately, maintaining better accuracy than naive global quantization.

### Compression Configuration
The compression is controlled by the `CompressionConfig` dataclass [fastchat/model/compression.py:23-32]().

| Attribute | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `num_bits` | `int` | Number of bits for quantization | 8 |
| `group_size` | `int` | Number of elements in a quantization group | 256 |
| `group_dim` | `int` | Dimension along which to group | 1 |
| `symmetric` | `bool` | Whether to use symmetric quantization | True |

Sources: [fastchat/model/compression.py:23-36]()

### Implementation: CLinear and Dynamic Decompression
The core of the native compression is the `CLinear` class, which inherits from `nn.Module` [fastchat/model/compression.py:39-42]().

-   **Initialization**: When `compress_module` is called, it replaces `torch.nn.Linear` layers with `CLinear`. The weights are immediately compressed using the `compress` function [fastchat/model/compression.py:59-69]().
-   **Forward Pass**: During inference, the `forward` method calls `decompress` on the stored weights to restore them to the original `dtype` (e.g., `float16`) before performing `F.linear` [fastchat/model/compression.py:52-56]().

```mermaid
sequenceDiagram
    participant M as Model
    participant CL as CLinear
    participant CF as compression.py
    
    M->>CL: forward(input)
    CL->>CF: decompress(self.weight, config)
    CF-->>CL: weight (FP16/BF16)
    CL->>CL: F.linear(input, weight, bias)
    CL-->>M: output
```
Sources: [fastchat/model/compression.py:39-57]()

---

## GPTQ 4-bit Quantization

FastChat integrates GPTQ (Quantization with Gradient Propagation for Transformers) via the `GPTQ-for-LLaMa` repository. This allows for 4-bit inference with minimal accuracy loss [docs/gptq.md:1-3]().

### Configuration and Loading
GPTQ parameters are encapsulated in `GptqConfig` [fastchat/modules/gptq.py:11-27]().
-   **`wbits`**: Typically set to 4 for 4-bit quantization [fastchat/modules/gptq.py:18]().
-   **`act_order`**: Activation order heuristic, supported by the `fastest-inference-4bit` branch [fastchat/modules/gptq.py:23-26]().

The `load_gptq_quantized` function dynamically imports `load_quant` from the external repository and initializes the model [fastchat/modules/gptq.py:29-62]().

Sources: [fastchat/modules/gptq.py:11-62](), [docs/gptq.md:24-28]()

---

## AWQ (Activation-aware Weight Quantization)

AWQ is supported through the `llm-awq` library. It provides hardware-efficient 4-bit quantization that is particularly effective for Llama and Vicuna architectures [docs/awq.md:1-3]().

### AWQ Implementation Details
The loading logic in `fastchat/modules/awq.py` includes specific optimizations for Llama-based models:
-   **Fused Kernels**: Uses `make_fused_mlp` and `make_quant_attn` to accelerate inference [fastchat/modules/awq.py:61-63]().
-   **Weight Initialization Skip**: To speed up loading and reduce memory spikes, `torch.nn.init` functions are temporarily monkey-patched to do nothing during model creation [fastchat/modules/awq.py:41-48]().

```mermaid
flowchart LR
    subgraph "AWQ Loading Pipeline (awq.py)"
        Init["AutoModel.from_config (Empty)"] --> Load["load_quant.load_awq_llama_fast"]
        Load --> Fuse["make_fused_mlp"]
        Fuse --> Attn["make_quant_attn"]
    end
```
Sources: [fastchat/modules/awq.py:24-72]()

---

## 8-bit Quantization and CPU Offloading

FastChat supports `bitsandbytes` 8-bit quantization through the `--load-8bit` flag in the model worker or CLI [fastchat/model/model_adapter.py:207]().

### CPU Offloading Logic
FastChat provides a specific check for CPU offloading compatibility in `raise_warning_for_incompatible_cpu_offloading_configuration` [fastchat/model/model_adapter.py:175-177]().
-   **Requirement**: CPU offloading is only permitted when `load_8bit` is `True` [fastchat/model/model_adapter.py:179-180]().
-   **Platform**: Limited to Linux systems due to `bitsandbytes` requirements [fastchat/model/model_adapter.py:186-188]().
-   **Device**: Only supported when the primary device is `cuda` [fastchat/model/model_adapter.py:192-194]().

Sources: [fastchat/model/model_adapter.py:175-198]()

---

## Performance Comparison

| Method | Bit Depth | Speedup | Memory Reduction | Requirements |
| :--- | :--- | :--- | :--- | :--- |
| **FP16** | 16-bit | 1x | 0% | None |
| **Native** | 8-bit | ~0.9x | ~50% | None |
| **GPTQ** | 4-bit | 1.3x - 1.4x | ~75% | `GPTQ-for-LLaMa` |
| **AWQ** | 4-bit | 2.1x - 2.6x | ~75% | `llm-awq` |

Sources: [docs/gptq.md:53-60](), [docs/awq.md:44-53]()

---

# Page: Integration with Inference Engines

# Integration with Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/commands/webserver.md](docs/commands/webserver.md)
- [docs/dashinfer_integration.md](docs/dashinfer_integration.md)
- [docs/exllama_v2.md](docs/exllama_v2.md)
- [docs/lightllm_integration.md](docs/lightllm_integration.md)
- [docs/mlx_integration.md](docs/mlx_integration.md)
- [docs/vllm_integration.md](docs/vllm_integration.md)
- [docs/xFasterTransformer.md](docs/xFasterTransformer.md)
- [fastchat/model/model_exllama.py](fastchat/model/model_exllama.py)
- [fastchat/model/model_xfastertransformer.py](fastchat/model/model_xfastertransformer.py)
- [fastchat/modules/exllama.py](fastchat/modules/exllama.py)
- [fastchat/modules/xfastertransformer.py](fastchat/modules/xfastertransformer.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/base_model_worker.py](fastchat/serve/base_model_worker.py)
- [fastchat/serve/dashinfer_worker.py](fastchat/serve/dashinfer_worker.py)
- [fastchat/serve/huggingface_api_worker.py](fastchat/serve/huggingface_api_worker.py)
- [fastchat/serve/lightllm_worker.py](fastchat/serve/lightllm_worker.py)
- [fastchat/serve/mlx_worker.py](fastchat/serve/mlx_worker.py)
- [fastchat/serve/multi_model_worker.py](fastchat/serve/multi_model_worker.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/register_worker.py](fastchat/serve/register_worker.py)
- [fastchat/serve/sglang_worker.py](fastchat/serve/sglang_worker.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)
- [tests/test_openai_vision_api.py](tests/test_openai_vision_api.py)

</details>



This document describes how FastChat integrates with optimized inference engines such as vLLM, SGLang, LightLLM, MLX, DashInfer, and xFasterTransformer. These integrations significantly improve throughput and reduce latency when serving large language models by leveraging specialized backends while maintaining compatibility with FastChat's distributed architecture.

## 1. Inference Engine Overview

FastChat supports specialized inference engines that offer optimizations beyond standard PyTorch or Hugging Face Transformers. These engines are implemented as specialized model workers inheriting from `BaseModelWorker` [fastchat/serve/base_model_worker.py:27-38]().

The primary engines supported include:
*   **vLLM**: High-throughput serving with PagedAttention and continuous batching.
*   **SGLang**: Optimized for complex LLM programs and multimodal models.
*   **LightLLM**: Lightweight, multi-process engine with optimized CUDA kernels.
*   **MLX**: Apple silicon-specific optimization for efficient inference on Mac hardware.
*   **DashInfer**: High-performance inference engine for x86 CPUs.
*   **xFasterTransformer**: Optimized for Intel CPU platforms.

Sources: [fastchat/serve/vllm_worker.py:1-5](), [fastchat/serve/sglang_worker.py:1-6](), [fastchat/serve/lightllm_worker.py:1-5](), [fastchat/serve/mlx_worker.py:1-5](), [fastchat/serve/dashinfer_worker.py:1-5](), [fastchat/serve/multi_model_worker.py:58-60]()

## 2. Architecture and Data Flow

FastChat uses a controller-worker pattern where specialized workers wrap external engines.

### 2.1 System Architecture

```mermaid
graph TD
    subgraph "Presentation Layer"
        OpenAI["openai_api_server.py"]
        Gradio["gradio_web_server.py"]
    end

    subgraph "Coordination Layer"
        Controller["controller.py"]
    end

    subgraph "Inference Layer"
        VLLM["vllm_worker.py"]
        SGL["sglang_worker.py"]
        MLX["mlx_worker.py"]
        LightLLM["lightllm_worker.py"]
        Multi["multi_model_worker.py"]
    end

    OpenAI --> Controller
    Gradio --> Controller
    Controller --> |"HTTP/POST"| VLLM
    Controller --> |"HTTP/POST"| SGL
    Controller --> |"HTTP/POST"| MLX
    Controller --> |"HTTP/POST"| LightLLM
    Controller --> |"HTTP/POST"| Multi

    VLLM --> |"AsyncLLMEngine"| VLLMEngine["vLLM Core"]
    SGL --> |"sgl.Runtime"| SGLRuntime["SGLang Runtime"]
    Multi --> |"XftConfig"| XFT["xFasterTransformer"]
```

Sources: [fastchat/serve/openai_api_server.py:97-104](), [fastchat/serve/vllm_worker.py:31-66](), [fastchat/serve/sglang_worker.py:43-80](), [fastchat/serve/multi_model_worker.py:157-201]()

### 2.2 Code Entity Space Mapping

This diagram maps the logical components to specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant API as openai_api_server.py
    participant Worker as VLLMWorker / SGLWorker
    participant Engine as Inference Engine (vLLM/SGLang)

    API->>API: ChatCompletionRequest [openai_api_protocol.py]
    API->>Worker: POST /worker_generate_stream
    Worker->>Worker: acquire_worker_semaphore()
    Worker->>Engine: engine.generate() / pipeline.run()
    
    loop Stream Output
        Engine-->>Worker: yield result
        Worker->>Worker: is_partial_stop() [utils.py]
        Worker-->>API: yield JSON chunk
    end
    
    Worker->>Worker: release_worker_semaphore()
```

Sources: [fastchat/serve/vllm_worker.py:182-212](), [fastchat/serve/sglang_worker.py:127-167](), [fastchat/serve/openai_api_server.py:411-450](), [fastchat/protocol/openai_api_protocol.py:58-75]()

## 3. Engine-Specific Implementations

### 3.1 vLLM Worker (`VLLMWorker`)
The `VLLMWorker` leverages `AsyncLLMEngine` to perform continuous batching. It maps FastChat generation parameters to vLLM's `SamplingParams` [fastchat/serve/vllm_worker.py:106-118]().

*   **Key Function**: `generate_stream(params)` iterates over `results_generator` from the vLLM engine [fastchat/serve/vllm_worker.py:67-121]().
*   **Concurrency**: Uses an `asyncio.Semaphore` to limit worker concurrency [fastchat/serve/vllm_worker.py:182-186]().

### 3.2 SGLang Worker (`SGLWorker`)
The `SGLWorker` is designed for high-performance SGLang runtimes and includes native support for multimodal (vision) models [fastchat/serve/sglang_worker.py:66-67]().

*   **Multimodal Logic**: It splits prompts by `IMAGE_PLACEHOLDER_STR` and loads images using `sglang.srt.utils.load_image` [fastchat/serve/sglang_worker.py:115-126]().
*   **Runtime**: Uses `sgl.Runtime` to execute the generation pipeline [fastchat/serve/sglang_worker.py:127-137]().

### 3.3 Multi-Model Worker and xFasterTransformer
The `multi_model_worker.py` allows running multiple models (e.g., PEFT adapters) on a single worker [fastchat/serve/multi_model_worker.py:1-13](). It integrates with `XftConfig` to support **xFasterTransformer** for Intel CPU optimization [fastchat/serve/multi_model_worker.py:58-59]().

### 3.4 MLX and DashInfer
*   **MLXWorker**: Specialized for Apple Silicon, utilizing the MLX framework for memory-efficient inference.
*   **DashInferWorker**: Optimized for x86 CPU architectures, providing a high-performance alternative for non-GPU environments.

Sources: [fastchat/serve/vllm_worker.py:31-43](), [fastchat/serve/sglang_worker.py:43-67](), [fastchat/serve/multi_model_worker.py:1-13](), [fastchat/serve/dashinfer_worker.py:1-10]()

## 4. Configuration and Usage

### 4.1 Comparison Table

| Engine | Primary Hardware | Key Feature | Worker Class |
| :--- | :--- | :--- | :--- |
| **vLLM** | NVIDIA GPU | PagedAttention | `VLLMWorker` |
| **SGLang** | NVIDIA GPU | Multimodal / Programmatic | `SGLWorker` |
| **MLX** | Apple Silicon | Unified Memory | `MLXWorker` |
| **DashInfer** | x86 CPU | AVX-512 / AMX | `DashInferWorker` |
| **xFT** | Intel CPU | Distributed CPU | `MultiModelWorker` |

Sources: [fastchat/serve/vllm_worker.py:15-17](), [fastchat/serve/sglang_worker.py:17-19](), [fastchat/serve/multi_model_worker.py:58-59]()

### 4.2 Launching Workers

Workers are typically launched via the command line, registering themselves to a running controller.

**vLLM Example:**
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.5 --num-gpus 1
```
[fastchat/serve/vllm_worker.py:246-282]()

**SGLang Example:**
```bash
python3 -m fastchat.serve.sglang_worker --model-path liuhaotian/llava-v1.5-7b --tokenizer-path llava-hf/llava-1.5-7b-hf --port 30000
```
[fastchat/serve/sglang_worker.py:5-6]()

## 5. Implementation Details

### 5.1 Semaphore Management
All workers implement a semaphore-based concurrency control to prevent hardware exhaustion. The `acquire_worker_semaphore` and `release_worker_semaphore` functions ensure that only a fixed number of requests are processed simultaneously [fastchat/serve/base_model_worker.py:180-193]().

### 5.2 Heartbeat Mechanism
Workers maintain a persistent connection with the controller via `init_heart_beat()`. This spawns a background thread that periodically calls `send_heart_beat()` to report queue length and status [fastchat/serve/base_model_worker.py:80-87](), [fastchat/serve/base_model_worker.py:102-126]().

Sources: [fastchat/serve/base_model_worker.py:80-130](), [fastchat/serve/vllm_worker.py:64-65](), [fastchat/serve/sglang_worker.py:78-79]()

---

# Page: Special Model Types

# Special Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/model/llama_condense_monkey_patch.py](fastchat/model/llama_condense_monkey_patch.py)
- [fastchat/model/model_chatglm.py](fastchat/model/model_chatglm.py)
- [fastchat/model/model_cllm.py](fastchat/model/model_cllm.py)
- [fastchat/model/model_codet5p.py](fastchat/model/model_codet5p.py)
- [fastchat/model/model_falcon.py](fastchat/model/model_falcon.py)
- [fastchat/model/model_yuan2.py](fastchat/model/model_yuan2.py)
- [fastchat/model/rwkv_model.py](fastchat/model/rwkv_model.py)
- [fastchat/train/llama_flash_attn_monkey_patch.py](fastchat/train/llama_flash_attn_monkey_patch.py)
- [fastchat/train/train_yuan2.py](fastchat/train/train_yuan2.py)
- [playground/FastChat_API_GoogleColab.ipynb](playground/FastChat_API_GoogleColab.ipynb)

</details>



This documentation covers how FastChat supports various specialized model architectures that require custom handling beyond the standard adapter pattern. It details the implementation of special model types like RWKV, ChatGLM, Falcon, CodeT5+, Yuan2, CLLM (Consistency LLM), and LongChat.

## Overview of Special Model Support in FastChat

FastChat's architecture is designed to support a wide variety of language models through its adapter system. While many models can be handled through the standard adapter pattern, certain model architectures require specialized handling for model loading, prompt formatting, and text generation.

```mermaid
flowchart TD
    subgraph "Special Model Support"
        A["Model Request"]
        B["get_model_adapter()"]
        C["Model Adapter<br/>Specialized Loading"]
        D["get_conversation_template()"]
        E["Conversation<br/>Template"]
        F["get_generate_stream_function()"]
        G["Specialized<br/>Generation Function"]
        H["Model Response"]
        
        A --> B
        B --> C
        A --> D
        D --> E
        A --> F
        F --> G
        C & E & G --> H
    end

    subgraph "Custom Generation Logic" 
        G1["generate_stream_chatglm"]
        G2["generate_stream_falcon"]
        G3["generate_stream_codet5p"]
        G4["generate_stream_yuan2"]
        G5["generate_stream_cllm"]
        G --> G1 & G2 & G3 & G4 & G5
    end
```

Sources: [fastchat/model/model_chatglm.py:66-74](), [fastchat/model/model_falcon.py:13-21](), [fastchat/model/model_codet5p.py:14-22](), [fastchat/model/model_yuan2.py:13-21](), [fastchat/model/model_cllm.py:109-117]().

## Implementation of Special Architectures

### RWKV (Receptivitiy Weighted Key Value)
RWKV is an RNN-like architecture with Transformer-level performance. FastChat provides an experimental `RwkvModel` wrapper to bridge the RWKV-specific library with the FastChat ecosystem.

**Implementation Details:**
- **Initialization**: Sets environment variables `RWKV_JIT_ON` and `RWKV_CUDA_ON` to optimize performance [fastchat/model/rwkv_model.py:7-10]().
- **Forward Pass**: The `__call__` method converts input IDs to NumPy arrays as required by the `rwkv` library and wraps the resulting logits and state into a `SimpleNamespace` to mimic HuggingFace outputs [fastchat/model/rwkv_model.py:30-38]().
- **Generation**: Since RWKV does not natively support the HuggingFace generation API, `RwkvModel.generate` reuses `fastchat.serve.inference.generate_stream` as a workaround [fastchat/model/rwkv_model.py:40-76]().

### ChatGLM Models
ChatGLM models require specific handling for bilingual tokenization and generation.

**Implementation Details:**
- **Logits Processing**: Includes an `InvalidScoreLogitsProcessor` to handle `NaN` or `Inf` scores by zeroing them out and setting a default score for a specific token [fastchat/model/model_chatglm.py:11-21]().
- **Conversation Recovery**: For ChatGLM3, the `recover_message_list` function parses raw prompt strings back into structured message lists using regex patterns like `<|system|>`, `<|user|>`, and `<|assistant|>` [fastchat/model/model_chatglm.py:40-62]().
- **Stream Generation**: Uses `model.stream_generate` and applies `process_response` to handle specific Chinese punctuation replacements and token cleaning [fastchat/model/model_chatglm.py:106-114]().

### Falcon and Yuan2
Falcon and Yuan2 models use a similar streaming pattern where the generation runs in a separate `threading.Thread` while the main thread consumes tokens from a `transformers.TextIteratorStreamer`.

**Falcon Implementation:**
- Configures a `GenerationConfig` with a high `no_repeat_ngram_size` (10) and handles partial stop sequence detection via `is_partial_stop` [fastchat/model/model_falcon.py:47-56](), [fastchat/model/model_falcon.py:89-99]().

**Yuan2 Implementation:**
- Uses a specific stop string `<eod>` [fastchat/model/model_yuan2.py:29-32]().
- Provides a specialized training script `train_yuan2.py` that supports `split_example_loss` and `efficient_loss` configurations for fine-tuning [fastchat/train/train_yuan2.py:51-62]().

### CodeT5+
CodeT5+ is an encoder-decoder model optimized for code completion.

**Implementation Details:**
- **Architecture**: Explicitly clones `input_ids` to `decoder_input_ids` for the encoder-decoder workflow [fastchat/model/model_codet5p.py:34-36]().
- **Stopping Criteria**: Implements a `CodeBlockStopper` that monitors generated tokens for the sequence `[628, 198]` (representing `\n\n`) to terminate code blocks [fastchat/model/model_codet5p.py:50-58]().

### CLLM (Consistency LLM)
CLLM uses Jacobian trajectories for faster generation, allowing multiple tokens to be generated in a single forward pass.

**Implementation Details:**
- **Jacobian Trajectory**: The `get_jacobian_trajectory` function initializes a trajectory and iteratively updates it until convergence or until `max_new_tokens` is reached [fastchat/model/model_cllm.py:21-77]().
- **Convergence Logic**: It checks if `next_generation` equals `current_generation` to determine if the sequence has stabilized [fastchat/model/model_cllm.py:81-86]().

```mermaid
graph TD
    subgraph "CLLM Generation Cycle (fastchat/model/model_cllm.py)"
        Input["Input IDs"] --> JT["get_jacobian_trajectory()"]
        JT --> Loop["Iterative Update Loop"]
        Loop --> Model["model(current_generation)"]
        Model --> Argmax["torch.argmax(logits)"]
        Argmax --> Check{"Stabilized?"}
        Check -- No --> Loop
        Check -- Yes --> Output["Decode Fast-forwarded Tokens"]
    end
```
Sources: [fastchat/model/model_cllm.py:47-106]().

## Long Context Support (LongChat)

FastChat supports context extension via RoPE (Rotary Positional Embedding) scaling, specifically for LongChat models.

### RoPE Scaling Implementation
The system uses "monkey patching" to replace standard Llama positional embeddings with scaled versions.

- **CondenseRotaryEmbedding**: A custom module that scales the position index by a `ratio` (e.g., 4.0 for 8k context) [fastchat/model/llama_condense_monkey_patch.py:10-20]().
- **Scaling Logic**: The `inv_freq` and `t` (time/position) tensors are adjusted so that the model can attend to longer sequences than seen during pre-training [fastchat/model/llama_condense_monkey_patch.py:23-31]().
- **Application**: The `replace_llama_with_condense` function uses `functools.partial` to inject this new embedding class into the `transformers` library at runtime [fastchat/model/llama_condense_monkey_patch.py:68-71]().

### Flash Attention Integration
To handle the increased memory demands of long contexts, FastChat provides a flash attention monkey patch for Llama models.

- **Function**: `replace_llama_attn_with_flash_attn` [fastchat/train/llama_flash_attn_monkey_patch.py:97-107]().
- **Mechanism**: Replaces `LlamaAttention.forward` with a custom `forward` function that uses `flash_attn_varlen_qkvpacked_func` [fastchat/train/llama_flash_attn_monkey_patch.py:13-21](), [fastchat/train/llama_flash_attn_monkey_patch.py:71-73]().
- **Padding Handling**: Uses `unpad_input` and `pad_input` from `flash_attn.bert_padding` to efficiently process variable-length sequences in a batch [fastchat/train/llama_flash_attn_monkey_patch.py:77-83]().

## Comparison of Special Generation Functions

| Model Type | Generation Function | Key Technique |
| :--- | :--- | :--- |
| **ChatGLM** | `generate_stream_chatglm` | `model.stream_generate` + Logits Processing |
| **Falcon** | `generate_stream_falcon` | `TextIteratorStreamer` in a separate Thread |
| **CodeT5+** | `generate_stream_codet5p` | Encoder-Decoder + `CodeBlockStopper` |
| **Yuan2** | `generate_stream_yuan2` | Threaded generation + `<eod>` stop token |
| **CLLM** | `generate_stream_cllm` | Jacobian Trajectory convergence |

Sources: [fastchat/model/model_chatglm.py:66](), [fastchat/model/model_falcon.py:13](), [fastchat/model/model_codet5p.py:14](), [fastchat/model/model_yuan2.py:13](), [fastchat/model/model_cllm.py:109]().

## Summary

FastChat's support for special model types is achieved through a combination of:
1.  **Custom Generation Functions**: Bypassing standard HuggingFace `generate()` when necessary to support streaming or unique architectures (CLLM, RWKV) [fastchat/model/model_cllm.py:109](), [fastchat/model/rwkv_model.py:40]().
2.  **Monkey Patching**: Dynamically modifying model classes to support RoPE scaling and Flash Attention [fastchat/model/llama_condense_monkey_patch.py:68](), [fastchat/train/llama_flash_attn_monkey_patch.py:97]().
3.  **Specialized Tokenization**: Handling bilingual or code-specific tokenization patterns [fastchat/model/model_chatglm.py:24](), [fastchat/model/model_codet5p.py:50]().

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/openai_api.md](docs/openai_api.md)
- [docs/vllm_integration.md](docs/vllm_integration.md)
- [playground/test_embedding/test_classification.py](playground/test_embedding/test_classification.py)
- [playground/test_embedding/test_semantic_search.py](playground/test_embedding/test_semantic_search.py)
- [playground/test_embedding/test_sentence_similarity.py](playground/test_embedding/test_sentence_similarity.py)
- [tests/launch_openai_api_test_server.py](tests/launch_openai_api_test_server.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_openai_api.py](tests/test_openai_api.py)

</details>



The FastChat Developer Guide provides essential information for developers who want to contribute to FastChat or build applications on top of it. This guide covers development environment setup, testing procedures, deployment options, and API integration patterns.

For general usage information, see [Overview](#1). For model-specific implementation details, see [Model System](#2). For serving infrastructure, see [Serving System](#3).

## Development Environment Setup

Setting up a proper development environment for FastChat enables efficient testing and contribution to the project.

### Local Development

For local development, we recommend:

1. Fork and clone the FastChat repository.
2. Install the development version with dependencies:
   ```bash
   pip install -e ".[dev,model_worker,webui]"
   ```
3. Install additional dependencies for specific components you're working with.

### Docker Development Environment

FastChat provides Docker configurations for containerized development using a multi-service architecture.

```mermaid
graph TD
    subgraph "Docker Compose Network"
        ["fastchat-controller"] -- "manages" --> ["fastchat-model-worker"]
        ["fastchat-api-server"] -- "queries" --> ["fastchat-controller"]
    end

    ["fastchat-controller"]:::codeEntity
    ["fastchat-model-worker"]:::codeEntity
    ["fastchat-api-server"]:::codeEntity

    classDef codeEntity font-family:monospace

    ["fastchat-controller"] -- "Port 21001" --> B_Entry["python3.9 -m fastchat.serve.controller"]
    ["fastchat-model-worker"] -- "Port 21002" --> C_Entry["python3.9 -m fastchat.serve.model_worker"]
    ["fastchat-api-server"] -- "Port 8000" --> D_Entry["python3.9 -m fastchat.serve.openai_api_server"]
    
    H_Vol["Shared Volume: huggingface"] -. "mounts to /root/.cache/huggingface" .-> ["fastchat-model-worker"]
```

The Docker environment consists of three primary services defined in `docker-compose.yml` [docker/docker-compose.yml:3-34]():
- **Controller service**: The central coordination point for worker registration [docker/docker-compose.yml:4-11]().
- **Model worker service**: Loads models (e.g., `vicuna-7b-v1.5`) and performs inference using NVIDIA GPUs [docker/docker-compose.yml:12-26]().
- **API server**: Provides OpenAI-compatible endpoints by communicating with the controller [docker/docker-compose.yml:27-34]().

Sources: [docker/Dockerfile:1-7](), [docker/docker-compose.yml:1-37]()

## Testing Infrastructure

FastChat includes comprehensive testing infrastructure for validating functionality across different components. For details, see [Testing](#8.1).

### Test Suites

```mermaid
graph LR
    A["Testing Infrastructure"] --> B["API Tests"]
    A --> C["CLI Tests"]
    
    B --> B1["test_openai_api.py<br>Tests OpenAI API compatibility"]
    B --> B2["test_sentence_similarity.py<br>Tests Embedding logic"]
    
    C --> C1["test_cli.py<br>Tests fastchat.serve.cli"]
    C1 --> C2["test_single_gpu"]
    C1 --> C3["test_multi_gpu"]
    C1 --> C4["test_8bit"]
```

### Running API Tests

The OpenAI API test server launches a complete FastChat stack with multiple model workers (e.g., `model_worker`, `vllm_worker`, `sglang_worker`) for testing API compatibility [tests/launch_openai_api_test_server.py:21-31]().

To run the API tests:
1. Launch the test server: `python3 tests/launch_openai_api_test_server.py` [tests/test_openai_api.py:5]()
2. Run the tests: `python3 tests/test_openai_api.py`

The `test_openai_api.py` script validates:
- Model listing via `openai.models.list()` [tests/test_openai_api.py:17-20]()
- Text completions [tests/test_openai_api.py:23-31]() and streaming [tests/test_openai_api.py:41-49]()
- Chat completions [tests/test_openai_api.py:63-69]() and streaming [tests/test_openai_api.py:72-85]()
- Embeddings [tests/test_openai_api.py:57-59]()

Sources: [tests/launch_openai_api_test_server.py:1-50](), [tests/test_openai_api.py:1-150]()

### Running CLI Tests

The CLI tests in `test_cli.py` validate model inference via `fastchat.serve.cli` [tests/test_cli.py:28-30](). These tests cover single GPU, multi-GPU (using `--num-gpus 2`), and 8-bit quantization (using `--load-8bit`) [tests/test_cli.py:46-62]().

Sources: [tests/test_cli.py:1-89]()

## Deployment Options

FastChat supports multiple deployment configurations to suit different requirements. For details, see [Deployment](#8.2).

### Integration with Inference Engines

FastChat supports integration with optimized inference engines like `vLLM` for improved throughput [docs/vllm_integration.md:1-4]().

```mermaid
graph TD
    A["Inference Engine Integration"] --> B["vllm_worker"]
    A --> C["model_worker"]
    A --> D["multi_model_worker"]
    
    B -- "Module" --> B_Mod["fastchat.serve.vllm_worker"]
    C -- "Module" --> C_Mod["fastchat.serve.model_worker"]
    D -- "Module" --> D_Mod["fastchat.serve.multi_model_worker"]
    
    B_Mod -- "Feature" --> F["Continuous Batching"]
    D_Mod -- "Feature" --> G["Load multiple models in one process"]
```

To use vLLM, replace the standard `model_worker` with `vllm_worker` [docs/vllm_integration.md:12-15]():
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.5
```

For loading multiple models into the same accelerator/process, use `multi_model_worker` [docs/openai_api.md:114-119]().

Sources: [docs/vllm_integration.md:1-26](), [docs/openai_api.md:108-125]()

## API Integration

FastChat provides OpenAI-compatible APIs that follow the same patterns as the official OpenAI API. For details, see [API Integration](#8.3).

### Client Integration

Clients can integrate using the `openai` Python library by setting the `base_url` to the FastChat API server (default port 8000) and using `EMPTY` as the API key [docs/openai_api.md:43-47]().

```python
import openai
openai.api_key = "EMPTY"
openai.base_url = "http://localhost:8000/v1/"

# Chat completion example
completion = openai.chat.completions.create(
  model="vicuna-7b-v1.5",
  messages=[{"role": "user", "content": "Hello!"}]
)
```

### Embedding API

FastChat supports embeddings via `/v1/embeddings` [docs/openai_api.md:98-106](). Developers can adjust the embedding batch size using the `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` environment variable to prevent OOM errors [docs/openai_api.md:139-144]().

Testing scripts for embeddings include:
- `test_sentence_similarity.py`: Calculates cosine similarity between sentence embeddings [playground/test_embedding/test_sentence_similarity.py:32-41]().
- `test_semantic_search.py`: Demonstrates review search using embeddings [playground/test_embedding/test_semantic_search.py:57-73]().
- `test_classification.py`: Trains a `RandomForestClassifier` on embedding vectors [playground/test_embedding/test_classification.py:55-66]().

Sources: [docs/openai_api.md:1-153](), [playground/test_embedding/test_sentence_similarity.py:1-68](), [playground/test_embedding/test_semantic_search.py:1-100](), [playground/test_embedding/test_classification.py:1-84]()

## Debugging Tips

### Request Tracing and Timeouts

If model responses are slow, the worker timeout can be increased via `FASTCHAT_WORKER_API_TIMEOUT` (default is 100 seconds) [docs/openai_api.md:132-137]().

### Common Error Resolution

1. **OOM on Embeddings**: Set `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1` [docs/openai_api.md:143]().
2. **Nginx Proxy Issues**: If using Nginx, set `proxy_buffering off;` to support streaming [docs/openai_api.md:66]().
3. **Tokenizer Errors**: In `vllm_worker`, specify the tokenizer explicitly using `--tokenizer` [docs/vllm_integration.md:17-20]().

Sources: [docs/openai_api.md:66-144](), [docs/vllm_integration.md:17-20]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastchat/serve/test_throughput.py](fastchat/serve/test_throughput.py)
- [tests/killall_python.sh](tests/killall_python.sh)
- [tests/launch_openai_api_test_server.py](tests/launch_openai_api_test_server.py)
- [tests/load_test.py](tests/load_test.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_openai_api.py](tests/test_openai_api.py)

</details>



This document covers the testing infrastructure of the FastChat codebase, including test types, test execution, and performance evaluation. The testing framework is designed to validate the functionality, compatibility, and performance of various FastChat components.

## Testing Infrastructure Overview

FastChat employs several types of tests to ensure system reliability and performance. These tests target different components of the system, from the OpenAI-compatible API to the command-line interface and model workers.

```mermaid
graph TD
    subgraph "FastChat Testing Infrastructure"
        API["API Testing"]
        CLI["CLI Testing"]
        Load["Load Testing"]
        Throughput["Throughput Testing"]
        TestEnv["Test Environment Setup"]
    end
    
    API --> OpenAI_API["OpenAI API Compatibility Tests"]
    API --> Curl["Curl Request Tests"]
    
    CLI --> SingleGPU["Single GPU Tests"]
    CLI --> MultiGPU["Multi-GPU Tests"]
    CLI --> Quantization["8-bit Quantization Tests"]
    CLI --> HFAPI["HuggingFace API Tests"]
    
    Load --> Concurrency["Concurrent Request Tests"]
    Load --> Metrics["Performance Metrics"]
    Load --> MultiModal["Multimodal Testing"]

    Throughput --> Workers["Worker Throughput"]
    Throughput --> Dispatch["Dispatch Logic"]
    
    TestEnv --> Controller["Controller Process"]
    TestEnv --> Workers_Env["Model Workers"]
    TestEnv --> APIServer["OpenAI API Server"]
    
    Metrics --> TTFT["Time To First Token"]
    Metrics --> ITL["Inter-Token Latency"]
```

Sources: [tests/test_openai_api.py:1-6](), [tests/test_cli.py:1-5](), [tests/load_test.py:1-10](), [tests/launch_openai_api_test_server.py:1-3](), [fastchat/serve/test_throughput.py:1-10]()

## Test Types

### OpenAI API Compatibility Tests

The OpenAI API compatibility tests validate that FastChat's implementation correctly mirrors the OpenAI API specification, enabling drop-in replacement for applications that use the OpenAI client.

```mermaid
sequenceDiagram
    participant "test_openai_api.py" as Test
    participant "OpenAI Client" as Client
    participant "fastchat.serve.openai_api_server" as APIServer
    participant "fastchat.serve.controller" as Controller
    participant "fastchat.serve.model_worker" as Workers
    
    Test->>Client: Initialize client with localhost URL
    Test->>Client: test_list_models()
    Client->>APIServer: GET /v1/models
    APIServer->>Controller: Request available models
    Controller->>APIServer: Return model list
    APIServer->>Client: Return models
    Client->>Test: Return names
    
    Test->>Client: test_completion()
    Client->>APIServer: POST /v1/completions
    APIServer->>Controller: Route to appropriate worker
    Controller->>Workers: Forward request
    Workers->>Controller: Stream response
    Controller->>APIServer: Forward response
    APIServer->>Client: Return completion
    Client->>Test: Return completion result
    
    Test->>Client: test_chat_completion()
    Client->>APIServer: POST /v1/chat/completions
    Note over APIServer,Workers: Similar flow as completions
    Client->>Test: Return chat completion result
    
    Test->>Client: test_embedding()
    Client->>APIServer: POST /v1/embeddings
    Note over APIServer,Workers: Similar flow as completions
    Client->>Test: Return embedding result
```

The OpenAI API tests cover:
- **Model Listing**: `test_list_models` calls `openai.models.list()` [tests/test_openai_api.py:17-20]().
- **Text Completions**: `test_completion` and `test_completion_stream` validate legacy completion endpoints [tests/test_openai_api.py:23-54]().
- **Chat Completions**: `test_chat_completion` and `test_chat_completion_stream` validate modern chat interfaces [tests/test_openai_api.py:63-85]().
- **Embeddings**: `test_embedding` validates vector generation [tests/test_openai_api.py:57-60]().
- **Curl Integration**: `test_openai_curl` uses `run_cmd` to validate raw HTTP interface [tests/test_openai_api.py:88-125]().

Sources: [tests/test_openai_api.py:17-149]()

### Command Line Interface Tests

CLI tests validate model inference through the command-line interface under different hardware configurations and model types using `fastchat.serve.cli`.

| Test Function | Configuration | Models Tested |
|---------------|---------------|---------------|
| `test_single_gpu` | Standard CLI | Vicuna, LongChat, T5, Llama-2, ChatGLM, MPT, Falcon [tests/test_cli.py:8-20]() |
| `test_multi_gpu` | `--num-gpus 2` | Vicuna-13b [tests/test_cli.py:38-41]() |
| `test_8bit` | `--load-8bit` | Vicuna-13b [tests/test_cli.py:54-57]() |
| `test_hf_api` | `huggingface_api` | Vicuna-7b, FastChat-T5 [tests/test_cli.py:70-74]() |

Sources: [tests/test_cli.py:8-88]()

### Load Testing

Load testing evaluates performance under concurrent request scenarios, measuring metrics like Time To First Token (TTFT) and Inter-Token Latency (ITL).

The script `tests/load_test.py` uses `litellm.completion` to send requests to a specified `api_base` [tests/load_test.py:9-42]().

- **Concurrency**: Uses `ThreadPoolExecutor` with `max_workers=args.req_per_sec` [tests/load_test.py:74-91]().
- **Metrics**: 
    - `ttft`: Time from request start to first chunk [tests/load_test.py:51]().
    - `itl_list`: Latency per token received [tests/load_test.py:54]().
- **Multimodal**: Supports `image_url` for vision-language models [tests/load_test.py:14-23]().

Sources: [tests/load_test.py:12-139]()

### Throughput Benchmarking

The script `fastchat/serve/test_throughput.py` benchmarks the internal worker throughput by sending large requests (e.g., "Tell me a story with more than 1000 words") [fastchat/serve/test_throughput.py:33]().

- **Worker Discovery**: Can query the `controller` for worker addresses using `/get_worker_address` [fastchat/serve/test_throughput.py:23-26]().
- **Dispatch Testing**: If `--test-dispatch` is set, it re-queries the controller for every request to test load balancing [fastchat/serve/test_throughput.py:50-54]().
- **Output**: Reports `words/s` based on generated text length [fastchat/serve/test_throughput.py:99]().

Sources: [fastchat/serve/test_throughput.py:12-100]()

## Test Environment Setup

To facilitate testing, FastChat includes `launch_openai_api_test_server.py` which automates the startup of the distributed serving stack.

```mermaid
graph TD
    subgraph "launch_openai_api_test_server.py"
        Controller["python3 -m fastchat.serve.controller"]
        APIServer["python3 -m fastchat.serve.openai_api_server"]
        
        subgraph "Workers (CUDA_VISIBLE_DEVICES=i)"
            W1["model_worker (Vicuna)"]
            W2["model_worker (T5)"]
            W3["model_worker (ChatGLM)"]
            W4["model_worker (MPT)"]
            W5["vllm_worker (Llama-2)"]
            W6["sglang_worker (LLaVA)"]
        end
    end
    
    Controller --- APIServer
    Controller --- W1
    Controller --- W2
    Controller --- W3
    Controller --- W4
    Controller --- W5
    Controller --- W6
```

The script assigns unique ports starting from 40000 to each worker and sets their `--worker-address` accordingly [tests/launch_openai_api_test_server.py:33-38]().

Sources: [tests/launch_openai_api_test_server.py:1-49]()

## Execution Guide

### OpenAI API Tests
1. **Launch Stack**: `python3 tests/launch_openai_api_test_server.py` [tests/test_openai_api.py:5]()
2. **Run Tests**: `python3 tests/test_openai_api.py` [tests/test_openai_api.py:127]()

### CLI Tests
Execute `python3 tests/test_cli.py`. It requires `test_cli_inputs.txt` to be present in the working directory as it redirects stdin for programmatic style testing [tests/test_cli.py:29-30]().

### Performance Tests
- **Load**: `python3 tests/load_test.py --model vicuna-7b-v1.5 --api-base http://localhost:8000/v1` [tests/load_test.py:126-134]()
- **Throughput**: `python3 -m fastchat.serve.test_throughput --model-name vicuna-7b-v1.5 --n-thread 8` [fastchat/serve/test_throughput.py:104-113]()

## Cleanup Utilities

The `tests/killall_python.sh` script is provided to forcefully terminate all FastChat-related processes by searching for "fastchat" in the process list and sending `kill -9` [tests/killall_python.sh:1]().

Sources: [tests/killall_python.sh:1]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/commands/local_cluster.md](docs/commands/local_cluster.md)
- [docs/vllm_integration.md](docs/vllm_integration.md)
- [fastchat/serve/gateway/README.md](fastchat/serve/gateway/README.md)
- [fastchat/serve/gateway/nginx.conf](fastchat/serve/gateway/nginx.conf)
- [fastchat/serve/launch_all_serve.py](fastchat/serve/launch_all_serve.py)
- [fastchat/serve/shutdown_serve.py](fastchat/serve/shutdown_serve.py)

</details>



This document provides detailed guidance on deploying FastChat in various environments. It covers deployment architectures, configuration options, and best practices for running FastChat components in production settings.

## Deployment Architecture

FastChat follows a distributed architecture with multiple components that can be deployed independently. The core components include:

```mermaid
graph TD
    User["User"] --> WebUI["fastchat.serve.gradio_web_server"]
    User --> API["fastchat.serve.openai_api_server"]
    
    WebUI --> Controller["fastchat.serve.controller"]
    API --> Controller
    
    Controller --> Worker1["fastchat.serve.model_worker"]
    Controller --> Worker2["fastchat.serve.multi_model_worker"]
    Controller --> Worker3["fastchat.serve.vllm_worker"]
    
    Worker1 --> Model1["LLM Model 1"]
    Worker2 --> ModelN1["Model N-1"]
    Worker2 --> ModelN2["Model N-2"]
    Worker3 --> Model3["LLM Model 3 (vLLM Optimized)"]
    
    subgraph "Distributed Cluster"
        Controller
        Worker1
        Worker2
        Worker3
    end
```

**Deployment Component Diagram**

Sources: [docker/docker-compose.yml:4-34](), [fastchat/serve/launch_all_serve.py:193-197](), [docs/commands/local_cluster.md:4-33]()

The deployment architecture consists of:

1.  **Controller**: Central component that manages workers via a heartbeat mechanism and routes requests using dispatch methods like `shortest_queue` [fastchat/serve/launch_all_serve.py:39-43]().
2.  **Model Workers**: Processes that host models. These can be standard workers, optimized `vllm_worker` instances [docs/vllm_integration.md:12-15](), or `multi_model_worker` instances for hosting several models on one GPU [docs/commands/local_cluster.md:29-31]().
3.  **Web UI**: Gradio interface for interacting with models.
4.  **API Server**: OpenAI-compatible API for programmatic access [docker/docker-compose.yml:27-34]().

## Deployment Options

### 1. Docker Deployment

FastChat provides Docker support for containerized deployment, facilitating consistent environments across development and production.

```mermaid
graph LR
    subgraph "Docker Stack"
        C["fastchat-controller
        (fastchat.serve.controller)"]
        W["fastchat-model-worker
        (fastchat.serve.model_worker)"]
        A["fastchat-api-server
        (fastchat.serve.openai_api_server)"]
    end
    
    C -- "Port 21001" --> W
    A -- "Controller Addr" --> C
    W -- "Volume" --> HF["/root/.cache/huggingface"]
```

**Docker Entity Mapping**

Sources: [docker/Dockerfile:1-7](), [docker/docker-compose.yml:1-37]()

The Docker deployment utilizes:
*   **Dockerfile**: Based on `nvidia/cuda:12.2.0-runtime-ubuntu20.04`, installing `fschat` with `model_worker` and `webui` extras [docker/Dockerfile:1-7]().
*   **Docker Compose**: Orchestrates the controller, model worker (with GPU reservations), and API server [docker/docker-compose.yml:4-34]().
*   **Persistence**: Uses a volume for HuggingFace cache to avoid re-downloading weights [docker/docker-compose.yml:16-17]().

### 2. Local GPU Cluster

For large-scale deployments, FastChat supports distributed setups across multiple nodes.

| Node | Component | Command Example |
| :--- | :--- | :--- |
| **node-01** | Controller | `python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002` |
| **node-01** | vLLM Worker | `python3 -m fastchat.serve.vllm_worker --model-path ... --controller http://node-01:10002` |
| **node-02** | Multi-Worker | `python3 -m fastchat.serve.multi_model_worker --model-path path1 --model-path path2` |

Sources: [docs/commands/local_cluster.md:1-33]()

### 3. Automated Launch Scripts

The `launch_all_serve.py` script automates the startup of a full stack (controller, multiple workers, and API server) by executing shell commands and monitoring logs for "Uvicorn running on" to ensure readiness [fastchat/serve/launch_all_serve.py:6-9, 202-206]().

*   **Launch**: `python launch_all_serve.py --model-path-address "model@host@port"` [fastchat/serve/launch_all_serve.py:2-4]().
*   **Shutdown**: The `shutdown_serve.py` utility can stop specific components or "all" by finding and killing PIDs associated with `fastchat.serve` [fastchat/serve/shutdown_serve.py:3-16]().

## Nginx Gateway Configuration

In production, an Nginx gateway is recommended to protect Gradio servers, provide load balancing, and handle HTTPS [fastchat/serve/gateway/README.md:5-11]().

**Key Gateway Features:**
*   **Firewalling**: Protects internal Gradio ports [fastchat/serve/gateway/README.md:7]().
*   **Session Persistence**: Uses `ip_hash` in the upstream configuration to ensure users stay connected to the same Gradio instance [fastchat/serve/gateway/nginx.conf:62-66]().
*   **Rate Limiting**: Limits connections per IP (`limit_conn perip 5`) and per server [fastchat/serve/gateway/nginx.conf:68-80]().
*   **SSL Termination**: Handles HTTPS on port 443 and redirects port 80 traffic to 443 [fastchat/serve/gateway/nginx.conf:72-95]().

Sources: [fastchat/serve/gateway/README.md:1-57](), [fastchat/serve/gateway/nginx.conf:1-98]()

## Optimized Workers (vLLM)

For high-throughput requirements, the `vllm_worker` is the preferred deployment choice. It offers continuous batching and roughly 10x higher throughput compared to the standard worker [docs/vllm_integration.md:1-3]().

**Usage:**
```bash
python3 -m fastchat.serve.vllm_worker --model-path lmsys/vicuna-7b-v1.5
```
If using quantized models, pass the `--quantization awq` flag [docs/vllm_integration.md:14-25]().

Sources: [docs/vllm_integration.md:1-26]()

## Production Best Practices

1.  **Concurrency Control**: Use `--limit-worker-concurrency` (default 5) to prevent Out-Of-Memory (OOM) errors during high load [fastchat/serve/launch_all_serve.py:121-125]().
2.  **GPU Management**: Use `CUDA_VISIBLE_DEVICES` to isolate GPUs for specific workers. The launch script validates that `--num-gpus` does not exceed the provided GPU list [fastchat/serve/launch_all_serve.py:186-191]().
3.  **Logging**: The `launch_all_serve.py` script redirects output to `./logs/` [fastchat/serve/launch_all_serve.py:20-23]().
4.  **Health Checks**: Monitor the controller's worker registry to ensure heartbeats are active and stale workers are removed.

Sources: [fastchat/serve/launch_all_serve.py:20-191](), [docs/commands/local_cluster.md:6-10]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/langchain_integration.md](docs/langchain_integration.md)
- [docs/openai_api.md](docs/openai_api.md)
- [docs/third_party_ui.md](docs/third_party_ui.md)
- [fastchat/__init__.py](fastchat/__init__.py)
- [fastchat/model/model_cllm.py](fastchat/model/model_cllm.py)
- [playground/FastChat_API_GoogleColab.ipynb](playground/FastChat_API_GoogleColab.ipynb)
- [playground/test_embedding/README.md](playground/test_embedding/README.md)
- [playground/test_embedding/test_classification.py](playground/test_embedding/test_classification.py)
- [playground/test_embedding/test_semantic_search.py](playground/test_embedding/test_semantic_search.py)
- [playground/test_embedding/test_sentence_similarity.py](playground/test_embedding/test_sentence_similarity.py)
- [pyproject.toml](pyproject.toml)
- [scripts/build-api.sh](scripts/build-api.sh)
- [tests/test_openai_langchain.py](tests/test_openai_langchain.py)

</details>



This page provides technical guidance for developers who want to integrate with FastChat's APIs. It covers the available API options, their setup, usage patterns, and example implementations. For information about deployment options, see [Deployment](#8.2).

## Overview of FastChat API Options

FastChat provides multiple API integration options depending on your needs:

1.  **OpenAI-Compatible REST API** - A fully OpenAI-compatible API for seamless integration with existing OpenAI client libraries [docs/openai_api.md:3-9]().
2.  **LangChain Integration** - Support for using open models within the LangChain ecosystem [docs/langchain_integration.md:1-4]().
3.  **Embedding API** - Dedicated endpoints for generating text embeddings for semantic search and classification [docs/openai_api.md:98-106]().
4.  **Third-Party UI Integration** - Guidance for connecting FastChat backends to external user interfaces [docs/third_party_ui.md:1-7]().

### System Architecture and Data Flow

The following diagram bridges the Natural Language Space (User Requests) to the Code Entity Space (FastChat modules).

```mermaid
graph TD
    User["User/Client"] -- "HTTP Request" --> Server["fastchat.serve.openai_api_server"]
    Server -- "REST API" --> Controller["fastchat.serve.controller"]
    Controller -- "RPC/Heartbeat" --> Worker["fastchat.serve.model_worker"]
    Worker -- "Load Model" --> Adapter["fastchat.model.model_adapter"]
    
    subgraph "Code Entity Space"
        Server
        Controller
        Worker
        Adapter
    end
    
    subgraph "Natural Language Space"
        User
    end
```
Sources: [docs/openai_api.md:13-30](), [pyproject.toml:15-19]()

## OpenAI-Compatible REST API

FastChat provides a REST API server that serves as a drop-in replacement for OpenAI's services. It is compatible with the `openai-python` library and standard `cURL` commands [docs/openai_api.md:3-4]().

### Setup Process

To use the OpenAI-compatible API, you must launch three components in order:

1.  **Controller**: `python3 -m fastchat.serve.controller` [docs/openai_api.md:17]().
2.  **Model Worker**: `python3 -m fastchat.serve.model_worker --model-path lmsys/vicuna-7b-v1.5` [docs/openai_api.md:23]().
3.  **API Server**: `python3 -m fastchat.serve.openai_api_server --host localhost --port 8000` [docs/openai_api.md:29]().

### Usage Examples

#### OpenAI Official SDK
FastChat is compatible with `openai-python` >= 1.0 [docs/openai_api.md:37-39]().

```python
import openai

openai.api_key = "EMPTY"
openai.base_url = "http://localhost:8000/v1/"

model = "vicuna-7b-v1.5"

# Chat completion
completion = openai.chat.completions.create(
  model=model,
  messages=[{"role": "user", "content": "Hello! What is your name?"}]
)
print(completion.choices[0].message.content)
```
Sources: [docs/openai_api.md:43-63]()

#### cURL Integration
Standard HTTP requests can be used for chat, completions, and model listing [docs/openai_api.md:68-106]().

| Feature | Endpoint | Method |
| :--- | :--- | :--- |
| List Models | `/v1/models` | GET |
| Chat Completions | `/v1/chat/completions` | POST |
| Text Completions | `/v1/completions` | POST |
| Embeddings | `/v1/embeddings` | POST |

Sources: [docs/openai_api.md:71-106]()

## LangChain Integration

FastChat's OpenAI-compatible API enables local models to be used within LangChain. To support LangChain's default behavior, workers should be launched with faux OpenAI model names [docs/langchain_integration.md:16-23]().

### LangChain Component Mapping

```mermaid
graph LR
    LC_Chat["langchain.chat_models.ChatOpenAI"] --> FC_Chat["/v1/chat/completions"]
    LC_Embed["langchain.embeddings.OpenAIEmbeddings"] --> FC_Embed["/v1/embeddings"]
    LC_Index["langchain.indexes.VectorstoreIndexCreator"] --> LC_Embed
    
    subgraph "FastChat API Endpoints"
        FC_Chat
        FC_Embed
    end
```

### Integration Example
To use Vicuna for question answering over a local text file:

```python
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings
from langchain.indexes import VectorstoreIndexCreator

# Initialize with FastChat endpoint
embedding = OpenAIEmbeddings(model="text-embedding-ada-002")
llm = ChatOpenAI(model="gpt-3.5-turbo")

# Create index from local text
index = VectorstoreIndexCreator(embedding=embedding).from_loaders([loader])
answer = index.query("Who is the speaker?", llm=llm)
```
Sources: [docs/langchain_integration.md:67-90](), [tests/test_openai_langchain.py:15-34]()

## Embedding API

The embedding API allows users to convert text into high-dimensional vectors for downstream tasks like semantic search or classification [playground/test_embedding/test_semantic_search.py:10-37]().

### Applications
*   **Semantic Search**: Finding relevant documents by calculating cosine similarity between query and document embeddings [playground/test_embedding/test_semantic_search.py:57-73]().
*   **Classification**: Training a `RandomForestClassifier` on embedding vectors to predict categories or scores [playground/test_embedding/test_classification.py:55-66]().
*   **Similarity Comparison**: Measuring the distance between sentences [playground/test_embedding/test_sentence_similarity.py:32-41]().

### Batch Configuration
If encountering CUDA Out-of-Memory (OOM) errors during embedding generation, the batch size can be adjusted:
`export FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE=1` [docs/openai_api.md:143]().

Sources: [playground/test_embedding/test_sentence_similarity.py:10-41](), [playground/test_embedding/test_classification.py:16-35]()

## Playground and Third-Party UI

### Google Colab Playground
FastChat provides a notebook, `FastChat_API_GoogleColab.ipynb`, which demonstrates how to run the entire stack (Controller, Worker, API Server) within a Colab environment using Python `threading` to manage the background processes [playground/FastChat_API_GoogleColab.ipynb:63-122]().

### Third-Party UIs
FastChat models can be hosted behind third-party UIs by exposing the API server through tunneling services like **Tunnelmole** or **ngrok** [docs/third_party_ui.md:1-25]().

Supported third-party UIs include:
*   WongSaang's ChatGPT UI
*   McKayWrigley's Chatbot UI
*   BetterChatGPT (requires custom model name configuration)

Sources: [docs/third_party_ui.md:5-9](), [playground/FastChat_API_GoogleColab.ipynb:1-12]()

## Advanced API Configuration

### Multi-Model Serving
To serve multiple models from a single process (sharing GPU resources), use the `multi_model_worker` [docs/openai_api.md:114-119]().

```bash
python3 -m fastchat.serve.multi_model_worker \
    --model-path lmsys/vicuna-7b-v1.5 --model-names vicuna-7b-v1.5 \
    --model-path lmsys/longchat-7b-16k --model-names longchat-7b-16k
```

### Environment Variables
| Variable | Purpose |
| :--- | :--- |
| `FASTCHAT_WORKER_API_TIMEOUT` | Sets the response timeout for model workers (default 100s) [docs/openai_api.md:133-136](). |
| `FASTCHAT_WORKER_API_EMBEDDING_BATCH_SIZE` | Controls the batch size for embedding requests [docs/openai_api.md:143](). |
| `OPENAI_API_BASE` | Used by clients to point to the local FastChat server [docs/langchain_integration.md:38](). |

### Scripted Deployment
For production-like setups, `scripts/build-api.sh` provides a template for spinning up the controller, workers, and API server inside `screen` sessions [scripts/build-api.sh:36-61]().

Sources: [docs/openai_api.md:108-144](), [scripts/build-api.sh:1-61]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/model_support.md](docs/model_support.md)
- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_registry.py](fastchat/model/model_registry.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



This page defines codebase-specific terms, jargon, and architectural components of the FastChat repository. It serves as a technical reference for onboarding engineers to understand the mapping between conceptual system names and their underlying code implementations.

## Core System Concepts

### Model Adapter
A design pattern used to abstract the differences between various Large Language Models (LLMs). Since different models (e.g., Llama, ChatGLM, T5) require different loading logic and generation procedures, the `BaseModelAdapter` [fastchat/model/model_adapter.py:97-145]() provides a unified interface.
*   **Key Function**: `get_model_adapter(model_path)` [fastchat/model/model_adapter.py:158-172]() performs a lookup in the `model_adapters` registry [fastchat/model/model_adapter.py:149]() to find an adapter that matches the model's name or path.
*   **Registration**: New models are integrated by calling `register_model_adapter` [fastchat/model/model_adapter.py:152-154]().

### Conversation Template
A structured definition of how a chat history is transformed into a single prompt string for the model. It is implemented via the `Conversation` dataclass [fastchat/conversation.py:48-74]().
*   **Separator Styles**: Managed by the `SeparatorStyle` enum [fastchat/conversation.py:16-42](), defining how roles (USER/ASSISTANT) and messages are delimited (e.g., `LLAMA2`, `CHATML`, `ADD_COLON_SINGLE`).
*   **Prompt Construction**: The `get_prompt()` method [fastchat/conversation.py:76-176]() iterates through messages and applies the specific `sep_style` to format the final string.

### Model Registry
A metadata store for models, providing links, descriptions, and "simple names" for display in the UI or Leaderboard.
*   **Entity**: `ModelInfo` namedtuple [fastchat/model/model_registry.py:6]().
*   **Data Structure**: `model_info` is an `OrderedDict` [fastchat/model/model_registry.py:9]() populated via `register_model_info` [fastchat/model/model_registry.py:12-19]().

## Distributed Serving Terminology

### Controller
The central coordination node in a FastChat deployment. It manages worker registration and request dispatching.
*   **Implementation**: The `Controller` class [fastchat/serve/controller.py:64-222]() tracks `WorkerInfo` [fastchat/serve/controller.py:49-55]().
*   **Heartbeat**: A `heart_beat_thread` [fastchat/serve/controller.py:70-73]() periodically calls `remove_stale_workers_by_expiration` [fastchat/serve/controller.py:219-222]() based on `CONTROLLER_HEART_BEAT_EXPIRATION` [fastchat/constants.py:58-60]().

### Model Worker
A process that hosts a specific model and performs inference.
*   **Base Class**: `BaseModelWorker` provides common networking logic.
*   **Standard Worker**: `ModelWorker` [fastchat/serve/model_worker.py:38-103]() uses Hugging Face `transformers` for inference.
*   **Optimized Workers**: Specialized workers like `VLLMWorker` [fastchat/serve/vllm_worker.py:31-66]() wrap high-performance engines like vLLM.

### Dispatch Method
The algorithm used by the Controller to select a worker for a specific request.
*   **LOTTERY**: Random selection weighted by worker speed [fastchat/serve/controller.py:157-189]().
*   **SHORTEST_QUEUE**: Selects the worker with the lowest `queue_length / speed` ratio [fastchat/serve/controller.py:190-205]().

## System Data Flow Diagrams

### Inference Request Pipeline
This diagram bridges the "Natural Language Space" (User Input) to the "Code Entity Space" (Internal Logic).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Hello, how are you?'"]
    end

    subgraph "Code Entity Space: OpenAI API Server"
        API["openai_api_server.py"]
        Req["ChatCompletionRequest"]
    end

    subgraph "Code Entity Space: Model Worker"
        Conv["Conversation Object (conversation.py)"]
        Adapter["BaseModelAdapter (model_adapter.py)"]
        Gen["generate_stream_func"]
    end

    UserMsg -->|POST /v1/chat/completions| API
    API --> Req
    Req -->|get_conv_template| Conv
    Conv -->|get_prompt()| PromptStr["Formatted Prompt String"]
    PromptStr --> Gen
    Gen -->|load_model| Adapter
    Adapter -->|Inference| Output["Generated Text"]
```
**Sources:** [fastchat/serve/openai_api_server.py:37-42](), [fastchat/conversation.py:76-89](), [fastchat/model/model_adapter.py:220-221](), [fastchat/serve/model_worker.py:96-103]()

### Distributed Architecture Interaction
This diagram maps system components to their specific code identifiers and communication protocols.

```mermaid
sequenceDiagram
    participant W as ModelWorker (model_worker.py)
    participant C as Controller (controller.py)
    participant S as OpenAI Server (openai_api_server.py)

    Note over W: init_heart_beat()
    W->>C: register_worker (POST /register_worker)
    Note right of C: Store WorkerInfo in self.worker_info

    S->>C: get_worker_address (POST /get_worker_address)
    C-->>S: Worker Address (e.g., http://10.0.0.5:21002)

    S->>W: worker_generate_stream (POST /worker_generate_stream)
    W-->>S: JSON Stream (text, usage, finish_reason)
    
    loop Heartbeat
        W->>C: receive_heart_beat (POST /receive_heart_beat)
        Note right of C: Update last_heart_beat timestamp
    end
```
**Sources:** [fastchat/serve/controller.py:75-102](), [fastchat/serve/controller.py:156-205](), [fastchat/serve/model_worker.py:101-103](), [fastchat/serve/openai_api_server.py:98-100]()

## Key Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ELO** | A rating system used to calculate model rankings based on pairwise battles in Chatbot Arena. | [fastchat/serve/monitor/monitor.py:24]() |
| **FSDP** | Fully Sharded Data Parallel; used for memory-efficient training of large models. | [README.md:133-140]() |
| **AWQ / GPTQ** | Quantization methods (Activation-aware Weight Quantization / Generalized Post-Training Quantization) supported for model loading. | [fastchat/model/model_adapter.py:43-46]() |
| **Context Len** | The maximum number of tokens a model can process in a single window. | [fastchat/serve/model_worker.py:95]() |
| **Stop Str** | A specific string sequence that, when generated, signals the model to stop further token production. | [fastchat/conversation.py:70]() |
| **Worker Speed** | A heuristic value (usually tokens/sec) used by the Controller to weight the LOTTERY dispatching. | [fastchat/serve/controller.py:51]() |

**Sources:** [fastchat/serve/monitor/monitor.py:24-25](), [fastchat/model/model_adapter.py:43-46](), [fastchat/serve/model_worker.py:95-96](), [fastchat/serve/controller.py:49-55](), [fastchat/conversation.py:70-72]()