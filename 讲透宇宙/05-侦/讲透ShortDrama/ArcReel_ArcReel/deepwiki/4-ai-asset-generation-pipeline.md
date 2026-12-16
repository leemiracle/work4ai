<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 4 AI Asset Generation Pipeline · fetched 2026-11-12 -->

# AI Asset Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/23c60be146cc_retire_cancelling_task_status.py
- docs/adr/0006-cancel-only-queued-tasks.md
- lib/generation/generation_worker.py
- lib/generation/restart_recovery.py
- lib/generation/video_resume.py
- server/routers/characters.py
- server/routers/generate.py
- server/routers/versions.py
- tests/integration/lib/db/migrations/test_alembic_retire_cancelling_task_status.py
- tests/integration/lib/generation/conftest.py
- tests/integration/lib/generation/test_generation_worker_module.py

</details>



The AI Asset Generation Pipeline is the core media synthesis engine of ArcReel, transforming textual scripts, prompts, and assets into synchronized visual and audio media. It implements an asynchronous, lease-based queuing architecture to decouple long-running API calls (such as video synthesis) from the synchronous FastAPI delivery layer. 

### High-Level Flow
1. **Request Entry**: Users or agents trigger media creation via API endpoints in `server/routers/generate.py` [server/routers/generate.py:108-115]().
2. **Admission & Enqueueing**: Requests pass admission checks and are persisted in the SQLite/PostgreSQL database via `GenerationQueue` [lib/generation/generation_queue.py:27-28]().
3. **Concurrency & Execution**: The background `GenerationWorker` claims tasks according to provider capacity lanes and executes them via `server/services/tasks/` [lib/generation/generation_worker.py:66-72]().
4. **Backend Dispatch**: Media backends (`lib/backends/`) interact with external AI providers or local runtimes (e.g., ComfyUI) to render assets.
5. **Versioning & Persistence**: Artifacts are validated, saved to disk, tracked by `VersionManager`, and broadcast to clients via Server-Sent Events (SSE) [server/routers/versions.py:67-70]().

## Pipeline Architecture

The following diagrams illustrate the mapping from user actions in the frontend to underlying code entities, as well as the task execution lifecycle.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    User[""User (Web UI)""] -- "Trigger Generation" --> Router[""server/routers/generate.py:router""]
    Router -- "Enqueue Task" --> Queue[""lib/generation/generation_queue.py:GenerationQueue""]
    
    subgraph "Background Processing"
        Worker[""lib/generation/generation_worker.py:GenerationWorker""] -- "claim_next_task()" --> Queue
        Worker -- "Execute Task" --> TaskRunner[""server/services/tasks/""]
        TaskRunner -- "Invoke Backend" --> Backend[""lib/backends/""]
    end

    Backend -- "API Call / Polling" --> Provider[""External AI Provider / ComfyUI""]
    Provider -- "Stream / File Result" --> Backend
    Backend -- "Persist & Version" --> Disk[""projects/{name}/videos/""]
```
Sources: [server/routers/generate.py:108-184](), [lib/generation/generation_worker.py:66-72]()

### Data Flow and Task Lifecycle
```mermaid
graph LR
    subgraph "Request Phase"
        REQ[""API Request""] --> VAL[""Admission & Validation""]
        VAL --> ENQ[""lib/generation/generation_queue.py:enqueue_task""]
    end

    subgraph "Queue State"
        ENQ --> DB_TASK[("lib/db/models/task.py:Task (queued)")]
    end

    subgraph "Worker Phase"
        DB_TASK --> CLAIM[""Capacity & Slot Check""]
        CLAIM --> EXEC[""Task Execution""]
        EXEC --> SUCCESS[""mark_task_succeeded""]
        EXEC --> FAIL[""mark_task_failed""]
    end
```
Sources: [lib/generation/generation_worker.py:120-142](), [lib/db/models/task.py:1-40]()

## Generation Queue and Worker

ArcReel features an in-house, lease-based task queue designed to manage provider concurrency limits safely. The `GenerationWorker` coordinates background execution across independent capacity lanes for images, videos, and audio [lib/generation/generation_worker.py:120-158]().

* **Concurrency Lanes & Capacity Table**: The `CapacityTable` tracks concurrency limits per provider and media type, preventing overload on limited hardware or rate-limited APIs [lib/generation/generation_worker.py:120-142]().
* **Restart Recovery**: Upon process restart, `RestartRecovery` scans for orphaned running tasks, safely abandoning unrecoverable states or dispatching video tasks to `VideoResumeRunner` using persisted `provider_job` identifiers [lib/generation/restart_recovery.py:45-77]().
* **Cancel Semantics**: Cancellation is strictly restricted to queued tasks. Per [docs/adr/0006-cancel-only-queued-tasks.md](), running tasks cannot be cancelled to protect against wasted billing and partial state corruption [docs/adr/0006-cancel-only-queued-tasks.md:5-9]().

For details, see [Generation Queue and Worker](#4.1).

Sources: [lib/generation/generation_worker.py:120-158](), [lib/generation/restart_recovery.py:45-77](), [docs/adr/0006-cancel-only-queued-tasks.md:1-39]()

## Generation Task Execution

The execution layer in `server/services/tasks/` orchestrates individual task types, including storyboards, videos, assets (characters, scenes, props, products), grids, reference videos, and narration audio.

* **Task Context**: Resolves unified single resolutions and collects required reference images or style weights via `generation_context` [server/routers/generate.py:64-68]().
* **Artifact Persistence**: Validates output integrity, writes files to project storage paths, generates thumbnails, and emits SSE notifications to update the React frontend state.
* **Admission & Cost Estimation**: Integrates with admission services and pricing ledgers to ensure budget compliance prior to dispatching expensive generation requests [server/routers/generate.py:61-62]().

For details, see [Generation Task Execution](#4.2).

Sources: [server/routers/generate.py:61-68](), [server/routers/versions.py:35-44]()

## Media Backends

Communication with AI providers is abstracted through underlying backend protocols in `lib/backends/` (`TextBackend`, `ImageBackend`, `VideoBackend`, `AudioBackend`).

* **Backend Assembly**: The `backend_assembly` module dynamically resolves provider credentials, endpoint specifications, and capability requirements at runtime.
* **Concrete Providers**: Implements integrations for Gemini/Veo, Volcengine Ark, Grok, OpenAI, DashScope TTS, and ComfyUI nodes.
* **Download Guards**: Protects against incomplete file downloads and network timeouts during heavy media transfers.

For details, see [Media Backends](#4.3).

Sources: [lib/generation/generation_worker.py:31-41]()

## Grid Storyboards and Image Editing

The grid pipeline (宫格图) allows batch generation and editing of multiple storyboard frames in a single unified image composite.

* **Grid Templates & Tools**: `server/media_tools/grid.py` manages grid prompt structures, slicing composite images into individual storyboard assets.
* **Canvas Integration**: Supports grid-to-video canvas workflows, interactive `GridPreviewPanel` inspection, image editing tasks, and precise end-frame selection.

For details, see [Grid Storyboards and Image Editing](#4.4).

Sources: [server/routers/versions.py:34-41]()

## Speech, Narration Audio, and Composition

Audio generation and video post-production composition are handled via `lib/speech/`.

* **Narration Delivery Modes**: Supports character voice configuration, speech rate adjustment, and narration delivery modes (TTS vs post-production) routed through the generation queue.
* **Composition**: Uses the `compose-video` FFmpeg skill to merge visual assets and generated narration audio into final deliverable video files.

For details, see [Speech, Narration Audio, and Composition](#4.5).

Sources: [server/routers/generate.py:46-57]()

## Usage Tracking, Billing, and Versioning

Comprehensive accounting and artifact version control protect against accidental data loss and uncontrolled spending.

* **Accounting & Ledger**: Tracks every API invocation via `ApiCall` records and `lib/billing` declarative model pricing with multi-currency support [tests/integration/lib/generation/test_generation_worker_module.py:8-15]().
* **Version Management**: The `VersionManager` enables time-machine rollbacks for all generated media resources, keeping immutable history of assets [server/routers/versions.py:25-70]().

For details, see [Usage Tracking, Billing, and Versioning](#4.6).

Sources: [server/routers/versions.py:17-70](), [tests/integration/lib/generation/test_generation_worker_module.py:8-15]()

---

