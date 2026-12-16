<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 5 Storage Systems · fetched 2026-11-19 -->

# Storage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/__init__.py](qanything_kernel/__init__.py)
- [qanything_kernel/connector/database/faiss/__init__.py](qanything_kernel/connector/database/faiss/__init__.py)
- [qanything_kernel/connector/database/faiss/faiss_client.py](qanything_kernel/connector/database/faiss/faiss_client.py)
- [qanything_kernel/connector/database/milvus/__init__.py](qanything_kernel/connector/database/milvus/__init__.py)
- [qanything_kernel/connector/database/milvus/milvus_client.py](qanything_kernel/connector/database/milvus/milvus_client.py)
- [qanything_kernel/utils/loader/image_loader.py](qanything_kernel/utils/loader/image_loader.py)
- [qanything_kernel/utils/loader/pdf_loader.py](qanything_kernel/utils/loader/pdf_loader.py)

</details>



This document provides a comprehensive overview of the storage systems used in QAnything, a document question-answering system. It details the various types of storage components, their specific roles within the architecture, and how they interoperate to support efficient document querying capabilities.

QAnything employs multiple specialized storage systems working together to provide high-performance and scalable document storage and retrieval.

## Storage Architecture Overview

QAnything utilizes a multi-storage approach to efficiently handle different types of data:

```mermaid
flowchart TD
    A["User Query"] --> B["QAnything Core System"]
    
    subgraph "Storage Layer"
        C["Milvus/FAISS"] --> |"Vector Embeddings"| B
        D["MySQL"] --> |"Metadata & Relationships"| B
        E["Elasticsearch"] --> |"Keyword Search"| B
        F["File System/MinIO"] --> |"Raw Document Storage"| B
    end
    
    B --> G["Query Response"]
    
    H["Document Processing Pipeline"] --> C
    H --> D
    H --> E
    H --> F
    
    classDef storageClass stroke:#333,stroke-width:2px
    class C,D,E,F storageClass
```

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py](), [qanything_kernel/connector/database/faiss/faiss_client.py]()

## Vector Storage

QAnything implements two vector database options for storing and retrieving document embeddings:

### Milvus Vector Database

The primary vector database used by QAnything is Milvus, an open-source vector database designed for similarity search. Document chunks are embedded and stored in Milvus for efficient semantic retrieval.

```mermaid
flowchart TB
    subgraph "MilvusClient"
        A["Search Interface"] 
        B["Document Embedding Storage"]
        C["Partitioning by Knowledge Base"]
        D["Document Expansion Logic"]
    end
    
    E["Document Embeddings"] --> B
    A --> |"Vector Search"| F["Search Results"]
    
    subgraph "Milvus Schema"
        G["chunk_id (Primary Key)"]
        H["file_id"]
        I["file_name"]
        J["file_path"]
        K["timestamp"]
        L["content"]
        M["embedding (Vector[768])"]
        N["source_info"]
    end
```

The Milvus client implementation contains:
- Collection management with partitioning by knowledge base ID
- Vector search with L2 distance metric
- Asynchronous search capability
- Document expansion to merge adjacent chunks
- Integration with a caching mechanism for performance

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:26-67](), [qanything_kernel/connector/database/milvus/milvus_client.py:134-168]()

### FAISS Vector Storage (Alternative)

FAISS (Facebook AI Similarity Search) is provided as an alternative vector storage option, primarily for local deployment and environments where Milvus is not available.

```mermaid
flowchart TB
    subgraph "FaissClient"
        A["Search Interface"]
        B["Local Index Storage"]
        C["Document Merging Logic"]
        D["MySQL Integration"]
    end
    
    E["Document Embeddings"] --> B
    A --> |"Vector Search"| F["Search Results"]
    D --> G["KnowledgeBaseManager"]
    
    subgraph "FAISS Storage Structure"
        H["Local File System"] 
        I["In-Memory Index"]
        J["Document Store"]
    end
    
    B --> H
    B --> I
    B --> J
```

The FAISS implementation includes:
- Local file-based storage of vector indexes
- Knowledge base partitioning
- LRU caching for index loading
- Integration with MySQL for metadata storage
- Document merging capabilities

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:44-73](), [qanything_kernel/connector/database/faiss/faiss_client.py:74-90]()

## Metadata Storage with MySQL

MySQL serves as the relational database for storing and managing metadata about knowledge bases, files, chunks, and user interactions.

```mermaid
flowchart TD
    subgraph "MySQL Database"
        A["Knowledge Bases"]
        B["Files"]
        C["Document Chunks"]
        D["QA Logs"]
        E["Bots Configuration"]
        F["FAQs"]
    end
    
    G["KnowledgeBaseManager"] --> A
    G --> B
    G --> C
    
    H["FaissClient"] --> G
    I["Document Processing"] --> G
    J["API Server"] --> G
```

Key MySQL tables include:
- Knowledge base metadata (name, description, creation time)
- File metadata (filename, status, upload time, knowledge base ID)
- Document chunk metadata (chunk ID, file ID, embedding ID)
- Query logs and interactions

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:8](), [qanything_kernel/connector/database/faiss/faiss_client.py:45-46]()

## Text Search with Elasticsearch

In addition to vector similarity search, QAnything employs Elasticsearch for keyword-based text search, enabling hybrid search capabilities.

```mermaid
flowchart TD
    subgraph "Elasticsearch"
        A["Document Text Content"]
        B["Indexing"]
        C["Keyword Search"]
    end
    
    D["Hybrid Search"] --> C
    D --> E["Vector Search (Milvus/FAISS)"]
    
    F["Search Results"] --> G["Result Merging"]
```

Elasticsearch provides:
- Full-text search capabilities
- Complementary search results to vector similarity search
- Support for hybrid search strategies

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:86-110]()

## Raw File Storage

Original document files are stored in the file system or MinIO object storage, with references maintained in the MySQL database.

```mermaid
flowchart TD
    subgraph "File Storage"
        A["MinIO Object Storage"]
        B["Local File System"]
    end
    
    C["Document Upload"] --> A
    C --> B
    
    D["PDF Parser Server"] --> A
    E["OCR Server"] --> A
    
    F["Document Loaders"] --> G["Document Processing"]
    
    subgraph "Document Loaders"
        H["PDF Loader"]
        I["Image Loader"]
        J["Text Loader"]
        K["Office Loader"]
    end
```

The storage layer handles:
- PDF documents
- Image files with OCR processing
- Office documents (Word, Excel)
- Text and Markdown files
- URLs and web content

Sources: [qanything_kernel/utils/loader/pdf_loader.py:12-49](), [qanything_kernel/utils/loader/image_loader.py:11-25]()

## Storage Integration Workflow

The following diagram illustrates how the different storage systems integrate during document processing and query answering:

```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "Processing Pipeline"
    participant M as "MySQL"
    participant V as "Vector DB (Milvus/FAISS)"
    participant E as "Elasticsearch"
    participant F as "File Storage"
    participant Q as "Query Engine"
    
    U->>P: Upload Document
    P->>F: Store Raw File
    P->>M: Create File Metadata
    P->>P: Extract & Chunk Text
    P->>P: Generate Embeddings
    P->>V: Store Vector Embeddings
    P->>E: Index Text Content
    P->>M: Update Processing Status
    
    U->>Q: Ask Question
    Q->>V: Vector Similarity Search
    Q->>E: Keyword Search (Optional)
    Q->>Q: Merge Results
    Q->>M: Log Interaction
    Q->>U: Return Answer
```

The storage integration process includes:
1. Document upload and initial storage in raw format
2. Document processing and chunking
3. Vector embedding generation
4. Storage in multiple specialized databases
5. Retrieval via hybrid search methods
6. Results aggregation and formatting

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:77-114](), [qanything_kernel/connector/database/faiss/faiss_client.py:91-109]()

## Data Models and Schema

The following table outlines the key data models and their storage locations:

| Data Model | Storage System | Key Fields | Purpose |
|------------|----------------|------------|---------|
| Knowledge Base | MySQL | id, name, description, create_time | Organizing collections of documents |
| File | MySQL | id, name, path, size, kb_id, status | Tracking uploaded documents |
| Document Chunk | Milvus/FAISS | chunk_id, file_id, content, embedding | Storing vectorized document fragments |
| Document Chunk | Elasticsearch | chunk_id, file_id, content | Enabling keyword search |
| Raw File | File System/MinIO | Binary data | Preserving original documents |
| Query Log | MySQL | query, response, kb_id, timestamp | Tracking user interactions |

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:64-73](), [qanything_kernel/connector/database/faiss/faiss_client.py:118-126]()

## Storage System Configuration

QAnything storage systems can be configured through environment variables and configuration files. Key configuration parameters include:

- Milvus connection settings (host, port)
- FAISS location and cache size
- MySQL connection parameters
- Vector dimensionality (default: 768)
- Search parameters (top-k, threshold)

The storage systems are containerized using Docker, with connection parameters managed through the deployment configuration.

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:10-38](), [qanything_kernel/connector/database/faiss/faiss_client.py:4-17]()

## Storage System Selection

QAnything supports two primary vector storage backends (Milvus and FAISS), selected based on deployment requirements:

- **Milvus**: Recommended for production deployments with high scalability needs
- **FAISS**: Suitable for local deployments or smaller-scale applications

Both implementations support the core functionality needed for vector similarity search, with consistent interfaces for document retrieval.

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py](), [qanything_kernel/connector/database/faiss/faiss_client.py]()

---

