<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 9 Storage and Indexing · fetched 2026-11-19 -->

# Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/txtai/ann/__init__.py](src/python/txtai/ann/__init__.py)
- [src/python/txtai/ann/base.py](src/python/txtai/ann/base.py)
- [src/python/txtai/embeddings/index/transform.py](src/python/txtai/embeddings/index/transform.py)
- [src/python/txtai/vectors/base.py](src/python/txtai/vectors/base.py)
- [src/python/txtai/vectors/recovery.py](src/python/txtai/vectors/recovery.py)

</details>



This document covers the storage and indexing infrastructure that powers txtai's vector search capabilities. It explains how the `Vectors` and `ANN` (Approximate Nearest Neighbor) components work together to transform documents into searchable embeddings and build efficient indexes for similarity search.

The storage and indexing layer sits beneath the Embeddings Database (see [Embeddings Database Deep Dive](#3)) and provides the foundational mechanisms for vector generation, index construction, and similarity search. For information about database backends that store document content alongside vectors, see [Database Backends](#9.3). For details about specific ANN implementations like Faiss and Hnswlib, see [ANN Backends](#9.2).

## Architecture Overview

The storage and indexing system consists of two primary components that work in tandem:

```mermaid
graph TB
    Documents["Documents<br/>(id, data, tags)"]
    
    subgraph VectorsComponent["Vectors Component"]
        VectorsBase["Vectors<br/>src/python/txtai/vectors/base.py"]
        ModelCache["Model Cache<br/>Shared instances"]
        VectorModel["Vector Model<br/>Transformers/LiteLLM/etc"]
    end
    
    subgraph IndexBuilding["Index Building Pipeline"]
        Prepare["prepare()<br/>Tokenization + Instructions"]
        Encode["encode()<br/>Model inference"]
        Truncate["truncate()<br/>Dimensionality reduction"]
        Normalize["normalize()<br/>L2 normalization"]
        Quantize["quantize()<br/>Scalar quantization"]
        Spool["spool()<br/>Streaming to disk"]
    end
    
    subgraph ANNComponent["ANN Component"]
        ANNBase["ANN<br/>src/python/txtai/ann/base.py"]
        Backend["Backend Index<br/>Faiss/Hnswlib/NumPy/etc"]
    end
    
    subgraph Persistence["Persistence Layer"]
        SaveLoad["save()/load()<br/>Index serialization"]
        Recovery["Recovery<br/>src/python/txtai/vectors/recovery.py"]
        Metadata["metadata()<br/>Build tracking"]
    end
    
    Documents --> VectorsBase
    VectorsBase --> ModelCache
    ModelCache --> VectorModel
    
    VectorsBase --> Prepare
    Prepare --> Encode
    Encode --> Truncate
    Truncate --> Normalize
    Normalize --> Quantize
    Quantize --> Spool
    
    Spool --> ANNBase
    ANNBase --> Backend
    
    Backend --> SaveLoad
    ANNBase --> Recovery
    ANNBase --> Metadata
    
    SaveLoad --> DiskCloud["Local/Cloud Storage"]
```

**Sources:** [src/python/txtai/vectors/base.py:17-477](), [src/python/txtai/ann/base.py:11-154](), [src/python/txtai/vectors/recovery.py:9-58]()

The `Vectors` class handles document-to-vector transformation, while the `ANN` class manages index construction and search. Documents flow through the vectors pipeline (preparation, encoding, normalization, quantization) before being stored in an ANN index for efficient similarity search.

## Vectors Base Class

The `Vectors` class is the foundation for all vector model implementations. It transforms input content (text, tokens, or pre-computed arrays) into numeric embeddings that can be indexed and searched.

### Core Responsibilities

| Method | Purpose | Key Parameters |
|--------|---------|---------------|
| `loadmodel(path)` | Loads the underlying vector model | `path`: model identifier or file path |
| `encode(data, category)` | Transforms data into embeddings | `category`: instruction type (query/data) |
| `index(documents, batchsize, checkpoint)` | Bulk processes documents to embeddings | `checkpoint`: enables recovery |
| `vectors(documents, batchsize, checkpoint, buffer, dtype)` | Returns memory-mapped embeddings array | `buffer`: memmap file path |
| `transform(document)` | Converts single document to embedding | - |
| `batchtransform(documents, category)` | Converts batch to embeddings | `category`: instruction type |

**Sources:** [src/python/txtai/vectors/base.py:17-108](), [src/python/txtai/vectors/base.py:109-150](), [src/python/txtai/vectors/base.py:152-186]()

### Configuration Parameters

The `Vectors` class accepts a configuration dictionary with the following key parameters:

```python
{
    "path": "model path or identifier",           # Model to load
    "dimensions": 768,                             # Embedding dimensions (set after init)
    "tokenize": True,                              # Enable string tokenization
    "encodebatch": 32,                             # Batch size for encoding
    "instructions": {                              # Instruction-based embeddings
        "query": "search_query: ",
        "data": "search_document: "
    },
    "dimensionality": 512,                         # Truncate to this dimensionality
    "quantize": 1                                  # 1-8 bit quantization (or False)
}
```

**Sources:** [src/python/txtai/vectors/base.py:22-59]()

### Model Caching

The `load()` method implements model caching to prevent loading the same model multiple times:

```mermaid
graph LR
    LoadRequest["load(path)"]
    CheckCache{"path in<br/>models cache?"}
    ReturnCached["Return cached model"]
    LoadNew["loadmodel(path)"]
    StoreCache["Store in cache"]
    ReturnNew["Return model"]
    
    LoadRequest --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| LoadNew
    LoadNew --> StoreCache
    StoreCache --> ReturnNew
```

**Sources:** [src/python/txtai/vectors/base.py:87-107]()

This ensures that multiple `Embeddings` instances using the same model path share a single model instance, reducing memory usage.

## Index Building Pipeline

The index building process transforms a stream of documents into vectors and writes them to disk in a memory-efficient manner. This is the core operation when calling `embeddings.index()`.

### Index Workflow

The `Transform` class coordinates the flow of documents into various data stores during indexing.

```mermaid
graph TB
    Start["Transform.__call__(documents, buffer)"]
    
    subgraph VectorsFlow["Vectors Flow"]
        CallVectors["Transform.vectors()"]
        ModelVectors["Vectors.vectors()"]
        ModelIndex["Vectors.index()"]
    end
    
    subgraph DataStoreFlow["Data Store Flow"]
        Stream["Transform.stream()"]
        LoadBatch["Transform.load()"]
        DBInsert["Database.insert()"]
        ScoringInsert["Scoring.insert()"]
    end
    
    Start --> CallVectors
    CallVectors --> ModelVectors
    ModelVectors --> ModelIndex
    ModelIndex --> Stream
    Stream --> LoadBatch
    LoadBatch --> DBInsert
    LoadBatch --> ScoringInsert
```

**Sources:** [src/python/txtai/embeddings/index/transform.py:57-79](), [src/python/txtai/embeddings/index/transform.py:120-165](), [src/python/txtai/embeddings/index/transform.py:167-206]()

### Streaming to Disk (Spooling)

The `spool()` method creates a temporary file to write embeddings as they are generated, preventing memory exhaustion when processing large datasets:

```python
# When checkpoint is disabled, creates a temporary file
tempfile.NamedTemporaryFile(mode="wb", suffix=".npy", delete=False)

# When checkpoint is enabled, writes to checkpoint directory
f"{checkpoint}/{vectorsid}"
```

**Sources:** [src/python/txtai/vectors/base.py:261-279]()

### Memory-Mapped Arrays

The `vectors()` method consumes the spooled embeddings and returns them as a memory-mapped array, allowing txtai to handle embedding sets larger than available RAM.

**Sources:** [src/python/txtai/vectors/base.py:152-186]()

## Vector Transformations

Before embeddings reach the ANN index, they undergo a series of transformations in the `vectorize()` method:

```mermaid
graph TB
    Input["Input data<br/>(text, tokens, or arrays)"]
    Encode["encode(data, category)<br/>Model inference"]
    CheckTruncate{"dimensionality < <br/>embedding.shape[1]?"}
    Truncate["truncate(embeddings)<br/>embeddings[:, :dimensionality]"]
    Normalize["normalize(embeddings)<br/>L2 normalization"]
    CheckQuantize{"qbits<br/>configured?"}
    Quantize["quantize(embeddings)<br/>Scalar quantization"]
    Output["Output embeddings"]
    
    Input --> Encode
    Encode --> CheckTruncate
    CheckTruncate -->|Yes| Truncate
    CheckTruncate -->|No| Normalize
    Truncate --> Normalize
    Normalize --> CheckQuantize
    CheckQuantize -->|Yes| Quantize
    CheckQuantize -->|No| Output
    Quantize --> Output
```

**Sources:** [src/python/txtai/vectors/base.py:354-389]()

### Truncation and Quantization

- **Truncation**: Reduces dimensionality by keeping only the first N dimensions, leveraging Matryoshka Representation Learning (MRL). [src/python/txtai/vectors/base.py:415-429]()
- **Normalization**: Applies L2 normalization so that dot product similarity equals cosine similarity. [src/python/txtai/vectors/base.py:431-448]()
- **Quantization**: Supports 1-8 bit scalar quantization to reduce memory footprint by up to 32x. [src/python/txtai/vectors/base.py:450-476]()

## ANN Base Class

The `ANN` class provides an interface for Approximate Nearest Neighbor indexes that enable fast similarity search over large vector collections.

### Core Interface

| Method | Purpose |
|--------|---------|
| `load(path)` | Loads a saved index from disk |
| `index(embeddings)` | Builds a new index |
| `append(embeddings)` | Adds vectors to existing index |
| `delete(ids)` | Removes vectors by ID |
| `search(queries, limit)` | Finds nearest neighbors |
| `save(path)` | Persists index to disk |

**Sources:** [src/python/txtai/ann/base.py:11-103]()

## Recovery and Checkpointing

The recovery system enables resuming interrupted index builds, which is critical for large datasets.

### Vectors ID and Recovery

Each vectors configuration gets a deterministic UUID based on configuration parameters. The `Recovery` class handles streaming existing embeddings from a vector checkpoint file if a build is resumed.

```python
# src/python/txtai/vectors/recovery.py
class Recovery:
    def __init__(self, checkpoint, vectorsid, load):
        # Copies current checkpoint to recovery and opens for reading
        shutil.copyfile(path, self.path)
        self.spool = open(self.path, "rb")
```

**Sources:** [src/python/txtai/vectors/base.py:245-259](), [src/python/txtai/vectors/recovery.py:9-38]()

## Summary

The storage and indexing infrastructure provides:

| Component | Responsibility | Key Classes |
|-----------|---------------|-------------|
| **Vectors** | Document-to-vector transformation | `Vectors` [src/python/txtai/vectors/base.py:17]() |
| **ANN** | Index construction and search | `ANN` [src/python/txtai/ann/base.py:11]() |
| **Transform** | Orchestrating index actions | `Transform` [src/python/txtai/embeddings/index/transform.py:10]() |
| **Recovery** | Checkpoint and resume | `Recovery` [src/python/txtai/vectors/recovery.py:9]() |

For details on specific ANN backend implementations (Faiss, Hnswlib, etc.), see [ANN Backends](#9.2). For database backends that store document content, see [Database Backends](#9.3).

---

