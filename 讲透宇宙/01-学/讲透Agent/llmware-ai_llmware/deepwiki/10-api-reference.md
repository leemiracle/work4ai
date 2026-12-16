<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 10 API Reference · fetched 2026-11-13 -->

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

