<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page retrieve() Method · fetched 2026-11-19 -->

# retrieve() Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



## Purpose and Scope

This document describes the `retrieve()` method of the `LightMemory` class, which provides the primary interface for querying and retrieving stored memories. The method performs semantic search over previously stored memory entries and returns formatted results.

For information about adding memories to the system, see [add_memory() Method](#5.1.2). For details on retrieval strategy configuration, see [Retrieval Strategy Configuration](#4.6).

**Sources:** [src/lightmem/memory/lightmem.py:556-596]()

---

## Method Signature

The `retrieve()` method is defined in the `LightMemory` class with the following signature:

```python
def retrieve(self, query: str, limit: int = 10, filters: dict = None) -> list[str]
```

**Sources:** [src/lightmem/memory/lightmem.py:556]()

---

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | Required | The natural language query string used to search for relevant memories |
| `limit` | `int` | `10` | Maximum number of memory entries to return |
| `filters` | `dict` | `None` | Optional dictionary of filters to narrow search results (e.g., time ranges, categories) |

### Query Parameter

The `query` parameter accepts any natural language string. The method converts this string into an embedding vector using the configured `text_embedder` component before performing semantic search.

### Limit Parameter

The `limit` parameter controls the maximum number of results returned. The actual number of results may be less if fewer matching entries exist in the database.

### Filters Parameter

The `filters` parameter allows structured filtering of results. The exact filter syntax depends on the configured `embedding_retriever` backend (e.g., Qdrant). Common filter patterns include:

- Time-based filtering: `{"float_time_stamp": {"gte": start_time, "lte": end_time}}`
- Categorical filtering: `{"category": "personal"}`
- Weekday filtering: `{"weekday": "Monday"}`

**Sources:** [src/lightmem/memory/lightmem.py:556-564]()

---

## Return Value

The method returns a single string containing all retrieved memories, formatted as:

```
{time_stamp} {weekday} {memory}
{time_stamp} {weekday} {memory}
...
```

Each line represents one memory entry with three components:
- `time_stamp`: ISO-formatted timestamp when the memory was created
- `weekday`: Day of the week (e.g., "Monday", "Tue")
- `memory`: The actual memory content (fact, summary, or extracted information)

The return type is annotated as `list[str]` in the signature, but the implementation returns a single string with newline-separated entries.

**Sources:** [src/lightmem/memory/lightmem.py:556, 584-596]()

---

## Retrieval Process Flow

The following diagram illustrates the complete retrieval pipeline from query input to formatted output:

```mermaid
sequenceDiagram
    participant User
    participant retrieve as "retrieve()"
    participant logger as "Logger"
    participant embedder as "text_embedder"
    participant retriever as "embedding_retriever"
    
    User->>retrieve: "query, limit, filters"
    retrieve->>logger: "Log call_id and parameters"
    
    retrieve->>embedder: "embed(query)"
    Note over embedder: "Convert query string<br/>to vector representation"
    embedder-->>retrieve: "query_vector"
    
    retrieve->>logger: "Log embedding dimension"
    
    retrieve->>retriever: "search(query_vector, limit, filters)"
    Note over retriever: "Vector similarity search<br/>in Qdrant collection"
    retriever-->>retrieve: "results (list of dicts)"
    
    retrieve->>logger: "Log result count"
    
    loop "For each result"
        retrieve->>retrieve: "Extract payload fields"
        Note over retrieve: "time_stamp, weekday, memory"
        retrieve->>retrieve: "Format as string"
    end
    
    retrieve->>retrieve: "Join with newlines"
    retrieve->>logger: "Log formatted count"
    retrieve-->>User: "result_string"
```

**Sources:** [src/lightmem/memory/lightmem.py:568-596]()

---

## Component Integration

The `retrieve()` method depends on two core components that must be initialized during `LightMemory` instantiation:

```mermaid
graph TB
    retrieve["retrieve() Method"]
    
    subgraph "Required Components"
        embedder["self.text_embedder<br/>(TextEmbedder)"]
        retriever["self.embedding_retriever<br/>(EmbeddingRetriever)"]
    end
    
    subgraph "Configuration"
        config["BaseMemoryConfigs"]
        index_strat["index_strategy"]
        retr_strat["retrieve_strategy"]
        text_emb_cfg["text_embedder config"]
        emb_retr_cfg["embedding_retriever config"]
    end
    
    subgraph "Backend Implementations"
        hf_embedder["HuggingFace Embedder"]
        qdrant_retriever["Qdrant Retriever"]
    end
    
    retrieve-->embedder
    retrieve-->retriever
    
    config-->index_strat
    config-->retr_strat
    config-->text_emb_cfg
    config-->emb_retr_cfg
    
    index_strat-.."requires 'embedding'<br/>or 'hybrid'"..->embedder
    retr_strat-.."requires 'embedding'<br/>or 'hybrid'"..->retriever
    
    text_emb_cfg-->embedder
    emb_retr_cfg-->retriever
    
    embedder-->hf_embedder
    retriever-->qdrant_retriever
```

**Sources:** [src/lightmem/memory/lightmem.py:151-160, 574, 577](), [README.md:276-282]()

---

## Configuration Requirements

The `retrieve()` method requires specific configuration settings to function properly:

### Text Embedder Configuration

The `text_embedder` must be initialized when `index_strategy` or `retrieve_strategy` is set to `"embedding"` or `"hybrid"`:

```python
"text_embedder": {
    "model_name": "huggingface",
    "configs": {
        "model": "path/to/embedding/model",
        "embedding_dims": 384,
        "model_kwargs": {"device": "cuda"},
    }
}
```

### Embedding Retriever Configuration

The `embedding_retriever` must be initialized when `retrieve_strategy` is `"embedding"` or `"hybrid"`:

```python
"embedding_retriever": {
    "model_name": "qdrant",
    "configs": {
        "collection_name": "my_collection",
        "embedding_model_dims": 384,
        "path": "./qdrant_storage",
    }
}
```

**Sources:** [src/lightmem/memory/lightmem.py:151-160](), [README.md:190-207, 276-282]()

---

## Retrieval Strategy Support

The current implementation of `retrieve()` directly uses `self.text_embedder` and `self.embedding_retriever`, which means it explicitly implements the **embedding** retrieval strategy. The configuration supports three strategies:

| Strategy | Description | Current Support |
|----------|-------------|-----------------|
| `embedding` | Pure vector similarity search using embeddings | ✓ Supported |
| `context` | Text-based/BM25 search using `context_retriever` | ✗ Not in this method |
| `hybrid` | Context filtering followed by embedding reranking | ✗ Not in this method |

The `context` and `hybrid` strategies would require separate retrieval methods or conditional logic branches that are not present in the current `retrieve()` implementation.

**Sources:** [src/lightmem/memory/lightmem.py:574-582](), [README.md:276-277]()

---

## Logging Behavior

The method implements comprehensive logging at multiple levels:

### Call Tracking

Each invocation generates a unique `call_id` with timestamp:

```python
call_id = f"retrieve_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
```

### Log Levels Used

| Level | Purpose | Line References |
|-------|---------|-----------------|
| `INFO` | Call boundaries, parameters, search execution, result counts | [570-572, 576, 583, 593, 595]() |
| `DEBUG` | Embedding generation, vector dimensions, output size | [573, 575, 594]() |

### Example Log Output

```
========== START retrieve_20250115_143025_123456 ==========
[retrieve_20250115_143025_123456] Query: What is my dog's name?
[retrieve_20250115_143025_123456] Parameters: limit=5, filters=None
[retrieve_20250115_143025_123456] Generating embedding for query
[retrieve_20250115_143025_123456] Query embedding dimension: 384
[retrieve_20250115_143025_123456] Searching vector database
[retrieve_20250115_143025_123456] Found 3 results
[retrieve_20250115_143025_123456] Formatted 3 results into output string
[retrieve_20250115_143025_123456] Output string length: 247 characters
========== END retrieve_20250115_143025_123456 ==========
```

**Sources:** [src/lightmem/memory/lightmem.py:568-595]()

---

## Data Flow Diagram

This diagram shows how data transforms from query string to formatted output:

```mermaid
graph LR
    query["Query String<br/>'What is my dog's name?'"]
    
    subgraph "Embedding Phase"
        embed_input["Text Input"]
        text_embedder["text_embedder.embed()"]
        query_vector["Query Vector<br/>[0.123, -0.456, ...]<br/>dim=384"]
    end
    
    subgraph "Search Phase"
        search_params["Search Parameters<br/>vector + limit + filters"]
        retriever_search["embedding_retriever.search()"]
        raw_results["Raw Results<br/>[{id, score, payload}, ...]"]
    end
    
    subgraph "Formatting Phase"
        extract["Extract Payload Fields"]
        payload_data["time_stamp, weekday, memory"]
        format["Format Each Entry"]
        line["'2025-01-10 Friday Rex is my dog'"]
        join["Join with Newlines"]
        result_string["Final String Output"]
    end
    
    query-->embed_input
    embed_input-->text_embedder
    text_embedder-->query_vector
    
    query_vector-->search_params
    search_params-->retriever_search
    retriever_search-->raw_results
    
    raw_results-->extract
    extract-->payload_data
    payload_data-->format
    format-->line
    line-->join
    join-->result_string
```

**Sources:** [src/lightmem/memory/lightmem.py:574-592]()

---

## Payload Structure

Each result returned from `embedding_retriever.search()` contains a payload with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `time_stamp` | `str` | ISO-formatted timestamp of memory creation |
| `float_time_stamp` | `float` | Unix timestamp (for filtering) |
| `weekday` | `str` | Day of week when memory was created |
| `category` | `str` | Optional category classification |
| `subcategory` | `str` | Optional subcategory |
| `memory_class` | `str` | Optional memory type classification |
| `memory` | `str` | The actual memory content |
| `original_memory` | `str` | Uncompressed original content |
| `compressed_memory` | `str` | Compressed version of content |

The `retrieve()` method only uses three fields for formatting: `time_stamp`, `weekday`, and `memory`.

**Sources:** [src/lightmem/memory/lightmem.py:586-590, 364-373]()

---

## Usage Examples

### Basic Retrieval

```python
from lightmem.memory.lightmem import LightMemory

lightmem = LightMemory.from_config(config_dict)

# Simple query
results = lightmem.retrieve("What is my dog's name?")
print(results)
# Output:
# 2025-01-10T14:30:25.123 Friday My dog's name is Rex
```

### Limited Results

```python
# Retrieve only top 3 matches
top_results = lightmem.retrieve(
    query="favorite ice cream flavor",
    limit=3
)
```

### Filtered Retrieval

```python
from datetime import datetime

# Only retrieve memories from specific time range
start_time = datetime(2025, 1, 1).timestamp()
end_time = datetime(2025, 1, 31).timestamp()

january_memories = lightmem.retrieve(
    query="personal preferences",
    limit=10,
    filters={"float_time_stamp": {"gte": start_time, "lte": end_time}}
)
```

### Weekday Filtering

```python
# Retrieve only memories from Mondays
monday_memories = lightmem.retrieve(
    query="work meetings",
    limit=5,
    filters={"weekday": "Monday"}
)
```

**Sources:** [README.md:250-255]()

---

## Error Handling

The current implementation does not include explicit error handling. Potential error scenarios include:

### Missing Components

If `text_embedder` or `embedding_retriever` are not initialized (due to incorrect configuration), calling `retrieve()` will raise `AttributeError`:

```python
# If index_strategy != 'embedding' or 'hybrid'
AttributeError: 'LightMemory' object has no attribute 'text_embedder'
```

### Empty Query

The method does not validate input. An empty query string will generate an embedding but may return unexpected results.

### Invalid Filters

Invalid filter syntax will be passed to the underlying retriever backend, which may raise backend-specific exceptions (e.g., Qdrant client errors).

**Sources:** [src/lightmem/memory/lightmem.py:556-596]()

---

## Performance Considerations

### Embedding Generation

The query embedding is generated synchronously on each call. For high-throughput applications, consider:
- Using GPU acceleration for the embedding model
- Caching common query embeddings
- Batch processing multiple queries

### Vector Search Scaling

The `embedding_retriever.search()` operation performance depends on:
- Total number of entries in the collection
- Vector dimensionality (configured via `embedding_dims`)
- Qdrant index configuration (HNSW parameters)

### Result Formatting

The method formats results as a single concatenated string. For large result sets, this may be memory-intensive. Consider processing results iteratively for applications requiring many results.

**Sources:** [src/lightmem/memory/lightmem.py:574-592]()

---

## Implementation Limitations

### Single Strategy Support

The method currently only implements embedding-based retrieval. Applications configured with `retrieve_strategy="context"` or `retrieve_strategy="hybrid"` cannot use this method effectively.

### Return Type Mismatch

The method signature declares return type as `list[str]` but actually returns a single `str` with newline-separated entries. This may cause type checking issues in strictly typed environments.

### Fixed Output Format

The output format (`"{time_stamp} {weekday} {memory}"`) is hardcoded. Applications requiring different formats must post-process the output string or modify the method.

**Sources:** [src/lightmem/memory/lightmem.py:556, 590-592]()

---

## Integration with Memory Lifecycle

The following diagram shows how `retrieve()` fits into the complete memory lifecycle:

```mermaid
graph TB
    subgraph "Memory Addition (add_memory)"
        input["Messages"]
        normalize["MessageNormalizer"]
        compress["PreCompressor"]
        segment["TopicSegmenter"]
        extract["MemoryManager"]
        embed_add["TextEmbedder.embed()"]
        store["embedding_retriever.insert()"]
    end
    
    subgraph "Vector Database"
        qdrant[(Qdrant Collection)]
        entries["Memory Entries<br/>id, vector, payload"]
    end
    
    subgraph "Memory Retrieval (retrieve)"
        query_in["Query String"]
        embed_query["TextEmbedder.embed()"]
        search["embedding_retriever.search()"]
        format["Format Results"]
        output["Formatted String"]
    end
    
    input-->normalize
    normalize-->compress
    compress-->segment
    segment-->extract
    extract-->embed_add
    embed_add-->store
    store-->qdrant
    qdrant-->entries
    
    query_in-->embed_query
    embed_query-->search
    entries-->search
    search-->format
    format-->output
```

**Sources:** [src/lightmem/memory/lightmem.py:177-340, 556-596]()

---

