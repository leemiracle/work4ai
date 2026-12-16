<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 6 Storage and Metadata · fetched 2026-11-19 -->

# Storage and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/client/core.py](metaflow/client/core.py)
- [metaflow/datastore/content_addressed_store.py](metaflow/datastore/content_addressed_store.py)
- [metaflow/datastore/datastore_set.py](metaflow/datastore/datastore_set.py)
- [metaflow/datastore/datastore_storage.py](metaflow/datastore/datastore_storage.py)
- [metaflow/datastore/flow_datastore.py](metaflow/datastore/flow_datastore.py)
- [metaflow/datastore/task_datastore.py](metaflow/datastore/task_datastore.py)
- [metaflow/metadata_provider/metadata.py](metaflow/metadata_provider/metadata.py)
- [metaflow/metaflow_environment.py](metaflow/metaflow_environment.py)
- [metaflow/metaflow_git.py](metaflow/metaflow_git.py)
- [metaflow/plugins/logs_cli.py](metaflow/plugins/logs_cli.py)
- [metaflow/plugins/metadata_providers/local.py](metaflow/plugins/metadata_providers/local.py)
- [metaflow/plugins/metadata_providers/service.py](metaflow/plugins/metadata_providers/service.py)
- [test/core/tests/runtime_dag.py](test/core/tests/runtime_dag.py)

</details>



This page provides an overview of Metaflow's data persistence systems: how artifacts are stored and retrieved, how run/task metadata is tracked, and how these systems are layered. It covers the datastore, content-addressed store, metadata provider abstraction, and the client-facing data access model.

For detailed documentation of sub-systems:
- Datastore internals (TaskDataStore, FlowDataStore, ContentAddressedStore): see [Datastore System](#6.1)
- S3/cloud storage and credential management: see [S3 Data Tools](#6.2)
- Metadata provider implementations: see [Metadata Providers](#6.3)
- Card visualization system: see [Card System](#6.4)

---

## Responsibilities

| Responsibility | Owner |
|---|---|
| Persisting Python artifacts (pickled objects) | `TaskDataStore` / `ContentAddressedStore` |
| Tracking run, step, task, and artifact records | `MetadataProvider` |
| Abstracting storage backend (local, S3, Azure, GCS) | `DataStoreStorage` |
| Client-side access to stored artifacts and metadata | `MetaflowObject` / `FileCache` |
| Visualizing task results and flow DAGs | Card system |

---

## Layered Architecture

**Datastore architecture diagram:**

```mermaid
graph TD
    FlowSpec["FlowSpec\n(user flow)"]
    MetaflowTask["MetaflowTask\n(task_datastore.py)"]
    FDS["FlowDataStore\n(flow_datastore.py)"]
    TDS["TaskDataStore\n(task_datastore.py)"]
    CAS["ContentAddressedStore\n(content_addressed_store.py)"]
    DSS["DataStoreStorage\n(datastore_storage.py)"]
    LocalStorage["LocalStorage\n(plugins/datastores/local_storage.py)"]
    S3Storage["S3Storage\n(plugins/datastores/s3_storage.py)"]
    MetaProvider["MetadataProvider\n(metadata_provider/metadata.py)"]
    LocalMeta["LocalMetadataProvider\n(plugins/metadata_providers/local.py)"]
    ServiceMeta["ServiceMetadataProvider\n(plugins/metadata_providers/service.py)"]
    ClientAPI["Client API\n(client/core.py)"]
    FileCache["FileCache\n(client/filecache.py)"]

    FlowSpec --> MetaflowTask
    MetaflowTask --> FDS
    FDS --> TDS
    FDS --> CAS
    TDS --> CAS
    CAS --> DSS
    DSS --> LocalStorage
    DSS --> S3Storage
    TDS --> MetaProvider
    MetaProvider --> LocalMeta
    MetaProvider --> ServiceMeta
    ClientAPI --> MetaProvider
    ClientAPI --> FileCache
    FileCache --> DSS
```

Sources: [metaflow/datastore/flow_datastore.py:1-80](), [metaflow/datastore/task_datastore.py:58-130](), [metaflow/datastore/content_addressed_store.py:11-40](), [metaflow/datastore/datastore_storage.py:26-45]()

---

## Datastore System

### FlowDataStore

`FlowDataStore` ([metaflow/datastore/flow_datastore.py:13-76]()) is the top-level object that ties together the storage backend, content-addressed store, and metadata provider for a given flow. It:

- Accepts a `storage_impl` (a `DataStoreStorage` subclass) and `ds_root` path.
- Creates a `ContentAddressedStore` at `<flow_name>/data/` within the root.
- Acts as a factory for `TaskDataStore` instances via `get_task_datastore` and `get_task_datastores`.

### TaskDataStore

`TaskDataStore` ([metaflow/datastore/task_datastore.py:58-250]()) is scoped to a single task attempt. It operates in one of three modes:

| Mode | Purpose |
|---|---|
| `"r"` | Read artifacts and metadata from a completed attempt |
| `"w"` | Write artifacts, metadata, and mark done |
| `"d"` | Destructive access (e.g., scrubbing logs) |

**File markers in the task path:**

| Constant | File name | Meaning |
|---|---|---|
| `METADATA_ATTEMPT_SUFFIX` | `<attempt>.attempt.json` | Attempt has started |
| `METADATA_DONE_SUFFIX` | `<attempt>.DONE.lock` | Attempt has completed |
| `METADATA_DATA_SUFFIX` | `<attempt>.data.json` | Artifact index (SHA keys + type info) |

When a task finishes, `TaskDataStore.done()` ([metaflow/datastore/task_datastore.py:658-710]()) writes `data.json` containing the artifact index and `DONE.lock`, then calls `MetadataProvider.register_metadata` and `register_data_artifacts`.

### ContentAddressedStore

`ContentAddressedStore` ([metaflow/datastore/content_addressed_store.py:11-40]()) stores blobs by their SHA1 hash. Key behaviors:

- **Deduplication**: if the hash of a blob already exists in the store, the upload is skipped.
- **Compression**: blobs are gzip-compressed using `_pack_v1` before storage; decompressed on load with `_unpack_v1`.
- **Raw mode**: callers can pass `raw=True` to `save_blobs` to store bytes directly (used for code packages).
- **Cache**: an optional `BlobCache` can be attached via `set_blob_cache` to avoid repeated loads.

Blob path format: `<prefix>/<sha[:2]>/<sha>` (two-character prefix for directory sharding).

### DataStoreStorage Interface

`DataStoreStorage` ([metaflow/datastore/datastore_storage.py:26-274]()) defines the abstract interface that all backends implement:

| Method | Description |
|---|---|
| `save_bytes(path_and_bytes_iter)` | Write objects to backing store |
| `load_bytes(keys)` | Fetch objects; returns a `CloseAfterUse` context |
| `list_content(paths)` | List directory-level contents |
| `is_file(paths)` | Check existence of objects |
| `size_file(path)` | Return byte size of an object |
| `info_file(path)` | Return existence and metadata dict |

**Artifact write/read flow:**

```mermaid
sequenceDiagram
    participant "MetaflowTask" as T
    participant "TaskDataStore" as TDS
    participant "ContentAddressedStore" as CAS
    participant "DataStoreStorage" as DSS

    T->>TDS: "save_artifacts(artifacts_iter)"
    TDS->>TDS: "pickle.dumps(obj) -> blob"
    TDS->>CAS: "save_blobs(blob_iter)"
    CAS->>CAS: "sha1(blob) -> key"
    CAS->>DSS: "save_bytes(path, gzip(blob))"
    TDS->>TDS: "_objects[name] = sha_key"
    T->>TDS: "done()"
    TDS->>DSS: "save data.json + DONE.lock"

    T->>TDS: "load_artifacts(names)"
    TDS->>CAS: "load_blobs(sha_keys)"
    CAS->>DSS: "load_bytes(paths)"
    CAS->>CAS: "gunzip -> blob"
    CAS-->>TDS: "(key, blob)"
    TDS->>TDS: "pickle.loads(blob)"
    TDS-->>T: "(name, object)"
```

Sources: [metaflow/datastore/task_datastore.py:327-442](), [metaflow/datastore/content_addressed_store.py:41-219]()

### TaskDataStoreSet

`TaskDataStoreSet` ([metaflow/datastore/datastore_set.py:15-63]()) supports prefetching artifacts for many tasks at once:

- Calls `flow_datastore.get_task_datastores` for a given run/steps combination.
- Optionally prefetches named artifacts into a shared `ImmutableBlobCache`, so common artifacts (e.g., parameters) are loaded only once.
- Provides `get_with_pathspec` and `get_with_pathspec_index` for fast lookup.

---

## Metadata System

The metadata system is orthogonal to the datastore: it tracks which objects (flows, runs, steps, tasks, artifacts) exist and associates them with tags, timestamps, and system info. It does **not** store the artifact blobs themselves.

### MetadataProvider Abstract Base

`MetadataProvider` ([metaflow/metadata_provider/metadata.py:78-740]()) defines the interface:

| Method | Description |
|---|---|
| `new_run_id(tags, sys_tags)` | Allocate and register a new run ID |
| `register_run_id(run_id, ...)` | Register an externally-assigned run ID |
| `new_task_id(run_id, step_name, ...)` | Allocate and register a new task ID |
| `register_task_id(...)` | Register an externally-assigned task ID |
| `register_data_artifacts(run_id, ..., artifacts)` | Record artifact SHA/location records |
| `register_metadata(run_id, ..., metadata)` | Record arbitrary key-value metadata for a task |
| `get_object(obj_type, sub_type, filters, attempt, *args)` | Query the metadata hierarchy |
| `mutate_user_tags_for_run(flow_id, run_id, ...)` | Add/remove user tags on a run |
| `start_task_heartbeat / start_run_heartbeat` | Initiate periodic heartbeat signals |

`DataArtifact` and `MetaDatum` are namedtuples defined at [metaflow/metadata_provider/metadata.py:13-15]() used to pass structured data to `register_*` methods.

`ObjectOrder` ([metaflow/metadata_provider/metadata.py:51-75]()) establishes the hierarchy used by `get_object`:

```
root → flow → run → step → task → artifact → metadata
```

### LocalMetadataProvider

`LocalMetadataProvider` ([metaflow/plugins/metadata_providers/local.py:19-631]()) persists metadata as JSON files under `.metaflow/` in the local filesystem.

- **Object records**: `_self.json` in each object's metadata directory.
- **Artifact records**: `<attempt>_artifact_<name>.json` files.
- **System metadata**: `sysmeta_<field>_<ts>.json` files.
- **Run IDs**: timestamp-based microsecond integers.
- **Tag mutation**: optimistic concurrency with up to 5 retries using `_persist_tags_for_run`.

### ServiceMetadataProvider

`ServiceMetadataProvider` ([metaflow/plugins/metadata_providers/service.py:36-580]()) sends all registration calls to a remote HTTP service at `METAFLOW_SERVICE_URL`.

- Uses a shared `requests.Session` with connection pooling (20 connections).
- `register_data_artifacts` and `register_metadata` issue POST requests to REST endpoints.
- Supports heartbeating via a sidecar process (`Sidecar("heartbeat")`).
- Implements optimistic retry with exponential backoff for tag mutations (up to 10 tries).
- Checks service version before using features like attempt-specific queries (`_supports_attempt_gets`) and tag mutation (`_supports_tag_mutation`).

**Metadata provider comparison:**

| Feature | LocalMetadataProvider | ServiceMetadataProvider |
|---|---|---|
| Storage | Local filesystem JSON files | Remote HTTP service |
| Run ID generation | Microsecond timestamp | Server-assigned integer |
| Heartbeats | No-op | Sidecar process |
| Tag mutation | Optimistic file-system CAS | HTTP PATCH with retry |
| Attempt-specific queries | Glob-based | Requires service ≥ 2.0.6 |

Sources: [metaflow/plugins/metadata_providers/local.py:19-130](), [metaflow/plugins/metadata_providers/service.py:36-200]()

---

## Metadata Registration Flow

**Metadata provider interaction at task completion:**

```mermaid
sequenceDiagram
    participant "MetaflowTask" as T
    participant "TaskDataStore.done()" as TDS
    participant "MetadataProvider" as MP
    participant "LocalMetadataProvider\nor ServiceMetadataProvider" as IMPL

    T->>TDS: "done()"
    TDS->>TDS: "write data.json + DONE.lock"
    TDS->>MP: "register_metadata([MetaDatum(attempt-done,...)])"
    MP->>IMPL: "_metadata_to_json -> POST or write sysmeta_*.json"
    TDS->>MP: "register_data_artifacts([DataArtifact(name, sha, ...)])"
    MP->>IMPL: "_artifacts_to_json -> POST or write <attempt>_artifact_*.json"
```

Sources: [metaflow/datastore/task_datastore.py:658-710](), [metaflow/metadata_provider/metadata.py:237-280]()

---

## Client-Side Data Access

The client API in `metaflow/client/core.py` provides a read-only view of stored data through the `MetaflowObject` hierarchy.

**Object hierarchy:**

```mermaid
graph TD
    Metaflow["Metaflow\n(root namespace)"]
    Flow["Flow\n_NAME='flow'"]
    Run["Run\n_NAME='run'"]
    Step["Step\n_NAME='step'"]
    Task["Task\n_NAME='task'"]
    DA["DataArtifact\n_NAME='artifact'"]
    Code["MetaflowCode\n(code package)"]
    Data["MetaflowData\n(artifact container)"]

    Metaflow --> Flow
    Flow --> Run
    Run --> Step
    Step --> Task
    Task --> DA
    Task --> Code
    Task --> Data
```

Each `MetaflowObject` holds a reference to a `MetadataProvider` instance (via `self._metaflow.metadata`) and resolves children by calling `metadata.get_object(obj_type, sub_type, ...)`.

**`DataArtifact.data`** ([metaflow/client/core.py:994-1036]()) resolves the artifact bytes by:
1. Reading the `location` and `sha` from the metadata record.
2. Calling `FileCache.get_artifact` (or `get_artifact_by_location` for legacy paths).
3. The `FileCache` routes through the appropriate `DataStoreStorage` to fetch raw bytes.
4. Bytes are deserialized with `pickle.loads`.

**`MetaflowCode`** ([metaflow/client/core.py:801-970]()) loads the code package tarball stored at a content-addressed path. It uses `FileCache.get_data` to retrieve the blob and exposes `.flowspec`, `.info`, `.tarball`, and `.extract()`.

### Namespace and Metadata Switching

The module-level functions in `client/core.py` manage global state:

| Function | Effect |
|---|---|
| `namespace(ns)` | Filter all client objects to those tagged with `ns` |
| `get_namespace()` | Return current namespace |
| `default_namespace()` | Reset to `resolve_identity()` (username) |
| `metadata(ms)` | Switch active `MetadataProvider` (e.g., `"local@/path"`, `"service@https://..."`) |
| `get_metadata()` | Return current provider description string |
| `default_metadata()` | Reset to the provider configured in `DEFAULT_METADATA` |

Sources: [metaflow/client/core.py:64-207](), [metaflow/client/core.py:973-1036]()

---

## Data Persistence Lifecycle

**Complete artifact persistence and retrieval lifecycle:**

```mermaid
flowchart LR
    subgraph "Write Path (task execution)"
        W1["FlowDataStore.get_task_datastore(mode='w')"]
        W2["TaskDataStore.init_task()\nwrites attempt.json"]
        W3["TaskDataStore.save_artifacts()\nCAS.save_blobs()"]
        W4["TaskDataStore.done()\nwrites data.json + DONE.lock\ncalls MetadataProvider"]
    end

    subgraph "Read Path (client API)"
        R1["MetadataProvider.get_object('artifact','self',...)"]
        R2["DataArtifact.data\nFileCache.get_artifact()"]
        R3["ContentAddressedStore.load_blobs()"]
        R4["pickle.loads(blob)"]
    end

    W1 --> W2 --> W3 --> W4
    R1 --> R2 --> R3 --> R4
```

Sources: [metaflow/datastore/task_datastore.py:251-710](), [metaflow/client/core.py:994-1036]()

---

## Configuration

Key configuration variables that affect storage and metadata behavior (from `metaflow/metaflow_config.py`):

| Config Variable | Purpose |
|---|---|
| `DEFAULT_METADATA` | Which metadata provider to use by default |
| `DATASTORE_LOCAL_DIR` | Local metadata directory name (`.metaflow`) |
| `SERVICE_URL` | Base URL for `ServiceMetadataProvider` |
| `SERVICE_HEADERS` | HTTP headers for metadata service requests |
| `SERVICE_RETRY_COUNT` | Number of HTTP retries |
| `MAX_ATTEMPTS` | Maximum task retry attempts tracked in datastore |

---

## Sub-System Pages

| Topic | Page |
|---|---|
| TaskDataStore, FlowDataStore, CAS, DataStoreStorage, S3Storage, LocalStorage | [Datastore System](#6.1) |
| S3 client, S3Object, parallel s3op, AWS credentials | [S3 Data Tools](#6.2) |
| MetadataProvider, LocalMetadataProvider, ServiceMetadataProvider | [Metadata Providers](#6.3) |
| Card system, MetaflowCard, CardDatastore, Svelte UI | [Card System](#6.4) |

---

