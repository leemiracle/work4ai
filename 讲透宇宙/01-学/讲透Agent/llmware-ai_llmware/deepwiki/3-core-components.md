<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 3 Core Components · fetched 2026-11-13 -->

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

