<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Update Methods · fetched 2026-11-19 -->

# Update Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



## Purpose and Scope

This page documents the four update-related methods in the `LightMemory` class that handle persistence and consolidation of memory entries. These methods control how new memories are indexed into the vector database and how existing memories are merged or deleted over time.

For conceptual understanding of update strategies, see [Online vs Offline Updates](#6.1). For memory consolidation theory, see [Memory Consolidation](#6.2). For practical usage examples, see [Running Offline Updates](#6.4).

**Covered Methods:**
- `online_update()` - Immediate indexing of new memories (currently placeholder)
- `offline_update()` - Batch indexing and optional triggering of consolidation
- `construct_update_queue_all_entries()` - Build similarity queues for all entries
- `offline_update_all_entries()` - Consolidate memories based on update queues

Sources: [src/lightmem/memory/lightmem.py:342-554]()

---

## Update Strategy Overview

The update mode is controlled by the `update` field in `BaseMemoryConfigs` and can be set to `"online"` or `"offline"`. The selected strategy determines which update method is invoked after `add_memory()` extracts new memory entries.

| Strategy | Trigger Point | Method Called | Behavior |
|----------|---------------|---------------|----------|
| `"online"` | After each `add_memory()` | `online_update()` | Immediate indexing (placeholder implementation) |
| `"offline"` | After each `add_memory()` | `offline_update()` | Batch indexing with optional consolidation triggers |

**Invocation from add_memory():**

The update method is called at the end of `add_memory()` after memory extraction completes:

```python
# From add_memory() method
if self.config.update == "online":
    self.online_update(memory_entries)
elif self.config.update == "offline":
    self.offline_update(memory_entries)
```

Sources: [src/lightmem/memory/lightmem.py:335-340](), [src/lightmem/configs/base.py](), [README.md:283]()

---

## Update Method Invocation Flow

```mermaid
flowchart TD
    AddMemory["add_memory()"]
    ConfigCheck{"config.update?"}
    OnlineUpdate["online_update()<br/>(placeholder)"]
    OfflineUpdate["offline_update()"]
    
    SaveFile["Save to<br/>memory_entries.json<br/>(if context/hybrid)"]
    EmbedInsert["Embed & Insert<br/>to Vector DB<br/>(if embedding/hybrid)"]
    
    ConstructTrigger{"construct_update_queue_trigger?"}
    OfflineTrigger{"offline_update_trigger?"}
    
    ConstructQueue["construct_update_queue_all_entries()"]
    OfflineUpdateAll["offline_update_all_entries()"]
    
    ManualConstruct["Manual Call:<br/>construct_update_queue_all_entries()"]
    ManualUpdate["Manual Call:<br/>offline_update_all_entries()"]
    
    AddMemory --> ConfigCheck
    ConfigCheck -->|"online"| OnlineUpdate
    ConfigCheck -->|"offline"| OfflineUpdate
    
    OfflineUpdate --> SaveFile
    OfflineUpdate --> EmbedInsert
    
    EmbedInsert --> ConstructTrigger
    ConstructTrigger -->|True| ConstructQueue
    ConstructTrigger -->|False| OfflineTrigger
    
    ConstructQueue --> OfflineTrigger
    OfflineTrigger -->|True| OfflineUpdateAll
    
    ManualConstruct -.->|"Periodic batch"| ConstructQueue
    ManualUpdate -.->|"After queue construction"| OfflineUpdateAll
    
    style AddMemory fill:#f9f9f9
    style OfflineUpdate fill:#f9f9f9
    style ConstructQueue fill:#f9f9f9
    style OfflineUpdateAll fill:#f9f9f9
```

**Note:** In typical usage, `construct_update_queue_all_entries()` and `offline_update_all_entries()` are called manually as batch operations rather than triggered automatically.

Sources: [src/lightmem/memory/lightmem.py:335-395](), [README.md:245-248]()

---

## Method: `online_update()`

### Signature

```python
def online_update(self, memory_list: List) -> None
```

### Description

Placeholder method for online (immediate) memory updates. Currently returns `None` without performing any operations.

**Implementation Status:** This method is currently a stub. Online update functionality is not yet implemented. Use `"offline"` update mode for functional memory persistence.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `memory_list` | `List[MemoryEntry]` | List of memory entries to be indexed immediately |

### Returns

`None`

### Example

```python
# Called automatically when config.update = "online"
memory_entries = [...]  # From extraction
lightmem.online_update(memory_entries)  # Currently does nothing
```

### Implementation Notes

The method is invoked when `self.config.update == "online"` but currently contains no implementation:

```python
def online_update(self, memory_list: List):
    return None
```

Future implementation will likely embed and insert entries to the vector database immediately without batching.

Sources: [src/lightmem/memory/lightmem.py:342-343]()

---

## Method: `offline_update()`

### Signature

```python
def offline_update(
    self, 
    memory_list: List[MemoryEntry], 
    construct_update_queue_trigger: bool = False, 
    offline_update_trigger: bool = False
) -> None
```

### Description

Performs batch insertion of memory entries into configured storage backends (file and/or vector database). Optionally triggers queue construction and consolidation operations.

This is the primary method for persisting extracted memories when `config.update = "offline"`.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `memory_list` | `List[MemoryEntry]` | Required | List of memory entries extracted from conversations |
| `construct_update_queue_trigger` | `bool` | `False` | If `True`, calls `construct_update_queue_all_entries()` after insertion |
| `offline_update_trigger` | `bool` | `False` | If `True`, calls `offline_update_all_entries()` after queue construction |

### Behavior by Index Strategy

The method performs different operations based on `self.config.index_strategy`:

| Strategy | File Save | Vector DB Insert |
|----------|-----------|------------------|
| `"context"` | ✓ | ✗ |
| `"embedding"` | ✗ | ✓ |
| `"hybrid"` | ✓ | ✓ |

**File Save (context/hybrid):**
- Saves memory entries to `memory_entries.json` using `save_memory_entries()`
- Location: Current working directory

**Vector DB Insert (embedding/hybrid):**
- Embeds each memory using `self.text_embedder.embed()`
- Generates unique ID if collision detected
- Inserts to `self.embedding_retriever` with full payload
- Payload includes: time_stamp, weekday, category, memory text, etc.

### Returns

`None`

### Logging

The method generates detailed logs with a unique call ID:

```
[offline_update_TIMESTAMP] Received N memory entries
[offline_update_TIMESTAMP] Saving memory entries to file (strategy: hybrid)
[offline_update_TIMESTAMP] Starting embedding and insertion to vector database
[offline_update_TIMESTAMP] Successfully inserted N entries to vector database
```

### Example

```python
# Called automatically from add_memory()
memory_entries = [MemoryEntry(...), MemoryEntry(...)]
lightmem.offline_update(memory_entries)

# Called manually with consolidation triggers
lightmem.offline_update(
    memory_entries,
    construct_update_queue_trigger=True,
    offline_update_trigger=True
)
```

### Implementation Details

**ID Collision Handling:**

The method ensures unique IDs by checking for existence before insertion:

```python
ids = mem_obj.id
while self.embedding_retriever.exists(ids):
    ids = str(uuid.uuid4())
    mem_obj.id = ids
```

**Payload Structure:**

Each vector entry is stored with the following payload:

```python
payload = {
    "time_stamp": mem_obj.time_stamp,          # ISO format string
    "float_time_stamp": mem_obj.float_time_stamp,  # Unix timestamp
    "weekday": mem_obj.weekday,                # e.g., "Mon", "Tue"
    "category": mem_obj.category,
    "subcategory": mem_obj.subcategory,
    "memory_class": mem_obj.memory_class,
    "memory": mem_obj.memory,                  # Main content
    "original_memory": mem_obj.original_memory,
    "compressed_memory": mem_obj.compressed_memory,
}
```

Sources: [src/lightmem/memory/lightmem.py:345-395](), [src/lightmem/memory/utils.py]()

---

## Method: `construct_update_queue_all_entries()`

### Signature

```python
def construct_update_queue_all_entries(
    self,
    top_k: int = 20,
    keep_top_n: int = 10,
    max_workers: int = 8
) -> None
```

### Description

Builds an `update_queue` field for every entry in the vector database by finding similar entries with earlier timestamps. This queue is used by `offline_update_all_entries()` to determine which memories should be consolidated.

**Operation:** For each entry, performs a temporal similarity search to find `top_k` nearest neighbors with `float_time_stamp <= entry.float_time_stamp`, then keeps the top `keep_top_n` by similarity score.

**Parallelization:** Uses `ThreadPoolExecutor` to process entries concurrently with `max_workers` threads.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `top_k` | `int` | `20` | Number of nearest neighbors to retrieve for each entry |
| `keep_top_n` | `int` | `10` | Maximum size of update_queue (keeps highest scoring candidates) |
| `max_workers` | `int` | `8` | Number of parallel worker threads for processing |

### Algorithm

```mermaid
flowchart TD
    Start["Get all entries<br/>from vector DB"]
    ThreadPool["Create ThreadPoolExecutor<br/>(max_workers threads)"]
    
    ForEach["For each entry<br/>(parallel)"]
    Extract["Extract:<br/>- id<br/>- vector<br/>- float_time_stamp"]
    
    Search["embedding_retriever.search()<br/>- query_vector = entry.vector<br/>- limit = top_k<br/>- filter: float_time_stamp <= entry.ts"]
    
    Filter["Filter out self<br/>(id == entry.id)"]
    Sort["Sort by score (descending)"]
    Trim["Keep top keep_top_n candidates"]
    
    UpdateQueue["update_queue = [<br/>{id: candidate_id, score: ...}<br/>]"]
    
    UpdatePayload["Update entry payload<br/>with new update_queue"]
    
    Complete["Log statistics:<br/>- updated_count<br/>- nonempty_queue_count<br/>- empty_queue_count"]
    
    Start --> ThreadPool
    ThreadPool --> ForEach
    ForEach --> Extract
    Extract --> Search
    Search --> Filter
    Filter --> Sort
    Sort --> Trim
    Trim --> UpdateQueue
    UpdateQueue --> UpdatePayload
    UpdatePayload --> Complete
    
    style Start fill:#f9f9f9
    style ThreadPool fill:#f9f9f9
    style Complete fill:#f9f9f9
```

### Update Queue Structure

Each entry's payload is updated with an `update_queue` field:

```python
payload["update_queue"] = [
    {"id": "uuid-123", "score": 0.95},
    {"id": "uuid-456", "score": 0.87},
    # ... up to keep_top_n entries
]
```

**Interpretation:** These are candidate memories that occurred before this entry and are semantically similar. They may represent redundant or related information that should be consolidated.

### Returns

`None`

### Logging

```
[construct_queue_TIMESTAMP] Retrieved N entries from vector database
[construct_queue_TIMESTAMP] Starting parallel queue construction with M workers
[construct_queue_TIMESTAMP] Entry X update_queue length=Y top_candidates=[...]
[construct_queue_TIMESTAMP] Queue construction completed: N updated, M skipped, ...
```

### Example

```python
# Typical usage after batch insertion
lightmem.construct_update_queue_all_entries(
    top_k=20,      # Consider 20 nearest neighbors
    keep_top_n=10, # Store top 10 in queue
    max_workers=8  # Use 8 parallel threads
)
```

### Performance Considerations

- **Time Complexity:** O(N × log(N)) where N is number of entries (due to vector search for each entry)
- **Memory:** Stores up to `keep_top_n` × N candidate references
- **Parallelization:** Scales linearly up to `max_workers` threads
- **Vector Search:** Each entry triggers one similarity search with temporal filter

### Thread Safety

The method uses two locks to ensure thread-safe operations:
- `lock`: Protects shared counters (`updated_count`, `skipped_count`, etc.)
- `write_lock`: Serializes database write operations via `embedding_retriever.update()`

Sources: [src/lightmem/memory/lightmem.py:396-477]()

---

## Method: `offline_update_all_entries()`

### Signature

```python
def offline_update_all_entries(
    self,
    score_threshold: float = 0.5,
    max_workers: int = 5
) -> None
```

### Description

Performs memory consolidation by processing the `update_queue` of each entry. For entries that appear in other entries' queues with score ≥ `score_threshold`, invokes an LLM to decide whether to update or delete the memory.

This implements the core consolidation logic that merges redundant memories and removes outdated information.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `score_threshold` | `float` | `0.5` | Minimum similarity score to consider for consolidation (0.0 - 1.0) |
| `max_workers` | `int` | `5` | Number of parallel worker threads for LLM calls |

### Algorithm

```mermaid
flowchart TD
    Start["Get all entries<br/>from vector DB"]
    ThreadPool["Create ThreadPoolExecutor<br/>(max_workers threads)"]
    
    ForEach["For each entry<br/>(parallel)"]
    FindSources["Find candidate_sources:<br/>entries whose update_queue<br/>contains this entry with<br/>score >= score_threshold"]
    
    CheckSources{"candidate_sources<br/>empty?"}
    Skip["Skip entry<br/>(no consolidation needed)"]
    
    CallLLM["manager._call_update_llm()<br/>- Prompt: UPDATE_PROMPT<br/>- Entry: current entry<br/>- Sources: candidate_sources"]
    
    ParseAction{"action?"}
    Delete["Delete entry<br/>from vector DB"]
    Update["Update entry.payload.memory<br/>with new_memory"]
    
    Complete["Log statistics:<br/>- processed_count<br/>- updated_count<br/>- deleted_count<br/>- skipped_count"]
    
    Start --> ThreadPool
    ThreadPool --> ForEach
    ForEach --> FindSources
    FindSources --> CheckSources
    
    CheckSources -->|Yes| Skip
    CheckSources -->|No| CallLLM
    
    CallLLM --> ParseAction
    
    ParseAction -->|"delete"| Delete
    ParseAction -->|"update"| Update
    
    Delete --> Complete
    Update --> Complete
    Skip --> Complete
    
    style Start fill:#f9f9f9
    style ThreadPool fill:#f9f9f9
    style Complete fill:#f9f9f9
```

### LLM Decision Process

The method invokes `self.manager._call_update_llm()` with:
- **Prompt:** `UPDATE_PROMPT` (from `lightmem.memory.prompts`)
- **Current Entry:** The memory being evaluated
- **Candidate Sources:** Similar earlier memories

**LLM Response Format:**

```python
# Option 1: Delete redundant memory
{"action": "delete"}

# Option 2: Update with merged content
{"action": "update", "new_memory": "merged or refined memory text"}
```

### Returns

`None`

### Logging

```
[offline_update_all_TIMESTAMP] Retrieved N entries from vector database
[offline_update_all_TIMESTAMP] Starting parallel offline update with M workers
[offline_update_all_TIMESTAMP] Deleted entry: uuid-123
[offline_update_all_TIMESTAMP] Updated entry: uuid-456
[offline_update_all_TIMESTAMP] Offline update completed:
[offline_update_all_TIMESTAMP]   - Processed: X entries
[offline_update_all_TIMESTAMP]   - Updated: Y entries
[offline_update_all_TIMESTAMP]   - Deleted: Z entries
[offline_update_all_TIMESTAMP]   - Skipped (no candidates): W entries
```

### Example

```python
# After construct_update_queue_all_entries()
lightmem.offline_update_all_entries(
    score_threshold=0.8,  # Only consolidate highly similar memories
    max_workers=5         # Use 5 parallel LLM calls
)
```

### Consolidation Logic

**Step 1: Identify Consolidation Candidates**

For entry E, find all entries O where:
- O.payload.update_queue contains {"id": E.id, "score": S}
- S ≥ score_threshold

These are "candidate sources" - earlier memories that reference this entry as similar.

**Step 2: LLM-Based Decision**

The LLM analyzes:
- Current memory content
- Candidate source memories
- Temporal relationships
- Semantic overlap

**Step 3: Execute Action**

- `"delete"`: Remove entry completely (indicates redundancy)
- `"update"`: Replace memory text with merged/refined version
- No action if LLM returns `None` or unrecognized action

### Thread Safety

Uses two locks for thread-safe operations:
- `lock`: Protects shared statistics counters
- `write_lock`: Serializes vector database operations (delete/update)

### Performance Considerations

- **LLM Calls:** O(P) where P = number of entries with candidates
- **Parallelization:** Up to `max_workers` concurrent LLM calls
- **Cost:** Each LLM call incurs API cost (typically GPT-4/3.5 or equivalent)
- **Time:** Depends on LLM latency, typically several seconds per entry

### Configuration Dependencies

This method requires:
- `self.manager` must support `_call_update_llm()` method
- Vector database must support `delete()` and `update()` operations
- `UPDATE_PROMPT` must be properly configured

Sources: [src/lightmem/memory/lightmem.py:478-554](), [src/lightmem/memory/prompts.py]()

---

## Complete Update Workflow

```mermaid
sequenceDiagram
    participant User
    participant AddMemory as "add_memory()"
    participant OfflineUpdate as "offline_update()"
    participant VectorDB as "embedding_retriever<br/>(Qdrant)"
    participant ConstructQueue as "construct_update_queue_all_entries()"
    participant UpdateAll as "offline_update_all_entries()"
    participant LLM as "manager._call_update_llm()"
    
    Note over User,LLM: Phase 1: Memory Addition
    
    User->>AddMemory: messages
    AddMemory->>AddMemory: Extract memories
    AddMemory->>OfflineUpdate: memory_list
    
    OfflineUpdate->>OfflineUpdate: Embed memories
    OfflineUpdate->>VectorDB: Insert vectors + payloads
    VectorDB-->>OfflineUpdate: Success
    
    Note over User,LLM: Phase 2: Queue Construction (Manual/Periodic)
    
    User->>ConstructQueue: top_k=20, keep_top_n=10
    ConstructQueue->>VectorDB: Get all entries
    VectorDB-->>ConstructQueue: All entries
    
    loop For each entry (parallel)
        ConstructQueue->>VectorDB: Search similar with ts <= entry.ts
        VectorDB-->>ConstructQueue: top_k results
        ConstructQueue->>ConstructQueue: Filter, sort, keep top_n
        ConstructQueue->>VectorDB: Update payload with update_queue
    end
    
    Note over User,LLM: Phase 3: Consolidation (Manual/Periodic)
    
    User->>UpdateAll: score_threshold=0.8
    UpdateAll->>VectorDB: Get all entries
    VectorDB-->>UpdateAll: All entries with update_queues
    
    loop For each entry (parallel)
        UpdateAll->>UpdateAll: Find candidate_sources<br/>(entries referencing this entry)
        
        alt Has candidates above threshold
            UpdateAll->>LLM: UPDATE_PROMPT<br/>+ entry + sources
            LLM-->>UpdateAll: {"action": "delete/update"}
            
            alt action = delete
                UpdateAll->>VectorDB: Delete entry
            else action = update
                UpdateAll->>VectorDB: Update memory text
            end
        else No candidates
            UpdateAll->>UpdateAll: Skip entry
        end
    end
    
    UpdateAll-->>User: Statistics (processed, updated, deleted)
```

### Typical Usage Pattern

```python
# 1. Add memories over time
for session in conversation_sessions:
    lightmem.add_memory(session["turns"])

# 2. Periodically build update queues
lightmem.construct_update_queue_all_entries(
    top_k=20,
    keep_top_n=10
)

# 3. Run consolidation
lightmem.offline_update_all_entries(
    score_threshold=0.8
)

# 4. Retrieve consolidated memories
results = lightmem.retrieve("What did we discuss about AI?")
```

Sources: [src/lightmem/memory/lightmem.py:342-554](), [README.md:243-255](), [experiments/run_lightmem_qwen.py]()

---

## Related Configuration

The update methods are configured via `BaseMemoryConfigs`:

| Configuration Field | Type | Relevant Methods | Description |
|---------------------|------|------------------|-------------|
| `update` | `str` | `online_update()`, `offline_update()` | `"online"` or `"offline"` - determines which method is called |
| `index_strategy` | `str` | `offline_update()` | `"embedding"`, `"context"`, or `"hybrid"` - determines storage backends |
| `embedding_retriever` | `dict` | All methods | Configuration for vector database (typically Qdrant) |
| `text_embedder` | `dict` | `offline_update()` | Configuration for text embedding model |
| `memory_manager` | `dict` | `offline_update_all_entries()` | LLM configuration for consolidation decisions |

**Example Configuration:**

```python
config = {
    "update": "offline",
    "index_strategy": "embedding",
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "memories",
            "embedding_model_dims": 384,
            "path": "./vector_db"
        }
    }
}
```

Sources: [src/lightmem/configs/base.py](), [README.md:259-288]()

---

## See Also

- [Online vs Offline Updates](#6.1) - Conceptual comparison and when to use each strategy
- [Memory Consolidation](#6.2) - Theory and benefits of memory consolidation
- [Running Offline Updates](#6.4) - Practical guide with examples and best practices
- [BaseMemoryConfigs Overview](#4.1) - Configuration reference for update behavior

---

