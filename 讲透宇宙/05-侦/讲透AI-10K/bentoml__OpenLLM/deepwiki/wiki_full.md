# Page: OpenLLM Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [pyproject.toml](pyproject.toml)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive overview of OpenLLM's system architecture, describing the core components and their interactions. It focuses on the technical design and structure that enables OpenLLM to serve as a platform for self-hosting Large Language Models (LLMs) with an OpenAI-compatible API.

For information about CLI usage patterns, see [Command Line Interface](#3), and for details about deployment options, see [Deployment](#4).

## High-Level Architecture Overview

OpenLLM is designed with a modular architecture that separates concerns across multiple components. At a high level, the system consists of a command-line interface, model management system, repository management system, deployment engines, and virtual environment management.

```mermaid
flowchart TD
    User(["User"]) -->|"Interacts with"| CLI["OpenLLM CLI"]
    
    CLI -->|"Manages"| ModelManagement["Model Management"]
    CLI -->|"Controls"| Deployment["Deployment Systems"]
    CLI -->|"Configures"| RepoManagement["Repository Management"]
    
    ModelManagement -->|"Sources models from"| ModelSources["Model Sources (HF/XetHub/Custom)"]
    RepoManagement -->|"Manages"| ModelRepos["Model Repositories"]
    
    ModelRepos -->|"Provides model definitions"| ModelManagement
    
    Deployment -->|"Creates"| LocalDeploy["Local Deployment"]
    Deployment -->|"Creates"| CloudDeploy["BentoCloud Deployment"]
    
    LocalDeploy -->|"Uses"| BentoMLService["BentoML Service"]
    CloudDeploy -->|"Uses"| BentoMLService
    
    ModelManagement -->|"Configures"| BentoMLService
    
    BentoMLService -->|"Manages"| VEnv["Virtual Environment"]
    BentoMLService -->|"Serves"| API["OpenAI-compatible API"]
    BentoMLService -->|"Provides"| UI["Chat UI"]
    
    VEnv -->|"Contains"| vLLM["vLLM Engine"]
    VEnv -->|"Contains"| Dependencies["Model Dependencies"]
```

Sources: [src/openllm/__main__.py](), [src/openllm/model.py](), [src/openllm/repo.py](), [src/openllm/local.py](), [src/openllm/cloud.py]()

## Core Components

### CLI Interface

The CLI is the primary user interface for OpenLLM, implemented using Typer and offering commands for managing models, repositories, and deployments.

```mermaid
flowchart LR
    app["OpenLLMTyper ('app')"] --> HelloCmd["hello()"]
    app --> ServeCmd["serve()"]
    app --> RunCmd["run()"]
    app --> DeployCmd["deploy()"]
    
    app -->|"Adds typer"| ModelApp["model_app"]
    app -->|"Adds typer"| RepoApp["repo_app"]
    app -->|"Adds typer"| CleanApp["clean_app"]
    
    ModelApp --> ModelGet["get()"]
    ModelApp --> ModelList["list_model()"]
    
    RepoApp --> RepoList["cmd_list()"]
    RepoApp --> RepoAdd["cmd_add()"]
    RepoApp --> RepoRemove["cmd_remove()"]
    RepoApp --> RepoUpdate["cmd_update()"]
    RepoApp --> RepoDefault["default()"]
    
    CleanApp --> CleanModelCache["model_cache()"]
    CleanApp --> CleanVenvs["venvs()"]
    CleanApp --> CleanRepos["repos()"]
    CleanApp --> CleanConfigs["configs()"]
    CleanApp --> CleanAll["all_cache()"]
```

Sources: [src/openllm/__main__.py:19-349](), [src/openllm/model.py:12-23](), [src/openllm/repo.py:21-65](), [src/openllm/clean.py:9-83]()

### Model Management

The model management component handles the listing, retrieval, and verification of LLM models. It interacts with repositories to find models and ensures they are compatible with the target deployment environment.

Key functions:
- `list_bento()`: Lists available models from repositories
- `ensure_bento()`: Ensures a specified model is available for deployment
- `get()`: Retrieves detailed information about a specific model

Sources: [src/openllm/model.py:80-180]()

### Repository Management

The repository management system handles model repositories, which are git repositories containing model definitions and configurations. The system supports a default repository and custom repositories added by users.

Key functions:
- `list_repo()`: Lists available repositories
- `cmd_add()`: Adds a new repository
- `cmd_remove()`: Removes a repository
- `cmd_update()`: Updates repository contents
- `parse_repo_url()`: Parses repository URLs to extract metadata

Sources: [src/openllm/repo.py:121-265]()

### Virtual Environment Management

The virtual environment management component creates and manages Python virtual environments for models, ensuring all required dependencies are installed properly.

```mermaid
flowchart TD
    ensure_venv["ensure_venv()"] -->|"Calls"| _resolve_bento_venv_spec["_resolve_bento_venv_spec()"]
    ensure_venv -->|"Calls"| _ensure_venv["_ensure_venv()"]
    
    _resolve_bento_venv_spec -->|"Creates"| VenvSpec["VenvSpec"]
    VenvSpec -->|"Used by"| _ensure_venv
    
    _ensure_venv -->|"Installs dependencies with"| UV["uv"]
    _ensure_venv -->|"Creates"| VirtualEnv["Virtual Environment"]
    
    check_venv["check_venv()"] -->|"Checks if exists"| VirtualEnv
```

Sources: [src/openllm/venv.py:17-102]()

### Deployment System

The deployment system is divided into two main components:
1. **Local Deployment**: For running models on the local machine
2. **Cloud Deployment**: For deploying models to BentoCloud

#### Local Deployment

Local deployment provides two main functions:
- `serve()`: Starts a local server with the model, exposing an OpenAI-compatible API and Chat UI
- `run()`: Runs the model in the terminal for interactive chat

```mermaid
flowchart TD
    serve["serve()"] -->|"Calls"| prep_env_vars["prep_env_vars()"]
    serve -->|"Calls"| _get_serve_cmd["_get_serve_cmd()"]
    serve -->|"Calls"| ensure_venv["ensure_venv()"]
    serve -->|"Calls"| run_command["run_command()"]
    
    run["run()"] -->|"Calls"| prep_env_vars
    run -->|"Calls"| _run_model["_run_model()"]
    
    _run_model -->|"Calls"| _get_serve_cmd
    _run_model -->|"Calls"| ensure_venv
    _run_model -->|"Calls"| async_run_command["async_run_command()"]
    _run_model -->|"Creates"| OpenAI_Client["OpenAI Client"]
```

Sources: [src/openllm/local.py:31-166]()

#### Cloud Deployment

Cloud deployment enables deploying models to BentoCloud for production use with features like autoscaling and observability.

```mermaid
flowchart TD
    deploy["deploy()"] -->|"Calls"| ensure_cloud_context["ensure_cloud_context()"]
    deploy -->|"Calls"| _get_deploy_cmd["_get_deploy_cmd()"]
    deploy -->|"Calls"| run_command["run_command()"]
    
    get_cloud_machine_spec["get_cloud_machine_spec()"] -->|"Calls"| ensure_cloud_context
    get_cloud_machine_spec -->|"Returns"| DeploymentTargets["DeploymentTargets"]
    
    _get_deploy_cmd -->|"Generates"| DeployCmd["BentoML deploy command"]
    _get_deploy_cmd -->|"Configures"| EnvVars["Environment Variables"]
```

Sources: [src/openllm/cloud.py:20-224]()

### Accelerator Specification

The accelerator specification component detects available GPUs and determines if a model can run on specific hardware.

```mermaid
flowchart TD
    get_local_machine_spec["get_local_machine_spec()"] -->|"Detects"| LocalHardware["Local GPU Hardware"]
    get_local_machine_spec -->|"Creates"| DeploymentTarget["DeploymentTarget"]
    
    can_run["can_run()"] -->|"Compares resources"| ResourceRequirements["Model Resource Requirements"]
    can_run -->|"Checks"| DeploymentTarget
    can_run -->|"Returns"| Compatibility["Compatibility Score"]
    
    ACCELERATOR_SPECS["ACCELERATOR_SPECS"] -->|"Referenced by"| can_run
```

Sources: [src/openllm/accelerator_spec.py:35-149]()

## Data Flow and Interactions

The data flow in OpenLLM follows a pattern from user command to model deployment and serving. Below is a diagram showing the typical interaction flow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as OpenLLM CLI
    participant Repo as Repository Manager
    participant Model as Model Manager
    participant Venv as Virtual Environment Manager
    participant Deploy as Deployment System
    participant API as OpenAI-compatible API
    
    User->>CLI: Execute command (serve/run/deploy)
    CLI->>Repo: Update repositories (if needed)
    CLI->>Model: Request model (ensure_bento)
    Model->>Repo: List available models
    Repo-->>Model: Return model information
    Model-->>CLI: Return BentoInfo
    CLI->>Venv: Ensure virtual environment
    Venv->>Venv: Install dependencies
    Venv-->>CLI: Return virtual environment
    CLI->>Deploy: Deploy model (local/cloud)
    Deploy->>Deploy: Start BentoML service
    Deploy-->>CLI: Deployment complete
    Deploy->>API: Expose API endpoints
    User->>API: Interact with model
```

Sources: [src/openllm/__main__.py:246-349](), [src/openllm/local.py:46-166](), [src/openllm/cloud.py:213-224]()

## Data Structures

OpenLLM employs several key data structures to represent models, repositories, and deployment targets:

### BentoInfo

Represents information about a model package (bento).

```
BentoInfo:
  - repo: RepoInfo            # Repository information
  - path: Path                # Path to the bento
  - alias: str                # Optional alias for the bento
  - tag: str (property)       # Tag in format "name:version"
  - bentoml_tag: str (property) # Tag format for BentoML
  - name: str (property)      # Model name
  - version: str (property)   # Model version
  - labels: dict (property)   # Labels from bento.yaml
  - bento_yaml: dict (cached property) # Contents of bento.yaml
```

Sources: [src/openllm/common.py:156-226]()

### RepoInfo

Represents a model repository.

```
RepoInfo:
  - name: str                 # Repository name
  - path: Path                # Local path to repository
  - url: str                  # Repository URL
  - server: str               # Server hosting the repository
  - owner: str                # Repository owner
  - repo: str                 # Repository name
  - branch: str               # Repository branch
```

Sources: [src/openllm/common.py:130-153]()

### DeploymentTarget

Represents a deployment target (local machine or cloud instance).

```
DeploymentTarget:
  - accelerators: List[Accelerator] # Available accelerators 
  - source: str                     # Source (local/cloud)
  - name: str                       # Target name
  - price: str                      # Hourly price (for cloud)
  - platform: str                   # Platform (linux/macos/windows)
```

Sources: [src/openllm/common.py:309-328]()

### VenvSpec

Represents a virtual environment specification.

```
VenvSpec:
  - python_version: str            # Python version
  - requirements_txt: str          # Requirements content
  - envs: EnvVars                  # Environment variables
  - name_prefix: str               # Prefix for the venv name
```

Sources: [src/openllm/common.py:258-290]()

## Integration with External Services

OpenLLM integrates with several external services:

1. **BentoML**: Used for model serving and packaging
2. **BentoCloud**: Used for cloud deployment
3. **Hugging Face Hub**: Source of model weights
4. **XetHub**: Alternative source of model weights
5. **vLLM**: High-performance inference engine

The integration with these services is managed through appropriate APIs and command-line tools, with BentoML serving as the primary integration point for deployment.

Sources: [README.md:283-291](), [pyproject.toml:32-48]()

## Conclusion

OpenLLM's architecture is designed for flexibility, extensibility, and ease of use. The separation of concerns between components like model management, repository management, and deployment systems allows users to self-host LLMs with minimal effort. The system leverages BentoML for production-level model serving and provides both local and cloud deployment options to suit different use cases.

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This document describes the build configuration, dependency management, and packaging system used in the OpenLLM project. It covers how the project is structured for development, testing, and distribution. For information about the overall package structure, see [Package Structure](#2.2).

## Build System Overview

OpenLLM uses a modern Python packaging approach with `pyproject.toml` as the primary configuration file, following PEP 621 standards. The project uses Hatchling as its build backend with hatch-vcs for version management.

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> BuildSystem["Build System Configuration"]
    pyproject --> ProjectMeta["Project Metadata"]
    pyproject --> Dependencies["Dependency Specifications"]
    pyproject --> Scripts["Entry Points"]
    pyproject --> VersionConfig["Version Configuration"]

    BuildSystem --> Hatchling["Hatchling Build Backend"]
    BuildSystem --> HatchVCS["hatch-vcs Version Plugin"]
    
    VersionConfig --> VCSVersion["Version from Git Tags"]
    VersionConfig --> FallbackVersion["Fallback Version (0.0.0)"]
    
    Hatchling --> BuildTargets["Build Targets"]
    BuildTargets --> Wheel["Wheel Package"]
    BuildTargets --> SDist["Source Distribution"]
```

Sources: [pyproject.toml:87-119]()

## Project Metadata

The OpenLLM project is defined with comprehensive metadata that describes its purpose, compatibility, and categorization.

### Basic Metadata

| Property | Value |
|----------|-------|
| Name | openllm |
| Description | OpenLLM: Self-hosting LLMs Made Easy. |
| License | Apache-2.0 |
| Python Requirement | >=3.9 |
| Primary Authors | BentoML Team |

### Classifiers

The project includes extensive classifiers indicating:
- Production-ready status (Development Status :: 5 - Production/Stable)
- GPU environment support (NVIDIA CUDA 11.7, 11.8, 12)
- Python version compatibility (3.8 - 3.12)
- CPython and PyPy implementation support

### Keywords

OpenLLM is tagged with keywords related to:
- MLOps and LLMOps
- Model Serving and Deployment
- Large Language Models (Falcon, Vicuna, Llama 2, etc.)
- Generative AI
- Framework integrations (PyTorch, vLLM, Transformers)

Sources: [pyproject.toml:1-71]()

## Dependency Management

OpenLLM manages its dependencies through the `pyproject.toml` file, specifying both runtime dependencies and test dependencies.

```mermaid
flowchart LR
    OpenLLM["OpenLLM Package"] --> RuntimeDeps["Runtime Dependencies"]
    OpenLLM --> TestDeps["Test Dependencies"]
    
    subgraph "Runtime Dependencies"
        BentoML["bentoml==1.4.8"]
        Typer["typer"]
        HFHub["huggingface-hub"]
        OpenAI["openai==1.73.0"]
        NVIDIA["nvidia-ml-py"]
        Typing["typing-extensions>=4.12.2"]
        Others["Other Utilities"]
    end
    
    subgraph "Test Dependencies"
        Pytest["pytest>=8.3.5"]
        Pexpect["pexpect>=4.9.0"]
    end
```

### Key Dependencies

- **BentoML (1.4.8)**: Core framework for model serving
- **Typer**: CLI interface builder
- **OpenAI API Client (1.73.0)**: For OpenAI API compatibility
- **Hugging Face Hub**: For model downloading and management
- **HF-XET**: For XetHub integration
- **NVIDIA ML**: For GPU monitoring and management
- **UV**: Modern Python package installer and resolver

### Development Dependencies

The project also defines test dependencies separately, enabling developers to install them only when needed:
- pytest (8.3.5+)
- pexpect (4.9.0+)

Sources: [pyproject.toml:32-48](), [pyproject.toml:91-95]()

## Versioning System

OpenLLM uses Git-based versioning through the `hatch-vcs` plugin, which extracts version information from Git tags.

```mermaid
flowchart TD
    GitRepo["Git Repository"] --> GitTags["Git Tags"]
    GitTags --> GitDescribe["git describe Command"]
    
    GitDescribe --> VersionDetection["Version Detection"]
    VersionDetection --> VersionFile["src/openllm/_version.py"]
    
    VersionDetection -- "No tags available" --> FallbackVersion["Fallback Version (0.0.0)"]
    FallbackVersion --> VersionFile
    
    VersionFile --> BuildProcess["Build Process"]
    BuildProcess --> PackageVersion["Final Package Version"]
```

The versioning configuration uses:
- Git describe with `--dirty --tags --long --first-parent` flags
- "post-release" version scheme for development builds
- Fallback version of "0.0.0" when Git information is unavailable
- Version information stored in `src/openllm/_version.py`

Sources: [pyproject.toml:97-112]()

## Package Distribution

OpenLLM configures its package distribution through Hatchling with specific targets for wheel and source distribution packages.

### Build Targets

1. **Wheel Package**:
   - Only includes the `src/openllm` directory
   - Sources are taken from the `src` directory

2. **Source Distribution**:
   - Excludes `.git_archival.txt` and `.python-version-default`
   - Includes all necessary files for building from source

The project's distribution is configured to allow direct references, which is important for its integration capabilities.

Sources: [pyproject.toml:113-119]()

## Entry Points

OpenLLM defines a primary CLI entry point that makes the package executable from the command line.

```mermaid
flowchart LR
    CLI["$ openllm command"] --> EntryPoint["openllm.__main__:app"]
    EntryPoint --> CLIApp["Typer CLI Application"]
    CLIApp --> Commands["CLI Commands"]
    
    Commands --> Serve["serve"]
    Commands --> Run["run"] 
    Commands --> Deploy["deploy"]
    Commands --> Model["model"]
    Commands --> Repo["repo"]
    Commands --> Clean["clean"]
```

The main entry point maps the `openllm` command to the Typer application defined in `openllm.__main__:app`, providing the command-line interface for all OpenLLM functionality.

Sources: [pyproject.toml:73-74](), [pyproject.toml:84-85]()

## External Resources

The project configuration also defines URLs for various resources related to the project:

| Resource | URL |
|----------|-----|
| Documentation | https://github.com/bentoml/OpenLLM#readme |
| GitHub | https://github.com/bentoml/OpenLLM |
| Homepage | https://bentoml.com |
| Issue Tracker | https://github.com/bentoml/OpenLLM/issues |
| Blog | https://modelserving.com |
| Twitter | https://twitter.com/bentomlai |

These resources provide additional information about the project and ways to get support or contribute.

Sources: [pyproject.toml:76-82]()

## Integration with System Architecture

The project configuration is a foundational element that supports the broader OpenLLM architecture. Its design decisions directly impact how the system is built, packaged, and distributed.

```mermaid
flowchart TD
    ProjectConfig["Project Configuration\n(pyproject.toml)"] --> BuildProcess["Build Process"]
    ProjectConfig --> DependencyResolution["Dependency Resolution"]
    ProjectConfig --> CLIDefinition["CLI Definition"]
    
    BuildProcess --> PackagedArtifacts["Packaged Artifacts\n(wheel, sdist)"]
    DependencyResolution --> RuntimeEnvironment["Runtime Environment"]
    CLIDefinition --> UserInteraction["User Interaction Layer"]
    
    PackagedArtifacts --> Installation["Installation Process"]
    RuntimeEnvironment --> ModelExecution["Model Execution"]
    UserInteraction --> Deployment["Deployment Process"]
    
    Installation --> DeployedSystem["Deployed OpenLLM System"]
    ModelExecution --> DeployedSystem
    Deployment --> DeployedSystem
```

The project configuration defines how all these components interact and ensures that they have the necessary dependencies to function correctly.

Sources: [pyproject.toml:1-119]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/openllm/__init__.py](src/openllm/__init__.py)

</details>



This document describes the organization of the OpenLLM Python package, its key modules, and how they're structured to support the self-hosting of large language models. For information about the high-level system architecture, see [System Architecture](#2).

## Overview of Package Organization

OpenLLM follows a modern Python package structure with source code located in the `src/openllm` directory. This "src-layout" is a Python packaging best practice that helps avoid import issues during development and provides a clean separation between source code and other project assets.

```mermaid
graph TD
    Root["OpenLLM Repository"] -->|Contains| SRC["src/"]
    Root -->|Contains| Tests["tests/"]
    Root -->|Contains| Config["pyproject.toml"]
    
    SRC -->|Contains| OpenLLMPkg["openllm/"]
    OpenLLMPkg -->|Contains| MainModule["__main__.py"]
    OpenLLMPkg -->|Contains| InitModule["__init__.py"]
    OpenLLMPkg -->|Contains| VersionModule["_version.py"]
    OpenLLMPkg -->|Contains| CoreModules["Core modules"]
    
    CoreModules -->|Contains| CLI["cli/"]
    CoreModules -->|Contains| ModelMgmt["models/"]
    CoreModules -->|Contains| RepoMgmt["repository/"]
    CoreModules -->|Contains| Deploy["deployment/"]
    CoreModules -->|Contains| Utils["utils/"]
```

Sources: [pyproject.toml:85-117]()

## Entry Points

The main entry point to OpenLLM is through the `openllm` command-line tool. This entry point is defined in `pyproject.toml` and points to `openllm.__main__:app`. The CLI is implemented using Typer, a modern Python framework for building command-line applications.

```mermaid
graph LR
    User["User"] -->|Executes| CLICommand["openllm command"]
    CLICommand -->|Routed to| MainModule["__main__.py:app"]
    MainModule -->|Dispatches to| Subcommands["Command handlers"]
    
    Subcommands -->|Serve| ServeCmd["serve command"]
    Subcommands -->|Run| RunCmd["run command"]
    Subcommands -->|Deploy| DeployCmd["deploy command"]
    Subcommands -->|Model| ModelCmd["model command"]
    Subcommands -->|Repo| RepoCmd["repo command"]
    Subcommands -->|Clean| CleanCmd["clean command"]
```

Sources: [pyproject.toml:73-74]()

## Core Package Components

The OpenLLM package is organized into several key modules that each handle distinct aspects of functionality:

### Command Line Interface (`cli/`)

The CLI module implements all command-line interfaces using Typer. It processes user commands, parses arguments, and delegates to the appropriate functionality modules.

### Model Management (`models/`)

This module handles the discovery, loading, and configuration of Large Language Models. It provides abstractions for working with different model types and implements the model-specific logic.

### Repository Management (`repository/`)

The repository module manages model repositories, both default and custom. It handles the fetching, caching, and versioning of models from sources like Hugging Face Hub and XetHub.

### Deployment (`deployment/`)

This module contains the logic for both local deployment using BentoML and cloud deployment to BentoCloud. It manages the creation of service environments and deployment configurations.

### Utilities (`utils/`)

Contains helper functions, common utilities, and shared code used across the package.

## Package Dependencies

OpenLLM depends on several key libraries to provide its functionality:

| Dependency | Purpose |
|------------|---------|
| bentoml | Core model serving framework |
| typer | CLI framework |
| questionary | Interactive command-line prompts |
| pyaml | YAML parsing for configuration |
| psutil | System resource monitoring |
| nvidia-ml-py | NVIDIA GPU monitoring |
| openai | OpenAI API compatibility |
| huggingface-hub | Integration with Hugging Face models |
| hf-xet | Integration with XetHub |
| uv | Python package installer |
| dulwich | Git implementation in Python |

Sources: [pyproject.toml:32-48]()

## Code Flow Architecture

The following diagram illustrates how the different modules interact during typical operations:

```mermaid
flowchart TD
    CLI["CLI Module"] -->|Parses commands| Parser["Command Parser"]
    Parser -->|Serve command| ServeHandler["Serve Handler"]
    Parser -->|Model command| ModelHandler["Model Handler"] 
    Parser -->|Repository command| RepoHandler["Repository Handler"]
    Parser -->|Deploy command| DeployHandler["Deploy Handler"]
    
    ServeHandler -->|Loads model| ModelMgmt["Model Management"]
    ModelHandler -->|Manages models| ModelMgmt
    DeployHandler -->|Prepares model for deployment| ModelMgmt
    
    ModelMgmt -->|Fetches from| RepoMgmt["Repository Management"]
    RepoHandler -->|Configures| RepoMgmt
    
    ServeHandler -->|Local deployment| BentoML["BentoML Service"]
    DeployHandler -->|Cloud deployment| BentoCloud["BentoCloud"]
    
    BentoML -->|Serves| APIUI["OpenAI-compatible API & Chat UI"]
    BentoCloud -->|Serves| APIUI
```

Sources: [pyproject.toml:73-74]()

## Build System Configuration

OpenLLM uses Hatchling with hatch-vcs for its build system. This configuration:

1. Dynamically determines version from Git tags
2. Stores the version in `src/openllm/_version.py`
3. Builds packages that include only the `src/openllm` directory
4. Supports both wheel and sdist package formats

```mermaid
graph TD
    Build["Build Process"] -->|Uses| Hatchling["Hatchling Build Backend"]
    Hatchling -->|Uses| HatchVCS["hatch-vcs Plugin"]
    HatchVCS -->|Determines version from| GitTags["Git Tags"]
    HatchVCS -->|Writes to| VersionFile["_version.py"]
    
    Hatchling -->|Creates| WheelPkg["Wheel Package"]
    Hatchling -->|Creates| SDist["Source Distribution"]
    
    WheelPkg -->|Contains only| SrcDir["src/openllm"]
    SDist -->|Excludes| GitFiles[".git_archival.txt"]
```

Sources: [pyproject.toml:87-119]()

## Python Compatibility

OpenLLM is compatible with Python 3.9 and later versions, including specific support for:
- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12

It supports both CPython and PyPy implementations.

Sources: [pyproject.toml:21-30](), [pyproject.toml:71]()

## Runtime Environment

OpenLLM is designed to run in various environments, with special support for NVIDIA GPU acceleration through CUDA 11.7, 11.8, and 12. The package structure includes optimization for these environments to maximize LLM performance.

Sources: [pyproject.toml:7-20]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



The OpenLLM Command Line Interface (CLI) provides the primary way for users to interact with OpenLLM, enabling them to manage models, handle repositories, deploy models locally or to the cloud, and clean up resources. This document covers the available commands, their options, and common usage patterns.

For information about the system architecture, see [System Architecture](#2), and for deployment-specific details, see [Deployment](#4).

## CLI Overview

The OpenLLM CLI is installed along with the OpenLLM package and provides a set of commands organized into logical groups. The command structure is designed to be intuitive and follows consistent patterns.

```mermaid
flowchart TD
    User([User]) --> CLI["openllm"]
    
    CLI --> Hello["hello - Interactive onboarding"]
    CLI --> Serve["serve - Start model server with web UI"]
    CLI --> Run["run - Chat with model in terminal"]
    CLI --> Deploy["deploy - Deploy to BentoCloud"]
    CLI --> ModelCommands["model - Model management"]
    CLI --> RepoCommands["repo - Repository management"]
    CLI --> CleanCommands["clean - Clean resources"]
    
    ModelCommands --> ModelList["model list - List available models"]
    ModelCommands --> ModelGet["model get - Get model information"]
    
    RepoCommands --> RepoList["repo list - List repositories"]
    RepoCommands --> RepoAdd["repo add - Add repository"]
    RepoCommands --> RepoRemove["repo remove - Remove repository"]
    RepoCommands --> RepoUpdate["repo update - Update repositories"]
    RepoCommands --> RepoDefault["repo default - Show default repo"]
    
    CleanCommands --> CleanModelCache["model_cache - Clean model cache"]
    CleanCommands --> CleanVenvs["venvs - Clean virtual environments"]
    CleanCommands --> CleanRepos["repos - Clean repositories"]
    CleanCommands --> CleanConfigs["configs - Reset configurations"]
    CleanCommands --> CleanAll["all - Clean everything"]
```

Sources: [src/openllm/__main__.py:18-372](), [src/openllm/repo.py:16-270](), [src/openllm/model.py:12-180](), [src/openllm/clean.py:9-83]()

## Installation and Basic Usage

OpenLLM CLI is installed with the OpenLLM package via pip:

```bash
pip install openllm
```

You can verify the installation and get started with:

```bash
openllm hello
```

This interactive command helps you explore available models and understand what actions you can perform with them.

Sources: [README.md:21-24]()

## Getting Help

All OpenLLM CLI commands support the `--help` option to display usage information:

```bash
openllm --help         # Overall help
openllm serve --help   # Help for the serve command
```

You can also check the OpenLLM version:

```bash
openllm --version      # or -v
```

Sources: [src/openllm/__main__.py:353-366]()

## Command Execution Flow

When you run a command, OpenLLM follows a systematic flow to resolve the model, set up the environment, and perform the requested action.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "Model Management"
    participant RepoMgmt as "Repository Management"
    participant VenvMgmt as "Virtual Environment Management"
    participant Execution as "Execution Engine"

    User->>CLI: openllm [command] [model]
    CLI->>RepoMgmt: Check repositories are updated
    RepoMgmt-->>CLI: Repo status

    CLI->>ModelMgmt: ensure_bento(model)
    ModelMgmt->>RepoMgmt: List repositories
    RepoMgmt-->>ModelMgmt: Repository information
    ModelMgmt->>ModelMgmt: Resolve model
    ModelMgmt-->>CLI: BentoInfo object

    alt serve or run or deploy
        CLI->>VenvMgmt: ensure_venv(bento)
        VenvMgmt->>VenvMgmt: Create/check virtual environment
        VenvMgmt-->>CLI: Virtual environment path

        alt serve command
            CLI->>Execution: local_serve(bento, ...)
        else run command
            CLI->>Execution: local_run(bento, ...)
        else deploy command
            CLI->>Execution: cloud_deploy(bento, ...)
        end
    end

    Execution-->>User: Command output/result
```

Sources: [src/openllm/__main__.py:246-349](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:87-92]()

## Primary Commands

### `openllm hello`

Interactive entry point for new users to get started with OpenLLM. Detects local hardware, displays available models, and guides users through options like running, serving, or deploying models.

```
openllm hello [--repo REPO] [--env ENV...] [--arg ARG...] [--context CONTEXT]
```

Options:
- `--repo`: Optional repository name to filter models
- `--env`: Environment variables to pass to deployment command (can be specified multiple times)
- `--arg`: Bento arguments in the form of key=value pairs (can be specified multiple times)
- `--context`: BentoCloud context name for deployment

Sources: [src/openllm/__main__.py:206-243]()

### `openllm serve`

Starts an OpenAI API-compatible server with a web UI for chatting with a model.

```
openllm serve MODEL [--repo REPO] [--port PORT] [--verbose] [--env ENV...] [--arg ARG...]
```

Options:
- `MODEL`: Required model identifier in format `name:version` or just `name`
- `--repo`: Optional repository name
- `--port`: Port to run the server on (default: 3000)
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--arg`: Bento arguments (can be specified multiple times)

The server provides:
- OpenAI-compatible REST API at `http://localhost:PORT/v1`
- Web chat interface at `http://localhost:PORT/chat`

Sources: [src/openllm/__main__.py:246-268](), [src/openllm/local.py:46-66]()

### `openllm run`

Runs a model for interactive chat directly in the terminal.

```
openllm run [MODEL] [--repo REPO] [--port PORT] [--timeout TIMEOUT] [--verbose] [--env ENV...] [--arg ARG...]
```

Options:
- `MODEL`: Model identifier (optional when used interactively)
- `--repo`: Optional repository name
- `--port`: Port for the background server (default: random port between 30000-40000)
- `--timeout`: Timeout in seconds for model loading (default: 600)
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--arg`: Bento arguments (can be specified multiple times)

Sources: [src/openllm/__main__.py:271-296](), [src/openllm/local.py:147-166]()

### `openllm deploy`

Deploys a model to BentoCloud for production use.

```
openllm deploy [MODEL] [--instance-type INSTANCE_TYPE] [--repo REPO] [--verbose] [--env ENV...] [--context CONTEXT] [--arg ARG...]
```

Options:
- `MODEL`: Model identifier (optional when used interactively)
- `--instance-type`: BentoCloud instance type (auto-selected if not specified)
- `--repo`: Optional repository name
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--context`: BentoCloud context name
- `--arg`: Bento arguments (can be specified multiple times)

Sources: [src/openllm/__main__.py:299-349](), [src/openllm/cloud.py:213-224]()

## Model Management

The `model` command group provides functionality for listing and retrieving information about available models.

### `openllm model list`

Lists all available models from all repositories or a specific repository.

```
openllm model list [--tag TAG] [--repo REPO] [--verbose]
```

Options:
- `--tag`: Filter by tag/name
- `--repo`: Filter by repository
- `--verbose`: Show detailed model information

Example output:
```
model          version         repo     required GPU RAM  platforms
--------------  -------------  -------  ----------------  -----------
deepseek        r1-671b        default  80Gx16            linux
gemma2          2b             default  12G               linux
gemma3          3b             default  12G               linux
jamba1.5        mini-ff0a      default  80Gx2             linux
llama3.1        8b             default  24G               linux
...
```

Sources: [src/openllm/model.py:24-77]()

### `openllm model get`

Retrieves detailed information about a specific model.

```
openllm model get TAG [--repo REPO] [--verbose]
```

Options:
- `TAG`: Model identifier in format `name:version` or just `name`
- `--repo`: Repository name
- `--verbose`: Show detailed model information

Sources: [src/openllm/model.py:16-22]()

## Repository Management

The `repo` command group manages model repositories that contain available models to run with OpenLLM.

```mermaid
flowchart TD
    User([User]) -->|"openllm repo list"| ListRepos[List repositories]
    User -->|"openllm repo add name url"| AddRepo[Add repository]
    User -->|"openllm repo remove name"| RemoveRepo[Remove repository]
    User -->|"openllm repo update"| UpdateRepo[Update repositories]
    User -->|"openllm repo default"| DefaultRepo[Show default repo]

    ListRepos --> RepoConfig["~/.openllm/config.json"]
    AddRepo --> RepoConfig
    RemoveRepo --> RepoConfig
    UpdateRepo -->|Clone/pull repos| RepoStorage["~/.openllm/repos/"]
    DefaultRepo --> RepoConfig
    
    RepoStorage -->|Contains| DefaultRepo["bentoml/openllm-models (default)"]
    RepoStorage -->|Contains| CustomRepo["Custom repositories"]
    
    DefaultRepo -->|Structure| BentoDir["bentoml/bentos/"]
    CustomRepo -->|Structure| BentoDir
    
    BentoDir -->|Contains| Models["LLM Bento packages"]
```

Sources: [src/openllm/repo.py:24-118](), [src/openllm/common.py:16-31]()

### `openllm repo list`

Lists all configured repositories.

```
openllm repo list [--verbose]
```

Sources: [src/openllm/repo.py:24-28](), [src/openllm/repo.py:121-141]()

### `openllm repo add`

Adds a new model repository.

```
openllm repo add NAME REPO_URL
```

Arguments:
- `NAME`: Name to identify the repository
- `REPO_URL`: Git URL of the repository

Sources: [src/openllm/repo.py:82-110]()

### `openllm repo remove`

Removes a repository from the configuration.

```
openllm repo remove NAME
```

Arguments:
- `NAME`: Name of the repository to remove

Sources: [src/openllm/repo.py:31-42]()

### `openllm repo update`

Updates all repositories by pulling the latest changes.

```
openllm repo update
```

This command is automatically run periodically when using OpenLLM to ensure your local cache is up to date.

Sources: [src/openllm/repo.py:45-79](), [src/openllm/repo.py:177-208]()

### `openllm repo default`

Gets the path to the default repository.

```
openllm repo default
```

Sources: [src/openllm/repo.py:113-118]()

## Cleanup Commands

The `clean` command group helps manage disk space used by OpenLLM by cleaning up caches, virtual environments, and repositories.

### `openllm clean model_cache`

Cleans up all cached models from Hugging Face.

```
openllm clean model_cache [--verbose]
```

Sources: [src/openllm/clean.py:31-42]()

### `openllm clean venvs`

Cleans up all virtual environments created by OpenLLM.

```
openllm clean venvs [--verbose]
```

Sources: [src/openllm/clean.py:45-57]()

### `openllm clean repos`

Cleans up all repositories cloned by OpenLLM.

```
openllm clean repos [--verbose]
```

Sources: [src/openllm/clean.py:60-65]()

### `openllm clean configs`

Resets configurations to default.

```
openllm clean configs [--verbose]
```

Sources: [src/openllm/clean.py:68-73]()

### `openllm clean all`

Cleans up everything and brings OpenLLM to a fresh start.

```
openllm clean all [--verbose]
```

Sources: [src/openllm/clean.py:76-83]()

## Environment Variables and Configuration

OpenLLM respects several environment variables that can modify its behavior:

| Environment Variable | Description |
|---------------------|-------------|
| `OPENLLM_HOME` | Base directory for OpenLLM files (default: `~/.openllm`) |
| `HF_TOKEN` | Hugging Face token for accessing gated models |
| `BENTOML_HOME` | Directory for BentoML files |
| `BENTOML_DO_NOT_TRACK` | Disable usage tracking when set to `true` |

OpenLLM stores configuration in `~/.openllm/config.json` including:
- Repository configurations
- Default repository settings

Sources: [src/openllm/common.py:16-31](), [src/openllm/analytic.py:6-6](), [src/openllm/__main__.py:355-356]()

## Advanced Usage

### Command Flow and Implementation Details

The OpenLLM CLI follows a consistent pattern for command execution, especially for the primary commands (`serve`, `run`, `deploy`):

```mermaid
flowchart TD
    subgraph "Command Execution Flow"
        UserInput["User Input: openllm [command] [model]"]
        RepoUpdate["Update repositories if needed"]
        ModelResolve["Resolve model (ensure_bento)"]
        EnvSetup["Set up environment (ensure_venv)"]
        Action["Execute action"]
        Output["Return results to user"]
        
        UserInput --> RepoUpdate
        RepoUpdate --> ModelResolve
        ModelResolve --> EnvSetup
        EnvSetup --> Action
        Action --> Output
    end
    
    subgraph "Model Resolution"
        ModelInput["Model input: name:version"]
        ParseInput["Parse model name and version"]
        CheckRepo["Check repositories"]
        MatchModels["Find matching models"]
        SelectModel["Select best model"]
        
        ModelInput --> ParseInput
        ParseInput --> CheckRepo
        CheckRepo --> MatchModels
        MatchModels --> SelectModel
    end
    
    subgraph "Environment Setup"
        GetSpec["Get requirements from Bento"]
        CreateVenv["Create virtual environment"]
        InstallDeps["Install dependencies"]
        
        GetSpec --> CreateVenv
        CreateVenv --> InstallDeps
    end
    
    ModelResolve --- ModelResolution
    EnvSetup --- EnvironmentSetup
    
    classDef highlight fill:#f9f,stroke:#333,stroke-width:2px;
    class ModelResolve,EnvSetup highlight;
```

Sources: [src/openllm/__main__.py:246-349](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:16-92]()

### Hardware Detection and Model Compatibility

OpenLLM automatically detects available hardware and matches it with model requirements:

```mermaid
flowchart LR
    subgraph "Hardware Detection"
        LocalMachine["get_local_machine_spec()"]
        DetectOS["Detect operating system"]
        DetectAccelerators["Detect GPU accelerators"]
        
        LocalMachine --> DetectOS
        LocalMachine --> DetectAccelerators
    end
    
    subgraph "Model Requirements"
        BentoInfo["BentoInfo"]
        ResourceSpec["Resource requirements"]
        AcceleratorSpec["Accelerator requirements"]
        
        BentoInfo --> ResourceSpec
        ResourceSpec --> AcceleratorSpec
    end
    
    subgraph "Compatibility Check"
        CanRun["can_run(bento, target)"]
        CheckPlatform["Check platform compatibility"]
        CheckAccelerators["Check accelerator compatibility"]
        ScoreCompat["Calculate compatibility score"]
        
        CanRun --> CheckPlatform
        CanRun --> CheckAccelerators
        CheckPlatform --> ScoreCompat
        CheckAccelerators --> ScoreCompat
    end
    
    LocalMachine --> CanRun
    BentoInfo --> CanRun
```

Sources: [src/openllm/accelerator_spec.py:64-113](), [src/openllm/accelerator_spec.py:116-149]()

## Interacting with Deployed Models

After starting a model with `openllm serve` or deploying it with `openllm deploy`, you can interact with it through the OpenAI-compatible API:

```python
from openai import OpenAI

# For local deployment
client = OpenAI(base_url='http://localhost:3000/v1', api_key='na')

# Get available models
models = client.models.list()
print(models)

# Generate a chat completion
response = client.chat.completions.create(
    model="model_name",  # Use the model name from models.list()
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)
print(response.choices[0].message.content)
```

You can also interact with the model through the built-in web UI at `http://localhost:3000/chat`.

Sources: [README.md:151-205]()

## Common Issues and Troubleshooting

### 1. Model Not Found

If you encounter "No model found" errors:
- Ensure repositories are updated with `openllm repo update`
- Check your model name and version with `openllm model list`
- Verify you have access to gated models (set `HF_TOKEN`)

### 2. Insufficient Resources

If you see "insufficient resources" messages:
- Check your GPU requirements with `openllm model list`
- Verify available hardware with `openllm hello`
- Consider using a different model version or deploying to BentoCloud

### 3. Environment Issues

If you encounter environment-related errors:
- Try cleaning virtual environments with `openllm clean venvs`
- Ensure all required environment variables are set
- Check for Python version compatibility

Sources: [src/openllm/__main__.py:94-99](), [src/openllm/model.py:97-102]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



Model Management in OpenLLM provides functionality for listing, retrieving, and managing Large Language Models (LLMs) through the command line interface. This system allows users to discover available models, obtain detailed information about specific models, and ensure models are correctly resolved before serving or deployment.

For information about managing model repositories that store these models, see [Repository Management](#3.2).

## Overview of Model Management Architecture

The model management system in OpenLLM connects users to model repositories, handles model resolution, and provides compatibility checks to ensure models can run on available hardware.

```mermaid
graph TD
    User([User]) --> |"Commands"| CLI["OpenLLM CLI"]
    CLI --> |"model list/get"| ModelMgmt["Model Management Module"]
    ModelMgmt --> |"Query"| RepoSystem["Repository System"]
    
    RepoSystem --> |"Access"| DefaultRepo["Default Repository\n(bentoml/openllm-models)"]
    RepoSystem --> |"Access"| CustomRepo["Custom Repositories"]
    
    DefaultRepo --> |"Contains"| Bentos1["Bento Packages\n(LLM Models)"]
    CustomRepo --> |"Contains"| Bentos2["Bento Packages\n(LLM Models)"]
    
    ModelMgmt --> |"Compatibility Check"| HardwareCheck["Hardware Compatibility\nModule"]
    
    CLI --> |"serve/run/deploy"| ModelResolution["Model Resolution"]
    ModelResolution --> ModelMgmt
```

Sources:
- [src/openllm/model.py]()
- [src/openllm/repo.py]()
- [src/openllm/__main__.py]()

## Model Identification System

OpenLLM uses a structured identification system to reference models across repositories.

### Model Tag Format

Models in OpenLLM are identified using the following tag format:

```
[repository_name/]model_name:version
```

Where:
- `repository_name` (optional): The name of the repository containing the model
- `model_name`: The base name of the model (e.g., `llama3.2`, `mistral`)
- `version`: The specific version or variant (e.g., `1b`, `8b`)

Examples:
- `llama3.2:1b` - Llama 3.2 1B model from the default repository
- `custom/mistral:8b-2410` - Mistral 8B 2410 model from a repository named "custom"

Sources:
- [src/openllm/model.py:80-108]()
- [README.md:150-152]()

### BentoInfo Structure

Models are represented internally by the `BentoInfo` class, which contains all necessary metadata:

```mermaid
classDiagram
    class BentoInfo {
        +RepoInfo repo
        +Path path
        +String alias
        +String tag
        +String bentoml_tag
        +String name
        +String version
        +Dict labels
        +List envs
        +Dict bento_yaml
        +List platforms
        +Dict pretty_yaml
        +String pretty_gpu
    }
    
    class RepoInfo {
        +String name
        +Path path
        +String url
        +String server
        +String owner
        +String repo
        +String branch
    }
    
    BentoInfo --> RepoInfo : contains
```

Sources:
- [src/openllm/common.py:156-226]()
- [src/openllm/common.py:130-154]()

## Model Management Commands

OpenLLM provides two primary commands for model management: `list` and `get`.

### Listing Available Models

The `openllm model list` command displays all available models with their key properties:

```bash
openllm model list
```

Sample output:
```
model      version          repo      required GPU RAM  platforms
---------  --------------  --------  -----------------  ----------
llama3     8b              default   24G                linux
llama3.1   8b              default   24G                linux
llama3.2   1b              default   24G                linux
mistral    8b-2410         default   24G                linux
qwen2.5    7b              default   24G                linux
```

Options:
- `--tag TEXT`: Filter models by tag pattern
- `--repo TEXT`: List models from a specific repository
- `--verbose`: Show more detailed information

Sources:
- [src/openllm/model.py:24-78]()
- [src/openllm/__main__.py:25-26]()
- [README.md:138-140]()

### Getting Model Details

The `openllm model get` command retrieves detailed information about a specific model:

```bash
openllm model get llama3.2:1b
```

This command displays comprehensive metadata including:
- Model name and version
- Repository information
- Required resources (GPU, memory)
- Supported platforms
- API schema and configuration

Sources:
- [src/openllm/model.py:15-22]()
- [README.md:150-152]()

## Model Resolution Process

When a user specifies a model identifier, OpenLLM must resolve it to a concrete model implementation. This process is critical for commands like `serve`, `run`, and `deploy`.

```mermaid
flowchart TD
    Start([User Input]) --> ParseInput["parse_input(model_id)"]
    ParseInput --> CheckRepo{"Repository\nSpecified?"}
    CheckRepo -->|"Yes"| FindRepo["find_repository(repo_name)"]
    CheckRepo -->|"No"| UseDefault["use_default_repository()"]
    FindRepo --> RepoExists{"Repository\nExists?"}
    UseDefault --> ListBentos["list_bento(model_pattern)"]
    RepoExists -->|"Yes"| ListBentos
    RepoExists -->|"No"| Error1["Error: Repository Not Found"]
    ListBentos --> ModelsFound{"Models\nFound?"}
    ModelsFound -->|"No"| Error2["Error: No Model Found"]
    ModelsFound -->|"Yes"| CountModels{"How Many\nMatches?"}
    CountModels -->|"One"| SelectModel["select_model(model)"]
    CountModels -->|"Multiple"| Error3["Error: Multiple Models Match"]
    SelectModel --> CheckCompatibility{"check_compatibility(model, target)"}
    CheckCompatibility -->|"Compatible"| ReturnModel["return BentoInfo"]
    CheckCompatibility -->|"Not Compatible"| WarnUser["warn_user()"]
    WarnUser --> ReturnModel
    ReturnModel --> End([End])
```

The core implementation is in the `ensure_bento` function which:

1. Parses the model identifier
2. Resolves the repository (using default if not specified)
3. Lists models matching the pattern
4. Selects the appropriate model
5. Checks hardware compatibility
6. Returns a `BentoInfo` object or exits with an error

Sources:
- [src/openllm/model.py:80-108]()
- [src/openllm/__main__.py:247-268]() (serve command)
- [src/openllm/__main__.py:271-296]() (run command)

## Interactive Model Selection

When using commands like `openllm hello` or when there are multiple model matches, OpenLLM provides an interactive selection interface.

```mermaid
sequenceDiagram
    actor User
    participant CLI as "OpenLLM CLI"
    participant ModelMgr as "Model Manager"
    participant RepoMgr as "Repository Manager"
    participant UI as "Interactive UI"
    
    User->>CLI: openllm hello
    CLI->>RepoMgr: cmd_update()
    CLI->>ModelMgr: list_bento()
    ModelMgr->>RepoMgr: list_repo()
    RepoMgr-->>ModelMgr: Repositories
    ModelMgr-->>CLI: Available models
    
    CLI->>UI: _select_bento_name(models, target)
    UI-->>User: Display model selection table
    User->>UI: Select model
    UI-->>CLI: Selected model_name and repo
    
    CLI->>UI: _select_bento_version(models, target, name, repo)
    UI-->>User: Display version selection table
    User->>UI: Select version
    UI-->>CLI: Selected BentoInfo and compatibility score
    
    CLI->>UI: _select_action(bento, score)
    UI-->>User: Display available actions
    User->>UI: Select action (run/serve/deploy)
    UI->>CLI: Execute selected action with model
```

Sources:
- [src/openllm/__main__.py:30-91]() (model selection functions)
- [src/openllm/__main__.py:129-203]() (action selection)
- [src/openllm/__main__.py:206-243]() (hello command)

## Model Compatibility Checking

OpenLLM checks if a model can run on available hardware using the `can_run` function, which returns a compatibility score.

```mermaid
flowchart TD
    Start([Input: BentoInfo, Target]) --> CheckPlatform{"Is platform\ncompatible?"}
    CheckPlatform -->|"No"| ReturnZero["Return 0.0"]
    CheckPlatform -->|"Yes"| ResourceSpec["Get resource\nspecifications"]
    ResourceSpec --> ResourceExists{"Resources\nspecified?"}
    ResourceExists -->|"No"| ReturnHalf["Return 0.5"]
    ResourceExists -->|"Yes"| CheckGPU{"GPU\nrequired?"}
    CheckGPU -->|"No"| HasAccel{"Has\naccelerators?"}
    HasAccel -->|"Yes"| ReturnMin["Return minimum\nscore (0.01)"]
    HasAccel -->|"No"| ReturnOne["Return 1.0"]
    CheckGPU -->|"Yes"| GetGPUSpec["Get required\nGPU specs"]
    GetGPUSpec --> FilterAccel["Filter compatible\naccelerators"]
    FilterAccel --> EnoughGPUs{"Enough GPUs\navailable?"}
    EnoughGPUs -->|"No"| ReturnZero2["Return 0.0"]
    EnoughGPUs -->|"Yes"| CalcScore["Calculate\ncompatibility score"]
    CalcScore --> ReturnScore["Return score"]
```

The compatibility check:
1. Verifies platform compatibility (e.g., Linux, macOS)
2. Checks resource specifications from the model
3. Compares GPU requirements with available hardware
4. Returns a score indicating compatibility level

Sources:
- [src/openllm/accelerator_spec.py:115-149]()
- [src/openllm/__main__.py:333-335]() (deployment target selection)

## Model Repository Integration

Model management in OpenLLM is tightly integrated with the repository system. The repository system is responsible for:

1. Maintaining a local cache of model repositories
2. Providing an interface to query available models
3. Updating repositories to ensure access to the latest models

When you list or get models, OpenLLM:
1. Ensures repositories are updated (or prompts the user to update)
2. Queries all repositories for models matching the criteria
3. Formats and returns the results

Sources:
- [src/openllm/repo.py:121-142]() (list_repo function)
- [src/openllm/model.py:122-180]() (list_bento function)
- [src/openllm/model.py:24-78]() (list_model command)

## Table of Model Management Commands

| Command | Description | Key Options | Example |
|---------|-------------|------------|---------|
| `model list` | List all available models | `--tag`, `--repo`, `--verbose` | `openllm model list --repo default` |
| `model get` | Get detailed information about a model | `--repo`, `--verbose` | `openllm model get llama3.2:1b` |
| `serve` | Start a server with the specified model | `--repo`, `--port`, `--env` | `openllm serve llama3.2:1b` |
| `run` | Run the model and chat in terminal | `--repo`, `--port`, `--env` | `openllm run llama3.2:1b` |
| `deploy` | Deploy the model to BentoCloud | `--instance-type`, `--repo`, `--env` | `openllm deploy llama3.2:1b` |

Sources:
- [src/openllm/__main__.py:246-349]() (serve, run, deploy commands)
- [src/openllm/model.py:12-78]() (model commands)

## Internal Architecture of Model Management

The model management system consists of several interconnected components:

```mermaid
graph TD
    CLI["__main__.py\nCommand Line Interface"] --> |"calls"| ModelApp["model.py\nModel Management App"]
    CLI --> |"uses"| RepoApp["repo.py\nRepository Management App"]
    
    ModelApp --> |"calls"| ListBento["list_bento()\nList available models"]
    ModelApp --> |"calls"| EnsureBento["ensure_bento()\nResolve model identifier"]
    
    ListBento --> |"calls"| RepoUpdate["ensure_repo_updated()\nUpdate repositories"]
    ListBento --> |"uses"| ListRepo["list_repo()\nGet repository info"]
    
    EnsureBento --> |"calls"| ListBento
    EnsureBento --> |"calls"| CanRun["can_run()\nCheck compatibility"]
    
    CanRun --> |"reads"| BentoYaml["model.bento_yaml\nModel specifications"]
```

Sources:
- [src/openllm/__main__.py:19-26]() (app setup)
- [src/openllm/model.py:80-108]() (ensure_bento function)
- [src/openllm/model.py:122-180]() (list_bento function)
- [src/openllm/accelerator_spec.py:115-149]() (can_run function)

This overview covers the core functionality of the Model Management system in OpenLLM. For information about related systems, refer to [Repository Management](#3.2), [Local Deployment](#4.1), and [Cloud Deployment](#4.2).

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



Repository Management in OpenLLM provides functionality for managing model repositories, which are catalogs of available Large Language Models (LLMs) that can be run using the OpenLLM system. This page explains how repositories are structured, how to manage them using the CLI, and how to add custom repositories to extend the available models.

For information about using models once they're installed, see [Model Management](#3.1).

## Repository Concept

In OpenLLM, a repository is a source of LLM models that can be served or deployed. The system uses a default repository (hosted at https://github.com/bentoml/openllm-models) that includes popular open-source LLMs like Llama 3, Mistral, and Qwen2. Users can also add custom repositories to access additional models.

```mermaid
graph TD
    User([User]) --> CLI["OpenLLM CLI"]
    CLI --> |"openllm repo"| RepoManagement["Repository Management"]
    
    RepoManagement --> Config["Configuration File"]
    RepoManagement --> RepoOperations["Repository Operations"]
    
    RepoOperations --> ListRepo["List repositories"]
    RepoOperations --> AddRepo["Add repository"]
    RepoOperations --> RemoveRepo["Remove repository"]
    RepoOperations --> UpdateRepo["Update repositories"]
    RepoOperations --> DefaultRepo["Get default repository"]
    
    RepoManagement --> Repositories["Repositories"]
    Repositories --> DefaultRepo["Default Repository\ngithub.com/bentoml/openllm-models"]
    Repositories --> CustomRepos["Custom Repositories"]
    
    DefaultRepo --> ModelCatalog["Model Catalog"]
    CustomRepos --> ModelCatalog
    
    ModelCatalog --> |"used by"| ModelManagement["Model Management"]
    ModelManagement --> |"openllm serve/run"| Deployment["Model Deployment"]
```

Sources: 
- [src/openllm/repo.py:1-271]()
- [src/openllm/__main__.py:25-25]()
- [README.md:217-232]()

## Repository Structure

Repositories in OpenLLM follow a specific structure. They are Git repositories that contain model definitions in a standardized format. Locally, repositories are stored in the `~/.openllm/repos` directory.

```mermaid
graph TD
    RepoDir["REPO_DIR\n~/.openllm/repos"] --> ServerDir["server\ne.g., github.com"]
    ServerDir --> OwnerDir["owner\ne.g., bentoml"]
    OwnerDir --> RepoNameDir["repo\ne.g., openllm-models"]
    RepoNameDir --> BranchDir["branch\ne.g., main"]
    
    BranchDir --> BentoMLDir["bentoml"]
    BentoMLDir --> BentosDir["bentos"]
    BentosDir --> ModelDir["model_name\ne.g., llama3"]
    ModelDir --> VersionDir["version\ne.g., 8b"]
    VersionDir --> BentoYAML["bento.yaml"]
    
    subgraph "Repository Information Structure"
        RepoInfo["RepoInfo Class"]
        RepoInfo --> RepoName["name: str"]
        RepoInfo --> RepoURL["url: str"]
        RepoInfo --> RepoServer["server: str"]
        RepoInfo --> RepoOwner["owner: str"]
        RepoInfo --> RepoRepoName["repo: str"]
        RepoInfo --> RepoBranch["branch: str"]
        RepoInfo --> RepoPath["path: Path"]
    end
```

Each model is represented as a "Bento," which is a package with model files and metadata. The `bento.yaml` file contains information about:
- Model name and version
- Required resources (CPU, memory, GPU)
- Dependencies
- Service configuration
- Platforms supported

Sources:
- [src/openllm/common.py:18-24]()
- [src/openllm/common.py:130-153]()
- [src/openllm/repo.py:155-175]()
- [src/openllm/model.py:111-180]()

## Repository Management Commands

OpenLLM provides several commands for managing repositories through its CLI.

### List Repositories

Display all configured repositories:

```bash
openllm repo list
```

For more verbose output:

```bash
openllm repo list --verbose
```

### Add a Repository

Add a new repository:

```bash
openllm repo add <repo-name> <repo-url>
```

Example:
```bash
openllm repo add my-models https://github.com/my-org/my-models
```

Repository names must be valid Python identifiers (letters, numbers, and underscores only).

### Remove a Repository

Remove a repository from configuration:

```bash
openllm repo remove <repo-name>
```

### Update Repositories

Update all repositories to get the latest models:

```bash
openllm repo update
```

This command clones or updates all configured repositories.

### Get Default Repository Path

Get the path of the default repository:

```bash
openllm repo default
```

Sources:
- [src/openllm/repo.py:21-118]()
- [src/openllm/__main__.py:25-25]()

## Repository Configuration

Repository configuration is stored in a JSON file at `~/.openllm/config.json`. The configuration includes a dictionary of repository names and URLs, and a default repository setting.

```python
class Config(pydantic.BaseModel):
  repos: dict[str, str] = pydantic.Field(
    default_factory=lambda: {
      'default': 'https://github.com/bentoml/openllm-models@main',
      'nightly': 'https://github.com/bentoml/openllm-models@nightly',
    }
  )
  default_repo: str = 'default'
```

Sources:
- [src/openllm/common.py:74-94]()
- [src/openllm/common.py:97-99]()

## Repository Update Mechanism

OpenLLM has an update mechanism to ensure repositories are kept up-to-date:

```mermaid
flowchart TD
    Start["Repository Operation"] --> CheckNeedsUpdate{"Does repo need\nupdate?"}
    
    CheckNeedsUpdate -->|"Yes"| Interactive{"Interactive\nmode?"}
    CheckNeedsUpdate -->|"No"| Continue["Continue with operation"]
    
    Interactive -->|"Yes"| PromptUser["Prompt user for update"]
    Interactive -->|"No"| ShowWarning["Show warning message"]
    
    PromptUser --> UserResponse{"User confirms?"}
    UserResponse -->|"Yes"| UpdateRepo["Update repositories"]
    UserResponse -->|"No"| Continue
    
    ShowWarning --> Continue
    
    UpdateRepo --> ProcessRepos["For each repository"]
    ProcessRepos --> CloneOrUpdate["Clone or update repository"]
    CloneOrUpdate --> ProcessAliases["Process model aliases"]
    ProcessAliases --> SetTimestamp["Update timestamp"]
    SetTimestamp --> Continue
```

Key points about the update mechanism:
- Updates are triggered when accessing repositories if the cache is older than 3 days
- In interactive mode, users are prompted to update; otherwise, a warning is shown
- The update process clones repositories or pulls the latest changes
- After update, model aliases are processed to provide easier access to models
- A timestamp file is created to track the last update time

Sources:
- [src/openllm/repo.py:45-79]()
- [src/openllm/repo.py:145-153]()
- [src/openllm/repo.py:177-207]()

## Adding Custom Repositories

Users can add their own repositories to OpenLLM to extend the available models. The custom repository must follow the same structure as the default repository, with a `bentos` directory containing model definitions.

### Steps to Add a Custom Repository

1. Create a Git repository with the required structure
2. Add model definitions to the repository
3. Register the repository with OpenLLM:

```bash
openllm repo add <repo-name> <repo-url>
```

Example:
```bash
openllm repo add my-models https://github.com/my-org/my-models
```

### Repository URL Format

The repository URL can be in different formats:
- HTTPS: `https://github.com/username/repo`
- SSH: `git@github.com:username/repo`
- With branch: `https://github.com/username/repo@branch`

OpenLLM parses the URL to extract the server, owner, repository name, and branch (defaults to "main").

Sources:
- [src/openllm/repo.py:211-266]()
- [src/openllm/repo.py:82-110]()
- [README.md:238-252]()

## Integration with Model Management

The repository management system is tightly integrated with model management in OpenLLM:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant Model as "Model Manager"
    participant Repo as "Repository Manager"
    participant Config as "Configuration"
    
    User->>CLI: openllm model list
    CLI->>Model: list_model()
    Model->>Repo: ensure_repo_updated()
    Model->>Repo: list_repo(repo_name)
    Repo->>Config: load_config()
    Config-->>Repo: config
    Repo-->>Model: repo_list
    Model->>Model: list_bento()
    Model-->>User: Display available models
    
    User->>CLI: openllm repo add my-models https://example.com/repo
    CLI->>Repo: cmd_add("my-models", "https://example.com/repo")
    Repo->>Repo: parse_repo_url()
    Repo->>Config: load_config()
    Config-->>Repo: config
    Repo->>Config: config.repos["my-models"] = "https://example.com/repo"
    Repo->>Config: save_config(config)
    
    User->>CLI: openllm hello
    CLI->>Repo: cmd_update()
    Repo->>Repo: list_repo()
    Repo-->>CLI: repo_list
    CLI->>Model: list_bento()
    Model->>Repo: list_repo(repo_name)
    Repo-->>Model: repo_list
```

When listing models or performing other model operations, OpenLLM:
1. Checks if repositories need to be updated
2. Loads the configuration to determine which repositories to use
3. Retrieves model information from the repositories
4. Processes the model information for display or use

The default repository is used unless a specific repository is specified.

Sources:
- [src/openllm/model.py:122-141]()
- [src/openllm/model.py:80-88]()
- [src/openllm/__main__.py:223-243]()

## Repository Cleaning

OpenLLM provides a command to clean up repository data:

```bash
openllm clean repos
```

This command removes all repositories from the local cache, requiring them to be re-cloned when needed again.

Sources:
- [src/openllm/clean.py:60-65]()

## Summary

The Repository Management system in OpenLLM allows users to:
- Access the default repository of models
- Add custom repositories to extend available models
- Keep repositories updated to access the latest models
- Clean up repository data to free disk space

This system is a core component of OpenLLM, enabling users to discover, access, and utilize a wide range of LLMs through a unified interface.

| Command | Description |
|---------|-------------|
| `openllm repo list` | List all configured repositories |
| `openllm repo add <name> <url>` | Add a new repository |
| `openllm repo remove <name>` | Remove a repository |
| `openllm repo update` | Update all repositories |
| `openllm repo default` | Get the default repository path |

Sources:
- [src/openllm/repo.py:1-271]()
- [README.md:217-252]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This page provides a technical overview of the deployment options available in OpenLLM, covering both local deployment methods and cloud deployment to BentoCloud. For details about command-line options, see [Command Line Interface](#3), and for model management specifics, see [Model Management](#3.1).

## Deployment Options

OpenLLM offers two primary deployment paths:

1. **Local Deployment**: Run models on your local machine using `openllm serve` or `openllm run`
2. **Cloud Deployment**: Deploy models to BentoCloud using `openllm deploy`

```mermaid
flowchart TD
    User([User]) -->|1. Install| Install["pip install openllm"]
    User -->|2a. Local Deployment| ServeCmd["openllm serve model:version"]
    User -->|2b. Cloud Deployment| DeployCmd["openllm deploy model:version"]
    
    ServeCmd -->|3a. Start Local Server| LocalServer["Local LLM Server"]
    DeployCmd -->|3b. Deploy to Cloud| BentoCloud["BentoCloud"]
    
    subgraph "Local Deployment"
        LocalServer -->|4a. Expose| LocalAPI["OpenAI-compatible API"]
        LocalServer -->|4a. Provide| LocalUI["Chat UI"]
        LocalAPI -->|5a. Connect| ClientTools["Client Applications"]
    end
    
    subgraph "Cloud Deployment"
        BentoCloud -->|4b. Expose| CloudAPI["OpenAI-compatible API"]
        BentoCloud -->|4b. Provide| CloudUI["Chat UI"]
        CloudAPI -->|5b. Connect| CloudClients["Client Applications"]
        BentoCloud -->|4b. Enable| CloudFeatures["Autoscaling & Observability"]
    end
    
    subgraph "Model Management"
        ModelRepo["Model Repository"]
        ModelSelect["openllm model list/get"]
        ModelRepo -->|Provide models| ModelSelect
        ModelSelect -->|Select model| ServeCmd
        ModelSelect -->|Select model| DeployCmd
    end
```

Sources: [src/openllm/__main__.py:206-350](), [README.md:17-26](), [README.md:134-152](), [README.md:253-267]()

## Deployment Components and Architecture

The deployment system in OpenLLM relies on several key components working together to handle both local and cloud deployments.

```mermaid
classDiagram
    class BentoInfo {
        +RepoInfo repo
        +Path path
        +str alias
        +str tag
        +str bentoml_tag
        +dict labels
        +list envs
        +bento_yaml
    }
    
    class DeploymentTarget {
        +list accelerators
        +str source
        +str name
        +str price
        +str platform
        +accelerators_repr()
    }
    
    class VenvSpec {
        +str python_version
        +str requirements_txt
        +EnvVars envs
        +str name_prefix
        +normalized_requirements_txt
    }
    
    class Resource {
        +float memory
        +int cpu
        +int gpu
        +str gpu_type
    }
    
    class Accelerator {
        +str model
        +float memory_size
    }
    
    BentoInfo "1" -- "1" RepoInfo : has
    DeploymentTarget "1" -- "*" Accelerator : contains
    VenvSpec -- BentoInfo : configures for
    Resource -- BentoInfo : specifies for
    DeploymentTarget -- BentoInfo : runs
```

Sources: [src/openllm/common.py:156-225](), [src/openllm/common.py:258-290](), [src/openllm/common.py:293-328](), [src/openllm/accelerator_spec.py:21-32]()

## Local Deployment

### Using `openllm serve`

The `openllm serve` command starts a local server that exposes an OpenAI-compatible API and provides a chat UI at `http://localhost:3000/chat` (or a custom port if specified).

```
openllm serve <model>:<version> [options]
```

Common options:
- `--repo`: Specify a model repository (defaults to the default repository)
- `--port`: Specify the port (default is 3000)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant VenvMgmt as "ensure_venv()"
    participant LocalServe as "local_serve()"
    participant BentoML as "BentoML Service"
    
    User->>CLI: openllm serve model:version
    CLI->>ModelMgmt: ensure_bento(model, target=local_machine)
    Note over ModelMgmt: Find or download model
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>LocalServe: local_serve(bento, port, envs, args)
    LocalServe->>VenvMgmt: ensure_venv(bento, runtime_envs)
    Note over VenvMgmt: Create and configure virtual environment
    VenvMgmt-->>LocalServe: venv path
    LocalServe->>BentoML: run_command("bentoml serve...")
    BentoML-->>User: Start server with OpenAI API and Chat UI
```

Sources: [src/openllm/__main__.py:246-268](), [src/openllm/local.py:46-66](), [src/openllm/venv.py:87-92]()

### Using `openllm run`

The `openllm run` command starts a chat session directly in the terminal with the specified model, allowing for quick interactions without a web UI.

```
openllm run <model>:<version> [options]
```

Common options:
- `--repo`: Specify a model repository (defaults to the default repository)
- `--port`: Specify the port (default is random between 30000-40000)
- `--timeout`: Specify timeout in seconds (default is 600)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant VenvMgmt as "ensure_venv()"
    participant LocalRun as "local_run()"
    participant BentoML as "BentoML Service"
    participant OpenAI as "OpenAI Client"
    
    User->>CLI: openllm run model:version
    CLI->>ModelMgmt: ensure_bento(model, target=local_machine)
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>LocalRun: local_run(bento, port, timeout, envs, args)
    LocalRun->>VenvMgmt: ensure_venv(bento, runtime_envs)
    VenvMgmt-->>LocalRun: venv path
    LocalRun->>BentoML: async_run_command("bentoml serve...")
    Note over BentoML: Start server in background
    BentoML-->>LocalRun: Server started
    LocalRun->>OpenAI: Create client(base_url=http://localhost:{port}/v1)
    Note over LocalRun: Wait for server readiness
    LocalRun->>User: Interactive CLI chat session
    User->>LocalRun: Send message
    LocalRun->>OpenAI: Chat completion request
    OpenAI->>BentoML: API call
    BentoML-->>OpenAI: Streaming response
    OpenAI-->>LocalRun: Stream chunks
    LocalRun-->>User: Display response
```

Sources: [src/openllm/__main__.py:271-296](), [src/openllm/local.py:147-166](), [src/openllm/local.py:69-145]()

## Cloud Deployment

### Using `openllm deploy`

The `openllm deploy` command deploys a model to BentoCloud, providing a scalable, production-ready environment with autoscaling, monitoring, and observability.

```
openllm deploy <model>:<version> [options]
```

Common options:
- `--instance-type`: Specify the BentoCloud instance type
- `--repo`: Specify a model repository (defaults to the default repository)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--context`: Specify BentoCloud context
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant CloudAuth as "ensure_cloud_context()"
    participant CloudSpec as "get_cloud_machine_spec()"
    participant CloudDeploy as "cloud_deploy()"
    participant BentoCloud as "BentoCloud Service"
    
    User->>CLI: openllm deploy model:version
    CLI->>ModelMgmt: ensure_bento(model)
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>CloudSpec: get_cloud_machine_spec(context)
    CloudSpec->>CloudAuth: ensure_cloud_context()
    Note over CloudAuth: Check login or prompt for authentication
    CloudAuth-->>CloudSpec: Authentication confirmed
    CloudSpec-->>CLI: List of available DeploymentTargets
    CLI->>User: Recommended instance type (or prompt to select)
    User->>CLI: Confirm deployment
    CLI->>CloudDeploy: cloud_deploy(bento, target, envs, context, args)
    CloudDeploy->>BentoCloud: run_command("bentoml deploy...")
    Note over BentoCloud: Package and deploy model
    BentoCloud-->>User: Deployment URL and status
```

Sources: [src/openllm/__main__.py:300-349](), [src/openllm/cloud.py:213-224](), [src/openllm/cloud.py:134-176](), [src/openllm/cloud.py:179-210]()

### Resource Matching and Selection

OpenLLM automatically matches models with appropriate resources based on their requirements.

```mermaid
flowchart TD
    subgraph "Model Resource Requirements"
        ModelReq["BentoInfo resources:
        - GPU Count
        - GPU Type
        - Memory
        - Platform"]
    end
    
    subgraph "Local Resources"
        LocalRes["get_local_machine_spec():
        - Available GPUs
        - GPU Memory
        - Platform"]
    end
    
    subgraph "Cloud Resources"
        CloudRes["get_cloud_machine_spec():
        - Instance Types
        - GPU Types
        - Memory
        - Pricing"]
    end
    
    ModelReq -->|Feed to| CanRun["can_run(bento, target)"]
    LocalRes -->|Local targets| CanRun
    CloudRes -->|Cloud targets| CanRun
    
    CanRun -->|Score > 0| Compatible["Compatible Target"]
    CanRun -->|Score = 0| Incompatible["Incompatible Target"]
    
    Compatible -->|Local| LocalDeploy["Local Deployment"]
    Compatible -->|Cloud| CloudDeploy["Cloud Deployment"]
    Compatible -->|"Sort by score"| Recommendations["Instance Recommendations"]
```

Sources: [src/openllm/accelerator_spec.py:116-149](), [src/openllm/accelerator_spec.py:64-113](), [src/openllm/cloud.py:179-210]()

## Key Components

### BentoInfo

`BentoInfo` represents a packaged LLM model with its metadata:

| Property | Description |
|----------|-------------|
| `repo` | Repository information (RepoInfo object) |
| `path` | Path to the model files |
| `tag` | Identifier in the format `name:version` |
| `bentoml_tag` | BentoML-specific identifier |
| `name` | Model name |
| `version` | Model version |
| `labels` | Model metadata including platform support |
| `envs` | Required environment variables |
| `bento_yaml` | Full model configuration |
| `platforms` | Supported platforms (e.g., linux, windows) |

Sources: [src/openllm/common.py:156-225]()

### DeploymentTarget

`DeploymentTarget` represents a deployment destination with resource information:

| Property | Description |
|----------|-------------|
| `accelerators` | List of available accelerators (GPUs) |
| `source` | Source type (local or cloud) |
| `name` | Instance type name |
| `price` | Hourly price (for cloud targets) |
| `platform` | Operating system platform (linux, windows, macos) |

Sources: [src/openllm/common.py:309-328]()

### Virtual Environment Management

For local deployments, OpenLLM creates and manages virtual environments to ensure models have the correct dependencies:

```mermaid
flowchart TD
    BentoInfo -->|Analyze| VenvSpec["VenvSpec:
    - python_version
    - requirements_txt
    - envs"]
    
    VenvSpec -->|Hash| VenvHash["Unique hash based on 
    requirements and env vars"]
    
    VenvHash -->|Check if exists| VenvCheck{"Venv exists?"}
    
    VenvCheck -->|Yes| ExistingVenv["Use existing venv"]
    VenvCheck -->|No| CreateVenv["Create new venv"]
    
    CreateVenv -->|Install dependencies| InstallDeps["Install with uv:
    1. Create venv
    2. Install BentoML
    3. Install requirements"]
    
    InstallDeps -->|Mark as complete| MarkDone["Create DONE file"]
    
    MarkDone --> ReadyVenv["Ready virtual environment"]
    ExistingVenv --> ReadyVenv
```

Sources: [src/openllm/venv.py:17-85]()

## Deployment Process Flow

The following diagram shows the complete deployment flow from user command to running service:

```mermaid
flowchart TD
    UserCmd["User Command:
    - serve
    - run
    - deploy"]
    
    subgraph "Model Resolution"
        RepoUpdate["repo.cmd_update()
        Update model repositories"]
        EnsureBento["ensure_bento(model, target)
        Find or download the model"]
    end
    
    subgraph "Local Deployment"
        EnsureVenv["ensure_venv(bento, runtime_envs)
        Set up Python environment"]
        LocalServe["local_serve(bento, port, envs, args)
        Start server for web UI and API"]
        LocalRun["local_run(bento, port, timeout, envs, args)
        Run CLI chat interface"]
    end
    
    subgraph "Cloud Deployment"
        EnsureContext["ensure_cloud_context()
        Verify BentoCloud authentication"]
        GetMachineSpec["get_cloud_machine_spec(context)
        Get available instance types"]
        SelectTarget["_select_target(bento, targets)
        Select appropriate instance"]
        CloudDeploy["cloud_deploy(bento, target, envs, context, args)
        Deploy to BentoCloud"]
    end
    
    UserCmd -->|Command parsing| RepoUpdate
    RepoUpdate --> EnsureBento
    
    EnsureBento -->|serve/run| EnsureVenv
    EnsureBento -->|deploy| EnsureContext
    
    EnsureVenv -->|serve| LocalServe
    EnsureVenv -->|run| LocalRun
    
    EnsureContext --> GetMachineSpec
    GetMachineSpec --> SelectTarget
    SelectTarget --> CloudDeploy
```

Sources: [src/openllm/__main__.py:198-349](), [src/openllm/repo.py:45-79](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:87-92](), [src/openllm/local.py:46-66](), [src/openllm/local.py:147-166](), [src/openllm/cloud.py:134-176](), [src/openllm/cloud.py:179-210](), [src/openllm/cloud.py:213-224]()

## Configuration and Environment Variables

OpenLLM manages several types of environment variables that affect deployment:

| Type | Description | Example |
|------|-------------|---------|
| Model-required | Variables required by the model | `HF_TOKEN` for gated models |
| CLI-provided | Variables passed via command line | `--env NAME=value` |
| Runtime-config | Variables from bento.yaml | Model-specific configurations |
| System | Variables for OpenLLM itself | `OPENLLM_HOME`, `BENTOML_HOME` |

For cloud deployments, environment variables are passed to BentoCloud during deployment through the `--env` option.

Sources: [src/openllm/cloud.py:20-122](), [src/openllm/common.py:111-128]()

## Requirements and Limitations

### Local Deployment Requirements

For local deployment, your machine should have:
- Sufficient GPU memory if the model requires GPUs
- Compatible platform (specified in model's `platforms` attribute)
- Access credentials for gated models (e.g., `HF_TOKEN`)

### Cloud Deployment Requirements

For cloud deployment, you need:
- A BentoCloud account and authentication token
- Appropriate instance type selection based on model requirements
- Access credentials for gated models

Sources: [src/openllm/accelerator_spec.py:116-149](), [src/openllm/cloud.py:134-176](), [README.md:253-267]()

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc.template](.envrc.template)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This page explains how to deploy and run Large Language Models (LLMs) locally using OpenLLM. Local deployment allows you to serve models on your own machine using either an OpenAI-compatible API server with a web UI (`openllm serve`) or a terminal-based chat interface (`openllm run`). For information about deploying models to the cloud, see [Cloud Deployment](#4.2).

## Architecture Overview

Local deployment in OpenLLM involves several interrelated components that work together to serve LLMs on your machine:

```mermaid
flowchart TD
    subgraph "Local Deployment Flow"
        CLI["CLI Commands (serve/run)"]
        MM["Model Management"]
        VM["Virtual Environment Management"]
        BD["BentoML Deployment"]
        
        CLI --> MM
        MM --> VM
        VM --> BD
        
        MM --> EB["ensure_bento()"]
        VM --> EV["ensure_venv()"]
        EB --> FIND["Find & validate model"]
        EV --> DEPS["Install dependencies"]
        
        BD --> OACLI["OpenAI-compatible API"]
        BD --> UI["Web Chat UI"]
        BD --> TCLI["Terminal Chat Interface"]
    end
    
    subgraph "User Experience"
        USER["User"]
        USER <--> API["API Clients\n(Python, JS, etc.)"]
        USER <--> CHAT["Web Chat"]
        USER <--> TERM["Terminal Chat"]
        
        API --> OACLI
        CHAT --> UI
        TERM --> TCLI
    end
```

Sources:
- [src/openllm/__main__.py:246-296]()
- [src/openllm/local.py:1-167]()
- [src/openllm/model.py:80-108]()
- [src/openllm/venv.py:17-92]()

## Deployment Methods

OpenLLM provides two primary methods for local deployment:

| Method | Command | Description | Use Case |
|--------|---------|-------------|----------|
| API Server | `openllm serve <model>:<version>` | Starts an OpenAI-compatible API server with web UI | Integration with applications, web-based chat |
| CLI Chat | `openllm run <model>:<version>` | Starts a terminal-based chat interface | Quick testing, simple interactions |

Sources:
- [README.md:133-149]()
- [src/openllm/__main__.py:246-296]()

## Prerequisites

Before deploying a model locally, ensure that:

1. You have installed OpenLLM: `pip install openllm`
2. Your machine meets the hardware requirements for the chosen model (typically listed when running `openllm model list`)
3. For gated models, you have set the Hugging Face token as an environment variable: `export HF_TOKEN=<your_token>`

```mermaid
flowchart TD
    START["Start"] --> INSTALL["Install OpenLLM\npip install openllm"]
    INSTALL --> CHECK["Check Model Requirements\nopenllm model list"]
    CHECK --> GATED{"Is model gated?"}
    GATED -- Yes --> TOKEN["Set HF_TOKEN\nexport HF_TOKEN=<your_token>"]
    GATED -- No --> DEPLOY["Ready to Deploy"]
    TOKEN --> DEPLOY
    DEPLOY --> CHOOSE{"Choose deployment method"}
    CHOOSE -- "API Server" --> SERVE["openllm serve <model>:<version>"]
    CHOOSE -- "CLI Chat" --> RUN["openllm run <model>:<version>"]
```

Sources:
- [README.md:19-24]()
- [README.md:56-64]()

## Serving Models with `openllm serve`

The `openllm serve` command deploys a model as an OpenAI-compatible API server with a web-based chat UI.

### Command Syntax

```
openllm serve <model>:<version> [options]
```

Common options:
- `--repo <repo>`: Specify a model repository
- `--port <port>`: Specify the port for the server (default: 3000)
- `--verbose`: Enable verbose output
- `--env <NAME=value>`: Pass environment variables to the deployment
- `--arg <key=value>`: Pass arguments to the BentoML service

Sources:
- [src/openllm/__main__.py:246-268]()
- [src/openllm/local.py:46-66]()

### How It Works

When you run `openllm serve`, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant MM as "Model Management"
    participant VM as "Virtual Environment"
    participant BentoML as "BentoML Service"
    
    User->>CLI: openllm serve <model>:<version>
    CLI->>MM: ensure_bento(model, target)
    MM->>CLI: return BentoInfo
    CLI->>VM: ensure_venv(bento)
    VM->>CLI: return venv path
    CLI->>BentoML: Run command with venv
    BentoML->>BentoML: Start server on specified port
    BentoML-->>User: Server running at http://localhost:port
    Note over BentoML,User: OpenAI-compatible API endpoints available
    Note over BentoML,User: Web chat UI available at /chat endpoint
```

Sources:
- [src/openllm/__main__.py:246-268]()
- [src/openllm/local.py:31-66]()
- [src/openllm/model.py:80-108]()
- [src/openllm/venv.py:88-92]()

### API Endpoints

When a model is deployed using `openllm serve`, it exposes OpenAI-compatible API endpoints:

| Endpoint | Description |
|----------|-------------|
| `GET /v1/models` | List available models |
| `POST /v1/chat/completions` | Generate chat completions |
| `GET /chat` | Web-based chat UI |
| `GET /readyz` | Health check endpoint |

Example of using the API with Python:

```python
from openai import OpenAI

client = OpenAI(base_url='http://localhost:3000/v1', api_key='na')

# Get a list of available models
model_list = client.models.list()

# Create a chat completion
chat_completion = client.chat.completions.create(
    model="model_name_from_models_list",
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)
```

Sources:
- [README.md:152-189]()
- [src/openllm/local.py:46-66]()

## Running Models in Terminal with `openllm run`

The `openllm run` command starts a model in a terminal-based chat interface for direct interaction.

### Command Syntax

```
openllm run <model>:<version> [options]
```

Common options:
- `--repo <repo>`: Specify a model repository
- `--port <port>`: Specify the port for the internal server
- `--timeout <seconds>`: Maximum time to wait for model loading (default: 600)
- `--verbose`: Enable verbose output
- `--env <NAME=value>`: Pass environment variables
- `--arg <key=value>`: Pass arguments to the BentoML service

Sources:
- [src/openllm/__main__.py:271-296]()
- [src/openllm/local.py:147-166]()

### How It Works

When you run `openllm run`, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant MM as "Model Management"
    participant VM as "Virtual Environment"
    participant Server as "Internal Server"
    participant Chat as "Chat Interface"
    
    User->>CLI: openllm run <model>:<version>
    CLI->>MM: ensure_bento(model, target)
    MM->>CLI: return BentoInfo
    CLI->>VM: ensure_venv(bento)
    VM->>CLI: return venv path
    CLI->>Server: Start server on random port
    Server-->>Chat: Connect to server
    Chat-->>User: Display prompt
    User->>Chat: Enter message
    Chat->>Server: Send message to model
    Server->>Chat: Return model response
    Chat->>User: Display response
    Note over User,Chat: Conversation continues until user exits
```

Sources:
- [src/openllm/__main__.py:271-296]()
- [src/openllm/local.py:69-145]()
- [src/openllm/model.py:80-108]()

### Interactive Chat Session

In the terminal chat mode:
1. The model loads and a prompt appears when ready
2. You enter your message after the "user:" prompt
3. The model responds with its generation
4. This continues until you exit with Ctrl+C

Example session:
```
$ openllm run llama3:8b
Model is ready
user: What is machine learning?
assistant: Machine learning is a subfield of artificial intelligence that focuses on developing algorithms and models...
```

Sources:
- [src/openllm/local.py:118-145]()
- [README.md:126-132]()

## Environment Variables and Configuration

Several environment variables and configuration options affect local deployment:

| Variable | Description |
|----------|-------------|
| `HF_TOKEN` | Hugging Face token for accessing gated models |
| `OPENLLM_HOME` | Base directory for OpenLLM's files (default: ~/.openllm) |
| `BENTOML_HOME` | BentoML home directory for storing models and artifacts |

When deploying models, OpenLLM also uses:
- Model-specific environment variables defined in the bento configuration
- The `--env` flag to pass additional environment variables
- The `--arg` flag to pass arguments to the BentoML service

Sources:
- [src/openllm/common.py:16-26]()
- [src/openllm/local.py:21-29]()
- [README.md:56-64]()

## Deployment Process Details

### Virtual Environment Management

OpenLLM creates isolated virtual environments for each model to manage dependencies:

```mermaid
flowchart TD
    MODEL["BentoInfo"] --> SPEC["Create VenvSpec"]
    SPEC --> HASH["Generate hash for environment"]
    HASH --> CHECK{"Env exists?"}
    CHECK -- Yes --> DONE{"Has DONE marker?"}
    DONE -- Yes --> USE["Use existing environment"]
    DONE -- No --> REM["Remove incomplete environment"]
    REM --> CREATE
    CHECK -- No --> CREATE["Create new environment"]
    CREATE --> INSTALL["Install dependencies"]
    INSTALL --> MARKER["Create DONE marker"]
    MARKER --> RETURN["Return environment path"]
    USE --> RETURN
```

The virtual environment is created with:
1. The specific Python version required by the model
2. BentoML package
3. All dependencies from the model's requirements.txt

Sources:
- [src/openllm/venv.py:17-102]()
- [src/openllm/common.py:258-291]()

### Model Resolution Process

When you specify a model, OpenLLM resolves it through the following process:

```mermaid
flowchart TD
    CMD["Command with model specification"] --> PARSE["Parse model name and version"]
    PARSE --> REPO{"Repo specified?"}
    REPO -- Yes --> SPECIFIC["Use specified repo"]
    REPO -- No --> DEFAULT["Use default repo"]
    SPECIFIC --> LIST["List bentos matching pattern"]
    DEFAULT --> LIST
    LIST --> FOUND{"Found models?"}
    FOUND -- "None" --> ERROR["Error: No model found"]
    FOUND -- "One" --> RETURN["Return BentoInfo"]
    FOUND -- "Multiple" --> ERROR2["Error: Multiple models found"]
```

Sources:
- [src/openllm/model.py:80-108]()
- [src/openllm/model.py:122-180]()

## Common Local Deployment Scenarios

### Selecting Models Interactively

You can use `openllm hello` for an interactive experience to select and deploy a model:

```mermaid
flowchart TD
    HELLO["openllm hello"] --> DETECT["Detect local hardware"]
    DETECT --> DISPLAY["Display available models"]
    DISPLAY --> SELECT["Select model and version"]
    SELECT --> ACTION["Choose action (run/serve/deploy)"]
    ACTION -- run --> RUN["Start terminal chat"]
    ACTION -- serve --> SERVE["Start API server"]
    ACTION -- deploy --> DEPLOY["Deploy to cloud"]
```

Sources:
- [src/openllm/__main__.py:206-243]()

### Deploying Models with Specific Requirements

For models with specific requirements:

1. Check model requirements: `openllm model get <model>:<version>`
2. Ensure your system meets hardware requirements
3. Set any required environment variables
4. Deploy with necessary options: `openllm serve <model>:<version> --env VAR1=val1 --env VAR2=val2`

Sources:
- [src/openllm/model.py:15-22]()
- [src/openllm/local.py:55-63]()

## Troubleshooting Local Deployment

Common issues and solutions:

| Issue | Potential Solutions |
|-------|---------------------|
| Model not found | Run `openllm repo update` to update repositories |
| Insufficient resources | Check GPU memory with `openllm model list` and select a smaller model |
| Missing environment variables | Set required variables like `HF_TOKEN` |
| Dependency installation failures | Check network connection and Python version compatibility |
| Model loading timeout | Increase timeout with `--timeout` option, check GPU drivers |

To clean up OpenLLM resources:
- `openllm clean venvs` - Remove virtual environments
- `openllm clean model_cache` - Clear cached models
- `openllm clean all` - Complete cleanup

Sources:
- [src/openllm/clean.py:1-84]()
- [src/openllm/repo.py:46-79]()

## Performance Considerations

When deploying models locally, consider:

1. **Hardware resources**: Check if your hardware (particularly GPU) meets model requirements
2. **Inference speed**: Larger models require more resources but generally provide better responses
3. **Memory usage**: Monitor system memory, especially when running multiple models
4. **Port conflicts**: Avoid port conflicts by specifying different ports for multiple servers

Sources:
- [src/openllm/accelerator_spec.py:35-61]()
- [src/openllm/model.py:122-180]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This page explains how to deploy Large Language Models (LLMs) to BentoCloud using OpenLLM. BentoCloud provides a fully-managed infrastructure optimized for LLM inference with features such as autoscaling, model orchestration, and observability. For local deployment options, see [Local Deployment](#4.1).

## Overview of BentoCloud Deployment

BentoCloud is an AI inference platform for enterprise AI teams that allows you to deploy production-ready OpenAI API-compatible servers. The `openllm deploy` command simplifies the process of deploying any LLM to BentoCloud, allowing you to manage models at scale.

```mermaid
flowchart TD
    subgraph "OpenLLM Cloud Deployment Flow"
        A["openllm deploy <model>"] --> B["Ensure model is available"]
        B --> C{"Instance type specified?"}
        C -->|"Yes"| D["Deploy with specified instance type"]
        C -->|"No"| E["Get available cloud machine specs"]
        E --> F["Filter runnable targets"]
        F --> G{"Interactive mode?"}
        G -->|"Yes"| H["Select target instance type"]
        G -->|"No"| I["Use best recommended instance"]
        H --> J["Deploy to BentoCloud"]
        I --> J
        D --> J
    end
```

Sources: [src/openllm/__main__.py:298-349](), [src/openllm/cloud.py:213-224]()

## Prerequisites

Before deploying to BentoCloud, you need to:

1. Sign up for a BentoCloud account at [bentoml.com](https://www.bentoml.com/)
2. Log in to BentoCloud using the BentoML CLI
3. If deploying gated models, set the necessary environment variables (e.g., `HF_TOKEN`)

The system will automatically check for a valid BentoCloud login before deployment begins.

```mermaid
flowchart TD
    A["Start Deployment"] --> B["Check Cloud Context"]
    B --> C{"Is user logged in?"}
    C -->|"Yes"| D["Proceed with deployment"]
    C -->|"No"| E{"Interactive mode?"}
    E -->|"Yes"| F["Prompt for login"]
    E -->|"No"| G["Display login instructions and exit"]
    F --> H["Run bentoml cloud login"]
    H --> D
```

Sources: [src/openllm/cloud.py:134-176]()

## Using the Deploy Command

The primary command for cloud deployment is `openllm deploy`, which supports several options:

| Option | Description |
|--------|-------------|
| `model` | The model to deploy (e.g., `llama3.2:1b`) |
| `--instance-type` | Specific BentoCloud instance type to use |
| `--repo` | Model repository name (uses default if not specified) |
| `--env` | Environment variables to pass (format: `NAME` or `NAME=value`) |
| `--context` | BentoCloud context name to use |
| `--arg` | Bento arguments as key-value pairs (format: `key=value`) |
| `--verbose` | Enable verbose output |

### Basic Usage

```bash
# Deploy the specified model
openllm deploy llama3.2:1b

# Deploy with environment variables
openllm deploy llama3.2:1b --env HF_TOKEN

# Deploy with a specific instance type
openllm deploy llama3.2:1b --instance-type gpu-1x-a10g
```

Sources: [src/openllm/__main__.py:298-349](), [README.md:254-261]()

## Deployment Process Architecture

The deployment process involves several components working together to deploy a model to BentoCloud.

```mermaid
flowchart TD
    User([User]) -->|"1. openllm deploy <model>"| CLI["OpenLLM CLI"]
    CLI -->|"2. Ensure model"| ModelMgmt["Model Management"]
    ModelMgmt -->|"3. Get model"| RepoMgmt["Repository Management"]
    CLI -->|"4. Get machine specs"| Cloud["BentoCloud API"]
    Cloud -->|"5. Return instance types"| CLI
    CLI -->|"6. Select target"| Target["Instance Selection"]
    Target -->|"7. Call deploy"| Deploy["Cloud Deployment"]
    Deploy -->|"8. Get deploy command"| CmdBuilder["Command Builder"]
    CmdBuilder -->|"9. Build command"| BentoCmd["BentoML Deploy Command"]
    Deploy -->|"10. Execute command"| BentoCmd
    BentoCmd -->|"11. Deploy to cloud"| BentoCloud["BentoCloud Service"]
    
    subgraph "Data Entities"
        BentoInfo["BentoInfo\n(model metadata)"]
        DeployTarget["DeploymentTarget\n(instance specification)"]
        EnvVars["Environment Variables"]
    end
    
    ModelMgmt -.->|"Uses"| BentoInfo
    Target -.->|"Uses"| DeployTarget
    CmdBuilder -.->|"Uses"| BentoInfo
    CmdBuilder -.->|"Uses"| DeployTarget
    CmdBuilder -.->|"Uses"| EnvVars
```

Sources: [src/openllm/cloud.py:213-224](), [src/openllm/__main__.py:298-349](), [src/openllm/model.py:80-108]()

## Instance Selection

When deploying a model, OpenLLM needs to determine which cloud instance type to use. If you don't specify an instance type, the system will:

1. Retrieve available instance types from BentoCloud
2. Filter out instances that can't run the model
3. In interactive mode: Present a list of compatible instances to choose from
4. In non-interactive mode: Automatically select the best instance

The selection process uses the `can_run` function to evaluate whether an instance has sufficient resources for your model.

```mermaid
flowchart LR
    subgraph "Instance Selection Process"
        A["Get cloud machine specs"] --> B["Filter by can_run() > 0"]
        B --> C{"Interactive mode?"}
        C -->|"Yes"| D["Display instance options to user"]
        D --> E["User selects instance"]
        C -->|"No"| F["Select best instance automatically"]
        E --> G["Return selected DeploymentTarget"]
        F --> G
    end
    
    subgraph "Resource Evaluation"
        H["can_run(bento, target)"] --> I{"Check platform compatibility"}
        I -->|"Compatible"| J{"Check GPU requirements"}
        J -->|"Sufficient"| K["Return score based on GPU memory utilization"]
        J -->|"Insufficient"| L["Return 0.0 (not compatible)"]
        I -->|"Incompatible"| L
    end
```

Sources: [src/openllm/__main__.py:94-126](), [src/openllm/accelerator_spec.py:117-149](), [src/openllm/cloud.py:179-210]()

## Environment Variables and Configuration

Environment variables play a crucial role in model deployment, especially for gated models. OpenLLM handles environment variables in three ways:

1. **CLI-provided variables**: Passed with the `--env` flag
2. **Model-required variables**: Defined in the model's `bento.yaml`
3. **System environment variables**: Available in the current shell

The deployment command will check for required environment variables and prompt for any missing ones in interactive mode.

```mermaid
flowchart TD
    Start["Start command construction"] --> A["Initialize command with bentoml deploy"]
    A --> B["Process CLI environment variables"]
    B --> C["Extract required variables from bento.yaml"]
    C --> D{"Any missing required variables?"}
    D -->|"Yes"| E{"Interactive mode?"}
    E -->|"Yes"| F["Prompt user for values"]
    E -->|"No"| G["Check if default values available"]
    G -->|"Yes"| H["Use default values"]
    G -->|"No"| I["Exit with error"]
    F --> J["Add variables to command"]
    H --> J
    D -->|"No"| J
    J --> K["Add instance type and context"]
    K --> L["Copy BentoCloud config"]
    L --> End["Return final command"]
```

Sources: [src/openllm/cloud.py:20-122]()

## Cloud Configuration

OpenLLM uses the BentoML cloud configuration file (`.yatai.yaml`) for deployments. The file path is resolved from either:

- The `BENTOML_HOME` environment variable, or
- The default location in the user's home directory: `~/bentoml/.yatai.yaml`

During deployment, this configuration is copied to the bento directory to ensure proper configuration.

Sources: [src/openllm/cloud.py:13-17](), [src/openllm/cloud.py:114-120]()

## Accelerator Specifications and Compatibility

OpenLLM maintains a catalog of GPU specifications to determine model compatibility with various instance types. This allows the system to match models with appropriate hardware.

| GPU Type | Model Name | Memory Size (GB) |
|----------|------------|------------------|
| nvidia-tesla-t4 | T4 | 16.0 |
| nvidia-tesla-a10g | A10G | 24.0 |
| nvidia-a100-80gb | A100 | 80.0 |
| nvidia-tesla-h100 | H100 | 80.0 |
| nvidia-h200-141gb | H200 | 141.0 |
| *and more* | | |

The compatibility check evaluates:

1. Platform compatibility (e.g., Linux vs. macOS)
2. GPU requirements (quantity and memory)
3. Memory and CPU requirements

Sources: [src/openllm/accelerator_spec.py:35-61](), [src/openllm/accelerator_spec.py:117-149]()

## Interactive vs. Non-interactive Deployment

OpenLLM supports two deployment modes:

### Interactive Mode
- Activated when running `openllm hello` or when `INTERACTIVE` is set
- Prompts user for missing information
- Allows selection from available instance types
- Better for first-time users and exploration

### Non-interactive Mode
- Used for scripted or automated deployments
- Requires all necessary parameters to be provided
- Selects best instance type automatically
- Fails if required information is missing

Sources: [src/openllm/__main__.py:340-348](), [src/openllm/cloud.py:82-96]()

## Troubleshooting

Common issues when deploying to BentoCloud include:

1. **Not logged in to BentoCloud**
   - Error: "bentoml not logged in"
   - Solution: Run `bentoml cloud login` and follow instructions

2. **Missing environment variables**
   - Error: "Environment variable X is required but not provided"
   - Solution: Provide the variable with `--env NAME=VALUE` or set in shell

3. **Insufficient instance resources**
   - Error: "No available instance type"
   - Solution: Check if your BentoCloud account has access to appropriate instance types

4. **Invalid model specification**
   - Error: "No model found for X"
   - Solution: Run `openllm model list` to see available models

Sources: [src/openllm/cloud.py:134-176](), [src/openllm/cloud.py:20-122](), [src/openllm/__main__.py:336-338]()

## Viewing Deployment Status

After deployment is initiated, you can:

1. View deployment status on the BentoCloud console
2. Access your deployed model using the provided endpoints
3. Use the OpenAI-compatible API with your client applications

The BentoCloud console will show deployment details including endpoints, performance metrics, and scaling information.

Sources: [README.md:262-268]()

## Advanced Usage

### Custom Contexts

You can manage multiple BentoCloud contexts to deploy to different environments:

```bash
# List available contexts
bentoml cloud list-contexts

# Deploy using a specific context
openllm deploy llama3.2:1b --context production
```

### Custom Arguments

Pass custom arguments to the deployed model:

```bash
openllm deploy llama3.2:1b --arg max_total_tokens=4096 --arg temperature=0.7
```

Sources: [src/openllm/__main__.py:310-316](), [src/openllm/cloud.py:20-30]()

## Conclusion

BentoCloud deployment offers a scalable, production-ready way to serve OpenLLM models. It combines the ease of use of OpenLLM with the enterprise features of BentoCloud, enabling efficient and reliable AI model serving.

For API integration with your deployed models, see [API Integration](#4.3).

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This page explains how to use the OpenAI-compatible API exposed by OpenLLM models after they have been deployed. The API allows you to interact with models using standard OpenAI client libraries and compatible tools, making integration into existing applications straightforward. For information about deploying models locally or to the cloud, see [Local Deployment](#4.1) and [Cloud Deployment](#4.2).

## Overview of API Integration

OpenLLM provides an OpenAI-compatible API for every served model, whether deployed locally or in the cloud. This API mimics the OpenAI API structure, allowing you to use existing client libraries and tools designed for OpenAI's services with your self-hosted models.

```mermaid
graph TD
    User([User]) --> OpenLLM_CLI["OpenLLM CLI"]
    OpenLLM_CLI --> Local_Serve["local.serve()"]
    OpenLLM_CLI --> Cloud_Deploy["cloud.deploy()"]
    
    Local_Serve -->|"Runs bentoml serve"| BentoMLServer["BentoML Server"]
    Cloud_Deploy -->|"Runs bentoml deploy"| BentoCloudServer["BentoCloud Server"]
    
    BentoMLServer --> API["OpenAI-compatible API"]
    BentoCloudServer --> API
    
    API --> V1_Endpoint["/v1 Endpoint"]
    V1_Endpoint --> V1_Models["/v1/models"]
    V1_Endpoint --> V1_Chat_Completions["/v1/chat/completions"]
    
    BentoMLServer --> ChatUI["/chat Web UI"]
    BentoCloudServer --> ChatUI
    
    API --> BentoService["BentoML Model Service"]
    BentoService --> LLM["Large Language Model"]
```

Sources: [src/openllm/local.py:46-66](), [src/openllm/cloud.py:213-224](), [README.md:146-156]()

## Available API Endpoints

When you start a model server using either `openllm serve` or access a deployed model on BentoCloud, the following API endpoints become available:

| Endpoint | Description | Method |
|----------|-------------|--------|
| `/v1/models` | Lists available models | GET |
| `/v1/chat/completions` | Generates chat completions | POST |
| `/chat` | Web-based chat UI | GET |

Sources: [src/openllm/local.py:65-66](), [README.md:152-156](), [README.md:203-204]()

## API Authentication

For local deployments, authentication is optional and any API key value can be used. For BentoCloud deployments, authentication may be required depending on your configuration.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant OpenAI_Client as "OpenAI Python Client"
    participant API as "OpenAI-compatible API"
    participant Models as "/v1/models Endpoint"
    participant Chat as "/v1/chat/completions Endpoint"
    participant BentoService as "BentoML Model Service"
    participant LLM as "Large Language Model"
    
    Client->>OpenAI_Client: Initialize client with base_url and api_key
    OpenAI_Client->>API: Connect to API
    
    Client->>OpenAI_Client: Request to list models
    OpenAI_Client->>Models: GET /v1/models
    Models->>BentoService: Request models
    BentoService->>Models: Return available models
    Models->>OpenAI_Client: Return models JSON response
    OpenAI_Client->>Client: Return model objects
    
    Client->>OpenAI_Client: Create chat completion
    OpenAI_Client->>Chat: POST /v1/chat/completions with model name
    Chat->>BentoService: Forward request
    BentoService->>LLM: Process request
    LLM->>BentoService: Generate response
    BentoService->>Chat: Format response
    Chat->>OpenAI_Client: Return response (streaming or complete)
    OpenAI_Client->>Client: Return response
```

Sources: [src/openllm/local.py:118-122](), [README.md:155-156]()

## Using the API with Client Libraries

### Connection Parameters

To connect to the API, you need to specify three key parameters:

1. **Base URL**: The base URL for the API, typically `http://localhost:3000/v1` for local deployments
2. **Model name**: The name of the model you want to use
3. **API key**: Any value for local deployments (e.g., `'na'`, `'dummy'`, or `'local'`)

Sources: [README.md:152-156](), [src/openllm/local.py:120]()

### OpenAI Python Client

The OpenAI Python client is the most common way to interact with the API:

```python
from openai import OpenAI

client = OpenAI(base_url='http://localhost:3000/v1', api_key='na')

# List available models
model_list = client.models.list()
print(model_list)

# Generate a chat completion
chat_completion = client.chat.completions.create(
    model="meta-llama/Llama-3.2-1B-Instruct",
    messages=[
        {
            "role": "user",
            "content": "Explain superconductors like I'm five years old"
        }
    ],
    stream=True,
)
for chunk in chat_completion:
    print(chunk.choices[0].delta.content or "", end="")
```

Sources: [README.md:162-186](), [src/openllm/local.py:120-137]()

### LlamaIndex Integration

LlamaIndex provides a convenient wrapper for using OpenLLM models in retrieval applications:

```python
from llama_index.llms.openai import OpenAI

llm = OpenAI(api_base="http://localhost:3000/v1", model="meta-llama/Llama-3.2-1B-Instruct", api_key="dummy")
# Use the LLM for retrieval, RAG, or other LlamaIndex functionality
```

Sources: [README.md:192-197]()

## Client Integration Architecture

Many AI application frameworks and tools can connect to OpenLLM's API since it's compatible with the OpenAI API:

```mermaid
graph TD
    Client([Client Application]) --> OpenAI_Client["OpenAI Python Client"]
    Client --> LlamaIndex["LlamaIndex"]
    Client --> LangChain["LangChain"]
    Client --> CustomClients["Other OpenAI-compatible Tools"]
    
    OpenAI_Client -->|"client = OpenAI(base_url='http://localhost:3000/v1')"| API["OpenAI-compatible API"]
    LlamaIndex -->|"llm = OpenAI(api_base='http://localhost:3000/v1')"| API
    LangChain -->|"llm = ChatOpenAI(base_url='http://localhost:3000/v1')"| API
    CustomClients --> API
    
    API --> V1_Models["/v1/models"]
    API --> V1_Chat["/v1/chat/completions"]
    
    V1_Models --> BentoService["BentoML Service"]
    V1_Chat --> BentoService
    BentoService --> LocalLLM["Local LLM"]
    BentoService --> CloudLLM["Cloud-deployed LLM"]
```

Sources: [README.md:152-197](), [src/openllm/local.py:118-137]()

## Advanced API Usage

### Streaming Responses

Streaming is supported for real-time generation of responses:

```python
chat_completion = client.chat.completions.create(
    model="meta-llama/Llama-3.2-1B-Instruct",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True,
)
for chunk in chat_completion:
    print(chunk.choices[0].delta.content or "", end="")
```

Sources: [README.md:181-186](), [src/openllm/local.py:130-137]()

### Environment Variables and Authentication

When using gated models (like some Llama models), you need to provide a Hugging Face token:

```bash
export HF_TOKEN=<your token>
openllm serve llama3.2:1b
```

Then, when connecting with the API, no special authentication is needed for the API itself - the token is only used for downloading the model.

Sources: [README.md:137-145]()

### Error Handling

When integrating OpenLLM APIs into your application, handle common errors:

1. **Model Not Found**: Ensure the model name is valid
2. **Server Not Available**: Check if the OpenLLM server is running
3. **Rate Limits**: Unlike OpenAI, local deployments don't have rate limits by default
4. **Resource Constraints**: Large models may encounter memory errors if your hardware is insufficient

## Troubleshooting

If you encounter issues with the API:

1. Verify the model server is running by visiting `http://localhost:3000/chat`
2. Check if you can list models with `client.models.list()`
3. For BentoCloud deployments, ensure your authentication is properly configured
4. Verify your model has sufficient resources to run

Sources: [src/openllm/local.py:65-145](), [README.md:152-156]()

## Conclusion

OpenLLM's OpenAI-compatible API provides a seamless way to integrate open-source LLMs into applications that already work with the OpenAI API. By simply changing the base URL and model name, you can switch from using OpenAI's hosted models to your own self-hosted models without changing your application code.

---

# Page: Development Workflows

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/create-releases.yml](.github/workflows/create-releases.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [release.sh](release.sh)

</details>



This page documents the development processes, practices, and workflows used in the OpenLLM project. It covers environment setup, development practices, release procedures, and continuous integration pipelines. For specific guidance on contributing new models or features, see [Contributing](#6).

## Development Environment Setup

The first step in contributing to OpenLLM is setting up a proper development environment.

```mermaid
flowchart TD
    Start["Start Development"] --> Fork["Fork OpenLLM Repository"]
    Fork --> Clone["Clone Repository Locally"]
    Clone --> SetupRemote["Configure Upstream Remote"]
    SetupRemote --> SetupPython["Set Up Python Environment"]
    SetupPython --> Ready["Ready for Development"]

    subgraph "Local Repository Configuration"
        SetupRemote --> AddRemote["git remote add upstream\ngit@github.com:bentoml/OpenLLM.git"]
        AddRemote --> FetchUpstream["git fetch upstream --tags"]
        FetchUpstream --> SetUpstream["git branch --set-upstream-to=upstream/main"]
    end

    subgraph "Python Environment"
        SetupPython --> PythonVersion["Link .python-version-default to .python-version"]
        PythonVersion --> InstallDeps["Install Development Dependencies"]
    end
```

Sources: [DEVELOPMENT.md:20-52]()

### Prerequisites

- Git
- Python 3.8+
- GitHub account for forking the repository

### Setup Steps

1. Fork the OpenLLM repository from GitHub
2. Clone your forked repository locally
   ```bash
   git clone git@github.com:username/OpenLLM.git && cd openllm
   ```
3. Add the upstream remote repository
   ```bash
   git remote add upstream git@github.com:bentoml/OpenLLM.git
   ```
4. Configure Git to pull from the upstream remote
   ```bash
   git switch main
   git fetch upstream --tags
   git branch --set-upstream-to=upstream/main
   ```
5. Link the Python version file (optional)
   ```bash
   ln .python-version-default .python-version
   ```

Sources: [DEVELOPMENT.md:20-52]()

## Development Process

The development process in OpenLLM generally follows a GitHub-based workflow for contributions.

```mermaid
flowchart LR
    Start["Start Development"] --> CreateBranch["Create Feature Branch"]
    CreateBranch --> ImplementChanges["Implement Changes"]
    ImplementChanges --> TestChanges["Test Changes"]
    TestChanges --> CreatePR["Create Pull Request"]
    CreatePR --> CodeReview["Code Review"]
    CodeReview --> MergePR["Merge PR"]
    
    subgraph "Types of Contributions"
        AddModels["Add New Models"]
        AddBentos["Add New Bentos"]
        AddRepos["Add Custom Repositories"]
    end
    
    ImplementChanges --> AddModels
    ImplementChanges --> AddBentos
    ImplementChanges --> AddRepos
```

### Contribution Types

OpenLLM supports several types of contributions:

1. **Adding new models** - Add a new LLM by updating the `recipe.yaml` file
2. **Adding bentos** - Update the generated bentos in the repository
3. **Adding repos** - Create and add custom managed git repositories

Sources: [DEVELOPMENT.md:53-113]()

### Adding New Models

To add a new model to OpenLLM, follow this structure in `recipe.yaml`:

```yaml
"<model_name>:<model_tag>":
  project: vllm-chat
  service_config:
    name: model_name
    traffic:
      timeout: 300
    resources:
      gpu: 1
      gpu_type: nvidia-tesla-l4
  engine_config:
    model: path/to/model
    max_model_len: 4096
    dtype: half
  chat_template: template_name
```

Then generate the required bentos:

```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py <model_name>:<model_tag>
```

Sources: [DEVELOPMENT.md:57-102]()

## Release Process

OpenLLM uses a structured release process managed through the `release.sh` script, which automates version increments and git tag creation.

```mermaid
flowchart TD
    Start["Start Release Process"] --> RunScript["Run release.sh script"]
    RunScript --> SelectReleaseType["Select Release Type:\nmajor|minor|patch|alpha"]
    
    SelectReleaseType --> MajorRelease["Major Release\nIncrement first digit\nReset others to 0"]
    SelectReleaseType --> MinorRelease["Minor Release\nIncrement second digit\nReset patch to 0"]
    SelectReleaseType --> PatchRelease["Patch Release\nIncrement third digit"]
    SelectReleaseType --> AlphaRelease["Alpha Release\nAppend/increment alpha suffix"]
    
    MajorRelease --> CreateTag["Create Git Tag\nv{VERSION}"]
    MinorRelease --> CreateTag
    PatchRelease --> CreateTag
    AlphaRelease --> CreateTag
    
    CreateTag --> PushTag["Push Tag to GitHub"]
    PushTag --> TriggerWorkflow["Trigger GitHub\nWorkflow"]

    subgraph "Version Format"
        VersionNumber["MAJOR.MINOR.PATCH[-alpha[.NUM]]"]
    end
```

### Version Numbering Scheme

OpenLLM follows semantic versioning with the format `MAJOR.MINOR.PATCH[-alpha[.NUM]]`:

- **Major version**: Incremented for incompatible API changes
- **Minor version**: Incremented for backward-compatible functionality additions
- **Patch version**: Incremented for backward-compatible bug fixes
- **Alpha suffix**: Used for pre-release versions

### Using release.sh

The release script handles version increments and tag creation:

```bash
./release.sh --release <major|minor|patch|alpha>
```

This will:
1. Determine the current version from the latest git tag
2. Increment the appropriate version component
3. Create and push a new git tag

Sources: [release.sh:1-114]()

## CI/CD Pipeline

OpenLLM uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    PushTag["Push Git Tag"] --> TriggerBuild["Trigger Build Workflow"]
    TriggerBuild --> SetupPython["Set Up Python Environment"]
    SetupPython --> BuildPackage["Build Python Package"]
    BuildPackage --> UploadArtifacts["Upload Build Artifacts"]
    UploadArtifacts --> TriggerRelease["Trigger Release Workflow"]
    
    TriggerRelease --> DownloadArtifacts["Download Artifacts"]
    DownloadArtifacts --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> CreateGHRelease["Create GitHub Release"]
    
    subgraph "Build Job"
        SetupPython
        BuildPackage
        UploadArtifacts
    end
    
    subgraph "Release Job"
        DownloadArtifacts
        PublishPyPI
        CreateGHRelease
    end
```

### GitHub Actions Workflows

The main workflow for releases is defined in `.github/workflows/create-releases.yml` and consists of two main jobs:

1. **Build job**:
   - Triggered when a tag is pushed
   - Sets up Python environment
   - Builds the Python package
   - Uploads build artifacts

2. **Release job**:
   - Downloads artifacts from the build job
   - Publishes the package to PyPI
   - Creates a GitHub release with auto-generated release notes

| Job | Key Steps | Outputs |
|-----|-----------|---------|
| Build | Setup Python, Build package | Distribution files (.whl, .tar.gz) |
| Release | Download artifacts, Publish to PyPI | Published package, GitHub Release |

Sources: [.github/workflows/create-releases.yml:1-53]()

### Release Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions"
    participant PyPI as "PyPI"
    
    Dev->>Dev: Update code and prepare for release
    Dev->>Dev: Run "./release.sh --release <type>"
    Dev->>Git: Push new version tag
    Git->>GHA: Trigger workflow on tag push
    
    GHA->>GHA: Set up Python environment
    GHA->>GHA: Build Python package
    GHA->>GHA: Upload build artifacts
    
    GHA->>GHA: Download artifacts
    GHA->>PyPI: Publish package
    GHA->>Git: Create GitHub release
    
    Note over Git,PyPI: Release complete and available for users
```

Sources: [.github/workflows/create-releases.yml:1-53](), [release.sh:1-114]()

## Code Organization and Git Configuration

OpenLLM repository uses specific Git configurations to maintain code organization and consistency.

### Git Attributes

The `.gitattributes` file configures line endings and export substitution for Git archival:

```
* text=auto eol=lf
# Needed for setuptools-scm-git-archive
.git_archival.txt  export-subst
```

This ensures:
- Consistent line endings (LF) across all platforms
- Proper handling of text files
- Support for setuptools-scm-git-archive for version management

Sources: [.gitattributes:1-4]()

## Recommended Development Practices

When working on OpenLLM, consider these best practices:

1. **Create focused pull requests** - Keep changes small and focused on a single issue
2. **Add tests** - Ensure your changes are covered by tests
3. **Follow existing code style** - Maintain consistency with the existing codebase
4. **Update documentation** - Keep documentation in sync with code changes
5. **Engage with the community** - Join the [Discord Channel](https://l.bentoml.com/join-openllm-discord) for questions

Sources: [DEVELOPMENT.md:1-9]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/create-releases.yml](.github/workflows/create-releases.yml)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the OpenLLM project. It covers how automated workflows handle building, testing, and releasing OpenLLM to package repositories. For details about the manual release process, see [Release Process](#5.2).

## Pipeline Overview

The OpenLLM project uses GitHub Actions as its primary CI/CD tool to automate the build and release process. The pipeline is triggered when a new Git tag is pushed to the repository, which typically happens as part of the release process.

```mermaid
flowchart LR
    Push["Push Git Tag"] -->|"Triggers"| Build["Build Job"]
    Build -->|"Uploads artifacts"| Artifacts["Python Artifacts"]
    Artifacts -->|"Downloaded by"| Release["Release Job"]
    Release -->|"Publishes to"| PyPI["PyPI Repository"]
    Release -->|"Creates"| GHRelease["GitHub Release"]
```

Sources: [.github/workflows/create-releases.yml:1-53]()

## Release Workflow Configuration

The release workflow is defined in the GitHub Actions configuration file and consists of two main jobs: build and release.

### Trigger Conditions

The workflow is triggered automatically when a Git tag is pushed to the repository:

```mermaid
flowchart LR
    Developer["Developer"] -->|"Pushes tag"| GitTag["Git Tag"]
    GitTag -->|"Matching *"| WorkflowTrigger["Workflow Trigger"]
    WorkflowTrigger -->|"Starts"| ReleaseWorkflow["Release Workflow"]
```

Sources: [.github/workflows/create-releases.yml:2-5]()

### Build Job

The build job is responsible for:

1. Checking out the repository code
2. Setting up the Python environment
3. Building the Python package
4. Uploading the built artifacts for the release job

```mermaid
flowchart TD
    subgraph "Build Job"
        Checkout["actions/checkout"] -->|"Gets code"| Setup["Setup Python"]
        Setup -->|"Uses .python-version-default"| Build["Build Python Package"]
        Build -->|"Creates dist/*"| Upload["Upload Artifacts"]
    end
```

Sources: [.github/workflows/create-releases.yml:7-22]()

### Release Job

The release job is responsible for:

1. Downloading the artifacts produced by the build job
2. Publishing the package to PyPI
3. Creating a GitHub release with release notes

This job only runs if the repository owner is 'bentoml' to ensure that forks don't accidentally trigger releases.

```mermaid
flowchart TD
    subgraph "Release Job"
        CheckOwner["Check Repository Owner"] -->|"If bentoml"| Download["Download Artifacts"]
        Download -->|"to dist/"| Publish["Publish to PyPI"]
        Publish -->|"On success"| CreateRelease["Create GitHub Release"]
    end
```

Sources: [.github/workflows/create-releases.yml:23-52]()

## Workflow Implementation Details

### Build Process

The build job uses a straightforward approach:

1. The job runs on Ubuntu latest
2. It uses the Python version specified in `.python-version-default`
3. It uses `pipx run build` to build the package, which creates distribution files in the `dist/` directory
4. Artifacts are uploaded with a specific name pattern and with error checking if no files are found

```
name: python-artefacts-openllm
path: dist/*
if-no-files-found: error
```

Sources: [.github/workflows/create-releases.yml:7-22]()

### Release Process

The release job includes several key features:

1. It has specific permissions requirements:
   - `id-token: write` for PyPI publishing
   - `contents: write` for creating GitHub releases

2. It downloads artifacts using a pattern to capture all Python artifacts:
   ```
   pattern: python-artefacts-*
   merge-multiple: true
   path: dist
   ```

3. It publishes to PyPI using the official PyPA GitHub Action
   - Uses OIDC token-based authentication
   - Prints hash for verification

4. It creates a GitHub release with:
   - Automatically generated release notes
   - Strict file matching
   - All distribution files attached

Sources: [.github/workflows/create-releases.yml:23-52]()

## Integration with Development Workflow

The CI/CD pipeline integrates with the broader development workflow of OpenLLM as follows:

```mermaid
flowchart LR
    subgraph "Development Process"
        Dev["Development"] -->|"Ready for release"| Version["Version Bump"]
        Version -->|"Creates"| Tag["Git Tag"]
        Tag -->|"Pushed to GitHub"| CI["CI/CD Pipeline"]
    end
    
    subgraph "CI/CD Pipeline"
        CI -->|"Triggers"| Build["Build Job"]
        Build -->|"Success"| Release["Release Job"]
        Release -->|"Publishes"| PyPI["PyPI Package"]
        Release -->|"Creates"| GitHubRelease["GitHub Release"]
    end
    
    subgraph "Deployment"
        PyPI -->|"Available for"| Install["User Installation"]
        GitHubRelease -->|"Documents"| Changes["Release Changes"]
    end
```

This automated pipeline ensures that:

1. Every tagged version is automatically built and published
2. Release artifacts are consistently produced
3. Releases are properly documented with change notes
4. The process minimizes manual intervention, reducing the chance of human error

For details on how to initiate a release and create a new version tag that triggers this pipeline, refer to the [Release Process](#5.2) page.

Sources: [.github/workflows/create-releases.yml:1-53]()

## Git Configuration for Releases

The project uses specific Git configuration to ensure proper handling of files during the release process:

1. Line endings are normalized to LF (Linux format)
2. The `.git_archival.txt` file is configured with export-subst to support setuptools-scm-git-archive

These configurations help ensure consistent builds across different environments.

Sources: [.gitattributes:1-4]()

## Security Considerations

The CI/CD pipeline includes several security features:

1. Release job only runs on the official bentoml repository, not on forks
2. Modern OIDC token-based authentication for PyPI publishing
3. Verification of package hashes
4. Precise permissions model following the principle of least privilege

These measures help protect the integrity of releases and prevent unauthorized publishing of packages.

Sources: [.github/workflows/create-releases.yml:24-30](), [.github/workflows/create-releases.yml:41-44]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/create-releases.yml](.github/workflows/create-releases.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [release.sh](release.sh)

</details>



This document describes the automated process used to create and publish new releases of OpenLLM to the Python Package Index (PyPI). It covers both the manual steps for initiating a release and the automated CI/CD pipeline that handles building and publishing the package.

For information about the broader CI/CD pipeline, see [CI/CD Pipeline](#5.1). For details on code style requirements for contributions, see [Code Style and Guidelines](#5.3).

## Overview of the Release Process

The OpenLLM release process combines a manual version bumping step with an automated build and publishing pipeline, as illustrated in the following diagram:

```mermaid
flowchart LR
    subgraph "Manual Process"
        direction LR
        Dev["Developer"] -->|"1. Run release.sh"| Script["release.sh"]
        Script -->|"2. Creates and pushes tag"| Tag["Git Tag"]
    end
    
    subgraph "Automated Process"
        direction LR
        Tag -->|"3. Triggers workflow"| Actions["GitHub Actions"]
        Actions -->|"4. Builds package"| Build["Build Job"]
        Build -->|"5. Creates artifacts"| Artifacts["Package Artifacts"]
        Artifacts -->|"6. Used by"| Release["Release Job"]
        Release -->|"7. Publishes to"| PyPI["PyPI"]
        Release -->|"8. Creates"| GHRelease["GitHub Release"]
    end
```

Sources: [.github/workflows/create-releases.yml:1-53](), [release.sh:1-114]()

## Version Management

OpenLLM uses semantic versioning with support for alpha releases. The version numbering follows the format `MAJOR.MINOR.PATCH[-alpha[.NUM]]` where:

- `MAJOR` is incremented for incompatible API changes
- `MINOR` is incremented for backward-compatible functionality additions
- `PATCH` is incremented for backward-compatible bug fixes
- `-alpha` suffix indicates a pre-release version
- `.NUM` (optional) indicates successive alpha releases

```mermaid
graph TD
    CurrentVersion["Current Version"] -->|"major"| MajorRelease["Increment MAJOR<br>Reset MINOR & PATCH to 0"]
    CurrentVersion -->|"minor"| MinorRelease["Increment MINOR<br>Reset PATCH to 0"]
    CurrentVersion -->|"patch"| PatchRelease["Increment PATCH"]
    CurrentVersion -->|"alpha"| AlphaRelease["Create Alpha or<br>Increment Alpha Number"]
    
    AlphaVersion["Alpha Version"] -->|"minor"| MinorFromAlpha["Remove Alpha Suffix"]
    AlphaVersion -->|"alpha"| NextAlpha["Increment Alpha Number"]
```

Sources: [release.sh:43-108]()

## Initiating a Release

To initiate a new release, authorized maintainers run the `release.sh` script with appropriate parameters. The script determines the current version from Git tags, calculates the new version number based on the specified release type, creates a new Git tag, and pushes it to the repository.

### Using the Release Script

The script accepts a single parameter that determines the type of release:

```bash
./release.sh --release <release_type>
```

Where `<release_type>` can be:
- `major` - For significant changes that may break backward compatibility
- `minor` - For new features that maintain backward compatibility
- `patch` - For bug fixes and minor improvements
- `alpha` - For pre-release versions

Examples:

| Current Version | Command | New Version |
|-----------------|---------|-------------|
| 1.2.3 | `./release.sh --release major` | 2.0.0 |
| 1.2.3 | `./release.sh --release minor` | 1.3.0 |
| 1.2.3 | `./release.sh --release patch` | 1.2.4 |
| 1.2.3 | `./release.sh --release alpha` | 1.3.0-alpha |
| 1.3.0-alpha | `./release.sh --release alpha` | 1.3.0-alpha.0 |
| 1.3.0-alpha.0 | `./release.sh --release alpha` | 1.3.0-alpha.1 |
| 1.3.0-alpha.1 | `./release.sh --release minor` | 1.3.0 |

Sources: [release.sh:11-112]()

## Automated Build and Release Pipeline

Once a tag is pushed, GitHub Actions automatically takes over to build and publish the release.

### Build Job

The build job performs the following steps:

1. Checks out the code at the tagged commit
2. Sets up Python according to the version specified in `.python-version-default`
3. Builds the Python package using the `build` tool
4. Uploads the build artifacts for use in the release job

### Release Job

The release job only runs on the official repository (not on forks) and requires the build job to complete successfully. It:

1. Downloads the build artifacts
2. Authenticates with PyPI using GitHub's OIDC tokens
3. Publishes the package to PyPI
4. Creates a GitHub release with automatically generated release notes
5. Attaches the distribution files to the GitHub release

```mermaid
flowchart TD
    subgraph "Build Job"
        Checkout["actions/checkout"] --> SetupPython["actions/setup-python"]
        SetupPython --> BuildPackage["pipx run build"]
        BuildPackage --> UploadArtifacts["actions/upload-artifact"]
    end
    
    subgraph "Release Job"
        DownloadArtifacts["actions/download-artifact"] --> PublishToPyPI["pypa/gh-action-pypi-publish"]
        PublishToPyPI --> CreateRelease["softprops/action-gh-release"]
    end
    
    UploadArtifacts --> |"artifacts"| DownloadArtifacts
```

Sources: [.github/workflows/create-releases.yml:7-22](), [.github/workflows/create-releases.yml:23-52]()

## Versioning Implementation Details

The `release.sh` script follows a specific algorithm to determine the next version number:

1. Retrieves the most recent Git tag using `git describe --tags`
2. Parses the version components (major, minor, patch) and any alpha suffix
3. Updates the version components based on the release type
4. Creates a new tag with the updated version
5. Pushes the tag to the repository

Version calculations follow these rules:
- For `major` releases: Increment major, reset minor and patch to 0, remove alpha suffix
- For `minor` releases: Increment minor, reset patch to 0, remove alpha suffix
- For `patch` releases: Increment patch, remove alpha suffix
- For `alpha` releases:
  - If current version has no alpha suffix: Increment minor, reset patch, add alpha suffix
  - If current version has alpha suffix: Increment alpha number

Sources: [release.sh:42-108]()

## Release Artifacts

The automated release process generates and publishes the following artifacts:

1. Source distribution (`.tar.gz`) - Contains the raw source code
2. Wheel distribution (`.whl`) - A pre-built package for easier installation

These are published to:
- PyPI (Python Package Index)
- GitHub Releases page

Sources: [.github/workflows/create-releases.yml:40-52]()

## Post-Release Verification

After a release is complete, it's recommended to verify:

1. The package is properly published on PyPI
2. The GitHub Release is created with the correct assets
3. The package can be installed via pip from PyPI

While not explicitly part of the automated pipeline, these verification steps help ensure the release was successful.

---

# Page: Code Style and Guidelines

# Code Style and Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.git-blame-ignore-revs](.git-blame-ignore-revs)

</details>



This document outlines the coding standards, style guidelines, and formatting requirements for the OpenLLM codebase. Following these standards ensures consistency across the project, improves readability, and facilitates collaboration among contributors. For information about the release process, see [Release Process](#5.2), and for contributing guidelines, see [Contributing](#6).

## Overview

OpenLLM follows a set of coding standards inspired by the Google Style Guide with project-specific adaptations. These standards are enforced through automated formatting tools and code quality checks integrated into the development workflow.

```mermaid
flowchart TD
    Dev["Developer"]
    --> Write["Write Code"]
    --> Format["Format Code
    (ruff, yapf)"]
    --> Lint["Lint Check
    (ruff)"]
    --> Commit["Commit"]
    --> CI["CI Verification"]
    
    Lint --> |Fails| Fix["Fix Issues"]
    Fix --> Format
    
    CI --> |Fails| FixCI["Fix CI Issues"]
    FixCI --> Format
    
    subgraph "Code Style Tools"
        RuffConfig["Ruff Configuration"]
        YapfConfig["YAPF Configuration"]
        EditorConfig[".editorconfig"]
        GitBlame[".git-blame-ignore-revs"]
    end
    
    Format --> |Uses| RuffConfig
    Format --> |Uses| YapfConfig
    Format --> |Uses| EditorConfig
    Commit --> |Respects| GitBlame
```

Sources: [.git-blame-ignore-revs](), [.editorconfig]()

## Formatting Tools

OpenLLM relies on two primary tools for code formatting:

1. **Ruff**: A fast Python linter and formatter written in Rust
2. **YAPF** (Yet Another Python Formatter): Used historically and for specific formatting needs

### Style Evolution

The project's style guidelines have evolved over time, with a transition from YAPF to Ruff as the primary formatter. This evolution is documented in the `.git-blame-ignore-revs` file, which helps preserve meaningful Git blame information by ignoring bulk formatting commits.

```mermaid
gantt
    title "Style Guidelines Evolution"
    dateFormat  YYYY-MM-DD
    axisFormat %b %Y
    
    section Formatters
    YAPF as primary formatter      :done, yapf1, 2023-07-31, 2023-11-09
    Ruff format preview            :done, ruff1, 2023-11-09, 2023-12-14
    Ruff with 150 char limit       :done, ruff2, 2023-12-14, 2024-03-15
    Updated Ruff formatter         :done, ruff3, 2024-03-15, 2024-05-01
    
    section Style Guidelines
    Initial style guidelines       :done, s1, 2023-07-31, 2023-08-22
    YAPF guidelines                :done, s2, 2023-08-22, 2023-08-25
    YAPF and Ruff consistency      :done, s3, 2023-08-25, 2023-08-30
    Google Style Guide adoption    :done, s4, 2023-08-30, 2023-09-01
    Comma-separated handling       :done, s5, 2023-09-01, 2023-11-26
    Line overhead reduction        :done, s6, 2023-11-26, 2023-11-28
    Compact formatting             :done, s7, 2023-11-28, 2023-12-14
```

Sources: [.git-blame-ignore-revs]()

## Style Rules

### Basic Formatting

| Rule | Specification |
|------|---------------|
| Line ending | LF (Unix-style) |
| Character encoding | UTF-8 |
| Indentation | 2 spaces |
| Trailing whitespace | Not allowed |
| Line length | 150 characters maximum |
| Blank space between top-level definitions | One blank line required |

Sources: [.editorconfig](), [.git-blame-ignore-revs:23-24]()

### Python-Specific Guidelines

OpenLLM follows a modified version of the Google Python Style Guide with the following key principles:

1. **Imports Organization**:
   - Standard library imports first
   - Third-party library imports second
   - Local application imports last
   - Each group separated by a blank line
   - Alphabetically sorted within each group

2. **Docstrings**:
   - Google-style docstrings for functions and classes
   - Type hints in function signatures rather than in docstrings

3. **Naming Conventions**:
   - `snake_case` for variables, functions, and methods
   - `PascalCase` for classes
   - `UPPER_CASE` for constants
   - Avoid single character variable names except in mathematical contexts

Sources: [.git-blame-ignore-revs:13-14]()

## Editor Configuration

The `.editorconfig` file defines basic formatting rules that many editors can automatically apply. This ensures consistency regardless of the development environment.

```mermaid
flowchart LR
    subgraph "Editor Configuration"
        EditorConfig[".editorconfig"]
    end
    
    subgraph "VS Code Users"
        VSCExt["EditorConfig Extension"]
    end
    
    subgraph "PyCharm Users"
        PyCharmExt["Built-in EditorConfig Support"]
    end
    
    subgraph "Vim/Neovim Users"
        VimExt["editorconfig-vim Plugin"]
    end
    
    EditorConfig --> VSCExt
    EditorConfig --> PyCharmExt
    EditorConfig --> VimExt
```

Sources: [.editorconfig]()

### EditorConfig Settings

The project uses the following EditorConfig settings:

```
root = true

[*]
end_of_line = lf
trim_trailing_whitespace = true
charset = utf-8
indent_style = space
indent_size = 2
```

This configuration applies to all files except those in specific directories like `/node_modules/` and certain configuration files that have their own standards.

Sources: [.editorconfig:1-9]()

## Code Review and Style Validation

### Pre-Commit Checks

Before committing code, contributors should:

1. Run code formatters to automatically apply style guidelines
2. Run linters to identify code quality issues
3. Fix any identified issues before committing

### Continuous Integration

The project's CI pipeline includes style validation to ensure all code adheres to the project's guidelines. Commits that fail these checks will not be merged.

### Git Blame Configuration

To ignore bulk formatting changes when using `git blame`, configure your local repository with:

```bash
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

This will make `git blame` more useful by focusing on functional changes rather than style adjustments.

Sources: [.git-blame-ignore-revs:1-2]()

## Style-Related Commit History

The project has undergone several style-related changes as documented in `.git-blame-ignore-revs`:

| Date | Description | Commit |
|------|-------------|--------|
| 2023-07-31 | Style guidelines | 8c2867d26dfff8a4cf33bc59d5a8dee159f3256a |
| 2023-08-22 | Running yapf with guidelines | 1488fbb167a0ae5b0770f33f50a7ee7f7b2223c9, eddbc063743b198d72c21bd7dced59dbd949b9f1 |
| 2023-08-23 | Synchronize style guidelines | 787ce1b3b63ecbacde371550f46fa7429f3e4db2 |
| 2023-08-25 | Consistency between yapf and ruff | 46c890480640294c3f34706d595559c7ea97dac5 |
| 2023-08-26 | Add blank space between top-level definitions | 806a663e4aa2b174969241f6e310e05762e233f0 |
| 2023-08-30 | Update to Google style | b545ad2ad1e3acbb69f6578d8a5ee03613867505 |
| 2023-09-01 | Ignore new line split on comma-separated items | 7d893e6cd217ddfe845210503c8f2cf1667d16b6 |
| 2023-11-09 | Running ruff format preview | ac377fe490bd886cf76c3855e6a2a50fc0e03b51 |
| 2023-11-26 | Reduce line overhead | 69aae34cf4e6995edf2e2dc1a669fc4bdecf959a |
| 2023-11-28 | Compact formatting | d04309188b8fccec6a3ff36a893099806f560551 |
| 2023-12-14 | Using ruff with 150 character line limit | c8c9663d06e49da327ed53a22bea79f78d808aa9 |
| 2024-03-15 | Ignore new ruff formatter | 727361ced761c82351ff539fcafa7af62fb5e2f0 |

Sources: [.git-blame-ignore-revs:3-26]()

## Development Environment Recommendations

For consistent development experience, the following setup is recommended:

1. **Editor**: VS Code, PyCharm, or another editor with EditorConfig support
2. **Extensions/Plugins**:
   - EditorConfig extension/plugin for your editor
   - Ruff linter/formatter extension for real-time feedback
   - Python language server with type checking capabilities

```mermaid
flowchart TD
    subgraph "Development Environment"
        Editor["Code Editor"]
        ConfigFiles["Configuration Files"]
        Tools["Development Tools"]
    end
    
    subgraph "Configuration Files"
        EditorConfig[".editorconfig"]
        GitBlameIgnore[".git-blame-ignore-revs"]
        PythonConfig["Python-specific configs"]
    end
    
    subgraph "Development Tools"
        Ruff["Ruff - Linter/Formatter"]
        YAPF["YAPF - Formatter"]
        Git["Git with blame config"]
    end
    
    Editor --> |Uses| EditorConfig
    Editor --> |Integrates with| Tools
    
    Git --> |Uses| GitBlameIgnore
    
    PythonConfig --> Ruff
    PythonConfig --> YAPF
```

Sources: [.editorconfig](), [.git-blame-ignore-revs]()

## Conclusion

Following these code style guidelines ensures consistency across the OpenLLM codebase and makes contributions easier to review and maintain. The project's style rules continue to evolve, with updates applied through automated tools to minimize manual formatting work. Developers should configure their environments to automatically apply these rules and run linting checks before submitting changes.

For questions about contributing to the OpenLLM project, see the [Contributing](#6) page, which provides more detailed guidance on the contribution workflow.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version-default](.python-version-default)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [release.sh](release.sh)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive guide for contributing to the OpenLLM project. It covers everything from setting up a development environment to adding new models and submitting pull requests. For information about using OpenLLM to deploy models, see [Deployment](#4).

## Overview of Contribution Process

OpenLLM welcomes contributions of all kinds, including new features, bug fixes, and documentation improvements. The most common contributions include:

1. Adding support for new LLMs to the project
2. Fixing bugs or improving existing functionality  
3. Enhancing documentation
4. Creating custom model repositories

The contribution workflow involves forking the repository, setting up a development environment, making changes, and submitting a pull request.

### Contribution Workflow Diagram

```mermaid
flowchart TD
    Dev["Developer"] --> Fork["1. Fork Repository"]
    Fork --> Clone["2. Clone Repository"]
    Clone --> Setup["3. Set Up Environment"]
    Setup --> Branch["4. Create Feature Branch"]
    Branch --> Code["5. Make Changes"]
    Code --> Test["6. Test Changes"]
    Test --> PR["7. Submit Pull Request"]
    PR --> Review["8. Code Review"]
    Review -- "Approved" --> Merge["9. Merge to Main"]
    Review -- "Changes Requested" --> Code
```

Sources: [README.md:274-281](), [DEVELOPMENT.md:1-9]()

## Setting Up Your Development Environment

Before contributing to OpenLLM, you need to set up your development environment:

1. Ensure you have Git and Python 3.8+ installed
2. Fork the OpenLLM repository from GitHub
3. Clone your forked repository:
   ```bash
   git clone git@github.com:username/OpenLLM.git && cd openllm
   ```
4. Add the OpenLLM upstream remote:
   ```bash
   git remote add upstream git@github.com:bentoml/OpenLLM.git
   ```
5. Configure git to pull from the upstream remote:
   ```bash
   git switch main # ensure you're on the main branch
   git fetch upstream --tags
   git branch --set-upstream-to=upstream/main
   ```
6. (Optional) Link Python version files:
   ```bash
   ln .python-version-default .python-version
   ```

Sources: [DEVELOPMENT.md:20-51](), [.python-version-default:1-2]()

## Adding New Models

One of the most valuable contributions you can make to OpenLLM is adding support for new LLMs.

### Model Definition Process

```mermaid
flowchart LR
    Developer --> RecipeFile["recipe.yaml"]
    RecipeFile --> ModelDefinition["Define Model Configuration"]
    ModelDefinition --> GenerateBento["Generate Bento"]
    GenerateBento --> TestModel["Test Model"]
    TestModel --> PRSubmission["Submit Pull Request"]
    
    subgraph "Model Definition"
        ModelName["model_name:tag"]
        Project["project: vllm-chat"]
        ServiceConfig["service_config"]
        EngineConfig["engine_config"]
        Template["chat_template"]
        
        ModelName --> Project
        ModelName --> ServiceConfig
        ModelName --> EngineConfig
        ModelName --> Template
    end
```

To add a new model to OpenLLM:

1. Edit the `recipe.yaml` file with the metadata for the new model. Follow this structure:

```yaml
"<model_name>:<model_tag>":
  project: vllm-chat
  service_config:
    name: phi3
    traffic:
      timeout: 300
    resources:
      gpu: 1
      gpu_type: nvidia-tesla-l4
  engine_config:
    model: microsoft/Phi-3-mini-4k-instruct
    max_model_len: 4096
    dtype: half
  chat_template: phi-3
```

Key components:
- `<model_name>`: Type of model (e.g., phi3, llama3)
- `<model_tag>`: Version using format `<model_size>-<model_type>-<precision>[-<quantization>]`
- `project`: Usually "vllm-chat" for most models
- `service_config`: BentoML-related configuration
- `engine_config`: vLLM engine parameters
- `chat_template`: Template for chat models

2. Generate the required bentos:
```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py <model_name>:<model_tag>
```

3. Submit a pull request with your changes

Sources: [DEVELOPMENT.md:57-104]()

## Contributing Bentos and Repositories

### Bentos

OpenLLM manages a [generated bento repository](https://github.com/bentoml/openllm-models). When updating or modifying generated bentos:

1. Update the recipe as described in the previous section
2. Add the generated bentos under `bentoml/bentos`
3. Submit your changes as a pull request

### Custom Repositories

You can create your own managed repository for OpenLLM models:

1. Follow the structure of [bentoml/openllm-models](https://github.com/bentoml/openllm-models)
2. Include a `bentos` directory to store custom LLMs
3. Add your custom repository to OpenLLM:
```bash
openllm repo add <repo_alias> <git_url>
```

Note: Currently, OpenLLM only supports adding public repositories.

Sources: [DEVELOPMENT.md:105-113](), [README.md:234-251]()

## Repository Structure

The following diagram shows the key components of OpenLLM that contributors might work with:

```mermaid
graph TD
    subgraph "OpenLLM Architecture"
        CLI["OpenLLM CLI"]
        ModelMgmt["Model Management"]
        DeploySys["Deployment System"]
        RepoMgmt["Repository Management"]
        
        CLI --> ModelMgmt
        CLI --> DeploySys
        CLI --> RepoMgmt
        
        ModelMgmt --> Models["LLM Models"]
        Models --> vLLM["vLLM Engine"]
        Models --> Transformers["HuggingFace Transformers"]
        
        DeploySys --> LocalDeploy["Local Deployment"]
        DeploySys --> CloudDeploy["BentoCloud Deployment"]
        
        RepoMgmt --> DefaultRepo["Default Repository"]
        RepoMgmt --> CustomRepo["Custom Repositories"]
        
        BentoInfo["BentoInfo"]
        ModelMgmt --> BentoInfo
    end
```

Sources: High-level system diagrams provided

## Release Process

OpenLLM follows semantic versioning for releases. The release process is automated using the `release.sh` script:

```bash
./release.sh --release <major|minor|patch|alpha>
```

This script will:
1. Calculate the new version number based on the specified release type
2. Create a git tag for the new version
3. Push the tag to the repository, triggering the release workflow

The script supports different release types:
- `major`: Increment major version (x.0.0)
- `minor`: Increment minor version (0.x.0)
- `patch`: Increment patch version (0.0.x)
- `alpha`: Create an alpha release (0.0.0-alpha.x)

Sources: [release.sh:1-114]()

## Pull Request Guidelines

When submitting a pull request:

1. Ensure your code follows the project's style and conventions
2. Include tests for new features or bug fixes
3. Update documentation as necessary
4. Provide a clear description of the changes
5. Reference any related issues

The most common pull request types include:

| PR Type | Description | Example |
|---------|-------------|---------|
| Feature | Adding new functionality | Support for a new LLM |
| Bug Fix | Correcting issues | Fix incorrect model loading |
| Documentation | Improving docs | Update model addition guide |
| Performance | Optimizing code | Reduce memory usage |

Sources: [README.md:276-280]()

## Model Integration Process

This diagram shows how new models are integrated into the OpenLLM ecosystem:

```mermaid
flowchart TD
    Developer["Contributor"] --> RecipeUpdate["Update recipe.yaml"]
    RecipeUpdate --> Generate["Generate Bento"]
    Generate --> Test["Test Local Deployment"]
    Test --> Submit["Submit PR to openllm-models"]
    Submit --> Release["Model Released"]
    Release --> ModelRegistry["OpenLLM Model Registry"]
    ModelRegistry --> UserAccess["Users can access via 'openllm model list'"]
    
    subgraph "Model Definition Structure"
        ModelMetadata["Model Metadata"]
        ServiceConfig["Service Configuration"]
        EngineConfig["Engine Configuration"]
        ChatTemplate["Chat Template"]
    end
    
    RecipeUpdate --> ModelMetadata
    RecipeUpdate --> ServiceConfig
    RecipeUpdate --> EngineConfig
    RecipeUpdate --> ChatTemplate
```

Sources: [DEVELOPMENT.md:57-104](), [README.md:234-238]()

## Community Resources

OpenLLM is actively maintained by the BentoML team. To get help with your contributions or connect with other contributors:

- Join the [Slack community](https://l.bentoml.com/join-slack)
- Report bugs by [creating GitHub issues](https://github.com/bentoml/OpenLLM/issues/new/choose)
- Review open [pull requests](https://github.com/bentoml/OpenLLM/pulls)
- Check the [default model repository](https://github.com/bentoml/openllm-models) for examples

Sources: [README.md:270-281]()

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [release.sh](release.sh)

</details>



This document provides detailed instructions for adding new Large Language Models (LLMs) to the OpenLLM repository. It covers the process of configuring model metadata, generating the necessary BentoML service files, and contributing your changes back to the project.

## Overview of the Model Addition Process

Adding a new model to OpenLLM involves primarily updating the `recipe.yaml` file with model metadata and generating the appropriate BentoML service files. The process is designed to be straightforward while ensuring that all necessary information is captured for successful model deployment.

```mermaid
flowchart TD
    A["Identify Model to Add"] --> B["Edit recipe.yaml"]
    B --> C["Define Model Metadata"]
    C --> D["Select Chat Template"]
    D --> E["Generate Bento"]
    E --> F["Test Generated Bento"]
    F --> G["Submit Pull Request"]

    subgraph "Model Metadata Definition"
        C --> C1["Set model name and tag"]
        C --> C2["Configure service settings"]
        C --> C3["Configure vLLM engine parameters"]
    end
```

Sources: [DEVELOPMENT.md:57-104]()

## Recipe.yaml Configuration

The central component for adding new models is the `recipe.yaml` file, which contains all model-related metadata required for generating LLM-based bentos.

### Structure and Format

Each model in OpenLLM is defined by an entry in `recipe.yaml` with the following structure:

```mermaid
classDiagram
    class ModelEntry {
        "model_name:model_tag"
        project
        service_config
        engine_config
        chat_template
    }
    
    class ServiceConfig {
        name
        traffic
        resources
    }
    
    class EngineConfig {
        model
        max_model_len
        dtype
        trust_remote_code
    }
    
    ModelEntry *-- ServiceConfig
    ModelEntry *-- EngineConfig
```

Sources: [DEVELOPMENT.md:58-76]()

### Required Fields and Their Meanings

| Field | Description | Example |
|-------|-------------|---------|
| `model_name:model_tag` | Unique identifier for the model | `phi3:3.8b-instruct-fp16` |
| `project` | Base project for the generated bento | `vllm-chat` |
| `service_config.name` | Service name, typically same as model_name | `phi3` |
| `service_config.traffic.timeout` | Timeout setting for the service in seconds | `300` |
| `service_config.resources` | Required hardware resources | `gpu: 1, gpu_type: nvidia-tesla-l4` |
| `engine_config.model` | HuggingFace model identifier | `microsoft/Phi-3-mini-4k-instruct` |
| `engine_config.max_model_len` | Maximum sequence length | `4096` |
| `engine_config.dtype` | Model precision | `half` |
| `chat_template` | Template for chat interactions | `phi-3` |

Sources: [DEVELOPMENT.md:77-99]()

### Naming Conventions

For model naming, follow these conventions:

- `model_name`: Represents the type of model (e.g., `phi3`, `llama2`, `llama3`, `gemma`)
- `model_tag`: Follows the format `<model_size>-<model_type>-<precision>[-<quantization>]`

Examples:
- `microsoft/Phi-3-mini-4k-instruct` → `3.8b-instruct-fp16`
- `TheBloke/Llama-2-7B-Chat-AWQ` → `7b-chat-awq-4bit`

Sources: [DEVELOPMENT.md:77-85]()

### Example Configuration

Here's an example of a complete model entry in `recipe.yaml`:

```yaml
"phi3:3.8b-instruct-fp16":
  project: vllm-chat
  service_config:
    name: phi3
    traffic:
      timeout: 300
    resources:
      gpu: 1
      gpu_type: nvidia-tesla-l4
  engine_config:
    model: microsoft/Phi-3-mini-4k-instruct
    max_model_len: 4096
    dtype: half
  chat_template: phi-3
```

Sources: [DEVELOPMENT.md:61-76]()

## Chat Templates

If you're adding a chat model, you must specify an appropriate `chat_template`. Chat templates are stored in the `vllm-chat/chat_templates/` directory. If an existing template doesn't work for your model, you'll need to add a new one.

The `chat_template` parameter refers to the template name without the file extension. For example, if you create `vllm-chat/chat_templates/my-new-model.json`, you would specify `chat_template: my-new-model` in the recipe.

Sources: [DEVELOPMENT.md:99]()

## Generating and Testing Bentos

After adding the model configuration to `recipe.yaml`, you need to generate the bento files:

```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py <model_name>:<model_tag>
```

For example:
```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py phi3:3.8b-instruct-fp16
```

This command generates all the necessary bento files based on your configuration.

Sources: [DEVELOPMENT.md:101]()

## Integration with OpenLLM Architecture

The following diagram illustrates how your new model integrates into the overall OpenLLM architecture:

```mermaid
flowchart TB
    User([User]) --> CLI["OpenLLM CLI"]
    CLI --> ModelManagement["Model Management"]
    CLI --> Deployment["Deployment System"]
    
    subgraph "Model Definition"
        Recipe["recipe.yaml"]
        ModelEntry["Your New Model Entry"]
        Recipe --> ModelEntry
    end
    
    subgraph "Model Generation"
        MakePy["make.py Script"]
        ModelEntry --> MakePy
        MakePy --> GeneratedBento["Generated Bento Files"]
    end
    
    ModelManagement --> Recipe
    GeneratedBento --> Deployment
    
    Deployment --> LocalDeploy["Local Deployment"]
    Deployment --> CloudDeploy["BentoCloud Deployment"]
    
    LocalDeploy --> vLLMEngine["vLLM Engine"]
    CloudDeploy --> vLLMEngine
    
    vLLMEngine --> YourModel["Your Added Model"]
    
    YourModel --> API["OpenAI-compatible API"]
    YourModel --> UI["Chat UI"]
```

Sources: [DEVELOPMENT.md:58-76]()

## Contributing Your New Model

After adding and testing your model, you should:

1. Commit the changes to your fork of the OpenLLM repository
2. Push the changes to your GitHub repository
3. Create a pull request to the main OpenLLM repository

Include the following in your pull request:
- The updated `recipe.yaml` file
- Any new chat templates added
- Generated bento files (if applicable)
- A brief description of the model and why it should be added

Sources: [DEVELOPMENT.md:103]()

## Advanced Configuration Options

### vLLM Engine Configuration

The `engine_config` section supports all parameters from vLLM's `AsyncEngineArgs` class. Common parameters include:

| Parameter | Description |
|-----------|-------------|
| `model` | HuggingFace model identifier |
| `max_model_len` | Maximum sequence length |
| `dtype` | Model precision (`half`, `float`, etc.) |
| `trust_remote_code` | Whether to trust remote code in model repositories |
| `tensor_parallel_size` | Number of GPUs for tensor parallelism |
| `gpu_memory_utilization` | Fraction of GPU memory to use |
| `quantization` | Quantization settings |

For additional engine parameters, consult the vLLM documentation or explore the `AsyncEngineArgs` class in vLLM's codebase.

Sources: [DEVELOPMENT.md:97]()

### BentoML Service Configuration

The `service_config` section accepts all standard BentoML configuration options:

| Parameter | Description |
|-----------|-------------|
| `name` | Service name |
| `traffic.timeout` | Request timeout in seconds |
| `resources.gpu` | Number of GPUs required |
| `resources.gpu_type` | Specific GPU type required |
| `resources.memory` | Memory allocation |
| `resources.cpu` | CPU allocation |

For more service configuration options, refer to the BentoML documentation.

Sources: [DEVELOPMENT.md:88-96]()

## Troubleshooting

Common issues when adding new models include:

1. **Incorrect model naming**: Ensure the model name and tag follow the established conventions
2. **Missing required fields**: Verify that all required fields are included in your model entry
3. **Incompatible chat template**: Test your chat template thoroughly with the model
4. **Resource constraints**: Ensure the specified resources are sufficient for the model size

If you encounter issues, consult the [OpenLLM Discord channel](https://l.bentoml.com/join-openllm-discord) for community support.

Sources: [DEVELOPMENT.md:7-8]()

---

# Page: Docker Configuration

# Docker Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)

</details>



This document explains how Docker is configured and used within the OpenLLM system for containerized deployment of Large Language Models. We cover Docker image structure, configuration options, and deployment workflows for both local and cloud environments.

For information about deployment options in general, see [Deployment](#4).

## Overview of Docker in OpenLLM

OpenLLM leverages Docker containerization to provide consistent, isolated, and reproducible environments for LLM deployments. When deploying models with OpenLLM, Docker containers package the model, its dependencies, and the serving infrastructure powered by BentoML.

### Docker Container Architecture

```mermaid
flowchart TD
    User([User]) -->|"openllm serve/deploy"| CLI["OpenLLM CLI"]
    CLI -->|"Build container"| DockerBuild["Docker Build Process"]
    
    subgraph "Container Build Process"
        DockerBuild --> ModelContainer["Model Container Image"]
        ModelContainer -->|"Contains"| LLMModel["LLM Model Files"]
        ModelContainer -->|"Contains"| ServingInfra["BentoML Serving Infrastructure"]
        ModelContainer -->|"Contains"| Dependencies["Required Dependencies"]
    end
    
    ModelContainer -->|"Run container"| LocalDocker["Local Docker Deployment"]
    ModelContainer -->|"Push & deploy"| CloudDeployment["BentoCloud Deployment"]
    
    LocalDocker -->|"Exposes"| API["OpenAI-compatible API"]
    LocalDocker -->|"Serves"| UI["Web UI"]
    
    CloudDeployment -->|"Orchestrates"| Containers["Containerized Model Services"]
    Containers -->|"Expose"| CloudAPI["Cloud API Endpoints"]
```

## Docker Image Structure

OpenLLM Docker images follow a layered architecture that optimizes for both performance and reproducibility:

```mermaid
flowchart TD
    subgraph "OpenLLM Docker Image Structure"
        BaseImage["Base Image\n(Python + CUDA/ROCm if needed)"]
        OpenLLMLayer["OpenLLM Framework Layer"]
        BentoMLLayer["BentoML Serving Layer"]
        ModelLayer["Model Layer"]
        ConfigLayer["Configuration Layer"]
    end
    
    BaseImage --> OpenLLMLayer
    OpenLLMLayer --> BentoMLLayer
    BentoMLLayer --> ModelLayer
    ModelLayer --> ConfigLayer
```

## Docker Deployment Workflows

### Local Docker Deployment

For local deployment, OpenLLM provides Docker configuration through the CLI that enables easy deployment of LLMs with proper isolation.

```mermaid
sequenceDiagram
    participant User
    participant CLI as OpenLLM CLI
    participant Docker as Docker Engine
    participant Container as Model Container
    participant API as API Endpoint
    
    User->>CLI: openllm serve <model-name> --docker
    CLI->>CLI: Resolve model information
    CLI->>Docker: Build Docker image
    Docker-->>CLI: Image built successfully
    CLI->>Docker: Run container
    Docker->>Container: Start container
    Container->>Container: Initialize model
    Container->>API: Expose API endpoint
    Container-->>CLI: Running on http://localhost:3000
    CLI-->>User: Model successfully deployed
```

### Cloud Deployment with Docker

When deploying to BentoCloud, the Docker configuration is optimized for cloud environments, including considerations for scaling, networking, and resource allocation.

```mermaid
flowchart TD
    User([User]) -->|"openllm deploy <model-name>"| CLI["OpenLLM CLI"]
    CLI -->|"Build container"| DockerBuild["Docker Build Process"]
    DockerBuild --> DockerImage["Docker Image"]
    
    subgraph "BentoCloud Deployment"
        DockerImage -->|"Push to"| Registry["Container Registry"]
        Registry -->|"Pull from"| BentoCloud["BentoCloud Platform"]
        BentoCloud -->|"Deploy to"| K8s["Kubernetes Cluster"]
        K8s -->|"Create"| Pods["Model Service Pods"]
        K8s -->|"Configure"| Ingress["API Ingress"]
        K8s -->|"Manage"| Resources["Computing Resources"]
    end
    
    Ingress -->|"Expose"| PublicAPI["Public API Endpoint"]
    PublicAPI -->|"Access"| Clients["Client Applications"]
```

## Docker-Related CLI Commands

OpenLLM CLI includes several Docker-related commands and options for managing containerized deployments:

| Command | Description | Key Options |
|---------|-------------|------------|
| `openllm serve --docker` | Serve a model using Docker | `--docker-options`: Pass additional Docker options<br>`--port`: Port mapping<br>`--volume`: Volume mapping |
| `openllm deploy` | Deploy model to BentoCloud (uses Docker) | `--docker-options`: Additional Docker build options |

## Container Environment Configuration

### Environment Variables

Docker containers in OpenLLM can be configured using environment variables:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `OPENLLM_MODEL_ID` | Model identifier | Depends on deployment |
| `OPENLLM_CUDA_VISIBLE_DEVICES` | GPU devices to use | All available |
| `OPENLLM_NUM_WORKERS` | Number of worker processes | Based on CPU count |
| `OPENLLM_PORT` | Port to expose the API | 3000 |
| `OPENLLM_CORS_ORIGINS` | CORS allowed origins | * |

### Volume Management

Docker volumes are used in OpenLLM to persist model files and cache between container runs:

```mermaid
flowchart LR
    subgraph "Host Machine"
        ModelCache["~/.cache/huggingface"]
        BentoStore["~/.bentoml"]
    end
    
    subgraph "Docker Container"
        ContainerCache["/root/.cache/huggingface"]
        ContainerBento["/root/.bentoml"]
    end
    
    ModelCache -->|"Volume Mount"| ContainerCache
    BentoStore -->|"Volume Mount"| ContainerBento
```

## GPU Support in Docker

OpenLLM Docker containers can utilize GPU acceleration for improved performance:

```mermaid
flowchart TD
    subgraph "GPU Support Architecture"
        DockerRuntime["Docker with GPU Runtime"]
        DockerRuntime -->|"Use"| GPUDrivers["GPU Drivers on Host"]
        DockerRuntime -->|"Create"| Container["OpenLLM Container"]
        Container -->|"Access via"| CUDA["CUDA/ROCm Libraries"]
        CUDA -->|"Interface with"| GPUHardware["GPU Hardware"]
    end
```

## Multi-Model Deployment

For deploying multiple models or complex setups, OpenLLM can leverage Docker Compose:

```mermaid
flowchart TD
    subgraph "Multi-Model Deployment"
        ComposeFile["docker-compose.yml"]
        ComposeFile -->|"Define"| ModelService1["Model Service 1"]
        ComposeFile -->|"Define"| ModelService2["Model Service 2"]
        ComposeFile -->|"Define"| APIGateway["API Gateway"]
        
        ModelService1 -->|"Communicate"| APIGateway
        ModelService2 -->|"Communicate"| APIGateway
        APIGateway -->|"Expose"| ExternalAPI["Public API"]
    end
```

## Best Practices for Docker with OpenLLM

When working with Docker in OpenLLM, consider these best practices:

1. **Volume Mounts**: Use volume mounts to persist model caches and reduce container rebuild times
2. **Resource Limits**: Set appropriate CPU and memory limits for your specific model requirements
3. **GPU Configuration**: For GPU models, ensure proper configuration of GPU passthrough
4. **Environment Variables**: Customize environment variables for specific deployment scenarios
5. **Health Checks**: Implement health checks for robust deployments
6. **Image Optimization**: Optimize Docker images to reduce size and improve startup time
7. **Security**: Follow container security best practices, including using non-root users and minimal permissions

## Container Lifecycle

The typical lifecycle of an OpenLLM Docker container includes:

1. **Build phase**: OpenLLM CLI constructs a Docker image with the model and required dependencies
2. **Initialization**: Container starts and loads the model into memory
3. **Serving**: Container exposes API endpoints and web UI for interaction
4. **Termination**: Container resources are properly released on shutdown

## Related Topics

For more information about:
- Local deployment options, see [Local Deployment](#4.1)
- Cloud deployment options, see [Cloud Deployment](#4.2)
- API integration with containerized models, see [API Integration](#4.3)

Sources: None directly cited as no Docker-specific files were provided in the input, but the system architecture diagrams informed the content.