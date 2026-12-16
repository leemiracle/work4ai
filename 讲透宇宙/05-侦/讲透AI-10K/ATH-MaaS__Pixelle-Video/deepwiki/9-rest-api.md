<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 9 REST API · fetched 2026-11-19 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)

</details>



The Pixelle-Video REST API is built on **FastAPI** and serves as the primary interface for programmatic interaction with the video generation engine. It exposes endpoints for end-to-end video creation, individual frame rendering, resource discovery (templates, workflows, BGM), and AI service access (LLM/TTS).

### API Lifecycle and Management

The API server is initialized via `api/app.py` [api/app.py:82-109](). It utilizes a `lifespan` context manager to coordinate the startup and shutdown of background subsystems.

*   **Startup**: The server initializes the `task_manager` to handle asynchronous background jobs [api/app.py:68-69]().
*   **Shutdown**: The server gracefully stops the `task_manager` and triggers the `shutdown_pixelle_video` dependency to clean up service resources [api/app.py:75-77]().

**Sources:** [api/app.py:60-79](), [api/app.py:108-109]()

### Router Structure

The API is organized into functional modules using FastAPI Routers, all prefixed with `/api` (configurable via `api_config.api_prefix`) [api/app.py:127-135]().

| Router | Prefix | Responsibility |
| :--- | :--- | :--- |
| `video_router` | `/video` | Sync and Async video generation orchestration. |
| `frame_router` | `/frame` | HTML template rendering and parameter discovery. |
| `resources_router` | `/resources` | Discovery of workflows, templates, and BGM assets. |
| `files_router` | `/files` | Secure serving of generated output and static resources. |
| `tasks_router` | `/tasks` | Monitoring and management of asynchronous generation tasks. |
| `llm`/`tts`/`image` | Multiple | Direct access to underlying AI service adapters. |

**Sources:** [api/app.py:46-57](), [api/routers/__init__.py:17-26]()

### System Mapping: API to Code Entities

The following diagram illustrates how external REST requests map to internal code controllers and data schemas.

**API Entity Mapping**
```mermaid
graph TD
    subgraph "Request Layer"
        R_SYNC["POST /api/video/generate/sync"]
        R_ASYNC["POST /api/video/generate/async"]
        R_FRAME["POST /api/frame/render"]
    end

    subgraph "Router Logic (api/routers/)"
        V_ROT["video.py: generate_video_sync"]
        F_ROT["frame.py: render_frame"]
    end

    subgraph "Data Models (api/schemas/)"
        V_REQ["VideoGenerateRequest"]
        F_REQ["FrameRenderRequest"]
    end

    subgraph "Core Services"
        PVC["PixelleVideoCore: generate_video()"]
        HFG["HTMLFrameGenerator: generate_frame()"]
    end

    R_SYNC --> V_ROT
    R_ASYNC --> V_ROT
    R_FRAME --> F_ROT

    V_ROT -.-> V_REQ
    F_ROT -.-> F_REQ

    V_ROT --> PVC
    F_ROT --> HFG
```
**Sources:** [api/routers/video.py:88-93](), [api/routers/frame.py:28-32](), [api/schemas/video.py:21-22](), [api/schemas/frame.py:21-22]()

### Generation Modes: Sync vs Async

The API provides two distinct patterns for video generation based on the expected duration of the task.

1.  **Synchronous Mode**: The `generate_video_sync` endpoint blocks the connection until the video is fully rendered and assembled [api/routers/video.py:97-100](). It returns a `VideoGenerateResponse` containing the final `video_url` [api/routers/video.py:167-171]().
2.  **Asynchronous Mode**: The `generate_video_async` endpoint validates the request and immediately returns a `task_id` [api/routers/video.py:178-184](). The generation runs in the background via the `task_manager` [api/routers/video.py:29]().

**Sources:** [api/routers/video.py:88-184](), [api/schemas/video.py:102-116]()

### File Security Model

The API serves files through the `files_router`, which implements a strict security check to prevent directory traversal attacks.

*   **Allowed Directories**: Access is restricted to a whitelist including `output/`, `workflows/`, `templates/`, `bgm/`, and `resources/` [api/routers/files.py:54-62]().
*   **Path Normalization**: The router converts requested paths to absolute paths and verifies they reside within the project root's allowed subdirectories [api/routers/files.py:84-97]().
*   **URL Construction**: The `path_to_url` utility dynamically generates accessible URLs by mapping local filesystem paths to the `/api/files/` endpoint, respecting the requester's `base_url` [api/routers/video.py:34-85]().

**Sources:** [api/routers/files.py:27-127](), [api/routers/video.py:34-85]()

### Child Pages

For detailed endpoint specifications, request/response schemas, and parameter documentation, see the following child pages:

*   **[Video & Frame Endpoints](#9.1)**: Details on `/api/video/generate` (sync/async), template parameter discovery via `/api/frame/template/params`, and individual frame rendering.
*   **[Supporting API Endpoints](#9.2)**: Reference for AI service proxies (LLM, TTS), resource discovery (workflows, BGM), task status polling, and health checks.

**Sources:** [api/app.py:127-135](), [api/routers/resources.py:14-17]()

---

