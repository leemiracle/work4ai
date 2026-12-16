# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Deep Lake is a specialized database designed for artificial intelligence applications. It provides a storage format optimized for deep learning and vector operations, making it suitable for two primary use cases: (1) storing and searching data including vectors for LLM applications, and (2) managing datasets during deep learning model training.

This overview introduces the core concepts, architecture, and capabilities of Deep Lake. For detailed information on specific components, please refer to their dedicated wiki pages.

## What is Deep Lake?

Deep Lake is a database for AI that combines the features of traditional databases with specialized capabilities for handling AI-specific data types and operations. It enables users to store, query, and manipulate diverse data types (including embeddings, images, text, audio, video, and more) while providing integrations with popular AI frameworks and tools.

```mermaid
graph TD
    subgraph "Deep Lake Core Functionality"
        V["Vector Storage & Search"] --- D["Dataset Management"]
        V --- Q["Query Capabilities"]
        D --- VC["Version Control"]
        D --- DL["Dataloader Integration"]
    end
    
    subgraph "Use Cases"
        LLM["LLM Applications"] --- VS["Vector Search"]
        DLT["Deep Learning Training"] --- DM["Data Management"]
    end
    
    subgraph "Storage Options"
        Cloud["Cloud Storage"] --- S3["AWS S3"]
        Cloud --- GCS["Google Cloud Storage"]
        Cloud --- Azure["Azure Blob Storage"]
        Local["Local Storage"]
        Memory["In-Memory Storage"]
    end
    
    V --> VS
    D --> DM
    Cloud --> D
    Local --> D
    Memory --> D
```

Sources: [README.md:23-30]()

## Key Features

Deep Lake offers several key features that distinguish it from traditional databases and make it particularly well-suited for AI applications:

| Feature | Description |
|---------|-------------|
| Multi-Cloud Support | Store data in AWS S3, Google Cloud Storage, Azure, local storage, or in-memory |
| Native Compression | Store media in native formats with lazy loading capabilities |
| Tensor Query Language (TQL) | Query and filter data based on tensor properties |
| Vector Search | Efficiently search and retrieve vectors for LLM applications |
| Version Control | Track changes to datasets with branches and tags |
| Visualization | View datasets through the Deep Lake App |
| Framework Integration | Built-in integration with PyTorch, TensorFlow, LangChain, and LlamaIndex |
| Serverless Architecture | Run computations client-side without dedicated infrastructure |

Sources: [README.md:32-58]()

## System Architecture

Deep Lake follows a serverless architecture where all computations run client-side. This design allows users to deploy applications quickly while maintaining control over where their data is stored.

```mermaid
flowchart TD
    Client["Client Application"] --> DeepLake["Deep Lake Core"]
    
    subgraph "Deep Lake Core"
        API["API Layer"] --> DataModel["Dataset & Tensor API"]
        DataModel --> TQL["Tensor Query Language"]
        DataModel --> Storage["Storage Layer"]
        DataModel --> VectorSearch["Vector Search"]
        DataModel --> VersionControl["Version Control"]
    end
    
    Storage --> |"read/write"| Backend["Storage Backend"]
    Backend --> S3["AWS S3"]
    Backend --> GCS["Google Cloud"]
    Backend --> Azure["Azure Blob"]
    Backend --> Local["Local Storage"]
    Backend --> Memory["In-Memory"]
    
    DeepLake --> |"integration"| Frameworks["ML Frameworks"]
    Frameworks --> PyTorch["PyTorch"]
    Frameworks --> TensorFlow["TensorFlow"]
    
    DeepLake --> |"integration"| LLMTools["LLM Tools"]
    LLMTools --> LangChain["LangChain"]
    LLMTools --> LlamaIndex["LlamaIndex"]
```

Sources: [README.md:25-30](), [README.md:89-91]()

## Data Model

Deep Lake structures data using a hierarchical model consisting of datasets and tensors (columns):

```mermaid
graph TD
    Dataset["Dataset"] --> Tensors["Tensors/Columns"]
    Dataset --> Metadata["Dataset Metadata"]
    Dataset --> VersionControl["Version Control"]
    VersionControl --> Branches["Branches"]
    VersionControl --> Tags["Tags"]
    
    Tensors --> |"supports"| DataTypes["Data Types"]
    DataTypes --> Images["Images"]
    DataTypes --> Embeddings["Vector Embeddings"]
    DataTypes --> Text["Text"]
    DataTypes --> Audio["Audio"]
    DataTypes --> Video["Video"]
    DataTypes --> Numeric["Numeric Types"]
    DataTypes --> BBoxes["Bounding Boxes"]
    DataTypes --> Polygons["Polygons"]
    DataTypes --> Masks["Segmentation Masks"]
    
    Tensors --> |"can have"| Indices["Indices"]
    Indices --> VectorIndices["Vector Indices"]
    Indices --> TextIndices["Text Indices"]
```

The dataset is the primary container, holding tensors (columns) that represent different data attributes. Each tensor supports a specific data type and can have associated indices for efficient retrieval.

Sources: [README.md:30](), [README.md:42-45]()

## Primary Use Cases

### Vector Store for LLM Applications

Deep Lake serves as a vector store for LLM applications, allowing users to store, index, and retrieve vector embeddings efficiently. This capability integrates seamlessly with popular LLM frameworks like LangChain and LlamaIndex.

```mermaid
sequenceDiagram
    participant User
    participant App as "LLM Application"
    participant LC as "LangChain/LlamaIndex"
    participant DL as "Deep Lake Vector Store"
    participant Storage as "Cloud Storage"
    
    User->>App: Query
    App->>LC: Process query
    LC->>DL: Search for relevant vectors
    DL->>Storage: Retrieve embeddings
    Storage-->>DL: Return data
    DL-->>LC: Return relevant vectors
    LC->>App: Generate response with context
    App->>User: Display response
```

Sources: [README.md:27](), [README.md:72-78](), [README.md:89-91]()

### Dataset Management for Deep Learning

Deep Lake provides capabilities for managing and streaming datasets during model training, with built-in integration with PyTorch and TensorFlow.

```mermaid
flowchart LR
    RawData["Raw Data"] --> |"import"| DL["Deep Lake Dataset"]
    DL --> |"version control"| Versions["Dataset Versions"]
    DL --> |"dataloader"| Training["Model Training"]
    Training --> |"PyTorch"| PyTorch["PyTorch Models"]
    Training --> |"TensorFlow"| TF["TensorFlow Models"]
    DL --> |"visualization"| Viz["Deep Lake App"]
```

Sources: [README.md:28-29](), [README.md:42-45](), [README.md:56-57](), [README.md:81-84]()

## Relation to Other Systems

For more detailed information on specific components of Deep Lake, please refer to the following wiki pages:

- For detailed architecture information, see [Architecture](#2)
- For information on the storage system, see [Storage System](#2.1)
- For details about the data model, see [Data Model](#3)
- For information on vector store capabilities, see [Vector Store Capabilities](#4)
- For details about the query language, see [Tensor Query Language (TQL)](#5)
- For information on ML framework integrations, see [Deep Learning Integrations](#6)

## Summary

Deep Lake provides a unified solution for AI data management, combining the capabilities of a vector database with dataset management features specifically designed for deep learning workflows. Its serverless architecture, multi-cloud support, and integrations with popular ML frameworks make it a versatile tool for building and training AI models.

Sources: [README.md:23-30]()

---

# Page: Architecture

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

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents Deep Lake's storage architecture, its multi-cloud and local storage support, and key features including compression mechanisms and lazy loading capabilities. The storage system is a foundational component that enables Deep Lake to function as a database for AI across various cloud providers and local environments.

For information about the overall architecture of Deep Lake, see [Architecture](#2). For details about the serverless aspects of the system, see [Serverless Architecture](#2.2).

## Storage Architecture Overview

The Deep Lake storage system follows a multi-layered architecture that abstracts storage operations from the underlying storage providers. This allows applications to interact with datasets consistently regardless of where the data is actually stored.

### Storage System Architecture

```mermaid
flowchart TD
    subgraph "Deep Lake API Layer"
        Dataset[("Dataset API")]
    end

    subgraph "Storage Layer"
        StorageConnector["Storage Connector"]
        ChunkEngine["Chunk Engine"]
        CompressionManager["Compression Manager"]
        CacheManager["Cache Manager"]
    end

    subgraph "Storage Backends"
        LocalStorage[("Local Storage")]
        Memory[("In-Memory")]
        S3[("AWS S3")]
        GCS[("Google Cloud Storage")]
        Azure[("Azure Blob Storage")]
        ActiveloopCloud[("Activeloop Cloud")]
    end

    Dataset --> StorageConnector
    StorageConnector --> ChunkEngine
    StorageConnector --> CompressionManager
    StorageConnector --> CacheManager
    ChunkEngine --> LocalStorage
    ChunkEngine --> Memory
    ChunkEngine --> S3
    ChunkEngine --> GCS
    ChunkEngine --> Azure
    ChunkEngine --> ActiveloopCloud
```

Sources: README.md:35-37, README.md:38-40

The storage system consists of several key components:

1. **Storage Connector**: Provides a unified interface for interacting with different storage backends
2. **Chunk Engine**: Manages the chunking, reading, and writing of data
3. **Compression Manager**: Handles compression and decompression of data
4. **Cache Manager**: Optimizes performance through caching frequently accessed data
5. **Storage Backends**: The actual storage providers where data is persisted

## Storage Backends

Deep Lake supports multiple storage backends, allowing users to store their datasets in their preferred environment.

### Supported Storage Providers

```mermaid
flowchart LR
    Client["Client Application"]
    
    subgraph "Storage Layer"
        StorageFactory["StorageFactory"]
    end
    
    subgraph "Storage Implementations"
        LocalStorageProvider["LocalProvider"]
        MemoryProvider["MemoryProvider"]
        S3Provider["S3Provider"]
        GCSProvider["GCSProvider"]
        AzureProvider["AzureProvider"]
        HubProvider["HubProvider"]
    end
    
    Client --> StorageFactory
    StorageFactory --> LocalStorageProvider
    StorageFactory --> MemoryProvider
    StorageFactory --> S3Provider
    StorageFactory --> GCSProvider
    StorageFactory --> AzureProvider
    StorageFactory --> HubProvider
    
    subgraph "Storage Locations"
        LocalStorageProvider --> LocalDisk[("Local Disk")]
        MemoryProvider --> RAM[("RAM")]
        S3Provider --> S3[("AWS S3")]
        GCSProvider --> GCS[("Google Cloud Storage")]
        AzureProvider --> Azure[("Azure Blob Storage")]
        HubProvider --> Hub[("Activeloop Cloud")]
    end
```

Sources: README.md:35-37

### Storage Backend Selection

Deep Lake uses a URL-based addressing scheme to determine which storage backend to use:

| URL Prefix | Storage Backend | Example |
|------------|-----------------|---------|
| No prefix or `/` | Local Storage | `my_dataset` or `/path/to/dataset` |
| `mem://` | In-Memory Storage | `mem://my_dataset` |
| `s3://` | AWS S3 | `s3://my-bucket/my_dataset` |
| `gcs://` | Google Cloud Storage | `gcs://my-bucket/my_dataset` |
| `az://` | Azure Blob Storage | `az://my-container/my_dataset` |
| `hub://` | Activeloop Cloud | `hub://username/my_dataset` |

Sources: README.md:35-37

## Key Features

### Multi-Cloud Support

Deep Lake's storage system provides a unified API across all supported cloud providers. This allows users to:

1. Store datasets on any supported provider
2. Read from one provider and write to another
3. Migrate datasets between storage locations
4. Access data with the same code regardless of storage location

Sources: README.md:35-37

### Native Compression

Deep Lake's storage system optimizes data storage by using appropriate compression methods based on data type:

```mermaid
flowchart TD
    subgraph "Deep Lake Data Types"
        Images["Images"]
        Audio["Audio"]
        Video["Video"]
        Text["Text"]
        Embeddings["Embeddings"]
        Tensors["Numeric Tensors"]
    end
    
    subgraph "Native Compression"
        Images --> JPEG["JPEG/PNG Compression"]
        Audio --> AudioCompression["MP3/WAV Formats"]
        Video --> VideoCompression["MP4/H.264 Formats"]
        Text --> TextCompression["Text Compression"]
        Embeddings --> VectorCompression["Vector Compression"]
        Tensors --> NumericCompression["Numeric Compression"]
    end
    
    subgraph "Storage System"
        ChunkedStorage["Chunked Storage"]
    end
    
    JPEG --> ChunkedStorage
    AudioCompression --> ChunkedStorage
    VideoCompression --> ChunkedStorage
    TextCompression --> ChunkedStorage
    VectorCompression --> ChunkedStorage
    NumericCompression --> ChunkedStorage
```

Sources: README.md:38-40

Key aspects of the compression system:

- Images are stored in their native formats (JPEG, PNG)
- Videos are stored in compressed formats like MP4
- Audio is stored in formats like MP3 or WAV
- Numeric data can use various compression algorithms depending on the data type
- The compression is transparent to the user - data is exposed as if it were uncompressed arrays

### Lazy Loading

Deep Lake's lazy loading mechanism defers data loading until explicitly needed:

```mermaid
sequenceDiagram
    participant App as Application
    participant DL as Deep Lake API
    participant SL as Storage Layer
    participant Backend as Storage Backend
    
    App->>DL: dataset = deeplake.load('path/to/dataset')
    DL->>SL: Initialize metadata only
    SL->>Backend: Load metadata
    Backend-->>SL: Return metadata
    SL-->>DL: Metadata loaded
    DL-->>App: Return dataset object (no tensor data loaded)
    
    Note over App,Backend: Tensors are loaded only when accessed
    
    App->>DL: tensor_data = dataset.tensors[0]
    DL->>SL: Request tensor data
    SL->>Backend: Load tensor chunks
    Backend-->>SL: Return tensor chunks
    SL-->>DL: Decode tensor data
    DL-->>App: Return tensor data
```

Sources: README.md:38-40

Benefits of lazy loading:

1. Reduces memory usage by loading only required data
2. Speeds up dataset initialization by deferring data loading
3. Enables working with datasets larger than available memory
4. Optimizes network transfer by loading only needed chunks

### Data Chunking

Data in Deep Lake is organized into chunks for efficient storage and retrieval:

```mermaid
flowchart TD
    Dataset["Dataset"]
    Tensor1["Tensor1"]
    Tensor2["Tensor2"]
    Tensor3["Tensor3"]
    
    Chunk11["Chunk 1-1"]
    Chunk12["Chunk 1-2"]
    Chunk13["Chunk 1-3"]
    
    Chunk21["Chunk 2-1"]
    Chunk22["Chunk 2-2"]
    
    Chunk31["Chunk 3-1"]
    Chunk32["Chunk 3-2"]
    Chunk33["Chunk 3-3"]
    
    Dataset --> Tensor1
    Dataset --> Tensor2
    Dataset --> Tensor3
    
    Tensor1 --> Chunk11
    Tensor1 --> Chunk12
    Tensor1 --> Chunk13
    
    Tensor2 --> Chunk21
    Tensor2 --> Chunk22
    
    Tensor3 --> Chunk31
    Tensor3 --> Chunk32
    Tensor3 --> Chunk33
```

Sources: README.md:38-40

Key aspects of the chunking system:

1. Each tensor (column) in a dataset is divided into chunks
2. Chunks size can be optimized for different workloads
3. Chunks are the unit of lazy loading - only required chunks are loaded
4. Chunks enable parallel reading and writing of data
5. Chunks allow efficient slicing and random access to data

## Data Storage Format

Deep Lake uses a specialized storage format optimized for deep learning applications. This format is designed to efficiently store, access, and manage various data types commonly used in AI applications.

```mermaid
flowchart TD
    subgraph "Dataset Storage Structure"
        MetadataFiles["Metadata Files"]
        TensorChunks["Tensor Chunks"]
        CommitLog["Commit Log"]
    end
    
    subgraph "Metadata Files"
        DatasetMeta["dataset_meta.json"]
        TensorMeta["tensor_meta.json"]
        SchemaMeta["schema.json"]
    end
    
    subgraph "Tensor Chunks"
        Chunk1["tensor_0_chunk_0.{format}"]
        Chunk2["tensor_0_chunk_1.{format}"]
        Chunk3["tensor_1_chunk_0.{format}"]
        Chunk4["tensor_1_chunk_1.{format}"]
    end
    
    subgraph "Commit Log Files"
        Commit1["commit_0.json"]
        Commit2["commit_1.json"]
    end
    
    MetadataFiles --> DatasetMeta
    MetadataFiles --> TensorMeta
    MetadataFiles --> SchemaMeta
    
    TensorChunks --> Chunk1
    TensorChunks --> Chunk2
    TensorChunks --> Chunk3
    TensorChunks --> Chunk4
    
    CommitLog --> Commit1
    CommitLog --> Commit2
```

Sources: README.md:25-30, README.md:38-40

Key elements of the storage format:

1. **Metadata Files**: Store information about the dataset structure, tensor properties, and schema
2. **Tensor Chunks**: The actual data, stored in chunks with appropriate compression
3. **Commit Log**: Enables version control by tracking changes to the dataset

### Data Type Optimizations

Deep Lake optimizes storage for different data types:

| Data Type | Storage Optimization |
|-----------|---------------------|
| Images | Stored in native formats (JPEG, PNG) |
| Videos | Stored as compressed video files (MP4) |
| Audio | Stored in audio formats (MP3, WAV) |
| Text | Stored with text compression |
| Embeddings | Stored with numeric compression |
| Numeric Tensors | Stored with appropriate numeric compression |

Sources: README.md:38-40

## Integration with Deep Lake Components

The storage system integrates with other Deep Lake components to provide a complete solution for AI data management.

```mermaid
flowchart TD
    DatasetAPI["Dataset API"]
    TQL["Tensor Query Language"]
    StorageSystem["Storage System"]
    VectorIndex["Vector/Text Indices"]
    VersionControl["Version Control"]
    
    DatasetAPI <--> TQL
    DatasetAPI <--> StorageSystem
    DatasetAPI <--> VectorIndex
    DatasetAPI <--> VersionControl
    
    StorageSystem <--> TQL
    StorageSystem <--> VectorIndex
    StorageSystem <--> VersionControl
```

Sources: README.md:38-40, README.md:25-30

Key integrations:

1. **Dataset API**: The storage system provides the underlying storage for datasets
2. **Tensor Query Language (TQL)**: Queries are executed against data managed by the storage system
3. **Vector/Text Indices**: Indices are stored and managed by the storage system
4. **Version Control**: The storage system enables dataset versioning through its commit log

## Conclusion

Deep Lake's storage system provides a flexible, efficient foundation for AI data management. Through its multi-cloud support, native compression, lazy loading, and data chunking features, it enables working with large AI datasets across various environments. The system's design allows seamless integration with other Deep Lake components, providing a complete solution for AI data management workflows.

---

# Page: Serverless Architecture

# Serverless Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains Deep Lake's serverless architecture, describing how it differs from traditional vector databases by operating without requiring dedicated servers. We'll cover the architectural components that enable serverless operation, the client-side computation model, multi-cloud storage integration, and the benefits this approach provides to users building AI applications.

For information about the underlying storage system that supports this architecture, see [Storage System](#2.1).

## What is Serverless in Deep Lake?

Deep Lake implements a serverless architecture where all computation and data processing occur client-side rather than on dedicated database servers. Unlike traditional vector databases that require server deployment and management, Deep Lake operates directly from the client application using the resources of the machine running the client code.

```mermaid
flowchart TD
    Client["Client Application"]
    ClientLib["Deep Lake Client Library"]
    Storage["Cloud/Local Storage"]
    
    Client --> ClientLib
    subgraph "Client-Side Environment"
        ClientLib --> |"Performs All Operations"| ClientProcessing["Data Processing\nVector Search\nQuery Execution"]
    end
    ClientProcessing --> |"Read/Write Data"| Storage
```

**Traditional vs. Deep Lake Serverless Architecture**

Sources: README.md:91-92, README.md:105-106, README.md:112-113, README.md:119-120

## Client-Side Operation Model

In Deep Lake's serverless model, all database operations including indexing, querying, and vector search run within the client's environment. The client library handles all computational tasks while storage remains separate in the cloud or local filesystem.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant DeepLake as "Deep Lake Client Library"
    participant Storage as "Cloud Storage (S3/GCS/Azure)"
    
    User->>DeepLake: Create dataset
    DeepLake->>Storage: Initialize dataset structure
    Storage-->>DeepLake: Confirm creation
    
    User->>DeepLake: Insert data/vectors
    DeepLake->>DeepLake: Serialize/compress data
    DeepLake->>Storage: Store data chunks
    
    User->>DeepLake: Execute vector search
    DeepLake->>Storage: Retrieve required chunks
    Storage-->>DeepLake: Return chunks
    DeepLake->>DeepLake: Compute vector similarities
    DeepLake-->>User: Return search results
```

**Deep Lake Operation Sequence**

Sources: README.md:91-92, README.md:105-106, README.md:112-113, README.md:119-120

## Key Components of the Serverless Architecture

Deep Lake's serverless architecture is built around several key components that work together to provide a complete vector database experience without requiring server deployment.

```mermaid
flowchart TD
    subgraph "Deep Lake Client Library"
        DatasetAPI["Dataset API"]
        TQL["Tensor Query Language"]
        Storage["Storage Layer"]
        VectorSearch["Vector & Text Search"]
        Indexing["Indexing System"]
        AsyncOps["Async Operations"]
    end
    
    DatasetAPI --> TQL
    DatasetAPI --> Storage
    DatasetAPI --> VectorSearch
    VectorSearch --> Indexing
    DatasetAPI --> AsyncOps
    
    Storage --> |"Reads/Writes"| CloudStorage["Multi-Cloud Storage"]
    
    CloudStorage --> S3["AWS S3"]
    CloudStorage --> GCS["Google Cloud Storage"]
    CloudStorage --> Azure["Azure Blob Storage"]
    CloudStorage --> Local["Local File System"]
    CloudStorage --> Memory["In-Memory Storage"]
```

**Deep Lake Client Library Components**

Sources: README.md:34-37, README.md:38-41

### Dataset API

The Dataset API serves as the primary interface for users to interact with Deep Lake. This API handles dataset creation, data insertion, querying, and management, all of which occurs within the client environment.

### Storage Layer

The Storage Layer is responsible for abstracting the underlying storage backend (S3, GCS, Azure, local, etc.) and providing a unified interface for the Dataset API. It handles efficient data chunking, compression, and lazy loading to minimize network and memory usage.

### Vector and Text Search

This component implements the algorithms for vector similarity search and text retrieval, performing these computations within the client environment rather than on a dedicated server.

### Indexing System

The Indexing System creates and manages indices for efficient vector and text searches. All index structures are stored in the same cloud storage alongside the data.

### Tensor Query Language (TQL)

TQL provides a query interface for filtering and manipulating data, enabling complex operations to be performed directly in the client environment.

Sources: README.md:34-37, README.md:38-41

## Multi-Cloud Storage Integration

A core aspect of Deep Lake's serverless architecture is its ability to work with multiple cloud storage providers. This allows users to store their data in their preferred cloud environment while still benefiting from Deep Lake's serverless operations.

```mermaid
flowchart TD
    subgraph "Client Side"
        DeepLake["Deep Lake Client Library"]
    end
    
    DeepLake -->|"Read/Write"| S3["AWS S3"]
    DeepLake -->|"Read/Write"| GCS["Google Cloud Storage"]
    DeepLake -->|"Read/Write"| Azure["Azure Blob Storage"]
    DeepLake -->|"Read/Write"| Local["Local Storage"]
    DeepLake -->|"Read/Write"| Memory["In-Memory"]
    DeepLake -->|"Read/Write"| ACCloud["Activeloop Cloud"]
    
    subgraph "Storage Layer Implementation"
        StorageConnector["Storage Connector"]
        ChunkManager["Chunk Manager"]
        Serialization["Serialization/Deserialization"]
        LazyLoading["Lazy Loading"]
    end
    
    DeepLake --> StorageConnector
    StorageConnector --> ChunkManager
    ChunkManager --> Serialization
    Serialization --> LazyLoading
```

**Deep Lake Storage Integration**

Sources: README.md:34-37, README.md:38-41

## Benefits of Serverless Architecture

### Simplified Deployment

Since Deep Lake doesn't require dedicated database servers, deployment is simplified to installing a Python package:

```
pip install deeplake
```

This eliminates the need for server provisioning, configuration, and maintenance.

### Control Over Data Storage

Users maintain full control over where their data is stored, with options including:
- AWS S3
- Google Cloud Storage
- Azure Blob Storage
- Local filesystem
- In-memory storage
- Activeloop Cloud

This allows organizations to comply with data governance requirements by keeping data within their own cloud accounts.

### Lightweight Production Applications

The serverless architecture enables lightweight production applications that can be deployed quickly without the overhead of managing database infrastructure.

### Scalability Through Cloud Storage

By leveraging cloud storage services, Deep Lake inherits their scalability characteristics, allowing datasets to grow to virtually unlimited sizes.

Sources: README.md:91-92, README.md:105-106, README.md:112-113, README.md:119-120

## Comparison with Traditional Vector Databases

The following table compares Deep Lake's serverless architecture with traditional vector database approaches:

| Feature | Deep Lake (Serverless) | Traditional Vector Databases |
|---------|------------------------|------------------------------|
| Deployment | Client library only | Server deployment required (self-hosted or managed) |
| Infrastructure Management | None required | Server provisioning, scaling, and maintenance |
| Computation Location | Client-side | Server-side |
| Data Storage | User-controlled (multi-cloud) | Often tied to the database service |
| Scaling | Leverages cloud storage scaling | Requires database server scaling |
| Getting Started | `pip install deeplake` | Server setup, configuration, and connection |

Sources: README.md:102-106, README.md:109-113, README.md:116-120

## Integration with LLM and ML Frameworks

Deep Lake's serverless architecture integrates smoothly with popular LLM tools and ML frameworks:

```mermaid
flowchart LR
    subgraph "Client Environment"
        App["Application Code"]
        DeepLake["Deep Lake Client Library"]
        
        subgraph "LLM Integrations"
            LangChain["LangChain"]
            LlamaIndex["LlamaIndex"]
        end
        
        subgraph "ML Integrations"
            PyTorch["PyTorch Dataloader"]
            TensorFlow["TensorFlow Dataloader"]
            WandB["Weights & Biases"]
        end
    end
    
    CloudStorage["Cloud Storage\n(S3/GCS/Azure/etc)"]
    
    App --> LangChain & LlamaIndex & PyTorch & TensorFlow
    LangChain & LlamaIndex & PyTorch & TensorFlow --> DeepLake
    DeepLake <--> CloudStorage
```

**Deep Lake Integration with ML Frameworks**

Sources: README.md:86-92, README.md:43-45, README.md:46-49

## Limitations and Considerations

While Deep Lake's serverless architecture offers many benefits, there are some considerations to keep in mind:

1. **Client Resources**: Since computations run on the client side, sufficient CPU, memory, and network bandwidth are required, especially for large datasets or compute-intensive operations.

2. **Network Latency**: Performance is influenced by the network latency between the client and the storage backend. Operations may be slower if there's high latency.

3. **Concurrent Access**: Multiple clients accessing the same dataset may need to implement their own coordination mechanisms for certain operations.

4. **Initial Loading Time**: The first access to data may take longer as the client needs to download the necessary chunks from cloud storage.

5. **Search Scale**: For extremely large vector collections (billions of vectors), dedicated vector databases with server-side computation may provide better performance.

Sources: README.md:102-106, README.md:109-113, README.md:116-120

## Use Cases and Best Practices

The serverless architecture is particularly well-suited for:

1. **RAG Applications**: Retrieval-Augmented Generation with LLMs, using Deep Lake as a vector store through LangChain or LlamaIndex.

2. **ML Training Pipelines**: Managing and streaming training data to deep learning models via PyTorch or TensorFlow dataloaders.

3. **Multi-Modal Data Management**: Storing and searching across different data types (text, images, audio, embeddings) in one place.

4. **Edge Deployments**: Running vector search capabilities on edge devices without requiring a separate database server.

Best practices for optimal performance:

- Use appropriate chunk sizes for your data access patterns
- Leverage async operations for I/O-bound tasks
- Consider data locality (client close to storage) for performance-critical applications
- Utilize indexing for frequent search operations on large datasets

Sources: README.md:25-30, README.md:73-78, README.md:80-85

## Conclusion

Deep Lake's serverless architecture represents a significant departure from traditional vector database approaches. By moving computation to the client side and leveraging cloud storage for data persistence, Deep Lake eliminates the need for dedicated database servers while providing flexible, scalable storage options that can be deployed across various environments. This architecture is particularly well-suited for AI applications that need to manage and search vectors and other data types without the overhead of managing database infrastructure.

---

# Page: Data Model

# Data Model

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



This document explains the fundamental data abstractions in Deep Lake, including how data is structured, organized, and accessed in the system. For specific details about the implementation of Datasets and Columns, see [Datasets and Columns](#3.1). For information about specific data types, see [Supported Data Types](#3.2). For details on version control capabilities, see [Version Control System](#3.3).

## Core Abstractions

The Deep Lake data model is built around several key abstractions that enable efficient storage, retrieval, and processing of AI data:

1. **Dataset** - The primary container for data
2. **Columns** (also called Tensors) - The structures within datasets that hold data
3. **Data Types** - The various specialized types supported (images, embeddings, text, etc.)
4. **Metadata** - Information about datasets and columns
5. **Version Control** - Branches and tags for dataset versioning

These abstractions work together to provide a flexible system that can handle various AI data workloads while maintaining compatibility with popular deep learning frameworks.

Sources: [python/deeplake/__init__.pyi:35-75](), [README.md:25-31]()

## Data Model Architecture

Below is a diagram showing the hierarchical relationships between the core components of the Deep Lake data model:

```mermaid
graph TD
    DS["Dataset"] --> COL["Columns (Tensors)"]
    DS --> META["Metadata"]
    DS --> VCS["Version Control"]
    
    META --> DSM["Dataset Metadata"]
    META --> CM["Column Metadata"]
    
    VCS --> BR["Branches"]
    VCS --> TG["Tags"]
    
    COL --> DT["Data Types"]
    COL --> IDX["Indices"]
    
    subgraph "Data Types"
        DT --> IMG["Image"]
        DT --> EMB["Embedding"]
        DT --> TXT["Text"]
        DT --> AUD["Audio"]
        DT --> VID["Video"]
        DT --> NUM["Numeric"]
        DT --> BB["BoundingBox"]
        DT --> PLY["Polygon"]
        DT --> SM["SegmentMask"]
        DT --> SEQ["Sequence"]
        DT --> MED["Medical"]
    end
    
    subgraph "Indices"
        IDX --> TXTIDX["Text Indices"]
        TXTIDX --> BM["BM25"]
        TXTIDX --> INV["Inverted Index"]
        
        IDX --> EMBIDX["Embedding Indices"]
        EMBIDX --> CLUST["Clustered"]
        EMBIDX --> CLUSQ["ClusteredQuantized"]
    end
```

Sources: [python/deeplake/types.pyi:232-316](), [python/deeplake/types.pyi:54-97](), [python/deeplake/types.pyi:155-162](), [python/deeplake/types.pyi:163-207]()

## Dataset

The Dataset is the primary container for data in Deep Lake. It organizes data in a columnar format, similar to a table in a database, but specialized for AI and ML workloads. Datasets can be stored locally, in memory, or in cloud storage services like AWS S3, Google Cloud Storage, or Azure Blob Storage.

Key features of Datasets include:

- **Multi-modal data support**: Store different types of data (images, text, embeddings) in a single dataset
- **Version control**: Track changes with branches and tags
- **Metadata management**: Store information about the dataset and its columns
- **Query capabilities**: Filter and retrieve data using Tensor Query Language (TQL)

Sources: [python/deeplake/__init__.pyi:35-47](), [README.md:34-41]()

## Columns (Tensors)

Columns (also referred to as Tensors) are the structures within a dataset that hold specific types of data. Each column has a name, a data type, and optional metadata. Columns can be accessed and manipulated using a NumPy-like indexing syntax.

```mermaid
graph LR
    DS["Dataset"] --> COL1["Column 1"]
    DS --> COL2["Column 2"]
    DS --> COL3["Column 3"]
    
    COL1 --> DT1["Data Type"]
    COL1 --> MT1["Metadata"]
    COL1 --> IDX1["Optional Index"]
    
    COL2 --> DT2["Data Type"]
    COL2 --> MT2["Metadata"]
    
    COL3 --> DT3["Data Type"]
    COL3 --> MT3["Metadata"]
    COL3 --> IDX3["Optional Index"]
```

The column structure enables:

- **Lazy loading**: Data is only loaded when needed
- **Efficient filtering**: Only relevant columns are processed during queries
- **Parallelized operations**: Operations can be performed on columns independently

Sources: [python/deeplake/__init__.pyi:1100-1254](), [python/deeplake/__init__.pyi:38-45]()

## Data Types

Deep Lake supports a rich variety of data types specialized for AI and ML workloads. The type system is hierarchical, with `Type` as the base class for all complex data types.

Key data types include:

| Category | Types | Description |
|----------|-------|-------------|
| Basic | Int8, Int16, Int32, Int64, UInt8, UInt16, UInt32, UInt64, Float16, Float32, Float64, Bool | Numeric and boolean data types |
| Text | Text | Text data with optional indexing (BM25, Inverted) |
| Embedding | Embedding | Vector embeddings for ML models with optional indexing |
| Media | Image, Audio, Video | Media files with native compression support |
| Computer Vision | BoundingBox, SegmentMask, Polygon, Point | Types for computer vision tasks |
| Structured | Dict, Struct | Key-value pairs and structured data |
| Sequential | Sequence | Ordered lists of other data types |
| Medical | Medical | Medical imaging data (DICOM, NIfTI) |

Each data type can have specific attributes, such as compression settings for images or indexing for embeddings and text.

Sources: [python/deeplake/types.pyi:1-50](), [python/deeplake/types.pyi:232-316]()

## Metadata

Metadata in Deep Lake provides a flexible way to store additional information about datasets and columns. Metadata can be accessed and modified through the `metadata` property of datasets and columns.

```mermaid
graph TD
    DS["Dataset"] --> DSM["Dataset Metadata"]
    DS --> COL1["Column 1"]
    DS --> COL2["Column 2"]
    
    COL1 --> CM1["Column 1 Metadata"]
    COL2 --> CM2["Column 2 Metadata"]
    
    subgraph "Dataset Metadata Examples"
        DSM --> DM1["model_name: 'resnet50'"]
        DSM --> DM2["hyperparameters: {learning_rate: 0.001, batch_size: 32}"]
        DSM --> DM3["version: '1.0.2'"]
    end
    
    subgraph "Column Metadata Examples"
        CM1 --> CM1E1["mean: [0.485, 0.456, 0.406]"]
        CM1 --> CM1E2["std: [0.229, 0.224, 0.225]"]
        CM2 --> CM2E1["class_names: ['car', 'truck', 'bus']"]
    end
```

Metadata is useful for:

- **Storing preprocessing statistics**: Mean, standard deviation, etc.
- **Tracking model information**: Model parameters, hyperparameters
- **Defining data splits**: Train/validation/test splits
- **Custom annotations**: Any JSON-serializable information

Sources: [python/deeplake/__init__.pyi:390-540]()

## Version Control

Deep Lake includes a built-in version control system that allows tracking changes to datasets over time. This system is similar to Git but specialized for data.

Key components include:

- **Branches**: Alternative versions of a dataset that can evolve independently
- **Tags**: Named references to specific dataset versions
- **Commits**: Saving point-in-time snapshots of datasets

The version control system enables:

- **Experiment tracking**: Compare different versions of datasets
- **Collaboration**: Multiple users can work on different branches
- **Reproducibility**: Ensure models are trained on specific dataset versions

Sources: [python/deeplake/__init__.pyi:752-904](), [python/deeplake/__init__.pyi:905-1047]()

## Schema Management

Datasets in Deep Lake have a schema that defines the structure of the columns and their data types. The schema can be examined through the `schema` property of a dataset.

```mermaid
graph TD
    SCH["Schema"] --> COL1D["Column 1 Definition"]
    SCH --> COL2D["Column 2 Definition"]
    SCH --> COL3D["Column 3 Definition"]
    
    COL1D --> COL1N["Name"]
    COL1D --> COL1T["Data Type"]
    
    COL2D --> COL2N["Name"]
    COL2D --> COL2T["Data Type"]
    
    COL3D --> COL3N["Name"]
    COL3D --> COL3T["Data Type"]
```

Deep Lake also provides schema templates for common use cases, such as text embeddings for RAG applications and COCO-formatted image datasets.

Sources: [python/deeplake/schemas.pyi:1-132](), [python/deeplake/__init__.pyi:1048-1098]()

## Asynchronous Operations

The Deep Lake data model supports asynchronous operations for improved performance, especially when working with large datasets or in distributed environments.

Asynchronous operations are represented by two main classes:

- **Future**: Represents a future result of an asynchronous operation
- **FutureVoid**: Represents an asynchronous operation that doesn't return a value

These enable non-blocking data loading and processing, which is particularly important for AI applications.

Sources: [python/deeplake/__init__.pyi:147-388]()

## Integration with Deep Learning Frameworks

The Deep Lake data model is designed to integrate seamlessly with popular deep learning frameworks:

```mermaid
graph TD
    DS["Deep Lake Dataset"] --> TQL["Tensor Query Language"]
    DS --> PTDL["PyTorch DataLoader"]
    DS --> TFDL["TensorFlow DataLoader"]
    
    TQL --> FLT["Filtered Dataset"]
    FLT --> PTDL
    FLT --> TFDL
    
    PTDL --> TR["Model Training"]
    TFDL --> TR
```

The integration with deep learning frameworks allows:

- **Efficient data loading**: Stream data directly from storage to models
- **Preprocessing**: Apply transformations during data loading
- **Filtering**: Use TQL to select specific subsets of data

Sources: [python/deeplake/_torch.py:1-30](), [python/deeplake/_tensorflow.py:1-45]()

---

# Page: Datasets and Columns

# Datasets and Columns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document describes the primary data abstractions in Deep Lake: Datasets and Columns. These are the core components for organizing, storing, and accessing data in the Deep Lake database system.

## Overview

Deep Lake's data model centers around two main abstractions:

1. **Datasets** - Collections of data organized in columns (also called tensors)
2. **Columns** - Individual data containers within a dataset, each with a specific data type

These abstractions enable efficient storage and retrieval of AI/ML data types across various storage backends, while providing integration with popular ML frameworks.

For information about the data types supported by Deep Lake, see [Supported Data Types](#3.2).

```mermaid
graph TD
    subgraph "Data Model Hierarchy"
        Dataset["Dataset"]
        Dataset -->|contains| Columns["Columns/Tensors"]
        Dataset -->|has| DatasetMetadata["Dataset Metadata"]
        Dataset -->|supports| VersionControl["Version Control"]
        VersionControl -->|has| Branches["Branches"]
        VersionControl -->|has| Tags["Tags"]
        
        Columns -->|have| DataTypes["Data Types"]
        Columns -->|have| ColumnMetadata["Column Metadata"]
        Columns -->|can have| Indices["Indices"]
        
        Indices -->|types| TextIndex["Text Indices (BM25, Inverted)"]
        Indices -->|types| VectorIndex["Vector Indices (Clustered)"]
    end
```

Sources: [python/deeplake/__init__.pyi:35-144](). [python/deeplake/types.pyi:232-378]()

## Dataset

The `Dataset` class is the primary interface for working with data in Deep Lake. It serves as a container for columns and provides methods for data management.

### Creating Datasets

```python
# Create a new dataset
ds = deeplake.create("s3://mybucket/mydataset")

# Open an existing dataset
ds = deeplake.open("s3://mybucket/mydataset")

# Create or open asynchronously for better performance
future = deeplake.create_async("s3://mybucket/mydataset")
ds = future.result()
```

Sources: [python/deeplake/__init__.pyi:122-137]()

### Dataset Properties

Key properties of the `Dataset` class include:

| Property | Description |
|----------|-------------|
| `schema` | Access to the dataset schema, defining columns and their types |
| `metadata` | Key-value store for dataset information |
| `branches` | Access to dataset branches (version control) |
| `tags` | Access to dataset tags (version control) |

### Adding Columns to a Dataset

Columns are added using the `add_column` method:

```python
# Add a numeric column
ds.add_column("ids", deeplake.types.Int32())

# Add an image column with compression
ds.add_column("images", deeplake.types.Image(sample_compression="jpg"))

# Add an embedding column with vector search index
ds.add_column("embeddings", deeplake.types.Embedding(768, 
                                  index_type=deeplake.types.Clustered))
```

Sources: [python/deeplake/types.pyi:380-1114]()

### Adding Data

Data is added to a dataset using the `append` method:

```python
# Add a single sample with values for each column
ds.append({
    "ids": 1, 
    "images": image_data, 
    "embeddings": embedding_vector
})

# Add multiple samples at once
ds.append([
    {"ids": 2, "images": image_data_1, "embeddings": embedding_vector_1},
    {"ids": 3, "images": image_data_2, "embeddings": embedding_vector_2}
])
```

### Accessing Columns

Columns can be accessed using dictionary-style indexing:

```python
# Get a column by name
images_column = ds["images"]
embeddings_column = ds["embeddings"]
```

## Column

The `Column` class provides access to data within a specific column of a dataset. It supports direct data access, batch operations, and asynchronous processing.

```mermaid
classDiagram
    class Column {
        +name: str
        +metadata: Metadata
        +indexes: list[IndexType]
        +__getitem__(index) Any
        +__setitem__(index, value) None
        +get_async(index) Future
        +set_async(index, value) FutureVoid
        +__len__() int
    }
    Column --> "1" Metadata: has
    Column --> "0..*" IndexType: can have
```

Sources: [python/deeplake/__init__.pyi:1319-1370](), [python/deeplake/__init__.pyi:1100-1317]()

### Column Properties

Key properties of the `Column` class include:

| Property | Description |
|----------|-------------|
| `name` | The name of the column |
| `metadata` | Key-value store for column-specific information |
| `indexes` | List of indexes on the column for faster queries |

Sources: [python/deeplake/__init__.pyi:1256-1316]()

### Accessing Column Data

Data can be accessed from a column using various indexing patterns:

```python
# Get a single item
first_image = ds["images"][0]

# Get a range of items (slicing)
batch_images = ds["images"][0:10]

# Get items at specific indices
selected_images = ds["images"][[1, 5, 10]]
```

Sources: [python/deeplake/__init__.pyi:1156-1192]()

### Modifying Column Data

Data can be modified using similar indexing patterns:

```python
# Set a single item
ds["images"][0] = new_image

# Set a range of items
ds["images"][0:10] = new_images

# Set items at specific indices
ds["images"][[1, 5, 10]] = [new_image_1, new_image_5, new_image_10]
```

### Asynchronous Operations

For improved performance, columns support asynchronous operations:

```python
# Asynchronously get data (non-blocking)
future = ds["images"].get_async(slice(0, 10))
# Do other work while data is being fetched
images = future.result()  # This blocks until data is ready

# Asynchronously set data
future = ds["images"].set_async(slice(0, 10), new_images)
future.wait()  # Wait for operation to complete
```

Sources: [python/deeplake/__init__.pyi:1194-1230](), [python/deeplake/__init__.pyi:147-275]()

## Metadata

Both datasets and columns have associated metadata, which is a key-value store for arbitrary information. This is useful for storing preprocessing parameters, statistics, or other dataset attributes.

```python
# Set dataset metadata
ds.metadata["description"] = "Image classification dataset"
ds.metadata["version"] = "1.0"

# Set column metadata
ds["images"].metadata["mean"] = [0.485, 0.456, 0.406]
ds["images"].metadata["std"] = [0.229, 0.224, 0.225]

# Access metadata
description = ds.metadata["description"]
mean = ds["images"].metadata["mean"]

# List all metadata keys
for key in ds.metadata.keys():
    print(f"{key}: {ds.metadata[key]}")
```

Metadata changes are persisted immediately without requiring a `commit()`.

Sources: [python/deeplake/__init__.pyi:390-542]()

## Example: Creating and Using a Dataset

Here's a complete example demonstrating key Dataset and Column operations:

```python
import deeplake
import numpy as np

# Create a dataset
ds = deeplake.create("mem://mydataset")

# Add columns with different data types
ds.add_column("ids", deeplake.types.Int32())
ds.add_column("images", deeplake.types.Image(sample_compression="jpg"))
ds.add_column("labels", deeplake.types.Text())
ds.add_column("embeddings", deeplake.types.Embedding(512))

# Add metadata
ds.metadata["classes"] = ["cat", "dog", "bird"]
ds["images"].metadata["mean"] = [0.485, 0.456, 0.406]
ds["images"].metadata["std"] = [0.229, 0.224, 0.225]

# Add data
ds.append({
    "ids": 1,
    "images": np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8),
    "labels": "cat",
    "embeddings": np.random.randn(512).astype(np.float32)
})

# Add more data
for i in range(2, 10):
    ds.append({
        "ids": i,
        "images": np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8),
        "labels": np.random.choice(["cat", "dog", "bird"]),
        "embeddings": np.random.randn(512).astype(np.float32)
    })

# Commit changes
ds.commit()

# Get individual samples
first_image = ds["images"][0]
first_label = ds["labels"][0]

# Get a batch
images_batch = ds["images"][0:5]
labels_batch = ds["labels"][0:5]

# Asynchronous batch access
images_future = ds["images"].get_async(slice(0, 5))
embeddings_future = ds["embeddings"].get_async(slice(0, 5))

# Get results when needed
images = images_future.result()
embeddings = embeddings_future.result()

# Use with machine learning frameworks
pytorch_dataset = ds.pytorch()
tensorflow_dataset = ds.tensorflow()
```

Sources: [python/deeplake/__init__.pyi:166-174](), [python/deeplake/_torch.py:11-29](), [python/deeplake/_tensorflow.py:14-44]()

## Relationship to Other Deep Lake Components

The Dataset and Column classes are the foundation for other Deep Lake features:

```mermaid
graph TD
    subgraph "Deep Lake Components"
        Dataset["Dataset"]
        Column["Column"]
        TQL["Tensor Query Language"]
        Storage["Storage Layer"]
        Versioning["Version Control"]
        MLIntegrations["ML Framework Integrations"]
        
        Dataset -->|contains| Column
        Dataset -->|queried by| TQL
        Dataset -->|stored in| Storage
        Dataset -->|versioned with| Versioning
        Dataset -->|used with| MLIntegrations
        Column -->|indexed for| TQL
        Column -->|stored in| Storage
    end
```

For information about related components:
- For querying datasets, see [Tensor Query Language (TQL)](#5)
- For data versioning, see [Version Control System](#3.3)
- For integration with ML frameworks, see [PyTorch and TensorFlow Dataloaders](#6.1)

Sources: [python/deeplake/__init__.pyi:35-144](), [python/deeplake/tql.pyi:1-37]()

---

# Page: Supported Data Types

# Supported Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



Deep Lake offers a comprehensive type system designed specifically for AI and machine learning workflows. This document describes all available data types, their purposes, organization, and usage in Deep Lake datasets. For information about creating datasets and columns, see [Datasets and Columns](#3.1).

## Type System Overview

Deep Lake's type system is designed to efficiently store, retrieve, and process both common and ML-specific data types. The type system provides specialized data structures for various ML tasks including computer vision, natural language processing, vector similarity search, and more.

```mermaid
graph TD
    DataType["DataType (base)"] --> Type["Type (complex types)"]
    
    subgraph "TypeKind (Categories)"
        Generic["Generic"]
        Text["Text"]
        Dict["Dict/Struct"]
        Embedding["Embedding"]
        Image["Image"]
        Sequence["Sequence"]
        BoundingBox["BoundingBox"]
        SegmentMask["SegmentMask"]
        Polygon["Polygon"]
        Point["Point"]
        ClassLabel["ClassLabel"]
        Medical["Medical"]
        Link["Link"]
    end
    
    Type --> |"classified by"| TypeKind
    
    subgraph "Primitive Types"
        Int8["Int8"] 
        Int16["Int16"]
        Int32["Int32"] 
        Int64["Int64"]
        UInt8["UInt8"] 
        UInt16["UInt16"]
        UInt32["UInt32"] 
        UInt64["UInt64"]
        Float16["Float16"] 
        Float32["Float32"]
        Float64["Float64"] 
        Bool["Bool"]
        Bytes["Bytes"]
    end
    
    DataType --> Primitive["Primitive Types"]
```

Sources: [python/deeplake/types.pyi:224-260](). [python/deeplake/types.pyi:317-352]()

## Primitive Data Types

Deep Lake supports the following primitive data types for basic numeric and binary data storage:

| Type | Description | Example Usage |
|------|-------------|---------------|
| `Int8` | 8-bit signed integer | Small counters, flags |
| `Int16` | 16-bit signed integer | Medium-range integers |
| `Int32` | 32-bit signed integer | General purpose integers |
| `Int64` | 64-bit signed integer | Large integers, timestamps |
| `UInt8` | 8-bit unsigned integer | Pixel values (0-255) |
| `UInt16` | 16-bit unsigned integer | Image depth data |
| `UInt32` | 32-bit unsigned integer | Large unsigned values |
| `UInt64` | 64-bit unsigned integer | IDs, very large counters |
| `Float16` | 16-bit floating point | Memory-optimized ML features |
| `Float32` | 32-bit floating point | Neural network features |
| `Float64` | 64-bit floating point | High-precision calculations |
| `Bool` | Boolean (true/false) | Binary flags, masks |
| `Bytes` | Raw binary data | Arbitrary binary data |

```python
# Creating columns with primitive types
ds.add_column("int_values", deeplake.types.Int32())
ds.add_column("float_values", deeplake.types.Float32())
ds.add_column("boolean_flags", deeplake.types.Bool())
ds.add_column("binary_data", deeplake.types.Bytes())
```

Sources: [python/deeplake/types.pyi:423-443](), [python/deeplake/types.pyi:446-470](), [python/deeplake/types.pyi:647-792]()

## Text and String Types

Deep Lake provides specialized text data types with optional indexing capabilities for efficient text search:

### Text Type

The `Text` type supports arbitrary length text data with optional indexing for fast retrieval:

```python
# Basic text column
ds.add_column("description", deeplake.types.Text())

# Text with BM25 index for semantic search
ds.add_column("document", deeplake.types.Text(index_type=deeplake.types.BM25))

# Text with inverted index for keyword search
ds.add_column("tags", deeplake.types.Text(index_type=deeplake.types.Inverted))
```

### Text Index Types

| Index Type | Description | Use Case |
|------------|-------------|----------|
| `BM25` | Text ranking algorithm for retrieval | Semantic document search |
| `Inverted` | Maps words to document occurrences | Keyword/term search |

Sources: [python/deeplake/types.pyi:473-505](), [python/deeplake/types.pyi:163-207](), [python/deeplake/types.pyi:535-550]()

## Container Types

These types allow storing complex structured data:

### Array

Multi-dimensional array of specified shape and data type:

```python
# 3D array of int32 values with any dimensions
ds.add_column("features", deeplake.types.Array("int32", dimensions=3))

# Fixed-shape array (e.g., for specific model embeddings)
ds.add_column("image_features", deeplake.types.Array("float32", shape=[224, 224, 3]))
```

### Dict and Struct

`Dict` allows storing arbitrary key-value pairs, while `Struct` enforces a predefined schema:

```python
# Flexible dictionary with any keys
ds.add_column("metadata", deeplake.types.Dict())

# Structured dictionary with predefined fields
ds.add_column("user_info", deeplake.types.Struct({
    "name": "text",
    "age": deeplake.types.Int16(),
    "active": deeplake.types.Bool()
}))
```

Sources: [python/deeplake/types.pyi:380-420](), [python/deeplake/types.pyi:552-574](), [python/deeplake/types.pyi:1035-1061]()

## ML-Specific Data Types

Deep Lake provides specialized data types for common ML data formats:

```mermaid
graph TD
    subgraph "ML Data Types"
        Embedding["Embedding<br>Vector representations"]
        Image["Image<br>Visual data"]
        BoundingBox["BoundingBox<br>Object detection"]
        SegmentMask["SegmentMask<br>Image segmentation"]
        BinaryMask["BinaryMask<br>Binary segmentation"]
        Polygon["Polygon<br>Shape annotations"]
        Point["Point<br>Keypoint annotations"]
        ClassLabel["ClassLabel<br>Classification labels"]
        Medical["Medical<br>Medical imaging"]
        Sequence["Sequence<br>Ordered data"]
    end
    
    subgraph "Common ML Tasks"
        VectorSearch["Vector Search"]
        ComputerVision["Computer Vision"]
        NLP["Natural Language Processing"]
        TimeSeries["Time Series Analysis"]
        Healthcare["Healthcare AI"]
    end
    
    Embedding --> VectorSearch
    Embedding --> NLP
    
    Image --> ComputerVision
    BoundingBox --> ComputerVision
    SegmentMask --> ComputerVision
    BinaryMask --> ComputerVision
    Polygon --> ComputerVision
    Point --> ComputerVision
    
    Medical --> Healthcare
    
    Sequence --> TimeSeries
    Sequence --> NLP
```

Sources: [python/deeplake/types.pyi:242-315]()

### Embeddings

The `Embedding` type is designed for vector representations and similarity search:

```python
# Basic embedding with 768 dimensions
ds.add_column("text_embeddings", deeplake.types.Embedding(768))

# Embedding with binary quantization for faster search
ds.add_column("image_embeddings", deeplake.types.Embedding(512, 
                index_type=deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized)))
```

Embedding Index Types:
- `Clustered`: Clusters embeddings to speed up similarity search
- `ClusteredQuantized`: Uses binary quantization for faster, memory-efficient search

Sources: [python/deeplake/types.pyi:578-615](), [python/deeplake/types.pyi:54-96](), [python/deeplake/types.pyi:106-153]()

### Image

Specialized type for storing and processing images:

```python
# Default PNG format
ds.add_column("images", deeplake.types.Image())

# JPEG format with specific dtype
ds.add_column("compressed_images", deeplake.types.Image(
    dtype="uint8", 
    sample_compression="jpg"
))
```

Supported image formats include: PNG, APNG, JPEG, TIFF, JPEG2000, BMP, NII, NII.GZ, and DCM.

Sources: [python/deeplake/types.pyi:822-854]()

### Visual Annotation Types

Deep Lake provides specialized types for computer vision annotations:

| Type | Description | Example Usage |
|------|-------------|---------------|
| `BoundingBox` | Rectangular object annotations | Object detection |
| `SegmentMask` | Pixel-level segmentation masks | Image segmentation |
| `BinaryMask` | Boolean masks for presence/absence | Binary segmentation |
| `Polygon` | Polygon shape annotations | Instance segmentation |
| `Point` | 2D point coordinates | Keypoint detection |

```python
# Object detection boxes
ds.add_column("boxes", deeplake.types.BoundingBox(format="ltwh"))

# Segmentation masks with LZ4 compression
ds.add_column("masks", deeplake.types.SegmentMask(sample_compression="lz4"))

# Keypoints for pose estimation
ds.add_column("keypoints", deeplake.types.Point())
```

Sources: [python/deeplake/types.pyi:899-924](), [python/deeplake/types.pyi:926-950](), [python/deeplake/types.pyi:952-978](), [python/deeplake/types.pyi:876-896]()

### Sequence

The `Sequence` type stores ordered lists of other data types, useful for time series, video frames, or any sequential data:

```python
# Sequence of images (video frames)
ds.add_column("video", deeplake.types.Sequence(deeplake.types.Image()))

# Sequence of text (document paragraphs)
ds.add_column("paragraphs", deeplake.types.Sequence("text"))

# Sequence of embeddings (time series)
ds.add_column("temporal_features", deeplake.types.Sequence(deeplake.types.Embedding(128)))
```

Sources: [python/deeplake/types.pyi:794-821]()

### Medical

Specialized type for medical imaging data:

```python
# DICOM medical images
ds.add_column("scans", deeplake.types.Medical(compression="dcm"))

# NIfTI brain scans with compression
ds.add_column("mri", deeplake.types.Medical(compression="nii.gz"))
```

Supported formats: DCM (DICOM), NII (NIfTI), NII.GZ (compressed NIfTI)

Sources: [python/deeplake/types.pyi:980-1033]()

### Link

Links to external resources rather than storing the data directly:

```python
# Link to external images
ds.add_column("external_images", deeplake.types.Link(deeplake.types.Image()))
```

Sources: [python/deeplake/types.pyi:856-874]()

## Schema Templates

Deep Lake provides pre-defined schema templates for common use cases:

### TextEmbeddings Schema

A ready-to-use schema for storing embedded text:

```python
# Create a dataset with the TextEmbeddings schema
ds = deeplake.create("my_dataset", schema=deeplake.schemas.TextEmbeddings(768))
```

This schema includes:
- `id`: Unique identifier
- `chunk_index`: Position within document
- `document_id`: Identifier for source document
- `date_created`: Creation timestamp
- `text_chunk`: The text content
- `embedding`: Vector embedding of the text

### COCOImages Schema

A schema for COCO-formatted image datasets:

```python
# Create a dataset with the COCOImages schema
ds = deeplake.create("coco_dataset", 
                    schema=deeplake.schemas.COCOImages(512, objects=True, keypoints=True))
```

Sources: [python/deeplake/schemas.pyi:11-57](), [python/deeplake/schemas.pyi:60-130]()

## Type Usage with Tensor Query Language (TQL)

Deep Lake's data types integrate with Tensor Query Language for efficient querying:

```python
# Search text using BM25 index
results = deeplake.query('''
    SELECT * FROM "my_dataset"
    ORDER BY BM25_SIMILARITY(document, 'machine learning') DESC
    LIMIT 10
''')

# Vector similarity search
similar = deeplake.query('''
    SELECT * FROM "embeddings_dataset"
    ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, ...]) DESC
    LIMIT 100
''')
```

Sources: [python/deeplake/__init__.pyi:543-654]()

## Dataset Integration Examples

Here's how different data types can be combined in a real-world ML dataset:

```mermaid
graph TD
    subgraph "Image Classification Dataset"
        images["images (Image)"]
        labels["labels (ClassLabel)"]
        embeddings["embeddings (Embedding)"]
    end
    
    subgraph "Object Detection Dataset"
        images2["images (Image)"]
        boxes["boxes (BoundingBox)"]
        classes["classes (ClassLabel)"]
        masks["masks (SegmentMask)"]
    end
    
    subgraph "Document Dataset"
        texts["texts (Text + BM25)"]
        embeddings2["embeddings (Embedding + ClusteredQuantized)"]
        metadata["metadata (Dict)"]
    end
    
    subgraph "ML Pipeline"
        PyTorch["PyTorch Dataloader"]
        TensorFlow["TensorFlow Dataloader"]
        LangChain["LangChain VectorStore"]
    end
    
    images --> PyTorch
    labels --> PyTorch
    
    images2 --> TensorFlow
    boxes --> TensorFlow
    classes --> TensorFlow
    
    texts --> LangChain
    embeddings2 --> LangChain
```

Sources: [python/deeplake/__init__.py:166-169](), [python/deeplake/_tensorflow.py:26-44]()

## Type Selection Guide

Here's a guide to help select the appropriate data types based on your AI task:

| AI Task | Recommended Data Types |
|---------|------------------------|
| Image Classification | `Image` + `ClassLabel` |
| Object Detection | `Image` + `BoundingBox` + `ClassLabel` |
| Image Segmentation | `Image` + `SegmentMask` or `BinaryMask` |
| Vector Search | `Embedding` with appropriate index |
| Text Search | `Text` with BM25 or Inverted index |
| Document QA | `Text` + `Embedding` |
| Time Series | `Sequence` of appropriate data type |
| Medical Imaging | `Medical` + annotation types |
| Multi-modal Data | Combination of above types |

Sources: [python/deeplake/types.pyi:317-352]()

This comprehensive type system allows Deep Lake to efficiently store and process diverse data types required for modern ML pipelines, with optimizations specific to each data modality.

---

# Page: Version Control System

# Version Control System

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



Deep Lake's Version Control System enables Git-like versioning for ML datasets, allowing teams to track changes, create experimental branches, and tag important snapshots. This page documents the core version control capabilities in Deep Lake, including branches, tags, and version management.

For information about dataset creation and basic operations, see [Datasets and Columns](#3.1).

## Overview

Deep Lake's version control system enables ML teams to maintain dataset lineage, track changes, experiment with different dataset versions, and collaborate effectively. Unlike traditional version control systems designed for code, Deep Lake's system is optimized for large binary data commonly used in ML workflows.

```mermaid
flowchart TD
    subgraph "Dataset Versioning Concepts"
        Dataset["Dataset"] --> Branches["Branches"]
        Dataset --> Tags["Tags"]
        Dataset --> History["Version History"]
        
        Branches --> MainBranch["main branch"]
        Branches --> FeatureBranches["feature branches"]
        
        Tags --> Snapshots["Version Snapshots"]
        Tags --> Releases["Release Points"]
        
        History --> Commits["Commit Log"]
        History --> Lineage["Dataset Lineage"]
    end
```

Sources: [python/deeplake/__init__.pyi:752-953](python/deeplake/__init__.pyi:752-953), [README.md:32-44](README.md:32-44)

## Core Components

Deep Lake's version control system consists of three primary components: branches for parallel development, tags for marking specific versions, and an implicit version history system.

### Branches

Branches allow for parallel development of a dataset. Each branch represents an independent line of development, enabling users to experiment with different dataset modifications without affecting the main dataset.

```mermaid
classDiagram
    class Branch {
        +id: str
        +name: str
        +timestamp: datetime
        +base: tuple[str, str]|None
        +delete()
        +open() Dataset
        +rename(new_name: str)
    }
    
    class Branches {
        +__getitem__(name: str) Branch
        +__len__() int
        +names() list[str]
    }
    
    class BranchView {
        +id: str
        +name: str
        +timestamp: datetime
        +base: tuple[str, str]|None
        +open() ReadOnlyDataset
    }
    
    class BranchesView {
        +__getitem__(name: str) BranchView
        +__len__() int
        +names() list[str]
    }
    
    Branches "1" -- "*" Branch: contains
    BranchesView "1" -- "*" BranchView: contains
```

Sources: [python/deeplake/__init__.pyi:752-807](python/deeplake/__init__.pyi:752-807), [python/deeplake/__init__.pyi:857-903](python/deeplake/__init__.pyi:857-903)

### Tags

Tags are references to specific versions in a dataset's history. Unlike branches, tags do not evolve with new commits but remain fixed at a specific version.

```mermaid
classDiagram
    class Tag {
        +id: str
        +name: str
        +version: str
        +delete()
        +rename(new_name: str)
        +open() DatasetView
        +open_async() Future
    }
    
    class Tags {
        +__getitem__(name: str) Tag
        +__len__() int
        +names() list[str]
    }
    
    class TagView {
        +id: str
        +name: str
        +version: str
        +open() DatasetView
        +open_async() Future
    }
    
    class TagsView {
        +__getitem__(name: str) TagView
        +__len__() int
        +names() list[str]
    }
    
    Tags "1" -- "*" Tag: contains
    TagsView "1" -- "*" TagView: contains
```

Sources: [python/deeplake/__init__.pyi:905-1046](python/deeplake/__init__.pyi:905-1046)

## Branch Management

Deep Lake provides a comprehensive API for managing branches, allowing users to create, switch between, and delete branches.

### Creating and Switching Branches

Branches are created from the current state of the dataset and can be switched to by opening the branch. The `main` branch is created by default.

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "Deep Lake Dataset"
    participant NewBranch as "New Branch"
    
    User->>Dataset: branch(name="experiment")
    Dataset-->>User: Branch object
    User->>NewBranch: open()
    NewBranch-->>User: Dataset (on experiment branch)
    User->>NewBranch: commit()
    User->>Dataset: open()
    Dataset-->>User: Dataset (back on main branch)
```

### Branch Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| Create branch | Creates a new branch from the current state | `new_branch = ds.branch("experiment")` |
| Open branch | Switches to a specific branch | `exp_ds = ds.branches["experiment"].open()` |
| List branches | Gets all available branches | `branch_names = ds.branches.names()` |
| Rename branch | Changes the name of a branch | `ds.branches["old_name"].rename("new_name")` |
| Delete branch | Removes a branch | `ds.branches["experiment"].delete()` |

Note: The `main` branch cannot be deleted or renamed.

Sources: [python/deeplake/__init__.pyi:752-903](python/deeplake/__init__.pyi:752-903)

## Tag Management

Tags provide a way to mark specific versions of a dataset for future reference, similar to Git tags.

### Creating and Accessing Tags

Tags can be created from any point in the dataset's history and accessed later to view that specific version.

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "Deep Lake Dataset"
    participant TaggedVersion as "Tagged Version"
    
    User->>Dataset: tag(name="v1.0")
    Dataset-->>User: Tag object
    User->>Dataset: Modify data...
    User->>Dataset: commit()
    User->>Dataset: tags["v1.0"].open()
    Dataset-->>User: DatasetView (at v1.0 tag point)
```

### Tag Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| Create tag | Marks the current version with a tag | `ds.tag("v1.0")` |
| Access tagged version | Opens the dataset at a tagged version | `v1_ds = ds.tags["v1.0"].open()` |
| List tags | Gets all available tags | `tag_names = ds.tags.names()` |
| Rename tag | Changes the name of a tag | `ds.tags["beta"].rename("v1.0-beta")` |
| Delete tag | Removes a tag | `ds.tags["v1.0-beta"].delete()` |
| Async access | Asynchronously opens a tagged version | `future = ds.tags["v1.0"].open_async()` |

Sources: [python/deeplake/__init__.pyi:905-1046](python/deeplake/__init__.pyi:905-1046)

## Version Control Workflow Examples

This section illustrates common workflows for using Deep Lake's version control features.

### Experimentation Workflow

A typical workflow for experimenting with dataset modifications:

```mermaid
flowchart LR
    A["Create Dataset"] --> B["Main Branch (Initial Data)"]
    B --> C["Create Experiment Branch"]
    C --> D["Add/Modify Data"]
    D --> E["Evaluate Results"]
    E -->|"Good Results"| F["Merge to Main"]
    E -->|"Try Again"| D
    E -->|"Abandon"| G["Delete Branch"]
```

### Training Version Management

Managing dataset versions for ML model training:

```mermaid
flowchart LR
    A["Create Dataset"] --> B["Preprocess Data"]
    B --> C["Tag as 'v1-train'"]
    B --> D["Train Model v1"]
    D --> E["Improve Dataset"]
    E --> F["Tag as 'v2-train'"]
    F --> G["Train Model v2"]
    G --> H["Compare Model Performance"]
    
    B -.-> I["Reproduce v1 Training"]
    I -.-> J["Access v1-train tag"]
```

## Implementation Details

Deep Lake's version control is implemented by tracking and storing the state of the dataset at different points in time. Each commit creates a new version that's recorded in the dataset's history.

### Storage Efficiency

Deep Lake uses a copy-on-write approach to efficiently store different versions:

```mermaid
flowchart TD
    subgraph "Version Storage"
        V1["Version 1"] --> |"Shared Data"| CommonData["Common Data"]
        V2["Version 2"] --> |"Shared Data"| CommonData
        V2 --> |"Changed Data"| V2Diff["Version 2 Differences"]
        V3["Version 3"] --> |"Shared Data"| CommonData
        V3 --> |"Changed Data"| V3Diff["Version 3 Differences"]
    end
```

This approach means that branches and tags don't duplicate the entire dataset, only the changes specific to that version.

### Error Handling

The version control system includes several error types to handle common issues:

| Error Type | Description |
|------------|-------------|
| `BranchExistsError` | Raised when attempting to create a branch that already exists |
| `BranchNotFoundError` | Raised when trying to access a non-existent branch |
| `CannotDeleteMainBranchError` | Raised when trying to delete the main branch |
| `CannotRenameMainBranchError` | Raised when trying to rename the main branch |
| `TagExistsError` | Raised when trying to create a tag that already exists |
| `TagNotFoundError` | Raised when trying to access a non-existent tag |

Sources: [python/deeplake/__init__.py:21-156](python/deeplake/__init__.py:21-156), [python/deeplake/__init__.pyi:2-143](python/deeplake/__init__.pyi:2-143)

## Best Practices

For effective dataset version management:

1. **Meaningful names**: Use descriptive names for branches (e.g., `add-medical-images`) and tags (e.g., `v1.2-train`)

2. **Regular commits**: Commit changes after significant modifications to maintain fine-grained history

3. **Tag important versions**: Create tags for dataset versions used in specific experiments or model training

4. **Branch for experiments**: Use branches for experimental modifications before incorporating them into the main dataset

5. **Document changes**: Include meaningful commit messages that describe the changes made

6. **Clean up old branches**: Delete branches that are no longer needed to avoid cluttering the repository

Sources: [README.md:30-37](README.md:30-37)

## Diagram: Complete Version Control System

```mermaid
flowchart TD
    subgraph "Deep Lake Version Control System"
        Dataset["Dataset"]
        
        subgraph "Branch Management"
            Branches["Dataset.branches"] -->|"Access"| Branch["Branch Object"]
            Branch -->|"Open"| BranchDataset["Dataset on Branch"]
            Dataset -->|"branch(name)"| NewBranch["Create New Branch"]
        end
        
        subgraph "Tag Management"
            Tags["Dataset.tags"] -->|"Access"| Tag["Tag Object"]
            Tag -->|"Open"| TaggedVersion["Dataset at Tagged Version"]
            Dataset -->|"tag(name)"| NewTag["Create New Tag"]
        end
        
        subgraph "Version Operations"
            Dataset -->|"commit()"| NewVersion["Create New Version"]
            BranchDataset -->|"commit()"| BranchNewVersion["New Version on Branch"]
            
            BranchNewVersion --->|"Can be tagged"| BranchTag["Branch-specific Tag"]
        end
    end
```

This diagram illustrates the complete version control system in Deep Lake, showing how branches and tags are related to the dataset and how operations like committing create new versions.

Sources: [python/deeplake/__init__.pyi:752-1046](python/deeplake/__init__.pyi:752-1046)

---

# Page: Vector Store Capabilities

# Vector Store Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details how Deep Lake functions as a vector store for Language Learning Model (LLM) applications. It covers Deep Lake's capabilities for storing, indexing, and retrieving embedding vectors along with their associated data, forming a foundation for applications such as retrieval-augmented generation (RAG), semantic search, and multi-modal AI systems. For specific implementation details about embedding search algorithms, see [Embedding Search and Retrieval](#4.1). For information about connecting Deep Lake with LLM frameworks, see [Integration with LLM Tools](#4.2).

Sources: [README.md:25-30]()

## Vector Store Overview

Deep Lake functions as a serverless vector database that enables storing and searching vectors (embeddings) alongside their source data. Unlike traditional vector databases that only store embeddings with limited metadata, Deep Lake can store the complete source content including text, images, audio, and other modalities in the same database as the vectors.

```mermaid
flowchart TD
    subgraph "Deep Lake Vector Store"
        Embeddings["Embeddings Tensors"]
        SourceData["Source Data (Text, Images, Audio)"]
        Metadata["Metadata"]
        Indices["Vector Indices"]
    end
    
    Query["User Query"] --> EmbeddingModel["Embedding Model"]
    EmbeddingModel --> QueryVector["Query Vector"]
    
    QueryVector --> VectorSearch["Vector Search"]
    VectorSearch --> Indices
    
    Indices --> RetrievedIndices["Retrieved Indices"]
    RetrievedIndices --> Embeddings
    RetrievedIndices --> SourceData
    RetrievedIndices --> Metadata
    
    Embeddings & SourceData & Metadata --> Results["Search Results"]
    
    Results --> LLMApplication["LLM Application"]
```

Sources: [README.md:27-30](), [README.md:103-121]()

## Core Vector Store Components

Deep Lake implements vector storage through several interconnected components:

1. **Vector Tensors**: Specialized tensor columns that store embedding vectors
2. **Vector Indices**: Acceleration structures for efficient similarity search
3. **Storage Layer**: Manages the physical storage of vectors across supported backends
4. **Query Layer**: Processes vector similarity searches and filtering

```mermaid
classDiagram
    class Dataset {
        +create_tensor(name, htype, dtype, sample_compression)
        +create_vector_search_index(column_name, method, parameters)
        +search(query, column, k, filter)
    }
    
    class Tensor {
        +append(data)
        +extend(data)
        +numpy()
    }
    
    class VectorIndex {
        +method: str
        +parameters: dict
        +build()
        +search(query, k)
    }
    
    class LangChainVectorStore {
        +add_texts(texts, metadatas, embeddings)
        +similarity_search(query, k, filter)
        +from_texts(texts, embedding_function, metadatas)
    }
    
    Dataset --> Tensor : contains
    Dataset --> VectorIndex : has
    Dataset --> LangChainVectorStore : implements
```

Sources: [README.md:48-49](), [README.md:91-92]()

## Unique Advantages

Deep Lake's vector store implementation offers several advantages compared to traditional vector databases:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Serverless Architecture | Fully client-side computation with cloud storage | No infrastructure management, deploy anywhere |
| Multi-modal Storage | Store vectors alongside images, text, audio, etc. | Complete data context preserved |
| Native Compression | Efficient storage of source data in native formats | Reduced storage costs |
| Data Versioning | Version control for vector datasets | Track changes, experiment safely |
| Visualization | Integrated visualization of vectors and source data | Easier debugging and exploration |
| Cloud Flexibility | Store data in your own cloud (S3, GCS, Azure) | Data sovereignty, compliance |

Sources: [README.md:34-58](), [README.md:103-121]()

## Vector Storage Implementation

Deep Lake stores embedding vectors as tensors with specific data types and storage optimizations:

1. **Creation**: Vectors are typically stored in floating-point tensor columns
2. **Access**: Vectors can be accessed via standard tensor operations
3. **Modification**: Vectors can be updated, appended, or modified

The following diagram illustrates how embedding vectors are organized within the Deep Lake dataset structure:

```mermaid
graph TD
    subgraph "Deep Lake Dataset"
        subgraph "Tensors"
            Embeddings["embeddings: Tensor<float32>"]
            Text["text: Tensor<str>"]
            Images["images: Tensor<image>"]
            Metadata["metadata: Tensor<json>"]
        end
        
        subgraph "Vector Indices"
            EmbeddingIndex["embedding_index"]
        end
    end
    
    Embeddings --> EmbeddingIndex
    Text & Images --> Embeddings : "generates"
    Metadata --> Embeddings : "contextualizes"
```

Sources: [README.md:38-41]()

## Vector Indexing

Deep Lake supports various vector indexing methods to accelerate similarity search:

1. **Flat Index**: Exact nearest-neighbor search (brute force)
2. **Clustered Index**: Approximate search with clustering-based partitioning
3. **Quantized Index**: Compressed vector representations for memory efficiency

```mermaid
flowchart LR
    subgraph "Vector Index Creation"
        Dataset["Deep Lake Dataset"] --> CreateIndex["create_vector_search_index()"]
        CreateIndex --> IndexParams["method, parameters"]
        IndexParams --> IndexBuild["index.build()"]
    end
    
    subgraph "Vector Search"
        QueryVector["Query Vector"] --> Search["dataset.search()"]
        Search --> Results["k Nearest Neighbors"]
    end
```

Sources: [README.md:76-78]()

## Vector Search Capabilities

Deep Lake provides multiple methods for performing vector similarity search:

1. **k-NN Search**: Find k nearest neighbors to a query vector
2. **Filtered Search**: Combine vector similarity with metadata filters
3. **Hybrid Search**: Combine vector search with keyword search
4. **Multi-modal Search**: Search across different data modalities

The search process typically involves:

```mermaid
sequenceDiagram
    participant App as Application
    participant DL as Deep Lake
    participant Storage as Cloud Storage
    
    App->>DL: Create query vector
    App->>DL: dataset.search(query_vector, k=5)
    DL->>DL: Apply vector index
    DL->>Storage: Retrieve matching vectors
    Storage-->>DL: Return vectors
    DL->>DL: Process results
    DL-->>App: Return nearest neighbors
```

Sources: [README.md:78]()

## Integration with LLM Frameworks

Deep Lake provides built-in integrations with popular LLM frameworks:

1. **LangChain**: Implementation of the VectorStore interface
2. **LlamaIndex**: Implementation as a vector store backend

These integrations allow Deep Lake to be used as a drop-in replacement for other vector stores in LLM applications.

```mermaid
flowchart TD
    subgraph "LangChain Integration"
        LangChain["LangChain"] --> DeepLakeVS["DeepLakeVectorStore"]
        DeepLakeVS --> Dataset["Deep Lake Dataset"]
    end
    
    subgraph "LlamaIndex Integration"
        LlamaIndex["LlamaIndex"] --> DeepLakeIndex["DeepLakeVectorStore"]
        DeepLakeIndex --> Dataset
    end
    
    subgraph "Direct API"
        Application["Custom Application"] --> Dataset
    end
```

Sources: [README.md:48-49](), [README.md:74-77](), [README.md:91-92]()

## Typical RAG Workflow

A common use case for Deep Lake as a vector store is in Retrieval-Augmented Generation (RAG) applications. The following diagram illustrates the typical RAG workflow using Deep Lake:

```mermaid
flowchart LR
    subgraph "Data Ingestion"
        Documents["Documents"] --> TextChunking["Text Chunking"]
        TextChunking --> TextEmbedding["Embedding Generation"]
        TextEmbedding --> VectorStorage["Store in Deep Lake"]
    end
    
    subgraph "Query Processing"
        UserQuery["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> VectorSearch["Deep Lake Vector Search"]
        VectorSearch --> RetrievedDocs["Retrieved Documents"]
        RetrievedDocs --> LLM["Large Language Model"]
        UserQuery --> LLM
        LLM --> Response["Generated Response"]
    end
```

Sources: [README.md:74-77]()

## Comparison with Other Vector Stores

Deep Lake's vector store implementation differs from other popular solutions in several key ways:

| Feature | Deep Lake | ChromaDB | Pinecone | Weaviate |
|---------|-----------|----------|----------|----------|
| Architecture | Serverless | Server-based | Fully-managed | Server-based |
| Deployment | User cloud, local, in-memory | Local, Docker | Managed service | Managed, Docker, K8s |
| Raw Data Storage | Yes (images, text, audio, etc.) | Limited metadata | Limited metadata | Limited metadata |
| Visualization | Yes | No | No | No |
| Versioning | Yes | No | No | No |
| ML Framework Integration | Yes | No | No | No |

Sources: [README.md:103-121]()

## Multi-modal Capabilities

Deep Lake supports vector search across multiple data modalities:

1. **Text Embeddings**: Store and search text embedding vectors
2. **Image Embeddings**: Store and search image embedding vectors
3. **Audio Embeddings**: Store and search audio embedding vectors
4. **Cross-modal Search**: Search across different modalities

```mermaid
graph TD
    subgraph "Multi-modal Vector Store"
        TextData["Text Data"] --> TextEmbeddings["Text Embeddings"]
        ImageData["Image Data"] --> ImageEmbeddings["Image Embeddings"]
        AudioData["Audio Data"] --> AudioEmbeddings["Audio Embeddings"]
        
        TextEmbeddings & ImageEmbeddings & AudioEmbeddings --> VectorSearch["Vector Search"]
        
        VectorSearch --> RetrievedItems["Retrieved Items"]
    end
```

Sources: [README.md:78]()

## Performance Considerations

When using Deep Lake as a vector store, several factors can impact performance:

1. **Vector Dimensionality**: Higher dimensions can affect search speed
2. **Index Type**: Different indexing methods offer different speed/accuracy tradeoffs
3. **Dataset Size**: Larger datasets may require more sophisticated indexing
4. **Storage Backend**: Performance varies across different storage providers
5. **Query Complexity**: Complex filtering can impact search speed

Sources: [README.md:38-41]()

## Getting Started

To use Deep Lake as a vector store, refer to the following resources:

1. [Vector Store Quickstart](#4.1)
2. [Integration with LLM Tools](#4.2)
3. [Vector Store Tutorials](#4.1)
4. [LangChain Integration](#4.2)
5. [LlamaIndex Integration](#4.2)

Sources: [README.md:72-77]()

---

# Page: Embedding Search and Retrieval

# Embedding Search and Retrieval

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



This page explains how embeddings are stored, indexed, and retrieved in Deep Lake. It covers the embedding data types, indexing mechanisms, and query operations that enable efficient vector search capabilities. For information about integrating Deep Lake with LLM frameworks, see [Integration with LLM Tools](#4.2).

## Overview of Embedding Support in Deep Lake

Deep Lake provides robust support for storing and querying vector embeddings, which are essential for modern AI applications like semantic search, recommendation systems, and retrieval augmented generation (RAG). The system allows you to:

1. Store embeddings of any dimension alongside associated data
2. Create specialized indices for fast similarity search
3. Query embeddings using vector similarity operations
4. Optimize performance through quantization

```mermaid
flowchart TD
    subgraph "Deep Lake Embedding Architecture"
        Embedding["Embedding Data Storage"]
        Indexing["Vector Indexing"]
        Query["Vector Query Operations"]
        
        Embedding --> |"indexed by"| Indexing
        Indexing --> |"enables efficient"| Query
        Query --> |"retrieves"| Embedding
    end
    
    subgraph "Index Types"
        Indexing --> Clustered["Clustered Index"]
        Indexing --> ClusteredQuantized["Clustered Quantized Index"]
    end
    
    subgraph "Query Operations"
        Query --> CosineSim["COSINE_SIMILARITY()"]
        Query --> L2Norm["L2_NORM()"]
        Query --> Maxsim["MAXSIM()"]
    end
```

Sources: [python/deeplake/types.pyi:568-614](), [python/deeplake/__init__.pyi:543-654]()

## Embedding Data Types

Deep Lake provides specialized data types for storing embeddings efficiently. The primary type is `Embedding`, which represents a single-dimensional vector of a specific size.

### Creating Embedding Columns

To create a column for storing embeddings in a dataset, you can use the `Embedding` type function:

```python
# Creating a column for 768-dimensional embeddings
ds.add_column("embeddings", deeplake.types.Embedding(768))

# Creating a column with quantized embeddings for faster search
ds.add_column("quantized_embeddings", 
              deeplake.types.Embedding(768, index_type=deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized)))
```

The `Embedding` type accepts the following parameters:
- `size`: The dimension of the embedding vector
- `dtype`: The data type for the values (default: float32)
- `index_type`: Optional index configuration for optimizing search

Sources: [python/deeplake/types.pyi:578-614]()

### Standard Embedding Schema

For common use cases like text embeddings, Deep Lake provides pre-defined schemas:

```python
# Create a dataset with standard text embeddings schema
ds = deeplake.create("path/to/dataset", 
                    schema=deeplake.schemas.TextEmbeddings(768))
```

The `TextEmbeddings` schema includes these fields:
- `id`: Unique identifier for each entry
- `chunk_index`: Position of the text chunk within the document
- `document_id`: Identifier for the source document
- `date_created`: Timestamp when the document was read
- `text_chunk`: The text content
- `embedding`: The vector embedding of the text

Sources: [python/deeplake/schemas.pyi:11-58]()

## Indexing Embeddings for Efficient Search

Indexing is critical for efficient vector search with large embedding collections. Deep Lake offers specialized index types optimized for vector search.

### Available Index Types

Deep Lake supports two primary index types for embeddings:

```mermaid
flowchart LR
    subgraph "EmbeddingIndexEnumType"
        Clustered["Clustered Index
        (balanced performance)"]
        
        ClusteredQuantized["Clustered Quantized Index
        (optimized for speed)"]
    end
    
    Embeddings["Dataset Embeddings"] --> |"can be indexed as"| Clustered
    Embeddings --> |"can be indexed as"| ClusteredQuantized
    
    subgraph "Performance Trade-offs"
        Accuracy["Search Accuracy"]
        Speed["Query Speed"]
        Storage["Storage Size"]
    end
    
    Clustered --> |"higher"| Accuracy
    ClusteredQuantized --> |"lower"| Accuracy
    
    Clustered --> |"slower"| Speed
    ClusteredQuantized --> |"faster"| Speed
    
    Clustered --> |"larger"| Storage
    ClusteredQuantized --> |"smaller"| Storage
```

1. **Clustered Index** (`types.Clustered`):
   - Default index type
   - Clusters embeddings to speed up search
   - Maintains full vector precision
   - Better for applications where search accuracy is critical

2. **Clustered Quantized Index** (`types.ClusteredQuantized`):
   - Stores a binary quantized representation of embeddings
   - Significantly improves query time
   - Slightly decreases search accuracy
   - Better for applications where speed is more important than perfect precision

Sources: [python/deeplake/types.pyi:54-97](), [python/deeplake/types.pyi:106-161]()

### Creating Indices

Indices can be created either when defining the column or later using the `create_index` method:

```python
# Creating index during column definition
ds.add_column("embeddings", deeplake.types.Embedding(
    size=768,
    index_type=deeplake.types.EmbeddingIndex(deeplake.types.Clustered)
))

# Or adding an index to an existing column
ds["embeddings"].create_index(
    deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized)
)
```

Sources: [python/deeplake/types.pyi:99-105](), [python/deeplake/types.pyi:616-646]()

## Querying Embeddings

Deep Lake provides a SQL-like query language called Tensor Query Language (TQL) that supports various vector similarity operations.

### Vector Similarity Search

TQL includes built-in functions for vector similarity search:

1. **COSINE_SIMILARITY**: Measures cosine similarity between vectors (higher values indicate greater similarity)
2. **L2_NORM**: Measures Euclidean distance (lower values indicate greater similarity)
3. **MAXSIM**: Measures similarity for ColPali embeddings

Example queries:

```python
# Find top 10 most similar embeddings using cosine similarity
results = deeplake.query("""
    SELECT * FROM "my_dataset"
    ORDER BY COSINE_SIMILARITY(embeddings, ARRAY[0.1, 0.2, ...]) DESC
    LIMIT 10
""")

# Find embeddings within a certain L2 distance
results = deeplake.query("""
    SELECT * FROM "my_dataset"
    WHERE L2_NORM(embeddings, ARRAY[0.1, 0.2, ...]) < 0.5
""")
```

Sources: [python/deeplake/__init__.pyi:543-654](), [python/deeplake/__init__.pyi:656-735]()

### Asynchronous Querying

For better performance with large datasets, Deep Lake provides asynchronous query execution:

```python
# Asynchronous vector search
future = deeplake.query_async("""
    SELECT * FROM "my_dataset"
    ORDER BY COSINE_SIMILARITY(embeddings, ARRAY[0.1, 0.2, ...]) DESC
    LIMIT 100
""")

# Do other work while the query executes
# ...

# Get results when needed
results = future.result()
```

The asynchronous API returns a `Future` object that can be awaited or checked for completion.

Sources: [python/deeplake/__init__.pyi:147-276]()

## Performance Considerations

When working with embeddings in Deep Lake, several factors affect search performance:

### Indexing Strategy

1. **For smaller datasets** (<100K embeddings):
   - Standard `Clustered` index is often sufficient
   - Provides optimal balance of speed and accuracy

2. **For larger datasets** (>100K embeddings):
   - Consider `ClusteredQuantized` index for faster queries
   - Reduces memory usage and improves query time
   - Accepts small accuracy trade-off

### Quantization Trade-offs

Binary quantization (`QuantizationType.Binary`) offers:
- Significantly faster queries (often 2-10x speed improvement)
- Smaller storage footprint
- Slight reduction in search accuracy (typically 1-5% depending on the use case)

This is particularly useful for production applications where query latency is critical.

Sources: [python/deeplake/types.pyi:106-161]()

## Integration with Vector Search Workflows

Deep Lake's embedding search capabilities are commonly used in various AI workflows:

```mermaid
flowchart TD
    User["User"] --> |"submits query"| App["LLM Application"]
    App --> |"converts to embedding"| Embed["Embedding Model"]
    Embed --> |"produces query vector"| Search["Vector Search"]
    
    Search --> |"executes TQL"| DeepLake["Deep Lake Dataset"]
    DeepLake --> |"embeddings"| EmbedColumn["embeddings column"]
    DeepLake --> |"text"| TextColumn["text_chunk column"]
    
    EmbedColumn --> |"indexed by"| EmbeddingIndex["EmbeddingIndex"]
    
    Search --> |"returns similar vectors"| Results["Search Results"]
    Results --> |"context for generation"| LLM["Large Language Model"]
    LLM --> |"generates response"| App
    App --> |"returns answer"| User
```

Key integration patterns include:

1. **Retrieval Augmented Generation (RAG)**:
   - Store document chunks and their embeddings
   - Retrieve relevant chunks based on query embedding similarity
   - Use retrieved text as context for LLM generation

2. **Semantic Search**:
   - Index documents or images with their embeddings
   - Find content based on meaning rather than keyword matching

3. **Recommendation Systems**:
   - Store embeddings of items and user preferences
   - Find items similar to a user's liked items
   - Return personalized recommendations

Deep Lake integrates with popular LLM frameworks like LangChain and LlamaIndex, which leverage these embedding search capabilities for building AI applications.

Sources: [README.md:70-78]()

## Summary

Deep Lake provides comprehensive support for embedding storage, indexing, and retrieval, making it an effective vector store for AI applications. Key features include:

- Specialized embedding data types and schemas
- Optimized vector indices with quantization options
- SQL-like query language (TQL) with vector similarity functions
- Asynchronous query execution for improved performance
- Integration with popular LLM frameworks

These capabilities enable efficient implementation of semantic search, retrieval augmented generation, and other vector-based AI applications.

---

# Page: Integration with LLM Tools

# Integration with LLM Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details how Deep Lake integrates with Large Language Model (LLM) frameworks such as LangChain and LlamaIndex. It explains Deep Lake's implementation as a vector store, its architecture within these frameworks, and how developers can leverage these integrations to build powerful LLM applications like retrieval-augmented generation (RAG) systems. For information about the underlying vector search capabilities, see [Embedding Search and Retrieval](#4.1).

## Vector Store Overview

Deep Lake functions as a specialized vector store optimized for LLM applications, allowing users to store and query both embeddings and their associated source data. Its serverless architecture differentiates it from traditional vector databases, enabling deployment on various storage backends without dedicated infrastructure.

```mermaid
flowchart TD
    subgraph "Application Layer"
        LLMApp["LLM Application"]
    end

    subgraph "LLM Framework Layer"
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
    end

    subgraph "Deep Lake Vector Store"
        VectorStore["DeepLake Vector Store API"]
        DatasetAPI["Dataset API"]
        Indexing["Vector & Text Indexing"]
        Storage["Storage Layer"]
    end

    subgraph "Storage Backends"
        S3["AWS S3"]
        GCS["Google Cloud Storage"]
        Azure["Azure Blob Storage"]
        Local["Local Storage"]
        Memory["In-Memory"]
    end

    LLMApp --> LangChain
    LLMApp --> LlamaIndex
    LangChain --> VectorStore
    LlamaIndex --> VectorStore
    VectorStore --> DatasetAPI
    DatasetAPI --> Indexing
    DatasetAPI --> Storage
    Storage --> S3
    Storage --> GCS
    Storage --> Azure
    Storage --> Local
    Storage --> Memory
```

Sources: README.md

## LangChain Integration

Deep Lake integrates with LangChain through its VectorStore API implementation, providing a seamless way to store, retrieve, and search vector embeddings for LLM applications.

```mermaid
sequenceDiagram
    participant User
    participant LangChainApp as "LangChain Application"
    participant DeepLakeVS as "DeepLake Vector Store"
    participant DeepLakeDS as "Deep Lake Dataset"
    participant Storage as "Storage Backend"
    
    User->>LangChainApp: Submit query
    LangChainApp->>DeepLakeVS: Search similar documents
    DeepLakeVS->>DeepLakeDS: Perform vector search
    DeepLakeDS->>Storage: Retrieve embeddings & data
    Storage-->>DeepLakeDS: Return stored data
    DeepLakeDS-->>DeepLakeVS: Return similar vectors
    DeepLakeVS-->>LangChainApp: Return relevant documents
    LangChainApp->>User: Return generated response
```

The integration combines LangChain's VectorStores API with Deep Lake datasets as the underlying storage layer. This provides the following capabilities:

- Document storage with automatic embedding generation
- Semantic similarity search
- Metadata filtering
- Multi-modal content support

Sources: README.md

## LlamaIndex Integration

Similar to LangChain, Deep Lake also integrates with LlamaIndex as a vector store implementation, enabling advanced document retrieval and querying capabilities within the LlamaIndex framework.

```mermaid
graph TD
    subgraph "LlamaIndex Components"
        LlamaApp["LlamaIndex Application"]
        IndexStruct["Index Structures"]
        NodeStore["Node Store"]
        VectorStore["Vector Store"]
        Retriever["Retriever"]
    end

    subgraph "Deep Lake Vector Store"
        DeepLakeVS["DeepLake Vector Store"]
        DatasetAPI["Dataset API"]
        IndexLayer["Indexing Layer"]
        StorageLayer["Storage Layer"] 
    end

    LlamaApp --> IndexStruct
    IndexStruct --> NodeStore
    IndexStruct --> VectorStore
    VectorStore --> DeepLakeVS
    LlamaApp --> Retriever
    Retriever --> DeepLakeVS
    DeepLakeVS --> DatasetAPI
    DatasetAPI --> IndexLayer
    DatasetAPI --> StorageLayer
```

Sources: README.md

## Multi-modal Search Capabilities

One key differentiator of Deep Lake is its ability to handle multi-modal data within the same vector store. While many vector databases only store embeddings with minimal metadata, Deep Lake can store the original data in various formats alongside embeddings:

- Text documents and chunks
- Images
- Audio files
- Video files
- PDF documents
- Structured data

This enables powerful multi-modal search applications, with specific support mentioned in the README for image similarity search alongside text embedding search.

Sources: README.md

## Comparison with Other Vector Stores

Deep Lake's approach to LLM integration differs from other vector solutions:

| Feature | Deep Lake | Chroma | Pinecone | Weaviate |
|---------|-----------|--------|----------|----------|
| **Architecture** | Serverless | Server/Local | Fully-managed | Server/Managed |
| **Deployment** | Client-side | Local/Docker | Cloud service | Kubernetes/Docker |
| **Data Storage** | Raw data + embeddings | Embeddings + metadata | Embeddings + metadata | Embeddings + metadata |
| **Visualization** | Yes | No | No | No |
| **Version Control** | Yes | No | No | No |
| **LLM Fine-tuning Support** | Yes | No | No | No |

Sources: README.md

## Typical LLM Integration Flow

The typical flow for using Deep Lake with LLM frameworks involves several steps:

```mermaid
flowchart LR
    A["Source Documents"] --> B["Document Loading"]
    B --> C["Text Chunking"]
    C --> D["Embedding Generation"]
    D --> E["Deep Lake Vector Store"]
    
    F["User Query"] --> G["Query Embedding Generation"]
    G --> H["Deep Lake Similarity Search"]
    E --> H
    H --> I["Retrieved Context"]
    I --> J["LLM Prompt Construction"]
    J --> K["LLM Response Generation"]
```

1. Documents are loaded and chunked into appropriate sizes
2. Embeddings are generated for each text chunk
3. Chunks and embeddings are stored in Deep Lake
4. When a query arrives, it's converted to an embedding
5. Deep Lake performs a similarity search to find relevant content
6. Retrieved context is used to construct a prompt for the LLM
7. The LLM generates a response grounded in the retrieved information

Sources: README.md

## Use Cases

Common applications of Deep Lake's LLM tool integrations include:

1. **Retrieval Augmented Generation (RAG)** - Enhancing LLM responses with relevant information from private or specialized datasets
2. **Document Question Answering** - Building systems that can answer questions based on document collections
3. **Semantic Search** - Implementing search functionality that understands meaning beyond keywords
4. **Multi-modal Applications** - Developing applications that can search across different data types
5. **Knowledge Management** - Creating enterprise knowledge bases with advanced query capabilities

Sources: README.md

## Summary

Deep Lake's integrations with LangChain and LlamaIndex provide a powerful foundation for building sophisticated LLM applications. Its serverless architecture, multi-cloud support, and ability to store raw data alongside embeddings differentiate it from other vector stores. These integrations enable developers to quickly implement vector search capabilities in their LLM applications without managing complex infrastructure.

Sources: README.md

---

# Page: Tensor Query Language (TQL)

# Tensor Query Language (TQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



Tensor Query Language (TQL) is Deep Lake's specialized query language for efficient data filtering and retrieval in machine learning workflows. TQL combines familiar SQL-like syntax with ML-specific capabilities such as vector similarity search and semantic text search.

This document covers TQL's core concepts, syntax, and features. For information about custom TQL functions, see page [5.2](#5.2).

## Overview

TQL allows users to efficiently execute complex queries on Deep Lake datasets, especially for AI-specific use cases like embedding search, document retrieval, and complex data filtering. It serves as the foundation for Deep Lake's vector database capabilities while maintaining integration with Deep Lake's storage and indexing systems.

```mermaid
graph TD
    subgraph "Client Layer"
        query["deeplake.query()"] --> TQL
        query_async["deeplake.query_async()"] --> TQL
    end
    
    subgraph "TQL Processing"
        TQL["TQL Parser"] --> QueryPlanner["Query Planner"]
        QueryPlanner --> QueryExecutor["Query Executor"]
        BuiltInFunctions["Built-in Functions"] --> QueryExecutor
        CustomFunctions["User-registered Functions"] --> QueryExecutor
    end
    
    subgraph "Data Access Layer"
        QueryExecutor --> DatasetView["DatasetView"]
        QueryExecutor --> Storage["Storage System"]
        QueryExecutor --> Indexes["Vector & Text Indexes"]
    end
```

Sources: [python/deeplake/__init__.pyi:543-735](). [python/deeplake/tql.pyi:1-38]().

## Key Features

TQL is designed specifically for ML data workflows with the following key capabilities:

| Feature | Description | Example |
|---------|-------------|---------|
| Vector similarity search | Find similar vectors using cosine similarity or Euclidean distance | `ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2])` |
| Semantic text search | Search text using BM25 ranking algorithm | `ORDER BY BM25_SIMILARITY(text, 'machine learning')` |
| Complex data filtering | Filter datasets using SQL-like WHERE clauses | `WHERE confidence > 0.9 AND label IN ('cat', 'dog')` |
| Dataset joins | Join multiple datasets for advanced feature engineering | `JOIN dataset2 ON dataset1.id = dataset2.id` |
| Async execution | Non-blocking query execution for better performance | `future = deeplake.query_async(...)` |

Sources: [python/deeplake/__init__.pyi:543-735]().

## TQL Syntax

TQL queries follow a SQL-like structure, with syntax specifically optimized for ML data access patterns.

### Basic Query Structure

```
SELECT [columns] FROM [dataset_path] 
WHERE [conditions]
ORDER BY [sorting criteria]
LIMIT [number]
```

### Examples of TQL Queries

Vector similarity search:
```sql
SELECT * FROM "s3://embeddings"
ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC
LIMIT 100
```

Text semantic search:
```sql
SELECT * FROM "s3://documents" 
ORDER BY BM25_SIMILARITY(text, 'machine learning') DESC 
LIMIT 10
```

Complex filtering:
```sql
SELECT * FROM "s3://dataset" 
WHERE train_split = 'train' 
AND confidence > 0.9 
AND label IN ('cat', 'dog')
```

Joining datasets:
```sql
SELECT i.image, i.embedding, m.labels, m.metadata 
FROM "s3://images" AS i 
JOIN "s3://metadata" AS m ON i.id = m.image_id 
WHERE m.verified = true
```

Sources: [python/deeplake/__init__.pyi:605-652]().

## TQL Components and Architecture

TQL integrates with Deep Lake's indexing system and query processing to efficiently execute complex queries.

```mermaid
flowchart LR
    subgraph "TQL Query"
        SELECT["SELECT Statement"]
        FROM["FROM Clause"]
        WHERE["WHERE Clause"]
        ORDERBY["ORDER BY Clause"]
        JOIN["JOIN Statement"]
    end
    
    subgraph "Query Functions"
        WHERE --> TextConditions["Text Conditions"]
        WHERE --> ColumnConditions["Column Conditions"]
        ORDERBY --> SimilarityFunctions["Similarity Functions"]
        
        TextConditions --> CONTAINS["CONTAINS()"]
        SimilarityFunctions --> COSINE["COSINE_SIMILARITY()"]
        SimilarityFunctions --> BM25["BM25_SIMILARITY()"]
        SimilarityFunctions --> L2["L2_NORM()"]
        SimilarityFunctions --> MAXSIM["MAXSIM()"]
    end
    
    subgraph "Index Types"
        CONTAINS --> InvertedIndex["Inverted Index"]
        BM25 --> BM25Index["BM25 Index"]
        COSINE & L2 & MAXSIM --> EmbeddingIndex["Embedding Index"]
        
        InvertedIndex & BM25Index --> TextIndexType["TextIndexType"]
        EmbeddingIndex --> Clustered["Clustered Index"]
        EmbeddingIndex --> ClusteredQuantized["Clustered Quantized Index"]
    end
```

Sources: [python/deeplake/types.pyi:54-97](). [python/deeplake/types.pyi:163-207]().

## Built-in Functions

TQL includes several built-in functions optimized for common ML data operations:

### Vector Similarity Functions

- `COSINE_SIMILARITY(column, vector)`: Computes cosine similarity between a column's vectors and a query vector
- `L2_NORM(column, vector)`: Computes Euclidean distance
- `MAXSIM(column, vector)`: Computes maximum similarity for ColPali embeddings

### Text Search Functions

- `BM25_SIMILARITY(column, text)`: Performs semantic text search using the BM25 algorithm
- `CONTAINS(column, text)`: Performs keyword-based search using inverted indexes

Sources: [python/deeplake/__init__.pyi:555-560](). [python/deeplake/types.pyi:175-176]().

## Index Types for TQL Performance

TQL leverages Deep Lake's indexing system for high-performance queries. Creating appropriate indexes can significantly speed up vector and text searches.

### Embedding Indexes

For vector similarity searches, Deep Lake offers two index types:

- **Clustered Index**: The default embedding index that clusters similar vectors to speed up searches
- **Clustered Quantized Index**: Stores a binary quantized representation of embeddings to decrease storage requirements and increase search speed, with a slight accuracy tradeoff

```python
# Creating an embedding column with a quantized index
ds.add_column("embedding", deeplake.types.Embedding(
    768,  # embedding dimension
    index_type=deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized)
))
```

### Text Indexes

For text data, Deep Lake provides two index types:

- **Inverted Index**: Supports keyword lookup with the `CONTAINS` operator
- **BM25 Index**: Implements the BM25 ranking algorithm for semantic search

```python
# Creating a text column with BM25 index
ds.add_column("text", deeplake.types.Text(index_type=deeplake.types.BM25))
```

Sources: [python/deeplake/types.pyi:54-97](). [python/deeplake/types.pyi:163-207](). [python/deeplake/types.pyi:473-506]().

## Using TQL in Deep Lake

TQL is mainly accessed through two functions:

### Synchronous Querying

The `deeplake.query()` function executes TQL queries synchronously:

```python
results = deeplake.query('''
    SELECT * FROM "s3://embeddings" 
    ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC 
    LIMIT 100
''')

# Use results in ML pipeline
dataloader = results.pytorch()
```

### Asynchronous Querying

For improved performance with large datasets, `deeplake.query_async()` executes queries asynchronously:

```python
# Run query without blocking
future = deeplake.query_async('''
    SELECT * FROM "s3://images"
    ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
''')

# Do other work while query runs
prepare_training()

# Get results when needed
results = future.result()
```

TQL async queries can also be used with Python's async/await syntax:

```python
async def search_similar():
    results = await deeplake.query_async('''
        SELECT * FROM "s3://images"
        ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
        LIMIT 100
    ''')
    return results
```

Sources: [python/deeplake/__init__.pyi:543-735]().

## Query Results: DatasetView

TQL queries return a `DatasetView` object, which is a read-only, filtered view of a dataset that can be:

1. Used directly in ML training
2. Further filtered with additional queries
3. Converted to PyTorch/TensorFlow dataloaders
4. Materialized into a new dataset

```python
# Get query results
results = deeplake.query("SELECT * WHERE label = 'cat'")

# Convert to PyTorch dataloader
dataloader = results.pytorch(transform=transform_fn)

# Convert to TensorFlow dataset
tf_dataset = results.tensorflow()
```

Sources: [python/deeplake/__init__.pyi:572-578](). [python/deeplake/_torch.py:11-29](). [python/deeplake/_tensorflow.py:26-44]().

## Extending TQL with Custom Functions

TQL can be extended with custom Python functions through the `register_function` API. For more details, see page [5.2](#5.2).

Basic usage:

```python
import numpy as np
import deeplake

def custom_similarity(vec1, vec2):
    # Custom implementation
    return np.sum(vec1 * vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# Register the function with TQL
deeplake.tql.register_function(custom_similarity)

# Use in a query
results = deeplake.query('''
    SELECT * FROM "s3://my-dataset" 
    ORDER BY custom_similarity(embedding, ARRAY[0.1, 0.2, 0.3]) DESC
''')
```

Sources: [python/deeplake/tql.pyi:13-37]().

## Summary

Tensor Query Language (TQL) provides a powerful, SQL-like interface for searching, filtering, and retrieving data from Deep Lake datasets. It combines familiar SQL syntax with specialized ML capabilities like vector similarity search and semantic text search, making it ideal for AI and ML workflows. TQL queries can be executed both synchronously and asynchronously, with results that integrate seamlessly with PyTorch and TensorFlow training pipelines.

---

# Page: TQL Syntax and Features

# TQL Syntax and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



Tensor Query Language (TQL) is Deep Lake's specialized query language for ML datasets. It provides SQL-like syntax optimized for tensor operations, enabling efficient filtering, vector similarity search, text search, and joining of datasets commonly used in machine learning workflows.

For information about extending TQL with custom functions, see [Custom Functions in TQL](#5.2).

## Overview of TQL

TQL is designed to work seamlessly with Deep Lake's data model, providing:

- SQL-like syntax familiar to data scientists
- Specialized operators for vector and text similarity search
- Support for complex filtering across structured and unstructured data
- Cross-dataset join capabilities
- Synchronous and asynchronous query execution

```mermaid
graph TD
    subgraph "User Query"
        TQLQuery["TQL Query String"]
    end
    
    subgraph "Deep Lake Core"
        TQLQuery --> QueryParser["Query Parser"]
        QueryParser --> QueryPlanner["Query Planner"]
        QueryPlanner --> QueryExecutor["Query Executor"]
        
        QueryExecutor --> VectorOps["Vector Operations"]
        QueryExecutor --> TextOps["Text Operations"]
        QueryExecutor --> FilterOps["Filter Operations"]
        QueryExecutor --> JoinOps["Join Operations"]
    end
    
    subgraph "Data Access Layer"
        VectorOps --> IndexAccess["Index Access"]
        TextOps --> IndexAccess
        FilterOps --> DirectAccess["Direct Data Access"]
        JoinOps --> CrossDatasetAccess["Cross-Dataset Access"]
        
        IndexAccess --> Storage["Storage Layer"]
        DirectAccess --> Storage
        CrossDatasetAccess --> Storage
    end
    
    Storage --> Results["DatasetView Results"]
```

Sources: [python/deeplake/__init__.pyi:543-654]()

## Basic TQL Syntax

TQL follows SQL-like syntax but is specialized for tensor operations. The basic structure is:

```
SELECT <columns> FROM <dataset_path> 
[WHERE <conditions>] 
[ORDER BY <expressions>] 
[LIMIT <n>]
```

### SELECT Statement

TQL supports selecting specific columns or all columns:

```sql
-- Select all columns
SELECT * FROM "s3://my-bucket/dataset"

-- Select specific columns
SELECT image, label, embedding FROM "s3://my-bucket/dataset"
```

### WHERE Clause for Filtering

Filter records with the WHERE clause using standard comparison operators:

| Operator | Description | Example |
|----------|-------------|---------|
| `=`, `!=` | Equality, inequality | `label = 'dog'` |
| `>`, `<`, `>=`, `<=` | Numeric comparisons | `confidence > 0.9` |
| `IN` | Value in list | `category IN ('dog', 'cat')` |
| `AND`, `OR` | Logical operators | `label = 'dog' AND confidence > 0.8` |
| `IS NULL`, `IS NOT NULL` | NULL checks | `metadata IS NOT NULL` |

Example query with filtering:

```sql
SELECT * FROM "s3://dataset" 
WHERE "train_split" = 'train'
AND confidence > 0.9
AND label IN ('cat', 'dog')
```

### LIMIT Clause

Restrict the number of results returned:

```sql
SELECT * FROM "s3://dataset" LIMIT 100
```

Sources: [python/deeplake/__init__.pyi:580-640]()

## Vector Similarity Search

One of TQL's key features is efficient vector similarity search for embedding-based retrieval in ML applications.

### Vector Similarity Functions

TQL provides three main functions for vector similarity:

| Function | Description | Use Case |
|----------|-------------|----------|
| `COSINE_SIMILARITY(col, vector)` | Measures cosine similarity | General purpose similarity search |
| `L2_NORM(col, vector)` | Measures Euclidean distance | Distance-based similarity |
| `MAXSIM(col, vector)` | For ColPali embeddings | Specialized embeddings |

### Vector Search Examples

Finding the most similar embeddings to a query vector:

```sql
-- Find similar embeddings using cosine similarity
SELECT * FROM "s3://embeddings"
ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC
LIMIT 100

-- Find embeddings with minimal distance
SELECT * FROM "s3://embeddings"
ORDER BY L2_NORM(vector, ARRAY[0.1, 0.2, 0.3]) ASC
LIMIT 100
```

```mermaid
sequenceDiagram
    participant User
    participant TQL as "TQL Engine"
    participant Index as "Vector Index"
    participant Storage as "Storage Layer"
    
    User->>TQL: SELECT * ORDER BY COSINE_SIMILARITY(vector, [0.1,0.2,0.3])
    TQL->>Index: Query vector index for similarity
    alt Index exists
        Index->>Index: Compute similarities efficiently with index
        Index->>TQL: Return ordered candidates
    else No index
        TQL->>Storage: Fetch all vectors
        Storage->>TQL: Return vectors
        TQL->>TQL: Compute similarities for all vectors
    end
    TQL->>User: Return ordered results
```

Sources: [python/deeplake/__init__.pyi:609-620](), [python/deeplake/types.pyi:578-615]()

## Text Search Capabilities

TQL supports powerful text search through specialized functions and indexes.

### Text Search Functions

| Function | Description | Use Case |
|----------|-------------|----------|
| `BM25_SIMILARITY(col, text)` | Ranks results using BM25 algorithm | Semantic search |
| `CONTAINS(col, keyword)` | Filters for containing specific text | Keyword filtering |

### Text Index Types

For optimal text search performance, columns can be indexed with:

| Index Type | Function | Description |
|------------|----------|-------------|
| `BM25` | `BM25_SIMILARITY` | Text relevance ranking |
| `Inverted` | `CONTAINS` | Keyword lookup |

### Text Search Examples

```sql
-- Semantic search with BM25
SELECT * FROM "s3://documents"
ORDER BY BM25_SIMILARITY(text, 'machine learning') DESC
LIMIT 10

-- Keyword filtering
SELECT * FROM "s3://documents" 
WHERE CONTAINS(text, 'neural network')
```

Sources: [python/deeplake/types.pyi:163-207](), [python/deeplake/__init__.pyi:623-630]()

## Advanced Queries

### Joins Across Datasets

TQL allows joining data across multiple datasets:

```sql
-- Join images with their metadata
SELECT i.image, i.embedding, m.labels, m.metadata
FROM "s3://images" AS i
JOIN "s3://metadata" AS m ON i.id = m.image_id
WHERE m.verified = true
```

### Sorting with ORDER BY

Results can be sorted using single or multiple criteria:

```sql
-- Sort by single column
SELECT * FROM "s3://dataset" ORDER BY confidence DESC

-- Sort by multiple columns
SELECT * FROM "s3://dataset" 
ORDER BY confidence DESC, timestamp ASC
```

Sources: [python/deeplake/__init__.pyi:646-652]()

## Query Execution

TQL queries can be executed synchronously or asynchronously.

### Synchronous Queries

For immediate results, use `deeplake.query()`:

```python
results = deeplake.query('''
    SELECT * FROM "s3://dataset" 
    WHERE label = 'dog'
    ORDER BY confidence DESC
''')
```

### Asynchronous Queries

For non-blocking operation, use `deeplake.query_async()`:

```python
# Start query without blocking
future = deeplake.query_async('''
    SELECT * FROM "s3://dataset" 
    WHERE label = 'dog'
    ORDER BY confidence DESC
''')

# Do other work while query runs
prepare_training()

# Get results when needed
results = future.result()
```

You can also use the async/await syntax:

```python
async def search_data():
    results = await deeplake.query_async(
        "SELECT * FROM 's3://dataset' WHERE label = 'dog'"
    )
    return results
```

```mermaid
graph TD
    subgraph "Synchronous Query"
        Query["deeplake.query()"] --> Execute["Execute TQL"]
        Execute --> WaitResults["Wait for Results"]
        WaitResults --> ReturnResults["Return DatasetView"]
    end
    
    subgraph "Asynchronous Query"
        QueryAsync["deeplake.query_async()"] --> Future["Create Future"]
        Future --> AsyncExecute["Execute TQL in Background"]
        AsyncExecute -.- ReturnFuture["Return Future Immediately"]
        
        subgraph "Later"
            GetResult["future.result()"] --> CheckComplete["Check if Complete"]
            CheckComplete --> |"If not complete"| Wait["Wait for Completion"]
            Wait --> ReturnAsyncResults["Return DatasetView"]
            CheckComplete --> |"If complete"| ReturnAsyncResults
        end
    end
```

Sources: [python/deeplake/__init__.pyi:656-733](), [python/deeplake/__init__.pyi:147-275]()

## Working with Query Results

A TQL query returns a `DatasetView` object that can be used in various ways:

### Direct Access

```python
# Iterate through results
for item in results:
    process_item(item)

# Access specific items
first_item = results[0]
batch = results[0:32]
```

### Converting to ML Framework Dataloaders

For PyTorch:
```python
# Create PyTorch dataloader
dataloader = results.pytorch()

# With transformation
dataloader = results.pytorch(transform=my_transform_function)
```

For TensorFlow:
```python
# Create TensorFlow dataset
tf_dataset = results.tensorflow()
```

### Further Filtering

Results can be further filtered:

```python
# Filter the already filtered results
refined_results = results.query("SELECT * WHERE confidence > 0.95")
```

Sources: [python/deeplake/__init__.pyi:160-187](), [python/deeplake/_torch.py:11-29](), [python/deeplake/_tensorflow.py:14-44]()

## Performance Optimization

### Column Indexing

Creating appropriate indexes is crucial for TQL performance, particularly for vector and text operations:

```python
# Create a BM25 text index
ds["description"].create_index(deeplake.types.TextIndex(deeplake.types.BM25))

# Create a clustered vector index
ds["embedding"].create_index(deeplake.types.EmbeddingIndex(deeplake.types.Clustered))

# Create a quantized vector index for faster (slightly less accurate) search
ds["embedding"].create_index(deeplake.types.EmbeddingIndex(deeplake.types.ClusteredQuantized))
```

### Index Types for Vector Search

| Index Type | Description | Trade-offs |
|------------|-------------|------------|
| `Clustered` | Clusters embeddings for faster search | Default, good balance of speed and accuracy |
| `ClusteredQuantized` | Uses binary quantization | Faster search, slightly reduced accuracy |

### Index Types for Text Search

| Index Type | Description | Used With Function |
|------------|-------------|-------------------|
| `Inverted` | Supports keyword lookup | `CONTAINS()` |
| `BM25` | Text relevance ranking | `BM25_SIMILARITY()` |

Sources: [python/deeplake/types.pyi:54-97](), [python/deeplake/types.pyi:163-207]()

## Best Practices

### Query Optimization

- **Use specific columns** in SELECT instead of `*` when possible
- **Add indexes** to columns frequently used in WHERE, ORDER BY, or JOIN
- **Use LIMIT** to restrict result size when working with large datasets
- **Use async queries** for background processing of large datasets

### Data Organization

- **Structure datasets** with similarity search in mind
- **Create embeddings** for unstructured data like images or text
- **Use appropriate indexes** based on query patterns

Sources: [python/deeplake/__init__.pyi:543-733]()

---

# Page: Custom Functions in TQL

# Custom Functions in TQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document explains how to create, register, and use custom Python functions within Deep Lake's Tensor Query Language (TQL) queries. TQL is Deep Lake's query language for filtering, sorting, and retrieving data from datasets. While TQL comes with several built-in functions like `COSINE_SIMILARITY` and `BM25_SIMILARITY`, you can extend its capabilities by creating your own custom functions.

For information about general TQL syntax and features, see [TQL Syntax and Features](#5.1).

## Overview of Custom Functions

Custom functions in TQL allow you to extend the query language with your own Python functions. These functions can be used for specialized data filtering, transformation, and analysis directly within TQL queries.

```mermaid
flowchart LR
    User["User"] --"Creates"---> PyFunc["Python Function"]
    PyFunc --"register_function()"---> TQLRegistry["TQL Function Registry"]
    User --"Writes"---> Query["TQL Query"]
    Query --"Uses"---> CustomFunc["Custom Function"]
    TQLRegistry --"Provides"---> CustomFunc
    Query --"Executes on"---> Dataset["Deep Lake Dataset"]
    Dataset --"Returns"---> Results["Filtered Results"]
    Results --"Used by"---> User
```

Custom functions provide several benefits:
- Implement specialized filtering logic for your dataset
- Create domain-specific transformations
- Reuse complex operations across multiple queries
- Extend TQL's capabilities with your Python code

Sources: [python/deeplake/tql.pyi:13-37]()

## Registering Custom Functions

To make a Python function available in TQL, you need to register it using the `register_function` function from the `deeplake.tql` module.

```python
import deeplake
import numpy as np

# Define a custom function
def next_number(a):
    return a + 1

# Register the function with TQL
deeplake.tql.register_function(next_number)

# Use the custom function in a query
results = ds.query("SELECT * WHERE next_number(column_name) > 10")
```

### Requirements for Custom Functions

For a function to work correctly with TQL, it must:

1. Accept numpy arrays as input arguments
2. Return numpy arrays as output
3. Handle vectorized operations (for better performance)

Sources: [python/deeplake/tql.pyi:13-37]()

## How Custom Functions Work

When TQL executes a query containing a custom function, the following process occurs:

```mermaid
flowchart TB
    subgraph "TQL Query Execution"
        Query["SELECT * WHERE custom_func(column) > threshold"]
        
        subgraph "Data Processing"
            direction LR
            ColumnData["Column Data\n(numpy array)"] --> CustomFunc["Custom Python Function"]
            CustomFunc --> ProcessedData["Processed Data\n(numpy array)"]
            ProcessedData --> Condition["> threshold"]
            Condition --> FilteredRows["Matching Rows"]
        end
        
        Query -- "Extracts column data" --> ColumnData
        FilteredRows -- "Returns" --> ResultView["Filtered Dataset View"]
    end
```

1. The TQL parser identifies the custom function call in the query
2. The function is retrieved from the registry
3. The appropriate column data is loaded and passed to the function as numpy arrays
4. The function processes the data and returns numpy arrays
5. The results are used in the query's filtering or ordering logic
6. A filtered dataset view is returned

Sources: [python/deeplake/tql.pyi:13-37](), [python/deeplake/__init__.pyi:543-654]()

## Example Use Cases

### Numeric Data Processing

```python
# Register a function to normalize values
def normalize(arr):
    return (arr - np.mean(arr)) / np.std(arr)

deeplake.tql.register_function(normalize)

# Use in a query to find outlier values
normalized_data = ds.query("SELECT * WHERE normalize(values) > 1.5")
```

### Text Processing

```python
# Register a function to check text length 
def text_length(arr):
    return np.array([len(str(s)) for s in arr])

deeplake.tql.register_function(text_length)

# Use in a query to find long descriptions
long_texts = ds.query("SELECT * WHERE text_length(description) > 100")
```

### Custom Filtering Logic

```python
# Register a complex filtering function
def is_valid_image(arr):
    # Check if image has enough non-zero pixels
    return np.sum(arr > 0, axis=(1, 2, 3)) > 1000

deeplake.tql.register_function(is_valid_image)

# Use in a query to find valid images
valid_images = ds.query("SELECT * WHERE is_valid_image(images)")
```

Sources: [python/deeplake/tql.pyi:13-37](), [python/deeplake/__init__.pyi:543-654]()

## TQL Integration Architecture

Custom functions extend TQL's capabilities within the larger Deep Lake architecture:

```mermaid
flowchart TD
    User["User Application"] --"Uses"---> DeepLake["Deep Lake"]
    
    subgraph "Deep Lake Core Components"
        Dataset["Dataset API"] --- TQL["Tensor Query Language"]
        Dataset --- Storage["Storage Layer"]
        Dataset --- Indexing["Vector & Text Indexing"]
    end
    
    subgraph "TQL Components"
        direction LR
        TQLQuery["Query Execution"] --- BuiltIn["Built-in Functions"]
        TQLQuery --- Custom["Custom Functions"]
        Register["register_function()"] --"Registers"---> Custom
    end
    
    PythonFunc["User-defined\nPython Functions"] --"Passed to"---> Register
    
    TQL --"Uses"---> TQLQuery
    TQLQuery --"Returns"---> DatasetView["Dataset View"]
    DatasetView --"Used by"---> User
```

Sources: [python/deeplake/__init__.pyi:9-145](), [python/deeplake/tql.pyi:9-11]()

## Built-in vs. Custom Functions

Below is a comparison of built-in TQL functions and examples of custom functions:

| Built-in TQL Functions | Example Custom Functions |
|------------------------|--------------------------|
| COSINE_SIMILARITY | normalize_vector |
| BM25_SIMILARITY | text_sentiment_score |
| CONTAINS | word_count |
| EUCLIDEAN_DISTANCE | custom_distance_metric |
| MAXSIM | image_brightness |

Sources: [python/deeplake/__init__.pyi:543-654]()

## Best Practices

When creating custom functions for TQL, follow these best practices:

1. **Use vectorized operations**: Leverage numpy's vectorized operations rather than loops for better performance.
   ```python
   # Good - vectorized
   def good_func(arr):
       return arr * 2 + 1
   
   # Avoid - using loops
   def slow_func(arr):
       result = np.zeros_like(arr)
       for i in range(len(arr)):
           result[i] = arr[i] * 2 + 1
       return result
   ```

2. **Keep functions simple**: Complex logic may significantly slow down query execution.

3. **Handle edge cases**: Ensure your function handles null values or unexpected inputs gracefully.
   ```python
   def safe_division(arr, divisor):
       # Handle division by zero
       return np.divide(arr, divisor, out=np.zeros_like(arr), where=divisor!=0)
   ```

4. **Document your functions**: Provide clear documentation for what your functions do.

Sources: [python/deeplake/tql.pyi:13-37]()

## Limitations and Considerations

- Custom functions run in Python, so they may be slower than built-in functions that are optimized at a lower level.
- Functions must be registered before they can be used in queries, and need to be registered in each session.
- The registered functions should be designed to handle vectorized operations efficiently for large datasets.
- Input and output data types must be compatible with numpy arrays.

Sources: [python/deeplake/tql.pyi:13-37]()

## Using Custom Functions with Other TQL Features

Custom functions can be combined with other TQL features:

```python
# Using a custom function in WHERE clause
results = ds.query("SELECT * WHERE custom_func(column_a) > 10")

# Using a custom function in ORDER BY clause
results = ds.query("SELECT * ORDER BY custom_score(column_b) DESC LIMIT 100")

# Combining custom and built-in functions
results = ds.query("""
    SELECT * 
    WHERE custom_func(column_a) > 10 
    ORDER BY COSINE_SIMILARITY(embedding, ARRAY[0.1, 0.2, 0.3]) 
    LIMIT 50
""")

# Using with JOINs
results = ds.query("""
    SELECT a.text, b.image
    FROM dataset_a AS a
    JOIN dataset_b AS b ON a.id = b.id
    WHERE custom_filter(a.text) AND custom_score(b.image) > 0.5
""")
```

Sources: [python/deeplake/__init__.pyi:543-734]()

## Summary

Custom functions in TQL provide a powerful way to extend Deep Lake's query capabilities with your own Python code. By registering your functions with `deeplake.tql.register_function()`, you can use them directly in TQL queries, allowing for specialized data filtering and transformation operations. This mechanism bridges the flexibility of Python with the structured query capabilities of TQL, enhancing Deep Lake's utility for AI and ML workflows.

Sources: [python/deeplake/tql.pyi:13-37](), [python/deeplake/__init__.pyi:543-654]()

---

# Page: Deep Learning Integrations

# Deep Learning Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents how Deep Lake integrates with deep learning frameworks and tools to facilitate model training workflows. We cover the built-in dataloaders for popular frameworks and integrations with auxiliary ML tools that enhance development efficiency.

For information about using Deep Lake as a vector store for LLM applications, see [Vector Store Capabilities](#4).

## Integration Architecture Overview

Deep Lake provides seamless connections between your data and various deep learning frameworks through specialized adapter classes and dataloaders.

### Deep Learning Framework Integrations

```mermaid
graph TD
    DS["deeplake.Dataset"] --> |"Feeds data to"| DL["Deep Learning Integrations"]
    
    DL --> PT["PyTorch Integration"]
    DL --> TF["TensorFlow Integration"]
    DL --> CV["Computer Vision Tools"]
    DL --> EXP["Experiment Tracking"]
    
    PT --> PTD["deeplake.pytorch.DataLoader"]
    TF --> TFD["deeplake.tensorflow.DataLoader"]
    
    CV --> MMD["deeplake.integrations.mmdetection"]
    CV --> MMS["deeplake.integrations.mmsegmentation"]
    
    EXP --> WB["deeplake.integrations.wandb"]
```

Sources: [README.md:43-49]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Dataset as "deeplake.Dataset"
    participant DL as "Framework DataLoader"
    participant Model as "ML Framework Model"
    participant Track as "Experiment Tracker"
    
    User->>Dataset: "1. Load data from cloud/local storage"
    User->>DL: "2. Initialize DataLoader with Dataset"
    activate DL
    DL->>Dataset: "3. Request batch"
    Dataset-->>DL: "4. Return tensors"
    DL-->>Model: "5. Feed tensors to model"
    Model->>Model: "6. Training step"
    Model->>Track: "7. Log metrics"
    Track->>Dataset: "8. Track dataset version"
    deactivate DL
    User->>Model: "9. Evaluate & save model"
```

Sources: [README.md:83-85]()

## PyTorch Integration

Deep Lake provides a custom PyTorch DataLoader that efficiently streams data from Deep Lake datasets directly into PyTorch models with minimal code.

### PyTorch DataLoader

The PyTorch integration transforms Deep Lake tensors into PyTorch tensors while handling batching, shuffling, and multiprocessing automatically.

```python
# Example usage
import deeplake
from deeplake.pytorch import DataLoader

# Load dataset
ds = deeplake.load('hub://activeloop/mnist-train')

# Create DataLoader
dataloader = DataLoader(
    ds,
    batch_size=64,
    shuffle=True,
    num_workers=4
)

# Use in training loop
for batch in dataloader:
    inputs = batch['images']
    labels = batch['labels']
    # Forward pass, loss calculation, etc.
```

### Key Features

- Lazy loading of data from cloud storage
- Automatic conversion from Deep Lake tensors to PyTorch tensors
- Support for batching, shuffling, and multi-processing
- Optimized performance for training deep learning models

Sources: [README.md:43-45]()

## TensorFlow Integration

Similar to PyTorch, Deep Lake provides a TensorFlow DataLoader for integrating with TensorFlow models.

### TensorFlow DataLoader

The TensorFlow DataLoader converts Deep Lake tensors to TensorFlow tensors and integrates with TensorFlow's data pipeline.

```python
# Example usage
import deeplake
from deeplake.tensorflow import DataLoader

# Load dataset
ds = deeplake.load('hub://activeloop/mnist-train')

# Create DataLoader
dataloader = DataLoader(
    ds,
    batch_size=64,
    shuffle=True
)

# Use in training loop
for batch in dataloader:
    inputs = batch['images']
    labels = batch['labels']
    # TensorFlow training code
```

### Key Features

- Conversion from Deep Lake tensors to TensorFlow tensors
- Support for TensorFlow's data pipeline optimizations
- Integration with TensorFlow's training APIs

Sources: [README.md:43-45]()

## Computer Vision Framework Integrations

Deep Lake integrates with popular computer vision frameworks to streamline training of specialized models.

### MMDetection Integration

MMDetection is an open-source object detection toolbox based on PyTorch. Deep Lake provides adapters that convert Deep Lake datasets to a format compatible with MMDetection.

```python
# Example usage
import deeplake
from deeplake.integrations.mmdet import DeepLakeDataset

# Load dataset
ds = deeplake.load('hub://activeloop/coco-train')

# Create MMDetection dataset
mmdet_dataset = DeepLakeDataset(
    ds,
    classes=ds.info.class_names,
    # Additional MMDetection configuration
)

# Use in MMDetection training config
```

### MMSegmentation Integration

MMSegmentation is a semantic segmentation toolbox. Deep Lake's integration enables using Deep Lake datasets with MMSegmentation models.

```python
# Example usage
import deeplake
from deeplake.integrations.mmseg import DeepLakeDataset

# Load dataset
ds = deeplake.load('hub://activeloop/cityscapes')

# Create MMSegmentation dataset
mmseg_dataset = DeepLakeDataset(
    ds,
    # MMSegmentation configuration
)

# Use in MMSegmentation training config
```

Sources: [README.md:48]()

## Weights & Biases Integration

Deep Lake integrates with Weights & Biases (W&B) for experiment tracking, allowing users to track dataset versions, model performance, and other metrics during training.

```mermaid
graph TD
    DS["deeplake.Dataset"] --> |"Dataset version"| LOG["deeplake.integrations.wandb.log_dataset()"]
    LOG --> WB["Weights & Biases Project"]
    
    DL["Deep Learning Training"] --> |"Model metrics"| WB
    
    WB --> VIZ["Visualizations"]
    WB --> EXP["Experiment Tracking"]
    WB --> ART["Model Artifacts"]
    
    VIZ & EXP & ART --> |"Associates with"| DS
```

### Usage Pattern

```python
# Example usage
import deeplake
import wandb
from deeplake.integrations.wandb import log_dataset

# Initialize W&B
wandb.init(project="my-project")

# Load dataset
ds = deeplake.load('hub://activeloop/mnist-train')

# Log dataset to W&B
log_dataset(ds, name="mnist-dataset")

# Train model and log metrics
# ...

# Close W&B
wandb.finish()
```

### Key Benefits

- Dataset versioning and lineage tracking
- Visualization of dataset samples in W&B dashboard
- Performance metrics logging alongside dataset information
- Reproducibility through exact dataset version tracking

Sources: [README.md:48]()

## Optimizing Deep Learning Workflows with Deep Lake

When using Deep Lake for deep learning, consider these optimization strategies:

### Data Preparation and Loading

| Strategy | Description |
|----------|-------------|
| Cloud Storage | Store large datasets in cloud storage (S3, GCS, Azure) and stream during training |
| Lazy Loading | Deep Lake loads data only when needed, reducing memory usage |
| Compression | Store images, audio, and videos in native compression formats |
| Caching | Cache frequently accessed data to improve performance |

### Training Optimization

| Strategy | Description |
|----------|-------------|
| Shuffling | Use built-in shuffling in dataloaders for better training convergence |
| Multi-processing | Set appropriate `num_workers` based on CPU cores available |
| Dataset Versioning | Track dataset changes during model development |
| Sample Filtering | Use Tensor Query Language (TQL) to train on dataset subsets |

Sources: [README.md:30-58]()

## Common Use Cases

| Use Case | Deep Lake Integration |
|----------|------------------------|
| Image Classification | PyTorch/TensorFlow dataloaders with image data |
| Object Detection | MMDetection integration with bounding box annotations |
| Semantic Segmentation | MMSegmentation integration with mask annotations |
| Fine-tuning Models | Dataloader with dataset filtering using TQL |
| Experiment Tracking | W&B integration for tracking model performance |

Sources: [README.md:82-85]()

## Conclusion

Deep Lake's integrations with deep learning frameworks provide a seamless way to use datasets in modern machine learning workflows. These integrations help streamline the process of training models with large datasets and tracking experiments.

For more detailed information on specific integrations, refer to the following pages:
- [PyTorch and TensorFlow Dataloaders](#6.1)
- [Integration with Other ML Tools](#6.2)

---

# Page: PyTorch and TensorFlow Dataloaders

# PyTorch and TensorFlow Dataloaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details how Deep Lake integrates with PyTorch and TensorFlow through specialized dataloader implementations. These dataloaders enable efficient streaming of data from Deep Lake datasets directly into deep learning models during training and evaluation, providing a seamless bridge between Deep Lake's storage format and popular machine learning frameworks.

For information about integrations with other machine learning tools such as Weights & Biases, MMDetection, and MMSegmentation, see [Integration with Other ML Tools](#6.2).

## Overview of Deep Lake Dataloaders

Deep Lake provides optimized dataloaders for both PyTorch and TensorFlow that offer high-performance data streaming from any supported storage backend (local, cloud, in-memory) directly to training pipelines. These dataloaders handle the complexities of data loading, allowing users to focus on model development.

```mermaid
flowchart TD
    subgraph "Deep Lake Dataset"
        Tensors["Tensors/Columns"]
        Meta["Metadata"]
    end
    
    subgraph "Dataloader Layer"
        PyLoader["deeplake.pytorch()"]
        TFLoader["deeplake.tensorflow()"]
    end
    
    subgraph "Training Frameworks"
        PyTorch["PyTorch Model"]
        TensorFlow["TensorFlow Model"]
    end
    
    Tensors --> PyLoader
    Tensors --> TFLoader
    Meta --> PyLoader
    Meta --> TFLoader
    
    PyLoader --> PyTorch
    TFLoader --> TensorFlow
```

Sources: README.md

## Common Dataloader Features

Both PyTorch and TensorFlow dataloaders in Deep Lake share key functionality:

| Feature | Description |
|---------|-------------|
| Lazy Loading | Data is loaded only when needed, reducing memory usage |
| Multi-Cloud Support | Stream directly from S3, GCP, Azure, local storage or in-memory |
| Native Compression | Work directly with compressed formats (images, audio, video) |
| Batching & Shuffling | Automatic handling of data batching with configurable sizes |
| Tensor Transformations | Apply transformations during loading |
| TQL Integration | Filter datasets using Tensor Query Language |

```mermaid
flowchart TD
    DS["Deep Lake Dataset"] --> DL["Dataloader"]
    
    subgraph "Streaming Pipeline"
        DL --> Chunk["Chunk Loader"]
        Chunk --> Decompress["Format Decompression"]
        Decompress --> Transform["Data Transforms"]
        Transform --> Batch["Batch Assembly"]
        Batch --> Convert["Format Conversion"]
    end
    
    Convert -->|"PyTorch Tensors"| PyModel["PyTorch Model"]
    Convert -->|"TensorFlow Tensors"| TFModel["TensorFlow Model"]
```

Sources: README.md

## PyTorch Dataloader Implementation

The Deep Lake PyTorch dataloader implements the PyTorch `Dataset` and `DataLoader` interfaces, allowing seamless integration with PyTorch training pipelines.

### Key Components

1. **Dataset Class Interface**: Implements required PyTorch dataset methods:
   - `__getitem__()` for indexing access
   - `__len__()` for dataset size

2. **Data Conversion**: Automatic conversion between Deep Lake tensors and PyTorch tensors

3. **Worker Management**: Multi-process data loading with configurable worker count

4. **Memory Management**: Stream data directly from storage with minimal memory overhead

### Basic Usage

```python
import deeplake
from torch.utils.data import DataLoader

# Load a Deep Lake dataset
ds = deeplake.load('path/to/dataset')

# Method 1: Using .pytorch() method
train_loader = ds.pytorch(
    batch_size=32,
    shuffle=True,
    num_workers=4,
    transform={'images': my_transform}
)

# Method 2: With standard PyTorch DataLoader
pytorch_dataset = ds.pytorch()
train_loader = DataLoader(
    pytorch_dataset,
    batch_size=32,
    shuffle=True,
    num_workers=4
)
```

Sources: README.md

## TensorFlow Dataloader Implementation

The Deep Lake TensorFlow dataloader interfaces with TensorFlow's `tf.data` API, creating a data pipeline that integrates smoothly with TensorFlow models.

### Key Components

1. **TensorFlow Dataset Compatibility**: Implements required TensorFlow dataset functionality:
   - Iterator protocol
   - Batch processing
   - Prefetching capabilities

2. **Data Conversion**: Automatic conversion between Deep Lake tensors and TensorFlow tensors

3. **Pipeline Optimization**: Built-in optimization for efficient data streaming

4. **Resource Management**: Efficient memory utilization during training

### Basic Usage

```python
import deeplake
import tensorflow as tf

# Load a Deep Lake dataset
ds = deeplake.load('path/to/dataset')

# Create a TensorFlow dataset
tf_dataset = ds.tensorflow(
    batch_size=32,
    shuffle=True,
    tensors=['images', 'labels'],
    transform={'images': my_transform}
)

# Use with TensorFlow training loop
model = tf.keras.models.Sequential([...])
model.fit(tf_dataset, epochs=10)
```

Sources: README.md

## Dataloader Architecture

The diagram below illustrates how Deep Lake dataloaders integrate with the framework-specific data pipeline components:

```mermaid
flowchart TD
    DS["Deep Lake Dataset"] --> Query["TQL Query/Filter"]
    Query --> Select["Tensor Selection"]
    
    subgraph "PyTorch Pipeline"
        Select --> PyDS["PyTorch Dataset Adapter"]
        PyDS --> PyWorkers["Worker Processes"]
        PyWorkers --> PyBatch["Batch Collation"]
        PyBatch --> PyTensors["PyTorch Tensors"]
    end
    
    subgraph "TensorFlow Pipeline"
        Select --> TFDS["TensorFlow Dataset Creator"]
        TFDS --> TFPipeline["tf.data Pipeline"]
        TFPipeline --> TFBatch["Batch Processing"]
        TFBatch --> TFTensors["TensorFlow Tensors"]
    end
    
    PyTensors --> PyModel["PyTorch Model"]
    TFTensors --> TFModel["TensorFlow Model"]
```

Sources: README.md

## Performance Optimization

Both dataloaders include several performance optimization features:

| Optimization | Description |
|--------------|-------------|
| Prefetching | Load next batch while processing current batch |
| Caching | Cache frequently accessed data in memory |
| Parallelization | Utilize multiple CPU cores for data loading |
| Chunk-based loading | Load data in optimized chunks |
| Stream decompression | Decompress data on-the-fly |

### Performance Configuration

```python
# PyTorch performance optimizations
pytorch_dataloader = ds.pytorch(
    batch_size=32,
    num_workers=8,  # Parallel workers
    prefetch_factor=2,  # Prefetch batches per worker
    persistent_workers=True,  # Keep workers alive between epochs
    pin_memory=True  # Pin memory for faster GPU transfer
)

# TensorFlow performance optimizations
tf_dataset = ds.tensorflow(
    batch_size=32,
    shuffle=True,
    shuffle_buffer_size=1000,  # Buffer size for better shuffling
    prefetch=tf.data.AUTOTUNE  # Automatic prefetch tuning
)
```

Sources: README.md

## Advanced Features

Beyond basic data loading, Deep Lake dataloaders offer several advanced capabilities:

### Custom Transformations

Apply custom transformations to tensor data during loading:

```python
# PyTorch example with transforms
train_loader = ds.pytorch(
    transform={
        'images': transforms.Compose([
            transforms.Normalize((0.5,), (0.5,)),
            transforms.RandomHorizontalFlip()
        ])
    }
)

# TensorFlow example with transforms
def preprocess(image):
    image = tf.image.random_flip_left_right(image)
    image = (image - 127.5) / 127.5
    return image

tf_dataset = ds.tensorflow(
    transform={'images': preprocess}
)
```

### Filtering with TQL

Use Tensor Query Language to filter datasets before loading:

```python
# Filter dataset using TQL before creating dataloader
filtered_view = ds.filter('labels == 1')
train_loader = filtered_view.pytorch(batch_size=32)
```

### Handling Different Tensor Types

Both dataloaders can handle various data types supported by Deep Lake:

```python
# Dataset with multiple tensor types
ds = deeplake.load('path/to/dataset')  # Contains images, text, embeddings

# Select specific tensors for training
train_loader = ds.pytorch(
    tensors=['images', 'embeddings', 'labels'],
    batch_size=32
)
```

Sources: README.md

## Integration with Deep Learning Workflows

```mermaid
flowchart LR
    subgraph "Data Source"
        Raw["Raw Data"]
    end
    
    subgraph "Deep Lake"
        DS["Deep Lake Dataset"]
        VControl["Version Control"]
    end
    
    subgraph "Training Pipeline"
        DL["Dataloaders"]
        Model["ML Model"]
        Metrics["Training Metrics"]
    end
    
    subgraph "Integrations"
        WandB["Weights & Biases"]
    end
    
    Raw --> DS
    DS --> VControl
    DS --> DL
    DL --> Model
    Model --> Metrics
    Metrics --> WandB
    WandB --> VControl
```

Sources: README.md

## Conclusion

Deep Lake's dataloaders for PyTorch and TensorFlow provide a high-performance bridge between Deep Lake's specialized storage format and popular deep learning frameworks. They handle complex data loading tasks while offering optimized performance and advanced features that simplify the development of machine learning pipelines. The dataloaders maintain the key benefits of Deep Lake - efficient cloud storage access, compression, and version control - while integrating seamlessly with each framework's native data pipeline APIs.

---

# Page: Integration with Other ML Tools

# Integration with Other ML Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how Deep Lake integrates with various machine learning (ML) tools beyond the core PyTorch and TensorFlow framework integrations. These integrations enhance the capabilities of Deep Lake for specific ML workflows such as experiment tracking, object detection, and semantic segmentation.

For information about PyTorch and TensorFlow dataloader integrations, see [PyTorch and TensorFlow Dataloaders](#6.1). For details on LLM-specific integrations, see [Integration with LLM Tools](#4.2).

## Overview of ML Tool Integrations

Deep Lake provides integrations with several popular ML tools to facilitate different aspects of the machine learning workflow:

1. **Weights & Biases (W&B)** - For experiment tracking and data lineage
2. **MMDetection** - For training object detection models
3. **MMSegmentation** - For training semantic segmentation models

These integrations extend Deep Lake's capabilities beyond basic data storage and retrieval, enabling more sophisticated ML workflows while maintaining the benefits of Deep Lake's optimized storage format.

## Integration Architecture

### Deep Lake ML Tool Integration Architecture

```mermaid
flowchart LR
    subgraph "Deep Lake Dataset"
        DeepLakeData["Dataset"]
        Tensors["Tensors/Columns"]
        DatasetMeta["Dataset Metadata"]
        VersionControl["Version Control"]
    end

    subgraph "ML Tool Integrations"
        WandB["Weights & Biases"]
        MMDet["MMDetection"]
        MMSeg["MMSegmentation"]
    end

    subgraph "Training Pipeline"
        DataPrep["Data Preparation"]
        ModelTraining["Model Training"]
        Evaluation["Evaluation"]
    end

    DeepLakeData --> Tensors
    DeepLakeData --> DatasetMeta
    DeepLakeData --> VersionControl

    DeepLakeData --> WandB
    DeepLakeData --> MMDet
    DeepLakeData --> MMSeg

    WandB <--> ModelTraining
    MMDet --> ModelTraining
    MMSeg --> ModelTraining

    DataPrep --> DeepLakeData
    ModelTraining --> Evaluation
    WandB <--> Evaluation
```

Sources: README.md:47-49

## Weights & Biases Integration

[Weights & Biases](https://wandb.ai/) is a popular tool for experiment tracking, model visualization, and dataset versioning in machine learning workflows. Deep Lake's integration with W&B enables tracking dataset versions and changes alongside model training metrics.

### Key Features

- **Data lineage tracking**: Record which dataset version was used for each model training run
- **Dataset visualization**: Visualize dataset samples directly in the W&B interface
- **Metadata logging**: Log dataset metadata and statistics with W&B runs

### Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant DeepLake as "Deep Lake Dataset"
    participant WandB as "Weights & Biases"
    participant Model as "ML Model"
    
    User->>DeepLake: Create/Load dataset
    User->>WandB: Initialize W&B run
    User->>DeepLake: Train/validation split
    DeepLake->>WandB: Log dataset metadata
    User->>Model: Train model with dataset
    Model->>WandB: Log training metrics
    Model->>DeepLake: Save model outputs
    DeepLake->>WandB: Log data versioning info
    WandB->>User: Visualize combined model & data metrics
```

Sources: README.md:47-49

## MMDetection Integration

[MMDetection](https://github.com/open-mmlab/mmdetection) is an open-source object detection toolbox based on PyTorch. Deep Lake provides integration with MMDetection to facilitate training object detection models on Deep Lake datasets.

### Key Features

- **Custom dataset format compatibility**: Use Deep Lake datasets directly with MMDetection models
- **Streaming from cloud storage**: Train object detection models without downloading full datasets
- **Version control**: Train on specific dataset versions to ensure reproducibility

### Integration Architecture

```mermaid
flowchart LR
    subgraph "Deep Lake"
        Dataset["Deep Lake Dataset"]
        BBoxes["Bounding Box Tensors"]
        Images["Image Tensors"]
        Classes["Class Tensors"]
    end

    subgraph "MMDetection"
        DataLoader["MMDetection DataLoader"]
        Models["Detection Models"]
        subgraph "Model Types"
            FasterRCNN["Faster R-CNN"]
            YOLO["YOLO"]
            RetinaNet["RetinaNet"]
        end
    end

    Dataset --> BBoxes
    Dataset --> Images
    Dataset --> Classes
    
    Dataset --> DataLoader
    DataLoader --> Models
    Models --> FasterRCNN
    Models --> YOLO
    Models --> RetinaNet
```

Sources: README.md:47-49

## MMSegmentation Integration

[MMSegmentation](https://github.com/open-mmlab/mmsegmentation) is an open-source semantic segmentation toolbox based on PyTorch. Deep Lake's integration enables using Deep Lake datasets for training segmentation models.

### Key Features

- **Mask format compatibility**: Seamlessly use Deep Lake's segmentation mask tensors with MMSegmentation
- **Efficient data loading**: Stream segmentation masks and images from cloud storage during training
- **Versioned datasets**: Train on specific dataset versions to ensure reproducibility

### Integration Architecture

```mermaid
flowchart LR
    subgraph "Deep Lake"
        Dataset["Deep Lake Dataset"]
        Masks["Segmentation Mask Tensors"]
        Images["Image Tensors"]
        Classes["Class Tensors"]
    end

    subgraph "MMSegmentation"
        DataLoader["MMSegmentation DataLoader"]
        Models["Segmentation Models"]
        subgraph "Model Types"
            FCN["FCN"]
            UNet["U-Net"]
            DeepLabV3["DeepLabV3+"]
        end
    end

    Dataset --> Masks
    Dataset --> Images
    Dataset --> Classes
    
    Dataset --> DataLoader
    DataLoader --> Models
    Models --> FCN
    Models --> UNet
    Models --> DeepLabV3
```

Sources: README.md:47-49

## Using the Integrations

### Weights & Biases Example Workflow

When using Deep Lake with Weights & Biases, you typically follow this workflow:

1. Initialize a Deep Lake dataset
2. Configure a W&B run
3. Connect the dataset to W&B for tracking
4. Train the model using the dataset
5. Visualize and analyze results in the W&B dashboard

This integration provides a complete picture of your ML experiments, combining model metrics with dataset information.

### MMDetection Example Workflow

When using Deep Lake with MMDetection, you typically:

1. Create or load a Deep Lake dataset with images and bounding box annotations
2. Configure the dataset adapter for MMDetection
3. Use standard MMDetection tooling to train and evaluate models
4. Log results and model checkpoints

### MMSegmentation Example Workflow

When using Deep Lake with MMSegmentation, the workflow includes:

1. Create or load a Deep Lake dataset with images and segmentation masks
2. Configure the dataset adapter for MMSegmentation
3. Use standard MMSegmentation tooling to train and evaluate models
4. Log results and model checkpoints

## Benefits of Using Deep Lake with ML Tools

Using Deep Lake with these ML tools provides several advantages:

- **Unified data management**: Store, version, and access data from a single location
- **Cloud-native workflows**: Train models directly from cloud storage without downloading full datasets
- **Reproducibility**: Utilize dataset versioning to ensure reproducible experiments
- **Scalability**: Handle large datasets efficiently with Deep Lake's optimized storage format
- **Interoperability**: Seamlessly use datasets across different ML tools and frameworks

## Conclusion

Deep Lake's integrations with Weights & Biases, MMDetection, and MMSegmentation extend its capabilities beyond basic data storage and retrieval. These integrations enable sophisticated ML workflows while maintaining the benefits of Deep Lake's optimized storage format. By leveraging these integrations, data scientists and ML engineers can streamline their workflows, improve reproducibility, and focus on model development rather than data management.

Sources: README.md:30-49

---

# Page: Asynchronous Operations

# Asynchronous Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



Deep Lake provides a comprehensive asynchronous operations system for non-blocking data access and manipulation in machine learning workflows. This system enables you to efficiently work with large datasets by allowing operations to run in the background while your application continues execution.

Asynchronous operations are particularly valuable when:
- Loading large datasets from cloud storage
- Processing data in parallel
- Integrating with ML frameworks that support asynchronous operations
- Building responsive applications that shouldn't block on I/O

## Core Components

The asynchronous operations system in Deep Lake is built around two key classes: `Future` and `FutureVoid`, which represent pending results of operations.

```mermaid
classDiagram
    class Future {
        +result() Any
        +is_completed() bool
        +__await__() Any
    }
    
    class FutureVoid {
        +wait() None
        +is_completed() bool
        +__await__() None
    }
    
    class deeplake {
        +open_async(path) Future
        +create_async(path) Future
        +query_async(query) Future
        +open_read_only_async(path) Future
    }
    
    class Column {
        +get_async(index) Future
        +set_async(index, value) FutureVoid
    }
    
    class Dataset {
        +commit_async() FutureVoid
    }
    
    class Tag {
        +open_async() Future
    }
    
    deeplake ..> Future : returns
    deeplake ..> FutureVoid : returns
    Column ..> Future : returns
    Column ..> FutureVoid : returns
    Dataset ..> FutureVoid : returns
    Tag ..> Future : returns
```

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.py:55-56]()

### Future

The `Future` class represents an asynchronous operation that will eventually produce a result. It's returned by methods that need to return data, such as `open_async()` or `get_async()`.

Key methods:
- `result()`: Blocks until the operation completes and returns the result
- `is_completed()`: Checks if the operation has completed without blocking
- `__await__()`: Makes the Future compatible with Python's `async/await` syntax

### FutureVoid

The `FutureVoid` class represents an asynchronous operation that doesn't produce a meaningful return value (like saving or updating data). It's returned by methods like `commit_async()` or `set_async()`.

Key methods:
- `wait()`: Blocks until the operation completes
- `is_completed()`: Checks if the operation has completed without blocking
- `__await__()`: Makes the FutureVoid compatible with Python's `async/await` syntax

## Asynchronous API Methods

Deep Lake provides asynchronous versions of many key operations:

| Operation Type | Synchronous Method | Asynchronous Method | Return Type |
|----------------|-------------------|---------------------|-------------|
| Dataset Opening | `deeplake.open()` | `deeplake.open_async()` | `Future` |
| Dataset Creation | `deeplake.create()` | `deeplake.create_async()` | `Future` |
| Read-Only Opening | `deeplake.open_read_only()` | `deeplake.open_read_only_async()` | `Future` |
| TQL Querying | `deeplake.query()` | `deeplake.query_async()` | `Future` |
| Column Data Retrieval | `column[index]` | `column.get_async(index)` | `Future` |
| Column Data Update | `column[index] = value` | `column.set_async(index, value)` | `FutureVoid` |
| Dataset Commit | `dataset.commit()` | `dataset.commit_async()` | `FutureVoid` |
| Tag Opening | `tag.open()` | `tag.open_async()` | `Future` |

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.pyi:656-735]()

## Execution Flow

The following diagram illustrates the asynchronous execution flow in Deep Lake:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Deep Lake API"
    participant BG as "Background Processing"
    participant Storage as "Storage Layer"
    
    App->>API: Call async method (e.g. open_async)
    API-->>App: Return Future immediately
    API->>BG: Start operation in background
    Note over App: Continue execution
    BG->>Storage: Perform I/O operations
    
    App->>API: Check future.is_completed()
    API-->>App: Return completion status (false)
    Note over App: Do other work
    
    Storage-->>BG: Return operation result
    BG->>API: Store result in Future
    
    App->>API: future.result() or future.wait()
    API-->>App: Return completed result
```

Sources: [python/deeplake/__init__.pyi:147-388]()

## Usage Patterns

### Non-Blocking Operations

The primary benefit of async operations is non-blocking behavior:

```python
# Start loading dataset without blocking
future = deeplake.open_async("s3://mybucket/large-dataset")

# Do other work while dataset loads
prepare_model()
load_config()

# Get dataset when needed
ds = future.result()
```

### Status Checking

You can check operation status without blocking:

```python
future = deeplake.open_async("s3://mybucket/large-dataset")

if future.is_completed():
    # Dataset is ready
    ds = future.result()
else:
    # Do something else while waiting
    print("Dataset still loading...")
```

### Python Async/Await Integration

Deep Lake's async operations work with Python's native async/await syntax:

```python
async def load_and_process():
    # Await dataset loading
    ds = await deeplake.open_async("s3://mybucket/large-dataset")
    
    # Await data retrieval 
    batch = await ds["images"].get_async(slice(0, 32))
    
    # Process batch
    return process_batch(batch)
```

Sources: [python/deeplake/__init__.pyi:147-388]()

## Common Use Cases

### Parallel Dataset Loading

Load multiple datasets in parallel for ML training:

```mermaid
flowchart LR
    A["Application Code"] --> B1["open_async('train_data')"]
    A --> B2["open_async('val_data')"]
    A --> B3["open_async('test_data')"]
    
    B1 --> C1["Future(train_ds)"]
    B2 --> C2["Future(val_ds)"]
    B3 --> C3["Future(test_ds)"]
    
    A --> D["prepare_model()"]
    
    C1 --> E["train_ds = future1.result()"]
    C2 --> F["val_ds = future2.result()"]
    C3 --> G["test_ds = future3.result()"]
    
    E --> H["Begin Training"]
    F --> H
    G --> H
    D --> H
```

### Asynchronous Data Retrieval

Retrieve batches of data asynchronously for training:

```python
# Start retrieving multiple batches concurrently
futures = []
for i in range(0, len(ds), batch_size):
    futures.append(ds["images"].get_async(slice(i, i + batch_size)))

# Process each batch as it becomes available
for future in futures:
    batch = future.result()
    process_batch(batch)
```

### TQL Query Optimization

Run complex TQL queries without blocking:

```python
# Start vector similarity search
future = deeplake.query_async("""
    SELECT * FROM "s3://embeddings"
    ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC
    LIMIT 100
""")

# Continue with other tasks
prepare_model()

# Get results when needed
results = future.result()
```

Sources: [python/deeplake/__init__.pyi:656-735]()

## Best Practices

When working with Deep Lake's asynchronous operations:

1. **Use for I/O-bound operations**: Async methods provide the most benefit for operations that involve reading from or writing to storage.

2. **Limit concurrent operations**: While parallel operations improve throughput, too many concurrent operations can overwhelm system resources. Consider your hardware limitations.

3. **Check completion status**: Use `is_completed()` before calling `result()` or `wait()` if you want to avoid blocking.

4. **Handle exceptions properly**: Async operations can fail. When calling `result()` or `wait()`, be prepared to catch exceptions that might have occurred during the operation.

5. **Consider memory usage**: When loading multiple large datasets in parallel, be mindful of memory consumption.

## Performance Considerations

Asynchronous operations in Deep Lake can significantly improve performance in the following scenarios:

- **Cloud storage access**: Reduce latency when working with remote datasets by overlapping I/O operations with computation.
  
- **Batch processing**: Load the next batch while processing the current one to keep your ML pipeline fully utilized.
  
- **Multi-dataset operations**: Load or query multiple datasets in parallel rather than sequentially.

- **Large TQL queries**: Run complex queries in the background without blocking your application.

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.pyi:656-735]()

## Relationship to Storage System

Deep Lake's async operations work closely with the storage layer to optimize I/O operations:

```mermaid
graph TD
    App["Client Application"]
    DeepLake["Deep Lake Core"]
    Future["Future/FutureVoid"]
    AsyncMethods["Async API Methods"]
    Storage["Storage Layer"]
    
    App --> |"Calls"| AsyncMethods
    AsyncMethods --> |"Returns"| Future
    AsyncMethods --> |"Initiates I/O"| Storage
    Storage --> |"Completes I/O"| Future
    App --> |"Gets result"| Future
    
    subgraph "Storage Backends"
        S3["AWS S3"]
        GCS["Google Cloud Storage"]
        Local["Local Storage"]
        Azure["Azure Blob Storage"]
        Memory["In-Memory"]
    end
    
    Storage --> S3
    Storage --> GCS
    Storage --> Local
    Storage --> Azure
    Storage --> Memory
```

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/storage.pyi:1-62]()

## Related Systems

- For information about the storage system that async operations interact with, see [Storage System](#2.1)
- For details on how to query data asynchronously, see [Tensor Query Language (TQL)](#5)
- For information about integration with ML frameworks, see [Deep Learning Integrations](#6)

---

# Page: Futures and Async Methods

# Futures and Async Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document describes the asynchronous programming capabilities in Deep Lake, focusing on the `Future` and `FutureVoid` classes and their associated asynchronous API methods. For information about the general architecture of Deep Lake, see [Architecture](#2).

## Introduction

Deep Lake provides comprehensive support for asynchronous operations to optimize performance in data-intensive ML workflows. This enables non-blocking data access and manipulation, allowing computation and I/O operations to overlap efficiently.

The asynchronous capabilities are particularly valuable when:
- Loading large datasets from cloud storage
- Running complex queries across large datasets
- Processing data in ML training pipelines
- Performing multiple operations in parallel

Sources: [python/deeplake/__init__.pyi:147-388](python/deeplake/__init__.pyi:147-388)

## Core Asynchronous Classes

Deep Lake's asynchronous programming model is built around two key classes:

### Future

The `Future` class represents an asynchronous operation that will eventually produce a result value. It provides methods to:

- Check if the operation is complete (`is_completed()`)
- Retrieve the result when ready (`result()`)
- Support Python's async/await syntax (`__await__()`)

### FutureVoid

The `FutureVoid` class represents an asynchronous operation that doesn't return a value (like saving or committing). It provides:

- A method to wait for completion (`wait()`)
- A method to check completion status (`is_completed()`)
- Support for async/await syntax (`__await__()`)

```mermaid
classDiagram
    class "Future" {
        +result() Any
        +is_completed() bool
        +__await__() Any
    }
    
    class "FutureVoid" {
        +wait() None
        +is_completed() bool
        +__await__() None
    }
    
    note for Future "Returned by:\n- open_async()\n- query_async()\n- column.get_async()"
    note for FutureVoid "Returned by:\n- commit_async()\n- column.set_async()"
```

Sources: [python/deeplake/__init__.pyi:147-246](python/deeplake/__init__.pyi:147-246), 
[python/deeplake/__init__.pyi:277-388](python/deeplake/__init__.pyi:277-388)

## Asynchronous API Methods

Deep Lake provides asynchronous versions of most I/O-bound operations in its API:

| Synchronous Method | Asynchronous Method | Return Type | Description |
|--------------------|---------------------|-------------|-------------|
| `open()` | `open_async()` | `Future<Dataset>` | Open a dataset asynchronously |
| `open_read_only()` | `open_read_only_async()` | `Future<ReadOnlyDataset>` | Open dataset in read-only mode |
| `create()` | `create_async()` | `Future<Dataset>` | Create a dataset asynchronously |
| `query()` | `query_async()` | `Future<DatasetView>` | Execute a TQL query asynchronously |
| `column[idx]` | `column.get_async(idx)` | `Future<Data>` | Get column data asynchronously |
| `column[idx] = value` | `column.set_async(idx, value)` | `FutureVoid` | Set column data asynchronously |
| `dataset.commit()` | `dataset.commit_async()` | `FutureVoid` | Commit changes asynchronously |
| `tag.open()` | `tag.open_async()` | `Future<DatasetView>` | Open a tagged dataset version |

Sources: [python/deeplake/__init__.pyi:145-735](python/deeplake/__init__.pyi:145-735), 
[python/deeplake/__init__.pyi:1194-1231](python/deeplake/__init__.pyi:1194-1231)

## Asynchronous Operation Flow

The following diagram illustrates the flow of asynchronous operations in Deep Lake:

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "DeepLake API" as API
    participant "Storage Backend" as Storage
    
    Client->>API: Call async method (e.g., open_async)
    API->>Storage: Begin I/O operation
    API-->>Client: Return Future/FutureVoid
    
    par Client continues
        Client->>Client: Do other work
    and DeepLake processes in background
        Storage-->>API: Complete I/O operation
        API->>API: Prepare result
    end
    
    alt Non-blocking check
        Client->>API: future.is_completed()
        API-->>Client: true/false
    else Blocking wait
        Client->>API: future.result() / future.wait()
        API-->>Client: Return result when ready
    end
```

Sources: [python/deeplake/__init__.pyi:147-388](python/deeplake/__init__.pyi:147-388)

## Usage Patterns

### Pattern 1: Blocking Result Retrieval

The simplest usage pattern is to start an asynchronous operation and then wait for the result when needed:

```python
# Start loading the dataset asynchronously
future = deeplake.open_async("s3://bucket/dataset")

# Do other work that doesn't depend on the dataset
prepare_model()

# Get the dataset when needed (blocks until ready)
dataset = future.result()
```

### Pattern 2: Non-blocking Status Checking

For better responsiveness, you can check if an operation has completed without blocking:

```python
future = deeplake.query_async("SELECT * FROM dataset WHERE label = 'cat'")

# Check status without blocking
if future.is_completed():
    results = future.result()
    process_results(results)
else:
    print("Query still running...")
    # Do other work while waiting
```

### Pattern 3: Using Async/Await Syntax

For more complex asynchronous workflows, you can use Python's async/await syntax:

```python
async def load_and_process():
    # Asynchronously open dataset
    dataset = await deeplake.open_async("s3://bucket/dataset")
    
    # Asynchronously load first batch
    batch = await dataset["images"].get_async(slice(0, 32))
    
    # Process batch
    process_batch(batch)
    
    # Commit changes asynchronously
    await dataset.commit_async()
```

Sources: [python/deeplake/__init__.pyi:164-195](python/deeplake/__init__.pyi:164-195), 
[python/deeplake/__init__.pyi:303-324](python/deeplake/__init__.pyi:303-324), 
[python/deeplake/__init__.pyi:655-733](python/deeplake/__init__.pyi:655-733)

## Integration with ML Workflows

A key advantage of Deep Lake's asynchronous API is its integration with ML workflows, allowing data loading and processing to be overlapped with model training:

```mermaid
flowchart TD
    subgraph "Data Loading Pipeline"
        direction LR
        DatasetFuture["open_async()"] -->|"Returns"| Dataset["Dataset"]
        Dataset --> QueryFuture["query_async()"]
        QueryFuture -->|"Returns"| FilteredData["Filtered Data"]
        FilteredData --> BatchFuture["get_async()"]
        BatchFuture -->|"Returns"| Batch["Data Batch"]
    end
    
    subgraph "ML Training Loop"
        direction LR
        Batch --> Preprocess["Preprocess"]
        Preprocess --> ForwardPass["Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss"]
        ComputeLoss --> BackwardPass["Backward Pass"]
        BackwardPass --> UpdateWeights["Update Weights"]
        UpdateWeights -->|"Next Iteration"| BatchFuture
    end
    
    subgraph "Storage Operations"
        direction LR
        UpdatedModel["Updated Model"] --> SaveFuture["commit_async()"]
        SaveFuture -->|"Returns"| FutureVoid["FutureVoid"]
    end
```

Sources: [python/deeplake/__init__.pyi:147-388](python/deeplake/__init__.pyi:147-388), 
[python/deeplake/__init__.pyi:655-733](python/deeplake/__init__.pyi:655-733)

## Performance Considerations

### When to Use Asynchronous Methods

Asynchronous methods provide the most benefit in the following scenarios:

1. **Large datasets** - When loading data from cloud storage or other remote sources
2. **Complex queries** - When running expensive TQL queries that take significant time
3. **Training loops** - To overlap data loading with model training
4. **Parallel operations** - When you need to perform multiple operations concurrently

### Potential Pitfalls

1. **Resource management** - Futures that are never awaited or resolved can cause resource leaks
2. **Error handling** - Errors in asynchronous operations need proper handling with try/except blocks
3. **Too many concurrent operations** - Starting too many concurrent operations can overwhelm system resources

## Comparison with Synchronous Operations

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "DeepLake API" as API
    participant "Storage" as Storage
    
    rect rgb(240, 240, 240)
        note over Client,Storage: "Synchronous Operation"
        Client->>API: open("s3://dataset")
        API->>Storage: Load dataset (blocking)
        Storage-->>API: Return data
        API-->>Client: Return dataset
        Client->>Client: Continue execution
    end
    
    rect rgb(240, 240, 240)
        note over Client,Storage: "Asynchronous Operation"
        Client->>API: open_async("s3://dataset")
        API->>Storage: Begin loading dataset
        API-->>Client: Return Future<Dataset>
        Client->>Client: Continue execution (non-blocking)
        Storage-->>API: Return data (background)
        Client->>API: future.result() when needed
        API-->>Client: Return dataset
    end
```

Sources: [python/deeplake/__init__.pyi:147-388](python/deeplake/__init__.pyi:147-388)

## Examples

### Example 1: Asynchronous Vector Similarity Search

This example demonstrates using asynchronous operations for vector similarity search:

```python
import deeplake
import numpy as np

# Generate query vector for similarity search
query_vector = np.random.rand(768).tolist()

# Start search asynchronously
future = deeplake.query_async('''
    SELECT * FROM "s3://embeddings-db" 
    ORDER BY COSINE_SIMILARITY(embedding, ARRAY%s) DESC
    LIMIT 100
''' % str(query_vector))

# Do other work while search runs
prepare_visualization()

# Non-blocking check
if not future.is_completed():
    show_loading_indicator()
    # Could do more work here
    
# Get results when needed (will block if not ready)
results = future.result()
visualize_results(results)
```

### Example 2: Asynchronous Dataset Loading for Training

This example shows how to overlap dataset loading with model initialization:

```python
import deeplake
import torch

# Start loading dataset asynchronously
future = deeplake.open_async("s3://bucket/large-dataset")

# Initialize model while dataset loads
model = initialize_model()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
loss_function = torch.nn.CrossEntropyLoss()

# Get dataset when model is ready (blocks if needed)
dataset = future.result()

# Create data loader and start training
train_loader = dataset.pytorch()
for epoch in range(num_epochs):
    train_epoch(model, train_loader, optimizer, loss_function)
```

### Example 3: Parallel Asynchronous Operations

This example demonstrates running multiple asynchronous operations in parallel:

```python
import deeplake
import asyncio

async def process_multiple_datasets():
    # Start multiple async operations
    dataset1_future = deeplake.open_async("s3://bucket/dataset1")
    dataset2_future = deeplake.open_async("s3://bucket/dataset2")
    
    # Wait for both to complete
    dataset1 = await dataset1_future
    dataset2 = await dataset2_future
    
    # Process datasets
    result1 = await dataset1["images"].get_async(slice(0, 10))
    result2 = await dataset2["images"].get_async(slice(0, 10))
    
    return result1, result2

# Run in asyncio event loop
results = asyncio.run(process_multiple_datasets())
```

Sources: [python/deeplake/__init__.pyi:147-246](python/deeplake/__init__.pyi:147-246), 
[python/deeplake/__init__.pyi:277-388](python/deeplake/__init__.pyi:277-388), 
[python/deeplake/__init__.pyi:655-733](python/deeplake/__init__.pyi:655-733)

## Error Handling

Proper error handling is important when working with asynchronous operations:

```python
import deeplake

# Start an async operation
future = deeplake.open_async("s3://bucket/dataset")

try:
    # Get result - will raise exception if the operation failed
    dataset = future.result()
except Exception as e:
    print(f"Operation failed: {e}")
    # Handle error appropriately
```

With async/await syntax:

```python
import deeplake
import asyncio

async def safe_open():
    try:
        dataset = await deeplake.open_async("s3://bucket/dataset")
        return dataset
    except Exception as e:
        print(f"Failed to open dataset: {e}")
        return None

# Run in asyncio event loop
asyncio.run(safe_open())
```

Sources: [python/deeplake/__init__.pyi:147-246](python/deeplake/__init__.pyi:147-246)

## Conclusion

Deep Lake's asynchronous programming capabilities provide significant performance benefits for ML workflows by allowing non-blocking I/O operations. The `Future` and `FutureVoid` classes, along with the various async methods, enable efficient data loading and processing, particularly when working with large datasets or running complex queries.

By leveraging these asynchronous features, ML engineers can build more responsive and efficient data pipelines that better utilize available computational resources.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the development practices, contributing standards, and testing infrastructure for the Deep Lake codebase. It serves as a guide for developers who want to contribute to Deep Lake by explaining coding standards, testing procedures, and documentation requirements.

## Overview

The Deep Lake project follows established software development practices to maintain code quality and consistency. This includes code formatting standards, documentation conventions, static typing, comprehensive testing, and automated documentation generation.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        CodeChanges["Code Changes"] --> Formatting["Code Formatting<br/>(black)"]
        Formatting --> Typing["Static Typing<br/>(mypy)"]
        Typing --> Docstrings["Documentation<br/>(Google Docstrings)"]
        Docstrings --> Testing["Testing<br/>(pytest)"]
        Testing --> PRReview["Pull Request<br/>Review"]
        PRReview --> Merge["Merge to Main"]
    end
```

Sources: [CONTRIBUTING.md:3-14]()

## Code Standards

### Linting and Formatting

Deep Lake uses the [black](https://pypi.org/project/black/) Python formatter to maintain consistent code style. Contributors should format their code using black before submitting pull requests.

To format your code:
1. Install black: `pip install black`
2. Run black on your code: `black .` (in the directory you want to format)

Sources: [CONTRIBUTING.md:3-6]()

### Docstrings

All code should be documented using Google Docstrings format. This provides a consistent way to document function parameters, return values, exceptions, and examples.

Example Google Docstring format:
```python
def function_with_types_in_docstring(param1, param2):
    """Example function with types documented in the docstring.
    
    Args:
        param1 (int): The first parameter.
        param2 (str): The second parameter.
    
    Returns:
        bool: The return value. True for success, False otherwise.
    
    Raises:
        ValueError: If param1 is equal to param2.
    
    Examples:
        >>> function_with_types_in_docstring(1, '2')
        True
    """
    if param1 == param2:
        raise ValueError('param1 may not be equal to param2')
    return True
```

Sources: [CONTRIBUTING.md:8-11]()

### Static Typing

Deep Lake uses static typing to improve code readability and allow for type checking. Type annotations should be added to function arguments and return values.

```python
def example_function(arg1: str, arg2: int) -> bool:
    """Example function with static typing.
    
    Args:
        arg1: A string argument
        arg2: An integer argument
        
    Returns:
        A boolean result
    """
    return len(arg1) > arg2
```

The project uses `mypy` for static type checking, which is automatically run in GitHub Actions CI workflows.

Sources: [CONTRIBUTING.md:13-14]()

## Testing Infrastructure

Deep Lake has a comprehensive testing framework built with pytest. The test suite is designed to test functionality across different storage backends, including in-memory, local filesystem, S3, GCS, and Activeloop Cloud.

```mermaid
flowchart LR
    subgraph "Testing Infrastructure"
        pytest["pytest"] --> TestFixtures["Test Fixtures"]
        
        TestFixtures --> Decorators["Decorators:<br/>@enabled_datasets<br/>@enabled_storages<br/>@enabled_cache_chains"]
        
        TestFixtures --> StorageProviders["Storage Providers"]
        
        StorageProviders --> MemoryTests["Memory Tests"]
        StorageProviders --> LocalTests["Local Storage Tests"]
        StorageProviders --> S3Tests["S3 Tests"]
        StorageProviders --> GCSTests["GCS Tests"]
        StorageProviders --> HubCloudTests["Hub Cloud Tests"]
    end
```

Sources: [CONTRIBUTING.md:16-17](), [CONTRIBUTING.md:28-50]()

### Installation of Testing Dependencies

To run tests, you need to install the required dependencies:

```bash
pip3 install -r deeplake/requirements/common.txt
pip3 install -r deeplake/requirements/plugins.txt
pip3 install -r deeplake/requirements/tests.txt
```

Sources: [CONTRIBUTING.md:19-25]()

### Running Tests

Deep Lake tests can be configured to run against different storage backends. Some basic test commands:

| Command | Description |
|---------|-------------|
| `pytest .` | Run all tests with memory storage only |
| `pytest . --local` | Run all tests with memory and local storage |
| `pytest . --s3` | Run all tests with memory and S3 storage |
| `pytest . --gcs` | Run all tests with memory and GCS storage |
| `pytest . --memory-skip --hub-cloud` | Run all tests with Hub Cloud only |

Sources: [CONTRIBUTING.md:30-37]()

### Test Fixtures and Options

Deep Lake provides various pytest fixtures and options to customize test execution:

```mermaid
flowchart TD
    subgraph "Test Fixtures and Options"
        Options["pytest Options"] --> StorageOptions["Storage Options:<br/>--local<br/>--s3<br/>--gcs<br/>--hub-cloud<br/>--memory-skip"]
        
        Options --> UtilityOptions["Utility Options:<br/>--s3-path<br/>--keep-storage"]
        
        Fixtures["Test Fixtures"] --> DatasetFixtures["Dataset Fixtures:<br/>ds<br/>local_ds"]
        
        Fixtures --> StorageFixtures["Storage Fixtures:<br/>storage<br/>memory_storage"]
        
        Fixtures --> CacheFixtures["Cache Fixtures:<br/>cache_chain"]
    end
```

Sources: [CONTRIBUTING.md:40-50](), [CONTRIBUTING.md:60-100]()

#### Fixture Usage Examples

Dataset fixtures:

```python
@enabled_datasets
def test_dataset(ds: Dataset):
    # This test will run once per enabled storage provider
    # If no providers are explicitly enabled, only memory will be used
    pass


def test_local_dataset(local_ds: Dataset):
    # This test will run only once with a local dataset
    # If the `--local` option is not provided, this test will be skipped
    pass
```

Storage fixtures:

```python
@enabled_storages
def test_storage(storage: StorageProvider):
    # This test will run once per enabled storage provider
    # If no providers are explicitly enabled, only memory will be used
    pass


def test_memory_storage(memory_storage: StorageProvider):
    # This test will run only once with a memory storage provider
    # If the `--memory-skip` option is provided, this test will be skipped
    pass
```

Cache fixtures:

```python
@enabled_cache_chains
def test_cache(cache_chain: StorageProvider):
    # This test runs for every cache chain that contains all enabled storage providers
    # If only memory is enabled (no providers are explicitly enabled), this test will be skipped
    pass
```

Sources: [CONTRIBUTING.md:63-100]()

### Backwards Compatibility Testing

Deep Lake uses a separate GitHub repository ([buH](https://github.com/activeloopai/buH)) for backwards compatibility tests.

Sources: [CONTRIBUTING.md:37-38]()

## API Documentation Generation

Deep Lake uses pdoc3 to generate API documentation. The documentation is hosted at https://api-docs.activeloop.ai/

To generate API documentation locally:

```bash
pdoc3 --html --output-dir api_docs --template-dir pdoc/templates hub
```

Sources: [CONTRIBUTING.md:102-110]()

## Contribution Workflow

The typical workflow for contributing to Deep Lake follows these steps:

```mermaid
sequenceDiagram
    participant Developer
    participant Repository as "Deep Lake Repository"
    participant CI as "CI/GitHub Actions"
    participant Maintainer

    Developer->>Developer: Fork repository
    Developer->>Developer: Create feature branch
    Developer->>Developer: Make code changes
    Developer->>Developer: Run black formatter
    Developer->>Developer: Add type annotations
    Developer->>Developer: Add Google Docstrings
    Developer->>Developer: Run tests locally
    Developer->>Repository: Create pull request
    Repository->>CI: Trigger CI checks
    CI->>CI: Run black check
    CI->>CI: Run mypy check
    CI->>CI: Run tests
    CI-->>Repository: Report status
    Repository-->>Developer: Request changes (if needed)
    Developer->>Repository: Address feedback
    Repository->>Maintainer: Review PR
    Maintainer->>Repository: Approve changes
    Repository->>Repository: Merge PR
```

Sources: [CONTRIBUTING.md]()

## GitHub Actions CI Pipeline

The project uses GitHub Actions for continuous integration, which automatically runs:

1. Code formatting check with black
2. Type checking with mypy
3. Unit tests with pytest across different storage configurations
4. Documentation generation

Each pull request must pass these checks before being merged into the main branch.

## Additional Resources

For contributors who are new to the tools and practices used in Deep Lake, the following resources may be helpful:

- [pytest documentation](https://docs.pytest.org/en/6.2.x/)
- [pytest fixtures](https://docs.pytest.org/en/6.2.x/fixture.html)
- [pytest parametrization](https://docs.pytest.org/en/6.2.x/parametrize.html)
- [Google Docstrings example](https://sphinxcontrib-napoleon.readthedocs.io/en/latest/example_google.html)
- [mypy documentation](https://mypy.readthedocs.io/en/stable/)
- [black documentation](https://black.readthedocs.io/en/stable/)

Sources: [CONTRIBUTING.md:52-58]()

---

# Page: Code Standards and Documentation

# Code Standards and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the code standards, documentation practices, and development guidelines for the Deep Lake project. It aims to provide developers with the necessary information to maintain consistent code quality, readability, and documentation when contributing to the codebase.

For details on the testing infrastructure, see [Testing Infrastructure](#8.2). For API documentation generation specifics, see [API Documentation Generation](#8.3).

## Code Formatting and Style Standards

Deep Lake follows strict code formatting and style guidelines to ensure consistency across the codebase.

### Black Code Formatter

The project uses the [Black](https://black.readthedocs.io/) code formatter to maintain a consistent code style. Black is an opinionated formatter that reformats entire files with a focus on consistent style rather than configurability.

**How to use Black:**
1. Install Black: `pip install black`
2. Format code: `black .` (inside the directory you want to format)

Black automatically handles spacing, line length, and other formatting concerns, reducing the need for manual style reviews.

Sources: [CONTRIBUTING.md:3-6]()

### Static Typing with mypy

Deep Lake employs static typing for function arguments and variables to enhance code readability and catch type-related errors early. The project uses mypy for static type checking.

```mermaid
flowchart LR
    subgraph "Development Process"
        Code["Code Development"] --> TypeAnnotations["Add Type Annotations"]
        TypeAnnotations --> MyPyCheck["Run mypy Check"]
        MyPyCheck --> FixErrors["Fix Type Errors"]
        FixErrors --> Commit["Commit Code"]
    end
```

**Type annotation example pattern:**
```python
def function_name(param1: Type1, param2: Type2) -> ReturnType:
    variable: VariableType = initial_value
    # function implementation
    return result
```

The GitHub CI pipeline runs `mypy .` to validate type annotations in pull requests.

Sources: [CONTRIBUTING.md:13-14]()

## Documentation Standards

### Google Docstrings Format

Deep Lake uses Google-style docstrings for all code documentation. This format provides a clear structure for describing functions, classes, and modules.

```mermaid
flowchart TD
    subgraph "Google Docstring Structure"
        FunctionSignature["Function Signature"] --> ShortDescription["Short Description"]
        ShortDescription --> Args["Args Section"]
        Args --> Returns["Returns Section"]
        Returns --> Raises["Raises Section (optional)"]
        Raises --> Examples["Examples Section (optional)"]
    end
```

**Example of Google Docstrings format:**

```python
def function_name(param1, param2):
    """Short description of what the function does.

    Longer description if necessary.

    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.

    Returns:
        return_type: Description of return value.

    Raises:
        ExceptionType: Why this exception is raised.

    Examples:
        >>> function_name('example', 123)
        expected_output
    """
    # function implementation
```

Sources: [CONTRIBUTING.md:8-11]()

### API Documentation Generation

Deep Lake uses pdoc3 to automatically generate API documentation from docstrings in the codebase. This documentation is hosted at https://api-docs.activeloop.ai/.

To generate API documentation locally:

```bash
pdoc3 --html --output-dir api_docs --template-dir pdoc/templates hub
```

This command processes the docstrings in the codebase and converts them into HTML documentation.

Sources: [CONTRIBUTING.md:102-110]()

## Development Workflow

The following diagram illustrates the standard development workflow for contributing to Deep Lake, incorporating the code standards and documentation practices:

```mermaid
flowchart TD
    subgraph "Deep Lake Development Workflow"
        Start["Start Development"] --> CodeChanges["Make Code Changes"]
        CodeChanges --> Format["Format with Black"]
        Format --> TypeCheck["Add Type Annotations"]
        TypeCheck --> DocStrings["Add Google Docstrings"]
        DocStrings --> LocalTest["Run Local Tests"]
        LocalTest --> CI["Submit PR / CI Checks"]
        CI --> Merge["Merge to Main"]
    end

    subgraph "CI Checks"
        CI --> Linting["Black Check"]
        CI --> StaticTyping["mypy Check"]
        CI --> TestSuite["pytest Tests"]
        TestSuite --> MemoryTests["Memory Tests"]
        TestSuite --> LocalTests["Local Storage Tests"]
        TestSuite --> CloudTests["Cloud Storage Tests"]
    end
```

Sources: [CONTRIBUTING.md:3-14](), [CONTRIBUTING.md:16-27]()

## Testing Overview

Deep Lake uses pytest for testing with a custom configuration that supports testing across different storage providers. This ensures that all functionality works consistently across various storage backends.

### Common Test Commands

| Command | Purpose |
|---------|---------|
| `pytest .` | Run all tests with memory only |
| `pytest . --local` | Run tests with memory and local storage |
| `pytest . --s3` | Run tests with memory and S3 storage |
| `pytest . --gcs` | Run tests with memory and GCS storage |
| `pytest . --memory-skip --hub-cloud` | Run tests with hub cloud only |

For a complete guide to the testing infrastructure, including fixtures and parametrization, see [Testing Infrastructure](#8.2).

Sources: [CONTRIBUTING.md:16-50]()

## Contributing Guidelines Summary

The following table summarizes the key standards that must be followed when contributing to Deep Lake:

| Area | Tool/Standard | Purpose |
|------|--------------|---------|
| Code Formatting | Black | Ensure consistent code style |
| Type Checking | mypy | Validate static type annotations |
| Documentation | Google Docstrings | Document code functionality |
| API Docs | pdoc3 | Generate HTML documentation |
| Testing | pytest | Verify code functionality |

### Code Review Process

When submitting a pull request to Deep Lake, the code goes through several automated checks:

1. Black formatting verification
2. Static type checking with mypy
3. Test suite execution with pytest
4. Documentation generation validation

These checks help maintain the quality and consistency of the codebase.

```mermaid
flowchart LR
    subgraph "Code Review Process"
        PR["Pull Request"] --> Format["Black Format Check"]
        Format --> Type["mypy Type Check"]
        Type --> Test["pytest Test Suite"]
        Test --> Doc["Documentation Check"]
        Doc --> Review["Code Review by Maintainer"]
        Review --> |Approved| Merge["Merge to Main"]
        Review --> |Changes Needed| Feedback["Feedback to Developer"]
        Feedback --> PR
    end
```

Sources: [CONTRIBUTING.md:3-14]()

## Recommended Tools for Development

To effectively contribute to Deep Lake while adhering to the code standards and documentation requirements, the following tools are recommended:

1. **Black** formatter plugin for your IDE
2. **mypy** integration for type checking
3. **pytest** for running tests
4. Code editor with good support for Python docstrings (VS Code, PyCharm, etc.)

These tools will help streamline the development process and ensure that your contributions meet the project's standards before submitting them for review.

Sources: [CONTRIBUTING.md:3-14](), [CONTRIBUTING.md:52-58]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents the testing infrastructure used in Deep Lake, explaining how tests are organized, configured, and executed. It covers the pytest setup, custom fixtures, storage providers, and test execution patterns. For information about code standards and documentation, see [Code Standards and Documentation](#8.1).

## Overview

Deep Lake's testing infrastructure is designed to ensure robust functionality across multiple storage backends and usage patterns. The testing system is built on pytest and includes a comprehensive set of fixtures that enable testing across different storage providers (memory, local filesystem, S3, GCS, and Activeloop Cloud).

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        pytest["pytest Test Runner"] --> conftest["conftest.py Configuration"]
        conftest --> Fixtures["Custom Fixtures"]
        Fixtures --> StorageFixtures["Storage Provider Fixtures"]
        Fixtures --> DatasetFixtures["Dataset Fixtures"]
        Fixtures --> CacheFixtures["Cache Chain Fixtures"]
        
        pytest --> Decorators["Test Decorators"]
        Decorators --> enabled_datasets["@enabled_datasets"]
        Decorators --> enabled_storages["@enabled_storages"]
        Decorators --> enabled_cache_chains["@enabled_cache_chains"]
        
        pytest --> CommandLine["Command Line Options"]
        CommandLine --> StorageOptions["Storage Provider Options"]
    end

    StorageOptions --> MemoryTests["Memory Tests (Default)"]
    StorageOptions --> LocalTests["Local Storage Tests (--local)"]
    StorageOptions --> S3Tests["S3 Tests (--s3)"]
    StorageOptions --> GCSTests["GCS Tests (--gcs)"]
    StorageOptions --> CloudTests["Hub Cloud Tests (--hub-cloud)"]
```

Sources: [CONTRIBUTING.md:16-50]()

## Test Configuration

Deep Lake uses a central `conftest.py` file to define pytest fixtures and command-line options. This configuration enables tests to run against different storage backends with minimal code duplication.

### Command Line Options

The testing infrastructure provides several command-line options to control which storage providers are used during test execution:

| Option | Description |
|--------|-------------|
| `--local` | Enable local filesystem tests |
| `--s3` | Enable Amazon S3 tests |
| `--gcs` | Enable Google Cloud Storage tests |
| `--hub-cloud` | Enable Activeloop Hub Cloud tests |
| `--memory-skip` | Disable memory tests (enabled by default) |
| `--s3-path` | Specify custom S3 path for testing |
| `--keep-storage` | Prevent cleanup of test data after tests complete |
| `--kaggle` | Enable tests that use the Kaggle API |

By default, tests run only with the memory storage provider. Additional providers must be explicitly enabled.

Sources: [CONTRIBUTING.md:40-49]()

## Core Fixtures

The testing infrastructure includes a rich set of fixtures that instantiate test objects for different scenarios. These fixtures enable testing against different storage providers with minimal code duplication.

```mermaid
flowchart TD
    subgraph "Storage Provider Fixtures"
        memory_storage["memory_storage: StorageProvider"]
        local_storage["local_storage: StorageProvider"]
        s3_storage["s3_storage: StorageProvider"]
        gcs_storage["gcs_storage: StorageProvider"]
        hub_cloud_storage["hub_cloud_storage: StorageProvider"]

        enabled_storages["@enabled_storages Decorator"] --> StorageProvider["storage: StorageProvider"]
        StorageProvider -->|depends on CLI flags| memory_storage & local_storage & s3_storage & gcs_storage & hub_cloud_storage
    end

    subgraph "Dataset Fixtures"
        memory_ds["memory_ds: Dataset"]
        local_ds["local_ds: Dataset"]
        s3_ds["s3_ds: Dataset"]
        gcs_ds["gcs_ds: Dataset"]
        hub_cloud_ds["hub_cloud_ds: Dataset"]

        enabled_datasets["@enabled_datasets Decorator"] --> Dataset["ds: Dataset"]
        Dataset -->|depends on CLI flags| memory_ds & local_ds & s3_ds & gcs_ds & hub_cloud_ds
    end

    subgraph "Cache Chain Fixtures"
        enabled_cache_chains["@enabled_cache_chains Decorator"] --> CacheChain["cache_chain: StorageProvider"] 
        CacheChain -->|combinations of enabled providers| CacheInstances["Various cache chain instances"]
    end
```

Sources: [CONTRIBUTING.md:60-100]()

### Dataset Fixtures

Dataset fixtures provide pre-configured `Dataset` instances for testing:

| Fixture | Description |
|---------|-------------|
| `ds` | Dataset fixture that runs once per enabled storage provider |
| `memory_ds` | Memory-backed dataset |
| `local_ds` | Local filesystem-backed dataset |
| `s3_ds` | S3-backed dataset |
| `gcs_ds` | GCS-backed dataset |
| `hub_cloud_ds` | Activeloop Hub Cloud-backed dataset |

The `@enabled_datasets` decorator can be used to run tests for each enabled storage provider.

Sources: [CONTRIBUTING.md:64-75]()

### Storage Provider Fixtures

Storage provider fixtures create instances of the `StorageProvider` class:

| Fixture | Description |
|---------|-------------|
| `storage` | Storage provider that runs once per enabled storage provider |
| `memory_storage` | Memory storage provider |
| `local_storage` | Local filesystem storage provider |
| `s3_storage` | S3 storage provider |
| `gcs_storage` | GCS storage provider |
| `hub_cloud_storage` | Activeloop Hub Cloud storage provider |

The `@enabled_storages` decorator can be used to run tests for each enabled storage provider.

Sources: [CONTRIBUTING.md:79-91]()

### Cache Chain Fixtures

Cache chain fixtures provide storage provider chains for testing caching mechanisms:

| Fixture | Description |
|---------|-------------|
| `cache_chain` | Cache chain that runs for every chain containing all enabled storage providers |

The `@enabled_cache_chains` decorator can be used to run tests for each valid cache chain.

Sources: [CONTRIBUTING.md:95-100]()

## Test Execution Flow

The following diagram illustrates how a test is executed with multiple storage providers:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PyTest as pytest Runner
    participant Conf as conftest.py
    participant Test as Test Function
    participant Fixture as Storage Fixtures
    participant Storage as Storage Providers

    Dev->>PyTest: Run test with options (e.g., pytest . --local --s3)
    PyTest->>Conf: Load configuration and parse options
    Conf->>PyTest: Register fixtures and hooks
    
    loop For each test function with @enabled_datasets
        PyTest->>Fixture: Request dataset fixture
        Fixture->>Conf: Check enabled providers
        
        loop For each enabled provider
            Conf->>Fixture: Create dataset with provider
            Fixture->>Storage: Initialize storage
            Storage-->>Fixture: Return storage instance
            Fixture->>Test: Run test with provider
            Test-->>PyTest: Return test result
        end
    end
    
    PyTest-->>Dev: Report test results
```

Sources: [CONTRIBUTING.md:28-37]()

## Test Dependency Management

Deep Lake specifies test dependencies in dedicated requirements files:

```
pip3 install -r deeplake/requirements/common.txt
pip3 install -r deeplake/requirements/plugins.txt
pip3 install -r deeplake/requirements/tests.txt
```

These files contain all the necessary packages to run the test suite, including pytest and any other testing tools.

Sources: [CONTRIBUTING.md:19-25]()

## Backwards Compatibility Testing

Deep Lake includes a dedicated system for backwards compatibility testing using a separate repository called "buH". This ensures that newer versions remain compatible with datasets created by older versions.

Sources: [CONTRIBUTING.md:37-38]()

## Writing Effective Tests

When writing tests for Deep Lake, developers should follow these patterns:

1. Use the provided fixtures to test against multiple storage providers
2. Use the appropriate decorators to control which storage providers are used
3. Make tests independent and idempotent
4. Use parametrization for testing multiple scenarios
5. Clean up test resources properly

### Example Test Patterns

Storage provider test example:
```python
@enabled_storages
def test_storage_functionality(storage: StorageProvider):
    # This test runs once for each enabled storage provider
    # Test storage-specific functionality here
```

Dataset test example:
```python
@enabled_datasets
def test_dataset_functionality(ds: Dataset):
    # This test runs once for each enabled dataset type
    # Test dataset-specific functionality here
```

Cache chain test example:
```python
@enabled_cache_chains
def test_caching(cache_chain: StorageProvider):
    # This test runs for each valid cache chain
    # Test caching functionality here
```

Sources: [CONTRIBUTING.md:64-100]()

## Best Practices

1. **Use fixtures extensively**: Leverage the provided fixtures to avoid duplicating test setup code.
2. **Test with multiple providers**: Ensure tests run against all relevant storage providers.
3. **Isolate tests**: Make sure tests don't depend on each other's state.
4. **Use parametrization**: Use pytest's parametrize feature for testing multiple scenarios.
5. **Clean up properly**: Ensure test data is cleaned up after tests run unless `--keep-storage` is used.
6. **Use appropriate assertions**: Use pytest's rich assertion capabilities for clear test failures.

Sources: [CONTRIBUTING.md:52-58]()

---

# Page: API Documentation Generation

# API Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes how Deep Lake generates its API documentation using pdoc3. It covers the documentation generation process, configuration, and best practices for developers contributing to the codebase. For information about code standards and general documentation practices, see [Code Standards and Documentation](#8.1).

## Overview of API Documentation System

Deep Lake uses [pdoc3](https://pdoc3.github.io/pdoc/) to automatically generate comprehensive API documentation from Python docstrings in the codebase. This documentation provides a reference for developers working with Deep Lake, detailing available classes, methods, functions, and their parameters.

The generated API documentation is hosted at https://api-docs.activeloop.ai/ and serves as the official reference for Deep Lake's public API.

```mermaid
flowchart LR
    subgraph "Documentation Generation Process"
        Code["Python Source Code"]
        Docstrings["Google-style Docstrings"]
        pdoc3["pdoc3 Generator"]
        HTML["HTML Documentation"]
        Hosting["Documentation Website"]
        
        Code --> |"contains"| Docstrings
        Code --> |"processed by"| pdoc3
        Docstrings --> |"extracted by"| pdoc3
        pdoc3 --> |"generates"| HTML
        HTML --> |"deployed to"| Hosting
    end
```

Sources: [CONTRIBUTING.md:102-106]()

## Documentation Generation Tool: pdoc3

pdoc3 is a documentation generator that creates API documentation directly from Python code. It works by:

1. Traversing the Python module structure
2. Extracting docstrings and signature information
3. Rendering this information as HTML pages
4. Preserving the module hierarchy in the documentation structure

Deep Lake uses custom templates for pdoc3 to ensure the generated documentation matches the project's style and requirements.

```mermaid
flowchart TD
    subgraph "pdoc3 Documentation Generation"
        Module["Python Module"]
        Parser["pdoc3 Parser"]
        TemplateEngine["Template Engine"]
        OutputHTML["HTML Output"]
        
        Module --> |"read by"| Parser
        Parser --> |"extracts metadata"| MetaData["Module Metadata"]
        Parser --> |"extracts"| DocStrings["Docstrings"]
        Parser --> |"extracts"| Signatures["Function/Class Signatures"]
        
        MetaData & DocStrings & Signatures --> TemplateEngine
        TemplateEngine --> |"renders"| OutputHTML
        
        Templates["Custom Templates"] --> |"customizes"| TemplateEngine
    end
```

Sources: [CONTRIBUTING.md:102-110]()

## Documentation Generation Command

To generate API documentation for Deep Lake, developers run the following command:

```
pdoc3 --html --output-dir api_docs --template-dir pdoc/templates hub
```

This command:

- `--html`: Specifies HTML output format
- `--output-dir api_docs`: Sets the output directory for generated documentation
- `--template-dir pdoc/templates`: Specifies custom templates for rendering
- `hub`: Indicates the module to document (in older versions of the codebase, the main package was called "hub")

The generated documentation is output to the `api_docs` directory, with a structure that mirrors the package's module hierarchy.

Sources: [CONTRIBUTING.md:108-110]()

## Integration with Docstring Standards

Deep Lake uses Google-style docstrings, which pdoc3 can parse and render effectively. This docstring format provides a clear structure for:

- Function/method descriptions
- Parameter documentation
- Return value descriptions
- Exception documentation
- Examples

Here's how the docstring standards integrate with the documentation generation process:

```mermaid
flowchart LR
    subgraph "Docstring to Documentation Flow"
        Dev["Developer"]
        Code["Python Code"]
        Docstring["Google-style Docstring"]
        pdoc3["pdoc3 Generator"]
        HTML["HTML Documentation"]
        User["End User"]
        
        Dev --> |"writes"| Code
        Dev --> |"writes"| Docstring
        Code & Docstring --> |"processed by"| pdoc3
        pdoc3 --> |"generates"| HTML
        HTML --> |"read by"| User
    end
```

Sources: [CONTRIBUTING.md:9-11]()

## Documentation Structure

The generated API documentation has the following structure:

| Component | Description |
|-----------|-------------|
| Module Index | List of all modules in the Deep Lake package |
| Class Index | List of all classes with brief descriptions |
| Function Index | List of all functions with brief descriptions |
| Module Pages | Detailed documentation for each module |
| Class Pages | Detailed documentation for each class, including methods and properties |

Within each detailed page, the documentation includes:

1. Summary of the module/class/function
2. Parameter descriptions with types
3. Return value descriptions
4. Examples (if provided in docstrings)
5. Notes and warnings (if provided in docstrings)

## Docstring Best Practices for Documentation Generation

To ensure high-quality API documentation, developers should follow these practices when writing docstrings:

1. Use Google-style docstring format consistently
2. Document all parameters with types and descriptions
3. Document return values with types and descriptions
4. Include examples for complex functions
5. Document exceptions that may be raised
6. Keep docstrings updated when code changes

Example of a well-formed Google-style docstring that renders well with pdoc3:

```python
def function_name(param1, param2):
    """Short description of function purpose.
    
    More detailed explanation if needed.
    
    Args:
        param1 (int): Description of param1
        param2 (str): Description of param2
        
    Returns:
        bool: Description of return value
        
    Raises:
        ValueError: When something goes wrong
        
    Examples:
        >>> function_name(1, "example")
        True
    """
    # Function implementation
```

Sources: [CONTRIBUTING.md:9-11]()

## Continuous Documentation Updates

While not explicitly stated in the provided files, it's likely that Deep Lake's documentation is regenerated and redeployed:

1. After significant releases
2. When new API features are added
3. When API changes are made
4. Periodically to ensure documentation freshness

This ensures that the online documentation at https://api-docs.activeloop.ai/ remains current with the latest version of the codebase.

```mermaid
flowchart TD
    subgraph "Documentation Update Lifecycle"
        CodeChanges["Code Changes"]
        PR["Pull Request"]
        Merge["Merge to Main"]
        DocGen["Generate Documentation"]
        Deploy["Deploy to Website"]
        
        CodeChanges --> PR
        PR --> |"review and approve"| Merge
        Merge --> |"triggers"| DocGen
        DocGen --> Deploy
    end
```

## Relationship to Testing and Type Checking

The API documentation generation system works in conjunction with Deep Lake's type checking and testing infrastructure to ensure documentation accuracy:

- **Static Type Checking**: mypy validation helps ensure type annotations in docstrings are accurate
- **Testing**: Comprehensive tests help ensure examples in docstrings remain functional
- **Code Standards**: Black formatting keeps code and docstrings consistently formatted

```mermaid
flowchart TD
    subgraph "Code Quality Infrastructure"
        Code["Python Code"]
        
        Code --> Linting["Black Formatting"]
        Code --> StaticTyping["mypy Type Checking"]
        Code --> Testing["pytest Tests"]
        Code --> DocGen["pdoc3 Documentation"]
        
        Linting & StaticTyping & Testing --> Quality["Code Quality"]
        Quality --> |"improves"| DocGen
    end
```

Sources: [CONTRIBUTING.md:3-17]()

## Conclusion

Deep Lake's API documentation generation system uses pdoc3 to create comprehensive, accessible documentation from Google-style docstrings in the codebase. This documentation serves as a critical reference for developers working with Deep Lake, enabling them to understand and effectively use the library's capabilities.

The generated documentation captures class and function signatures, type information, descriptions, and examples, presenting them in an organized HTML format that mirrors the module structure of the codebase.