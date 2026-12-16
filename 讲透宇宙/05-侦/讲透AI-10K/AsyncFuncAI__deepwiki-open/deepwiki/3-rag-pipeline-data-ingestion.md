<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 3 RAG Pipeline & Data Ingestion · fetched 2026-11-19 -->

# RAG Pipeline & Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/rag/pipeline.py](api/rag/pipeline.py)
- [api/rag/rag.py](api/rag/rag.py)
- [api/services/research.py](api/services/research.py)
- [api/services/wiki/structure.py](api/services/wiki/structure.py)
- [tests/backend/services/test_research_chat.py](tests/backend/services/test_research_chat.py)
- [tests/backend/services/test_wiki_structure.py](tests/backend/services/test_wiki_structure.py)

</details>



This page provides an overview of the Retrieval-Augmented Generation (RAG) architecture in DeepWiki-Open, which transforms raw source code into structured, searchable knowledge. This process bridges the gap between the **Natural Language Space** (user queries and generated documentation) and the **Code Entity Space** (files, functions, and repositories).

The pipeline consists of three primary stages:
1. **Data Ingestion**: Fetching code from remote providers (GitHub, GitLab, Bitbucket) or local paths and traversing the file tree via `api/repository.py` and `api/rag/pipeline.py` [api/repository.py:1-190](), [api/rag/pipeline.py:73-164]().
2. **Indexing**: Splitting code into manageable chunks and generating vector embeddings using configurable providers [api/rag/pipeline.py:167-177](), [api/rag/pipeline.py:4-7]().
3. **Retrieval & Generation**: Querying a FAISS-based vector store to provide context-aware answers to LLMs [api/rag/rag.py:7-8]().

### High-Level Data Flow

The following diagram illustrates how repository data flows through the system's core classes to populate the vector database and respond to queries, bridging natural language spaces to code entity space.

**Repository to Vector Store Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery"]
        RAGAnswer["RAGAnswer"]
    end

    subgraph "DataIngestion_api_rag_pipeline_py"
        download_repo["download_repo"]
        read_all_documents["read_all_documents"]
        DatabaseManager["DatabaseManager"]
    end

    subgraph "CodeEntitySpace"
        Filesystem_repos["Filesystem_repos"]
        TextSplitter["TextSplitter"]
        ToEmbeddings["ToEmbeddings"]
    end

    subgraph "Storage"
        LocalDB["LocalDB"]
        FAISSRetriever["FAISSRetriever"]
    end

    download_repo -->|ClonesTo| Filesystem_repos
    read_all_documents -->|Reads| Filesystem_repos
    read_all_documents -->|Chunks| TextSplitter
    TextSplitter -->|Vectors| ToEmbeddings
    ToEmbeddings -->|Stores| DatabaseManager
    DatabaseManager -->|Metadata| LocalDB
    DatabaseManager -->|Index| FAISSRetriever
    UserQuery -->|Query| FAISSRetriever
    FAISSRetriever -->|Context| RAGAnswer
```
Sources: [api/rag/pipeline.py:73-164](), [api/rag/pipeline.py:167-177](), [api/repository.py:1-190](), [api/rag/pipeline.py:4-8]()

---

### Data Pipeline & Repository Ingestion
The ingestion engine handles the lifecycle of a repository from the initial clone to final indexing. It supports shallow cloning to minimize disk usage and implements filtering logic to exclude build artifacts.

Key responsibilities include repository management via `Repo` objects [api/repository.py:1-190](), filesystem traversal via `read_all_documents` [api/rag/pipeline.py:73-164](), token count regulation using `count_tokens` [api/rag/pipeline.py:24-71](), and index persistence using `LocalDB` [api/rag/pipeline.py:7]().

For details, see [Data Pipeline & Repository Ingestion](#3.1).

Sources: [api/rag/pipeline.py:24-71](), [api/rag/pipeline.py:73-164](), [api/repository.py:1-190](), [api/rag/pipeline.py:167-177]()

---

### RAG Engine & Vector Retrieval
The RAG engine acts as the core orchestration layer, managing the interaction between conversation history, queries, and indexed code chunks. It utilizes `FAISSRetriever` for fast similarity searches and maintains line number metadata for precise citations.

For details, see [RAG Engine & Vector Retrieval](#3.2).

Sources: [api/rag/rag.py:7-8](), [api/rag/pipeline.py:167-177](), [api/services/research.py:37-79]()

---

### Embedding Providers
The system is provider-agnostic, supporting diverse backends for embedding generation (OpenAI, Google, AWS Bedrock, DashScope, and Ollama). Configuration is handled dynamically via `get_embedder` and JSON schema definitions in `api/config/`.

For details, see [Embedding Providers](#3.3).

Sources: [api/config/__init__.py:1-50](), [api/rag/pipeline.py:46-65]()

---

### LLM Provider Clients
DeepWiki supports multiple LLM providers for generation tasks (`api/clients/`), including OpenAI, OpenRouter, Dashscope, Azure, Bedrock, Ollama, LiteLLM, and AnthropicBedrock. Provider and model resolution maps client names to chat streamer handlers.

For details, see [LLM Provider Clients](#3.4).

Sources: [api/repository.py:1-190]()

---

### System Entity Mapping
This diagram maps high-level RAG concepts to the specific code entities and configurations that implement them, bridging natural language interaction with low-level execution classes.

**RAG Implementation Map**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery"]
        ChatMessage["ChatMessage"]
        ChatCompletionRequest["ChatCompletionRequest"]
    end

    subgraph "RAGComponent_api_rag"
        RAG_Class["RAG_Class"]
        FAISSRetriever["FAISSRetriever"]
        prompt_builder["prompt_builder"]
    end

    subgraph "DataPipeline_api_rag_pipeline_py"
        DatabaseManager["DatabaseManager"]
        TextSplitter["TextSplitter"]
        count_tokens["count_tokens"]
    end

    subgraph "Config"
        embedder_json["embedder_json"]
        generator_json["generator_json"]
        CLIENT_CLASSES["CLIENT_CLASSES"]
    end

    UserQuery --> ChatMessage
    ChatMessage --> ChatCompletionRequest
    ChatCompletionRequest --> RAG_Class
    RAG_Class --> prompt_builder
    RAG_Class --> FAISSRetriever
    FAISSRetriever --> DatabaseManager
    DatabaseManager --> TextSplitter
    TextSplitter --> count_tokens
    count_tokens -.-> embedder_json
    RAG_Class -.-> CLIENT_CLASSES
    CLIENT_CLASSES -.-> generator_json
```
Sources: [api/rag/pipeline.py:167-184](), [api/rag/pipeline.py:24-71]()

---

