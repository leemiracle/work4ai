<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 6 REST API Reference · fetched 2026-11-17 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)
- [backend/app/main.py](backend/app/main.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)

</details>



The YouDub-webui backend is powered by **FastAPI**, providing a structured REST API for managing the video translation pipeline. This API facilitates task lifecycle management, configuration persistence, and artifact retrieval.

The API is primarily consumed by the Next.js frontend via the `apps/web/src/lib/api.ts` client [apps/web/src/lib/api.ts:1-210]().

### API Interaction Overview

The following diagram illustrates how the API endpoints bridge the web interface to the internal system entities.

**Entity Mapping: API to Code Space**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User / Frontend"]
    end

    subgraph "Code Entity Space (FastAPI)"
        Main["backend/app/main.py"]
        DB["backend/app/database.py"]
        Worker["backend/app/worker.py"]
        
        User -- "POST /api/tasks" --> Main
        Main -- "database.create_task()" --> DB
        Main -- "worker.enqueue()" --> Worker
        
        User -- "GET /api/tasks/{id}" --> Main
        Main -- "database.get_task()" --> DB
        
        User -- "POST /api/settings/openai" --> Main
        Main -- "database.save_openai_settings()" --> DB
    end
```
Sources: [backend/app/main.py:147-161](), [backend/app/main.py:222-225](), [backend/app/main.py:318-348]()

---

## 6.1 Task Management API

The Task Management API handles the submission of video URLs (YouTube/Bilibili) or local file uploads. It manages the lifecycle of a task from `queued` to `succeeded` or `failed`.

### Key Features
*   **Deduplication**: Submitting a URL that matches an existing `video_id` returns the existing task rather than creating a duplicate [backend/app/main.py:154-156]().
*   **State Protection**: Operations like `DELETE` or `rerun` are blocked if the task is currently in a `running` state [backend/app/main.py:244-246](), [backend/app/main.py:261-263]().
*   **Local Uploads**: Supports multipart file uploads which are assigned a `local://` URI scheme and stored in a temporary upload directory [backend/app/main.py:194-214]().

For details on request schemas and state transition rules, see [Task Management API](#6.1).

Sources: [backend/app/main.py:147-285](), [backend/tests/test_settings_and_api.py:131-160]()

---

## 6.2 Settings and Configuration API

This API manages persistent settings for the translation pipeline, including credentials for LLMs and proxy configurations for video downloaders.

### Security and Validation
*   **Credential Masking**: The `api_key` for OpenAI is masked (returned as `********`) when queried to prevent leaking secrets to the frontend [backend/app/main.py:29-32](), [backend/app/main.py:326-328]().
*   **Range Validation**: Numeric settings like `proxy_port` (1-65535) and `translate_concurrency` (1-200) are strictly validated before saving [backend/app/main.py:60-83]().
*   **Cookie Management**: Allows updating YouTube cookies to bypass bot detection, returning only metadata (size/expiry) rather than the raw cookie content [backend/app/main.py:296-316]().

For details on configuration schemas and masking logic, see [Settings and Configuration API](#6.2).

Sources: [backend/app/main.py:318-384](), [backend/tests/test_settings_and_api.py:29-130]()

---

## 6.3 Artifact and Utility Endpoints

Beyond task and settings management, the API serves generated files and system health information.

### Artifact Serving
The backend exposes endpoints to stream the final dubbed video or retrieve execution logs.
*   **Final Video**: `GET /api/tasks/{task_id}/artifact/final-video` serves the processed MP4 file. It supports a `download=1` query parameter to set the `Content-Disposition` header [backend/app/main.py:387-408]().
*   **Logs**: `GET /api/tasks/{task_id}/log` returns the plaintext execution log for debugging [backend/app/main.py:235-241]().

### System Health
*   **Health Check**: `GET /api/health` returns a simple JSON status to verify the FastAPI service is responsive [backend/app/main.py:135-137]().
*   **Model Proxy**: `POST /api/settings/openai/models` acts as a proxy to the OpenAI-compatible `v1/models` endpoint, allowing the UI to populate model selection dropdowns using the currently configured credentials [backend/app/main.py:343-353]().

**Data Flow: Artifact Retrieval**
```mermaid
sequenceDiagram
    participant UI as "Next.js Frontend"
    participant API as "FastAPI (main.py)"
    participant FS as "File System (WORKFOLDER)"

    UI->>API: GET /api/tasks/{id}/artifact/final-video
    API->>API: database.get_task(id)
    API->>FS: Check final_video_path
    FS-->>API: video.mp4 exists
    API-->>UI: FileResponse (video/mp4)
```
Sources: [backend/app/main.py:387-408](), [apps/web/src/lib/api.ts:203-209]()

---

