<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 1 Overview · fetched 2026-11-19 -->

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

