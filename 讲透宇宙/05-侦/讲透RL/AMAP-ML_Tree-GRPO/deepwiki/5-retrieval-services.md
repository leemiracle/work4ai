<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 5 Retrieval Services · fetched 2026-12-07 -->

# Retrieval Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [local_retrieval_launch.sh](local_retrieval_launch.sh)
- [search_r1/search/bing_search_server.py](search_r1/search/bing_search_server.py)
- [search_r1/search/bing_search_server_redis.py](search_r1/search/bing_search_server_redis.py)

</details>



## Purpose and Scope

This page documents the information retrieval backends that provide external knowledge to the LLM agent during Tree-GRPO training. The retrieval services enable the agent to execute search actions in response to `<search>` tags and receive contextualized information via `<information>` tags.

Two independent retrieval services are provided:
- **Local Retrieval Server**: Dense retrieval over a Wikipedia corpus using E5 embeddings and FAISS indexing
- **Bing Search Server**: Web search via Brightdata API with sophisticated caching strategies

For information about how these services are initialized and used during training, see [Getting Started](#2). For details on how the generation managers interact with retrieval services, see [Tree Search Manager](#3.1.1) and [LLM Agent Components](#3.3).

---

## System Architecture

The retrieval services operate as independent HTTP servers that are accessed by the RL training processes during trajectory generation. Each service exposes a REST API endpoint that accepts batches of search queries and returns formatted results.

### Service Design Principles

| Principle | Rationale |
|-----------|-----------|
| **Process Isolation** | Retrieval servers run in separate Python environment (3.10.13) to avoid dependency conflicts with RL training environment (3.12.9) |
| **HTTP Communication** | REST API enables language-agnostic communication and horizontal scaling |
| **Batch Processing** | Services accept multiple queries simultaneously to amortize network overhead |
| **Aggressive Caching** | Both local and web search results are cached to minimize latency and API costs |

Sources: System architecture diagrams, [local_retrieval_launch.sh:1-18](), [search_r1/search/bing_search_server.py:1-552]()

---

### Service Communication Flow

```mermaid
sequenceDiagram
    participant LLM as "LLMGenerationTreeSearchManager"
    participant HTTP as "HTTP Client"
    participant API as "FastAPI Server<br/>(Local or Bing)"
    participant Cache as "Cache Layer"
    participant Backend as "Search Backend<br/>(FAISS or Brightdata)"
    
    LLM->>HTTP: "POST /retrieve<br/>{queries: [query1, query2, ...]}"
    HTTP->>API: "SearchRequest"
    API->>Cache: "Check cache for each query"
    
    alt "Cache Hit"
        Cache-->>API: "Cached results"
    else "Cache Miss"
        API->>Backend: "Execute search"
        Backend-->>API: "Raw results"
        API->>Cache: "Store results"
    end
    
    API->>API: "Format results"
    API-->>HTTP: "{result: [result1, result2, ...]}"
    HTTP-->>LLM: "Formatted search results"
```

**Diagram: HTTP-based Communication Between Generation Manager and Retrieval Services**

Both retrieval services implement the same REST API contract, making them interchangeable from the training code's perspective. The generation managers simply make HTTP POST requests to `http://<host>:<port>/retrieve` without needing to know implementation details.

Sources: [search_r1/search/bing_search_server.py:542-545](), [search_r1/search/bing_search_server_redis.py:371-374]()

---

## Common API Interface

Both retrieval services expose identical FastAPI endpoints to ensure compatibility with the training pipeline.

### Request Format

```python
class SearchRequest(BaseModel):
    queries: List[str]
```

The request body contains a list of search query strings. Queries are processed concurrently using thread pools.

**Example Request:**
```json
{
  "queries": [
    "What is the capital of France?",
    "When was the Eiffel Tower built?"
  ]
}
```

### Response Format

```python
{
  "result": List[str]
}
```

The response contains a list of formatted search results, with one entry per query. Each result is a formatted string containing multiple search snippets.

**Example Response:**
```json
{
  "result": [
    "Page 1: Paris is the capital and most populous city of France...\nPage 2: The city is located on the Seine River...",
    "Page 1: The Eiffel Tower was built from 1887 to 1889...\nPage 2: It was designed by engineer Gustave Eiffel..."
  ]
}
```

Sources: [search_r1/search/bing_search_server.py:525-545](), [search_r1/search/bing_search_server_redis.py:297-374]()

---

## Local Retrieval Server

The local retrieval server provides dense retrieval over a pre-built Wikipedia corpus using E5 embeddings and FAISS vector indexing. This service is optimized for single-hop and multi-hop question answering tasks.

### Launch Configuration

The server is launched via shell script with the following configuration parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `index_path` | Path to FAISS index file | `directory-to-index/e5_Flat.index` |
| `corpus_path` | Path to Wikipedia corpus JSONL | `directory-to-wikicorpus/wiki-18.jsonl` |
| `topk` | Number of documents to retrieve per query | `3` |
| `retriever_name` | Embedding model identifier | `e5` |
| `retriever_model` | Path to E5 model checkpoint | `directory-to-model/e5-base-v2` |
| `faiss_gpu` | Enable GPU acceleration for FAISS | Flag (boolean) |

**Launch Command:**
```bash
python search_r1/search/retrieval_server.py \
    --index_path $index_file \
    --corpus_path $corpus_file \
    --topk 3 \
    --retriever_name $retriever_name \
    --retriever_model $retriever_path \
    --faiss_gpu
```

Sources: [local_retrieval_launch.sh:1-18]()

### Architecture Components

```mermaid
graph TB
    REQ["POST /retrieve<br/>SearchRequest"]
    ENCODE["Query Encoding<br/>(E5 Model)"]
    FAISS["FAISS Index<br/>(e5_Flat.index)"]
    CORPUS["Wikipedia Corpus<br/>(wiki-18.jsonl)"]
    FORMAT["Result Formatting"]
    RESP["Response<br/>{result: [...]}"]
    
    REQ --> ENCODE
    ENCODE --> FAISS
    FAISS --> CORPUS
    CORPUS --> FORMAT
    FORMAT --> RESP
    
    FAISS -.."topk=3".-> CORPUS
```

**Diagram: Local Retrieval Server Processing Pipeline**

The local server operates by:
1. Encoding incoming queries using the E5 embedding model
2. Performing approximate nearest neighbor search in the FAISS index
3. Retrieving the top-k most relevant document IDs
4. Fetching full document content from the corpus JSONL file
5. Formatting documents into readable text snippets

### Data Requirements

The local retrieval server requires two pre-built artifacts:

1. **FAISS Index** (`e5_Flat.index`): Contains dense vector embeddings for all Wikipedia passages
2. **Corpus File** (`wiki-18.jsonl`): Contains the full text of Wikipedia articles in JSONL format

These files are downloaded during the data preparation phase. See [Dataset Download](#4.1) for details on obtaining these artifacts.

Sources: [local_retrieval_launch.sh:7-10]()

---

## Bing Search Server

The Bing search server provides web search capabilities via the Brightdata API. Two implementations are provided with different caching strategies: file-based and Redis-based.

### Core Search Engine

Both implementations use the `OnlineSearchEngine` class to handle API communication and result formatting.

#### Configuration Parameters

```python
OnlineSearchEngine(
    api_key: str,              # Brightdata API key
    zone: str = "serp_api1",   # Brightdata zone name
    max_results: int = 10,     # Number of results to return
    result_length: int = 1000, # Max snippet length
    location: str = "cn",      # Country code for localization
    tool_retry_count: int = 3, # Retry attempts on failure
)
```

Sources: [search_r1/search/bing_search_server.py:46-70]()

### Search Execution Flow

```mermaid
flowchart LR
    QUERY["Query String"]
    CLEAN["Clean Query<br/>(remove quotes)"]
    LANG["Language Detection<br/>(langid)"]
    PARAMS["URL Parameters<br/>(mkt, setLang)"]
    API["Brightdata API<br/>(POST request)"]
    PARSE["Parse JSON Response"]
    EXTRACT["Extract Organic Results"]
    FORMAT["Format Results<br/>(Page 1: ..., Page 2: ...)"]
    RETURN["Return String"]
    
    QUERY --> CLEAN
    CLEAN --> LANG
    LANG --> PARAMS
    PARAMS --> API
    API --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> FORMAT
    FORMAT --> RETURN
```

**Diagram: Bing Search Query Processing Pipeline**

Sources: [search_r1/search/bing_search_server.py:353-495]()

### Language Detection and Localization

The search engine automatically detects query language using `langid` and adjusts search parameters accordingly:

```python
lang_code, lang_confidence = langid.classify(query)
if lang_code == 'zh':
    mkt, setLang = "zh-CN", "zh"
else:
    mkt, setLang = "en-US", "en"
```

This ensures that Chinese queries return Chinese results and English queries return English results.

Sources: [search_r1/search/bing_search_server.py:365-369]()

### Retry Mechanism

The `execute_with_retry` method provides fault tolerance by retrying failed searches up to `tool_retry_count` times:

```mermaid
stateDiagram-v2
    [*] --> Attempt
    Attempt --> CheckResult: "execute()"
    CheckResult --> Success: "result exists"
    CheckResult --> Retry: "empty/error"
    Retry --> Attempt: "retry < tool_retry_count"
    Retry --> Failure: "retry >= tool_retry_count"
    Success --> [*]
    Failure --> [*]
```

**Diagram: Search Retry State Machine**

Sources: [search_r1/search/bing_search_server.py:497-513]()

### Batch Processing

The `batch_search` method processes multiple queries concurrently using `ThreadPoolExecutor`:

```python
def batch_search(self, queries: List[str]):
    results = []
    with ThreadPoolExecutor() as executor:
        for result in executor.map(self.execute_with_retry, queries):
            results.append(result)
    return results
```

This parallelization significantly reduces total processing time when handling multiple queries from a training batch.

Sources: [search_r1/search/bing_search_server.py:514-519]()

---

## Cache Implementations

To minimize API costs and improve latency, the Bing search server implements two caching strategies.

### File-Based Caching

The file-based implementation ([bing_search_server.py]()) stores cache in a JSON file with thread-safe and process-safe access controls.

#### Cache Structure

```mermaid
graph TB
    MEM["In-Memory Cache<br/>(dict)"]
    LOCK["Threading Lock<br/>(cache_lock)"]
    QUEUE["Write Queue<br/>(async mode)"]
    WORKER["Background Writer Thread"]
    FLOCK["File Lock<br/>(fcntl)"]
    JSON["JSON Cache File<br/>(.verl_cache/bing_search_cache.json)"]
    
    MEM --- LOCK
    LOCK --> QUEUE
    QUEUE --> WORKER
    WORKER --> FLOCK
    FLOCK --> JSON
    
    MEM -.."sync mode".-> FLOCK
```

**Diagram: File-Based Cache Architecture**

Sources: [search_r1/search/bing_search_server.py:79-96]()

#### Synchronization Mechanisms

The file-based cache uses multiple synchronization layers:

| Layer | Mechanism | Purpose |
|-------|-----------|---------|
| **Thread Safety** | `threading.Lock` | Protects in-memory cache from concurrent access within process |
| **Process Safety** | File locks (`fcntl.flock`) | Prevents race conditions when multiple processes access cache file |
| **Atomicity** | Temporary file + replace | Ensures cache file is never corrupted by partial writes |
| **Freshness Check** | Modification time tracking | Detects when other processes update the cache file |

Sources: [search_r1/search/bing_search_server.py:150-318]()

#### Asynchronous Write Mode

When `async_cache_write=True`, cache updates are queued and written by a background thread:

```python
def _cache_writer_thread(self) -> None:
    while not self._stop_writer.is_set():
        try:
            _ = self._write_queue.get(timeout=1.0)
            self._save_cache_sync()
            self._write_queue.task_done()
        except queue.Empty:
            continue
```

This decouples search execution from disk I/O, improving request throughput.

Sources: [search_r1/search/bing_search_server.py:136-148]()

#### Cache Refresh Strategy

The file-based cache periodically checks if the cache file has been modified by other processes:

```python
def _check_cache_update(self) -> bool:
    now = time.time()
    if now - self._last_cache_check < self._cache_refresh_interval:
        return False
    
    current_mod_time = os.path.getmtime(self._cache_file)
    if current_mod_time > self._cache_mod_time:
        print(f"Cache file update detected, reloading")
        self._load_cache()
        return True
```

This enables cache sharing across distributed training processes without requiring a separate cache server.

Sources: [search_r1/search/bing_search_server.py:240-266]()

---

### Redis-Based Caching

The Redis implementation ([bing_search_server_redis.py]()) uses Redis as a high-performance shared cache with periodic JSON persistence.

#### Architecture Overview

```mermaid
graph TB
    API["OnlineSearchEngine"]
    REDIS["Redis Server<br/>(in-memory)"]
    MGR["RedisCacheManager"]
    SYNC["Periodic Sync Thread"]
    JSON["JSON Persistence File"]
    
    API -->|"get/set"| REDIS
    MGR -->|"manages"| REDIS
    MGR --> SYNC
    SYNC -->|"every sync_interval"| JSON
    JSON -.."on startup".-> REDIS
```

**Diagram: Redis-Based Cache Architecture**

Sources: [search_r1/search/bing_search_server_redis.py:28-129]()

#### RedisCacheManager Class

The `RedisCacheManager` handles persistence of Redis cache to JSON files:

```python
class RedisCacheManager:
    def __init__(
        self,
        redis_client: redis.Redis,
        cache_file: str,
        sync_interval_seconds: float = 3600.0,
    ):
        # Start background sync thread
        self._sync_thread = threading.Thread(
            target=self._periodic_sync,
            daemon=True,
            name="BingSearchCacheWriter"
        )
        self._sync_thread.start()
        atexit.register(self.stop_and_sync)
```

Sources: [search_r1/search/bing_search_server_redis.py:34-51]()

#### Redis Connection with Retry

The Redis implementation includes robust connection handling:

```python
def connect_to_redis_with_retry(host, port, retries=20, delay=3):
    for i in range(retries):
        try:
            redis_client = redis.Redis(host=host, port=port, decode_responses=True)
            redis_client.ping()
            return redis_client
        except redis.exceptions.BusyLoadingError:
            print(f"Redis is loading data. Retrying...")
            time.sleep(delay)
        except redis.exceptions.ConnectionError:
            print(f"Could not connect to Redis. Retrying...")
            time.sleep(delay)
```

This handles cases where Redis is still loading data from disk on startup.

Sources: [search_r1/search/bing_search_server_redis.py:300-320]()

#### Cache Warming

The Redis implementation supports cache warming on startup:

```python
def load_from_json(self):
    with open(self.cache_file, "r") as f:
        cache_data = json.load(f)
    
    pipeline = self.redis_client.pipeline()
    for key, value in cache_data.items():
        pipeline.set(key, value)
    pipeline.execute()
```

This pre-populates Redis with previously cached results, ensuring cache hits from the first query.

Sources: [search_r1/search/bing_search_server_redis.py:93-114]()

#### Periodic Synchronization

The manager runs a background thread that periodically dumps Redis to JSON:

```python
def _periodic_sync(self):
    while not self._stop_event.wait(self.sync_interval):
        print("Performing periodic Redis to JSON sync...")
        self.sync_to_json()
```

This provides durability while maintaining the performance of in-memory caching.

Sources: [search_r1/search/bing_search_server_redis.py:54-58]()

---

### Cache Strategy Comparison

| Feature | File-Based Cache | Redis-Based Cache |
|---------|------------------|-------------------|
| **Performance** | Moderate (disk I/O on cache miss) | High (in-memory access) |
| **Concurrency** | Limited (file locks) | Excellent (Redis handles concurrency) |
| **Setup Complexity** | Low (no external dependencies) | Moderate (requires Redis server) |
| **Scalability** | Single machine | Multi-machine via Redis clustering |
| **Durability** | Immediate (writes to disk) | Periodic (configurable sync interval) |
| **Memory Usage** | Low (only in-memory during writes) | High (full cache in Redis) |

**Recommendation:** Use file-based caching for single-node experiments and Redis-based caching for distributed training across multiple nodes.

Sources: [search_r1/search/bing_search_server.py:34-96](), [search_r1/search/bing_search_server_redis.py:28-129]()

---

## Service Integration

Both retrieval services are designed to be launched independently before starting RL training. The training scripts communicate with these services via HTTP endpoints.

### Typical Deployment Pattern

```mermaid
graph LR
    subgraph "Node 1"
        LOCAL["Local Retrieval Server<br/>:8001"]
    end
    
    subgraph "Node 2"
        BING["Bing Search Server<br/>:8000"]
        REDIS["Redis Server<br/>:6397"]
        BING -.-> REDIS
    end
    
    subgraph "Node 3-N"
        TRAIN["RL Training Processes"]
    end
    
    TRAIN -->|"HTTP"| LOCAL
    TRAIN -->|"HTTP"| BING
```

**Diagram: Multi-Node Deployment Architecture**

The retrieval services can run on separate nodes from the training processes, allowing for resource optimization and horizontal scaling.

Sources: [local_retrieval_launch.sh:1-18](), [search_r1/search/bing_search_server_redis.py:323-384]()

---

