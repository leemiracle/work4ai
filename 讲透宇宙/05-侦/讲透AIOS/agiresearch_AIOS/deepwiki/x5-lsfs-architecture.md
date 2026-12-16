<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page LSFS Architecture · fetched 2026-11-16 -->

# LSFS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



## Purpose and Scope

This document provides a deep dive into the **LSFS (Local Semantic File System)** architecture, covering its internal implementation, component interactions, and integration patterns. LSFS is a versioned, semantically-searchable file system that combines traditional file operations with vector database search capabilities and automatic version control.

For information about LSFS file operations and usage from an agent perspective, see [File Operations](#3.3.2). For general storage management concepts, see [Storage Management](#3.3).

**Sources**: [aios/storage/filesystem/lsfs.py:1-468]()

---

## System Overview

LSFS augments a traditional file system with three key capabilities:

1. **Automatic Version Control**: Every file modification is tracked in Redis with up to 20 historical versions [aios/storage/filesystem/lsfs.py:38]().
2. **Semantic Search**: File contents are indexed in a vector database (ChromaDB or QdrantDB) for content-based retrieval [aios/storage/filesystem/lsfs.py:40]().
3. **Real-time Monitoring**: Watchdog observers automatically detect and process file system changes [aios/storage/filesystem/lsfs.py:61-64]().

### LSFS Core Architecture

```mermaid
graph TB
    subgraph "LSFS Core [lsfs.py:34]"
        LSFS["LSFS Class"]
        FileOps["File Operations<br/>mount, create, write,<br/>retrieve, rollback, share"]
        AddrReq["address_request()<br/>Request Router"]
    end
    
    subgraph "Monitoring Layer"
        Observer["Watchdog Observer<br/>[lsfs.py:61-64]"]
        EventHandler["FileChangeHandler<br/>[lsfs.py:18-32]"]
    end
    
    subgraph "Storage Backends"
        Redis["Redis Client<br/>localhost:6379<br/>[lsfs.py:43-58]"]
        VectorDB["Vector DB<br/>get_vector_db()<br/>[lsfs.py:40]"]
        FileSystem["File System<br/>root_dir"]
    end
    
    subgraph "Concurrency Control"
        FileLocks["file_locks dict<br/>[lsfs.py:67]"]
        LocksLock["locks_lock<br/>Meta-lock<br/>[lsfs.py:68]"]
    end
    
    LSFS --> FileOps
    LSFS --> AddrReq
    LSFS --> Observer
    LSFS --> Redis
    LSFS --> VectorDB
    LSFS --> FileLocks
    
    Observer --> EventHandler
    EventHandler -->|"on_modified<br/>on_created<br/>on_deleted"| LSFS
    
    FileOps --> FileSystem
    FileOps --> FileLocks
    FileOps --> Redis
    FileOps --> VectorDB
    
    FileLocks --> LocksLock
    
    style LSFS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Redis fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VectorDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [aios/storage/filesystem/lsfs.py:34-75]()

---

## Initialization and Configuration

The `LSFS` class is initialized by the `StorageManager` with three primary parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `root_dir` | `str` | Required | Base directory for file operations |
| `use_vector_db` | `bool` | `True` | Enable/disable semantic search |
| `max_versions` | `int` | `20` | Maximum versions to retain per file |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant SM as StorageManager
    participant LSFS as LSFS.__init__
    participant VDB as get_vector_db()
    participant Redis as Redis Client
    participant WD as Watchdog Observer
    
    SM->>LSFS: __init__(root_dir, use_vector_db, max_versions)
    LSFS->>LSFS: self.root_dir = root_dir
    LSFS->>VDB: get_vector_db(mount_dir=root_dir)
    VDB-->>LSFS: ChromaDB or QdrantDB instance
    
    LSFS->>Redis: redis.Redis(localhost:6379)
    Redis->>Redis: ping()
    
    alt Redis Connection Successful
        Redis-->>LSFS: self.use_redis = True
    else Redis Connection Failed
        Redis-->>LSFS: self.use_redis = False
    end
    
    LSFS->>WD: Observer()
    LSFS->>WD: schedule(FileChangeHandler, root_dir, recursive=True)
    LSFS->>WD: start()
    
    LSFS->>LSFS: Initialize file_locks dict and locks_lock
    LSFS-->>SM: LSFS instance ready
```

**Sources**: [aios/storage/filesystem/lsfs.py:35-69](), [aios/storage/storage.py:12-18]()

---

## File Monitoring with Watchdog

LSFS uses the Watchdog library to automatically detect file system changes and trigger version control and indexing updates.

### FileChangeHandler Implementation

The `FileChangeHandler` extends `FileSystemEventHandler` and routes events to LSFS:

```mermaid
graph LR
    subgraph "File System Events"
        Created["File Created"]
        Modified["File Modified"]
        Deleted["File Deleted"]
    end
    
    subgraph "FileChangeHandler [lsfs.py:18-32]"
        OnCreated["on_created(event)"]
        OnModified["on_modified(event)"]
        OnDeleted["on_deleted(event)"]
    end
    
    subgraph "LSFS Processing"
        HandleChange["handle_file_change()<br/>[lsfs.py:85-143]"]
    end
    
    Created --> OnCreated
    Modified --> OnModified
    Deleted --> OnDeleted
    
    OnCreated -->|"'created'"| HandleChange
    OnModified -->|"'modified'"| HandleChange
    OnDeleted -->|"'deleted'"| HandleChange
    
    style HandleChange fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Event Processing Flow

When a file change is detected:

1. **Acquire Lock**: [aios/storage/filesystem/lsfs.py:87-89]() - Obtain file-specific lock with 5-second timeout.
2. **Generate Hash**: [aios/storage/filesystem/lsfs.py:92]() - Create SHA256 hash of file path via `get_file_hash` [aios/storage/filesystem/lsfs.py:76-77]().
3. **Process Change**:
   - **Created/Modified**: [aios/storage/filesystem/lsfs.py:94-123]()
     - Read file content.
     - Update vector DB with content using `self.vector_db.update_document` [aios/storage/filesystem/lsfs.py:100]().
     - Store version in Redis with timestamp and hash [aios/storage/filesystem/lsfs.py:103-118]().
     - Trim to `max_versions` using `ltrim` [aios/storage/filesystem/lsfs.py:121-122]().
   - **Deleted**: [aios/storage/filesystem/lsfs.py:124-136]()
     - Remove from vector DB using `self.vector_db.delete_document` [aios/storage/filesystem/lsfs.py:127]().
     - Add deletion record to Redis [aios/storage/filesystem/lsfs.py:132-136]().
4. **Release Lock**: [aios/storage/filesystem/lsfs.py:139]() - Always released in `finally` block.

**Sources**: [aios/storage/filesystem/lsfs.py:18-143]()

---

## Version Control with Redis

LSFS maintains a complete version history for each file using Redis lists. Each version is stored as a JSON object.

### Version Data Structure

Each version entry contains:

```python
{
    'content': str,          # Full file content
    'timestamp': str,        # ISO format datetime
    'hash': str,             # SHA256 of file path
    'change_type': str       # 'created', 'modified', or 'deleted'
}
```

### Redis Key Schema

| Key Pattern | Type | Purpose |
|-------------|------|---------|
| `{file_hash}` | List | Version history for a file (LPUSH/LRANGE) [aios/storage/filesystem/lsfs.py:113-118]() |
| `share:link:{file_hash}` | Hash | Share link metadata (HSET/HGETALL) [aios/storage/filesystem/lsfs.py:392-423]() |

### Version Storage Mechanism

```mermaid
graph TD
    FileChange["File Change Detected"]
    CreateVersion["Create version_info dict<br/>[lsfs.py:105-110]"]
    GetHash["file_hash = sha256(file_path)<br/>[lsfs.py:92]"]
    GetVersions["LRANGE versions_key 0 -1<br/>[lsfs.py:114]"]
    PushVersion["LPUSH versions_key version_info<br/>[lsfs.py:118]"]
    TrimVersions["LTRIM versions_key 0 max_versions-1<br/>[lsfs.py:122]"]
    
    FileChange --> GetHash
    GetHash --> CreateVersion
    CreateVersion --> GetVersions
    GetVersions --> PushVersion
    PushVersion --> TrimVersions
    
    style GetHash fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PushVersion fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Version Retrieval and Rollback

**get_file_history()** [aios/storage/filesystem/lsfs.py:145-154]():
- Retrieves up to `limit` versions from Redis using `lrange`.
- Returns list of version objects ordered by recency.

**restore_version()** [aios/storage/filesystem/lsfs.py:156-187]():
- Retrieves specified version by index (0 = most recent) using `lindex`.
- Writes content back to file system [aios/storage/filesystem/lsfs.py:176-177]().

**sto_rollback()** [aios/storage/filesystem/lsfs.py:341-382]():
- Supports two modes:
  - **By version count**: Rollback `n` versions.
  - **By timestamp**: Find closest version to specified time.
- Returns success/failure message.

**Sources**: [aios/storage/filesystem/lsfs.py:85-187](), [aios/storage/filesystem/lsfs.py:341-382]()

---

## Semantic Search with Vector Databases

LSFS supports pluggable vector database backends for semantic file retrieval.

### Vector Database Selection

The backend is determined by the `VECTOR_DB_BACKEND` environment variable or `vector_db_backend` config key in `vector_db.py`:

```mermaid
graph TD
    Config["VECTOR_DB_BACKEND env var<br/>or storage.vector_db_backend"]
    GetVectorDB["get_vector_db()<br/>[vector_db.py:291-296]"]
    
    Config --> GetVectorDB
    
    GetVectorDB -->|"'chroma' or default"| ChromaDB["ChromaDB Instance<br/>[vector_db.py:10-182]"]
    GetVectorDB -->|"'qdrant'"| QdrantDB["QdrantDB Instance<br/>[vector_db.py:184-289]"]
    
    ChromaDB --> PersistClient["chromadb.PersistentClient<br/>mount_dir"]
    QdrantDB --> QdrantClient["QdrantClient<br/>host, port, api_key"]
    
    style GetVectorDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Document Indexing Process

When files are created or modified:

1. **ChromaDB** [aios/storage/filesystem/vector_db.py:56-90]():
   - Generate MD5 hash of file path as document ID [aios/storage/filesystem/vector_db.py:63]().
   - Store content as document with metadata (file_path, file_name, last_modified).
   - Update existing document or add new one based on ID existence [aios/storage/filesystem/vector_db.py:73-84]().

2. **QdrantDB** [aios/storage/filesystem/vector_db.py:218-240]():
   - Generate UUIDv5 from file path hash for deterministic point ID.
   - Upload document with embedding model (default: `sentence-transformers/all-MiniLM-L6-v2`) [aios/storage/filesystem/vector_db.py:193]().
   - Store payload with file metadata and content summary.

### Retrieval Operation

**sto_retrieve()** [aios/storage/filesystem/lsfs.py:332-339]() provides semantic search:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `collection_name` | `str` | Required | Agent-specific collection |
| `query_text` | `str` | Required | Natural language query |
| `k` | `str` | `"3"` | Number of results |
| `keywords` | `str` | `None` | Additional filter keywords |

The retrieval flow:

```mermaid
sequenceDiagram
    participant Agent as Agent Request
    participant LSFS as sto_retrieve()
    participant VDB as Vector DB
    
    Agent->>LSFS: query_text, k, keywords
    LSFS->>LSFS: Get or create collection
    
    alt keywords provided
        LSFS->>LSFS: Append keywords to query_text
    end
    
    LSFS->>VDB: retrieve(collection, query_text, k)
    
    alt ChromaDB
        VDB->>VDB: collection.query(query_texts, n_results)
    else QdrantDB
        VDB->>VDB: query_points(query, limit)
    end
    
    VDB-->>LSFS: Results with metadata
    LSFS->>LSFS: Format as organized_results
    LSFS-->>Agent: List of {document_summary, metadata}
```

**Sources**: [aios/storage/filesystem/lsfs.py:332-339](), [aios/storage/filesystem/vector_db.py:10-296]()

---

## File Operations

LSFS exposes seven primary operations through the `address_request()` method [aios/storage/filesystem/lsfs.py:189-266]():

| Operation | Parameters | Implementation | Purpose |
|-----------|-----------|----------------|---------|
| `mount` | `root` | [aios/storage/filesystem/lsfs.py:300-310]() | Initialize vector DB for directory tree |
| `create_file` | `file_path` | [aios/storage/filesystem/lsfs.py:268-283]() | Create empty file and index in vector DB |
| `create_dir` | `dir_path`, `dir_name` | [aios/storage/filesystem/lsfs.py:285-298]() | Create directory |
| `write` | `file_name`, `file_path`, `content` | [aios/storage/filesystem/lsfs.py:312-330]() | Write content with lock management |
| `retrieve` | `query_text`, `k`, `keywords` | [aios/storage/filesystem/lsfs.py:332-339]() | Semantic search in collection |
| `rollback` | `file_path`, `n`, `time` | [aios/storage/filesystem/lsfs.py:341-382]() | Restore previous version |
| `share` | `file_path` | [aios/storage/filesystem/lsfs.py:440-467]() | Generate public share link |

### Request Routing

```mermaid
graph TD
    AgentReq["agent_request<br/>(StorageQuery)"]
    AddrReq["address_request()<br/>[lsfs.py:189]"]
    GetOp["operation_type from query"]
    
    AgentReq --> AddrReq
    AddrReq --> GetOp
    
    GetOp -->|"'mount'"| Mount["sto_mount()"]
    GetOp -->|"'create_file'"| CreateFile["sto_create_file()"]
    GetOp -->|"'create_dir'"| CreateDir["sto_create_directory()"]
    GetOp -->|"'write'"| Write["sto_write()"]
    GetOp -->|"'retrieve'"| Retrieve["sto_retrieve()"]
    GetOp -->|"'rollback'"| Rollback["sto_rollback()"]
    GetOp -->|"'share'"| Share["sto_share()"]
    
    style AddrReq fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [aios/storage/filesystem/lsfs.py:189-266]()

---

## Concurrency Control

LSFS implements fine-grained locking to prevent race conditions during concurrent file operations.

### Lock Management Architecture

```mermaid
graph TB
    subgraph "Lock Hierarchy"
        LocksLock["locks_lock<br/>threading.Lock()<br/>[lsfs.py:68]"]
        FileLocks["file_locks dict<br/>[lsfs.py:67]"]
    end
    
    subgraph "Lock Acquisition"
        GetLock["get_file_lock(file_path)<br/>[lsfs.py:79-83]"]
        CreateLock["Create new lock if needed"]
        ReturnLock["Return lock for file"]
    end
    
    subgraph "Protected Operations"
        Write["sto_write()<br/>[lsfs.py:312-330]"]
        Share["sto_share()<br/>[lsfs.py:440-467]"]
        HandleChange["handle_file_change()<br/>[lsfs.py:85-143]"]
    end
    
    GetLock --> LocksLock
    LocksLock --> FileLocks
    FileLocks --> CreateLock
    CreateLock --> ReturnLock
    
    Write --> GetLock
    Share --> GetLock
    HandleChange --> GetLock
    
    style LocksLock fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GetLock fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Lock Usage Pattern

All file-modifying operations follow this pattern:

```mermaid
sequenceDiagram
    participant Op as File Operation
    participant GL as get_file_lock()
    participant Lock as File Lock
    
    Op->>GL: file_path
    GL->>GL: Acquire locks_lock (meta-lock)
    
    alt Lock exists for file
        GL-->>Op: Existing lock
    else Lock doesn't exist
        GL->>GL: Create new threading.Lock()
        GL->>GL: Store in file_locks dict
        GL-->>Op: New lock
    end
    
    GL->>GL: Release locks_lock
    
    Op->>Lock: acquire(timeout=5 or 10)
    
    alt Lock acquired
        Lock-->>Op: True
        Op->>Op: Perform operation
        Op->>Lock: release() in finally block
    else Timeout
        Lock-->>Op: False
        Op->>Op: Return timeout error
    end
```

**Timeout values**:
- **handle_file_change**: 5 seconds [aios/storage/filesystem/lsfs.py:89]().
- **sto_write**: 10 seconds [aios/storage/filesystem/lsfs.py:319]().
- **sto_share**: 10 seconds [aios/storage/filesystem/lsfs.py:444]().

**Sources**: [aios/storage/filesystem/lsfs.py:66-84](), [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Share Link Generation

LSFS provides public file sharing via the `sto_share()` operation, using transfer.sh as the file hosting service.

### Share Link Architecture

```mermaid
graph TD
    Share["sto_share(file_path)"]
    GenLink["generate_share_link()<br/>[lsfs.py:384-438]"]
    CheckRedis["Check Redis for existing link"]
    
    Share --> GenLink
    GenLink --> CheckRedis
    
    CheckRedis -->|"Valid link exists"| ReturnExisting["Return existing share_link"]
    CheckRedis -->|"No valid link"| Upload["Upload to transfer.sh"]
    
    Upload --> TransferSH["PUT https://transfer.sh/{file_hash}<br/>[lsfs.py:408-413]"]
    TransferSH --> StoreRedis["Store in Redis<br/>share:link:{file_hash}<br/>[lsfs.py:423-432]"]
    StoreRedis --> SetExpiry["Set 7-day TTL"]
    SetExpiry --> ReturnNew["Return new share_link"]
    
    style GenLink fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TransferSH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Share Metadata Structure

Redis stores share information as a hash with the following fields [aios/storage/filesystem/lsfs.py:423-430]():

| Field | Type | Purpose |
|-------|------|---------|
| `file_path` | `str` | Original file path |
| `share_link` | `str` | Public URL from transfer.sh |
| `created_at` | `str` | ISO timestamp of link creation |
| `expires_at` | `str` | ISO timestamp of expiration (created_at + 7 days) |
| `file_hash` | `str` | SHA256 hash of file path |

The Redis key expires automatically after 7 days (604,800 seconds) [aios/storage/filesystem/lsfs.py:432]().

**Sources**: [aios/storage/filesystem/lsfs.py:384-467]()

---

## Terminal Integration Example

The AIOS Terminal [scripts/run_terminal.py]() demonstrates LSFS usage for natural language file operations.

### Terminal Workflow

```mermaid
sequenceDiagram
    participant User as User
    participant Term as AIOSTerminal
    participant Mount as mount() API
    participant LLMOp as llm_operate_file()
    participant LSFS as LSFS Backend
    
    User->>Term: Start terminal
    Term->>User: Prompt for mount directory
    User->>Term: Specify root_dir (or use default)
    Term->>Mount: mount(agent_name="terminal", root_dir)
    Mount->>LSFS: sto_mount(collection_name="terminal", root_dir)
    LSFS->>LSFS: Build vector database from directory
    LSFS-->>Term: "File system mounted successfully"
    
    loop Command Loop
        User->>Term: Natural language command
        Term->>LLMOp: llm_operate_file(agent_name="terminal", messages)
        LLMOp->>LLMOp: Parse command to StorageQuery
        LLMOp->>LSFS: Execute operation (create/write/retrieve/etc)
        LSFS-->>LLMOp: Operation result
        LLMOp-->>Term: Response message
        Term->>User: Display formatted output
    end
```

Example natural language commands handled by LSFS:
- "Create a file called notes.txt"
- "Write 'Hello World' to notes.txt"
- "Find files about machine learning"
- "Roll back config.yaml to the version from yesterday"
- "Share my presentation.pdf"

**Sources**: [scripts/run_terminal.py:88-145](), [scripts/run_terminal.py:181-205]()

---

