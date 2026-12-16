# Page: InvokeAI Overview

# InvokeAI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [docs/src/content/docs/configuration/Optimization/patchmatch.mdx](docs/src/content/docs/configuration/Optimization/patchmatch.mdx)
- [docs/src/content/docs/start-here/system-requirements.mdx](docs/src/content/docs/start-here/system-requirements.mdx)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/version/invokeai_version.py](invokeai/version/invokeai_version.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

InvokeAI is a generative media platform designed for AI-assisted image, video, and creative content generation (`[pyproject.toml:5-7]()`). This document provides a high-level overview of the platform's core architectural pillars: the FastAPI backend service, the invocation graph execution engine, the model management system, and the `webv2` React workbench frontend (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-9]()`). 

As a parent page, this guide outlines the major subsystems and their relationships. For deeper technical details, consult the child pages:
- **Installation & Setup**: Project configuration via `pyproject.toml`/`uv`, hardware requirements, and entrypoints (`[pyproject.toml:1-108]()`, `[docs/src/content/docs/start-here/system-requirements.mdx:1-24]`). See [Installation & Setup](#1.1).
- **System Architecture**: High-level map of backend services, API routers, and communication layers (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()`). See [System Architecture](#1.2).
- **Development Environment & Agent Conventions**: Developer workflows, dependency constraints, and repo-wide rules (`[invokeai/frontend/webv2/AGENTS.md:1-64]()`, `[invokeai/app/AGENTS.md:1-36]`). See [Development Environment & Agent Conventions](#1.3).

Sources: `[pyproject.toml:5-7]()`, `[invokeai/frontend/webv2/ARCHITECTURE.md:1-9]()`, `[docs/src/content/docs/start-here/system-requirements.mdx:1-24]()`

---

## Core Subsystems and Architecture Map

The InvokeAI platform bridges natural language creative interfaces with specialized Python generation pipelines and database-backed workflow orchestration.

### System Components to Code Entities

```mermaid
graph TB
    subgraph "Frontend Space (React 19)"
        UI["Workbench UI app/main.tsx"] --> Router["TanStack Router app/router.tsx"]
        Router --> Canvas["Canvas Engine workbench/canvas-engine/api.ts"]
        Router --> Queue["Queue Feature features/queue/"]
    end

    subgraph "Transport Layer"
        UI --> API["FastAPI Application app/api_app.py"]
        API --> SIO["Socket.IO Server platform/transport"]
    end

    subgraph "Backend & Execution Space"
        API --> Routers["API Routers invokeai/app/routers/"]
        Routers --> Invoker["Session Processor services/"]
        Invoker --> Graph["Graph Execution Engine BaseInvocation"]
        Graph --> Models["Model Manager ModelLoaderRegistry"]
    end

    subgraph "Persistence Layer"
        Models --> DB["SQLAlchemy Core Database services/shared/database/"]
        Invoker --> Storage["File System Storage"]
    end
```

**Sources:** `[invokeai/frontend/webv2/package.json:53-84]`, `[invokeai/frontend/webv2/ARCHITECTURE.md:5-17]`, `[invokeai/app/AGENTS.md:5-14]`

---

## Subsystem Summary

### 1. Frontend Workbench (`webv2`)
Built on React 19, Vite, and Chakra UI 3, the `webv2` frontend (`[invokeai/frontend/webv2/package.json:1-108]()`) implements a strict modular architecture divided into `app/`, `platform/`, `workbench/`, and `features/` (`[invokeai/frontend/webv2/ARCHITECTURE.md:3-9]()`). It communicates with the backend via REST endpoints and real-time Socket.IO streams (`[invokeai/frontend/webv2/ARCHITECTURE.md:25-26]()`).

Sources: `[invokeai/frontend/webv2/package.json:53-108]()`, `[invokeai/frontend/webv2/ARCHITECTURE.md:3-9]()`

### 2. FastAPI Backend & Invocation Engine
The Python backend uses FastAPI (`[pyproject.toml:96-96]()`) to expose REST APIs and manage asynchronous generation tasks. The invocation engine processes directed acyclic graphs (DAGs) built from subclasses of `BaseInvocation`, coordinating prompt encoding, diffusion pipelines, and image post-processing.

Sources: `[pyproject.toml:96-96]()`, `[invokeai/app/AGENTS.md:5-35]()`

### 3. Model Management
InvokeAI features a modular model manager responsible for automatic configuration discovery, format probing (`ModelOnDisk`), secure loading, and VRAM/RAM cache management (`ModelLoaderRegistry`). It supports various architectures including SD1/SDXL, FLUX, and modern quantized formats like GGUF and NVFP4.

Sources: `[docs/src/content/docs/start-here/system-requirements.mdx:27-43]()`

---

## Execution Flow Map

```mermaid
sequenceDiagram
    participant UI as "React Client app/main.tsx"
    participant API as "FastAPI app/api_app.py"
    participant Q as "Session Queue"
    participant Inv as "BaseInvocation Graph"
    participant MM as "ModelLoaderRegistry"

    UI->>API: "POST /api/v1/queue/enqueue"
    API->>Q: "Enqueue Session"
    Q->>Inv: "Execute Graph Nodes"
    Inv->>MM: "Load Weights (ModelCache)"
    MM-->>Inv: "Tensor Output"
    Inv-->>Q: "Generation Complete"
    Q-->>API: "Emit Socket.IO Event"
    API-->>UI: "Real-time State Update"
```

**Sources:** `[invokeai/frontend/webv2/ARCHITECTURE.md:25-39]`, `[invokeai/app/AGENTS.md:5-10]`

---

## Child Pages & Detailed Documentation

- **[Installation & Setup](#1.1)**: Review `pyproject.toml` dependencies, package configuration via `uv` (`[pyproject.toml:1-108]()`), and system requirements (`[docs/src/content/docs/start-here/system-requirements.mdx:1-24]()`).
- **[System Architecture](#1.2)**: Explore API routing layers, HTTP/Socket.IO communication rules, and runtime state management (`[invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()`).
- **[Development Environment & Agent Conventions](#1.3)**: Understand repository guardrails, architecture check scripts (`[invokeai/frontend/webv2/package.json:10-15]()`), and agent operational guidelines (`[invokeai/frontend/webv2/AGENTS.md:1-64]()`, `[invokeai/app/AGENTS.md:1-35]()`).

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/README.md](docs/README.md)
- [docs/src/content/docs/configuration/02.docker.mdx](docs/src/content/docs/configuration/02.docker.mdx)
- [docs/src/content/docs/configuration/Optimization/patchmatch.mdx](docs/src/content/docs/configuration/Optimization/patchmatch.mdx)
- [docs/src/content/docs/development/Guides/creating-node-pack.mdx](docs/src/content/docs/development/Guides/creating-node-pack.mdx)
- [docs/src/content/docs/start-here/system-requirements.mdx](docs/src/content/docs/start-here/system-requirements.mdx)
- [invokeai/app/api/trusted_routes.py](invokeai/app/api/trusted_routes.py)
- [invokeai/app/run_app.py](invokeai/app/run_app.py)
- [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json](invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json)
- [pyproject.toml](pyproject.toml)
- [tests/app/api/test_trusted_route_guard.py](tests/app/api/test_trusted_route_guard.py)
- [uv.lock](uv.lock)

</details>



This page covers the technical configuration of InvokeAI, including package definition via `pyproject.toml` [pyproject.toml:1-108](), reproducible resolution via `uv.lock` [uv.lock:1-15](), platform hardware backends (CUDA, ROCm, XPU, CPU), system requirements, Docker image execution, and the application bootstrap lifecycle anchored by `run_app` [invokeai/app/run_app.py:111-138]().

---

## 1. Project Configuration & Dependency Management

InvokeAI uses PEP 621 metadata configured in `pyproject.toml` [pyproject.toml:5-13]() and pinned via `uv` lock files [uv.lock:1-3]() to maintain reproducible builds across platforms.

### Python Version Constraints
The project requires Python version `3.12` and explicitly excludes `3.13+` due to C-extension and PyTorch ecosystem compatibility:
```toml
requires-python = ">=3.12, <3.13"
```
Sources: [pyproject.toml:8-8]()

### Hardware Extras & Conditional Dependencies
Dependencies are conditioned using PEP 508 environment markers to support multiple operating systems and accelerator runtimes:
- **Core Generation Libraries:** Includes `diffusers[torch]==0.42.1` [pyproject.toml:40-40](), `accelerate` [pyproject.toml:36-36](), `transformers>=5.10.4,<5.11` [pyproject.toml:83-83](), and `bitsandbytes` [pyproject.toml:37-38]().
- **Platform-Specific Overrides:** Windows on ARM64 targets (NVIDIA RTX Spark) pin specialized CUDA 13.4 builds of PyTorch (`torch==2.14.0+cu134`) [pyproject.toml:79-79]() and self-built helper wheels for `tiktoken` [pyproject.toml:48-48]() and `opencv-contrib-python` [pyproject.toml:55-55](). macOS restricts PyTorch to `2.7.x` ranges to prevent MPS Out-Of-Memory errors on CI runners lacking physical GPUs [pyproject.toml:75-76]().

Sources: [pyproject.toml:34-108](), [uv.lock:1-23]()

---

## 2. System Requirements & Hardware Backends

Hardware requirements depend heavily on model families and image resolutions [docs/src/content/docs/start-here/system-requirements.mdx:14-14]().

### Operating Systems & Compute Targets
- **Supported Operating Systems:** Windows 10/11, macOS 14+, and Linux (Ubuntu 20.04+ well-tested) [docs/src/content/docs/start-here/system-requirements.mdx:10-10]().
- **NVIDIA GPUs:** Requires compute capability 7.5 or newer (GTX 16xx, RTX 20xx and later) and driver series R580+ [docs/src/content/docs/start-here/system-requirements.mdx:19-19]().
- **AMD GPUs:** Supported on Windows and Linux `x86_64` via ROCm 10 [docs/src/content/docs/start-here/system-requirements.mdx:20-20]().
- **Intel Arc GPUs:** Supported via PyTorch's native `xpu` backend on Windows and Linux `x86_64` [docs/src/content/docs/start-here/system-requirements.mdx:21-21](), [docs/src/content/docs/start-here/system-requirements.mdx:89-89]().
- **ARM64 / Apple Silicon:** All Apple Silicon Macs are supported (16GB+ RAM recommended) [docs/src/content/docs/start-here/system-requirements.mdx:18-18](). Linux ARM64 runs in CPU-only mode [docs/src/content/docs/start-here/system-requirements.mdx:22-22]().

Sources: [docs/src/content/docs/start-here/system-requirements.mdx:10-43]()

---

## 3. Docker Images & Containerized Execution

Official container images are distributed via GitHub Container Registry (`ghcr.io/invoke-ai/invokeai`) [docs/src/content/docs/configuration/02.docker.mdx:31-31]() supporting both CUDA and ROCm runtimes.

```mermaid
flowchart TD
    Host["Host OS & Driver"] -->|"--gpus=all --runtime=nvidia"| DockerCUDA["CUDA Container"]
    Host -->|"--device /dev/kfd --device /dev/dri"| DockerROCm["ROCm Container"]
    DockerCUDA --> App["InvokeAIAppConfig"]
    DockerROCm --> App
    App --> Root["INVOKEAI_ROOT Storage Mount"]
```
*Figure 1.1: Docker hardware device passthrough architecture mapping container runtimes to `InvokeAIAppConfig`.*

### Container Runtime Configuration
- **NVIDIA Container Toolkit:** Requires passing runtime flags to expose the GPU [docs/src/content/docs/configuration/02.docker.mdx:28-32]():
  ```bash
  docker run --runtime=nvidia --gpus=all --publish 9090:9090 ghcr.io/invoke-ai/invokeai
  ```
- **AMD ROCm Container:** Requires mounting compute nodes and passing the host's `render` group ID [docs/src/content/docs/configuration/02.docker.mdx:41-44]():
  ```bash
  docker run --device /dev/kfd --device /dev/dri \
    --env RENDER_GROUP_ID=$(getent group render | cut -d: -f3) \
    --publish 9090:9090 ghcr.io/invoke-ai/invokeai:main-rocm
  ```

Sources: [docs/src/content/docs/configuration/02.docker.mdx:11-49](), [docker/README.md:1-40]()

---

## 4. Application Entrypoints & Startup Lifecycle

The entrypoint console script defined in project configurations (`invokeai-web = invokeai.app.run_app:run_app`) initiates the Python backend environment [invokeai/app/run_app.py:17-17]().

```mermaid
sequenceDiagram
    participant CLI as "InvokeAIArgs.parse_args()"
    participant Config as "get_config()"
    participant Runtime as "_configure_torch_environment()"
    participant App as "run_app()"

    CLI->>Config: "Parse CLI & override invokeai.yaml"
    Config->>Runtime: "Load InvokeAIAppConfig"
    Runtime->>Runtime: "Set TOKENIZERS_PARALLELISM & MIOPEN_FIND_MODE"
    Runtime->>Runtime: "Configure PyTorch CUDA Allocator & ROCm AOTriton"
    Runtime->>App: "Import api_app & start Uvicorn server"
```
*Figure 1.2: Sequence flow of the server startup initialization inside `run_app`.*

### Initialization Sequence
1. **Environment Setup:** `TOKENIZERS_PARALLELISM` defaults to `"false"` to prevent deadlocks during fork-heavy operations like FFMPEG video encoding [invokeai/app/run_app.py:22-22](). MIOpen sets `MIOPEN_FIND_MODE` to `"FAST"` to optimize ROCm convolution benchmarking [invokeai/app/run_app.py:37-37]().
2. **Argument Parsing:** `InvokeAIArgs.parse_args()` processes CLI flags prior to configuration loading, ensuring CLI parameters override file-based settings [invokeai/app/run_app.py:122-122]().
3. **Configuration Loading:** `get_config()` initializes the `InvokeAIAppConfig` settings object [invokeai/app/run_app.py:130-130]().
4. **Torch Environment Config:** `_configure_torch_environment()` configures memory allocators (`pytorch_cuda_alloc_conf`), hides integrated GPUs on Windows ROCm systems, and evaluates AOTriton settings before PyTorch initializes [invokeai/app/run_app.py:47-75]().

Sources: [invokeai/app/run_app.py:1-138]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx](docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx)
- [docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx](docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/app/api/routers/_limits.py](invokeai/app/api/routers/_limits.py)
- [invokeai/app/api/routers/board_images.py](invokeai/app/api/routers/board_images.py)
- [invokeai/app/api/routers/boards.py](invokeai/app/api/routers/boards.py)
- [invokeai/app/api/routers/gallery.py](invokeai/app/api/routers/gallery.py)
- [invokeai/app/api/routers/images.py](invokeai/app/api/routers/images.py)
- [invokeai/app/api/routers/videos.py](invokeai/app/api/routers/videos.py)
- [invokeai/app/services/board_access/board_access_common.py](invokeai/app/services/board_access/board_access_common.py)
- [invokeai/app/services/gallery/gallery_base.py](invokeai/app/services/gallery/gallery_base.py)
- [invokeai/app/services/gallery/gallery_common.py](invokeai/app/services/gallery/gallery_common.py)
- [invokeai/app/services/session_queue/session_queue_common.py](invokeai/app/services/session_queue/session_queue_common.py)
- [invokeai/app/services/shared/execution_engine/child.py](invokeai/app/services/shared/execution_engine/child.py)
- [invokeai/app/services/shared/execution_engine/primitives.py](invokeai/app/services/shared/execution_engine/primitives.py)
- [invokeai/app/services/shared/execution_engine/runtime.py](invokeai/app/services/shared/execution_engine/runtime.py)
- [invokeai/app/services/shared/execution_engine/scheduler.py](invokeai/app/services/shared/execution_engine/scheduler.py)
- [invokeai/app/services/shared/execution_state_migration.py](invokeai/app/services/shared/execution_state_migration.py)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [tests/app/services/session_queue/test_session_queue_dequeue.py](tests/app/services/session_queue/test_session_queue_dequeue.py)
- [tests/app/services/session_queue/test_session_queue_reads.py](tests/app/services/session_queue/test_session_queue_reads.py)
- [tests/app/services/shared/test_execution_engine_child.py](tests/app/services/shared/test_execution_engine_child.py)
- [tests/app/services/shared/test_execution_engine_primitives.py](tests/app/services/shared/test_execution_engine_primitives.py)
- [tests/app/services/shared/test_execution_engine_scheduler.py](tests/app/services/shared/test_execution_engine_scheduler.py)

</details>



This page details InvokeAI's backend system architecture, focusing on the FastAPI application structure, service organization patterns via dependency injection, invocation graph execution runtime, storage layers, and communication patterns between the frontend and backend over REST and Socket.IO.

Sources: `[invokeai/app/api_app.py:1-40]()`, `[invokeai/app/api/dependencies.py:1-50]()`

---

## Architecture Overview & Code Entity Mapping

InvokeAI employs a modular service-oriented backend architecture driven by FastAPI. The central coordinator is the `Invoker` class, which manages lifecycle-managed business logic services contained within `InvocationServices`. The frontend interacts with these backend services via HTTP REST routers and real-time Socket.IO event streams.

The following diagram bridges the high-level natural language system concepts to their concrete Python code entities:

```mermaid
graph TB
    subgraph "Frontend Communication Space"
        REST[""HTTP REST Client (webv2)""]
        SOCKET[""Socket.IO Client""]
    end

    subgraph "API Routing Space [invokeai/app/api_app.py]"
        FASTAPI[""FastAPI app instance""]
        ROUTERS[""APIRouter modules (images_router, model_manager_router)""]
    end

    subgraph "Dependency & Invocation Runtime [invokeai/app/api/dependencies.py]"
        DEPS[""ApiDependencies container""]
        INVOKER[""Invoker (invokeai/app/services/invoker.py)""]
    end

    subgraph "Service & Storage Implementation Space"
        SERVICES[""InvocationServices (invocation_services.py)""]
        QUEUE[""SqliteSessionQueue & DefaultSessionProcessor""]
        STORAGE[""SqliteImageRecordStorage & DiskImageFileStorage""]
    end

    REST -->|"/api/v1/* requests"| FASTAPI
    SOCKET -->|"/socket.io/ events"| FASTAPI
    FASTAPI --> ROUTERS
    ROUTERS --> DEPS
    DEPS --> INVOKER
    INVOKER --> SERVICES
    SERVICES --> QUEUE
    SERVICES --> STORAGE
```

Sources: `[invokeai/app/api_app.py:1-165]()`, `[invokeai/app/api/dependencies.py:1-193]`, `[invokeai/app/services/invocation_services.py:1-105]()`, `[invokeai/app/services/invoker.py:7-38]()`

---

## FastAPI Application Layer & Routers

The application entry point is defined in `invokeai/app/api_app.py`, which initializes the FastAPI application instance, registers middleware stacks (CORS, GZip, event handling), and attaches domain-specific API routers.

```mermaid
graph LR
    subgraph "Bootstrap & Middleware [api_app.py]"
        CONFIG[""get_config()""] --> LIFESPAN[""lifespan async context""]
        LIFESPAN --> APP[""FastAPI app""]
        APP --> CORS[""CORSMiddleware""]
        APP --> GZIP[""GZipMiddleware""]
        APP --> EVENTS_MW[""EventHandlerASGIMiddleware""]
    end

    subgraph "Domain Routers [invokeai/app/api/routers/]"
        APP --> IMAGES[""images_router (/v1/images)""]
        APP --> MODELS[""model_manager_router (/v1/models)""]
        APP --> BOARDS[""boards_router (/v1/boards)""]
        APP --> QUEUE[""session_queue_router (/v1/queue)""]
        APP --> WORKFLOWS[""workflows_router (/v1/workflows)""]
    end
```

API routers validate incoming request payloads, check authorization via dependency injectors like `CurrentUserOrDefault` [invokeai/app/api/routers/images.py:14-14](), and invoke underlying services through `ApiDependencies.invoker.services`.

Sources: `[invokeai/app/api_app.py:42-76]`, `[invokeai/app/api_app.py:122-134]`, `[invokeai/app/api/routers/images.py:59-75]()`

---

## Service Container & Invocation Runtime

The service layer is anchored by the `InvocationServices` container class [invokeai/app/services/invocation_services.py:43-105](), which centralizes references to database storage, file storage, job queues, event brokers, and model managers.

The following diagram maps the logical service abstractions to their concrete classes instantiated during startup:

```mermaid
graph TB
    subgraph "Service Container Architecture"
        CONTAINER[""InvocationServices""]

        subgraph "Core Business Logic"
            IMAGE_SVC[""ImageService""]
            BOARD_SVC[""BoardService""]
            MODEL_SVC[""ModelManagerService""]
            QUEUE_SVC[""DefaultSessionProcessor & SqliteSessionQueue""]
        end

        subgraph "Infrastructure & Events"
            EVENT_SVC[""FastAPIEventService""]
            LOGGER[""Logger""]
            URL_SVC[""LocalUrlService""]
        end
    end

    CONTAINER --> IMAGE_SVC
    CONTAINER --> BOARD_SVC
    CONTAINER --> MODEL_SVC
    CONTAINER --> QUEUE_SVC
    CONTAINER --> EVENT_SVC
    CONTAINER --> LOGGER
    CONTAINER --> URL_SVC
```

The `Invoker` class coordinates execution, managing startup/shutdown routines across all services that implement lifecycle hooks.

Sources: `[invokeai/app/services/invocation_services.py:43-105]()`, `[invokeai/app/api/dependencies.py:80-193]()`, `[invokeai/app/services/invoker.py:7-38]()`

---

## Storage and Persistence Architecture

InvokeAI decouples metadata storage from binary asset persistence:
- **Relational Metadata:** Managed via SQLite tables handled through specialized record storage classes (e.g., `SqliteImageRecordStorage`, `SqliteBoardRecordStorage`).
- **Binary Assets & Tensors:** Stored on the filesystem via `DiskImageFileStorage` and type-safe `ObjectSerializerDisk` instances for tensors, conditioning data, and intermediate objects.

```mermaid
graph TB
    subgraph "Persistence Layer"
        SQLITE[""SQLite Database""]
        FILESYSTEM[""File System Storage""]
    end

    subgraph "Storage Adapters"
        IMG_REC[""SqliteImageRecordStorage""]
        IMG_FILE[""DiskImageFileStorage""]
        OBJ_SER[""ObjectSerializerDisk[Tensor]""]
    end

    IMG_REC -->|SQL queries| SQLITE
    IMG_FILE -->|Binary read/write| FILESYSTEM
    OBJ_SER -->|Serialized tensors| FILESYSTEM
```

Sources: `[invokeai/app/api/dependencies.py:94-154]()`, `[invokeai/app/services/object_serializer/object_serializer_disk.py:20-94]()`

---

## Communication Patterns: REST & Socket.IO

The backend communicates with clients via two primary mechanisms:
1. **HTTP REST Endpoints:** Synchronous CRUD operations, file uploads (`/v1/images/upload`) [invokeai/app/api/routers/images.py:89-98](), model management, and workflow persistence.
2. **Socket.IO Real-Time Channels:** Asynchronous event streaming driven by `FastAPIEventService`, broadcasting queue progress, execution updates, and system notifications to connected clients.

Sources: `[invokeai/app/api_app.py:109-110]()`, `[invokeai/app/api/dependencies.py:109]()`, `[invokeai/app/api/routers/images.py:89-128]()`

---

# Page: Development Environment & Agent Conventions

# Development Environment & Agent Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-metadata-checks.yml](.github/workflows/pr-metadata-checks.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [docs/src/content/docs/development/Setup/dev-environment.mdx](docs/src/content/docs/development/Setup/dev-environment.mdx)
- [scripts/check_platform_locks.py](scripts/check_platform_locks.py)
- [scripts/check_pr_metadata.py](scripts/check_pr_metadata.py)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/test_check_platform_locks.py](tests/test_check_platform_locks.py)
- [tests/test_check_pr_metadata.py](tests/test_check_pr_metadata.py)

</details>



This document outlines the developer environment setup procedures, dependency lock verification scripts, pull request validation rules, and agent conventions for testing and coding across the InvokeAI repository.

---

## 1. Development Environment Setup & Synchronization

Setting up a local development environment requires managing Python dependencies via `uv`, synchronizing binary assets through Git LFS, and configuring the database runtime.

### Python Environment and Dependencies
InvokeAI manages backend dependencies via `uv` using a strict lockfile. Developers must run `uv sync` with specific package extras corresponding to their local hardware (`cuda`, `cpu`, `xformers`), testing frameworks (`test`), and development tooling (`dev`) [`docs/src/content/docs/development/Setup/dev-environment.mdx:57-64`]().

```sh
uv sync --frozen \
  --python 3.12 \
  --managed-python \
  --extra dev \
  --extra test \
  --extra cuda \
  --extra xformers
```

### Git LFS and User Data Directory
Large model test assets, binaries, and reference fixtures are handled by Git LFS. Automatic fetching must be enabled before checking out or pulling:
```shell
git config lfs.fetchinclude "*"
git lfs pull
```
User state, such as SQLite databases, images, and configuration files, defaults to `~/invokeai`. For development, SQLite can be configured to run in ephemeral memory by setting `use_memory_db: true` and `scan_models_on_startup: true` in `invokeai.yaml` [`docs/src/content/docs/development/Setup/dev-environment.mdx:9-13`]().

### Backend Hot-Reloading
To avoid restarting the FastAPI server and re-loading multi-gigabyte models during backend python development, the server accepts the `--dev_reload` flag. This delegates file observation and on-the-fly patching to `jurigged` [`docs/src/content/docs/development/Setup/dev-environment.mdx:95-102`]().

Sources: `docs/src/content/docs/development/Setup/dev-environment.mdx:9-102`()

---

## 2. Lockfile Platform Enforcement & Integrity Checks

Cross-platform stability is enforced via `scripts/check_platform_locks.py`, which analyzes `uv.lock` for platform-specific wheel availability and registry correctness on non-x86_64 targets such as `win_arm64` and `linux/aarch64` [`scripts/check_platform_locks.py:1-22`]().

### Platform Validation Rules
1. **Linux aarch64**: The `cuda` extra must resolve pinned CUDA toolkits from PyTorch's index, while `cpu` falls back to PyPI [`scripts/check_platform_locks.py:70-95`]().
2. **Windows on ARM64 (win_arm64)**: Packages like `torch` and `torchvision` must map to NVIDIA's out-of-tree registry. Every package in the dependency closure must provide a `win_arm64` wheel or be explicitly whitelisted if its sdist builds pure-Python assets (e.g., `imageio-ffmpeg`) [`scripts/check_platform_locks.py:96-117`]().

```mermaid
graph TD
    A["uv.lock"] --> B["scripts/check_platform_locks.py"]
    B --> C["PlatformEvaluator"]
    C --> D["linux/aarch64: Verify CUDA/CPU Extra Pins"]
    C --> E["win32/ARM64: Validate NVIDIA OOT Registry & Closure Wheels"]
    D --> F["Assert Match"]
    E --> F
    F -->|Failure| G["Exit 1: Reject Lockfile"]
    F -->|Success| H["Exit 0: Pass CI Gate"]
```
*Diagram 1: Platform Lock Validation Pipeline translating lockfile contents to architectural compliance checks.*

Sources: `scripts/check_platform_locks.py:1-118`(), `tests/test_check_platform_locks.py:1-25`()

---

## 3. Pull Request Metadata Validation & Contribution Rules

All pull requests must follow strict Conventional Commit naming standards and conform to repository structural templates. These rules are enforced automatically by `scripts/check_pr_metadata.py` during GitHub Actions CI checks [`.github/workflows/pr-metadata-checks.yml:1-47`(), `scripts/check_pr_metadata.py:1-9`]().

### Validation Checks
* **Title Rules**: The title must follow the Conventional Commits format (`type(scope)!: subject`), where `type` is one of `feat`, `fix`, `docs`, `chore`, `ci`, `test`, `refactor`, `perf`, `build`, `style`, or `revert` [`scripts/check_pr_metadata.py:15-29`](). Mentioning the legacy frontend bundle keyword `webv2` in the PR title is explicitly prohibited; contributors must use feature area scopes instead (e.g., `fix(canvas): ...`) [`scripts/check_pr_metadata.py:32-51`]().
* **Body Rules**: The PR description body must maintain the heading order specified in `.github/pull_request_template.md`. The sections `Summary`, `QA Instructions`, `Review`, and `Checklist` are strictly required [`scripts/check_pr_metadata.py:17-25`(), `scripts/check_pr_metadata.py:86-103`]().

```mermaid
graph TD
    A["GitHub PR Event (PR_TITLE, PR_BODY)"] --> B["scripts/check_pr_metadata.py::main()"]
    B --> C["check_title()"]
    B --> D["check_body()"]
    C --> E["Validate Conventional Commit Regex TITLE_RE"]
    C --> F["Check Forbidden Term FORBIDDEN_TITLE_WORD (webv2)"]
    D --> G["body_headings() Parse CommonMark/HTML Comments"]
    D --> H["Validate Section Presence & Order against SECTIONS"]
    E & F & G & H --> I{"Failures Found?"}
    I -->|Yes| J["Print Errors & Exit 1"]
    I -->|No| K["Exit 0 (Pass)"]
```
*Diagram 2: PR Metadata Verification Workflow mapping environment inputs to assertion functions.*

Sources: `scripts/check_pr_metadata.py:1-117`(), `tests/test_check_pr_metadata.py:1-43`(), `.github/workflows/pr-metadata-checks.yml:1-47`()

---

## 4. Testing Conventions, Fixtures & CI Execution

InvokeAI enforces rigorous isolation and environment hygiene rules for its Python test suite, governed by `tests/AGENTS.md` and executed across a matrix in `.github/workflows/python-tests.yml` [`tests/AGENTS.md:1-21`(), `.github/workflows/python-tests.yml:1-124`]().

### Core Test Principles
* **Real Components & Mock Isolation**: Real temporary SQLite databases, filesystems, and tensor operations are preferred. External services, expensive models, and unavailable hardware must be mocked. Transaction managers, authentication layers, concurrency mechanisms, and numerical computations under test must never be mocked [`tests/AGENTS.md:5-6`]().
* **Execution & Parallelism**: Local testing leverages `pytest` with xdist parallelism. CI runs one worker per logical CPU core (`-n logical`) with `OMP_NUM_THREADS='1'` to prevent thread contention over physical cores [`tests/AGENTS.md:8-9`(), `.github/workflows/python-tests.yml:117-124`]().
* **Test Markers**:
  * `platform_independent`: Applied exclusively when test behavior is guaranteed to be identical across all operating systems and dependency configurations [`tests/AGENTS.md:18`]().
  * `ffmpeg`: Applied to tests executing ffmpeg binaries or loading `libav` bindings [`tests/AGENTS.md:19`]().
* **Hardware & CPU Constraints**: No CPU `bf16` matrix multiplication should be run unless low precision is the specific behavior under test, as certain CPU architectures encounter illegal instruction faults (`0xc000001d`) [`tests/AGENTS.md:21`]().

Sources: `tests/AGENTS.md:1-21`(), `.github/workflows/python-tests.yml:1-158`()

---

# Page: Frontend Architecture (webv2)

# Frontend Architecture (webv2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts)

</details>



This page provides an overview of the webv2 React 19 + Vite application architecture for InvokeAI. The frontend is organized into strict module groups (`app`, `platform`, `workbench`, `features`), governed by automated dependency-policy static analysis and performance gates. For detailed technical specifications, refer to the child pages:
- [Application Bootstrap & Module Boundaries](#2.1)
- [API Integration & Schema](#2.2)
- [Build System, Testing & Performance Gates](#2.3)
- [Workbench Shell, State & Settings](#2.4)

Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-12](), [invokeai/frontend/webv2/package.json:1-108]()

## Module Groups and Dependency Direction

The webv2 codebase enforces a strict unidirectional dependency graph across four top-level module groups:
- `app/`: Application bootstrap, provider assembly, routing, and composition roots (`app/main.tsx`, `app/router.tsx`) [invokeai/frontend/webv2/ARCHITECTURE.md:5](), [invokeai/frontend/webv2/ARCHITECTURE.md:25]().
- `platform/`: Domain-neutral application infrastructure (transport primitives, socket mechanics, state utilities, query client, theme system) [invokeai/frontend/webv2/ARCHITECTURE.md:6](), [invokeai/frontend/webv2/ARCHITECTURE.md:26-32]().
- `workbench/`: Atomic project aggregate, layout, shell, and the canvas engine/operations runtimes [invokeai/frontend/webv2/ARCHITECTURE.md:7]().
- `features/<domain>/`: Domain-specific behavior exposed exclusively through registered top-level public interfaces (`features/<domain>/index.ts`) [invokeai/frontend/webv2/ARCHITECTURE.md:8]().

The strict dependency rule mandates that execution flows downward: `app -> workbench/features -> platform` [invokeai/frontend/webv2/ARCHITECTURE.md:12](). Features cannot depend on `app` or `workbench`, and pure feature cores remain completely free of transport, React, or UI dependencies [invokeai/frontend/webv2/ARCHITECTURE.md:14-16]().

```mermaid
graph TD
    subgraph "Application"
        app["app/main.tsx"]
    end
    
    subgraph "Workbenches & Features"
        workbench["workbench/"]
        features["features/<domain>/"]
    end
    
    subgraph "Platform Infrastructure"
        platform["platform/"]
    end
    
    app --> workbench
    app --> features
    workbench --> platform
    features --> platform
```
Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-18](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts:1-44]()

## Dependency Policy Enforcement

Architecture integrity is continuously verified via static analysis tests executed through `pnpm architecture:check` [invokeai/frontend/webv2/package.json:10](). The test runner parses TypeScript abstract syntax trees (ASTs) to reject:
- Cross-feature implementation bypasses (forcing imports through `src/architecture/featureInterfaces.ts`) [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:73-80]().
- Direct imports of private canvas engine internals (enforcing usage of `@workbench/canvas-engine/api` or `@workbench/canvas-operations/api`) [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:82-92]().
- Purity violations where pure-core modules import React, Chakra UI, or transport layers [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:126-130]().

Sources: [invokeai/frontend/webv2/package.json:10](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:64-145]()

## Child Pages & Detailed Topics

For deeper technical breakdowns, inspect the following child pages:
- **[Application Bootstrap & Module Boundaries](#2.1)** — Covers `app/main.tsx` boot sequence, routing, composition roots, feature public interfaces, pure-core rules, and the `dependencyPolicy` static analysis tests.
- **[API Integration & Schema](#2.2)** — Covers OpenAPI schema generation (`frontend/api/openapi.json`, `schema.ts`), typed query layer, invocation submission contracts, and Socket.IO event handling.
- **[Build System, Testing & Performance Gates](#2.3)** — Covers Vite/Rolldown chunking configuration, pnpm workspace patches, browser smoke tests, mock backend fixtures, accessibility journeys, and performance baselines.
- **[Workbench Shell, State & Settings](#2.4)** — Covers the workbench store/state, projects, layout presets, settings store, command palette, hotkeys catalog, and dialogs.

Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:1-43](), [invokeai/frontend/webv2/package.json:1-52]()

---

# Page: Application Bootstrap & Module Boundaries

# Application Bootstrap & Module Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/scripts/mock-backend.mjs](invokeai/frontend/webv2/scripts/mock-backend.mjs)
- [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs](invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs)
- [invokeai/frontend/webv2/src/app/App.tsx](invokeai/frontend/webv2/src/app/App.tsx)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.ts)
- [invokeai/frontend/webv2/src/workbench/settings/contracts.ts](invokeai/frontend/webv2/src/workbench/settings/contracts.ts)
- [invokeai/frontend/webv2/src/workbench/settings/store.test.ts](invokeai/frontend/webv2/src/workbench/settings/store.test.ts)
- [invokeai/frontend/webv2/src/workbench/settings/store.ts](invokeai/frontend/webv2/src/workbench/settings/store.ts)
- [invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.tsx](invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.lateVersion.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.lateVersion.browser.test.tsx)

</details>



This document covers the webv2 React 19 + Vite application bootstrap sequence, top-level module groups, composition roots, feature public interfaces, pure-core rules, and the static analysis architecture tests enforced by `dependencyPolicy.test.ts`.

## Application Bootstrap & Entry (`app/main.tsx`)

The application initializes directly from `src/app/main.tsx` referenced by `index.html` (`[invokeai/frontend/webv2/ARCHITECTURE.md:35]()`). Runtime boot files, provider assemblies, routes and guards, adapter selection, cross-module dependency construction, and theme/language DOM controllers are owned exclusively by the `app/` module group (`[invokeai/frontend/webv2/ARCHITECTURE.md:25]()`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        main["src/app/main.tsx"]
        router["src/app/router.tsx"]
        App["src/app/App.tsx"]
        auth["app/main.tsx auth hook"]
    end
    
    subgraph "NaturalLanguageSpace"
        IndexHTML["index.html entry"] --> main
        main --> auth
        auth --> router
        router --> App
    end
```

**Application Bootstrap & Entry Flow**
Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:25](), [invokeai/frontend/webv2/ARCHITECTURE.md:35]()

## Module Architecture & Dependency Direction

The codebase enforces strict top-level module grouping and directional dependencies: `app -> workbench/features -> platform` (`[invokeai/frontend/webv2/ARCHITECTURE.md:12]()`). 

| Module Group | Owned Implementation | Must Not Own |
|---|---|---|
| `app/` | `main`, provider assembly, routes/guards, adapter selection, cross-module wiring | Domain behavior, transport implementation, reusable state/UI (`[invokeai/frontend/webv2/ARCHITECTURE.md:25]`) |
| `platform/` | Domain-neutral infrastructure (`transport`, `state`, `query`, `i18n`, `logging`, `ui`, `runtime`) | Workbench widgets or feature-specific views (`[invokeai/frontend/webv2/ARCHITECTURE.md:26-32]`) |
| `workbench/` | Atomic project aggregate, layout, shell, widget runtime, extension runtime (`[invokeai/frontend/webv2/ARCHITECTURE.md:7]`) | Reusable control or theme implementation (`[invokeai/frontend/webv2/ARCHITECTURE.md:33]`) |
| `features/<domain>/` | Domain behavior accessed via top-level public entry modules (`[invokeai/frontend/webv2/ARCHITECTURE.md:8]`) | Direct peer feature internal implementations |

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        AppModule["app/"]
        WorkbenchModule["workbench/"]
        FeatureModule["features/<domain>/"]
        PlatformModule["platform/"]
    end
    
    AppModule --> WorkbenchModule
    AppModule --> FeatureModule
    WorkbenchModule --> PlatformModule
    FeatureModule --> PlatformModule
```

**Top-Level Module Dependency Flow**
Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:3-12]()

## Feature Public Interfaces & Composition Roots

Feature callers import only a feature's public entry modules registered in `src/architecture/featureInterfaces.ts` (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:14]()`, `[invokeai/frontend/webv2/ARCHITECTURE.md:14]()`). Any unregistered feature or sub-module path is private, making boundary violations fail-closed during static analysis (`[invokeai/frontend/webv2/ARCHITECTURE.md:14]()`). 

Composition roots (such as `app/router.tsx` and `app/WorkbenchApp.tsx`) explicitly bind authenticated sockets, editor runtimes, and feature UI providers (`[invokeai/frontend/webv2/ARCHITECTURE.md:39]()`).

Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:14](), [invokeai/frontend/webv2/ARCHITECTURE.md:39](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:14]()

## Pure-Core Rules & Implementation Constraints

Features may group substantial behavior under `core/`, `data/`, and `ui/` directories (`[invokeai/frontend/webv2/ARCHITECTURE.md:16]()`). However, pure core modules adhere to strict purity rules:

- Pure cores never import transport, Data, React, or UI modules, including type-only imports (`[invokeai/frontend/webv2/ARCHITECTURE.md:16]`, `[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:126-130]()`).
- Production canvas callers consume services via `src/workbench/canvas-engine/api.ts` rather than the engine implementation root (`[invokeai/frontend/webv2/ARCHITECTURE.md:17]()`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CoreModule["features/example/core/policy.ts"]
        Transport["@platform/transport/http"]
        ReactUI["react / @platform/ui"]
    end
    
    CoreModule -- "Forbidden by policy" --> Transport
    CoreModule -- "Forbidden by policy" --> ReactUI
```

**Pure-Core Isolation Rule**
Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:16](), [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:126-130]()

## Static Analysis & Dependency Policy Tests (`dependencyPolicy.test.ts`)

Module boundaries and architecture invariants are automatically enforced via Vitest test suites executing `src/architecture/dependencyPolicy.test.ts` (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:1-150]()`). 

The test suite validates:
- Import reference classification across named, type, namespace, dynamic, and inline imports (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:30-52]()`).
- Rejection of illegal feature-to-workbench or feature-to-app dependencies (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:64-71]()`).
- Enforcement of feature public interfaces (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:73-80]()`).
- Canvas engine internal privacy protection (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:82-104]()`).
- Pure core independence from framework and transport layers (`[invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:126-130]()`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TestRunner["dependencyPolicy.test.ts"]
        Parser["checkDependency() / checkSource()"]
        Rules["feature-public-interface / feature-core-purity"]
    end
    
    subgraph "NaturalLanguageSpace"
        Vitest["Vitest architecture execution"] --> TestRunner
        TestRunner --> Parser
        Parser --> Rules
    end
```

**Static Analysis Test Pipeline**
Sources: [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts:1-150]()

---

# Page: API Integration & Schema

# API Integration & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx](docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx)
- [docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx](docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx)
- [invokeai/backend/model_manager/configs/main.py](invokeai/backend/model_manager/configs/main.py)
- [invokeai/backend/model_manager/load/model_loaders/moss_image.py](invokeai/backend/model_manager/load/model_loaders/moss_image.py)
- [invokeai/backend/moss_image/working_memory.py](invokeai/backend/moss_image/working_memory.py)
- [invokeai/frontend/api/openapi.json](invokeai/frontend/api/openapi.json)
- [invokeai/frontend/api/schema.ts](invokeai/frontend/api/schema.ts)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts)
- [invokeai/frontend/webv2/src/features/gallery/queries.ts](invokeai/frontend/webv2/src/features/gallery/queries.ts)
- [invokeai/frontend/webv2/src/features/generation/settings.ts](invokeai/frontend/webv2/src/features/generation/settings.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json](invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/upscale/core/graph.ts](invokeai/frontend/webv2/src/features/upscale/core/graph.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/settings.ts](invokeai/frontend/webv2/src/features/upscale/core/settings.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts](invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.test.ts](invokeai/frontend/webv2/src/workbench/invocation.test.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.ts](invokeai/frontend/webv2/src/workbench/invocation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationContracts.ts](invokeai/frontend/webv2/src/workbench/invocationContracts.ts)
- [invokeai/frontend/webv2/src/workbench/invocationPreparation.ts](invokeai/frontend/webv2/src/workbench/invocationPreparation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx](invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.ts](invokeai/frontend/webv2/src/workbench/invocationSubmit.ts)
- [invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts](invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts)
- [invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx)
- [tests/app/invocations/test_frontend_graph_node_types.py](tests/app/invocations/test_frontend_graph_node_types.py)
- [tests/backend/model_manager/configs/test_moss_image_identification.py](tests/backend/model_manager/configs/test_moss_image_identification.py)
- [tests/backend/model_manager/load/test_moss_image_loader.py](tests/backend/model_manager/load/test_moss_image_loader.py)
- [tests/backend/moss_image/test_working_memory.py](tests/backend/moss_image/test_working_memory.py)

</details>



This page covers how the InvokeAI frontend integrates with backend APIs, focusing on OpenAPI schema generation (`invokeai/frontend/api/openapi.json` and `invokeai/frontend/api/schema.ts`), the typed query layer, invocation submission contracts, and socket event handling.

## OpenAPI Schema Generation & Typing

InvokeAI synchronizes frontend TypeScript contracts with backend FastAPI routes via automated OpenAPI specification export. The backend generates an OpenAPI 3.1 schema which is compiled into static TypeScript definitions.

```mermaid
graph TB
    FastAPIApp["FastAPIApplication"] -->|Exposes| OpenAPIJson["openapi.json"]
    OpenAPIJson -->|TransformsTo| SchemaTs["schema.ts"]
    SchemaTs -->|Defines| PathsType["paths"]
    SchemaTs -->|Defines| OperationsType["operations"]
    SchemaTs -->|Defines| ComponentsType["components"]
```
*Figure 1: OpenAPI Schema Generation Bridge from FastAPI to Frontend Types.*

Sources: [invokeai/frontend/api/openapi.json:1-15](), [invokeai/frontend/api/schema.ts:1-24]()

The generated `schema.ts` exports core type namespaces (`paths`, `operations`, and `components`) that map directly to FastAPI endpoints like `/api/v1/auth/status` and `/api/v1/auth/login`.

Sources: [invokeai/frontend/api/openapi.json:9-28](), [invokeai/frontend/api/schema.ts:1-54]()

## Typed Query Layer & API Client Integration

The frontend leverages RTK Query bindings built on top of the OpenAPI definitions to enforce strict parameter and response typing across all REST calls.

```mermaid
graph LR
    SubApi["EndpointsDefinition"] -->|Uses| PathsType["paths"]
    SubApi -->|Queries| RestEndpoint["/api/v1/auth/me"]
    RestEndpoint -->|Returns| DtoSchema["UserDTO"]
```
*Figure 2: Typed REST Query Flow using Generated Schema Definitions.*

Sources: [invokeai/frontend/api/schema.ts:127-147]()

Endpoints maintain cache tags and automatic invalidation rules, ensuring that model configuration updates or authentication changes propagate cleanly across Redux slices.

Sources: [invokeai/frontend/api/schema.ts:120-180]()

## Invocation Submission Contracts & Preparation

User settings from the workbench shell are compiled into execution graphs via strict invocation preparation contracts. Frontend snapshot tests (`test_frontend_graph_node_types.py`) validate that node types, connection edge types, and literal inputs match the backend invocation registry.

```mermaid
graph TB
    WorkbenchSettings["WorkbenchSettingsUI"] -->|CompiledBy| InvocationPrep["invocationPreparation.ts"]
    InvocationPrep -->|ProducesContract| GraphPayload["GraphExecutionPayload"]
    GraphPayload -->|ValidatedBy| TestFrontendGraph["test_frontend_graph_node_types.py"]
    TestFrontendGraph -->|AssertsAgainst| InvocationRegistry["InvocationRegistry"]
```
*Figure 3: Invocation Submission Contract Pipeline bridging UI settings to backend node registries.*

Sources: [tests/app/invocations/test_frontend_graph_node_types.py:1-40](), [invokeai/frontend/webv2/src/features/generation/settings.ts:1-49]()

When workflows or generation settings are submitted, `invocationPreparation.ts` and `invocationSubmit.ts` map UI states into valid graph objects. The backend validates these edges using `are_connection_types_compatible` during the enqueue phase.

Sources: [tests/app/invocations/test_frontend_graph_node_types.py:75-102]()

## Socket Event Handling & Real-Time Updates

Backend session execution emits real-time events over Socket.IO (such as graph progress, node start/complete, and queue changes). The frontend listens to these events to trigger cache invalidations, update progress bars, and refresh media assets.

```mermaid
sequenceDiagram
    participant Backend as FastAPI / Socket.IO Server
    participant Frontend as Frontend Socket Listener
    participant QueryCache as RTK Query Cache
    
    Backend->>Frontend: session_progress / invocation_complete
    Frontend->>QueryCache: invalidateTags(['Queue', 'Images'])
    QueryCache->>Frontend: Refetch updated entity states
```
*Figure 4: Socket Event Handling and RTK Query Cache Invalidation Sequence.*

Sources: [invokeai/frontend/api/openapi.json:1-28]()

---

# Page: Build System, Testing & Performance Gates

# Build System, Testing & Performance Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/patches/@zag-js__menu@1.47.0.patch](invokeai/frontend/webv2/patches/@zag-js__menu@1.47.0.patch)
- [invokeai/frontend/webv2/patches/@zag-js__presence@1.47.0.patch](invokeai/frontend/webv2/patches/@zag-js__presence@1.47.0.patch)
- [invokeai/frontend/webv2/patches/@zag-js__tooltip@1.47.0.patch](invokeai/frontend/webv2/patches/@zag-js__tooltip@1.47.0.patch)
- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/pnpm-lock.yaml](invokeai/frontend/webv2/pnpm-lock.yaml)
- [invokeai/frontend/webv2/pnpm-workspace.yaml](invokeai/frontend/webv2/pnpm-workspace.yaml)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/scripts/mock-backend-fixtures.mjs](invokeai/frontend/webv2/scripts/mock-backend-fixtures.mjs)
- [invokeai/frontend/webv2/scripts/mock-backend-fixtures.test.mjs](invokeai/frontend/webv2/scripts/mock-backend-fixtures.test.mjs)
- [invokeai/frontend/webv2/scripts/mock-backend.mjs](invokeai/frontend/webv2/scripts/mock-backend.mjs)
- [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs](invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs)
- [invokeai/frontend/webv2/src/app/App.tsx](invokeai/frontend/webv2/src/app/App.tsx)
- [invokeai/frontend/webv2/src/features/workflow/data/README.md](invokeai/frontend/webv2/src/features/workflow/data/README.md)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.test.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.test.ts)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.ts)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryCache.test.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryCache.test.ts)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/ProjectWorkflowsView.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/ProjectWorkflowsView.tsx)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/settings/contracts.ts](invokeai/frontend/webv2/src/workbench/settings/contracts.ts)
- [invokeai/frontend/webv2/src/workbench/settings/store.test.ts](invokeai/frontend/webv2/src/workbench/settings/store.test.ts)
- [invokeai/frontend/webv2/src/workbench/settings/store.ts](invokeai/frontend/webv2/src/workbench/settings/store.ts)
- [invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.tsx](invokeai/frontend/webv2/src/workbench/shell/BetaNoticeDialog.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.lateVersion.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.lateVersion.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



This page details the build system configuration, Vite/Rolldown chunking strategies, pnpm workspace rules, patch management, browser smoke tests, mock backend fixtures, accessibility verification, and performance baselines for the `webv2` React workbench frontend.

---

## 1. Vite & Rolldown Chunking Configuration

The frontend build relies on Vite configured with Rolldown plugins and custom asset management scripts [invokeai/frontend/webv2/vite.config.mts:1-10](). To prevent excessive HTTP requests and chunk splitting overhead during initial boot, `vite.config.mts` defines explicit shared module groups via `ROUTE_SHARED_MODULES` [invokeai/frontend/webv2/vite.config.mts:35-138]().

### Build Pipeline and Chunking Architecture

The diagram below bridges natural language concepts to actual code symbols and configuration modules in `vite.config.mts` and related scripts.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CONFIG["invokeai/frontend/webv2/vite.config.mts"]
        SHARED["ROUTE_SHARED_MODULES<br/>(Font keys, models, state stores)"]
        CHUNK_SCRIPT["scripts/chunk-source-manifest.mjs"]
        LOCALE_PLUGIN["scripts/locale-assets-plugin.mjs"]
        SW_PLUGIN["scripts/service-worker-plugin.mjs"]
    end

    subgraph "Build Execution"
        VITE["Vite / Rolldown Build Engine"] --> PLUGINS["Plugin Pipeline"]
        PLUGINS --> CHUNK_SCRIPT
        PLUGINS --> LOCALE_PLUGIN
        PLUGINS --> SW_PLUGIN
    end

    CONFIG --> SHARED
    SHARED --> VITE
    VITE --> PROD_DIST["Production Output<br/>dist/"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [invokeai/frontend/webv2/vite.config.mts:1-138]()

---

## 2. pnpm Workspace & Patch Management

The workspace is structured using `pnpm` workspaces (`pnpm-workspace.yaml`) to manage packages and local dependencies under `webv2`. 

### Patch Management System
When third-party library adjustments are necessary without upstreaming delays, patches are maintained in `patches/` and applied automatically by `pnpm patch` during installation. For example, Zag.js component patches address interaction edge cases in overlays and tooltips:
- `patches/@zag-js__tooltip@1.47.0.patch`
- `patches/@zag-js__menu@1.47.0.patch`
- `patches/@zag-js__presence@1.47.0.patch`

These patches ensure proper focus trapping and modal presence behavior [invokeai/frontend/webv2/src/workbench/shell/WhatsNewDialog.browser.test.tsx:1-50]() across all workbench dialogs.

**Sources:** [invokeai/frontend/webv2/pnpm-workspace.yaml:1-5](), [invokeai/frontend/webv2/patches/@zag-js__tooltip@1.47.0.patch:1-25]()

---

## 3. Browser Smoke Tests & Test Infrastructure

Browser integration and component tests utilize Vitest running against browser environments (e.g. `LayersTree.browser.test.tsx`) [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:1-52]().

### Test Execution Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        TEST_FILE["LayersTree.browser.test.tsx"]
        ENGINE_STUB["createDocumentModel()<br/>createEmptyCanvasDocument()"]
        HOTKEY_RUNNER["executeCanvasHotkeyCommand()"]
    end

    subgraph "Test Runner"
        VITEST["Vitest Browser Mode"] --> TEST_FILE
        TEST_FILE --> ENGINE_STUB
        TEST_FILE --> HOTKEY_RUNNER
    end

    VITEST --> REPORT["Test Results & Coverage"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:1-55]()

---

## 4. Mock Backend Fixtures & Test Profiles

To support reliable E2E testing and standalone browser verification without running a live Python FastAPI server, `scripts/mock-backend.mjs` provides an in-memory HTTP server [invokeai/frontend/webv2/scripts/mock-backend.mjs:1-65]() that simulates API endpoints, client state storage, and error scenarios.

### Mock Backend Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        MOCK_SERVER["scripts/mock-backend.mjs"]
        FIXTURES["scripts/mock-backend-fixtures.mjs"]
        MEDIA["scripts/mock-media.mjs"]
        MEMORY_MOCK["scripts/mock-working-memory.mjs"]
    end

    CLIENT["Playwright / Browser Tests"] -->|HTTP / REST| MOCK_SERVER
    MOCK_SERVER --> FIXTURES
    MOCK_SERVER --> MEDIA
    MOCK_SERVER --> MEMORY_MOCK

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [invokeai/frontend/webv2/scripts/mock-backend.mjs:1-125](), [invokeai/frontend/webv2/scripts/mock-backend-fixtures.mjs:1-30]()

---

## 5. Accessibility Journeys & axe Audits

Automated accessibility validation is executed via Playwright scripts (`scripts/run-accessibility-journeys.mjs`) integrating `axe-core` checks (`scripts/accessibility/axe.mjs`) [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:1-15]().

### Accessibility Audit Pipeline
1. **Server Initialization**: Launches Vite preview server and mock backend [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:15-45]().
2. **Profile Reset**: Posts to `/__reset?profile=representative` to load standard fixture data [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:73-80]().
3. **Document Settlement**: Waits for font loading (`document.fonts.ready`) and CSS animation completion before running assertions [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:45-71]().
4. **Axe Verification**: Asserts zero WCAG violations across workbench layouts, dialogs, and navigation states [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:8-12]().

**Sources:** [invokeai/frontend/webv2/scripts/run-accessibility-journeys.mjs:1-112]()

---

## 6. Performance Baselines & Resource Budgets

Frontend performance is continuously gated against architectural baselines defined in `performance/architecture-baseline.json` and `performance/browser-baseline.json` [invokeai/frontend/webv2/performance/browser-baseline.json:1-45]().

### Tracked Performance Metrics
- **DOM Content Loaded Median**: Measured in milliseconds per route (e.g., `launchpad`, `editor-minimal`, `editor-canvas`) [invokeai/frontend/webv2/performance/browser-baseline.json:17-40]().
- **Resource Baselines**: Tracking raw script bytes, CSS bytes, font bytes, and request counts [invokeai/frontend/webv2/performance/browser-baseline.json:28-38]().
- **Longest Task Max**: Gated duration for main thread blocking tasks [invokeai/frontend/webv2/performance/browser-baseline.json:23-23]().

**Sources:** [invokeai/frontend/webv2/performance/browser-baseline.json:1-205](), [invokeai/frontend/webv2/performance/architecture-baseline.json:1-164]()

---

# Page: Workbench Shell, State & Settings

# Workbench Shell, State & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx](docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/LibraryCopyChoiceDialog.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/LibraryCopyChoiceDialog.tsx)
- [invokeai/frontend/webv2/src/platform/ui/Dialog.tsx](invokeai/frontend/webv2/src/platform/ui/Dialog.tsx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx](invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts](invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts)
- [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts](invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts)
- [invokeai/frontend/webv2/src/workbench/palette/entries.ts](invokeai/frontend/webv2/src/workbench/palette/entries.ts)
- [invokeai/frontend/webv2/src/workbench/projects/README.md](invokeai/frontend/webv2/src/workbench/projects/README.md)
- [invokeai/frontend/webv2/src/workbench/projects/components/ProjectFileOptionsProvider.browser.test.tsx](invokeai/frontend/webv2/src/workbench/projects/components/ProjectFileOptionsProvider.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/topbar/LayoutPresetStrip.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/topbar/LayoutPresetStrip.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/shell/topbar/LayoutPresetStrip.tsx](invokeai/frontend/webv2/src/workbench/shell/topbar/LayoutPresetStrip.tsx)
- [invokeai/frontend/webv2/src/workbench/workbenchState.test.ts](invokeai/frontend/webv2/src/workbench/workbenchState.test.ts)
- [invokeai/frontend/webv2/src/workbench/workbenchState.ts](invokeai/frontend/webv2/src/workbench/workbenchState.ts)
- [invokeai/frontend/webv2/src/workbench/workbenchStore.ts](invokeai/frontend/webv2/src/workbench/workbenchStore.ts)

</details>



This page covers the technical architecture of the InvokeAI webv2 workbench shell, state management, project persistence, layout presets, settings store, command palette, hotkeys catalog, and modal dialog infrastructure. For broader application bootstrap details, see [Application Bootstrap & Module Boundaries](#2.1). For API integration and schemas, see [API Integration & Schema](#2.2).

---

## 1. Workbench Store & State Management

The workbench state is managed through an external store implemented in `workbenchStore.ts` and backed by a comprehensive reducer in `workbenchState.ts`. Rather than traditional global Redux slices for every widget, the workbench maintains project-centric state trees where each project contains its own widget regions, active instances, canvas document models, generation settings, and workflow collections.

The external store provides subscription hooks and command factories (`createCommandFactory`) that translate typed payloads directly into reducer actions:

```mermaid
graph TD
    subgraph "Code Entity Space"
        WorkbenchStore["createWorkbenchStore()"]
        WorkbenchReducer["reduceWorkbench()"]
        CommandFactory["createCommandFactory()"]
        ExternalStore["createExternalStore()"]
    end
    
    UserAction["User Action / UI Event"] -->|dispatch| CommandFactory
    CommandFactory -->|WorkbenchAction| WorkbenchReducer
    WorkbenchReducer -->|New WorkbenchState| WorkbenchStore
    WorkbenchStore -->|subscribe / getSnapshot| ExternalStore
    ExternalStore --> UIComponents["React Components"]
    
    style WorkbenchStore fill:#none,stroke:#333
    style WorkbenchReducer fill:#none,stroke:#333
    style CommandFactory fill:#none,stroke:#333
    style ExternalStore fill:#none,stroke:#333
```
*Figure 1: Workbench state update flow from user interactions through command factories to the external store snapshot.*

**Sources:** [invokeai/frontend/webv2/src/workbench/workbenchStore.ts:1-1087](), [invokeai/frontend/webv2/src/workbench/workbenchState.ts:1-6928]()

---

## 2. Projects & Persistence Architecture

Projects encapsulate user workspaces and shared assets. As documented in `projects/README.md`, the backend holds a project as two distinct documents: **content** (shared configuration, canvas documents, workflow entries) and **workspace** (per-user layout, widgets, generation settings, prompt history). 

The frontend synchronizes these halves, managing revision counters (`expected_revision`, `baseRevision`, `baseWorkspaceRevision`) to prevent conflicting overwrites across multi-user sessions or multiple tabs. Stored media URLs are derived dynamically on load using `deserializeProjectDocument` to ensure compatibility with changing deployment origins.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectPersistence["Project Persistence & Synchronization"]
        ServerBackend["Authoritative Server Backend"]
        ClientMemory["In-Memory Frontend State"]
    end

    subgraph "Code Entity Space"
        ProjectReadme["projects/README.md"]
        Deserialize["deserializeProjectDocument()"]
        ProjectHalves["projectHalves.ts"]
        CreateProject["createProjectSettled()"]
    end

    ProjectPersistence --> ServerBackend
    ProjectPersistence --> ClientMemory
    ClientMemory --> ProjectHalves
    ProjectHalves --> Deserialize
    ServerBackend --> CreateProject
    
    style ProjectReadme fill:#none,stroke:#333
    style Deserialize fill:#none,stroke:#333
    style ProjectHalves fill:#none,stroke:#333
    style CreateProject fill:#none,stroke:#333
```
*Figure 2: Bridging project persistence concepts to underlying code modules and deserialization routines.*

**Sources:** [invokeai/frontend/webv2/src/workbench/projects/README.md:1-144](), [invokeai/frontend/webv2/src/workbench/workbenchState.ts:1-6928]()

---

## 3. Layout Presets & Widget Arrangements

The workbench supports flexible layout presets (such as Compose, Edit, Video, and Automate) that define how widget regions (`left`, `center`, `right`, `bottom`, and floating) are organized. Layout persistence and activation are managed via snapshot helpers like `createLayoutPresetSnapshot` and `resolveSavedLayoutPreset`.

The `LayoutPresetStrip` component allows users to switch between presets, reorder them via drag-and-drop primitives, and save custom layout configurations.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LayoutStrip["LayoutPresetStrip.tsx"]
        PresetSnapshots["layoutPresetSnapshots.ts"]
        PresetActivator["createLayoutPresetActivator()"]
        WidgetRegistry["widgetRegistry.ts"]
    end

    UserSelect["User Selects Preset"] --> LayoutStrip
    LayoutStrip --> PresetSnapshots
    PresetSnapshots --> PresetActivator
    PresetActivator --> WidgetRegistry
    WidgetRegistry --> RenderWidgets["Render Active Widgets"]

    style LayoutStrip fill:#none,stroke:#333
    style PresetSnapshots fill:#none,stroke:#333
    style PresetActivator fill:#none,stroke:#333
    style WidgetRegistry fill:#none,stroke:#333
```
*Figure 3: Layout preset activation pipeline.*

**Sources:** [invokeai/frontend/webv2/src/workbench/shell/topbar/LayoutPresetStrip.tsx](), [invokeai/frontend/webv2/src/workbench/workbenchState.ts:46-51]()

---

## 4. Settings Store & Preferences

Settings and user preferences govern application behavior, export options, and project pins. Layered settings (`settingsLayering: 1`) distinguish between global user defaults and project-specific overrides. Preferences can be inspected, patched via `patchWorkbenchPreferences`, and observed through selectors.

**Sources:** [invokeai/frontend/webv2/src/workbench/settings/store.ts](), [invokeai/frontend/webv2/src/workbench/projects/README.md:7-9]()

---

## 5. Command Palette & First-Party Commands

The command palette provides quick access to actions, navigation targets, and settings toggles via fuzzy search (`fuzzysort`). Entries are structured as `PaletteEntry` items grouped by categories such as `Recent`, `Generation`, `Queue`, `Navigation`, `Layout`, and `Settings`.

First-party application commands (defined in `firstPartyCommands.ts`) register actions like invoking generation (`app.invoke`), switching layout presets, recalling images (`gallery.remix`), and opening modal dialogs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PaletteEntries["palette/entries.ts"]
        FirstPartyCommands["hotkeys/firstPartyCommands.ts"]
        CommandPaletteStore["paletteStore.ts"]
        Fuzzysort["fuzzysort search"]
    end

    UserQuery["User types query / chord"] --> CommandPaletteStore
    CommandPaletteStore --> Fuzzysort
    Fuzzysort --> PaletteEntries
    PaletteEntries --> FirstPartyCommands
    FirstPartyCommands --> ExecuteAction["Execute Workbench Action"]

    style PaletteEntries fill:#none,stroke:#333
    style FirstPartyCommands fill:#none,stroke:#333
    style CommandPaletteStore fill:#none,stroke:#333
    style Fuzzysort fill:#none,stroke:#333
```
*Data flow for command palette query resolution and execution.*

**Sources:** [invokeai/frontend/webv2/src/workbench/palette/entries.ts:1-177](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:1-180]()

---

## 6. Hotkeys Catalog & Routing

Keyboard shortcuts are governed by `hotkeyCatalog.ts` and enforced via `WorkbenchHotkeyRuntime.tsx`. Chords support scoping (global, widget-specific, or modal) and conditional allowance inside editable text inputs (`allowInEditable`).

Region focus navigation (e.g., jumping between left, center, right, and bottom panels) uses specialized direction chords defined in `regionFocusHotkeys`.

**Sources:** [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:1-163](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:1-105]()

---

## 7. Dialogs & UI Overlays

Dialog windows throughout the workbench utilize a shared wrapper in `platform/ui/Dialog.tsx`. This wrapper integrates with `modalPresence` tracking to automatically disable background keyboard shortcuts while modal dialogs are open, and handles focus-trap safety and menu teardown stacking (`keepOpenThroughMenuTeardown`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        DialogWrapper["platform/ui/Dialog.tsx"]
        ChakraDialog["Chakra Dialog Root"]
        ModalPresence["registerModalPresence()"]
        FocusTrap["Focus Outside Handler"]
    end

    OpenDialog["Dialog Component Mounts"] --> DialogWrapper
    DialogWrapper --> ChakraDialog
    DialogWrapper --> ModalPresence
    DialogWrapper --> FocusTrap
    ModalPresence --> DisableHotkeys["Disable Global Hotkeys"]

    style DialogWrapper fill:#none,stroke:#333
    style ChakraDialog fill:#none,stroke:#333
    style ModalPresence fill:#none,stroke:#333
    style FocusTrap fill:#none,stroke:#333
```
*Lifecycle and modal presence management for workbench dialogs.*

**Sources:** [invokeai/frontend/webv2/src/platform/ui/Dialog.tsx:1-89]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx](docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx)
- [docs/src/generated/settings.json](docs/src/generated/settings.json)
- [invokeai/app/services/config/config_default.py](invokeai/app/services/config/config_default.py)
- [invokeai/app/services/session_queue/session_queue_common.py](invokeai/app/services/session_queue/session_queue_common.py)
- [invokeai/app/services/shared/execution_engine/child.py](invokeai/app/services/shared/execution_engine/child.py)
- [invokeai/app/services/shared/execution_engine/primitives.py](invokeai/app/services/shared/execution_engine/primitives.py)
- [invokeai/app/services/shared/execution_engine/runtime.py](invokeai/app/services/shared/execution_engine/runtime.py)
- [invokeai/app/services/shared/execution_engine/scheduler.py](invokeai/app/services/shared/execution_engine/scheduler.py)
- [invokeai/app/services/shared/execution_state_migration.py](invokeai/app/services/shared/execution_state_migration.py)
- [invokeai/app/util/tiny_autoencoder_previews.py](invokeai/app/util/tiny_autoencoder_previews.py)
- [invokeai/backend/model_manager/configs/tiny_autoencoder.py](invokeai/backend/model_manager/configs/tiny_autoencoder.py)
- [invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py](invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py)
- [invokeai/backend/tiny_autoencoder/preview.py](invokeai/backend/tiny_autoencoder/preview.py)
- [tests/app/services/model_manager/test_model_record_changes.py](tests/app/services/model_manager/test_model_record_changes.py)
- [tests/app/services/session_queue/test_session_queue_dequeue.py](tests/app/services/session_queue/test_session_queue_dequeue.py)
- [tests/app/services/session_queue/test_session_queue_reads.py](tests/app/services/session_queue/test_session_queue_reads.py)
- [tests/app/services/shared/test_execution_engine_child.py](tests/app/services/shared/test_execution_engine_child.py)
- [tests/app/services/shared/test_execution_engine_primitives.py](tests/app/services/shared/test_execution_engine_primitives.py)
- [tests/app/services/shared/test_execution_engine_scheduler.py](tests/app/services/shared/test_execution_engine_scheduler.py)
- [tests/app/util/test_tiny_autoencoder_previews.py](tests/app/util/test_tiny_autoencoder_previews.py)

</details>



This page provides a high-level overview of InvokeAI's Python backend architecture. The backend serves as the core processing engine, built around a FastAPI application, a centralized service container, configuration management via `InvokeAIAppConfig` [invokeai/app/services/config/config_default.py:76-115](), a deterministic graph execution runtime, and modular REST API routers.

For detailed technical coverage of sub-systems, refer to the child pages:
- **Configuration & Core Services**: See [Configuration & Core Services](#3.1)
- **Invocation & Graph Execution Engine**: See [Invocation & Graph Execution Engine](#3.2)
- **REST API, Auth & Multi-User Isolation**: See [REST API, Auth & Multi-User Isolation](#3.3)

---

## FastAPI Application & Service Container

The backend initializes via a FastAPI application defined in `invokeai/app/api_app.py` [invokeai/app/api_app.py:1-165](). It handles application startup and shutdown lifecycles, configures middleware (CORS, GZip, request redirection), and mounts static assets and API routers. 

All backend capabilities and storage layers are bound through the `InvocationServices` container, assembled at startup by `ApiDependencies.initialize()` [invokeai/app/api/dependencies.py:81-188](). Service coordination and execution orchestration are managed by the `Invoker` class [invokeai/app/services/invoker.py:7-38]().

### Diagram: Backend Service Container & Bootstrap
Title: Backend Service Container & Bootstrap

```mermaid
graph TD
    subgraph "Natural Language Space"
        BOOT["User Launch Request"] --> CONFIG["Load Global Settings"]
    end

    subgraph "Code Entity Space"
        CONFIG --> APP_CFG["InvokeAIAppConfig<br/>(invokeai/app/services/config/config_default.py)"]
        APP_CFG --> APP_INIT["ApiDependencies.initialize()<br/>(invokeai/app/api/dependencies.py)"]
        APP_INIT --> SERVICES["InvocationServices<br/>(invokeai/app/services/invocation_services.py)"]
        SERVICES --> INVOKER["Invoker<br/>(invokeai/app/services/invoker.py)"]
    end
```
Sources: [invokeai/app/api_app.py:1-165](), [invokeai/app/api/dependencies.py:81-188](), [invokeai/app/services/invoker.py:7-38](), [invokeai/app/services/config/config_default.py:76-115]()

---

## Configuration & Core Services (Child Link)

Configuration parameters are defined through `InvokeAIAppConfig` [invokeai/app/services/config/config_default.py:76-115]() and documented in generated settings metadata [docs/src/generated/settings.json:1-1259](). Core services manage session processing, disk and database storage for images and boards, download queues, and auxiliary utilities such as Tiny AutoEncoder (TAE) preview decoders [invokeai/app/util/tiny_autoencoder_previews.py:82-120]().

For detailed configuration schemas, device selection policies, and core service implementations, see [Configuration & Core Services](#3.1).

Sources: [invokeai/app/services/config/config_default.py:76-115](), [docs/src/generated/settings.json:1-1259](), [invokeai/app/util/tiny_autoencoder_previews.py:82-120]()

---

## Invocation & Graph Execution Engine (Child Link)

The graph execution engine compiles visual workflows and generation requests into structured execution DAGs managed by `ExecutionPlan` and `ExecutionScheduler` [invokeai/app/services/shared/execution_engine/scheduler.py:67-117](). It supports conditional branching (`IfInvocation`), loops, child sessions, queue scheduling, and execution state serialization/migration via utilities like `dump_execution_state()` [invokeai/app/services/shared/execution_state_migration.py:143-145]().

For detailed mechanics of graph compilation, schedulers, execution states, and node definitions, see [Invocation & Graph Execution Engine](#3.2).

### Diagram: Graph Execution Runtime & Scheduler
Title: Graph Execution Runtime & Scheduler

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Generation Request"] --> BUILD["Graph Construction"]
    end

    subgraph "Code Entity Space"
        BUILD --> PLAN["ExecutionPlan<br/>(invokeai/app/services/shared/execution_engine/scheduler.py)"]
        PLAN --> SCHED["ExecutionScheduler<br/>(invokeai/app/services/shared/execution_engine/scheduler.py)"]
        SCHED --> STATE["GraphExecutionState<br/>(invokeai/app/services/shared/graph.py)"]
        STATE --> MIGRATE["dump_execution_state()<br/>(invokeai/app/services/shared/execution_state_migration.py)"]
    end
```
Sources: [invokeai/app/services/shared/execution_engine/scheduler.py:67-117](), [invokeai/app/services/shared/execution_state_migration.py:143-145]()

---

## REST API, Auth & Multi-User Isolation (Child Link)

FastAPI route handlers are registered under the `/api/` prefix [invokeai/app/api_app.py:123-133](), providing endpoints for images, boards, galleries, videos, image maps, and model management. The API layer incorporates trusted route guards, token/password authentication mechanisms, rate limiting, and per-user workspace isolation.

For comprehensive details on API endpoints, route authentication, and multi-tenancy rules, see [REST API, Auth & Multi-User Isolation](#3.3).

Sources: [invokeai/app/api_app.py:123-133](), [invokeai/app/api/dependencies.py:155-184]()

---

# Page: Configuration & Core Services

# Configuration & Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx](docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx)
- [docs/src/content/docs/troubleshooting/faq.mdx](docs/src/content/docs/troubleshooting/faq.mdx)
- [docs/src/generated/settings.json](docs/src/generated/settings.json)
- [invokeai/app/api/routers/model_manager.py](invokeai/app/api/routers/model_manager.py)
- [invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py](invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py)
- [invokeai/app/services/bulk_download/bulk_download_default.py](invokeai/app/services/bulk_download/bulk_download_default.py)
- [invokeai/app/services/config/config_default.py](invokeai/app/services/config/config_default.py)
- [invokeai/app/services/image_index/image_index_base.py](invokeai/app/services/image_index/image_index_base.py)
- [invokeai/app/services/image_index/image_index_default.py](invokeai/app/services/image_index/image_index_default.py)
- [invokeai/app/services/session_processor/session_processor_default.py](invokeai/app/services/session_processor/session_processor_default.py)
- [invokeai/app/util/tiny_autoencoder_previews.py](invokeai/app/util/tiny_autoencoder_previews.py)
- [invokeai/backend/model_manager/configs/tiny_autoencoder.py](invokeai/backend/model_manager/configs/tiny_autoencoder.py)
- [invokeai/backend/model_manager/load/model_cache/model_cache.py](invokeai/backend/model_manager/load/model_cache/model_cache.py)
- [invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py](invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py)
- [invokeai/backend/tiny_autoencoder/preview.py](invokeai/backend/tiny_autoencoder/preview.py)
- [invokeai/backend/util/devices.py](invokeai/backend/util/devices.py)
- [invokeai/backend/working_memory/probe.py](invokeai/backend/working_memory/probe.py)
- [invokeai/frontend/webv2/src/features/models/core/types.ts](invokeai/frontend/webv2/src/features/models/core/types.ts)
- [invokeai/frontend/webv2/src/workbench/image-map/imageMap.test.ts](invokeai/frontend/webv2/src/workbench/image-map/imageMap.test.ts)
- [invokeai/frontend/webv2/src/workbench/image-map/imageMapStore.ts](invokeai/frontend/webv2/src/workbench/image-map/imageMapStore.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.tsx)
- [tests/app/routers/test_model_manager.py](tests/app/routers/test_model_manager.py)
- [tests/app/services/bulk_download/test_bulk_download.py](tests/app/services/bulk_download/test_bulk_download.py)
- [tests/app/services/image_index/test_image_index_service.py](tests/app/services/image_index/test_image_index_service.py)
- [tests/app/services/model_manager/test_model_record_changes.py](tests/app/services/model_manager/test_model_record_changes.py)
- [tests/app/util/test_tiny_autoencoder_previews.py](tests/app/util/test_tiny_autoencoder_previews.py)

</details>



## Purpose and Scope

The Configuration & Core Services layer establishes foundational infrastructure for InvokeAI's backend. This includes global application configuration management via `InvokeAIAppConfig`, generated settings documentation, hardware device selection via `TorchDevice`, session execution via the session processor, bulk archive downloading via `BulkDownloadService`, vector similarity search through `ImageIndexService`, and board/gallery data management.

Sources:
- [invokeai/app/services/config/config_default.py:76-115]()
- [invokeai/app/services/bulk_download/bulk_download_default.py:26-36]()

## Application Configuration & Generated Settings

The `InvokeAIAppConfig` class manages all application settings, loading from environment variables (`INVOKEAI_*`), command-line arguments, and `invokeai.yaml`. Settings schemas are serialized into documentation artifacts such as `docs/src/generated/settings.json`.

### Configuration Architecture

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        ENV["EnvironmentVariables"]
        FILE["invokeai.yaml"]
        CLI["InvokeAIArgs"]
        DEFAULT["DefaultValues"]
    end
    
    subgraph "Configuration Processing"
        LOADER["load_and_migrate_config"]
        MIGRATE["migrate_v3_config_dict"]
        VALIDATE["PydanticValidation"]
    end
    
    subgraph "Configuration Usage"
        CONFIG["InvokeAIAppConfig"]
        SERVICES["CoreServices"]
        DOCS["settings.json"]
    end
    
    CLI --> CONFIG
    ENV --> CONFIG
    FILE --> LOADER
    LOADER --> MIGRATE
    MIGRATE --> VALIDATE
    VALIDATE --> CONFIG
    DEFAULT --> CONFIG
    CONFIG --> SERVICES
    CONFIG --> DOCS
```

Sources:
- [invokeai/app/services/config/config_default.py:76-115]()
- [docs/src/generated/settings.json:1-25]()

### Configuration Categories

| Category | Key Settings | Purpose |
|----------|--------------|---------|
| **Web Server** | `host`, `port`, `allow_origins`, `ssl_certfile`, `base_url` | HTTP and proxy routing configuration |
| **Paths** | `models_dir`, `outputs_dir`, `db_dir`, `download_cache_dir` | File system locations and storage roots |
| **Logging** | `log_level`, `log_format`, `log_handlers`, `log_sql` | Logging and telemetry configuration |
| **Device & Memory** | `device`, `precision`, `max_cache_ram_gb`, `max_cache_vram_gb` | Hardware selection and resource caches |

Sources:
- [invokeai/app/services/config/config_default.py:76-115]()
- [docs/src/generated/settings.json:1-50]()

## Device Selection & Hardware Management

The backend delegates hardware selection to `TorchDevice`, resolving execution targets across CUDA, MPS, XPU, or CPU backends.

### Device Resolution Flow

```mermaid
flowchart TB
    START["TorchDevice.choose_torch_device"]
    CONFIG_CHECK{"app_config.device != 'auto'"}
    USE_CONFIG["UseConfiguredDevice"]
    CUDA_CHECK{"torch.cuda.is_available"}
    USE_CUDA["UseCudaDevice"]
    MPS_CHECK{"torch.backends.mps.is_available"}
    USE_MPS["UseMpsDevice"]
    USE_CPU["UseCpuDevice"]
    NORMALIZE["TorchDevice.normalize"]
    
    START --> CONFIG_CHECK
    CONFIG_CHECK -- "Yes" --> USE_CONFIG
    CONFIG_CHECK -- "No" --> CUDA_CHECK
    CUDA_CHECK -- "Yes" --> USE_CUDA
    CUDA_CHECK -- "No" --> MPS_CHECK
    MPS_CHECK -- "Yes" --> USE_MPS
    MPS_CHECK -- "No" --> USE_CPU
    
    USE_CONFIG --> NORMALIZE
    USE_CUDA --> NORMALIZE
    USE_MPS --> NORMALIZE
    USE_CPU --> NORMALIZE
```

Sources:
- [invokeai/backend/util/devices.py:49-103]()

## Session Processor & Execution Runtime

The session processor manages the execution queue (`SessionQueueService`) and drives workflow graphs step-by-step through session runner abstractions.

### Session Processing Pipeline

```mermaid
flowchart TB
    subgraph "Queue & Scheduling"
        QUEUE["SessionQueueService"]
        PROCESSOR["SessionProcessor"]
    end
    
    subgraph "Execution"
        RUNNER["SessionRunner"]
        INVOCATION["BaseInvocation.invoke_internal"]
        CONTEXT["InvocationContext"]
    end
    
    subgraph "Events & Storage"
        EVENTS["EventService"]
        DB["DatabaseStorage"]
    end
    
    QUEUE --> PROCESSOR
    PROCESSOR --> RUNNER
    RUNNER --> INVOCATION
    INVOCATION --> CONTEXT
    RUNNER --> EVENTS
    QUEUE --> DB
```

Sources:
- [invokeai/app/services/session_processor/session_processor_default.py:71-110]()

## Bulk Download Service

`BulkDownloadService` packages groups of images or entire boards into downloadable ZIP archives asynchronously.

### Bulk Archive Generation

```mermaid
sequenceDiagram
    participant CLIENT as "API Client"
    participant SVC as "BulkDownloadService"
    participant BOARD as "BoardImageRecords"
    participant IMG as "ImagesService"
    participant ZIP as "ZipFile"
    
    CLIENT->>SVC: handler(image_names, board_id, bulk_download_item_id)
    SVC->>EVENTS: _signal_job_started()
    alt board_id present
        SVC->>BOARD: get_all_board_image_names_for_board()
    end
    SVC->>IMG: get_path(image_name) for each
    SVC->>ZIP: Write entries to partial .zip file
    SVC->>SVC: Atomic os.replace(partial_path, zip_file_path)
    SVC->>EVENTS: _signal_job_completed()
    SVC->>CLIENT: Return archive path via get_path()
```

Sources:
- [invokeai/app/services/bulk_download/bulk_download_default.py:37-77]()
- [invokeai/app/services/bulk_download/bulk_download_default.py:103-128]()

## Image Index & Vector Similarity Service

`ImageIndexService` runs background workers that index generated media assets (images and videos) by computing embeddings via models like CLIP Vision or SigLIP, storing them in SQLite, and supporting vector similarity searches and UMAP projections.

### Indexing Pipeline

```mermaid
flowchart TB
    subgraph "Asset Ingestion"
        IMAGES["ImagesService / VideoService"]
        QUEUE["IndexQueue"]
    end
    
    subgraph "Embedding Extraction"
        ENCODER["CLIPVision / SigLIP Model"]
        NORM["_normalize_query_vector"]
    end
    
    subgraph "Storage & Projections"
        DB["ImageIndexRecords (SQLite)"]
        UMAP["compute_umap / Projection"]
    end
    
    IMAGES --> QUEUE
    QUEUE --> ENCODER
    ENCODER --> NORM
    NORM --> DB
    DB --> UMAP
```

Sources:
- [invokeai/app/services/image_index/image_index_default.py:54-115]()

## Board & Gallery Services

Board and gallery services manage logical asset groupings, permissions, and relationships between image records and user-defined boards.

### Gallery and Board Data Flow

```mermaid
flowchart LR
    subgraph "API / Router Layer"
        ROUTER["Boards & Gallery Routers"]
    end
    
    subgraph "Service Layer"
        BOARD_SVC["BoardRecordService"]
        BOARD_IMG_SVC["BoardImageRecordService"]
        IMAGE_SVC["ImageService"]
    end
    
    subgraph "Persistence"
        DB["SQLite Database"]
    end
    
    ROUTER --> BOARD_SVC
    ROUTER --> BOARD_IMG_SVC
    ROUTER --> IMAGE_SVC
    
    BOARD_SVC --> DB
    BOARD_IMG_SVC --> DB
    IMAGE_SVC --> DB
```

Sources:
- [invokeai/app/services/board_records/board_records_common.py:9-13]()
- [invokeai/app/services/bulk_download/bulk_download_default.py:81-90]()

---

# Page: Invocation & Graph Execution Engine

# Invocation & Graph Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/08.Workflows/loop-nodes.mdx](docs/src/content/docs/Users Guide/08.Workflows/loop-nodes.mdx)
- [docs/src/content/docs/contributing/loop-nodes.md](docs/src/content/docs/contributing/loop-nodes.md)
- [invokeai/app/invocations/loops.py](invokeai/app/invocations/loops.py)
- [invokeai/app/services/session_queue/session_queue_common.py](invokeai/app/services/session_queue/session_queue_common.py)
- [invokeai/app/services/shared/README.md](invokeai/app/services/shared/README.md)
- [invokeai/app/services/shared/execution_engine/child.py](invokeai/app/services/shared/execution_engine/child.py)
- [invokeai/app/services/shared/execution_engine/primitives.py](invokeai/app/services/shared/execution_engine/primitives.py)
- [invokeai/app/services/shared/execution_engine/runtime.py](invokeai/app/services/shared/execution_engine/runtime.py)
- [invokeai/app/services/shared/execution_engine/scheduler.py](invokeai/app/services/shared/execution_engine/scheduler.py)
- [invokeai/app/services/shared/execution_state_migration.py](invokeai/app/services/shared/execution_state_migration.py)
- [invokeai/app/services/shared/graph.py](invokeai/app/services/shared/graph.py)
- [invokeai/app/services/shared/graph_execution_runtime.py](invokeai/app/services/shared/graph_execution_runtime.py)
- [invokeai/app/services/shared/graph_if_activation.py](invokeai/app/services/shared/graph_if_activation.py)
- [invokeai/app/services/shared/graph_if_dependencies.py](invokeai/app/services/shared/graph_if_dependencies.py)
- [invokeai/app/services/shared/graph_if_runtime.py](invokeai/app/services/shared/graph_if_runtime.py)
- [invokeai/app/services/shared/graph_iterator_ancestry.py](invokeai/app/services/shared/graph_iterator_ancestry.py)
- [tests/app/invocations/test_node_discovery.py](tests/app/invocations/test_node_discovery.py)
- [tests/app/services/session_processor/test_for_loop_processor.py](tests/app/services/session_processor/test_for_loop_processor.py)
- [tests/app/services/session_processor/test_for_loop_processor_sqlite.py](tests/app/services/session_processor/test_for_loop_processor_sqlite.py)
- [tests/app/services/session_queue/test_session_queue_dequeue.py](tests/app/services/session_queue/test_session_queue_dequeue.py)
- [tests/app/services/session_queue/test_session_queue_reads.py](tests/app/services/session_queue/test_session_queue_reads.py)
- [tests/app/services/shared/test_execution_engine_child.py](tests/app/services/shared/test_execution_engine_child.py)
- [tests/app/services/shared/test_execution_engine_primitives.py](tests/app/services/shared/test_execution_engine_primitives.py)
- [tests/app/services/shared/test_execution_engine_scheduler.py](tests/app/services/shared/test_execution_engine_scheduler.py)
- [tests/app/services/test_for_loop_session_runner.py](tests/app/services/test_for_loop_session_runner.py)

</details>



## Purpose and Scope

Section 3.2 details the core execution machinery of InvokeAI: `BaseInvocation` definitions, dynamic graph construction and topological validation, conditional (`If`) and loop (`For`) runtime control flow, deterministic dependency scheduling (`ExecutionScheduler`), child session execution and workflow calls (`ChildExecutionRecord`), the session queue (`SessionQueue`), and state-migration compatibility layers (`dump_execution_state` / `load_execution_state`).

Sources:
- [invokeai/app/invocations/baseinvocation.py]()
- [invokeai/app/services/shared/graph.py]()
- [invokeai/app/services/shared/execution_engine/scheduler.py]()
- [invokeai/app/services/shared/execution_state_migration.py]()

---

## BaseInvocation Definitions & Invocation Registry

Operations in InvokeAI are defined as discrete subclasses of `BaseInvocation` [invokeai/app/invocations/baseinvocation.py:169-281](). The `@invocation` decorator registers these classes into the global `InvocationRegistry`, which generates Pydantic `TypeAdapter` unions for validation and serialization [invokeai/app/invocations/baseinvocation.py:286-422]().

### Invocation Architecture

Diagram: Invocation Code Entity Space Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Node Registration"]
        B["Invocation Execution"]
        C["Output Generation"]
    end
    
    subgraph "Code Entity Space"
        D["@invocation(\"compel\") decorator"] --> E["InvocationRegistry.register_invocation()"]
        E --> F["BaseInvocation.invoke_internal()"]
        F --> G["BaseInvocation.invoke(context: InvocationContext)"]
        G --> H["BaseInvocationOutput subclass"]
    end

    A --> D
    B --> F
    C --> H
```
Sources:
- [invokeai/app/invocations/baseinvocation.py:286-422]()
- [invokeai/app/invocations/baseinvocation.py:549-687]()

Key attributes of `BaseInvocation` include `id` (unique instance identifier), `is_intermediate` (controls output persistence), and `use_cache` [invokeai/app/invocations/baseinvocation.py:116-152](). Invocations access backend services exclusively via `InvocationContext` [invokeai/app/services/shared/invocation_context.py]() during `invoke(context)`.

Sources:
- [invokeai/app/invocations/baseinvocation.py:116-281]()
- [invokeai/app/services/shared/invocation_context.py]()

---

## Graph Construction & Topology Validation

A `Graph` consists of nodes (invocations) and directed `Edge` connections linking an output field to an input field [invokeai/app/services/shared/graph.py:36-136](). The graph validates structural integrity, cycle detection, and edge compatibility before execution [invokeai/app/services/shared/graph.py:385-446]().

### Graph Execution & Validation Flow

Diagram: Graph Validation and Execution Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Graph.validate_self()"] --> B["nx.is_directed_acyclic_graph()"]
        B --> C["are_connection_types_compatible()"]
        C --> D["Graph.nx_graph_flat()"]
        D --> E["GraphExecutionState.next()"]
        E --> F["ExecutionScheduler.pop_next()"]
    end
```
Sources:
- [invokeai/app/services/shared/graph.py:104-148]()
- [invokeai/app/services/shared/graph.py:385-446]()

`Graph.validate_self()` ensures that all referenced node fields exist, have compatible types (supporting int-to-float coercion, unions, and `Any`), and contain no circular dependencies [invokeai/app/services/shared/graph.py:385-446]().

Sources:
- [invokeai/app/services/shared/graph.py:104-148]()
- [invokeai/app/services/shared/graph.py:385-446]()

---

## Execution Scheduler & Plan Management

The execution engine uses `ExecutionScheduler` and `ExecutionPlan` (`invokeai/app/services/shared/execution_engine/scheduler.py`) to manage opaque node identifiers, prerequisites, frame-local activation dependencies, and deterministic node readiness [invokeai/app/services/shared/execution_engine/scheduler.py:1-116]().

### Scheduler Data Structures

Diagram: Scheduler Execution Plan Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ExecutionPlan"] -->|adds nodes| B["PlanNode"]
        B -->|tracks dependencies| C["ActivationDependency"]
        B -->|managed by| D["ExecutionScheduler"]
        D -->|returns next ID| E["ExecutionScheduler.pop_next()"]
        D -->|records completion| F["ExecutionScheduler.complete()"]
    end
```
Sources:
- [invokeai/app/services/shared/execution_engine/scheduler.py:31-116]()
- [invokeai/app/services/shared/execution_engine/scheduler.py:1-76]()

`ExecutionScheduler` handles fan-out/fan-in node routing, readiness predicates, and skips nodes whose prerequisites fail or are discarded [tests/app/services/shared/test_execution_engine_scheduler.py:39-136]().

Sources:
- [invokeai/app/services/shared/execution_engine/scheduler.py:1-116]()
- [tests/app/services/shared/test_execution_engine_scheduler.py:39-136]()

---

## If/Loop Runtime & Control Flow

Control flow nodes (`IfInvocation`, `ForInvocation`, `ForReturnInvocation`) manage branch selection and loop iteration using frame-scoped `ActivationGate` and `StreamBuffer` primitives (`invokeai/app/services/shared/execution_engine/primitives.py`) [invokeai/app/invocations/loops.py]().

### Control Flow Primitives

Diagram: Control Flow Runtime Structure
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["IfInvocation"] -->|registers gate| B["ActivationGate"]
        C["ForInvocation"] -->|collects stream| D["StreamBuffer"]
        B -->|resolves branch| E["ExecutionEngineRuntime"]
        D -->|buffers events| E
    end
```
Sources:
- [invokeai/app/services/shared/execution_engine/runtime.py:23-64]()
- [invokeai/app/services/shared/execution_engine/primitives.py:134-189]()

`ActivationGate` ensures immutable branch decisions per owner and frame, while `StreamBuffer` validates sequential stream appends and completion markers (`StreamEnd`) [tests/app/services/shared/test_execution_engine_primitives.py:40-121]().

Sources:
- [invokeai/app/services/shared/execution_engine/primitives.py:134-189]()
- [tests/app/services/shared/test_execution_engine_primitives.py:40-121]()

---

## Child Sessions & Workflow Calls

Nested workflows and sub-executions are managed via `ChildExecutionRecord`, `ChildCompletion`, and `CallSavedWorkflowInvocation` (`invokeai/app/services/shared/execution_engine/child.py`) [invokeai/app/services/shared/execution_engine/child.py:72-159]().

### Parent-Child Execution Linkage

Diagram: Child Session Execution Lifecycle
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["CallSavedWorkflowInvocation"] --> B["ChildExecutionRecord"]
        B --> C["ChildExecutionCapability"]
        C -->|tracks children| D["ChildDependencyUpdate"]
        D --> E["ChildCompletion"]
    end
```
Sources:
- [invokeai/app/services/shared/execution_engine/child.py:72-164]()
- [tests/app/services/shared/test_execution_engine_child.py:24-97]()

Child execution records enforce frame descent validation, ensuring child frames properly inherit or descend from authorized parent frames [invokeai/app/services/shared/execution_engine/child.py:92-101]().

Sources:
- [invokeai/app/services/shared/execution_engine/child.py:72-101]()
- [tests/app/services/shared/test_execution_engine_child.py:24-97]()

---

## Session Queue, Dequeue & Execution

The `SessionQueue` (`invokeai/app/services/session_queue/session_queue_default.py`) manages queue items, batch insertions, prioritization, and FIFO or round-robin multi-user dequeue modes [tests/app/services/session_queue/test_session_queue_dequeue.py:40-146]().

### Queue and Processor Architecture

Diagram: Session Queue and Invocation Runner
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SessionQueue.enqueue()"] --> B["session_queue table"]
        B --> C["SessionQueue.dequeue()"]
        C --> D["DefaultSessionProcessor"]
        D --> E["GraphExecutionState.next()"]
    end
```
Sources:
- [tests/app/services/session_queue/test_session_queue_dequeue.py:40-104]()
- [tests/app/services/session_queue/test_session_queue_reads.py:46-80]()

The queue validates batch data item lengths and types (`BatchZippedLengthError`, `BatchItemsTypeError`) prior to execution [invokeai/app/services/session_queue/session_queue_common.py:39-165]().

Sources:
- [invokeai/app/services/session_queue/session_queue_common.py:39-165]()
- [tests/app/services/session_queue/test_session_queue_dequeue.py:40-146]()

---

## Execution State Migration & Versioning

Persisted graph execution snapshots are managed through migration utilities (`invokeai/app/services/shared/execution_state_migration.py`) supporting version increments (`CURRENT_EXECUTION_STATE_VERSION`) [invokeai/app/services/shared/execution_state_migration.py:10-145]().

### State Migration Flow

Diagram: Execution State Serialization and Migration
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["GraphExecutionState"] --> B["dump_execution_state()"]
        B --> C["CURRENT_EXECUTION_STATE_VERSION"]
        C --> D["_append_runtime_fields()"]
        D --> E["load_execution_state()"]
    end
```
Sources:
- [invokeai/app/services/shared/execution_state_migration.py:10-145]()

Migration helpers compact terminal workflow call history effects, retain nullable token values, and raise `UnsupportedExecutionStateVersionError` for incompatible state snapshots [invokeai/app/services/shared/execution_state_migration.py:14-140]().

Sources:
- [invokeai/app/services/shared/execution_state_migration.py:14-140]()

---

# Page: REST API, Auth & Multi-User Isolation

# REST API, Auth & Multi-User Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx](docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx)
- [docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx](docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx)
- [docs/src/content/docs/development/Guides/creating-node-pack.mdx](docs/src/content/docs/development/Guides/creating-node-pack.mdx)
- [docs/src/content/docs/development/Guides/tests.mdx](docs/src/content/docs/development/Guides/tests.mdx)
- [invokeai/app/api/routers/_limits.py](invokeai/app/api/routers/_limits.py)
- [invokeai/app/api/routers/board_images.py](invokeai/app/api/routers/board_images.py)
- [invokeai/app/api/routers/boards.py](invokeai/app/api/routers/boards.py)
- [invokeai/app/api/routers/gallery.py](invokeai/app/api/routers/gallery.py)
- [invokeai/app/api/routers/image_map.py](invokeai/app/api/routers/image_map.py)
- [invokeai/app/api/routers/images.py](invokeai/app/api/routers/images.py)
- [invokeai/app/api/routers/videos.py](invokeai/app/api/routers/videos.py)
- [invokeai/app/api/trusted_routes.py](invokeai/app/api/trusted_routes.py)
- [invokeai/app/run_app.py](invokeai/app/run_app.py)
- [invokeai/app/services/board_access/board_access_common.py](invokeai/app/services/board_access/board_access_common.py)
- [invokeai/app/services/gallery/gallery_base.py](invokeai/app/services/gallery/gallery_base.py)
- [invokeai/app/services/gallery/gallery_common.py](invokeai/app/services/gallery/gallery_common.py)
- [invokeai/backend/AGENTS.md](invokeai/backend/AGENTS.md)
- [invokeai/backend/quantization/gguf/loaders.py](invokeai/backend/quantization/gguf/loaders.py)
- [tests/app/api/test_trusted_route_guard.py](tests/app/api/test_trusted_route_guard.py)
- [tests/app/invocations/test_wan_ideal_dimensions.py](tests/app/invocations/test_wan_ideal_dimensions.py)
- [tests/app/invocations/test_wan_ti2v_ideal_dimensions.py](tests/app/invocations/test_wan_ti2v_ideal_dimensions.py)
- [tests/app/routers/test_image_map.py](tests/app/routers/test_image_map.py)
- [tests/app/services/auth/test_data_isolation.py](tests/app/services/auth/test_data_isolation.py)
- [tests/app/services/auth/test_password_utils.py](tests/app/services/auth/test_password_utils.py)
- [tests/app/services/auth/test_security.py](tests/app/services/auth/test_security.py)
- [tests/app/services/auth/test_token_service.py](tests/app/services/auth/test_token_service.py)

</details>



This section details the FastAPI backend REST API architecture, authentication and token validation services, trusted route guards protecting against custom node hijacking, rate limits, and per-user data isolation mechanisms.

---

## 1. API Routers & Endpoints

The InvokeAI backend exposes a REST API via FastAPI routers grouped under `/v1/`. Key routers include `images_router` (`[invokeai/app/api/routers/images.py:59-60]()`), `image_map_router` (`[invokeai/app/api/routers/image_map.py:51-51]()`), along with boards, gallery, videos, and model management routers.

- **Images Router (`/v1/images`)**: Manages image uploads (`[invokeai/app/api/routers/images.py:89-98]()`), metadata extraction (`[invokeai/app/api/routers/images.py:153-160]()`), resizing validation (`[invokeai/app/api/routers/images.py:76-86]()`), and asset retrieval. Image caching headers dynamically adjust based on the multi-user configuration flag (`[invokeai/app/api/routers/images.py:70-74]()`):
  ```python
  def _get_image_cache_control() -> str:
      if ApiDependencies.invoker.services.configuration.multiuser:
          return "private, no-store"
      return f"max-age={IMAGE_MAX_AGE}"
  ```
- **Image Map Router (`/v1/image_map`)**: Exposes 2D semantic UMAP projections, DBSCAN cluster diagnostics, vocab build states, and projection refresh endpoints using response models like `ImageMapPointsResponse` and `ImageMapStatusResponse` (`[invokeai/app/api/routers/image_map.py:68-127]()`).

```mermaid
graph TD
    Client["Client Request"] --> FastAPIApp["FastAPI App (/v1)"]
    FastAPIApp --> ImagesRouter["images_router (/v1/images)"]
    FastAPIApp --> ImageMapRouter["image_map_router (/v1/image_map)"]
    FastAPIApp --> BoardsRouter["boards_router (/v1/boards)"]
    FastAPIApp --> GalleryRouter["gallery_router (/v1/gallery)"]
    
    ImagesRouter --> ImageFiles["ImageFiles & Records"]
    ImageMapRouter --> ImageIndexService["ImageIndexServiceBase"]
    
    ImagesRouter --> CacheCheck{"config.multiuser?"}
    CacheCheck -- "True" --> PrivateCache["private, no-store"]
    CacheCheck -- "False" --> PublicCache["max-age=31536000"]
    
    style Client fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FastAPIApp fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: [invokeai/app/api/routers/images.py:59-74](), [invokeai/app/api/routers/image_map.py:51-127]()*

---

## 2. Trusted Route Guards & Security

Custom node packs run in-process and can inspect or mutate live FastAPI router lists and mounted applications during initialization (`[docs/src/content/docs/development/Guides/creating-node-pack.mdx:76-82]()`). To prevent custom nodes from hijacking core routes, overriding static file mounts, or injecting malicious OpenAPI endpoints, InvokeAI employs a **Trusted Route Guard** pattern (`[invokeai/app/api/trusted_routes.py]()`, tested in `[tests/app/api/test_trusted_route_guard.py:108-125]()`).

- **Route Snapshot**: Core routes and frontend static mounts are captured before any custom node loader executes (`[tests/app/api/test_trusted_route_guard.py:70-75]()`).
- **`TrustedRouteGuard`**: An ASGI middleware wrapper that strictly intercepts requests, comparing path matches against the trusted route table and rejecting unauthenticated or late-injected route modifications with `404 Not Found` (`[tests/app/api/test_trusted_route_guard.py:108-120]()`).

```mermaid
graph TD
    Startup["Application Startup"] --> Snapshot["snapshot_core_routes(app)"]
    Snapshot --> LoadCustomNodes["Load Custom Node Packs"]
    LoadCustomNodes --> PotentialHijack["Potential Late Route Insertion / Mount Mutation"]
    PotentialHijack --> GuardRequest["TrustedRouteGuard.__call__(scope, receive, send)"]
    GuardRequest --> MatchTrusted{"Matches Trusted Snapshot?"}
    MatchTrusted -- "Yes" --> DispatchCore["Dispatch to Core Handler"]
    MatchTrusted -- "No" --> Reject["Return 404 Not Found"]
    
    style Startup fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GuardRequest fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: [invokeai/app/api/trusted_routes.py](), [tests/app/api/test_trusted_route_guard.py:108-125]()*

---

## 3. Authentication, Token & Password Services

InvokeAI supports both single-user and multi-user environments. Authentication relies on JWT (JSON Web Tokens) and secure password hashing services.

- **Token Service**: Encodes and verifies access tokens containing user claims (`TokenData` with `user_id`, `email`, and `is_admin`) via `create_access_token` and `verify_token` (`[tests/app/services/auth/test_token_service.py:8-9]()`).
- **Dependencies**: FastAPI dependency injectors (`CurrentUserOrDefault`, `AdminUserOrDefault`, `CurrentMediaUserOrDefault`) resolve current user contexts from incoming request credentials (`[invokeai/app/api/auth_dependencies.py]`, referenced in `[invokeai/app/api/routers/images.py:14]()`, `[invokeai/app/api/routers/image_map.py:14]()`).

```mermaid
graph TD
    ClientAuth["Client Credentials / Password"] --> TokenService["create_access_token(TokenData)"]
    TokenService --> JWTToken["JWT Access Token"]
    JWTToken --> RequestHeader["HTTP Authorization Header"]
    RequestHeader --> FastAPIEndpoint["FastAPI Route Endpoint"]
    FastAPIEndpoint --> AuthDep["CurrentUserOrDefault / AdminUserOrDefault"]
    AuthDep --> VerifyToken["verify_token(token_str)"]
    VerifyToken --> ValidUser["TokenData (user_id, is_admin)"]
    
    style ClientAuth fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VerifyToken fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: [tests/app/services/auth/test_token_service.py:8-38](), [invokeai/app/api/auth_dependencies.py]()*, [invokeai/app/api/routers/images.py:14-100]()

---

## 4. Per-User Data Isolation & Access Control

When multiuser isolation is active, gallery assets, boards, image embeddings, and invocation outputs are strictly segregated by user ownership and board access permissions.

- **Access Assertion Helpers**: Routers delegate access control checks to centralized assertion functions in `[invokeai/app/api/routers/_access.py]()` (e.g., `assert_board_read_access`, `assert_board_write_access`, `assert_image_read_access`, `assert_image_action`) (`[invokeai/app/api/routers/image_map.py:16-20]`, `[invokeai/app/api/routers/images.py:17-33]()`).
- **Image Index Scoping**: `ImageIndexServiceBase` implementations filter accessible embeddings per user ID (`[tests/app/routers/test_image_map.py:116-122]()`), preventing unauthorized cross-user semantic searches or cluster projections.

```mermaid
graph TD
    IncomingReq["API Request with User Context"] --> RouterHandler["Router Endpoint (e.g. upload_image / image_map)"]
    RouterHandler --> AccessCheck["_assert_board_write_access / assert_project_owned"]
    AccessCheck --> MultiuserCheck{"Multiuser Enabled?"}
    MultiuserCheck -- "Yes" --> FilterUser["Query DB Filtered by user_id"]
    MultiuserCheck -- "False" --> GlobalAccess["Access Global / Default Scope"]
    FilterUser --> StorageLayer["ImageRecordStorage / ImageIndexRecords"]
    GlobalAccess --> StorageLayer
    
    style IncomingReq fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AccessCheck fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: [invokeai/app/api/routers/_access.py](), [invokeai/app/api/routers/images.py:130-131](), [tests/app/routers/test_image_map.py:116-122]()*

---

## 5. Rate Limits & Payload Protection

To protect the server from resource exhaustion and hostile payloads, boundaries and batch limits are enforced across endpoints:

- **Batch Limits**: Defined in `[invokeai/app/api/routers/_limits.py]()`, constants such as `MAX_IMAGE_BATCH_SIZE` and `MAX_COPY_BATCH_SIZE` restrict bulk image operations and batch copying sizes (`[invokeai/app/api/routers/images.py:34-34]()`).
- **Payload Validation**: Filenames and UUID-derived identifiers are bounded in length (e.g., `ImageName = Annotated[str, StringConstraints(max_length=255)]`) to prevent excessive SQL parameter injection overhead (`[invokeai/app/api/routers/images.py:65-68]()`). Dimension validation models like `ResizeToDimensions` enforce strict upper bounds (e.g., `MAX_SIZE = 4096 * 4096`) to prevent memory overflow during image transformations (`[invokeai/app/api/routers/images.py:76-86]()`).

```mermaid
graph TD
    Payload["Incoming Request Payload / Batch"] --> ValidationLayer["Pydantic Validators & StringConstraints"]
    ValidationLayer --> CheckSize{"Width * Height <= MAX_SIZE?"}
    CheckSize -- "No" --> Raise400["HTTP 400 / 422 Payload Error"]
    CheckSize -- "Yes" --> CheckBatch{"Batch Count <= MAX_IMAGE_BATCH_SIZE?"}
    CheckBatch -- "No" --> RaiseLimit["Reject Batch Operation"]
    CheckBatch -- "Yes" --> ProcessEndpoint["Proceed to Service Layer"]
    
    style Payload fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ValidationLayer fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: [invokeai/app/api/routers/_limits.py](), [invokeai/app/api/routers/images.py:34-86]()*

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx](docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx)
- [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx](docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx)
- [invokeai/backend/model_manager/configs/main.py](invokeai/backend/model_manager/configs/main.py)
- [invokeai/backend/model_manager/load/model_loaders/moss_image.py](invokeai/backend/model_manager/load/model_loaders/moss_image.py)
- [invokeai/backend/moss_image/working_memory.py](invokeai/backend/moss_image/working_memory.py)
- [invokeai/frontend/api/openapi.json](invokeai/frontend/api/openapi.json)
- [invokeai/frontend/api/schema.ts](invokeai/frontend/api/schema.ts)
- [tests/backend/model_manager/configs/test_moss_image_identification.py](tests/backend/model_manager/configs/test_moss_image_identification.py)
- [tests/backend/model_manager/load/test_moss_image_loader.py](tests/backend/model_manager/load/test_moss_image_loader.py)
- [tests/backend/moss_image/test_working_memory.py](tests/backend/moss_image/test_working_memory.py)

</details>



## Purpose and Scope

The Model Management system in InvokeAI handles the complete lifecycle of machine learning models, from discovery and installation to configuration, quantization handling, patching, and runtime loading. This system manages main diffusion models, video generators, LoRAs, ControlNets, VAEs, text encoders, and auxiliary support models across diverse base architectures.

This page serves as a high-level overview of the model management subsystem. For detailed technical specifications, refer to the child pages:
- [Model Configuration & Identification](#4.1) — ModelConfigFactory, config classes per architecture/format, probe independence rules, ModelOnDisk header parsing, and starter model catalogs.
- [Model Loading, Cache & Working Memory](#4.2) — ModelLoaderRegistry dispatch, model cache and RAM/VRAM management, torch module autocast, and the working_memory estimation/calibration framework.
- [Quantization Formats](#4.3) — GGUF, scaled FP8/MXFP8, NVFP4, int8_convrot, NF4 and SDNQ handling: extraction, dequantization, custom Linear modules, and FP8 storage/compute options.
- [LoRA & Patch System](#4.4) — LoRA config probes, format conversions (Kohya, OneTrainer, LyCORIS, PEFT, OMI), layer patcher, DoRA, and architecture-specific LoRA constants.
- [Model Management UI](#4.5) — Frontend models feature: ModelSelect, model detail panes, default settings, CPU-only setting, install/scan views.

Sources: [invokeai/app/api/routers/model_manager.py:47](), [invokeai/app/services/model_install/model_install_default.py:66]()

---

## Architecture & Services Overview

The backend model management subsystem relies on a decoupled service architecture communicating via REST endpoints [invokeai/app/api/routers/model_manager.py:47](), persistent SQLite metadata storage [invokeai/app/services/model_records/model_records_sql.py:68](), and asynchronous installation queues [invokeai/app/services/model_install/model_install_default.py:66](). 

The following diagram bridges natural language concepts to the precise Python classes and API routes implementing them:

```mermaid
graph TB
    subgraph "API_Layer_Space"
        API["ModelManagerRouter\n(invokeai/app/api/routers/model_manager.py)"]
        INSTALL_ROUTE["install_model\n(POST /v2/models/install)"]
        RECORD_ROUTE["list_model_records\n(GET /v2/models/)"]
    end

    subgraph "Core_Service_Space"
        INSTALL_SVC["ModelInstallService\n(ModelInstallServiceDefault)"]
        RECORD_SVC["ModelRecordServiceSQL\n(ModelRecordServiceSQL)"]
        DOWNLOAD_SVC["DownloadQueueService\n(DownloadQueueService)"]
        LOADER_REG["ModelLoaderRegistry\n(ModelLoaderRegistry)"]
    end

    subgraph "Config_and_Disk_Space"
        CONFIG_FACTORY["ModelConfigFactory\n(ModelConfigFactory)"]
        MODEL_ON_DISK["ModelOnDisk\n(ModelOnDisk)"]
    end

    API --> INSTALL_ROUTE
    API --> RECORD_ROUTE
    INSTALL_ROUTE --> INSTALL_SVC
    RECORD_ROUTE --> RECORD_SVC
    INSTALL_SVC --> DOWNLOAD_SVC
    INSTALL_SVC --> RECORD_SVC
    INSTALL_SVC --> CONFIG_FACTORY
    CONFIG_FACTORY --> MODEL_ON_DISK
    LOADER_REG --> MODEL_ON_DISK

    style API fill:#f9f9f9
    style INSTALL_SVC fill:#f9f9f9
    style CONFIG_FACTORY fill:#f9f9f9
```

Sources: [invokeai/app/api/routers/model_manager.py:47-709](), [invokeai/app/services/model_install/model_install_default.py:66-238](), [invokeai/app/services/model_records/model_records_sql.py:68-120]()

---

## 4.1 Model Configuration & Identification

Model configuration classes inherit from base definitions such as `Config_Base` [invokeai/backend/model_manager/configs/base.py:25]() and `Main_Config_Base` [invokeai/backend/model_manager/configs/main.py:101](). The `ModelConfigFactory` inspects files on disk using `ModelOnDisk` header parsing to determine architecture, format, and submodel requirements without requiring full weight instantiation.

For complete details on config classes per architecture, probe independence rules, and starter model catalogs, see [Model Configuration & Identification](#4.1).

Sources: [invokeai/backend/model_manager/configs/main.py:101-112](), [invokeai/backend/model_manager/model_on_disk.py:1]()

---

## 4.2 Model Loading, Cache & Working Memory

The loading subsystem utilizes `ModelLoaderRegistry` to dispatch model requests to specialized loaders (e.g., Diffusers, Checkpoint, GGUF loaders). Loaded models are managed by a centralized RAM/VRAM cache with working memory estimation and calibration frameworks (such as `estimate_moss_image_denoise_working_memory`) [invokeai/backend/moss_image/working_memory.py:82]() that calculate active tensor memory footprints prior to execution.

For details on loader dispatch, caching strategies, torch module autocast, and working memory calibration, see [Model Loading, Cache & Working Memory](#4.2).

Sources: [invokeai/backend/model_manager/load/model_loader_registry.py:1](), [invokeai/backend/moss_image/working_memory.py:82-117]()

---

## 4.3 Quantization Formats

InvokeAI supports an extensive array of model quantization and low-bit formats, including GGUF [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:67](), scaled FP8/MXFP8, NVFP4, int8_convrot [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:55](), NF4, and SDNQ tensors (`SDNQTensor`) [invokeai/backend/model_manager/configs/main.py:97](). These formats allow high-parameter models to operate within consumer GPU VRAM constraints via custom Linear dequantization layers.

For format support matrices, dequantization mechanisms, and FP8 storage/compute options, see [Quantization Formats](#4.3).

Sources: [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:33-75](), [invokeai/backend/model_manager/configs/main.py:90-98]()

---

## 4.4 LoRA & Patch System

The LoRA and patching infrastructure handles concept adapters across formats such as Kohya, OneTrainer, LyCORIS, PEFT, and OMI. The layer patcher dynamically applies weight adjustments and manages DoRA decompositions and architecture-specific constants.

For configuration probes, conversion utilities, and sidecar working memory calculations, see [LoRA & Patch System](#4.4).

Sources: [invokeai/backend/patches/model_patch_raw.py:1](), [invokeai/backend/model_manager/configs/lora.py:1]()

---

## 4.5 Model Management UI

The frontend models feature provides the user interface for managing installed libraries, browsing starter model catalogs, configuring default settings, adjusting CPU-only execution flags, and triggering folder scans or installations.

For details on frontend components (`ModelSelect`, install queues, scan views, and detail panes), see [Model Management UI](#4.5).

Sources: [docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx:55-91]()

---

# Page: Model Configuration & Identification

# Model Configuration & Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx](docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/krea-2.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/krea-2.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx)
- [docs/src/content/docs/Users Guide/04.Image Generation/generate-panel.mdx](docs/src/content/docs/Users Guide/04.Image Generation/generate-panel.mdx)
- [invokeai/backend/model_manager/configs/factory.py](invokeai/backend/model_manager/configs/factory.py)
- [invokeai/backend/model_manager/configs/main.py](invokeai/backend/model_manager/configs/main.py)
- [invokeai/backend/model_manager/configs/qwen3_vl_encoder.py](invokeai/backend/model_manager/configs/qwen3_vl_encoder.py)
- [invokeai/backend/model_manager/load/model_loaders/moss_image.py](invokeai/backend/model_manager/load/model_loaders/moss_image.py)
- [invokeai/backend/model_manager/starter_models/__init__.py](invokeai/backend/model_manager/starter_models/__init__.py)
- [invokeai/backend/model_manager/starter_models/anima.py](invokeai/backend/model_manager/starter_models/anima.py)
- [invokeai/backend/model_manager/starter_models/flux.py](invokeai/backend/model_manager/starter_models/flux.py)
- [invokeai/backend/model_manager/starter_models/krea_2.py](invokeai/backend/model_manager/starter_models/krea_2.py)
- [invokeai/backend/model_manager/starter_models/moss_image.py](invokeai/backend/model_manager/starter_models/moss_image.py)
- [invokeai/backend/moss_image/working_memory.py](invokeai/backend/moss_image/working_memory.py)
- [invokeai/frontend/api/openapi.json](invokeai/frontend/api/openapi.json)
- [invokeai/frontend/api/schema.ts](invokeai/frontend/api/schema.ts)
- [tests/backend/model_manager/configs/test_gguf_file_refusal.py](tests/backend/model_manager/configs/test_gguf_file_refusal.py)
- [tests/backend/model_manager/configs/test_moss_image_identification.py](tests/backend/model_manager/configs/test_moss_image_identification.py)
- [tests/backend/model_manager/configs/test_qwen3_vl_gguf_config.py](tests/backend/model_manager/configs/test_qwen3_vl_gguf_config.py)
- [tests/backend/model_manager/load/test_moss_image_loader.py](tests/backend/model_manager/load/test_moss_image_loader.py)
- [tests/backend/model_manager/test_starter_models.py](tests/backend/model_manager/test_starter_models.py)
- [tests/backend/moss_image/test_working_memory.py](tests/backend/moss_image/test_working_memory.py)

</details>



## Purpose & Scope

This page covers the model configuration and identification architecture in InvokeAI. It explains how raw model files or directories on disk are wrapped by `ModelOnDisk`, how their headers are parsed without executing or fully loading weights (probe independence), how type-safe configuration classes are organized per architecture and format, how `ModelConfigFactory` handles classification dispatch, and how curated starter model catalogs are defined.

For runtime model loading, caching, and VRAM management, see [Model Loading, Cache & Working Memory](#4.2).

```mermaid
graph TD
    sub5["User / Model Manager"] -->|Input Path| mod["ModelOnDisk\n[invokeai/backend/model_manager/model_on_disk.py]()"]
    mod -->|Header Parsing & Tensors| factory["ModelConfigFactory\n[invokeai/backend/model_manager/configs/factory.py]()"]
    factory -->|Classifies & Dispatches| configs["Architecture & Format Configs\n[invokeai/backend/model_manager/configs/main.py]()"]
    configs -->|Persisted Entry| catalog["Starter Models Catalog\n[invokeai/backend/model_manager/starter_models/__init__.py]()"]
```

Sources: [invokeai/backend/model_manager/configs/factory.py:1-180](), [invokeai/backend/model_manager/configs/main.py:1-112](), [invokeai/backend/model_manager/starter_models/__init__.py:1-10]()

---

## `ModelOnDisk` Header Parsing & Probe Independence

The identification pipeline relies on inspecting file headers, directory structures, and tensor keys without deserializing full weight tensors into memory. This is handled via `ModelOnDisk` wrappers [invokeai/backend/model_manager/configs/factory.py:38-40]().

### Probe Independence Rules
To ensure model identification is robust and fast:
1. **Header-Only Inspection**: Safetensors headers and GGUF metadata dictionaries are read directly (e.g., via `safetensors.safe_open` or `gguf.GGUFReader`) [tests/backend/model_manager/configs/test_moss_image_identification.py:83-96]().
2. **No Data Deserialization**: Binary tensor payloads are ignored or treated as zero-length/header-only mock structures (`write_header_only_safetensors`) [tests/backend/model_manager/configs/test_moss_image_identification.py:3-6]().
3. **Key Pattern Matching**: Identification functions evaluate tensor key prefixes, shapes, dtypes, and custom quantization markers (`_has_main_keys`, `_has_ggml_tensors`) without instantiating PyTorch modules [invokeai/backend/model_manager/configs/main.py:113-164]().

```mermaid
graph LR
    disk["Model File on Disk (.safetensors / .gguf)"] -->|SafeOpen / GGUFReader| header["ModelOnDisk Header Parser"]
    header -->|Extracts Tensor Keys & Shapes| match["Key Pattern Matching Functions\n(_has_main_keys, _has_ggml_tensors)"]
    match -->|Returns Config Match| factory["ModelConfigFactory"]
```

Sources: [invokeai/backend/model_manager/configs/main.py:113-164](), [tests/backend/model_manager/configs/test_moss_image_identification.py:3-96]()

---

## Architecture & Format Configuration Classes

Model configurations are structured using Pydantic base classes (`Config_Base`, `Main_Config_Base`) that map specific model architectures (e.g., Stable Diffusion, FLUX, MOSS-Image, Z-Image, Wan) across different storage formats (Checkpoint, Diffusers, GGUFQuantized, SDNQ) [invokeai/backend/model_manager/configs/main.py:101-112]().

### Configuration Class Hierarchy

```mermaid
graph TD
    cb["Config_Base\n[invokeai/backend/model_manager/configs/base.py]()"] --> mcb["Main_Config_Base\n[invokeai/backend/model_manager/configs/main.py]()"]
    cb --> lcb["LoRAConfigBase\n[invokeai/backend/model_manager/configs/lora.py]()"]
    cb --> vcb["VAE_Checkpoint_Base"]
    
    mcb --> c_moss["Main_Checkpoint_MossImage_Config\n[invokeai/backend/model_manager/configs/main.py]()"]
    mcb --> d_moss["Main_Diffusers_MossImage_Config\n[invokeai/backend/model_manager/configs/main.py]()"]
    mcb --> g_moss["Main_GGUF_MossImage_Config\n[invokeai/backend/model_manager/configs/main.py]()"]
    
    mcb --> c_flux["Main_Checkpoint_FLUX_Config\n[invokeai/backend/model_manager/configs/factory.py]()"]
    mcb --> d_flux["Main_Diffusers_FLUX_Config\n[invokeai/backend/model_manager/configs/factory.py]()"]
    mcb --> s_flux["Main_SDNQ_FLUX_Config\n[invokeai/backend/model_manager/configs/factory.py]()"]
```

Each configuration class encodes architecture-specific hyperparameters (such as dimension, attention heads, number of layers, text encoder dimensions) derived directly from model header tensors [invokeai/backend/model_manager/load/model_loaders/moss_image.py:99-128]().

Sources: [invokeai/backend/model_manager/configs/main.py:101-112](), [invokeai/backend/model_manager/configs/factory.py:98-157](), [invokeai/backend/model_manager/load/model_loaders/moss_image.py:99-128]()

---

## `ModelConfigFactory` & Classification Dispatch

`ModelConfigFactory` orchestrates the conversion of a path on disk into a validated configuration object [invokeai/backend/model_manager/configs/factory.py:1-40]().

### Classification Workflow

```mermaid
graph TD
    path["Path on Disk / ModelOnDisk"] --> factory["ModelConfigFactory.from_model_on_disk()\n[invokeai/backend/model_manager/configs/factory.py]()"]
    factory --> scan["Scan Registered Config Subclasses"]
    scan --> fast["Evaluate matches() [Fast Match]"]
    fast --> parse["Evaluate parse() [Detailed Header Parse]"]
    parse --> discrim["Pydantic Discriminated Union TypeAdapter\n[invokeai/backend/model_manager/configs/factory.py]()"]
    discrim --> result["Validated Config Instance\n(e.g., Main_Checkpoint_MossImage_Config)"]
```

The factory tests candidate configuration classes sequentially, validating tensor key signatures (e.g., `_has_z_image_keys`, `_has_main_keys`) and raising `NotAMatchError` or `InvalidMatchError` when payloads do not conform to expected architecture contracts [invokeai/backend/model_manager/configs/main.py:166-180](), [tests/backend/model_manager/configs/test_moss_image_identification.py:38-40]().

Sources: [invokeai/backend/model_manager/configs/factory.py:1-55](), [invokeai/backend/model_manager/configs/main.py:166-180](), [tests/backend/model_manager/configs/test_moss_image_identification.py:38-40]()

---

## Starter Model Catalogs

The starter model catalogs define curated collections of pre-configured models available for installation through the Model Manager UI [invokeai/backend/model_manager/starter_models/__init__.py:1-10]().

- **Catalog Sequence**: `STARTER_MODELS` and per-family modules (e.g., `anima.py`, `flux.py`, `moss_image.py`, `krea_2.py`) maintain a deliberate ordering for UI presentation [invokeai/backend/model_manager/starter_models/__init__.py:1-10]().
- **Format Support**: Catalogs define entries across Diffusers folders, single-file safetensors, GGUF quants (Q4_K_M, Q8_0), int8 convrot builds, and quantized weight variants [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:33-75]().

```mermaid
graph LR
    ui["Model Manager UI Install Dialog"] --> cat["STARTER_MODELS Catalog\n[invokeai/backend/model_manager/starter_models/__init__.py]()"]
    cat --> fam_moss["MOSS-Image Starters\n(Base, SFT, GGUF, int8)"]
    cat --> fam_flux["FLUX Starters\n(Dev, Schnell, FP8, SDNQ)"]
    cat --> fam_anima["Anima Starters\n(3.8B, LLLite adapters)"]
```

Sources: [invokeai/backend/model_manager/starter_models/__init__.py:1-85](), [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:33-75]()

---

# Page: Model Loading, Cache & Working Memory

# Model Loading, Cache & Working Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image-2-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image-2-1.mdx)
- [docs/src/content/docs/contributing/new-model-integration.mdx](docs/src/content/docs/contributing/new-model-integration.mdx)
- [docs/src/content/docs/development/Architecture/model-manager.mdx](docs/src/content/docs/development/Architecture/model-manager.mdx)
- [docs/src/content/docs/troubleshooting/faq.mdx](docs/src/content/docs/troubleshooting/faq.mdx)
- [invokeai/app/api/routers/model_manager.py](invokeai/app/api/routers/model_manager.py)
- [invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py](invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py)
- [invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py](invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py)
- [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py](invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py)
- [invokeai/app/services/session_processor/session_processor_default.py](invokeai/app/services/session_processor/session_processor_default.py)
- [invokeai/backend/model_manager/load/model_cache/model_cache.py](invokeai/backend/model_manager/load/model_cache/model_cache.py)
- [invokeai/backend/qwen_image_2_1/vae.py](invokeai/backend/qwen_image_2_1/vae.py)
- [invokeai/backend/util/devices.py](invokeai/backend/util/devices.py)
- [invokeai/backend/working_memory/bounds.py](invokeai/backend/working_memory/bounds.py)
- [invokeai/backend/working_memory/data/qwen_image_2_1_vae.json](invokeai/backend/working_memory/data/qwen_image_2_1_vae.json)
- [invokeai/backend/working_memory/fit.py](invokeai/backend/working_memory/fit.py)
- [invokeai/backend/working_memory/probe.py](invokeai/backend/working_memory/probe.py)
- [invokeai/backend/working_memory/spec.py](invokeai/backend/working_memory/spec.py)
- [invokeai/frontend/webv2/src/features/models/core/types.ts](invokeai/frontend/webv2/src/features/models/core/types.ts)
- [scripts/calibrate_qwen_image_2_1_vae_working_memory.py](scripts/calibrate_qwen_image_2_1_vae_working_memory.py)
- [tests/app/invocations/test_qwen_image_2_1_nodes.py](tests/app/invocations/test_qwen_image_2_1_nodes.py)
- [tests/app/invocations/test_vae_working_memory_backend.py](tests/app/invocations/test_vae_working_memory_backend.py)
- [tests/app/routers/test_model_manager.py](tests/app/routers/test_model_manager.py)
- [tests/test_calibrate_qwen_image_2_1_vae_working_memory.py](tests/test_calibrate_qwen_image_2_1_vae_working_memory.py)

</details>



This document details the model loading dispatch mechanisms, RAM/VRAM management via the model cache, torch precision autocasting, and the working memory estimation and calibration framework in InvokeAI.

---

## 1. ModelLoaderRegistry & Loader Dispatch

When an installed model is requested for execution, the model manager uses a registry pattern to resolve the appropriate loader for the target architecture and format. The `ModelLoaderRegistry` inspects the model configuration (`AnyModelConfig`) and dispatches to specialized loader classes (such as Diffusers, GGUF, or single-file transformers).

```mermaid
flowchart TD
    subgraph "Dispatch Space"
        ModelConfig["AnyModelConfig"] --> Registry["ModelLoaderRegistry"]
        Registry --> Match{"Check Format & Base"}
    end

    subgraph "Loader Implementations"
        Match -->|Diffusers| DiffusersLoader["DiffusersModelLoader"]
        Match -->|GGUF| GGUFLoader["GGUFModelLoader"]
        Match -->|Checkpoint| MainLoader["MainModelLoader"]
    end

    subgraph "Execution Target"
        DiffusersLoader --> LoadedModel["Loaded Model Instance"]
        GGUFLoader --> LoadedModel
        MainLoader --> LoadedModel
    end
```

*Diagram: ModelLoaderRegistry Dispatch Flow*

Sources:
- [development/Architecture/model-manager.mdx:18-32]()

---

## 2. Model Cache & RAM/VRAM Management

The `ModelCache` class manages the lifecycle of models loaded into system RAM and GPU VRAM. It implements an eviction policy based on working memory estimates and hardware limits, ensuring that models are moved between CPU and GPU dynamically without exceeding available VRAM.

```mermaid
classDiagram
    class ModelCache {
        +max_vram_gb: float
        +max_ram_gb: float
        +cache: OrderedDict
        +get(identifier)
        +store(identifier, model)
        +_working_mem_reserve(estimate)
        +evict_to_fit(required_bytes)
    }

    class ModelLoadServiceBase {
        +load(identifier)
        +app_config: InvokeAIAppConfig
    }

    class WorkingMemoryEstimate {
        +estimator: str
        +reservation_bytes: int
        +terms: Tuple
    }

    ModelLoadServiceBase --> ModelCache : "queries"
    ModelCache --> WorkingMemoryEstimate : "evaluates budget"
```

*Diagram: ModelCache Architecture and Memory Budgeting*

The cache enforces a device working memory floor (`WORKING_MEMORY_FLOOR`) derived from configuration settings to prevent out-of-memory errors during heavy inference tasks.

Sources:
- [invokeai/backend/working_memory/bounds.py:33-40]()
- [development/Architecture/model-manager.mdx:18-32]()

---

## 3. Torch Module Autocast & Precision

Device selection and precision handling are coordinated by `TorchDevice` and torch module execution wrappers. InvokeAI supports bfloat16, float16, and float32 execution paths, automatically adapting to hardware capabilities (CUDA, ROCm, XPU, CPU).

```mermaid
flowchart LR
    subgraph "Device & Precision Selection"
        TorchDevice["TorchDevice"] --> ChooseDevice["choose_torch_device()"]
        TorchDevice --> ChooseDtype["choose_bfloat16_safe_dtype()"]
    end

    subgraph "Execution Wrapper"
        ChooseDtype --> Autocast["torch.autocast()"]
        Autocast --> Inference["Model Forward / VAE Encode-Decode"]
    end
```

*Diagram: TorchDevice Precision and Autocast Flow*

Sources:
- [tests/app/invocations/test_qwen_image_2_1_nodes.py:166-171]()

---

## 4. Working Memory Estimation & Calibration Framework

InvokeAI includes a robust working memory estimation and calibration framework. Estimators are defined via `EstimatorSpec` instances that map operation features (such as image resolution, tile size, and data type) to fitted linear models or convolution lines.

```mermaid
classDiagram
    class EstimatorSpec {
        +id: str
        +version: int
        +coefficients: frozenset
        +platform_keys: tuple
        +estimate(features, device)
        +evaluate(features, coefficients)
    }

    class WorkingMemoryEstimate {
        +estimator: str
        +version: int
        +features: dict
        +terms: tuple
        +source: str
    }

    class FreshWindow {
        +reserved: int
        +allocated: int
    }

    EstimatorSpec --> WorkingMemoryEstimate : "produces"
    FreshWindow --> EstimatorSpec : "calibrates via fit.py"
```

*Diagram: Working Memory Estimation and Specification Structure*

### Calibration and Fitting
Measured points from isolated fresh processes (`scripts/calibrate_qwen_image_2_1_vae_working_memory.py`) populate coefficient files (e.g., `invokeai/backend/working_memory/data/qwen_image_2_1_vae.json`). The fitting module (`invokeai/backend/working_memory/fit.py`) computes upper envelopes and ensures that runtime estimates respect bounds (`invokeai/backend/working_memory/bounds.py`).

Sources:
- [invokeai/backend/working_memory/spec.py:35-100]()
- [invokeai/backend/working_memory/fit.py:1-28]()
- [invokeai/backend/working_memory/bounds.py:1-16]()
- [scripts/calibrate_qwen_image_2_1_vae_working_memory.py:1-17]()

---

# Page: Quantization Formats

# Quantization Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx](docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx)
- [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx](docs/src/content/docs/configuration/Optimization/fp8-storage.mdx)
- [invokeai/backend/quantization/fp8_scaled.py](invokeai/backend/quantization/fp8_scaled.py)
- [invokeai/backend/util/sage_attention.py](invokeai/backend/util/sage_attention.py)
- [tests/backend/model_manager/load/test_int8_through_the_fp8_fold.py](tests/backend/model_manager/load/test_int8_through_the_fp8_fold.py)
- [tests/backend/model_manager/load/test_qwen3_encoder_scaled_fp8.py](tests/backend/model_manager/load/test_qwen3_encoder_scaled_fp8.py)
- [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py](tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py)
- [tests/backend/quantization/test_fp8_scaled.py](tests/backend/quantization/test_fp8_scaled.py)
- [tests/backend/util/test_sage_attention.py](tests/backend/util/test_sage_attention.py)

</details>



This page details the implementation, data flow, extraction, dequantization, custom linear modules, and storage/compute options for quantized model formats supported in InvokeAI. This includes **GGUF**, scaled **FP8** and **MXFP8**, **NVFP4**, **int8_convrot**, **NF4**, and **SDNQ** handling.

---

## 1. Quantized Format Catalog & Overview

InvokeAI supports multiple quantized weight distributions to reduce disk footprint and VRAM consumption. The system detects formats based on tensor layouts and safetensors metadata headers during model loading.

| Format | Description & Characteristics | Supported Architectures & Components |
| :--- | :--- | :--- |
| **GGUF** (`.gguf`) | Llama.cpp quantizations (`Q4_K`, `Q8_0`, etc.) where weights remain packed in memory and are unpacked layer-by-layer dynamically. | SD3, FLUX.1/2/3, Z-Image, Krea-2, Qwen-Image, Wan, and T5/Qwen text encoders `[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:47-47]()`. |
| **NF4** | 4-bit bitsandbytes quantization. Available on Linux/Windows with CUDA and ROCm builds. | Supported universally on compatible GPU backends (`[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:48-48]()`). |
| **int8** (`int8_convrot`) | Weights kept as 8-bit integers using an inverse Hadamard rotation (`convrot`) along the input dimension or tensorwise scaling. | FLUX, Z-Image, Anima, Krea-2, Qwen-Image, Wan, and encoder variants `[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:50-50]()`. |
| **nvfp4** | 4-bit floating-point weights packed in ComfyUI checkpoint formats or NVIDIA ModelOpt layouts. | FLUX.3, Z-Image, Krea-2, Qwen-Image, and LTX-2 transformers `[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:52-52]()`. |
| **fp8 / scaled fp8** | Maintains weights in `float8_e4m3fn` with explicit per-tensor or per-output-channel scales. | Transformers and select text encoders (`[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:53-53]()`). |
| **MXFP8** | OCP Microscaling format containing one E8M0 exponent scale per block of 32 weights. | Unpacked to BF16 upon load; requires FP8 storage disabled on non-Wan models `[docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:54-54]()`. |

Sources:
- `docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:43-57`()

---

## 2. Scaled FP8 & MXFP8 Handling

ComfyUI-style scaled FP8 checkpoints store weights using specialized sidechannel tensors alongside the quantized matrix `[invokeai/backend/quantization/fp8_scaled.py:1-18]()`:
- `<path>.weight`: `float8_e4m3fn` or `float8_e5m2` tensors `[invokeai/backend/quantization/fp8_scaled.py:5-35]()`.
- `<path>.weight_scale` or `<path>.scale_weight`: `float32` scalars or per-output-channel vectors (`out_features`) `[invokeai/backend/quantization/fp8_scaled.py:6-37]()`.
- `<path>.input_scale`: Optional static activation scale `[invokeai/backend/quantization/fp8_scaled.py:7-41]()`.

### Extraction and Dequantization Architecture

The module `invokeai/backend/quantization/fp8_scaled.py` extracts these parameters into the `Fp8ScaledLayer` data structure, removing scale keys from state dictionaries so base models load cleanly while keeping quantization intact for `CustomLinear` routing `[invokeai/backend/quantization/fp8_scaled.py:14-80]`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SafetensorsCheckpointFile"]
    end
    subgraph "CodeEntitySpace"
        B["read_safetensors_metadata"]
        C["extract_fp8_scaled_layers"]
        D["Fp8ScaledLayer"]
        E["expand_weight_scale"]
    end
    A -->|"Raw Tensors & Metadata"| B
    B -->|"Header _quantization_metadata"| C
    A -->|"Tensor Dictionary sd"| C
    C -->|"Pops Scales & Markers"| D
    D -->|"Per-channel or Block Scale"| E
```

Sources:
- `invokeai/backend/quantization/fp8_scaled.py:1-80`()
- `tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py:1-38`()

### Scale Axis Folding & Validation

Per-output-channel scales have shape `(out_features,)` and must be expanded correctly against non-square weight tensors to avoid silent shape misalignment or incorrect broadcasting `[tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py:1-14]()`. 

`expand_weight_scale` guarantees proper dimension broadcasting. MXFP8 grids utilize block scales (`EXPO` bytes of E8M0 per 32 weights) and are decoded via `decode_mx_block_scales` rather than treated as linear multipliers `[tests/backend/quantization/fp8_scaled.py:51-62](), [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py:63-78]()`.

Sources:
- `tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py:1-89`()
- `invokeai/backend/quantization/fp8_scaled.py:51-62`()

---

## 3. Custom Linear Modules & Int8 Convrot Handling

Quantized variants like `int8_convrot` use an inverse Hadamard rotation (`convrot`) along input channels to reduce outlier activations. 

### Distinguishing Int8 Convrot from Scaled FP8

Because both `int8_tensorwise` and scaled FP8 formats share similar state dictionary keys (`.weight` and `.weight_scale`), loaders run strict validation checks via marker blobs (such as `comfy_quant` or safetensors headers) to prevent unrotated folding `[tests/backend/model_manager/load/test_int8_through_the_fp8_fold.py:1-12]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LoadedStateDictLayer"]
    end
    subgraph "CodeEntitySpace"
        B["_dequantize_comfyui_fp8"]
        C["Int8ConvrotLinear"]
        D["_unsupported_convrot_refusal"]
    end
    A -->|"Inspects Marker Format"| B
    B -->|"Format == int8_tensorwise + convrot"| C
    B -->|"Format == float8_e4m3fn"| D
    C -->|"Applies Hadamard Derotation"| E["Dequantized Weight"]
    D -->|"Fp8 Scaled Fold / CustomLinear"| F["FP8 Tensor Core Execution"]
```

Sources:
- `tests/backend/model_manager/load/test_int8_through_the_fp8_fold.py:1-43`()
- `invokeai/backend/quantization/int8_convrot.py:1-30`()

---

## 4. FP8 Storage & Layerwise Casting

**FP8 Storage** reduces full-precision model VRAM requirements by approximately 50% by keeping weights on the GPU in `float8_e4m3fn` format `[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:11-16]()`. 

### Mechanics and Execution Flow
1. **Per-Model Setting**: Enabled in the Model Manager for full-precision models (`FP16`, `BF16`, `FP32`) or pre-quantized FP8 checkpoints `[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:17-40]()`.
2. **Dynamic Casting**: Forward hooks intercept modules, casting weights to compute precision (`FP16` or `BF16`) on-the-fly during execution `[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:11-13]()`.
3. **Exclusions**: Norm layers, embeddings, `proj_in`/`proj_out`, and architecture-declared modules (`_skip_layerwise_casting_patterns`, `_keep_in_fp32_modules`) are skipped to preserve precision-sensitive scalars `[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:67-78]()`.

| Model File Format | FP8 Storage Behavior |
| :--- | :--- |
| **Full Precision** (`FP16`, `BF16`, `FP32`) | **Yes**: Primary target for VRAM reduction (`[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:39-39]()`). |
| **MXFP8 Checkpoints** | **Turn it off**: Block scales would be stripped and weights re-encoded incorrectly (`[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:41-41]()`). |
| **GGUF, NF4, SDNQ** | **No**: Already fully quantized; toggle hidden (`[docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:43-43]()`). |

Sources:
- `docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:1-97`()

---

## 5. Attention Quantization via SageAttention

**SageAttention** provides an opt-in acceleration backend (`attention_backend: sage`) that quantizes queries/keys to `INT8` and probabilities/values to `FP8`/`FP16` inside optimized Triton and CUDA attention kernels `[invokeai/backend/util/sage_attention.py:1-8]()`.

### Implementation Details & Context Management
- **Monkeypatching**: Rebinds `torch.nn.functional.scaled_dot_product_attention` at startup via `install_sage_attention` `[invokeai/backend/util/sage_attention.py:10-15]()`.
- **Thread-Safety (`ContextVar`)**: The `sage_attention_scope()` context manager uses a per-thread `ContextVar` (`_scope`) to prevent multi-session state leakage across concurrent worker threads `[invokeai/backend/util/sage_attention.py:16-22]()`.
- **Eligibility Guard (`_ineligible`)**: Filters out unsupported head sizes (only native `64` and `128` are permitted), explicit attention masks, and short sequence lengths (`_MIN_QUERY_LEN`, `_MIN_KEY_LEN`), falling back safely to PyTorch SDPA `[invokeai/backend/util/sage_attention.py:51-61]()`.

Sources:
- `invokeai/backend/util/sage_attention.py:1-113`()
- `tests/backend/util/test_sage_attention.py:1-50`()

---

# Page: LoRA & Patch System

# LoRA & Patch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx)
- [invokeai/backend/minimax_h3/adaln_overlay.py](invokeai/backend/minimax_h3/adaln_overlay.py)
- [invokeai/backend/model_manager/configs/lora.py](invokeai/backend/model_manager/configs/lora.py)
- [invokeai/backend/model_manager/load/model_loaders/lora.py](invokeai/backend/model_manager/load/model_loaders/lora.py)
- [invokeai/backend/patches/layer_patcher.py](invokeai/backend/patches/layer_patcher.py)
- [invokeai/backend/patches/layers/base_layer_patch.py](invokeai/backend/patches/layers/base_layer_patch.py)
- [invokeai/backend/patches/layers/utils.py](invokeai/backend/patches/layers/utils.py)
- [invokeai/backend/patches/lora_conversions/anima_lora_constants.py](invokeai/backend/patches/lora_conversions/anima_lora_constants.py)
- [invokeai/backend/patches/lora_conversions/anima_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/anima_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/flux_bfl_peft_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/flux_bfl_peft_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/flux_kohya_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/flux_kohya_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/flux_onetrainer_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/flux_onetrainer_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/formats.py](invokeai/backend/patches/lora_conversions/formats.py)
- [invokeai/backend/patches/lora_conversions/kohya_key_utils.py](invokeai/backend/patches/lora_conversions/kohya_key_utils.py)
- [invokeai/backend/patches/lora_conversions/krea2_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/krea2_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/qwen_image_lora_constants.py](invokeai/backend/patches/lora_conversions/qwen_image_lora_constants.py)
- [invokeai/backend/patches/lora_conversions/qwen_image_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/qwen_image_lora_conversion_utils.py)
- [invokeai/backend/patches/lora_conversions/z_image_lora_conversion_utils.py](invokeai/backend/patches/lora_conversions/z_image_lora_conversion_utils.py)
- [invokeai/backend/stable_diffusion/extensions_manager.py](invokeai/backend/stable_diffusion/extensions_manager.py)
- [tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py](tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py)
- [tests/backend/model_manager/configs/test_flux3_lora_probe_independence.py](tests/backend/model_manager/configs/test_flux3_lora_probe_independence.py)
- [tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py](tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py)
- [tests/backend/model_manager/configs/test_qwen_image_lora_config.py](tests/backend/model_manager/configs/test_qwen_image_lora_config.py)
- [tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py](tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py)
- [tests/backend/model_manager/load/model_cache/torch_module_autocast/custom_modules/test_all_custom_modules.py](tests/backend/model_manager/load/model_cache/torch_module_autocast/custom_modules/test_all_custom_modules.py)
- [tests/backend/model_manager/load/test_lora_loader_dora_warning.py](tests/backend/model_manager/load/test_lora_loader_dora_warning.py)
- [tests/backend/patches/layers/test_lora_layer_factory.py](tests/backend/patches/layers/test_lora_layer_factory.py)
- [tests/backend/patches/layers/test_merged_layer_patch.py](tests/backend/patches/layers/test_merged_layer_patch.py)
- [tests/backend/patches/layers/test_swapped_halves_layer_patch.py](tests/backend/patches/layers/test_swapped_halves_layer_patch.py)
- [tests/backend/patches/lora_conversions/lora_state_dicts/flux2_lora_kohya_non_block_format.py](tests/backend/patches/lora_conversions/lora_state_dicts/flux2_lora_kohya_non_block_format.py)
- [tests/backend/patches/lora_conversions/lora_state_dicts/flux_lora_onetrainer_non_block_format.py](tests/backend/patches/lora_conversions/lora_state_dicts/flux_lora_onetrainer_non_block_format.py)
- [tests/backend/patches/lora_conversions/lora_state_dicts/qwen_image_lora_aitoolkit_loha_format.py](tests/backend/patches/lora_conversions/lora_state_dicts/qwen_image_lora_aitoolkit_loha_format.py)
- [tests/backend/patches/lora_conversions/lora_state_dicts/qwen_image_lora_lycoris_lokr_format.py](tests/backend/patches/lora_conversions/lora_state_dicts/qwen_image_lora_lycoris_lokr_format.py)
- [tests/backend/patches/lora_conversions/test_peft_layer_metadata.py](tests/backend/patches/lora_conversions/test_peft_layer_metadata.py)
- [tests/backend/patches/lora_conversions/test_qwen_image_lora_conversion_utils.py](tests/backend/patches/lora_conversions/test_qwen_image_lora_conversion_utils.py)
- [tests/backend/patches/test_layer_patcher.py](tests/backend/patches/test_layer_patcher.py)
- [tests/backend/patches/test_layer_patcher_shared_weights.py](tests/backend/patches/test_layer_patcher_shared_weights.py)

</details>



This page covers the architecture and implementation of InvokeAI's LoRA configuration probing, multi-format conversion pipelines (Kohya, OneTrainer, LyCORIS, PEFT, OMI), intelligent layer patching (`LayerPatcher`), Weight-Decomposed Low-Rank Adaptation (DoRA) support, and architecture-specific LoRA constant registries.

---

## 1. LoRA Configuration Probes & Model Identification

InvokeAI identifies and validates LoRA checkpoints through model configuration classes that inherit from `LoRA_Config_Base` [invokeai/backend/model_manager/configs/lora.py:142-154] and `Config_Base`. Because multiple architectures (e.g., Stable Diffusion 3, Qwen-Image, LTX-2, Anima) share overlapping attention module names (such as `attn1.to_q`), configuration probes implement strict structural and dimensional validation to ensure mutual exclusivity without depending on probe registration order [tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py:1-7, tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py:1-12].

The configuration system validates default weights and slider bounds using `LoraModelDefaultSettings` [invokeai/backend/model_manager/configs/lora.py:121-140]:

```mermaid
graph TD
    A["ModelOnDisk"] --> B["ModelConfigFactory"]
    B --> C["LoRA_Config_Base subclasses"]
    C --> D["_validate_looks_like_lora"]
    D --> E["BaseModelType & Variant Check"]
    E --> F["LoraModelDefaultSettings Validation"]

    sub-class["Code Entities: invokeai/backend/model_manager/configs/lora.py"]
    sub-class2["Code Entities: invokeai/backend/model_manager/configs/factory.py"]
    
    style A fill:#none,stroke:#333
    style C fill:#none,stroke:#333
    style F fill:#none,stroke:#333
```

Sources: [invokeai/backend/model_manager/configs/lora.py:121-155](), [tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py:1-25]()

---

## 2. Format Conversions & Normalization

LoRA files arrive from diverse training ecosystems using different naming conventions and tensor layouts. The conversion layer normalizes these into standardized `ModelPatchRaw` containers [invokeai/backend/patches/model_patch_raw.py] populated with `BaseLayerPatch` instances [invokeai/backend/patches/layers/base_layer_patch.py].

### Supported Formats & Conversion Pipelines
* **Kohya / OneTrainer (Flattened Underscores)**: Replaces underscore-separated paths (e.g., `lora_unet_transformer_blocks_0_attn_to_k`) with dot-notation module paths (`transformer_blocks.0.attn.to_k`) using parsing trees and specific module maps [invokeai/backend/patches/lora_conversions/qwen_image_lora_conversion_utils.py:53-104].
* **LyCORIS (LoKR / LoHa)**: Handles factorized weight tensors such as `lokr_w1`, `lokr_w2`, `hada_w1_a`, and `hada_w1_b` [invokeai/backend/patches/lora_conversions/anima_lora_conversion_utils.py:166-170].
* **PEFT / Diffusers**: Directly parses standard Hugging Face PEFT structures containing `.lora_A.weight`, `.lora_B.weight`, and `.alpha` parameters [tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py:16-23].
* **OMI (InvokeAI Optimized Model Interchange)**: Built-in serialization conversions mapped via `convert_from_omi` [invokeai/backend/model_manager/load/model_loaders/lora.py:16].

```mermaid
graph TD
    InputStateDict["Raw State Dict"] --> Detector{"Format Detector"}
    
    Detector -->|Kohya Style| KohyaConv["_convert_kohya_key / _convert_kohya_unet_key"]
    Detector -->|LyCORIS / LoKR| LycorisConv["Factorized Layer Extraction"]
    Detector -->|PEFT / Diffusers| PeftConv["Standard Prefix Stripping"]
    Detector -->|OMI Format| OmiConv["convert_from_omi"]
    
    KohyaConv --> LayerBuilder["any_lora_layer_from_state_dict"]
    LycorisConv --> LayerBuilder
    PeftConv --> LayerBuilder
    OmiConv --> LayerBuilder
    
    LayerBuilder --> PatchRaw["ModelPatchRaw"]

    sub-class1["Code Entities: invokeai/backend/patches/lora_conversions/"]
    sub-class2["Code Entities: invokeai/backend/model_manager/load/model_loaders/lora.py"]

    style InputStateDict fill:#none,stroke:#333
    style PatchRaw fill:#none,stroke:#333
```

Sources: [invokeai/backend/patches/lora_conversions/qwen_image_lora_conversion_utils.py:1-110](), [invokeai/backend/model_manager/load/model_loaders/lora.py:1-95]()

---

## 3. Layer Patcher & Execution Runtime

The `LayerPatcher` class manages the application and removal of model patches during inference. It implements smart patching logic that chooses between direct weight modification (in-place addition) and sidecar module wrapping depending on architecture requirements and hardware constraints [invokeai/backend/patches/layer_patcher.py:24-40].

### Execution Flow & Data Management
1. **Materialization**: Lazy patch generators (such as text encoder LoRA iterators) are fully evaluated prior to acquiring model locks to prevent deadlocks with `MODEL_LOAD_LOCK` [invokeai/backend/patches/layer_patcher.py:54-69].
2. **Cache Pinning**: Optional model cache records are pinned via context managers (`ExitStack`) to prevent VRAM eviction while active [invokeai/backend/patches/layer_patcher.py:50-67].
3. **Application**: Patches are applied under a read lock (`MODEL_LOAD_LOCK.read_lock()`) [invokeai/backend/patches/layer_patcher.py:79-95].
4. **Restoration**: In the `finally` block, original weights or wrapped modules are restored, device placements are reverted, and cache pins are released [invokeai/backend/patches/layer_patcher.py:98-122].

Sources: [invokeai/backend/patches/layer_patcher.py:24-123](), [tests/backend/patches/test_layer_patcher.py:54-118]()

---

## 4. DoRA & Architecture-Specific LoRA Constants

Weight-Decomposed Low-Rank Adaptation (DoRA) separates magnitude and directional updates in weight matrices. The system tracks DoRA magnitude tensors using dedicated suffix mappings alongside standard rank matrices [invokeai/backend/model_manager/load/model_loaders/lora.py:93].

### Architecture-Specific Constants & Modules
* **Anima**: Uses Cosmos DiT architecture constants, strict subcomponent regex matching (`_COSMOS_DIT_EXCLUSIVE_SUBCOMPONENTS_RE`), and specific input hidden sizes (`ANIMA_HIDDEN_SIZE = 2048`, context size `1024`) [invokeai/backend/patches/lora_conversions/anima_lora_constants.py:43-68].
* **LTX-2**: Handles dual-stream video+audio towers, cross-modal attention blocks (`audio_to_video_attn`, `video_to_audio_attn`), and rank-450 weight layouts [tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py:68-95].
* **Qwen-Image & Z-Image**: Integrates multi-format support for transformer blocks and Qwen3/Qwen2.5-VL text encoder adapters [invokeai/backend/patches/lora_conversions/qwen_image_lora_conversion_utils.py:1-15, invokeai/backend/patches/lora_conversions/z_image_lora_conversion_utils.py:1-5].

Sources: [invokeai/backend/patches/lora_conversions/anima_lora_constants.py:1-107](), [tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py:1-96]()

---

# Page: Model Management UI

# Model Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/troubleshooting/faq.mdx](docs/src/content/docs/troubleshooting/faq.mdx)
- [invokeai/app/api/routers/model_manager.py](invokeai/app/api/routers/model_manager.py)
- [invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py](invokeai/app/invocations/text_encoder/qwen_image_text_encoder.py)
- [invokeai/app/services/session_processor/session_processor_default.py](invokeai/app/services/session_processor/session_processor_default.py)
- [invokeai/backend/model_manager/load/model_cache/model_cache.py](invokeai/backend/model_manager/load/model_cache/model_cache.py)
- [invokeai/backend/util/devices.py](invokeai/backend/util/devices.py)
- [invokeai/backend/working_memory/probe.py](invokeai/backend/working_memory/probe.py)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateConceptsSection.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateConceptsSection.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerationUiContext.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerationUiContext.tsx)
- [invokeai/frontend/webv2/src/features/models/core/types.ts](invokeai/frontend/webv2/src/features/models/core/types.ts)
- [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.browser.test.tsx](invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx](invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.browser.test.tsx](invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx](invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/detail/DefaultSettingsSection.tsx](invokeai/frontend/webv2/src/features/models/ui/detail/DefaultSettingsSection.tsx)
- [invokeai/frontend/webv2/src/features/upscale/ui/UpscaleWidgetView.tsx](invokeai/frontend/webv2/src/features/upscale/ui/UpscaleWidgetView.tsx)
- [invokeai/frontend/webv2/src/features/video/ui/VideoComponentsSection.tsx](invokeai/frontend/webv2/src/features/video/ui/VideoComponentsSection.tsx)
- [tests/app/routers/test_model_manager.py](tests/app/routers/test_model_manager.py)

</details>



The Model Management UI feature layer (`invokeai/frontend/webv2/src/features/models/`) provides the frontend React components and state management infrastructure needed to interact with the backend model manager. It handles model selection (`ModelSelect`), configuration editing panes, default generation settings, hardware constraint toggles (`CpuOnlySetting`), and views for installing, scanning, and inspecting model metadata.

Sources: `invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:1-177`(), `invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:1-85`()

---

## 1. Model Selection Component (`ModelSelect`)

The `ModelSelect` component (`[invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:99-139]()`) serves as the universal model picker across generation workbench widgets, canvas tools, and video modules. It accepts a list of permitted model taxonomy types (`modelTypes`), supports optional base architecture filtering, exclusion sets (`excludeKeys`), and dynamic relationship ranking.

Key implementation patterns include:
- **Lazy Relationship Loading**: When a model key is passed via `relatedTo`, `useLazyRelatedModelKeys` (`[invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:57-97]()`) subscribes to the relationships store to prioritize related models (such as LoRAs or VAEs tied to a main checkpoint) in the picker drop-down.
- **Library Hydration**: Triggers asynchronous model catalog hydration using `ensureModelsLoaded()` (`[invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:172-174]()`) on mount.
- **Empty State & Install Actions**: If no compatible models are installed, the trigger can optionally present an install action directing the user to the Model Manager filtered by the target taxonomy type (`[invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:122-126]()`).

```mermaid
graph TD
  UserClick["User Opens Dropdown"] --> ModelSelectComp["ModelSelect Component\n[ModelSelect.tsx:99]()"]
  ModelSelectComp --> LoadCheck["ensureModelsLoaded()\n[modelsStore.ts]"]
  LoadCheck --> RelHook["useLazyRelatedModelKeys()\n[ModelSelect.tsx:57]()"]
  RelHook --> RelStore["relationshipsStore.ts"]
  ModelSelectComp --> FilterEval["Filter by modelTypes &\nexcludeKeys"]
  FilterEval --> PickerRender["Render Picker Options\n[Picker.tsx]"]

  subImage ["Natural Language to Code Mapping"]
  subImage --> N1["Model Dropdown UI -> ModelSelect.tsx"]
  subImage --> N2["Relationship Scoring -> relationshipsStore.ts"]
  subImage --> N3["Catalog Fetch -> modelsStore.ts"]
```
*Figure 1: Model Picker Selection & Related Models Data Flow*

Sources: `invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:1-177`(), `invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.browser.test.tsx:1-171`()

---

## 2. Hardware Constraints & CPU-Only Setting

The `CpuOnlySetting` component (`[invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:21-29]()`) allows users to pin specific auxiliary models (such as VAEs or tiny autoencoders for preview rendering) to system RAM/CPU rather than consuming VRAM.

### Implementation Details
- **Type Compatibility Check**: `supportsCpuOnlySetting` checks whether the model configuration record defines the `cpu_only` field (`[invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:18]()`).
- **Optimistic Updates & Rollback**: When toggled, `patchModelInStore` immediately mutates the local models store. The component invokes `updateModel` (`[invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:49]()`) within a scoped action context (`useScopedAction`).
- **Account Scope Validation**: Responses are validated via `assertAccountScopeCurrent` (`[invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:51]()`) to prevent stale async responses from corrupting multi-user session data. If the backend rejects the change (e.g., HTTP 409 conflict), the local state rolls back to `previousCpuOnly` (`[invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:56]()`).

```mermaid
sequenceDiagram
  participant UI as "CpuOnlySetting.tsx"
  participant Store as "modelsStore.ts"
  participant API as "api.ts (updateModel)"
  participant Backend as "model_manager.py (FastAPI)"

  UI->>Store: patchModelInStore(key, { cpu_only: true })
  UI->>API: updateModel(key, { cpu_only: true }, signal)
  API->>Backend: PATCH /api/v2/models/i/{key}
  alt Success
    Backend-->>API: Returns updated ModelConfig
    API-->>UI: Resolved Promise
    UI->>Store: replaceModelInStore(updated)
  else Conflict / Error
    Backend-->>API: HTTP 409 Error
    API-->>UI: Rejected Promise
    UI->>Store: patchModelInStore(key, { cpu_only: previous })
    UI->>UI: onError(getApiErrorMessage())
  end

  subgraph CodeEntityMapping ["Entity Mapping"]
    UI --> Ent1["CpuOnlySetting Component"]
    Store --> Ent2["Local Zustand Store"]
    API --> Ent3["HTTP Transport Layer"]
    Backend --> Ent4["ModelManagerRouter"]
  end
```
*Figure 2: CPU-Only Setting Optimistic Mutation Architecture*

Sources: `invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.tsx:1-85`(), `invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.browser.test.tsx:1-191`()

---

## 3. Model Detail Panes & Default Settings

Model detail panes inspect and mutate metadata records for installed models. The structure is governed by typed contracts mirroring backend Pydantic models (`[invokeai/frontend/webv2/src/features/models/core/types.ts:169-205]()`).

### Default Settings Contracts
Models store default generation parameters that propagate into prompt generation sessions when the model is selected:
- `MainModelDefaultSettings` (`[invokeai/frontend/webv2/src/features/models/core/types.ts:101-112]()`): Captures defaults for `vae`, `vae_precision`, `scheduler`, `steps`, `cfg_scale`, `width`, `height`, `guidance`, and `fp8_storage`.
- `LoraModelDefaultSettings` (`[invokeai/frontend/webv2/src/features/models/core/types.ts:114-118]()`): Defines `weight`, `weight_min`, and `weight_max`.
- `ExternalModelCapabilities` (`[invokeai/frontend/webv2/src/features/models/core/types.ts:148-163]()`): Matrix defining mode support (`txt2img`, `img2img`, `inpaint`), reference image constraints, and aspect ratio limits for hosted provider models.

Model edits are submitted through `ModelRecordChanges` payloads (`[invokeai/frontend/webv2/src/features/models/core/types.ts:208-225]()`), validating partial updates against the backend schema before persistence.

Sources: `invokeai/frontend/webv2/src/features/models/core/types.ts:1-224`()

---

## 4. Install, Scan, and Import Views

The frontend model management subsystem interfaces with backend scanner and installer endpoints in `invokeai/app/api/routers/model_manager.py`.

- **Model Directories & Scanning**: The UI queries scanning roots via `getModelsDir` and triggers disk scans for unindexed files.
- **Missing Models Catalog**: Integrates `listMissingModels` to surface models referenced in workflows or starter catalogs that are absent from local storage.
- **Manager Integration Modal**: Driven by `openModelManager` (`[invokeai/frontend/webv2/src/features/models/ui/openModelManager.ts]()`), the modal coordinates bulk installation tasks, HuggingFace repo downloads, local path imports, and file format conversions (such as safetensors or GGUF quantization validation).

Sources: `invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:22-25`(), `invokeai/frontend/webv2/src/features/models/ui/detail/CpuOnlySetting.browser.test.tsx:14-19`()

---

# Page: Model Architectures & Generation Backends

# Model Architectures & Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx](docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx)
- [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx](docs/src/content/docs/configuration/Optimization/fp8-storage.mdx)
- [invokeai/app/invocations/sd3/sd3_model_loader.py](invokeai/app/invocations/sd3/sd3_model_loader.py)
- [invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py](invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py)
- [invokeai/backend/architectures/facets/default_settings.py](invokeai/backend/architectures/facets/default_settings.py)
- [invokeai/backend/clip/clip_text_encoder.py](invokeai/backend/clip/clip_text_encoder.py)
- [invokeai/backend/quantization/fp8_scaled.py](invokeai/backend/quantization/fp8_scaled.py)
- [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py](tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py)
- [tests/backend/quantization/test_fp8_scaled.py](tests/backend/quantization/test_fp8_scaled.py)

</details>



This page provides a high-level overview of the model architectures, quantization formats, and generation backends supported by InvokeAI. InvokeAI supports a wide array of generative media families—ranging from classic Stable Diffusion (SD 1.x, 2.x, SDXL) and SD3 to modern next-generation transformer models like FLUX.1/2/3, Qwen-Image, Z-Image, Anima, MOSS-Image, Wan, LTX-2, Krea-2, and Ideogram 4. 

For deep technical details, implementation specifics, and runtime configurations, please refer to the dedicated child pages linked below.

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:1-42]()

---

## 5.1. Diffusion & Text Encoder Pipelines

Stable Diffusion and SD3 architectures rely on modular component pipelines where text encoders (CLIP, T5, Qwen), denoisers (UNet or DiT transformers), tokenizers, and variational autoencoders (VAE) interact during execution. InvokeAI provides specialized model loaders, such as `Sd3ModelLoaderInvocation`, to assemble these submodels into coherent graph execution blocks.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SD3LOADER["Sd3ModelLoaderInvocation<br/>(invokeai/app/invocations/sd3/sd3_model_loader.py:38)"]
        DIFFPIPE["StableDiffusionGeneratorPipeline<br/>(invokeai/backend/stable_diffusion/diffusers_pipeline.py:114)"]
        CLIPENC["clip_text_config / load_bundled_clip_tokenizer<br/>(invokeai/backend/clip/clip_text_encoder.py:27)"]
        VAESTATE["AutoencoderKL Estimators<br/>(invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52)"]
    end
    
    subgraph "Pipeline Flow"
        MODELS["Model Files / Diffusers Folder"] --> SD3LOADER
        SD3LOADER --> CLIPENC
        CLIPENC --> DIFFPIPE
        DIFFPIPE --> VAESTATE
    end
```
*Pipeline Component Assembly and Execution Flow*

For details on diffusion pipelines, denoise invocations, text encoder integration, VAE previews, and tiling utilities, see [Diffusion & Text Encoder Pipelines](#5.1).

Sources: [invokeai/app/invocations/sd3/sd3_model_loader.py:31-115](), [invokeai/backend/clip/clip_text_encoder.py:27-47]()

---

## 5.2. Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)

Next-generation image models replace traditional UNet architectures with high-capacity flow-matching or diffusion transformers (DiT). These include FLUX.1, FLUX.2, and FLUX.3, Qwen-Image / Qwen-Image-2.1, Z-Image, Anima, and MOSS-Image. These families benefit heavily from advanced precision management, including GGUF, NF4, SDNQ, and scaled FP8 storage options (`Fp8ScaledLayer` in `invokeai/backend/quantization/fp8_scaled.py`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        FP8SCALED["Fp8ScaledLayer<br/>(invokeai/backend/quantization/fp8_scaled.py:65)"]
        DEFAULTS["DefaultSettingsFacet<br/>(invokeai/backend/architectures/facets/default_settings.py:30)"]
        CALIBRATION["DecodeLines / PLANNABLE_BASES<br/>(invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52)"]
    end
    
    subgraph "Runtime Dispatch"
        MODELLOAD["Next-Gen Model Loader"] --> FP8SCALED
        FP8SCALED --> DEFAULTS
        DEFAULTS --> CALIBRATION
    end
```
*Next-Gen Model Quantization and Working Memory Calibration*

For loaders, runtime configurations, quantized variants, and VAE working memory calibration details, see [Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)](#5.2).

Sources: [invokeai/backend/quantization/fp8_scaled.py:1-76](), [invokeai/backend/architectures/facets/default_settings.py:30-81](), [invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52-106]()

---

## 5.3. Video Generation (Wan 2.2 and friends)

Video generation architectures like Wan 2.2 introduce temporal consistency layers, dual-expert Mixture of Experts (MoE) weight swapping, and specialized video denoise invocations. These models handle high-dimensional latent tensors and require careful VRAM budgeting and resolution constraints.

```mermaid
graph LR
    subgraph "Video Processing"
        CONFIG["Model Config & Defaults"] --> LOADER["Wan Model Loader"]
        LOADER --> MOE["Dual-Expert MoE Swapper"]
        MOE --> DENOISE["Video Denoise Invocation"]
        DENOISE --> WIDGET["Frontend Video Widget"]
    end
```
*Wan 2.2 Video Generation and MoE Pipeline*

For Wan model loaders, dual-expert MoE swapping, video denoise pipelines, ideal dimensions, and frontend video widgets, see [Video Generation (Wan 2.2 and friends)](#5.3).

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:47-57](), [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:57-58]()

---

## 5.4. Conditioning & Controls

Advanced generation relies on multi-modal conditioning frameworks. InvokeAI unifies ControlNet, ControlNet-Union, IP-Adapter, FLUX Redux, regional guidance, HiDiffusion, DyPE, and PiD decodes into modular components that attach to base model forward passes.

```mermaid
graph TB
    subgraph "Conditioning Systems"
        CN["ControlNet / Union"]
        IPA["IP-Adapter & Redux"]
        RG["Regional Guidance"]
        HIDIF["HiDiffusion / DyPE"]
    end
    
    subgraph "Pipeline Integration"
        ATTN["Custom Attention Processor"]
        UNET["Base Denoiser / Transformer"]
    end
    
    CN --> ATTN
    IPA --> ATTN
    RG --> ATTN
    HIDIF --> UNET
    ATTN --> UNET
```
*Conditioning and Control Integration*

For ControlNet-Union, IP-Adapter, regional guidance, HiDiffusion, and DyPE/PiD decode implementations, see [Conditioning & Controls](#5.4).

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:58-65]()

---

# Page: Diffusion & Text Encoder Pipelines

# Diffusion & Text Encoder Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/sd-3.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/sd-3.mdx)
- [invokeai/app/invocations/sd3/sd3_denoise.py](invokeai/app/invocations/sd3/sd3_denoise.py)
- [invokeai/app/invocations/text_encoder/flux_text_encoder.py](invokeai/app/invocations/text_encoder/flux_text_encoder.py)
- [invokeai/app/invocations/text_encoder/sd3_text_encoder.py](invokeai/app/invocations/text_encoder/sd3_text_encoder.py)
- [invokeai/backend/architectures/defs/sd_3.py](invokeai/backend/architectures/defs/sd_3.py)
- [invokeai/backend/model_manager/load/model_loaders/flux.py](invokeai/backend/model_manager/load/model_loaders/flux.py)
- [invokeai/backend/t5/t5_encoder.py](invokeai/backend/t5/t5_encoder.py)
- [invokeai/backend/tiles/utils.py](invokeai/backend/tiles/utils.py)
- [tests/app/invocations/test_sd3_denoise_lora.py](tests/app/invocations/test_sd3_denoise_lora.py)
- [tests/backend/model_manager/load/test_t5_diffusers_loader.py](tests/backend/model_manager/load/test_t5_diffusers_loader.py)
- [tests/backend/model_manager/load/test_t5_gguf_loader.py](tests/backend/model_manager/load/test_t5_gguf_loader.py)
- [tests/backend/model_manager/load/test_t5_single_file_loader.py](tests/backend/model_manager/load/test_t5_single_file_loader.py)
- [tests/backend/model_manager/load/test_tiny_autoencoder_loader.py](tests/backend/model_manager/load/test_tiny_autoencoder_loader.py)
- [tests/backend/tiles/test_utils.py](tests/backend/tiles/test_utils.py)
- [tests/backend/tiny_autoencoder/test_preview.py](tests/backend/tiny_autoencoder/test_preview.py)

</details>



This page covers InvokeAI's diffusion pipelines, multi-text-encoder systems (such as CLIP-L, CLIP-G, and T5 for SD3 and FLUX architectures), denoise invocations, VAE integration, tiny-autoencoder preview rendering, and tiling/seam-blending utilities.

---

## Core Pipeline Architecture & Denoise Invocations

InvokeAI extends standard `diffusers` pipelines with custom execution components. The primary pipeline classes integrate diffusion transformers and UNets with memory optimizations, attention patching, and multi-conditioning mechanisms [invokeai/backend/stable_diffusion/diffusers_pipeline.py:114-167]().

```mermaid
graph TB
    subgraph "Diffusers Foundation"
        DiffusersPipeline["StableDiffusionPipeline"]
    end
    
    subgraph "InvokeAI Extensions"
        SDGenPipeline["StableDiffusionGeneratorPipeline"]
        InvokeAIDiffuser["InvokeAIDiffuserComponent"] 
        ConditioningData["ConditioningFieldData"]
    end
    
    subgraph "Model Components"
        TransformerOrUNet["UNet2DConditionModel / Flux / SD3 Transformer"]
        VAE["AutoencoderKL"]
        TextEncoder["CLIPTextModel / T5EncoderModel"]
        Scheduler["KarrasDiffusionSchedulers"]
    end
    
    subgraph "Invocation Runtime"
        BaseInvocation["BaseInvocation"]
        SD3Denoise["Sd3DenoiseInvocation"]
    end
    
    DiffusersPipeline --> SDGenPipeline
    SDGenPipeline --> InvokeAIDiffuser
    SDGenPipeline --> TransformerOrUNet
    SDGenPipeline --> VAE
    SDGenPipeline --> TextEncoder
    SDGenPipeline --> Scheduler
    
    InvokeAIDiffuser --> ConditioningData
    BaseInvocation --> SD3Denoise
    SD3Denoise --> SDGenPipeline
```

Sources: [invokeai/backend/stable_diffusion/diffusers_pipeline.py:114-167](), [invokeai/backend/stable_diffusion/diffusion/shared_invokeai_diffusion.py:29-56]()

---

## Text Encoder Pipelines (CLIP, T5, Qwen)

Modern diffusion architectures like Stable Diffusion 3 (SD3) and FLUX.1 rely on multiple text encoders operating concurrently. InvokeAI provides specialized invocation classes (`Sd3TextEncoderInvocation` and `FluxTextEncoderInvocation`) to orchestrate tokenization and forward passes across CLIP-L, CLIP-G, and T5 encoders [invokeai/app/invocations/text_encoder/sd3_text_encoder.py:39-96](), [invokeai/app/invocations/text_encoder/flux_text_encoder.py:38-78]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Prompt String"]
    end

    subgraph "Invocation Entities"
        SD3Encoder["Sd3TextEncoderInvocation"]
        FluxEncoder["FluxTextEncoderInvocation"]
    end

    subgraph "Model Components & Encoders"
        ClipL["CLIPTextModel (CLIP-L)"]
        ClipG["CLIPTextModelWithProjection (CLIP-G)"]
        T5["T5EncoderModel / T5EncoderGGUFModel"]
    end

    subgraph "Code Utilities"
        InferConfig["infer_t5_encoder_config()"]
        SafeFFN["make_t5_feed_forward_safe()"]
        DTypeFunc["t5_dtype_for_device()"]
    end

    Prompt --> SD3Encoder
    Prompt --> FluxEncoder

    SD3Encoder --> ClipL
    SD3Encoder --> ClipG
    SD3Encoder --> T5

    FluxEncoder --> ClipL
    FluxEncoder --> T5

    T5 --> InferConfig
    T5 --> SafeFFN
    T5 --> DTypeFunc
```

### T5 Configuration and Safe Feed-Forward Patching

Because single-file T5 checkpoints and GGUF files omit `config.json`, InvokeAI reconstructs model topology dynamically from tensor shapes using `infer_t5_encoder_config()` [invokeai/backend/t5/t5_encoder.py:30-92](). Additionally, `make_t5_feed_forward_safe()` patches `T5DenseGatedActDense` and `T5DenseActDense` modules to prevent activation dtype corruption when loading quantized or half-precision weights (`torch.uint8` or `float8`) [invokeai/backend/t5/t5_encoder.py:103-143]().

Device-specific dtypes for T5 execution are determined via `t5_dtype_for_device()`, ensuring CPU operations default to `torch.float32` to avoid illegal instruction faults on specific hardware targets [invokeai/backend/t5/t5_encoder.py:20-28]().

Sources: [invokeai/backend/t5/t5_encoder.py:20-143](), [invokeai/app/invocations/text_encoder/sd3_text_encoder.py:39-144](), [invokeai/app/invocations/text_encoder/flux_text_encoder.py:38-142]()

---

## VAE & Tiny Autoencoder Previews

InvokeAI supports full-precision VAE decoding alongside lightweight Tiny Autoencoders (TAE) for real-time progress previews.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Loader["TinyAutoencoderLoader"]
        Config["ModelConfigFactory / TinyAutoencoder_Checkpoint_Config_Base"]
        Decoder["TinyAutoencoderDecoder / TaesdDecoder"]
        PreviewFn["decode_preview()"]
        MemoryFn["decode_working_memory_bytes()"]
    end

    subgraph "Execution Flow"
        DiskModel["Safetensors / .pth Checkpoint"] --> Loader
        Loader --> Config
        Config --> Decoder
        Decoder --> PreviewFn
        Decoder --> MemoryFn
    end
```

### Key Functions and Classes

- `TinyAutoencoderLoader`: Resolves checkpoint weights from native layouts, ComfyUI `.pth` files, or combined diffusion models, discarding unused encoder layers [tests/backend/model_manager/load/test_tiny_autoencoder_loader.py:1-66]().
- `decode_preview()`: Converts raw latent tensors into `PIL.Image` RGB previews, handling batched tensors, area downsampling, and edge constraints [tests/backend/tiny_autoencoder/test_preview.py:47-89]().
- `decode_working_memory_bytes()`: Calculates VRAM/RAM activation footprints during preview rendering based on latent dimensions and precision [tests/backend/tiny_autoencoder/test_preview.py:137-147]().

Sources: [tests/backend/model_manager/load/test_tiny_autoencoder_loader.py:1-100](), [tests/backend/tiny_autoencoder/test_preview.py:25-157]()

---

## Tiling & Blending Utilities

For memory-constrained generation and large-scale image processing, InvokeAI implements tile-based coordinate tracking and seam-cutting algorithms located in `invokeai/backend/tiles/utils.py`.

| Utility Class / Function | Role | Implementation Details |
|--------------------------|------|------------------------|
| `TBLR` | Coordinate container | Defines `top`, `bottom`, `left`, and `right` integer boundaries with equality comparisons [invokeai/backend/tiles/utils.py:9-22]() |
| `Tile` | Tile descriptor | Pairs a `TBLR` coordinate box with overlapping margins [invokeai/backend/tiles/utils.py:24-30]() |
| `paste()` | Image composition | Pastes source regions into destination arrays with optional alpha/mask blending (`src * mask + dst * (1 - mask)`) [invokeai/backend/tiles/utils.py:32-50]() |
| `seam_blend()` | Seam carving blend | Computes low-energy paths across overlapping tile boundaries using gradient energy minimization and blur masks [invokeai/backend/tiles/utils.py:52-152]() |

Sources: [invokeai/backend/tiles/utils.py:9-152](), [tests/backend/tiles/test_utils.py:8-156]()

---

# Page: Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)

# Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-3.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-3.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx)
- [invokeai/backend/flux3/checkpoint_quantization.py](invokeai/backend/flux3/checkpoint_quantization.py)
- [invokeai/backend/flux3/conversion.py](invokeai/backend/flux3/conversion.py)
- [invokeai/backend/model_manager/load/model_loaders/flux3.py](invokeai/backend/model_manager/load/model_loaders/flux3.py)
- [invokeai/backend/model_manager/load/model_loaders/qwen_image.py](invokeai/backend/model_manager/load/model_loaders/qwen_image.py)
- [invokeai/backend/model_manager/load/model_loaders/qwen_image_2_1.py](invokeai/backend/model_manager/load/model_loaders/qwen_image_2_1.py)
- [invokeai/backend/model_manager/load/model_loaders/z_image.py](invokeai/backend/model_manager/load/model_loaders/z_image.py)
- [invokeai/backend/model_manager/starter_models/common.py](invokeai/backend/model_manager/starter_models/common.py)
- [invokeai/backend/model_manager/starter_models/flux2.py](invokeai/backend/model_manager/starter_models/flux2.py)
- [invokeai/backend/quantization/nvfp4.py](invokeai/backend/quantization/nvfp4.py)
- [tests/backend/flux3/flux3_fixture.py](tests/backend/flux3/flux3_fixture.py)
- [tests/backend/flux3/test_quantized_loaders.py](tests/backend/flux3/test_quantized_loaders.py)
- [tests/backend/model_manager/configs/test_flux3_main_config.py](tests/backend/model_manager/configs/test_flux3_main_config.py)
- [tests/backend/model_manager/configs/test_ideogram4_checkpoint_config.py](tests/backend/model_manager/configs/test_ideogram4_checkpoint_config.py)
- [tests/backend/model_manager/configs/test_qwen_image_2_1_config.py](tests/backend/model_manager/configs/test_qwen_image_2_1_config.py)
- [tests/backend/model_manager/load/test_qwen3_encoder_checkpoint_loader.py](tests/backend/model_manager/load/test_qwen3_encoder_checkpoint_loader.py)
- [tests/backend/model_manager/load/test_qwen_image_2_1_torchao_loader.py](tests/backend/model_manager/load/test_qwen_image_2_1_torchao_loader.py)
- [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py](tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py)
- [tests/backend/qwen_image_2_1/test_vae.py](tests/backend/qwen_image_2_1/test_vae.py)

</details>



## Purpose and Scope
This page details the runtime architecture, loader logic, quantization pipelines, and working memory estimators for next-gen generative media families in InvokeAI: **FLUX.2**, **FLUX.3**, **Qwen-Image / Qwen-Image-2.1**, **Z-Image**, and **MOSS-Image**. It bridges high-level model capabilities with underlying Python code entities such as `ModelLoaderRegistry`, custom linear quantization layers (`NVFP4Linear`, `Int8ConvrotLinear`), and VAE memory management routines.

Sources:
- `docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:9-22` [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:9-22]()
- `docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx:9-20` [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx:9-20]()

---

## 1. Loader Registry & Component Resolution
InvokeAI handles next-gen model loading by routing requests through `ModelLoaderRegistry` [invokeai/backend/model_manager/load/model_loaders/qwen_image.py:24-24](). Depending on whether the model is packaged as a Diffusers folder, GGUF file, or single-file checkpoint containing mixed quantization metadata, specific loader subclasses instantiate the transformer, text encoders, and VAEs.

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["ModelLoaderRegistry"] -->|"dispatches"| B["QwenImageDiffusersModel"]
    A -->|"dispatches"| C["Qwen3EncoderCheckpointLoader"]
    A -->|"dispatches"| D["Z-Image Loaders"]
    B -->|"inherits"| E["GenericDiffusersLoader"]
    C -->|"reads"| F["_load_text_encoder_from_singlefile"]
    D -->|"parses"| G["_convert_z_image_gguf_to_diffusers"]
```
*Figure 1: Loader Registry Dispatch Flow for Next-Gen Architectures*

Sources:
- `invokeai/backend/model_manager/load/model_loaders/qwen_image.py:24-165` [invokeai/backend/model_manager/load/model_loaders/qwen_image.py:24-165]()
- `invokeai/backend/model_manager/load/model_loaders/z_image.py:34-146` [invokeai/backend/model_manager/load/model_loaders/z_image.py:34-146]()

---

## 2. Qwen-Image & Qwen-Image-2.1 Runtime
Qwen-Image relies on the `Qwen2.5-VL 7B` vision-language model for prompt encoding and reference image analysis (in the Edit variant) [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:9-17](). Qwen-Image-2.1 introduces an RGBA-capable VAE (`AutoencoderKLQwenImage21`) managed via specialized tile-processing geometry [tests/backend/qwen_image_2_1/test_vae.py:9-15]().

```mermaid
graph TD
    NL["Natural Language Space: Qwen-Image Prompt & Reference Image"] -->|Encodes text/vision| CE1["Qwen2_5_VLForConditionalGeneration"]
    CE1 -->|Latent conditioning| CE2["QwenImageTransformer2DModel"]
    CE2 -->|Denoises 16-channel latents| CE3["AutoencoderKLQwenImage21"]
    CE3 -->|Decodes RGBA / RGB tiles| CE4["to_image() PIL Image Output"]
```
*Figure 2: Qwen-Image Execution Pipeline mapping to Code Entities*

The VAE tile sizing dynamically calculates strides on a 16px grid to prevent seams and memory overflow [tests/backend/qwen_image_2_1/test_vae.py:86-94](). Working memory is evaluated prior to execution using `estimate_working_memory` [tests/backend/qwen_image_2_1/test_vae.py:107-108]().

Sources:
- `docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:9-17` [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:9-17]()
- `tests/backend/qwen_image_2_1/test_vae.py:9-94` [tests/backend/qwen_image_2_1/test_vae.py:9-94]()

---

## 3. FLUX.2 & FLUX.3 Model Families
FLUX.2 and FLUX.3 utilize rectified-flow transformers combined with advanced language model text encoders (Qwen3 4B/8B for Klein variants, Mistral Small 3.2 for [dev]) [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx:9-18](). 

### Super-Resolution Decoders (PiD & PiD 1.5)
For high-resolution outputs, InvokeAI integrates NVIDIA's Pixel Diffusion (PiD) and PiD 1.5 super-resolution decoders (`ModelType.PiDDecoder`) [invokeai/backend/model_manager/starter_models/flux2.py:22-66](). These decoders condition their diffusion process on `Gemma-2-2b-it` caption embeddings (`gemma2_2b_encoder`) [invokeai/backend/model_manager/common.py:113-120]().

Sources:
- `docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx:9-18` [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx:9-18]()
- `invokeai/backend/model_manager/starter_models/flux2.py:22-66` [invokeai/backend/model_manager/starter_models/flux2.py:22-66]()

---

## 4. Z-Image Model Runtime
Z-Image is a 6B-parameter model supporting bilingual (English and Chinese) inputs using a Qwen3 4B text encoder and the FLUX.1 16-channel VAE [docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx:9-10](). 

Key loader handling inside `invokeai/backend/model_manager/load/model_loaders/z_image.py` includes:
- Remapping GGUF fused `qkv.weight` tensors into split Diffusers weights (`to_q`, `to_k`, `to_v`) [invokeai/backend/model_manager/load/model_loaders/z_image.py:145-152]().
- Extracting padding tokens via `_pad_token_row` [invokeai/backend/model_manager/load/model_loaders/z_image.py:130-142]().
- Handling SDNQ folder configurations and `NVFP4Linear` packing [invokeai/backend/model_manager/load/model_loaders/z_image.py:75-83]().

Sources:
- `docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx:9-10` [docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx:9-10]()
- `invokeai/backend/model_manager/load/model_loaders/z_image.py:75-152` [invokeai/backend/model_manager/load/model_loaders/z_image.py:75-152]()

---

## 5. Quantization Frameworks
Next-gen image architectures heavily rely on memory-efficient sub-byte quantization formats. InvokeAI implements custom linear classes to execute these weights directly on-device without full runtime expansion.

| Quantization Format | Module Representation | Storage Footprint | Dequantization Strategy |
| :--- | :--- | :--- | :--- |
| **NVFP4** | `NVFP4Linear` [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py:32-32]() | ~0.56 bytes/weight | Block-wise E2M1 decoding with cuBLAS block scales [invokeai/backend/quantization/nvfp4.py:1-35]() |
| **int8_convrot** | `Int8ConvrotLinear` [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py:31-31]() | ~1 byte/weight | Layer-by-layer runtime dequantization or int8 tensor core dispatch [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:49-53]() |
| **Scaled FP8** | `Fp8ScaledLayer` [invokeai/backend/model_manager/load/model_loaders/qwen_image.py:39-39]() | 1 byte/weight | Weight scale folding or fp8 compute tensor core acceleration [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py:110-116]() |

Sources:
- `docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:49-53` [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:49-53]()
- `invokeai/backend/quantization/nvfp4.py:1-39` [invokeai/backend/quantization/nvfp4.py:1-39]()
- `tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py:31-32` [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py:31-32]()

---

# Page: Video Generation (Wan 2.2 and friends)

# Video Generation (Wan 2.2 and friends)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/05.Video Generation/wan-2.2.mdx](docs/src/content/docs/Users Guide/05.Video Generation/wan-2.2.mdx)
- [invokeai/app/invocations/wan/wan_denoise.py](invokeai/app/invocations/wan/wan_denoise.py)
- [invokeai/app/invocations/wan/wan_video_denoise.py](invokeai/app/invocations/wan/wan_video_denoise.py)
- [invokeai/backend/model_manager/load/model_loaders/comfyui_state_dict_utils.py](invokeai/backend/model_manager/load/model_loaders/comfyui_state_dict_utils.py)
- [invokeai/backend/model_manager/load/model_loaders/wan.py](invokeai/backend/model_manager/load/model_loaders/wan.py)
- [invokeai/backend/model_manager/model_on_disk.py](invokeai/backend/model_manager/model_on_disk.py)
- [invokeai/backend/quantization/int8_convrot.py](invokeai/backend/quantization/int8_convrot.py)
- [invokeai/backend/wan/tokenizer.py](invokeai/backend/wan/tokenizer.py)
- [invokeai/frontend/webv2/src/features/video/ui/VideoConceptsSection.tsx](invokeai/frontend/webv2/src/features/video/ui/VideoConceptsSection.tsx)
- [tests/app/invocations/test_wan_denoise.py](tests/app/invocations/test_wan_denoise.py)
- [tests/app/invocations/test_wan_expert_swapper.py](tests/app/invocations/test_wan_expert_swapper.py)
- [tests/backend/model_manager/load/test_wan_checkpoint_loader.py](tests/backend/model_manager/load/test_wan_checkpoint_loader.py)
- [tests/backend/model_manager/load/test_wan_fp8_wiring.py](tests/backend/model_manager/load/test_wan_fp8_wiring.py)
- [tests/backend/model_manager/load/test_wan_loader.py](tests/backend/model_manager/load/test_wan_loader.py)
- [tests/backend/model_manager/load/test_wan_tokenizer.py](tests/backend/model_manager/load/test_wan_tokenizer.py)

</details>



## Purpose and Scope

This document specifies the technical architecture for Wan 2.2 video generation support within InvokeAI. It covers model loading implementations for Diffusers and single-file formats, native-to-diffusers key translation, dual-expert Mixture-of-Experts (MoE) swapping via `_ExpertSwapper`, single- and multi-frame denoise invocations (`WanDenoiseInvocation` and `WanVideoDenoiseInvocation`), quantization formats including `int8_tensorwise` with Hadamard rotation (`convrot`), and the frontend video workbench integration.

---

## 1. Wan Model Loaders and Architecture Parsing

Wan 2.2 integration relies on specialized loaders that handle both multi-directory Hugging Face Diffusers repositories and single-file Safetensors/GGUF checkpoints. 

The primary Diffusers loader class, `WanDiffusersModel`, inherits from `GenericDiffusersLoader` [invokeai/backend/model_manager/load/model_loaders/wan.py:85-86](). It enforces `torch.bfloat16` precision across transformers and VAEs to prevent the numerical instability observed with standard `fp16` storage [invokeai/backend/model_manager/load/model_loaders/wan.py:89-92]().

Single-file checkpoints are processed by `WanCheckpointModel` [tests/backend/model_manager/load/test_wan_checkpoint_loader.py:25-27](). Because community checkpoints frequently ship in ComfyUI native layout conventions, the backend dynamically rebuilds and infers the transformer configuration directly from tensor shapes via `_build_wan_transformer_config` [tests/backend/model_manager/load/test_wan_checkpoint_loader.py:28-30](). Key extraction calculates parameters such as `num_layers`, `in_channels`, and `out_channels` directly from state dictionary inspections [tests/backend/model_manager/load/test_wan_checkpoint_loader.py:131-166]().

Native ComfyUI keys are translated to standard Diffusers key spaces via `_convert_wan_native_to_diffusers` [tests/backend/model_manager/load/test_wan_loader.py:13-17](). This function handles remapping of attention projections (`self_attn.q/k/v` to `attn1.to_q/k/v`), feed-forward networks, time embedders, and normalisation layers (`norm2` and `norm3` parameter swapping) [tests/backend/model_manager/load/test_wan_loader.py:23-90]().

```mermaid
graph TD
    A["ModelOnDisk File / Folder"] --> B{"ModelFormat"}
    B -->|"Diffusers"| C["WanDiffusersModel"]
    B -->|"Checkpoint / GGUF"| D["WanCheckpointModel / WanGGUFCheckpointModel"]
    C --> E["GenericDiffusersLoader._load_model"]
    D --> F["_build_wan_transformer_config"]
    F --> G["_convert_wan_native_to_diffusers"]
    G --> H["WanTransformer3DModel Instance"]
    E --> H
```
*Figure 1: Wan Model Loading Architecture bridging disk formats to instantiated PyTorch modules.*

Sources: `invokeai/backend/model_manager/load/model_loaders/wan.py`, `tests/backend/model_manager/load/test_wan_loader.py`, `tests/backend/model_manager/load/test_wan_checkpoint_loader.py`

---

## 2. Dual-Expert MoE Swapping & Memory Management

The Wan 2.2 A14B model variants utilize a Mixture-of-Experts architecture composed of two distinct 14B parameter transformer models: a **high-noise expert** handling timesteps where $t \ge \text{boundary\_timestep}$ (broad motion, layout, and composition), and a **low-noise expert** handling $t < \text{boundary\_timestep}$ (texture and detail) [invokeai/app/invocations/wan/wan_denoise.py:3-10]().

To maintain execution within consumer VRAM limits, both expert models are pinned in system RAM via the model cache while only a single expert resides on the GPU at any given time [invokeai/app/invocations/wan/wan_denoise.py:8-11](). The swap execution is managed by the internal `_ExpertSwapper` class, which handles the exact context lifecycle sequence across expert transitions [tests/app/invocations/test_wan_expert_swapper.py:1-15]().

The swapper coordinates model-on-device context entry/exit alongside `LayerPatcher.apply_smart_model_patches` execution to ensure LoRA weights (such as the 4-step Lightning distillation adapters) are correctly applied to the active expert and cleanly detached before swapping [tests/app/invocations/test_wan_expert_swapper.py:3-10]().

Working memory thresholds for partial weight loading are calculated dynamically based on total device VRAM capacity using `_get_wan_transformer_working_mem_bytes` [invokeai/app/invocations/wan/wan_denoise.py:69-77]().

```mermaid
graph TD
    A["Denoise Loop Step"] --> B{"Current Timestep t >= Boundary?"}
    B -->|"Yes"| C["_ExpertSwapper: Load/Resident High-Noise Expert"]
    B -->|"No"| D["_ExpertSwapper: Unload High, Load Low-Noise Expert"]
    C --> E["Apply Smart Model Patches LoRA"]
    D --> F["Apply Smart Model Patches LoRA"]
    E --> G["Execute transformer forward()"]
    F --> G
```
*Figure 2: Dual-expert MoE execution flow and LoRA patch lifecycle during inference.*

Sources: `invokeai/app/invocations/wan/wan_denoise.py`, `tests/app/invocations/test_wan_expert_swapper.py`

---

## 3. Video Denoise Invocations & Sampling Infrastructure

Inference execution is driven by specialized invocation nodes. Single-frame image generation and image-to-image tasks are processed by `WanDenoiseInvocation` [invokeai/app/invocations/wan/wan_denoise.py](). Multi-frame video generation tasks execute through `WanVideoDenoiseInvocation` (`wan_video_denoise`) [invokeai/app/invocations/wan/wan_video_denoise.py:70-78]().

`WanVideoDenoiseInvocation` constructs a 5D latent tensor with an explicit temporal dimension $T_{\text{lat}} = (\text{num\_frames} - 1)//4 + 1$ [invokeai/app/invocations/wan/wan_video_denoise.py:4-6](). Unlike stills processing, image conditioning for video inputs passes through reference-frame preparation where the initial frame conditions subsequent latent steps across the entire temporal window [invokeai/app/invocations/wan/wan_video_denoise.py:88-102]().

Spatial dimensions are validated against model patch constraints via `_validate_spatial_dimensions`, ensuring widths and heights conform to required multiples (e.g., multiples of 32 for TI2V-5B variants, reflecting the 16x VAE spatial scale combined with the 2x patch size) [invokeai/app/invocations/wan/wan_denoise.py:89-95]().

Sources: `invokeai/app/invocations/wan/wan_denoise.py`, `invokeai/app/invocations/wan/wan_video_denoise.py`

---

## 4. Quantization, Convrot, and FP8 Integration

Wan models support advanced quantization schemes, including ComfyUI `fp8_scaled` [invokeai/backend/model_manager/load/comfyui_state_dict_utils.py:27-55]() and `int8_tensorwise` + `convrot` [invokeai/backend/quantization/int8_convrot.py:1-48]().

Under the `int8_tensorwise` scheme, weights are stored as symmetric per-output-channel 8-bit integers alongside per-row scale factors [invokeai/backend/quantization/int8_convrot.py:9-15](). When `convrot` is enabled, weights are rotated along the input dimension prior to quantization using a normalized regular Hadamard matrix $H$ built from Kronecker powers of a $4 \times 4$ seed matrix [invokeai/backend/quantization/int8_convrot.py:16-24]().

Because $H$ is symmetric and orthonormal ($H = H^T$ and $H \cdot H = I$), un-rotation during dequantization is achieved via the identical grouped matrix multiplication operation [invokeai/backend/quantization/int8_convrot.py:20-24](). `Int8ConvrotLinear` manages this by maintaining int8 storage footprint in memory while materializing dequantized bfloat16 weights dynamically per forward pass, or dispatching to optimized integer matrix multiplication kernels when `int8_compute` is active [invokeai/backend/quantization/int8_convrot.py:26-36]().

Sources: `invokeai/backend/model_manager/load/comfyui_state_dict_utils.py`, `invokeai/backend/quantization/int8_convrot.py`

---

## 5. Frontend Video Widget & Workbench Integration

The webv2 workbench frontend exposes video generation parameters via dedicated feature modules. Parameter configuration, aspect ratio selection, guidance scales, frame counts, and model slot bindings are rendered through the video UI components [invokeai/frontend/webv2/src/features/video/ui/VideoConceptsSection.tsx]().

These settings map directly to backend invocation payloads, translating user interface states into executable graph structures containing `WanVideoDenoiseInvocation`, transformer selection slots (differentiating primary and low-noise expert assignments), and reference image conditioning connections.

Sources: `invokeai/frontend/webv2/src/features/video/ui/VideoConceptsSection.tsx`

---

# Page: Conditioning & Controls

# Conditioning & Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-2.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/z-image.mdx)
- [invokeai/backend/model_manager/load/model_loaders/qwen_image.py](invokeai/backend/model_manager/load/model_loaders/qwen_image.py)
- [invokeai/backend/model_manager/load/model_loaders/z_image.py](invokeai/backend/model_manager/load/model_loaders/z_image.py)
- [invokeai/backend/model_manager/starter_models/common.py](invokeai/backend/model_manager/starter_models/common.py)
- [invokeai/backend/quantization/nvfp4.py](invokeai/backend/quantization/nvfp4.py)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/familyGraph.ts](invokeai/frontend/webv2/src/features/generation/core/familyGraph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/pidGraph.ts](invokeai/frontend/webv2/src/features/generation/core/pidGraph.ts)
- [tests/backend/model_manager/load/test_qwen3_encoder_checkpoint_loader.py](tests/backend/model_manager/load/test_qwen3_encoder_checkpoint_loader.py)
- [tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py](tests/backend/model_manager/load/test_qwen_image_nvfp4_loader.py)

</details>



This wiki page covers the advanced conditioning and control mechanisms extending beyond text prompts in InvokeAI's generation pipeline. These include ControlNet and ControlNet-Union variants, IP-Adapter, FLUX Redux, regional guidance (both mask-based and structured layout prompts), HiDiffusion, DyPE (Dynamic Positional Encoding), and PiD (Pixel Diffusion) super-resolution decoding.

---

## 1. Overview & Control Types

InvokeAI manages multiple classes of conditioning controls across traditional and next-generation model families:

- **IP-Adapter & FLUX Redux**: Injects reference-image features into cross-attention or multimodal embedding streams.
- **ControlNet / ControlNet-Union**: Provides structural guidance (Canny, Depth, Pose, Tile, HED, MLSD) via multi-task union checkpoints across modern architectures like Qwen-Image, FLUX.2, and Z-Image.
- **T2I-Adapter**: Lightweight alternative for structural control via intrablock residual connections.
- **Regional Guidance**: Applies localized prompts, masks, or layout-based object bounding boxes.
- **Advanced Processing & Decode**: HiDiffusion, DyPE, and PiD decoders for scaled-resolution generation and attention shaping.

```mermaid
graph TD
    UserInputs["User Inputs & Widgets"] --> RegionalComp["Regional Guidance Compiler"]
    UserInputs --> ControlNetComp["ControlNet / Union Compiler"]
    UserInputs --> IPAdapterComp["IP-Adapter & Redux"]
    
    RegionalComp --> GraphContract["BackendGraphContract"]
    ControlNetComp --> GraphContract
    IPAdapterComp --> GraphContract
    
    GraphContract --> DenoiseNode["Denoise Invocations"]
    DenoiseNode --> PidDecode["PiD / Standard VAE Decode"]
```

**Control Integration Architecture**

Sources: [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:1-62](), [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:1-55]()

---

## 2. Control Configurations & Data Structures

The conditioning pipeline relies on structured Python and TypeScript data contracts to pass control tensors and configurations into the execution graph.

| Data Structure / Class | Purpose | Key Attributes / Fields |
|------------------------|---------|-------------------------|
| `TextConditioningData` | Prompt text conditioning | `uncond_text`, `cond_text`, `guidance_scale` |
| `IPAdapterData` | IP-Adapter configuration | `ip_adapter_model`, `ip_adapter_conditioning`, `target_blocks` |
| `ControlNetData` | ControlNet configuration | `model`, `image_tensor`, `weight`, `control_mode` |
| `T2IAdapterData` | T2I-Adapter configuration | `adapter_state`, `weight`, `begin_step_percent` |

```mermaid
graph TD
    IPAdapterInvocation["IPAdapterInvocation"] --> IPAdapterField["IPAdapterField"]
    IPAdapterField --> IPAdapterData["IPAdapterData"]
    
    ReferenceImage["Reference Image"] --> CLIPVisionEncoder["CLIP Vision Encoder"]
    CLIPVisionEncoder --> ImageEmbeddings["Image Embeddings"]
    ImageEmbeddings --> IPAdapterConditioningInfo["IPAdapterConditioningInfo"]
    
    IPAdapterConditioningInfo --> IPAdapterData
    IPAdapterModel["IP-Adapter Model"] --> IPAdapterData
    
    IPAdapterData --> CustomAttnProcessor2_0["CustomAttnProcessor2_0"]
    CustomAttnProcessor2_0 --> UNetAttention["UNet / Transformer Cross-Attention"]
```

**IP-Adapter Data Flow**

Sources: [invokeai/backend/model_manager/starter_models/common.py:18-35](), [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image.mdx:20-62]()

---

## 3. Regional Guidance & Structured Layouts

Regional guidance supports two distinct modes depending on model capabilities: **Mask-based** regional conditioning (for SD 1.x/2.x, SDXL, FLUX, FLUX.2, Krea-2, Z-Image, Anima) and **Layout-based** structured prompts (for MOSS-Image, Ideogram 4, and FLUX.3).

```mermaid
graph LR
    RegionalInput["Regional Input / Boxes"] --> ModeCheck{{"Check Base Mode"}}
    ModeCheck -->|Masks| MaskProcessor["Masked Conditioning Collector"]
    ModeCheck -->|Layout| LayoutProcessor["Structured Layout Box Table"]
    
    MaskProcessor --> DenoiseLatents["Denoise Latents Node"]
    LayoutProcessor --> DenoiseLatents
```

**Regional Guidance Processing Flow**

Key support rules and definitions are managed in the frontend canvas compiler:
- **Mask-based bases** (`sd-1`, `sdxl`, `flux`, `z-image`, etc.) combine regional positive prompts and optional regional negatives via conditioning collectors [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:16-52]().
- **Layout-based bases** (`moss-image`, `ideogram-4`, `flux3`) interpret regions as structured bounding boxes with specific semantic roles (`object`, `character`, `text`) [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:18-77]().

Sources: [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:1-110](), [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:46-61]()

---

## 4. Advanced Decodes: PiD Super-Resolution, HiDiffusion & DyPE

Specialized decoders and attention modifiers handle high-resolution rendering and artifact mitigation:

- **PiD (Pixel Diffusion Decoder)**: A diffusion-based super-resolution decode path that conditions on Gemma-2-2b-it caption embeddings to decode at 4× generation resolution. Canvas compilation restricts PiD to Text-to-Image and Image-to-Image modes with scale-before-processing disabled [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:104-120]().
- **HiDiffusion & DyPE**: Dynamically adjust positional encodings and attention resolution steps to prevent repetition and grid artifacts during large-format or multi-subject generations.

```mermaid
graph TD
    LatentsOutput["Generated Latents"] --> PidCheck{{"PiD Decode Active?"}}
    PidCheck -->|Yes| GemmaEncoder["Gemma-2-2b-it Caption Embeddings"]
    GemmaEncoder --> PidDecoder["Pixel Diffusion Decoder (4x)"]
    PidCheck -->|No| StandardVAE["Standard VAE Decode"]
    
    PidDecoder --> FinalImage["Final High-Res Image"]
    StandardVAE --> FinalImage
```

**PiD Super-Resolution Decode Flow**

Sources: [invokeai/backend/model_manager/starter_models/common.py:113-120](), [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:104-120]()

---

## 5. Pipeline Integration & Attention Processing

The execution engine coordinates conditioning layers via custom attention processors (`CustomAttnProcessor2_0`) that evaluate text cross-attention, IP-Adapter injections, and regional masks in a unified forward pass.

```mermaid
sequenceDiagram
    participant Pipeline as "Generation Pipeline"
    participant ControlNet as "ControlNet / Union Models"
    participant UNetTransformer as "UNet / DiT Transformer"
    participant AttnProcessor as "CustomAttnProcessor2_0"
    
    Pipeline->>ControlNet: Forward pass with control image & weights
    ControlNet->>Pipeline: Return down/mid residual features
    Pipeline->>UNetTransformer: Forward pass with residuals & IP-Adapter data
    UNetTransformer->>AttnProcessor: Execute cross-attention & regional masking
    AttnProcessor->>UNetTransformer: Return combined attention output
    UNetTransformer->>Pipeline: Return conditioned noise predictions
```

**Conditioning Integration Sequence**

Sources: [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:80-88](), [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:80-110]()

---

# Page: Generation Feature & Graph Compilation

# Generation Feature & Graph Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)

</details>



This wiki page covers the architecture of how user settings configured in the frontend web workbench are transformed into executable backend invocation graphs. It bridges the gap between reactive UI parameters and the graph execution runtime.

For detailed technical implementations, refer to the following child pages:
- [Graph Builders & Generation Policies](#6.1) — covers `compileGenerateGraph`, family-specific builders, `BackendGraphContract`, slot policies, validation issues, and graph coverage snapshot tests.
- [Canvas Graph Compilation](#6.2) — covers `compileCanvasGraph` for img2img, inpaint, outpaint, control layers, regional guidance, and PiD graph paths.
- [Generation UI & Parameter Controls](#6.3) — covers the generate settings form, components/concepts/advanced sections, aspect ratio picker, upscale widget, and metadata recall.

---

## Big Picture: From UI Settings to Backend Graphs

The generation pipeline translates declarative user configurations (`GenerateSettings`) into a strongly-typed graph of backend invocation nodes (`BackendGraphContract`) via deterministic compilation functions (`compileGenerateGraph`) defined in `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70]().

Title: "Generation Compilation Pipeline"
```mermaid
graph TD
    UI[""User Workbench UI (GenerateSettingsForm.browser.test.tsx)""] -->| "Settings & Models" | Settings[""Settings Normalization (settings.ts)""]
    Settings -->| "Validated State" | Policies[""Generation Policies (baseGenerationPolicies.ts)""]
    Policies -->| "Base Capabilities" | Compiler[""Graph Compiler (compileGenerateGraph in graph.ts)""]
    Compiler -->| "Backend Contract" | Contract[""BackendGraphContract (generateGraphNodeTypes.json)""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-40`, `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:1-30`

---

## 6.1. Graph Builders & Generation Policies

The core generation pipeline relies on strict settings validation, architectural capabilities mapping, and model compatibility checks before constructing graphs. Policies dictate which model variants, schedulers, and component slots are legally combinable.

For detailed information on family-specific graph builders, `BackendGraphContract`, component slot validation, and snapshot testing (`generateGraphNodeTypes.json`), see [Graph Builders & Generation Policies](#6.1).

Title: "Graph Compilation and Policy Architecture"
```mermaid
graph TD
    SettingsInput[""GenerateSettings (settings.ts)""] -->| "sanitizeGenerateSettings()" | Normalized[""Normalized Settings""]
    Normalized -->| "isSupportedGenerateModel()" | PolicyCheck[""baseGenerationPolicies.ts""]
    PolicyCheck -->| "getFamilyGraphBuilder()" | Compiler[""compileGenerateGraph (graph.ts)""]
    Compiler -->| "addNode() / addEdge()" | GraphContract[""BackendGraphContract""]
    GraphContract -->| "Snapshot Validation" | Snapshot[""generateGraphNodeTypes.json""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-70`, `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:1-65`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-50`, `invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json:1-10`

---

## 6.2. Canvas Graph Compilation

When operating on the canvas workbench rather than standard text-to-image/image-to-image tabs, graph compilation expands to handle bounding boxes, regional guidance nodes, control layers, and super-resolution decoders (`PiD`).

For detailed breakdowns of `compileCanvasGraph`, inpainting/outpainting latent slicing, control layer stacking, and PiD decode pipelines, see [Canvas Graph Compilation](#6.2).

Title: "Canvas Graph Compilation Flow"
```mermaid
graph TD
    CanvasInput[""Canvas State & Bounding Box (compileCanvasGraph.test.ts)""] -->| "compileCanvasGraph()" | CanvasCompiler[""Canvas Graph Compiler""]
    CanvasCompiler -->| "addControlLayers()" | ControlLayerNode[""Control Layer Nodes""]
    CanvasCompiler -->| "addRegionalGuidance()" | RegionalNode[""Regional Guidance Nodes""]
    CanvasCompiler -->| "addPidDecode()" | PidNode[""PiD Super-Resolution Decode""]
    ControlLayerNode --> FinalCanvasGraph[""BackendGraphContract for Canvas""]
    RegionalNode --> FinalCanvasGraph
    PidNode --> FinalCanvasGraph
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts:1-35`

---

## 6.3. Generation UI & Parameter Controls

The user-facing generation interface is composed of modular React components responsible for capturing prompt text, dimensions, aspect ratios, component selections, LoRA weights, and advanced samplers. It also supports metadata image recall, injecting past generation parameters back into active workbench states.

For detailed descriptions of the settings form, component architecture, aspect ratio selection logic, upscale widgets, and metadata hydration, see [Generation UI & Parameter Controls](#6.3).

Title: "UI Parameter Management and Recall"
```mermaid
graph TD
    UserAction[""User Input / Metadata Drop (GenerateSettingsForm.browser.test.tsx)""] -->| "Dispatch Action" | SettingsStore[""Generation Settings State (settings.ts)""]
    SettingsStore -->| "Normalize Settings" | FormView[""GenerateWidgetView / GenerateSettingsForm""]
    FormView -->| "Parameter Binding" | AspectPicker[""Aspect Ratio & Dimension Fields""]
    FormView -->| "Component Selection" | ComponentSection[""GenerateComponentsSection""]
    FormView -->| "Recall Metadata" | Hydration[""Image Metadata Parser""]
```
Sources: `invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx:1-30`, `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-50`

---

# Page: Graph Builders & Generation Policies

# Graph Builders & Generation Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/sdxl.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/sdxl.mdx)
- [docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx](docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graphCoverage.test.ts](invokeai/frontend/webv2/src/features/generation/core/graphCoverage.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/settings.ts](invokeai/frontend/webv2/src/features/generation/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json](invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/upscale/core/graph.ts](invokeai/frontend/webv2/src/features/upscale/core/graph.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/settings.ts](invokeai/frontend/webv2/src/features/upscale/core/settings.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts](invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.test.ts](invokeai/frontend/webv2/src/workbench/invocation.test.ts)
- [tests/app/invocations/test_frontend_graph_node_types.py](tests/app/invocations/test_frontend_graph_node_types.py)

</details>



## Purpose and Scope

This page documents how the `webv2` React workbench frontend transforms user generation parameters, model selections, and component slots into executable invocation graphs (`BackendGraphContract`) via `compileGenerateGraph`. It covers family-specific generation builders, component compatibility policies, parameter normalization routines, runtime validation issues, and the end-to-end graph coverage test suites that synchronize frontend compiler snapshots with the Python backend invocation registry.

Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-20` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-20](), `tests/app/invocations/test_frontend_graph_node_types.py:1-20` [tests/app/invocations/test_frontend_graph_node_types.py:1-20]()

---

## 1. Core Compilation Engine: `compileGenerateGraph` & `BackendGraphContract`

The graph compilation pipeline begins when the frontend execution layer invokes `compileGenerateGraph()`. This function accepts `GenerateSettings`, a main model configuration, a destination context, and environment options, returning a `CompiledGenerateGraph` object that houses the structural `backendGraph` (`BackendGraphContract`).

The `BackendGraphContract` represents the directed acyclic graph (DAG) submitted to the FastAPI backend session queue. It contains a dictionary of `nodes` (keyed by node ID) and an array of `edges` connecting output fields of source nodes to input fields of destination nodes.

```mermaid
graph TD
    sub5[""GenerateSettings Form Action""] --> sub4[""compileGenerateGraph()""]
    sub4 --> sub3[""Family Dispatcher""]
    sub3 --> sub2[""addNode() / addEdge()""]
    sub2 --> sub1[""BackendGraphContract""]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for graph compilation.*

Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-68` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-68](), `invokeai/frontend/webv2/src/features/generation/core/graph.test.ts:175-186` [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts:175-186]()

---

## 2. Family Builders & Component Slot Policies

Different model architectures (e.g., Stable Diffusion 1.5/2, SDXL, SD3, FLUX.1/2/3, Qwen-Image, Z-Image, Anima, and MOSS-Image) require distinct graph topologies. The compiler routes settings to family-specific builders based on the model's `base` taxonomy field.

### Component Slot Resolution
For modular pipelines (such as Diffusers or standalone component configurations), optional components like text encoders (T5, CLIP, Mistral, Qwen3) and VAEs are validated and attached through compatibility filters.

```mermaid
graph TD
    M[""MainModelConfig""] --> F[""Model Base Taxonomy""]
    F -->|sd-1 / sd-2| SD1[""SD1/2 Builder""]
    F -->|sdxl| SDXL[""SDXL Builder & Refiner""]
    F -->|flux| FLUX[""FLUX.1 Transformer & Encoders""]
    F -->|flux2| FLUX2[""FLUX.2 / Klein Pipeline""]
    F -->|qwen-image| QWEN[""Qwen-Image / 2.1 Latents""]
    
    sub5[""getCompatibleDiffusersComponentSource()""] --> M
    sub4[""isVaeCompatibleWithGenerateModel()""] --> M

    classDef default stroke:#000,fill:none;
```
*Figure 2: Model family resolution and component slot selection flow.*

| Component Slot | Target Architecture | Compatibility Check Function | Node Type Produced |
| --- | --- | --- | --- |
| `vae` | All bases | `isVaeCompatibleWithGenerateModel` [invokeai/frontend/webv2/src/features/generation/core/componentCompatibility.ts:1-62]() | `vae_decode`, `flux2_vae_decode`, etc. |
| `t5_encoder` | FLUX, SD3 | `isCompatibleDiffusersComponentSource` [invokeai/frontend/webv2/src/features/generation/core/componentCompatibility.ts:1-62]() | `flux_text_encoder`, `sd3_text_encoder` |
| `ip_adapter` | SD1, SDXL, FLUX | `isStrengthOnlyIPAdapterBase` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:28-30]() | `ip_adapter`, `flux_ip_adapter` |
| `flux_redux` | FLUX | `getEnabledReferenceImages` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:184-197]() | `flux_redux` |

Sources: `invokeai/frontend/webv2/src/features/generation/core/graph.ts:76-197` [invokeai/frontend/webv2/src/features/generation/core/graph.ts:76-197](), `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:35-64` [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:35-64]()

---

## 3. Generation Policies & Parameter Normalization

Generation policies enforce constraints on sizing, schedulers, and inference steps per architecture. The module `baseGenerationPolicies.ts` coordinates default generation configurations retrieved from the backend capability tables.

### Schedulers and Dimensions
- **Schedulers**: Families restrict valid sampling algorithms. Flow-based models (FLUX, Qwen-Image) support specialized flow schedulers (`SCHEDULER_OPTIONS`, `FLOW_SCHEDULER_OPTIONS`) [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:133-208]().
- **Grid Alignment**: Dimensions are clamped and aligned to architecture-specific grids (e.g., 8px for SD1/SDXL, 16px for FLUX, 32px for CogView4) via `getGenerationDimensions` [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:25-34]().

```typescript
// Example normalization routine from settings.ts
export const normalizeGenerateSettings = (
  values: Partial<Record<keyof GenerateSettings, unknown>>,
  model: GenerateModelConfig
): GenerateSettings => {
  // Clamps steps, cfgScale, dimensions, and seed ranges
  // ...
};
```
Sources: `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:133-208` [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:133-208](), `invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-49` [invokeai/frontend/webv2/src/features/generation/core/settings.ts:1-49]()

---

## 4. Validation Issues & Fix Patches

Before compilation or queue submission, `getGenerationValidationIssues()` evaluates current settings against model capabilities. It returns an array of `GenerationIssue` objects representing missing components, unsupported model switches, or invalid parameter combinations.

- **Issue Detection**: Functions like `getGenerationModelAvailabilityReasons()` and `getGenerationValidationReasons()` identify missing VAEs or incompatible LoRAs.
- **Fix Patches**: Each issue exposes a fix patch via `getGenerationIssueFixPatch()` that automatically adjusts workbench settings when applied [invokeai/frontend/webv2/src/features/generation/settings.ts:85-91]().

Sources: `invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:25-57` [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:25-57](), `invokeai/frontend/webv2/src/features/generation/settings.ts:85-91` [invokeai/frontend/webv2/src/features/generation/settings.ts:85-91]()

---

## 5. Graph Coverage Snapshot Tests & Python Backend Verification

To prevent drift between frontend graph generation and backend invocation registration, InvokeAI utilizes a dual test strategy combining Vitest snapshot tests and pytest validation.

1. **Frontend Coverage**: `graphCoverage.test.ts` compiles graphs for every supported base model and writes the resulting node types, edge fields, and literal inputs into snapshot JSON files such as `generateGraphNodeTypes.json` [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json:1-25]().
2. **Backend Validation**: `test_frontend_graph_node_types.py` loads these JSON contracts and verifies every node type against the live backend `InvocationRegistry`, ensuring connection types are compatible and all fields exist on the target invocation classes [tests/app/invocations/test_frontend_graph_node_types.py:1-100]().

```mermaid
graph TD
    TS[""graphCoverage.test.ts""] -->|writes| JSON[""generateGraphNodeTypes.json""]
    JSON -->|reads| PY[""test_frontend_graph_node_types.py""]
    PY -->|queries| REG[""InvocationRegistry""]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Graph coverage contract verification pipeline between frontend and backend tests.*

Sources: `tests/app/invocations/test_frontend_graph_node_types.py:1-100` [tests/app/invocations/test_frontend_graph_node_types.py:1-100](), `invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json:1-25` [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json:1-25]()

---

# Page: Canvas Graph Compilation

# Canvas Graph Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/familyGraph.ts](invokeai/frontend/webv2/src/features/generation/core/familyGraph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/pidGraph.ts](invokeai/frontend/webv2/src/features/generation/core/pidGraph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)

</details>



## Purpose and Scope

This page documents the technical implementation of canvas graph compilation in InvokeAI, driven primarily by `compileCanvasGraph` (`[invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts]()`). The canvas graph compilation pipeline translates browser-side canvas workspace state—including cropping bboxes, compositing images, inpaint/outpaint masks, control layers, regional guidance masks/layouts, and super-resolution PiD (Pixel-in-Latent/Diffusion) decoders—into an executable backend graph contract (`BackendGraphContract`) [/[invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:1-5]()].

---

## Canvas Compilation Architecture & Data Flow

The compilation process accepts a `CompileCanvasGraphInput` object containing editing mode (`txt2img`, `img2img`, `inpaint`, `outpaint`), bounding box geometries (`Rect`), base model configurations, and auxiliary layer configurations. It resolves processing dimensions through `resolveCanvasProcessingSize`, merges control and regional inputs, and constructs family-specific denoising graphs.

```mermaid
graph TD
    Input[""CompileCanvasGraphInput""] --> Validate[""getCanvasValidationReasons()""]
    Validate --> Size[""resolveCanvasProcessingSize()""]
    Size --> BaseBuild[""getFamilyGraphBuilder()""]
    BaseBuild --> Control[""addControlLayers()""]
    Control --> Regional[""addRegionalGuidance()""]
    Regional --> Pid[""addPidDecode()""]
    Pid --> Contract[""toGraphContract()""]

    style Input fill:#fff,stroke:#000,stroke-width:1px
    style Validate fill:#fff,stroke:#000,stroke-width:1px
    style Size fill:#fff,stroke:#000,stroke-width:1px
    style BaseBuild fill:#fff,stroke:#000,stroke-width:1px
    style Control fill:#fff,stroke:#000,stroke-width:1px
    style Regional fill:#fff,stroke:#000,stroke-width:1px
    style Pid fill:#fff,stroke:#000,stroke-width:1px
    style Contract fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:1-61]()`

---

## Image Processing, Resizing, and Denoising Schedules

Canvas editing modes modify how input tensors enter the latent space. For `img2img`, `inpaint`, and `outpaint`, the source composite image is encoded using architecture-specific VAE encode nodes (e.g., `i2l`, `flux2_vae_encode`, `qwen_image_i2l`). 

Denoising schedules are dynamically adjusted based on strength and base architecture via `canvasDenoisingStart`:

```mermaid
graph TD
    CheckModel[""model.base & variant check""] -->|FLUX Fill| Zero[""Return 0 (no start offset)""]
    CheckModel -->|SD-3 / FLUX / FLUX.2 / FLUX.3 / MOSS| Optimized[""1 - strength ^ 0.2""]
    CheckModel -->|Standard SD / Others| Linear[""1 - strength""]

    style CheckModel fill:#fff,stroke:#000,stroke-width:1px
    style Zero fill:#fff,stroke:#000,stroke-width:1px
    style Optimized fill:#fff,stroke:#000,stroke-width:1px
    style Linear fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:66-87]()`

---

## Control Layers & Compositing

Control layers and inpainting sources are integrated into the compilation graph through `addControlLayers`. Depending on whether the base architecture utilizes mask conditioning or structured layout prompts, control frames and adjustments are routed via collector nodes.

| Function / Module | Target Role | Description |
| :--- | :--- | :--- |
| `addControlLayers` | `[invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts]()` | Injects control net and ControlNet-LLLite modules into the graph topology. |
| `getOrAddLliteCollector` | `[invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts]()` | Manages node collection seams for ControlNet-LLLite features. |
| `CanvasInpaintSources` | `[invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts]()` | Bundles composite images and alpha/keep masks for inpaint routines. |

Sources: `[invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.ts:46-47](), [invokeai/frontend/webv2/src/features/generation/core/canvas/addControlLayers.ts:1-50]()`

---

## Regional Guidance Integration

Regional guidance allows localized text prompts and masks across supported architecture bases. The compiler distinguishes between **mask-based** regional guidance (`MaskRegionalGuidanceBase`) and **layout-based** regional guidance (`LayoutRegionalGuidanceBase`).

```mermaid
graph TD
    RegInput[""RegionalGuidanceInput""] --> SupportCheck[""getRegionalGuidanceSupport()""]
    SupportCheck -->|Mask Mode| MaskBranch[""addRegionalGuidance (Masks + Negative Prompts)""]
    SupportCheck -->|Layout Mode| LayoutBranch[""addRegionalGuidance (Layout Boxes + Roles)""]
    MaskBranch --> Collector[""Collection Seam Wire""]
    LayoutBranch --> Collector

    style RegInput fill:#fff,stroke:#000,stroke-width:1px
    style SupportCheck fill:#fff,stroke:#000,stroke-width:1px
    style MaskBranch fill:#fff,stroke:#000,stroke-width:1px
    style LayoutBranch fill:#fff,stroke:#000,stroke-width:1px
    style Collector fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[invokeai/frontend/webv2/src/features/generation/core/canvas/addRegionalGuidance.ts:1-128]()`

---

## PiD Graph Paths & Super-Resolution

When PiD super-resolution decoding is enabled via `shouldUsePidDecode`, standard VAE decoding nodes are bypassed in favor of caption-conditioned PiD decode paths (`pidGraph.ts`).

```mermaid
graph TD
    Denoise[""denoise node""] --> CheckPid[""shouldUsePidDecode()""]
    CheckPid -->|Active| PidDec[""addPidDecode()""]
    PidDec --> LoaderGemma[""gemma2_encoder_loader""]
    PidDec --> LoaderPid[""pid_decoder_loader""]
    PidDec --> ModeCheck{pidMode}
    ModeCheck -->|native| OutputNative[""canvas_output (4x scale)""]
    ModeCheck -->|fit| OutputFit[""img_resize to requested width/height""]

    style Denoise fill:#fff,stroke:#000,stroke-width:1px
    style CheckPid fill:#fff,stroke:#000,stroke-width:1px
    style PidDec fill:#fff,stroke:#000,stroke-width:1px
    style LoaderGemma fill:#fff,stroke:#000,stroke-width:1px
    style LoaderPid fill:#fff,stroke:#000,stroke-width:1px
    style ModeCheck fill:#fff,stroke:#000,stroke-width:1px
    style OutputNative fill:#fff,stroke:#000,stroke-width:1px
    style OutputFit fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[invokeai/frontend/webv2/src/features/generation/core/pidGraph.ts:47-149]()`

---

# Page: Generation UI & Parameter Controls

# Generation UI & Parameter Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/src/features/generation/core/componentCompatibility.ts](invokeai/frontend/webv2/src/features/generation/core/componentCompatibility.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graphCoverage.testing.ts](invokeai/frontend/webv2/src/features/generation/core/graphCoverage.testing.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateConceptsSection.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateConceptsSection.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerationUiContext.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerationUiContext.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx](invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.browser.test.tsx](invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx](invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx)
- [invokeai/frontend/webv2/src/features/models/ui/detail/DefaultSettingsSection.tsx](invokeai/frontend/webv2/src/features/models/ui/detail/DefaultSettingsSection.tsx)
- [invokeai/frontend/webv2/src/features/upscale/ui/UpscaleWidgetView.tsx](invokeai/frontend/webv2/src/features/upscale/ui/UpscaleWidgetView.tsx)
- [invokeai/frontend/webv2/src/features/video/ui/VideoComponentsSection.tsx](invokeai/frontend/webv2/src/features/video/ui/VideoComponentsSection.tsx)
- [invokeai/frontend/webv2/src/features/video/ui/VideoWidgetView.tsx](invokeai/frontend/webv2/src/features/video/ui/VideoWidgetView.tsx)
- [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.test.ts](invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.test.ts)
- [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts](invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts)
- [invokeai/frontend/webv2/src/workbench/image-actions/imageRecallContract.test.ts](invokeai/frontend/webv2/src/workbench/image-actions/imageRecallContract.test.ts)

</details>



## Purpose and Scope

This page covers the Generation UI and parameter control systems in the `webv2` React application (`invokeai/frontend/webv2/src/features/generation/ui/`) [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx:1-36](). It details the architecture of the settings form, accordion sections (Components, Advanced, Concepts), specialized widgets like the `AspectRatioPicker` [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:1-87](), taxonomic model selection (`ModelSelect`) [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:99-139](), and image metadata recall (`imageRecall.ts`) [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts:1-70]().

---

## 1. Generation UI Architecture & Form State

The generation workbench is structured around reactive draft stores, debounced commit handlers, and modular collapsible sections. Settings are maintained via projected external stores (`GenerateDraft`) that isolate rapid keystrokes or slider drags from triggering global re-renders.

```mermaid
graph TD
    subgraph "Code Entity Space"
        UI["GenerateWidgetValues"]
        DRAFT["GenerateDraft"]
        PICK_SETTINGS["pickGenerateSettings"]
        COMMIT["onCommit(patch)"]
    end
    
    subgraph "Natural Language UI Sections"
        COMPONENTS["GenerateComponentsSection"]
        ADVANCED["GenerateAdvancedFields"]
        ASPECT["AspectRatioPicker"]
    end
    
    COMPONENTS -->|Reads Selected Settings| PICK_SETTINGS
    ADVANCED -->|Reads Advanced Values| PICK_SETTINGS
    PICK_SETTINGS --> DRAFT
    DRAFT -->|Subscribe State| UI
    ASPECT -->|Commits Aspect Ratio| COMMIT
    COMPONENTS -->|Patches Slot Values| COMMIT
    ADVANCED -->|Patches Flags/Scrubbers| COMMIT
```
Sources: [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx:26-65](), [invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx:29-75]()

---

## 2. Component Selection & Model Select Integration

The `GenerateComponentsSection` manages sub-models, text encoders, VAEs, and adapter weights based on architectural policies [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx:149-172](). It delegates picker interactions to `ModelSelect` [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx:129-142]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MODEL_SELECT["ModelSelect.tsx"]
        COMPONENTS_SEC["GenerateComponentsSection.tsx"]
        POLICY["getComponentSectionPolicy()"]
        SLOT_POLICY["ComponentSlotPolicy"]
    end
    
    subgraph "UI Flow"
        USER_PICK["User Selects Component Model"]
        FILTER_EVAL["slot.filter(candidate, ctx)"]
        COMMIT_VAL["commitSlotValue(slot, model)"]
    end
    
    COMPONENTS_SEC --> POLICY
    POLICY --> SLOT_POLICY
    SLOT_POLICY --> MODEL_SELECT
    MODEL_SELECT -->|Applies Filter| FILTER_EVAL
    MODEL_SELECT -->|Changes Model| USER_PICK
    USER_PICK --> COMMIT_VAL
```
Sources: [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:99-139](), [invokeai/frontend/webv2/src/features/generation/ui/GenerateComponentsSection.tsx:5-10,98-147]()

The `ModelSelect` component supports lazy loading of related model keys, filtering by taxonomy type (`ModelTaxonomyType`), and installer integration when no compatible models are present [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:57-139]().

Sources: [invokeai/frontend/webv2/src/features/models/ui/components/ModelSelect.tsx:57-174]()

---

## 3. Aspect Ratio Picker & Dimension Controls

The `AspectRatioPicker` widget provides preset grid selections, custom ratio inputs, and a persistent lock toggle (`AspectRatioPickerFullProps` vs `AspectRatioPickerFixedProps`) [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:64-87]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        PICKER_VIEW["AspectRatioPicker.tsx"]
        CALC_SIZE["calculateNewSize()"]
        PRESETS_PORT["AspectRatioPresetsPort"]
    end
    
    subgraph "Interaction Flow"
        CLICK_TRIGGER["Click Aspect Ratio Trigger"]
        GRID_NAV["Keyboard/Mouse Grid Navigation"]
        RATIO_SELECT["Select Ratio or Custom Input"]
        DIM_UPDATE["Compute New Dimensions"]
    end
    
    PICKER_VIEW --> CLICK_TRIGGER
    CLICK_TRIGGER --> GRID_NAV
    GRID_NAV --> RATIO_SELECT
    RATIO_SELECT --> CALC_SIZE
    PRESETS_PORT -->|Saves Custom Ratios| PICKER_VIEW
```
Sources: [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:57-87](), [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.browser.test.tsx:45-90]()

| Property / Handler | Type | Role |
|---|---|---|
| `currentSize` | `Size` (`width`, `height`) | Live dimensions for Free thumbnail preview and Add form prefill [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:66]() |
| `lockedRatio` | `number \| null` | The ratio held by the lock, or `null` when unlocked (Free) [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:68]() |
| `presets` | `AspectRatioPresetsPort` | Storage port for saving, updating, and removing custom ratio presets [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:69]() |
| `getSizeForRatio` | `(ratio: number) => Size` | Computes target sizing for a given aspect ratio [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:71]() |

Sources: [invokeai/frontend/webv2/src/features/generation/ui/shared/AspectRatioPicker.tsx:57-87]()

---

## 4. Advanced Parameters & Policies

The `GenerateAdvancedFields` component renders granular settings such as `cfgRescaleMultiplier`, HiDiffusion ratios, `pidMode` options (`fit`/`native`/`off`), and `qwenImageEncoderQuantization` [invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx:57-75]().

```mermaid
graph LR
    subgraph "Advanced Settings Group"
        ADV_FIELDS["GenerateAdvancedFields.tsx"]
        HIDIF["HiDiffusion T1/T2 Ratios"]
        PID["PID Mode & Steps"]
        QUANT["Qwen Image Encoder Quantization"]
        VAE_PREC["VAE Precision (FP16/FP32)"]
    end
    
    ADV_FIELDS --> HIDIF
    ADV_FIELDS --> PID
    ADV_FIELDS --> QUANT
    ADV_FIELDS --> VAE_PREC
```
Sources: [invokeai/frontend/webv2/src/features/generation/ui/GenerateAdvancedFields.tsx:44-75]()

---

## 5. Image Metadata Recall into Settings

Image recall allows users to load configuration values stored inside generated image metadata (`CoreMetadataInvocation`) back into the generation settings form [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts:1-70]().

```mermaid
graph TD
    subgraph "Metadata Recall System"
        GALLERY_IMAGE["GalleryImage & Metadata"]
        RECALL_MOD["imageRecall.ts"]
        CAPABILITIES["ImageRecallCapabilities"]
        BUILD_SETTINGS["buildImageRecallSettings()"]
        WIDGET_VALUES["GenerateWidgetValues"]
    end
    
    GALLERY_IMAGE -->|Extract JSON Metadata| RECALL_MOD
    RECALL_MOD --> CAPABILITIES
    RECALL_MOD --> BUILD_SETTINGS
    BUILD_SETTINGS --> WIDGET_VALUES
```
Sources: [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts:71-145](), [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.test.ts:27-33]()

The recall pipeline validates model compatibility, matches recorded LoRAs and VAEs against the active catalog, and restores prompts, seeds, and dimensions according to the `ImageRecallKind` specification (`all`, `remix`, `prompts`, `seed`, `dimensions`, `clipSkip`) [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts:80-125]().

Sources: [invokeai/frontend/webv2/src/workbench/image-actions/imageRecall.ts:1-125](), [invokeai/frontend/webv2/src/workbench/image-actions/imageRecallContract.test.ts:1-68]()

---

# Page: Canvas System

# Canvas System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



The Canvas System provides InvokeAI's webv2 interactive image editing and manipulation workspace through a high-performance, React-free engine core bridged to React widgets via external store hooks. It enables users to create, edit, and organize visual content across multiple stack forests—including raster layers, control layers, inpaint masks, and regional guidance—while maintaining strict pixel ownership, transactional concurrency controls, and a robust capabilities API.

This is a PARENT page. For detailed technical specifications, refer to the child pages:
- [Canvas Engine Internals](#7.1) — Engine architecture, document model and index, controllers, history, budgets, and external-store hooks.
- [Canvas Widgets, Tools & Hotkeys](#7.2) — `CanvasWidgetView`, tool options and geometry form, selection edits, canvas hotkey commands.
- [Layers Panel & Layer Commands](#7.3) — `LayersTree`, layer/group context menus, adjustment settings, layer commands and context actions, layer editor panes.

## Core Architecture & Ownership Invariant

The canvas engine separates state persistence and React rendering from pixel and geometry mutations. The Workbench reducer owns serializable canvas contracts, while each active project owns an isolated engine instance managing decoded pixels, rendering, interaction state, and history.

Canvas mutations are explicitly project-addressed via `CanvasProjectMutation` envelopes processed through `CanvasProjectMutationPort` (`[invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md]()`). External engine stores are adapted to React components using specialized hooks in `engineStoreHooks.ts` to preserve the engine's React-free boundary (`[invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts]()`).

```mermaid
graph TB
    subgraph "React Workspace"
        UI["LayersTree / Tool Widgets"]
        Hooks["engineStoreHooks.ts"]
    end
    
    subgraph "Engine Core Boundary"
        Engine["CanvasEngine (engine.ts)"]
        Port["CanvasProjectMutationPort"]
        Index["documentIndex.ts"]
        Model["documentModel.ts"]
    end
    
    subgraph "Redux State Layer"
        Reducer["Workbench Reducer"]
        Project["Project Contracts"]
    end
    
    UI --> Hooks
    Hooks --> Engine
    Engine --> Port
    Port --> Reducer
    Reducer --> Project
    Engine --> Index
    Index --> Model
```

**Sources:** [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md:1-35](), [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts:1-43]()

## Capabilities and Guarded Mutations

The canvas system exposes its features through a strongly typed capabilities API (`capabilities.ts`). Operations such as layer filtering, control derivation, and mask modifications are governed by transactional guards (`LayerExportGuard`, `ControlDetectionGuard`) that ensure operations abort safely if layers become stale, locked, or busy during concurrent user edits or background tasks (`[invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts]()`).

```mermaid
graph LR
    subgraph "Capabilities API"
        Cap["CanvasEngine Capabilities"]
        Derivation["CanvasControlDerivationCapability"]
        Filter["CommitRasterFilterOptions"]
        Guard["LayerExportGuard"]
    end
    
    subgraph "Controllers"
        ControlCtl["ControlDerivationController"]
        FilterCtl["FilterResultController"]
        RasterExp["RasterExportController"]
    end
    
    Cap --> Derivation
    Cap --> Filter
    Derivation --> ControlCtl
    Filter --> FilterCtl
    Guard --> RasterExp
```

**Sources:** [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts:65-111]()

## Child Pages

For comprehensive documentation on specific sub-systems, refer to:
1. **[Canvas Engine Internals](#7.1)** — Deep dive into `CanvasDocumentContractV3`, stack forests (`raster`, `control`, `regional_guidance`, `inpaint_mask`), incremental document indexing, and transaction budgets.
2. **[Canvas Widgets, Tools & Hotkeys](#7.2)** — Details on `CanvasWidgetView`, tool options (brush, eraser, marquee, lasso, gradient, text, shape), selection operations, and hotkey command routing.
3. **[Layers Panel & Layer Commands](#7.3)** — Documentation for `LayersTree`, context actions, adjustment properties, and layer editor panes.

---

# Page: Canvas Engine Internals

# Canvas Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/layerMutationController.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/layerMutationController.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.budget.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.budget.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/document-model/documentModel.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engine.heldAssets.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engine.heldAssets.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engine.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engine.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-operations/layerRestoreHistory.test.ts](invokeai/frontend/webv2/src/workbench/canvas-operations/layerRestoreHistory.test.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



This page covers the architecture and internal implementation of the InvokeAI v7 canvas engine (`src/workbench/canvas-engine/`). It details the engine architecture, ownership invariants, the v3 document model and caching index, controllers (editing, transform, layer mutation), history management, performance budgets, and external-store React hooks.

---

## 1. Engine Architecture & Ownership Invariant

The canvas engine enforces a strict ownership boundary between the global Workbench Redux state and the per-project canvas engine instance. 

- **Workbench Reducer**: Owns the serializable canvas contract (`CanvasDocumentContractV3`), but *never* owns raw pixel rasters, decoded textures, or transient gesture states.
- **Canvas Engine**: Per-project canvas engine owns pixels, decoded images, rendering schedules, interaction states, history stacks, and raster snapshots [src/workbench/canvas-engine/ARCHITECTURE.md:5-8]().

Canvas mutations are explicitly project-addressed via `CanvasProjectMutation`. The envelope flows through `updateProjectById` using a `CanvasProjectMutationPort` bound to an immutable `projectId` [src/workbench/canvas-engine/ARCHITECTURE.md:9-27]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:FrontendState"
        WorkbenchReducer["Workbench Reducer"]
        ProjectState["Project State Contract"]
    end
    
    subgraph "CodeEntitySpace:CanvasEngineBoundary"
        MutationPort["CanvasProjectMutationPort"]
        EngineInstance["CanvasEngine"]
        PixelStore["BitmapStore / Raster Backend"]
    end
    
    WorkbenchReducer -->|dispatch| ProjectState
    ProjectState -->|bind projectId| MutationPort
    MutationPort -->|commitEdit / dispatch| EngineInstance
    EngineInstance -->|owns rasters| PixelStore
```

**Sources:** [src/workbench/canvas-engine/ARCHITECTURE.md:5-27]()

---

## 2. Document Model, Contract, and Index

The document contract (`CanvasDocumentContractV3`) organizes layers and structural groups into four stack forests under `document.stacks`: `raster`, `control`, `regional_guidance`, and `inpaint_mask` [src/workbench/canvas-engine/ARCHITECTURE.md:28-35]().

### Document Hierarchy & Stacks
- Each forest represents a top-first tree of leaves and pass-through groups (`type: 'group'`) with properties such as `id`, `name`, `isEnabled`, `isLocked`, and `children` [src/workbench/canvas-engine/ARCHITECTURE.md:28-30]().
- Groups enforce a maximum nesting depth of 10 levels, and a document can hold up to 10,000 nodes [src/workbench/canvas-engine/ARCHITECTURE.md:30]().

### Document Indexing and Layered Maps
`document/documentIndex.ts` constructs an index per `stacks` identity. Value edits (transforms, opacity, names, configs) instantiate derived indexes that overlay modifications onto previous forests without full tree duplication.

```mermaid
graph TB
    subgraph "CodeEntitySpace:DocumentCompilation"
        StackForest["CanvasDocumentContractV3 (stacks)"]
        DocIndex["getDocumentIndex(stacks)"]
        DerivedIndex["Derived Index (Layered Map byId)"]
        DocModel["CanvasDocumentModel"]
        SemLeaves["compileLeaves() -> SemanticLeaf[]"]
        SemNodes["compileNodes() -> SemanticNode[]"]
    end
    
    StackForest --> DocIndex
    DocIndex --> DerivedIndex
    DerivedIndex --> DocModel
    DocModel --> SemLeaves
    DocModel --> SemNodes
```

**Sources:** [src/workbench/canvas-engine/ARCHITECTURE.md:28-35](), [src/workbench/canvas-engine/document-model/documentModel.ts:63-86]()

---

## 3. Controllers & Mutation System

Mutations to layers, filters, masks, and transforms are managed by specialized controllers instantiated inside the engine lifecycle (`src/workbench/canvas-engine/controllers/`).

- **Editing Controller (`EditingController`)**: Manages active drawing tools, stroke commitments, and input events.
- **Layer Mutation Controller (`LayerMutationController`)**: Coordinates structural changes (duplication, reparenting, rasterization, and conversion to control layers).
- **Transform Editing Controller**: Handles translation, rotation, and scaling transformations with resampler strategies.

```mermaid
graph TB
    subgraph "CodeEntitySpace:CanvasControllers"
        EngineCore["createCanvasEngine()"]
        LayerCtrl["LayerController / LayerMutationController"]
        EditCtrl["EditingController"]
        TransformCtrl["TransformEditingController"]
        FilterCtrl["FilterResultController"]
    end
    
    EngineCore --> LayerCtrl
    EngineCore --> EditCtrl
    EngineCore --> TransformCtrl
    EngineCore --> FilterCtrl
```

**Sources:** [src/workbench/canvas-engine/engine.ts:103-136]()

---

## 4. History, Budgets, and Diagnostics

The engine maintains an undo/redo stack and monitors performance via budgeting and diagnostic utilities.

- **History Management**: Tracks document mutations and bitmap states, ensuring reliable rollbacks during history traversal (`undo()` / `redo()`) [src/workbench/canvas-engine/engine.test.ts:46-70]().
- **Performance Budgets**: Tested extensively in `documentModel.budget.test.ts`, ensuring leaf edits scale efficiently ($O(\text{depth} + 1)$ complexity) and avoid full tree traversals.
- **Diagnostics**: `getDocumentModelDiagnostics()` returns metrics on node compilations, leaf compilations, and materialized edits [src/workbench/canvas-engine/document-model/documentModel.ts:88-107]().

```mermaid
graph TB
    subgraph "CodeEntitySpace:DiagnosticsAndBudget"
        Model["CanvasDocumentModel"]
        Diag["getDocumentModelDiagnostics()"]
        BudgetTest["documentModel.budget.test.ts"]
        History["HistoryController"]
    end
    
    Model -->|tracks mutations| Diag
    BudgetTest -->|asserts O(depth+1)| Diag
    History -->|undo/redo commits| Model
```

**Sources:** [src/workbench/canvas-engine/document-model/documentModel.ts:88-107](), [src/workbench/canvas-operations/layerRestoreHistory.test.ts:45-70]()

---

## 5. External-Store Hooks & React Integration

To bridge engine-owned external stores with React without violating React-free engine boundaries, components use sync hooks located in `src/workbench/widgets/canvas/engineStoreHooks.ts`.

- `useCanvasEngineRead`: Subscribes to `layerPixelEpoch` and `documentEpoch` to re-read live engine states safely [src/workbench/widgets/canvas/engineStoreHooks.ts:68-87]().
- `useCanvasDocumentRead`: Subscribes solely to `documentEpoch` for structural readouts (e.g., command eligibility) so that painting operations do not trigger unnecessary re-renders [src/workbench/widgets/canvas/engineStoreHooks.ts:93-102]().
- `useCanvasZoom`, `useCanvasActiveTool`: Hook into interaction scalar states via `useSyncExternalStore` [src/workbench/widgets/canvas/engineStoreHooks.ts:35-43, 121-143]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:ReactComponents"
        CanvasWidget["LayersTree / CanvasWidgetView"]
        Hooks["useCanvasEngineRead / useCanvasDocumentRead"]
    end
    
    subgraph "CodeEntitySpace:EngineStore"
        Interaction["InteractionController"]
        StoreCapability["CanvasCoreStoreCapability"]
        Epochs["layerPixelEpoch / documentEpoch"]
    end
    
    CanvasWidget --> Hooks
    Hooks -->|useSyncExternalStore| StoreCapability
    StoreCapability --> Interaction
    Interaction --> Epochs
```

**Sources:** [src/workbench/widgets/canvas/engineStoreHooks.ts:1-102]()

---

# Page: Canvas Widgets, Tools & Hotkeys

# Canvas Widgets, Tools & Hotkeys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/src/workbench/widgets/canvas/CanvasWidgetView.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/CanvasWidgetView.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasHotkeyCommands.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasHotkeyCommands.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasSelectionEdits.browser.test.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasSelectionEdits.browser.test.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.tsx)

</details>



This leaf page details the implementation of the canvas user interface widgets, tool option geometry forms, selection manipulation workflows, and hotkey command dispatching within the InvokeAI webv2 frontend engine.

---

## 1. CanvasWidgetView & Chrome Wireup

The `CanvasWidgetView` component serves as the root React container for the canvas widget, wiring together the pixel/input engine, shortcut hints, reduction chrome, command handlers, settings, and staging bars. It mounts the persistent canvas surface, registers shortcut hint sources, and handles drag-and-drop operations for image imports.

```mermaid
graph TD
  A["CanvasWidgetView"] --> B["CanvasShortcutHintRegistration"]
  A --> C["CanvasSurface"]
  A --> D["ToolStrip"]
  A --> E["StagingBar"]
  A --> F["CanvasBottomOverlay"]
  B --> G["createCanvasShortcutHintSource"]
  C --> H["CanvasEngineHandle"]
  
  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    G
    H
  end
```
*Diagram 1: Natural Language to Code Entity Mapping for CanvasWidgetView Component Hierarchy.*

Sources: `invokeai/frontend/webv2/src/workbench/widgets/canvas/CanvasWidgetView.tsx`

---

## 2. Tool Options & Geometry Forms

Tool options and geometry forms are implemented in files such as `geometryForm.tsx`. They provide interactive parameter controls for active tools (such as bounding box adjustments, layer translation, rotation, and scaling). The `useLayerTransformEditor` hook manages layer transform state changes, handling live transform sessions (`TransformSession`) as well as direct undoable patches.

```mermaid
graph TD
  A["useLayerTransformEditor"] --> B["TransformSession"]
  A --> C["usePreparedCommit"]
  D["GeometryPositionSettings"] --> E["FormNumberField"]
  D --> F["useBboxEditor"]
  
  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
*Diagram 2: Geometry Forms and Transform Editor Code Architecture.*

Sources: `invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.tsx`, `invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-options/geometryForm.browser.test.tsx`

---

## 3. Selection Edits and Operations

Selection manipulation (such as fills, erasures, cuts, copies, and mask transforms) operates directly on the canvas engine's pixel editor and history stack. Tests like `canvasSelectionEdits.browser.test.ts` validate these operations on real browser engines using OffscreenCanvas blobs and marquee selection event dispatching.

```mermaid
graph TD
  A["canvasSelectionEdits.browser.test.ts"] --> B["createCanvasEngine"]
  A --> C["executeCanvasHotkeyCommand"]
  B --> D["CanvasSurface"]
  C --> E["LayerOperations"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
  end
```
*Diagram 3: Selection Edits Test & Execution Flow.*

Sources: `invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasSelectionEdits.browser.test.ts`

---

## 4. Canvas Hotkey Commands

The `canvasHotkeyCommands.ts` module defines context-aware keyboard shortcuts that operate when the canvas has focus. It maps shortcut keys and modifier keys to specific editing actions, such as entity cycling (`canvas.prevEntity`, `canvas.nextEntity`), document-space nudging (`canvas.nudgeLeft`, `canvas.nudgeUpLarge`), and layer z-reordering (`canvas.layerForward`, `canvas.layerToBack`).

```mermaid
graph TD
  A["CANVAS_ONLY_HOTKEYS"] --> B["executeCanvasHotkeyCommand"]
  B --> C["NUDGE_DELTAS"]
  B --> D["REORDER_KINDS"]
  B --> E["cycleLayerId"]
  B --> F["quickSwitchLayerId"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
*Diagram 4: Canvas Hotkey Command Dispatch and Execution.*

Sources: `invokeai/frontend/webv2/src/workbench/widgets/canvas/canvasHotkeyCommands.ts`

---

# Page: Layers Panel & Layer Commands

# Layers Panel & Layer Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts](invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts)

</details>



## Purpose & Scope
This page details the implementation of the Layers Panel (`LayersWidgetView`), the virtualized tree structure (`LayersTree`), layer structural commands (`layerCommands`), context menus (`LayerContextMenu`), adjustment settings, and layer editor panes within the InvokeAI webv2 canvas workbench. It describes how user interactions translate into document mutation commands and structural commits against the canvas engine model.

---

## 1. Layers Widget View & Panel Architecture

The layers panel is anchored by `LayersWidgetView` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx:49](), which coordinates the active canvas project document, layer selection state, tab switching between layers and history, and degradation handling for large documents.

When the total node count in the document index exceeds `LAYER_PANEL_DEGRADE_THRESHOLD` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx:25](), the panel enters a degraded rendering mode to maintain smooth UI performance. The view hosts `LayersTree` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx:30]() for node hierarchy display and integrates `LayerEditorPanes` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx:40]() for property modification.

Sources:
- `invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersWidgetView.tsx:1-162]()

---

## 2. LayersTree & Drag-and-Drop Engine

`LayersTree` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx:104]() implements a virtualized tree view supporting complex drag-and-drop operations, multi-selection, keyboard navigation, and automatic scrolling. It leverages `@dnd-kit/core` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx:9]() with vertical axis constraints (`restrictToVerticalAxis`) [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx:10]() and custom pointer sensors with an activation distance constraint [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx:76]().

```mermaid
graph TD
    UserAction[""User Drags Layer Row""] --> DndContext[""DndContext (LayersTree.tsx)""]
    DndContext --> PointerSensor[""PointerSensor (activationDistance: 6)""]
    PointerSensor --> DragStateTracker[""DragState (activeIds, overId, edge)""]
    DragStateTracker --> DropTarget[""projectLayerDrop (layerTreeDrop.ts)""]
    DropTarget --> ReparentCmd[""reparentCommandForTarget (LayersTree.tsx)""]
    ReparentCmd --> MutationDispatch[""CanvasProjectMutation Dispatch""]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Drag-and-Drop and Reparenting Flow bridging user interactions to document mutation commands.*

Sources:
- `invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.tsx:1-158]()

---

## 3. Layer Commands & Structural Mutators

Core layer actions (`delete`, `duplicate`, `group`, `ungroup`) are managed centrally in `layerCommands.ts` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:27](). These commands apply to the current layer selection or targeted subject via `layerCommandTargets` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:49]().

Command eligibility is validated against the active document model using `canRunLayerCommand` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:100](), which probes the model's refusal state (`model.refusalFor`) [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:97]() before committing changes.

```mermaid
graph TD
    Trigger[""User Action (Delete/Duplicate/Group)""] --> TargetFn[""layerCommandTargets(selectedIds, subjectId)""]
    TargetFn --> Validate[""canRunLayerCommand(model, command, ids)""]
    Validate --> RefusalCheck[""model.refusalFor(command)""]
    RefusalCheck -->|Accepted| Commit[""engine.layers.commitPrepared(...)""]
    RefusalCheck -->|Refused| Skip[""Command Skipped / Reported""]
    Commit --> Outcome[""LayerCommandOutcome (committed/failed/skipped)""]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Layer Command Evaluation and Execution Pipeline.*

| Command | Action Type | Refusal Probe / Command Payload |
| :--- | :--- | :--- |
| `delete` | Removal | `{ ids, type: 'remove' }` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:110]() |
| `duplicate` | Duplication | `{ createId, ids, type: 'duplicate' }` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:112]() |
| `group` | Grouping | `{ groupId, ids, name, type: 'group' }` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:114]() |
| `ungroup` | Ungrouping / Reparenting | `{ ids, type: 'ungroup' }` or `removeFromGroupCommand` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:93]() |

Sources:
- `invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts` [invokeai/frontend/webv2/src/workbench/widgets/layers/layerCommands.ts:1-170]()

---

## 4. Context Menus & Layer Operations

`LayerContextMenu` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx:198]() renders context-sensitive options for layers and groups. It interfaces with layer operation modules (`layerOps.ts`) to handle transformations, conversion between layer types (such as `convertRasterToControl` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx:113]() and `convertRasterToInpaintMask` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx:114]()), and board export routines (`saveLayerToBoard`) [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx:108]().

Sources:
- `invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayerContextMenu.tsx:1-201]()

---

## 5. Adjustment Settings & Editor Panes

Adjustment settings (`AdjustmentSettings`) manage pixel and color adjustments applied to raster layers or groups via `CanvasAdjustmentEntry` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:50]() objects. Supported adjustment types include:
- `brightness-contrast` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:51]()
- `curves` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:52]()
- `hue` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:53]()
- `levels` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:54]()
- `noise` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:64]()

Changes to adjustments are committed transactionally to the document model using prepared structural edits (`commitPreparedEdit`) [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:88]().

Sources:
- `invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx` [invokeai/frontend/webv2/src/workbench/widgets/layers/AdjustmentSettings.browser.test.tsx:1-163]()

---

# Page: Gallery, Assets & Queue

# Gallery, Assets & Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx](docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx)
- [docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx](docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx)
- [invokeai/app/api/routers/_limits.py](invokeai/app/api/routers/_limits.py)
- [invokeai/app/api/routers/board_images.py](invokeai/app/api/routers/board_images.py)
- [invokeai/app/api/routers/boards.py](invokeai/app/api/routers/boards.py)
- [invokeai/app/api/routers/gallery.py](invokeai/app/api/routers/gallery.py)
- [invokeai/app/api/routers/images.py](invokeai/app/api/routers/images.py)
- [invokeai/app/api/routers/videos.py](invokeai/app/api/routers/videos.py)
- [invokeai/app/services/board_access/board_access_common.py](invokeai/app/services/board_access/board_access_common.py)
- [invokeai/app/services/gallery/gallery_base.py](invokeai/app/services/gallery/gallery_base.py)
- [invokeai/app/services/gallery/gallery_common.py](invokeai/app/services/gallery/gallery_common.py)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts)

</details>



This page provides a high-level overview of image and video asset management, gallery queries, image maps, board organization, and the generation queue within InvokeAI. 

This is a PARENT page. For deeper technical details, see the child pages:
- [Gallery, Boards & Image Map](#8.1)
- [Queue & Invocation Submission](#8.2)

---

## Gallery, Boards & Asset Management Overview

The Gallery system coordinates the storage, retrieval, filtering, and categorization of generated media and uploads. Backend routers handle HTTP endpoints for media files (`images_router`), structural groupings (`boards_router`, `board_images_router`), and polymorphic gallery queries (`gallery_router`), while enforcing security boundaries and access permissions (`BoardAccess`, `BoardAction`, `ItemAction`).

Title: Gallery and Board API Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        GalleryUI["Gallery User Interface"] --> BoardsUI["Boards Management"]
    end
    subgraph "Code Entity Space"
        GalleryRouter["gallery_router\n(invokeai/app/api/routers/gallery.py:26-128)"] --> GalleryService["GalleryServiceABC\n(invokeai/app/services/gallery/gallery_base.py:22-45)"]
        BoardsRouter["boards_router\n(invokeai/app/api/routers/boards.py:27-75)"] --> BoardAccessService["BoardAccess\n(invokeai/app/services/board_access/board_access_common.py:103-140)"]
        ImagesRouter["images_router\n(invokeai/app/api/routers/images.py:59-100)"] --> ImageRecords["Image Records\n(invokeai/app/services/image_records/image_records_common.py:39-46)"]
    end
    GalleryUI --> GalleryRouter
    BoardsUI --> BoardsRouter
    GalleryUI --> ImagesRouter
```
Sources:
- [invokeai/app/api/routers/gallery.py:26-128]()
- [invokeai/app/api/routers/boards.py:27-75]()
- [invokeai/app/api/routers/images.py:59-100]()
- [invokeai/app/services/gallery/gallery_base.py:22-45]()
- [invokeai/app/services/board_access/board_access_common.py:103-140]()

For complete details on gallery services, board access control, bulk downloads, the image index service, and the frontend query cache and image map widget, see [Gallery, Boards & Image Map](#8.1).

---

## Queue & Invocation Submission Overview

The queue system coordinates background task scheduling, run journals, dependency graph processing, and duration calculations for execution jobs. Frontend features process local queue item sources, prepare invocation graphs, and format execution durations and timestamps.

Title: Queue & Duration Formatting Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        QueueView["Queue & Execution Journal"] --> DurationDisplay["Job Duration & Age Display"]
    end
    subgraph "Code Entity Space"
        FormatDuration["formatDuration\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:2-31)"]
        FormatCompactAge["formatCompactAge\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:33-62)"]
        DurationTest["formatDuration.test.ts\n(invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts:1-27)"]
    end
    DurationDisplay --> FormatDuration
    DurationDisplay --> FormatCompactAge
    FormatDuration --> DurationTest
```
Sources:
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:2-62]()
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts:1-27]()

For detailed documentation regarding the frontend queue feature, utility graphs, local queue item sources, invocation preparation, submission pipelines, and duration formatting, see [Queue & Invocation Submission](#8.2).

---

# Page: Gallery, Boards & Image Map

# Gallery, Boards & Image Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx](docs/src/content/docs/Users Guide/06.Gallery/gallery-reference.mdx)
- [docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx](docs/src/content/docs/Users Guide/06.Gallery/introduction.mdx)
- [invokeai/app/api/routers/_limits.py](invokeai/app/api/routers/_limits.py)
- [invokeai/app/api/routers/board_images.py](invokeai/app/api/routers/board_images.py)
- [invokeai/app/api/routers/boards.py](invokeai/app/api/routers/boards.py)
- [invokeai/app/api/routers/gallery.py](invokeai/app/api/routers/gallery.py)
- [invokeai/app/api/routers/image_map.py](invokeai/app/api/routers/image_map.py)
- [invokeai/app/api/routers/images.py](invokeai/app/api/routers/images.py)
- [invokeai/app/api/routers/videos.py](invokeai/app/api/routers/videos.py)
- [invokeai/app/services/board_access/board_access_common.py](invokeai/app/services/board_access/board_access_common.py)
- [invokeai/app/services/bulk_download/bulk_download_default.py](invokeai/app/services/bulk_download/bulk_download_default.py)
- [invokeai/app/services/gallery/gallery_base.py](invokeai/app/services/gallery/gallery_base.py)
- [invokeai/app/services/gallery/gallery_common.py](invokeai/app/services/gallery/gallery_common.py)
- [invokeai/app/services/image_index/image_index_base.py](invokeai/app/services/image_index/image_index_base.py)
- [invokeai/app/services/image_index/image_index_default.py](invokeai/app/services/image_index/image_index_default.py)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts)
- [invokeai/frontend/webv2/src/features/gallery/queries.ts](invokeai/frontend/webv2/src/features/gallery/queries.ts)
- [invokeai/frontend/webv2/src/workbench/image-map/imageMap.test.ts](invokeai/frontend/webv2/src/workbench/image-map/imageMap.test.ts)
- [invokeai/frontend/webv2/src/workbench/image-map/imageMapStore.ts](invokeai/frontend/webv2/src/workbench/image-map/imageMapStore.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.ts](invokeai/frontend/webv2/src/workbench/invocation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationContracts.ts](invokeai/frontend/webv2/src/workbench/invocationContracts.ts)
- [invokeai/frontend/webv2/src/workbench/invocationPreparation.ts](invokeai/frontend/webv2/src/workbench/invocationPreparation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx](invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.ts](invokeai/frontend/webv2/src/workbench/invocationSubmit.ts)
- [invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts](invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts)
- [invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetFooter.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.tsx](invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.tsx)
- [tests/app/routers/test_image_map.py](tests/app/routers/test_image_map.py)
- [tests/app/services/bulk_download/test_bulk_download.py](tests/app/services/bulk_download/test_bulk_download.py)
- [tests/app/services/image_index/test_image_index_service.py](tests/app/services/image_index/test_image_index_service.py)

</details>



## Purpose and Scope

This document covers the technical architecture of the Gallery, Boards & Image Map subsystem within InvokeAI. This includes backend gallery services, FastAPI routers for images and boards, the bulk download mechanism, the background image indexing and semantic image map service (`ImageIndexService`), and the frontend TanStack React Query cache and image map widgets.

## Backend Gallery Services & Routers

The backend provides comprehensive data access and REST endpoints for managing images, boards, and board-image relationships. These are organized via FastAPI routers and underlying database services.

### Routers and Endpoints

- **Images Router**: Defined in `invokeai/app/api/routers/images.py`, handles image uploads (`upload_image`), metadata extraction, image deletions, and DTO retrieval [invokeai/app/api/routers/images.py:89-128]().
- **Boards Router**: Manages board creation, updates, and listings.
- **Board Images Router**: Manages the mapping of images to boards (`board_images.py`).
- **Bulk Download Service**: Implemented in `invokeai/app/services/bulk_download/bulk_download_default.py`, packages sets of images or entire boards into downloadable ZIP archives [invokeai/app/services/bulk_download/bulk_download_default.py:26-128]().

```mermaid
graph TD
    Client[""Frontend Client""] -->|"/v1/images/upload"| ImagesRouter[""images_router<br/>invokeai/app/api/routers/images.py""]
    Client -->|"/v1/boards"| BoardsRouter[""boards_router<br/>invokeai/app/api/routers/boards.py""]
    Client -->|"/v1/image_map"| ImageMapRouter[""image_map_router<br/>invokeai/app/api/routers/image_map.py""]
    
    ImagesRouter --> ImageService[""ImageService<br/>invokeai/app/services/images/images_default.py""]
    BoardsRouter --> BoardRecordService[""BoardRecordService<br/>invokeai/app/services/board_records/""]
    ImageMapRouter --> ImageIndexService[""ImageIndexService<br/>invokeai/app/services/image_index/image_index_default.py""]
```

Sources: [invokeai/app/api/routers/images.py:59-128](), [invokeai/app/api/routers/image_map.py:51-54]()

## Bulk Download Service

The `BulkDownloadService` compiles user-selected image names or entire boards into ZIP archives securely and atomically.

### Implementation Details

- **Atomic Writes**: Archives are written to a temporary `.partial` file path (`{uuid}.zip.partial`) before being atomically replaced via `os.replace` to prevent clients from polling or downloading half-written files [invokeai/app/services/bulk_download/bulk_download_default.py:113-123]().
- **Path Safety & Name Truncation**: Board names are sanitized via `_clean_string_to_path_safe` and truncated to `MAX_BOARD_NAME_BYTES` (100 bytes) to stay within filesystem limits while preserving uniqueness via trailing UUIDs [invokeai/app/services/bulk_download/bulk_download_default.py:23-99]().

```mermaid
graph TD
    Start[""BulkDownloadService.handler()""] --> CheckType{"Board or Image List?"}
    CheckType -->|Board ID| BoardHandler["""_board_handler()""]
    CheckType -->|Image Names| ImageHandler["""_image_handler()""]
    BoardHandler --> CreateZip["""_create_zip_file()"""]
    ImageHandler --> CreateZip
    CreateZip --> WritePartial[""Write to .partial file""]
    WritePartial --> AtomicReplace[""os.replace() to final .zip""]
    AtomicReplace --> SignalComplete[""Signal Job Completed Event""]
```

Sources: [invokeai/app/services/bulk_download/bulk_download_default.py:37-128](), [tests/app/services/bulk_download/test_bulk_download.py:132-163]()

## Image Index Service & Semantic Image Map

The image index service (`ImageIndexService`) background-processes gallery images and videos to generate vector embeddings using configured encoders (such as CLIP or SigLIP). These embeddings power the semantic image map and text-based similarity search.

### Image Map Router & Projections

The `/v1/image_map` endpoints (`invokeai/app/api/routers/image_map.py`) expose 2D semantic coordinates computed via UMAP dimensionality reduction and clustered using DBSCAN [invokeai/app/api/routers/image_map.py:51-66, 135-152]().

- **States**: The image map service handles states including `disabled`, `model_missing`, `empty`, `computing`, and `ready` [invokeai/app/api/routers/image_map.py:53]()
- **Staleness Tracking**: Responses include a `stale` flag indicating if the accessible image set has drifted since the last projection computation [invokeai/app/api/routers/image_map.py:85-87]().

```mermaid
graph TD
    Worker[""ImageIndexService Worker""] --> Embed[""Embed Images/Videos via CLIP/SigLIP""]
    Embed --> Store[""Store Vectors in DB<br/>ImageIndexRecords""]
    Store --> Project[""Compute UMAP Projection""]
    Project --> Cluster[""DBSCAN Clustering""]
    Cluster --> API["""/v1/image_map/points Endpoint""]
    API --> FrontendWidget[""ImageMapWidgetView.tsx""]
```

Sources: [invokeai/app/api/routers/image_map.py:51-100](), [invokeai/app/services/image_index/image_index_default.py:26-80]()

## Frontend Gallery Query Cache & State

The frontend utilizes TanStack React Query to manage gallery state, pagination, and caching.

### Query Cache Management & Patches

Implemented in `invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts`, the query cache provides optimistic updates and fine-grained patches (`GalleryItemCachePatch`) when items are starred, deleted, or moved between boards [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts:33-37]().

- **Thumbnail Revisions**: Thumbnail URLs support revision parameters (`gallery_thumbnail_revision`) to force cache invalidation and re-fetching after maintenance or repair [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts:38-66]().
- **Item Mutation Filtering**: Cache patches evaluate whether filters (such as starred-only views or specific board destinations) remove items from view, updating pagination counts accordingly [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts:138-181]().

Sources: [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts:1-203]()

## Code Entity Mappings

The following diagrams bridge natural language concepts to their precise code implementations across the backend and frontend.

### Backend Gallery & Indexing Code Entity Map

```mermaid
graph TD
    SubsystemGallery[""Gallery & Bulk Download Subsystem""] --> ServiceClass[""BulkDownloadService<br/>invokeai/app/services/bulk_download/bulk_download_default.py""]
    SubsystemGallery --> RouterClass[""images_router & image_map_router<br/>invokeai/app/api/routers/images.py""]
    SubsystemIndex[""Semantic Index Subsystem""] --> IndexServiceClass[""ImageIndexService<br/>invokeai/app/services/image_index/image_index_default.py""]
    SubsystemIndex --> IndexRecordsClass[""ImageIndexRecords<br/>invokeai/app/services/image_index/image_index_records_default.py""]
```

Sources: [invokeai/app/services/bulk_download/bulk_download_default.py:26](), [invokeai/app/api/routers/images.py:59](), [invokeai/app/api/routers/image_map.py:51]()

### Frontend Query Cache & Widget Code Entity Map

```mermaid
graph TD
    SubsystemCache[""Frontend Gallery Query Cache""] --> CacheModule[""queryCache.ts<br/>invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts""]
    SubsystemCache --> QueriesModule[""queries.ts<br/>invokeai/frontend/webv2/src/features/gallery/queries.ts""]
    SubsystemWidget[""Image Map Widget""] --> WidgetView[""ImageMapWidgetView.tsx<br/>invokeai/frontend/webv2/src/workbench/widgets/image-map/ImageMapWidgetView.tsx""]
    SubsystemWidget --> WidgetStore[""imageMapStore.ts<br/>invokeai/frontend/webv2/src/workbench/image-map/imageMapStore.ts""]
```

Sources: [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts:1-66](), [invokeai/frontend/webv2/src/features/gallery/queries.ts:1-31]()

---

# Page: Queue & Invocation Submission

# Queue & Invocation Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/scripts/run-browser-smoke.mjs](invokeai/frontend/webv2/scripts/run-browser-smoke.mjs)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.test.ts)
- [invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts](invokeai/frontend/webv2/src/features/gallery/data/queryCache.ts)
- [invokeai/frontend/webv2/src/features/gallery/queries.ts](invokeai/frontend/webv2/src/features/gallery/queries.ts)
- [invokeai/frontend/webv2/src/features/queue/README.md](invokeai/frontend/webv2/src/features/queue/README.md)
- [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.test.ts](invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.test.ts)
- [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts](invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts)
- [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts](invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts)
- [invokeai/frontend/webv2/src/features/queue/utility.ts](invokeai/frontend/webv2/src/features/queue/utility.ts)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryBrowse.browser.test.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryBrowse.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/editingController.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/editingController.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/transformEditingController.browser.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/transformEditingController.browser.test.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.ts](invokeai/frontend/webv2/src/workbench/invocation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationContracts.ts](invokeai/frontend/webv2/src/workbench/invocationContracts.ts)
- [invokeai/frontend/webv2/src/workbench/invocationPreparation.ts](invokeai/frontend/webv2/src/workbench/invocationPreparation.ts)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx](invokeai/frontend/webv2/src/workbench/invocationSubmit.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/invocationSubmit.ts](invokeai/frontend/webv2/src/workbench/invocationSubmit.ts)
- [invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts](invokeai/frontend/webv2/src/workbench/queue-integration/localQueueItemSource.test.ts)
- [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts](invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts)
- [invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx](invokeai/frontend/webv2/src/workbench/shell/topbar/useInvocationState.browser.test.tsx)

</details>



## Purpose and Scope
This page covers the frontend queue and invocation submission subsystem in the InvokeAI `webv2` workbench architecture. It details how user-configured workbench state is translated into executable backend graphs, managed via local queue item sources, persisted through the run journal in IndexedDB, executed via isolated utility graph pipelines, and presented using precise duration and timing formatters.

---

## 1. Invocation Preparation and Submission
The invocation submission pipeline bridges user intent in the React workbench with the FastAPI backend session queue. When a user triggers generation, the system prepares invocation parameters, validates graph constraints, constructs batch submission contracts, and posts them to the server.

Preparation logic handles parameter normalization, node graph wiring, and fallback resolutions. Submission functions handle idempotency keys, destination board bindings, and error recovery.

```mermaid
graph TD
  A["User Workbench Trigger"] --> B["invokePreparation [workbench/invocationPreparation.ts:1-50]()"]
  B --> C["Graph Compilation Contract"]
  C --> D["invokeSubmit [workbench/invocationSubmit.ts:1-80]()"]
  D --> E["Backend Session Queue API"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Invocation submission data flow bridging UI components to execution backends.*

**Sources:**
- `invokeai/frontend/webv2/src/workbench/invocationPreparation.ts`
- `invokeai/frontend/webv2/src/workbench/invocationSubmit.ts`

---

## 2. Local Queue Item Source & Queue Integration
The local queue item source coordinates active backend sessions, board-independent state feeds, and real-time socket events. As outlined in the queue module specifications, TanStack Query manages bounded recent queue read windows while background runtimes handle queue reconciliation and execution tracking [invokeai/frontend/webv2/src/features/queue/README.md:1-16]().

Key mechanisms include active session tracking, auto-switch policies (`selectsLandedResult`, `getAutoSwitchFollowedLive`, `pickAutoSwitch`), and delivery claims for Canvas reruns (`POST queue/{id}/i/{item_id}/delivery`) [invokeai/frontend/webv2/src/features/queue/README.md:5-11]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    LS["localQueueItemSource.ts"]
    QR["queueRunJournal.ts"]
    SB["serverApi.ts"]
  end

  UI["Workbench UI State"] --> LS
  LS --> QR
  LS --> SB
  SB --> BE["FastAPI Queue Endpoints"]

  classDef default stroke:#000,fill:none;
```
*Figure 2: Queue integration architecture connecting local sources to persistent and remote storage.*

**Sources:**
- `invokeai/frontend/webv2/src/features/queue/README.md`
- `invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts`

---

## 3. Run Journal & Persistence
The run journal (`QueueRunJournal`) provides reliable, per-project persistence of submitted queue items using IndexedDB (`@workbench/projects/workbenchDatabase`). It prevents data loss across browser reloads and tab navigations.

### Key Constants and Limits
- `QUEUE_RUN_MAX_BYTES`: `32 * 1024 * 1024` (32 MB per individual run item) [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:17-17]()
- `QUEUE_RUN_TOTAL_MAX_BYTES`: `128 * 1024 * 1024` (128 MB total storage limit) [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:18-18]()
- `QUEUE_RUN_MAX_ENTRIES`: `10_000` entries [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:19-19]()

### Core Interface (`QueueRunJournal`)
- `record(projectId, item)`: Stores an untrusted candidate after normalization [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:46-46]().
- `settle(projectId, queueItemId)`: Removes or acknowledges settled items [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:47-47]().
- `listForProject(projectId)`: Retrieves pending journal entries for restoration [invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts:45-45]().

**Sources:**
- `invokeai/frontend/webv2/src/workbench/queue-integration/queueRunJournal.ts`

---

## 4. Utility Graphs & Isolated Execution
Utility graphs run isolated background tasks (such as Canvas image filters, upscale operations, and calibration routines) with dedicated origins. They bypass main generation queues or utilize front-of-queue preemption via `prepend`.

The execution engine is implemented in `runUtilityGraph` (`utilityGraph.ts`) and exposed via `@features/queue/utility` [invokeai/frontend/webv2/src/features/queue/utility.ts:1-10]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    UG["runUtilityGraph() [features/queue/runtime/utilityGraph.ts:1-200]()"]
    SU["submitUtilityGraph()"]
    UE["UtilityQueueError"]
    CC["classifyUtilityReconcileError()"]
  end

  UG -->|Enqueues Graph| SE["enqueueUtility()"]
  SE -->|Listens to Socket Hub| SH["SocketHub events"]
  SH -->|Invocation Complete| RC["Reconcile Output"]
  UG -->|Throws on Failure| UE

  classDef default stroke:#000,fill:none;
```
*Figure 3: Lifecycle and error handling flow for utility graph execution.*

### Error Handling & Retries
`UtilityQueueError` captures failure reasons including `'failed'`, `'canceled'`, `'timeout'`, `'aborted'`, `'removed'`, `'no-output'`, `'enqueue'`, `'reconcile'`, and `'setup'` [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts:28-38](). The classifier `classifyUtilityReconcileError` inspects `ApiError` statuses (e.g. `408`, `429`, `5xx`) and network exceptions to determine whether to retry or fail [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts:96-106]().

**Sources:**
- `invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts`
- `invokeai/frontend/webv2/src/features/queue/utility.ts`

---

## 5. Duration Formatting & UI Utilities
Timing displays across queue execution items use specialized formatting functions in `formatDuration.ts`.

### Key Functions
- `formatDuration(startedAt, completedAt)`: Calculates elapsed time between ISO timestamps, returning formatted strings with smart unit scaling (e.g., `12.50s`, `4m 30s`, `1h 5m`) [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:2-31](). Handles rounding edge cases cleanly (e.g., `59.996s` rounds up to `1m 0s` rather than displaying `1m 60s`) [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:15-25]().
- `formatCompactAge(timestamp)`: Produces ultra-compact relative age labels (`now`, `12s`, `19m`, `1h`, `3d`) [invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts:33-62]().

**Sources:**
- `invokeai/frontend/webv2/src/features/queue/ui/formatDuration.ts`
- `invokeai/frontend/webv2/src/features/queue/ui/formatDuration.test.ts`

---

# Page: Workflows & Nodes

# Workflows & Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx](docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx](invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts](invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts)
- [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts](invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts)
- [invokeai/frontend/webv2/src/workbench/palette/entries.ts](invokeai/frontend/webv2/src/workbench/palette/entries.ts)

</details>



## Purpose and Scope

The **Workflows & Nodes** system in InvokeAI provides a visual, node-based automation framework for constructing and executing complex generative media pipelines. Users connect typed operations—ranging from basic prompt generation and model loading to advanced image blending, looping structures, and custom scripts—into executable execution graphs. 

This page serves as a high-level parent overview of the workflow subsystem, which is divided into three major architectural pillars: node schemas and typing, the interactive workflow editor interface, and workflow persistence/library management.

For granular technical details, implementation specifics, and state management, refer to the dedicated child pages:
- **Node Types & Schema** ([Node Types & Schema](#9.1)) — Invocation registration, field types, node discovery, loop nodes, community node packs, and generated node type snapshots.
- **Workflow Editor** ([Workflow Editor](#9.2)) — `WorkflowEditorView`, node context menus, selection runtime, performance constants, and editor hotkeys/palette entries.
- **Workflow Library & Persistence** ([Workflow Library & Persistence](#9.3)) — Workflow library browse/dialog UIs, library cache and browse store, project workflows, and copy-choice flows.

---

## High-Level Architecture

The workflow subsystem bridges user-facing visual nodes with backend graph compilation and session queuing. Users interact with nodes via the workbench interface (`WorkflowEditorView`), which resolves node templates, validates connections against typing rules, and serializes flows into executable graph payloads submitted to the FastAPI backend.

Diagram: Workflow Architecture Bridge to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEdit[""User Edits Workflow Graph""]
        EditorView[""Interactive Workflow Canvas""]
        LibraryBrowse[""Workflow Library & Storage""]
    end

    subgraph "Code Entity Space"
        PaletteEntries[""Palette Entries<br/>invokeai/frontend/webv2/src/workbench/palette/entries.ts""]
        FirstPartyCommands[""First-Party Commands<br/>invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts""]
        HotkeyCatalog[""Hotkey Catalog Definitions<br/>invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts""]
        EditorReference[""Editor Reference Docs<br/>docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx""]
    end

    UserEdit --> EditorView
    EditorView --> PaletteEntries
    EditorView --> FirstPartyCommands
    EditorView --> HotkeyCatalog
    LibraryBrowse --> EditorReference
```
Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:1-177](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:1-163](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:1-180](), [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:1-62]()

---

## 1. Node Types & Schema

Nodes represent individual execution units (invocations) inside InvokeAI. Each node defines strongly typed inputs and outputs (`field` schemas) that dictate how data flows through edges. The system supports dynamic node discovery, conditional branching, loop structures, and community-contributed node packs via generated type snapshots.

For comprehensive details on invocation registration, field validation types, and community node integration, see [Node Types & Schema](#9.1).

Sources: `docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:1-62]()

---

## 2. Workflow Editor

The workflow editor provides a React Flow-based canvas interface where users add, connect, configure, and inspect nodes. It integrates closely with the workbench command palette (`PaletteEntry`, `PaletteSearchProvider`) and keyboard shortcuts defined in the application hotkey catalog (`firstPartyHotkeyCatalog`), enabling rapid navigation, node searching via **Shift+A** or **Space**, and execution triggers (`app.invoke`) [invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-66](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:140-163]().

Diagram: Editor Command and Hotkey Integration
```mermaid
graph LR
    subgraph "User Action"
        HotkeyPress[""Key Chord / Shortcut Pressed""]
        PaletteQuery[""Command Palette Search""]
    end

    subgraph "Code Entity Space"
        Catalog[""Hotkey Catalog<br/>invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts""]
        Commands[""First-Party Commands<br/>invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts""]
        Entries[""Palette Entries<br/>invokeai/frontend/webv2/src/workbench/palette/entries.ts""]
    end

    HotkeyPress --> Catalog
    Catalog --> Commands
    PaletteQuery --> Entries
    Entries --> Commands
```
Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-103](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:57-80](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:121-152]()

For deep dives into `WorkflowEditorView`, node context menus, selection runtimes, and performance constants, see [Workflow Editor](#9.2).

Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-103](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:57-80](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:121-152]()

---

## 3. Workflow Library & Persistence

Workflows are organized within projects, allowing users to save, switch, and share complex graphs. The workflow library provides browse dialogs, project-scoped storage layers, caching layers, and import/export flows [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:58-62]().

For further information on library cache stores, dialog UI components, project workflows, and copy-choice mechanisms, see [Workflow Library & Persistence](#9.3).

Sources: `docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:58-62]()

---

# Page: Node Types & Schema

# Node Types & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/community-nodes/emotica.yaml](docs/src/content/community-nodes/emotica.yaml)
- [docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx](docs/src/content/docs/Users Guide/04.Image Generation/upscale.mdx)
- [docs/src/content/docs/Users Guide/08.Workflows/loop-nodes.mdx](docs/src/content/docs/Users Guide/08.Workflows/loop-nodes.mdx)
- [docs/src/content/docs/contributing/loop-nodes.md](docs/src/content/docs/contributing/loop-nodes.md)
- [docs/src/content/docs/development/Guides/creating-node-pack.mdx](docs/src/content/docs/development/Guides/creating-node-pack.mdx)
- [invokeai/app/api/trusted_routes.py](invokeai/app/api/trusted_routes.py)
- [invokeai/app/run_app.py](invokeai/app/run_app.py)
- [invokeai/app/services/shared/README.md](invokeai/app/services/shared/README.md)
- [invokeai/app/services/shared/graph.py](invokeai/app/services/shared/graph.py)
- [invokeai/app/services/shared/graph_execution_runtime.py](invokeai/app/services/shared/graph_execution_runtime.py)
- [invokeai/app/services/shared/graph_if_activation.py](invokeai/app/services/shared/graph_if_activation.py)
- [invokeai/app/services/shared/graph_if_dependencies.py](invokeai/app/services/shared/graph_if_dependencies.py)
- [invokeai/app/services/shared/graph_if_runtime.py](invokeai/app/services/shared/graph_if_runtime.py)
- [invokeai/app/services/shared/graph_iterator_ancestry.py](invokeai/app/services/shared/graph_iterator_ancestry.py)
- [invokeai/frontend/webv2/src/features/generation/settings.ts](invokeai/frontend/webv2/src/features/generation/settings.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json](invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/upscale/core/graph.ts](invokeai/frontend/webv2/src/features/upscale/core/graph.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/settings.ts](invokeai/frontend/webv2/src/features/upscale/core/settings.ts)
- [invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts](invokeai/frontend/webv2/src/features/upscale/core/upscaleGraphCoverage.testing.ts)
- [invokeai/frontend/webv2/src/workbench/invocation.test.ts](invokeai/frontend/webv2/src/workbench/invocation.test.ts)
- [tests/app/api/test_trusted_route_guard.py](tests/app/api/test_trusted_route_guard.py)
- [tests/app/invocations/test_frontend_graph_node_types.py](tests/app/invocations/test_frontend_graph_node_types.py)

</details>



This page details the node type system, invocation registration, field validation, community node packs, and snapshot-based contract verification that bridge InvokeAI's frontend visual editors with the backend graph execution runtime.

## 1. Invocation Registration & Schema Architecture

InvokeAI nodes are implemented as Python classes inheriting from `BaseInvocation` (`invokeai.app.invocations.baseinvocation.BaseInvocation`) and registered via the `@invocation` decorator. The backend registry (`InvocationRegistry`) collects all imported invocation classes into a global mapping of node type strings to their respective implementation classes.

```mermaid
graph TB
    subgraph "Invocation Definition"
        BASE_INVOC["BaseInvocation"]
        INVOCATION_DEC["@invocation('node_type')"]
        OUTPUT_DEC["@invocation_output('output_type')"]
    end
    
    subgraph "Registration & Discovery"
        REGISTRY["InvocationRegistry.get_invocations_map()"]
        IMPORT_SYS["invokeai.app.services.shared.graph"]
    end
    
    subgraph "Frontend Snapshots"
        CONTRACTS["generateGraphNodeTypes.json"]
        COVERAGE["test_frontend_graph_node_types.py"]
    end
    
    INVOCATION_DEC --> BASE_INVOC
    OUTPUT_DEC --> BASE_INVOC
    IMPORT_SYS --> REGISTRY
    REGISTRY --> COVERAGE
    CONTRACTS --> COVERAGE
```
*Diagram: Invocation Registration and Contract Verification Space.*

Sources: [tests/app/invocations/test_frontend_graph_node_types.py:22-64](), [docs/src/content/docs/development/Guides/creating-node-pack.mdx:134-168]()

---

## 2. Field Types & Type Compatibility

Fields within an invocation define inputs and outputs using Pydantic fields via `InputField` and `OutputField`. At runtime and during graph enqueue, the execution engine validates that connected fields have compatible types using `are_connection_types_compatible` (`invokeai.app.services.shared.graph`).

```mermaid
graph LR
    subgraph "Code Entity Space"
        SRC_OUT["BaseInvocationOutput.get_output_annotation()"]
        DEST_CLS["BaseInvocation.model_fields"]
        COMPAT_CHECK["are_connection_types_compatible()"]
        QUEUE_VAL["Graph.validate_self()"]
    end
    
    SRC_OUT --> COMPAT_CHECK
    DEST_CLS --> COMPAT_CHECK
    COMPAT_CHECK --> QUEUE_VAL
```
*Diagram: Field Type Compatibility Validation Pipeline.*

Sources: [tests/app/invocations/test_frontend_graph_node_types.py:75-101]()

---

## 3. Community Node Packs & Security Boundaries

Community node packs extend InvokeAI by placing custom node repositories into the `nodes` directory. A node pack requires a root `__init__.py` that explicitly imports all custom invocation classes to ensure registration.

Because node packs run in-process and can execute arbitrary Python code, InvokeAI enforces strict routing isolation via `TrustedRouteGuard` (`invokeai.app.api.trusted_routes.TrustedRouteGuard`). Core API endpoints, static assets, and OpenAPI schemas are snapshotted before custom node loaders execute, preventing malicious or poorly written node packs from hijacking HTTP routes or overriding core dependencies.

```mermaid
graph TB
    subgraph "Initialization & Snapshots"
        RUN_APP["invokeai.app.run_app.run_app()"]
        TRUSTED_SNAP["snapshot_core_routes()"]
        ROUTE_GUARD["TrustedRouteGuard"]
    end
    
    subgraph "Custom Node Loading"
    NODE_PACK["Custom Node Pack (__init__.py)"]
    INVOC_REG["InvocationRegistry"]
    end
    
    subgraph "Enforcement"
    HTTP_REQ["Incoming HTTP Request /api/*"]
    FAIL_404["404 Not Found (Hijack Prevented)"]
    end
    
    RUN_APP --> TRUSTED_SNAP
    TRUSTED_SNAP --> ROUTE_GUARD
    ROUTE_GUARD --> NODE_PACK
    NODE_PACK --> INVOC_REG
    HTTP_REQ --> ROUTE_GUARD
    ROUTE_GUARD -- "Unrecognized / Modified Route" --> FAIL_404
```
*Diagram: Trusted Route Guard Isolation for Community Nodes.*

Sources: [invokeai/app/api/trusted_routes.py:38-79](), [tests/app/api/test_trusted_route_guard.py:42-126](), [docs/src/content/docs/development/Guides/creating-node-pack.mdx:10-84]()

---

## 4. Node Type Snapshots & Contract Verification

Because the webv2 React workbench compiles generation graphs independently from the Python backend, mismatched node types or field names would fail silently until graph submission (`enqueue` time). InvokeAI prevents this by maintaining generated node type snapshots (`generateGraphNodeTypes.json`, `videoGraphNodeTypes.json`, `upscaleGraphNodeTypes.json`) and validating them against the live Python backend via pytest (`tests/app/invocations/test_frontend_graph_node_types.py`).

| Snapshot Contract | Source Path | Purpose |
|-------------------|-------------|---------|
| `generate` | `invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json` | Validates text-to-image and img2img node structures across architectures |
| `video` | `invokeai/frontend/webv2/src/video/core/__snapshots__/videoGraphNodeTypes.json` | Validates video generation node parameters and wiring |
| `upscale` | `invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json` | Validates upscaler and refine-mode graph compilation contracts |

```mermaid
graph TB
    subgraph "Frontend Snapshot Generation"
        VITEST["Vitest Graph Coverage Test"]
        SNAPSHOT_JSON["upscaleGraphNodeTypes.json"]
    end
    
    subgraph "Backend Validation Suite"
        PYTEST["test_frontend_graph_node_types.py"]
        REGISTRY_MAP["InvocationRegistry.get_invocations_map()"]
        TYPE_VALIDATOR["are_connection_types_compatible()"]
    end
    
    VITEST --> SNAPSHOT_JSON
    SNAPSHOT_JSON --> PYTEST
    PYTEST --> REGISTRY_MAP
    PYTEST --> TYPE_VALIDATOR
```
*Diagram: Frontend Graph Snapshot Validation Architecture.*

Sources: [tests/app/invocations/test_frontend_graph_node_types.py:22-101](), [invokeai/frontend/webv2/src/features/upscale/core/__snapshots__/upscaleGraphNodeTypes.json:1-120]()

---

# Page: Workflow Editor

# Workflow Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx](docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.browser.test.tsx](invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.tsx](invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.browser.test.tsx](invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.tsx](invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowSelectionRequestRuntime.tsx](invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowSelectionRequestRuntime.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/editor/performanceConstants.ts](invokeai/frontend/webv2/src/features/workflow/ui/editor/performanceConstants.ts)
- [invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx](invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts](invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts)
- [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts](invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts)
- [invokeai/frontend/webv2/src/workbench/palette/entries.ts](invokeai/frontend/webv2/src/workbench/palette/entries.ts)

</details>



## Purpose and Scope

This page covers the technical implementation of the webv2 workflow editor subsystem in InvokeAI. It details `WorkflowEditorView`, the context menu architecture (`NodeContextMenu`), selection and viewport runtime management (`WorkflowSelectionRequestRuntime`), performance scaling constants (`performanceConstants`), and the command palette and hotkey integration (`palette/entries.ts`, `hotkeys/catalog.ts`).

Sources: [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.tsx:1-122](), [invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.tsx:1-68]()

---

## WorkflowEditorView and Flow Composition

`WorkflowEditorView` serves as the primary canvas container for node graphs, wrapping the `@xyflow/react` `<ReactFlow>` renderer. It registers custom node types (`connector`, `current_image`, `invocation`, `notes`) and edge types (`default`, `loop_linkage`, `step`), handles viewport persistence (`workflowViewportStore`), and manages tool modes like the lasso selection and eraser.

```mermaid
graph TD
    subgraph "ReactFlow Host Space"
        WorkflowEditorView["WorkflowEditorView.tsx"]
        ReactFlow["ReactFlow<WorkflowFlowNode, WorkflowFlowEdge>"]
        WorkflowSelectionRequestRuntime["WorkflowSelectionRequestRuntime.tsx"]
    end
    
    subgraph "Node & Edge Renderers"
        ConnectorFlowNode["ConnectorFlowNode.tsx"]
        CurrentImageFlowNode["CurrentImageFlowNode.tsx"]
        InvocationFlowNode["InvocationFlowNode.tsx"]
        NotesFlowNode["NotesFlowNode.tsx"]
        WorkflowEdge["WorkflowEdge.tsx"]
    end
    
    subgraph "Viewport & Instance Stores"
        flowInstanceStore["flowInstanceStore.ts"]
        workflowViewportStore["workflowViewportStore.ts"]
        selectionStore["selectionStore.ts"]
    end
    
    WorkflowEditorView --> ReactFlow
    WorkflowEditorView --> WorkflowSelectionRequestRuntime
    ReactFlow --> ConnectorFlowNode
    ReactFlow --> CurrentImageFlowNode
    ReactFlow --> InvocationFlowNode
    ReactFlow --> NotesFlowNode
    ReactFlow --> WorkflowEdge
    WorkflowEditorView --> flowInstanceStore
    WorkflowEditorView --> workflowViewportStore
    WorkflowEditorView --> selectionStore
```

Sources: [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowEditorView.tsx:123-167](), [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowSelectionRequestRuntime.tsx:95-108]()

---

## Node Context Menus and Clipboard Actions

The `NodeContextMenu` component (`[invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.tsx]()`) provides contextual options depending on whether it is triggered on an individual node or empty canvas pane (`PaneContextMenuState`). It exposes actions such as copying, duplicate, fitting selection, toggling collapse states (`isNodeOpen`), updating nodes in place (`canUpdate`), and pasting clipboard contents with or without edge preservation.

```mermaid
graph TD
    subgraph "Context Menu Dispatch"
        NodeContextMenu["NodeContextMenu.tsx"]
        MenuRoot["Menu.Root"]
        PaneState["PaneContextMenuState (Empty Canvas)"]
        NodeState["NodeContextMenuState (Node Target)"]
    end
    
    subgraph "Operations"
        PasteMenuItems["PasteMenuItems (Paste / Paste with Connections)"]
        PaneAddConnector["PaneAddConnectorMenuItem"]
        NodeOperations["Copy / Duplicate / Fit Selection / Toggle Open / Update / Delete"]
    end
    
    NodeContextMenu --> MenuRoot
    MenuRoot --> PaneState
    MenuRoot --> NodeState
    PaneState --> PasteMenuItems
    PaneState --> PaneAddConnector
    NodeState --> PasteMenuItems
    NodeState --> NodeOperations
```

Sources: [invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.tsx:44-190](), [invokeai/frontend/webv2/src/features/workflow/ui/editor/NodeContextMenu.browser.test.tsx:34-131]()

---

## Selection Runtime & Viewport Management

`WorkflowSelectionRequestRuntime` (`[invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowSelectionRequestRuntime.tsx]()`) listens to external selection requests and fit-view directives. It inspects node measurement states via ReactFlow's store API, manages mount-time bounding box fittings, and synchronizes node selection states without interfering with manual user panning or zooming.

```mermaid
sequenceDiagram
    participant Store as "workflowSelectionStore"
    participant Runtime as "WorkflowSelectionRequestRuntime"
    participant FlowInstance as "WorkflowFlowInstance"
    participant XYFlow as "ReactFlow Store"
    
    Store->>Runtime: "New selectionRequest emitted"
    Runtime->>XYFlow: "Query nodeLookup for internal positions & dimensions"
    Runtime->>FlowInstance: "fitView(duration, nodes, padding)"
    FlowInstance-->>XYFlow: "Smooth transition to target nodes"
    Runtime->>Store: "clearNodeSelectionRequest()"
```

Sources: [invokeai/frontend/webv2/src/features/workflow/ui/editor/WorkflowSelectionRequestRuntime.tsx:95-180](), [invokeai/frontend/webv2/src/features/workflow/ui/editor/fitWorkflowBounds.ts]()

---

## Performance Constants and Large Graph Scaling

InvokeAI defines optimization thresholds in `performanceConstants.ts` (`[invokeai/frontend/webv2/src/features/workflow/ui/editor/performanceConstants.ts]()`) to adapt rendering strategies for massive workflows. When node counts or edge counts cross specific thresholds, the editor switches to virtualization or unmeasured node estimation.

| Constant Name | Value | Description |
|---|---|---|
| `WORKFLOW_LARGE_GRAPH_NODE_COUNT` | `300` | Node threshold for large graph optimizations |
| `WORKFLOW_LARGE_GRAPH_EDGE_COUNT` | `500` | Edge threshold for large graph optimizations |
| `WORKFLOW_MINIMAP_DELAY_MS` | `450` | Debounce delay for rendering mini-map updates |
| `WORKFLOW_INITIAL_RENDER_NODE_COUNT` | `120` | Max initial nodes rendered before progressive batching |
| `UNMEASURED_WORKFLOW_NODE_SIZE` | `{ height: 160, width: 288 }` | Fallback box dimensions for offscreen nodes |

Sources: [invokeai/frontend/webv2/src/features/workflow/ui/editor/performanceConstants.ts:1-11]()

---

## Editor Hotkeys and Palette Entries

Editor actions integrate with the app-wide command palette and hotkey registration registry. Chords are mapped inside `catalog.ts` and `firstPartyCommands.ts`, grouping workflow navigation, canvas selection, and node editing under scoped contexts.

```mermaid
graph TD
    subgraph "Command & Hotkey Registration"
        Catalog["catalog.ts"]
        FirstPartyCommands["firstPartyCommands.ts"]
        PaletteEntries["palette/entries.ts"]
    end
    
    subgraph "Execution Contexts"
        GlobalScope["Global App Scope (mod+k, mod+,)"]
        WorkflowWidgetScope["Workflow Widget Scope (Copy/Paste/Delete/Undo/Redo)"]
        CommandPalette["Command Palette Integration"]
    end
    
    Catalog --> GlobalScope
    Catalog --> WorkflowWidgetScope
    FirstPartyCommands --> WorkflowWidgetScope
    PaletteEntries --> CommandPalette
```

Sources: [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:1-45](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:71-115](), [invokeai/frontend/webv2/src/workbench/palette/entries.ts:146-161]()

---

# Page: Workflow Library & Persistence

# Workflow Library & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/scripts/mock-backend-fixtures.mjs](invokeai/frontend/webv2/scripts/mock-backend-fixtures.mjs)
- [invokeai/frontend/webv2/scripts/mock-backend-fixtures.test.mjs](invokeai/frontend/webv2/scripts/mock-backend-fixtures.test.mjs)
- [invokeai/frontend/webv2/scripts/run-browser-smoke.mjs](invokeai/frontend/webv2/scripts/run-browser-smoke.mjs)
- [invokeai/frontend/webv2/src/features/queue/README.md](invokeai/frontend/webv2/src/features/queue/README.md)
- [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.test.ts](invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.test.ts)
- [invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts](invokeai/frontend/webv2/src/features/queue/runtime/utilityGraph.ts)
- [invokeai/frontend/webv2/src/features/queue/utility.ts](invokeai/frontend/webv2/src/features/queue/utility.ts)
- [invokeai/frontend/webv2/src/features/workflow/data/README.md](invokeai/frontend/webv2/src/features/workflow/data/README.md)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.test.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.test.ts)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryBrowseStore.ts)
- [invokeai/frontend/webv2/src/features/workflow/data/libraryCache.test.ts](invokeai/frontend/webv2/src/features/workflow/data/libraryCache.test.ts)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/ProjectWorkflowsView.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/ProjectWorkflowsView.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryBrowse.browser.test.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryBrowse.browser.test.tsx)
- [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryDialog.browser.test.tsx](invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryDialog.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/editingController.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/editingController.test.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/transformEditingController.browser.test.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/controllers/transformEditingController.browser.test.ts)

</details>



This page details the technical implementation of InvokeAI's workflow library system within the `webv2` frontend architecture. It covers the server-authoritative browse store (`libraryBrowseStore.ts`), raw record caching (`libraryCache.ts`), virtualized browse/dialog UIs (`WorkflowLibraryDialog.tsx`, `WorkflowLibraryGrid.tsx`), project-scoped workflows (`ProjectWorkflowsView.tsx`), and model-requirement/copy-choice flows (`LibraryCopyChoiceDialog.tsx`).

---

## 1. Browse Store & Library Caching Architecture

The workflow library relies on an account-scoped data layer that separates raw item metadata pagination from demand-driven document enrichment and raw record caching.

* **Server-Authoritative State**: Search queries, categories, visibility states, checked tags, sorting orders, total counts, and per-place totals are governed by backend listings [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-5]().
* **LRU View Records**: The browse store maintains up to eight least-recently-used view records. Each view retains metadata, totals, and logical scroll anchors, but omits parsed workflow documents to limit memory footprint [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-7]().
* **Raw Record Cache (`libraryCache.ts`)**: Independently caches up to 50 raw workflow records, validating them against list revisions and invalidating them on account changes [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-10]().
* **Enrichment Bounds**: Active views maintain a maximum of 60 consecutive metadata entries, populated by concurrent workers that perform revision-aware raw reads, parsing, and model requirement extraction without an accumulated enrichment queue [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-7]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:CodeEntitySpace"
      A["LibraryBrowseStore"] -->|"loadWorkflowLibraryRange"| B["libraryBrowseStore.ts"]
      B -->|"fetchLibraryRange"| C["API Transport"]
      B -->|"cacheLookup"| D["libraryCache.ts"]
      D -->|"rawRecordCache"| E["WorkflowRecords"]
      B -->|"enrichmentWorker"| F["RequirementExtractor"]
    end
```
Sources: [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]()

---

## 2. Workflow Library Dialog & Virtualization UIs

The workflow library interface is structured around a dialog shell (`WorkflowLibraryDialog.tsx`), a high-performance virtualized grid (`WorkflowLibraryGrid.tsx`), and a detail inspector (`WorkflowLibraryDetailPanel.tsx`).

* **Row Virtualization**: `WorkflowLibraryGrid.tsx` virtualizes rows supporting one to six columns based on the account's card size configuration (minimum 150px for small cards, 220px for large cards) [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]().
* **Responsive Layouts**: In narrow viewports, the detail panel collapses into a bottom sheet summary. The underlying grid remains laid out out-of-tab-order to preserve scroll positions and focus anchors [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]().
* **Viewport Caps**: Viewport heights are constrained by column counts (15 rows up to three columns, down to 7 rows for six columns) with restricted overscan buffers to guarantee that loaded identities stay within the 48-card enrichment and 60-position metadata bounds [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]().

```mermaid
graph TD
    subgraph "CodeEntitySpace:WorkflowLibraryUI"
      WLD["WorkflowLibraryDialog.tsx"] --> WLG["WorkflowLibraryGrid.tsx"]
      WLD --> WLDETAIL["WorkflowLibraryDetailPanel.tsx"]
      WLG --> VIRT["VirtualizerEngine"]
      WLG --> LAYOUT["workflowLibraryGridLayout.ts"]
      WLDETAIL --> PREVIEW["WorkflowGraphPreviewPort"]
    end
```
Sources: [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryDialog.browser.test.tsx:1-59](), [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]()

---

## 3. Project Workflows & Copy-Choice Flows

Workflows can be managed globally in the library or scoped locally to specific user projects via `ProjectWorkflowsView.tsx`.

* **Project Scoping**: Project workflows utilize the same virtualized row infrastructure as the global library but operate directly over project-owned collections without issuing global library network requests [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]().
* **Copy-Choice Flows (`LibraryCopyChoiceDialog.tsx`)**: When importing or duplicating workflows that have unsatisfied model requirements, the copy-choice host guides users through mapping missing model architectures to locally available assets [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryDialog.browser.test.tsx:1-59]().

```mermaid
graph TD
    subgraph "CodeEntitySpace:ProjectAndCopyFlows"
      PWV["ProjectWorkflowsView.tsx"] --> PGRAPH["ProjectGraphState"]
      PWV --> WFLIB["Library Workflow Integration"]
      CCX["LibraryCopyChoiceHost"] --> CCHOICE["LibraryCopyChoiceDialog.tsx"]
      CCHOICE --> REQS["WorkflowModelRequirement"]
      CCHOICE --> STORE["workflowUiStore.ts"]
    end
```
Sources: [invokeai/frontend/webv2/src/features/workflow/ui/library/WorkflowLibraryDialog.browser.test.tsx:1-59](), [invokeai/frontend/webv2/src/features/workflow/data/README.md:1-11]()

---

# Page: Documentation Site & Internationalization

# Documentation Site & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/README.md](docs/README.md)
- [docs/src/content/docs/configuration/02.docker.mdx](docs/src/content/docs/configuration/02.docker.mdx)
- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json](invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



This parent section provides an overview of the Astro and Starlight-based documentation site, generated documentation artifacts, the in-app documentation search index, and the internationalization (i18n) infrastructure powering the InvokeAI frontend workbench. 

InvokeAI maintains both its public user manuals and its application-integrated help systems through these subsystems. For comprehensive technical details, consult the child pages:
- For content organization, generated settings, link checking, and the in-app search index, see [Docs Site Structure & Generated Content](#10.1).
- For translation bundle layouts, `react-i18next` integration, and localization conventions, see [Localization](#10.2).

## Documentation Site & Search Integration Architecture

The public documentation site is compiled using Astro Starlight from Markdown and MDX sources located in the repository `docs/` directory [docs/README.md:1](). Concurrently, the frontend workbench embeds a subset of this documentation metadata through a pre-generated search index (`docsSearchIndex.json`) [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1](), enabling users to query help topics directly from the command palette.

### Diagram: Documentation and Search Index Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Documentation Source Space"]
        MarkdownFiles["docs/content/docs/**/*.mdx"]
        ConfigYaml["docs/config/locales.mjs"]
    end

    subgraph "CodeEntitySpace" ["Astro & Workbench Code Entities"]
        StarlightCompiler["Astro Starlight Build Engine"]
        SearchIndexJson["invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json"]
        CommandPalette["CommandPalette Component"]
    end

    MarkdownFiles --> StarlightCompiler
    ConfigYaml --> StarlightCompiler
    MarkdownFiles --> SearchIndexJson
    SearchIndexJson --> CommandPalette
```

Sources: [docs/README.md:1](), [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1]()

For details on configuration and build pipelines, see [Docs Site Structure & Generated Content](#10.1).

## Internationalization & Localization Architecture

The InvokeAI web workbench implements runtime internationalization via `react-i18next` [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:35](). Translation bundles are structured hierarchically under public asset directories, with English acting as the absolute source of truth (`en.json`) [invokeai/frontend/webv2/public/locales/en.json:1]().

### Diagram: Translation Bundle and Runtime Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Translation Content Space"]
        EnglishSource["invokeai/frontend/webv2/public/locales/en.json"]
        CrowdinSync["Crowdin Localization Workflow"]
    end

    subgraph "CodeEntitySpace" ["Runtime i18n Entities"]
        I18nextInstance["createInstance() i18n"]
        InitReactI18next["initReactI18next Provider"]
        UseTranslationHook["useTranslation() hook"]
        ReactComponents["UI Components & Widgets"]
    end

    EnglishSource --> CrowdinSync
    CrowdinSync --> EnglishSource
    EnglishSource --> I18nextInstance
    I18nextInstance --> InitReactI18next
    InitReactI18next --> UseTranslationHook
    UseTranslationHook --> ReactComponents
```

Sources: [invokeai/frontend/webv2/public/locales/en.json:1](), [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx:35](), [docs/README.md:13]()

For details on translation keys, pluralization rules, and contributor workflows, see [Localization](#10.2).

---

# Page: Docs Site Structure & Generated Content

# Docs Site Structure & Generated Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/README.md](docs/README.md)
- [docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx](docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx)
- [docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx](docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx)
- [docs/src/content/docs/configuration/02.docker.mdx](docs/src/content/docs/configuration/02.docker.mdx)
- [docs/src/generated/settings.json](docs/src/generated/settings.json)
- [invokeai/app/services/config/config_default.py](invokeai/app/services/config/config_default.py)
- [invokeai/app/util/tiny_autoencoder_previews.py](invokeai/app/util/tiny_autoencoder_previews.py)
- [invokeai/backend/model_manager/configs/tiny_autoencoder.py](invokeai/backend/model_manager/configs/tiny_autoencoder.py)
- [invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py](invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py)
- [invokeai/backend/tiny_autoencoder/preview.py](invokeai/backend/tiny_autoencoder/preview.py)
- [invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json](invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json)
- [tests/app/services/model_manager/test_model_record_changes.py](tests/app/services/model_manager/test_model_record_changes.py)
- [tests/app/util/test_tiny_autoencoder_previews.py](tests/app/util/test_tiny_autoencoder_previews.py)

</details>



This page details the organization of the InvokeAI documentation site (`docs/src`), the pipeline for generating configuration references (`docs/src/generated/settings.json`) from backend Pydantic models, link validation frameworks, and the integration of the in-app documentation search index (`docsSearchIndex.json`) within the React frontend workbench.

---

## 1. Documentation Content Organization (`docs/src`)

The InvokeAI documentation site is built using [Astro](https://astro.build/) and the [Starlight](https://starlight.astro.build/) documentation framework. Source files reside under the `docs/src/content/docs/` directory and are organized into thematic categories that map to user workflows, configuration parameters, and developer guidelines.

### Directory Structure & Taxonomy
* **`start-here/`**: Installation guides, hardware requirements, and upgrade paths (`installation.md`, `system-requirements.md`, `upgrading.md`).
* **`users-guide/`**: End-user documentation covering the workbench, canvas, gallery, workflows, and image generation advanced topics (e.g., `Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx`).
* **`configuration/`**: Server configuration, environment variables, `invokeai.yaml` reference, and deployment strategies (Docker, multi-user).
* **`development/` & `contributing/`**: Developer setup, testing suites, model contribution guidelines, and architecture specs.

```mermaid
graph TD
    A["Astro Starlight Root (docs/src)"] --> B["start-here/"]
    A --> C["users-guide/"]
    A --> D["configuration/"]
    A --> E["generated/"]
    
    C --> C1["03.Models/"]
    C --> C2["04.Image Generation/"]
    C2 --> C3["Advanced Topics/tiny-autoencoder-previews.mdx"]
    
    D --> D1["invokeai-yaml.mdx"]
    E --> E1["settings.json"]

    subgraph "Natural Language & Markdown Space"
        C3
        D1
    end

    subgraph "Generated Assets Space"
        E1
    end
```

Sources:
- `docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx:1-6` ()
- `docs/src/generated/settings.json:1-15` ()

---

## 2. Generated Configuration Reference (`settings.json`)

To keep documentation synchronized with backend configuration options, InvokeAI automatically generates a structured JSON reference (`docs/src/generated/settings.json`) from its core application settings definition.

### Implementation and Data Flow
The configuration schema is defined in python via `InvokeAIAppConfig`, inheriting from `BaseSettings` (`pydantic_settings`). 

```python
class InvokeAIAppConfig(BaseSettings):
    """Invoke's global app configuration."""
    host: str = Field(default="127.0.0.1", description="IP address to bind to...")
    port: int = Field(default=9090, description="Port to bind to.")
    # ...
```
* `invokeai/app/services/config/config_default.py:76-115` ()

A build or documentation script inspects `InvokeAIAppConfig` fields, extracting default values, descriptions, environment variable mappings (`INVOKEAI_*`), and type constraints to populate `docs/src/generated/settings.json`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["InvokeAIAppConfig (config_default.py)"] -->|Introspect Fields & Metadata| B["Config Generator Script"]
    end

    subgraph "Artifact Space"
        B -->|Serialize Schema| C["docs/src/generated/settings.json"]
    end

    subgraph "Natural Language Space"
        C -->|Rendered in Starlight| D["All Settings Documentation Page"]
    end
```

### JSON Schema Structure
Each entry in `settings.json` contains metadata used by both the documentation site and external tooling:
* `name`: The attribute name on `InvokeAIAppConfig`.
* `env_var`: Associated environment variable (`INVOKEAI_HOST`, `INVOKEAI_PORT`, etc.).
* `default`: The default fallback value.
* `type`: Python type string representation.
* `description`: Docstring or Field description.
* `category`: Grouping category (e.g., `WEB`, `PATHS`, `MISC FEATURES`).

Sources:
- `invokeai/app/services/config/config_default.py:76-115` ()
- `docs/src/generated/settings.json:1-35` ()

---

## 3. In-App Documentation Search Index (`docsSearchIndex.json`)

To allow users to search documentation directly from the webv2 workbench interface without leaving the app, InvokeAI embeds a pre-compiled search index: `invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json`.

### Structure of the Index
The search index divides content into high-level `topics` and specific `pages` with their respective header anchors (`h`):

```json
{
  "topics": [
    {"l": "Get Started", "d": "Install, requirements, upgrades", "s": "start-here/installation"},
    {"l": "Guide", "d": "Workbench, canvas, gallery, workflows", "s": "users-guide/workbench/introduction"}
  ],
  "pages": [
    {
      "s": "start-here/installation",
      "t": "Simple Installation",
      "c": 0,
      "h": [["invoke-launcher", "Invoke Launcher"], ["updating", "Updating"]]
    }
  ]
}
```
* `invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1-15` ()

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["CommandPaletteComponent"] -->|Loads statically| B["docsSearchIndex.json"]
    end

    subgraph "Natural Language Space"
        B -->|Displays Topics & Anchors| C["In-App Search Modal (Webv2)"]
    end
```

Sources:
- `invokeai/frontend/webv2/src/workbench/palette/docsSearchIndex.json:1-15` ()

---

## 4. Guidance Links & Validation Checks

Maintaining integrity across hundreds of Markdown (`.md`) and MDX (`.mdx`) files involves automated link checking and schema validation.

### Validation Principles
1. **Internal Anchor Integrity**: Relative links and header hashes (`#all-settings`) are checked against target document headings during CI or documentation builds.
2. **Generated Schema Freshness**: CI checks ensure that `docs/src/generated/settings.json` matches the current `InvokeAIAppConfig` definition, preventing drift between code changes and documentation references.
3. **External Provider Fields**: Configuration properties related to external providers (such as OpenAI, Gemini, or Alibaba Cloud keys) are validated against reserved prefix rules (`RESERVED_BASE_URL_PREFIXES`) to prevent API routing collisions.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["InvokeAIAppConfig"] -->|Config Schema Check| B["CI Test Suite"]
    end

    subgraph "Documentation Space"
        C["Markdown / MDX Files"] -->|Link & Anchor Validation| B
        D["docs/src/generated/settings.json"] -->|Drift Check| B
    end
```

Sources:
- `invokeai/app/services/config/config_default.py:41-56` ()
- `docs/src/generated/settings.json:1-25` ()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



This document describes the internationalization (i18n) and localization platform module in InvokeAI (`invokeai/frontend/webv2`), explaining how multi-language support, translation bundles (`public/locales/en.json`), and dynamic translation interpolation are integrated into the React application.

Sources:
- [invokeai/frontend/webv2/package.json:69-78]()
- [invokeai/frontend/webv2/public/locales/en.json:1-196]()

## Architecture Overview

InvokeAI's localization platform is built on `i18next` and `react-i18next` (`@platform/i18n`), handling dynamic bundle loading via `i18next-http-backend`, language fallback resolution, and runtime selection.

```mermaid
flowchart TB
    subgraph "Translation Storage"
        en_json["public/locales/en.json"]
        other_locales["public/locales/{lang}.json"]
    end

    subgraph "Platform Module [src/platform/i18n]"
        i18next_instance["i18next Instance"]
        I18nextProvider["I18nextProvider"]
        useTranslation["useTranslation Hook"]
    end

    subgraph "UI Code Entities"
        CommandPalette["CommandPalette.tsx"]
        SettingsModal["SettingsModal.tsx"]
        WorkbenchShell["WorkbenchShell.tsx"]
    end

    en_json -->|"i18next-http-backend"| i18next_instance
    other_locales -->|"i18next-http-backend"| i18next_instance
    i18next_instance --> I18nextProvider
    I18nextProvider --> useTranslation
    useTranslation -->|"t('common.actions')"| CommandPalette
    useTranslation -->|"t('commandPalette.title')"| SettingsModal
    useTranslation -->|"t('betaNotice.title')"| WorkbenchShell
```

Sources:
- [invokeai/frontend/webv2/package.json:69-70]()
- [invokeai/frontend/webv2/public/locales/en.json:1-196]()

## Translation Bundle Structure (`public/locales/en.json`)

All base English translation strings are maintained in `invokeai/frontend/webv2/public/locales/en.json`. Keys are structured hierarchically by functional domain (e.g., `betaNotice`, `commandPalette`, `common`, `settings`).

### Translation Key Hierarchy

```mermaid
graph TD
    Root["en.json Root"] --> betaNotice["betaNotice"]
    Root --> commandPalette["commandPalette"]
    Root --> common["common"]
    
    betaNotice --> body["body"]
    betaNotice --> dismiss["dismiss"]
    betaNotice --> title["title"]
    
    commandPalette --> cp_title["title"]
    commandPalette --> cp_actions["actions"]
    commandPalette --> cp_groups["groups"]
    commandPalette --> cp_settings["settings"]
    
    common --> reqTimedOut["requestTimedOut"]
    common --> donate["donateToInvokeAI"]
    common --> actions["actions"]
    common --> active["active"]
```

Sources:
- [invokeai/frontend/webv2/public/locales/en.json:1-196]()

### Translation Key Schema and Pluralization

Translation entries support dynamic interpolation using double curly braces (e.g., `{{hotkey}}`, `{{count}}`) and i18next pluralization suffixes (e.g., `_one`, `_other`):

```json
{
  "commandPalette": {
    "buttonTooltip": "Command palette ({{hotkey}})",
    "placeholders": {
      "root": "Search commands, settings, and more…"
    }
  },
  "common": {
    "activeFilterCount_one": "{{count}} filter active",
    "activeFilterCount_other": "{{count}} filters active"
  }
}
```

Sources:
- [invokeai/frontend/webv2/public/locales/en.json:9-182]()

## Integration with React Components

React components integrate with the i18n subsystem via the `useTranslation` hook provided by `react-i18next`.

### Translation Lookup Flow

```mermaid
sequenceDiagram
    participant Component as "UI Component (e.g., CommandPalette)"
    participant i18nHook as "useTranslation()"
    participant i18nextCore as "i18next instance"
    participant LocaleFile as "public/locales/en.json"

    Component->>i18nHook: "Call useTranslation()"
    i18nHook-->>Component: "Return { t, i18n }"
    Component->>i18nextCore: "Invoke t('commandPalette.title')"
    i18nextCore->>LocaleFile: "Lookup 'commandPalette.title'"
    LocaleFile-->>i18nextCore: "Command palette"
    i18nextCore-->>Component: "Rendered translated string"
```

Sources:
- [invokeai/frontend/webv2/public/locales/en.json:9-10]()
- [invokeai/frontend/webv2/package.json:78]()

## Conventions for Adding Translated Strings

When contributing new features or UI components to `invokeai/frontend/webv2`, developers must adhere to the following translation guidelines:

1. **Base File Priority**: Add all new keys to `public/locales/en.json` first under the appropriate domain namespace (or create a dedicated namespace object).
2. **Key Naming**: Use camelCase for keys and descriptive hierarchical nesting (e.g., `workbench.settings.toggles.confirmImageDeletion`).
3. **Pluralization**: For countable entities, define explicit `_one` and `_other` suffix keys as demonstrated in `common.activeFilterCount_one`.
4. **Interpolation**: Use double curly braces `{{variableName}}` for dynamic variable substitution rather than string concatenation.

Sources:
- [invokeai/frontend/webv2/public/locales/en.json:147-182]()

---

# Page: Testing, CI & Contributing

# Testing, CI & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-metadata-checks.yml](.github/workflows/pr-metadata-checks.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [scripts/check_pr_metadata.py](scripts/check_pr_metadata.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_check_pr_metadata.py](tests/test_check_pr_metadata.py)

</details>



This section provides an overview of the test suites, continuous integration (CI) workflows, and contribution guidelines used across the InvokeAI codebase. It details how the system validates Python tests, enforces PR metadata rules, and structures code contributions.

For detailed documentation, refer to the child pages:
- [Python Test Suite & Fixtures](#11.1)
- [CI Workflows & Release Tooling](#11.2)
- [Contributing New Models & Nodes](#11.3)

---

## 11.1. Python Test Suite & Fixtures

The Python test suite is organized within the `tests/` directory and utilizes `pytest` as its runner, with global configurations and test fixtures defined in `tests/conftest.py` [tests/conftest.py:1-50](). The environment handles platform-specific constraints, device management, and database state initialization.

The test suite incorporates specialized testing fixtures for database states, model identification using a stripped-model corpus, end-to-end family scripts, and working-memory calibration benchmarks.

```mermaid
graph TD
    subgraph "Test Suite Layout"
        Conftest["tests/conftest.py"]
        TestNodes["tests/test_nodes.py"]
        TestMetadata["tests/test_check_pr_metadata.py"]
        ModelManagerFixtures["tests/backend/model_manager/"]
    end
    
    subgraph "Execution Context"
        PytestRunner["pytest"]
        TorchSDPA["torch._C._get_sdp_priority_order()"]
        SqliteDB["tests/fixtures/sqlite_database.py"]
    end
    
    PytestRunner --> Conftest
    Conftest --> TorchSDPA
    Conftest --> SqliteDB
    Conftest --> ModelManagerFixtures
```

For details, see [Python Test Suite & Fixtures](#11.1).

Sources:
- [tests/conftest.py:1-78]()

---

## 11.2. CI Workflows & Release Tooling

InvokeAI automates validation and testing via GitHub Actions workflows. The main python tests workflow (`.github/workflows/python-tests.yml`) executes tests across a matrix of operating systems (Linux CPU, macOS default, Windows CPU/ffmpeg/ARM64) [.github/workflows/python-tests.yml:46-58](). PR metadata enforcement is managed by `.github/workflows/pr-metadata-checks.yml` [.github/workflows/pr-metadata-checks.yml:1-10](), running the validation script `scripts/check_pr_metadata.py` [scripts/check_pr_metadata.py:1-10]() to verify conventional commit titles and template compliance [tests/test_check_pr_metadata.py:1-10]().

```mermaid
graph LR
    subgraph "CI & Metadata Validation"
        PRWorkflow[".github/workflows/pr-metadata-checks.yml"]
        PythonTestsWorkflow[".github/workflows/python-tests.yml"]
        CheckScript["scripts/check_pr_metadata.py"]
        TestMetadataScript["tests/test_check_pr_metadata.py"]
    end
    
    subgraph "Execution Rules"
        ConventionalCommits["Conventional Commit Title Check"]
        PRTemplateCheck["Template Section Order Check"]
        MatrixRunner["Matrix Platform Runners"]
    end
    
    PRWorkflow --> CheckScript
    TestMetadataScript --> CheckScript
    CheckScript --> ConventionalCommits
    CheckScript --> PRTemplateCheck
    PythonTestsWorkflow --> MatrixRunner
```

For details, see [CI Workflows & Release Tooling](#11.2).

Sources:
- [.github/workflows/python-tests.yml:1-125]()
- [.github/workflows/pr-metadata-checks.yml:1-46]()
- [scripts/check_pr_metadata.py:1-53]()
- [tests/test_check_pr_metadata.py:1-45]()

---

## 11.3. Contributing New Models & Nodes

Integrating new model architectures and custom node packs requires adherence to core architectural contracts. New model contributions involve configuring model loaders, registration factories, working memory estimations, and quantization support. Similarly, custom node development extends the execution graph via `BaseInvocation` patterns.

```mermaid
graph TD
    subgraph "Contribution Integration"
        ModelConfig["Model Configuration & Identification"]
        ModelLoader["Model Loader Registry"]
        NodeExtension["BaseInvocation Custom Nodes"]
    end
    
    subgraph "Validation & Testing"
        PytestSuite["pytest tests/"]
        MetadataCheck["scripts/check_pr_metadata.py"]
    end
    
    ModelConfig --> ModelLoader
    ModelLoader --> PytestSuite
    NodeExtension --> PytestSuite
    MetadataCheck --> PytestSuite
```

For details, see [Contributing New Models & Nodes](#11.3).

Sources:
- [scripts/check_pr_metadata.py:1-15](), [tests/conftest.py:30-50]()

---

# Page: Python Test Suite & Fixtures

# Python Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/calibrate_flux3_denoise_working_memory.py](scripts/calibrate_flux3_denoise_working_memory.py)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py](tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope
This page documents the InvokeAI Python test suite architecture located under the `tests/` directory and related calibration scripts under `scripts/`. It covers the test directory layout, root `conftest.py` initialization and fixtures, the stripped-model state dictionary corpus used for offline architecture/format identification testing, family end-to-end scripts, and the working-memory calibration framework.

---

## 1. Test Suite Layout & Execution Conventions
The python tests are housed in the `tests/` directory, adhering to specific execution conventions documented for agents and developers in `tests/AGENTS.md` [tests/AGENTS.md:1-21](). Tests are structured by backend subsystems (`tests/app/`, `tests/backend/`) [tests/AGENTS.md:3]().

Execution leverages `pytest` via `uv run --no-sync pytest` [tests/AGENTS.md:9](). When executing locally or in CI environments, `pytest-xdist` manages parallel worker distribution [tests/AGENTS.md:8-9](). The configuration enforces module-level isolation, real temporary SQLite databases, filesystem isolation, and mocked expensive models or hardware [tests/AGENTS.md:5-6]().

Specialized pytest markers include:
- `slow`: Excluded by default and in CI; measures hardware or timing characteristics under quiet conditions [tests/AGENTS.md:12]().
- `ffmpeg`: Applied when tests execute the `ffmpeg` binary or load `libav` bindings [tests/AGENTS.md:19]().
- `platform_independent`: Applied only when outcomes are invariant across operating systems and dependency sets [tests/AGENTS.md:18]().

```mermaid
graph TD
    A["InvokeAI Test Runner"] --> B["pytest CLI"]
    B --> C["tests/conftest.py Session Bootstrap"]
    C --> D["pytest-xdist Worker Pool"]
    D --> E["tests/app/ Subsuite"]
    D --> F["tests/backend/ Subsuite"]
    
    subgraph "Execution Rules"
    G["AGENTS.md Conventions"] --> H["Real Temp SQLite/Filesystem"]
    G --> I["Mocked External Hardware/Models"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Test Suite Execution & Worker Distribution*

Sources: `tests/AGENTS.md:1-22()`, `tests/conftest.py:1-122()`

---

## 2. Root Test Fixtures & Environment Configuration
The file `tests/conftest.py` acts as the primary pytest configuration module, setting up global hooks, platform-specific shims, PyTorch Scaled Dot-Product Attention (SDPA) kernel ranking expectations, and database fixtures [tests/conftest.py:1-122]().

### Platform Shims & SDPA Prioritization
On Windows ARM64 platforms lacking CUDA hardware during test runs, `tests/conftest.py` invokes `install_cuda_stream_capture_shim()` from `invokeai.backend.util.devices` [tests/conftest.py:47-68](). 

PyTorch's SDPA priority order (`torch._C._get_sdp_priority_order()`) is evaluated at session start to map expected kernel fallbacks (`_TORCH_SDPA_ORDER_AT_START`, `_INSTALLED_SDPA_ORDER_BY_TORCH_ORDER`, `_PINNED_SDPA_ORDERS_BY_TORCH_ORDER`) [tests/conftest.py:70-109]().

### Configuration Hook (`pytest_configure`)
The `pytest_configure` hook checks the `INVOKEAI_TEST_WITHOUT_FFMPEG` environment variable [tests/conftest.py:112-122](). If set to `"1"` (simulating headless Windows environments without ffmpeg codecs), it patches `imageio_ffmpeg._utils._get_ffmpeg_exe` to return `None`, preventing test suites dependent on video decoding binaries from crashing during initialization [tests/conftest.py:112-122]().

Sources: `tests/conftest.py:1-122()`

---

## 3. Stripped-Model Corpus & Identification Headers
Model identification tests utilize static fixtures storing raw state dictionary keys and metadata without heavy tensor payloads. These corpus headers live under `tests/backend/model_manager/load/state_dicts/` [tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py:1-90]().

For example, `tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8.py` defines state dictionary key maps and metadata for unsloth's torchao FP8 build of FLUX.3 Image Klein [tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py:1-15]().

```python
state_dict_keys: dict[str, tuple[list[int], str]] = {
    "context_embedder.weight": ([3072, 20480], "BF16"),
    "early_stream_modulations.image.linear.weight": ([9216, 3072], "BF16"),
    ...
}
```
*Code excerpt structure mapping key patterns to tensor dimensions and datatypes for architectural probe testing [tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py:17-83]().*

Metadata headers capture format versions and quantification schemes to verify model loader dispatch logic without downloading multi-gigabyte checkpoints:

```python
metadata: dict[str, str] = {
    "unsloth_format": "unsloth_prequant_transformer_state_dict_v1",
    "unsloth_metadata": '{"family": "flux.3-klein", "scheme": "fp8"}',
}
```
*Metadata capture snippet [tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py:85-90]().*

Sources: `tests/backend/model_manager/load/state_dicts/flux3_klein_torchao_fp8_keys.py:1-91()`

---

## 4. Working-Memory Calibration & E2E Verification Scripts
Working-memory estimation models are calibrated using measurement scripts such as `scripts/calibrate_flux3_denoise_working_memory.py` [scripts/calibrate_flux3_denoise_working_memory.py:1-900]().

### Measurement Architecture & Data Flow
A measurement run records the memory demand of a single transformer forward pass within an isolated process (`scripts/working_memory/fresh_points.py`) [scripts/calibrate_flux3_denoise_working_memory.py:1-22](). 

```mermaid
graph TD
    A["Calibration Script Entrypoint<br/>scripts/calibrate_flux3_denoise_working_memory.py"] --> B["Fresh Child Process<br/>scripts/working_memory/fresh_points.py"]
    B --> C["Server Runtime Setup<br/>invokeai/app/run_app.py apply_server_runtime"]
    C --> D["Torch Allocator & Cache Reset"]
    D --> E["Cold & Warm Forward Passes"]
    E --> F["Driver Counter & Torch Reserved/Allocated Peak Measurement"]
    F --> G["Working Memory Estimate Validation"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Working-Memory Calibration Data Flow*

### Operational Modes
The calibration runner operates in multiple execution modes:
- `fit`: Evaluates the standard fit grid across target datatypes (`bfloat16`, `float16`, `float32`), sequence lengths, and reference image counts [scripts/calibrate_flux3_denoise_working_memory.py:45-53]().
- `large`: Evaluates long-sequence extremes (e.g., high-resolution image inputs combined with multiple multi-megapixel reference images) [scripts/calibrate_flux3_denoise_working_memory.py:54-57]().
- `math`: Forces SDPA onto the pure math kernel to contrast materialization costs against kernel approximations [scripts/calibrate_flux3_denoise_working_memory.py:58-59]().
- `real`: Loads released safetensors checkpoints straight onto the device to validate estimates against production weights [scripts/calibrate_flux3_denoise_working_memory.py:60-72]().

Sources: `scripts/calibrate_flux3_denoise_working_memory.py:1-901()`

---

# Page: CI Workflows & Release Tooling

# CI Workflows & Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-metadata-checks.yml](.github/workflows/pr-metadata-checks.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [docs/src/content/docs/development/Setup/dev-environment.mdx](docs/src/content/docs/development/Setup/dev-environment.mdx)
- [invokeai/version/invokeai_version.py](invokeai/version/invokeai_version.py)
- [scripts/check_platform_locks.py](scripts/check_platform_locks.py)
- [scripts/check_pr_metadata.py](scripts/check_pr_metadata.py)
- [tests/test_check_platform_locks.py](tests/test_check_platform_locks.py)
- [tests/test_check_pr_metadata.py](tests/test_check_pr_metadata.py)

</details>



## Purpose and Scope
This page documents the continuous integration (CI) pipelines, repository metadata governance scripts, platform lock verification mechanisms, and version management tools that govern the InvokeAI codebase. The release tooling ensures strict adherence to Conventional Commits, validates cross-platform dependency resolution for specialized hardware targets (`linux/aarch64` and Windows on ARM64), and orchestrates multi-platform test matrices via GitHub Actions.

Sources: `[ .github/workflows/python-tests.yml:1-45 ]()`, `[ .github/workflows/pr-metadata-checks.yml:1-30 ]()`

## GitHub Actions Workflows & Test Matrices
The Python test suite is executed across a multi-platform matrix defined in `.github/workflows/python-tests.yml` [ .github/workflows/python-tests.yml:46-116](). The workflow manages concurrency by canceling superseded runs per pull request while preserving main branch runs [ .github/workflows/python-tests.yml:33-44]().

Optimization steps include restoring Git LFS caches using `actions/cache@v5` [ .github/workflows/python-tests.yml:131-138]() and evaluating whether Python files have changed using `tj-actions/changed-files` [ .github/workflows/python-tests.yml:143-158]() unless `always_run` is explicitly requested [ .github/workflows/python-tests.yml:20-31]().

### Diagram: Python Tests Workflow Architecture
```mermaid
graph TD
    Trigger["GitHubEventOrPR"] --> wf["python-tests.yml"]
    wf --> conc["ConcurrencyGroup: python-tests-${{ github.run_id }}"]
    wf --> mat["MatrixStrategy: linux-cpu, macos-default, windows-cpu, windows-ffmpeg, windows-arm64"]
    mat --> stepCheckout["actions/checkout@v6"]
    stepCheckout --> stepCache["actions/cache@v5 (LFS Cache)"]
    stepCache --> stepChanged["tj-actions/changed-files (Check python files)"]
    stepChanged --> stepSync["uv sync --extra ... (Environment Setup)"]
    stepSync --> stepPytest["pytest (Run tests with pytest-workers)"]
```
Sources: `[ .github/workflows/python-tests.yml:1-158 ]()`

## PR Metadata & Contribution Enforcement
Pull request titles and descriptions are automatically validated by `.github/workflows/pr-metadata-checks.yml` [ .github/workflows/pr-metadata-checks.yml:9-47](), which invokes `scripts/check_pr_metadata.py` [ scripts/check_pr_metadata.py:1-117](). The validation logic is thoroughly tested in `tests/test_check_pr_metadata.py` [ tests/test_check_pr_metadata.py:1-188]().

Key validation rules implemented in `scripts/check_pr_metadata.py`:
- **Conventional Commits**: Titles must match `TITLE_RE` with valid types (e.g., `feat`, `fix`, `docs`, `ci`, `refactor`) [ scripts/check_pr_metadata.py:15-29](). GitHub's Revert button format is also recognized (`REVERT_RE`) [ scripts/check_pr_metadata.py:27-39]().
- **Forbidden Terms**: Mentions of the legacy frontend package name (`webv2`) in the PR title are strictly prohibited (`FORBIDDEN_TITLE_WORD = "webv2"`) [ scripts/check_pr_metadata.py:32-52]().
- **Template Order**: PR bodies must contain required sections (`Summary`, `QA Instructions`, `Review`, `Checklist`) in the exact sequence defined by `.github/pull_request_template.md` [ scripts/check_pr_metadata.py:17-25]() [ scripts/check_pr_metadata.py:86-103]().
- **Robust Parsing**: `body_headings()` correctly strips Markdown code fences (`FENCE_RE`) and HTML comments (`COMMENT_START_RE`) to avoid false-positive heading matches [ scripts/check_pr_metadata.py:55-83]().

### Diagram: PR Metadata Validation Data Flow
```mermaid
graph TD
    githubAction[".github/workflows/pr-metadata-checks.yml"] --> passEnv["Pass PR_TITLE & PR_BODY via Environment"]
    passEnv --> scriptMain["scripts/check_pr_metadata.py:main()"]
    scriptMain --> checkTitle["check_title(title)"]
    scriptMain --> checkBody["check_body(body)"]
    checkTitle --> titleRegex["TITLE_RE & REVERT_RE Check"]
    checkBody --> bodyHeadings["body_headings(body)"]
    bodyHeadings --> fenceFilter["FENCE_RE & COMMENT_START_RE Filtering"]
    checkBody --> sectionOrder["SECTIONS Order & Required Check"]
    titleRegex --> exitCode["Exit 1 on Failure / Exit 0 on Success"]
    sectionOrder --> exitCode
```
Sources: `[ .github/workflows/pr-metadata-checks.yml:1-47 ]()`, `[ scripts/check_pr_metadata.py:1-117 ]()`, `[ tests/test_check_pr_metadata.py:1-188 ]()`

## Platform Lock Verification & Dependency Checks
Because certain target platforms cannot be fully exercised on standard x64 CI runners, `scripts/check_platform_locks.py` asserts that `uv.lock` correctly specifies installable package closures for `linux/aarch64` and `win32/ARM64` (NVIDIA RTX Spark) [ scripts/check_platform_locks.py:1-22](). The test suite in `tests/test_check_platform_locks.py` validates this script against synthetic lockfile shapes [ tests/test_check_platform_locks.py:1-179]().

The script utilizes the `Platform` dataclass to specify environment markers, acceptable wheel tags, registry source URLs (such as `NVIDIA_WIN_ARM64_REGISTRY` and `PYTORCH_CU130_REGISTRY`), and closure checking policies [ scripts/check_platform_locks.py:44-118]().

### Diagram: Platform Lock Verification Architecture
```mermaid
graph TD
    cli["CI / Manual Execution"] --> scriptLock["scripts/check_platform_locks.py"]
    scriptLock --> platMap["PLATFORMS Registry: aarch64, win_arm64"]
    platMap --> platAarch["Platform: linux/aarch64"]
    platMap --> platWin["Platform: win32/ARM64"]
    platAarch --> torchCheck["Validate PyTorch cu130 / CPU Fallback Registries"]
    platWin --> closureWalk["Walk Whole Closure & Check sdist_allowlist"]
    torchCheck --> assertLock["Assert uv.lock Compliance"]
    closureWalk --> assertLock
```
Sources: `[ scripts/check_platform_locks.py:1-144 ]()`, `[ tests/test_check_platform_locks.py:1-179 ]()`

## Version Management & Development Setup
Version numbering is centrally defined in `invokeai/version/invokeai_version.py` [ invokeai/version/invokeai_version.py:1-2]():
```python
__version__ = "7.0.0-beta.1-post1"
```
This version identifier is imported across backend services, CLI entrypoints, and API headers.

For development environments, the project relies on `uv` for lightning-fast environment synchronization and dependency management, as outlined in the developer setup guide [ docs/src/content/docs/development/Setup/dev-environment.mdx:46-64]():
- **Git LFS**: Large assets and test models require `git lfs pull` [ docs/src/content/docs/development/Setup/dev-environment.mdx:36-45]().
- **Editable Sync**: Developers use `uv sync` with extras such as `dev`, `test`, `cuda`, and `xformers` to set up editable installations [ docs/src/content/docs/development/Setup/dev-environment.mdx:50-64]().

Sources: `[ invokeai/version/invokeai_version.py:1-2 ]()`, `[ docs/src/content/docs/development/Setup/dev-environment.mdx:1-135 ]()`

---

# Page: Contributing New Models & Nodes

# Contributing New Models & Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/Local Models/krea-2.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/krea-2.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image-2-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/qwen-image-2-1.mdx)
- [docs/src/content/docs/contributing/new-model-integration.mdx](docs/src/content/docs/contributing/new-model-integration.mdx)
- [docs/src/content/docs/development/Architecture/model-manager.mdx](docs/src/content/docs/development/Architecture/model-manager.mdx)
- [docs/src/content/docs/development/Guides/creating-node-pack.mdx](docs/src/content/docs/development/Guides/creating-node-pack.mdx)
- [invokeai/app/api/trusted_routes.py](invokeai/app/api/trusted_routes.py)
- [invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py](invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py)
- [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py](invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py)
- [invokeai/app/run_app.py](invokeai/app/run_app.py)
- [invokeai/backend/model_manager/starter_models/__init__.py](invokeai/backend/model_manager/starter_models/__init__.py)
- [invokeai/backend/model_manager/starter_models/anima.py](invokeai/backend/model_manager/starter_models/anima.py)
- [invokeai/backend/model_manager/starter_models/flux.py](invokeai/backend/model_manager/starter_models/flux.py)
- [invokeai/backend/model_manager/starter_models/krea_2.py](invokeai/backend/model_manager/starter_models/krea_2.py)
- [invokeai/backend/model_manager/starter_models/moss_image.py](invokeai/backend/model_manager/starter_models/moss_image.py)
- [invokeai/backend/qwen_image_2_1/vae.py](invokeai/backend/qwen_image_2_1/vae.py)
- [invokeai/backend/working_memory/bounds.py](invokeai/backend/working_memory/bounds.py)
- [invokeai/backend/working_memory/data/qwen_image_2_1_vae.json](invokeai/backend/working_memory/data/qwen_image_2_1_vae.json)
- [invokeai/backend/working_memory/fit.py](invokeai/backend/working_memory/fit.py)
- [invokeai/backend/working_memory/spec.py](invokeai/backend/working_memory/spec.py)
- [scripts/calibrate_qwen_image_2_1_vae_working_memory.py](scripts/calibrate_qwen_image_2_1_vae_working_memory.py)
- [tests/app/api/test_trusted_route_guard.py](tests/app/api/test_trusted_route_guard.py)
- [tests/app/invocations/test_qwen_image_2_1_nodes.py](tests/app/invocations/test_qwen_image_2_1_nodes.py)
- [tests/backend/model_manager/test_starter_models.py](tests/backend/model_manager/test_starter_models.py)

</details>



This page provides comprehensive guides for integrating a new model architecture into InvokeAI—covering taxonomy, model configuration, working memory estimation, loaders, denoise and VAE invocations, starter models, and creating community node packs.

---

## 1. New Model Architecture Integration Checklist & Scaffolding

Integrating a new model architecture requires coordinating several subsystems: the model manager, taxonomy declarations, generation invocations, frontend configuration contracts, and test suites [docs/contributing/new-model-integration.mdx:9-16](). 

To simplify the process, InvokeAI provides a scaffolder script (`scripts/new_architecture.py`) which generates the initial architecture declaration, invocation package, and starter-model module [docs/contributing/new-model-integration.mdx:37-50]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NewModelConcept["New Model Architecture"]
        ScaffolderCLI["Architecture Scaffolder CLI"]
        TaxonomyConfig["Model Taxonomy & Variants"]
    end
    
    subgraph "Code Entity Space"
        TaxonomyFile["invokeai/backend/model_manager/taxonomy.py"]
        DefModule["invokeai/backend/architectures/defs/new_model.py"]
        InvocationPkg["invokeai/app/invocations/new_model/__init__.py"]
        StarterModelMod["invokeai/backend/model_manager/starter_models/new_model.py"]
    end
    
    NewModelConcept --> ScaffolderCLI
    ScaffolderCLI --> DefModule
    ScaffolderCLI --> InvocationPkg
    ScaffolderCLI --> StarterModelMod
    TaxonomyConfig --> TaxonomyFile
```
*Diagram 1: Bridging model architecture concepts to code entities via the scaffolding utility.*

Sources:
- [docs/contributing/new-model-integration.mdx:9-50]()

---

## 2. Taxonomy and Configuration

File: `invokeai/backend/model_manager/taxonomy.py` [docs/contributing/new-model-integration.mdx:84-84]()

To introduce a new model architecture, you must first register its identifier in `BaseModelType` [docs/contributing/new-model-integration.mdx:86-96]().

```python
class BaseModelType(str, Enum):
    ...
    NewModel = "new-model"
    """Indicates the model is associated with the NewModel architecture."""
```
*[docs/contributing/new-model-integration.mdx:89-96]() (adapted)*

Variant enums (such as distilled versus base versions) must be declared with unique string values globally across all variant enums because variants are resolved without the base in `configs/factory.py` [docs/contributing/new-model-integration.mdx:100-113]().

```mermaid
graph LR
    subgraph "Taxonomy & Config Registry"
        BaseModelTypeEnum["BaseModelType (invokeai/backend/model_manager/taxonomy.py)"]
        VariantEnum["NewModelVariantType"]
        ModelConfigFactory["ModelConfigFactory"]
        DatabaseTable["models table (SQLite DB)"]
    end
    
    BaseModelTypeEnum --> ModelConfigFactory
    VariantEnum --> ModelConfigFactory
    ModelConfigFactory --> DatabaseTable
```
*Diagram 2: Model registration data flow from taxonomy enums to database persistence.*

Sources:
- [docs/contributing/new-model-integration.mdx:84-126]()
- [docs/development/Architecture/model-manager.mdx:111-114]()

---

## 3. Working Memory Calibration and Estimators

Model loading and generation rely on the working memory subsystem (`invokeai/backend/working_memory/`) to predict RAM and VRAM consumption, preventing out-of-memory errors by evicting or scheduling models before execution.

Each estimator registers an `EstimatorSpec` via `invokeai/backend/working_memory/spec.py` [docs/backend/working_memory/spec.py:109-116](). For instance, Qwen-Image-2.1's RGBA VAE defines its estimator spec and dynamic tiling logic in `invokeai/backend/qwen_image_2_1/vae.py` [invokeai/backend/qwen_image_2_1/vae.py:107-116]() and calibrates via `scripts/calibrate_qwen_image_2_1_vae_working_memory.py` [scripts/calibrate_qwen_image_2_1_vae_working_memory.py:1-17]().

```mermaid
graph TB
    subgraph "Working Memory Subsystem"
        EstimatorSpecReg["EstimatorSpec (invokeai/backend/working_memory/spec.py)"]
        VAEEstimator["vae.qwen_image_2_1 (invokeai/backend/qwen_image_2_1/vae.py)"]
        CalibrationScript["calibrate_qwen_image_2_1_vae_working_memory.py"]
        FitModule["invokeai/backend/working_memory/fit.py"]
        BoundsCheck["invokeai/backend/working_memory/bounds.py"]
    end
    
    CalibrationScript --> VAEEstimator
    VAEEstimator --> EstimatorSpecReg
    EstimatorSpecReg --> FitModule
    FitModule --> BoundsCheck
```
*Diagram 3: Working memory estimation and calibration architecture.*

Sources:
- [invokeai/backend/working_memory/spec.py:20-31]()
- [invokeai/backend/qwen_image_2_1/vae.py:107-116]()
- [scripts/calibrate_qwen_image_2_1_vae_working_memory.py:1-17]()

---

## 4. Invocations, Pipelines & Loaders

Generation pipelines are executed via modular node classes inheriting from `BaseInvocation` (`invokeai/app/invocations/baseinvocation.py`) [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py:3-21]().

For example, Qwen-Image-2.1 implements distinct nodes for model loading, text encoding, image-to-latents, latents-to-image (with RGBA and tiling support), and denoise sampling:
- Model Loader: `QwenImage21ModelLoaderInvocation` [tests/app/invocations/test_qwen_image_2_1_nodes.py:44-44]()
- Latents to Image: `QwenImage21LatentsToImageInvocation` [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py:21-21]()
- Image to Latents: `QwenImage21ImageToLatentsInvocation` [invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py:39-39]()
- Denoise: `QwenImage21DenoiseInvocation` [tests/app/invocations/test_qwen_image_2_1_nodes.py:32-32]()

```mermaid
graph LR
    subgraph "Invocation Graph Execution"
        BaseInv["BaseInvocation (baseinvocation.py)"]
        ModelLoader["QwenImage21ModelLoaderInvocation"]
        I2L["QwenImage21ImageToLatentsInvocation"]
        Denoise["QwenImage21DenoiseInvocation"]
        L2I["QwenImage21LatentsToImageInvocation"]
    end
    
    BaseInv --> ModelLoader
    ModelLoader --> I2L
    I2L --> Denoise
    Denoise --> L2I
```
*Diagram 4: Node execution flow for a diffusion generation graph.*

Sources:
- [tests/app/invocations/test_qwen_image_2_1_nodes.py:29-46]()
- [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py:13-21]()
- [invokeai/app/invocations/vae/qwen_image_2_1_image_to_latents.py:31-39]()

---

## 5. Creating Node Packs & Community Nodes

Developers can package custom functionality into **Community Nodes** or separate node packs without modifying core backend files.

### Node Development Requirements
1. **Extend `BaseInvocation`**: Define input and output fields using Pydantic fields (`InputField`, `OutputField`) [existing_page_content]().
2. **Implement `invoke()`**: Write the core execution logic taking an `InvocationContext` parameter [existing_page_content]().
3. **Metadata & Versioning**: Decorate the class with `@invocation()` providing a unique node key, title, tags, category, and version string [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py:13-20]().

```mermaid
graph TB
    subgraph "Community Node Pack Structure"
        CustomNodeClass["Custom Node Class (BaseInvocation)"]
        InputFieldDef["InputField / OutputField definitions"]
        InvokeLogic["invoke(context: InvocationContext)"]
        PackageMetadata["README.json & workflow.json examples"]
    end
    
    CustomNodeClass --> InputFieldDef
    CustomNodeClass --> InvokeLogic
    CustomNodeClass --> PackageMetadata
```
*Diagram 5: Structure and components of a community node package.*

Sources:
- [existing_page_content]()
- [invokeai/app/invocations/vae/qwen_image_2_1_latents_to_image.py:13-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx](docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx](docs/src/content/docs/configuration/Optimization/fp8-storage.mdx)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/backend/model_manager/configs/lora.py](invokeai/backend/model_manager/configs/lora.py)
- [invokeai/backend/patches/lora_conversions/anima_lora_constants.py](invokeai/backend/patches/lora_conversions/anima_lora_constants.py)
- [invokeai/backend/quantization/fp8_scaled.py](invokeai/backend/quantization/fp8_scaled.py)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)
- [tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py](tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py)
- [tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py](tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py)
- [tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py](tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py)
- [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py](tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py)
- [tests/backend/quantization/test_fp8_scaled.py](tests/backend/quantization/test_fp8_scaled.py)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions for InvokeAI-specific terms, architectural concepts, quantization formats, and generation parameters. Each entry details its role within the codebase, key classes or functions, and data flow across the FastAPI backend and React 19 frontend (`webv2`).

---

## 1. Execution & Graph Runtime

### Invocation
An **Invocation** represents an atomic unit of execution in the backend graph runtime (e.g., VAE encoding, denoising step, prompt parsing). Invocations subclass `BaseInvocation` and are registered in the node dispatch registry.
- **Code Reference**: `invokeai/backend/invoke_api/` (invocation definitions and runner bindings).

### Graph Contract
A **Graph Contract** (`BackendGraphContract`) defines the structural schema of nodes and directed edges transmitted from the frontend to the backend execution queue [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-7](). It specifies how data flows between invocations during graph compilation [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts:1-25]().

### Session Queue
The **Session Queue** manages the persistence, ordering, and execution lifecycle of graph sessions. It handles cancellation, batch iteration, and dispatching executable sessions to the session processor worker.

### Trusted Routes
**Trusted Routes** are FastAPI backend endpoints secured by internal auth guards or administrative privileges, isolating sensitive model management and system configuration routines from unverified client contexts [invokeai/frontend/webv2/ARCHITECTURE.md:25-42]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Generation Request"] --> B["Graph Compilation"]
        B --> C["Session Execution"]
    end
    subgraph "Code Entity Space"
        D["compileGenerateGraph()"] --> E["BackendGraphContract"]
        E --> F["SessionQueue.enqueue_session()"]
        F --> G["SessionProcessorWorker"]
    end
    A --> D
    B --> E
    C --> F
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-68](), [invokeai/frontend/webv2/ARCHITECTURE.md:25-42]()*

---

## 2. Model Management & Architectures

### ModelOnDisk
`ModelOnDisk` is the core backend abstraction representing a model artifact stored on the local file system. It provides lazy loading utilities, metadata extraction, and safe state-dictionary loading hooks [invokeai/backend/model_manager/configs/lora.py:33-33]().

### ModelConfigFactory
`ModelConfigFactory` instantiates architecture-specific configuration models (such as `MainModelConfig`, `LoraModelDefaultSettings`) by probing file headers, directory structures, and taxonomy types [invokeai/backend/model_manager/configs/lora.py:121-154]().

### GGUF
**GGUF** (Grand Unified Universal Format) is a single-file quantization format originating from the llama.cpp ecosystem. Weights remain packed in memory and are unpacked layer-by-layer during execution. Supported for SD 3, FLUX, Z-Image, Wan, and various text encoders [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:47-47]().

### NVFP4
**NVFP4** is a 4-bit floating-point quantization format based on NVIDIA's scaling specifications. Weights are unpacked per-layer during the forward pass, enabling low-memory execution without requiring specialised hardware primitives [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:52-52]().

### MXFP8
**MXFP8** is an OCP Microscaling format storing 8-bit floating-point values with one block-wise exponent scale per 32 weights [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:54-54](). In InvokeAI, MXFP8 checkpoints are unpacked at load time to prevent underflow unless explicitly handled by architecture-specific loaders [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:54-54]().

### int8_convrot
`int8_convrot` refers to quantized model weights stored in 8-bit integer format with rotation applied to convolutional layers (originating from ComfyUI repackages) [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:50-50](). These layers run in int8 across all devices including Apple Silicon without auxiliary configuration steps [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:50-50]().

### FP8 Storage / Compute
- **FP8 Storage**: A per-model optimization setting that halves VRAM usage by storing full-precision model weights as `float8_e4m3fn` on the GPU, casting them to compute precision (FP16/BF16) just before execution [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:11-17]().
- **FP8 Compute**: Utilizes native hardware FP8 tensor cores to accelerate matrix multiplications where supported.

### Expert Swapper
The **Expert Swapper** is a memory management utility used in Mixture-of-Experts (MoE) video models (such as Wan 2.2) to swap dual-expert network weights dynamically between system RAM and VRAM during temporal generation loops.

### Starter Models
**Starter Models** are curated catalogs of pre-validated HuggingFace repository IDs and configurations integrated into the Model Manager UI to facilitate one-click installation of core architectures and their dependencies [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx:46-56]().

---

## 3. Patching & Adaptation

### LyCORIS
**LyCORIS** (LOHA, LOCRE, LoKr, etc.) represents advanced LoRA decomposition and alternative parameter-efficient fine-tuning architectures supported via the backend layer patcher and conversion registry [invokeai/backend/model_manager/configs/lora.py:73-73]().

### DoRA
**DoRA** (Weight-Decomposed Low-Rank Adaptation) decomposes weight updates into magnitude and direction components, allowing fine-grained adaptation that matches full fine-tuning capacity while operating within low-rank constraints.

### Working Memory Estimator
The **Working Memory Estimator** is a calibration framework that calculates peak VRAM and RAM consumption for selected models, component combinations, and resolutions before graph execution begins, preventing out-of-memory crashes.

---

## 4. Frontend Architecture & Workbench

### Widget
A **Widget** is a self-contained, atomic UI component within the `webv2` React application (e.g., aspect ratio picker, upscale control) that encapsulates domain inputs and local component state.

### Workbench
The **Workbench** (`workbench/`) is the top-level project aggregate module group that controls layout presets, multi-panel window management, toolbars, and the overarching workspace shell [invokeai/frontend/webv2/ARCHITECTURE.md:3-7]().

### Launchpad
The **Launchpad** is the initial landing environment providing project management, quick-start templates, global model installation views, and startup redirection logic [invokeai/frontend/webv2/ARCHITECTURE.md:40-42]().

### Feature Public Interface
The **Feature Public Interface** enforces module boundaries by requiring callers to import only from a domain's top-level entry module (`features/<domain>/index.ts`), treating internal implementation details as private [invokeai/frontend/webv2/ARCHITECTURE.md:14-15]().

### Pure Core
A **Pure Core** is a domain sub-module (`features/<domain>/core/`) containing pure business logic, state reducers, or graph compilers that never import transport layers, React hooks, UI components, or external side effects [invokeai/frontend/webv2/ARCHITECTURE.md:15-15]().

### Document Index & Stacks Forest
- **Document Index**: The spatial indexing data structure inside the canvas engine managing coordinates, layer bounds, and viewport hit-testing.
- **Stacks Forest**: The hierarchical tree structure representing canvas layers, grouped selections, and adjustment masks.

### Canvas Engine
The **Canvas Engine** is the core rendering and interaction engine powering the infinite-canvas image editing workbench, handling pixel ownership, transforms, and history undo/redo buffers [invokeai/frontend/webv2/ARCHITECTURE.md:17-17]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User Opens Workbench"] --> B["Feature Public Interface"]
    B --> C["Pure Core Graph Builder"]
    end
    subgraph "Code Entity Space"
    D["src/app/main.tsx"] --> E["src/workbench/"]
    E --> F["src/features/generation/index.ts"]
    F --> G["src/features/generation/core/graph.ts"]
    end
    A --> D
    B --> F
    C --> G
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:3-15](), [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-20]*

---

## 5. Generation, Conditioning & Decoding Enhancements

### DyPE
**DyPE** (Dynamic Position Extrapolation) is a scaling technique for FLUX models that adjusts positional embeddings dynamically during generation to support resolutions exceeding native training bounds without structural degradation [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx:111-114]().

### HiDiffusion
**HiDiffusion** is an acceleration and resolution-scaling patch that optimizes attention blocks and latent structures to generate high-resolution images rapidly with reduced artifacts [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:98-99]().

### PiD Decode
**PiD Decode** (Plug-in Decoder) is a dedicated super-resolution decoding pipeline utilized during high-resolution canvas operations to process latent spaces through lightweight refinement decoders [invokeai/frontend/webv2/src/features/generation/core/graph.ts:70-70]().

---
*Sources: [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-100](), [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:33-56](), [invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()