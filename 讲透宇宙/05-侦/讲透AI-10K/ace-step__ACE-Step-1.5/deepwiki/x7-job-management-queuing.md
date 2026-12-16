<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Job Management & Queuing · fetched 2026-11-19 -->

# Job Management & Queuing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/http/model_init_service.py](acestep/api/http/model_init_service.py)
- [acestep/api/http/model_init_service_test.py](acestep/api/http/model_init_service_test.py)
- [acestep/api/http/model_service_routes.py](acestep/api/http/model_service_routes.py)
- [acestep/api/http/model_service_routes_http_test.py](acestep/api/http/model_service_routes_http_test.py)
- [acestep/api/http/model_service_routes_test.py](acestep/api/http/model_service_routes_test.py)
- [acestep/api/http/reinitialize_route.py](acestep/api/http/reinitialize_route.py)
- [acestep/api/http/reinitialize_route_http_test.py](acestep/api/http/reinitialize_route_http_test.py)
- [acestep/api/http/reinitialize_route_test.py](acestep/api/http/reinitialize_route_test.py)
- [acestep/api/job_generation_setup.py](acestep/api/job_generation_setup.py)
- [acestep/api/job_generation_setup_test.py](acestep/api/job_generation_setup_test.py)
- [acestep/api/job_llm_preparation.py](acestep/api/job_llm_preparation.py)
- [acestep/api/job_llm_preparation_test.py](acestep/api/job_llm_preparation_test.py)
- [acestep/api/job_model_selection.py](acestep/api/job_model_selection.py)
- [acestep/api/job_model_selection_test.py](acestep/api/job_model_selection_test.py)
- [acestep/api/job_result_payload.py](acestep/api/job_result_payload.py)
- [acestep/api/job_result_payload_test.py](acestep/api/job_result_payload_test.py)
- [acestep/api/job_runtime_state.py](acestep/api/job_runtime_state.py)
- [acestep/api/job_runtime_state_test.py](acestep/api/job_runtime_state_test.py)
- [acestep/api/jobs/test_fakes.py](acestep/api/jobs/test_fakes.py)
- [acestep/api/jobs/worker_loops.py](acestep/api/jobs/worker_loops.py)
- [acestep/api/jobs/worker_loops_test.py](acestep/api/jobs/worker_loops_test.py)
- [acestep/api/lifespan_runtime.py](acestep/api/lifespan_runtime.py)
- [acestep/api/startup_model_init.py](acestep/api/startup_model_init.py)
- [acestep/api/startup_model_init_test.py](acestep/api/startup_model_init_test.py)
- [acestep/api/train_api_service_http_test.py](acestep/api/train_api_service_http_test.py)
- [acestep/core/generation/handler/conditioning_target.py](acestep/core/generation/handler/conditioning_target.py)
- [acestep/core/generation/handler/vae_decode_chunks.py](acestep/core/generation/handler/vae_decode_chunks.py)
- [acestep/null_duration_fixes_test.py](acestep/null_duration_fixes_test.py)

</details>



This page documents the asynchronous job queue system used by the REST API Server to handle music generation requests. The architecture enables non-blocking task submission, background processing, and result retrieval for concurrent clients.

**Scope**: This page covers the job store architecture, worker task lifecycles, job status transitions, and the async request handling flow. For endpoint-specific documentation, see page 4.2.2.

---

## Overview

The job management system is built around an asynchronous producer-consumer pattern. When a client submits a generation request, the server returns a unique `job_id` and queues the task. Dedicated worker loops then process these jobs in the background, updating a centralized job store and an optional persistent cache.

**Key Architectural Components**:
- **Job Store**: An in-memory repository (often referenced as `store` in the API routes) that tracks the live state, status, and result of every request [acestep/api/jobs/worker_loops.py:34-34]().
- **Worker Loops**: Async coroutines (`process_queue_item`) that pull tasks from the `job_queue` and manage their execution lifecycle [acestep/api/jobs/worker_loops.py:10-13]().
- **Generation Setup**: A dedicated assembly layer (`build_generation_setup`) that transforms raw API requests into structured `GenerationParams` and `GenerationConfig` objects [acestep/api/job_generation_setup.py:99-120]().
- **Result Payload Builder**: A normalization layer (`build_generation_success_response`) that prepares final outputs, handles metadata scrubbing, and generates user-facing URLs [acestep/api/job_result_payload.py:54-69]().
- **Lazy Initialization**: A safety mechanism (`ensure_models_initialized`) that ensures models are loaded on the first request without blocking the event loop [acestep/api/job_runtime_state.py:12-28]().

Sources: [acestep/api/jobs/worker_loops.py:10-13](), [acestep/api/job_generation_setup.py:99-120](), [acestep/api/job_result_payload.py:54-69](), [acestep/api/job_runtime_state.py:12-28]()

---

## Job Lifecycle & State Transitions

Jobs transition through a series of states from submission to completion. The system uses a `process_queue_item` helper to orchestrate these transitions and ensure cleanup.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Queued: "POST /release_task"
    Queued --> Running: "Worker picks from asyncio.Queue"
    Running --> Succeeded: "Generation successful"
    Running --> Failed: "Runtime Error / Exception"
    Succeeded --> [*]: "Cleanup & Result Cached"
    Failed --> [*]: "Cleanup & Error Logged"

    note right of Running
        Status updated in store
        app_state.pending_ids updated
    end note

    note right of Succeeded
        store.mark_succeeded()
        update_terminal_job_cache()
        cleanup_job_temp_files()
    end note
```

**Key Transitions**:
1. **Queued**: The job is assigned a `job_id` and placed into the `job_queue`.
2. **Running**: The worker invokes `process_queue_item`, which marks the job as "running" in the store and executes the generation function [acestep/api/jobs/worker_loops_test.py:27-33]().
3. **Terminal States**: Upon completion, the worker sends a `{"type": "result"}` or `{"type": "error"}` message to the job's internal `progress_queue` [acestep/api/jobs/worker_loops_test.py:62-65]().
4. **Cleanup**: Temporary files (like uploaded reference audio) are deleted via `cleanup_job_temp_files` [acestep/api/job_runtime_state.py:73-82](). Completed jobs are eventually purged from memory by `run_job_store_cleanup_loop` [acestep/api/jobs/worker_loops.py:12-13]().

Sources: [acestep/api/jobs/worker_loops.py:10-13](), [acestep/api/job_runtime_state.py:73-88](), [acestep/api/jobs/worker_loops_test.py:19-71]()

---

## Core Implementation Entities

### Generation Setup Assembly
The `build_generation_setup` function is the primary entry point for converting API requests into engine-compatible parameters. It handles complex logic such as instruction templating for specific tasks like "complete" or "extract".

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Instruction Resolution** | Injects `{TRACK_CLASSES}` or `{TRACK_NAME}` into prompts based on task type. | [acestep/api/job_generation_setup.py:25-67]() |
| **Auto-Duration** | Uses `_AUTO_DURATION_SENTINEL` (-1.0) to trigger LM auto-calculation. | [acestep/api/job_generation_setup.py:14-14]() |
| **Seed Resolution** | Parses comma-separated strings into `list[int]`, filtering invalid values. | [acestep/api/job_generation_setup.py:70-96]() |
| **Instrumental Detection** | Automatically sets the `instrumental` flag based on the presence of lyrics. | [acestep/api/job_generation_setup.py:163-163]() |

Sources: [acestep/api/job_generation_setup.py:99-152](), [acestep/api/job_generation_setup_test.py:48-81](), [acestep/api/job_generation_setup.py:14-14]()

### Worker & Cleanup Loops
The system maintains background loops to manage the queue and maintain system health.

**Component Association Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Generation Request"]
        STATUS["'What is my job status?'"]
        CLEAN["'Remove old results'"]
    end

    subgraph "Code Entity Space"
        SETUP["build_generation_setup()"]
        WORKER["process_queue_item()"]
        STORE["Job Store (store.py)"]
        CLEANUP["run_job_store_cleanup_loop()"]
        INIT["ensure_models_initialized()"]
    end

    REQ --> INIT
    INIT --> SETUP
    SETUP --> WORKER
    WORKER --> STORE
    STATUS --> STORE
    CLEAN --> CLEANUP
    CLEANUP --> STORE
```

- **`process_queue_item`**: Manages the execution of a single job, including success/failure notification and queue bookkeeping (`task_done`) [acestep/api/jobs/worker_loops_test.py:19-71]().
- **`run_job_store_cleanup_loop`**: Periodically purges old job records from memory to prevent leaks. It logs cleanup statistics and handles errors gracefully [acestep/api/jobs/worker_loops.py:12-13]().

Sources: [acestep/api/jobs/worker_loops_test.py:19-71](), [acestep/api/jobs/worker_loops_test.py:127-158](), [acestep/api/jobs/worker_loops.py:10-13]()

---

## Specialized Handling

### Auto-Duration Logic
To prevent crashes and enable flexible song lengths, the system implements a sentinel-based flow.
1. `build_generation_setup` detects `None` or `0` duration and sets it to `_AUTO_DURATION_SENTINEL` (-1.0) [acestep/api/job_generation_setup.py:168-168]().
2. The `LLMHandler` uses this sentinel in `_compute_max_new_tokens` to cap fallbacks at `DURATION_MAX` if no duration is predicted [acestep/null_duration_fixes_test.py:49-54]().
3. `normalize_metas` ensures these internal sentinels are scrubbed (replaced with "N/A") before returning the result to the user [acestep/api/job_result_payload.py:23-27]().

Sources: [acestep/api/job_generation_setup.py:168-168](), [acestep/api/job_result_payload.py:8-32](), [acestep/null_duration_fixes_test.py:49-54](), [acestep/api/job_generation_setup.py:14-14]()

### Model Initialization & Device Safety
The system uses an asynchronous lock and thread pool executor to handle model loading:
- **Lazy Loading**: If `ACESTEP_NO_INIT` is enabled, `ensure_models_initialized` loads models on the first request [acestep/api/job_runtime_state.py:12-28]().
- **Non-Blocking**: Initialization is offloaded to `app_state.executor` using `loop.run_in_executor` so the event loop doesn't freeze [acestep/api/job_runtime_state.py:67-70]().
- **Slot Management**: The API supports up to 3 DiT handler slots (`handler`, `handler2`, `handler3`) allowing different model configurations to coexist [acestep/api/http/model_init_service.py:15-52]().

Sources: [acestep/api/job_runtime_state.py:12-71](), [acestep/api/http/model_init_service.py:15-52]()

---

## Result Payload Construction

Successful jobs are processed through `build_generation_success_response` to create a standardized API response.

**Data Flow: Code Entities to Response**
```mermaid
graph LR
    subgraph "Internal GenerationResult"
        AUDIOS["result.audios (List)"]
        LM_META["result.extra_outputs['lm_metadata']"]
        TIME["result.extra_outputs['time_costs']"]
    end

    subgraph "Payload Helpers (job_result_payload.py)"
        NORM["normalize_metas()"]
        SUCCESS["build_generation_success_response()"]
    end

    subgraph "API Client Response"
        FINAL["JSON Payload"]
    end

    AUDIOS --> SUCCESS
    LM_META --> NORM
    NORM --> SUCCESS
    TIME --> SUCCESS
    SUCCESS --> FINAL
```

- **Metadata Normalization**: `normalize_metas` ensures keys like `keyscale` and `timesignature` are consistent and scrubs internal sentinels [acestep/api/job_result_payload.py:8-32]().
- **Generation Info**: The `build_generation_info` helper aggregates time costs, seed values, and model names into a descriptive block [acestep/api/job_result_payload.py:105-111]().
- **Audio URL Mapping**: Local filesystem paths are converted into downloadable URLs via a `path_to_audio_url` callback [acestep/api/job_result_payload.py:114-116]().

Sources: [acestep/api/job_result_payload.py:54-137](), [acestep/api/job_result_payload.py:8-32](), [acestep/api/job_result_payload.py:105-111]()

---

