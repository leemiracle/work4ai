<!-- source: DeepWiki mcp.deepwiki.com · repo getumbrel/llama-gpt · page 1 Overview · fetched 2026-11-19 -->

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

