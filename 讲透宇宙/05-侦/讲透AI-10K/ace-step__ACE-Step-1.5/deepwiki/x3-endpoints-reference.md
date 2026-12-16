<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Endpoints Reference · fetched 2026-11-19 -->

# Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api/http/audio_route.py](acestep/api/http/audio_route.py)
- [acestep/api/http/audio_route_http_test.py](acestep/api/http/audio_route_http_test.py)
- [acestep/api/http/audio_route_test.py](acestep/api/http/audio_route_test.py)
- [acestep/api/http/query_result_route.py](acestep/api/http/query_result_route.py)
- [acestep/api/http/query_result_route_http_test.py](acestep/api/http/query_result_route_http_test.py)
- [acestep/api/http/query_result_service.py](acestep/api/http/query_result_service.py)
- [acestep/api/http/release_task_audio_paths.py](acestep/api/http/release_task_audio_paths.py)
- [acestep/api/http/release_task_audio_paths_test.py](acestep/api/http/release_task_audio_paths_test.py)
- [acestep/api/http/release_task_models.py](acestep/api/http/release_task_models.py)
- [acestep/api/http/release_task_models_test.py](acestep/api/http/release_task_models_test.py)
- [acestep/api/http/release_task_param_parser.py](acestep/api/http/release_task_param_parser.py)
- [acestep/api/http/release_task_param_parser_test.py](acestep/api/http/release_task_param_parser_test.py)
- [acestep/api/http/release_task_request_builder.py](acestep/api/http/release_task_request_builder.py)
- [acestep/api/http/release_task_request_builder_test.py](acestep/api/http/release_task_request_builder_test.py)
- [acestep/api/http/sample_format_routes.py](acestep/api/http/sample_format_routes.py)
- [acestep/api/http/sample_format_routes_http_test.py](acestep/api/http/sample_format_routes_http_test.py)
- [acestep/api/http/sample_format_routes_test.py](acestep/api/http/sample_format_routes_test.py)
- [acestep/api/job_analysis_runtime.py](acestep/api/job_analysis_runtime.py)
- [acestep/api/job_analysis_runtime_test.py](acestep/api/job_analysis_runtime_test.py)
- [acestep/api/jobs/local_cache_updates.py](acestep/api/jobs/local_cache_updates.py)
- [acestep/api/jobs/local_cache_updates_test.py](acestep/api/jobs/local_cache_updates_test.py)
- [acestep/api/route_setup.py](acestep/api/route_setup.py)
- [acestep/api/route_setup_test.py](acestep/api/route_setup_test.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/conditioning_text.py](acestep/core/generation/handler/conditioning_text.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/ui/gradio/api/api_routes_resource_test.py](acestep/ui/gradio/api/api_routes_resource_test.py)
- [uv.lock](uv.lock)

</details>



This page provides detailed documentation for all REST API endpoints in the ACE-Step API Server. For information about API architecture and authentication setup, see [API Overview & Authentication](#4.2.1). For details about asynchronous job processing and result caching, see [Job Management & Queuing](#4.2.3).

The API Server exposes primary endpoints for music generation, result querying, LLM utilities, model management, and health monitoring. All endpoints accept JSON or form-encoded requests and return responses in a standardized wrapper format.

---

## Endpoint Overview

The API server provides two categories of endpoints: synchronous utilities and asynchronous generation tasks. The server utilizes a singleton `_JobStore` for tracking task state and a worker system for execution.

Title: API Server Architecture and Flow
```mermaid
graph TB
    subgraph "HTTP Endpoints"
        HEALTH["/health<br/>GET<br/>Health Check"]
        MODELS["/v1/models<br/>GET<br/>List Models"]
        AUDIO["/v1/audio<br/>GET<br/>Download File"]
        SAMPLE["/create_random_sample<br/>POST<br/>Generate Sample Params"]
        FORMAT["/format_input<br/>POST<br/>Enhance Caption/Lyrics"]
        RELEASE["/release_task<br/>POST<br/>Submit Generation Job"]
        QUERY["/query_result<br/>POST<br/>Check Job Status"]
    end
    
    subgraph "Synchronous Responses"
        HEALTH
        MODELS
        AUDIO
        SAMPLE
        FORMAT
    end
    
    subgraph "Asynchronous Job Queue"
        RELEASE --> QUEUE["asyncio.Queue"]
        QUERY --> STORE["_JobStore"]
        QUEUE --> WORKERS["start_worker_tasks"]
        WORKERS --> STORE
    end
    
    subgraph "Authentication"
        AUTH["verify_token_from_request"]
        RELEASE --> AUTH
        QUERY --> AUTH
        SAMPLE --> AUTH
        FORMAT --> AUTH
        MODELS --> AUTH
        AUDIO --> AUTH
    end
    
    subgraph "Backends"
        SAMPLE --> LLM["LLMHandler"]
        FORMAT --> LLM
        RELEASE --> DIT["AceStepHandler"]
        RELEASE --> LLM
    end
```

**Sources:** [acestep/api_server.py:1-14](), [acestep/api/route_setup.py:39-40](), [acestep/api/worker_runtime.py:52-52]()

---

## Standard Response Format

All endpoints return responses wrapped in a consistent structure defined by `_wrap_response()`:

| Field | Type | Description |
|-------|------|-------------|
| `data` | Any | Response payload (endpoint-specific) |
| `code` | int | HTTP status code (200 = success) |
| `error` | string\|null | Error message if request failed |
| `timestamp` | int | Unix timestamp in milliseconds |
| `extra` | null | Reserved for future use |

**Sources:** [acestep/api_server.py:120-128]()

---

## POST /release_task

Submit a music generation task to the asynchronous job queue. Returns immediately with a `task_id` that can be used to query results via `/query_result`.

### Request Model and Parameter Parsing

The endpoint uses `RequestParser` to resolve parameters from the request body, nested `param_obj` JSON, or `metas` dictionaries. It supports extensive aliasing defined in `PARAM_ALIASES` to ensure compatibility with various frontend naming conventions.

Title: Request Parameter Resolution Space
```mermaid
graph LR
    subgraph "Code Entity Space"
        REQ_BODY["HTTP Body"]
        P_PARSER["RequestParser"]
        P_ALIASES["PARAM_ALIASES"]
        G_REQ["GenerateMusicRequest"]
    end

    subgraph "Natural Language Space"
        L_PROMPT["'prompt' / 'caption'"]
        L_DUR["'duration' / 'audio_duration'"]
        L_MODEL["'model' / 'dit_model'"]
    end

    REQ_BODY --> P_PARSER
    P_PARSER -- "looks up" --> P_ALIASES
    P_ALIASES -- "maps" --> L_PROMPT
    P_ALIASES -- "maps" --> L_DUR
    P_ALIASES -- "maps" --> L_MODEL
    P_PARSER -- "populates" --> G_REQ
```

**Sources:** [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_request_builder.py:8-104]()

### Core Parameters

The `GenerateMusicRequest` model defines the schema for this endpoint. Note that `vocal_language` defaults to `"en"` and `inference_steps` defaults to `8`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | `""` | Text description of music style. Aliases: `caption` |
| `lyrics` | string | `""` | Lyric text with structure tags |
| `thinking` | boolean | `false` | Use 5Hz LM to generate audio codes (planner mode) |
| `sample_mode` | boolean | `false` | Auto-generate all inputs via LLM |
| `task_type` | string | `"text2music"` | Task: `"text2music"`, `"cover"`, `"repaint"`, `"lego"`, etc. |
| `instruction` | string | `DEFAULT_DIT_INSTRUCTION` | Task instruction prompt. |
| `audio_duration` | float | `None` | Target length in seconds. |
| `lm_backend` | string | `"vllm"` | Backend for LM generation (`vllm`, `pt`, or `mlx`). |

**Sources:** [acestep/api/http/release_task_models.py:12-126](), [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_request_builder.py:55-87]()

### Audio and Path Validation

For tasks involving reference audio (`reference_audio_path`) or source audio (`src_audio_path`), the server validates paths to prevent traversal attacks via `validate_audio_path`. Uploaded files are persisted to a temporary location using `save_upload_to_temp`.

**Sources:** [acestep/api/http/release_task_audio_paths.py:14-47](), [acestep/api/http/release_task_audio_paths.py:49-93]()

---

## POST /query_result

Batch query the status and results of multiple tasks.

### Response Structure

The response contains a list of job statuses. If a job is successful, the `result` field contains the final payload including generated audio metadata. The `_JobStore` manages the lifecycle and cleanup of these records based on `JOB_STORE_MAX_AGE_SECONDS`.

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | string | Task identifier |
| `status` | string | `"queued"`, `"running"`, `"succeeded"`, `"failed"` |
| `queue_position` | int | Position in queue (0 = running) |
| `result` | dict\|null | Result payload including audio URLs |

**Sources:** [acestep/api_server.py:37-39](), [acestep/api/http/query_result_route.py:1-50](), [acestep/api_server.py:113-113]()

---

## POST /create_random_sample

Generates random music parameters (caption, lyrics, metadata) to help users explore styles.

- **Simple Mode:** Loads a random JSON from the `examples/simple_mode/` directory using `_load_all_examples`.
- **Custom Mode:** Uses the `LLMHandler` to generate a dynamic sample based on a `sample_query`.

**Sources:** [acestep/api_server.py:139-158](), [acestep/api/http/sample_format_routes.py:1-60]()

---

## POST /format_input

Uses the `LLMHandler` to enhance raw user inputs. It applies `format_sample` logic to expand descriptions, detect language, and suggest musical metadata (BPM, Key). During this phase, `LLMHandler` forces `cfg_scale` to `1.0` to ensure Chain-of-Thought reasoning is not distorted.

Title: Input Formatting Logic Flow
```mermaid
graph TB
    subgraph "LLMHandler Logic"
        LLM_H["LLMHandler"]
        CP["MetadataConstrainedLogitsProcessor"]
        FSM["FSM State Machine"]
    end

    subgraph "Processing Steps"
        COT["Chain-of-Thought Reasoning"]
        META["Metadata Inference (BPM/Key)"]
        LYRIC["Lyric Structure Enhancement"]
    end

    LLM_H --> COT
    COT -- "constrained by" --> CP
    CP -- "tracks" --> FSM
    COT --> META
    COT --> LYRIC
```

**Sources:** [acestep/llm_inference.py:48-74](), [acestep/inference.py:96-97](), [acestep/api/http/sample_format_routes.py:62-90](), [acestep/llm_inference_cfg_fixes_test.py:78-88]()

---

## GET /v1/models

Lists available DiT models. The server can be configured with multiple handlers to serve different model variants (e.g., Turbo vs Base). It returns names resolved by `_get_model_name`.

**Sources:** [acestep/api/job_model_selection.py:15-44](), [acestep/api_server.py:55-55]()

---

## GET /v1/audio

Downloads generated audio files.
- Validates that the requested path is within the allowed temporary audio directory via `validate_audio_path`.
- Returns the file with appropriate media headers using `_path_to_audio_url` logic for path mapping.

**Sources:** [acestep/api/http/audio_route.py:1-39](), [acestep/api_server.py:200-202]()

---

## Utility Endpoints

### GET /health
Returns basic service status and version information.

**Sources:** [acestep/api_server.py:10-10]()

### Training Preset Management
The API supports switching the runtime to a training-safe preset via `switch_to_training_preset`, which re-initializes the service with quantization disabled to ensure weight compatibility for LoRA/SFT training.

**Sources:** [acestep/core/generation/handler/training_preset.py:9-41]()

---

