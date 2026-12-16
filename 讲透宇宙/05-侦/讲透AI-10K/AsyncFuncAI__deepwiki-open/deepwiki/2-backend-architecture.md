<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 2 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>





The DeepWiki-Open backend is a Python-based service built on the **FastAPI** framework [api/main.py:50-54](). It serves as the orchestration layer between the Next.js frontend, various LLM/Embedding providers, and the RAG (Retrieval-Augmented Generation) pipeline. The backend manages repository ingestion, vector storage, and streaming responses for wiki generation, chat, and codemap features.

### System Overview

The backend is provider-agnostic, supporting multiple LLM backends including OpenAI, Google Gemini, Anthropic, AWS Bedrock, Azure AI, DashScope, LiteLLM, and local models via Ollama. It uses a modular architecture where the API layer delegates logic to specialized routers and services.

#### High-Level Request Flow

The following diagram illustrates how a request (e.g., generating a wiki page or asking a question) moves through the system:

**Logic Flow: From Request to Response**
```mermaid
graph TD
    subgraph "ClientSpace"["Client Space"]
        User["Frontend (Next.js)"]
    end

    subgraph "APILayer"["API Layer api/routers/"]
        Endpoint["FastAPI Routers"]
        WS["WebSocket Handlers"]
    end

    subgraph "Orchestration"["Orchestration & Services"]
        Config["Config System api/config.py"]
        Research["Research Service api/services/research.py"]
        Codemap["Codemap Service api/services/codemap.py"]
        WikiTasks["Wiki Task Registry api/services/wiki/tasks.py"]
    end

    subgraph "ProviderSpace"["Provider Space"]
        LLM["LLM Clients api/clients/"]
        Embed["Embedding Clients"]
    end

    User -- "REST API" --> Endpoint
    User -- "WebSocket" --> WS
    Endpoint -- "Load Config" --> Config
    Endpoint -- "Wiki Task" --> WikiTasks
    WS -- "RAG Chat" --> Research
    WS -- "Code Analysis" --> Codemap
    Research -- "Prompt" --> LLM
    Codemap -- "Retrieve" --> Embed
    LLM -- "Stream Tokens" --> WS
    WS -- "Markdown/NDJSON" --> User
```
Sources: [api/main.py:64-72]()

---

### Core Subsystems

The backend is divided into six major functional areas:

#### 1. FastAPI Application & Routers
The application entry point is `api/main.py`, which aggregates routers for `auth`, `chat`, `codemap`, `repo`, `system`, and `wiki` [api/main.py:15, 64-72](). This structure provides a clean separation of concerns for REST and WebSocket endpoints. The application includes a dynamic root endpoint that lists all available routes [api/main.py:75-100]().

*   For details, see [FastAPI Application & Routers](#2.1)

#### 2. Chat, Research & Streaming Services
This subsystem handles complex conversational logic, including "Deep Research" iterations and RAG context assembly. It manages provider-specific streaming implementations for real-time token delivery using the request schema. The prompt builder handles context injection and history.

*   For details, see [Chat, Research & Streaming Services](#2.2)

#### 3. Codemap Service
The `codemap` subsystem provides a specialized pipeline for repository visualization and code understanding. It uses a two-phase LLM process (skeleton + enrich) and streams structured NDJSON events to the frontend via dedicated WebSocket and HTTP fallback endpoints.

*   For details, see [Codemap Service](#2.3)

#### 4. Wiki Generation Service
The wiki generation service is a task-based system defined in `api/services/wiki/tasks.py`. It handles the full lifecycle of repository documentation, from structure parsing to concurrent page generation and local persistence in the wiki cache.

*   For details, see [Wiki Generation Service](#2.4)

#### 5. Configuration System
The system uses a dynamic configuration loader in `api/config.py` that reads from JSON files such as `generator.json` and `embedder.json`. It supports environment variable injection for API keys like `GOOGLE_API_KEY`, `OPENAI_API_KEY`, and AWS credentials.

*   For details, see [Configuration System](#2.5)

#### 6. Logging & Utility Infrastructure
Infrastructure includes global logging setup in `api/logger.py` [api/main.py:18-19]() and repository management utilities in `api/repository.py` for handling Git clones and file traversal. Development-specific optimizations like the `patched_watch` function prevent unnecessary server reloads by excluding the `logs` directory [api/main.py:26-48]().

*   For details, see [Logging & Utility Infrastructure](#2.6)

---

### Code Entity Mapping

This diagram bridges the conceptual "Natural Language Space" with the "Code Entity Space" by associating system names with specific code identifiers.

**Entity Mapping: API and Service Infrastructure**
```mermaid
classDiagram
    class FastAPI_App["api/main.py"] {
        +app: FastAPI
        +include_router()
    }
    class Router_Registry["api/routers/"] {
        +auth
        +chat
        +codemap
        +repo
        +system
        +wiki
    }
    class Repo_Manager["api/repository.py"] {
        +Repo
        +get_repo_content()
    }

    FastAPI_App --> Router_Registry : "Mounts Routers"
    Router_Registry --> Repo_Manager : "Manages Local/Remote Code"
```
Sources: [api/main.py:64-72]()

**Entity Mapping: Configuration and Data Persistence**
```mermaid
graph LR
    subgraph "ConfigEntities"["Configuration Entities api/config.py"]
        JSON["JSON Config Files"]
        GenConfig["load_generator_config()"]
        EmbConfig["load_embedder_config()"]
        EnvReplacer["replace_env_placeholders()"]
    end

    subgraph "StorageEntities"["Storage Entities"]
        AdalRoot["~/.adalflow"]
        Logs["api/logs/"]
        Env[".env"]
    end

    JSON -- "Processed by" --> EnvReplacer
    EnvReplacer -- "Feeds" --> GenConfig
    EnvReplacer -- "Feeds" --> EmbConfig
    AdalRoot -- "Persists Repos/DBs" --> JSON
    Logs -- "Mapped to" --> AdalRoot
```
Sources: [docker-compose.yml:17-19]()

---

### Execution Environment

The backend runs in a containerized environment via `docker-compose.yml`. It persists data in the `~/.adalflow` directory to ensure that repository indexes and embeddings are not lost [docker-compose.yml:17-18](). During development, it uses `uvicorn` with a custom `watchfiles` patch to exclude the `logs` directory from triggering reloads [api/main.py:26-48](). The `api/logs/` directory is also explicitly ignored in `.gitignore` [.gitignore:24]().

| Component | Port | Purpose |
| :--- | :--- | :--- |
| **FastAPI (Backend)** | 8001 | REST API & WebSocket server [api/main.py:105-118]() |
| **Next.js (Frontend)** | 3000 | User Interface [docker-compose.yml:8]() |
| **Persistence Root** | N/A | Storage at `~/.adalflow` [docker-compose.yml:18]() |

Sources: [docker-compose.yml:1-29](), [api/main.py:103-118](), [.gitignore:24]()

---

