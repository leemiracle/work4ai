<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page API Overview & Authentication · fetched 2026-11-19 -->

# API Overview & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/api/http/auth.py](acestep/api/http/auth.py)
- [acestep/api/http/auth_test.py](acestep/api/http/auth_test.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



## Purpose and Scope

This page documents the REST API server architecture, authentication mechanisms, and configuration system for ACE-Step 1.5. The system provides two primary REST interfaces: a standalone high-performance API server and a Gradio-mounted API for integrated deployments. These interfaces allow for programmatic music generation, metadata extraction, and audio analysis using the hybrid LM-DiT architecture.

For detailed endpoint specifications, see [Endpoints Reference](4.2.2). For job queue management, see [Job Management & Queuing](4.2.3).

---

## API Server Architecture

The ACE-Step 1.5 REST API is built on FastAPI and is designed to handle long-running music generation tasks asynchronously. It supports both NVIDIA CUDA (via `vllm` or `pt` backends) and Apple Silicon (via `mlx` backend).

### System Component Relationships

The following diagram bridges the natural language concepts to the specific code entities responsible for API execution, illustrating how a request flows from authentication to the inference handlers.

**Title: API Logic to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Request Handling"
        REQ["HTTP Request"] --> AUTH["verify_token_from_request<br/>(acestep/ui/gradio/api/api_routes.py)"]
        AUTH --> ROUTER["APIRouter<br/>(acestep/ui/gradio/api/api_routes.py)"]
    end

    subgraph "Logic Layer"
        ROUTER --> GEN["generate_music<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> SAMPLE["create_sample<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> FORMAT["format_sample<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> UNDERSTAND["understand_music<br/>(docs/en/INFERENCE.md)"]
    end

    subgraph "Execution Runtime"
        GEN --> DIT["AceStepHandler<br/>(acestep/handler.py)"]
        GEN --> LM["LLMHandler<br/>(acestep/llm_inference.py)"]
        SAMPLE --> LM
        FORMAT --> LM
        UNDERSTAND --> LM
    end

    subgraph "Data Storage"
        DIT --> CACHE["diskcache / _result_cache<br/>(acestep/ui/gradio/api/api_routes.py)"]
    end
```
Sources: [acestep/ui/gradio/api/api_routes.py:14-15](), [acestep/ui/gradio/api/api_routes.py:52-79](), [docs/en/INFERENCE.md:81-150]()

### Server Initialization & Lifespan

The API server coordinates model loading and environment setup during the startup phase. In the Gradio-mounted version, the `AceStepHandler` and `LLMHandler` are typically shared with the UI state.

**Title: API Initialization Flow**
```mermaid
graph TD
    START["Launch Script<br/>(start_api_server.bat/sh)"] --> ENV["Load .env Config<br/>(.env.example)"]
    ENV --> BOOT["uv run acestep-api<br/>(README.md)"]
    
    subgraph "Service Setup"
        BOOT --> DIT_INIT["AceStepHandler.initialize_service()<br/>(docs/en/INFERENCE.md)"]
        BOOT --> LM_INIT["LLMHandler.initialize()<br/>(docs/en/INFERENCE.md)"]
    end
    
    LM_INIT --> BACKEND{"Backend Selection"}
    BACKEND --> VLLM["vllm (NVIDIA)"]
    BACKEND --> PT["pt (Universal)"]
    BACKEND --> MLX["mlx (Apple)"]
    
    VLLM --> READY["API Ready on Port 8001"]
    PT --> READY
    MLX --> READY
```
Sources: [README.md:118-121](), [docs/en/INSTALL.md:65-69](), [docs/en/INFERENCE.md:31-47](), [.env.example:23-24]()

---

## Authentication System

Authentication is optional and is managed via API keys. If the `ACESTEP_API_KEY` environment variable is defined, the server enforces token validation for all generation and management endpoints.

### Configuration
The API key can be set via environment variables or command-line arguments. If not set, the API operates in open mode.

*   **Environment Variable**: `ACESTEP_API_KEY=your-secret-key` [.env.example:65]()
*   **CLI Argument**: `--api-key your-secret-key` [docs/en/API.md:70]()

### Validation Methods
The system supports two concurrent authentication methods to accommodate different client types:

| Method | Field/Header | Description |
| :--- | :--- | :--- |
| **Request Body** | `ai_token` | The key is provided inside the JSON payload. Used primarily by `CustomAceStep` integrations. [acestep/ui/gradio/api/api_routes.py:62-66]() |
| **Auth Header** | `Authorization` | Supports `Bearer <key>` or raw string formats. [acestep/ui/gradio/api/api_routes.py:69-76]() |

**Title: API Key Verification Flow**
```mermaid
graph TD
    SUBMIT_REQ["API Request"] --> CHECK_KEY_DEFINED{"Is ACESTEP_API_KEY defined?"}
    CHECK_KEY_DEFINED -- No --> NO_AUTH["Proceed without Authentication"]
    CHECK_KEY_DEFINED -- Yes --> EXTRACT_TOKEN{"Extract Token from Request"}

    EXTRACT_TOKEN -- From Body (ai_token) --> VALIDATE_BODY["Validate ai_token"]
    EXTRACT_TOKEN -- From Header (Authorization) --> VALIDATE_HEADER["Validate Authorization Header"]

    VALIDATE_BODY -- Valid --> AUTH_SUCCESS["Authentication Success"]
    VALIDATE_BODY -- Invalid --> AUTH_FAIL["HTTP 401: Invalid ai_token"]

    VALIDATE_HEADER -- Valid --> AUTH_SUCCESS
    VALIDATE_HEADER -- Invalid --> AUTH_FAIL["HTTP 401: Invalid API key"]

    AUTH_SUCCESS --> PROCESS_REQ["Process Request"]
    AUTH_FAIL --> REJECT_REQ["Reject Request"]
```
Sources: [acestep/ui/gradio/api/api_routes.py:52-79](), [docs/en/API.md:34-60]()

---

## Usage Patterns & General Logic

### Asynchronous Workflow
The API follows a non-blocking pattern for music generation due to the high computational cost:
1.  **Submit**: Call `/release_task` with `GenerationParams` to get a `task_id`. [docs/en/API.md:10-11]()
2.  **Poll**: Call `/query_result` periodically to check the status. [docs/en/API.md:11]()
3.  **Retrieve**: Once `status` is `1` (succeeded), download the audio via the provided path. [docs/en/API.md:12]()

### The "Thinking" Mode (LM-DiT)
A core feature of the ACE-Step API is the `thinking` parameter.
*   **`thinking: true`**: The server uses the 5Hz LM (Songwriter brain) to generate Chain-of-Thought reasoning, metadata, and audio semantic codes before the DiT begins synthesis. [docs/en/API.md:165-167]()
*   **`thinking: false`**: The server bypasses the LM, running in pure DiT mode (text2music) which is faster but offers less structural planning. [docs/en/API.md:161-163]()

### Data Caching
Generation results are stored using `diskcache` by default, with a retention period defined by `RESULT_EXPIRE_SECONDS` (defaulting to 7 days). This allows clients to retrieve results even if the connection was interrupted during generation.

Sources: [acestep/ui/gradio/api/api_routes.py:102-113](), [docs/en/API.md:99-107]()

---

## Response Formatting

All API responses use a unified wrapper format to ensure consistent error handling across different client integrations.

**Standard JSON Envelope:**
```json
{
  "data": { ... },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

| Field | Type | Description |
| :--- | :--- | :--- |
| `data` | any | The actual payload (e.g., Task ID, Generation Result, or Model List). |
| `code` | int | Status code (200 for success, 401 for Auth error, etc.). |
| `error` | string | Detailed error message if `code` is not 200. |
| `timestamp` | int | Server-side epoch time in milliseconds. |

Sources: [acestep/ui/gradio/api/api_routes.py:41-49](), [docs/en/API.md:75-87]()

---

