<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 5 Deployment & Development · fetched 2026-11-19 -->

# Deployment & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-push-docker.yaml](.github/workflows/build-push-docker.yaml)
- [Dockerfile](Dockerfile)
- [docs/pages/app/customize-flows.md](docs/pages/app/customize-flows.md)
- [libs/kotaemon/kotaemon/embeddings/fastembed.py](libs/kotaemon/kotaemon/embeddings/fastembed.py)
- [libs/ktem/ktem/assets/__init__.py](libs/ktem/ktem/assets/__init__.py)
- [libs/ktem/ktem/assets/theme.py](libs/ktem/ktem/assets/theme.py)
- [libs/ktem/ktem/components.py](libs/ktem/ktem/components.py)
- [libs/ktem/ktem/embeddings/__init__.py](libs/ktem/ktem/embeddings/__init__.py)
- [libs/ktem/ktem/embeddings/db.py](libs/ktem/ktem/embeddings/db.py)
- [pyproject.toml](pyproject.toml)
- [scripts/download_pdfjs.sh](scripts/download_pdfjs.sh)
- [scripts/run_linux.sh](scripts/run_linux.sh)
- [scripts/run_macos.sh](scripts/run_macos.sh)
- [scripts/run_windows.bat](scripts/run_windows.bat)

</details>



This document provides an overview of the deployment and development aspects of kotaemon, covering the setup of development environments, deployment strategies, and the overall development workflow. The material focuses on the infrastructure, build processes, and configuration systems that support kotaemon's operation across multiple platforms and deployment scenarios.

For detailed installation instructions, see [Installation & Setup](#5.1). For container-based deployment, see [Docker Deployment](#5.2). For information about testing and continuous integration, see [Testing & CI/CD](#5.3). Development contribution guidelines are covered in [Contributing](#5.4), and documentation processes are detailed in [Documentation System](#5.5). The repository structure is covered in [Repository Structure](#5.6).

## Development Environment Overview

Kotaemon supports multiple development environments with platform-specific setup scripts and conda-based environment management. The system provides automated installation scripts for Windows, macOS, and Linux that handle dependencies, model setup, and application launching.

### Platform Setup Architecture

```mermaid
graph TB
    subgraph "Platform Setup Scripts"
        WIN_SCRIPT["scripts/run_windows.bat"]
        LINUX_SCRIPT["scripts/run_linux.sh"] 
        MACOS_SCRIPT["scripts/run_macos.sh"]
    end
    
    subgraph "Environment Management"
        MINICONDA["Miniconda3 Installation"]
        CONDA_ENV["install_dir/env"]
        PYTHON_310["Python 3.10"]
        KOTAEMON_LIBS["libs/kotaemon + libs/ktem"]
    end
    
    subgraph "Asset Setup"
        PDF_JS["pdfjs-4.0.379-dist"]
        LOCAL_MODEL["serve_local.py"]
        PDFJS_DIR["libs/ktem/ktem/assets/prebuilt/"]
    end
    
    subgraph "Application Launch"
        APP_PY["app.py"]
        GRADIO_SERVER["Gradio Web Interface"]
        THEFLOW_TEMP["THEFLOW_TEMP_PATH=flow_tmp"]
    end
    
    WIN_SCRIPT --> MINICONDA
    LINUX_SCRIPT --> MINICONDA
    MACOS_SCRIPT --> MINICONDA
    
    MINICONDA --> CONDA_ENV
    CONDA_ENV --> PYTHON_310
    PYTHON_310 --> KOTAEMON_LIBS
    
    KOTAEMON_LIBS --> PDF_JS
    PDF_JS --> PDFJS_DIR
    KOTAEMON_LIBS --> LOCAL_MODEL
    
    LOCAL_MODEL --> APP_PY
    PDFJS_DIR --> APP_PY
    APP_PY --> THEFLOW_TEMP
    THEFLOW_TEMP --> GRADIO_SERVER
```

The setup scripts handle architecture detection, dependency installation, and environment configuration automatically. Each script follows a similar pattern: environment validation, dependency installation, kotaemon library setup, asset download, and application launch.

Sources: [scripts/run_windows.bat:1-301](), [scripts/run_macos.sh:1-230](), [scripts/run_linux.sh:1-226]()

## Deployment Architecture

The deployment architecture supports multiple deployment strategies from local development to containerized production environments. The system provides three main deployment paths: direct installation using platform scripts, multi-variant Docker containers, and automated CI/CD deployments.

### Docker Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BASE_LITE["FROM python:3.10-slim AS lite"]
        BASE_FULL["FROM lite AS full"]
        BASE_OLLAMA["FROM full AS ollama"]
    end
    
    subgraph "Lite Variant Dependencies"
        COMMON_DEPS["gcc, g++, poppler-utils, git, curl"]
        KOTAEMON_CORE["libs/kotaemon"]
        KTEM_LIB["libs/ktem"]
        PDFSERVICES["pdfservices-sdk"]
        GRAPHRAG["graphrag<=0.3.6 (amd64 only)"]
    end
    
    subgraph "Full Variant Additions"
        OCR_DEPS["tesseract-ocr, libsm6, libreoffice"]
        TORCH_DEPS["torch, torchvision, torchaudio"]
        UNSTRUCTURED["unstructured[all-docs]"]
        LIGHTRAG["lightrag-hku<=1.3.0, nano-vectordb"]
        DOCLING["docling<=2.5.2"]
    end
    
    subgraph "Ollama Variant Additions" 
        OLLAMA_INSTALL["curl -fsSL https://ollama.com/install.sh"]
        NOMIC_EMBED["ollama pull nomic-embed-text"]
    end
    
    subgraph "CI/CD Deployment"
        GH_WORKFLOW[".github/workflows/build-push-docker.yaml"]
        GHCR_REGISTRY["ghcr.io/cinnamon/kotaemon"]
        VERSION_TAGS["latest-lite, latest-full, latest-ollama"]
        MULTI_ARCH["linux/amd64, linux/arm64"]
    end
    
    BASE_LITE --> COMMON_DEPS
    COMMON_DEPS --> KOTAEMON_CORE
    KOTAEMON_CORE --> KTEM_LIB
    KTEM_LIB --> PDFSERVICES
    PDFSERVICES --> GRAPHRAG
    
    BASE_FULL --> OCR_DEPS
    OCR_DEPS --> TORCH_DEPS
    TORCH_DEPS --> UNSTRUCTURED
    UNSTRUCTURED --> LIGHTRAG
    LIGHTRAG --> DOCLING
    
    BASE_OLLAMA --> OLLAMA_INSTALL
    OLLAMA_INSTALL --> NOMIC_EMBED
    
    GH_WORKFLOW --> GHCR_REGISTRY
    GHCR_REGISTRY --> VERSION_TAGS
    VERSION_TAGS --> MULTI_ARCH
```

### Container Registry and Deployment Pipeline

```mermaid
graph LR
    subgraph "Trigger Events"
        RELEASE_CREATE["release created"]
        VERSION_TAG["tags: v[0-9]+.[0-9]+.[0-9]+"]
        MANUAL_DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        TARGET_LITE["target: lite"]
        TARGET_FULL["target: full"] 
        TARGET_OLLAMA["target: ollama"]
    end
    
    subgraph "Build Process"
        BUILDX_SETUP["docker/setup-buildx-action"]
        QEMU_SETUP["docker/setup-qemu-action"]
        METADATA_ACTION["docker/metadata-action"]
        BUILD_PUSH["docker/build-push-action"]
    end
    
    subgraph "Registry Output"
        GHCR_LITE["ghcr.io/cinnamon/kotaemon:latest-lite"]
        GHCR_FULL["ghcr.io/cinnamon/kotaemon:latest-full"]
        GHCR_OLLAMA["ghcr.io/cinnamon/kotaemon:latest-ollama"]
    end
    
    RELEASE_CREATE --> TARGET_LITE
    VERSION_TAG --> TARGET_FULL
    MANUAL_DISPATCH --> TARGET_OLLAMA
    
    TARGET_LITE --> BUILDX_SETUP
    TARGET_FULL --> QEMU_SETUP
    TARGET_OLLAMA --> METADATA_ACTION
    
    BUILDX_SETUP --> BUILD_PUSH
    QEMU_SETUP --> BUILD_PUSH
    METADATA_ACTION --> BUILD_PUSH
    
    BUILD_PUSH --> GHCR_LITE
    BUILD_PUSH --> GHCR_FULL
    BUILD_PUSH --> GHCR_OLLAMA
```

Sources: [Dockerfile:1-119](), [.github/workflows/build-push-docker.yaml:1-107]()

## Development Workflow

The development workflow encompasses local setup, custom pipeline development, and automated deployment processes. The system supports extending functionality through `BaseComponent` subclassing and pipeline registration via `flowsettings.py`.

### Custom Pipeline Development Workflow

```mermaid
flowchart TB
    subgraph "Pipeline Development"
        BASE_COMPONENT["from kotaemon.base import BaseComponent"]
        CUSTOM_PIPELINE["class CustomPipeline(BaseComponent)"]
        RUN_METHOD["def run(self, **kwargs)"]
        USER_SETTINGS["get_user_settings() classmethod"]
    end
    
    subgraph "Registration Process"
        FLOWSETTINGS_PY["flowsettings.py"]
        KH_REASONING["KH_REASONING = ['module.path.CustomPipeline']"]
        KH_INDEX["KH_INDEX = 'module.path.IndexPipeline'"]
        DISCOVERY["Python module discovery"]
    end
    
    subgraph "Application Integration"
        APP_PY_LAUNCH["python app.py"]
        DYNAMIC_LOAD["Dynamic pipeline loading"]
        SETTINGS_UI["User settings in UI"]
        PIPELINE_SELECTION["Pipeline selection dropdown"]
    end
    
    subgraph "Access Patterns"
        LLM_MANAGER["from ktem.llms.manager import llms"]
        EMBEDDING_MANAGER["from ktem.embeddings.manager import embeddings"]
        DB_ACCESS["from ktem.db.models import Source, Index"]
        VECTORSTORE["get_vectorstore(), get_docstore()"]
    end
    
    BASE_COMPONENT --> CUSTOM_PIPELINE
    CUSTOM_PIPELINE --> RUN_METHOD
    RUN_METHOD --> USER_SETTINGS
    
    USER_SETTINGS --> FLOWSETTINGS_PY
    FLOWSETTINGS_PY --> KH_REASONING
    FLOWSETTINGS_PY --> KH_INDEX
    KH_REASONING --> DISCOVERY
    
    DISCOVERY --> APP_PY_LAUNCH
    APP_PY_LAUNCH --> DYNAMIC_LOAD
    DYNAMIC_LOAD --> SETTINGS_UI
    SETTINGS_UI --> PIPELINE_SELECTION
    
    DYNAMIC_LOAD --> LLM_MANAGER
    DYNAMIC_LOAD --> EMBEDDING_MANAGER  
    DYNAMIC_LOAD --> DB_ACCESS
    DYNAMIC_LOAD --> VECTORSTORE
```

### Release and Deployment Process

```mermaid
flowchart LR
    subgraph "Version Management"
        VERSION_FILE["VERSION file"]
        PYPROJECT_TOML["pyproject.toml"]
        GIT_TAGS["Git version tags"]
        SETUPTOOLS_GIT["setuptools-git-versioning"]
    end
    
    subgraph "Build Triggers"
        RELEASE_CREATE["GitHub release created"]
        VERSION_TAGS["tags: v[0-9]+.[0-9]+.[0-9]+"]
        MANUAL_TRIGGER["workflow_dispatch"]
    end
    
    subgraph "Automated Build"
        DOCKER_MATRIX["Build matrix: lite, full, ollama"]
        MULTIARCH_BUILD["linux/amd64, linux/arm64"]
        GHCR_PUSH["GitHub Container Registry push"]
        CACHE_OPTIMIZATION["GitHub Actions cache"]
    end
    
    subgraph "Deployment Artifacts"
        CONTAINER_IMAGES["ghcr.io/cinnamon/kotaemon:*"]
        PLATFORM_SCRIPTS["scripts/run_*.sh, run_*.bat"]
        PIP_INSTALL["pip install git+https://github.com/..."]
    end
    
    VERSION_FILE --> SETUPTOOLS_GIT
    PYPROJECT_TOML --> SETUPTOOLS_GIT
    GIT_TAGS --> SETUPTOOLS_GIT
    
    SETUPTOOLS_GIT --> RELEASE_CREATE
    RELEASE_CREATE --> DOCKER_MATRIX
    VERSION_TAGS --> MULTIARCH_BUILD
    MANUAL_TRIGGER --> GHCR_PUSH
    
    DOCKER_MATRIX --> CONTAINER_IMAGES
    MULTIARCH_BUILD --> PLATFORM_SCRIPTS
    GHCR_PUSH --> PIP_INSTALL
    CACHE_OPTIMIZATION --> CONTAINER_IMAGES
```

Sources: [docs/pages/app/customize-flows.md:1-233](), [pyproject.toml:1-49](), [.github/workflows/build-push-docker.yaml:26-33]()

## Key Components and Configuration

The development and deployment system relies on several key configuration files and directories that manage environment setup, application data, and build artifacts.

| Component | Location | Purpose |
|-----------|----------|---------|
| Environment Variables | `.env` | API keys, configuration overrides |
| Application Data | `ktem_app_data/` | User data, conversations, indexes |
| Storage Directory | `storage/` | Document storage, vector databases |
| Logs Directory | `logs/` | Application and error logs |
| Temporary Files | `gradio_tmp/` | Gradio UI temporary files |
| Build Artifacts | `build/`, `dist/` | Package build outputs |
| Documentation | `/site` | Generated MkDocs site |

The configuration system uses a hierarchical approach where environment variables can override default settings, and application data is persisted across deployments.

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV_FILE[".env file"]
        ENV_VARS["Environment variables"]
        DEFAULT_CONFIG["Default configuration"]
    end
    
    subgraph "Configuration Processing"
        FLOWSETTINGS_PY["flowsettings.py"]
        CONFIG_MERGE["Configuration merge"]
        VALIDATION["Setting validation"]
    end
    
    subgraph "Application Components"
        APP_INITIALIZATION["Application initialization"]
        MODEL_MANAGERS["Model managers"]
        UI_COMPONENTS["UI components"]
        DATA_STORES["Data stores"]
    end
    
    ENV_FILE --> FLOWSETTINGS_PY
    ENV_VARS --> FLOWSETTINGS_PY
    DEFAULT_CONFIG --> FLOWSETTINGS_PY
    
    FLOWSETTINGS_PY --> CONFIG_MERGE
    CONFIG_MERGE --> VALIDATION
    
    VALIDATION --> APP_INITIALIZATION
    APP_INITIALIZATION --> MODEL_MANAGERS
    APP_INITIALIZATION --> UI_COMPONENTS
    APP_INITIALIZATION --> DATA_STORES
```

Sources: [.gitignore:7](), [.gitignore:466](), [.gitignore:470-479]()

The deployment and development infrastructure supports both rapid local development and scalable production deployment, with automated processes ensuring code quality and consistent builds across different environments.

---

