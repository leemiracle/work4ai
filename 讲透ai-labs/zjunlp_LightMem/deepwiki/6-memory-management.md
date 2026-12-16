<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 6 Memory Management · fetched 2026-11-19 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This document covers advanced memory management topics in LightMem, focusing on how memories are persisted, updated, and maintained over time. It explains the two update strategies (online and offline), the memory consolidation process, buffer thresholds, and practical guidance for running maintenance operations.

For information about the initial memory processing pipeline (normalization, compression, segmentation, extraction), see [Memory Processing Pipeline](#3.2). For details on buffer structure and thresholds, see [Memory Buffers](#3.4). For API reference on update methods, see [Update Methods](#5.1.4).

---

## Overview

Memory management in LightMem refers to the mechanisms that control when and how extracted memory entries are persisted to storage and subsequently maintained. The system provides two distinct update strategies:

- **Online updates**: Immediate indexing of memories as they are extracted
- **Offline updates**: Deferred indexing with batch consolidation

The choice between these strategies is configured via the `update` field in `BaseMemoryConfigs` and affects cost, latency, and memory quality.

**Sources:** [src/lightmem/memory/lightmem.py:335-339]()

---

## Update Strategy Comparison

The following table summarizes the key differences between online and offline update modes:

| Aspect | Online Update | Offline Update |
|--------|---------------|----------------|
| **Timing** | Immediate after extraction | Batched/scheduled |
| **Latency** | Low - memories immediately available | Higher - memories not searchable until batch processing |
| **Cost** | Higher - individual embeddings and insertions | Lower - batch operations, consolidation reduces duplicates |
| **Memory Quality** | Raw memories, potential duplicates | Consolidated, deduplicated, refined |
| **Use Case** | Real-time applications, interactive agents | Batch processing, cost-sensitive applications |
| **Configuration** | `"update": "online"` | `"update": "offline"` |
| **Entry Point** | `LightMemory.online_update()` | `LightMemory.offline_update()` |

**Sources:** [src/lightmem/memory/lightmem.py:335-395]()

---

## Online Update Mode

### Operation

Online update mode is triggered when `config.update == "online"`. After memory extraction completes in `add_memory()`, the system calls `online_update()` with the list of `MemoryEntry` objects.

```python
if self.config.update == "online":
    self.online_update(memory_entries)
```

### Current Implementation

The current implementation of `online_update()` is a placeholder that returns `None`:

```python
def online_update(self, memory_list: List):
    return None
```

**Note**: The online update logic is not fully implemented in the current codebase. The intended behavior would be to immediately embed and insert each memory entry into the vector database, similar to the embedding/insertion logic in `offline_update()` at [src/lightmem/memory/lightmem.py:355-382]().

### When to Use

Online updates are appropriate for:
- Interactive chatbots requiring immediate memory recall
- Real-time agent applications
- Scenarios where memory availability is more important than cost optimization

**Sources:** [src/lightmem/memory/lightmem.py:342-343](), [src/lightmem/memory/lightmem.py:335-339]()

---

## Offline Update Mode

### Operation Flow

Offline update mode is triggered when `config.update == "offline"`. The process involves three distinct phases:

```mermaid
graph TD
    AddMemory["add_memory() called"]
    Extract["Memory extraction completes"]
    OfflineUpdate["offline_update() called"]
    
    SaveContext["Save to memory_entries.json<br/>(if context/hybrid strategy)"]
    Embed["Generate embeddings<br/>(if embedding/hybrid strategy)"]
    Insert["Insert to Qdrant<br/>with UUID and payload"]
    
    QueueTrigger{"construct_update_queue_trigger?"}
    ConstructQueue["construct_update_queue_all_entries()"]
    BuildQueue["Build update_queue for each entry<br/>based on similarity search"]
    
    UpdateTrigger{"offline_update_trigger?"}
    OfflineUpdateAll["offline_update_all_entries()"]
    ProcessCandidates["Process entries with candidates"]
    LLMUpdate["Call LLM to decide update/delete"]
    Consolidate["Update or delete entries"]
    
    AddMemory --> Extract
    Extract --> OfflineUpdate
    
    OfflineUpdate --> SaveContext
    OfflineUpdate --> Embed
    Embed --> Insert
    
    Insert --> QueueTrigger
    QueueTrigger -->|Yes| ConstructQueue
    ConstructQueue --> BuildQueue
    
    QueueTrigger -->|No| UpdateTrigger
    BuildQueue --> UpdateTrigger
    UpdateTrigger -->|Yes| OfflineUpdateAll
    OfflineUpdateAll --> ProcessCandidates
    ProcessCandidates --> LLMUpdate
    LLMUpdate --> Consolidate
    UpdateTrigger -->|No| End["End"]
    Consolidate --> End
```

### Phase 1: Initial Storage

When `offline_update()` is called, memories are stored based on the configured `index_strategy`:

**Context/Hybrid Strategy:**
- Memories are appended to `memory_entries.json` file via `save_memory_entries()`
- Used for context-based retrieval (BM25)

**Embedding/Hybrid Strategy:**
- Each memory is embedded using the configured `text_embedder`
- A unique UUID is generated (or reused if provided)
- Entry is inserted into Qdrant with full payload including timestamps, categories, and memory text

```python
for mem_obj in memory_list:
    embedding_vector = self.text_embedder.embed(mem_obj.memory)
    ids = mem_obj.id
    while self.embedding_retriever.exists(ids):
        ids = str(uuid.uuid4())
        mem_obj.id = ids
    payload = {
        "time_stamp": mem_obj.time_stamp,
        "float_time_stamp": mem_obj.float_time_stamp,
        "weekday": mem_obj.weekday,
        # ... other fields
        "memory": mem_obj.memory,
    }
    self.embedding_retriever.insert(
        vectors=[embedding_vector],
        payloads=[payload],
        ids=[ids],
    )
```

### Phase 2: Update Queue Construction (Optional)

If `construct_update_queue_trigger=True`, the system calls `construct_update_queue_all_entries()` after initial storage. This method:

1. Retrieves all entries from the vector database
2. For each entry, performs a similarity search to find `top_k` nearest neighbors
3. Filters candidates to only include entries with earlier timestamps (`float_time_stamp <= current_entry_timestamp`)
4. Sorts candidates by similarity score and keeps the top `keep_top_n`
5. Stores the candidate list in the entry's `update_queue` field

This creates a directed graph of potential memory relationships based on semantic similarity and temporal ordering.

### Phase 3: Consolidation (Optional)

If `offline_update_trigger=True`, the system calls `offline_update_all_entries()`. This method:

1. Retrieves all entries from the vector database
2. For each entry, checks if it appears in any other entry's `update_queue` with `score >= score_threshold`
3. For entries with candidates, calls an LLM to determine the appropriate action
4. Based on LLM decision:
   - **"update"**: Modifies the memory text with refined/consolidated version
   - **"delete"**: Removes redundant or outdated entries

**Sources:** [src/lightmem/memory/lightmem.py:345-395](), [src/lightmem/memory/lightmem.py:396-476](), [src/lightmem/memory/lightmem.py:478-554]()

---

## Memory Consolidation Process

### Update Queue Mechanism

The `update_queue` is a field stored in each vector database entry's payload. It contains a list of candidate entries that might relate to or supersede the current entry.

#### Building Update Queues

The `construct_update_queue_all_entries()` method uses parallel processing to build update queues:

```mermaid
graph TB
    AllEntries["Retrieve all entries<br/>from Qdrant"]
    Parallel["ThreadPoolExecutor<br/>(max_workers threads)"]
    
    subgraph "Per Entry Processing"
        GetVector["Extract entry vector<br/>and timestamp"]
        Search["Similarity search with filters<br/>limit=top_k, float_time_stamp <= ts"]
        Filter["Filter out self<br/>from results"]
        Sort["Sort by similarity score<br/>descending"]
        Keep["Keep top keep_top_n<br/>as update_queue"]
        Store["Update entry payload<br/>with new update_queue"]
    end
    
    AllEntries --> Parallel
    Parallel --> GetVector
    GetVector --> Search
    Search --> Filter
    Filter --> Sort
    Sort --> Keep
    Keep --> Store
```

**Key Parameters:**
- `top_k` (default: 20): Number of nearest neighbors to retrieve
- `keep_top_n` (default: 10): Maximum size of update_queue
- `max_workers` (default: 8): Thread pool size for parallel processing

**Temporal Filtering:**
The critical constraint is `float_time_stamp <= current_entry_timestamp`. This ensures that only earlier memories can influence later ones, maintaining causal consistency.

#### Consolidation Logic

The `offline_update_all_entries()` method processes entries that appear as candidates in other entries' update queues:

```mermaid
graph TB
    AllEntries["Retrieve all entries"]
    Parallel["ThreadPoolExecutor<br/>(max_workers threads)"]
    
    subgraph "Per Entry Processing"
        FindSources["Find entries that reference<br/>this entry in their update_queue"]
        CheckThreshold["Filter candidates where<br/>score >= score_threshold"]
        Skip{"Any candidates?"}
        CallLLM["Call LLM with UPDATE_PROMPT<br/>+ entry + candidate sources"]
        Decision{"LLM decision"}
        Delete["Delete entry from<br/>vector database"]
        Update["Update entry memory field<br/>with refined text"]
        Noop["No action"]
    end
    
    AllEntries --> Parallel
    Parallel --> FindSources
    FindSources --> CheckThreshold
    CheckThreshold --> Skip
    Skip -->|No| Noop
    Skip -->|Yes| CallLLM
    CallLLM --> Decision
    Decision -->|"delete"| Delete
    Decision -->|"update"| Update
    Decision -->|null/other| Noop
```

**Key Parameters:**
- `score_threshold` (default: 0.5): Minimum similarity score to consider consolidation
- `max_workers` (default: 5): Thread pool size

**LLM-Driven Decisions:**
The system uses the `UPDATE_PROMPT` template and calls `manager._call_update_llm()` to determine the appropriate action. The LLM considers:
- The current entry's memory text
- All candidate source entries that reference it
- Temporal context (timestamps, weekdays)

The LLM returns a structured response with `action` ("update" or "delete") and optionally `new_memory` (the consolidated text).

**Sources:** [src/lightmem/memory/lightmem.py:396-476](), [src/lightmem/memory/lightmem.py:478-554]()

---

## Buffer Management Integration

Memory management interacts with the buffer system during the extraction phase. When `add_memory()` is called:

1. **SenMemBufferManager** accumulates messages until segmentation threshold is reached
2. **ShortMemBufferManager** accumulates segments until extraction threshold is reached
3. Upon extraction trigger, memories are passed to either `online_update()` or `offline_update()`

The `force_extract` parameter in `add_memory()` can bypass buffer thresholds to force immediate extraction and update:

```python
result = lightmem.add_memory(
    messages=turn_messages,
    force_segment=is_last_turn,
    force_extract=is_last_turn,
)
```

For detailed information on buffer thresholds, token counting, and segmentation triggers, see [Memory Buffers](#3.4).

**Sources:** [src/lightmem/memory/lightmem.py:280-340](), [experiments/run_lightmem_qwen.py:185-189]()

---

## Practical Guide: Running Offline Updates

### Configuration for Offline Mode

To enable offline updates, set the `update` field in your configuration:

```python
config = {
    "update": "offline",
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your-api-key",
            # ...
        }
    },
    "index_strategy": "embedding",
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "my_collection",
            "embedding_model_dims": 384,
            "path": "/path/to/qdrant_data",
        }
    },
}
```

### Triggering Updates During add_memory()

The `offline_update()` method accepts two trigger flags:

```python
lightmem.offline_update(
    memory_list,
    construct_update_queue_trigger=True,  # Build update queues
    offline_update_trigger=True,           # Run consolidation
)
```

However, these flags are not currently exposed in `add_memory()`. To trigger updates during memory addition, you would need to modify the call at [src/lightmem/memory/lightmem.py:338]().

### Standalone Maintenance Script

The recommended approach is to run periodic maintenance using a script like [experiments/offline_update.py](). This script:

1. Iterates through all Qdrant collections in a directory
2. For each collection, creates a minimal `LightMemory` instance
3. Calls `construct_update_queue_all_entries()`
4. Calls `offline_update_all_entries(score_threshold=0.8)`

**Example usage:**

```python
from lightmem.memory.lightmem import LightMemory

def load_lightmem(collection_name):
    config = {
        "memory_manager": {
            "model_name": "openai",
            "configs": {
                "model": "gpt-4o-mini",
                "api_key": "your-api-key",
                "max_tokens": 16000,
            }
        },
        "embedding_retriever": {
            "model_name": "qdrant",
            "configs": {
                "collection_name": collection_name,
                "embedding_model_dims": 384,
                "path": f"/data/{collection_name}",
            }
        },
        "update": "offline",
    }
    return LightMemory.from_config(config)

# Process a collection
lightmem = load_lightmem("my_collection")
lightmem.construct_update_queue_all_entries(top_k=20, keep_top_n=10)
lightmem.offline_update_all_entries(score_threshold=0.8)
```

### Performance Considerations

The offline update process is parallelized using `ThreadPoolExecutor`:

- **Queue Construction**: Default `max_workers=8`
- **Consolidation**: Default `max_workers=5`

For large collections (>10,000 entries), consider:
- Running updates during off-peak hours
- Adjusting `max_workers` based on available CPU cores
- Monitoring LLM API rate limits and costs
- Setting higher `score_threshold` values (e.g., 0.85) to reduce consolidation frequency

### Logging and Monitoring

Both methods include comprehensive logging:

```
[construct_queue_...] Parameters: top_k=20, keep_top_n=10, max_workers=8
[construct_queue_...] Retrieved 1234 entries from vector database
[construct_queue_...] Entry xyz123 update_queue length=7 top_candidates=[...]
[construct_queue_...] Queue construction completed: 1234 updated, 0 skipped
```

```
[offline_update_all_...] Parameters: score_threshold=0.8, max_workers=5
[offline_update_all_...] Retrieved 1234 entries from vector database
[offline_update_all_...] Deleted entry: abc456
[offline_update_all_...] Updated entry: def789
[offline_update_all_...] Offline update completed:
[offline_update_all_...]   - Processed: 145 entries
[offline_update_all_...]   - Updated: 23 entries
[offline_update_all_...]   - Deleted: 12 entries
[offline_update_all_...]   - Skipped (no candidates): 1089 entries
```

Use these logs to monitor consolidation effectiveness and tune thresholds accordingly.

**Sources:** [experiments/offline_update.py:1-45](), [src/lightmem/memory/lightmem.py:407-476](), [src/lightmem/memory/lightmem.py:486-554]()

---

## Code Entity Reference

### Key Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `LightMemory.online_update()` | [src/lightmem/memory/lightmem.py:342-343]() | Immediate memory indexing (placeholder) |
| `LightMemory.offline_update()` | [src/lightmem/memory/lightmem.py:345-395]() | Deferred memory indexing with optional triggers |
| `LightMemory.construct_update_queue_all_entries()` | [src/lightmem/memory/lightmem.py:396-476]() | Build similarity-based update queues |
| `LightMemory.offline_update_all_entries()` | [src/lightmem/memory/lightmem.py:478-554]() | LLM-driven memory consolidation |
| `MemoryEntry` | [src/lightmem/memory/utils.py]() | Data class for memory entries |
| `save_memory_entries()` | [src/lightmem/memory/utils.py]() | Persist memories to JSON file |

### Configuration Fields

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `update` | `str` | `"online"`, `"offline"` | Required |
| `index_strategy` | `str` | `"embedding"`, `"context"`, `"hybrid"` | Required |
| `retrieve_strategy` | `str` | `"embedding"`, `"context"`, `"hybrid"` | Required |

**Sources:** [src/lightmem/memory/lightmem.py:104-597]()

---

