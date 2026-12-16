<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page Memory Bases · fetched 2026-11-19 -->

# Memory Bases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/base/langflow/api/v1/memories.py](src/backend/base/langflow/api/v1/memories.py)
- [src/backend/base/langflow/services/data_subjects/end_user_memory.py](src/backend/base/langflow/services/data_subjects/end_user_memory.py)
- [src/backend/base/langflow/services/database/models/memory_base/model.py](src/backend/base/langflow/services/database/models/memory_base/model.py)
- [src/backend/base/langflow/services/memory_base/document_builders.py](src/backend/base/langflow/services/memory_base/document_builders.py)
- [src/backend/base/langflow/services/memory_base/embedding_helpers.py](src/backend/base/langflow/services/memory_base/embedding_helpers.py)
- [src/backend/base/langflow/services/memory_base/ingestion.py](src/backend/base/langflow/services/memory_base/ingestion.py)
- [src/backend/base/langflow/services/memory_base/kb_path_helpers.py](src/backend/base/langflow/services/memory_base/kb_path_helpers.py)
- [src/backend/base/langflow/services/memory_base/service.py](src/backend/base/langflow/services/memory_base/service.py)
- [src/backend/base/langflow/services/memory_base/task.py](src/backend/base/langflow/services/memory_base/task.py)
- [src/backend/tests/unit/base/knowledge_bases/test_sqlite_application.py](src/backend/tests/unit/base/knowledge_bases/test_sqlite_application.py)
- [src/backend/tests/unit/components/llm_operations/test_batch_run_component.py](src/backend/tests/unit/components/llm_operations/test_batch_run_component.py)
- [src/backend/tests/unit/services/data_subjects/test_end_user_memory_erase.py](src/backend/tests/unit/services/data_subjects/test_end_user_memory_erase.py)
- [src/backend/tests/unit/services/jobs/test_run_keep_alive.py](src/backend/tests/unit/services/jobs/test_run_keep_alive.py)
- [src/backend/tests/unit/test_memory_base_null_text.py](src/backend/tests/unit/test_memory_base_null_text.py)
- [src/backend/tests/unit/test_memory_base_task.py](src/backend/tests/unit/test_memory_base_task.py)
- [src/backend/tests/unit/test_memory_bases.py](src/backend/tests/unit/test_memory_bases.py)
- [src/frontend/src/controllers/API/queries/memories/__tests__/memories-mutation-hooks-cache.test.ts](src/frontend/src/controllers/API/queries/memories/__tests__/memories-mutation-hooks-cache.test.ts)
- [src/frontend/src/controllers/API/queries/memories/mappers.ts](src/frontend/src/controllers/API/queries/memories/mappers.ts)
- [src/frontend/src/controllers/API/queries/memories/types.ts](src/frontend/src/controllers/API/queries/memories/types.ts)
- [src/lfx/src/lfx/base/models/model_remediation.py](src/lfx/src/lfx/base/models/model_remediation.py)
- [src/lfx/src/lfx/components/llm_operations/__init__.py](src/lfx/src/lfx/components/llm_operations/__init__.py)
- [src/lfx/src/lfx/components/llm_operations/batch_run.py](src/lfx/src/lfx/components/llm_operations/batch_run.py)
- [src/lfx/src/lfx/components/llm_operations/llm_selector.py](src/lfx/src/lfx/components/llm_operations/llm_selector.py)
- [src/lfx/src/lfx/components/llm_operations/structured_output.py](src/lfx/src/lfx/components/llm_operations/structured_output.py)
- [src/lfx/tests/unit/base/models/test_temperature_remediation.py](src/lfx/tests/unit/base/models/test_temperature_remediation.py)

</details>



## Purpose and scope

Memory Bases associate a flow and owner with a backing knowledge base used for conversational memory. This page covers the `MemoryBase` data model, session state, ingestion orchestration, embedding-provider selection, the background ingestion task, the `/memories` API, and the retrieval component. [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]() [src/backend/base/langflow/services/memory_base/service.py:1-12]() [src/backend/base/langflow/services/memory_base/task.py:1-20]() [src/backend/base/langflow/api/v1/memories.py:1-19]()

Sources: [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]() [src/backend/base/langflow/services/memory_base/service.py:1-12]() [src/backend/base/langflow/services/memory_base/task.py:1-20]() [src/backend/base/langflow/api/v1/memories.py:1-19]()

## MemoryBase data model

`MemoryBaseBase` contains the configurable memory properties: `name`, `flow_id`, `user_id`, `threshold`, `auto_capture`, `embedding_model`, and optional preprocessing settings. The `MemoryBase` table adds its UUID, `kb_name`, creation timestamp, and a cascading relationship to its sessions. A unique constraint on `(user_id, name)` enforces per-user name uniqueness. [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]()

`MemoryBaseCreate` accepts vector-store configuration and an optional embedding provider as create-time fields; its comments specify that these values are stored on the backing `knowledge_base` row rather than as columns on `memory_base`. Its validator restricts the declared backend type and requires `preproc_model` when preprocessing is enabled. If preprocessing is enabled without a kill phrase, the validator assigns `DEFAULT_KILL_PHRASE`. [src/backend/base/langflow/services/database/models/memory_base/model.py:41-78]()

`MemoryBaseUpdate` exposes only `name`, `threshold`, and `auto_capture`. `MemoryBaseRead` adds backing-store and storage-state fields for API responses. [src/backend/base/langflow/services/database/models/memory_base/model.py:81-103]()

`MemoryBaseSession` tracks a session’s `cursor_id`, `total_processed`, `last_sync_at`, and `purge_pending` state. Its uniqueness constraint is on `(memory_base_id, session_id)`, and its foreign key cascades on Memory Base deletion. The read schema also includes `pending_count`. [src/backend/base/langflow/services/database/models/memory_base/model.py:105-149]()

Sources: [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]() [src/backend/base/langflow/services/database/models/memory_base/model.py:41-78]() [src/backend/base/langflow/services/database/models/memory_base/model.py:81-103]() [src/backend/base/langflow/services/database/models/memory_base/model.py:105-149]()

### Model and subsystem relationships

This diagram maps user-visible concepts to the code entities that represent them. [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]() [src/backend/base/langflow/services/database/models/memory_base/model.py:105-149]() [src/backend/base/langflow/services/memory_base/task.py:75-100]() [src/backend/base/langflow/api/v1/memories.py:56-56]()

```mermaid
graph TD
    UserConcept["Memory Base"] --> Model["MemoryBase"]
    UserConcept --> API["/memories"]
    Model --> Session["MemoryBaseSession"]
    Model --> KBName["kb_name"]
    Session --> Cursor["cursor_id"]
    Session --> Processed["total_processed"]
    API --> Router["router"]
    TaskConcept["Ingestion job"] --> Request["IngestionRequest"]
    Request --> Task["ingest_memory_task"]
    Request --> Session
    KBName --> StorageConcept["Backing knowledge base"]
```

Sources: [src/backend/base/langflow/services/database/models/memory_base/model.py:10-38]() [src/backend/base/langflow/services/database/models/memory_base/model.py:105-149]() [src/backend/base/langflow/services/memory_base/task.py:75-100]() [src/backend/base/langflow/api/v1/memories.py:56-56]()

## Service responsibilities and provider validation

`MemoryBaseService` is organized around CRUD and session-state management; its module description places ingestion orchestration, knowledge-base path helpers, and embedding inference in separate modules. The service imports ingestion operations including `cancel_active_jobs`, `check_mismatch`, `on_flow_output`, `purge_session_data`, `regenerate`, and `trigger_ingestion`, and imports knowledge-base helpers for initialization, deletion, naming, and username resolution. [src/backend/base/langflow/services/memory_base/service.py:1-12]() [src/backend/base/langflow/services/memory_base/service.py:47-75]()

The service defines `PreprocessingValidationError` and `EmbeddingProviderValidationError`. `_infer_preprocessing_model_provider()` resolves a preprocessing provider from the model name and translates an unknown-model `ValueError` into `PreprocessingValidationError`. `_select_embedding_provider()` uses a supplied provider when available, canonicalizing it through the provider registry; otherwise it falls back to model-name inference. `_require_embedding_class()` rejects providers absent from `EMBEDDING_PROVIDER_CLASS_MAPPING`. [src/backend/base/langflow/services/memory_base/service.py:82-149]()

`infer_embedding_provider()` first attempts a unified-catalog lookup, then applies ordered model-name patterns. It strips an Ollama-style `:tag` suffix before fallback matching and uses `"OpenAI"` as its safe default. `infer_llm_provider()` uses the unified model catalog and raises `ValueError` when the model is absent. [src/backend/base/langflow/services/memory_base/embedding_helpers.py:10-35]() [src/backend/base/langflow/services/memory_base/embedding_helpers.py:38-100]()

Sources: [src/backend/base/langflow/services/memory_base/service.py:1-12]() [src/backend/base/langflow/services/memory_base/service.py:47-75]() [src/backend/base/langflow/services/memory_base/service.py:82-149]() [src/backend/base/langflow/services/memory_base/embedding_helpers.py:10-35]() [src/backend/base/langflow/services/memory_base/embedding_helpers.py:38-100]()

## Ingestion and embedding data flow

The ingestion task accepts an `IngestionRequest` containing the Memory Base, session, flow, backing KB name, owner and actor identities, embedding provider and model, cursor snapshot, job identifier, and job service. Optional preprocessing settings are included in the same request. [src/backend/base/langflow/services/memory_base/task.py:75-100]()

The task module documents the core ingestion guarantees: it does not advance the cursor before ingestion succeeds; failed work can retry from the last known-good position; and the live cursor is re-read after acquiring the session lock. It also states that the KB storage fence covers validated message reads, vector writes, and tracking commits, while preprocessing runs outside that fence and revalidates its snapshot. [src/backend/base/langflow/services/memory_base/task.py:1-20]()

For PostgreSQL, the task uses a session-level advisory lock keyed from `(memory_base_id, session_id)`. SQLite uses an in-process `asyncio.Lock` fallback. The PostgreSQL lock acquisition retries with backoff until the configured ingestion timeout is reached. [src/backend/base/langflow/services/memory_base/task.py:106-123]() [src/backend/base/langflow/services/memory_base/task.py:126-169]()

### Ingestion orchestration: concept-to-code map

This diagram bridges the ingestion concepts to the named functions and data structures in the subsystem. It represents the responsibilities described by the module documentation and request/locking definitions. [src/backend/base/langflow/services/memory_base/service.py:47-64]() [src/backend/base/langflow/services/memory_base/task.py:1-20]() [src/backend/base/langflow/services/memory_base/task.py:75-100]() [src/backend/base/langflow/services/memory_base/task.py:106-169]()

```mermaid
graph LR
    FlowOutput["Flow output"] --> on_flow_output["on_flow_output"]
    on_flow_output --> trigger_ingestion["trigger_ingestion"]
    trigger_ingestion --> Request["IngestionRequest"]
    Request --> ingest_memory_task["ingest_memory_task"]
    ingest_memory_task --> Lock["(memory_base_id, session_id) lock"]
    Lock --> LiveCursor["Live cursor re-read"]
    LiveCursor --> PendingMessages["Validated message reads"]
    PendingMessages --> Preprocessing["Optional preprocessing"]
    PendingMessages --> Documents["Document building"]
    Preprocessing --> Documents
    Documents --> KBWrite["KBIngestionHelper.write_documents_to_backend"]
    KBWrite --> Tracking["Ingestion tracking commits"]
    Tracking --> Cursor["Advance cursor after success"]
    ingest_memory_task --> on_flow_output_link["on_flow_output"]
```

Sources: [src/backend/base/langflow/services/memory_base/service.py:47-64]() [src/backend/base/langflow/services/memory_base/task.py:1-20]() [src/backend/base/langflow/services/memory_base/task.py:75-100]() [src/backend/base/langflow/services/memory_base/task.py:106-169]()

### Document construction and vector-store writes

`task.py` imports `build_documents_from_messages`, `build_preprocessed_document`, and `sync_kb_stats_to_record` from `document_builders.py`. The task module states that document building and KB metadata synchronization are separated into that module, and that vector writes use `KBIngestionHelper.write_documents_to_backend`, sharing batching and retry logic with KB file ingestion. [src/backend/base/langflow/services/memory_base/task.py:15-20]() [src/backend/base/langflow/services/memory_base/task.py:39-56]()

The configured knowledge-base backend is resolved from the `knowledge_base` row. The task module identifies SQLite, OpenSearch, and pgVector as backends using the same guarded interface. [src/backend/base/langflow/services/memory_base/task.py:15-18]()

Sources: [src/backend/base/langflow/services/memory_base/task.py:15-20]() [src/backend/base/langflow/services/memory_base/task.py:39-56]()

### Background-task safeguards

The task’s per-session lock prevents overlapping ingestion for the same Memory Base and session. In PostgreSQL, `_compute_advisory_key()` hashes the pair into a stable integer key; `_pg_advisory_lock()` retries until success or timeout, and `_pg_advisory_unlock()` releases the session-level lock. [src/backend/base/langflow/services/memory_base/task.py:106-169]()

Tests identify cursor atomicity, duplicate-job conflict handling, threshold-change deferral, and filesystem/vector-store mismatch detection as Memory Base behavior covered by unit tests. Task-focused tests additionally cover missing KB roots, pre-ingestion cancellation, zero-document early exit, cursor updates, and marking messages ingested. [src/backend/tests/unit/test_memory_bases.py:1-12]() [src/backend/tests/unit/test_memory_base_task.py:1-8]()

Sources: [src/backend/base/langflow/services/memory_base/task.py:106-169]() [src/backend/tests/unit/test_memory_bases.py:1-12]() [src/backend/tests/unit/test_memory_base_task.py:1-8]()

## Knowledge-base naming and provisioning

`sanitize_kb_name()` normalizes a supplied name into an ASCII-safe prefix and limits its length to leave room for the generated suffix. `hash_session_id()` returns a truncated SHA-256 hash for safe session-ID logging. [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:53-67]()

`initialize_kb()` skips connection probing for SQLite because SQLite initialization requires the KB identity assigned during record creation. It rejects the retired Chroma backend and probes other configured backends with `test_connection()`, translating unsuccessful connection checks into `BackendProvisioningError`. [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:89-123]()

`delete_kb_remote_collection()` resolves the owner’s KB record and delegates storage deletion to the storage runtime. `delete_kb()` is tolerant of an absent or unusable local storage root and validates the resolved path before deleting a local directory. [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:125-165]()

Sources: [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:53-67]() [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:89-123]() [src/backend/base/langflow/services/memory_base/kb_path_helpers.py:125-165]()

## `/memories` API

The router uses the `/memories` prefix. Its documented routes create, list, retrieve, update, and delete Memory Bases; list sessions and ingested messages; flush ingestion for a session; and regenerate ingestion. The module documents conflict responses for duplicate names and active ingestion jobs, a not-found response for inaccessible Memory Bases, and an unprocessable response when preprocessing is enabled without a preprocessing model. [src/backend/base/langflow/api/v1/memories.py:1-19]() [src/backend/base/langflow/api/v1/memories.py:56-56]()

The API’s `MessageReadResponse` is a slim message projection with message identity, timestamp, sender, session, text, content blocks, ingestion job ID, and ingestion timestamp. `FlushRequest` carries a `session_id`; `RegenerateResponse` carries job IDs. [src/backend/base/langflow/api/v1/memories.py:64-94]()

`_get_memory_base_for_action()` first attempts an owner-scoped lookup. When authorization supports cross-user fetching, it can fetch by ID and then checks the requested knowledge-base permission against the Memory Base’s owner and KB name. Authorization denials are converted to a not-found response. For ingestion actions, it also checks backing storage availability and rejects records that are not ready or use the retired Chroma backend. [src/backend/base/langflow/api/v1/memories.py:96-134]()

`_storage_availability()` performs an owner-aware query for the KB records associated with a response and enriches each read model with storage state, storage KB ID, and active migration ID. If no corresponding record exists, it marks the item as needing attention. [src/backend/base/langflow/api/v1/memories.py:142-164]()

### Routes and implementation entities

The diagram maps route names to the router and response/request types defined in the API module. [src/backend/base/langflow/api/v1/memories.py:1-19]() [src/backend/base/langflow/api/v1/memories.py:56-94]()

```mermaid
graph TD
    Router["router: /memories"] --> Create["POST /memories"]
    Router --> List["GET /memories"]
    Router --> Get["GET /memories/{id}"]
    Router --> Sessions["GET /memories/{id}/sessions"]
    Router --> Messages["GET /memories/{id}/messages"]
    Router --> Update["PATCH /memories/{id}"]
    Router --> Delete["DELETE /memories/{id}"]
    Router --> Flush["POST /memories/{id}/flush"]
    Router --> Regenerate["POST /memories/{id}/regenerate"]
    Flush --> FlushRequest["FlushRequest"]
    Messages --> MessageResponse["MessageReadResponse"]
    Regenerate --> RegenerateResponse["RegenerateResponse"]
```

Sources: [src/backend/base/langflow/api/v1/memories.py:1-19]() [src/backend/base/langflow/api/v1/memories.py:56-94]()

Sources: [src/backend/base/langflow/api/v1/memories.py:1-19]() [src/backend/base/langflow/api/v1/memories.py:56-94]() [src/backend/base/langflow/api/v1/memories.py:96-134]() [src/backend/base/langflow/api/v1/memories.py:142-164]()

## Memory retrieval component

The `memory_retrieval.py` component is the flow-facing retrieval entry point for Memory Bases. Its implementation is separate from the backend ingestion task and is located in the LFX component package.

Sources:

## Tests and behavior coverage

`test_memory_bases.py` lists coverage for model defaults, CRUD, duplicate active-job conflicts, cursor atomicity, threshold-change deferral, storage mismatch detection, regeneration, API routes, and the ingestion task’s pending-message/document/cursor behavior. [src/backend/tests/unit/test_memory_bases.py:1-12]()

The task-focused test module lists coverage for early exits, content-block extraction, message-to-document building, cursor updates, and the database update shape used to mark messages ingested. [src/backend/tests/unit/test_memory_base_task.py:1-8]()

The legacy-null-text API tests verify that ingested messages with persisted `NULL` text can be listed, including when filtered by session. They also verify that only messages with `MessageIngestionRecord` entries for the requested Memory Base are returned in the tested scenarios. [src/backend/tests/unit/test_memory_base_null_text.py:1-22]() [src/backend/tests/unit/test_memory_base_null_text.py:61-103]()

Sources: [src/backend/tests/unit/test_memory_bases.py:1-12]() [src/backend/tests/unit/test_memory_base_task.py:1-8]() [src/backend/tests/unit/test_memory_base_null_text.py:1-22]() [src/backend/tests/unit/test_memory_base_null_text.py:61-103]()

---

