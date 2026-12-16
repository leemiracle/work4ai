<!-- source: DeepWiki mcp.deepwiki.com · repo getumbrel/llama-gpt · page 3 System Components · fetched 2026-11-19 -->

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides a technical overview of the main components that make up the LlamaGPT system, explaining their roles, configurations, and interactions. For installation and deployment instructions, see [Installation and Deployment](#2), and for usage details, see [Usage Guide](#5).

LlamaGPT is composed of two primary services that work together to deliver a private, offline ChatGPT-like experience, along with model management functionality that handles model downloading and loading.

```mermaid
graph TD
    subgraph "LlamaGPT System Architecture"
        User["User"]
        ExtApp["External Applications"]
        
        subgraph "llama-gpt-ui"
            UI["Next.js Web Interface"]
            UIConfig["Environment Configuration"]
        end
        
        subgraph "llama-gpt-api"
            API["llama.cpp Python API"]
            ModelLoader["Model Loading Logic"]
            OpenAICompat["OpenAI-compatible API"]
        end
        
        subgraph "Models"
            ModelFiles["Model Files (.bin)"]
        end
        
        User --> |"http://localhost:3000"| UI
        ExtApp --> |"http://localhost:3001"| OpenAICompat
        UI --> |"Sends prompts to\nhttp://llama-gpt-api:8000"| API
        API --> ModelLoader
        ModelLoader --> ModelFiles
    end
```

Sources: [docker-compose.yml:1-38](), [README.md:1-252]()

## Core Services

LlamaGPT consists of two main services that run as separate containers:

| Service | Purpose | Port | Technology |
|---------|---------|------|------------|
| llama-gpt-api | Backend API for model inference | 3001 (external), 8000 (internal) | llama.cpp Python bindings |
| llama-gpt-ui | Frontend web interface | 3000 | Next.js |

Sources: [docker-compose.yml:3-38]()

### API Service (llama-gpt-api)

The API service is built on top of the llama.cpp Python bindings and serves as the backend for LlamaGPT. It handles model loading, inference, and provides both a private API for the UI and an OpenAI-compatible API for external applications.

Key characteristics:
- Uses the `abetlen/llama-cpp-python` Docker image
- Loads and manages language models
- Exposes an internal API at port 8000 for the UI service
- Provides an OpenAI-compatible API at port 3001 for external applications
- Includes memory locking capability through the `USE_MLOCK` environment variable
- Runs in a Docker container with IPC_LOCK capability for performance optimization

Configuration parameters are passed through environment variables:
- `MODEL`: Path to the model file
- `MODEL_DOWNLOAD_URL`: URL to download the model if not present
- `N_GQA`: Grouped Query Attention setting (model-specific parameter)
- `USE_MLOCK`: Whether to lock memory to prevent swapping

Sources: [docker-compose.yml:4-20]()

### UI Service (llama-gpt-ui)

The UI service provides a user-friendly web interface for interacting with the language model. It's built with Next.js and offers a ChatGPT-like chat experience.

Key characteristics:
- Custom-built web interface
- Communicates with the API service
- Exposes a web UI at port 3000
- Configurable system prompts and other settings

Configuration is managed through environment variables:
- `OPENAI_API_KEY`: API key for authentication (placeholder value used)
- `OPENAI_API_HOST`: URL of the API service
- `DEFAULT_MODEL`: Path to the default model
- `NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT`: Default system prompt used for the assistant
- `WAIT_HOSTS` and `WAIT_TIMEOUT`: Parameters for startup orchestration

Sources: [docker-compose.yml:22-37]()

## Model Management

LlamaGPT dynamically manages model files, handling both downloading and loading of models as needed.

```mermaid
flowchart TD
    Start["Start API Service"] --> CheckModel{"Model\nFile\nExists?"}
    CheckModel -->|"Yes"| LoadModel["Load Model into Memory"]
    CheckModel -->|"No"| DownloadModel["Download Model from URL"]
    DownloadModel --> LoadModel
    LoadModel --> StartAPI["Start API Server"]
    StartAPI --> HandleRequests["Process Inference Requests"]
    
    subgraph "Model Management Process"
        CheckModel
        DownloadModel
        LoadModel
    end
```

Sources: [docker-compose.yml:14-15](), [README.md:130-142]()

### Supported Models

LlamaGPT supports several models with different sizes and capabilities:

| Model Name | Size | Format | Download Size | Memory Required |
|------------|------|--------|---------------|-----------------|
| Nous Hermes Llama 2 7B Chat | 7B | GGML q4_0 | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 13B Chat | 13B | GGML q4_0 | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 70B Chat | 70B | GGML q4_0 | 38.87GB | 41.37GB |
| Code Llama 7B Chat | 7B | GGUF Q4_K_M | 4.24GB | 6.74GB |
| Code Llama 13B Chat | 13B | GGUF Q4_K_M | 8.06GB | 10.56GB |
| Phind Code Llama 34B Chat | 34B | GGUF Q4_K_M | 20.22GB | 22.72GB |

The models are stored in the `/models` directory, which is mounted as a volume in the Docker setup.

Sources: [README.md:55-66](), [docker-compose.yml:9]()

## Request Processing Flow

Below is a detailed diagram of how a user request flows through the LlamaGPT system components:

```mermaid
sequenceDiagram
    actor User
    participant UI as "llama-gpt-ui (Next.js)"
    participant API as "llama-gpt-api (llama.cpp)"
    participant ModelLoader as "ModelLoader"
    participant Model as "Language Model (.bin)"
    
    User->>UI: Enter prompt in web interface
    Note over UI: Parse user input
    
    UI->>API: POST request to /v1/chat/completions
    
    alt First request
        API->>ModelLoader: Check if model is loaded
        ModelLoader->>Model: Load model if needed
        Model-->>ModelLoader: Model loaded
        ModelLoader-->>API: Ready for inference
    end
    
    API->>Model: Process prompt
    
    loop Token generation
        Model-->>API: Generate next token
        API-->>UI: Stream token (Server-Sent Event)
        UI-->>User: Display token in chat interface
    end
    
    Note over API: Complete response generated
    API-->>UI: End stream
    UI-->>User: Show complete response
```

Sources: [docker-compose.yml:1-38](), [README.md:52-54]()

## Volume Management

LlamaGPT uses Docker volumes to manage persistent data and configuration:

| Volume | Mount Point | Purpose |
|--------|-------------|---------|
| models | /models | Stores downloaded model files |
| api | /api | Contains API configuration and scripts |

These volumes ensure that model files persist between container restarts and don't need to be re-downloaded.

Sources: [docker-compose.yml:8-10]()

## Environment Configuration

The behavior of LlamaGPT can be customized through several environment variables:

| Environment Variable | Service | Purpose |
|----------------------|---------|---------|
| MODEL | api | Path to the model file |
| MODEL_DOWNLOAD_URL | api | URL to download the model if not present |
| N_GQA | api | Grouped Query Attention setting |
| USE_MLOCK | api | Memory locking to prevent swapping |
| OPENAI_API_KEY | ui | Authentication key (placeholder used) |
| OPENAI_API_HOST | ui | URL of the API service |
| DEFAULT_MODEL | ui | Path to the default model |
| NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT | ui | Default system prompt |
| WAIT_HOSTS | ui | Services to wait for before starting |
| WAIT_TIMEOUT | ui | Maximum time to wait for dependencies |

Sources: [docker-compose.yml:13-37]()

## Inter-Service Communication

The LlamaGPT services communicate with each other through HTTP:

```mermaid
graph TD
    subgraph "Network Communication"
        User["User Browser"]
        ExtApp["External Application"]
        
        subgraph "Docker Network"
            UI["llama-gpt-ui\nContainer"]
            API["llama-gpt-api\nContainer"]
        end
        
        User -->|"HTTP (3000)"| UI
        ExtApp -->|"HTTP (3001)"| API
        UI -->|"HTTP (llama-gpt-api:8000)"| API
    end
```

- The UI service communicates with the API service using HTTP on port 8000 (internal Docker network)
- Users access the UI service on port 3000
- External applications can access the OpenAI-compatible API on port 3001

Sources: [docker-compose.yml:12-36]()

## System Requirements

The resources required by LlamaGPT vary significantly based on the model size:

| Model Size | Minimum RAM | Recommended RAM | Performance Range |
|------------|-------------|----------------|-------------------|
| 7B | 8GB | 16GB | 0.9 - 54 tokens/sec |
| 13B | 12GB | 32GB | 1.5 - 25 tokens/sec |
| 34B/70B | 24GB/48GB | 64GB | 1.6 - 10.26 tokens/sec |

Performance varies by hardware, with M1/M2 Macs typically providing faster inference than comparable x86 systems.

Sources: [README.md:176-221]()

---

