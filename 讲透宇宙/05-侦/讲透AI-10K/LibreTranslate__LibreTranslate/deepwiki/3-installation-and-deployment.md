<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 3 Installation and Deployment · fetched 2026-11-19 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [VERSION](VERSION)
- [docker-compose.cuda.yml](docker-compose.cuda.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/arm.Dockerfile](docker/arm.Dockerfile)
- [docker/cuda.Dockerfile](docker/cuda.Dockerfile)
- [docker/root-with-sshd.Dockerfile](docker/root-with-sshd.Dockerfile)
- [docker/user-with-api-key.Dockerfile](docker/user-with-api-key.Dockerfile)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the available deployment options for LibreTranslate, including Python/pip installation, Docker containers, and orchestration platforms. It describes the deployment architecture, build artifacts, and guidance for choosing the appropriate deployment method.

For detailed step-by-step instructions on specific deployment methods, see:
- Python installation and development setup: [Python Installation](#3.1)
- Docker and Docker Compose deployment: [Docker Deployment](#3.2)
- Kubernetes cluster deployment: [Kubernetes Deployment](#3.3)
- Complete configuration reference: [Configuration Options](#3.4)

## Deployment Options Overview

LibreTranslate supports multiple deployment approaches to accommodate different environments and requirements:

| Deployment Method | Best For | Build Artifact | Entry Point |
|------------------|----------|----------------|-------------|
| **pip install** | Development, simple production, API integration | Python wheel package | `libretranslate` command or `python -m libretranslate.main` |
| **hatch development** | Active development, testing, contributions | Source code with virtual environment | `hatch run dev` script |
| **Docker (standard)** | Production deployments, multi-architecture support (amd64, arm64) | Container image `libretranslate/libretranslate:latest` | `./scripts/entrypoint.sh` |
| **Docker (CUDA)** | GPU-accelerated translation on NVIDIA hardware | Container image `libretranslate/libretranslate:latest-cuda` | `libretranslate --host "*"` directly |
| **Docker Compose** | Production with volume persistence, easy configuration | `docker-compose.yml` configuration | Managed by Docker Compose |
| **Kubernetes** | Large-scale production, high availability, auto-scaling | Helm charts or manifest files | Kubernetes pod specification |

Sources: [pyproject.toml:5-36](), [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker-compose.yml:1-34]()

## Deployment Architecture

The following diagram illustrates how LibreTranslate progresses from source code to running instances across different deployment paths:

```mermaid
graph TB
    subgraph "Source Repository"
        Git["GitHub Repository<br/>LibreTranslate/LibreTranslate"]
        PyProject["pyproject.toml<br/>Python package definition"]
        Dockerfiles["Dockerfiles<br/>docker/Dockerfile<br/>docker/cuda.Dockerfile<br/>docker/arm.Dockerfile"]
        VERSION["VERSION<br/>1.9.5"]
    end
    
    subgraph "Build Stage"
        PythonBuild["Python Package Build<br/>hatchling backend"]
        DockerBuild["Docker Image Build<br/>Multi-stage compilation"]
        CompileLocales["scripts/compile_locales.py<br/>Babel .po → .mo"]
        InstallModels["scripts/install_models.py<br/>Optional model pre-installation"]
    end
    
    subgraph "Build Artifacts"
        WheelPkg["Python Wheel<br/>libretranslate-1.9.5-py3-none-any.whl"]
        DockerStd["libretranslate/libretranslate:latest<br/>amd64, arm64"]
        DockerCUDA["libretranslate/libretranslate:latest-cuda<br/>amd64 with GPU support"]
    end
    
    subgraph "Deployment Targets"
        LocalPython["Local Python Environment<br/>pip install libretranslate"]
        DevEnv["Development Environment<br/>hatch run dev"]
        DockerRuntime["Docker Runtime<br/>docker run"]
        Compose["Docker Compose<br/>docker-compose.yml"]
        K8s["Kubernetes Cluster<br/>Pods and Services"]
    end
    
    subgraph "Running Instance"
        FlaskApp["Flask Application<br/>libretranslate.app:create_app"]
        Gunicorn["gunicorn<br/>(Docker standard/ARM)"]
        Waitress["waitress<br/>(Direct Python)"]
        EntryPoint["Entry Points:<br/>libretranslate command<br/>ltmanage command"]
    end
    
    Git --> PyProject
    Git --> Dockerfiles
    Git --> VERSION
    
    PyProject --> PythonBuild
    Dockerfiles --> DockerBuild
    
    DockerBuild --> CompileLocales
    DockerBuild --> InstallModels
    
    PythonBuild --> WheelPkg
    DockerBuild --> DockerStd
    DockerBuild --> DockerCUDA
    
    WheelPkg --> LocalPython
    WheelPkg --> DevEnv
    DockerStd --> DockerRuntime
    DockerStd --> Compose
    DockerStd --> K8s
    DockerCUDA --> Compose
    DockerCUDA --> K8s
    
    LocalPython --> Waitress
    DevEnv --> Waitress
    DockerRuntime --> Gunicorn
    Compose --> Gunicorn
    K8s --> Gunicorn
    
    Waitress --> FlaskApp
    Gunicorn --> FlaskApp
    
    EntryPoint --> FlaskApp
```

**Deployment Architecture Overview**

This diagram shows how source code from the Git repository flows through the build pipeline to create deployment artifacts (Python wheels and Docker images), which are then deployed to various runtime environments. The build stage compiles internationalization files and optionally pre-installs language models. Different deployment targets use different WSGI servers: `waitress` for direct Python installations and `gunicorn` for Docker deployments.

Sources: [pyproject.toml:1-144](), [docker/Dockerfile:1-48](), [VERSION:1-2]()

## Docker Image Variants

LibreTranslate provides specialized Docker images for different use cases. The following diagram maps the Dockerfile variants to their intended deployment scenarios:

```mermaid
graph LR
    subgraph "Dockerfile Sources"
        Standard["docker/Dockerfile<br/>Base: python:3.11.14-slim-bookworm<br/>User: libretranslate (1032:1032)"]
        CUDA["docker/cuda.Dockerfile<br/>Base: nvidia/cuda:12.4.1-runtime<br/>GPU: onnxruntime-gpu<br/>ENV: ARGOS_DEVICE_TYPE=auto"]
        ARM["docker/arm.Dockerfile<br/>Base: arm64v8/python:3.11.14-slim<br/>Architecture: ARM64"]
        UserAPIKey["docker/user-with-api-key.Dockerfile<br/>Pre-configured API key<br/>ARG: api_key"]
        RootSSH["docker/root-with-sshd.Dockerfile<br/>SSH server enabled<br/>User: root<br/>ARG: root_password"]
    end
    
    subgraph "Build Arguments"
        WithModels["with_models=true/false<br/>Pre-install language models"]
        Models["models=en,fr,es<br/>Specific language pairs"]
        APIKeyArg["api_key=string<br/>Initial API key"]
    end
    
    subgraph "Use Cases"
        Production["Standard Production<br/>CPU-based translation<br/>Non-root user"]
        GPUProd["GPU Production<br/>NVIDIA hardware acceleration<br/>High-throughput workloads"]
        EdgeDevice["Edge/IoT Devices<br/>Raspberry Pi, ARM servers<br/>Resource-constrained environments"]
        Preconfig["Pre-configured Deployment<br/>Automated provisioning<br/>API key management"]
        Debug["Development/Debug<br/>SSH access for troubleshooting<br/>Root privileges"]
    end
    
    Standard --> Production
    CUDA --> GPUProd
    ARM --> EdgeDevice
    UserAPIKey --> Preconfig
    RootSSH --> Debug
    
    WithModels -.-> Standard
    WithModels -.-> CUDA
    WithModels -.-> ARM
    Models -.-> Standard
    Models -.-> CUDA
    APIKeyArg -.-> UserAPIKey
    APIKeyArg -.-> RootSSH
```

**Docker Image Variants and Use Cases**

The standard Dockerfile creates a minimal, secure image running as a non-root user suitable for most production deployments. The CUDA variant includes GPU runtime libraries and `onnxruntime-gpu` for hardware acceleration. The ARM variant targets 64-bit ARM processors. Specialized variants include pre-configured API keys for automated deployments and SSH server support for debugging scenarios.

Sources: [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker/arm.Dockerfile:1-46](), [docker/user-with-api-key.Dockerfile:1-79](), [docker/root-with-sshd.Dockerfile:1-106]()

## Build Arguments and Model Installation

Docker images support build-time arguments to customize the final image:

```mermaid
graph TB
    subgraph "Build-Time Configuration"
        WithModelsArg["ARG with_models=false<br/>Control model installation"]
        ModelsArg["ARG models=''<br/>Comma-separated language codes"]
        APIKeyArg["ARG api_key=''<br/>(User/Root variants only)"]
    end
    
    subgraph "Build Process"
        CheckModels{"with_models == true?"}
        CheckSpecific{"models specified?"}
        InstallAll["scripts/install_models.py<br/>Install all language models"]
        InstallSpecific["scripts/install_models.py<br/>--load_only_lang_codes"]
        SkipModels["Skip model installation<br/>Download on first use"]
    end
    
    subgraph "Runtime Behavior"
        PreInstalled["Models in image<br/>~/.local directory<br/>Faster startup"]
        LazyLoad["Models downloaded<br/>on first translation request<br/>Smaller image size"]
    end
    
    WithModelsArg --> CheckModels
    ModelsArg --> CheckSpecific
    
    CheckModels -->|Yes| CheckSpecific
    CheckModels -->|No| SkipModels
    
    CheckSpecific -->|Yes| InstallSpecific
    CheckSpecific -->|No| InstallAll
    
    InstallAll --> PreInstalled
    InstallSpecific --> PreInstalled
    SkipModels --> LazyLoad
```

**Build Argument Flow for Model Installation**

Build arguments control whether language models are embedded in the Docker image. Setting `with_models=true` installs models during the build, increasing image size but reducing startup time. The `models` argument limits installation to specific language pairs (e.g., `models=en,fr,es`). Without these arguments, models are downloaded on-demand at runtime.

Sources: [docker/Dockerfile:25-44](), [docker/cuda.Dockerfile:26-52](), [docker/arm.Dockerfile:25-42]()

## Package Distribution

LibreTranslate is distributed through multiple channels:

| Distribution Channel | Package Name | Install Command | Version Source |
|---------------------|--------------|-----------------|----------------|
| **PyPI** | `libretranslate` | `pip install libretranslate` | [VERSION:1]() file |
| **Docker Hub** | `libretranslate/libretranslate` | `docker pull libretranslate/libretranslate:latest` | Git tags |
| **Source** | Git repository | `pip install -e .` or `hatch run dev` | Local [VERSION:1]() |

The package version is managed in a single `VERSION` file ([VERSION:1-2]()) and referenced by both the Python build system ([pyproject.toml:124-125]()) and CI/CD pipelines.

Sources: [pyproject.toml:5-10](), [VERSION:1-2]()

## Quick Start Examples

### Python Package Installation

```bash
# Install from PyPI
pip install libretranslate

# Run with default settings
libretranslate

# Run with custom configuration
libretranslate --host 0.0.0.0 --port 5000 --req-limit 100
```

Entry point: [pyproject.toml:63-65]()

### Docker Standard Deployment

```bash
# Run with ephemeral storage
docker run -p 5000:5000 libretranslate/libretranslate:latest

# Run with persistent volumes
docker run -p 5000:5000 \
  -v libretranslate_models:/home/libretranslate/.local:rw \
  -v libretranslate_db:/app/db \
  -e LT_API_KEYS=true \
  libretranslate/libretranslate:latest
```

### Docker Compose Deployment

```bash
# Standard deployment
docker-compose up -d

# CUDA-enabled deployment
docker-compose -f docker-compose.cuda.yml up -d
```

Configuration files: [docker-compose.yml:1-34](), [docker-compose.cuda.yml:1-35]()

### Development Environment

```bash
# Clone repository
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate

# Run development server with hatch
hatch run dev

# Run with arguments
hatch run dev --debug --req-limit 10
```

Development script: [pyproject.toml:102]()

Sources: [pyproject.toml:63-65](), [pyproject.toml:102](), [docker-compose.yml:1-34]()

## Configuration Persistence

Different deployment methods handle persistent data storage differently:

```mermaid
graph TB
    subgraph "Data Types"
        APIKeys["API Keys Database<br/>db/api_keys.db<br/>SQLite file"]
        Models["Language Models<br/>~/.local/share/argos-translate<br/>Package files"]
        TempFiles["Temporary Upload Files<br/>upload_dir/<br/>Cleaned by APScheduler"]
    end
    
    subgraph "Python Installation"
        PyAPIKeys["API Keys<br/>Local filesystem<br/>--api-keys-db-path"]
        PyModels["Models<br/>~/.local in user home<br/>Persisted automatically"]
        PyTemp["Temp Files<br/>--upload-dir path<br/>Default: /tmp"]
    end
    
    subgraph "Docker Standard"
        DockerAPIKeys["API Keys<br/>Volume: /app/db<br/>Mount for persistence"]
        DockerModels["Models<br/>Volume: /home/libretranslate/.local<br/>Mount to avoid re-download"]
        DockerTemp["Temp Files<br/>Container ephemeral<br/>Cleaned automatically"]
    end
    
    subgraph "Docker CUDA"
        CUDAAPIKeys["API Keys<br/>Volume: /app/db<br/>Defined in compose"]
        CUDAModels["Models<br/>Volume: /root/.local<br/>Note: root user in CUDA"]
        CUDATemp["Temp Files<br/>Container ephemeral"]
    end
    
    APIKeys --> PyAPIKeys
    APIKeys --> DockerAPIKeys
    APIKeys --> CUDAAPIKeys
    
    Models --> PyModels
    Models --> DockerModels
    Models --> CUDAModels
    
    TempFiles --> PyTemp
    TempFiles --> DockerTemp
    TempFiles --> CUDATemp
```

**Data Persistence Across Deployment Methods**

API keys and language models require persistent storage to avoid re-initialization on restart. Python installations use the local filesystem naturally. Docker deployments require explicit volume mounts: [docker-compose.yml:26-29]() shows commented configuration for `libretranslate_api_keys` and `libretranslate_models` volumes. The CUDA variant uses `/root/.local` instead of `/home/libretranslate/.local` due to running as root user ([docker-compose.cuda.yml:18]()).

Sources: [docker-compose.yml:19-29](), [docker-compose.cuda.yml:16-18]()

## WSGI Server Selection

LibreTranslate uses different WSGI servers depending on the deployment method:

| Deployment | WSGI Server | Configuration | Reason |
|-----------|-------------|---------------|---------|
| **Python direct** | `waitress` ([pyproject.toml:45]()) | Default, automatic | Cross-platform, simple, production-ready |
| **hatch development** | `waitress` | Via `main.py` entry point | Consistent with production behavior |
| **Docker standard** | `gunicorn` ([docker/Dockerfile:19]()) | Via `./scripts/entrypoint.sh` | Better performance, Unix-only |
| **Docker CUDA** | Direct (`libretranslate`) | Skips wrapper script | Simplified for GPU environments |

The standard Dockerfile installs gunicorn ([docker/Dockerfile:19]()) and uses an entrypoint script ([docker/Dockerfile:47]()), while the CUDA Dockerfile runs the `libretranslate` command directly ([docker/cuda.Dockerfile:59]()).

Sources: [pyproject.toml:45](), [docker/Dockerfile:19](), [docker/Dockerfile:47](), [docker/cuda.Dockerfile:59]()

## Environment Variables and Configuration

Runtime configuration is managed through environment variables prefixed with `LT_`:

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>LT_* prefix"]
        CLIArgs["CLI Arguments<br/>--argument format"]
        DefaultValues["libretranslate/default_values.py<br/>DEFAULT_ARGUMENTS dict"]
    end
    
    subgraph "Common Variables"
        Port["LT_PORT<br/>Default: 5000"]
        Host["LT_HOST<br/>Default: 127.0.0.1"]
        APIKeys["LT_API_KEYS<br/>Enable API key system"]
        DBPath["LT_API_KEYS_DB_PATH<br/>Database location"]
        ReqLimit["LT_REQ_LIMIT<br/>Rate limit value"]
        LoadOnly["LT_LOAD_ONLY<br/>Language pairs to load"]
        UpdateModels["LT_UPDATE_MODELS<br/>Check for model updates"]
    end
    
    subgraph "Docker Compose Examples"
        ComposeEnv["docker-compose.yml environment:<br/>LT_API_KEYS=true<br/>LT_API_KEYS_DB_PATH=/app/db/api_keys.db"]
        ComposeCUDA["docker-compose.cuda.yml environment:<br/>LT_REQ_LIMIT=120<br/>LT_UPDATE_MODELS=True<br/>LT_DEBUG=True"]
    end
    
    EnvVars --> Port
    EnvVars --> Host
    EnvVars --> APIKeys
    EnvVars --> DBPath
    EnvVars --> ReqLimit
    EnvVars --> LoadOnly
    EnvVars --> UpdateModels
    
    CLIArgs -.overrides.-> EnvVars
    EnvVars -.overrides.-> DefaultValues
    
    Port --> ComposeEnv
    APIKeys --> ComposeEnv
    DBPath --> ComposeEnv
    
    ReqLimit --> ComposeCUDA
    UpdateModels --> ComposeCUDA
```

**Configuration Hierarchy**

Configuration follows a precedence order: CLI arguments override environment variables, which override default values defined in `libretranslate/default_values.py`. The `LT_` prefix convention prevents namespace collisions. Docker Compose files ([docker-compose.yml:20-25](), [docker-compose.cuda.yml:9-14]()) demonstrate common environment variable usage.

For complete documentation of all configuration options, see [Configuration Options](#3.4).

Sources: [docker-compose.yml:20-25](), [docker-compose.cuda.yml:9-14]()

## Healthcheck Configuration

Docker deployments include healthcheck support for container orchestration:

```mermaid
graph TB
    HealthScript["scripts/healthcheck.py<br/>HTTP health probe"]
    
    subgraph "Docker Compose Configuration"
        Standard["docker-compose.yml<br/>test: ./venv/bin/python scripts/healthcheck.py<br/>interval: 10s<br/>timeout: 4s<br/>retries: 4"]
        CUDA["docker-compose.cuda.yml<br/>Healthcheck commented out<br/>venv path not available"]
    end
    
    subgraph "Orchestrator Integration"
        DockerEngine["Docker Engine<br/>Container restart policy"]
        K8sProbes["Kubernetes<br/>Liveness/Readiness probes"]
    end
    
    HealthScript --> Standard
    Standard --> DockerEngine
    Standard --> K8sProbes
```

**Container Health Monitoring**

The standard Docker Compose configuration ([docker-compose.yml:8-13]()) includes a healthcheck that runs every 10 seconds using the `scripts/healthcheck.py` script. The CUDA variant has this commented out ([docker-compose.cuda.yml:28-34]()) because the virtual environment path differs. Kubernetes deployments should configure liveness and readiness probes using similar HTTP health checks.

Sources: [docker-compose.yml:8-13](), [docker-compose.cuda.yml:28-34]()

## Choosing a Deployment Method

Select your deployment approach based on these criteria:

**Use Python/pip installation when:**
- Developing or testing locally
- Integrating LibreTranslate as a library in another Python application
- Running on a system where Docker is not available
- Need maximum flexibility for debugging

**Use Docker standard image when:**
- Deploying to production on standard CPU hardware (amd64 or arm64)
- Want isolated, reproducible deployments
- Need easy configuration via environment variables
- Running on a platform with Docker support

**Use Docker CUDA image when:**
- Have NVIDIA GPU hardware available
- Need high-throughput translation workloads
- Can benefit from hardware acceleration (10-50x speedup depending on workload)
- Have configured `nvidia-docker` runtime

**Use Docker Compose when:**
- Need persistent storage for API keys and models
- Want declarative configuration management
- Deploying alongside other services in a compose stack
- Require volume management for data persistence

**Use Kubernetes when:**
- Deploying at scale with high availability requirements
- Need automatic scaling based on load
- Managing multiple microservices in a cluster
- Require advanced orchestration features (rolling updates, service discovery)

For production deployments, Docker or Kubernetes approaches are recommended due to better isolation, resource management, and operational tooling.

## Multi-Architecture Support

LibreTranslate Docker images support multiple processor architectures:

| Architecture | Dockerfile | Base Image | Primary Use Case |
|--------------|-----------|------------|------------------|
| **amd64** | [docker/Dockerfile]() | `python:3.11.14-slim-bookworm` | Standard x86_64 servers, cloud instances |
| **arm64** | [docker/arm.Dockerfile]() | `arm64v8/python:3.11.14-slim-bookworm` | Raspberry Pi 4+, ARM servers, Apple Silicon |
| **amd64 (CUDA)** | [docker/cuda.Dockerfile]() | `nvidia/cuda:12.4.1-runtime-ubuntu22.04` | NVIDIA GPU-accelerated translation |

The standard Dockerfile builds for both amd64 and arm64 architectures using Docker's multi-platform build capabilities. The CUDA variant is amd64-only due to NVIDIA GPU driver requirements.

Sources: [docker/Dockerfile:1](), [docker/arm.Dockerfile:1](), [docker/cuda.Dockerfile:1]()

## Build System Overview

LibreTranslate uses `hatchling` as its build backend:

```mermaid
graph LR
    subgraph "Build Configuration"
        PyProject["pyproject.toml<br/>[build-system]<br/>requires: hatchling"]
        VERSION["VERSION file<br/>1.9.5"]
    end
    
    subgraph "Build Process"
        Hatchling["hatchling.build<br/>Build backend"]
        CompileLocales["Babel compile<br/>scripts/compile_locales.py"]
        BuildWheel["Create wheel<br/>libretranslate-1.9.5-py3-none-any.whl"]
    end
    
    subgraph "Artifacts"
        MOFiles["*.mo binary message catalogs<br/>Included via tool.hatch.build.artifacts"]
        Scripts["Entry point scripts<br/>libretranslate<br/>ltmanage"]
    end
    
    PyProject --> Hatchling
    VERSION --> Hatchling
    PyProject --> CompileLocales
    
    Hatchling --> BuildWheel
    CompileLocales --> MOFiles
    
    MOFiles --> BuildWheel
    Scripts --> BuildWheel
```

**Python Package Build System**

The build system uses `hatchling` ([pyproject.toml:1-3]()) as the PEP 517 backend. Version information comes from the `VERSION` file ([pyproject.toml:124-125]()). The build process compiles internationalization files (`.po` → `.mo`) and includes them via `artifacts` configuration ([pyproject.toml:86]()), ensuring translated strings are available in the distributed package. Two command-line entry points are defined: `libretranslate` and `ltmanage` ([pyproject.toml:63-65]()).

Sources: [pyproject.toml:1-3](), [pyproject.toml:63-65](), [pyproject.toml:85-86](), [pyproject.toml:123-125]()

## Next Steps

For detailed instructions on your chosen deployment method:

- **Python installation guide**: [Python Installation](#3.1) - covers pip installation, hatch development environment, and WSGI server configuration
- **Docker deployment guide**: [Docker Deployment](#3.2) - includes Dockerfile analysis, volume management, and multi-architecture builds  
- **Kubernetes deployment guide**: [Kubernetes Deployment](#3.3) - provides manifests, resource allocation, and scaling strategies
- **Configuration reference**: [Configuration Options](#3.4) - complete documentation of all environment variables and CLI arguments

---

