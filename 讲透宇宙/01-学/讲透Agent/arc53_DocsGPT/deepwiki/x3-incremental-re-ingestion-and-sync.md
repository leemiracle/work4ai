<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · extra page Incremental Re-ingestion and Sync · fetched 2026-11-13 -->

# Incremental Re-ingestion and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)

</details>



## Purpose and Scope

This document covers DocsGPT's incremental update system for document sources. When a source is re-ingested, the system intelligently detects changes by comparing directory structures, adding only new content and removing deleted content without re-processing unchanged files. The system also supports scheduled automatic synchronization for remote sources (web crawlers, connectors) on daily, weekly, or monthly intervals.

For information about initial document ingestion, see [Document Upload and Ingestion](#3.4.1). For managing document chunks after ingestion, see [Document Chunks and Indexing](#3.4.2).

## System Overview

The incremental update system consists of three primary mechanisms:

1. **On-demand Re-ingestion**: Manually triggered re-processing of a source that uses directory structure comparison to detect changes
2. **Scheduled Syncs**: Periodic background tasks that automatically re-ingest remote sources (crawlers, connectors) based on configured frequency
3. **Operation Mode Parameter**: Both remote sources and connectors support `operation_mode='sync'` for updating existing sources

```mermaid
graph TB
    subgraph "Trigger Mechanisms"
        Manual["Manual Re-ingestion<br/>User-initiated"]
        CeleryBeat["Celery Beat<br/>Periodic scheduler"]
        ConnectorSync["Connector Sync<br/>Cloud provider updates"]
    end
    
    subgraph "Task Queue"
        ReingestTask["reingest_source_task<br/>application/api/user/tasks.py:28-32"]
        ScheduleSyncs["schedule_syncs<br/>application/api/user/tasks.py:36-38"]
        IngestConnector["ingest_connector_task<br/>application/api/user/tasks.py:54-84"]
    end
    
    subgraph "Worker Functions"
        ReingestWorker["reingest_source_worker<br/>application/worker.py:363-677"]
        SyncWorker["sync_worker<br/>application/worker.py:783-804"]
        ConnectorWorker["ingest_connector<br/>operation_mode='sync'<br/>application/worker.py:927-1128"]
    end
    
    subgraph "Core Operations"
        CompareStructure["Compare Directory<br/>Structures"]
        DetectDelta["Detect Added/<br/>Removed Files"]
        UpdateChunks["Add/Delete<br/>Chunks"]
        UpdateMongo["Update MongoDB<br/>sources collection"]
    end
    
    Manual --> ReingestTask
    CeleryBeat --> ScheduleSyncs
    ConnectorSync --> IngestConnector
    
    ReingestTask --> ReingestWorker
    ScheduleSyncs --> SyncWorker
    IngestConnector --> ConnectorWorker
    
    ReingestWorker --> CompareStructure
    CompareStructure --> DetectDelta
    DetectDelta --> UpdateChunks
    UpdateChunks --> UpdateMongo
    
    SyncWorker -.iterates sources.-> ConnectorWorker
    ConnectorWorker -.full re-ingest.-> UpdateMongo
    
    style ReingestWorker fill:#7D54D1,color:#fff
    style SyncWorker fill:#9B7ED9,color:#fff
    style UpdateChunks fill:#2196F3,color:#fff
```

**Sources**: [application/worker.py:363-677](), [application/api/user/tasks.py:1-113]()

## Directory Structure Tracking

Every ingested source stores a `directory_structure` field in the MongoDB `sources` collection. This structure is a nested dictionary representing the file hierarchy with metadata for each file.

### Directory Structure Format

```mermaid
graph LR
    Root["Root Directory<br/>dictionary"]
    Folder1["Subfolder<br/>nested dict"]
    Folder2["Another Folder<br/>nested dict"]
    File1["file1.md<br/>{type, size_bytes, token_count}"]
    File2["file2.pdf<br/>{type, size_bytes, token_count}"]
    File3["doc.txt<br/>{type, size_bytes, token_count}"]
    
    Root --> Folder1
    Root --> Folder2
    Root --> File1
    Folder1 --> File2
    Folder2 --> File3
```

**Sources**: [application/worker.py:310-311](), [application/worker.py:445-449]()

### Example Directory Structure

```json
{
  "docs": {
    "getting-started.md": {
      "type": "file",
      "size_bytes": 2048,
      "token_count": 512
    },
    "api": {
      "authentication.md": {
        "type": "file",
        "size_bytes": 4096,
        "token_count": 1024
      }
    }
  }
}
```

The directory structure is:
- Built during initial ingestion by `SimpleDirectoryReader` at [application/worker.py:310]()
- Stored as JSON in MongoDB via `upload_index` endpoint at [application/api/internal/routes.py:53-62]()
- Retrieved and parsed during re-ingestion at [application/worker.py:451-456]()

**Sources**: [application/worker.py:300-312](), [application/api/internal/routes.py:36-127]()

## Incremental Re-ingestion Process

The `reingest_source_worker` function implements delta detection by comparing old and new directory structures.

### Workflow Diagram

```mermaid
sequenceDiagram
    participant API as "API Endpoint"
    participant Task as "reingest_source_task"
    participant Worker as "reingest_source_worker"
    participant Storage as "Storage Backend"
    participant Reader as "SimpleDirectoryReader"
    participant VS as "Vector Store"
    participant Mongo as "MongoDB sources"
    
    API->>Task: Trigger re-ingestion
    Task->>Worker: source_id, user
    
    Worker->>Mongo: Find source by _id
    Mongo-->>Worker: source document
    
    Worker->>Storage: Download all files
    Storage-->>Worker: File contents
    
    Worker->>Reader: Load from temp directory
    Reader-->>Worker: New directory_structure
    
    Worker->>Worker: Load old directory_structure
    Worker->>Worker: _flatten_directory_structure(old)
    Worker->>Worker: _flatten_directory_structure(new)
    Worker->>Worker: Compute added_files, removed_files
    
    alt Changes detected
        Worker->>VS: get_chunks()
        loop For each chunk
            alt Chunk source in removed_files
                Worker->>VS: delete_chunk(chunk_id)
            end
        end
        
        alt New files exist
            Worker->>Reader: Load added files only
            Reader-->>Worker: Raw documents
            Worker->>Worker: Chunk documents
            loop For each chunk
                Worker->>VS: add_chunk(text, metadata)
            end
        end
        
        Worker->>Mongo: Update directory_structure, date, tokens
    else No changes
        Worker-->>Task: {status: "no_changes"}
    end
    
    Worker-->>Task: {status, added_files, removed_files, chunks_added, chunks_deleted}
```

**Sources**: [application/worker.py:363-677]()

### Delta Detection Algorithm

The system flattens both old and new directory structures into sets of file paths for comparison:

| Step | Function | Purpose |
|------|----------|---------|
| 1. Retrieve source | [application/worker.py:385-387]() | Load source metadata from MongoDB |
| 2. Download files | [application/worker.py:398-419]() | Copy all files from storage to temp directory |
| 3. Build new structure | [application/worker.py:421-448]() | Use `SimpleDirectoryReader` to scan current files |
| 4. Load old structure | [application/worker.py:451-456]() | Parse stored `directory_structure` from MongoDB |
| 5. Flatten structures | [application/worker.py:458-473]() | Convert nested dicts to flat file path sets |
| 6. Compute delta | [application/worker.py:475-479]() | `added_files = new - old`, `removed_files = old - new` |

**Sources**: [application/worker.py:363-506]()

### Flattening Algorithm

The `_flatten_directory_structure` function recursively traverses the nested dictionary:

```python
def _flatten_directory_structure(struct, prefix=""):
    files = set()
    if isinstance(struct, dict):
        for name, meta in struct.items():
            current_path = os.path.join(prefix, name) if prefix else name
            if isinstance(meta, dict) and ("type" in meta and "size_bytes" in meta):
                # This is a file entry
                files.add(current_path)
            elif isinstance(meta, dict):
                # This is a directory, recurse
                files |= _flatten_directory_structure(meta, current_path)
    return files
```

**Sources**: [application/worker.py:458-473]()

### Chunk Operations

Once file deltas are identified, the worker updates the vector store:

#### Deletion Process

```mermaid
graph LR
    GetChunks["Get all chunks<br/>vector_store.get_chunks()"]
    Iterate["Iterate chunks"]
    CheckSource["Extract metadata.source"]
    Match["source in removed_files?"]
    Delete["vector_store.delete_chunk(cid)"]
    
    GetChunks --> Iterate
    Iterate --> CheckSource
    CheckSource --> Match
    Match -->|Yes| Delete
    Match -->|No| Iterate
    Delete --> Iterate
```

**Sources**: [application/worker.py:519-550]()

#### Addition Process

```mermaid
graph LR
    BuildList["Build list of<br/>added file paths"]
    LoadDocs["SimpleDirectoryReader<br/>input_files=added_local_files"]
    ChunkDocs["Chunker.chunk()"]
    NormalizeSource["Convert absolute paths<br/>to relative paths"]
    AddChunks["vector_store.add_chunk()"]
    
    BuildList --> LoadDocs
    LoadDocs --> ChunkDocs
    ChunkDocs --> NormalizeSource
    NormalizeSource --> AddChunks
```

The code at [application/worker.py:554-634]() implements this process:

1. Build `added_local_files` list from `added_files` relative paths
2. Use `SimpleDirectoryReader(input_files=added_local_files)` to load only new files
3. Chunk with same parameters as initial ingestion (`MAX_TOKENS=1250`, `MIN_TOKENS=150`)
4. Normalize `metadata.source` to relative paths by computing `os.path.relpath(raw_src, start=temp_dir)`
5. Call `vector_store.add_chunk(d.text, metadata=meta)` for each chunk

**Sources**: [application/worker.py:552-634]()

### MongoDB Update

After updating chunks, the source document is updated:

```python
sources_collection.update_one(
    {"_id": ObjectId(source_id)},
    {
        "$set": {
            "directory_structure": directory_structure,  # New structure
            "date": datetime.datetime.now(),              # Last updated timestamp
            "tokens": total_tokens,                       # Updated token count
        }
    },
)
```

**Sources**: [application/worker.py:637-653]()

## Scheduled Synchronization

DocsGPT supports automatic periodic synchronization for remote sources using Celery Beat.

### Sync Frequencies

Three sync frequencies are supported and configured in the `sources` collection:

| Frequency | Celery Beat Schedule | Task Definition |
|-----------|---------------------|-----------------|
| `"daily"` | `timedelta(days=1)` | [application/api/user/tasks.py:89-92]() |
| `"weekly"` | `timedelta(weeks=1)` | [application/api/user/tasks.py:93-96]() |
| `"monthly"` | `timedelta(days=30)` | [application/api/user/tasks.py:97-100]() |
| `"never"` | N/A | No automatic sync |

**Sources**: [application/api/user/tasks.py:87-100]()

### Periodic Task Setup

Celery Beat periodic tasks are registered using the `@celery.on_after_configure.connect` decorator:

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        timedelta(days=1),
        schedule_syncs.s("daily"),
    )
    sender.add_periodic_task(
        timedelta(weeks=1),
        schedule_syncs.s("weekly"),
    )
    sender.add_periodic_task(
        timedelta(days=30),
        schedule_syncs.s("monthly"),
    )
```

**Sources**: [application/api/user/tasks.py:87-100]()

### Sync Execution Flow

```mermaid
graph TB
    Beat["Celery Beat<br/>Periodic Scheduler"]
    
    DailyTask["schedule_syncs.s('daily')<br/>Every 24 hours"]
    WeeklyTask["schedule_syncs.s('weekly')<br/>Every 7 days"]
    MonthlyTask["schedule_syncs.s('monthly')<br/>Every 30 days"]
    
    SyncWorker["sync_worker(frequency)<br/>application/worker.py:783-804"]
    
    QuerySources["Query sources_collection<br/>Filter: sync_frequency == frequency"]
    
    IterateSources["For each matching source"]
    
    SyncFunction["sync(source_data, name, user, loader, ...)<br/>application/worker.py:753-780"]
    
    RemoteWorker["remote_worker(..., operation_mode='sync')<br/>application/worker.py:680-750"]
    
    Beat --> DailyTask
    Beat --> WeeklyTask
    Beat --> MonthlyTask
    
    DailyTask --> SyncWorker
    WeeklyTask --> SyncWorker
    MonthlyTask --> SyncWorker
    
    SyncWorker --> QuerySources
    QuerySources --> IterateSources
    IterateSources --> SyncFunction
    SyncFunction --> RemoteWorker
    RemoteWorker -.updates.-> QuerySources
    
    style SyncWorker fill:#7D54D1,color:#fff
    style RemoteWorker fill:#9B7ED9,color:#fff
```

**Sources**: [application/worker.py:753-804](), [application/api/user/tasks.py:36-38]()

### Sync Worker Implementation

The `sync_worker` function at [application/worker.py:783-804]() performs the following:

1. Query all sources: `sources = sources_collection.find()`
2. Filter by frequency: `if doc.get("sync_frequency") == frequency`
3. Extract source metadata: `name`, `user`, `source_type`, `source_data`, `retriever`, `doc_id`
4. Call `sync()` function which invokes `remote_worker` with `operation_mode='sync'`
5. Track success/failure counts using `Counter`

**Return value**:
```python
{
    "total_sync_count": <int>,
    "sync_success": <int>,
    "sync_failure": <int>
}
```

**Sources**: [application/worker.py:783-804]()

### Sync vs Upload Modes

The `remote_worker` function supports two operation modes:

| Mode | Behavior | ID Generation |
|------|----------|---------------|
| `"upload"` | Initial ingestion | `id = ObjectId()` creates new ID |
| `"sync"` | Update existing source | `id = ObjectId(doc_id)` uses existing ID |

When `operation_mode='sync'`:
- Requires `doc_id` parameter at [application/worker.py:716-719]()
- Reuses existing source `_id` for vector store updates
- Sets `last_sync` timestamp at [application/worker.py:735]()
- Updates same MongoDB document via `upload_index` at [application/worker.py:736]()

**Sources**: [application/worker.py:712-721](), [application/worker.py:734-736]()

## Connector Synchronization

Cloud connectors (Google Drive, GitHub, etc.) support scheduled synchronization through the `ingest_connector` function.

### Connector Sync Architecture

```mermaid
graph TB
    subgraph "Initial Upload"
        Upload["User uploads from connector"]
        UploadMode["operation_mode='upload'"]
        NewID["id = ObjectId()"]
        CreateSource["Create new source in MongoDB"]
    end
    
    subgraph "Scheduled Sync"
        SyncTrigger["Celery Beat trigger<br/>sync_frequency"]
        SyncMode["operation_mode='sync'"]
        ExistingID["id = ObjectId(doc_id)"]
        UpdateSource["Update existing source"]
    end
    
    subgraph "Common Processing"
        ConnectorCreator["ConnectorCreator.create_connector<br/>application/parser/connectors/"]
        Download["download_to_directory(temp_dir)"]
        SimpleReader["SimpleDirectoryReader"]
        Chunker["Chunker.chunk()"]
        EmbedStore["embed_and_store_documents()"]
        UploadIndex["upload_index(vector_store_path)"]
    end
    
    Upload --> UploadMode
    UploadMode --> NewID
    NewID --> ConnectorCreator
    
    SyncTrigger --> SyncMode
    SyncMode --> ExistingID
    ExistingID --> ConnectorCreator
    
    ConnectorCreator --> Download
    Download --> SimpleReader
    SimpleReader --> Chunker
    Chunker --> EmbedStore
    EmbedStore --> UploadIndex
    
    UploadIndex --> CreateSource
    UploadIndex --> UpdateSource
    
    style ConnectorCreator fill:#7D54D1,color:#fff
    style EmbedStore fill:#9B7ED9,color:#fff
```

**Sources**: [application/worker.py:927-1128]()

### Connector Configuration

When creating or syncing a connector source, the following configuration is stored:

```python
file_data = {
    "user": user,
    "name": job_name,
    "tokens": tokens,
    "retriever": retriever,
    "id": str(id),
    "type": "connector:file",
    "remote_data": json.dumps({
        "provider": source_type,      # e.g., "google_drive"
        "file_ids": file_ids or [],
        "folder_ids": folder_ids or [],
        "recursive": recursive
    }),
    "directory_structure": json.dumps(directory_structure),
    "sync_frequency": sync_frequency,  # "never", "daily", "weekly", "monthly"
    "last_sync": datetime.datetime.now()
}
```

**Sources**: [application/worker.py:1089-1108]()

### Sync Operation Parameters

The `ingest_connector_task` accepts parameters for sync operations:

| Parameter | Type | Purpose | Required for Sync |
|-----------|------|---------|-------------------|
| `job_name` | `str` | Name of the ingestion job | Yes |
| `user` | `str` | User identifier | Yes |
| `source_type` | `str` | Connector type (e.g., `"google_drive"`) | Yes |
| `session_token` | `str` | OAuth session token | Yes |
| `file_ids` | `list` | Specific file IDs to download | No |
| `folder_ids` | `list` | Folder IDs to download | No |
| `recursive` | `bool` | Download folders recursively | No (default: `True`) |
| `retriever` | `str` | Retriever type | No (default: `"classic"`) |
| `operation_mode` | `str` | `"upload"` or `"sync"` | Yes |
| `doc_id` | `str` | Source `_id` for sync | Yes (when mode=`"sync"`) |
| `sync_frequency` | `str` | Sync schedule | No (default: `"never"`) |

**Sources**: [application/api/user/tasks.py:54-84]()

### Full Re-ingestion Approach

Unlike local sources which use incremental re-ingestion, connector syncs perform **full re-ingestion**:

1. Download all configured files from the connector
2. Process and chunk all documents from scratch
3. Call `embed_and_store_documents()` with the existing `doc_id`
4. Replace the entire vector index for that source

This approach is simpler than incremental updates for connectors because:
- Cloud provider APIs efficiently download only changed files
- Connector file structures may not map cleanly to local paths
- The overhead of full re-embedding is acceptable for scheduled syncs

**Sources**: [application/worker.py:1066-1084](), [application/worker.py:1011-1084]()

## Task Status Tracking

All background ingestion tasks support progress tracking via `self.update_state()`:

### Progress Updates

```python
self.update_state(
    state="PROGRESS",
    meta={
        "current": 40,  # Progress percentage (0-100)
        "status": "Processing file changes"  # Status message
    }
)
```

**Re-ingestion progress stages**:
- 10%: "Initializing re-ingestion scan"
- 20%: "Scanning current files"
- 40%: "Processing file changes"
- 100%: "Re-ingestion completed"

**Sources**: [application/worker.py:380-383](), [application/worker.py:392-394](), [application/worker.py:514-517](), [application/worker.py:655-658]()

### API Task Status Endpoint

The frontend polls task status using `GET /api/task_status?task_id=<celery_task_id>` to display progress indicators during re-ingestion operations.

**Sources**: [application/worker.py:363-677]()

## Key API Endpoints and Tasks

### Celery Tasks

| Task Name | File | Purpose |
|-----------|------|---------|
| `reingest_source_task` | [application/api/user/tasks.py:28-32]() | Trigger incremental re-ingestion for a source |
| `schedule_syncs` | [application/api/user/tasks.py:36-38]() | Periodic sync trigger (daily/weekly/monthly) |
| `ingest_connector_task` | [application/api/user/tasks.py:54-84]() | Connector upload or sync with `operation_mode` parameter |

**Sources**: [application/api/user/tasks.py:1-113]()

### Worker Functions

| Function | File | Purpose |
|----------|------|---------|
| `reingest_source_worker` | [application/worker.py:363-677]() | Implements delta detection and incremental chunk updates |
| `sync_worker` | [application/worker.py:783-804]() | Iterator for all sources matching a sync frequency |
| `sync` | [application/worker.py:753-780]() | Wrapper that calls `remote_worker` in sync mode |
| `remote_worker` | [application/worker.py:680-750]() | Remote source ingestion with `operation_mode` support |
| `ingest_connector` | [application/worker.py:927-1128]() | Connector ingestion with `operation_mode` support |

**Sources**: [application/worker.py:1-1245]()

### Internal API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/upload_index` | POST | Stores index files and updates `sources` collection with metadata |

The `upload_index` endpoint at [application/api/internal/routes.py:36-127]() accepts:
- `directory_structure`: JSON string of nested file structure
- `sync_frequency`: Sync schedule setting
- `remote_data`: Configuration for remote sources
- `last_sync`: Timestamp (added during sync operations)

**Sources**: [application/api/internal/routes.py:36-127]()

## Configuration Examples

### Setting Sync Frequency on Upload

When uploading a remote source or connector, specify `sync_frequency`:

```python
# Remote source (crawler)
file_data = {
    "type": "crawler",
    "remote_data": {"urls": ["https://docs.example.com"]},
    "sync_frequency": "daily"  # Auto-sync every 24 hours
}

# Connector source (Google Drive)
file_data = {
    "type": "connector:file",
    "remote_data": json.dumps({
        "provider": "google_drive",
        "folder_ids": ["abc123"],
        "recursive": True
    }),
    "sync_frequency": "weekly"  # Auto-sync every 7 days
}
```

**Sources**: [application/worker.py:723-732](), [application/worker.py:1089-1101]()

### MongoDB Source Document Fields

The `sources` collection stores sync-related fields:

```json
{
  "_id": ObjectId("..."),
  "user": "user_id",
  "name": "My Documentation",
  "type": "crawler",
  "remote_data": "{\"urls\": [...]}",
  "sync_frequency": "daily",
  "last_sync": ISODate("2024-01-15T10:30:00Z"),
  "directory_structure": "{\"docs\": {...}}",
  "file_path": "inputs/user_id/job_name",
  "tokens": 15000,
  "retriever": "classic",
  "date": ISODate("2024-01-15T10:30:00Z")
}
```

**Sources**: [application/api/internal/routes.py:88-126]()

---

