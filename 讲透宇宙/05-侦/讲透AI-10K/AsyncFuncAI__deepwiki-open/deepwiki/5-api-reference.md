<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [api/README.md](api/README.md)
- [api/main.py](api/main.py)
- [docker-compose.yml](docker-compose.yml)

</details>



The DeepWiki-Open API architecture is divided into a high-performance Python FastAPI backend and a Next.js frontend that acts as both a user interface and a secure proxy layer. This page provides a high-level overview of how these components communicate, the data models they exchange, and the configuration that binds them.

The system uses a combination of RESTful endpoints for configuration and state management, and WebSockets for real-time, streaming LLM interactions. For detailed technical specifications, refer to the child pages:
- [Backend REST & WebSocket Endpoints](#5.1)
- [Next.js API Routes & Proxy Configuration](#5.2)

### Architecture Overview

The interaction between user intent and backend execution is managed through a structured flow where Next.js routes proxy requests to specialized FastAPI handlers registered in the `api/main.py` entry point [api/main.py:64-72](). The backend is served by `uvicorn` [api/main.py:110-118]() and is configured to handle CORS for cross-origin frontend requests [api/main.py:56-62](). In a Docker environment, the `SERVER_BASE_URL` environment variable is used to point the frontend proxy to the backend container [docker-compose.yml:11-14]().

**API Flow Mapping**

```mermaid
graph TD
    subgraph "Frontend_Next_js"
        [UI_User_Interface]
        [Proxy_next_config_ts_rewrites]
    end

    subgraph "Backend_FastAPI"
        [Main_api_main_py_app]
        [Router_Wiki_api_routers_wiki]
        [Router_Chat_api_routers_chat]
        [Router_Codemap_api_routers_codemap]
        [Router_Repo_api_routers_repo]
        [Router_Auth_api_routers_auth]
        [Router_System_api_routers_system]
    end

    [UI_User_Interface] -->|"/api/*"| [Proxy_next_config_ts_rewrites]
    [Proxy_next_config_ts_rewrites] -->|"${SERVER_BASE_URL}"| [Main_api_main_py_app]
    [Main_api_main_py_app] -->|include_router| [Router_Wiki_api_routers_wiki]
    [Main_api_main_py_app] -->|include_router| [Router_Chat_api_routers_chat]
    [Main_api_main_py_app] -->|include_router| [Router_Codemap_api_routers_codemap]
    [Main_api_main_py_app] -->|include_router| [Router_Repo_api_routers_repo]
    [Main_api_main_py_app] -->|include_router| [Router_Auth_api_routers_auth]
    [Main_api_main_py_app] -->|include_router| [Router_System_api_routers_system]
```
Sources: [api/main.py:50-72](), [docker-compose.yml:11-14]()

### Backend REST & WebSocket Endpoints

The backend is hosted using FastAPI and is organized into modular routers within `api/routers/` [api/main.py:15-15](). Key responsibilities include:

*   **System & Config**: Serving health checks, language configurations, and model availability via `system.py` [api/main.py:65-65]().
*   **Authentication**: Validating access codes and checking session status via `auth.py` [api/main.py:66-66]().
*   **Repository Ingestion**: Handling preparation and indexing operations via `repo.py` [api/main.py:67-67]().
*   **Wiki Management**: CRUD operations for the wiki cache, project history, and the task-based generation system (`/wiki/tasks`) via `wiki.py` [api/main.py:68-68]().
*   **Real-time Interaction**: WebSocket support for interactive chat via `/ws/chat` and structured code analysis via `/ws/codemap` [api/main.py:69-70]().

For a full list of endpoints, request/response schemas, and WebSocket protocols, see **[Backend REST & WebSocket Endpoints](#5.1)**.

Sources: [api/main.py:15-15](), [api/main.py:64-72]()

### Next.js API Routes & Proxy Configuration

The frontend does not communicate directly with the backend's absolute URL in production environments. Instead, it uses Next.js rewrites to bridge to the target server base URL derived from `SERVER_BASE_URL` (defaulting to `http://localhost:8001`) [docker-compose.yml:11-14]().

**Entity Association: Proxy Layer**

```mermaid
graph LR
    subgraph "Frontend_Components"
        C_Modal_ConfigurationModal_tsx["ConfigurationModal.tsx"]
        M_Modal_ModelSelectionModal_tsx["ModelSelectionModal.tsx"]
    end

    subgraph "Next_js_API_Layer"
        API_Auth_status_next_config["/api/auth/status"]
        API_Lang_config_next_config["/api/lang/config"]
        API_Wiki_cache_next_config["/api/wiki_cache/:path*"]
        API_Export_wiki_next_config["/export/wiki/:path*"]
        API_Local_repo_structure_next_config["/local_repo/structure"]
    end

    subgraph "FastAPI_Routers"
        B_Auth_api_routers_auth["api/routers/auth.py"]
        B_System_api_routers_system["api/routers/system.py"]
        B_Wiki_api_routers_wiki["api/routers/wiki.py"]
        B_Repo_api_routers_repo["api/routers/repo.py"]
    end

    C_Modal_ConfigurationModal_tsx -->|"/api/auth/status"| API_Auth_status_next_config
    M_Modal_ModelSelectionModal_tsx -->|"/api/lang/config"| API_Lang_config_next_config

    API_Auth_status_next_config --> B_Auth_api_routers_auth
    API_Lang_config_next_config --> B_System_api_routers_system
    API_Wiki_cache_next_config --> B_Wiki_api_routers_wiki
    API_Export_wiki_next_config --> B_Wiki_api_routers_wiki
    API_Local_repo_structure_next_config --> B_Repo_api_routers_repo
```
Sources: [docker-compose.yml:11-14](), [api/main.py:65-66]()

This proxy layer ensures environment isolation, consistent CORS management, and smooth authentication handshakes [api/main.py:56-62](), [docker-compose.yml:11-14]().

For details on environment variables and specific Next.js route handlers, see **[Next.js API Routes & Proxy Configuration](#5.2)**.

Sources: [api/main.py:56-62](), [docker-compose.yml:11-14]()

### Core Data Models

The API relies on Pydantic models (typically found in `api/schemas/`) to ensure type safety between the Python backend and the TypeScript frontend.

| Category | Purpose | Relevant Files |
| :--- | :--- | :--- |
| **Wiki** | Wiki structure, pages, and task lifecycle (`WikiTask`, `WikiTaskStatus`) | [api/main.py:68-68](), `api/routers/wiki.py` |
| **Chat** | Completion requests and streaming responses | [api/main.py:69-69](), `api/routers/chat.py` |
| **Codemap** | Structured code analysis and citations | [api/main.py:70-70](), `api/routers/codemap.py` |
| **Repository** | Metadata for GitHub, GitLab, and local repos | [api/main.py:67-67](), `api/routers/repo.py` |
| **System** | Model and language configuration schemas | [api/main.py:65-65](), `api/routers/system.py` |

Sources: [api/main.py:15-15](), [api/main.py:64-72]()

---

