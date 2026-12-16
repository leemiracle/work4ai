<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · extra page Cache Implementations · fetched 2026-12-07 -->

# Cache Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/search/bing_search_server.py](search_r1/search/bing_search_server.py)
- [search_r1/search/bing_search_server_redis.py](search_r1/search/bing_search_server_redis.py)
- [search_r1/search/merge_cache.py](search_r1/search/merge_cache.py)

</details>



This page documents the two caching strategies used by the Bing Search Server to minimize redundant API calls to the Brightdata API. Both implementations maintain a persistent cache of search query results, but use different storage backends and synchronization mechanisms.

For information about the overall Bing Search Server architecture and API endpoints, see [Bing Search Server](#5.2).

## Overview

The Bing Search Server provides two cache implementation options:

1. **File-Based Cache** ([search_r1/search/bing_search_server.py]()) - Uses JSON files with file locking for process-safety
2. **Redis-Based Cache** ([search_r1/search/bing_search_server_redis.py]()) - Uses Redis for high-performance in-memory caching with periodic JSON persistence

Both implementations share the same external API interface but differ in their internal storage and synchronization mechanisms.

```mermaid
graph TB
    subgraph "Cache Selection"
        USE_CASE["Use Case Requirements"]
        
        USE_CASE -->|"Single process<br/>Simple deployment"| FILE_CACHE["File-Based Cache<br/>bing_search_server.py"]
        USE_CASE -->|"Multiple processes<br/>High concurrency"| REDIS_CACHE["Redis-Based Cache<br/>bing_search_server_redis.py"]
    end
    
    subgraph "File-Based Implementation"
        FILE_CACHE --> FILE_STORAGE["JSON File Storage<br/>~/.verl_cache/bing_search_cache.json"]
        FILE_CACHE --> FILE_LOCK["File Locks<br/>fcntl.flock()"]
        FILE_CACHE --> THREAD_LOCK["Thread Lock<br/>threading.Lock()"]
        FILE_CACHE --> ASYNC_WRITER["Optional Async Writer<br/>_cache_writer_thread"]
    end
    
    subgraph "Redis-Based Implementation"
        REDIS_CACHE --> REDIS_MEM["Redis In-Memory Storage"]
        REDIS_CACHE --> REDIS_MGR["RedisCacheManager<br/>Periodic Sync"]
        REDIS_CACHE --> JSON_PERSIST["JSON Persistence<br/>search_cache_redis.json"]
    end
    
    FILE_STORAGE -.backup/restore.-> MERGE_UTIL["merge_cache.py<br/>Cache Merge Utility"]
    JSON_PERSIST -.backup/restore.-> MERGE_UTIL
```

Sources: [search_r1/search/bing_search_server.py:1-551](), [search_r1/search/bing_search_server_redis.py:1-384](), [search_r1/search/merge_cache.py:1-62]()

## File-Based Cache Implementation

### Architecture

The file-based implementation is provided by the `OnlineSearchEngine` class in [search_r1/search/bing_search_server.py](). It maintains an in-memory cache (`_cache` dictionary) that is synchronized to a JSON file on disk.

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `_cache` | `Dict[str, str]` | In-memory cache mapping queries to results |
| `_cache_lock` | `threading.Lock` | Thread-safety for cache access |
| `_cache_file` | `pathlib.Path` | Path to JSON cache file |
| `_lock_file` | `str` | Path to file lock for process-safety |
| `_write_queue` | `queue.Queue` | Queue for async write requests |
| `_writer_thread` | `threading.Thread` | Background thread for async writes |

```mermaid
sequenceDiagram
    participant Client
    participant OnlineSearchEngine
    participant InMemoryCache
    participant FileLock
    participant JSONFile
    participant AsyncWriter

    Client->>OnlineSearchEngine: "execute(query)"
    OnlineSearchEngine->>OnlineSearchEngine: "_check_cache_update()"
    OnlineSearchEngine->>JSONFile: "Check modification time"
    
    alt "File modified by another process"
        OnlineSearchEngine->>FileLock: "_acquire_file_lock()"
        FileLock-->>OnlineSearchEngine: "lock_fd"
        OnlineSearchEngine->>JSONFile: "Load updated cache"
        OnlineSearchEngine->>InMemoryCache: "Update _cache"
        OnlineSearchEngine->>FileLock: "_release_file_lock(lock_fd)"
    end
    
    OnlineSearchEngine->>InMemoryCache: "Check if query in _cache"
    
    alt "Cache hit"
        InMemoryCache-->>OnlineSearchEngine: "Cached result"
        OnlineSearchEngine-->>Client: "Return cached result"
    else "Cache miss"
        OnlineSearchEngine->>OnlineSearchEngine: "_make_request(query)"
        OnlineSearchEngine->>InMemoryCache: "Store result in _cache"
        
        alt "Async write enabled"
            OnlineSearchEngine->>AsyncWriter: "Queue write request"
            AsyncWriter->>FileLock: "_acquire_file_lock()"
            AsyncWriter->>JSONFile: "_save_cache_sync()"
            AsyncWriter->>FileLock: "_release_file_lock()"
        else "Sync write"
            OnlineSearchEngine->>FileLock: "_acquire_file_lock()"
            OnlineSearchEngine->>JSONFile: "_save_cache_sync()"
            OnlineSearchEngine->>FileLock: "_release_file_lock()"
        end
        
        OnlineSearchEngine-->>Client: "Return new result"
    end
```

Sources: [search_r1/search/bing_search_server.py:34-149](), [search_r1/search/bing_search_server.py:398-448]()

### Thread-Safety Mechanism

The file-based cache uses `threading.Lock` to ensure thread-safe access to the in-memory `_cache` dictionary. All cache reads and writes acquire this lock:

**Lock Usage Pattern:**

```python
# Example from execute() method
with self._cache_lock:
    if query in self._cache:
        return self._cache[query]
```

The lock is acquired in:
- [search_r1/search/bing_search_server.py:416-419]() - Cache lookup
- [search_r1/search/bing_search_server.py:437-438]() - Cache update
- [search_r1/search/bing_search_server.py:225-226]() - Cache loading
- [search_r1/search/bing_search_server.py:294-295]() - Cache save preparation

Sources: [search_r1/search/bing_search_server.py:79-83](), [search_r1/search/bing_search_server.py:414-442]()

### Process-Safety with File Locks

To prevent cache corruption when multiple processes access the same cache file, the implementation uses `fcntl.flock()` for file-level locking. This ensures atomic read-modify-write operations across processes.

```mermaid
graph LR
    subgraph "Process-Safety Flow"
        ACQUIRE["_acquire_file_lock()<br/>fcntl.LOCK_EX"]
        OPERATION["Read/Write Cache File<br/>Merge with existing data"]
        RELEASE["_release_file_lock()<br/>fcntl.LOCK_UN"]
        
        ACQUIRE --> OPERATION
        OPERATION --> RELEASE
    end
    
    subgraph "Lock Acquisition Details"
        OPEN["open(lock_file, 'w+')"]
        TRY_LOCK["fcntl.flock(LOCK_EX | LOCK_NB)"]
        RETRY["Sleep 0.1s and retry"]
        TIMEOUT["Timeout after 10s"]
        
        OPEN --> TRY_LOCK
        TRY_LOCK -->|"EWOULDBLOCK"| RETRY
        RETRY --> TRY_LOCK
        TRY_LOCK -->|"Success"| ACQUIRE
        TRY_LOCK -->|"Timeout"| TIMEOUT
    end
```

**Key Methods:**

- `_acquire_file_lock(timeout=10)` [search_r1/search/bing_search_server.py:150-183]() - Acquires exclusive lock with timeout
- `_release_file_lock(lock_fd)` [search_r1/search/bing_search_server.py:185-203]() - Releases lock and closes file descriptor

The lock file path is created as `{cache_file}.lock` [search_r1/search/bing_search_server.py:114]().

Sources: [search_r1/search/bing_search_server.py:150-203]()

### Asynchronous Cache Writing

The file-based implementation supports asynchronous cache writing to minimize latency on cache updates. When enabled, cache writes are queued and processed by a background thread.

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `async_cache_write` | `True` | Enable/disable async writing |
| `cache_refresh_interval` | `15.0` | Seconds between cache file modification checks |

```mermaid
graph TB
    subgraph "Async Writer Thread"
        THREAD_START["_cache_writer_thread starts<br/>Daemon thread"]
        WAIT_QUEUE["Wait for write request<br/>_write_queue.get(timeout=1.0)"]
        SAVE["_save_cache_sync()<br/>Acquire lock and write"]
        TASK_DONE["_write_queue.task_done()"]
        LOOP_CHECK["Check _stop_writer event"]
        
        THREAD_START --> WAIT_QUEUE
        WAIT_QUEUE -->|"Request received"| SAVE
        SAVE --> TASK_DONE
        TASK_DONE --> LOOP_CHECK
        WAIT_QUEUE -->|"Timeout"| LOOP_CHECK
        LOOP_CHECK -->|"Not stopped"| WAIT_QUEUE
        LOOP_CHECK -->|"Stopped"| EXIT["Thread exits"]
    end
    
    subgraph "Main Thread"
        UPDATE_CACHE["Update _cache with new result"]
        QUEUE_WRITE["_write_queue.put(True, block=False)"]
        
        UPDATE_CACHE --> QUEUE_WRITE
    end
    
    subgraph "Cleanup on Exit"
        ATEXIT["atexit.register(_cleanup)"]
        STOP_EVENT["Set _stop_writer event"]
        FINAL_SYNC["Perform final _save_cache_sync()"]
        JOIN["Join writer thread (timeout=5.0s)"]
        
        ATEXIT --> STOP_EVENT
        STOP_EVENT --> FINAL_SYNC
        FINAL_SYNC --> JOIN
    end
```

**Implementation Details:**

- Writer thread initialization: [search_r1/search/bing_search_server.py:116-125]()
- Writer thread main loop: [search_r1/search/bing_search_server.py:136-148]()
- Queue write request: [search_r1/search/bing_search_server.py:268-278]()
- Cleanup on exit: [search_r1/search/bing_search_server.py:127-134]()

Sources: [search_r1/search/bing_search_server.py:116-148](), [search_r1/search/bing_search_server.py:268-278]()

### Cache File Merging Strategy

When saving the cache, the implementation merges the in-memory cache with any existing cache file content to preserve updates from other processes:

```mermaid
sequenceDiagram
    participant Thread as "Writer Thread"
    participant InMemory as "In-Memory Cache"
    participant TempFile as "Temp File (.tmp)"
    participant DiskCache as "Cache File (.json)"
    
    Thread->>InMemory: "Create cache_copy = dict(_cache)"
    Thread->>DiskCache: "Check if cache file exists"
    
    alt "Cache file exists"
        Thread->>DiskCache: "Read existing_cache"
        Thread->>Thread: "existing_cache.update(cache_copy)"
        Thread->>Thread: "merged_cache = existing_cache"
    else "Cache file doesn't exist"
        Thread->>Thread: "merged_cache = cache_copy"
    end
    
    Thread->>TempFile: "json.dump(merged_cache)"
    Thread->>TempFile: "temp_file.replace(cache_file)"
    Note over TempFile,DiskCache: "Atomic rename operation"
    Thread->>InMemory: "Update _cache = merged_cache"
```

The merge logic is implemented in `_merge_with_existing_cache()` [search_r1/search/bing_search_server.py:320-341]() and called during `_save_cache_sync()` [search_r1/search/bing_search_server.py:280-318]().

Sources: [search_r1/search/bing_search_server.py:280-341]()

### Cache Refresh and Multi-Process Synchronization

The file-based cache periodically checks if the cache file has been modified by another process and reloads it if necessary. This enables multiple processes to share the same cache file.

**Refresh Logic:**

1. Check is rate-limited to `cache_refresh_interval` seconds [search_r1/search/bing_search_server.py:249-250]()
2. Compare current modification time with recorded `_cache_mod_time` [search_r1/search/bing_search_server.py:258-259]()
3. If file is newer, reload cache via `_load_cache()` [search_r1/search/bing_search_server.py:260-261]()

This check is performed at the beginning of every `execute()` call [search_r1/search/bing_search_server.py:413]().

Sources: [search_r1/search/bing_search_server.py:240-266](), [search_r1/search/bing_search_server.py:398-448]()

## Redis-Based Cache Implementation

### Architecture

The Redis-based implementation in [search_r1/search/bing_search_server_redis.py]() uses Redis as the primary cache storage, with periodic persistence to JSON files for durability.

**Key Components:**

| Component | Class/Type | Purpose |
|-----------|------------|---------|
| `OnlineSearchEngine` | Class | Main search engine with Redis client |
| `RedisCacheManager` | Class | Manages Redis-to-JSON synchronization |
| `redis_client` | `redis.Redis` | Redis connection with `decode_responses=True` |
| `_sync_thread` | `threading.Thread` | Background thread for periodic sync |

```mermaid
graph TB
    subgraph "OnlineSearchEngine"
        EXECUTE["execute(query)"]
        REDIS_GET["redis_client.get(query)"]
        REDIS_SET["redis_client.set(query, result, ex=30d)"]
        API_CALL["_make_request(query)"]
        
        EXECUTE --> REDIS_GET
        REDIS_GET -->|"Cache hit"| RETURN_CACHED["Return cached result"]
        REDIS_GET -->|"Cache miss"| API_CALL
        API_CALL --> REDIS_SET
        REDIS_SET --> RETURN_NEW["Return new result"]
    end
    
    subgraph "RedisCacheManager"
        INIT["__init__(redis_client, cache_file, sync_interval)"]
        PERIODIC_SYNC["_periodic_sync()<br/>Background thread"]
        SYNC_TO_JSON["sync_to_json()<br/>Dump Redis to JSON"]
        LOAD_FROM_JSON["load_from_json()<br/>Warm cache from JSON"]
        
        INIT --> PERIODIC_SYNC
        PERIODIC_SYNC -->|"Every sync_interval"| SYNC_TO_JSON
        INIT -.optional.-> LOAD_FROM_JSON
    end
    
    subgraph "Storage"
        REDIS_MEM[("Redis In-Memory<br/>Primary Cache")]
        JSON_FILE[("JSON File<br/>Backup/Persistence")]
    end
    
    REDIS_GET --> REDIS_MEM
    REDIS_SET --> REDIS_MEM
    SYNC_TO_JSON --> REDIS_MEM
    SYNC_TO_JSON --> JSON_FILE
    LOAD_FROM_JSON --> JSON_FILE
    LOAD_FROM_JSON --> REDIS_MEM
```

Sources: [search_r1/search/bing_search_server_redis.py:28-129](), [search_r1/search/bing_search_server_redis.py:133-292]()

### Redis Client Integration

The Redis-based implementation uses a dedicated Redis client with connection retry logic to handle initialization delays.

**Connection Setup:**

```python
# From bing_search_server_redis.py
redis_client = connect_to_redis_with_retry(args.redis_host, args.redis_port)
```

The `connect_to_redis_with_retry()` function [search_r1/search/bing_search_server_redis.py:300-320]() handles:
- `redis.exceptions.BusyLoadingError` - Redis is loading data from disk
- `redis.exceptions.ConnectionError` - Connection failures
- Retry logic: 20 attempts with 3-second delays

**Default Configuration:**

| Parameter | Default Value |
|-----------|---------------|
| `redis_host` | `'localhost'` |
| `redis_port` | `6397` |
| `decode_responses` | `True` |

Sources: [search_r1/search/bing_search_server_redis.py:300-345]()

### Cache Lookup Flow

The Redis cache lookup in `execute()` method is straightforward:

```mermaid
sequenceDiagram
    participant Client
    participant Engine as "OnlineSearchEngine"
    participant Redis
    participant BrightdataAPI
    
    Client->>Engine: "execute(query)"
    Engine->>Engine: "Clean query (strip quotes)"
    
    Engine->>Redis: "get(query)"
    
    alt "Cache hit (cached_result exists)"
        Redis-->>Engine: "Cached result string"
        Engine-->>Client: "Return cached result"
    else "Cache miss (None returned)"
        Engine->>BrightdataAPI: "_make_request(query)"
        BrightdataAPI-->>Engine: "API response"
        Engine->>Engine: "_extract_and_format_results()"
        Engine->>Redis: "set(query, result, ex=2592000)"
        Note over Engine,Redis: "TTL = 30 days"
        Engine-->>Client: "Return new result"
    end
```

**Key Implementation Points:**

- Cache lookup: [search_r1/search/bing_search_server_redis.py:210-213]()
- Cache storage: [search_r1/search/bing_search_server_redis.py:229-233]()
- TTL (Time To Live): 30 days = `30*24*60*60` seconds [search_r1/search/bing_search_server_redis.py:231]()
- Connection error handling: [search_r1/search/bing_search_server_redis.py:214-217](), [search_r1/search/bing_search_server_redis.py:232-233]()

Sources: [search_r1/search/bing_search_server_redis.py:193-243]()

### RedisCacheManager: Periodic Persistence

The `RedisCacheManager` class provides automatic backup of Redis cache to JSON files. This ensures cache durability across Redis restarts.

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__(redis_client, cache_file, sync_interval)"
    
    Initialized --> Running: "Start _sync_thread (daemon)"
    
    state Running {
        [*] --> Waiting
        Waiting --> Syncing: "After sync_interval seconds"
        Syncing --> Waiting: "sync_to_json() complete"
        
        state Syncing {
            [*] --> ScanKeys: "redis_client.scan_iter('*')"
            ScanKeys --> BatchGet: "redis_client.mget(all_keys)"
            BatchGet --> WriteTemp: "Write to {cache_file}.tmp"
            WriteTemp --> AtomicReplace: "temp_file.replace(cache_file)"
            AtomicReplace --> [*]
        }
    }
    
    Running --> FinalSync: "atexit / stop_and_sync()"
    FinalSync --> [*]: "Thread joins, program exits"
```

**Core Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `__init__()` | Initialize manager, start sync thread | [search_r1/search/bing_search_server_redis.py:34-52]() |
| `_periodic_sync()` | Background worker loop | [search_r1/search/bing_search_server_redis.py:54-58]() |
| `sync_to_json()` | Dump Redis to JSON atomically | [search_r1/search/bing_search_server_redis.py:60-91]() |
| `load_from_json()` | Warm cache from JSON on startup | [search_r1/search/bing_search_server_redis.py:93-119]() |
| `stop_and_sync()` | Cleanup on exit | [search_r1/search/bing_search_server_redis.py:121-128]() |

**Atomic Write Strategy:**

To prevent corruption, the sync operation writes to a temporary file first:

```python
# From sync_to_json()
temp_file = self.cache_file.with_suffix('.tmp')
with open(temp_file, "w", encoding="utf-8") as f:
    json.dump(cache_data, f, ensure_ascii=False, indent=2)
temp_file.replace(self.cache_file)  # Atomic rename
```

Sources: [search_r1/search/bing_search_server_redis.py:28-129]()

### Cache Warming on Startup

The Redis implementation supports cache warming - loading the JSON cache into Redis on startup. This is useful after Redis restarts or when deploying new instances.

**Usage:**

```bash
python bing_search_server_redis.py \
    --api_key YOUR_KEY \
    --cache_file search_cache_redis.json \
    --warm_cache_on_start
```

**Implementation Flow:**

1. Check if cache file exists [search_r1/search/bing_search_server_redis.py:97-99]()
2. Load JSON data [search_r1/search/bing_search_server_redis.py:104-105]()
3. Use Redis pipeline for bulk insertion [search_r1/search/bing_search_server_redis.py:107-111]()
4. Execute pipeline atomically [search_r1/search/bing_search_server_redis.py:111]()

The pipeline approach minimizes round-trip time by batching all SET operations into a single network call.

Sources: [search_r1/search/bing_search_server_redis.py:93-119](), [search_r1/search/bing_search_server_redis.py:356-357]()

## Cache Merge Utility

The `merge_cache.py` script provides a command-line utility to merge two JSON cache files. This is useful for combining caches from different servers or backup files.

**Usage:**

```bash
python search_r1/search/merge_cache.py file1.json file2.json output.json
```

**Merge Strategy:**

The utility performs a dictionary merge where file2 values overwrite file1 values for duplicate keys:

```python
merged_cache = data1.copy()
merged_cache.update(data2)  # file2 overwrites file1
```

```mermaid
graph LR
    FILE1["File 1<br/>{query1: result1, query2: result2}"]
    FILE2["File 2<br/>{query2: result2_new, query3: result3}"]
    MERGED["Merged Output<br/>{query1: result1, query2: result2_new, query3: result3}"]
    
    FILE1 --> MERGE["merge_json_files()"]
    FILE2 --> MERGE
    MERGE --> MERGED
```

**Error Handling:**

- `FileNotFoundError` - Input file doesn't exist [search_r1/search/merge_cache.py:15-17](), [search_r1/search/merge_cache.py:29-31]()
- `json.JSONDecodeError` - Invalid JSON format [search_r1/search/merge_cache.py:18-20](), [search_r1/search/merge_cache.py:32-34]()
- Type validation - Ensures both files contain JSON objects (dictionaries) [search_r1/search/merge_cache.py:12-14](), [search_r1/search/merge_cache.py:26-28]()
- `IOError` - Cannot write output file [search_r1/search/merge_cache.py:47-49]()

Sources: [search_r1/search/merge_cache.py:1-62]()

## Comparison and Selection Guide

### Performance Characteristics

| Aspect | File-Based Cache | Redis-Based Cache |
|--------|------------------|-------------------|
| **Lookup Speed** | O(1) in-memory, periodic file I/O for sync | O(1) in-memory (Redis) |
| **Write Latency** | Low (async mode) to Medium (sync mode) | Very Low (in-memory only) |
| **Multi-Process** | Supported via file locks (slower) | Native support (fast) |
| **Persistence** | Immediate or async to disk | Periodic background sync |
| **Memory Usage** | Duplicate (in-process + file) | Shared (Redis process) |
| **Dependencies** | None (stdlib only) | Redis server required |

### Configuration Comparison

**File-Based Cache Arguments:**

```bash
python bing_search_server.py \
    --api_key YOUR_KEY \
    --cache_file ~/.verl_cache/bing_search_cache.json \
    --async_cache_write True \
    --cache_refresh_interval 15.0
```

**Redis-Based Cache Arguments:**

```bash
python bing_search_server_redis.py \
    --api_key YOUR_KEY \
    --redis_host localhost \
    --redis_port 6397 \
    --cache_file search_cache_redis.json \
    --cache_sync_interval 1800.0 \
    --warm_cache_on_start
```

### Use Case Recommendations

```mermaid
graph TD
    START["Cache Implementation Selection"]
    
    START --> Q1{"Multiple processes<br/>or containers?"}
    
    Q1 -->|"No (single process)"| Q2{"Need guaranteed<br/>persistence?"}
    Q1 -->|"Yes"| REDIS["Use Redis-Based Cache<br/>bing_search_server_redis.py"]
    
    Q2 -->|"Yes (every write)"| FILE_SYNC["Use File-Based Cache<br/>async_cache_write=False"]
    Q2 -->|"No (periodic OK)"| FILE_ASYNC["Use File-Based Cache<br/>async_cache_write=True"]
    
    REDIS --> REDIS_BENEFITS["Benefits:<br/>- Shared cache across processes<br/>- Fast concurrent access<br/>- Native TTL support"]
    
    FILE_SYNC --> FILE_SYNC_BENEFITS["Benefits:<br/>- No external dependencies<br/>- Immediate durability<br/>- Simple deployment"]
    
    FILE_ASYNC --> FILE_ASYNC_BENEFITS["Benefits:<br/>- No external dependencies<br/>- Low write latency<br/>- Simple deployment"]
```

Sources: [search_r1/search/bing_search_server.py:19-30](), [search_r1/search/bing_search_server_redis.py:324-340]()

### Manual Cache Management Endpoints

The Redis-based implementation provides an additional endpoint for manual cache synchronization:

```python
@app.post("/sync_cache")
def sync_cache_endpoint():
    cache_manager.sync_to_json()
    return {"message": "Cache sync from Redis to JSON initiated."}
```

This endpoint allows administrators to trigger immediate cache backup before server shutdown or maintenance.

Sources: [search_r1/search/bing_search_server_redis.py:377-380]()

---

