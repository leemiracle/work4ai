<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 2 Memory System · fetched 2026-11-12 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/__init__.py](puppy/__init__.py)
- [puppy/embedding.py](puppy/embedding.py)
- [puppy/memory_functions/__init__.py](puppy/memory_functions/__init__.py)
- [puppy/memory_functions/access_counter.py](puppy/memory_functions/access_counter.py)
- [puppy/memory_functions/compound_score.py](puppy/memory_functions/compound_score.py)
- [puppy/memory_functions/decay.py](puppy/memory_functions/decay.py)
- [puppy/memorydb.py](puppy/memorydb.py)

</details>



The Memory System is a hierarchical memory architecture that enables the FinMem trading agent to retain and access information over time with varying levels of persistence. It supports storing market data, agent reflections, and other trading-related information.

For an overview of how the Memory System fits into the larger FinMem architecture, see [FinMem-LLM-StockTrading Overview](#1).

## Architecture Overview

The Memory System consists of four distinct memory layers, each with different retention characteristics:

```mermaid
classDiagram
    class BrainDB {
        +MemoryDB short_term_memory
        +MemoryDB mid_term_memory
        +MemoryDB long_term_memory
        +MemoryDB reflection_memory
        +add_memory_short()
        +add_memory_mid()
        +add_memory_long()
        +add_memory_reflection()
        +query_short()
        +query_mid()
        +query_long()
        +query_reflection()
        +update_access_count_with_feed_back()
        +step()
    }
    
    class MemoryDB {
        +SortedList score_memory
        +faiss.IndexIDMap2 index
        +add_memory()
        +query()
        +update_access_count_with_feed_back()
        +_decay()
        +_clean_up()
        +step()
        +prepare_jump()
        +accept_jump()
    }
    
    class MemoryEntry {
        +str text
        +int id
        +float important_score
        +float recency_score
        +float delta
        +float important_score_recency_compound_score
        +int access_counter
        +date date
    }
    
    BrainDB *-- MemoryDB : contains
    MemoryDB *-- MemoryEntry : contains
```

Sources: [puppy/memorydb.py:32-458](), [puppy/memorydb.py:461-828]()

### Memory Layers

1. **Short-term Memory**: 
   - Stores recent information with rapid decay
   - Lowest initial importance scores
   - Can jump to mid-term when sufficiently important

2. **Mid-term Memory**:
   - Retains moderately important information
   - Medium initial importance scores
   - Can jump to long-term or short-term based on importance

3. **Long-term Memory**:
   - Preserves highly important information
   - Highest initial importance scores
   - Can jump to mid-term if importance decreases

4. **Reflection Memory**:
   - Stores agent's reflections and learnings
   - Separate from the main memory hierarchy (no jumps)
   - Used for long-term strategy development

Sources: [puppy/memorydb.py:461-828](), [puppy/memorydb.py:511-584]()

### Memory Entry Structure

Each memory entry is stored as a dictionary in `score_memory` with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `text` | str | The memory text content |
| `id` | int | Unique identifier |
| `important_score` | float | Importance score |
| `recency_score` | float | Recency score |
| `delta` | float | Time counter for decay |
| `important_score_recency_compound_score` | float | Combined score for sorting |
| `access_counter` | int | Counter for memory usage feedback |
| `date` | date | Date when memory was created |

Sources: [puppy/memorydb.py:112-123]()

## Memory Scoring System

The Memory System uses a sophisticated scoring mechanism to determine memory retention, retrieval, and movement between layers:

```mermaid
graph TD
    A["Memory Entry"] --> B["important_score"]
    A --> C["recency_score"]
    A --> D["delta"]
    
    B --> E["important_score_recency_compound_score"]
    C --> E
    
    F["ExponentialDecay.__call__"] --> B
    F --> C
    F --> D
    
    G["LinearImportanceScoreChange.__call__"] --> B
    H["access_counter"] --> G
    
    I["Query Text"] --> J["Vector Embedding"]
    J --> K["FAISS Similarity Search"]
    K --> L["similarity_score"]
    
    L --> M["LinearCompoundScore.merge_score"]
    E --> M
    M --> N["Final Retrieval Score"]
    
    O["Jump Thresholds"] --> P["Memory Jumps"]
    B --> P
```

Sources: [puppy/memorydb.py:104-110](), [puppy/memory_functions/compound_score.py:1-11](), [puppy/memory_functions/decay.py:5-21]()

### Score Types

1. **Importance Score** (`important_score`):
   - Measures memory relevance and value
   - Initialized differently for each memory layer
   - Increases with positive feedback
   - Decays gradually over time
   - Determines memory jumps between layers

2. **Recency Score** (`recency_score`):
   - Measures temporal relevance
   - Initialized to 1.0
   - Decays exponentially over time
   - Affects compound score calculation

3. **Compound Score** (`important_score_recency_compound_score`):
   - Combines importance and recency
   - Used for sorting memories in `score_memory`
   - Formula: `recency_score + importance_score / 100`

4. **Final Retrieval Score**:
   - Used only during memory queries
   - Combines vector similarity with compound score
   - Formula: `similarity_score + compound_score`

Sources: [puppy/memory_functions/compound_score.py:1-11](), [puppy/memorydb.py:197-201]()

### Score Calculation Classes

The scoring system utilizes several specialized classes:

1. **`ExponentialDecay`**: Decays importance and recency scores
2. **`LinearImportanceScoreChange`**: Updates importance based on access
3. **`LinearCompoundScore`**: Calculates compound and retrieval scores
4. **`ImportanceScoreInitialization`**: Sets initial importance scores

Sources: [puppy/memory_functions/decay.py:5-21](), [puppy/memory_functions/access_counter.py:1-4](), [puppy/memory_functions/compound_score.py:1-11]()

## Memory Operations

### Adding Memories

Memories are added through the `BrainDB` methods that delegate to the appropriate `MemoryDB.add_memory` method:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    participant Embed as OpenAILongerThanContextEmb
    participant FAISS as FAISS Index
    
    Agent->>Brain: add_memory_short/mid/long/reflection(symbol, date, text)
    Brain->>Memory: add_memory(symbol, date, text)
    Memory->>Embed: Get embedding for text
    Embed-->>Memory: Return embedding
    Memory->>Memory: Initialize scores
    Memory->>FAISS: Add embedding with ID
    Memory->>Memory: Add to score_memory SortedList
```

Sources: [puppy/memorydb.py:84-136](), [puppy/memorydb.py:596-614]()

### Querying Memories

The query process combines vector similarity search with memory scoring:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    participant Embed as OpenAILongerThanContextEmb
    participant FAISS as FAISS Index
    
    Agent->>Brain: query_short/mid/long/reflection(query_text, top_k, symbol)
    Brain->>Memory: query(query_text, top_k, symbol)
    Memory->>Embed: Get embedding of query_text
    Embed-->>Memory: Return embedding
    Memory->>FAISS: Search for similar embeddings
    FAISS-->>Memory: Return similarity scores and IDs
    Memory->>Memory: Calculate final scores
    Memory->>Memory: Sort and remove duplicates
    Memory-->>Brain: Return text and IDs
    Brain-->>Agent: Return text and IDs
```

Sources: [puppy/memorydb.py:138-218](), [puppy/memorydb.py:616-634]()

### Memory Management

Memory management is performed through `BrainDB.step()`, which orchestrates decay, cleanup, and jumps:

```mermaid
sequenceDiagram
    participant Brain as BrainDB
    participant Short as short_term_memory
    participant Mid as mid_term_memory
    participant Long as long_term_memory
    participant Reflection as reflection_memory
    
    Note over Brain: BrainDB.step()
    
    Brain->>Short: step()
    Short->>Short: _decay()
    Short->>Short: _clean_up()
    
    Brain->>Mid: step()
    Mid->>Mid: _decay()
    Mid->>Mid: _clean_up()
    
    Brain->>Long: step()
    Long->>Long: _decay()
    Long->>Long: _clean_up()
    
    Brain->>Reflection: step()
    Reflection->>Reflection: _decay()
    Reflection->>Reflection: _clean_up()
    
    Note over Brain,Reflection: Memory Jumps
    
    Brain->>Short: prepare_jump()
    Short-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_short, "up")
    
    Brain->>Mid: prepare_jump()
    Mid-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Long: accept_jump(jump_dict_mid, "up")
    Brain->>Short: accept_jump(jump_dict_mid, "down")
    
    Brain->>Long: prepare_jump()
    Long-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_long, "down")
```

Sources: [puppy/memorydb.py:681-769]()

#### Decay Process

All memories decay over time through `ExponentialDecay`:
- Recency score: `new_recency_score = exp(-(delta / recency_factor))`
- Importance score: `new_important_score = important_score * importance_factor`

Sources: [puppy/memory_functions/decay.py:5-21](), [puppy/memorydb.py:248-268]()

#### Cleanup Process

Memories are removed when they fall below configurable thresholds:
- Recency threshold: `recency_score < clean_up_threshold_dict["recency_threshold"]`
- Importance threshold: `important_score < clean_up_threshold_dict["importance_threshold"]`

Sources: [puppy/memorydb.py:270-295]()

#### Memory Jumps

Memories move between layers based on importance score thresholds:
- Jump up: `important_score >= jump_threshold_upper`
- Jump down: `important_score < jump_threshold_lower`

Sources: [puppy/memorydb.py:303-354](), [puppy/memorydb.py:356-378]()

### Updating Access Counts

Memory importance scores can be updated based on usage feedback:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    
    Agent->>Brain: update_access_count_with_feed_back(symbol, ids, feedback)
    Brain->>Memory: update_access_count_with_feed_back(symbol, ids, feedback_list)
    Memory->>Memory: Find memory entries by ID
    Memory->>Memory: Increment access_counter by feedback
    Memory->>Memory: Update important_score using LinearImportanceScoreChange
    Memory->>Memory: Recalculate compound_score
```

Sources: [puppy/memorydb.py:220-246](), [puppy/memorydb.py:636-679](), [puppy/memory_functions/access_counter.py:1-4]()

## Vector Embedding

The Memory System uses `OpenAILongerThanContextEmb` for converting text to vector embeddings:

1. Handles text chunking for long content
2. Uses OpenAI's embedding models (default: `text-embedding-ada-002`)
3. Normalizes embeddings for cosine similarity in FAISS
4. Embedding dimension: 1536 for `text-embedding-ada-002`

```mermaid
graph TD
    A["Memory text"] --> B["OpenAILongerThanContextEmb.__call__"]
    B --> C["OpenAIEmbeddings.embed_documents"]
    C --> D["numpy array of embeddings"]
    D --> E["faiss.normalize_L2"]
    E --> F["Normalized embeddings"]
    F --> G["FAISS Index"]
```

Sources: [puppy/embedding.py:7-98](), [puppy/memorydb.py:92-94]()

## Configuration

The Memory System's behavior can be tuned through various configuration parameters:

### Jump Thresholds
- `jump_threshold_upper`: When to jump to higher memory layer
- `jump_threshold_lower`: When to jump to lower memory layer

### Decay Parameters
- `recency_factor`: Controls recency score decay rate (higher = slower decay)
- `importance_factor`: Controls importance score decay rate (higher = slower decay)

### Cleanup Thresholds
- `recency_threshold`: Minimum acceptable recency score
- `importance_threshold`: Minimum acceptable importance score

### Initial Scores
- Different importance score initialization for each memory layer

Sources: [puppy/memorydb.py:511-584]()

## Implementation Details

### Key Classes and Files

1. **`BrainDB`** [puppy/memorydb.py:461-828](): Main memory management class
2. **`MemoryDB`** [puppy/memorydb.py:32-458](): Individual memory layer implementation
3. **`id_generator_func`** [puppy/memorydb.py:23-29](): Generates unique memory IDs
4. **`ExponentialDecay`** [puppy/memory_functions/decay.py:5-21](): Handles memory decay
5. **`LinearImportanceScoreChange`** [puppy/memory_functions/access_counter.py:1-4](): Updates importance scores
6. **`LinearCompoundScore`** [puppy/memory_functions/compound_score.py:1-11](): Calculates compound scores
7. **`OpenAILongerThanContextEmb`** [puppy/embedding.py:7-98](): Handles text embedding

For more information about memory usage in the agent decision-making process, see [Agent System](#3) and [Trading Reflection](#3.1).

---

