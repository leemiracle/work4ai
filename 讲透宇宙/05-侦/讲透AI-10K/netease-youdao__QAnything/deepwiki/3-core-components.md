<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 3 Core Components · fetched 2026-11-19 -->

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

