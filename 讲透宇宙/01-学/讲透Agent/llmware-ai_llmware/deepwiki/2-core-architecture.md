<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 2 Core Architecture · fetched 2026-11-13 -->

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

