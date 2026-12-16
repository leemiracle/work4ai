<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 2 Getting Started · fetched 2026-11-22 -->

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

