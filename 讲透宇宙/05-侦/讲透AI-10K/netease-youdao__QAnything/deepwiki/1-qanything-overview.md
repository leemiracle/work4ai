<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 1 QAnything Overview · fetched 2026-11-19 -->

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

