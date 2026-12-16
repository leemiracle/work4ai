<!-- source: DeepWiki mcp.deepwiki.com · repo getumbrel/llama-gpt · page 4 Development and Contribution · fetched 2026-11-19 -->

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

