<!-- source: DeepWiki mcp.deepwiki.com · repo getumbrel/llama-gpt · page 2 Installation and Deployment · fetched 2026-11-19 -->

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

