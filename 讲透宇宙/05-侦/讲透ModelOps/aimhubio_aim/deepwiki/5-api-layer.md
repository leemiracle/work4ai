<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 5 API Layer · fetched 2026-11-28 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/storage/__init__.py](aim/cli/storage/__init__.py)
- [aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py](aim/storage/migrations/versions/fbfe5c4702fb_soft_delete.py)
- [aim/storage/union.pyx](aim/storage/union.pyx)
- [aim/web/api/__init__.py](aim/web/api/__init__.py)
- [aim/web/api/experiments/pydantic_models.py](aim/web/api/experiments/pydantic_models.py)
- [aim/web/api/experiments/views.py](aim/web/api/experiments/views.py)
- [aim/web/api/projects/pydantic_models.py](aim/web/api/projects/pydantic_models.py)
- [aim/web/api/projects/views.py](aim/web/api/projects/views.py)
- [aim/web/api/runs/object_views.py](aim/web/api/runs/object_views.py)
- [aim/web/api/runs/pydantic_models.py](aim/web/api/runs/pydantic_models.py)
- [aim/web/api/runs/utils.py](aim/web/api/runs/utils.py)
- [aim/web/api/runs/views.py](aim/web/api/runs/views.py)
- [aim/web/api/tags/pydantic_models.py](aim/web/api/tags/pydantic_models.py)
- [aim/web/api/tags/views.py](aim/web/api/tags/views.py)
- [aim/web/ui/src/App.tsx](aim/web/ui/src/App.tsx)
- [aim/web/ui/src/types/services/models/projects/projectsModel.d.ts](aim/web/ui/src/types/services/models/projects/projectsModel.d.ts)
- [docs/source/understanding/metric_step_hashing.md](docs/source/understanding/metric_step_hashing.md)
- [tests/api/test_run_api.py](tests/api/test_run_api.py)
- [tests/api/test_structured_data_api.py](tests/api/test_structured_data_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This page describes the structure of the Aim web API: how the FastAPI application is constructed, how routers are registered, the binary streaming response pattern used for large datasets, and the read-only mode guard. It is the entry point for the API section of this wiki.

For details on specific router groups, see:
- [Runs API](#5.1) — metric search, run info, CRUD, logs
- [Objects API](#5.2) — images, texts, audios, distributions, figures
- [Projects and Tags API](#5.3) — project info, tags, experiments

---

## Application Entry Point

The API server is a standard FastAPI ASGI application constructed by the `create_app` function in [aim/web/api/__init__.py]().

The function builds two nested FastAPI instances:

- **outer `app`**: handles CORS, mounts the inner API app and the static file app
- **inner `api_app`**: hosts all `/api/...` routes; has its own middleware stack and exception handlers

**Diagram: FastAPI Application Structure**

```mermaid
graph TD
    subgraph "outer app (FastAPI)"
        CORS["CORSMiddleware\nallow_origins=['*']"]
        subgraph "api_app mounted at /api"
            GZIP["GZipMiddleware\ncompresslevel=1"]
            CLEANUP["ResourceCleanupMiddleware"]
            EXC1["http_exception_handler"]
            EXC2["fallback_exception_handler"]
            subgraph "Routers"
                R1["/runs — runs_router"]
                R2["/projects — projects_router"]
                R3["/tags — tags_router"]
                R4["/experiments — experiment_router"]
                R5["/apps — dashboard_apps_router"]
                R6["/dashboards — dashboards_router"]
                R7["/reports — reports_router"]
            end
        end
        subgraph "static_files_app mounted at /"
            STATIC["statics_router"]
        end
    end
```

Sources: [aim/web/api/__init__.py:14-67]()

---

## Router Registration

Each router module defines an `APIRouter` instance and registers endpoint functions on it. The `create_app` function calls `add_api_routes()` (which registers media-type endpoints onto `runs_router`) and then includes each router with its URL prefix.

| Router variable | Module | URL prefix |
|---|---|---|
| `runs_router` | `aim/web/api/runs/views.py` | `/api/runs` |
| `projects_router` | `aim/web/api/projects/views.py` | `/api/projects` |
| `tags_router` | `aim/web/api/tags/views.py` | `/api/tags` |
| `experiment_router` | `aim/web/api/experiments/views.py` | `/api/experiments` |
| `dashboard_apps_router` | `aim/web/api/dashboard_apps/views.py` | `/api/apps` |
| `dashboards_router` | `aim/web/api/dashboards/views.py` | `/api/dashboards` |
| `reports_router` | `aim/web/api/reports/views.py` | `/api/reports` |

The `add_api_routes()` function in [aim/web/api/runs/views.py:372-377]() calls `register_endpoints` on five `CustomObjectApiConfig` subclasses, which dynamically mount media-type search, batch, and blob endpoints onto `runs_router`:

```
ImageApiConfig.register_endpoints(runs_router)
TextApiConfig.register_endpoints(runs_router)
DistributionApiConfig.register_endpoints(runs_router)
AudioApiConfig.register_endpoints(runs_router)
FigureApiConfig.register_endpoints(runs_router)
```

Sources: [aim/web/api/__init__.py:49-57](), [aim/web/api/runs/views.py:372-377]()

---

## Middleware Stack

**Diagram: Request Processing Pipeline**

```mermaid
sequenceDiagram
    participant "Client (Browser/UI)"
    participant "CORSMiddleware"
    participant "GZipMiddleware"
    participant "ResourceCleanupMiddleware"
    participant "Route handler"
    participant "Storage (RocksDB/SQLite)"

    "Client (Browser/UI)" ->> "CORSMiddleware": HTTP request
    "CORSMiddleware" ->> "GZipMiddleware": forward
    "GZipMiddleware" ->> "ResourceCleanupMiddleware": forward
    "ResourceCleanupMiddleware" ->> "Route handler": forward
    "Route handler" ->> "Storage (RocksDB/SQLite)": read data
    "Storage (RocksDB/SQLite)" -->> "Route handler": data
    "Route handler" -->> "ResourceCleanupMiddleware": StreamingResponse or JSONResponse
    "ResourceCleanupMiddleware" -->> "GZipMiddleware": cleanup resources after response
    "GZipMiddleware" -->> "Client (Browser/UI)": compressed response
```

`GZipMiddleware` is applied at `compresslevel=1` to balance compression speed against CPU cost. `ResourceCleanupMiddleware` ensures that any database session or repository handle opened during request processing is released after the response is fully sent — this is especially important for streaming responses, which may hold resources open for the full duration of the stream.

Sources: [aim/web/api/__init__.py:38-42]()

---

## Streaming Response Pattern

Endpoints that return potentially large datasets (metric search, run search, media search, active runs, logs) use FastAPI's `StreamingResponse` with an async generator. Rather than waiting for all data to be assembled, each item is encoded and yielded as it is produced.

### Wire Format

The `collect_streamable_data` function in [aim/web/api/runs/utils.py:156-158]() defines the binary framing format. Each key-value pair is written as:

```
[4-byte unsigned int: key length][key bytes][4-byte unsigned int: value length][value bytes]
```

The UI side decodes this stream chunk by chunk. The `decode_encoded_tree_stream` helper in [tests/utils.py:19-53]() illustrates the decoding logic and is used in tests.

Actual data encoding is handled by `encode_tree` (from `aim.storage.treeutils`), which serializes Python dicts into the `(bytes_key, bytes_value)` pairs consumed by `collect_streamable_data`.

### Async Generator Structure

**Diagram: Streaming Response Data Flow**

```mermaid
graph TD
    H["Route handler\ne.g. run_metric_search_api"]
    SC["StreamingResponse(streamer)"]
    G["async generator\ne.g. metric_search_result_streamer"]
    QSC["QuerySequenceCollection\nor QueryRunSequenceCollection"]
    E["encode_tree()"]
    C["collect_streamable_data()"]
    B["bytes chunk yielded to client"]

    H --> SC
    SC --> G
    G --> QSC
    QSC -->|"iter_runs()"| G
    G --> E
    E --> C
    C --> B
```

A representative async generator, `metric_search_result_streamer` in [aim/web/api/runs/utils.py:194-257](), iterates over a `SequenceCollection`, calls `await asyncio.sleep(ASYNC_SLEEP_INTERVAL)` between iterations to allow the event loop to remain responsive (see the reference comment at [aim/web/api/runs/utils.py:34-35]()), encodes each run's data with `encode_tree`, and yields the binary blob.

`ASYNC_SLEEP_INTERVAL` is set to `0.00001` to simulate cooperative async yielding, since storage reads are synchronous.

### Progress Reporting

All major streamers accept a `report_progress` boolean. When `True`, they periodically yield progress records keyed with a pattern like `progress_{n}`. Progress keys include a `PROGRESS_KEY_SUFFIX` — a 2000-character random string — to prevent HTTP/gzip buffering from delaying delivery of progress events to the client [aim/web/api/runs/utils.py:30-30]().

The reporting interval is controlled by `AIM_PROGRESS_REPORT_INTERVAL` from `aim.web.configs`.

Sources: [aim/web/api/runs/utils.py:156-158](), [aim/web/api/runs/utils.py:194-257](), [aim/web/api/runs/utils.py:260-304]()

---

## Read-Only Mode Guard

Write endpoints are decorated with `@check_read_only` from `aim.web.api.utils`. When the server is started in read-only mode, this decorator causes the endpoint to return an HTTP error before executing the handler body. Endpoints affected include:

- `PUT /{run_id}/` (update run properties)
- `DELETE /{run_id}/` (delete run)
- `POST /delete-batch/`
- `POST /archive-batch/`
- `DELETE /{exp_id}/` (delete experiment)
- `PUT /{exp_id}/` (update experiment)

Read-only endpoints (search, info retrieval, listing) are unaffected.

Sources: [aim/web/api/runs/views.py:184-184](), [aim/web/api/runs/views.py:228-228](), [aim/web/api/runs/views.py:240-240](), [aim/web/api/experiments/views.py:87-87]()

---

## Shared Utilities

### `get_project_repo()`

Most route handlers begin by calling `get_project_repo()` from [aim/web/api/runs/utils.py:440-442](), which instantiates a `Project`, verifies it exists (raising HTTP 404 otherwise), and returns `project.repo`. This provides a consistent read-only `Repo` handle for storage access.

### `get_run_or_404()`

[aim/web/api/runs/utils.py:38-46]() retrieves a `Run` by hash from the repo, raising HTTP 404 if it does not exist.

### `checked_query()`

[aim/web/api/runs/utils.py:445-462]() strips and validates an AimQL query string using `syntax_error_check`. If parsing fails, it raises HTTP 400 with structured error details (statement, line number, offset).

### `convert_nan_and_inf_to_str()`

[aim/web/api/runs/utils.py:57-70]() recursively walks a dict/list/value tree and replaces `float('nan')`, `float('inf')`, and `float('-inf')` with their string equivalents. This is applied to run info responses before JSON serialization, since JSON does not support these values natively.

### `numpy_to_encodable()`

[aim/web/api/runs/utils.py:115-128]() converts a NumPy array to a dict with `type`, `shape`, `dtype`, and `blob` fields, where `blob` contains the raw `float64` byte representation. This dict is what the UI decodes to reconstruct metric value arrays.

Sources: [aim/web/api/runs/utils.py:38-46](), [aim/web/api/runs/utils.py:57-70](), [aim/web/api/runs/utils.py:115-128](), [aim/web/api/runs/utils.py:440-470]()

---

## Pydantic Response Models

Each router module has a corresponding `pydantic_models.py` file that defines request and response shapes used for validation and OpenAPI schema generation.

| Module | Pydantic models file |
|---|---|
| `aim/web/api/runs/views.py` | `aim/web/api/runs/pydantic_models.py` |
| `aim/web/api/projects/views.py` | `aim/web/api/projects/pydantic_models.py` |
| `aim/web/api/tags/views.py` | `aim/web/api/tags/pydantic_models.py` |
| `aim/web/api/experiments/views.py` | `aim/web/api/experiments/pydantic_models.py` |

Key models from `aim/web/api/runs/pydantic_models.py`:

| Model | Purpose |
|---|---|
| `EncodedNumpyArray` | Represents a NumPy array transferred as raw bytes with type/shape metadata |
| `TraceFullView` | Full metric trace: values, iters, epochs, timestamps, x-axis alignment |
| `PropsView` | Run metadata: name, experiment, tags, times, archived status |
| `RunInfoOut` | Response body for `GET /{run_id}/info/` |
| `RunMetricSearchApiOut` | Streaming response model for metric search (documented type only) |
| `RunSearchApiOut` | Streaming response model for run search |
| `StructuredRunUpdateIn` | Request body for `PUT /{run_id}/` |
| `QuerySyntaxErrorOut` | Error response for invalid AimQL queries |
| `ObjectSearchRunView` | Response for media-type search endpoints |

Sources: [aim/web/api/runs/pydantic_models.py:1-240](), [aim/web/api/projects/pydantic_models.py:1-43](), [aim/web/api/tags/pydantic_models.py:1-46](), [aim/web/api/experiments/pydantic_models.py:1-51]()

---

## Object (Media) API Architecture

Media endpoints are not hard-coded in `views.py` — they are generated at startup by `CustomObjectApiConfig.register_endpoints()` in [aim/web/api/runs/object_views.py:44-124]().

**Diagram: CustomObjectApiConfig Class Hierarchy and Generated Routes**

```mermaid
graph TD
    BASE["CustomObjectApiConfig\nregister_endpoints(router)"]
    IMG["ImageApiConfig\nsequence_type=Images\nresolve_blobs=False"]
    TXT["TextApiConfig\nsequence_type=Texts\nresolve_blobs=True"]
    DIST["DistributionApiConfig\nsequence_type=Distributions\nresolve_blobs=True"]
    AUD["AudioApiConfig\nsequence_type=Audios\nresolve_blobs=False"]
    FIG["FigureApiConfig\nsequence_type=Figures\nresolve_blobs=True"]

    BASE --> IMG
    BASE --> TXT
    BASE --> DIST
    BASE --> AUD
    BASE --> FIG

    IMG -->|"registers"| R1["/search/images/\n/{run_id}/images/get-batch/\n/images/get-batch"]
    TXT -->|"registers"| R2["/search/texts/\n/{run_id}/texts/get-batch/"]
    DIST -->|"registers"| R3["/search/distributions/\n/{run_id}/distributions/get-batch/"]
    AUD -->|"registers"| R4["/search/audios/\n/{run_id}/audios/get-batch/\n/audios/get-batch"]
    FIG -->|"registers"| R5["/search/figures/\n/{run_id}/figures/get-batch/"]
```

When `resolve_blobs=False`, a separate `POST /{seq_name}/get-batch` endpoint is also registered for fetching raw blob data by URI via `get_blobs_batch`. When `resolve_blobs=True`, the blob bytes are inlined into the response directly.

Sources: [aim/web/api/runs/object_views.py:32-182]()

---

