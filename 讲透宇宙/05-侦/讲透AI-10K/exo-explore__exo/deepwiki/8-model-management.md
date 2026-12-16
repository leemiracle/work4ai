<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 8 Model Management · fetched 2026-11-19 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/routes/downloads/+page.svelte](dashboard/src/routes/downloads/+page.svelte)
- [src/exo/download/coordinator.py](src/exo/download/coordinator.py)
- [src/exo/download/download_utils.py](src/exo/download/download_utils.py)
- [src/exo/shared/tests/test_apply/test_apply_node_download.py](src/exo/shared/tests/test_apply/test_apply_node_download.py)
- [src/exo/shared/tests/test_node_departure.py](src/exo/shared/tests/test_node_departure.py)
- [src/exo/shared/types/worker/downloads.py](src/exo/shared/types/worker/downloads.py)
- [src/exo/worker/tests/unittests/test_leaving_worker.py](src/exo/worker/tests/unittests/test_leaving_worker.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how EXO manages machine learning models throughout their lifecycle: discovery via Model Cards, downloading from the HuggingFace Hub using multi-tier storage, and coordinating shard distribution across cluster nodes. Model management bridges cluster-wide allocation decisions made by the Master and local execution managed by Worker nodes and their `DownloadCoordinator` instances.

For technical implementation details, refer to the following child pages:
- [Model Cards and Metadata](#8.1) — Covers `ModelCard` structures, TOML registries, validation tests, and custom model persistence.
- [Model Downloads from HuggingFace](#8.2) — Covers the `aiohttp` download pipeline, HTTP sessions, retries, manifests, SHA verification, progress tracking, and multi-tier storage configuration.
- [Shard Distribution and Download Coordination](#8.3) — Covers the `DownloadCoordinator` state machine, download statuses, `NodeDownloadProgress` events, offline mode, and dashboard utilities.

---

## Model Discovery and Metadata

EXO utilizes structured registry definitions to interpret model architectures, hardware constraints, and sharding parameters. Model definitions are encapsulated within `ModelCard` instances discovered across internal resource directories [src/exo/shared/models/model_cards.py](). 

Key metadata attributes tracked in model cards include layer counts for pipeline parallelism, tensor parallelism support flags, storage size requirements, and supported task types (such as text generation or image synthesis). Users can also register custom models by pointing to HuggingFace repository identifiers, which are persisted via card caches.

For details, see [Model Cards and Metadata](#8.1).

Sources: [src/exo/shared/models/model_cards.py:1-100]()

---

## Download Pipeline and Storage

Model downloading and local persistence are handled via utility modules that coordinate multi-tier storage configurations [src/exo/download/download_utils.py:1-24](). 

EXO supports environment variables to segregate writable download targets from read-only pre-cached directories (`EXO_MODELS_DIRS` and `EXO_MODELS_READ_ONLY_DIRS`). The download pipeline uses `aiohttp` to perform robust file retrieval featuring retry policies, manifest-based file resolution, and integrity checks [src/exo/download/download_utils.py:42-117]().

For details, see [Model Downloads from HuggingFace](#8.2).

Sources: [src/exo/download/download_utils.py:1-117](), [src/exo/download/store.py:1-50]()

---

## Shard Distribution and Download Coordination

Each worker node hosts a `DownloadCoordinator` that acts as the local controller for model downloads, executing a state machine per model (`idle` -> `running` -> `completed` / `failed`) [src/exo/download/coordinator.py:1-17]().

```mermaid
stateDiagram-v2
    direction "LR"
    [*] --> "Idle"
    "Idle" --> "Running" : "Start"
    "Running" --> "Completed" : "done"
    "Running" --> "Failed" : "error"
    "Failed" --> "Running" : "Start"
    "Running" --> "Idle" : "CancelOrDelete"
    "Completed" --> "Idle" : "CancelOrDelete"
```
Sources: [src/exo/download/coordinator.py:3-8]()

The coordinator processes asynchronous download commands (`StartDownload`, `CancelDownload`, `DeleteDownload`) and emits `NodeDownloadProgress` events to keep the cluster synchronized [src/exo/download/coordinator.py:45-62](), [src/exo/download/coordinator.py:138-162]().

For details, see [Shard Distribution and Download Coordination](#8.3).

Sources: [src/exo/download/coordinator.py:1-125](), [src/exo/shared/types/worker/downloads.py:9-50]()

---

## System Architecture: Model Management

### Model Management Architecture
This diagram maps conceptual model management layers to the underlying codebase entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Model Discovery"]
        Storage["Multi-Tier Storage"]
        Coordination["Download Coordination"]
    end

    subgraph "Code Entity Space"
        MC["ModelCard (model_cards.py)"]
        DU["download_utils.py"]
        DC["DownloadCoordinator (coordinator.py)"]
        DP["DownloadProgress (downloads.py)"]
    end

    Discovery --> MC
    Storage --> DU
    Coordination --> DC
    Coordination --> DP

    DC -- "tracks state via" --> DP
    DU -- "resolves paths for" --> DC
```
Sources: [src/exo/shared/models/model_cards.py](), [src/exo/download/download_utils.py](), [src/exo/download/coordinator.py](), [src/exo/shared/types/worker/downloads.py]()

---

