# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



llmware is an enterprise-grade LLM development framework designed for building production RAG (Retrieval Augmented Generation) and agent-based applications. It provides a unified interface for document ingestion, knowledge management, model orchestration, and multi-step agent workflows, with support for both local and cloud-based deployments.

The framework consists of two core pipelines: a **Knowledge Ingestion Pipeline** that transforms documents into searchable, embedded content, and a **Model Prompting Pipeline** that provides access to 150+ models including specialized small models optimized for enterprise use cases. For information about specific model families, see [BLING Models](#4.1), [DRAGON Models](#4.2), and [SLIM Models](#4.3). For deployment patterns and infrastructure considerations, see [Deployment Patterns](#7.3).

## Core Architecture

llmware's architecture is built around two interconnected pipelines that handle the complete lifecycle from document ingestion to LLM-powered insights.

### Knowledge Ingestion and Model Prompting Pipelines

```mermaid
graph TB
    subgraph "Knowledge Ingestion Pipeline"
        Documents["Documents<br/>PDF, DOCX, TXT, etc."] --> Parser["Parser<br/>llmware.parsers.Parser"]
        Parser --> Library["Library<br/>llmware.library.Library"]
        Library --> TextDB[("Text Collection DB<br/>MongoDB/Postgres/SQLite")]
        Library --> EmbeddingHandler["EmbeddingHandler<br/>llmware.embeddings.EmbeddingHandler"]
        EmbeddingHandler --> VectorDB[("Vector Databases<br/>Milvus/ChromaDB/etc.")]
    end
    
    subgraph "Model Prompting Pipeline"
        ModelCatalog["ModelCatalog<br/>llmware.models.ModelCatalog"] --> Models{"Model Types"}
        Models --> GGUF["GGUFGenerativeModel<br/>Local CPU/GPU"]
        Models --> HF["HFGenerativeModel<br/>Transformers"]
        Models --> API["APIModel<br/>OpenAI/Anthropic"]
        Models --> SLIM["SLIM Models<br/>Function Calling"]
    end
    
    subgraph "Retrieval & Orchestration"
        Query["Query<br/>llmware.retrieval.Query"]
        Prompt["Prompt<br/>llmware.prompts.Prompt"]
        LLMfx["LLMfx<br/>Agent Orchestration"]
        
        TextDB --> Query
        VectorDB --> Query
        Query --> Prompt
        Models --> Prompt
        SLIM --> LLMfx
    end
    
    subgraph "Configuration"
        LLMWareConfig["LLMWareConfig<br/>llmware.configs.LLMWareConfig"]
        LLMWareConfig --> TextDB
        LLMWareConfig --> VectorDB
    end
```

**Sources**: [README.md:24-35](), [llmware/library.py:41-50](), [llmware/models.py:489-493](), [llmware/parsers.py:63-74](), [llmware/embeddings.py:84-102](), [llmware/retrieval.py:45-116](), [llmware/prompts.py:46-103](), [llmware/configs.py:66-115]()

The Knowledge Ingestion Pipeline processes unstructured documents through the `Parser` class, which converts various file formats into indexed text chunks stored via the `Library` class. The `EmbeddingHandler` generates vector representations that are stored in configurable vector databases. The Model Prompting Pipeline provides access to diverse model types through the `ModelCatalog`, enabling both local inference and API-based models.

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant EmbeddingHandler
    participant ModelCatalog
    participant Query
    participant Prompt
    
    Note over User,Prompt: Document Ingestion
    User->>Library: create_new_library()
    User->>Library: add_files()
    Library->>Parser: ingest()
    Parser-->>Library: parsed blocks
    Library->>EmbeddingHandler: install_new_embedding()
    EmbeddingHandler-->>Library: vector embeddings
    
    Note over User,Prompt: Model Loading
    User->>ModelCatalog: load_model()
    ModelCatalog-->>User: model instance
    
    Note over User,Prompt: Query & Generation
    User->>Query: semantic_query()
    Query-->>User: relevant blocks
    User->>Prompt: add_source_query_results()
    User->>Prompt: prompt_with_source()
    Prompt-->>User: LLM response + sources
```

**Sources**: [llmware/library.py:112-147](), [llmware/library.py:522-544](), [llmware/library.py:607-627](), [llmware/embeddings.py:110-133](), [llmware/models.py:827-840](), [llmware/retrieval.py:330-370](), [llmware/prompts.py:580-620]()

This sequence demonstrates the typical workflow where the `Library.create_new_library()` method initializes a new document collection, `Library.add_files()` processes documents through the parser, and `EmbeddingHandler.install_new_embedding()` creates vector representations. The `ModelCatalog.load_model()` method provides access to models, while `Query.semantic_query()` and `Prompt.prompt_with_source()` enable retrieval-augmented generation.

## Core Components

llmware's functionality is organized into specialized classes that handle distinct aspects of the LLM application lifecycle.

### Primary Classes and Responsibilities

| Component | Class | Primary Methods | Purpose |
|-----------|-------|-----------------|---------|
| **Document Management** | `Library` | `create_new_library()`, `add_files()`, `get_library_card()` | Organize and index document collections |
| **Model Access** | `ModelCatalog` | `load_model()`, `list_all_models()`, `register_new_model_card()` | Unified model registry and loading |
| **Document Processing** | `Parser` | `ingest()`, `parse_one()` | Convert files to indexed text chunks |
| **Vector Operations** | `EmbeddingHandler` | `create_new_embedding()`, `search_index()` | Generate and search vector embeddings |
| **Information Retrieval** | `Query` | `semantic_query()`, `text_query()`, `hybrid_query()` | Execute search across text and vector stores |
| **LLM Interaction** | `Prompt` | `prompt_with_source()`, `add_source_query_results()` | Context integration and inference execution |

**Sources**: [llmware/library.py:52-98](), [llmware/models.py:495-527](), [llmware/parsers.py:65-112](), [llmware/embeddings.py:104-159](), [llmware/retrieval.py:118-163](), [llmware/prompts.py:105-166]()

### Storage and Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        LLMWareConfig["LLMWareConfig"]
        LLMWareConfig --> ActiveDB["get_active_db()"]
        LLMWareConfig --> VectorDB["get_vector_db()"]
    end
    
    subgraph "Text Collection Databases"
        ActiveDB --> MongoDB[("MongoDB<br/>MongoRetrieval")]
        ActiveDB --> PostgreSQL[("PostgreSQL<br/>PGRetrieval")]
        ActiveDB --> SQLite[("SQLite<br/>SQLiteRetrieval")]
    end
    
    subgraph "Vector Databases"
        VectorDB --> Milvus[("Milvus<br/>EmbeddingMilvus")]
        VectorDB --> ChromaDB[("ChromaDB<br/>EmbeddingChromaDB")]
        VectorDB --> FAISS[("FAISS<br/>EmbeddingFAISS")]
        VectorDB --> PGVector[("PGVector<br/>EmbeddingPGVector")]
    end
    
    subgraph "Access Layer"
        CollectionRetrieval["CollectionRetrieval<br/>llmware.resources"]
        CollectionWriter["CollectionWriter<br/>llmware.resources"]
        EmbeddingHandler2["EmbeddingHandler<br/>llmware.embeddings"]
        
        CollectionRetrieval --> MongoDB
        CollectionRetrieval --> PostgreSQL
        CollectionRetrieval --> SQLite
        
        EmbeddingHandler2 --> Milvus
        EmbeddingHandler2 --> ChromaDB
        EmbeddingHandler2 --> FAISS
        EmbeddingHandler2 --> PGVector
    end
```

**Sources**: [llmware/configs.py:208-240](), [llmware/resources.py:73-108](), [llmware/resources.py:197-223](), [llmware/embeddings.py:161-182](), [llmware/embeddings.py:351-375]()

The storage architecture uses the `LLMWareConfig` class to manage database selections, with `CollectionRetrieval` and `CollectionWriter` providing unified access to text collection databases, while `EmbeddingHandler` manages vector database operations. The configuration supports flexible combinations, such as SQLite with ChromaDB for development or PostgreSQL with Milvus for production.

## Model Ecosystem

llmware provides access to over 150 models through a unified `ModelCatalog` interface, supporting both local inference and cloud APIs.

### Model Registry and Loading System

```mermaid
graph TD
    subgraph "Model Registration"
        GlobalCatalog["global_model_repo_catalog_list<br/>llmware.model_configs"]
        ModelRegistry["_ModelRegistry<br/>llmware.models"]
        GlobalCatalog --> ModelRegistry
    end
    
    subgraph "Model Categories"
        ModelRegistry --> Generative["Generative Models"]
        ModelRegistry --> Embedding["Embedding Models"]
        ModelRegistry --> Function["Function Calling"]
        
        Generative --> BLING["BLING<br/>bling-phi-3-gguf"]
        Generative --> DRAGON["DRAGON<br/>dragon-mistral-7b"]
        Generative --> API["API Models<br/>gpt-4, claude-3"]
        
        Embedding --> SentenceTransformers["Sentence Transformers<br/>all-MiniLM-L6-v2"]
        Embedding --> IndustryBERT["Industry BERT<br/>industry-bert-contracts"]
        
        Function --> SLIM["SLIM Tools<br/>slim-sentiment-tool"]
    end
    
    subgraph "Model Loading"
        ModelCatalog2["ModelCatalog"]
        LoadModel["load_model()"]
        ModelCatalog2 --> LoadModel
        LoadModel --> GGUFGenerativeModel["GGUFGenerativeModel"]
        LoadModel --> HFGenerativeModel["HFGenerativeModel"]
        LoadModel --> OpenAIGenModel["OpenAIGenModel"]
        LoadModel --> HFEmbeddingModel["HFEmbeddingModel"]
    end
```

**Sources**: [llmware/model_configs.py:25-100](), [llmware/models.py:68-151](), [llmware/models.py:827-875](), [llmware/models.py:1200-1250]()

The model ecosystem centers on the `_ModelRegistry` class which maintains the `global_model_repo_catalog_list`, a comprehensive catalog of model configurations. The `ModelCatalog.load_model()` method dynamically instantiates the appropriate model class based on the `model_family` attribute in each model's registration.

### Model Types and Execution Environments

| Model Family | Class | Execution | Use Cases |
|--------------|-------|-----------|-----------|
| **GGUF Models** | `GGUFGenerativeModel` | Local CPU/GPU | Fast inference, privacy-focused |
| **Hugging Face** | `HFGenerativeModel` | Local GPU | Research models, fine-tuning |
| **API Models** | `OpenAIGenModel`, `ClaudeModel` | Remote API | Production scale, latest capabilities |
| **SLIM Tools** | Function calling models | Local CPU | Structured extraction, classification |
| **Embeddings** | `HFEmbeddingModel` | Local CPU/GPU | Semantic search, RAG |

**Sources**: [llmware/models.py:81-100](), [llmware/models.py:2100-2200](), [llmware/models.py:4500-4600](), [llmware/models.py:6500-6700]()

The framework supports heterogeneous model deployments, allowing applications to combine local SLIM models for structured tasks with cloud APIs for complex reasoning, all through the same `ModelCatalog` interface.

## Development Approach

llmware emphasizes rapid development through high-level abstractions while maintaining flexibility for customization.

### Fast Start Capabilities

The framework provides zero-installation options for immediate development:

```python
# Minimal setup - no database installation required
from llmware.configs import LLMWareConfig
LLMWareConfig.set_active_db("sqlite")
LLMWareConfig.set_vector_db("chromadb")

# Quick model access
from llmware.models import ModelCatalog
ModelCatalog().get_llm_toolkit()  # Downloads all SLIM models
```

**Sources**: [README.md:456-467](), [llmware/configs.py:214-240](), [llmware/models.py:922-955]()

### Enterprise Deployment Patterns

For production deployments, llmware supports scalable database configurations:

```python
# Production configuration
LLMWareConfig.set_active_db("postgres")
LLMWareConfig.set_vector_db("milvus")

# Multi-account support
LLMWareConfig.create_new_account("enterprise_account")
```

**Sources**: [llmware/configs.py:324-336](), [llmware/configs.py:460-467]()

The architecture scales from laptop development using SQLite and ChromaDB to enterprise deployments with PostgreSQL and Milvus, maintaining API compatibility across environments.

llmware's design philosophy prioritizes developer productivity through consistent interfaces while providing the flexibility to integrate with existing enterprise infrastructure and security requirements.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



This document explains the fundamental architecture patterns that form the foundation of llmware, specifically the Knowledge Ingestion Pipeline and Model Prompting Pipeline. These two core pipelines enable enterprise-grade RAG applications and multi-model agent workflows.

For detailed information about specific components, see [RAG Pipeline](#2.1), [Agent Framework](#2.2), and [Storage Systems](#2.3).

## Foundational Design Patterns

The llmware architecture is built around two primary pipelines that work together to enable knowledge-based LLM applications:

1. **Knowledge Ingestion Pipeline** - Transforms unstructured documents into searchable, indexed knowledge
2. **Model Prompting Pipeline** - Orchestrates LLM interactions with integrated knowledge retrieval

These pipelines are designed to be modular, scalable, and database-agnostic, supporting multiple text collection databases and vector stores.

## Architecture Overview

```mermaid
graph TB
    subgraph "Knowledge Ingestion Pipeline"
        A["Documents<br/>(PDF, DOCX, etc.)"] --> B["Parser"]
        B --> C["Library"]
        C --> D["Text Collection DB<br/>(SQLite/MongoDB/Postgres)"]
        C --> E["EmbeddingHandler"]
        E --> F["Vector DB<br/>(ChromaDB/Milvus/etc.)"]
    end
    
    subgraph "Model Prompting Pipeline"
        G["ModelCatalog"] --> H["Models<br/>(GGUF/HF/API)"]
        I["Query"] --> J["Prompt"]
        H --> J
        J --> K["LLM Response"]
    end
    
    subgraph "Retrieval Layer"
        D --> I
        F --> I
    end
    
    subgraph "Configuration Layer"
        L["LLMWareConfig"] --> D
        L --> F
        L --> G
    end
    
    C -.-> I
    I -.-> J
    
    style C fill:#e1f5fe
    style G fill:#fff3e0
    style I fill:#e8f5e8
    style J fill:#f3e5f5
```

**Two-Pipeline Architecture**: Knowledge flows through ingestion (left) while model interactions flow through prompting (right), connected by the retrieval layer.

Sources: [llmware/library.py:41-680](), [llmware/models.py:489-910](), [llmware/parsers.py:63-450](), [llmware/embeddings.py:84-201](), [llmware/retrieval.py:45-180](), [llmware/prompts.py:46-210]()

## Knowledge Ingestion Pipeline

The Knowledge Ingestion Pipeline transforms raw documents into searchable knowledge through a series of coordinated components:

### Document Processing Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "Library"
    participant P as "Parser"
    participant CW as "CollectionWriter"
    participant EH as "EmbeddingHandler"
    participant VDB as "Vector Database"
    
    U->>L: "add_files(input_folder)"
    L->>P: "ingest(input_folder)"
    P->>P: "parse documents"
    P->>CW: "write_new_record(blocks)"
    CW-->>L: "blocks stored"
    
    U->>L: "install_new_embedding(model, vector_db)"
    L->>EH: "create_new_embedding()"
    EH->>VDB: "create embeddings & store"
    VDB-->>EH: "embedding summary"
    EH-->>L: "update embedding status"
```

**Document-to-Knowledge Flow**: Documents are parsed into text blocks, stored in collections, then optionally embedded for semantic search.

Sources: [llmware/library.py:522-680](), [llmware/parsers.py:385-450](), [llmware/embeddings.py:110-160]()

### Core Components

| Component | Primary Class | Responsibility |
|-----------|---------------|----------------|
| Document Parser | `Parser` | Extract text, tables, images from documents |
| Library Manager | `Library` | Organize collections and coordinate workflow |
| Collection Storage | `CollectionWriter` | Persist text blocks to database |
| Embedding Handler | `EmbeddingHandler` | Generate and store vector embeddings |
| Configuration | `LLMWareConfig` | Database selection and system settings |

Sources: [llmware/parsers.py:63-72](), [llmware/library.py:41-52](), [llmware/resources.py:197-233](), [llmware/embeddings.py:84-102](), [llmware/configs.py:66-115]()

## Model Prompting Pipeline

The Model Prompting Pipeline manages LLM interactions, from model discovery through response generation:

### Model Integration Architecture

```mermaid
graph TB
    subgraph "ModelCatalog Registry"
        MC["ModelCatalog"] --> MR["_ModelRegistry"]
        MR --> GMC["global_model_repo_catalog_list"]
    end
    
    subgraph "Model Classes"
        GMC --> HFG["HFGenerativeModel"]
        GMC --> GGUF["GGUFGenerativeModel"] 
        GMC --> SLIM["SLIM Function Models"]
        GMC --> API["API Models<br/>(OpenAI/Claude)"]
        GMC --> HFE["HFEmbeddingModel"]
    end
    
    subgraph "Inference Execution"
        HFG --> Local["Local Inference"]
        GGUF --> Local
        API --> Remote["Remote API Calls"]
        SLIM --> Agent["Agent Workflows"]
    end
    
    subgraph "Prompt Orchestration"
        P["Prompt"] --> Context["Context Integration"]
        Q["Query"] --> Context
        Context --> HFG
        Context --> API
        Context --> SLIM
    end
    
    style MC fill:#fff3e0
    style P fill:#f3e5f5
    style SLIM fill:#e8f5e8
```

**Model-to-Inference Flow**: ModelCatalog provides unified access to diverse model types, while Prompt orchestrates context and inference.

Sources: [llmware/models.py:489-580](), [llmware/models.py:68-155](), [llmware/prompts.py:46-150](), [llmware/model_configs.py:25-50]()

### Prompt Context Integration

The `Prompt` class serves as the central orchestrator for context-aware LLM interactions:

```mermaid
graph LR
    subgraph "Context Sources"
        QR["Query Results"] --> P["Prompt"]
        Lib["Library Content"] --> P
        Web["Web Sources"] --> P
        KB["Knowledge Graph"] --> P
        Hist["Interaction History"] --> P
    end
    
    subgraph "Prompt Processing"
        P --> SM["source_materials[]"]
        P --> Temp["Template Engine"]
        Temp --> Wrap["Prompt Wrapper"]
    end
    
    subgraph "Model Execution"
        Wrap --> LLM["LLM Model"]
        LLM --> Resp["Response"]
        Resp --> PS["PromptState"]
    end
    
    style P fill:#f3e5f5
    style SM fill:#e1f5fe
```

**Context Integration Flow**: Multiple sources feed into Prompt for unified context management and stateful conversations.

Sources: [llmware/prompts.py:192-210](), [llmware/prompts.py:500-650](), [llmware/prompts.py:1200-1400]()

## Database Architecture

The architecture supports multiple database backends through abstraction layers:

### Storage System Design

```mermaid
graph TB
    subgraph "Application Layer"
        CR["CollectionRetrieval"] --> CW["CollectionWriter"]
        EH["EmbeddingHandler"] --> VDB_Handler["Vector DB Handlers"]
    end
    
    subgraph "Text Collection Databases"
        CW --> SQLite["SQLite<br/>(Default)"]
        CW --> MongoDB["MongoDB<br/>(Production)"]
        CW --> Postgres["PostgreSQL<br/>(Enterprise)"]
    end
    
    subgraph "Vector Databases"
        VDB_Handler --> ChromaDB["ChromaDB<br/>(No-install)"]
        VDB_Handler --> Milvus["Milvus<br/>(Scalable)"]
        VDB_Handler --> FAISS["FAISS<br/>(Local)"]
        VDB_Handler --> PGVector["PG Vector<br/>(Integrated)"]
    end
    
    subgraph "Configuration Management"
        Config["LLMWareConfig"] --> Active_DB["get_active_db()"]
        Config --> Vector_DB["get_vector_db()"]
        Active_DB --> CW
        Vector_DB --> VDB_Handler
    end
    
    style Config fill:#e1f5fe
    style CW fill:#fff3e0
    style VDB_Handler fill:#e8f5e8
```

**Multi-Database Support**: Unified interfaces support different deployment scenarios from development to enterprise scale.

Sources: [llmware/resources.py:73-195](), [llmware/embeddings.py:161-183](), [llmware/configs.py:207-268]()

## Component Interaction Patterns

### RAG Workflow Integration

The two pipelines integrate seamlessly for RAG workflows:

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Query
    participant Prompt
    participant Model
    
    Note over User,Model: Document Ingestion
    User->>Library: "add_files() + install_new_embedding()"
    Library-->>User: "knowledge indexed"
    
    Note over User,Model: RAG Query Execution
    User->>Query: "semantic_query(question)"
    Query-->>User: "relevant_documents[]"
    
    User->>Prompt: "add_source_query_results()"
    User->>Prompt: "prompt_with_source(question)"
    Prompt->>Model: "inference(context + question)"
    Model-->>Prompt: "response"
    Prompt-->>User: "response + sources"
```

**RAG Integration**: Documents flow through ingestion pipeline, then retrieval results feed the prompting pipeline for context-aware responses.

Sources: [llmware/library.py:647-700](), [llmware/retrieval.py:350-450](), [llmware/prompts.py:800-950]()

### Agent Workflow Patterns

For multi-step agent workflows, SLIM models integrate with the prompting pipeline:

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| Function Calling | `slim-*-tool` models | Structured data extraction |
| Multi-Model Orchestration | `LLMfx` agents | Complex analysis workflows |
| Stateful Processing | `PromptState` tracking | Conversational interactions |

Sources: [llmware/models.py:120-145](), [llmware/prompts.py:150-190]()

## Configuration and Extensibility

The `LLMWareConfig` class provides centralized configuration management:

```python
# Database selection
LLMWareConfig.set_active_db("postgres")        # Text collections
LLMWareConfig.set_vector_db("milvus")          # Vector embeddings

# Supported combinations
supported_collection_db = ["mongo", "postgres", "sqlite"]
supported_vector_db = ["chromadb", "milvus", "faiss", "qdrant", ...]
```

This configuration system enables the architecture to adapt to different deployment requirements while maintaining consistent interfaces across all components.

Sources: [llmware/configs.py:86-95](), [llmware/configs.py:207-268]()

The modular design ensures that new databases, models, and processing components can be integrated without affecting existing functionality, supporting both rapid prototyping and enterprise deployment scenarios.

---

# Page: RAG Pipeline

# RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fast_start/README.md](fast_start/README.md)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



This document describes llmware's Retrieval Augmented Generation (RAG) pipeline, which transforms unstructured documents into an AI-ready knowledge base and enables natural language queries with LLM integration. The RAG pipeline encompasses document ingestion, text chunking, embedding creation, retrieval, and context-aware inference.

For information about the agent orchestration system using SLIM models, see [Agent Framework](#2.2). For details about the underlying storage systems, see [Storage Systems](#2.3).

## Pipeline Overview

The RAG pipeline in llmware follows a systematic approach to knowledge processing, from raw documents to AI-powered responses. The pipeline consists of four main stages: **Knowledge Ingestion**, **Vector Embedding**, **Query Processing**, and **Context Integration**.

### RAG Pipeline Architecture

```mermaid
graph TD
    subgraph "Knowledge Ingestion Pipeline"
        RawDocs["Raw Documents<br/>(PDF, DOCX, TXT, etc.)"] --> Library["Library.add_files()"]
        Library --> Parser["Parser.ingest()"]
        Parser --> CollectionWriter["CollectionWriter<br/>write_new_record()"]
        CollectionWriter --> TextDB[("Text Collection DB<br/>(MongoDB/Postgres/SQLite)")]
    end
    
    subgraph "Vector Embedding Pipeline"
        TextDB --> EmbeddingHandler["EmbeddingHandler<br/>create_new_embedding()"]
        EmbeddingHandler --> EmbeddingModel["Embedding Model<br/>(HFEmbeddingModel)"]
        EmbeddingModel --> VectorDB[("Vector Database<br/>(Milvus/ChromaDB/FAISS)")]
    end
    
    subgraph "Query Processing System"
        UserQuery["User Query"] --> Query["Query Class"]
        Query --> TextSearch["text_query()"]
        Query --> SemanticSearch["semantic_query()"]
        TextSearch --> TextDB
        SemanticSearch --> VectorDB
        TextDB --> QueryResults["Query Results"]
        VectorDB --> QueryResults
    end
    
    subgraph "Context Integration"
        QueryResults --> Prompt["Prompt.add_source_query_results()"]
        Prompt --> ContextIntegration["Context Integration"]
        ContextIntegration --> ModelCatalog["ModelCatalog.load_model()"]
        ModelCatalog --> LLMInference["LLM Inference"]
        LLMInference --> RAGResponse["RAG Response"]
    end
    
    style Library fill:#e1f5fe
    style EmbeddingHandler fill:#f3e5f5
    style Query fill:#e8f5e8
    style Prompt fill:#fff3e0
```

Sources: [llmware/library.py:546-607](), [llmware/embeddings.py:84-183](), [llmware/retrieval.py:45-116](), [llmware/prompts.py:46-103]()

## Document Ingestion Pipeline

The knowledge ingestion pipeline transforms raw documents into indexed, searchable text chunks stored in a text collection database.

### Library Document Management

The `Library` class serves as the primary interface for document management and ingestion. It provides methods for creating libraries, adding documents, and managing the overall document collection.

```mermaid
graph TD
    UserCode["User Code"] --> CreateLibrary["Library().create_new_library()"]
    CreateLibrary --> LibraryInstance["Library Instance"]
    
    DocFolder["Document Folder"] --> AddFiles["library.add_files()"]
    AddFiles --> ParserInstance["Parser(library=library)"]
    
    ParserInstance --> SetupWorkspace["_setup_workspace()"]
    ParserInstance --> Collator["_collator()"]
    Collator --> FileTypeSorting["File Type Sorting"]
    
    FileTypeSorting --> PDFParser["parse_pdf()"]
    FileTypeSorting --> OfficeParser["parse_office()"]
    FileTypeSorting --> TextParser["parse_text()"]
    
    PDFParser --> TextChunks["Text Chunks"]
    OfficeParser --> TextChunks
    TextParser --> TextChunks
    
    TextChunks --> CollectionWriter["CollectionWriter.write_new_record()"]
    CollectionWriter --> TextIndex["Text Collection Index"]
    
    style LibraryInstance fill:#e1f5fe
    style ParserInstance fill:#f0f4ff
    style TextChunks fill:#e8f5e8
```

Sources: [llmware/library.py:112-230](), [llmware/parsers.py:63-212](), [llmware/parsers.py:385-437]()

### Parser Text Chunking Process

The `Parser` class handles the conversion of documents into structured text blocks with metadata. The chunking process uses configurable parameters for optimal text segmentation.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `chunk_size` | 400 | Target characters per chunk |
| `max_chunk_size` | 600 | Maximum characters per chunk |
| `smart_chunking` | 1 | Intelligent boundary detection |
| `encoding` | "utf-8" | Text encoding format |

The parser creates text blocks with the following schema structure from [llmware/configs.py:1047-1067]():

```mermaid
graph LR
    TextBlock["Text Block"] --> BlockID["block_ID"]
    TextBlock --> DocID["doc_ID"]
    TextBlock --> ContentType["content_type"]
    TextBlock --> TextSearch["text_search"]
    TextBlock --> FileSource["file_source"]
    TextBlock --> PageNum["page_num"]
    TextBlock --> Coordinates["coords_x, coords_y"]
    TextBlock --> Metadata["author_or_speaker"]
    TextBlock --> Tables["table_block"]
    TextBlock --> EmbeddingFlags["embedding_flags"]
```

Sources: [llmware/parsers.py:189-202](), [llmware/configs.py:1047-1067](), [llmware/library.py:71-86]()

## Vector Embedding Pipeline

The embedding pipeline transforms text chunks into vector representations and stores them in vector databases for semantic search capabilities.

### EmbeddingHandler Architecture

The `EmbeddingHandler` class orchestrates the embedding creation process, managing both the embedding model and vector database interactions.

```mermaid
graph TD
    LibraryInstance["Library Instance"] --> EmbeddingHandler["EmbeddingHandler(library)"]
    EmbeddingHandler --> CreateEmbedding["create_new_embedding()"]
    
    CreateEmbedding --> EmbeddingClass["_load_embedding_db()"]
    EmbeddingClass --> VectorDBClass["Vector DB Class<br/>(EmbeddingMilvus/EmbeddingFAISS)"]
    
    VectorDBClass --> GetBlocks["_EmbeddingUtils.get_blocks_cursor()"]
    GetBlocks --> TextBlocks["Text Blocks Cursor"]
    
    TextBlocks --> BatchProcess["Batch Processing"]
    BatchProcess --> EmbeddingModel["model.embedding()"]
    EmbeddingModel --> VectorGeneration["Vector Generation"]
    
    VectorGeneration --> VectorInsert["Insert Vectors"]
    VectorInsert --> UpdateTextIndex["update_text_index()"]
    UpdateTextIndex --> EmbeddingComplete["Embedding Complete"]
    
    style EmbeddingHandler fill:#f3e5f5
    style VectorDBClass fill:#e1f5fe
    style EmbeddingModel fill:#fff3e0
```

Sources: [llmware/embeddings.py:110-133](), [llmware/embeddings.py:160-183](), [llmware/embeddings.py:279-321]()

### Vector Database Support

llmware supports multiple vector database implementations through a unified interface:

| Vector Database | Class | Features |
|----------------|-------|----------|
| Milvus | `EmbeddingMilvus` | Production scale, server/lite modes |
| FAISS | `EmbeddingFAISS` | Local file-based storage |
| ChromaDB | `EmbeddingChromaDB` | No-install option |
| LanceDB | `EmbeddingLanceDB` | Embedded database |
| Qdrant | `EmbeddingQdrant` | Cloud-native vector search |

Sources: [llmware/embeddings.py:351-659](), [llmware/configs.py:87-89]()

## Query and Retrieval System

The `Query` class provides both text-based and semantic search capabilities across the indexed knowledge base.

### Query Class Architecture

```mermaid
graph TD
    QueryInput["User Query"] --> QueryClass["Query(library)"]
    QueryClass --> QueryMode{"Query Mode"}
    
    QueryMode --> TextQuery["text_query()"]
    QueryMode --> SemanticQuery["semantic_query()"]
    QueryMode --> HybridQuery["hybrid_query()"]
    
    TextQuery --> CollectionRetrieval["CollectionRetrieval.basic_query()"]
    CollectionRetrieval --> TextDB[("Text Collection DB")]
    
    SemanticQuery --> EmbeddingHandler["EmbeddingHandler.search_index()"]
    EmbeddingHandler --> VectorDB[("Vector Database")]
    
    HybridQuery --> TextResults["Text Results"]
    HybridQuery --> SemanticResults["Semantic Results"]
    TextResults --> ResultsMerging["Results Merging"]
    SemanticResults --> ResultsMerging
    
    TextDB --> QueryResults["Query Results"]
    VectorDB --> QueryResults
    ResultsMerging --> QueryResults
    
    style QueryClass fill:#e8f5e8
    style QueryResults fill:#fff3e0
```

Sources: [llmware/retrieval.py:45-116](), [llmware/retrieval.py:205-442](), [llmware/retrieval.py:444-582]()

### Query Result Structure

Query results are returned as standardized dictionaries with the following key structure from [llmware/retrieval.py:160-175]():

```python
query_result_keys = [
    "_id", "text", "doc_ID", "block_ID", "page_num", 
    "content_type", "file_source", "score", "similarity", 
    "distance", "matches", "account_name", "library_name"
]
```

## Context Integration with Prompts

The `Prompt` class integrates retrieved content with language models to generate contextually relevant responses.

### Prompt Integration Workflow

```mermaid
graph TD
    QueryResults["Query Results"] --> AddSource["prompt.add_source_query_results()"]
    AddSource --> SourceMaterials["Source Materials List"]
    
    SourceMaterials --> ContextAssembly["Context Assembly"]
    UserPrompt["User Prompt"] --> ContextAssembly
    
    ContextAssembly --> PromptWithSource["prompt_with_source()"]
    PromptWithSource --> ModelCatalog["ModelCatalog.load_model()"]
    
    ModelCatalog --> LLMModel["LLM Model Instance"]
    LLMModel --> Inference["Model Inference"]
    
    Inference --> PromptState["PromptState.register()"]
    PromptState --> ResponseWithSources["Response + Sources"]
    
    style SourceMaterials fill:#e8f5e8
    style ContextAssembly fill:#fff3e0
    style ResponseWithSources fill:#e1f5fe
```

Sources: [llmware/prompts.py:625-725](), [llmware/prompts.py:727-828](), [llmware/prompts.py:194-201]()

### Source Material Management

The `Prompt` class maintains a stateful list of source materials with batch tracking:

```python
source_materials = [
    {
        "batch_id": int,
        "text": str,
        "batch_metadata": [dict],
        "batch_stats": dict
    }
]
```

This structure allows for provenance tracking and citation generation in RAG responses.

Sources: [llmware/prompts.py:194-201](), [llmware/util.py:2445-2600]()

## End-to-End RAG Workflow

The complete RAG workflow demonstrates how all components work together to provide AI-powered document analysis.

### Complete RAG Implementation Example

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant EmbeddingHandler
    participant Query
    participant Prompt
    participant ModelCatalog

    Note over User,ModelCatalog: Document Ingestion Phase
    User->>Library: create_new_library("my_knowledge_base")
    User->>Library: add_files("/documents/")
    Library->>Parser: ingest(input_folder_path)
    Parser-->>Library: parsing_results

    Note over User,ModelCatalog: Embedding Creation Phase
    User->>Library: install_new_embedding(model_name, vector_db)
    Library->>EmbeddingHandler: create_new_embedding()
    EmbeddingHandler-->>Library: embedding_summary

    Note over User,ModelCatalog: Query Phase
    User->>Query: Query(library)
    User->>Query: semantic_query("What is the main topic?")
    Query-->>User: query_results

    Note over User,ModelCatalog: RAG Response Phase
    User->>Prompt: Prompt()
    User->>Prompt: add_source_query_results(query_results)
    User->>Prompt: prompt_with_source("Summarize the key points")
    Prompt->>ModelCatalog: load_model(model_name)
    ModelCatalog-->>Prompt: model_instance
    Prompt-->>User: rag_response_with_sources
```

Sources: [llmware/library.py:546-607](), [llmware/library.py:647-710](), [llmware/retrieval.py:444-582](), [llmware/prompts.py:727-828]()

## Storage Architecture Integration

The RAG pipeline relies on a dual-storage architecture combining text collection databases for structured metadata and vector databases for semantic search.

### Dual Storage Pattern

```mermaid
graph TD
    subgraph "Text Collection Storage"
        TextBlocks["Text Blocks"] --> CollectionWriter["CollectionWriter"]
        CollectionWriter --> MongoDB["MongoDB"]
        CollectionWriter --> PostgresDB["PostgreSQL"]
        CollectionWriter --> SQLiteDB["SQLite"]
    end
    
    subgraph "Vector Storage"
        Embeddings["Vector Embeddings"] --> VectorHandler["Vector DB Handler"]
        VectorHandler --> Milvus["Milvus"]
        VectorHandler --> ChromaDB["ChromaDB"]
        VectorHandler --> FAISS["FAISS"]
    end
    
    subgraph "Query Coordination"
        QueryEngine["Query Engine"] --> TextQuery["Text Query"]
        QueryEngine --> SemanticQuery["Semantic Query"]
        TextQuery --> MongoDB
        TextQuery --> PostgresDB
        TextQuery --> SQLiteDB
        SemanticQuery --> Milvus
        SemanticQuery --> ChromaDB
        SemanticQuery --> FAISS
    end
    
    style CollectionWriter fill:#e1f5fe
    style VectorHandler fill:#f3e5f5
    style QueryEngine fill:#e8f5e8
```

This architecture enables both precise metadata filtering and semantic similarity search, providing comprehensive retrieval capabilities for RAG applications.

Sources: [llmware/configs.py:87-94](), [llmware/resources.py:73-195](), [llmware/embeddings.py:84-183]()

---

# Page: Agent Framework

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SLIM-Agents/README.md](examples/SLIM-Agents/README.md)
- [examples/SLIM-Agents/using-slim-q-gen.py](examples/SLIM-Agents/using-slim-q-gen.py)
- [examples/SLIM-Agents/using-slim-qa-gen.py](examples/SLIM-Agents/using-slim-qa-gen.py)
- [llmware/agents.py](llmware/agents.py)

</details>



## Purpose and Scope

The Agent Framework provides a high-level orchestration system for multi-model, multi-step workflows using Structured Language Instruction Models (SLIM). The framework enables complex analysis tasks through function calling, structured output generation, and centralized journaling. This document covers the `LLMfx` agent orchestration system and SLIM model integration.

For information about the broader RAG pipeline and document processing, see [RAG Pipeline](#2.1). For model catalog and loading mechanisms, see [ModelCatalog](#3.2).

## Core Architecture

The Agent Framework is built around the `LLMfx` class, which serves as the central orchestrator for SLIM models and multi-step analysis workflows.

### LLMfx Agent Orchestrator

```mermaid
graph TB
    subgraph "LLMfx Agent"
        LLMfx["LLMfx<br/>agents.py:45-1650"]
        WorkQueue["work_queue<br/>List[Dict]"]
        ReportState["report<br/>List[Dict]"]
        Journal["journal<br/>List[str]"]
        ResponseList["response_list<br/>List[Dict]"]
    end
    
    subgraph "SLIM Tools Registry"
        ModelRegistry["_ModelRegistry<br/>get_llm_fx_tools_list()"]
        ToolMap["_default_tool_map<br/>get_llm_fx_mapping()"]
        SupportedTools["_supported_tools<br/>List[str]"]
    end
    
    subgraph "SLIM Models"
        SentimentModel["sentiment_model<br/>slim-sentiment-tool"]
        NERModel["ner_model<br/>slim-ner-tool"]
        ExtractModel["extract_model<br/>slim-extract-tool"]
        BooleanModel["boolean_model<br/>slim-boolean-tool"]
        SQLModel["sql_model<br/>slim-sql-tool"]
        SummaryModel["summary_model<br/>slim-summary-tool"]
    end
    
    subgraph "Execution Environment"
        LocalExec["Local Execution<br/>load_tool()"]
        APIExec["API Execution<br/>api_exec=True"]
        AgentWriter["AgentWriter<br/>util.AgentWriter"]
    end
    
    LLMfx --> WorkQueue
    LLMfx --> ReportState
    LLMfx --> Journal
    LLMfx --> ResponseList
    
    ModelRegistry --> SupportedTools
    ModelRegistry --> ToolMap
    
    LLMfx --> SentimentModel
    LLMfx --> NERModel
    LLMfx --> ExtractModel
    LLMfx --> BooleanModel
    LLMfx --> SQLModel
    LLMfx --> SummaryModel
    
    LLMfx --> LocalExec
    LLMfx --> APIExec
    LLMfx --> AgentWriter
```

**Sources:** [llmware/agents.py:45-130](), [llmware/agents.py:86-91]()

### SLIM Model Integration

The framework integrates with SLIM (Structured Language Instruction Models) that generate structured outputs for programmatic handling:

```mermaid
graph LR
    subgraph "Input Processing"
        TextInput["Text Input"]
        LoadWork["load_work()<br/>agents.py:217-281"]
        WorkItem["Work Item<br/>{text, file_source, page_num}"]
    end
    
    subgraph "Tool Execution"
        LoadTool["load_tool()<br/>agents.py:435-465"]
        ExecFunction["exec_function_call()<br/>agents.py:527-670"]
        FunctionCall["model.function_call()"]
    end
    
    subgraph "Output Processing"
        StructuredOutput["Structured Output<br/>{'llm_response': dict}"]
        ReportUpdate["Report Update<br/>report[work_iter]"]
        ResponseTracking["Response List<br/>response_list.append()"]
    end
    
    subgraph "Analysis & Logging"
        LogitAnalysis["Logit Analysis<br/>ModelCatalog.logit_analysis()"]
        ConfidenceScore["Confidence Score<br/>confidence_score"]
        JournalUpdate["Journal Update<br/>write_to_journal()"]
    end
    
    TextInput --> LoadWork
    LoadWork --> WorkItem
    WorkItem --> LoadTool
    LoadTool --> ExecFunction
    ExecFunction --> FunctionCall
    FunctionCall --> StructuredOutput
    StructuredOutput --> ReportUpdate
    StructuredOutput --> ResponseTracking
    StructuredOutput --> LogitAnalysis
    LogitAnalysis --> ConfidenceScore
    ReportUpdate --> JournalUpdate
```

**Sources:** [llmware/agents.py:217-281](), [llmware/agents.py:527-670](), [llmware/agents.py:616-643]()

## SLIM Models Ecosystem

SLIM models are specialized 1-3B parameter models fine-tuned for structured output generation and function calling:

| Tool Type | Model Name | Function | Output Structure |
|-----------|------------|----------|------------------|
| `sentiment` | `slim-sentiment-tool` | Sentiment analysis | `{"sentiment": ["positive/negative/neutral"]}` |
| `ner` | `slim-ner-tool` | Named entity recognition | `{"people": [...], "organization": [...], "place": [...]}` |
| `extract` | `slim-extract-tool` | Custom key extraction | `{custom_key: [extracted_values]}` |
| `boolean` | `slim-boolean-tool` | Yes/no with explanation | `{"answer": ["yes/no"], "explain": [explanation]}` |
| `summary` | `slim-summary-tool` | Text summarization | `{"summary": [summary_points]}` |
| `sql` | `slim-sql-tool` | Text-to-SQL conversion | `{"sql": [sql_query]}` |
| `topics` | `slim-topics-tool` | Topic classification | `{"topic": [topic_list]}` |
| `tags` | `slim-tags-tool` | Tag generation | `{"tags": [tag_list]}` |

**Sources:** [llmware/agents.py:86-88](), [examples/SLIM-Agents/README.md:50-66]()

### Function Call Interface

Each SLIM model implements a standardized function call interface:

```mermaid
sequenceDiagram
    participant Agent as "LLMfx Agent"
    participant Tool as "SLIM Tool"
    participant Model as "Model Instance"
    participant Registry as "ModelCatalog"
    
    Agent->>Tool: exec_function_call(tool_type, text, params)
    Tool->>Model: load_tool(tool_type) if not loaded
    Tool->>Registry: ModelCatalog.load_model(model_name)
    Registry-->>Tool: model_instance
    Tool->>Model: model.function_call(text, params, get_logits)
    Model-->>Tool: {"llm_response": dict, "usage": dict}
    Tool->>Tool: Update report[work_iter]
    Tool->>Tool: Append to response_list
    Tool->>Agent: Logit analysis (if enabled)
    Tool-->>Agent: structured_output
```

**Sources:** [llmware/agents.py:527-670](), [llmware/agents.py:450-465]()

## Multi-Step Workflow Management

The `LLMfx` framework provides sophisticated workflow management for complex analysis tasks:

### Work Queue and Iteration Management

```mermaid
graph TD
    subgraph "Work Management"
        LoadWork["load_work()<br/>Flexible Input Processing"]
        WorkQueue["work_queue<br/>List[work_items]"]
        WorkIteration["work_iteration<br/>Current Index"]
    end
    
    subgraph "Input Types"
        StringInput["String Input<br/>Auto-packaged as dict"]
        DictInput["Dict Input<br/>{text, file_source, page_num}"]
        ListInput["List Input<br/>Multiple work items"]
    end
    
    subgraph "Iteration Control"
        SetIteration["set_work_iteration(num)"]
        IncrementWork["increment_work_iteration()"]
        TopOfQueue["top_of_work_queue()"]
        ClearWork["clear_work()"]
    end
    
    subgraph "Report Generation"
        ExpandReport["_expand_report()<br/>Create empty dict"]
        ReportState["report[work_iter]<br/>Aggregated results"]
        ShowReport["show_report()<br/>Formatted output"]
    end
    
    StringInput --> LoadWork
    DictInput --> LoadWork
    ListInput --> LoadWork
    LoadWork --> WorkQueue
    WorkQueue --> WorkIteration
    WorkIteration --> SetIteration
    WorkIteration --> IncrementWork
    WorkIteration --> TopOfQueue
    WorkIteration --> ClearWork
    LoadWork --> ExpandReport
    ExpandReport --> ReportState
    ReportState --> ShowReport
```

**Sources:** [llmware/agents.py:217-281](), [llmware/agents.py:175-208](), [llmware/agents.py:309-360]()

### Analysis and Response Tracking

The framework provides comprehensive tracking and analysis capabilities:

```mermaid
graph TB
    subgraph "Response Tracking"
        ResponseList["response_list<br/>List[response_dict]"]
        LookupByTool["lookup_response_by_tool()<br/>Filter by tool type"]
        AnalyzeResponses["analyze_responses()<br/>Key-value filtering"]
        FollowUpList["follow_up_list()<br/>Generate follow-up items"]
    end
    
    subgraph "Activity Monitoring"
        InferenceCalls["inference_calls<br/>Counter"]
        ToolsDeployed["tools_deployed<br/>List[tool_names]"]
        ActivitySummary["activity_summary()<br/>Usage statistics"]
    end
    
    subgraph "Journal System"
        Journal["journal<br/>List[journal_entries]"]
        StepCounter["step<br/>Incremental counter"]
        WriteToJournal["write_to_journal()<br/>Event logging"]
        VerboseMode["verbose<br/>Display control"]
    end
    
    ResponseList --> LookupByTool
    ResponseList --> AnalyzeResponses
    ResponseList --> FollowUpList
    
    InferenceCalls --> ActivitySummary
    ToolsDeployed --> ActivitySummary
    
    Journal --> WriteToJournal
    StepCounter --> WriteToJournal
    WriteToJournal --> VerboseMode
```

**Sources:** [llmware/agents.py:362-433](), [llmware/agents.py:297-307](), [llmware/agents.py:515-525]()

## Tool-Specific Function Implementations

The framework provides specialized methods for each SLIM tool type:

### Core Analysis Functions

| Method | Tool Type | Parameters | Output Structure |
|--------|-----------|------------|------------------|
| `sentiment()` | `sentiment` | `["sentiment"]` | `{"sentiment": [classification]}` |
| `ner()` | `ner` | `["people", "place", "company", "misc"]` | Named entity dictionaries |
| `extract()` | `extract` | `[custom_key]` | `{custom_key: [extracted_values]}` |
| `boolean()` | `boolean` | `[yes_no_question + "(explain)"]` | `{"answer": [...], "explain": [...]}` |
| `summarize()` | `summary` | `["key points (3)"]` | `{"summary": [summary_points]}` |

**Sources:** [llmware/agents.py:688-879]()

### Advanced Analysis Functions

```python
# Natural Language Inference
nli(text1, text2, params=["evidence"])
# Question Generation  
q_gen(text, params=["question"])
# Question-Answer Generation
qa_gen(text, params=["question, answer"])
# SQL Generation
sql(query, table_schema)
```

**Sources:** [llmware/agents.py:906-954](), [llmware/agents.py:1035-1116]()

## SQL Integration and Database Querying

The framework includes sophisticated text-to-SQL capabilities with safety checks:

### SQL Workflow Architecture

```mermaid
graph TD
    subgraph "SQL Generation"
        SQLTool["sql()<br/>agents.py:1035-1116"]
        Text2SQL["Text-to-SQL Conversion"]
        TableSchema["Table Schema Input"]
    end
    
    subgraph "Safety Checking"
        SQLChecker["sql_checker()<br/>agents.py:1118-1165"]
        BasicChecks["Basic Write Command Detection"]
        CustomChecker["custom_sql_checker<br/>User-defined validation"]
    end
    
    subgraph "Query Execution"
        QueryDB["query_db()<br/>SQLTables integration"]
        QueryCustomTable["query_custom_table()<br/>CustomTable integration"]
        ExecuteSQL["SQL Execution"]
    end
    
    subgraph "Result Processing"
        DBResponse["db_response<br/>Query results"]
        ResearchList["research_list<br/>Results tracking"]
        ErrorHandling["Safety Rejection<br/>NOT_EXECUTED"]
    end
    
    SQLTool --> Text2SQL
    TableSchema --> SQLTool
    Text2SQL --> SQLChecker
    SQLChecker --> BasicChecks
    SQLChecker --> CustomChecker
    SQLChecker --> QueryDB
    SQLChecker --> QueryCustomTable
    QueryDB --> ExecuteSQL
    QueryCustomTable --> ExecuteSQL
    ExecuteSQL --> DBResponse
    DBResponse --> ResearchList
    SQLChecker --> ErrorHandling
```

**Sources:** [llmware/agents.py:1035-1116](), [llmware/agents.py:1118-1165](), [llmware/agents.py:1167-1233]()

### SQL Safety Implementation

The framework implements multi-layered SQL safety checks:

```python
# Basic safety check - prevents non-SELECT statements
basic_write_commands = ["DROP", "INSERT", "CREATE", "DELETE", "ALTER"]

# Custom safety checker interface
def custom_sql_checker(sql_query):
    # Returns: (confirmation: bool, sql_query_updated: str)
    return confirmation, sql_query_updated
```

**Sources:** [llmware/agents.py:1143-1164]()

## API and Remote Execution

The framework supports both local and remote execution modes:

### Execution Mode Configuration

| Configuration | Description | Usage |
|---------------|-------------|-------|
| `api_exec=False` | Local model execution | Default mode, models loaded locally |
| `api_exec=True` | Remote API execution | Models executed via REST API |
| `api_endpoint` | API server URL | Default: "http://127.0.0.1/8080" |
| `api_key` | Authentication key | Default: "demo-test" |

**Sources:** [llmware/agents.py:118-144]()

### API Execution Flow

```mermaid
sequenceDiagram
    participant Client as "LLMfx Client"
    participant API as "fx_over_api_endpoint()"
    participant Server as "LLMWare Inference Server"
    
    Client->>API: exec_function_call(tool_type, text)
    API->>API: Check api_exec flag
    alt api_exec=True
        API->>Server: POST /inference
        Server-->>API: Structured response
        API-->>Client: Remote execution result
    else api_exec=False
        API->>API: load_tool(tool_type)
        API->>API: model.function_call()
        API-->>Client: Local execution result
    end
```

**Sources:** [llmware/agents.py:552-568](), [llmware/agents.py:461-463]()

This Agent Framework provides a comprehensive foundation for building sophisticated multi-model analysis workflows using SLIM models, with robust tracking, safety features, and flexible execution modes.

---

# Page: Storage Systems

# Storage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/community.md](docs/community/community.md)
- [docs/community/faq.md](docs/community/faq.md)
- [docs/community/join_our_community.md](docs/community/join_our_community.md)
- [docs/community/need_help.md](docs/community/need_help.md)
- [docs/community/troubleshooting.md](docs/community/troubleshooting.md)
- [docs/components/agent_inference_server.md](docs/components/agent_inference_server.md)
- [docs/components/agents.md](docs/components/agents.md)
- [docs/components/components.md](docs/components/components.md)
- [docs/components/data_stores.md](docs/components/data_stores.md)
- [docs/components/embedding_models.md](docs/components/embedding_models.md)
- [docs/components/library.md](docs/components/library.md)
- [docs/components/model_catalog.md](docs/components/model_catalog.md)
- [docs/examples/agents.md](docs/examples/agents.md)
- [docs/examples/datasets.md](docs/examples/datasets.md)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes llmware's flexible data storage architecture that supports multiple text collection databases and vector databases. The storage system enables scalable document processing workflows from laptop development to production cluster deployments through a unified abstraction layer.

For information about model storage and management, see [ModelCatalog](#3.2). For details about document parsing and ingestion workflows, see [Library](#3.1).

## Architecture Overview

llmware implements a dual-storage architecture that separates text collection storage from vector embedding storage, allowing independent selection and scaling of each storage type.

### Dual Storage Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Library["Library<br/>Document Manager"]
        EmbeddingHandler["EmbeddingHandler<br/>Vector Operations"]
        Query["Query<br/>Search & Retrieval"]
    end
    
    subgraph "Abstraction Layer"
        CollectionRetrieval["CollectionRetrieval<br/>Text Query Interface"]
        CollectionWriter["CollectionWriter<br/>Text Write Interface"]
        VectorAbstraction["Vector DB Abstraction<br/>EmbeddingHandler"]
    end
    
    subgraph "Text Collection Databases"
        SQLite["SQLite<br/>sqlite3"]
        MongoDB["MongoDB<br/>pymongo"]
        PostgreSQL["PostgreSQL<br/>psycopg"]
    end
    
    subgraph "Vector Databases"
        ChromaDB["ChromaDB<br/>chromadb"]
        Milvus["Milvus<br/>pymilvus"]
        FAISS["FAISS<br/>faiss"]
        LanceDB["LanceDB<br/>lancedb"]
        PGVector["PGVector<br/>pgvector"]
        Qdrant["Qdrant<br/>qdrant-client"]
        Redis["Redis<br/>redis"]
        Pinecone["Pinecone<br/>pinecone-client"]
    end
    
    Library --> CollectionRetrieval
    Library --> CollectionWriter
    Library --> EmbeddingHandler
    Query --> CollectionRetrieval
    EmbeddingHandler --> VectorAbstraction
    
    CollectionRetrieval --> SQLite
    CollectionRetrieval --> MongoDB
    CollectionRetrieval --> PostgreSQL
    
    CollectionWriter --> SQLite
    CollectionWriter --> MongoDB
    CollectionWriter --> PostgreSQL
    
    VectorAbstraction --> ChromaDB
    VectorAbstraction --> Milvus
    VectorAbstraction --> FAISS
    VectorAbstraction --> LanceDB
    VectorAbstraction --> PGVector
    VectorAbstraction --> Qdrant
    VectorAbstraction --> Redis
    VectorAbstraction --> Pinecone
```

Sources: [llmware/configs.py:86-89](), [llmware/embeddings.py:32-33](), [llmware/resources.py:73-109]()

## Text Collection Databases

Text collection databases store parsed document chunks, metadata, and indexes that enable fast text-based retrieval. llmware supports three text collection database options through a unified interface.

### Supported Text Collection Databases

| Database | Default Use Case | Connection Method | Schema Management |
|----------|------------------|-------------------|-------------------|
| SQLite | Development, Fast Start | File-based | Auto-creation |
| MongoDB | Production Scale | URI connection | Collection-based |
| PostgreSQL | Enterprise | URI connection | Table-based |

### Text Collection Database Implementation

```mermaid
graph TB
    subgraph "CollectionRetrieval Interface"
        BasicQuery["basic_query()"]
        FilterByKey["filter_by_key()"]
        TextSearch["text_search_with_key_*()"]
        EmbeddingJobCursor["embedding_job_cursor()"]
    end
    
    subgraph "Database Implementations"
        SQLiteRetrieval["SQLiteRetrieval<br/>sqlite3.connect()"]
        MongoRetrieval["MongoRetrieval<br/>MongoClient()"]
        PGRetrieval["PGRetrieval<br/>psycopg.connect()"]
    end
    
    subgraph "Storage Layer"
        SQLiteFile["SQLite Files<br/>/accounts/{account}/{library}.db"]
        MongoCollection["MongoDB Collections<br/>{account}_{library}"]
        PostgresTable["PostgreSQL Tables<br/>{account}_{library}"]
    end
    
    BasicQuery --> SQLiteRetrieval
    BasicQuery --> MongoRetrieval
    BasicQuery --> PGRetrieval
    
    SQLiteRetrieval --> SQLiteFile
    MongoRetrieval --> MongoCollection
    PGRetrieval --> PostgresTable
```

Sources: [llmware/resources.py:94-108](), [llmware/resources.py:1089-1175](), [llmware/resources.py:1795-1890]()

The text collection databases store document blocks with this core schema structure:

- `_id`: Unique block identifier
- `doc_ID`: Document identifier within library
- `block_ID`: Block sequence within document
- `text_search`: Indexed text content for search
- `file_source`: Original document filename
- `content_type`: Type of content (text, table, image)
- `embedding_flags`: Vector database index references

Sources: [llmware/library.py:69-77](), [llmware/configs.py:704-780]()

## Vector Databases

Vector databases store embedding vectors that enable semantic search and similarity matching. llmware provides a comprehensive abstraction layer supporting multiple vector database implementations.

### Vector Database Registry

```mermaid
graph LR
    subgraph "VectorDBRegistry Configuration"
        FastStart["Fast Start Options<br/>chromadb, faiss, lancedb"]
        Production["Production Options<br/>milvus, qdrant, redis, pinecone"]
        Integrated["Integrated Options<br/>pg_vector, mongo_atlas"]
    end
    
    subgraph "EmbeddingHandler Routing"
        LoadEmbeddingDB["_load_embedding_db()"]
        CreateEmbedding["create_new_embedding()"]
        SearchIndex["search_index()"]
        DeleteIndex["delete_index()"]
    end
    
    FastStart --> LoadEmbeddingDB
    Production --> LoadEmbeddingDB
    Integrated --> LoadEmbeddingDB
    
    LoadEmbeddingDB --> CreateEmbedding
    LoadEmbeddingDB --> SearchIndex
    LoadEmbeddingDB --> DeleteIndex
```

Sources: [llmware/configs.py:1023-1051](), [llmware/embeddings.py:161-182]()

### Vector Database Implementations

Each vector database implementation follows a standard interface pattern:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `create_new_embedding()` | Batch embedding creation | Database-specific insertion |
| `search_index()` | Vector similarity search | Database-specific querying |
| `delete_index()` | Remove embedding index | Database-specific deletion |

```mermaid
graph TB
    subgraph "Vector Database Classes"
        EmbeddingMilvus["EmbeddingMilvus<br/>pymilvus operations"]
        EmbeddingFAISS["EmbeddingFAISS<br/>faiss.IndexFlatL2"]
        EmbeddingChromaDB["EmbeddingChromaDB<br/>chromadb.Client"]
        EmbeddingLanceDB["EmbeddingLanceDB<br/>lancedb.connect"]
        EmbeddingPGVector["EmbeddingPGVector<br/>pgvector extension"]
    end
    
    subgraph "Common Operations"
        CreateEmbedding["create_new_embedding()<br/>Batch vector insertion"]
        SearchIndex["search_index()<br/>Similarity search"]
        DeleteIndex["delete_index()<br/>Index removal"]
    end
    
    subgraph "Storage Backends"
        MilvusServer["Milvus Server<br/>or Milvus Lite"]
        FAISSFiles["FAISS Index Files<br/>Local filesystem"]
        ChromaDBFiles["ChromaDB Files<br/>Local filesystem"]
        LanceDBFiles["LanceDB Files<br/>Local filesystem"]
        PostgresDB["PostgreSQL + pgvector<br/>Database tables"]
    end
    
    EmbeddingMilvus --> CreateEmbedding
    EmbeddingFAISS --> CreateEmbedding
    EmbeddingChromaDB --> CreateEmbedding
    EmbeddingLanceDB --> CreateEmbedding
    EmbeddingPGVector --> CreateEmbedding
    
    EmbeddingMilvus --> MilvusServer
    EmbeddingFAISS --> FAISSFiles
    EmbeddingChromaDB --> ChromaDBFiles
    EmbeddingLanceDB --> LanceDBFiles
    EmbeddingPGVector --> PostgresDB
```

Sources: [llmware/embeddings.py:351-659](), [llmware/embeddings.py:661-858](), [llmware/embeddings.py:1270-1419]()

## Configuration System

The configuration system provides centralized management of database selection and connection parameters through the `LLMWareConfig` class.

### Database Configuration Interface

```mermaid
graph TB
    subgraph "LLMWareConfig Class"
        ActiveDB["get_active_db()<br/>set_active_db()"]
        VectorDB["get_vector_db()<br/>set_vector_db()"]
        SupportedDBs["get_supported_*_db()"]
    end
    
    subgraph "Configuration Storage"
        DefaultConfig["_conf = {<br/>'collection_db': 'sqlite',<br/>'vector_db': 'milvus'<br/>}"]
        SupportedConfig["_supported = {<br/>'collection_db': ['mongo', 'postgres', 'sqlite'],<br/>'vector_db': ['chromadb', 'milvus', ...]<br/>}"]
    end
    
    subgraph "Database-Specific Configs"
        MongoConfig["MongoConfig<br/>URI, credentials"]
        PostgresConfig["PostgresConfig<br/>URI, credentials"]
        SQLiteConfig["SQLiteConfig<br/>File paths"]
        MilvusConfig["MilvusConfig<br/>Host, port, lite mode"]
        ChromaDBConfig["ChromaDBConfig<br/>Persistence settings"]
    end
    
    ActiveDB --> DefaultConfig
    VectorDB --> DefaultConfig
    SupportedDBs --> SupportedConfig
    
    ActiveDB --> MongoConfig
    ActiveDB --> PostgresConfig
    ActiveDB --> SQLiteConfig
    
    VectorDB --> MilvusConfig
    VectorDB --> ChromaDBConfig
```

Sources: [llmware/configs.py:207-268](), [llmware/configs.py:86-89](), [llmware/configs.py:1023-1051]()

### Configuration Usage Patterns

The configuration system supports several common deployment patterns:

**Fast Start Configuration (No Installation Required):**
```python
LLMWareConfig().set_active_db("sqlite")
LLMWareConfig().set_vector_db("chromadb")
```

**Production Configuration:**
```python
LLMWareConfig().set_active_db("postgres")
LLMWareConfig().set_vector_db("milvus")
```

**Single Database Configuration:**
```python
LLMWareConfig().set_active_db("postgres")
LLMWareConfig().set_vector_db("pg_vector")
```

Sources: [llmware/configs.py:214-256](), [docs/components/data_stores.md:14-31]()

## Database Abstraction Layer

The abstraction layer enables database-agnostic application code through consistent interfaces for both text collection and vector database operations.

### Text Collection Abstraction

```mermaid
graph TB
    subgraph "Application Code"
        LibraryAddFiles["library.add_files()"]
        QueryBasic["query.basic_query()"]
        PromptLoad["prompt.load_source_documents()"]
    end
    
    subgraph "Abstraction Layer"
        CollectionWriter["CollectionWriter<br/>write_new_record()"]
        CollectionRetrieval["CollectionRetrieval<br/>basic_query()"]
        RouterLogic["Database Router<br/>if active_db == 'mongo':<br/>    return MongoWriter<br/>elif active_db == 'postgres':<br/>    return PGWriter<br/>else:<br/>    return SQLiteWriter"]
    end
    
    subgraph "Database Implementations"
        MongoWriter["MongoWriter<br/>collection.insert_one()"]
        PGWriter["PGWriter<br/>cursor.execute(INSERT)"]
        SQLiteWriter["SQLiteWriter<br/>cursor.execute(INSERT)"]
    end
    
    LibraryAddFiles --> CollectionWriter
    QueryBasic --> CollectionRetrieval
    PromptLoad --> CollectionRetrieval
    
    CollectionWriter --> RouterLogic
    CollectionRetrieval --> RouterLogic
    
    RouterLogic --> MongoWriter
    RouterLogic --> PGWriter
    RouterLogic --> SQLiteWriter
```

Sources: [llmware/resources.py:197-232](), [llmware/resources.py:78-108]()

### Vector Database Abstraction

```mermaid
graph TB
    subgraph "Embedding Operations"
        InstallEmbedding["library.install_new_embedding()"]
        SemanticQuery["query.semantic_query()"]
        DeleteEmbedding["embedding_handler.delete_index()"]
    end
    
    subgraph "EmbeddingHandler Routing"
        LoadEmbeddingDB["_load_embedding_db()<br/>vdb = supported_dbs[embedding_db]<br/>module = importlib.import_module(vdb['module'])<br/>return getattr(module, vdb['class'])"]
    end
    
    subgraph "Vector Database Classes"
        EmbeddingMilvus["EmbeddingMilvus"]
        EmbeddingFAISS["EmbeddingFAISS"]
        EmbeddingChromaDB["EmbeddingChromaDB"]
        EmbeddingQdrant["EmbeddingQdrant"]
    end
    
    InstallEmbedding --> LoadEmbeddingDB
    SemanticQuery --> LoadEmbeddingDB
    DeleteEmbedding --> LoadEmbeddingDB
    
    LoadEmbeddingDB --> EmbeddingMilvus
    LoadEmbeddingDB --> EmbeddingFAISS
    LoadEmbeddingDB --> EmbeddingChromaDB
    LoadEmbeddingDB --> EmbeddingQdrant
```

Sources: [llmware/embeddings.py:161-182](), [llmware/configs.py:1023-1051]()

## Database Connection Management

llmware implements database-specific connection management patterns that optimize for each database type's characteristics.

### Connection Patterns by Database Type

| Database | Connection Pattern | Connection Lifecycle | Configuration Source |
|----------|-------------------|---------------------|---------------------|
| SQLite | File-based, per-operation | Open/close per operation | `SQLiteConfig.get_uri_string()` |
| MongoDB | Persistent client | Singleton client pattern | `MongoConfig.get_uri_string()` |
| PostgreSQL | Connection pooling | Pool-based connections | `PostgresConfig.get_uri_string()` |
| Milvus | Server/lite modes | Server: persistent, Lite: file-based | `MilvusConfig.get_config()` |
| ChromaDB | Persistent/ephemeral | File-based persistence | `ChromaDBConfig.get_config()` |
| FAISS | File-based index | Load/save per operation | Local file paths |

### URI String Generation

```mermaid
graph LR
    subgraph "LLMWareConfig URI Generation"
        GetDBURI["get_db_uri_string()"]
        GetActiveDB["get_active_db()"]
    end
    
    subgraph "Database-Specific URI"
        MongoURI["mongodb://user:pass@host:port/db"]
        PostgresURI["postgresql://user:pass@host:port/db"]
        SQLiteURI["/path/to/accounts/{account}/{library}.db"]
    end
    
    GetDBURI --> GetActiveDB
    GetActiveDB --> MongoURI
    GetActiveDB --> PostgresURI
    GetActiveDB --> SQLiteURI
```

Sources: [llmware/configs.py:338-351](), [llmware/configs.py:867-890](), [llmware/configs.py:1195-1220]()

## Integration with Library Operations

The storage systems integrate seamlessly with library operations through the abstraction layer, enabling consistent behavior regardless of underlying database selection.

### Document Ingestion Flow

```mermaid
sequenceDiagram
    participant Library
    participant Parser
    participant CollectionWriter
    participant EmbeddingHandler
    participant TextDB as "Text Collection DB"
    participant VectorDB as "Vector Database"
    
    Library->>Parser: parse documents
    Parser->>CollectionWriter: write_new_record(block)
    CollectionWriter->>TextDB: INSERT document block
    
    Note over Library: If embeddings configured
    Library->>EmbeddingHandler: create_new_embedding()
    EmbeddingHandler->>TextDB: embedding_job_cursor()
    TextDB-->>EmbeddingHandler: text blocks
    EmbeddingHandler->>VectorDB: store vectors
    EmbeddingHandler->>TextDB: update embedding_flags
```

Sources: [llmware/library.py:545-644](), [llmware/embeddings.py:110-133](), [llmware/parsers.py:385-447]()

This dual-storage architecture provides llmware with the flexibility to scale from laptop development using SQLite and ChromaDB to production clusters using MongoDB and Milvus, all while maintaining consistent application-level interfaces.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of llmware's core system components and their interfaces. These components form the foundation for RAG (Retrieval Augmented Generation) pipelines, agent workflows, and document processing systems.

For information about overall architecture patterns, see [Core Architecture](#2). For specific model implementations, see [Models](#4). For document processing details, see [Document Processing](#5).

## System Component Overview

The llmware framework is built around six primary components that work together to enable enterprise LLM applications:

```mermaid
graph TB
    subgraph "Document Ingestion & Management"
        Library["`Library
        library.py:41-1318`"]
        Parser["`Parser
        parsers.py:63-3635`"]
        Library --> Parser
    end
    
    subgraph "Model Management"
        ModelCatalog["`ModelCatalog
        models.py:489-1474`"]
        ModelRegistry["`_ModelRegistry
        models.py:68-352`"]
        ModelCatalog --> ModelRegistry
    end
    
    subgraph "Search & Retrieval"
        Query["`Query
        retrieval.py:45-1654`"]
        EmbeddingHandler["`EmbeddingHandler
        embeddings.py:84-201`"]
        Query --> EmbeddingHandler
    end
    
    subgraph "Inference & Context"
        Prompt["`Prompt
        prompts.py:46-1741`"]
        LLMfx["`LLMfx (Agent Framework)
        agents.py`"]
        Prompt --> ModelCatalog
        LLMfx --> ModelCatalog
    end
    
    subgraph "Data Storage"
        CollectionRetrieval["`CollectionRetrieval
        resources.py:73-195`"]
        CollectionWriter["`CollectionWriter
        resources.py:197-280`"]
        VectorDBs["`Vector Databases
        EmbeddingMilvus, EmbeddingFAISS, etc.`"]
    end
    
    Library --> CollectionWriter
    Query --> CollectionRetrieval
    EmbeddingHandler --> VectorDBs
    Prompt --> Query
    LLMfx --> Query
```

**Sources:** [llmware/library.py:41-1318](), [llmware/models.py:489-1474](), [llmware/embeddings.py:84-201](), [llmware/prompts.py:46-1741](), [llmware/retrieval.py:45-1654](), [llmware/resources.py:73-280]()

## Library Component

The `Library` class serves as the central document collection manager, handling document ingestion, parsing, text chunking, and indexing operations.

### Library Class Interface

```mermaid
graph TB
    subgraph "Library Core Methods"
        CreateLibrary["`create_new_library()
        library.py:112-230`"]
        LoadLibrary["`load_library()
        library.py:232-278`"]
        AddFiles["`add_files()
        library.py:546-647`"]
        InstallEmbedding["`install_new_embedding()
        library.py:889-1009`"]
    end
    
    subgraph "Library State Management"
        LibraryCard["`get_library_card()
        library.py:280-312`"]
        EmbeddingStatus["`get_embedding_status()
        library.py:407-433`"]
        UpdateStatus["`update_embedding_status()
        library.py:355-405`"]
    end
    
    subgraph "Integration Points"
        ParserIntegration["`Parser Integration
        Via add_files() method`"]
        EmbeddingIntegration["`EmbeddingHandler Integration
        Via install_new_embedding()`"]
        QueryIntegration["`Query Integration
        Library object passed to Query()`"]
    end
    
    CreateLibrary --> LibraryCard
    AddFiles --> ParserIntegration
    InstallEmbedding --> EmbeddingIntegration
    LoadLibrary --> EmbeddingStatus
```

### Key Library Methods and Attributes

| Method | Purpose | File Location |
|--------|---------|---------------|
| `create_new_library(library_name, account_name)` | Creates new library with folder structure | [library.py:112-230]() |
| `add_files(input_folder_path, **kwargs)` | Ingests and parses documents | [library.py:546-647]() |
| `install_new_embedding(embedding_model_name, vector_db)` | Creates vector embeddings | [library.py:889-1009]() |
| `get_library_card()` | Retrieves library metadata | [library.py:280-312]() |

**Sources:** [llmware/library.py:41-1318](), [llmware/parsers.py:63-3635]()

## ModelCatalog Component

The `ModelCatalog` class provides centralized model discovery, registration, and loading capabilities across multiple model types and execution environments.

### ModelCatalog Architecture

```mermaid
graph TB
    subgraph "Model Registry System"
        ModelCatalog["`ModelCatalog
        models.py:489-1474`"]
        ModelRegistry["`_ModelRegistry
        models.py:68-352`"]
        GlobalModelList["`global_model_repo_catalog_list
        model_configs.py:25`"]
        ModelCatalog --> ModelRegistry
        ModelRegistry --> GlobalModelList
    end
    
    subgraph "Model Registration Methods"
        RegisterHF["`register_new_hf_generative_model()
        models.py:712-752`"]
        RegisterGGUF["`register_gguf_model()
        models.py:780-817`"]
        RegisterOllama["`register_ollama_model()
        models.py:856-894`"]
        RegisterOpenChat["`register_open_chat_model()
        models.py:819-854`"]
    end
    
    subgraph "Model Loading"
        LoadModel["`load_model()
        models.py:957-1083`"]
        ModelClasses["`Model Classes
        HFGenerativeModel, GGUFGenerativeModel, etc.`"]
        LoadModel --> ModelClasses
    end
    
    subgraph "Model State Management"
        ToStateDict["`to_state_dict()
        models.py:527-536`"]
        ModelKwargs["`model_kwargs
        models.py:525`"]
        Temperature["`temperature
        models.py:512`"]
        UseGPU["`use_gpu
        models.py:513`"]
    end
    
    ModelCatalog --> RegisterHF
    ModelCatalog --> RegisterGGUF
    ModelCatalog --> LoadModel
    ModelCatalog --> ToStateDict
```

### Model Class Hierarchy

The `_ModelRegistry` maintains a mapping of model families to their implementation classes:

| Model Family | Class Name | Purpose | File Location |
|-------------|------------|---------|---------------|
| `HFGenerativeModel` | HuggingFace Transformers | Local GPU/CPU inference | [models.py:81]() |
| `GGUFGenerativeModel` | GGUF quantized models | CPU-optimized inference | [models.py:83]() |
| `ONNXGenerativeModel` | ONNX optimized models | Cross-platform inference | [models.py:81]() |
| `OpenAIGenModel` | OpenAI API models | Cloud API integration | [models.py:92]() |
| `OllamaModel` | Ollama local server | Local server integration | [models.py:91]() |

**Sources:** [llmware/models.py:68-1474](), [llmware/model_configs.py:25-8000]()

## Prompt Component

The `Prompt` class manages end-to-end inference workflows, including context integration, model interaction, and response processing.

### Prompt Workflow Architecture

```mermaid
graph TB
    subgraph "Prompt Initialization"
        PromptInit["`__init__()
        prompts.py:105-216`"]
        LoadModel["`load_model()
        prompts.py:218-249`"]
        PromptState["`PromptState
        prompt_id, interaction_history`"]
        PromptInit --> LoadModel
        PromptInit --> PromptState
    end
    
    subgraph "Source Material Integration"
        AddSourceQuery["`add_source_query_results()
        prompts.py:568-601`"]
        AddSourceDocument["`add_source_document()
        prompts.py:625-653`"]
        SourceMaterials["`source_materials
        prompts.py:198`"]
        AddSourceQuery --> SourceMaterials
        AddSourceDocument --> SourceMaterials
    end
    
    subgraph "Inference Execution"
        PromptWithSource["`prompt_with_source()
        prompts.py:1003-1075`"]
        PromptMain["`prompt_main()
        prompts.py:1077-1161`"]
        LLMResponse["`llm_response
        Generated text output`"]
        PromptWithSource --> PromptMain
        PromptMain --> LLMResponse
    end
    
    subgraph "State Management"
        RegisterResponse["`register()
        prompts.py:1163-1223`"]
        InteractionHistory["`interaction_history
        prompts.py:167`"]
        SaveState["`save_state()
        prompts.py:1225-1229`"]
        RegisterResponse --> InteractionHistory
        RegisterResponse --> SaveState
    end
    
    LoadModel --> PromptWithSource
    SourceMaterials --> PromptWithSource
    LLMResponse --> RegisterResponse
```

### Key Prompt Configuration

| Attribute | Purpose | Default Value | File Location |
|-----------|---------|---------------|---------------|
| `context_window_size` | Maximum input tokens | 1000 | [prompts.py:131]() |
| `temperature` | Model sampling temperature | 0.3 | [prompts.py:147]() |
| `llm_max_output_len` | Maximum output tokens | 200 | [prompts.py:149]() |
| `source_materials` | Context sources list | [] | [prompts.py:198]() |

**Sources:** [llmware/prompts.py:46-1741](), [llmware/resources.py:2845-3027]()

## Query Component

The `Query` class provides unified text and semantic search capabilities across different database backends.

### Query System Architecture

```mermaid
graph TB
    subgraph "Query Initialization"
        QueryInit["`Query.__init__()
        retrieval.py:118-264`"]
        LibraryConnect["`library
        Library object reference`"]
        EmbeddingRecord["`embedding_record
        From library.get_embedding_status()`"]
        QueryInit --> LibraryConnect
        QueryInit --> EmbeddingRecord
    end
    
    subgraph "Search Mode Selection"
        SearchMode["`search_mode
        'text', 'semantic', 'hybrid'`"]
        TextMode["`Text Search
        Direct database queries`"]
        SemanticMode["`Semantic Search
        Vector embedding queries`"]
        HybridMode["`Hybrid Search
        Combined text + semantic`"]
        SearchMode --> TextMode
        SearchMode --> SemanticMode
        SearchMode --> HybridMode
    end
    
    subgraph "Query Methods"
        TextQuery["`text_query()
        retrieval.py:440-522`"]
        SemanticQuery["`semantic_query()
        retrieval.py:524-634`"]
        HybridQuery["`hybrid_query()
        retrieval.py:636-723`"]
        CustomQuery["`query_by_filter()
        retrieval.py:725-789`"]
    end
    
    subgraph "Database Integration"
        CollectionRetrieval["`CollectionRetrieval
        resources.py:73-195`"]
        EmbeddingHandler["`EmbeddingHandler
        embeddings.py:84-201`"]
        TextQuery --> CollectionRetrieval
        SemanticQuery --> EmbeddingHandler
    end
    
    EmbeddingRecord --> SearchMode
    SearchMode --> TextQuery
    SearchMode --> SemanticQuery
    SearchMode --> HybridQuery
```

### Query Result Structure

Query methods return standardized result dictionaries with these keys:

| Key | Description | Example |
|-----|-------------|---------|
| `text` | Document text content | "Austria is a parliamentary..." |
| `file_source` | Source document filename | "austria_wiki.pdf" |
| `page_num` | Page number in document | 1 |
| `score` | Relevance score | 0.85 |
| `distance` | Vector distance (semantic only) | 0.23 |

**Sources:** [llmware/retrieval.py:45-1654](), [llmware/embeddings.py:84-201](), [llmware/resources.py:73-195]()

## EmbeddingHandler Component

The `EmbeddingHandler` provides a unified interface to multiple vector databases for creating and searching embeddings.

### EmbeddingHandler Architecture

```mermaid
graph TB
    subgraph "EmbeddingHandler Core"
        EmbeddingHandler["`EmbeddingHandler
        embeddings.py:84-201`"]
        SupportedDBs["`supported_embedding_dbs
        VectorDBRegistry`"]
        EmbeddingHandler --> SupportedDBs
    end
    
    subgraph "Main Operations"
        CreateEmbedding["`create_new_embedding()
        embeddings.py:110-133`"]
        SearchIndex["`search_index()
        embeddings.py:135-147`"]
        DeleteIndex["`delete_index()
        embeddings.py:149-159`"]
    end
    
    subgraph "Vector Database Implementations"
        EmbeddingMilvus["`EmbeddingMilvus
        embeddings.py:351-659`"]
        EmbeddingFAISS["`EmbeddingFAISS
        embeddings.py:661-861`"]
        EmbeddingChromaDB["`EmbeddingChromaDB
        embeddings.py:863-1093`"]
        EmbeddingPinecone["`EmbeddingPinecone
        embeddings.py:1095-1318`"]
    end
    
    subgraph "Utility Functions"
        EmbeddingUtils["`_EmbeddingUtils
        embeddings.py:203-349`"]
        CreateCollectionName["`create_safe_collection_name()
        embeddings.py:246-267`"]
        GetBlocksCursor["`get_blocks_cursor()
        embeddings.py:279-290`"]
        EmbeddingUtils --> CreateCollectionName
        EmbeddingUtils --> GetBlocksCursor
    end
    
    CreateEmbedding --> EmbeddingMilvus
    CreateEmbedding --> EmbeddingFAISS
    SearchIndex --> EmbeddingMilvus
    SearchIndex --> EmbeddingFAISS
    EmbeddingHandler --> EmbeddingUtils
```

### Vector Database Configuration

Each vector database implementation follows a common pattern:

| Vector DB | Class Name | Configuration Method | File Location |
|-----------|------------|---------------------|---------------|
| Milvus | `EmbeddingMilvus` | `MilvusConfig.get_config()` | [embeddings.py:351-659]() |
| FAISS | `EmbeddingFAISS` | Local file storage | [embeddings.py:661-861]() |
| ChromaDB | `EmbeddingChromaDB` | `ChromaDBConfig.get_config()` | [embeddings.py:863-1093]() |
| Pinecone | `EmbeddingPinecone` | `PineconeConfig.get_config()` | [embeddings.py:1095-1318]() |

**Sources:** [llmware/embeddings.py:84-1318](), [llmware/configs.py:86-89]()

## LLMfx Agent Framework

The LLMfx system provides multi-model orchestration capabilities for complex analysis workflows using specialized SLIM (Structured Language Instruction Models) function-calling models.

### LLMfx Function Call Mapping

```mermaid
graph TB
    subgraph "Function Call Registry"
        LLMFxTools["`llm_fx_tools
        models.py:122-124`"]
        LLMFxMapping["`llm_fx_tools_map
        models.py:126-145`"]
        LLMFxTools --> LLMFxMapping
    end
    
    subgraph "SLIM Function Models"
        SlimSentiment["`slim-sentiment-tool
        Sentiment analysis`"]
        SlimNER["`slim-ner-tool
        Named entity recognition`"]
        SlimExtract["`slim-extract-tool
        Key information extraction`"]
        SlimSQL["`slim-sql-tool
        SQL query generation`"]
        SlimBoolean["`slim-boolean-tool
        Yes/no classification`"]
    end
    
    subgraph "Agent Workflow"
        LoadWork["`load_work()
        Load documents for processing`"]
        LoadTool["`load_tool()
        Load specific SLIM model`"]
        ExecuteFunction["`sentiment(), ner(), extract()
        Execute function calls`"]
        GenerateReport["`generate_report()
        Aggregate results`"]
    end
    
    LLMFxMapping --> SlimSentiment
    LLMFxMapping --> SlimNER
    LLMFxMapping --> SlimExtract
    LoadTool --> SlimSentiment
    LoadWork --> ExecuteFunction
    ExecuteFunction --> GenerateReport
```

### Function Call Tool Registry

The `_ModelRegistry` maintains mappings between function names and their corresponding SLIM models:

| Function | Model Name | Purpose | Registry Location |
|----------|------------|---------|-------------------|
| `ner` | `slim-ner-tool` | Named entity recognition | [models.py:126]() |
| `sentiment` | `slim-sentiment-tool` | Sentiment classification | [models.py:127]() |
| `extract` | `slim-extract-tool` | Key information extraction | [models.py:139]() |
| `sql` | `slim-sql-tool` | SQL query generation | [models.py:132]() |
| `boolean` | `slim-boolean-tool` | Yes/no classification | [models.py:140]() |

**Sources:** [llmware/models.py:122-145](), [llmware/model_configs.py:190-248]()

## Component Integration Patterns

### RAG Pipeline Integration

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant EmbeddingHandler
    participant Query
    participant Prompt
    participant ModelCatalog
    
    User->>Library: create_new_library("my_lib")
    User->>Library: add_files("/documents/")
    Library->>Parser: parse documents
    Parser-->>Library: text blocks + metadata
    
    User->>Library: install_new_embedding("all-MiniLM-L6-v2", "milvus")
    Library->>EmbeddingHandler: create_new_embedding()
    EmbeddingHandler-->>Library: embedding status
    
    User->>Query: semantic_query("question")
    Query->>EmbeddingHandler: search_index()
    EmbeddingHandler-->>Query: relevant documents
    
    User->>Prompt: add_source_query_results()
    User->>Prompt: prompt_with_source("answer this")
    Prompt->>ModelCatalog: load_model()
    ModelCatalog-->>Prompt: model instance
    Prompt-->>User: response with sources
```

### Configuration Integration

All components integrate through the `LLMWareConfig` system for database selection and path management:

| Configuration | Component Usage | Config Method |
|---------------|-----------------|---------------|
| `collection_db` | Library, Query | `LLMWareConfig.get_active_db()` |
| `vector_db` | EmbeddingHandler | `LLMWareConfig.get_vector_db()` |
| `llmware_path` | All components | `LLMWareConfig.get_llmware_path()` |
| `model_repo_path` | ModelCatalog | `LLMWareConfig.get_model_repo_path()` |

**Sources:** [llmware/configs.py:66-454](), [llmware/library.py:112-230](), [llmware/embeddings.py:104-109](), [llmware/models.py:495-503]()

---

# Page: Library

# Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



The Library class is the central component for managing document collections in llmware. It provides a unified interface for ingesting, parsing, chunking, and indexing unstructured content from various document formats. The Library serves as the foundation for both text-based retrieval and semantic search capabilities through integration with embedding models and vector databases.

For information about text and semantic querying of libraries, see [Query](#3.4). For embedding and vector database integration, see [Embeddings](#3.5). For document parsing capabilities, see [Document Processing](#5).

## Architecture Overview

The Library class orchestrates the complete knowledge ingestion pipeline, coordinating between document parsing, text chunking, database storage, and vector embedding creation.

### Library Component Architecture

```mermaid
graph TB
    subgraph "Library Class Core"
        Library["Library<br/>create_new_library()<br/>load_library()"]
        LibraryCatalog["LibraryCatalog<br/>library card management"]
        LibraryCard["Library Card<br/>metadata & status"]
    end
    
    subgraph "Document Ingestion"
        AddFiles["add_files()<br/>add_file()"]
        AddSpecialized["add_website()<br/>add_wiki()<br/>add_dialogs()"]
        Parser["Parser<br/>document processing"]
    end
    
    subgraph "Storage Layer"
        CollectionWriter["CollectionWriter<br/>database operations"]
        CollectionRetrieval["CollectionRetrieval<br/>query operations"]
        TextDB[("Text Collection DB<br/>MongoDB/Postgres/SQLite")]
    end
    
    subgraph "Embedding Integration"
        EmbeddingHandler["EmbeddingHandler<br/>vector operations"]
        VectorDB[("Vector Databases<br/>Milvus/ChromaDB/etc")]
    end
    
    Library --> LibraryCatalog
    LibraryCatalog --> LibraryCard
    Library --> AddFiles
    Library --> AddSpecialized
    AddFiles --> Parser
    AddSpecialized --> Parser
    Parser --> CollectionWriter
    CollectionWriter --> TextDB
    CollectionRetrieval --> TextDB
    Library --> EmbeddingHandler
    EmbeddingHandler --> VectorDB
    
    style Library fill:#e1f5fe
    style Parser fill:#fff3e0
    style TextDB fill:#e8f5e8
    style VectorDB fill:#f3e5f5
```

Sources: [llmware/library.py:41-51](), [llmware/library.py:112-230](), [llmware/library.py:546-607]()

### Document Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant CollectionWriter
    participant TextDB as "Text Collection DB"
    participant EmbeddingHandler
    participant VectorDB as "Vector Database"
    
    User->>Library: create_new_library("my_library")
    Library->>LibraryCatalog: create_new_library_card()
    Library->>CollectionWriter: create_table()
    
    User->>Library: add_files(input_folder_path)
    Library->>Parser: ingest(input_folder_path)
    Parser->>Parser: parse documents by type
    Parser->>CollectionWriter: write_new_record()
    CollectionWriter->>TextDB: insert blocks
    
    User->>Library: install_new_embedding(model_name)
    Library->>EmbeddingHandler: create_new_embedding()
    EmbeddingHandler->>VectorDB: store vectors
    Library->>LibraryCatalog: update_embedding_status()
```

Sources: [llmware/library.py:112-230](), [llmware/library.py:546-607](), [llmware/library.py:889-965]()

## Library Creation and Management

The Library class provides methods for creating, loading, and managing document collections with associated metadata and configuration.

### Library Lifecycle Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `create_new_library()` | Create new library or load existing | `library_name`, `account_name` |
| `load_library()` | Load existing library by name | `library_name`, `account_name` |
| `get_library_card()` | Retrieve library metadata | `library_name`, `account_name` |
| `check_if_library_exists()` | Verify library existence | `library_name`, `account_name` |

### Library File Structure

Each library creates a structured directory hierarchy for organizing different types of content and work products:

```mermaid
graph TB
    LibraryRoot["Library Root Directory<br/>/accounts/{account_name}/{library_name}/"]
    
    LibraryRoot --> Uploads["uploads/<br/>file_copy_path"]
    LibraryRoot --> Images["images/<br/>image_path"] 
    LibraryRoot --> Datasets["datasets/<br/>dataset_path"]
    LibraryRoot --> NLP["nlp/<br/>nlp_path"]
    LibraryRoot --> Output["output/<br/>output_path"]
    LibraryRoot --> Tmp["tmp/<br/>tmp_path"]
    LibraryRoot --> Embedding["embedding/<br/>embedding_path"]
    
    Uploads --> UploadedFiles["Original document files"]
    Images --> ExtractedImages["Extracted images from docs"]
    Datasets --> GeneratedDatasets["Generated training datasets"]
    NLP --> NLPArtifacts["NLP processing artifacts"]
    Output --> ProcessingOutput["Processing outputs"]
    Tmp --> TempFiles["Temporary work files"]
    Embedding --> VectorFiles["Vector index files"]
```

Sources: [llmware/library.py:172-194](), [llmware/library.py:258-276]()

### Library Card System

The `LibraryCatalog` class manages library metadata through a "library card" system that tracks:

- Document and block counts
- Embedding status and models used
- Knowledge graph status  
- Account and library name information
- Timestamps and processing history

Sources: [llmware/library.py:201-220](), [llmware/library.py:280-312]()

## Document Ingestion Pipeline

The Library class supports ingestion from multiple document sources through a unified interface that handles parsing, chunking, and indexing automatically.

### Document Input Methods

| Method | Document Types | Special Features |
|--------|---------------|------------------|
| `add_files()` | All supported formats | Batch processing, duplicate detection |
| `add_file()` | Single file | Simple single-file ingestion |
| `add_website()` | Web content | Link traversal, content extraction |
| `add_wiki()` | Wikipedia articles | Topic-based retrieval |
| `add_dialogs()` | AWS transcripts | Dialog-specific parsing |
| `add_pdf()` | PDF documents | Direct PDF processing |
| `add_office()` | Office documents | DOCX, PPTX, XLSX support |
| `add_image()` | Image files | OCR processing |

### Text Chunking and Processing

The `add_files()` method provides extensive configuration for text processing:

```python
def add_files(self, input_folder_path=None, encoding="utf-8", chunk_size=400,
              get_images=True, get_tables=True, smart_chunking=1, max_chunk_size=600,
              table_grid=True, get_header_text=True, table_strategy=1, 
              strip_header=False, verbose_level=2, copy_files_to_library=True)
```

Key processing parameters:
- **chunk_size**: Target size for text chunks (default 400 characters)
- **smart_chunking**: Intelligent boundary detection strategy
- **max_chunk_size**: Maximum allowable chunk size
- **get_tables/get_images**: Extract structured content
- **table_strategy**: Algorithm for table processing

Sources: [llmware/library.py:546-607]()

### Document Block Schema

Each parsed document is stored as a series of "blocks" with standardized metadata:

```mermaid
graph LR
    Document["Source Document"] --> Blocks["Text Blocks"]
    
    Blocks --> BlockID["block_ID<br/>unique identifier"]
    Blocks --> DocID["doc_ID<br/>document reference"]
    Blocks --> Content["content_type<br/>text/table/image"]
    Blocks --> Text["text_search<br/>searchable content"]
    Blocks --> Meta["metadata fields<br/>coords, author, etc."]
    Blocks --> Flags["embedding_flags<br/>vector status"]
```

Sources: [llmware/library.py:71-77](), [llmware/library.py:79]()

## Database Integration

The Library class abstracts database operations through the `CollectionWriter` and `CollectionRetrieval` classes, supporting multiple database backends transparently.

### Supported Text Collection Databases

| Database | Use Case | Configuration |
|----------|----------|---------------|
| SQLite | Development, single-user | Default, no setup required |
| PostgreSQL | Production, multi-user | Requires server setup |
| MongoDB | Large-scale, distributed | Requires MongoDB instance |

### Database Operations Abstraction

```mermaid
graph TB
    subgraph "Library Database Interface"
        Library --> CollectionWriter["CollectionWriter<br/>write operations"]
        Library --> CollectionRetrieval["CollectionRetrieval<br/>read operations"]
    end
    
    subgraph "Database Abstraction Layer"
        CollectionWriter --> Writer{Database Type}
        CollectionRetrieval --> Retriever{Database Type}
    end
    
    subgraph "Database Implementations"
        Writer --> MongoWriter["MongoWriter"]
        Writer --> PGWriter["PGWriter"] 
        Writer --> SQLiteWriter["SQLiteWriter"]
        
        Retriever --> MongoRetrieval["MongoRetrieval"]
        Retriever --> PGRetrieval["PGRetrieval"]
        Retriever --> SQLiteRetrieval["SQLiteRetrieval"]
    end
    
    subgraph "Physical Databases"
        MongoWriter --> MongoDB[("MongoDB")]
        PGWriter --> Postgres[("PostgreSQL")]
        SQLiteWriter --> SQLite[("SQLite")]
        
        MongoRetrieval --> MongoDB
        PGRetrieval --> Postgres
        SQLiteRetrieval --> SQLite
    end
```

Sources: [llmware/resources.py:73-195](), [llmware/resources.py:197-269]()

### Schema and Indexing

Libraries automatically create database schemas and text indexes optimized for search and retrieval operations.

Sources: [llmware/library.py:222-228](), [llmware/configs.py:542-588]()

## Embedding Integration

The Library class provides seamless integration with vector databases through the `EmbeddingHandler`, enabling semantic search capabilities.

### Embedding Workflow

```mermaid
graph LR
    subgraph "Embedding Creation Process"
        Library --> InstallEmbedding["install_new_embedding()"]
        InstallEmbedding --> EmbeddingHandler
        EmbeddingHandler --> Model["Embedding Model<br/>text → vectors"]
        Model --> VectorDB["Vector Database<br/>store & index"]
        EmbeddingHandler --> UpdateStatus["update_embedding_status()"]
        UpdateStatus --> LibraryCard["Library Card<br/>track embedding info"]
    end
```

### Embedding Management Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `install_new_embedding()` | Create embeddings for library | `embedding_model_name`, `vector_db`, `batch_size` |
| `get_embedding_status()` | Check embedding information | Returns embedding metadata |
| `update_embedding_status()` | Update embedding records | Called automatically by system |

### Multi-Embedding Support

Libraries support multiple embeddings simultaneously, allowing different models and vector databases for the same content:

```python
# Example: Multiple embeddings on same library
library.install_new_embedding(embedding_model_name="all-MiniLM-L6-v2", vector_db="chromadb")
library.install_new_embedding(embedding_model_name="industry-bert-contracts", vector_db="milvus")
```

Sources: [llmware/library.py:889-965](), [llmware/library.py:355-405](), [llmware/library.py:407-433]()

## Configuration and Storage Paths

### Global Configuration Integration

The Library class integrates with `LLMWareConfig` for database selection and path management:

```mermaid
graph TB
    LLMWareConfig["LLMWareConfig<br/>global settings"] --> ActiveDB["get_active_db()<br/>sqlite/postgres/mongo"]
    LLMWareConfig --> Paths["Path Configuration<br/>get_library_path()"]
    
    ActiveDB --> DatabaseRouter["Database Router<br/>CollectionWriter/Retrieval"]
    Paths --> LibraryPaths["Library Directory Structure"]
    
    Library --> LLMWareConfig
    Library --> DatabaseRouter
    Library --> LibraryPaths
```

### Storage Path Structure

Base path hierarchy managed through configuration:
- **llmware_path**: Root data directory (default: `~/llmware_data/`)
- **library_path**: Account and library storage (`accounts/{account_name}/{library_name}/`)
- **model_repo_path**: Downloaded models cache
- **tmp_path**: Temporary processing files

Sources: [llmware/library.py:94-110](), [llmware/configs.py:158-195]()

## Integration with Other Components

The Library class serves as the foundation for other llmware components:

- **Query class**: Requires Library for text and semantic search operations
- **Prompt class**: Uses Library as source for RAG workflows  
- **Agent workflows**: Libraries provide document context for multi-step analysis
- **Knowledge graphs**: Built from Library content for relationship extraction

For detailed information on these integrations, see [Query](#3.4), [Prompt](#3.3), and [LLMfx](#3.6).

Sources: [llmware/library.py:41-51](), [llmware/retrieval.py:45-116](), [llmware/prompts.py:46-103]()

---

# Page: ModelCatalog

# ModelCatalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/community/community.md](docs/community/community.md)
- [docs/community/faq.md](docs/community/faq.md)
- [docs/community/join_our_community.md](docs/community/join_our_community.md)
- [docs/community/need_help.md](docs/community/need_help.md)
- [docs/community/troubleshooting.md](docs/community/troubleshooting.md)
- [docs/components/agent_inference_server.md](docs/components/agent_inference_server.md)
- [docs/components/agents.md](docs/components/agents.md)
- [docs/components/components.md](docs/components/components.md)
- [docs/components/data_stores.md](docs/components/data_stores.md)
- [docs/components/embedding_models.md](docs/components/embedding_models.md)
- [docs/components/library.md](docs/components/library.md)
- [docs/components/model_catalog.md](docs/components/model_catalog.md)
- [docs/examples/agents.md](docs/examples/agents.md)
- [docs/examples/datasets.md](docs/examples/datasets.md)
- [llmware/__init__.py](llmware/__init__.py)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



The ModelCatalog serves as the central registry and discovery mechanism for all models in llmware, providing a unified interface to access diverse model types regardless of their underlying implementation. It abstracts model loading, configuration, and instantiation across local inference engines, API services, and specialized function-calling models.

For information about using models within prompting workflows, see [Prompt](#3.3). For details about agent-based model orchestration, see [LLMfx](#3.6).

## Core Architecture and Role

The ModelCatalog acts as the primary abstraction layer in llmware's Model Prompting Pipeline, coordinating between model sources, execution environments, and application interfaces. It maintains a comprehensive registry of 150+ models including RAG-optimized models, function-calling SLIM models, and integration points for external services.

### ModelCatalog System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Prompt["Prompt Class<br/>RAG Workflows"]
        LLMfx["LLMfx Class<br/>Agent Workflows"]
        DirectAccess["Direct Model Access<br/>Custom Workflows"]
    end
    
    subgraph "ModelCatalog Core"
        MC["ModelCatalog Class<br/>models.py"]
        Registry["Model Registry<br/>model_configs.py"]
        LoaderFactory["Model Loader Factory"]
        ConfigManager["Configuration Manager"]
    end
    
    subgraph "Model Sources"
        HFRepo["HuggingFace Repository<br/>llmware/* models"]
        GGUFFiles["GGUF Model Files<br/>Quantized models"]
        APIEndpoints["API Services<br/>OpenAI, Anthropic"]
        OllamaService["Ollama Service<br/>Local models"]
        CustomModels["Custom Models<br/>User-defined"]
    end
    
    subgraph "Model Classes"
        HFGenModel["HFGenerativeModel<br/>Transformer-based"]
        GGUFGenModel["GGUFGenerativeModel<br/>GGUF inference"]
        APIModel["APIModel<br/>Remote inference"]
        SLIMModel["SLIM Models<br/>Function calling"]
        EmbedModel["Embedding Models<br/>Vector generation"]
    end
    
    Prompt --> MC
    LLMfx --> MC
    DirectAccess --> MC
    
    MC --> Registry
    MC --> LoaderFactory
    MC --> ConfigManager
    
    Registry --> HFRepo
    Registry --> GGUFFiles
    Registry --> APIEndpoints
    Registry --> OllamaService
    Registry --> CustomModels
    
    LoaderFactory --> HFGenModel
    LoaderFactory --> GGUFGenModel
    LoaderFactory --> APIModel
    LoaderFactory --> SLIMModel
    LoaderFactory --> EmbedModel
```

Sources: [README.md:60-83](), [docs/components/model_catalog.md:10-23](), [docs/components/components.md:50-75]()

## Model Types and Sources

The ModelCatalog supports multiple model categories, each optimized for specific use cases and deployment scenarios.

### Model Categories and Implementation

```mermaid
graph LR
    subgraph "Generative Models"
        BLING["BLING Models<br/>1-7B parameters<br/>RAG-optimized"]
        DRAGON["DRAGON Models<br/>Specialized analysis<br/>Larger parameters"]
        SLIM["SLIM Models<br/>Function calling<br/>Structured output"]
    end
    
    subgraph "Embedding Models"
        SentenceTransformers["Sentence Transformers<br/>all-MiniLM-L6-v2"]
        IndustryBERT["Industry BERT<br/>Domain-specific"]
        JinaAI["Jina AI Models<br/>jina-embeddings-v2"]
        APIEmbeddings["API Embeddings<br/>OpenAI, Cohere"]
    end
    
    subgraph "Implementation Types"
        LocalPyTorch["Local PyTorch<br/>HFGenerativeModel"]
        LocalGGUF["Local GGUF<br/>GGUFGenerativeModel"]
        RemoteAPI["Remote API<br/>APIModel"]
        OllamaLocal["Ollama Local<br/>OllamaModel"]
    end
    
    BLING --> LocalPyTorch
    BLING --> LocalGGUF
    DRAGON --> LocalPyTorch
    DRAGON --> LocalGGUF
    SLIM --> LocalGGUF
    
    SentenceTransformers --> LocalPyTorch
    IndustryBERT --> LocalPyTorch
    JinaAI --> LocalPyTorch
    APIEmbeddings --> RemoteAPI
```

| Model Family | Purpose | Parameter Range | Inference Mode |
|--------------|---------|----------------|----------------|
| BLING | RAG workflows, Q&A | 1-7B | CPU/GPU optimized |
| DRAGON | Analysis, extraction | 6-13B | GPU recommended |
| SLIM | Function calling, agents | 1-3B | CPU optimized |
| Industry BERT | Domain embeddings | 110M-340M | CPU/GPU |
| API Models | Production scale | Variable | Remote inference |

Sources: [README.md:14-32](), [docs/components/embedding_models.md:24-32](), [docs/examples/agents.md:59-84]()

## Registration and Discovery

The ModelCatalog provides methods for discovering available models and registering new model sources dynamically.

### Model Discovery Methods

```python
# Core discovery methods in ModelCatalog class
models = ModelCatalog().list_all_models()
generative_models = ModelCatalog().list_generative_models()
embedding_models = ModelCatalog().list_embedding_models()
local_models = ModelCatalog().list_generative_local_models()
open_source = ModelCatalog().list_open_source_models()
```

### Dynamic Model Registration

The ModelCatalog supports runtime registration of custom models from various sources:

```python
# GGUF model registration
ModelCatalog().register_gguf_model(
    model_name="custom-model",
    gguf_model_repo="TheBloke/Llama-2-13B-chat-GGUF",
    gguf_model_file_name="llama-2-13b-chat.Q2_K.gguf",
    prompt_wrapper="llama_chat"
)

# Ollama model registration  
ModelCatalog().register_ollama_model(
    model_name="llama2",
    model_type="chat",
    host="localhost",
    port=11434
)

# API model registration
ModelCatalog().register_open_chat_model(
    model_name="custom_api_model",
    api_base="http://localhost:1234/v1",
    prompt_wrapper="<INST>",
    model_type="chat"
)
```

Sources: [docs/components/model_catalog.md:41-84](), [docs/components/model_catalog.md:86-159](), [docs/community/faq.md:123-153]()

## Loading and Instantiation

The ModelCatalog abstracts the complexity of model instantiation through a unified `load_model` interface that handles different model types transparently.

### Model Loading Process

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant MC as "ModelCatalog"
    participant Registry as "Model Registry"
    participant Factory as "Model Factory"
    participant Model as "Model Instance"
    
    App->>MC: load_model("model_name")
    MC->>Registry: lookup_model_card("model_name")
    Registry-->>MC: model_configuration
    MC->>Factory: create_model(config)
    
    alt HuggingFace Model
        Factory->>Model: HFGenerativeModel(config)
    else GGUF Model
        Factory->>Model: GGUFGenerativeModel(config)
    else API Model
        Factory->>Model: APIModel(config)
    else SLIM Model
        Factory->>Model: SLIMModel(config)
    end
    
    Model-->>Factory: initialized_model
    Factory-->>MC: model_instance
    MC-->>App: ready_model
```

### Model Card Structure

Each model in the catalog maintains a standardized model card containing:

- `model_name`: Primary identifier
- `display_name`: Human-readable name
- `model_family`: Category (BLING, DRAGON, SLIM, etc.)
- `model_category`: Type (generative, embedding, chat)
- `model_location`: Source repository or path
- `context_window`: Maximum token length
- `instruction_following`: Capability flags
- `prompt_wrapper`: Template format
- `temperature_settings`: Default parameters

Sources: [docs/components/model_catalog.md:17-23](), [README.md:69-82]()

## Integration Points

The ModelCatalog integrates seamlessly with other llmware components to enable comprehensive LLM workflows.

### Component Integration Architecture

```mermaid
graph TB
    subgraph "Knowledge Pipeline"
        Library["Library<br/>Document management"]
        Query["Query<br/>Retrieval system"]
        EmbeddingHandler["EmbeddingHandler<br/>Vector operations"]
    end
    
    subgraph "ModelCatalog Integration"
        MC["ModelCatalog<br/>Central registry"]
        ModelLoader["Model Loader<br/>load_model()"]
        EmbedLoader["Embedding Loader<br/>embedding models"]
    end
    
    subgraph "Application Interfaces"
        PromptClass["Prompt Class<br/>RAG workflows"]
        LLMfxClass["LLMfx Class<br/>Agent workflows"]
        DirectInference["Direct Inference<br/>model.inference()"]
    end
    
    subgraph "Execution Environment"
        LocalCPU["Local CPU<br/>GGUF models"]
        LocalGPU["Local GPU<br/>PyTorch models"]
        RemoteAPI["Remote API<br/>Cloud services"]
        InferenceServer["LLMWare Server<br/>REST endpoint"]
    end
    
    EmbeddingHandler --> EmbedLoader
    EmbedLoader --> MC
    
    PromptClass --> ModelLoader
    LLMfxClass --> ModelLoader
    DirectInference --> ModelLoader
    ModelLoader --> MC
    
    MC --> LocalCPU
    MC --> LocalGPU
    MC --> RemoteAPI
    MC --> InferenceServer
    
    Library -.-> PromptClass
    Query -.-> PromptClass
```

### Prompt Integration

The `Prompt` class leverages ModelCatalog for RAG workflows:

```python
# Model loading through Prompt class
prompter = Prompt().load_model("llmware/bling-phi-3-gguf")
response = prompter.prompt_main("question", context="retrieved_context")

# Model discovery for Prompt workflows
prompter = Prompt().load_model("llmware/bling-tiny-llama-v0")
```

### Agent Integration

The `LLMfx` class uses ModelCatalog for function-calling models:

```python
# SLIM model loading for agents
agent = LLMfx()
agent.load_tool("sentiment")  # Loads slim-sentiment-tool
agent.load_tool("extract")    # Loads slim-extract-tool
```

Sources: [README.md:164-197](), [docs/components/agents.md:24-69](), [docs/components/agent_inference_server.md:31-41]()

## Configuration and Customization

The ModelCatalog supports extensive customization through configuration files, prompt wrappers, and runtime parameters.

### Custom Prompt Wrapper Registration

```python
# Register custom prompt format
ModelCatalog().register_new_finetune_wrapper(
    wrapper_name="my_custom_format",
    main_start="<INST>",
    llm_start="</INST>",
    system_start="<SYS>",
    system_stop="</SYS>"
)
```

### Configuration Sources

| Configuration Type | Source | Purpose |
|-------------------|--------|---------|
| Default Models | `model_configs.py` | Built-in model registry |
| Custom Models | Runtime registration | User-defined models |
| Prompt Wrappers | `global_model_finetuning_prompt_wrappers_lookup` | Format templates |
| Default Prompts | `global_default_prompt_catalog` | Standard prompts |

### GPU and Performance Configuration

```python
# Check GPU availability
gpu_status = ModelCatalog().gpu_available

# Force GPU usage for GGUF models
from llmware.gguf_configs import GGUFConfigs
GGUFConfigs().set_config("force_gpu", True)

# Custom inference backend
GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/backend")
```

Sources: [docs/components/model_catalog.md:49-61](), [docs/community/troubleshooting.md:61-81](), [docs/components/components.md:86-93]()

---

# Page: Prompt

# Prompt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



The Prompt class in llmware manages the inference process with large language models (LLMs), including pre-processing, executing, and post-processing of inferences. It provides a high-level interface for prompt engineering and context management, particularly for retrieval-augmented generation (RAG) patterns. This page covers the purpose, architecture, and usage of the Prompt class in the llmware framework.

For information about related components, see [ModelCatalog](#3.2), [Query](#3.4), and [Library](#3.1).

## Architecture Overview

The Prompt class serves as a central orchestration component in the llmware framework, connecting information retrieval (via Query) with model inference (via ModelCatalog). It manages prompt state, handles context assembly, and provides simplified interfaces for common patterns like RAG.

### Position in the llmware Framework

```mermaid
graph TD
    subgraph "llmware Framework"
        User["User"] --> |uses| P
        P["Prompt"] --> |loads model| MC["ModelCatalog"]
        P --> |uses retrieval results| Q["Query"]
        P --> |manages state| PS["PromptState"]
        P --> |organizes sources| S["Sources"]
        Q --> |searches| L["Library"]
        MC --> |interfaces with| M["Models"]
        PS --> |persists| PH["Prompt History"]
    end
    
    M --> LLM["Language Models"]
    
    subgraph "External"
        LLM
    end
```

Sources: [llmware/prompts.py:105-217](), [llmware/models.py:489-1089]()

### RAG Flow with Prompt

```mermaid
flowchart LR
    subgraph "Retrieval System"
        Library["Library"] --> Query["Query.semantic_query()"]
        Query --> QueryResults["query_results"]
    end
    
    subgraph "Prompt Context Integration"
        QueryResults --> |"add_source_query_results()"| SourceMaterials["self.source_materials"]
        SourceMaterials --> |"prompt_with_source()"| ContextualPrompt["contextualized_prompt"]
        ModelCatalog["ModelCatalog.load_model()"] --> LLMModel["self.llm_model"]
        ContextualPrompt --> |uses| LLMModel
        LLMModel --> |"model.inference()"| LLMResponse["llm_response"]
    end
    
    subgraph "State Management"
        LLMResponse --> |"register_llm_inference()"| InteractionHistory["self.interaction_history"]
        InteractionHistory --> |"PromptState.save_state()"| PromptDB["prompt_history"]
    end
    
    LLMResponse --> FinalResponse["structured_response"]
```

Sources: [llmware/prompts.py:376-517](), [llmware/prompts.py:710-807](), [llmware/resources.py:4280-4320]()

## Core Components of Prompt

The Prompt class contains several key components and utilities that work together to facilitate effective LLM interactions:

| Component | Description | Key Methods | Code Location |
|-----------|-------------|-------------|---------------|
| **Model Management** | Loads and configures LLMs from ModelCatalog | `load_model()`, `set_inference_parameters()` | [llmware/prompts.py:221-264]() |
| **Source Management** | Handles context from Library, Query, files, web | `add_source_query_results()`, `add_source_new_query()`, `add_source_document()` | [llmware/prompts.py:376-517]() |
| **Inference Execution** | Executes LLM calls with context integration | `prompt()`, `prompt_with_source()`, `function_call()` | [llmware/prompts.py:710-807]() |
| **State Persistence** | Manages conversation and prompt history | `save_state()`, `load_state()`, `register_llm_inference()` | [llmware/prompts.py:265-345]() |
| **Context Assembly** | Packages sources into model-ready format | `Sources.package_source()`, batch management | [llmware/util.py:3234-3420]() |

Sources: [llmware/prompts.py:46-217](), [llmware/util.py:3234-3420](), [llmware/resources.py:4280-4320]()

## Initializing a Prompt

The Prompt constructor supports multiple initialization patterns for different use cases:

```python
# Basic initialization
prompt = Prompt()

# With specific model
prompt = Prompt(llm_name="bling-phi-3-onnx")

# With Library for RAG workflows
prompt = Prompt(library=my_library)

# Loading existing prompt state
prompt = Prompt(prompt_id="existing_prompt_123")

# Full configuration
prompt = Prompt(
    llm_name="gpt-4-turbo",
    library=my_library,
    account_name="my_account",
    temperature=0.3,
    prompt_wrapper="human_bot",
    instruction_following=True
)
```

### Constructor Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `llm_name` | str | Model name from ModelCatalog | None |
| `tokenizer` | object | Custom tokenizer instance | None |
| `model_card` | dict | Model configuration dictionary | None |
| `library` | Library | Library object for RAG workflows | None |
| `account_name` | str | Account identifier for state management | "llmware" |
| `prompt_id` | int | ID to load existing prompt state | None |
| `temperature` | float | Model inference temperature | 0.3 |
| `prompt_wrapper` | str | Prompt formatting template | "human_bot" |

The constructor initializes `self.prompt_id` via `PromptState`, sets up `self.source_materials` list, and configures the `self.interaction_history` tracker.

Sources: [llmware/prompts.py:105-217](), [llmware/resources.py:4280-4320]()
</old_str>

<old_str>
## Prompt Execution and Inference

The Prompt class provides multiple execution methods that interface with the loaded model:

### Core Execution Methods

```mermaid
graph TD
    subgraph "Execution Methods"
        BasicPrompt["prompt(query)"]
        SourcePrompt["prompt_with_source(query)"]
        FunctionCall["function_call(function_name)"]
    end
    
    subgraph "Context Assembly"
        SourcePrompt --> SourcesPackage["Sources.package_source()"]
        SourcesPackage --> ContextualPrompt["contextualized_prompt_text"]
    end
    
    subgraph "Model Interface"
        BasicPrompt --> ModelInference["self.llm_model.inference()"]
        ContextualPrompt --> ModelInference
        FunctionCall --> ModelInference
        ModelInference --> ModelResponse["model_response"]
    end
    
    subgraph "Response Processing"
        ModelResponse --> RegisterInference["register_llm_inference()"]
        RegisterInference --> InteractionHistory["self.interaction_history"]
        RegisterInference --> DialogTracker["self.dialog_tracker"]
    end
```

### Execution Examples

```python
# Basic inference without context
response = prompt.prompt("What is machine learning?")

# RAG inference with source context
response = prompt.prompt_with_source(
    "Summarize the key contract terms.",
    prompt_prefix="Based on the following documents:",
    prompt_type="summarize",
    evidence_format_type="text"
)

# Function calling with SLIM models
response = prompt.function_call("extract", 
    params={"text": "document_text", "function": "key_terms"})
```

### Response Structure

The response dictionary contains:

| Key | Type | Description | Source |
|-----|------|-------------|--------|
| `llm_response` | str | Model's generated text | `self.llm_model.inference()` |
| `usage` | dict | Token usage statistics | Model response metadata |
| `instruction` | str | Final formatted prompt sent to model | `prompt_with_source()` assembly |
| `evidence` | list | Source materials used | `self.source_materials` |
| `time_stamp` | str | Inference execution time | `Utilities.get_current_time_now()` |

Sources: [llmware/prompts.py:710-807](), [llmware/prompts.py:846-890](), [llmware/util.py:632-665]()
</old_str>
<new_str>
## Loading Models

The Prompt class integrates with `ModelCatalog` to load and configure language models:

### ModelCatalog Integration

```mermaid
graph TD
    Prompt["Prompt.load_model()"] --> ModelCatalog["ModelCatalog.load_model()"]
    ModelCatalog --> ModelLookup["_ModelRegistry.get_model_list()"]
    ModelLookup --> ModelClass["model_family class"]
    ModelClass --> ModelInstance["self.llm_model"]
    ModelInstance --> ContextWindow["self.context_window_size"]
    
    subgraph "Supported Model Types"
        GGUF["GGUFGenerativeModel"]
        HF["HFGenerativeModel"] 
        API["OpenAIGenModel/ClaudeModel"]
        ONNX["ONNXGenerativeModel"]
    end
    
    ModelClass --> GGUF
    ModelClass --> HF
    ModelClass --> API
    ModelClass --> ONNX
```

### Loading Patterns

```python
# Load from ModelCatalog registry
prompt.load_model("bling-phi-3-onnx")

# Load API-based models with key
prompt.load_model("gpt-4-turbo", api_key="your-api-key")

# Configure inference parameters
prompt.set_inference_parameters(
    temperature=0.7, 
    llm_max_output_len=500,
    use_gpu=True,
    sample=True
)

# Access loaded model
model_info = prompt.llm_model.model_name
context_size = prompt.context_window_size
```

The `load_model()` method sets `self.llm_model` using `ModelCatalog.load_model()` and updates `self.context_window_size` from the model's `max_input_len` attribute.

Sources: [llmware/prompts.py:221-264](), [llmware/models.py:489-576](), [llmware/models.py:1117-1350]()
</old_str>

<old_str>
### State Management Architecture

```mermaid
graph TD
    subgraph "Prompt Instance State"
        PromptID["self.prompt_id"]
        InteractionHistory["self.interaction_history"]
        DialogTracker["self.dialog_tracker"] 
        SourceMaterials["self.source_materials"]
    end
    
    subgraph "Persistence Layer"
        PromptState["PromptState"]
        PromptDB["prompt_history collection"]
        PromptState --> PromptDB
    end
    
    subgraph "State Operations"
        SaveState["save_state()"]
        LoadState["load_state(prompt_id)"]
        RegisterInference["register_llm_inference()"]
    end
    
    PromptID --> PromptState
    InteractionHistory --> SaveState
    SaveState --> PromptState
    LoadState --> InteractionHistory
    RegisterInference --> InteractionHistory
    RegisterInference --> DialogTracker
```

The `self.interaction_history` list maintains the complete conversation state, while `self.dialog_tracker` extracts prompt-response pairs for conversational interfaces. Each interaction is registered via `register_llm_inference()` and persisted through `PromptState.save_state()`.

Sources: [llmware/prompts.py:162-182](), [llmware/resources.py:4280-4320]()
</old_str>
<new_str>
## Context Source Integration

The Prompt class provides multiple methods to populate `self.source_materials` for RAG workflows:

### Source Addition Methods

| Method | Source Type | Integration Point | Code Location |
|--------|-------------|-------------------|---------------|
| `add_source_query_results()` | Query results from Library | `Query.semantic_query()` | [llmware/prompts.py:376-391]() |
| `add_source_new_query()` | Direct Library query | `Query` class methods | [llmware/prompts.py:393-422]() |
| `add_source_document()` | File parsing | `Parser.parse_one()` | [llmware/prompts.py:424-461]() |
| `add_source_library()` | Complete Library | `CollectionRetrieval.get_whole_collection()` | [llmware/prompts.py:463-485]() |
| `add_source_wikipedia()` | Wikipedia API | `WikiKnowledgeBase.get_article()` | [llmware/prompts.py:487-517]() |

### Context Processing Flow

```mermaid
graph TD
    subgraph "Source Input Methods"
        QueryResults["add_source_query_results(query_results)"]
        NewQuery["add_source_new_query(library, query)"]
        Document["add_source_document(file_path)"]
        Library["add_source_library(library_name)"]
    end
    
    subgraph "Context Processing"
        QueryResults --> SourceMaterials["self.source_materials.append()"]
        NewQuery --> QueryExecution["Query.semantic_query()"] 
        QueryExecution --> SourceMaterials
        Document --> ParserExecution["Parser.parse_one()"]
        ParserExecution --> SourceMaterials
        Library --> CollectionRetrieval["CollectionRetrieval.get_whole_collection()"]
        CollectionRetrieval --> SourceMaterials
    end
    
    subgraph "Context Assembly"
        SourceMaterials --> BatchPackaging["Sources.package_source()"]
        BatchPackaging --> ContextText["formatted_context_text"]
        ContextText --> PromptWithSource["prompt_with_source()"]
    end
```

### Source Material Structure

Each entry in `self.source_materials` contains:

```python
{
    "batch_id": "unique_batch_identifier",
    "text": "concatenated_source_text", 
    "batch_metadata": [  # List of source metadata
        {"doc_ID": 1, "block_ID": 1, "file_source": "doc1.pdf"},
        {"doc_ID": 1, "block_ID": 2, "file_source": "doc1.pdf"}
    ],
    "batch_stats": {"sources": 2, "tokens": 450}
}
```

Sources: [llmware/prompts.py:376-517](), [llmware/util.py:3234-3420](), [llmware/retrieval.py:45-170]()

## Loading Models

The Prompt class allows loading language models either from the llmware ModelCatalog or directly from Hugging Face:

```python
# Load from ModelCatalog (recommended approach)
prompt.load_model("bling-phi-3-onnx")

# Load with API key for API-based models
prompt.load_model("gpt-4-turbo", api_key="your-api-key")

# Set inference parameters
prompt.set_inference_parameters(temperature=0.7, llm_max_output_len=500)
```

The `load_model` method supports numerous parameters for fine-tuning model behavior, including GPU usage, sampling strategy, and maximum output length.

Sources: [llmware/prompts.py:221-255](), [llmware/prompts.py:257-264]()

## Managing Context Sources

Prompt provides several methods to add context sources for RAG:

```python
# Add context from a query
prompt.add_source_new_query(library, query="contract duration", query_type="semantic")

# Add context from previous query results
prompt.add_source_query_results(query_results)

# Add context from an entire library (for small libraries)
prompt.add_source_library("my_small_library")

# Add context from Wikipedia
prompt.add_source_wikipedia("quantum computing", article_count=2)

# Add context from a file
prompt.add_source_file("/path/to/document.pdf")

# Add context as raw text
prompt.add_source_text("This is important context for the model.")
```

Each of these methods populates the `source_materials` list which is then used during the inference process.

Sources: [llmware/prompts.py:360-517]()

### Class Architecture and Dependencies

```mermaid
classDiagram
    class Prompt {
        +library: Library
        +llm_model: BaseModel
        +llm_name: str
        +context_window_size: int
        +source_materials: list
        +interaction_history: list
        +dialog_tracker: list
        +prompt_id: str
        +account_name: str
        +temperature: float
        +load_model(model_name, api_key)
        +add_source_query_results(query_results)
        +add_source_new_query(library, query)
        +prompt_with_source(query, prompt_prefix)
        +save_state()
        +load_state(prompt_id)
        +register_llm_inference(response)
    }
    
    class ModelCatalog {
        +load_model(model_name)
        +get_model_list()
    }
    
    class PromptState {
        +save_state(prompt_obj)
        +load_state(prompt_id) 
        +issue_new_prompt_id()
        +register_interaction(interaction)
    }
    
    class Sources {
        +package_source(source_materials)
        +format_source_text(sources, format_type)
    }
    
    class Query {
        +semantic_query(query, result_count)
        +text_query(query)
    }
    
    Prompt --> ModelCatalog: loads models
    Prompt --> PromptState: manages state  
    Prompt --> Sources: formats context
    Prompt --> Query: retrieves context
    Prompt --> Library: accesses documents
```

Sources: [llmware/prompts.py:105-217](), [llmware/models.py:489-576](), [llmware/resources.py:4280-4320](), [llmware/util.py:3234-3420]()

## Managing Prompt History and State

Prompt objects maintain state across interactions:

```python
# Save current prompt state
prompt.save_state()

# Load a previous prompt state
prompt.load_state(prompt_id="12345")

# Get current conversation history
history = prompt.get_current_history()

# Clear history (start fresh)
prompt.clear_history()

# Clear source materials only
prompt.clear_source_materials()
```

The state includes the interaction history, dialog tracker, and source materials, allowing for stateful conversations.

Sources: [llmware/prompts.py:265-345]()

## Quality Checking

The Prompt class integrates with QualityCheck to verify response accuracy:

```python
response = prompt.prompt_with_source("What is the contract duration?")
quality_result = prompt.check_quality(response)
```

This checks whether the model's response is accurately supported by the provided source materials.

Sources: [llmware/prompts.py:1183-1227]()

## Internal Structure

### Prompt State Components

```mermaid
classDiagram
    class Prompt {
        +library: Library
        +llm_model: BaseModel
        +context_window_size: int
        +source_materials: list
        +interaction_history: list
        +dialog_tracker: list
        +prompt_id: string
        +load_model()
        +add_source_query_results()
        +prompt_with_source()
        +save_state()
        +load_state()
    }
    
    class PromptState {
        +save_state()
        +load_state()
        +register_interaction()
        +issue_new_prompt_id()
    }
    
    class Sources {
        +package_source()
        +format_source_text()
    }
    
    Prompt --> PromptState: uses
    Prompt --> Sources: uses
```

Sources: [llmware/prompts.py:46-108](), [llmware/prompts.py:265-345](), [llmware/util.py]()

### Source Materials Structure

The source materials in the Prompt class are structured as a list of dictionaries, with each dictionary containing:

- `batch_id`: Unique identifier for the batch
- `text`: The actual source text content
- `batch_metadata`: Metadata about the sources (e.g., document ID, page number)
- `batch_stats`: Statistical information about the batch

This structure allows for tracking the provenance of information and providing evidence for responses.

Sources: [llmware/prompts.py:192-200]()

## Best Practices

1. **Clear Sources Between Unrelated Queries**: Use `clear_source_materials()` when switching topics to prevent context contamination.

2. **Select Appropriate Result Count**: When using `add_source_new_query()`, adjust the `result_count` based on context window size and complexity.

3. **Use Appropriate Prompt Wrappers**: Different models require different prompt formatting. The `prompt_wrapper` parameter helps configure this correctly.

4. **Save and Load States for Long Conversations**: For multi-turn conversations, use `save_state()` and `load_state()` to maintain continuity.

5. **Combine with Query Filtering**: For precise RAG responses, use Query's filtering capabilities before adding query results to Prompt.

Sources: [llmware/prompts.py:288-293](), [llmware/prompts.py:360-375]()

## Examples

### Basic RAG Example

```python
from llmware.library import Library
from llmware.retrieval import Query
from llmware.prompts import Prompt

# Create and populate a library
library = Library().create_new_library("contract_library")
library.add_files("/path/to/contracts/")

# Create a prompt and load a model
prompt = Prompt()
prompt.load_model("bling-phi-3-onnx")

# Add source context from a query
prompt.add_source_new_query(
    library, 
    query="termination clause", 
    query_type="semantic", 
    result_count=5
)

# Generate a response with the sources
response = prompt.prompt_with_source(
    "Summarize the key points about contract termination.",
    prompt_prefix="Based on these contract excerpts:",
    prompt_type="summarize"
)

print(response["llm_response"])
```

### Conversation with History

```python
prompt = Prompt()
prompt.load_model("gpt-4-turbo", api_key="your-api-key")

# First interaction
response1 = prompt.prompt("What is machine learning?")

# Follow-up question (uses conversation history)
response2 = prompt.prompt("What are its main applications?")

# Save state for later continuation
prompt.save_state()
prompt_id = prompt.prompt_id
```

Sources: [llmware/prompts.py:710-744](), [llmware/prompts.py:265-345]()

## Conclusion

The Prompt class is a central component in the llmware framework that orchestrates the interaction between information retrieval and language model inference. It provides a flexible and powerful interface for implementing RAG patterns and managing context-aware conversations with LLMs. By handling the complexities of source management, prompt formatting, and state tracking, it allows developers to focus on the business logic of their applications.

---

# Page: Query

# Query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



The Query component in LLMware is responsible for information retrieval from Library collections. It provides a unified interface for executing different types of queries against stored documents, including text-based, semantic (embedding-based), and hybrid approaches. This page documents the Query class implementation, its capabilities, and how it integrates with the larger LLMware retrieval-augmented generation (RAG) pipeline.

For information about embedding creation, see [Embeddings](#3.5). For information about prompt context management, see [Prompt](#3.3).

## Query in LLMware Architecture

The Query component is one of the core building blocks in the LLMware architecture. It serves as the retrieval engine that finds relevant information from Libraries that can be used to provide context for large language models.

```mermaid
graph TD
    User[("User/Application")] --> |"asks question"| Q["Query"]
    
    subgraph "Query Component"
        Q --> TQ["TextQuery"]
        Q --> SQ["SemanticQuery"]
        Q --> HQ["HybridQuery"]
    end
    
    TQ --> |"searches"| CR["CollectionRetrieval"]
    SQ --> |"searches"| EH["EmbeddingHandler"]
    HQ --> |"combines"| TQ
    HQ --> |"combines"| SQ
    
    CR --> |"accesses"| CDB[("Collection Database\n(MongoDB/SQLite/Postgres)")]
    EH --> |"accesses"| VDB[("Vector Database\n(Milvus/pgvector/ChromaDB/etc)")]
    
    Q --> |"returns results to"| P["Prompt"]
    P --> |"sends to"| LLM["LLM"]
    LLM --> |"generates"| Response["Response"]
```

Sources: [llmware/retrieval.py:45-192](), [llmware/models.py:15-16](), [llmware/library.py:15-21]()

## Query Class Overview

The Query class serves as a unified interface to retrieve information from a Library collection. It abstracts away the complexities of different retrieval mechanisms while providing flexibility to choose the most appropriate method for different use cases.

### Key Capabilities

1. **Multiple Query Types**: Supports text-based, semantic (embedding-based), and hybrid approaches
2. **Query State Management**: Maintains query history and results for reference
3. **Result Formatting**: Customizable output of query results
4. **Document Filtering**: Ability to restrict queries to specific documents

### Class Structure

```mermaid
classDiagram
    class Query {
        +library: Library
        +embedding_model: Model
        +search_mode: str
        +query_id: str
        +results: list
        +query_history: list
        +query(query, query_type, result_count)
        +text_query(query, exact_mode, result_count)
        +semantic_query(query, result_count)
        +hybrid_query(query, query_blend, result_count)
        +register_query(retrieval_dict)
        +load_query_state(query_id)
        +save_query_state()
    }
    
    Query --> Library: uses
    Query --> EmbeddingHandler: uses for semantic search
    Query --> CollectionRetrieval: uses for text search
    Query --> QueryState: maintains state
```

Sources: [llmware/retrieval.py:45-119](), [llmware/retrieval.py:393-420]()

## Initialization

To create a Query object, you must pass a Library object. Optionally, you can specify the embedding model, vector database, and other parameters to control how queries are executed.

```python
query = Query(
    library,                       # Required: Library object
    embedding_model=None,          # Optional: Pre-loaded embedding model
    embedding_model_name=None,     # Optional: Name of embedding model to load
    vector_db=None,                # Optional: Vector DB to use
    query_mode=None,               # Optional: Force "text" or "semantic" mode
    save_history=True              # Optional: Whether to save query history
)
```

The Query initialization process:
1. Validates the library object
2. Checks if embeddings are available for the library
3. Sets the default search mode based on embedding availability
4. Loads the embedding model if needed
5. Creates a new query ID for state tracking

Sources: [llmware/retrieval.py:118-264]()

## Query Types

### Text Query

Text queries perform direct text searches against the collection database using the built-in text indexing capabilities of the underlying database (MongoDB, SQLite, or PostgreSQL).

```python
results = query.text_query(
    "contract termination clause",  # Query string
    exact_mode=False,               # Whether to require exact match
    result_count=20                 # Number of results to return
)
```

Text queries are:
- Fast and efficient for keyword matching
- Useful when looking for specific terms or phrases
- Available for all libraries, regardless of embedding status

Sources: [llmware/retrieval.py:422-441]()

### Semantic Query

Semantic queries use embeddings to find content based on meaning rather than exact keyword matches. This requires the library to have embeddings installed.

```python
results = query.semantic_query(
    "what happens if the agreement ends early",  # Query string
    result_count=20,                             # Number of results to return
    embedding_distance_threshold=0.8             # Maximum distance to consider relevant
)
```

Semantic queries are:
- Better at understanding intent and context
- Capable of finding relevant information even when the exact terms differ
- Require embedding installation on the library

Sources: [llmware/retrieval.py:598-639]()

### Hybrid Query

Hybrid queries combine both text and semantic search approaches, allowing for balance between precision and recall.

```python
results = query.hybrid_query(
    "damages for contract breach",  # Query string
    query_blend="append",           # How to blend results (append, merge, text_first)
    result_count=20                 # Number of results to return
)
```

Hybrid queries are:
- More comprehensive, capturing both keyword matches and semantic relevance
- Customizable through different blending strategies
- Ideal for complex information needs

Sources: [llmware/retrieval.py:667-754]()

## Query Workflow

```mermaid
sequenceDiagram
    participant User
    participant Query
    participant CollectionRetrieval
    participant EmbeddingHandler
    participant VectorDB
    participant CollectionDB
    
    User->>Query: query("contract termination")
    
    alt Text Query
        Query->>CollectionRetrieval: basic_query("contract termination")
        CollectionRetrieval->>CollectionDB: execute text search
        CollectionDB-->>CollectionRetrieval: return results
        CollectionRetrieval-->>Query: return cursor
    else Semantic Query
        Query->>Query: load_embedding_model()
        Query->>EmbeddingHandler: create query embedding vector
        EmbeddingHandler->>VectorDB: search_index(vector)
        VectorDB-->>EmbeddingHandler: return similar vectors
        EmbeddingHandler-->>Query: return vector search results
        Query->>CollectionRetrieval: lookup blocks by IDs
        CollectionRetrieval->>CollectionDB: retrieve blocks
        CollectionDB-->>CollectionRetrieval: return blocks
        CollectionRetrieval-->>Query: return block data
    end
    
    Query->>Query: format results
    Query->>Query: register_query(results)
    Query-->>User: return results
```

Sources: [llmware/retrieval.py:393-441](), [llmware/retrieval.py:598-639]()

## Result Formatting

Query results are formatted as a list of dictionaries with each entry representing a matching document chunk from the library. Results contain metadata about the source document and relevance scores.

Standard result fields include:
- `text`: The text content of the result
- `file_source`: The source filename
- `page_num`: Page number in the source document
- `doc_ID`: Document identifier
- `block_ID`: Block identifier 
- `score`/`similarity`/`distance`: Relevance metrics

You can customize which fields to include in results using:

```python
query.set_output_keys(["text", "file_source", "page_num", "score", "doc_ID"])
```

Sources: [llmware/retrieval.py:293-317]()

## Query State Management

The Query class maintains a state that tracks query history and results. This is useful for building conversational applications or for analyzing query patterns.

```python
# Save current query state
query.save_query_state()

# Load a previous query state
query.load_query_state(query_id)

# Clear the query state
query.clear_query_state()

# Get the current state as a dictionary
state_dict = query.dump_current_query_state()
```

The query state includes:
- Query ID
- Query history (previous queries)
- Results
- Document IDs and filenames accessed

Sources: [llmware/retrieval.py:334-392]()

## Integration with RAG Pipeline

The Query component plays a vital role in the Retrieval Augmented Generation (RAG) pipeline. It serves as the retrieval engine that finds relevant context from a knowledge base to inform LLM responses.

```mermaid
flowchart LR
    subgraph "User Interaction"
        Q["User Query"]
    end
    
    subgraph "Retrieval (Query)"
        Q --> T["text_query()"]
        Q --> S["semantic_query()"]
        Q --> H["hybrid_query()"]
        
        T & S --> R["Results"]
        H --> R
    end
    
    subgraph "Prompt Construction"
        R --> PS["Prompt.add_source_query_results()"]
        PS --> P["Prompt with Context"]
    end
    
    subgraph "Generation"
        P --> LLM["LLM"]
        LLM --> Response["Response"]
    end
```

Typical RAG workflow:
1. User query is received
2. Query component retrieves relevant content from the Library
3. Prompt class formats the query and retrieved content for the LLM
4. LLM generates a response based on the query and retrieved context

Sources: [llmware/retrieval.py:15-22]()

## Advanced Usage

### Document Filtering

You can restrict queries to specific documents using document filters:

```python
# Filter by document IDs
results = query.text_query_with_document_filter(
    "termination clause",
    doc_filter={"doc_ID": [1, 2, 3]}
)

# Filter by filenames
results = query.text_query_with_document_filter(
    "termination clause",
    doc_filter={"file_source": ["contract1.pdf", "contract2.pdf"]}
)
```

Sources: [llmware/retrieval.py:442-476]()

### Custom Semantic Distance Thresholds

For semantic queries, you can adjust the distance threshold to control result quality:

```python
# More strict matching (only very similar results)
results = query.semantic_query(
    "breach of contract",
    embedding_distance_threshold=0.7
)

# More lenient matching (more results, potentially less relevant)
results = query.semantic_query(
    "breach of contract",
    embedding_distance_threshold=0.9
)
```

Sources: [llmware/retrieval.py:598-639]()

### Combining with Library Queries

You can use Library filtering capabilities before querying to narrow down the document set:

```python
# Get specific subset of documents
filtered_library = query.library.filter_by_metadata("contract_type", "NDA")

# Create new query instance with filtered library
filtered_query = Query(filtered_library)

# Execute query on the filtered set
results = filtered_query.query("confidentiality provisions")
```

## Usage Examples

### Basic Query

```python
from llmware.library import Library
from llmware.retrieval import Query

# Load a library
library = Library().load_library("contracts_library")

# Create a query object
query = Query(library)

# Execute a basic query using the default mode
results = query.query("termination clause", result_count=5)

# Print the results
for result in results:
    print(f"Source: {result['file_source']}, Page: {result['page_num']}")
    print(result['text'])
    print("-" * 50)
```

### Semantic Search with Custom Embedding Model

```python
from llmware.library import Library
from llmware.retrieval import Query
from llmware.models import ModelCatalog

# Load a library
library = Library().load_library("contracts_library")

# Create a query with a specific embedding model
query = Query(
    library=library,
    embedding_model_name="all-MiniLM-L6-v2",
    vector_db="milvus"
)

# Run a semantic query
results = query.semantic_query(
    "what happens if someone breaks the agreement", 
    result_count=5
)

# Print the results
for result in results:
    print(f"Similarity: {result['similarity']:.2f}")
    print(result['text'])
    print("-" * 50)
```

### Hybrid Query with Result Blending

```python
from llmware.library import Library
from llmware.retrieval import Query

# Load a library
library = Library().load_library("contracts_library")

# Create a query object
query = Query(library)

# Execute a hybrid query that combines semantic and text results
results = query.hybrid_query(
    "penalty for late payment",
    query_blend="merge",  # Options: append, merge, text_first
    result_count=10
)

# Print the results
for result in results:
    print(f"Score: {result.get('score', result.get('similarity', 0)):.2f}")
    print(result['text'])
    print("-" * 50)
```

Sources: [llmware/retrieval.py:393-420](), [llmware/retrieval.py:598-639](), [llmware/retrieval.py:667-754]()

---

# Page: Embeddings

# Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)
- [tests/embeddings/test_all_embedding_dbs.py](tests/embeddings/test_all_embedding_dbs.py)
- [tests/embeddings/test_embedding_model_load.py](tests/embeddings/test_embedding_model_load.py)
- [tests/embeddings/test_install_embeddings.py](tests/embeddings/test_install_embeddings.py)
- [tests/run-tests.py](tests/run-tests.py)

</details>



This document describes the embedding system in the llmware framework, which handles vector representations of text chunks for semantic search and retrieval operations. The embedding system provides a unified interface to various vector databases and manages the synchronization between text collections and vector stores. For information about querying embeddings, see [Query](#3.4). For information about models that generate embeddings, see [Models](#4).

## 1. Overview

The embedding system serves as the bridge between natural language text and vector representations that enable semantic search. It provides:

1. A unified interface for interacting with multiple vector databases
2. Methods for creating, searching, and deleting vector embeddings
3. Synchronization between text collections and their vector representations
4. Support for incremental updates to embeddings

### Embedding System Architecture

```mermaid
graph TD
    Library[Library] --> |"install_new_embedding()"| EmbeddingHandler[EmbeddingHandler]
    
    EmbeddingHandler --> |"create_new_embedding()"| create[create_new_embedding]
    EmbeddingHandler --> |"search_index()"| search[search_index]
    EmbeddingHandler --> |"delete_index()"| delete[delete_index]
    
    create & search & delete --> |"_load_embedding_db()"| load[_load_embedding_db]
    
    load --> |"VectorDBRegistry().get_vector_db_list()"| registry[VectorDBRegistry]
    
    registry --> milvus[EmbeddingMilvus]
    registry --> faiss[EmbeddingFAISS]
    registry --> lancedb[EmbeddingLanceDB]
    registry --> pinecone[EmbeddingPinecone]
    registry --> neo4j[EmbeddingNeo4j]
    registry --> chromadb[EmbeddingChromaDB]
    registry --> qdrant[EmbeddingQdrant]
    registry --> redis[EmbeddingRedis]
    registry --> pgvector[EmbeddingPGVector]
    registry --> mongoatlas[EmbeddingMongoAtlas]
    
    milvus & faiss & lancedb & pinecone & neo4j & chromadb & qdrant & redis & pgvector & mongoatlas --> utils[_EmbeddingUtils]
    
    utils --> |"get_blocks_cursor()"| CollectionRetrieval[CollectionRetrieval]
    utils --> |"update_text_index()"| CollectionWriter[CollectionWriter]
```

Sources: [llmware/embeddings.py:84-102](), [llmware/embeddings.py:161-182](), [llmware/embeddings.py:203-233](), [llmware/configs.py:32-33]()

## 2. Core Components

### 2.1 EmbeddingHandler

The `EmbeddingHandler` class provides the main interface for embedding-related operations. It acts as a factory and router that loads the appropriate vector database implementation based on the `embedding_db` parameter.

Key methods:
- `create_new_embedding(embedding_db, model, doc_ids=None, batch_size=500)` - Creates embeddings and stores them
- `search_index(query_vector, embedding_db, model, sample_count=10)` - Searches for similar vectors
- `delete_index(embedding_db, model_name, embedding_dims)` - Removes an embedding index
- `_load_embedding_db(embedding_db, model=None, model_name=None, embedding_dims=None)` - Dynamic loading of vector database classes

The `EmbeddingHandler` uses the `VectorDBRegistry` to dynamically import and instantiate the correct vector database implementation class.

```python
# EmbeddingHandler routes to specific vector DB implementations
embedding_handler = EmbeddingHandler(library)
embedding_summary = embedding_handler.create_new_embedding(
    embedding_db="milvus", 
    model=embedding_model,
    doc_ids=None,  # Optional: specific document IDs to embed
    batch_size=500
)
```

Sources: [llmware/embeddings.py:84-102](), [llmware/embeddings.py:110-133](), [llmware/embeddings.py:135-147](), [llmware/embeddings.py:149-159](), [llmware/embeddings.py:161-182]()

### 2.2 _EmbeddingUtils

The `_EmbeddingUtils` class provides utility functions used by all vector database implementations, including:

- Creating safe collection names for vector databases
- Creating database-specific keys
- Managing the cursor for text blocks to be embedded
- Generating embedding summaries
- Updating and querying the text collection index

It serves as a bridge between the vector databases and the text collection databases.

Sources: [llmware/embeddings.py:203-350]()

### 2.3 Vector Database Implementations

Each supported vector database has its own implementation class that inherits from a common pattern:

- `EmbeddingMilvus` - Implementation for Milvus vector database
- `EmbeddingFAISS` - Implementation for FAISS local vector indices
- `EmbeddingLanceDB` - Implementation for LanceDB
- And others (ChromaDB, Neo4j, Qdrant, Pinecone, Redis, pgvector, and MongoDB Atlas)

Each implementation handles the specifics of connecting to the database, creating indexes, storing vectors, and searching for similar vectors.

Sources: [llmware/embeddings.py:351-660](), [llmware/embeddings.py:661-852](), [llmware/embeddings.py:855-1059]()

## 3. Embedding Creation Process

The embedding creation process involves:

1. Loading the embedding model
2. Retrieving text chunks from the collection database
3. Converting text to vector embeddings in batches
4. Storing these vectors in the selected vector database
5. Updating the text collection to track which chunks have been embedded

```mermaid
sequenceDiagram
    participant L as "Library"
    participant EH as "EmbeddingHandler"
    participant VDB as "Vector Database Class"
    participant EM as "Embedding Model"
    participant CR as "CollectionRetrieval"
    participant CW as "CollectionWriter"
    
    L->>EH: install_new_embedding(model, vector_db)
    EH->>EH: _load_embedding_db(vector_db, model)
    EH->>VDB: create_new_embedding(doc_ids, batch_size)
    VDB->>CR: get_blocks_cursor(doc_ids)
    CR-->>VDB: cursor, num_blocks
    
    loop For each batch
        VDB->>CR: pull batch of blocks
        CR-->>VDB: block data (text)
        VDB->>EM: embedding(text)
        EM-->>VDB: vectors
        VDB->>VDB: store vectors
        VDB->>CW: update_text_index(block_ids)
    end
    
    VDB-->>EH: embedding_summary
    EH->>L: update_embedding_status(...)
```

Sources: [llmware/embeddings.py:110-133](), [llmware/embeddings.py:495-565]()

### 3.1 Tracking Progress

The embedding system tracks progress through the `Status` class, which allows:

- Monitoring embedding progress in real-time
- Reporting percentage completion
- Error handling and status reporting

This is particularly useful for long-running embedding jobs on large document collections.

Sources: [llmware/embeddings.py:502-503](), [llmware/embeddings.py:553]()

## 4. Embedding Search Process

The search process involves:

1. Converting a query text into a vector embedding
2. Searching the vector database for similar vectors
3. Retrieving the corresponding text chunks from the collection database
4. Returning results sorted by relevance (vector distance)

```mermaid
sequenceDiagram
    participant Q as "Query"
    participant EH as "EmbeddingHandler"
    participant EM as "Embedding Model"
    participant VDB as "Vector Database Class"
    participant CR as "CollectionRetrieval"
    
    Q->>EM: embedding(query_text)
    EM-->>Q: query_vector
    Q->>EH: search_index(query_vector, vector_db, model)
    EH->>VDB: search_index(query_vector, sample_count)
    VDB->>VDB: search vector database
    VDB->>CR: lookup_text_index(ids)
    CR-->>VDB: block data
    VDB-->>EH: results with distances
    EH-->>Q: block list with distances
```

Sources: [llmware/embeddings.py:135-147](), [llmware/embeddings.py:567-641]()

## 5. Supported Vector Databases

The llmware framework supports multiple vector databases, each with its own strengths and use cases:

| Vector Database | Class Name | Storage Type | Best For |
|-----------------|------------|--------------|----------|
| Milvus | `EmbeddingMilvus` | Local/Remote | Production environments |
| FAISS | `EmbeddingFAISS` | Local files | Offline usage, no dependencies |
| LanceDB | `EmbeddingLanceDB` | Local files | Simple setup, good performance |
| ChromaDB | `EmbeddingChromaDB` | Local files | Easy setup, development |
| Neo4j | `EmbeddingNeo4j` | Remote | Graph relationships |
| Qdrant | `EmbeddingQdrant` | Local/Remote | Production-ready similarity search |
| Pinecone | `EmbeddingPinecone` | Remote | Managed service, scaling |
| Redis | `EmbeddingRedis` | Remote | Low-latency applications |
| pgvector | `EmbeddingPGVector` | Remote | PostgreSQL integration |
| MongoDB Atlas | `EmbeddingMongoAtlas` | Remote | MongoDB integration |

Sources: [llmware/embeddings.py:106-107](), [tests/embeddings/test_all_embedding_dbs.py:19-120]()

### 5.1 Vector Database Registration

Vector databases are registered through the `VectorDBRegistry` which maintains a mapping between database names and their implementations. The `EmbeddingHandler` uses `VectorDBRegistry().get_vector_db_list()` to get the available vector databases.

#### Vector Database Registry Structure

```mermaid
graph TD
    VectorDBRegistry[VectorDBRegistry] --> |"get_vector_db_list()"| supported_dbs[supported_embedding_dbs]
    
    supported_dbs --> milvus_entry["milvus: {module: llmware.embeddings, class: EmbeddingMilvus}"]
    supported_dbs --> faiss_entry["faiss: {module: llmware.embeddings, class: EmbeddingFAISS}"]
    supported_dbs --> lancedb_entry["lancedb: {module: llmware.embeddings, class: EmbeddingLanceDB}"]
    supported_dbs --> pinecone_entry["pinecone: {module: llmware.embeddings, class: EmbeddingPinecone}"]
    supported_dbs --> neo4j_entry["neo4j: {module: llmware.embeddings, class: EmbeddingNeo4j}"]
    supported_dbs --> chromadb_entry["chromadb: {module: llmware.embeddings, class: EmbeddingChromaDB}"]
    supported_dbs --> qdrant_entry["qdrant: {module: llmware.embeddings, class: EmbeddingQdrant}"]
    supported_dbs --> redis_entry["redis: {module: llmware.embeddings, class: EmbeddingRedis}"]
    supported_dbs --> pgvector_entry["pg_vector: {module: llmware.embeddings, class: EmbeddingPGVector}"]
    supported_dbs --> mongoatlas_entry["mongo_atlas: {module: llmware.embeddings, class: EmbeddingMongoAtlas}"]
    
    milvus_entry --> |"importlib.import_module()"| dynamic_import[Dynamic Import & Instantiation]
    faiss_entry --> dynamic_import
    lancedb_entry --> dynamic_import
    pinecone_entry --> dynamic_import
    neo4j_entry --> dynamic_import
    chromadb_entry --> dynamic_import
    qdrant_entry --> dynamic_import
    redis_entry --> dynamic_import
    pgvector_entry --> dynamic_import
    mongoatlas_entry --> dynamic_import
```

This design implements lazy loading - vector database drivers are only imported when they are actually used through `importlib.import_module()`. Each vector database has global import flags (e.g., `GLOBAL_PYMILVUS_IMPORT`, `GLOBAL_CHROMADB_IMPORT`) to track whether the module has been loaded.

Sources: [llmware/configs.py:32-33](), [llmware/embeddings.py:44-77](), [llmware/embeddings.py:161-182](), [llmware/embeddings.py:388-401]()

## 6. Integration with Library

The `Library` class provides a high-level interface for creating and managing embeddings through its embedding-related methods:

### 6.1 Library Embedding Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `install_new_embedding(embedding_model_name, vector_db, batch_size=500, doc_ids=None)` | Creates new embeddings for the library | Embedding summary |
| `get_embedding_status()` | Retrieves embedding records for the library | List of embedding dictionaries |
| `update_embedding_status(status_message, embedding_model, embedding_db, ...)` | Updates embedding metadata | Boolean |

```python
library = Library().load_library("my_library")

# Create embeddings - Library calls EmbeddingHandler internally
library.install_new_embedding(
    embedding_model_name="mini-lm-sbert",
    vector_db="milvus",
    batch_size=500
)

# Check embedding status - returns list of embedding records
embedding_status = library.get_embedding_status()
```

#### Library-EmbeddingHandler Integration Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Library as Library
    participant EmbeddingHandler as EmbeddingHandler
    participant ModelCatalog as ModelCatalog
    participant VectorDB as Vector DB Implementation
    
    User->>Library: install_new_embedding(model_name, vector_db)
    Library->>ModelCatalog: load_model(model_name)
    ModelCatalog-->>Library: embedding_model
    Library->>EmbeddingHandler: create_new_embedding(vector_db, model)
    EmbeddingHandler->>VectorDB: create_new_embedding(doc_ids, batch_size)
    VectorDB-->>EmbeddingHandler: embedding_summary
    EmbeddingHandler->>Library: update_embedding_status(...)
    Library-->>User: embedding_summary
```

The `Library` internally creates an `EmbeddingHandler` instance and coordinates between the model loading and embedding creation processes.

Sources: [llmware/library.py:647-683](), [llmware/library.py:355-405](), [llmware/library.py:407-433](), [llmware/embeddings.py:110-133]()

### 6.1 Embedding Status Management

The system maintains embedding status information in the library database, including:

- Which model was used
- Which vector database was used
- How many chunks were embedded
- When the embedding was created
- Embedding dimensions

This allows the system to track multiple embeddings for the same library using different models or vector databases.

Sources: [llmware/embeddings.py:128-131](), [tests/embeddings/test_install_embeddings.py:65-102]()

## 7. Configuration

Each vector database implementation has associated configuration classes that control connection parameters, authentication, and storage settings:

### 7.1 Vector Database Configuration Classes

| Config Class | Purpose | Key Settings |
|--------------|---------|--------------|
| `MilvusConfig` | Milvus configuration | `lite`, `host`, `port`, `db_name` |
| `LanceDBConfig` | LanceDB configuration | Storage path settings |
| `ChromaDBConfig` | ChromaDB configuration | Local storage settings |
| `PineconeConfig` | Pinecone configuration | API credentials |
| `QdrantConfig` | Qdrant configuration | Host, port, API key |
| `RedisConfig` | Redis configuration | Connection parameters |
| `PostgresConfig` | pgvector configuration | Database connection |
| `Neo4jConfig` | Neo4j configuration | Connection and auth |

### 7.2 Global Vector Database Selection

The system uses `LLMWareConfig` to set the default vector database:

```python
from llmware.configs import LLMWareConfig, MilvusConfig

# Set default vector database
LLMWareConfig().set_vector_db("milvus")

# Configure Milvus-specific settings
MilvusConfig().set_config("lite", True)
MilvusConfig().set_config("lite_folder_path", "/path/to/milvus/data")
```

#### Configuration Class Architecture

```mermaid
graph TD
    LLMWareConfig[LLMWareConfig] --> |"set_vector_db()"| default_vector_db[Default Vector DB Setting]
    
    default_vector_db --> MilvusConfig[MilvusConfig]
    default_vector_db --> LanceDBConfig[LanceDBConfig]
    default_vector_db --> ChromaDBConfig[ChromaDBConfig]
    default_vector_db --> PineconeConfig[PineconeConfig]
    default_vector_db --> QdrantConfig[QdrantConfig]
    default_vector_db --> RedisConfig[RedisConfig]
    default_vector_db --> PostgresConfig[PostgresConfig]
    default_vector_db --> Neo4jConfig[Neo4jConfig]
    
    MilvusConfig --> |"get_config()"| milvus_settings["lite, host, port, db_name"]
    PineconeConfig --> |"get_config()"| pinecone_settings["api_key, environment"]
    PostgresConfig --> |"get_config()"| postgres_settings["host, port, db_name, user"]
```

Sources: [llmware/configs.py:225-239](), [llmware/configs.py:87](), [llmware/embeddings.py:384-434](), [llmware/embeddings.py:902-947]()

## 8. Best Practices

### 8.1 Choosing a Vector Database

- For local development: FAISS, ChromaDB, or LanceDB
- For production: Milvus, Qdrant, or Pinecone
- For integration with existing databases: pgvector (PostgreSQL) or MongoDB Atlas

### 8.2 Embedding Performance

- Increase `batch_size` for faster embedding creation (at the cost of memory usage)
- Use smaller embedding models for faster vector creation
- Use incremental embedding by specifying `doc_ids` to embed only new documents

### 8.3 Embedding Management

- Delete and recreate embeddings when updating to a new model
- Track embedding status through `Library.get_embedding_status()`
- Monitor embedding progress with `Status().get_embedding_status()`

Sources: [tests/embeddings/test_install_embeddings.py:44-108]()

---

# Page: LLMfx

# LLMfx

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/SLIM-Agents/using-slim-q-gen.py](examples/SLIM-Agents/using-slim-q-gen.py)
- [examples/SLIM-Agents/using-slim-qa-gen.py](examples/SLIM-Agents/using-slim-qa-gen.py)
- [llmware/agents.py](llmware/agents.py)

</details>



LLMfx provides a high-level orchestration abstraction for implementing multi-model, multi-step processes using SLIM (Structured Language Instruction Models) function calling. It serves as the primary agent framework within llmware for coordinating multiple specialized models with centralized work management, journaling, and structured output aggregation.

For information about SLIM models specifically, see [SLIM Models](#4.3). For broader agent framework concepts, see [Agent Framework](#2.2).

## Architecture Overview

LLMfx operates as a stateful orchestrator that manages work queues, loads specialized tools on-demand, and aggregates results across multiple inference calls. The system supports both local model execution and remote API-based execution through configurable endpoints.

```mermaid
graph TD
    subgraph "LLMfx Agent Orchestration"
        Agent["LLMfx<br/>Agent Instance"]
        WorkQueue["work_queue<br/>List[Dict]"]
        Report["report<br/>List[Dict]"]
        Journal["journal<br/>List[str]"]
    end
    
    subgraph "Tool Management"
        ToolRegistry["_supported_tools<br/>from _ModelRegistry"]
        ToolMap["_default_tool_map<br/>Dict[str, str]"]
        LoadedTools["sentiment_model<br/>ner_model<br/>extract_model<br/>etc."]
    end
    
    subgraph "SLIM Models"
        SentimentTool["slim-sentiment-tool"]
        NERTool["slim-ner-tool"] 
        ExtractTool["slim-extract-tool"]
        SummaryTool["slim-summary-tool"]
        BooleanTool["slim-boolean-tool"]
        SQLTool["slim-sql-tool"]
    end
    
    subgraph "Execution Modes"
        LocalExec["Local Model<br/>Execution"]
        APIExec["Remote API<br/>Execution"]
    end
    
    Agent --> WorkQueue
    Agent --> Report
    Agent --> Journal
    Agent --> ToolRegistry
    ToolRegistry --> ToolMap
    ToolMap --> LoadedTools
    LoadedTools --> SentimentTool
    LoadedTools --> NERTool
    LoadedTools --> ExtractTool
    LoadedTools --> SummaryTool
    LoadedTools --> BooleanTool
    LoadedTools --> SQLTool
    Agent --> LocalExec
    Agent --> APIExec
```

**Sources:** [llmware/agents.py:45-130]()

## Core Components

### LLMfx Class Structure

The `LLMfx` class in `llmware.agents` provides the main orchestration interface with configurable execution modes and comprehensive state management.

| Component | Type | Purpose |
|-----------|------|---------|
| `work_queue` | `List[Dict]` | Stores input text items for processing |
| `work_iteration` | `int` | Current position in work queue |
| `report` | `List[Dict]` | Aggregated structured results |
| `response_list` | `List[Dict]` | Raw model responses with metadata |
| `research_list` | `List[Dict]` | External data lookup results |
| `journal` | `List[str]` | Processing event log |
| `tools_deployed` | `List[str]` | Currently loaded tool names |
| `agent_writer` | `AgentWriter` | Logging and output handler |

**Sources:** [llmware/agents.py:92-117]()

### Tool Registry Integration

LLMfx integrates with the model registry system to dynamically load and manage SLIM models as function-calling tools.

```mermaid
graph LR
    subgraph "Model Registry"
        Registry["_ModelRegistry"]
        SupportedTools["get_llm_fx_tools_list()"]
        ToolMapping["get_llm_fx_mapping()"]
    end
    
    subgraph "LLMfx Tool Management"
        LoadTool["load_tool(tool_type)"]
        UnloadTool["unload_tool(tool_type)"]
        LoadToolList["load_tool_list(tool_list)"]
        UpdateToolMap["update_tool_map(tool_type, tool_name)"]
    end
    
    subgraph "Dynamic Model Attributes"
        SentimentModel["sentiment_model"]
        NERModel["ner_model"] 
        ExtractModel["extract_model"]
        SummaryModel["summary_model"]
    end
    
    Registry --> SupportedTools
    Registry --> ToolMapping
    SupportedTools --> LoadTool
    ToolMapping --> LoadTool
    LoadTool --> SentimentModel
    LoadTool --> NERModel
    LoadTool --> ExtractModel
    LoadTool --> SummaryModel
    UnloadTool --> SentimentModel
    LoadToolList --> LoadTool
    UpdateToolMap --> ToolMapping
```

**Sources:** [llmware/agents.py:86-88](), [llmware/agents.py:435-465](), [llmware/agents.py:487-513]()

## Work Management System

### Work Queue Operations

LLMfx provides flexible input handling through the `load_work` method that accepts strings, dictionaries, or lists and normalizes them into processable work items.

```mermaid
graph TD
    subgraph "Input Processing"
        StringInput["String Input<br/>'text content'"]
        DictInput["Dict Input<br/>{'text': '...', 'file_source': '...'}"]
        ListInput["List Input<br/>[str|dict, ...]"]
    end
    
    subgraph "load_work() Processing"
        LoadWork["load_work(text, text_key='text')"]
        Validation["Input Type<br/>Validation"]
        Normalization["Schema<br/>Normalization"]
        QueueAppend["work_queue.append(item)"]
        ReportExpand["_expand_report()"]
    end
    
    subgraph "Work Item Schema"
        WorkItem["{'text': str,<br/>'file_source': str,<br/>'page_num': str}"]
    end
    
    StringInput --> LoadWork
    DictInput --> LoadWork
    ListInput --> LoadWork
    LoadWork --> Validation
    Validation --> Normalization
    Normalization --> WorkItem
    WorkItem --> QueueAppend
    QueueAppend --> ReportExpand
```

**Sources:** [llmware/agents.py:217-281]()

### Work Iteration Control

The agent provides precise control over work queue processing through iteration management methods.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `set_work_iteration(num)` | Set specific work item position | `bool` |
| `increment_work_iteration()` | Move to next work item | `int \| None` |
| `top_of_work_queue()` | Set to last work item | `int` |
| `clear_work()` | Reset work queue and iteration | `bool` |

**Sources:** [llmware/agents.py:175-208]()

## Tool Orchestration

### Function Calling Architecture

LLMfx implements a standardized function calling interface that works across all supported SLIM models with consistent parameter handling and response processing.

```mermaid
sequenceDiagram
    participant Client
    participant LLMfx
    participant Tool as "SLIM Model"
    participant ModelCatalog
    participant ResponseProcessor
    
    Client->>LLMfx: sentiment(text, params)
    LLMfx->>LLMfx: exec_function_call("sentiment", text, params)
    LLMfx->>LLMfx: load_work(text) if needed
    LLMfx->>Tool: check if sentiment_model loaded
    alt Model not loaded
        LLMfx->>ModelCatalog: load_model(tool_name)
        ModelCatalog-->>LLMfx: model instance
        LLMfx->>LLMfx: setattr(sentiment_model, model)
    end
    LLMfx->>Tool: function_call(text, function, params, get_logits)
    Tool-->>LLMfx: raw_response
    LLMfx->>ResponseProcessor: process response
    ResponseProcessor->>ModelCatalog: logit_analysis() if get_logits=True
    ModelCatalog-->>ResponseProcessor: confidence_score, choices
    ResponseProcessor-->>LLMfx: structured_response
    LLMfx->>LLMfx: update report[work_iter]
    LLMfx->>LLMfx: response_list.append(output_response)
    LLMfx-->>Client: value_output
```

**Sources:** [llmware/agents.py:527-670]()

### Specialized Tool Methods

LLMfx provides convenience methods for each supported SLIM model with tool-specific parameter defaults.

| Tool Method | Default Parameters | Output Format |
|-------------|-------------------|---------------|
| `sentiment(text, params)` | `["sentiment"]` | `{"sentiment": ["positive"]}` |
| `ner(text, params)` | `["people", "place", "company", "misc"]` | `{"people": [...], "place": [...]}` |
| `extract(text, params)` | `["key points"]` | `{param_key: [extracted_values]}` |
| `summarize(text, params)` | `["key points (3)"]` | `{"summary": [summary_points]}` |
| `boolean(text, params)` | `["Is this true? (explain)"]` | `{"answer": "yes", "explain": "..."}` |
| `topics(text, params)` | `["topic"]` | `{"topic": [topic_classifications]}` |

**Sources:** [llmware/agents.py:688-949]()

### Multi-Tool Execution

The `exec_multitool_function_call` method enables applying multiple tools to the same text input with a single call.

```mermaid
graph TD
    subgraph "Multi-Tool Processing"
        Input["Input Text"]
        MultiTool["exec_multitool_function_call<br/>(tool_type_list, text, params)"]
        
        subgraph "Tool Execution Loop"
            Tool1["exec_function_call<br/>(tool_type[0])"]
            Tool2["exec_function_call<br/>(tool_type[1])"]
            ToolN["exec_function_call<br/>(tool_type[n])"]
        end
        
        Results["output_list<br/>List[Dict]"]
    end
    
    Input --> MultiTool
    MultiTool --> Tool1
    MultiTool --> Tool2
    MultiTool --> ToolN
    Tool1 --> Results
    Tool2 --> Results
    ToolN --> Results
```

**Sources:** [llmware/agents.py:672-686]()

## Response Processing and Analysis

### Structured Output Aggregation

LLMfx automatically aggregates function call results into structured reports that can be filtered and analyzed programmatically.

```mermaid
graph TD
    subgraph "Response Processing Pipeline"
        FunctionCall["exec_function_call()"]
        RawResponse["Model Response<br/>{'llm_response': {...}, 'usage': {...}}"]
        
        subgraph "Response Analysis"
            LogitAnalysis["logit_analysis()<br/>if get_logits=True"]
            ConfidenceScore["confidence_score<br/>calculation"]
            TypeValidation["output type<br/>validation"]
        end
        
        subgraph "State Updates"
            ReportUpdate["report[work_iter].update<br/>(llm_response)"]
            ResponseListAppend["response_list.append<br/>(output_response)"]
            JournalUpdate["write_to_journal<br/>(journal_update)"]
        end
        
        StructuredOutput["value_output<br/>{'llm_response': {...},<br/>'confidence_score': float,<br/>'dict_output': bool}"]
    end
    
    FunctionCall --> RawResponse
    RawResponse --> LogitAnalysis
    RawResponse --> ConfidenceScore
    RawResponse --> TypeValidation
    LogitAnalysis --> ReportUpdate
    ConfidenceScore --> ReportUpdate
    TypeValidation --> ReportUpdate
    ReportUpdate --> ResponseListAppend
    ResponseListAppend --> JournalUpdate
    JournalUpdate --> StructuredOutput
```

**Sources:** [llmware/agents.py:574-666]()

### Report Generation and Filtering

The agent provides methods for analyzing and filtering accumulated results across multiple function calls.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `show_report(iteration_num, add_source)` | Display aggregated results | Optional specific iterations |
| `follow_up_list(key, value)` | Filter responses by criteria | Key-value filter conditions |
| `analyze_responses(key, value)` | Analyze response patterns | Analysis criteria |
| `lookup_response_by_tool(tool_type)` | Find responses by tool | Tool type filter |

**Sources:** [llmware/agents.py:309-433]()

## Configuration and Execution Modes

### Local vs Remote Execution

LLMfx supports both local model execution and remote API-based execution through configurable endpoints.

```mermaid
graph TD
    subgraph "Execution Mode Selection"
        APIExecFlag["api_exec<br/>boolean flag"]
        LocalMode["Local Execution<br/>api_exec = False"]
        RemoteMode["Remote API Execution<br/>api_exec = True"]
    end
    
    subgraph "Local Execution Path"
        LoadModel["load_tool(tool_type)"]
        ModelCatalog["ModelCatalog.load_model()"]
        DirectInference["model.function_call()"]
    end
    
    subgraph "Remote Execution Path"
        APIEndpoint["api_endpoint<br/>default: http://127.0.0.1/8080"]
        APIKey["api_key<br/>authentication"]
        RemoteCall["fx_over_api_endpoint()"]
    end
    
    APIExecFlag --> LocalMode
    APIExecFlag --> RemoteMode
    LocalMode --> LoadModel
    LoadModel --> ModelCatalog
    ModelCatalog --> DirectInference
    RemoteMode --> APIEndpoint
    RemoteMode --> APIKey
    APIEndpoint --> RemoteCall
    APIKey --> RemoteCall
```

**Sources:** [llmware/agents.py:118-144](), [llmware/agents.py:444-484]()

### Logging and Verbosity Control

The `AgentWriter` integration provides configurable logging with file or screen output modes.

| Configuration | Purpose | Default |
|---------------|---------|---------|
| `verbose=True` | Enable step-by-step logging | `True` |
| `analyze_mode=True` | Include logit analysis | `True` |
| Agent file mode | Write logs to file | Configurable via `LLMWareConfig` |
| Screen mode | Display logs to stdout | Default mode |

**Sources:** [llmware/agents.py:75-84](), [llmware/agents.py:515-525]()

## Integration Patterns

### SQL Table Integration

LLMfx integrates with the `CustomTable` system for natural language to SQL query generation and execution.

```mermaid
graph LR
    subgraph "SQL Integration Flow"
        NLQuery["Natural Language<br/>Query"]
        SQLTool["load_tool('sql')"]
        CustomTable["CustomTable<br/>lookup"]
        SchemaRetrieval["table.get_schema()"]
        SQLGeneration["slim-sql-tool<br/>function_call"]
        QueryExecution["custom_table.sql_query()"]
        Results["research_list<br/>append results"]
    end
    
    NLQuery --> SQLTool
    SQLTool --> CustomTable
    CustomTable --> SchemaRetrieval
    SchemaRetrieval --> SQLGeneration
    SQLGeneration --> QueryExecution
    QueryExecution --> Results
```

**Sources:** [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb:214-226]()

### Library and Query Integration

LLMfx can be integrated with Library query results for document-based analysis workflows.

```mermaid
graph TD
    subgraph "Document Analysis Pipeline"
        Library["Library.create_new_library()"]
        AddFiles["library.add_files()"]
        Query["Query(library).text_query()"]
        SearchResults["search_results<br/>List[Dict]"]
        
        subgraph "Agent Processing"
            LoadWork["agent.load_work(search_results)"]
            AnalysisLoop["while agent.increment_work_iteration():<br/>  agent.sentiment()<br/>  agent.ner()<br/>  agent.extract()"]
            FilterResults["agent.follow_up_list(key, value)"]
            DeepAnalysis["agent.exec_multitool_function_call()"]
        end
        
        FinalReport["agent.show_report()"]
    end
    
    Library --> AddFiles
    AddFiles --> Query
    Query --> SearchResults
    SearchResults --> LoadWork
    LoadWork --> AnalysisLoop
    AnalysisLoop --> FilterResults
    FilterResults --> DeepAnalysis
    DeepAnalysis --> FinalReport
```

**Sources:** [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:91-163]()

### External Data Enrichment

LLMfx supports integration with external data sources like Wikipedia for information enrichment workflows.

```mermaid
graph TD
    subgraph "Data Enrichment Pattern"
        TextInput["Input Text"]
        NERExtraction["agent.ner()<br/>extract entities"]
        EntityLookup["WikiParser<br/>or CustomTable"]
        ExternalData["Retrieved Information"]
        EnrichedAnalysis["agent.load_work(external_data)<br/>+ additional analysis"]
        CombinedResults["Enriched Results"]
    end
    
    TextInput --> NERExtraction
    NERExtraction --> EntityLookup
    EntityLookup --> ExternalData
    ExternalData --> EnrichedAnalysis
    EnrichedAnalysis --> CombinedResults
```

**Sources:** [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb:350-380]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [wheel_archives/README.md](wheel_archives/README.md)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



This page provides comprehensive documentation on the model ecosystem in llmware, covering model types, integration patterns, and specialized model families. The llmware model system provides a unified interface for accessing 150+ models, including 50+ RAG-optimized models, through a central registry and loading mechanism.

The system supports diverse model implementations including local quantized models (GGUF, ONNX, OpenVINO), Hugging Face models, and API-based services. For specialized model families, see [BLING Models](#4.1), [DRAGON Models](#4.2), and [SLIM Models](#4.3).
</thinking>

## ModelCatalog Architecture

The `ModelCatalog` class serves as the central interface for all model operations in llmware, providing a unified API regardless of the underlying model implementation.

### ModelCatalog Core Architecture
```mermaid
graph TD
    subgraph "ModelCatalog Interface"
        MC["ModelCatalog"]
        MC --> LM["load_model()"]
        MC --> LAM["list_all_models()"]
        MC --> GTT["get_llm_toolkit()"]
        MC --> TTR["tool_test_run()"]
    end
    
    subgraph "_ModelRegistry"
        MR["_ModelRegistry"]
        MR --> RM["registered_models"]
        MR --> MC_CLASSES["model_classes"]
        MR --> PW["prompt_wrappers"]
        MR --> FT["function_tools"]
    end
    
    subgraph "Model Implementation Classes"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        HFE["HFEmbeddingModel"]
        API["APIModelClass"]
    end
    
    MC --> MR
    LM --> HFG
    LM --> GGUF
    LM --> ONNX
    LM --> OV
    LM --> HFE
    LM --> API
    
    subgraph "Configuration"
        MCONF["model_configs.py"]
        GCONF["gguf_configs.py"]
        OCONF["onnx_configs.py"]
    end
    
    MR --> MCONF
    GGUF --> GCONF
    ONNX --> OCONF
```

Sources: [llmware/models.py:489-746](), [README.md:49-54]()
</old_str>
<new_str>
# Models

This page provides comprehensive documentation on the model ecosystem in llmware, covering model types, integration patterns, and specialized model families. The llmware model system provides a unified interface for accessing 150+ models, including 50+ RAG-optimized models, through a central registry and loading mechanism.

The system supports diverse model implementations including local quantized models (GGUF, ONNX, OpenVINO), Hugging Face models, and API-based services. For specialized model families, see [BLING Models](#4.1), [DRAGON Models](#4.2), and [SLIM Models](#4.3).

## ModelCatalog Architecture

The `ModelCatalog` class serves as the central interface for all model operations in llmware, providing a unified API regardless of the underlying model implementation.

### ModelCatalog Core Architecture
```mermaid
graph TD
    subgraph "ModelCatalog Interface"
        MC["ModelCatalog"]
        MC --> LM["load_model()"]
        MC --> LAM["list_all_models()"]
        MC --> GTT["get_llm_toolkit()"]
        MC --> TTR["tool_test_run()"]
    end
    
    subgraph "_ModelRegistry"
        MR["_ModelRegistry"]
        MR --> RM["registered_models"]
        MR --> MC_CLASSES["model_classes"]
        MR --> PW["prompt_wrappers"]
        MR --> FT["function_tools"]
    end
    
    subgraph "Model Implementation Classes"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        HFE["HFEmbeddingModel"]
        API["APIModelClass"]
    end
    
    MC --> MR
    LM --> HFG
    LM --> GGUF
    LM --> ONNX
    LM --> OV
    LM --> HFE
    LM --> API
    
    subgraph "Configuration"
        MCONF["model_configs.py"]
        GCONF["gguf_configs.py"]
        OCONF["onnx_configs.py"]
    end
    
    MR --> MCONF
    GGUF --> GCONF
    ONNX --> OCONF
```

Sources: [llmware/models.py:489-746](), [README.md:49-54]()

## Model Implementation Classes

llmware supports multiple model implementation classes, each optimized for specific deployment scenarios and hardware configurations.

### Model Class Hierarchy
```mermaid
graph TD
    subgraph "BaseModel Interface"
        BM["BaseModel"]
        BM --> load_method["load()"]
        BM --> inference_method["inference()"]
        BM --> post_init_method["post_init()"]
    end
    
    subgraph "Generative Models"
        HFG["HFGenerativeModel"]
        GGUF["GGUFGenerativeModel"] 
        ONNX["ONNXGenerativeModel"]
        OV["OVGenerativeModel"]
        API_MODELS["API Models"]
    end
    
    subgraph "Embedding Models"
        HFE["HFEmbeddingModel"]
        ST["SentenceTransformerModel"]
    end
    
    subgraph "API Implementations"
        OPENAI["OpenAIModel"]
        ANTHROPIC["AnthropicModel"]
        COHERE["CohereModel"]
        GOOGLE["GoogleModel"]
    end
    
    BM --> HFG
    BM --> GGUF
    BM --> ONNX
    BM --> OV
    BM --> HFE
    BM --> ST
    
    API_MODELS --> OPENAI
    API_MODELS --> ANTHROPIC
    API_MODELS --> COHERE
    API_MODELS --> GOOGLE
```

### Model Categories and Use Cases

| Implementation | Hardware Target | Use Case | Model Examples |
|---------------|----------------|----------|----------------|
| `HFGenerativeModel` | GPU/CPU | Development, Fine-tuning | llmware/bling-phi-3 |
| `GGUFGenerativeModel` | CPU, GPU | Production, Edge deployment | bling-phi-3-gguf |
| `ONNXGenerativeModel` | CPU optimized | High throughput inference | bling-1b-onnx |
| `OVGenerativeModel` | Intel hardware | Optimized Intel inference | dragon-mistral-ov |
| `HFEmbeddingModel` | GPU/CPU | Vector embeddings | mini-lm-sbert |
| API Models | Remote | Cloud deployment | gpt-4, claude-3 |

Sources: [llmware/models.py:489-746](), [llmware/models.py:68-346]()

## Model Registry System

The `_ModelRegistry` class maintains the global catalog of available models through a structured registration system.

### Model Card Structure
```mermaid
graph LR
    subgraph "Model Card Components"
        MC["Model Card"]
        MC --> MN["model_name"]
        MC --> MF["model_family"]
        MC --> MCAT["model_category"] 
        MC --> ML["model_location"]
        MC --> CW["context_window"]
        MC --> PW["prompt_wrapper"]
        MC --> PARAMS["parameters"]
    end
    
    subgraph "Model Categories"
        MCAT --> GENLOCAL["generative_local"]
        MCAT --> GENAPI["generative_api"] 
        MCAT --> EMB["embedding"]
        MCAT --> RERANK["reranker"]
    end
    
    subgraph "Model Locations"
        ML --> HF_REPO["hf_repo"]
        ML --> LLMWARE_REPO["llmware_repo"]
        ML --> API["api"]
        ML --> LOCAL["local"]
    end
```

### ModelCatalog Core Methods

The `ModelCatalog` provides essential methods for model discovery and loading:

| Method | Purpose | Returns |
|--------|---------|---------|
| `load_model(model_name)` | Load and instantiate a model | Model instance |
| `list_all_models()` | List all registered models | List of model names |
| `get_llm_toolkit()` | Download all SLIM tools | Download status |
| `tool_test_run(tool_name)` | Test a SLIM tool | Test results |
| `list_generative_models()` | Filter generative models | List of generative models |
| `list_embedding_models()` | Filter embedding models | List of embedding models |

Sources: [llmware/models.py:489-746](), [README.md:64-81]()

## Model Families and Specializations

llmware provides several specialized model families, each optimized for specific use cases and deployment scenarios.

### Model Family Overview
```mermaid
graph TD
    subgraph "BLING Family - CPU Optimized RAG"
        BLING["BLING Models"]
        BLING --> BLING_1B["bling-1b-0.1"]
        BLING --> BLING_TINY["bling-tiny-llama-v0"]
        BLING --> BLING_PHI3["bling-phi-3"]
        BLING --> BLING_STABLE["bling-stable-lm-3b"]
    end
    
    subgraph "DRAGON Family - YI 6B Based"
        DRAGON["DRAGON Models"]
        DRAGON --> DRAGON_YI["dragon-yi-answer-tool"]
        DRAGON --> DRAGON_MISTRAL["dragon-mistral-answer-tool"]
        DRAGON --> DRAGON_LLAMA["dragon-llama-answer-tool"]
    end
    
    subgraph "SLIM Family - Function Calling"
        SLIM["SLIM Models"]
        SLIM --> SLIM_SENTIMENT["slim-sentiment-tool"]
        SLIM --> SLIM_NER["slim-ner-tool"]
        SLIM --> SLIM_EXTRACT["slim-extract-tool"]
        SLIM --> SLIM_SQL["slim-sql-tool"]
        SLIM --> SLIM_BOOLEAN["slim-boolean-tool"]
    end
    
    subgraph "Industry BERT - Domain Specific"
        INDUSTRY["Industry BERT"]
        INDUSTRY --> BERT_SEC["industry-bert-sec"]
        INDUSTRY --> BERT_INSURANCE["industry-bert-insurance"]
        INDUSTRY --> BERT_CONTRACTS["industry-bert-contracts"]
    end
```

### Model Format Availability

| Family | PyTorch/HF | GGUF | ONNX | OpenVINO | Use Case |
|--------|------------|------|------|----------|----------|
| BLING | ✓ | ✓ | ✓ | ✓ | RAG, QA, Summarization |
| DRAGON | ✓ | ✓ | ✗ | ✓ | Advanced RAG, Analysis |
| SLIM | ✗ | ✓ | ✓ | ✓ | Function Calling, Agents |
| Industry BERT | ✓ | ✗ | ✓ | ✓ | Domain Embeddings |

Sources: [README.md:415-438](), [README.md:841-846]()

## Model Loading and Configuration

The model loading process in llmware follows a standardized workflow that handles different model types transparently.

### Model Loading Workflow
```mermaid
sequenceDiagram
    participant User
    participant ModelCatalog
    participant _ModelRegistry
    participant ModelClass
    participant ModelStorage
    
    User->>ModelCatalog: load_model("bling-phi-3-gguf")
    ModelCatalog->>_ModelRegistry: lookup_model_card()
    _ModelRegistry-->>ModelCatalog: model_card with metadata
    ModelCatalog->>ModelClass: instantiate(model_card)
    ModelClass->>ModelStorage: check_local_model()
    alt Model not found locally
        ModelStorage->>ModelStorage: download_model()
    end
    ModelClass->>ModelClass: load()
    ModelClass->>ModelClass: post_init()
    ModelClass-->>User: ready model instance
```

### Configuration Parameters

Model loading accepts various configuration parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model_name` | str | Model identifier from registry | Required |
| `api_key` | str | API key for remote models | None |
| `temperature` | float | Sampling temperature | 0.3 |
| `max_tokens` | int | Maximum output tokens | Model default |
| `sample` | bool | Enable sampling | True |
| `get_logits` | bool | Return token probabilities | False |

Sources: [llmware/models.py:219-282](), [llmware/model_configs.py:25-379]()

## Integration Patterns

llmware models integrate with other framework components through standardized patterns that enable flexible deployment scenarios.

### Integration with Core Components
```mermaid
graph TD
    subgraph "Model Integration Points"
        MC["ModelCatalog"]
        MC --> PROMPT["Prompt Integration"]
        MC --> AGENT["LLMfx Agent Integration"]
        MC --> EMB["Embedding Integration"]
    end
    
    subgraph "Prompt Integration"
        PROMPT --> load_model_method["Prompt.load_model()"]
        load_model_method --> prompt_with_source["prompt_with_source()"]
        load_model_method --> prompt_main["prompt_main()"]
    end
    
    subgraph "Agent Integration"
        AGENT --> load_tool_method["LLMfx.load_tool()"]
        load_tool_method --> exec_function_call["exec_function_call()"]
        load_tool_method --> tool_functions["sentiment(), extract(), topics()"]
    end
    
    subgraph "Embedding Integration"
        EMB --> install_embedding["Library.install_new_embedding()"]
        install_embedding --> semantic_query["Query.semantic_query()"]
    end
```

### RAG Pipeline Integration

Models integrate into RAG workflows through the `Prompt` class:

| Integration Method | Use Case | Model Types |
|-------------------|----------|-------------|
| `Prompt.load_model()` | Standard question answering | All generative models |
| `Prompt.add_source_document()` | Document-based context | RAG-optimized models |
| `Prompt.prompt_with_source()` | Context-aware generation | BLING, DRAGON models |

### Agent Workflow Integration

SLIM models integrate with the `LLMfx` agent system:

| Tool Loading Method | Function | Model Examples |
|-------------------|----------|----------------|
| `LLMfx.load_tool("sentiment")` | Sentiment analysis | slim-sentiment-tool |
| `LLMfx.load_tool("extract")` | Information extraction | slim-extract-tool |
| `LLMfx.load_tool("topics")` | Topic classification | slim-topics-tool |
| `LLMfx.load_tool("boolean")` | Boolean reasoning | slim-boolean-tool |

Sources: [llmware/models.py:81-97](), [llmware/model_configs.py:25-379]()

## Model Storage and Management

llmware implements a comprehensive model storage system that handles local caching, downloading, and version management.

### Model Storage Architecture
```mermaid
graph TD
    subgraph "Local Storage Structure"
        LLMWARE_DATA["~/llmware_data/"]
        LLMWARE_DATA --> MODEL_REPO["model_repo/"]
        MODEL_REPO --> MODEL_DIRS["Individual Model Directories"]
        
        MODEL_DIRS --> BLING_DIR["bling-phi-3-gguf/"]
        MODEL_DIRS --> SLIM_DIR["slim-sentiment-tool/"]
        MODEL_DIRS --> DRAGON_DIR["dragon-yi-answer-tool/"]
    end
    
    subgraph "Model Files"
        BLING_DIR --> GGUF_FILE["pytorch_model.gguf"]
        BLING_DIR --> CONFIG_FILE["config.json"]
        BLING_DIR --> TOKENIZER["tokenizer files"]
    end
    
    subgraph "Download Sources"
        HF_HUB["Hugging Face Hub"]
        LLMWARE_HUB["llmware Repository"]
        API_ENDPOINT["API Endpoints"]
    end
    
    HF_HUB --> MODEL_DIRS
    LLMWARE_HUB --> MODEL_DIRS
    API_ENDPOINT --> MODEL_DIRS
```

### Model Management Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Download models | `ModelCatalog.get_llm_toolkit()` | Download all SLIM tools |
| Test model | `ModelCatalog.tool_test_run()` | Run test inference |
| List local models | `ModelCatalog.list_local_models()` | Show cached models |
| Model info | `ModelCatalog.get_model_card()` | Get model metadata |

### Storage Configuration

Model storage paths are configurable through `LLMWareConfig`:

```python
from llmware.configs import LLMWareConfig

# Configure model storage path
LLMWareConfig.set_config("model_repo_path", "/custom/path")

# Configure download behavior
LLMWareConfig.set_config("use_local_dir_symlinks", False)
```

Sources: [llmware/models.py:353-416](), [llmware/configs.py:168-170]()

## Quantization and Optimization

llmware supports multiple quantization and optimization techniques to enable efficient deployment across different hardware configurations.

### Quantization Formats
```mermaid
graph LR
    subgraph "Original Models"
        PYTORCH["PyTorch Models"]
        HF_MODELS["Hugging Face Models"]
    end
    
    subgraph "Quantization Techniques"
        GGUF_QUANT["GGUF Quantization"]
        ONNX_QUANT["ONNX Optimization"]
        OV_QUANT["OpenVINO Optimization"]
    end
    
    subgraph "Quantized Outputs"
        GGUF_Q4["Q4_K_M (4-bit)"]
        GGUF_Q5["Q5_K_M (5-bit)"]
        GGUF_Q8["Q8_0 (8-bit)"]
        ONNX_OPT["ONNX Optimized"]
        OV_OPT["OpenVINO IR"]
    end
    
    PYTORCH --> GGUF_QUANT
    HF_MODELS --> GGUF_QUANT
    PYTORCH --> ONNX_QUANT
    PYTORCH --> OV_QUANT
    
    GGUF_QUANT --> GGUF_Q4
    GGUF_QUANT --> GGUF_Q5
    GGUF_QUANT --> GGUF_Q8
    ONNX_QUANT --> ONNX_OPT
    OV_QUANT --> OV_OPT
```

### Performance Characteristics

| Format | Memory Usage | Speed | Hardware | Use Case |
|--------|-------------|--------|----------|----------|
| GGUF Q4_K_M | ~2.5GB | Fast | CPU/GPU | Production deployment |
| GGUF Q8_0 | ~4GB | Medium | CPU/GPU | Balanced quality/size |
| ONNX | ~3GB | Very Fast | CPU optimized | High throughput |
| OpenVINO | ~3GB | Very Fast | Intel hardware | Intel optimization |
| PyTorch FP16 | ~6GB | Medium | GPU required | Development |

### Configuration Options

Quantization behavior is controlled through configuration classes:

```python
from llmware.configs import GGUFConfigs, ONNXConfigs

# GGUF configuration
GGUFConfigs().set_config("use_gpu", True)
GGUFConfigs().set_config("n_gpu_layers", 20)

# ONNX configuration  
ONNXConfigs().set_config("execution_provider", "CPUExecutionProvider")
```

Sources: [llmware/models.py:353-416](), [llmware/gguf_configs.py:38-59]()

## SLIM Models and Function Calling

The SLIM (Structured Language Instruction Model) family provides specialized function calling capabilities designed for agent workflows and structured output generation.

### SLIM Model Architecture
```mermaid
graph TD
    subgraph "SLIM Function Categories"
        EXTRACTION["Data Extraction"]
        ANALYSIS["Text Analysis"]
        REASONING["Logical Reasoning"]
        GENERATION["Content Generation"]
    end
    
    subgraph "Extraction Tools"
        EXTRACTION --> slim_extract["slim-extract-tool"]
        EXTRACTION --> slim_ner["slim-ner-tool"]
        EXTRACTION --> slim_topics["slim-topics-tool"]
    end
    
    subgraph "Analysis Tools"
        ANALYSIS --> slim_sentiment["slim-sentiment-tool"]
        ANALYSIS --> slim_emotions["slim-emotions-tool"]
        ANALYSIS --> slim_intent["slim-intent-tool"]
    end
    
    subgraph "Reasoning Tools"
        REASONING --> slim_boolean["slim-boolean-tool"]
        REASONING --> slim_sql["slim-sql-tool"]
        REASONING --> slim_math["slim-math-tool"]
    end
    
    subgraph "Generation Tools"
        GENERATION --> slim_summary["slim-summary-tool"]
        GENERATION --> slim_xsum["slim-xsum-tool"]
    end
```

### SLIM Function Specifications

| Tool Name | Function | Input Format | Output Format |
|-----------|----------|--------------|---------------|
| `slim-extract-tool` | Extract specific entities | Text + extraction targets | JSON with extracted values |
| `slim-sentiment-tool` | Sentiment classification | Text | JSON with sentiment + score |
| `slim-boolean-tool` | Yes/no reasoning | Text + question | JSON with boolean + explanation |
| `slim-sql-tool` | SQL generation | Natural language query | JSON with SQL statement |
| `slim-topics-tool` | Topic classification | Text | JSON with topics + categories |
| `slim-ner-tool` | Named entity recognition | Text | JSON with entities + types |

### Agent Integration Pattern

SLIM models integrate with the `LLMfx` agent system through a standardized loading pattern:

```python
from llmware.agents import LLMfx

# Initialize agent
agent = LLMfx()

# Load work content
agent.load_work("Tesla reported strong Q4 earnings...")

# Load and execute SLIM tools
agent.load_tool("sentiment")
agent.load_tool("extract") 
agent.load_tool("topics")

# Execute function calls
sentiment_result = agent.sentiment()
extract_result = agent.extract(params=["company"])
topics_result = agent.topics()
```

Sources: [llmware/models.py:122-145](), [README.md:474-517]()

## Custom Model Registration

llmware provides extensible mechanisms for registering custom models from various sources, enabling integration of new models into the catalog system.

### Custom Model Registration Methods
```mermaid
graph TD
    subgraph "Registration Methods"
        MC["ModelCatalog"]
        MC --> REG_HF["register_new_hf_generative_model()"]
        MC --> REG_GGUF["register_gguf_model()"] 
        MC --> REG_EMB["register_sentence_transformer_model()"]
        MC --> REG_API["register_api_model()"]
    end
    
    subgraph "Model Sources"
        HF_CUSTOM["Custom HuggingFace Models"]
        LOCAL_GGUF["Local GGUF Files"]
        ST_MODELS["SentenceTransformers"]
        API_SERVICES["Custom API Services"]
    end
    
    subgraph "Registration Parameters"
        MODEL_CARD["Model Card Creation"]
        MODEL_CARD --> model_name_param["model_name"]
        MODEL_CARD --> display_name_param["display_name"]
        MODEL_CARD --> context_window_param["context_window"]
        MODEL_CARD --> prompt_wrapper_param["prompt_wrapper"]
    end
    
    REG_HF --> HF_CUSTOM
    REG_GGUF --> LOCAL_GGUF
    REG_EMB --> ST_MODELS
    REG_API --> API_SERVICES
    
    REG_HF --> MODEL_CARD
    REG_GGUF --> MODEL_CARD
    REG_EMB --> MODEL_CARD
    REG_API --> MODEL_CARD
```

### Registration Examples

**Registering a Custom Hugging Face Model:**
```python
ModelCatalog().register_new_hf_generative_model(
    hf_model_name="organization/custom-model-7b",
    llmware_lookup_name="custom-model-7b",
    display_name="Custom Model 7B",
    context_window=4096,
    prompt_wrapper="human_bot",
    temperature=0.3
)
```

**Registering a Custom Embedding Model:**
```python
ModelCatalog().register_sentence_transformer_model(
    model_name="sentence-transformers/custom-embedding",
    embedding_dims=768,
    context_window=512,
    model_card_name="custom-embedding"
)
```

**Registering a Local GGUF Model:**
```python
ModelCatalog().register_gguf_model(
    model_name="custom-model-q4",
    gguf_file_path="/path/to/model.gguf",
    context_window=2048,
    prompt_wrapper="alpaca"
)
```

### Custom Model Card Structure

Custom models require a properly formatted model card:

| Field | Required | Description |
|-------|----------|-------------|
| `model_name` | Yes | Unique identifier |
| `model_family` | Yes | Implementation class |
| `model_category` | Yes | Model type category |
| `model_location` | Yes | Source location |
| `context_window` | Yes | Maximum context length |
| `prompt_wrapper` | No | Instruction format |
| `display_name` | No | Human-readable name |

Sources: [llmware/models.py:714-762](), [README.md:64-81]()

## Model Quantization and Optimization

llmware supports several quantization formats, particularly through GGUF models, which allow running large language models on consumer hardware:

- Various quantization levels (Q4_K_M, Q5_K_M, Q8_0, etc.)
- ONNX optimization for CPU inference
- OpenVINO optimization for Intel hardware

These optimizations enable running models with reduced memory footprint and improved inference speed on consumer hardware.

Sources: [llmware/models.py:353-416](). [llmware/gguf_configs.py:38-59]()

## Extending with Custom Models

The llmware model system is designed to be extensible. You can:

1. Register custom models from Hugging Face:
```python
ModelCatalog().register_new_hf_generative_model(
    hf_model_name="organization/model-name",
    llmware_lookup_name="my-custom-model",
    display_name="My Custom Model",
    context_window=4096,
    prompt_wrapper="human_bot"
)
```

2. Register custom embedding models:
```python
ModelCatalog().register_sentence_transformer_model(
    model_name="sentence-transformers/model-name",
    embedding_dims=768,
    context_window=512
)
```

3. Create custom model cards for specialized models.

Sources: [llmware/models.py:714-762](). [README.md:64-81]()

## Conclusion

The Models component in llmware provides a unified interface for working with a variety of language models. Through its catalog and registry system, it abstracts away the complexity of different model implementations, enabling seamless swapping between model types and allowing for easy extension with custom models.

The system is designed to support the full range of llmware capabilities, from RAG workflows to agent-based function calling, providing both flexibility for advanced users and simplicity for common use cases.

---

# Page: BLING Models

# BLING Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



## Purpose and Scope

This document provides detailed information about BLING (Basic Language INstruction Gateway) models in the llmware framework. BLING models are small language models (around 1 billion parameters) optimized for Retrieval Augmented Generation (RAG) workflows and designed to run locally on standard hardware. For information about larger models, see [DRAGON Models](#4.2), and for specialized function calling models, see [SLIM Models](#4.3).

## Overview of BLING Models

BLING models are compact, efficient language models designed to run on consumer hardware while providing strong performance for RAG applications. These models are specifically fine-tuned to effectively process and respond to queries with retrieved context, making them ideal for knowledge-intensive applications where grounding responses in source material is critical.

```mermaid
graph TD
    subgraph "BLING Models in llmware"
        A["ModelCatalog"] --> B1["BLING PyTorch Models"]
        A --> B2["BLING GGUF Models"]
        A --> B3["BLING ONNX Models"] 
        A --> B4["BLING OpenVINO Models"]
        
        B1 --> C1["bling-1b-0.1<br>(Most Popular)"]
        B1 --> C2["bling-tiny-llama-v0<br>(Fastest)"]
        B1 --> C3["bling-phi-3<br>(Most Accurate)"]
        B1 --> C4["Other PyTorch Models"]
        
        B2 --> D1["bling-phi-3-gguf"]
        B2 --> D2["bling-stablelm-3b-tool"]
        
        B3 --> E1["bling-tiny-llama-onnx"]
        B3 --> E2["bling-phi-3-onnx"]
        
        B4 --> F1["bling-tiny-llama-ov"]
        B4 --> F2["bling-phi-3-ov"]
    end
```

Sources: [README.md:413-431](), [model_configs.py:27-95]()

## Model Architecture and Capabilities

BLING models are characterized by:

1. **Size**: ~1B parameters, optimized for running on consumer hardware
2. **Context Windows**: Typically 2048-4096 tokens
3. **Multiple Architectures**: Based on various model architectures (TinyLlama, Phi-3, Falcon, etc.)
4. **RAG Optimization**: Fine-tuned specifically for handling contextual information
5. **Multiple Formats**: Available in various formats for different deployment scenarios

```mermaid
graph LR
    subgraph "BLING Model Architecture"
        A["Input"] --> B["Context Processing<br>(2048-4096 tokens)"]
        B --> C["Model Architecture<br>(~1B Parameters)"]
        C --> D["Output Generation"]
        
        subgraph "Base Model Types"
            E1["TinyLlama"]
            E2["Phi-3"]
            E3["Falcon"]
            E4["Cerebras"]
            E5["Sheared LLaMA"]
            E6["Red Pajamas"]
            E7["StableLM"]
        end
        
        C --> E1
        C --> E2
        C --> E3
        C --> E4
        C --> E5
        C --> E6
        C --> E7
    end
```

Sources: [README.md:413-431](), [model_configs.py:27-95]()

## Available BLING Models

BLING models are available in multiple formats to support different deployment scenarios. The following table summarizes the key models:

| Format | Model Name | Description | Context Window | Repository |
|--------|------------|-------------|---------------|------------|
| PyTorch | bling-1b-0.1 | Most popular model | 2048 | llmware/bling-1b-0.1 |
| PyTorch | bling-tiny-llama-v0 | Fastest model | 2048 | llmware/bling-tiny-llama-v0 |
| PyTorch | bling-phi-3 | Most accurate model | 4096 | llmware/bling-phi-3 |
| GGUF | bling-phi-3-gguf | Quantized Phi-3 | 4096 | llmware/bling-phi-3-gguf |
| ONNX | bling-tiny-llama-onnx | ONNX optimized | 2048 | llmware/bling-tiny-llama-onnx |
| ONNX | bling-phi-3-onnx | ONNX optimized | 4096 | llmware/bling-phi-3-onnx |
| OpenVINO | bling-tiny-llama-ov | Intel optimized | 2048 | llmware/bling-tiny-llama-ov |
| OpenVINO | bling-phi-3-ov | Intel optimized | 4096 | llmware/bling-phi-3-ov |

Sources: [README.md:413-431](), [model_configs.py:27-95]()

### PyTorch Models

PyTorch models provide the most flexible implementation but may require more memory and computational resources. These models are ideal for systems with adequate GPU resources.

```python
# PyTorch models available in llmware
pytorch_models = [
    "llmware/bling-1b-0.1",                  # most popular
    "llmware/bling-tiny-llama-v0",           # fastest 
    "llmware/bling-1.4b-0.1",
    "llmware/bling-falcon-1b-0.1",
    "llmware/bling-cerebras-1.3b-0.1",
    "llmware/bling-sheared-llama-1.3b-0.1",    
    "llmware/bling-sheared-llama-2.7b-0.1",
    "llmware/bling-red-pajamas-3b-0.1",
    "llmware/bling-stable-lm-3b-4e1t-v0",
    "llmware/bling-phi-3"                    # most accurate (and newest)
]
```

Sources: [README.md:417-427]()

### GGUF Models

GGUF (GPT-Generated Unified Format) models are quantized for faster loading and more efficient inference on CPU. They are ideal for deployment on laptops and other systems with limited resources.

```python
# GGUF models available in llmware
gguf_models = [
    "bling-phi-3-gguf", 
    "bling-stablelm-3b-tool", 
    "dragon-llama-answer-tool", 
    "dragon-yi-answer-tool", 
    "dragon-mistral-answer-tool"
]
```

Sources: [README.md:429-431]()

### ONNX and OpenVINO Models

ONNX (Open Neural Network Exchange) models provide cross-platform compatibility, while OpenVINO models are optimized specifically for Intel hardware.

```mermaid
graph TD
    subgraph "ONNX/OpenVINO Implementation"
        A["ModelCatalog"] --> B["load_model()"]
        B --> C1["ONNXGenerativeModel"]
        B --> C2["OVGenerativeModel"]
        
        C1 --> D1["bling-tiny-llama-onnx"]
        C1 --> D2["bling-phi-3-onnx"]
        
        C2 --> E1["bling-tiny-llama-ov"]
        C2 --> E2["bling-phi-3-ov"]
    end
```

Sources: [model_configs.py:27-95](), [llmware/models.py:82-96]()

## Using BLING Models

BLING models can be easily loaded and used through the `ModelCatalog` and `Prompt` classes in llmware.

### Basic Usage

Here's a basic example of how to use a BLING model:

```python
from llmware.models import ModelCatalog
from llmware.prompts import Prompt

# Option 1: Load directly through ModelCatalog
model = ModelCatalog().load_model("llmware/bling-phi-3-gguf")
output = model.inference("What is the future of AI?", add_context="Here is the article to read")

# Option 2: Use with Prompt for more advanced features
prompter = Prompt().load_model("llmware/bling-tiny-llama-v0")
response = prompter.prompt_main("What is the future of AI?", context="Insert sources of information")
```

Sources: [README.md:64-83]()

### Hello World Example

This example demonstrates how to use a BLING model to answer questions with provided context:

```python
def bling_meets_llmware_hello_world(model_name):
    # Load the model
    prompter = Prompt().load_model(model_name)
    
    # Process queries with context
    for entries in test_list:
        # Run the prompt with context
        output = prompter.prompt_main(
            entries["query"],
            context=entries["context"],
            prompt_name="default_with_context",
            temperature=0.30
        )
        
        # Display results
        llm_response = output["llm_response"].strip("\n")
        print(f"LLM Response: {llm_response}")
        print(f"Gold Answer: {entries['answer']}")
```

Sources: [README.md:377-411]()

### Integration with RAG Pipeline

BLING models are designed to be used as part of a Retrieval Augmented Generation (RAG) pipeline. The following diagram illustrates the integration of BLING models in a typical RAG workflow:

```mermaid
flowchart LR
    subgraph "RAG with BLING Models"
        A["User Query"] --> B["Library"]
        B --> C["Query"]
        C --> D["Retrieved Documents"]
        D --> E["Prompt"]
        E --> F["BLING Model"]
        F --> G["Response"]
        
        H["ModelCatalog"] --> F
    end
```

Sources: [README.md:25-32]()

### End-to-End RAG Example

The following example demonstrates a complete RAG workflow using BLING models for contract analysis:

```python
def contract_analysis_on_laptop(model_name):
    # Load the BLING model
    prompter = Prompt().load_model(model_name, temperature=0.0, sample=False)
    
    # Iterate through contracts
    for contract in os.listdir(contracts_path):
        for key, value in query_list.items():
            # Parse contract, filter by topic key, package into prompt
            source = prompter.add_source_document(contracts_path, contract, query=key)
            
            # Call model with source information
            responses = prompter.prompt_with_source(value, prompt_name="default_with_context")
            
            # Process and display responses
            for response in responses:
                print(key, ":", re.sub("[\n]"," ", response["llm_response"]).strip())
                
            # Clear source for next iteration
            prompter.clear_source_materials()
```

Sources: [README.md:534-615]()

## Model Architecture Details

BLING models are registered in the ModelCatalog through model cards that specify their capabilities and requirements. The model card includes information such as:

1. **Model Name**: Unique identifier for the model
2. **Model Family**: Class that implements the model (e.g., ONNXGenerativeModel, OVGenerativeModel)
3. **Context Window**: Maximum input token length
4. **Prompt Wrapper**: Format for structuring prompts (e.g., "human_bot", "phi_3")
5. **Temperature**: Default sampling temperature
6. **Repository**: HuggingFace repo location

```mermaid
classDiagram
    class ModelCatalog {
        +load_model(model_name)
        +list_all_models()
        +register_new_model_card(model_card_dict)
    }
    
    class BaseModel {
        +model_name
        +load()
        +inference()
        +post_init()
    }
    
    class HFGenerativeModel {
        +load()
        +inference()
    }
    
    class GGUFGenerativeModel {
        +load()
        +inference()
    }
    
    class ONNXGenerativeModel {
        +load()
        +inference()
    }
    
    class OVGenerativeModel {
        +load()
        +inference()
    }
    
    ModelCatalog --> BaseModel
    BaseModel <|-- HFGenerativeModel
    BaseModel <|-- GGUFGenerativeModel
    BaseModel <|-- ONNXGenerativeModel
    BaseModel <|-- OVGenerativeModel
```

Sources: [llmware/models.py:488-753](), [llmware/models.py:66-347]()

## Performance and Optimization

BLING models offer a balance between performance and resource requirements, making them suitable for deployment on consumer hardware.

### Hardware Requirements

- **CPU Models (GGUF)**: Minimum 16GB RAM, modern CPU with AVX2 instructions
- **GPU Models (PyTorch)**: Minimum 8GB VRAM for efficient inference
- **ONNX/OpenVINO**: Optimized for specific hardware targets, generally lower resource requirements

### Performance Comparison

| Model Format | Loading Time | Inference Speed | Memory Usage |
|--------------|--------------|-----------------|--------------|
| PyTorch | Slower | Medium | Higher |
| GGUF | Fast | Fast on CPU | Lower |
| ONNX | Fast | Fast | Medium |
| OpenVINO | Fast | Very fast on Intel | Medium |

Sources: [README.md:413-438]()

## Conclusion

BLING models provide an effective solution for implementing RAG applications on consumer hardware. With their compact size, optimized performance, and multiple deployment options, they enable developers to build powerful knowledge-based applications without requiring enterprise-grade compute resources. Whether used directly through the ModelCatalog or as part of a complete RAG workflow, BLING models offer a balanced approach to local LLM deployment.

Sources: [README.md:25-32](), [README.md:413-438]()

---

# Page: DRAGON Models

# DRAGON Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [llmware/__init__.py](llmware/__init__.py)
- [wheel_archives/llmware-0.4.1-py3-none-any.whl](wheel_archives/llmware-0.4.1-py3-none-any.whl)

</details>



This page documents the DRAGON model family within the llmware framework. DRAGON models are ~6-9B parameter generative language models that provide a balance between the lightweight BLING models ([see BLING Models](#4.1)) and larger commercial LLMs. DRAGON models are specifically optimized for RAG applications and can run efficiently on consumer hardware.

## 1. Overview

The DRAGON (Deep Retrieval-Augmented Generative Orchestration Network) models are a series of fine-tuned 6-9B parameter models based on various open-source base models including Yi, LLaMA2, and Mistral. They are designed to provide strong performance for retrieval-augmented generation (RAG) tasks while remaining efficient enough to run on consumer hardware.

These models represent the middle tier in llmware's model offerings:
- **SLIM Models**: Small specialized function-calling models ([see SLIM Models](#4.3))
- **BLING Models**: ~1B parameter generative models ([see BLING Models](#4.1))
- **DRAGON Models**: 6-9B parameter generative models (this document)

DRAGON models are available in multiple formats, including GGUF for CPU deployment and OpenVINO for optimized inference.

Sources: [llmware/model_configs.py:141-175](), [README.md:430-431]()

## 2. Model Architecture and Variants

```mermaid
flowchart TD
    subgraph "DRAGON Model Family"
        dragon["DRAGON Models"]
        dragon --> dragon_yi["DRAGON Yi"]
        dragon --> dragon_mistral["DRAGON Mistral"]
        dragon --> dragon_llama["DRAGON LLaMA2"]
        
        subgraph "Deployment Format"
            formats["Available Formats"]
            formats --> ov["OpenVINO"]
            formats --> gguf["GGUF"]
        end
        
        dragon_yi -.-> ov & gguf
        dragon_mistral -.-> ov & gguf  
        dragon_llama -.-> ov & gguf
    end
```

DRAGON models are available in the following variants, each based on different underlying architectures:

1. **DRAGON Yi**: Based on the Yi-6B/9B model architecture
   - Context window: 4096 tokens
   - Available as: `dragon-yi-9b-ov` (OpenVINO), `dragon-yi-answer-tool` (GGUF)

2. **DRAGON Mistral**: Based on the Mistral 7B model architecture
   - Context window: 2048 tokens
   - Available as: `dragon-mistral-ov` (OpenVINO), `dragon-mistral-answer-tool` (GGUF)

3. **DRAGON LLaMA2**: Based on the LLaMA2 model architecture
   - Context window: 2048 tokens
   - Available as: `dragon-llama2-ov` (OpenVINO), `dragon-llama-answer-tool` (GGUF)

All variants are fine-tuned with instruction data and RAG-specific tasks to optimize their performance for enterprise knowledge applications.

Sources: [llmware/model_configs.py:141-175](), [README.md:430-431]()

## 3. Model Configuration

The DRAGON models are configured with the following default settings in the llmware framework:

```mermaid
classDiagram
    class DragonModel {
        model_family: OVGenerativeModel/GGUFGenerativeModel
        model_category: generative_local
        context_window: 2048-4096
        instruction_following: False
        prompt_wrapper: "human_bot"
        temperature: 0.0
        sample_default: False
        fetch_method: pull_snapshot_from_hf
    }
    
    class DragonYi {
        model_name: dragon-yi-9b-ov
        tokenizer_local: tokenizer_yi.json
        context_window: 4096
        hf_repo: llmware/dragon-yi-9b-ov
    }
    
    class DragonMistral {
        model_name: dragon-mistral-ov
        tokenizer_local: tokenizer_mistral.json
        context_window: 2048
        hf_repo: llmware/dragon-mistral-ov
    }
    
    class DragonLlama {
        model_name: dragon-llama2-ov
        tokenizer_local: tokenizer_ll2.json
        context_window: 2048
        hf_repo: llmware/dragon-llama2-ov
    }
    
    DragonModel <|-- DragonYi
    DragonModel <|-- DragonMistral
    DragonModel <|-- DragonLlama
```

Each DRAGON model is registered in the `ModelCatalog` with specific configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_family` | `OVGenerativeModel` or `GGUFGenerativeModel` | The model implementation class |
| `model_category` | `generative_local` | Categorizes the model as local generative LLM |
| `context_window` | 2048 or 4096 | Maximum input context length |
| `instruction_following` | `False` | Whether model requires specific instruction format |
| `prompt_wrapper` | `"human_bot"` | The prompt format used for the model |
| `temperature` | 0.0 | Default temperature setting (deterministic) |
| `sample_default` | `False` | Whether to use sampling by default |
| `model_location` | `"llmware_repo"` | Where the model files are stored |
| `tokenizer_local` | Varies by model | Name of the tokenizer file |

Sources: [llmware/model_configs.py:141-175](), [llmware/models.py:492-516]()

## 4. Loading and Using DRAGON Models

DRAGON models can be loaded through the central `ModelCatalog` interface like other models in the llmware framework.

### 4.1 Basic Loading

```python
from llmware.models import ModelCatalog
from llmware.prompts import Prompt

# Load a DRAGON model using ModelCatalog
dragon_model = ModelCatalog().load_model("dragon-yi-9b-ov")

# Or load through Prompt for easier integration
prompter = Prompt().load_model("dragon-yi-9b-ov")
```

### 4.2 Integration with Prompt and RAG Workflow

```mermaid
flowchart LR
    subgraph "DRAGON Model RAG Workflow"
        direction LR
        query["User Query"] --> prompt["Prompt"]
        prompt --> library["Library.add_source_document()"]
        library --> model["DRAGON Model"]
        model --> response["Response with Evidence"]
    end
```

DRAGON models are designed to be used with the llmware `Prompt` class, which provides a complete interface for RAG applications:

```python
from llmware.prompts import Prompt
from llmware.library import Library

# Create a library and add documents
lib = Library().create_new_library("my_knowledge_base")
lib.add_files("/path/to/documents")

# Create a prompt with a DRAGON model
prompter = Prompt().load_model("dragon-yi-9b-ov")

# Add source material from the library
prompter.add_source_new_query(lib, query="financial regulations", query_type="semantic", result_count=5)

# Run inference with the prompt and sources
responses = prompter.prompt_with_source("What are the key financial regulations mentioned in these documents?")

# Check evidence supporting the response
fact_check = prompter.evidence_check_sources(responses)
```

Sources: [llmware/models.py:486-491](), [llmware/prompts.py:47-107]()

## 5. Model Capabilities and Use Cases

DRAGON models are particularly well-suited for:

1. **Enterprise RAG applications**: Where document understanding and accurate responses based on evidence are critical
2. **Local deployment**: When data privacy or offline operation is required
3. **Mid-complexity reasoning**: When the lightweight BLING models are insufficient but larger models are unnecessary
4. **Resource-constrained environments**: Where larger models would be too resource-intensive

### 5.1 Performance Considerations

DRAGON models strike a balance between the smaller BLING models and larger commercial models:

| Aspect | DRAGON Models | Comparison |
|--------|--------------|------------|
| Parameters | 6-9B | Larger than BLING (~1B), smaller than many commercial models (>70B) |
| Context Window | 2048-4096 tokens | Sufficient for most RAG use cases |
| Hardware Requirements | Medium | Can run on CPU (GGUF) or with OpenVINO acceleration |
| Inference Speed | Medium | Faster than larger models, slower than BLING models |
| Accuracy | High for RAG | Optimized specifically for retrieval-augmented generation tasks |

Sources: [README.md:430-431](), [llmware/model_configs.py:141-175]()

## 6. Integration with llmware Architecture

```mermaid
flowchart TD
    subgraph "llmware Framework"
        direction TB
        lib["Library<br>(Document Management)"] --> query["Query<br>(Retrieval)"]
        query --> prompt["Prompt<br>(Integration)"]
        prompt --> modelcat["ModelCatalog"]
        modelcat --> dragon["DRAGON Models"]
        
        subgraph "DRAGON Implementation"
            dragon --> ov["OVGenerativeModel<br>(OpenVINO)"]
            dragon --> gguf["GGUFGenerativeModel<br>(GGUF)"]
            ov & gguf --> basemodel["BaseModel<br>(Common Interface)"]
        end
    end
```

DRAGON models are tightly integrated with the llmware architecture:

1. **ModelCatalog Integration**: DRAGON models are registered in the `ModelCatalog` and can be loaded using the standard interface.

2. **Multiple Implementation Options**:
   - `OVGenerativeModel`: Optimized for Intel hardware using OpenVINO
   - `GGUFGenerativeModel`: Quantized models that can run efficiently on CPU

3. **Prompt Class Integration**: DRAGON models are fully compatible with the `Prompt` class, which manages the integration of retrieved information and inference.

4. **Source Management**: DRAGON models work with the source management features of llmware, enabling evidence-based responses.

Sources: [llmware/models.py:59-65](), [llmware/models.py:486-491]()

## 7. Downloading and Availability

DRAGON models are hosted on Hugging Face and can be automatically downloaded when requested through the `ModelCatalog`:

```python
from llmware.models import ModelCatalog

# Models will be automatically downloaded on first use
model = ModelCatalog().load_model("dragon-yi-9b-ov")
```

The models are downloaded from the following Hugging Face repositories:

- DRAGON Yi: [llmware/dragon-yi-9b-ov](https://huggingface.co/llmware/dragon-yi-9b-ov)
- DRAGON Mistral: [llmware/dragon-mistral-ov](https://huggingface.co/llmware/dragon-mistral-ov)
- DRAGON LLaMA2: [llmware/dragon-llama2-ov](https://huggingface.co/llmware/dragon-llama2-ov)

The download process is handled by the `pull_snapshot_from_hf` method in the `llmware.models` module, which fetches the model files and stores them in the local model repository.

Sources: [llmware/models.py:418-486](), [llmware/model_configs.py:141-175]()

## 8. Conclusion

DRAGON models provide a powerful middle ground in the llmware model ecosystem, offering strong performance for RAG applications while remaining deployable on consumer hardware. Their size (6-9B parameters) makes them particularly suitable for enterprise applications requiring more complex reasoning than what lightweight models can provide, but without the resource requirements of larger models.

When working with document-intensive applications, DRAGON models offer a good balance of performance, accuracy, and resource efficiency, making them an excellent choice for RAG workflows in the llmware framework.

---

# Page: SLIM Models

# SLIM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/SLIM-Agents/README.md](examples/SLIM-Agents/README.md)

</details>



## Purpose and Scope

This document provides comprehensive information about Structured Language Instruction Models (SLIMs), a family of small, specialized models in the llmware framework designed for function calling and multi-step workflows. SLIM models are optimized for specific tasks such as sentiment analysis, named entity recognition, topic classification, and more, enabling efficient and targeted natural language processing. For information about other model families in llmware, see [BLING Models](#4.1) and [DRAGON Models](#4.2).

Sources: [README.md:44-53](), [llmware/agents.py:15-23]()

## Overview of SLIM Models

SLIM (Structured Language Instruction Model) models are small, specialized multi-modal language models designed specifically for function calling and multi-step workflows within the llmware framework. They represent a distinct approach to AI model deployment by focusing on targeted capabilities rather than general-purpose language understanding. 

Each SLIM model is optimized for a specific function, such as sentiment analysis, entity extraction, or topic classification. This specialization allows them to perform efficiently on CPU hardware while delivering high-quality results for their designated tasks.

```mermaid
graph TD
    subgraph "SLIM Models in llmware Framework"
        SLIM["SLIM Models"] --> FunctionCalling["Function Calling API"]
        SLIM --> Tools["Tool Specialization"]
        SLIM --> MultiStep["Multi-Step Workflows"]
    end

    subgraph "Integration Points"
        ModelCatalog["ModelCatalog Class"] --> LoadModel["load_model()"]
        LLMfx["LLMfx Class"] --> LoadTool["load_tool()"]
        LLMfx --> ExecFunctionCall["exec_function_call()"]
    end

    SLIM ---> ModelCatalog
    SLIM ---> LLMfx
```

Sources: [README.md:44-53](), [llmware/agents.py:15-23](), [examples/SLIM-Agents/using-slim-q-gen.py:1-28](), [examples/SLIM-Agents/using-slim-qa-gen.py:1-27]()

## SLIM Model Types

The complete SLIM family includes 16 specialized models, each delivered in two packages: a Pytorch/HuggingFace FP16 model and a quantized "tool" designed for fast CPU inference using llmware's embedded GGUF inference engine.

| Model Type | HuggingFace Model | Tool Version | Function |
|------------|------------------|--------------|----------|
| **extract** | slim-extract | slim-extract-tool | Extract custom keys and values |
| **summary** | slim-summary | slim-summary-tool | Summarize text with length parameters |
| **xsum** | slim-xsum | slim-xsum-tool | Generate headlines/titles (extreme summarization) |
| **ner** | slim-ner | slim-ner-tool | Extract named entities (people, places, companies, misc) |
| **sentiment** | slim-sentiment | slim-sentiment-tool | Evaluate sentiment (positive, negative, neutral) |
| **topics** | slim-topics | slim-topics-tool | Generate topic classifications |
| **sa-ner** | slim-sa-ner | slim-sa-ner-tool | Combined sentiment analysis + named entity recognition |
| **boolean** | slim-boolean | slim-boolean-tool | Yes/no responses with explanations |
| **ratings** | slim-ratings | slim-ratings-tool | Apply 1 (low) to 5 (high) ratings |
| **emotions** | slim-emotions | slim-emotions-tool | Assess emotional content |
| **tags** | slim-tags | slim-tags-tool | Auto-generate list of tags |
| **tags-3b** | slim-tags-3b | slim-tags-3b-tool | Enhanced 3B parameter tagging model |
| **intent** | slim-intent | slim-intent-tool | Identify user intent |
| **category** | slim-category | slim-category-tool | High-level category classification |
| **nli** | slim-nli | slim-nli-tool | Natural language inference (evidence supports conclusion) |
| **sql** | slim-sql | slim-sql-tool | Convert text to SQL queries |

### Deployment Formats

Each SLIM model comes in two delivery formats:
- **HuggingFace Models**: Full Pytorch FP16 models hosted on HuggingFace (e.g., `llmware/slim-extract`)
- **Tool Versions**: Quantized GGUF models optimized for CPU inference (e.g., `llmware/slim-extract-tool`)

The tool versions are recommended for most use cases as they provide faster inference on CPU hardware while maintaining quality.

## SLIM Model Architecture and Integration

```mermaid
graph TD
    subgraph "ModelCatalog Integration"
        MC["ModelCatalog"] --> LoadModel["load_model()"]
        LoadModel --> SlimModel["SLIM Model Instance"]
    end
    
    subgraph "LLMfx Agent Integration" 
        Agent["LLMfx"] --> LoadTool["load_tool()"]
        LoadTool --> ToolMap["_get_llm_fx_mapping()"]
        ToolMap --> ToolName["Tool Name Resolution"]
        ToolName --> MC
        Agent --> ExecFunctionCall["exec_function_call()"]
        ExecFunctionCall --> FunctionCall["model.function_call()"]
    end
    
    subgraph "SLIM Function Categories"
        FunctionCall --> Analysis["Analysis Functions"]
        Analysis --> SlimSentiment["slim-sentiment-tool"]
        Analysis --> SlimNer["slim-ner-tool"] 
        Analysis --> SlimTopics["slim-topics-tool"]
        
        FunctionCall --> Extraction["Extraction Functions"]
        Extraction --> SlimExtract["slim-extract-tool"]
        Extraction --> SlimBoolean["slim-boolean-tool"]
        
        FunctionCall --> Generation["Generation Functions"]
        Generation --> SlimSummary["slim-summary-tool"]
        Generation --> SlimXsum["slim-xsum-tool"]
        Generation --> SlimSql["slim-sql-tool"]
    end
```

```mermaid
graph LR
    subgraph "SLIM Model Deployment Pipeline"
        HF["HuggingFace Models"] --> PyTorch["llmware/slim-extract"]
        HF --> GGUF["llmware/slim-extract-tool"]
        
        PyTorch --> HFGenerativeModel["HFGenerativeModel"]
        GGUF --> GGUFGenerativeModel["GGUFGenerativeModel"] 
        
        HFGenerativeModel --> FunctionCallAPI["function_call()"]
        GGUFGenerativeModel --> FunctionCallAPI
        
        FunctionCallAPI --> StructuredOutput["Structured Dictionary Output"]
    end
```

Sources: [llmware/agents.py:681-746](), [examples/SLIM-Agents/using-slim-q-gen.py:1-28](), [examples/SLIM-Agents/using-slim-qa-gen.py:1-27]()

## Function Calling Capabilities

SLIM models implement a standardized function calling interface, allowing them to be used as specialized tools for specific tasks. The function calling mechanism enables structured input and output, making it easier to integrate these models into complex workflows.

```mermaid
sequenceDiagram
    participant A as "Application"
    participant L as "LLMfx Agent"
    participant M as "ModelCatalog"
    participant S as "SLIM Model"
    
    A->>L: load_work(text)
    A->>L: load_tool("sentiment")
    L->>M: load_model("slim-sentiment-tool")
    M->>L: Return model instance
    A->>L: sentiment()
    L->>S: function_call(text, function="classify", params=["sentiment"])
    S->>L: Return structured response
    L->>A: Return processed result
```

### Function Call Structure

When making a function call to a SLIM model, the following parameters are typically used:

1. `text` - The input text to process
2. `function` - The function to execute (usually "classify")
3. `params` - Specific parameters for the function call
4. `get_logits` - Whether to return prediction confidence scores

The response from a SLIM model is typically structured as a dictionary, with the key results under the `llm_response` key. For specialized tasks, the structure varies according to the model's purpose.

Sources: [llmware/agents.py:473-670](), [examples/SLIM-Agents/using-slim-q-gen.py:52-59]()

## Integration with LLMfx Agent Framework

SLIM models are tightly integrated with the LLMfx agent framework, which provides a high-level orchestration layer for multi-model, multi-step workflows. The LLMfx class enables loading SLIM models as tools, executing function calls, and managing the workflow state.

```mermaid
graph TD
    subgraph "LLMfx Agent Integration"
        Agent["LLMfx Agent"] --> LoadWork["load_work(text)"]
        Agent --> LoadTool["load_tool(tool_type)"]
        Agent --> ExecFunction["exec_function_call(tool_type, text, params)"]
        
        LoadTool --> ModelCatalog["ModelCatalog.load_model()"]
        ExecFunction --> FunctionCall["model.function_call()"]
        
        FunctionCall --> Response["Structured Response"]
        Response --> Report["agent.report"]
        Response --> ResponseList["agent.response_list"]
    end
```

### Key Integration Methods

| Method | Purpose |
|--------|---------|
| `load_tool(tool_type)` | Loads a SLIM model by tool type |
| `exec_function_call(tool_type, text, params)` | Executes a function call on the specified tool |
| `sentiment()`, `topics()`, etc. | Convenience methods for specific function calls |

Sources: [llmware/agents.py:435-463](), [llmware/agents.py:473-564](), [llmware/agents.py:681-746]()

## Loading and Using SLIM Models

SLIM models can be loaded and used either directly through the ModelCatalog or via the LLMfx agent framework.

### Direct Loading via ModelCatalog

```python
from llmware.models import ModelCatalog

# Load a SLIM model directly
model = ModelCatalog().load_model("slim-sentiment-tool")

# Make a function call
result = model.function_call("I really enjoyed this product!", 
                            function="classify", 
                            params=["sentiment"],
                            get_logits=True)
```

### Using with LLMfx Agent

```python
from llmware.agents import LLMfx

# Create an agent
agent = LLMfx()

# Load text to process
agent.load_work("I really enjoyed this product!")

# Load the sentiment tool
agent.load_tool("sentiment")

# Execute sentiment analysis
agent.sentiment()

# Get the report
report = agent.show_report()
```

### Batch Processing with SLIM Models

```python
from llmware.agents import LLMfx

# Process multiple texts
texts = [
    "This quarter was excellent with strong growth.",
    "Not the worst results, but overall negative signals.",
    "On balance, this was an average result."
]

agent = LLMfx()
agent.load_tool("sentiment")
agent.load_work(texts)

# Process all texts in batch
while True:
    agent.sentiment()
    if not agent.increment_work_iteration():
        break

# Get batch results
response_output = agent.response_list
```

Sources: [README.md:473-516](), [examples/SLIM-Agents/using-slim-q-gen.py:30-72]()

## Specialized SLIM Model Examples

### Extract Model with Fallback Strategy

The `slim-extract-tool` can be combined with secondary lookups when information is not found in the primary source:

```python
from llmware.models import ModelCatalog
from llmware.parsers import WikiParser

def extract_with_fallback(text, extract_key):
    model = ModelCatalog().load_model("slim-extract-tool", temperature=0.0)
    
    # Primary extraction attempt
    response = model.function_call(text, function="extract", params=[extract_key])
    dict_key = extract_key.replace(" ", "_")
    
    if dict_key in response["llm_response"] and response["llm_response"][dict_key]:
        return response["llm_response"][dict_key][0]
    
    # Fallback: extract company name and lookup in Wikipedia
    company_response = model.function_call(text, function="extract", params=["company name"])
    if "company_name" in company_response["llm_response"]:
        company_name = company_response["llm_response"]["company_name"][0]
        wiki_info = WikiParser().add_wiki_topic(company_name, target_results=1)
        
        if wiki_info:
            supplemental_text = wiki_info["articles"][0]["summary"]
            fallback_response = model.function_call(supplemental_text, params=[extract_key])
            return fallback_response["llm_response"].get(dict_key, ["Not found"])[0]
    
    return "Not found"
```

### Multi-Query Extract Processing

```python
from llmware.models import ModelCatalog

def multi_query_extract(text, queries):
    model = ModelCatalog().load_model("slim-extract-tool", temperature=0.0, max_output=200)
    output_dict = {}
    
    for query in queries:
        response = model.function_call(text, function="extract", params=[query])
        output_dict.update(response["llm_response"])
    
    return output_dict

# Example usage
text = "I am John Doe, I visited Peter, a therapist in NYC for 5 therapy sessions."
queries = ["consultant specialty", "consultant name", "consultant location", "consultant advice"]
results = multi_query_extract(text, queries)
```

## Multi-Step Agent Workflows with SLIM Models

SLIM models excel when used together in multi-step workflows. The `LLMfx` class orchestrates multiple SLIM models through its work queue system and tool management.

```mermaid
graph TD
    subgraph "LLMfx Multi-Step Workflow"
        LoadWork["agent.load_work()"] --> WorkQueue["Work Queue"]
        LoadToolList["agent.load_tool_list()"] --> ToolRegistry["Tool Registry"]
        
        WorkQueue --> TextProcessing["Text Processing Loop"]
        ToolRegistry --> TextProcessing
        
        TextProcessing --> SentimentCall["agent.sentiment()"]
        TextProcessing --> TopicsCall["agent.topics()"]
        TextProcessing --> NerCall["agent.ner()"]
        TextProcessing --> ExtractCall["agent.extract()"]
        
        SentimentCall --> ExecFunctionCall["exec_function_call()"]
        TopicsCall --> ExecFunctionCall
        NerCall --> ExecFunctionCall
        ExtractCall --> ExecFunctionCall
        
        ExecFunctionCall --> ResponseList["agent.response_list"]
        ExecFunctionCall --> Report["agent.report"]
        
        ResponseList --> ShowReport["agent.show_report()"]
        Report --> ShowReport
    end
```

### Complex Multi-Step Analysis Example

```python
from llmware.agents import LLMfx
from llmware.library import Library
from llmware.retrieval import Query

def multistep_analysis():
    # Create library and load documents
    my_lib = Library().create_new_library("analysis_lib")
    my_lib.add_files("/path/to/documents")
    
    # Query for specific content
    search_results = Query(my_lib).text_query("ibm")
    
    # Create agent with multiple tools
    agent = LLMfx()
    agent.load_tool_list(["sentiment", "emotions", "topic", "tags", "ner", "answer"])
    
    # Load search results into work queue
    agent.load_work(search_results)
    
    # Process all items with sentiment analysis
    while True:
        agent.sentiment()
        if not agent.increment_work_iteration():
            break
    
    # Follow up on negative sentiment items
    follow_up_list = agent.follow_up_list(key="sentiment", value="negative")
    
    for job_index in follow_up_list:
        agent.set_work_iteration(job_index)
        agent.exec_multitool_function_call(["tags", "emotions", "topics", "ner"])
        agent.answer("What is a brief summary?", key="summary")
    
    return agent.show_report(follow_up_list)
```

### Text-to-SQL with Custom Tables

```python
from llmware.agents import LLMfx
from llmware.resources import CustomTable

def agent_sql_query(queries, db="sqlite", table_name="customer_table"):
    agent = LLMfx()
    agent.load_tool("sql", sample=False, get_logits=True, temperature=0.0)
    
    for query in queries:
        response = agent.query_custom_table(query, db=db, table=table_name)
    
    return agent.research_list

# Example queries
queries = [
    "Which customers have vip customer status of yes?",
    "What is the highest annual spend of any customer?",
    "Which customer has account number 1234953"
]

results = agent_sql_query(queries)
```

Sources: [README.md:473-516]()

## Technical Implementation Details

SLIM models integrate with llmware through the `ModelCatalog` and `LLMfx` agent framework. The implementation provides both direct model access and orchestrated agent workflows.

```mermaid
graph TD
    subgraph "ModelCatalog Layer"
        MC["ModelCatalog"] --> RegisterModel["register_model()"]
        RegisterModel --> ModelRegistry["_ModelRegistry._models"]
        MC --> LoadModel["load_model()"]
        LoadModel --> SlimInstance["SLIM Model Instance"]
    end
    
    subgraph "LLMfx Agent Layer"
        LLMfx["LLMfx"] --> LoadTool["load_tool(tool_type)"]
        LoadTool --> GetMapping["_get_llm_fx_mapping()"]
        GetMapping --> ToolToModel["Tool -> Model Name Mapping"]
        ToolToModel --> MC
        
        LLMfx --> ExecFunction["exec_function_call()"]
        ExecFunction --> ModelFunctionCall["model.function_call()"]
        ModelFunctionCall --> ResponseProcessing["_process_function_call_response()"]
    end
    
    subgraph "Function Call Pipeline"
        SlimInstance --> FunctionCall["function_call(text, function, params)"]
        FunctionCall --> StructuredOutput["{'llm_response': {...}, 'usage': {...}}"]
        StructuredOutput --> AgentReport["agent.report / agent.response_list"]
    end
```

### Core Implementation Classes

| Class | File Location | Purpose |
|-------|---------------|---------|
| `LLMfx` | `llmware/agents.py` | Agent orchestration and tool management |
| `ModelCatalog` | `llmware/models.py` | Model loading and registry management |
| `GGUFGenerativeModel` | `llmware/models.py` | GGUF model inference engine |
| `_ModelRegistry` | `llmware/models.py` | Model name and configuration registry |

### Function Call Flow

1. **Tool Loading**: `LLMfx.load_tool("sentiment")` maps to `"slim-sentiment-tool"` via `_get_llm_fx_mapping()`
2. **Model Loading**: `ModelCatalog().load_model("slim-sentiment-tool")` returns a `GGUFGenerativeModel` instance
3. **Function Execution**: `agent.sentiment()` calls `exec_function_call("sentiment", text, params)`
4. **Model Inference**: `model.function_call(text, function="classify", params=["sentiment"])`
5. **Response Processing**: Structured output added to `agent.response_list` and `agent.report`

### GGUF Integration

SLIM tool models leverage llmware's embedded GGUF inference engine for CPU-optimized performance:

```mermaid
graph LR
    subgraph "GGUF Integration Pipeline"
        GGUFModel["GGUF Model File"] --> GGUFConfigs["GGUFConfigs"]
        GGUFConfigs --> InferenceEngine["Embedded GGUF Engine"]
        InferenceEngine --> TokenizerLoad["Tokenizer Loading"]
        TokenizerLoad --> ModelInference["CPU Inference"]
        ModelInference --> StructuredDecoding["Structured Output Decoding"]
    end
```

## Best Practices and Optimization

When working with SLIM models, consider the following best practices:

1. **Model Selection**:
   - For faster processing, use tiny-llama-based models
   - For higher quality results, use phi-3-based models
   - For inference use cases, prefer GGUF versions over PyTorch

2. **Temperature Settings**:
   - For deterministic results, use lower temperature (0.0-0.3)
   - For creative outputs (like question generation), use higher temperature (0.4-0.8)

3. **Parameter Tuning**:
   - Customize `params` for targeted extractions or specific questions
   - Use `get_logits=True` when confidence scores are important

4. **Resource Management**:
   - Load only the tools you need
   - Use `unload_tool()` to free up memory when a tool is no longer needed

5. **Response Handling**:
   - Always check if "llm_response" exists in the response
   - For specialized models, verify the expected output structure

Sources: [examples/SLIM-Agents/using-slim-q-gen.py:33-73](), [examples/SLIM-Agents/using-slim-qa-gen.py:37-116]()

## Use Cases and Applications

SLIM models are particularly useful for:

1. **Information Extraction**: Identifying and extracting specific entities, topics, or data points from text
2. **Classification Tasks**: Sentiment analysis, topic classification, and boolean question answering
3. **Content Generation**: Creating questions, question-answer pairs, and summaries
4. **Database Operations**: Converting natural language to SQL queries
5. **Multi-Step Agents**: Building complex workflows that combine multiple specialized models
6. **Educational Tools**: Generating quizzes, study materials, and knowledge tests
7. **Search Enhancement**: Creating question-based search indices

By leveraging these specialized models, developers can create efficient, focused applications that perform well on standard hardware without requiring large, general-purpose language models.

Sources: [README.md:44-53](), [README.md:473-516](), [examples/SLIM-Agents/using-slim-q-gen.py:15-20]()

---

# Page: GGUF Integration

# GGUF Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmware/dataset_tools.py](llmware/dataset_tools.py)
- [llmware/gguf_configs.py](llmware/gguf_configs.py)
- [llmware/status.py](llmware/status.py)
- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This document explains how to configure, load, and optimize GGUF (GPT-Generated Unified Format) models in llmware. GGUF models provide efficient CPU and GPU inference through integration with llama.cpp, offering quantized models that can run on a wide range of hardware configurations. For information about other model types in llmware, see [Models Overview](#4).

## GGUF Architecture Overview

GGUF integration in llmware provides a bridge between Python applications and the llama.cpp inference engine. The system uses platform-specific shared libraries and ctypes bindings to enable efficient model loading and inference across different hardware configurations.

### GGUF System Components

The GGUF implementation consists of several key components working together:

```mermaid
flowchart TB
    subgraph "Application Layer"
        A["GGUFGenerativeModel"] --> B["GGUFConfigs"]
        A --> C["ModelCatalog"]
    end

    subgraph "Python Bindings"
        D["ctypes bindings"] --> E["llama.cpp structures"]
        D --> F["_LlamaModel"]
        D --> G["_LlamaContext"]
        D --> H["_LlamaBatch"]
    end

    subgraph "Native Libraries"
        I["libllama_win.dll"] 
        J["libllama.so"]
        K["libllama.dylib"]
        L["CUDA libraries"]
    end

    subgraph "Hardware"
        M["CPU inference"]
        N["GPU/CUDA inference"] 
        O["Mac Metal acceleration"]
    end

    A --> D
    E --> I & J & K & L
    I & J & K --> M
    L --> N
    K --> O
```

Sources: [llmware/gguf_configs.py:16-23](), [llmware/gguf_configs.py:662-723](), [llmware/gguf_configs.py:849-933]()

### Platform-Specific Library Selection

The `GGUFConfigs` class automatically selects appropriate libraries based on platform and available hardware:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        A["sys.platform"] --> B{"Platform Type"}
        B -->|"win32"| C["Windows"]
        B -->|"linux"| D["Linux"] 
        B -->|"darwin"| E["macOS"]
    end

    subgraph "Windows Libraries"
        C --> F{"CUDA Available?"}
        F -->|"Yes"| G["gguf_win_cuda/libllama_win.dll"]
        F -->|"No"| H["gguf_win_x86/libllama_win.dll"]
        H --> I["ARM64?"]
        I -->|"Yes"| J["gguf_arm64/libllama.dll"]
    end

    subgraph "Linux Libraries"
        D --> K{"CUDA Available?"}
        K -->|"Yes"| L["gguf_linux_cuda/libllama.so"]
        K -->|"No"| M["gguf_linux_x86/libllama.so"]
    end

    subgraph "macOS Libraries"
        E --> N["gguf_mac/libllama.dylib"]
        N --> O["Metal acceleration"]
    end
```

Sources: [llmware/gguf_configs.py:892-906](), [wheel_archives/README.md:24-28]()

## Platform Support and Configuration

llmware provides comprehensive GGUF support across multiple platforms with automatic hardware detection and optimization. The system includes prebuilt libraries for major platform combinations.

### Supported Platforms

| Platform | CPU Support | GPU Support | Library Name |
|----------|-------------|-------------|--------------|
| Windows x86 | ✓ | CUDA 12.1+ | `gguf_win_x86/libllama_win.dll` |
| Windows CUDA | ✓ | CUDA 12.1+ | `gguf_win_cuda/libllama_win.dll` |
| Windows ARM64 | ✓ | - | `gguf_arm64/libllama.dll` |
| Linux x86 | ✓ | CUDA 12.1+ | `gguf_linux_x86/libllama.so` |
| Linux CUDA | ✓ | CUDA 12.1+ | `gguf_linux_cuda/libllama.so` |
| macOS Metal | ✓ | Metal | `gguf_mac/libllama.dylib` |

Sources: [llmware/gguf_configs.py:892-906](), [wheel_archives/README.md:24-28]()

### CUDA Requirements and Detection

For CUDA-enabled inference, specific requirements must be met:

```mermaid
flowchart TB
    subgraph "CUDA Detection Process"
        A["GGUFConfigs.use_gpu=True"] --> B{"Platform Check"}
        B -->|"Windows/Linux"| C["Check CUDA Drivers"]
        B -->|"macOS"| D["Use Metal"]
        
        C --> E{"CUDA Version >= 12.1?"}
        E -->|"Yes"| F["Load CUDA Library"]
        E -->|"No"| G["Fallback to CPU"]
        
        F --> H{"GPU Layers Available?"}
        H -->|"Yes"| I["n_gpu_layers=50"]
        H -->|"No"| J["CPU Inference"]
        
        G --> J
        D --> K["Metal Acceleration"]
    end
```

Sources: [llmware/gguf_configs.py:866-884](), [wheel_archives/README.md:66-90]()

### Configuration Options

The `GGUFConfigs` class provides extensive configuration options:

```python
from llmware.gguf_configs import GGUFConfigs

# Common configuration adjustments
GGUFConfigs.set_config("use_gpu", True)                    # Enable GPU if available
GGUFConfigs.set_config("n_gpu_layers", 50)                # GPU layer offloading
GGUFConfigs.set_config("max_output_tokens", 2048)         # Maximum output length
GGUFConfigs.set_config("temperature_default", 0.3)        # Default temperature
GGUFConfigs.set_config("custom_lib_path", "/path/to/lib")  # Custom library path
```

Sources: [llmware/gguf_configs.py:862-933]()

## Loading and Using GGUF Models

GGUF models can be loaded through the `ModelCatalog` and used in standard llmware workflows. The system handles model downloading, library loading, and inference setup automatically.

### Basic GGUF Model Loading

```python
from llmware.models import ModelCatalog

# Register a GGUF model from HuggingFace
ModelCatalog().register_gguf_model(
    model_name="llama2-7b-chat",
    gguf_model_repo="TheBloke/Llama-2-7B-Chat-GGUF",
    gguf_model_file_name="llama-2-7b-chat.Q4_K_M.gguf",
    prompt_wrapper="<INST>",
    context_window=4096
)

# Load the model for inference
model = ModelCatalog().load_model("llama2-7b-chat")
```

### GGUF Model Inference Flow

The inference process involves several key components:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GGUF as "GGUFGenerativeModel" 
    participant Config as "GGUFConfigs"
    participant Lib as "llama.cpp Library"
    participant Model as "_LlamaModel"
    participant Context as "_LlamaContext"

    App->>GGUF: load_model()
    GGUF->>Config: get platform configs
    Config-->>GGUF: library_path, use_gpu, etc.
    GGUF->>Lib: load shared library
    GGUF->>Model: llama_load_model_from_file()
    Model-->>GGUF: model pointer
    GGUF->>Context: llama_new_context_with_model()
    Context-->>GGUF: context pointer
    GGUF-->>App: ready for inference

    App->>GGUF: inference(prompt)
    GGUF->>Context: tokenize & decode
    Context-->>GGUF: response tokens
    GGUF-->>App: generated text
```

Sources: [llmware/gguf_configs.py:662-723](), [llmware/gguf_configs.py:725-784]()

### Quantization Support

GGUF models support various quantization levels for different performance/quality tradeoffs:

| Quantization | File Size | Speed | Quality | Use Case |
|--------------|-----------|-------|---------|----------|
| Q2_K | Smallest | Fastest | Lower | Testing, prototyping |
| Q4_0 | Small | Fast | Good | General use |
| Q4_K_M | Medium | Balanced | Better | Recommended default |
| Q5_K_M | Larger | Slower | High | Quality-focused |
| Q8_0 | Largest | Slowest | Highest | Maximum quality |

Sources: [llmware/models.py:780-817]()

## Performance Optimizations

GGUF models provide several optimization strategies to maximize inference performance across different hardware configurations.

### GPU Offloading Configuration

For CUDA and Metal-enabled systems, layers can be offloaded to GPU for acceleration:

```mermaid
flowchart TB
    subgraph "GPU Offloading Strategy"
        A["Model Layers"] --> B{"GPU Available?"}
        B -->|"Yes"| C["n_gpu_layers configuration"]
        B -->|"No"| D["CPU-only inference"]
        
        C --> E["Partial Offloading"]
        C --> F["Full Offloading"]
        
        E --> G["Layers 0-n on GPU"]
        E --> H["Remaining on CPU"]
        
        F --> I["All layers on GPU"]
        
        D --> J["All layers on CPU"]
    end

    subgraph "Platform Optimizations"
        K["Windows CUDA"] --> L["n_gpu_layers=50"]
        M["Linux CUDA"] --> L
        N["macOS Metal"] --> O["Metal acceleration"]
        P["CPU fallback"] --> Q["Multi-threading"]
    end
```

Sources: [llmware/gguf_configs.py:866-884](), [llmware/gguf_configs.py:908-910]()

### Threading and Batch Configuration

CPU performance can be optimized through threading and batching parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_threads` | `cpu_count // 2` | Inference threads |
| `n_threads_batch` | `cpu_count // 2` | Batch processing threads |
| `n_batch` | 2048 | Batch size for processing |
| `n_ctx` | 2048 | Context window size |

```python
from llmware.gguf_configs import GGUFConfigs

# Optimize for multi-core CPU
GGUFConfigs.set_config("n_threads", 8)
GGUFConfigs.set_config("n_threads_batch", 8)

# Increase batch size for throughput
GGUFConfigs._conf_context_params["n_batch"] = 4096
```

Sources: [llmware/gguf_configs.py:908-910](), [llmware/gguf_configs.py:957-974]()

## Advanced Configuration Options

The GGUF implementation provides extensive configuration through the `GGUFConfigs` class, allowing fine-tuning of performance and behavior.

### Core Configuration Categories

```mermaid
classDiagram
    class GGUFConfigs {
        _conf_libs: dict
        _conf_sampling_params: dict  
        _conf_context_params: dict
        get_config(name)
        set_config(name, value)
        get_sampling_params()
    }

    class LibraryConfigs {
        use_gpu: bool
        n_gpu_layers: int
        custom_lib_path: str
        max_output_tokens: int
        temperature_default: float
        llama_cpp_verbose: str
    }

    class SamplingParams {
        top_k: int
        top_p: float
        min_p: float
        temperature: float
        penalty_repeat: float
        penalty_freq: float
    }

    class ContextParams {
        n_ctx: int
        n_batch: int
        n_threads: int
        rope_freq_base: float
        logits_all: bool
        embedding: bool
    }

    GGUFConfigs --> LibraryConfigs
    GGUFConfigs --> SamplingParams
    GGUFConfigs --> ContextParams
```

Sources: [llmware/gguf_configs.py:849-974]()

### Custom Library Integration

For specialized hardware or custom builds, you can specify custom llama.cpp libraries:

```python
from llmware.gguf_configs import GGUFConfigs

# Use custom compiled library
GGUFConfigs.set_config("custom_lib_path", "/path/to/custom/llama_cpp")

# Disable GPU for testing
GGUFConfigs.set_config("use_gpu", False)
GGUFConfigs.set_config("force_gpu", False)

# Adjust output limits
GGUFConfigs.set_config("max_output_tokens", 4096)
```

### Platform-Specific Debugging

Debug output and logging can be controlled for troubleshooting:

```python
import os

# Enable llama.cpp verbose output
os.environ["llama_cpp_verbose"] = "ON"

# For Windows CUDA debugging
os.environ["CUDA_VISIBLE_DEVICES"] = "0"

# Check CUDA availability
import subprocess
result = subprocess.run(["nvcc", "--version"], capture_output=True)
if result.returncode == 0:
    print("CUDA toolkit available")
```

Sources: [llmware/gguf_configs.py:819-847](), [wheel_archives/README.md:66-90]()

## Ctypes Integration with llama.cpp

The GGUF implementation uses extensive ctypes bindings to interface with the native llama.cpp library, providing direct access to C++ functionality.

### Core Ctypes Structures

The implementation includes Python wrappers for key llama.cpp structures:

| Structure | Purpose | Python Class |
|-----------|---------|--------------|
| `llama_model` | Model representation | `_LlamaModel` |
| `llama_context` | Inference context | `_LlamaContext` |
| `llama_batch` | Token batching | `_LlamaBatch` |
| `llama_model_params` | Model parameters | `llama_model_params` |
| `llama_context_params` | Context parameters | `llama_context_params` |

```mermaid
flowchart TB
    subgraph "Python Layer"
        A["GGUFGenerativeModel"] --> B["_LlamaModel"]
        A --> C["_LlamaContext"]
        A --> D["_LlamaBatch"]
    end

    subgraph "Ctypes Bindings"
        B --> E["llama_model_params"]
        C --> F["llama_context_params"]
        D --> G["llama_batch"]
        
        E --> H["llama_load_model_from_file"]
        F --> I["llama_new_context_with_model"]
        G --> J["llama_decode"]
    end

    subgraph "Native llama.cpp"
        H --> K["Model Loading"]
        I --> L["Context Creation"]
        J --> M["Token Processing"]
    end
```

Sources: [llmware/gguf_configs.py:60-233](), [llmware/gguf_configs.py:662-784]()

### Memory Management

The ctypes wrappers include proper cleanup mechanisms:

```python
class _LlamaModel:
    def __del__(self):
        if self.model is not None and self._llama_free_model is not None:
            self._llama_free_model(self.model)
            self.model = None

class _LlamaContext:
    def __del__(self):
        if self.ctx is not None and self._llama_free is not None:
            self._llama_free(self.ctx)
            self.ctx = None
```

Sources: [llmware/gguf_configs.py:688-692](), [llmware/gguf_configs.py:719-723]()

## Complete Example: Registering and Using a Custom Model

Here's a complete example showing the registration and use of a custom HuggingFace model:

```python
from llmware.models import ModelCatalog
from llmware.prompts import Prompt

# 1. Register the model
ModelCatalog().register_new_hf_generative_model(
    hf_model_name="microsoft/phi-2",
    llmware_lookup_name="phi-2",
    context_window=2048,
    prompt_wrapper="human_bot"
)

# 2. Load the model in a prompt
prompt = Prompt().load_model("phi-2")

# 3. Use the model
response = prompt.prompt("What is machine learning?")
print(response)
```

For more advanced RAG applications:

```python
from llmware.library import Library
from llmware.models import ModelCatalog
from llmware.prompts import Prompt

# Register embedding and generative models
ModelCatalog().register_sentence_transformer_model(
    model_name="all-MiniLM-L6-v2",
    embedding_dims=384,
    context_window=512
)

ModelCatalog().register_new_hf_generative_model(
    hf_model_name="microsoft/phi-2",
    llmware_lookup_name="phi-2",
    context_window=2048,
    prompt_wrapper="human_bot"
)

# Create library and add documents
library = Library().create_new_library("research_papers")
library.add_files("/path/to/papers")

# Install embedding
library.install_new_embedding(embedding_model_name="all-MiniLM-L6-v2")

# RAG workflow with custom models
prompt = Prompt(library=library).load_model("phi-2")
response = prompt.prompt_with_source("Summarize the main findings in these papers.")
print(response)
```

Sources: [llmware/models.py:712-752](), [llmware/models.py:754-778](), [llmware/prompts.py:218-256]()

## Conclusion

Custom models in llmware provide flexibility to integrate a wide range of models into your workflows. By using the `ModelCatalog` registration methods, you can add models from HuggingFace, local GGUF files, SentenceTransformers, OpenAI-compatible APIs, and Ollama instances, among others. Once registered, these models can be seamlessly integrated with llmware's core components for RAG, text generation, and embedding tasks.

---

# Page: WhisperCPP Integration

# WhisperCPP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Models/using-whisper-cpp-sample-files.py](examples/Models/using-whisper-cpp-sample-files.py)
- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [llmware/graph.py](llmware/graph.py)
- [llmware/setup.py](llmware/setup.py)
- [llmware/web_services.py](llmware/web_services.py)

</details>



This document covers the WhisperCPP integration in llmware, which provides voice-to-text capabilities using Whisper CPP models. This integration enables automatic speech recognition (ASR) functionality for processing audio files and converting speech to text within llmware workflows.

For information about other model integrations, see [GGUF Integration](#4.4) for general GGUF model patterns, [SLIM Models](#4.3) for function calling models, and [ModelCatalog](#3.2) for the general model loading system.

## Overview

WhisperCPP integration was introduced in llmware 0.2.11 and provides a streamlined interface for using OpenAI's Whisper models through the faster CPP implementation. The integration supports multiple languages, various model sizes, and includes comprehensive sample datasets for testing and development.

The system handles audio file processing through the standard llmware model interface, making it consistent with other model types while providing specialized configuration options for speech recognition tasks.

Sources: [examples/Models/using-whisper-cpp-sample-files.py:1-23](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:9-29]()

## System Architecture

### WhisperCPP Integration Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application"]
        ModelCatalog["ModelCatalog"]
        GGUFConfigs["GGUFConfigs"]
    end
    
    subgraph "Model Management"
        WhisperModel["whisper-cpp-base-english"]
        ModelLoad["model.load_model()"]
        ModelInference["model.inference()"]
    end
    
    subgraph "Configuration System"
        VerboseConfig["whisper_cpp_verbose"]
        LanguageConfig["whisper_language"] 
        RealtimeConfig["whisper_cpp_realtime_display"]
        SegmentConfig["whisper_remove_segment_markers"]
    end
    
    subgraph "Sample Data System"
        Setup["Setup"]
        LoadVoiceFiles["load_voice_sample_files()"]
        S3Bucket["AWS S3 Bucket"]
        SampleCategories["famous_quotes | greatest_speeches | youtube_demos | earnings_calls"]
    end
    
    subgraph "Audio Processing"
        AudioFiles["WAV Files"]
        Inference["Speech Recognition"]
        Response["llm_response + usage"]
    end
    
    UserCode --> ModelCatalog
    UserCode --> GGUFConfigs
    ModelCatalog --> ModelLoad
    ModelLoad --> WhisperModel
    
    GGUFConfigs --> VerboseConfig
    GGUFConfigs --> LanguageConfig
    GGUFConfigs --> RealtimeConfig
    GGUFConfigs --> SegmentConfig
    
    Setup --> LoadVoiceFiles
    LoadVoiceFiles --> S3Bucket
    S3Bucket --> SampleCategories
    
    WhisperModel --> ModelInference
    AudioFiles --> ModelInference
    ModelInference --> Inference
    Inference --> Response
```

Sources: [examples/Models/using-whisper-cpp-sample-files.py:25-37](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:162-176]()

### Model Loading and Configuration Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GGUFConfigs as "GGUFConfigs"
    participant ModelCatalog as "ModelCatalog" 
    participant WhisperModel as "Whisper Model"
    participant AudioFile as "Audio File"
    
    Note over App,AudioFile: Configuration Phase
    App->>GGUFConfigs: set_config("whisper_cpp_verbose", "OFF")
    App->>GGUFConfigs: set_config("whisper_language", "en")
    App->>GGUFConfigs: set_config("whisper_remove_segment_markers", True)
    
    Note over App,AudioFile: Model Loading Phase
    App->>ModelCatalog: load_model("whisper-cpp-base-english")
    ModelCatalog-->>App: model instance
    
    Note over App,AudioFile: Inference Phase
    App->>WhisperModel: inference(audio_file_path)
    WhisperModel->>AudioFile: process audio
    AudioFile-->>WhisperModel: audio data
    WhisperModel-->>App: {"llm_response": text, "usage": stats}
```

Sources: [examples/Models/using-whisper-cpp-sample-files.py:30-37](), [examples/Models/using-whisper-cpp-sample-files.py:56-72]()

## Model Loading and Usage

### Basic Model Loading

The WhisperCPP models are loaded through the standard `ModelCatalog` interface with specific model identifiers:

```python
from llmware.models import ModelCatalog

# Load the base English Whisper model
model = ModelCatalog().load_model("whisper-cpp-base-english")

# Perform inference on an audio file
response = model.inference("/path/to/audio.wav")
```

The model identifier `"whisper-cpp-base-english"` is the primary Whisper model available through the integration.

Sources: [examples/Models/using-whisper-cpp-sample-files.py:56-58](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:204-206]()

### Response Format

WhisperCPP models return a standardized response format:

| Field | Type | Description |
|-------|------|-------------|
| `llm_response` | `str` | Transcribed text from the audio |
| `usage` | `dict` | Processing statistics including duration, segments, and language |

The usage dictionary contains:
- `duration-seconds`: Audio file duration in seconds
- `segments`: Number of audio segments processed  
- `language`: Detected/configured language code

Sources: [examples/Models/using-whisper-cpp-sample-files.py:68-71](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:216-219]()

## Configuration Options

### GGUFConfigs Settings

WhisperCPP behavior is controlled through `GGUFConfigs` with the following options:

| Configuration Key | Type | Default | Description |
|------------------|------|---------|-------------|
| `whisper_cpp_verbose` | `str` | `"OFF"` | Controls verbose output from Whisper CPP |
| `whisper_cpp_realtime_display` | `bool` | `True` | Shows real-time processing output |
| `whisper_language` | `str` | `"en"` | Target language for transcription |
| `whisper_remove_segment_markers` | `bool` | `True` | Removes segment timing markers from output |

### Configuration Examples

```python
from llmware.gguf_configs import GGUFConfigs

# Configure Whisper settings
GGUFConfigs().set_config("whisper_cpp_verbose", "OFF")
GGUFConfigs().set_config("whisper_cpp_realtime_display", True)
GGUFConfigs().set_config("whisper_language", "en")  # or 'es', 'fr', 'de', 'it'...
GGUFConfigs().set_config("whisper_remove_segment_markers", True)
```

Sources: [examples/Models/using-whisper-cpp-sample-files.py:30-36](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:168-174]()

## Sample Files and Setup

### Sample File Categories

The WhisperCPP integration includes comprehensive sample datasets accessible through `Setup().load_voice_sample_files()`:

| Category | Size | Description |
|----------|------|-------------|
| `famous_quotes` | ~20 files | Small WAV files with movie/speech clips |
| `greatest_speeches` | ~60 files | Historical speeches in English |
| `youtube_demos` | ~3 files | WAV files from llmware YouTube videos |
| `earnings_calls` | ~4 files | Public company earnings call recordings |

### Sample File Loading

```mermaid
graph LR
    subgraph "Setup System"
        Setup["Setup()"]
        LoadMethod["load_voice_sample_files()"]
        SmallOnly["small_only parameter"]
    end
    
    subgraph "AWS S3 Storage"
        S3Bucket["llmware_sample_files_bucket"]
        VoiceSmall["voice_small.zip"]
        VoiceAll["voice_all.zip"]
    end
    
    subgraph "Local Storage"
        VoiceSamplesSmall["voice_sample_files_small/"]
        VoiceSamplesAll["voice_sample_files/"]
        Categories["famous_quotes/ | greatest_speeches/ | youtube_demos/ | earnings_calls/"]
    end
    
    Setup --> LoadMethod
    LoadMethod --> SmallOnly
    SmallOnly -->|True| VoiceSmall
    SmallOnly -->|False| VoiceAll
    VoiceSmall --> VoiceSamplesSmall
    VoiceAll --> VoiceSamplesAll
    VoiceSamplesSmall --> Categories
    VoiceSamplesAll --> Categories
```

### Loading Sample Files

The `Setup` class provides methods to download sample voice files:

```python
from llmware.setup import Setup

# Load only famous_quotes samples (smaller download)
voice_samples = Setup().load_voice_sample_files(small_only=True)

# Load all sample categories (~1.9 GB total)
voice_samples = Setup().load_voice_sample_files(small_only=False)
```

Sources: [llmware/setup.py:106-144](), [examples/Models/using-whisper-cpp-sample-files.py:39-53]()

## Usage Patterns

### Processing Sample Files

The typical workflow involves loading sample files and processing them with a Whisper model:

```python
import os
from llmware.models import ModelCatalog
from llmware.setup import Setup

def process_sample_files(example="famous_quotes", small_only=False):
    # Load sample files
    voice_samples = Setup().load_voice_sample_files(small_only=small_only)
    
    # Get specific category path
    fp = os.path.join(voice_samples, example)
    files = os.listdir(fp)
    
    # Load Whisper model
    model = ModelCatalog().load_model("whisper-cpp-base-english")
    
    # Process each WAV file
    for f in files:
        if f.endswith(".wav"):
            prompt = os.path.join(fp, f)
            response = model.inference(prompt)
            
            print("Transcription:", response["llm_response"])
            print("Usage stats:", response["usage"])
```

Sources: [examples/Models/using-whisper-cpp-sample-files.py:39-73](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:187-221]()

### File Processing Loop

```mermaid
graph TD
    subgraph "File Discovery"
        VoiceSamples["voice_samples path"]
        CategoryPath["os.path.join(voice_samples, example)"]
        ListFiles["os.listdir(fp)"]
    end
    
    subgraph "File Processing"
        CheckWAV["f.endswith('.wav')"]
        BuildPath["os.path.join(fp, f)"]
        ModelInference["model.inference(prompt)"]
    end
    
    subgraph "Response Handling"
        LLMResponse["response['llm_response']"]
        UsageStats["response['usage']"]
        Display["print results"]
    end
    
    VoiceSamples --> CategoryPath
    CategoryPath --> ListFiles
    ListFiles --> CheckWAV
    CheckWAV -->|True| BuildPath
    BuildPath --> ModelInference
    ModelInference --> LLMResponse
    ModelInference --> UsageStats
    LLMResponse --> Display
    UsageStats --> Display
```

Sources: [examples/Models/using-whisper-cpp-sample-files.py:50-72]()

## Dependencies and Requirements

### Required Dependencies

WhisperCPP integration requires the `librosa` library for audio processing:

```bash
pip install librosa
```

This dependency is noted in the examples and is essential for proper audio file handling.

### Audio Format Support

The integration primarily supports WAV files, as evidenced by the sample files and filtering logic in the processing examples.

Sources: [examples/Models/using-whisper-cpp-sample-files.py:22-23](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:29](), [examples/Models/using-whisper-cpp-sample-files.py:62]()

## Integration with llmware Ecosystem

### Model Catalog Integration

WhisperCPP models are fully integrated with the `ModelCatalog` system, allowing them to be loaded and used consistently with other model types in llmware workflows.

### Configuration System Integration

The `GGUFConfigs` system provides unified configuration management for WhisperCPP models alongside other GGUF-based models in the llmware ecosystem.

### Sample Data Integration

The `Setup` class provides consistent sample data management, extending the existing `load_sample_files()` pattern to voice data with `load_voice_sample_files()`.

Sources: [examples/Models/using-whisper-cpp-sample-files.py:26-28](), [llmware/setup.py:105-144]()

---

# Page: Document Processing

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [examples/Parsing/README.md](examples/Parsing/README.md)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib)
- [llmware/lib/darwin/arm64/llmware/liboffice_llmware.so](llmware/lib/darwin/arm64/llmware/liboffice_llmware.so)
- [llmware/lib/darwin/arm64/llmware/libpdf_llmware.so](llmware/lib/darwin/arm64/llmware/libpdf_llmware.so)

</details>



Document processing in llmware provides comprehensive capabilities for parsing, text extraction, and chunking across multiple document formats. This system forms the foundation of the Knowledge Ingestion Pipeline, converting raw documents into structured text chunks that can be indexed, searched, and used for RAG applications.

For information about using processed documents in retrieval workflows, see [Library](#3.1). For details about embedding generation from processed text, see [Embeddings](#3.5).

## Architecture Overview

The document processing system is built around native C libraries that provide high-performance parsing for major document formats, integrated through Python interfaces in the `Parser` module.

### Document Processing Pipeline

```mermaid
flowchart TD
    Input["Document Files<br/>(PDF, DOCX, PPTX, XLSX, TXT, HTML, etc.)"] --> Parser["Parser Module<br/>llmware.parsers"]
    
    Parser --> PDFParser["libpdf_llmware.so<br/>ISO-32000 PDF Parser"]
    Parser --> OfficeParser["liboffice_llmware.so<br/>ISO-29500 Office Parser"]
    Parser --> TextParser["Text Parsers<br/>(TXT, HTML, CSV, etc.)"]
    
    PDFParser --> TextChunks["Text Chunks<br/>with Metadata"]
    OfficeParser --> TextChunks
    TextParser --> TextChunks
    
    TextChunks --> Library["Library<br/>Document Collection Manager"]
    Library --> TextDB["Text Collection Database<br/>(MongoDB/Postgres/SQLite)"]
    
    style PDFParser fill:#f9f9f9
    style OfficeParser fill:#f9f9f9
    style TextParser fill:#f9f9f9
```

Sources: [NOTICE:14-16](), [NOTICE:16-18]()

## Core Parsing Components

The document processing system uses specialized native libraries for different document types, providing optimal performance and standards compliance.

### Native Parser Libraries

```mermaid
graph TB
    subgraph "Native C Libraries"
        PDFLib["libpdf_llmware<br/>PDF Parser<br/>ISO-32000 Standard"]
        OfficeLib["liboffice_llmware<br/>Office XML Parser<br/>ISO-29500 Standard"]
        GraphLib["libgraph_llmware<br/>NLP Utilities<br/>Text Processing"]
    end
    
    subgraph "Python Parser Interface"
        ParserModule["llmware.parsers<br/>Python Interface Layer"]
    end
    
    subgraph "Platform Libraries"
        DarwinLibs["Darwin ARM64<br/>(.so/.dylib files)"]
        LinuxLibs["Linux Libraries<br/>(Platform Specific)"]
        WindowsLibs["Windows Libraries<br/>(Platform Specific)"]
    end
    
    ParserModule --> PDFLib
    ParserModule --> OfficeLib
    ParserModule --> GraphLib
    
    PDFLib --> DarwinLibs
    OfficeLib --> DarwinLibs
    GraphLib --> DarwinLibs
    
    PDFLib --> LinuxLibs
    OfficeLib --> LinuxLibs
    GraphLib --> LinuxLibs
    
    PDFLib --> WindowsLibs
    OfficeLib --> WindowsLibs
    GraphLib --> WindowsLibs
```

Sources: [NOTICE:14-18](), [llmware/lib/darwin/arm64/llmware/libpdf_llmware.so](), [llmware/lib/darwin/arm64/llmware/liboffice_llmware.so]()

### Supported Document Formats

| Format | Parser | Description | Standards |
|--------|--------|-------------|-----------|
| PDF | `libpdf_llmware` | Portable Document Format parsing | ISO-32000 |
| DOCX | `liboffice_llmware` | Microsoft Word documents | ISO-29500 |
| PPTX | `liboffice_llmware` | Microsoft PowerPoint presentations | ISO-29500 |
| XLSX | `liboffice_llmware` | Microsoft Excel spreadsheets | ISO-29500 |
| TXT | Text Parser | Plain text files | UTF-8/ASCII |
| HTML | Text Parser | HTML documents | HTML5 |
| CSV | Text Parser | Comma-separated values | RFC 4180 |
| JSON | Text Parser | JSON documents | RFC 7159 |

Sources: [NOTICE:14-18]()

## Text Extraction and Chunking

The parsing system extracts text content and automatically chunks it into manageable segments for downstream processing. Each chunk includes metadata about its source document and position.

### Chunking Strategy

```mermaid
flowchart LR
    Document["Source Document"] --> Extraction["Text Extraction<br/>Preserve Structure"]
    
    Extraction --> Chunking["Intelligent Chunking<br/>- Paragraph boundaries<br/>- Sentence boundaries<br/>- Token limits<br/>- Semantic coherence"]
    
    Chunking --> Metadata["Metadata Assignment<br/>- Document ID<br/>- Page number<br/>- Chunk sequence<br/>- Character positions<br/>- Document type"]
    
    Metadata --> Storage["Chunk Storage<br/>Ready for indexing"]
    
    style Extraction fill:#f9f9f9
    style Chunking fill:#f9f9f9
    style Metadata fill:#f9f9f9
```

Sources: [NOTICE:18]()

### Chunk Metadata Structure

Each processed text chunk contains comprehensive metadata for traceability and retrieval:

```mermaid
classDiagram
    class TextChunk {
        +text: string
        +doc_id: string
        +chunk_id: string
        +page_num: integer
        +block_sequence: integer
        +char_start: integer
        +char_end: integer
        +word_count: integer
        +special_field1: string
        +file_type: string
        +file_source: string
        +added_to_collection: timestamp
        +table: boolean
        +header_text: string
        +external_files: list
        +coords_x: float
        +coords_y: float
        +coords_cx: float
        +coords_cy: float
    }
    
    class DocumentMetadata {
        +filename: string
        +file_type: string
        +file_size: integer
        +pages: integer
        +author: string
        +subject: string
        +creator: string
        +producer: string
        +created_date: timestamp
        +modified_date: timestamp
    }
    
    TextChunk --> DocumentMetadata : "belongs to"
```

Sources: [NOTICE:14-18]()

## Parser Integration with Library System

The document processing components integrate seamlessly with the `Library` class to provide a complete document ingestion workflow.

### Integration Architecture

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant PDFLib as "libpdf_llmware"
    participant OfficeLib as "liboffice_llmware"
    participant Database
    
    User->>Library: "add_files('/path/to/docs')"
    Library->>Library: "scan directory for documents"
    
    loop "For each document"
        Library->>Parser: "parse_document(file_path, file_type)"
        
        alt "PDF Document"
            Parser->>PDFLib: "extract_text_with_coordinates()"
            PDFLib-->>Parser: "text chunks + metadata"
        else "Office Document"
            Parser->>OfficeLib: "parse_office_xml()"
            OfficeLib-->>Parser: "text chunks + metadata"
        else "Text Document"
            Parser->>Parser: "parse_text_format()"
            Parser-->>Parser: "text chunks + metadata"
        end
        
        Parser-->>Library: "structured text chunks"
        Library->>Database: "insert chunks with metadata"
    end
    
    Library-->>User: "ingestion complete"
```

Sources: [NOTICE:14-18]()

## Platform Support and Dependencies

The document processing system provides native libraries for multiple platforms, ensuring optimal performance across different deployment environments.

### Platform Library Distribution

```mermaid
graph TD
    subgraph "Platform Libraries"
        Darwin["Darwin ARM64<br/>llmware/lib/darwin/arm64/"]
        Linux["Linux x86_64<br/>llmware/lib/linux/"]
        Windows["Windows x64<br/>llmware/lib/windows/"]
    end
    
    subgraph "Darwin Dependencies"
        DarwinPDF["libpdf_llmware.so"]
        DarwinOffice["liboffice_llmware.so"]
        DarwinDeps[".dylibs/<br/>libmongoc, libbson<br/>libpng, libxml2<br/>libzip, libsqlite3"]
    end
    
    subgraph "Shared Dependencies"
        MongoDB["MongoDB C Driver<br/>libmongoc/libbson"]
        LibPNG["PNG Support<br/>libpng16"]
        LibXML["XML Processing<br/>libxml2"]
        LibZip["Archive Support<br/>libzip"]
        SQLite["Database Support<br/>libsqlite3"]
    end
    
    Darwin --> DarwinPDF
    Darwin --> DarwinOffice
    Darwin --> DarwinDeps
    
    DarwinDeps --> MongoDB
    DarwinDeps --> LibPNG
    DarwinDeps --> LibXML
    DarwinDeps --> LibZip
    DarwinDeps --> SQLite
```

Sources: [llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib]()

### Dependency Licensing

The document processing system includes several open-source dependencies with specific licensing requirements:

| Component | License | Purpose |
|-----------|---------|---------|
| `libpdf_llmware` | Apache 2.0 | PDF parsing (ISO-32000) |
| `liboffice_llmware` | Apache 2.0 | Office XML parsing (ISO-29500) |
| `libgraph_llmware` | Apache 2.0 | NLP utilities |
| MongoDB C Driver | Apache 2.0 | Database connectivity |
| libpng | PNG Reference Library License | Image processing |
| libxml2 | MIT License | XML processing |
| libzip | BSD 3-Clause | Archive handling |
| SQLite | Public Domain | Database support |

Sources: [NOTICE:14-18](), [NOTICE:40-101]()

## Performance Characteristics

The native C implementation of document parsers provides significant performance advantages over pure Python implementations:

### Parser Performance Features

- **Native Speed**: C-based parsers eliminate Python interpretation overhead
- **Memory Efficient**: Direct memory management for large document processing
- **Standards Compliant**: Full implementation of ISO document standards
- **Concurrent Processing**: Thread-safe libraries support parallel document processing
- **Incremental Processing**: Stream-based parsing for large files

### Optimization Strategies

```mermaid
flowchart TD
    LargeDoc["Large Document<br/>(>100MB)"] --> StreamParse["Stream-based Parsing<br/>Process in chunks"]
    
    MultiDoc["Multiple Documents"] --> ParallelProc["Parallel Processing<br/>Thread-safe parsers"]
    
    ComplexDoc["Complex Layout<br/>(Tables, Images)"] --> StructurePreserv["Structure Preservation<br/>Coordinate tracking"]
    
    StreamParse --> OptimizedChunks["Optimized Text Chunks"]
    ParallelProc --> OptimizedChunks
    StructurePreserv --> OptimizedChunks
    
    OptimizedChunks --> FastRetrieval["Fast Retrieval<br/>Indexed chunks"]
```

Sources: [NOTICE:24]()

---

# Page: Parser Components

# Parser Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [examples/Parsing/README.md](examples/Parsing/README.md)
- [llmware/lib/linux/x86_64/llmware.libs/libbz2-4488544d.so.1.0.4](llmware/lib/linux/x86_64/llmware.libs/libbz2-4488544d.so.1.0.4)
- [llmware/lib/linux/x86_64/llmware.libs/libcrypto-d7a32359.so.1.1](llmware/lib/linux/x86_64/llmware.libs/libcrypto-d7a32359.so.1.1)
- [llmware/lib/linux/x86_64/llmware.libs/libpq-35bcdb96.so.5.16](llmware/lib/linux/x86_64/llmware.libs/libpq-35bcdb96.so.5.16)
- [llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6](llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6)
- [llmware/lib/linux/x86_64/llmware.libs/libssl-6e513d0a.so.1.1](llmware/lib/linux/x86_64/llmware.libs/libssl-6e513d0a.so.1.1)
- [llmware/lib/linux/x86_64/llmware.libs/libzip-9c23ab55.so.5.0](llmware/lib/linux/x86_64/llmware.libs/libzip-9c23ab55.so.5.0)
- [llmware/lib/linux/x86_64/llmware/libgraph_llmware.so](llmware/lib/linux/x86_64/llmware/libgraph_llmware.so)
- [llmware/lib/linux/x86_64/llmware/liboffice_llmware.so](llmware/lib/linux/x86_64/llmware/liboffice_llmware.so)
- [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so](llmware/lib/linux/x86_64/llmware/libpdf_llmware.so)

</details>



This document covers the native parsing libraries and core components that handle document extraction and text processing in llmware. These components form the foundation of the document ingestion pipeline, providing high-performance parsing capabilities for PDF, Office, and other document formats through compiled C/C++ libraries with Python interfaces.

For information about parsing usage patterns and examples, see the parsing examples in the repository. For the broader document processing workflow including chunking and indexing, see [Document Processing](#5).

## Native Parser Architecture

The llmware parsing system is built on a foundation of native C/C++ libraries that provide high-performance document processing capabilities. These libraries implement industry-standard specifications and are distributed as compiled shared libraries with Python bindings.

```mermaid
graph TB
    subgraph "Python Interface Layer"
        Parser["Parser Classes"]
        Config["Parser Configuration"]
        Results["Parsing Results"]
    end
    
    subgraph "Native Library Layer"
        LibPDF["libpdf_llmware.so"]
        LibOffice["liboffice_llmware.so"] 
        LibGraph["libgraph_llmware.so"]
    end
    
    subgraph "Document Standards"
        ISO32000["ISO-32000<br/>PDF Specification"]
        ISO29500["ISO-29500<br/>Office Open XML"]
        NLP["NLP Utilities"]
    end
    
    subgraph "Platform Distribution"
        Linux["linux/x86_64"]
        Windows["windows"]
        MacOS["macos"]
    end
    
    Parser --> LibPDF
    Parser --> LibOffice
    Parser --> LibGraph
    
    LibPDF --> ISO32000
    LibOffice --> ISO29500
    LibGraph --> NLP
    
    LibPDF --> Linux
    LibOffice --> Linux
    LibGraph --> Linux
    
    Linux --> Windows
    Linux --> MacOS
```

**Sources:** [NOTICE:12-24](), [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so](), [llmware/lib/linux/x86_64/llmware/liboffice_llmware.so](), [llmware/lib/linux/x86_64/llmware/libgraph_llmware.so]()

## Core Parser Libraries

### PDF Parser (`libpdf_llmware`)

The PDF parsing component implements the ISO-32000 specification for comprehensive PDF document processing. This native C library handles complex PDF structures including text extraction, metadata parsing, and table recognition.

```mermaid
graph LR
    subgraph "PDF Processing Pipeline"
        PDFFile["PDF Document"]
        PDFParser["libpdf_llmware"]
        TextExtract["Text Extraction"]
        TableExtract["Table Extraction"] 
        MetaExtract["Metadata Extraction"]
        Output["Structured Output"]
    end
    
    PDFFile --> PDFParser
    PDFParser --> TextExtract
    PDFParser --> TableExtract
    PDFParser --> MetaExtract
    TextExtract --> Output
    TableExtract --> Output
    MetaExtract --> Output
```

Key capabilities:
- ISO-32000 compliant PDF parsing
- Text and font extraction
- Table structure recognition
- Embedded image handling
- Metadata and document properties

**Sources:** [NOTICE:14](), [examples/Parsing/README.md:13-17]()

### Office Parser (`liboffice_llmware`)

The Office document parser handles Microsoft Office formats through ISO-29500 Office Open XML specification implementation. It processes Word documents, PowerPoint presentations, and Excel spreadsheets.

```mermaid
graph TB
    subgraph "Office Document Types"
        DOCX["Word Documents<br/>.docx"]
        PPTX["PowerPoint<br/>.pptx"] 
        XLSX["Excel<br/>.xlsx"]
    end
    
    subgraph "Parser Processing"
        OfficeParser["liboffice_llmware"]
        XMLParser["XML Structure Parser"]
        ContentExtract["Content Extraction"]
        StyleExtract["Style Information"]
    end
    
    subgraph "Output Processing"
        TextContent["Extracted Text"]
        TableData["Table Data"]
        ImageRefs["Image References"]
        Metadata["Document Metadata"]
    end
    
    DOCX --> OfficeParser
    PPTX --> OfficeParser
    XLSX --> OfficeParser
    
    OfficeParser --> XMLParser
    XMLParser --> ContentExtract
    XMLParser --> StyleExtract
    
    ContentExtract --> TextContent
    ContentExtract --> TableData
    ContentExtract --> ImageRefs
    StyleExtract --> Metadata
```

**Sources:** [NOTICE:16](), [examples/Parsing/README.md:22-26]()

### Graph Utilities (`libgraph_llmware`)

The graph library provides NLP-based utility functions and text processing capabilities that support the parsing pipeline with advanced text analysis and processing features.

**Sources:** [NOTICE:18]()

## Parser Interface Layer

The native libraries are accessed through Python interfaces that provide configuration options, error handling, and result processing. This layer abstracts the complexity of the native libraries while exposing their full capabilities.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ChunkConfig["Text Chunking Config"]
        ExtractionConfig["Extraction Parameters"]
        OCRConfig["OCR Fallback Settings"]
    end
    
    subgraph "Parser Interface"
        PDFInterface["PDF Parser Interface"]
        OfficeInterface["Office Parser Interface"]
        ParserManager["Parser Manager"]
    end
    
    subgraph "Native Libraries"
        PDFLib["libpdf_llmware.so"]
        OfficeLib["liboffice_llmware.so"]
        GraphLib["libgraph_llmware.so"]
    end
    
    subgraph "Output Handling"
        MemoryOutput["In-Memory Results"]
        JSONOutput["JSON File Output"]
        DatabaseOutput["Database Storage"]
        PromptOutput["Direct to Prompt"]
    end
    
    ChunkConfig --> ParserManager
    ExtractionConfig --> ParserManager
    OCRConfig --> ParserManager
    
    ParserManager --> PDFInterface
    ParserManager --> OfficeInterface
    
    PDFInterface --> PDFLib
    OfficeInterface --> OfficeLib
    PDFInterface --> GraphLib
    OfficeInterface --> GraphLib
    
    PDFInterface --> MemoryOutput
    OfficeInterface --> MemoryOutput
    MemoryOutput --> JSONOutput
    MemoryOutput --> DatabaseOutput
    MemoryOutput --> PromptOutput
```

**Sources:** [examples/Parsing/README.md:29-36]()

## Platform Distribution

The parser components are distributed as platform-specific compiled libraries to ensure optimal performance across different operating systems and architectures.

| Platform | Architecture | Library Path |
|----------|-------------|--------------|
| Linux | x86_64 | `llmware/lib/linux/x86_64/llmware/` |
| Windows | x86_64 | `llmware/lib/windows/x86_64/llmware/` |
| macOS | x86_64/ARM64 | `llmware/lib/macos/` |

The shared libraries are automatically loaded based on the runtime platform, providing seamless cross-platform compatibility without requiring separate installation steps.

**Sources:** [llmware/lib/linux/x86_64/llmware/]()

## Integration Points

### OCR Fallback Integration

When native parsing encounters limitations, the system provides OCR fallback capabilities for handling scanned documents and embedded images.

```mermaid
graph LR
    subgraph "Parsing Decision Flow"
        Document["Input Document"]
        NativeParse["Native Parser"]
        ParseCheck["Parse Quality Check"]
        OCRFallback["OCR Processing"]
        Results["Final Results"]
    end
    
    Document --> NativeParse
    NativeParse --> ParseCheck
    ParseCheck -->|"Good Quality"| Results
    ParseCheck -->|"Poor Quality"| OCRFallback
    OCRFallback --> Results
```

### Memory vs Database Processing

The parser components support multiple output destinations, enabling flexible integration patterns depending on application requirements.

```mermaid
graph TB
    subgraph "Processing Modes"
        InMemory["Parse in Memory"]
        ToDatabase["Parse to Database"]
        ToJSON["Parse to JSON"]
        ToPrompt["Parse to Prompt"]
    end
    
    subgraph "Use Cases"
        Development["Development/Testing"]
        Production["Production Pipeline"] 
        Analysis["Interactive Analysis"]
        RAG["RAG Applications"]
    end
    
    InMemory --> Development
    InMemory --> Analysis
    ToDatabase --> Production
    ToJSON --> Development
    ToPrompt --> RAG
```

**Sources:** [examples/Parsing/README.md:17](), [examples/Parsing/README.md:29-36]()

---

# Page: Platform Libraries

# Platform Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmware/lib/linux/x86_64/llmware.libs/libbz2-4488544d.so.1.0.4](llmware/lib/linux/x86_64/llmware.libs/libbz2-4488544d.so.1.0.4)
- [llmware/lib/linux/x86_64/llmware.libs/libcrypto-d7a32359.so.1.1](llmware/lib/linux/x86_64/llmware.libs/libcrypto-d7a32359.so.1.1)
- [llmware/lib/linux/x86_64/llmware.libs/libpq-35bcdb96.so.5.16](llmware/lib/linux/x86_64/llmware.libs/libpq-35bcdb96.so.5.16)
- [llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6](llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6)
- [llmware/lib/linux/x86_64/llmware.libs/libssl-6e513d0a.so.1.1](llmware/lib/linux/x86_64/llmware.libs/libssl-6e513d0a.so.1.1)
- [llmware/lib/linux/x86_64/llmware.libs/libzip-9c23ab55.so.5.0](llmware/lib/linux/x86_64/llmware.libs/libzip-9c23ab55.so.5.0)
- [llmware/lib/linux/x86_64/llmware/libgraph_llmware.so](llmware/lib/linux/x86_64/llmware/libgraph_llmware.so)
- [llmware/lib/linux/x86_64/llmware/liboffice_llmware.so](llmware/lib/linux/x86_64/llmware/liboffice_llmware.so)
- [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so](llmware/lib/linux/x86_64/llmware/libpdf_llmware.so)
- [llmware/lib/windows/x86_64/llmware/libgraph_llmware.dll](llmware/lib/windows/x86_64/llmware/libgraph_llmware.dll)
- [llmware/lib/windows/x86_64/llmware/liboffice_llmware.dll](llmware/lib/windows/x86_64/llmware/liboffice_llmware.dll)
- [llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll](llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll)

</details>



This document covers the native platform libraries that provide llmware's core document processing capabilities across different operating systems and architectures. These libraries are compiled binaries that handle low-level parsing, text extraction, and data processing operations.

For information about the parsing functionality and interfaces provided by these libraries, see [Parser Components](#5.1).

## Library Organization Structure

The platform libraries are organized in a hierarchical directory structure under `llmware/lib/` that separates different operating systems and processor architectures:

```mermaid
graph TD
    lib["llmware/lib/"]
    
    lib --> windows["windows/"]
    lib --> linux["linux/"]
    lib --> macos["macos/"]
    
    windows --> win_x64["x86_64/"]
    linux --> linux_x64["x86_64/"]
    macos --> macos_x64["x86_64/"]
    
    win_x64 --> win_llmware["llmware/"]
    linux_x64 --> linux_llmware["llmware/"]
    linux_x64 --> linux_libs["llmware.libs/"]
    
    win_llmware --> libpdf_dll["libpdf_llmware.dll"]
    win_llmware --> liboffice_dll["liboffice_llmware.dll"] 
    win_llmware --> libgraph_dll["libgraph_llmware.dll"]
    
    linux_llmware --> libpdf_so["libpdf_llmware.so"]
    linux_llmware --> liboffice_so["liboffice_llmware.so"]
    linux_llmware --> libgraph_so["libgraph_llmware.so"]
    
    linux_libs --> sqlite["libsqlite3-3cd414b8.so.0.8.6"]
    linux_libs --> postgres["libpq-35bcdb96.so.5.16"]
```

**Sources:** [llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll:1-5](), [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so:1-5](), [llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6:1-5]()

## Core Native Libraries

### Primary Document Processing Libraries

llmware provides three core native libraries that handle different types of document processing:

| Library | Purpose | Platforms |
|---------|---------|-----------|
| `libpdf_llmware` | PDF document parsing and text extraction | Windows (.dll), Linux (.so) |
| `liboffice_llmware` | Microsoft Office document processing (DOCX, XLSX, PPTX) | Windows (.dll), Linux (.so) |
| `libgraph_llmware` | Graph, chart, and visual element processing | Windows (.dll), Linux (.so) |

```mermaid
graph LR
    subgraph "Document Types"
        PDF["PDF Files"]
        Office["Office Documents<br/>(DOCX, XLSX, PPTX)"]
        Graphs["Charts & Graphs"]
    end
    
    subgraph "Native Libraries"
        libpdf["libpdf_llmware"]
        liboffice["liboffice_llmware"] 
        libgraph["libgraph_llmware"]
    end
    
    subgraph "Platform Binaries"
        dll_libs["Windows DLLs<br/>.dll files"]
        so_libs["Linux Shared Objects<br/>.so files"]
    end
    
    PDF --> libpdf
    Office --> liboffice
    Graphs --> libgraph
    
    libpdf --> dll_libs
    libpdf --> so_libs
    liboffice --> dll_libs
    liboffice --> so_libs
    libgraph --> dll_libs
    libgraph --> so_libs
```

**Sources:** [llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll:1-10](), [llmware/lib/windows/x86_64/llmware/liboffice_llmware.dll:1-10](), [llmware/lib/windows/x86_64/llmware/libgraph_llmware.dll:1-10]()

### Library Binary Formats

Each platform uses its native binary format for shared libraries:

- **Windows**: Dynamic Link Libraries (`.dll` files)
- **Linux**: Shared Object files (`.so` files)  
- **macOS**: Dynamic libraries (`.dylib` files, structure similar to Linux)

The libraries are compiled as Position Independent Code (PIC) to support dynamic loading and linking at runtime.

**Sources:** [llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll:1-2](), [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so:1-2]()

## External Dependencies

### Database Libraries

The Linux distribution includes external database client libraries in the `llmware.libs/` directory:

```mermaid
graph TD
    subgraph "External Dependencies"
        sqlite["libsqlite3-3cd414b8.so.0.8.6"]
        postgres["libpq-35bcdb96.so.5.16"]
    end
    
    subgraph "llmware Components"
        storage["Storage Systems"]
        embeddings["EmbeddingHandler"]
        library["Library"]
    end
    
    subgraph "Database Backends"
        sqlite_db["SQLite Database"]
        postgres_db["PostgreSQL Database"]
    end
    
    sqlite --> sqlite_db
    postgres --> postgres_db
    
    sqlite_db --> storage
    postgres_db --> storage
    
    storage --> embeddings
    storage --> library
```

- **`libsqlite3-3cd414b8.so.0.8.6`**: SQLite database engine for local document storage
- **`libpq-35bcdb96.so.5.16`**: PostgreSQL client library for enterprise database connectivity

The version-specific naming (e.g., `3cd414b8`, `35bcdb96`) indicates specific builds with particular configurations or patches.

**Sources:** [llmware/lib/linux/x86_64/llmware.libs/libsqlite3-3cd414b8.so.0.8.6:1-5](), [llmware/lib/linux/x86_64/llmware.libs/libpq-35bcdb96.so.5.16:1-5]()

## Platform-Specific Considerations

### Architecture Support

Currently, the library distribution focuses on `x86_64` architecture across all platforms:

- **Windows**: `windows/x86_64/`
- **Linux**: `linux/x86_64/`
- **macOS**: `macos/x86_64/` (structure inferred)

This indicates 64-bit Intel/AMD processor support. ARM64 support would require additional platform directories.

### Library Loading Strategy

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Loader as "Library Loader"
    participant Platform as "Platform Detection"
    participant Native as "Native Library"
    
    App->>Loader: "Load document parser"
    Loader->>Platform: "Detect OS and architecture"
    Platform-->>Loader: "linux/x86_64"
    
    Loader->>Native: "Load libpdf_llmware.so"
    Native-->>Loader: "Library handle"
    Loader-->>App: "Parser interface"
    
    App->>Native: "Parse document"
    Native-->>App: "Extracted text and metadata"
```

The library loading process involves:

1. **Platform Detection**: Determine OS (Windows/Linux/macOS) and architecture (x86_64)
2. **Path Resolution**: Construct path to appropriate library directory
3. **Dynamic Loading**: Load the native library using platform-specific mechanisms
4. **Interface Binding**: Expose library functions to Python layer

**Sources:** [llmware/lib/windows/x86_64/llmware/:1-5](), [llmware/lib/linux/x86_64/llmware/:1-5]()

### Binary Compilation Characteristics

Analysis of the binary headers reveals platform-specific compilation details:

**Windows DLLs:**
- PE (Portable Executable) format
- Compiled for x64 architecture
- Linked against Windows runtime libraries

**Linux Shared Objects:**
- ELF (Executable and Linkable Format)
- Compiled as Position Independent Code (PIC)
- Linked against glibc and other standard libraries

**Sources:** [llmware/lib/windows/x86_64/llmware/libpdf_llmware.dll:1-6](), [llmware/lib/linux/x86_64/llmware/libpdf_llmware.so:1-6]()

## Integration with Python Layer

### Library Interface Layer

The native libraries are accessed through Python's `ctypes` or similar foreign function interface:

```mermaid
graph TB
    subgraph "Python Layer"
        parser_py["Parser Python Classes"]
        ctypes["ctypes Interface"]
    end
    
    subgraph "Native Layer" 
        libpdf["libpdf_llmware"]
        liboffice["liboffice_llmware"]
        libgraph["libgraph_llmware"]
    end
    
    subgraph "System Layer"
        os_loader["OS Library Loader"]
        filesystem["File System"]
    end
    
    parser_py --> ctypes
    ctypes --> libpdf
    ctypes --> liboffice  
    ctypes --> libgraph
    
    libpdf --> os_loader
    liboffice --> os_loader
    libgraph --> os_loader
    
    os_loader --> filesystem
```

### Runtime Dependencies

The platform libraries must be:

1. **Accessible**: Located in the correct platform-specific directory
2. **Compatible**: Match the target architecture and OS version
3. **Complete**: Include all required external dependencies
4. **Secure**: Properly signed and verified on platforms that require it

**Sources:** [llmware/lib/linux/x86_64/llmware.libs/:1-5]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [fast_start/README.md](fast_start/README.md)

</details>



## Purpose and Scope

This page provides a step-by-step guide for installing llmware, understanding platform requirements, and choosing the right learning path for your use case. It covers essential setup steps and introduces the main learning resources.

For detailed installation instructions and platform-specific configurations, see [Installation](#6.1). For hands-on tutorials without complex setup requirements, see [Fast Start Examples](#6.2). For a comprehensive collection of examples and notebooks, see [Example Gallery](#6.3).

## Installation Overview

The simplest way to get started with llmware is through pip installation:

```bash
pip3 install llmware
```

For users who want additional dependencies for transformer models:

```bash
pip3 install 'llmware[full]'
```

Alternatively, clone the repository and use the automated setup scripts:

```bash
git clone git@github.com:llmware-ai/llmware.git
# For Mac/Linux:
sh ./welcome_to_llmware.sh
# For Windows:
.\welcome_to_llmware_windows.sh
```

**Sources:** [docs/index.md:62-104](), [fast_start/README.md:17-28]()

## Platform Requirements

llmware supports the following platforms and requirements:

| Component | Requirement |
|-----------|-------------|
| Operating Systems | Mac M1/M2/M3, Windows, Linux (Ubuntu 20/22 preferred) |
| RAM | 16 GB minimum |
| Python Versions | 3.9, 3.10, 3.11, 3.12 |
| Current Version | llmware >= 0.3.0 |

**Sources:** [fast_start/README.md:24-28]()

## Learning Paths

llmware provides two distinct learning paths depending on your objectives:

### Learning Path Decision Flow

```mermaid
flowchart TD
    Start["Getting Started with llmware"] --> Choice{"What is your primary goal?"}
    
    Choice -->|"Build agent workflows with function calling"| AgentPath["Agent Fast Start"]
    Choice -->|"Build RAG applications with knowledge bases"| RAGPath["RAG Fast Start"]
    Choice -->|"Explore comprehensive examples"| ExamplePath["Example Gallery"]
    
    AgentPath --> AgentComponents["Learn: LLMfx, SLIM models, function calls"]
    RAGPath --> RAGComponents["Learn: Library, embeddings, Prompt, retrieval"]
    ExamplePath --> ExampleComponents["Browse: Use cases, integrations, advanced patterns"]
    
    AgentComponents --> NextSteps["Advanced Development"]
    RAGComponents --> NextSteps
    ExampleComponents --> NextSteps
    
    NextSteps --> Architecture["Core Architecture"]
    NextSteps --> Models["Model Integration"]
    NextSteps --> Deployment["Production Deployment"]
```

**Sources:** [fast_start/README.md:8-13]()

### Agent Fast Start Path

The Agent fast start introduces you to small specialized language models and agent-based workflows. This path focuses on:

- Deploying models locally on your laptop
- Executing function calls with SLIM models
- Building multi-step agent workflows using `LLMfx`

Key classes you'll work with:
- `LLMfx` - Agent orchestration and workflow management
- `ModelCatalog` - Model discovery and loading
- SLIM models - Specialized function-calling models

### RAG Fast Start Path

The RAG fast start builds a foundation for Retrieval Augmented Generation applications. This path covers:

- Document parsing and text chunking with `Library`
- Creating embeddings and vector storage with `EmbeddingHandler`
- Integrating knowledge retrieval with `Prompt`
- Semantic search capabilities with `Query`

Key classes you'll work with:
- `Library` - Document collection management
- `EmbeddingHandler` - Vector database integration
- `Prompt` - Context integration and knowledge retrieval
- `Query` - Text and semantic search

**Sources:** [fast_start/README.md:38-65]()

## Core Component Integration

This diagram shows how the main components work together in typical getting started workflows:

### Component Interaction in Getting Started Workflows

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant ModelCatalog
    participant EmbeddingHandler
    participant Prompt
    participant LLMfx
    
    Note over User,LLMfx: RAG Workflow
    User->>Library: "create_new_library('my_collection')"
    User->>Library: "add_files('/path/to/docs/')"
    User->>EmbeddingHandler: "install_new_embedding(library, model_name)"
    User->>ModelCatalog: "load_model('llmware/bling-phi-3')"
    User->>Prompt: "add_source_query_results()"
    User->>Prompt: "prompt_with_source()"
    
    Note over User,LLMfx: Agent Workflow
    User->>ModelCatalog: "load_model('llmware/slim-sentiment-tool')"
    User->>LLMfx: "load_work(documents)"
    User->>LLMfx: "load_tool('sentiment')"
    User->>LLMfx: "sentiment()"
```

**Sources:** [docs/index.md:34-48]()

## Database Configuration for Getting Started

llmware provides flexible database options optimized for different learning scenarios:

| Use Case | Text Database | Vector Database | Setup Complexity |
|----------|---------------|-----------------|------------------|
| Fast Start | SQLite | ChromaDB | Zero installation |
| Development | SQLite | FAISS/LanceDB | Minimal setup |
| Production | MongoDB/PostgreSQL | Milvus/PGVector | Full installation |

### No-Install Database Stack

```mermaid
graph LR
    Documents["Document Files"] --> Library["Library class"]
    Library --> SQLiteDB[("SQLite DB<br/>(embedded)")]
    Library --> EmbeddingHandler["EmbeddingHandler"]
    EmbeddingHandler --> ChromaDB[("ChromaDB<br/>(no-install)")]
    
    Query["Query operations"] --> SQLiteDB
    Query --> ChromaDB
```

For immediate getting started without database installations, the default configuration uses SQLite and ChromaDB. Additional no-install vector database options require pip installation:

- `pip3 install chromadb`
- `pip3 install pymilvus` (Milvus Lite - Mac/Linux only)
- `pip3 install faiss` (FAISS)
- `pip3 install lancedb` (LanceDB)

**Sources:** [fast_start/README.md:73-91]()

## Example Structure and Organization

The examples are organized in a structured progression:

### RAG Course Structure (9 Examples)

**Section I - Main Components (Examples 1-3)**
1. `Library` - Document parsing, chunking, indexing
2. `EmbeddingHandler` - Vector creation and storage
3. `Prompt` & `ModelCatalog` - Model integration and prompting

**Section II - Knowledge Integration (Examples 4-6)**
4. RAG with text query
5. RAG with semantic query
6. RAG with complex retrieval patterns

**Section III - Function Calls & Agents (Examples 7-9)**
7. Function calling with SLIM models
8. `LLMfx` agent orchestration
9. Function calls with web services integration

**Sources:** [fast_start/README.md:38-65]()

## Model Categories for Getting Started

### Model Type Selection Guide

```mermaid
graph TD
    ModelChoice["Choose Model Type"] --> LocalCPU{"Want local CPU inference?"}
    ModelChoice --> LocalGPU{"Want local GPU acceleration?"}
    ModelChoice --> APIService{"Want cloud API models?"}
    ModelChoice --> Specialized{"Want function calling?"}
    
    LocalCPU -->|"Yes"| BLING["BLING Models<br/>CPU-optimized RAG"]
    LocalCPU -->|"Yes"| GGUF["GGUF Models<br/>Quantized inference"]
    
    LocalGPU -->|"Yes"| DRAGON["DRAGON Models<br/>GPU-accelerated analysis"]
    LocalGPU -->|"Yes"| HF["HuggingFace Models<br/>Transformer integration"]
    
    APIService -->|"Yes"| OpenAI["OpenAI/Anthropic<br/>API integration"]
    
    Specialized -->|"Yes"| SLIM["SLIM Models<br/>Function calling tools"]
```

All models are accessed through the `ModelCatalog` class, which provides a unified interface regardless of the underlying model type or deployment method.

**Sources:** [fast_start/README.md:67-71]()

## Sample Files and Validation

llmware provides extensive sample files integrated into examples for immediate validation:

- Copy-paste-run examples with extensive comments
- Integrated sample documents for testing parsing and indexing
- Validation scripts to verify installation setup
- Starting point for inserting your own documents, models, and workflows

The examples are designed to work "out of the box" first, then serve as launching points for your specific use cases.

**Sources:** [docs/index.md:44-46]()

## Next Steps

After completing the getting started materials:

1. **Deep Dive into Core Architecture** - See [Core Architecture](#2) for detailed understanding of the RAG Pipeline and Agent Framework
2. **Explore Specific Components** - See [Core Components](#3) for detailed documentation of `Library`, `ModelCatalog`, `Prompt`, etc.
3. **Model Integration** - See [Models](#4) for comprehensive guides to BLING, DRAGON, SLIM, and GGUF models
4. **Production Deployment** - See [Use Cases](#7) for deployment patterns and scaling considerations

For immediate hands-on learning:
- Start with [Fast Start Examples](#6.2) for guided tutorials
- Browse [Example Gallery](#6.3) for comprehensive use case examples
- Check the [LLMWare YouTube channel](https://www.youtube.com/@llmware) for video walkthroughs

**Sources:** [docs/index.md:44-51]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This document covers the installation process for `llmware`, including platform requirements, installation methods, dependencies, and platform-specific configurations. For development environment setup and contribution workflows, see [Development Environment](#9.1). For quick start examples that demonstrate installation verification, see [Fast Start Examples](#6.2).

## Installation Methods

`llmware` provides multiple installation approaches to accommodate different deployment scenarios and development workflows. The framework supports CPU-only and GPU-accelerated configurations across Windows, macOS, and Linux platforms.

### Primary Installation Method

**Basic Pip Install**

The standard installation method uses Python's package manager:

```bash
pip3 install llmware
```

This installs the core `llmware` package with minimal dependencies. Starting with version 0.4.0, the pip package includes only five core dependencies: `numpy`, `huggingface_hub`, `tokenizers`, `boto3`, and `colorama`.

**Full Installation with Extras**

For complete functionality including transformer models and additional integrations:

```bash
pip3 install 'llmware[full]'
```

This installs additional dependencies from the "extras" set, including commonly used libraries like `transformers`, `torch`, and `openai`.

Sources: [docs/index.md:62-77](), [wheel_archives/README.md:24-28]()

### Installation Flow Diagram

```mermaid
flowchart TD
    Start["Installation Start"] --> Method{{"Installation Method"}}
    
    Method --> PipBasic["pip3 install llmware"]
    Method --> PipFull["pip3 install 'llmware[full]'"]
    Method --> Wheel["Download Wheel Archive"]
    Method --> Clone["Git Clone Repository"]
    
    PipBasic --> CoreDeps["Core Dependencies<br/>numpy, huggingface_hub<br/>tokenizers, boto3, colorama"]
    PipFull --> FullDeps["Full Dependencies<br/>+ transformers, torch<br/>+ openai, vector DBs"]
    
    Wheel --> WheelInstall["pip3 install llmware-x.x.x.whl"]
    Clone --> RepoSetup["Repository Setup<br/>+ welcome scripts"]
    
    CoreDeps --> Platform{{"Platform Check"}}
    FullDeps --> Platform
    WheelInstall --> Platform
    RepoSetup --> Platform
    
    Platform --> Windows["Windows x86/CUDA/ARM64"]
    Platform --> Linux["Linux x86/CUDA"]
    Platform --> MacOS["macOS Metal (M1+)"]
    
    Windows --> LibCheck["Check /lib/windows"]
    Linux --> LibCheck2["Check /lib/linux"]
    MacOS --> LibCheck3["Check /lib/macos"]
    
    LibCheck --> Verify["Installation Verification"]
    LibCheck2 --> Verify
    LibCheck3 --> Verify
```

Sources: [docs/index.md:62-77](), [wheel_archives/README.md:24-44]()

### Alternative Installation Methods

**Wheel Archives**

Individual wheel files are available for specific version requirements:

```bash
# Download specific wheel from wheel_archives/
pip3 install llmware-0.4.0-py3-none-any.whl
```

Wheels are built and tested weekly on supported platforms. New wheels are published to PyPI approximately once per week, while the main repository branch remains current with all changes.

**Repository Cloning**

For development or access to latest features:

```bash
git clone git@github.com:llmware-ai/llmware.git
```

The `/llmware` folder contains the complete package and can be dropped into any project tree. Critical requirement: ensure the `/llmware/lib` folder with compiled shared libraries is included and updated for your platform.

**Welcome Scripts**

After cloning, automated setup scripts are available:

Windows:
```bash
.\welcome_to_llmware_windows.sh
```

Mac/Linux:
```bash
sh ./welcome_to_llmware.sh
```

These scripts install requirements, optional dependencies, copy getting started examples, and run verification scripts.

Sources: [docs/index.md:70-104](), [wheel_archives/README.md:6-14]()

## Platform Support and Requirements

### Supported Platforms

| Platform | Architecture | CUDA Support | Testing Level |
|----------|-------------|--------------|---------------|
| Windows | x86_64 | Yes (CUDA 12.1+) | Extensive |
| Windows | ARM64 | No | Basic |
| Linux | x86_64 | Yes (CUDA 12.1+) | Extensive |
| macOS | Apple Silicon (M1+) | No (Metal) | Extensive |

**Deprecated Platforms:**
- Linux aarch64 (deprecated as of v0.3.5)
- macOS x86 (deprecated as of v0.2.11)

### Platform-Specific Libraries

```mermaid
graph TB
    subgraph "Platform Detection"
        Install["Installation Process"] --> PlatformCheck{{"Platform Detection"}}
    end
    
    subgraph "Windows Libraries"
        PlatformCheck --> WinLib["/llmware/lib/windows"]
        WinLib --> WinCPU["CPU Libraries<br/>GGUF, Parser, Whisper"]
        WinLib --> WinCUDA["CUDA Libraries<br/>GGUF-CUDA, GPU acceleration"]
        WinLib --> WinARM["ARM64 Libraries<br/>Limited support"]
    end
    
    subgraph "Linux Libraries"
        PlatformCheck --> LinuxLib["/llmware/lib/linux"]
        LinuxLib --> LinuxCPU["CPU Libraries<br/>GGUF, Parser, Whisper"]
        LinuxLib --> LinuxCUDA["CUDA Libraries<br/>CUDA 12.1+, GLIBC 2.31+"]
        LinuxLib --> LinuxReq["Requirements<br/>Ubuntu 20/22 recommended"]
    end
    
    subgraph "macOS Libraries"
        PlatformCheck --> MacLib["/llmware/lib/macos"]
        MacLib --> MacMetal["Metal Libraries<br/>Accelerate framework"]
        MacLib --> MacCompat["Compatibility<br/>M1+ required, no_acc fallback"]
    end
    
    subgraph "Verification"
        WinCPU --> Verify["Installation Verification"]
        WinCUDA --> Verify
        LinuxCPU --> Verify
        LinuxCUDA --> Verify
        MacMetal --> Verify
    end
```

Sources: [wheel_archives/README.md:16-21](), [wheel_archives/README.md:55-62](), [docs/index.md:91]()

### CUDA Requirements (Windows/Linux)

For GPU acceleration on Windows and Linux:

**Requirements:**
- NVIDIA CUDA 12.1 or higher
- Compatible GPU drivers
- CUDA-enabled libraries in platform lib directory

**Verification Commands:**
```bash
# Check CUDA version
nvcc --version

# Check GPU status  
nvidia-smi
```

**CUDA Installation (Windows):**
```bash
# Install CUDA-enabled PyTorch (pre-0.2.11 requirement)
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

Starting with version 0.2.11, `llmware` implements custom CUDA detection independent of PyTorch.

**Fallback Behavior:**
If CUDA drivers cannot be loaded, `llmware` automatically falls back to CPU versions. Manual CPU-only mode:

```python
from llmware.configs import GGUFConfigs
GGUFConfigs().set_config("use_gpu", False)
```

Sources: [wheel_archives/README.md:66-90]()

## Dependencies and Configuration

### Core Dependencies

The minimal installation includes:

| Package | Purpose |
|---------|---------|
| `numpy` | Mathematical operations, array processing |
| `huggingface_hub` | Model downloading and management |
| `tokenizers` | Text tokenization for models |
| `boto3` | AWS services integration |
| `colorama` | Cross-platform colored terminal text |

### Optional Dependencies ("Extras")

Additional functionality requires extra packages installed separately or via `pip3 install 'llmware[full]'`:

**Model Integration:**
- `transformers` - HuggingFace transformer models
- `torch` - PyTorch deep learning framework  
- `sentence-transformers` - Embedding models

**Vector Databases:**
- `chromadb` - ChromaDB vector database
- `pymilvus` - Milvus vector database
- `lancedb` - LanceDB vector database
- `faiss-cpu` - Facebook AI Similarity Search

**API Integrations:**
- `openai` - OpenAI API models
- `anthropic` - Anthropic API models

### Dependency Management Evolution

```mermaid
timeline
    title "Dependency Strategy Evolution"
    
    section "v0.2.x"
        : All dependencies in pip install
        : Large dependency matrix
        : Potential conflicts
    
    section "v0.3.0"
        : Split dependencies
        : Core + Extras model
        : requirements.txt + requirements_extras.txt
    
    section "v0.4.0"
        : Minimal core (5 dependencies)
        : Dynamic loading approach
        : Exception-driven installation guidance
```

When optional dependencies are missing, `llmware` provides clear error messages with installation instructions:

```python
# Example error message format
"To use this function, please pip3 install [package_name]"
```

Sources: [wheel_archives/README.md:24-28](), [wheel_archives/README.md:44-51]()

## Installation Verification

### Basic Verification

Test the installation with a simple import and model loading:

```python
import llmware
from llmware.models import ModelCatalog

# Load a basic model to verify installation
model = ModelCatalog().load_model("llmware/bling-phi-3")
```

### Component Verification

Verify specific components are working:

**Parser Libraries:**
```python
from llmware.library import Library
lib = Library().create_new_library("test_lib")
# Test with sample document parsing
```

**Vector Database:**
```python
from llmware.vectordbs.chromadb import ChromaDBConfig
# Test vector database connectivity
```

**GGUF Models (with platform libraries):**
```python
from llmware.models import ModelCatalog
model = ModelCatalog().load_model("llmware/bling-stablelm-3b-tool")
response = model.inference("What is the capital of France?")
```

### Welcome Example Verification

The repository includes automated verification through welcome scripts that:

1. Install core and optional requirements
2. Copy getting started examples to root folder  
3. Run `welcome_example.py` script
4. Demonstrate key classes and methods with sample data

Sources: [docs/index.md:93-104](), [docs/index.md:44-46]()

## Troubleshooting Common Issues

### Platform Library Issues

**Missing Platform Libraries:**
Ensure `/llmware/lib/[platform]` directory exists and contains required shared libraries for your operating system.

**CUDA Detection Failures:**
- Verify CUDA installation: `nvcc --version`
- Check GPU drivers: `nvidia-smi`
- Force CPU fallback: `GGUFConfigs().set_config("use_gpu", False)`

**Custom GGUF Libraries:**
For unique system requirements:
```python
from llmware.configs import GGUFConfigs
GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/llama_cpp_backend")
```

### Dependency Conflicts

**NumPy v2.0 Compatibility:**
If using WhisperCPP or encountering numpy v2.0 issues:
```bash
pip3 install numpy==1.26.4
```

**PyTorch Version Issues:**
For PyTorch 2.3 compatibility problems:
```bash
pip3 install torch==2.1
```

### Installation Support

For installation issues:
- GitHub Issues: Report specific installation problems
- Discord Community: Real-time troubleshooting support
- Platform-specific guidance available for custom builds

Sources: [wheel_archives/README.md:86-91](), [wheel_archives/README.md:47-49]()

---

# Page: Fast Start Examples

# Fast Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [fast_start/README.md](fast_start/README.md)

</details>



## Purpose and Scope

Fast Start Examples provide quick entry points to llmware's core capabilities through minimal-setup examples that run locally without complex database installations. This documentation covers the two main fast start modules: RAG workflows and Agent workflows. These examples are designed to be "copy-paste" runnable with extensive comments and explanations.

For comprehensive example collections beyond fast start, see [Example Gallery](#6.3). For detailed installation instructions, see [Installation](#6.1).

## Fast Start Architecture Overview

llmware provides two distinct fast start learning paths, each optimized for different use cases and deployment scenarios.

**Fast Start Module Selection**
```mermaid
graph TB
    FastStart["Fast Start Examples"]
    
    subgraph "Learning Paths"
        AgentPath["fast_start/agents/"]
        RAGPath["fast_start/rag/"]
    end
    
    subgraph "Agent Focus"
        SLIM["SLIM Models"]
        FunctionCalls["Function Calling"]
        AgentWorkflow["Agent Orchestration"]
        LLMfx["LLMfx Framework"]
    end
    
    subgraph "RAG Focus"
        Library["Library Creation"]
        Parsing["Document Parsing"]
        Embedding["Vector Embeddings"]
        Retrieval["Knowledge Retrieval"]
        PromptIntegration["Prompt Integration"]
    end
    
    subgraph "Shared Infrastructure"
        SQLite["SQLite Database"]
        NoInstallVector["chromadb/faiss/lancedb"]
        LocalModels["Local CPU Models"]
    end
    
    FastStart --> AgentPath
    FastStart --> RAGPath
    
    AgentPath --> SLIM
    AgentPath --> FunctionCalls
    AgentPath --> AgentWorkflow
    AgentPath --> LLMfx
    
    RAGPath --> Library
    RAGPath --> Parsing
    RAGPath --> Embedding
    RAGPath --> Retrieval
    RAGPath --> PromptIntegration
    
    SLIM --> LocalModels
    Library --> SQLite
    Embedding --> NoInstallVector
    FunctionCalls --> LocalModels
```

Sources: [fast_start/README.md:8-12]()

## Setup Requirements

**Minimal Installation**
```bash
pip3 install llmware
```

**Full Installation (Recommended for RAG examples)**
```bash
pip3 install 'llmware[full]'
# OR for specific dependencies:
pip3 install torch transformers
```

**Platform Requirements**
- Mac M1/M2/M3, Windows, Linux (Ubuntu 20+ preferred)
- RAM: 16 GB minimum
- Python 3.9, 3.10, 3.11, 3.12
- llmware >= 0.3.0

**Optional Vector Database Dependencies**
```bash
pip3 install chromadb      # ChromaDB
pip3 install pymilvus      # Milvus Lite (Mac/Linux only)
pip3 install faiss-cpu     # FAISS
pip3 install lancedb       # LanceDB
```

Sources: [fast_start/README.md:16-28](), [fast_start/README.md:80-90]()

## RAG Fast Start Examples

The RAG fast start course consists of 9 sequential examples that build foundational knowledge for document processing and retrieval workflows.

**RAG Learning Progression**
```mermaid
graph TD
    subgraph "Section I: Core Components"
        Example1["1. Library Creation<br/>Library.create_new_library()"]
        Example2["2. Embeddings<br/>EmbeddingHandler.install_new_embedding()"]
        Example3["3. Prompts & Models<br/>ModelCatalog.load_model()"]
    end
    
    subgraph "Section II: Knowledge Integration"
        Example4["4. Text Query RAG<br/>Query.text_query()"]
        Example5["5. Semantic Query RAG<br/>Query.semantic_query()"]
        Example6["6. Complex Retrieval<br/>Prompt.add_source_query_results()"]
    end
    
    subgraph "Section III: Function Calls & Agents"
        Example7["7. Function Calls<br/>SLIM Models"]
        Example8["8. Agent Orchestration<br/>LLMfx.load_tool()"]
        Example9["9. Web Services<br/>LLMfx + Web APIs"]
    end
    
    subgraph "Data Layer"
        SQLiteDB["sqlite"]
        VectorDB["chromadb/faiss"]
        LocalFS["Local File System"]
    end
    
    Example1 --> SQLiteDB
    Example2 --> VectorDB
    Example4 --> SQLiteDB
    Example5 --> VectorDB
    
    Example1 --> Example2
    Example2 --> Example3
    Example3 --> Example4
    Example4 --> Example5
    Example5 --> Example6
    Example6 --> Example7
    Example7 --> Example8
    Example8 --> Example9
```

**Core RAG Components**

| Example | Component | Key Classes | Purpose |
|---------|-----------|-------------|---------|
| 1 | Library | `Library.create_new_library()` | Parse and index documents |
| 2 | Embeddings | `EmbeddingHandler.install_new_embedding()` | Vector storage and semantic search |
| 3 | Prompts | `ModelCatalog.load_model()`, `Prompt` | Model loading and prompt engineering |
| 4 | Text Query | `Query.text_query()` | Text-based document retrieval |
| 5 | Semantic Query | `Query.semantic_query()` | Vector-based natural language queries |
| 6 | Complex Retrieval | `Prompt.add_source_query_results()` | Advanced retrieval patterns |

Sources: [fast_start/README.md:40-54]()

## Agent Fast Start Examples

The Agent fast start module focuses on function calling and multi-step workflows using SLIM models for structured analysis tasks.

**Agent Workflow Architecture**
```mermaid
graph TB
    subgraph "Agent Examples Structure"
        AgentDir["fast_start/agents/"]
        AgentExamples["agents-01 through agents-15"]
    end
    
    subgraph "Core Agent Components"
        LLMfxAgent["LLMfx"]
        SLIMTools["SLIM Function Models"]
        WorkQueue["Work Queue Processing"]
        ReportGen["Report Generation"]
    end
    
    subgraph "SLIM Model Types"
        Sentiment["slim-sentiment-tool"]
        NER["slim-ner-tool"]
        Extract["slim-extract-tool"]
        Summary["slim-summary-tool"]
        Boolean["slim-boolean-tool"]
        SQL["slim-sql-tool"]
        Topics["slim-topics-tool"]
    end
    
    subgraph "Execution Modes"
        LocalExec["Local CPU Execution"]
        RemoteExec["Remote API Server"]
        InferenceServer["LLMWareInferenceServer"]
    end
    
    AgentDir --> AgentExamples
    AgentExamples --> LLMfxAgent
    LLMfxAgent --> SLIMTools
    LLMfxAgent --> WorkQueue
    LLMfxAgent --> ReportGen
    
    SLIMTools --> Sentiment
    SLIMTools --> NER
    SLIMTools --> Extract
    SLIMTools --> Summary
    SLIMTools --> Boolean
    SLIMTools --> SQL
    SLIMTools --> Topics
    
    LLMfxAgent --> LocalExec
    LLMfxAgent --> RemoteExec
    LLMfxAgent --> InferenceServer
```

**Agent Example Highlights**

| Example | Focus | Key Components |
|---------|-------|----------------|
| agents-01 | Basic Function Calling | `LLMfx.load_tool()`, SLIM models |
| agents-08 | Multi-model Workflows | `LLMfx.load_work()`, batch processing |
| agents-15 | Model Benchmarking | Performance evaluation framework |

Sources: [fast_start/README.md:10](), [examples/README.md:4](), [examples/README.md:8]()

## Database Configuration for Fast Start

Fast start examples use minimal-setup database configurations to eliminate installation barriers while providing production-ready patterns.

**Fast Start Database Stack**
```mermaid
graph TB
    subgraph "Text Collection Storage"
        SQLiteDefault["sqlite (default)"]
        SQLiteConfig["LLMWareConfig.set_active_db('sqlite')"]
    end
    
    subgraph "Vector Storage Options"
        ChromaDB["chromadb"]
        MilvusLite["milvus lite"]
        FAISS["faiss"]
        LanceDB["lancedb"]
    end
    
    subgraph "Configuration Methods"
        VectorConfig["LLMWareConfig.set_vector_db()"]
        EmbeddingHandler["EmbeddingHandler.install_new_embedding()"]
    end
    
    subgraph "Zero-Install Combinations"
        Combo1["SQLite + ChromaDB<br/>Cross-platform"]
        Combo2["SQLite + FAISS<br/>CPU-optimized"]
        Combo3["SQLite + LanceDB<br/>Serverless"]
    end
    
    SQLiteDefault --> SQLiteConfig
    SQLiteConfig --> Combo1
    SQLiteConfig --> Combo2
    SQLiteConfig --> Combo3
    
    ChromaDB --> VectorConfig
    MilvusLite --> VectorConfig
    FAISS --> VectorConfig
    LanceDB --> VectorConfig
    
    VectorConfig --> EmbeddingHandler
```

**Database Selection Logic**

| Use Case | Text DB | Vector DB | Rationale |
|----------|---------|-----------|-----------|
| Fast Start | `sqlite` | `chromadb` | Zero installation, cross-platform |
| CPU-Optimized | `sqlite` | `faiss` | Optimized for CPU inference |
| Mac/Linux | `sqlite` | `milvus lite` | Platform-specific optimization |
| Serverless | `sqlite` | `lancedb` | Embedded vector storage |

Sources: [fast_start/README.md:73-90]()

## Key Implementation Patterns

**Local Model Optimization**
The fast start examples prioritize local CPU-based models to ensure immediate functionality without GPU requirements or API dependencies.

```python
# Model selection pattern used across fast start examples
model_name = "llmware/bling-phi-3"      # CPU-optimized BLING model
model_name = "llmware/dragon-yi-6b"     # DRAGON model for complex analysis  
model_name = "llmware/slim-sentiment"   # SLIM model for function calling
```

**Copy-Paste Execution Design**
Each example is designed as a self-contained script with embedded documentation and error handling to ensure successful execution in diverse environments.

Sources: [fast_start/README.md:68-71](), [fast_start/README.md:34]()

---

# Page: Example Gallery

# Example Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/README.md](examples/README.md)

</details>



The Example Gallery provides a comprehensive collection of practical examples, Jupyter notebooks, and use case demonstrations that showcase `llmware`'s capabilities across RAG pipelines, agent workflows, model integration, and document processing. These examples serve as both learning resources and production-ready templates for building LLM applications.

For installation instructions and initial setup, see [Installation](#6.1). For quick-start tutorials without complex setup, see [Fast Start Examples](#6.2).

## Example Organization

The examples are structured into thematic categories that demonstrate different aspects of the `llmware` framework, from basic model usage to complex multi-step agent workflows.

```mermaid
graph TD
    ExampleGallery["Example Gallery"] --> Categories{Categories}
    
    Categories --> RAGExamples["RAG Examples<br/>contract_analysis_on_laptop_with_bling_models.py<br/>msa_processing.py"]
    Categories --> AgentExamples["Agent Examples<br/>agent_multistep_analysis_nb.ipynb<br/>agent_with_custom_tables_example.ipynb"]
    Categories --> ModelExamples["Model Examples<br/>using-qwen2-models.py<br/>adjusting_sampling_settings.py"]
    Categories --> ParsingExamples["Parsing Examples<br/>parse_csv_custom.py<br/>parse_jsonl_custom.py"]
    Categories --> EmbeddingExamples["Embedding Examples<br/>docs2vecs_with_milvus-un_resolutions.py<br/>using_multiple_embeddings.py"]
    Categories --> RetrievalExamples["Retrieval Examples<br/>dual_pass_with_custom_filter.py"]
    Categories --> PromptExamples["Prompt Examples<br/>prompt_with_sources.py<br/>fact_checking.py"]
    Categories --> UseCaseExamples["Use Case Examples<br/>biz_bot.py<br/>using-llm-for-table-reading.py"]
    Categories --> NotebookExamples["Notebook Examples<br/>sentiment_analysis.ipynb<br/>ner_retrieval.ipynb<br/>whispercpp_nb.ipynb"]
```

Sources: [examples/README.md:1-28]()

## Core Example Categories

### RAG Pipeline Examples

RAG examples demonstrate end-to-end retrieval augmented generation workflows using `Library`, `Query`, and various model integrations.

| Example | Components Used | Description |
|---------|----------------|-------------|
| `contract_analysis_on_laptop_with_bling_models.py` | `Library`, `Query`, `BLING` models | Document analysis and text extraction using 1B parameter models |
| `msa_processing.py` | `Library`, `DRAGON` models | Master Service Agreement analysis using 6B parameter models |
| `dual_pass_with_custom_filter.py` | `Query`, semantic + text search | Hybrid retrieval combining semantic and text search |
| `docs2vecs_with_milvus-un_resolutions.py` | `Library`, `EmbeddingHandler`, `Milvus` | End-to-end parsing, embedding, and querying with vector database |

### Agent Workflow Examples

Agent examples showcase the `LLMfx` framework for multi-model, multi-step analysis workflows using SLIM function calling models.

```mermaid
graph LR
    UserQuery["Natural Language Query"] --> LLMfxAgent["LLMfx()"]
    LLMfxAgent --> LoadTools["load_tool_list()"]
    LoadTools --> SLIMModels{SLIM Models}
    
    SLIMModels --> sentiment["slim-sentiment-tool"]
    SLIMModels --> ner["slim-ner-tool"] 
    SLIMModels --> extract["slim-extract-tool"]
    SLIMModels --> sql["slim-sql-tool"]
    SLIMModels --> summary["slim-summary-tool"]
    SLIMModels --> boolean["slim-boolean-tool"]
    
    sentiment --> WorkQueue["work_queue processing"]
    ner --> WorkQueue
    extract --> WorkQueue
    sql --> WorkQueue
    summary --> WorkQueue
    boolean --> WorkQueue
    
    WorkQueue --> Report["show_report()"]
    WorkQueue --> Research["research_list"]
```

Sources: [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:72-164](), [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb:118-208]()

### Model Integration Examples

Model examples demonstrate integration patterns across different model types and execution environments.

| Model Type | Example | Key Classes | Integration Pattern |
|------------|---------|-------------|-------------------|
| BLING | `contract_analysis_on_laptop_with_bling_models.py` | `ModelCatalog.load_model()` | CPU-optimized RAG |
| DRAGON | `msa_processing.py` | `ModelCatalog.load_model()` | Larger parameter analysis |
| SLIM | `sentiment_analysis.ipynb` | `LLMfx.load_tool()` | Function calling |
| GGUF | `adjusting_sampling_settings.py` | `GGUFGenerativeModel` | Local inference control |
| WhisperCPP | `whispercpp_nb.ipynb` | `ModelCatalog.load_model()` | Voice-to-text processing |
| API Models | `using-open-chat-models.py` | `APIModel` | External API integration |

## Notebook Examples Deep Dive

### Multi-Step Agent Analysis

The `agent_multistep_analysis_nb.ipynb` demonstrates a complex research workflow that bridges natural language queries to structured code execution:

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Query
    participant LLMfx
    participant SLIMTools["SLIM Tools"]
    participant Database["sqlite/mongodb"]
    
    User->>Library: "create_new_library('microsoft_history_0210_1')"
    Library->>Database: "add_files(microsoft_folder)"
    User->>Query: "text_query('ibm')"
    Query-->>User: "search_results[]"
    
    User->>LLMfx: "load_tool_list(['sentiment', 'emotions', 'topic'])"
    User->>LLMfx: "load_work(search_results)"
    
    loop Processing Work Items
        LLMfx->>SLIMTools: "sentiment()"
        SLIMTools-->>LLMfx: "sentiment classification"
        LLMfx->>LLMfx: "increment_work_iteration()"
    end
    
    LLMfx->>LLMfx: "follow_up_list(key='sentiment', value='negative')"
    LLMfx->>SLIMTools: "exec_multitool_function_call(['tags', 'emotions'])"
    LLMfx-->>User: "show_report(follow_up_list)"
```

Sources: [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:91-163]()

### Natural Language to SQL Translation

The `agent_with_custom_tables_example.ipynb` shows how natural language queries are converted to SQL execution:

```mermaid
graph TD
    NLQuery["Which customers have vip status?"] --> LLMfx["LLMfx()"]
    LLMfx --> LoadSQLTool["load_tool('sql')"]
    LoadSQLTool --> CustomTable["CustomTable(db='sqlite', table='customer_table')"]
    
    CustomTable --> TableSchema["CREATE TABLE customer_table<br/>(customer_name text, account_number integer,<br/>customer_level text, vip_customer text,<br/>annual_spend integer, user_name text)"]
    
    LLMfx --> QueryCustomTable["query_custom_table(query, db, table)"]
    QueryCustomTable --> SLIMSQLModel["slim-sql-tool"]
    SLIMSQLModel --> GeneratedSQL["SELECT customer_name FROM customer_table<br/>WHERE vip_customer = 'yes'"]
    
    GeneratedSQL --> DatabaseExecution["sqlite.execute(sql_query)"]
    DatabaseExecution --> Results["[('Martha Williams',), ('John Jones',),<br/>('Arvind Arora', ), ...]"]
    Results --> ResearchList["agent.research_list"]
```

Sources: [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb:214-226]()

## Document Processing and Retrieval Examples

### Named Entity Recognition with External Lookup

The `ner_retrieval.ipynb` example demonstrates a pattern for extracting entities and enriching them with external sources:

```mermaid
graph LR
    InputText["'The new Miko Marks album...'"] --> LLMfxNER["LLMfx.load_tool('ner')"]
    LLMfxNER --> NERResponse["{'people': ['Miko Marks'], 'place': [], 'company': [], 'misc': []}"]
    
    NERResponse --> ExtractEntities["Extract entity values"]
    ExtractEntities --> WikiParser["WikiParser()"]
    WikiParser --> WikiAPI["add_wiki_topic('Miko Marks')"]
    WikiAPI --> WikiResponse["{'articles': [{'title': 'Miko Marks', 'summary': '...'}]}"]
    WikiResponse --> EnrichedData["Enriched entity information"]
```

Sources: [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb:350-399]()

### Fallback Information Retrieval

The `not_found_extract_with_lookup.ipynb` demonstrates a sophisticated pattern for handling missing information:

```mermaid
flowchart TD
    ExtractQuery["Extract 'company founding date'"] --> SLIMExtract["slim-extract-tool.function_call()"]
    SLIMExtract --> CheckResponse{"response['company_founding_date'] empty?"}
    
    CheckResponse -->|No| ReturnResult["Return founding date"]
    CheckResponse -->|Yes| ExtractCompany["Extract 'company name'"]
    
    ExtractCompany --> WikiLookup["WikiParser.add_wiki_topic(company_name)"]
    WikiLookup --> SecondaryExtract["slim-extract-tool on Wiki content"]
    SecondaryExtract --> FinalResult["Return founding date from secondary source"]
```

Sources: [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-212]()

## Voice and Audio Processing

### WhisperCPP Integration

The `whispercpp_nb.ipynb` demonstrates voice-to-text processing with configurable parameters:

| Configuration | Purpose | Code Reference |
|---------------|---------|----------------|
| `whisper_cpp_verbose` | Control output verbosity | `GGUFConfigs().set_config()` |
| `whisper_language` | Set output language | `"en"`, `"es"`, `"fr"`, `"de"` |
| `whisper_remove_segment_markers` | Clean output formatting | `True`/`False` |
| `whisper_cpp_realtime_display` | Show progress during processing | `True`/`False` |

Sources: [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:169-176]()

## Production Patterns and Best Practices

### Multi-Query Text Extraction

The `slim_extract_multiquery_nb.ipynb` shows efficient batch processing patterns:

```python
# Pattern: Multiple queries on same text
queries_list = ["consultant specialty", "Consultant name", "Consultant location", "Consultant Advice"]
model = ModelCatalog().load_model("slim-extract-tool", sample=False, temperature=0.0)

output_dict = {}
for query in queries_list:
    response = model.function_call(sample, function="extract", params=[query])
    output_dict.update(response["llm_response"])
```

Sources: [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb:146-163]()

### Table Processing and Configuration

Examples demonstrate various parsing configurations for structured data:

| Parser Type | Configuration File | Key Options |
|-------------|-------------------|-------------|
| CSV | `parse_csv_custom.py` | Delimiter, encoding, header handling |
| JSON/JSONL | `parse_jsonl_custom.py` | Nested object handling, array processing |
| PDF Tables | `using-llm-for-table-reading.py` | Table extraction from embedded content |

Sources: [examples/README.md:13-14]()

## Example Execution Environments

The examples support multiple execution environments with different setup requirements:

| Environment | Requirements | Examples |
|-------------|-------------|----------|
| Local CPU | Basic `llmware` installation | BLING models, SLIM tools |
| Local GPU | CUDA-enabled setup | DRAGON models, large embeddings |
| Cloud Notebooks | Google Colab, T4 GPU | All notebook examples |
| API Integration | External API keys | OpenAI, Anthropic models |
| Production Deployment | Database setup, vector stores | Milvus, PostgreSQL examples |

The notebook examples include specific setup instructions for Google Colab environments with T4 GPU recommendations for optimal performance.

Sources: [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb:11-24](), [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:38-47]()

---

# Page: Use Cases

# Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/README.md](examples/README.md)

</details>



This page demonstrates practical applications and deployment patterns for llmware across different scenarios. It shows how the core components work together to solve real-world problems, from document analysis to multi-step agent workflows.

For detailed implementation guides on specific components, see [Core Components](#3). For model-specific applications, see [Models](#4). For production deployment considerations, see [Deployment Patterns](#7.3).

## Document Analysis and RAG Applications

llmware provides comprehensive support for Retrieval Augmented Generation (RAG) workflows, enabling document analysis, question-answering, and knowledge extraction from various document types.

### Contract and Legal Document Analysis

The platform excels at analyzing complex legal documents through its parsing and retrieval capabilities. The `Library` class manages document collections while specialized models extract structured information.

```mermaid
graph TD
    subgraph "Document Ingestion"
        PDF["PDF/DOCX Files"] --> Parser["Parser.parse_one()"]
        Parser --> Library["Library.add_files()"]
        Library --> TextDB["text_collection DB"]
    end
    
    subgraph "Knowledge Extraction"
        Library --> EmbeddingHandler["EmbeddingHandler.install_new_embedding()"]
        EmbeddingHandler --> VectorDB["vector_db"]
        TextDB --> Query["Query.text_query()"]
        VectorDB --> Query
    end
    
    subgraph "Analysis Models"
        Query --> Prompt["Prompt.add_source_query_results()"]
        Prompt --> BLINGModel["ModelCatalog.load_model('bling-phi-3')"]
        Prompt --> DRAGONModel["ModelCatalog.load_model('dragon-yi-6b')"]
    end
    
    subgraph "Output"
        BLINGModel --> ContractAnalysis["Contract Analysis Results"]
        DRAGONModel --> MSAProcessing["MSA Processing Results"]
    end
```

**Contract Analysis Workflow**
- Load documents via `Library.add_files()` with automatic parsing
- Create embeddings using `EmbeddingHandler.install_new_embedding()`
- Query relevant sections with `Query.text_query()` or `Query.semantic_query()`
- Apply BLING models for CPU-based analysis of contract terms
- Extract structured data like dates, parties, obligations

**Master Service Agreement (MSA) Processing**
- Use DRAGON models for complex legal document analysis
- Process multi-page agreements with contextual understanding
- Extract key terms, renewal dates, and compliance requirements

Sources: [examples/README.md:11-19](), [examples/RAG/contract_analysis_on_laptop_with_bling_models.py](), [examples/RAG/msa_processing.py]()

### Financial Document Analysis

Financial documents require specialized extraction and analysis capabilities, often combining multiple data sources and validation steps.

```mermaid
graph LR
    subgraph "Financial Sources"
        EarningsCall["Earnings Transcripts"]
        NewsArticle["Financial News"]
        SEC["SEC Filings"]
    end
    
    subgraph "Processing Pipeline"
        EarningsCall --> SLIMSentiment["slim-sentiment-tool"]
        NewsArticle --> SLIMExtract["slim-extract-tool"]
        SEC --> SLIMNER["slim-ner-tool"]
    end
    
    subgraph "Validation and Enrichment"
        SLIMExtract --> WikiParser["WikiParser.add_wiki_topic()"]
        SLIMNER --> CompanyLookup["External Company Data"]
        SLIMSentiment --> TrendAnalysis["Sentiment Trends"]
    end
```

**Earnings Analysis Pattern**
- Process earnings transcripts with `LLMfx.load_work()` for batch analysis
- Apply `slim-sentiment-tool` to assess market sentiment
- Extract financial metrics with `slim-extract-tool`
- Validate company information through `WikiParser` lookups

Sources: [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb:120-135](), [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-211]()

## Multi-Step Agent Workflows

The `LLMfx` agent framework orchestrates complex multi-step analysis workflows using SLIM models for structured function calling.

### Research and Analysis Agents

Agent workflows combine multiple analytical tools to conduct comprehensive research and generate detailed reports.

```mermaid
graph TD
    subgraph "Agent Initialization"
        LLMfxAgent["LLMfx()"] --> LoadTools["agent.load_tool_list(['sentiment', 'emotions', 'topic', 'tags', 'ner'])"]
        LoadTools --> LoadWork["agent.load_work(search_results)"]
    end
    
    subgraph "Processing Loop"
        LoadWork --> Sentiment["agent.sentiment()"]
        Sentiment --> IncrementWork["agent.increment_work_iteration()"]
        IncrementWork --> MoreWork{More Work?}
        MoreWork -->|Yes| Sentiment
        MoreWork -->|No| FollowUp["agent.follow_up_list(key='sentiment', value='negative')"]
    end
    
    subgraph "Deep Analysis"
        FollowUp --> MultiTool["agent.exec_multitool_function_call(['tags', 'emotions', 'topics', 'ner'])"]
        MultiTool --> Answer["agent.answer('What is a brief summary?', key='summary')"]
        Answer --> Report["agent.show_report()"]
    end
```

**Multi-Step Analysis Pattern**
1. Initialize `LLMfx` agent with required tools
2. Load research materials via `agent.load_work()`
3. Execute primary analysis (e.g., sentiment classification)
4. Filter results using `agent.follow_up_list()` with specific criteria
5. Perform deep analysis on filtered items
6. Generate comprehensive reports with `agent.show_report()`

**Research Workflow Example**
- Query document library for relevant passages
- Apply sentiment analysis to identify negative assessments
- Run detailed analysis (emotions, topics, entities) on negative items
- Generate summaries and compile final report

Sources: [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:91-163]()

### Natural Language Database Queries

Agents can translate natural language queries into SQL statements and execute them against structured data.

```mermaid
graph LR
    subgraph "Data Preparation"
        CSV["CSV Files"] --> CustomTable["CustomTable(db='sqlite', table_name='customer_table')"]
        JSON["JSON/JSONL Files"] --> CustomTable
        CustomTable --> ValidateCSV["custom_table.validate_csv()"]
        ValidateCSV --> LoadData["custom_table.load_csv()"]
        LoadData --> InsertRows["custom_table.insert_rows()"]
    end
    
    subgraph "Query Processing"
        NLQuery["Natural Language Query"] --> SQLAgent["LLMfx.load_tool('sql')"]
        SQLAgent --> QueryCustomTable["agent.query_custom_table(query, db=db, table=table_name)"]
        QueryCustomTable --> SQLGeneration["slim-sql-tool generates SQL"]
        SQLGeneration --> DatabaseExecution["Execute SQL on database"]
        DatabaseExecution --> Results["Structured Results"]
    end
```

**SQL Generation Workflow**
- Create `CustomTable` instance with database configuration
- Load and validate data from CSV/JSON sources
- Initialize agent with `slim-sql-tool`
- Process natural language queries via `agent.query_custom_table()`
- Generate and execute SQL statements automatically
- Return structured query results

**Query Examples**
- "Which customers have VIP status?" → `SELECT customer_name FROM customer_table WHERE vip_customer = 'yes'`
- "What is the highest annual spend?" → `SELECT MAX(annual_spend) FROM customer_table`

Sources: [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb:179-225]()

## Voice and Multimedia Processing

llmware integrates voice-to-text capabilities through WhisperCPP models, enabling multimedia content analysis.

### Voice-to-Text Analysis

The platform supports real-time and batch transcription of audio files with configurable language and output settings.

```mermaid
graph TD
    subgraph "Audio Input"
        WAVFiles["WAV Audio Files"]
        StreamingAudio["Streaming Audio"]
    end
    
    subgraph "WhisperCPP Configuration"
        GGUFConfigs["GGUFConfigs.set_config()"] --> WhisperVerbose["whisper_cpp_verbose: OFF/ON"]
        GGUFConfigs --> WhisperLanguage["whisper_language: 'en'/'es'/'fr'"]
        GGUFConfigs --> RealtimeDisplay["whisper_cpp_realtime_display: True"]
        GGUFConfigs --> RemoveSegments["whisper_remove_segment_markers: True"]
    end
    
    subgraph "Processing"
        WAVFiles --> ModelCatalog["ModelCatalog.load_model('whisper-cpp-base-english')"]
        StreamingAudio --> ModelCatalog
        WhisperVerbose --> ModelCatalog
        WhisperLanguage --> ModelCatalog
        ModelCatalog --> Inference["model.inference(audio_file_path)"]
        Inference --> Transcription["Text Transcription"]
    end
```

**Voice Processing Workflow**
- Configure WhisperCPP parameters via `GGUFConfigs.set_config()`
- Load audio model with `ModelCatalog.load_model("whisper-cpp-base-english")`
- Process audio files through `model.inference(file_path)`
- Extract transcription with usage metrics (duration, segments, language)

**Sample Audio Categories**
- Famous movie quotes and speeches
- Historical speeches and presentations  
- Earnings calls and business communications
- Educational content and demonstrations

Sources: [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:187-221]()

## Named Entity Recognition and Enrichment

Agents can extract entities from text and enrich them with external knowledge sources.

### Entity Extraction with External Lookup

This pattern demonstrates extracting named entities and automatically enriching them with additional context.

```mermaid
graph LR
    subgraph "Entity Extraction"
        InputText["Input Text"] --> LLMfxNER["LLMfx.load_tool('ner')"]
        LLMfxNER --> NERProcessing["agent.ner()"]
        NERProcessing --> EntityDict["{'people': ['Miko Marks'], 'place': [], 'company': [], 'misc': []}"]
    end
    
    subgraph "External Enrichment"
        EntityDict --> ExtractEntities["Extract non-empty entity lists"]
        ExtractEntities --> WikiLookup["WikiParser.add_wiki_topic(entity, target_results=1)"]
        WikiLookup --> WikiInfo["Wikipedia article summary"]
        WikiInfo --> EnrichedContext["Enriched entity context"]
    end
```

**NER Enrichment Workflow**
- Extract entities using `slim-ner-tool` through `agent.ner()`
- Filter non-empty entity categories (people, places, companies, misc)
- Lookup entities in Wikipedia via `WikiParser.add_wiki_topic()`
- Combine original text with enriched entity information
- Generate comprehensive context for downstream analysis

Sources: [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb:350-399]()

## Information Extraction with Fallback

Complex extraction scenarios require fallback mechanisms when information isn't directly available.

### Multi-Source Extraction Pattern

```mermaid
graph TD
    subgraph "Primary Extraction"
        PrimaryText["Primary Document"] --> SLIMExtract["slim-extract-tool"]
        SLIMExtract --> TargetKey["Extract target information"]
        TargetKey --> Found{Information Found?}
    end
    
    subgraph "Fallback Process"
        Found -->|No| ExtractCompany["Extract company name"]
        ExtractCompany --> WikiLookup["WikiParser.add_wiki_topic(company_name)"]
        WikiLookup --> SecondaryText["Wikipedia article text"]
        SecondaryText --> SecondaryExtract["slim-extract-tool on secondary source"]
        SecondaryExtract --> FinalResult["Found information"]
    end
    
    Found -->|Yes| DirectResult["Direct result"]
```

**Fallback Extraction Workflow**
- Attempt direct extraction from primary source
- If target information not found, extract related entities (company names)
- Use entities to query external knowledge sources
- Re-run extraction on enriched content
- Return combined results with source attribution

This pattern ensures robust information extraction even when primary sources are incomplete.

Sources: [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-211]()

## Multi-Query Extraction

Structured data extraction often requires multiple specific queries against the same content.

### Batch Query Processing

```mermaid
graph LR
    subgraph "Query Setup"
        TextSamples["Text to Analyze"] --> QueryList["queries_list = ['consultant specialty', 'Consultant name', 'Consultant location', 'Consultant Advice']"]
        ModelLoad["ModelCatalog.load_model('slim-extract-tool')"] --> BatchProcessor["Batch Processing Loop"]
    end
    
    subgraph "Processing Loop"
        QueryList --> BatchProcessor
        TextSamples --> BatchProcessor
        BatchProcessor --> FunctionCall["model.function_call(sample, function='extract', params=[query])"]
        FunctionCall --> UpdateDict["output_dict.update(response['llm_response'])"]
        UpdateDict --> NextQuery{More Queries?}
        NextQuery -->|Yes| FunctionCall
        NextQuery -->|No| FinalOutput["Consolidated Output Dictionary"]
    end
```

**Multi-Query Pattern**
- Define list of specific extraction targets
- Load `slim-extract-tool` with consistent parameters
- Iterate through text samples and query combinations
- Accumulate results in consolidated dictionary
- Generate structured output for downstream processing

This approach enables comprehensive data extraction with minimal code while maintaining consistency across multiple query types.

Sources: [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb:147-163]()

---

# Page: RAG Applications

# RAG Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [fast_start/README.md](fast_start/README.md)

</details>



## Purpose and Scope

This document covers real-world Retrieval Augmented Generation (RAG) implementations using llmware, demonstrating how to build document analysis and question-answering applications. It focuses on practical patterns for combining document retrieval with language models to create knowledge-driven applications.

For information about the underlying RAG pipeline architecture, see [RAG Pipeline](#2.1). For details about individual components like Library and Prompt classes, see [Core Components](#3). For agent-based workflows that extend beyond traditional RAG, see [Agent Applications](#7.2).

## Core RAG Application Patterns

RAG applications in llmware follow established patterns that combine document ingestion, vector search, and prompt-based generation. The framework supports multiple deployment scenarios from laptop-based development to production-scale systems.

### Document Analysis Workflow

```mermaid
graph TD
    Documents["Document Collection<br/>PDF, DOCX, TXT files"] --> Library["Library.create_new_library()"]
    Library --> Parser["Parser.parse_one()"]
    Parser --> Chunks["Text chunks + metadata<br/>stored in collection_db"]
    
    Chunks --> EmbeddingHandler["EmbeddingHandler.install_new_embedding()"]
    EmbeddingHandler --> VectorDB["Vector embeddings<br/>in vector_db"]
    
    Query["User query"] --> TextSearch["Query.text_query()"]
    Query --> SemanticSearch["Query.semantic_query()"]
    
    Chunks --> TextSearch
    VectorDB --> SemanticSearch
    
    TextSearch --> Results["Retrieved documents"]
    SemanticSearch --> Results
    
    Results --> Prompt["Prompt.add_source_query_results()"]
    ModelCatalog["ModelCatalog.load_model()"] --> PromptEngine["Prompt.prompt_with_source()"]
    Prompt --> PromptEngine
    
    PromptEngine --> Response["Generated response<br/>with source citations"]
```

Sources: [examples/README.md:11-23](), [fast_start/README.md:40-54]()

### Question-Answering Systems

The most common RAG application pattern involves building question-answering systems over document collections. These systems retrieve relevant context and generate informed responses.

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Query
    participant Prompt
    participant Model
    
    Note over User,Model: Setup Phase
    User->>Library: create_new_library("contracts")
    User->>Library: add_files("/path/to/documents/")
    User->>Library: install_new_embedding("mini-lm-sbert")
    
    Note over User,Model: Query Phase
    User->>Query: semantic_query("What are the key terms?")
    Query-->>User: relevant_documents[]
    
    Note over User,Model: Generation Phase
    User->>Prompt: add_source_query_results(relevant_documents)
    User->>Prompt: prompt_with_source("Summarize key terms")
    Prompt->>Model: inference_with_context()
    Model-->>Prompt: generated_response + sources
    Prompt-->>User: response_with_citations
```

Sources: [examples/README.md:18-19](), [fast_start/README.md:49-53]()

## Business-Focused Applications

### Contract Analysis Systems

llmware provides specialized patterns for contract and legal document analysis, leveraging BLING and DRAGON models for precise extraction and analysis.

| Application Type | Model Family | Key Classes | Use Case |
|-----------------|--------------|-------------|----------|
| Contract Analysis | BLING | `Library`, `Prompt`, `ModelCatalog` | Extract terms, clauses, obligations |
| MSA Processing | DRAGON | `LLMfx`, `Query` | Analyze master service agreements |
| Fact Checking | SLIM | `Prompt.evidence_check()` | Verify claims against documents |
| Table Extraction | BLING | `Parser`, `Prompt` | Extract values from embedded tables |

```mermaid
graph TD
    ContractFiles["Contract PDFs"] --> LibrarySetup["library = Library().create_new_library('contracts')"]
    LibrarySetup --> AddFiles["library.add_files(contract_folder)"]
    
    AddFiles --> EmbedInstall["library.install_new_embedding('mini-lm-sbert')"]
    EmbedInstall --> QuerySetup["query = Query(library)"]
    
    UserQuestion["'What are the payment terms?'"] --> SemanticQuery["query.semantic_query()"]
    SemanticQuery --> RetrievedDocs["relevant_contract_sections[]"]
    
    RetrievedDocs --> PromptSetup["prompter = Prompt().load_model('bling-phi-3')"]
    PromptSetup --> AddSources["prompter.add_source_query_results()"]
    AddSources --> Generate["prompter.prompt_with_source()"]
    
    Generate --> Response["Structured response with<br/>payment terms + source citations"]
```

Sources: [examples/README.md:18-19](), [examples/README.md:23]()

### Business Intelligence Chatbots

The BizBot pattern demonstrates RAG combined with SQL capabilities for comprehensive business analysis.

```mermaid
graph LR
    subgraph "Data Sources"
        Documents["Business Documents<br/>PDFs, Reports"]
        Database["SQL Database<br/>Business metrics"]
    end
    
    subgraph "RAG Components"
        LibraryRAG["Library<br/>document_collection"]
        QueryRAG["Query<br/>semantic_search"]
    end
    
    subgraph "SQL Components"
        CustomTable["CustomTable<br/>sql_integration"]
        SQLModel["SLIM SQL Model<br/>query_generation"]
    end
    
    subgraph "Chat Interface"
        ChatBot["BizBot Interface<br/>unified_responses"]
    end
    
    Documents --> LibraryRAG
    Database --> CustomTable
    
    LibraryRAG --> QueryRAG
    CustomTable --> SQLModel
    
    QueryRAG --> ChatBot
    SQLModel --> ChatBot
```

Sources: [examples/README.md:9]()

## Hybrid Retrieval Patterns

Advanced RAG applications combine multiple retrieval strategies to improve relevance and coverage.

### Dual-Pass Retrieval

The dual-pass pattern combines semantic and text-based search for comprehensive document retrieval.

```mermaid
graph TD
    UserQuery["User Query"] --> TextPass["Text Search Pass<br/>Query.text_query()"]
    UserQuery --> SemanticPass["Semantic Search Pass<br/>Query.semantic_query()"]
    
    TextPass --> TextResults["text_search_results[]<br/>keyword matches"]
    SemanticPass --> SemanticResults["semantic_search_results[]<br/>vector similarity"]
    
    TextResults --> Merger["Result Merger<br/>custom_filter logic"]
    SemanticResults --> Merger
    
    Merger --> RankedResults["Ranked combined results<br/>relevance + diversity"]
    RankedResults --> PromptGeneration["Prompt.add_source_query_results()"]
```

Sources: [examples/README.md:16]()

### Multiple Embedding Models

Production RAG systems often benefit from comparing multiple embedding approaches for optimal retrieval performance.

| Embedding Model | Vector DB | Use Case | Performance Profile |
|----------------|-----------|----------|-------------------|
| `mini-lm-sbert` | ChromaDB | General purpose | Fast, lightweight |
| `industry-bert-contracts` | PGVector | Legal documents | Domain-specific accuracy |
| `multilingual-e5` | Milvus | Multi-language | Cross-language retrieval |
| `bge-large-en` | Qdrant | High accuracy | Slower, more precise |

Sources: [examples/README.md:17]()

## Model Integration Patterns

### BLING Model Applications

BLING models are optimized for CPU-based RAG applications with efficient inference and strong document comprehension.

```mermaid
graph TD
    ModelCatalog["ModelCatalog.load_model()"] --> BLINGModels{BLING Model Selection}
    
    BLINGModels --> BLINGPhi3["'llmware/bling-phi-3'<br/>General RAG"]
    BLINGModels --> BLINGStable["'llmware/bling-stablelm-3b'<br/>Stable performance"]
    BLINGModels --> BLINGRedPajama["'llmware/bling-red-pajamas-3b'<br/>Extended context"]
    
    BLINGPhi3 --> PromptEngine["Prompt.prompt_with_source()"]
    BLINGStable --> PromptEngine
    BLINGRedPajama --> PromptEngine
    
    PromptEngine --> CPUInference["Local CPU inference<br/>No GPU required"]
    CPUInference --> StructuredOutput["Structured responses<br/>with source attribution"]
```

Sources: [examples/README.md:18](), [fast_start/README.md:68-71]()

### DRAGON Model Applications

DRAGON models provide enhanced capabilities for complex document analysis with larger parameter counts.

```mermaid
graph TD
    ComplexDocs["Complex Documents<br/>MSAs, Legal contracts"] --> DRAGONWorkflow["DRAGON Analysis Workflow"]
    
    DRAGONWorkflow --> ModelLoad["ModelCatalog.load_model('dragon-yi-6b')"]
    ModelLoad --> LibrarySetup["Library.create_new_library()"]
    LibrarySetup --> DocumentParsing["Advanced parsing + chunking"]
    
    DocumentParsing --> AdvancedQuery["Query.semantic_query()<br/>with complex filters"]
    AdvancedQuery --> DRAGONPrompt["Prompt.prompt_with_source()<br/>detailed analysis"]
    
    DRAGONPrompt --> DetailedAnalysis["Detailed document analysis<br/>Complex reasoning<br/>Multi-step extraction"]
```

Sources: [examples/README.md:19]()

## Production Deployment Patterns

### Scalable Storage Configuration

Production RAG applications require robust storage backends for both text collections and vector embeddings.

```mermaid
graph TD
    subgraph "Development Setup"
        DevConfig["LLMWareConfig<br/>set_active_db('sqlite')"]
        DevVector["set_vector_db('chromadb')"]
    end
    
    subgraph "Production Setup"
        ProdConfig["LLMWareConfig<br/>set_active_db('mongo')"]
        ProdVector["set_vector_db('milvus')"]
        
        MongoCluster["MongoDB Cluster<br/>document_collections"]
        MilvusCluster["Milvus Cluster<br/>vector_embeddings"]
    end
    
    DevConfig --> ProdConfig
    DevVector --> ProdVector
    
    ProdConfig --> MongoCluster
    ProdVector --> MilvusCluster
```

Sources: [fast_start/README.md:73-90]()

### Evidence and Fact-Checking Integration

Advanced RAG applications incorporate evidence gathering and fact-checking capabilities for enhanced reliability.

```mermaid
graph TD
    Query["Document Query"] --> RetrievalPhase["Standard RAG Retrieval"]
    RetrievalPhase --> InitialResponse["Initial LLM Response"]
    
    InitialResponse --> EvidenceCheck["Prompt.evidence_check()"]
    EvidenceCheck --> FactVerification["Cross-reference with sources"]
    
    FactVerification --> ConfidenceScore["Evidence confidence scoring"]
    ConfidenceScore --> FinalResponse["Response with evidence ratings<br/>and source attributions"]
    
    subgraph "Evidence Methods"
        TextMatch["Text-based evidence"]
        SemanticMatch["Semantic evidence"]
        CitationLink["Direct citation links"]
    end
    
    EvidenceCheck --> TextMatch
    EvidenceCheck --> SemanticMatch
    EvidenceCheck --> CitationLink
```

Sources: [examples/README.md:23]()

---

# Page: Agent Applications

# Agent Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb](examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb](examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb)
- [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb](examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb)
- [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb](examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb)
- [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb](examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb)
- [examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb](examples/Notebooks/NoteBook_Examples/slim_extract_multiquery_nb.ipynb)
- [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb](examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb)
- [examples/SLIM-Agents/using-slim-q-gen.py](examples/SLIM-Agents/using-slim-q-gen.py)
- [examples/SLIM-Agents/using-slim-qa-gen.py](examples/SLIM-Agents/using-slim-qa-gen.py)
- [llmware/agents.py](llmware/agents.py)

</details>



Agent Applications in llmware enable sophisticated multi-step analysis workflows using the `LLMfx` orchestration framework and specialized SLIM (Structured Language Instruction Models) for function calling. This system allows developers to create complex document processing pipelines that combine multiple AI models, database queries, and external services.

For information about basic RAG workflows, see [RAG Applications](#7.1). For core agent framework architecture, see [Agent Framework](#2.2).

## Purpose and Scope

Agent Applications provide a high-level abstraction for orchestrating multi-model workflows that can:

- Process batches of documents through multiple analysis tools
- Chain function calls across different specialized models
- Aggregate results into structured reports
- Execute conditional logic based on analysis outcomes
- Integrate with external databases and web services
- Maintain detailed execution journals and confidence scoring

The system is built around the `LLMfx` class which manages work queues, tool loading, and result aggregation, while SLIM models provide structured function calling capabilities for specific analytical tasks.

## Core Agent Architecture

```mermaid
graph TB
    subgraph "Agent Orchestration Layer"
        LLMfx["LLMfx<br/>Agent Controller"]
        WorkQueue["work_queue<br/>Document Batch"]
        Report["report[]<br/>Results Aggregation"]
        Journal["journal[]<br/>Execution Log"]
    end
    
    subgraph "SLIM Function Models"
        SentimentTool["slim-sentiment-tool<br/>sentiment()"]
        NERTool["slim-ner-tool<br/>ner()"]
        ExtractTool["slim-extract-tool<br/>extract()"]
        SummaryTool["slim-summary-tool<br/>summarize()"]
        BooleanTool["slim-boolean-tool<br/>boolean()"]
        SQLTool["slim-sql-tool<br/>query_custom_table()"]
    end
    
    subgraph "Data Sources"
        Library["Library<br/>Document Collection"]
        CustomTable["CustomTable<br/>SQL Database"]
        WebServices["Web Services<br/>Wikipedia, Yahoo Finance"]
    end
    
    subgraph "Execution Modes"
        LocalExec["Local Execution<br/>Direct Model Calls"]
        APIExec["API Execution<br/>Remote Inference Server"]
    end
    
    LLMfx --> WorkQueue
    LLMfx --> Report
    LLMfx --> Journal
    
    LLMfx -->|"load_tool()"| SentimentTool
    LLMfx -->|"load_tool()"| NERTool
    LLMfx -->|"load_tool()"| ExtractTool
    LLMfx -->|"load_tool()"| SummaryTool
    LLMfx -->|"load_tool()"| BooleanTool
    LLMfx -->|"load_tool()"| SQLTool
    
    Library -->|"load_work()"| WorkQueue
    CustomTable -->|"query_custom_table()"| SQLTool
    WebServices -->|"research_list"| LLMfx
    
    LLMfx -->|"api_exec=False"| LocalExec
    LLMfx -->|"api_exec=True"| APIExec
```

Sources: [llmware/agents.py:45-144](), [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:58-80]()

## Agent Workflow Patterns

Agent applications follow predictable patterns for multi-step document analysis:

### Basic Single-Tool Analysis

```mermaid
sequenceDiagram
    participant User
    participant LLMfx
    participant SLIMModel
    participant ModelCatalog
    
    User->>LLMfx: LLMfx()
    User->>LLMfx: load_work(documents)
    User->>LLMfx: load_tool("sentiment")
    LLMfx->>ModelCatalog: load_model("slim-sentiment-tool")
    ModelCatalog-->>LLMfx: model instance
    
    loop "Process Work Queue"
        User->>LLMfx: sentiment()
        LLMfx->>SLIMModel: function_call(text, params=["sentiment"])
        SLIMModel-->>LLMfx: {"sentiment": ["positive"]}
        LLMfx->>LLMfx: update report[work_iteration]
        User->>LLMfx: increment_work_iteration()
    end
    
    User->>LLMfx: show_report()
    LLMfx-->>User: aggregated results
```

Sources: [examples/Notebooks/NoteBook_Examples/sentiment_analysis.ipynb:146-171](), [llmware/agents.py:527-670]()

### Multi-Step Conditional Analysis

```mermaid
flowchart TD
    LoadWork["load_work(search_results)"]
    InitialAnalysis["sentiment() on all items"]
    FilterNegative["follow_up_list(key='sentiment', value='negative')"]
    DeepDive["exec_multitool_function_call(['tags', 'emotions', 'topics', 'ner'])"]
    GenerateReport["show_report(follow_up_list)"]
    
    LoadWork --> InitialAnalysis
    InitialAnalysis --> FilterNegative
    FilterNegative -->|"negative items found"| DeepDive
    FilterNegative -->|"no negative items"| GenerateReport
    DeepDive --> GenerateReport
    
    subgraph "Deep Analysis Tools"
        TagsTool["tags()"]
        EmotionsTool["emotions()"] 
        TopicsTool["topics()"]
        NERTool["ner()"]
    end
    
    DeepDive --> TagsTool
    DeepDive --> EmotionsTool
    DeepDive --> TopicsTool
    DeepDive --> NERTool
```

Sources: [examples/Notebooks/NoteBook_Examples/agent_multistep_analysis_nb.ipynb:139-163](), [llmware/agents.py:672-686]()

## SLIM Model Ecosystem

SLIM models provide structured function calling for agent workflows. Each model follows a consistent interface pattern:

| Model | Method | Parameters | Output Format |
|-------|--------|------------|---------------|
| `slim-sentiment-tool` | `sentiment()` | `["sentiment"]` | `{"sentiment": ["positive"]}` |
| `slim-ner-tool` | `ner()` | `["people", "place", "company", "misc"]` | `{"people": [...], "place": [...]}` |
| `slim-extract-tool` | `extract()` | `["custom_key"]` | `{"custom_key": [...]}` |
| `slim-summary-tool` | `summarize()` | `["key points (3)"]` | `{"summary": [...]}` |
| `slim-boolean-tool` | `boolean()` | `["question (explain)"]` | `{"answer": "yes", "explain": "..."}` |
| `slim-sql-tool` | `query_custom_table()` | Database connection | SQL query execution |

### SLIM Model Function Call Pattern

```mermaid
graph LR
    subgraph "Function Call Flow"
        Text["Input Text"]
        Params["Parameters[]"]
        Model["SLIM Model"]
        Response["Structured Response"]
        Report["Agent Report"]
    end
    
    Text --> Model
    Params --> Model
    Model --> Response
    Response -->|"update report[work_iteration]"| Report
    
    subgraph "Response Structure"
        LLMResponse["llm_response: {...}"]
        Confidence["confidence_score: 0.95"]
        Usage["usage: {tokens, time}"]
        LogitAnalysis["logit_analysis: {...}"]
    end
    
    Response --> LLMResponse
    Response --> Confidence
    Response --> Usage
    Response --> LogitAnalysis
```

Sources: [llmware/agents.py:527-670](), [examples/SLIM-Agents/using-slim-q-gen.py:50-72]()

## Database Integration with CustomTable

Agent applications can query external databases using the `CustomTable` integration:

```mermaid
graph TB
    subgraph "Natural Language to SQL Pipeline"
        Query["Natural Language Query"]
        SQLTool["slim-sql-tool"]
        Schema["Table Schema"]
        GeneratedSQL["Generated SQL Query"]
        Database[("SQLite/Postgres Database")]
        Results["Query Results"]
    end
    
    subgraph "Agent Integration"
        LLMfx_Agent["LLMfx Agent"]
        ResearchList["research_list[]"]
        FinalReport["Aggregated Report"]
    end
    
    Query --> SQLTool
    Schema --> SQLTool
    SQLTool --> GeneratedSQL
    GeneratedSQL --> Database
    Database --> Results
    
    LLMfx_Agent -->|"query_custom_table()"| SQLTool
    Results -->|"append to"| ResearchList
    ResearchList --> FinalReport
```

### CustomTable Integration Example

The `query_custom_table` method in `LLMfx` demonstrates database integration:

```python
# From llmware/agents.py:1022-1089
def query_custom_table(self, query, db=None, table=None):
    # 1. Load table schema
    # 2. Generate SQL using slim-sql-tool  
    # 3. Execute query on database
    # 4. Store results in research_list
```

Sources: [llmware/agents.py:1022-1089](), [examples/Notebooks/NoteBook_Examples/agent_with_custom_tables_example.ipynb:214-226]()

## Multi-Modal Analysis Workflows

Agent applications support complex multi-modal workflows combining text analysis, database queries, and external services:

### Document Analysis with External Lookup

```mermaid
flowchart TD
    StartDoc["Document Input"]
    ExtractEntities["ner() - Extract Entities"]
    CheckDatabase["Query CustomTable for Entity Info"]
    WebLookup["Wikipedia/Web Service Lookup"]
    SentimentAnalysis["sentiment() on Combined Context"]
    GenerateReport["Compile Final Report"]
    
    StartDoc --> ExtractEntities
    ExtractEntities --> CheckDatabase
    CheckDatabase -->|"Not Found"| WebLookup
    CheckDatabase -->|"Found"| SentimentAnalysis
    WebLookup --> SentimentAnalysis
    SentimentAnalysis --> GenerateReport
    
    subgraph "Data Sources"
        SQLiteDB[("CustomTable SQLite")]
        WebAPI["Web Services API"]
        WikiParser["WikiParser"]
    end
    
    CheckDatabase --> SQLiteDB
    WebLookup --> WebAPI
    WebLookup --> WikiParser
```

Sources: [examples/Notebooks/NoteBook_Examples/ner_retrieval.ipynb:365-400](), [examples/Notebooks/NoteBook_Examples/not_found_extract_with_lookup.ipynb:141-200]()

## Agent State Management and Journaling

The `LLMfx` framework provides comprehensive state management and execution tracking:

### State Management Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `work_queue` | Document batch processing | `load_work()`, `increment_work_iteration()` |
| `report` | Structured result aggregation | `show_report()`, `_expand_report()` |
| `journal` | Execution logging | `write_to_journal()`, verbose output |
| `response_list` | Raw model responses | `lookup_response_by_tool()` |
| `research_list` | External data results | Database and web service results |

### Agent Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> LoadingWork: load_work()
    LoadingWork --> LoadingTools: load_tool()
    LoadingTools --> Processing: exec_function_call()
    
    state Processing {
        [*] --> ExecutingModel
        ExecutingModel --> UpdatingReport
        UpdatingReport --> LoggingResults
        LoggingResults --> [*]
    }
    
    Processing --> IncrementingIteration: increment_work_iteration()
    IncrementingIteration --> Processing: more work
    IncrementingIteration --> GeneratingReport: work complete
    GeneratingReport --> [*]
```

Sources: [llmware/agents.py:163-208](), [llmware/agents.py:283-307](), [llmware/agents.py:515-525]()

## Advanced Agent Patterns

### Question Generation and Answer Validation

```mermaid
graph LR
    subgraph "Q-Gen Workflow"
        Context["Source Context"]
        QGen["slim-q-gen-tool"]
        Question["Generated Question"]
        AnswerModel["bling-phi-3-gguf"]
        Answer["Generated Answer"]
        Validation["NLI Validation"]
    end
    
    Context --> QGen
    QGen --> Question
    Question --> AnswerModel
    Context --> AnswerModel
    AnswerModel --> Answer
    Answer --> Validation
    Context --> Validation
```

Sources: [examples/SLIM-Agents/using-slim-q-gen.py:75-114](), [examples/SLIM-Agents/using-slim-qa-gen.py:75-114]()

### Voice-to-Text Agent Integration

```mermaid
graph TB
    subgraph "Voice Processing Pipeline"
        AudioFile["Audio File (.wav)"]
        WhisperCPP["whisper-cpp-base-english"]
        Transcript["Text Transcript"]
        AgentAnalysis["LLMfx Multi-Tool Analysis"]
        StructuredOutput["Structured Results"]
    end
    
    AudioFile --> WhisperCPP
    WhisperCPP --> Transcript
    Transcript -->|"load_work()"| AgentAnalysis
    AgentAnalysis --> StructuredOutput
    
    subgraph "Agent Tools Applied"
        SentimentVoice["sentiment()"]
        NERVoice["ner()"]
        ExtractVoice["extract()"]
    end
    
    AgentAnalysis --> SentimentVoice
    AgentAnalysis --> NERVoice
    AgentAnalysis --> ExtractVoice
```

Sources: [examples/Notebooks/NoteBook_Examples/whispercpp_nb.ipynb:187-221](), [llmware/agents.py:688-746]()

Agent Applications in llmware provide a powerful framework for building sophisticated document analysis workflows that combine multiple AI models, databases, and external services through a unified orchestration layer. The `LLMfx` class serves as the central coordinator, while SLIM models provide reliable structured function calling for specific analytical tasks.

---

# Page: Deployment Patterns

# Deployment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [devcontainer/README](devcontainer/README)
- [devcontainer/devcontainer.json](devcontainer/devcontainer.json)
- [devcontainer/devcontainer.json-single.bk](devcontainer/devcontainer.json-single.bk)
- [devcontainer/docker-compose.yaml](devcontainer/docker-compose.yaml)
- [docs/community/community.md](docs/community/community.md)
- [docs/community/faq.md](docs/community/faq.md)
- [docs/community/join_our_community.md](docs/community/join_our_community.md)
- [docs/community/need_help.md](docs/community/need_help.md)
- [docs/community/troubleshooting.md](docs/community/troubleshooting.md)
- [docs/components/agent_inference_server.md](docs/components/agent_inference_server.md)
- [docs/components/agents.md](docs/components/agents.md)
- [docs/components/components.md](docs/components/components.md)
- [docs/components/data_stores.md](docs/components/data_stores.md)
- [docs/components/embedding_models.md](docs/components/embedding_models.md)
- [docs/components/library.md](docs/components/library.md)
- [docs/components/model_catalog.md](docs/components/model_catalog.md)
- [docs/examples/agents.md](docs/examples/agents.md)
- [docs/examples/datasets.md](docs/examples/datasets.md)

</details>



This document covers the various deployment strategies and infrastructure configurations supported by llmware for different use cases, from local development to production-scale systems. The focus is on database configurations, model serving patterns, and infrastructure scaling approaches.

For information about specific model types and their usage patterns, see [Models](#4). For agent-specific deployment considerations, see [Agent Applications](#7.2).

## Overview

llmware supports flexible deployment patterns that can scale from single-machine development environments to distributed production systems. The framework provides abstraction layers through `LLMWareConfig` and various service classes that allow switching between different backend implementations without code changes.

## Development Deployments

### Fast Start Configuration

The simplest deployment pattern requires no external dependencies and uses embedded databases for rapid prototyping and development.

```mermaid
graph TB
    subgraph "Fast Start Deployment"
        App["Application Code"]
        Config["LLMWareConfig"]
        
        subgraph "Text Storage"
            SQLite[("SQLite DB<br/>~/.llmware_data")]
        end
        
        subgraph "Vector Storage" 
            ChromaDB[("ChromaDB<br/>Local Files")]
            FAISS[("FAISS<br/>Local Files")]
            LanceDB[("LanceDB<br/>Local Files")]
        end
        
        subgraph "Model Execution"
            GGUF["GGUF Models<br/>Local CPU"]
            HF["HuggingFace Models<br/>Local GPU/CPU"]
        end
    end
    
    App --> Config
    Config -->|"set_active_db('sqlite')"| SQLite
    Config -->|"set_vector_db('chromadb')"| ChromaDB
    Config -->|"set_vector_db('faiss')"| FAISS  
    Config -->|"set_vector_db('lancedb')"| LanceDB
    App --> GGUF
    App --> HF
```

**Configuration Example:**
```python
from llmware.configs import LLMWareConfig

# Zero-installation setup
LLMWareConfig().set_active_db("sqlite")
LLMWareConfig().set_vector_db("chromadb")
```

Sources: [docs/components/data_stores.md:25-27](), [docs/community/faq.md:63-77]()

### Development Container Deployment

For consistent development environments, llmware provides Docker container configurations with pre-configured services.

```mermaid
graph TB
    subgraph "Development Container Stack"
        subgraph "llmware Container"
            LLMWareApp["llmware Application<br/>provocoai/llmware:dev-01"]
        end
        
        subgraph "MongoDB Service"
            MongoDB[("MongoDB<br/>mongo:5.0.10<br/>Port: 27017")]
        end
        
        subgraph "Milvus Vector DB"
            Milvus[("Milvus<br/>milvusdb/milvus:v2.3.0<br/>Port: 19530")]
            Etcd[("Etcd<br/>quay.io/coreos/etcd:v3.5.5")]
            Minio[("MinIO<br/>minio/minio<br/>Ports: 9000, 9001")]
        end
        
        subgraph "Neo4j Service"
            Neo4j[("Neo4j<br/>neo4j:5.15.0-community<br/>Ports: 7474, 7687")]
        end
    end
    
    LLMWareApp --> MongoDB
    LLMWareApp --> Milvus
    Milvus --> Etcd
    Milvus --> Minio
    LLMWareApp --> Neo4j
```

Sources: [devcontainer/docker-compose.yaml:1-109](), [devcontainer/devcontainer.json:8-11]()

## Production Deployments

### Single Database Pattern

For smaller production deployments, PostgreSQL can serve as both text collection and vector database, simplifying infrastructure management.

```mermaid
graph TB
    subgraph "Single Database Deployment"
        App["Application Layer<br/>Library, Query, Prompt"]
        Config["LLMWareConfig"]
        
        subgraph "Unified PostgreSQL"
            PGText[("Text Collections<br/>PostgreSQL Tables")]
            PGVector[("Vector Storage<br/>pgvector Extension")]
        end
        
        subgraph "Model Layer"
            ModelCatalog["ModelCatalog"]
            Models["Model Instances<br/>GGUF/HF/API"]
        end
    end
    
    App --> Config
    Config -->|"set_active_db('postgres')"| PGText
    Config -->|"set_vector_db('postgres')"| PGVector
    App --> ModelCatalog
    ModelCatalog --> Models
```

**Configuration:**
```python
LLMWareConfig().set_active_db("postgres")
LLMWareConfig().set_vector_db("postgres")
```

Sources: [docs/components/data_stores.md:29-31](), [docs/community/faq.md:58-78]()

### Distributed Production Pattern

For high-scale deployments requiring specialized database systems optimized for their respective workloads.

```mermaid
graph TB
    subgraph "Distributed Production Deployment"
        subgraph "Application Tier"
            WebAPI["Web API Layer"]
            LLMfx["LLMfx Agents"]
            Library["Library Management"]
            Query["Query Processing"]
        end
        
        subgraph "Text Storage Tier"
            MongoDB[("MongoDB Cluster<br/>Document Collections<br/>High Write Throughput")]
        end
        
        subgraph "Vector Storage Tier"
            Milvus[("Milvus Cluster<br/>Vector Indices<br/>Similarity Search")]
            Qdrant[("Qdrant<br/>Alternative Vector DB")]
            Redis[("Redis<br/>Vector Search Module")]
        end
        
        subgraph "Model Serving Tier"
            InferenceServer["LLMWareInferenceServer<br/>REST API Endpoints"]
            LocalModels["Local Model Pool<br/>GGUF/HuggingFace"]
            RemoteAPIs["Remote APIs<br/>OpenAI/Anthropic"]
        end
    end
    
    Library --> MongoDB
    Query --> MongoDB
    Query --> Milvus
    Query --> Qdrant
    Query --> Redis
    LLMfx --> InferenceServer
    LLMfx --> LocalModels
    WebAPI --> RemoteAPIs
```

Sources: [docs/components/data_stores.md:18-23](), [docs/components/agent_inference_server.md:31-41]()

## Model Serving Patterns

### Local Model Execution

Direct model execution within the application process, suitable for development and small-scale production.

```mermaid
graph LR
    subgraph "Local Execution Pattern"
        App["Application Process"]
        
        subgraph "Model Catalog"
            MC["ModelCatalog.load_model()"]
        end
        
        subgraph "Model Types"
            GGUF["GGUFGenerativeModel<br/>CPU Inference"]
            HF["HFGenerativeModel<br/>GPU/CPU Inference"]
            SLIM["SLIM Models<br/>Function Calling"]
        end
        
        subgraph "Execution Context"
            CPU["CPU Threading<br/>llama.cpp backend"]
            GPU["CUDA/Metal<br/>PyTorch backend"]
        end
    end
    
    App --> MC
    MC --> GGUF
    MC --> HF  
    MC --> SLIM
    GGUF --> CPU
    HF --> GPU
    SLIM --> CPU
```

Sources: [docs/components/model_catalog.md:29-39](), [docs/community/troubleshooting.md:33-80]()

### Remote Model Serving

Distributed model serving using `LLMWareInferenceServer` for scalability and resource isolation.

```mermaid
graph TB
    subgraph "Remote Serving Pattern"
        subgraph "Client Applications"
            Agent1["LLMfx Agent 1"]
            Agent2["LLMfx Agent 2"]
            WebApp["Web Application"]
        end
        
        subgraph "Inference Server"
            FlaskServer["LLMWareInferenceServer<br/>Flask REST API<br/>Port: 8080"]
            ModelPool["Model Pool<br/>Loaded Models"]
            APIAuth["API Key Authentication"]
        end
        
        subgraph "Model Storage"
            LocalCache["Local Model Cache<br/>/home/ubuntu/models"]
            HFRepo["HuggingFace Repository<br/>Model Downloads"]
        end
    end
    
    Agent1 -->|"register_api_endpoint()"| FlaskServer
    Agent2 -->|"HTTP REST Calls"| FlaskServer
    WebApp -->|"API Key: demo-test"| FlaskServer
    FlaskServer --> APIAuth
    FlaskServer --> ModelPool
    ModelPool --> LocalCache
    LocalCache --> HFRepo
```

**Server Configuration:**
```python
from llmware.models import LLMWareInferenceServer

LLMWareInferenceServer(
    base_model="llmware/bling-tiny-llama-v0",
    secret_api_key="demo-test",
    home_path="/home/ubuntu/",
    verbose=True
).start()
```

**Client Configuration:**
```python
agent = LLMfx()
agent.register_api_endpoint(
    api_endpoint="http://127.0.0.1:8080",
    api_key="demo-test",
    endpoint_on=True
)
```

Sources: [docs/components/agent_inference_server.md:31-75]()

## Database Configuration Patterns

### Supported Database Matrix

| Component | Development | Single DB | Production Scale |
|-----------|-------------|-----------|------------------|
| **Text Collections** | SQLite | PostgreSQL | MongoDB |
| **Vector Storage** | ChromaDB, FAISS, LanceDB | PGVector | Milvus, Qdrant, Redis |
| **Configuration** | `LLMWareConfig` | `LLMWareConfig` | `LLMWareConfig` |
| **Installation** | None | PostgreSQL + pgvector | Multiple services |

### Database Selection Logic

```mermaid
graph TD
    Start["Application Startup"]
    
    subgraph "Configuration Check"
        ConfigCheck["LLMWareConfig.get_active_db()"]
        VectorCheck["LLMWareConfig.get_vector_db()"]
    end
    
    subgraph "Text Database Selection"
        SQLiteDB["SQLiteDB<br/>~/.llmware_data/"]
        MongoDB["MongoDB<br/>mongodb://localhost:27017"]
        PostgresDB["PostgreSQL<br/>postgresql://localhost:5432"]
    end
    
    subgraph "Vector Database Selection"
        ChromaImpl["ChromaDBVectorStore"]
        MilvusImpl["MilvusVectorStore"]
        PGVectorImpl["PGVectorStore"]
        FAISSImpl["FAISSVectorStore"]
    end
    
    Start --> ConfigCheck
    ConfigCheck --> SQLiteDB
    ConfigCheck --> MongoDB
    ConfigCheck --> PostgresDB
    
    Start --> VectorCheck
    VectorCheck --> ChromaImpl
    VectorCheck --> MilvusImpl
    VectorCheck --> PGVectorImpl
    VectorCheck --> FAISSImpl
```

Sources: [docs/components/data_stores.md:14-35](), [docs/community/faq.md:58-78]()

## Platform and Infrastructure Considerations

### Platform Support Matrix

| Platform | GGUF Support | CUDA Support | Recommended RAM |
|----------|--------------|--------------|-----------------|
| **Mac M1/M2/M3** | ✓ (Accelerate Framework) | N/A | 16GB+ |
| **Windows x86** | ✓ | ✓ (CUDA 12.1+) | 16GB+ |
| **Linux Ubuntu 20+** | ✓ | ✓ (CUDA 12.1+) | 16GB+ |
| **Other Linux** | Custom llama.cpp required | ✓ | 16GB+ |

### CUDA Configuration

For GPU-accelerated deployments, specific CUDA driver requirements must be met:

- **CUDA Version**: 12.1+ (minimum drivers: Linux 525.60+, Windows 528.33+)
- **PyTorch CUDA**: May require specific installation: `pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121`
- **GGUF CUDA**: Automatic detection with fallback, can force with `GGUFConfigs().set_config("force_gpu", True)`

### Custom GGUF Configuration

For unsupported platforms or custom optimizations:

```python
from llmware.gguf_configs import GGUFConfigs
GGUFConfigs().set_config("custom_lib_path", "/path/to/your/libllama_binary")
```

Sources: [docs/community/troubleshooting.md:37-80]()

## Scaling and Performance Patterns

### Development to Production Migration

```mermaid
graph LR
    subgraph "Migration Path"
        Dev["Development<br/>SQLite + ChromaDB<br/>Local Models"]
        Staging["Staging<br/>Postgres + PGVector<br/>Mixed Models"]
        Prod["Production<br/>MongoDB + Milvus<br/>Distributed Models"]
    end
    
    subgraph "Configuration Changes"
        DevConfig["LLMWareConfig<br/>sqlite, chromadb"]
        StageConfig["LLMWareConfig<br/>postgres, postgres"]
        ProdConfig["LLMWareConfig<br/>mongo, milvus"]
    end
    
    Dev --> Staging
    Staging --> Prod
    Dev --> DevConfig
    Staging --> StageConfig
    Prod --> ProdConfig
```

The migration path preserves application code while scaling infrastructure through configuration changes in `LLMWareConfig`.

Sources: [docs/components/data_stores.md:25-33]()

---

# Page: Data Tools

# Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Models/using-whisper-cpp-sample-files.py](examples/Models/using-whisper-cpp-sample-files.py)
- [llmware/dataset_tools.py](llmware/dataset_tools.py)
- [llmware/gguf_configs.py](llmware/gguf_configs.py)
- [llmware/graph.py](llmware/graph.py)
- [llmware/setup.py](llmware/setup.py)
- [llmware/status.py](llmware/status.py)
- [llmware/web_services.py](llmware/web_services.py)

</details>



Data Tools provide utilities for data preparation, setup, and dataset generation within the llmware framework. These tools enable users to download sample data, create training datasets from document libraries, integrate with external web services, and track processing status. For information about document parsing and text processing, see [Document Processing](#5). For model training and fine-tuning workflows, see [Models](#4).

## Overview

The Data Tools ecosystem consists of several interconnected components that support the entire data pipeline from acquisition to model-ready datasets:

```mermaid
graph TB
    subgraph "Data Acquisition"
        Setup["Setup<br/>Sample File Downloads"]
        WebServices["Web Services<br/>External Data Sources"]
    end
    
    subgraph "Data Processing"
        Library["Library<br/>Document Collection"]
        Graph["Graph<br/>NLP Analytics"]
        Status["Status<br/>Progress Tracking"]
    end
    
    subgraph "Dataset Generation"
        Datasets["Datasets<br/>Training Data Creation"]
        DatasetTypes["Dataset Types<br/>Text, Dialog, Visual"]
    end
    
    subgraph "External Sources"
        S3Bucket["AWS S3 Bucket<br/>llmware-sample-files"]
        Wikipedia["Wikipedia API"]
        YahooFinance["Yahoo Finance API"]
        WebSites["Website Scraping"]
    end
    
    Setup --> S3Bucket
    WebServices --> Wikipedia
    WebServices --> YahooFinance
    WebServices --> WebSites
    
    Setup --> Library
    WebServices --> Library
    Library --> Graph
    Library --> Datasets
    
    Graph --> Status
    Datasets --> Status
    
    Datasets --> DatasetTypes
```

Sources: [llmware/setup.py:1-180](), [llmware/dataset_tools.py:1-50](), [llmware/web_services.py:1-50](), [llmware/status.py:1-50](), [llmware/graph.py:1-50]()

## Setup Utilities

The `Setup` class provides methods for downloading and organizing sample data files from external sources.

### Sample File Management

```mermaid
graph LR
    subgraph "Setup Methods"
        LoadSampleFiles["load_sample_files()"]
        LoadVoiceFiles["load_voice_sample_files()"]
        LoadSelectedFiles["load_selected_sample_files()"]
    end
    
    subgraph "Sample Categories"
        AgreementsLarge["AgreementsLarge<br/>~80 contracts"]
        Agreements["Agreements<br/>~15 employment"]
        UNResolutions["UN-Resolutions-500<br/>500 UN docs"]
        Invoices["Invoices<br/>~40 invoice samples"]
        FinDocs["FinDocs<br/>~15 financial reports"]
        SmallLibrary["SmallLibrary<br/>~10 mixed docs"]
        VoiceFiles["Voice Files<br/>WAV samples"]
    end
    
    subgraph "Storage"
        LLMWarePath["llmware_path/sample_files/"]
        CloudBucket["CloudBucketManager<br/>S3 Downloads"]
    end
    
    LoadSampleFiles --> AgreementsLarge
    LoadSampleFiles --> Agreements
    LoadSampleFiles --> UNResolutions
    LoadSampleFiles --> Invoices
    LoadSampleFiles --> FinDocs
    LoadSampleFiles --> SmallLibrary
    
    LoadVoiceFiles --> VoiceFiles
    
    LoadSampleFiles --> CloudBucket
    LoadVoiceFiles --> CloudBucket
    LoadSelectedFiles --> CloudBucket
    
    CloudBucket --> LLMWarePath
```

Sources: [llmware/setup.py:74-103](), [llmware/setup.py:106-144](), [llmware/setup.py:147-179]()

### Key Setup Operations

| Method | Purpose | Configuration |
|--------|---------|---------------|
| `load_sample_files()` | Downloads document samples | `over_write` parameter |
| `load_voice_sample_files()` | Downloads audio samples | `small_only`, `over_write` |
| `load_selected_sample_files()` | Downloads specific folder | `sample_folder` parameter |

The setup process integrates with `CloudBucketManager` for S3 operations and automatically creates the required directory structure under `LLMWareConfig.get_llmware_path()`.

Sources: [llmware/setup.py:36-180]()

## Web Services Integration

The web services module provides connectors to external data sources for enriching document collections and creating datasets.

### Web Service Components

```mermaid
graph TB
    subgraph "Web Services Classes"
        WikiKB["WikiKnowledgeBase<br/>Wikipedia API"]
        YFinance["YFinance<br/>Yahoo Finance API"]
        WebParser["WebSiteParser<br/>HTML Scraping"]
    end
    
    subgraph "Wikipedia Operations"
        GetArticle["get_article(article_name)"]
        SearchWiki["search_wikipedia(query)"]
        WikiAPI["wikipedia.org/w/api.php"]
    end
    
    subgraph "Finance Operations"
        GetCompany["get_company_summary(ticker)"]
        GetFinancial["get_financial_summary(ticker)"]
        GetStock["get_stock_summary(ticker)"]
        YFinanceAPI["yfinance.Ticker()"]
    end
    
    subgraph "Web Scraping Operations"
        ParseHTML["website_main_processor()"]
        ImageHandler["image_handler()"]
        LinkHandler["link_handler()"]
        BeautifulSoup["BeautifulSoup + lxml"]
    end
    
    WikiKB --> GetArticle
    WikiKB --> SearchWiki
    GetArticle --> WikiAPI
    SearchWiki --> WikiAPI
    
    YFinance --> GetCompany
    YFinance --> GetFinancial
    YFinance --> GetStock
    GetCompany --> YFinanceAPI
    GetFinancial --> YFinanceAPI
    GetStock --> YFinanceAPI
    
    WebParser --> ParseHTML
    WebParser --> ImageHandler
    WebParser --> LinkHandler
    ParseHTML --> BeautifulSoup
    ImageHandler --> BeautifulSoup
    LinkHandler --> BeautifulSoup
```

Sources: [llmware/web_services.py:32-107](), [llmware/web_services.py:109-337](), [llmware/web_services.py:339-863]()

### Wikipedia Knowledge Base

The `WikiKnowledgeBase` class provides structured access to Wikipedia content:

- **Article Retrieval**: `get_article()` method returns title, summary, and full text
- **Search Functionality**: `search_wikipedia()` method returns paginated search results
- **Error Handling**: Graceful handling of missing articles and connection issues

Sources: [llmware/web_services.py:36-106]()

### Yahoo Finance Integration

The `YFinance` class extracts financial data with predefined key sets:

- **Company Summary**: Basic company information and business details
- **Financial Summary**: Revenue, EBITDA, margins, and growth metrics  
- **Stock Summary**: Price data, ratios, and trading metrics
- **Risk Summary**: Governance risk scores and assessments

Sources: [llmware/web_services.py:113-336]()

## Dataset Generation

The `Datasets` class provides comprehensive tools for creating model-ready training datasets from library content and external sources.

### Dataset Types and Architecture

```mermaid
graph TB
    subgraph "Dataset Builder Methods"
        BuildTextDS["build_text_ds()<br/>Unsupervised text chunks"]
        BuildHeadlineTopic["build_gen_ds_headline_topic_prompter()<br/>Headline-text pairs"]
        BuildHeadlineXSum["build_gen_ds_headline_text_xsum()<br/>Summarization pairs"]
        BuildDialogDS["build_gen_dialog_ds()<br/>Conversation turns"]
        BuildPromptHistory["build_gen_ds_from_prompt_history()<br/>AI interaction logs"]
        BuildVisualDS["build_visual_ds_image_labels()<br/>Image-text pairs"]
        BuildTextCompletion["build_gen_ds_targeted_text_completion()<br/>Completion tasks"]
    end
    
    subgraph "Prompt Wrappers"
        HumanBot["human_bot<br/><human>: / <bot>:"]
        Alpaca["alpaca<br/>Instruction/Response"]
        ChatGPT["chat_gpt<br/>System/User/Assistant"]
        Dict["dict<br/>Raw dictionary format"]
    end
    
    subgraph "Data Sources"
        CollectionRetrieval["CollectionRetrieval<br/>Library queries"]
        PromptState["PromptState<br/>AI interaction logs"]
        LibraryContent["Library text/tables/images"]
    end
    
    subgraph "Output Structure"
        TrainingSamples["training_samples_*.jsonl"]
        ValidationSamples["validation_samples_*.jsonl"]
        TestingSamples["testing_samples_*.jsonl"]
        ManifestJSON["manifest.json<br/>Dataset metadata"]
    end
    
    BuildTextDS --> HumanBot
    BuildHeadlineTopic --> HumanBot
    BuildHeadlineXSum --> Alpaca
    BuildDialogDS --> ChatGPT
    BuildPromptHistory --> Dict
    
    BuildTextDS --> CollectionRetrieval
    BuildDialogDS --> CollectionRetrieval
    BuildPromptHistory --> PromptState
    
    BuildTextDS --> TrainingSamples
    BuildTextDS --> ValidationSamples
    BuildTextDS --> TestingSamples
    BuildTextDS --> ManifestJSON
```

Sources: [llmware/dataset_tools.py:114-172](), [llmware/dataset_tools.py:391-604](), [llmware/dataset_tools.py:606-768]()

### Dataset Configuration

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `validation_split` | float | Validation data percentage | 0.1 |
| `testing_split` | float | Testing data percentage | 0.1 |
| `file_batch_size` | int | Samples per file | 50000 |
| `text_sample_max_len` | int | Character limit | 512 |
| `ds_id_mode` | str | ID generation method | "uuid" |

Sources: [llmware/dataset_tools.py:38-89]()

### Prompt Template Wrappers

The dataset generation system supports multiple prompt template formats:

```python
# Alpaca format structure
{
    "intro_blurb": "Below is an instruction that describes a task...",
    "user_separator": " ### Instruction: ",
    "response_separator": " ### Response: ",
    "end_of_text_separator": "<|endoftext|>"
}

# Human-Bot format structure  
{
    "user_separator": "<human>: ",
    "response_separator": "\n<bot>: ",
    "end_of_text_separator": "<|endoftext|>"
}

# ChatGPT format structure
[
    {"role": "system", "content": "system_instruction"},
    {"role": "user", "content": "user_message"}, 
    {"role": "assistant", "content": "assistant_response"}
]
```

Sources: [llmware/dataset_tools.py:93-105](), [llmware/dataset_tools.py:259-276](), [llmware/dataset_tools.py:278-308](), [llmware/dataset_tools.py:310-341]()

## Status Tracking and Monitoring

The `Status` class provides real-time monitoring of long-running operations like parsing and embedding.

### Status Architecture

```mermaid
graph LR
    subgraph "Status Operations"
        StatusClass["Status(account_name)"]
        PDFStatus["get_pdf_parsing_status()"]
        OfficeStatus["get_office_parsing_status()"]
        EmbedStatus["get_embedding_status()"]
        NewEmbedStatus["new_embedding_status()"]
        IncrementStatus["increment_embedding_status()"]
    end
    
    subgraph "Database Layer"
        CollectionWriter["CollectionWriter('status')"]
        CollectionRetrieval["CollectionRetrieval('status')"]
        StatusSchema["LLMWareTableSchema.get_status_schema()"]
    end
    
    subgraph "Status Structure"
        StatusKey["status_key<br/>library_operation_jobid"]
        StatusSummary["summary<br/>'X of Y blocks'"]
        StatusTiming["start_time / end_time"]
        StatusProgress["current / total / units"]
    end
    
    StatusClass --> PDFStatus
    StatusClass --> OfficeStatus
    StatusClass --> EmbedStatus
    StatusClass --> NewEmbedStatus
    StatusClass --> IncrementStatus
    
    PDFStatus --> CollectionRetrieval
    EmbedStatus --> CollectionRetrieval
    NewEmbedStatus --> CollectionWriter
    IncrementStatus --> CollectionWriter
    
    CollectionWriter --> StatusSchema
    CollectionRetrieval --> StatusSchema
    
    StatusSchema --> StatusKey
    StatusSchema --> StatusSummary
    StatusSchema --> StatusTiming
    StatusSchema --> StatusProgress
```

Sources: [llmware/status.py:28-156]()

### Status Key Generation

Status operations use standardized key patterns for tracking:

- PDF Parsing: `{library_name}_pdf_parser_{job_id}`
- Office Parsing: `{library_name}_office_parser_{job_id}`  
- Embedding: `{library_name}_embedding_{embedding_model}`

Sources: [llmware/status.py:64-84](), [llmware/status.py:151-155]()

## Graph Analytics and NLP Tools

The `Graph` class provides advanced NLP analytics and knowledge graph generation capabilities.

### Graph Processing Pipeline

```mermaid
graph TB
    subgraph "Graph Build Process"
        BOWBuilder["bow_builder()<br/>Bag-of-Words generation"]
        MCWBuilder["mcw_builder()<br/>Most Common Words"]
        GraphBuilder["build_graph_raw()<br/>Co-occurrence matrix"]
        BGTextPackage["bg_text_package()<br/>Text export"]
    end
    
    subgraph "C Library Integration"
        TextExtractHandler["text_extract_main_handler<br/>C function"]
        GraphHandler["graph_builder<br/>C function"]
        ModUtility["_mod_utility<br/>Graph C modules"]
    end
    
    subgraph "File Outputs"
        BOWFiles["bow*.txt<br/>Token sequences"]
        MCWFile["most_common_words.txt"]
        VocabLookup["vocab_lookup.json"]
        TokenLookup["token_lookup.json"]
        BigramsFile["bigrams.txt"]
        BGFile["bg.txt<br/>Co-occurrence matrix"]
        ManifestFile["manifest.json<br/>Graph metadata"]
    end
    
    subgraph "Analytics Products"
        KnowledgeGraph["retrieve_knowledge_graph()<br/>Context relationships"]
        MCWCounts["retrieve_mcw_counts()<br/>Frequency data"]
        BigramPairs["retrieve_bigrams()<br/>Word pairs"]
        GraphExport["export_graph_to_visualize()<br/>Node/edge data"]
    end
    
    BOWBuilder --> TextExtractHandler
    MCWBuilder --> BOWFiles
    GraphBuilder --> GraphHandler
    
    TextExtractHandler --> ModUtility
    GraphHandler --> ModUtility
    
    BOWBuilder --> BOWFiles
    MCWBuilder --> MCWFile
    MCWBuilder --> VocabLookup
    MCWBuilder --> TokenLookup
    MCWBuilder --> BigramsFile
    GraphBuilder --> BGFile
    
    BGFile --> KnowledgeGraph
    MCWFile --> MCWCounts
    BigramsFile --> BigramPairs
    KnowledgeGraph --> GraphExport
    
    BOWBuilder --> ManifestFile
    MCWBuilder --> ManifestFile
    GraphBuilder --> ManifestFile
```

Sources: [llmware/graph.py:132-212](), [llmware/graph.py:214-294](), [llmware/graph.py:296-470](), [llmware/graph.py:472-581]()

### Graph Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `vocab_len_max` | 50000 | Maximum vocabulary size |
| `targets_len_max` | 5000 | Maximum target words |
| `context_len_max` | 10000 | Maximum context window |
| `bow_max` | 10000000 | Max BOW file size |
| `bigram_count` | 100 | Number of bigrams to extract |

Sources: [llmware/graph.py:48-58]()

## Configuration and Integration

Data Tools integrate with the broader llmware configuration system through several key configuration points:

### Configuration Dependencies

```mermaid
graph LR
    subgraph "Configuration Classes"
        LLMWareConfig["LLMWareConfig<br/>Global settings"]
        GGUFConfigs["GGUFConfigs<br/>Model settings"]
        LLMWareTableSchema["LLMWareTableSchema<br/>Database schemas"]
    end
    
    subgraph "Storage Paths"
        LLMWarePath["get_llmware_path()<br/>Base workspace"]
        TmpPath["get_tmp_path()<br/>Temporary files"]
        DatasetPath["library.dataset_path<br/>Dataset storage"]
        NLPPath["library.nlp_path<br/>Graph analytics"]
    end
    
    subgraph "Database Configuration"
        ActiveDB["get_active_db()<br/>Database type"]
        DBUriString["get_db_uri_string()<br/>Connection string"]
        SampleBucket["llmware_sample_files_bucket"]
    end
    
    LLMWareConfig --> LLMWarePath
    LLMWareConfig --> TmpPath
    LLMWareConfig --> ActiveDB
    LLMWareConfig --> DBUriString
    LLMWareConfig --> SampleBucket
    
    LLMWareTableSchema --> ActiveDB
    GGUFConfigs --> LLMWareConfig
```

Sources: [llmware/setup.py:79-95](), [llmware/dataset_tools.py:54-64](), [llmware/status.py:52-58](), [llmware/graph.py:225-246]()

The Data Tools ecosystem provides a comprehensive foundation for data acquisition, processing, and preparation within llmware, enabling seamless transitions from raw data sources to model-ready training datasets while maintaining full observability through status tracking and analytics.

---

# Page: Setup Utilities

# Setup Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Models/using-whisper-cpp-sample-files.py](examples/Models/using-whisper-cpp-sample-files.py)
- [llmware/graph.py](llmware/graph.py)
- [llmware/setup.py](llmware/setup.py)
- [llmware/web_services.py](llmware/web_services.py)

</details>



This document covers llmware's setup utilities for workspace initialization, sample data loading, and web services integration. These utilities provide quick-start capabilities for new users and production data source integration for advanced workflows.

For information about development environment setup and testing, see [Development Environment](#9.1). For dataset generation and training data preparation, see [Dataset Generation](#8.2).

## Purpose and Scope

Setup utilities enable rapid workspace initialization and data preparation through three main components:

- **Sample Data Loading**: Automated download and organization of test datasets from AWS S3
- **Web Services Integration**: APIs for Wikipedia, Yahoo Finance, and web scraping
- **Workspace Configuration**: Directory structure setup and sample file management

## Sample Data Loading

The `Setup` class provides methods to download curated sample datasets for testing and development workflows.

### Setup Class Architecture

```mermaid
graph TD
    Setup["Setup Class"] --> load_sample_files["load_sample_files()"]
    Setup --> load_voice_sample_files["load_voice_sample_files()"]
    Setup --> load_selected_sample_files["load_selected_sample_files()"]
    
    load_sample_files --> CBM["CloudBucketManager"]
    load_voice_sample_files --> CBM
    load_selected_sample_files --> CBM
    
    CBM --> S3["AWS S3 Bucket<br/>llmware_sample_files_bucket"]
    
    Setup --> LLMWareConfig["LLMWareConfig.get_llmware_path()"]
    LLMWareConfig --> workspace["llmware_data/sample_files/"]
    
    S3 --> AgreementsLarge["AgreementsLarge<br/>(~80 contracts)"]
    S3 --> Agreements["Agreements<br/>(~15 employment agreements)"] 
    S3 --> UNResolutions["UN-Resolutions-500<br/>(500 UN resolutions)"]
    S3 --> Invoices["Invoices<br/>(~40 invoice samples)"]
    S3 --> FinDocs["FinDocs<br/>(~15 financial reports)"]
    S3 --> SmallLibrary["SmallLibrary<br/>(~10 mixed documents)"]
    S3 --> Images["Images<br/>(~3 OCR test images)"]
    S3 --> VoiceFiles["Voice Sample Files<br/>(famous_quotes, speeches, etc.)"]
```

Sources: [llmware/setup.py:36-180]()

### Document Sample Collections

The `Setup.load_sample_files()` method downloads eight curated document collections:

| Collection | Description | Document Count | Use Case |
|------------|-------------|----------------|-----------|
| AgreementsLarge | Sample contracts | ~80 | Contract analysis workflows |
| Agreements | Employment agreements | ~15 | HR document processing |
| UN-Resolutions-500 | United Nations resolutions | 500 | Multi-lingual document analysis |
| Invoices | Invoice samples | ~40 | Financial document extraction |
| FinDocs | Financial reports and 10-Ks | ~15 | Financial analysis workflows |
| AWS-Transcribe | AWS transcription JSON | ~5 | Speech-to-text processing |
| SmallLibrary | Mixed document types | ~10 | Quick testing and demos |
| Images | OCR test images | ~3 | Image processing workflows |

### Voice Sample Collections

The `Setup.load_voice_sample_files()` method provides audio datasets for speech processing:

```mermaid
graph LR
    load_voice_sample_files["load_voice_sample_files()"] --> small_only{"small_only parameter"}
    
    small_only -->|True| voice_sample_files_small["voice_sample_files_small/"]
    small_only -->|False| voice_sample_files["voice_sample_files/"]
    
    voice_sample_files_small --> famous_quotes["famous_quotes/<br/>(~20 .wav files)"]
    
    voice_sample_files --> famous_quotes
    voice_sample_files --> greatest_speeches["greatest_speeches/<br/>(~60 historical speeches)"]
    voice_sample_files --> youtube_demos["youtube_demos/<br/>(~3 llmware videos)"]
    voice_sample_files --> earnings_calls["earnings_calls/<br/>(~4 earnings calls)"]
```

Sources: [llmware/setup.py:106-144](), [examples/Models/using-whisper-cpp-sample-files.py:39-73]()

### Setup Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Setup
    participant LLMWareConfig
    participant CloudBucketManager
    participant S3Bucket
    participant FileSystem
    
    User->>Setup: load_sample_files(over_write=False)
    Setup->>LLMWareConfig: get_llmware_path()
    LLMWareConfig-->>Setup: llmware_data path
    
    Setup->>FileSystem: check sample_files directory
    alt Directory exists and not over_write
        Setup-->>User: existing path
    else
        Setup->>LLMWareConfig: get_config("llmware_sample_files_bucket")
        Setup->>CloudBucketManager: pull_file_from_public_s3()
        CloudBucketManager->>S3Bucket: download zip archive
        S3Bucket-->>CloudBucketManager: sample_files.zip
        CloudBucketManager-->>Setup: local zip file
        Setup->>FileSystem: unpack_archive()
        Setup->>FileSystem: remove zip file
        Setup-->>User: sample_files_path
    end
```

Sources: [llmware/setup.py:75-103]()

## Web Services Integration

llmware provides integrated access to popular web services for data enrichment and content retrieval.

### Web Services Architecture

```mermaid
graph TB
    subgraph "Web Service Classes"
        WikiKnowledgeBase["WikiKnowledgeBase"]
        YFinance["YFinance"]
        WebSiteParser["WebSiteParser"]
        LLMWareClient["LLMWareClient"]
    end
    
    subgraph "External APIs"
        WikipediaAPI["Wikipedia API<br/>en.wikipedia.org/w/api.php"]
        YahooFinanceAPI["Yahoo Finance API<br/>yfinance library"]
        WebSites["HTML Websites<br/>BeautifulSoup parsing"]
        LLMWareServer["LLMWare Inference Server<br/>REST endpoints"]
    end
    
    subgraph "Dependencies"
        wikipediaapi["wikipediaapi"]
        yfinance["yfinance"]
        bs4["beautifulsoup4"]
        requests["requests"]
        lxml["lxml"]
    end
    
    WikiKnowledgeBase --> WikipediaAPI
    WikiKnowledgeBase --> wikipediaapi
    
    YFinance --> YahooFinanceAPI
    YFinance --> yfinance
    
    WebSiteParser --> WebSites
    WebSiteParser --> bs4
    WebSiteParser --> requests
    WebSiteParser --> lxml
    
    LLMWareClient --> LLMWareServer
    LLMWareClient --> requests
```

Sources: [llmware/web_services.py:32-971]()

### Wikipedia Integration

The `WikiKnowledgeBase` class provides Wikipedia content retrieval:

```mermaid
graph LR
    WikiKnowledgeBase["WikiKnowledgeBase"] --> get_article["get_article(article_name)"]
    WikiKnowledgeBase --> search_wikipedia["search_wikipedia(query, result_count=10)"]
    
    get_article --> WikiAPI["Wikipedia.page()"]
    search_wikipedia --> WikiSearchAPI["Wikipedia search API"]
    
    WikiAPI --> ArticleResponse["{'title': str, 'summary': str, 'text': str}"]
    WikiSearchAPI --> SearchResults["[{'num': int, 'title': str, 'pageid': int}, ...]"]
```

Sources: [llmware/web_services.py:32-107]()

### Yahoo Finance Integration

The `YFinance` class provides financial data retrieval with predefined data sets:

| Method | Data Retrieved | Keys Included |
|--------|----------------|---------------|
| `get_company_summary()` | Basic company information | shortName, symbol, marketCap, industry, sector, longBusinessSummary |
| `get_financial_summary()` | Financial metrics | totalRevenue, ebitda, revenueGrowth, grossMargins, freeCashflow |
| `get_stock_summary()` | Stock data | currentPrice, fiftyTwoWeekHigh, fiftyTwoWeekLow, volume, trailingPE |

Sources: [llmware/web_services.py:109-337]()

### Website Parsing

The `WebSiteParser` class enables content extraction from HTML websites:

```mermaid
graph TD
    WebSiteParser["WebSiteParser(url_or_fp)"] --> website_main_processor["website_main_processor()"]
    
    website_main_processor --> text_handler["Text Content Handler"]
    website_main_processor --> image_handler["image_handler()"]
    website_main_processor --> link_handler["link_handler()"]
    
    text_handler --> content_filtering["JavaScript/CSS Filtering"]
    image_handler --> image_download["Image Download & Storage"]
    link_handler --> link_classification["Internal/External Classification"]
    
    content_filtering --> core_index["core_index<br/>[{content_type, text, image, link, master_index}]"]
    image_download --> local_dir["local_dir/image*.{png,jpg,svg}"]
    link_classification --> internal_links["internal_links[]"]
    link_classification --> external_links["external_links[]"]
```

Sources: [llmware/web_services.py:339-970]()

## API Client Framework

The `LLMWareClient` class provides a REST API client for server-side llmware implementations.

### API Catalog Structure

```mermaid
graph TB
    get_api_catalog["get_api_catalog()"] --> api_catalog["API Catalog Array"]
    
    api_catalog --> inference_apis["Inference APIs"]
    api_catalog --> admin_apis["Admin APIs"]
    api_catalog --> model_apis["Model Management APIs"]
    
    inference_apis --> inference["inference<br/>/inference/"]
    inference_apis --> function_call["function_call<br/>/function_call/"]
    inference_apis --> stream["stream<br/>/stream/"]
    
    admin_apis --> ping["ping<br/>/ping/"]
    admin_apis --> model_lookup["model_lookup<br/>/model_lookup/"]
    
    model_apis --> model_load["model_load<br/>/model_load/"]
    model_apis --> model_unload["model_unload<br/>/model_unload/"]
```

Sources: [llmware/web_services.py:972-1083]()

### Client Implementation Pattern

```mermaid
sequenceDiagram
    participant Client as "LLMWareClient"
    participant Server as "LLMWare Server"
    
    Client->>Client: _lookup_endpoint(api_name)
    Client->>Client: package request parameters
    Client->>Server: POST /endpoint/ with data
    Server-->>Client: JSON response
    Client->>Client: json.loads(response.text)
    Client-->>User: parsed output
```

Sources: [llmware/web_services.py:1086-1396]()

## Workspace Setup Integration

Setup utilities integrate with the broader llmware workspace configuration system:

```mermaid
graph LR
    Setup["Setup Methods"] --> LLMWareConfig["LLMWareConfig.get_llmware_path()"]
    LLMWareConfig --> workspace_check{"Workspace Exists?"}
    
    workspace_check -->|No| setup_workspace["LLMWareConfig.setup_llmware_workspace()"]
    workspace_check -->|Yes| sample_files_path["sample_files/ directory"]
    
    setup_workspace --> workspace_structure["llmware_data/<br/>├── sample_files/<br/>├── voice_sample_files/<br/>└── model_repo/"]
    
    sample_files_path --> document_collections["Document Collections"]
    sample_files_path --> voice_collections["Voice Collections"]
```

Sources: [llmware/setup.py:79-86](), [llmware/setup.py:110-117]()

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmware/dataset_tools.py](llmware/dataset_tools.py)
- [llmware/gguf_configs.py](llmware/gguf_configs.py)
- [llmware/status.py](llmware/status.py)

</details>



This document covers the dataset generation capabilities in llmware, which provide tools for creating model-ready training datasets from parsed document libraries and prompt interaction histories. The `Datasets` class serves as the primary interface for converting structured document content into various machine learning dataset formats.

For information about document parsing and library creation, see [Document Processing](#5). For details about prompt interactions and agent workflows, see [Agent Applications](#7.2).

## Overview

The dataset generation system transforms parsed documents stored in llmware libraries into structured training datasets suitable for various machine learning tasks. The core component is the `Datasets` class, which provides multiple dataset builders for different use cases including text completion, summarization, dialog generation, and visual tasks.

**Dataset Generation Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        Library["Library<br/>Parsed Documents"]
        PromptHistory["PromptState<br/>Interaction History"]
        CollectionRetrieval["CollectionRetrieval<br/>Document Query"]
    end
    
    subgraph "Dataset Generation Core"
        Datasets["Datasets<br/>Main Controller"]
        DatasetBuilders["Dataset Builders"]
        
        Datasets --> DatasetBuilders
    end
    
    subgraph "Dataset Types"
        TextDS["build_text_ds<br/>Unsupervised Text"]
        HeadlineDS["build_gen_ds_headline_topic_prompter<br/>Topic Generation"]
        XSumDS["build_gen_ds_headline_text_xsum<br/>Summarization"]
        DialogDS["build_gen_dialog_ds<br/>Conversation"]
        PromptDS["build_gen_ds_from_prompt_history<br/>Prompt Training"]
        VisualDS["build_visual_ds_image_labels<br/>Image Labels"]
        CompletionDS["build_gen_ds_targeted_text_completion<br/>Text Completion"]
    end
    
    subgraph "Output Formats"
        TrainingFiles["training_samples_*.jsonl"]
        ValidationFiles["validation_samples_*.jsonl"]
        TestingFiles["testing_samples_*.jsonl"]
        TextFiles["*_text_*.txt"]
        Manifest["manifest.json"]
    end
    
    Library --> Datasets
    PromptHistory --> Datasets
    CollectionRetrieval --> Datasets
    
    DatasetBuilders --> TextDS
    DatasetBuilders --> HeadlineDS
    DatasetBuilders --> XSumDS
    DatasetBuilders --> DialogDS
    DatasetBuilders --> PromptDS
    DatasetBuilders --> VisualDS
    DatasetBuilders --> CompletionDS
    
    TextDS --> TrainingFiles
    HeadlineDS --> ValidationFiles
    XSumDS --> TestingFiles
    DialogDS --> TextFiles
    PromptDS --> Manifest
    VisualDS --> TrainingFiles
    CompletionDS --> ValidationFiles
```

Sources: [llmware/dataset_tools.py:33-172]()

## Datasets Class

The `Datasets` class provides the main interface for dataset generation. It accepts a `Library` object as input and offers multiple dataset building strategies.

### Initialization

```python
from llmware.library import Library
from llmware.dataset_tools import Datasets

# Initialize with a library
library = Library("my_documents")
ds = Datasets(library=library)

# Or initialize without library for prompt history datasets
ds = Datasets()
```

**Key Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `validation_split` | 0.1 | Fraction of data for validation set |
| `testing_split` | 0.1 | Fraction of data for testing set |
| `tokenizer` | Default | Tokenizer for text processing |
| `ds_folder` | Library path | Output directory for datasets |
| `file_batch_size` | 50000 | Samples per output file |

Sources: [llmware/dataset_tools.py:38-113]()

### Dataset Types

The system supports seven distinct dataset types, each optimized for specific machine learning tasks:

**Dataset Type Catalog**

```mermaid
graph LR
    subgraph "Text Datasets"
        TextDS["build_text_ds<br/>Unsupervised Learning"]
        CompletionDS["build_gen_ds_targeted_text_completion<br/>Text Completion"]
    end
    
    subgraph "Generative Datasets"
        HeadlineDS["build_gen_ds_headline_topic_prompter<br/>Topic-to-Text"]
        XSumDS["build_gen_ds_headline_text_xsum<br/>Text-to-Summary"]
        DialogDS["build_gen_dialog_ds<br/>Conversation"]
        PromptDS["build_gen_ds_from_prompt_history<br/>Instruction Following"]
    end
    
    subgraph "Multimodal"
        VisualDS["build_visual_ds_image_labels<br/>Image-Text Pairs"]
    end
    
    TextDS -->|"Token Range<br/>Min-Max"| UnsupervisedMLM["Unsupervised<br/>Masked Language Modeling"]
    CompletionDS -->|"Random Split<br/>Completion"| TextGeneration["Text Generation<br/>Completion Tasks"]
    
    HeadlineDS -->|"Headline → Text"| TopicExpansion["Topic Expansion<br/>Content Generation"]
    XSumDS -->|"Text → Summary"| Summarization["Extreme Summarization<br/>XSum Style"]
    DialogDS -->|"Speaker Turns"| ConversationAI["Conversational AI<br/>Dialog Systems"]
    PromptDS -->|"Prompt History"| InstructionTuning["Instruction Tuning<br/>RLHF Datasets"]
    
    VisualDS -->|"Image + Text"| VisionLanguage["Vision-Language<br/>Multimodal Models"]
```

Sources: [llmware/dataset_tools.py:114-172]()

## Dataset Builders

### Text Dataset Builder

The `build_text_ds` method creates unsupervised text datasets with configurable token ranges.

```python
# Build text dataset with token constraints
dataset_dict = ds.build_text_ds(
    min_tokens=100,
    max_tokens=1000,
    query="artificial intelligence",  # Optional filter
    filter_dict={"content_type": "text"}  # Optional constraints
)
```

**Text Processing Flow:**

```mermaid
graph TD
    CollectionRetrieval["CollectionRetrieval<br/>filter_by_key_value_range"]
    --> TextChunking["Text Chunking<br/>Token-based Splitting"]
    
    TextChunking --> TokenCounter["token_counter<br/>Tokenization Check"]
    TokenCounter --> SmoothStopper["_smooth_stopper<br/>Boundary Detection"]
    
    SmoothStopper --> SampleCreation["Sample Creation<br/>{text, file_source, sample_number}"]
    SampleCreation --> BatchWriter["Batch Writer<br/>JSONL Output"]
    
    BatchWriter --> TrainValTest["test_validation_splitter<br/>Data Splitting"]
    TrainValTest --> FileOutput["save_tr_va_te_sets<br/>File Generation"]
```

Sources: [llmware/dataset_tools.py:391-604]()

### Generative Dataset Builders

#### Headline-Topic Prompter

Extracts headline-text pairs for topic expansion tasks:

```python
dataset_dict = ds.build_gen_ds_headline_topic_prompter(
    prompt_wrapper="human_bot"  # or "alpaca", "chat_gpt"
)
```

The builder identifies documents with both `header_text` and longer `text` content, creating instruction-response pairs.

Sources: [llmware/dataset_tools.py:606-768]()

#### XSum Summarization

Creates extreme summarization datasets by pairing long text with headlines:

```python
dataset_dict = ds.build_gen_ds_headline_text_xsum(
    prompt_wrapper="alpaca"
)
```

Sources: [llmware/dataset_tools.py:770-924]()

### Dialog Dataset Builder

Processes conversation transcripts into dialog training data:

```python
dataset_dict = ds.build_gen_dialog_ds(
    prompt_wrapper="human_bot",
    human_first=True,
    role_dict={"speaker1": "human", "speaker2": "bot"}
)
```

**Dialog Processing Pipeline:**

```mermaid
graph TD
    DialogFilter["filter_by_key('dialog', 'true')<br/>Dialog Detection"]
    --> DocumentGrouping["Document Grouping<br/>by doc_ID"]
    
    DocumentGrouping --> SpeakerExtraction["Speaker List Extraction<br/>author_or_speaker field"]
    SpeakerExtraction --> ConversationBuilder["_conversation_builder<br/>Turn Assembly"]
    
    ConversationBuilder --> TurnDetection["Turn Detection<br/>Speaker Change Logic"]
    TurnDetection --> FormatWrapper["Format Wrapper<br/>human_bot Template"]
    
    FormatWrapper --> DialogSample["Dialog Sample<br/>{text: conversation}"]
```

Sources: [llmware/dataset_tools.py:926-1073](), [llmware/dataset_tools.py:1075-1148]()

### Prompt History Dataset Builder

Converts prompt interaction histories into instruction-following datasets:

```python
# No library required - uses prompt history
ds_no_lib = Datasets()
dataset_dict = ds_no_lib.build_gen_ds_from_prompt_history(
    prompt_wrapper="alpaca"
)
```

Extracts data from `PromptState().full_history()` containing prompt-response pairs.

Sources: [llmware/dataset_tools.py:1150-1286]()

### Visual Dataset Builder

Creates image-text datasets by pairing images with nearby text:

```python
dataset_dict = ds.build_visual_ds_image_labels(
    query="charts",
    filter_dict={"content_type": "image"}
)
```

Sources: [llmware/dataset_tools.py:1288-1436]()

## Prompt Wrappers

The system supports multiple prompt formatting templates for generative datasets:

**Prompt Template Formats**

```mermaid
graph LR
    subgraph "Template Types"
        HumanBot["human_bot<br/>&lt;human&gt;: / &lt;bot&gt;:"]
        Alpaca["alpaca<br/>### Instruction / ### Response"]
        ChatGPT["chat_gpt<br/>system/user/assistant roles"]
        Dict["dict<br/>Raw dictionary format"]
    end
    
    subgraph "Template Methods"
        PackageHumanBot["package_human_bot_sample"]
        PackageAlpaca["package_alpaca_sample"]
        PackageChatGPT["package_chatgpt_sample"]
    end
    
    HumanBot --> PackageHumanBot
    Alpaca --> PackageAlpaca
    ChatGPT --> PackageChatGPT
    
    subgraph "Output Structures"
        TextFormat["{text: formatted_string}"]
        RoleFormat["[{role: system/user/assistant, content: text}]"]
        DictFormat["{instruction, response, metadata}"]
    end
    
    PackageHumanBot --> TextFormat
    PackageAlpaca --> TextFormat
    PackageChatGPT --> RoleFormat
    Dict --> DictFormat
```

Sources: [llmware/dataset_tools.py:259-341]()

### Template Examples

**Human-Bot Format:**
```
<human>: Please explain machine learning
<bot>: Machine learning is a subset of artificial intelligence...<|endoftext|>
```

**Alpaca Format:**
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction: Please explain machine learning
### Response: Machine learning is a subset of artificial intelligence...<|endoftext|>
```

**ChatGPT Format:**
```json
[
  {"role": "system", "content": "You are a helpful assistant."},
  {"role": "user", "content": "Please explain machine learning"},
  {"role": "assistant", "content": "Machine learning is..."}
]
```

## Dataset Output Structure

Generated datasets follow a standardized structure with automatic train/validation/test splitting:

**File Organization:**
```
dataset_<uuid>/
├── manifest.json                    # Dataset metadata
├── training_samples_0.jsonl         # Training data (JSONL)
├── training_samples_text_0.txt      # Training data (plain text)
├── validation_samples_0.jsonl       # Validation data
├── validation_samples_text_0.txt    # Validation text
├── testing_samples_0.jsonl          # Testing data
└── testing_samples_text_0.txt       # Testing text
```

**Manifest Structure:**
```json
{
  "ds_type": "build_text_ds",
  "ds_id": "uuid-string",
  "training_samples": 8500,
  "validation_samples": 1000,
  "testing_samples": 500,
  "batches": 1,
  "prompt_wrapper": "human_bot",
  "description": "Core unsupervised text chunk dataset...",
  "features": ["text", "file_source", "sample_number"],
  "time_stamp": "2024-01-15 10:30:45"
}
```

Sources: [llmware/dataset_tools.py:1771-1853]()

## Data Splitting and Batching

The system automatically handles data splitting and batching for large datasets:

**Data Splitting Flow:**

```mermaid
graph TD
    InputSamples["Input Samples<br/>Full Dataset"]
    --> TestValidationSplitter["test_validation_splitter<br/>Random Sampling"]
    
    TestValidationSplitter --> TrainingSet["Training Set<br/>(1 - validation_split - testing_split)"]
    TestValidationSplitter --> ValidationSet["Validation Set<br/>(validation_split * total)"]
    TestValidationSplitter --> TestingSet["Testing Set<br/>(testing_split * total)"]
    
    TrainingSet --> BatchWriter["save_tr_va_te_sets<br/>File Generation"]
    ValidationSet --> BatchWriter
    TestingSet --> BatchWriter
    
    BatchWriter --> JSONLFiles["JSONL Files<br/>Structured Data"]
    BatchWriter --> TextFiles["TXT Files<br/>Plain Text"]
```

**Batching Configuration:**
- `file_batch_size`: 50,000 samples per file (default)
- Automatic file numbering: `training_samples_0.jsonl`, `training_samples_1.jsonl`, etc.
- Both JSONL and plain text outputs generated

Sources: [llmware/dataset_tools.py:1723-1769]()

## Utility Functions

### Text Processing Utilities

The `Datasets` class includes several utility functions for text processing:

```python
# Token counting
token_count = ds.token_counter("sample text")

# Text tokenization
tokens = ds.tokenize_text("sample text")

# Dataset sampling for testing
sample = ds.get_dataset_sample("dataset_name", sample_range=1000)
```

### Smooth Text Chunking

The `_smooth_stopper` method implements intelligent text boundary detection:

```mermaid
graph TD
    TextChunk["Input Text Chunk<br/>Target Length Exceeded"]
    --> LookBackRange["Define Look-back Range<br/>Search Window"]
    
    LookBackRange --> PeriodSearch["Period Search<br/>Sentence Boundaries"]
    PeriodSearch --> EdgeCaseCheck["Edge Case Validation<br/>Abbreviations, Numbers"]
    
    EdgeCaseCheck --> WhitespaceSearch["Whitespace Search<br/>Word Boundaries"]
    WhitespaceSearch --> FallbackStop["Fallback Stop<br/>Original Position"]
    
    PeriodSearch -->|"Found Valid Period"| SmoothBoundary["Smooth Boundary<br/>After Period"]
    WhitespaceSearch -->|"Found Whitespace"| WordBoundary["Word Boundary<br/>Clean Split"]
    FallbackStop --> HardBoundary["Hard Boundary<br/>Character Limit"]
```

Sources: [llmware/dataset_tools.py:1869-1930]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [devcontainer/README](devcontainer/README)
- [devcontainer/devcontainer.json](devcontainer/devcontainer.json)
- [devcontainer/devcontainer.json-single.bk](devcontainer/devcontainer.json-single.bk)
- [devcontainer/docker-compose.yaml](devcontainer/docker-compose.yaml)
- [tests/README.md](tests/README.md)
- [tests/configs/test_account_overrides.py](tests/configs/test_account_overrides.py)
- [tests/configs/test_path_overrides.py](tests/configs/test_path_overrides.py)
- [tests/library/test_library.py](tests/library/test_library.py)

</details>



This page covers development environment setup, testing procedures, and contribution guidelines for the llmware codebase. It provides instructions for setting up containerized development environments, running the test suite, and following best practices for code contributions.

For information about specific deployment patterns and production configurations, see [Deployment Patterns](#7.3). For details about installation procedures for end users, see [Installation](#6.1).

## Development Environment Setup

The llmware project provides a containerized development environment using VS Code dev containers and Docker Compose. This setup includes all necessary dependencies and supporting services for development and testing.

### Container Architecture

```mermaid
graph TB
    subgraph "Development Container Environment"
        VSCode["VS Code Dev Container<br/>provocoai/llmware:dev-01"]
        DevContainer["devcontainer.json<br/>Configuration"]
        DockerCompose["docker-compose.yaml<br/>Service Orchestration"]
    end
    
    subgraph "Supporting Services"
        MongoDB["mongodb<br/>mongo:5.0.10<br/>Port 27017"]
        Milvus["milvus<br/>milvusdb/milvus:v2.3.0<br/>Port 19530"]
        Etcd["milvus-etcd<br/>quay.io/coreos/etcd:v3.5.5<br/>Port 2379"]
        Minio["milvus-minio<br/>minio/minio<br/>Port 9000/9001"]
        Neo4j["dev-neo4j<br/>neo4j:5.15.0-community<br/>Port 7474/7687"]
    end
    
    subgraph "Volume Mounts"
        CodeMount["Host Code Directory<br/>/code in container"]
        DataVolumes["Persistent Data<br/>llmware-mongodb<br/>llmware-milvus<br/>llmware-etcd<br/>llmware-minio"]
    end
    
    VSCode --> DockerCompose
    DevContainer --> VSCode
    DockerCompose --> MongoDB
    DockerCompose --> Milvus
    DockerCompose --> Neo4j
    Milvus --> Etcd
    Milvus --> Minio
    
    VSCode --> CodeMount
    MongoDB --> DataVolumes
    Milvus --> DataVolumes
    Etcd --> DataVolumes
    Minio --> DataVolumes
```

The development environment consists of a primary `llmware` container based on the `provocoai/llmware:dev-01` image, along with supporting database services. The configuration supports both Docker and Podman container runtimes.

Sources: [devcontainer/devcontainer.json:1-49](), [devcontainer/docker-compose.yaml:1-109]()

### VS Code Integration

The dev container configuration includes several key features for VS Code development:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Base Image | `provocoai/llmware:dev-01` | Pre-configured Python environment with llmware dependencies |
| Workspace Folder | `/llmware` | Mount point for the llmware codebase |
| Extensions | `ms-python.python`, `ms-python.vscode-pylance`, `esbenp.prettier-vscode` | Python development and code formatting |
| GitHub CLI | `ghcr.io/devcontainers/features/github-cli:1` | Git operations within the container |
| User Namespace | `--userns=keep-id` | Consistent file permissions between host and container |

The container automatically mounts the host code directory to `/code` for access to the full development workspace. The `shutdownAction: stopCompose` ensures clean teardown of all services when the dev container is closed.

Sources: [devcontainer/devcontainer.json:12-48]()

## Testing Framework

The llmware test suite uses `pytest` as the primary testing framework with additional utilities for tabular output and environment management.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Execution"
        RunTests["run-tests.py<br/>Main Test Runner"]
        Pytest["pytest<br/>Test Framework"]
        Tabulate["tabulate<br/>Output Formatting"]
    end
    
    subgraph "Test Categories"
        LibraryTests["tests/library/<br/>Library and LibraryCatalog tests"]
        ConfigTests["tests/configs/<br/>LLMWareConfig tests"]
        ModelTests["tests/models/<br/>Generative model tests"]
        ComponentTests["tests/[other]/<br/>Component-specific tests"]
    end
    
    subgraph "Test Configuration"
        LLMWareConfig["LLMWareConfig<br/>Database selection"]
        SetEnv["~/set-env.sh<br/>API key environment"]
        TestData["Setup.load_sample_files()<br/>Test data loading"]
    end
    
    subgraph "Database Dependencies"
        SQLite["SQLite<br/>Default/No-install"]
        MongoDB["MongoDB<br/>Production testing"]
        Postgres["PostgreSQL<br/>Alternative backend"]
        VectorDBs["Vector Databases<br/>Milvus, ChromaDB, etc."]
    end
    
    RunTests --> Pytest
    RunTests --> LibraryTests
    RunTests --> ConfigTests
    RunTests --> ModelTests
    RunTests --> ComponentTests
    
    LibraryTests --> LLMWareConfig
    ConfigTests --> LLMWareConfig
    ModelTests --> SetEnv
    
    LLMWareConfig --> SQLite
    LLMWareConfig --> MongoDB
    LLMWareConfig --> Postgres
    
    LibraryTests --> TestData
    ConfigTests --> TestData
```

The test suite is organized into focused categories with each test module targeting specific components. Tests can be configured to use different database backends through `LLMWareConfig` settings.

Sources: [tests/README.md:1-64](), [tests/configs/test_path_overrides.py:1-65](), [tests/library/test_library.py:1-57]()

### Test Execution Patterns

The test runner supports multiple execution modes:

**Full Test Suite (Not Recommended for Regular Development)**
```bash
python3 ./run-tests.py
```

This command performs comprehensive environment cleanup including:
- Uninstalling local llmware modules
- Reinstalling from the current repository
- Removing `$HOME/llmware_data`
- Resetting MongoDB and Milvus collections
- Downloading model files (multiple GBs)

**Targeted Test Execution (Recommended)**
```bash
python3 ./run-tests.py library
python3 ./run-tests.py models/test_all_generative_models.py
python3 ./run-tests.py library -s  # Include printed output
```

Individual test modules can be executed for focused development and debugging. The `-s` flag enables printed output during test execution for better visibility into test progress.

Sources: [tests/README.md:21-63]()

### Test Configuration and Dependencies

Tests use `LLMWareConfig` for database selection and environment setup:

```python
# Switch to SQLite for no-install testing
LLMWareConfig().set_active_db("sqlite")

# Custom path configuration
LLMWareConfig.set_home(custom_path)
LLMWareConfig.set_llmware_path_name("custom_data")
```

Test data is managed through the `Setup` class for consistent sample file loading across test modules. API-dependent tests require environment variables to be configured through `~/set-env.sh`.

Sources: [tests/configs/test_path_overrides.py:5-6](), [tests/configs/test_path_overrides.py:37-40](), [tests/README.md:13-19]()

## Test Development Patterns

### Core Component Testing

```mermaid
graph LR
    subgraph "Library Testing Pattern"
        CreateLib["Library().create_new_library()"]
        AddFiles["library.add_files()"]
        Query["Query(library).text_query()"]
        Cleanup["library.delete_library()"]
    end
    
    subgraph "Configuration Testing Pattern"
        SetConfig["LLMWareConfig.set_*()"]
        ValidatePath["Assert path configurations"]
        TestOperations["Execute library operations"]
        VerifyBehavior["Assert expected behavior"]
    end
    
    subgraph "Test Utilities"
        SampleFiles["Setup().load_sample_files()"]
        TempDir["tempfile.gettempdir()"]
        LibraryCatalog["LibraryCatalog().all_library_cards()"]
    end
    
    CreateLib --> AddFiles
    AddFiles --> Query
    Query --> Cleanup
    
    SetConfig --> ValidatePath
    ValidatePath --> TestOperations
    TestOperations --> VerifyBehavior
    
    AddFiles --> SampleFiles
    TestOperations --> SampleFiles
    Cleanup --> TempDir
    CreateLib --> LibraryCatalog
```

Test modules follow consistent patterns for setup, execution, and teardown. Library tests create temporary libraries with sample data, execute operations, and clean up resources. Configuration tests validate path overrides and custom account setups.

Sources: [tests/library/test_library.py:16-55](), [tests/configs/test_path_overrides.py:17-63](), [tests/configs/test_account_overrides.py:17-40]()

### Prerequisites and Environment

The testing environment requires:

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| `pytest` | Test framework execution | `pip install pytest tabulate` |
| `tabulate` | Formatted test output | Included with pytest install |
| Database Services | Backend testing | Docker Compose services |
| API Keys | Cloud model testing | Environment variables in `~/set-env.sh` |
| Sample Data | Test content | `Setup().load_sample_files()` |

Tests are designed to work with multiple database backends, but specific database services must be running for comprehensive testing. The test suite automatically manages sample data loading and temporary file cleanup.

Sources: [tests/README.md:3-19]()

## Contributing Guidelines

The llmware project follows established patterns for development workflow and code organization. Contributors should use the provided development environment and testing framework to ensure consistency and compatibility.

### Development Workflow

1. **Environment Setup**: Use the dev container configuration for consistent development environment
2. **Targeted Testing**: Run specific test modules during development rather than the full suite
3. **Database Configuration**: Use `LLMWareConfig().set_active_db("sqlite")` for no-install development
4. **Code Standards**: Follow existing patterns in test modules and component implementations
5. **Documentation**: Update relevant documentation when adding new features or changing APIs

The development environment is optimized for rapid iteration with minimal setup overhead. The test automation coverage is continuously being improved, and community contributions to testing infrastructure are welcome.

Sources: [tests/README.md:43-47](), [devcontainer/README:1-5]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [devcontainer/README](devcontainer/README)
- [devcontainer/devcontainer.json](devcontainer/devcontainer.json)
- [devcontainer/devcontainer.json-single.bk](devcontainer/devcontainer.json-single.bk)
- [devcontainer/docker-compose.yaml](devcontainer/docker-compose.yaml)

</details>



This document covers the containerized development environment for llmware, including Docker compose configurations, VS Code devcontainer setup, and service dependencies. The development environment provides a complete stack with databases and development tools to enable rapid development without complex local setup.

For installation and quick setup instructions, see [Installation](#6.1). For testing procedures, see [Testing](#9.2).

## Overview

The llmware development environment uses Docker containers to provide a consistent, reproducible development setup. The environment includes the main llmware application container along with supporting database services for text collections, vector storage, and graph databases.

The development environment supports two primary workflows:
- **Full Environment**: Complete multi-container setup with all database dependencies via `docker-compose.yaml`
- **Single Container**: Simplified setup using just the llmware development image

## Container Architecture

The development environment orchestrates multiple containers to provide a complete llmware development stack:

```mermaid
graph TB
    subgraph "Development Environment"
        VSCode["VS Code with DevContainer Extension"]
        DevContainer["llmware DevContainer<br/>provocoai/llmware:dev-01"]
    end
    
    subgraph "Database Services"
        MongoDB["mongodb<br/>mongo:5.0.10<br/>Port 27017"]
        Milvus["milvus<br/>milvusdb/milvus:v2.3.0<br/>Port 19530"]
        Neo4j["dev-neo4j<br/>neo4j:5.15.0-community<br/>Port 7474/7687"]
    end
    
    subgraph "Milvus Dependencies"
        Etcd["milvus-etcd<br/>quay.io/coreos/etcd:v3.5.5<br/>Port 2379"]
        Minio["milvus-minio<br/>minio/minio<br/>Port 9000/9001"]
    end
    
    subgraph "Persistent Storage"
        MongoVolume["llmware-mongodb volume"]
        MilvusVolume["llmware-milvus volume"]
        EtcdVolume["llmware-etcd volume"]
        MinioVolume["llmware-minio volume"]
        Neo4jData["$HOME/neo4j/data"]
    end
    
    VSCode --> DevContainer
    DevContainer --> MongoDB
    DevContainer --> Milvus
    DevContainer --> Neo4j
    
    Milvus --> Etcd
    Milvus --> Minio
    
    MongoDB --> MongoVolume
    Milvus --> MilvusVolume
    Etcd --> EtcdVolume
    Minio --> MinioVolume
    Neo4j --> Neo4jData
```

**Sources:** [devcontainer/docker-compose.yaml:1-109]()

## VS Code DevContainer Configuration

The VS Code devcontainer provides an integrated development experience with pre-configured extensions and environment settings:

```mermaid
graph TB
    subgraph "Host System"
        CodeBase["Local Codebase<br/>$HOME/code/provoco"]
        VSCodeConfig["VS Code Extensions"]
    end
    
    subgraph "DevContainer Configuration"
        DevContainerJson["devcontainer.json"]
        DockerCompose["docker-compose.yaml"]
        WorkspaceFolder["/llmware workspace"]
    end
    
    subgraph "Container Environment"
        PythonExt["ms-python.python<br/>ms-python.vscode-pylance"]
        PrettierExt["esbenp.prettier-vscode"]
        GitHubCLI["GitHub CLI Feature"]
        MountPoint["/code mount point"]
    end
    
    subgraph "Development Services"
        LLMwareContainer["llmware service container"]
        DatabaseServices["MongoDB + Milvus + Neo4j"]
    end
    
    CodeBase --> MountPoint
    DevContainerJson --> WorkspaceFolder
    DevContainerJson --> PythonExt
    DevContainerJson --> PrettierExt
    DevContainerJson --> GitHubCLI
    
    DockerCompose --> LLMwareContainer
    DockerCompose --> DatabaseServices
    
    WorkspaceFolder --> LLMwareContainer
    MountPoint --> LLMwareContainer
```

**Sources:** [devcontainer/devcontainer.json:1-50]()

### DevContainer Features

The `devcontainer.json` configuration includes:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| **Base Image** | `provocoai/llmware:dev-01` | Pre-built development environment with dependencies |
| **Service Integration** | `dockerComposeFile: "docker-compose.yaml"` | Multi-container development stack |
| **Workspace Folder** | `/llmware` | Main development directory |
| **Code Mount** | `$HOME/code/provoco → /code` | Access to local codebase |
| **User Namespace** | `--userns=keep-id` | Maintains file permissions with Podman |
| **Shutdown Behavior** | `shutdownAction: "stopCompose"` | Clean container shutdown |

**Sources:** [devcontainer/devcontainer.json:5-25]()

### VS Code Extensions

Pre-installed extensions for Python development:

- `ms-python.python`: Core Python language support
- `ms-python.vscode-pylance`: Advanced Python IntelliSense
- `esbenp.prettier-vscode`: Code formatting
- GitHub CLI integration via features

**Sources:** [devcontainer/devcontainer.json:40-48]()

## Service Dependencies

The development environment includes multiple database services that correspond to llmware's storage architecture:

### Text Collection Database
- **Service**: `mongodb`
- **Image**: `mongo:5.0.10`
- **Port**: `27017`
- **Volume**: `llmware-mongodb:/data/db`
- **Purpose**: Stores document collections, metadata, and text chunks

### Vector Database
- **Service**: `milvus`
- **Image**: `milvusdb/milvus:v2.3.0`
- **Ports**: `19530` (API), `9091` (health)
- **Volume**: `llmware-milvus:/var/lib/milvus`
- **Dependencies**: `etcd`, `minio`
- **Purpose**: Stores vector embeddings for semantic search

### Graph Database
- **Service**: `dev-neo4j`
- **Image**: `neo4j:5.15.0-community`
- **Ports**: `7474` (HTTP), `7687` (Bolt)
- **Volumes**: `$HOME/neo4j/data`, `$HOME/neo4j/logs`
- **Authentication**: Disabled (`NEO4J_AUTH=none`)
- **Purpose**: Graph relationships and knowledge graphs

**Sources:** [devcontainer/docker-compose.yaml:13-99]()

## Development Workflow

### Initial Setup

1. **Create DevContainer Symlink**:
   ```bash
   ln -s devcontainer .devcontainer
   ```

2. **Open in VS Code**: VS Code will detect the devcontainer configuration and prompt to reopen in container

3. **Container Initialization**: Docker Compose will start all services with health checks

**Sources:** [devcontainer/README:1-5]()

### Alternative Single Container Setup

For simplified development without full database stack:

```mermaid
graph TB
    subgraph "Single Container Mode"
        SingleDevContainer["llmware container<br/>provocoai/llmware:dev-01"]
        LocalMount["Local code mount<br/>/home/harrison/code/provoco → /code"]
        VSCodeMount["VS Code settings<br/>/home/harrison/.vscode → /root/.vscode"]
    end
    
    subgraph "Container Configuration"
        UserNamespace["--userns=keep-id:uid=1000,gid=1000"]
        ContainerUser["containerUser: llmware"]
        RemoteUser["remoteUser: llmware"]
    end
    
    SingleDevContainer --> LocalMount
    SingleDevContainer --> VSCodeMount
    UserNamespace --> SingleDevContainer
    ContainerUser --> SingleDevContainer
    RemoteUser --> SingleDevContainer
```

**Sources:** [devcontainer/devcontainer.json-single.bk:1-54]()

### Container Management

The devcontainer configuration handles container lifecycle:

- **Startup**: `docker-compose up` with service dependencies
- **Health Checks**: Automated service health monitoring
- **Shutdown**: `stopCompose` action for clean termination
- **Persistence**: Named volumes preserve data across container restarts

### Development Environment Access

Once running, the development environment provides:

- **Code Access**: Local codebase mounted at `/code`
- **Database Connections**: Direct access to MongoDB (27017), Milvus (19530), Neo4j (7474/7687)
- **Python Environment**: Pre-configured with llmware dependencies
- **Git Integration**: GitHub CLI for repository operations
- **Extension Support**: Python development tools and formatters

**Sources:** [devcontainer/devcontainer.json:27-38]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/configs/test_account_overrides.py](tests/configs/test_account_overrides.py)
- [tests/configs/test_path_overrides.py](tests/configs/test_path_overrides.py)
- [tests/embeddings/test_all_embedding_dbs.py](tests/embeddings/test_all_embedding_dbs.py)
- [tests/embeddings/test_embedding_model_load.py](tests/embeddings/test_embedding_model_load.py)
- [tests/embeddings/test_install_embeddings.py](tests/embeddings/test_install_embeddings.py)
- [tests/library/test_library.py](tests/library/test_library.py)
- [tests/run-tests.py](tests/run-tests.py)

</details>



This document covers the testing framework and test suite organization for the llmware codebase. The testing system provides comprehensive coverage of core components, database integrations, configuration options, and example workflows.

For information about development environment setup, see [Development Environment](#9.1). For contribution guidelines and code standards, see [Contributing](#9.3).

## Test Architecture Overview

The llmware test suite is built around pytest and follows a modular organization that mirrors the main codebase structure. The testing system includes automated environment setup, database integration testing, and comprehensive component validation.

```mermaid
graph TD
    subgraph "Test Execution Flow"
        RunTests["RunTests Class<br/>run-tests.py"] --> UpdateInstall["update_llmware_install()<br/>Reinstall from Source"]
        UpdateInstall --> CleanEnv["clean_the_environment()<br/>Reset Databases"]
        CleanEnv --> PytestMain["pytest.main()<br/>Execute Test Suite"]
    end
    
    subgraph "Environment Cleanup"
        CleanEnv --> RemoveFolders["remove_folder()<br/>~/llmware_data*"]
        CleanEnv --> ResetMongo["MongoDBManager<br/>Drop 'llmware' DB"]
        CleanEnv --> ResetMilvus["pymilvus.utility<br/>Drop All Collections"]
    end
    
    subgraph "Test Categories"
        PytestMain --> LibraryTests["tests/library/<br/>Core Library Functions"]
        PytestMain --> EmbeddingTests["tests/embeddings/<br/>Vector DB Integration"]
        PytestMain --> ConfigTests["tests/configs/<br/>Configuration Testing"]
        PytestMain --> ModelTests["tests/models/<br/>Model Loading"]
    end
    
    subgraph "Test Utilities"
        UtilsLogger["utils.Logger<br/>Test Logging"]
        SetupSample["Setup.load_sample_files()<br/>Test Data"]
        LibraryTests --> SetupSample
        EmbeddingTests --> SetupSample
    end
```

Sources: [tests/run-tests.py:1-103](), [tests/README.md:1-64]()

## Test Runner System

The main test execution is handled by the `RunTests` class in `run-tests.py`, which provides a complete test environment lifecycle management system.

### Core Test Runner Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `RunTests` | Main test orchestration | `update_llmware_install()`, `clean_the_environment()` |
| `utils.Logger` | Test execution logging | Standard logging interface |
| Environment cleanup | Database reset and file cleanup | `remove_folder()`, MongoDB/Milvus reset |

The test runner ensures a clean environment before each test execution by:

1. **Uninstalling and reinstalling llmware** from the current source
2. **Removing data directories** including `~/llmware_data` and `~/llmware_data_custom`
3. **Resetting databases** by dropping MongoDB collections and Milvus indexes
4. **Executing pytest** with passed command-line arguments

```mermaid
sequenceDiagram
    participant User
    participant RunTests
    participant Environment
    participant Databases
    participant Pytest
    
    User->>RunTests: "python run-tests.py [args]"
    RunTests->>Environment: "pip uninstall llmware -y"
    RunTests->>Environment: "pip install ."
    RunTests->>Environment: "remove ~/llmware_data*"
    RunTests->>Databases: "MongoDBManager.drop_database('llmware')"
    RunTests->>Databases: "Milvus utility.drop_collection(all)"
    RunTests->>Pytest: "pytest.main(sys.argv[1:])"
    Pytest-->>User: "Test Results"
```

Sources: [tests/run-tests.py:11-103](), [tests/README.md:21-36]()

## Test Organization Structure

The test suite is organized into functional categories that correspond to the main llmware components:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TestsRoot["tests/"] --> LibraryDir["library/<br/>Core Library Testing"]
        TestsRoot --> EmbeddingsDir["embeddings/<br/>Vector DB Integration"]
        TestsRoot --> ConfigsDir["configs/<br/>Configuration Testing"]
        TestsRoot --> ModelsDir["models/<br/>Model Loading"]
        TestsRoot --> RunTestsPy["run-tests.py<br/>Main Test Runner"]
        TestsRoot --> README["README.md<br/>Test Documentation"]
    end
    
    subgraph "Library Tests"
        LibraryDir --> TestLibrary["test_library.py<br/>Library.create_new_library()"]
        LibraryDir --> TestCatalog["LibraryCatalog.all_library_cards()"]
    end
    
    subgraph "Embedding Tests"
        EmbeddingsDir --> TestAllDbs["test_all_embedding_dbs.py<br/>Multiple Vector DBs"]
        EmbeddingsDir --> TestModelLoad["test_embedding_model_load.py<br/>ModelCatalog Loading"]
        EmbeddingsDir --> TestInstall["test_install_embeddings.py<br/>Embedding Installation"]
        EmbeddingsDir --> UtilsPy["utils.py<br/>qdrant_installed()"]
    end
    
    subgraph "Config Tests"
        ConfigsDir --> TestPaths["test_path_overrides.py<br/>LLMWareConfig Paths"]
        ConfigsDir --> TestAccounts["test_account_overrides.py<br/>Custom Accounts"]
    end
```

Sources: [tests/library/test_library.py:1-57](), [tests/embeddings/test_all_embedding_dbs.py:1-121](), [tests/configs/test_path_overrides.py:1-65]()

## Database Integration Testing

The embedding tests provide comprehensive coverage of vector database integrations using a standardized testing pattern.

### Vector Database Test Coverage

The `test_all_embedding_dbs.py` module tests multiple vector databases using the `generic_embedding_and_query` function:

| Database | Test Function | Configuration |
|----------|---------------|---------------|
| Milvus | `test_milvus_embedding_and_query()` | Default configuration |
| Neo4j | `test_neo4j_embedding_and_query()` | Graph database mode |
| ChromaDB | `test_chromadb_embedding_and_query()` | No-install option |
| FAISS | `test_faiss_embedding_and_query()` | CPU-only vectors |
| LanceDB | `test_lancedb_embedding_and_query()` | Columnar storage |
| Qdrant | `test_qdrant_embedding_and_query()` | Conditional (if installed) |

```mermaid
flowchart TD
    subgraph "Generic Test Pattern"
        GenericTest["generic_embedding_and_query()<br/>Common Test Logic"] --> LoadModel["ModelCatalog.load_model()<br/>'mini-lm-sbert'"]
        LoadModel --> CreateEmbed["EmbeddingHandler.create_new_embedding()<br/>doc_ids=[1,2,3,4,5]"]
        CreateEmbed --> QueryTest["Query.semantic_query()<br/>'pact', result_count=5"]
        QueryTest --> CleanupEmbed["embedding_handler.delete_index()"]
    end
    
    subgraph "Database-Specific Tests"
        MilvusTest["test_milvus_embedding_and_query()"] --> GenericTest
        Neo4jTest["test_neo4j_embedding_and_query()"] --> GenericTest
        ChromaTest["test_chromadb_embedding_and_query()"] --> GenericTest
        FaissTest["test_faiss_embedding_and_query()"] --> GenericTest
        LanceTest["test_lancedb_embedding_and_query()"] --> GenericTest
        QdrantTest["test_qdrant_embedding_and_query()"] --> GenericTest
    end
    
    subgraph "Test Setup"
        SetupFiles["Setup.load_sample_files()<br/>SmallLibrary"] --> CreateLib["Library.create_new_library()"]
        CreateLib --> AddFiles["library.add_files()"]
        AddFiles --> MilvusTest
        AddFiles --> Neo4jTest
        AddFiles --> ChromaTest
    end
```

Sources: [tests/embeddings/test_all_embedding_dbs.py:107-121](), [tests/embeddings/test_all_embedding_dbs.py:28-86]()

## Configuration Testing Patterns

The configuration tests validate the flexibility of llmware's setup options, including custom paths and account management.

### Path Override Testing

The `test_path_overrides.py` module tests the `LLMWareConfig` system's ability to handle custom data locations:

```mermaid
graph TD
    subgraph "Standard Account Setup"
        StandardTest["test_standard_account_setup()"] --> DefaultPaths["Default ~/llmware_data paths"]
        DefaultPaths --> CreateStdLib["Library.create_new_library()"]
        CreateStdLib --> QueryStd["Query.text_query('base salary')"]
    end
    
    subgraph "Custom Location Setup"
        CustomTest["test_setup_custom_location()"] --> SetHome["LLMWareConfig.set_home()<br/>llmware_data_custom"]
        SetHome --> SetPath["LLMWareConfig.set_llmware_path_name()<br/>aibloks_data"]
        SetPath --> SetupWorkspace["LLMWareConfig.setup_llmware_workspace()"]
        SetupWorkspace --> CreateCustomLib["Library.create_new_library()"]
        CreateCustomLib --> ValidatePaths["Assert custom paths in library.library_main_path"]
    end
    
    subgraph "Account Override Testing"
        AccountTest["test_setup_custom_account()"] --> CustomAccount["account_name='custom_account123'"]
        CustomAccount --> CreateAcctLib["Library.create_new_library()<br/>with account_name"]
        CreateAcctLib --> GenKG["library.generate_knowledge_graph()"]
        GenKG --> ValidateAccount["Assert account_name in library.library_main_path"]
    end
```

Sources: [tests/configs/test_path_overrides.py:17-63](), [tests/configs/test_account_overrides.py:17-41]()

## Test Execution Patterns

### Running All Tests

The complete test suite execution includes environment reset and comprehensive testing:

```bash
python3 ./run-tests.py
```

**Warning**: This command performs destructive cleanup operations including:
- Complete removal of `$HOME/llmware_data`
- Dropping all MongoDB collections in the 'llmware' database
- Dropping all Milvus collections
- Model file downloads (multiple GBs)

### Running Specific Test Categories

For targeted testing, specify individual test directories or files:

```bash
python3 ./run-tests.py library
python3 ./run-tests.py models/test_all_generative_models.py
python3 ./run-tests.py library -s  # Include printed output
```

### Test Dependencies and Prerequisites

| Requirement | Purpose | Installation |
|-------------|---------|--------------|
| `pytest` | Test framework | `pip install pytest` |
| `tabulate` | Output formatting | `pip install tabulate` |
| Database services | Integration testing | MongoDB, Milvus running |
| API keys | Cloud model testing | Environment variables or `~/set-env.sh` |

Sources: [tests/README.md:3-19](), [tests/README.md:38-63]()

## Component Testing Examples

### Library Component Testing

The `test_library.py` demonstrates core library lifecycle testing:

```mermaid
sequenceDiagram
    participant Test as "test_core_library_functions()"
    participant Library
    participant LibraryCatalog
    participant Files as "File System"
    
    Test->>Library: "create_new_library('LibraryABC')"
    Test->>LibraryCatalog: "all_library_cards()"
    LibraryCatalog-->>Test: "library_name list"
    Test->>Library: "add_files(SmallLibrary)"
    Test->>Library: "export_library_to_jsonl_file()"
    Library-->>Files: "JSON export file"
    Test->>Library: "export_library_to_txt_file()"
    Library-->>Files: "Text export file"
    Test->>Library: "delete_library(confirm_delete=True)"
    Test->>LibraryCatalog: "all_library_cards()"
    LibraryCatalog-->>Test: "library_name list (excluding deleted)"
```

### Embedding Model Testing

The `test_embedding_model_load.py` validates model loading and vector generation:

```mermaid
graph TD
    subgraph "Embedding Model Test Flow"
        GetModels["ModelCatalog.list_embedding_models()"] --> FilterHF["Filter HFEmbeddingModel family"]
        FilterHF --> LoadModel["ModelCatalog.load_model()"]
        LoadModel --> TestEmbed["model.embedding(test_text)"]
        TestEmbed --> ValidateShape["Assert vector.shape[0] == embedding_dims"]
    end
    
    subgraph "Test Validation"
        ValidateShape --> CheckNotNone["Assert embedding_vector is not None"]
        CheckNotNone --> CheckDims["Assert dimensions match model_card"]
    end
```

Sources: [tests/library/test_library.py:16-55](), [tests/embeddings/test_embedding_model_load.py:8-31](), [tests/embeddings/test_install_embeddings.py:43-108]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)

</details>



This document provides technical guidelines for contributing code, documentation, and other improvements to the llmware codebase. It covers the development workflow, code organization, testing requirements, and submission process for contributors.

For general project information and community guidelines, see the main repository documentation. For development environment setup, see [Development Environment](#9.1). For information about running the test suite, see [Testing](#9.2).

## Development Workflow

The llmware project follows the standard fork-and-pull Git workflow with specific requirements for code quality and testing.

### Fork and Branch Setup

```mermaid
flowchart TD
    Fork["Fork llmware-ai/llmware"] --> Clone["git clone git@github.com:username/llmware.git"]
    Clone --> Remote["git remote add upstream git@github.com:llmware-ai/llmware.git"]
    Remote --> Sync["git fetch upstream"]
    Sync --> Branch["git checkout upstream/main -b feature-branch"]
    Branch --> Develop["Make changes"]
    Develop --> Test["Run test suite: ./run-tests.py -s"]
    Test --> Commit["git commit -m 'descriptive message'"]
    Commit --> Push["git push origin feature-branch"]
    Push --> PR["Submit Pull Request"]
    
    Test -->|"Tests fail"| Debug["Debug and fix issues"]
    Debug --> Test
```

The core workflow requires maintaining synchronization with the upstream repository and ensuring all tests pass before submission.

Sources: [docs/contributing/contributing.md:69-86]()

### Repository Structure for Contributors

```mermaid
graph TB
    subgraph "Core Modules (/llmware/)"
        Library["library.py<br/>LibraryCatalog, Library classes"]
        Models["models.py<br/>ModelCatalog, model registrations"]
        Embeddings["embeddings.py<br/>EmbeddingHandler, vector stores"]
        Prompts["prompts.py<br/>Prompt class, context integration"]
        Agents["agents.py<br/>LLMfx, agent orchestration"]
        Configs["configs.py<br/>LLMWareConfig, database settings"]
    end
    
    subgraph "Database Integrations (/llmware/resources/)"
        TextDBs["Text Collection DBs<br/>MongoDB, PostgreSQL, SQLite"]
        VectorDBs["Vector Databases<br/>Milvus, ChromaDB, FAISS, etc."]
    end
    
    subgraph "Parsing Components (/llmware/)"
        Parsers["parsers.py<br/>PDF, Office, text extraction"]
        NativeLibs["/lib/<br/>Platform-specific binaries"]
    end
    
    subgraph "Examples and Tests"
        FastStart["/fast_start/<br/>No-install examples"]
        Examples["/examples/<br/>Use case demonstrations"]
        TestSuite["/tests/<br/>Automated test coverage"]
    end
    
    subgraph "Documentation (/docs/)"
        Jekyll["Jekyll-based documentation"]
        Contributing["Contributing guidelines"]
        APIRef["API reference materials"]
    end
    
    Library --> TextDBs
    Embeddings --> VectorDBs
    Models --> Parsers
    Library --> Parsers
    
    style Library fill:#e1f5fe
    style Models fill:#fff3e0
    style Embeddings fill:#e8f5e8
    style Agents fill:#f3e5f5
```

This diagram shows the key areas where contributors typically make changes, with specific file paths and class names for easy navigation.

Sources: [docs/contributing/code.md:14-290](), [llmware module structure from diagrams]()

## Contribution Types and Standards

### Code Contributions

The most common code contribution areas include:

| Contribution Area | Primary Files | Key Classes/Functions |
|-------------------|---------------|----------------------|
| New text databases | `llmware/resources/` | Database connector classes |
| New vector databases | `llmware/resources/` | Vector store implementations |
| Model integrations | `llmware/models.py` | `ModelCatalog.register_*_model` methods |
| Document parsers | `llmware/parsers.py` | Parser utility functions |
| Agent tools | `llmware/agents.py` | `LLMfx` tool implementations |
| Examples | `/examples/`, `/fast_start/` | Demonstration scripts |

### Coding Standards

#### Docstring Requirements

All code contributions must follow numpy-style docstrings as specified in the project standards:

```python
def example_function(param1, param2):
    """
    Brief description of the function.
    
    Parameters
    ----------
    param1 : str
        Description of param1
    param2 : int
        Description of param2
        
    Returns
    -------
    bool
        Description of return value
        
    Examples
    --------
    >>> example_function("test", 42)
    True
    """
```

The project follows the numpy docstring convention with specific attention to parameter types and comprehensive examples.

Sources: [docs/contributing/documentation.md:21-27]()

#### Git Commit Standards

Commits should be descriptive and reference relevant issues:

```bash
git commit -m "Add ChromaDB vector store integration

- Implement ChromaDBVectorStore class
- Add connection pooling and batch operations  
- Include comprehensive test coverage
- Fixes #123"
```

Sources: [docs/contributing/contributing.md:77]()

## Testing Requirements

### Test Suite Execution

Before submitting any pull request, contributors must run the complete test suite:

```bash
cd tests/
./run-tests.py -s
```

The test suite validates core functionality across different database backends and model configurations. All tests must pass before code review.

### Test Coverage Areas

Contributors should add tests for new functionality in the following areas:

- **Database integrations**: Connection, CRUD operations, error handling
- **Model registrations**: Loading, inference, error cases  
- **Document parsing**: Format support, edge cases, performance
- **Agent workflows**: Tool integration, multi-step processes

Sources: [docs/contributing/contributing.md:76](), [tests/ directory structure]()

## Pull Request Process

### Pre-submission Checklist

Before submitting a pull request, ensure:

1. **Fork synchronization**: `git fetch upstream && git rebase upstream/main`
2. **Test execution**: All tests pass with `./run-tests.py -s`
3. **Documentation updates**: Docstrings added/updated for new code
4. **Example validation**: Related examples still function correctly
5. **Dependency check**: No new unintended dependencies introduced

### Review Process

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub
    participant Maintainers
    participant CI
    
    Contributor->>GitHub: Submit Pull Request
    GitHub->>CI: Trigger automated tests
    CI-->>GitHub: Test results
    GitHub->>Maintainers: Review request
    Maintainers->>Contributor: Code review feedback
    Contributor->>GitHub: Address feedback
    Maintainers->>GitHub: Approve and merge
```

Pull requests undergo automated testing and manual code review focusing on:

- Code quality and adherence to project standards
- Test coverage for new functionality  
- Documentation completeness
- Integration with existing systems
- Performance implications

Sources: [docs/contributing/contributing.md:78]()

## Documentation Contributions

### Documentation Structure

The project maintains two types of documentation:

1. **In-code docstrings**: Embedded API documentation using numpy style
2. **Jekyll documentation**: User-facing guides in `/docs/` directory

### Local Documentation Development

For documentation changes, contributors should set up local Jekyll development:

```bash
cd docs/
bundle install
bundle exec jekyll server --livereload --verbose
```

This enables real-time preview of documentation changes at `http://127.0.0.1:4000/`.

**Important**: Never commit files from the `_site/` directory as these are auto-generated.

Sources: [docs/contributing/documentation.md:36-57]()

## Security Considerations

### Security Vulnerability Reporting

Security issues require special handling and should **not** be reported through public GitHub issues or pull requests.

For security vulnerabilities, follow the process outlined in the project's Security.md file rather than the standard contribution workflow.

### Code Security Guidelines

When contributing code that handles:
- File system operations
- Network requests  
- Database connections
- Model loading from external sources

Ensure proper input validation, error handling, and security best practices are implemented.

Sources: [docs/contributing/contributing.md:63-65]()

## Community Resources

### Getting Help

- **Discord Channel**: Technical support and community discussions
- **GitHub Discussions**: Feature requests and general questions  
- **GitHub Issues**: Bug reports and enhancement requests (use appropriate labels)

### Contribution Recognition

The project maintains contributor recognition and welcomes various forms of participation including code, documentation, examples, testing, and community support.

Sources: [docs/contributing/contributing.md:88-94](), [docs/index.md:112-139]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SLIM-Agents/using-slim-q-gen.py](examples/SLIM-Agents/using-slim-q-gen.py)
- [examples/SLIM-Agents/using-slim-qa-gen.py](examples/SLIM-Agents/using-slim-qa-gen.py)
- [llmware/agents.py](llmware/agents.py)
- [llmware/configs.py](llmware/configs.py)
- [llmware/embeddings.py](llmware/embeddings.py)
- [llmware/exceptions.py](llmware/exceptions.py)
- [llmware/library.py](llmware/library.py)
- [llmware/model_configs.py](llmware/model_configs.py)
- [llmware/models.py](llmware/models.py)
- [llmware/parsers.py](llmware/parsers.py)
- [llmware/prompts.py](llmware/prompts.py)
- [llmware/requirements.txt](llmware/requirements.txt)
- [llmware/resources.py](llmware/resources.py)
- [llmware/retrieval.py](llmware/retrieval.py)
- [llmware/util.py](llmware/util.py)
- [setup.py](setup.py)

</details>



This document provides technical reference documentation for the core classes, methods, and interfaces in the llmware framework. It covers the primary public APIs used for model management, document processing, retrieval, agent workflows, and system configuration.

For getting started guides and examples, see [Getting Started](#6). For architectural concepts, see [Core Architecture](#2).

## API Architecture Overview

The llmware framework exposes its functionality through several main API classes that work together to provide RAG and agent capabilities.

### Primary API Classes

```mermaid
graph TB
    subgraph "Model Management"
        ModelCatalog["ModelCatalog<br/>models.py:489"]
        ModelClasses["Model Classes<br/>HFGenerativeModel<br/>GGUFGenerativeModel<br/>OpenAIGenModel"]
    end
    
    subgraph "Document Processing"
        Library["Library<br/>library.py:41"]
        Parser["Parser<br/>parsers.py:63"]
        LibraryCatalog["LibraryCatalog<br/>library.py:1068"]
    end
    
    subgraph "Storage & Retrieval"
        EmbeddingHandler["EmbeddingHandler<br/>embeddings.py:84"]
        Query["Query<br/>retrieval.py:45"]
        CollectionRetrieval["CollectionRetrieval<br/>resources.py:73"]
        CollectionWriter["CollectionWriter<br/>resources.py:197"]
    end
    
    subgraph "Inference & Workflows"
        Prompt["Prompt<br/>prompts.py:46"]
        LLMfx["LLMfx<br/>agents.py:45"]
        SQLTables["SQLTables<br/>agents.py:1645"]
    end
    
    subgraph "Configuration"
        LLMWareConfig["LLMWareConfig<br/>configs.py:66"]
        DatabaseConfigs["MongoConfig<br/>PostgresConfig<br/>SQLiteConfig"]
    end
    
    ModelCatalog --> ModelClasses
    Library --> Parser
    Library --> EmbeddingHandler
    Library --> CollectionWriter
    Query --> CollectionRetrieval
    Query --> EmbeddingHandler
    Prompt --> ModelCatalog
    Prompt --> Query
    LLMfx --> ModelCatalog
    
    LLMWareConfig --> DatabaseConfigs
```

Sources: [llmware/models.py:489-1600](), [llmware/library.py:41-280](), [llmware/embeddings.py:84-201](), [llmware/retrieval.py:45-117](), [llmware/prompts.py:46-104](), [llmware/agents.py:45-72](), [llmware/configs.py:66-448]()

## Model Management APIs

### ModelCatalog

The `ModelCatalog` class provides the central interface for discovering, registering, and loading all model types in llmware.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `load_model(model_name, api_key=None, **kwargs)` | Load any registered model by name | [models.py:1032-1108]() |
| `list_all_models()` | Get all available models | [models.py:1022-1030]() |
| `register_new_hf_generative_model()` | Register HuggingFace models | [models.py:712-753]() |
| `register_gguf_model()` | Register GGUF format models | [models.py:780-817]() |
| `register_ollama_model()` | Register Ollama models | [models.py:856-894]() |

#### Example Usage

```python
# Load a BLING model for RAG
model_catalog = ModelCatalog()
model = model_catalog.load_model("bling-phi-3-gguf")

# Register a custom HuggingFace model
model_catalog.register_new_hf_generative_model(
    hf_model_name="microsoft/phi-2",
    llmware_lookup_name="my-phi-2"
)
```

Sources: [llmware/models.py:489-894]()

### Model Classes

llmware supports multiple model execution backends through a unified interface:

```mermaid
graph TB
    ModelCatalog["ModelCatalog"] --> ModelSelection{Model Family}
    
    ModelSelection --> HFGenerativeModel["HFGenerativeModel<br/>HuggingFace Transformers"]
    ModelSelection --> GGUFGenerativeModel["GGUFGenerativeModel<br/>llama.cpp backend"]
    ModelSelection --> ONNXGenerativeModel["ONNXGenerativeModel<br/>ONNX Runtime"]
    ModelSelection --> OVGenerativeModel["OVGenerativeModel<br/>OpenVINO"]
    ModelSelection --> OpenAIGenModel["OpenAIGenModel<br/>OpenAI API"]
    ModelSelection --> ClaudeModel["ClaudeModel<br/>Anthropic API"]
    ModelSelection --> HFEmbeddingModel["HFEmbeddingModel<br/>Sentence Transformers"]
    
    subgraph "Common Interface"
        CommonMethods["inference(text, add_context='', max_tokens=100)<br/>function_call(text, params=[])<br/>embedding(text_list)"]
    end
    
    HFGenerativeModel --> CommonMethods
    GGUFGenerativeModel --> CommonMethods
    OpenAIGenModel --> CommonMethods
    HFEmbeddingModel --> CommonMethods
```

Sources: [llmware/models.py:2500-4000](), [llmware/model_configs.py:80-100]()

## Document Processing APIs

### Library

The `Library` class manages document collections and serves as the primary interface for ingesting and organizing content.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `create_new_library(library_name, account_name="llmware")` | Create a new document library | [library.py:112-230]() |
| `add_files(input_folder_path=None, **kwargs)` | Ingest documents from folder | [library.py:546-670]() |
| `add_file(file_path)` | Ingest single document | [library.py:522-544]() |
| `install_new_embedding(embedding_model, vector_db, **kwargs)` | Create vector embeddings | [library.py:720-765]() |
| `get_library_card()` | Get library metadata and stats | [library.py:280-312]() |

#### Document Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant CollectionWriter
    participant EmbeddingHandler
    participant VectorDB
    
    User->>Library: add_files(input_folder_path)
    Library->>Parser: ingest(input_folder_path)
    
    loop For each document
        Parser->>Parser: parse_pdf/parse_office/parse_text
        Parser->>CollectionWriter: write_new_record(text_chunk)
    end
    
    User->>Library: install_new_embedding(model, vector_db)
    Library->>EmbeddingHandler: create_new_embedding()
    
    loop For each text chunk
        EmbeddingHandler->>VectorDB: insert embedding vector
    end
```

Sources: [llmware/library.py:112-765](), [llmware/parsers.py:63-407]()

### Parser

The `Parser` class handles conversion of documents into indexed text chunks.

#### Supported File Types

| Format | Parser Method | File Reference |
|--------|---------------|----------------|
| PDF | `parse_pdf()` | [parsers.py:1100-1200]() |
| Office (DOCX, PPTX, XLSX) | `parse_office()` | [parsers.py:1000-1100]() |
| Text, CSV, HTML, MD | `parse_text()` | [parsers.py:1200-1400]() |
| Images (OCR) | `parse_image()` | [parsers.py:1600-1700]() |
| Audio | `parse_voice()` | [parsers.py:1800-1900]() |

Sources: [llmware/parsers.py:63-1900]()

## Search and Retrieval APIs

### Query

The `Query` class provides both text and semantic search capabilities against library collections.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `text_query(query, result_count=20, **kwargs)` | Full-text search | [retrieval.py:200-250]() |
| `semantic_query(query, result_count=10, **kwargs)` | Vector similarity search | [retrieval.py:300-350]() |
| `hybrid_query(query, text_weight=0.5, semantic_weight=0.5)` | Combined text + semantic | [retrieval.py:400-450]() |
| `query_by_key(key, value)` | Filter by metadata fields | [retrieval.py:500-550]() |

#### Query Processing Flow

```mermaid
graph LR
    UserQuery["User Query"] --> QueryType{Query Type}
    
    QueryType -->|text_query| TextSearch["text_search<br/>CollectionRetrieval"]
    QueryType -->|semantic_query| VectorSearch["search_index<br/>EmbeddingHandler"]
    QueryType -->|hybrid_query| HybridLogic["Combine Results"]
    
    TextSearch --> TextDB[("Text Collection DB<br/>MongoDB/Postgres/SQLite")]
    VectorSearch --> EmbeddingModel["Embedding Model<br/>encode query"]
    EmbeddingModel --> VectorDB[("Vector DB<br/>Milvus/ChromaDB/FAISS")]
    
    TextDB --> Results["Query Results"]
    VectorDB --> Results
    HybridLogic --> Results
    
    Results --> RankedOutput["Ranked Documents<br/>with metadata + scores"]
```

Sources: [llmware/retrieval.py:200-550](), [llmware/embeddings.py:135-147]()

### EmbeddingHandler

The `EmbeddingHandler` class manages vector database operations and embedding creation.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `create_new_embedding(embedding_db, model, doc_ids=None)` | Generate embeddings for library | [embeddings.py:110-133]() |
| `search_index(query_vector, embedding_db, model)` | Vector similarity search | [embeddings.py:135-147]() |
| `delete_index(embedding_db, model_name)` | Remove embedding index | [embeddings.py:149-159]() |

Sources: [llmware/embeddings.py:84-201]()

## Inference and Workflow APIs

### Prompt

The `Prompt` class manages LLM inference workflows and conversation state.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `load_model(model_name, api_key=None, **kwargs)` | Load model for inference | [prompts.py:290-320]() |
| `add_source_query_results(query_results)` | Add retrieved context | [prompts.py:330-370]() |
| `prompt_with_source(prompt, prompt_name="default")` | RAG inference with context | [prompts.py:400-450]() |
| `prompt_main(prompt, context="", prompt_name="default")` | Basic inference | [prompts.py:500-550]() |

#### RAG Workflow Pattern

```mermaid
sequenceDiagram
    participant User
    participant Prompt
    participant Query
    participant ModelCatalog
    participant LLMModel
    
    User->>Prompt: Prompt(library=my_library)
    User->>Prompt: load_model("bling-phi-3-gguf")
    Prompt->>ModelCatalog: load_model("bling-phi-3-gguf")
    ModelCatalog-->>Prompt: model instance
    
    User->>Prompt: add_source_query_results(query_results)
    User->>Prompt: prompt_with_source("What is the revenue?")
    
    Prompt->>Prompt: _prep_prompt_and_context()
    Prompt->>LLMModel: inference(combined_prompt, max_tokens=200)
    LLMModel-->>Prompt: llm_response
    Prompt-->>User: formatted response + sources
```

Sources: [llmware/prompts.py:46-550]()

### LLMfx (Agent Framework)

The `LLMfx` class orchestrates multi-step workflows using SLIM (Structured Language Instruction Model) function-calling models.

#### Core Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `load_work(document_list)` | Load documents for processing | [agents.py:260-290]() |
| `load_tool(tool_name)` | Load SLIM model tool | [agents.py:350-400]() |
| `exec_function_call(text, function, params)` | Execute function call | [agents.py:1200-1300]() |
| Tool methods: `sentiment()`, `ner()`, `topics()`, `extract()` | Specific analysis functions | [agents.py:450-900]() |

#### Available SLIM Tools

| Tool | Model Name | Purpose | File Reference |
|------|------------|---------|----------------|
| `sentiment()` | slim-sentiment-tool | Sentiment classification | [agents.py:450-500]() |
| `ner()` | slim-ner-tool | Named entity recognition | [agents.py:500-550]() |
| `topics()` | slim-topics-tool | Topic classification | [agents.py:550-600]() |
| `extract()` | slim-extract-tool | Key information extraction | [agents.py:600-650]() |
| `boolean()` | slim-boolean-tool | Yes/no questions | [agents.py:650-700]() |
| `sql()` | slim-sql-tool | SQL query generation | [agents.py:700-750]() |

Sources: [llmware/agents.py:45-1300](), [llmware/models.py:120-145]()

## Configuration APIs

### LLMWareConfig

The `LLMWareConfig` class manages global framework configuration including database connections and file paths.

#### Core Configuration Methods

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `set_active_db(db_name)` | Set text collection database | [configs.py:215-222]() |
| `set_vector_db(vector_db_name)` | Set vector database | [configs.py:232-239]() |
| `get_llmware_path()` | Get base data directory | [configs.py:158-160]() |
| `setup_llmware_workspace()` | Initialize directory structure | [configs.py:271-322]() |

#### Database Configuration Classes

```mermaid
graph TB
    LLMWareConfig["LLMWareConfig<br/>configs.py:66"] --> DatabaseSelection{Database Type}
    
    DatabaseSelection -->|collection_db| TextDBs["Text Collection DBs"]
    DatabaseSelection -->|vector_db| VectorDBs["Vector DBs"]
    
    TextDBs --> MongoConfig["MongoConfig<br/>configs.py:1028"]
    TextDBs --> PostgresConfig["PostgresConfig<br/>configs.py:792"]  
    TextDBs --> SQLiteConfig["SQLiteConfig<br/>configs.py:1200"]
    
    VectorDBs --> MilvusConfig["MilvusConfig<br/>configs.py:629"]
    VectorDBs --> ChromaDBConfig["ChromaDBConfig<br/>configs.py:1150"]
    VectorDBs --> PineconeConfig["PineconeConfig<br/>configs.py:1080"]
    
    subgraph "Configuration Methods"
        ConfigMethods["get_uri_string()<br/>get_config(key)<br/>set_config(key, value)"]
    end
    
    MongoConfig --> ConfigMethods
    PostgresConfig --> ConfigMethods
    SQLiteConfig --> ConfigMethods
```

Sources: [llmware/configs.py:66-1200]()

## API Integration Patterns

### Cross-Component Data Flow

This diagram shows how the major API classes interact in a typical RAG application:

```mermaid
graph TB
    subgraph "Setup Phase"
        S1["LLMWareConfig.setup_llmware_workspace()"]
        S2["Library.create_new_library('my_lib')"]
        S3["library.add_files('/documents/')"]
        S4["library.install_new_embedding('all-MiniLM-L6-v2', 'chromadb')"]
    end
    
    subgraph "Query Phase"
        Q1["Query(library=my_lib)"]
        Q2["query.semantic_query('user question')"]
        Q3["Prompt(library=my_lib)"]
        Q4["prompt.load_model('bling-phi-3-gguf')"]
        Q5["prompt.add_source_query_results(results)"]
        Q6["prompt.prompt_with_source('answer this')"]
    end
    
    subgraph "Agent Phase"
        A1["LLMfx()"]
        A2["agent.load_work(documents)"]
        A3["agent.load_tool('sentiment')"]
        A4["agent.sentiment()"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> Q1
    Q1 --> Q2
    Q2 --> Q3
    Q3 --> Q4
    Q4 --> Q5
    Q5 --> Q6
    Q6 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    
    style S1 fill:#f9f9f9
    style Q1 fill:#f0f8ff  
    style A1 fill:#fff5ee
```

Sources: [llmware/configs.py:271-322](), [llmware/library.py:112-765](), [llmware/retrieval.py:118-350](), [llmware/prompts.py:105-550](), [llmware/agents.py:73-400]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/community.md](docs/community/community.md)
- [docs/community/faq.md](docs/community/faq.md)
- [docs/community/join_our_community.md](docs/community/join_our_community.md)
- [docs/community/need_help.md](docs/community/need_help.md)
- [docs/community/troubleshooting.md](docs/community/troubleshooting.md)
- [docs/components/agent_inference_server.md](docs/components/agent_inference_server.md)
- [docs/components/agents.md](docs/components/agents.md)
- [docs/components/components.md](docs/components/components.md)
- [docs/components/data_stores.md](docs/components/data_stores.md)
- [docs/components/embedding_models.md](docs/components/embedding_models.md)
- [docs/components/library.md](docs/components/library.md)
- [docs/components/model_catalog.md](docs/components/model_catalog.md)
- [docs/examples/agents.md](docs/examples/agents.md)
- [docs/examples/datasets.md](docs/examples/datasets.md)
- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This page provides systematic guidance for diagnosing and resolving common issues encountered when using llmware. It covers installation problems, model configuration issues, database connectivity, performance optimization, and debugging strategies.

For general setup and installation guidance, see [Installation](#6.1). For specific model configuration details, see [Models](#4). For database configuration options, see [Storage Systems](#2.3).

## Common Issue Categories

llmware troubleshooting issues typically fall into several primary categories based on the system architecture:

```mermaid
flowchart TD
    UserIssue["User Reports Issue"]
    
    InstallCheck{"Installation<br/>Complete?"}
    ModelCheck{"Model Loading<br/>Correctly?"}
    DatabaseCheck{"Database<br/>Connected?"}
    PerformanceCheck{"Performance<br/>Acceptable?"}
    
    InstallIssues["Installation Issues<br/>- Pip package conflicts<br/>- Missing dependencies<br/>- Platform compatibility"]
    
    ModelIssues["Model Issues<br/>- GGUF loading failures<br/>- HuggingFace downloads<br/>- CUDA configuration<br/>- Memory limitations"]
    
    DatabaseIssues["Database Issues<br/>- Collection DB connection<br/>- Vector DB configuration<br/>- Permission errors<br/>- Path issues"]
    
    PerformanceIssues["Performance Issues<br/>- Slow inference<br/>- Memory usage<br/>- GPU utilization<br/>- Batch processing"]
    
    ConfigResolution["Configuration<br/>Resolution"]
    
    UserIssue --> InstallCheck
    InstallCheck -->|No| InstallIssues
    InstallCheck -->|Yes| ModelCheck
    ModelCheck -->|No| ModelIssues
    ModelCheck -->|Yes| DatabaseCheck
    DatabaseCheck -->|No| DatabaseIssues
    DatabaseCheck -->|Yes| PerformanceCheck
    PerformanceCheck -->|No| PerformanceIssues
    
    InstallIssues --> ConfigResolution
    ModelIssues --> ConfigResolution
    DatabaseIssues --> ConfigResolution
    PerformanceIssues --> ConfigResolution
```

Sources: [docs/community/troubleshooting.md:1-167](), [wheel_archives/README.md:1-108]()

## Installation and Dependencies

### Package Installation Issues

| Issue Type | Symptoms | Resolution |
|------------|----------|------------|
| **Python Version Incompatibility** | Dependency constraint errors during pip install | Use Python 3.9-3.11; Python 3.12 requires llmware>=0.2.12 |
| **Dependency Conflicts** | Version constraint failures | Install in clean virtual environment; check specific dependency versions |
| **Platform Unsupported** | Parser module not found | Verify platform support; check `/lib` folder for platform-specific binaries |

The core dependency management follows this structure:

```mermaid
graph TB
    PipInstall["pip3 install llmware"]
    CoreDeps["Core Dependencies<br/>- numpy<br/>- huggingface_hub<br/>- tokenizers<br/>- boto3<br/>- colorama"]
    ExtrasDeps["Extras Dependencies<br/>- transformers<br/>- torch<br/>- openai<br/>- chromadb<br/>- pymilvus"]
    
    OptionalInstall["pip3 install 'llmware[full]'"]
    
    PipInstall --> CoreDeps
    OptionalInstall --> CoreDeps
    OptionalInstall --> ExtrasDeps
    
    CoreDeps --> BasicFunctionality["Basic Library Operations<br/>- Document parsing<br/>- GGUF models<br/>- SQLite database"]
    
    ExtrasDeps --> AdvancedFeatures["Advanced Features<br/>- HuggingFace models<br/>- Vector databases<br/>- API models"]
```

Sources: [wheel_archives/README.md:24-50](), [docs/community/troubleshooting.md:13-18]()

### Parser Module Issues

Parser module errors typically indicate platform or library path problems:

```python
# Check platform support
from llmware.configs import LLMWareConfig
supported_platforms = LLMWareConfig().get_supported_platforms()

# Verify lib folder structure
import os
lib_path = os.path.join(os.path.dirname(llmware.__file__), "lib")
```

**Common fixes:**
- Ensure `/lib` folder copied when cloning repository
- Verify platform-specific binaries present
- Check file permissions on library binaries

Sources: [docs/community/troubleshooting.md:20-24]()

## Model Configuration Issues

### GGUF Model Troubleshooting

GGUF model issues involve the `GGUFConfigs` class and platform-specific libraries:

```mermaid
flowchart TD
    LoadGGUF["Load GGUF Model"]
    CheckPlatform{"Platform<br/>Supported?"}
    CheckCUDA{"CUDA<br/>Available?"}
    CheckDrivers{"CUDA Drivers<br/>Version >= 12.1?"}
    
    PlatformError["Platform Error<br/>- Unsupported OS<br/>- Missing binaries"]
    CUDAError["CUDA Error<br/>- Drivers not found<br/>- Version mismatch"]
    FallbackCPU["Fallback to CPU"]
    SuccessGPU["GPU Inference"]
    SuccessCPU["CPU Inference"]
    
    LoadGGUF --> CheckPlatform
    CheckPlatform -->|No| PlatformError
    CheckPlatform -->|Yes| CheckCUDA
    CheckCUDA -->|No| FallbackCPU
    CheckCUDA -->|Yes| CheckDrivers
    CheckDrivers -->|No| CUDAError
    CheckDrivers -->|Yes| SuccessGPU
    
    FallbackCPU --> SuccessCPU
    CUDAError --> FallbackCPU
```

**Configuration Options:**

```python
from llmware.gguf_configs import GGUFConfigs

# Force CPU usage
GGUFConfigs().set_config("use_gpu", False)

# Force GPU usage
GGUFConfigs().set_config("force_gpu", True)

# Custom library path
GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/llama_cpp")

# Check GPU availability
from llmware.models import ModelCatalog
gpu_status = ModelCatalog().gpu_available
```

Sources: [docs/community/troubleshooting.md:33-80](), [wheel_archives/README.md:66-90]()

### HuggingFace Model Issues

HuggingFace model problems typically involve the `HFGenerativeModel` class:

| Issue | Diagnostic | Solution |
|-------|------------|----------|
| **Model Not Found** | HTTP 404 during download | Verify model name in ModelCatalog |
| **PyTorch Compatibility** | Version mismatch errors | Use PyTorch 2.1; avoid 2.3 on Windows |
| **CUDA Not Detected** | `torch.cuda.is_available()` returns False | Install CUDA-enabled PyTorch |
| **Memory Issues** | OOM during model loading | Use quantized models or smaller variants |

```python
# Check PyTorch CUDA configuration
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")

# Install CUDA-enabled PyTorch
# pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

Sources: [docs/community/troubleshooting.md:26-32](), [wheel_archives/README.md:73-81]()

## Database and Storage Configuration

### Database Connection Flow

The database configuration follows this hierarchy through `LLMWareConfig`:

```mermaid
graph TD
    LLMWareConfig["LLMWareConfig"]
    
    CollectionDB["Collection Database<br/>set_active_db()"]
    VectorDB["Vector Database<br/>set_vector_db()"]
    
    SQLite["SQLite<br/>(Default)"]
    MongoDB["MongoDB<br/>(Production)"]
    Postgres["PostgreSQL<br/>(Enterprise)"]
    
    ChromaDB["ChromaDB<br/>(No-install)"]
    Milvus["Milvus<br/>(Production)"]
    PGVector["PG Vector<br/>(Postgres)"]
    FAISS["FAISS<br/>(Local)"]
    
    LLMWareConfig --> CollectionDB
    LLMWareConfig --> VectorDB
    
    CollectionDB --> SQLite
    CollectionDB --> MongoDB
    CollectionDB --> Postgres
    
    VectorDB --> ChromaDB
    VectorDB --> Milvus
    VectorDB --> PGVector
    VectorDB --> FAISS
```

**Common Configuration Patterns:**

```python
from llmware.configs import LLMWareConfig

# Fast start configuration (no external dependencies)
LLMWareConfig().set_active_db("sqlite")
LLMWareConfig().set_vector_db("chromadb")

# Production configuration
LLMWareConfig().set_active_db("mongo")
LLMWareConfig().set_vector_db("milvus")

# Single database configuration
LLMWareConfig().set_active_db("postgres")
LLMWareConfig().set_vector_db("postgres")
```

Sources: [docs/components/data_stores.md:14-35](), [docs/community/faq.md:58-78]()

### Library and Embedding Issues

The `Library` class manages both collection and vector database interactions:

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant CollectionDB
    participant EmbeddingHandler
    participant VectorDB
    
    User->>Library: "create_new_library()"
    Library->>CollectionDB: "Create collection"
    
    Note over User,VectorDB: Document Processing
    User->>Library: "add_files()"
    Library->>CollectionDB: "Insert text chunks"
    
    Note over User,VectorDB: Embedding Installation
    User->>Library: "install_new_embedding()"
    Library->>EmbeddingHandler: "Load embedding model"
    EmbeddingHandler->>VectorDB: "Store embeddings"
    
    Note over User,VectorDB: Error Scenarios
    CollectionDB-->>Library: "Connection Error"
    VectorDB-->>EmbeddingHandler: "Index Error"
    EmbeddingHandler-->>Library: "Model Error"
    Library-->>User: "Error Response"
```

**Debugging Database Issues:**

```python
from llmware.library import Library
from llmware.configs import LLMWareConfig

# Check active database configuration
print(f"Active DB: {LLMWareConfig().get_active_db()}")
print(f"Vector DB: {LLMWareConfig().get_vector_db()}")

# Test library creation
try:
    library = Library().create_new_library("test_library")
    print("Library creation successful")
except Exception as e:
    print(f"Library creation failed: {e}")

# Check embedding status
embedding_status = library.get_embedding_status()
print(f"Embedding status: {embedding_status}")
```

Sources: [docs/components/library.md:46-83](), [docs/community/faq.md:33-56]()

## Performance and Resource Issues

### Memory and Performance Optimization

Performance issues often relate to model size, batch processing, and resource allocation:

| Component | Memory Impact | Optimization Strategy |
|-----------|---------------|----------------------|
| **GGUF Models** | 1-8GB depending on quantization | Use Q4_K_M or Q2_K quantization |
| **HuggingFace Models** | 2-14GB for full precision | Use model.half() or quantized versions |
| **Vector Databases** | Proportional to embedding count | Use batch_size parameter |
| **Document Processing** | Depends on chunk_size | Optimize chunk_size and max_chunk_size |

```python
# Optimize library processing
library.add_files(
    input_folder_path="/path/to/docs",
    chunk_size=400,  # Smaller chunks for better memory usage
    max_chunk_size=800,
    smart_chunking=1
)

# Optimize embedding installation
library.install_new_embedding(
    embedding_model_name="mini-lm-sbert",  # Smaller model
    vector_db="chromadb",
    batch_size=100  # Smaller batches
)

# Set deterministic inference for testing
model = ModelCatalog().load_model("llmware/bling-tiny-llama-v0")
response = model.inference(
    prompt="test",
    temperature=0.0,
    sample=False
)
```

Sources: [docs/community/troubleshooting.md:83-88](), [docs/community/faq.md:181-191]()

## Agent and Function Calling Issues

### LLMfx Agent Troubleshooting

The `LLMfx` agent system has specific debugging approaches:

```mermaid
flowchart TD
    AgentStart["LLMfx Agent Start"]
    LoadWork["load_work()"]
    LoadTools["load_tool()"]
    ExecuteFunction["Execute Function"]
    
    ToolError{"Tool Loading<br/>Error?"}
    ModelError{"Model Inference<br/>Error?"}
    ResultError{"Result Parsing<br/>Error?"}
    
    DebugTool["Debug Tool Loading<br/>- Check model availability<br/>- Verify tool registration"]
    DebugModel["Debug Model Issues<br/>- Check GGUF config<br/>- Verify model path"]
    DebugResult["Debug Result Issues<br/>- Check output format<br/>- Verify JSON parsing"]
    
    Success["Function Success"]
    
    AgentStart --> LoadWork
    LoadWork --> LoadTools
    LoadTools --> ToolError
    ToolError -->|Yes| DebugTool
    ToolError -->|No| ExecuteFunction
    ExecuteFunction --> ModelError
    ModelError -->|Yes| DebugModel
    ModelError -->|No| ResultError
    ResultError -->|Yes| DebugResult
    ResultError -->|No| Success
```

**Common Agent Debugging:**

```python
from llmware.agents import LLMfx

agent = LLMfx()

# Check tool loading
try:
    agent.load_tool("sentiment")
    print("Tool loaded successfully")
except Exception as e:
    print(f"Tool loading failed: {e}")

# Check agent state
print(f"Loaded tools: {agent.loaded_tools}")
print(f"Work loaded: {len(agent.work_queue)}")

# Execute with error handling
try:
    result = agent.sentiment()
    print(f"Sentiment result: {result}")
except Exception as e:
    print(f"Sentiment analysis failed: {e}")

# Check activity summary
activity = agent.activity_summary()
print(f"Agent activity: {activity}")
```

Sources: [docs/components/agents.md:24-68](), [docs/components/agent_inference_server.md:16-126]()

## Development and Example Issues

### Running Examples and Tests

When examples fail, the issue often relates to source code vs. pip package versions:

```mermaid
graph TD
    ExampleFails["Example Not Working"]
    
    CheckVersion{"Using Latest<br/>pip Install?"}
    CheckSource{"Using Source<br/>Code?"}
    
    UpdatePip["Update pip package<br/>pip3 install --upgrade llmware"]
    MoveExample["Move example to<br/>repository root"]
    
    CheckDeps{"Dependencies<br/>Installed?"}
    InstallDeps["Install missing<br/>dependencies"]
    
    Success["Example Works"]
    
    ExampleFails --> CheckVersion
    CheckVersion -->|No| UpdatePip
    CheckVersion -->|Yes| CheckSource
    CheckSource -->|Yes| MoveExample
    CheckSource -->|No| CheckDeps
    
    UpdatePip --> CheckDeps
    MoveExample --> CheckDeps
    CheckDeps -->|No| InstallDeps
    CheckDeps -->|Yes| Success
    InstallDeps --> Success
```

**Example Troubleshooting Steps:**

1. **Version Mismatch**: Move example file to repository root directory
2. **Missing Dependencies**: Install extras with `pip3 install 'llmware[full]'`
3. **Model Access**: Ensure internet connectivity for model downloads
4. **Platform Issues**: Verify platform support for specific features

Sources: [docs/community/troubleshooting.md:90-97](), [wheel_archives/README.md:13-14]()

## Debugging Strategies

### Systematic Debugging Approach

```mermaid
flowchart TD
    StartDebug["Start Debugging"]
    
    EnableLogging["Enable Detailed Logging"]
    CheckConfig["Verify Configuration"]
    TestMinimal["Test Minimal Example"]
    
    IsolateComponent["Isolate Component"]
    CheckLogs["Check Log Output"]
    
    LibraryTest["Test Library Creation"]
    ModelTest["Test Model Loading"]
    DatabaseTest["Test Database Connection"]
    
    IdentifyRoot["Identify Root Cause"]
    ApplyFix["Apply Fix"]
    VerifyFix["Verify Fix"]
    
    StartDebug --> EnableLogging
    EnableLogging --> CheckConfig
    CheckConfig --> TestMinimal
    TestMinimal --> IsolateComponent
    
    IsolateComponent --> LibraryTest
    IsolateComponent --> ModelTest
    IsolateComponent --> DatabaseTest
    
    LibraryTest --> CheckLogs
    ModelTest --> CheckLogs
    DatabaseTest --> CheckLogs
    
    CheckLogs --> IdentifyRoot
    IdentifyRoot --> ApplyFix
    ApplyFix --> VerifyFix
```

**Debugging Configuration:**

```python
import logging

# Enable detailed logging
logging.basicConfig(level=logging.DEBUG)

# Test basic functionality
from llmware.library import Library
from llmware.models import ModelCatalog
from llmware.configs import LLMWareConfig

# Check system status
print(f"llmware version: {llmware.__version__}")
print(f"Active DB: {LLMWareConfig().get_active_db()}")
print(f"GPU available: {ModelCatalog().gpu_available}")

# Test minimal functionality
try:
    test_lib = Library().create_new_library("debug_test")
    print("Library creation: SUCCESS")
except Exception as e:
    print(f"Library creation: FAILED - {e}")
```

Sources: [docs/community/troubleshooting.md:1-167]()

## Getting Help

### Community Resources

When standard troubleshooting doesn't resolve issues:

| Resource | Use Case | How to Access |
|----------|----------|---------------|
| **GitHub Issues** | Bug reports, feature requests | Create issue with reproduction steps |
| **GitHub Discussions** | Questions, architecture discussions | Post in appropriate category |
| **Discord Community** | Real-time support, community help | Join technical support channel |
| **Documentation** | Reference material, examples | Browse wiki and example repository |

**When Creating Support Requests:**

1. **Include System Information**: OS, Python version, llmware version
2. **Provide Error Messages**: Full stack traces and log output
3. **Share Minimal Reproduction**: Smallest code example that demonstrates issue
4. **Describe Expected Behavior**: What should happen vs. what actually happens

Sources: [docs/community/need_help.md:1-72](), [docs/community/troubleshooting.md:108-131]()

---

# Page: Release Notes

# Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wheel_archives/README.md](wheel_archives/README.md)

</details>



This page documents the version history, feature additions, and architectural changes of the llmware framework. It provides a comprehensive timeline of releases from version 0.2.0 through the current 0.4.0 release, highlighting key dependency changes, platform support evolution, and major feature introductions.

For installation instructions and setup guidance, see [Installation](#6.1). For development environment setup, see [Development Environment](#9.1).

## Release Timeline Overview

The following diagram shows the major release milestones and their key architectural changes:

```mermaid
timeline
    title "LLMware Release Timeline"
    
    section Early Framework
        0.2.0 : "January 2024"
             : "Postgres & SQLite Integration"
             : "Enhanced C Library Parsers"
             
        0.2.2 : "February 2024"
             : "SLIM Models Introduction"
             : "LLMfx Agent Framework"
             
    section GGUF Integration
        0.2.4 : "February 2024"
             : "Major GGUF Upgrade"
             : "CUDA Support Added"
             
        0.2.5 : "March 2024"
             : "Enhanced GGUF Implementation"
             : "Ubuntu 20/22 Support"
             
    section Dependency Optimization
        0.2.11 : "April 2024"
              : "Mac x86 Deprecation"
              : "Custom CUDA Detection"
              
        0.2.13 : "May 2024"
              : "Vector DB Separation"
              : "Dependency Cleanup"
              
        0.3.0 : "June 2024"
             : "Minimal Dependencies"
             : "Extras Architecture"
             
    section Model Expansion
        0.3.7 : "October 2024"
             : "OpenVino & ONNX Integration"
             : "100+ Quantized Models"
             
        0.4.0 : "Latest"
             : "Cross-Platform GGUF"
             : "Core Dependencies Only"
```

Sources: [wheel_archives/README.md:24-108]()

## Major Version Milestones

### Version 0.4.0 - Cross-Platform Unification

The latest release represents a major milestone in platform support and dependency management:

```mermaid
graph TD
    subgraph "Platform Support Matrix"
        WinX86["Windows x86"]
        WinCUDA["Windows CUDA"]
        WinARM["Windows ARM64"]
        LinuxX86["Linux x86"]
        LinuxCUDA["Linux CUDA"]
        MacMetal["Mac Metal"]
    end
    
    subgraph "Core Dependencies"
        numpy["numpy"]
        hf_hub["huggingface_hub"]
        tokenizers["tokenizers"]
        boto3["boto3"]
        colorama["colorama"]
    end
    
    subgraph "Extras Dependencies"
        transformers["transformers"]
        torch["torch"]
        openai["openai"]
        vector_dbs["Vector DB SDKs"]
    end
    
    GGUF_Implementation["Updated GGUF Implementation"] --> WinX86
    GGUF_Implementation --> WinCUDA
    GGUF_Implementation --> WinARM
    GGUF_Implementation --> LinuxX86
    GGUF_Implementation --> LinuxCUDA
    GGUF_Implementation --> MacMetal
    
    Core_Install["pip install llmware"] --> numpy
    Core_Install --> hf_hub
    Core_Install --> tokenizers
    Core_Install --> boto3
    Core_Install --> colorama
    
    Extras_Install["pip install 'llmware[full]'"] --> transformers
    Extras_Install --> torch
    Extras_Install --> openai
    Extras_Install --> vector_dbs
```

**Key Changes:**
- Updated GGUF implementation with universal platform binaries
- Reduced core dependencies to only 5 packages
- Moved optional dependencies to extras configuration
- Out-of-the-box support for Windows ARM64

Sources: [wheel_archives/README.md:24-28]()

### Version 0.3.x Series - Model Integration Expansion

```mermaid
graph LR
    subgraph "0.3.7-0.3.8 Features"
        OV["OVGenerativeModel"]
        ONNX["ONNXGenerativeModel"]
        ModelDepot["100+ Quantized Models"]
    end
    
    subgraph "0.3.5-0.3.6 Cleanup"
        DeprecatedLinux["Linux aarch64 Deprecated"]
        DeprecatedMac["Mac x86 Deprecated"]
        StreamlinedPip["Streamlined pip Package"]
    end
    
    subgraph "0.3.0 Architecture"
        MinimalReqs["Minimal Requirements"]
        ExtrasConfig["Extras Configuration"]
        ModelExtensibility["Enhanced Model Classes"]
        InferenceHistory["InferenceHistory Manager"]
    end
    
    OV --> ModelDepot
    ONNX --> ModelDepot
    
    StreamlinedPip --> MinimalReqs
    MinimalReqs --> ExtrasConfig
```

**Major Architectural Changes:**
- Introduction of `OVGenerativeModel` and `ONNXGenerativeModel` classes
- Enhanced `BaseModel` class foundation for model lifecycle management
- Split of dependencies into core and extras with configurable installation
- New `InferenceHistory` state manager for tracking model interactions

Sources: [wheel_archives/README.md:32-44]()

### Version 0.2.x Series - Foundation Building

```mermaid
graph TD
    subgraph "0.2.15 Torch Optimization"
        DynamicTorch["Dynamic PyTorch Loading"]
        OptionalTransformers["Optional Transformers"]
        ReducedDeps["Reduced Global Dependencies"]
    end
    
    subgraph "0.2.11-0.2.13 Platform Focus"
        MacX86Deprecated["Mac x86 Deprecation"]
        CustomCUDA["Custom CUDA Detection"]
        VectorDBSeparation["Vector DB SDK Separation"]
        Python312["Python 3.12 Support"]
    end
    
    subgraph "0.2.4-0.2.5 GGUF Era"
        MajorGGUF["Major GGUF Upgrade"]
        CUDASupport["CUDA Support"]
        Ubuntu2022["Ubuntu 20/22 Support"]
    end
    
    subgraph "0.2.0-0.2.2 Core Framework"
        PostgresIntegration["Postgres Integration"]
        SQLiteIntegration["SQLite Integration"]
        SLIMModels["SLIM Models"]
        LLMfxAgents["LLMfx Agent Framework"]
    end
    
    DynamicTorch --> MacX86Deprecated
    MacX86Deprecated --> MajorGGUF
    MajorGGUF --> PostgresIntegration
```

Sources: [wheel_archives/README.md:45-108]()

## Dependency Evolution

The framework has undergone significant dependency optimization over its release history:

```mermaid
graph TB
    subgraph "Pre-0.3.0 Dependencies"
        Large["Large Dependency Matrix"]
        Required["~20+ Required Packages"]
        VectorIncluded["Vector DBs Included"]
        TorchGlobal["Global PyTorch Import"]
    end
    
    subgraph "0.3.0 Split Architecture"
        Core["Core Requirements (~10)"]
        Extras["Extras Requirements"]
        Optional["Optional Vector DBs"]
    end
    
    subgraph "0.4.0 Minimal Core"
        Five["5 Core Dependencies"]
        numpy2["numpy"]
        hf_hub2["huggingface_hub"]
        tokenizers2["tokenizers"]
        boto32["boto3"]
        colorama2["colorama"]
    end
    
    Large --> Core
    Required --> Core
    VectorIncluded --> Optional
    TorchGlobal --> Optional
    
    Core --> Five
    Extras --> Five
    Optional --> Five
    
    Five --> numpy2
    Five --> hf_hub2
    Five --> tokenizers2
    Five --> boto32
    Five --> colorama2
```

**Installation Options:**
- **Minimal**: `pip install llmware` (5 dependencies only)
- **Full**: `pip install 'llmware[full]'` (includes all extras)
- **Custom**: Install specific extras as needed

Sources: [wheel_archives/README.md:44-51]()

## Platform Support Evolution

```mermaid
graph TD
    subgraph "Current Support 0.4.0"
        WinX86_2["Windows x86"]
        WinCUDA_2["Windows CUDA"]
        WinARM64["Windows ARM64"]
        LinuxX86_2["Linux x86"]
        LinuxCUDA_2["Linux CUDA"]
        MacMetal_2["Mac Metal"]
    end
    
    subgraph "Deprecated Platforms"
        LinuxARM["Linux aarch64"]
        MacX86["Mac x86"]
    end
    
    subgraph "Platform Requirements"
        CUDA121["CUDA 12.1+"]
        GLIBC231["GLIBC 2.31+"]
        Ubuntu20["Ubuntu 20+"]
        MacAccelerate["Mac Accelerate Framework"]
    end
    
    LinuxARM -.->|"Deprecated 0.2.6"| LinuxX86_2
    MacX86 -.->|"Deprecated 0.2.11"| MacMetal_2
    
    WinCUDA_2 --> CUDA121
    LinuxCUDA_2 --> CUDA121
    LinuxX86_2 --> GLIBC231
    LinuxCUDA_2 --> Ubuntu20
    MacMetal_2 --> MacAccelerate
```

**Platform-Specific Notes:**
- Linux aarch64 support maintained through version 0.2.6
- Mac x86 support maintained through version 0.2.11
- CUDA support requires drivers 12.1+ on Windows and Linux
- Mac Metal utilizes Accelerate framework for performance

Sources: [wheel_archives/README.md:18-21](), [wheel_archives/README.md:55-84]()

## GGUF Implementation Evolution

The GGUF (GPT-Generated Unified Format) implementation has been a major focus across releases:

```mermaid
graph LR
    subgraph "0.2.4 Introduction"
        BasicGGUF["Basic GGUF Support"]
        InitialCUDA["Initial CUDA Implementation"]
        LargeWheel["Increased Wheel Size"]
    end
    
    subgraph "0.2.5 Enhancement"
        ImprovedGGUF["Enhanced GGUF"]
        BetterCUDA["Improved CUDA Support"]
        UbuntuSupport["Ubuntu 20/22 Binaries"]
    end
    
    subgraph "0.2.11 Custom Detection"
        CustomCUDACheck["Custom CUDA Detection"]
        IndependentPytorch["Independent of PyTorch"]
        FallbackCPU["Automatic CPU Fallback"]
    end
    
    subgraph "0.4.0 Universal"
        CrossPlatform["Cross-Platform Binaries"]
        OutOfBox["Out-of-Box Support"]
        ReducedSize["Optimized Package Size"]
    end
    
    BasicGGUF --> ImprovedGGUF
    ImprovedGGUF --> CustomCUDACheck
    CustomCUDACheck --> CrossPlatform
```

**GGUF Configuration Options:**
- Custom library path support via `GGUFConfigs().set_config("custom_lib_path", "/path/to/custom/llama_cpp")`
- GPU usage control via `GGUFConfigs().set_config("use_gpu", False)`
- Automatic fallback from GPU to CPU when drivers unavailable

Sources: [wheel_archives/README.md:66-95]()

## Key Architectural Introductions

### SLIM Models and LLMfx Framework (0.2.2)

```mermaid
graph TD
    subgraph "SLIM Model Introduction"
        SLIMConcept["SLIM Models"]
        FunctionCalling["Function Calling"]
        StructuredOutput["Structured Output"]
    end
    
    subgraph "LLMfx Agent Framework"
        LLMfxClass["LLMfx Class"]
        MultiModel["Multi-Model Workflows"]
        MultiStep["Multi-Step Processes"]
        AgentBased["Agent-Based Processing"]
    end
    
    SLIMConcept --> LLMfxClass
    FunctionCalling --> MultiModel
    StructuredOutput --> MultiStep
    MultiModel --> AgentBased
```

The introduction of SLIM models and the LLMfx framework in version 0.2.2 marked a significant shift toward structured, agent-based AI workflows.

Sources: [wheel_archives/README.md:97]()

### Parser and Database Integration (0.2.0)

Version 0.2.0 introduced significant enhancements to the parsing and database infrastructure:

- Integration of Postgres and SQLite drivers into C library parsers
- Enhanced document processing capabilities
- Improved cross-platform library dependencies
- Foundation for the current multi-database architecture

Sources: [wheel_archives/README.md:99-107]()

## Installation and Compatibility Notes

### Current Installation Methods

**Standard Installation:**
```bash
pip install llmware
```

**Full Installation with Extras:**
```bash
pip install 'llmware[full]'
```

**Wheel Archive Installation:**
```bash
pip install llmware-0.4.0-py3-none-any.whl
```

### Troubleshooting Common Issues

**CUDA Detection on Windows:**
- Verify CUDA 12.1+ installation: `nvcc --version` and `nvidia-smi`
- Custom CUDA library path support available
- Automatic fallback to CPU if CUDA unavailable

**Numpy Version Compatibility:**
- WhisperCPP requires numpy < 2.0
- Recommended version: `pip install numpy==1.26.4`

**Platform-Specific Requirements:**
- Ubuntu: GLIBC 2.31+ required
- Windows: CUDA 12.1+ for GPU support
- Mac: Accelerate framework for Metal performance

Sources: [wheel_archives/README.md:66-90]()