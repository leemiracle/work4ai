<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 2 System Architecture · fetched 2026-11-19 -->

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

