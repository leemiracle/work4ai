<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page File Operations · fetched 2026-11-16 -->

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/storage/storage.py](aios/storage/storage.py)
- [scripts/run_litellm.py](scripts/run_litellm.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)
- [tests/modules/agent_load/agent_load_api_test.py](tests/modules/agent_load/agent_load_api_test.py)
- [tests/modules/llm/llm_api_test.py](tests/modules/llm/llm_api_test.py)
- [tests/modules/storage/storage_api_test.py](tests/modules/storage/storage_api_test.py)

</details>



This page is a reference for all file operations exposed by the `LSFS` (Local Semantic File System) class in `aios/storage/filesystem/lsfs.py`. It covers the operation type strings used to invoke each function, their parameters, and their return values. For an architectural overview of LSFS internals — the watchdog observer, Redis version history, and vector DB indexing — see page [3.3.1](). For the `StorageManager` class that wraps LSFS and normalizes responses, see page [3.3]().

---

## Dispatch Model

All storage syscalls arrive at `LSFS.address_request` [aios/storage/filesystem/lsfs.py:189-266](), which reads `agent_request.query.operation_type` and routes to the appropriate method. The `StorageManager.address_request` wrapper [aios/storage/storage.py:20-41]() then normalizes the raw return value into a `StorageResponse` object.

**Operation dispatch table:**

| `operation_type` string | Dispatched method | Requires Redis | Requires Vector DB |
|---|---|---|---|
| `"mount"` | `sto_mount` | No | Yes |
| `"create_file"` | `sto_create_file` | No | Optional |
| `"create_dir"` | `sto_create_directory` | No | No |
| `"write"` | `sto_write` | No | No |
| `"retrieve"` | `sto_retrieve` | No | Yes |
| `"rollback"` | `sto_rollback` | Yes | No |
| `"share"` | `sto_share` | Yes | No |

Sources: [aios/storage/filesystem/lsfs.py:189-266](), [aios/storage/storage.py:20-41]()

---

**Operation dispatch flow:**

Title: LSFS Request Dispatch Flow
```mermaid
flowchart TD
    A["StorageSyscall\nagent_request"] --> B["StorageManager\n.address_request()"]
    B --> C["LSFS\n.address_request()"]
    C --> D{"operation_type"}
    D -- "mount" --> E["sto_mount()"]
    D -- "create_file" --> F["sto_create_file()"]
    D -- "create_dir" --> G["sto_create_directory()"]
    D -- "write" --> H["sto_write()"]
    D -- "retrieve" --> I["sto_retrieve()"]
    D -- "rollback" --> J["sto_rollback()"]
    D -- "share" --> K["sto_share()"]
    D -- "other" --> L["error string"]
    E & F & G & H & I & J & K & L --> M["result (str | list | dict)"]
    M --> N["StorageManager\nnormalize to str"]
    N --> O["StorageResponse\n(response_message, finished=True)"]
```

Sources: [aios/storage/filesystem/lsfs.py:189-266](), [aios/storage/storage.py:20-41]()

---

**Code entity map — method to dispatch key:**

Title: Syscall Key to Method Mapping
```mermaid
flowchart LR
    subgraph "LSFS methods (lsfs.py)"
        M1["sto_mount()"]
        M2["sto_create_file()"]
        M3["sto_create_directory()"]
        M4["sto_write()"]
        M5["sto_retrieve()"]
        M6["sto_rollback()"]
        M7["sto_share()"]
    end
    subgraph "operation_type string keys"
        K1["\"mount\""]
        K2["\"create_file\""]
        K3["\"create_dir\""]
        K4["\"write\""]
        K5["\"retrieve\""]
        K6["\"rollback\""]
        K7["\"share\""]
    end
    K1 --> M1
    K2 --> M2
    K3 --> M3
    K4 --> M4
    K5 --> M5
    K6 --> M6
    K7 --> M7
```

Sources: [aios/storage/filesystem/lsfs.py:189-266]()

---

## Parameter Extraction

Parameters for each operation are read from `agent_request.query.params`, a plain dictionary. The table below lists the param keys consumed by `address_request` for each operation type.

| `operation_type` | Param keys read | Notes |
|---|---|---|
| `"mount"` | `root` | Defaults to `self.root_dir` |
| `"create_file"` | `file_path` | Absolute or relative path |
| `"create_dir"` | `dir_path`, `dir_name` | Both may be provided |
| `"write"` | `file_name`, `file_path`, `content` | `file_path` takes precedence |
| `"retrieve"` | `query_text`, `k`, `keywords` | `k` defaults to `"3"` |
| `"rollback"` | `file_path`, `n`, `time` | `n` defaults to `"1"` |
| `"share"` | `file_path` | |

The `collection_name` for all operations is taken from `agent_request.agent_name` [aios/storage/filesystem/lsfs.py:190]().

Sources: [aios/storage/filesystem/lsfs.py:199-265]()

---

## Individual Operation Reference

### `sto_mount`

[aios/storage/filesystem/lsfs.py:300-310]()

Registers a directory with the vector database so its files can be semantically retrieved. It calls `vector_db.add_or_get_collection(collection_name)` to ensure the agent's collection exists, then `vector_db.build_database(root_dir)` to index all files under `root_dir`.

| Parameter | Type | Description |
|---|---|---|
| `collection_name` | `str` | The agent name, used as the vector DB collection identifier |
| `root_dir` | `str` | Filesystem path to mount and index |

**Returns:** A success string, e.g. `"File system mounted successfully for agent: <collection_name>"`, or an error string.

> **Note:** `build_database` skips files ending in `.DS_Store`, `.bin`, and `chroma.sqlite3` [aios/storage/filesystem/vector_db.py:39-40](). For ChromaDB it also short-circuits if `.bin` files are found, assuming the DB is already mounted [aios/storage/filesystem/vector_db.py:31-35]().

Sources: [aios/storage/filesystem/lsfs.py:300-310](), [aios/storage/filesystem/vector_db.py:28-54]()

---

### `sto_create_file`

[aios/storage/filesystem/lsfs.py:268-283]()

Creates an empty file on disk if it does not already exist. Optionally registers the new empty file in the vector database.

| Parameter | Type | Description |
|---|---|---|
| `file_name` | `str` | Filename used to construct path if `file_path` is `None` |
| `file_path` | `str` | Absolute path for the file; overrides `file_name` if provided |
| `collection_name` | `str` | Vector DB collection; defaults to `None` |

**Path resolution:** If `file_path` is `None`, the path is constructed as `os.path.join(self.root_dir, file_name)` [aios/storage/filesystem/lsfs.py:270]().

**Returns:**
- `"File has been created successfully at: <file_path>"` — file was new
- `"File already exists at: <file_path>"` — file already present
- `"Error creating file: <message>"` — on exception

Sources: [aios/storage/filesystem/lsfs.py:268-283]()

---

### `sto_create_directory`

[aios/storage/filesystem/lsfs.py:285-298]()

Creates a directory and all intermediate directories (`os.makedirs`) if the path does not exist.

| Parameter | Type | Description |
|---|---|---|
| `dir_name` | `str` | Directory name; used to build path if `dir_path` is `None` |
| `dir_path` | `str` | Absolute path; overrides `dir_name` if provided |
| `collection_name` | `str` | Unused in current implementation |

**Returns:**
- `"Directory has been created successfully at: <dir_path>"`
- `"Directory already exists at: <dir_path>"`
- `"Error creating directory: <message>"`

Sources: [aios/storage/filesystem/lsfs.py:285-298]()

---

### `sto_write`

[aios/storage/filesystem/lsfs.py:312-330]()

Writes a string to a file using a per-file `threading.Lock` to prevent concurrent write races.

| Parameter | Type | Description |
|---|---|---|
| `file_name` | `str` | Used to build path if `file_path` is `None` |
| `file_path` | `str` | Absolute path to the target file |
| `content` | `str` | String content to write (overwrites existing content) |
| `collection_name` | `str` | Currently unused in the write path |

**Lock behavior:** The method calls `self.get_file_lock(file_path)` [aios/storage/filesystem/lsfs.py:316]() which maintains a `dict` of per-path `threading.Lock` objects under a meta-lock (`self.locks_lock`) [aios/storage/filesystem/lsfs.py:79-83](). The lock acquisition has a 10-second timeout to prevent deadlocks [aios/storage/filesystem/lsfs.py:318]().

**Returns:**
- `"Content has been written to file: <file_path>"` — success
- `"Timeout waiting for lock on <file_path>"` — lock not acquired within 10 s
- `"Error writing to file: <message>"` — on exception

> **Important:** The write operation opens the file in `'w'` mode, which **truncates** the existing content [aios/storage/filesystem/lsfs.py:321](). There is no append mode.

Sources: [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:79-83]()

---

### `sto_retrieve`

[aios/storage/filesystem/lsfs.py:332-339]()

Performs a semantic similarity search against the vector database for the agent's collection.

| Parameter | Type | Description |
|---|---|---|
| `collection_name` | `str` | Vector DB collection to search (agent name) |
| `query_text` | `str` | The natural language query |
| `k` | `str` | Number of results to return; parsed as `int`; defaults to `"3"` |
| `keywords` | `str` | Optional; appended to `query_text` before search |

**Returns:** A `list` of result dicts. Each dict contains:

| Key | Description |
|---|---|
| `document_summary` | Up to 2000 characters of the matching document |
| `metadata` | Dict with `file_path`, `file_name`, `last_modified` |

Returns `[]` on error or when no documents match.

After returning from `LSFS`, `StorageManager.address_request` [aios/storage/storage.py:23-30]() converts an empty list to `"No documents found"` and a non-empty list to a JSON string.

Sources: [aios/storage/filesystem/lsfs.py:332-339](), [aios/storage/filesystem/vector_db.py:109-138](), [aios/storage/storage.py:23-30]()

---

### `sto_rollback`

[aios/storage/filesystem/lsfs.py:341-382]()

Restores a file to a previous version stored in Redis. Requires `self.use_redis = True` (set during `__init__` if the Redis ping succeeds [aios/storage/filesystem/lsfs.py:51-58]()).

| Parameter | Type | Description |
|---|---|---|
| `file_path` | `str` | Absolute path to the file to restore |
| `n` | `int` | Version index offset to roll back to; defaults to `1` |
| `time` | `str` | ISO-8601 datetime string; if provided, rolls back to the version closest to this time |

**Version lookup:**
- If `time` is provided: iterates all stored versions, computes `abs((version_time - target_time).total_seconds())`, picks the closest match [aios/storage/filesystem/lsfs.py:355-364]().
- If `time` is `None`: uses `n` directly as the Redis list index passed to `restore_version` [aios/storage/filesystem/lsfs.py:372]().

`restore_version` [aios/storage/filesystem/lsfs.py:156-187]() fetches `version_data` from Redis with `lindex(versions_key, version_index)`, writes `version_info['content']` back to disk.

**Returns:**
- `"Successfully rolled back the file: <file_path> to its previous <n> version"`
- `"Failed to roll back the file: <file_path> to its previous <n> version"`
- `"Redis is not enabled. Please make sure the redis server has been installed and running."` — when Redis is unavailable
- `"Error rolling back file: <message>"`

**Version key:** The Redis list key is derived from the file path hash `self.get_file_hash(file_path)` [aios/storage/filesystem/lsfs.py:150](). Each entry in the list is a JSON object with `content`, `timestamp`, `hash`, and `change_type` fields. The list is capped at `max_versions` (default 20) [aios/storage/filesystem/lsfs.py:121-122]().

Title: Rollback Operation Sequence
```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "sto_rollback()" as rollback
    participant "Redis" as redis
    participant "Filesystem" as fs
    agent ->> rollback: "file_path, n, time"
    rollback ->> redis: "lrange(sha256(file_path), 0, max)"
    redis -->> rollback: "[{content, timestamp, ...}, ...]"
    rollback ->> rollback: "select version index"
    rollback ->> redis: "lindex(sha256(file_path), version_index)"
    redis -->> rollback: "version_info JSON"
    rollback ->> fs: "open(file_path, 'w').write(content)"
    rollback -->> agent: "success/failure string"
```

Sources: [aios/storage/filesystem/lsfs.py:341-382](), [aios/storage/filesystem/lsfs.py:156-187](), [aios/storage/filesystem/lsfs.py:85-143]()

---

### `sto_share`

[aios/storage/filesystem/lsfs.py:440-467]()

Generates a publicly accessible URL for a file. Uses a per-file lock (10-second timeout) to safely read the file during link generation.

| Parameter | Type | Description |
|---|---|---|
| `file_path` | `str` | Absolute path to the file to share |
| `collection_name` | `str` | Unused in share logic |

**Internally calls `generate_share_link`** [aios/storage/filesystem/lsfs.py:384-438](), which:

1. Checks Redis for an existing unexpired share link using key `share:link:<sha256_hash>` [aios/storage/filesystem/lsfs.py:396]().
2. If valid link exists and `expires_at` is in the future, returns the cached link.
3. Otherwise, uploads the file to `https://transfer.sh/<file_hash>` via `requests.put` with a `Max-Days: 7` header [aios/storage/filesystem/lsfs.py:416-422]().
4. Stores the new link in Redis with a 7-day TTL (`expire(share_key, 604800)`) [aios/storage/filesystem/lsfs.py:432]().

**Returns:** On success, a dict:

```
{
  "file_name":     "<basename>",
  "file_path":     "<file_path>",
  "share_link":    "<transfer.sh URL>",
  "expires_in":    "7 days",
  "last_modified": "<ISO datetime>"
}
```

On error: `{"error": "<message>"}`.

> Requires Redis for link caching. Returns `"Redis is not enabled..."` if Redis is unavailable [aios/storage/filesystem/lsfs.py:443]().

Sources: [aios/storage/filesystem/lsfs.py:384-438](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Thread Safety

`sto_write` and `sto_share` both use `get_file_lock` [aios/storage/filesystem/lsfs.py:79-83]() to obtain a per-path `threading.Lock`. The lock dictionary itself is protected by a separate meta-lock (`self.locks_lock`) [aios/storage/filesystem/lsfs.py:68]().

Title: Thread Locking Hierarchy
```mermaid
flowchart TD
    subgraph "LSFS instance"
        L["locks_lock\n(meta threading.Lock)"]
        D["file_locks\n{file_path -> threading.Lock}"]
    end
    W["sto_write()"] -- "get_file_lock(file_path)" --> L
    S["sto_share()"] -- "get_file_lock(file_path)" --> L
    H["handle_file_change()"] -- "get_file_lock(file_path)" --> L
    L -- "acquire/release" --> D
    D -- "per-path Lock" --> FS["Filesystem write"]
```

Sources: [aios/storage/filesystem/lsfs.py:66-68](), [aios/storage/filesystem/lsfs.py:79-83](), [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Response Normalization

`StorageManager.address_request` [aios/storage/storage.py:20-41]() normalizes all raw LSFS return values before wrapping them in `StorageResponse`:

| Raw return value | Normalized string |
|---|---|
| `dict` or `list` | `json.dumps(result)` |
| Empty `list` or `tuple` | `"No documents found"` |
| `None` | `"Operation completed with no result"` |
| Empty string `""` | `"Operation completed with empty result"` |
| Any other value | `str(result)` |

The final `StorageResponse` always has `finished=True` [aios/storage/storage.py:40]().

Sources: [aios/storage/storage.py:20-41]()

---

## Vector DB Backend Note

The `sto_retrieve` and `sto_mount` operations depend on the configured vector DB backend. `get_vector_db` [aios/storage/filesystem/vector_db.py:291-296]() selects between `ChromaDB` and `QdrantDB` based on the `VECTOR_DB_BACKEND` environment variable or `vector_db_backend` config key. Both backends implement the same `add_or_get_collection`, `build_database`, `update_document`, `delete_document`, and `retrieve` interface. For details on the vector DB backends, see page [3.3.1]().

Sources: [aios/storage/filesystem/vector_db.py:291-296]()

---

