<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Adding New Retrievers · fetched 2026-11-19 -->

# Adding New Retrievers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/configs/retriever/bm25.py](src/lightmem/configs/retriever/bm25.py)
- [src/lightmem/factory/retriever/contextretriever/bm25.py](src/lightmem/factory/retriever/contextretriever/bm25.py)

</details>



## Purpose and Scope

This document guides developers through implementing custom retriever backends for LightMem. Retrievers are responsible for searching and ranking stored memories based on queries. While LightMem provides built-in retrievers (EmbeddingRetriever for vector search and ContextRetriever for BM25 keyword search), you may need custom retrievers for specialized search strategies, domain-specific ranking algorithms, or integration with alternative search engines.

For information about configuring existing retrieval strategies, see [Retrieval Strategy Configuration](#4.6). For BM25-specific configuration, see [BM25 Context Retrieval](#4.6.1). For adding other types of components, see [Adding New Memory Managers](#9.2.1) and [Adding New Embedders](#9.2.3).

---

## Retriever Architecture Overview

LightMem's retriever system follows the factory pattern, enabling dynamic selection and instantiation of different retriever backends at runtime. The architecture separates configuration, implementation, and creation logic.

```mermaid
graph TB
    subgraph "Configuration Layer"
        BaseConfig["BaseMemoryConfigs"]
        RetrieveStrat["retrieve_strategy<br/>embedding/context/hybrid"]
        BM25Cfg["BM25Config<br/>k1, b, tokenizer, etc."]
    end
    
    subgraph "Factory Layer"
        RetFactory["RetrieverFactory"]
        CreateMethod["create()"]
    end
    
    subgraph "Implementation Layer"
        BaseRetriever["BaseRetriever<br/>(Abstract Interface)"]
        EmbedRetriever["EmbeddingRetriever<br/>Qdrant vector search"]
        ContextRetriever["ContextRetriever<br/>BM25 keyword search"]
        CustomRetriever["CustomRetriever<br/>(Your implementation)"]
    end
    
    subgraph "LightMemory Core"
        LM["LightMemory.retrieve()"]
        Strategy["Strategy dispatcher"]
    end
    
    BaseConfig --> RetrieveStrat
    BaseConfig --> BM25Cfg
    
    RetrieveStrat --> RetFactory
    BM25Cfg --> RetFactory
    
    RetFactory --> CreateMethod
    CreateMethod --> BaseRetriever
    
    BaseRetriever --> EmbedRetriever
    BaseRetriever --> ContextRetriever
    BaseRetriever --> CustomRetriever
    
    LM --> Strategy
    Strategy --> EmbedRetriever
    Strategy --> ContextRetriever
    Strategy --> CustomRetriever
```

**Diagram: Retriever Factory Pattern and Integration Points**

The retriever lifecycle flows as follows:

1. **Configuration**: Retriever-specific settings are defined in configuration classes
2. **Factory Creation**: `RetrieverFactory.create()` instantiates the appropriate retriever based on strategy
3. **Integration**: `LightMemory.retrieve()` dispatches queries to the selected retriever
4. **Execution**: The retriever searches stored memories and returns ranked results

Sources: High-level system diagrams, inferred architecture

---

## Required Components

To add a new retriever, you must implement three components:

| Component | Purpose | Location Pattern |
|-----------|---------|------------------|
| Configuration Class | Define retriever-specific parameters and validation | `src/lightmem/configs/retriever/{name}.py` |
| Retriever Implementation | Implement search and ranking logic | `src/lightmem/factory/retriever/{category}/{name}.py` |
| Factory Registration | Register retriever type with factory | Modify `RetrieverFactory` |

Sources: Project structure patterns from [src/lightmem/configs/retriever/bm25.py]() and [src/lightmem/factory/retriever/contextretriever/bm25.py]()

---

## Step 1: Create Configuration Class

Configuration classes define the parameters your retriever needs. They must inherit from `pydantic.BaseModel` for validation and serialization.

```mermaid
graph LR
    subgraph "BM25Config Example"
        BC["BM25Config"]
        k1["k1: float = 1.5<br/>Term frequency scaling"]
        b["b: float = 0.75<br/>Length normalization"]
        tokenizer["tokenizer: Optional[str]<br/>Tokenizer identifier"]
        stemming["use_stemming: bool = False"]
        lowercase["lowercase: bool = True"]
        ondisk["on_disk: bool = False<br/>Local cache"]
    end
    
    Validators["model_validator<br/>check_params()<br/>validate_extra_fields()"]
    
    BC --> k1
    BC --> b
    BC --> tokenizer
    BC --> stemming
    BC --> lowercase
    BC --> ondisk
    BC --> Validators
```

**Diagram: Configuration Class Structure**

### Implementation Guidelines

**File Location**: `src/lightmem/configs/retriever/{your_retriever_name}.py`

**Required Elements**:

1. **Field Definitions**: Use `pydantic.Field` with default values and descriptions
2. **Parameter Validation**: Implement `@model_validator` for range checks and dependencies
3. **Extra Field Detection**: Prevent typos by validating allowed fields
4. **Model Configuration**: Set `arbitrary_types_allowed = True` if using complex types
5. **Readable Representation**: Override `__repr__()` for debugging

### Example Structure (Based on BM25Config)

The BM25Config implementation demonstrates best practices:

- **Lines 8-13**: Field definitions with defaults and descriptions using `Field()`
- **Lines 15-24**: Parameter validation ensuring k1 > 0 and 0 < b ≤ 1
- **Lines 26-37**: Extra field validation preventing configuration errors
- **Lines 39-41**: Model configuration allowing arbitrary types
- **Lines 43-47**: Custom string representation for debugging

**Key Validation Patterns**:

```python
# Range validation
if not (0 < k1):
    raise ValueError("Parameter 'k1' must be greater than 0.")

# Allowed fields check
allowed_fields = set(cls.model_fields.keys())
extra_fields = input_fields - allowed_fields
if extra_fields:
    raise ValueError(f"Extra fields not allowed: {', '.join(extra_fields)}")
```

Sources: [src/lightmem/configs/retriever/bm25.py:1-48]()

---

## Step 2: Implement Retriever Class

Retrievers must implement a consistent interface for searching memories. While the exact base class interface is not shown in the provided files, we can infer requirements from system behavior.

```mermaid
graph TB
    subgraph "Base Retriever Interface"
        Init["__init__(config, embedder, history_db)"]
        Index["index(memories)<br/>Build search index"]
        Search["search(query, limit, filters)<br/>Return ranked results"]
        Update["update(new_memories)<br/>Incremental indexing"]
    end
    
    subgraph "BM25 Implementation"
        BM25Init["Parse config parameters"]
        BM25Index["Build BM25 index<br/>Tokenize corpus"]
        BM25Search["Calculate BM25 scores<br/>Rank by relevance"]
        BM25Update["Add to existing index"]
    end
    
    subgraph "Custom Implementation"
        CustomInit["Initialize backend"]
        CustomIndex["Build custom index"]
        CustomSearch["Apply ranking algorithm"]
        CustomUpdate["Incremental updates"]
    end
    
    Init --> BM25Init
    Index --> BM25Index
    Search --> BM25Search
    Update --> BM25Update
    
    Init --> CustomInit
    Index --> CustomIndex
    Search --> CustomSearch
    Update --> CustomUpdate
```

**Diagram: Retriever Interface and Implementation Mapping**

### Core Methods

**File Location**: `src/lightmem/factory/retriever/{category}/{your_retriever_name}.py`

### Method: `__init__(config, embedder=None, history_db=None)`

**Purpose**: Initialize retriever with configuration and dependencies

**Parameters**:
- `config`: Your custom configuration class instance
- `embedder`: Optional text embedder (for hybrid approaches)
- `history_db`: Optional history database connection (for metadata filtering)

**Responsibilities**:
- Parse and store configuration parameters
- Initialize search backend/index structures
- Set up tokenizers, stemmers, or other preprocessing tools
- Validate dependencies

### Method: `index(memories: List[MemoryEntry])`

**Purpose**: Build searchable index from memory entries

**Parameters**:
- `memories`: List of `MemoryEntry` objects to index

**Responsibilities**:
- Extract searchable text from memory entries
- Apply preprocessing (tokenization, stemming, lowercasing)
- Build index structures (inverted index, term statistics, etc.)
- Store document-to-memory mapping

**Return**: None (modifies internal state)

### Method: `search(query: str, limit: int = 10, filters: Optional[Dict] = None)`

**Purpose**: Execute search query and return ranked results

**Parameters**:
- `query`: Search query string
- `limit`: Maximum number of results to return
- `filters`: Optional filters for metadata (timestamps, speakers, categories)

**Responsibilities**:
- Preprocess query using same pipeline as documents
- Calculate relevance scores
- Apply ranking algorithm
- Filter by metadata constraints
- Return top-k results

**Return**: List of tuples `(MemoryEntry, score)` ordered by relevance

### Method: `update(new_memories: List[MemoryEntry])`

**Purpose**: Incrementally add new memories to index

**Parameters**:
- `new_memories`: New memory entries to add

**Responsibilities**:
- Add to existing index without full rebuild
- Update statistics (document counts, term frequencies)
- Maintain consistency with existing index

**Return**: None

Sources: Inferred from system architecture and [src/lightmem/factory/retriever/contextretriever/bm25.py]()

---

## Step 3: Register with RetrieverFactory

The `RetrieverFactory` dynamically creates retriever instances based on configuration. You must register your retriever type with the factory.

```mermaid
graph TB
    subgraph "Factory Registration Flow"
        Config["BaseMemoryConfigs<br/>retrieve_strategy='custom'"]
        Factory["RetrieverFactory.create()"]
        Registry["Retriever Type Registry"]
        
        Config --> Factory
        Factory --> Registry
        
        Registry --> Check{"Strategy type?"}
        Check -->|"embedding"| Embed["Create EmbeddingRetriever"]
        Check -->|"context"| Context["Create ContextRetriever<br/>BM25"]
        Check -->|"custom"| Custom["Create CustomRetriever"]
        
        Embed --> Return["Return retriever instance"]
        Context --> Return
        Custom --> Return
    end
```

**Diagram: Factory Registration and Instantiation Flow**

### Registration Steps

**File Location**: `src/lightmem/factory/retriever/__init__.py` (inferred location)

1. **Import your retriever and config**:
   ```python
   from .contextretriever.bm25 import BM25Retriever
   from ...configs.retriever.bm25 import BM25Config
   from .yourretriever import YourRetriever
   from ...configs.retriever.yourconfig import YourRetrieverConfig
   ```

2. **Add to factory registry**:
   ```python
   RETRIEVER_REGISTRY = {
       "bm25": (BM25Retriever, BM25Config),
       "your_retriever_name": (YourRetriever, YourRetrieverConfig),
   }
   ```

3. **Update factory create method** (if needed):
   ```python
   @staticmethod
   def create(strategy: str, config_dict: Dict, **kwargs):
       if strategy not in RETRIEVER_REGISTRY:
           raise ValueError(f"Unknown retriever: {strategy}")
       
       RetrieverClass, ConfigClass = RETRIEVER_REGISTRY[strategy]
       config = ConfigClass(**config_dict)
       return RetrieverClass(config, **kwargs)
   ```

### Naming Conventions

- **Strategy name**: Use lowercase with underscores (e.g., `"semantic_search"`, `"neural_rerank"`)
- **Config class**: Suffix with `Config` (e.g., `SemanticSearchConfig`)
- **Retriever class**: Suffix with `Retriever` (e.g., `SemanticSearchRetriever`)
- **File name**: Match strategy name (e.g., `semantic_search.py`)

Sources: Inferred from factory pattern architecture

---

## Step 4: Integration with LightMemory

LightMemory's `retrieve()` method dispatches to retrievers based on the configured `retrieve_strategy`.

```mermaid
graph TB
    UserQuery["User Query"] --> Retrieve["LightMemory.retrieve()"]
    
    Retrieve --> StrategyCheck{"retrieve_strategy"}
    
    StrategyCheck -->|"embedding"| EmbedFlow["1. Embed query<br/>2. Vector search (Qdrant)<br/>3. Return semantic matches"]
    StrategyCheck -->|"context"| ContextFlow["1. Tokenize query<br/>2. BM25 search<br/>3. Return keyword matches"]
    StrategyCheck -->|"hybrid"| HybridFlow["1. BM25 filtering<br/>2. Vector reranking<br/>3. Return combined results"]
    StrategyCheck -->|"custom"| CustomFlow["1. Custom preprocessing<br/>2. Custom search logic<br/>3. Custom ranking"]
    
    EmbedFlow --> Format["Format results with<br/>timestamps, metadata"]
    ContextFlow --> Format
    HybridFlow --> Format
    CustomFlow --> Format
    
    Format --> Return["Return List[MemoryEntry]"]
```

**Diagram: Retrieval Strategy Dispatch in LightMemory**

### Configuration Requirements

To make your retriever available, update configuration templates:

**File**: Configuration JSON files (e.g., `examples/example.json`)

```json
{
  "retrieve_strategy": "your_retriever_name",
  "bm25_config": {
    "k1": 1.5,
    "b": 0.75
  },
  "your_retriever_config": {
    "param1": "value1",
    "param2": 123
  }
}
```

### Retriever Lifecycle in LightMemory

1. **Initialization**: Created when `LightMemory.from_config()` is called
2. **Indexing**: Populated when memories are added via `add_memory()`
3. **Retrieval**: Queried via `retrieve()` method
4. **Updates**: Modified during memory consolidation or offline updates

Sources: Inferred from system architecture and integration patterns

---

## Step 5: Handle Metadata and Filtering

Retrievers should support filtering by memory metadata fields.

### Supported Filter Types

| Filter Type | Field | Example Usage |
|-------------|-------|---------------|
| Temporal | `start_timestamp`, `end_timestamp` | Retrieve memories from specific time ranges |
| Speaker | `speakers` | Filter by conversation participants |
| Category | `categories` | Filter by memory type (personal, work, etc.) |
| Session | `session_id` | Retrieve from specific conversation sessions |

### Filter Implementation Pattern

```python
def search(self, query: str, limit: int = 10, filters: Optional[Dict] = None):
    # Get initial results
    candidates = self._execute_search(query)
    
    # Apply metadata filters
    if filters:
        if "start_timestamp" in filters:
            candidates = [c for c in candidates 
                         if c.end_timestamp >= filters["start_timestamp"]]
        
        if "speakers" in filters:
            target_speakers = set(filters["speakers"])
            candidates = [c for c in candidates 
                         if any(s in target_speakers for s in c.speakers)]
        
        if "categories" in filters:
            target_categories = set(filters["categories"])
            candidates = [c for c in candidates 
                         if any(cat in target_categories for cat in c.categories)]
    
    # Rank and limit
    return candidates[:limit]
```

Sources: Inferred from memory entry structure and retrieval requirements

---

## Step 6: Testing and Validation

### Unit Testing Checklist

**Test File Location**: `tests/test_retriever_{your_name}.py`

#### Configuration Tests
- [ ] Valid configuration loads without errors
- [ ] Invalid parameters raise appropriate errors
- [ ] Extra fields are rejected
- [ ] Default values are applied correctly

#### Indexing Tests
- [ ] Empty memory list handled gracefully
- [ ] Single memory indexed correctly
- [ ] Multiple memories indexed without conflicts
- [ ] Duplicate detection (if applicable)

#### Search Tests
- [ ] Exact match queries return correct results
- [ ] Partial match queries rank appropriately
- [ ] No results case handled (returns empty list)
- [ ] Result limit respected
- [ ] Relevance scores calculated correctly

#### Filtering Tests
- [ ] Timestamp filters work correctly
- [ ] Speaker filters work correctly
- [ ] Category filters work correctly
- [ ] Multiple filters combine with AND logic
- [ ] Empty filter dict returns all results

#### Update Tests
- [ ] Incremental updates add new memories
- [ ] Statistics updated correctly after additions
- [ ] No degradation in search quality

### Integration Testing

Create an integration test that:

1. Initializes LightMemory with your retriever configuration
2. Adds sample memories via `add_memory()`
3. Retrieves using various queries
4. Validates result quality and ranking

```python
# Example integration test structure
def test_custom_retriever_integration():
    config = {
        "retrieve_strategy": "your_retriever",
        "your_retriever_config": {...}
    }
    
    lm = LightMemory.from_config(config)
    
    # Add test memories
    messages = [...]
    lm.add_memory(messages)
    
    # Test retrieval
    results = lm.retrieve("test query", limit=5)
    
    assert len(results) > 0
    assert all(isinstance(r, MemoryEntry) for r in results)
```

### Performance Benchmarks

Evaluate your retriever on:

- **Indexing Speed**: Time to index N memories
- **Search Latency**: Query response time
- **Memory Usage**: RAM consumption with large indices
- **Accuracy**: Precision@K and Recall@K on test datasets

Sources: Inferred testing best practices

---

## Example: Hybrid Retriever Pattern

A common pattern is combining multiple retrieval strategies. Here's the conceptual structure:

```mermaid
graph TB
    Query["User Query"] --> HybridRetriever["HybridRetriever"]
    
    subgraph "Stage 1: Coarse Filtering"
        BM25["BM25 Search"]
        TopN["Select Top N<br/>candidates"]
        
        HybridRetriever --> BM25
        BM25 --> TopN
    end
    
    subgraph "Stage 2: Semantic Reranking"
        Embed["Embed Query"]
        VectorSim["Calculate<br/>Vector Similarity"]
        Rerank["Rerank by<br/>Semantic Score"]
        
        TopN --> Embed
        Embed --> VectorSim
        VectorSim --> Rerank
    end
    
    subgraph "Stage 3: Score Fusion"
        Combine["Weighted Combination<br/>alpha * BM25 + (1-alpha) * Vector"]
        FinalRank["Final Ranking"]
        
        Rerank --> Combine
        BM25 --> Combine
        Combine --> FinalRank
    end
    
    FinalRank --> Results["Return Top K Results"]
```

**Diagram: Multi-Stage Hybrid Retrieval Pattern**

### Hybrid Retriever Configuration

```python
class HybridRetrieverConfig(BaseModel):
    bm25_config: BM25Config
    vector_weight: float = Field(0.5, ge=0, le=1)
    stage1_limit: int = Field(100, description="Candidates for reranking")
    final_limit: int = Field(10)
```

### Benefits of Multi-Stage Approach

- **Efficiency**: BM25 filters reduce expensive vector operations
- **Accuracy**: Vector reranking improves semantic relevance
- **Flexibility**: Configurable weights balance precision vs. recall

Sources: High-level architecture diagrams, hybrid retrieval strategy

---

## Common Pitfalls and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Configuration mismatch** | Factory can't instantiate retriever | Ensure config class matches retriever constructor signature |
| **Missing validation** | Invalid parameters accepted | Add `@model_validator` methods to config class |
| **Memory leaks** | RAM grows unbounded | Implement index pruning or disk-backed storage |
| **Slow incremental updates** | Performance degrades over time | Use efficient data structures (e.g., prefix trees, inverted index) |
| **Inconsistent preprocessing** | Search doesn't match indexed content | Apply identical preprocessing to queries and documents |
| **Missing metadata** | Filters don't work | Extract and store all relevant metadata during indexing |

---

## Reference Implementation Checklist

Before considering your retriever complete:

- [ ] Configuration class with validation
- [ ] Retriever class implementing all required methods
- [ ] Factory registration
- [ ] Documentation strings for all public methods
- [ ] Unit tests achieving >80% coverage
- [ ] Integration test with LightMemory
- [ ] Performance benchmarks documented
- [ ] Example configuration JSON
- [ ] Error handling for edge cases
- [ ] Logging statements for debugging

---

## Further Reading

- [Retrieval Strategy Configuration](#4.6): How to configure and select retrieval strategies
- [BM25 Context Retrieval](#4.6.1): Detailed configuration for the BM25 retriever
- [Adding New Memory Managers](#9.2.1): Similar extension pattern for memory managers
- [Adding New Embedders](#9.2.3): Extension pattern for embedding backends
- [Extending LightMem](#9.2): Overview of all extension points

Sources: Table of contents

---

