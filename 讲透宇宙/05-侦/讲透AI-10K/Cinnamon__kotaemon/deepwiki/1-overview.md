<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/auto-bump-and-release.yaml](.github/workflows/auto-bump-and-release.yaml)
- [README.md](README.md)
- [docs/images/chat-demo.gif](docs/images/chat-demo.gif)
- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/pages/help.py](libs/ktem/ktem/pages/help.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [sso_app.py](sso_app.py)

</details>



Kotaemon is an open-source RAG (Retrieval-Augmented Generation) application for document-based question answering. It features a two-library architecture: `kotaemon` provides core abstractions and components, while `ktem` implements the application layer with a Gradio-based web interface. The system supports multiple LLM providers, document processing pipelines, and reasoning strategies through a modular, extensible design.

## Purpose and Target Users

Kotaemon serves three distinct user groups with different levels of technical involvement:

```yml
+----------------------------------------------------------------------------+
| End users: Those who use apps built with `kotaemon`.                       |
| (You use an app like the one in the demo above)                            |
|     +----------------------------------------------------------------+     |
|     | Developers: Those who built with `kotaemon`.                   |     |
|     | (You have `import kotaemon` somewhere in your project)         |     |
|     |     +----------------------------------------------------+     |     |
|     |     | Contributors: Those who make `kotaemon` better.    |     |     |
|     |     | (You make PR to this repo)                         |     |     |
|     |     +----------------------------------------------------+     |     |
|     +----------------------------------------------------------------+     |
+----------------------------------------------------------------------------+
```

### For End Users
- **Clean & Minimalistic UI**: User-friendly Gradio-based interface for RAG-based QA
- **Multiple LLM Support**: Compatible with API providers (OpenAI, Azure, Cohere) and local LLMs (Ollama, llama-cpp-python)
- **Easy Installation**: Simple setup scripts for quick deployment

### For Developers  
- **RAG Pipeline Framework**: Tools to build custom RAG-based document QA pipelines
- **Customizable UI**: Gradio-based interface that can be extended and modified
- **Extensible Architecture**: Plugin-based system for adding new components

Sources: [README.md:34-66]()

## System Architecture

### Two-Library Architecture

Kotaemon is built on a two-layer library structure that separates core abstractions from application-specific implementations:

```mermaid
graph TB
    subgraph "kotaemon (Core Library)"
        BaseComponent["BaseComponent (pipeline interface)"]
        BaseEmbeddings["BaseEmbeddings (embedding abstraction)"]
        ChatOpenAI["ChatOpenAI (LLM abstraction)"]
        ChromaVectorStore["ChromaVectorStore"]
        LanceDBDocumentStore["LanceDBDocumentStore"]
    end
    
    subgraph "ktem (Application Layer)"
        BaseApp["BaseApp (ktem.main.App)"]
        ChatPage["ChatPage (conversation interface)"]
        FileIndexPage["FileIndexPage (document management)"]
        SetupPage["SetupPage (model configuration)"]
        EmbeddingManager["EmbeddingManager (libs/ktem/ktem/embeddings/manager.py)"]
        FullQAPipeline["FullQAPipeline (ktem.reasoning.simple)"]
    end
    
    subgraph "Configuration & Storage"
        flowsettings["flowsettings.py (KH_* constants)"]
        ktem_app_data["ktem_app_data/ (KH_APP_DATA_DIR)"]
        sql_db["sql.db (KH_DATABASE)"]
    end
    
    BaseApp --> ChatPage
    BaseApp --> FileIndexPage
    BaseApp --> SetupPage
    
    ChatPage --> EmbeddingManager
    ChatPage --> FullQAPipeline
    
    EmbeddingManager --> BaseEmbeddings
    FullQAPipeline --> BaseComponent
    FullQAPipeline --> ChromaVectorStore
    FullQAPipeline --> LanceDBDocumentStore
    
    flowsettings --> BaseApp
    flowsettings --> EmbeddingManager
    
    EmbeddingManager --> sql_db
    ktem_app_data --> sql_db
```

Sources: [README.md:34-66](), [flowsettings.py:17-37](), [libs/ktem/ktem/embeddings/manager.py:13-35]()

### Application Framework Architecture

```mermaid
graph TD
    subgraph "Entry Points"
        app_py["app.py (main entry)"]
        sso_app_py["sso_app.py (SSO entry)"]
    end
    
    subgraph "Application Core (ktem.main)"
        App["App (BaseApp implementation)"]
        make_demo["make() method"]
        gradio_interface["Gradio Interface"]
    end
    
    subgraph "Page Components (ktem.pages)"
        chat_page["ChatPage (ktem.pages.chat)"]
        file_index_page["FileIndexPage (ktem.pages.file_index)"]
        resources_page["ResourcesPage (ktem.pages.resources)"]
        setup_page["SetupPage (ktem.pages.setup)"]
        help_page["HelpPage (ktem.pages.help)"]
    end
    
    subgraph "Manager Components"
        llm_manager["llms (ktem.llms.manager)"]
        embedding_manager["embedding_models_manager (ktem.embeddings.manager)"]
        reranking_manager["reranking_models_manager (ktem.rerankings.manager)"]
    end
    
    app_py --> App
    sso_app_py --> App
    
    App --> make_demo
    make_demo --> gradio_interface
    
    gradio_interface --> chat_page
    gradio_interface --> file_index_page
    gradio_interface --> resources_page
    gradio_interface --> setup_page
    gradio_interface --> help_page
    
    chat_page --> llm_manager
    chat_page --> embedding_manager
    setup_page --> llm_manager
    setup_page --> embedding_manager
    setup_page --> reranking_manager
```

Sources: [sso_app.py:28-31](), [libs/ktem/ktem/pages/setup.py:49-56](), [libs/ktem/ktem/embeddings/manager.py:13-17]()

### RAG Pipeline Architecture

```mermaid
graph TD
    subgraph "Index Types (KH_INDEX_TYPES)"
        FileIndex["ktem.index.file.FileIndex"]
        GraphRAGIndex["ktem.index.file.graph.GraphRAGIndex"]
        LightRAGIndex["ktem.index.file.graph.LightRAGIndex"]
        NanoGraphRAGIndex["ktem.index.file.graph.NanoGraphRAGIndex"]
    end
    
    subgraph "Reasoning Pipelines (KH_REASONINGS)"
        FullQAPipeline["ktem.reasoning.simple.FullQAPipeline"]
        FullDecomposeQAPipeline["ktem.reasoning.simple.FullDecomposeQAPipeline"]
        ReactAgentPipeline["ktem.reasoning.react.ReactAgentPipeline"]
        RewooAgentPipeline["ktem.reasoning.rewoo.RewooAgentPipeline"]
    end
    
    subgraph "Storage Configuration"
        KH_VECTORSTORE["KH_VECTORSTORE (kotaemon.storages.ChromaVectorStore)"]
        KH_DOCSTORE["KH_DOCSTORE (kotaemon.storages.LanceDBDocumentStore)"]
        vectorstore_path["path: KH_USER_DATA_DIR/vectorstore"]
        docstore_path["path: KH_USER_DATA_DIR/docstore"]
    end
    
    subgraph "Model Pools"
        KH_LLMS["KH_LLMS (LLM specifications)"]
        KH_EMBEDDINGS["KH_EMBEDDINGS (embedding specifications)"]
        KH_RERANKINGS["KH_RERANKINGS (reranking specifications)"]
    end
    
    FileIndex --> KH_VECTORSTORE
    FileIndex --> KH_DOCSTORE
    GraphRAGIndex --> KH_VECTORSTORE
    LightRAGIndex --> KH_VECTORSTORE
    NanoGraphRAGIndex --> KH_VECTORSTORE
    
    FullQAPipeline --> KH_LLMS
    FullQAPipeline --> KH_EMBEDDINGS
    FullQAPipeline --> KH_RERANKINGS
    FullDecomposeQAPipeline --> KH_LLMS
    ReactAgentPipeline --> KH_LLMS
    RewooAgentPipeline --> KH_LLMS
    
    KH_VECTORSTORE --> vectorstore_path
    KH_DOCSTORE --> docstore_path
```

Sources: [flowsettings.py:319-324](), [flowsettings.py:370-373](), [flowsettings.py:92-107](), [flowsettings.py:105-107]()

### Configuration System Architecture

```mermaid
graph TD
    subgraph "Configuration Sources"
        flowsettings_py["flowsettings.py"]
        env_file[".env file"]
        env_example[".env.example"]
    end
    
    subgraph "Application Constants (flowsettings.py)"
        KH_PACKAGE_NAME["KH_PACKAGE_NAME = 'kotaemon_app'"]
        KH_APP_DATA_DIR["KH_APP_DATA_DIR = 'ktem_app_data'"]
        KH_USER_DATA_DIR["KH_USER_DATA_DIR = 'user_data'"]
        KH_DATABASE["KH_DATABASE = 'sqlite:///sql.db'"]
    end
    
    subgraph "Environment Variables"
        OPENAI_API_KEY["OPENAI_API_KEY"]
        AZURE_OPENAI_ENDPOINT["AZURE_OPENAI_ENDPOINT"]
        COHERE_API_KEY["COHERE_API_KEY"]
        LOCAL_MODEL["LOCAL_MODEL"]
        USE_NANO_GRAPHRAG["USE_NANO_GRAPHRAG"]
        USE_LIGHTRAG["USE_LIGHTRAG"]
    end
    
    subgraph "Storage Configuration"
        KH_VECTORSTORE["KH_VECTORSTORE = ChromaVectorStore"]
        KH_DOCSTORE["KH_DOCSTORE = LanceDBDocumentStore"]
        vectorstore_path["path: str(KH_USER_DATA_DIR / 'vectorstore')"]
        docstore_path["path: str(KH_USER_DATA_DIR / 'docstore')"]
    end
    
    flowsettings_py --> KH_PACKAGE_NAME
    flowsettings_py --> KH_APP_DATA_DIR
    flowsettings_py --> KH_USER_DATA_DIR
    flowsettings_py --> KH_DATABASE
    
    env_file --> OPENAI_API_KEY
    env_file --> AZURE_OPENAI_ENDPOINT
    env_file --> COHERE_API_KEY
    env_file --> LOCAL_MODEL
    env_file --> USE_NANO_GRAPHRAG
    env_file --> USE_LIGHTRAG
    
    flowsettings_py --> KH_VECTORSTORE
    flowsettings_py --> KH_DOCSTORE
    KH_VECTORSTORE --> vectorstore_path
    KH_DOCSTORE --> docstore_path
```

Sources: [flowsettings.py:17-107](), [.env.example:1-62](), [flowsettings.py:356-359]()

## Model Management Architecture

### LLM Provider Integration

```mermaid
graph TD
    subgraph "LLM Management System"
        llm_manager["llms (ktem.llms.manager)"]
        LLMTable["LLMTable (database table)"]
        KH_LLMS["KH_LLMS dict (flowsettings.py)"]
    end
    
    subgraph "LLM Provider Classes"
        ChatOpenAI["kotaemon.llms.ChatOpenAI"]
        AzureChatOpenAI["kotaemon.llms.AzureChatOpenAI"]
        LCCohereChat["kotaemon.llms.chats.LCCohereChat"]
        LCGeminiChat["kotaemon.llms.chats.LCGeminiChat"]
        LCAnthropicChat["kotaemon.llms.chats.LCAnthropicChat"]
        LCOllamaChat["kotaemon.llms.LCOllamaChat"]
    end
    
    subgraph "Environment Configuration"
        OPENAI_API_KEY["OPENAI_API_KEY"]
        AZURE_OPENAI_ENDPOINT["AZURE_OPENAI_ENDPOINT"]
        COHERE_API_KEY["COHERE_API_KEY"]
        LOCAL_MODEL["LOCAL_MODEL"]
        KH_OLLAMA_URL["KH_OLLAMA_URL"]
    end
    
    KH_LLMS --> llm_manager
    llm_manager --> LLMTable
    
    OPENAI_API_KEY --> ChatOpenAI
    AZURE_OPENAI_ENDPOINT --> AzureChatOpenAI
    COHERE_API_KEY --> LCCohereChat
    LOCAL_MODEL --> LCOllamaChat
    KH_OLLAMA_URL --> LCOllamaChat
    
    KH_LLMS --> ChatOpenAI
    KH_LLMS --> AzureChatOpenAI
    KH_LLMS --> LCCohereChat
    KH_LLMS --> LCGeminiChat
    KH_LLMS --> LCAnthropicChat
    KH_LLMS --> LCOllamaChat
```

Sources: [flowsettings.py:143-273](), [flowsettings.py:31]()

### Embedding Provider Integration

```mermaid
graph TD
    subgraph "Embedding Management System"
        embedding_models_manager["embedding_models_manager (EmbeddingManager)"]
        EmbeddingTable["EmbeddingTable (libs/ktem/ktem/embeddings/db.py)"]
        KH_EMBEDDINGS["KH_EMBEDDINGS dict (flowsettings.py)"]
    end
    
    subgraph "Embedding Provider Classes"
        OpenAIEmbeddings["kotaemon.embeddings.OpenAIEmbeddings"]
        AzureOpenAIEmbeddings["kotaemon.embeddings.AzureOpenAIEmbeddings"]
        LCCohereEmbeddings["kotaemon.embeddings.LCCohereEmbeddings"]
        LCGoogleEmbeddings["kotaemon.embeddings.LCGoogleEmbeddings"]
        LCMistralEmbeddings["kotaemon.embeddings.LCMistralEmbeddings"]
        FastEmbedEmbeddings["kotaemon.embeddings.FastEmbedEmbeddings"]
        VoyageAIEmbeddings["kotaemon.embeddings.VoyageAIEmbeddings"]
    end
    
    subgraph "Vendor Registration"
        load_vendors["load_vendors() method"]
        _vendors["_vendors list[Type]"]
    end
    
    KH_EMBEDDINGS --> embedding_models_manager
    embedding_models_manager --> EmbeddingTable
    
    embedding_models_manager --> load_vendors
    load_vendors --> _vendors
    _vendors --> OpenAIEmbeddings
    _vendors --> AzureOpenAIEmbeddings
    _vendors --> LCCohereEmbeddings
    _vendors --> LCGoogleEmbeddings
    _vendors --> LCMistralEmbeddings
    _vendors --> FastEmbedEmbeddings
    _vendors --> VoyageAIEmbeddings
```

Sources: [libs/ktem/ktem/embeddings/manager.py:55-78](), [libs/kotaemon/kotaemon/embeddings/__init__.py:1-30](), [libs/ktem/ktem/embeddings/manager.py:216]()

## Key Features and Capabilities

### Index Types and Document Processing

| Index Type | Class | Environment Flag | Description |
|------------|-------|------------------|-------------|
| **File Collection** | `ktem.index.file.FileIndex` | Always enabled | Standard document indexing with hybrid retrieval |
| **GraphRAG Collection** | `ktem.index.file.graph.GraphRAGIndex` | `USE_MS_GRAPHRAG=true` | Microsoft GraphRAG for knowledge graphs |
| **LightRAG Collection** | `ktem.index.file.graph.LightRAGIndex` | `USE_LIGHTRAG=true` | LightRAG graph-based retrieval |
| **NanoGraphRAG Collection** | `ktem.index.file.graph.NanoGraphRAGIndex` | `USE_NANO_GRAPHRAG=true` | Lightweight GraphRAG implementation |

Sources: [flowsettings.py:356-373](), [flowsettings.py:391-404]()

### Reasoning Pipeline Configuration

| Pipeline | Class | Configuration Variable | Description |
|----------|-------|------------------------|-------------|
| **Standard QA** | `ktem.reasoning.simple.FullQAPipeline` | `KH_REASONINGS[0]` | Direct question answering with retrieval |
| **Decomposed QA** | `ktem.reasoning.simple.FullDecomposeQAPipeline` | `KH_REASONINGS[1]` | Complex question decomposition |
| **ReAct Agent** | `ktem.reasoning.react.ReactAgentPipeline` | `KH_REASONINGS[2]` | Reasoning and acting agent methodology |
| **ReWOO Agent** | `ktem.reasoning.rewoo.RewooAgentPipeline` | `KH_REASONINGS[3]` | Reasoning without observation agent |

Sources: [flowsettings.py:319-324]()

### Storage Backend Configuration

| Storage Component | Default Implementation | Configuration Constant | Path Configuration |
|-------------------|------------------------|------------------------|-------------------|
| **Vector Store** | `kotaemon.storages.ChromaVectorStore` | `KH_VECTORSTORE.__type__` | `KH_USER_DATA_DIR/vectorstore` |
| **Document Store** | `kotaemon.storages.LanceDBDocumentStore` | `KH_DOCSTORE.__type__` | `KH_USER_DATA_DIR/docstore` |
| **File Storage** | File system | `KH_FILESTORAGE_PATH` | `KH_USER_DATA_DIR/files` |
| **Database** | SQLite | `KH_DATABASE` | `KH_USER_DATA_DIR/sql.db` |

Sources: [flowsettings.py:92-104](), [flowsettings.py:85-86]()

## Multimodal Document Processing

Kotaemon supports various document processing methods for handling complex documents with text, images, and tables:

| Processing Method | Type | Implementation |
|-------------------|------|----------------|
| **Azure Document Intelligence** | API | OCR, table parsing, figure extraction |
| **Adobe PDF Extract** | API | Advanced PDF document processing |
| **Docling** | Local | Open-source document processing (`pip install docling`) |
| **Unstructured** | Local | Support for .doc, .docx, and other formats |

Sources: [README.md:230-239]()

## Installation and Deployment Options

### Installation Methods

| Method | Entry Point | Setup Process | Use Case |
|--------|-------------|---------------|----------|
| **Docker** | Container runtime | `docker run ghcr.io/cinnamon/kotaemon:main-lite` | Production deployment |
| **Setup Scripts** | `scripts/run_*.sh/.bat` | Platform-specific automation | End-user installation |
| **Manual Installation** | `app.py` | `pip install -e "libs/kotaemon[all]"` | Development setup |
| **SSO Deployment** | `sso_app.py` | FastAPI + authentication | Enterprise deployment |

Sources: [README.md:97-172](), [sso_app.py:33-78]()

### Docker Image Variants

| Image Tag | Base Configuration | Features |
|-----------|-------------------|----------|
| `ghcr.io/cinnamon/kotaemon:main-lite` | Basic dependencies | PDF, HTML, XLSX support |
| `ghcr.io/cinnamon/kotaemon:main-full` | Full dependencies + `unstructured` | Additional file formats (.doc, .docx) |
| `ghcr.io/cinnamon/kotaemon:main-ollama` | Full + bundled Ollama | Complete local/private RAG |

Sources: [README.md:99-117]()

### Environment Configuration

| Configuration Type | File | Purpose |
|-------------------|------|---------|
| **Application Settings** | `flowsettings.py` | Core application configuration |
| **Environment Variables** | `.env` | API keys and model settings |
| **CI/CD Configuration** | `.github/workflows/auto-bump-and-release.yaml` | Automated releases |
| **Example Configuration** | `.env.example` | Template for environment setup |

Sources: [flowsettings.py:1-20](), [.env.example:1-62](), [.github/workflows/auto-bump-and-release.yaml:1-63]()

## Extension and Customization Architecture

### Configuration Extension Points

| Configuration Constant | Extension Method | Implementation Location |
|------------------------|------------------|------------------------|
| `KH_REASONINGS` | Add reasoning pipeline classes | `libs/ktem/ktem/reasoning/` |
| `KH_INDEX_TYPES` | Add document index classes | `libs/ktem/ktem/index/` |
| `KH_LLMS` | Add LLM provider specifications | Model manager registration |
| `KH_EMBEDDINGS` | Add embedding provider specifications | Model manager registration |
| `KH_VECTORSTORE` | Configure vector storage backend | `kotaemon.storages.*` |
| `KH_DOCSTORE` | Configure document storage backend | `kotaemon.storages.*` |

Sources: [flowsettings.py:319-324](), [flowsettings.py:370-373](), [flowsettings.py:92-107]()

### Model Provider Extension

```mermaid
graph TD
    subgraph "Model Manager Pattern"
        manager_base["Manager Base Class"]
        vendor_loading["load_vendors() method"]
        database_persistence["Database Table (LLMTable/EmbeddingTable)"]
        dynamic_loading["Dynamic model loading"]
    end
    
    subgraph "Extension Points"
        custom_llm["Custom LLM Class"]
        custom_embedding["Custom Embedding Class"]
        custom_reranking["Custom Reranking Class"]
    end
    
    subgraph "Registration Methods"
        manager_add["manager.add(name, spec, default)"]
        manager_update["manager.update(name, spec, default)"]
        flowsettings_config["flowsettings.py configuration"]
    end
    
    vendor_loading --> custom_llm
    vendor_loading --> custom_embedding
    vendor_loading --> custom_reranking
    
    custom_llm --> manager_add
    custom_embedding --> manager_add
    custom_reranking --> manager_add
    
    manager_add --> database_persistence
    manager_update --> database_persistence
    flowsettings_config --> dynamic_loading
```

Sources: [libs/ktem/ktem/embeddings/manager.py:55-78](), [libs/ktem/ktem/embeddings/manager.py:155-173]()

### UI Page Extension

| Page Component | Base Class | Implementation Pattern |
|----------------|------------|----------------------|
| **Chat Interface** | `BasePage` (ktem.app) | Gradio component composition |
| **File Management** | `BasePage` (ktem.app) | Document upload and indexing |
| **Resource Management** | `BasePage` (ktem.app) | Model configuration interface |
| **Setup Wizard** | `BasePage` (ktem.app) | First-time configuration |

Sources: [libs/ktem/ktem/pages/setup.py:49-56](), [libs/ktem/ktem/pages/help.py:34-50]()

## Document Processing Options

Kotaemon provides multiple options for document parsing, especially for multimodal content:

| Processing Tool | Type | Description |
|-----------------|------|-------------|
| Azure Document Intelligence | API | OCR, table parsing, figure extraction via Azure |
| Adobe PDF Extract | API | PDF document processing via Adobe |
| Docling | Local | Open-source document processing tool |
| Unstructured | Local | Support for various file formats including .doc, .docx |

Sources: [README.md:231-242]()

## Getting Started

For a complete guide on installation and usage, see the following resources:

- Installation: For detailed installation instructions, see [Installation & Setup](#5.1)
- Docker Deployment: For containerized deployment, see [Docker Deployment](#5.2)
- Usage Guide: For usage instructions, see [Usage Guide](#6)

Sources: [README.md:87-178]()

## System Customization

Kotaemon is designed to be customizable through:

1. **Configuration files**: Modify `flowsettings.py` to configure document stores, vector stores, and reasoning pipelines
2. **Environment variables**: Set model configurations and API keys in a `.env` file
3. **Custom components**: Add new reasoning pipelines or indexing methods

For developers interested in extending Kotaemon's functionality, see [Development Guide](#5) for more detailed information.

Sources: [README.md:245-254](), [README.md:356-366]()

---

