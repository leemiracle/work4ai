<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 1 OpenLLM Overview · fetched 2026-11-19 -->

# OpenLLM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



OpenLLM is a framework for self-hosting Large Language Models (LLMs) that enables developers to run open-source LLMs or custom models with minimal setup. This document provides a high-level overview of OpenLLM, its core features, architecture, and deployment options. For details about specific CLI commands, see [Command Line Interface](#3), and for information about deployment specifics, see [Deployment](#4).

## What is OpenLLM?

OpenLLM is a Python-based tool developed by the BentoML team that simplifies the process of running, serving, and deploying large language models. It allows developers to serve any supported open-source LLM (like Llama 3.3, Qwen2.5, Phi3) as OpenAI-compatible APIs with a single command, providing a consistent interface for interacting with different models.

**Key Purposes:**
- Simplify LLM deployment and serving
- Provide OpenAI-compatible APIs for various open-source LLMs
- Enable local and cloud-based deployment options
- Support custom model repositories

Sources: [README.md:1-13](), [pyproject.toml:1-4]()

## Core Features

OpenLLM provides several key features that make it a powerful tool for LLM deployment:

| Feature | Description |
|---------|-------------|
| OpenAI-compatible API | Serves models with API endpoints compatible with OpenAI's interface |
| Built-in Chat UI | Web-based interface for interacting with models at `/chat` endpoint |
| CLI interface | Command-line tools for model management, serving, and deployment |
| Model repository system | Support for default and custom model repositories |
| Local and cloud deployment | Options for running models locally or in BentoCloud |
| Virtual environment management | Automatic handling of model dependencies |

Sources: [README.md:13-18](), [README.md:120-123](), [README.md:133-139](), [README.md:172-175]()

## System Architecture

OpenLLM is built on top of BentoML, a unified model serving framework, and integrates various components to provide a seamless experience for working with LLMs.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["OpenLLM CLI Commands"]
        WebUI["Web Chat UI"]
        APII["OpenAI-compatible API"]
    end

    subgraph "Core Components"
        ModelMgmt["Model Management"]
        RepoMgmt["Repository Management"]
        Deployment["Deployment System"]
        VEnvMgmt["Virtual Environment Management"]
    end

    subgraph "Infrastructure"
        BentoMLService["BentoML Service"]
        InferenceEngine["LLM Inference Engine (vLLM)"]
        ModelSources["Model Sources<br>(HuggingFace, XetHub)"]
    end

    CLI --> ModelMgmt
    CLI --> RepoMgmt
    CLI --> Deployment
    CLI --> VEnvMgmt
    
    ModelMgmt --> ModelSources
    ModelMgmt --> BentoMLService
    RepoMgmt --> ModelSources
    
    Deployment --> BentoMLService
    BentoMLService --> InferenceEngine
    BentoMLService --> WebUI
    BentoMLService --> APII
    
    VEnvMgmt --> BentoMLService
```

The architecture consists of three main layers:
1. **User Interfaces**: The CLI, Web UI, and OpenAI-compatible API for interacting with the system
2. **Core Components**: Model management, repository management, deployment, and virtual environment management
3. **Infrastructure**: BentoML service, inference engines, and model sources

Sources: [README.md:133-151](), [pyproject.toml:32-48]()

### Command Flow

```mermaid
flowchart LR
    User([User]) --> Commands

    subgraph "Commands"
        Hello["openllm hello<br>(Interactive Exploration)"]
        Serve["openllm serve<br>(Local Model Serving)"]
        Run["openllm run<br>(CLI Chat Interface)"]
        Deploy["openllm deploy<br>(Cloud Deployment)"]
        Model["openllm model<br>(Model Management)"]
        Repo["openllm repo<br>(Repository Management)"]
    end
    
    subgraph "Processes"
        ModelResolution["Model Resolution"]
        EnvSetup["Environment Setup"]
        ServerStart["Server Initialization"]
        ChatSession["Chat Session"]
        CloudDeploy["BentoCloud Deployment"]
        RepoManagement["Repository Management"]
    end
    
    Hello --> ChatSession
    Serve --> ModelResolution --> EnvSetup --> ServerStart
    Run --> ModelResolution --> EnvSetup --> ChatSession
    Deploy --> ModelResolution --> EnvSetup --> CloudDeploy
    Model --> ModelResolution
    Repo --> RepoManagement
```

The command flow diagram illustrates how user commands trigger various processes in the OpenLLM system. All model-related commands (`serve`, `run`, `deploy`) share the common steps of model resolution and environment setup before performing their specific functions.

Sources: [README.md:17-25](), [README.md:133-139](), [README.md:127-132](), [README.md:254-260]()

## Model Management

OpenLLM uses a repository system to manage the available models. The default repository hosts a collection of pre-configured open-source LLMs, and users can add custom repositories for their own models.

### Supported Models

OpenLLM supports a wide range of state-of-the-art open-source LLMs, including but not limited to:

- Llama 3.1, 3.2, 3.3 (various sizes)
- Gemma2, Gemma3
- Mistral and Mistral-large
- Qwen2.5 and Qwen2.5-coder
- Phi4
- Deepseek
- Pixtral

Each model configuration includes metadata about required hardware, default parameters, and deployment requirements.

Sources: [README.md:28-131]()

### Model Repository System

```mermaid
flowchart TD
    User([User]) --> Commands
    
    subgraph "Commands"
        List["openllm model list"]
        Get["openllm model get <model>:<version>"]
        RepoAdd["openllm repo add <name> <url>"]
        RepoUpdate["openllm repo update"]
    end
    
    subgraph "Repository System"
        DefaultRepo["Default Repository<br>(bentoml/openllm-models)"]
        CustomRepos["Custom Repositories"]
        ModelRegistry["Model Registry<br>(Local Cache)"]
    end
    
    List --> ModelRegistry
    Get --> ModelRegistry
    RepoAdd --> CustomRepos
    RepoUpdate --> DefaultRepo
    RepoUpdate --> CustomRepos
    
    DefaultRepo --> ModelRegistry
    CustomRepos --> ModelRegistry
```

The model repository system manages the catalog of available LLMs. The default repository is hosted at `bentoml/openllm-models` GitHub repository, and users can add custom repositories following the same structure.

Sources: [README.md:134-170]()

## Deployment Workflow

OpenLLM provides two primary deployment options: local deployment and cloud deployment via BentoCloud.

### Local Deployment

```mermaid
sequenceDiagram
    participant User
    participant CLI as OpenLLM CLI
    participant ModelRepo as Model Repository
    participant HF as HuggingFace Hub
    participant Server as BentoML Server
    participant API as OpenAI-compatible API
    
    User->>CLI: openllm serve <model>:<version>
    CLI->>ModelRepo: Resolve model info
    ModelRepo-->>CLI: Return model configuration
    
    alt Model not downloaded
        CLI->>HF: Download model weights
        HF-->>CLI: Return model weights
    end
    
    CLI->>CLI: Set up virtual environment
    CLI->>Server: Initialize BentoML server
    Server->>API: Expose OpenAI-compatible API
    
    Note over Server,API: Server running at http://localhost:3000
    
    User->>API: Make API requests
    API->>Server: Process requests
    Server-->>API: Return responses
    API-->>User: Return generated text
```

Local deployment uses the `openllm serve` command to start a server on the local machine. The server exposes an OpenAI-compatible API and a web-based chat interface.

Sources: [README.md:133-151](), [README.md:120-124]()

### Cloud Deployment

```mermaid
sequenceDiagram
    participant User
    participant CLI as OpenLLM CLI
    participant ModelRepo as Model Repository
    participant BentoCloud as BentoCloud
    participant API as OpenAI-compatible API
    
    User->>CLI: openllm deploy <model>:<version>
    CLI->>ModelRepo: Resolve model info
    ModelRepo-->>CLI: Return model configuration
    
    CLI->>CLI: Prepare Bento package
    CLI->>BentoCloud: Deploy to BentoCloud
    
    BentoCloud->>BentoCloud: Provision infrastructure
    BentoCloud->>BentoCloud: Deploy model
    BentoCloud->>API: Expose OpenAI-compatible API
    
    BentoCloud-->>CLI: Return deployment information
    CLI-->>User: Display deployment info
    
    User->>API: Make API requests to cloud endpoint
    API->>BentoCloud: Process requests
    BentoCloud-->>API: Return responses
    API-->>User: Return generated text
```

Cloud deployment uses the `openllm deploy` command to deploy the model to BentoCloud, which provides additional features such as autoscaling and observability.

Sources: [README.md:254-267]()

## Integration with Client Applications

OpenLLM's OpenAI-compatible API allows it to be used with various client libraries and applications that support the OpenAI API format.

### Example Integrations

- **OpenAI Python Client**: Can be configured to use OpenLLM's API with minimal changes
- **LlamaIndex**: Can use OpenLLM as a backend for retrieval-augmented generation
- **LangChain**: Can integrate with OpenLLM for building language model applications
- **Custom Applications**: Can make standard HTTP requests to the API endpoints

The standard API format ensures compatibility with a wide range of tools in the LLM ecosystem.

Sources: [README.md:158-118]()

## Technical Implementation

OpenLLM is built on several key technologies:

1. **BentoML**: The underlying framework for model serving
2. **vLLM**: Production-level LLM inference backend for efficient text generation
3. **Hugging Face Transformers**: Library for model implementation and compatibility
4. **Uv**: Fast Python package installer for model requirements

### Dependencies and Requirements

The core dependencies of OpenLLM include:

- BentoML (1.4.8): For model serving infrastructure
- Typer, Questionary: For CLI interface
- YAML and JSON processing libraries
- Hugging Face Hub & XET: For model access
- OpenAI SDK: For API compatibility
- Virtual environment management tools

The project supports Python 3.9 and above, with specific optimizations for different CUDA versions.

Sources: [pyproject.toml:32-48](), [pyproject.toml:8-31]()

## Community and Contributing

OpenLLM is an open-source project maintained by the BentoML team. The project welcomes contributions of various types, including:

- Bug reports and feature requests
- Code contributions and pull requests
- Documentation improvements
- New model additions to the default repository

Sources: [README.md:270-291]()

---

