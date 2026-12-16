# Page: QAnything Overview

# QAnything Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)

</details>



QAnything (**Q**uestion and **A**nswer based on **A**nything) is a local knowledge base question-answering system designed to support a wide range of file formats and databases, allowing for offline installation and use. The system enables users to upload documents of various formats and receive accurate, fast, and reliable answers to their questions based on the content of those documents.

This overview provides a high-level introduction to QAnything's architecture, components, and functionality. For more detailed information on specific features, see [Key Features](#1.1) and for hardware and software requirements, see [System Requirements](#1.2).

## System Architecture

QAnything employs a modular architecture with specialized components for document processing, knowledge storage, retrieval, and answer generation. The key innovation is its two-stage retrieval approach, which maintains high accuracy even as the knowledge base grows.

### Overall System Architecture

```mermaid
graph TD
    Client["Client/User"] -->|"HTTP Requests"| Frontend["Web UI/Frontend"]
    Client -->|"Script/API Calls"| API["API Endpoints"]
    
    Frontend -->|"API Calls"| QAServer["Sanic API Server"]
    API --> QAServer
    
    QAServer --> LocalDocQA["LocalDocQA Core"]
    
    subgraph "Document Processing"
        InsertServer["Insert Files Server"]
        EmbedServer["Embedding Server"]
        RerankServer["Rerank Server"]
        PDFServer["PDF Parser Server"]
        OCRServer["OCR Server"]
    end
    
    LocalDocQA --> InsertServer
    LocalDocQA --> EmbedServer
    LocalDocQA --> RerankServer
    InsertServer --> PDFServer
    InsertServer --> OCRServer
    InsertServer --> EmbedServer
    
    subgraph "Storage Systems"
        VectorDB[("Milvus Vector DB")]
        RelationalDB[("MySQL Database")]
        TextSearchDB[("Elasticsearch")]
        ObjectStorage[("MinIO")]
    end
    
    LocalDocQA --> VectorDB
    LocalDocQA --> RelationalDB
    LocalDocQA --> TextSearchDB
    PDFServer --> ObjectStorage
    OCRServer --> ObjectStorage
    
    subgraph "LLM Integration"
        LLMConnector["LLM Connector"]
        OpenAILLM["OpenAI LLM"]
        LocalLLM["QwenLM/FastChat"]
    end
    
    LocalDocQA --> LLMConnector
    LLMConnector --> OpenAILLM
    LLMConnector --> LocalLLM
```

Sources: 
- [README.md:104-128]()

### Two-Stage Retrieval Architecture

QAnything's key innovation is its two-stage retrieval approach that maintains high accuracy even as the knowledge base grows.

```mermaid
sequenceDiagram
    participant User
    participant APIHandler as "handler.py"
    participant LocalDocQA as "local_doc_qa.py"
    participant Retriever as "ParentRetriever"
    participant Milvus
    participant ElasticSearch
    participant Rerank as "YouDaoRerank"
    participant LLM

    User->>APIHandler: POST /api/local_doc_qa/local_doc_chat
    APIHandler->>LocalDocQA: get_knowledge_based_answer(...)
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents(query, kb_ids, ...)
    Retriever->>Milvus: Vector search
    Milvus-->>Retriever: Vector search results
    
    alt Hybrid Search Enabled
        Retriever->>ElasticSearch: Keyword search
        ElasticSearch-->>Retriever: Keyword search results
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>LocalDocQA: Retrieved documents
    
    alt Rerank Enabled
        LocalDocQA->>Rerank: arerank_documents(query, documents)
        Rerank-->>LocalDocQA: Reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents(...)
    LocalDocQA->>LocalDocQA: generate_prompt(query, source_docs, prompt_template)
    
    LocalDocQA->>LLM: generatorAnswer(prompt, history, streaming)
    
    loop For each token from LLM
        LLM-->>LocalDocQA: token
        LocalDocQA-->>APIHandler: streaming response
        APIHandler-->>User: streaming response chunk
    end
    
    LocalDocQA->>APIHandler: final response
    APIHandler->>User: complete answer
```

Sources:
- [README.md:130-139]()
- [docs/API.md:480-607]()

The two-stage process involves:
1. **First Stage (Embedding)**: The query is embedded into a vector space using BCEmbedding, and similar chunks are retrieved from the vector database.
2. **Second Stage (Reranking)**: The retrieved chunks are reranked using a specialized reranker model to improve relevance ordering.

This approach solves the problem of retrieval degradation with large knowledge bases - as more data is added to the system, the performance actually improves rather than degrades.

## Document Processing Pipeline

The document processing pipeline handles various file formats and prepares them for storage and retrieval.

```mermaid
flowchart TD
    Client["Client"] -->|"Upload File"| UploadEndpoint["/api/local_doc_qa/upload_files"]
    
    UploadEndpoint -->|"Store in DB"| MySQL[("MySQL DB")]
    
    InsertFilesServer["Insert Files Server"] -->|"Poll for new files"| MySQL
    
    subgraph "Document Processing"
        InsertFilesServer -->|"Process File"| LocalFileForInsert["LocalFileForInsert"]
        LocalFileForInsert -->|"Split File"| Splitter["Document Splitter"]
        
        Splitter -->|"By File Type"| FileTypeRouter{"File Type?"}
        FileTypeRouter -->|"PDF"| PDFParser["PDF Parser"]
        FileTypeRouter -->|"Image"| OCR["OCR Service"]
        FileTypeRouter -->|"Text/Markdown"| TextParser["Text Parser"]
        FileTypeRouter -->|"Excel/Word"| OfficeParser["Office Parser"]
        FileTypeRouter -->|"URL"| URLFetcher["URL Fetcher"]
        
        PDFParser --> Documents["Document Chunks"]
        OCR --> Documents
        TextParser --> Documents
        OfficeParser --> Documents
        URLFetcher --> Documents
    end
    
    Documents -->|"Generate Embeddings"| EmbeddingServer["Embedding Server"]
    EmbeddingServer -->|"Store Vectors"| Milvus[("Milvus Vector DB")]
    EmbeddingServer -->|"Index Text"| ElasticSearch[("ElasticSearch")]
    
    InsertFilesServer -->|"Update Status"| MySQL
```

Sources:
- [README.md:246-266]()
- [docs/API.md:166-297]()

The document processing workflow:
1. Files are uploaded through the API and initially stored in MySQL with a "gray" status
2. The Insert Files Server processes files asynchronously
3. Based on file type, documents are routed to specialized parsers (PDF, OCR, etc.)
4. Documents are split into chunks
5. The Embedding Server generates vector embeddings for each chunk
6. Vectors are stored in Milvus and indexed in Elasticsearch
7. File status is updated in MySQL

## Core Components

### LocalDocQA Core

The LocalDocQA core is the central component of QAnything, orchestrating document processing, retrieval, and answer generation.

Key responsibilities include:
- Managing knowledge bases and files
- Processing and indexing documents
- Retrieving relevant document chunks
- Generating answers using LLM integration
- Handling reranking and context preparation

Sources:
- [README.md:104-128]()

### Sanic API Server

The API server is built using the Sanic framework and provides HTTP endpoints for interacting with QAnything. The API supports various operations including:

| Endpoint Category | Example Endpoints | Purpose |
|-------------------|-------------------|---------|
| Knowledge Base Management | `/api/local_doc_qa/new_knowledge_base` | Create and manage knowledge bases |
| File Management | `/api/local_doc_qa/upload_files` | Upload and manage files |
| Question Answering | `/api/local_doc_qa/local_doc_chat` | Perform question answering |
| Bot Management | `/api/local_doc_qa/create_bot` | Manage custom bots |
| FAQ Management | `/api/local_doc_qa/upload_faqs` | Manage FAQs |

Sources:
- [docs/API.md:1-102]()

### Storage Systems

QAnything uses multiple storage systems for different types of data:

| Storage System | Purpose | Data Stored |
|----------------|---------|-------------|
| MySQL | Relational data | Knowledge bases, file metadata, user data, QA logs |
| Milvus | Vector database | Document embeddings for semantic search |
| Elasticsearch | Text search | Indexed document content for keyword search |
| MinIO | Object storage | Raw files and extracted content |

Sources:
- [README.md:104-128]()

### LLM Integration

QAnything provides flexible integration with Large Language Models, supporting both cloud-based and local options:

- **OpenAI API**: Connect to OpenAI models or compatible API services
- **Local LLM**: Use locally deployed models through FastChat or other interfaces
- **Customizable Parameters**: Configure context length, temperature, top_p, etc.
- **Streaming Support**: Enable token-by-token streaming responses

The system is optimized to work with QwenLM, but supports any OpenAI API-compatible service, including Ollama and DashScope.

Sources:
- [README.md:175-178]()
- [FAQ_zh.md:6-27]()

## Deployment Architecture

QAnything is deployed using Docker Compose for ease of setup and configuration:

```mermaid
graph TD
    subgraph "User Environment"
        runsh["run.sh Script"]
        User["User"]
    end
    
    User -->|"Executes"| runsh
    runsh -->|"Configures"| DockerCompose["Docker Compose"]
    
    DockerCompose -->|"Starts"| Containers
    
    subgraph "Containers"
        QAnything["QAnything Container"]
        Milvus["Milvus Container"]
        MySQL["MySQL Container"]
        ElasticSearch["Elasticsearch Container"]
        Etcd["Etcd Container"]
        MinIO["MinIO Container"]
    end
    
    subgraph "QAnything Container Services"
        QAnything -->|"Runs"| EntrypointSh["entrypoint.sh"]
        EntrypointSh -->|"Starts"| Services
        
        subgraph "Services"
            MainServer["Main Sanic API Server"]
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser Server"]
            OCRServer["OCR Server"]
        end
    end
    
    QAnything --> Milvus
    QAnything --> MySQL
    QAnything --> ElasticSearch
    Milvus --> Etcd
    Milvus --> MinIO
```

Sources:
- [README.md:312-347]()

The deployment workflow:
1. Users run the provided script for their platform (Linux, macOS, or Windows)
2. Docker Compose launches the necessary containers
3. The QAnything container starts multiple services that work together
4. Each service connects to the appropriate databases and storage systems

## Supported File Types

QAnything supports a wide range of file formats:

| File Type | Extensions | Processing Method |
|-----------|------------|-------------------|
| PDF | .pdf | PDF Parser |
| Word | .docx | Office Parser |
| PowerPoint | .pptx | Office Parser |
| Excel | .xlsx | Office Parser |
| Markdown | .md | Text Parser |
| Text | .txt | Text Parser |
| Images | .jpg, .jpeg, .png | OCR Service |
| Email | .eml | Text Parser |
| CSV | .csv | Text Parser |
| Web | URLs | Web Parser |

Sources:
- [README.md:105-110]()

## Operating Modes

QAnything supports several operating modes to accommodate different use cases:

1. **Standard Knowledge Base Mode**: Create knowledge bases, upload files, and ask questions
2. **Quick Start Mode**: Immediate question answering without creating knowledge bases first
3. **Fileless Chat Mode**: Chat with LLM without knowledge base references
4. **Retrieval-Only Mode**: Return search results without LLM-generated answers
5. **Custom Bot Mode**: Create specialized bots with specific knowledge bases and personalities

Sources:
- [README.md:112-121]()
- [README.md:224-231]()

## System Requirements

| Resource | Minimum Requirement |
|----------|---------------------|
| RAM | ≥ 20GB |
| Docker version | ≥ 20.10.5 |
| Docker Compose version | ≥ 2.23.3 |
| Operating Systems | Linux, macOS, Windows |

Sources:
- [README.md:312-318]()

## API Interface

QAnything provides a comprehensive API for integrating with other systems. The main API endpoint for question answering is `/api/local_doc_qa/local_doc_chat`, which accepts parameters for knowledge base IDs, the question, chat history, and various configuration options.

A typical API request for question answering includes:
- User ID
- Knowledge base IDs
- Question text
- Optional chat history
- Configuration parameters (streaming, reranking, etc.)
- LLM parameters (API base, API key, model name, etc.)

Responses include the answer text, source documents, and timing information.

Sources:
- [docs/API.md:480-607]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)

</details>



This document outlines the core capabilities and technical features of QAnything, a local knowledge base question-answering system designed to support a wide range of file formats and databases. For information about system requirements, see [System Requirements](#1.2).

## Data Security and Offline Usage

QAnything prioritizes data security by enabling complete offline installation and usage:

- All processing happens on-premises with no data leaving your local environment
- Supports installation and use without an internet connection ("unplugging the network cable")
- Provides offline LLM inference through local models or API-compatible services like Ollama

Sources: [README.md:109-121](), [README_zh.md:110-115]()

## Multi-format Document Support

QAnything supports numerous file types with high parsing success rates:

| Format Type | Supported Formats |
|-------------|-------------------|
| Documents   | PDF (pdf), Word (docx), Markdown (md), TXT (txt) |
| Presentations | PowerPoint (pptx) |
| Spreadsheets | Excel (xlsx), CSV (csv) |
| Images      | JPG, JPEG, PNG |
| Others      | Email (eml), Web links (html) |

The system employs specialized parsers to handle complex document structures:
- Multi-column text in PDFs
- Tables spanning multiple pages 
- Images embedded within documents
- Complex formatting in Excel spreadsheets
- Cross-page content and semantic continuity

Version 2.0 has significantly improved parsing capabilities, including better handling of tables, columned text, and document structure preservation.

Sources: [README.md:106-107](), [README.md:243-309](), [README_zh.md:106-107](), [README_zh.md:249-308]()

### Document Processing Pipeline

```mermaid
flowchart TD
    Upload["User Upload"] --> Storage["MySQL (gray status)"]
    Storage --> InsertServer["Insert Files Server"]
    InsertServer --> FileType{"File Type?"}
    
    FileType -->|"PDF"| PDFParser["PDF Parser Server"]
    FileType -->|"Image"| OCRServer["OCR Server"]
    FileType -->|"Text/Markdown"| TextParser["Text Parser"]
    FileType -->|"Excel/Word"| OfficeParser["Office Parser"]
    FileType -->|"URL"| URLFetcher["URL Fetcher"]
    
    PDFParser --> Chunks["Document Chunks"]
    OCRServer --> Chunks
    TextParser --> Chunks
    OfficeParser --> Chunks
    URLFetcher --> Chunks
    
    Chunks --> EmbedServer["Embedding Server (BCEmbedding)"]
    EmbedServer --> VectorDB["Milvus Vector DB"]
    EmbedServer --> TextSearchDB["Elasticsearch"]
    
    InsertServer --> StatusUpdate["Update Status in MySQL (green)"]
```

Sources: [README.md:125-128](), [README_zh.md:117-127]()

## Two-Stage Retrieval Architecture

QAnything employs a two-stage retrieval architecture that solves the problem of retrieval degradation as data volume increases:

### Two-Stage Retrieval Process

```mermaid
sequenceDiagram
    participant User
    participant APIHandler as "Handler (Sanic API)"
    participant LocalDocQA as "LocalDocQA Core"
    participant Retriever as "ParentRetriever"
    participant Milvus
    participant ElasticSearch
    participant Reranker as "BCE Reranker"
    participant LLM
    
    User->>APIHandler: Submit query
    APIHandler->>LocalDocQA: get_knowledge_based_answer(...)
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    Note right of LocalDocQA: First Stage Retrieval
    
    LocalDocQA->>Retriever: get_source_documents(query, kb_ids, ...)
    Retriever->>Milvus: Vector search
    Milvus-->>Retriever: Vector search results
    
    alt Hybrid Search Enabled
        Retriever->>ElasticSearch: Keyword search
        ElasticSearch-->>Retriever: Keyword search results
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>LocalDocQA: Retrieved documents
    
    Note right of LocalDocQA: Second Stage Retrieval
    
    alt Rerank Enabled
        LocalDocQA->>Reranker: arerank_documents(query, documents)
        Reranker-->>LocalDocQA: Reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents(...)
    LocalDocQA->>LocalDocQA: generate_prompt(query, source_docs, template)
    
    LocalDocQA->>LLM: generatorAnswer(prompt, history, streaming)
    
    loop For each token from LLM
        LLM-->>LocalDocQA: token
        LocalDocQA-->>APIHandler: streaming response
        APIHandler-->>User: streaming response chunk
    end
    
    LocalDocQA->>APIHandler: final response with sources
    APIHandler->>User: complete answer
```

The system comprises two key retrieval components:

1. **First Stage: Vector Embedding Retrieval**
   - Uses BCEmbedding for efficient semantic representation
   - High performance on MTEB evaluations
   - Optional hybrid search combining vector and keyword search

2. **Second Stage: Reranking**
   - Further refines retrieval results with BCE Reranker
   - Improves accuracy as data volume increases
   - State-of-the-art performance when combined with BCEmbedding

This approach enables better performance with larger knowledge bases—"the more data, the better the effect"—which differentiates it from single-stage retrieval systems.

Sources: [README.md:129-173](), [README_zh.md:122-166]()

## Cross-language Capabilities

QAnything offers strong cross-language question answering abilities:

- Supports querying in one language and retrieving information from documents in another language
- Seamlessly switches between Chinese and English for both questions and answers
- High bilingual and cross-lingual proficiency through BCEmbedding
- Eliminates semantic retrieval barriers between Chinese and English languages

The system uses BCEmbedding which outperforms other embedding models in bilingual scenarios, as demonstrated in MTEB benchmark results:

| Model | Retrieval | STS | PairClassification | Classification | Reranking | Clustering | Avg |
|-------------------------------|:--------:|:--------:|:--------:|:--------:|:--------:|:--------:|:--------:|
| bge-base-en-v1.5 | 37.14 | 55.06 | 75.45 | 59.73 | 43.05 | 37.74 | 47.20 |
| bge-large-zh-v1.5 | 47.54 | 64.73 | **79.14** | 64.19 | 55.88 | 33.26 | 54.21 |
| **bce-embedding-base_v1** | **57.60** | **65.73** | 74.96 | **69.00** | **57.29** | **38.95** | **59.43** |

Sources: [README.md:116-117](), [README.md:136-147](), [README_zh.md:112](), [README_zh.md:129-144]()

## Hardware Compatibility

QAnything is designed for accessibility across various hardware configurations:

- Runs in a pure CPU environment by default
- Supports Windows, Mac, and Linux platforms
- Minimal external dependencies (only Docker required)
- Optimized for resource efficiency in version 2.0

The system architecture has been redesigned to reduce resource requirements while maintaining high performance:

| Resource | Previous Version | Version 2.0 |
|----------|-----------------|-------------|
| Docker Image Size | 18.94GB (compressed) | 4.88GB (compressed) |
| RAM Requirement | Varies | >= 20GB |
| GPU | Optional | Not required (fully migrated to CPU) |

Sources: [README.md:118-120](), [README.md:214-232](), [README_zh.md:114](), [README_zh.md:202-205](), [README_zh.md:230-231]()

## User Experience Features

QAnything offers several modes to accommodate different usage scenarios:

1. **Quick Start Mode**
   - No need to create a knowledge base first
   - Upload files and ask questions immediately
   - Similar to Kimi interface

2. **Fileless Chat Mode**
   - Interact with the LLM without document retrieval
   - General-purpose conversational Q&A

3. **Retrieval-only Mode**
   - Returns search results without LLM-generated answers
   - Useful for data exploration and verification

4. **Custom Bot Mode**
   - Create customized bots with specific knowledge domains
   - Configure bot behavior with specialized instructions
   - Bot roles can have their own model parameters

The system also provides extensive analytics and visualization features:

- Display of upload progress for all files in a knowledge base
- Time consumption breakdown for each processing stage
- Token usage statistics
- Content visualization with manual editing capabilities for document chunks
- Question and answer record saving (including as images)

Sources: [README.md:120-121](), [README.md:229-250](), [README_zh.md:115-116](), [README_zh.md:221-240]()

## Integration Capabilities

QAnything offers flexible integration options:

- Compatible with OpenAI API and other LLM services (including Ollama)
- Independent microservices for embedding, reranking, OCR, and PDF parsing
- Comprehensive API for automated workflows
- Front-end configuration for API connections and model parameters

### System Architecture

```mermaid
graph TD
    Client["Client/User"] --> |"HTTP Requests"| Frontend["Web UI/Frontend"]
    Client --> |"API Calls"| APIServer["Sanic API Server"]
    
    Frontend --> |"API Calls"| APIServer
    
    subgraph "Core Components"
        APIServer --> LocalDocQA["LocalDocQA Core"]
        LocalDocQA --> LLMConnector["LLM Connector"]
        LocalDocQA --> RetrievalManager["Retrieval Manager"]
    end
    
    subgraph "Document Processing Services"
        InsertServer["Insert Files Server"]
        EmbedServer["Embedding Server"]
        RerankServer["Rerank Server"]
        PDFServer["PDF Parser Server"]
        OCRServer["OCR Server"]
    end
    
    LocalDocQA --> InsertServer
    LocalDocQA --> EmbedServer
    LocalDocQA --> RerankServer
    InsertServer --> PDFServer
    InsertServer --> OCRServer
    
    subgraph "External LLM Services"
        LLMConnector --> OpenAIAPI["OpenAI API"]
        LLMConnector --> OllamaAPI["Ollama API"]
        LLMConnector --> OtherAPI["Other API-Compatible Services"]
    end
    
    subgraph "Storage Systems"
        LocalDocQA --> VectorDB["Milvus/FAISS Vector DB"]
        LocalDocQA --> TextSearchDB["Elasticsearch"]
        LocalDocQA --> MetadataDB["MySQL Database"]
        PDFServer --> ObjectStorage["MinIO"]
    end
```

The comprehensive API system allows developers to:
- Create and manage knowledge bases
- Upload and process documents
- Query knowledge bases with various parameters
- Configure custom bots
- Manage FAQs
- Retrieve QA logs
- View and edit document chunks

Sources: [README.md:201-232](), [README_zh.md:192-222](), [docs/API.md:1-106]()

## Additional Features

- **Hybrid Search**: Combines vector search (BCEmbedding) with keyword search (BM25) for improved retrieval
- **Web Search**: Supports online search in addition to local knowledge bases
- **FAQ System**: Create and manage frequently asked questions
- **File Traceability**: Document sources can be directly accessed from answers
- **Question and Answer Logs**: Searchable history of past interactions
- **Chunk Editing**: Manual editing of parsed document chunks for quality improvement

Sources: [README.md:214-222](), [README_zh.md:202-221]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [run.sh](run.sh)

</details>



This document outlines the hardware, software, and system requirements needed to successfully run QAnything. It provides comprehensive guidance on both the minimum and recommended specifications for deploying QAnything in various environments.

For information about installing and configuring QAnything, please refer to the [Deployment Guide](#6).

## Hardware Requirements

### Minimum Hardware Specifications

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|------------|
| RAM       | 20GB                | 32GB+      |
| CPU       | Multi-core processor| 8+ cores   |
| Disk Space| 10GB+ for system    | 50GB+      |
| GPU       | Not required        | Optional   |

QAnything version 2.0.0 is designed to run entirely on CPU, making it accessible without specialized hardware. Earlier versions required GPU support for local LLM inference.

Sources: [README.md:322-326](), [README_zh.md:313-318]()

### Hardware Considerations

* **Memory Usage**: QAnything uses several memory-intensive services including vector databases, embedding generation, and document processing
* **CPU Resources**: Performance scales with available CPU cores, especially for document processing operations
* **Storage**: Additional space is required for uploaded documents, vector embeddings, and indexes
* **Network**: Internet connection required for API-based LLM services (optional in offline mode)

## Software Requirements

### Operating System Support

QAnything supports the following operating systems:

* **Linux**: All major distributions (Ubuntu, CentOS, OpenCloudOS, etc.)
* **macOS**: Including support for M-series (Apple Silicon) chips
* **Windows**: Native support in v2.0.0 without requiring Windows Subsystem for Linux (WSL)

### Docker Environment

QAnything is deployed using Docker and requires:

| System    | Requirement         | Minimum Version |
|-----------|---------------------|-----------------|
| Linux/Mac | Docker              | 20.10.5+        |
| Linux/Mac | Docker Compose      | 2.23.3+         |
| Windows   | Docker Desktop      | 4.26.1+ (131620)|

Sources: [README.md:322-326](), [README_zh.md:313-318]()

## Deployment Architecture

The following diagram illustrates the overall deployment architecture and component requirements:

```mermaid
graph TD
    subgraph "User Environment"
        User["User"]
        DockerCompose["Docker Compose"]
    end
    
    subgraph "Core Containers"
        QAnythingContainer["qanything_local container"]
        MilvusContainer["milvus container"]
        MySQLContainer["mysql container"]
        ESContainer["elasticsearch container"]
        MinIOContainer["minio container"]
        EtcdContainer["etcd container"]
    end
    
    subgraph "QAnything Services"
        MainServer["main_server (Sanic API)"]
        InsertServer["insert_files_server"]
        EmbedServer["embedding_server (BCEmbedding)"]
        RerankServer["rerank_server (BCE Reranker)"]
        PDFServer["pdf_parser_server"]
        OCRServer["ocr_server"]
    end
    
    subgraph "Storage Systems"
        VectorDB[("Milvus Vector DB\n(VectorStoreMilvusClient)")]
        RelationalDB[("MySQL DB\n(KnowledgeBaseManager)")]
        TextSearchDB[("Elasticsearch\n(StoreElasticSearchClient)")]
        ObjectStore[("MinIO\n(Object Storage)")]
    end
    
    subgraph "LLM Integration"
        OpenAIAPI["OpenAILLM class"]
        LocalLLM["Local LLM via ollama"]
    end
    
    User --> DockerCompose
    DockerCompose --> QAnythingContainer
    DockerCompose --> MilvusContainer
    DockerCompose --> MySQLContainer
    DockerCompose --> ESContainer
    DockerCompose --> MinIOContainer
    DockerCompose --> EtcdContainer
    
    QAnythingContainer --> MainServer
    QAnythingContainer --> InsertServer
    QAnythingContainer --> EmbedServer
    QAnythingContainer --> RerankServer
    QAnythingContainer --> PDFServer
    QAnythingContainer --> OCRServer
    
    MilvusContainer --> VectorDB
    MilvusContainer --> EtcdContainer
    MySQLContainer --> RelationalDB
    ESContainer --> TextSearchDB
    MinIOContainer --> ObjectStore
    
    InsertServer --> PDFServer
    InsertServer --> OCRServer
    InsertServer --> EmbedServer
    
    MainServer --> OpenAIAPI
    MainServer --> LocalLLM
    
    EmbedServer --> VectorDB
    EmbedServer --> TextSearchDB
    InsertServer --> RelationalDB
    PDFServer --> ObjectStore
```

Sources: [README.md:126-132](), [README_zh.md:118-121](), [run.sh:82-90]()

## Memory Requirements by Component

This diagram shows the estimated memory allocation for the various components of QAnything:

```mermaid
graph LR
    subgraph "System Memory Distribution"
        Total["Total System: 20GB+ RAM"]
        Milvus["Milvus: 4-8GB"]
        MySQL["MySQL: 1-2GB"]
        ES["Elasticsearch: 2-4GB"]
        QAnything["QAnything Services: 6-8GB"]
        Other["Other Services: 1-2GB"]
    end
    
    Total --> Milvus
    Total --> MySQL
    Total --> ES
    Total --> QAnything
    Total --> Other
    
    subgraph "QAnything Services Memory"
        MainAPI["API Server: 1-2GB"]
        EmbeddingMem["Embedding Service: 2-3GB"]
        RerankMem["Rerank Service: 1-2GB"]
        OCRMem["OCR Service: 1-2GB"]
        ParserMem["PDF Parser: 1-2GB"]
    end
    
    QAnything --> MainAPI
    QAnything --> EmbeddingMem
    QAnything --> RerankMem
    QAnything --> OCRMem
    QAnything --> ParserMem
```

## LLM Integration Requirements

QAnything supports integration with various Large Language Models (LLMs), with the following requirements:

### OpenAI API and Compatible Services

For using OpenAI API or compatible services, the following parameters are required:

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| api_base | URL endpoint for API | - | Yes |
| api_key | Authentication key | - | Yes |
| model | LLM model name | "gpt-3.5-turbo" | Yes |
| api_context_length | Maximum context window size | 16000 | Yes |
| max_token | Maximum output tokens | 512 | Yes |
| top_p | Sampling parameter | 0.99 | No |
| temperature | Temperature parameter | - | No |

Sources: [qanything_kernel/connector/llm/llm_for_openai_api.py:14-44]()

### Local LLM via ollama

For using ollama as a local LLM provider:

1. ollama must be installed and configured
2. Required models must be downloaded
3. ollama service must be accessible from QAnything container
4. For optimal performance, context window size should be configured (default is limited to 2048 tokens)

Sources: [FAQ_zh.md:15-26]()

## Storage System Requirements

QAnything uses multiple storage systems, each with specific roles:

| Storage System | Purpose | Implementation |
|----------------|---------|----------------|
| Vector Database | Store document embeddings for semantic search | Milvus |
| Relational Database | Store knowledge base metadata and file information | MySQL |
| Text Search Engine | Enable keyword and hybrid search | Elasticsearch |
| Object Storage | Store binary files and raw documents | MinIO |

## Network Requirements

### Online Mode
- Internet connection required for:
  - Using OpenAI API or other remote LLM services
  - Web search functionality (if enabled)
  - Accessing remote URLs for parsing

### Offline Mode
- Can operate completely offline after initial setup
- Requires local LLM deployment (e.g., ollama)
- All required Docker images must be pre-downloaded

Sources: [README.md:389-419](), [README_zh.md:420-448]()

## Supported File Formats

QAnything supports the following file formats for knowledge base creation:

| Category | File Formats | Service Used |
|----------|--------------|--------------|
| Documents | PDF (.pdf) | PDF Parser Server |
| Office | Word (.docx), PowerPoint (.pptx), Excel (.xlsx) | Document Parsers |
| Text | Markdown (.md), Text (.txt), CSV (.csv) | Text Parsers |
| Email | Email (.eml) | Email Parser |
| Images | JPG, JPEG, PNG | OCR Server |
| Web | HTML | Web Parser |

Sources: [README.md:106-107](), [README_zh.md:107]()

## Common System Issues and Troubleshooting

### Memory-Related Issues

**Symptom**: Errors during file parsing, model loading, or services failing to start.

**Solution**: 
- Ensure at least 20GB RAM is available
- Close unnecessary applications to free memory
- Check logs for specific memory-related errors

### ollama Connection Issues

**Symptom**: "Connection error" when using ollama as local LLM service.

**Solution**: 
1. Configure ollama to bind to 0.0.0.0 instead of 127.0.0.1
2. QAnything automatically configures network settings to access host services

Sources: [FAQ_zh.md:6-12]()

### Context Length Limitations

**Symptom**: Poor question answering performance with ollama models.

**Solution**: 
1. Increase the context window size of ollama models:
   ```bash
   ollama pull qwen2:72b-instruct
   ollama show --modelfile qwen2:72b-instruct > Modelfile
   # Edit Modelfile to add: PARAMETER num_ctx 32000
   ollama create -f Modelfile qwen2:72b_ctx32k
   ```
2. Update model name in frontend settings

Sources: [FAQ_zh.md:15-26]()

### Docker Compose Compatibility

**Symptom**: Error message about "services.qanything_local.deploy.resources.reservations"

**Solution**: Upgrade Docker Compose to v2.23.3 or higher

Sources: [run.sh:135-137](), [run.sh:151-153]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This page describes the overall architecture of the QAnything system, explaining its major components and how they interact to provide document-based question-answering capabilities. For information about specific features like two-stage retrieval, see [Two-Stage Retrieval Architecture](#2.1), and for information about core components, see [Core Components](#3).

## Overview

QAnything (Question and Answer based on Anything) is designed as a knowledge base question-answering system that supports a wide range of file formats. The system follows a microservices architecture with several independent components that work together to:

1. Process and store various document types
2. Convert documents into searchable vector embeddings 
3. Retrieve relevant document segments when queried
4. Generate accurate answers using large language models

The architecture prioritizes modularity, allowing each component to be independently scaled or replaced as needed.

Sources: [README.md:105-106](). [qanything_kernel/core/local_doc_qa.py:35-53]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        WebUI["Web UI\n(Browser Interface)"]
        API["API Endpoints"]
    end

    subgraph "API Server Layer"
        SanicServer["Sanic API Server\n(sanic_api.py)"]
        Handler["Request Handler\n(handler.py)"]
    end

    subgraph "Core Layer"
        LocalDocQA["LocalDocQA\n(local_doc_qa.py)"]
        Retriever["ParentRetriever"]
    end

    subgraph "Document Processing Services"
        InsertServer["Insert Files Server"]
        EmbedServer["Embedding Server\n(YouDaoEmbeddings)"]
        RerankServer["Rerank Server\n(YouDaoRerank)"]
        PDFServer["PDF Parser Server"]
        OCRServer["OCR Server"]
    end

    subgraph "Storage Layer"
        MySQL[(MySQL Database\n(KnowledgeBaseManager))]
        Milvus[(Milvus Vector DB\n(VectorStoreMilvusClient))]
        ElasticSearch[(Elasticsearch\n(StoreElasticSearchClient))]
        MinIO[(MinIO Object Storage)]
    end

    subgraph "LLM Layer"
        LLMConnector["LLM Connector"]
        ExternalLLM["External LLM APIs\n(OpenAI, etc.)"]
        LocalLLM["Local LLM Service\n(via Ollama, etc.)"]
    end

    %% Connections
    WebUI -->|HTTP Requests| SanicServer
    API -->|HTTP Requests| SanicServer
    SanicServer -->|Delegates| Handler
    Handler -->|Core Functions| LocalDocQA
    
    LocalDocQA -->|Retrieves Documents| Retriever
    Retriever -->|Vector Search| Milvus
    Retriever -->|Keyword Search| ElasticSearch
    
    LocalDocQA -->|Generates Embeddings| EmbedServer
    LocalDocQA -->|Reranks Results| RerankServer
    LocalDocQA -->|Manages Files| InsertServer
    LocalDocQA -->|Answers Generation| LLMConnector
    
    LLMConnector -->|External API| ExternalLLM
    LLMConnector -->|Local Service| LocalLLM
    
    InsertServer -->|Parses PDFs| PDFServer
    InsertServer -->|OCR for Images| OCRServer
    InsertServer -->|Vector Embeddings| EmbedServer
    
    LocalDocQA -->|Metadata Storage| MySQL
    PDFServer -->|Stores Files| MinIO
    OCRServer -->|Stores Files| MinIO
```

Sources: [README.md:124-129](), [qanything_kernel/qanything_server/sanic_api.py:18-100](), [qanything_kernel/core/local_doc_qa.py:68-75]()

## Components and Services

### API Server Layer

The API Server layer is built using the Sanic web framework and provides HTTP endpoints for all system functionalities. It consists of:

1. **Sanic API Server (sanic_api.py)**: Initializes the application, sets up routes, and starts the server. This component:
   - Registers all API endpoints
   - Initializes the LocalDocQA core component on server startup
   - Handles HTTP requests and responses

2. **Request Handler (handler.py)**: Contains all the handler functions for API endpoints, including:
   - Knowledge base management (creation, deletion, renaming)
   - File upload and management
   - Question-answering functionality
   - Bot management

The server exposes endpoints for creating knowledge bases, uploading documents, chatting with documents, and more. These endpoints are accessed by both the web UI and direct API clients.

Sources: [qanything_kernel/qanything_server/sanic_api.py:39-103](), [qanything_kernel/qanything_server/handler.py:35-104]()

### Core Layer

The Core Layer contains the main components responsible for processing documents, retrieving relevant content, and generating answers:

1. **LocalDocQA**: The central orchestrator of the system that:
   - Manages connections to databases and services
   - Processes questions and retrieves relevant document chunks
   - Handles the rewriting of questions based on chat history
   - Coordinates the two-stage retrieval process
   - Generates prompts for the LLM
   - Processes and returns answers

2. **ParentRetriever**: Responsible for document retrieval operations:
   - Interfaces with vector databases (Milvus) for semantic search
   - Interfaces with Elasticsearch for keyword search
   - Performs hybrid search combining vector and keyword searches
   - Merges and ranks results from multiple sources

The Core Layer acts as the brain of the system, connecting all components and implementing the core question-answering logic.

Sources: [qanything_kernel/core/local_doc_qa.py:35-75](), [qanything_kernel/core/local_doc_qa.py:110-139](), [qanything_kernel/core/local_doc_qa.py:418-589]()

### Document Processing Services

QAnything includes several specialized services for document processing:

1. **Insert Files Server**: Coordinates the document ingestion process by:
   - Polling for new files from MySQL
   - Routing files to appropriate parsers based on file type
   - Triggering embedding generation
   - Updating file status in the database

2. **Embedding Server (YouDaoEmbeddings)**: Converts text into vector embeddings using models optimized for bilingual and crosslingual capabilities (BCEmbedding)

3. **Rerank Server (YouDaoRerank)**: Implements the second stage of the retrieval process by:
   - Reranking retrieved documents based on relevance to the query
   - Filtering out low-scoring documents

4. **PDF Parser Server**: Specialized service for extracting text, tables, and images from PDF documents

5. **OCR Server**: Processes images to extract text using optical character recognition

These services run as independent components and can be scaled or replaced individually.

Sources: [README.md:130-133](), [qanything_kernel/core/local_doc_qa.py:70-71](), [qanything_kernel/connector/embedding/embedding_for_online_client.py]()

### Storage Layer

QAnything uses multiple storage systems for different types of data:

1. **MySQL Database (KnowledgeBaseManager)**:
   - Stores metadata about knowledge bases, files, and document chunks
   - Manages user information and question-answer logs
   - Tracks file processing status and history

2. **Milvus Vector Database (VectorStoreMilvusClient)**:
   - Stores vector embeddings of document chunks
   - Enables efficient similarity search for document retrieval
   - Organizes documents by knowledge base using partitions

3. **Elasticsearch (StoreElasticSearchClient)**:
   - Provides keyword-based search capabilities
   - Used for hybrid search in combination with vector search

4. **MinIO Object Storage**:
   - Stores raw document files
   - Stores extracted images from documents

Each storage system is accessed through client wrappers that abstract the underlying implementation details.

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:15-653](), [qanything_kernel/core/retriever/vectorstore.py](), [qanything_kernel/core/retriever/elasticsearchstore.py]()

### LLM Layer

The LLM (Large Language Model) Layer is responsible for generating answers based on retrieved documents:

1. **LLM Connector**: Abstraction layer that:
   - Manages connections to different LLM services
   - Handles prompt formatting
   - Processes streaming responses

2. **External LLM APIs**: Integration with external LLM services, particularly those compatible with the OpenAI API format

3. **Local LLM Service**: Support for local LLM deployments through services like Ollama

The system is designed to be model-agnostic, allowing users to configure and use different LLMs based on their needs and resources.

Sources: [qanything_kernel/connector/llm/openai_llm.py](), [qanything_kernel/core/local_doc_qa.py:423-424]()

## Data Flow

### Document Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as Sanic API Server
    participant LocalDocQA
    participant MySQL
    participant InsertServer as Insert Files Server
    participant Parser as Document Parser
    participant Embed as Embedding Server
    participant Milvus
    participant ES as Elasticsearch

    Client->>API: Upload file
    API->>LocalDocQA: Process upload request
    LocalDocQA->>MySQL: Store file metadata (status="gray")
    API-->>Client: Return upload success response

    loop Background Processing
        InsertServer->>MySQL: Poll for files with status="gray"
        MySQL-->>InsertServer: Return pending files
        
        InsertServer->>Parser: Process file
        Parser->>InsertServer: Return parsed chunks
        
        InsertServer->>MySQL: Update status="yellow"
        
        InsertServer->>Embed: Generate embeddings for chunks
        Embed-->>InsertServer: Return vector embeddings
        
        InsertServer->>Milvus: Store vector embeddings
        InsertServer->>ES: Index text for hybrid search
        
        InsertServer->>MySQL: Update status="green"
    end
```

The document processing flow involves several steps:

1. **File Upload**:
   - Client uploads a file through the API
   - Server stores file metadata in MySQL with "gray" status
   - Client receives immediate success response while processing continues in background

2. **Document Processing**:
   - Insert Files Server polls MySQL for files with "gray" status
   - File is routed to appropriate parser based on file type (PDF, Image, Text, etc.)
   - Parser extracts text and splits into chunks
   - Status is updated to "yellow" during processing

3. **Embedding Generation**:
   - Text chunks are sent to Embedding Server to generate vector embeddings
   - Status is updated to "green" after successful processing

4. **Storage**:
   - Vector embeddings are stored in Milvus
   - Text is indexed in Elasticsearch for keyword search
   - Chunk metadata is stored in MySQL

Sources: [qanything_kernel/qanything_server/handler.py:180-276](), [README.md:246-247]()

### Question Answering Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as Sanic API Server
    participant Handler
    participant LocalDocQA
    participant Retriever
    participant Rerank
    participant Milvus
    participant ES as Elasticsearch
    participant LLM

    Client->>API: Send question
    API->>Handler: Process question
    Handler->>LocalDocQA: get_knowledge_based_answer()
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question
    end
    
    LocalDocQA->>Retriever: get_source_documents()
    Retriever->>Milvus: Vector search
    Milvus-->>Retriever: Return vector matches
    
    alt Hybrid Search Enabled
        Retriever->>ES: Keyword search
        ES-->>Retriever: Return keyword matches
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>LocalDocQA: Return documents
    
    alt Rerank Enabled
        LocalDocQA->>Rerank: arerank_documents()
        Rerank-->>LocalDocQA: Return reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents()
    LocalDocQA->>LocalDocQA: generate_prompt()
    
    LocalDocQA->>LLM: Generate answer
    
    alt Streaming Enabled
        loop For each token
            LLM-->>LocalDocQA: Stream token
            LocalDocQA-->>Handler: Stream response
            Handler-->>Client: Stream response chunk
        end
    else Non-Streaming
        LLM-->>LocalDocQA: Return complete answer
        LocalDocQA-->>Handler: Return response
        Handler-->>Client: Return complete response
    end
```

The question answering flow involves several steps:

1. **Question Processing**:
   - Client sends a question through the API
   - If chat history exists, the question may be rewritten for context

2. **Document Retrieval** (First Stage):
   - System retrieves relevant document chunks from Milvus using vector search
   - If hybrid search is enabled, it also retrieves documents from Elasticsearch using keyword search
   - Results from both sources are merged

3. **Document Reranking** (Second Stage):
   - Retrieved documents are reranked based on relevance to the question
   - Low-scoring documents are filtered out

4. **Answer Generation**:
   - System prepares source documents and generates a prompt for the LLM
   - LLM generates an answer based on the prompt
   - Response is returned to the client (streaming or complete)

Sources: [qanything_kernel/core/local_doc_qa.py:418-589](), [qanything_kernel/qanything_server/handler.py:644-967]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "User Environment"
        User["User"]
        RunSh["run.sh Script"]
    end
    
    subgraph "Docker Environment"
        DockerCompose["Docker Compose"]
        
        subgraph "Container Services"
            QAnything["QAnything Container"]
            Milvus["Milvus Container"]
            MySQL["MySQL Container"]
            ElasticSearch["Elasticsearch Container"]
            Etcd["Etcd Container"]
            MinIO["MinIO Container"]
        end
        
        subgraph "QAnything Container Services"
            EntryPoint["entrypoint.sh"]
            
            MainServer["Main Sanic API Server"]
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser Server"]
            OCRServer["OCR Server"]
        end
    end
    
    User -->|"Uses"| RunSh
    RunSh -->|"Executes"| DockerCompose
    DockerCompose -->|"Starts"| QAnything
    DockerCompose -->|"Starts"| Milvus
    DockerCompose -->|"Starts"| MySQL
    DockerCompose -->|"Starts"| ElasticSearch
    DockerCompose -->|"Starts"| Etcd
    DockerCompose -->|"Starts"| MinIO
    
    QAnything -->|"Runs"| EntryPoint
    EntryPoint -->|"Starts"| MainServer
    EntryPoint -->|"Starts"| InsertServer
    EntryPoint -->|"Starts"| EmbedServer
    EntryPoint -->|"Starts"| RerankServer
    EntryPoint -->|"Starts"| PDFServer
    EntryPoint -->|"Starts"| OCRServer
    
    MainServer -->|"Connects to"| MySQL
    MainServer -->|"Connects to"| Milvus
    MainServer -->|"Connects to"| ElasticSearch
    
    Milvus -->|"Uses"| Etcd
    Milvus -->|"Uses"| MinIO
```

QAnything is designed to be easily deployed using Docker Compose:

1. **Single-Command Deployment**:
   - Users run a single command to start the entire system
   - Docker Compose handles orchestration of all required containers

2. **Container Architecture**:
   - **QAnything Container**: Contains all the core services and API server
   - **Milvus Container**: Provides vector database functionality
   - **MySQL Container**: Stores metadata and system state
   - **Elasticsearch Container**: Provides text search capabilities
   - **MinIO Container**: Provides object storage for documents
   - **Etcd Container**: Used by Milvus for metadata management

3. **Service Initialization**:
   - Within the QAnything container, multiple services are started by an entrypoint script
   - Each service runs independently and communicates with others as needed

4. **Resource Requirements**:
   - The system is designed to run on a wide range of hardware
   - Default configuration runs in a CPU-only environment
   - Can be configured to use GPU for improved performance with certain LLMs

5. **Platform Support**:
   - Supports Linux, macOS, and Windows
   - Docker compose files are customized for each platform

Sources: [README.md:312-348](), [qanything_kernel/configs/model_config.py:6-22]()

## Storage Models and Data Structure

The following diagram illustrates the data models used in QAnything and their relationships:

```mermaid
erDiagram
    KnowledgeBase ||--o{ File : contains
    KnowledgeBase {
        string kb_id PK
        string user_id
        string kb_name
        boolean deleted
        timestamp latest_qa_time
        timestamp latest_insert_time
    }
    
    File ||--o{ Document : chunked_into
    File {
        string file_id PK
        string user_id
        string kb_id FK
        string file_name
        string status
        string msg
        int file_size
        int content_length
        int chunks_number
        string file_location
        string file_url
        string timestamp
    }
    
    Document {
        string doc_id PK
        string json_data
    }
    
    File ||--o{ FAQ : associated_with
    FAQ {
        string faq_id PK
        string user_id
        string kb_id FK
        string question
        string answer
        string nos_keys
    }
    
    User ||--o{ KnowledgeBase : owns
    User ||--o{ QALog : creates
    User {
        string user_id PK
        string user_name
        timestamp creation_time
    }
    
    QALog {
        string qa_id PK
        string user_id FK
        string bot_id FK
        string kb_ids
        string query
        string model
        string product_source
        string time_record
        string history
        string result
        string retrieval_documents
        string source_documents
        timestamp timestamp
    }
    
    Bot ||--o{ QALog : used_in
    Bot {
        string bot_id PK
        string user_id FK
        string bot_name
        string description
        string head_image
        string prompt_setting
        string welcome_message
        string kb_ids_str
        boolean deleted
        string llm_setting
    }
```

Key data structures include:

1. **KnowledgeBase**: Represents a collection of related documents
2. **File**: Metadata about uploaded files and their processing status
3. **Document**: Chunked content of files, stored in a JSON format
4. **FAQ**: Question-answer pairs for quick retrieval
5. **User**: Information about system users
6. **QALog**: Records of question-answer interactions
7. **Bot**: Custom chatbot configurations that can be associated with specific knowledge bases

These data structures are primarily stored in MySQL, while the actual document vectors are stored in Milvus and document text is indexed in Elasticsearch.

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:110-253](), [qanything_kernel/connector/database/mysql/mysql_client.py:266-390]()

## Configuration System

QAnything uses a centralized configuration approach with several key parameters:

1. **Database Connections**:
   - MySQL connection details (host, port, credentials)
   - Milvus connection details
   - Elasticsearch connection details

2. **Processing Parameters**:
   - Document chunk sizes (default is 800 tokens)
   - Vector search parameters (top K results, score threshold)
   - Maximum document size limits

3. **Model Settings**:
   - Embedding and reranking model configurations
   - LLM prompt templates
   - Default system prompts and instructions

4. **File Paths**:
   - Paths for uploaded content
   - Paths for model files
   - Paths for generated images

These configurations are centralized in the model_config.py file and can be customized for specific deployments.

Sources: [qanything_kernel/configs/model_config.py:5-234]()

## Conclusion

QAnything's architecture is designed around a modular, service-oriented approach that separates concerns into discrete components. This design provides several benefits:

1. **Scalability**: Individual components can be scaled based on workload
2. **Flexibility**: Components can be replaced or upgraded independently
3. **Resilience**: Failures in one component don't necessarily affect others
4. **Performance**: Specialized services optimize specific tasks

The two-stage retrieval system (vector search followed by reranking) is a key architectural feature that enables accurate document retrieval, particularly as the document collection grows larger.

By leveraging several specialized databases (MySQL for metadata, Milvus for vectors, Elasticsearch for text search), QAnything is able to efficiently handle different types of queries and data storage requirements.

Sources: [README.md:125-133](), [README.md:130-173]()

---

# Page: Two-Stage Retrieval Architecture

# Two-Stage Retrieval Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document explains the two-stage retrieval architecture used in QAnything, which forms the core of its knowledge-based question answering capabilities. It describes how the system efficiently retrieves relevant documents from large knowledge bases by combining vector-based search with semantic reranking for improved accuracy.

## Purpose and Benefits

The two-stage retrieval architecture in QAnything solves a fundamental problem with traditional single-stage vector retrieval systems: **retrieval degradation** as the data volume increases. By implementing a second stage of semantic reranking after the initial vector search, QAnything achieves superior retrieval accuracy that actually improves with more data.

```mermaid
graph TD
    subgraph "Two-Stage Retrieval Advantages"
        A["First-Stage Only (Embedding)"] --> |"As data increases"| B["Performance Degradation"]
        C["Two-Stage (Embedding + Rerank)"] --> |"As data increases"| D["Performance Improvement"]
    end
```
Sources: [README.md:130-135](), [README_zh.md:122-127]()

## Architectural Overview

QAnything's two-stage retrieval system consists of:

1. **First Stage (Embedding Retrieval)**: Uses BCEmbedding to convert text into vector representations and retrieves candidate documents via vector similarity search
2. **Second Stage (Reranking)**: Applies the bce-reranker model to semantically rerank candidate documents, significantly improving relevance

```mermaid
sequenceDiagram
    participant User
    participant Router as "API Handler"
    participant LocalDocQA as "LocalDocQA"
    participant Retriever as "ParentRetriever"
    participant MilvusDB as "Milvus Vector DB"
    participant Reranker as "YouDaoRerank"
    participant ElasticSearch as "ElasticSearch (Optional)"
    participant LLM as "Large Language Model"

    User->>Router: Submit question
    Router->>LocalDocQA: get_knowledge_based_answer()
    
    Note over LocalDocQA: Stage 1: Vector Retrieval
    LocalDocQA->>Retriever: get_source_documents()
    Retriever->>MilvusDB: Vector search
    
    alt Hybrid Search Enabled
        Retriever->>ElasticSearch: Keyword search
        ElasticSearch-->>Retriever: Return text matches
        Retriever->>Retriever: Combine results
    end
    
    MilvusDB-->>Retriever: Return vector matches
    Retriever-->>LocalDocQA: Return candidate documents
    
    Note over LocalDocQA: Stage 2: Reranking
    LocalDocQA->>Reranker: arerank_documents()
    Reranker-->>LocalDocQA: Return reranked documents
    
    LocalDocQA->>LocalDocQA: Filter documents (score ≥ 0.28)
    LocalDocQA->>LocalDocQA: Generate prompt with documents
    LocalDocQA->>LLM: Send prompt for answer generation
    LLM-->>LocalDocQA: Return generated answer
    LocalDocQA-->>Router: Return answer with sources
    Router-->>User: Display answer
```
Sources: [qanything_kernel/core/local_doc_qa.py:111-139](), [qanything_kernel/core/local_doc_qa.py:418-538]()

## First Stage: Vector Embedding Retrieval

The first stage of retrieval uses vector embeddings to find relevant documents based on semantic similarity.

### Components Involved

1. **YouDaoEmbeddings**: Converts text queries and documents into vector representations
2. **ParentRetriever**: Orchestrates document retrieval from multiple sources
3. **VectorStoreMilvusClient**: Interfaces with Milvus for vector search
4. **StoreElasticSearchClient**: (Optional) Provides keyword-based search for hybrid retrieval

### Process Flow

1. User query is converted to vector embedding using `YouDaoEmbeddings`
2. `ParentRetriever` sends the embedded query to the Milvus vector database
3. Top-K similar documents are retrieved based on vector similarity
4. If hybrid search is enabled, ElasticSearch results are combined with vector search results

```mermaid
graph TD
    subgraph "First Stage: Vector Embedding Retrieval"
        Query["User Query"] --> Embed["YouDaoEmbeddings.aembed_query()"]
        Embed --> EmbeddedQuery["Query Vector"]
        EmbeddedQuery --> Retriever["ParentRetriever.get_retrieved_documents()"]
        
        Retriever --> MilvusSearch["VectorStoreMilvusClient.search()"]
        MilvusSearch --> VectorResults["Vector Search Results"]
        
        Retriever --> HybridCheck{"Hybrid Search?"}
        HybridCheck -->|"Yes"| ESSearch["StoreElasticSearchClient.search()"]
        ESSearch --> ESResults["Keyword Search Results"]
        
        VectorResults --> Combine["Combine Results"]
        ESResults -->|"Optional"| Combine
        
        Combine --> Documents["Candidate Documents"]
    end
```
Sources: [qanything_kernel/core/local_doc_qa.py:111-139](), [qanything_kernel/configs/model_config.py:155-172]()

### Key Implementation Details

The implementation of the first-stage retrieval can be found in the `get_source_documents` method of the `LocalDocQA` class:

```python
@get_time_async
async def get_source_documents(self, query, retriever: ParentRetriever, kb_ids, time_record, hybrid_search, top_k):
    source_documents = []
    query_docs = await retriever.get_retrieved_documents(query, partition_keys=kb_ids, time_record=time_record,
                                                        hybrid_search=hybrid_search, top_k=top_k)
    # Error handling and document processing...
    for idx, doc in enumerate(query_docs):
        # Add metadata, including retrieval query and score
        doc.metadata['retrieval_query'] = query
        doc.metadata['embed_version'] = self.embeddings.embed_version
        if 'score' not in doc.metadata:
            doc.metadata['score'] = 1 - (idx / len(query_docs))
        source_documents.append(doc)
    return source_documents
```

Sources: [qanything_kernel/core/local_doc_qa.py:111-139]()

## Second Stage: Semantic Reranking

The second stage applies a more sophisticated but computationally intensive reranking to the candidate documents to improve the relevance ranking.

### Components Involved

1. **YouDaoRerank**: Reranking model that computes semantic similarity between query and documents
2. **LocalDocQA**: Orchestrates the reranking process

### Process Flow

1. Candidate documents from the first stage are passed to the reranker
2. `YouDaoRerank.arerank_documents()` computes semantic similarity between query and each document
3. Documents are reordered based on the reranker scores
4. Low-scoring documents (score < 0.28) are filtered out
5. Remaining documents are prepared for LLM prompt generation

```mermaid
graph TD
    subgraph "Second Stage: Reranking"
        CandidateDocs["Candidate Documents"] --> CheckRerank{"Rerank Enabled?"}
        CheckRerank -->|"No"| SkipRerank["Skip Reranking"]
        CheckRerank -->|"Yes"| TokenCheck{"Query Tokens ≤ 300?"}
        
        TokenCheck -->|"No"| FallbackScoring["Use Embedding Similarity"]
        TokenCheck -->|"Yes"| Rerank["YouDaoRerank.arerank_documents()"]
        
        Rerank --> RerankedDocs["Reranked Documents"]
        RerankedDocs --> ScoreFilter["Filter: score ≥ 0.28"]
        ScoreFilter --> FinalDocs["Final Documents for LLM"]
        
        FallbackScoring --> FinalDocs
        SkipRerank --> FinalDocs
    end
```
Sources: [qanything_kernel/core/local_doc_qa.py:523-539](), [qanything_kernel/core/local_doc_qa.py:229-273]()

### Key Implementation Details

The implementation of the second stage reranking in the `get_knowledge_based_answer` method:

```python
if rerank and len(source_documents) > 1 and num_tokens_rerank(query) <= 300:
    try:
        t1 = time.perf_counter()
        debug_logger.info(f"use rerank, rerank docs num: {len(source_documents)}")
        source_documents = await self.rerank.arerank_documents(condense_question, source_documents)
        t2 = time.perf_counter()
        time_record['rerank'] = round(t2 - t1, 2)
        # Filter out low-scoring documents
        debug_logger.info(f"rerank step1 num: {len(source_documents)}")
        debug_logger.info(f"rerank step1 scores: {[doc.metadata['score'] for doc in source_documents]}")
        if len(source_documents) > 1:
            if filtered_documents := [doc for doc in source_documents if doc.metadata['score'] >= 0.28]:
                source_documents = filtered_documents
            debug_logger.info(f"rerank step2 num: {len(source_documents)}")
    except Exception as e:
        debug_logger.error(f"rerank error: {e}")
```

Sources: [qanything_kernel/core/local_doc_qa.py:523-536]()

## Integration with LLM

After the two-stage retrieval process has identified the most relevant documents, the system prepares these documents for the LLM. This involves:

1. Preparing source documents (including deduplication and document merging)
2. Generating a prompt that combines the query, retrieved documents, and any relevant chat history
3. Sending the prompt to an LLM for answer generation

```mermaid
graph TD
    subgraph "LLM Integration"
        FinalDocs["Final Ranked Documents"] --> Prepare["prepare_source_documents()"]
        Prepare --> TokenCheck{"Fits in Token Window?"}
        TokenCheck -->|"No"| Truncate["Truncate Documents"]
        TokenCheck -->|"Yes"| GeneratePrompt["generate_prompt()"]
        Truncate --> GeneratePrompt
        
        GeneratePrompt --> LLMPrompt["LLM Prompt with References"]
        
        Query["User Query"] --> LLMPrompt
        History["Chat History"] -->|"Optional"| LLMPrompt
        
        LLMPrompt --> LLM["OpenAILLM.generatorAnswer()"]
        LLM --> Response["Generated Response"]
        
        Response --> Format["Format Response with Sources"]
        Format --> FinalAnswer["Final Answer to User"]
    end
```
Sources: [qanything_kernel/core/local_doc_qa.py:203-227](), [qanything_kernel/core/local_doc_qa.py:275-302](), [qanything_kernel/core/local_doc_qa.py:374-417]()

### Key Implementation Details

The prompt generation logic that formats the retrieved documents for the LLM:

```python
def generate_prompt(self, query, source_docs, prompt_template):
    if source_docs:
        context = ''
        not_repeated_file_ids = []
        for doc in source_docs:
            doc_valid_content = re.sub(r'!\[figure]\(.*?\)', '', doc.page_content)  # Remove images
            file_id = doc.metadata['file_id']
            if file_id not in not_repeated_file_ids:
                if len(not_repeated_file_ids) != 0:
                    context += '</reference>\n'
                not_repeated_file_ids.append(file_id)
                if 'headers' in doc.metadata:
                    headers = f"headers={doc.metadata['headers']}"
                    context += f"<reference {headers}>[{len(not_repeated_file_ids)}]" + '\n' + doc_valid_content + '\n'
                else:
                    context += f"<reference>[{len(not_repeated_file_ids)}]" + '\n' + doc_valid_content + '\n'
            else:
                context += doc_valid_content + '\n'
        context += '</reference>\n'

        prompt = prompt_template.replace("{{context}}", context).replace("{{question}}", query)
    else:
        prompt = prompt_template.replace("{{question}}", query)
    return prompt
```

Sources: [qanything_kernel/core/local_doc_qa.py:203-227]()

## BCEmbedding Models Performance

The QAnything system uses high-performance embedding and reranking models from BCEmbedding that demonstrate excellent capabilities in both English and Chinese languages.

### First-Stage Embedding Model Performance

The `bce-embedding-base_v1` model used in the first stage shows strong performance across multiple evaluation metrics:

| Model | Retrieval | STS | PairClassification | Classification | Reranking | Clustering | Avg |
|-------|-----------|-----|-------------------|----------------|-----------|------------|-----|
| bge-base-en-v1.5 | 37.14 | 55.06 | 75.45 | 59.73 | 43.05 | 37.74 | 47.20 |
| bge-base-zh-v1.5 | 47.60 | 63.72 | 77.40 | 63.38 | 54.85 | 32.56 | 53.60 |
| **bce-embedding-base_v1** | **57.60** | **65.73** | 74.96 | **69.00** | **57.29** | **38.95** | **59.43** |

Sources: [README.md:142-152](), [README_zh.md:134-146]()

### Second-Stage Reranker Model Performance

The `bce-reranker-base_v1` model used in the second stage also outperforms other rerankers:

| Model | Reranking | Avg |
|-------|-----------|-----|
| bge-reranker-base | 57.78 | 57.78 |
| bge-reranker-large | 59.69 | 59.69 |
| **bce-reranker-base_v1** | **60.06** | **60.06** |

Sources: [README.md:156-161](), [README_zh.md:148-154]()

## Implementation Architecture

The implementation of the two-stage retrieval architecture in the QAnything codebase involves several key components:

```mermaid
classDiagram
    class LocalDocQA {
        -YouDaoEmbeddings embeddings
        -YouDaoRerank rerank
        -ParentRetriever retriever
        -VectorStoreMilvusClient milvus_kb
        -StoreElasticSearchClient es_client
        -KnowledgeBaseManager milvus_summary
        +get_source_documents()
        +get_rerank_results()
        +get_knowledge_based_answer()
        +generate_prompt()
    }
    
    class ParentRetriever {
        -VectorStoreMilvusClient vectorstore_client
        -KnowledgeBaseManager mysql_client
        -StoreElasticSearchClient es_client
        +get_retrieved_documents()
    }
    
    class YouDaoEmbeddings {
        +aembed_query()
        +aembed_documents()
    }
    
    class YouDaoRerank {
        +arerank_documents()
    }
    
    class VectorStoreMilvusClient {
        +search()
        +delete_expr()
    }
    
    class StoreElasticSearchClient {
        +search()
        +delete_files()
    }
    
    class KnowledgeBaseManager {
        +check_kb_exist()
        +get_files()
        +add_file()
    }
    
    LocalDocQA --> YouDaoEmbeddings
    LocalDocQA --> YouDaoRerank
    LocalDocQA --> ParentRetriever
    LocalDocQA --> KnowledgeBaseManager
    
    ParentRetriever --> VectorStoreMilvusClient
    ParentRetriever --> StoreElasticSearchClient
    ParentRetriever --> KnowledgeBaseManager
```
Sources: [qanything_kernel/core/local_doc_qa.py:35-77](), [qanything_kernel/qanything_server/sanic_api.py:49-56]()

## API Entry Point

The two-stage retrieval architecture is primarily exposed through the `/api/local_doc_qa/local_doc_chat` endpoint that handles question answering requests:

```mermaid
graph TD
    subgraph "API Integration"
        API["POST /api/local_doc_qa/local_doc_chat"] --> Handler["local_doc_chat(req)"]
        Handler --> ParseParams["Parse Request Parameters"]
        ParseParams --> ValidateKB["Validate Knowledge Base"]
        ValidateKB --> GetAnswer["LocalDocQA.get_knowledge_based_answer()"]
        
        GetAnswer --> Stage1["Stage 1: Vector Retrieval"]
        Stage1 --> Stage2["Stage 2: Reranking"]
        Stage2 --> Prompt["Generate LLM Prompt"]
        Prompt --> LLM["LLM Response"]
        LLM --> StreamResponse["Stream Response to Client"]
    end
```
Sources: [qanything_kernel/qanything_server/handler.py:644-785](), [qanything_kernel/qanything_server/sanic_api.py:79]()

## Performance Considerations

The two-stage retrieval architecture offers significant advantages over single-stage retrieval, particularly as data volumes grow:

1. **First-stage vector search** provides fast initial filtering of documents
2. **Second-stage reranking** improves relevance by applying more sophisticated semantic matching
3. **Hybrid search option** combines vector and keyword search for better coverage

Performance optimizations include:

- Token length checks to skip reranking for long queries (> 300 tokens)
- Score thresholding to filter out low-relevance documents (< 0.28)
- Document deduplication to remove redundant information
- Fallback to embedding similarity when reranking fails

This architecture scales well with increasing knowledge base size, making QAnything effective for large document collections.

Sources: [qanything_kernel/core/local_doc_qa.py:229-273](), [qanything_kernel/core/local_doc_qa.py:523-536]()

## Conclusion

QAnything's two-stage retrieval architecture provides a robust solution to the challenge of information retrieval at scale. By combining efficient vector search with semantic reranking, the system achieves high accuracy that improves as the knowledge base grows. This architecture forms the foundation for QAnything's ability to answer questions based on large document collections with precision and relevance.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the main components that make up the QAnything system architecture. It covers the core classes and services that enable document ingestion, retrieval, and question answering. For information about the overall system architecture, see [System Architecture](#2).

QAnything employs a microservices-based architecture with several specialized components that work together to provide a robust question-answering experience based on user-uploaded documents.

## System Component Overview

```mermaid
graph TD
    subgraph "Core Components"
        LocalDocQA["LocalDocQA"]
        APIServer["Sanic API Server"]
        Handlers["Request Handlers"]
        RetrieverSystem["Retrieval System"]
        DBManagers["Database Managers"]
        FileProcessors["File Processors"]
        LLMConnector["LLM Connector"]
    end

    subgraph "Storage Systems"
        MilvusDB[(Milvus Vector DB)]
        MySQLDB[(MySQL Database)]
        ElasticsearchDB[(Elasticsearch)]
        MinIO[(MinIO Storage)]
    end

    subgraph "Services"
        EmbedServer["Embedding Server"]
        RerankServer["Rerank Server"]
        OCRServer["OCR Server"]
        PDFServer["PDF Parser Server"]
        InsertServer["Insert Files Server"]
    end

    APIServer -- "initializes" --> LocalDocQA
    Handlers -- "calls" --> LocalDocQA
    LocalDocQA -- "uses" --> RetrieverSystem
    LocalDocQA -- "uses" --> LLMConnector
    LocalDocQA -- "manages" --> DBManagers
    
    RetrieverSystem -- "queries" --> MilvusDB
    RetrieverSystem -- "queries" --> ElasticsearchDB
    DBManagers -- "interact with" --> MySQLDB
    FileProcessors -- "store in" --> MinIO
    
    LocalDocQA -- "calls" --> EmbedServer
    LocalDocQA -- "calls" --> RerankServer
    FileProcessors -- "uses" --> OCRServer
    FileProcessors -- "uses" --> PDFServer
    InsertServer -- "processes" --> FileProcessors
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:34-76]()
- [qanything_kernel/qanything_server/sanic_api.py:18-103]()
- [README.md:123-129]()

## LocalDocQA: The Core Orchestrator

The `LocalDocQA` class is the central component that orchestrates the entire question-answering process. It initializes and manages various subcomponents, handles document retrieval, and coordinates the answer generation process.

```mermaid
classDiagram
    class LocalDocQA {
        +embeddings: YouDaoEmbeddings
        +rerank: YouDaoRerank
        +milvus_kb: VectorStoreMilvusClient
        +milvus_summary: KnowledgeBaseManager
        +es_client: StoreElasticSearchClient
        +retriever: ParentRetriever
        +init_cfg()
        +get_source_documents()
        +get_knowledge_based_answer()
        +reprocess_source_documents()
        +generate_prompt()
    }

    LocalDocQA --> YouDaoEmbeddings
    LocalDocQA --> YouDaoRerank
    LocalDocQA --> VectorStoreMilvusClient
    LocalDocQA --> KnowledgeBaseManager
    LocalDocQA --> StoreElasticSearchClient
    LocalDocQA --> ParentRetriever
    LocalDocQA --> OpenAILLM
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:35-47]()
- [qanything_kernel/core/local_doc_qa.py:69-75]()

Key responsibilities of `LocalDocQA`:

1. **Component Initialization**: Initializes embedding models, reranking models, database connections, and retriever systems
2. **Document Retrieval**: Manages the process of retrieving relevant documents from the vector store
3. **Answer Generation**: Coordinates the process of generating answers from the retrieved documents using an LLM
4. **Prompt Engineering**: Prepares prompts for the LLM by formatting retrieved documents

Sources:
- [qanything_kernel/core/local_doc_qa.py:418-774]()

## API Server and Handlers

QAnything uses the Sanic web framework to provide a RESTful API interface. The server initializes the core components and routes requests to appropriate handler functions.

```mermaid
graph LR
    Client["Client"] -- "HTTP Request" --> SanicAPI["Sanic API Server"]
    SanicAPI -- "Routes to" --> Handlers["Request Handlers"]
    Handlers -- "Initialize/Call" --> LocalDocQA["LocalDocQA"]
    
    subgraph "API Endpoints"
        KBEndpoints["Knowledge Base Endpoints"]
        FileEndpoints["File Management Endpoints"]
        QAEndpoints["Question Answering Endpoints"]
        BotEndpoints["Bot Management Endpoints"]
    end
    
    SanicAPI --> KBEndpoints
    SanicAPI --> FileEndpoints
    SanicAPI --> QAEndpoints
    SanicAPI --> BotEndpoints
```

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:39-103]()
- [qanything_kernel/qanything_server/handler.py:63-774]()

Key API endpoints:

| Endpoint Group | Key Endpoints | Purpose |
|----------------|---------------|---------|
| Knowledge Base | `/api/local_doc_qa/new_knowledge_base`<br>`/api/local_doc_qa/list_knowledge_base`<br>`/api/local_doc_qa/delete_knowledge_base` | Create, list, and manage knowledge bases |
| File Management | `/api/local_doc_qa/upload_files`<br>`/api/local_doc_qa/upload_weblink`<br>`/api/local_doc_qa/list_files` | Upload and manage documents in knowledge bases |
| Question Answering | `/api/local_doc_qa/local_doc_chat` | Process questions and generate answers based on knowledge bases |
| Bot Management | `/api/local_doc_qa/new_bot`<br>`/api/local_doc_qa/get_bot_info` | Create and manage custom chatbots with specific knowledge bases |

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:73-100]()
- [docs/API.md:1-106]()

## Two-Stage Retrieval System

QAnything uses a sophisticated two-stage retrieval system to find relevant documents for answering questions:

```mermaid
sequenceDiagram
    participant Query
    participant Retriever as ParentRetriever
    participant VectorDB as Milvus Vector DB
    participant TextDB as Elasticsearch
    participant Reranker as YouDaoRerank
    participant LLM

    Query->>Retriever: query + kb_ids
    
    Retriever->>VectorDB: Vector search
    VectorDB-->>Retriever: Initial results
    
    alt Hybrid Search Enabled
        Retriever->>TextDB: BM25 keyword search
        TextDB-->>Retriever: Keyword search results
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>Query: Initial document set
    
    alt Rerank Enabled
        Query->>Reranker: Rerank documents
        Reranker-->>Query: Reranked documents
    end
    
    Query->>LLM: Generate answer with context
    LLM-->>Query: Final answer
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:110-139]()
- [qanything_kernel/core/local_doc_qa.py:522-536]()
- [README.md:130-167]()

The retrieval system consists of:

1. **First-Stage Retrieval (Embedding)**: Uses the `BCEmbedding` model to convert documents and queries into vector embeddings for semantic search. This stage leverages Milvus vector database for efficient vector similarity search.

2. **Optional Hybrid Search**: Combines vector search with keyword search using Elasticsearch for improved retrieval in some cases.

3. **Second-Stage Retrieval (Reranking)**: Uses the `BCReranker` model to rerank the initially retrieved documents based on their relevance to the query.

This two-stage approach helps overcome retrieval degradation in large-scale knowledge bases, allowing QAnything to improve performance as more documents are added.

Sources:
- [README.md:130-167]()
- [qanything_kernel/core/local_doc_qa.py:522-536]()

## Document Processing Pipeline

The document processing pipeline handles the ingestion, parsing, and indexing of various document types.

```mermaid
graph TD
    Upload["Upload Request"] --> LocalFile["LocalFile"]
    LocalFile --> KBManager["KnowledgeBaseManager"]
    KBManager -- "Stores file metadata" --> MySQL[(MySQL DB)]
    
    InsertServer["Insert Files Server"] --> FileParsing["File Parsing"]
    
    subgraph "File Parsing"
        FileParsing -- "PDF" --> PDFParser["PDF Parser"]
        FileParsing -- "Image" --> OCRParser["OCR Service"]
        FileParsing -- "Text/Markdown" --> TextParser["Text Parser"]
        FileParsing -- "Office Docs" --> OfficeParser["Office Parser"]
        FileParsing -- "URLs" --> WebParser["Web Parser"]
    end
    
    PDFParser --> Chunks["Document Chunks"]
    OCRParser --> Chunks
    TextParser --> Chunks
    OfficeParser --> Chunks
    WebParser --> Chunks
    
    Chunks --> EmbeddingServer["Embedding Server"]
    EmbeddingServer -- "Store vectors" --> Milvus[(Milvus DB)]
    EmbeddingServer -- "Index text" --> Elasticsearch[(Elasticsearch)]
```

Sources:
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/qanything_server/handler.py:249-269]()
- [README.md:250-308]()

The document processing pipeline includes:

1. **File Ingestion**: The `LocalFile` class handles the initial processing of uploaded files, saving them to the appropriate storage location.
   
2. **File Parsing**: Different parsers handle various file formats:
   - PDF Parser for PDF documents
   - OCR for images
   - Office parsers for Word, Excel, and PowerPoint
   - Text parsers for plain text and markdown
   - Web parsers for URLs

3. **Chunking**: Documents are split into manageable chunks for embedding and indexing.

4. **Embedding and Indexing**: The chunks are processed by the embedding server to create vector representations, which are then stored in Milvus and indexed in Elasticsearch.

Sources:
- [qanything_kernel/core/local_file.py:9-41]()
- [README.md:242-308]()

## Storage Systems

QAnything uses multiple storage systems to manage different types of data:

```mermaid
graph LR
    subgraph "Data Types"
        KB["Knowledge Base Metadata"]
        Files["File Metadata"]
        Vectors["Document Vectors"]
        Text["Document Text"]
        FileContent["Raw File Content"]
        QALogs["QA Logs"]
        Bots["Bot Configurations"]
    end
    
    subgraph "Storage Systems"
        MySQL[(MySQL DB)]
        Milvus[(Milvus Vector DB)]
        Elasticsearch[(Elasticsearch)]
        MinIO[(MinIO Storage)]
    end
    
    KB --> MySQL
    Files --> MySQL
    QALogs --> MySQL
    Bots --> MySQL
    
    Vectors --> Milvus
    
    Text --> Elasticsearch
    
    FileContent --> MinIO
```

Sources:
- [qanything_kernel/connector/database/mysql/mysql_client.py:15-271]()
- [qanything_kernel/configs/model_config.py:127-187]()

Key storage components:

1. **MySQL Database**: Stores metadata about knowledge bases, files, chunks, and user information. Managed by the `KnowledgeBaseManager` class.

2. **Milvus Vector Database**: Stores vector embeddings of document chunks for semantic search. Managed by the `VectorStoreMilvusClient` class.

3. **Elasticsearch**: Provides text search capabilities for hybrid search. Managed by the `StoreElasticSearchClient` class.

4. **MinIO (or File System)**: Stores the raw content of uploaded files.

These storage systems work together to provide efficient storage and retrieval of documents and their embeddings.

Sources:
- [qanything_kernel/connector/database/mysql/mysql_client.py:15-271]()
- [qanything_kernel/configs/model_config.py:167-187]()

## LLM Integration

QAnything connects to large language models (LLMs) to generate answers based on retrieved documents. The system supports different LLM backends through a unified interface.

```mermaid
graph TD
    LocalDocQA["LocalDocQA"] --> OpenAILLM["OpenAILLM"]
    
    OpenAILLM -- "API Calls" --> OpenAI["OpenAI API"]
    OpenAILLM -- "API Calls" --> Compatible["Compatible LLM Services<br>(Ollama, etc.)"]
    
    subgraph "LLM Parameters"
        ModelName["Model Name"]
        MaxTokens["Max Tokens"]
        Temperature["Temperature"]
        TopP["Top P"]
    end
    
    ModelName --> OpenAILLM
    MaxTokens --> OpenAILLM
    Temperature --> OpenAILLM
    TopP --> OpenAILLM
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:423]()
- [qanything_kernel/qanything_server/handler.py:668-780]()

The LLM integration supports:

1. **Multiple LLM Providers**: While primarily designed for OpenAI-compatible APIs, the system can work with any API that follows the OpenAI format, including Ollama for local models.

2. **Customizable Parameters**: Users can control various parameters such as model name, temperature, top_p, and maximum tokens.

3. **Prompt Engineering**: The system prepares the context and prompt for the LLM based on retrieved documents, ensuring the model has the necessary information to generate accurate answers.

4. **Streaming Responses**: Supports streaming responses from the LLM for a better user experience.

Sources:
- [qanything_kernel/qanything_server/handler.py:683-780]()
- [qanything_kernel/configs/model_config.py:27-108]()

## Configuration System

QAnything uses a configuration system to manage various settings and parameters:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        ModelConfig["Model Configuration"]
        StorageConfig["Storage Configuration"]
        ServerConfig["Server Configuration"]
    end
    
    subgraph "Model Configuration"
        EmbedConfig["Embedding Model"]
        RerankConfig["Rerank Model"]
        LLMConfig["LLM Parameters"]
        ChunkSizeConfig["Chunk Size Configuration"]
    end
    
    subgraph "Storage Configuration"
        MilvusConfig["Milvus Configuration"]
        MySQLConfig["MySQL Configuration"]
        ESConfig["Elasticsearch Configuration"]
        FilePathConfig["File Path Configuration"]
    end
    
    subgraph "Server Configuration"
        PortConfig["Port Configuration"]
        HostConfig["Host Configuration"]
        WorkersConfig["Workers Configuration"]
    end
    
    ModelConfig --> EmbedConfig
    ModelConfig --> RerankConfig
    ModelConfig --> LLMConfig
    ModelConfig --> ChunkSizeConfig
    
    StorageConfig --> MilvusConfig
    StorageConfig --> MySQLConfig
    StorageConfig --> ESConfig
    StorageConfig --> FilePathConfig
```

Sources:
- [qanything_kernel/configs/model_config.py:1-235]()
- [qanything_kernel/qanything_server/sanic_api.py:30-37]()

The configuration system includes:

1. **Model Configuration**: Settings for embedding models, reranking models, and LLM parameters.

2. **Storage Configuration**: Connection details for Milvus, MySQL, Elasticsearch, and file storage paths.

3. **Server Configuration**: Settings for the Sanic API server, including host, port, and number of workers.

4. **Prompt Templates**: Templates for different types of prompts used with the LLM.

These configurations can be adjusted to optimize the system for different use cases and environments.

Sources:
- [qanything_kernel/configs/model_config.py:1-235]()
- [qanything_kernel/qanything_server/sanic_api.py:30-37]()

## Service Communication

The QAnything system uses a microservices architecture with several specialized services that communicate with each other:

```mermaid
sequenceDiagram
    participant API as API Server
    participant LocalDoc as LocalDocQA
    participant Embed as Embedding Server
    participant Rerank as Rerank Server
    participant PDF as PDF Parser
    participant OCR as OCR Server
    participant Insert as Insert Files Server
    
    API->>LocalDoc: Initialize
    
    API->>LocalDoc: Upload File Request
    LocalDoc->>Insert: Process File
    Insert->>PDF: Parse PDF (if PDF)
    Insert->>OCR: Process Image (if image)
    Insert->>Embed: Generate Embeddings
    
    API->>LocalDoc: QA Request
    LocalDoc->>Embed: Embed Query
    LocalDoc->>LocalDoc: Retrieve Documents
    LocalDoc->>Rerank: Rerank Documents
    LocalDoc->>LocalDoc: Generate Answer
    LocalDoc->>API: Return Response
```

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:49-56]()
- [qanything_kernel/core/local_doc_qa.py:418-541]()

The services communicate through HTTP APIs and include:

1. **API Server**: The main entry point for client requests, built using Sanic.

2. **Embedding Server**: Handles the generation of vector embeddings for documents and queries.

3. **Rerank Server**: Provides document reranking capabilities for the second stage of retrieval.

4. **PDF Parser Server**: Specializes in parsing PDF documents and extracting text and images.

5. **OCR Server**: Processes images to extract text using optical character recognition.

6. **Insert Files Server**: Coordinates the processing and indexing of new files.

These services can be deployed as separate containers, allowing for a scalable and modular architecture.

Sources:
- [qanything_kernel/configs/model_config.py:188-206]()
- [qanything_kernel/qanything_server/sanic_api.py:73-100]()

## Bot Management System

QAnything includes a bot management system that allows users to create custom chatbots with specific knowledge bases:

```mermaid
graph TD
    subgraph "Bot Management"
        CreateBot["Create Bot"]
        UpdateBot["Update Bot"]
        DeleteBot["Delete Bot"]
        GetBotInfo["Get Bot Info"]
    end
    
    subgraph "Bot Configuration"
        BotID["Bot ID"]
        BotName["Bot Name"]
        Description["Description"]
        Image["Image"]
        Prompt["Custom Prompt"]
        Welcome["Welcome Message"]
        KnowledgeBases["Knowledge Bases"]
        LLMSettings["LLM Settings"]
    end
    
    CreateBot --> BotID
    CreateBot --> BotName
    CreateBot --> Description
    CreateBot --> Image
    CreateBot --> Prompt
    CreateBot --> Welcome
    CreateBot --> KnowledgeBases
    CreateBot --> LLMSettings
    
    UpdateBot --> BotConfiguration["Bot Configuration"]
    
    KnowledgeBaseManager["KnowledgeBaseManager"] -- "Stores" --> BotData[(Bot Data in MySQL)]
```

Sources:
- [qanything_kernel/qanything_server/handler.py:655-714]()
- [qanything_kernel/configs/model_config.py:226-234]()

The bot management system allows:

1. **Custom Bots**: Users can create personalized bots with specific names, descriptions, and welcome messages.

2. **Knowledge Base Binding**: Bots can be linked to specific knowledge bases, allowing them to answer questions based on those sources.

3. **Custom Prompts**: Each bot can have a custom prompt template for the LLM, enabling different response styles.

4. **LLM Settings**: Bots can be configured with specific LLM settings, such as model name, temperature, and token limits.

Sources:
- [qanything_kernel/qanything_server/handler.py:655-714]()
- [qanything_kernel/configs/model_config.py:226-234]()

## FAQ Management

QAnything includes a system for managing Frequently Asked Questions (FAQs) as a special type of knowledge source:

```mermaid
graph TD
    subgraph "FAQ Management"
        UploadFAQ["Upload FAQ"]
        StoreFAQ["Store FAQ"]
        RetrieveFAQ["Retrieve FAQ"]
    end
    
    UploadFAQ -- "Request" --> Handler["Handler"]
    Handler -- "Process" --> LocalDocQA["LocalDocQA"]
    LocalDocQA -- "Store" --> MySQLDB[(MySQL Database)]
    
    subgraph "FAQ Data Structure"
        Question["Question"]
        Answer["Answer"]
        FileID["File ID"]
        KBID["KB ID"]
    end
    
    StoreFAQ --> Question
    StoreFAQ --> Answer
    StoreFAQ --> FileID
    StoreFAQ --> KBID
```

Sources:
- [qanything_kernel/qanything_server/handler.py:279-366]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:164-174]()

The FAQ management system:

1. **Upload FAQs**: Users can upload predefined question-answer pairs through the API.

2. **FAQ Storage**: FAQs are stored in the MySQL database with references to their associated knowledge base.

3. **FAQ Retrieval**: During the question-answering process, the system can retrieve and use FAQs as additional context.

4. **Custom FAQ Knowledge Base**: The system automatically creates a special FAQ knowledge base (with "_FAQ" suffix) for each regular knowledge base.

Sources:
- [qanything_kernel/qanything_server/handler.py:279-366]()
- [qanything_kernel/qanything_server/handler.py:765-771]()

## Web Search Integration

QAnything can optionally incorporate web search results into its answers:

```mermaid
graph TD
    Query["User Query"] --> LocalDocQA["LocalDocQA"]
    
    subgraph "Knowledge Sources"
        KB["Knowledge Base"]
        Web["Web Search"]
    end
    
    LocalDocQA -- "Retrieves from" --> KB
    
    alt "Web Search Enabled"
        LocalDocQA -- "Searches" --> Web
        Web -- "Returns" --> WebResults["Web Results"]
        WebResults -- "Added to" --> Context["Combined Context"]
    end
    
    KB -- "Contributes to" --> Context
    Context -- "Used for" --> Answer["Generated Answer"]
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:77-108]()
- [qanything_kernel/core/local_doc_qa.py:484-513]()

The web search integration:

1. **Optional Web Search**: Users can enable web search to augment their knowledge base content.

2. **DuckDuckGo Integration**: The system uses DuckDuckGo search to find relevant web pages.

3. **Web Content Processing**: Retrieved web pages are processed into document chunks similar to uploaded files.

4. **Combined Context**: Web search results are combined with knowledge base results to provide a more comprehensive answer.

Sources:
- [qanything_kernel/core/local_doc_qa.py:77-108]()
- [qanything_kernel/qanything_server/handler.py:685-752]()

## QA Log Management

QAnything maintains detailed logs of question-answering interactions:

```mermaid
graph TD
    QARequest["QA Request"] --> Handler["Handler"]
    Handler -- "Process" --> LocalDocQA["LocalDocQA"]
    LocalDocQA -- "Generate" --> Answer["Answer"]
    
    subgraph "QA Log Data"
        UserID["User ID"]
        BotID["Bot ID"]
        KBIDs["Knowledge Base IDs"]
        Query["Query"]
        Result["Result"]
        TimeRecord["Time Record"]
        Documents["Retrieved Documents"]
    end
    
    Answer -- "Log" --> QALogEntry["QA Log Entry"]
    QALogEntry --> UserID
    QALogEntry --> BotID
    QALogEntry --> KBIDs
    QALogEntry --> Query
    QALogEntry --> Result
    QALogEntry --> TimeRecord
    QALogEntry --> Documents
    
    QALogEntry -- "Store" --> MySQLDB[(MySQL Database)]
```

Sources:
- [qanything_kernel/connector/database/mysql/mysql_client.py:193-214]()
- [qanything_kernel/qanything_server/handler.py:822-829]()

The QA log management system:

1. **Log Entries**: Each question-answering interaction is logged with detailed information.

2. **Performance Metrics**: Time records and token usage are tracked for analysis.

3. **Retrieved Documents**: The system logs which documents were retrieved and used for answering.

4. **Log Retrieval**: Users can query logs based on various criteria through the API.

5. **Export Capability**: Logs can be exported for further analysis.

Sources:
- [qanything_kernel/qanything_server/handler.py:822-829]()
- [qanything_kernel/utils/general_utils.py:337-358]()

---

# Page: LocalDocQA Core

# LocalDocQA Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



The LocalDocQA Core is the central component of QAnything that orchestrates document retrieval, reranking, and answer generation processes. It serves as the "brain" of the QAnything system, connecting user queries with relevant documents and leveraging Large Language Models (LLMs) to generate answers based on the retrieved information.

For information about API endpoints that interact with LocalDocQA, see [API Server](#3.2).

## Component Architecture

The LocalDocQA class integrates multiple specialized components to provide a comprehensive question-answering pipeline:

```mermaid
graph TD
    subgraph "LocalDocQA Core"
        direction TB
        LocalDocQA["LocalDocQA Class"] --> Embeddings["YouDaoEmbeddings"]
        LocalDocQA --> Reranking["YouDaoRerank"]
        LocalDocQA --> Retriever["ParentRetriever"]
        LocalDocQA --> MilvusKB["VectorStoreMilvusClient"]
        LocalDocQA --> ESKB["StoreElasticSearchClient"]
        LocalDocQA --> MilvusSummary["KnowledgeBaseManager"]
    end
    
    Retriever --> MilvusKB
    Retriever --> ESKB
    Retriever --> MilvusSummary
    
    MilvusKB --> MilvusDB["Milvus Vector DB"]
    ESKB --> ElasticSearch["Elasticsearch"]
    MilvusSummary --> MySQL["MySQL Database"]
    
    LocalDocQA --> LLMConnector["OpenAILLM"]
    
    User["User Query"] --> LocalDocQA
    LocalDocQA --> Answer["Generated Answer"]
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:34-76](qanything_kernel/core/local_doc_qa.py:34-76)
- [qanything_kernel/qanything_server/sanic_api.py:49-56](qanything_kernel/qanything_server/sanic_api.py:49-56)

## Initialization and Configuration

LocalDocQA is initialized during server startup through the Sanic application lifecycle hooks:

```mermaid
sequenceDiagram
    participant Server as "Sanic Server"
    participant LocalDocQA
    participant Components as "Core Components"
    
    Server->>+LocalDocQA: Create instance(port)
    LocalDocQA->>LocalDocQA: __init__(port)
    Server->>LocalDocQA: init_cfg(args)
    LocalDocQA->>+Components: Initialize YouDaoEmbeddings
    LocalDocQA->>Components: Initialize YouDaoRerank
    LocalDocQA->>Components: Initialize KnowledgeBaseManager
    LocalDocQA->>Components: Initialize VectorStoreMilvusClient
    LocalDocQA->>Components: Initialize StoreElasticSearchClient
    LocalDocQA->>-Components: Initialize ParentRetriever
    Server->>-Server: Store localDocQA in app.ctx
```

The initialization process:
1. Creates the LocalDocQA instance with port configuration
2. Initializes embedding, reranking, and database components
3. Sets up the retriever with access to various storage systems
4. Makes the instance available application-wide through the server context

Sources:
- [qanything_kernel/core/local_doc_qa.py:34-76](qanything_kernel/core/local_doc_qa.py:34-76)
- [qanything_kernel/qanything_server/sanic_api.py:49-56](qanything_kernel/qanything_server/sanic_api.py:49-56)

## Question Answering Pipeline

The question answering process is the core functionality of LocalDocQA, implemented in the `get_knowledge_based_answer` method:

```mermaid
flowchart TD
    Query["User Query"] --> History{"Has Chat\nHistory?"}
    
    History -->|"Yes"| Rewrite["Condense Question Using History"]
    History -->|"No"| Retrieval["Document Retrieval"]
    Rewrite --> Retrieval
    
    Retrieval --> Storage["Knowledge Base (Milvus + ES)"]
    Storage --> Documents["Retrieved Documents"]
    
    WebSearch{"Web Search\nEnabled?"} --> |"Yes"| WebResults["Web Search Results"]
    WebResults --> MergedDocs["Merged Document Set"]
    Documents --> MergedDocs
    
    MergedDocs --> Dedup["Deduplicate Documents"]
    
    Dedup --> Rerank{"Reranking\nEnabled?"}
    Rerank -->|"Yes"| RerankedDocs["Reranked Documents"]
    Rerank -->|"No"| DocPrep["Document Preparation"]
    RerankedDocs --> DocPrep
    
    DocPrep --> FAQCheck{"High Score\nFAQ Match?"}
    FAQCheck -->|"Yes"| FAQAnswer["Return FAQ Answer"]
    FAQCheck -->|"No"| PromptGen["Generate Prompt"]
    
    PromptGen --> TokenManage["Token Management"]
    TokenManage --> LLMCall["Submit to LLM"]
    LLMCall --> Response["Return Response"]
```

The key steps in this pipeline are:

1. **Query Processing**: Optionally rewriting the query based on chat history
2. **Document Retrieval**: Getting relevant documents from knowledge bases
3. **Web Search**: Optionally retrieving information from the web
4. **Document Preparation**: Deduplicating and filtering documents
5. **Reranking**: Optimizing document relevance order (when enabled)
6. **FAQ Matching**: Direct answer for high-confidence FAQ matches
7. **LLM Integration**: Generating a prompt and submitting to the LLM
8. **Response Formatting**: Streaming the response back to the user

Sources:
- [qanything_kernel/core/local_doc_qa.py:418-742](qanything_kernel/core/local_doc_qa.py:418-742)
- [qanything_kernel/qanything_server/handler.py:644-760](qanything_kernel/qanything_server/handler.py:644-760)

## Document Retrieval Mechanism

The document retrieval process is a critical function handled by the `get_source_documents` method:

```mermaid
sequenceDiagram
    participant LocalDocQA
    participant Retriever as "ParentRetriever"
    participant Milvus as "VectorStoreMilvusClient"
    participant ES as "StoreElasticSearchClient"
    participant KBManager as "KnowledgeBaseManager"
    
    LocalDocQA->>+Retriever: get_source_documents(query, kb_ids, ...)
    Retriever->>+Retriever: get_retrieved_documents(query, partition_keys)
    
    alt Hybrid Search Enabled
        Retriever->>Milvus: Vector search
        Milvus-->>Retriever: Vector results
        Retriever->>ES: Keyword search
        ES-->>Retriever: Text results
        Retriever->>Retriever: Merge results
    else Vector Search Only
        Retriever->>Milvus: Vector search
        Milvus-->>Retriever: Vector results
    end
    
    loop For Each Document
        Retriever->>KBManager: Check if file is deleted
        KBManager-->>Retriever: File status
        Retriever->>Retriever: Add metadata
    end
    
    Retriever-->>-LocalDocQA: Processed documents
    
    alt Rerank Enabled
        LocalDocQA->>LocalDocQA: rerank.arerank_documents(query, docs)
        LocalDocQA->>LocalDocQA: Filter by score threshold
    end
```

Key features of the retrieval process:

1. **Hybrid Search**: Combines vector similarity search with keyword search
2. **Error Handling**: Restarts the Milvus client if search fails
3. **Metadata Enrichment**: Adds query and embedding information to documents
4. **File Validation**: Filters out documents from deleted files

Sources:
- [qanything_kernel/core/local_doc_qa.py:110-139](qanything_kernel/core/local_doc_qa.py:110-139)
- [qanything_kernel/core/local_doc_qa.py:519-548](qanything_kernel/core/local_doc_qa.py:519-548)

## Reranking Process

The reranking system improves document relevance through the YouDaoRerank component:

```mermaid
flowchart TD
    Documents["Retrieved Documents"] --> RetrievalCheck{"Multiple Docs &\nQuery < 300 Tokens?"}
    
    RetrievalCheck -->|"Yes"| Reranking["Apply Reranking"]
    RetrievalCheck -->|"No"| EmbeddingFallback["Use Embedding Similarity"]
    
    Reranking --> ScoreFilter["Filter Low-Score Documents (<0.28)"]
    
    ScoreFilter --> RelativeDiff["Calculate Relative Score Differences"]
    RelativeDiff --> CutoffCheck{"Score Diff > 0.5?"}
    
    CutoffCheck -->|"Yes"| RemoveLower["Remove Lower Scoring Documents"]
    CutoffCheck -->|"No"| KeepDoc["Keep Document"]
    
    RemoveLower --> FinalSet["Final Document Set"]
    KeepDoc --> FinalSet
    EmbeddingFallback --> FinalSet
```

The reranking approach:

1. Applies a specialized reranking model to evaluate document relevance
2. Filters out documents below a score threshold (0.28)
3. Preserves documents with similar scores by checking relative differences
4. Falls back to embedding similarity when reranking isn't applicable

Sources:
- [qanything_kernel/core/local_doc_qa.py:229-273](qanything_kernel/core/local_doc_qa.py:229-273)
- [qanything_kernel/core/local_doc_qa.py:523-548](qanything_kernel/core/local_doc_qa.py:523-548)

## Token Management and Prompt Generation

LocalDocQA carefully manages token usage to optimize LLM context utilization:

```mermaid
flowchart TD
    DocSet["Document Set"] --> TokenCalculation["Calculate Token Budget"]
    
    TokenCalculation --> TokenAllocation["Allocate Tokens:
    - Query
    - History
    - Template
    - References
    - Documents"]
    
    TokenAllocation --> DocSelection["Select Documents Within Budget"]
    
    DocSelection --> HeaderProcess["Process Document Headers"]
    
    HeaderProcess --> PromptAssembly["Assemble Prompt with Context"]
    
    PromptAssembly --> CustomPrompt{"Custom Prompt\nSpecified?"}
    CustomPrompt -->|"Yes"| CustomTemplate["Use Custom Template"]
    CustomPrompt -->|"No"| DefaultTemplate["Use Default Template"]
    
    CustomTemplate --> FinalPrompt["Final LLM Prompt"]
    DefaultTemplate --> FinalPrompt
```

Key aspects of token management:

1. **Budget Calculation**: Determines available tokens based on model limits
2. **Token Allocation**: Distributes tokens among query, history, and documents
3. **Document Prioritization**: Selects the most relevant documents that fit in the budget
4. **Header Processing**: Maintains document metadata for context
5. **Template Selection**: Uses custom or default prompt templates

Sources:
- [qanything_kernel/core/local_doc_qa.py:141-201](qanything_kernel/core/local_doc_qa.py:141-201)
- [qanything_kernel/core/local_doc_qa.py:203-227](qanything_kernel/core/local_doc_qa.py:203-227)
- [qanything_kernel/configs/model_config.py:27-153](qanything_kernel/configs/model_config.py:27-153)

## Integration with LLM

The LocalDocQA core connects to LLMs through the OpenAILLM class:

```mermaid
sequenceDiagram
    participant LocalDocQA
    participant OpenAILLM as "OpenAILLM"
    participant LLMService as "External LLM Service"
    
    LocalDocQA->>+OpenAILLM: Create instance(model, max_token, api_base, ...)
    LocalDocQA->>OpenAILLM: Submit prompt
    
    OpenAILLM->>+LLMService: API request
    
    loop For each token
        LLMService-->>-OpenAILLM: Stream token
        OpenAILLM-->>LocalDocQA: Stream token
        LocalDocQA-->>API: Stream token to client
    end
    
    LocalDocQA->>LocalDocQA: Record metrics (tokens, time)
    LocalDocQA->>API: Return final response
```

The LLM integration features:

1. **Configurable Endpoints**: Supports various LLM providers through API endpoints
2. **Parameter Control**: Manages temperature, max tokens, and other generation parameters
3. **Streaming Support**: Enables real-time response streaming
4. **Metric Tracking**: Records token usage and timing information

Sources:
- [qanything_kernel/core/local_doc_qa.py:418-424](qanything_kernel/core/local_doc_qa.py:418-424)
- [qanything_kernel/core/local_doc_qa.py:373-417](qanything_kernel/core/local_doc_qa.py:373-417)
- [qanything_kernel/qanything_server/handler.py:689-806](qanything_kernel/qanything_server/handler.py:689-806)

## Web Search Integration

LocalDocQA can supplement knowledge base information with web search results:

```mermaid
flowchart TD
    Query["User Query"] --> WebSearchEnabled{"Web Search\nEnabled?"}
    
    WebSearchEnabled -->|"Yes"| DDGSearch["DuckDuckGo Search"]
    WebSearchEnabled -->|"No"| SkipWeb["Skip Web Search"]
    
    DDGSearch --> ProcessResults["Process Search Results"]
    
    ProcessResults --> FormatDocs["Format as Documents:
    - Add Metadata
    - Set Source URLs
    - Assign Scores"]
    
    FormatDocs --> Chunking["Apply Web Chunking"]
    
    Chunking --> AddToRetrieval["Add to Retrieved Documents"]
    SkipWeb --> ContinueFlow["Continue Normal Flow"]
    
    AddToRetrieval --> MergeResults["Merge with KB Results"]
```

Web search features:

1. **External Search**: Uses DuckDuckGo to retrieve relevant web content
2. **Document Formatting**: Converts web results to the same format as knowledge base documents
3. **Metadata Addition**: Adds source information and scoring
4. **Content Chunking**: Splits web content into manageable chunks
5. **Result Integration**: Merges web results with knowledge base documents

Sources:
- [qanything_kernel/core/local_doc_qa.py:77-108](qanything_kernel/core/local_doc_qa.py:77-108)
- [qanything_kernel/core/local_doc_qa.py:485-515](qanything_kernel/core/local_doc_qa.py:485-515)

## FAQ Special Handling

LocalDocQA includes optimized handling for frequently asked questions:

```mermaid
flowchart TD
    Sources["Retrieved Documents"] --> FAQCheck{"Contains\nFAQ Documents?"}
    
    FAQCheck -->|"Yes"| ScoreCheck{"FAQ Score >= 0.9?"}
    FAQCheck -->|"No"| NormalFlow["Continue to Normal Flow"]
    
    ScoreCheck -->|"Yes"| FilterHighScore["Keep Only High-Score FAQs"]
    ScoreCheck -->|"No"| NormalFlow
    
    FilterHighScore --> ExactMatch{"Exact Question\nMatch?"}
    
    ExactMatch -->|"Yes"| DirectAnswer["Return Direct FAQ Answer"]
    ExactMatch -->|"No"| NormalFlow
    
    DirectAnswer --> SkipLLM["Skip LLM Processing"]
    NormalFlow --> LLMProcessing["Continue to LLM"]
```

FAQ optimization features:

1. **High-Score Filtering**: Prioritizes FAQ documents with high relevance scores
2. **Exact Matching**: Detects when a query exactly matches an FAQ question
3. **Direct Answers**: Returns pre-defined answers without LLM processing
4. **Format Preservation**: Maintains FAQ content format in responses

Sources:
- [qanything_kernel/core/local_doc_qa.py:558-574](qanything_kernel/core/local_doc_qa.py:558-574)

## API Integration

The LocalDocQA Core integrates with the API server through handlers that process various operations:

| Endpoint | Handler | LocalDocQA Functionality |
|----------|---------|--------------------------|
| `/api/local_doc_qa/local_doc_chat` | `local_doc_chat` | Question answering with knowledge bases |
| `/api/local_doc_qa/new_knowledge_base` | `new_knowledge_base` | Create new knowledge bases |
| `/api/local_doc_qa/upload_files` | `upload_files` | Process and index document files |
| `/api/local_doc_qa/upload_weblink` | `upload_weblink` | Process and index web content |
| `/api/local_doc_qa/upload_faqs` | `upload_faqs` | Process and index FAQs |
| `/api/local_doc_qa/get_rerank_results` | `get_rerank_results` | Document reranking operations |

The API integration allows:

1. **User Interaction**: Processing user queries and returning answers
2. **Knowledge Management**: Creating and managing knowledge bases
3. **Document Management**: Uploading and indexing various document types
4. **System Administration**: Monitoring and controlling system operations

Sources:
- [qanything_kernel/qanything_server/handler.py:64-806](qanything_kernel/qanything_server/handler.py:64-806)
- [qanything_kernel/qanything_server/sanic_api.py:72-100](qanything_kernel/qanything_server/sanic_api.py:72-100)

## Dependencies and Configuration

LocalDocQA relies on several external dependencies and configuration parameters:

| Category | Configuration | Purpose |
|----------|--------------|---------|
| **Prompt Templates** | `PROMPT_TEMPLATE`, `CUSTOM_PROMPT_TEMPLATE` | Templates for generating LLM prompts |
| **Vector Search** | `VECTOR_SEARCH_TOP_K`, `VECTOR_SEARCH_SCORE_THRESHOLD` | Parameters for vector similarity search |
| **Chunking** | `DEFAULT_CHILD_CHUNK_SIZE`, `DEFAULT_PARENT_CHUNK_SIZE` | Document chunking size configuration |
| **Model Configuration** | `LOCAL_EMBED_MAX_LENGTH` | Maximum text length for embedding |
| **Infrastructure** | `MILVUS_HOST_LOCAL`, `MYSQL_HOST_LOCAL`, `ES_URL` | Connection parameters for storage systems |

All configuration parameters are defined in `model_config.py` and accessed by LocalDocQA as needed.

Sources:
- [qanything_kernel/configs/model_config.py:1-234](qanything_kernel/configs/model_config.py:1-234)
- [qanything_kernel/core/local_doc_qa.py:1-7](qanything_kernel/core/local_doc_qa.py:1-7)

## Conclusion

The LocalDocQA Core functions as the central orchestration component of the QAnything system, bringing together:

1. **Document Retrieval**: Efficient access to knowledge through vector and keyword search
2. **Advanced Relevance**: Document reranking for improved answer quality
3. **Optimized Prompting**: Token-aware prompt generation that maximizes context utilization
4. **LLM Integration**: Connection to powerful language models for answer generation
5. **Multi-source Knowledge**: Integration of knowledge bases with web search capabilities
6. **Special Case Handling**: Optimized processing for FAQs and chat history

This comprehensive architecture enables QAnything to provide accurate, context-aware answers to user queries across a wide range of document types and knowledge sources.

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



The API Server is the HTTP interface component of the QAnything system, providing RESTful endpoints for clients to interact with the system's knowledge base and question-answering capabilities. This page documents the architecture, endpoints, and request handling patterns of the Sanic-based API server.

For information about the core QA functionality, see [LocalDocQA Core](#3.1).

## Architecture Overview

The API Server is built using the Sanic asynchronous web framework and serves as the bridge between client applications and QAnything's core functionality. It initializes the LocalDocQA component at startup and routes HTTP requests to appropriate handler functions.

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web UI"]
        Scripts["Client Scripts"]
        ThirdParty["Third-party Applications"]
    end

    subgraph "API Server"
        SanicApp["Sanic Application (sanic_api.py)"]
        Handlers["Request Handlers (handler.py)"]
        Middleware["Middleware"]
    end

    subgraph "Core Components"
        LocalDocQA["LocalDocQA"]
        Retriever["ParentRetriever"]
        EmbedClient["Embedding Client"]
        RerankClient["Rerank Client"]
    end

    subgraph "Storage Systems"
        Milvus[(Milvus Vector DB)]
        MySQL[(MySQL DB)]
        ES[(Elasticsearch)]
    end

    WebUI -->|"HTTP Requests"| SanicApp
    Scripts -->|"HTTP Requests"| SanicApp
    ThirdParty -->|"HTTP Requests"| SanicApp
    
    SanicApp -->|"Routes to"| Handlers
    Handlers -->|"Uses"| LocalDocQA
    
    LocalDocQA -->|"Document Retrieval"| Retriever
    LocalDocQA -->|"Embedding"| EmbedClient
    LocalDocQA -->|"Reranking"| RerankClient
    
    Retriever -->|"Vector Search"| Milvus
    Retriever -->|"Text Search"| ES
    LocalDocQA -->|"Metadata Management"| MySQL
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:37-50](), [qanything_kernel/core/local_doc_qa.py:35-47]()

## Server Initialization

The server initialization process occurs in `sanic_api.py`:

1. Command-line arguments are parsed for host, port, and worker settings
2. A Sanic application is created with the name "QAnything"
3. Global configurations like CORS and maximum request size are set
4. A LocalDocQA instance is initialized before the server starts
5. API routes are registered
6. The server starts with the specified configuration

```mermaid
sequenceDiagram
    participant Main as "main() function"
    participant App as "Sanic App"
    participant LocalDocQA as "LocalDocQA instance"
    participant EventHandlers as "Server Event Handlers"

    Main->>App: Create Sanic app "QAnything"
    Main->>App: Set CORS_ORIGINS="*"
    Main->>App: Set REQUEST_MAX_SIZE=128MB
    Main->>App: Register static file routes

    App->>EventHandlers: Register @before_server_start
    EventHandlers->>LocalDocQA: Initialize LocalDocQA
    EventHandlers->>App: Set app.ctx.local_doc_qa

    Main->>App: Register API routes
    Main->>App: Run server (host, port, workers)
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:30-56]()

## API Endpoints

The API Server exposes multiple endpoint categories to support different aspects of the QAnything system:

### Knowledge Base Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/new_knowledge_base` | POST | Create a new knowledge base |
| `/api/local_doc_qa/list_knowledge_base` | POST | List existing knowledge bases |
| `/api/local_doc_qa/rename_knowledge_base` | POST | Rename a knowledge base |
| `/api/local_doc_qa/delete_knowledge_base` | POST | Delete a knowledge base |

### Document Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/upload_files` | POST | Upload files to a knowledge base |
| `/api/local_doc_qa/upload_weblink` | POST | Add web content to a knowledge base |
| `/api/local_doc_qa/upload_faqs` | POST | Upload FAQ pairs to a knowledge base |
| `/api/local_doc_qa/list_files` | POST | List documents in a knowledge base |
| `/api/local_doc_qa/delete_files` | POST | Delete documents from a knowledge base |

### Question Answering

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/local_doc_chat` | POST | Ask questions against knowledge bases |
| `/api/local_doc_qa/get_rerank_results` | POST | Get reranked document results |

### Bot Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/new_bot` | POST | Create a new bot configuration |
| `/api/local_doc_qa/delete_bot` | POST | Delete a bot |
| `/api/local_doc_qa/update_bot` | POST | Update bot settings |
| `/api/local_doc_qa/get_bot_info` | POST | Get bot information |

### Utility Functions

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health_check` | GET | Server health check |
| `/api/local_doc_qa/get_total_status` | POST | Get status of knowledge bases |
| `/api/local_doc_qa/clean_files_by_status` | POST | Clean up files by status |

Sources: [qanything_kernel/qanything_server/sanic_api.py:71-100]()

## Route Registration

All API endpoints are registered in `sanic_api.py` by connecting URL patterns to handler functions defined in `handler.py`. Each endpoint has a specific HTTP method (mostly POST) and is associated with a single handler function.

```python
app.add_route(new_knowledge_base, "/api/local_doc_qa/new_knowledge_base", methods=['POST'])
app.add_route(upload_files, "/api/local_doc_qa/upload_files", methods=['POST'])
app.add_route(local_doc_chat, "/api/local_doc_qa/local_doc_chat", methods=['POST'])
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:73-100]()

## Request Processing Flow

The API Server follows a consistent pattern for processing requests:

```mermaid
flowchart TD
    Client["Client"] -->|"HTTP Request"| SanicRouter["Sanic Router"]
    SanicRouter -->|"Route to Handler"| HandlerFunc["Handler Function (handler.py)"]
    
    subgraph "Request Processing"
        HandlerFunc -->|"1. Extract Parameters"| SafeGet["safe_get() utility"]
        SafeGet -->|"2. Validate"| Validation["Parameter Validation"]
        Validation -->|"3. Process"| Core["Call LocalDocQA methods"]
        Core -->|"4. Format Response"| Format["Format JSON Response"]
    end
    
    Format -->|"HTTP Response"| Client

    subgraph "Common Error Cases"
        Validation -.->|"Invalid user_id"| Error1["Error 2001: Invalid parameters"]
        Validation -.->|"KB not found"| Error2["Error 2003: Resource not found"]
        Validation -.->|"Files not found"| Error3["Error 2004: Files not found"]
        Core -.->|"Resource limits"| Error4["Error 2002: Resource limit exceeded"]
    end
```

Sources: [qanything_kernel/qanything_server/handler.py:63-135](), [qanything_kernel/utils/general_utils.py:95-115]()

## Parameter Handling

The API Server uses a utility function called `safe_get()` to extract parameters from various request sources (JSON body, query parameters, form data) in a consistent manner. This function is defined in `general_utils.py` and used throughout the handler functions.

Key parameters often include:
- `user_id`: Identifier for the user
- `user_info`: Additional user information
- `kb_id`: Knowledge base identifier
- `file_id`/`file_ids`: Document identifier(s)

The function handles missing parameters by returning a default value, making the handler code more robust.

Sources: [qanything_kernel/utils/general_utils.py:95-115]()

## User Authentication

Request handlers perform basic validation of the `user_id` and `user_info` parameters. The `user_id` must follow specific formatting rules (alphanumeric with underscores, starting with a letter) and `user_info` must be numeric. 

These validation checks are performed using the `check_user_id_and_user_info()` utility function, which returns a tuple containing a boolean success value and an error message if validation fails.

```python
passed, msg = check_user_id_and_user_info(user_id, user_info)
if not passed:
    return sanic_json({"code": 2001, "msg": msg})
```

Sources: [qanything_kernel/utils/general_utils.py:362-372](), [qanything_kernel/qanything_server/handler.py:65-71]()

## Background Processing

For long-running operations, the API Server uses background processing to avoid blocking the request-response cycle. This is implemented using Sanic's event loop and ThreadPoolExecutor.

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "Handler Function"
    participant BackgroundTask as "run_in_background()"
    participant ThreadPool as "ThreadPoolExecutor"
    
    Client->>Handler: HTTP Request
    Handler->>Handler: Initial Processing
    Handler->>BackgroundTask: asyncio.create_task(run_in_background(func, *args))
    Handler->>Client: Immediate Response (status: processing)
    
    BackgroundTask->>ThreadPool: Submit task
    ThreadPool->>ThreadPool: Execute task
```

The server uses the `run_in_background()` function to execute synchronous code asynchronously, particularly for operations like deleting resources from storage systems.

Sources: [qanything_kernel/qanything_server/handler.py:41-45](), [qanything_kernel/qanything_server/handler.py:474-483]()

## Question Answering Flow

The most complex endpoint is `/api/local_doc_qa/local_doc_chat`, which handles the question answering process. This endpoint takes a query, knowledge base IDs, and various LLM parameters, then returns an answer based on the retrieved documents.

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "local_doc_chat Handler"
    participant LocalDocQA
    participant Retriever
    participant LLM
    
    Client->>Handler: POST /api/local_doc_qa/local_doc_chat
    Handler->>Handler: Extract parameters
    
    alt Has bot_id
        Handler->>Handler: Load bot settings
    end
    
    Handler->>LocalDocQA: get_knowledge_based_answer()
    
    alt Has chat history
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents()
    Retriever-->>LocalDocQA: Return relevant documents
    
    alt Rerank enabled
        LocalDocQA->>LocalDocQA: Rerank documents
    end
    
    LocalDocQA->>LocalDocQA: Generate prompt with documents
    LocalDocQA->>LLM: Generate answer
    
    alt Streaming enabled
        loop For each token
            LLM-->>LocalDocQA: Token
            LocalDocQA-->>Handler: Stream token
            Handler-->>Client: Stream response
        end
    else Regular response
        LLM-->>LocalDocQA: Complete answer
        LocalDocQA-->>Handler: Complete response
        Handler-->>Client: JSON response
    end
```

Sources: [qanything_kernel/qanything_server/handler.py:643-819](), [qanything_kernel/core/local_doc_qa.py:418-817]()

## Response Format

All API endpoints return responses in a consistent JSON format:

```json
{
  "code": 200,               // Status code (200 for success, 2xxx for errors)
  "msg": "success message",  // Status message
  "data": { ... }            // Response data (optional)
}
```

Common error codes include:
- 2001: Invalid parameters
- 2002: Resource limit exceeded
- 2003: Resource not found
- 2004: File not found
- 2005: Validation error
- 2006: Conflicting parameters

Sources: [qanything_kernel/qanything_server/handler.py:92-94](), [qanything_kernel/qanything_server/handler.py:175-178]()

## Configuration Options

The API Server accepts several command-line arguments:

- `--host`: Host address to bind (default: 0.0.0.0)
- `--port`: Port to listen on (default: 8777)
- `--workers`: Number of worker processes (default: 4)

The server configuration is defined in `sanic_api.py`, including:
- Maximum request size: 128MB
- CORS policy: Allow all origins
- Static file serving for the web UI

Sources: [qanything_kernel/qanything_server/sanic_api.py:31-35](), [qanything_kernel/qanything_server/sanic_api.py:38-43]()

## Usage Examples

### Creating a Knowledge Base

```
POST /api/local_doc_qa/new_knowledge_base
{
  "user_id": "user123",
  "user_info": "1234",
  "kb_name": "Test Knowledge Base"
}
```

Response:
```json
{
  "code": 200,
  "msg": "success create knowledge base KB1234abcd",
  "data": {
    "kb_id": "KB1234abcd",
    "kb_name": "Test Knowledge Base",
    "timestamp": "202405151234"
  }
}
```

### Uploading Files

```
POST /api/local_doc_qa/upload_files
Content-Type: multipart/form-data
{
  "user_id": "user123",
  "user_info": "1234",
  "kb_id": "KB1234abcd",
  "files": [file1, file2, ...]
}
```

Response:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234abcd",
      "file_name": "document.pdf",
      "status": "gray",
      "bytes": 1024,
      "timestamp": "202405151235"
    },
    ...
  ]
}
```

### Asking a Question

```
POST /api/local_doc_qa/local_doc_chat
{
  "user_id": "user123",
  "user_info": "1234",
  "kb_ids": ["KB1234abcd"],
  "question": "What is the capital of France?",
  "model": "gpt-4o-mini",
  "api_base": "https://api.openai.com/v1",
  "api_key": "your-api-key",
  "streaming": true
}
```

Response (streaming):
```
data: {"answer": "The capital of France is "}
data: {"answer": "Paris"}
data: {"answer": "."}
data: [DONE]
```

Or non-streaming response:
```json
{
  "code": 200,
  "result": "The capital of France is Paris.",
  "condense_question": "What is the capital of France?",
  "source_documents": [
    {
      "file_id": "f1234abcd",
      "file_name": "document.pdf",
      "content": "Paris is the capital and most populous city of France...",
      "score": "0.95"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:63-94](), [qanything_kernel/qanything_server/handler.py:181-268](), [qanything_kernel/qanything_server/handler.py:643-819]()

## Server Deployment Configuration

The API Server is typically deployed using Docker, with the server started by the `run.sh` script in the project root. The server runs within a container and listens on port 8777 by default.

Environmental variables can influence server behavior:
- `GATEWAY_IP`: IP address used for internal service communications

The server is designed to work with other services like Milvus, MySQL, and Elasticsearch, which are typically deployed as separate containers within the same Docker network.

Sources: [qanything_kernel/qanything_server/sanic_api.py:102-103](), [qanything_kernel/configs/model_config.py:5-6]()

## Performance Considerations

- The server uses multiple worker processes (default: 4) to handle concurrent requests
- The `sanic_api.py` file sets `WorkerManager.THRESHOLD = 6000` to configure Sanic's worker manager
- Large file uploads are supported with a maximum request size of 128MB
- For long-running operations like document processing, the server uses background tasks to avoid blocking the response cycle

Sources: [qanything_kernel/qanything_server/sanic_api.py:28](), [qanything_kernel/qanything_server/sanic_api.py:42-43]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)
- [run.sh](run.sh)

</details>



QAnything integrates Large Language Models (LLMs) for generating natural language responses based on retrieved documents. The system supports OpenAI API-compatible models through a flexible architecture that allows for customization of model parameters, prompt templates, and retrieval settings.

This page explains how LLM integration works in QAnything, including architecture, implementation details, configuration options, and usage patterns.

## Architecture Overview

The LLM component functions as the reasoning engine that generates coherent answers based on retrieved document chunks. The diagram below illustrates how the LLM integration fits into the broader QAnything system:

```mermaid
graph TD
    User["User"] --> |"HTTP Request"| APIHandler["API Handler (handler.py)"]
    APIHandler --> |"Extract LLM Parameters"| LocalDocQA["LocalDocQA"]
    LocalDocQA --> |"Create LLM Instance"| OpenAILLM["OpenAILLM"]
    LocalDocQA --> |"Retrieve Documents"| Retriever["ParentRetriever"]
    
    Retriever --> |"Return Documents"| LocalDocQA
    LocalDocQA --> |"Process & Filter Documents"| LocalDocQA
    LocalDocQA --> |"Generate Prompt"| PromptTemplates["Prompt Templates"]
    
    PromptTemplates --> |"Format Prompt"| LocalDocQA
    LocalDocQA --> |"Send Prompt"| OpenAILLM
    
    OpenAILLM --> |"API Call"| OpenAIAPI["OpenAI API"]
    OpenAIAPI --> |"Response"| OpenAILLM
    OpenAILLM --> |"Streaming Tokens"| LocalDocQA
    LocalDocQA --> |"Formatted Answer"| APIHandler
    APIHandler --> |"HTTP Response"| User
```

Sources:
- qanything_kernel/connector/llm/llm_for_openai_api.py
- qanything_kernel/core/local_doc_qa.py
- qanything_kernel/qanything_server/handler.py

## LLM Implementation

The core of the LLM integration is the `OpenAILLM` class, which provides a flexible interface for communicating with OpenAI API-compatible endpoints.

```mermaid
classDiagram
    class OpenAILLM {
        -model: string
        -max_token: int
        -token_window: int
        -temperature: float
        -top_p: float
        -client: OpenAI
        -tokenizer: tiktoken
        +__init__(model, max_token, api_base, api_key, api_context_length, top_p, temperature)
        +num_tokens_from_messages(messages): int
        +num_tokens_from_docs(docs): int
        +_call(messages, streaming): generator
        +generatorAnswer(prompt, history, streaming): generator
    }
```

The `OpenAILLM` class provides several key functionalities:

1. **Token Management**: Counts tokens in messages and documents to ensure prompts fit within model context windows
2. **API Communication**: Handles communication with OpenAI-compatible API endpoints
3. **Streaming Support**: Provides token-by-token streaming for responsive UI experiences
4. **History Management**: Maintains conversation history for contextual responses

Example initialization from `local_doc_qa.py`:

```python
custom_llm = OpenAILLM(model, max_token, api_base, api_key, api_context_length, top_p, temperature)
```

Sources:
- qanything_kernel/connector/llm/llm_for_openai_api.py:10-177
- qanything_kernel/core/local_doc_qa.py:423

## Question Answering Process

The integration of LLMs in the question answering process is orchestrated by the `get_knowledge_based_answer` method in `LocalDocQA`. This method handles the entire pipeline from question rewriting to document retrieval to LLM answer generation.

```mermaid
sequenceDiagram
    participant Handler as "handler.py"
    participant LocalDocQA as "local_doc_qa.py"
    participant Retriever as "ParentRetriever"
    participant Rerank as "YouDaoRerank"
    participant OpenAILLM as "OpenAILLM"
    participant API as "OpenAI API"
    
    Handler->>LocalDocQA: get_knowledge_based_answer(model, query, kb_ids, ...)
    LocalDocQA->>OpenAILLM: create instance(model, max_token, ...)
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents(query, kb_ids, ...)
    Retriever-->>LocalDocQA: Retrieved documents
    
    alt Rerank Enabled
        LocalDocQA->>Rerank: arerank_documents(query, documents)
        Rerank-->>LocalDocQA: Reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents(...)
    LocalDocQA->>LocalDocQA: generate_prompt(query, source_docs, prompt_template)
    
    LocalDocQA->>OpenAILLM: generatorAnswer(prompt, history, streaming)
    OpenAILLM->>API: chat.completions.create(...)
    
    loop For each token from API
        API-->>OpenAILLM: token
        OpenAILLM-->>LocalDocQA: AnswerResult
        LocalDocQA-->>Handler: streaming response
    end
```

Key steps in the question answering process:

1. **LLM Initialization**: Create an `OpenAILLM` instance with specified parameters
2. **Question Processing**: Optionally rewrite the question based on conversation history
3. **Document Retrieval**: Retrieve relevant documents from specified knowledge bases
4. **Document Reranking**: Optionally rerank documents for better relevance
5. **Document Preparation**: Process and filter documents to fit within token limits
6. **Prompt Generation**: Create a prompt using a template and the retrieved documents
7. **LLM Answer Generation**: Send the prompt to the LLM for answer generation
8. **Response Streaming**: Stream the generated answer back to the client

Sources:
- qanything_kernel/core/local_doc_qa.py:418-640
- qanything_kernel/qanything_server/handler.py:644-786

## API Parameter Configuration

QAnything allows extensive customization of LLM behavior through API parameters. These can be provided directly in API calls or through pre-configured bot settings.

The table below shows the primary LLM parameters that can be configured:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| model | LLM model to use | gpt-4o-mini |
| max_token | Maximum tokens in response | (model specific) |
| temperature | Creativity/randomness of responses | 0.5 |
| top_p | Nucleus sampling parameter | 0.99 |
| api_base | API endpoint URL | (must be provided) |
| api_key | API authentication key | ollama |
| api_context_length | Maximum context window size | 4096 |
| custom_prompt | Custom prompt template | (none) |
| rerank | Enable document reranking | true |
| hybrid_search | Enable hybrid vector/keyword search | false |
| need_web_search | Enable web search for additional context | false |

These parameters are processed in the `local_doc_chat` handler:

```python
model = safe_get(req, 'model', 'gpt-4o-mini')
max_token = safe_get(req, 'max_token')
api_base = safe_get(req, 'api_base', '')
api_key = safe_get(req, 'api_key', 'ollama')
api_context_length = safe_get(req, 'api_context_length', 4096)
top_p = safe_get(req, 'top_p', 0.99)
temperature = safe_get(req, 'temperature', 0.5)
```

Sources:
- qanything_kernel/qanything_server/handler.py:683-704
- qanything_kernel/configs/model_config.py:155-163

## Prompt System

QAnything uses a sophisticated prompt system to guide LLM responses. The system includes several components that together produce high-quality, contextually appropriate answers.

```mermaid
graph TD
    PromptSystem["QAnything Prompt System"] --> SystemPrompt["System Prompt"]
    PromptSystem --> Instructions["Instructions"]
    PromptSystem --> Context["Document Context"]
    PromptSystem --> Question["User Question"]
    
    SystemPrompt --> MainTemplate["PROMPT_TEMPLATE"]
    Instructions --> MainTemplate
    Context --> MainTemplate
    Question --> MainTemplate
    
    CustomPrompt["Custom User Prompt"] --> CustomTemplate["CUSTOM_PROMPT_TEMPLATE"]
    Context --> CustomTemplate
    Question --> CustomTemplate
    
    MainTemplate --> FinalPrompt["Final LLM Prompt"]
    CustomTemplate --> FinalPrompt
    
    FinalPrompt --> LLM["OpenAI API"]
```

The prompt components include:

1. **System Prompt**: Provides general instructions and defines the assistant's behavior
2. **Instructions**: Detailed guidance on how to format the response and use reference material
3. **Document Context**: Retrieved document chunks with metadata and reference markers
4. **User Question**: The specific query to be answered

The system supports two main template types:

1. **Standard Template**: Combines system instructions with document context and user query
2. **Custom Template**: Allows users to provide their own instructions while maintaining document reference format

Example of prompt generation in `local_doc_qa.py`:

```python
def generate_prompt(self, query, source_docs, prompt_template):
    if source_docs:
        context = ''
        not_repeated_file_ids = []
        for doc in source_docs:
            doc_valid_content = re.sub(r'!\[figure]\(.*?\)', '', doc.page_content)
            file_id = doc.metadata['file_id']
            if file_id not in not_repeated_file_ids:
                if len(not_repeated_file_ids) != 0:
                    context += '</reference>\n'
                not_repeated_file_ids.append(file_id)
                if 'headers' in doc.metadata:
                    headers = f"headers={doc.metadata['headers']}"
                    context += f"<reference {headers}>[{len(not_repeated_file_ids)}]" + '\n' + doc_valid_content + '\n'
                else:
                    context += f"<reference>[{len(not_repeated_file_ids)}]" + '\n' + doc_valid_content + '\n'
            else:
                context += doc_valid_content + '\n'
        context += '</reference>\n'

        prompt = prompt_template.replace("{{context}}", context).replace("{{question}}", query)
    else:
        prompt = prompt_template.replace("{{question}}", query)
    return prompt
```

Sources:
- qanything_kernel/configs/model_config.py:27-153
- qanything_kernel/core/local_doc_qa.py:203-227

## Bot Integration

QAnything supports "bots" - pre-configured profiles with specific LLM settings and knowledge base bindings. When a bot is specified in an API call, its settings override the default parameters.

```mermaid
graph TD
    BotSystem["Bot System"] --> BotDefinition["Bot Definition"]
    BotDefinition --> BotBasics["Basic Settings"]
    BotDefinition --> LLMSettings["LLM Settings"]
    BotDefinition --> KBBinding["Knowledge Base Binding"]
    
    BotBasics --> BotID["bot_id"]
    BotBasics --> BotName["bot_name"]
    BotBasics --> Description["description"]
    BotBasics --> HeadImage["head_image"]
    BotBasics --> WelcomeMessage["welcome_message"]
    
    LLMSettings --> ModelSettings["Model Settings"]
    LLMSettings --> PromptSettings["Prompt Settings"]
    LLMSettings --> RetrievalSettings["Retrieval Settings"]
    
    ModelSettings --> Model["model"]
    ModelSettings --> MaxToken["max_token"]
    ModelSettings --> Temperature["temperature"]
    ModelSettings --> TopP["top_p"]
    ModelSettings --> APIBase["api_base"]
    ModelSettings --> APIKey["api_key"]
    
    PromptSettings --> CustomPrompt["prompt"]
    
    RetrievalSettings --> TopK["top_k"]
    RetrievalSettings --> Rerank["rerank"]
    RetrievalSettings --> HybridSearch["hybrid_search"]
    RetrievalSettings --> ChunkSize["chunk_size"]
    RetrievalSettings --> WebSearch["networking"]
    
    KBBinding --> KBIDs["kb_ids_str"]
```

When a bot ID is provided in a request, the system loads the bot's settings and uses them for the query:

```python
if bot_id:
    bot_info = local_doc_qa.milvus_summary.get_bot(None, bot_id)[0]
    bot_id, bot_name, desc, image, prompt, welcome, kb_ids_str, upload_time, user_id, llm_setting = bot_info
    kb_ids = kb_ids_str.split(',')
    custom_prompt = prompt
    llm_setting = json.loads(llm_setting)
    rerank = llm_setting.get('rerank', True)
    api_base = llm_setting.get('api_base', '')
    api_key = llm_setting.get('api_key', 'ollama')
    model = llm_setting.get('model', 'gpt-4o-mini')
    # Additional settings...
```

This integration allows organizations to create specialized bots for different use cases, departments, or knowledge domains, each with their own optimized settings.

Sources:
- qanything_kernel/qanything_server/handler.py:657-682
- qanything_kernel/configs/model_config.py:226-234

## API Call Flow

The following diagram shows the detailed flow of an LLM-based question answering API call, from request handling to response generation:

```mermaid
flowchart TD
    Start["API Request"] --> Handler["handler.local_doc_chat"]
    
    Handler --> CheckBot{"Bot ID\nSpecified?"}
    
    CheckBot -->|"Yes"| LoadBot["Load Bot Settings"]
    CheckBot -->|"No"| ParseParams["Parse API Parameters"]
    
    LoadBot --> ValidateParams["Validate Parameters"]
    ParseParams --> ValidateParams
    
    ValidateParams --> CheckKB{"Valid\nKnowledge Base?"}
    CheckKB -->|"No"| ErrorResponse["Return Error"]
    
    CheckKB -->|"Yes"| CallLLM["Call LocalDocQA.get_knowledge_based_answer"]
    
    CallLLM --> CreateLLM["Create OpenAILLM Instance"]
    CreateLLM --> RewriteQ["Process Question & History"]
    RewriteQ --> GetDocs["Retrieve Documents"]
    GetDocs --> ProcessDocs["Process & Filter Documents"]
    ProcessDocs --> GenPrompt["Generate Prompt"]
    GenPrompt --> SendPrompt["Send Prompt to LLM"]
    SendPrompt --> StreamResponse["Stream Response"]
    StreamResponse --> End["Complete Response"]
```

Sources:
- qanything_kernel/qanything_server/handler.py:644-786
- qanything_kernel/core/local_doc_qa.py:418-640

## Conclusion

The LLM integration in QAnything is a flexible and powerful system that enables natural language question answering over document repositories. Key characteristics include:

1. **Flexibility**: Support for different OpenAI API-compatible models and configurable parameters
2. **Prompt Engineering**: Sophisticated prompt templates that guide the LLM to generate high-quality responses
3. **Streaming Support**: Token-by-token streaming for a responsive user experience
4. **Bot Integration**: Pre-configured LLM settings for different use cases
5. **Context Management**: Handling of conversation history and document context

By leveraging this LLM integration, QAnything transforms static document repositories into interactive knowledge bases that can answer complex questions in natural language.

Sources:
- qanything_kernel/connector/llm/llm_for_openai_api.py
- qanything_kernel/core/local_doc_qa.py
- qanything_kernel/qanything_server/handler.py
- qanything_kernel/configs/model_config.py

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/connector/rerank/rerank_for_online_client.py](qanything_kernel/connector/rerank/rerank_for_online_client.py)
- [qanything_kernel/core/retriever/general_document.py](qanything_kernel/core/retriever/general_document.py)
- [qanything_kernel/core/retriever/parent_retriever.py](qanything_kernel/core/retriever/parent_retriever.py)
- [qanything_kernel/core/tools/web_search_tool.py](qanything_kernel/core/tools/web_search_tool.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_backend.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_server.py](qanything_kernel/dependent_server/embedding_server/embedding_server.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_torch_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_torch_backend.py)
- [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py](qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_backend.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_onnx_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_onnx_backend.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_server.py](qanything_kernel/dependent_server/rerank_server/rerank_server.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_torch_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_torch_backend.py)
- [qanything_kernel/utils/loader/json_loader.py](qanything_kernel/utils/loader/json_loader.py)
- [qanything_kernel/utils/loader/markdown_parser.py](qanything_kernel/utils/loader/markdown_parser.py)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [test/test.json](test/test.json)
- [test/test_result.txt](test/test_result.txt)

</details>



The Document Processing Pipeline in QAnything handles the transformation of raw user-uploaded documents into searchable knowledge bases. This pipeline is responsible for parsing different file types, chunking documents, generating embeddings, and storing them in appropriate databases to enable efficient retrieval during question answering. This document explains the architecture and flow of the document processing system, focusing on how documents are converted from their original format to vector representations.

For information about the question answering process that uses the processed documents, see [Two-Stage Retrieval Architecture](#2.1).

## Pipeline Overview

```mermaid
flowchart TD
    subgraph "Document Upload"
        API[API Endpoint] -->|Upload Document| MySQL[(MySQL DB)]
    end

    MySQL -->|Poll for Files with "gray" Status| InsertFilesServer["Insert Files Server"]

    subgraph "Document Processing"
        InsertFilesServer -->|Process File| LocalFileForInsert["LocalFileForInsert"]
        
        LocalFileForInsert -->|Split by File Type| FileTypeRouter{"File Type?"}
        
        FileTypeRouter -->|PDF| PDFParser["PDF Parser Server"]
        FileTypeRouter -->|Images| OCRServer["OCR Server"]
        FileTypeRouter -->|Text/Markdown| TextParser["Text Parser"]
        FileTypeRouter -->|Excel/Word| OfficeParser["Office Parser"]
        FileTypeRouter -->|URL| URLFetcher["URL Fetcher"]

        PDFParser --> MergeChunks
        OCRServer --> MergeChunks
        TextParser --> MergeChunks
        OfficeParser --> MergeChunks
        URLFetcher --> MergeChunks

        MergeChunks["Merge Short Chunks"] --> EnrichMetadata["Add Metadata"]
    end

    EnrichMetadata -->|Child Documents| ParentRetriever["Parent Retriever"]

    subgraph "Vector Processing"
        ParentRetriever -->|Generate Embeddings| EmbeddingServer["Embedding Server"]
        EmbeddingServer --> StoreEmbeddings["Store Documents and Embeddings"]
    end

    subgraph "Storage Systems"
        StoreEmbeddings -->|Document Vectors| Milvus[(Milvus Vector DB)]
        StoreEmbeddings -->|Full Text Index| ElasticSearch[(Elasticsearch)]
        StoreEmbeddings -->|Parent Documents| MySQL2[(MySQL DB)]
    end

    InsertFilesServer -->|Update Status to "green"/"red"| MySQL
```

Sources: [qanything_kernel/core/retriever/general_document.py:65-518](), [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:56-136](), [qanything_kernel/core/retriever/parent_retriever.py:186-211]()

## Insert Files Server

The Insert Files Server is the orchestrator of the document processing pipeline. It continuously polls the MySQL database for files with a "gray" status (newly uploaded but not yet processed) and processes them asynchronously.

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Server"
    participant MySQL as "MySQL DB"
    participant InsertServer as "Insert Files Server"
    participant Process as "Document Processing"
    
    Client->>API: Upload Document
    API->>MySQL: Store File (status="gray")
    
    loop Continuous Polling
        InsertServer->>MySQL: Query Files (status="gray")
        MySQL-->>InsertServer: File Information
        InsertServer->>MySQL: Update Status to "yellow"
        
        InsertServer->>Process: Process Document
        Process-->>InsertServer: Processing Results
        
        alt Success
            InsertServer->>MySQL: Update Status to "green"
        else Error
            InsertServer->>MySQL: Update Status to "red"
        end
    end
```

The server performs the following steps:

1. Poll MySQL for files with "gray" status
2. Update the file status to "yellow" (in progress)
3. Call the document processing functions
4. Update the status to "green" (success) or "red" (error) based on the outcome
5. Record processing metrics and statistics

The server distributes work among multiple workers to process files in parallel, with a modulo-based assignment to ensure even distribution.

Sources: [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:139-223](), [scripts/entrypoint.sh:68-69]()

## Document Parsing and Type-Specific Processing

The `LocalFileForInsert` class is responsible for processing different file types and converting them into a standard document format.

### Supported File Types and Processing Methods

| File Type | Processing Method | Implementation |
|-----------|-------------------|----------------|
| PDF | PDF Parser Server + Markdown conversion | `get_pdf_result_sync()` |
| Images (JPG/PNG) | OCR Server | `image_ocr_txt()` |
| Markdown | Custom Markdown parser | `convert_markdown_to_langchaindoc()` |
| Text | Text loader with encoding detection | `load_text()` |
| Word (.docx) | UnstructuredWordDocumentLoader | Via LangChain |
| Excel (.xlsx) | Excel to Markdown conversion | `excel_to_markdown()` |
| PowerPoint (.pptx) | UnstructuredPowerPointLoader | Via LangChain |
| CSV | CSVLoader | Via LangChain |
| JSON | JSONLoader | Custom implementation |
| Email (.eml) | UnstructuredEmailLoader | Via LangChain |
| URLs | Web content fetcher | `url_to_documents()` |
| FAQ | Direct conversion | Special handling |

Each file type has a specialized parsing method that extracts text and structural information from the source document.

Sources: [qanything_kernel/core/retriever/general_document.py:367-452](), [qanything_kernel/utils/loader/markdown_parser.py:182-288](), [qanything_kernel/utils/loader/json_loader.py:9-115]()

### Document Splitting Process

```mermaid
flowchart TD
    subgraph "File Type Detection"
        Start["split_file_to_docs()"] --> FileType{"Determine File Type"}
    end
    
    subgraph "Type-Specific Processing"
        FileType -->|PDF| PDF["Call PDF Parser Service"]
        FileType -->|Image| OCR["Call OCR Service"]
        FileType -->|Markdown| MD["Parse Markdown Structure"]
        FileType -->|Excel| XL["Convert to Markdown Tables"]
        FileType -->|Other| Default["Use Appropriate Loader"]
        
        PDF --> ExtractedText["Raw Extracted Text"]
        OCR --> ExtractedText
        MD --> ExtractedText
        XL --> ExtractedText
        Default --> ExtractedText
    end
    
    subgraph "Post-Processing"
        ExtractedText --> Metadata["inject_metadata()"]
        Metadata --> MergeShort["Merge Short Documents"]
        MergeShort --> TableExtraction["Table Processing (if needed)"]
    end
    
    TableExtraction --> FinalDocs["Document Chunks"]
```

After parsing, each document chunk is enriched with metadata including:
- User ID, knowledge base ID, file ID
- File name, location and URL (if applicable)
- Title hierarchy information (for structured documents)
- Table information (if applicable)
- Image references (if present)

Sources: [qanything_kernel/core/retriever/general_document.py:455-518](), [qanything_kernel/utils/loader/markdown_parser.py:30-157]()

## Document Embedding and Storage

Once the documents are parsed and chunked, they are processed by the Parent Retriever, which handles the embedding and storage process.

### Two-Level Chunking Strategy

QAnything uses a two-level chunking strategy:

1. **Parent Documents**: Larger chunks that preserve context (DEFAULT_PARENT_CHUNK_SIZE)
2. **Child Documents**: Smaller, more specific chunks for embedding and retrieval (DEFAULT_CHILD_CHUNK_SIZE)

This approach balances search precision with context preservation, ensuring that retrieved documents contain enough context for the LLM to generate accurate answers.

```mermaid
flowchart TD
    subgraph "Input"
        OriginalDoc["Original Document"]
    end
    
    subgraph "Parent-Child Split"
        OriginalDoc --> ParentSplitter["Parent Splitter"]
        ParentSplitter --> Parent1["Parent Document 1"]
        ParentSplitter --> Parent2["Parent Document 2"]
        
        Parent1 --> ChildSplitter1["Child Splitter"]
        Parent2 --> ChildSplitter2["Child Splitter"]
        
        ChildSplitter1 --> Child1["Child 1.1"]
        ChildSplitter1 --> Child2["Child 1.2"]
        ChildSplitter2 --> Child3["Child 2.1"]
        ChildSplitter2 --> Child4["Child 2.2"]
    end
    
    subgraph "Storage"
        Child1 --> MilvusStore["Milvus Vector DB"]
        Child2 --> MilvusStore
        Child3 --> MilvusStore
        Child4 --> MilvusStore
        
        Child1 --> ESStore["Elasticsearch"]
        Child2 --> ESStore
        Child3 --> ESStore
        Child4 --> ESStore
        
        Parent1 --> MySQLStore["MySQL DocStore"]
        Parent2 --> MySQLStore
    end
```

This design allows for efficient retrieval:
1. Vector search and keyword search are performed on child documents
2. When a child document is identified as relevant, its parent document is retrieved for context

Sources: [qanything_kernel/core/retriever/parent_retriever.py:159-185](), [qanything_kernel/core/retriever/parent_retriever.py:77-156]()

### Embedding Process

The embedding process converts text chunks into vector representations using the Embedding Server. The server uses either PyTorch or ONNX for efficient inference.

```mermaid
sequenceDiagram
    participant ParentRetriever
    participant EmbeddingServer
    participant Milvus
    participant ElasticSearch
    participant MySQL

    ParentRetriever->>ParentRetriever: Split into parent/child documents
    
    ParentRetriever->>EmbeddingServer: Batch document chunks
    EmbeddingServer-->>ParentRetriever: Vector embeddings
    
    ParentRetriever->>Milvus: Store child document vectors
    Milvus-->>ParentRetriever: Success response
    
    ParentRetriever->>ElasticSearch: Index child documents for text search
    ElasticSearch-->>ParentRetriever: Success response
    
    ParentRetriever->>MySQL: Store parent documents
    MySQL-->>ParentRetriever: Success response
```

The embedding server uses an efficient batching strategy to process multiple documents in parallel, with optimized memory usage.

Sources: [qanything_kernel/dependent_server/embedding_server/embedding_server.py:34-47](), [qanything_kernel/dependent_server/embedding_server/embedding_backend.py:22-48](), [qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py:139-146]()

## Error Handling and Monitoring

The document processing pipeline includes comprehensive error handling and status tracking:

1. **Status tracking**: Files progress through states (gray → yellow → green/red)
   - Gray: Newly uploaded, not yet processed
   - Yellow: Currently being processed
   - Green: Successfully processed
   - Red: Error occurred during processing

2. **Timeout handling**: Both parsing and embedding processes have configurable timeouts to prevent hanging

3. **Error recovery**: If an error occurs, the system rolls back operations and sets the file status to "red"

4. **Metrics collection**: Processing times and resource usage are recorded for monitoring and optimization

Sources: [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:70-135]()

## Microservices Architecture

The document processing pipeline is implemented as a set of microservices that work together:

```mermaid
flowchart LR
    subgraph "Client"
        User["User"] --> API["API Server"]
    end
    
    subgraph "Processing Services"
        API --> InsertServer["Insert Files Server"]
        InsertServer --> EmbedServer["Embedding Server"]
        InsertServer --> PDFServer["PDF Parser Server"]
        InsertServer --> OCRServer["OCR Server"]
    end
    
    subgraph "Storage"
        EmbedServer --> Milvus[(Milvus Vector DB)]
        EmbedServer --> ES[(Elasticsearch)]
        InsertServer --> MySQL[(MySQL DB)]
    end
```

These services are deployed as separate processes within a Docker container, providing modularity and scalability. The `entrypoint.sh` script starts and manages these services.

Sources: [scripts/entrypoint.sh:60-70]()

## Performance Considerations

Several optimizations enhance the performance of the document processing pipeline:

1. **Batched processing**: Documents are processed in batches to optimize throughput
2. **Parallel workers**: Multiple worker processes handle document processing concurrently
3. **Efficient embedding**: ONNX runtime provides optimized model inference
4. **Short document merging**: Very short document chunks are merged to reduce overhead
5. **Specialized parsers**: Custom parsers for different document types optimize extraction

Key performance metrics:
- Parsing time (affected by document type and size)
- Embedding time (affected by chunk size and embedding model)
- Storage time (affected by database performance)

Sources: [qanything_kernel/core/retriever/general_document.py:487-517](), [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:139-151]()

## Integration with the Question Answering System

The document processing pipeline creates the foundation for QAnything's question answering capabilities:

1. Documents are processed and stored in vector databases
2. When a user asks a question, the system retrieves relevant document chunks
3. Retrieved chunks are reranked for relevance using the Rerank Server
4. The most relevant chunks are passed to the LLM for answer generation

This pipeline ensures that documents are properly indexed and can be efficiently retrieved during the QA process.

Sources: [qanything_kernel/core/retriever/parent_retriever.py:212-247](), [qanything_kernel/connector/rerank/rerank_for_online_client.py:35-57]()

---

# Page: Document Loading and Parsing

# Document Loading and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/core/retriever/general_document.py](qanything_kernel/core/retriever/general_document.py)
- [qanything_kernel/core/retriever/parent_retriever.py](qanything_kernel/core/retriever/parent_retriever.py)
- [qanything_kernel/core/tools/web_search_tool.py](qanything_kernel/core/tools/web_search_tool.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_backend.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_backend.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_server.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_server.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/layout/table_cls/infer_onnx.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/layout/table_cls/infer_onnx.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/layout/table_rec/pipeline.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/layout/table_rec/pipeline.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/parser/pdf_parser.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/parser/pdf_parser.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/layout_recognizer.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/layout_recognizer.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/recognizer.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/recognizer.py)
- [qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/table_structure_recognizer_lore.py](qanything_kernel/dependent_server/pdf_parser_server/pdf_to_markdown/core/vision/table_structure_recognizer_lore.py)
- [qanything_kernel/utils/loader/json_loader.py](qanything_kernel/utils/loader/json_loader.py)
- [qanything_kernel/utils/loader/markdown_parser.py](qanything_kernel/utils/loader/markdown_parser.py)
- [test/test.json](test/test.json)
- [test/test_result.txt](test/test_result.txt)

</details>



The Document Loading and Parsing component in QAnything is responsible for ingesting various document formats, extracting their content, and converting them into a structured format suitable for further processing. This module handles the initial phase of document processing before embedding generation and vector storage.

For information about how processed documents are split into chunks and converted to embeddings, see [Document Chunking and Embedding](#4.2).

## Overview of Document Loading Process

The document loading process begins when a file is uploaded to the system. The file is processed by the `LocalFileForInsert` class, which determines the file type and routes it to the appropriate parser. After content extraction, the documents are enriched with metadata and prepared for further processing.

```mermaid
flowchart TD
    A["File Upload"] --> B["LocalFileForInsert"]
    B --> C{"File Type Detection"}
    C -->|"PDF"| D1["PDF Parser"]
    C -->|"Markdown"| D2["Markdown Parser"]
    C -->|"Image"| D3["OCR Processing"]
    C -->|"DOCX/XLSX/PPTX"| D4["Office Parser"]
    C -->|"URL"| D5["URL Loader"]
    C -->|"Text/CSV/JSON"| D6["Text Parser"]
    
    D1 --> E["Document Objects"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    
    E --> F["Metadata Injection"]
    F --> G["Document Merging"]
    G --> H["Return Processed Documents"]
```

Sources: [qanything_kernel/core/retriever/general_document.py:65-94](qanything_kernel/core/retriever/general_document.py:65-94), [qanything_kernel/core/retriever/general_document.py:366-452](qanything_kernel/core/retriever/general_document.py:366-452)

## Supported Document Types

QAnything supports a wide range of document formats, each processed by specialized parsers:

| Format | File Extension | Parser / Loader | Description |
|--------|---------------|-----------------|-------------|
| Markdown | .md | `convert_markdown_to_langchaindoc` | Preserves hierarchical structure |
| Plain Text | .txt | `TextLoader` | Handles different encodings |
| PDF | .pdf | `PdfLoader` & `UnstructuredPaddlePDFLoader` | Advanced layout recognition |
| Images | .jpg, .png, .jpeg | OCR service | Converts images to text |
| Word | .docx | `UnstructuredWordDocumentLoader` | Extracts text and structure |
| Excel | .xlsx | `excel_to_markdown` & CSV conversion | Preserves table structure |
| PowerPoint | .pptx | `UnstructuredPowerPointLoader` | Extracts slides content |
| Email | .eml | `UnstructuredEmailLoader` | Processes email content |
| JSON | .json | `JSONLoader` | Flattens JSON structure |
| CSV | .csv | `CSVLoader` | Processes tabular data |
| Web Pages | URL | `url_to_documents` | Fetches and converts HTML to markdown |
| FAQ | N/A | Direct handling | Processes QA pairs |

Sources: [qanything_kernel/core/retriever/general_document.py:366-452](qanything_kernel/core/retriever/general_document.py:366-452)

## Core Implementation: LocalFileForInsert Class

The `LocalFileForInsert` class serves as the central coordinator for processing different file types:

```mermaid
classDiagram
    class LocalFileForInsert {
        +chunk_size: int
        +user_id: str
        +kb_id: str
        +file_id: str
        +docs: List[Document]
        +file_name: str
        +file_location: str
        +file_url: str
        +faq_dict: dict
        +file_path: str
        +mysql_client: KnowledgeBaseManager
        +split_file_to_docs()
        +inject_metadata(docs)
        +markdown_process(docs)
        +table_process(doc)
        +image_ocr_txt(filepath)
        +url_to_documents(file_path, file_name, file_url)
        +excel_to_markdown(file_path, markdown_path)
        +load_text(file_path)
    }
```

The class is initialized with metadata about the document:

```python
def __init__(self, user_id, kb_id, file_id, file_location, file_name, file_url, chunk_size, mysql_client):
    self.chunk_size = chunk_size
    self.markdown_text_splitter = RecursiveCharacterTextSplitter(
        separators=SEPARATORS, 
        chunk_size=chunk_size,
        chunk_overlap=0, 
        length_function=num_tokens_embed
    )
    self.user_id = user_id
    self.kb_id = kb_id
    self.file_id = file_id
    self.docs = []
    self.file_name = file_name
    self.file_location = file_location
    # ... additional initialization
```

Sources: [qanything_kernel/core/retriever/general_document.py:65-94](qanything_kernel/core/retriever/general_document.py:65-94)

## Document Loading Process

The main method for document loading is `split_file_to_docs()`, which determines the file type and calls the appropriate parser:

```python
def split_file_to_docs(self):
    if self.faq_dict:
        # Handle FAQ content
        docs = [Document(page_content=self.faq_dict['question'], metadata={"faq_dict": self.faq_dict})]
    elif self.file_url:
        # Handle URL
        docs = self.url_to_documents(self.file_path, self.file_name, self.file_url)
    elif self.file_path.lower().endswith(".md"):
        # Handle Markdown
        docs = convert_markdown_to_langchaindoc(self.file_path)
        docs = self.markdown_process(docs)
    elif self.file_path.lower().endswith(".txt"):
        # Handle Plain Text
        docs = self.load_text(self.file_path)
    elif self.file_path.lower().endswith(".pdf"):
        # Handle PDF
        markdown_file = get_pdf_result_sync(self.file_path)
        # ... PDF handling
    # ... handling for other file types
    self.inject_metadata(docs)
```

Sources: [qanything_kernel/core/retriever/general_document.py:366-452](qanything_kernel/core/retriever/general_document.py:366-452)

## File-specific Parsers

### PDF Parsing

PDF parsing is one of the more complex processes, involving multiple components:

```mermaid
flowchart TD
    A["PDF File"] --> B["pdf_parser_server"]
    B --> C["PdfLoader"]
    C --> D["Extract Layout/Structure"]
    D --> E["Process Tables/Figures"]
    E --> F["Convert to Markdown"]
    F --> G["markdown_parser"]
    G --> H["Document Objects"]
```

The PDF parser server processes PDF files in several steps:
1. Extract text and layout using OCR and layout recognition
2. Identify structural elements (titles, paragraphs, tables, figures)
3. Process tables with specialized table recognition
4. Convert all content to structured markdown
5. Process the markdown to create document objects

```python
def get_pdf_result_sync(file_path):
    try:
        data = {
            'filename': file_path,
            'save_dir': os.path.dirname(file_path)
        }
        headers = {"content-type": "application/json"}
        response = requests.post(f"http://{LOCAL_PDF_PARSER_SERVICE_URL}/pdfparser", 
                                json=data, headers=headers, timeout=240)
        response.raise_for_status()
        response_json = response.json()
        markdown_file = response_json.get('markdown_file')
        return markdown_file
    except Exception as e:
        insert_logger.warning(f"pdf parser error: {traceback.format_exc()}")
        return None
```

Sources: [qanything_kernel/core/retriever/general_document.py:47-62](qanything_kernel/core/retriever/general_document.py:47-62), [qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_backend.py:12-115](qanything_kernel/dependent_server/pdf_parser_server/pdf_parser_backend.py:12-115)

### Markdown Parsing

Markdown parsing preserves the hierarchical structure of documents:

```mermaid
flowchart TD
    A["Markdown File"] --> B["parse_markdown_mistune"]
    B --> C["Build Document Tree"]
    C --> D["convert_node_to_document"]
    D --> E["markdown_process"]
    E --> F["Document Objects"]
```

The markdown parser:
1. Parses the markdown using `mistune`
2. Builds a hierarchical document tree
3. Converts tree nodes to document objects
4. Processes tables and headers
5. Applies additional processing with `markdown_process`

```python
def convert_markdown_to_langchaindoc(md_file):
    doc_json = parse_markdown_mistune(md_file)
    node_lists = _convert_to_node_lists_dfs([doc_json])
    doc_lst = convert_node_to_document(node_lists)
    return doc_lst
```

Sources: [qanything_kernel/utils/loader/markdown_parser.py:283-288](qanything_kernel/utils/loader/markdown_parser.py:283-288)

### Image OCR

Images are processed using OCR to extract text:

```mermaid
flowchart TD
    A["Image File"] --> B["image_ocr_txt"]
    B --> C["Encode Image"]
    C --> D["Call OCR Service"]
    D --> E["Process OCR Result"]
    E --> F["Save as Text File"]
    F --> G["TextLoader"]
    G --> H["Document Objects"]
```

The OCR process:
1. Read and encode the image
2. Send to the OCR service
3. Process and format the extracted text
4. Save to a text file
5. Process the text file with `TextLoader`

```python
def image_ocr_txt(filepath, dir_path="tmp_files"):
    # Read the image
    img_np = open(filepath, 'rb').read()
    
    img_data = {
        "img64": base64.b64encode(img_np).decode("utf-8"),
    }
    
    # Call OCR service
    result = get_ocr_result_sync(img_data)
    
    ocr_result = [line for line in result if line]
    ocr_result = '\n'.join(ocr_result)
    
    # Save to text file
    txt_file_path = os.path.join(full_dir_path, "%s.txt" % (filename))
    with open(txt_file_path, 'w', encoding='utf-8') as fout:
        fout.write(ocr_result)
    
    return txt_file_path
```

Sources: [qanything_kernel/core/retriever/general_document.py:96-122](qanything_kernel/core/retriever/general_document.py:96-122)

### Office Documents Processing

Office documents (DOCX, XLSX, PPTX) are processed with specialized loaders:

```python
# For DOCX files
try:
    loader = UnstructuredWordDocumentLoader(self.file_path, strategy="fast")
    docs = loader.load()
except Exception as e:
    text = docx2txt.process(self.file_path)
    docs = [Document(page_content=text)]

# For XLSX files
try:
    markdown_file = self.excel_to_markdown(self.file_path, os.path.dirname(self.file_path))
    docs = convert_markdown_to_langchaindoc(markdown_file)
    docs = self.markdown_process(docs)
except Exception as e:
    # Fallback to CSV conversion
    docs = []
    excel_file = pd.ExcelFile(self.file_path)
    sheet_names = excel_file.sheet_names
    for idx, sheet_name in enumerate(sheet_names):
        xlsx = pd.read_excel(self.file_path, sheet_name=sheet_name, engine='openpyxl')
        # ... process and convert to CSV
```

Sources: [qanything_kernel/core/retriever/general_document.py:411-450](qanything_kernel/core/retriever/general_document.py:411-450)

### URL Processing

URLs are fetched and processed by converting HTML to markdown:

```python
def url_to_documents(self, file_path, file_name, file_url, dir_path="tmp_files"):
    headers = {
        "Accept": "application/json",
        "X-Return-Format": "markdown",
        "X-Timeout": "15",
    }
    response = requests.get(f"https://r.jina.ai/{file_url}", headers=headers, timeout=30)
    jina_response = response.json()
    if jina_response['code'] == 200:
        title = jina_response['data'].get('title', '')
        markdown_str = jina_response['data'].get('content', '')
        markdown_str = html_to_markdown(markdown_str)
        # Save as markdown and process
        md_file_path = os.path.join(full_dir_path, "%s.md" % (file_name))
        with open(md_file_path, 'w', encoding='utf-8') as fout:
            fout.write(markdown_str)
        docs = convert_markdown_to_langchaindoc(md_file_path)
        # ... additional processing
```

Sources: [qanything_kernel/core/retriever/general_document.py:255-291](qanything_kernel/core/retriever/general_document.py:255-291)

### JSON Processing

JSON files are processed by flattening their structure:

```python
def __flatten_json(self, item: Dict[str, Any], parent_key: str = '') -> List[str]:
    """Flatten a nested JSON structure."""
    items = []
    for k, v in item.items():
        new_key = f"{parent_key}.{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(self.__flatten_json(v, new_key))
        elif isinstance(v, list):
            for i, sub_item in enumerate(v):
                items.extend(self.__flatten_json({f"{i}": sub_item}, new_key))
        else:
            items.append(f"{new_key}: {v}")
    return items
```

Sources: [qanything_kernel/utils/loader/json_loader.py:103-115](qanything_kernel/utils/loader/json_loader.py:103-115)

## Post-Processing Steps

### Metadata Injection

After parsing, each document is enriched with metadata:

```python
def inject_metadata(self, docs: List[Document]):
    new_docs = []
    for doc in docs:
        page_content = re.sub(r'\t+', ' ', doc.page_content)  # Replace tabs with space
        page_content = re.sub(r'\n{3,}', '\n\n', page_content)  # Normalize newlines
        page_content = page_content.strip()  # Remove leading/trailing whitespace
        
        new_doc = Document(page_content=page_content)
        new_doc.metadata["user_id"] = self.user_id
        new_doc.metadata["kb_id"] = self.kb_id
        new_doc.metadata["file_id"] = self.file_id
        new_doc.metadata["file_name"] = self.file_name
        new_doc.metadata["nos_key"] = self.file_location
        new_doc.metadata["file_url"] = self.file_url
        new_doc.metadata["title_lst"] = doc.metadata.get("title_lst", [])
        new_doc.metadata["has_table"] = doc.metadata.get("has_table", False)
        new_doc.metadata["images"] = re.findall(r'!\[figure]\(\d+-figure-\d+.jpg.*?\)', page_content)
        new_doc.metadata["page_id"] = doc.metadata.get("page_id", 0)
        
        kb_name = self.mysql_client.get_knowledge_base_name([self.kb_id])[0][2]
        metadata_infos = {"知识库名": kb_name, '文件名': self.file_name}
        new_doc.metadata['headers'] = metadata_infos
        
        # Additional metadata processing
        new_docs.append(new_doc)
    # ...
```

Sources: [qanything_kernel/core/retriever/general_document.py:455-487](qanything_kernel/core/retriever/general_document.py:455-487)

### Document Merging

Small document chunks are merged to optimize processing:

```python
# merge short docs
merged_docs = []
for doc_idx, doc in enumerate(new_docs):
    if not merged_docs:
        merged_docs.append(doc)
    else:
        last_doc = merged_docs[-1]
        if num_tokens_embed(last_doc.page_content) + num_tokens_embed(doc.page_content) <= child_chunk_size or \
                num_tokens_embed(doc.page_content) < child_chunk_size / 4:
            # Merge documents if combined size is small enough
            tmp_content_slices = doc.page_content.split('\n')
            tmp_content_slices_clear = [line for line in tmp_content_slices if clear_string(line) not in
                                        [clear_string(t) for t in last_doc.metadata['title_lst']]]
            tmp_content = '\n'.join(tmp_content_slices_clear)
            last_doc.page_content += '\n\n' + tmp_content
            last_doc.metadata['title_lst'] += doc.metadata.get('title_lst', [])
            last_doc.metadata['has_table'] = last_doc.metadata.get('has_table', False) or doc.metadata.get(
                'has_table', False)
            last_doc.metadata['images'] += doc.metadata.get('images', [])
        else:
            merged_docs.append(doc)
```

Sources: [qanything_kernel/core/retriever/general_document.py:489-518](qanything_kernel/core/retriever/general_document.py:489-518)

### Table Processing

Tables require special handling to preserve their structure:

```python
def table_process(self, doc):
    table_infos = get_table_infos(doc.page_content)
    title_lst = doc.metadata['title_lst']
    new_docs = []
    if table_infos is not None:
        tmp_content = '\n'.join(title_lst) + '\n' + doc.page_content
        if num_tokens_embed(tmp_content) <= self.chunk_size:
            doc.page_content = tmp_content
            return [doc]
            
        # Split table into multiple chunks if needed
        # Process content before table
        # Process table content
        # Process content after table
        # ...
```

Sources: [qanything_kernel/core/retriever/general_document.py:124-176](qanything_kernel/core/retriever/general_document.py:124-176)

## Integration with Document Storage

After processing, documents are prepared for insertion into the storage system:

```mermaid
flowchart TD
    A["Processed Documents"] --> B["ParentRetriever.insert_documents"]
    B --> C["SelfParentRetriever.aadd_documents"]
    C --> D["Split into Parent/Child Chunks"]
    D --> E["Add Document IDs"]
    E --> F["Add Headers to Content"]
    F --> G1["Insert into Milvus Vector DB"]
    F --> G2["Insert into Elasticsearch"]
    F --> G3["Store in Document Store"]
```

The documents are split into parent and child chunks:
- Parent chunks are larger units for retrieval
- Child chunks are smaller units for embedding

```python
async def insert_documents(self, docs, parent_chunk_size, single_parent=False):
    if parent_chunk_size != self.parent_chunk_size:
        self.parent_chunk_size = parent_chunk_size
        # Reconfigure splitters with new chunk size
        parent_splitter = RecursiveCharacterTextSplitter(
            separators=SEPARATORS,
            chunk_size=parent_chunk_size,
            chunk_overlap=0,
            length_function=num_tokens_embed)
        
        child_chunk_size = min(DEFAULT_CHILD_CHUNK_SIZE, int(parent_chunk_size / 2))
        child_splitter = RecursiveCharacterTextSplitter(
            separators=SEPARATORS,
            chunk_size=child_chunk_size,
            chunk_overlap=int(child_chunk_size / 4),
            length_function=num_tokens_embed)
        
        # Create new retriever with updated splitters
        # ...
    
    # Insert documents using aadd_documents
    ids = None if not single_parent else [doc.metadata['doc_id'] for doc in docs]
    return await self.retriever.aadd_documents(docs, parent_chunk_size=parent_chunk_size,
                                              es_store=self.es_store, ids=ids, single_parent=single_parent)
```

Sources: [qanything_kernel/core/retriever/parent_retriever.py:186-211](qanything_kernel/core/retriever/parent_retriever.py:186-211)

## Conclusion

The Document Loading and Parsing component of QAnything processes a wide variety of document formats, extracting their content and converting them into a structured format suitable for further processing. Key features include:

1. Support for multiple document formats (PDF, Markdown, Office documents, etc.)
2. Specialized parsers for each document type
3. Preservation of document structure, including tables and images
4. Rich metadata injection
5. Intelligent document chunking and merging

This component forms the foundation of the QAnything system's ability to ingest and process diverse knowledge sources, preparing them for embedding generation and retrieval.

---

# Page: Document Chunking and Embedding

# Document Chunking and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [front_end/package.json](front_end/package.json)
- [front_end/writeVersion.js](front_end/writeVersion.js)
- [qanything_kernel/connector/embedding/embedding_for_online_client.py](qanything_kernel/connector/embedding/embedding_for_online_client.py)
- [qanything_kernel/core/retriever/general_document.py](qanything_kernel/core/retriever/general_document.py)
- [qanything_kernel/core/retriever/parent_retriever.py](qanything_kernel/core/retriever/parent_retriever.py)
- [qanything_kernel/core/retriever/vectorstore.py](qanything_kernel/core/retriever/vectorstore.py)
- [qanything_kernel/core/tools/web_search_tool.py](qanything_kernel/core/tools/web_search_tool.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_async_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_async_backend.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_async_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_async_backend.py)
- [qanything_kernel/utils/loader/json_loader.py](qanything_kernel/utils/loader/json_loader.py)
- [qanything_kernel/utils/loader/markdown_parser.py](qanything_kernel/utils/loader/markdown_parser.py)
- [test/test.json](test/test.json)
- [test/test_result.txt](test/test_result.txt)

</details>



This page explains how QAnything processes documents by splitting them into manageable chunks and converting them into vector embeddings. These processes are critical components of the RAG (Retrieval Augmented Generation) pipeline, enabling efficient document storage and semantic retrieval.

## Overview

When documents are uploaded to QAnything, they undergo a two-step process:

1. **Document Chunking**: Documents are split into smaller, semantically meaningful pieces (chunks)
2. **Embedding Generation**: These chunks are converted into numerical vector representations

This process enables QAnything to:
- Store and retrieve text based on semantic meaning rather than just keywords
- Process documents of arbitrary length
- Efficiently retrieve only the most relevant portions of documents when answering queries

```mermaid
flowchart TD
    subgraph "Document Chunking & Embedding Process"
        A["Document Upload"] --> B["Document Parsing"]
        B --> C["Parent Chunking"]
        C --> D["Child Chunking"]
        D --> E["Embedding Generation"]
        E --> F["Vector Storage"]
    end
```

Sources: [qanything_kernel/core/retriever/general_document.py:367-454](), [qanything_kernel/core/retriever/parent_retriever.py:69-156]()

## Document Chunking Architecture

QAnything implements a hierarchical two-tier chunking strategy with parent and child documents to balance retrieval performance with context preservation.

### Parent and Child Chunks

```mermaid
flowchart TD
    subgraph "Hierarchical Chunking Architecture"
        Document["Original Document"] --> |"split_documents"| ParentChunks["Parent Chunks<br>(Larger Context)"]
        ParentChunks --> |"child_splitter"| ChildChunks["Child Chunks<br>(For Vector Search)"]
        
        subgraph "Storage"
            ChildChunks --> |"store vectors"| Milvus["Milvus Vector DB"]
            ParentChunks --> |"store full text"| DocStore["Document Store<br>(MySQL)"]
        end
        
        subgraph "Retrieval Flow"
            Query["User Query"] --> |"vector similarity"| RetChild["Retrieved Child Chunks"]
            RetChild --> |"lookup parent ID"| RetParent["Retrieved Parent Chunks<br>(Used for LLM)"]
        end
    end
```

- **Parent Chunks**: Larger document sections that preserve more context
  - Stored in MySQL document store
  - Used to provide complete context to the LLM
  - Typically 4,000-8,000 tokens in size

- **Child Chunks**: Smaller segments derived from parent chunks
  - Stored in Milvus vector database
  - Used for vector similarity search
  - Typically 1,000-2,000 tokens in size

When a query is performed, the system:
1. Retrieves the most relevant child chunks via vector similarity
2. Looks up the corresponding parent chunks
3. Sends the parent chunks to the LLM for answer generation

Sources: [qanything_kernel/core/retriever/parent_retriever.py:157-212](), [qanything_kernel/core/retriever/general_document.py:65-95]()

### Chunk Size Configuration

QAnything uses configurable chunk sizes defined in model_config:

```
DEFAULT_PARENT_CHUNK_SIZE: Typically 4,000-8,000 tokens
DEFAULT_CHILD_CHUNK_SIZE: Typically 1,000-2,000 tokens
```

The system implements a recursive character-based text splitter that respects semantic boundaries:

```python
self.markdown_text_splitter = RecursiveCharacterTextSplitter(
    separators=SEPARATORS, 
    chunk_size=chunk_size,
    chunk_overlap=0, 
    length_function=num_tokens_embed
)
```

The `SEPARATORS` variable defines a hierarchy of preferred split points (e.g., `\n\n`, `\n`, `.`, etc.) to maintain semantic coherence when chunking.

Sources: [qanything_kernel/core/retriever/parent_retriever.py:164-176](), [qanything_kernel/core/retriever/general_document.py:68-69]()

## Document Processing by Type

QAnything supports multiple document formats, each with specialized processing:

### Supported Document Types

| Document Type | Handler | Special Processing |
|---------------|---------|-------------------|
| Markdown (.md) | `convert_markdown_to_langchaindoc()` | Preserves headings, structure |
| PDF (.pdf) | `get_pdf_result_sync()` | Uses PDF Parser service |
| Images (.jpg, .png) | `image_ocr_txt()` | OCR to extract text |
| Word (.docx) | `UnstructuredWordDocumentLoader` | Extracts formatted text |
| Excel (.xlsx) | `excel_to_markdown()` | Converts tables to markdown |
| PowerPoint (.pptx) | `UnstructuredPowerPointLoader` | Extracts slides as text |
| Text (.txt) | `load_text()` | Handles different encodings |
| Email (.eml) | `UnstructuredEmailLoader` | Parses email structure |
| JSON (.json) | `JSONLoader` | Flattens nested structures |
| CSV (.csv) | `CSVLoader` | Handles tabular data |
| URL | `url_to_documents()` | Fetches and processes web content |

The system detects file types and routes them to appropriate processors:

```mermaid
flowchart TD
    Upload["Document Upload"] --> FileType{"File Type?"}
    
    FileType -->|".md"| Markdown["Markdown Parser<br>convert_markdown_to_langchaindoc()"]
    FileType -->|".pdf"| PDF["PDF Parser Service<br>get_pdf_result_sync()"]
    FileType -->|".jpg/.png"| Image["OCR Service<br>image_ocr_txt()"] 
    FileType -->|".docx"| Word["Word Processor<br>UnstructuredWordDocumentLoader"]
    FileType -->|".xlsx"| Excel["Excel Processor<br>excel_to_markdown()"]
    FileType -->|".txt"| Text["Text Loader<br>load_text()"]
    FileType -->|"URL"| URL["URL Processor<br>url_to_documents()"]
    FileType -->|"Other"| Other["Other File Handlers"]
    
    Markdown --> Chunks["Document Chunks"]
    PDF --> Chunks
    Image --> Chunks
    Word --> Chunks
    Excel --> Chunks
    Text --> Chunks
    URL --> Chunks
    Other --> Chunks
    
    Chunks --> Embed["Embedding Generation"]
```

Sources: [qanything_kernel/core/retriever/general_document.py:367-452]()

### Special Processing Features

#### Table Handling

QAnything includes special processing for tables:

- Tables are detected using pattern recognition
- Large tables are split into separate chunks while preserving header information
- Each chunk receives complete header context for semantic meaning

```python
def table_process(self, doc):
    table_infos = get_table_infos(doc.page_content)
    # Table processing logic...
```

Sources: [qanything_kernel/core/retriever/general_document.py:124-175]()

#### Markdown Structure Preservation

When processing markdown documents, the system:

1. Parses the document into a structured tree
2. Preserves heading hierarchy
3. Maintains title lists for context
4. Handles special elements like images and tables

```python
def markdown_process(self, docs: List[Document]):
    new_docs = []
    for doc in docs:
        title_lst = doc.metadata['title_lst']
        # Process markdown...
```

Sources: [qanything_kernel/utils/loader/markdown_parser.py:182-212](), [qanything_kernel/core/retriever/general_document.py:190-214]()

## Embedding Generation Process

After documents are chunked, they need to be converted to vector embeddings for semantic storage and retrieval.

### Embedding Architecture

```mermaid
flowchart TD
    ChunkText["Document Chunks"] --> EmbeddingClient["YouDaoEmbeddings<br>Client"]
    
    EmbeddingClient -->|"HTTP Request"| EmbeddingServer["Embedding Server<br>EmbeddingAsyncBackend"]
    
    subgraph "Embedding Server Internals"
        EmbeddingQueue["Async Queue"] --> Batching["Batch Processing"]
        Batching --> Tokenizer["Tokenizer"]
        Tokenizer --> ONNXModel["ONNX Model<br>Optimized Inference"]
        ONNXModel --> VectorNormalization["Vector Normalization"]
    end
    
    EmbeddingServer --> VectorResponse["Embedding Vectors"]
    VectorResponse --> VectorDB["Milvus Vector Database"]
```

The embedding process involves:

1. **Client-Server Architecture**:
   - `YouDaoEmbeddings` client sends text to the embedding server
   - `EmbeddingAsyncBackend` processes embedding requests asynchronously

2. **Efficient Processing**:
   - Batched processing for throughput optimization
   - ONNX runtime for accelerated inference
   - Asynchronous queue system to handle concurrent requests

3. **Vector Normalization**:
   - Embeddings are L2-normalized for consistent similarity calculations

Sources: [qanything_kernel/connector/embedding/embedding_for_online_client.py:19-44](), [qanything_kernel/dependent_server/embedding_server/embedding_async_backend.py:12-91]()

### Embedding Configuration

The embedding service has several configurable parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `LOCAL_EMBED_MAX_LENGTH` | Maximum token length for embedding | 512 |
| `LOCAL_EMBED_BATCH` | Batch size for CPU processing | 32 |
| `LOCAL_EMBED_PATH` | Path to embedding model | Model directory path |

For performance optimization, the system supports both CPU and GPU execution:

```python
if use_cpu:
    providers = ['CPUExecutionProvider']
    self.executor = ThreadPoolExecutor(max_workers=num_threads)
    self.batch_size = LOCAL_EMBED_BATCH  # CPU batch size
else:
    providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
    self.executor = ThreadPoolExecutor(max_workers=num_threads)
    self.batch_size = 16  # GPU batch size fixed at 16
```

Sources: [qanything_kernel/dependent_server/embedding_server/embedding_async_backend.py:19-26]()

## Integration in the Document Processing Pipeline

The document chunking and embedding processes are integrated into QAnything's overall document processing pipeline:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant InsertServer as "Insert Files Server"
    participant LocalFileInsert as "LocalFileForInsert"
    participant ParentRetriever as "ParentRetriever"
    participant EmbedServer as "Embedding Server"
    participant Milvus as "Milvus Vector DB"
    participant MySQL as "MySQL DB"
    participant ElasticSearch as "ElasticSearch"
    
    Client->>MySQL: Upload File
    
    InsertServer->>MySQL: Poll for new files
    InsertServer->>LocalFileInsert: Process file
    
    LocalFileInsert->>LocalFileInsert: split_file_to_docs()
    Note over LocalFileInsert: Process by file type
    LocalFileInsert->>LocalFileInsert: inject_metadata()
    
    InsertServer->>ParentRetriever: insert_documents()
    
    ParentRetriever->>ParentRetriever: Create parent chunks
    ParentRetriever->>ParentRetriever: Create child chunks
    
    ParentRetriever->>EmbedServer: Embed child chunks
    EmbedServer->>ParentRetriever: Return embeddings
    
    ParentRetriever->>Milvus: Store child chunk vectors
    ParentRetriever->>ElasticSearch: Index child chunks for text search
    ParentRetriever->>MySQL: Store parent chunks
    
    InsertServer->>MySQL: Update file status
```

### Key Integration Points

1. **Document Upload**:
   - Files are uploaded through the API
   - File metadata is stored in MySQL with "gray" status

2. **File Processing**:
   - Insert Files Server polls for new files
   - `LocalFileForInsert` processes files based on type
   - Documents are split into chunks with metadata

3. **Parent-Child Creation**:
   - `ParentRetriever` creates the parent-child relationship
   - Parent chunks maintain context
   - Child chunks are smaller for vector search

4. **Storage**:
   - Child chunks with embeddings are stored in Milvus
   - Full parent chunks are stored in MySQL
   - Optional text indexing in ElasticSearch

5. **Status Update**:
   - File status is updated to "done" when processing completes

Sources: [qanything_kernel/core/retriever/parent_retriever.py:186-211](), [qanything_kernel/core/retriever/general_document.py:65-95]()

## Performance Considerations

The chunking and embedding processes can be resource-intensive. QAnything implements several optimizations:

1. **Batch Processing**:
   - Documents are processed in batches
   - Embeddings are generated in configurable batch sizes

2. **Async Processing**:
   - Non-blocking asynchronous operations
   - Queue management for embedding requests

3. **Hardware Acceleration**:
   - ONNX runtime optimization
   - Optional GPU support for embedding generation

4. **Chunking Strategy**:
   - Short chunks are merged to reduce total chunk count
   - Special handling for tables and other structured content

5. **Flush Control**:
   - Periodic vector database flushing based on thresholds
   - Time-based and count-based flush triggers

Sources: [qanything_kernel/core/retriever/vectorstore.py:14-33](), [qanything_kernel/dependent_server/embedding_server/embedding_async_backend.py:66-90]()

## Conclusion

Document chunking and embedding are foundational processes in QAnything's RAG pipeline. The hierarchical parent-child architecture balances context preservation with retrieval efficiency, while specialized document processing ensures optimal handling of diverse file formats. The asynchronous embedding system with ONNX optimization provides both performance and scalability.

These processes create the semantic search foundation that enables QAnything to retrieve relevant document sections and generate accurate answers to user queries.

---

# Page: Storage Systems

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

# Page: Vector Storage with Milvus

# Vector Storage with Milvus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/__init__.py](qanything_kernel/__init__.py)
- [qanything_kernel/connector/database/milvus/__init__.py](qanything_kernel/connector/database/milvus/__init__.py)
- [qanything_kernel/connector/database/milvus/milvus_client.py](qanything_kernel/connector/database/milvus/milvus_client.py)

</details>



## Purpose and Scope

This document details how Milvus is used as the primary vector database in QAnything for storing and retrieving document embeddings. The vector storage component is a critical part of the retrieval pipeline, enabling semantic search capabilities by storing high-dimensional vectors that represent document chunks.

For information about alternative vector storage using FAISS, see [Alternative Vector Storage with FAISS](#5.2).

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:1-300]()

## MilvusClient Overview

The `MilvusClient` class serves as the interface between QAnything and the Milvus vector database. It manages connections, handles vector operations, and provides methods for searching, querying, and managing the vector store.

```mermaid
classDiagram
    class MilvusClient {
        +user_id: str
        +kb_ids: List[str]
        +host: str
        +port: int
        +threshold: float
        +sess: Collection
        +partitions: List[Partition]
        +top_k: int
        +search_params: dict
        +create_params: dict
        +init()
        +search_emb_async()
        +query_expr_async()
        +delete_collection()
        +delete_partition()
        +delete_files()
    }
    class MilvusFailed {
        +Exception
    }
    MilvusClient ..> MilvusFailed : raises
```

Title: MilvusClient Class Structure

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:20-42](), [qanything_kernel/connector/database/milvus/milvus_client.py:122-133]()

## Collection Schema and Structure

The MilvusClient uses a defined schema to store document chunks with their embeddings and metadata. Each document chunk is represented as a record with the following fields:

| Field Name | Data Type | Description |
|------------|-----------|-------------|
| chunk_id | VARCHAR(64) | Primary key identifier for the chunk |
| file_id | VARCHAR(64) | Identifier for the source file |
| file_name | VARCHAR(640) | Name of the source file |
| file_path | VARCHAR(640) | Path to the source file |
| timestamp | VARCHAR(64) | When the chunk was created/modified |
| content | VARCHAR(4000) | The text content of the chunk |
| embedding | FLOAT_VECTOR(768) | 768-dimensional vector representation |
| source_info | VARCHAR(2000) | Additional metadata about source (e.g., page information) |

The system organizes data into:
- **Collections**: Each user has their own collection (named after `user_id`)
- **Partitions**: Each knowledge base has its own partition (named after `kb_id`)

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:62-74]()

## Integration in the Retrieval Pipeline

The MilvusClient plays a central role in the document retrieval process of QAnything, working with other components to provide semantic search capabilities.

```mermaid
graph TD
    subgraph "QAnything System"
        Query["User Query"]
        Embedding["Embedding Generation"]
        MilvusClient["MilvusClient"]
        ResultProcessing["Result Processing"]
        RAG["RAG with LLM"]
        
        Query --> Embedding
        Embedding --> |"Vector\nRepresentation"| MilvusClient
        MilvusClient --> |"Similar Documents"| ResultProcessing
        ResultProcessing --> |"Enhanced Context"| RAG
        RAG --> |"Final Answer"| Response["Response to User"]
    end
    
    subgraph "Milvus Vector Database"
        Collection["Collection (user_id)"]
        Partition1["Partition (kb_id_1)"]
        Partition2["Partition (kb_id_2)"]
        PartitionN["Partition (kb_id_n)"]
        
        Collection --> Partition1
        Collection --> Partition2
        Collection --> PartitionN
    end
    
    MilvusClient --> Collection
```

Title: MilvusClient in the Retrieval Pipeline

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:25-42](), [qanything_kernel/connector/database/milvus/milvus_client.py:122-133]()

## Vector Search Process

The vector search process involves several steps, from initializing the connection to processing and enhancing the search results.

```mermaid
sequenceDiagram
    participant LocalDocQA as "LocalDocQA"
    participant VectorClient as "MilvusClient"
    participant Milvus as "Milvus Database"
    participant ResultProcessor as "Result Processor"
    
    LocalDocQA ->> VectorClient: search_emb_async(embeddings)
    VectorClient ->> VectorClient: __search_emb_sync(embeddings)
    VectorClient ->> Milvus: sess.search(data=embs, partition_names=kb_ids)
    Milvus -->> VectorClient: Return raw search results
    VectorClient ->> VectorClient: parse_batch_result(results)
    
    loop For each result batch
        VectorClient ->> VectorClient: Process result batch
        VectorClient ->> VectorClient: Create Document objects
        
        alt File needs expansion
            VectorClient ->> VectorClient: expand_cand_docs(docs)
            VectorClient ->> VectorClient: process_group(group)
            VectorClient ->> Milvus: Query for related chunks
            Milvus -->> VectorClient: Return related chunks
            VectorClient ->> VectorClient: Combine chunks
        end
    end
    
    VectorClient -->> LocalDocQA: Return processed documents
```

Title: Vector Search and Result Processing Flow

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:134-168](), [qanything_kernel/connector/database/milvus/milvus_client.py:77-114](), [qanything_kernel/connector/database/milvus/milvus_client.py:279-299]()

## Initialization and Connection Management

When a `MilvusClient` is instantiated, it:

1. Establishes a connection to the Milvus server using the configured host and port
2. Loads or creates a collection for the user
3. Creates partitions for each knowledge base if they don't exist
4. Sets up the search and index parameters

The client uses a caching mechanism to optimize collection loading, avoiding unnecessary calls to Milvus for frequently used collections.

```mermaid
graph TD
    Init["init()"]
    Connect["connections.connect(host, port)"]
    LoadCollection["__load_collection(user_id)"]
    CheckCache["Check milvus_cache for collection"]
    CreateCollection["Create collection if not exists"]
    CreatePartitions["Create partitions for each kb_id"]
    
    Init --> Connect
    Connect --> LoadCollection
    LoadCollection --> CheckCache
    
    CheckCache --> |"Not in cache"| CheckExists["Check if collection exists"]
    CheckExists --> |"No"| CreateCollection
    CheckExists --> |"Yes"| GetCollection["Get existing collection"]
    CreateCollection --> AddToCache["Add to cache"]
    GetCollection --> AddToCache
    
    LoadCollection --> CreatePartitions
```

Title: MilvusClient Initialization Process

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:122-133](), [qanything_kernel/connector/database/milvus/milvus_client.py:44-60]()

## Vector Search and Retrieval

### Search Parameters and Configuration

The MilvusClient is configured with default search parameters:
- Metric type: L2 (Euclidean distance)
- Search probe count: 128 for searching
- Index type: IVF_FLAT
- nlist: 1024 for indexing

These parameters balance search accuracy and performance based on the characteristics of document embeddings.

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:36-39]()

### Search Methods

Two primary methods handle vector searches:

1. `__search_emb_sync`: Synchronous method that directly calls Milvus's search function
2. `search_emb_async`: Asynchronous wrapper that uses a thread pool for parallel execution

The search operation includes:
- Searching across specified partitions
- Limiting results to the top K matches
- Retrieving document content and metadata
- Error handling with retry mechanism

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:134-168]()

## Result Processing and Document Expansion

After retrieving raw results from Milvus, the client performs sophisticated processing:

1. **Filtering**: Results are filtered based on a similarity threshold
2. **Document Creation**: Each result is converted to a Document object with metadata
3. **Special Handling**: Different file types (PDF, CSV, FAQ) receive specialized processing
4. **Document Expansion**: Text documents are expanded by retrieving adjacent chunks to provide more context

The expansion process is particularly important for providing better context to the LLM:

1. Documents are grouped by file_id
2. For each group, it finds the chunk_id and surrounding chunks
3. It merges adjacent chunks up to a maximum size (CHUNK_SIZE)
4. The merged chunks are scored based on the original vector similarity

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:77-114](), [qanything_kernel/connector/database/milvus/milvus_client.py:208-299]()

## File and Collection Management

The MilvusClient provides methods to manage the vector store:

- `delete_collection()`: Removes the entire collection for a user
- `delete_partition()`: Removes a specific knowledge base partition
- `delete_files()` and `delete_files_batch()`: Remove specific files from the vector store
- `get_files()`: Retrieve file information from the vector store

These methods are used for administrative operations like removing outdated documents or cleaning up a knowledge base.

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:180-206]()

## Error Handling and Resilience

The MilvusClient incorporates error handling mechanisms to ensure robustness:

1. A dedicated `MilvusFailed` exception class for Milvus-specific errors
2. Retry logic for search operations to handle temporary failures
3. Collection reloading when errors occur to recover from potential disconnections
4. Timeout settings to prevent hanging operations

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:20-22](), [qanything_kernel/connector/database/milvus/milvus_client.py:134-160]()

## Integration with Other QAnything Components

The MilvusClient is a critical part of QAnything's two-stage retrieval architecture:

1. In the first stage, it provides efficient vector similarity search to find semantically relevant documents
2. Its document expansion logic enhances the context provided to subsequent components
3. It works in tandem with other retrieval methods (like ElasticSearch for keyword search)
4. Results from MilvusClient can be further processed by reranking components

For more information about the overall retrieval architecture, see [Two-Stage Retrieval Architecture](#2.1).

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:77-114](), [qanything_kernel/connector/database/milvus/milvus_client.py:279-299]()

## Performance and Optimization Considerations

Several techniques are employed to optimize vector search performance:

1. **Caching**: Collections are cached to avoid repeated loading
2. **Asynchronous Operations**: Thread pools are used for parallel execution of searches and queries
3. **Batch Processing**: File operations are performed in batches to reduce overhead
4. **Partitioning**: Data is organized into partitions by knowledge base for more efficient searches
5. **Result Limiting**: Only the top K results are retrieved to minimize data transfer
6. **Selective Field Retrieval**: Only necessary fields are retrieved from search results

Sources: [qanything_kernel/connector/database/milvus/milvus_client.py:44-60](), [qanything_kernel/connector/database/milvus/milvus_client.py:162-168](), [qanything_kernel/connector/database/milvus/milvus_client.py:189-195](), [qanything_kernel/connector/database/milvus/milvus_client.py:285-299]()

---

# Page: Alternative Vector Storage with FAISS

# Alternative Vector Storage with FAISS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/connector/database/faiss/__init__.py](qanything_kernel/connector/database/faiss/__init__.py)
- [qanything_kernel/connector/database/faiss/faiss_client.py](qanything_kernel/connector/database/faiss/faiss_client.py)
- [qanything_kernel/utils/loader/image_loader.py](qanything_kernel/utils/loader/image_loader.py)
- [qanything_kernel/utils/loader/pdf_loader.py](qanything_kernel/utils/loader/pdf_loader.py)

</details>



## Purpose and Scope

This document details QAnything's alternative vector storage implementation using Facebook AI Similarity Search (FAISS). While the primary vector storage system in QAnything uses Milvus (see [Vector Storage with Milvus](#5.1)), FAISS provides a lightweight, file-based alternative that requires fewer resources and simpler setup. This page explains the FAISS implementation architecture, key operations, and when to choose FAISS over Milvus.

## FAISS Overview

FAISS is a library developed by Facebook Research that enables efficient similarity search and clustering of dense vectors. In QAnything, FAISS serves as an alternative vector storage backend that:

- Stores document embeddings on disk in a local directory structure
- Provides fast vector similarity search functionality
- Requires less infrastructure than Milvus (no separate container needed)
- Offers simpler setup with trade-offs in scalability

```mermaid
graph TD
    subgraph "QAnything System"
        LocalDocQA["LocalDocQA Core"]
        VectorStore["Vector Storage"]
    end
    
    subgraph "Vector Storage Options"
        Milvus["Milvus Client (Primary)"]
        FAISS["FAISS Client (Alternative)"]
    end
    
    LocalDocQA --> VectorStore
    VectorStore --> Milvus
    VectorStore --> FAISS
    
    FAISS --> FaissIndex["FAISS Index Files<br>(.../faiss_location/<kb_id>/faiss_index)"]
    Milvus --> MilvusDB["Milvus Database<br>(Separate Service)"]
    
    FAISS --> MySQLMetadata["MySQL<br>(Document Metadata)"]
```

**Diagram: Vector Storage Options in QAnything**

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:44-156]()

## Architecture and Integration

The FAISS implementation in QAnything is built around the `FaissClient` class which serves as the interface between the core QA system and FAISS vector indices. It integrates with other components as follows:

```mermaid
classDiagram
    class FaissClient {
        -mysql_client: KnowledgeBaseManager
        -embeddings
        -faiss_client: FAISS
        -kb_ids: List[str]
        +_load_kb_to_memory(kb_ids)
        +search(kb_ids, query, filter, top_k)
        +merge_docs(docs)
        +add_document(docs)
        +delete_documents(kb_id, file_ids)
    }
    
    class FAISS {
        +add_documents()
        +similarity_search_with_score()
        +delete()
        +save_local()
        +load_local()
        +merge_from()
    }
    
    class KnowledgeBaseManager {
        +add_document()
        +get_documents_by_file_ids()
    }
    
    class SelfInMemoryDocstore {
        +add(texts)
    }
    
    FaissClient --> FAISS : uses
    FaissClient --> KnowledgeBaseManager : uses for metadata
    FAISS --> SelfInMemoryDocstore : uses for document storage
```

**Diagram: FAISS Client Class Relationships**

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:44-47](), [qanything_kernel/connector/database/faiss/faiss_client.py:21-36]()

### Key Components

1. **FaissClient**: The main interface for vector operations, handling knowledge base loading, document search, addition, and deletion
2. **FAISS (from LangChain)**: The wrapper around the FAISS library that manages vector indices and document storage
3. **SelfInMemoryDocstore**: A modified version of LangChain's `InMemoryDocstore` that allows document updates
4. **KnowledgeBaseManager**: MySQL client that manages document metadata

### Storage Structure

FAISS indices are stored on disk with the following structure:

```
FAISS_LOCATION/
└── <kb_id>/
    └── faiss_index
```

Where:
- `FAISS_LOCATION` is configured in model_config.py
- `<kb_id>` is a unique identifier for each knowledge base
- `faiss_index` contains both the vector index and document content

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:55-71](), [qanything_kernel/connector/database/faiss/faiss_client.py:124-127]()

## Key Operations

### Knowledge Base Loading

The `_load_kb_to_memory` method loads one or more knowledge bases into memory:

```mermaid
sequenceDiagram
    participant Client as "QA System"
    participant FaissClient
    participant FAISS
    participant FileSystem as "File System"
    
    Client->>FaissClient: search() or add_document() with new kb_ids
    FaissClient->>FaissClient: _load_kb_to_memory(kb_ids)
    
    loop For each kb_id
        FaissClient->>FileSystem: Check if index exists
        
        alt Index exists
            FaissClient->>FileSystem: Load index
            FileSystem-->>FaissClient: Return index
            FaissClient->>FAISS: load_local()
        else Index doesn't exist
            FaissClient->>FAISS: Create new index
        end
        
        alt First KB
            FaissClient->>FaissClient: Set as faiss_client
        else Additional KBs
            FaissClient->>FAISS: merge_from(additional_kb)
        end
    end
```

**Diagram: Knowledge Base Loading Process**

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:51-72]()

### Vector Search

Searching for similar documents is handled by the `search` method:

1. Checks if the requested knowledge bases are already loaded
2. Loads knowledge bases if needed
3. Performs a similarity search with optional filters
4. Processes and merges the results
5. Returns documents with similarity scores

The search operation supports filters (e.g., by page) and configurable top-k retrieval.

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:74-89]()

### Document Merging

The `merge_docs` method combines adjacent document chunks from the same file for better context:

1. Sorts documents by file_id and chunk_id
2. Merges adjacent chunks if they're from the same file and the combined token count is ≤ 800
3. Returns the merged documents

This improves the quality of retrieved context by providing larger continuous segments.

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:91-110]()

### Document Addition

The `add_document` method adds new documents to a knowledge base:

```mermaid
sequenceDiagram
    participant Client as "Insert Files Server"
    participant FaissClient
    participant FAISS
    participant MySQL as "MySQL DB"
    participant FileSystem as "File System"
    
    Client->>FaissClient: add_document(docs)
    
    FaissClient->>FaissClient: Load KB if needed
    FaissClient->>FAISS: aadd_documents(docs)
    FAISS-->>FaissClient: Return document IDs
    
    loop For each document
        FaissClient->>MySQL: add_document(metadata)
    end
    
    FaissClient->>FAISS: save_local(index_path)
    FaissClient->>FileSystem: Set proper permissions
```

**Diagram: Document Addition Process**

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:112-128]()

### Document Deletion

The `delete_documents` method supports:
- Deleting specific documents by file_id
- Deleting an entire knowledge base

When deleting, the system:
1. Loads the targeted knowledge base
2. Retrieves document IDs from MySQL if deleting by file_id
3. Removes documents from the FAISS index
4. Saves the updated index

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:130-155]()

## Configuration

FAISS in QAnything uses the following configurable settings:

| Configuration      | Description                                   | Location                   |
|--------------------|-----------------------------------------------|----------------------------|
| VECTOR_SEARCH_TOP_K| Default number of results to return           | model_config.py            |
| FAISS_LOCATION     | Directory path to store FAISS indices         | model_config.py            |
| FAISS_CACHE_SIZE   | LRU cache size for loaded indices             | model_config.py            |

The `load_vector_store` function is cached with LRU caching to optimize performance when repeatedly accessing the same knowledge bases.

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:4-10](), [qanything_kernel/connector/database/faiss/faiss_client.py:38-41]()

## When to Use FAISS vs. Milvus

| Consideration       | FAISS                                    | Milvus                                   |
|---------------------|------------------------------------------|------------------------------------------|
| Deployment          | Simple, file-based storage               | Requires separate container deployment   |
| Scalability         | Limited to single machine                | Distributed architecture, more scalable  |
| Resources           | Lower resource requirements              | Higher resource requirements             |
| Setup Complexity    | Minimal setup needed                     | More complex setup with dependencies     |
| Performance         | Good for smaller knowledge bases         | Better for large-scale deployments       |
| Use Case            | Development, testing, small deployments  | Production, large-scale deployments      |

FAISS is particularly well-suited for:
- Local development and testing
- Deployments with limited infrastructure resources
- Small to medium-sized knowledge bases
- Environments where simplified setup is preferred over maximum scalability

Sources: [qanything_kernel/connector/database/faiss/faiss_client.py:44-156]()

---

# Page: Metadata Storage with MySQL

# Metadata Storage with MySQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document describes how QAnything uses MySQL to store and manage metadata for knowledge bases, files, documents, FAQs, and Q&A interactions. While vector embeddings are stored in vector databases like Milvus or FAISS (see [Vector Storage with Milvus](#5.1) and [Alternative Vector Storage with FAISS](#5.2)), MySQL serves as the central repository for all structured metadata in the system.

## Database Schema Overview

QAnything uses a MySQL database with multiple tables that store different types of metadata. The database schema is defined in the `KnowledgeBaseManager` class's initialization.

```mermaid
erDiagram
    User ||--o{ KnowledgeBase : "has"
    KnowledgeBase ||--o{ File : "contains"
    File ||--o{ Documents : "split_into"
    File ||--o{ FileImages : "contains"
    User ||--o{ Faqs : "creates"
    KnowledgeBase ||--o{ Faqs : "contains"
    User ||--o{ QaLogs : "generates"
    User ||--o{ QanythingBot : "configures"
    QanythingBot ||--o{ QaLogs : "uses"
    
    User {
        int id PK
        varchar user_id UK
        varchar user_name
        timestamp creation_time
    }
    KnowledgeBase {
        int id PK
        varchar kb_id UK
        varchar user_id FK
        varchar kb_name
        bool deleted
        timestamp latest_qa_time
        timestamp latest_insert_time
    }
    File {
        int id PK
        varchar file_id UK
        varchar user_id FK
        varchar kb_id FK
        varchar file_name
        varchar status
        varchar msg
        bool deleted
        int file_size
        int content_length
        int chunks_number
        varchar file_location
        varchar file_url
        int chunk_size
        varchar timestamp
    }
    Documents {
        int id PK
        varchar doc_id UK
        longtext json_data
    }
    Faqs {
        int id PK
        varchar faq_id UK
        varchar user_id FK
        varchar kb_id FK
        varchar question
        varchar answer
        varchar nos_keys
    }
    QaLogs {
        int id PK
        varchar qa_id UK
        varchar user_id FK
        varchar bot_id FK
        varchar kb_ids
        varchar query
        text result
        timestamp timestamp
    }
    FileImages {
        int id PK
        varchar image_id UK
        varchar file_id FK
        varchar user_id FK
        varchar kb_id FK
        varchar nos_key
        timestamp timestamp
    }
    QanythingBot {
        int id PK
        varchar bot_id UK
        varchar user_id FK
        varchar bot_name
        varchar description
        varchar kb_ids_str
        int deleted
        varchar llm_setting
    }
```

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:110-254]()

## Key Database Tables

| Table | Description |
|-------|-------------|
| `User` | Stores information about users of the system |
| `KnowledgeBase` | Stores metadata about knowledge bases created by users |
| `File` | Stores metadata about files uploaded to knowledge bases, including processing status |
| `Documents` | Stores text chunks extracted from files as JSON data |
| `Faqs` | Stores frequently asked questions and their answers |
| `QaLogs` | Records Q&A interactions for analytics and history |
| `FileImages` | Tracks images extracted from documents |
| `QanythingBot` | Stores configurations for bots that can answer questions |

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:110-254]()

## The KnowledgeBaseManager Class

The `KnowledgeBaseManager` class serves as the interface between the QAnything system and the MySQL database. It handles all database operations including connections, queries, and transaction management.

### Initialization and Connection Management

The `KnowledgeBaseManager` establishes a connection pool to MySQL using the configuration parameters defined in `model_config.py`:

```mermaid
flowchart TD
    subgraph "KnowledgeBaseManager Initialization"
        A["__init__"] --> B["check_database_()"]
        B --> C["Create connection pool"]
        C --> D["create_tables_()"]
    end
    
    subgraph "Database Operations"
        E["execute_query_()"] --> F["Get connection from pool"]
        F --> G["Execute SQL query"]
        G --> H["Return connection to pool"]
    end
```

The manager initializes with:
- MySQL connection parameters from configuration
- Connection pool for efficient database access
- Methods for creating necessary tables if they don't exist

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:15-108](), [qanything_kernel/configs/model_config.py:180-186]()

### Database Creation and Setup

During initialization, `KnowledgeBaseManager` checks if the database exists and creates it if necessary, then establishes the required tables and indexes:

```python
# MySQL configuration parameters from model_config.py
MYSQL_HOST_LOCAL = GATEWAY_IP
MYSQL_PORT_LOCAL = 3316
MYSQL_USER_LOCAL = 'root'
MYSQL_PASSWORD_LOCAL = '123456'
MYSQL_DATABASE_LOCAL = 'qanything'
```

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:37-61](), [qanything_kernel/configs/model_config.py:180-186]()

## Knowledge Base Operations

### Creating a Knowledge Base

When a user creates a knowledge base through the API, the system:
1. Validates the user ID and knowledge base ID
2. Checks if the knowledge base already exists
3. Creates a new entry in the `KnowledgeBase` table

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant KBManager as "KnowledgeBaseManager"
    participant MySQL
    
    Client->>Handler: POST /api/local_doc_qa/new_knowledge_base
    Handler->>KBManager: check_kb_exist()
    KBManager->>MySQL: Query existing KBs
    MySQL-->>KBManager: Results
    KBManager-->>Handler: KB doesn't exist
    
    Handler->>KBManager: new_milvus_base()
    KBManager->>MySQL: Insert KB record
    MySQL-->>KBManager: Success
    KBManager-->>Handler: KB created
    Handler-->>Client: Success response with kb_id
```

Sources: [qanything_kernel/qanything_server/handler.py:64-94](), [qanything_kernel/connector/database/mysql/mysql_client.py:387-393]()

### Listing Knowledge Bases

When a user requests their knowledge bases, the system queries the `KnowledgeBase` table for entries matching the user ID:

```sql
SELECT kb_id, kb_name FROM KnowledgeBase WHERE user_id = %s AND deleted = 0
```

Sources: [qanything_kernel/qanything_server/handler.py:368-383](), [qanything_kernel/connector/database/mysql/mysql_client.py:395-400]()

## File Operations

### File Upload and Status Tracking

The `File` table tracks the processing status of uploaded files using a state machine:

```mermaid
stateDiagram-v2
    [*] --> gray: "File uploaded"
    gray --> yellow: "Processing started"
    yellow --> green: "Processing completed"
    yellow --> red: "Processing failed"
    red --> gray: "Retry processing"
    green --> [*]: "File deleted"
    red --> [*]: "File deleted"
```

| Status | Description |
|--------|-------------|
| `gray` | Initial state after upload, queued for processing |
| `yellow` | File is currently being processed |
| `green` | File has been successfully processed |
| `red` | Processing failed |

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:467-468](), [qanything_kernel/qanything_server/handler.py:181-276]()

### File Upload Process

When a file is uploaded:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalFile
    participant KBManager as "KnowledgeBaseManager"
    participant FileSystem
    participant MySQL
    
    Client->>Handler: POST /api/local_doc_qa/upload_files
    Handler->>KBManager: check_kb_exist()
    KBManager->>MySQL: Validate KB exists
    MySQL-->>KBManager: KB validation result
    
    loop For each file
        Handler->>LocalFile: Create LocalFile object
        LocalFile->>FileSystem: Save file to disk
        LocalFile-->>Handler: Return file metadata
        
        Handler->>KBManager: add_file(file_id, user_id, kb_id, file_name, ...)
        KBManager->>MySQL: Insert file record with 'gray' status
        MySQL-->>KBManager: Success
    end
    
    Handler-->>Client: Upload success response
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276](), [qanything_kernel/core/local_file.py:9-41](), [qanything_kernel/connector/database/mysql/mysql_client.py:447-454]()

### Document Storage

The `Documents` table stores text chunks extracted from processed files. Each document is stored as a JSON object containing the text content and metadata:

```json
{
  "kwargs": {
    "page_content": "The actual text content of the document chunk",
    "metadata": {
      "file_id": "ID of the source file",
      "file_name": "Name of the source file",
      "kb_id": "Knowledge base ID",
      "user_id": "User ID",
      "doc_id": "Document chunk ID",
      "embed_version": "Version of embedding model"
    }
  }
}
```

Document IDs are typically structured as `{file_id}_{chunk_number}` to maintain the relationship between chunks and their source files.

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:567-578]()

## Integration with Other Components

MySQL is one part of QAnything's storage architecture, which includes:

```mermaid
flowchart TD
    subgraph "QAnything Core"
        LocalDocQA["LocalDocQA"]
        
        subgraph "Storage Interfaces"
            KBManager["KnowledgeBaseManager"]
            MilvusClient["VectorStoreMilvusClient"]
            ESClient["StoreElasticSearchClient"]
            FileHandler["LocalFile"]
        end
        
        LocalDocQA --> KBManager
        LocalDocQA --> MilvusClient
        LocalDocQA --> ESClient
        LocalDocQA --> FileHandler
    end
    
    subgraph "Storage Systems"
        MySQL[("MySQL\n(Metadata)")]
        Milvus[("Milvus\n(Vector Embeddings)")]
        ElasticSearch[("Elasticsearch\n(Text Search)")]
        FileSystem[("File System\n(Raw Files)")]
    end
    
    KBManager --> MySQL
    MilvusClient --> Milvus
    ESClient --> ElasticSearch
    FileHandler --> FileSystem
```

Sources: [qanything_kernel/core/local_doc_qa.py:35-75]()

### System Initialization

During system startup, the Sanic API server initializes the `LocalDocQA` class, which in turn initializes the `KnowledgeBaseManager`:

```mermaid
sequenceDiagram
    participant Sanic as "Sanic API Server"
    participant LocalDocQA
    participant KBManager as "KnowledgeBaseManager"
    participant MySQL
    
    Sanic->>LocalDocQA: init_cfg()
    LocalDocQA->>KBManager: new KnowledgeBaseManager()
    KBManager->>MySQL: Check database existence
    KBManager->>MySQL: Create tables if needed
    KBManager-->>LocalDocQA: Initialized
    LocalDocQA-->>Sanic: Ready
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:49-56](), [qanything_kernel/core/local_doc_qa.py:69-75]()

## Question Answering Process

When a user asks a question, the system:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalDocQA
    participant KBManager as "KnowledgeBaseManager"
    participant VectorStore
    participant MySQL
    
    Client->>Handler: POST /api/local_doc_qa/local_doc_chat
    Handler->>KBManager: check_kb_exist()
    KBManager->>MySQL: Validate KB exists
    
    Handler->>LocalDocQA: get_knowledge_based_answer()
    LocalDocQA->>VectorStore: get_retrieved_documents()
    VectorStore-->>LocalDocQA: Relevant document chunks
    
    LocalDocQA->>KBManager: get_document_by_doc_id()
    KBManager->>MySQL: Fetch document content
    MySQL-->>KBManager: Document content
    KBManager-->>LocalDocQA: Document data
    
    LocalDocQA->>LocalDocQA: Generate answer with LLM
    
    LocalDocQA->>KBManager: add_qalog()
    KBManager->>MySQL: Log Q&A interaction
    
    LocalDocQA-->>Handler: Return answer
    Handler-->>Client: Q&A response
```

Sources: [qanything_kernel/qanything_server/handler.py:644-786](), [qanything_kernel/core/local_doc_qa.py:418-574]()

## FAQ Management

FAQs are stored in both the `Faqs` table and as document chunks in the `Documents` table:

```mermaid
flowchart TD
    Client --> Handler["handler.py: upload_faqs()"]
    Handler --> LocalFile["LocalFile: Create FAQ file object"]
    Handler --> KBManager1["KBManager: add_faq()"]
    Handler --> KBManager2["KBManager: add_file()"]
    
    KBManager1 --> MySQL1["MySQL: Insert into Faqs table"]
    KBManager2 --> MySQL2["MySQL: Insert into File table"]
    
    subgraph "Later Processing"
        InsertServer["Insert Server"] --> KBManager3["KBManager: add_document()"]
        KBManager3 --> MySQL3["MySQL: Insert into Documents table"]
    end
```

This dual storage approach allows:
- Direct retrieval of FAQ pairs via the `Faqs` table
- Semantic search via vector embeddings in the Milvus database
- Full-text search via Elasticsearch

Sources: [qanything_kernel/qanything_server/handler.py:280-365](), [qanything_kernel/connector/database/mysql/mysql_client.py:580-586]()

## Database Query Optimization

The `KnowledgeBaseManager` implements several optimizations for database operations:

1. **Connection Pool**: Maintains a pool of database connections to reduce the overhead of connection establishment
2. **Batch Processing**: Handles large datasets in batches to prevent memory issues
3. **Indexes**: Creates indexes on frequently queried fields to improve performance
4. **Parameterized Queries**: Uses parameterized queries to prevent SQL injection and improve query caching

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:15-108](), [qanything_kernel/connector/database/mysql/mysql_client.py:255-279]()

## Conclusion

MySQL serves as the central metadata repository in the QAnything system, storing structured information about knowledge bases, files, document chunks, FAQs, and Q&A interactions. The `KnowledgeBaseManager` class provides a clean interface for interacting with the database, handling connection management, query execution, and data operations.

While vector embeddings are stored in Milvus or FAISS and raw file content is stored in the file system, MySQL provides the relational structure that ties all components together, enabling efficient knowledge management and retrieval.

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py](), [qanything_kernel/core/local_doc_qa.py](), [qanything_kernel/qanything_server/handler.py]()

---

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-linux.yaml](docker-compose-linux.yaml)
- [docker-compose-mac.yaml](docker-compose-mac.yaml)
- [docker-compose-win.yaml](docker-compose-win.yaml)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [run.sh](run.sh)

</details>



This guide provides detailed instructions for deploying QAnything in various environments. The QAnything system is primarily deployed using Docker Compose, which orchestrates multiple services to create a complete RAG (Retrieval-Augmented Generation) system. 

For information about the system architecture, see [System Architecture](#2). For details about core components, see [Core Components](#3).

## 1. Deployment Architecture

QAnything uses a containerized architecture with multiple services coordinated through Docker Compose. The deployment architecture consists of the following components:

```mermaid
graph TD
    subgraph "User Environment"
        run_sh["run.sh Script"]
        User["User"]
    end
    
    User -->|"Executes"| run_sh
    run_sh -->|"Configures"| DockerCompose["Docker Compose"]
    
    DockerCompose -->|"Starts"| Containers
    
    subgraph "Service Containers"
        QAnything["qanything_local Container"]
        Milvus["standalone Container<br>(Milvus Vector DB)"]
        MySQL["mysql Container<br>(MySQL Database)"]
        ElasticSearch["elasticsearch Container<br>(Elasticsearch)"]
        Etcd["etcd Container<br>(Configuration Store)"]
        MinIO["minio Container<br>(Object Storage)"]
    end
    
    subgraph "QAnything Container Services"
        QAnything -->|"Runs"| EntrypointSh["entrypoint.sh"]
        EntrypointSh -->|"Starts"| Services
        
        subgraph "Services"
            MainServer["Main Sanic API Server"]
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser Server"]
            OCRServer["OCR Server"]
            LLMServer["LLM Server"]
        end
    end
    
    QAnything --> Milvus
    QAnything --> MySQL
    QAnything --> ElasticSearch
    Milvus --> Etcd
    Milvus --> MinIO
```

Sources: [docker-compose-linux.yaml:1-134](), [docker-compose-mac.yaml:1-134](), [run.sh:139-157]()

## 2. System Requirements

Before deploying QAnything, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux, macOS, or Windows |
| Docker | Docker Engine 20.10.0+ |
| Docker Compose | Version 2.23.3+ recommended |
| Disk Space | 10GB+ for container images and volumes |
| Memory | 8GB+ RAM (16GB+ recommended) |
| CPU | 4+ cores recommended |
| GPU (Optional) | NVIDIA GPU with CUDA support for GPU acceleration |

Sources: [run.sh:37-47](), [docker-compose-linux.yaml:105-129]()

## 3. Deployment Options

QAnything provides deployment options for different operating systems through specialized Docker Compose configuration files.

### 3.1 Linux Deployment

The Linux deployment uses the `docker-compose-linux.yaml` configuration file and supports both CPU and GPU acceleration.

```mermaid
flowchart LR
    User["User"] -->|"Execute"| RunSh["run.sh -i <device_id>"]
    RunSh -->|"Check OS"| Linux{"Is Linux?"}
    Linux -->|"Yes"| DCLinux["docker-compose -f<br>docker-compose-linux.yaml up -d"]
    Linux -->|"No"| CheckMac{"Is macOS?"}
    CheckMac -->|"Yes"| DCMac["docker-compose -f<br>docker-compose-mac.yaml up -d"]
    CheckMac -->|"No"| Unsupported["Unsupported OS"]
    
    subgraph "Environment Variables"
        GPUID["GPUID (-1 for CPU, 0-n for GPU)"]
        USER_IP["USER_IP (Server IP or localhost)"]
    end
    
    RunSh -.->|"Set"| GPUID
    RunSh -.->|"Set"| USER_IP
```

Sources: [run.sh:56-90](), [docker-compose-linux.yaml:105-129]()

### 3.2 macOS Deployment

The macOS deployment uses the `docker-compose-mac.yaml` configuration file and runs in CPU-only mode.

Sources: [run.sh:149-156](), [docker-compose-mac.yaml:109-130]()

### 3.3 Windows Deployment

While a `docker-compose-win.yaml` file exists, native Windows deployment is not fully supported in the current version.

Sources: [run.sh:130-137](), [docker-compose-win.yaml:105-128]()

## 4. Deployment Procedure

Follow these steps to deploy QAnything:

### 4.1 Prerequisites

1. Install Docker and Docker Compose
2. Clone the QAnything repository:
   ```
   git clone https://github.com/netease-youdao/QAnything
   cd QAnything
   ```

### 4.2 Configure Deployment

The deployment is configured through environment variables that can be set in the `.env` file. The `run.sh` script helps manage these variables.

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| USER_IP | IP address where the service will be accessible | localhost |
| GPUID | GPU device ID (-1 for CPU, 0-n for specific GPU) | -1 |
| DOCKER_VOLUME_DIRECTORY | Base directory for Docker volumes | ./ |

Sources: [run.sh:3-35](), [run.sh:91-127]()

### 4.3 Execute Deployment

Run the `run.sh` script with appropriate options:

```bash
# For CPU deployment
./run.sh -i -1

# For GPU deployment (using GPU 0)
./run.sh -i 0
```

The script will:
1. Detect the operating system
2. Configure environment variables
3. Execute the appropriate Docker Compose command
4. Start all required containers

Sources: [run.sh:56-90](), [run.sh:139-157]()

## 5. Service Configuration

QAnything consists of multiple services that can be configured through environment variables and configuration files.

### 5.1 LLM Integration

QAnything supports integration with Large Language Models (LLMs) through API services like OpenAI. The configuration for LLM services is set through environment variables or configuration files.

```mermaid
flowchart TD
    QAnything["QAnything Container"] -->|"Import"| LLMInit["llm/__init__.py"]
    LLMInit -->|"Import"| OpenAILLM["OpenAILLM Class"]
    
    subgraph "Configuration Parameters"
        APIBase["api_base URL"]
        APIKey["api_key"]
        Model["model name"]
        MaxToken["max_token"]
        ContextLength["api_context_length"]
        TopP["top_p"]
        Temperature["temperature"]
    end
    
    OpenAILLM -->|"Initialize with"| Config["LLM Configuration"]
    Config -.->|"Includes"| APIBase
    Config -.->|"Includes"| APIKey
    Config -.->|"Includes"| Model
    Config -.->|"Includes"| MaxToken
    Config -.->|"Includes"| ContextLength
    Config -.->|"Includes"| TopP
    Config -.->|"Includes"| Temperature
    
    OpenAILLM -->|"Creates"| Client["OpenAI Client"]
    Client -->|"Communicates with"| OpenAIAPI["OpenAI API"]
```

Sources: [qanything_kernel/connector/llm/llm_for_openai_api.py:10-43](), [qanything_kernel/connector/llm/__init__.py:1-2]()

### 5.2 Database Configuration

The system uses multiple databases that are automatically configured by Docker Compose:

| Service | Purpose | Default Port |
|---------|---------|-------------|
| MySQL | Stores metadata, knowledge bases, and file information | 3316 |
| Milvus | Vector database for embeddings | 19540 |
| Elasticsearch | Text search engine | 9210 |
| MinIO | Object storage for file contents | Internal |

Sources: [docker-compose-linux.yaml:1-90](), [docker-compose-mac.yaml:1-90]()

## 6. Accessing QAnything

Once deployed, QAnything services are available at:

- Web UI: `http://<USER_IP>:8777/qanything/`
- API Service: `http://<USER_IP>:8777/api/`

Where `<USER_IP>` is the IP address configured during deployment.

Sources: [run.sh:98-105]()

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Possible Cause | Resolution |
|-------|----------------|------------|
| Docker Compose version error | Docker Compose < v2.23.3 | Upgrade Docker Compose to v2.23.3+ |
| Services fail to start | Resource constraints | Increase Docker resource limits |
| Container networking issues | Host network conflicts | Check for port conflicts on the host machine |
| OpenAI API failures | Invalid API key or URL | Check OpenAI configuration in environment variables |

Sources: [run.sh:39-47](), [run.sh:135-136]()

### 7.2 Checking Container Status

To check the status of all containers:

```bash
docker ps
```

To view container logs:

```bash
# For Linux
docker compose -f docker-compose-linux.yaml logs -f qanything_local

# For macOS
docker compose -f docker-compose-mac.yaml logs -f qanything_local
```

Sources: [run.sh:145-146](), [run.sh:155-156]()

## 8. Advanced Configuration

For advanced deployment scenarios, you can modify the Docker Compose files directly. Key areas for customization include:

- Container resource limits
- Storage volumes configuration
- Network settings
- Environment variables for individual services

Sources: [docker-compose-linux.yaml:1-134](), [docker-compose-mac.yaml:1-134]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-linux.yaml](docker-compose-linux.yaml)
- [docker-compose-mac.yaml](docker-compose-mac.yaml)
- [docker-compose-win.yaml](docker-compose-win.yaml)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [run.sh](run.sh)

</details>



This document provides detailed instructions for deploying QAnything using Docker and Docker Compose. QAnything is deployed as a collection of interconnected containers that work together to provide the entire system functionality, including the main application, vector database, relational database, and text search capabilities.

For information about configuration options after deployment, see [Configuration Options](#6.2).

## Prerequisites

Before you begin deploying QAnything with Docker, ensure you have the following prerequisites installed:

- Docker Engine (version 20.10.0 or newer)
- Docker Compose (version 2.23.3 or newer)
- At least 16GB of RAM
- 20GB of free disk space
- (Optional) NVIDIA GPU with CUDA support for improved performance

Sources: [run.sh:39-47](), [docker-compose-linux.yaml:106-110]()

## Deployment Architecture

QAnything uses a multi-container architecture managed by Docker Compose. The system consists of the following containers:

```mermaid
graph TD
    subgraph "QAnything Docker Deployment"
        qanything["QAnything Container<br>(Main Application)"]
        milvus["Milvus Container<br>(Vector DB)"]
        mysql["MySQL Container<br>(Metadata Storage)"]
        es["Elasticsearch Container<br>(Text Search)"]
        minio["MinIO Container<br>(Object Storage)"]
        etcd["Etcd Container<br>(Milvus Dependency)"]
    end
    
    qanything -->|"Vector search"| milvus
    qanything -->|"Metadata storage"| mysql
    qanything -->|"Text search"| es
    milvus -->|"Metadata service"| etcd
    milvus -->|"File storage"| minio
    
    User -->|"HTTP Requests<br>Port 8777"| qanything
```

**QAnything Container Services**:
Within the main QAnything container, multiple services run to handle different aspects of the application:

```mermaid
graph TD
    subgraph "QAnything Container"
        entrypoint["entrypoint.sh"]
        main_server["Main API Server<br>(Sanic)"]
        insertserver["Insert Files Server"]
        embedserver["Embedding Server"]
        rerankserver["Rerank Server"]
        pdfserver["PDF Parser Server"]
        ocrserver["OCR Server"]
    end
    
    entrypoint -->|"Starts"| main_server
    entrypoint -->|"Starts"| insertserver
    entrypoint -->|"Starts"| embedserver
    entrypoint -->|"Starts"| rerankserver
    entrypoint -->|"Starts"| pdfserver
    entrypoint -->|"Starts"| ocrserver
    
    main_server -->|"Document<br>processing"| insertserver
    insertserver -->|"Create<br>embeddings"| embedserver
    main_server -->|"Rerank<br>documents"| rerankserver
    insertserver -->|"Parse PDFs"| pdfserver
    insertserver -->|"OCR images"| ocrserver
```

Sources: [docker-compose-linux.yaml:1-134](), [docker-compose-mac.yaml:1-134](), [docker-compose-win.yaml:1-134]()

## Deployment Process

### Step 1: Clone the Repository

First, clone the QAnything repository:

```bash
git clone https://github.com/netease-youdao/QAnything.git
cd QAnything
```

### Step 2: Run the Deployment Script

QAnything provides a unified deployment script `run.sh` that handles platform detection and appropriate Docker Compose configuration:

```bash
# Basic deployment (CPU mode)
./run.sh

# Deploy with specific GPU (replace X with GPU ID)
./run.sh -i X
```

The deployment script performs the following actions:
1. Detects the host platform (Linux, macOS)
2. Prompts for deployment configuration
3. Sets up environment variables
4. Launches the appropriate Docker Compose configuration
5. Monitors the QAnything container logs

Sources: [run.sh:56-70](), [run.sh:74-90]()

### Platform-Specific Deployment

QAnything uses different Docker Compose files and container images based on the host platform:

| Platform | Docker Compose File | Container Image |
|----------|---------------------|-----------------|
| Linux    | docker-compose-linux.yaml | xixihahaliu01/qanything-linux:v1.5.1 |
| macOS    | docker-compose-mac.yaml | xixihahaliu01/qanything-mac:v1.5.1 |
| Windows  | docker-compose-win.yaml | xixihahaliu01/qanything-win:v1.5.1 |

**Note:** The current version does not support Windows directly. Windows users should use WSL2 (Windows Subsystem for Linux) to run QAnything.

Sources: [run.sh:129-157](), [docker-compose-linux.yaml:107](), [docker-compose-mac.yaml:111](), [docker-compose-win.yaml:107]()

## Configuration Options

### GPU Configuration

QAnything can use GPU acceleration for improved performance. To specify which GPU to use:

```bash
./run.sh -i GPU_ID
```

Where `GPU_ID` is the ID of the GPU to use (typically 0 for the first GPU). Using `-1` runs QAnything in CPU-only mode.

Sources: [run.sh:58-90]()

### IP Configuration

The deployment script will prompt you to provide an IP address for accessing QAnything:

- For local deployments: use `localhost`
- For remote servers: provide the server's IP address

This IP configuration is stored in the `.env` file and used to configure the service endpoints.

Sources: [run.sh:96-127]()

## Container Details and Data Volumes

QAnything uses persistent volumes to store data across container restarts:

| Container | Volume Path | Purpose |
|-----------|-------------|---------|
| Elasticsearch | ./volumes/es/data | Text search index data |
| Etcd | ./volumes/etcd | Milvus metadata |
| MinIO | ./volumes/minio | File storage |
| Milvus | ./volumes/milvus | Vector database files |
| MySQL | ./volumes/mysql | Relational database files |

The main QAnything container mounts the entire project directory to `/workspace/QAnything/` inside the container, making local changes immediately available.

Sources: [docker-compose-linux.yaml:14-20](), [docker-compose-linux.yaml:37-43](), [docker-compose-linux.yaml:59-61](), [docker-compose-linux.yaml:79-83](), [docker-compose-linux.yaml:102-106](), [docker-compose-linux.yaml:112-116]()

## Network and Port Configuration

QAnything exposes the following ports:

| Service | Port | Purpose |
|---------|------|---------|
| QAnything API/Web UI | 8777 | Main application interface |
| Elasticsearch | 9210 | Text search API (internal) |
| Milvus | 19540 | Vector database API (internal) |
| MySQL | 3316 | Relational database (internal) |

**Note:** In the Linux deployment, the QAnything container uses host networking mode (`network_mode: "host"`), while in macOS and Windows deployments, port 8777 is explicitly mapped.

Sources: [docker-compose-linux.yaml:114-115](), [docker-compose-mac.yaml:117-118](), [docker-compose-win.yaml:113-114]()

## LLM Integration

QAnything can be configured to use different LLM backends:

```mermaid
graph TD
    subgraph "QAnything System"
        qa["LocalDocQA Core"]
        llm_connector["LLM Connector"]
    end
    
    qa -->|"Prompt generation"| llm_connector
    llm_connector -->|"OpenAI API"| openai["OpenAI Models"]
    llm_connector -->|"Local LLM"| local["Local LLM Models"]
    
    config["Configuration<br>Settings"] -->|"Configure"| llm_connector
```

The LLM integration can be configured to use:
- OpenAI API (requires API key configuration)
- Local LLM models (included in the Docker image)

Sources: [qanything_kernel/connector/llm/llm_for_openai_api.py:1-200](), [qanything_kernel/connector/llm/__init__.py:1-2]()

## Troubleshooting

### Common Issues

1. **Docker Compose Version Issues**
   - Error: "services.qanything_local.deploy.resources.reservations value 'devices' does not match any of the regexes"
   - Solution: Upgrade Docker Compose to v2.23.3 or newer

2. **Insufficient Resources**
   - Symptoms: Containers crash or fail to start
   - Solution: Ensure your system meets the minimum requirements (16GB RAM, 20GB disk space)

3. **Port Conflicts**
   - Symptoms: Services fail to start because ports are already in use
   - Solution: Stop other services using the same ports (8777, 9210, 19540, 3316)

Sources: [run.sh:134-137](), [run.sh:151-153]()

### Viewing Logs

To view logs for the QAnything container:

```bash
# Linux
docker compose -f docker-compose-linux.yaml logs -f qanything_local

# macOS
docker compose -f docker-compose-mac.yaml logs -f qanything_local
```

Sources: [run.sh:146](), [run.sh:156]()

## Accessing the Application

After successful deployment, access the QAnything web interface at:

```
http://<IP_ADDRESS>:8777/qanything/
```

Where `<IP_ADDRESS>` is the IP you configured during deployment (either `localhost` or your server's IP address).

Sources: [run.sh:103](), [run.sh:121]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [run.sh](run.sh)

</details>



This page documents the available configuration options for the QAnything system. It covers environment variables, deployment settings, LLM configurations, database settings, and other essential parameters for customizing QAnything to your specific needs.

For information about Docker deployment commands and procedures, see [Docker Deployment](#6.1). For customizing API interactions, refer to [API Reference](#7).

## Configuration Overview

QAnything offers various configuration options through different mechanisms:

1. **Environment variables** - Set in `.env` file or command line
2. **Docker Compose YAML files** - Platform-specific deployment configurations
3. **Frontend settings** - User-configurable options via the web interface
4. **Command-line parameters** - When running the startup script

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        ENV[".env File"]
        DockerCompose["Docker Compose YAML"]
        RunScript["run.sh Script Parameters"]
        FrontendSettings["Frontend UI Settings"]
    end

    subgraph "Configuration Target Systems"
        LLM["LLM Integration"]
        Storage["Storage Systems"]
        Services["Microservices"]
        NetworkSettings["Network Settings"]
    end

    ENV --> LLM
    ENV --> Storage
    ENV --> NetworkSettings
    DockerCompose --> Services
    DockerCompose --> Storage
    DockerCompose --> NetworkSettings
    RunScript --> ENV
    RunScript --> NetworkSettings
    FrontendSettings --> LLM
    FrontendSettings --> Services
```

Sources: [run.sh](), [README.md](), [README_zh.md]()

## System Configuration

### Platform-Specific Configuration Files

QAnything uses different Docker Compose files for different platforms:

| Platform | Configuration File | Description |
|----------|-------------------|-------------|
| Linux    | docker-compose-linux.yaml | For Linux environments |
| macOS    | docker-compose-mac.yaml | For macOS, including Apple Silicon |
| Windows  | docker-compose-win.yaml | For Windows environments |

To specify the configuration file when starting QAnything:

```bash
# For Linux
docker compose -f docker-compose-linux.yaml up

# For macOS
docker compose -f docker-compose-mac.yaml up

# For Windows
docker compose -f docker-compose-win.yaml up
```

### Network Configuration

The `run.sh` script helps configure network settings by prompting for the server's IP address. This is especially important for remote deployments.

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh"
    participant EnvFile as ".env File"
    participant DockerCompose as "Docker Compose"
    
    User->>RunScript: Execute run.sh
    RunScript->>EnvFile: Check for USER_IP
    
    alt No USER_IP configured
        RunScript->>User: "Are you running on remote or local machine?"
        User->>RunScript: Provide answer
        
        alt Local machine
            RunScript->>EnvFile: Set USER_IP=localhost
        else Remote server
            RunScript->>User: "Please enter server IP address"
            User->>RunScript: Provide IP address
            RunScript->>EnvFile: Save USER_IP
        end
    else USER_IP exists
        RunScript->>User: "Use previous IP? (yes/no)"
        User->>RunScript: Provide answer
        
        alt Use previous IP
            RunScript->>DockerCompose: Use saved USER_IP
        else Set new IP
            RunScript->>User: "Are you running on remote or local machine?"
            User->>RunScript: Provide answer
            RunScript->>EnvFile: Update USER_IP
        end
    end
    
    RunScript->>DockerCompose: Start with configured network settings
```

Sources: [run.sh:85-127]()

### GPU Configuration

QAnything can run on either CPU or GPU. The default setting is CPU-only mode (device_id=-1). If you want to use a GPU, you can specify the GPU device ID:

```bash
./run.sh -i 0  # Use GPU with device ID 0
```

The script will update the `GPUID` environment variable in the `.env` file.

Sources: [run.sh:57-78](), [run.sh:90]()

## LLM Configuration

QAnything supports both remote (OpenAI API compatible) and local LLM services. In version 2.0, these settings can be configured through the frontend UI.

### OpenAI API Configuration

The following parameters can be configured for OpenAI API or compatible services:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `api_base` | Base URL for the API service | "https://api.openai-proxy.org/v1" |
| `api_key` | API key for authentication | Required |
| `model` | Model name to use | "gpt-3.5-turbo" |
| `max_token` | Maximum tokens in the response | 512 |
| `api_context_length` | Total context window size | 16000 |
| `top_p` | Top-p sampling parameter | 0.99 |
| `temperature` | Temperature for response randomness | 0.7 (implied) |

```mermaid
flowchart LR
    subgraph "Frontend Configuration"
        FrontendSettings["Settings UI"]
    end
    
    subgraph "LLM Connector"
        OpenAILLM["OpenAILLM Class"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        LocalLLM["Local LLM (e.g., Ollama)"]
    end
    
    FrontendSettings -->|"api_base, api_key, model, etc."| OpenAILLM
    OpenAILLM -->|"HTTP Request"| OpenAI
    OpenAILLM -->|"HTTP Request to Compatible API"| LocalLLM
```

Sources: [qanything_kernel/connector/llm/llm_for_openai_api.py:14-45](), [docs/API.md:499-504]()

### Local LLM Configuration with Ollama

For local deployments using Ollama, additional configuration may be required:

1. Ensure Ollama service is bound to `0.0.0.0:11434` instead of just `127.0.0.1:11434`
2. Modify the context window size in the Ollama model configuration:

```bash
# Example of increasing context window for Qwen model
ollama pull qwen2:72b-instruct
ollama show --modelfile qwen2:72b-instruct > Modelfile
# Add line: PARAMETER num_ctx 32000
ollama create -f Modelfile qwen2:72b_ctx32k
```

Sources: [FAQ_zh.md:6-26]()

## Storage Systems Configuration

QAnything uses several storage systems, each with its own configuration options.

```mermaid
flowchart TD
    subgraph "Docker Compose Configuration"
        DockerCompose["Docker Compose YAML Files"]
    end
    
    subgraph "Storage Systems"
        MilvusConfig["Milvus Vector DB
        (milvusdb/milvus:v2.4.8)"]
        
        MySQLConfig["MySQL Database
        (mysql:8.4)"]
        
        ESConfig["Elasticsearch
        (elasticsearch:8.13.2)"]
        
        MinIOConfig["MinIO Object Storage
        (minio:RELEASE.2023-03-20T20-16-18Z)"]
        
        ETCDConfig["ETCD
        (coreos/etcd:v3.5.5)"]
    end
    
    DockerCompose -->|"Port & Volume Mapping"| MilvusConfig
    DockerCompose -->|"Port & Volume Mapping"| MySQLConfig
    DockerCompose -->|"Port & Volume Mapping"| ESConfig
    DockerCompose -->|"Port & Volume Mapping"| MinIOConfig
    DockerCompose -->|"Port & Volume Mapping"| ETCDConfig
    
    MilvusConfig --> ETCDConfig
    MilvusConfig --> MinIOConfig
```

Sources: [README.md:391-448](), [README_zh.md:392-448]()

### Volumes Configuration

The storage systems use Docker volumes to persist data. The script automatically creates necessary volume directories:

```bash
if [ ! -d "volumes/es/data" ]; then
    mkdir -p volumes/es/data
    chmod 777 -R volumes/es/data
fi
```

This ensures proper permissions for the Elasticsearch data volume.

Sources: [run.sh:140-143]()

## Document Processing Configuration

### Chunk Size Configuration

The chunk size determines how documents are split during processing. This can be configured:

1. During file upload via API:
   ```json
   {
       "user_id": "zzp",
       "kb_id": "KB6dae785cdd5d47a997e890521acbe1c9",
       "mode": "soft",
       "chunk_size": 800
   }
   ```

2. Through the frontend settings UI (as of version 2.0)

The default chunk size is 800 tokens, which balances context preservation with retrieval granularity.

Sources: [docs/API.md:180-181](), [docs/API.md:313](), [README.md:235-236]()

### Frontend Configuration Options

Version 2.0 added extensive frontend configuration capabilities, including:

- API base URL and API key
- Text chunk size
- Output token quantity
- Context message quantity
- Model parameters (temperature, top_p)

```mermaid
flowchart TD
    subgraph "Frontend Settings"
        ModelSettings["LLM Model Settings"]
        ChunkSettings["Document Chunking Settings"]
        APISettings["API Connection Settings"]
        ContextSettings["Context Window Settings"]
    end
    
    subgraph "System Components"
        LLMService["LLM Service"]
        DocumentProcessor["Document Processor"]
        APIConnector["API Connector"]
        RetrievalSystem["Retrieval System"]
    end
    
    ModelSettings -->|"model, temperature, top_p, max_token"| LLMService
    ChunkSettings -->|"chunk_size"| DocumentProcessor
    APISettings -->|"api_base, api_key"| APIConnector
    ContextSettings -->|"api_context_length"| RetrievalSystem
    ContextSettings -->|"context message quantity"| LLMService
```

Sources: [README.md:233-236](), [README_zh.md:232-235]()

## Quick Start Mode Configuration

QAnything 2.0 introduced a "Quick Start" mode that can be enabled when creating a knowledge base:

```json
{
    "user_id": "zzp",
    "kb_name": "kb_test",
    "quick": true
}
```

This mode allows immediate uploading and questioning of files without the standard knowledge base creation process.

Sources: [docs/API.md:129](), [README.md:115-120](), [README_zh.md:115-116]()

## Advanced Configuration Options

### Retrieval Configuration

QAnything supports various retrieval modes and options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `rerank` | Enable/disable the second-stage reranking | `true` |
| `hybrid_search` | Enable hybrid search (BM25+embedding) | `false` |
| `only_need_search_results` | Return only search results without LLM processing | `false` |
| `networking` | Enable web search | `false` |

These can be configured when making QA requests:

```json
{
    "kb_ids": ["KB123456"],
    "question": "What is QAnything?",
    "rerank": true,
    "hybrid_search": true,
    "only_need_search_results": false,
    "networking": false
}
```

Sources: [docs/API.md:492-496](), [README.md:115-120]()

### Offline Deployment Configuration

For offline deployments, QAnything requires downloading and loading Docker images manually:

```bash
# Download Docker images on a networked machine
docker pull quay.io/coreos/etcd:v3.5.5
docker pull minio/minio:RELEASE.2023-03-20T20-16-18Z
docker pull milvusdb/milvus:v2.4.8
docker pull mysql:8.4
docker pull docker.elastic.co/elasticsearch/elasticsearch:8.13.2
docker pull xixihahaliu01/qanything-win:v1.5.1  # Version varies by platform

# Save images to file
docker save quay.io/coreos/etcd:v3.5.5 minio/minio:RELEASE.2023-03-20T20-16-18Z milvusdb/milvus:v2.4.8 mysql:8.4 docker.elastic.co/elasticsearch/elasticsearch:8.13.2 xixihahaliu01/qanything-win:v1.5.1 -o qanything_offline.tar

# Load images on offline machine
docker load -i qanything_offline.tar
```

Sources: [README.md:391-420](), [README_zh.md:394-447]()

## Troubleshooting Configuration Issues

When encountering configuration-related issues:

1. Check the logs in `QAnything/logs/debug_logs/`:
   - `debug.log` - User request processing log
   - `sanic_api.log` - Backend service log
   - `llm_embed_rerank_tritonserver.log` - LLM/embedding/reranking service logs
   - Other service-specific logs

2. For Docker Compose version incompatibility:
   ```
   "services.qanything_local.deploy.resources.reservations value 'devices' does not match any of the regexes"
   ```
   Upgrade Docker Compose to v2.23.3 or higher.

3. For Ollama connection issues, ensure it's running on `0.0.0.0:11434` instead of just `localhost:11434`.

Sources: [README.md:357-379](), [README_zh.md:360-381](), [FAQ_zh.md:6-26]()

## Configuration Files Reference

This table summarizes the key configuration files in the QAnything system:

| File | Purpose | Location |
|------|---------|----------|
| `.env` | Environment variables | Project root |
| `docker-compose-linux.yaml` | Linux deployment config | Project root |
| `docker-compose-mac.yaml` | macOS deployment config | Project root |
| `docker-compose-win.yaml` | Windows deployment config | Project root |
| `run.sh` | Startup script with config prompts | Project root |

Sources: [run.sh](), [README.md:337-340](), [README_zh.md:330-337]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive reference for the QAnything REST API endpoints, their parameters, and response formats. The QAnything API allows you to programmatically manage knowledge bases, upload documents, perform question-answering operations, and configure custom bots.

## API Overview

The QAnything API is a RESTful web service that uses HTTP requests to access and manipulate data. All API endpoints use the same base URL and follow a standard response format.

```mermaid
graph TD
    User["External Client"] -->|HTTP Request| API["QAnything API Endpoints"]
    
    subgraph "API Endpoints"
        KBManagement["Knowledge Base Management<br/>/api/local_doc_qa/..."]
        DocManagement["Document Management<br/>/api/local_doc_qa/..."]
        QAInterface["Question Answering<br/>/api/local_doc_qa/local_doc_chat"]
        BotManagement["Bot Management<br/>/api/local_doc_qa/..."]
        Utilities["Utilities<br/>/api/local_doc_qa/..."]
    end
    
    API --> KBManagement
    API --> DocManagement
    API --> QAInterface
    API --> BotManagement
    API --> Utilities
    
    KBManagement -->|Handled by| Handler["handler.py"]
    DocManagement -->|Handled by| Handler
    QAInterface -->|Handled by| Handler
    BotManagement -->|Handled by| Handler
    Utilities -->|Handled by| Handler
    
    Handler -->|Uses| LocalDocQA["LocalDocQA Core"]
    
    style API fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [qanything_kernel/qanything_server/sanic_api.py:72-100](), [qanything_kernel/qanything_server/handler.py:64-100]()

## Base URL and Response Format

**Base URL**: `http://{your_host}:8777/api/`

**Standard Response Format**:
```json
{
  "code": 200,           // Status code (200 for success, other for errors)
  "msg": "success",      // Status message
  "data": { ... }        // Response data (varies by endpoint)
}
```

## Common Parameters

Most API endpoints require the following parameters:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | Unique identifier for the user | String | Yes |
| `user_info` | Additional user information (typically a numeric ID) | String | No |
| `kb_id` | Knowledge base identifier | String | Required for most endpoints |

**Note**: To use the Web UI with the API, set `user_id` to "zzp" for compatibility.

## Knowledge Base Management API

### Create Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/new_knowledge_base`

Creates a new knowledge base for storing and retrieving documents.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_name` | Name for the new knowledge base | String | Yes |
| `kb_id` | Custom KB identifier (generated if not provided) | String | No |
| `quick` | Whether this is a quick-start KB | Boolean | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success create knowledge base KBd728811ed16b46f9a2946e28dd5c9939",
  "data": {
    "kb_id": "KB4c50de98d6b548af9aa0bc5e10b2e3a7",
    "kb_name": "kb_test",
    "timestamp": "202401251057"
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:64-94]()

### List Knowledge Bases

**Endpoint**: `POST /api/local_doc_qa/list_knowledge_base`

Retrieves a list of all knowledge bases owned by the user.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "kb_id": "KB4c50de98d6b548af9aa0bc5e10b2e3a7",
      "kb_name": "kb_test"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:368-383]()

### Delete Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/delete_knowledge_base`

Deletes one or more knowledge bases and all associated files.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_ids` | Array of knowledge base IDs to delete | Array | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "Knowledge Base ['KB4c50de98d6b548af9aa0bc5e10b2e3a7'] delete success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:456-499]()

### Rename Knowledge Base

**Endpoint**: `POST /api/local_doc_qa/rename_knowledge_base`

Renames an existing knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `new_kb_name` | New name for the knowledge base | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "Knowledge Base KB4c50de98d6b548af9aa0bc5e10b2e3a7 rename success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:502-519]()

## Document Management API

### Upload Files

**Endpoint**: `POST /api/local_doc_qa/upload_files`

Uploads one or more files to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `files` | Files to upload | Form-data files | Yes |
| `mode` | Upload mode ("soft" or "strong") | String | No |
| `chunk_size` | Size of text chunks for processing | Integer | No |
| `use_local_file` | Whether to use local files | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "example.pdf",
      "status": "gray",
      "bytes": 1024,
      "timestamp": "202401251057",
      "estimated_chars": 5000
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276]()

### Upload Web Links

**Endpoint**: `POST /api/local_doc_qa/upload_weblink`

Uploads web pages by URL to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `url` | Single URL to upload | String | Conditional |
| `urls` | Array of URLs to upload | Array | Conditional |
| `title` | Title for the URL (when using `url`) | String | No |
| `titles` | Array of titles (when using `urls`) | Array | No |
| `mode` | Upload mode ("soft" or "strong") | String | No |
| `chunk_size` | Size of text chunks for processing | Integer | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "example.web",
      "file_url": "https://example.com",
      "status": "gray",
      "bytes": 0,
      "timestamp": "202401251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:98-178]()

### List Files

**Endpoint**: `POST /api/local_doc_qa/list_files`

Lists files in a knowledge base with pagination support.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `file_id` | Optional file ID to filter results | String | No |
| `page_id` | Page number (default: 1) | Integer | No |
| `page_limit` | Files per page (default: 10) | Integer | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total_page": 1,
    "total": 1,
    "status_count": {
      "gray": 0,
      "yellow": 0,
      "green": 1,
      "red": 0
    },
    "details": [
      {
        "file_id": "f1234567890abcdef",
        "file_name": "example.pdf",
        "status": "green",
        "bytes": 1024,
        "content_length": 5000,
        "timestamp": "202401251057",
        "file_location": "/path/to/file",
        "file_url": "",
        "chunks_number": 10,
        "msg": "success"
      }
    ],
    "page_id": 1,
    "page_limit": 10
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:387-453]()

### Delete Files

**Endpoint**: `POST /api/local_doc_qa/delete_files`

Deletes specified files from a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `file_ids` | Array of file IDs to delete | Array | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "documents ['f1234567890abcdef'] delete success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:523-570]()

## Question Answering API

### Ask Question

**Endpoint**: `POST /api/local_doc_qa/local_doc_chat`

Asks a question against one or more knowledge bases and returns an answer.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_ids` | Array of knowledge base IDs | Array | Conditional |
| `bot_id` | Bot ID (if using a bot) | String | Conditional |
| `question` | Question to ask | String | Yes |
| `streaming` | Whether to return streaming response | Boolean | No |
| `history` | Previous conversation history | Array | No |
| `custom_prompt` | Custom prompt template | String | No |
| `rerank` | Whether to use reranking | Boolean | No |
| `only_need_search_results` | Return only search results | Boolean | No |
| `need_web_search` | Include web search results | Boolean | No |
| `hybrid_search` | Use hybrid search (vector + keyword) | Boolean | No |
| `api_base` | LLM API base URL | String | No |
| `api_key` | LLM API key | String | No |
| `api_context_length` | LLM context length | Integer | No |
| `top_p` | LLM sampling parameter | Float | No |
| `temperature` | LLM temperature | Float | No |
| `top_k` | Number of retrieved documents | Integer | No |
| `model` | LLM model name | String | No |
| `max_token` | Maximum response tokens | Integer | No |
| `chunk_size` | Size of text chunks | Integer | No |

**Response Example (Non-streaming)**:
```json
{
  "code": 200,
  "data": {
    "response": "Based on the provided information, QAnything is a local knowledge base question-answering system...",
    "history": [["What is QAnything?", "Based on the provided information..."]],
    "source_documents": [
      {
        "file_id": "f1234567890abcdef",
        "file_name": "README.md",
        "content": "QAnything is a local knowledge base question-answering system...",
        "retrieval_query": "What is QAnything?",
        "score": "0.95",
        "doc_id": "d1234567890abcdef",
        "headers": {"title": "What is QAnything?"}
      }
    ]
  }
}
```

**Streaming Response Format**:
```
data: {"answer": "Based on "}
data: {"answer": "the provided "}
data: {"answer": "information, "}
...
data: [DONE]
```

Sources: [qanything_kernel/qanything_server/handler.py:644-932](), [qanything_kernel/core/local_doc_qa.py:418-759]()

## Bot Management API

### Create Bot

**Endpoint**: `POST /api/local_doc_qa/new_bot`

Creates a custom bot with specific knowledge bases and configurations.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_name` | Name for the bot | String | Yes |
| `description` | Bot description | String | No |
| `image` | Bot image (base64 or URL) | String | No |
| `prompt` | Custom prompt template | String | No |
| `welcome` | Welcome message | String | No |
| `kb_ids` | Knowledge bases for the bot | Array | Yes |
| `llm_setting` | LLM configuration (JSON) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "bot_id": "BOT_12345abcde",
    "bot_name": "QAnything Assistant",
    "description": "A bot that answers questions about QAnything",
    "image": "",
    "prompt": "You are an AI assistant...",
    "welcome": "Hello! How can I help you?",
    "kb_ids_str": "KB123456,KB789012",
    "llm_setting": "{\"model\":\"gpt-4o-mini\",\"temperature\":0.5}"
  }
}
```

Sources: [qanything_kernel/configs/model_config.py:227-234](), [qanything_kernel/qanything_server/handler.py:80-100]()

### Get Bot Info

**Endpoint**: `POST /api/local_doc_qa/get_bot_info`

Retrieves information about bots.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID (if omitted, returns all bots) | String | No |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "bot_id": "BOT_12345abcde",
      "bot_name": "QAnything Assistant",
      "description": "A bot that answers questions about QAnything",
      "image": "",
      "prompt": "You are an AI assistant...",
      "welcome": "Hello! How can I help you?",
      "kb_ids_str": "KB123456,KB789012",
      "llm_setting": "{\"model\":\"gpt-4o-mini\",\"temperature\":0.5}"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:98-99]()

### Update Bot

**Endpoint**: `POST /api/local_doc_qa/update_bot`

Updates an existing bot's configuration.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID to update | String | Yes |
| `bot_name` | New name for the bot | String | No |
| `description` | New description | String | No |
| `image` | New image | String | No |
| `prompt` | New prompt template | String | No |
| `welcome` | New welcome message | String | No |
| `kb_ids` | New knowledge base IDs | Array | No |
| `llm_setting` | New LLM settings | String | No |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "bot_id": "BOT_12345abcde",
    "bot_name": "Updated QAnything Assistant",
    "description": "An updated bot",
    "image": "",
    "prompt": "You are an updated AI assistant...",
    "welcome": "Hello! How can I help you today?",
    "kb_ids_str": "KB123456,KB789012,KB345678",
    "llm_setting": "{\"model\":\"gpt-4o\",\"temperature\":0.7}"
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:97-98]()

### Delete Bot

**Endpoint**: `POST /api/local_doc_qa/delete_bot`

Deletes a bot.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `bot_id` | Bot ID to delete | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success delete bot BOT_12345abcde"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:96-97]()

## FAQ Management API

### Upload FAQs

**Endpoint**: `POST /api/local_doc_qa/upload_faqs`

Uploads frequently asked questions and answers to a knowledge base.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `faqs` | Array of FAQ objects | Array | Conditional |
| `files` | Excel files with FAQs | Form-data files | Conditional |
| `chunk_size` | Size of text chunks | Integer | No |

**FAQ Object Format**:
```json
{
  "question": "What is QAnything?",
  "answer": "QAnything is a question-answering system..."
}
```

**Response Example**:
```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "f1234567890abcdef",
      "file_name": "FAQ_What_is_QAnything.faq",
      "status": "gray",
      "length": 100,
      "timestamp": "202401251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:279-365]()

## Utility Endpoints

### Get Rerank Results

**Endpoint**: `POST /api/local_doc_qa/get_rerank_results`

Reranks documents based on relevance to a query.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `query` | Query to rerank against | String | Yes |
| `doc_ids` | Document IDs to rerank | Array | Conditional |
| `doc_strs` | Document strings to rerank | Array | Conditional |

**Response Example**:
```json
{
  "code": 200,
  "data": [
    {
      "doc_id": "d1234567890abcdef",
      "content": "Document content...",
      "score": 0.95,
      "metadata": {
        "file_id": "f1234567890abcdef",
        "file_name": "example.pdf"
      }
    }
  ]
}
```

Sources: [qanything_kernel/core/local_doc_qa.py:229-273]()

### Update Chunks

**Endpoint**: `POST /api/local_doc_qa/update_chunks`

Updates the content of a document chunk.

**Request Parameters**:

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `user_id` | User identifier | String | Yes |
| `user_info` | User info (typically numeric) | String | No |
| `kb_id` | Knowledge base ID | String | Yes |
| `doc_id` | Document ID to update | String | Yes |
| `content` | New content for the document | String | Yes |

**Response Example**:
```json
{
  "code": 200,
  "msg": "success update chunk"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:99-100]()

## API Flow Diagrams

### Document Upload and Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalDocQA as "LocalDocQA"
    participant InsertServer as "Insert Files Server"
    participant EmbedServer as "Embedding Server"
    participant Storage as "DB Storage"

    Client->>Handler: POST /api/local_doc_qa/upload_files
    Handler->>LocalDocQA: Create LocalFile objects
    Handler->>Storage: Add file metadata to MySQL
    Handler-->>Client: Return success response (async)
    
    Note over Handler,InsertServer: Asynchronous background processing starts
    InsertServer->>Storage: Poll for new files with "gray" status
    InsertServer->>InsertServer: Set file status to "yellow"
    
    alt PDF File
        InsertServer->>PDFParser: Parse PDF
    else Image File
        InsertServer->>OCR: Process image with OCR
    else Text/Markdown
        InsertServer->>TextParser: Parse Text
    else Excel/Word
        InsertServer->>OfficeParser: Parse Office document
    else URL
        InsertServer->>URLFetcher: Fetch and parse URL
    end
    
    InsertServer->>EmbedServer: Generate embeddings for chunks
    EmbedServer->>Storage: Store vectors in Milvus
    EmbedServer->>Storage: Index text in ElasticSearch
    InsertServer->>Storage: Update file status to "green"
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276](), [qanything_kernel/core/local_file.py:8-41]()

### Question Answering Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handler.py"
    participant LocalDocQA as "local_doc_qa.py"
    participant Retriever as "ParentRetriever"
    participant Milvus as "Milvus Vector DB"
    participant ES as "ElasticSearch"
    participant Rerank as "Rerank Server"
    participant LLM as "LLM Service"
    
    Client->>Handler: POST /api/local_doc_qa/local_doc_chat
    Handler->>LocalDocQA: get_knowledge_based_answer()
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents()
    
    Retriever->>Milvus: Vector search
    Milvus-->>Retriever: Vector search results
    
    alt Hybrid Search Enabled
        Retriever->>ES: Keyword search
        ES-->>Retriever: Keyword search results
        Retriever->>Retriever: Merge results
    end
    
    Retriever-->>LocalDocQA: Retrieved documents
    
    alt Rerank Enabled
        LocalDocQA->>Rerank: arerank_documents()
        Rerank-->>LocalDocQA: Reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents()
    LocalDocQA->>LocalDocQA: generate_prompt()
    
    LocalDocQA->>LLM: Call LLM with prepared prompt
    
    alt Streaming Enabled
        loop For each token
            LLM-->>LocalDocQA: Return token
            LocalDocQA-->>Handler: Stream token
            Handler-->>Client: Stream token
        end
    else No Streaming
        LLM-->>LocalDocQA: Complete response
        LocalDocQA-->>Handler: Return response
        Handler-->>Client: Return complete response
    end
```

Sources: [qanything_kernel/qanything_server/handler.py:644-932](), [qanything_kernel/core/local_doc_qa.py:418-759]()

## Error Handling

The API uses standard HTTP status codes and returns detailed error messages in the response body:

| Code | Description |
|------|-------------|
| 200 | Success |
| 2001 | Invalid user ID or user information |
| 2002 | Resource limits exceeded (e.g., file too large) |
| 2003 | Resource not found (e.g., knowledge base not found) |
| 2004 | File not found |
| 2005 | Too many resources (e.g., too many knowledge bases) |
| 2006 | Invalid parameter combination |

Example error response:
```json
{
  "code": 2003,
  "msg": "fail, knowledge Base [KB1234567] not found"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:60-90]()

## Conclusion

This API reference provides a comprehensive guide to interacting with the QAnything system programmatically. For implementation examples, refer to the sample client scripts in the repository.

For more information about system architecture, see [System Architecture](#2) and for information about the core components, see [Core Components](#3).

---

# Page: Knowledge Base Management APIs

# Knowledge Base Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed information about the Knowledge Base Management APIs in QAnything system, which allow users to create, manage, and interact with knowledge bases. These APIs form the foundation for document storage and retrieval operations that enable the question-answering functionality.

For information about chat and question-answering functionality, please see [Chat and QA APIs](#7.3).

## Architecture Overview

Knowledge Base Management in QAnything is built around a structured set of APIs that handle the creation and management of knowledge bases, as well as the uploading and organization of documents within them.

```mermaid
flowchart TD
    Client["Client Application"] --> |HTTP Requests| API["Knowledge Base Management APIs"]
    
    subgraph "API Layer"
        API --> CreateKB["Create Knowledge Base\n(new_knowledge_base)"]
        API --> ListKB["List Knowledge Bases\n(list_kbs)"]
        API --> RenameKB["Rename Knowledge Base\n(rename_knowledge_base)"]
        API --> DeleteKB["Delete Knowledge Base\n(delete_knowledge_base)"]
        API --> UploadFiles["Upload Files\n(upload_files)"]
        API --> UploadWeblink["Upload Weblinks\n(upload_weblink)"]
        API --> UploadFAQs["Upload FAQs\n(upload_faqs)"]
        API --> ListDocs["List Documents\n(list_docs)"]
        API --> DeleteDocs["Delete Documents\n(delete_docs)"]
    end
    
    subgraph "Storage Layer"
        CreateKB --> KBManager["KnowledgeBaseManager"]
        ListKB --> KBManager
        RenameKB --> KBManager
        DeleteKB --> KBManager
        UploadFiles --> KBManager
        UploadWeblink --> KBManager
        UploadFAQs --> KBManager
        ListDocs --> KBManager
        DeleteDocs --> KBManager
        
        KBManager --> MySQL[(MySQL Database)]
        KBManager --> Milvus[(Milvus Vector DB)]
        KBManager --> ElasticSearch[(ElasticSearch)]
        
        UploadFiles --> LocalFile["LocalFile"]
        UploadWeblink --> LocalFile
        LocalFile --> FileSystem[(File System)]
    end

    style KBManager fill:#f96,stroke:#333,stroke-width:2px
```

Sources: 
- [qanything_kernel/qanything_server/handler.py:63-569]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:15-583]()
- [qanything_kernel/core/local_file.py:9-41]()

## Data Model

The Knowledge Base system uses several related data structures to organize information:

```mermaid
erDiagram
    User ||--o{ KnowledgeBase : "owns"
    KnowledgeBase ||--o{ File : "contains"
    KnowledgeBase ||--o{ Faqs : "contains"
    File ||--o{ Documents : "generates"

    User {
        int id
        string user_id
        string user_name
        timestamp creation_time
    }
    
    KnowledgeBase {
        int id
        string kb_id
        string user_id
        string kb_name
        bool deleted
        timestamp latest_qa_time
        timestamp latest_insert_time
    }
    
    File {
        int id
        string file_id
        string user_id
        string kb_id
        string file_name
        string status
        string msg
        bool deleted
        int file_size
        int content_length
        int chunks_number
        string file_location
        string file_url
        string timestamp
    }
    
    Faqs {
        int id
        string faq_id
        string user_id
        string kb_id
        string question
        string answer
        string nos_keys
    }
    
    Documents {
        int id
        string doc_id
        text json_data
    }
```

Sources:
- [qanything_kernel/connector/database/mysql/mysql_client.py:110-237]()

## API Endpoints

### Creating a Knowledge Base

The `new_knowledge_base` API endpoint allows users to create a new knowledge base.

**Endpoint:** `/api/local_doc_qa/new_knowledge_base`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_name`: String - Name for the knowledge base
- `kb_id`: String (optional) - Custom ID for the knowledge base
- `quick`: Boolean (optional) - Flag for creating a "quick" knowledge base

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message
- `data`: Object
  - `kb_id`: String - The ID of the created knowledge base
  - `kb_name`: String - The name of the knowledge base
  - `timestamp`: String - Creation timestamp

**Implementation Details:**
The endpoint checks for valid `user_id` and adds the knowledge base record to the database using the `KnowledgeBaseManager` class. It assigns a UUID-based ID to the knowledge base if one isn't provided.

Sources:
- [qanything_kernel/qanything_server/handler.py:63-94]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:583-624]()

### Listing Knowledge Bases

The `list_kbs` API endpoint allows users to list all their knowledge bases.

**Endpoint:** `/api/local_doc_qa/list_knowledge_base`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")

**Response:**
- `code`: Integer - Status code (200 for success)
- `data`: Array of Objects
  - `kb_id`: String - ID of the knowledge base
  - `kb_name`: String - Name of the knowledge base

**Implementation Details:**
The endpoint retrieves all knowledge bases for the specified user from the database using the `KnowledgeBaseManager.get_knowledge_bases()` method.

Sources:
- [qanything_kernel/qanything_server/handler.py:368-383]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:626-645]()

### Renaming a Knowledge Base

The `rename_knowledge_base` API endpoint allows users to rename an existing knowledge base.

**Endpoint:** `/api/local_doc_qa/rename_knowledge_base`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the knowledge base to rename
- `new_kb_name`: String - New name for the knowledge base

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message

**Implementation Details:**
The endpoint validates that the knowledge base exists and then updates its name in the database using the `KnowledgeBaseManager.rename_knowledge_base()` method.

Sources:
- [qanything_kernel/qanything_server/handler.py:502-519]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:893-903]()

### Deleting a Knowledge Base

The `delete_knowledge_base` API endpoint allows users to delete one or more knowledge bases.

**Endpoint:** `/api/local_doc_qa/delete_knowledge_base`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_ids`: Array of Strings - IDs of the knowledge bases to delete

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message

**Implementation Details:**
The endpoint validates that the knowledge bases exist, then removes their data from Milvus and Elasticsearch, deletes all associated files and documents from the database and file system, and finally marks the knowledge bases as deleted in the database.

Sources:
- [qanything_kernel/qanything_server/handler.py:456-499]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:905-918]()

### Uploading Files

The `upload_files` API endpoint allows users to upload files to a knowledge base.

**Endpoint:** `/api/local_doc_qa/upload_files`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the target knowledge base
- `files`: Array of Files - The files to upload
- `mode`: String (optional) - Upload mode, "soft" (skip duplicate file names) or "strong" (force upload)
- `chunk_size`: Integer (optional) - Size of chunks for text splitting

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message
- `data`: Array of Objects
  - `file_id`: String - ID of the uploaded file
  - `file_name`: String - Name of the file
  - `status`: String - Upload status ("gray" for pending)
  - `bytes`: Integer - Size of the file in bytes
  - `timestamp`: String - Upload timestamp
  - `estimated_chars`: Integer - Estimated character count

**Implementation Details:**
The endpoint validates the files, checks for duplicate file names based on the mode, creates `LocalFile` objects for each file, and adds file records to the database using the `KnowledgeBaseManager.add_file()` method. The actual processing of the files happens asynchronously.

Sources:
- [qanything_kernel/qanything_server/handler.py:181-276]()
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:678-702]()

### Uploading Weblinks

The `upload_weblink` API endpoint allows users to add web links to a knowledge base.

**Endpoint:** `/api/local_doc_qa/upload_weblink`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the target knowledge base
- `url`: String or `urls`: Array of Strings - Web URL(s) to add
- `title`: String or `titles`: Array of Strings - Title(s) for the web pages
- `mode`: String (optional) - Upload mode, "soft" or "strong"
- `chunk_size`: Integer (optional) - Size of chunks for text splitting

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message
- `data`: Array of Objects
  - `file_id`: String - ID of the added web link
  - `file_name`: String - Name derived from the title
  - `file_url`: String - The web URL
  - `status`: String - Upload status ("gray" for pending)
  - `bytes`: Integer - Size (0 for web links)
  - `timestamp`: String - Upload timestamp

**Implementation Details:**
The endpoint validates the URLs, checks for duplicate titles based on the mode, creates `LocalFile` objects for each URL, and adds file records to the database using the `KnowledgeBaseManager.add_file()` method. The actual processing of the web pages happens asynchronously.

Sources:
- [qanything_kernel/qanything_server/handler.py:98-178]()
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:678-702]()

### Uploading FAQs

The `upload_faqs` API endpoint allows users to add frequently asked questions to a knowledge base.

**Endpoint:** `/api/local_doc_qa/upload_faqs`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the target knowledge base
- `faqs`: Array of Objects - The FAQ items
  - `question`: String - The question text
  - `answer`: String - The answer text
  - `nos_keys`: String (optional) - Additional metadata
- `chunk_size`: Integer (optional) - Size of chunks for text splitting

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message
- `data`: Array of Objects
  - `file_id`: String - ID of the added FAQ
  - `file_name`: String - Name derived from the question
  - `status`: String - Upload status ("gray" for pending)
  - `length`: Integer - Size of the FAQ in characters
  - `timestamp`: String - Upload timestamp

**Implementation Details:**
The endpoint validates the FAQs, creates `LocalFile` objects for each FAQ, adds FAQ records to the database using the `KnowledgeBaseManager.add_faq()` method, and adds file records using the `KnowledgeBaseManager.add_file()` method.

Sources:
- [qanything_kernel/qanything_server/handler.py:279-365]()
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:1043-1069]()

### Listing Documents

The `list_docs` API endpoint allows users to list all documents in a knowledge base.

**Endpoint:** `/api/local_doc_qa/list_files`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the knowledge base
- `file_id`: String (optional) - Filter by specific file ID
- `page_id`: Integer (optional) - Page number for pagination
- `page_limit`: Integer (optional) - Number of items per page

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message
- `data`: Object
  - `total_page`: Integer - Total number of pages
  - `total`: Integer - Total number of files
  - `status_count`: Object - Count of files by status
  - `details`: Array of Objects - File details
    - `file_id`: String - ID of the file
    - `file_name`: String - Name of the file
    - `status`: String - File status
    - `bytes`: Integer - Size in bytes
    - `content_length`: Integer - Character count
    - `timestamp`: String - Upload timestamp
    - `file_location`: String - Location in the file system
    - `file_url`: String - URL for web links
    - `chunks_number`: Integer - Number of chunks
    - `msg`: String - Status message
    - `question`: String (for FAQs) - Question text
    - `answer`: String (for FAQs) - Answer text
  - `page_id`: Integer - Current page number
  - `page_limit`: Integer - Items per page

**Implementation Details:**
The endpoint retrieves file records from the database using the `KnowledgeBaseManager.get_files()` method, sorts them by timestamp in descending order, and applies pagination.

Sources:
- [qanything_kernel/qanything_server/handler.py:386-453]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:1161-1226]()

### Deleting Documents

The `delete_docs` API endpoint allows users to delete documents from a knowledge base.

**Endpoint:** `/api/local_doc_qa/delete_files`

**Method:** POST

**Parameters:**
- `user_id`: String - Unique identifier for the user
- `user_info`: String - Additional user information (default: "1234")
- `kb_id`: String - ID of the knowledge base
- `file_ids`: Array of Strings - IDs of the files to delete

**Response:**
- `code`: Integer - Status code (200 for success)
- `msg`: String - Status message

**Implementation Details:**
The endpoint validates that the files exist, removes their data from Milvus and Elasticsearch, deletes the file records from the database, and removes the file data from the file system.

Sources:
- [qanything_kernel/qanything_server/handler.py:522-569]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:831-851]()

## Document Processing Flow

When files are uploaded to a knowledge base, they go through several processing stages:

```mermaid
sequenceDiagram
    participant Client
    participant API as "Knowledge Base API"
    participant LocalFile as "LocalFile"
    participant KBManager as "KnowledgeBaseManager"
    participant InsertServer as "Insert Files Server"
    participant Processor as "Document Processors"
    participant Storage as "Storage Systems"

    Client ->> API: POST /api/local_doc_qa/upload_files
    API ->> KBManager: check_kb_exist(kb_id)
    KBManager -->> API: check result
    
    loop For each file
        API ->> LocalFile: new LocalFile(user_id, kb_id, file, file_name)
        LocalFile ->> LocalFile: Save file to filesystem
        LocalFile -->> API: file_id, file_location
        
        API ->> KBManager: add_file(file_id, user_id, kb_id, file_name, ...)
        KBManager -->> API: success/failure
    end
    
    API -->> Client: Response with file_ids, status="gray"
    
    note over InsertServer: Asynchronous processing begins
    
    InsertServer ->> KBManager: Poll for "gray" status files
    KBManager -->> InsertServer: List of pending files
    
    loop For each pending file
        InsertServer ->> KBManager: Update file status to "yellow"
        
        InsertServer ->> Processor: Process file based on type
        Processor ->> Processor: Split into chunks
        Processor ->> Storage: Store vectors in Milvus
        Processor ->> Storage: Store text in Elasticsearch
        Processor ->> Storage: Store documents in MySQL
        
        alt Processing successful
            InsertServer ->> KBManager: Update file status to "green"
        else Processing failed
            InsertServer ->> KBManager: Update file status to "red"
        end
    end
```

Sources:
- [qanything_kernel/qanything_server/handler.py:181-276]()
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:678-702]()

## Status Codes

Files in QAnything knowledge bases can have one of several status codes that indicate their processing state:

| Status Code | Description |
|-------------|-------------|
| "gray"      | File has been uploaded to the server and is waiting in the processing queue |
| "yellow"    | File is currently being processed |
| "green"     | File has been successfully processed and is available for searching |
| "red"       | File processing failed |

Sources:
- [qanything_kernel/qanything_server/handler.py:408-416]()

## Knowledge Base Structure in Storage Systems

QAnything uses multiple storage systems to store different aspects of knowledge bases:

```mermaid
flowchart TD
    subgraph "Storage Systems"
        MySQL[(MySQL\nDatabase)]
        Milvus[(Milvus\nVector Database)]
        ES[(ElasticSearch)]
        FS[("Filesystem\n(UPLOAD_ROOT_PATH)")]
    end
    
    subgraph "Data Types"
        KBMeta["Knowledge Base Metadata"]
        FileMeta["File Metadata"]
        FAQData["FAQ Data"]
        DocMeta["Document Metadata"]
        Vectors["Vector Embeddings"]
        TextIndex["Text Search Index"]
        FileContent["Raw File Content"]
    end
    
    KBMeta --> MySQL
    FileMeta --> MySQL
    FAQData --> MySQL
    DocMeta --> MySQL
    
    Vectors --> Milvus
    
    TextIndex --> ES
    
    FileContent --> FS
```

Sources:
- [qanything_kernel/connector/database/mysql/mysql_client.py:110-237]()
- [qanything_kernel/configs/model_config.py:15-16]()
- [qanything_kernel/core/local_file.py:33-40]()

## Implementation Details

The Knowledge Base Management APIs are implemented as Sanic route handlers in the QAnything system. These handlers interact with the `KnowledgeBaseManager` class, which provides methods for database operations, and the `LocalFile` class, which handles file storage operations.

```mermaid
classDiagram
    class KnowledgeBaseManager {
        +__init__(pool_size)
        +create_tables_()
        +new_milvus_base(kb_id, user_id, kb_name)
        +get_knowledge_bases(user_id)
        +check_kb_exist(user_id, kb_ids)
        +delete_knowledge_base(user_id, kb_ids)
        +rename_knowledge_base(user_id, kb_id, new_kb_name)
        +add_file(file_id, user_id, kb_id, file_name, file_size, file_location, chunk_size, timestamp, file_url)
        +add_faq(faq_id, user_id, kb_id, question, answer, nos_keys)
        +get_files(user_id, kb_id, file_id)
        +get_file_by_status(kb_ids, status)
        +delete_files(kb_id, file_ids)
        +delete_documents(file_ids)
        +delete_faqs(file_ids)
    }
    
    class LocalFile {
        +__init__(user_id, kb_id, file, file_name)
        +user_id
        +kb_id
        +file_id
        +file_name
        +file_url
        +file_location
        +file_content
    }
    
    class APIHandlers {
        +new_knowledge_base(req)
        +upload_weblink(req)
        +upload_files(req)
        +upload_faqs(req)
        +list_kbs(req)
        +list_docs(req)
        +delete_knowledge_base(req)
        +rename_knowledge_base(req)
        +delete_docs(req)
    }
    
    APIHandlers --> KnowledgeBaseManager: uses
    APIHandlers --> LocalFile: creates
```

Sources:
- [qanything_kernel/qanything_server/handler.py:63-569]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:15-1069]()
- [qanything_kernel/core/local_file.py:9-41]()
- [qanything_kernel/qanything_server/sanic_api.py:75-86]()

## Usage Examples

Here are some examples of how to use the Knowledge Base Management APIs:

### Creating a Knowledge Base

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/new_knowledge_base"
headers = {"Content-Type": "application/json"}
data = {
    "user_id": "user123",
    "user_info": "1234",
    "kb_name": "My Knowledge Base"
}

response = requests.post(url, headers=headers, data=json.dumps(data))
kb_id = response.json()["data"]["kb_id"]
print(f"Created knowledge base: {kb_id}")
```

### Uploading Files to a Knowledge Base

```python
import requests
import os

url = "http://localhost:8777/api/local_doc_qa/upload_files"
data = {
    "user_id": "user123",
    "user_info": "1234",
    "kb_id": "KB4c50de98d6b548af9aa0bc5e10b2e3a7",
    "mode": "soft"  # Skip duplicate file names
}

files = []
folder_path = "./documents"
for file_name in os.listdir(folder_path):
    if file_name.endswith((".pdf", ".md", ".txt")):
        file_path = os.path.join(folder_path, file_name)
        files.append(("files", open(file_path, "rb")))

response = requests.post(url, files=files, data=data)
print(f"Uploaded {len(files)} files: {response.json()['msg']}")
```

### Listing Knowledge Bases

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/list_knowledge_base"
headers = {"Content-Type": "application/json"}
data = {
    "user_id": "user123",
    "user_info": "1234"
}

response = requests.post(url, headers=headers, data=json.dumps(data))
knowledge_bases = response.json()["data"]
for kb in knowledge_bases:
    print(f"Knowledge Base: {kb['kb_name']} (ID: {kb['kb_id']})")
```

Sources:
- [docs/API.md:132-150]()
- [docs/API.md:183-205]()
- [docs/API.md:224-238]()

## Common Error Codes

| Code | Description |
|------|-------------|
| 200  | Success |
| 2001 | Invalid user_id or user_info |
| 2002 | File or knowledge base count limit exceeded |
| 2003 | Knowledge base or file not found |
| 2004 | File not found |
| 2005 | Too many knowledge bases in a single request |
| 2006 | Incompatible options (e.g., streaming with search-only) |

Sources:
- [qanything_kernel/qanything_server/handler.py:69-77]()
- [qanything_kernel/qanything_server/handler.py:211-213]()
- [qanything_kernel/qanything_server/handler.py:470-471]()
- [qanything_kernel/qanything_server/handler.py:538-540]()
- [qanything_kernel/qanything_server/handler.py:707-708]()

---

# Page: Document Management APIs

# Document Management APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This page documents the APIs for managing documents within QAnything knowledge bases. These APIs handle operations such as uploading files, listing documents, deleting documents, and retrieving document content. They form the foundation for building and maintaining knowledge bases that power QAnything's question-answering capabilities.

For information about Knowledge Base management, see [Knowledge Base Management APIs](#7.1).
For information about question answering using these documents, see [Chat and QA APIs](#7.3).

## Document Management Architecture

QAnything's document management system processes various file formats through a structured pipeline, from upload to retrieval. The following diagram illustrates this architecture:

```mermaid
flowchart TD
    Client[Client Application]
    Upload[Upload APIs]
    LocalFile[LocalFile Handler]
    FileSystem[File System Storage]
    DB[(MySQL Database)]
    InsertServer[Insert Files Server]
    Parser[File Parser]
    Embedding[Embedding Server]
    Milvus[(Milvus Vector DB)]
    Elasticsearch[(Elasticsearch)]
    
    Client -->|API calls| Upload
    Upload -->|Creates| LocalFile
    LocalFile -->|Stores file| FileSystem
    LocalFile -->|Creates record with status=gray| DB
    DB -->|Polls for pending files| InsertServer
    InsertServer -->|Processes file| Parser
    Parser -->|Extracts text & chunks| Embedding
    Embedding -->|Generates vectors| Milvus
    Embedding -->|Indexes text| Elasticsearch
    InsertServer -->|Updates status=green| DB
```

Sources: [qanything_kernel/qanything_server/handler.py:178-276](), [qanything_kernel/core/local_file.py:9-41]()

## Document Upload APIs

QAnything supports three primary methods for adding content to knowledge bases:

1. Direct file uploads
2. Web links
3. FAQs (question-answer pairs)

### File Upload API

The file upload API allows uploading one or more files to a specified knowledge base.

**Endpoint**: `/api/local_doc_qa/upload_files`  
**Method**: POST  
**Content-Type**: multipart/form-data

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier (must start with a letter and contain only letters, numbers, and underscores) |
| user_info | string | Yes | Additional user information (typically numeric) |
| kb_id | string | Yes | Knowledge base ID to upload to |
| files | file[] | Yes | Files to upload (supported formats: PDF, Word, Excel, PowerPoint, Markdown, TXT, images, etc.) |
| mode | string | No | Upload mode: "soft" (skip if filename exists) or "strong" (force upload); default is "soft" |
| chunk_size | integer | No | Size of chunks for document splitting; default is 800 tokens |

#### Response

```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
      "file_name": "example.pdf",
      "status": "gray", 
      "bytes": 12345,
      "timestamp": "202407251057",
      "estimated_chars": 5000
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:181-276](), [docs/API.md:160-206]()

### Web Link Upload API

The web link upload API allows adding web content to a knowledge base by providing URLs.

**Endpoint**: `/api/local_doc_qa/upload_weblink`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| user_info | string | Yes | Additional user information |
| kb_id | string | Yes | Knowledge base ID |
| url | string | Conditional | Single URL to upload (required if `urls` not provided) |
| urls | string[] | Conditional | List of URLs to upload (required if `url` not provided) |
| titles | string[] | Conditional | List of titles for the URLs (required if using `urls`) |
| mode | string | No | Upload mode: "soft" or "strong"; default is "soft" |
| chunk_size | integer | No | Size of chunks for document splitting; default is 800 tokens |

#### Response

```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
      "file_name": "example.web",
      "file_url": "https://example.com",
      "status": "gray",
      "bytes": 0,
      "timestamp": "202407251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:97-178](), [docs/API.md:206-235]()

### FAQ Upload API

The FAQ upload API allows adding question-answer pairs to a knowledge base.

**Endpoint**: `/api/local_doc_qa/upload_faqs`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| user_info | string | Yes | Additional user information |
| kb_id | string | Yes | Knowledge base ID |
| faqs | object[] | Yes | Array of FAQ objects each containing `question` and `answer` fields |
| chunk_size | integer | No | Size of chunks for document splitting; default is 800 tokens |

#### Response

```json
{
  "code": 200,
  "msg": "success，后台正在飞速上传文件，请耐心等待",
  "data": [
    {
      "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
      "file_name": "FAQ_What is QAnything?.faq",
      "status": "gray",
      "length": 150,
      "timestamp": "202407251057"
    }
  ]
}
```

Sources: [qanything_kernel/qanything_server/handler.py:279-365](), [docs/API.md:282-304]()

## Document Processing Flow

When a document is uploaded, it follows a specific processing flow:

```mermaid
stateDiagram-v2
    [*] --> Uploaded: Client uploads file
    Uploaded --> Queued: File saved with status="gray"
    Queued --> Processing: Insert server picks up file
    Processing --> Parsing: Extract text by file type
    Parsing --> Chunking: Split into semantic chunks
    Chunking --> Embedding: Generate vector embeddings
    Embedding --> Indexing: Store in vector and text DBs
    Indexing --> Completed: Update status="green"
    Indexing --> Failed: Error during processing
    Failed --> [*]: Status="red"
    Completed --> [*]: Ready for retrieval
```

This process is handled asynchronously to avoid blocking the API response. The document status transitions through the following states:

| Status | Description |
|--------|-------------|
| gray | Initial state after upload, awaiting processing |
| yellow | Document is currently being processed |
| green | Processing completed successfully |
| red | Processing failed |

Sources: [qanything_kernel/qanything_server/handler.py:181-276](), [qanything_kernel/core/local_doc_qa.py:1-150]()

## Document Listing and Retrieval

### List Files API

The list files API allows retrieving metadata about documents in a knowledge base.

**Endpoint**: `/api/local_doc_qa/list_files`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| user_info | string | Yes | Additional user information |
| kb_id | string | Yes | Knowledge base ID |
| file_id | string | No | Optional filter to retrieve a specific file |
| page_id | integer | No | Page number for pagination; default is 1 |
| page_limit | integer | No | Number of results per page; default is 10 |

#### Response

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total_page": 3, 
    "total": 25,
    "status_count": {
      "green": 20,
      "gray": 3,
      "yellow": 1,
      "red": 1
    },
    "details": [
      {
        "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
        "file_name": "example.pdf",
        "status": "green",
        "bytes": 12345,
        "content_length": 5000,
        "timestamp": "202407251057",
        "file_location": "/path/to/file",
        "file_url": "",
        "chunks_number": 10,
        "msg": "success"
      }
    ],
    "page_id": 1,
    "page_limit": 10
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:386-452](), [docs/API.md:236-267]()

### Get Document Content API

The get document completed API allows retrieving the full parsed content of a document.

**Endpoint**: `/api/local_doc_qa/get_doc_completed`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| file_id | string | Yes | File ID to retrieve content for |

#### Response

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
    "file_name": "example.pdf",
    "content": "This is the complete content of the document..."
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:87](), [docs/API.md:392-407]()

### Get Document Details API

The get document API returns document metadata and its chunks.

**Endpoint**: `/api/local_doc_qa/get_doc`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| file_id | string | Yes | File ID to retrieve details for |

#### Response

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
    "file_name": "example.pdf",
    "status": "green",
    "content_length": 5000,
    "chunks": [
      {
        "doc_id": "doc_123",
        "content": "Chunk 1 content..."
      },
      {
        "doc_id": "doc_124",
        "content": "Chunk 2 content..."
      }
    ]
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:90](), [docs/API.md:407-422]()

### Get File Base64 API

Retrieves the binary content of a file encoded in base64.

**Endpoint**: `/api/local_doc_qa/get_file_base64`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| kb_id | string | Yes | Knowledge base ID |
| file_id | string | Yes | File ID to retrieve |

#### Response

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "file_id": "9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f",
    "file_name": "example.pdf",
    "content": "base64_encoded_file_content"
  }
}
```

Sources: [qanything_kernel/qanything_server/handler.py:100](), [docs/API.md:422-439]()

## Document Management Operations

### Delete Files API

The delete files API allows removing documents from a knowledge base.

**Endpoint**: `/api/local_doc_qa/delete_files`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| user_info | string | Yes | Additional user information |
| kb_id | string | Yes | Knowledge base ID |
| file_ids | string[] | Yes | Array of file IDs to delete |

#### Response

```json
{
  "code": 200,
  "msg": "documents [\"9a7b9f5f2e8a4c1d8e7f6a5b4c3d2e1f\"] delete success"
}
```

When documents are deleted, QAnything performs the following operations:
1. Removes document vectors from Milvus using an expression query
2. Deletes document chunks from Elasticsearch
3. Removes file records from MySQL database
4. Deletes the physical files from the file system
5. Removes any associated images or FAQ records

Sources: [qanything_kernel/qanything_server/handler.py:523-569](), [docs/API.md:337-363]()

### Update Chunks API

The update chunks API allows modifying the content of document chunks.

**Endpoint**: `/api/local_doc_qa/update_chunks`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| doc_id | string | Yes | Document chunk ID to update |
| content | string | Yes | New content for the chunk |

#### Response

```json
{
  "code": 200,
  "msg": "update doc_id success"
}
```

Sources: [qanything_kernel/qanything_server/handler.py:99](), [docs/API.md:363-378]()

### Clean Files By Status API

The clean files by status API allows bulk deletion of files with specific processing status.

**Endpoint**: `/api/local_doc_qa/clean_files_by_status`  
**Method**: POST  
**Content-Type**: application/json

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string | Yes | User identifier |
| user_info | string | Yes | Additional user information |
| status | string | Yes | Status of files to clean ("gray", "red", or "yellow") |
| kb_ids | string[] | No | Array of knowledge base IDs to clean files from |

#### Response

```json
{
  "code": 200,
  "msg": "delete gray files success",
  "data": ["example1.pdf", "example2.pdf"]
}
```

This API is useful for cleaning up files that failed to process or are stuck in processing.

Sources: [qanything_kernel/qanything_server/handler.py:606-640](), [docs/API.md:378-392]()

## Storage Architecture

Documents in QAnything are stored across multiple storage systems to optimize different aspects of document retrieval:

```mermaid
flowchart TD
    Client[Client Application]
    
    subgraph "Document Storage Systems"
        FileSystem["File System\nStores original files\nPath: UPLOAD_ROOT_PATH"]
        MySQL[(MySQL\nStores metadata\nTables: File, Documents)]
        Milvus[(Milvus Vector DB\nStores embeddings\nCollection: qanything_collection)]
        ES[(Elasticsearch\nStores text content\nIndex: qanything_es_index)]
    end
    
    Client -->|Upload| FileSystem
    Client -->|Metadata operations| MySQL
    Client -->|Vector search| Milvus
    Client -->|Text search| ES
    
    MySQL -->|References| FileSystem
    Milvus -->|References| MySQL
    ES -->|References| MySQL
```

Documents are stored in four main storage systems:

1. **File System**: Stores the original uploaded files (managed through the `LocalFile` class)
2. **MySQL Database**: Stores metadata about files, their processing status, and relationships
3. **Milvus Vector Database**: Stores vector embeddings for document chunks for semantic search
4. **Elasticsearch**: Stores text content for keyword search and hybrid retrieval

When a document is uploaded, a record is created in the MySQL database with status "gray". The Insert Files Server then processes the document, creating chunks and generating embeddings, which are stored in Milvus and Elasticsearch. Finally, the status is updated to "green" when processing is complete.

Sources: [qanything_kernel/core/local_file.py:9-41](), [qanything_kernel/core/local_doc_qa.py:35-76](), [qanything_kernel/connector/database/mysql/mysql_client.py:1-100](), [qanything_kernel/configs/model_config.py:17-18]()

## Database Schema for Documents

The document management system relies on several database tables:

### File Table

Stores metadata about uploaded files:

```
CREATE TABLE IF NOT EXISTS File (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_id VARCHAR(255) UNIQUE,
    user_id VARCHAR(255) DEFAULT 'unknown',
    kb_id VARCHAR(255),
    file_name VARCHAR(255),
    status VARCHAR(255),
    msg VARCHAR(255) DEFAULT 'success',
    transfer_status VARCHAR(255),
    deleted BOOL DEFAULT 0,
    file_size INT DEFAULT -1,
    content_length INT DEFAULT -1,
    chunks_number INT DEFAULT -1,
    file_location VARCHAR(255) DEFAULT 'unknown',
    file_url VARCHAR(2048) DEFAULT '',
    upload_infos TEXT,
    chunk_size INT DEFAULT -1,
    timestamp VARCHAR(255) DEFAULT '197001010000'
);
```

### Documents Table

Stores the parsed content of documents chunks:

```
CREATE TABLE IF NOT EXISTS Documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    doc_id VARCHAR(255) UNIQUE,
    json_data LONGTEXT
);
```

### FAQs Table

Stores FAQ entries:

```
CREATE TABLE IF NOT EXISTS Faqs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faq_id VARCHAR(255) UNIQUE,
    user_id VARCHAR(255) NOT NULL,
    kb_id VARCHAR(255) NOT NULL,
    question VARCHAR(512) NOT NULL,
    answer VARCHAR(2048) NOT NULL,
    nos_keys VARCHAR(768)
);
```

Sources: [qanything_kernel/connector/database/mysql/mysql_client.py:110-184]()

## Conclusion

The Document Management APIs in QAnything provide a comprehensive set of operations for uploading, retrieving, and managing documents within knowledge bases. These APIs handle the entire lifecycle of documents, from initial upload to deletion, ensuring that knowledge bases are properly maintained for optimal question answering performance.

Key features of the Document Management APIs include:
- Support for multiple upload methods (direct files, web links, FAQs)
- Asynchronous document processing with status tracking
- Comprehensive document retrieval capabilities
- Document content management and updates
- Bulk operations for efficient knowledge base maintenance

These APIs form the foundation of QAnything's knowledge base functionality, enabling users to build robust question-answering systems based on their own document collections.

---

# Page: Chat and QA APIs

# Chat and QA APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This page documents the core question-answering functionality of QAnything. It covers the HTTP endpoints, request parameters, response formats, and internal processes that allow users to query knowledge bases with natural language questions. For information about knowledge base management, see [Knowledge Base Management APIs](#7.1), and for document management, see [Document Management APIs](#7.2).

## API Endpoints

The main endpoint for question answering is:

- `/api/local_doc_qa/local_doc_chat`: Primary endpoint for asking questions and receiving answers

Related endpoints include:

- `/api/local_doc_qa/get_rerank_results`: For retrieving and reranking documents for a specific query
- `/api/local_doc_qa/get_qa_info`: For retrieving information about previous QA interactions
- `/api/local_doc_qa/get_random_qa`: For getting random QA pairs (useful for demo purposes)
- `/api/local_doc_qa/get_related_qa`: For finding QA pairs related to a query

## Main Chat API Request Flow

The following diagram shows the flow of a request through the system when using the chat API:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Handler as "handler.py"
    participant LocalDocQA as "local_doc_qa.py"
    participant Retriever as "ParentRetriever"
    participant Reranker as "YouDaoRerank"
    participant LLM as "OpenAILLM"

    Client->>Handler: POST /api/local_doc_qa/local_doc_chat
    Handler->>LocalDocQA: get_knowledge_based_answer()
    
    alt Has Chat History
        LocalDocQA->>LocalDocQA: Rewrite question using history
    end
    
    LocalDocQA->>Retriever: get_source_documents()
    Retriever->>Retriever: Vector search and/or hybrid search
    Retriever-->>LocalDocQA: Return documents
    
    alt Rerank Enabled
        LocalDocQA->>Reranker: arerank_documents()
        Reranker-->>LocalDocQA: Return reranked documents
    end
    
    LocalDocQA->>LocalDocQA: prepare_source_documents()
    LocalDocQA->>LocalDocQA: generate_prompt()
    
    LocalDocQA->>LLM: Generate answer
    
    alt Streaming Enabled
        LLM-->>LocalDocQA: Stream tokens
        LocalDocQA-->>Handler: Stream response
        Handler-->>Client: Stream response chunks
    else Non-Streaming
        LLM-->>LocalDocQA: Return complete answer
        LocalDocQA-->>Handler: Return response
        Handler-->>Client: Return JSON response
    end
```

Sources: 
- [qanything_kernel/qanything_server/handler.py:644-835]()
- [qanything_kernel/core/local_doc_qa.py:418-571]()

## Request Parameters

The main chat endpoint (`/api/local_doc_qa/local_doc_chat`) accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | String | Yes | User identifier (must start with a letter and contain only letters, numbers, underscores) |
| user_info | String | Yes | Additional user information (typically "1234") |
| kb_ids | Array | No | Knowledge base IDs to search in |
| bot_id | String | No | Bot ID for using predefined configurations |
| question | String | Yes | The user's question |
| streaming | Boolean | No | Whether to return a streaming response (default: false) |
| history | Array | No | Previous chat messages as array of [question, answer] pairs |
| custom_prompt | String | No | Custom prompt template |
| rerank | Boolean | No | Whether to rerank retrieved documents (default: true) |
| only_need_search_results | Boolean | No | Return only search results without generating an answer (default: false) |
| networking | Boolean | No | Whether to use web search (default: false) |
| hybrid_search | Boolean | No | Whether to use hybrid search (vector + keyword) (default: false) |
| model | String | No | LLM model to use (default: "gpt-4o-mini") |
| api_base | String | No | API base URL for LLM |
| api_key | String | No | API key for LLM |
| temperature | Float | No | LLM temperature parameter (default: 0.5) |
| top_p | Float | No | LLM top_p parameter (default: 0.99) |
| top_k | Integer | No | Number of documents to retrieve (default: 30) |
| max_token | Integer | No | Maximum tokens for LLM response |
| chunk_size | Integer | No | Size of document chunks for processing (default: 800) |

Sources:
- [qanything_kernel/qanything_server/handler.py:647-760]()
- [qanything_kernel/configs/model_config.py:162-185]()

## QA Process Architecture

The QA process architecture in QAnything involves several interconnected components:

```mermaid
graph TD
    Client["Client"] -->|"HTTP Request"| APIHandler["handler.py"]
    APIHandler -->|"Call"| LocalDocQA["LocalDocQA"]
    
    subgraph "Question Processing"
        LocalDocQA -->|"If has history"| QuestionRewrite["RewriteQuestionChain"]
        QuestionRewrite -->|"Rewritten Query"| DocumentRetrieval["Document Retrieval"]
        LocalDocQA -->|"Direct Query"| DocumentRetrieval
    end
    
    subgraph "Document Retrieval"
        DocumentRetrieval -->|"Call"| ParentRetriever["ParentRetriever"]
        ParentRetriever -->|"Vector Search"| MilvusClient["VectorStoreMilvusClient"]
        ParentRetriever -->|"Keyword Search"| ESClient["StoreElasticSearchClient"]
        DocumentRetrieval -->|"Optional"| WebSearch["Web Search"]
        DocumentRetrieval -->|"Optional"| Reranking["YouDaoRerank"]
    end
    
    subgraph "Answer Generation"
        LocalDocQA -->|"Format Documents"| PromptGeneration["Generate Prompt"]
        PromptGeneration -->|"Call"| LLMGeneration["OpenAILLM"]
        LLMGeneration -->|"Format Response"| ResponseFormatting["Response Formatting"]
    end
    
    ResponseFormatting -->|"Return"| APIHandler
    APIHandler -->|"HTTP Response"| Client
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:35-417]()
- [qanything_kernel/qanything_server/handler.py:644-835]()

## Document Retrieval Process

The document retrieval process is a critical part of the QA system and implements a two-stage retrieval approach:

```mermaid
flowchart TD
    Client["Client"] -->|"Question"| LocalDocQA["LocalDocQA"]
    
    LocalDocQA -->|"Query"| ParentRetriever["ParentRetriever"]
    
    ParentRetriever -->|"Vector Search"| Milvus["VectorStoreMilvusClient"]
    Milvus -->|"Search"| MilvusDB[("Milvus DB")]
    MilvusDB -->|"Vector Results"| Milvus
    
    ParentRetriever -->|"Hybrid Search"| ES["StoreElasticSearchClient"]
    ES -->|"Keyword Search"| ElasticSearch[("Elasticsearch")]
    ElasticSearch -->|"Text Results"| ES
    
    Milvus -->|"Results"| ParentRetriever
    ES -->|"Results"| ParentRetriever
    
    ParentRetriever -->|"Merged Results"| LocalDocQA
    
    LocalDocQA -->|"Documents"| Rerank["YouDaoRerank"]
    Rerank -->|"Reranked Documents"| LocalDocQA
    
    LocalDocQA -->|"Optional"| WebSearch["Web Search"]
    WebSearch -->|"Web Results"| LocalDocQA
    
    LocalDocQA -->|"Deduplicate"| Deduplication["deduplicate_documents"]
    Deduplication -->|"Final Documents"| PromptGeneration["Prompt Generation"]
```

The first stage involves retrieving documents using vector search (via Milvus) and optionally keyword search (via Elasticsearch). In the second stage, documents are optionally reranked using the YouDaoRerank model to improve relevance.

Sources:
- [qanything_kernel/core/local_doc_qa.py:111-139]()
- [qanything_kernel/core/local_doc_qa.py:523-537]()
- [qanything_kernel/core/retriever/parent_retriever.py]()

## Answer Generation Process

After retrieving relevant documents, the answer generation process works as follows:

```mermaid
flowchart TD
    Query["User Query"] --> LocalDocQA["LocalDocQA"]
    Documents["Retrieved Documents"] --> LocalDocQA
    
    LocalDocQA -->|"1. Process Documents"| PrepareDocuments["prepare_source_documents"]
    PrepareDocuments -->|"Deduplicate & Limit Tokens"| ProcessedDocs["Processed Documents"]
    
    ProcessedDocs -->|"2. Create Prompt"| GeneratePrompt["generate_prompt"]
    Query -->|"Format with Template"| GeneratePrompt
    GeneratePrompt -->|"Formatted Prompt"| Prompt["Final Prompt"]
    
    Prompt -->|"3. Call LLM"| LLMGeneration["OpenAILLM.generatorAnswer"]
    
    LLMGeneration -->|"4. Format Response"| ResponseFormat["generate_response"]
    ResponseFormat -->|"Stream or Complete"| FinalResponse["Final Response"]
```

1. **Document Processing**: Documents are processed to fit within token limits
2. **Prompt Generation**: A prompt is created by inserting the processed documents and query into a template
3. **LLM Generation**: The prompt is sent to the LLM to generate an answer
4. **Response Formatting**: The response is formatted and returned to the client

Sources:
- [qanything_kernel/core/local_doc_qa.py:203-227]()
- [qanything_kernel/core/local_doc_qa.py:275-301]()
- [qanything_kernel/core/local_doc_qa.py:374-417]()
- [qanything_kernel/configs/model_config.py:110-152]()

## Prompt Templates

QAnything uses structured prompt templates to format documents and questions for the LLM. These templates include:

1. **Standard Template**: Used for normal QA with retrieved documents
2. **Simple Template**: Used when no documents are retrieved
3. **Custom Template**: Used when a custom prompt is provided

The default prompt template wraps documents with `<DOCUMENTS>` tags and uses `<SYSTEM>` and `<INSTRUCTIONS>` sections to guide the LLM response.

Sources:
- [qanything_kernel/configs/model_config.py:110-152]()

## Response Format

The response from the chat API includes:

| Field | Description |
|-------|-------------|
| code | Status code (200 for success) |
| msg | Status message |
| data | Response data containing: |
| &nbsp;&nbsp;query | The original question |
| &nbsp;&nbsp;result | The generated answer |
| &nbsp;&nbsp;condense_question | The rewritten question (if history was used) |
| &nbsp;&nbsp;prompt | The prompt type used |
| &nbsp;&nbsp;retrieval_documents | The documents retrieved for the query |
| &nbsp;&nbsp;source_documents | The documents used to generate the answer |
| &nbsp;&nbsp;time_usage | Time statistics for different parts of the process |
| &nbsp;&nbsp;token_usage | Token usage statistics |

For streaming responses, the data is returned in chunks with the `data: ` prefix, with a final `data: [DONE]` marker.

Sources:
- [qanything_kernel/qanything_server/handler.py:787-815]()
- [qanything_kernel/core/local_doc_qa.py:374-417]()

## Usage Examples

### Non-Streaming Chat Request Example

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/local_doc_chat"
headers = {"Content-Type": "application/json"}
data = {
    "user_id": "user123",
    "user_info": "1234",
    "kb_ids": ["KB123456_240625"],
    "question": "What is QAnything?",
    "streaming": False,
    "model": "gpt-3.5-turbo",
    "api_base": "https://api.openai.com/v1",
    "api_key": "your-api-key",
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 30,
    "rerank": True,
    "hybrid_search": True
}

response = requests.post(url, headers=headers, data=json.dumps(data))
result = response.json()
print(result["data"]["result"])
```

### Streaming Chat Request Example

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/local_doc_chat"
headers = {"Content-Type": "application/json"}
data = {
    "user_id": "user123",
    "user_info": "1234",
    "kb_ids": ["KB123456_240625"],
    "question": "What is QAnything?",
    "streaming": True,
    "model": "gpt-3.5-turbo",
    "api_base": "https://api.openai.com/v1",
    "api_key": "your-api-key",
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 30,
    "rerank": True,
    "hybrid_search": True
}

response = requests.post(url, headers=headers, data=json.dumps(data), stream=True)
for chunk in response.iter_content(chunk_size=None):
    if chunk:
        print(chunk.decode('utf-8'))
```

Sources:
- [docs/API.md:32-92]()

## Bot Mode vs. Direct Mode

QAnything supports two modes for interacting with the chat API:

1. **Direct Mode**: All parameters are specified directly in the API call
2. **Bot Mode**: A predefined configuration (bot_id) is used to load parameters

When using Bot Mode, you provide a `bot_id` instead of individual parameters. The system will load the bot configuration from the database, including associated knowledge bases, LLM settings, and prompt templates.

Sources:
- [qanything_kernel/qanything_server/handler.py:657-682]()

## Related Endpoints

### Get Rerank Results

```
POST /api/local_doc_qa/get_rerank_results
```

This endpoint allows you to manually retrieve and rerank documents for a specific query. It's useful for testing and debugging retrieval quality.

### Get QA Info

```
POST /api/local_doc_qa/get_qa_info
```

This endpoint allows you to retrieve information about previous QA interactions, including queries, answers, and retrieved documents.

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:88-94]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [front_end/.env.development](front_end/.env.development)
- [front_end/.env.production](front_end/.env.production)
- [front_end/src/components/AddInput.vue](front_end/src/components/AddInput.vue)
- [front_end/src/components/AddKnowledgeDialog.vue](front_end/src/components/AddKnowledgeDialog.vue)
- [front_end/src/components/Chat.vue](front_end/src/components/Chat.vue)
- [front_end/src/components/DefaultModal.vue](front_end/src/components/DefaultModal.vue)
- [front_end/src/components/Defaultpage.vue](front_end/src/components/Defaultpage.vue)
- [front_end/src/components/DeleteModal.vue](front_end/src/components/DeleteModal.vue)
- [front_end/src/components/FileUploadDialog.vue](front_end/src/components/FileUploadDialog.vue)
- [front_end/src/components/Head.vue](front_end/src/components/Head.vue)
- [front_end/src/components/NewAddKnowledgeDialog.vue](front_end/src/components/NewAddKnowledgeDialog.vue)
- [front_end/src/components/OptionList.vue](front_end/src/components/OptionList.vue)
- [front_end/src/components/SiderCard.vue](front_end/src/components/SiderCard.vue)
- [front_end/src/components/UploadDom.vue](front_end/src/components/UploadDom.vue)
- [front_end/src/components/UploadInput.vue](front_end/src/components/UploadInput.vue)
- [front_end/src/components/UrlUploadDialog.vue](front_end/src/components/UrlUploadDialog.vue)
- [front_end/src/services/axiosInterceptor/index.ts](front_end/src/services/axiosInterceptor/index.ts)
- [front_end/src/services/axiosInterceptor/interceptors/forceRetry.ts](front_end/src/services/axiosInterceptor/interceptors/forceRetry.ts)
- [front_end/src/services/index.ts](front_end/src/services/index.ts)
- [front_end/src/store/useKnowledgeBase.ts](front_end/src/store/useKnowledgeBase.ts)
- [front_end/src/store/useKnowledgeModal.ts](front_end/src/store/useKnowledgeModal.ts)
- [front_end/src/store/useOptiionList.ts](front_end/src/store/useOptiionList.ts)
- [front_end/vite.config.ts](front_end/vite.config.ts)

</details>



The QAnything frontend application is a web interface built with modern web technologies that enables users to interact with the QAnything system. It provides interfaces for knowledge base management, document upload, and question answering through an intuitive chat interface.

## Technology Stack

The frontend is built using the following technologies:

- **Vue 3**: JavaScript framework for building the user interface
- **Vite**: Build tool for fast development and optimized production builds
- **Pinia**: State management library for Vue applications
- **Ant Design Vue**: UI component library providing visual elements
- **Axios**: HTTP client for making API requests

Sources:
- [front_end/vite.config.ts]()
- [front_end/src/services/index.ts]()
- [front_end/src/store/useKnowledgeBase.ts]()

## Architecture Overview

```mermaid
graph TD
    subgraph "User Interface"
        UI["Web UI"]
        Chat["Chat Interface"]
        KBManagement["Knowledge Base Management"]
        DocManagement["Document Management"]
    end
    
    subgraph "State Management"
        StoreKB["useKnowledgeBase Store"]
        StoreChat["useChat Store"]
        StoreModal["useKnowledgeModal Store"]
        StoreOption["useOptionList Store"]
    end
    
    subgraph "API Services"
        APIService["API Service Layer"]
        AxiosInterceptor["Axios Interceptor"]
    end
    
    UI --> Chat
    UI --> KBManagement
    UI --> DocManagement
    
    Chat --> StoreChat
    KBManagement --> StoreKB
    KBManagement --> StoreModal
    DocManagement --> StoreOption
    
    StoreChat --> APIService
    StoreKB --> APIService
    StoreModal --> APIService
    StoreOption --> APIService
    
    APIService --> AxiosInterceptor
    AxiosInterceptor --> BackendAPI["QAnything Backend API"]
```

Sources:
- [front_end/src/services/index.ts]()
- [front_end/src/services/axiosInterceptor/index.ts]()
- [front_end/src/store/useKnowledgeBase.ts]()
- [front_end/src/store/useKnowledgeModal.ts]()
- [front_end/src/store/useOptiionList.ts]()

## Key Components

### 1. Chat Interface

The Chat component is the core interaction point for users to ask questions and receive answers from the QAnything system.

```mermaid
sequenceDiagram
    participant User
    participant ChatComponent as "Chat.vue"
    participant ChatStore as "useChat Store"
    participant FetchEventSource
    participant BackendAPI as "QAnything API"
    
    User->>ChatComponent: Enters question
    ChatComponent->>ChatStore: Updates question
    User->>ChatComponent: Clicks Send
    
    ChatComponent->>ChatComponent: addQuestion()
    Note over ChatComponent: Adds user question to UI
    
    ChatComponent->>ChatComponent: addAnswer()
    Note over ChatComponent: Prepares empty answer container
    
    ChatComponent->>FetchEventSource: Calls fetchEventSource to API
    FetchEventSource->>BackendAPI: POST /local_doc_qa/local_doc_chat
    
    BackendAPI-->>FetchEventSource: Stream response chunks
    
    loop For each response chunk
        FetchEventSource-->>ChatComponent: Process chunk
        ChatComponent->>ChatComponent: Updates answer incrementally
        ChatComponent-->>User: Shows streaming answer
    end
    
    ChatComponent->>ChatComponent: Updates source documents
    ChatComponent-->>User: Shows source references
```

The Chat component handles:
- Sending questions to the backend
- Streaming responses for real-time display
- Displaying source documents that informed the answer
- Managing chat history
- Providing feedback controls (like, dislike, regenerate)

Sources:
- [front_end/src/components/Chat.vue:247-659]()

### 2. File Upload Dialog

The FileUploadDialog component allows users to upload documents to a knowledge base.

```mermaid
flowchart TD
    Start["User Opens Upload Dialog"] --> FileInput["User Selects Files"]
    FileInput --> ValidateFiles["Validate File Types and Size"]
    
    ValidateFiles -- "Valid Files" --> PrepareFormData["Prepare FormData"]
    ValidateFiles -- "Invalid Files" --> ShowError["Show Error Message"]
    
    PrepareFormData --> UploadAPI["POST to /local_doc_qa/upload_files"]
    UploadAPI --> ProcessResponse["Process API Response"]
    
    ProcessResponse -- "Success" --> UpdateFileList["Update File List"]
    ProcessResponse -- "Error" --> ShowUploadError["Show Upload Error"]
    
    UpdateFileList --> NotifySuccess["Notify Upload Complete"]
    
    NotifySuccess --> End["Close Dialog"]
    ShowUploadError --> End
    ShowError --> End
```

Key features:
- File type validation
- Size limits enforcement
- Progress indication
- Error handling

Sources:
- [front_end/src/components/FileUploadDialog.vue:10-353]()

### 3. Knowledge Base Management

The knowledge base management components handle the creation, editing, and deletion of knowledge bases.

Key components include:
- SiderCard: Displays knowledge bases and provides management options
- AddKnowledgeDialog: Dialog for creating new knowledge bases
- DeleteModal: Confirmation dialog for deleting knowledge bases

Sources:
- [front_end/src/components/SiderCard.vue]()
- [front_end/src/components/AddKnowledgeDialog.vue]()
- [front_end/src/components/DeleteModal.vue]()

### 4. Document Management

The OptionList component provides a table interface for managing documents within a knowledge base:

- Viewing document status
- Deleting documents
- Viewing document details
- Managing document tags

Sources:
- [front_end/src/components/OptionList.vue:10-230]()

## State Management

QAnything frontend uses Pinia for state management with several stores for different domains:

```mermaid
graph TD
    subgraph "Pinia Stores"
        KnowledgeBaseStore["useKnowledgeBase
        - Manages knowledge base list
        - Tracks current/selected KB
        - Handles KB operations"]
        
        KnowledgeModalStore["useKnowledgeModal
        - Controls KB dialog visibility
        - Manages dialog state
        - Handles file list for upload"]
        
        OptionListStore["useOptionList
        - Manages document list
        - Handles document status
        - Controls pagination"]
        
        ChatStore["useChat
        - Manages chat history
        - Handles question/answer state
        - Controls chat modals"]
        
        HomeChat["useHomeChat
        - Manages QA list
        - Handles history list"]
        
        UploadFiles["useUploadFiles
        - Manages file upload state"]
    end
    
    Component1["Vue Components"] --> KnowledgeBaseStore
    Component1 --> KnowledgeModalStore
    Component2["Vue Components"] --> OptionListStore
    Component2 --> ChatStore
    Component3["Vue Components"] --> HomeChat
    Component3 --> UploadFiles
```

Sources:
- [front_end/src/store/useKnowledgeBase.ts]()
- [front_end/src/store/useKnowledgeModal.ts]()
- [front_end/src/store/useOptiionList.ts]()

## API Integration

The frontend communicates with the backend API through a centralized service layer. The main entry point is `services/index.ts` which provides methods for making GET and POST requests.

```mermaid
graph TD
    Components["Vue Components"] --> Stores["Pinia Stores"]
    Stores --> APIService["API Service
    (services/index.ts)"]
    APIService --> AxiosInterceptor["Axios Interceptor
    (services/axiosInterceptor/index.ts)"]
    AxiosInterceptor --> BackendAPI["QAnything Backend API"]
    
    subgraph "Key API Endpoints"
        E1["POST /local_doc_qa/upload_files
        (File upload)"]
        E2["POST /local_doc_qa/local_doc_chat
        (Question answering)"]
        E3["GET/POST Knowledge Base endpoints
        (KB management)"]
        E4["GET/POST File management endpoints"]
    end
    
    BackendAPI --> E1
    BackendAPI --> E2
    BackendAPI --> E3
    BackendAPI --> E4
```

### API Service Implementation

The API service provides two main methods:
- `get`: For making GET requests with query parameters
- `post`: For making POST requests with a request body

The service handles common concerns like:
- Base URL configuration
- Authentication
- Error handling
- Response transformation

Sources:
- [front_end/src/services/index.ts:16-84]()
- [front_end/src/services/axiosInterceptor/index.ts]()

## Environment Configuration

The frontend application is configured through environment variables that control settings like API endpoints and base paths.

**Development Environment**:
```
VITE_APP_API_HOST=/api
VITE_APP_API_PREFIX=/api
VITE_APP_WEB_PREFIX=/qanything
VITE_APP_MODE=dev
```

**Production Environment**:
```
VITE_APP_API_HOST=/api
VITE_APP_API_PREFIX=/api
VITE_APP_WEB_PREFIX=/qanything
VITE_APP_MODE=prod
```

These environment variables are used in configuration files and throughout the application to adjust behavior based on the deployment environment.

Sources:
- [front_end/.env.development]()
- [front_end/.env.production]()
- [front_end/vite.config.ts:77-173]()

## Key User Flows

### Question Answering Flow

1. User selects one or more knowledge bases
2. User enters a question in the chat interface
3. Frontend sends the question to the backend, along with selected knowledge base IDs
4. Backend processes the question and returns an answer with source documents
5. Frontend displays the answer and source documents
6. User can interact with the answer (like, dislike, copy, regenerate)

### Document Upload Flow

1. User selects a knowledge base
2. User opens the file upload dialog
3. User selects files to upload
4. Frontend validates files and sends them to the backend
5. Backend processes files and returns status
6. Frontend displays upload status and refreshes document list
7. User can view document details and manage documents

## Deployment Configuration

The frontend application is built and deployed as a static application. The Vite configuration in `vite.config.ts` defines build settings:

- Output directory: `dist/qanything`
- Production optimizations:
  - Minification using Terser
  - Removal of console logs and debugger statements
  - Image optimization

The application is designed to be deployed behind a web server, with the base path configured through the `VITE_APP_WEB_PREFIX` environment variable.

Sources:
- [front_end/vite.config.ts:139-148]()

## Internationalization

The frontend supports multiple languages (English and Chinese) through a language system. Language strings are loaded from a language file, and the current language is stored in the `useLanguage` store.

Sources:
- [front_end/src/components/Head.vue:119-122]()
- [front_end/src/components/Chat.vue:242]()

## Conclusion

The QAnything frontend application provides a comprehensive user interface for interacting with the QAnything system. It leverages modern web technologies and follows best practices for architecture, state management, and API integration.

For more information about specific components and subsystems:
- To understand how the frontend connects to the backend API, see [API Server](#3.2)
- For information about the document processing pipeline that handles uploaded files, see [Document Processing Pipeline](#4)

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [front_end/src/components/AddInput.vue](front_end/src/components/AddInput.vue)
- [front_end/src/components/AddKnowledgeDialog.vue](front_end/src/components/AddKnowledgeDialog.vue)
- [front_end/src/components/Chat.vue](front_end/src/components/Chat.vue)
- [front_end/src/components/DefaultModal.vue](front_end/src/components/DefaultModal.vue)
- [front_end/src/components/Defaultpage.vue](front_end/src/components/Defaultpage.vue)
- [front_end/src/components/DeleteModal.vue](front_end/src/components/DeleteModal.vue)
- [front_end/src/components/FileUploadDialog.vue](front_end/src/components/FileUploadDialog.vue)
- [front_end/src/components/Head.vue](front_end/src/components/Head.vue)
- [front_end/src/components/NewAddKnowledgeDialog.vue](front_end/src/components/NewAddKnowledgeDialog.vue)
- [front_end/src/components/OptionList.vue](front_end/src/components/OptionList.vue)
- [front_end/src/components/SiderCard.vue](front_end/src/components/SiderCard.vue)
- [front_end/src/components/UploadDom.vue](front_end/src/components/UploadDom.vue)
- [front_end/src/components/UploadInput.vue](front_end/src/components/UploadInput.vue)
- [front_end/src/components/UrlUploadDialog.vue](front_end/src/components/UrlUploadDialog.vue)
- [front_end/src/store/useKnowledgeBase.ts](front_end/src/store/useKnowledgeBase.ts)
- [front_end/src/store/useKnowledgeModal.ts](front_end/src/store/useKnowledgeModal.ts)
- [front_end/src/store/useOptiionList.ts](front_end/src/store/useOptiionList.ts)

</details>



This document provides a technical overview of the user interface components in QAnything. It covers the main UI elements, their interactions, and how they integrate with the system's state management. For information about the backend API interfaces, see [API Reference](#7).

## Component Overview

QAnything's frontend is built using Vue.js with a component-based architecture. The UI consists of several key components organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "Main Layout"
        A["App Root"] --> B["Head.vue"]
        A --> C["Content Area"]
    end
    
    subgraph "Page Views"
        C --> D["Knowledge Base View"]
        C --> E["Chat View"]
        C --> F["Bot View"]
        C --> G["Quick Start View"]
    end
    
    subgraph "Knowledge Management"
        D --> H["SiderCard.vue"]
        D --> I["OptionList.vue"]
        I --> J["FileUploadDialog.vue"]
        I --> K["UrlUploadDialog.vue"]
        I --> L["ChunkViewDialog"]
        I --> M["TagsInput"]
    end
    
    subgraph "Chat Interface"
        E --> N["Chat.vue"]
        N --> O["HistoryChat.vue"]
        N --> P["ChatTextarea.vue"]
        N --> Q["ChatSettingDialog.vue"]
        N --> R["ChatInfoPanel.vue"]
        N --> S["HighLightMarkDown.vue"]
    end
    
    subgraph "Modals and Dialogs"
        T["DefaultModal.vue"]
        U["DeleteModal.vue"]
        V["CopyUrlDialog.vue"]
    end
    
    style B fill:#f0f0f0
    style I fill:#f0f0f0
    style N fill:#f0f0f0
```

Sources: 
- [front_end/src/components/Head.vue](front_end/src/components/Head.vue)
- [front_end/src/components/OptionList.vue](front_end/src/components/OptionList.vue)
- [front_end/src/components/Chat.vue](front_end/src/components/Chat.vue)

## State Management

QAnything's UI components are powered by Pinia stores that manage application state:

```mermaid
graph TD
    subgraph "UI Components"
        A["Chat.vue"]
        B["OptionList.vue"]
        C["FileUploadDialog.vue"]
        D["UrlUploadDialog.vue"]
        E["SiderCard.vue"]
    end
    
    subgraph "State Stores"
        F["useKnowledgeBase"]
        G["useKnowledgeModal"]
        H["useOptiionList"]
        I["useChat"]
        J["useChatSetting"]
        K["useHomeChat"]
        L["useChatSource"]
    end
    
    A --> I
    A --> J
    A --> K
    A --> L
    
    B --> F
    B --> H
    
    C --> F
    C --> G
    C --> H
    C --> J
    
    D --> G
    D --> F
    D --> J
    
    E --> F
```

Sources:
- [front_end/src/store/useKnowledgeBase.ts](front_end/src/store/useKnowledgeBase.ts)
- [front_end/src/store/useKnowledgeModal.ts](front_end/src/store/useKnowledgeModal.ts)
- [front_end/src/store/useOptiionList.ts](front_end/src/store/useOptiionList.ts)

### Key Store Functions

The main state stores provide the following functionalities:

| Store | Main Purpose | Key State Properties | Key Functions |
|-------|-------------|---------------------|---------------|
| `useKnowledgeBase` | Manages KB selection | `currentId`, `selectList`, `knowledgeBaseList` | `getList()`, `setCurrentId()` |
| `useKnowledgeModal` | Controls KB dialogs | `modalVisible`, `urlModalVisible`, `fileList` | `setModalVisible()`, `setUrlModalVisible()` |
| `useOptiionList` | Manages file listings | `dataSource`, `faqList`, `totalStatus` | `getDetails()`, `getFaqList()` |
| `useChat` | Controls chat UI | `showModal`, `showSettingModal` | - |
| `useChatSetting` | Stores chat config | `chatSettingFormActive` | - |

Sources:
- [front_end/src/components/Chat.vue:250-252](front_end/src/components/Chat.vue)
- [front_end/src/components/OptionList.vue:250-252](front_end/src/components/OptionList.vue)

## Knowledge Base Management Components

### Knowledge Base List (SiderCard.vue)

This component displays the available knowledge bases as selectable cards in a sidebar. Each card includes:
- Knowledge base name
- Selection state (for querying)
- Context menu with options to manage, rename, or delete

```mermaid
graph TD
    A["SiderCard.vue"] -->|Displays| B["Knowledge Base Cards"]
    B -->|Has Options| C["Manage"]
    B -->|Has Options| D["Rename"]
    B -->|Has Options| E["Delete"]
    
    F["useKnowledgeBase Store"] -->|Provides Data| A
    A -->|Updates| F
    
    A -->|Opens| G["DeleteModal.vue"]
    A -->|Calls| H["kbConfig API"]
```

Sources:
- [front_end/src/components/SiderCard.vue](front_end/src/components/SiderCard.vue)

### Option List (OptionList.vue)

Displays and manages the contents of a selected knowledge base:

```mermaid
graph TD
    A["OptionList.vue"] -->|Contains| B["File Table"]
    A -->|Contains| C["Upload Progress"]
    A -->|Contains| D["Actions Bar"]
    
    D -->|Action| E["Upload Files"]
    D -->|Action| F["Add URL"]
    D -->|Action| G["Clear All Files"]
    
    E -->|Opens| H["FileUploadDialog.vue"]
    F -->|Opens| I["UrlUploadDialog.vue"]
    
    B -->|Row Action| J["View File Chunks"]
    B -->|Row Action| K["Delete File"]
    B -->|Row Action| L["Add Tags"]
    
    J -->|Opens| M["ChunkViewDialog"]
```

The component has two main views controlled by the knowledge base type:
- Document Set view (navIndex = 0): Displays uploaded files
- QA Set view (navIndex = 1): Displays FAQ entries

Sources:
- [front_end/src/components/OptionList.vue](front_end/src/components/OptionList.vue)

### File Upload Dialog (FileUploadDialog.vue)

Provides a modal dialog for uploading files to a knowledge base:

```mermaid
graph TD
    A["FileUploadDialog.vue"] -->|Contains| B["Upload Area"]
    B -->|Accepts| C["File Input"]
    A -->|Submits To| D["upload_files API"]
    D -->|Returns| E["File Status"]
    
    A -->|Uses| F["useKnowledgeModal Store"]
    A -->|Uses| G["useKnowledgeBase Store"]
    A -->|Uses| H["useChatSetting Store"]
```

Key features:
- Supports drag and drop
- Validates file types against an allow list
- Enforces file size limits (30MB per document, 5MB per image)
- Shows upload status notifications
- Processes uploads in batch mode

Sources:
- [front_end/src/components/FileUploadDialog.vue](front_end/src/components/FileUploadDialog.vue)

### URL Upload Dialog (UrlUploadDialog.vue)

Provides a modal dialog for adding URLs to a knowledge base:

```mermaid
graph TD
    A["UrlUploadDialog.vue"] -->|Contains| B["UploadInput.vue"]
    B -->|Manages| C["URL Input List"]
    A -->|Submits To| D["uploadUrl API"]
    
    A -->|Uses| E["useKnowledgeModal Store"]
    A -->|Uses| F["useKnowledgeBase Store"]
    A -->|Uses| G["useChatSetting Store"]
```

Sources:
- [front_end/src/components/UrlUploadDialog.vue](front_end/src/components/UrlUploadDialog.vue)
- [front_end/src/components/UploadInput.vue](front_end/src/components/UploadInput.vue)

## Chat Interface Components

### Main Chat Component (Chat.vue)

The central chat interface enabling user interaction with QAnything:

```mermaid
graph TD
    A["Chat.vue"] -->|Contains| B["Chat History"]
    A -->|Contains| C["Input Area"]
    A -->|Contains| D["Stop Button"]
    
    B -->|Shows| E["User Messages"]
    B -->|Shows| F["AI Responses"]
    F -->|Contains| G["Source Documents"]
    F -->|Contains| H["Feedback Tools"]
    
    C -->|Contains| I["ChatTextarea"]
    C -->|Contains| J["Chat Actions"]
    
    J -->|Action| K["Share Chat"]
    J -->|Action| L["Download Chat"]
    J -->|Action| M["Clear Chat"]
    J -->|Action| N["Model Settings"]
    
    A -->|Opens| O["ChatSettingDialog"]
    A -->|Opens| P["DefaultModal"]
    A -->|Opens| Q["CopyUrlDialog"]
    
    A -->|API Call| R["local_doc_chat"]
```

Key features:
- Streaming response display with typewriter effect
- Source document display with expandable details
- Response feedback tools (like, dislike, copy)
- Options to regenerate responses
- Chat export as image
- Context-aware conversation (configurable context window)

Sources:
- [front_end/src/components/Chat.vue](front_end/src/components/Chat.vue)

### Chat Message Flow

The following sequence diagram illustrates the typical chat interaction flow:

```mermaid
sequenceDiagram
    participant User
    participant Chat as Chat.vue
    participant API as Local Doc Chat API
    participant LLM as Language Model
    
    User->>Chat: Enter question
    Chat->>Chat: Check knowledge base selection
    Chat->>Chat: Validate question
    Chat->>Chat: Add question to UI
    Chat->>API: POST /local_doc_qa/local_doc_chat
    
    API->>Chat: Open event stream
    Chat->>Chat: Add empty answer to UI
    Chat->>Chat: Start typewriter
    
    loop For each token
        API->>Chat: Send token
        Chat->>Chat: Update answer with token
        Chat->>Chat: Scroll to bottom
    end
    
    API->>Chat: Send source documents
    Chat->>Chat: Add sources to answer
    
    API->>Chat: Send token usage & timing
    Chat->>Chat: Add metadata to answer
    
    API->>Chat: Close stream
    Chat->>Chat: Display feedback tools
    Chat->>Chat: Update chat history
```

Sources:
- [front_end/src/components/Chat.vue:436-658](front_end/src/components/Chat.vue)

### Chat Input Component

The `ChatTextarea` component provides the input area for user questions with:
- Text area with auto-resize
- Tag/mention support (@tag)
- Send button
- Custom action slots for additional buttons

Sources:
- [front_end/src/components/Chat.vue:153-197](front_end/src/components/Chat.vue)

### Source Document Display

Sources cited by the AI response are displayed with:
- File name with click-to-view functionality
- Expandable content preview
- Relevance score
- Support for rendering various file types

Source document viewing supports multiple file formats:
```javascript
let supportSourceTypes = [
  'md', 'txt', 'pdf', 'jpg', 'png', 'jpeg', 'doc', 'docx',
  'xls', 'xlsx', 'ppt', 'pptx', 'jsonl', 'csv', 'eml'
];
```

Sources:
- [front_end/src/components/Chat.vue:796-812](front_end/src/components/Chat.vue)

## Modal and Dialog Components

QAnything uses several modal components for interactions:

### DefaultModal.vue

A general-purpose confirmation dialog used for operations like clearing chat history or downloading chat.

Sources:
- [front_end/src/components/DefaultModal.vue](front_end/src/components/DefaultModal.vue)

### DeleteModal.vue

A specialized confirmation dialog for deleting knowledge bases.

Sources:
- [front_end/src/components/DeleteModal.vue](front_end/src/components/DeleteModal.vue)

### Knowledge Base Dialogs

Dialogs for knowledge base operations:
- `AddKnowledgeDialog.vue` / `NewAddKnowledgeDialog.vue`: Creating new knowledge bases
- `FileUploadDialog.vue`: Uploading files
- `UrlUploadDialog.vue`: Adding URLs

Sources:
- [front_end/src/components/AddKnowledgeDialog.vue](front_end/src/components/AddKnowledgeDialog.vue)
- [front_end/src/components/NewAddKnowledgeDialog.vue](front_end/src/components/NewAddKnowledgeDialog.vue)

## Header Component (Head.vue)

The application header provides navigation between main sections:

```mermaid
graph LR
    A["Head.vue"] -->|Tab| B["Quick Start"]
    A -->|Tab| C["Knowledge Base"]
    A -->|Tab| D["Bots"]
    A -->|Tab| E["Statistics"]
    
    A -->|Contains| F["Language Toggle"]
    A -->|Contains| G["User Phone"]
    A -->|Contains| H["Contact Info"]
```

This component handles:
- Navigation between application sections
- Language switching (Chinese/English)
- User identification (phone number)
- Contact information display

Sources:
- [front_end/src/components/Head.vue](front_end/src/components/Head.vue)

## Default Page Components

### DefaultPage.vue

Displayed when no knowledge base exists, providing a starting point for users:

```mermaid
graph TD
    A["DefaultPage.vue"] -->|Contains| B["Title & Description"]
    A -->|Contains| C["UploadDom.vue"]
    C -->|Triggers| D["Knowledge Base Creation"]
    D -->|Opens| E["File Upload Dialog"]
```

Sources:
- [front_end/src/components/Defaultpage.vue](front_end/src/components/Defaultpage.vue)
- [front_end/src/components/UploadDom.vue](front_end/src/components/UploadDom.vue)

## State Flow for Knowledge Base Operations

The following diagram illustrates the typical flow of state during knowledge base operations:

```mermaid
graph TD
    A["SiderCard (select KB)"] -->|Sets| B["currentId in useKnowledgeBase"]
    B -->|Triggers| C["getDetails() in useOptiionList"]
    C -->|Updates| D["dataSource in useOptiionList"]
    D -->|Renders| E["File Table in OptionList"]
    
    F["Upload Button"] -->|Sets| G["modalVisible in useKnowledgeModal"]
    G -->|Opens| H["FileUploadDialog"]
    H -->|Uploads| I["Files via API"]
    I -->|Updates| J["dataSource"]
    J -->|Re-renders| E
```

Sources:
- [front_end/src/store/useKnowledgeBase.ts](front_end/src/store/useKnowledgeBase.ts)
- [front_end/src/store/useKnowledgeModal.ts](front_end/src/store/useKnowledgeModal.ts)
- [front_end/src/store/useOptiionList.ts](front_end/src/store/useOptiionList.ts)

## Responsive Design Considerations

The UI components incorporate responsive design patterns:

- Chat content scrolls independently with a fixed input area
- Knowledge base list has a compact sidebar view
- File tables use responsive columns with ellipsis for long text
- Modals are centered and have appropriate sizing for different screens

Sources:
- [front_end/src/components/Chat.vue:894-1144](front_end/src/components/Chat.vue)
- [front_end/src/components/OptionList.vue:722-1089](front_end/src/components/OptionList.vue)

## Internationalization Support

The UI supports both Chinese and English languages through the `useLanguage` store and `getLanguage()` utility:

```javascript
const common = getLanguage().common;
const { language } = storeToRefs(useLanguage());
```

Language-specific text is loaded at runtime based on the selected language.

Sources:
- [front_end/src/components/Head.vue:98-99](front_end/src/components/Head.vue)
- [front_end/src/components/FileUploadDialog.vue:116](front_end/src/components/FileUploadDialog.vue)

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/utils/custom_log.py](qanything_kernel/utils/custom_log.py)

</details>



This document describes the logging and monitoring system implemented in QAnything. It covers the logging architecture, log file organization, log rotation mechanism, and best practices for monitoring the QAnything system's operation. For information about system configuration options, see [Configuration Options](#6.2).

## Logging Architecture

QAnything implements a comprehensive logging system that captures information from different components of the application. The system uses Python's native `logging` module extended with concurrent log handling capabilities to ensure thread-safe logging in a multi-process environment.

```mermaid
graph TD
    subgraph "QAnything Application Components"
        QA["QA Server"]
        Debug["Debug Messages"]
        Rerank["Rerank Server"]
        Embed["Embedding Server"]
        Insert["Insert Files Server"]
    end

    subgraph "Logger Instances"
        QALogger["qa_logger"]
        DebugLogger["debug_logger"]
        RerankLogger["rerank_logger"]
        EmbedLogger["embed_logger"]
        InsertLogger["insert_logger"]
    end

    subgraph "Log Handlers"
        QAHandler["ConcurrentRotatingFileHandler\n(qa.log)"]
        DebugHandler["ConcurrentRotatingFileHandler\n(debug.log)"]
        RerankHandler["ConcurrentRotatingFileHandler\n(rerank.log)"]
        EmbedHandler["ConcurrentRotatingFileHandler\n(embed.log)"]
        InsertHandler["ConcurrentRotatingFileHandler\n(insert.log)"]
    end

    subgraph "Log Files"
        QAFiles["./logs/qa_logs/qa.log"]
        DebugFiles["./logs/debug_logs/debug.log"]
        RerankFiles["./logs/rerank_logs/rerank.log"]
        EmbedFiles["./logs/embed_logs/embed.log"]
        InsertFiles["./logs/insert_logs/insert.log"]
    end

    QA --> QALogger
    Debug --> DebugLogger
    Rerank --> RerankLogger
    Embed --> EmbedLogger
    Insert --> InsertLogger

    QALogger --> QAHandler
    DebugLogger --> DebugHandler
    RerankLogger --> RerankHandler
    EmbedLogger --> EmbedHandler
    InsertLogger --> InsertHandler

    QAHandler --> QAFiles
    DebugHandler --> DebugFiles
    RerankHandler --> RerankFiles
    EmbedHandler --> EmbedFiles
    InsertHandler --> InsertFiles
```

Sources: [qanything_kernel/utils/custom_log.py:50-122]()

## Log Types and Categories

QAnything maintains separate logs for different system components:

| Logger Name | Purpose | File Location | Format |
|-------------|---------|---------------|--------|
| `debug_logger` | General debug information | `./logs/debug_logs/debug.log` | Detailed format with timestamp, PID, process type, function name, and log level |
| `qa_logger` | Question-answering operations | `./logs/qa_logs/qa.log` | Simple format with timestamp and message |
| `rerank_logger` | Document reranking operations | `./logs/rerank_logs/rerank.log` | Simple format with timestamp and message |
| `embed_logger` | Document embedding operations | `./logs/embed_logs/embed.log` | Simple format with timestamp and message |
| `insert_logger` | Document insertion operations | `./logs/insert_logs/insert.log` | Detailed format with timestamp, PID, process type, function name, and log level |

Sources: [qanything_kernel/utils/custom_log.py:30-36](), [qanything_kernel/utils/custom_log.py:50-55]()

## Log File Configuration

### Log Directory Structure

The logging system automatically creates the following directory structure when the application starts:

```
./logs/
├── debug_logs/
│   └── debug.log
├── qa_logs/
│   └── qa.log
├── rerank_logs/
│   └── rerank.log
├── embed_logs/
│   └── embed.log
└── insert_logs/
    └── insert.log
```

Sources: [qanything_kernel/utils/custom_log.py:30-46]()

### Log Rotation

QAnything implements a custom log rotation mechanism using the `ConcurrentRotatingFileHandler` from the `concurrent_log_handler` package. The `CustomConcurrentRotatingFileHandler` class extends this functionality by adding timestamps to rotated log files.

```mermaid
sequenceDiagram
    participant App as "QAnything Application"
    participant Logger as "Logger Instance"
    participant Handler as "CustomConcurrentRotatingFileHandler"
    participant FS as "File System"
    
    App->>Logger: Log message
    Logger->>Handler: Process log message
    
    alt Log file size > 64MB
        Handler->>Handler: Generate timestamp
        Handler->>FS: Rename current log file with timestamp
        Handler->>FS: Create new log file
    end
    
    Handler->>FS: Write log message to current log file
```

Key aspects of log rotation:

- Each log file has a maximum size of 64MB
- The system keeps up to 256 backup files for each log
- When a log file reaches its size limit, it's renamed with a timestamp (format: `YYYYMMDD_HHMMSS`)
- The rotation timestamp ensures that logs aren't overwritten and can be easily sorted chronologically

Sources: [qanything_kernel/utils/custom_log.py:7-26](), [qanything_kernel/utils/custom_log.py:63-78]()

## Log Formats

QAnything uses two different log formats depending on the logger:

1. **Detailed format** (for `debug_logger` and `insert_logger`):
   ```
   %(asctime)s - [PID: %(process)d][{process_type}] - [Function: %(funcName)s] - %(levelname)s - %(message)s
   ```
   
   Example:
   ```
   2023-05-15 14:32:45,123 - [PID: 12345][MainProcess] - [Function: process_document] - INFO - Processing document: sample.pdf
   ```

2. **Simple format** (for `qa_logger`, `rerank_logger`, and `embed_logger`):
   ```
   %(asctime)s %(message)s
   ```
   
   Example:
   ```
   2023-05-15 14:32:45,123 Query: What is QAnything?
   ```

The detailed format includes process information that helps with debugging multi-process operations, especially in the Sanic server environment where both the main process and worker processes may be writing logs simultaneously.

Sources: [qanything_kernel/utils/custom_log.py:64-69](), [qanything_kernel/utils/custom_log.py:79-82]()

## Using the Logging System

To use the logging system in QAnything code, import the appropriate logger from the `custom_log` module:

```python
from qanything_kernel.utils.custom_log import debug_logger, qa_logger, rerank_logger, embed_logger, insert_logger
```

Then use the logger according to the component you're working with:

```python
# For general debugging
debug_logger.info("Processing file: %s", filename)
debug_logger.error("Error occurred: %s", error_message)

# For QA operations
qa_logger.info("Query: %s", query_text)
qa_logger.info("Response: %s", response_text)

# For document insertion
insert_logger.info("Inserting document: %s into knowledge base: %s", doc_id, kb_id)
```

The loggers are configured at the INFO level, so messages with severity INFO and above (WARNING, ERROR, CRITICAL) will be recorded.

## Monitoring QAnything

### Log Analysis

To effectively monitor QAnything, regularly check the log files in the `./logs/` directory. Here are some monitoring strategies:

1. **System Health Monitoring**:
   - Check `debug.log` for unexpected errors or warnings
   - Monitor log rotation frequency to identify potential high-load periods

2. **QA Performance Monitoring**:
   - Analyze `qa.log` to track query patterns and response times
   - Identify common questions that might benefit from optimization

3. **Component-specific Monitoring**:
   - Monitor `embed.log` to track document embedding operations
   - Check `insert.log` for document processing issues
   - Review `rerank.log` to ensure the reranking component is functioning properly

### Common Log Patterns

| Log File | Pattern to Monitor | Potential Issue |
|----------|-------------------|-----------------|
| debug.log | ERROR or WARNING entries | System errors requiring attention |
| qa.log | Slow response times | Performance issues in the QA pipeline |
| insert.log | Failed document insertions | Document processing errors |
| embed.log | Embedding generation errors | Issues with the embedding model |
| rerank.log | Reranking failures | Problems with the reranking component |

### External Monitoring Tools

While QAnything doesn't include built-in monitoring dashboards, you can use standard log monitoring tools to analyze and visualize log data:

- Use `tail -f ./logs/debug_logs/debug.log` to watch real-time log output
- Consider tools like ELK Stack (Elasticsearch, Logstash, Kibana) for advanced log aggregation and visualization
- For production deployments, consider forwarding logs to a centralized logging system

## Best Practices

1. **Regular Log Rotation Check**: Although automatic log rotation is configured, periodically verify that rotated logs aren't consuming excessive disk space.

2. **Backup Important Logs**: For production systems, consider backing up important logs before they're rotated.

3. **Log Level Usage**:
   - Use INFO for regular operational events
   - Use WARNING for concerning but non-critical issues
   - Use ERROR for failures that impact functionality
   - Use CRITICAL for system-wide failures

4. **Log Review Schedule**: Establish a regular schedule for reviewing logs to identify patterns and issues before they become critical.

Sources: [qanything_kernel/utils/custom_log.py]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [scripts/list_files.py](scripts/list_files.py)
- [scripts/new_knowledge_base.py](scripts/new_knowledge_base.py)
- [scripts/stream_chat.py](scripts/stream_chat.py)
- [scripts/upload_files.py](scripts/upload_files.py)
- [scripts/weixiaobao.jpg](scripts/weixiaobao.jpg)

</details>



This document provides technical guidelines for developers interested in contributing to the QAnything project. It covers the development environment setup, codebase structure, contribution workflow, and examples of API usage to help new contributors get started quickly.

For information about how to use QAnything as an end-user, please refer to the [System Architecture](#2) and [Deployment Guide](#6) pages.

## Development Environment Setup

### Prerequisites

To develop and contribute to QAnything, you need the following prerequisites:

| Component | Minimum Requirement | Notes |
|---|---|---|
| RAM Memory | >= 20GB | Required for running all services |
| Docker | >= 20.10.5 | For containerized development |
| Docker Compose | >= 2.23.3 | For multi-container orchestration |
| Git | Any recent version | For version control |

### Development Environment Architecture

```mermaid
flowchart TD
    subgraph "Development Environment"
        Dev["Developer Workstation"] --> Git["Git Repository"]
        Git --> DockerEnv["Docker Environment"]
        
        subgraph "Docker Environment"
            direction LR
            DockerCompose["docker-compose.yaml"]
            QAnyContainer["QAnything Container"]
            MilvusContainer["Milvus Container"]
            MySQLContainer["MySQL Container"]
            ElasticContainer["Elasticsearch Container"]
            MinIOContainer["MinIO Container"]
            
            DockerCompose --> QAnyContainer
            DockerCompose --> MilvusContainer
            DockerCompose --> MySQLContainer
            DockerCompose --> ElasticContainer
            DockerCompose --> MinIOContainer
        end
        
        DockerEnv --> ApiAccess["API Access (Port 8777)"]
        Dev --> ApiAccess
    end
```

Sources: [README.md:313-326](), [README.md:331-342]()

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/netease-youdao/QAnything.git
   ```

2. Navigate to the project directory:
   ```bash
   cd QAnything
   ```

3. Start the development environment:
   ```bash
   # For Linux
   docker compose -f docker-compose-linux.yaml up
   
   # For Mac
   docker compose -f docker-compose-mac.yaml up
   
   # For Windows
   docker compose -f docker-compose-win.yaml up
   ```

4. Access the API at `http://localhost:8777/api/`

Sources: [README.md:328-342]()

## Codebase Structure

QAnything's codebase is structured around a microservices architecture with several key components. The following diagram illustrates how these components interact:

```mermaid
flowchart TD
    subgraph "Code Components"
        direction TB
        
        subgraph "API Layer"
            ApiServer["API Server (Sanic)"]
            Handlers["API Handlers"]
            ApiServer --> Handlers
        end
        
        subgraph "Core Processing"
            LocalDocQA["LocalDocQA Core"]
            KBManager["KnowledgeBaseManager"]
            ParentRetriever["Parent Retriever"]
            
            LocalDocQA --> KBManager
            LocalDocQA --> ParentRetriever
        end
        
        subgraph "Document Processing"
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser"]
            OCRServer["OCR Service"]
        end
        
        subgraph "Storage Layer"
            MilvusClient["VectorStoreMilvusClient"]
            FaissClient["VectorStoreFaissClient"]
            ElasticClient["StoreElasticSearchClient"]
            MySQLDB["MySQL Database"]
        end
        
        subgraph "LLM Integration"
            LLMConnector["LLM Connector"]
            OpenAIAPI["OpenAI API"]
            LocalLLM["Local LLM (FastChat)"]
        end
        
        Handlers --> LocalDocQA
        LocalDocQA --> InsertServer
        LocalDocQA --> EmbedServer
        LocalDocQA --> RerankServer
        LocalDocQA --> LLMConnector
        
        KBManager --> MySQLDB
        ParentRetriever --> MilvusClient
        ParentRetriever --> FaissClient
        ParentRetriever --> ElasticClient
        
        LLMConnector --> OpenAIAPI
        LLMConnector --> LocalLLM
        
        InsertServer --> PDFServer
        InsertServer --> OCRServer
    end
```

Sources: [README.md:116-128]()

### Key Components

The QAnything system comprises the following key components:

| Component | Description | Role |
|-----------|-------------|------|
| API Server | Sanic-based HTTP server | Handles all REST API endpoints |
| LocalDocQA | Core processing module | Orchestrates document retrieval and LLM generation |
| KnowledgeBaseManager | Database interface | Manages knowledge base metadata |
| Insert Files Server | Document processor | Processes uploaded files |
| Embedding Server | Vector encoder | Generates embeddings for text chunks |
| Rerank Server | Relevance improver | Performs second-stage retrieval ranking |
| Vector Storage | Milvus/FAISS | Stores and retrieves vector embeddings |

## Contribution Workflow

The following diagram illustrates the typical contribution workflow for the QAnything project:

```mermaid
flowchart LR
    Issue["Create/Find Issue"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Feedback{"Feedback"}
    Feedback -->|"Changes Needed"| Develop
    Feedback -->|"Approved"| Merge["Merge PR"]
    Merge --> Closed["Close Issue"]
```

Sources: [README.md:88-97](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-100]()

### Bug Reporting

When reporting bugs, please use the bug report template provided in the repository. The template asks for:

1. Current behavior
2. Expected behavior
3. Environment details
4. Steps to reproduce
5. Logs and additional context

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:27-100]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test your changes
5. Submit a pull request
6. Respond to feedback and make necessary changes
7. Your PR will be merged once approved

## Client Scripts Examples

QAnything provides several example scripts that demonstrate how to interact with the API. These can be useful for development and testing purposes.

### Creating a Knowledge Base

```python
import requests
import json

url = "http://localhost:8777/api/local_doc_qa/new_knowledge_base"
headers = {
    "Content-Type": "application/json"
}
data = {
    "user_id": "zzp",
    "kb_name": "kb_test"
}

response = requests.post(url, headers=headers, data=json.dumps(data))
print(response.text)
```

Sources: [scripts/new_knowledge_base.py:1-17]()

### Uploading Files to a Knowledge Base

```python
import requests
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument
url = "http://localhost:8777/api/local_doc_qa/upload_files"
data = {
    "user_id": "zzp",
    "kb_id": kb_id
}

files = []
files.append(("files", open(sys.argv[2], "rb")))  # Pass file path as argument

response = requests.post(url, files=files, data=data)
print(response.text)
```

Sources: [scripts/upload_files.py:1-16]()

### Streaming Chat with Knowledge Base

```python
import json
import requests
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument

def stream_requests(data_raw):
    url = 'http://localhost:8777/api/local_doc_qa/local_doc_chat'
    response = requests.post(
        url,
        json=data_raw,
        timeout=60,
        stream=True
    )
    for line in response.iter_lines(decode_unicode=False, delimiter=b"\n\n"):
        if line:
            yield line

def test():
    data_raw = {
      "kb_ids": [kb_id],
      "question": "Your question here?",
      "user_id": "zzp",
      "streaming": True,
      "history": []
    }
    for i, chunk in enumerate(stream_requests(data_raw)):
        if chunk:
            chunkstr = chunk.decode("utf-8")[6:]
            chunkjs = json.loads(chunkstr)
            print(chunkjs)

if __name__ == '__main__':
    test()
```

Sources: [scripts/stream_chat.py:1-34]()

### Listing Files in a Knowledge Base

```python
import requests
import json
import sys

kb_id = sys.argv[1]  # Pass knowledge base ID as argument
url = "http://localhost:8777/api/local_doc_qa/list_files"
headers = {
    "Content-Type": "application/json"
}
data = {
    "user_id": "zzp",
    "kb_id": kb_id
}

response = requests.post(url, headers=headers, data=json.dumps(data))
print(response.text)
```

Sources: [scripts/list_files.py:1-19]()

## Detailed API Reference

QAnything provides a comprehensive API for interacting with the system. The full API reference is available in the API documentation. Here's a summary of the main API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/new_knowledge_base` | POST | Create a new knowledge base |
| `/api/local_doc_qa/upload_files` | POST | Upload files to a knowledge base |
| `/api/local_doc_qa/upload_weblink` | POST | Upload web pages to a knowledge base |
| `/api/local_doc_qa/list_knowledge_base` | POST | List all knowledge bases |
| `/api/local_doc_qa/list_files` | POST | List files in a knowledge base |
| `/api/local_doc_qa/local_doc_chat` | POST | Ask questions to a knowledge base |
| `/api/local_doc_qa/delete_files` | POST | Delete files from a knowledge base |
| `/api/local_doc_qa/delete_knowledge_base` | POST | Delete a knowledge base |

For detailed parameter requirements and response formats, refer to the [API Reference](#7) page.

Sources: [docs/API.md:1-107]()

## Testing and Debugging

### Log Files

When developing or troubleshooting QAnything, you can check the log files in the `logs/debug_logs` directory:

| Log File | Contents |
|----------|----------|
| `debug.log` | User request processing log |
| `sanic_api.log` | Backend service running log |
| `llm_embed_rerank_tritonserver.log` | LLM embedding and rerank service logs (single card) |
| `llm_tritonserver.log` | LLM tritonserver logs (multi-card) |
| `embed_rerank_tritonserver.log` | Embedding and rerank logs |
| `rerank_server.log` | Rerank service logs |
| `ocr_server.log` | OCR service logs |
| `npm_server.log` | Frontend service logs |
| `llm_server_entrypoint.log` | LLM intermediate server logs |
| `fastchat_logs/*.log` | FastChat service logs |

Sources: [README.md:357-379]()

### Common Issues and Solutions

During development, you might encounter some common issues. Here's how to address them:

1. **Memory Issues**: Many errors, including large model unresponsiveness or file upload failures, are due to insufficient memory. Try freeing memory or closing unnecessary services.

2. **Connection Errors with Ollama**: When using the Ollama local service, you might see "Connection error" messages. These happen because Ollama runs on 127.0.0.1:11434 by default, which isn't accessible from inside Docker containers.
   - Solution: Bind Ollama to 0.0.0.0:11434 or use host network mode.

3. **Poor QA Performance with Ollama**: Ollama has a default context length of 2048 tokens, which may result in information being truncated.
   - Solution: Create a custom model with increased context length.

Sources: [FAQ_zh.md:1-27]()

## Custom Integrations

For developers looking to create custom integrations with QAnything, the API provides all the necessary functionality. You can:

1. Create knowledge bases programmatically
2. Upload and manage documents
3. Ask questions and retrieve answers
4. Manage bots and FAQs

The QAnything API is designed to support both synchronous and streaming responses, making it suitable for a wide range of applications.

For more detailed information on custom integrations, refer to the [Custom Integrations](#10.2) page.

Sources: [docs/API.md:1-107]()

## Advanced Development

### Adding Support for New File Types

QAnything currently supports multiple file formats including PDF, Word, PPT, Excel, Markdown, Email, TXT, Images, CSV, and Web links. If you want to add support for additional file types, you would need to:

1. Create a new parser in the document processing pipeline
2. Register the new file extension in the upload handler
3. Implement the necessary conversion logic to extract text and metadata

### Customizing LLM Integration

QAnything supports both OpenAI API and other LLM services. If you want to integrate a different LLM:

1. Make sure it's compatible with the OpenAI API format
2. Configure the API base URL, API key, and model name in the frontend settings
3. For completely custom LLM integration, you may need to modify the LLM connector code

## Conclusion

This document provided an overview of how to develop and contribute to the QAnything project. By following the guidelines and examples presented here, you should be able to set up your development environment, understand the codebase structure, and make meaningful contributions to the project.

For any questions or issues, please refer to the project's GitHub issues page or join the community discussion forums.

---

# Page: Client Scripts

# Client Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/list_files.py](scripts/list_files.py)
- [scripts/new_knowledge_base.py](scripts/new_knowledge_base.py)
- [scripts/stream_chat.py](scripts/stream_chat.py)
- [scripts/upload_files.py](scripts/upload_files.py)
- [scripts/weixiaobao.jpg](scripts/weixiaobao.jpg)

</details>



## Purpose and Scope
This document covers the Python client scripts in the QAnything repository that demonstrate programmatic interaction with the QAnything API. These scripts provide reference implementations for creating knowledge bases, uploading documents, listing files, and conducting question-answering sessions. For information about developing custom integrations with QAnything, see [Custom Integrations](#10.2).

## Client Scripts Overview

```mermaid
graph TD
    subgraph "Client Scripts"
        NewKB["new_knowledge_base.py"]
        Upload["upload_files.py"]
        List["list_files.py"]
        Chat["stream_chat.py"]
    end
    
    subgraph "API Endpoints"
        NewKBEP["/api/local_doc_qa/new_knowledge_base"]
        UploadEP["/api/local_doc_qa/upload_files"]
        ListEP["/api/local_doc_qa/list_files"]
        ChatEP["/api/local_doc_qa/local_doc_chat"]
    end
    
    NewKB -->|"POST Request"| NewKBEP
    Upload -->|"POST Request"| UploadEP
    List -->|"POST Request"| ListEP
    Chat -->|"POST Request"| ChatEP
```

Sources:
- [scripts/new_knowledge_base.py]()
- [scripts/upload_files.py]()
- [scripts/list_files.py]()
- [scripts/stream_chat.py]()

## API Request Flow

```mermaid
sequenceDiagram
    participant Script as "Client Script"
    participant API as "API Endpoint"
    participant Handler as "APIHandler"
    participant LocalDocQA as "LocalDocQA"
    participant Storage as "Storage Systems"

    Script->>API: HTTP POST Request
    API->>Handler: Route Request
    
    alt new_knowledge_base.py
        Handler->>LocalDocQA: Create Knowledge Base
        LocalDocQA->>Storage: Store KB Metadata
        Storage-->>LocalDocQA: Return KB ID
        LocalDocQA-->>Handler: Return KB Info
    else upload_files.py
        Handler->>LocalDocQA: Upload Files
        LocalDocQA->>Storage: Store File & Metadata
        Storage-->>LocalDocQA: Return File IDs
        LocalDocQA-->>Handler: Return File Info
    else list_files.py
        Handler->>LocalDocQA: List Files
        LocalDocQA->>Storage: Query File Metadata
        Storage-->>LocalDocQA: Return File List
        LocalDocQA-->>Handler: Return File Info
    else stream_chat.py
        Handler->>LocalDocQA: Process Question
        LocalDocQA->>Storage: Retrieve Documents
        Storage-->>LocalDocQA: Return Relevant Docs
        LocalDocQA-->>Handler: Stream Response Chunks
    end
    
    Handler-->>API: Return Response
    API-->>Script: Return HTTP Response
```

Sources:
- [scripts/new_knowledge_base.py]()
- [scripts/upload_files.py]()
- [scripts/list_files.py]()
- [scripts/stream_chat.py]()

## Available Client Scripts

### new_knowledge_base.py

Creates a new knowledge base through the `/api/local_doc_qa/new_knowledge_base` endpoint.

**Implementation Details:**
- Makes a POST request to `http://0.0.0.0:8777/api/local_doc_qa/new_knowledge_base`
- Sends a JSON payload with `user_id` and `kb_name`
- Prints the response status code and text

**Usage:**
```bash
python scripts/new_knowledge_base.py
```

**Request Parameters:**
```
user_id: User identifier (hardcoded as "zzp")
kb_name: Knowledge base name (hardcoded as "kb_test")
```

Sources:
- [scripts/new_knowledge_base.py:1-16]()

### upload_files.py

Uploads files to a knowledge base through the `/api/local_doc_qa/upload_files` endpoint.

**Implementation Details:**
- Makes a POST request to `http://0.0.0.0:8777/api/local_doc_qa/upload_files`
- Sends a multipart form with `user_id`, `kb_id`, and file data
- Takes knowledge base ID and file path as command-line arguments
- Prints the response text

**Usage:**
```bash
python scripts/upload_files.py <kb_id> <file_path>
```

**Request Parameters:**
```
user_id: User identifier (hardcoded as "zzp")
kb_id: Knowledge base ID (provided as command-line argument)
files: File data (from file specified in command-line argument)
```

Sources:
- [scripts/upload_files.py:1-15]()

### list_files.py

Lists files in a knowledge base through the `/api/local_doc_qa/list_files` endpoint.

**Implementation Details:**
- Makes a POST request to `http://0.0.0.0:8777/api/local_doc_qa/list_files`
- Sends a JSON payload with `user_id` and `kb_id`
- Takes knowledge base ID as a command-line argument
- Prints the response status code and text

**Usage:**
```bash
python scripts/list_files.py <kb_id>
```

**Request Parameters:**
```
user_id: User identifier (hardcoded as "zzp")
kb_id: Knowledge base ID (provided as command-line argument)
```

Sources:
- [scripts/list_files.py:1-18]()

### stream_chat.py

Conducts a streaming chat with a knowledge base through the `/api/local_doc_qa/local_doc_chat` endpoint.

**Implementation Details:**
- Makes a streaming POST request to `http://0.0.0.0:8777/api/local_doc_qa/local_doc_chat`
- Sends a JSON payload with chat parameters
- Takes knowledge base ID as a command-line argument
- Processes streaming response chunks
- Prints each response chunk as it arrives

**Usage:**
```bash
python scripts/stream_chat.py <kb_id>
```

**Request Parameters:**
```
kb_ids: Array containing knowledge base ID (provided as command-line argument)
question: Question text (hardcoded as "韦小宝身份证号？")
user_id: User identifier (hardcoded as "zzp")
streaming: Boolean for enabling streaming mode (hardcoded as true)
history: Chat history (hardcoded as empty array)
```

**Streaming Processing:**
The script defines a `stream_requests` function that handles the streaming HTTP response, yielding each chunk as it arrives. The response chunks are then processed to extract and display the JSON content.

Sources:
- [scripts/stream_chat.py:1-33]()

## API Response Formats

### new_knowledge_base

```json
{
    "code": 200,
    "msg": "success",
    "data": {
        "kb_id": "kb_xxxx"
    }
}
```

### upload_files

```json
{
    "code": 200,
    "msg": "success",
    "data": {
        "file_ids": ["file_xxxx"]
    }
}
```

### list_files

```json
{
    "code": 200,
    "msg": "success",
    "data": {
        "files": [
            {
                "file_id": "file_xxxx",
                "file_name": "example.pdf",
                "status": "success"
            }
        ]
    }
}
```

### local_doc_chat (streaming)

Initial and intermediate chunks:
```json
{
    "answer": "部分回答",
    "docs": []
}
```

Final chunk:
```json
{
    "answer": "完整回答",
    "docs": [
        {
            "file_id": "file_xxxx",
            "file_name": "example.pdf",
            "content": "相关内容片段"
        }
    ]
}
```

## API Parameters Summary

| Script | Endpoint | Parameters | Command-Line Args |
|--------|----------|------------|------------------|
| new_knowledge_base.py | /api/local_doc_qa/new_knowledge_base | user_id, kb_name | None |
| upload_files.py | /api/local_doc_qa/upload_files | user_id, kb_id, files | kb_id, file_path |
| list_files.py | /api/local_doc_qa/list_files | user_id, kb_id | kb_id |
| stream_chat.py | /api/local_doc_qa/local_doc_chat | kb_ids, question, user_id, streaming, history | kb_id |

Sources:
- [scripts/new_knowledge_base.py]()
- [scripts/upload_files.py]()
- [scripts/list_files.py]()
- [scripts/stream_chat.py]()

## Client Script Integration

```mermaid
graph TD
    subgraph "Client Application"
        Scripts["Client Scripts"]
        CustomCode["Custom Application Code"]
    end
    
    subgraph "QAnything System"
        API["API Server (Sanic)"]
        LocalDocQA["LocalDocQA Core"]
        
        subgraph "Storage"
            MySQL[(MySQL DB)]
            Milvus[(Milvus Vector DB)]
            ES[(ElasticSearch)]
        end
    end
    
    Scripts -->|"HTTP Requests"| API
    CustomCode -->|"Based on Client Scripts"| API
    API --> LocalDocQA
    LocalDocQA --> MySQL
    LocalDocQA --> Milvus
    LocalDocQA --> ES
```

Sources:
- [scripts/new_knowledge_base.py]()
- [scripts/upload_files.py]()
- [scripts/list_files.py]()
- [scripts/stream_chat.py]()

These client scripts serve as reference implementations for interacting with the QAnything API. Developers can use these scripts as templates to build more complex applications that leverage QAnything's knowledge base management and question answering capabilities.

---

# Page: Custom Integrations

# Custom Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/API.md](docs/API.md)
- [docs/images/business.jpeg](docs/images/business.jpeg)
- [docs/images/qrcode_for_qanything.jpg](docs/images/qrcode_for_qanything.jpg)
- [qanything_kernel/configs/model_config.py](qanything_kernel/configs/model_config.py)
- [qanything_kernel/connector/database/mysql/mysql_client.py](qanything_kernel/connector/database/mysql/mysql_client.py)
- [qanything_kernel/core/local_doc_qa.py](qanything_kernel/core/local_doc_qa.py)
- [qanything_kernel/core/local_file.py](qanything_kernel/core/local_file.py)
- [qanything_kernel/qanything_server/handler.py](qanything_kernel/qanything_server/handler.py)
- [qanything_kernel/qanything_server/sanic_api.py](qanything_kernel/qanything_server/sanic_api.py)
- [qanything_kernel/utils/general_utils.py](qanything_kernel/utils/general_utils.py)
- [requirements.txt](requirements.txt)

</details>



This document describes how to integrate QAnything with external systems and services. It covers API-based integrations, LLM provider connections, and embedding/reranking model customizations. This page focuses on developer-oriented integration scenarios; for information about using the client scripts, see [Client Scripts](#10.1).

## Integration Overview

QAnything provides multiple integration points that allow developers to incorporate its functionality into their applications or extend its capabilities using external services.

```mermaid
flowchart TD
    subgraph "External Applications"
        WebApp["Web Application"]
        MobileApp["Mobile Application"]
        CustomTools["Custom Tools"]
    end

    subgraph "QAnything System"
        API["REST API Endpoints"]
        LLMConnector["LLM Connector"]
        EmbeddingService["Embedding Service"]
        RerankService["Reranking Service"]
    end

    subgraph "External Services"
        OpenAIAPI["OpenAI API"]
        OllamaLLM["Ollama"]
        CustomLLM["Custom LLM Service"]
        CustomEmbedding["Custom Embedding Models"]
    end

    WebApp --> |"HTTP Requests"| API
    MobileApp --> |"HTTP Requests"| API
    CustomTools --> |"HTTP Requests"| API
    
    API --> |"Forwards requests"| LLMConnector
    LLMConnector --> |"API calls"| OpenAIAPI
    LLMConnector --> |"API calls"| OllamaLLM
    LLMConnector --> |"API calls"| CustomLLM
    
    API --> |"Uses"| EmbeddingService
    API --> |"Uses"| RerankService
    
    EmbeddingService -.-> |"Can be replaced with"| CustomEmbedding
    
    style API fill:#f9f,stroke:#333,stroke-width:1px
    style LLMConnector fill:#f9f,stroke:#333,stroke-width:1px
```

Sources:
- [qanything_kernel/qanything_server/handler.py]()
- [qanything_kernel/qanything_server/sanic_api.py]()
- [qanything_kernel/core/local_doc_qa.py]()
- [README.md]()

## API Integration

QAnything exposes a comprehensive REST API that enables external applications to interact with all its core functionalities. The API is built using the Sanic framework and all endpoints are available under the base URL: `http://{your_host}:8777/api/`.

### Key API Endpoints

The following table summarizes the main API endpoints available for integration:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/local_doc_qa/new_knowledge_base` | POST | Create a new knowledge base |
| `/api/local_doc_qa/upload_files` | POST | Upload files to a knowledge base |
| `/api/local_doc_qa/upload_weblink` | POST | Add web content to a knowledge base |
| `/api/local_doc_qa/local_doc_chat` | POST | Ask questions and get answers |
| `/api/local_doc_qa/list_knowledge_base` | POST | List available knowledge bases |
| `/api/local_doc_qa/list_files` | POST | List files in a knowledge base |
| `/api/local_doc_qa/delete_files` | POST | Delete files from a knowledge base |
| `/api/local_doc_qa/delete_knowledge_base` | POST | Delete a knowledge base |
| `/api/local_doc_qa/upload_faqs` | POST | Upload FAQ data |
| `/api/local_doc_qa/new_bot` | POST | Create a custom bot |

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:73-100]()
- [docs/API.md]()

### Authentication

QAnything uses a simple user identification system where most API calls require a `user_id` parameter. This ID must start with a letter and can only contain letters, numbers, and underscores.

```mermaid
sequenceDiagram
    participant Client
    participant API as "QAnything API"
    participant Auth as "User Validation"
    participant Service as "Core Service"
    
    Client->>API: POST /api/endpoint with user_id
    API->>Auth: check_user_id_and_user_info(user_id, user_info)
    
    alt Valid user_id
        Auth->>API: Valid (True, "success")
        API->>Service: Process request
        Service->>API: Response
        API->>Client: 200 Success response
    else Invalid user_id
        Auth->>API: Invalid (False, error_message)
        API->>Client: Error response (code: 2001)
    end
```

Sources:
- [qanything_kernel/qanything_server/handler.py:63-94]()
- [qanything_kernel/utils/general_utils.py:362-373]()

### Client Integration Example

Here's an example of how to integrate with the QAnything API from a Python client:

```python
import requests
import json

# Base URL for the API
base_url = "http://your-qanything-host:8777/api"

# Create a knowledge base
def create_knowledge_base(user_id, kb_name):
    url = f"{base_url}/local_doc_qa/new_knowledge_base"
    payload = {
        "user_id": user_id,
        "kb_name": kb_name
    }
    response = requests.post(url, json=payload)
    return response.json()

# Upload a file
def upload_file(user_id, kb_id, file_path):
    url = f"{base_url}/local_doc_qa/upload_files"
    data = {
        "user_id": user_id,
        "kb_id": kb_id
    }
    files = [("files", open(file_path, "rb"))]
    response = requests.post(url, files=files, data=data)
    return response.json()

# Ask a question
def ask_question(user_id, kb_ids, question, model="gpt-3.5-turbo", api_base="http://localhost:8000/v1", api_key="ollama"):
    url = f"{base_url}/local_doc_qa/local_doc_chat"
    payload = {
        "user_id": user_id,
        "kb_ids": kb_ids,
        "question": question,
        "model": model,
        "api_base": api_base,
        "api_key": api_key
    }
    response = requests.post(url, json=payload)
    return response.json()
```

Sources:
- [docs/API.md:133-149]()
- [docs/API.md:183-205]()
- [qanything_kernel/qanything_server/handler.py:644-786]()

## LLM Integration

QAnything is designed to work with various Large Language Models (LLMs) through an API-compatible interface. The system supports both commercial APIs like OpenAI and open-source models through services like Ollama.

### LLM Connection Architecture

```mermaid
flowchart TD
    subgraph "QAnything System"
        LocalDocQA["LocalDocQA Core"]
        OpenAILLM["OpenAILLM Connector"]
    end
    
    subgraph "LLM Services"
        OpenAI["OpenAI API"]
        Ollama["Ollama Service"]
        DashScope["DashScope API"]
        CustomLLM["Custom OpenAI-Compatible API"]
    end
    
    LocalDocQA --> |"Creates"| OpenAILLM
    OpenAILLM --> |"Connect based on API config"| LLMService
    
    LLMService{{"LLM Service"}}
    LLMService --> OpenAI
    LLMService --> Ollama
    LLMService --> DashScope
    LLMService --> CustomLLM
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:373-417]()
- [qanything_kernel/core/local_doc_qa.py:418-786]()
- [README.md:170-171]()

### Configuring LLM Providers

QAnything allows you to integrate with different LLM providers by configuring the following parameters in the API call:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `model` | Model name to use | `"gpt-4o-mini"` |
| `api_base` | Base URL for the LLM service | `"https://api.openai.com/v1"` |
| `api_key` | API key for authentication | `"sk-..."` |
| `temperature` | Sampling temperature | `0.5` |
| `top_p` | Nucleus sampling parameter | `0.99` |
| `max_token` | Maximum tokens to generate | `512` |

For local LLM services like Ollama, you would typically use:
- `api_base`: `"http://localhost:11434/v1"`
- `api_key`: `"ollama"`

Sources:
- [qanything_kernel/qanything_server/handler.py:685-700]()
- [qanything_kernel/core/local_doc_qa.py:418-462]()
- [FAQ_zh.md:6-16]()

### Adding Custom LLM Services

To integrate QAnything with a custom LLM service, you need to ensure that your service provides an OpenAI-compatible API. This means it should:

1. Accept requests in OpenAI's API format
2. Return responses in OpenAI's response format

The entry point for LLM integration is the `OpenAILLM` class which handles the connection to LLM services. QAnything will automatically route requests to the configured API endpoint.

For offline use, it's recommended to set up a local LLM service with Ollama or a similar tool that provides an OpenAI-compatible API interface.

Sources:
- [qanything_kernel/core/local_doc_qa.py:423]()
- [README.md:393-448]()
- [FAQ_zh.md:15-27]()

## Embedding and Reranking Integration

QAnything uses a two-stage retrieval system with embedding-based vector search followed by reranking. The system uses BCEmbedding models by default but can be integrated with alternative embedding and reranking services.

```mermaid
flowchart TD
    subgraph "QAnything Retrieval System"
        Retriever["ParentRetriever"]
        EmbeddingClient["YouDaoEmbeddings"]
        RerankClient["YouDaoRerank"]
        VectorDB["VectorStoreMilvusClient"]
        ElasticSearch["StoreElasticSearchClient"]
    end
    
    subgraph "Document Flow"
        Query["User Query"]
        Docs1["Retrieved Documents (Stage 1)"]
        Docs2["Reranked Documents (Stage 2)"]
    end
    
    Query --> |"Embedding"| EmbeddingClient
    EmbeddingClient --> |"Vector"| Retriever
    Retriever --> |"Search"| VectorDB
    Retriever --> |"Optional search"| ElasticSearch
    VectorDB --> |"Results"| Docs1
    ElasticSearch --> |"Results"| Docs1
    
    Docs1 --> |"Rerank"| RerankClient
    RerankClient --> Docs2
    
    style Retriever fill:#f9f,stroke:#333,stroke-width:1px
    style EmbeddingClient fill:#f9f,stroke:#333,stroke-width:1px
    style RerankClient fill:#f9f,stroke:#333,stroke-width:1px
```

Sources:
- [qanything_kernel/core/local_doc_qa.py:69-75]()
- [qanything_kernel/core/local_doc_qa.py:111-139]()
- [qanything_kernel/core/local_doc_qa.py:523-553]()
- [README.md:131-172]()

### BCEmbedding Integration

QAnything uses BCEmbedding models for document embedding and reranking. These models provide strong bilingual and cross-lingual capabilities for Chinese and English content. 

You can configure the embedding and reranking services by modifying the settings in `model_config.py`:

```python
# Embedding service configuration
LOCAL_EMBED_SERVICE_URL = "localhost:9001"
LOCAL_EMBED_MODEL_NAME = 'embed'
LOCAL_EMBED_MAX_LENGTH = 512

# Reranking service configuration
LOCAL_RERANK_SERVICE_URL = "localhost:8001"
LOCAL_RERANK_MODEL_NAME = 'rerank'
LOCAL_RERANK_MAX_LENGTH = 512
```

Sources:
- [qanything_kernel/configs/model_config.py:188-206]()
- [README.md:136-172]()

### Custom Embedding Services

QAnything supports integration with custom embedding services through HTTP endpoints. The embedding and reranking services are designed as independent components that can be replaced with custom implementations.

To integrate a custom embedding service:

1. Ensure your service provides compatible embeddings (high-dimensional vectors)
2. Modify the service URL in the configuration
3. Implement the required API endpoints for embedding texts and documents

For reranking services:

1. Your service should accept a query and a list of documents
2. It should return documents with updated relevance scores
3. Configure the service URL in the configuration

Sources:
- [qanything_kernel/connector/embedding/embedding_for_online_client.py]()
- [qanything_kernel/connector/rerank/rerank_for_online_client.py]()
- [README.md:228-229]()

## System Integration Architecture

This diagram shows how different components interact in the QAnything system and possible integration points:

```mermaid
flowchart TD
    Client["External Client"] -->|"HTTP API"| SanicServer["Sanic API Server (sanic_api.py)"]
    SanicServer -->|"Routes requests"| Handler["Request Handler (handler.py)"]
    Handler -->|"Core operations"| LocalDocQA["LocalDocQA"]
    
    subgraph "Integration Points"
        API["REST API"]
        LLMIntegration["LLM Integration"]
        EmbeddingIntegration["Embedding Service"]
        RerankIntegration["Rerank Service"]
        DatabaseIntegration["Database Connection"]
    end
    
    Handler --- API
    LocalDocQA --- LLMIntegration
    LocalDocQA --- EmbeddingIntegration
    LocalDocQA --- RerankIntegration
    LocalDocQA --- DatabaseIntegration
    
    LLMIntegration -->|"OpenAI format"| ExternalLLM["External LLM Service"]
    EmbeddingIntegration -->|"Vector embeddings"| ExternalEmbedding["Custom Embedding Service"]
    RerankIntegration -->|"Document reranking"| ExternalRerank["Custom Rerank Service"]
    DatabaseIntegration -->|"Data storage"| ExternalDB["Alternative Database"]
    
    style API fill:#f9f,stroke:#333,stroke-width:1px
    style LLMIntegration fill:#f9f,stroke:#333,stroke-width:1px
    style EmbeddingIntegration fill:#f9f,stroke:#333,stroke-width:1px
    style RerankIntegration fill:#f9f,stroke:#333,stroke-width:1px
```

Sources:
- [qanything_kernel/qanything_server/sanic_api.py:39-103]()
- [qanything_kernel/qanything_server/handler.py]()
- [qanything_kernel/core/local_doc_qa.py:35-75]()
- [README.md:125-129]()

## Custom Bot Integration

QAnything supports creating custom bots that can be configured with specific knowledge bases, prompts, and LLM settings. This allows you to create specialized Q&A interfaces for different domains or use cases.

### Bot Configuration Parameters

When creating a custom bot, you can specify the following parameters:

| Parameter | Description |
|-----------|-------------|
| `bot_name` | Name of the bot |
| `description` | Description of the bot's functionality |
| `prompt_setting` | Custom prompt template for the bot |
| `welcome_message` | Initial message displayed to users |
| `kb_ids_str` | Comma-separated knowledge base IDs |
| `llm_setting` | JSON configuration for the LLM settings |

The `llm_setting` parameter allows you to configure LLM-specific options like:
- `model`: The LLM model to use
- `api_base`: The API endpoint for the LLM service
- `api_key`: Authentication key
- `temperature`: Generation temperature
- `top_p`: Nucleus sampling parameter
- `rerank`: Whether to use reranking
- `hybrid_search`: Whether to use hybrid search (vector + keyword)

Sources:
- [qanything_kernel/qanything_server/handler.py:657-683]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:236-253]()
- [qanything_kernel/configs/model_config.py:227-234]()

### Bot Integration Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Server"
    participant BotManager as "Bot Management"
    participant QA as "LocalDocQA"
    participant LLM as "LLM Service"
    
    Client->>API: Create bot with config
    API->>BotManager: Store bot configuration
    BotManager->>API: Return bot_id
    API->>Client: Bot created
    
    Client->>API: Query bot with bot_id
    API->>BotManager: Retrieve bot configuration
    BotManager->>API: Return knowledge bases, prompts, LLM settings
    API->>QA: Query with bot settings
    QA->>LLM: Generate answer with custom prompt
    LLM->>QA: Return response
    QA->>API: Format response
    API->>Client: Return answer
```

Sources:
- [qanything_kernel/qanything_server/handler.py:644-716]()
- [qanything_kernel/connector/database/mysql/mysql_client.py:1232-1319]()
- [README.md:219-221]()

## Troubleshooting Integration Issues

When implementing custom integrations with QAnything, you may encounter various issues. Here are common problems and solutions:

### LLM Connection Issues

If you're having trouble connecting to a custom LLM service:

1. Ensure the LLM service provides an OpenAI-compatible API
2. Verify the API base URL is correctly formatted and includes the version path (e.g., `/v1`)
3. For local Ollama, make sure it's binding to `0.0.0.0` instead of just `localhost`
4. Check that the service is accessible from the QAnything container

For Ollama-specific integration issues, you may need to increase the context window by creating a custom model:

```bash
ollama pull base_model
ollama show --modelfile base_model > Modelfile
# Add: PARAMETER num_ctx 32000
ollama create -f Modelfile custom_model_name
```

Sources:
- [FAQ_zh.md:6-27]()

### Embedding Service Issues

If you're having problems with custom embedding services:

1. Check that the service is running and accessible
2. Verify the embedding dimensions match expectations
3. Ensure the service can handle the volume of requests

Sources:
- [qanything_kernel/configs/model_config.py:200-206]()

## Summary

QAnything provides several integration points for extending and customizing its functionality:

1. **API Integration**: Connect external applications to QAnything using its comprehensive REST API
2. **LLM Integration**: Use different LLM providers by configuring the API connection parameters
3. **Embedding and Reranking**: Customize the embedding and reranking services for specialized needs
4. **Custom Bots**: Create specialized question-answering interfaces with custom knowledge bases and settings

These integration capabilities make QAnything a flexible platform that can be adapted to various use cases and environments, from local development to production deployments.

Sources:
- [README.md]()
- [qanything_kernel/qanything_server/handler.py]()
- [qanything_kernel/core/local_doc_qa.py]()
- [docs/API.md]()