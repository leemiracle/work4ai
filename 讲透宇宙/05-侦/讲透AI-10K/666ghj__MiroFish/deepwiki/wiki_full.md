# Page: MiroFish Overview

# MiroFish Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [backend/tests/test_simulation_prepare_failure.py](backend/tests/test_simulation_prepare_failure.py)
- [locales/en.json](locales/en.json)
- [locales/zh.json](locales/zh.json)
- [static/image/QQ群.png](static/image/QQ群.png)
- [static/image/shanda_logo.png](static/image/shanda_logo.png)
- [static/image/武大模拟演示封面.png](static/image/武大模拟演示封面.png)
- [static/image/红楼梦模拟推演封面.jpg](static/image/红楼梦模拟推演封面.jpg)

</details>



## Purpose and Scope

This page provides a high-level introduction to **MiroFish**, outlining its core purpose as a universal swarm intelligence and predictive simulation engine, the five-stage simulation lifecycle, the underlying technology stack, and how the decoupled frontend and backend applications integrate. For deep technical implementation details, refer to the designated child sections: [Getting Started & Configuration](#1.1), [System Architecture](#1.2), and [Repository Tooling & CI](#1.3).

Sources: [README.md:27-41]()

---

## ⚡ Core Purpose & Vision

**MiroFish** is a next-generation AI prediction engine powered by multi-agent technology. By ingesting real-world seed materials—such as breaking news, policy drafts, or financial signals—MiroFish automatically constructs a high-fidelity parallel digital world [README.md:27-30](). Within this space, thousands of autonomous agents with independent personalities, long-term memory, and behavioral logic interact and undergo social evolution [README.md:27-30](). 

MiroFish serves dual purposes:
- **Macro Level**: Acts as a risk-free rehearsal laboratory for decision-makers to test policies and public relations [README.md:36-38]().
- **Micro Level**: Provides a creative sandbox for individual users to explore alternative narratives and novel endings [README.md:36-39]().

Sources: [README.md:27-41]()

---

## 🔄 The Five-Stage Simulation Lifecycle

MiroFish organizes its prediction pipeline into five sequential phases, mapping natural language objectives into structured agent interactions:

1. **Graph Building (`Step1GraphBuild.vue`)**: Extracts entities, relationships, and ontology from source documents to construct a knowledge graph via GraphRAG [locales/en.json:53-54]().
2. **Environment Setup (`Step2EnvSetup.vue`)**: Generates agent personas, platform configurations, and initializes simulation parameters [locales/en.json:55-56]().
3. **Simulation Execution (`Step3Simulation.vue`)**: Runs dual-platform parallel simulations across simulated social networks with dynamic temporal memory updates [locales/en.json:57-58]().
4. **Report Generation (`Step4Report.vue`)**: Utilizes `ReportAgent` and specialized tools to analyze simulation outcomes and generate predictive reports [locales/en.json:59-60]().
5. **Deep Interaction (`Step5Interaction.vue`)**: Offers a workbench allowing users to chat directly with any simulated agent or converse with the `ReportAgent` [locales/en.json:61-62]().

Sources: [README.md:86-93](), [locales/en.json:52-62]()

---

## 🛠 Tech Stack

MiroFish combines modern web frontend frameworks with a robust Python backend and cloud memory layers:

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | Vue.js 3, Vite, D3.js | Interactive step wizard and graph visualization (`GraphPanel`) [locales/en.json:78]() |
| **Backend** | Python 3.11+, Flask | REST API, service orchestration, and blueprint architecture [backend/tests/test_simulation_prepare_failure.py:5-12]() |
| **Package Management** | `uv`, `npm` | Fast Python environment setup and Node package resolution [README.md:100-145]() |
| **Simulation Engine** | [OASIS](https://github.com/camel-ai/oasis) | Multi-agent social simulation framework driver [README.md:193]() |
| **Memory Layer** | Zep Cloud | GraphRAG storage, temporal episodes, and Zep entity reading [README.md:125-128](), [backend/tests/test_simulation_prepare_failure.py:13]() |
| **LLM Orchestration** | OpenAI-compatible SDK | Integrates with models like `qwen-plus` and GPT-4o [README.md:118-123]() |

Sources: [README.md:100-128](), [README.md:193](), [backend/tests/test_simulation_prepare_failure.py:5-13]()

---

## 🏗 System Architecture & Integration

The system architecture bridges the user's natural language input space with concrete Python classes, REST endpoints, and external cloud services.

### Diagram: Natural Language to Code Entity Space (System Integration)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        U["User Natural Language Prompt"] -->|"Upload PDF/MD/TXT"| FE["Frontend SPA (Vue.js)"]
    end

    subgraph "Frontend_Code_Entities"
        FE -->|"HTTP REST API"| Router["Flask App Router (create_app)"]
    end

    subgraph "Backend_Blueprint_Domain"
        Router --> GraphBP["Graph Blueprint API (/api/graph)"]
        Router --> SimBP["Simulation Blueprint API (/api/simulation)"]
        Router --> ReportBP["Report Blueprint API (/api/report)"]
    end

    subgraph "Backend_Service_Space"
        GraphBP --> GBuilder["GraphBuilderService"]
        SimBP --> SManager["SimulationManager"]
        SimBP --> SRunner["SimulationRunner"]
        SManager --> OGen["OasisProfileGenerator"]
        SManager --> CGen["SimulationConfigGenerator"]
    end

    subgraph "External_Cloud_Space"
        GBuilder -->|"GraphRAG Storage"| Zep["Zep Cloud API"]
        SRunner -->|"LLM Inference"| LLM["OpenAI Compatible LLMClient"]
    end
```
Sources: [README.md:117-128](), [backend/tests/test_simulation_prepare_failure.py:5-13]()

### Diagram: Simulation Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant Mgr as "SimulationManager"
    participant Zep as "ZepEntityReader"
    participant Runner as "SimulationRunner"

    User->>Mgr: "POST /api/simulation/prepare"
    Mgr->>Zep: "filter_defined_entities()"
    Zep-->>Mgr: "FilteredEntities Collection"
    Mgr->>Mgr: "Generate twitter_profiles.csv & config.json"
    Mgr-->>User: "Preparation Complete"

    User->>Runner: "POST /api/simulation/start"
    Runner->>Runner: "Spawn run_parallel_simulation.py"
    loop "Execution Rounds"
        Runner->>Zep: "ZepGraphMemoryUpdater.sync()"
    end
    Runner-->>User: "Simulation Completed / Terminal State"
```
Sources: [backend/tests/test_simulation_prepare_failure.py:34-102]()

---

## 📖 Major Child Sections

For comprehensive technical details, please explore the child pages:

- **[Getting Started & Configuration](#1.1)** — Step-by-step setup: cloning, installing dependencies with `npm` and `uv`, configuring environment variables (`.env`, `backend/app/config.py`), running the dev server, and Docker Compose deployment [README.md:96-178]().
- **[System Architecture](#1.2)** — Decoupled Node.js frontend (port 3000) and Python/Flask backend (port 5001), the three API blueprint domains (`graph`, `simulation`, `report`), OASIS engine integration, and Zep Cloud memory layers [README.md:154-156]().
- **[Repository Tooling & CI](#1.3)** — Covers GitHub Actions workflows (`docker-image.yml`, `update-star-history.yml`), star-history scripts under `scripts/` and `tests/`, localization files under `locales/`, and static assets [README.md:195-203]().

Sources: [README.md:96-203]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [backend/app/config.py](backend/app/config.py)
- [backend/app/utils/zep.py](backend/app/utils/zep.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/tests/test_zep_graph_memory_updater.py](backend/tests/test_zep_graph_memory_updater.py)
- [backend/tests/test_zep_retry_and_client.py](backend/tests/test_zep_retry_and_client.py)
- [backend/uv.lock](backend/uv.lock)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides a comprehensive technical guide for setting up the MiroFish development environment and deploying the application using Docker. MiroFish is a decoupled full-stack application consisting of a Vue.js frontend and a Python Flask backend, integrated via a unified task management system.

## Environment Requirements

Before installation, ensure your system meets the following version requirements:

| Component | Requirement | Role |
| :--- | :--- | :--- |
| **Node.js** | `>= 18.0.0` | Powers the frontend build system and `concurrently` runner [package.json:17-19](). |
| **Python** | `>= 3.11, < 3.13` | Required for the Flask backend and OASIS simulation engine [backend/pyproject.toml:5-5](). |
| **uv** | Latest | Fast Python package installer and resolver used in the backend [package.json:10-10](). |
| **npm** | Latest | Package manager for the root and frontend directories [package.json:6-6]().

Sources: [package.json:17-19](), [backend/pyproject.toml:5-5](), [package.json:6-10]()

---

## Installation Steps

The project uses a root-level `package.json` to orchestrate dependencies across both the frontend and backend.

### 1. Clone the Repository
```bash
git clone https://github.com/666ghj/MiroFish.git
cd MiroFish
```

### 2. Install Dependencies
MiroFish provides helper scripts to automate the installation of Node modules and Python virtual environments.

*   **Complete Setup:** Runs `npm install` in the root and frontend, and `uv sync` in the backend [package.json:6-8]().
    ```bash
    npm run setup:all
    ```
*   **Manual Backend Setup:** Uses `uv` to create a synchronized environment based on `pyproject.toml` [backend/pyproject.toml:11-36]().
    ```bash
    cd backend && uv sync
    ```
*   **Manual Frontend Setup:**
    ```bash
    cd frontend && npm install
    ```

### Dependency Management & Build Architecture
The following diagram illustrates how dependency resolution maps to specific workspace files, tool commands, and package definitions in code entities.

**Dependency Management Architecture**
```mermaid
graph TD
    subgraph Root["Root Package (package.json)"]
        RootPkg["package.json"] -->|script: setup:all| RootInstall["npm install & uv sync"]
        RootPkg -->|script: setup| RootFrontend["npm install (root/frontend)"]
        RootPkg -->|script: setup:backend| RootBackend["cd backend && uv sync"]
    end

    subgraph Frontend["Frontend Workspace (frontend/package.json)"]
        FEConfig["frontend/package.json"] -->|dependencies| FEDeps["axios, d3, vue, vue-i18n, vue-router"]
    end

    subgraph Backend["Backend Workspace (backend/pyproject.toml)"]
        BEConfig["backend/pyproject.toml"] -->|dependencies| BEDeps["flask, flask-cors, openai, zep-cloud, camel-oasis, camel-ai, PyMuPDF, charset-normalizer, chardet, python-dotenv, pydantic"]
        BEReqs["backend/requirements.txt"] -->|mirrors| BEDeps
    end

    RootBackend --> BEConfig
    RootFrontend --> FEConfig
```
Sources: [package.json:1-21](), [backend/pyproject.toml:1-36](), [frontend/package.json:1-22](), [backend/requirements.txt:1-36]()

---

## Configuration (.env)

MiroFish requires external API keys for LLM reasoning and the Zep Cloud memory layer. The application uses `dotenv` to load configurations from a `.env` file located in the project root [backend/app/config.py:1-15]().

### Required Variables
| Variable | Description | Source/Recommendation |
| :--- | :--- | :--- |
| `LLM_API_KEY` | Primary API key for LLM operations. | Alibaba Bailian (qwen-plus) [.env.example:4-4](). |
| `LLM_BASE_URL` | OpenAI-compatible endpoint URL. | `https://dashscope.aliyuncs.com/compatible-mode/v1` [.env.example:5-5](). |
| `LLM_MODEL_NAME` | The specific model ID to use. | `qwen-plus` [.env.example:6-6](). |
| `ZEP_API_KEY` | Key for Zep Cloud Knowledge Graph. | [getzep.com](https://app.getzep.com/) [.env.example:10-10]().

### Configuration Validation
The `Config` class in `backend/app/config.py` validates these variables at runtime [backend/app/config.py:17-62](). It specifically checks for `LLM_API_KEY` and `ZEP_API_KEY`, and explicitly forbids `ZEP_API_URL` as MiroFish only supports Zep Cloud [backend/app/config.py:64-76](). This is enforced by `get_zep_client` [backend/app/utils/zep.py:68-71]() and tested in `test_zep_client_rejects_self_hosted_endpoint_override` [backend/tests/test_zep_retry_and_client.py:75-79]().

### Optional Acceleration
To speed up parallel operations (like persona generation), you can define a "Boost" LLM configuration [.env.example:12-16]().

Sources: [backend/app/config.py:1-76](), [.env.example:1-16](), [backend/app/utils/zep.py:68-71](), [backend/tests/test_zep_retry_and_client.py:75-79]()

---

## Running the Application

### Development Mode
The `npm run dev` command uses `concurrently` to start both the Flask backend and the Vite-powered frontend simultaneously [package.json:9-9]().

```bash
npm run dev
```

*   **Frontend:** [http://localhost:3000](http://localhost:3000) (via `vite --host`) [frontend/package.json:7-7](), [frontend/vite.config.js:15-15]()
*   **Backend API:** [http://localhost:5001](http://localhost:5001) (via `uv run python run.py`) [package.json:10-10](), [frontend/vite.config.js:19-19]()

### Runtime Execution Map
The following diagram maps the startup command and script definitions to the concrete code entities and server runtimes instantiated during development.

**Runtime Execution Map**
```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant RootScript as "package.json script: dev"
    participant Concurrently as "concurrently runner"
    participant ViteServer as "frontend/vite.config.js"
    participant FlaskApp as "backend/app/config.py & run.py"

    User->>RootScript: "npm run dev"
    RootScript->>Concurrently: "Executes parallel jobs"
    
    par Frontend Dev Server
        Concurrently->>ViteServer: "npm run frontend"
        ViteServer-->>ViteServer: "Vite dev server starts on port 3000"
    and Backend Flask Server
        Concurrently->>FlaskApp: "npm run backend (uv run python run.py)"
        FlaskApp-->>FlaskApp: "Config.load_dotenv() & app.run(port=5001)"
    end
```
Sources: [package.json:9-11](), [frontend/package.json:7-7](), [frontend/vite.config.js:14-25](), [backend/app/config.py:1-30]()

---

## Docker Deployment

MiroFish provides a `Dockerfile` and `docker-compose.yml` for containerized deployment.

### Docker Image Building
The repository includes a GitHub Action workflow under `.github/workflows/docker-image.yml` for building and pushing multi-architecture Docker images to GHCR [.github/workflows/docker-image.yml:1-60](). The build context points to the project root [.github/workflows/docker-image.yml:55-56]().

### Docker Compose
To deploy the entire stack with a single command:

```bash
docker-compose up -d
```

**Configuration in `docker-compose.yml`:**
*   **Image:** `ghcr.io/666ghj/mirofish:latest` [docker-compose.yml:3-3]().
*   **Environment:** Loads the `.env` file from the host [docker-compose.yml:7-8]().
*   **Persistence:** Mounts `./backend/uploads` to `/app/backend/uploads` to persist uploaded documents and simulation logs [docker-compose.yml:13-14]().
*   **Ports:** Maps `3000` (Web UI) and `5001` (API) [docker-compose.yml:10-11]().

Sources: [docker-compose.yml:1-14](), [.github/workflows/docker-image.yml:1-60]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [backend/app/__init__.py](backend/app/__init__.py)
- [backend/app/api/__init__.py](backend/app/api/__init__.py)
- [backend/app/models/task.py](backend/app/models/task.py)
- [backend/app/utils/file_parser.py](backend/app/utils/file_parser.py)
- [backend/app/utils/logger.py](backend/app/utils/logger.py)
- [backend/run.py](backend/run.py)
- [static/image/QQ群.png](static/image/QQ群.png)
- [static/image/shanda_logo.png](static/image/shanda_logo.png)
- [static/image/武大模拟演示封面.png](static/image/武大模拟演示封面.png)
- [static/image/红楼梦模拟推演封面.jpg](static/image/红楼梦模拟推演封面.jpg)

</details>



## Purpose and Scope
This page details the architectural design and component interactions of MiroFish. It covers the decoupled Node.js/Vue.js frontend and Python/Flask backend, the organization of the three API blueprint domains (`graph`, `simulation`, and `report`), the integration with the Zep Cloud memory layer, and the execution of multi-agent social simulations via the OASIS engine.

Sources: [backend/app/__init__.py:66-69](), [README.md:155-156]()

---

## High-Level Component & Network Architecture

The MiroFish system adopts a decoupled client-server architecture. The user interface runs as a Single Page Application (SPA) on Node.js/Vue.js, typically bound to port `3000`, while the core intelligence, file processing, and simulation management reside in a Python Flask server running on port `5001` [backend/run.py:40-41](), [backend/app/__init__.py:21-43]().

Communication between the frontend API client (`frontend/src/api/index.js`) and Flask blueprints occurs over HTTP/JSON with CORS enabled for `/api/*` routes [backend/app/__init__.py:43](), [frontend/src/api/index.js:5-11]().

"System Deployment and Communication"
```mermaid
graph TD
    subgraph "Client_Side [Port 3000]"
        "Vue_SPA[Vue.js SPA]"
        "Vue_Router[Vue Router]"
        "API_Client[frontend/src/api/index.js]"
    end

    subgraph "Server_Side [Port 5001]"
        "Flask_App[backend/app/__init__.py:create_app]"
        "Blueprint_Graph[backend/app/api/graph.py:graph_bp]"
        "Blueprint_Sim[backend/app/api/simulation.py:simulation_bp]"
        "Blueprint_Report[backend/app/api/report.py:report_bp]"
        "Task_Mgr[backend/app/models/task.py:TaskManager]"
        "Proj_Mgr[backend/app/models/project.py:ProjectManager]"
    end

    subgraph "External_Infrastructure"
        "Zep_Cloud[Zep Cloud Graph Memory]"
        "LLM_API[LLM Provider / OpenAI Compatible]"
    end

    "Vue_SPA" --> "Vue_Router"
    "Vue_SPA" --> "API_Client"
    "API_Client" -- "HTTP/JSON" --> "Flask_App"

    "Flask_App" --> "Blueprint_Graph"
    "Flask_App" --> "Blueprint_Sim"
    "Flask_App" --> "Blueprint_Report"

    "Blueprint_Graph" --> "Task_Mgr"
    "Blueprint_Graph" --> "Proj_Mgr"

    "Flask_App" -- "REST/gRPC" --> "Zep_Cloud"
    "Flask_App" -- "HTTPS" --> "LLM_API"
```
Sources: [backend/app/__init__.py:19-69](), [backend/run.py:40-45](), [frontend/src/api/index.js:1-11]()

---

## Backend Domain Architecture (API Blueprints)

The Flask backend organizes its HTTP endpoints into three primary API blueprints registered under `/api` prefixes [backend/app/__init__.py:66-69]():

1.  **Graph Domain (`/api/graph`)**: Handled by `graph_bp` in `backend/app/api/graph.py`. Manages project creation, file uploads (PDF, Markdown, TXT via `FileParser`), ontology generation, and long-running graph building tasks tracked by `TaskManager` [backend/app/api/__init__.py:7](), [backend/app/api/__init__.py:11](), [backend/app/utils/file_parser.py:61-108](), [backend/app/models/task.py:56-73](). Key endpoints include `/api/graph/ontology/generate` for ontology generation [frontend/src/api/graph.js:8-16]() and `/api/graph/build` for graph construction [frontend/src/api/graph.js:24-29]().
2.  **Simulation Domain (`/api/simulation`)**: Handled by `simulation_bp` in `backend/app/api/simulation.py`. Manages environment preparation, agent profile generation (`OasisProfileGenerator`), and simulation execution control via `SimulationManager` and `SimulationRunner`. Endpoints like `/api/simulation/entities/<graph_id>` [backend/app/api/simulation.py:78-120]() allow fetching entities from the graph, and `/api/simulation/create` [backend/app/api/simulation.py:195-230]() initiates a new simulation.
3.  **Report Domain (`/api/report`)**: Handled by `report_bp`. Provides report generation, ReACT agent tool execution (`ZepToolsService`), and interactive chat workbenches.

"Backend Blueprint and Service Domain Mapping"
```mermaid
graph LR
    subgraph "API_Blueprints [backend/app/api/__init__.py]"
        "graph_bp[/api/graph]"
        "simulation_bp[/api/simulation]"
        "report_bp[/api/report]"
    end

    subgraph "Core_Services [backend/app/services/]"
        "OntoGen[OntologyGenerator]"
        "GraphBuild[GraphBuilderService]"
        "TextProc[TextProcessor]"
        "FileParse[FileParser]"
        "ZepEntRead[ZepEntityReader]"
        "SimMgr[SimulationManager]"
        "OasisProfGen[OasisProfileGenerator]"
        "SimConfigGen[SimulationConfigGenerator]"
        "SimRun[SimulationRunner]"
        "ZepGraphMemUpd[ZepGraphMemoryManager]"
    end

    "graph_bp" -- "POST /ontology/generate" --> "OntoGen"
    "graph_bp" -- "POST /build" --> "GraphBuild"
    "graph_bp" --> "TextProc"
    "graph_bp" --> "FileParse"

    "simulation_bp" -- "GET /entities/<graph_id>" --> "ZepEntRead"
    "simulation_bp" -- "POST /create" --> "SimMgr"
    "simulation_bp" --> "OasisProfGen"
    "simulation_bp" --> "SimConfigGen"
    "simulation_bp" --> "SimRun"
    "simulation_bp" --> "ZepGraphMemUpd"
```
Sources: [backend/app/__init__.py:66-69](), [backend/app/api/__init__.py:7-13](), [backend/app/api/graph.py:16-27](), [backend/app/api/simulation.py:13-22](), [backend/app/api/simulation.py:78-120](), [backend/app/api/simulation.py:195-230](), [frontend/src/api/graph.js:8-16](), [frontend/src/api/graph.js:24-29]()

---

## Memory Layer: Zep Cloud Integration

Zep Cloud acts as the persistent graph memory layer for MiroFish.

*   **Knowledge Ingestion**: Extracted entities, relationships, and text chunks are committed to Zep Cloud during graph building via `GraphBuilderService`.
*   **Action Synchronization**: During simulation, agent interactions and posts are converted into episodic memory and synchronized back to Zep via `ZepGraphMemoryUpdater` (`ZepGraphMemoryManager`) [backend/app/api/graph.py:27]().
*   **Graph Lifecycle & Concurrency**: The backend protects graph resources using thread synchronization primitives (`graph_lifecycle_lock` and active consumer checking in `_active_graph_consumers`) to prevent deletion while reports or simulations are active [backend/app/api/graph.py:22-74](). The `ZepEntityReader` service [backend/app/services/zep_entity_reader.py]() is responsible for querying and filtering entities from Zep Cloud, as seen in the `/api/simulation/entities/<graph_id>` endpoint [backend/app/api/simulation.py:78-120]().

Sources: [backend/app/api/graph.py:22-95](), [backend/app/api/simulation.py:13](), [backend/app/api/simulation.py:78-120]()

---

## Simulation Execution Engine (OASIS Integration)

MiroFish interfaces with the OASIS simulation engine to execute parallel multi-agent social network simulations (Twitter and Reddit).

*   **Process Spawning**: `SimulationRunner` launches parallel background simulation scripts (e.g., `run_parallel_simulation.py`) using subprocesses configured via `simulation_config.json`.
*   **Process Cleanup**: Flask app initialization registers an automatic cleanup handler (`SimulationRunner.register_cleanup()`) to guarantee child process termination upon server shutdown [backend/app/__init__.py:45-47]().
*   **IPC and Monitoring**: The system uses file-based states (`state.json`, `run_state.json`) and inter-process communication wrappers (`SimulationIPCClient`, `ParallelIPCHandler`) to feed manual user actions (such as `interview` prompts) into the running simulation [backend/app/api/graph.py:25-26]().
*   **Simulation State Management**: The `SimulationManager` class [backend/app/services/simulation_manager.py:128]() is central to managing the lifecycle of a simulation, including creating, loading, and updating `SimulationState` objects [backend/app/services/simulation_manager.py:45-101](). It handles the generation of agent profiles (`OasisProfileGenerator`) and simulation configuration (`SimulationConfigGenerator`) [backend/app/services/simulation_manager.py:18-19]().

"Simulation Management and OASIS Integration"
```mermaid
graph TD
    subgraph "Backend Flask App"
        "SimMgr[SimulationManager]"
        "SimRun[SimulationRunner]"
        "OasisProfGen[OasisProfileGenerator]"
        "SimConfigGen[SimulationConfigGenerator]"
        "ZepEntRead[ZepEntityReader]"
    end

    subgraph "Simulation Data"
        "SimState[state.json]"
        "RunState[run_state.json]"
        "TwitterProfiles[twitter_profiles.csv]"
        "RedditProfiles[reddit_profiles.json]"
        "SimConfig[simulation_config.json]"
    end

    subgraph "OASIS Engine"
        "OASIS_Scripts[run_parallel_simulation.py]"
        "IPC_Client[SimulationIPCClient]"
        "IPC_Handler[ParallelIPCHandler]"
    end

    "SimMgr" -- "Creates/Loads" --> "SimState"
    "SimMgr" -- "Generates" --> "OasisProfGen"
    "SimMgr" -- "Generates" --> "SimConfigGen"
    "SimMgr" -- "Reads Entities" --> "ZepEntRead"

    "OasisProfGen" -- "Writes" --> "TwitterProfiles"
    "OasisProfGen" -- "Writes" --> "RedditProfiles"
    "SimConfigGen" -- "Writes" --> "SimConfig"

    "SimRun" -- "Reads" --> "SimState"
    "SimRun" -- "Reads" --> "SimConfig"
    "SimRun" -- "Spawns" --> "OASIS_Scripts"
    "SimRun" -- "Monitors/Controls" --> "IPC_Client"
    "OASIS_Scripts" -- "Communicates" --> "IPC_Handler"
    "IPC_Handler" -- "Updates" --> "RunState"
```
Sources: [backend/app/__init__.py:45-47](), [backend/app/api/graph.py:25-26](), [backend/app/services/simulation_manager.py:128](), [backend/app/services/simulation_manager.py:45-101](), [backend/app/services/simulation_manager.py:18-19](), [backend/tests/test_platform_profiles.py:23-31](), [backend/tests/test_platform_profiles.py:34-39]()

---

## Configuration & Technical Infrastructure

### Configuration Management
The application validates environment settings at startup through `Config.validate()` in `backend/app/config.py`, ensuring required parameters such as `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL_NAME`, and `ZEP_API_KEY` are present before launching Flask or validating tasks [backend/run.py:27-34]().

### Logging & Error Handling
*   **Unified Logging**: `setup_logger` in `backend/app/utils/logger.py` configures dual logging output (rotating file handler at `logs/YYYY-MM-DD.log` and UTF-8 stdout console streaming) with distinct formatters [backend/app/utils/logger.py:30-88](). The `_ensure_utf8_stdout` function [backend/app/utils/logger.py:13-23]() specifically addresses Windows console encoding issues.
*   **Request Lifecycle Interceptors**: Flask middleware hooks (`@app.before_request` and `@app.after_request`) record incoming HTTP verbs, paths, and payloads to trace execution flow [backend/app/__init__.py:52-63]().

Sources: [backend/run.py:27-34](), [backend/app/utils/logger.py:30-88](), [backend/app/utils/logger.py:13-23](), [backend/app/__init__.py:52-63]()

---

# Page: Repository Tooling & CI

# Repository Tooling & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/star-history/history.json](.github/star-history/history.json)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [scripts/fetch_star_count.py](scripts/fetch_star_count.py)
- [scripts/star_history.py](scripts/star_history.py)
- [static/image/Screenshot/运行截图1.png](static/image/Screenshot/运行截图1.png)
- [static/image/Screenshot/运行截图2.png](static/image/Screenshot/运行截图2.png)
- [static/image/Screenshot/运行截图3.png](static/image/Screenshot/运行截图3.png)
- [static/image/Screenshot/运行截图4.png](static/image/Screenshot/运行截图4.png)
- [static/image/Screenshot/运行截图5.png](static/image/Screenshot/运行截图5.png)
- [static/image/Screenshot/运行截图6.png](static/image/Screenshot/运行截图6.png)
- [static/image/star-history-dark.svg](static/image/star-history-dark.svg)
- [static/image/star-history-light.svg](static/image/star-history-light.svg)
- [tests/test_local_star_count_fetch.py](tests/test_local_star_count_fetch.py)

</details>



This section covers the auxiliary repository infrastructure outside the core application code for MiroFish. This includes GitHub Actions workflows (`.github/workflows/update-star-history.yml`), standalone automation scripts under `scripts/` (`scripts/star_history.py`, `scripts/fetch_star_count.py`), corresponding test suites under `tests/`, localization metadata registries (`locales/languages.json`), and static assets/visualizations.

---

## 1. GitHub Actions Workflows & Automation

The repository relies on automated GitHub Actions workflows to maintain repository health metrics and documentation artifacts without human intervention. The primary workflow governing auxiliary state is `.github/workflows/update-star-history.yml`, which handles bi-monthly updates to the repository's Star History visualization.

### Workflow Execution Lifecycle

The workflow triggers on a bi-monthly cron schedule (`17 3 1,16 * *`) or via manual dispatch (`workflow_dispatch`). It employs strict conditional checks to execute only on the default branch of the upstream repository (`666ghj/MiroFish`).
[update-star-history.yml:3-7]()

```mermaid
graph TD
    A["Scheduled / Manual Trigger"/.github/workflows/update-star-history.yml/] --> B["Checkout Default Branch"/.github/workflows/update-star-history.yml:40-62]
    B --> C["Run Star History Tests" /tests/test_local_star_history.py/]
    C --> D["Fetch Star Count" /scripts/fetch_star_count.py/]
    D --> E["Record Snapshot & Render SVGs" /scripts/star_history.py/]
    E --> F["Verify Allowlist Constraints"/.github/workflows/update-star-history.yml:129-136]
    F --> G["Commit & Push Allowlist Artifacts"/.github/workflows/update-star-history.yml:166-190]

    sub5["Natural Language to Code Entity Space"]
    style sub5 fill:none,stroke:none
```
Sources: [.github/workflows/update-star-history.yml:1-190](), [scripts/fetch_star_count.py:1-146](), [scripts/star_history.py:1-57]()

Key security and integrity controls implemented within `.github/workflows/update-star-history.yml`:
- **Unprivileged Checkouts**: Public commits are fetched without broad tokens using explicit git initialization and detached HEAD verification [update-star-history.yml:40-62]().
- **Checksum Verification**: The `fetch_star_count.py` script is verified against a hardcoded SHA-256 hash prior to execution [update-star-history.yml:81-84]().
- **Strict Path Allowlisting**: Only `.github/star-history/history.json`, `static/image/star-history-light.svg`, and `static/image/star-history-dark.svg` are permitted to change during the workflow run [update-star-history.yml:129-136]().

Sources: [.github/workflows/update-star-history.yml:1-207]()

---

## 2. Star History Scripts & Data Pipeline

The star-history system is split into two standalone Python utilities in `scripts/`: `fetch_star_count.py` and `star_history.py`.

### Standalone Star Count Fetcher (`fetch_star_count.py`)

`fetch_star_count.py` retrieves the repository's aggregate star count (`stargazers_count`) from the GitHub REST API using Python's standard library (`urllib.request`). It avoids external dependencies and enforces strict security and error containment rules.

```mermaid
graph TD
    A["main()" scripts/fetch_star_count.py:126-143] --> B["fetch_star_count()" scripts/fetch_star_count.py:72-123]
    B --> C["_build_opener()" scripts/fetch_star_count.py:36-37]
    C --> D["NoRedirectHandler" scripts/fetch_star_count.py:29-33]
    D --> E["urllib.request.urlopen()" scripts/fetch_star_count.py:88]
    E --> F["_read_response()" scripts/fetch_star_count.py:56-70]
    F --> G["json.loads()" scripts/fetch_star_count.py:114]
    G --> H["Return stargazers_count Int" scripts/fetch_star_count.py:123]

    sub6["Natural Language to Code Entity Space"]
    style sub6 fill:none,stroke:none
```
Sources: [scripts/fetch_star_count.py:29-123]()

Key architectural components of `fetch_star_count.py`:
- `NoRedirectHandler`: Inherits from `urllib.request.HTTPRedirectHandler` and returns `None` on redirect requests to prevent credential leaks to arbitrary domains [scripts/fetch_star_count.py:29-33]().
- `FetchError`: Custom runtime exception ensuring that response payloads or token secrets are never leaked into standard error logs [scripts/fetch_star_count.py:25-27]().
- Payload validation: Enforces `MAX_HTTP_BYTES = 1_000_000` and verifies that the JSON payload contains an integer `stargazers_count` greater than or equal to zero [scripts/fetch_star_count.py:21-123]().

Sources: [scripts/fetch_star_count.py:1-146]()

### Star History Management & SVG Rendering (`star_history.py`)

`star_history.py` manages the historical dataset (`.github/star-history/history.json`) and compiles self-contained SVG charts for both light and dark themes (`static/image/star-history-light.svg`, `static/image/star-history-dark.svg`).

- **Backfill Mode**: Queries pagination cursors to reconstruct daily historical data points [scripts/star_history.py:9-83]().
- **Record Mode**: Accepts aggregate counts via `--count-file` and appends or updates the current daily interval snapshot [scripts/star_history.py:105-108]().
- **Renderer**: Injects embedded avatars and watermark assets (`OWNER_AVATAR_BASE64`, `WATERMARK_LOGO_BASE64`) to produce fully offline-capable SVG output [scripts/star_history.py:46-64]().

Sources: [scripts/star_history.py:1-64](), [.github/star-history/history.json:1-330]()

---

## 3. Tooling Validation & Test Suite

The repository includes dedicated test suites under `tests/` to guarantee the correctness, security boundaries, and determinism of auxiliary scripts.

| Test File | Target Script | Key Verification Areas |
| :--- | :--- | :--- |
| `tests/test_local_star_count_fetch.py` | `scripts/fetch_star_count.py` | Standalone stdlib-only constraints, redirect refusal, sanitization of malformed JSON, and exception safety. |
| `tests/test_local_star_history.py` | `scripts/star_history.py` | Backfill historical computations, edge case paging, schema validation, and fail-closed state consistency. |

Sources: [tests/test_local_star_count_fetch.py:1-178](), [tests/test_local_star_history.py:1-198]()

---

## 4. Localization Registry

Localization configurations for the application are centralized under `locales/languages.json`. This registry provides language labels and system instruction prompts consumed by backend LLM components and frontend internationalization modules.

```json
{
  "zh": {
    "label": "中文",
    "llmInstruction": "请使用中文回答。"
  },
  "en": {
    "label": "English",
    "llmInstruction": "Please respond in English."
  }
}
```
Sources: [locales/languages.json:1-30]()

Supported languages include Chinese (`zh`), English (`en`), Spanish (`es`), French (`fr`), Portuguese (`pt`), Russian (`ru`), and German (`de`) [locales/languages.json:1-30]().

Sources: [locales/languages.json:1-30]()

---

## 5. Static Assets & Compliance Artifacts

The `static/` directory contains generated repository imagery, watermarks, and cryptographic metadata files:
- **Star History Charts**: `static/image/star-history-light.svg` and `static/image/star-history-dark.svg` provide pre-rendered SVG charts corresponding to `.github/star-history/history.json` [static/image/star-history-light.svg:1](), [static/image/star-history-dark.svg:1]().
- **Screenshot Images**: The `static/image/Screenshot/` directory contains various screenshots of the application, such as `运行截图1.png` [static/image/Screenshot/运行截图1.png:1](), `运行截图2.png` [static/image/Screenshot/运行截图2.png:1](), `运行截图3.png` [static/image/Screenshot/运行截图3.png:1](), `运行截图4.png` [static/image/Screenshot/运行截图4.png:1](), `运行截图5.png`(), and `运行截图6.png` [static/image/Screenshot/运行截图6.png:1](). These images likely serve as visual documentation or marketing material.
- **Third-Party Notices**: `LICENSE` documents the GNU Affero General Public License, Version 3, under which the project is licensed [LICENSE:1-143]().

Sources: [static/image/star-history-light.svg:1-1](), [static/image/star-history-dark.svg:1-1](), [static/image/Screenshot/运行截图6.png:1-35](), [static/image/Screenshot/运行截图4.png:1-21](), [static/image/Screenshot/运行截图1.png:1-20](), [static/image/Screenshot/运行截图3.png:1-29](), [static/image/Screenshot/运行截图2.png:1-27](), [LICENSE:1-143]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/package.json](frontend/package.json)
- [frontend/public/icon.png](frontend/public/icon.png)
- [frontend/src/App.vue](frontend/src/App.vue)
- [frontend/src/assets/logo/MiroFish_logo_left.jpeg](frontend/src/assets/logo/MiroFish_logo_left.jpeg)
- [frontend/src/i18n/index.js](frontend/src/i18n/index.js)
- [frontend/src/main.js](frontend/src/main.js)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



The MiroFish frontend is a Single Page Application (SPA) built with **Vue.js 3** and **Vite**. It serves as the primary interface for managing the end-to-end simulation lifecycle, from document ingestion to interactive report analysis. The application follows a structured five-step workflow, guiding users through graph construction, environment setup, execution, and final interaction.

## Core Technology Stack

The frontend is decoupled from the backend and communicates via a RESTful API layer.

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | `Vue.js 3` | Component-based UI architecture [[frontend/package.json:14-14]]() |
| **Routing** | `Vue Router 4` | SPA navigation and view management [[frontend/src/main.js:8-8]]() |
| **Build Tool** | `Vite` | Development server and bundling [[frontend/vite.config.js:6-25]]() |
| **HTTP Client** | `Axios` | Backend API communication [[frontend/package.json:12-12]]() |
| **Visualization** | `D3.js` | Knowledge graph rendering [[frontend/package.json:13-13]]() |
| **Internationalization** | `vue-i18n` | Multi-language support [[frontend/package.json:15-15]]() |

Sources: [[frontend/package.json:11-17]](), [[frontend/vite.config.js:1-26]](), [[frontend/src/main.js:1-11]]()

## Routing & View Hierarchy

The application uses `vue-router` to manage the transition between simulation stages. Each route corresponds to a major phase of the MiroFish workflow. The global state is managed within individual views or passed via route parameters like `projectId` and `simulationId`. The main application entry point is `frontend/src/main.js` which mounts the root `App.vue` component, responsible for rendering the `router-view` [[frontend/src/App.vue:2-2]]().

### Navigation Map
The following diagram maps the logical application flow to the specific Vue components and route definitions.

**Application Flow to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Project"]
        Build["Build Knowledge Graph"]
        Setup["Configure Agents"]
        Run["Run Simulation"]
        Analyze["Analyze Results"]
        Chat["Interact with World"]
    end

    subgraph "Code Entity Space (Vue Router)"
        Home["Home.vue (/)"]
        Process["MainView.vue (/process/:projectId)"]
        Simulation["SimulationView.vue (/simulation/:simulationId)"]
        SimulationRun["SimulationRunView.vue (/simulation/:simulationId/start)"]
        Report["ReportView.vue (/report/:reportId)"]
        Interaction["InteractionView.vue (/interaction/:reportId)"]
    end

    Start --> Home
    Build --> Process
    Setup --> Simulation
    Run --> SimulationRun
    Analyze --> Report
    Chat --> Interaction

    Home -.->|push| Process
    Process -.->|simulationId| Simulation
    Simulation -.->|start| SimulationRun
    SimulationRun -.->|reportId| Report
    Report -.-> Interaction
```
Sources: [[frontend/src/router/index.js:9-45]](), [[frontend/src/main.js:8-8]](), [[frontend/src/App.vue:1-3]]()

## Five-Step Workflow UI

The UI is organized around a linear progression model, ensuring that complex backend operations are presented clearly.

### 1. Project Initialization
The landing page handles the ingestion of "Reality Seeds" (PDF, MD, TXT files) and the initial simulation requirement. It initiates the project workflow by preparing data for the graph construction phase.
*   For details, see [Home & Project Initialization](#2.1)
*   **Key Components:** `Home.vue` [[frontend/src/router/index.js:10-14]]()

### 2. Graph Construction
This phase visualizes the transformation of unstructured text into a structured knowledge graph. It features a split-view layout with a real-time graph panel and task progress monitor.
*   For details, see [Graph Construction UI (Step 1)](#2.2)
*   **Key Components:** `MainView.vue` [[frontend/src/router/index.js:15-20]]()

### 3. Environment Setup
Users configure simulation parameters and monitor the generation of agent personas. The UI manages the transition from entity extraction to profile generation via `prepareSimulation` [[frontend/src/api/simulation.js:15-17]]().
*   For details, see [Environment Setup UI (Step 2)](#2.3)
*   **Key Components:** `SimulationView.vue` [[frontend/src/router/index.js:21-26]]()

### 4. Simulation Execution
A dual-timeline interface displays live actions from Twitter and Reddit agents. The UI performs high-frequency polling via `getRunStatusDetail` [[frontend/src/api/simulation.js:109-111]]() to render agent activities.
*   For details, see [Simulation Execution UI (Step 3)](#2.4)
*   **Key Components:** `SimulationRunView.vue` [[frontend/src/router/index.js:27-32]]()

### 5. Report & Interaction
The final stage provides an interactive workbench. Users can read generated analysis or chat with the "Report Agent" to query simulation memory using `chatWithReport` [[frontend/src/api/report.js:49-51]]().
*   For details, see [Report & Interaction UI (Steps 4 & 5)](#2.5)
*   **Key Components:** `ReportView.vue` [[frontend/src/router/index.js:33-38]](), `InteractionView.vue` [[frontend/src/router/index.js:39-44]]()

Sources: [[frontend/src/router/index.js:9-45]]()

## Shared Infrastructure

### API Client Layer
All backend communication is centralized in `src/api/`.
*   **Simulation Management:** `simulation.js` handles creation, preparation, and execution [[frontend/src/api/simulation.js:1-189]]().
*   **Reporting & Logs:** `report.js` manages report generation and incremental log fetching [[frontend/src/api/report.js:1-52]]().
*   **Proxy Configuration:** The Vite dev server proxies `/api` requests to the Flask backend at `http://localhost:5001` [[frontend/vite.config.js:17-23]]().
*   For details, see [Frontend API Client Layer](#2.6)

The following diagram bridges user-facing workflow operations to specific API module functions in the codebase.

**Workflow Operations to API Client Functions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        OpCreate["Create Simulation Job"]
        OpPrepare["Prepare Agent Environment"]
        OpRun["Execute Simulation Run"]
        OpReport["Generate Analytics Report"]
    end

    subgraph "Code Entity Space (frontend/src/api/)"
        ApiSimCreate["createSimulation()"]
        ApiSimPrep["prepareSimulation()"]
        ApiSimStart["startSimulation()"]
        ApiRepGen["generateReport()"]
    end

    OpCreate --> ApiSimCreate
    OpPrepare --> ApiSimPrep
    OpRun --> ApiSimStart
    OpReport --> ApiRepGen

    style ApiSimCreate fill:#f9f,stroke:#333,stroke-width:2px
    style ApiSimPrep fill:#f9f,stroke:#333,stroke-width:2px
    style ApiSimStart fill:#f9f,stroke:#333,stroke-width:2px
    style ApiRepGen fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [[frontend/src/api/simulation.js:7-17]](), [[frontend/src/api/simulation.js:85-87]](), [[frontend/src/api/report.js:7-9]]()

### Internationalization (i18n)
The frontend supports multiple languages using `vue-i18n` [[frontend/package.json:15-15]](). Language files are loaded dynamically from the `locales` directory, and the default locale is set based on `localStorage` or defaults to Chinese (`zh`) [[frontend/src/i18n/index.js:17-22]]().
*   For details, see [Frontend API Client Layer](#2.6)

**i18n Module Structure**
```mermaid
graph TD
    A[frontend/src/main.js] --> B{createI18n}
    B --> C[frontend/src/i18n/index.js]
    C --> D[locales/languages.json]
    C --> E[locales/*.json]
    D -- "Defines available locales" --> C
    E -- "Contains translation messages" --> C
    C -- "Exports i18n instance" --> A
    A -- "Uses i18n instance" --> F[App.vue and other components]
```
Sources: [[frontend/src/i18n/index.js:1-27]](), [[frontend/src/main.js:9-9]](), [[frontend/package.json:15-15]]()

### State Management & Lifecycle
The application manages complex lifecycles like polling for simulation status or logs using component-level state.
*   **Polling:** Components use timers for real-time updates, such as `getRunStatusDetail` [[frontend/src/api/simulation.js:109-111]]() and `getAgentLog` [[frontend/src/api/report.js:24-26]]().
*   **Incremental Updates:** Logs are fetched incrementally using `fromLine` parameters to minimize payload size [[frontend/src/api/report.js:24-35]]().
*   **Environment Management:** The UI provides controls for starting [[frontend/src/api/simulation.js:85-87]](), stopping [[frontend/src/api/simulation.js:93-95]](), and closing simulation environments [[frontend/src/api/simulation.js:161-163]]().

Sources: [[frontend/src/api/simulation.js:1-189]](), [[frontend/src/api/report.js:1-52]]()

---

# Page: Home & Project Initialization

# Home & Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/HistoryDatabase.vue](frontend/src/components/HistoryDatabase.vue)
- [frontend/src/components/Step1GraphBuild.vue](frontend/src/components/Step1GraphBuild.vue)
- [frontend/src/store/pendingUpload.js](frontend/src/store/pendingUpload.js)
- [frontend/src/views/Home.vue](frontend/src/views/Home.vue)

</details>



The **Home & Project Initialization** phase serves as the entry point for the MiroFish simulation lifecycle. It facilitates the ingestion of "reality seeds" (unstructured documents) and the definition of simulation requirements. This stage focuses on data staging and navigation preparation rather than immediate processing, ensuring a smooth transition to the heavy computational tasks of graph construction.

## Home.vue Landing Page

The landing page provides a dual-purpose interface: a marketing "Hero" section and a functional "Interaction Console." The console is where users initialize new simulation projects by providing the necessary context and data [frontend/src/views/Home.vue:57-127]().

### Data Ingestion (Reality Seeds)
The system supports multiple file formats for ground-truth data, referred to in the UI as "Reality Seeds" [frontend/src/views/Home.vue:132]().
*   **Supported Formats**: PDF, Markdown (MD), and Plain Text (TXT) [frontend/src/views/Home.vue:148]().
*   **Interaction**: Users can drag-and-drop files into the `upload-zone` or use a standard file browser via `triggerFileInput` which activates the hidden `fileInput` ref [frontend/src/views/Home.vue:136-152]().
*   **State Management**: Selected files are stored in a local `files` array within the component before being committed to the global store [frontend/src/views/Home.vue:160-167]().

### Simulation Requirements
Users define the objective of the simulation through a natural language prompt in the text area [frontend/src/views/Home.vue:180-186](). This requirement serves as the guiding context for the `ReportAgent` and the `SimulationConfigGenerator` in later stages.

### UI Localization and Navigation
The landing page includes a `LanguageSwitcher` component to toggle between supported locales (e.g., English, Chinese) [frontend/src/views/Home.vue:7](). This component manages the `locale` state via `vue-i18n` and persists the selection in `localStorage`.

**Project Initialization Data Flow**
The following diagram illustrates how user input is captured and transitioned from the Home view to the staging area.

```mermaid
graph TD
    subgraph "Home.vue (View Layer)"
        A["handleFileSelect()"] -->|File Objects| B["files Array"]
        C["v-model"] -->|String| D["formData.simulationRequirement"]
        E["startSimulation()"] -->|Triggers| F["setPendingUpload()"]
    end

    subgraph "pendingUpload.js (Store Layer)"
        F --> G["state.files"]
        F --> H["state.simulationRequirement"]
        F --> I["state.isPending = true"]
    end

    subgraph "Navigation"
        I --> J["router.push('/process')"]
    end
```
Sources: [frontend/src/views/Home.vue:144-191](), [frontend/src/store/pendingUpload.js:7-17]()

## Staging & Store Management

MiroFish uses a specialized store, `pendingUpload.js`, to stage data during the transition from the Home view to the Process view. This prevents data loss during route changes and allows the Process view to handle the actual multi-part API requests (file uploads followed by project creation).

### pendingUpload Store
The store is implemented using Vue 3's `reactive` state [frontend/src/store/pendingUpload.js:5-11]().

| Function | Role | File Reference |
| :--- | :--- | :--- |
| `setPendingUpload` | Stashes files and text requirements into the reactive state. | [frontend/src/store/pendingUpload.js:13-17]() |
| `getPendingUpload` | Retrieves the current staged data for the Process view. | [frontend/src/store/pendingUpload.js:19-25]() |
| `clearPendingUpload` | Resets the state after successful project initialization. | [frontend/src/store/pendingUpload.js:27-31]() |

Sources: [frontend/src/store/pendingUpload.js:1-33]()

## Project Initialization Logic

When the "Start Engine" button (`startSimulation`) is clicked in `Home.vue`, the system performs validation before navigating [frontend/src/views/Home.vue:189-193]().

1.  **Validation**: The `canSubmit` computed property ensures that at least one file is selected and a simulation requirement is provided.
2.  **Staging**: The `setPendingUpload` function is called to move data from the component's local state to the `pendingUpload` store [frontend/src/store/pendingUpload.js:13-17]().
3.  **Navigation**: The application uses `vue-router` to navigate to the `/process` route [frontend/src/views/Home.vue:203](), where the `Process.vue` component will take over to initiate the backend API calls.

**Code Entity Association: Home to Store**
This diagram bridges the UI event handlers to the underlying state management entities.

```mermaid
graph LR
    subgraph "frontend/src/views/Home.vue"
        UI_BTN["startSimulation()"]
        UI_FILES["files: File[]"]
        UI_REQ["formData.simulationRequirement"]
    end

    subgraph "frontend/src/store/pendingUpload.js"
        STORE_STATE["state: reactive"]
        SET_FUNC["setPendingUpload(files, req)"]
    end

    UI_BTN --> SET_FUNC
    UI_FILES -.->|passed to| SET_FUNC
    UI_REQ -.->|passed to| SET_FUNC
    SET_FUNC -->|updates| STORE_STATE
```
Sources: [frontend/src/views/Home.vue:189-191](), [frontend/src/store/pendingUpload.js:5-17]()

## Historical Project Retrieval

The `HistoryDatabase.vue` component allows users to jump into existing project lifecycles. It visualizes the progress of past simulations using status icons:
*   **Graph Construction**: Represented by `project_id` availability [frontend/src/components/HistoryDatabase.vue:38-40](). This corresponds to the completion of Step 1, as seen in `Step1GraphBuild.vue` [frontend/src/components/Step1GraphBuild.vue:109-144]().
*   **Environment Setup**: Represented by a standard status icon [frontend/src/components/HistoryDatabase.vue:42-44]().
*   **Analysis Report**: Represented by `report_id` availability [frontend/src/components/HistoryDatabase.vue:47-49]().

When a historical project is selected, the user is presented with a modal that allows direct navigation to specific steps (Step 1: Graph via `goToProject`, Step 2: Simulation via `goToSimulation`, or Step 4: Report via `goToReport`) depending on the project's completion state [frontend/src/components/HistoryDatabase.vue:154-181]().

**Navigation Mapping from History**
The component maps project state attributes to specific frontend routes.

| Backend Attribute | Frontend Action | Destination |
| :--- | :--- | :--- |
| `project_id` | `goToProject` | `/process` (with Step 1 active) |
| `simulation_id` | `goToSimulation` | `/simulation-run` |
| `report_id` | `goToReport` | `/interaction` |

Sources: [frontend/src/components/HistoryDatabase.vue:1-167](), [frontend/src/components/Step1GraphBuild.vue:1-152]()

---

# Page: Graph Construction UI (Step 1)

# Graph Construction UI (Step 1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/GraphPanel.vue](frontend/src/components/GraphPanel.vue)
- [frontend/src/components/HistoryDatabase.vue](frontend/src/components/HistoryDatabase.vue)
- [frontend/src/components/Step1GraphBuild.vue](frontend/src/components/Step1GraphBuild.vue)
- [frontend/src/components/Step3Simulation.vue](frontend/src/components/Step3Simulation.vue)
- [frontend/src/views/MainView.vue](frontend/src/views/MainView.vue)
- [frontend/src/views/Process.vue](frontend/src/views/Process.vue)

</details>





This page details the implementation of the first stage of the MiroFish simulation lifecycle: Knowledge Graph construction. This phase involves transforming raw uploaded documents into a structured GraphRAG (Retrieval-Augmented Generation) memory layer using LLM-driven ontology generation and entity extraction.

## Overview of Step 1 Workflow

The Graph Construction UI is primarily managed by `MainView.vue`, which acts as the layout orchestrator, `Process.vue`, which handles specialized process workflows, and `Step1GraphBuild.vue`, which provides the step-by-step workbench controls [frontend/src/views/MainView.vue:39-75](), [frontend/src/views/Process.vue:1-50](), [frontend/src/components/Step1GraphBuild.vue:1-152](). The process is divided into two major phases: **Ontology Generation** and **Graph Building**.

### Component Hierarchy
- **MainView.vue**: The parent container managing the split-view layout, multi-step progress, and global polling state [frontend/src/views/MainView.vue:39-75]().
- **Process.vue**: Alternative process view handling navigation and real-time canvas integration [frontend/src/views/Process.vue:1-44]().
- **GraphPanel.vue**: A D3.js-based visualization component that renders the knowledge graph and interactive node details in real-time [frontend/src/components/GraphPanel.vue:1-20]().
- **Step1GraphBuild.vue**: The functional workbench for Step 1, displaying ontology tags, build progress, and navigation to Step 2 [frontend/src/components/Step1GraphBuild.vue:1-152]().
- **HistoryDatabase.vue**: Provides entry points to re-enter existing projects into Step 1 or Step 2 based on their completion status [frontend/src/components/HistoryDatabase.vue:154-180]().

### Data Flow: Natural Language to Graph Entities
The following diagram illustrates how natural language requirements and documents are processed into code entities and visualized in the UI.

**Data Transformation Diagram**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Uploads PDF or TXT"]
        B["Simulation Requirements"]
    end

    subgraph "Frontend_State_Code_Entity_Space"
        C["pendingUpload Store"]
        D["projectData Ref"]
        E["graphData Ref"]
        L["systemLogs Ref"]
    end

    subgraph "API_Layer_graph_js"
        F["generateOntology()"]
        G["buildGraph()"]
        H["getTaskStatus()"]
        J["getGraphData()"]
    end

    A & B --> C
    C -- "POST /api/graph/ontology/generate" --> F
    F --> D
    D -- "POST /api/graph/build" --> G
    G -- "Polling every 2s" --> H
    H -- "Update currentPhase or buildProgress" --> D
    J -- "Polling every 5s" --> E
    E -- "Render" --> I["GraphPanel D3.js"]
    D & H -- "addLog()" --> L
```
Sources: [frontend/src/views/MainView.vue:185-230](), [frontend/src/api/graph.js:8-54](), [frontend/src/views/MainView.vue:146-153]()

---

## Split-View Layout Implementation

`MainView.vue` implements a dynamic layout system using three modes: `graph`, `split`, and `workbench` [frontend/src/views/MainView.vue:95-95]().

- **Split Mode**: The default view where `GraphPanel` (Left) and `Step1GraphBuild` (Right) share the screen 50/50 [frontend/src/views/MainView.vue:121-122]().
- **Graph Mode**: Maximizes the `GraphPanel` to 100% width [frontend/src/views/MainView.vue:119]().
- **Workbench Mode**: Maximizes the functional step component to 100% width [frontend/src/views/MainView.vue:125]().

The transition is handled via computed styles `leftPanelStyle` and `rightPanelStyle` using CSS transforms and opacity for smooth UI scaling [frontend/src/views/MainView.vue:118-128]().

Sources: [frontend/src/views/MainView.vue:95-128]()

---

## Phase 1: Ontology Generation

When a project is initialized with `currentProjectId.value === 'new'`, the system retrieves files from the `pendingUpload` store and calls the `generateOntology` API [frontend/src/views/MainView.vue:194-212]().

1. **UI State**: `currentPhase` is set to `0` (Ontology phase) [frontend/src/views/MainView.vue:204]().
2. **Display**: `Step1GraphBuild.vue` renders the "Ontology Generation" card as active [frontend/src/components/Step1GraphBuild.vue:5-15]().
3. **Result**: Once the LLM returns the ontology, it is stored in `projectData.value.ontology`. The UI displays generated `entity_types` and `edge_types` as clickable tags [frontend/src/components/Step1GraphBuild.vue:77-104]().
4. **Interaction**: Users can click tags to view descriptions, attributes, and source/target connections in a detail overlay [frontend/src/components/Step1GraphBuild.vue:31-74]().

Sources: [frontend/src/views/MainView.vue:204-216](), [frontend/src/components/Step1GraphBuild.vue:77-104](), [frontend/src/api/graph.js:8-17]()

---

## Phase 2: Graph Building & Dual Polling

After ontology generation, the system automatically triggers `handleBuildGraph()` [frontend/src/views/MainView.vue:223-238](). This initiates a long-running backend task managed by `GraphBuilderService`. To keep the UI responsive, `MainView.vue` implements a **Dual Polling Mechanism**.

### Polling Logic
1. **Task Status Polling (`pollTimer`)**: Calls `getTaskStatus(currentProjectId.value)` every 2 seconds to update the percentage progress and transition `currentPhase` to `2` (Complete) [frontend/src/views/MainView.vue:246-267]().
2. **Graph Data Polling (`graphPollTimer`)**: Calls `getGraphData(currentProjectId.value)` every 5 seconds to fetch the latest nodes and edges extracted by the backend [frontend/src/views/MainView.vue:273-288]().

**Polling Sequence Diagram**
```mermaid
sequenceDiagram
    participant UI as "MainView.vue"
    participant API as "graph.js API Client"
    participant BE as "Flask Backend TaskManager"

    UI->>API: "buildGraph(projectId)"
    API->>BE: "POST /api/graph/build"
    BE-->>UI: "success: true, task_id"
    
    loop "Every 2s (Status)"
        UI->>API: "getTaskStatus(projectId)"
        API->>BE: "GET /api/graph/task/{taskId}"
        BE-->>UI: "progress: 45, phase: 1"
        Note over UI: "Update buildProgress Ref"
    end

    loop "Every 5s (Data)"
        UI->>API: "getGraphData(projectId)"
        API->>BE: "GET /api/graph/data/{graphId}"
        BE-->>UI: "nodes: [...], edges: [...]"
        UI->>UI: "Update graphData Ref"
    end
```
Sources: [frontend/src/views/MainView.vue:240-288](), [frontend/src/api/graph.js:24-54]()

---

## GraphPanel Visualization (D3.js)

The `GraphPanel.vue` component is responsible for rendering the Knowledge Graph using an SVG-based D3 force-directed layout [frontend/src/components/GraphPanel.vue:1-20]().

### Key Features
- **Real-time Updates**: The graph re-renders whenever the `graphData` prop changes [frontend/src/components/GraphPanel.vue:19-20]().
- **Entity Distinction**: Nodes are colored based on their `entityType` and include labels and summaries [frontend/src/components/GraphPanel.vue:55-102]().
- **Self-Loop Grouping**: Multiple relationships from a node to itself are grouped into a single visual element to reduce clutter, with an expandable list in the detail panel [frontend/src/components/GraphPanel.vue:107-141]().
- **Detail Panel**: Clicking a node or edge populates `selectedItem`, showing UUIDs, attributes, and summaries [frontend/src/components/GraphPanel.vue:62-101]().

### Visual Indicators
- **Building Hint**: A pulse animation and icon appear while `currentPhase === 1`, indicating that the GraphRAG is actively ingesting data [frontend/src/components/GraphPanel.vue:23-31]().
- **Finished Hint**: A suggestion to manually refresh appears after building to ensure the final community summaries are loaded [frontend/src/components/GraphPanel.vue:34-49]().

Sources: [frontend/src/components/GraphPanel.vue:23-145]()

---

## Transition to Step 2

Once the backend reports `currentPhase >= 2` (Complete), the "Next Step" button in `Step1GraphBuild.vue` is enabled [frontend/src/components/Step1GraphBuild.vue:147-152](). Clicking this calls `handleNextStep` in `MainView.vue`, which increments `currentStep` and logs the transition [frontend/src/views/MainView.vue:164-174]().

Sources: [frontend/src/views/MainView.vue:164-174](), [frontend/src/components/Step1GraphBuild.vue:147-152]()

---

# Page: Environment Setup UI (Step 2)

# Environment Setup UI (Step 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/Step2EnvSetup.vue](frontend/src/components/Step2EnvSetup.vue)
- [frontend/src/views/SimulationRunView.vue](frontend/src/views/SimulationRunView.vue)
- [frontend/src/views/SimulationView.vue](frontend/src/views/SimulationView.vue)

</details>



The **Environment Setup UI** represents the second stage of the MiroFish simulation lifecycle. It transitions the project from a static Knowledge Graph into a dynamic simulation environment by generating AI agent personas, configuring platform-specific parameters (Twitter/Reddit), and initializing the simulation engine. This stage is primarily handled by `SimulationView.vue` as the layout container and `Step2EnvSetup.vue` as the functional state machine.

### Core Responsibilities
*   **Persona Generation**: Transforming entities from the Zep Knowledge Graph into detailed agent profiles with biographies, professions, and interests [frontend/src/components/Step2EnvSetup.vue:44-62]().
*   **Platform Configuration**: Defining simulation parameters such as time dilation, round duration, peak activity hours, and platform-specific rules (e.g., reply probabilities) [frontend/src/components/Step2EnvSetup.vue:117-134]().
*   **Asynchronous Polling**: Managing long-running backend tasks (LLM generation) via status polling using `pollTimer`, `profilesTimer`, and `configTimer` [frontend/src/components/Step2EnvSetup.vue:534-580]().
*   **Safety Lifecycle**: Ensuring active simulation processes are terminated if a user regresses to this setup step or leaves the simulation view to prevent orphaned backend processes [frontend/src/views/SimulationView.vue:184-225](), [frontend/src/views/SimulationRunView.vue:152-198]().

Sources: [frontend/src/components/Step2EnvSetup.vue:44-134](), [frontend/src/views/SimulationView.vue:184-225](), [frontend/src/views/SimulationRunView.vue:152-198]()

---

### Component Architecture & Data Flow

`SimulationView.vue` acts as the parent orchestrator, managing the split-pane layout between the D3.js `GraphPanel` and the setup workflow component `Step2EnvSetup.vue`.

#### Layout Management
The view supports three layout modes controlled via `viewMode` in `SimulationView.vue`:
1.  **`graph`**: Maximizes the Knowledge Graph visualization [frontend/src/views/SimulationView.vue:100-100]().
2.  **`workbench`**: Maximizes the `Step2EnvSetup` control panel [frontend/src/views/SimulationView.vue:106-106]().
3.  **`split`**: Default 50/50 view for simultaneous monitoring [frontend/src/views/SimulationView.vue:102-102]().

#### Data Synchronization & UI Mapping
```mermaid
graph TD
    SV["SimulationView.vue"] --> GP["GraphPanel.vue"]
    SV --> S2["Step2EnvSetup.vue"]
    
    subgraph "Data Store & APIs"
        GP_API["getGraphData()"]
        PRJ_API["getProject()"]
        SIM_API["getSimulation() / getEnvStatus()"]
    end

    GP_API -.-> GP
    PRJ_API -.-> SV
    SIM_API -.-> S2
```
Sources: [frontend/src/views/SimulationView.vue:71-76](), [frontend/src/views/SimulationView.vue:99-109]()

---

### The Five-Phase State Machine

`Step2EnvSetup.vue` implements a linear state machine tracked via the `phase` reactive reference [frontend/src/components/Step2EnvSetup.vue:5-42](). Each phase maps to backend orchestration endpoints.

#### Phase Transition Logic
| Phase | Title | API Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **0** | Instance Init | `POST /api/simulation/create` | Initializes the simulation record in the database [frontend/src/components/Step2EnvSetup.vue:18-21](). |
| **1** | Agent Persona | `POST /api/simulation/prepare` | Generates profiles (Twitter/Reddit) from graph entities [frontend/src/components/Step2EnvSetup.vue:59-62](). |
| **2** | Config Gen | `POST /api/simulation/prepare` | LLM determines time flow, frequency, and platform rules [frontend/src/components/Step2EnvSetup.vue:131-134](). |
| **3** | Env Ready | `GET /api/simulation/env_status` | Validates that the backend environment is ready for execution [frontend/src/components/Step2EnvSetup.vue:219-222](). |
| **4** | Final Review | N/A | User reviews configuration and can customize `maxRounds` before launching Step 3 [frontend/src/components/Step2EnvSetup.vue:261-264](). |

#### State Machine Code Entity Integration
```mermaid
graph TD
    subgraph "Frontend State Machine (Step2EnvSetup.vue)"
        P0["Phase 0: simInstanceInit"] -->|createSimulation| P1["Phase 1: generateAgentPersona"]
        P1 -->|startPrepare type=profiles| P2["Phase 2: dualPlatformConfig"]
        P2 -->|startPrepare type=config| P3["Phase 3: Env Validation"]
        P3 -->|checkEnvStatus| P4["Phase 4: Ready For Step 3"]
    end

    subgraph "Backend API Modules (simulation.js)"
        CREATE["createSimulation()"]
        PREPARE["prepareSimulation()"]
        STATUS["getPrepareStatus()"]
        ENV["getEnvStatus()"]
    end

    P0 -.-> CREATE
    P1 -.-> PREPARE
    P1 -.-> STATUS
    P2 -.-> PREPARE
    P3 -.-> ENV
```
Sources: [frontend/src/components/Step2EnvSetup.vue:5-140](), [frontend/src/views/SimulationView.vue:74-74]()

---

### Polling Mechanisms

Because LLM generation operations are asynchronous and long-running, `Step2EnvSetup.vue` utilizes multiple interval-based polling hooks to update UI states.

1.  **`pollTimer`**: Monitors global task status for the active `taskId`, incrementing `prepareProgress` and advancing phases upon completion [frontend/src/components/Step2EnvSetup.vue:545-560]().
2.  **`profilesTimer`**: Periodically fetches real-time generated agent profiles so users can inspect them incrementally [frontend/src/components/Step2EnvSetup.vue:512-525]().
3.  **`configTimer`**: Checks for simulation configuration file availability to render timeline parameters and platform settings [frontend/src/components/Step2EnvSetup.vue:527-532]().

#### Polling Sequence Diagram
```mermaid
sequenceDiagram
    participant UI as Step2EnvSetup.vue
    participant API as simulation.js
    participant BE as Flask Backend

    UI->>API: prepareSimulation({ type: 'profiles' })
    API->>BE: POST /api/simulation/prepare
    BE-->>UI: { success: true, task_id: "task_123" }
    
    loop pollTimer (Every 2s)
        UI->>API: getPrepareStatus("task_123")
        BE-->>UI: { status: "processing", progress: 45 }
    end

    loop profilesTimer (Every 3s)
        UI->>API: getSimulationProfilesRealtime(simulationId)
        BE-->>UI: [ { name: "Agent1", bio: "..." }, ... ]
    end
```
Sources: [frontend/src/components/Step2EnvSetup.vue:512-580](), [frontend/src/api/simulation.js:10-55]()

---

### Safety Cleanup Lifecycle

To prevent orphaned processes or stale environments when users navigate back and forth between Step 2 and Step 3, `SimulationView.vue` and `SimulationRunView.vue` execute cleanup routines on mount and transition.

#### Termination Flow
1.  **Check Alive**: `checkAndStopRunningSimulation()` invokes `getEnvStatus` [frontend/src/views/SimulationView.vue:184-189]().
2.  **Graceful Shutdown**: If active, calls `closeSimulationEnv` with a defined timeout [frontend/src/views/SimulationView.vue:195-199]().
3.  **Force Stop**: If graceful teardown fails, `stopSimulation()` is triggered to clear background processes [frontend/src/views/SimulationView.vue:205-236]().

Sources: [frontend/src/views/SimulationView.vue:184-236](), [frontend/src/views/SimulationRunView.vue:152-198](), [frontend/src/api/simulation.js:93-171]()

---

# Page: Simulation Execution UI (Step 3)

# Simulation Execution UI (Step 3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/GraphPanel.vue](frontend/src/components/GraphPanel.vue)
- [frontend/src/components/Step3Simulation.vue](frontend/src/components/Step3Simulation.vue)
- [frontend/src/views/SimulationRunView.vue](frontend/src/views/SimulationRunView.vue)
- [frontend/src/views/SimulationView.vue](frontend/src/views/SimulationView.vue)

</details>



The Simulation Execution UI is the Vue.js interface responsible for monitoring live OASIS simulations. It handles dual-platform action streaming (Twitter/Info Plaza and Reddit/Topic Community), status and detail polling loops, action de-duplication, dynamic knowledge graph refreshing, and the transition to report generation.

## View Structure and Layout

The execution view is orchestrated by `SimulationRunView.vue` [frontend/src/views/SimulationRunView.vue:1-69]() and `Step3Simulation.vue` [frontend/src/components/Step3Simulation.vue:1-1268](). `SimulationRunView.vue` maintains layout states (`graph`, `split`, `workbench`) using computed panel styles (`leftPanelStyle`, `rightPanelStyle`) [frontend/src/views/SimulationRunView.vue:105-115]() and coordinates global logging via `addLog` [frontend/src/views/SimulationRunView.vue:131-137]() and status tracking via `updateStatus` [frontend/src/views/SimulationRunView.vue:139-141]().

*   **Left Panel:** Hosts `GraphPanel.vue`, rendering knowledge graph elements and reacting to simulation updates [frontend/src/views/SimulationRunView.vue:41-50]().
*   **Right Panel:** Hosts `Step3Simulation.vue`, managing the control bar, platform stats, and action event feeds [frontend/src/views/SimulationRunView.vue:54-65]().

### Natural Language to Code Entity Mapping: Execution UI Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Twitter[""Twitter Info Plaza Feed""]
        NL_Reddit[""Reddit Topic Community Feed""]
        NL_Graph[""Live Graph Visualization""]
        NL_Cleanup[""Graceful Environment Shutdown""]
    end

    subgraph "CodeEntitySpace"
        CE_Step3[""Step3Simulation.vue (Component)""]
        CE_RunView[""SimulationRunView.vue (View)""]
        CE_GraphPanel[""GraphPanel.vue (Component)""]
        CE_ApiSim[""simulation.js (API Module)""]
        CE_CloseEnv[""closeSimulationEnv() (API function)""]
        CE_StopSim[""stopSimulation() (API function)""]
    end

    NL_Twitter --> CE_Step3
    NL_Reddit --> CE_Step3
    NL_Graph --> CE_GraphPanel
    NL_Cleanup --> CE_CloseEnv
    NL_Cleanup --> CE_StopSim
    CE_Step3 --> CE_ApiSim
    CE_RunView --> CE_GraphPanel
    CE_RunView --> CE_Step3
```
Sources: [frontend/src/views/SimulationRunView.vue:41-66](), [frontend/src/components/Step3Simulation.vue:1-91](), [frontend/src/api/simulation.js:1-171]()

## Execution Lifecycle & Polling Loops

Simulation execution relies on persistent asynchronous polling loops managed within `Step3Simulation.vue` and orchestrated by `SimulationRunView.vue`.

1.  **Status Polling:** Periodically invokes backend status checks to update round counters (`twitter_current_round`, `reddit_current_round`), elapsed times (`twitterElapsedTime`, `redditElapsedTime`), and action counts (`twitter_actions_count`, `reddit_actions_count`) [frontend/src/components/Step3Simulation.vue:7-90]().
2.  **Detail Polling:** Fetches event batches from the backend and passes them through de-duplication and chronological sorting logic.

### Polling and Data Flow

```mermaid
sequenceDiagram
    participant SRV as SimulationRunView.vue
    participant S3S as Step3Simulation.vue
    participant API as simulation.js
    participant BE as Flask Backend

    SRV->>S3S: passes simulationId, maxRounds, graphData
    Note over S3S: Lifecycle Mounted Hook
    
    loop Status Polling Loop (3s Interval)
        S3S->>API: getRunStatus(simulationId)
        API->>BE: GET /api/simulation/:id/run-status
        BE-->>S3S: Returns runStatus JSON object
        S3S->>S3S: Updates runStatus reactive properties
    end

    loop Detail Polling Loop (4s Interval)
        S3S->>API: getRunStatusDetail(simulationId)
        API->>BE: GET /api/simulation/:id/run-status/detail
        BE-->>S3S: Returns action items array
        S3S->>S3S: applyActionDeduplication() & sortChronologically()
    end
```
Sources: [frontend/src/views/SimulationRunView.vue:54-65](), [frontend/src/components/Step3Simulation.vue:1-1268](), [frontend/src/api/simulation.js:98-111]()

## Action De-duplication and Sorting

As detail polling retrieves action objects, `Step3Simulation.vue` avoids duplicate timeline entries by verifying unique identifiers.
*   It evaluates `action.id` or `action._uniqueId`.
*   If absent, a composite key is constructed using `timestamp`, `agent_id`, and action attributes.
*   The `chronologicalActions` computed property sorts the resulting dataset to maintain strict temporal ordering across Twitter and Reddit feeds.

Sources: [frontend/src/components/Step3Simulation.vue:132-1268]()

## Natural Language to Code Entity Mapping: Control Flow & Lifecycle

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Back[""User clicks Go Back to Step 2""]
        NL_EnvCheck[""Verify active simulation environment""]
        NL_Graceful[""Graceful environment close""]
        NL_Force[""Force stop process fallback""]
    end

    subgraph "CodeEntitySpace"
        CE_HandleBack[""SimulationRunView.vue: handleGoBack()""]
        CE_GetEnv[""simulation.js: getEnvStatus()""]
        CE_CloseEnv[""simulation.js: closeSimulationEnv()""]
        CE_StopSim[""simulation.js: stopSimulation()""]
    end

    NL_Back --> CE_HandleBack
    CE_HandleBack --> CE_GetEnv
    CE_GetEnv --> CE_CloseEnv
    CE_CloseEnv -- "On Failure" --> CE_StopSim
```
Sources: [frontend/src/views/SimulationRunView.vue:152-198](), [frontend/src/api/simulation.js:140-171]()

## Transition to Report Generation

Upon simulation completion or manual triggering via the primary action button (`handleNextStep`), the system transitions to report generation.
*   The UI monitors completion flags (`runStatus.twitter_completed`, `runStatus.reddit_completed`) [frontend/src/components/Step3Simulation.vue:7-17]().
*   Users click the primary action button to invoke report generation [frontend/src/components/Step3Simulation.vue:94-102]().
*   If navigating backward, `SimulationRunView.vue` executes `handleGoBack`, invoking `getEnvStatus`, `closeSimulationEnv`, and `stopSimulation` in sequence to clean up backend resources [frontend/src/views/SimulationRunView.vue:152-198]().

Sources: [frontend/src/views/SimulationRunView.vue:152-198](), [frontend/src/components/Step3Simulation.vue:7-102]()

---

# Page: Report & Interaction UI (Steps 4 & 5)

# Report & Interaction UI (Steps 4 & 5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/LanguageSwitcher.vue](frontend/src/components/LanguageSwitcher.vue)
- [frontend/src/components/Step4Report.vue](frontend/src/components/Step4Report.vue)
- [frontend/src/components/Step5Interaction.vue](frontend/src/components/Step5Interaction.vue)
- [frontend/src/views/InteractionView.vue](frontend/src/views/InteractionView.vue)
- [frontend/src/views/ReportView.vue](frontend/src/views/ReportView.vue)

</details>



This page details the implementation of the final stages of the MiroFish simulation lifecycle: **Report Generation** (Step 4) and **Deep Interaction** (Step 5). These stages transition the user from passive observation of a simulation to active analysis and direct engagement with the simulated world and its agents.

## Overview

The reporting and interaction phase is handled by four primary view and component files:
1.  **`ReportView.vue`**: Top-level container hosting `Step4Report.vue` and managing view layouts and route parameters [frontend/src/views/ReportView.vue:54-61]().
2.  **`Step4Report.vue`**: Manages the real-time generation of the structured prediction report, visualizing the `ReportAgent`'s reasoning process via a workflow timeline and tool-output displays [frontend/src/components/Step4Report.vue:1-77]().
3.  **`InteractionView.vue`**: Top-level container hosting `Step5Interaction.vue` and coordinating graph loading [frontend/src/views/InteractionView.vue:53-61]().
4.  **`Step5Interaction.vue`**: Provides an interactive "Workbench" allowing users to chat with the Report Agent, direct simulation agents, or run global surveys [frontend/src/components/Step5Interaction.vue:82-147]().

Sources: [frontend/src/components/Step4Report.vue:1-77](), [frontend/src/components/Step5Interaction.vue:82-147](), [frontend/src/views/ReportView.vue:54-61](), [frontend/src/views/InteractionView.vue:53-61]()

---

## Step 4: Report Generation Implementation

Step 4 focuses on tracking the execution of backend reporting agents. The UI polls for incremental logs and structured tool outputs to render real-time generation progress.

### Real-time Polling & Data Flow
The frontend coordinates asynchronous polling loops to monitor the report generation pipeline:

| Function / Handler | Purpose | API Endpoint / Module |
| :--- | :--- | :--- |
| `loadReportData` | Initializes report structure and extracts `simulationId` [frontend/src/views/ReportView.vue:145-155]() | `getReport()` [frontend/src/views/ReportView.vue:150]() |
| `pollStatus` | Checks the overall generation state and report outline completion | `/api/report/generate/status` |
| `pollAgentLogs` | Fetches incremental agent reasoning logs (ReACT steps) | `/api/report/:id/agent-log` |
| `pollConsoleLogs` | Fetches raw system and console logs for debugging | `/api/report/:id/console-log` |

Sources: [frontend/src/views/ReportView.vue:145-183](), [frontend/src/components/Step4Report.vue:565-610]()

### Workflow Timeline Visualization
`Step4Report.vue` processes incoming logs into a structured timeline (`workflowSteps`), filtering items by action type (`call_tool`, `tool_output`, `thought`) to render specialized components [frontend/src/components/Step4Report.vue:142-180]().

- **Specialized Tool Output Rendering**: When the report agent invokes tools, the UI displays rich widgets:
  - `InsightDisplay`: Renders entity-specific structured insights from GraphRAG.
  - `PanoramaDisplay`: Visualizes broad search results across knowledge graph vectors.
  - `InterviewDisplay`: Shows interview transcripts between the Report Agent and simulation personas.

Sources: [frontend/src/components/Step4Report.vue:142-230]()

### Transition to Interaction
Once report generation reaches completion (`isComplete` flag evaluates to true), a navigation button renders in `Step4Report.vue` allowing the user to invoke `goToInteraction` and advance to Step 5 [frontend/src/components/Step4Report.vue:131-137]().

Sources: [frontend/src/components/Step4Report.vue:131-137](), [frontend/src/components/Step4Report.vue:448-455]()

---

## Step 5: Interaction Workbench

The Interaction Workbench (`Step5Interaction.vue`) offers three distinct interaction modes, allowing users to query simulation memory and engage individual agents [frontend/src/components/Step5Interaction.vue:82-147]().

### Interaction Modes
1.  **Report Agent Chat**: Directs queries to the Report Agent (`chatTarget === 'report_agent'`), leveraging GraphRAG and Zep memory to answer high-level macroeconomic or systemic questions [frontend/src/components/Step5Interaction.vue:93-102]().
2.  **Individual Agent Chat**: Allows selection from a list of generated agent profiles (`profiles`) to initiate 1-on-1 dialogue with specific personas [frontend/src/components/Step5Interaction.vue:103-133]().
3.  **Survey Mode**: Broadcasts a structured query across multiple simulation agents to aggregate qualitative and statistical feedback [frontend/src/components/Step5Interaction.vue:135-145]().

Sources: [frontend/src/components/Step5Interaction.vue:82-147](), [frontend/src/components/Step5Interaction.vue:478-550]()

### Component Architecture & Natural Language to Code Entity Space

Title: "Step 5 Interaction Workbench and Backend API Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language & UI Space"]
        NL_ChatReport[""Report Agent Chat Tab""]
        NL_ChatAgent[""Individual Agent Chat Tab""]
        NL_Survey[""Global Survey Mode""]
    end

    subgraph "CodeEntitySpace" ["Vue Component & API Client Layer"]
        S5I[""Step5Interaction.vue""]
        API_Report[""api/report.js""]
        API_Sim[""api/simulation.js""]
        
        S5I -->|"selectReportAgentChat()"| NL_ChatReport
        S5I -->|"selectAgent(agent)"| NL_ChatAgent
        S5I -->|"selectSurveyTab()"| NL_Survey

        NL_ChatReport -->|"chatWithReport()"| API_Report
        NL_ChatAgent -->|"chatWithAgent()"| API_Sim
        NL_Survey -->|"sendSurvey()"| API_Sim
    end

    subgraph "BackendFlaskBlueprint" ["Flask Blueprint Domain"]
        BP_Report[""report_bp (/api/report)""]
        BP_Sim[""simulation_bp (/api/simulation)""]
        
        API_Report --> BP_Report
        API_Sim --> BP_Sim
    end
```
Sources: [frontend/src/components/Step5Interaction.vue:82-147](), [frontend/src/views/InteractionView.vue:67-75]()

---

## Technical Detail: Data Synchronization & Initialization

Both `ReportView.vue` and `InteractionView.vue` act as data orchestrators. When loaded with a route parameter `reportId`, they resolve dependencies across reports, simulations, projects, and knowledge graphs [frontend/src/views/InteractionView.vue:146-183]().

### Initialization Pipeline & Code Entity Mapping

Title: "Report and Simulation Data Initialization Sequence"
```mermaid
graph LR
    subgraph "RouteSpace" ["Vue Router & URL Space"]
        Route[""route.params.reportId""]
    end

    subgraph "ViewContainerSpace" ["Container View Entities"]
        IV[""InteractionView.vue / ReportView.vue""]
        LoadRep[""loadReportData()""]
        LoadSim[""loadSimulation()""]
        LoadProj[""loadProject()""]
        LoadGraph[""loadGraph(graphId)""]
    end

    subgraph "APIClientSpace" ["Frontend API Modules"]
        GetRep[""getReport(id) in api/report.js""]
        GetSim[""getSimulation(id) in api/simulation.js""]
        GetProj[""getProject(id) in api/graph.js""]
        GetGraph[""getGraphData(id) in api/graph.js""]
    end

    Route --> IV
    IV --> LoadRep
    LoadRep --> GetRep
    GetRep -->|"simulation_id"| LoadSim
    LoadSim --> GetSim
    GetSim -->|"project_id"| LoadProj
    GetProj --> GetProj
    GetProj -->|"graph_id"| LoadGraph
    LoadGraph --> GetGraph
```
Sources: [frontend/src/views/InteractionView.vue:146-183](), [frontend/src/views/ReportView.vue:145-183]()

---

## UI Layout Management & View Switcher

`InteractionView.vue` and `ReportView.vue` provide a unified `viewMode` state variable (`graph`, `split`, `workbench`) that dynamically adjusts CSS widths and transformations for layout flexibility [frontend/src/views/InteractionView.vue:87-109]().

| View Mode | Graph Panel Width | Workbench / Report Width | Use Case & Description |
| :--- | :--- | :--- | :--- |
| `graph` | 100% [frontend/src/views/InteractionView.vue:100]() | 0% [frontend/src/views/InteractionView.vue:101]() | Full-screen interactive D3.js knowledge graph view [frontend/src/views/InteractionView.vue:12](). |
| `split` | 50% [frontend/src/views/InteractionView.vue:102]() | 50% [frontend/src/views/InteractionView.vue:102]() | Side-by-side view for context-aware graph cross-referencing [frontend/src/views/InteractionView.vue:12](). |
| `workbench` | 0% [frontend/src/views/InteractionView.vue:101]() | 100% [frontend/src/views/InteractionView.vue:106]() | Focused full-width reporting or interaction workbench (Default) [frontend/src/views/InteractionView.vue:87](). |

Sources: [frontend/src/views/InteractionView.vue:87-109](), [frontend/src/views/ReportView.vue:99-109]()

### System Logging Mechanism
Child components emit events (`@add-log`) received by parent container views (`InteractionView.vue` and `ReportView.vue`) [frontend/src/views/InteractionView.vue:57-58](). The parent maintains a rolling `systemLogs` array (capped at 200 items) recording precise ISO timestamps and formatted diagnostic strings [frontend/src/views/InteractionView.vue:124-130]().

Sources: [frontend/src/views/InteractionView.vue:124-130](), [frontend/src/views/ReportView.vue:123-129]()

---

# Page: Frontend API Client Layer

# Frontend API Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/graph.py](backend/app/api/graph.py)
- [frontend/package.json](frontend/package.json)
- [frontend/src/api/graph.js](frontend/src/api/graph.js)
- [frontend/src/api/index.js](frontend/src/api/index.js)
- [frontend/src/api/report.js](frontend/src/api/report.js)
- [frontend/src/api/simulation.js](frontend/src/api/simulation.js)
- [frontend/src/i18n/index.js](frontend/src/i18n/index.js)
- [frontend/src/main.js](frontend/src/main.js)
- [frontend/src/router/index.js](frontend/src/router/index.js)
- [frontend/vite.config.js](frontend/vite.config.js)
- [locales/languages.json](locales/languages.json)

</details>



The Frontend API Client Layer serves as the communication bridge between the Vue.js single-page application and the Flask backend services. It abstracts HTTP request logic, handles cross-cutting concerns like timeouts and error normalization, integrates internationalization (`vue-i18n`), manages routing (`vue-router`), and provides wrappers for the primary backend domains: Knowledge Graph, Simulation Management, and Report Generation.

Sources: [frontend/package.json:1-22](), [frontend/src/api/index.js:1-62](), [frontend/src/router/index.js:1-52](), [frontend/src/i18n/index.js:1-27]()

---

## Base Configuration, Interceptors, and Vite Proxy

The core of the client layer is an `axios` instance configured in `frontend/src/api/index.js`. This module defines the `baseURL` (defaulting to `http://localhost:5001` via `VITE_API_BASE_URL`) and a 5-minute timeout (`300000`ms) to accommodate long-running LLM tasks like ontology generation [frontend/src/api/index.js:5-11](). During local development, Vite proxies `/api` requests to the Flask backend as configured in `frontend/vite.config.js` [frontend/vite.config.js:17-24]().

### Request Reliability and Interceptors
The layer implements interceptors to handle global concerns:
*   **Request Interceptor**: Dynamically injects the `Accept-Language` HTTP header based on the active `vue-i18n` locale state [frontend/src/api/index.js:14-18]().
*   **Response Interceptor**: Intercepts successful responses to validate the internal `res.success` payload flag, throwing structured errors if the backend reports a failure [frontend/src/api/index.js:26-37](). It also handles network errors, timeouts (`ECONNABORTED`), and normalizes non-2xx Axios error messages to surface actionable strings [frontend/src/api/index.js:38-60]().

Sources: [frontend/src/api/index.js:1-62](), [frontend/vite.config.js:1-25]()

---

## Vue Router and i18n Setup

The single-page application navigation is structured using `vue-router` in `frontend/src/router/index.js`, mapping URL paths directly to primary view components (`Home`, `MainView`, `SimulationView`, `SimulationRunView`, `ReportView`, `InteractionView`) [frontend/src/router/index.js:1-45](). 

Internationalization is initialized in `frontend/src/i18n/index.js` using `vue-i18n`. It dynamically loads translation dictionaries from the repository-level `locales/` directory using `import.meta.glob`, enforcing `'zh'` as the fallback locale and respecting persisted user preferences in `localStorage` [frontend/src/i18n/index.js:1-27]().

**Diagram: "Frontend-Backend Communication and Routing Flow"**
```mermaid
graph TD
    subgraph "Vue_Router_Space [frontend/src/router/index.js]"
        Home["Home.vue (path: /)"]
        Process["MainView.vue (path: /process/:projectId)"]
        SimView["SimulationView.vue (path: /simulation/:simulationId)"]
        SimRun["SimulationRunView.vue (path: /simulation/:simulationId/start)"]
        Report["ReportView.vue (path: /report/:reportId)"]
        Interaction["InteractionView.vue (path: /interaction/:reportId)"]
    end

    subgraph "API_Client_Modules [frontend/src/api/]"
        GraphAPI["graph.js"]
        SimAPI["simulation.js"]
        ReportAPI["report.js"]
        AxiosInstance["index.js (axios.create)"]
    end

    subgraph "Flask_Backend_Space"
        GraphBP["/api/graph"]
        SimBP["/api/simulation"]
        ReportBP["/api/report"]
    end

    Home --> GraphAPI
    Process --> GraphAPI
    SimView --> SimAPI
    SimRun --> SimAPI
    Report --> ReportAPI
    Interaction --> ReportAPI

    GraphAPI --> AxiosInstance
    SimAPI --> AxiosInstance
    ReportAPI --> AxiosInstance

    AxiosInstance -- "HTTP_POST/GET" --> GraphBP
    AxiosInstance -- "HTTP_POST/GET" --> SimBP
    AxiosInstance -- "HTTP_POST/GET" --> ReportBP
```
Sources: [frontend/src/router/index.js:1-52](), [frontend/src/api/index.js:1-62](), [frontend/src/i18n/index.js:1-27]()

---

## Graph API Module (`graph.js`)

The `graph.js` module handles the initial stages of the MiroFish lifecycle: document ingestion, ontology generation, and knowledge graph construction. It interfaces with the `graph_bp` blueprint on the backend [backend/app/api/graph.py:14]().

| Function / Action | Endpoint | Purpose |
| :--- | :--- | :--- |
| `generateOntology` | `/api/graph/ontology/generate` | Uploads `formData` (files and simulation requirements) to generate a graph schema [frontend/src/api/graph.js:8-17](). |
| `buildGraph` | `/api/graph/build` | Triggers the ingestion process for the provided `project_id` [frontend/src/api/graph.js:24-29](). |
| `getTaskStatus` | `/api/graph/task/:taskId` | Polls the status of asynchronous graph building tasks [frontend/src/api/graph.js:36-41](). |
| `getGraphData` | `/api/graph/data/:graphId` | Retrieves nodes and edges for D3.js visualization [frontend/src/api/graph.js:48-53](). |
| `getProject` | `/api/graph/project/:projectId` | Fetches project-specific metadata via `get_project` [frontend/src/api/graph.js:60-65](), [backend/app/api/graph.py:132-149](). |
| `listProjects` | `/api/graph/project/list` | Lists all projects using `ProjectManager.list_projects` [backend/app/api/graph.py:151-163](). |
| `deleteProject` | `/api/graph/project/:projectId` | Removes a project and its associated Zep graph [backend/app/api/graph.py:166-210](). |

Sources: [frontend/src/api/graph.js:1-66](), [backend/app/api/graph.py:132-210]()

---

## Simulation API Module (`simulation.js`)

This module (`frontend/src/api/simulation.js`) manages the lifecycle of the OASIS simulation, including environment setup, agent profile generation, and execution control.

### Environment Preparation
*   `createSimulation(data)`: Initializes a new simulation entry in the database via `POST /api/simulation/create` [frontend/src/api/simulation.js:7-9]().
*   `prepareSimulation(data)`: Initiates the asynchronous task to generate agent personas via LLM via `POST /api/simulation/prepare` [frontend/src/api/simulation.js:15-17]().
*   `getSimulationProfilesRealtime(simulationId, platform)`: Polls for partially generated profiles during the Environment Setup phase [frontend/src/api/simulation.js:50-53]().
*   `getSimulationConfigRealtime(simulationId)`: Retrieves the simulation configuration during generation [frontend/src/api/simulation.js:68-70]().

### Execution and Monitoring
*   `startSimulation(data)`: Launches parallel simulation scripts via `POST /api/simulation/start` [frontend/src/api/simulation.js:85-87]().
*   `getRunStatusDetail(simulationId)`: Fetches current round, status, and recent agent actions for the live feed [frontend/src/api/simulation.js:109-111]().
*   `getSimulationTimeline(simulationId, startRound, endRound)`: Retrieves round-by-round event summaries [frontend/src/api/simulation.js:132-138]().
*   `closeSimulationEnv(data)`: Performs a graceful shutdown of the simulation environment via `POST /api/simulation/close-env` [frontend/src/api/simulation.js:161-163]().
*   `interviewAgents(data)`: Batches agent interviews via `POST /api/simulation/interview/batch` [frontend/src/api/simulation.js:177-179]().

**Diagram: "Simulation Execution Polling Sequence"**
```mermaid
sequenceDiagram
    participant UI as "SimulationRunView.vue"
    participant API as "simulation.js"
    participant BE as "Flask /api/simulation"

    UI->>API: "startSimulation({ simulation_id, platform })"
    API->>BE: "POST /api/simulation/start"
    BE-->>API: "{ success: true }"
    
    loop "Polling Loop"
        UI->>API: "getRunStatusDetail(simulationId)"
        API->>BE: "GET /api/simulation/:id/run-status/detail"
        BE-->>UI: "{ success: true, data: { status: 'running', actions: [...] } }"
    end

    UI->>API: "stopSimulation({ simulation_id })"
    API->>BE: "POST /api/simulation/stop"
    BE-->>UI: "{ success: true }"
```
Sources: [frontend/src/api/simulation.js:1-188]()

---

## Report API Module (`report.js`)

The `report.js` module facilitates the analysis phase, where the `ReportAgent` synthesizes simulation data into structured insights.

*   `generateReport(data)`: Triggers the reasoning loop to create the final report via `POST /api/report/generate` [frontend/src/api/report.js:7-9]().
*   `getAgentLog(reportId, fromLine)`: Provides incremental polling of agent thought process and tool usage logs [frontend/src/api/report.js:24-26]().
*   `getConsoleLog(reportId, fromLine)`: Retrieves raw stdout/stderr logs from report generation [frontend/src/api/report.js:33-35]().
*   `chatWithReport(data)`: Supports the Interaction Workbench by sending user queries to the Report Agent [frontend/src/api/report.js:49-51]().

Sources: [frontend/src/api/report.js:1-51]()

---

## Global Data Models and Error Normalization

All client modules communicate through standardized JSON envelopes validated by the `service` response interceptor in `frontend/src/api/index.js` [frontend/src/api/index.js:26-37]().

```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful",
  "error": null
}
```

Additionally, `getSimulationHistory` in `simulation.js` aggregates historical simulations and project details to populate landing page cards [frontend/src/api/simulation.js:186-188]().

Sources: [frontend/src/api/index.js:26-37](), [frontend/src/api/simulation.js:186-188]()

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/__init__.py](backend/app/__init__.py)
- [backend/app/api/__init__.py](backend/app/api/__init__.py)
- [backend/app/models/task.py](backend/app/models/task.py)
- [backend/app/utils/file_parser.py](backend/app/utils/file_parser.py)
- [backend/app/utils/logger.py](backend/app/utils/logger.py)
- [backend/run.py](backend/run.py)

</details>



The MiroFish backend is a Python Flask application that serves as the orchestration layer between the Vue.js frontend, the Zep Cloud GraphRAG memory, and the OASIS social simulation engine [backend/app/__init__.py:21-70](). It manages the complete lifecycle of a simulation—from document parsing and knowledge graph construction to parallel agent execution and automated report generation [backend/app/api/__init__.py:7-13]().

## System Architecture

The backend is structured into three primary API domains (Blueprints) supported by a service-oriented architecture [backend/app/api/__init__.py:7-13](). It uses a task-based approach for long-running processes (like graph building and simulation) to ensure the UI remains responsive [backend/app/models/task.py:56-73]().

### Backend Component Map
```mermaid
graph TD
    subgraph "API_Blueprints [backend/app/api/]"
        graph_bp["graph_bp"]
        simulation_bp["simulation_bp"]
        report_bp["report_bp"]
    end

    subgraph "Service_Layer [backend/app/services/]"
        GraphBuilderService["GraphBuilderService"]
        SimulationManager["SimulationManager"]
        SimulationRunner["SimulationRunner"]
        ReportAgent["ReportAgent"]
    end

    subgraph "Infrastructure_&_Utils [backend/app/utils/]"
        LLMClient["LLMClient"]
        FileParser["FileParser"]
        logger["get_logger"]
        TaskManager["TaskManager"]
        ProjectManager["ProjectManager"]
    end

    graph_bp --> GraphBuilderService
    simulation_bp --> SimulationManager
    simulation_bp --> SimulationRunner
    report_bp --> ReportAgent
    
    GraphBuilderService --> LLMClient
    GraphBuilderService --> FileParser
    graph_bp --> ProjectManager
    simulation_bp --> TaskManager
```
**Sources:** [backend/app/api/__init__.py:7-13](), [backend/app/utils/logger.py:27-27](), [backend/app/utils/file_parser.py:61-62](), [backend/app/models/task.py:56-73]()

## Core Subsystems & Child Pages

### 3.1. Knowledge Graph Construction (GraphRAG)
This subsystem handles the ingestion of raw documents (PDF, MD, TXT) and transforms them into a structured Knowledge Graph in Zep Cloud. It uses an `OntologyGenerator` to dynamically define entity types based on the simulation requirements [backend/app/api/graph.py:16-18]().
*   **Key Components:** `FileParser`, `TextProcessor`, `OntologyGenerator`, `GraphBuilderService`.
*   **For details, see [Knowledge Graph Construction (GraphRAG)](#3.1)**.

**Sources:** [backend/app/api/graph.py:16-19]()

### 3.2. Simulation Preparation & Management
Before a simulation starts, the system extracts relevant entities from the Knowledge Graph using `ZepEntityReader`. The `OasisProfileGenerator` and `SimulationConfigGenerator` create platform-specific profiles (Twitter CSV or Reddit JSON) and simulation parameters using LLM-driven character synthesis [backend/app/api/simulation.py:13-19](), [backend/app/services/simulation_manager.py:17-19](). The `SimulationManager` orchestrates these steps, persisting the `SimulationState` to disk [backend/app/services/simulation_manager.py:128-137]().
*   **Key Components:** `SimulationManager`, `OasisProfileGenerator`, `SimulationConfigGenerator`, `ZepEntityReader`.
*   **For details, see [Simulation Preparation & Management](#3.2)**.

**Sources:** [backend/app/api/simulation.py:13-19](), [backend/app/services/simulation_manager.py:17-19](), [backend/app/services/simulation_manager.py:128-137]()

### 3.3. Simulation Execution Engine
The execution engine manages the lifecycle of parallel simulation processes. It uses a `SimulationRunner` to trigger platform-specific scripts, manages states such as `RUNNING`, `PAUSED`, and `STOPPED`, and handles process cleanup and recovery [backend/app/api/simulation.py:16-20](), [backend/app/services/simulation_manager.py:25-36]().
*   **Key Components:** `SimulationRunner`, `RunnerStatus`, `SimulationIPCClient`, `ParallelIPCHandler`.
*   **For details, see [Simulation Execution Engine](#3.3)**.

**Sources:** [backend/app/api/simulation.py:16-20](), [backend/app/services/simulation_manager.py:25-36]()

### 3.4. Zep Memory Integration
Zep Cloud acts as the long-term memory provider. The `ZepGraphMemoryUpdater` and `ZepGraphMemoryManager` ensure that agent actions are ingested back into the graph as "Episodes," allowing the simulation to evolve based on its own history [backend/app/api/simulation.py:21-24]().
*   **Key Components:** `ZepGraphMemoryUpdater`, `ZepGraphMemoryManager`, `ZepEntityReader`.
*   **For details, see [Zep Memory Integration](#3.4)**.

**Sources:** [backend/app/api/simulation.py:21-24]()

### 3.5. Report Agent & Analysis
Post-simulation, a ReACT-based `ReportAgent` analyzes the results. It uses specialized tools to query the Zep Knowledge Graph and generate a structured analytical report, coordinated via `/api/report` endpoints and `TaskManager` [backend/app/__init__.py:69-69](), [backend/app/models/task.py:56-73]().
*   **Key Components:** `ReportAgent`, `ReportManager`, `InsightForge`, `PanoramaSearch`.
*   **For details, see [Report Agent & Analysis](#3.5)**.

**Sources:** [backend/app/__init__.py:65-70](), [backend/app/models/task.py:56-73]()

### 3.6. Backend Utilities & Infrastructure
Provides core utility modules including `LLMClient`, `FileParser`, `logger`, retry utilities, locale helpers, and project/task managers (`ProjectManager`, `TaskManager`) [backend/app/api/graph.py:23-24](), [backend/app/models/task.py:56-73](). The `file_parser` module, for instance, handles text extraction from various document types and intelligent chunking [backend/app/utils/file_parser.py:61-62](), [backend/app/utils/file_parser.py:161-165](). The `logger` module provides structured logging to both console and file [backend/app/utils/logger.py:30-89]().
*   **Key Components:** `LLMClient`, `FileParser`, `TaskManager`, `ProjectManager`, `get_logger`.
*   **For details, see [Backend Utilities & Infrastructure](#3.6)**.

**Sources:** [backend/app/api/graph.py:23-24](), [backend/app/models/task.py:56-73](), [backend/app/utils/file_parser.py:61-62](), [backend/app/utils/file_parser.py:161-165](), [backend/app/utils/logger.py:30-89]()

### 3.7. Backend Testing & Validation
Encompasses the `backend/tests` suite and validation tools (e.g., `test_platform_profiles.py`), validating Zep contracts, pagination, ontology attributes, and profile normalization [backend/tests/test_platform_profiles.py:1-55]().
*   **Key Components:** pytest suites, `validate_zep_cloud_integration`.
*   **For details, see [Backend Testing & Validation](#3.7)**.

**Sources:** [backend/tests/test_platform_profiles.py:1-55]()

## Infrastructure & Configuration

### Application Entry Point
The backend is initialized via `create_app()` in `backend/app/__init__.py` and registered with Flask blueprints (`graph_bp`, `simulation_bp`, `report_bp`) [backend/app/__init__.py:19-70](). The `run.py` script serves as the main entry point, performing configuration validation and starting the Flask development server [backend/run.py:25-45]().

### Service-to-Code Mapping
```mermaid
classDiagram
    class FlaskApp {
        +create_app()
    }
    class graph_bp {
        +get_project()
        +list_projects()
    }
    class simulation_bp {
        +create_simulation()
        +get_graph_entities()
    }
    class report_bp {
        +generate_report()
    }
    class SimulationRunner {
        +run_simulation()
        +stop_simulation()
    }
    class TaskManager {
        +create_task()
        +update_task()
    }
    
    FlaskApp ..> graph_bp : "registers [backend/app/__init__.py:67]"
    FlaskApp ..> simulation_bp : "registers [backend/app/__init__.py:68]"
    FlaskApp ..> report_bp : "registers [backend/app/__init__.py:69]"
    simulation_bp ..> SimulationRunner : "triggers [backend/app/api/simulation.py:240-241]"
    graph_bp ..> TaskManager : "tracks tasks [backend/app/models/task.py]"
```
**Sources:** [backend/app/__init__.py:65-70](), [backend/app/models/task.py:56-73](), [backend/run.py:25-45](), [backend/app/api/simulation.py:240-241]()

---
**For details on specific subsystems, follow the links in the sections above.**

---

# Page: Knowledge Graph Construction (GraphRAG)

# Knowledge Graph Construction (GraphRAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/graph.py](backend/app/api/graph.py)
- [backend/app/services/graph_builder.py](backend/app/services/graph_builder.py)
- [backend/app/services/ontology_generator.py](backend/app/services/ontology_generator.py)
- [backend/app/services/text_processor.py](backend/app/services/text_processor.py)
- [backend/app/services/zep_entity_reader.py](backend/app/services/zep_entity_reader.py)
- [backend/app/utils/ontology.py](backend/app/utils/ontology.py)
- [backend/scripts/validate_zep_cloud_integration.py](backend/scripts/validate_zep_cloud_integration.py)
- [backend/tests/test_ontology_attributes.py](backend/tests/test_ontology_attributes.py)
- [backend/tests/test_zep_cloud_contracts.py](backend/tests/test_zep_cloud_contracts.py)
- [backend/tests/test_zep_cloud_validation_script.py](backend/tests/test_zep_cloud_validation_script.py)
- [backend/tests/test_zep_entity_reader_edges.py](backend/tests/test_zep_entity_reader_edges.py)
- [frontend/src/api/graph.js](frontend/src/api/graph.js)
- [frontend/src/api/index.js](frontend/src/api/index.js)

</details>



The Knowledge Graph Construction phase is the foundational step of the MiroFish simulation pipeline. It transforms unstructured documents (PDF, Markdown, TXT) into a structured, queryable knowledge graph hosted on Zep Cloud. This process involves two primary stages: **Ontology Generation**, where an LLM defines the schema based on simulation requirements, and **Graph Building**, where text is chunked, entities/relationships are extracted, and data is ingested into the graph database.

## 1. System Architecture & Data Flow

The graph construction logic is encapsulated within the `graph_bp` Flask blueprint [backend/app/api/graph.py:14-14](). It coordinates between the `ProjectManager` for persistence and specialized service classes for LLM and Zep interactions.

### 1.1 Implementation Overview
The workflow follows a sequential state machine managed by `ProjectStatus` [backend/app/models/task.py:17-23]():
1.  **File Upload & Text Extraction**: Files are processed by `FileParser` [backend/app/api/graph.py:19-19]().
2.  **Ontology Generation**: `OntologyGenerator` uses an LLM to create a schema [backend/app/services/ontology_generator.py:194-198]().
3.  **Asynchronous Graph Build**: `GraphBuilderService` handles chunking and Zep ingestion in a background thread [backend/app/services/graph_builder.py:61-65]().
4.  **Graph Retrieval**: `ZepEntityReader` fetches the resulting nodes and edges for frontend visualization [backend/app/services/zep_entity_reader.py:70-78]().

### 1.2 Data Flow Diagram (NL to Code Entity)
The following diagram illustrates how natural language documents are transformed into code-managed entities and eventually Zep Graph objects.

**Graph Construction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Uploads (PDF/MD/TXT)"]
        B["Simulation Requirement"]
    end

    subgraph "Backend Processing (Code Entity Space)"
        C["graph_bp.generate_ontology (POST /api/graph/ontology/generate)"]
        D["FileParser.extract_text"]
        E["OntologyGenerator.generate"]
        F["ProjectManager.create_project"]
        G["GraphBuilderService.build_graph_async"]
        H["TextProcessor.split_text"]
        I["graph_bp.build_graph (POST /api/graph/build)"]
    end

    subgraph "External & Persistence"
        J["LLM (OpenAI/DeepSeek)"]
        K["Zep Cloud (Graph API)"]
        L["SQLite (project.db)"]
    end

    A --> C
    B --> C
    C --> F
    C --> D
    D --> E
    E -- "ONTOLOGY_SYSTEM_PROMPT" --> J
    J -- "JSON Ontology" --> E
    E --> I
    I --> G
    G --> H
    H -- "BatchAddItem" --> K
    F --> L
```
Sources: [backend/app/api/graph.py:167-210](), [backend/app/services/ontology_generator.py:48-191](), [backend/app/services/graph_builder.py:75-83](), [backend/app/services/text_processor.py:12-25](), [frontend/src/api/graph.js:8-29]()

---

## 2. Document Processing & Ontology Generation

### 2.1 File Parsing
The `FileParser` class extracts text from uploaded files [backend/app/api/graph.py:19-19](). It supports PDF (via PyMuPDF), Markdown, and TXT [backend/app/config.py:76](). A robust `_read_text_with_fallback` mechanism handles encoding detection, attempting UTF-8 before falling back to `charset_normalizer` and `chardet` [backend/app/utils/file_parser.py:11-26]().

### 2.2 LLM-Driven Ontology
The `OntologyGenerator` defines the graph schema. It is constrained to exactly 10 entity types to ensure consistency in simulation, including mandatory fallback types `Person` and `Organization` [backend/app/services/ontology_generator.py:113-121]().
*   **Validation**: The `_validate_and_process` method normalizes attributes, ensuring they do not use reserved names like `uuid`, `name`, or `summary` [backend/app/services/ontology_generator.py:246-246](), [backend/app/utils/ontology.py:9-17]().
*   **Case Normalization**: Entity names are converted to `PascalCase` via `_to_pascal_case` [backend/app/services/ontology_generator.py:22-32]() and relationship names to `UPPER_SNAKE_CASE` via `_to_upper_snake_case` [backend/app/services/ontology_generator.py:35-44]() to meet Zep Cloud requirements.
*   **System Prompt**: The `ONTOLOGY_SYSTEM_PROMPT` [backend/app/services/ontology_generator.py:48-191]() guides the LLM to generate a JSON output with specific entity and edge type requirements tailored for social media opinion simulation.

Sources: [backend/app/utils/file_parser.py:81-108](), [backend/app/services/ontology_generator.py:194-208](), [backend/app/utils/ontology.py:52-70](), [backend/app/services/ontology_generator.py:48-191]()

---

## 3. Asynchronous Graph Construction

Graph building is a long-running process handled by `GraphBuilderService.build_graph_async`, which spawns a `_build_graph_worker` thread [backend/app/services/graph_builder.py:75-119]().

### 3.1 Text Chunking & Validation
The `TextProcessor.split_text` method divides text into segments [backend/app/services/text_processor.py:12-14](). The service validates these chunks before mutation via `validate_batch_chunks` to ensure they meet Zep's batch size limits (default 350) [backend/app/services/graph_builder.py:144-145]().

### 3.2 Zep Ingestion Workflow
1.  **Graph Creation**: A unique ID is generated, typically prefixed with `mirofish_` [backend/app/services/graph_builder.py:227-227]().
2.  **Ontology Mapping**: The `set_ontology` method maps the local ontology definition to Zep's internal schema, ensuring attribute limits are respected [backend/app/services/graph_builder.py:157-157](), [backend/app/utils/ontology.py:52-65]().
3.  **Batch Ingestion**: Chunks are added as `BatchAddItem` objects. The service uses `add_text_batches` to handle the multi-step Zep Batch API (Create → Add Items → Process) [backend/app/services/graph_builder.py:172-179](). The `BatchSubmission` dataclass [backend/app/services/graph_builder.py:51-59]() durably identifies a Zep Batch API ingestion operation.
4.  **Polling for Processing**: The service monitors ingestion via `_wait_for_batch`, which checks if the Zep Cloud episodes have been fully processed into the graph [backend/app/services/graph_builder.py:188-195](). This polling includes a timeout to prevent indefinite waiting [backend/tests/test_zep_cloud_contracts.py:188-191]().

Sources: [backend/app/services/graph_builder.py:121-212](), [backend/app/services/text_processor.py:12-25](), [backend/app/services/graph_builder.py:227-248](), [backend/app/services/graph_builder.py:51-59](), [backend/tests/test_zep_cloud_contracts.py:188-191]()

---

## 4. Graph Retrieval & Pagination

Retrieving large graphs from Zep requires handling cursor-based pagination to avoid memory overflows and API timeouts.

### 4.1 Paging Utilities
The `zep_paging.py` module provides `fetch_all_nodes` and `fetch_all_edges`. These functions iterate through Zep's response pages using the `zep-next-cursor` header [backend/app/utils/zep_paging.py:18-18]().
*   **Retries**: Calls include exponential backoff via `call_zep_read_with_retry` to handle transient errors [backend/app/utils/zep_paging.py:31-36]().
*   **Safety**: The implementation detects stuck cursors that fail to advance, raising a `RuntimeError` [backend/app/utils/zep_paging.py:111-115]().

### 4.2 Entity Context Enrichment
The `ZepEntityReader` provides a specialized `filter_defined_entities` method [backend/app/services/zep_entity_reader.py:221-226]().
*   **Directional Context**: Because Zep's standard `graph.node.get_edges` may only return outgoing relationships [backend/app/services/zep_entity_reader.py:177-179](), `get_node_edges` can fetch the full graph and filter locally to ensure both `incoming` and `outgoing` edges are identified for a specific node [backend/app/services/zep_entity_reader.py:188-195](). This behavior is tested to ensure correct handling of incoming edges [backend/tests/test_zep_cloud_contracts.py:60-121]().
*   **Standardization**: Data is converted into `EntityNode` dataclasses [backend/app/services/zep_entity_reader.py:22-33]() before being returned as JSON-serializable dictionaries [backend/app/services/zep_entity_reader.py:34-43]().

**Zep Retrieval Interaction**
```mermaid
sequenceDiagram
    participant ZER as ZepEntityReader
    participant ZP as zep_paging
    participant ZC as Zep Cloud API

    ZER->>ZP: fetch_all_nodes(graph_id)
    loop until cursor is None
        ZP->>ZC: graph.node.list(limit=100, cursor=...)
        ZC-->>ZP: Page of Node objects + zep-next-cursor header
        Note over ZP: Update cursor for next request
    end
    ZP-->>ZER: List[Node]
    ZER->>ZER: filter_defined_entities()
    Note right of ZER: Keep nodes with labels != ["Entity"]
```
Sources: [backend/app/utils/zep_paging.py:55-118](), [backend/app/services/zep_entity_reader.py:113-138](), [backend/app/services/zep_entity_reader.py:188-214](), [backend/tests/test_zep_cloud_contracts.py:60-121]()

---

## 5. Key Classes & Functions

| Class/Function | File | Responsibility |
| :--- | :--- | :--- |
| `OntologyGenerator` | `ontology_generator.py` | Analyzes text via LLM to design entity/edge types for social simulation [backend/app/services/ontology_generator.py:194-198](). |
| `GraphBuilderService` | `graph_builder.py` | Orchestrates graph creation, ontology setting, and batch text ingestion [backend/app/services/graph_builder.py:61-65](). |
| `ZepEntityReader` | `zep_entity_reader.py` | Fetches nodes/edges and filters them based on the project ontology [backend/app/services/zep_entity_reader.py:70-78](). |
| `FileParser` | `file_parser.py` | Extracts raw text from PDF, Markdown, and TXT files [backend/app/api/graph.py:19-19](). |
| `TextProcessor` | `text_processor.py` | Handles semantic text splitting and preprocessing [backend/app/services/text_processor.py:9-10](). |
| `fetch_all_nodes` | `zep_paging.py` | Low-level utility for exhaustive node retrieval with cursor management [backend/app/utils/zep_paging.py:121-128](). |
| `generateOntology` | `frontend/src/api/graph.js` | Frontend API call to initiate ontology generation [frontend/src/api/graph.js:8-16](). |
| `buildGraph` | `frontend/src/api/graph.js` | Frontend API call to initiate graph building [frontend/src/api/graph.js:20-28](). |

Sources: [backend/app/services/ontology_generator.py:194-208](), [backend/app/services/graph_builder.py:61-73](), [backend/app/services/zep_entity_reader.py:70-78](), [backend/app/api/graph.py:19-19](), [backend/app/services/text_processor.py:9-10](), [backend/app/utils/zep_paging.py:121-128](), [frontend/src/api/graph.js:8-16](), [frontend/src/api/graph.js:20-28]()

---

# Page: Simulation Preparation & Management

# Simulation Preparation & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/simulation.py](backend/app/api/simulation.py)
- [backend/app/services/oasis_profile_generator.py](backend/app/services/oasis_profile_generator.py)
- [backend/app/services/simulation_config_generator.py](backend/app/services/simulation_config_generator.py)
- [backend/app/services/simulation_manager.py](backend/app/services/simulation_manager.py)
- [backend/tests/test_platform_profiles.py](backend/tests/test_platform_profiles.py)
- [backend/tests/test_profile_field_normalization.py](backend/tests/test_profile_field_normalization.py)

</details>



The **Simulation Preparation & Management** layer is responsible for transforming static Knowledge Graph data into a dynamic social simulation environment. This process involves extracting entities from Zep Cloud, generating detailed psychological personas via LLMs, and synthesizing complex simulation parameters (timing, events, and platform-specific logic) to drive the OASIS simulation engine.

## 1. Preparation Workflow Overview

The preparation phase is triggered via the `/api/simulation/prepare/<simulation_id>` endpoint [backend/app/api/simulation.py:303-304](). It follows a structured pipeline managed by the `SimulationManager` [backend/app/services/simulation_manager.py:128-137]().

### Data Flow: From Graph to Simulation
The diagram below illustrates how natural language requirements and graph entities are converted into structured simulation configurations using code identifiers and service classes.

**Graph-to-Persona Transformation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["Document Text"] -- "Ontology Extraction" --> B["Zep Knowledge Graph"]
        C["Simulation Requirement"] -- "Analysis" --> D["LLM Strategy"]
    end

    subgraph "Code Entity Space (Backend Services)"
        B -- "fetch" --> E["ZepEntityReader"]
        E -- "EntityNode list" --> F["OasisProfileGenerator"]
        F -- "Parallel LLM Calls" --> G["OasisAgentProfile"]
        D -- "Parameter Synthesis" --> H["SimulationConfigGenerator"]
        H -- "SimulationParameters" --> I["simulation_config.json"]
    end

    subgraph "Simulation Space (Output)"
        G -- "Export CSV" --> J["twitter_profiles.csv"]
        G -- "Export JSON" --> K["reddit_profiles.json"]
        I -- "CLI Args" --> L["OASIS Engine"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
Sources: [backend/app/services/simulation_manager.py:255-325](), [backend/app/services/oasis_profile_generator.py:205-215](), [backend/app/services/simulation_config_generator.py:201-212]()

---

## 2. Core Components

### 2.1 SimulationManager
The `SimulationManager` acts as the central orchestrator for the preparation lifecycle [backend/app/services/simulation_manager.py:128-137](). It maintains the `SimulationState` [backend/app/services/simulation_manager.py:45-78](), which tracks the transition from `CREATED` to `READY` status [backend/app/services/simulation_manager.py:25-35]().

*   **Key Function:** `prepare_simulation_data` [backend/app/services/simulation_manager.py:255-325]().
    1.  **Entity Extraction:** Uses `ZepEntityReader` to fetch nodes from Zep Cloud [backend/app/services/simulation_manager.py:269-273]().
    2.  **Profile Generation:** Invokes `OasisProfileGenerator` to create personas [backend/app/services/simulation_manager.py:284-288]().
    3.  **Config Generation:** Invokes `SimulationConfigGenerator` to determine simulation logic [backend/app/services/simulation_manager.py:301-310]().
    4.  **Persistence:** Saves state to `state.json` [backend/app/services/simulation_manager.py:158-166]() and platform-specific profiles in the simulation's upload directory [backend/app/services/simulation_manager.py:140-143]().

Sources: [backend/app/services/simulation_manager.py:128-143](), [backend/app/services/simulation_manager.py:158-166](), [backend/app/services/simulation_manager.py:255-325]()

### 2.2 OasisProfileGenerator
This service converts `EntityNode` objects into `OasisAgentProfile` data structures [backend/app/services/oasis_profile_generator.py:79-110](). It handles complex field normalization through `_coerce_to_str` and `_coerce_to_str_list` to ensure LLM outputs fit schema requirements [backend/app/services/oasis_profile_generator.py:34-76]().

*   **Parallel Generation:** It utilizes `create_chat_completion` to generate detailed MBTI, age, gender, and social media bios for each entity [backend/app/services/oasis_profile_generator.py:21-22]().
*   **Platform Formatting:**
    *   `to_twitter_format()`: Outputs a dictionary compatible with Twitter simulation CSVs, including `friend_count` and `statuses_count` [backend/app/services/oasis_profile_generator.py:151-179]().
    *   `to_reddit_format()`: Outputs a dictionary compatible with Reddit simulation JSON, including `karma` [backend/app/services/oasis_profile_generator.py:123-149]().

Sources: [backend/app/services/oasis_profile_generator.py:79-110](), [backend/app/services/oasis_profile_generator.py:123-179](), [backend/app/services/oasis_profile_generator.py:205-215](), [backend/tests/test_profile_field_normalization.py:26-48]()

### 2.3 SimulationConfigGenerator
The `SimulationConfigGenerator` uses a multi-step LLM strategy to avoid context window limits and ensure high-fidelity simulation parameters [backend/app/services/simulation_config_generator.py:6-11]().

*   **Time Configuration:** Implements `CHINA_TIMEZONE_CONFIG` to simulate realistic activity cycles, including `peak_hours` (19:00-22:00) and `dead_hours` (00:00-05:00) [backend/app/services/simulation_config_generator.py:30-49]().
*   **Agent Activity:** Assigns `activity_level`, `sentiment_bias`, and `influence_weight` to each agent via `AgentActivityConfig` [backend/app/services/simulation_config_generator.py:53-82]().
*   **Event Injection:** Generates `initial_posts` and `scheduled_events` via the `EventConfig` class based on analyzed simulation requirements [backend/app/services/simulation_config_generator.py:115-128]().

Sources: [backend/app/services/simulation_config_generator.py:30-49](), [backend/app/services/simulation_config_generator.py:53-82](), [backend/app/services/simulation_config_generator.py:201-212]()

---

## 3. API Endpoints & Implementation

The simulation preparation logic is exposed via the `simulation_bp` blueprint [backend/app/api/simulation.py:11]().

| Endpoint | Method | Service Call | Description |
| :--- | :--- | :--- | :--- |
| `/create` | POST | `SimulationManager.create_simulation` | Initializes a new simulation entry and directory [backend/app/api/simulation.py:195-250](). |
| `/prepare/<sim_id>` | POST | `SimulationManager.prepare_simulation_data` | Starts the async task for entity extraction and persona generation [backend/app/api/simulation.py:303-349](). |
| `/status/<sim_id>` | GET | `SimulationManager._load_simulation_state` | Returns the current preparation progress and generated counts [backend/app/api/simulation.py:352-379](). |
| `/entities/<graph_id>` | GET | `ZepEntityReader.filter_defined_entities` | Retrieves filtered entities from Zep for UI preview [backend/app/api/simulation.py:78-121](). |
| `/entities/<graph_id>/<entity_uuid>` | GET | `ZepEntityReader.get_entity_with_context` | Retrieves detailed information for a single entity [backend/app/api/simulation.py:123-154](). |
| `/entities/<graph_id>/by-type/<entity_type>` | GET | `ZepEntityReader.get_entities_by_type` | Retrieves all entities of a specified type [backend/app/api/simulation.py:156-191](). |

Sources: [backend/app/api/simulation.py:11-15](), [backend/app/api/simulation.py:195-250](), [backend/app/api/simulation.py:303-379](), [backend/app/api/simulation.py:78-121](), [backend/app/api/simulation.py:123-154](), [backend/app/api/simulation.py:156-191]()

---

## 4. Execution Lifecycle

The following diagram bridges the backend service classes with the physical file outputs required by the OASIS engine using explicit code symbols.

**Service-to-File Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Layer (Python Services)"
        SM["SimulationManager"]
        OPG["OasisProfileGenerator"]
        SCG["SimulationConfigGenerator"]
    end

    subgraph "Storage Layer (Uploads/Simulations/ID/)"
        ST["state.json"]
        TC["twitter_profiles.csv"]
        RJ["reddit_profiles.json"]
        SC["simulation_config.json"]
    end

    SM -- "manages" --> ST
    OPG -- "generates" --> TC
    OPG -- "generates" --> RJ
    SCG -- "generates" --> SC

    subgraph "Engine Layer (Scripts)"
        Runner["SimulationRunner"]
        Script["run_parallel_simulation.py"]
    end

    SC -- "read by" --> Script
    TC -- "read by" --> Script
    RJ -- "read by" --> Script
    Script -- "monitored by" --> Runner
```
Sources: [backend/app/services/simulation_manager.py:140-143](), [backend/app/services/simulation_manager.py:158-166](), [backend/app/services/oasis_profile_generator.py:123-179](), [backend/app/services/simulation_config_generator.py:196-198]()

### Preparation Phases
1.  **Entity Fetching:** `ZepEntityReader` uses `filter_defined_entities` to pull nodes from the Zep Graph while excluding generic "Entity" or "Node" labels [backend/app/api/simulation.py:102-107](). It fetches both nodes and edges to provide full context [backend/app/services/zep_entity_reader.py:221-226]().
2.  **Persona Synthesis:** `OasisProfileGenerator` runs batches of LLM calls to create detailed bios. It performs context enrichment by searching Zep for related edges to ensure persona accuracy [backend/app/services/oasis_profile_generator.py:205-215](). It handles nested LLM structures via `_coerce_to_str` [backend/app/services/oasis_profile_generator.py:34-55]().
3.  **Configuration Synthesis:** `SimulationConfigGenerator` determines the `total_simulation_hours` and `minutes_per_round` to optimize the simulation speed [backend/app/services/simulation_config_generator.py:85-112](). It uses a multi-batch approach for large agent counts [backend/app/services/simulation_config_generator.py:216-217]().

Sources: [backend/app/services/simulation_manager.py:255-325](), [backend/app/api/simulation.py:102-107](), [backend/app/services/simulation_config_generator.py:244-253](), [backend/app/services/zep_entity_reader.py:221-240](), [backend/app/services/oasis_profile_generator.py:34-55]()

---

# Page: Simulation Execution Engine

# Simulation Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/services/__init__.py](backend/app/services/__init__.py)
- [backend/app/services/simulation_ipc.py](backend/app/services/simulation_ipc.py)
- [backend/app/services/simulation_runner.py](backend/app/services/simulation_runner.py)
- [backend/scripts/action_logger.py](backend/scripts/action_logger.py)
- [backend/scripts/run_parallel_simulation.py](backend/scripts/run_parallel_simulation.py)
- [backend/scripts/run_reddit_simulation.py](backend/scripts/run_reddit_simulation.py)
- [backend/scripts/run_twitter_simulation.py](backend/scripts/run_twitter_simulation.py)

</details>



The Simulation Execution Engine is the core component responsible for orchestrating the lifecycle of OASIS-based social simulations. It manages parallel processes for different social platforms (Twitter and Reddit), handles real-time inter-process communication (IPC) for agent interaction, and ensures that agent activities are logged and synchronized with the Zep Cloud knowledge graph.

## 1. System Architecture & Component Mapping

The engine operates as a bridge between the Flask backend services and the standalone OASIS simulation scripts. It uses a decoupled architecture where the simulation logic runs in independent subprocesses while the backend monitors status and injects commands.

### Code Entity Mapping
The following diagram maps high-level engine responsibilities to specific classes and scripts within the codebase.

**Execution Engine Entity Map**
```mermaid
graph TD
    subgraph "Flask Backend Service Layer"
        SR["SimulationRunner (simulation_runner.py)"]
        IPC_C["SimulationIPCClient (simulation_ipc.py)"]
        ZGM["ZepGraphMemoryManager (zep_graph_memory_updater.py)"]
    end

    subgraph "External Process Scripts"
        PS["run_parallel_simulation.py"]
        TS["run_twitter_simulation.py"]
        RS["run_reddit_simulation.py"]
        AL["PlatformActionLogger (action_logger.py)"]
        PIH["ParallelIPCHandler (run_parallel_simulation.py)"]
        IH_T["IPCHandler (run_twitter_simulation.py)"]
        IH_R["IPCHandler (run_reddit_simulation.py)"]
    end

    SR -- "spawns" --> PS
    SR -- "monitors logs" --> AL
    PS -- "uses" --> AL
    IPC_C -- "writes JSON commands" --> IPC_DIR["/ipc_commands/"]
    PS -- "reads via" --> PIH
    TS -- "reads via" --> IH_T
    RS -- "reads via" --> IH_R
    AL -- "writes" --> JSONL["actions.jsonl"]
    SR -- "reads" --> JSONL
    SR -- "dispatches actions" --> ZGM
```
Sources: [backend/app/services/simulation_runner.py:204-213](), [backend/scripts/run_parallel_simulation.py:1-26](), [backend/app/services/simulation_ipc.py:95-100](), [backend/scripts/run_parallel_simulation.py:217-237](), [backend/scripts/run_twitter_simulation.py:146-155](), [backend/scripts/run_reddit_simulation.py:146-155]()

## 2. Process Lifecycle Management

The `SimulationRunner` class manages the execution state of simulations. It is responsible for starting the simulation scripts as subprocesses and maintaining a `SimulationRunState` object for real-time tracking.

### Key Lifecycle Methods
-   **`start_simulation`**: Prepares the environment, initializes the action queue, and spawns the simulation script (e.g., `run_parallel_simulation.py`) using `subprocess.Popen` [backend/app/services/simulation_runner.py:316-410]().
-   **`stop_simulation`**: Sends a `CLOSE_ENV` command via IPC and terminates the subprocess if it doesn't exit gracefully [backend/app/services/simulation_runner.py:530-564]().
-   **`_monitor_process`**: A background thread that reads the subprocess standard output and updates the internal state [backend/app/services/simulation_runner.py:657-690]().

### Simulation Run States
The engine tracks simulation progress through the `RunnerStatus` enum: `IDLE`, `STARTING`, `RUNNING`, `PAUSED`, `STOPPING`, `STOPPED`, `COMPLETED`, and `FAILED` [backend/app/services/simulation_runner.py:40-49](). The `SimulationRunState` dataclass holds the real-time status, including current rounds, simulated hours, action counts, and recent actions for both platforms [backend/app/services/simulation_runner.py:110-153]().

Sources: [backend/app/services/simulation_runner.py:40-49](), [backend/app/services/simulation_runner.py:110-153](), [backend/app/services/simulation_runner.py:316-410]()

## 3. Parallel Simulation Execution

MiroFish supports concurrent simulation on multiple platforms. The `run_parallel_simulation.py` script acts as a master orchestrator for the OASIS environment. Individual platform simulations can also be run using `run_twitter_simulation.py` and `run_reddit_simulation.py`.

### Execution Flow
1.  **Environment Setup**: Configures UTF-8 encoding for Windows compatibility by monkey-patching the built-in `open` function and setting environment variables like `PYTHONUTF8` [backend/scripts/run_parallel_simulation.py:35-65](). Similar setup is present in single-platform scripts [backend/scripts/run_twitter_simulation.py:33-65](), [backend/scripts/run_reddit_simulation.py:33-65]().
2.  **Logging Control**: Disables redundant OASIS internal logging (e.g., `social.agent`, `social.twitter`) to focus on custom action tracking [backend/scripts/run_parallel_simulation.py:120-139]().
3.  **Parallel Tasks**: `run_parallel_simulation.py` uses `asyncio.gather` to run Twitter and Reddit simulation loops concurrently within the same script [backend/scripts/run_parallel_simulation.py:463-485]().
4.  **Action Logging**: Every agent action (e.g., `CREATE_POST`, `LIKE_POST`) is recorded into platform-specific `actions.jsonl` files via the `PlatformActionLogger` [backend/scripts/action_logger.py:43-63]().
5.  **Wait Mode**: After the defined simulation rounds finish, the script enters a wait mode instead of exiting, allowing the user to perform "Interviews" with agents [backend/scripts/run_parallel_simulation.py:518-535]().

Sources: [backend/scripts/run_parallel_simulation.py:35-65](), [backend/scripts/run_parallel_simulation.py:463-485](), [backend/scripts/action_logger.py:22-37](), [backend/scripts/run_twitter_simulation.py:33-65](), [backend/scripts/run_reddit_simulation.py:33-65]()

## 4. Inter-Process Communication (IPC) Layer

Because the simulation runs in a separate process, the Flask backend communicates with it using a file-based IPC mechanism defined in `simulation_ipc.py`.

### IPC Mechanism
-   **Command Dispatch**: `SimulationIPCClient` writes a JSON file containing a unique `command_id` and `command_type` (e.g., `INTERVIEW`, `CLOSE_ENV`) to the `ipc_commands/` directory [backend/app/services/simulation_ipc.py:139-151]().
-   **Command Handling**: The `ParallelIPCHandler` (for parallel simulations) or `IPCHandler` (for single-platform simulations) polls this directory. When a command is detected, it executes the action within the OASIS environment [backend/scripts/run_parallel_simulation.py:217-245](), [backend/scripts/run_twitter_simulation.py:170-191](), [backend/scripts/run_reddit_simulation.py:170-191]().
-   **Response Retrieval**: Once completed, the simulation script writes a response to `ipc_responses/`. The backend polls this file to return the result to the frontend [backend/app/services/simulation_ipc.py:154-172]().

**IPC Sequence Diagram**
```mermaid
sequenceDiagram
    participant B as "FlaskBackend (SimulationIPCClient)"
    participant FS as "FileSystem (ipc_commands/, ipc_responses/)"
    participant S as "SimulationScript (ParallelIPCHandler/IPCHandler)"

    B->>FS: "Write IPCCommand (command_id.json)"
    loop "Polling for Commands"
        S->>FS: "Check ipc_commands/ for new files"
    end
    FS-->>S: "Read command_id.json"
    S->>S: "Execute Command (e.g., agent.step(ManualAction))"
    S->>FS: "Write IPCResponse (command_id.json)"
    loop "Polling for Responses"
        B->>FS: "Check ipc_responses/ for command_id.json"
    end
    FS-->>B: "Read response_data"
    B-->>B: "Process IPCResponse and return to API"
    B->>FS: "Clean up command and response files"
```
Sources: [backend/app/services/simulation_ipc.py:95-123](), [backend/scripts/run_parallel_simulation.py:217-245](), [backend/scripts/run_twitter_simulation.py:146-155](), [backend/scripts/run_reddit_simulation.py:146-155]()

## 5. Action Logging and Graph Synchronization

As agents perform actions, the engine ensures these activities are persisted and reflected in the Knowledge Graph.

### Action Logging
The `SimulationLogManager` [backend/scripts/action_logger.py:119-138]() provides a unified interface for logging, delegating to `PlatformActionLogger` instances for platform-specific logs. The `PlatformActionLogger` generates structured JSONL entries for every event:
-   **`log_simulation_start`**: Metadata about the run, including total rounds and agent counts [backend/scripts/action_logger.py:92-103]().
-   **`log_round_start/end`**: Boundaries for simulation time steps [backend/scripts/action_logger.py:68-90]().
-   **`log_action`**: Specific details including `agent_id`, `action_type`, and `action_args` (e.g., post content) [backend/scripts/action_logger.py:43-63]().

### Zep Memory Synchronization
The `ZepGraphMemoryManager` (invoked via `SimulationRunner`) monitors the action logs. It converts structured actions into natural language episodes and pushes them to Zep Cloud [backend/app/services/simulation_runner.py:24-28](). This allows the `ReportAgent` to later retrieve agent activities as part of the knowledge graph.

Sources: [backend/scripts/action_logger.py:43-63](), [backend/app/services/simulation_runner.py:24-28](), [backend/scripts/action_logger.py:119-138]()

## 6. Cleanup and Recovery

The engine implements robust cleanup to prevent orphaned simulation processes.
-   **`atexit` Registration**: `SimulationRunner` registers a cleanup function via `register_cleanup()` to kill all active subprocesses when the Flask server shuts down [backend/app/services/simulation_runner.py:276-302]().
-   **Signal Handling**: Simulation scripts handle `SIGINT` and `SIGTERM` to ensure platform environments are closed properly before exiting [backend/scripts/run_parallel_simulation.py:537-561]().
-   **Status Persistence**: The simulation state is saved to `run_state.json` in the project's upload directory, allowing the backend to recover the status of a simulation even after a restart [backend/app/services/simulation_runner.py:216-225]().

Sources: [backend/app/services/simulation_runner.py:276-302](), [backend/scripts/run_parallel_simulation.py:537-561]()

---

# Page: Zep Memory Integration

# Zep Memory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/services/zep_graph_memory_updater.py](backend/app/services/zep_graph_memory_updater.py)
- [backend/app/utils/zep_lifecycle.py](backend/app/utils/zep_lifecycle.py)
- [backend/app/utils/zep_paging.py](backend/app/utils/zep_paging.py)
- [backend/tests/test_zep_edge_paging.py](backend/tests/test_zep_edge_paging.py)
- [backend/tests/test_zep_graph_lifecycle.py](backend/tests/test_zep_graph_lifecycle.py)

</details>



The Zep Memory Integration layer provides persistent long-term memory for MiroFish. It synchronizes agent simulation activities into the Zep Cloud Knowledge Graph and provides robust pagination, retry logic, and process-local lifecycle coordination.

## ZepGraphMemoryUpdater

The `ZepGraphMemoryUpdater` class is responsible for monitoring agent activities during simulation runs and converting them into natural language episodes that Zep ingests to update its knowledge graph [backend/app/services/zep_graph_memory_updater.py:10-11]().

### Activity Conversion Logic
When an agent performs an action (such as `CREATE_POST` or `LIKE_POST`), the `AgentActivity` dataclass [backend/app/services/zep_graph_memory_updater.py:26-34]() transforms raw action arguments into descriptive text via `to_episode_text()` [backend/app/services/zep_graph_memory_updater.py:36-67](). This ensures Zep's internal LLM extracts entities and relationships accurately without simulation-specific artifacts corrupting the knowledge graph:

| Action Type | Description Logic | Source |
| :--- | :--- | :--- |
| `CREATE_POST` | Captures post content: "发布了一条帖子：「{content}」" | [backend/app/services/zep_graph_memory_updater.py:69-73]() |
| `LIKE_POST` | Captures author and content: "点赞了{author}的帖子：「{content}」" | [backend/app/services/zep_graph_memory_updater.py:75-86]() |
| `FOLLOW` | Captures target user: "关注了用户「{target_user_name}」" | [backend/app/services/zep_graph_memory_updater.py:134-140]() |
| `CREATE_COMMENT` | Captures context: "在{author}的帖子「{post}」下评论道：「{content}」" | [backend/app/services/zep_graph_memory_updater.py:142-156]() |
| `QUOTE_POST` | Captures original and quote: "引用了{author}的帖子...并评论道：「{content}」" | [backend/app/services/zep_graph_memory_updater.py:114-132]() |
| `SEARCH_POSTS` | Captures query: "搜索了「{query}」" | [backend/app/services/zep_graph_memory_updater.py:184-187]() |

Sources: [backend/app/services/zep_graph_memory_updater.py:26-187]()

### Batch Processing and Syncing
To manage high-frequency simulation events and optimize network overhead, the updater utilizes a background worker thread and a thread-safe activity queue [backend/app/services/zep_graph_memory_updater.py:221-222]().

1.  **Queueing**: Events are pushed into `_activity_queue` via `add_activity` [backend/app/services/zep_graph_memory_updater.py:270-285]().
2.  **Worker Loop**: The internal worker gathers activities up to a configured `BATCH_SIZE` or until `SEND_INTERVAL` elapses [backend/app/services/zep_graph_memory_updater.py:313-345]().
3.  **Zep Ingestion**: Batched episodes are submitted to Zep Cloud via `client.graph.add` [backend/app/services/zep_graph_memory_updater.py:382](). Pending UUIDs are tracked to verify processing completion [backend/app/services/zep_graph_memory_updater.py:400-450]().

Sources: [backend/app/services/zep_graph_memory_updater.py:207-450]()

## Cursor-Based Pagination Utilities

Zep Cloud restricts the payload size of nodes and edges returned in a single query. The `zep_paging` module implements complete pagination using opaque response cursors [backend/app/utils/zep_paging.py:1]().

### Implementation Details
Transient network errors are managed by `_fetch_page_with_retry` [backend/app/utils/zep_paging.py:21-36](), which internally uses `call_zep_read_with_retry` [backend/app/utils/zep_paging.py:31]() applying exponential backoff for HTTP 408, 429, and 5xx status codes [backend/app/utils/zep.py:135-160]().

*   **`fetch_all_nodes`**: Iterates through `client.graph.node.with_raw_response.get_by_graph_id`, parsing the `zep-next-cursor` header for subsequent page requests [backend/app/utils/zep_paging.py:121-139]().
*   **`fetch_all_edges`**: Follows equivalent logic using `client.graph.edge.with_raw_response.get_by_graph_id` [backend/app/utils/zep_paging.py:142-160]().
*   **Safety Guards**: Detects stalled pagination cursors to prevent infinite loops and supports an explicit `max_items` cap [backend/app/utils/zep_paging.py:94-114]().

Title: Zep Pagination and Entity Retrieval
```mermaid
sequenceDiagram
    participant S as "GraphBuilderService"
    participant ZP as "zep_paging.py"
    participant ZC as "Zep Cloud API"

    S->>ZP: "fetch_all_nodes(client, graph_id)"
    loop "until next_cursor is None"
        ZP->>ZC: "GET /graph/{id}/nodes?limit=100"
        ZC-->>ZP: "Response (data, headers["zep-next-cursor"])"
        ZP->>ZP: "Append data to all_items"
        ZP->>ZC: "GET /graph/{id}/nodes?limit=100&cursor=..."
    end
    ZP-->>S: "list[Any] (All Nodes)"
```

Sources: [backend/app/utils/zep_paging.py:55-160](), [backend/app/utils/zep.py:135-160]()

## Lifecycle and Reliability

### Shared Client and Retries
MiroFish maintains a process-shared Zep client via `get_zep_client` [backend/app/utils/zep.py:65-83]() with a default 60-second timeout [backend/app/utils/zep.py:25](). The retry handler `call_zep_read_with_retry` [backend/app/utils/zep.py:126-160]() respects `Retry-After` headers for rate limits (`429`) and timeout responses (`408`) [backend/app/utils/zep.py:147-151]().

### Graph Lifecycle Lock
To eliminate race conditions between graph mutations (such as resets or deletions) and simulation updates, `zep_lifecycle.py` exposes re-entrant graph locks keyed by `graph_id` (`graph_lifecycle_lock`) [backend/app/utils/zep_lifecycle.py:17-23](). Long-running read leases are registered via `register_graph_reader` to protect graph structural integrity [backend/app/utils/zep_lifecycle.py:26-32](). This mechanism ensures that critical operations like graph deletion do not proceed if there are active readers or updaters, as demonstrated by tests preventing graph deletion during active simulation finalization [backend/tests/test_zep_graph_lifecycle.py:95-117]().

Sources: [backend/app/utils/zep.py:1-162](), [backend/app/utils/zep_lifecycle.py:1-51](), [backend/tests/test_zep_graph_lifecycle.py:95-117]()

## System Integration: Simulation to Memory

This diagram bridges the Natural Language Space of simulation execution to the Code Entity Space of Zep persistence.

Title: Simulation Action to Zep Knowledge Graph Flow
```mermaid
graph TD
    subgraph "Simulation Execution (OASIS Scripts)"
        A["run_parallel_simulation.py"] -->|Writes JSONL| B["actions.jsonl"]
    end

    subgraph "Backend Service Space"
        C["ZepGraphMemoryUpdater"] -->|Polls| B
        C -->|1. Convert| D["AgentActivity.to_episode_text()"]
        D -->|2. Buffer| E["_platform_buffers"]
        E -->|3. Batch Sync| F["Zep.graph.add()"]
    end

    subgraph "Zep Cloud Entity Space"
        F --> G["Zep Graph Store"]
        G --> H["Nodes (Entities)"]
        G --> I["Edges (Facts)"]
    end

    subgraph "Retrieval Space"
        J["ReportAgent"] -->|Search| K["ZepToolsService"]
        K -->|fetch_all_nodes| L["zep_paging.py"]
        L -->|Query| G
    end
```

Sources: [backend/app/services/zep_graph_memory_updater.py:207-285](), [backend/app/utils/zep_paging.py:121-160](), [backend/app/utils/zep.py:135-160]()

---

# Page: Report Agent & Analysis

# Report Agent & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/report.py](backend/app/api/report.py)
- [backend/app/services/report_agent.py](backend/app/services/report_agent.py)
- [backend/app/services/zep_tools.py](backend/app/services/zep_tools.py)
- [backend/tests/test_report_tool_result_sanitizer.py](backend/tests/test_report_tool_result_sanitizer.py)

</details>



This page covers the **Report Agent & Analysis** subsystem of MiroFish, which constitutes the final stage of the simulation pipeline. The Report Agent synthesizes raw simulation data and knowledge graph records into a multi-chapter analytical report using an autonomous ReACT (Reasoning and Acting) loop, backed by specialized Zep graph retrieval tools and file-based persistence.

---

### 1. Report Agent Architecture

The `ReportAgent` class [backend/app/services/report_agent.py:12-31]() coordinates the generation workflow by first planning a table of contents (outline) and then iteratively generating each section using specialized search tools. It records detailed execution traces via `ReportLogger` [backend/app/services/report_agent.py:36-42](), outputting JSONL logs to track reasoning steps, tool calls, and LLM responses.

#### Data Flow: Generation to Persistence
The diagram below maps the runtime components involved in report generation from natural language requests to code entities and disk persistence.

**Report Generation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ReportAgent (report_agent.py)"]
        B["ZepToolsService (zep_tools.py)"]
        C["ReportManager (report_agent.py)"]
        D["ReportLogger (report_agent.py)"]
        E["LLMClient (llm_client.py)"]
    end

    subgraph "Data & External"
        Z["Zep Cloud Graph"]
        F["agent_log.jsonl"]
        G["report.json"]
    end

    A -->|"1. Plan Outline"| E
    A -->|"2. Loop Sections"| B
    B -->|"3. Search/Retrieve"| Z
    A -->|"4. Reasoning (ReACT)"| E
    A -->|"5. Log Actions"| D
    D -->|"Write [backend/app/services/report_agent.py:97-98]()"| F
    A -->|"6. Finalize"| C
    C -->|"Save [backend/app/api/report.py:157-162]()"| G
```
**Sources:** [backend/app/services/report_agent.py:1-11](), [backend/app/services/report_agent.py:36-55](), [backend/app/services/zep_tools.py:1-10](), [backend/app/api/report.py:33-56]()

---

### 2. ZepToolsService: The Analysis Toolkit

The `ZepToolsService` [backend/app/services/zep_tools.py:5-9]() provides the `ReportAgent` with high-level tools for querying the Zep Knowledge Graph. These tools abstract complex graph traversals and hybrid searches into intuitive interfaces for the LLM.

| Tool Name | Class/Method | Purpose |
| :--- | :--- | :--- |
| **InsightForge** | `InsightForgeResult` | Performs multi-dimensional retrieval by generating sub-queries to find semantic facts, entity insights, and relationship chains [backend/app/services/zep_tools.py:144-174](). |
| **PanoramaSearch** | `PanoramaResult` | Retrieves a broad overview of the graph, including expired or historical contents to study temporal evolution [backend/app/services/zep_tools.py:220-235](). |
| **QuickSearch** | `SearchResult` | Executes lightweight semantic searches for fast fact retrieval [backend/app/services/zep_tools.py:33-48](). |
| **InterviewSubAgent** | `InterviewResult` | Simulates a Q&A session with specific agent profiles extracted from the simulation to capture individual perspectives [backend/app/services/zep_tools.py:30]().

**Tool Integration Logic**
```mermaid
graph LR
    subgraph "ReportAgent Loop"
        RA["ReportAgent (report_agent.py)"]
    end

    subgraph "ZepToolsService (zep_tools.py)"
        IF["InsightForgeResult"]
        PS["PanoramaResult"]
        QS["SearchResult"]
        ISA["InterviewResult"]
    end

    RA --> IF
    RA --> PS
    RA --> QS
    RA --> ISA

    IF -->|"call_zep_read_with_retry [backend/app/services/zep_tools.py:23]()"| Zep["Zep Cloud"]
    PS -->|"fetch_all_nodes [backend/app/services/zep_tools.py:21]()"| Zep
    ISA -->|"LLMClient [backend/app/services/zep_tools.py:19]()"| Zep
```
**Sources:** [backend/app/services/zep_tools.py:144-216](), [backend/app/services/zep_tools.py:220-235](), [backend/app/services/report_agent.py:25-32]()

---

### 3. The ReACT Reasoning Loop

For every report section, the `ReportAgent` executes an iterative ReACT loop. This protocol enables the agent to formulate thoughts, invoke search tools, observe outputs, and refine its conclusions before writing the final section markdown.

1.  **Thought**: The LLM determines what information is missing based on the section outline and simulation requirements, logged via `log_react_thought` [backend/app/services/report_agent.py:153-165]().
2.  **Action**: The agent selects a tool (e.g., `InsightForge`) with explicit parameters, recorded via `log_tool_call` [backend/app/services/report_agent.py:167-187]().
3.  **Observation**: Tool results are fed back into the prompt context, tracked via `log_tool_result` [backend/app/services/report_agent.py:189-210]().
4.  **Final Answer**: Once sufficient context is gathered, the agent synthesizes the final Markdown content for the section, logged via `log_llm_response` [backend/app/services/report_agent.py:212-234]().

To prevent hallucinated tool outputs from contaminating downstream processing, the `_strip_fake_tool_results` method cleans up any unauthorized `<tool_result>` tags [backend/tests/test_report_tool_result_sanitizer.py:3-28]().

**Sources:** [backend/app/services/report_agent.py:153-234](), [backend/app/services/report_agent.py:3-10](), [backend/tests/test_report_tool_result_sanitizer.py:1-28]()

---

### 4. Persistence & Management

The persistence layer manages report files and metadata on disk.

*   **Storage Path**: Reports and associated logs are saved under `Config.UPLOAD_FOLDER/reports/{report_id}/` [backend/app/services/report_agent.py:52-54]().
*   **Detailed Logs**: `agent_log.jsonl` tracks every action, stage transition, tool call, and LLM output [backend/app/services/report_agent.py:36-42]().
*   **Structured Entries**: Each log entry contains metadata fields like `action`, `stage`, `section_title`, and `details` [backend/app/services/report_agent.py:85-94]().

**Sources:** [backend/app/services/report_agent.py:36-98](), [backend/app/api/report.py:157-163]()

---

### 5. API Endpoints (`/api/report`)

The `/api/report` blueprint [backend/app/api/report.py:11]() handles report generation requests, background task initialization, and status checks.

#### Generation & Status Endpoints
*   **POST `/generate`**: Initiates asynchronous report generation. It validates that simulation execution and graph ingestion have reached a terminal state [backend/app/api/report.py:84-117]() before spinning up the background worker [backend/app/api/report.py:153-180]().
*   **GET `/generate/status`**: Polls the task queue for progress updates and recent log messages [backend/app/api/report.py:38]().

#### Graph Safety & Memory Paging
To prevent race conditions where a graph is deleted or modified while a report is being generated, the API uses `graph_lifecycle_lock` [backend/app/api/report.py:22](). When fetching large graphs, the subsystem uses `fetch_all_nodes` and `fetch_all_edges` from `zep_paging.py`, which implements cursor pagination and exponential backoff retry mechanisms [backend/app/utils/zep_paging.py:121-160]().

#### Interaction & Chat
*   **POST `/chat`**: Powers interactive queries where users can converse with the Report Agent or individual simulation agents using the underlying `ZepToolsService` [backend/app/services/report_agent.py:3-10]().

**Sources:** [backend/app/api/report.py:33-180](), [backend/app/api/report.py:21-26](), [backend/app/utils/zep_paging.py:1-160](), [backend/app/services/report_agent.py:3-10]()

---

# Page: Backend Utilities & Infrastructure

# Backend Utilities & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/models/__init__.py](backend/app/models/__init__.py)
- [backend/app/models/project.py](backend/app/models/project.py)
- [backend/app/utils/__init__.py](backend/app/utils/__init__.py)
- [backend/app/utils/llm_client.py](backend/app/utils/llm_client.py)
- [backend/app/utils/locale.py](backend/app/utils/locale.py)
- [backend/app/utils/openai_chat_compat.py](backend/app/utils/openai_chat_compat.py)
- [backend/app/utils/retry.py](backend/app/utils/retry.py)
- [backend/tests/test_llm_json_responses.py](backend/tests/test_llm_json_responses.py)
- [backend/tests/test_ontology_api_errors.py](backend/tests/test_ontology_api_errors.py)
- [backend/tests/test_ontology_generator.py](backend/tests/test_ontology_generator.py)
- [backend/tests/test_openai_chat_compat.py](backend/tests/test_openai_chat_compat.py)
- [frontend/package-lock.json](frontend/package-lock.json)

</details>



The MiroFish backend infrastructure provides foundational services required for Large Language Model (LLM) interaction, persistent project management, asynchronous task tracking, file parsing, and robust logging. These utilities ensure that the high-level simulation logic remains decoupled from specific API implementations and environment configurations.

## LLM Client & Compatibility Layer

The `LLMClient` class acts as a unified interface for interacting with OpenAI-compatible APIs. It handles authentication, model selection, and specific post-processing requirements for various model outputs.

### Key Features
*   **Unified Interface**: Wraps the `openai` Python library to provide standard `chat` and `chat_json` methods [backend/app/utils/llm_client.py:91-110]().
*   **Response Cleaning**: Automatically removes `<think>` reasoning tags and Markdown JSON fences from response content via `_clean_chat_text` [backend/app/utils/llm_client.py:67-74]().
*   **JSON Enforcement & Recovery**: The `chat_json` method implements sophisticated retry logic. If a provider rejects the `response_format` parameter, the client falls back to prompt-only guidance [backend/app/utils/llm_client.py:181-207](). It also detects partial JSON objects caused by token limits (indicated by `finish_reason="length"`) and retries without a token cap [backend/tests/test_llm_json_responses.py:50-65]().
*   **GPT-5 Compatibility**: The `openai_chat_compat.py` module detects GPT-5 family models to adapt parameters, such as using `max_completion_tokens` instead of `max_tokens` and omitting `temperature` by default [backend/app/utils/openai_chat_compat.py:13-57]().

### LLM Interaction Flow

The following diagram illustrates how the `LLMClient` and its compatibility layer bridge the gap between structured application requests and raw model outputs.

**Diagram: LLM Data Transformation & Compatibility**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        A["OntologyGenerator"] -- "calls chat_json()" --> B["LLMClient.chat_json"]
        B -- "calls _create_completion" --> C["LLMClient._create_completion"]
        C -- "calls create_chat_completion" --> D["openai_chat_compat.py"]
    end

    subgraph "Natural_Language_Space_(External_API)"
        D -- "HTTP POST (OpenAI Format)" --> E["LLM_API_Provider"]
        E -- "Raw Response with <think> or markdown" --> D
    end

    subgraph "Data_Processing"
        D -- "extract_chat_completion_text" --> F["Raw_String"]
        F -- "_clean_chat_text" --> G["Cleaned_JSON_String"]
        G -- "json.loads()" --> H["Python_Dictionary"]
    end

    H --> A
```
Sources: [backend/app/utils/llm_client.py:159-225](), [backend/app/utils/openai_chat_compat.py:20-57](), [backend/app/utils/llm_client.py:67-74]()

## Project & Task Management

MiroFish uses a dual-layer management system to handle long-lived simulation contexts and asynchronous background processes.

### ProjectManager
The `ProjectManager` handles the persistence of the `Project` entity, which stores the state of a simulation lifecycle, including uploaded files, generated ontologies, and Zep graph IDs [backend/app/models/project.py:101-102]().
*   **Persistence**: Projects are stored as JSON files in `uploads/projects/{project_id}/project.json` [backend/app/models/project.py:105-120]().
*   **Status Tracking**: Projects transition through states defined in `ProjectStatus`: `CREATED`, `ONTOLOGY_GENERATED`, `GRAPH_BUILDING`, `GRAPH_COMPLETED`, and `FAILED` [backend/app/models/project.py:17-23]().

### TaskManager
The `TaskManager` (defined in `backend/app/models/task.py`) is a thread-safe singleton used to track the progress of asynchronous operations, such as building a knowledge graph from thousands of text chunks.
*   **Progress Monitoring**: Stores `progress` (0-100) and `progress_detail` (dictionaries for specific sub-steps) [backend/app/models/task.py:30-35]().
*   **Lifecycle**: Tasks move from `PENDING` to `PROCESSING` and finally `COMPLETED` or `FAILED` [backend/app/models/task.py:14-19]().

**Diagram: Project and Task Entity Relationship**
```mermaid
erDiagram
    "ProjectManager" ||--o{ "Project" : "manages"
    "Project" {
        string project_id
        string status
        string graph_build_task_id
    }
    "TaskManager" ||--o{ "Task" : "tracks"
    "Task" {
        string task_id
        int progress
        dict progress_detail
        string status
    }
    "Project" ||--o| "Task" : "references_by_task_id"
```
Sources: [backend/app/models/project.py:27-53](), [backend/app/models/project.py:101-195](), [backend/app/models/task.py:1-61]()

## File Processing & Text Extraction

The `FileParser` class provides a unified interface for extracting text from multiple document formats.

### Extraction Logic
*   **PDF Extraction**: Uses `PyMuPDF` (`fitz`) to iterate through pages and extract text blocks via `_extract_from_pdf` [backend/app/utils/file_parser.py:111-125]().
*   **Charset Detection**: Implements a multi-level fallback strategy in `_read_text_with_fallback`. It first attempts `UTF-8`, then uses `charset_normalizer`, followed by `chardet`, and finally `UTF-8` with replacement characters [backend/app/utils/file_parser.py:11-58]().
*   **Text Chunking**: The `split_text_into_chunks` utility breaks large documents into manageable segments, attempting to split at sentence boundaries (`。`, `！`, `？`, `.`, etc.) to maintain semantic integrity [backend/app/utils/file_parser.py:161-202]().

**Diagram: Document Ingestion Pipeline**
```mermaid
graph LR
    subgraph "Input_Files"
        PDF[".pdf"]
        MD[".md / .markdown"]
        TXT[".txt"]
    end

    subgraph "FileParser_Logic"
        PDF --> P_PDF["_extract_from_pdf (PyMuPDF)"]
        MD --> P_FALLBACK["_read_text_with_fallback"]
        TXT --> P_FALLBACK
        P_FALLBACK --> CD["Charset_Detection_Loop"]
    end

    subgraph "Code_Entity_Space"
        P_PDF --> EXT["FileParser.extract_text"]
        CD --> EXT
        EXT --> CHUNK["split_text_into_chunks"]
    end

    CHUNK --> OUT["List[str]_Chunks"]
```
Sources: [backend/app/utils/file_parser.py:61-202]()

## Infrastructure Utilities

### Localization (I18n)
The `locale.py` module manages multi-language support for the backend, primarily for LLM instructions and error messages.
*   **Thread Local Storage**: Uses `threading.local()` to store the current locale for background threads [backend/app/utils/locale.py:6-25]().
*   **Automatic Detection**: If a request context exists, it detects language via the `Accept-Language` header [backend/app/utils/locale.py:28-32]().
*   **Translation Mapping**: The `t()` function performs nested key lookups in JSON translation files with fallback to Chinese (`zh`) [backend/app/utils/locale.py:35-63]().

### Logging System
The system uses a centralized logger configured via `setup_logger` [backend/app/utils/logger.py:30-88]().
*   **Dual Output**: Logs are sent to the console (INFO level) and a rotating file (DEBUG level).
*   **RotatingFileHandler**: Log files are capped at 10MB (`maxBytes=10 * 1024 * 1024`) with a backup count of 5 [backend/app/utils/logger.py:68-73]().
*   **UTF-8 Enforcement**: On Windows systems, the logger reconfigures `sys.stdout` and `sys.stderr` to use UTF-8 via `_ensure_utf8_stdout` [backend/app/utils/logger.py:13-23]().
*   **Global Access**: The `run.py` entry point ensures the platform environment is configured for UTF-8 before initializing the Flask application [backend/run.py:8-16]().

### Retry Mechanism
To handle the inherent instability of external LLM APIs, MiroFish provides robust retry utilities in `backend/app/utils/retry.py`.
*   **Exponential Backoff**: The `retry_with_backoff` decorator implements an increasing delay between attempts [backend/app/utils/retry.py:15-40]().
*   **Jitter**: Random noise is added to retry intervals to prevent synchronized "thundering herd" API requests [backend/app/utils/retry.py:59-61]().
*   **Batch Processing**: `RetryableAPIClient.call_batch_with_retry` allows processing a list of items where each individual item failure can be retried independently [backend/app/utils/retry.py:195-232]().

Sources: [backend/app/utils/locale.py:1-69](), [backend/app/utils/logger.py:1-108](), [backend/app/utils/retry.py:1-232](), [backend/run.py:8-16]()

---

# Page: Backend Testing & Validation

# Backend Testing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/services/zep_entity_reader.py](backend/app/services/zep_entity_reader.py)
- [backend/scripts/test_profile_format.py](backend/scripts/test_profile_format.py)
- [backend/scripts/validate_zep_cloud_integration.py](backend/scripts/validate_zep_cloud_integration.py)
- [backend/tests/test_simulation_prepare_failure.py](backend/tests/test_simulation_prepare_failure.py)
- [backend/tests/test_zep_cloud_contracts.py](backend/tests/test_zep_cloud_contracts.py)
- [backend/tests/test_zep_cloud_validation_script.py](backend/tests/test_zep_cloud_validation_script.py)
- [backend/tests/test_zep_entity_reader_edges.py](backend/tests/test_zep_entity_reader_edges.py)
- [backend/tests/test_zep_report_barrier.py](backend/tests/test_zep_report_barrier.py)
- [backend/tests/test_zep_simulation_barrier.py](backend/tests/test_zep_simulation_barrier.py)
- [locales/en.json](locales/en.json)
- [locales/zh.json](locales/zh.json)

</details>



This page details the backend testing suite, primarily located in `backend/tests/`, and the `backend/scripts/validate_zep_cloud_integration.py` validation tool. It covers pytest patterns for Zep contracts, paging mechanisms, ontology attribute validation, profile normalization, prepare-failure states, and the comprehensive Zep Cloud integration validation script.

## Pytest Patterns for Zep Contracts

The `backend/tests/test_zep_cloud_contracts.py` file contains a suite of tests designed to verify the correct interaction with the Zep Cloud API, ensuring that MiroFish adheres to the expected contract and handles various scenarios gracefully.

### Query Length Caps

MiroFish implements safeguards to prevent excessively long queries from being sent to the Zep Cloud API, which could lead to errors or inefficient processing.
The `test_report_search_caps_the_query_sent_to_zep` test verifies that the `ZepToolsService.search_graph` method truncates queries exceeding a predefined limit (400 characters) before sending them to Zep [backend/tests/test_zep_cloud_contracts.py:16-32](). Similarly, `test_profile_context_search_caps_both_queries_sent_to_zep` confirms that `OasisProfileGenerator` also caps queries when searching Zep for entity context [backend/tests/test_zep_cloud_contracts.py:35-57]().

Sources:
- [backend/tests/test_zep_cloud_contracts.py:16-32]()
- [backend/tests/test_zep_cloud_contracts.py:35-57]()

### Entity Context and Edge Handling

The `ZepEntityReader` service is responsible for fetching entities and their relationships from Zep. A critical aspect is ensuring that all relevant edges, including incoming and outgoing ones, are correctly retrieved and associated with an entity. The `test_entity_context_includes_incoming_edges_from_the_full_graph` test specifically validates this behavior. It mocks Zep's `get_edges` to simulate a scenario where it only returns outgoing edges, then asserts that `ZepEntityReader` correctly fetches all edges by iterating through the full graph when `graph_id` is provided [backend/tests/test_zep_cloud_contracts.py:59-121]().

The `test_pinned_zep_sdk_exposes_get_edges_not_get_entity_edges` and `test_get_node_edges_uses_the_supported_sdk_method` tests in `backend/tests/test_zep_entity_reader_edges.py` confirm that the `ZepEntityReader` correctly uses the `get_edges` method provided by the Zep SDK's `NodeClient` [backend/tests/test_zep_entity_reader_edges.py:7-44]().

Sources:
- [backend/tests/test_zep_cloud_contracts.py:59-121]()
- [backend/tests/test_zep_entity_reader_edges.py:7-44]()

### Error Handling and Resilience

Robust error handling is crucial for external API integrations. The tests ensure that Zep API failures are not silently converted into misleading "not found" or "empty data" responses.
- `test_entity_reader_does_not_turn_auth_failure_into_missing_entity` verifies that an `ApiError` (e.g., 401 Unauthorized) from Zep is re-raised by `ZepEntityReader.get_entity_with_context` [backend/tests/test_zep_cloud_contracts.py:123-137]().
- `test_entity_reader_does_not_turn_edge_failure_into_empty_data` confirms similar behavior for `ZepEntityReader.get_node_edges` when an edge retrieval fails (e.g., 403 Forbidden) [backend/tests/test_zep_cloud_contracts.py:139-152]().
- `test_report_tools_do_not_turn_zep_read_failures_into_empty_data` extends this to `ZepToolsService`, ensuring that read failures from Zep are propagated instead of returning empty data [backend/tests/test_zep_cloud_contracts.py:155-172]().

Sources:
- [backend/tests/test_zep_cloud_contracts.py:123-137]()
- [backend/tests/test_zep_cloud_contracts.py:139-152]()
- [backend/tests/test_zep_cloud_contracts.py:155-172]()

### Episode Processing and Document Ingestion

The `GraphBuilderService` manages the ingestion of episodes into Zep.
- `test_episode_processing_timeout_fails_instead_of_reporting_success` ensures that if Zep reports an episode as unprocessed after a timeout, `_wait_for_episodes` raises a `TimeoutError` [backend/tests/test_zep_cloud_contracts.py:175-190]().
- `test_document_ingestion_uses_current_batch_api_and_persists_identity` validates that document ingestion correctly uses the Zep batch API (`BatchAddItem`) and preserves the identity of the ingested documents [backend/tests/test_zep_cloud_contracts.py:193-203]().

Sources:
- [backend/tests/test_zep_cloud_contracts.py:175-190]()
- [backend/tests/test_zep_cloud_contracts.py:193-203]()

## Ontology Attributes and LLM Responses

The `backend/tests/test_ontology_generator.py` and `backend/tests/test_llm_json_responses.py` files focus on the `OntologyGenerator` and the `LLMClient`'s ability to handle JSON responses.

### Ontology Generation Context

The `OntologyGenerator` intelligently processes long texts to create a concise context for LLM processing.
- `test_short_ontology_context_keeps_original_text` confirms that short documents are passed directly without modification [backend/tests/test_ontology_generator.py:36-39]().
- `test_long_ontology_context_samples_across_document` verifies that long texts are chunked and summarized, with representative parts included in the context [backend/tests/test_ontology_generator.py:42-50]().
- `test_very_long_ontology_context_selects_representative_chunks` ensures that even very long documents are sampled to fit within the LLM's token limit, selecting a fixed number of chunks [backend/tests/test_ontology_generator.py:53-66]().

Sources:
- [backend/tests/test_ontology_generator.py:36-39]()
- [backend/tests/test_ontology_generator.py:42-50]()
- [backend/tests/test_ontology_generator.py:53-66]()

### LLM JSON Response Handling

The `LLMClient` provides robust mechanisms for handling JSON responses from LLMs, including retries and error detection.
- `test_ontology_generation_does_not_cap_structured_output_tokens` ensures that `OntologyGenerator` does not impose a `max_tokens` limit when requesting structured JSON output, allowing the LLM to complete its response [backend/tests/test_ontology_generator.py:69-79]().
- `test_chat_json_retries_truncated_completion_without_token_cap` verifies that if an LLM response is truncated (`finish_reason="length"`), `LLMClient.chat_json` retries the request without a `max_tokens` cap to allow for a complete response [backend/tests/test_llm_json_responses.py:49-65]().
- `test_chat_json_omits_token_cap_when_requested` confirms that `max_tokens` can be explicitly omitted [backend/tests/test_llm_json_responses.py:68-75]().
- `test_chat_json_retries_empty_content_once` handles cases where the LLM returns empty content, retrying once [backend/tests/test_llm_json_responses.py:78-91]().
- `test_chat_json_accepts_complete_object_before_trailing_text` allows for valid JSON followed by extraneous text [backend/tests/test_llm_json_responses.py:94-103]().
- `test_chat_json_rejects_a_second_json_document` prevents parsing multiple JSON objects in a single response [backend/tests/test_llm_json_responses.py:106-121]().
- `test_chat_json_rejects_top_level_array` enforces that the top-level JSON response must be an object, not an array [backend/tests/test_llm_json_responses.py:124-133]().
- `test_chat_json_error_does_not_echo_partial_model_output` ensures that sensitive partial LLM outputs are not leaked in error messages [backend/tests/test_llm_json_responses.py:136-150]().
- `test_chat_json_falls_back_only_for_explicit_response_format_rejection` and `test_response_format_fallback_keeps_content_retry_available` handle scenarios where the LLM provider explicitly rejects the `response_format` parameter, falling back to prompt-only JSON guidance and preserving content retry attempts [backend/tests/test_llm_json_responses.py:153-204]().

Sources:
- [backend/tests/test_ontology_generator.py:69-79]()
- [backend/tests/test_llm_json_responses.py:49-65]()
- [backend/tests/test_llm_json_responses.py:68-75]()
- [backend/tests/test_llm_json_responses.py:78-91]()
- [backend/tests/test_llm_json_responses.py:94-103]()
- [backend/tests/test_llm_json_responses.py:106-121]()
- [backend/tests/test_llm_json_responses.py:124-133]()
- [backend/tests/test_llm_json_responses.py:136-150]()
- [backend/tests/test_llm_json_responses.py:153-204]()

### Ontology API Error Handling

The `backend/tests/test_ontology_api_errors.py` file specifically tests how the Flask API handles errors during ontology generation.
- `test_ontology_api_returns_safe_truncation_error_and_failed_project` verifies that `LLMResponseError` due to truncation (e.g., `finish_reason="length"`) results in a 502 error, a user-friendly message, and marks the project as `FAILED` without exposing internal tracebacks [backend/tests/test_ontology_api_errors.py:20-47]().
- `test_ontology_api_does_not_expose_provider_error_body` ensures that raw provider error bodies are not exposed to the client, protecting sensitive information [backend/tests/test_ontology_api_errors.py:49-70]().

Sources:
- [backend/tests/test_ontology_api_errors.py:20-47]()
- [backend/tests/test_ontology_api_errors.py:49-70]()

## Zep Graph Lifecycle and Barriers

The `backend/tests/test_zep_graph_lifecycle.py`, `backend/tests/test_zep_report_barrier.py`, and `backend/tests/test_zep_simulation_barrier.py` files test the complex lifecycle management of Zep graphs, including creation, deletion, and synchronization barriers during simulation and reporting.

### Project Reset and Graph Deletion

When a project is reset, its associated Zep graph must be properly deleted.
- `test_project_reset_deletes_the_cloud_graph_before_clearing_reference` confirms that `graph_api.reset_project` calls `GraphBuilderService.delete_graph` on the cloud before clearing the `graph_id` from the project state [backend/tests/test_zep_graph_lifecycle.py:38-71]().
- `test_project_reset_refuses_a_graph_with_an_active_simulation` ensures that a project's graph cannot be deleted if there are active simulations using it, returning a 409 Conflict status [backend/tests/test_zep_graph_lifecycle.py:74-94]().
- `test_graph_delete_cannot_discard_an_updater_during_finalization` verifies that a graph updater cannot be discarded if a simulation is still in its finalization phase, preventing race conditions [backend/tests/test_zep_graph_lifecycle.py:97-117]().

Sources:
- [backend/tests/test_zep_graph_lifecycle.py:38-71]()
- [backend/tests/test_zep_graph_lifecycle.py:74-94]()
- [backend/tests/test_zep_graph_lifecycle.py:97-117]()

### Graph Build Task Management

The graph building process involves asynchronous tasks and state management.
- `test_repeated_build_request_reuses_the_existing_task` checks that if a graph build task is already in progress, subsequent requests for the same project reuse the existing task instead of starting a new one [backend/tests/test_zep_graph_lifecycle.py:120-148]().
- `test_stale_build_after_restart_is_recoverable_instead_of_reused` handles scenarios where a build task might be stale (e.g., after a backend restart) and marks the project as `FAILED` and recoverable, rather than reusing a non-existent task [backend/tests/test_zep_graph_lifecycle.py:151-184]().
- `test_stale_build_resumes_a_persisted_processing_batch` ensures that if a Zep batch operation is still processing, a stale build can resume monitoring that batch [backend/tests/test_zep_graph_lifecycle.py:187-211]().

Sources:
- [backend/tests/test_zep_graph_lifecycle.py:120-148]()
- [backend/tests/test_zep_graph_lifecycle.py:151-184]()
- [backend/tests/test_zep_graph_lifecycle.py:187-211]()

### Simulation and Report Barriers

Synchronization between simulation execution, Zep ingestion, and report generation is critical.
- `test_report_generation_waits_for_zep_ingestion` ensures that report generation will not proceed if Zep ingestion for the simulation is still pending, returning a 409 Conflict status [backend/tests/test_zep_report_barrier.py:26-65]().
- `test_active_rerun_does_not_return_a_stale_completed_report` prevents returning an old report if a simulation is being rerun and ingestion is still active [backend/tests/test_zep_report_barrier.py:68-111]().
- `test_failed_ingestion_cannot_generate_a_report_after_restart` verifies that if Zep ingestion failed, report generation is blocked [backend/tests/test_zep_report_barrier.py:114-147]().
- `test_report_reader_lease_blocks_graph_start_and_delete` demonstrates that an active report generation process holds a "reader lease" on the graph, preventing its deletion or the start of new simulations that would modify it [backend/tests/test_zep_report_barrier.py:150-224]().

Sources:
- [backend/tests/test_zep_report_barrier.py:26-65]()
- [backend/tests/test_zep_report_barrier.py:68-111]()
- [backend/tests/test_zep_report_barrier.py:114-147]()
- [backend/tests/test_zep_report_barrier.py:150-224]()

### Simulation Stop and Ingestion Finalization

Stopping a simulation involves ensuring all data is ingested into Zep.
- `test_manual_stop_surfaces_graph_ingestion_failure` confirms that if `ZepGraphMemoryManager.stop_updater` fails during a manual stop, the simulation's `runner_status` is set to `FAILED` and the error is recorded [backend/tests/test_zep_simulation_barrier.py:18-56]().
- `test_platform_completion_does_not_publish_terminal_success_before_barrier` ensures that a simulation platform (e.g., Twitter) completing its actions does not immediately mark the overall simulation as `COMPLETED` if Zep ingestion is still ongoing [backend/tests/test_zep_simulation_barrier.py:59-80]().
- `test_manual_stop_timeout_leaves_monitor_owned_state_stopping` verifies that if the monitor thread for a simulation does not terminate within a timeout during a manual stop, the simulation remains in a `STOPPING` state [backend/tests/test_zep_simulation_barrier.py:83-116]().
- `test_failed_ingestion_finalization_can_be_retried` allows for retrying a failed Zep ingestion finalization, transitioning the simulation from `FAILED` to `STOPPED` upon success [backend/tests/test_zep_simulation_barrier.py:119-154]().
- `test_stop_api_keeps_pending_finalization_out_of_failed_state` ensures that if `SimulationRunner.stop_simulation` indicates `SimulationStopPending`, the API returns a 202 Accepted status and keeps the simulation in `STOPPING` without marking it as `FAILED` [backend/tests/test_zep_simulation_barrier.py:157-190]().

Sources:
- [backend/tests/test_zep_simulation_barrier.py:18-56]()
- [backend/tests/test_zep_simulation_barrier.py:59-80]()
- [backend/tests/test_zep_simulation_barrier.py:83-116]()
- [backend/tests/test_zep_simulation_barrier.py:119-154]()
- [backend/tests/test_zep_simulation_barrier.py:157-190]()

### Simulation Start Input Validation

- `test_simulation_start_rejects_string_booleans` validates that the simulation start API correctly rejects string representations of booleans (e.g., "false") for boolean fields, expecting actual JSON booleans [backend/tests/test_zep_simulation_barrier.py:193-207]().

Sources:
- [backend/tests/test_zep_simulation_barrier.py:193-207]()

## Profile Normalization

The `backend/scripts/test_profile_format.py` script is used to validate the format of generated agent profiles, ensuring they conform to the expected structure for platforms like Twitter and Reddit. This is crucial for the `OasisProfileGenerator` to produce usable outputs for the simulation engine.

The script defines `test_profile_formats` to create sample `OasisAgentProfile` instances and then uses `OasisProfileGenerator._save_twitter_csv` and `OasisProfileGenerator._save_reddit_json` to save them to temporary files. It then reads these files back and asserts that the data matches the expected CSV and JSON formats, respectively, including the presence of required fields [backend/scripts/test_profile_format.py:20-124](). The `show_expected_formats` function provides a clear reference of the expected output structures [backend/scripts/test_profile_format.py:130-160]().

Sources:
- [backend/scripts/test_profile_format.py:20-124]()
- [backend/scripts/test_profile_format.py:130-160]()

## Prepare-Failure States

The `backend/tests/test_simulation_prepare_failure.py` file specifically tests how the system handles failures during the simulation preparation phase, particularly when no usable entities are found.

- `test_realtime_endpoints_expose_terminal_failure` verifies that if a simulation fails during preparation (e.g., due to "no usable entities"), the `/api/simulation/{simulation_id}/config/realtime` and `/api/simulation/{simulation_id}/profiles/realtime` endpoints correctly report the `failed` status and the associated error [backend/tests/test_simulation_prepare_failure.py:34-60]().
- `test_zero_entities_persists_failed_state_and_raises` simulates a scenario where `ZepEntityReader.filter_defined_entities` returns no entities. It asserts that `SimulationManager.prepare_simulation` raises a `ValueError` and that the simulation's state is correctly persisted as `failed` with an appropriate error message [backend/tests/test_simulation_prepare_failure.py:63-102]().

Sources:
- [backend/tests/test_simulation_prepare_failure.py:34-60]()
- [backend/tests/test_simulation_prepare_failure.py:63-102]()

## `validate_zep_cloud_integration.py` Script

The `backend/scripts/validate_zep_cloud_integration.py` script is a standalone tool for manually validating the MiroFish backend's integration with Zep Cloud. It performs a comprehensive test by ingesting a set of baseline and temporal update episodes, then querying the graph to ensure entities, relationships, and attributes are correctly extracted and updated.

### Purpose and Execution

This script is designed for manual execution and is explicitly excluded from automated test suites. It requires the `ZEP_API_KEY` environment variable and offers an option to retain the created Zep graph for inspection (`--keep-graph`). If the activity updater cannot be confirmed drained after a failure, the graph is retained to prevent data loss or race conditions [backend/scripts/validate_zep_cloud_integration.py:1-9]().

The `test_validation_script_preserves_the_process_key_across_app_config_import` test in `backend/tests/test_zep_cloud_validation_script.py` ensures that the script correctly captures and preserves the `ZEP_API_KEY` from the process environment, preventing it from being overwritten by `.env` files during module imports [backend/tests/test_zep_cloud_validation_script.py:9-46]().

Sources:
- [backend/scripts/validate_zep_cloud_integration.py:1-9]()
- [backend/tests/test_zep_cloud_validation_script.py:9-46]()

### Data Ingestion Flow

The script defines `BASELINE_EPISODES` and `TEMPORAL_UPDATES` as `SourceEpisode` dataclasses, containing text and metadata to be ingested into Zep [backend/scripts/validate_zep_cloud_integration.py:49-150](). It also defines a detailed `ONTOLOGY` schema with entity types, attributes, edge types, and source/target constraints [backend/scripts/validate_zep_cloud_integration.py:153-201]().

The ingestion process involves:
1. **Graph Creation**: A new Zep graph is created.
2. **Ontology Ingestion**: The predefined `ONTOLOGY` is ingested into the Zep graph.
3. **Episode Batching**: `BASELINE_EPISODES` are batched and submitted to Zep using `GraphBuilderService.ingest_documents_batch` [backend/scripts/validate_zep_cloud_integration.py:30-31]().
4. **Temporal Updates**: `TEMPORAL_UPDATES` are ingested, including a JSON-formatted episode, to test attribute updates and temporal reasoning.
5. **Activity Updater**: `ZepGraphMemoryUpdater` is used to process agent activities and ensure they are reflected in the graph [backend/scripts/validate_zep_cloud_integration.py:32]().

### Validation Steps

After ingestion, the script performs several validation checks:
- **Node and Edge Count**: Verifies the total number of nodes and edges in the graph.
- **Entity Type Validation**: Checks for the presence of expected entity types (e.g., "Person", "Company", "Product").
- **Attribute Validation**: Asserts that specific attributes on entities are correctly extracted and updated over time. For example, it checks the `current_role` of "周岚" and "陈屿", the `lifecycle_stage` of "智巡平台", and the `site_status` of "星港市" and "海城市".
- **Relationship Validation**: Confirms that expected edges exist and their attributes are correct (e.g., "HOLDS_ROLE_AT", "DEVELOPS", "HEADQUARTERED_IN", "PARTNERS_WITH").
- **Temporal Reasoning**: Validates that attributes change correctly based on the temporal order of episodes. For instance, "周岚" `current_role` changes from "CEO" to "首席战略顾问" and "陈屿" becomes "CEO".
- **JSON Episode Handling**: Ensures that JSON-formatted episodes are correctly parsed and their data is reflected in entity attributes.

### Cleanup Logic

The script includes robust cleanup logic to delete the created Zep graph unless explicitly told to keep it. The `_cleanup_graph` function handles various scenarios, including cases where the `ZepGraphMemoryUpdater` might not have drained properly, in which case the graph is retained to allow for manual inspection and prevent data loss [backend/scripts/validate_zep_cloud_integration.py:659-699]().

The `test_validation_cleanup_retains_graph_when_updater_cannot_drain` and `test_validation_cleanup_deletes_graph_after_confirmed_drain` tests in `backend/tests/test_zep_cloud_validation_script.py` specifically validate this cleanup behavior [backend/tests/test_zep_cloud_validation_script.py:48-105]().

Sources:
- [backend/scripts/validate_zep_cloud_integration.py:1-9]()
- [backend/scripts/validate_zep_cloud_integration.py:49-150]()
- [backend/scripts/validate_zep_cloud_integration.py:153-201]()
- [backend/scripts/validate_zep_cloud_integration.py:30-31]()
- [backend/scripts/validate_zep_cloud_integration.py:32]()
- [backend/scripts/validate_zep_cloud_integration.py:659-699]()
- [backend/tests/test_zep_cloud_validation_script.py:48-105]()

### Diagram: Zep Cloud Integration Validation Flow

```mermaid
graph TD
    subgraph "MiroFish Backend"
        A[validate_zep_cloud_integration.py] --> B{Zep API Key Check}
        B -- Valid --> C[GraphBuilderService]
        C -- Ingest Ontology --> D[Zep Cloud]
        C -- Ingest BASELINE_EPISODES --> D
        C -- Ingest TEMPORAL_UPDATES --> D
        E[ZepGraphMemoryUpdater] -- Process Activities --> D
        F[ZepEntityReader] -- Read Nodes/Edges --> D
        G[Validation Checks] -- Query Zep --> D
        G -- Assert Entity/Attribute/Edge Correctness --> H{Validation Result}
        H -- Success --> I[Cleanup Graph]
        H -- Failure --> J[Retain Graph (if updater not drained)]
        I -- Delete Graph --> D
    end

    subgraph "Zep Cloud"
        D[Zep Graph Database]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#fcf,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Title: Zep Cloud Integration Validation Flow
Sources:
- [backend/scripts/validate_zep_cloud_integration.py]()
- [backend/app/services/graph_builder.py]()
- [backend/app/services/zep_graph_memory_updater.py]()
- [backend/app/services/zep_entity_reader.py]()

### Diagram: Zep Graph Lifecycle Management

```mermaid
graph TD
    subgraph "MiroFish Backend"
        A[ProjectManager] -- "get_project(proj_id)" --> B{Project State}
        B -- "status = GRAPH_COMPLETED" --> C[graph_api.reset_project()]
        C -- "Check active simulations" --> D{ZepGraphMemoryManager.get_simulation_ids_for_graph(graph_id)}
        D -- "No active simulations" --> E[GraphBuilderService.delete_graph(graph_id)]
        E -- "Cloud Delete Success" --> F[ProjectManager.save_project(graph_id=None)]
        F -- "Project Status: ONTOLOGY_GENERATED" --> B
        D -- "Active simulations found" --> G{Return 409 Conflict}
        C -- "Build Graph Request" --> H[graph_api.build_graph()]
        H -- "Project Status = GRAPH_BUILDING & Task Active" --> I{Reuse Existing Task}
        H -- "Project Status = GRAPH_BUILDING & Task Stale" --> J{Recoverable Failure / Resume Batch}
        J -- "Resume Batch" --> K[GraphBuilderService.get_batch_summary(batch_id)]
        K -- "Batch Processing" --> L[Monitor Batch Status]
        L -- "Batch Completed" --> B
        J -- "Mark Project FAILED" --> B
    end

    subgraph "Zep Cloud"
        M[Zep Graph Database]
    end

    E --> M
    K --> M

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#fcf,stroke:#333,stroke-width:2px
```
Title: Zep Graph Lifecycle Management
Sources:
- [backend/tests/test_zep_graph_lifecycle.py]()
- [backend/app/api/graph.py]()
- [backend/app/models/project.py]()
- [backend/app/services/graph_builder.py]()
- [backend/app/services/zep_graph_memory_updater.py]()

---

# Page: Data & File Formats

# Data & File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/simulation.py](backend/app/api/simulation.py)
- [backend/app/services/simulation_manager.py](backend/app/services/simulation_manager.py)
- [backend/tests/test_platform_profiles.py](backend/tests/test_platform_profiles.py)

</details>



MiroFish relies on a structured set of persistent data artifacts to bridge the gap between Knowledge Graph construction, multi-agent social simulation, and automated report generation. These artifacts range from high-level configuration JSONs and state tracking files to append-only action logs and relational databases used for agent memory and trace analysis.

All simulation-related data is stored under the `backend/uploads/simulations/{simulation_id}/` directory [backend/app/services/simulation_manager.py:140-143]().

### Data Artifact Relationship
The following diagram illustrates how different file formats flow through the system's major services.

**Data Flow & Code Entity Mapping**
```mermaid
graph TD
    subgraph "Preparation Phase"
        Zep["Zep Cloud / Graph"] -- "ZepEntityReader.filter_defined_entities" --> EP["Entities (In-Memory)"]
        EP -- "OasisProfileGenerator._save_twitter_csv" --> TP["twitter_profiles.csv"]
        EP -- "OasisProfileGenerator._save_reddit_json" --> RP["reddit_profiles.json"]
        EP -- "SimulationConfigGenerator.generate_config" --> SC["simulation_config.json"]
    end

    subgraph "Execution Phase"
        SC -- "SimulationRunner.run_simulation" --> SR_Proc["Simulation Subprocesses"]
        TP --> SR_Proc
        RP --> SR_Proc
        SR_Proc -- "SimulationIPCClient" --> AL["actions.jsonl"]
        SR_Proc -- "SimulationRunner._save_run_state" --> RS["run_state.json"]
    end

    subgraph "Analysis Phase"
        AL -- "ZepGraphMemoryManager.ingest_actions" --> Zep
        AL -- "ReportAgent.run_report_generation" --> RL["agent_log.jsonl"]
        Zep -- "ZepToolsService" --> RA["Report Generation"]
        RA -- "ReportManager" --> RF["Report Markdown Files"]
    end

    "SimulationManager" -- "Manages" --> Preparation
    "SimulationRunner" -- "Manages" --> Execution
    "ReportAgent" -- "Manages" --> Analysis
```
Sources: [backend/app/services/simulation_manager.py:128-137](), [backend/app/api/simulation.py:16-20](), [backend/app/services/report_agent.py:1-10](), [backend/app/services/oasis_profile_generator.py:10-12](), [backend/app/services/simulation_config_generator.py:1-4](), [backend/app/services/zep_entity_reader.py:1-4](), [backend/app/services/simulation_runner.py:204-219]()

---

## Simulation State Files
The lifecycle of a simulation is tracked via two primary state files. `state.json` acts as the persistent record for the `SimulationManager`, tracking the transition from entity extraction to configuration readiness. Once a simulation begins, `run_state.json` (managed by `SimulationRunner`) provides real-time telemetry, including round progress, active platform status, and process PIDs.

| File | Primary Manager | Key Fields |
| :--- | :--- | :--- |
| `state.json` | `SimulationManager` | `status`, `entities_count`, `config_generated`, `error` [backend/app/services/simulation_manager.py:80-101]() |
| `run_state.json` | `SimulationRunner` | `runner_status`, `current_round`, `twitter_running`, `process_pid` [backend/app/services/simulation_runner.py:171-194]() |

For details, see [Simulation State Files](#4.1).

Sources: [backend/app/services/simulation_manager.py:44-77](), [backend/app/services/simulation_runner.py:110-133]()

---

## Agent Profiles & Simulation Config
Before the OASIS engine can execute, MiroFish must translate Knowledge Graph entities into platform-specific agent personas. This involves generating two distinct profile formats and a unified simulation configuration.

*   **Profiles**: `twitter_profiles.csv` follows a flat structure for Twitter-style agents, while `reddit_profiles.json` supports the nested structures required for Reddit simulation [backend/tests/test_platform_profiles.py:23-38](). The `OasisProfileGenerator` maps extracted graph entities to `OasisAgentProfile` objects, which normalize fields like `bio`, `persona`, and `mbti` before serialization [backend/app/services/oasis_profile_generator.py:111-122]().
*   **Config**: `simulation_config.json` defines the temporal parameters based on Chinese activity patterns (e.g., `peak_hours` [backend/app/services/simulation_config_generator.py:38]()) and event triggers (initial posts, scheduled events) that govern agent behavior [backend/app/services/simulation_config_generator.py:115-128]().

For details, see [Agent Profiles & Simulation Config](#4.2).

Sources: [backend/app/services/simulation_manager.py:208-214](), [backend/app/services/simulation_config_generator.py:19-20](), [backend/app/services/oasis_profile_generator.py:111-122](), [backend/tests/test_platform_profiles.py:23-38]()

---

## Action Logs, Databases & Report Files
The output of a simulation consists of raw execution logs and structured analytical reports.

*   **Action Logs**: `actions.jsonl` is an append-only log where every `AgentAction` (posts, likes, replies) is recorded in real-time [backend/app/services/simulation_runner.py:57-68]().
*   **Trace Databases**: SQLite databases (`twitter_trace.db`, `reddit_trace.db`) are maintained by the underlying OASIS scripts for historical query support.
*   **Report Artifacts**: The `ReportAgent` produces a `reports/{report_id}/` directory containing `meta.json`, the generated `full_report.md`, and a detailed `agent_log.jsonl` [backend/app/services/report_agent.py:52-54](). This log records the ReACT reasoning steps (`react_thought` [backend/app/services/report_agent.py:153-165]()) and tool calls like `InsightForge` (deep insights) and `PanoramaSearch` (breadth search) [backend/app/services/zep_tools.py:5-9]().

**Report Generation Data Structure**
```mermaid
classDiagram
    class ReportLogger {
        +String report_id
        +String log_file_path
        +log(action, stage, details)
    }
    class InsightForgeResult {
        +String query
        +List sub_queries
        +List semantic_facts
        +List entity_insights
    }
    class PanoramaResult {
        +String query
        +List all_nodes
        +List all_edges
    }
    ReportLogger ..> InsightForgeResult : "Logs Tool Call Results"
    ReportLogger ..> PanoramaResult : "Logs Breadth Search"
```
Sources: [backend/app/services/report_agent.py:36-55](), [backend/app/services/zep_tools.py:144-174](), [backend/app/services/zep_tools.py:220-233]()

For details, see [Action Logs, Databases & Report Files](#4.3).

---

## Child Pages
*   **[Simulation State Files](#4.1)**: State machine transitions (CREATED → RUNNING → COMPLETED) and file schemas for `SimulationState`.
*   **[Agent Profiles & Simulation Config](#4.2)**: Field definitions for CSV/JSON profiles and the LLM-generated `SimulationParameters`.
*   **[Action Logs, Databases & Report Files](#4.3)**: Log formats, SQLite trace schemas, and the structure of the generated report bundles including `agent_log.jsonl`.

---

# Page: Simulation State Files

# Simulation State Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/simulation.py](backend/app/api/simulation.py)
- [backend/app/services/simulation_manager.py](backend/app/services/simulation_manager.py)
- [backend/app/services/simulation_runner.py](backend/app/services/simulation_runner.py)
- [backend/tests/test_platform_profiles.py](backend/tests/test_platform_profiles.py)

</details>



This page details the structure and lifecycle of the primary persistence files used to manage the simulation engine: `state.json` and `run_state.json`. These files serve as the ground truth for the simulation's progress, coordinating between the high-level `SimulationManager` and the low-level execution scripts.

### Overview of State Persistence

MiroFish uses a file-based state management system located in the simulation data directory: `backend/uploads/simulations/{simulation_id}/` [backend/app/services/simulation_manager.py:140-143]().

1.  **`state.json`**: Managed by `SimulationManager`. It tracks the high-level preparation lifecycle, including entity extraction counts, profile generation flags, and configuration reasoning [backend/app/services/simulation_manager.py:158-168]().
2.  **`run_state.json`**: Managed by the simulation execution engine and monitored by `SimulationRunner`. It tracks real-time execution metrics like current rounds for Twitter and Reddit, active platform flags, and process PIDs [backend/app/services/simulation_runner.py:110-153]().

---

### 1. Simulation Lifecycle State Machine

The simulation transitions through a series of defined states, represented by the `SimulationStatus` enum [backend/app/services/simulation_manager.py:25-35]() and the `RunnerStatus` enum [backend/app/services/simulation_runner.py:40-49]().

#### State Transitions Diagram

The following diagram illustrates the transitions between states and the associated backend components responsible for the transitions.

"Simulation State Machine"
```mermaid
stateDiagram-v2
    [*] --> "CREATED": "SimulationManager.create_simulation()"
    
    "CREATED" --> "PREPARING": "SimulationManager.prepare_simulation()"
    note right of "PREPARING"
        "ZepEntityReader.filter_defined_entities()"
        "OasisProfileGenerator.generate_profiles()"
        "SimulationConfigGenerator.generate_config()"
    end note

    "PREPARING" --> "READY": "Preparation Complete"
    "PREPARING" --> "FAILED": "Error (e.g., Zero Entities Found)"

    "READY" --> "RUNNING": "SimulationRunner.start_simulation()"
    
    "RUNNING" --> "PAUSED": "SimulationRunner.pause_simulation()"
    "PAUSED" --> "RUNNING": "SimulationRunner.resume_simulation()"
    
    "RUNNING" --> "COMPLETED": "Detection of simulation_end events"
    "RUNNING" --> "STOPPED": "SimulationRunner.stop_simulation()"
    "RUNNING" --> "FAILED": "Process Crash or Timeout"

    "COMPLETED" --> [*]
    "FAILED" --> [*]
    "STOPPED" --> [*]
```
Sources: [backend/app/services/simulation_manager.py:25-35](), [backend/app/services/simulation_manager.py:208-214](), [backend/app/services/simulation_runner.py:40-49](), [backend/tests/test_simulation_prepare_failure.py:88-102]()

---

### 2. The `state.json` File

The `state.json` file is the primary record for a simulation's metadata and preparation status. It is defined by the `SimulationState` dataclass [backend/app/services/simulation_manager.py:45-78]().

#### Field Definitions

| Field | Type | Description |
| :--- | :--- | :--- |
| `simulation_id` | `string` | Unique identifier for the simulation instance. |
| `project_id` | `string` | The ID of the project this simulation belongs to [backend/app/services/simulation_manager.py:47](). |
| `graph_id` | `string` | The ID of the Zep graph used for this simulation [backend/app/services/simulation_manager.py:48](). |
| `status` | `string` | Current state from `SimulationStatus` enum [backend/app/services/simulation_manager.py:56](). |
| `enable_twitter` | `boolean` | Whether Twitter simulation is enabled [backend/app/services/simulation_manager.py:52](). |
| `enable_reddit` | `boolean` | Whether Reddit simulation is enabled [backend/app/services/simulation_manager.py:53](). |
| `entities_count` | `int` | Number of entities retrieved from Zep Cloud [backend/app/services/simulation_manager.py:59](). |
| `profiles_count` | `int` | Number of profiles generated [backend/app/services/simulation_manager.py:60](). |
| `entity_types` | `List[str]` | List of entity types identified in the graph [backend/app/services/simulation_manager.py:61](). |
| `profiles_generated` | `boolean` | Flag indicating if agent profiles have been generated [backend/app/services/simulation_manager.py:64](). |
| `config_generated` | `boolean` | Flag indicating if `simulation_config.json` is ready [backend/app/services/simulation_manager.py:65](). |
| `config_reasoning` | `string` | LLM's explanation for the generated parameters [backend/app/services/simulation_manager.py:66](). |
| `current_round` | `int` | The current simulation round (managed by `SimulationManager` for overall progress) [backend/app/services/simulation_manager.py:69](). |
| `twitter_status` | `string` | Execution status specifically for Twitter (e.g., "not_started", "running", "completed") [backend/app/services/simulation_manager.py:70](). |
| `reddit_status` | `string` | Execution status specifically for Reddit (e.g., "not_started", "running", "completed") [backend/app/services/simulation_manager.py:71](). |
| `created_at` | `string` | ISO formatted timestamp of creation [backend/app/services/simulation_manager.py:74](). |
| `updated_at` | `string` | ISO formatted timestamp of last update [backend/app/services/simulation_manager.py:75](). |
| `error` | `Optional[str]` | Stores any error message if the simulation failed [backend/app/services/simulation_manager.py:78]().

#### Implementation Details
*   **Storage**: Files are saved using `SimulationManager._save_simulation_state()` which serializes the `SimulationState` to the simulation's directory [backend/app/services/simulation_manager.py:158-168]().
*   **Loading**: The manager maintains an in-memory cache `self._simulations` but uses `_load_simulation_state()` to hydrate from disk if missing [backend/app/services/simulation_manager.py:170-206]().

Sources: [backend/app/services/simulation_manager.py:45-125](), [backend/app/services/simulation_manager.py:158-168]()

---

### 3. The `run_state.json` File

While `state.json` focuses on the "What", `run_state.json` focuses on the "How" during the active execution phase. This file is updated frequently to provide progress data to the UI. It is represented by the `SimulationRunState` class [backend/app/services/simulation_runner.py:110-153]().

#### Field Definitions

| Field | Type | Description |
| :--- | :--- | :--- |
| `simulation_id` | `string` | Unique identifier for the simulation instance. |
| `runner_status` | `string` | Current state from `RunnerStatus` enum [backend/app/services/simulation_runner.py:113](). |
| `current_round` | `int` | The highest current round across all platforms [backend/app/services/simulation_runner.py:116](). |
| `total_rounds` | `int` | Total number of rounds configured for the simulation [backend/app/services/simulation_runner.py:117](). |
| `simulated_hours` | `int` | Total simulated hours based on `current_round` [backend/app/services/simulation_runner.py:118](). |
| `total_simulation_hours` | `int` | Total simulated hours configured for the simulation [backend/app/services/simulation_runner.py:119](). |
| `twitter_current_round` | `int` | Current round for the Twitter platform [backend/app/services/simulation_runner.py:122](). |
| `reddit_current_round` | `int` | Current round for the Reddit platform [backend/app/services/simulation_runner.py:123](). |
| `twitter_simulated_hours` | `int` | Simulated hours for the Twitter platform [backend/app/services/simulation_runner.py:124](). |
| `reddit_simulated_hours` | `int` | Simulated hours for the Reddit platform [backend/app/services/simulation_runner.py:125](). |
| `twitter_running` | `boolean` | Indicates if the Twitter simulation is actively running [backend/app/services/simulation_runner.py:128](). |
| `reddit_running` | `boolean` | Indicates if the Reddit simulation is actively running [backend/app/services/simulation_runner.py:129](). |
| `twitter_actions_count` | `int` | Total actions performed on Twitter [backend/app/services/simulation_runner.py:130](). |
| `reddit_actions_count` | `int` | Total actions performed on Reddit [backend/app/services/simulation_runner.py:131](). |
| `twitter_completed` | `boolean` | True if Twitter simulation has completed [backend/app/services/simulation_runner.py:134](). |
| `reddit_completed` | `boolean` | True if Reddit simulation has completed [backend/app/services/simulation_runner.py:135](). |
| `rounds` | `List[RoundSummary]` | A list of `RoundSummary` objects, detailing actions per round [backend/app/services/simulation_runner.py:138](). |
| `recent_actions` | `List[AgentAction]` | A list of the most recent agent actions (capped at `max_recent_actions`) [backend/app/services/simulation_runner.py:141](). |
| `max_recent_actions` | `int` | Maximum number of recent actions to store (default 50) [backend/app/services/simulation_runner.py:142](). |
| `started_at` | `Optional[str]` | ISO formatted timestamp when the simulation started [backend/app/services/simulation_runner.py:145](). |
| `updated_at` | `string` | ISO formatted timestamp of the last update to this state [backend/app/services/simulation_runner.py:146](). |
| `completed_at` | `Optional[str]` | ISO formatted timestamp when the simulation completed [backend/app/services/simulation_runner.py:147](). |
| `error` | `Optional[str]` | Stores any error message if the simulation failed [backend/app/services/simulation_runner.py:150](). |
| `process_pid` | `Optional[int]` | The process ID of the running simulation script [backend/app/services/simulation_runner.py:153]().

#### Data Flow: Preparation to Execution

This diagram shows how data moves from the Zep knowledge graph into the state files and finally into the execution engine.

"Data Flow to State Persistence"
```mermaid
graph TD
    subgraph "Zep Cloud"
        ZEP_EntityReader["ZepEntityReader"]
    end

    subgraph "SimulationManager_Service"
        SM_SimulationManager["SimulationManager"]
        OPG_OasisProfileGenerator["OasisProfileGenerator"]
        SCG_SimulationConfigGenerator["SimulationConfigGenerator"]
    end

    subgraph "Storage_Layer"
        FILE_state_json["state.json"]
        FILE_simulation_config_json["simulation_config.json"]
        FILE_twitter_profiles_csv["twitter_profiles.csv"]
        FILE_reddit_profiles_json["reddit_profiles.json"]
        FILE_run_state_json["run_state.json"]
    end

    subgraph "SimulationRunner_Service"
        SR_SimulationRunner["SimulationRunner"]
        IPC_SimulationIPCClient["SimulationIPCClient"]
    end

    ZEP_EntityReader -->|Entities| SM_SimulationManager
    SM_SimulationManager --> OPG_OasisProfileGenerator
    OPG_OasisProfileGenerator -->|Profiles| FILE_twitter_profiles_csv
    OPG_OasisProfileGenerator -->|Profiles| FILE_reddit_profiles_json
    SM_SimulationManager --> SCG_SimulationConfigGenerator
    SCG_SimulationConfigGenerator -->|Config| FILE_simulation_config_json
    SM_SimulationManager -->|Metadata| FILE_state_json
    
    SR_SimulationRunner -->|Spawns Subprocess| FILE_run_state_json
    IPC_SimulationIPCClient -->|CommandType_GET_STATUS| FILE_run_state_json
    FILE_run_state_json -.->|Status Polling| SR_SimulationRunner
```
Sources: [backend/app/services/simulation_manager.py:128-137](), [backend/app/services/simulation_runner.py:204-213](), [backend/app/services/simulation_ipc.py:29]()

---

### 4. Lifecycle Methods and File Updates

The `SimulationManager` and `SimulationRunner` coordinate the writing of these files through specific lifecycle methods:

#### `create_simulation`
Initializes the directory and writes the first `state.json` with `SimulationStatus.CREATED` [backend/app/api/simulation.py:224-228](). The `SimulationManager.create_simulation` method handles the initial state creation and persistence [backend/app/services/simulation_manager.py:208-223]().

#### `prepare_simulation`
This workflow performs the following updates to `state.json`:
1.  Sets status to `SimulationStatus.PREPARING` [backend/app/services/simulation_manager.py:28]().
2.  Filters entities via `ZepEntityReader` [backend/app/services/simulation_manager.py:17]().
3.  Generates platform-specific profiles (Twitter CSV and Reddit JSON) [backend/app/services/simulation_manager.py:18]().
4.  Generates `SimulationParameters` via `SimulationConfigGenerator` [backend/app/services/simulation_manager.py:19]().
5.  Updates `entities_count`, `profiles_count`, and sets status to `SimulationStatus.READY` [backend/app/services/simulation_manager.py:29]().
If any step fails, the status is set to `SimulationStatus.FAILED` and an error message is recorded [backend/tests/test_simulation_prepare_failure.py:98-102]().

#### `SimulationRunner` Execution
When the simulation starts, the `SimulationRunner` manages the `SimulationRunState` [backend/app/services/simulation_runner.py:110-153]():
1.  **Process Tracking**: Stores the `process_pid` to allow for clean termination [backend/app/services/simulation_runner.py:153]().
2.  **Action Aggregation**: As agents act, the runner calls `add_action()`, which updates `recent_actions` (capped at 50) and increments `twitter_actions_count` or `reddit_actions_count` [backend/app/services/simulation_runner.py:155-167]().
3.  **Completion Detection**: It monitors for `twitter_completed` and `reddit_completed` flags, which are set when the underlying scripts emit a `simulation_end` event [backend/app/services/simulation_runner.py:133-135]().
4.  **Status Updates**: The `runner_status` field is updated to reflect the current execution phase (e.g., `RUNNING`, `STOPPING`, `COMPLETED`, `FAILED`) [backend/app/services/simulation_runner.py:113]().

Sources: [backend/app/services/simulation_manager.py:158-168](), [backend/app/services/simulation_runner.py:110-167](), [backend/app/services/simulation_runner.py:204-213](), [backend/app/api/simulation.py:224-228](), [backend/tests/test_simulation_prepare_failure.py:98-102]()

---

# Page: Agent Profiles & Simulation Config

# Agent Profiles & Simulation Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/services/__init__.py](backend/app/services/__init__.py)
- [backend/app/services/oasis_profile_generator.py](backend/app/services/oasis_profile_generator.py)
- [backend/app/services/simulation_config_generator.py](backend/app/services/simulation_config_generator.py)
- [backend/scripts/run_parallel_simulation.py](backend/scripts/run_parallel_simulation.py)
- [backend/scripts/run_reddit_simulation.py](backend/scripts/run_reddit_simulation.py)
- [backend/scripts/run_twitter_simulation.py](backend/scripts/run_twitter_simulation.py)
- [backend/tests/test_profile_field_normalization.py](backend/tests/test_profile_field_normalization.py)

</details>



This page documents the data structures and generation logic for agent personas and simulation parameters. These files bridge the gap between extracted knowledge graph entities and the execution-ready OASIS simulation environment.

## Overview of Configuration Flow

The simulation preparation phase transforms Zep entities into platform-specific profiles and a global simulation configuration. This process is managed by `SimulationManager` [backend/app/services/__init__.py:50-51](), which orchestrates the `OasisProfileGenerator` [backend/app/services/__init__.py:47-48]() and `SimulationConfigGenerator` [backend/app/services/__init__.py:52-57]().

### Data Flow Diagram
The following diagram illustrates how entity data from Zep is transformed into the configuration files consumed by the simulation scripts.

**Entity to Profile Transformation**
```mermaid
graph TD
    subgraph "Zep Cloud"
        A["ZepEntityReader"] -->|"EntityNode"| B["FilteredEntities"]
    end

    subgraph "Backend Services"
        B --> C["OasisProfileGenerator"]
        B --> D["SimulationConfigGenerator"]
        
        C -->|"Persona Generation"| E["LLM (OpenAI/DeepSeek)"]
        D -->|"Config Reasoning"| E
    end

    subgraph "Storage Layer (uploads/simulations/)"
        C --> F["twitter_profiles.csv"]
        C --> G["reddit_profiles.json"]
        D --> H["simulation_config.json"]
    end

    subgraph "OASIS Scripts"
        F --> I["run_parallel_simulation.py"]
        G --> J["run_parallel_simulation.py"]
        H --> I
        H --> J
    end
```
Sources: [backend/app/services/__init__.py:47-48](), [backend/app/services/__init__.py:50-51](), [backend/app/services/__init__.py:52-57](), [backend/app/services/oasis_profile_generator.py:123-179](), [backend/app/services/simulation_config_generator.py:201-212](), [backend/scripts/run_parallel_simulation.py:2-16]()

---

## Agent Profiles

MiroFish generates two distinct profile formats to satisfy the requirements of different social media platform simulations. The base data structure is the `OasisAgentProfile` dataclass [backend/app/services/oasis_profile_generator.py:80-110]().

### Twitter Profiles (`twitter_profiles.csv`)
Twitter agents are defined in a CSV format. The `OasisProfileGenerator` maps `OasisAgentProfile` fields to this flat structure via the `to_twitter_format` method [backend/app/services/oasis_profile_generator.py:151-179]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `user_id` | int | Unique numerical ID for the agent. |
| `username` | string | Handle used for mentions and identification (OASIS requirement) [backend/app/services/oasis_profile_generator.py:155-155](). |
| `name` | string | Display name of the agent. |
| `description` | string | Short public description (maps from `bio`) [backend/tests/test_profile_field_normalization.py:71-71](). |
| `persona` | string | Detailed internal prompt instructing the LLM on how to behave. |
| `friend_count` | int | Number of accounts the agent follows (default: 100) [backend/app/services/oasis_profile_generator.py:93-93](). |
| `follower_count`| int | Number of followers (default: 150) [backend/app/services/oasis_profile_generator.py:94-94](). |
| `statuses_count`| int | Total historical tweets (default: 500) [backend/app/services/oasis_profile_generator.py:95-95](). |
| `created_at` | string | Account creation date (YYYY-MM-DD). |

### Reddit Profiles (`reddit_profiles.json`)
Reddit agents are stored in a JSON array. While similar to Twitter, they include platform-specific metrics like "karma" and use specific keys like `username` [backend/app/services/oasis_profile_generator.py:123-149]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `user_id` | int | Unique numerical ID. |
| `username` | string | Reddit username (no underscore per OASIS requirements) [backend/app/services/oasis_profile_generator.py:127-127](). |
| `name` | string | The real name/display name [backend/app/services/oasis_profile_generator.py:128-128](). |
| `karma` | int | User reputation score (default: 1000) [backend/app/services/oasis_profile_generator.py:90-90](). |
| `interested_topics`| list | List of strings identifying subreddits/topics of interest [backend/app/services/oasis_profile_generator.py:103-103](). |

### Persona Normalization & Logic
The `OasisAgentProfile` uses a `__post_init__` hook to normalize structured LLM fields, ensuring that nested objects or lists returned by the LLM are coerced into clean strings or flat lists [backend/app/services/oasis_profile_generator.py:111-121](). This is handled by utility functions `_coerce_to_str` and `_coerce_to_str_list` [backend/app/services/oasis_profile_generator.py:34-76]().

1.  **Context Building**: The generator gathers properties and relationships from the Zep graph to form a rich background.
2.  **LLM Enrichment**: It generates detailed attributes including `age`, `gender`, `mbti`, and `profession` [backend/app/services/oasis_profile_generator.py:98-102]().

Sources: [backend/app/services/oasis_profile_generator.py:34-121](), [backend/app/services/oasis_profile_generator.py:151-179](), [backend/tests/test_profile_field_normalization.py:12-48]()

---

## Simulation Configuration (`simulation_config.json`)

The `simulation_config.json` file is the master control document for a simulation run. It is represented by the `SimulationParameters` dataclass [backend/app/services/simulation_config_generator.py:148-175]().

### Schema Components

#### 1. Time Configuration (`time_config`)
MiroFish uses a "China Timezone" model (`CHINA_TIMEZONE_CONFIG`) by default to simulate realistic activity cycles [backend/app/services/simulation_config_generator.py:29-49]().

*   **`total_simulation_hours`**: Duration of the virtual experiment (default: 72) [backend/app/services/simulation_config_generator.py:88-88]().
*   **`minutes_per_round`**: How many virtual minutes pass per simulation tick (default: 60) [backend/app/services/simulation_config_generator.py:91-91]().
*   **`activity_multipliers`**: Scaling factors for different times of day (e.g., `peak`: 1.5, `dead`: 0.05) [backend/app/services/simulation_config_generator.py:42-48]().

#### 2. Agent Activity Config (`agent_configs`)
Each agent receives a specific behavioral configuration via the `AgentActivityConfig` class [backend/app/services/simulation_config_generator.py:53-82]():
*   **`activity_level`**: Overall probability of taking action (0.0-1.0) [backend/app/services/simulation_config_generator.py:61-61]().
*   **`sentiment_bias`**: Float from -1.0 (negative) to 1.0 (positive) [backend/app/services/simulation_config_generator.py:74-75]().
*   **`stance`**: Attitude toward topics (e.g., `supportive`, `opposing`, `neutral`, `observer`) [backend/app/services/simulation_config_generator.py:78-78]().
*   **`response_delay_min/max`**: Simulated latency in minutes for responding to hot events [backend/app/services/simulation_config_generator.py:71-72]().

#### 3. Event Configuration (`event_config`)
Defines the "sparks" that influence the simulation [backend/app/services/simulation_config_generator.py:115-128]().
*   **`initial_posts`**: Content injected at Round 0 [backend/app/services/simulation_config_generator.py:118-118]().
*   **`scheduled_events`**: Content triggered at specific simulation timestamps [backend/app/services/simulation_config_generator.py:121-121]().
*   **`narrative_direction`**: The overall goal the simulation aims to explore [backend/app/services/simulation_config_generator.py:127-127]().

#### 4. Platform Config (`twitter_config` / `reddit_config`)
Controls platform-level mechanics [backend/app/services/simulation_config_generator.py:131-145]().
*   **`recency_weight`**: Importance of newness in the recommendation algorithm (default: 0.4) [backend/app/services/simulation_config_generator.py:136-136]().
*   **`echo_chamber_strength`**: The degree to which agents are exposed only to similar viewpoints (default: 0.5) [backend/app/services/simulation_config_generator.py:144-144]().

Sources: [backend/app/services/simulation_config_generator.py:29-145](), [backend/app/services/simulation_config_generator.py:177-194]()

---

## Implementation Details

### Class Relationships
The `SimulationParameters` dataclass serves as the container for all configuration data, providing a `to_dict()` method for JSON serialization [backend/app/services/simulation_config_generator.py:177-194]().

**Configuration Generation Architecture**
```mermaid
classDiagram
    class SimulationManager {
        +create_simulation()
        +prepare_simulation()
        -_save_simulation_state()
    }
    class OasisProfileGenerator {
        +generate_profile_from_entity()
        +to_twitter_format()
        +to_reddit_format()
    }
    class SimulationConfigGenerator {
        +generate_config()
        -_generate_time_config()
        -_generate_agent_batch()
    }
    class SimulationParameters {
        +TimeSimulationConfig time_config
        +List~AgentActivityConfig~ agent_configs
        +EventConfig event_config
        +to_json()
    }

    SimulationManager --> OasisProfileGenerator : uses
    SimulationManager --> SimulationConfigGenerator : uses
    SimulationConfigGenerator ..> SimulationParameters : produces
```
Sources: [backend/app/services/__init__.py:47-48](), [backend/app/services/__init__.py:50-51](), [backend/app/services/__init__.py:52-57](), [backend/app/services/simulation_config_generator.py:148-150]()

### Generation Strategy
The `SimulationConfigGenerator` employs a **multi-step generation strategy** to avoid LLM context limits [backend/app/services/simulation_config_generator.py:6-11]():
1.  **Step 1**: Generate Time and Event configurations (lightweight) [backend/app/services/simulation_config_generator.py:209-209]().
2.  **Step 2**: Generate Agent configurations in batches (defined by `AGENTS_PER_BATCH = 15`) [backend/app/services/simulation_config_generator.py:216-217]().
3.  **Step 3**: Generate Platform-specific weights [backend/app/services/simulation_config_generator.py:211-211]().

### Consumption by Simulation Scripts
The generated files are consumed by `run_parallel_simulation.py` [backend/scripts/run_parallel_simulation.py:13-16](). This script monkey-patches the built-in `open` function on Windows to ensure UTF-8 encoding when OASIS libraries read these profiles [backend/scripts/run_parallel_simulation.py:53-65](). It initializes environment graphs using `generate_twitter_agent_graph` and `generate_reddit_agent_graph` [backend/scripts/run_parallel_simulation.py:168-169](), passing the profiles and configuration to the OASIS engine.

The individual platform scripts, `run_twitter_simulation.py` and `run_reddit_simulation.py`, also consume these files. They use `generate_twitter_agent_graph` [backend/scripts/run_twitter_simulation.py:126-126]() and `generate_reddit_agent_graph` [backend/scripts/run_reddit_simulation.py:126-126]() respectively, and handle IPC commands via an `IPCHandler` [backend/scripts/run_twitter_simulation.py:146-156](), [backend/scripts/run_reddit_simulation.py:146-156]().

**Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Python Scripts"
        RPS["run_parallel_simulation.py"]
        RTS["run_twitter_simulation.py"]
        RRS["run_reddit_simulation.py"]
    end

    subgraph "Code Entities"
        RPS -->|"calls"| GTAG["generate_twitter_agent_graph"]
        RPS -->|"calls"| GRAG["generate_reddit_agent_graph"]
        RPS -->|"instantiates"| PIPC["ParallelIPCHandler"]

        RTS -->|"calls"| GTAG
        RTS -->|"instantiates"| IPC_T["IPCHandler (Twitter)"]

        RRS -->|"calls"| GRAG
        RRS -->|"instantiates"| IPC_R["IPCHandler (Reddit)"]
    end

    subgraph "Config Consumption"
        GTAG -->|"reads"| TPRO["twitter_profiles.csv"]
        GRAG -->|"reads"| RPRO["reddit_profiles.json"]
        PIPC -->|"reads"| SCON["simulation_config.json"]
        IPC_T -->|"reads"| SCON
        IPC_R -->|"reads"| SCON
    end
```

Sources: [backend/app/services/simulation_config_generator.py:208-212](), [backend/app/services/simulation_config_generator.py:216-217](), [backend/scripts/run_parallel_simulation.py:50-65](), [backend/scripts/run_parallel_simulation.py:168-169](), [backend/scripts/run_parallel_simulation.py:217-223](), [backend/scripts/run_twitter_simulation.py:126-126](), [backend/scripts/run_twitter_simulation.py:146-156](), [backend/scripts/run_reddit_simulation.py:126-126](), [backend/scripts/run_reddit_simulation.py:146-156]()

---

# Page: Action Logs, Databases & Report Files

# Action Logs, Databases & Report Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/report.py](backend/app/api/report.py)
- [backend/app/services/report_agent.py](backend/app/services/report_agent.py)
- [backend/app/services/zep_tools.py](backend/app/services/zep_tools.py)
- [backend/scripts/action_logger.py](backend/scripts/action_logger.py)
- [backend/tests/test_report_tool_result_sanitizer.py](backend/tests/test_report_tool_result_sanitizer.py)

</details>



This page details the persistence layer for simulation runtime data and the structured output of the Report Agent. It covers the append-only JSONL logs used for real-time action tracking, the SQLite databases maintained by the OASIS engine for platform state, and the comprehensive directory structure used to store generated reports and agent reasoning traces.

## Action Logs (actions.jsonl)

The simulation generates real-time logs for every agent interaction. These are stored as append-only `.jsonl` (JSON Lines) files, allowing the backend to stream updates to the frontend without re-reading the entire file.

### Implementation and Data Flow
The `PlatformActionLogger` class handles the writing of these logs. In a parallel simulation, two separate loggers are instantiated: one for Twitter and one for Reddit, each writing to their respective subdirectories within the simulation folder [backend/scripts/action_logger.py:22-37](). The `SimulationLogManager` acts as a unified coordinator for these platform-specific loggers and also maintains a `simulation.log` for high-level process events [backend/scripts/action_logger.py:119-167]().

The simulation scripts `run_parallel_simulation.py`, `run_twitter_simulation.py`, and `run_reddit_simulation.py` utilize these loggers to capture the lifecycle of the environment [backend/scripts/action_logger.py:169-174]().

### Log Entry Schemas
There are two primary types of entries in `actions.jsonl`: **Agent Actions** and **Lifecycle Events**.

#### 1. Agent Action Entry
Recorded whenever an agent performs a platform-specific task (e.g., tweeting, replying).

| Field | Type | Description |
| :--- | :--- | :--- |
| `round` | int | The current simulation hour/round [backend/scripts/action_logger.py:55](). |
| `timestamp` | string | ISO 8601 timestamp of the action [backend/scripts/action_logger.py:56](). |
| `agent_id` | int | Unique ID of the agent within the platform [backend/scripts/action_logger.py:57](). |
| `agent_name` | string | The persona name of the agent [backend/scripts/action_logger.py:58](). |
| `action_type` | string | The specific action (e.g., `post_tweet`, `create_comment`) [backend/scripts/action_logger.py:59](). |
| `action_args` | dict | Arguments passed to the action (e.g., tweet content) [backend/scripts/action_logger.py:60](). |
| `success` | bool | Whether the platform engine accepted the action [backend/scripts/action_logger.py:62](). |

#### 2. Lifecycle Event Entry
Used to mark the boundaries of simulation phases.

*   **round_start / round_end**: Tracks the progress of the simulation clock and the total actions per hour [backend/scripts/action_logger.py:68-90]().
*   **simulation_start / simulation_end**: Records global metadata like total agents and total rounds completed [backend/scripts/action_logger.py:92-116]().

Sources: [backend/scripts/action_logger.py:1-117](), [backend/scripts/action_logger.py:119-197]()

---

## Platform Databases (SQLite)

While `actions.jsonl` provides a human-readable audit trail, the underlying OASIS simulation engine maintains the ground truth of platform state (posts, users, followers, likes) in SQLite databases.

### Database Locations
During a simulation run, the following files are generated within the platform subdirectories:
*   `[SIM_DIR]/twitter/twitter.db`: Contains tables for `tweets`, `users`, and `interactions`.
*   `[SIM_DIR]/reddit/reddit.db`: Contains tables for `submissions`, `comments`, and `subreddits`.

### Traceability
These databases serve as the "trace" for the simulation. The simulation scripts import `sqlite3` to manage these connections and ensure data integrity during automated runs. When the `ReportAgent` or `ZepToolsService` needs to verify a specific interaction chain, these databases provide the authoritative state.

Sources: [backend/scripts/action_logger.py:6-12]()

---

## Report Directory Structure

When the `ReportAgent` generates a final analysis, it creates a structured directory under `backend/uploads/reports/[REPORT_ID]/` [backend/app/services/report_agent.py:52-54](). This structure supports incremental generation, streaming, and deep debugging of the agent's ReACT reasoning process.

### File Manifest

| File | Role | Description |
| :--- | :--- | :--- |
| `meta.json` | Metadata | Stores `simulation_id`, `graph_id`, and `created_at`. |
| `outline.json` | Structure | The LLM-generated table of contents (sections and descriptions). |
| `section_XX.md` | Content | Individual Markdown files for each report chapter. |
| `full_report.md` | Aggregate | The final concatenated report. |
| `agent_log.jsonl` | Trace | **Crucial:** The step-by-step ReACT log of the Report Agent [backend/app/services/report_agent.py:40-42](). |
| `console_log.txt` | Debug | Standard output captured during the generation process. |

### The Agent Log (`agent_log.jsonl`)
The `ReportLogger` class records the internal "thoughts" and "tool calls" of the Report Agent [backend/app/services/report_agent.py:36-55](). This file is written in JSONL format to allow real-time polling by the frontend [backend/app/services/report_agent.py:97-98]().

**Key Logged Actions:**
1.  **`report_start`**: Initialization of the report task with requirements [backend/app/services/report_agent.py:100-111]().
2.  **`planning_complete`**: Records the final `outline_dict` generated by the agent [backend/app/services/report_agent.py:132-141]().
3.  **`react_thought`**: The internal monologue of the LLM as it decides which tool to use [backend/app/services/report_agent.py:153-165]().
4.  **`tool_call`**: Details of the call to `InsightForge`, `PanoramaSearch`, or `QuickSearch` [backend/app/services/report_agent.py:167-187]().
5.  **`tool_result`**: The raw data returned from the `ZepToolsService`. Note that `ReportAgent` includes a `_strip_fake_tool_results` method to sanitize LLM hallucinations of tool outputs [backend/app/services/report_agent.py:212-220](), [backend/tests/test_report_tool_result_sanitizer.py:21-22]().
6.  **`llm_response`**: The final synthesized text for a section [backend/app/services/report_agent.py:222-234]().

Sources: [backend/app/services/report_agent.py:36-111](), [backend/app/services/report_agent.py:132-234](), [backend/app/services/zep_tools.py:1-9](), [backend/tests/test_report_tool_result_sanitizer.py:1-28]()

---

## Data Flow Diagrams

### Simulation Logging Flow
This diagram bridges the `SimulationRunner` logic to the physical `actions.jsonl` files.

```mermaid
graph TD
    subgraph "Simulation Execution Space"
        A["SimulationRunner"] -- "instantiates" --> B["SimulationLogManager"]
        B -- "creates" --> C["PlatformActionLogger (Twitter)"]
        B -- "creates" --> D["PlatformActionLogger (Reddit)"]
    end

    subgraph "Code Entity Space"
        C -- "log_action()" --> E["backend/scripts/action_logger.py"]
        D -- "log_action()" --> E
        E -- "append" --> F["actions.jsonl"]
    end

    subgraph "Storage Space"
        F -- "stored in" --> G["sim_xxx/twitter/"]
        F -- "stored in" --> H["sim_xxx/reddit/"]
    end
```
Sources: [backend/scripts/action_logger.py:22-52](), [backend/scripts/action_logger.py:119-139]()

### Report Generation Persistence
This diagram associates the `ReportAgent` ReACT loop with the generated file artifacts.

```mermaid
graph LR
    subgraph "Natural Language Reasoning"
        RA["ReportAgent"] -- "Thought/Action Loop" --> RL["ReportLogger"]
    end

    subgraph "Code Entity Space"
        RL -- "log_section_start()" --> S["section_XX.md"]
        RL -- "log_react_thought()" --> AL["agent_log.jsonl"]
        RL -- "log_tool_call()" --> AL
        RL -- "log_tool_result()" --> AL
        RA -- "generate_outline()" --> O["outline.json"]
    end

    subgraph "File System"
        O --> DIR["backend/uploads/reports/[report_id]/"]
        S --> DIR
        AL --> DIR
    end
```
Sources: [backend/app/services/report_agent.py:36-55](), [backend/app/services/report_agent.py:143-151](), [backend/app/services/report_agent.py:167-175](), [backend/app/services/report_agent.py:189-198]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [backend/app/api/report.py](backend/app/api/report.py)
- [backend/app/services/graph_builder.py](backend/app/services/graph_builder.py)
- [backend/app/services/ontology_generator.py](backend/app/services/ontology_generator.py)
- [backend/app/services/report_agent.py](backend/app/services/report_agent.py)
- [backend/app/services/zep_tools.py](backend/app/services/zep_tools.py)
- [backend/app/utils/ontology.py](backend/app/utils/ontology.py)
- [backend/tests/test_ontology_attributes.py](backend/tests/test_ontology_attributes.py)
- [backend/tests/test_report_tool_result_sanitizer.py](backend/tests/test_report_tool_result_sanitizer.py)
- [backend/tests/test_simulation_prepare_failure.py](backend/tests/test_simulation_prepare_failure.py)
- [locales/en.json](locales/en.json)
- [locales/zh.json](locales/zh.json)
- [static/image/QQ群.png](static/image/QQ群.png)
- [static/image/shanda_logo.png](static/image/shanda_logo.png)
- [static/image/武大模拟演示封面.png](static/image/武大模拟演示封面.png)
- [static/image/红楼梦模拟推演封面.jpg](static/image/红楼梦模拟推演封面.jpg)

</details>



This page provides definitions for the technical terms, domain concepts, and internal jargon used throughout the MiroFish codebase.

## Core Simulation Concepts

### The Five-Stage Lifecycle
The MiroFish workflow is divided into five distinct stages, transitioning from raw data to interactive simulation [README.md:87-93]().
1.  **Graph Building**: Extracting "reality seeds" from documents and constructing a Knowledge Graph (GraphRAG) [README.md:88-88]().
2.  **Environment Setup**: Generating agent personas and configuring simulation parameters (time, platform, events) [README.md:89-89]().
3.  **Simulation Execution**: Parallel multi-agent interaction on digital twins of Twitter and Reddit with dynamic temporal memory [README.md:90-90]().
4.  **Report Generation**: The `ReportAgent` uses a ReACT reasoning loop and specialized tools to analyze simulation outcomes [README.md:91-91]().
5.  **Deep Interaction**: Direct chat with any simulated agent or the `ReportAgent` itself [README.md:92-92]().

### Reality Seed
Raw input materials (PDF, TXT, MD) provided by the user that serve as the ground truth for the simulation. These are parsed to extract entities and relationships that initialize the parallel world [README.md:29-31]().
*   **Code Pointer**: `OntologyGenerator` analyzes these seeds to define the world structure [backend/app/services/ontology_generator.py:203-225]().

### Agent Persona (Profile)
A digital identity generated by the `OasisProfileGenerator`. It includes a `username`, `name`, `bio`, `mbti`, and `persona` (detailed background) [locales/zh.json:157-169](). These personas are mapped to OASIS-compatible formats: `to_twitter_format` (Twitter CSV) and `to_reddit_format` (Reddit JSON) [locales/zh.json:157-169]().

Sources: [README.md:27-195](), [backend/app/services/ontology_generator.py:203-225](), [locales/zh.json:157-169]()

---

## Technical Domain Terms

### GraphRAG (Graph Retrieval-Augmented Generation)
The architecture used to store and retrieve seed information. Unlike standard RAG which uses flat vector chunks, GraphRAG preserves relationships between entities (Nodes) and facts (Edges) to form temporal memory and community summaries [README.md:88-88]().
*   **Implementation**: Utilizes **Zep Cloud** as the graph store [README.md:125-128]().
*   **Key Service**: `ZepEntityReader` filters defined entity types (e.g., Person, Organization) for simulation initialization [backend/app/services/zep_tools.py:61-84]().

### ReACT (Reasoning and Acting)
The cognitive pattern used by the `ReportAgent`. The agent follows a loop of **Thought -> Action (Tool Call) -> Observation (Tool Result) -> Final Answer** [backend/app/services/report_agent.py:7-9]().
*   **Logic**: `ReportLogger` records every iteration, including `log_react_thought` [backend/app/services/report_agent.py:153-165]() and `log_tool_call` [backend/app/services/report_agent.py:167-187]().

### Simulation Configuration
A structured object generated by `SimulationConfigGenerator` that dictates the environment parameters.
*   **Time Config**: Includes `total_simulation_hours` and `minutes_per_round` [locales/en.json:114-116]().
*   **Activity Multipliers**: Adjusts agent behavior based on Chinese timezone habits (e.g., `peak_hours`, `dead_hours`) [locales/zh.json:117-121]().

### Simulation Status Machine
The backend tracks the simulation lifecycle via the `SimulationStatus` Enum [locales/en.json:9-14]().
*   **CREATED**: Initial state [locales/en.json:10-10]().
*   **PREPARING**: Generating profiles and configs [locales/en.json:9-9]().
*   **READY**: All files generated, awaiting start [locales/en.json:11-11]().
*   **RUNNING**: Process active [locales/en.json:12-12]().
*   **COMPLETED/FAILED**: Terminal states [locales/en.json:8-13]().

Sources: [README.md:88-128](), [backend/app/services/report_agent.py:7-187](), [locales/en.json:9-14](), [locales/en.json:114-116](), [locales/zh.json:117-121](), [backend/app/services/zep_tools.py:61-84]()

---

## System Architecture Mapping

The following diagram bridges the natural language concepts to the specific classes and files in the codebase.

### Simulation Preparation & Execution Flow
This diagram tracks how a project moves from configuration to a running parallel process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (Seeds)"]
        B["Persona Generation"]
        C["Simulation Environment"]
        D["Parallel Simulation"]
    end

    subgraph "Code Entity Space"
        A -->|"POST /api/graph/build"| E["GraphBuilderService"]
        E -->|"Zep Cloud"| F[("Knowledge Graph")]
        
        F -->|"OasisProfileGenerator"| G["OasisAgentProfile"]
        G -->|"to_twitter_format"| H["twitter_profiles.csv"]
        G -->|"to_reddit_format"| I["reddit_profiles.json"]
        
        C -->|"SimulationConfigGenerator"| J["simulation_config.json"]
        
        H & I & J -->|"SimulationRunner"| K["run_parallel_simulation.py"]
        K -->|"AgentAction"| L["actions.jsonl"]
    end
```
Sources: [backend/app/services/graph_builder.py:61-83](), [backend/app/services/report_agent.py:100-111](), [locales/zh.json:157-169]()

---

## Report Agent & Tools

The `ReportAgent` uses a specialized set of tools (encapsulated in `ZepToolsService`) to query the Knowledge Graph after a simulation completes [backend/app/services/zep_tools.py:5-9]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **InsightForge** | Deep insight retrieval; automatically generates sub-queries to perform multi-dimensional semantic search [backend/app/services/zep_tools.py:144-156](). | [backend/app/services/zep_tools.py:144-174]() |
| **PanoramaSearch** | Broad search tool; retrieves the "full picture" of the graph, including expired or historical facts [backend/app/services/zep_tools.py:220-230](). | [backend/app/services/zep_tools.py:220-235]() |
| **QuickSearch** | Simple, fast semantic search for specific keywords or entities [backend/app/services/zep_tools.py:8-9](). | [backend/app/services/zep_tools.py:8-9]() |
| **InterviewSubAgent** | Allows the Report Agent to "interview" a specific agent persona to get their perspective based on their unique memory [backend/app/services/zep_tools.py:237-247](). | [backend/app/services/zep_tools.py:237-247]() |

### Report Generation Data Flow
The `ReportAgent` uses a ReACT loop to fill out a pre-planned outline.

```mermaid
graph LR
    subgraph "ReportAgent Loop"
        Start["Planning (log_planning_start)"] --> Thought["log_react_thought"]
        Thought --> Tool["ZepToolsService (InsightForge)"]
        Tool --> Result["log_tool_result"]
        Result --> Final["log_section_complete"]
    end

    subgraph "Persistence"
        Final --> Log["agent_log.jsonl"]
        Final --> Outline["outline.json"]
        Final --> Section["section_XX.md"]
    end
```
Sources: [backend/app/services/report_agent.py:113-210](), [backend/app/services/zep_tools.py:144-174]()

---

## Jargon & Abbreviations

*   **Zep**: The graph memory provider (Zep Cloud) used for GraphRAG and agent long-term memory [README.md:125-128]().
*   **OASIS**: The underlying swarm intelligence engine that MiroFish integrates to drive social behavior [README.md:29-29]().
*   **Episode**: A discrete unit of information (e.g., an agent's post or interaction) stored in Zep to build the graph [backend/app/services/graph_builder.py:51-58]().
*   **JSONL**: JSON Lines format used for `actions.jsonl` and `agent_log.jsonl` to ensure append-only persistence and real-time streaming [backend/app/services/report_agent.py:36-42]().
*   **PascalCase / snake_case**: The naming convention enforced by the `OntologyGenerator` for entities and attributes to ensure backend consistency [backend/app/services/ontology_generator.py:22-44]().
*   **Ontology Limits**: System constraints for graph stability, including `MAX_ONTOLOGY_TYPES` (10) [backend/app/utils/ontology.py:6](), `MAX_ONTOLOGY_ATTRIBUTES` (10) [backend/app/utils/ontology.py:7](), and `MAX_ONTOLOGY_SOURCE_TARGETS` (10) [backend/app/utils/ontology.py:8](). These limits are enforced during ontology normalization [backend/app/services/ontology_generator.py:245-246](), [backend/tests/test_ontology_attributes.py:43-44]().
*   **China Timezone Config**: A hardcoded heuristic used to simulate realistic activity levels based on Beijing time [locales/zh.json:117-121]().
*   **IPC (Inter-Process Communication)**: The mechanism used by `ParallelIPCHandler` to send commands (like `INTERVIEW`) from the Flask backend to the running simulation script [backend/app/api/report.py:160-163]().

Sources:
* [README.md:27-195]()
* [backend/app/api/report.py:160-163]()
* [backend/app/services/graph_builder.py:51-58]()
* [backend/app/services/ontology_generator.py:22-44]()
* [backend/app/services/ontology_generator.py:245-246]()
* [backend/app/services/report_agent.py:7-9]()
* [backend/app/services/report_agent.py:36-42]()
* [backend/app/services/report_agent.py:113-210]()
* [backend/app/services/report_agent.py:153-165]()
* [backend/app/services/report_agent.py:167-187]()
* [backend/app/services/zep_tools.py:5-9]()
* [backend/app/services/zep_tools.py:8-9]()
* [backend/app/services/zep_tools.py:144-156]()
* [backend/app/services/zep_tools.py:144-174]()
* [backend/app/services/zep_tools.py:220-230]()
* [backend/app/services/zep_tools.py:220-235]()
* [backend/app/services/zep_tools.py:237-247]()
* [backend/app/utils/ontology.py:6]()
* [backend/app/utils/ontology.py:7]()
* [backend/app/utils/ontology.py:8]()
* [backend/tests/test_ontology_attributes.py:43-44]()
* [locales/en.json:9-14]()
* [locales/en.json:114-116]()
* [locales/zh.json:117-121]()