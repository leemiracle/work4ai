<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/deeplake/__init__.py](python/deeplake/__init__.py)
- [python/deeplake/__init__.pyi](python/deeplake/__init__.pyi)
- [python/deeplake/_tensorflow.py](python/deeplake/_tensorflow.py)
- [python/deeplake/_torch.py](python/deeplake/_torch.py)
- [python/deeplake/core.py](python/deeplake/core.py)
- [python/deeplake/core.pyi](python/deeplake/core.pyi)
- [python/deeplake/formats.py](python/deeplake/formats.py)
- [python/deeplake/formats.pyi](python/deeplake/formats.pyi)
- [python/deeplake/schemas.py](python/deeplake/schemas.py)
- [python/deeplake/schemas.pyi](python/deeplake/schemas.pyi)
- [python/deeplake/storage.py](python/deeplake/storage.py)
- [python/deeplake/storage.pyi](python/deeplake/storage.pyi)
- [python/deeplake/tql.pyi](python/deeplake/tql.pyi)
- [python/deeplake/types.py](python/deeplake/types.py)
- [python/deeplake/types.pyi](python/deeplake/types.pyi)

</details>



Deep Lake is a specialized database designed for AI applications that provides optimized storage, retrieval, and management of data used in machine learning workflows. This document explains the high-level architecture, components, and interactions within the Deep Lake system.

For more specific information about the data model and data types, see [Data Model](#3). For details on vector storage capabilities for LLM applications, see [Vector Store Capabilities](#4).

## System Overview

Deep Lake's architecture consists of a layered design with specialized components that work together to provide efficient data management for AI applications.

```mermaid
graph TD
    Client["Client Application"] --> |"Uses"| DeepLake["Deep Lake Core"]
    
    subgraph "Core Components"
        DeepLake --> DatasetAPI["Dataset API"]
        DatasetAPI --> Storage["Storage Layer"]
        DatasetAPI --> Indexing["Vector & Text Indexing"]
        DatasetAPI --> TQL["Tensor Query Language"]
        DatasetAPI --> Versioning["Version Control System"]
        DatasetAPI --> AsyncOps["Async Operations (Future/FutureVoid)"]
        
        Storage --> StorageProvider["Storage Provider Interface"]
        StorageProvider --> DataFormat["Data Format & Compression"]
    end
    
    StorageProvider --> AWS["AWS S3"]
    StorageProvider --> GCS["Google Cloud Storage"]
    StorageProvider --> Azure["Azure Blob Storage"]
    StorageProvider --> Local["Local Storage"]
    StorageProvider --> Memory["In-Memory Storage"]
    StorageProvider --> Hub["Activeloop Cloud"]
    
    DatasetAPI --> |"Integrates with"| MLFrameworks["ML/AI Frameworks"]
    
    MLFrameworks --> PyTorch["PyTorch (TorchDataset)"]
    MLFrameworks --> TensorFlow["TensorFlow (_from_dataset)"]
    MLFrameworks --> LangChain["LangChain (Vector Store)"]
    MLFrameworks --> LlamaIndex["LlamaIndex (Vector Store)"]
```

Sources:
- [README.md:25-57](https://github.com/activeloopai/deeplake/blob/main/README.md)
- [python/deeplake/__init__.py:1-157](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.py)

## Core Components

### Dataset API

The Dataset API serves as the primary interface for interacting with Deep Lake. It provides methods for creating, accessing, and manipulating datasets and their contents.

```mermaid
graph TD
    Client["Client Application"] -->|"create()/open()"| Dataset["Dataset"]
    
    Dataset -->|"__getitem__"| Column["Column/ColumnView"]
    Dataset -->|"append()/extend()"| DataManipulation["Data Manipulation"]
    Dataset -->|"commit()"| Versioning["Version Control"]
    Dataset -->|"query()"| TQL["Tensor Query Language"]
    
    Dataset -->|"Property"| Metadata["Dataset.metadata"]
    Column -->|"Property"| ColumnMetadata["Column.metadata"]
    
    Dataset -->|"Property"| Branches["Branches"]
    Dataset -->|"Property"| Tags["Tags"]
    
    Dataset -->|"pytorch()/tensorflow()"| MLIntegration["ML Framework Integration"]
```

Sources:
- [python/deeplake/__init__.pyi:147-1154](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.pyi)

Key API components include:

- `Dataset`: The main class representing a Deep Lake dataset
- `Column`: Represents a column in a dataset with specific data type
- `Metadata`: Stores dataset and column-level metadata as key-value pairs
- `Future`/`FutureVoid`: Support asynchronous operations

### Storage System

Deep Lake implements a flexible storage architecture that supports multiple cloud providers and local storage options.

```mermaid
flowchart TD
    DatasetAPI["Dataset API"] --> StorageLayer["Storage Layer"]
    
    StorageLayer --> Reader["Reader"]
    StorageLayer --> Writer["Writer"]
    
    Reader -->|"get()/list()/length()"| StorageBackends["Storage Backends"]
    Writer -->|"set()/remove()"| StorageBackends
    
    StorageLayer --> DataHandling["Data Handling"]
    
    DataHandling --> Chunking["Data Chunking"]
    DataHandling --> Compression["Native Compression"]
    DataHandling --> LazyLoading["Lazy Loading"]
    
    StorageBackends --> S3["AWS S3"]
    StorageBackends --> GCS["Google Cloud Storage"]
    StorageBackends --> Azure["Azure Blob Storage"]
    StorageBackends --> Local["Local Storage"]
    StorageBackends --> Memory["In-Memory Storage"]
    StorageBackends --> Hub["Activeloop Cloud"]
```

Sources:
- [python/deeplake/storage.pyi:1-62](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/storage.pyi)
- [python/deeplake/formats.pyi:1-23](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/formats.pyi)

The storage system features:

1. **Multi-Cloud Support**: Store data on AWS S3, Google Cloud, Azure, or Activeloop's cloud
2. **Reader/Writer Interface**: Unified API for accessing different storage backends
3. **Native Compression**: Store data in optimized formats (JPEG for images, etc.)
4. **Data Chunking**: Split large datasets into manageable chunks
5. **Lazy Loading**: Load data only when needed to minimize memory usage

### Type System

Deep Lake's type system handles various data types commonly used in AI applications, with proper transformation and storage rules.

```mermaid
graph TD
    Type["Type"] --> DataType["DataType"]
    
    Type -->|"Property"| TypeKind["TypeKind"]
    
    TypeKind --> Generic["Generic"]
    TypeKind --> TextType["Text"]
    TypeKind --> DictType["Dict"]
    TypeKind --> EmbeddingType["Embedding"]
    TypeKind --> SequenceType["Sequence"]
    TypeKind --> ImageType["Image"]
    TypeKind --> BoundingBoxType["BoundingBox"]
    TypeKind --> SegmentMaskType["SegmentMask"]
    TypeKind --> PolygonType["Polygon"]
    TypeKind --> MedicalType["Medical"]
    TypeKind --> LinkType["Link"]
    
    DataType --> NumericTypes["Numeric Types"]
    NumericTypes --> Int8["Int8/UInt8"]
    NumericTypes --> Int16["Int16/UInt16"]
    NumericTypes --> Int32["Int32/UInt32"]
    NumericTypes --> Int64["Int64/UInt64"]
    NumericTypes --> Float16["Float16"]
    NumericTypes --> Float32["Float32"]
    NumericTypes --> Float64["Float64"]
    
    DataType --> Bool["Bool"]
    DataType --> Bytes["Bytes"]
    
    Type -->|"Optional"| IndexType["IndexType"]
    
    IndexType --> TextIndexType["TextIndexType"]
    IndexType --> EmbeddingIndexType["EmbeddingIndexType"]
    
    TextIndexType --> Inverted["Inverted"]
    TextIndexType --> BM25["BM25"]
    
    EmbeddingIndexType --> Clustered["Clustered"]
    EmbeddingIndexType --> ClusteredQuantized["ClusteredQuantized"]
```

Sources:
- [python/deeplake/types.pyi:234-317](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/types.pyi)
- [python/deeplake/types.pyi:1-52](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/types.pyi)

### Tensor Query Language (TQL)

Deep Lake's Tensor Query Language provides SQL-like querying with specialized functions for AI data:

```mermaid
graph LR
    Client["Client"] -->|"query()/query_async()"| TQLEngine["TQL Engine"]
    
    TQLEngine --> Parsing["Query Parsing"]
    TQLEngine --> Execution["Query Execution"]
    TQLEngine --> Optimization["Query Optimization"]
    
    TQLEngine -->|"COSINE_SIMILARITY()"| VectorSearch["Vector Similarity Search"]
    TQLEngine -->|"BM25_SIMILARITY()"| TextSearch["Text Search"]
    TQLEngine -->|"register_function()"| CustomFuncs["Custom Functions"]
    
    TQLEngine -->|"Returns"| DatasetView["DatasetView"]
    
    DatasetView -->|"pytorch()/tensorflow()"| MLIntegration["ML Framework Integration"]
```

Sources:
- [python/deeplake/__init__.pyi:543-734](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.pyi)
- [python/deeplake/tql.pyi:1-38](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/tql.pyi)

TQL features include:
- Vector similarity search with `COSINE_SIMILARITY` and `L2_NORM`
- Text search with `BM25_SIMILARITY` and `CONTAINS`
- Standard SQL operations (WHERE, JOIN, ORDER BY, LIMIT)
- Custom function registration through `deeplake.tql.register_function()`

### Asynchronous Operations

Deep Lake implements non-blocking operations through dedicated classes:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "Deep Lake API"
    participant Future as "Future/FutureVoid"
    participant Worker as "Background Worker"
    
    Client->>API: Call async method (open_async, query_async)
    API->>Future: Create Future object
    API->>Worker: Start operation in background
    API-->>Client: Return Future immediately
    
    Client->>Client: Continue execution
    Worker->>Worker: Process operation
    
    alt Check completion
        Client->>Future: is_completed()
        Future-->>Client: Return status (boolean)
    end
    
    alt Wait for result
        Client->>Future: result()/wait()
        Future->>Worker: Wait for completion
        Worker-->>Future: Provide result
        Future-->>Client: Return result to client
    end
    
    alt Use with async/await
        Client->>Future: await future
        Future->>Worker: Wait for completion
        Worker-->>Future: Provide result
        Future-->>Client: Return result to client
    end
```

Sources:
- [python/deeplake/__init__.pyi:147-388](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.pyi)

Key asynchronous components:
- `Future`: For operations that return values (e.g., `open_async`, `query_async`)
- `FutureVoid`: For operations that don't return values (e.g., `commit_async`)
- Both support `is_completed()` checks and async/await syntax

### Version Control System

Deep Lake implements Git-like versioning for datasets:

```mermaid
graph TD
    Dataset["Dataset"] -->|"commit()"| History["Version History"]
    
    Dataset -->|"Property"| Branches["Branches"]
    Dataset -->|"Property"| Tags["Tags"]
    
    Branches -->|"branch()"| Branch["Branch"]
    Tags -->|"tag()"| Tag["Tag"]
    
    Branch -->|"open()"| BranchedDataset["Branched Dataset"]
    Tag -->|"open()/open_async()"| TaggedDataset["Tagged Dataset View"]
    
    Branch -->|"delete()/rename()"| BranchOps["Branch Operations"]
    Tag -->|"delete()/rename()"| TagOps["Tag Operations"]
```

Sources:
- [python/deeplake/__init__.pyi:752-1046](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.pyi)

The version control system provides:
- Branch creation for experimental work
- Tagging for marking important versions
- History tracking for auditing changes
- Operations for managing branches and tags

## External Integrations

Deep Lake integrates with popular ML frameworks and LLM tools:

```mermaid
graph TD
    Dataset["Dataset/DatasetView"] --> PyTorch["PyTorch Integration"]
    Dataset --> TensorFlow["TensorFlow Integration"]
    Dataset --> LLMTools["LLM Tool Integration"]
    
    PyTorch -->|"pytorch()"| TorchDataset["TorchDataset"]
    TensorFlow -->|"tensorflow()"| TFDataset["TensorFlow Dataset"]
    
    LLMTools --> LangChain["LangChain Vector Store"]
    LLMTools --> LlamaIndex["LlamaIndex Integration"]
    
    TorchDataset -->|"Training"| PyTorchModels["PyTorch Models"]
    TFDataset -->|"Training"| TFModels["TensorFlow Models"]
    
    LangChain -->|"Retrieval"| RAG["Retrieval Augmented Generation"]
    LlamaIndex -->|"Retrieval"| RAG
```

Sources:
- [python/deeplake/_torch.py:1-30](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/_torch.py)
- [python/deeplake/_tensorflow.py:1-44](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/_tensorflow.py)
- [README.md:90-92](https://github.com/activeloopai/deeplake/blob/main/README.md)

Key integrations include:
- PyTorch integration via `TorchDataset` class
- TensorFlow integration via `_from_dataset` function
- LangChain and LlamaIndex integrations for vector storage in LLM applications

## Serverless Architecture

Deep Lake uses a serverless architecture where storage and computation are separated.

```mermaid
graph TD
    Client["Client Application"] -->|"Opens dataset"| DeepLake["Deep Lake Client"]
    
    subgraph "Client-Side Operations"
        DeepLake -->|"Executes"| Computation["Computation & Logic"]
        Computation --> Indexing["Indexing"]
        Computation --> Querying["Querying"]
        Computation --> DataTransformation["Data Transformation"]
    end
    
    DeepLake -->|"Reads/Writes"| Storage["Storage Layer"]
    
    Storage -->|"Uses"| CloudStorage["Cloud Storage Providers"]
    CloudStorage --> S3["S3"]
    CloudStorage --> GCS["GCS"]
    CloudStorage --> Azure["Azure Blob"]
    CloudStorage --> LocalFS["Local Storage"]
    
    DeepLake -->|"Optional Use"| ActiveloopCloud["Activeloop Cloud (Hub)"]
    ActiveloopCloud -->|"Enhanced Features"| TeamCollab["Team Collaboration"]
    ActiveloopCloud -->|"Enhanced Features"| Visualization["Dataset Visualization"]
```

Sources:
- [README.md:34-41](https://github.com/activeloopai/deeplake/blob/main/README.md)

This serverless approach provides several benefits:
- No database server to manage or scale
- Computation runs on the client machine
- Data stays in the user's own cloud or local storage
- Reduced operational overhead
- Flexible deployment options

## Summary

Deep Lake's architecture combines specialized components to create a powerful system for AI data management:

| Component | Purpose | Key Classes/Features |
|-----------|---------|----------------------|
| Dataset API | Main interface for data interaction | `Dataset`, `Column`, `Metadata` |
| Storage Layer | Multi-cloud data persistence | `Reader`, `Writer`, `ResourceMeta` |
| Type System | Support for AI-specific data types | `Type`, `TypeKind`, various data types |
| TQL | SQL-like querying with ML extensions | Vector search, text search, filtering |
| Async Operations | Non-blocking operations | `Future`, `FutureVoid` |
| Version Control | Dataset versioning | `Branch`, `Tag`, history tracking |
| Framework Integrations | ML/AI tool connectivity | PyTorch, TensorFlow, LangChain, LlamaIndex |

This architecture enables Deep Lake to function as both a specialized database for AI and a data management system for ML workflows, with particular strengths in vector storage for LLM applications and efficient data handling for model training.

Sources:
- [python/deeplake/__init__.py:1-157](https://github.com/activeloopai/deeplake/blob/main/python/deeplake/__init__.py)
- [README.md:23-30](https://github.com/activeloopai/deeplake/blob/main/README.md)

---

