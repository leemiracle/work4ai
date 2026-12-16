<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 1 Overview · fetched 2026-11-16 -->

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

