# Page: DramaClaw Overview

# DramaClaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/releasing.md
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/routes/_app/projects.$project/ingest.tsx
- pyproject.toml
- readme/README_zh.md
- src/novelvideo/release-notes.md
- tests/test_release_feed.py
- uv.lock

</details>



DramaClaw (internally referred to as `supertale-ce` [pyproject.toml:6]()) is an industrialized, source-available drama production pipeline. It automates the end-to-end transformation of raw literary manuscripts into finished video content, encompassing character extraction, script generation, storyboard rendering, voice-over synthesis, and final composition [README.md:134-138]().

The system is designed to empower individual creators and indie studios by providing a "drama factory" that runs on private infrastructure, eliminating reliance on opaque cloud black-boxes [README.md:136-140]().

## Core Value Proposition

*   **Industrialized Productivity:** Moves beyond "AI toys" to a professional production line used daily by internal teams [README.md:25-30]().
*   **Identity Consistency:** Centralized management of characters, scenes, and props to ensure visual stability across multiple episodes [README.md:149]().
*   **Hybrid Workflow:** Combines a structured, linear production pipeline with an "Infinite Canvas" (Freezone) for non-linear creative exploration [README.md:155-156]().
*   **Low Local Overhead:** Offloads heavy model inference to remote OpenAI-compatible gateways, allowing the core system to run on modest hardware (2 vCPU / 4GB RAM) [README.md:178-182]().

## System Architecture

DramaClaw follows a Ports & Adapters (Hexagonal) architecture pattern. The Community Edition (CE) is optimized for single-user, local-first environments, utilizing SQLite for persistence and an in-process task execution model [README.md:188]().

### Service Topology
The standard deployment consists of two primary containers:
1.  **`api` (Backend):** A FastAPI-based service [pyproject.toml:38]() handling business logic, task orchestration, and data persistence. It exposes a REST API on port `8780` [docker-compose.release.yml:35]().
2.  **`web` (Frontend):** A React SPA served by Nginx [docker-compose.release.yml:39-44](), providing the workbench UI on port `8080` [docker-compose.release.yml:50]().

### High-Level Component Interaction
The following diagram illustrates how the major subsystems bridge the gap between human creative intent and automated code execution.

**Diagram: System Component Map**
```mermaid
graph TD
    subgraph "Frontend (React SPA)"
        UI["App Shell / Header"]
        Workbench["Episode Workbench"]
        Canvas["Freezone (Infinite Canvas)"]
        HermesUI["SuperChat Panel (Hermes)"]
    end

    subgraph "Backend (FastAPI - novelvideo)"
        API["API Routes"]
        TaskRunner["In-Process Task Backend"]
        AgentLayer["AI Agents (PydanticAI)"]
        Gateway["NewAPI / Model Gateway"]
    end

    subgraph "Persistence & Storage"
        DB[("SQLite (novelvideo.db)")]
        FS["Local File System (ce-data)"]
    end

    UI --> API
    Workbench --> TaskRunner
    Canvas --> TaskRunner
    HermesUI --> AgentLayer
    TaskRunner --> AgentLayer
    AgentLayer --> Gateway
    TaskRunner --> DB
    TaskRunner --> FS
    API --> DB
```
Sources: [README.md:180-190](), [docker-compose.release.yml:9-55](), [pyproject.toml:24,38]().

## Major Subsystems

### 1. Production Pipeline
The core "Mainline" workflow that guides a project from ingest to delivery.
*   **Ingest:** Parses manuscripts using the `cognee` knowledge graph [pyproject.toml:41]().
*   **Planning:** Agents segment stories into episodes and beats [README.md:148-151]().
*   **Asset Library:** Manages character identities and scene plates [README.md:149]().
*   **Beat Workbench:** The primary interface for generating sketches, renders, audio, and video for individual story beats [README.md:152-154]().

For details, see [Production Pipeline](#3).

### 2. Freezone (Infinite Canvas)
A non-linear creative environment based on ReactFlow. It allows users to experiment with image/video generation outside the rigid pipeline and "commit" successful results back into the project mainline [README.md:155-156]().

For details, see [Freezone (Infinite Canvas)](#4).

### 3. Task Backend
DramaClaw uses an asynchronous execution model for long-running AI jobs. In the CE edition, these tasks run in-process but are managed via a centralized `Task Center` (internally called "Xia Tiao" / 虾条) [README.md:162]().

For details, see [Task Backend and Async Execution](#5).

### 4. Director World (3D Scene System)
A subsystem for spatial consistency. It uses 3D Gaussian Splatting (3GS) and voxel-based environments to ensure that characters and cameras maintain spatial logic across different shots [README.md:157-158]().

For details, see [Director World (3D Scene System)](#6).

### 5. Hermes AI Assistant
An integrated AI agent (internally "Xia Dao" / 虾导) that acts as a conversational production assistant. It can query project state, trigger tasks, and guide the user through the pipeline [README.md:159-160]().

For details, see [Hermes AI Assistant (SuperChat)](#8).

## Technical Implementation Map

The following diagram maps the logical system names to their specific code implementations.

**Diagram: Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        Ingest["Story Ingest"]
        Agents["AI Agents"]
        Tasks["Async Tasks"]
        Gateway["Model Gateway"]
        UI["User Interface"]
    end

    subgraph "Code Space"
        IngestPath["src/novelvideo/cognee/"]
        AgentPath["src/novelvideo/agents/"]
        TaskPath["src/novelvideo/task_backend/"]
        GatewayPath["src/novelvideo/api/routes/newapi.py"]
        FEPath["frontend/src/routes/"]
    end

    Ingest --- IngestPath
    Agents --- AgentPath
    Tasks --- TaskPath
    Gateway --- GatewayPath
    UI --- FEPath
```
Sources: [pyproject.toml:58](), [src/novelvideo/release-notes.md:1-22](), [frontend/public/locales/en/translation.json:1-50]().

## Next Steps

*   [Getting Started](#1.1) — Run DramaClaw CE locally using Docker.
*   [System Architecture and Ports & Adapters](#1.2) — Deep dive into the codebase structure and design patterns.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/en/guides/self-hosting.md
- docs/zh/guides/self-hosting.md
- frontend/Dockerfile
- frontend/docker/nginx.conf.template
- readme/README_zh.md

</details>



DramaClaw Community Edition (CE) is an industrialized drama-production line designed to run on local infrastructure or small virtual private servers (VPS) [README.md:132-136](). It automates the end-to-end workflow from manuscript ingestion to final video composition without requiring local GPU resources for its standard pipeline, as model inference is routed through an external gateway [readme/README_zh.md:176-184]().

## Prerequisites

Before deploying DramaClaw CE, ensure your environment meets the following requirements:

| Item | Requirement |
| :--- | :--- |
| **CPU / RAM** | ≥ 2 vCPU / 4 GB (inference is handled externally) [readme/README_zh.md:180-182]() |
| **OS** | macOS (Intel/Silicon), Windows (WSL2), or Linux [readme/README_zh.md:185]() |
| **Docker** | Docker Engine + `docker compose` plugin [readme/README_zh.md:186]() |
| **Network** | Outbound access to a model gateway (e.g., RelayClaw or OpenAI-compatible) [readme/README_zh.md:189]() |
| **Ports** | `8080` (Web UI), `8780` (REST API), `3000` (Optional local gateway) [readme/README_zh.md:187]() |

Sources: [README.md:176-190](), [readme/README_zh.md:176-190](), [docs/en/guides/self-hosting.md:10-14]()

## Quickstart: Docker Deployment

The recommended way to run DramaClaw CE is via Docker. The system is composed of two primary containers: the `api` (Python backend) and the `web` (Nginx + React SPA) [docs/en/guides/self-hosting.md:8]().

### 1. Clone and Initialize
```bash
git clone https://github.com/dramaclaw/dramaclaw.git
cd dramaclaw
cp .env.example .env
```
[docs/en/guides/self-hosting.md:18-22]()

### 2. Configure Environment
Edit the `.env` file. You must override default secrets, specifically `PROMPT_EXPORT_PASSWORD` [docs/en/guides/self-hosting.md:35](). Ensure `ST_EDITION` is set to `ce` to enable the in-process task execution mode, which removes the need for Redis or Celery [docker-compose.release.yml:17-22]().

### 3. Launch Services
```bash
docker compose up -d --build
```
[docs/en/guides/self-hosting.md:59]()

### 4. Verify Installation
Access the Web UI at `http://localhost:8080`. The browser communicates with the `web` container (Nginx), which reverse-proxies requests to the `api` container at port `8780` [docker-compose.release.yml:39-50]().

Sources: [docs/en/guides/self-hosting.md:18-63](), [docker-compose.release.yml:9-53](), [frontend/Dockerfile:30-40]()

## Model Gateway Configuration

DramaClaw does not run LLM or diffusion models locally. It uses a "Ports & Adapters" approach to route AI requests through a gateway [docs/en/guides/self-hosting.md:8]().

### Option A: Official DC Key (Recommended)
1. Obtain a key from [RelayClaw](https://relayclaw.cdnfg.com) [docs/en/guides/self-hosting.md:43]().
2. In the DramaClaw UI, navigate to **Settings → Model Configuration → Official Channel**.
3. Paste the DC key. This automatically maps all ~30 required logical models (text, image, video, audio) without further configuration [docs/en/guides/self-hosting.md:43]().

### Option B: Self-Hosted Gateway (Advanced)
If you prefer to manage your own model providers, use the `docker-compose.selfhosted.yml` file, which includes a bundled `newapi` container [docs/en/guides/self-hosting.md:52]().
1. Launch with: `docker compose -f docker-compose.selfhosted.yml up -d`.
2. Configure upstream channels at `http://localhost:3000`.
3. Map the logical model names (e.g., `GPT_MODEL`, `IMAGE_GEN_MODEL`) in your `.env` or the UI [docs/en/guides/self-hosting.md:54]().

Sources: [docs/en/guides/self-hosting.md:39-54](), [docker-compose.selfhosted.release.yml:1-35]()

## Data Flow and Architecture

The following diagram illustrates the relationship between the user's browser, the Docker containers, and the external model providers.

### System Connectivity and Code Entities
```mermaid
graph TD
    subgraph "Client Space (Browser)"
        UI["React SPA"]
    end

    subgraph "Docker Container: web (Nginx)"
        NGX["nginx.conf"]
        STATIC["/usr/share/nginx/html"]
    end

    subgraph "Docker Container: api (Python)"
        FASTAPI["FastAPI App (Port 8780)"]
        TASK_RUNNER["In-Process Task Runner (ST_EDITION=ce)"]
        SQLITE[("Project Data (SQLite) /data/state")]
    end

    subgraph "External Space"
        GATEWAY["Model Gateway (RelayClaw / NewAPI)"]
        OSS["Media Storage (Optional OSS Relay)"]
    end

    UI -- "HTTP/SSE" --> NGX
    NGX -- "proxy_pass /api/" --> FASTAPI
    NGX -- "serves" --> STATIC
    FASTAPI -- "Schedules" --> TASK_RUNNER
    TASK_RUNNER -- "Read/Write" --> SQLITE
    TASK_RUNNER -- "REST (OpenAI API)" --> GATEWAY
    TASK_RUNNER -- "Uploads/Downloads" --> OSS
```
Sources: [frontend/docker/nginx.conf.template:78-102](), [docker-compose.release.yml:17-25](), [docs/en/guides/self-hosting.md:8-31]()

## Implementation Details

### Nginx Proxying
The `web` container uses a specialized Nginx configuration to handle both the SPA and long-lived Server-Sent Events (SSE) for task progress. It maps the `Upgrade` header to support WebSockets for the Hermes AI Assistant [frontend/docker/nginx.conf.template:13-16]().

*   **/api/**: Proxied to the `api` service with `proxy_buffering off` to prevent SSE latency [frontend/docker/nginx.conf.template:78-95]().
*   **/static/**: Proxied to the `api` service to serve generated media files from the `ce-data` volume [frontend/docker/nginx.conf.template:104-122]().

### Data Persistence
Project data is persisted in a named Docker volume `ce-data`, mapped to `/data` inside the container [docs/en/guides/self-hosting.md:31](). 
*   **Database**: SQLite files located in `NOVELVIDEO_STATE_DIR` (default `/data/state`) [docker-compose.release.yml:24]().
*   **Media**: Generated assets are stored in the `NOVELVIDEO_DATA_ROOT` [docker-compose.release.yml:23]().

### Task Execution
In Community Edition (`ST_EDITION=ce`), DramaClaw uses an in-process execution model. When a user triggers a production step (e.g., "Generate Script"), the API spawns a background task within the same process [docs/en/guides/self-hosting.md:8](). This eliminates the infrastructure complexity of Celery/Redis required by the Enterprise Edition (EE) [docker-compose.release.yml:18-22]().

Sources: [frontend/docker/nginx.conf.template:1-131](), [docs/en/guides/self-hosting.md:65-67](), [docker-compose.release.yml:9-56]()

---

# Page: System Architecture and Ports & Adapters

# System Architecture and Ports & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/releasing.md
- pyproject.toml
- readme/README_zh.md
- src/novelvideo/__init__.py
- src/novelvideo/api/__init__.py
- src/novelvideo/api/schemas.py
- src/novelvideo/ports/local/usage.py
- src/novelvideo/ports/usage.py
- src/novelvideo/release-notes.md
- tests/test_release_feed.py
- uv.lock

</details>



DramaClaw is designed as an industrialized drama production pipeline that bridges high-level creative intent with low-level AI generation tasks. The system utilizes a **Hexagonal Architecture** (Ports & Adapters) to maintain a clean separation between core business logic and infrastructure concerns like persistence, AI model gateways, and task execution.

## Architectural Overview

The system follows a modular structure where the core logic resides in the `novelvideo` package. It distinguishes between the **Community Edition (CE)**, which is optimized for single-user, local-first operation, and the **Enterprise Edition (EE)**, which supports multi-tenancy and distributed task queues [pyproject.toml:5-10]().

### Hexagonal Design (Ports & Adapters)
DramaClaw uses abstract protocols (Ports) to define how the core interacts with external services. This allows the system to swap implementations (Adapters) based on the runtime environment (e.g., local vs. cloud).

*   **Ports**: Defined as Python `Protocols` in `src/novelvideo/ports/`. For example, `UsageMeter` defines how credits and usage are tracked [src/novelvideo/ports/usage.py:8-132]().
*   **Adapters**: Concrete implementations found in `src/novelvideo/ports/local/` or EE-specific modules. The CE version uses `NoOpUsageMeter` to bypass billing checks for local users [src/novelvideo/ports/local/usage.py:13-170]().

### CE vs. EE Split
The codebase maintains a strict boundary between editions:
*   **Community Edition (CE)**: Uses an in-process task model, SQLite for state, and local file storage [README.md:180-191]().
*   **Enterprise Edition (EE)**: Extends the core to support PostgreSQL, Redis, and Celery for distributed processing [pyproject.toml:46, 170]().

## Service Topology

DramaClaw is deployed as a set of containerized services. The standard topology consists of an API container and a Web container, with an optional local model gateway.

### Container Orchestration
The system is orchestrated via Docker Compose, defining two primary roles:
1.  **API Service (`api`)**: The Python FastAPI backend that handles business logic, state management, and task orchestration [docker-compose.release.yml:10-37]().
2.  **Web Service (`web`)**: A React Single Page Application (SPA) served via Nginx, which proxies API requests to the backend [docker-compose.release.yml:43-52]().

### Service Communication Diagram
The following diagram illustrates the data flow between the user's browser, the application services, and the external AI providers.

**Title: DramaClaw Service Topology and Data Flow**
```mermaid
graph LR
    subgraph "Client Space"
        User["User Browser"]
    end

    subgraph "DramaClaw Stack (Docker)"
        Web["web (Nginx SPA)"]
        API["api (FastAPI)"]
        SQLite[("project.db (SQLite)")]
        Filesystem[("ce-data (Volume)")]
    end

    subgraph "External AI Space"
        Gateway["NewAPI / RelayClaw"]
        LLM["AI Providers (OpenAI/Claude/etc)"]
    end

    User -- "HTTP :8080" --> Web
    Web -- "Proxy /api to :8780" --> API
    API -- "Read/Write" --> SQLite
    API -- "Store Media" --> Filesystem
    API -- "Model Requests" --> Gateway
    Gateway -- "Routing" --> LLM
```
Sources: [docker-compose.release.yml:9-52](), [README.md:180-191](), [src/novelvideo/api/schemas.py:27-32]()

## Persistence and State Management

DramaClaw avoids heavy infrastructure like Postgres or Redis in its Community Edition. Instead, it relies on a local-first persistence strategy.

*   **SQLite-based Persistence**: Project metadata, episode plans, and task states are stored in SQLite databases located within the data root [README.md:188]().
*   **File-based Storage**: Generated assets (images, audio, video) and temporary task logs are stored directly on the filesystem under the `NOVELVIDEO_DATA_ROOT` [docker-compose.release.yml:23-24]().
*   **Task State**: The system tracks long-running AI jobs (e.g., `IngestStart`) and provides updates via Server-Sent Events (SSE) [src/novelvideo/api/schemas.py:121-125](), [pyproject.toml:51]().

## Task Model and Execution

DramaClaw uses an **in-process task model** for the Community Edition. When a user triggers a production step (e.g., generating a script or rendering a video), the API spawns an asynchronous task within the same process.

### Execution Logic
The backend uses a task registry pattern to map API requests to execution logic.
*   **Task Types**: Defined by string identifiers like `ingest_fast` or `video_generate` [src/novelvideo/api/schemas.py:224-228]().
*   **Concurrency**: Managed locally; the system limits concurrent AI calls to prevent overwhelming the model gateway [README.md:182]().

**Title: Request to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant R as api.routes.scripts
    participant T as task_backend.runner
    participant A as agents.script_writer

    U->>R: POST /api/v1/scripts/generate
    Note over R: Validates ScriptGenerateRequest
    R->>T: schedule_task("script_generate")
    T-->>U: Return TaskResponse(task_id)
    
    rect secondary
        Note right of T: In-process execution starts
        T->>A: run_script_agent(context)
        A->>A: Call LLM via Gateway
        A-->>T: Return Generated Script
        T->>T: Update project.db
    end
```
Sources: [src/novelvideo/api/schemas.py:27-32, 158-159](), [pyproject.toml:58](), [README.md:151]()

## Package Structure (`novelvideo`)

The `novelvideo` package is structured to support the production pipeline from manuscript ingestion to final video composition.

| Subpackage | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `api/` | FastAPI routes and Pydantic schemas | `TaskResponse`, `ProjectUpdate` |
| `agents/` | PydanticAI-based logic for planning and writing | `EpisodePlanner`, `ScriptWriter` |
| `generators/` | Media generation logic (Image, TTS, Video) | `ImageGenerator`, `VideoComposer` |
| `freezone/` | Infinite canvas logic and node processing | `CanvasEngine`, `SkillRegistry` |
| `ports/` | Abstract interfaces for external services | `UsageMeter`, `ReleaseFeed` |
| `director_world/` | 3D scene and Gaussian Splatting logic | `SceneOverlapAnalyzer` |

Sources: [pyproject.toml:103-147](), [src/novelvideo/api/schemas.py:1-118](), [src/novelvideo/ports/usage.py:1-135]()

---

# Page: Configuration and Model Gateway

# Configuration and Model Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitleaks.toml
- frontend/src/components/settings/settings-dialog.tsx
- frontend/src/lib/queries/model-gateway.ts
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- src/novelvideo/config.py
- src/novelvideo/model_gateway_settings.py

</details>



DramaClaw utilizes a centralized configuration and model routing layer to manage its extensive dependencies on AI services. The system supports two primary modes of operation: **Official** (using the RelayClaw gateway) and **Custom** (using a self-hosted NewAPI instance). Configuration is managed through a combination of environment variables and a persistent runtime settings database.

### System Configuration Overview

The configuration system follows a specific precedence: environment variables define the baseline and connectivity defaults, while the `settings.db` file (managed via the UI) provides runtime overrides that persist across container restarts.

#### Core Configuration Components
*   **Environment Variables**: Defined in `.env`, these handle initial bootstrap settings such as `ST_EDITION`, `NOVELVIDEO_DATA_ROOT`, and default model names [src/novelvideo/config.py:10-17]().
*   **Settings Database**: A SQLite database located at `state/local/settings.db` that stores user-configured overrides for API keys, custom gateway URLs, and provider mappings [src/novelvideo/model_gateway_settings.py:132-152]().
*   **Model Routing**: Logic that determines whether to use the official RelayClaw endpoint or a user-provided NewAPI base URL [src/novelvideo/model_gateway_settings.py:40-46]().

For a full reference of all supported variables and precedence rules, see [Environment Variables and Runtime Configuration](#2.1).

### Model Gateway and NewAPI Layer

DramaClaw abstracts all AI provider interactions (Text, Image, Video, Audio) through an OpenAI-compatible gateway layer based on **NewAPI** (also known as RelayClaw). This allows the system to swap providers (e.g., OpenAI, Anthropic, Volcengine) without modifying the core pipeline logic.

#### Gateway Modes
| Mode | Description | Key Variable |
| :--- | :--- | :--- |
| **Official** | Routes through `relayclaw.cdnfg.com` using a DramaClaw (DC) key. | `MODEL_GATEWAY_MODE=official` |
| **Custom** | Routes through a self-hosted NewAPI instance or a BYO gateway. | `MODEL_GATEWAY_MODE=custom` |

Sources: [src/novelvideo/model_gateway_settings.py:29-31](), [.env.example:28-29]()

#### Configuration Logic and Code Entities

The following diagram illustrates how the system resolves configuration from different sources into the `EffectiveNewApiConfig` used by the application runners.

**Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV["Environment Variables (.env)"]
        SDB["Runtime Settings (settings.db)"]
        UI["Settings Dialog UI"]
    end

    subgraph "Code Entity Space"
        ConfigPy["src/novelvideo/config.py"]
        MGSettings["src/novelvideo/model_gateway_settings.py"]
        MGRoot["src/novelvideo/api/routes/model_gateway.py"]
        Effective["EffectiveNewApiConfig (Class)"]
    end

    UI -- "save_official_newapi_key()" --> MGRoot
    MGRoot -- "Writes to" --> SDB
    ENV -- "load_dotenv()" --> ConfigPy
    SDB -- "_read_all()" --> MGSettings
    MGSettings -- "get_effective_newapi_config()" --> Effective
    ConfigPy -- "Provides Defaults" --> MGSettings
```
Sources: [src/novelvideo/model_gateway_settings.py:40-46](), [src/novelvideo/api/routes/model_gateway.py:11-26](), [src/novelvideo/config.py:10-17]()

### Provider Routing and Media Relay

Beyond text generation, the gateway handles specialized routing for:
1.  **Logical Model Mapping**: Mapping internal names like `DC-hermes-LLM` to specific upstream models (e.g., `qwen-plus`) [src/novelvideo/chat/hermes_workspace.py:30-34]().
2.  **Media Storage Relay**: Local reference images must be uploaded to a relay (OSS or Cloudinary) before being sent to vision models via signed URLs [.env.example:70-82]().
3.  **Embedding Services**: Configuration for Cognee knowledge graph embeddings [src/novelvideo/model_gateway_settings.py:63-71]().

For details on configuring specific providers and the media relay system, see [Model Gateway and Provider Routing](#2.2).

### Technical Integration Map

The following diagram maps the high-level configuration concepts to the specific Python classes and TypeScript hooks used in the codebase.

**System Integration: Gateway to UI**
```mermaid
graph LR
    subgraph "Frontend (React/TS)"
        SD["SettingsDialog Component"]
        UMG["useModelGatewayConfig (Hook)"]
    end

    subgraph "Backend (FastAPI/Python)"
        GR["/model-gateway/config (Route)"]
        BPS["build_provisioner_status (Function)"]
        NP["newapi_provisioner.py"]
    end

    SD -- "Calls" --> UMG
    UMG -- "GET" --> GR
    GR -- "Invokes" --> BPS
    BPS -- "Reads State" --> NP
```
Sources: [frontend/src/components/settings/settings-dialog.tsx:81-109](), [frontend/src/lib/queries/model-gateway.ts:250-259](), [src/novelvideo/api/routes/model_gateway.py:42-100](), [src/novelvideo/newapi_provisioner.py:30-40]()

---

# Page: Environment Variables and Runtime Configuration

# Environment Variables and Runtime Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- frontend/src/components/settings/settings-dialog.tsx
- src/novelvideo/config.py
- src/novelvideo/model_gateway_settings.py
- tests/test_model_gateway_settings.py

</details>



DramaClaw utilizes a multi-layered configuration system that combines standard environment variables, a local SQLite-based runtime settings store, and model-specific overrides. This architecture allows the system to transition seamlessly from a zero-config "Official Mode" (using the RelayClaw gateway) to a fully self-hosted "Custom Mode" (using a private NewAPI instance).

## Configuration Hierarchy and Precedence

The system resolves configuration values through a defined precedence order. Runtime overrides stored in the local `settings.db` generally take precedence over environment variables to allow for UI-driven configuration changes without requiring container restarts.

### Resolution Logic
1.  **Request Overrides**: Explicit parameters passed to functions (e.g., `api_key_override` in `get_newapi_runtime_credentials`).
2.  **Runtime Settings (`settings.db`)**: Values modified by the user via the `SettingsDialog` UI and persisted in `runtime_settings`.
3.  **Environment Variables (`.env`)**: Static configuration defined at deployment time.
4.  **System Defaults**: Hardcoded fallback values (e.g., `OFFICIAL_NEWAPI_BASE_URL`).

The core logic for this resolution resides in `src/novelvideo/model_gateway_settings.py`, specifically within the `get_effective_newapi_config` and `get_effective_cognee_embedding_config` functions.

### Configuration Flow Diagram
This diagram illustrates how the `SettingsStore` in the frontend interacts with the backend `runtime_settings` table and the environment.

**Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["SettingsDialog"] -- "useSaveOfficialConfig()" --> B["api/routes/model_gateway.py"]
        A -- "useSaveCustomChannel()" --> B
    end

    subgraph "Code Entity Space (Backend)"
        B -- "save_official_newapi_key()" --> C["model_gateway_settings.py"]
        B -- "save_custom_newapi_gateway()" --> C
        C -- "SQL INSERT/UPDATE" --> D[("settings.db: runtime_settings")]
        
        E["config.py: get_newapi_runtime_credentials()"] -- "Read" --> D
        E -- "Read" --> F["os.environ (Environment Variables)"]
        
        G["novelvideo/cognee/config.py"] -- "_resolve_llm_api_key()" --> E
    end

    subgraph "Data Sources"
        F
        D
    end
```
Sources: `src/novelvideo/model_gateway_settings.py:138-152`(), `src/novelvideo/config.py:330-360`(), `frontend/src/components/settings/settings-dialog.tsx:43-60`()

---

## Core Environment Variables

### 1. NewAPI Gateway Configuration
DramaClaw relies on a NewAPI-compatible gateway for routing LLM, Image, and Embedding requests.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `MODEL_GATEWAY_MODE` | Switch between `official` and `custom` modes. | `official` |
| `NEWAPI_BASE_URL` | The endpoint for the NewAPI gateway (must end in `/v1`). | - |
| `NEWAPI_API_KEY` | The primary DC key or NewAPI token. | - |
| `NEWAPI_PROVISIONER_ENABLED` | Enables the UI wizard for initializing a local NewAPI instance. | `true` |
| `NEWAPI_ADMIN_BASE_URL` | The management URL for NewAPI (without `/v1`). | `http://127.0.0.1:3000` |

Sources: `.env.example:19-35`(), `src/novelvideo/model_gateway_settings.py:29-31`()

### 2. Cognee (Knowledge Graph) Settings
Cognee is used for manuscript ingestion and character/timeline extraction.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `COGNEE_LLM_PROVIDER` | Provider for the extraction LLM. | `newapi` |
| `COGNEE_LLM_MODEL` | Logical model name for Cognee tasks. | `DC-cognee-LLM` |
| `COGNEE_EMBEDDING_MODEL` | Logical model name for vector embeddings. | `DC-cognee-embedding` |
| `COGNEE_EMBEDDING_DIM` | Dimensions for the vector store. | `1024` |

Sources: `.env.example:94-108`(), `src/novelvideo/official_defaults.py:20-25`()

### 3. Media Relay (OSS) Configuration
Local images (sketches, reference portraits) must be relayed through an OSS provider for the NewAPI gateway to access them via signed URLs.

| Variable | Description | Options |
| :--- | :--- | :--- |
| `MEDIA_RELAY_PROVIDER` | Storage provider for media relay. | `aliyun_oss`, `cloudinary` |
| `OSS_RELAY_ENDPOINT` | Aliyun OSS endpoint. | - |
| `OSS_RELAY_BUCKET` | Aliyun OSS bucket name. | - |
| `CLOUDINARY_RELAY_CLOUD_NAME` | Cloudinary account identifier. | - |

Sources: `.env.example:72-88`(), `src/novelvideo/model_gateway_settings.py:49-61`()

---

## Runtime Override Mechanism (`settings.db`)

DramaClaw implements a `runtime_settings` table in a local SQLite database located at `STATE_DIR/local/settings.db`. This table acts as a persistent key-value store for configurations modified during application execution.

### Implementation Details
The `model_gateway_settings.py` module provides the interface for interacting with this store:
- **`_connect()`**: Initializes the SQLite connection and creates the `runtime_settings` table if it doesn't exist. [src/novelvideo/model_gateway_settings.py:138-152]()
- **`_write_many(values)`**: Performs an UPSERT operation on the settings table. [src/novelvideo/model_gateway_settings.py:164-185]()
- **`get_effective_newapi_config()`**: The central function that merges environment variables with database records to return the active configuration. [src/novelvideo/model_gateway_settings.py:330-380]()

### Entity Mapping: Configuration to Code
This diagram maps the logical configuration concepts to the specific Python classes and database tables.

**Configuration Entity Mapping**
```mermaid
classDiagram
    class os_environ {
        <<System Environment>>
        NEWAPI_BASE_URL
        NEWAPI_API_KEY
        MODEL_GATEWAY_MODE
    }

    class runtime_settings {
        <<SQLite Table>>
        key: TEXT
        value: TEXT
        updated_at: TEXT
    }

    class EffectiveNewApiConfig {
        <<DataClass>>
        mode: str
        source: str
        base_url: str
        api_key: str
    }

    class ModelGatewaySettings {
        <<Python Module>>
        get_effective_newapi_config()
        save_custom_newapi_gateway()
        set_model_gateway_mode()
    }

    os_environ ..> ModelGatewaySettings : "Initial Defaults"
    runtime_settings ..> ModelGatewaySettings : "Overrides"
    ModelGatewaySettings --> EffectiveNewApiConfig : "Produces"
```
Sources: `src/novelvideo/model_gateway_settings.py:41-46`(), `src/novelvideo/model_gateway_settings.py:144-150`()

---

## Model Name Resolution

DramaClaw uses "Logical Model Names" in its code (e.g., `DC-hermes-LLM`). These are mapped to actual provider models (like `gpt-4o` or `claude-3-5-sonnet`) within the NewAPI gateway.

### Task-Specific Model Variables
The system defines environment variables for almost every step of the pipeline to allow fine-grained control over model selection:
- `HERMES_MODEL`: Used for the SuperChat assistant. [ .env.example:57 ]()
- `GLOBAL_VIDEO_OPTIMIZER_MODEL`: Used for refining video prompts. [ .env.example:123 ]()
- `IDENTITY_PLANNER_CAST_MODEL`: Used for character extraction in episodes. [ .env.example:135 ]()
- `SCENE_BUILD_MODEL`: Used for generating 3D environment prompts. [ .env.example:151 ]()

### Model Instance Creation
The `get_pydantic_model` function in `src/novelvideo/config.py` is the primary factory for creating `pydantic_ai` model instances. It reads the `MODEL_PROVIDER` and `MODEL_NAME` variables to determine which provider adapter (OpenAI, Anthropic, Gemini, etc.) to instantiate.

Sources: `src/novelvideo/config.py:88-152`(), `.env.example:121-160`()

---

## Summary of Configuration Precedence
When the backend requires an API key for a NewAPI request, it follows this logic:
1. Check `runtime_settings` for `custom_newapi_api_key` (if mode is `custom`).
2. Check `runtime_settings` for `official_newapi_api_key` (if mode is `official`).
3. Fallback to `os.environ.get("NEWAPI_API_KEY")`.
4. Fallback to `os.environ.get("MODEL_API_KEY")`.

This ensures that a user can enter a new key in the UI and have it take effect immediately without restarting the server.

Sources: `src/novelvideo/config.py:330-360`(), `src/novelvideo/model_gateway_settings.py:330-380`()

---

# Page: Model Gateway and Provider Routing

# Model Gateway and Provider Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitleaks.toml
- frontend/src/components/settings/settings-dialog.tsx
- frontend/src/lib/queries/model-gateway.ts
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- src/novelvideo/config.py
- src/novelvideo/model_gateway_runtime.py
- src/novelvideo/model_gateway_settings.py
- tests/test_model_gateway_settings.py
- tests/test_newapi_image_gateway.py

</details>



DramaClaw uses a unified gateway architecture to route all AI requests—including text generation, image synthesis, video rendering, and audio/TTS—through an OpenAI-compatible interface. This is primarily handled by **NewAPI** (or **RelayClaw** in official mode), allowing the system to switch between different providers and models without changing the core business logic.

## Gateway Modes and Logic

DramaClaw supports two primary gateway modes, determined by the `MODEL_GATEWAY_MODE` environment variable or runtime settings in `settings.db`.

| Mode | Description | Configuration Source |
| :--- | :--- | :--- |
| **Official** (`official`) | Uses the DramaClaw official relay service. Optimized for ease of use with pre-configured models. | `NEWAPI_API_KEY` (DC Key) and `OFFICIAL_NEWAPI_BASE_URL`. |
| **Custom** (`custom`) | Uses a user-provisioned NewAPI instance. Allows for Bring-Your-Own-Key (BYOK) and custom model mapping. | `NEWAPI_BASE_URL` and `NEWAPI_API_KEY` from environment or `settings.db`. |

### Effective Configuration Resolution
The function `get_effective_newapi_config` in `src/novelvideo/model_gateway_settings.py` [16-46]() resolves the active configuration by checking the local SQLite `settings.db` first, falling back to environment variables.

Sources: [src/novelvideo/model_gateway_settings.py:11-31](), [src/novelvideo/model_gateway_settings.py:188-223](), [src/novelvideo/config.py:11-17]()

## Data Flow: Request Routing

The following diagram illustrates how a request from a DramaClaw service (e.g., an AI Agent) is routed through the gateway to an upstream provider.

### Gateway Routing Architecture
```mermaid
graph TD
    subgraph "DramaClaw Backend"
        A["AI Agents / Generators"] -- "logical_model_name" --> B["config.py / model_gateway_runtime.py"]
        B -- "Resolve Effective Config" --> C{"settings.db / .env"}
    end

    subgraph "Gateway Layer"
        C -- "Official Mode" --> D["RelayClaw (Official)"]
        C -- "Custom Mode" --> E["NewAPI (Local/Private)"]
    end

    subgraph "Upstream Providers"
        D -- "Route" --> F["OpenAI / Anthropic / Flux / etc."]
        E -- "Route" --> F
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
Sources: [src/novelvideo/model_gateway_runtime.py:72-107](), [src/novelvideo/config.py:88-153](), [src/novelvideo/model_gateway_settings.py:40-60]()

## Model Categories and Selection

DramaClaw categorizes models into functional groups. In the UI, these are managed via the `SettingsDialog`.

### 1. Text Models (LLM)
Used for scriptwriting, asset planning, and the Hermes assistant.
- **Key Functions**: `get_pydantic_model` [88-153]() and `get_newapi_text_model_name` [165-170]().
- **Implementation**: Routes through `pydantic-ai` models using the resolved gateway credentials.

### 2. Image Models
Used for character portraits, scene masters, and sketches.
- **Selections**: Mapped via `DEFAULT_CHARACTER_IMAGE_SELECTION` and `DEFAULT_SKETCH_IMAGE_SELECTION`.
- **Mapping**: `DC-Image-2` typically maps to `gpt-image-2` in NewAPI, while `DC-Banana-2` maps to `nano-banana-2` [src/novelvideo/api/routes/model_gateway.py:45-55]().

### 3. Media Relay (Reference Images)
When using image-to-image or image-to-video, local images must be accessible to the upstream provider.
- **Mechanism**: DramaClaw uploads the local file to an OSS Relay (Aliyun OSS or Cloudinary), generates a signed URL, and passes that URL to the gateway.
- **Configuration**: Managed via `EffectiveMediaRelayConfig` [49-60]().

Sources: [src/novelvideo/config.py:165-170](), [src/novelvideo/model_gateway_settings.py:49-60](), [tests/test_newapi_image_gateway.py:21-61]()

## Implementation: Runtime Refresh

When settings are updated via the UI, the backend must refresh the process-local environment to ensure subsequent requests use the new credentials without a full restart.

### Runtime Refresh Flow
```mermaid
sequenceDiagram
    participant UI as "SettingsDialog.tsx"
    participant API as "model_gateway.py (Route)"
    participant DB as "settings.db"
    participant RT as "model_gateway_runtime.py"
    participant Env as "os.environ"

    UI->>API: POST /api/v1/model-gateway/official/config
    API->>DB: save_official_newapi_key()
    API->>RT: refresh_model_gateway_runtime()
    RT->>Env: _set_or_clear_env("NEWAPI_API_KEY", ...)
    RT->>RT: _clear_agent_singletons()
    RT-->>API: { "runtimeVersion": "..." }
    API-->>UI: 200 OK (Config Updated)
```

Key Logic in `refresh_model_gateway_runtime` [72-123]():
1. Updates `os.environ` for `NEWAPI_API_KEY`, `NEWAPI_BASE_URL`, and OpenAI compatibility keys (`OPENAI_API_KEY`, etc.).
2. Clears agent singletons (e.g., `_translation_agent`) to force re-instantiation with new credentials [33-53]().
3. Refreshes the `Cognee` knowledge graph runtime [56-70]().

Sources: [src/novelvideo/model_gateway_runtime.py:72-123](), [src/novelvideo/model_gateway_runtime.py:33-53](), [src/novelvideo/api/routes/model_gateway.py:17-27]()

## Settings UI (SettingsDialog)

The `SettingsDialog` [frontend/src/components/settings/settings-dialog.tsx]() provides the interface for:
- Switching between **Official** and **Custom** modes.
- Configuring **NewAPI Provisioning**: Automatically setting up a local NewAPI instance, creating tokens, and writing channels [frontend/src/lib/queries/model-gateway.ts:73-85]().
- **Media Storage**: Configuring the OSS relay for reference images.
- **Model Mapping**: Associating logical DramaClaw model names (e.g., `DC-Image-2`) with actual upstream model strings.

Sources: [frontend/src/components/settings/settings-dialog.tsx:81-109](), [frontend/src/lib/queries/model-gateway.ts:102-109]()

---

# Page: Production Pipeline

# Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/routes/_app/projects.$project/ingest.tsx
- readme/README_zh.md

</details>



The DramaClaw production pipeline is an industrialized, end-to-end workflow designed to transform raw manuscripts into finished short dramas. It automates heavy-lifting tasks—such as character extraction, script beat planning, and multi-modal asset generation—while maintaining creative control through a series of review and commit gates.

### Pipeline Overview

The pipeline follows a linear progression from ingestion to final composition, though it supports non-linear exploration via the **Freezone (Infinite Canvas)**. Each stage produces structured data (stored in SQLite) and media assets (stored in the filesystem) that serve as inputs for the next phase.

#### High-Level Data Flow
The following diagram illustrates the transition from natural language inputs to the code entities and tasks that drive the production stages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Manuscript["Raw Manuscript (txt/md/docx)"]
        Directives["Visual/Narrative Style Directives"]
    end

    subgraph "Code Entity Space (Backend)"
        IngestTask["ingest_fast (Task)"]
        StoryGraph["Cognee Knowledge Graph"]
        EpisodePlanner["Episode Planner Agent"]
        AssetLibrary["Asset Library (Xia Tang)"]
        BeatRegistry["Beat Source Text"]
    end

    subgraph "Production Stages"
        Stage1["1. Ingest & Graphing"]
        Stage2["2. Episode & Asset Planning"]
        Stage3["3. Sketch & Render"]
        Stage4["4. Audio & Video Gen"]
        Stage5["5. Composition"]
    end

    Manuscript --> IngestTask
    IngestTask --> StoryGraph
    StoryGraph --> Stage1
    
    Directives --> EpisodePlanner
    EpisodePlanner --> BeatRegistry
    BeatRegistry --> Stage2
    
    Stage1 --> AssetLibrary
    AssetLibrary --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
```
**Sources:** [README.md:133-138](), [frontend/src/routes/_app/projects.$project/ingest.tsx:71-79]()

---

### 1. Ingest and Story Graph
The pipeline begins by uploading a manuscript via the `IngestPageContent` UI. The system executes the `ingest_fast` task, which uses the Cognee knowledge graph to parse the text. This stage extracts characters, defines their relationships, and establishes a narrative timeline.
*   **Key Entities:** `UploadNovel`, `StartIngest`, `FormatCheck`.
*   **For details, see [Ingest and Story Graph](#3.1).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:25-32](), [README.md:148-148]()

### 2. Episodes, Scripts, and Asset Planning
Once the story is graphed, the **Episode Planner Agent** segments the narrative into discrete episodes. Each episode is further broken down into "beats" (individual shots or scenes). During this stage, users plan the required **Identities** (Character consistency), **Scenes**, and **Props**.
*   **Key Entities:** `beat_source_text`, `SpineTemplate` (Drama vs. Narrated).
*   **For details, see [Episodes, Scripts, and Asset Planning](#3.2).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:74-79](), [README.md:149-151]()

### 3. Beat Workbench: Sketches and Renders
This stage focuses on the visual foundation of each beat. The system generates a "Sketch Pool" (line-art or stylized grids). Users select a candidate to become the active sketch. This process can be augmented by **Director World**, which provides 3D spatial anchors and 360-degree panoramas to ensure spatial consistency across different camera angles.
*   **Key Entities:** `visual_style`, `Director World 3D`, `SketchPool`.
*   **For details, see [Beat Workbench: Sketches and Renders](#3.3).**

**Sources:** [frontend/src/routes/_app/projects.$project/ingest.tsx:87-106](), [README.md:152-153](), [README.md:157-158]()

### 4. Beat Workbench: Audio and Video Generation
With a confirmed render, the pipeline moves to temporal asset generation.
*   **Audio:** Uses **IndexTTS2** for emotion-aware Text-to-Speech synthesis based on the script's dialogue and narration.
*   **Video:** Employs **Seedance 2.0** or **SuperPower 1.x** to animate the rendered frames. The system manages a `VideoPool` for versioning different animation attempts.
*   **For details, see [Beat Workbench: Audio and Video Generation](#3.4).**

**Sources:** [README.md:153-154](), [frontend/public/locales/en/translation.json:66-68]()

### 5. Asset Library (Xia Tang)
The **Asset Library** acts as the project's persistent memory. It stores validated Character Portraits, Scene Plates, and Props. This ensures that a character's appearance remains consistent from Episode 1 to Episode 100. The system uses AI detection to verify that assets in the sketches match the library definitions.
*   **Key Entities:** `CharacterIdentity`, `ScenePlate`, `PropLibrary`.
*   **For details, see [Asset Library: Characters, Scenes, and Props](#3.5).**

**Sources:** [README.md:149-149](), [frontend/src/routes/_app/projects.$project/ingest.tsx:35-35]()

---

### System Orchestration
The pipeline is orchestrated by the `api` service, which handles task scheduling and credit management.

| Stage | Primary Task/Agent | Frontend Component | Output Entity |
| :--- | :--- | :--- | :--- |
| **Ingest** | `ingest_fast` | `IngestPageContent` | Story Graph / Chapters |
| **Planning** | `EpisodePlannerAgent` | `EpisodesWorkbench` | Script Beats |
| **Visuals** | `SketchGen` / `RenderTask` | `BeatWorkbench` | Active Sketch / Render |
| **Media** | `TTSTask` / `VideoGenTask` | `VideoPane` | Audio/Video Clips |
| **Final** | `ComposeTask` | `ProjectExport` | .mp4 / Subtitles |

```mermaid
graph LR
    subgraph "Backend Task Runners (novelvideo)"
        T1["ingest_fast"]
        T2["episode_plan"]
        T3["sketch_gen"]
        T4["video_gen"]
    end

    subgraph "Persistence (ce-data)"
        DB[("SQLite (state.db)")]
        FS["Filesystem (Media Storage)"]
    end

    T1 --> DB
    T2 --> DB
    T3 --> FS
    T4 --> FS
    
    DB -.-> T2
    FS -.-> T4
```
**Sources:** [docker-compose.release.yml:23-24](), [docker-compose.selfhosted.release.yml:53-54](), [README.md:188-188]()

---

# Page: Ingest and Story Graph

# Ingest and Story Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/lib/queries/generation-credit-cost.ts
- frontend/src/lib/queries/ingest.ts
- frontend/src/routes/_app/projects.$project/ingest.tsx
- src/novelvideo/cognee/config.py
- src/novelvideo/cognee/store.py
- src/novelvideo/official_defaults.py
- src/novelvideo/shared/billing_errors.py
- src/novelvideo/utils/document_parsers.py
- tests/test_api_ingest_chapter_preview.py

</details>



The Ingest and Story Graph stage is the entry point of the DramaClaw production pipeline. It transforms raw literary manuscripts into a structured knowledge graph (Story Graph) containing characters, their relationships, and a chronological timeline of events. This process utilizes the **Cognee** framework to manage the semantic layer and **SQLite** for structured persistence.

## 1. Ingest Workflow Overview

The ingestion process begins in the `IngestPageContent` UI, where users provide the manuscript via file upload or direct text pasting. The system performs a format check and then initiates an asynchronous backend task to parse the content and build the graph.

### System Interaction Diagram

The following diagram illustrates the flow from the frontend UI to the backend ingestion services.

**Ingest Flow: UI to Graph**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["IngestPageContent [frontend/src/routes/_app/projects.$project/ingest.tsx]"] -- "POST /api/v1/projects/{id}/ingest/upload" --> B["useUploadNovel [frontend/src/lib/queries/ingest.ts]"]
        B -- "POST /api/v1/projects/{id}/ingest/start" --> C["useStartIngest [frontend/src/lib/queries/ingest.ts]"]
    end

    subgraph "Backend (FastAPI & Cognee)"
        D["upload_novel [src/novelvideo/api/routes/ingest.py]"] --> E["build_chapter_preview [src/novelvideo/api/chapter_preview.py]"]
        F["ingest_fast task"] --> G["CogneeStore [src/novelvideo/cognee/store.py]"]
        G --> H["cognee.add() / cognee.cognify()"]
        H --> I["Kuzu Graph DB / SQLite [src/novelvideo/sqlite_store.py]"]
    end

    C -- "Triggers Task" --> F
    B -- "Returns Preview" --> D
```
Sources: [frontend/src/routes/_app/projects.$project/ingest.tsx:25-43](), [frontend/src/lib/queries/ingest.ts:43-80](), [src/novelvideo/cognee/store.py:68-81]()

## 2. Document Parsing and Validation

DramaClaw supports `.txt`, `.md`, and `.docx` formats. Before full ingestion, the system generates a "Chapter Preview" to allow the user to verify that the parser correctly identified chapter boundaries.

### Implementation Details
- **Text Decoding**: Handles both `UTF-8` and `GBK` encodings [src/novelvideo/utils/document_parsers.py:48-52]().
- **DOCX Parsing**: Utilizes `python-docx` to extract text from paragraphs and tables, joining them with double newlines [src/novelvideo/utils/document_parsers.py:82-131]().
- **Billing Metrics**: The system calculates "billable characters" by stripping whitespace using regex `[\s\u3000]+` to ensure fair credit consumption for AI processing [src/novelvideo/utils/document_parsers.py:36-46]().

**Supported Formats and Logic**
| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| Extension Check | `is_supported_novel_path` | [src/novelvideo/utils/document_parsers.py:32-33]() |
| Chapter Splitting | `build_chapter_preview` | [src/novelvideo/api/chapter_preview.py:98-106]() |
| Billing Logic | `count_billable_novel_chars` | [src/novelvideo/utils/document_parsers.py:36-46]() |

Sources: [src/novelvideo/utils/document_parsers.py:9-12](), [tests/test_api_ingest_chapter_preview.py:121-138]()

## 3. Cognee Knowledge Graph Integration

The core of the "Story Graph" is powered by **Cognee**, which implements a RAG (Retrieval-Augmented Generation) pipeline to extract entities and relationships.

### The CogneeStore Class
The `CogneeStore` class [src/novelvideo/cognee/store.py:68-161]() acts as the unified storage layer. It manages two primary data destinations:
1.  **SQLite (`data.db`)**: Stores structured objects like `NovelCharacter`, `NovelEpisode`, and `NovelVisualBeat` [src/novelvideo/cognee/store.py:31-47]().
2.  **Kuzu (Graph)**: Manages semantic relationships and vector embeddings for character discovery and timeline consistency.

### LLM and Embedding Configuration
Cognee is configured to use the **NewAPI** gateway by default. It maps DramaClaw logical models to Cognee-specific providers:
- **LLM Model**: `DC-cognee-LLM` [src/novelvideo/official_defaults.py:6]().
- **Embedding Model**: `DC-cognee-embedding` (1024 dimensions) [src/novelvideo/official_defaults.py:8-9]().

**Data Flow: Entity Extraction**
```mermaid
sequenceDiagram
    participant UI as IngestPageContent
    participant Task as ingest_fast (Task)
    participant CS as CogneeStore
    participant Cog as Cognee Framework
    
    UI->>Task: Start Ingest (filename, spine_template)
    Task->>CS: ingest_and_extract(novel_path)
    CS->>Cog: add(text_content)
    Cog->>Cog: cognify() (Extract Entities/Triplets)
    Cog-->>CS: Extraction Results
    CS->>CS: sync_beat_asset_refs()
    CS-->>UI: Task Completed (Update Project State)
```
Sources: [src/novelvideo/cognee/store.py:68-81](), [src/novelvideo/cognee/config.py:56-68](), [src/novelvideo/official_defaults.py:1-10]()

## 4. Ingest Settings and Project Configuration

During ingestion, the user defines the high-level "DNA" of the project. These settings influence how the Story Graph is interpreted in later stages.

- **Spine Template**: `drama` (精品剧) or `narrated` (旁白剧). Note that `narration_style` is hidden if `drama` is selected [frontend/src/routes/_app/projects.$project/ingest.tsx:189-197]().
- **Visual Style**: Presets such as `chinese_period_drama`, `anime`, or `realistic` [frontend/src/routes/_app/projects.$project/ingest.tsx:87-106]().
- **Ethnicity**: Sets the default physical characteristics for character generation (e.g., `Chinese`, `Western`) [frontend/src/routes/_app/projects.$project/ingest.tsx:108-114]().

### Billing and Credits
Ingestion is a billable operation. The frontend uses `useGenerationCreditCost` to fetch the estimated cost based on character count before the user commits [frontend/src/routes/_app/projects.$project/ingest.tsx:37-44](). If credits are insufficient, the backend raises an `InsufficientCreditsError` [src/novelvideo/shared/billing_errors.py:14-25]().

Sources: [frontend/src/routes/_app/projects.$project/ingest.tsx:74-79](), [src/novelvideo/shared/billing_errors.py:7-11](), [frontend/src/lib/queries/generation-credit-cost.ts:45-91]()

---

# Page: Episodes, Scripts, and Asset Planning

# Episodes, Scripts, and Asset Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/lib/queries/episodes.test.tsx
- frontend/src/__tests__/lib/queries/scripts.test.tsx
- frontend/src/__tests__/lib/script-feedback.test.ts
- frontend/src/__tests__/routes/episodes-workbench-integration.test.ts
- frontend/src/__tests__/routes/ingest-credit-cost-contract.test.ts
- frontend/src/__tests__/routes/script-source-editor-integration.test.ts
- frontend/src/__tests__/routes/script-workflow-contract.test.ts
- frontend/src/components/episode/episode-asset-planning.tsx
- frontend/src/components/identity-picker-dialog.tsx
- frontend/src/lib/queries/episodes.ts
- frontend/src/lib/queries/scripts.ts
- frontend/src/lib/script-feedback.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx
- frontend/src/routes/_app/projects.$project/episodes.tsx
- src/novelvideo/agents/asset_compiler.py
- src/novelvideo/task_backend/runners/episode_assets.py
- src/novelvideo/task_backend/runners/identity.py
- tests/test_asset_compiler_prop_planning.py

</details>



This page details the lifecycle of a production episode within DramaClaw, moving from high-level story graph nodes to a granular, per-beat production script and the associated asset requirements (Identities, Scenes, and Props).

## 1. Episode Lifecycle Overview

The episode lifecycle begins after a novel is ingested and the story graph is constructed. Production is managed through the **Episodes Workbench**, which orchestrates planning, scriptwriting, and asset preparation.

### 1.1 Data Flow: From Story Graph to Script
1.  **Episode Planning**: The system partitions the story graph into production units (episodes) based on plot density and length targets [frontend/src/lib/queries/episodes.ts:107-121]().
2.  **Script Generation**: The `script_writer` agent transforms raw novel content into `beat_source_text`, a specialized screenplay format that identifies locations, characters, and visual actions [src/novelvideo/agents/asset_compiler.py:24-28]().
3.  **Asset Planning**: The `AssetCompiler` parses the script to identify specific Identities (character appearances), Scenes (3D environments/plates), and Props required for visual generation [src/novelvideo/agents/asset_compiler.py:1-21]().

### 1.2 System Mapping: Natural Language to Code Entities

The following diagram maps the production concepts (Natural Language Space) to the specific classes and API routes (Code Entity Space) that implement them.

**Diagram: Episode Production Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Production Episode"]
        B["Screenplay / Script"]
        C["Character Visuals"]
        D["Physical Locations"]
        E["Key Objects"]
    end

    subgraph "Code Entity Space"
        A1["Episode Model"]
        A2["POST /episodes/plan"]
        B1["beat_source_text"]
        B2["TASK_TYPES.SCRIPT_WRITER"]
        C1["Identity (NovelIdentity)"]
        D1["Scene (NovelScene)"]
        E1["Prop (NovelProp)"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    E --- E1

    style A1 fill:none,stroke-dasharray: 5 5
    style B1 fill:none,stroke-dasharray: 5 5
```
Sources: [frontend/src/lib/queries/episodes.ts:25-35](), [src/novelvideo/agents/asset_compiler.py:16-21](), [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:124-135]().

---

## 2. The Episodes Workbench UI

The workbench is implemented in `frontend/src/routes/_app/projects.$project/episodes.tsx` and provides two primary views:
1.  **Episode List**: A high-level dashboard showing the production status (Health Bar) and planning shortcuts for all episodes [frontend/src/routes/_app/projects.$project/episodes.tsx:115-137]().
2.  **Episode Detail (Script Tab)**: The focused workspace for editing the `beat_source_text` and managing per-episode assets [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:76-155]().

### 2.1 Episode Planning and Re-planning
Users can trigger the `build_episodes` task to generate the initial episode list. This task is credit-gated and uses the `usePlanEpisodes` mutation [frontend/src/lib/queries/episodes.ts:107-121]().

### 2.2 Script Editing and Rewriting
The `EpisodeSourceEditor` allows manual refinement of the script. For "Narrated" (解说) projects, the system provides a `useGenerateRewrite` hook that allows AI-assisted adjustment of beat counts and character limits [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:152-154]().

Sources: [frontend/src/routes/_app/projects.$project/episodes.tsx:141-208](), [frontend/src/lib/queries/episodes.ts:123-150]().

---

## 3. Asset Planning (The AssetCompiler)

The `AssetCompiler` is the core backend service responsible for extracting structured asset requirements from the unstructured script text.

### 3.1 Planning Workflow
The planning tasks are executed asynchronously via the `TaskBackend`.

| Task Type | Backend Runner | Logic Description |
| :--- | :--- | :--- |
| `identity_planner` | `runners/identity.py` | Extracts characters from the script and maps them to global Identities. |
| `episode_scene_planner` | `runners/episode_assets.py` | Identifies locations and suggests plate variations (e.g., "Rainy", "Night"). |
| `episode_prop_planner` | `runners/episode_assets.py` | Detects significant objects and promotes them to the global library. |

### 3.2 Asset Extraction Logic
The `AssetCompiler` uses PydanticAI agents to enforce strict validation rules:
*   **Prop Consistency**: Prop names must exist verbatim in the script text or the existing candidate pool [src/novelvideo/agents/asset_compiler.py:90-91]().
*   **Scene Reconciliation**: The system distinguishes between "Base Scenes" (physical locations) and "Derived Scenes" (visual states) to prevent library bloat [src/novelvideo/agents/asset_compiler.py:175-187]().

**Diagram: Asset Extraction Data Flow**
```mermaid
sequenceDiagram
    participant UI as Episode Workbench
    participant API as API Controller
    participant TB as Task Backend
    participant AC as AssetCompiler (Agent)
    participant DB as SQLite / Cognee

    UI->>API: POST /episodes/{n}/props/plan
    API->>TB: Enqueue episode_prop_planner
    TB->>AC: compile_episode_props(episode_obj)
    AC->>AC: parse_scene_blocks(beat_source_text)
    AC->>DB: Check existing global props
    AC->>AC: Validate prop_name exists in block_text
    AC-->>TB: Return PropRequirement[]
    TB->>DB: update_episode(prop_menu)
    TB-->>UI: Task Complete (SSE)
```
Sources: [src/novelvideo/task_backend/runners/episode_assets.py:113-150](), [src/novelvideo/agents/asset_compiler.py:76-95](), [tests/test_asset_compiler_prop_planning.py:143-174]().

---

## 4. Implementation Details

### 4.1 Credit Gating and Billing
Every planning action is associated with a specific billing key. The frontend uses `useGenerationCreditCost` to fetch costs and display `CreditCostInline` components [frontend/src/__tests__/routes/episodes-workbench-integration.test.ts:33-40]().

*   `identity_planner`: Character appearance planning.
*   `episode_scene_planner`: Scene/Plate planning.
*   `episode_prop_planner`: Prop identification.

### 4.2 Task Reconciliation
When a script is being generated, the UI monitors both `script_writer` and `literal_script_writer` task types to ensure the progress bar reflects the current backend activity accurately [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:124-135]().

Sources: [frontend/src/lib/queries/episodes.ts:171-184](), [frontend/src/lib/queries/generation-credit-cost.ts](), [frontend/src/__tests__/routes/script-workflow-contract.test.ts:11-30]().

---

# Page: Beat Workbench: Sketches and Renders

# Beat Workbench: Sketches and Renders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/action-panel.test.tsx
- frontend/src/__tests__/components/episode/beat-workbench/batch-bar.test.tsx
- frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx
- frontend/src/__tests__/lib/queries/sketches.test.tsx
- frontend/src/__tests__/routes/beats-main-ui-contract.test.ts
- frontend/src/components/assets/props-panel.tsx
- frontend/src/components/episode/beat-workbench/batch-bar.tsx
- frontend/src/components/episode/beat-workbench/render-section.tsx
- frontend/src/components/episode/beat-workbench/single-beat-panel.tsx
- frontend/src/components/episode/beat-workbench/sketch-section.tsx
- frontend/src/lib/queries/sketches.ts
- frontend/src/lib/task-scope.test.ts
- frontend/src/lib/task-scope.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/beats.lazy.tsx
- frontend/src/stores/episode-workbench-store.ts
- src/novelvideo/generators/scene_reference_images.py
- tests/test_api_sketch_ai_detection.py

</details>



The Beat Workbench is the core visual production environment in DramaClaw. It manages the lifecycle of a beat's visual representation, transitioning from textual descriptions to AI-generated "sketches" (storyboard candidates) and finally to high-fidelity "renders" (production frames).

## Visual Production Workflow

The workflow follows a strict promotion path: **Script Beat** $\rightarrow$ **Sketch Pool** $\rightarrow$ **Active Sketch** $\rightarrow$ **Background Anchor** $\rightarrow$ **Render**.

### 1. Sketch Generation and Grid Pool
For every beat, the system generates a "Grid Pool" of candidate images based on the `visual_description` and `sketch_colors` defined in the script.
*   **Task Execution**: The `sketch_regen` task is triggered via `useRegenerateSketches` [frontend/src/components/episode/beat-workbench/sketch-section.tsx:112]().
*   **Candidate Management**: Candidates are displayed in the `SketchSection`. Users can view multiple versions, and the "Seen" state of these images is tracked via `useSeenPoolStore` [frontend/src/components/episode/beat-workbench/sketch-section.tsx:44]().
*   **Promotion**: Selecting a candidate promotes it to the beat's active `sketch_url` using the `usePoolSelect` mutation [frontend/src/components/episode/beat-workbench/sketch-section.tsx:111]().

### 2. Director World 3D Integration
DramaClaw allows injecting 3D spatial data into the 2D sketch pipeline.
*   **Stage Manifest**: The `useBeatDirectorStageManifest` hook fetches 3D scene data (e.g., Gaussian Splats) for the specific beat [frontend/src/components/episode/beat-workbench/sketch-section.tsx:123-128]().
*   **Director Control**: Users can open the `ThreeDDirectorDialog` to capture specific camera angles. These captures are converted to sketches via the `sketch_generation` task [frontend/src/components/episode/beat-workbench/sketch-section.tsx:154-164]().

### 3. Background Anchors
Background anchors serve as the stable visual foundation for the final render. They ensure environmental consistency.
*   **Anchor Types**: Supported types include `master` (canonical front-facing), `reverse` (180-degree opposite), and `director_env_only` [frontend/src/components/episode/beat-workbench/render-section.tsx:100-104]().
*   **Cropping**: Anchors can be cropped to specific aspect ratios using `useCropBeatBackgroundAnchor` to align with the project's output resolution [frontend/src/components/episode/beat-workbench/render-section.tsx:166]().

### 4. Final Render Generation
The Render stage uses the promoted sketch as a structural guide and the background anchor as a style/detail guide.
*   **Task Execution**: Triggered by `useRegenerateRenderBeats`, which initiates the `selected_regen` task [frontend/src/components/episode/beat-workbench/render-section.tsx:138-184]().
*   **Promotion**: Similar to sketches, one candidate from the render pool is promoted to the beat's `frame_url`, which serves as the first frame for subsequent video generation [frontend/src/components/episode/beat-workbench/render-section.tsx:137]().

---

## Data Flow: Text to Render

The following diagram illustrates how natural language descriptions from the script are transformed into code-managed assets and tasks.

**Visual Asset Promotion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SD["visual_description [Script]"]
        SC["sketch_colors [Script]"]
    end

    subgraph "Code Entity Space (frontend/src/types/episode.ts)"
        Beat["Beat Object"]
        SketchUrl["beat.sketch_url"]
        FrameUrl["beat.frame_url"]
    end

    subgraph "Task Execution (novelvideo/tasks)"
        T1["sketch_regen (Task)"]
        T2["selected_regen (Task)"]
    end

    SD --> T1
    SC --> T1
    T1 -->|Produces| Pool["PoolImage[]"]
    Pool -->|usePoolSelect| SketchUrl
    SketchUrl --> T2
    T2 -->|Produces| RenderPool["PoolImage[]"]
    RenderPool -->|Promotion| FrameUrl
```
**Sources:** [frontend/src/components/episode/beat-workbench/sketch-section.tsx:100-164](), [frontend/src/components/episode/beat-workbench/render-section.tsx:126-184](), [frontend/src/types/episode.ts:1-124]()

---

## Implementation Details

### Component Structure
The workbench is divided into two primary React components managed within the `ActionPanel` [frontend/src/components/episode/beat-workbench/action-panel.tsx:8-100]().

| Component | Responsibility | Key Hooks |
| :--- | :--- | :--- |
| `SketchSection` | Managing sketch candidates and 3D captures. | `useRegenerateSketches`, `usePoolSelect`, `useDirectorControlToSketch` |
| `RenderSection` | Managing background anchors and final frames. | `useRegenerateRenderBeats`, `useUpdateBeatBackgroundAnchor`, `useCropBeatBackgroundAnchor` |

### Task Scoping and Hashing
To maintain UI state (like loading spinners) across page refreshes, DramaClaw uses a deterministic hashing mechanism to identify tasks. The frontend reproduces the backend's SHA-1 hashing logic.

*   **Logic**: The scope is derived from a label and a JSON-stringified config [frontend/src/lib/task-scope.ts:95-97]().
*   **Function**: `taskConfigScope(label, config)` [frontend/src/lib/task-scope.ts:95]().
*   **Usage**: Used to reconcile the local task state with the global `/tasks` SSE stream [frontend/src/lib/task-scope.ts:10-15]().

**Task State Reconciliation**
```mermaid
graph LR
    subgraph "Backend (Python)"
        B_Hash["task_config_scope()"]
    end

    subgraph "Frontend (TypeScript)"
        F_Hash["taskConfigScope() [lib/task-scope.ts]"]
        TC["useTaskController [hooks/use-task-controller.ts]"]
    end

    B_Hash -->|Stores in DB| Row["Task Row (scope column)"]
    F_Hash -->|Calculates| LocalScope["Local Scope String"]
    Row -->|SSE Stream| TC
    LocalScope -->|Compare| TC
    TC -->|Match| UI["Update Loading/Progress UI"]
```
**Sources:** [frontend/src/lib/task-scope.ts:1-117](), [frontend/src/hooks/use-task-controller.ts:1-50]()

---

## Key Functions and Classes

### Frontend Queries & Mutations
*   **`usePoolSelect`**: Promotes a `PoolImage` to the active slot for a beat.
    *   File: [frontend/src/lib/queries/sketches.ts]()
    *   Call Site: [frontend/src/components/episode/beat-workbench/sketch-section.tsx:111]()
*   **`useRegenerateSketches`**: Triggers the `sketch_regen` task for a specific beat or episode.
    *   File: [frontend/src/lib/queries/sketches.ts]()
    *   Call Site: [frontend/src/components/episode/beat-workbench/sketch-section.tsx:112]()

### Backend Generation Logic
*   **`_scene_context`**: Constructs the effective prompt for scene assets by merging base scene descriptions and variant deltas [src/novelvideo/generators/scene_reference_images.py:51-94]().
*   **`_master_prompt`**: Defines the prompt structure for the "Master" background anchor, emphasizing composition and 180-degree spatial coverage [src/novelvideo/generators/scene_reference_images.py:175-200]().

**Sources:** [frontend/src/components/episode/beat-workbench/sketch-section.tsx:1-200](), [frontend/src/components/episode/beat-workbench/render-section.tsx:1-200](), [src/novelvideo/generators/scene_reference_images.py:1-200](), [frontend/src/lib/task-scope.ts:1-117]()

---

# Page: Beat Workbench: Audio and Video Generation

# Beat Workbench: Audio and Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/video-pane.test.tsx
- frontend/src/__tests__/lib/queries/seedance2-prompt.test.tsx
- frontend/src/components/episode/beat-workbench/video-pane.tsx
- frontend/src/lib/queries/video.ts
- src/novelvideo/api/routes/scripts.py
- src/novelvideo/freezone/video_node.py
- src/novelvideo/generators/video_generator.py
- src/novelvideo/task_backend/runners/video.py
- tests/test_api_seedance2_prompt_route.py
- tests/test_freezone_video_backend.py
- tests/test_seedance2_request.py

</details>



The **Beat Workbench** serves as the granular production environment for individual beats within an episode. While visual sketches and renders provide the static foundation, the Audio and Video generation workflows transform these assets into dynamic, multi-modal content. This stage integrates Text-to-Speech (TTS) via **IndexTTS2** and advanced Video generation through **Seedance 2.0** and legacy **SuperPower 1.x** paths.

## 1. Video Generation Workflows

DramaClaw supports two primary video generation paths, controlled via the `VideoPane` component and the backend `VideoGenerator` factory.

### 1.1 Seedance 2.0 (Multimodal)
Seedance 2.0 is the modern, multimodal generation path. It allows for complex referencing of images, audio, and text overlays.

*   **Prompt Generation**: Uses `useGenerateSeedance2Prompt` [frontend/src/components/episode/beat-workbench/video-pane.tsx:39-39]() to call the backend agent for optimizing subject, scene, lighting, and camera prompts based on visual references.
*   **Reference Management**: Supports multiple reference types (images, audio, roles) which are mapped via `buildSeedance2LabelIdentityMaps` [frontend/src/components/episode/beat-workbench/video-pane.tsx:71-71]().
*   **Modes**: Includes `first_frame` (image-to-video), `first_last_frame` (interpolation), and `multimodal_reference` [frontend/src/__tests__/components/episode/beat-workbench/video-pane.test.tsx:93-95]().

### 1.2 SuperPower 1.x (Legacy)
The legacy path focuses on single-frame motion generation using the `video_prompt` field.
*   **Prompting**: Relies on `useGenerateBeatVideoPrompt` [frontend/src/components/episode/beat-workbench/video-pane.tsx:38-38]() to generate motion-specific instructions for models like LTX-Video or Wan2.6.

### System Data Flow: Video Generation
The following diagram illustrates the flow from a user request in the `VideoPane` to the task execution in the backend.

**Video Generation Logic Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        VP["VideoPane (video-pane.tsx)"]
        VQ["useRegenerateBeatVideo (video.ts)"]
        VP -- "trigger mutation" --> VQ
    end

    subgraph "API Layer (FastAPI)"
        VR["POST /projects/.../video/regenerate"]
        TR["Task Registry"]
        VR -- "schedules" --> TR
    end

    subgraph "Backend Runner (Python)"
        SVR["_run_single_video_async (runners/video.py)"]
        VGF["create_video_generator (video_generator.py)"]
        SVR -- "factory" --> VGF
        VGF -- "returns" --> HVM["HuimengVideoGenerator / Seedance2VideoGenerator"]
    end

    VQ -- "API Call" --> VR
    TR -- "executes" --> SVR
    HVM -- "API Request" --> Provider["NewAPI / Huimeng API"]
```
**Sources:** [frontend/src/components/episode/beat-workbench/video-pane.tsx:40-46](), [src/novelvideo/task_backend/runners/video.py:80-115](), [src/novelvideo/generators/video_generator.py:150-156]()

---

## 2. Seedance 2.0 Prompt Engineering

Seedance 2.0 prompt generation is a sophisticated process that bridges natural language descriptions with model-specific technical tags.

### 2.1 Prompt Templates and Guidance
The system provides a set of guidance templates to ensure prompt quality across five dimensions:
| Key | Label | Description |
| :--- | :--- | :--- |
| `subject` | 主体 | Focuses on core characters/objects and actions. |
| `scene` | 场景 | Environment, props, and spatial relationships. |
| `lighting` | 光影 | Light layers, temperature, and atmosphere. |
| `camera` | 镜头 | Viewpoint, speed, and motion direction. |
| `style` | 风格 | Texture, era, and color tendency. |

**Sources:** [frontend/src/components/episode/beat-workbench/video-pane.tsx:116-147]()

### 2.2 Mention Normalization
To facilitate multimodal references, the system uses a mention syntax (e.g., `@图片1`). The backend normalizes these mentions before sending them to the generation provider.
*   **Function**: `build_seedance2_huimeng_params` [tests/test_seedance2_request.py:71-71]() strips the `@` symbol and ensures indices match the provided reference list.
*   **Validation**: The system enforces limits (e.g., max 9 images) and validates that every mention in the prompt has a corresponding uploaded asset [tests/test_seedance2_request.py:90-110]().

---

## 3. Audio Generation and Narrator Voice

Audio generation involves managing project-wide narrator voices and per-beat TTS segments.

### 3.1 Narrator Voice Management
Users can establish a consistent narrator voice through several methods:
1.  **Upload**: `useUploadNarratorVoice` [frontend/src/lib/queries/video.ts:104-104]() for external audio files.
2.  **Record**: `useRecordNarratorVoice` [frontend/src/lib/queries/video.ts:120-120]() via browser microphone.
3.  **Project Library**: `useCopyProjectNarratorVoice` [frontend/src/lib/queries/video.ts:133-133]() using existing assets.

### 3.2 TTS Execution
The `audio_type` field in the beat script (either `narration` or `dialogue`) determines the TTS engine parameters. The system uses **IndexTTS2** for high-quality voice cloning.
*   **Trimming**: Audio references can be trimmed to a specific window (3-5 seconds recommended) via `useTrimNarratorVoice` [frontend/src/lib/queries/video.ts:146-146]().

---

## 4. Video Pool and Versioning

DramaClaw maintains a `VideoPool` for each beat, allowing users to iterate on different models or prompts without losing previous work.

*   **Versioning**: Each generation creates a new `VideoPoolEntry` [frontend/src/lib/queries/video.ts:225-226]().
*   **Selection**: The `useVideoPoolSelect` mutation [frontend/src/components/episode/beat-workbench/video-pane.tsx:46-46]() allows promoting a specific version to the "Active" slot used for the final composition.
*   **Status Tracking**: `useSeedance2BeatStatus` [frontend/src/components/episode/beat-workbench/video-pane.tsx:42-42]() monitors the preparation state of references (images/audio) before a generation is allowed to start.

---

## 5. Credit Reservation and Billing

Long-running generation tasks (Video and TTS) interact with the `UsageMeter` to ensure credit availability.

### 5.1 Reservation Flow
1.  **Reserve**: Before calling the AI provider, the system calls `reserve_current_model_call_credit` [src/novelvideo/generators/video_generator.py:61-61]().
2.  **Confirm**: Upon successful generation, the reservation is confirmed via `bump_model_call` [src/novelvideo/generators/video_generator.py:102-102]().
3.  **Refund**: If the task fails or is cancelled, `refund_model_call_credit_reservation` is invoked [src/novelvideo/generators/video_generator.py:86-86]().

**Entity Mapping: Billing and Task Execution**
```mermaid
graph LR
    subgraph "Code Entities"
        UM["UsageMeter (ports.py)"]
        VG["VideoGeneratorBase (video_generator.py)"]
        RB["_reserve_video_model_call"]
        CB["_confirm_video_model_call"]
    end

    subgraph "Logical States"
        CRED["Credit Balance"]
        TASK["Generation Task"]
    end

    VG -- "calls" --> RB
    RB -- "decrements (pending)" --> CRED
    VG -- "on success" --> CB
    CB -- "finalizes" --> CRED
    VG -- "on failure" --> RF["_refund_video_model_call"]
    RF -- "restores" --> CRED
```
**Sources:** [src/novelvideo/generators/video_generator.py:54-110](), [src/novelvideo/api/routes/scripts.py:35-47]()

---

## 6. Implementation Details

### Key Classes and Functions

| Component | File Path | Role |
| :--- | :--- | :--- |
| `VideoPane` | `frontend/.../video-pane.tsx` | Main UI for beat-level video/audio controls. |
| `HuimengVideoGenerator` | `src/.../video_generator.py` | Implementation for Seedance/Huimeng API interactions. |
| `PathResolver` | `src/.../path_resolver.py` | Calculates storage paths for `video(beat_num)` and `audio(beat_num)`. |
| `prepare_seedance2_generation_inputs` | `src/.../runners/video.py` | Orchestrates multimodal inputs (images/audio/prompts) for the generator. |

**Sources:** [frontend/src/components/episode/beat-workbench/video-pane.tsx:12-33](), [src/novelvideo/task_backend/runners/video.py:138-160](), [src/novelvideo/generators/video_generator.py:150-182]()

---

# Page: Asset Library: Characters, Scenes, and Props

# Asset Library: Characters, Scenes, and Props

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/m05-credit-cost.ce.test.tsx
- frontend/src/__tests__/lib/queries/generation-credit-cost.test.tsx
- frontend/src/__tests__/lib/queries/scenes.test.tsx
- frontend/src/__tests__/task-center/task-errors.test.ts
- frontend/src/components/assets/props-panel.tsx
- frontend/src/components/assets/scenes-panel.tsx
- frontend/src/components/episode/beat-workbench/render-section.tsx
- frontend/src/components/identity-picker-dialog.tsx
- frontend/src/lib/queries/characters.ts
- frontend/src/lib/queries/scenes.ts
- frontend/src/lib/task-scope.test.ts
- frontend/src/lib/task-scope.ts
- frontend/src/routes/_app/projects.$project/characters.lazy.tsx
- frontend/src/task-center/task-errors.ts
- src/novelvideo/api/app.py
- src/novelvideo/task_backend/runners/identity.py

</details>



The Asset Library (internally referred to as **Xia Tang** or the Asset Workbench) is the central repository for project-wide reusable entities. It manages the lifecycle of **Characters** (Identities), **Scenes** (Plates and Variants), and **Props**, ensuring visual consistency across multiple episodes.

## System Overview

The Asset Library bridges the gap between the initial story ingestion and the per-beat rendering pipeline. Assets are either manually created or automatically planned during the `build_characters` or `build_scenes` tasks.

### Core Data Entities

| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| **Character** | `Character` [frontend/src/types/character.ts]() | High-level persona containing biographical data and multiple identities. |
| **Identity** | `Identity` [frontend/src/types/character.ts]() | A specific visual version of a character (e.g., "Childhood", "Battle Armor"). |
| **Scene** | `SceneAsset` [frontend/src/types/scene.ts]() | A location with environment prompts, master plates, and 360 pano data. |
| **Prop** | `PropAsset` [frontend/src/types/prop.ts]() | Reusable objects with visual prompts and owner associations. |

## Implementation Architecture

The Asset Library is implemented as a set of React panels within the `characters.lazy.tsx` route, utilizing TanStack Query for state management and a custom hashing mechanism to track asynchronous AI generation tasks.

### Asset Task Reconciliation
To maintain UI responsiveness during long-running AI generations (e.g., generating a character portrait or a scene plate), the frontend uses `useTaskController` [frontend/src/hooks/use-task-controller.ts](). It reconciles local asset cards with backend tasks using a deterministic hashing algorithm.

#### Deterministic Scope Hashing
The frontend must mirror the backend's SHA-1 hashing logic to match task rows in the database.

Title: Asset Task Scope Reconciliation
```mermaid
graph TD
    subgraph "Code Entity Space"
        FE_TS["task-scope.ts"]
        BE_TI["task_identity.py"]
        BE_TS["task_scopes.py"]
    end

    subgraph "Logic Flow"
        INPUT["Asset Config (Name, Kind)"] -->|canonicalJson| JSON["Sorted JSON String"]
        JSON -->|sha1Hex| HASH["12-char SHA-1 Prefix"]
        HASH -->|label__hash| SCOPE["Task Scope ID"]
    end

    FE_TS -->|matches| BE_TI
    FE_TS -->|matches| BE_TS
    SCOPE -->|Reconcile| UI["Asset Card Loading State"]
```
Sources: [frontend/src/lib/task-scope.ts:1-15](), [frontend/src/lib/task-scope.ts:88-116]()

## Characters and Identities

Characters are managed via the `CharactersPanel`. Each character can have multiple **Identities**, which serve as the visual anchors for the rendering engine.

### Key Functions
- **Portrait Generation**: `useGeneratePortraitAsync` [frontend/src/lib/queries/characters.ts]() triggers the AI to create a character's reference image.
- **Identity Promotion**: Users can promote a generated image from a "Grid Pool" to the canonical "Identity Portrait" [frontend/src/routes/_app/projects.$project/characters.lazy.tsx:49]().

## Scene Management

Scenes are more complex than characters, involving multiple visual layers: **Master Plates**, **Reverse Plates**, and **360 Panoramas**.

### Scene Plate Workflow
A scene plate is defined by its `base_scene_id`, `variant_id`, and `time_of_day`. The system uses `useScenePlatePreview` to resolve which specific plate should be used for a given beat [frontend/src/lib/queries/scenes.ts:60-89]().

Title: Scene Asset Data Flow
```mermaid
sequenceDiagram
    participant UI as ScenesPanel
    participant Q as useScenePlatePreview
    participant API as FastAPI (scenes.py)
    participant S as Storage (S3/Local)

    UI->>Q: Request Plate (Scene_A, Night)
    Q->>API: GET /plate-preview?time_of_day=Night
    API->>API: Resolve status (time_baked | relight)
    API-->>Q: Return ScenePlatePreview Object
    Q-->>UI: Render Preview Image
    UI->>S: Fetch master_url [resolveMediaUrl]
```
Sources: [frontend/src/lib/queries/scenes.ts:28-47](), [frontend/src/components/assets/scenes-panel.tsx:121-145]()

### Director World Integration
Scenes can be promoted to "Director World" environments. This involves:
1. **Pano Generation**: Generating a 360 equirectangular image via `useGenerateScenePanoAsync` [frontend/src/lib/queries/scenes.ts:246]().
2. **3GS Conversion**: Converting 2D plates into 3D Gaussian Splatting environments via `useGenerateScene3gsPlyAsync` [frontend/src/lib/queries/scenes.ts:237]().

## Props Library

Props are managed in the `PropsPanel` [frontend/src/components/assets/props-panel.tsx](). They are primarily used as visual references in the prompt engineering phase of the production pipeline.

- **Creation**: `useCreateProp` [frontend/src/lib/queries/props.ts:57]().
- **Task Scoping**: Uses `propReferenceAssetScope` to track generation progress [frontend/src/lib/task-scope.ts:114-116]().

## Credit and Billing Gating

Asset generation is gated by the system's credit system. In the **Community Edition (CE)**, these costs are often hidden or bypassed, but the infrastructure remains in place.

- **Cost Fetching**: `useGenerationCreditCost` [frontend/src/lib/queries/generation-credit-cost.ts]() retrieves the price for specific actions like `build_scenes` or `image_selection`.
- **Error Handling**: If a billing rule is missing, the system throws a `BillingRuleNotConfiguredError` [frontend/src/lib/api-errors.ts:63](), which is caught and displayed to the user via `taskErrorMessage` [frontend/src/task-center/task-errors.ts:12-16]().

Title: Billing Gate Architecture
```mermaid
graph LR
    subgraph "Frontend"
        UI["Asset Action (e.g. Generate)"]
        HOOK["useGenerationCreditCost"]
        DISP["CreditCostInline"]
    end

    subgraph "Backend (novelvideo.api.app)"
        API["FastAPI Handler"]
        ERR["BillingRuleNotConfiguredError"]
    end

    UI --> HOOK
    HOOK --> API
    API -- "409 Conflict" --> ERR
    ERR --> UI
    UI --> DISP
```
Sources: [frontend/src/lib/queries/generation-credit-cost.ts:15-16](), [src/novelvideo/api/app.py:174-187](), [frontend/src/__tests__/components/episode/beat-workbench/m05-credit-cost.ce.test.tsx:131-160]()

---

# Page: Freezone (Infinite Canvas)

# Freezone (Infinite Canvas)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/api/ops.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- license-inventory.csv
- src/novelvideo/api/routes/freezone.py

</details>



Freezone is a non-linear, node-based creative workbench designed as a complement to the structured mainline production pipeline. While the [Production Pipeline](#3) follows a strict novel-to-video flow, Freezone provides an infinite spatial canvas for experimental generation, asset editing, and multi-modal orchestration. It allows creators to bridge "Natural Language Space" (prompts) and "Code Entity Space" (node data, backend jobs, and persistent assets).

### System Purpose and Integration
Freezone acts as a "scratchpad" where users can ingest assets from the mainline pipeline (e.g., Beat Contexts), perform specialized AI tasks (e.g., Image-to-Video, Outpainting), and then "Commit" results back into the project's canonical slots.

```mermaid
graph LR
    subgraph "Mainline Pipeline"
        [BeatContext]
        [AssetLibrary]
    end

    subgraph "Freezone Canvas (ReactFlow)"
        direction TB
        Node1["ImageGenNode"]
        Node2["VideoNode"]
        Node3["ThreeDWorldNode"]
        Node1 --> Node2
    end

    subgraph "Backend (FastAPI)"
        [SkillRegistry]
        [TaskRunner]
        [CanvasStore]
    end

    [BeatContext] -- "Drag & Drop" --> Node1
    Node2 -- "Commit to Slot" --> [AssetLibrary]
    Node1 -- "SkillRunRequest" --> [SkillRegistry]
    [TaskRunner] -- "SSE Progress" --> Node1
```
**Sources:** `frontend/src/features/canvas/Canvas.tsx:43-64`(), `src/novelvideo/api/routes/freezone.py:190-212`()

---

## 4.1 Canvas Engine and Interaction Model
The Freezone frontend is built on **ReactFlow**, utilizing a custom interaction model for high-density creative work. It supports standard node/edge lifecycles alongside advanced spatial features like marquee selection, snap-align guides, and viewport bookmarks.

*   **Interaction Primitives:** Includes `alt-drag` for node duplication, `space-bar` for panning, and middle-mouse pan [frontend/src/features/canvas/Canvas.tsx:145-149]().
*   **Asset Ingestion:** Supports `application/x-freezone-asset` MIME types for dragging assets from the sidebar or history into the canvas [frontend/src/features/canvas/domain/assetDrag.ts:13-21]().
*   **Viewport Management:** Users can capture and jump to viewport bookmarks using digit keys [frontend/src/features/canvas/Canvas.tsx:67-68]().

For details, see [Canvas Engine and Interaction Model](#4.1).

**Sources:** `frontend/src/features/canvas/Canvas.tsx:13-31`(), `frontend/src/features/canvas/domain/assetDrag.ts:10-21`()

---

## 4.2 Canvas Node Types
Freezone defines a specialized registry of `CANVAS_NODE_TYPES` that represent various AI capabilities and data entities. Each node is a self-contained unit of state and execution.

| Node Type | Purpose | Key Data Entities |
| :--- | :--- | :--- |
| `imageGen` | Text-to-image and album management | `imageUrl`, `prompt`, `model` |
| `imageEdit` | Image-to-image, outpainting, relighting | `referenceUrls`, `maskUrl` |
| `video` | Multi-mode video generation | `videoUrl`, `cameraTemplateId`, `durationSeconds` |
| `threeDWorld` | 3D Gaussian Splatting and Pano-360 viewers | `plyUrl`, `panoUrl`, `director_control_bundle` |
| `beatContext` | Bridge to mainline pipeline beats | `beat_id`, `episode_id` |

For details, see [Canvas Node Types](#4.2).

**Sources:** `frontend/src/features/canvas/domain/canvasNodes.ts:3-56`(), `frontend/src/features/canvas/domain/assetDrag.ts:85-119`(), `frontend/src/api/ops.ts:189-210`()

---

## 4.3 Freezone Backend: Skills, Jobs, and Task Runners
The backend implements a **Skill Registry** pattern. Every node action (e.g., "Generate Video") maps to a `SkillDefinition` which validates inputs (`ResolvedSkillInput`) and dispatches asynchronous jobs.

### Execution Flow: Node to Task
The bridge between the UI and the execution engine is mediated by `SkillRunRequest` and the `TaskRunner`.

```mermaid
sequenceDiagram
    participant UI as Canvas Node (React)
    participant API as /freezone/skill/run
    participant SR as SkillRegistry
    participant TR as TaskRunner (Celery/In-Process)

    UI->>API: POST SkillRunRequest {node_id, skill_id, params}
    API->>SR: find_skill(skill_id)
    SR-->>API: ResolvedSkillInput
    API->>TR: Dispatch Job (job_id)
    TR-->>API: Accepted
    API-->>UI: FreezoneJobAcceptedResponse
    TR->>UI: SSE: Task Progress / Completion
```
**Sources:** `src/novelvideo/api/routes/freezone.py:190-201`(), `frontend/src/api/ops.ts:134-161`()

For details, see [Freezone Backend: Skills, Jobs, and Task Runners](#4.3).

---

## 4.4 Auto-Layout and Spatial Orchestration
To manage complex node graphs, Freezone includes a spatial orchestration layer using the **Sugiyama algorithm** for hierarchical auto-layout.

*   **Component Identification:** The system identifies disconnected sub-graphs (components) and layers them based on edge directionality [frontend/src/features/canvas/Canvas.tsx:128]().
*   **Shelf Packing:** Disconnected components or orphaned nodes are organized using a shelf-packing algorithm to maximize canvas utility.
*   **Batch Actions:** The `MultiSelectionToolbar` allows users to perform batch skill execution (e.g., "Upscale all selected images") and batch connections [frontend/src/features/canvas/Canvas.tsx:104-108]().

For details, see [Auto-Layout and Spatial Orchestration](#4.4).

**Sources:** `frontend/src/features/canvas/Canvas.tsx:104-128`(), `frontend/src/features/canvas/application/autoLayout.ts`()

---

# Page: Canvas Engine and Interaction Model

# Canvas Engine and Interaction Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/group-selection-delete.test.ts
- frontend/src/__tests__/features/canvas/reference-ordering.test.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/application/imageData.ts
- frontend/src/features/canvas/application/useUpstreamGraph.ts
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/domain/groupSelectionDelete.ts
- frontend/src/features/canvas/nodes/ScriptNode.tsx
- frontend/src/features/canvas/nodes/referenceOrdering.ts
- frontend/src/features/canvas/ui/CanvasBookmarkContextMenu.tsx
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/features/canvas/ui/CanvasShortcutsPanel.tsx
- frontend/src/features/canvas/ui/CanvasZoomControl.tsx
- frontend/src/features/canvas/ui/NodeActionToolbar.tsx
- frontend/src/features/canvas/ui/NodeSideActionRail.tsx
- frontend/src/features/canvas/ui/NodeSpawnPlusOverlay.tsx
- frontend/src/features/canvas/ui/ZoomScaledToolbar.tsx
- frontend/src/lib/platform.ts
- src/novelvideo/freezone/text_node.py

</details>



The DramaClaw Freezone canvas is a non-linear creative workbench built upon **ReactFlow** (`@xyflow/react`). It serves as an infinite orchestration layer where users can ingest assets, generate content, and establish spatial relationships between production entities.

## 1. Core Canvas Architecture

The canvas engine integrates ReactFlow with a custom **Zustand** store (`useCanvasStore`) to manage node states, edge relationships, and viewport transformations.

### System Mapping: Interaction to Code
The following diagram bridges user-facing canvas interactions with their underlying technical implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Drag & Drop Asset'"]
        B["'Multi-Selection'"]
        C["'Snap to Align'"]
        D["'Alt-Drag Duplicate'"]
        E["'Viewport Bookmark'"]
    end

    subgraph "Code Entity Space (frontend/)"
        A1["spawnAssetNode()"]
        A2["CANVAS_ASSET_DRAG_MIME"]
        B1["SelectionMode.Pointer"]
        B2["collectBatchDeletableIds()"]
        C1["computeSnapAlignFromIndex()"]
        C2["useSnapAlignStore"]
        D1["migratePastedNodeAssets()"]
        E1["captureCurrentViewport()"]
        E2["jumpToBookmark()"]
    end

    A -.-> A1
    A -.-> A2
    B -.-> B1
    B -.-> B2
    C -.-> C1
    C -.-> C2
    D -.-> D1
    E -.-> E1
    E -.-> E2

    style A1 fill:none,stroke-dasharray: 5 5
    style B2 fill:none,stroke-dasharray: 5 5
    style C1 fill:none,stroke-dasharray: 5 5
```
**Sources:** [frontend/src/features/canvas/Canvas.tsx:41-127](), [frontend/src/features/canvas/domain/assetDrag.ts:13-65](), [frontend/src/features/canvas/domain/groupSelectionDelete.ts:18-21](), [frontend/src/features/canvas/application/bookmarkActions.ts:67-68]().

## 2. Node and Edge Lifecycle

The canvas supports a variety of specialized node types defined in `CANVAS_NODE_TYPES`.

### Data Flow: Node Ingestion and Connection
When a node is created or connected, the engine ensures data integrity through specific domain logic:

1.  **Ingestion**: Assets (Images, Videos, Models) are dropped onto the canvas. `spawnAssetNode` [frontend/src/features/canvas/domain/assetDrag.ts:65-69]() serializes the payload into a `CanvasNode`.
2.  **Connection**: Edges represent data flow. The `CONNECTION_SNAP_RADIUS` is set to 160px [frontend/src/features/canvas/Canvas.tsx:140]() to allow easy snapping to handles.
3.  **Ordering**: Upstream references are ordered by connection time unless manually reordered in the UI. `sortUpstreamByReferenceOrder` [frontend/src/features/canvas/nodes/referenceOrdering.ts:51-54]() ensures that `@Image1` in a prompt consistently maps to the correct upstream node.

### Node Interaction Components
| Component | Responsibility |
| :--- | :--- |
| `NodeHeader` | Handles node naming and status indicators [frontend/src/features/canvas/nodes/ScriptNode.tsx:43-45](). |
| `NodeResizeHandle` | Manages node dimensions via `useUpdateNodeInternals` [frontend/src/features/canvas/nodes/ScriptNode.tsx:8-46](). |
| `NodeSpawnPlusOverlay` | Provides a "plus" button for quick downstream node creation with "magnet" hover effects [frontend/src/features/canvas/ui/NodeSpawnPlusOverlay.tsx:43-47](). |
| `ZoomScaledToolbar` | Scales toolbars relative to the viewport zoom using CSS variables (`--st-canvas-zoom`) [frontend/src/features/canvas/ui/ZoomScaledToolbar.tsx:43-59](). |

**Sources:** [frontend/src/features/canvas/Canvas.tsx:132-150](), [frontend/src/features/canvas/domain/assetDrag.ts:65-119](), [frontend/src/features/canvas/nodes/referenceOrdering.ts:51-69](), [frontend/src/features/canvas/ui/NodeSpawnPlusOverlay.tsx:43-52]().

## 3. Advanced Interaction Models

### 3.1. Asset Ingestion (Drag-and-Drop)
The canvas uses a custom MIME type `application/x-freezone-asset` [frontend/src/features/canvas/domain/assetDrag.ts:13]() to prevent collisions with system file drops. 
*   **Payload**: `CanvasAssetDragPayload` contains the URL, label, and source metadata [frontend/src/features/canvas/domain/assetDrag.ts:21-56]().
*   **Restoration**: The `restoreAsGeneratedImage` flag allows the engine to rebuild a generative node (with its history and prompt) rather than a simple static upload node [frontend/src/features/canvas/domain/assetDrag.ts:166-187]().

### 3.2. Spatial Orchestration and Selection
*   **Marquee Selection**: Left-drag on the empty pane initiates a marquee selection [frontend/src/features/canvas/Canvas.tsx:149]().
*   **Group Deletion**: When deleting a selection, `collectBatchDeletableIds` [frontend/src/features/canvas/domain/groupSelectionDelete.ts:18-21]() detects if a group's children are all selected and includes the parent group in the deletion set to avoid leaving empty "ghost" frames.
*   **Snap-Align Guides**: The `SnapAlignGuides` component uses a spatial index (`SnapAlignIndex`) to calculate alignment lines when nodes are dragged near each other [frontend/src/features/canvas/Canvas.tsx:121-127]().

### 3.3. Viewport Management
Users can save and recall specific canvas views using bookmarks:
*   **Capture**: `captureCurrentViewport` saves the current `{x, y, zoom}` [frontend/src/features/canvas/Canvas.tsx:67]().
*   **Recall**: Triggered via digit keys (0-9) mapped via `digitToBookmarkIndex` [frontend/src/features/canvas/Canvas.tsx:68]().

**Sources:** [frontend/src/features/canvas/Canvas.tsx:149-150](), [frontend/src/features/canvas/domain/assetDrag.ts:13-34](), [frontend/src/features/canvas/domain/groupSelectionDelete.ts:18-67](), [frontend/src/features/canvas/application/bookmarkActions.ts:67-68]().

## 4. Interaction Logic Flow

The following diagram illustrates the event flow when a user interacts with the canvas to generate content.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Canvas.tsx
    participant S as ScriptNode.tsx
    participant B as Backend (API)

    U->>C: Clicks "Generate" on Node
    C->>S: trigger action (e.g., fromScript)
    S->>B: submitFreezoneStoryScript(payload)
    B-->>S: task_id
    S->>S: awaitTaskCompletion(task_id)
    Note over S: Polling/SSE for progress
    B-->>S: FreezoneStoryScriptResult
    S->>S: Update local node data (rows)
    S->>C: useUpdateNodeInternals()
```

**Sources:** [frontend/src/features/canvas/nodes/ScriptNode.tsx:63-69](), [frontend/src/features/canvas/nodes/ScriptNode.tsx:126-148](), [frontend/src/features/canvas/Canvas.tsx:83-85]().

## 5. Technical Constants and Constraints

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `CONNECTION_SNAP_RADIUS` | 160px | Radius for handle snapping [frontend/src/features/canvas/Canvas.tsx:140](). |
| `MANUAL_DROP_PROXIMITY_PX` | 56px | Distance to trigger drop highlight [frontend/src/features/canvas/Canvas.tsx:143](). |
| `PLUS_MAGNET_RADIUS_PX` | 48px | Interaction radius for the "plus" button [frontend/src/features/canvas/ui/NodeSpawnPlusOverlay.tsx:43](). |
| `ORIGINAL_IMAGE_ZOOM_THRESHOLD` | 1.45 | Zoom level where full-res images replace previews [frontend/src/features/canvas/application/imageData.ts:139](). |

**Sources:** [frontend/src/features/canvas/Canvas.tsx:140-143](), [frontend/src/features/canvas/ui/NodeSpawnPlusOverlay.tsx:43](), [frontend/src/features/canvas/application/imageData.ts:139-143]().

---

# Page: Canvas Node Types

# Canvas Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- frontend/package.json
- frontend/pnpm-lock.yaml
- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/application/imageData.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/application/videoFileTypes.test.ts
- frontend/src/features/canvas/application/videoFileTypes.ts
- frontend/src/features/canvas/application/videoTranscode.ts
- frontend/src/features/canvas/application/videoTranscodeFfmpeg.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/domain/lastVideoModel.ts
- frontend/src/features/canvas/domain/nodeRegistry.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/nodes/ScriptNode.tsx
- frontend/src/features/canvas/nodes/UploadNode.tsx
- frontend/src/features/canvas/nodes/VideoNode.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/features/canvas/ui/ProviderModelPicker.tsx
- frontend/src/index.css
- frontend/vite.config.ts
- sbom.spdx.json
- src/novelvideo/freezone/text_node.py

</details>



This page provides a technical reference for the primary node types available in the Freezone (Infinite Canvas). These nodes are implemented as custom React components integrated into the `ReactFlow` ecosystem, handling specialized AI generation, media playback, and data orchestration.

## Core Node Architecture

All canvas nodes inherit from a standard data structure defined in `CanvasNodeData`, managed by the `useCanvasStore` Zustand store. Nodes communicate via the `canvasEventBus` and resolve upstream data through the `useUpstreamNodes` hook.

### Visual and Functional Categories
Nodes are classified into functional categories used for filtering, auto-layout, and batch operations:
*   **Generative Nodes:** `ImageGenNode`, `VideoNode`, `ImageEditNode`.
*   **Utility Nodes:** `UploadNode`, `ScriptNode`, `Pano360ViewerNode`.
*   **Pipeline Context:** `BeatContext` (Mainline integration).

**Sources:** [frontend/src/features/canvas/domain/canvasNodes.ts:48-62](), [frontend/src/features/canvas/application/canvasServices.ts:78-78](), [frontend/src/features/canvas/application/useUpstreamGraph.ts:83-83]()

---

## 1. ImageGenNode (Text-to-Image)

The `ImageGenNode` is the primary entry point for text-to-image generation. It features an "Album System" that allows users to iterate through generation history while maintaining a single node on the canvas.

### Key Features
*   **Prompt Mention System:** Uses `PromptMentionEditor` to allow users to "@" reference characters or other nodes, which are then resolved into the final prompt string.
*   **Model Selection:** Integrated with `ProviderModelPicker`, fetching available models from `/freezone/image/models`.
*   **Album/History:** The node maintains a `generationHistory` via `useNodeGenerationHistory`, allowing "Commit" actions to promote a candidate to the active display slot.

### Data Flow: Image Generation
1.  **Input:** User enters prompt and selects aspect ratio (snapped via `snapToAllowedAspectRatio`).
2.  **Submission:** Calls `submitFreezoneGen` with prompt, model, and aspect ratio.
3.  **Polling:** The node uses `useNodeGenerationTaskState` to track the background task via SSE or polling.
4.  **Completion:** On success, `buildImageGenerationSuccessPatch` updates the node's `imageUrl` and `committed_at` timestamp.

**Sources:** [frontend/src/features/canvas/nodes/ImageGenNode.tsx:177-210](), [frontend/src/features/canvas/application/imageData.ts:64-73](), [frontend/src/features/canvas/application/generationTaskArbitration.ts:124-127]()

---

## 2. ImageEditNode (Image-to-Image)

The `ImageEditNode` specializes in reference-based generation. It is used for tasks like character consistent generation or style transfer.

### Reference Roles
Nodes connected to the input handles of an `ImageEditNode` can be assigned specific roles:
*   **Character Reference:** Provides identity features.
*   **Style Reference:** Provides aesthetic/color guidance.
*   **Canny/Depth:** Provides structural constraints.

**Sources:** [frontend/src/features/canvas/nodes/ImageEditNode.tsx:50-52](), [frontend/src/features/canvas/edges/DisconnectableEdge.tsx:206-211]()

---

## 3. VideoNode (Multi-mode Video Gen)

The `VideoNode` is the most complex node type, supporting multiple generation modes (Text-to-Video, Image-to-Video, and Video-to-Video).

### Implementation Details
*   **Component:** Defined as `VideoNode` in `frontend/src/features/canvas/nodes/VideoNode.tsx`.
*   **Video Deck:** Implements a custom video player with `VideoClipPanel` for managing the versioning pool.
*   **Mode Resolution:** Automatically switches between `submitFreezoneVideoGen` (T2V) and `submitFreezoneVideoI2v` (I2V) based on whether upstream image nodes are connected.

### Video Node Logic Flow
The diagram below maps the UI interactions to backend API calls.

**Natural Language to Code Entity: Video Generation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate from Text'"]
        B["'Generate from Image'"]
        C["'Optimize Scene'"]
    end

    subgraph "Code Entity Space (frontend/src/api/ops.ts)"
        A --> F1["submitFreezoneVideoGen()"]
        B --> F2["submitFreezoneVideoI2v()"]
        C --> F3["Seedance2SceneOptimize"]
    end

    subgraph "Node State (VideoNode.tsx)"
        F1 --> S1["VideoNodeData.videoUrl"]
        F2 --> S1
        F3 --> S2["VideoNodeData.sceneOptimize"]
    end
```
**Sources:** [frontend/src/features/canvas/nodes/VideoNode.tsx:172-182](), [frontend/src/features/canvas/domain/canvasNodes.ts:57-61]()

---

## 4. Pano360ViewerNode & 3D Integration

This node provides an interactive 360-degree panorama viewer using the `@photo-sphere-viewer/core` library. It bridges the 3D Director World with the 2D canvas.

### Technical Implementation
*   **Upstream Resolution:** It looks for `.sog` (Gaussian Splatting) or pano images from upstream nodes using `upstreamPanoUrl`.
*   **Capture System:** Users can "Capture" the current view. The function `cropDataUrlTo16x9` ensures captured frames are standard widescreen before being committed as new image nodes.
*   **Grid Capture:** Supports `GRID_2X2_FRAMES` and `GRID_4X3_FRAMES` to automatically generate multiple angles of a 3D scene for storyboarding.

**Sources:** [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:76-95](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:148-177](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:119-145]()

---

## 5. ScriptNode & Text Processing

The `ScriptNode` handles the transformation of prose into structured production data.

### LLM Integration
It leverages `pydantic_ai` agents defined in the backend to perform two primary tasks:
1.  **Translation:** Uses `FREEZONE_TRANSLATION_SYSTEM_PROMPT` to translate prompts between Chinese and English while preserving technical tokens like aspect ratios or character IDs.
2.  **Script Generation:** Uses `FREEZONE_STORY_SCRIPT_SYSTEM_PROMPT` to convert a raw story excerpt into a structured table with `shot_prompt` and `video_motion_prompt` fields.

**Sources:** [src/novelvideo/freezone/text_node.py:34-59](), [src/novelvideo/freezone/text_node.py:61-126]()

---

## 6. UploadNode & Asset Persistence

The `UploadNode` serves as the entry point for local files.
*   **Image Handling:** Validates and uploads images via `uploadFreezoneImage`.
*   **Video Handling:** Uses `ensureWebSafeVideo` to transcode incompatible formats (like certain HEVC variants) into browser-compatible H.264/AAC using an offscreen canvas or FFmpeg-wasm.

**Sources:** [frontend/src/features/canvas/nodes/UploadNode.tsx:54-54](), [frontend/src/features/canvas/application/videoTranscode.ts:69-69]()

---

## Node Data Relationship Diagram

This diagram associates the internal data structures with the functional nodes.

**System Names to Code Entities: Node Data**
```mermaid
graph LR
    subgraph "Domain Objects (canvasNodes.ts)"
        ID["ImageGenNodeData"]
        VD["VideoNodeData"]
        PD["Pano360ViewerNodeData"]
    end

    subgraph "React Components"
        ID --- NC1["ImageGenNode.tsx"]
        VD --- NC2["VideoNode.tsx"]
        PD --- NC3["Pano360ViewerNode.tsx"]
    end

    subgraph "Asset Management (canvasAssets.ts)"
        NC1 --> A1["extractCanvasAssets()"]
        NC2 --> A1
        NC3 --> A1
        A1 --> B["CanvasAssetBuckets"]
    end
```
**Sources:** [frontend/src/features/canvas/domain/canvasNodes.ts:31-62](), [frontend/src/features/canvas/domain/canvasAssets.ts:94-117]()

---

## Summary Table: Node Capabilities

| Node Type | Primary API Hook | Input Handles | Output Handles | Key Utility |
| :--- | :--- | :--- | :--- | :--- |
| **ImageGen** | `submitFreezoneGen` | Text/Ref | Image | Album System |
| **Video** | `submitFreezoneVideoGen` | Image/Text | Video | Motion Prompts |
| **ImageEdit** | `submitFreezoneI2i` | Image/Ref | Image | Reference Roles |
| **Pano360** | N/A (Viewer) | Image/SOG | Image | 3D-to-2D Capture |
| **Script** | `submitFreezoneTextTranslate` | Text | Text | Prompt Translation |

**Sources:** [frontend/src/api/ops.ts:167-182](), [frontend/src/features/canvas/domain/canvasNodes.ts:28-62]()

---

# Page: Freezone Backend: Skills, Jobs, and Task Runners

# Freezone Backend: Skills, Jobs, and Task Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/__tests__/features/canvas/use-canvas-generation-history.test.ts
- frontend/src/api/ops.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/hooks/useCanvasGenerationHistory.ts
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- license-inventory.csv
- src/novelvideo/api/routes/freezone.py
- src/novelvideo/freezone/history.py
- src/novelvideo/task_backend/runners/freezone.py
- tests/test_api_model_credit_cost.py
- tests/test_freezone_canvas_generation_history.py
- tests/test_freezone_image_backend.py
- tests/test_freezone_text_backend.py

</details>



The Freezone backend provides a non-linear, node-based execution environment for generative AI tasks. Unlike the mainline production pipeline which follows a rigid sequential flow, the Freezone backend is designed for high-concurrency, idempotent execution across diverse media types (image, video, audio, and text) using a "Skill" architecture.

## 1. Skill Registry and Execution Model

The core of the Freezone backend is the **Skill Registry**. A "Skill" is a discrete capability (e.g., "Image Gen", "Video Upscale") that defines its input requirements, output schema, and the underlying task runner it invokes.

### Skill Definition and Resolution
Each skill is defined using the `SkillDefinition` class [src/novelvideo/api/routes/freezone.py:192](). When a frontend node triggers an action, the backend resolves the provided context (links to other nodes, canvas state) into a `ResolvedSkillInput` [src/novelvideo/api/routes/freezone.py:191]().

| Entity | Role |
| :--- | :--- |
| `SkillDefinition` | Defines metadata, `input_spec`, and the `run` implementation. |
| `ResolvedSkillInput` | The final set of parameters (prompts, URLs, model IDs) after graph resolution. |
| `SkillRunRequest` | The incoming REST payload containing node ID and raw parameters. |
| `SkillRunResult` | The outcome of a skill execution, including generated asset URLs. |

### Diagram: Skill Resolution Pipeline
This diagram illustrates how Natural Language Space (User Prompt) and Canvas Space (Node Connections) are transformed into Code Entities.

```mermaid
graph TD
    subgraph "Natural Language & Canvas Space"
        UserPrompt["'A cat in a hat' [ref:1=pose]"]
        NodeLinks["Upstream Image Node (ID: node_123)"]
    end

    subgraph "Code Entity Space (Backend)"
        Route["POST /freezone/gen (api/routes/freezone.py)"]
        Registry["SkillRegistry (freezone/skill_registry.py)"]
        Resolver["ResolvedSkillInput (api/routes/freezone.py)"]
        Runner["TaskRunner (task_backend/runners/freezone.py)"]
        
        Route --> Registry
        UserPrompt --> Resolver
        NodeLinks --> Resolver
        Registry --> Resolver
        Resolver --> Runner
    end
```
**Sources:** [src/novelvideo/api/routes/freezone.py:190-201](), [src/novelvideo/freezone/skill_registry.py:34-41]().

## 2. Job Lifecycle and Idempotency

Freezone jobs are asynchronous. When a job is submitted, the backend returns a `job_id` and a `task_key`.

1.  **Submission**: The API receives a request (e.g., `FreezoneGenRequest`) [src/novelvideo/api/routes/freezone.py:45]().
2.  **Job ID Generation**: A unique ID is generated via `_new_job_id` [src/novelvideo/api/routes/freezone.py:170]().
3.  **Task Enqueueing**: The task is dispatched to the runner backend (In-process for CE, Celery for EE) [src/novelvideo/task_backend/runners/freezone.py:119]().
4.  **Result Persistence**: Results are stored in the project's `outputs/freezone/` directory [src/novelvideo/freezone/paths.py:111]().

### Idempotency and History
Every generation attempt is logged to the **Canvas Event Log**. The function `append_generation_history` [src/novelvideo/freezone/history.py:96]() ensures that even if a node is deleted, its generated assets remain discoverable in the "History" panel of the UI.

**Sources:** [src/novelvideo/api/routes/freezone.py:96-101](), [src/novelvideo/task_backend/runners/freezone.py:54-68]().

## 3. Task Runner Implementations

Task runners are responsible for communicating with AI providers (OpenAI, Huimeng, etc.) and processing the resulting media.

### Image & Video Runners
The image runner (`_run_freezone_gen_async`) [src/novelvideo/task_backend/runners/freezone.py:119]() handles text-to-image and image-to-image (Edit) logic. It uses `await_with_cancel_watch` to support real-time task cancellation [src/novelvideo/task_backend/runners/freezone.py:129]().

### Audio & Text Runners
*   **Audio**: Supports TTS (Speech) and music generation. Functions like `generate_freezone_audio_speech` [src/novelvideo/api/routes/freezone.py:87]() handle the orchestration of voice models.
*   **Text**: Used for translating prompts or generating story scripts via `generate_freezone_story_script` [src/novelvideo/api/routes/freezone.py:214]().

### Diagram: Task Runner Data Flow
```mermaid
sequenceDiagram
    participant API as api/routes/freezone.py
    participant Runner as task_backend/runners/freezone.py
    participant Jobs as freezone/jobs.py
    participant Storage as Project Storage (SQLite/FS)

    API->>Runner: enqueue_project_task(payload)
    Runner->>Jobs: run_freezone_gen(prompt, model)
    Jobs->>Jobs: Call AI Provider (NewAPI)
    Jobs-->>Runner: output_path (PNG/MP4)
    Runner->>Storage: append_generation_history()
    Runner->>API: Job Succeeded (SSE Update)
```
**Sources:** [src/novelvideo/task_backend/runners/freezone.py:119-166](), [src/novelvideo/api/routes/freezone.py:124-189]().

## 4. The Commit Pipeline (Freezone to Mainline)

A critical feature of Freezone is the ability to "Commit" a candidate asset (a "sketch" or "render") back into a canonical slot in the mainline production pipeline.

### Slot Impact and Synchronization
When a user clicks "Commit", the backend executes the following:
1.  **Target Resolution**: Determines the target slot (e.g., `IdentityTarget` or `PushTarget`) [src/novelvideo/api/routes/freezone.py:203-204]().
2.  **Impact Calculation**: `compute_slot_impact` [src/novelvideo/api/routes/freezone.py:206]() identifies which downstream assets (e.g., videos) become "stale" once this asset is updated.
3.  **Canonical Write**: The file is moved to the slot path, and `sync_slot_after_write` [src/novelvideo/api/routes/freezone.py:210]() updates the database.

**Sources:** [src/novelvideo/api/routes/freezone.py:202-212](), [src/novelvideo/freezone/slots.py]().

## 5. Summary of Key Files

| File Path | Description |
| :--- | :--- |
| `src/novelvideo/api/routes/freezone.py` | Primary REST entry points and schema definitions for the canvas. |
| `src/novelvideo/freezone/skill_registry.py` | Registry of all AI capabilities available to nodes. |
| `src/novelvideo/task_backend/runners/freezone.py` | Celery/In-process runners for executing AI jobs. |
| `src/novelvideo/freezone/history.py` | Logic for recording generation history and metadata. |
| `src/novelvideo/freezone/slots.py` | Logic for promoting Freezone candidates to mainline slots. |

**Sources:** [src/novelvideo/api/routes/freezone.py:1-216](), [src/novelvideo/task_backend/runners/freezone.py:1-223]().

---

# Page: Auto-Layout and Spatial Orchestration

# Auto-Layout and Spatial Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/application/imageData.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/nodes/ScriptNode.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/index.css
- src/novelvideo/freezone/text_node.py

</details>



This page describes the spatial management systems within the DramaClaw Freezone canvas. It covers the **Sugiyama-based auto-layout algorithm** for graph organization, shelf-packing for disconnected components, and the batch orchestration tools provided by the `MultiSelectionToolbar`.

## 1. Auto-Layout Algorithm (Sugiyama)

DramaClaw implements a custom auto-layout engine in `computeAutoLayout` [frontend/src/features/canvas/application/autoLayout.ts:178-212]() to organize nodes based on their logical connections. The implementation follows the Sugiyama framework, adapted for a real-time React canvas.

### Data Flow and Layering
The algorithm processes the graph in four distinct stages:

1.  **Component Identification**: The canvas is treated as a collection of weakly connected components. These are identified using a stack-based Depth-First Search (DFS) [frontend/src/features/canvas/application/autoLayout.ts:34-82]().
2.  **Longest-Path Layering**: For each component, nodes are assigned to "levels" (columns). The level is determined by the longest path from a root node (a node with no incoming edges) [frontend/src/features/canvas/application/autoLayout.ts:84-122](). To prevent infinite loops caused by user-created cycles, the algorithm enforces a `maxLevel` equal to the total node count [frontend/src/features/canvas/application/autoLayout.ts:97-108]().
3.  **Barycenter Smoothing**: Within each level, nodes are ordered to minimize edge crossings. The system uses a "barycenter" approach, where a node's vertical position is influenced by the average (mean) or median position of its connected neighbors in adjacent columns [frontend/src/features/canvas/application/autoLayout.ts:245-260]().
4.  **Coordinate Assignment & Compaction**: Final coordinates are calculated with specific gaps (`COLUMN_GAP` = 80, `ROW_GAP` = 48) [frontend/src/features/canvas/application/autoLayout.ts:6-7](). A post-processing step, `compactVerticalBands`, removes excessive vertical whitespace (gaps > 120px) to keep the layout dense [frontend/src/features/canvas/application/autoLayout.ts:189-212]().

### Diagram: Layout Logic Flow
This diagram maps the natural language steps to the internal functions in `autoLayout.ts`.

```mermaid
graph TD
    subgraph "Logic: computeAutoLayout"
        A["Input: Nodes & Edges"] --> B["computeComponents()"]
        B --> C["For each Component"]
        C --> D["computeLevels()"]
        D --> E["Initial Y by Barycenter"]
        E --> F["resolveColumnCenters()"]
        F --> G["compactVerticalBands()"]
        G --> H["Shelf Packing"]
        H --> I["Output: Map[id, {x, y}]"]
    end

    style B stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [frontend/src/features/canvas/application/autoLayout.ts:1-212]()

## 2. Spatial Orchestration & Shelf Packing

When multiple disconnected components exist (e.g., several independent script-to-video chains), DramaClaw uses a **Shelf Packing** strategy to arrange these components into a readable grid.

### Packing Strategy
The algorithm aims for a target aspect ratio of 16:9 (`TARGET_PAGE_ASPECT = 1.6`) [frontend/src/features/canvas/application/autoLayout.ts:19]().
*   It calculates the total area of all components.
*   It estimates a "strip width" based on the square root of the total area adjusted by the aspect ratio.
*   Components are placed on a "shelf" (row). If a component exceeds the current strip width, a new shelf is started below [frontend/src/features/canvas/application/autoLayout.ts:285-305]().

### Multi-Selection Toolbar Actions
The `MultiSelectionToolbar` provides manual overrides for spatial orchestration:
*   **Horizontal/Vertical Arrange**: Distributes nodes linearly while maintaining a stable reading order (top-to-bottom, then left-to-right) [frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx:150-176]().
*   **Graph Arrange**: Triggers `computeAutoLayout` specifically for the selected subset of nodes and their internal edges [frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx:177-196]().

**Sources:** [frontend/src/features/canvas/application/autoLayout.ts:265-310](), [frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx:143-200]()

## 3. Node-Edge Interaction & Visual State

The orchestration system is not just static; it responds to the state of the production pipeline.

### Edge Routing Modes
DramaClaw supports three routing modes defined in `DisconnectableEdge`:
1.  **Spline**: Standard Bezier curves [frontend/src/features/canvas/edges/DisconnectableEdge.tsx:139-153]().
2.  **Orthogonal**: Right-angled lines.
3.  **Smart Orthogonal**: Uses `buildOrthogonalRoute` to calculate paths that avoid overlapping other nodes (obstacle avoidance) [frontend/src/features/canvas/edges/DisconnectableEdge.tsx:155-171]().

### Diagram: System Entities to Code Implementation
Mapping production concepts to specific React components and domain logic.

```mermaid
graph LR
    subgraph "Canvas UI Space"
        Toolbar["MultiSelectionToolbar"]
        Edge["DisconnectableEdge"]
        PanoNode["Pano360ViewerNode"]
    end

    subgraph "Logic Space"
        Layout["computeAutoLayout"]
        Route["buildOrthogonalRoute"]
        Aspect["snapToAllowedAspectRatio"]
    end

    Toolbar -- "calls" --> Layout
    Edge -- "uses" --> Route
    PanoNode -- "validates" --> Aspect

    classDef code font-family:monospace;
    class Toolbar,Edge,PanoNode,Layout,Route,Aspect code;
```
**Sources:** [frontend/src/features/canvas/edges/DisconnectableEdge.tsx:76-84](), [frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx:28-29](), [frontend/src/features/canvas/application/imageData.ts:64-73]()

## 4. Special Node Orchestration

Certain nodes require specific spatial logic due to their complexity:

### ScriptNode & Spawn Logic
The `ScriptNode` can "spawn" child nodes (ImageGen, Video, Upload) based on the rows in its generated storyboard table. When spawning, it uses pre-calculated offsets (`SPAWN_GAP_X` = 40, `SPAWN_GAP_Y` = 24) to place child nodes to the left of the script table, ensuring they do not overlap [frontend/src/features/canvas/nodes/ScriptNode.tsx:111-121]().

### Pano360 Capture Grid
The `Pano360ViewerNode` orchestrates a 3D-to-2D spatial conversion. It can perform batch captures of a panorama into a grid of 2D image nodes:
*   **2x2 Grid**: Captures four horizontal directions (Front, Right, Back, Left) [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:120-125]().
*   **4x3 Grid**: Captures four directions at three pitch levels (Up, Level, Down), totaling 12 nodes [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:127-145]().

**Sources:** [frontend/src/features/canvas/nodes/ScriptNode.tsx:111-121](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:117-145]()

---

# Page: Task Backend and Async Execution

# Task Backend and Async Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/task-center/provider.tsx
- frontend/src/task-center/types.ts
- src/novelvideo/task_backend/run_core.py

</details>



DramaClaw utilizes an asynchronous task system to handle long-running AI operations such as script generation, image rendering, and video composition. The system supports multiple execution environments, ranging from a local in-process runner in the Community Edition (CE) to a distributed Celery-based architecture in the Enterprise Edition (EE).

## High-Level Task Lifecycle

When a user triggers an AI operation (e.g., clicking "Generate Sketch"), the system creates a task record in the database and schedules it for execution. The frontend monitors these tasks via Server-Sent Events (SSE) and updates the UI in real-time.

```mermaid
graph TD
    subgraph "Frontend Space"
        [UI_Action] --> |"POST /api/v1/projects/{id}/tasks"| [API_Endpoint]
        [TaskCenterProvider] --> |"SSE Subscribe"| [Stream_Client]
    end

    subgraph "Backend Space (run_core.py)"
        [API_Endpoint] --> [Task_Registry]
        [Task_Registry] --> [Runner_Execution]
        [Runner_Execution] --> |"Update Progress/Logs"| [Task_State]
        [Task_State] --> |"Broadcast"| [SSE_Stream]
    end

    [SSE_Stream] -.-> |"Event: task_updated"| [Stream_Client]
    [Stream_Client] --> |"Dispatch"| [EventBus]
    [EventBus] --> |"Invalidate Cache"| [React_Query]
```

**Sources:**
- [src/novelvideo/task_backend/run_core.py:1-61]() (Task resource mapping)
- [frontend/src/task-center/provider.tsx:174-204]() (Frontend provider and event handling)
- [frontend/src/task-center/types.ts:3-37]() (Task state definitions)

---

## 5.1 Task Backend Architecture
The backend architecture is centered around a **Runner Registry** pattern. Every long-running operation is registered as a "task type" (e.g., `script_writer`, `sketch_generation`) associated with a specific runner function.

### Key Components
*   **Execution Modes**: The system detects the environment via `ST_EDITION`. In CE, tasks run in-process using `asyncio`. In EE, they are dispatched to Celery workers.
*   **Cancellation Watch**: The backend continuously monitors for cancellation requests. If a user cancels a task in the UI, the backend raises a `TaskCancelled` exception to halt execution safely [[src/novelvideo/task_backend/run_core.py:17-17]()] .
*   **Billing & Credits**: Before execution, the system reserves credits via the `usage_meter`. Upon success, reservations are confirmed; on failure or cancellation, they are refunded [[src/novelvideo/task_backend/run_core.py:216-224]()] .

For internal implementation details, including the envelope/payload contract and concurrency limits, see [Task Backend Architecture](#5.1).

**Sources:**
- [src/novelvideo/task_backend/run_core.py:183-202]() (Metrics and billing context)
- [src/novelvideo/task_backend/registry.py:18-18]() (Task runner registry)

---

## 5.2 Task Center UI and SSE Streaming
The **Task Center** is the primary interface for monitoring background activity. It is accessible via the global keyboard shortcut `⌘J` [[frontend/src/task-center/provider.tsx:194-204]()] .

### Features
*   **SSE Streaming**: The `StreamClient` maintains a persistent connection to `/api/v1/tasks/events`, receiving real-time updates for all tasks in the current project.
*   **Automatic Cache Invalidation**: When a task moves to a `completed` status, the `TaskCenterProvider` automatically invalidates relevant React Query keys (e.g., `beats`, `characters`, `scripts`) to ensure the UI reflects the new data [[frontend/src/task-center/provider.tsx:47-158]()] .
*   **Task Detail & Logs**: Users can inspect specific tasks to view real-time logs, error messages, and technical metadata like `provider_task_id` or `celery_task_id` [[frontend/src/components/task-center/task-detail.tsx:161-170]()] .

For details on the frontend implementation and state management, see [Task Center UI and SSE Streaming](#5.2).

**Sources:**
- [frontend/src/task-center/provider.tsx:15-16]() (Stream client and store usage)
- [frontend/src/components/task-center/task-detail.tsx:136-185]() (Task detail view logic)
- [frontend/src/task-center/types.ts:41-45]() (Event types)

---

## Task Registry Reference (Partial)

The following table maps common task types to their resource categories used for billing and execution prioritization.

| Task Type | Resource Kind | Code Entity Reference |
| :--- | :--- | :--- |
| `script_writer` | `script` | `TASK_TYPES.SCRIPT_WRITER` |
| `sketch_generation` | `sketch` | `_PROJECT_TASK_RESOURCE_KINDS` |
| `audio_generation` | `tts` | `indextts2_audio_generation` |
| `single_video` | `video` | `freezone_video_gen` |

**Sources:**
- [src/novelvideo/task_backend/run_core.py:24-61]()
- [frontend/src/task-center/provider.tsx:55-56]()

---

# Page: Task Backend Architecture

# Task Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check_env_config.py
- src/novelvideo/ports/local/usage.py
- src/novelvideo/ports/usage.py
- src/novelvideo/task_backend/run_core.py
- tests/contract/test_l014_inline_task_backend_concurrency.py
- tests/contract/test_m03_task_completion.py
- tests/test_task_backend_celery_metadata.py

</details>



DramaClaw utilizes a robust, asynchronous task backend designed to handle long-running AI operations such as script generation, image rendering, and video composition. The architecture supports both local, in-process execution for the Community Edition (CE) and distributed execution via Celery for Enterprise environments.

## System Overview and Data Flow

The task system follows a registry-based pattern where task definitions are decoupled from their execution environment. The core flow involves enqueuing a task through a `TaskBackend` port, which then manages the lifecycle from `queued` to `running`, and finally to `success`, `failed`, or `cancelled`.

### Natural Language to Code Entity Mapping: Execution Flow

The following diagram maps the logical concepts of task execution to specific classes and functions within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User triggers 'Generate Sketch'"]
        LongRunning["Long-running AI Job"]
        CancelAction["User cancels task"]
    end

    subgraph "Code Entity Space"
        UI["TaskCenter UI"]
        API["FastAPI Route (e.g., tasks.py)"]
        BackendPort["InlineTaskBackend / CeleryTaskBackend"]
        Registry["Task Runner Registry"]
        Runner["Runner Function (e.g., sketch_generation)"]
        State["TaskStateManager (SQLite)"]
        CancelStore["InMemoryCancellationStore"]
    end

    UserAction --> API
    API --> BackendPort
    BackendPort -- "writes state" --> State
    BackendPort -- "looks up" --> Registry
    Registry -- "executes" --> Runner
    LongRunning -.-> Runner
    CancelAction --> UI
    UI --> API
    API -- "set_cancel_requested" --> CancelStore
    Runner -- "raise_if_envelope_cancel_requested" --> CancelStore
```
Sources: [src/novelvideo/task_backend/run_core.py:1-20](), [src/novelvideo/task_backend/registry.py:1-25](), [tests/contract/test_l014_inline_task_backend_concurrency.py:125-158]()

## Runner Registry Pattern

Tasks are registered in a global registry using `register_project_task_runner`. This allows the backend to invoke specific logic based on a `task_type` string without hardcoding dependencies into the execution engine.

- **Envelope/Payload Contract**: Every runner receives an `envelope` (containing task metadata and cancellation tokens) and a `run_ctx` (containing the `ProjectContext`).
- **Standardized Results**: Runners return a dictionary which is then persisted as the task result.

Sources: [src/novelvideo/task_backend/registry.py:1-30](), [src/novelvideo/task_backend/run_core.py:18-20]()

## Execution Modes

### In-Process (CE Mode)
The `InlineTaskBackend` executes tasks using a `ThreadPoolExecutor`. This is the default for the Community Edition to minimize infrastructure requirements (no Redis/Celery needed).
- **Concurrency Limits**: Managed via "lanes" (e.g., `video`, `world`, `ffmpeg`). Each lane has a configurable concurrency limit to prevent resource exhaustion [tests/contract/test_l014_inline_task_backend_concurrency.py:20-21]().
- **Subprocess Tracking**: Tasks that spawn external processes (like FFmpeg) are tracked. If a task is cancelled, the backend kills the entire process group [tests/contract/test_l014_inline_task_backend_concurrency.py:159-199]().

### Celery Mode (Enterprise)
For distributed environments, DramaClaw switches to a Celery-based backend. This allows tasks to be distributed across multiple worker nodes. Metadata such as `provider_task_id` is propagated through Celery headers to maintain traceability [tests/test_task_backend_celery_metadata.py:13-22]().

## Concurrency and Lanes

To ensure system stability, tasks are categorized into execution lanes.

| Lane | Purpose | Typical Tasks |
| :--- | :--- | :--- |
| `default` | General AI/Text tasks | `script_writer`, `ingest_fast` |
| `video` | Heavy GPU/Video tasks | `single_video`, `freezone_video_gen` |
| `world` | 3D/Gaussian Splatting | `stage_asset`, `freezone_image_to_3gs` |
| `ffmpeg` | Media encoding | `compose_episode` |

Lanes are enforced by the `InlineTaskBackend` using a snapshot mechanism to track active vs. queued tasks [tests/contract/test_l014_inline_task_backend_concurrency.py:94-102]().

## Cancellation and Progress Reporting

DramaClaw implements **Cooperative Cancellation**.
1. **Request**: A cancellation request is stored in the `cancellation_store` port (usually `InMemoryCancellationStore`).
2. **Polling**: Runners must periodically call `raise_if_envelope_cancel_requested(envelope)`.
3. **Cleanup**: If a cancellation is detected, the runner raises `TaskCancelled`, allowing `finally` blocks to clean up resources [tests/contract/test_l014_inline_task_backend_concurrency.py:134-144]().

Progress is reported by updating the `TaskState` via the `TaskStateManager`, which is then broadcast to the frontend via SSE.

Sources: [src/novelvideo/task_backend/cancel.py:17-20](), [tests/contract/test_l014_inline_task_backend_concurrency.py:13-19]()

## Usage Metering and Credit Integration

The task backend is tightly integrated with the `UsageMeter` port to handle billing and credit reservations.

- **Resource Mapping**: Every task type is mapped to a `resource_kind` (e.g., `sketch`, `video`, `tts`) [src/novelvideo/task_backend/run_core.py:24-61]().
- **Credit Reservation**: Before execution, the system can reserve credits.
- **Context Attribution**: The system attributes usage to the `requester_user_id` if available, falling back to the project `owner_id` [tests/test_task_backend_celery_metadata.py:68-82]().
- **Automatic Refunds**: If a task fails or is cancelled, the backend automatically triggers a refund of reserved credits [src/novelvideo/task_backend/run_core.py:216-230]().

### Task Metrics Context Flow

```mermaid
graph LR
    subgraph "run_core.py"
        Start["Task Start"]
        SetCtx["_set_project_task_metrics_context"]
        ClearCtx["_clear_project_task_metrics_context"]
    end

    subgraph "Usage Port"
        Meter["UsageMeter"]
    end

    Start --> SetCtx
    SetCtx -- "set_llm_usage_context" --> Meter
    Meter -- "tracks tokens/calls" --> DB[(Usage DB)]
    ClearCtx -- "cleanup" --> Meter
```
Sources: [src/novelvideo/task_backend/run_core.py:183-206](), [src/novelvideo/ports/usage.py:8-109]()

---

# Page: Task Center UI and SSE Streaming

# Task Center UI and SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/freezone/m06-l2-contract.test.tsx
- frontend/src/__tests__/lib/queries/ingest.test.tsx
- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/hooks/use-task-stream.ts
- frontend/src/task-center/provider.tsx
- frontend/src/task-center/types.ts
- frontend/src/types/task.ts
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py

</details>



The Task Center is the primary interface for monitoring and managing asynchronous AI operations within DramaClaw. It provides real-time updates on task progress, logs, and completion status via Server-Sent Events (SSE) and manages the invalidation of React Query caches to ensure the UI reflects the results of background processing immediately.

## Architecture and Data Flow

The Task Center follows a provider-subscriber pattern where a global `TaskCenterProvider` manages the lifecycle of the SSE connection and broadcasts state updates to the rest of the application.

### SSE Streaming Flow
The frontend establishes a long-running SSE connection to the backend using the `EventSource` API. This connection is authenticated via HttpOnly cookies and is project-scoped [frontend/src/task-center/provider.tsx:183-189]().

Title: Task Center Real-time Update Flow
```mermaid
sequenceDiagram
    participant UI as "TaskCenter UI (React)"
    participant Store as "TaskCenterStore (Zustand)"
    participant Provider as "TaskCenterProvider"
    participant SC as "StreamClient (SSE)"
    participant API as "FastAPI Backend"

    Provider->>SC: createStreamClient(projectId)
    SC->>API: GET /api/v1/projects/{id}/tasks/stream
    API-->>SC: event: task_updated {task_key, status, progress}
    SC->>Provider: onEvent(task)
    Provider->>Store: setTask(task_key, task)
    Provider->>Provider: invalidateCompletedAssetQueries(task)
    Store-->>UI: Re-render with new progress
```
Sources: [frontend/src/task-center/provider.tsx:13-21](), [frontend/src/task-center/stream-client.ts](), [frontend/src/__tests__/features/freezone/m06-l2-contract.test.tsx:145-173]()

## TaskCenterProvider

The `TaskCenterProvider` is the central orchestrator for task state. Its responsibilities include:

1.  **Hydration**: On mount, it fetches the initial list of tasks for the current project using `queryKeys.tasks(projectId)` [frontend/src/task-center/provider.tsx:11-12]().
2.  **SSE Management**: It initializes the `createStreamClient` to listen for `task_updated` and `task_deleted` events [frontend/src/task-center/provider.tsx:13-15]().
3.  **Keyboard Shortcut**: Implements `⌘J` (or `Ctrl+J`) to toggle the Task Center panel visibility [frontend/src/task-center/provider.tsx:194-204]().
4.  **Cache Invalidation**: Automatically triggers React Query invalidations when specific task types reach a `completed` status [frontend/src/task-center/provider.tsx:47-52]().

### Cache Invalidation Logic
The function `invalidateCompletedAssetQueries` maps backend `task_type` identifiers to frontend query keys to ensure the UI stays in sync without manual refreshes.

| Task Type | Invalidated Query Keys |
| :--- | :--- |
| `script_writer`, `literal_script_writer` | `script`, `beats`, `pipelineStatus` |
| `identity_planner` | `characters`, `identities`, `episodes`, `episodeDetail` |
| `character_portrait` | `identities` (if scoped) or `characters` |
| `build_scenes`, `stage_asset` | `scenes` |
| `build_props`, `batch_prop_ref` | `props` |

Sources: [frontend/src/task-center/provider.tsx:47-158](), [frontend/src/lib/query-keys.ts]()

## SSE Streaming Client

The `stream-client.ts` wraps the native `EventSource` to provide a robust streaming interface.

*   **Cookie Authentication**: It uses `withCredentials: true` to ensure the `st-auth` cookie is sent with the SSE request, as standard `EventSource` does not support custom headers [frontend/src/hooks/use-task-stream.ts:119]().
*   **Heartbeat/Health**: Monitors the connection health; if the backend fails to send updates, the client can trigger a reconnect [frontend/src/__tests__/features/freezone/m06-l2-contract.test.tsx:149-151]().
*   **Single-Task Streaming**: For specific high-priority flows (like initial ingest), the `useTaskStream` hook provides a dedicated SSE connection to a single task's stream endpoint [frontend/src/hooks/use-task-stream.ts:39-49]().

Sources: [frontend/src/hooks/use-task-stream.ts:106-168](), [frontend/src/__tests__/features/freezone/m06-l2-contract.test.tsx:184-221]()

## Task Center UI Components

### TaskDetail Component
The `TaskDetail` component provides a deep dive into a specific task's execution.
*   **Logs**: Displays real-time log output from the backend `logs` array [frontend/src/types/task.ts:27]().
*   **Actions**: Allows users to `cancel` a running task or `retry` a failed one by calling the corresponding API endpoints [frontend/src/components/task-center/task-detail.tsx]().
*   **Status Mapping**: Uses `displayLabel` and `isTerminal` derivations to format backend statuses for user display [frontend/src/task-center/derivations.ts:18]().

### Notifications and Toasts
When a task completes or fails, the `TaskCenterProvider` uses `sonner` to dispatch toast notifications.
*   **Freshness Check**: To avoid spamming the user with notifications for old tasks during a reconnection or page reload, it uses `TOAST_FRESHNESS_MS` (2 minutes) to filter out "stale" terminal transitions [frontend/src/task-center/provider.tsx:23-29]().
*   **Error Humanization**: Backend error codes (e.g., `INSUFFICIENT_CREDITS`) are transformed into localized, user-friendly messages via `taskErrorMessage` [frontend/src/task-center/task-errors.ts:19]().

Title: Code Entity Mapping - Frontend to Backend Task Contract
```mermaid
classDiagram
    class TaskStreamEvent {
        +status: TaskStatus
        +progress: number
        +current_task: string
        +result: any
        +error: string
    }
    class TaskState {
        +task_key: string
        +task_type: string
        +episode: number
        +status: string
    }
    class TaskCenterProvider {
        +invalidateCompletedAssetQueries()
        +handleTaskUpdate()
    }
    class FastAPI_TaskRouter {
        +stream_project_tasks()
        +get_task_state()
    }

    TaskCenterProvider --> TaskState : manages
    TaskStreamEvent ..> TaskState : hydrates
    FastAPI_TaskRouter --|> TaskStreamEvent : emits SSE
```
Sources: [frontend/src/types/task.ts:32-40](), [frontend/src/task-center/provider.tsx:47-51](), [src/novelvideo/api/routes/chat.py:108-134]()

## Integration with SuperChat (Hermes)
The Task Center also integrates with the Hermes AI Assistant (`SuperChat`). When Hermes triggers a pipeline task (e.g., "Write the script for episode 1"), the assistant UI displays a task notification badge.
*   **Event Bus**: The `TaskCenterProvider` shares an `EventBus` that `SuperChatPanel` subscribes to for receiving real-time task status updates relevant to the current conversation [frontend/src/features/superchat/superchat-panel.tsx:61]().
*   **Task Labels**: The `buildChatTaskLabel` function generates localized strings for tasks initiated via chat [frontend/src/features/superchat/superchat-panel.tsx:60]().

Sources: [frontend/src/features/superchat/superchat-panel.tsx:103-125](), [frontend/src/task-center/provider.tsx:187-192]()

---

# Page: Director World (3D Scene System)

# Director World (3D Scene System)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/index.css

</details>



The **Director World** subsystem provides a spatial bridge between 3D environmental captures and the 2D visual production pipeline. It allows creators to build, explore, and "photograph" 3D scenes—primarily reconstructed via **3D Gaussian Splatting (3GS)**—to serve as consistent spatial anchors for story beats.

## System Overview

Director World operates as a specialized layer within the [Freezone (Infinite Canvas)](#4) and the [Production Pipeline](#3). It manages complex spatial assets that combine panoramic imagery, depth data, and point-cloud reconstructions.

### Key Capabilities
*   **3D Scene Reconstruction**: Converting 360° panoramas or image sets into navigable 3GS environments (`.sog` or `.ply` formats) [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:99-108]().
*   **Spatial Consistency**: Using 3D worlds as "Background Anchors" to ensure that multiple camera angles within the same location maintain perfect geometric continuity [frontend/src/features/canvas/nodes/ImageGenNode.tsx:93-98]().
*   **Virtual Cinematography**: Providing a "Director's Camera" interface to pan, tilt, and zoom within a reconstructed scene to capture 2D frames for further AI rendering [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:117-145]().

---

## Data Flow: From 3D Capture to 2D Sketch

The following diagram illustrates how 3D spatial data is processed and eventually fed into the generative pipeline.

**Spatial Asset Pipeline**
```mermaid
graph LR
    subgraph "3D Environment Space"
        Pano["360 Pano Image"] -- "3GS Reconstruction" --> SOG[".sog / .ply (3GS Model)"]
        SOG --> Manifest["DirectorStageManifest"]
    end

    subgraph "Director World Controller"
        Manifest --> Viewer["Pano360ViewerNode / threeDWorld Node"]
        Viewer -- "Camera Capture" --> Frame["2D Background Frame"]
    end

    subgraph "Generative Pipeline"
        Frame -- "snapAsBackgroundAnchor" --> ImageGen["ImageGenNode (Sketch/Render)"]
    end

    Sources["Sources: [frontend/src/features/canvas/domain/assetDrag.ts:86-120](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:74-95]()"]
```

---

## Core Components

### 1. 3D Scene Building and Pano-360
The backend service handles the heavy lifting of spatial reconstruction. It manages the **Stage Manifest**, which tracks voxel palettes, block world structures, and scene overlaps. This allows the system to understand the spatial relationship between different captures.

For details, see [3D Scene Building and Pano-360](#6.1).

### 2. Canvas Integration
In the Freezone, Director World is represented by specific node types:
*   **`threeDWorld`**: A node holding the 3GS model data and environment state [frontend/src/features/canvas/domain/canvasNodes.ts:65]().
*   **`Pano360ViewerNode`**: A specialized viewer for 360° panoramas with grid-capture capabilities [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:3-38]().

These nodes utilize the `DirectorControlBundle` to synchronize camera positions and "linked-drag" behaviors, allowing a 3D environment to move in tandem with its 2D captures.

For details, see [Director World Canvas Integration](#6.2).

---

## Code Entities and Relationships

The system bridges natural language "Scene" concepts with specific technical entities in the codebase.

**Director World Entity Map**
```mermaid
graph TD
    subgraph "Code Entities (frontend/src/...)"
        Node3D["threeDWorld (CanvasNode)"]
        Manifest["DirectorStageManifest (Interface)"]
        Viewer["Viewer (PhotoSphereViewer)"]
        Asset["CanvasAsset (Kind: 'model')"]
    end

    subgraph "System Roles"
        Node3D -- "Hydrates from" --> Manifest
        Node3D -- "Categorized as" --> Asset
        Viewer -- "Renders" --> Node3D
    end

    subgraph "API Operations"
        Capture["captureToGroup"]
        Sync["snapAsBackgroundAnchor"]
    end

    Node3D -- "Triggers" --> Capture
    Capture -- "Feeds into" --> Sync
    
    Sources["Sources: [frontend/src/features/canvas/domain/assetDrag.ts:21-56](), [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]()"]
```

### Key Technical References

| Entity | Role | Location |
| :--- | :--- | :--- |
| `DirectorStageManifest` | Definition of the 3D scene structure and metadata. | [frontend/src/features/viewer-kit/three-d/directorManifest.ts:42-44]() |
| `threeDWorld` | Node type for 3GS environment interaction on the canvas. | [frontend/src/features/canvas/domain/canvasNodes.ts:65]() |
| `recordsToAssetBuckets` | Logic for categorizing `.sog`/`.ply` files into the `model` bucket. | [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]() |
| `spawnAssetNode` | Handles instantiation of 3D nodes from drag-and-drop payloads. | [frontend/src/features/canvas/domain/assetDrag.ts:86-120]() |

---

## Asset Management

Director World assets are tracked via the `CanvasHistoryAssetsModal`. Unlike standard images, `model` assets carry specific properties:
*   **`plyUrl`**: The primary 3GS point cloud file [frontend/src/features/canvas/domain/canvasAssets.ts:39-41]().
*   **`panoUrl`**: The source 360° panorama [frontend/src/features/canvas/domain/canvasAssets.ts:178-186]().
*   **`previewUrl`**: A 2D cover image used for the asset card [frontend/src/features/canvas/domain/canvasAssets.ts:112]().

When a user selects "Use" on a model asset, the system invokes `spawnAssetNode` with a `kind: "model"` payload, which reconstructs the `threeDWorld` node with its full `director_control_bundle` and `mainline_context` [frontend/src/features/canvas/domain/assetDrag.ts:86-119]().

**Sources:**
* [frontend/src/features/canvas/domain/canvasNodes.ts]()
* [frontend/src/features/canvas/domain/assetDrag.ts]()
* [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx]()
* [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx]()

---

# Page: 3D Scene Building and Pano-360

# 3D Scene Building and Pano-360

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/index.css
- src/novelvideo/generators/scene_reference_images.py

</details>



The **Director World** backend service provides the spatial foundation for the DramaClaw production pipeline. It manages the transformation of conceptual scene descriptions into structured 3D environments, supporting block-based world building, panorama generation (Pano-360), and spatial overlap analysis. This service ensures that visual assets (sketches and renders) maintain spatial consistency across different beats and camera angles.

## System Architecture and Data Flow

The Director World service operates as a bridge between the **Natural Language Space** (scene descriptions and style prompts) and the **3D/Spatial Space** (voxels, stage manifests, and equirectangular projections).

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level scene concepts are mapped to specific backend implementations and data structures.

**Spatial Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scene Description"]
        B["Spatial Layout"]
        C["Time of Day / Lighting"]
    end

    subgraph "Code Entity Space"
        D["NovelScene Model"]
        E["DirectorStageManifest"]
        F["VoxelPalette"]
        G["SceneReferenceKind"]
    end

    A -->|"parsed by"| D
    B -->|"serialized to"| E
    B -->|"defined in"| F
    C -->|"affects"| G
    
    D ---|"src/novelvideo/models.py"| D
    E ---|"frontend/src/features/viewer-kit/three-d/directorManifest.ts"| E
    G ---|"src/novelvideo/generators/scene_reference_images.py"| G
```
Sources: [src/novelvideo/models.py:35-36](), [src/novelvideo/generators/scene_reference_images.py:37-37](), [frontend/src/features/viewer-kit/three-d/directorManifest.ts:99-99]()

## Backend Scene Building

The backend handles the generation of "Canonical Scene Reference Images." These images serve as the ground truth for AI generation, ensuring that every time a scene is referenced, it retains its architectural and stylistic identity.

### Scene Reference Generation
The system generates three primary types of reference images defined by the `SceneReferenceKind` type [src/novelvideo/generators/scene_reference_images.py:37-37]():
1.  **Master**: The primary visual anchor representing the front-facing 180-degree view [src/novelvideo/generators/scene_reference_images.py:193-195]().
2.  **Spatial Layout**: A structural guide, often derived from block-world configurations.
3.  **Reverse Master**: The back-facing 180-degree view, used to complete a full 360-degree environment [src/novelvideo/generators/scene_reference_images.py:132-141]().

### Prompt Engineering for 3D Consistency
The function `build_scene_effective_prompt` and `_scene_context` [src/novelvideo/generators/scene_reference_images.py:51-93]() synthesize scene metadata (base scene IDs, variant prompts, and time-of-day) into structured prompts for image models. This includes:
*   **Base Scene Inheritance**: Maintaining architecture and layout from a parent scene while changing lighting [src/novelvideo/generators/scene_reference_images.py:85-87]().
*   **Style Injection**: Applying project-wide style presets via `_style_context` [src/novelvideo/generators/scene_reference_images.py:150-172]().

Sources: [src/novelvideo/generators/scene_reference_images.py:37-195]()

## Pano-360 and Panoramic Projections

DramaClaw utilizes equirectangular projections to provide a seamless 360-degree environment. This is implemented through a combination of backend generation and frontend viewing.

### Pano Generation Workflow
The workflow involves generating two halves of a scene—`pano_sharp` (the high-resolution master) and `pano_views` (the reverse and side angles)—which are then stitched or referenced by the 3D viewer.

**Pano Generation Sequence**
```mermaid
sequenceDiagram
    participant B as Backend (scene_reference_images.py)
    participant M as Model Gateway (NewAPI)
    participant F as Frontend (Pano360ViewerNode)

    B->>M: Request "Master" Image (180° Front)
    M-->>B: Return master.png
    B->>M: Request "Reverse Master" using master.png as Ref
    M-->>B: Return reverse_master.png
    F->>B: Fetch DirectorStageManifest
    F->>F: Render in Photo-Sphere-Viewer
```
Sources: [src/novelvideo/generators/scene_reference_images.py:132-147](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:39-42]()

### Spatial Contracts and Voxel Palette
The "Block World" builder uses a **Voxel Palette** to allow users to define spatial volumes. These volumes are converted into a `DirectorStageManifest` [frontend/src/features/viewer-kit/three-d/directorManifest.ts:99-99](), which includes:
*   **Voxel Coordinates**: The 3D position of structural blocks.
*   **Camera Anchors**: Pre-defined positions for capturing 2D renders from the 3D scene.
*   **Overlap Analysis**: Detecting when multiple scene elements occupy the same spatial coordinates.

## Frontend Integration: Pano360ViewerNode

The `Pano360ViewerNode` [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:1-226]() provides the interactive interface for Director World assets within the Freezone canvas.

### Key Implementation Details
*   **Photo-Sphere-Viewer**: Uses the `@photo-sphere-viewer/core` library to render equirectangular textures [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:39-40]().
*   **Capture System**: Allows "capturing" a 2D frame from the 360 view. The function `cropDataUrlTo16x9` [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:148-177]() ensures captured images match the standard 16:9 aspect ratio used in the production pipeline.
*   **Grid Captures**: Supports batch capturing of angles, such as `GRID_2X2_FRAMES` (4 horizontal directions) and `GRID_4X3_FRAMES` (12 directions covering various pitches) [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:119-145]().
*   **Upstream Graph Resolution**: The node automatically resolves its texture by looking at upstream nodes in the canvas graph (e.g., `imageGen` or `upload` nodes) via `upstreamPanoUrl` [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:76-95]().

### Spatial Controls
The viewer provides precise control over:
*   **Yaw/Pitch/Roll**: For orientation within the sphere [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:42-42]().
*   **FOV (Field of View)**: Mapped to focal length (e.g., 18mm) for cinematic consistency [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:98-103]().

Sources: [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:39-177](), [frontend/src/features/canvas/application/imageData.ts:57-57]()

## Scene Overlap and Stage Manifests

The `DirectorStageManifest` is the primary data contract between the 3D builder and the rest of the system.

| Feature | Implementation / File | Description |
| :--- | :--- | :--- |
| **Manifest Structure** | `DirectorStageManifest` | JSON schema defining voxels, lights, and camera paths. |
| **Voxel Rendering** | `block world builder` | Converts voxel data into 3D meshes or Gaussian Splatting volumes. |
| **Capture to Group** | `captureToGroup` | Batch exports 3D views into a Freezone node group for storyboard planning. |
| **Overlap Analysis** | `scene overlap analysis` | Backend logic to ensure props and characters do not clip through environment geometry. |

Sources: [frontend/src/features/canvas/nodes/ImageGenNode.tsx:93-99](), [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:52-54]()

---

# Page: Director World Canvas Integration

# Director World Canvas Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/application/autoLayout.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/edges/DisconnectableEdge.tsx
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- frontend/src/features/canvas/nodes/ImageGenNode.tsx
- frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx
- frontend/src/index.css

</details>



The Director World (3D Scene System) integrates with the Freezone infinite canvas to provide a spatial bridge between 3D environmental assets and the 2D generative pipeline. This integration allows users to manipulate 3D Gaussian Splatting (3GS) scenes, perform virtual cinematography via the `Pano360ViewerNode`, and feed captured perspectives back into image and video generation nodes.

## Node Types and Core Entities

Director World assets are represented on the canvas through two primary node types, managed within the `CANVAS_NODE_TYPES` registry [frontend/src/features/canvas/domain/canvasNodes.ts:3-56]().

### 1. threeDWorld Node
The `threeDWorld` node serves as the container for 3D environments. It handles the display and management of 3D Gaussian Splatting (`.ply` or `.sog`) files and 360-degree panoramic images [frontend/src/features/canvas/domain/assetDrag.ts:86-120]().

*   **Manifest Hydration**: When a 3D asset is dragged onto the canvas, the `spawnAssetNode` function extracts metadata (SOG URLs, Pano URLs, and Scene Snapshots) to populate the node's data packet [frontend/src/features/canvas/domain/assetDrag.ts:65-119]().
*   **Source Management**: A single `threeDWorld` node can aggregate multiple sources (e.g., a pano-360 view and its corresponding 3GS reconstruction). The `activeSourceId` determines which representation is currently prioritized [frontend/src/features/canvas/domain/assetDrag.ts:87-108]().

### 2. Pano360ViewerNode
The `Pano360ViewerNode` provides an interactive viewport for 360-degree panoramic textures. It utilizes the `@photo-sphere-viewer/core` engine to allow users to pan, tilt, and zoom within a scene [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:39-42]().

*   **Upstream Integration**: The viewer can dynamically pull textures from connected upstream nodes such as `imageGen`, `upload`, or `imageEdit` [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:76-95]().
*   **Virtual Camera Controls**: It implements standard camera operations (Yaw, Pitch, FOV) and provides grid-based capture presets (e.g., `GRID_2X2_FRAMES` for 4-way horizontal shots) [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:109-145]().

## Data Flow: 3D to Canvas

The transition from a 3D environment to a canvas entity involves a specific serialization and hydration pipeline.

### Asset Drag and Drop
When a 3D scene is dragged from the asset library, it uses the `CANVAS_ASSET_DRAG_MIME` (`application/x-freezone-asset`) [frontend/src/features/canvas/domain/assetDrag.ts:13]().

| Field | Description |
| :--- | :--- |
| `modelSources` | List of available 3D/Pano sources for the scene [frontend/src/features/canvas/domain/assetDrag.ts:44](). |
| `scene` | A `ThreeDSceneSnapshot` representing the initial camera state [frontend/src/features/canvas/domain/assetDrag.ts:48](). |
| `director_control_bundle` | Metadata linking the asset to the Director World backend service [frontend/src/features/canvas/domain/assetDrag.ts:79-82](). |

### Director World Canvas Entity Mapping
Title: Director World Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        "3D Environment"
        "Camera Angle"
        "Scene Snapshot"
    end

    subgraph "Code Entity Space"
        "3D Environment" --> ThreeDWorldNode["threeDWorld Node Type"]
        "Camera Angle" --> PanoViewer["Pano360ViewerNode"]
        "Scene Snapshot" --> DirectorControlBundle["director_control_bundle"]
        
        ThreeDWorldNode --> |"contains"| SOG_URL["data.plyUrl (.sog/.ply)"]
        PanoViewer --> |"captures"| CaptureAction["cropDataUrlTo16x9()"]
        DirectorControlBundle --> |"identifies"| StageManifest["DirectorStageManifest"]
    end
    
    %% Sources:
    %% [frontend/src/features/canvas/domain/canvasNodes.ts:3-56]
    %% [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:148-177]
    %% [frontend/src/features/viewer-kit/three-d/directorManifest.ts:42-44]
```

Sources: `[frontend/src/features/canvas/domain/canvasNodes.ts:3-56]()`, `[frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:148-177]()`, `[frontend/src/features/viewer-kit/three-d/directorManifest.ts:42-44]()`.

## Advanced Integration Behaviors

### Linked-Drag and Grouping
Director World nodes often exist in pairs (e.g., a `threeDWorld` environment node and a `Pano360ViewerNode` looking into it).
*   **captureToGroup**: When the Pano viewer captures a frame, it can spawn the resulting image node into a specific "Storyboard Group" to maintain organizational context [frontend/src/features/canvas/ui/MultiSelectionToolbar.tsx:106-111]().
*   **Linked Selection**: The canvas engine supports `isConnectedToSelected` logic, which highlights edges between a 3D source and its viewer when either is selected [frontend/src/features/canvas/edges/DisconnectableEdge.tsx:135-136]().

### Snap as Background Anchor
The `snapAsBackgroundAnchor` behavior allows a 3D capture to be committed as a background reference for generative nodes.
*   The function `uploadAndAutoCommitSelectedBackgroundCandidate` takes a captured frame from the `Pano360ViewerNode` and automatically sets it as the `referenceImageUrl` for a connected `imageGen` node [frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:64-65]().

### Auto-Layout and Spatial Orchestration
The `computeAutoLayout` utility uses a Sugiyama-based layering algorithm to organize Director World nodes [frontend/src/features/canvas/application/autoLayout.ts:84-122]().
*   **Column Separation**: It maintains a `COLUMN_GAP` (80px) and `ROW_GAP` (48px) to ensure 3D environments and their derived 2D views do not overlap [frontend/src/features/canvas/application/autoLayout.ts:6-7]().
*   **Vertical Compaction**: The `compactVerticalBands` function removes excessive whitespace between 3D scene clusters [frontend/src/features/canvas/application/autoLayout.ts:189-212]().

## Technical Data Flow Diagram

Title: Director World to Generative Pipeline Flow
```mermaid
sequenceDiagram
    participant DW as Director World Backend
    participant Canvas as Freezone Canvas
    participant Pano as Pano360ViewerNode
    participant Gen as ImageGenNode

    DW->>Canvas: Drag-and-Drop (CanvasAssetDragPayload)
    Canvas->>Canvas: spawnAssetNode(type: 'threeDWorld')
    Canvas->>Pano: Connect via DisconnectableEdge
    Pano->>Pano: User adjusts Viewport (Yaw/Pitch/FOV)
    Pano->>Pano: cropDataUrlTo16x9()
    Pano->>Gen: uploadAndAutoCommitSelectedBackgroundCandidate()
    Gen->>Gen: Set data.referenceImageUrl
    Gen->>DW: Submit Generation Task with Reference
```

Sources: `[frontend/src/features/canvas/domain/assetDrag.ts:65-119]()`, `[frontend/src/features/canvas/nodes/Pano360ViewerNode.tsx:148-177]()`, `[frontend/src/features/canvas/nodes/ImageGenNode.tsx:124-128]()`.

## Manifest Hydration Details

When assets are loaded from the generation history, the system must reconstruct the 3D context.
*   **recordsToAssetBuckets**: This function parses backend `FreezoneGenerationHistoryRecord` objects. If it detects 3D markers (e.g., `.sog` or `.ply` in the result), it buckets the asset as a `model` [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]().
*   **History Node Meta**: The `resolveNodeMeta` callback allows the history modal to look back at the live canvas to find the original `threeDWorld` node's display name and cover image for a consistent UI experience [frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:81-89]().

Sources: `[frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:91-163]()`, `[frontend/src/features/canvas/domain/assetDrag.ts:65-119]()`, `[frontend/src/features/canvas/application/autoLayout.ts:189-212]()`.

---

# Page: AI Agents and Verification

# AI Agents and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx
- frontend/src/__tests__/routes/beats-main-ui-contract.test.ts
- frontend/src/components/episode/beat-workbench/sketch-section.tsx
- frontend/src/routes/_app/projects.$project/episodes.$episode/beats.lazy.tsx
- src/novelvideo/agents/asset_compiler.py
- tests/test_asset_compiler_prop_planning.py

</details>



The AI Agent and Verification layer provides the cognitive and quality-assurance backbone of the DramaClaw production pipeline. This subsystem transitions from raw creative intent to structured assets by employing a multi-agent orchestration pattern powered by `PydanticAI`, followed by a rigorous multi-stage verification gate to ensure visual and narrative consistency.

## Overview

The system architecture separates the "Generative" phase (AI Agents) from the "Evaluative" phase (Verification). Agents are responsible for drafting scripts, planning episode structures, and identifying required assets like props and identities. The verification subsystem then subjects these outputs—specifically visual sketches and renders—to automated quality checks, including color consistency, continuity, and AI-driven object detection.

### Core Workflow
1.  **Agent Planning**: Agents analyze the story graph and manuscripts to produce structured plans (e.g., Prop Requirements).
2.  **Execution**: Tasks are dispatched to generate visual or textual assets.
3.  **Verification**: Outputs are passed through "Quality Gates" (e.g., `SketchVisualGate`) to ensure they meet project standards.
4.  **Convergence**: Results are logged in the **Convergence Log** to track the evolution of asset quality over time.

---

## AI Agents

The `novelvideo.agents` package implements specialized agents that handle specific domains of the production lifecycle. These agents utilize the **Model Gateway** to route requests to various LLMs while enforcing strict output schemas via Pydantic.

### Key Agents and Responsibilities
| Agent | File Reference | Responsibility |
| :--- | :--- | :--- |
| **Asset Compiler** | [src/novelvideo/agents/asset_compiler.py:1-28]() | Plans episode-specific props and scenes (derived/base) from scene blocks. |
| **Script Writer** | [src/novelvideo/agents/script_writer.py]() | Converts novel manuscripts into beat-by-beat screenplays. |
| **Episode Planner** | [src/novelvideo/agents/episode_planner.py]() | Breaks down the story graph into logical episode units. |
| **Identity Planner** | [src/novelvideo/agents/identity_planner.py]() | Establishes visual consistency for characters across episodes. |

For detailed documentation on agent implementations and prompt engineering, see **[AI Agents](#7.1)**.

---

## Verification and Quality Gates

Verification ensures that the stochastic nature of AI generation does not introduce "hallucinations" or inconsistencies (e.g., a character's clothing changing color between beats). This is managed via the `verification` subsystem, which acts as a synchronous or asynchronous gate before assets are promoted to the project library.

### Verification Pipeline
The following diagram illustrates how the `SketchSection` UI component interacts with the verification backend during the sketch promotion process.

**Sketch Promotion and Verification Flow**
```mermaid
graph TD
    subgraph "Frontend (React Space)"
        UI["SketchSection [frontend/src/components/episode/beat-workbench/sketch-section.tsx]"]
        Pool["usePoolSelect [frontend/src/lib/queries/sketches.ts]"]
    end

    subgraph "Backend (Verification Space)"
        Gate["SketchVisualGate [src/novelvideo/verification/visual_gate.py]"]
        ColorV["SketchColorVerifier [src/novelvideo/verification/color_verifier.py]"]
        DetV["IdentityDetection [src/novelvideo/verification/ai_detection.py]"]
        Log["ConvergenceLog [src/novelvideo/verification/convergence.py]"]
    end

    UI -- "Select Candidate" --> Pool
    Pool -- "Trigger Verification" --> Gate
    Gate -- "Verify Palette" --> ColorV
    Gate -- "Detect Characters" --> DetV
    ColorV -- "Log Result" --> Log
    DetV -- "Log Result" --> Log
    Log -- "Return Score" --> UI
```
*Sources: [frontend/src/components/episode/beat-workbench/sketch-section.tsx:100-132](), [src/novelvideo/agents/asset_compiler.py:70-95]()*

### Quality Gate Types
*   **Sketch Visual Gate**: Evaluates the composition and technical quality of generated sketches.
*   **Consistency Verifier**: Compares new generations against the "Identity Portrait" to ensure character likeness.
*   **AI Detection**: Uses specialized models to locate and verify `detected_identities` and `detected_props` within a frame [frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx:150-158]().

For details on scoring algorithms and the convergence log, see **[Verification and Quality Gates](#7.2)**.

---

## Technical Integration: Asset Planning

A primary touchpoint between Agents and Verification is the `AssetCompiler`. It extracts `PropRequirement` objects from text, which are later used by the `SketchSection` to highlight detected items in the UI.

**Asset Extraction Logic**
```python
# Example of Agent Output Validation
class BlockPropRequirements(BaseModel):
    requirements: list[PropRequirement] = Field(...)
    
    @model_validator(mode="after")
    def validate_props(self, info: ValidationInfo):
        # Ensures prop_name exists in the source text to prevent hallucinations
        # [src/novelvideo/agents/asset_compiler.py:76-95]
```

### Data Flow: Text to Entity
The system bridges the "Natural Language Space" of the novel to the "Code Entity Space" of the database.

| Source Text (NL) | Agent Entity (Code) | Database Table |
| :--- | :--- | :--- |
| "陆辰举着强光手电" | `PropRequirement(prop_name="强光手电")` | `novel_props` |
| "深夜的地下室" | `DerivedSceneRequirement(label="深夜")` | `novel_scenes` |

*Sources: [src/novelvideo/agents/asset_compiler.py:47-60](), [tests/test_asset_compiler_prop_planning.py:143-175]()*

---

## Related Components
- **[Production Pipeline](#3)**: The high-level workflow that invokes these agents.
- **[Model Gateway and Provider Routing](#2.2)**: The infrastructure agents use to communicate with LLMs.
- **[Task Backend and Async Execution](#5)**: How verification jobs are scheduled and monitored.

**Sources:**
- `frontend/src/components/episode/beat-workbench/sketch-section.tsx`
- `src/novelvideo/agents/asset_compiler.py`
- `tests/test_asset_compiler_prop_planning.py`
- `frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx`

---

# Page: AI Agents

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/lib/queries/episodes.test.tsx
- frontend/src/__tests__/routes/episodes-workbench-integration.test.ts
- frontend/src/__tests__/routes/script-source-editor-integration.test.ts
- frontend/src/lib/queries/episodes.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx
- frontend/src/routes/_app/projects.$project/episodes.tsx
- src/novelvideo/agents/asset_compiler.py
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- tests/test_asset_compiler_prop_planning.py

</details>



The `novelvideo.agents` package provides a suite of specialized AI agents designed to automate the transition from raw novel manuscripts to production-ready screenplay assets. These agents utilize **PydanticAI** for structured output validation and the **NewAPI** gateway for model-agnostic execution.

## Core Architecture

Agents are implemented as specialized classes or functions that wrap `pydantic_ai.Agent` instances [src/novelvideo/agents/asset_compiler.py:9](). They define strict `BaseModel` schemas for their outputs to ensure the pipeline receives predictable data structures [src/novelvideo/agents/asset_compiler.py:31-174]().

### Model Gateway and PydanticAI
The agents do not call LLM providers directly. Instead, they use helper functions to resolve models and settings from the system configuration:
- `get_newapi_text_pydantic_model`: Resolves the model string for PydanticAI [src/novelvideo/agents/asset_compiler.py:13]().
- `get_newapi_text_pydantic_model_settings`: Retrieves provider-specific settings like reasoning effort or temperature [src/novelvideo/agents/asset_compiler.py:14-15]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how the `AssetCompiler` agent transforms raw screenplay text into structured database entities.

**Asset Compilation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["beat_source_text (Markdown/Txt)"]
    end

    subgraph "AI Agent Layer (PydanticAI)"
        B["AssetCompiler (novelvideo.agents.asset_compiler)"]
        C["PropRequirement (Pydantic Model)"]
        D["NarratedSceneRequirement (Pydantic Model)"]
    end

    subgraph "Code Entity Space (SQLite/Persistence)"
        E["NovelProp (novelvideo.models)"]
        F["NovelScene (novelvideo.models)"]
        G["PropMenuItem (frontend/src/types/episode.ts)"]
    end

    A -->|"split_literal_source_text()"| B
    B -->|"validate_props()"| C
    B -->|"validate_scene()"| D
    C -->|"compile_episode_props()"| E
    D -->|"compile_episode_scenes()"| F
    E --> G
    F --> G
```
Sources: [src/novelvideo/agents/asset_compiler.py:47-136](), [src/novelvideo/models.py:1-21](), [frontend/src/types/episode.ts:1-21]()

---

## Agent Registry and Capabilities

### 1. Script Writer and Rewriter
Responsible for converting story beats into dialogue and action lines.
- **Script Writer**: Generates the initial `beat_source_text` [frontend/src/lib/queries/scripts.ts:21]().
- **Content Rewriter**: Adjusts the length and density of beats based on target character counts (min/max) [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:55-74]().

### 2. Episode and Identity Planner
- **Episode Planner**: Breaks down the global story graph into discrete episodes [frontend/src/lib/queries/episodes.ts:107-121]().
- **Identity Planner**: Analyzes an episode to identify required characters and maps them to consistent `identity_id` records [frontend/src/lib/queries/episodes.ts:171-184](). It uses a long timeout (180s) due to the complexity of multi-character consistency [frontend/src/lib/queries/episodes.ts:23]().

### 3. Asset Compiler (Prop and Scene Planning)
The `AssetCompiler` class manages the extraction of physical assets from text.

| Feature | Logic | Validation Rule |
| :--- | :--- | :--- |
| **Prop Planning** | `compile_episode_props` | `prop_name` must be a verbatim substring of the source text or an existing candidate [src/novelvideo/agents/asset_compiler.py:90-91](). |
| **Scene Planning** | `compile_episode_scenes` | Identifies stable physical locations (e.g., "Elevator Hall") vs. transient states [src/novelvideo/agents/asset_compiler.py:175-185](). |
| **Derived Scenes** | `DerivedSceneRequirement` | Plans variations like "Rainy Night" or "Post-Explosion" as variants of a base scene [src/novelvideo/agents/asset_compiler.py:31-39](). |

Sources: [src/novelvideo/agents/asset_compiler.py:1-185](), [tests/test_asset_compiler_prop_planning.py:143-175]()

---

## Agent Integration in the Pipeline

Agents are triggered primarily through the **Task Backend**. The frontend initiates these via React Query mutations which call specific API endpoints.

**Frontend-to-Agent Task Invocation**
```mermaid
sequenceDiagram
    participant UI as EpisodesWorkbench (React)
    participant API as FastAPI (novelvideo.api)
    participant TB as TaskBackend (novelvideo.ports)
    participant AG as AssetCompiler (novelvideo.agents)

    UI->>API: POST /api/v1/projects/{id}/episodes/{n}/props/plan
    API->>TB: enqueue_project_task(task_type="episode_prop_planner")
    TB-->>UI: TaskResponse (task_id)
    Note over TB, AG: Async Execution
    TB->>AG: compile_episode_props(episode_data)
    AG->>AG: PydanticAI.run(BLOCK_PROP_PROMPT)
    AG-->>TB: BlockPropRequirements
    TB->>UI: SSE Update (task_complete)
```
Sources: [frontend/src/lib/queries/episodes.ts:219-240](), [frontend/src/__tests__/lib/queries/episodes.test.tsx:50-78](), [src/novelvideo/api/routes/ingest.py:161-183]()

---

## Verification and Quality Gates

Agents include internal validation logic to prevent "hallucinations" or inconsistent naming:

1.  **Verbatim Constraint**: The `PropRequirement` validator ensures AI-generated prop names exist in the source text to prevent the agent from inventing items not in the script [src/novelvideo/agents/asset_compiler.py:90-91]().
2.  **Schema Enforcement**: The `BLOCK_PROP_PROMPT` explicitly forbids returning simple string lists, requiring a structured object array with visual prompts [tests/test_asset_compiler_prop_planning.py:81-88]().
3.  **Billing Gates**: Before an agent task is enqueued, the system checks for credit availability via the `CreditQuotePort` [src/novelvideo/api/routes/model_credits.py:10-25](). If a billing rule is missing, a `BILLING_RULE_NOT_CONFIGURED` error is raised [frontend/src/__tests__/lib/queries/episodes.test.tsx:80-105]().

Sources: [src/novelvideo/agents/asset_compiler.py:76-95](), [src/novelvideo/ports/credit_quote.py:19-27](), [frontend/src/lib/api-errors.ts:48-49]()

---

# Page: Verification and Quality Gates

# Verification and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/batch-bar.test.tsx
- frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx
- frontend/src/__tests__/lib/queries/sketches.test.tsx
- frontend/src/__tests__/routes/beats-main-ui-contract.test.ts
- frontend/src/components/episode/beat-workbench/batch-bar.tsx
- frontend/src/components/episode/beat-workbench/sketch-section.tsx
- frontend/src/lib/queries/sketches.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/beats.lazy.tsx
- tests/test_api_sketch_ai_detection.py

</details>



The Verification subsystem in DramaClaw serves as a multi-layered quality control mechanism that ensures visual and narrative consistency across the production pipeline. It encompasses automated AI detection, visual gates for asset promotion, and consistency verifiers that validate sketches against planned identities and props.

## System Overview

The verification logic is distributed between the frontend workbench (for immediate feedback and manual overrides) and the backend agents (for deep analysis and automated scoring).

### Core Components

| Component | Responsibility |
| :--- | :--- |
| **Sketch Color Verifier** | Validates that character/prop colors in a sketch match the project's visual style guide [frontend/src/components/episode/beat-workbench/sketch-section.tsx:31-31](). |
| **AI Detection Gate** | Uses vision models to identify characters and props within generated sketches [tests/test_api_sketch_ai_detection.py:155-165](). |
| **Sketch Scorer/Selector** | Evaluates candidate grids and promotes the highest-quality image to the active "sketch" slot [frontend/src/components/episode/beat-workbench/sketch-section.tsx:15-15](). |
| **Consistency Verifier** | Compares detected entities against the `beat_source_text` and identity plans [frontend/src/components/episode/beat-workbench/sketch-section.tsx:154-155](). |
| **Director Visual Gate** | Validates 3D Gaussian Splatting (3GS) captures before they are converted into 2D sketches [frontend/src/components/episode/beat-workbench/sketch-section.tsx:131-132](). |

## AI Detection and Identity Verification

The system performs automated detection of identities and props within sketches to maintain continuity. This is triggered either per-beat or as a batch operation for the entire episode.

### Detection Workflow
1. **Image Ingestion**: Sketches are passed to the `detect_identities_by_ai` agent [tests/test_api_sketch_ai_detection.py:187-190]().
2. **Mapping**: The agent uses the `color_identity_map` derived from the project's character library to match visual features to specific character IDs [tests/test_api_sketch_ai_detection.py:155-162]().
3. **Persistence**: Results are stored in the SQLite database via `set_beat_detected_identities` and `set_beat_detected_props` [tests/test_api_sketch_ai_detection.py:53-69]().

### Visual Feedback in UI
The `SketchSection` component renders visual indicators (color legends) for detected entities. If a character is detected but not planned, or planned but missing, the UI flags the discrepancy [frontend/src/components/episode/beat-workbench/sketch-section.tsx:100-107]().

**Sources:** [tests/test_api_sketch_ai_detection.py:10-70](), [frontend/src/components/episode/beat-workbench/sketch-section.tsx:154-155]().

## Sketch Quality Gates and Selection

DramaClaw uses a "Grid Pool" system where multiple candidates are generated for each beat. The quality gate involves selecting the best candidate based on automated scoring or manual director approval.

### Candidate Selection Diagram
This diagram illustrates the flow from candidate generation to the "Canonical Sketch" promotion.

```mermaid
graph TD
    subgraph "Grid Pool Space"
        A["useGenerateSketches"] -- "Triggers" --> B["Sketch Generation Task"]
        B --> C["Grid Image (PoolImage)"]
        C --> D{"Verification Gate"}
    end

    subgraph "Code Entity Space"
        D -- "Manual Selection" --> E["usePoolSelect"]
        D -- "AI Scorer" --> F["SketchScorerAgent"]
        E --> G["Update Beat Assignment"]
        F --> G
        G --> H["Canonical Sketch Slot"]
    end

    style H stroke-width:4px
```
**Sources:** [frontend/src/lib/queries/sketches.ts:17-41](), [frontend/src/lib/queries/sketches.ts:98-108](), [frontend/src/components/episode/beat-workbench/sketch-section.tsx:111-112]().

## Director World Verification

When using the **Director World (3D)** subsystem, a specific visual gate ensures that 3D captures (Gaussian Splats) are properly aligned before being used as background anchors for 2D rendering.

### Implementation Details
- **Stage Manifest**: The `useBeatDirectorStageManifest` hook fetches the 3D scene configuration and allowed camera destinations [frontend/src/lib/queries/sketches.ts:166-187]().
- **Control Frame Status**: The system tracks whether a 3D capture is "stale" (out of sync with the script) using `useDirectorControlFrameStatus` [frontend/src/components/episode/beat-workbench/sketch-section.tsx:131-131]().
- **Conversion Gate**: Before a 3D view becomes a sketch, it must pass through `useDirectorControlToSketch`, which handles the rasterization and metadata injection [frontend/src/lib/queries/sketches.ts:24-24]().

**Sources:** [frontend/src/lib/queries/sketches.ts:166-187](), [frontend/src/components/episode/beat-workbench/sketch-section.tsx:123-132]().

## Consistency and Convergence Logs

The system maintains a "Convergence Log" (often represented as the `stale` flag in the image pool) to track whether visual assets are synchronized with the latest version of the script.

### Data Flow for Consistency Checks

```mermaid
sequenceDiagram
    participant UI as "SketchSection (React)"
    participant Q as "useGrids (Query)"
    participant API as "GET /grids"
    participant DB as "SQLite (PoolImage)"

    UI->>Q: Request Grid Data
    Q->>API: Fetch Episode Grids
    API->>DB: Query images + assignments
    DB-->>API: Return PoolImage[]
    Note over API: Compare beat_content_hash<br/>with current script hash
    API-->>UI: Return GridsData { images: [ { stale: true } ] }
    Note over UI: Render "Regenerate" button<br/>if stale is true
```

### Key Logic:
- **Hash Validation**: The `beat_content_hash` in the `PoolImage` object is compared against the current hash of the `visual_description` [frontend/src/lib/queries/sketches.ts:32-32]().
- **Stale Detection**: If the script changes, the associated sketch is marked as `stale: true`, triggering a quality gate warning in the `BatchBar` and `SketchSection` [frontend/src/lib/queries/sketches.ts:31-31](), [frontend/src/components/episode/beat-workbench/batch-bar.tsx:93-101]().

**Sources:** [frontend/src/lib/queries/sketches.ts:17-41](), [frontend/src/components/episode/beat-workbench/sketch-section.tsx:165-169](), [frontend/src/components/episode/beat-workbench/batch-bar.tsx:102-111]().

## Verification Tasks Reference

| Task Type | Function/Hook | File |
| :--- | :--- | :--- |
| Identity Detection | `useDetectIdentities` | [frontend/src/lib/queries/sketches.ts:18-18]() |
| Color Assignment | `useAssignColors` | [frontend/src/lib/queries/sketches.ts:16-16]() |
| Sketch Regeneration | `useRegenerateSketches` | [frontend/src/lib/queries/sketches.ts:30-31]() |
| Pool Index Rebuild | `useRebuildPoolIndex` | [frontend/src/lib/queries/sketches.ts:82-82]() |
| Director Conversion | `useDirectorControlToSketch` | [frontend/src/lib/queries/sketches.ts:24-24]() |

**Sources:** [frontend/src/lib/queries/sketches.ts:1-108](), [frontend/src/components/episode/beat-workbench/batch-bar.tsx:104-110]().

---

# Page: Hermes AI Assistant (SuperChat)

# Hermes AI Assistant (SuperChat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitleaks.toml
- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/lib/queries/model-gateway.ts
- frontend/src/task-center/provider.tsx
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- tests/test_chat_route_prewarm.py

</details>



Hermes (internally known as 虾导) is DramaClaw's conversational AI assistant. It provides a natural language interface for managing the novel-to-video pipeline, querying project state, and executing creative tasks. Hermes is built on a "pipeline-aware" architecture, meaning it has direct access to project entities (scripts, characters, assets) and can trigger backend tasks through a specialized skill system.

## Overview of the Assistant Architecture

The Hermes ecosystem bridges the gap between conversational LLM interactions and the structured DramaClaw production pipeline. It consists of a React-based chat interface, a sandboxed backend worker, and a skill system that allows the LLM to call DramaClaw-specific tools.

### Assistant System Topology
The following diagram illustrates how the assistant components interact with the broader system:

"Hermes System Topology"
```mermaid
graph TD
    subgraph "Frontend (Natural Language Space)"
        UI["SuperChatPanel [frontend/src/features/superchat/superchat-panel.tsx]"]
        TR["TaskNotification [frontend/src/features/superchat/task-notification-label.ts]"]
    end

    subgraph "Backend (Execution Space)"
        API["ChatRoute [src/novelvideo/api/routes/chat.py]"]
        WS["HermesWorkspace [src/novelvideo/chat/hermes_workspace.py]"]
        SDK["HermesSdkClient [src/novelvideo/chat/hermes_workspace.py:82-87]"]
    end

    subgraph "Skill & Plugin Space (Code Entity Space)"
        SKILL[".hermes/ Skills"]
        MCP["DramaClaw MCP Plugin"]
        DC_API["DramaClaw Internal API"]
    end

    UI -->|WebSocket/HTTP| API
    API --> WS
    WS -->|Initialize| SDK
    SDK -->|Execute Tools| SKILL
    SKILL -->|Call| MCP
    MCP -->|Query/Mutate| DC_API
    DC_API -->|Events| TR
    TR --> UI
```
Sources: [frontend/src/features/superchat/superchat-panel.tsx:1-40](), [src/novelvideo/chat/hermes_workspace.py:1-9](), [src/novelvideo/api/routes/chat.py:1-20]()

---

## SuperChat Panel and Chat UI

The `SuperChatPanel` is the primary interface for interacting with Hermes. It is designed to handle more than just text; it supports structured data rendering and media interaction.

*   **Message Rendering**: Uses `ReactMarkdown` for text and a specialized `SpecRenderer` for structured blocks like media galleries or task status [frontend/src/features/superchat/superchat-panel.tsx:28-39]().
*   **Structured Blocks**: Extracts `UiSpec` blocks from LLM responses to render interactive UI elements within the chat stream [frontend/src/features/superchat/spec-extract.ts:63-68]().
*   **Ingest Automation**: Supports uploading novel manuscripts directly into the chat, which triggers automated format checks and ingestion tasks (`ingest_fast`) [frontend/src/features/superchat/superchat-panel.tsx:92-105]().
*   **Task Integration**: Listens to the global `TaskCenter` event bus to display real-time progress of AI tasks triggered via chat [frontend/src/features/superchat/task-notification-label.ts:60-61]().

For details, see [SuperChat Panel and Chat UI](#8.1).

Sources: [frontend/src/features/superchat/superchat-panel.tsx:28-39](), [frontend/src/features/superchat/spec-extract.ts:63-68](), [frontend/src/features/superchat/superchat-panel.tsx:92-105]()

---

## Hermes Skill System and DramaClaw Plugin

The intelligence of Hermes is extended via the `.hermes/` skill framework, which defines how the assistant interacts with the DramaClaw environment.

*   **Workspace Management**: The `HermesWorkspace` idempotently materializes a per-user configuration in `state/{user}/.hermes/`, including softlinks to repo-pinned skills and LLM credentials [src/novelvideo/chat/hermes_workspace.py:3-9]().
*   **Model Routing**: Hermes uses the unified Model Gateway. It sources its `base_url` and `api_key` from the effective gateway configuration (falling back from `settings.db` to `.env`) [src/novelvideo/chat/hermes_workspace.py:40-44]().
*   **Safety & Sandboxing**: Direct shell access and file writes are disabled at the configuration level (`disabled_toolsets`). Interaction is restricted to approved plugins like `hermes-acp` [src/novelvideo/chat/hermes_workspace.py:65-78]().
*   **DramaClaw Plugin**: A dedicated MCP (Model Context Protocol) plugin exposes DramaClaw's internal state (story graphs, episode plans, asset libraries) to the LLM.

### Skill Execution Flow
This diagram shows how a natural language request is transformed into a code-level entity operation.

"Natural Language to Entity Execution"
```mermaid
sequenceDiagram
    participant User
    participant UI as SuperChatPanel
    participant SDK as HermesSdkClient
    participant Tool as DramaClawPlugin
    participant Task as TaskBackend

    User->>UI: "Generate a portrait for character Jack"
    UI->>SDK: Process Request
    SDK->>Tool: call tool: character_portrait(name="Jack")
    Tool->>Task: enqueue_project_task(task_type="character_portrait", ...)
    Task-->>Tool: task_id: "task_123"
    Tool-->>SDK: Tool Result: "Task started"
    SDK-->>UI: "I've started generating Jack's portrait."
    Task->>UI: SSE Event: task_completed(task_id="task_123")
```
Sources: [src/novelvideo/chat/hermes_workspace.py:45-51](), [frontend/src/task-center/provider.tsx:100-110](), [src/novelvideo/api/routes/ingest.py:161-174]()

For details, see [Hermes Skill System and DramaClaw Plugin](#8.2).

---

## Workspace and Model Configuration

Hermes is deeply integrated with the system's configuration layer to ensure consistency between the chat assistant and the production generators.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Workspace Root** | `NOVELVIDEO_STATE_DIR` | Defines where `.hermes/` environments are created [src/novelvideo/chat/hermes_workspace.py:105-116](). |
| **LLM Gateway** | `EffectiveGatewayConfig` | Hermes reads `NEWAPI_API_KEY` and `NEWAPI_BASE_URL` to route requests through the system gateway [src/novelvideo/chat/hermes_workspace.py:133-156](). |
| **Model Defaults** | `HERMES_MODEL` | Configurable via environment variables, defaulting to `qwen-plus` [src/novelvideo/chat/hermes_workspace.py:162-167](). |
| **Credit Quotes** | `CreditQuotePort` | Chat-triggered tasks interact with the credit system to reserve and confirm usage [src/novelvideo/ports/credit_quote.py:19-27](). |

Sources: [src/novelvideo/chat/hermes_workspace.py:105-116](), [src/novelvideo/chat/hermes_workspace.py:133-156](), [src/novelvideo/ports/credit_quote.py:19-27]()

---

# Page: SuperChat Panel and Chat UI

# SuperChat Panel and Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/freezone/m06-l2-contract.test.tsx
- frontend/src/__tests__/lib/queries/ingest.test.tsx
- frontend/src/__tests__/task-center/provider.test.tsx
- frontend/src/components/task-center/task-detail.tsx
- frontend/src/features/superchat/superchat-panel.tsx
- frontend/src/hooks/use-task-stream.ts
- frontend/src/task-center/provider.tsx
- frontend/src/types/task.ts

</details>



The **SuperChat Panel** is the primary conversational interface for the Hermes AI Assistant (虾导). It facilitates project-aware interactions, enabling creators to manage the novel-to-video pipeline through natural language, structured UI blocks, and automated asset ingestion.

## Component Overview

The `SuperChatPanel` is a React component that integrates several complex subsystems:
*   **Message Rendering**: Supports Markdown, GitHub Flavored Markdown (GFM), and specialized `UiSpec` structured blocks for media galleries and pipeline status.
*   **Pipeline Integration**: Real-time task notifications via the system Event Bus.
*   **Media Handling**: Attachment uploads, speech-to-text input, and automated ingestion flows for novel manuscripts.
*   **Interactive Flows**: Approval requests for AI-generated plans and pinned messages for context management.

### Data Flow: Message Ingestion and Rendering

The panel consumes messages from the `useSuperChat` hook and renders them based on their content type.

```mermaid
graph TD
    subgraph "SuperChat UI Layer"
        SCP["SuperChatPanel Component"]
        MR["Message Renderer"]
        SR["SpecRenderer (UiSpec)"]
        MD["MarkdownMessageText"]
    end

    subgraph "Logic & State"
        USC["useSuperChat Hook"]
        EXT["spec-extract.ts"]
    end

    USC -- "ChatMessage[]" --> SCP
    SCP -- "text" --> EXT
    EXT -- "StructuredBlock[]" --> MR
    MR -- "isUiSpec" --> SR
    MR -- "Markdown" --> MD
```
**Sources:** [frontend/src/features/superchat/superchat-panel.tsx:25-70](), [frontend/src/features/superchat/superchat-panel.tsx:197-230]()

## Message Rendering Subsystem

### Structured Blocks (UiSpec)
The system uses a custom protocol called `UiSpec` to render complex UI elements within the chat flow. The `extractStructuredBlocks` function identifies these blocks within the raw LLM response [frontend/src/features/superchat/superchat-panel.tsx:63-68]().

*   **Media Galleries**: Rendered using `SpecRenderer`, allowing for image/video grids with metadata, tags, and candidate selection [frontend/src/features/superchat/superchat-panel.tsx:75-90]().
*   **Markdown Support**: Standard text is processed via `react-markdown` with `remark-gfm` and `remark-breaks` plugins to ensure creative writing formatting is preserved [frontend/src/features/superchat/superchat-panel.tsx:202-210]().

### Tool & Trace Messages
The UI distinguishes between standard conversational messages and technical "tool" or "trace" messages. Tool messages (often containing function call results or background process logs) are filtered or collapsed to maintain chat readability [frontend/src/features/superchat/superchat-panel.tsx:151-172]().

## Attachment and Ingest Automation

The SuperChat panel serves as a high-speed entry point for project assets.

1.  **File Upload**: Users can drag-and-drop or select files. The panel handles file validation and preparation [frontend/src/features/superchat/superchat-panel.tsx:96-110]().
2.  **Ingest Automation**: When a manuscript (e.g., `.txt`, `.md`) is uploaded, the panel triggers `useUploadNovel` and `useStartIngest`.
3.  **Conflict Resolution**: If a project already contains data, the panel triggers a `ReingestConfirmation` flow, offering "choose_overwrite" or "confirm_clear" stages [frontend/src/features/superchat/superchat-panel.tsx:112-117]().

**Sources:** [frontend/src/features/superchat/superchat-panel.tsx:92-125](), [frontend/src/lib/queries/ingest.ts]()

## Task Event Integration

The SuperChat UI is "pipeline-aware," meaning it listens to the global `TaskCenter` to show progress for long-running AI jobs initiated via chat.

### Event Bus Logic
The `TaskCenterProvider` maintains an `EventBus` that broadcasts task transitions (e.g., `running`, `completed`, `failed`) [frontend/src/task-center/provider.tsx:13-15](). The SuperChat panel uses `useEventBus` to listen for these updates and display inline notifications or update the `UiSpec` status blocks [frontend/src/features/superchat/superchat-panel.tsx:60-61]().

```mermaid
sequenceDiagram
    participant B as Backend (SSE)
    participant TCP as TaskCenterProvider
    participant EB as EventBus
    participant SCP as SuperChatPanel

    B->>TCP: SSE Event: task_updated (status: completed)
    TCP->>TCP: Invalidate React Query Cache
    TCP->>EB: emit("task_updated", taskState)
    EB->>SCP: onEvent callback
    SCP->>SCP: Update Message UI / Show Toast
```
**Sources:** [frontend/src/task-center/provider.tsx:174-204](), [frontend/src/hooks/use-task-stream.ts:122-155]()

## Task Stream and SSE
For specific beat-level or ingest-level operations, the UI utilizes `useTaskStream` to establish a direct Server-Sent Events (SSE) connection to a task's progress [frontend/src/hooks/use-task-stream.ts:39-58]().

*   **Endpoint**: `/api/v1/projects/${project}/tasks/${taskType}/${episode}/stream` [frontend/src/hooks/use-task-stream.ts:117-118]().
*   **States**: The hook manages `submitting`, `queued`, `pending`, `running`, `completed`, `failed`, and `cancelled` states [frontend/src/types/task.ts:3-11]().
*   **Error Handling**: Specifically maps `INSUFFICIENT_CREDITS` (402) and `BILLING_RULE_NOT_CONFIGURED` (409) to human-readable error messages via `taskErrorMessage` [frontend/src/hooks/use-task-stream.ts:85-104]().

## UI Features

### Speech Recognition
The panel includes a speech input toggle using the `Mic` and `MicOff` icons [frontend/src/features/superchat/superchat-panel.tsx:13-14](). This integrates with browser-native or provided speech-to-text capabilities to allow hands-free prompting.

### Pinning and Approval
*   **Pinned Messages**: Users can pin critical context (like a character description or plot point) using `Pin` / `PinOff` actions [frontend/src/features/superchat/superchat-panel.tsx:17-18]().
*   **Approval Requests**: The `ApprovalRequest` type allows the AI to pause and ask for user confirmation before proceeding with expensive or destructive pipeline steps [frontend/src/features/superchat/types.ts]().

### Task Detail and Logs
When a task notification appears in chat, users can open the `TaskDetail` view, which provides:
*   **Overview**: Status badge and metadata (e.g., `provider_task_id`, `job_id`) [frontend/src/components/task-center/task-detail.tsx:172-185]().
*   **Logs**: Real-time log streaming from the backend runner [frontend/src/components/task-center/task-detail.tsx:188]().
*   **Sanitization**: The UI automatically hides absolute local file paths from the result display to maintain security and cleanliness [frontend/src/components/task-center/task-detail.tsx:110-134]().

**Sources:** [frontend/src/components/task-center/task-detail.tsx:48-74](), [frontend/src/features/superchat/superchat-panel.tsx:25-50]()

---

# Page: Hermes Skill System and DramaClaw Plugin

# Hermes Skill System and DramaClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitleaks.toml
- frontend/src/lib/queries/model-gateway.ts
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- tests/test_chat_route_prewarm.py

</details>



The Hermes Skill System provides a conversational AI framework (internally named **虾导**) that allows users to interact with the DramaClaw production pipeline through natural language. It operates via a sandboxed execution protocol that bridges the LLM with the DramaClaw API and filesystem through a specialized plugin and skill contract.

## .hermes/ Skill Framework

Hermes operates within a localized workspace directory, typically found at `state/{user}/.hermes/` [src/novelvideo/chat/hermes_workspace.py:3-5](). This workspace is materialized idempotently to ensure a consistent execution environment for the agent, including repo-pinned skill softlinks and LLM configuration [src/novelvideo/chat/hermes_workspace.py:3-9]().

### SKILL.md Contract
Every Hermes skill is governed by a `SKILL.md` file (the "contract"). This file defines the tool's purpose, the available playbooks, and the boundaries of its operation. The system uses these files to register skills into the agent's context.

### Playbook Execution
The system defines structured workflows called **Playbooks** to handle specific lifecycle stages:
*   **init**: Prepares the workspace and project context.
*   **episode**: Handles the logic for planning and generating specific episode beats.
*   **resume**: Restores session state and continues interrupted tasks.

### Workspace Initialization
The `HermesWorkspace` class manages the materialization of the agent's home. It configures the `config.yaml` using templates that route LLM requests through the DramaClaw Model Gateway [src/novelvideo/chat/hermes_workspace.py:35-51]().

**Hermes Workspace Data Flow**
Title: Hermes Workspace Initialization and Model Routing
```mermaid
graph TD
    subgraph "DramaClaw Host"
        A["Settings.db / .env"] -- "get_effective_newapi_config" --> B["Model Gateway Runtime"]
        B -- "api_key / base_url" --> C["hermes_workspace.py"]
    end

    subgraph "Hermes Sandbox (state/{user}/.hermes/)"
        C -- "materialize" --> D["config.yaml"]
        C -- "softlink" --> E[".hermes/skills/dramaclaw"]
        D -- "load" --> F["Hermes Agent (虾导)"]
    end

    F -- "OpenAI-compatible Request" --> G["NewAPI Gateway"]
    G -- "Route" --> H["AI Provider (DeepSeek/Qwen/etc)"]
```
Sources: [src/novelvideo/chat/hermes_workspace.py:133-156](), [src/novelvideo/chat/hermes_workspace.py:35-51]()

## DramaClaw Plugin Tools

The `dramaclaw` plugin is a specialized Hermes toolset that exposes DramaClaw's internal API to the agent. It is enabled by default in the workspace configuration [src/novelvideo/chat/hermes_workspace.py:57-59]().

### Security and Boundaries
To prevent unauthorized system access, the Hermes environment enforces a strict **L1 Defense** by whitelisting only safe toolsets. High-risk tools such as `bash`, `shell`, and `file_write` are explicitly disabled in the generated `config.yaml` [src/novelvideo/chat/hermes_workspace.py:65-78]().

### Pipeline-Aware Execution Protocol
The interaction between Hermes and DramaClaw follows a specific execution protocol designed for pipeline stability:

1.  **Single-Step Discipline**: The agent is encouraged to perform one pipeline action at a time (e.g., generate a script before attempting to generate audio).
2.  **Error-Stop Rules**: If a tool call returns an error from the DramaClaw API, the agent must stop and report the error to the user rather than attempting to "hallucinate" a fix or retry indefinitely.
3.  **Delivery Boundaries**: The agent can query the status of assets (sketches, renders, videos) but the actual binary delivery is handled by the `SuperChatPanel` UI via media blocks.

## Backend Implementation

The chat backend manages the lifecycle of Hermes workers and ensures they are properly "prewarmed" with project context when a user enters a project scope.

### Prewarming and Scoping
The system checks if a WebSocket connection should trigger a prewarm of the Hermes agent. Connections to a specific project scope (e.g., `ChatScope(kind="project", id="...")`) trigger prewarming, while the default "home" scope does not [tests/test_chat_route_prewarm.py:29-35]().

### Access Control and Credits
Access to the Hermes assistant is metered. Before a session starts, the system calls `require_feature_credit_balance` with the feature key `ai_assistant_chat` to verify the user has sufficient credits [tests/test_chat_route_prewarm.py:38-54]().

**Code Entity Mapping: Chat to Pipeline**
Title: Hermes Chat Route and Feature Verification
```mermaid
graph LR
    subgraph "API Layer (novelvideo.api.routes.chat)"
        WS["WebSocket Connect"] -- "scope check" --> PW["_should_prewarm_on_ws_connect"]
        WS -- "auth" --> AC["_require_ai_assistant_access"]
    end

    subgraph "Usage & Credits"
        AC -- "feature_key: ai_assistant_chat" --> UM["UsageMeter.require_feature_credit_balance"]
    end

    subgraph "Hermes Core"
        PW -- "trigger" --> HW["HermesWorkspace.materialize"]
        HW --> HS["HermesPool.spawn()"]
    end
```
Sources: [tests/test_chat_route_prewarm.py:38-54](), [src/novelvideo/chat/hermes_workspace.py:3-9]()

## Configuration and Model Integration

Hermes is unified with the DramaClaw Model Gateway. It reads its credentials from the same source as the video and image generators.

| Parameter | Source / Fallback | Code Reference |
| :--- | :--- | :--- |
| `api_key` | `settings.db` -> `NEWAPI_API_KEY` | [src/novelvideo/chat/hermes_workspace.py:100-102]() |
| `base_url` | `HERMES_MODEL_BASE_URL` -> `Effective NewAPI` | [src/novelvideo/chat/hermes_workspace.py:158-160]() |
| `model` | `HERMES_MODEL` -> `qwen-plus` | [src/novelvideo/chat/hermes_workspace.py:162-167]() |
| `context_length` | `HERMES_MODEL_CONTEXT_LENGTH` -> `131072` | [src/novelvideo/chat/hermes_workspace.py:178-188]() |

### Model Gateway Modes
The agent's connectivity depends on the `GatewayMode` configured in the system (either `official` or `custom`) [frontend/src/lib/queries/model-gateway.ts:9](). When in `custom` mode, Hermes uses the `adminBaseUrl` and specific `tokenName` generated for the user workspace [frontend/src/lib/queries/model-gateway.ts:25-29]().

Sources: [src/novelvideo/chat/hermes_workspace.py:133-156](), [frontend/src/lib/queries/model-gateway.ts:9-37](), [src/novelvideo/api/routes/model_gateway.py:42-55]()

---

# Page: Authentication, Credits, and Billing

# Authentication, Credits, and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/stores/auth-store.test.ts
- frontend/src/stores/auth-store.ts
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- src/novelvideo/ports/local/usage.py
- src/novelvideo/ports/usage.py

</details>



DramaClaw provides a unified layer for user identity and resource consumption management. In the Community Edition (CE), this layer is simplified for single-user local operation, while the architecture uses a "Port and Adapter" pattern to allow the Enterprise Edition (EE) to swap in multi-tenant authentication and real-time credit billing.

## High-Level Overview

The system bridges frontend identity state with backend resource metering through two primary mechanisms:
1.  **Authentication**: Manages session state via HttpOnly cookies and a Zustand-based frontend store.
2.  **Credit System**: Tracks consumption of AI services (LLM tokens, image generation, video rendering) via a `UsageMeter` port.

### System Interaction Diagram

The following diagram illustrates how the frontend `auth-store` interacts with backend routes and the billing ports.

**Auth and Billing Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        Store["useAuthStore (Zustand)"]
        UI["CreditCostInline / BalanceBadge"]
    end

    subgraph "Backend API (FastAPI)"
        AuthRoute["/api/v1/auth/me"]
        CreditRoute["/api/v1/model-credits/quote"]
        TaskRoute["/api/v1/projects/.../tasks"]
    end

    subgraph "Ports & Adapters"
        UsagePort["UsageMeter (Protocol)"]
        QuotePort["CreditQuotePort (Protocol)"]
        LocalMeter["NoOpUsageMeter (CE Implementation)"]
    end

    Store -- "validateSession()" --> AuthRoute
    UI -- "GET" --> CreditRoute
    CreditRoute -- "generation_credit_quote()" --> QuotePort
    TaskRoute -- "reserve_feature_start_credits()" --> UsagePort
    QuotePort -.-> LocalMeter
    UsagePort -.-> LocalMeter
```
Sources: [frontend/src/stores/auth-store.ts:69-120](), [src/novelvideo/ports/usage.py:8-132](), [src/novelvideo/api/routes/model_credits.py:12-27]()

---

## Authentication and Login

DramaClaw CE is designed for single-user environments. By default, it operates in a "no-login" mode where the user is automatically identified as `admin`. However, the infrastructure for session validation is fully present to support the EE transition.

*   **Frontend Store**: The `useAuthStore` manages `username`, `role`, and `credit_balance`. It uses `persist` middleware to keep identity in `localStorage` but treats the HttpOnly cookie as the source of truth for API requests [frontend/src/stores/auth-store.ts:69-120]().
*   **Session Validation**: The `getCurrentUser` function polls `/api/v1/auth/me` to sync the local state with the backend session. It includes a 15-second TTL to deduplicate concurrent validation requests [frontend/src/stores/auth-store.ts:40-44]().
*   **Portability**: The backend uses `get_api_user` dependency injection, allowing the authentication logic to be swapped without changing business logic routes [src/novelvideo/api/routes/chat.py:156-165]().

For details, see [Authentication and Login](#9.1).

Sources: [frontend/src/stores/auth-store.ts:1-120](), [frontend/src/__tests__/stores/auth-store.test.ts:22-188]()

---

## Credit System and Usage Metering

The credit system ensures that expensive AI operations are quoted and authorized before execution. This prevents "runaway" costs and provides users with transparency regarding resource usage.

### Credit Quote and Metering Ports
The backend defines abstract protocols for billing that are implemented differently in CE and EE:
*   **`CreditQuotePort`**: Calculates the expected cost of an operation (e.g., generating 4 images with a specific model) [src/novelvideo/ports/credit_quote.py:19-27]().
*   **`UsageMeter`**: Handles the lifecycle of a credit transaction: `reserve` → `confirm` (on success) or `refund` (on failure) [src/novelvideo/ports/usage.py:8-64]().

### Billing Logic in Tasks
When a user starts a task (like `ingest_fast`), the system calculates "billable characters" and passes this to the task runner [src/novelvideo/api/routes/ingest.py:130-173](). If credits are insufficient or a billing rule is missing, the system throws a `BillingRuleNotConfiguredError`, which the frontend intercepts to show a standardized upgrade or top-up UI.

**Code Entity Mapping**
| Concept | Code Entity (Backend) | Code Entity (Frontend) |
| :--- | :--- | :--- |
| **Balance** | `get_user_credit_balance` | `useAuthStore.credit_balance` |
| **Quote** | `generation_credit_quote` | `CreditCostInline` component |
| **Meter** | `UsageMeter` (Protocol) | N/A (Backend only) |
| **Errors** | `BillingRuleNotConfiguredError` | `billing_rule_not_configured_payload` |

For details, see [Credit System and Usage Metering](#9.2).

Sources: [src/novelvideo/ports/usage.py:1-64](), [src/novelvideo/ports/credit_quote.py:1-27](), [src/novelvideo/api/routes/model_credits.py:1-27](), [src/novelvideo/api/routes/ingest.py:161-173]()

---

## Child Pages
- [Authentication and Login](#9.1) — Details on single-user auth, Zustand store implementation, and session deduplication.
- [Credit System and Usage Metering](#9.2) — Deep dive into the `UsageMeter` lifecycle, credit quoting for different model types, and billing error handling.

---

# Page: Authentication and Login

# Authentication and Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/hooks/use-github-stars.test.ts
- frontend/src/__tests__/stores/auth-store.test.ts
- frontend/src/components/login/login-stage.tsx
- frontend/src/hooks/use-github-stars.ts
- frontend/src/lib/login-community.ts
- frontend/src/stores/auth-store.ts

</details>



DramaClaw implements a multi-layered authentication system designed to support both the Community Edition (CE) single-user experience and the Enterprise Edition (EE) multi-tenant requirements. While CE typically operates without a mandatory login by default in a local environment, the frontend architecture is built around a robust auth store and a login stage component that supports community engagement.

## Authentication Architecture

The authentication system follows a **Ports and Adapters** pattern where the frontend interacts with a standardized set of API endpoints, allowing the backend to swap implementations (e.g., simple SQLite-based auth for CE vs. OIDC/LDAP for EE) without frontend modifications [frontend/src/stores/auth-store.ts:120-132]().

### The Auth Store (`useAuthStore`)

The system state is managed via a **Zustand** store that persists key identity information (username, role) while relying on **HttpOnly Cookies** for actual credential security [frontend/src/stores/auth-store.ts:70-76]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Persistence** | Uses `zustand/middleware` with `persist` and a quota-safe storage wrapper [frontend/src/stores/auth-store.ts:4-5](). |
| **Credential Security** | `credentials: "include"` is used in all fetch calls to ensure the browser honors `Set-Cookie` headers [frontend/src/stores/auth-store.ts:80-83](). |
| **Session Validation** | Validates session via `/api/v1/auth/me` with a 15-second TTL cache to minimize network overhead [frontend/src/stores/auth-store.ts:40-44](). |
| **Concurrency** | Concurrent calls to `validateSession` or `getCurrentUser` are deduped using an in-flight promise [frontend/src/stores/auth-store.ts:131-132](). |

**Sources:** [frontend/src/stores/auth-store.ts:3-166](), [frontend/src/__tests__/stores/auth-store.test.ts:43-55]()

### Auth Flow Diagram

The following diagram illustrates the interaction between the React application, the Zustand store, and the backend authentication endpoints.

**Auth Interaction and Code Entities**
```mermaid
sequenceDiagram
    participant UI as "LoginStageContent [login-stage.tsx]"
    participant Store as "useAuthStore [auth-store.ts]"
    participant API as "Auth API [/api/v1/auth/*]"

    UI->>Store: login(username, password)
    Store->>API: POST /login (credentials: "include")
    API-->>Store: 200 OK + Set-Cookie (HttpOnly)
    Store->>Store: set({ username, role })
    Store->>Store: refreshAvatar()
    
    Note over UI, API: Periodic Session Validation
    
    UI->>Store: getCurrentUser()
    alt Cache Valid (< 15s)
        Store-->>UI: return cachedCurrentUser
    else Cache Expired
        Store->>API: GET /me
        API-->>Store: 200 OK (User Data)
        Store-->>UI: return user
    end
```
**Sources:** [frontend/src/stores/auth-store.ts:75-103](), [frontend/src/stores/auth-store.ts:120-166](), [frontend/src/components/login/login-stage.tsx:48-52]()

## Login Stage and Community Flow

The `LoginStageContent` serves as the entry point for users. In the Community Edition, this stage highlights project momentum and community-created works.

### Key Components

*   **`LoginStageContent`**: The primary layout component for the login screen, featuring a hero section and "Start" action [frontend/src/components/login/login-stage.tsx:48-185]().
*   **`CommunityShowcase`**: Displays a curated list of works generated by the DramaClaw community, defined in `loginCommunityWorks` [frontend/src/lib/login-community.ts:24-99]().
*   **`useGithubStars`**: A custom hook that fetches the star count for the `dramaclaw/dramaclaw` repository, implementing a `localStorage` fallback to handle GitHub API rate limiting (403 errors) [frontend/src/hooks/use-github-stars.ts:36-60]().

### GitHub Star Integration Logic
The `useGithubStars` hook ensures the UI remains stable even when the anonymous GitHub API (limited to 60 requests/hour/IP) rejects requests.

**Data Flow: GitHub Stars to UI**
```mermaid
graph TD
    subgraph "Local Storage Space"
        ST["STARS_STORAGE_KEY [dramaclaw.login.githubStars]"]
    end

    subgraph "Code Entity Space"
        H["useGithubStars(repo) [use-github-stars.ts]"]
        F["fetch('api.github.com/repos/...')"]
        S["setStars(count)"]
    end

    H -- "1. readStoredStars()" --> ST
    H -- "2. Trigger" --> F
    F -- "3a. Success (200)" --> S
    F -- "3b. Rate Limit (403)" --> H
    S -- "4. writeStoredStars()" --> ST
    S -- "5. Render" --> UI["LoginStageContent [login-stage.tsx]"]
```
**Sources:** [frontend/src/hooks/use-github-stars.ts:5-60](), [frontend/src/components/login/login-stage.tsx:54-57](), [frontend/src/__tests__/hooks/use-github-stars.test.ts:44-57]()

## Multi-Tenant Adapter Pattern

While CE uses a simplified flow, the `auth-store` is designed to be compatible with EE's multi-tenant features:

1.  **Avatar Handling**: The store includes a `refreshAvatar` method and `avatarUrl` state. In EE, this hits `/api/v1/account/avatar`, whereas in CE it may be a no-op or return a default [frontend/src/stores/auth-store.ts:30-36]().
2.  **Role-Based Access**: The `role` field in the `AuthState` allows the UI to conditionally render administrative features (like the Task Center or Credit Management) based on the identity returned by the `/auth/me` endpoint [frontend/src/stores/auth-store.ts:29-53]().
3.  **Network Resilience**: The `getCurrentUser` implementation distinguishes between `authFailure` (401/403) and `networkFailure` (500/502). It ensures that temporary backend unavailability during rollouts does not force a logout of local sessions [frontend/src/stores/auth-store.ts:138-150]().

**Sources:** [frontend/src/stores/auth-store.ts:138-166](), [frontend/src/__tests__/stores/auth-store.test.ts:187-190]()

---

# Page: Credit System and Usage Metering

# Credit System and Usage Metering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/layout/credit-balance-badge.test.tsx
- frontend/src/components/layout/credit-balance-badge.tsx
- frontend/src/lib/queries/generation-credit-cost.ts
- frontend/src/lib/queries/ingest.ts
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- src/novelvideo/ports/local/usage.py
- src/novelvideo/ports/usage.py
- src/novelvideo/shared/billing_errors.py

</details>



The Credit System provides a unified interface for tracking and charging for AI resource consumption across the DramaClaw platform. It implements a three-stage lifecycle for credit transactions—**Reserve**, **Confirm**, and **Refund**—ensuring that users have sufficient balance before starting long-running or expensive generation tasks.

## System Architecture and Ports

The credit system is built using the Ports and Adapters pattern, allowing the core business logic to remain agnostic of the specific billing backend (e.g., local SQLite in Community Edition vs. a distributed billing service in Enterprise Edition).

### Key Ports

1.  **`UsageMeter`**: The primary interface for performing credit operations like reservations and balance checks [src/novelvideo/ports/usage.py:8-131]().
2.  **`CreditQuotePort`**: Provides estimated costs for specific operations (e.g., generating an image with a specific model and resolution) [src/novelvideo/ports/credit_quote.py:19-27]().

### Implementation Variants

*   **Community Edition (CE)**: Uses `NoOpUsageMeter` [src/novelvideo/ports/local/usage.py:13-170]() and `LocalCreditQuote` [src/novelvideo/ports/local/credit_quote.py:8-17](). These implementations return zero costs and always permit operations, as CE is typically single-user and non-billable.
*   **Enterprise Edition (EE)**: Plugs in real implementations that interact with a centralized billing database and enforcement engine.

### Data Flow: Credit Reservation Lifecycle

The following diagram illustrates how a generation task (e.g., video generation) interacts with the `UsageMeter`.

```mermaid
sequenceDiagram
    participant T as Task Runner
    participant M as UsageMeter
    participant B as Billing Backend
    participant AI as AI Provider

    T->>M: reserve_feature_start_credits(feature_key, ...)
    M->>B: Check Balance & Lock Credits
    B-->>M: Reservation ID
    M-->>T: Reservation ID

    alt Success
        T->>AI: Execute Generation
        AI-->>T: Result
        T->>M: confirm_feature_credit_reservation(Reservation ID)
        M->>B: Finalize Charge
    else Failure / Cancellation
        T->>M: refund_feature_credit_reservation(Reservation ID)
        M->>B: Release Locked Credits
    end
```
**Sources:** [src/novelvideo/ports/usage.py:28-64](), [src/novelvideo/ports/local/usage.py:35-89]()

---

## Credit Quote and Cost Calculation

Before a user initiates a task, the frontend often displays an estimated cost using the `CreditQuote` system.

### `CreditQuote` Data Structure
The `CreditQuote` object contains the total cost and metadata about the unit of measurement (e.g., "call", "token", "character") [src/novelvideo/ports/credit_quote.py:9-16]().

### API Route: `/api/v1/generation-credit-cost`
This endpoint resolves costs for various "kinds" of operations [src/novelvideo/api/routes/model_credits.py:14-25]():
*   `model`: Standard LLM or Image generation calls.
*   `video_backend`: Video generation via specific providers (Seedance, Wan2.6, etc.) [src/novelvideo/api/routes/model_credits.py:149-207]().
*   `fixed_image`: Specific pipeline steps like `scene_master` or `prop_reference` [src/novelvideo/api/routes/model_credits.py:110-127]().
*   `feature`: Higher-level features like Story Scripting or Ingest.

### Logic Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Frontend Components"
        CCB["CreditBalanceBadge"]
        CCI["CreditCostInline"]
    end

    subgraph "API Layer"
        R_MCC["/api/v1/generation-credit-cost"]
        R_ING["/api/v1/projects/.../ingest/start"]
    end

    subgraph "Port Layer (Backend)"
        CQ["CreditQuotePort"]
        UM["UsageMeter"]
    end

    CCB -- "useCurrentUser" --> UM
    CCI -- "useGenerationCreditCost" --> R_MCC
    R_MCC -- "generation_credit_quote" --> CQ
    R_ING -- "enqueue_project_task" --> UM
```
**Sources:** [frontend/src/components/layout/credit-balance-badge.tsx:21-67](), [src/novelvideo/api/routes/model_credits.py:7-12](), [src/novelvideo/api/routes/ingest.py:108-185](), [src/novelvideo/ports/usage.py:8-131]()

---

## Error Handling: Billing Rules and Balance

DramaClaw uses a specific taxonomy of errors to communicate billing issues from the backend to the UI.

### Key Error Classes
*   **`InsufficientCreditsError`**: Raised when a user's balance is lower than the required reservation [src/novelvideo/shared/billing_errors.py:14-24]().
*   **`BillingRuleNotConfiguredError`**: Raised when an action is billable but the administrator has not defined a price for it [src/novelvideo/shared/billing_errors.py:37-46]().

### Frontend Integration
The `useGenerationCreditCost` hook specifically checks for `BillingRuleNotConfiguredError` to prevent unnecessary retries when a rule is missing [frontend/src/lib/queries/generation-credit-cost.ts:87-88]().

---

## UI Components

### Credit Balance Badge
The `CreditBalanceBadge` displays the user's current balance in the application header. It is hidden in Community Edition (`isCeRuntime`) [frontend/src/components/layout/credit-balance-badge.tsx:24-31]().

*   **File**: `frontend/src/components/layout/credit-balance-badge.tsx` [frontend/src/components/layout/credit-balance-badge.tsx:21-67]()
*   **Logic**: It uses the `useCurrentUser` query to fetch `credit_balance` and formats it using `Intl.NumberFormat` [frontend/src/components/layout/credit-balance-badge.tsx:17-19]().

### Usage Metering in Ingest
During the novel ingestion process, the system calculates "billable characters" before starting the task [src/novelvideo/api/routes/ingest.py:131-146](). This value is passed into the task payload to allow the backend to charge based on the manuscript size [src/novelvideo/api/routes/ingest.py:169-172]().

| Operation | Billing Metric | Code Reference |
| :--- | :--- | :--- |
| **Novel Ingest** | `billable_chars` | [src/novelvideo/api/chapter_preview.py:51]() |
| **LLM Call** | Tokens | [src/novelvideo/ports/usage.py:122-131]() |
| **Image/Video** | Per Call / Item | [src/novelvideo/ports/usage.py:14-25]() |

**Sources:** [src/novelvideo/api/routes/ingest.py:131-172](), [src/novelvideo/shared/billing_errors.py:7-11](), [frontend/src/lib/queries/generation-credit-cost.ts:45-91]()

---

# Page: Frontend Application Shell

# Frontend Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/brand/dclogo.png
- frontend/src/__tests__/components/layout/header.test.tsx
- frontend/src/__tests__/lib/chunk-load-recovery.test.ts
- frontend/src/__tests__/lib/dom-reconciliation-guard.test.ts
- frontend/src/__tests__/lib/reset-region-state.test.ts
- frontend/src/components/layout/header.tsx
- frontend/src/i18n/index.ts
- frontend/src/lib/api.ts
- frontend/src/lib/dom-reconciliation-guard.ts
- frontend/src/lib/query-keys.ts
- frontend/src/lib/reset-region-state.ts
- frontend/src/main.tsx

</details>



The DramaClaw frontend is a React-based Single Page Application (SPA) designed for high-performance creative workflows. It serves as the primary interface for managing the novel-to-video production pipeline, the Freezone infinite canvas, and the Director World 3D scene builder.

## Application Bootstrap and Entry Point

The application entry point is [frontend/src/main.tsx:1-125](), which initializes the core services before rendering the React tree. The bootstrap process follows a strict sequence to ensure configuration is available to all components.

1.  **Config Loading**: Asynchronously loads cluster and runtime configurations via `loadClusterConfig` and `loadRuntimeConfig` [frontend/src/main.tsx:108-108]().
2.  **Service Wiring**: Injects the `QueryClient` into the API module to allow the network layer to trigger cache purges [frontend/src/main.tsx:91-91]().
3.  **Safety Guards**: Installs the `DomReconciliationGuard` to prevent crashes caused by browser translation plugins [frontend/src/main.tsx:95-95]().
4.  **Rendering**: Wraps the application in `QueryClientProvider`, `ThemeProvider`, and the `AppRouterShell` [frontend/src/main.tsx:114-119]().

### Component Hierarchy and Providers

The shell utilizes several providers to manage global state and UI behavior:

| Provider | Purpose |
| :--- | :--- |
| `QueryClientProvider` | Manages server state and caching via TanStack Query [frontend/src/main.tsx:114-114](). |
| `ThemeProvider` | Handles dark/light mode and CSS variable injection [frontend/src/main.tsx:115-115](). |
| `RouterProvider` | Manages client-side routing and prefetching [frontend/src/main.tsx:101-101](). |
| `ThemedToaster` | Global notification system using `sonner` [frontend/src/main.tsx:68-87](). |

**Sources:** [frontend/src/main.tsx:1-125]()

---

## Routing and State Management

The application uses **TanStack Router** for type-safe routing. The route tree is defined in `routeTree.gen` and supports preloading "on intent" (hover/focus) to ensure instant navigation [frontend/src/main.tsx:41-54]().

### Global State Purging
A critical aspect of the shell is its ability to handle session transitions (logout or region switching). The system implements a "full purge" strategy to prevent data leakage between users or project regions.
*   **`resetRegionState`**: Clears all region-scoped data, including the `QueryClient` cache and specific `localStorage` keys starting with `supertale-` or `st.episode.` [frontend/src/lib/reset-region-state.ts:60-62]().
*   **`resetUserSessionState`**: Used during logout; similar to a region reset but preserves the selected region ID so users aren't forced to re-pick it [frontend/src/lib/reset-region-state.ts:73-75]().

For details on route structure and Zustand store implementation, see [Routing, API Client, and State Management](#10.1).

**Sources:** [frontend/src/main.tsx:41-60](), [frontend/src/lib/reset-region-state.ts:1-76]()

---

## API Client Layer

The frontend communicates with the backend using a specialized `ky` instance named `api` [frontend/src/lib/api.ts:29-114]().

### Key Features
*   **Credentials**: Set to `include` to support HttpOnly cookie-based authentication (`st_session`) [frontend/src/lib/api.ts:31-31]().
*   **Request Interceptors**: Automatically attaches a `regionAbortController` signal to every request, allowing the UI to cancel all in-flight requests if the user switches regions [frontend/src/lib/api.ts:36-60]().
*   **Response Interceptors**:
    *   **400 `no_region`**: Triggers a full state purge and redirects to `/login` if the region cookie is invalid [frontend/src/lib/api.ts:63-96]().
    *   **401 Unauthorized**: Clears the auth store and redirects to `/login` [frontend/src/lib/api.ts:97-111]().

**Sources:** [frontend/src/lib/api.ts:1-114]()

---

## Application Header

The `Header` component [frontend/src/components/layout/header.tsx:48-191]() acts as the primary navigation and status hub.

### Integrated Systems
*   **Account Panel**: Displays the current username and avatar. In environments where `authRequired()` is true, it provides a logout action that invokes `handleLogout` to purge caches [frontend/src/components/layout/header.tsx:72-75]().
*   **Internationalization**: A language switcher allows toggling between English (`en`) and Chinese (`zh`) [frontend/src/components/layout/header.tsx:187-190]().
*   **Credit Balance**: Displays the `CreditBalanceBadge` for usage metering [frontend/src/components/layout/header.tsx:27-27]().
*   **Notifications**: Integrates the `NotificationDrawer` and release update nudges [frontend/src/components/layout/header.tsx:28-29]().
*   **Settings**: A `SettingsDialog` is available, with a warning bubble that appears if the Model Gateway is not configured [frontend/src/components/layout/header.tsx:96-105]().

**Sources:** [frontend/src/components/layout/header.tsx:1-191]()

---

## System Resilience: DOM Reconciliation Guard

DramaClaw implements a unique `installDomReconciliationGuard` to handle errors caused by external DOM mutations (e.g., Chrome/Edge "Translate this page" features).

### The Problem
Translation plugins often wrap text nodes in `<font>` tags. When React attempts to update or remove these nodes, it finds the `parentNode` has changed, throwing a `NotFoundError` that crashes the entire SPA [frontend/src/lib/dom-reconciliation-guard.ts:4-9]().

### The Solution
The guard patches `Node.prototype.removeChild` and `Node.prototype.insertBefore` to check if the child's parent matches the current context. If they mismatch, the operation is skipped or downgraded to an append, preventing the crash [frontend/src/lib/dom-reconciliation-guard.ts:24-54]().

**Sources:** [frontend/src/lib/dom-reconciliation-guard.ts:1-60](), [frontend/src/__tests__/lib/dom-reconciliation-guard.test.ts:26-41]()

---

## Architectural Mapping

### Shell Initialization Flow
This diagram shows how the application bootstraps from the entry point to a fully functional shell.

```mermaid
graph TD
    subgraph "Entry Space (main.tsx)"
        START["bootstrap()"] --> CFG["loadRuntimeConfig()"]
        CFG --> GUARD["installDomReconciliationGuard()"]
        GUARD --> ROUTER["setAppRouter(router)"]
        ROUTER --> RENDER["root.render()"]
    end

    subgraph "Provider Space"
        RENDER --> QCP["QueryClientProvider"]
        QCP --> TP["ThemeProvider"]
        TP --> ARS["AppRouterShell"]
    end

    subgraph "Code Entities"
        ARS -- "uses" --> TSR["TanStack Router"]
        ARS -- "renders" --> HDR["Header Component"]
        HDR -- "accesses" --> AUTH["useAuthStore"]
        HDR -- "accesses" --> APP["useAppStore"]
    end
```
**Sources:** [frontend/src/main.tsx:107-122](), [frontend/src/components/layout/header.tsx:67-82]()

### State Purge and Reset Logic
Associates the reset functions with the specific storage entities they clear.

```mermaid
graph LR
    subgraph "Logic"
        RRS["resetRegionState()"]
        RUSS["resetUserSessionState()"]
    end

    subgraph "Code Entity Space (Stores)"
        AS["useAuthStore"]
        EWS["useEpisodeWorkbenchStore"]
        TC["useTaskCenterStore"]
        QC["QueryClient Cache"]
    end

    subgraph "Browser Space"
        LS["localStorage (supertale-*)"]
        CK["Region Cookie"]
    end

    RRS --> AS
    RRS --> EWS
    RRS --> TC
    RRS --> QC
    RRS --> LS
    RRS --> CK

    RUSS --> AS
    RUSS --> QC
    RUSS --> LS
    RUSS -- "EXCLUDES" --> CK
```
**Sources:** [frontend/src/lib/reset-region-state.ts:34-76](), [frontend/src/lib/api.ts:73-93]()

---

## Child Pages

*   [Routing, API Client, and State Management](#10.1)
    Details on TanStack Router configurations, the `api` client hooks, and Zustand store definitions for auth and workbench state.
*   [Internationalization and Localization](#10.2)
    Explains the `i18next` setup, translation file structure, and how the frontend maps backend task types to localized strings.

---

# Page: Routing, API Client, and State Management

# Routing, API Client, and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/api/client.test.ts
- frontend/src/__tests__/components/episode/beat-workbench/action-panel.test.tsx
- frontend/src/__tests__/lib/dom-reconciliation-guard.test.ts
- frontend/src/__tests__/lib/url-params.test.ts
- frontend/src/components/GlobalErrorDialog.tsx
- frontend/src/components/episode/beat-workbench/single-beat-panel.tsx
- frontend/src/features/freezone/FreezoneShell.tsx
- frontend/src/features/freezone/openPresetProjection.ts
- frontend/src/lib/api-errors.ts
- frontend/src/lib/app-router.ts
- frontend/src/lib/dom-reconciliation-guard.ts
- frontend/src/lib/url-params.ts
- frontend/src/main.tsx
- frontend/src/routes/_app/projects.$project/freezone.lazy.tsx
- frontend/src/stores/episode-workbench-store.ts

</details>



This page details the frontend infrastructure of DramaClaw, covering the navigation system, the robust API communication layer with error classification, and the state management strategies used for application data and persistence.

## 1. Routing and Application Shell

DramaClaw uses **TanStack Router** for type-safe routing and navigation. The application is structured as a Single Page Application (SPA) where the router manages the lifecycle of components based on the URL.

### 1.1. Router Configuration
The router is initialized in the application entry point with preloading enabled for instant navigation [frontend/src/main.tsx:41-54](). A singleton router instance is registered via `setAppRouter` to allow non-hook modules (like URL utility functions) to trigger navigations without bypassing the router's internal state [frontend/src/main.tsx:60]().

### 1.2. Route Structure
The application follows a nested layout structure defined in `routeTree.gen`. Key route segments include:
*   **_app Layout**: The primary authenticated wrapper.
*   **Project-Scoped Routes**: Routes under `/projects/$project/` which isolate data context for specific creative works (e.g., `/episodes`, `/freezone`, `/characters`).
*   **Freezone Route**: A specialized route that manages its own `?canvas` search parameter to handle the infinite canvas state [frontend/src/routes/_app/projects.$project/freezone.lazy.tsx:108-110]().

### 1.3. DOM Reconciliation Guard
To prevent application crashes caused by browser translation plugins (which modify the DOM and cause React's `removeChild` to fail), DramaClaw implements a "Dom Reconciliation Guard" [frontend/src/lib/dom-reconciliation-guard.ts:18-55](). This patch intercepts `Node.prototype.removeChild` and `Node.prototype.insertBefore` to silently handle cases where a node's parent has been changed by an external force [frontend/src/main.tsx:95]().

**Sources:**
*   [frontend/src/main.tsx:41-66]()
*   [frontend/src/lib/dom-reconciliation-guard.ts:1-55]()
*   [frontend/src/routes/_app/projects.$project/freezone.lazy.tsx:108-110]()

---

## 2. API Client and Error Handling

The API layer is built on top of `ky`, providing a functional wrapper for HTTP requests with integrated error classification.

### 2.1. apiCall and apiClient
The `apiCall` function serves as the central interface for backend communication. It handles JSON serialization, header management, and response parsing [frontend/src/lib/api-errors.ts:165-180]().

### 2.2. API Error Classification
DramaClaw classifies backend errors into specific classes to drive UI behavior:

| Error Class | HTTP Status | Description |
| :--- | :--- | :--- |
| `ProjectQueueLimitError` | 429 | Thrown when project or user task concurrency limits are reached [frontend/src/lib/api-errors.ts:6-20](). |
| `InsufficientCreditsError` | 402 | Thrown when the account balance is too low for the requested operation [frontend/src/lib/api-errors.ts:33-42](). |
| `BillingRuleNotConfiguredError` | 409/402 | Occurs if a specific feature lacks a defined credit cost [frontend/src/lib/api-errors.ts:44-53](). |
| `BackendStatusError` | Generic | Standard wrapper for other non-200 responses [frontend/src/lib/api-errors.ts:22-31](). |

### 2.3. Gateway Error Logic
For AI generation tasks, the system distinguishes between **Real Throttling** (Upstream 429) and **Policy Rejections** (e.g., a "low quality" filter skip) [frontend/src/lib/api-errors.ts:195-211](). This prevents misleading "Try again later" messages when a prompt is actually violating a content policy.

**Sources:**
*   [frontend/src/lib/api-errors.ts:6-180]()
*   [frontend/src/__tests__/api/client.test.ts:19-112]()

---

## 3. State Management (Zustand)

DramaClaw utilizes **Zustand** for lightweight, performant state management, often combined with persistence to `localStorage`.

### 3.1. Auth Store (`useAuthStore`)
Manages the current user session, username, and authentication state. It is used globally to scope personal assets like Freezone canvases [frontend/src/routes/_app/projects.$project/freezone.lazy.tsx:21]().

### 3.2. Episode Workbench Store (`useEpisodeWorkbenchStore`)
This store tracks the complex UI state of the video production pipeline. It persists the following per project/episode scope [frontend/src/stores/episode-workbench-store.ts:53-73]():
*   **Beat Selection**: Which beat (shot) is currently being edited.
*   **Action Panel State**: Which accordion sections (Text, Sketch, Render, etc.) are expanded [frontend/src/stores/episode-workbench-store.ts:31-33]().
*   **View Toggles**: Visibility of different preview layers.

### 3.3. Persistence and Quota Safety
The stores use `quotaSafeStateStorage` to wrap `localStorage`. This prevents application failure if `localStorage` is full, ensuring that critical state remains functional even if persistence fails [frontend/src/stores/episode-workbench-store.ts:211]().

**Sources:**
*   [frontend/src/stores/episode-workbench-store.ts:1-211]()
*   [frontend/src/components/episode/beat-workbench/single-beat-panel.tsx:47-50]()

---

## 4. System Interaction Diagrams

### 4.1. Data Flow: API Request to Error UI
This diagram illustrates how a backend error is transformed from a raw HTTP response into a user-facing notification.

```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant API as "apiCall (client.ts)"
    participant ERR as "errorFromBackendBody (api-errors.ts)"
    participant TOAST as "Sonner Toaster"

    UI->>API: POST /projects/demo/gen
    API->>API: fetch()
    Note right of API: Backend returns 429
    API->>ERR: classify(status, body)
    ERR-->>API: return ProjectQueueLimitError
    API-->>UI: throw Error
    UI->>TOAST: toast.error(message)
```
**Sources:**
*   [frontend/src/lib/api-errors.ts:74-145]()
*   [frontend/src/__tests__/api/client.test.ts:32-70]()

### 4.2. Routing and State Synchronization
This diagram shows the relationship between the URL, TanStack Router, and the Workbench state.

```mermaid
graph TD
    subgraph "URL Space"
        URL["window.location"]
        PARAMS["?canvas=user_id:default"]
    end

    subgraph "Code Entity Space"
        R["router (main.tsx)"]
        S["useEpisodeWorkbenchStore (episode-workbench-store.ts)"]
        G["installDomReconciliationGuard (dom-reconciliation-guard.ts)"]
    end

    URL --> R
    R -- "navigate()" --> URL
    S -- "persist to localStorage" --> S
    G -- "patches" --> DOM["Browser DOM"]
    
    R -- "selects scope" --> S
    S -- "updates UI" --> UI["SingleBeatPanel.tsx"]
```
**Sources:**
*   [frontend/src/main.tsx:41-60]()
*   [frontend/src/lib/dom-reconciliation-guard.ts:23-55]()
*   [frontend/src/stores/episode-workbench-store.ts:156-207]()
*   [frontend/src/lib/app-router.ts:1-10]()

---

# Page: Internationalization and Localization

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/i18n/index.ts
- frontend/src/routes/_app/projects.$project/ingest.tsx

</details>



The Internationalization (i18n) and Localization (l10n) layer in DramaClaw provides a bilingual (English and Chinese) interface that extends beyond simple UI labels. The translation files serve as the system's "state-machine vocabulary," mapping technical backend concepts—such as task types, pipeline stages, and asset categories—to human-readable strings.

## Implementation Architecture

The frontend uses `react-i18next` as the core framework, supported by `i18next-http-backend` for loading static translation files and `i18next-browser-languagedetector` for automatic locale resolution [frontend/src/i18n/index.ts:3-6]().

### Language Resolution Logic
The system supports `zh` (Chinese) and `en` (English), with English serving as the fallback language [frontend/src/i18n/index.ts:10-15](). Locale detection follows a strict priority order:
1. **Query String**: `?lng=...`
2. **LocalStorage**: Persisted user preference.
3. **Navigator**: Browser/OS language settings [frontend/src/i18n/index.ts:31-38]().

To prevent stale translations after system updates, the `loadPath` for JSON files is appended with the current `APP_VERSION` to bust browser/CDN caches [frontend/src/i18n/index.ts:43]().

### State Synchronization
The i18n state is synchronized with the global `app-store` (Zustand) and the DOM's `lang` attribute to ensure the UI, language switchers, and accessibility tags remain in lockstep [frontend/src/i18n/index.ts:55-70]().

## Natural Language to Code Entity Mapping

The localization system acts as a bridge between the user's conceptual understanding of the pipeline and the underlying code identifiers.

### Diagram: Localization Bridge (Task & Config Space)
This diagram illustrates how a user-facing label in the UI maps through i18n keys to specific backend configurations and task types.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        Label["'Chinese Period Drama' (Visual Style)"]
        TaskStatus["'Running · Ingesting' (Companion Bubble)"]
    end

    subgraph "i18n Translation Layer"
        KeyStyle["ingest.visualStyles.chinesePeriodDrama"]
        KeyTask["myBuddy.taskRunning"]
    end

    subgraph "Code Entity Space (Backend/Logic)"
        ValStyle["chinese_period_drama"]
        TaskType["ingest_fast"]
        ProjectConfig["ProjectConfig.visual_style"]
    end

    Label --> KeyStyle
    KeyStyle --> ValStyle
    ValStyle --> ProjectConfig
    
    TaskStatus --> KeyTask
    KeyTask --> TaskType
```
Sources: [frontend/src/routes/_app/projects.$project/ingest.tsx:87-91](), [frontend/public/locales/en/translation.json:66-68]()

## Translation Data Structures

The system maintains two primary JSON files: `en/translation.json` and `zh/translation.json`. These files categorize strings into functional domains.

### Core Domains in translation.json

| Domain | Purpose | Key Example |
| :--- | :--- | :--- |
| `app` | Global application shell and update alerts | `app.updateRequired.title` |
| `ingest` | Novel upload, project settings, and pipeline templates | `ingest.projectTypes.drama` |
| `myBuddy` | Status reporting for the "Companion" (Petdex) system | `myBuddy.bubbles.running.working` |
| `notifications` | System alerts and version upgrade prompts | `notifications.upgrade.title` |
| `header` | Account settings and language switching | `header.account.selectLanguage` |

Sources: [frontend/public/locales/en/translation.json:2-63](), [frontend/public/locales/zh/translation.json:2-63]()

### Task Vocabulary and State Machine
The `myBuddy` section is particularly critical as it provides the vocabulary for the system's asynchronous task state machine. When a backend task (e.g., `ingest_fast`) is executing, the `useTaskStream` hook triggers UI updates that pull from the `bubbles` namespace.

```mermaid
sequenceDiagram
    participant B as Backend Task
    participant S as SSE Stream
    participant H as useTaskStream Hook
    participant I as i18next
    participant U as Companion UI

    B->>S: Emit status: "running"
    S->>H: Update Task State
    H->>I: t("myBuddy.bubbles.running.onIt")
    I-->>U: "这单我接了。" (zh) / "I'm on it." (en)
```
Sources: [frontend/src/routes/_app/projects.$project/ingest.tsx:38](), [frontend/public/locales/zh/translation.json:191-202]()

## Integration in Components

Components utilize the `useTranslation` hook to access localized strings. In complex forms, such as the Ingest page, options are defined as objects containing both the technical value (sent to the API) and an i18n key (rendered for the user).

### Example: Project Settings Mapping
The `VISUAL_STYLE_OPTIONS` array maps internal strings like `chinese_period_drama` to the translation key `ingest.visualStyles.chinesePeriodDrama` [frontend/src/routes/_app/projects.$project/ingest.tsx:87-106]().

### Usage in Code
```typescript
// From frontend/src/routes/_app/projects.$project/ingest.tsx
const { t } = useTranslation();

// Rendering a selection option
{VISUAL_STYLE_OPTIONS.map((opt) => (
  <SelectItem key={opt.value} value={opt.value}>
    {t(opt.labelKey)}
  </SelectItem>
))}
```
Sources: [frontend/src/routes/_app/projects.$project/ingest.tsx:5-92]()

## Legacy and Defaults Handling
The localization layer also manages legacy configuration defaults. For example, when an older project configuration uses legacy strings (e.g., `post_apocalyptic`), the `normalizeLegacyDefaults` function ensures these are mapped correctly to the current i18n-supported options before the UI renders [frontend/src/routes/_app/projects.$project/ingest.tsx:145-165]().

Sources:
- `frontend/src/i18n/index.ts`
- `frontend/public/locales/en/translation.json`
- `frontend/public/locales/zh/translation.json`
- `frontend/src/routes/_app/projects.$project/ingest.tsx`

---

# Page: Release Management and Notifications

# Release Management and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/reference/environment-variables.md
- docs/releasing.md
- docs/zh/reference/environment-variables.md
- frontend/src/__tests__/components/notifications/notification-drawer.test.tsx
- frontend/src/__tests__/features/version-update/VersionUpdateDialog.test.tsx
- frontend/src/__tests__/lib/queries/release-notifications.test.tsx
- frontend/src/__tests__/lib/release-notification-state.test.ts
- frontend/src/components/notifications/notification-drawer.tsx
- frontend/src/features/version-update/VersionUpdateDialog.tsx
- pyproject.toml
- src/novelvideo/api/routes/release_notifications.py
- src/novelvideo/ports/local/release_feed.py
- src/novelvideo/ports/release_feed.py
- src/novelvideo/release-notes.md
- src/novelvideo/release_notes.py
- tests/test_release_feed.py
- uv.lock

</details>



The DramaClaw release pipeline ensures that versioning is synchronized across the system and that users are notified of updates through a bilingual notification system. It utilizes a Single Source of Truth (SSOT) for versioning and a structured release notes format to drive both in-app "What's New" dialogs and update alerts.

## Versioning and Single Source of Truth

DramaClaw uses `pyproject.toml` as the authoritative source for the system version [pyproject.toml:7-7](). To maintain consistency, the version is not manually duplicated in `__init__.py` files [tests/test_release_feed.py:119-119](). 

The release process requires the version in `pyproject.toml` to match the version marker in the `src/novelvideo/release-notes.md` front-matter [docs/releasing.md:9-10](). Automated tests enforce this alignment to prevent mismatched releases [tests/test_release_feed.py:64-75]().

## Release Notes Format

Release notes are stored in `src/novelvideo/release-notes.md`. This file uses a specific structure that includes YAML front-matter and Markdown sections for bilingual highlights.

### Front-matter Fields
| Field | Description |
|---|---|
| `version` | Must match the current project version [docs/releasing.md:36-36](). |
| `attention` | Priority level: `low`, `medium`, or `high`. Only `medium` and `high` trigger the notification "red dot" for existing users [docs/releasing.md:98-98](). |

### Bilingual Highlights
The parser specifically looks for `## User-facing Highlights (zh)` and `## User-facing Highlights (en)` sections [docs/releasing.md:102-102](). Each section must contain at least one bullet point using the format `- **Title**: Description` [docs/releasing.md:103-103]().

**Data Flow: Release Note Parsing**

```mermaid
graph TD
    A["release-notes.md"] --> B["release_notes.py:parse()"]
    B --> C{"Locale Selection"}
    C -- "zh" --> D["Chinese Highlights"]
    C -- "en" --> E["English Highlights"]
    D --> F["ReleaseItem Objects"]
    E --> F
    F --> G["ReleaseFeed Port"]
```
Sources: [src/novelvideo/release_notes.py](), [docs/releasing.md:100-107]()

## ReleaseFeed Port and Adapters

The system uses a Port/Adapter pattern to aggregate release information from local files and remote GitHub metadata.

### Implementation Details
- **Port**: `ReleaseFeed` defines the interface for fetching current and latest release data [src/novelvideo/ports/release_feed.py]().
- **Adapter**: `LocalReleaseFeed` implements the logic. It reads the packaged `release-notes.md` for current version details and optionally fetches the GitHub `releases/latest` API to check for updates [src/novelvideo/ports/local/release_feed.py]().
- **Caching**: GitHub API failures are cached (negative caching) to prevent repeated timeouts in offline environments [tests/test_release_feed.py:163-164]().

**System Logic: Release Information Retrieval**

```mermaid
sequenceDiagram
    participant API as "api/routes/release_notifications.py"
    participant Port as "LocalReleaseFeed"
    participant File as "release-notes.md"
    participant GH as "GitHub API"

    API->>Port: current(locale)
    Port->>File: Read local highlights
    alt RELEASE_NOTIFICATIONS_ENABLED is true
        Port->>GH: GET /releases/latest
        GH-->>Port: Latest tag & URL
    else Disabled
        Port-->>Port: Skip update check
    end
    Port-->>API: Combined ReleaseFeed object
```
Sources: [src/novelvideo/ports/local/release_feed.py](), [src/novelvideo/api/routes/release_notifications.py](), [docs/releasing.md:117-118]()

## Release Notification API

The backend exposes a single endpoint for the frontend to consume release data:
`GET /api/v1/release-notifications` [src/novelvideo/api/routes/release_notifications.py]().

This endpoint returns:
- `source`: Indication of where the data came from (e.g., `local_file+github`) [tests/test_release_feed.py:202-210]().
- `current_items`: Parsed highlights for the running version [tests/test_release_feed.py:157-157]().
- `update_available`: Boolean indicating if a newer version exists on GitHub [tests/test_release_feed.py:214-214]().
- `attention`: The priority level from the latest release [docs/releasing.md:98-98]().

## UI Components and State

The frontend manages release visibility using two primary mechanisms: the `VersionUpdateDialog` and the `NotificationDrawer`.

### VersionUpdateDialog
This dialog automatically appears once per version after a user upgrades [docs/releasing.md:111-111](). It displays the "What's New" highlights from the local release notes.
- **Persistence**: The "seen" status is stored in `localStorage` using the key `dramaclaw:release-seen:vX.Y.Z` [frontend/src/__tests__/features/version-update/VersionUpdateDialog.test.tsx:102-102]().

### NotificationDrawer
The "bell" icon in the header opens the `NotificationDrawer` [frontend/src/components/notifications/notification-drawer.tsx:109-114]().
- **Upgrade Nudge**: If `update_available` is true and `attention` is medium/high, a red dot appears [docs/releasing.md:110-110]().
- **Version Skipping**: Users can choose to skip a specific version, which stores the preference in `localStorage` to suppress further alerts for that specific tag [frontend/src/__tests__/components/notifications/notification-drawer.test.tsx:92-92]().

### Local State Keys
| Key | Purpose |
|---|---|
| `dramaclaw:release-seen:[tag]` | Tracks if the "What's New" dialog was shown for this version [frontend/src/__tests__/lib/release-notification-state.test.ts:45-45](). |
| `dramaclaw:release-upgrade:[tag]` | Tracks if the user has seen or skipped an upgrade notification [frontend/src/__tests__/lib/release-notification-state.test.ts:46-46](). |
| `RELEASE_NOTIFICATIONS_MUTED` | Global mute for all release-related UI popups [frontend/src/__tests__/lib/release-notification-state.test.ts:87-89](). |

Sources: [frontend/src/components/notifications/notification-drawer.tsx](), [frontend/src/features/version-update/VersionUpdateDialog.tsx](), [frontend/src/__tests__/lib/release-notification-state.test.ts]()

---

# Page: Infrastructure, CI/CD, and Compliance

# Infrastructure, CI/CD, and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/dependency-review.yml
- .github/workflows/release-images.yml
- SECURITY.md
- frontend/src/features/canvas/domain/lastVideoModel.ts
- frontend/src/features/canvas/domain/nodeRegistry.ts
- frontend/src/features/canvas/ui/ProviderModelPicker.tsx
- sbom.spdx.json
- scripts/check_dependency_licenses.py
- tests/test_dependency_license_gate.py

</details>



This section provides an overview of the DramaClaw infrastructure, including its containerization strategy, automated delivery pipelines, and rigorous compliance framework. The project emphasizes "Port Closure" and "Dependency Hygiene" to ensure that the Community Edition (CE) remains a self-contained, secure, and legally compliant environment for local AI-driven video production.

### System Infrastructure Overview

DramaClaw is distributed primarily as a multi-container Docker application. The architecture separates the Python-based backend service from the React-based frontend, orchestrated via Nginx and Docker Compose.

*   **Backend Image:** A unified Python environment managed by `uv`, containing the FastAPI application, task runners, and AI agent logic [pyproject.toml:1-50]().
*   **Frontend Image:** A static build of the React SPA served via Nginx, with environment-aware routing [frontend/Dockerfile:1-30]().
*   **Sandbox Security:** Critical binaries used by the Codex Bridge are wrapped in sandboxed environments to prevent arbitrary code execution during document parsing or asset processing.

For a deep dive into container layouts and volume management, see **[Docker and Deployment](#12.1)**.

---

### CI/CD and Compliance Framework

The project utilizes GitHub Actions for continuous integration, focusing on three pillars: functional correctness, dependency security, and license compliance.

#### Automated Workflows
The CI pipeline (`ci.yml`) enforces a "Port Closure" rule, ensuring that in `ST_EDITION=ce` mode, all system ports are satisfied by local adapters rather than external enterprise services [.github/workflows/ci.yml:28-31]().

| Workflow | Purpose | Key Tools |
| :--- | :--- | :--- |
| `ci.yml` | Linting, Port Closure check, and Pytest suite [.github/workflows/ci.yml:1-40]() | `uv`, `ruff`, `pytest` |
| `release-images.yml` | Multi-arch (amd64/arm64) Docker builds [.github/workflows/release-images.yml:47-85]() | `buildx`, `Docker Hub` |
| `dependency-review.yml` | Scans PRs for prohibited licenses [.github/workflows/dependency-review.yml:1-60]() | `dependency-review-action` |

#### License and SBOM Compliance
DramaClaw maintains a "Hard Zero" policy against strong copyleft licenses (e.g., GPL, AGPL) to remain compatible with its Elastic-2.0 distribution [scripts/check_dependency_licenses.py:2-10]().
*   **License Gate:** A custom script `check_dependency_licenses.py` audits the full dependency tree against a whitelist of permissive and weak-copyleft licenses [scripts/check_dependency_licenses.py:66-80]().
*   **SBOM:** Software Bill of Materials are generated in SPDX format, providing a machine-readable inventory of every library included in the distribution [sbom.spdx.json:1-22]().

For details on security policies and compliance artifacts, see **[CI/CD, Compliance, and Security](#12.2)**.

---

### Infrastructure to Code Mapping

The following diagram illustrates how infrastructure definitions in the repository map to the operational entities of the DramaClaw system.

**Infrastructure Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CI["CI/CD Pipeline"]
        COMP["Compliance & Licensing"]
        DEPLOY["Deployment Units"]
    end

    subgraph "Code Entity Space"
        CI_WF[".github/workflows/ci.yml"]
        REL_WF[".github/workflows/release-images.yml"]
        
        LIC_SCR["scripts/check_dependency_licenses.py"]
        SBOM_JSON["sbom.spdx.json"]
        
        DOCKER_API["Dockerfile (Root)"]
        DOCKER_WEB["frontend/Dockerfile"]
        COMPOSE["docker-compose.yml"]
    end

    CI --> CI_WF
    CI --> REL_WF
    COMP --> LIC_SCR
    COMP --> SBOM_JSON
    DEPLOY --> DOCKER_API
    DEPLOY --> DOCKER_WEB
    DEPLOY --> COMPOSE

    style CI_WF stroke-dasharray: 5 5
    style REL_WF stroke-dasharray: 5 5
```
Sources: [.github/workflows/ci.yml:1-5](), [.github/workflows/release-images.yml:1-5](), [scripts/check_dependency_licenses.py:1-23](), [sbom.spdx.json:1-12]().

---

### Testing Strategy

The infrastructure supports a multi-layered testing strategy to ensure stability across releases.
*   **Backend:** Uses `pytest` with `xdist` for parallel execution of unit and contract tests [.github/workflows/ci.yml:37-39]().
*   **Frontend:** Employs Vitest and MSW (Mock Service Worker) to simulate backend API responses without requiring a live server.
*   **License Tests:** Specific tests ensure the license classifier correctly identifies and blocks prohibited dependency types [tests/test_dependency_license_gate.py:14-43]().

For the complete testing hierarchy, see **[Testing Strategy](#12.3)**.

**Testing Flow and Entity Association**
```mermaid
graph LR
    subgraph "Test Suites"
        PY["Pytest (Backend)"]
        VIT["Vitest (Frontend)"]
        LIC_GATE["License Gate"]
    end

    subgraph "Target Entities"
        API_RT["novelvideo.api.routes"]
        CORE_LOGIC["novelvideo.services"]
        FE_COMP["frontend/src/components"]
        UV_LOCK["uv.lock (Dependencies)"]
    end

    PY -- "validates" --> API_RT
    PY -- "validates" --> CORE_LOGIC
    VIT -- "mocks" --> API_RT
    VIT -- "validates" --> FE_COMP
    LIC_GATE -- "audits" --> UV_LOCK
```
Sources: [.github/workflows/ci.yml:37-39](), [tests/test_dependency_license_gate.py:44-52](), [scripts/check_dependency_licenses.py:8-11]().

---

### Security Policy

DramaClaw maintains a proactive security stance. Vulnerabilities are handled through private disclosure channels rather than public issues to protect self-hosted deployments [SECURITY.md:13-24]().

*   **Supported Versions:** Only `main` and the latest tagged releases receive active security patches [SECURITY.md:7-11]().
*   **Reporting:** Private reports are accepted via email or GitHub Security Advisories [SECURITY.md:20-23]().

Sources: [SECURITY.md:1-52]().

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- deploy/sandbox/linux-amd64/codex-linux-sandbox
- deploy/sandbox/linux-arm64/codex-linux-sandbox
- docs/en/license.md
- docs/zh/license.md
- frontend/Dockerfile
- frontend/docker/nginx.conf.template

</details>



DramaClaw utilizes a containerized architecture to ensure environment parity between development and production. The system is split into a Python-based backend service and a Vite-powered React frontend served via Nginx. Deployment configurations support both standard Community Edition (CE) setups and extended versions involving 3D scene generation (Director World).

## Container Architecture

DramaClaw is deployed as two primary containers: the `api` container (backend) and the `frontend` container (Nginx + SPA).

### Backend (API) Image
The backend image is built using `python:3.12-slim` [Dockerfile:1-1](). It leverages `uv` for dependency management to ensure that `uv.lock` overrides (such as resolving `torch` and `gsplat` conflicts) are strictly followed [Dockerfile:3-6]().

Key characteristics of the backend image:
- **Environment Defaults**: Sets `ST_EDITION=ce` and defines `NOVELVIDEO_DATA_ROOT=/data` for persistent storage [Dockerfile:8-18]().
- **Asset Integrity**: Verifies the presence of critical media assets like `login_bgm.mp3` during the build process [Dockerfile:33-36]().
- **World Extra**: An optional build argument `INSTALL_WORLD=1` installs Node.js and `@playcanvas/splat-transform` to support 3D Gaussian Splatting (3GS) and the SHARP engine [Dockerfile:38-55]().
- **Hermes Integration**: Installs the `hermes-agent` for AI assistance via the DramaClaw MCP plugin [Dockerfile:57-57]().

### Frontend (Web) Image
The frontend is a multi-stage build [frontend/Dockerfile:4-30]().
1. **Build Stage**: Uses Node 22 to compile the React SPA. It injects `VITE_EDITION=ce` as a fallback to ensure the UI does not show Enterprise Edition (EE) login walls if the backend configuration fetch fails [frontend/Dockerfile:10-15]().
2. **Runtime Stage**: Uses `nginx:1.27-alpine` to serve static files and reverse-proxy `/api/` and `/static/` requests to the backend [frontend/Dockerfile:30-38]().

### Service Communication Diagram
The following diagram illustrates the network flow between the user, the Nginx frontend, and the Python backend.

**Diagram: Deployment Network Flow**
```mermaid
graph LR
    subgraph "Frontend Container (Nginx)"
        ["nginx.conf"] -- "serves" --> ["index.html (SPA)"]
        ["nginx.conf"] -- "proxy_pass /api/" --> ["upstream supertale_backend"]
    end

    subgraph "Backend Container (Python)"
        ["novelvideo api"] -- "listens 8780" --> ["FastAPI Application"]
        ["FastAPI Application"] -- "writes" --> ["SQLite settings.db"]
        ["FastAPI Application"] -- "storage" --> ["/data (Volume)"]
    end

    ["User Browser"] -- "HTTP 80" --> ["Frontend Container (Nginx)"]
```
Sources: [frontend/docker/nginx.conf.template:5-8](), [frontend/docker/nginx.conf.template:78-79](), [Dockerfile:61-64]()

## Nginx Configuration and Security

The Nginx configuration template (`nginx.conf.template`) handles routing, security headers, and WebSocket upgrades.

### Proxy and Routing Logic
- **SPA Fallback**: Uses `try_files $uri $uri/ /index.html` to support client-side routing [frontend/docker/nginx.conf.template:45-45]().
- **API Proxying**: Proxies `/api/` to `${BACKEND_HOST}:${BACKEND_PORT}`. It specifically handles **Server-Sent Events (SSE)** by disabling buffering (`proxy_buffering off`) and setting long timeouts [frontend/docker/nginx.conf.template:78-96]().
- **WebSocket Support**: A `map` block checks the `$http_upgrade` header to switch the `Connection` header to `upgrade` for paths like `/api/v1/chat/ws` [frontend/docker/nginx.conf.template:13-16](), [frontend/docker/nginx.conf.template:84-85]().

### Security Headers
The frontend implements strict security policies:
- **CSP**: Restricts script sources and allows specific media domains for asset preview [frontend/docker/nginx.conf.template:55-55]().
- **HSTS/HTTPS**: Uses a map on `$http_x_forwarded_proto` to conditionally enable `Strict-Transport-Security` and `upgrade-insecure-requests` only when behind an HTTPS proxy [frontend/docker/nginx.conf.template:24-31]().
- **Caching**: The `index.html` is served with `Cache-Control: no-cache` to ensure users always receive the latest security headers and SPA version, while hashed assets in `/assets/` are cached for 1 year [frontend/docker/nginx.conf.template:53-69]().

Sources: [frontend/docker/nginx.conf.template:1-131]()

## Volume Layout and Persistence

DramaClaw expects a persistent volume mounted at `/data` (controlled by `NOVELVIDEO_DATA_ROOT`) [Dockerfile:13-13]().

| Path | Description |
| :--- | :--- |
| `/data/projects/` | Contains project-specific data, including `story.db` (SQLite) and generated assets. |
| `/data/settings.db` | Global application settings and runtime configuration overrides. |
| `/data/weights/` | AI model weights (downloaded at runtime, not baked into images). |
| `/data/logs/` | Application and task execution logs. |

Sources: [Dockerfile:13-13](), [Dockerfile:55-55]()

## Codex Bridge and Sandbox Binaries

For specialized execution environments (such as the Codex Bridge), DramaClaw provides pre-compiled sandbox binaries for Linux. These binaries are used to wrap execution for security and compliance.

- **AMD64 Sandbox**: Located at `deploy/sandbox/linux-amd64/codex-linux-sandbox` [deploy/sandbox/linux-amd64/codex-linux-sandbox:1-1]().
- **ARM64 Sandbox**: Located at `deploy/sandbox/linux-arm64/codex-linux-sandbox` [deploy/sandbox/linux-arm64/codex-linux-sandbox:1-1]().

These ELF binaries facilitate secure task execution within restricted environments, ensuring that generated code or external tools do not compromise the host system.

Sources: [deploy/sandbox/linux-amd64/codex-linux-sandbox:1-6](), [deploy/sandbox/linux-arm64/codex-linux-sandbox:1-16]()

## Licensing and Compliance

DramaClaw Community Edition is **source available** under the **Elastic License 2.0 (ELv2)** [docs/en/license.md:6-6]().

- **Commercial Restriction**: Users may not provide DramaClaw as a managed service (SaaS) to third parties without a commercial license [docs/en/license.md:21-23]().
- **Permitted Use**: Personal use, internal company use, and modification are allowed [docs/en/license.md:14-17]().
- **Enterprise Split**: Features like multi-tenancy and team billing are reserved for the Enterprise Edition (EE), which is not part of the public repository [docs/en/license.md:29-32]().

Sources: [docs/en/license.md:1-42](), [docs/zh/license.md:1-42]()

---

# Page: CI/CD, Compliance, and Security

# CI/CD, Compliance, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/dependency-review.yml
- .github/workflows/release-images.yml
- .github/workflows/sync-to-gitee.yml
- LICENSES/Apache-2.0.txt
- REUSE.toml
- SECURITY.md
- frontend/src/features/canvas/domain/lastVideoModel.ts
- frontend/src/features/canvas/domain/nodeRegistry.ts
- frontend/src/features/canvas/ui/ProviderModelPicker.tsx
- sbom.spdx.json
- scripts/check_dependency_licenses.py
- scripts/compliance/generate_p0b_artifacts.py
- src/novelvideo/security/sandbox_wrap.py
- tests/test_dependency_license_gate.py
- tests/test_p0b_compliance_generator.py
- tests/test_sandbox_roots.py

</details>



This page details the automated workflows, legal compliance gates, and security sandboxing mechanisms that ensure DramaClaw CE remains stable, legally distributable under the **Elastic-2.0** license, and secure when executing AI-generated scripts.

## CI/CD Workflows

DramaClaw utilizes GitHub Actions for continuous integration, automated image distribution, and cross-platform synchronization.

### Continuous Integration (CI)
The primary CI pipeline ensures code quality and architectural integrity before any merge. It leverages `uv` for high-performance dependency management and caching.

*   **Dependency Sync**: Uses `uv sync --frozen` to ensure the environment exactly matches `uv.lock` [[.github/workflows/ci.yml:27-27]]().
*   **Port Closure Gate**: Executes `scripts/check_ce_port_closure.py` to verify that in the Community Edition (`ST_EDITION=ce`), all internal ports are satisfied by local adapters without external dependencies [[.github/workflows/ci.yml:28-31]]().
*   **Linting**: Runs `ruff check` using rules defined in `pyproject.toml`. Existing violations are managed via a baseline in `per-file-ignores` [[.github/workflows/ci.yml:32-36]]().
*   **Testing**: Runs the `pytest` suite in parallel using `xdist` (`-n auto`) [[.github/workflows/ci.yml:37-39]]().

### Release and Distribution
When a new version is published, the `release-images` workflow builds and pushes multi-platform Docker images.

*   **Multi-Arch Support**: Builds for both `linux/amd64` and `linux/arm64` [[.github/workflows/release-images.yml:50-50]]().
*   **Image Tagging**: Automatically tags images with the semantic version (e.g., `v1.0.2`) and updates the `latest` tag unless manually overridden [[.github/workflows/release-images.yml:43-46]]().
*   **Gitee Sync**: To support users in regions with restricted GitHub access, the `sync-to-Gitee` workflow mirrors the repository. It includes a retry mechanism and SSH keepalive settings to handle cross-border network instability [[.github/workflows/sync-to-gitee.yml:21-46]]().

### Workflow Architecture
The following diagram illustrates the flow from a code push to the generation of deployment artifacts.

**Workflow Data Flow**
```mermaid
graph TD
    "Push/PR"["Push / Pull Request"] --> "CI_Workflow"["CI Workflow (.github/workflows/ci.yml)"]
    "CI_Workflow" --> "UV_Sync"["uv sync --frozen"]
    "UV_Sync" --> "Lint"["ruff check"]
    "UV_Sync" --> "Test"["pytest -n auto"]
    "UV_Sync" --> "PortGate"["check_ce_port_closure.py"]
    
    "Release_Event"["Release Published"] --> "Release_Workflow"["Release Images (.github/workflows/release-images.yml)"]
    "Release_Workflow" --> "Docker_Build_API"["Build claymorelab/dramaclaw"]
    "Release_Workflow" --> "Docker_Build_Web"["Build claymorelab/dramaclaw-frontend"]
    
    "Main_Branch"["Push to Main"] --> "Gitee_Sync"["Sync to Gitee (.github/workflows/sync-to-gitee.yml)"]
```
Sources: [[.github/workflows/ci.yml:1-40]](), [[.github/workflows/release-images.yml:1-85]](), [[.github/workflows/sync-to-gitee.yml:1-46]]().

---

## Compliance and License Gates

DramaClaw enforces a strict "Hard Zero" policy against strong copyleft licenses (GPL, AGPL, SSPL) to maintain its **Elastic-2.0** distribution model [[scripts/check_dependency_licenses.py:2-6]]().

### License Audit Mechanisms
Compliance is enforced through two complementary layers:

1.  **GitHub Dependency Review**: An incremental gate for Pull Requests that scans for newly added dependencies with denied licenses [[.github/workflows/dependency-review.yml:20-58]]().
2.  **Full-Tree Audit Script**: `scripts/check_dependency_licenses.py` scans the metadata of *all* installed packages in the CI environment. This ensures that even transitive dependencies or those missed by GitHub's index are audited [[scripts/check_dependency_licenses.py:8-11]]().

### Compliance Artifacts (P0-B)
The project generates standardized artifacts to prove compliance and facilitate enterprise security reviews.
*   **SBOM (Software Bill of Materials)**: Generated in SPDX format (`sbom.spdx.json`) using `scripts/compliance/generate_p0b_artifacts.py`. It lists every package, version, and concluded license [[sbom.spdx.json:1-22]]().
*   **License Overrides**: Manual overrides are maintained for packages with missing or complex metadata (e.g., `tiktoken`, `numpy`, `nvidia-cuda-toolkit`) [[scripts/compliance/generate_p0b_artifacts.py:55-126]]().
*   **REUSE Compliance**: The project follows REUSE.software standards, using `REUSE.toml` to declare licenses for bundled third-party assets like 3D models [[scripts/compliance/generate_p0b_artifacts.py:27-52]]().

**License Gate Logic**
```mermaid
graph LR
    "DistMetadata"["importlib.metadata"] --> "Extract"["license_of()"]
    "Extract" --> "Classify"["classify()"]
    "Classify" -- "GPL/AGPL/SSPL" --> "Denied"["Violation (Exit 1)"]
    "Classify" -- "LGPL/MPL/Mozilla" --> "Notice"["Warning (Allow)"]
    "Classify" -- "MIT/Apache/BSD" --> "OK"["Pass"]
    "Classify" -- "UNKNOWN" --> "ExemptCheck"["Check EXEMPT List"]
    "ExemptCheck" -- "Listed" --> "OK"
    "ExemptCheck" -- "NotListed" --> "Denied"
```
Sources: [[scripts/check_dependency_licenses.py:46-80]](), [[scripts/compliance/generate_p0b_artifacts.py:1-126]](), [[sbom.spdx.json:1-52]]().

---

## Sandbox and Security

DramaClaw executes AI-generated logic (specifically Hermes worker scripts) within a cross-platform security sandbox to prevent unauthorized file system access or network exfiltration.

### Sandbox Implementation
The `sandbox_wrap.py` utility wraps subprocess commands based on the host operating system [[src/novelvideo/security/sandbox_wrap.py:1-12]]().

| Platform | Mechanism | Policy Source |
| :--- | :--- | :--- |
| **Linux** | `codex-linux-sandbox` (bwrap + seccomp) | JSON-based `permission_profile` [[src/novelvideo/security/sandbox_wrap.py:112-145]]() |
| **macOS** | `/usr/bin/sandbox-exec` (Seatbelt) | Dynamic `.sbpl` profile composition [[src/novelvideo/security/sandbox_wrap.py:148-151]]() |

### Security Policy (SandboxSpec)
The `SandboxSpec` class defines the isolation boundaries [[src/novelvideo/security/sandbox_wrap.py:43-50]]():
*   **Read Access**: Whitelists system libraries, `SUPERTALE_ROOT/src`, and shared project resources [[src/novelvideo/security/sandbox_wrap.py:66-75]]().
*   **Write Access**: Strictly limited to the user's Hermes home directory (`state/{user}/.hermes/`). All other business writes must go through the API [[src/novelvideo/security/sandbox_wrap.py:54-56]]().
*   **Deny List**: Explicitly denies access to other users' data directories and sensitive host paths like `~/.ssh` [[src/novelvideo/security/sandbox_wrap.py:77-90]]().

### Security Policy (SECURITY.md)
The project maintains a `SECURITY.md` file (referenced in `12.2`) that outlines the vulnerability reporting process and supported versions.

**Sandbox Execution Flow**
```mermaid
graph TD
    "HermesTask"["Hermes Worker Task"] --> "Spec"["SandboxSpec (user_id)"]
    "Spec" --> "Wrap"["wrap_command(cmd, spec)"]
    "Wrap" -- "Linux" --> "Bwrap"["codex-linux-sandbox --permission-profile ..."]
    "Wrap" -- "macOS" --> "Seatbelt"["sandbox-exec -p <dynamic_profile>"]
    "Bwrap" --> "Subprocess"["Isolated Subprocess"]
    "Seatbelt" --> "Subprocess"
    
    subgraph "Isolation_Boundaries"
        "Subprocess" -.-> "Read_Allow"["/src, /state/_shared"]
        "Subprocess" -.-> "Write_Allow"["state/{user}/.hermes"]
        "Subprocess" -.-x "Deny"["~/.ssh, state/{other_user}"]
    end
```
Sources: [[src/novelvideo/security/sandbox_wrap.py:43-151]](), [[SECURITY.md:1-10]]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts
- frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts
- frontend/src/__tests__/lib/queries/episodes.test.tsx
- frontend/src/__tests__/routes/episodes-workbench-integration.test.ts
- frontend/src/__tests__/routes/script-source-editor-integration.test.ts
- frontend/src/features/canvas/application/ports.ts
- frontend/src/features/canvas/domain/canvasAssets.ts
- frontend/src/features/canvas/infrastructure/freezoneAiGateway.ts
- frontend/src/features/canvas/nodes/ImageEditNode.tsx
- frontend/src/lib/queries/episodes.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx
- frontend/src/routes/_app/projects.$project/episodes.tsx
- scripts/check_env_config.py
- src/novelvideo/backup/files_sync.py
- tests/contract/test_l014_inline_task_backend_concurrency.py
- tests/contract/test_m03_task_completion.py
- tests/test_backup_files_sync.py

</details>



DramaClaw employs a multi-layered testing strategy designed to ensure reliability across its AI-driven pipeline and the complex state management of its React-based canvas. The suite spans from backend contract tests for task execution to frontend integration tests that mock the model gateway.

## Backend Testing

The backend test suite, powered by `pytest`, focuses on the "Ports & Adapters" architecture by verifying that core logic remains consistent across different adapter implementations (e.g., In-process vs. Celery task runners).

### Contract and Concurrency Tests
Contract tests verify that the task backend adheres to the expected lifecycle: `queued` → `running` → `completed` or `failed`. These tests specifically target the concurrency limits of the in-process task runner used in the Community Edition (CE).

*   **Task Completion**: Verifies that tasks correctly report status and logs through the project-scoped task registry [tests/contract/test_m03_task_completion.py]().
*   **Concurrency**: Ensures the backend respects limits when multiple AI generation requests are submitted simultaneously [tests/contract/test_l014_inline_task_backend_concurrency.py]().

### Backup and Infrastructure Tests
Scripts used for data persistence and infrastructure health are tested to prevent data loss during synchronization.
*   **File Sync**: Tests the `rclone` based mirroring of state and output files to OSS, ensuring that SQLite databases and sensitive `.env` files are correctly filtered out [src/novelvideo/backup/files_sync.py:15-30]() [tests/test_backup_files_sync.py]().

## Frontend Testing

The frontend uses **Vitest** and **React Testing Library**. It relies heavily on **MSW (Mock Service Worker)** to intercept API calls, allowing for high-fidelity integration tests without a running backend.

### Domain and Logic Tests
These tests focus on pure functions and domain logic, such as asset extraction from the Freezone canvas or timestamp parsing.

*   **Asset Bucketing**: `recordsToAssetBuckets` is tested to ensure that generated assets (images, videos, 3GS models) are correctly categorized even when metadata is ambiguous [frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts:69-82]().
*   **Asset Extraction**: Verifies that `extractCanvasAssets` correctly pulls media URLs from various node types (e.g., `imageGen`, `videoStory`, `threeDWorld`) [frontend/src/features/canvas/domain/canvasAssets.ts:94-194]().

### Integration and Route Tests
These tests verify that UI components are correctly "wired" to backend mutations and global state (Zustand/React Query).

*   **Episodes Workbench**: Checks that the episode list correctly displays credit costs using `useGenerationCreditCost` and handles billing errors [frontend/src/__tests__/routes/episodes-workbench-integration.test.ts:33-40]().
*   **Script Editor**: Verifies the integration between the `EpisodeSourceEditor` and the `useUpdateEpisode` mutation [frontend/src/__tests__/routes/script-source-editor-integration.test.ts]().
*   **Asset Hydration**: Tests the logic for "hydrating" assets when dragged onto the canvas, such as fetching 3D manifests for Director World assets [frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts:22-38]().

### API Contract Verification
Tests in `frontend/src/__tests__/lib/queries/` verify that the frontend correctly interprets backend responses, especially error codes like `BILLING_RULE_NOT_CONFIGURED`.

*   **Mutation Behavior**: Ensures that `usePlanIdentities` correctly triggers the backend task and handles typed errors [frontend/src/__tests__/lib/queries/episodes.test.tsx:49-78]().
*   **Request Cancellation**: Verifies that in-flight `GET` requests are aborted when a component unmounts to prevent memory leaks [frontend/src/__tests__/lib/queries/episodes.test.tsx:169-197]().

## Data Flow: Frontend Testing with MSW

The following diagram illustrates how MSW intercepts frontend requests during testing to simulate backend behavior and task state transitions.

**Diagram: Frontend Integration Test Data Flow**
```mermaid
graph TD
    subgraph "Vitest Runner"
        A["Test Case (.test.ts)"] --> B["renderHook / render"]
        B --> C["React Component / Hook"]
    end

    subgraph "Code Entity Space"
        C --> D["useMutation (TanStack Query)"]
        D --> E["api.post (Ky Client)"]
    end

    subgraph "Mock Service Worker (MSW)"
        E -- "Intercept Request" --> F["MSW Handler (http.post)"]
        F -- "Return Mock JSON" --> G["TaskResponse {ok: true, task_type: '...'}"]
    end

    G --> D
    D --> H["onSuccess / onError"]
    H --> I["Update UI / Invalidate Queries"]
    
    style F stroke-dasharray: 5 5
```
Sources: [frontend/src/__tests__/lib/queries/episodes.test.tsx:50-78](), [frontend/src/lib/queries/episodes.ts:107-121]()

## System Verification: Code to Logic Mapping

This diagram bridges the gap between natural language test requirements and the specific code entities responsible for fulfilling them.

**Diagram: Verification Mapping**
| Requirement | Code Entity | Test File |
| :--- | :--- | :--- |
| **Asset Categorization** | `recordsToAssetBuckets` | `history-assets-buckets.test.ts` |
| **Credit Cost Display** | `CreditCostInline` | `episodes-workbench-integration.test.ts` |
| **3D Manifest Loading** | `hydrateAssetDragPayload` | `asset-drag-hydrate.test.ts` |
| **Billing Error Handling** | `BillingRuleNotConfiguredError` | `episodes.test.tsx` |

**Diagram: Code Entity Relationship**
```mermaid
graph LR
    subgraph "Frontend Logic"
        N1["extractCanvasAssets"] -- "identifies" --> N2["CanvasAssetKind"]
        N3["spawnAssetNode"] -- "initializes" --> N4["CanvasNodeData"]
    end

    subgraph "API Client Layer"
        N5["usePlanIdentities"] -- "calls" --> N6["/api/v1/.../identities/plan"]
        N7["useUpdateEpisode"] -- "calls" --> N8["/api/v1/.../episodes/{num}"]
    end

    subgraph "Testing Utilities"
        N9["setupServer (MSW)"] -- "mocks" --> N6
        N9 -- "mocks" --> N8
    end
```
Sources: [frontend/src/features/canvas/domain/canvasAssets.ts:7-33](), [frontend/src/features/canvas/domain/assetDrag.ts:7-9](), [frontend/src/lib/queries/episodes.ts:171-184](), [frontend/src/__tests__/lib/queries/episodes.test.tsx:30-34]()

## Acceptance and Environment Scripts

The project includes scripts to verify the runtime environment and configuration integrity before deployment or testing.

*   **Env Check**: `check_env_config.py` validates that all required environment variables for the AI gateway (e.g., `NEWAPI_KEY`) are present [scripts/check_env_config.py]().
*   **Task Reconciler**: The frontend includes logic to reconcile the local state with the backend task registry upon task completion, ensuring UI consistency [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:124-135]().

Sources:
- [frontend/src/__tests__/features/canvas/history-assets-buckets.test.ts:69-150]()
- [frontend/src/features/canvas/domain/canvasAssets.ts:94-194]()
- [frontend/src/__tests__/routes/episodes-workbench-integration.test.ts:12-65]()
- [frontend/src/__tests__/lib/queries/episodes.test.tsx:49-106]()
- [frontend/src/__tests__/features/canvas/asset-drag-hydrate.test.ts:17-109]()
- [src/novelvideo/backup/files_sync.py:15-30]()
- [frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx:124-135]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/releasing.md
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/__tests__/components/episode/beat-workbench/video-pane.test.tsx
- frontend/src/__tests__/lib/queries/episodes.test.tsx
- frontend/src/__tests__/lib/queries/seedance2-prompt.test.tsx
- frontend/src/__tests__/routes/episodes-workbench-integration.test.ts
- frontend/src/__tests__/routes/script-source-editor-integration.test.ts
- frontend/src/api/ops.ts
- frontend/src/components/episode/beat-workbench/video-pane.tsx
- frontend/src/components/settings/settings-dialog.tsx
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- frontend/src/lib/queries/episodes.ts
- frontend/src/lib/queries/video.ts
- frontend/src/routes/_app/projects.$project/episodes.$episode/script.lazy.tsx
- frontend/src/routes/_app/projects.$project/episodes.tsx
- frontend/src/routes/_app/projects.$project/ingest.tsx
- license-inventory.csv
- pyproject.toml
- readme/README_zh.md
- src/novelvideo/api/routes/freezone.py
- src/novelvideo/api/routes/scripts.py
- src/novelvideo/config.py
- src/novelvideo/model_gateway_settings.py
- src/novelvideo/release-notes.md
- tests/test_api_seedance2_prompt_route.py
- tests/test_release_feed.py
- uv.lock

</details>



This page provides a comprehensive reference for the domain-specific terminology, Chinese/English dual names, and internal code concepts used within the DramaClaw codebase.

## Core Domain Concepts

### Project & Story Management
| Term (EN) | Term (ZH) | Description | Code Pointers |
|:---|:---|:---|:---|
| **Story Graph** | 故事图谱 | A queryable knowledge graph representing characters, relationships, and timeline extracted from manuscripts. | `[src/novelvideo/cognee/pipeline.py:1-20]()` |
| **Ingest** | 摄取 / 导入 | The process of uploading a raw manuscript (txt/md/docx) and parsing it into the Story Graph. | `[frontend/src/routes/_app/projects.$project/ingest.tsx:1-50]()` |
| **Episode** | 剧集 | A high-level narrative unit planned from the Story Graph, containing multiple beats. | `[src/novelvideo/models.py:1-100]()` |
| **Beat** | 节拍 / 镜头 | The smallest unit of production, representing a single shot or scene segment with script, audio, and video. | `[frontend/src/lib/queries/episodes.ts:1-50]()` |

### Production Pipeline
| Term (EN) | Term (ZH) | Description | Code Pointers |
|:---|:---|:---|:---|
| **Script** | 剧本 / 脚本 | The textual instructions for a beat, including dialogue and visual descriptions. | `[src/novelvideo/api/routes/scripts.py:1-40]()` |
| **Sketch** | 线稿 / 草图 | Stylized line-art or layout generated as a visual guide before final rendering. | `[src/novelvideo/verification/sketch_selector.py:1-30]()` |
| **Render** | 渲染 / 出图 | The final stylized image generation based on a sketch and prompts. | `[src/novelvideo/generators/image_generator.py:1-50]()` |
| **Voice-over (VO)** | 配音 | TTS (Text-to-Speech) generated audio for beat dialogue. | `[src/novelvideo/generators/tts_generator.py:1-40]()` |
| **Compose** | 合成 | The final stage of assembling audio, video, and subtitles into a finished film. | `[src/novelvideo/generators/video_composer.py:1-50]()` |

---

## Subsystem Names (Dual Names)

The system uses specific nicknames (often starting with "Xia" / 虾) for its major functional modules.

| Internal Name | Chinese Name | Functional Role | Implementation |
|:---|:---|:---|:---|
| **Xia Tang** | 虾塘 | **Asset Library**: Unified management of characters, scenes, props, and voices. | `[src/novelvideo/api/routes/characters.py:1-50]()` |
| **Xia Hua** | 虾画 | **Freezone (Infinite Canvas)**: A node-based non-linear creative workbench. | `[frontend/src/features/canvas/Canvas.tsx:48-56]()` |
| **Xia Dao** | 虾导 | **Hermes AI Assistant**: A conversational agent that assists in production tasks. | `[src/novelvideo/chat/hermes_sdk.py:1-30]()` |
| **Xia Ge** | 虾格 | **Style Template**: Extraction and application of visual style parameters. | `[src/novelvideo/api/routes/styles.py:1-30]()` |
| **Xia Tiao** | 虾条 | **Task Center**: Backend job management and SSE status streaming. | `[src/novelvideo/task_backend/cancel.py:1-20]()` |

---

## Technical Abbreviations & System Terms

### Model & Infrastructure
*   **CE**: Community Edition. Refers to the open-source, single-user version of DramaClaw. `[pyproject.toml:6-8]()`
*   **EE**: Enterprise Edition. Multi-tenant version with advanced control-plane modules. `[tests/test_api_assets.py:167-171]()`
*   **3GS**: 3D Gaussian Splatting. The core technology for the "Director World" 3D scene system. `[frontend/src/features/canvas/domain/assetDrag.ts:86-120]()`
*   **NewAPI**: The internal model gateway that routes requests to various AI providers (OpenAI, Anthropic, etc.). `[src/novelvideo/model_gateway_settings.py:1-30]()`
*   **SSE**: Server-Sent Events. Used for real-time task progress updates to the frontend. `[pyproject.toml:51-51]()`

### Canvas & UI Entities
*   **Skill**: A backend capability (e.g., Image Generation) exposed to the Freezone canvas as a node type. `[frontend/src/features/freezone/context/skillRoles.ts:43-45]()`
*   **Commit**: The action of promoting a candidate asset from the Freezone canvas back to the mainline pipeline. `[frontend/src/features/canvas/domain/assetDrag.ts:52-56]()`
*   **Slot**: A specific placeholder in the mainline (e.g., "Beat 1 Video Slot") that can be filled by an asset. `[frontend/src/features/canvas/domain/assetDrag.ts:75-78]()`

---

## Data Flow: Natural Language to Code Entity

This diagram illustrates how a user's intent in natural language (e.g., "Generate a video for this beat") maps through the system's dual-named modules to specific code entities.

### Intent Mapping Diagram
```mermaid
graph TD
    User["User Intent (NL)"] --> UI["Frontend UI"]
    
    subgraph "Dual-Named Subsystems"
        UI -- "Open Canvas" --> XiaHua["Xia Hua (Freezone Canvas)"]
        UI -- "Check Progress" --> XiaTiao["Xia Tiao (Task Center)"]
        UI -- "Ask Assistant" --> XiaDao["Xia Dao (Hermes Assistant)"]
    end
    
    subgraph "Code Entity Space"
        XiaHua --> CanvasStore["zustand: useCanvasStore"]
        XiaHua --> NodeRegistry["CANVAS_NODE_TYPES"]
        
        XiaTiao --> TaskBackend["novelvideo.task_backend"]
        XiaTiao --> SSERoute["api/routes/tasks (SSE)"]
        
        XiaDao --> HermesSDK["novelvideo.chat.hermes_sdk"]
        HermesSDK --> PydanticAI["pydantic_ai.Agent"]
    end
    
    subgraph "Execution"
        TaskBackend --> ModelGateway["NewAPI / RelayClaw"]
        ModelGateway --> Providers["OpenAI / Anthropic / FAL"]
    end
```
**Sources:** `[frontend/src/features/canvas/Canvas.tsx:41-56]()`, `[src/novelvideo/chat/hermes_sdk.py:1-30]()`, `[pyproject.toml:24-24]()`, `[src/novelvideo/task_backend/cancel.py:1-20]()`

---

### Asset Lifecycle Diagram
This diagram shows the relationship between "Xia Tang" (Asset Library) and the production "Pipeline".

```mermaid
graph LR
    subgraph "Xia Tang (Asset Library)"
        Char["Character Identity"]
        Scene["Scene Plate"]
        Prop["Prop Asset"]
    end
    
    subgraph "Pipeline Execution"
        Ingest["Ingest: cognee.pipeline"]
        Script["Script: novelvideo.api.routes.scripts"]
        Gen["Generation: novelvideo.generators"]
    end
    
    Char --> Gen
    Scene --> Gen
    Prop --> Gen
    
    Ingest --> Script
    Script --> Gen
    
    Gen -- "Commit Candidate" --> Slot["Mainline Slot (committed_slot_url)"]
```
**Sources:** `[src/novelvideo/cognee/pipeline.py:1-20]()`, `[src/novelvideo/api/routes/characters.py:1-20]()`, `[frontend/src/features/canvas/domain/assetDrag.ts:75-78]()`, `[src/novelvideo/generators/image_generator.py:1-30]()`

---

## Glossary Table

| Term | Implementation / Class | Purpose |
|:---|:---|:---|
| **Asset Drag Payload** | `CanvasAssetDragPayload` | Serialized data for dragging items from sidebar to canvas. `[frontend/src/features/canvas/domain/assetDrag.ts:21-56]()` |
| **Beat Workbench** | `VideoPane`, `ScriptEditor` | UI components for per-beat production. `[frontend/src/components/episode/beat-workbench/video-pane.tsx:1-50]()` |
| **Task Runner** | `novelvideo.task_backend.runner` | In-process (CE) execution of long-running AI jobs. `[pyproject.toml:58-58]()` |
| **Director Stage** | `DirectorStageManifest` | JSON structure defining 3D scene cameras and objects. `[frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:41-44]()` |
| **Skill Registry** | `getSkillRegistry` | Mapping of node types to backend generation capabilities. `[frontend/src/features/canvas/Canvas.tsx:43-45]()` |

**Sources:** `[frontend/src/features/canvas/domain/assetDrag.ts:21-56]()`, `[frontend/src/components/episode/beat-workbench/video-pane.tsx:1-50]()`, `[frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx:41-44]()`, `[frontend/src/features/canvas/Canvas.tsx:43-45]()`