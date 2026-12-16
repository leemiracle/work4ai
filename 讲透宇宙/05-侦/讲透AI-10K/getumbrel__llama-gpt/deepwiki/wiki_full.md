# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



LlamaGPT is a self-hosted, offline chatbot application powered by Llama 2 language models. It provides a private, ChatGPT-like experience with all data remaining on the user's device. This overview introduces the system's purpose, architecture, and key capabilities.

For detailed installation instructions, see [Installation and Deployment](#2). For information about the individual system components, see [System Components](#3).

## High-Level Architecture

LlamaGPT consists of two main components that work together to provide a complete chatbot experience:

1. **Backend API (`llama-gpt-api`)**: Handles model loading and inference using `llama.cpp`
2. **Frontend UI (`llama-gpt-ui`)**: Provides a user interface for interacting with the model

### System Architecture Diagram

```mermaid
graph TD
    User["User"] --> WebUI["llama-gpt-ui (Port 3000)"]
    WebUI --> API["llama-gpt-api (Port 8000)"]
    API --> LlamaCPP["llama_cpp.Llama"]
    LlamaCPP --> ModelFile["GGML/GGUF Model"]
    
    ExternalApp["External Applications"] --> OpenAIAPI["OpenAI API (Port 3001)"]
    OpenAIAPI --> API
```

Sources: [README.md:1-252]()

### Request Processing Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as "llama-gpt-ui (Next.js)"
    participant API as "llama-gpt-api (FastAPI)"
    participant LlamaCPP as "llama_cpp.Llama"
    participant Model as "GGML/GGUF Model"
    
    User->>UI: Enter prompt
    UI->>API: POST /v1/chat/completions
    API->>LlamaCPP: llama.create_completion()
    LlamaCPP->>Model: Load model (if not loaded)
    LlamaCPP->>Model: Process prompt
    Model-->>LlamaCPP: Generated tokens
    LlamaCPP-->>API: Return generated text
    API-->>UI: Stream response
    UI-->>User: Display generated text
```

Sources: [README.md:51-53](), [README.md:167-168]()

## Key Features

- **100% Private**: All processing happens locally, with no data leaving your device
- **Multiple Model Support**: Compatible with various Llama 2 and Code Llama models
- **Cross-Platform Deployment**: Runs on umbrelOS, M1/M2 Macs, Docker, and Kubernetes
- **Hardware Acceleration**: Optional CUDA support for NVIDIA GPUs
- **API Compatibility**: Provides an OpenAI-compatible API for integration with other tools

Sources: [README.md:8-11]()

## Supported Models

LlamaGPT supports several models with varying capabilities and resource requirements:

| Model | Size | Download Size | Memory Required |
|-------|------|---------------|-----------------|
| Nous Hermes Llama 2 7B Chat | 7B | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 13B Chat | 13B | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 70B Chat | 70B | 38.87GB | 41.37GB |
| Code Llama 7B Chat | 7B | 4.24GB | 6.74GB |
| Code Llama 13B Chat | 13B | 8.06GB | 10.56GB |
| Phind Code Llama 34B Chat | 34B | 20.22GB | 22.72GB |

For more detailed information about supported models, see [Supported Models](#1.3).

Sources: [README.md:56-66]()

## Deployment Options

LlamaGPT can be deployed in several ways:

### Deployment Diagram

```mermaid
flowchart LR
    LlamaGPT["LlamaGPT System"] --> UmbrelOS["umbrelOS"]
    LlamaGPT --> Mac["M1/M2 Mac"]
    LlamaGPT --> Docker["Docker"]
    LlamaGPT --> K8s["Kubernetes"]
    
    UmbrelOS --> AppStore["Umbrel App Store"]
    Mac --> MacScript["run-mac.sh"]
    Docker --> DockerScript["run.sh"]
    Docker --> CUDA{"CUDA Support"}
    CUDA -->|"Yes"| GPU["NVIDIA GPU"]
    CUDA -->|"No"| CPU["CPU-only"]
    K8s --> K8sManifests["/deploy/kubernetes"]
```

Sources: [README.md:70-165]()

## System Operation

When LlamaGPT is started:

1. The system checks if the selected model is already downloaded
2. If not, it automatically downloads the model to the `/models` directory
3. The model is loaded into memory by the API service
4. The UI service starts and connects to the API
5. Users can access the UI at `http://localhost:3000`
6. External applications can access the OpenAI-compatible API at `http://localhost:3001`

API documentation is available at `http://localhost:3001/docs`.

Sources: [README.md:130-142](), [README.md:167-168]()

## Performance Considerations

The system's performance varies significantly based on hardware and model size:

- Small models (7B) run reasonably well on most hardware (2-54 tokens/sec)
- Medium models (13B) require better hardware for responsive experience
- Large models (70B, 34B) need powerful hardware with substantial RAM

GPU acceleration via CUDA can significantly improve performance for systems with NVIDIA GPUs.

| Model | Device | Generation Speed |
|-------|--------|-----------------|
| Llama 2 7B | M1 Max MacBook Pro | 54 tokens/sec |
| Llama 2 7B | Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| Llama 2 70B | M1 Max MacBook Pro | 4.8 tokens/sec |
| Code Llama 34B | M1 Max MacBook Pro | 10.26 tokens/sec |

For detailed guidance on optimizing performance for your specific hardware configuration, see [Performance Optimization](#5.3).

Sources: [README.md:176-220]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This document provides a technical overview of the LlamaGPT system architecture, explaining the core components and their interactions. It focuses on the structural organization of the system, including services, data flows, and deployment considerations. For installation instructions, see [Installation and Deployment](#2), and for details about features, see [Features and Capabilities](#1.2).

## High-Level Architecture Overview

LlamaGPT is a self-hosted, offline chatbot application built on Llama 2 language models. The system follows a client-server architecture with two primary components:

1. **Backend API Service** (`llama-gpt-api`): Handles model loading and inference
2. **Frontend UI Service** (`llama-gpt-ui`): Provides a ChatGPT-like user interface 

### Core Architecture Diagram

```mermaid
graph TD
    User["User"] --> WebUI["Web UI (localhost:3000)"]
    WebUI --> API["LlamaGPT API (localhost:8000)"]
    API --> LlamaCPP["llama.cpp Python Bindings"]
    LlamaCPP --> Model["Language Model"]
    
    ExternalApps["External Applications"] --> OpenAIAPI["OpenAI-compatible API (localhost:3001)"]
    OpenAIAPI --> API
```

Sources: [docker-compose.yml:1-38](), [README.md:7-12]()

## Docker Container Structure

LlamaGPT is primarily deployed as a set of Docker containers orchestrated through Docker Compose.

### Container Architecture Diagram

```mermaid
graph TD
    subgraph "Docker Compose Environment"
        subgraph "llama-gpt-api"
            API["API Service"]
            RunScript["run.sh"]
        end
        
        subgraph "llama-gpt-ui"
            WebUI["Next.js UI"]
        end
        
        API -->|"mounts"| ModelVolume["/models Volume"]
        API -->|"mounts"| APIVolume["/api Volume"]
    end
    
    User["User Browser"] -->|"http://localhost:3000"| WebUI
    WebUI -->|"http://llama-gpt-api:8000"| API
    
    ExternalApps["External Applications"] -->|"http://localhost:3001"| API
```

Sources: [docker-compose.yml:4-20](), [docker-compose.yml:22-37]()

### Container Details

#### llama-gpt-api Container

- **Base Image**: `ghcr.io/abetlen/llama-cpp-python`
- **Exposed Port**: 8000 (mapped to host port 3001)
- **Mounted Volumes**:
  - `/models`: Stores language model files
  - `/api`: Contains API code and scripts
- **Environment Variables**:
  - `MODEL`: Path to the model file
  - `MODEL_DOWNLOAD_URL`: URL to download the model if not present
  - `N_GQA`: Model-specific parameter
  - `USE_MLOCK`: Set to 1 to lock model in memory

Sources: [docker-compose.yml:4-20]()

#### llama-gpt-ui Container

- **Exposed Port**: 3000 (mapped to host port 3000)
- **Environment Variables**:
  - `OPENAI_API_KEY`: Dummy API key
  - `OPENAI_API_HOST`: Points to the API service
  - `DEFAULT_MODEL`: Path to the default model
  - `NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT`: Default system prompt
  - `WAIT_HOSTS`: Service dependencies to wait for
  - `WAIT_TIMEOUT`: Maximum wait time

Sources: [docker-compose.yml:22-37]()

## Request Processing Flow

The following sequence diagram illustrates how user requests flow through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "llama-gpt-ui (Next.js)"
    participant API as "llama-gpt-api"
    participant LlamaCPP as "llama.cpp Python Bindings"
    participant Model as "Language Model File"
    
    User->>UI: "Enter prompt on http://localhost:3000"
    UI->>API: "Send prompt to http://llama-gpt-api:8000"
    API->>LlamaCPP: "Process prompt"
    LlamaCPP->>Model: "Load model from /models"
    LlamaCPP->>Model: "Run inference"
    Model-->>LlamaCPP: "Generate text"
    LlamaCPP-->>API: "Return generated text"
    API-->>UI: "Stream response"
    UI-->>User: "Display response"
```

Sources: [docker-compose.yml:33-34](), [README.md:51-53]()

## Model Management

LlamaGPT automatically handles model downloading and loading. Models are stored in the `/models` volume and loaded by the API service on startup.

### Supported Models

| Model | Size | Download Size | Memory Required |
|-------|------|---------------|-----------------|
| Nous Hermes Llama 2 7B Chat | 7B | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 13B Chat | 13B | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 70B Chat | 70B | 38.87GB | 41.37GB |
| Code Llama 7B Chat | 7B | 4.24GB | 6.74GB |
| Code Llama 13B Chat | 13B | 8.06GB | 10.56GB |
| Phind Code Llama 34B Chat | 34B | 20.22GB | 22.72GB |

Sources: [README.md:57-66](), [docker-compose.yml:14-15]()

## Deployment Options

LlamaGPT supports multiple deployment methods to accommodate various platforms and hardware configurations.

```mermaid
graph TD
    LlamaGPT["LlamaGPT System"] --> UmbrelOS["umbrelOS Deployment"]
    LlamaGPT --> Mac["M1/M2 Mac Deployment"]
    LlamaGPT --> Docker["Docker Deployment"]
    LlamaGPT --> K8s["Kubernetes Deployment"]
    
    UmbrelOS -->|"One-click install"| AppStore["Umbrel App Store"]
    Mac -->|"Use script"| MacScript["run-mac.sh --model <size>"]
    Docker -->|"Use script"| DockerScript["run.sh --model <size>"]
    Docker --> CUDA["Using NVIDIA GPU?"]
    CUDA -->|"Yes"| GPU["Add --with-cuda flag"]
    CUDA -->|"No"| CPU["Standard deployment"]
    K8s -->|"Apply manifests"| K8sManifests["kubectl apply -k deploy/kubernetes/"]
```

Sources: [README.md:70-164]()

### Deployment-Specific Configurations

1. **umbrelOS**: One-click installation via Umbrel App Store
2. **M1/M2 Mac**: Uses `run-mac.sh` script with Metal acceleration
3. **Docker**: 
   - Standard: Uses `run.sh` script
   - CUDA: Uses `run.sh --with-cuda` for NVIDIA GPU acceleration
4. **Kubernetes**: Uses manifests in `/deploy/kubernetes` directory

Sources: [README.md:70-164]()

## OpenAI-Compatible API

LlamaGPT provides an OpenAI-compatible API endpoint accessible at `http://localhost:3001`. This allows external applications to interact with LlamaGPT using the same API conventions as OpenAI services.

```mermaid
graph TD
    ExternalApp["External Application"] -->|"POST /v1/chat/completions"| OpenAIAPI["OpenAI-compatible API (localhost:3001)"]
    OpenAIAPI --> LlamaAPI["LlamaGPT API Service"]
    LlamaAPI --> LlamaCPP["llama.cpp Python Bindings"]
    LlamaCPP --> Model["Language Model"]
```

Sources: [README.md:166-168](), [docker-compose.yml:11-12]()

## Performance Considerations

The performance of LlamaGPT varies significantly based on hardware and model size:

- System uses memory locking (`USE_MLOCK: 1`) to prevent swapping and improve performance
- Generation speed ranges from ~1 token/sec on Raspberry Pi to ~54 tokens/sec on M1 Max MacBook Pro (for 7B model)
- Larger models (70B, 34B) require substantially more RAM and computational power
- CUDA support significantly improves performance on systems with NVIDIA GPUs

Sources: [docker-compose.yml:17-19](), [README.md:176-220]()

## Technical Implementation Notes

- The API service is based on `llama.cpp` Python bindings
- The UI service is built with Next.js
- Communication between UI and API occurs via HTTP
- Models are automatically downloaded if not present in the `/models` directory
- API service can handle both direct UI requests and external OpenAI-compatible API requests

Sources: [docker-compose.yml:5-6](), [docker-compose.yml:25-26]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of LlamaGPT's features and capabilities, focusing on its user interface, API functionality, and core capabilities. For information about the overall system architecture, see [System Architecture](#1.1), and for details about specific model support, see [Supported Models](#1.3).

## Core Features

LlamaGPT is a self-hosted, offline chatbot application that provides a ChatGPT-like experience while maintaining 100% privacy. All processing occurs locally, with no data leaving the user's device.

```mermaid
graph TD
    subgraph "Core Features"
        F1["Self-hosted & Offline Operation"]
        F2["ChatGPT-like Interface"]
        F3["OpenAI-compatible API"]
        F4["Multiple Model Support"]
        F5["Cross-platform Deployment"]
    end
    
    F1 --> P1["No data leaves device"]
    F2 --> P2["Web UI at localhost:3000"]
    F3 --> P3["API endpoint at localhost:3001"]
    F4 --> P4["Llama 2 & Code Llama models"]
    F5 --> P5["umbrelOS, Mac, Docker, Kubernetes"]
```

Sources: [README.md:7-11](), [README.md:37-46]()

## User Interface

LlamaGPT provides a modern, intuitive chat interface similar to ChatGPT, allowing users to interact with large language models through a web browser.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Web UI" as UI
    participant "LlamaGPT API" as API
    participant "Llama Model" as Model
    
    User->>UI: Enter prompt
    UI->>API: Submit prompt via HTTP
    API->>Model: Process with llama.cpp
    Model-->>API: Generate response tokens
    API-->>UI: Stream tokens back
    UI-->>User: Display formatted response
    
    Note over UI,API: Communication via localhost:8000
    Note over API,Model: Inference managed by llama.cpp
```

### Key UI Features

- **Real-time streaming responses**: Text appears progressively as it's generated
- **Conversation history**: Complete chat history maintained within the session
- **Markdown rendering**: Support for rich text formatting including code blocks and lists
- **Code syntax highlighting**: Proper formatting for programming code snippets
- **Mobile-responsive design**: Adapts to different screen sizes

Sources: [README.md:51-53]()

## OpenAI-Compatible API

One of LlamaGPT's standout features is its OpenAI-compatible API endpoint, making it a drop-in replacement for applications designed to work with OpenAI's API.

```mermaid
graph TD
    subgraph "API Integration"
        A1["External Applications"]
        A2["OpenAI Client Libraries"]
        A3["Custom Applications"]
    end
    
    subgraph "LlamaGPT Services"
        B1["OpenAI-compatible API (localhost:3001)"]
        B2["LlamaGPT API Service"]
        B3["llama.cpp Python Bindings"]
        B4["Language Model"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    
    C1["API Documentation"] --> C2["Swagger UI (localhost:3001/docs)"]
```

### API Features

- **Compatible endpoints**: Implements key OpenAI API endpoints
- **Request format**: Uses the same request format as OpenAI API
- **Streaming support**: Real-time token streaming capabilities 
- **Interactive documentation**: Swagger UI available at http://localhost:3001/docs
- **Local processing**: All requests processed locally with no external dependencies

Sources: [README.md:166-168]()

## Performance Characteristics

LlamaGPT's performance varies based on the model size and hardware capabilities. Here's a comparison of generation speeds across different models and hardware configurations:

| Model | Size | Average Generation Speed |
|-------|------|--------------------------|
| Nous Hermes Llama 2 7B | 7B | 2-54 tokens/sec |
| Nous Hermes Llama 2 13B | 13B | 1.5-20 tokens/sec |
| Nous Hermes Llama 2 70B | 70B | 1.6-4.8 tokens/sec |
| Code Llama 7B | 7B | ~41 tokens/sec (M1 Max) |
| Code Llama 13B | 13B | ~25 tokens/sec (M1 Max) |
| Phind Code Llama 34B | 34B | ~10.26 tokens/sec (M1 Max) |

Sources: [README.md:176-221]()

## Hardware Acceleration

LlamaGPT can leverage hardware acceleration to improve performance significantly:

```mermaid
flowchart LR
    subgraph "Hardware Acceleration Options"
        H1["CPU (All platforms)"]
        H2["Metal (Apple Silicon)"]
        H3["CUDA (NVIDIA GPUs)"]
    end
    
    H1 --> D1["Standard Deployment"]
    H2 --> D2["M1/M2 Mac Deployment"]
    H3 --> D3["Docker with --with-cuda flag"]
    
    D1 --> P1["Performance varies by CPU"]
    D2 --> P2["Optimized for Apple Silicon"]
    D3 --> P3["Significant speed improvement for inference"]
```

- **CPU-only mode**: Available on all platforms, suitable for smaller models
- **Metal acceleration**: Optimized for M1/M2 Macs, enabled with the `run-mac.sh` script
- **CUDA acceleration**: Available for systems with NVIDIA GPUs using the `--with-cuda` flag

Sources: [README.md:117-121]()

## Deployment Flexibility

LlamaGPT offers multiple deployment options to accommodate various use cases and environments:

```mermaid
graph TD
    subgraph "Deployment Methods"
        M1["umbrelOS"]
        M2["M1/M2 Mac"]
        M3["Docker"]
        M4["Kubernetes"]
    end
    
    M1 --> O1["One-click installation from App Store"]
    M2 --> O2["run-mac.sh script with Metal support"]
    M3 --> O3["run.sh script with optional CUDA"]
    M4 --> O4["Kubernetes manifests in /deploy/kubernetes"]
    
    O3 --> C1["CPU-only: ./run.sh --model 7b"]
    O3 --> C2["NVIDIA GPU: ./run.sh --model 7b --with-cuda"]
```

### Deployment Commands

- **umbrelOS**: Install from the Umbrel App Store
- **M1/M2 Mac**: `./run-mac.sh --model 7b` (replace `7b` with desired model)
- **Docker (CPU)**: `./run.sh --model 7b`
- **Docker (CUDA)**: `./run.sh --model 7b --with-cuda`
- **Kubernetes**: `kubectl apply -k deploy/kubernetes/. -n llama`

Sources: [README.md:69-164]()

## Model Management

LlamaGPT intelligently manages model loading and utilization:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Docker Container" as Docker
    participant "LlamaGPT API" as API
    participant "Models Storage" as Storage
    participant "llama.cpp" as llama
    
    User->>Docker: Start with model parameter
    Docker->>API: Initialize API service
    API->>Storage: Check for model
    alt Model not found
        API->>Storage: Download model
        Storage-->>API: Model downloaded
    end
    API->>llama: Load model into memory
    llama-->>API: Model loaded
    API-->>Docker: API ready
    Docker-->>User: Service available
```

### Model Management Features

- **Automatic downloads**: Models are downloaded automatically if not present
- **Persistent storage**: Models stored in `/models` directory persist across container restarts
- **Memory-efficient loading**: Models loaded efficiently to minimize memory usage
- **Model switching**: Support for different model sizes via command-line arguments

Sources: [README.md:130-142]()

## Privacy and Security

Privacy and security are core design principles of LlamaGPT:

- **100% offline operation**: After model download, no internet connection required
- **No data collection**: No usage data or conversations are collected or transmitted
- **Self-hosted infrastructure**: User has complete control over all data and processing
- **Local processing**: All inference happens on the user's device

Sources: [README.md:7-11]()

## Current Limitations

While LlamaGPT offers significant capabilities, it currently has some limitations:

- **Custom model loading**: Currently limited to the pre-configured models
- **Dynamic model switching**: Cannot switch between models without restarting
- **Multi-user support**: Primarily designed for single-user usage
- **Authentication**: No built-in authentication mechanisms

The project roadmap addresses some of these limitations, with planned features including:
- Ability to load custom models
- Support for switching between models without restarting

Sources: [README.md:222-232]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [run-mac.sh](run-mac.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



This page documents the language models that LlamaGPT officially supports, including their specifications, formats, memory requirements, and performance characteristics. For information about how models are managed and loaded, see [Model Management](#3.3).

## Model Overview

LlamaGPT supports several large language models (LLMs) based on Meta's Llama 2 and Code Llama architectures. The system uses quantized versions of these models to reduce their memory footprint while maintaining most of their performance.

```mermaid
graph TD
    subgraph "Supported Models"
        subgraph "Llama 2 Chat Models (GGML format)"
            L2_7B["Nous Hermes Llama 2 7B Chat"]
            L2_13B["Nous Hermes Llama 2 13B Chat"]
            L2_70B["Nous Hermes Llama 2 70B Chat"]
        end
        
        subgraph "Code Llama Models (GGUF format)"
            CL_7B["Code Llama 7B Chat"]
            CL_13B["Code Llama 13B Chat"]
            CL_34B["Phind Code Llama 34B Chat"]
        end
    end
    
    ModelID["OpenAIModelID Enum"] --> L2_7B
    ModelID --> L2_13B
    ModelID --> L2_70B
    ModelID --> CL_7B
    ModelID --> CL_13B
    ModelID --> CL_34B
    
    L2_7B --> GGML["GGML Format (older)"]
    L2_13B --> GGML
    L2_70B --> GGML
    
    CL_7B --> GGUF["GGUF Format (newer)"]
    CL_13B --> GGUF
    CL_34B --> GGUF
```

Sources: [README.md:55-66](), [ui/types/openai.ts:10-32]()

## Model Specifications

LlamaGPT supports models in two different formats:

1. **GGML (older)**: Used for the Llama 2 models
2. **GGUF (newer)**: Used for the Code Llama models

Each model has specific size and memory requirements:

| Model | Size | Format | Quantization | Download Size | Memory Required |
|-------|------|--------|--------------|---------------|-----------------|
| Nous Hermes Llama 2 7B Chat | 7B | GGML | q4_0 | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 13B Chat | 13B | GGML | q4_0 | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 70B Chat | 70B | GGML | q4_0 | 38.87GB | 41.37GB |
| Code Llama 7B Chat | 7B | GGUF | Q4_K_M | 4.24GB | 6.74GB |
| Code Llama 13B Chat | 13B | GGUF | Q4_K_M | 8.06GB | 10.56GB |
| Phind Code Llama 34B Chat | 34B | GGUF | Q4_K_M | 20.22GB | 22.72GB |

Sources: [README.md:59-66]()

## Model File Structure

LlamaGPT organizes models in the `/models` directory. The system expects specific filenames for each model:

```mermaid
graph TD
    subgraph "/models Directory"
        GGML_7B["/models/llama-2-7b-chat.bin"]
        GGML_13B["/models/llama-2-13b-chat.bin"]
        GGML_70B["/models/llama-2-70b-chat.bin"]
        GGUF_7B["/models/code-llama-7b-chat.gguf"]
        GGUF_13B["/models/code-llama-13b-chat.gguf"]
        GGUF_34B["/models/code-llama-34b-chat.gguf"]
    end
    
    API["LlamaGPT API"] --> GGML_7B
    API --> GGML_13B
    API --> GGML_70B
    API --> GGUF_7B
    API --> GGUF_13B
    API --> GGUF_34B
    
    ModelEnv["MODEL Environment Variable"] --> API
```

Sources: [ui/types/openai.ts:16-30](), [run-mac.sh:138-176](), [.gitignore:2-3]()

## Model Selection and Configuration

When running LlamaGPT, users specify which model to use. Different model sizes require different hardware capabilities:

```mermaid
flowchart LR
    subgraph "User Selects Model"
        MAC["run-mac.sh --model"]
        DOCKER["run.sh --model"]
    end
    
    subgraph "Model Options"
        OPT_7B["7b"]
        OPT_13B["13b"]
        OPT_70B["70b"]
        OPT_CODE_7B["code-7b"]
        OPT_CODE_13B["code-13b"]
        OPT_CODE_34B["code-34b"]
    end
    
    subgraph "Configuration Parameters"
        CTX["Context Window (n_ctx)"]
        BATCH["Batch Size (n_batch)"]
        GPU["GPU Layers (n_gpu_layers)"]
        GQA["Grouping Factor (N_GQA)"]
    end
    
    MAC --> OPT_7B & OPT_13B & OPT_70B & OPT_CODE_7B & OPT_CODE_13B & OPT_CODE_34B
    DOCKER --> OPT_7B & OPT_13B & OPT_70B & OPT_CODE_7B & OPT_CODE_13B & OPT_CODE_34B
    
    OPT_7B --> |"Sets"| CTX
    OPT_7B --> |"Sets"| BATCH
    OPT_7B --> |"Sets"| GPU
    OPT_7B --> |"Sets"| GQA
    
    OPT_70B & OPT_CODE_34B --> |"N_GQA=8"| GQA
    OPT_7B & OPT_13B & OPT_CODE_7B & OPT_CODE_13B --> |"N_GQA=1"| GQA
    
    OPT_CODE_7B & OPT_CODE_13B & OPT_CODE_34B --> |"n_ctx=8192"| CTX
    OPT_7B & OPT_13B & OPT_70B --> |"n_ctx=4096"| CTX
```

Sources: [run-mac.sh:102-182](), [README.md:87-115]()

## Model Integration with the Codebase

The models are integrated with the codebase through the `OpenAIModelID` enum in the UI component:

```mermaid
graph TD
    subgraph "Frontend UI Component"
        OpenAIModelIDEnum["OpenAIModelID Enum"]
        OpenAIModelsRecord["OpenAIModels Record"]
        FallbackModel["fallbackModelID"]
    end
    
    subgraph "Model Path Definitions"
        GGML_PATHS["GGML Model Paths"]
        GGUF_PATHS["GGUF Model Paths"]
        MAC_PATHS["Mac-specific Paths"]
    end
    
    subgraph "Docker Environment"
        DockerEnv["Environment Variables"]
        ModelVol["/models Volume"]
    end
    
    OpenAIModelIDEnum --> GGML_PATHS
    OpenAIModelIDEnum --> GGUF_PATHS
    OpenAIModelIDEnum --> MAC_PATHS
    
    OpenAIModelsRecord --> ModelMetadata["Model Metadata:
    - name
    - maxLength
    - tokenLimit"]
    
    FallbackModel --> OpenAIModelIDEnum
    
    DockerEnv --> |"DEFAULT_MODEL"| OpenAIModelIDEnum
    ModelVol --> |"Stores"| GGML_PATHS
    ModelVol --> |"Stores"| GGUF_PATHS
```

Sources: [ui/types/openai.ts:3-133](), [docker-compose-mac.yml:14-15](), [docker-compose-gguf.yml:14-15]()

## Model Performance Benchmarks

LlamaGPT models perform differently based on the hardware they run on. Here are the benchmarks for various models:

### Llama 2 Models Performance

| Model | Device | Generation Speed |
|-------|--------|------------------|
| **7B Chat (GGML q4_0)** | M1 Max MacBook Pro (64GB RAM) | 54 tokens/sec |
| **7B Chat (GGML q4_0)** | GCP c2-standard-16 vCPU (64 GB RAM) | 16.7 tokens/sec |
| **7B Chat (GGML q4_0)** | Ryzen 5700G 4.4GHz 4c (16 GB RAM) | 11.50 tokens/sec |
| **7B Chat (GGML q4_0)** | GCP c2-standard-4 vCPU (16 GB RAM) | 4.3 tokens/sec |
| **7B Chat (GGML q4_0)** | Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| **7B Chat (GGML q4_0)** | Raspberry Pi 4 (8GB RAM) | 0.9 tokens/sec |
| **13B Chat (GGML q4_0)** | M1 Max MacBook Pro (64GB RAM) | 20 tokens/sec |
| **13B Chat (GGML q4_0)** | GCP c2-standard-16 vCPU (64 GB RAM) | 8.6 tokens/sec |
| **13B Chat (GGML q4_0)** | GCP c2-standard-4 vCPU (16 GB RAM) | 2.2 tokens/sec |
| **13B Chat (GGML q4_0)** | Umbrel Home (16GB RAM) | 1.5 tokens/sec |
| **70B Chat (GGML q4_0)** | M1 Max MacBook Pro (64GB RAM) | 4.8 tokens/sec |
| **70B Chat (GGML q4_0)** | GCP e2-standard-16 vCPU (64 GB RAM) | 1.75 tokens/sec |
| **70B Chat (GGML q4_0)** | GCP c2-standard-16 vCPU (64 GB RAM) | 1.62 tokens/sec |

### Code Llama Models Performance

| Model | Device | Generation Speed |
|-------|--------|------------------|
| **Code Llama 7B (GGUF Q4_K_M)** | M1 Max MacBook Pro (64GB RAM) | 41 tokens/sec |
| **Code Llama 13B (GGUF Q4_K_M)** | M1 Max MacBook Pro (64GB RAM) | 25 tokens/sec |
| **Phind Code Llama 34B (GGUF Q4_K_M)** | M1 Max MacBook Pro (64GB RAM) | 10.26 tokens/sec |

Sources: [README.md:176-221]()

## Model Download Process

When a user runs LlamaGPT, the system checks if the requested model exists in the `/models` directory. If not, it automatically downloads the model from its source URL:

```mermaid
sequenceDiagram
    participant User
    participant Script as "run.sh/run-mac.sh"
    participant ModelDir as "/models Directory"
    participant HuggingFace as "Hugging Face Repository"
    
    User->>Script: Execute with "--model" flag
    Script->>ModelDir: Check if model exists
    
    alt Model doesn't exist
        Script->>HuggingFace: Request model download
        HuggingFace-->>Script: Download model file
        Script->>ModelDir: Save model file
    else Model exists
        ModelDir-->>Script: Model already available
    end
    
    Script->>User: Start LlamaGPT with selected model
```

Sources: [run-mac.sh:204-214](), [README.md:130-142]()

## System Prompts

Different model types have different default system prompts configured:

| Model Type | Default System Prompt |
|------------|------------------------|
| Llama 2 Models | "You are a helpful and friendly AI assistant. Respond very concisely." |
| Code Llama Models | "You are a helpful coding assistant. Use markdown when responding with code." |

Sources: [run-mac.sh:159-176](), [docker-compose-mac.yml:15](), [docker-compose-gguf.yml:35]()

## Hardware Requirements and Considerations

The memory requirements increase significantly with larger models:

1. **Small models (7B)**: 
   - Minimum 8GB RAM
   - Run reasonably well on most hardware (0.9-54 tokens/sec)

2. **Medium models (13B)**:
   - Minimum 16GB RAM
   - Need better hardware for responsive experience

3. **Large models (34B, 70B)**:
   - Minimum 32GB RAM
   - Require powerful hardware with substantial RAM
   - For 70B models, 64GB RAM is recommended

GPU acceleration via CUDA significantly improves performance for systems with NVIDIA GPUs.

Sources: [README.md:59-66](), [README.md:117-121]()

## Future Model Support

The LlamaGPT roadmap includes plans to:

1. Add ability to load custom models
2. Allow users to switch between models

These features are under development and not yet available.

Sources: [README.md:230-232]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cuda/ggml.Dockerfile](cuda/ggml.Dockerfile)
- [cuda/gguf.Dockerfile](cuda/gguf.Dockerfile)
- [cuda/run.sh](cuda/run.sh)
- [docker-compose-cuda-ggml.yml](docker-compose-cuda-ggml.yml)
- [docker-compose-cuda-gguf.yml](docker-compose-cuda-gguf.yml)
- [run.sh](run.sh)

</details>



This document provides comprehensive instructions for installing and deploying LlamaGPT, a self-hosted, offline chatbot powered by Llama 2. LlamaGPT offers multiple deployment options to suit various environments and hardware capabilities. For information about using the system after deployment, see [Usage Guide](#5).

## Overview of Deployment Options

LlamaGPT can be deployed through four primary methods, each tailored to specific environments and use cases:

```mermaid
flowchart LR
    LlamaGPT["LlamaGPT System"] --> UmbrelOS["umbrelOS"]
    LlamaGPT --> Mac["M1/M2 Mac"]
    LlamaGPT --> Docker["Docker"]
    LlamaGPT --> K8s["Kubernetes"]
    
    UmbrelOS --> AppStore["Umbrel App Store"]
    Mac --> MacScript["run-mac.sh"]
    Docker --> DockerScript["run.sh"]
    Docker --> CUDA{"CUDA Support"}
    CUDA -->|"Yes"| GPU["NVIDIA GPU"]
    CUDA -->|"No"| CPU["CPU-only"]
    K8s --> K8sManifests["/deploy/kubernetes"]
```

Sources: [README.md:38-46]()

## System Requirements

Hardware requirements for running LlamaGPT depend on the model size you choose:

| Model | Model Size | Download Size | Memory Required |
|-------|------------|---------------|----------------|
| Nous Hermes Llama 2 7B Chat (GGML q4_0) | 7B | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 13B Chat (GGML q4_0) | 13B | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 70B Chat (GGML q4_0) | 70B | 38.87GB | 41.37GB |
| Code Llama 7B Chat (GGUF Q4_K_M) | 7B | 4.24GB | 6.74GB |
| Code Llama 13B Chat (GGUF Q4_K_M) | 13B | 8.06GB | 10.56GB |
| Phind Code Llama 34B Chat (GGUF Q4_K_M) | 34B | 20.22GB | 22.72GB |

Sources: [README.md:56-66]()

## Deployment Methods

### umbrelOS Deployment

For users with an umbrelOS home server, deployment is a one-click process:

1. Navigate to the Umbrel App Store at https://apps.umbrel.com/app/llama-gpt
2. Click on LlamaGPT to install it

Sources: [README.md:70-74]()

### M1/M2 Mac Deployment

For Apple Silicon Mac users:

1. Ensure Docker and Xcode are installed
2. Clone the repository:
   ```bash
   git clone https://github.com/getumbrel/llama-gpt.git
   cd llama-gpt
   ```
3. Run LlamaGPT with the following command:
   ```bash
   ./run-mac.sh --model 7b
   ```
4. Access LlamaGPT at http://localhost:3000

Available model options include: `7b`, `13b`, `70b`, `code-7b`, `code-13b`, or `code-34b`.

To stop LlamaGPT, press `Ctrl + C` in Terminal.

Sources: [README.md:76-98]()

### Docker Deployment

#### Standard Docker Deployment

For deployment on any x86 or arm64 system:

1. Ensure Docker is installed
2. Clone the repository:
   ```bash
   git clone https://github.com/getumbrel/llama-gpt.git
   cd llama-gpt
   ```
3. Run LlamaGPT:
   ```bash
   ./run.sh --model 7b
   ```
4. Access LlamaGPT at http://localhost:3000

Available model options include: `7b`, `13b`, `70b`, `code-7b`, `code-13b`, or `code-34b`.

To stop LlamaGPT, press `Ctrl + C` in Terminal.

Sources: [README.md:100-142](), [run.sh:1-107]()

#### CUDA-Enabled Docker Deployment

For systems with NVIDIA GPUs:

1. Ensure Docker and NVIDIA drivers are installed
2. Clone the repository as shown above
3. Run LlamaGPT with CUDA support:
   ```bash
   ./run.sh --model 7b --with-cuda
   ```
4. Access LlamaGPT at http://localhost:3000

The Docker deployment process is illustrated below:

```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["Clone Repository"]
    Clone --> CD["Navigate to Repository"]
    CD --> Model{"Choose Model"}
    Model -->|"7b"| B7["Llama 2 7B"]
    Model -->|"13b"| B13["Llama 2 13B"]
    Model -->|"70b"| B70["Llama 2 70B"]
    Model -->|"code-7b"| Code7["Code Llama 7B"]
    Model -->|"code-13b"| Code13["Code Llama 13B"]
    Model -->|"code-34b"| Code34["Code Llama 34B"]
    B7 --> GPU{"Use CUDA?"}
    B13 --> GPU
    B70 --> GPU
    Code7 --> GPU
    Code13 --> GPU
    Code34 --> GPU
    GPU -->|"Yes"| CUDA["Run with --with-cuda"]
    GPU -->|"No"| NoCUDA["Standard run"]
    CUDA --> RunCUDA["./run.sh --model <model> --with-cuda"]
    NoCUDA --> RunNoCUDA["./run.sh --model <model>"]
    RunCUDA --> Access["Access http://localhost:3000"]
    RunNoCUDA --> Access
```

Sources: [README.md:112-128](), [run.sh:1-107]()

### Kubernetes Deployment

For deployment on a Kubernetes cluster:

1. Ensure you have a running Kubernetes cluster and `kubectl` configured correctly
2. Clone the repository as shown above
3. Create a namespace:
   ```bash
   kubectl create ns llama
   ```
4. Apply the manifests:
   ```bash
   kubectl apply -k deploy/kubernetes/. -n llama
   ```
5. Expose the service using your preferred method

Sources: [README.md:146-164]()

## Deployment Architecture

### Docker Compose System Architecture

The `run.sh` script determines which Docker Compose configuration to use based on the model type (GGML or GGUF) and whether CUDA is enabled:

```mermaid
flowchart TD
    Start["run.sh"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> CheckModel{"Check Model Parameter"}
    CheckModel -->|"Not Provided"| Default["Default to 7b"]
    CheckModel -->|"Provided"| ValidateModel{"Validate Model"}
    Default --> SetVars["Set MODEL_NAME, MODEL_DOWNLOAD_URL, etc."]
    ValidateModel -->|"Valid"| SetVars
    ValidateModel -->|"Invalid"| Exit["Exit with Error"]
    SetVars --> CheckModelType["Determine model_type (ggml/gguf)"]
    CheckModelType --> CheckCUDA{"Check --with-cuda Flag"}
    CheckCUDA -->|"With CUDA"| CheckTypeCUDA{"Check model_type"}
    CheckCUDA -->|"Without CUDA"| CheckTypeNoCUDA{"Check model_type"}
    CheckTypeCUDA -->|"ggml"| ComposeGGMLCUDA["docker-compose-cuda-ggml.yml"]
    CheckTypeCUDA -->|"gguf"| ComposeGGUFCUDA["docker-compose-cuda-gguf.yml"]
    CheckTypeNoCUDA -->|"ggml"| ComposeGGML["docker-compose.yml"]
    CheckTypeNoCUDA -->|"gguf"| ComposeGGUF["docker-compose-gguf.yml"]
    ComposeGGMLCUDA --> RunCompose["Run Docker Compose"]
    ComposeGGUFCUDA --> RunCompose
    ComposeGGML --> RunCompose
    ComposeGGUF --> RunCompose
```

Sources: [run.sh:10-107]()

The Docker Compose environment creates two main services:

```mermaid
graph TD
    subgraph "Docker Compose Environment"
        ComposeFile["docker-compose file based on model type"]
        
        subgraph "API Service"
            API["API Container (llama-gpt-api)"]
            ModelVol["/models Volume"]
        end
        
        subgraph "UI Service"
            UI["UI Container (llama-gpt-ui)"]
        end
        
        ComposeFile --> API
        ComposeFile --> UI
        API --- ModelVol
    end
    
    User["User Browser"] -->|"HTTP/3000"| UI
    UI -->|"HTTP/8000"| API
    API -->|"Loads Model"| ModelVol
    
    ExternalApp["External Applications"] -->|"HTTP/3001 (OpenAI API)"| API
```

Sources: [docker-compose-cuda-ggml.yml:1-46](), [docker-compose-cuda-gguf.yml:1-46]()

For CUDA-enabled deployments, the API container connects to the GPU:

```mermaid
graph TD
    subgraph "CUDA-Enabled Deployment"
        API["API Container"] -->|"CUDA bindings"| GPU["NVIDIA GPU"]
        API -->|"Loads"| Models["Model Files"]
    end
```

Sources: [cuda/ggml.Dockerfile:1-28](), [cuda/gguf.Dockerfile:1-28]()

## Model Download and Initialization Process

When LlamaGPT starts for the first time, it automatically downloads and initializes the selected model:

```mermaid
sequenceDiagram
    participant User
    participant Script as run.sh
    participant Docker as Docker Compose
    participant API as API Container
    participant ModelDir as /models Directory
    
    User->>Script: Run with model parameter
    Script->>Docker: Start containers
    Docker->>API: Initialize API container
    API->>ModelDir: Check if model exists
    alt Model file does not exist
        API->>ModelDir: Download model (script in cuda/run.sh)
    end
    API->>API: Initialize llama.cpp
    API->>API: Start API server
    Docker->>User: System ready message
    User->>API: Access via browser
```

Sources: [cuda/run.sh:1-64]()

## Performance Considerations

Performance varies significantly based on hardware and model size:

| Model | Device | Generation Speed |
|-------|--------|-----------------|
| 7B GGML | M1 Max MacBook Pro (64GB RAM) | 54 tokens/sec |
| 7B GGML | GCP c2-standard-16 vCPU (64 GB RAM) | 16.7 tokens/sec |
| 7B GGML | Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| 13B GGML | M1 Max MacBook Pro (64GB RAM) | 20 tokens/sec |
| 13B GGML | GCP c2-standard-16 vCPU (64 GB RAM) | 8.6 tokens/sec |
| 70B GGML | M1 Max MacBook Pro (64GB RAM) | 4.8 tokens/sec |
| 7B GGUF | M1 Max MacBook Pro (64GB RAM) | 41 tokens/sec |
| 13B GGUF | M1 Max MacBook Pro (64GB RAM) | 25 tokens/sec |
| 34B GGUF | M1 Max MacBook Pro (64GB RAM) | 10.26 tokens/sec |

For specific hardware requirements, refer to the System Requirements section above.

Sources: [README.md:170-221]()

## Post-Deployment Verification

Once deployed, verify LlamaGPT is working correctly by:

1. Accessing the web UI at http://localhost:3000
2. Testing the OpenAI-compatible API at http://localhost:3001
   - API documentation is available at http://localhost:3001/docs

Note: On first run, model download may take time. You'll see output like:

```
llama-gpt-llama-gpt-ui-1 | [INFO wait] Host [llama-gpt-api:8000] not yet available...
```

After download completes and the server initializes, you'll see:

```
llama-gpt-ui_1 | ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

Sources: [README.md:130-142]()

For detailed information about the API service, see [API Service (llama-gpt-api)](#3.1). For UI service details, see [UI Service (llama-gpt-ui)](#3.2).

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cuda/ggml.Dockerfile](cuda/ggml.Dockerfile)
- [cuda/gguf.Dockerfile](cuda/gguf.Dockerfile)
- [cuda/run.sh](cuda/run.sh)
- [docker-compose-cuda-ggml.yml](docker-compose-cuda-ggml.yml)
- [docker-compose-cuda-gguf.yml](docker-compose-cuda-gguf.yml)
- [docker-compose.yml](docker-compose.yml)
- [run.sh](run.sh)

</details>



This document provides detailed instructions and technical information for deploying LlamaGPT using Docker. The Docker deployment method allows running LlamaGPT on any x86 or arm64 system with Docker installed. For other deployment options, see [Mac Deployment](#2.2) or [Kubernetes Deployment](#2.3).

## Deployment Architecture Overview

Docker deployment of LlamaGPT consists of two main containers orchestrated using Docker Compose, with optional CUDA support for systems with NVIDIA GPUs.

```mermaid
flowchart TD
    subgraph "Docker Compose Environment"
        direction TB
        
        subgraph "llama-gpt-api"
            direction TB
            API["API Container"]
            LlamaCPP["llama.cpp Python Bindings"]
            API --> LlamaCPP
            LlamaCPP --> Model["Language Model"]
        end
        
        subgraph "llama-gpt-ui"
            direction TB
            UI["UI Container"]
            NextJS["Next.js Web Application"]
            UI --> NextJS
        end
        
        ModelVolume["/models Volume"]
        APIVolume["/api Volume"]
        
        API --- ModelVolume
        API --- APIVolume
        UI --> |"http://llama-gpt-api:8000"| API
    end
    
    Browser["User Browser"] -->|"http://localhost:3000"| UI
    External["External Applications"] -->|"http://localhost:3001\nOpenAI-compatible API"| API
```

Sources: [docker-compose.yml:1-38](), [docker-compose-cuda-ggml.yml:1-47](), [docker-compose-cuda-gguf.yml:1-47]()

## Deployment Options

LlamaGPT supports two main Docker deployment configurations:

1. **CPU-only deployment** - Uses standard Docker images without GPU acceleration
2. **CUDA-enabled deployment** - Uses specialized Docker images with NVIDIA GPU support

The deployment option is determined by the `--with-cuda` flag passed to the `run.sh` script.

### CPU vs CUDA Deployment Comparison

| Feature | CPU-only Deployment | CUDA-enabled Deployment |
|---------|--------------------|-----------------------|
| **Dockerfile** | Uses standard Docker images | Uses CUDA-specific images ([ggml.Dockerfile]() or [gguf.Dockerfile]()) |
| **Performance** | Lower inference speed | Significantly higher inference speed |
| **Hardware Requirements** | Works on any x86 or arm64 system | Requires NVIDIA GPU with CUDA support |
| **Docker Compose File** | `docker-compose.yml` or `docker-compose-gguf.yml` | `docker-compose-cuda-ggml.yml` or `docker-compose-cuda-gguf.yml` |
| **Additional Requirements** | None | NVIDIA Container Toolkit |

Sources: [run.sh:90-107](), [cuda/ggml.Dockerfile:1-28](), [cuda/gguf.Dockerfile:1-28]()

## Deployment Process

The deployment process involves using the provided `run.sh` script, which handles the configuration and startup of the Docker containers.

```mermaid
flowchart TD
    Start["Start Deployment"] --> CheckDocker["Check if Docker is installed"]
    CheckDocker --> |"Not installed"| ErrorDocker["Display Docker installation error"]
    CheckDocker --> |"Installed"| ParseArgs["Parse command line arguments"]
    
    ParseArgs --> CheckModel["Check model parameter"]
    CheckModel --> |"Not provided"| DefaultModel["Default to 7b model"]
    CheckModel --> |"Provided"| ValidateModel["Validate model parameter"]
    
    DefaultModel --> SetEnvVars["Set environment variables"]
    ValidateModel --> |"Valid"| SetEnvVars
    ValidateModel --> |"Invalid"| ErrorModel["Display model error and exit"]
    
    SetEnvVars --> CheckCuda["Check for --with-cuda flag"]
    CheckCuda --> |"With CUDA"| CheckModelType1["Check model type (GGML or GGUF)"]
    CheckCuda --> |"Without CUDA"| CheckModelType2["Check model type (GGML or GGUF)"]
    
    CheckModelType1 --> |"GGML"| RunCudaGGML["Run docker-compose-cuda-ggml.yml"]
    CheckModelType1 --> |"GGUF"| RunCudaGGUF["Run docker-compose-cuda-gguf.yml"]
    
    CheckModelType2 --> |"GGML"| RunGGML["Run docker-compose.yml"]
    CheckModelType2 --> |"GGUF"| RunGGUF["Run docker-compose-gguf.yml"]
    
    RunCudaGGML --> Download["Download model if needed"]
    RunCudaGGUF --> Download
    RunGGML --> Download
    RunGGUF --> Download
    
    Download --> StartUI["Start UI container"]
    Download --> StartAPI["Start API container"]
    
    StartUI --> Access["Access LlamaGPT at http://localhost:3000"]
    StartAPI --> Access
```

Sources: [run.sh:1-107]()

### Model Selection

The `run.sh` script supports the following model options:

| Model Parameter | Description | Size | Format | System Prompt |
|----------------|-------------|------|--------|---------------|
| `7b` | Nous Hermes Llama 2 7B Chat | 3.79GB | GGML q4_0 | Default assistant |
| `13b` | Nous Hermes Llama 2 13B Chat | 7.32GB | GGML q4_0 | Default assistant |
| `70b` | Nous Hermes Llama 2 70B Chat | 38.87GB | GGML q4_0 | Default assistant |
| `code-7b` | Code Llama 7B Chat | 4.24GB | GGUF Q4_K_M | Coding assistant |
| `code-13b` | Code Llama 13B Chat | 8.06GB | GGUF Q4_K_M | Coding assistant |
| `code-34b` | Phind Code Llama 34B Chat | 20.22GB | GGUF Q4_K_M | Coding assistant |

Sources: [run.sh:30-88](), [README.md:56-66]()

## Docker Compose Configuration

The Docker Compose configuration consists of two main services:

1. **llama-gpt-api**: Handles model loading and inference
2. **llama-gpt-ui**: Provides the web interface

```mermaid
flowchart LR
    subgraph "Docker Compose Network"
        direction TB
        
        subgraph "Service: llama-gpt-api"
            ModelVolume["/models Volume"]
            APIVolume["/api Volume"]
            API["API Container"]
            API --- ModelVolume
            API --- APIVolume
        end
        
        subgraph "Service: llama-gpt-ui"
            UI["UI Container"]
        end
        
        Port3000["Port 3000"]
        Port3001["Port 3001"]
        
        UI <--> Port3000
        API <--> Port3001
        UI -->|"Internal network\nhttp://llama-gpt-api:8000"| API
    end
    
    User["User"] <-->|"Web Browser"| Port3000
    ExternalApp["External Application"] <-->|"OpenAI-compatible API"| Port3001
```

Sources: [docker-compose.yml:1-38](), [docker-compose-cuda-ggml.yml:1-47](), [docker-compose-cuda-gguf.yml:1-47]()

### API Service Configuration

The `llama-gpt-api` service is configured with the following environment variables:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| `MODEL` | Path to the language model file | `/models/llama-2-7b-chat.bin` |
| `MODEL_DOWNLOAD_URL` | URL to download the model if not present | Model-specific URL |
| `N_GQA` | Grouped-Query Attention factor for model | Model-specific (1 or 8) |
| `USE_MLOCK` | Lock memory to prevent swapping | 1 (enabled) |

The service exposes port 3001 for the OpenAI-compatible API endpoint.

Sources: [docker-compose.yml:4-20](), [docker-compose-cuda-ggml.yml:4-29](), [docker-compose-cuda-gguf.yml:4-29]()

### UI Service Configuration

The `llama-gpt-ui` service is configured with the following environment variables:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| `OPENAI_API_KEY` | API key for OpenAI-compatible API | `sk-XXXXXXXXXXXXXXXXXXXX` (placeholder) |
| `OPENAI_API_HOST` | Host for the API service | `http://llama-gpt-api:8000` |
| `DEFAULT_MODEL` | Default model path | `/models/llama-2-7b-chat.bin` |
| `NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT` | Default system prompt | "You are a helpful and friendly AI assistant. Respond very concisely." |
| `WAIT_HOSTS` | Host to wait for before starting | `llama-gpt-api:8000` |
| `WAIT_TIMEOUT` | Timeout for waiting for API service | Model-specific (3600-21600) |

The service exposes port 3000 for the web UI.

Sources: [docker-compose.yml:22-37](), [docker-compose-cuda-ggml.yml:31-46](), [docker-compose-cuda-gguf.yml:31-46]()

## Volumes and Persistence

The Docker deployment uses two mounted volumes:

1. **`./models:/models`**: Stores downloaded language models
2. **`./api:/api`**: Contains API code and scripts

These volumes ensure that:
- Models are downloaded only once and persisted between container restarts
- API code is accessible to the container at runtime

Sources: [docker-compose.yml:8-10](), [docker-compose-cuda-ggml.yml:9-11](), [docker-compose-cuda-gguf.yml:9-11]()

## CUDA-Specific Configuration

When using the `--with-cuda` flag, the deployment uses specialized Docker images with CUDA support, defined in `cuda/ggml.Dockerfile` or `cuda/gguf.Dockerfile`. The key differences include:

1. Base image: Uses `nvidia/cuda:12.1.1-devel-ubuntu22.04` instead of standard image
2. CUDA configuration: Sets `CUDA_DOCKER_ARCH=all` and `LLAMA_CUBLAS=1`
3. GPU resource allocation: Uses Docker's GPU resource reservation feature

The CUDA-enabled deployment also uses a custom `run.sh` script inside the container that:
- Downloads the model if not already present
- Configures the number of GPU layers to offload (default: 10)
- Adjusts batch size based on available RAM
- Sets thread count based on available CPU cores

Sources: [cuda/ggml.Dockerfile:1-28](), [cuda/gguf.Dockerfile:1-28](), [cuda/run.sh:1-64](), [docker-compose-cuda-ggml.yml:23-29](), [docker-compose-cuda-gguf.yml:23-29]()

## Usage Example

To deploy LlamaGPT using Docker with the 7B model:

```bash
./run.sh --model 7b
```

To deploy with CUDA support for NVIDIA GPUs:

```bash
./run.sh --model 7b --with-cuda
```

After deployment, the web UI is accessible at http://localhost:3000, and the OpenAI-compatible API is available at http://localhost:3001.

Sources: [README.md:100-128](), [run.sh:1-107]()

## Performance Considerations

Performance varies significantly based on the model size and hardware capabilities:

| Model | CPU-only Performance | With CUDA (NVIDIA GPU) |
|-------|---------------------|------------------------|
| 7B    | 2-16 tokens/sec     | 30-60+ tokens/sec     |
| 13B   | 1-8 tokens/sec      | 15-30+ tokens/sec     |
| 70B   | 0.5-2 tokens/sec    | 5-15+ tokens/sec      |

These numbers are approximate and will vary based on specific hardware configurations.

Sources: [README.md:176-220]()

---

# Page: Mac Deployment

# Mac Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [run-mac.sh](run-mac.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



This document provides detailed instructions for deploying LlamaGPT on M1/M2 Mac devices. The Mac deployment process leverages Apple's Metal framework to accelerate model inference on Apple Silicon, offering a performant LLM experience specifically optimized for Mac hardware. For other deployment options, see [Docker Deployment](#2.1) or [Kubernetes Deployment](#2.3).

## Architecture Overview

Mac deployment uses a hybrid approach that differs from the standard Docker deployment. While the UI runs in a Docker container, the LLM inference runs natively on the host using Metal acceleration.

```mermaid
flowchart TD
    subgraph "MacOS Host"
        subgraph "Docker Container"
            UI["llama-gpt-ui-mac"]
        end
        LlamaCPP["llama-cpp-python server\n(Metal-accelerated)"]
        ModelFiles["Model Files\n(/models directory)"]
        
        UI -->|"HTTP req/resp\n(localhost:3001)"| LlamaCPP
        LlamaCPP -->|"Loads"| ModelFiles
    end
    
    User -->|"http://localhost:3000"| UI
    ExternalApps["External Applications"] -->|"OpenAI-compatible API\n(localhost:3001)"| LlamaCPP
```

Sources: [run-mac.sh:230-233](), [docker-compose-mac.yml:1-16]()

## Requirements

* M1 or M2 Mac (arm64 architecture)
* Docker Desktop installed
* Xcode installed (for compilation tools)
* Python 3
* Sufficient storage space for models (4-40GB depending on model size)

Sources: [run-mac.sh:42-67](), [README.md:78-78]()

## Deployment Process

The deployment process is managed through the `run-mac.sh` script, which handles environment setup, model downloading, and service startup.

```mermaid
sequenceDiagram
    participant User
    participant Script as "run-mac.sh"
    participant Conda as "Conda Environment"
    participant Model as "Model Repository"
    participant Docker as "Docker"
    participant LlamaCPP as "llama-cpp-python"
    
    User->>Script: ./run-mac.sh --model [model_size]
    Script->>Script: Check system requirements
    Script->>Conda: Create/activate llama-gpt environment
    Script->>Script: Configure based on model size
    
    alt Model not downloaded
        Script->>Model: Download model file
        Model-->>Script: Model file
    end
    
    par Start UI container
        Script->>Docker: Start UI container
        Docker-->>Script: UI running on port 3000
    and Start inference server
        Script->>LlamaCPP: Start llama-cpp server with Metal
        LlamaCPP-->>Script: API running on port 3001
    end
    
    User->>User: Access LlamaGPT at localhost:3000
```

Sources: [run-mac.sh:1-254](), [README.md:87-93]()

## Installation Steps

1. **Ensure prerequisites are installed**
   ```bash
   # Docker and Xcode must be installed before proceeding
   ```

2. **Clone the repository**
   ```bash
   git clone https://github.com/getumbrel/llama-gpt.git
   cd llama-gpt
   ```

3. **Run the deployment script**
   ```bash
   ./run-mac.sh --model 7b
   ```
   
4. **Access the UI**
   - Open a browser and navigate to http://localhost:3000

5. **Stop LlamaGPT**
   - Press `Ctrl+C` in the terminal where you ran the script

Sources: [README.md:80-98]()

## Model Selection

The `--model` parameter allows you to specify which model to deploy. If omitted, it defaults to `7b`.

| Parameter | Model | Description | Download Size | Memory Required |
|-----------|-------|-------------|---------------|-----------------|
| `7b` | Nous Hermes Llama 2 7B Chat | General-purpose chat model | 3.79GB | 6.29GB |
| `13b` | Nous Hermes Llama 2 13B Chat | Enhanced chat model | 7.32GB | 9.82GB |
| `70b` | Nous Hermes Llama 2 70B Chat | Most capable chat model | 38.87GB | 41.37GB |
| `code-7b` | Code Llama 7B Chat | Code-specialized model | 4.24GB | 6.74GB |
| `code-13b` | Code Llama 13B Chat | Enhanced code model | 8.06GB | 10.56GB |
| `code-34b` | Phind Code Llama 34B Chat | Most capable code model | 20.22GB | 22.72GB |

Sources: [run-mac.sh:135-182](), [README.md:55-66]()

## Technical Implementation

### run-mac.sh Script

The `run-mac.sh` script is the core component that orchestrates the Mac deployment. It performs several functions:

1. **Environment validation**
   - Verifies macOS and arm64 architecture
   - Checks for required dependencies (Docker, Python, Xcode)

2. **Conda environment management**
   - Creates and activates a dedicated `llama-gpt` environment
   - Installs appropriate version of `llama-cpp-python` with Metal support

3. **Model management**
   - Determines model paths and download URLs based on selection
   - Downloads models if not already present

4. **Configuration**
   - Sets appropriate parameters based on model size:
     - Context window size
     - Batch size
     - GPU layers
     - Grouping factor (N_GQA)

5. **Service startup**
   - Launches the UI container via docker-compose
   - Starts the native llama-cpp-python server with Metal acceleration

Sources: [run-mac.sh:1-254]()

### Metal Acceleration Configuration

The Mac deployment uses different configurations based on the model size to optimize Metal acceleration:

```mermaid
flowchart TD
    Start["Start run-mac.sh"] --> ModelSelect{"Select Model"}
    
    ModelSelect -->|"7b"| Config7B["Configure 7B Model\n- n_gpu_layers=1\n- n_ctx=4096\n- N_GQA=1"]
    ModelSelect -->|"13b"| Config13B["Configure 13B Model\n- n_gpu_layers=2\n- n_ctx=4096\n- N_GQA=1"]
    ModelSelect -->|"70b"| Config70B["Configure 70B Model\n- n_gpu_layers=3\n- n_ctx=4096\n- N_GQA=8"]
    ModelSelect -->|"code-7b"| ConfigCode7B["Configure Code 7B Model\n- n_gpu_layers=1\n- n_ctx=8192\n- N_GQA=1"]
    ModelSelect -->|"code-13b"| ConfigCode13B["Configure Code 13B Model\n- n_gpu_layers=2\n- n_ctx=8192\n- N_GQA=1"]
    ModelSelect -->|"code-34b"| ConfigCode34B["Configure Code 34B Model\n- n_gpu_layers=3\n- n_ctx=8192\n- N_GQA=8"]
    
    Config7B --> InstallLLAMA["Install llama-cpp-python\nwith Metal support"]
    Config13B --> InstallLLAMA
    Config70B --> InstallLLAMA
    ConfigCode7B --> InstallLLAMA
    ConfigCode13B --> InstallLLAMA
    ConfigCode34B --> InstallLLAMA
    
    InstallLLAMA --> StartServices["Start Services"]
```

Sources: [run-mac.sh:118-182]()

### Docker Integration

The Mac deployment uses a special Docker Compose configuration that only manages the UI component:

1. **docker-compose-mac.yml**
   - Builds the UI container using `no-wait.Dockerfile`
   - Maps port 3000 for web access
   - Configures environment variables:
     - OPENAI_API_HOST points to host.docker.internal:3001
     - DEFAULT_MODEL is passed from the shell environment
     - DEFAULT_SYSTEM_PROMPT is configurable

2. **no-wait.Dockerfile**
   - Modified to start immediately without waiting for the API
   - This differs from standard deployment where both services run in containers

Sources: [docker-compose-mac.yml:1-16](), [ui/no-wait.Dockerfile:1-30]()

### Model File Management

The script manages model files in the `./models` directory:

1. For Llama 2 chat models:
   - 7B: `./models/llama-2-7b-chat.bin` (GGML format)
   - 13B: `./models/llama-2-13b-chat.bin` (GGML format)
   - 70B: `./models/llama-2-70b-chat.bin` (GGML format)

2. For Code Llama models:
   - 7B: `./models/code-llama-7b-chat.gguf` (GGUF format)
   - 13B: `./models/code-llama-13b-chat.gguf` (GGUF format)
   - 34B: `./models/code-llama-34b-chat.gguf` (GGUF format)

Different formats require different versions of llama-cpp-python:
- GGML format uses version 0.1.78
- GGUF format uses version 0.1.80

Sources: [run-mac.sh:135-182](), [run-mac.sh:184-200](), [.gitignore:1-4]()

## Performance Considerations

Performance on M1/M2 Macs varies significantly based on the model size and specific hardware:

| Model | MacBook Pro M1 Max (64GB) Performance |
|-------|---------------------------------------|
| Llama 2 7B | 54 tokens/sec |
| Llama 2 13B | 20 tokens/sec |
| Llama 2 70B | 4.8 tokens/sec |
| Code Llama 7B | 41 tokens/sec |
| Code Llama 13B | 25 tokens/sec |
| Code Llama 34B | 10.26 tokens/sec |

Key performance factors:
- Metal acceleration is crucial and enabled by default
- Larger models require more RAM and have slower generation speeds
- Adjust `n_gpu_layers` if you experience memory issues
- Code Llama models use a larger context window (8192 vs 4096)

Sources: [README.md:176-221](), [run-mac.sh:118-129]()

## Troubleshooting

Common issues and solutions:

1. **Insufficient memory errors**
   - Try a smaller model (7B instead of 13B/70B)
   - Reduce the number of GPU layers to keep more of the model in CPU memory

2. **Model download failures**
   - The script will attempt to download with TLS 1.2 if initial download fails
   - Check your internet connection and try again

3. **Conda environment issues**
   - The script will attempt to create/configure the conda environment
   - If issues persist, try manually creating and activating the environment

4. **UI accessibility issues**
   - Ensure Docker is running and the UI container started successfully
   - Check that port 3000 is not in use by another application

Sources: [run-mac.sh:203-214](), [run-mac.sh:16-38]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides instructions for deploying LlamaGPT on a Kubernetes cluster. For other deployment options, see [Docker Deployment](#2.1) or [Mac Deployment](#2.2).

## Prerequisites

Before deploying LlamaGPT on Kubernetes, you need:

- A running Kubernetes cluster
- `kubectl` configured to interact with your cluster
- Sufficient cluster resources to run LlamaGPT (see resource requirements below)

Sources: [README.md:148-149]()

## Architecture Overview

When deployed on Kubernetes, LlamaGPT consists of two main components: the API service and the UI service, both running in separate pods within a dedicated namespace.

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "llama Namespace"
            UISVC["UI Service\n(llama-gpt-ui)"]
            APISVC["API Service\n(llama-gpt-api)"]
            OPENAISVC["OpenAI-compatible API\n(port 3001)"]
            MODVOL["Models Volume\n(PersistentVolume)"]
            APIVOL["API Data Volume\n(PersistentVolume)"]
            
            UISVC --> APISVC
            APISVC --> MODVOL
            APISVC --> APIVOL
            APISVC --- OPENAISVC
        end
    end
    
    Client["Client\nBrowser"] --> UISVC
    ExternalApp["External\nApplications"] --> OPENAISVC
```

Sources: [README.md:144-166]()

## Resource Requirements

Resource requirements vary significantly based on the model size:

| Model | Memory Required | Model Download Size |
|-------|----------------|---------------------|
| 7B    | 6.29GB         | 3.79GB              |
| 13B   | 9.82GB         | 7.32GB              |
| 70B   | 41.37GB        | 38.87GB             |
| Code 7B | 6.74GB       | 4.24GB              |
| Code 13B | 10.56GB     | 8.06GB              |
| Code 34B | 22.72GB     | 20.22GB             |

Sources: [README.md:57-66]()

## Kubernetes Resources

The following diagram shows the relationships between the various Kubernetes resources used in the LlamaGPT deployment:

```mermaid
graph TD
    subgraph "deploy/kubernetes/"
        Kustomization["kustomization.yaml"]
        UIDEPLOY["ui-deployment.yaml"]
        UISVC["ui-service.yaml"]
        APIDEPLOY["api-deployment.yaml"]
        APISVC["api-service.yaml"]
        OPENAISVC["openai-api-service.yaml"]
        PV["persistent-volumes.yaml"]
        
        Kustomization --> UIDEPLOY
        Kustomization --> UISVC
        Kustomization --> APIDEPLOY
        Kustomization --> APISVC
        Kustomization --> OPENAISVC
        Kustomization --> PV
        
        APIDEPLOY --> ModelMount["volumeMounts:\n- models\n- api-data"]
        PV --> ModelPV["PV: models"]
        PV --> ApiPV["PV: api-data"]
        ModelMount --> ModelPV
        ModelMount --> ApiPV
    end
```

Sources: [README.md:158-162]()

## Deployment Process

Follow these steps to deploy LlamaGPT on your Kubernetes cluster:

1. Clone the repository:
   ```bash
   git clone https://github.com/getumbrel/llama-gpt.git
   cd llama-gpt
   ```

2. Create a dedicated namespace for LlamaGPT:
   ```bash
   kubectl create ns llama
   ```

3. Apply the Kubernetes manifests:
   ```bash
   kubectl apply -k deploy/kubernetes/. -n llama
   ```

4. Wait for all pods to be in the `Running` state:
   ```bash
   kubectl get pods -n llama
   ```

Sources: [README.md:150-162]()

## Service Exposure

After deployment, you need to expose the services to access LlamaGPT. The README does not specify the exact method, stating:

```
Expose your service however you would normally do that.
```

You have several options:

### Option 1: Port Forwarding

For quick testing:

```bash
# Forward UI service to local port 3000
kubectl port-forward -n llama svc/llama-gpt-ui 3000:3000

# Forward OpenAI API service to local port 3001 (optional)
kubectl port-forward -n llama svc/llama-gpt-api 3001:3001
```

### Option 2: Service Type LoadBalancer

```bash
kubectl patch svc llama-gpt-ui -n llama -p '{"spec": {"type": "LoadBalancer"}}'
kubectl patch svc llama-gpt-api -n llama -p '{"spec": {"type": "LoadBalancer"}}'
```

### Option 3: Ingress Controller

Create an Ingress resource to expose the services through your cluster's Ingress controller.

Sources: [README.md:164]()

## First Run Behavior

On the first run, LlamaGPT will automatically download the required model files. This process can take some time depending on your internet connection and the model size.

You can monitor the progress by checking the logs of the API pod:

```bash
kubectl logs -n llama -f $(kubectl get pods -n llama -l app=llama-gpt-api -o jsonpath='{.items[0].metadata.name}')
```

Sources: [README.md:130-142]()

## OpenAI-compatible API

LlamaGPT provides an OpenAI-compatible API that external applications can use. This API is exposed at port 3001 and includes Swagger documentation at the `/docs` endpoint.

```mermaid
sequenceDiagram
    participant EA as "External Application"
    participant API as "OpenAI-compatible API (port 3001)"
    participant Engine as "llama.cpp Engine"
    participant Model as "Language Model"
    
    EA->>API: HTTP Request to /v1/chat/completions
    API->>Engine: Process prompt
    Engine->>Model: Generate tokens
    Model-->>Engine: Return tokens
    Engine-->>API: Stream response
    API-->>EA: HTTP Response
```

Sources: [README.md:166-169]()

## Troubleshooting

### Common Issues

1. **Pods stuck in Pending state**: Usually indicates insufficient resources. Check events with:
   ```bash
   kubectl describe pod -n llama <pod-name>
   ```

2. **Model download failures**: Check API pod logs:
   ```bash
   kubectl logs -n llama -f <api-pod-name>
   ```

3. **API pod crashes**: Likely due to memory constraints. Increase memory allocation or choose a smaller model.

### Logs

To view logs from the UI or API pods:

```bash
# UI logs
kubectl logs -n llama -f $(kubectl get pods -n llama -l app=llama-gpt-ui -o jsonpath='{.items[0].metadata.name}')

# API logs
kubectl logs -n llama -f $(kubectl get pods -n llama -l app=llama-gpt-api -o jsonpath='{.items[0].metadata.name}')
```

## Cleanup

To remove LlamaGPT from your Kubernetes cluster:

```bash
kubectl delete namespace llama
```

This will delete all resources associated with LlamaGPT.

Sources: [README.md:150-166]()

---

# Page: System Components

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

# Page: API Service (llama-gpt-api)

# API Service (llama-gpt-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/on-push.yml](.github/workflows/on-push.yml)
- [LICENSE.md](LICENSE.md)
- [api/run.sh](api/run.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



## Introduction

The API Service (llama-gpt-api) is the core backend component of the LlamaGPT system. It provides the inference capabilities that power both the web-based user interface and an OpenAI-compatible API for external applications. This service handles model loading, token generation, and response streaming using the `llama.cpp` library via Python bindings.

For information about the UI component, see [UI Service (llama-gpt-ui)](#3.2).

## Architecture Overview

The API service is built on top of the `llama-cpp-python` library, which provides Python bindings for the highly-optimized C++ implementation of LLaMA inference (`llama.cpp`). This architecture allows for efficient model inference while providing a developer-friendly API layer.

```mermaid
flowchart TD
    subgraph "LlamaGPT API Service"
        Server["llama_cpp.server"]
        PythonBinding["llama-cpp-python bindings"]
        LlamaCPP["llama.cpp library"]
        ModelLoader["Model Loader"]
        ModelFiles["/models volume"]
    end

    UI["Web UI (port 3000)"] -->|"HTTP requests to\nport 3001"| Server
    ExternalApps["External Applications"] -->|"OpenAI-compatible API\nrequests to port 3001"| Server
    
    Server --> PythonBinding
    PythonBinding --> LlamaCPP
    LlamaCPP --> ModelLoader
    ModelLoader -->|"Loads model files"| ModelFiles

    classDef container stroke:#000,stroke-width:1px;
    class UI,ExternalApps,Server,PythonBinding,LlamaCPP,ModelLoader,ModelFiles container;
```

**Diagram 1: API Service Architecture**

Sources: [docker-compose.yml:4-20](), [api/run.sh:62-63]()

## Container Configuration

The API service is containerized using Docker with a specific configuration designed to optimize language model inference.

```mermaid
flowchart TD
    subgraph "Docker Container Configuration"
        Image["llama-cpp-python Image"]
        Volumes["Volumes:
        - /models
        - /api"]
        Ports["Port Mapping:
        3001:8000"]
        EnvVars["Environment Variables:
        - MODEL
        - MODEL_DOWNLOAD_URL
        - N_GQA
        - USE_MLOCK"]
        Capabilities["Capabilities:
        - IPC_LOCK"]
        Command["Command:
        /bin/sh /api/run.sh"]
    end

    Image --> Volumes
    Image --> Ports
    Image --> EnvVars
    Image --> Capabilities
    Image --> Command

    classDef container stroke:#000,stroke-width:1px;
    class Image,Volumes,Ports,EnvVars,Capabilities,Command container;
```

**Diagram 2: Docker Container Configuration**

Sources: [docker-compose.yml:4-20]()

## Environment Variables

The API service is configured using several environment variables that control its behavior:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `MODEL` | Path to the language model file | `/models/llama-2-7b-chat.bin` |
| `MODEL_DOWNLOAD_URL` | URL to download the model if not found | URL to Nous-Hermes-Llama-2-7B model |
| `N_GQA` | Group-query attention parameter | 1 |
| `USE_MLOCK` | Memory locking to prevent swapping | 1 (enabled) |

Sources: [docker-compose.yml:13-17]()

## Server Runtime Configuration

The server is configured with runtime parameters that affect performance and resource utilization:

| Parameter | Description | Value Determination |
|-----------|-------------|---------------------|
| `n_ctx` | Context window size | 4096 (fixed) |
| `n_threads` | Number of CPU threads to use | Automatically detected from system |
| `n_gpu_layers` | Number of layers to offload to GPU | 0 (CPU-only by default) |
| `n_batch` | Batch size for token generation | 2096 for systems with ≥8GB RAM, 1024 for <8GB RAM |

Sources: [api/run.sh:39-62]()

## API Service Workflow

The API service follows a specific workflow from startup to serving inference requests:

```mermaid
sequenceDiagram
    participant Container as "Docker Container"
    participant RunScript as "run.sh Script"
    participant LlamaCPP as "llama-cpp-python Server"
    participant ModelStorage as "/models Volume"
    participant Client as "Client (UI or External App)"
    
    Container->>RunScript: Execute on startup
    RunScript->>ModelStorage: Check if model exists
    
    alt Model doesn't exist
        RunScript->>ModelStorage: Download model from MODEL_DOWNLOAD_URL
    end
    
    RunScript->>RunScript: Configure parameters (n_threads, n_ctx, n_batch)
    RunScript->>LlamaCPP: Start server with configured parameters
    LlamaCPP->>ModelStorage: Load model into memory
    
    Note over LlamaCPP: Server running on port 8000 (mapped to 3001)
    
    Client->>LlamaCPP: Send inference request
    LlamaCPP->>LlamaCPP: Process request through llama.cpp
    LlamaCPP-->>Client: Stream generated tokens back to client
```

**Diagram 3: API Service Workflow**

Sources: [api/run.sh:1-63]()

## Model Management

The API service includes functionality to automatically download language models if they're not present in the `/models` volume. This process is handled by the `run.sh` script which:

1. Checks if the specified model file exists
2. If not, downloads it from the URL specified in `MODEL_DOWNLOAD_URL`
3. Falls back to a more compatible TLS version if the initial download fails

This feature ensures that users can get started with LlamaGPT without manually downloading large model files.

Sources: [api/run.sh:17-34]()

## OpenAI-Compatible API

The API service exposes an OpenAI-compatible API, allowing applications designed to work with the OpenAI API to use LlamaGPT with minimal modifications. This API is available at `http://localhost:3001` and includes endpoints that mimic OpenAI's API structure.

Key endpoints include:
- `/v1/chat/completions` - For chat-based completions
- `/v1/completions` - For text completions
- `/v1/models` - To list available models

This compatibility layer enables seamless integration with existing tools and libraries in the AI ecosystem.

Sources: [docker-compose.yml:11-12]()

## Integration with UI Service

The API service integrates with the UI service through HTTP requests:

```mermaid
flowchart LR
    subgraph "UI Service"
        UI["Next.js Frontend"]
        UIEnv["Environment Variables:
        - OPENAI_API_KEY
        - OPENAI_API_HOST
        - DEFAULT_MODEL
        - DEFAULT_SYSTEM_PROMPT"]
    end
    
    subgraph "API Service"
        Server["llama-cpp-python Server"]
        ModelHandler["Model Handler"]
        Inference["Inference Engine"]
    end
    
    UI -->|"HTTP Requests to\nhttp://llama-gpt-api:8000"| Server
    Server --> ModelHandler
    ModelHandler --> Inference
    
    UIEnv -->|"Configures"| UI

    classDef container stroke:#000,stroke-width:1px;
    class UI,UIEnv,Server,ModelHandler,Inference container;
```

**Diagram 4: Integration with UI Service**

Sources: [docker-compose.yml:22-37]()

## Performance Considerations

The API service's performance is influenced by several factors:

1. **Hardware Resources**: The service automatically adjusts its configuration based on available CPU threads and memory.

2. **Batch Size**: Configured based on available system memory:
   - 2096 for systems with ≥8GB RAM
   - 1024 for systems with <8GB RAM

3. **Memory Management**: The service uses `USE_MLOCK=1` and the `IPC_LOCK` capability to prevent the model from being swapped to disk, which would severely impact performance.

4. **Model Size**: Different model sizes have different resource requirements:
   - Smaller models (7B parameters) can run on modest hardware
   - Larger models (13B, 34B, 70B parameters) require more powerful systems

5. **GPU Acceleration**: By default, the service runs in CPU-only mode (`n_gpu_layers=0`), but could be configured to use GPU acceleration for improved performance.

Sources: [api/run.sh:38-53](), [docker-compose.yml:16-19]()

## Deployment and Building

The API service is built and deployed as a Docker image through the CI/CD pipeline. The Docker image is built for multiple architectures (amd64, arm64) and published to GitHub Container Registry.

```mermaid
flowchart TD
    GitTag["Git Tag Push"] -->|"Triggers"| GHAction["GitHub Action Workflow"]
    GHAction -->|"For API service"| BuildAPI["Build API Docker Image"]
    BuildAPI -->|"Multi-arch build\n(amd64, arm64)"| PublishAPI["Publish to ghcr.io"]
    PublishAPI -->|"Tagged as latest\nand version"| Registry["GitHub Container Registry"]
    
    Registry -->|"Pulled during deployment"| Deployment["Deployment"]
    
    classDef container stroke:#000,stroke-width:1px;
    class GitTag,GHAction,BuildAPI,PublishAPI,Registry,Deployment container;
```

**Diagram 5: API Service Build and Deployment**

Sources: [.github/workflows/on-push.yml:1-24]()

## Conclusion

The API Service (llama-gpt-api) serves as the backbone of the LlamaGPT system, providing the language model inference capabilities through an optimized implementation. It balances performance with resource constraints and offers an OpenAI-compatible interface for both the native UI and external applications.

---

# Page: UI Service (llama-gpt-ui)

# UI Service (llama-gpt-ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [docker-compose.yml](docker-compose.yml)
- [run-mac.sh](run-mac.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



The UI Service (llama-gpt-ui) serves as the frontend component of the LlamaGPT system, providing a web-based user interface that enables users to interact with large language models in a chat-like interface. This component is responsible for rendering the user interface, handling user input, communicating with the API service, and displaying responses.

For information about the backend API service that handles model loading and inference, see [API Service (llama-gpt-api)](#3.1).

## Architecture Overview

The UI Service is built using Next.js and communicates with the LlamaGPT API service to process user queries and display responses in a conversational format.

### UI Service Position in System Architecture

```mermaid
graph TD
    User["User (Browser)"] -->|"HTTP (Port 3000)"| UI["llama-gpt-ui"]
    UI -->|"HTTP API Calls"| API["llama-gpt-api (Port 8000/3001)"]
    API --> Model["Language Model (llama.cpp)"]

    subgraph "UI Service Container"
        UI
        UIConfig["Environment Configuration"]
    end

    subgraph "API Service Container"
        API
        Model
    end

    UI --- UIConfig
```

Sources: [docker-compose.yml:22-37](), [docker-compose-mac.yml:4-15]()

## Key Components and Implementation

The UI Service is structured as a Next.js application with several key components:

```mermaid
graph TD
    UI["llama-gpt-ui (Next.js Application)"]
    UI --> ModelDefinitions["Model Definitions"]
    UI --> ChatInterface["Chat Interface Components"]
    UI --> APIClient["OpenAI-compatible API Client"]
    
    ModelDefinitions -->|"Defines"| ModelIDs["OpenAIModelID Enum"]
    ModelDefinitions -->|"Defines"| ModelConfig["OpenAIModel Interface"]
    
    APIClient -->|"Communicates with"| API["llama-gpt-api"]
    ChatInterface -->|"Uses"| APIClient
    ModelIDs -->|"Configures"| APIClient
```

Sources: [ui/types/openai.ts:1-133]()

### Model Support Configuration

The UI Service defines supported models through TypeScript definitions. Each model has configuration parameters including name, maximum message length, and token limit:

```mermaid
graph TD
    ModelSupport["Model Support in UI Service"]
    
    ModelSupport --> OpenAIModelID["OpenAIModelID Enum"]
    ModelSupport --> OpenAIModels["OpenAIModels Record"]
    
    OpenAIModelID -->|"Includes"| LlamaModels["Llama 2 Models"]
    OpenAIModelID -->|"Includes"| CodeLlamaModels["Code Llama Models"]
    OpenAIModelID -->|"Includes"| MacModels["Mac-specific Paths"]
    
    LlamaModels --> Llama7B["LLAMA_7B_CHAT_GGMLV3_Q4_0"]
    LlamaModels --> Llama13B["LLAMA_13B_CHAT_GGMLV3_Q4_0"]
    LlamaModels --> Llama70B["LLAMA_70B_CHAT_GGMLV3_Q4_0"]
    
    CodeLlamaModels --> CodeLlama7B["CODE_LLAMA_7B_CHAT_GGUF_Q4_K_M"]
    CodeLlamaModels --> CodeLlama13B["CODE_LLAMA_13B_CHAT_GGUF_Q4_K_M"]
    CodeLlamaModels --> CodeLlama34B["CODE_LLAMA_34B_CHAT_GGUF_Q4_K_M"]
    
    MacModels --> MacSuffix["Models with _MAC suffix"]
    
    OpenAIModels -->|"Contains Configuration for"| OpenAIModelID
```

Sources: [ui/types/openai.ts:10-133]()

The UI supports several model families:

| Model Family | Sizes | Format |
|--------------|-------|--------|
| Llama 2 | 7B, 13B, 70B | GGML (v3) |
| Code Llama | 7B, 13B, 34B | GGUF |
| OpenAI-compatible | GPT-3.5, GPT-4 | N/A |

Sources: [ui/types/openai.ts:10-133]()

## Environment Configuration

The UI Service is configured through the following environment variables:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `OPENAI_API_KEY` | API key placeholder for authentication | `sk-XXXXXXXXXXXXXXXXXXXX` |
| `OPENAI_API_HOST` | Host address of the API service | `http://llama-gpt-api:8000` |
| `DEFAULT_MODEL` | Default language model path | `/models/${MODEL_NAME:-llama-2-7b-chat.bin}` |
| `NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT` | Default system prompt for the chatbot | `"You are a helpful and friendly AI assistant. Respond very concisely."` |
| `WAIT_HOSTS` | Services to wait for before starting | `llama-gpt-api:8000` |
| `WAIT_TIMEOUT` | Maximum time to wait for dependencies (seconds) | `3600` |

The environment configuration varies slightly based on deployment option:
- Standard Docker: API host is `llama-gpt-api:8000`
- Mac-specific: API host is `host.docker.internal:3001`

Sources: [docker-compose.yml:31-37](), [docker-compose-mac.yml:11-15](), [docker-compose-gguf.yml:31-37]()

## Deployment Options

The UI Service supports multiple deployment configurations:

```mermaid
graph TD
    DeployOptions["UI Service Deployment Options"]
    
    DeployOptions --> StandardDocker["Standard Docker Deployment"]
    DeployOptions --> MacDeployment["Mac-specific Deployment"]
    DeployOptions --> GGUFSupport["GGUF Model Support"]
    
    StandardDocker -->|"Uses"| ComposeYML["docker-compose.yml"]
    MacDeployment -->|"Uses"| ComposeMacYML["docker-compose-mac.yml"]
    GGUFSupport -->|"Uses"| ComposeGGUFYML["docker-compose-gguf.yml"]
    
    ComposeYML -->|"Builds from"| StandardDockerfile["Dockerfile with wait-for script"]
    ComposeMacYML -->|"Builds from"| NoWaitDockerfile["no-wait.Dockerfile (no wait script)"]
    ComposeGGUFYML -->|"Builds from"| StandardDockerfile
```

Sources: [docker-compose.yml:22-37](), [docker-compose-mac.yml:4-15](), [docker-compose-gguf.yml:22-37](), [ui/no-wait.Dockerfile:1-30]()

### Container Architecture

The UI Service container is built in multiple stages:

1. **Base**: Node.js 19 Alpine with package.json
2. **Dependencies**: Installs npm packages
3. **Build**: Builds the Next.js application
4. **Production**: Creates the minimal production image

The standard Dockerfile includes a wait script to ensure the API is available before starting, while the Mac-specific `no-wait.Dockerfile` omits this dependency check.

Sources: [ui/no-wait.Dockerfile:1-30]()

## Request Processing Flow

The following diagram illustrates how user interactions flow through the system:

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant UI as "llama-gpt-ui"
    participant API as "llama-gpt-api"
    participant Model as "Language Model"
    
    User->>UI: Access web UI at localhost:3000
    User->>UI: Enter prompt in chat interface
    UI->>API: Send HTTP request to API host
    Note right of UI: Uses OpenAI-compatible API format
    API->>Model: Process prompt with language model
    Model-->>API: Generate response tokens
    API-->>UI: Stream response tokens
    Note right of API: Server-Sent Events (SSE)
    UI-->>User: Display streamed response in real-time
```

Sources: [docker-compose.yml:22-37](), [ui/types/openai.ts:1-133]()

## Model ID Configuration

The UI Service defines model IDs through an enum that maps both standard paths and platform-specific paths:

```mermaid
graph TD
    FallbackModel["fallbackModelID: OpenAIModelID.LLAMA_7B_CHAT_GGMLV3_Q4_0"]
    
    OpenAIModelID["OpenAIModelID Enum"] --> ContainerPaths["Container Paths"]
    OpenAIModelID --> MacPaths["Mac-specific Paths"]
    
    ContainerPaths --> ContainerLlamaPaths["/models/llama-2-*-chat.bin"]
    ContainerPaths --> ContainerCodeLlamaPaths["/models/code-llama-*-chat.gguf"]
    
    MacPaths --> MacLlamaPaths["./models/llama-2-*-chat.bin"]
    MacPaths --> MacCodeLlamaPaths["./models/code-llama-*-chat.gguf"]
    
    OpenAIModelID --> FallbackModel
```

Sources: [ui/types/openai.ts:10-34]()

## Summary

The UI Service (llama-gpt-ui) provides a web interface to interact with LlamaGPT's language models. It's built with Next.js, implements an OpenAI-compatible API client, supports various model types and sizes, and can be deployed in different configurations. The service handles user queries, communicates with the backend API service, and presents responses in a chat-like interface, similar to popular commercial AI assistants but running entirely on the user's local machine.

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cuda/ggml.Dockerfile](cuda/ggml.Dockerfile)
- [cuda/gguf.Dockerfile](cuda/gguf.Dockerfile)
- [cuda/run.sh](cuda/run.sh)
- [docker-compose-cuda-ggml.yml](docker-compose-cuda-ggml.yml)
- [docker-compose-cuda-gguf.yml](docker-compose-cuda-gguf.yml)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [run-mac.sh](run-mac.sh)
- [run.sh](run.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



This document explains how LlamaGPT handles the management, downloading, and loading of language models. It covers the supported model types, how models are stored, the download mechanisms, and how models are configured for optimized inference.

For information about using different models with the web interface, see [Web UI Usage](#5.1). For integrating external applications with the models through the API, see [API Reference](#5.2).

## Supported Models

LlamaGPT currently supports several pre-quantized Llama 2 and Code Llama models:

| Model name | Size | Format | Download size | Memory required |
| ---------- | ---- | ------ | ------------- | --------------- |
| Nous Hermes Llama 2 Chat | 7B | GGML q4_0 | 3.79GB | 6.29GB |
| Nous Hermes Llama 2 Chat | 13B | GGML q4_0 | 7.32GB | 9.82GB |
| Nous Hermes Llama 2 Chat | 70B | GGML q4_0 | 38.87GB | 41.37GB |
| Code Llama Chat | 7B | GGUF Q4_K_M | 4.24GB | 6.74GB |
| Code Llama Chat | 13B | GGUF Q4_K_M | 8.06GB | 10.56GB |
| Phind Code Llama Chat | 34B | GGUF Q4_K_M | 20.22GB | 22.72GB |

Sources: [README.md:56-66]()

## Model Format Support

LlamaGPT supports two model formats:

1. **GGML** (older format): Used for the Llama 2 models with `.bin` file extension
2. **GGUF** (newer format): Used for the Code Llama models with `.gguf` file extension

Each format requires a specific version of the `llama-cpp-python` library:
- GGML models require version 0.1.78
- GGUF models require version 0.1.80

Sources: [run-mac.sh:184-199](), [run.sh:29-88]()

### Model Storage Hierarchy

```mermaid
graph TD
    ModelsDir["models/ directory"]
    GGML["GGML models (.bin)"]
    GGUF["GGUF models (.gguf)"]
    
    ModelsDir --> GGML
    ModelsDir --> GGUF
    
    GGML --> Llama7B["llama-2-7b-chat.bin"]
    GGML --> Llama13B["llama-2-13b-chat.bin"]
    GGML --> Llama70B["llama-2-70b-chat.bin"]
    
    GGUF --> CodeLlama7B["code-llama-7b-chat.gguf"]
    GGUF --> CodeLlama13B["code-llama-13b-chat.gguf"]
    GGUF --> CodeLlama34B["code-llama-34b-chat.gguf"]
```

Sources: [.gitignore:2-3](), [README.md:56-66]()

## Model Selection Process

Models are selected by passing the `--model` parameter to the appropriate run script. This determines which model will be downloaded and loaded.

```bash
# For standard Docker deployment
./run.sh --model 7b

# For CUDA-accelerated deployment
./run.sh --model 13b --with-cuda

# For Mac deployment
./run-mac.sh --model code-7b
```

Sources: [run.sh:10-27](), [run-mac.sh:102-116]()

### Model Selection Flow

```mermaid
flowchart TD
    Start["Start LlamaGPT"]
    ModelParam{"--model parameter"}
    
    Mac["run-mac.sh (M1/M2 Macs)"]
    Docker["run.sh (other platforms)"]
    CudaOption["--with-cuda option"]
    
    Llama7B["7b: Llama 2 7B\nllama-2-7b-chat.bin"]
    Llama13B["13b: Llama 2 13B\nllama-2-13b-chat.bin"]
    Llama70B["70b: Llama 2 70B\nllama-2-70b-chat.bin"]
    CodeLlama7B["code-7b: Code Llama 7B\ncode-llama-7b-chat.gguf"]
    CodeLlama13B["code-13b: Code Llama 13B\ncode-llama-13b-chat.gguf"]
    CodeLlama34B["code-34b: Code Llama 34B\ncode-llama-34b-chat.gguf"]
    
    Start --> ModelParam
    
    ModelParam -->|"Mac platform"| Mac
    ModelParam -->|"Other platforms"| Docker
    Docker --> CudaOption
    
    Mac --> Llama7B
    Mac --> Llama13B
    Mac --> Llama70B
    Mac --> CodeLlama7B
    Mac --> CodeLlama13B
    Mac --> CodeLlama34B
    
    CudaOption --> Llama7B
    CudaOption --> Llama13B
    CudaOption --> Llama70B
    CudaOption --> CodeLlama7B
    CudaOption --> CodeLlama13B
    CudaOption --> CodeLlama34B
```

Sources: [run.sh:10-27](), [run-mac.sh:102-116](), [run.sh:92-107]()

## Model Download Mechanism

LlamaGPT automatically manages model downloads. When started, it checks if the requested model exists in the `models` directory, and if not, downloads it from Hugging Face.

### Automatic Download Process

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh/run-mac.sh"
    participant DockerCompose as "Docker Compose"
    participant APIService as "API Container"
    participant HuggingFace as "Hugging Face Repository"
    
    User->>RunScript: ./run.sh --model 7b
    RunScript->>RunScript: Set MODEL_NAME & MODEL_DOWNLOAD_URL
    RunScript->>DockerCompose: Start services
    DockerCompose->>APIService: Start API container
    APIService->>APIService: Check if model exists
    
    alt Model not found
        APIService->>HuggingFace: Download model
        Note over APIService,HuggingFace: curl -L -o $MODEL $MODEL_DOWNLOAD_URL
        HuggingFace-->>APIService: Return model file
        APIService->>APIService: Save to /models directory
    else Model exists
        APIService->>APIService: Use existing model
    end
    
    APIService->>APIService: Load model with llama-cpp-python
    APIService-->>User: Ready for inference
```

Sources: [cuda/run.sh:4-34](), [run.sh:30-88](), [run-mac.sh:134-179]()

## Docker Compose Configuration

The system uses different Docker Compose configurations based on the model format and acceleration requirements:

### Docker Compose Selection Logic

```mermaid
flowchart TD
    Start["run.sh script"]
    ModelCheck{"Model type?"}
    CudaCheck1{"--with-cuda?"}
    CudaCheck2{"--with-cuda?"}
    
    GGML["docker-compose.yml\n(GGML models on CPU)"]
    GGMLCuda["docker-compose-cuda-ggml.yml\n(GGML models with CUDA)"]
    GGUF["docker-compose-gguf.yml\n(GGUF models on CPU)"]
    GGUFCuda["docker-compose-cuda-gguf.yml\n(GGUF models with CUDA)"]
    
    Start --> ModelCheck
    ModelCheck -->|"GGML (7b, 13b, 70b)"| CudaCheck1
    ModelCheck -->|"GGUF (code-7b, code-13b, code-34b)"| CudaCheck2
    
    CudaCheck1 -->|"No"| GGML
    CudaCheck1 -->|"Yes"| GGMLCuda
    CudaCheck2 -->|"No"| GGUF
    CudaCheck2 -->|"Yes"| GGUFCuda
```

Sources: [run.sh:92-107]()

## Hardware Acceleration

LlamaGPT supports hardware acceleration to improve inference performance:

1. **NVIDIA GPUs**: Using CUDA acceleration with the `--with-cuda` flag
   ```bash
   ./run.sh --model 7b --with-cuda
   ```

2. **M1/M2 Macs**: Using Metal acceleration via the specialized script
   ```bash
   ./run-mac.sh --model 7b
   ```

The implementation varies based on platform:
- CUDA: Uses `LLAMA_CUBLAS=1` environment variable and CMAKE flags
- Metal: Uses `-DLLAMA_METAL=on` CMAKE flag during build

Sources: [cuda/ggml.Dockerfile:17-24](), [cuda/gguf.Dockerfile:17-24](), [run-mac.sh:33]()

## Model Loading Parameters

Several technical parameters affect model loading and inference performance:

| Parameter    | Description                                   | How it's set |
|--------------|-----------------------------------------------|--------------|
| `n_ctx`      | Context window size (token history)           | 4096 for Llama 2, 8192 for Code Llama |
| `n_batch`    | Batch size for processing                     | 2096 (lower on low RAM systems) |
| `n_threads`  | Number of CPU threads                         | Automatically detected from system |
| `n_gpu_layers` | Number of layers to offload to GPU          | 1 for 7B, 2 for 13B, 3 for 70B/34B models |
| `N_GQA`      | Group Query Attention factor                  | 1 for smaller models, 8 for 70B/34B models |

Sources: [run-mac.sh:119-132](), [run-mac.sh:142-153](), [run-mac.sh:173-177](), [cuda/run.sh:36-53]()

## UI Model Integration

The UI component defines models in the `OpenAIModelID` enum, which maps model IDs to their file paths:

```mermaid
classDiagram
    class OpenAIModelID {
        <<enum>>
        LLAMA_7B_CHAT_GGMLV3_Q4_0
        LLAMA_13B_CHAT_GGMLV3_Q4_0
        LLAMA_70B_CHAT_GGMLV3_Q4_0
        CODE_LLAMA_7B_CHAT_GGUF_Q4_K_M
        CODE_LLAMA_13B_CHAT_GGUF_Q4_K_M
        CODE_LLAMA_34B_CHAT_GGUF_Q4_K_M
    }
    
    class OpenAIModels {
        <<Record>>
        +Record~OpenAIModelID, OpenAIModel~ models
    }
    
    class OpenAIModel {
        +string id
        +string name
        +number maxLength
        +number tokenLimit
    }
    
    OpenAIModels --> OpenAIModel : contains
    OpenAIModels --> OpenAIModelID : indexed by
```

Sources: [ui/types/openai.ts:10-133]()

## Performance Considerations

The model size has a significant impact on performance:

| Model Size | Hardware Requirement | Typical Performance |
|------------|----------------------|--------------------|
| Small (7B) | 8GB+ RAM | 2-54 tokens/sec |
| Medium (13B) | 16GB+ RAM | 1.5-25 tokens/sec |
| Large (70B/34B) | 48GB+ RAM | 1.6-10 tokens/sec |

GPU acceleration can significantly improve performance for all model sizes.

Sources: [README.md:176-220]()

## Model Volume Mounting

In all deployment options, the `models` directory is mounted as a volume to persist model files between runs:

```
volumes:
  - './models:/models'
  - './api:/api'
```

This allows models to be downloaded once and reused across multiple sessions.

Sources: [docker-compose-gguf.yml:8-10](), [docker-compose-cuda-ggml.yml:9-11](), [docker-compose-cuda-gguf.yml:9-11]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/on-push.yml](.github/workflows/on-push.yml)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [api/run.sh](api/run.sh)

</details>



This document provides information for developers who want to understand the LlamaGPT codebase more deeply or contribute to the project. It covers repository structure, development environment setup, contribution guidelines, and the continuous integration pipeline.

## Repository Structure

LlamaGPT consists of two main components that work together to provide a self-hosted, offline chatbot experience:

```mermaid
graph TD
    subgraph "Repository Structure"
        UI["llama-gpt-ui"]
        API["llama-gpt-api"]
        Models["/models directory"]
        Scripts["Shell scripts (run.sh, run-mac.sh)"]
    end
    
    UI -->|"Communicates with"| API
    API -->|"Loads models from"| Models
    Scripts -->|"Orchestrates"| UI
    Scripts -->|"Orchestrates"| API
    Scripts -->|"Downloads models to"| Models
```

Sources: [README.md:37-142]()

## Code Components and Interactions

The following diagram shows how the code components interact with each other at runtime:

```mermaid
graph TD
    subgraph "Frontend (UI)"
        NextJS["Next.js Web Application"]
        WebUI["Chat Interface"]
    end
    
    subgraph "Backend (API)"
        LlamaCPPServer["llama_cpp.server"]
        ModelLoader["Model Loader"]
        InferenceEngine["Inference Engine"]
    end
    
    subgraph "External"
        ModelFiles["/models volume"]
        UserBrowser["User Browser"]
        ExternalApps["External Applications"]
    end
    
    UserBrowser -->|"Accesses localhost:3000"| WebUI
    WebUI -->|"Sends requests to"| LlamaCPPServer
    LlamaCPPServer -->|"Initializes"| ModelLoader
    ModelLoader -->|"Loads from"| ModelFiles
    ModelLoader -->|"Configures"| InferenceEngine
    InferenceEngine -->|"Generates text"| LlamaCPPServer
    LlamaCPPServer -->|"Returns responses to"| WebUI
    ExternalApps -->|"Accesses OpenAI-compatible API at localhost:3001"| LlamaCPPServer
```

Sources: [README.md:166-169](), [api/run.sh:36-63]()

## Development Environment Setup

To set up a development environment for LlamaGPT, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/getumbrel/llama-gpt.git
   cd llama-gpt
   ```

2. Choose the appropriate script for your platform:

| Platform | Command | Notes |
|----------|---------|-------|
| M1/M2 Mac | `./run-mac.sh --model 7b` | Optimized for Apple Silicon |
| Docker (CPU only) | `./run.sh --model 7b` | Works on most systems |
| Docker with NVIDIA GPU | `./run.sh --model 7b --with-cuda` | Requires CUDA support |
| Kubernetes | `kubectl apply -k deploy/kubernetes/. -n llama` | After creating namespace |

3. The services will be available at:
   - Web UI: `http://localhost:3000`
   - OpenAI-compatible API: `http://localhost:3001`

Sources: [README.md:69-166]()

## API Service Initialization

The API service initialization process is handled by the `run.sh` script, which performs several key functions:

```mermaid
flowchart TD
    Start["Script Start"] --> CheckModel{"Check if $MODEL exists"}
    CheckModel -->|"No"| Download["Download model from $MODEL_DOWNLOAD_URL"]
    CheckModel -->|"Yes"| BuildProject["Make build"]
    Download --> BuildProject
    
    BuildProject --> DetectHardware["Detect CPU threads, RAM"]
    DetectHardware --> ConfigureParameters["Configure parameters:
    - n_ctx (context window)
    - n_threads (CPU threads)
    - n_gpu_layers
    - n_batch (based on RAM)"]
    
    ConfigureParameters --> StartServer["Start llama_cpp.server with parameters"]
```

Sources: [api/run.sh:1-63]()

## Contribution Workflow

If you're interested in contributing to LlamaGPT, follow this workflow:

```mermaid
flowchart LR
    Start["Start Contributing"] --> Fork["Fork Repository"]
    Fork --> Clone["Clone Fork"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main Repository"]
```

The project welcomes contributions, especially for the features listed in the roadmap:

- [x] Moving the model out of the Docker image and into a separate volume
- [x] Add Metal support for M1/M2 Macs
- [x] Add support for Code Llama models
- [x] Add CUDA support for NVIDIA GPUs
- [ ] Add ability to load custom models
- [ ] Allow users to switch between models

If you're looking for a place to start, check issues labeled "good first issue" in the GitHub repository.

Sources: [README.md:222-233]()

## CI/CD Pipeline

LlamaGPT uses GitHub Actions for continuous integration and delivery. When a new tag is pushed to the repository, it triggers a workflow that builds and publishes Docker images.

```mermaid
flowchart TD
    PushTag["Push Tag to Repository"] --> TriggerWorkflow["Trigger GitHub Actions Workflow"]
    
    subgraph "Matrix Build Strategy"
        TriggerWorkflow --> BuildAPI["Build API Service"]
        TriggerWorkflow --> BuildUI["Build UI Service"]
    end
    
    BuildAPI --> BuildMultiArchAPI["Build Multi-architecture Image:
    - linux/amd64
    - linux/arm64"]
    
    BuildUI --> BuildMultiArchUI["Build Multi-architecture Image:
    - linux/amd64
    - linux/arm64"]
    
    BuildMultiArchAPI --> PushImages["Push Images to GitHub Container Registry"]
    BuildMultiArchUI --> PushImages
    
    PushImages --> TagLatest["Tag as :latest"]
    PushImages --> TagVersion["Tag as :version"]
```

The workflow is defined in [.github/workflows/on-push.yml]() and builds Docker images for both the API and UI components. These images are built for multiple architectures (amd64 and arm64) to support different deployment platforms.

Sources: [.github/workflows/on-push.yml:1-24]()

## Docker Image Building

Docker images are built using the following process:

1. The workflow uses `docker buildx` to create multi-architecture images
2. Images are built from Dockerfiles in the respective service directories (`api/Dockerfile` and `ui/Dockerfile`)
3. Built images are pushed to GitHub Container Registry (ghcr.io)
4. Each image is tagged with both the git tag version and `latest`

The resulting images can be pulled and used with the provided scripts or with custom Docker Compose/Kubernetes configurations.

```mermaid
flowchart TD
    Dockerfile["Service Dockerfile"] --> BuildX["docker buildx build"]
    BuildX --> MultiArchImage["Multi-architecture Image"]
    MultiArchImage --> Registry["GitHub Container Registry
    ghcr.io/getumbrel/llama-gpt-api
    ghcr.io/getumbrel/llama-gpt-ui"]
    Registry --> Deployment["Deployment 
    (Docker, Kubernetes, umbrelOS)"]
```

Sources: [.github/workflows/on-push.yml:8-24]()

## Licensing

LlamaGPT is released under the MIT License, which allows for free use, modification, and distribution with minimal restrictions. If you're contributing to the project, ensure your contributions comply with the MIT License.

Sources: [LICENSE.md:1-22]()

## Related Topics

- For information about installing and using LlamaGPT as an end user, see [Installation and Deployment](#2)
- For details about the API service internals, see [API Service](#3.1)
- For details about the UI service internals, see [UI Service](#3.2)

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/on-push.yml](.github/workflows/on-push.yml)
- [LICENSE.md](LICENSE.md)
- [api/run.sh](api/run.sh)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for LlamaGPT. It covers the automated build and delivery processes triggered when code changes are made to the repository. For information about Docker image building details, see [Docker Image Building](#4.2).

## Overview

LlamaGPT uses GitHub Actions to automate the build and deployment pipeline. The pipeline is triggered when a new tag is pushed to the repository, automatically building and publishing multi-architecture Docker images for both the API and UI services to GitHub Container Registry (GHCR).

```mermaid
flowchart TD
    A["Tag Push to Repository"] -->|"Triggers"| B["GitHub Actions Workflow"]
    B --> C{"Matrix Strategy"}
    C -->|"service: api"| D["Build API Image"]
    C -->|"service: ui"| E["Build UI Image"]
    
    D --> F["Build & Push Multi-arch Image"]
    E --> G["Build & Push Multi-arch Image"]
    
    F --> H[("ghcr.io Repository")]
    G --> H
    
    H --> I["Pull Images During Deployment"]
```

Sources: [.github/workflows/on-push.yml:1-25]()

## Trigger Mechanism

The CI/CD pipeline is specifically configured to trigger on tag pushes rather than all commits. This allows developers to control when the pipeline runs by pushing a new tag when a release is ready.

```mermaid
sequenceDiagram
    actor Developer
    participant Repository as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant GHCR as "GitHub Container Registry"
    
    Developer->>Repository: Create and Push Tag
    Note over Developer,Repository: git tag v1.0.0<br>git push origin v1.0.0
    Repository->>Actions: Trigger on-push workflow
    Actions->>Actions: Build Docker images
    Actions->>GHCR: Push images with tag name
    Actions->>GHCR: Push images as latest
```

Sources: [.github/workflows/on-push.yml:3-7]()

## Workflow Configuration

The CI/CD pipeline is defined in the `.github/workflows/on-push.yml` file. It uses a matrix strategy to build both the API and UI services in parallel.

### Key Components

1. **Trigger**: The workflow runs when a tag is pushed to the repository
2. **Matrix Strategy**: Builds both `api` and `ui` services
3. **Environment Variables**: Sets up service directory and image name dynamically
4. **Authentication**: Logs into GitHub Container Registry
5. **Multi-architecture Build**: Creates images for both AMD64 and ARM64 platforms
6. **Tagging Strategy**: Tags images with both the specific tag version and `latest`

Sources: [.github/workflows/on-push.yml:8-24]()

## Build Process Details

### Matrix Strategy

The workflow uses GitHub Actions' matrix strategy to build both services in parallel. This approach:

1. Improves efficiency by running builds concurrently
2. Maintains consistency by using the same build configuration for both services
3. Simplifies workflow maintenance by avoiding code duplication

```mermaid
flowchart LR
    A["GitHub Actions Workflow"] --> B{{"Matrix"}}
    B -->|"api"| C["Build API Image"]
    B -->|"ui"| D["Build UI Image"]
    
    C --> E["Docker Buildx\n(Multi-platform)"]
    D --> F["Docker Buildx\n(Multi-platform)"]
    
    E --> G["Push to GHCR"]
    F --> H["Push to GHCR"]
```

The matrix approach dynamically sets environment variables that are used throughout the workflow:

| Matrix Value | SERVICE_DIR | IMAGE_NAME |
|--------------|-------------|------------|
| api | ./api | ghcr.io/getumbrel/llama-gpt-api |
| ui | ./ui | ghcr.io/getumbrel/llama-gpt-ui |

Sources: [.github/workflows/on-push.yml:8-18]()

## Multi-architecture Support

LlamaGPT's CI/CD pipeline builds Docker images for multiple CPU architectures:

1. **linux/amd64**: For standard x86_64 systems
2. **linux/arm64**: For ARM-based systems like M1/M2 Macs and many SBCs

This is accomplished using Docker Buildx, which creates multi-architecture container images from a single build process.

```mermaid
flowchart TD
    A["Docker Buildx"] --> B["Create Builder"]
    B --> C["Build Multi-arch Image"]
    C --> D["linux/amd64"]
    C --> E["linux/arm64"]
    D --> F["Push to Registry"]
    E --> F
```

Sources: [.github/workflows/on-push.yml:22-24]()

## Container Registry and Image Management

The built images are pushed to GitHub Container Registry (GHCR) with two tags:

1. **Tag-specific version**: Uses the git tag (e.g., `v1.0.0`) to version the image
2. **Latest tag**: Always points to the most recently built image

```mermaid
flowchart LR
    A["Build Process"] --> B["Tag with Git Tag"]
    A --> C["Tag as latest"]
    B --> D["Push to GHCR"]
    C --> D
    D --> E{"ghcr.io/getumbrel/llama-gpt-api:v1.0.0"}
    D --> F{"ghcr.io/getumbrel/llama-gpt-api:latest"}
    D --> G{"ghcr.io/getumbrel/llama-gpt-ui:v1.0.0"}
    D --> H{"ghcr.io/getumbrel/llama-gpt-ui:latest"}
```

This tagging strategy ensures that:
- Specific versions can be deployed for stability
- The latest version is easily accessible
- Version history is maintained

Sources: [.github/workflows/on-push.yml:21-24]()

## Integration with Deployment Process

While the CI/CD pipeline handles building and publishing the images, the actual deployment to various platforms depends on separate deployment mechanisms. After the images are pushed to GHCR, they can be pulled and deployed to:

- Docker environments using the `run.sh` script
- Mac environments using the `run-mac.sh` script
- Kubernetes clusters using manifests in `/deploy/kubernetes`
- umbrelOS via the App Store

```mermaid
flowchart TD
    A[("ghcr.io Container Registry")] --> B["Docker Deployment"]
    A --> C["Mac Deployment"]
    A --> D["Kubernetes Deployment"]
    A --> E["umbrelOS Deployment"]
    
    B --> F["run.sh"]
    C --> G["run-mac.sh"]
    D --> H["/deploy/kubernetes manifests"]
    E --> I["Umbrel App Store"]
    
    F --> J["Download Model if Needed"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Start Services"]
```

Sources: [api/run.sh:1-63]()

## Summary

The LlamaGPT CI/CD pipeline provides:

1. Automated builds triggered by tag pushes
2. Parallel building of API and UI services
3. Multi-architecture support (AMD64 and ARM64)
4. Consistent image tagging with version and latest references
5. Integration with various deployment platforms

This automation ensures that new releases are consistently built, tagged, and made available for deployment across different platforms and architectures.

---

# Page: Docker Image Building

# Docker Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/on-push.yml](.github/workflows/on-push.yml)
- [LICENSE.md](LICENSE.md)
- [api/run.sh](api/run.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



This page provides detailed information about how Docker images are built for the LlamaGPT project. It covers the CI/CD pipeline, image architecture, and multi-platform support. For information about deploying these images, see [Docker Deployment](#2.1).

## Overview

LlamaGPT uses two main Docker images:
- `llama-gpt-api`: Backend API service based on llama.cpp via Python bindings
- `llama-gpt-ui`: Frontend UI service built with Next.js

These images are automatically built and published to GitHub Container Registry (ghcr.io) when tags are pushed to the repository. The images support multiple platforms (AMD64 and ARM64), enabling deployment across various hardware configurations.

## Docker Image Architecture

```mermaid
graph TD
    subgraph "Docker Images"
        llamaGptApi["llama-gpt-api"]
        llamaGptUi["llama-gpt-ui"]
    end
    
    subgraph "Base Images"
        llamaCppPython["ghcr.io/abetlen/llama-cpp-python"]
        nextjsBase["Next.js Base Image"]
    end
    
    subgraph "Source Code"
        apiDir["/api directory"]
        uiDir["/ui directory"]
    end
    
    subgraph "Deployment"
        dockerCompose["docker-compose.yml"]
    end
    
    llamaCppPython --> llamaGptApi
    nextjsBase --> llamaGptUi
    apiDir --> llamaGptApi
    uiDir --> llamaGptUi
    llamaGptApi --> dockerCompose
    llamaGptUi --> dockerCompose
```

Sources: [docker-compose.yml:4-20](), [docker-compose.yml:22-37]()

## CI/CD Pipeline for Image Building

The GitHub Actions workflow defined in `.github/workflows/on-push.yml` automates the building and publishing of Docker images when tags are pushed to the repository.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant Buildx as "Docker Buildx"
    participant GHCR as "GitHub Container Registry"
    
    Dev->>Repo: Push tag (v*)
    Repo->>Actions: Trigger workflow (on-push.yml)
    Note over Actions: Matrix strategy<br>(api & ui)
    Actions->>GHCR: Docker login
    Actions->>Buildx: Create builder
    loop For each service (api, ui)
        Actions->>Buildx: Build multi-platform image
        Buildx->>GHCR: Push with version tag
        Buildx->>GHCR: Push with latest tag
    end
```

Sources: [.github/workflows/on-push.yml:1-24]()

## Multi-platform Image Building

LlamaGPT uses Docker Buildx to create multi-platform images that work across different hardware architectures:

```mermaid
graph TD
    sourceCode["GitHub Repository"]
    dockerBuildx["Docker Buildx"]
    
    sourceCode --> dockerBuildx
    
    dockerBuildx --> amd64Build["linux/amd64 Build"]
    dockerBuildx --> arm64Build["linux/arm64 Build"]
    
    amd64Build --> multiArch["Multi-architecture Image"]
    arm64Build --> multiArch
    
    multiArch --> taggedImages["Tagged Images:<br>version & latest"]
    
    taggedImages --> ghcr["ghcr.io/getumbrel/llama-gpt-*"]
```

Sources: [.github/workflows/on-push.yml:22-24]()

## Image Specifications

### API Image

The API image is based on a specific version of the `llama-cpp-python` image:

| Aspect | Details |
|--------|---------|
| Base Image | `ghcr.io/abetlen/llama-cpp-python` (pinned to SHA256) |
| Purpose | Runs the LlamaGPT API service |
| Exposed Port | 8000 (mapped to 3001 on host) |
| Volumes | `/models` and `/api` |
| Capabilities | `IPC_LOCK` for memory locking |
| Entrypoint | `/api/run.sh` script |

Sources: [docker-compose.yml:4-20](), [api/run.sh:1-64]()

### UI Image

The UI image is built from the source code in the `/ui` directory:

| Aspect | Details |
|--------|---------|
| Build Context | `/ui` directory |
| Dockerfile | `/ui/Dockerfile` |
| Purpose | Serves the LlamaGPT web interface |
| Exposed Port | 3000 |
| Environment Variables | API connection details, default model, system prompt |

Sources: [docker-compose.yml:22-37]()

## Environment Variables

Both images are configured using environment variables:

### API Image Environment Variables

| Variable | Purpose |
|----------|---------|
| `MODEL` | Path to the model file |
| `MODEL_DOWNLOAD_URL` | URL to download the model if not present |
| `N_GQA` | Group-query attention parameter |
| `USE_MLOCK` | Memory locking to prevent swapping |

Sources: [docker-compose.yml:13-17](), [api/run.sh:3-15]()

### UI Image Environment Variables

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | API key for OpenAI compatibility |
| `OPENAI_API_HOST` | Host address for the API service |
| `DEFAULT_MODEL` | Default model path |
| `NEXT_PUBLIC_DEFAULT_SYSTEM_PROMPT` | Default system prompt |
| `WAIT_HOSTS` | Services to wait for before starting |
| `WAIT_TIMEOUT` | Timeout for waiting on dependencies |

Sources: [docker-compose.yml:31-37]()

## Image Building Workflow Details

The image building process consists of the following steps:

1. **Trigger**: A tag is pushed to the repository
2. **Matrix Setup**: The workflow sets up a matrix to build both API and UI images
3. **Authentication**: Login to GitHub Container Registry
4. **Building**: Use Docker Buildx to create multi-platform images
5. **Tagging**: Images are tagged with both the specific version and `latest`
6. **Publishing**: Images are pushed to GitHub Container Registry

The relevant section from the GitHub Actions workflow:

Sources: [.github/workflows/on-push.yml:9-24]()

## Local Image Building

While images are typically built and published via GitHub Actions, they can also be built locally:

```bash
# Build both images
docker-compose build

# Build specific service
docker-compose build llama-gpt-ui
```

Note that by default, the API service uses a pre-built image rather than building locally, as specified in the `docker-compose.yml` file.

## Conclusion

The Docker image building process for LlamaGPT leverages GitHub Actions for automation, Docker Buildx for multi-platform support, and environment variables for configuration. This approach ensures consistent, reproducible builds that work across different hardware platforms.

For information about deploying these images, see [Docker Deployment](#2.1). For details about the CI/CD pipeline, see [CI/CD Pipeline](#4.1).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides instructions for using LlamaGPT after successful deployment. It covers both the web interface and OpenAI-compatible API usage. For information about installation, see [Installation and Deployment](#2).

## Accessing LlamaGPT

After deployment, LlamaGPT provides two main interfaces:

1. **Web UI**: A ChatGPT-like interface at http://localhost:3000
2. **OpenAI-compatible API**: Available at http://localhost:3001

**Web Interface Flow Diagram**

```mermaid
graph TD
    User["User"] --> WebUI["Web UI (localhost:3000)"]
    ExternalApp["External Application"] --> OAIAPI["OpenAI-compatible API (localhost:3001)"]
    
    WebUI --> BackendAPI["llama-gpt-api"]
    OAIAPI --> BackendAPI
    
    BackendAPI --> LlamaCpp["llama.cpp"]
    LlamaCpp --> Model["/models Volume"]
```

Sources: [README.md:43-47]()

## Using the Web Interface

Once LlamaGPT is running, you can access the web interface by opening a web browser and navigating to http://localhost:3000. The interface is available when you see this message in your terminal:

```
llama-gpt-ui_1   | ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### Chat Interface

1. When you first open the interface, you'll see a clean chat interface similar to ChatGPT
2. Type your prompt in the input field at the bottom of the screen
3. Press Enter or click the send button to submit your prompt
4. The model will generate a response in real-time

You can start a new conversation by clicking the "New Chat" button.

**Chat Request Flow Diagram**

```mermaid
sequenceDiagram
    actor User
    participant UI as "llama-gpt-ui"
    participant API as "llama-gpt-api"
    participant LLM as "llama.cpp Model"
    
    User->>UI: Enter prompt
    UI->>API: POST /api/chat with prompt
    API->>LLM: Process prompt through llama.cpp
    LLM-->>API: Stream generated tokens
    API-->>UI: Stream response as Server-Sent Events
    UI-->>User: Display response in message list
```

Sources: [README.md:51-53]()

## Using the OpenAI-compatible API

LlamaGPT provides an OpenAI-compatible API for integration with external applications. This allows you to use LlamaGPT with tools that support the OpenAI API format.

### API Documentation

The API documentation is available at http://localhost:3001/docs with detailed reference of all endpoints and parameters.

### Key API Endpoints

The API provides these endpoints:

- `/v1/chat/completions`: Generate a response based on a conversation history
- `/v1/completions`: Generate a completion for a given prompt
- `/v1/models`: List available models

### Making API Calls

The API is compatible with OpenAI's API. Here's an example call to the /v1/chat/completions endpoint:

```bash
curl http://localhost:3001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Tell me about LlamaGPT."
      }
    ],
    "temperature": 0.7
  }'
```

For streaming responses, add the `stream: true` parameter:

```bash
curl http://localhost:3001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Tell me about LlamaGPT."
      }
    ],
    "temperature": 0.7,
    "stream": true
  }'
```

**API Request Flow Diagram**

```mermaid
graph TD
    Client["Client Application"] -->|"POST"| APIEndpoint["/v1/chat/completions"]
    
    subgraph "llama-gpt-api Service"
        APIEndpoint --> Handler["Request Handler"]
        Handler --> Params["Parameter Processing"]
        Params --> LlamaModel["Llama Model Interface"]
        LlamaModel --> ModelInference["Model Inference"]
        ModelInference --> ResponseGen["Response Generation"]
        ResponseGen --> StreamHandler["Stream Handler (if stream=true)"]
        ResponseGen --> DirectResponse["Direct Response (if stream=false)"]
    end
    
    StreamHandler -->|"Server-Sent Events"| Client
    DirectResponse -->|"JSON Response"| Client
```

Sources: [README.md:166-170]()

## Supported Models

LlamaGPT supports several models with different capabilities and performance characteristics. The model is specified during deployment with the `--model` parameter.

| Model | Size | Download Size | Memory Required | Best Use Cases |
|-------|------|--------------|-----------------|----------------|
| Nous Hermes Llama 2 7B | 7B | 3.79GB | 6.29GB | General chat, resource-constrained devices |
| Nous Hermes Llama 2 13B | 13B | 7.32GB | 9.82GB | Better reasoning, more coherent responses |
| Nous Hermes Llama 2 70B | 70B | 38.87GB | 41.37GB | Complex reasoning, highest quality responses |
| Code Llama 7B | 7B | 4.24GB | 6.74GB | Programming assistance on limited hardware |
| Code Llama 13B | 13B | 8.06GB | 10.56GB | Better code generation and understanding |
| Phind Code Llama 34B | 34B | 20.22GB | 22.72GB | Advanced coding tasks, debugging |

### Model Selection Guidelines

- **7B models**: Good for basic chat and coding assistance on devices with limited RAM (8-16GB)
- **13B models**: Better quality responses for devices with 16GB+ RAM
- **34B/70B models**: Highest quality but require 32GB+ RAM and have slower response times

Sources: [README.md:55-66]()

## Performance Considerations

LlamaGPT's performance varies significantly based on hardware and model size.

### Generation Speed Benchmarks

**Nous Hermes Llama 2 7B Chat**

| Device | Generation Speed |
|--------|-----------------|
| M1 Max MacBook Pro (64GB RAM) | 54 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 16.7 tokens/sec |
| Ryzen 5700G 4.4GHz 4c (16 GB RAM) | 11.50 tokens/sec |
| GCP c2-standard-4 vCPU (16 GB RAM) | 4.3 tokens/sec |
| Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| Raspberry Pi 4 (8GB RAM) | 0.9 tokens/sec |

**Nous Hermes Llama 2 70B Chat**

| Device | Generation Speed |
|--------|-----------------|
| M1 Max MacBook Pro (64GB RAM) | 4.8 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 1.62 tokens/sec |

For details on other models, see the benchmarks in the README.

### Hardware Acceleration Options

```mermaid
graph TD
    subgraph "Deployment Options"
        CPUOnly["CPU Only: ./run.sh --model 7b"] --> BasicPerf["Standard Performance"]
        CUDA["NVIDIA GPU: ./run.sh --model 7b --with-cuda"] --> EnhancedPerf["Enhanced Performance"]
        Metal["M1/M2 Mac: ./run-mac.sh --model 7b"] --> EnhancedPerf
    end
    
    subgraph "Model Size Impact"
        Model7B["7B Model: ~6.3GB Memory"] --> Perf7B["Fast Response"]
        Model13B["13B Model: ~9.8GB Memory"] --> Perf13B["Medium Response"]
        Model70B["70B Model: ~41.4GB Memory"] --> Perf70B["Slow Response"]
    end
```

### Optimization Tips

- For NVIDIA GPU users, use the `--with-cuda` flag for significant speed improvements
- M1/M2 Mac users should use the specialized `run-mac.sh` script for Metal acceleration
- Choose a smaller model size if response speed is critical and your hardware is limited
- For deterministic and potentially faster responses, use lower temperature values (0-0.3)

Sources: [README.md:170-220]()

## Troubleshooting

### First Run

On the first run, it takes time for the model to download to the `/models` directory. During this period, you may see output like:

```
llama-gpt-llama-gpt-ui-1 | [INFO wait] Host [llama-gpt-api-13b:8000] not yet available...
```

This is normal. Once the model has been downloaded and loaded, you'll see:

```
llama-gpt-ui_1 | ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### Common Issues

- **Slow response times**: Check if you're using a model that's too large for your hardware
- **Out of memory errors**: Switch to a smaller model or ensure your system has enough RAM
- **No response from API**: Make sure both the API and UI services are running correctly

To stop LlamaGPT, press `Ctrl + C` in the terminal where it's running.

Sources: [README.md:130-142]()

---

# Page: Web UI Usage

# Web UI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [run-mac.sh](run-mac.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



This document describes how to use the LlamaGPT Web User Interface. The Web UI provides a ChatGPT-like chat interface for interacting with Llama 2 and Code Llama models while ensuring all data remains on your device for complete privacy.

For information about the API interface, see [API Reference](#5.2). For performance optimization guidance, see [Performance Optimization](#5.3).

## Accessing the Web UI

After deploying LlamaGPT using any of the supported methods (umbrelOS, M1/M2 Mac, Docker, or Kubernetes), the Web UI is accessible at `http://localhost:3000` in your web browser.

```mermaid
sequenceDiagram
    actor User
    participant WebUI as "Web UI (localhost:3000)"
    participant API as "LlamaGPT API (localhost:3001)"
    participant Model as "Language Model"
    
    User->>WebUI: Access in browser
    WebUI->>API: Check API status
    API->>Model: Load model (if not loaded)
    Model-->>API: Model ready
    API-->>WebUI: API ready
    WebUI-->>User: Display chat interface
```

Sources: [README.md:93](), [README.md:123](), [README.md:139-142]()

## Supported Models

The Web UI works with the following models, which are selected at deployment time:

| Model Type | Sizes | Use Case |
|------------|-------|----------|
| Llama 2 | 7B, 13B, 70B | General-purpose conversation |
| Code Llama | 7B, 13B, 34B | Programming and code-related tasks |

Sources: [README.md:56-66](), [ui/types/openai.ts:10-133]()

## Chat Interface Overview

The LlamaGPT Web UI provides an intuitive chat interface:

```mermaid
graph TD
    subgraph "LlamaGPT Web UI"
        A["WebUIComponents"] --> B["ChatHistory"]
        A --> C["MessageInput"]
        A --> D["Controls"]
        
        B --> B1["AIResponses"]
        B --> B2["UserMessages"]
        
        C --> C1["TextInputField"]
        C --> C2["SendButton"]
        
        D --> D1["NewChatOption"]
    end
```

Sources: [README.md:9](), [README.md:51-53]()

## Using the Chat Interface

### Starting a Conversation

1. Navigate to `http://localhost:3000` in your web browser
2. Wait for the UI to connect to the backend API (this may take a moment while the model loads)
3. Type your message in the input field at the bottom of the screen
4. Press Enter or click the Send button to submit your message
5. The AI model will process your message and stream its response back to you in real-time

### Continuing the Conversation

The model maintains context of your conversation, allowing for follow-up questions and a coherent dialogue. Simply type your next message after receiving a response to continue the conversation.

### Message Format

The AI's responses support various formatting options:

- Plain text for general information
- Markdown formatting for structured content
- Code blocks with syntax highlighting (especially when using Code Llama models)
- Lists, tables, and other formatted elements

Sources: [run-mac.sh:159-160](), [docker-compose-mac.yml:15](), [README.md:51-53]()

## Model Behavior and System Prompts

The model's behavior is influenced by the system prompt, which provides initial instructions to the language model. The default system prompts are:

- For Code Llama models: `You are a helpful coding assistant. Use markdown when responding with code.`
- For other models: `You are a helpful and friendly AI assistant. Respond very concisely and use markdown if responding with code.`

These prompts guide how the AI interprets your requests and formats its responses.

Sources: [run-mac.sh:159-160](), [docker-compose-mac.yml:15](), [docker-compose-gguf.yml:35]()

## Interaction Flow

The typical user interaction flow when using the LlamaGPT Web UI:

```mermaid
flowchart TD
    A["Access localhost:3000"] --> B["OpenAIModelID.LLAMA_7B_CHAT_GGMLV3_Q4_0"]
    B --> C["startNewChat"]
    C --> D["sendMessage"]
    D --> E["streamResponse"]
    E --> |"Continue conversation"| D
    E --> |"Start new topic"| C
```

Sources: [README.md:93](), [README.md:123](), [ui/types/openai.ts:16-30]()

## Performance Expectations

The responsiveness of the Web UI depends on several factors:

| Factor | Impact |
|--------|--------|
| Model size | Larger models (70B, 34B) are slower than smaller ones (7B) |
| Hardware capabilities | More CPU cores, RAM, and GPU acceleration improve performance |
| Query complexity | Complex or long queries take more time to process |
| Context window | Longer conversation history requires more processing |

For example, on an M1 Max MacBook Pro, you can expect approximately:
- 54 tokens/sec with Llama 2 7B
- 20 tokens/sec with Llama 2 13B
- 4.8 tokens/sec with Llama 2 70B

For detailed performance benchmarks and optimization tips, see [Performance Optimization](#5.3).

Sources: [README.md:176-221]()

## First-Time Use Considerations

When using LlamaGPT for the first time:

1. The model file may need to be downloaded (can be several GB)
2. You may see messages like `[INFO wait] Host [llama-gpt-api-13b:8000] not yet available...` while the API initializes
3. Once the model is loaded, you'll see a message like `ready - started server on 0.0.0.0:3000, url: http://localhost:3000`
4. Then you can access the Web UI and begin chatting

Sources: [README.md:130-142]()

## Troubleshooting

If you encounter issues with the Web UI:

1. Ensure the model has finished downloading and loading
2. Check that your system meets the minimum requirements for the model size
3. Verify the API service is running properly
4. For Docker deployments, check the container logs for error messages

For persistent issues, try using a smaller model as they require less computational resources.

Sources: [README.md:130-142](), [README.md:176-221]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This page provides detailed documentation for the OpenAI-compatible API provided by LlamaGPT. The API allows developers to integrate LlamaGPT's language model capabilities into external applications using a familiar interface compatible with OpenAI's API structure. For information about using the web UI instead, see [Web UI Usage](#5.1).

## API Overview

LlamaGPT provides an OpenAI-compatible API endpoint that allows applications to interact with the underlying language models (Llama 2, Code Llama) without using the web interface. This API mimics the structure and behavior of OpenAI's API, making it easy to switch existing applications from cloud-based services to this self-hosted alternative.

```mermaid
graph TD
    subgraph "LlamaGPT API Architecture"
        Client["External Client\n(Any Application)"]
        API["OpenAI-compatible API\n(localhost:3001)"]
        LlamaCPP["llama.cpp Python Bindings\n(Model Processing)"]
        Model["Language Model\n(Loaded from /models)"]
        
        Client -->|"HTTP Requests"| API
        API -->|"Inference Requests"| LlamaCPP
        LlamaCPP -->|"Token Generation"| Model
        Model -->|"Generated Text"| LlamaCPP
        LlamaCPP -->|"Response"| API
        API -->|"HTTP Response"| Client
    end
```

Sources: [README.md:167-169](), [docker-compose.yml:4-20]()

## API Access

The API is accessible at `http://localhost:3001` when LlamaGPT is running. Interactive API documentation is available at `http://localhost:3001/docs`, which provides a Swagger UI for exploring and testing the API endpoints.

### Authentication

The API uses API key authentication similar to OpenAI's API, but the key value itself is not validated for security purposes since this is intended for local use only. When connecting to the API, provide any string as the API key in the `Authorization` header:

```
Authorization: Bearer sk-XXXXXXXXXXXXXXXXXXXX
```

This authentication system is purely for compatibility with existing OpenAI API clients and does not provide actual security controls.

Sources: [README.md:167-169](), [docker-compose.yml:32]()

## API Endpoints

The LlamaGPT API implements the following key endpoints from the OpenAI API:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/chat/completions` | POST | Generate a model response for the given conversation |
| `/v1/completions` | POST | Legacy endpoint for text completion (not recommended for chat) |
| `/v1/models` | GET | List available models |

### Models Endpoint

The `/v1/models` endpoint returns information about the currently loaded model.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "LlamaGPT API"
    participant LlamaCPP as "llama.cpp Module"
    
    Client->>API: GET /v1/models
    API->>LlamaCPP: Query loaded model
    LlamaCPP-->>API: Model information
    API-->>Client: JSON response with model details
```

Sources: [docker-compose.yml:14-15]()

## Chat Completions API

The primary endpoint for chat interactions is `/v1/chat/completions`. This endpoint accepts a conversation in the format of an array of messages and returns the model's response.

### Request Format

```json
{
  "model": "gpt-3.5-turbo",  // Model identifier (ignored, LlamaGPT uses the loaded model)
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Hello, how are you?"
    }
  ],
  "temperature": 0.7,
  "top_p": 1.0,
  "stream": false,
  "max_tokens": 500
}
```

### Response Format

```json
{
  "id": "cmpl-123abc",
  "object": "chat.completion",
  "created": 1677858242,
  "model": "/models/llama-2-7b-chat.bin",
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Hello! I'm doing well. How can I assist you today?"
      },
      "index": 0,
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 25,
    "completion_tokens": 16,
    "total_tokens": 41
  }
}
```

Sources: [README.md:167-169]()

## Streaming Responses

For long responses, streaming mode can be more user-friendly as it returns tokens as they are generated rather than waiting for the entire response. Set `stream: true` in your request to use streaming mode.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "LlamaGPT API"
    participant LlamaCPP as "llama.cpp Module"
    participant Model as "Language Model"
    
    Client->>API: POST /v1/chat/completions (stream=true)
    API->>LlamaCPP: Process conversation
    LlamaCPP->>Model: Generate tokens
    loop For each generated token
        Model-->>LlamaCPP: Return token
        LlamaCPP-->>API: Token
        API-->>Client: Server-Sent Event with token
    end
    API-->>Client: Stream complete
```

Sources: [README.md:167-169]()

## Request Parameters

The API supports the following parameters for customizing generation behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 0.7 | Controls randomness in generation (0.0 = deterministic, 1.0 = creative) |
| `top_p` | float | 1.0 | Nucleus sampling parameter; keep the most likely tokens with combined probability top_p |
| `max_tokens` | integer | 500 | Maximum number of tokens to generate |
| `stream` | boolean | false | Whether to stream back partial progress |
| `stop` | string or array | null | Up to 4 sequences where the API will stop generating |
| `frequency_penalty` | float | 0.0 | Penalty for repeating tokens |
| `presence_penalty` | float | 0.0 | Penalty for new tokens based on their presence in text so far |

These parameters work similarly to their OpenAI API counterparts, providing control over the generation process.

Sources: [README.md:167-169]()

## API Client Examples

### Python Example

```python
import requests

API_URL = "http://localhost:3001/v1/chat/completions"
API_KEY = "sk-XXXXXXXXXXXXXXXXXXXX"  # Any string works as the API key

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

data = {
    "model": "gpt-3.5-turbo",  # Model name is ignored, using loaded model
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What are the main features of LlamaGPT?"}
    ],
    "temperature": 0.7,
    "max_tokens": 500
}

response = requests.post(API_URL, headers=headers, json=data)
print(response.json()["choices"][0]["message"]["content"])
```

### JavaScript Example

```javascript
async function callLlamaGPT() {
    const response = await fetch('http://localhost:3001/v1/chat/completions', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer sk-XXXXXXXXXXXXXXXXXXXX'
        },
        body: JSON.stringify({
            model: 'gpt-3.5-turbo',
            messages: [
                {role: 'system', content: 'You are a helpful assistant.'},
                {role: 'user', content: 'Explain how LlamaGPT works.'}
            ],
            temperature: 0.7,
            max_tokens: 500
        })
    });
    
    const data = await response.json();
    console.log(data.choices[0].message.content);
}
```

Sources: [README.md:167-169]()

## Streaming Example (Python)

```python
import requests
import sseclient
import json

API_URL = "http://localhost:3001/v1/chat/completions"
API_KEY = "sk-XXXXXXXXXXXXXXXXXXXX"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "text/event-stream"
}

data = {
    "model": "gpt-3.5-turbo",
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Write a short story about AI."}
    ],
    "temperature": 0.7,
    "max_tokens": 500,
    "stream": True
}

response = requests.post(API_URL, headers=headers, json=data, stream=True)
client = sseclient.SSEClient(response)

for event in client.events():
    if event.data != "[DONE]":
        chunk = json.loads(event.data)
        if len(chunk["choices"]) > 0:
            content = chunk["choices"][0]["delta"].get("content", "")
            print(content, end="", flush=True)
```

Sources: [README.md:167-169]()

## Implementation Details

The API is implemented using the llama-cpp-python package, which provides Python bindings for the llama.cpp library. This enables direct integration with the Llama 2 and Code Llama models using a FastAPI-based web server that exposes an OpenAI-compatible API.

```mermaid
graph TD
    subgraph "Technical Implementation"
        docker["Docker Container\n(llama-cpp-python)"]
        fastapi["FastAPI Server\n(OpenAI API Compatible)"]
        llamacpp["llama.cpp Library\n(C++ Inference Engine)"]
        model["Model File\n(/models volume)"]
        
        docker -->|"Hosts"| fastapi
        fastapi -->|"Uses"| llamacpp
        llamacpp -->|"Loads"| model
    end
```

Sources: [docker-compose.yml:5-6](), [docker-compose.yml:11-20]()

## Configuration

The API service is configured through environment variables in the Docker Compose configuration:

| Environment Variable | Description |
|----------------------|-------------|
| `MODEL` | Path to the model file, e.g., `/models/llama-2-7b-chat.bin` |
| `MODEL_DOWNLOAD_URL` | URL to download the model if not present |
| `N_GQA` | Number of group-query attention heads (model-specific parameter) |
| `USE_MLOCK` | When set to 1, locks the model in memory to prevent swapping |

Sources: [docker-compose.yml:14-17]()

## Performance Considerations

The API's performance is directly tied to the underlying hardware capabilities and the size of the model being used. For detailed information about performance optimization and benchmarks, see [Performance Optimization](#5.3).

Key factors affecting API performance:

1. Model size (7B, 13B, 70B parameters)
2. Hardware capabilities (CPU, GPU, RAM)
3. Batch size and context length
4. GPU acceleration (if available)

Sources: [README.md:170-221](), [docker-compose.yml:18-19]()

## Limitations

1. Unlike OpenAI's API, LlamaGPT can only serve one model at a time. The model is specified at startup through environment variables.
2. Some parameters accepted by the API might not have an effect, as they are included primarily for compatibility with OpenAI client libraries.
3. Function calling and tool use capabilities available in newer OpenAI models are not supported.

Sources: [docker-compose.yml:14-15](), [README.md:167-169]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cuda/ggml.Dockerfile](cuda/ggml.Dockerfile)
- [cuda/gguf.Dockerfile](cuda/gguf.Dockerfile)
- [cuda/run.sh](cuda/run.sh)
- [docker-compose-cuda-ggml.yml](docker-compose-cuda-ggml.yml)
- [docker-compose-cuda-gguf.yml](docker-compose-cuda-gguf.yml)
- [docker-compose-gguf.yml](docker-compose-gguf.yml)
- [docker-compose-mac.yml](docker-compose-mac.yml)
- [run-mac.sh](run-mac.sh)
- [run.sh](run.sh)
- [ui/no-wait.Dockerfile](ui/no-wait.Dockerfile)
- [ui/types/openai.ts](ui/types/openai.ts)

</details>



This page provides guidance on optimizing the performance of LlamaGPT for different hardware configurations and deployment scenarios. It covers hardware considerations, model selection, configuration parameters, and deployment-specific optimizations to help you achieve the best performance from your LlamaGPT installation.

For information about general usage of the web UI, see [Web UI Usage](#5.1). For API reference documentation, see [API Reference](#5.2).

## Hardware Requirements and Considerations

LlamaGPT's performance is heavily dependent on your hardware configuration. Different models have different hardware requirements to run efficiently.

```mermaid
flowchart TD
    subgraph "Hardware Components"
        CPU["CPU"]
        RAM["RAM"]
        GPU["GPU (Optional)"]
    end
    
    subgraph "Performance Factors"
        ModelSize["Model Size"]
        BatchSize["Batch Size"]
        ThreadCount["Thread Count"]
        ContextWindow["Context Window"]
        GPULayers["GPU Layer Offloading"]
    end
    
    CPU --> TokenGeneration["Token Generation Speed"]
    RAM --> ModelLoading["Model Loading"]
    GPU --> Acceleration["Inference Acceleration"]
    
    ModelSize --> RAMRequirement["RAM Requirement"]
    ModelSize --> ProcessingLoad["Processing Load"]
    BatchSize --> MemoryUsage["Memory Usage"]
    ThreadCount --> CPUUtilization["CPU Utilization"]
    ContextWindow --> MemoryFootprint["Memory Footprint"]
    GPULayers --> GPUMemoryUsage["GPU Memory Usage"]
    
    RAMRequirement --> ModelLoading
    ProcessingLoad --> TokenGeneration
    MemoryUsage --> ModelLoading
    CPUUtilization --> TokenGeneration
    MemoryFootprint --> ModelLoading
    GPUMemoryUsage --> Acceleration
```

Sources: [README.md:175-203](). [run-mac.sh:118-131](). [cuda/run.sh:36-60]().

### CPU Requirements

CPU performance directly impacts inference speed. Key factors:

- **Core count**: More cores allow for higher `n_threads` settings
- **Clock speed**: Higher clock speeds yield faster token generation
- **Architecture**: Newer architectures generally perform better

The `n_threads` parameter in both [run-mac.sh:119]() and [cuda/run.sh:40]() is set based on available CPU cores, typically to the total number of logical cores minus 2 (to leave resources for other system processes).

### RAM Requirements

The following table shows minimum RAM requirements for different models:

| Model | Size | Minimum RAM | Recommended RAM |
|-------|------|-------------|----------------|
| Llama 2 | 7B | 6.29GB | 8GB+ |
| Llama 2 | 13B | 9.82GB | 16GB+ |
| Llama 2 | 70B | 41.37GB | 64GB+ |
| Code Llama | 7B | 6.74GB | 8GB+ |
| Code Llama | 13B | 10.56GB | 16GB+ |
| Code Llama | 34B | 22.72GB | 32GB+ |

Insufficient RAM leads to swapping, which dramatically reduces performance. The `USE_MLOCK` environment variable (set to 1 in all deployment configurations) prevents the model from being swapped to disk.

Sources: [README.md:58-66](). [docker-compose-gguf.yml:17-18](). [docker-compose-cuda-ggml.yml:17-18](). [docker-compose-cuda-gguf.yml:17-18]().

### GPU Acceleration

GPU acceleration can significantly improve performance for systems with compatible hardware:

- **NVIDIA GPUs**: Supported through CUDA (use `--with-cuda` flag with `run.sh`)
- **Apple Silicon**: M1/M2 Macs support Metal acceleration (built into `run-mac.sh`)

The performance gain from GPU acceleration increases with model size, making it particularly important for larger models (13B, 34B, 70B).

Sources: [README.md:113-121](). [run.sh:92-107](). [cuda/ggml.Dockerfile:16-24](). [cuda/gguf.Dockerfile:16-24](). [run-mac.sh:30-34]().

## Model Selection and Benchmarks

Model selection is a critical performance consideration. Smaller models run faster but may produce lower quality outputs, while larger models provide better quality at the cost of slower generation speed.

```mermaid
graph LR
    subgraph "Model Selection"
        ModelType["Model Type"]
        ModelSize["Model Size"]
    end
    
    subgraph "Performance Metrics"
        GenerationSpeed["Generation Speed"]
        RAMUsage["RAM Usage"]
        OutputQuality["Output Quality"]
    end
    
    ModelType --> GenerationSpeed
    ModelSize --> GenerationSpeed
    ModelSize --> RAMUsage
    ModelType --> OutputQuality
    ModelSize --> OutputQuality
    
    ModelType --> A{{"Model Family"}}
    A -->|"Llama 2"| Llama["General Purpose"]
    A -->|"Code Llama"| Code["Code-Specialized"]
    
    ModelSize --> S{{"Size Options"}}
    S -->|"Smallest"| S7B["7B Parameters"]
    S -->|"Medium"| S13B["13B Parameters"]
    S -->|"Large"| SL["34B/70B Parameters"]
    
    S7B --> FastSpeed["Fastest (11-54 tokens/sec)"]
    S13B --> MediumSpeed["Medium (1.5-25 tokens/sec)"]
    SL --> SlowSpeed["Slowest (1.6-10 tokens/sec)"]
```

Sources: [README.md:176-220](). [run.sh:32-83]().

### Benchmarks

Below are the benchmark results for different model and hardware combinations. These benchmarks can help you choose the right model for your hardware.

#### Llama 2 7B Chat (GGML q4_0)

| Device | Generation Speed |
|--------|------------------|
| M1 Max MacBook Pro (64GB RAM) | 54 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 16.7 tokens/sec |
| Ryzen 5700G 4.4GHz 4c (16 GB RAM) | 11.50 tokens/sec |
| GCP c2-standard-4 vCPU (16 GB RAM) | 4.3 tokens/sec |
| Umbrel Home (16GB RAM) | 2.7 tokens/sec |
| Raspberry Pi 4 (8GB RAM) | 0.9 tokens/sec |

#### Llama 2 13B Chat (GGML q4_0)

| Device | Generation Speed |
|--------|------------------|
| M1 Max MacBook Pro (64GB RAM) | 20 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 8.6 tokens/sec |
| GCP c2-standard-4 vCPU (16 GB RAM) | 2.2 tokens/sec |
| Umbrel Home (16GB RAM) | 1.5 tokens/sec |

#### Llama 2 70B Chat (GGML q4_0)

| Device | Generation Speed |
|--------|------------------|
| M1 Max MacBook Pro (64GB RAM) | 4.8 tokens/sec |
| GCP e2-standard-16 vCPU (64 GB RAM) | 1.75 tokens/sec |
| GCP c2-standard-16 vCPU (64 GB RAM) | 1.62 tokens/sec |

#### Code Llama Models

| Model | Device | Generation Speed |
|-------|--------|------------------|
| Code Llama 7B | M1 Max MacBook Pro (64GB RAM) | 41 tokens/sec |
| Code Llama 13B | M1 Max MacBook Pro (64GB RAM) | 25 tokens/sec |
| Code Llama 34B | M1 Max MacBook Pro (64GB RAM) | 10.26 tokens/sec |

Sources: [README.md:176-220]().

## Deployment-Specific Optimizations

LlamaGPT offers several deployment methods, each with specific optimization options.

```mermaid
flowchart TD
    DeploymentChoice["Deployment Method"]
    DeploymentChoice -->|"Standard CPU"| Docker["Docker"]
    DeploymentChoice -->|"NVIDIA GPU"| CudaDocker["Docker with CUDA"]
    DeploymentChoice -->|"Apple Silicon"| Mac["M1/M2 Mac"]
    DeploymentChoice -->|"Kubernetes"| K8s["Kubernetes"]
    
    Docker --> DockerPerf["Performance: 
    - Memory locking (USE_MLOCK=1)
    - Thread optimization"]
    
    CudaDocker --> CudaPerf["Performance:
    - CUDA GPU acceleration
    - Layer offloading
    - Memory locking"]
    
    Mac --> MacPerf["Performance:
    - Metal GPU acceleration
    - Thread optimization
    - Memory locking"]
    
    K8s --> K8sPerf["Performance:
    - Resource allocation control
    - Node selection"]
    
    Docker --> DockerScript["run.sh"]
    CudaDocker --> DockerCudaScript["run.sh --with-cuda"]
    Mac --> MacScript["run-mac.sh"]
    K8s --> K8sManifests["/deploy/kubernetes manifests"]
```

Sources: [README.md:68-143](). [run.sh:92-107](). [run-mac.sh:118-128]().

### Docker Deployment Optimization

For standard Docker deployment:

1. Use `./run.sh --model <size>` with appropriate model size for your hardware
2. Set appropriate WAIT_TIMEOUT in [run.sh]() if needed (larger models need more time to load)
3. The default configuration includes memory locking (`USE_MLOCK=1`) to prevent swapping

For NVIDIA GPU acceleration:

1. Use `./run.sh --model <size> --with-cuda` to enable CUDA support
2. GPU layer offloading is configured in [cuda/run.sh:45-46](), defaulting to 10 layers
3. CUDA builds use `-DLLAMA_CUBLAS=on` flag during compilation

Sources: [run.sh:92-107](). [docker-compose-cuda-ggml.yml:17-28](). [docker-compose-cuda-gguf.yml:17-28](). [cuda/ggml.Dockerfile:16-24](). [cuda/gguf.Dockerfile:16-24]().

### M1/M2 Mac Optimization

The `run-mac.sh` script includes specific optimizations for Apple Silicon:

1. Metal GPU acceleration via `CMAKE_ARGS="-DLLAMA_METAL=on"`
2. Dynamic thread count calculation: `n_threads=$(($(sysctl -n hw.logicalcpu) - 2))`
3. GPU layer offloading through `n_gpu_layers` parameter (varies by model)
4. Appropriate model format selection (GGML for Llama 2, GGUF for Code Llama)

The number of GPU layers increases with model size to better utilize the GPU:
- 7B models: 1 GPU layer
- 13B models: 2 GPU layers
- 70B/34B models: 3 GPU layers

Sources: [run-mac.sh:118-131](). [run-mac.sh:30-34](). [run-mac.sh:136-178]().

## Configuration Parameters for Performance Tuning

Several key parameters can be adjusted to optimize performance.

### Batch Size (`n_batch`)

The batch size determines how many tokens are processed in parallel during inference:

- Default is 2096 for systems with sufficient RAM
- Reduced to 1024 on systems with less than 8GB RAM
- Larger values can improve throughput but require more memory
- Set in [run-mac.sh:125]() and [cuda/run.sh:50-53]()

### Thread Count (`n_threads`)

Controls how many CPU threads are used for computation:

- Typically set to the number of available CPU cores minus 2
- Set in [run-mac.sh:119]() and [cuda/run.sh:40]()
- Allows some CPU resources to remain available for other system processes

### Context Window (`n_ctx`)

Defines the maximum number of tokens considered during generation:

- Default is 4096 tokens for most models
- Increased to 8192 for Code Llama models
- Larger values require more memory
- Set in [run-mac.sh:122]() and [cuda/run.sh:43]()

### GPU Layer Offloading (`n_gpu_layers`)

Controls how many model layers are offloaded to the GPU:

- For M1/M2 Macs: set based on model size (1-3 layers)
- For NVIDIA GPUs: set to 10 layers by default
- Optimal value depends on GPU memory and model size
- Set in [run-mac.sh:128]() and [cuda/run.sh:46]()

### Memory Locking

The `USE_MLOCK=1` environment variable prevents the model from being swapped to disk:

- Enabled by default in all Docker compose files
- Requires `IPC_LOCK` capability (automatically added in Docker compose files)
- Critical for performance, especially for larger models

Sources: [docker-compose-gguf.yml:17-19](). [docker-compose-cuda-ggml.yml:17-21](). [docker-compose-cuda-gguf.yml:17-21]().

## Troubleshooting Performance Issues

If you encounter performance issues, consider the following:

1. **Insufficient RAM**: Check if system RAM meets the requirements for your chosen model. Use a smaller model if necessary.

2. **Slow inference**: 
   - For CPU-only deployments, consider using a smaller model or adding GPU acceleration
   - Verify thread count is appropriate for your CPU
   - Consider adjusting batch size

3. **GPU memory errors**:
   - Reduce the number of GPU layers
   - Use a smaller model
   - Ensure your GPU has sufficient memory

4. **Long startup times**:
   - Large models take longer to load initially
   - Increase the `WAIT_TIMEOUT` parameter in Docker compose files
   - The first-time download of model files may take considerable time

Sources: [README.md:130-142](). [run.sh:42-56]().

## Performance Comparison of Model Formats

LlamaGPT supports both GGML and GGUF model formats:

| Format | Used For | Supported Since | Features |
|--------|----------|----------------|----------|
| GGML | Llama 2 models | Initial release | Established format, wide compatibility |
| GGUF | Code Llama models | Later updates | Newer format, potentially better performance |

The system automatically selects the appropriate llama-cpp-python version based on the model format:
- GGML models use version 0.1.78
- GGUF models use version 0.1.80

Sources: [run-mac.sh:133-199](). [docker-compose-gguf.yml:5-6]().