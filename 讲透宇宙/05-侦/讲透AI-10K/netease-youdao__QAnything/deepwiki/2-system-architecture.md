<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 2 System Architecture · fetched 2026-11-19 -->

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

