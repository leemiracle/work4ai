<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page BM25 Context Retrieval · fetched 2026-11-19 -->

# BM25 Context Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/configs/retriever/bm25.py](src/lightmem/configs/retriever/bm25.py)
- [src/lightmem/factory/retriever/contextretriever/bm25.py](src/lightmem/factory/retriever/contextretriever/bm25.py)

</details>



This page documents the BM25 context-based retrieval system in LightMem, including its configuration parameters, algorithm details, and usage patterns. BM25 provides keyword-matching retrieval as an alternative or complement to semantic vector search.

For information about overall retrieval strategies (embedding, context, and hybrid), see [Retrieval Strategy Configuration](#4.6). For embedding-based retrieval configuration, see [Embedding and Indexing Configuration](#4.5).

---

## Overview

BM25 (Best Matching 25) is a probabilistic ranking function used for keyword-based document retrieval. In LightMem, the `ContextRetriever` with BM25 provides an alternative to semantic vector search, particularly effective for:

- **Exact term matching**: Queries requiring specific keywords, acronyms, or technical terms
- **Entity-based retrieval**: Finding memories containing specific names, dates, or identifiers
- **Efficient filtering**: First-stage candidate selection in hybrid retrieval strategies
- **Transparent ranking**: Explainable relevance scores based on term frequencies

The BM25 implementation is configured through the `BM25Config` class and integrated into LightMem's retrieval pipeline when `retrieve_strategy` is set to `"context"` or `"hybrid"`.

**Sources**: [src/lightmem/configs/retriever/bm25.py:1-48]()

---

## BM25Config Parameters

The `BM25Config` class defines all configuration options for the BM25 retriever:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `k1` | float | 1.5 | (0, ∞) | Controls term frequency saturation. Higher values increase the impact of term frequency on relevance scores. |
| `b` | float | 0.75 | (0, 1] | Controls document length normalization. Values closer to 1 apply stronger length normalization. |
| `tokenizer` | Optional[str] | None | - | Optional tokenizer identifier or function name for custom tokenization. |
| `use_stemming` | Optional[bool] | False | - | Whether to apply stemming (reducing words to root forms) during tokenization. |
| `lowercase` | Optional[bool] | True | - | Whether to convert text to lowercase before tokenization. |
| `on_disk` | Optional[bool] | False | - | Enable persistent local cache for the indexed corpus to reduce re-indexing overhead. |

### Parameter Details

**k1 (Term Frequency Scaling)**

The `k1` parameter controls how rapidly the impact of term frequency saturates. The BM25 formula includes a term: `(k1 + 1) * tf / (k1 + tf)`, where `tf` is the term frequency.

- **Lower k1** (e.g., 1.0): Term frequency saturates quickly, reducing the advantage of repeated terms
- **Higher k1** (e.g., 2.0): Repeated terms continue to increase relevance scores
- **Default 1.5**: Balanced saturation suitable for most conversational data

**b (Length Normalization)**

The `b` parameter controls document length normalization. BM25 penalizes longer documents to avoid bias toward verbose content.

- **b = 0**: No length normalization (treats all documents equally regardless of length)
- **b = 1**: Full length normalization (strongly penalizes long documents)
- **Default 0.75**: Moderate normalization suitable for variable-length memories

**Tokenization Options**

The tokenization parameters control how text is preprocessed before indexing and querying:

- **tokenizer**: Custom tokenizer function name (if None, uses default whitespace tokenization)
- **use_stemming**: Applies Porter stemming to reduce words to root forms (e.g., "running" → "run")
- **lowercase**: Converts all text to lowercase for case-insensitive matching

**on_disk Cache**

When `on_disk=True`, the BM25 index is persisted to disk, reducing re-indexing overhead when the LightMemory instance is reinitialized. Useful for large memory collections.

**Sources**: [src/lightmem/configs/retriever/bm25.py:5-48]()

---

## BM25 Configuration in LightMem

The following diagram shows how BM25Config integrates into the overall LightMem configuration hierarchy:

```mermaid
graph TB
    BaseMemoryConfigs["BaseMemoryConfigs<br/>(Top-level config)"]
    
    BaseMemoryConfigs --> retrieve_strategy["retrieve_strategy<br/>'context' | 'embedding' | 'hybrid'"]
    BaseMemoryConfigs --> index_strategy["index_strategy<br/>'context' | 'embedding' | 'hybrid'"]
    BaseMemoryConfigs --> bm25_config["bm25_config<br/>(BM25Config instance)"]
    
    bm25_config --> k1["k1: float = 1.5"]
    bm25_config --> b["b: float = 0.75"]
    bm25_config --> tokenizer["tokenizer: Optional[str] = None"]
    bm25_config --> use_stemming["use_stemming: bool = False"]
    bm25_config --> lowercase["lowercase: bool = True"]
    bm25_config --> on_disk["on_disk: bool = False"]
    
    retrieve_strategy -.->|"used when 'context'"| ContextRetriever["ContextRetriever<br/>(factory creates)"]
    bm25_config -.->|"passed to"| ContextRetriever
    
    ContextRetriever --> BM25Impl["BM25 Implementation<br/>rank-bm25 library"]
```

**Sources**: [src/lightmem/configs/retriever/bm25.py:5-14]()

---

## BM25 Algorithm Overview

BM25 ranks documents based on the following formula for a query Q and document D:

```
score(D, Q) = Σ IDF(qi) * [f(qi, D) * (k1 + 1)] / [f(qi, D) + k1 * (1 - b + b * |D| / avgdl)]
```

Where:
- **qi**: Each term in the query Q
- **IDF(qi)**: Inverse Document Frequency of term qi
- **f(qi, D)**: Frequency of term qi in document D
- **|D|**: Length of document D (in tokens)
- **avgdl**: Average document length in the corpus
- **k1, b**: Configurable parameters from BM25Config

### Retrieval Flow with BM25

```mermaid
flowchart TD
    Query["User Query String"]
    
    Query --> PreprocessQuery["Preprocess Query<br/>(lowercase, tokenize, stem)"]
    PreprocessQuery --> QueryTerms["Query Terms: [t1, t2, ...]"]
    
    QueryTerms --> Corpus["Memory Corpus<br/>(all stored MemoryEntry objects)"]
    Corpus --> PreprocessCorpus["Preprocess Corpus<br/>(apply same transformations)"]
    
    PreprocessCorpus --> BuildIndex["Build BM25 Index<br/>(or load from on_disk cache)"]
    
    BuildIndex --> ComputeIDF["Compute IDF for each term"]
    BuildIndex --> ComputeTF["Compute TF for each document"]
    
    QueryTerms --> Score["Compute BM25 Scores<br/>using k1, b parameters"]
    ComputeIDF --> Score
    ComputeTF --> Score
    
    Score --> Rank["Rank Documents by Score"]
    Rank --> TopK["Return Top-K Results<br/>(limit parameter)"]
    
    TopK --> Format["Format with timestamps<br/>and metadata"]
```

**Sources**: [src/lightmem/configs/retriever/bm25.py:8-9](), [src/lightmem/factory/retriever/contextretriever/bm25.py:1-2]()

---

## Configuration Examples

### Basic BM25 Configuration

Minimal configuration for context-based retrieval:

```json
{
  "retrieve_strategy": "context",
  "index_strategy": "context",
  "bm25_config": {
    "k1": 1.5,
    "b": 0.75
  }
}
```

### BM25 with Stemming

Enable stemming for better matching of word variations:

```json
{
  "retrieve_strategy": "context",
  "index_strategy": "context",
  "bm25_config": {
    "k1": 1.5,
    "b": 0.75,
    "use_stemming": true,
    "lowercase": true
  }
}
```

### BM25 with On-Disk Caching

Enable persistent indexing for large corpora:

```json
{
  "retrieve_strategy": "context",
  "index_strategy": "context",
  "bm25_config": {
    "k1": 1.5,
    "b": 0.75,
    "lowercase": true,
    "on_disk": true
  }
}
```

### Tuned BM25 Parameters

Adjust k1 and b for specific domain characteristics:

```json
{
  "retrieve_strategy": "context",
  "index_strategy": "context",
  "bm25_config": {
    "k1": 2.0,
    "b": 0.5,
    "use_stemming": false,
    "lowercase": true
  }
}
```

**Higher k1 (2.0)**: Increases weight on repeated terms (useful for technical documentation where term repetition is significant)

**Lower b (0.5)**: Reduces length normalization penalty (useful when document length is not a strong signal of relevance)

**Sources**: [src/lightmem/configs/retriever/bm25.py:5-14]()

---

## Integration with Retrieval Strategies

BM25 participates in three retrieval strategies configured via `retrieve_strategy`:

### Context-Only Retrieval

```mermaid
graph LR
    Query["Query String"] --> BM25["BM25 Scorer<br/>(ContextRetriever)"]
    BM25 --> Results["Ranked Results<br/>(keyword-based)"]
```

**Configuration**: `retrieve_strategy = "context"`

Pure keyword matching using only BM25 scores. Best for queries with specific terms, names, or technical vocabulary.

### Hybrid Retrieval (Two-Stage)

```mermaid
graph LR
    Query["Query String"] --> Stage1["Stage 1: BM25<br/>(ContextRetriever)"]
    Stage1 --> Candidates["Top-N Candidates<br/>(e.g., top 100)"]
    
    Query2["Query Embedding"] --> Stage2["Stage 2: Vector Similarity<br/>(EmbeddingRetriever)"]
    Candidates --> Stage2
    Stage2 --> Reranked["Reranked Results<br/>(semantic + keyword)"]
```

**Configuration**: `retrieve_strategy = "hybrid"`

Two-stage pipeline:
1. **BM25 filtering**: Efficiently reduces search space using keyword matching
2. **Vector reranking**: Applies semantic similarity on filtered candidates

This combines computational efficiency (BM25 is faster than vector search over large corpora) with semantic accuracy (vector similarity captures meaning beyond keywords).

### Embedding-Only Retrieval

When `retrieve_strategy = "embedding"`, BM25 is not used. See [Embedding and Indexing Configuration](#4.5) for vector-only retrieval.

**Sources**: [src/lightmem/configs/retriever/bm25.py:1-48]()

---

## Code Entity Mapping

The following diagram maps configuration options to code entities:

```mermaid
graph TB
    subgraph "Configuration Layer"
        JSONConfig["example.json<br/>{bm25_config: {...}}"]
        BM25ConfigClass["BM25Config<br/>src/lightmem/configs/retriever/bm25.py"]
    end
    
    subgraph "Validation Layer"
        check_params["check_params()<br/>line 17-24"]
        validate_extra_fields["validate_extra_fields()<br/>line 28-37"]
    end
    
    subgraph "Factory Layer"
        RetrieverFactory["RetrieverFactory<br/>(creates retrievers)"]
        ContextRetriever["ContextRetriever<br/>src/lightmem/factory/retriever/<br/>contextretriever/"]
    end
    
    subgraph "Runtime Layer"
        BM25Impl["BM25 Implementation<br/>rank-bm25 library"]
        retrieve_method["LightMemory.retrieve()<br/>(calls retriever)"]
    end
    
    JSONConfig --> BM25ConfigClass
    BM25ConfigClass --> check_params
    BM25ConfigClass --> validate_extra_fields
    
    BM25ConfigClass --> RetrieverFactory
    RetrieverFactory -->|"instantiates with config"| ContextRetriever
    
    ContextRetriever --> BM25Impl
    retrieve_method --> ContextRetriever
```

**Sources**: [src/lightmem/configs/retriever/bm25.py:15-24](), [src/lightmem/configs/retriever/bm25.py:26-37](), [src/lightmem/factory/retriever/contextretriever/bm25.py:1-2]()

---

## Parameter Validation

The `BM25Config` class includes automatic validation to ensure parameters are within valid ranges:

### Range Validation

[src/lightmem/configs/retriever/bm25.py:15-24]() implements parameter validation:

- **k1 validation**: Must be greater than 0 (`k1 > 0`)
- **b validation**: Must be in range (0, 1] (`0 < b <= 1`)

These constraints are enforced via the `check_params` model validator, which raises `ValueError` if parameters are outside valid ranges.

### Extra Field Validation

[src/lightmem/configs/retriever/bm25.py:26-37]() implements strict field validation:

The `validate_extra_fields` validator prevents typos and configuration errors by rejecting any fields not defined in the `BM25Config` schema. This ensures configuration files don't contain invalid or ignored parameters.

**Example error**:
```python
# Invalid: unknown field 'k2'
{"k1": 1.5, "k2": 0.75}  # Raises: "Extra fields not allowed: k2"
```

**Sources**: [src/lightmem/configs/retriever/bm25.py:15-37]()

---

## Use Cases and Trade-offs

### When to Use BM25 (Context Retrieval)

**Advantages**:
- **Fast computation**: No embedding generation or vector operations required
- **Exact matching**: Perfect for queries with specific terms, codes, or names
- **Transparent ranking**: Scores are interpretable (based on term frequencies)
- **No embedding model needed**: Reduces dependencies and latency

**Best for**:
- Retrieving memories by specific entity names (e.g., "Find conversations with Alice")
- Technical queries with domain-specific terms (e.g., "API endpoint configuration")
- Acronyms and abbreviations that may not embed well
- Large-scale retrieval where embedding all queries is expensive

### When to Use Hybrid Retrieval

**Advantages**:
- **Balanced performance**: Fast filtering + accurate reranking
- **Best of both worlds**: Keyword precision + semantic understanding
- **Efficient scaling**: BM25 reduces vector search space

**Best for**:
- General-purpose retrieval across diverse query types
- Large memory collections (>10,000 entries)
- Queries that may use different terminology than the stored memories

### When to Use Embedding-Only Retrieval

**Advantages**:
- **Semantic understanding**: Captures meaning beyond exact keywords
- **Synonym handling**: Matches "car" with "automobile" automatically
- **Cross-lingual potential**: Can work across language boundaries

**Best for**:
- Conversational queries with paraphrasing
- Queries requiring conceptual similarity rather than term matching
- Smaller memory collections where vector search is fast enough

**Comparison Table**:

| Strategy | Speed | Accuracy | Memory Usage | Configuration Complexity |
|----------|-------|----------|--------------|-------------------------|
| Context (BM25) | Fast | Good for keywords | Low | Simple |
| Embedding | Moderate | Good for semantics | High (vectors) | Moderate (embedder needed) |
| Hybrid | Moderate | Best overall | High | Complex (both systems) |

**Sources**: [src/lightmem/configs/retriever/bm25.py:1-48]()

---

## Parameter Tuning Guidelines

### Tuning k1

| Domain | Recommended k1 | Rationale |
|--------|---------------|-----------|
| Short messages (chat) | 1.2 - 1.5 | Quick saturation for brief texts |
| Long documents | 1.8 - 2.5 | Allow term repetition to matter more |
| Technical content | 1.5 - 2.0 | Balance between term frequency and uniqueness |

### Tuning b

| Domain | Recommended b | Rationale |
|--------|--------------|-----------|
| Uniform length messages | 0.3 - 0.5 | Reduce length bias |
| Variable length content | 0.7 - 0.9 | Strong length normalization |
| Mixed (default) | 0.75 | Balanced normalization |

### Tokenization Settings

| Scenario | use_stemming | lowercase | Rationale |
|----------|-------------|-----------|-----------|
| Case-sensitive entities | False | False | Preserve "NASA" vs "nasa" |
| Natural language | True | True | Normalize word forms |
| Code/technical | False | True | Keep term structure but normalize case |
| Multilingual | False | True | Avoid language-specific stemming issues |

**Sources**: [src/lightmem/configs/retriever/bm25.py:8-13]()

---

## Example: Complete Configuration with BM25

This example shows a full LightMemory configuration using BM25 context retrieval:

```json
{
  "name": "my_memory_with_bm25",
  "retrieve_strategy": "context",
  "index_strategy": "context",
  
  "bm25_config": {
    "k1": 1.5,
    "b": 0.75,
    "tokenizer": null,
    "use_stemming": false,
    "lowercase": true,
    "on_disk": true
  },
  
  "memory_manager_config": {
    "backend": "openai",
    "openai": {
      "model": "gpt-4",
      "api_key": "${OPENAI_API_KEY}"
    }
  },
  
  "history_db_path": "memories.db",
  "update": "online"
}
```

**Initialization**:
```python
from lightmem import LightMemory

# Load configuration with BM25 settings
lm = LightMemory.from_config("config_with_bm25.json")

# Add memories (will be indexed with BM25)
lm.add_memory([
    {"role": "user", "content": "My project uses FastAPI for the backend"},
    {"role": "assistant", "content": "FastAPI is a great choice for async APIs"}
])

# Retrieve using keyword matching
results = lm.retrieve("FastAPI backend implementation", limit=5)
# Returns memories ranked by BM25 scores based on term frequencies
```

**Sources**: [src/lightmem/configs/retriever/bm25.py:1-48]()

---

## Summary

BM25 context retrieval in LightMem provides:

1. **Configurable keyword-based search** via `BM25Config` with tunable `k1` and `b` parameters
2. **Integration with retrieval strategies** (context, hybrid) for flexible memory access
3. **Tokenization options** (stemming, lowercasing) for different domains
4. **Performance optimization** (on-disk caching) for large memory collections
5. **Validation safeguards** to prevent misconfiguration

The BM25 implementation serves as a lightweight alternative to vector search and as a crucial component in hybrid retrieval pipelines, enabling efficient and interpretable memory retrieval based on keyword matching.

**Sources**: [src/lightmem/configs/retriever/bm25.py:1-48](), [src/lightmem/factory/retriever/contextretriever/bm25.py:1-2]()

---

