# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)
- [sso_app.py](sso_app.py)

</details>



This document describes the overall system architecture of kotaemon, covering the core application framework, component organization, and key design patterns. This focuses on the structural aspects of the system and how major components interact.

For specific implementation details of individual subsystems, see [Configuration System](#2.1), [Application Framework](#2.2), and [LLM & Embedding Integration](#2.3). For the RAG pipeline architecture, see [RAG Pipeline](#3).

## System Overview

Kotaemon is built as a modular RAG-based Question Answering application using a layered architecture. The system follows a component-based design where functionality is organized into distinct layers with clear separation of concerns.

```mermaid
graph TB
    subgraph "Presentation Layer"
        GradioUI["Gradio Web Interface"]
        Pages["Page Components<br/>(Chat, Settings, Resources)"]
    end
    
    subgraph "Application Layer"
        BaseApp["BaseApp<br/>libs/ktem/ktem/app.py"]
        App["App<br/>libs/ktem/ktem/main.py"]
        BasePage["BasePage<br/>libs/ktem/ktem/app.py"]
    end
    
    subgraph "Service Layer"
        IndexManager["IndexManager<br/>Document Indexing"]
        LLMManager["LLM Management"]
        EmbeddingManager["Embedding Management"]
        ReasoningComponents["Reasoning Components"]
    end
    
    subgraph "Data Layer"
        SQLiteDB["SQLite Database<br/>engine"]
        VectorStore["Vector Store<br/>(ChromaDB/LanceDB)"]
        FileStorage["File Storage"]
    end
    
    subgraph "Configuration"
        FlowSettings["flowsettings.py<br/>Global Configuration"]
        SettingsState["settings_state<br/>Runtime Settings"]
    end
    
    GradioUI --> Pages
    Pages --> BasePage
    BasePage --> BaseApp
    App --> BaseApp
    BaseApp --> IndexManager
    BaseApp --> FlowSettings
    BaseApp --> SettingsState
    
    IndexManager --> VectorStore
    IndexManager --> FileStorage
    ReasoningComponents --> LLMManager
    ReasoningComponents --> EmbeddingManager
    
    App --> SQLiteDB
    
    style BaseApp fill:#f9f9f9
    style App fill:#f9f9f9
    style FlowSettings fill:#e6f3ff
```

**Core Application Framework**

Sources: [libs/ktem/ktem/app.py:19-252](), [libs/ktem/ktem/main.py:28-211]()

## Component Hierarchy

The application uses a hierarchical component structure where the main `App` class inherits from `BaseApp` and manages multiple `BasePage` instances.

```mermaid
graph TD
    BaseApp["BaseApp<br/>Base application framework"]
    App["App<br/>Main application instance"]
    
    BasePage["BasePage<br/>Base page component"]
    ChatPage["ChatPage<br/>libs/ktem/ktem/pages/chat/"]
    SettingsPage["SettingsPage<br/>libs/ktem/ktem/pages/settings.py"]
    ResourcesTab["ResourcesTab<br/>libs/ktem/ktem/pages/resources/"]
    HelpPage["HelpPage<br/>libs/ktem/ktem/pages/help.py"]
    SetupPage["SetupPage<br/>libs/ktem/ktem/pages/setup.py"]
    LoginPage["LoginPage<br/>libs/ktem/ktem/pages/login.py"]
    
    ConversationControl["ConversationControl<br/>libs/ktem/ktem/pages/chat/control.py"]
    
    App --> BaseApp
    ChatPage --> BasePage
    SettingsPage --> BasePage
    ResourcesTab --> BasePage
    HelpPage --> BasePage
    SetupPage --> BasePage
    LoginPage --> BasePage
    
    App --> ChatPage
    App --> SettingsPage
    App --> ResourcesTab
    App --> HelpPage
    App --> SetupPage
    App --> LoginPage
    
    ChatPage --> ConversationControl
    
    style BaseApp fill:#e6f3ff
    style BasePage fill:#e6f3ff
```

**Application Component Structure**

Sources: [libs/ktem/ktem/app.py:253-325](), [libs/ktem/ktem/main.py:42-122](), [libs/ktem/ktem/pages/chat/control.py:44-472]()

## Event System Architecture

Kotaemon implements a sophisticated event-driven architecture for component communication. The system uses a declarative event pattern where components can declare public events, subscribe to events, and register event handlers.

| Event Lifecycle Phase | Method | Purpose |
|----------------------|---------|----------|
| Declaration | `declare_public_events()` | Components declare events they will emit |
| Subscription | `subscribe_public_events()` | Components register to listen for events |
| Registration | `register_events()` | Event handlers are bound to UI components |
| Execution | `on_app_created()` | Final initialization after all events are wired |

```mermaid
sequenceDiagram
    participant App as "App"
    participant BaseApp as "BaseApp"
    participant Page as "BasePage"
    participant UI as "Gradio Components"
    
    Note over App,UI: Application Initialization
    App->>BaseApp: make()
    BaseApp->>BaseApp: ui()
    BaseApp->>Page: render()
    
    Note over App,UI: Event System Setup
    BaseApp->>Page: declare_public_events()
    Page->>BaseApp: declare_event(name)
    BaseApp->>Page: subscribe_public_events()
    Page->>BaseApp: subscribe_event(name, definition)
    BaseApp->>Page: register_events()
    Page->>UI: bind event handlers
    BaseApp->>Page: on_app_created()
    
    Note over App,UI: Runtime Event Flow
    UI->>Page: user interaction
    Page->>BaseApp: trigger event
    BaseApp->>Page: execute subscribed handlers
```

**Event System Flow**

Sources: [libs/ktem/ktem/app.py:136-162](), [libs/ktem/ktem/app.py:222-251](), [libs/ktem/ktem/app.py:296-325]()

## Data Management Architecture

The system uses a multi-layered data architecture combining relational data for user management and conversation history with specialized storage for document processing and vector embeddings.

```mermaid
erDiagram
    BaseConversation {
        string id PK
        string name
        string user FK
        bool is_public
        dict data_source
        datetime date_created
        datetime date_updated
    }
    
    BaseUser {
        string id PK
        string username
        string username_lower
        string password
        bool admin
    }
    
    BaseSettings {
        string id PK
        string user FK
        dict setting
    }
    
    BaseIssueReport {
        int id PK
        dict issues
        dict chat
        dict settings
        string user FK
    }
    
    BaseUser ||--o{ BaseConversation : owns
    BaseUser ||--o{ BaseSettings : has
    BaseUser ||--o{ BaseIssueReport : reports
```

**Database Schema**

The `data_source` field in `BaseConversation` contains:
- `messages`: Chat message history
- `selected`: Selected document indices
- `chat_suggestions`: AI-generated conversation starters
- `retrieval_messages`: Document retrieval history
- `plot_history`: Visualization data
- `state`: Runtime conversation state

Sources: [libs/ktem/ktem/db/base_models.py:10-103]()

## Configuration System

Kotaemon uses a hierarchical configuration system that combines compile-time settings from `flowsettings.py` with runtime user preferences stored in the database.

| Configuration Layer | Source | Scope | Persistence |
|-------------------|---------|-------|-------------|
| Global Settings | `flowsettings.py` | Application-wide | File-based |
| Default Settings | `app.default_settings` | Component defaults | Memory |
| User Settings | Database `Settings` table | Per-user overrides | Database |
| Runtime Settings | `settings_state` | Current session | Gradio State |

The configuration flows through the application via the `SettingGroup` hierarchy:

```mermaid
graph LR
    FlowSettings["flowsettings.py<br/>Global Config"]
    DefaultSettings["default_settings<br/>SettingGroup"]
    UserSettings["Database Settings<br/>per user"]
    RuntimeState["settings_state<br/>gr.State"]
    
    ApplicationSettings["application<br/>BaseSettingGroup"]
    ReasoningSettings["reasoning<br/>SettingReasoningGroup"]
    IndexSettings["index<br/>BaseSettingGroup"]
    
    FlowSettings --> DefaultSettings
    DefaultSettings --> ApplicationSettings
    DefaultSettings --> ReasoningSettings
    DefaultSettings --> IndexSettings
    
    UserSettings --> RuntimeState
    DefaultSettings --> RuntimeState
    
    style FlowSettings fill:#fff2cc
    style RuntimeState fill:#d4e1f5
```

**Configuration Architecture**

Sources: [libs/ktem/ktem/app.py:66-80](), [libs/ktem/ktem/pages/settings.py:59-413]()

## Extension and Plugin System

Kotaemon implements a plugin architecture using the `pluggy` framework to support extensibility. The system discovers and loads extensions at runtime, allowing for modular functionality expansion.

```mermaid
graph TB
    PluginManager["pluggy.PluginManager<br/>Extension Discovery"]
    ExtensionProtocol["extension_protocol<br/>Hook Specifications"]
    
    Reasoning["Reasoning Extensions<br/>KH_REASONINGS"]
    Indexing["Index Extensions<br/>index_manager"]
    
    PluginManager --> ExtensionProtocol
    PluginManager --> Reasoning
    PluginManager --> Indexing
    
    Reasoning --> ReasoningComponents["reasoning components"]
    Indexing --> IndexManager["IndexManager"]
    
    ExtensionProtocol --> HookSpecs["ktem_declare_extensions()<br/>Hook Implementation"]
```

**Plugin Architecture**

The extension system supports:
- **Reasoning Extensions**: Custom QA pipeline implementations
- **Index Extensions**: Document processing and retrieval systems
- **UI Extensions**: Additional page components and interfaces

Sources: [libs/ktem/ktem/app.py:109-135](), [libs/ktem/ktem/app.py:95-108]()

## Application Lifecycle

The kotaemon application follows a structured initialization sequence that ensures proper component setup and event wiring.

| Phase | Methods Called | Purpose |
|-------|---------------|---------|
| Construction | `__init__()` | Initialize core components and settings |
| UI Building | `ui()` | Create Gradio interface components |
| Event Declaration | `declare_public_events()` | Register available events |
| Event Subscription | `subscribe_public_events()` | Wire event listeners |
| Event Registration | `register_events()` | Bind events to UI components |
| Finalization | `on_app_created()` | Complete initialization |

This lifecycle ensures that all components are properly initialized before event handling begins, preventing race conditions and ensuring consistent application state.

Sources: [libs/ktem/ktem/app.py:31-36](), [libs/ktem/ktem/app.py:175-221]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)
- [sso_app.py](sso_app.py)

</details>



## Purpose and Scope

The Configuration System in kotaemon manages all application settings, from environment variables to user preferences and AI model specifications. It provides a centralized approach to configuration management that supports multiple deployment scenarios, user customization, and dynamic model switching.

This page covers the configuration architecture, environment variable handling, model specifications, and user settings management. For information about the application framework that uses these configurations, see [Application Framework](#2.2). For details on LLM and embedding integration, see [LLM & Embedding Integration](#2.3).

## Configuration Architecture Overview

The configuration system follows a hierarchical structure where environment variables are processed through a central configuration file and then distributed to various application components.

```mermaid
graph TD
    subgraph "Configuration Sources"
        ENV[".env files"]
        ENVVARS["Environment Variables"]
        DB[("User Settings Database<br/>sql.db")]
    end
    
    subgraph "Central Configuration"
        FS["flowsettings.py<br/>KH_* constants"]
        TF["theflow.settings<br/>base settings"]
    end
    
    subgraph "Configuration Consumers"
        LLM["LLM Manager<br/>KH_LLMS"]
        EMB["Embedding Manager<br/>KH_EMBEDDINGS"] 
        RERANK["Reranking Manager<br/>KH_RERANKINGS"]
        APP["App Settings<br/>SETTINGS_APP"]
        IDX["Index Settings<br/>KH_INDICES"]
    end
    
    subgraph "UI Components"
        SP["SettingsPage"]
        SETUP["SetupPage"]
        RM["ResourcesTab"]
    end
    
    ENV --> FS
    ENVVARS --> FS
    FS --> TF
    TF --> LLM
    TF --> EMB
    TF --> RERANK
    TF --> APP
    TF --> IDX
    
    DB --> SP
    SP --> LLM
    SP --> EMB
    SP --> RERANK
    
    SETUP --> LLM
    SETUP --> EMB
    SETUP --> RERANK
    
    RM --> LLM
    RM --> EMB
```

**Sources:** [flowsettings.py:1-405](), [libs/ktem/ktem/pages/settings.py:1-448](), [libs/ktem/ktem/embeddings/manager.py:1-217]()

## Environment Variables and Configuration Sources

### Environment Variable Processing

The system uses the `python-decouple` library to process environment variables with sensible defaults. Key configuration variables are defined in `flowsettings.py` using the `config()` function.

```mermaid
graph LR
    subgraph "Environment Sources"
        ENV_FILE[".env file"]
        SYS_ENV["System Environment"]
    end
    
    subgraph "Configuration Processing"
        CONFIG["config() function<br/>python-decouple"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "Application Constants"
        KH_VARS["KH_* Variables<br/>flowsettings.py"]
    end
    
    ENV_FILE --> CONFIG
    SYS_ENV --> CONFIG
    DEFAULTS --> CONFIG
    CONFIG --> KH_VARS
```

### Key Environment Variables

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | `<YOUR_OPENAI_KEY>` | `sk-...` |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | empty | `https://...openai.azure.com/` |
| `COHERE_API_KEY` | Cohere API authentication | `<COHERE_API_KEY>` | `...` |
| `LOCAL_MODEL` | Ollama model name | empty | `qwen2.5:7b` |
| `KH_DEMO_MODE` | Demo mode flag | `False` | `true` |
| `KH_OLLAMA_URL` | Ollama API URL | `http://localhost:11434/v1/` | `http://...` |

**Sources:** [flowsettings.py:19-31](), [flowsettings.py:110-331](), [.env.example:1-62]()

## Central Configuration Hub (flowsettings.py)

### Application Data Directory Structure

The `flowsettings.py` file establishes the application data directory structure and core paths:

```mermaid
graph TD
    subgraph "KH_APP_DATA_DIR"
        USERDATA["user_data/<br/>KH_USER_DATA_DIR"]
        MARKDOWN["markdown_cache_dir/<br/>KH_MARKDOWN_OUTPUT_DIR"]
        CHUNKS["chunks_cache_dir/<br/>KH_CHUNKS_OUTPUT_DIR"]
        ZIP["zip_cache_dir/<br/>KH_ZIP_OUTPUT_DIR"]
        HF["huggingface/<br/>HF_HOME"]
    end
    
    subgraph "User Data Contents"
        SQLDB["sql.db<br/>KH_DATABASE"]
        FILES["files/<br/>KH_FILESTORAGE_PATH"]
        DOCSTORE["docstore/<br/>KH_DOCSTORE"]
        VECTORSTORE["vectorstore/<br/>KH_VECTORSTORE"]
    end
    
    USERDATA --> SQLDB
    USERDATA --> FILES
    USERDATA --> DOCSTORE
    USERDATA --> VECTORSTORE
```

### Storage Backend Configuration

The system supports multiple storage backends configured through dictionary specifications:

```mermaid
graph LR
    subgraph "Document Storage"
        DOCSTORE_CONFIG["KH_DOCSTORE<br/>LanceDBDocumentStore"]
    end
    
    subgraph "Vector Storage" 
        VECTORSTORE_CONFIG["KH_VECTORSTORE<br/>ChromaVectorStore"]
    end
    
    subgraph "Alternative Backends"
        ES["ElasticsearchDocumentStore"]
        SIMPLE["SimpleFileDocumentStore"]
        LANCE_VEC["LanceDBVectorStore"]
        MILVUS["MilvusVectorStore"]
        QDRANT["QdrantVectorStore"]
    end
    
    DOCSTORE_CONFIG -.-> ES
    DOCSTORE_CONFIG -.-> SIMPLE
    VECTORSTORE_CONFIG -.-> LANCE_VEC
    VECTORSTORE_CONFIG -.-> MILVUS
    VECTORSTORE_CONFIG -.-> QDRANT
```

**Sources:** [flowsettings.py:33-104](), [flowsettings.py:92-104]()

## Model Configuration System

### Model Specification Structure

AI models are configured using standardized dictionary specifications that include type information and parameters:

```mermaid
graph TD
    subgraph "Model Registries"
        KH_LLMS["KH_LLMS<br/>Language Models"]
        KH_EMBEDDINGS["KH_EMBEDDINGS<br/>Embedding Models"] 
        KH_RERANKINGS["KH_RERANKINGS<br/>Reranking Models"]
    end
    
    subgraph "Model Specification"
        SPEC["spec: dict<br/>__type__ + parameters"]
        DEFAULT["default: bool<br/>Is default model"]
    end
    
    subgraph "Provider Examples"
        OPENAI["OpenAI/Azure<br/>ChatOpenAI, OpenAIEmbeddings"]
        COHERE["Cohere<br/>LCCohereChat, CohereReranking"]
        OLLAMA["Ollama<br/>Local models"]
        GOOGLE["Google<br/>LCGeminiChat"]
    end
    
    KH_LLMS --> SPEC
    KH_EMBEDDINGS --> SPEC
    KH_RERANKINGS --> SPEC
    
    SPEC --> OPENAI
    SPEC --> COHERE
    SPEC --> OLLAMA
    SPEC --> GOOGLE
```

### Dynamic Model Registration

Models are conditionally registered based on environment variable availability:

```mermaid
sequenceDiagram
    participant ENV as "Environment Variables"
    participant FS as "flowsettings.py"
    participant REG as "Model Registry"
    participant MGR as "Model Manager"
    
    ENV->>FS: "Check API keys<br/>(OPENAI_API_KEY, etc.)"
    FS->>FS: "Evaluate conditions<br/>if config('KEY', default='')"
    FS->>REG: "Register model specs<br/>KH_LLMS[name] = {spec, default}"
    REG->>MGR: "Load into manager<br/>on initialization"
    MGR->>MGR: "Deserialize specifications<br/>theflow.utils.modules.deserialize"
```

**Sources:** [flowsettings.py:105-331](), [flowsettings.py:148-174](), [flowsettings.py:194-230]()

## User Settings and Database Storage

### Settings Database Schema

User settings are stored in SQLite using SQLModel with JSON columns for flexible data storage:

```mermaid
erDiagram
    User {
        string id PK
        string username UK
        string username_lower UK
        string password
        bool admin
    }
    
    Settings {
        string id PK
        string user FK
        dict setting
    }
    
    Conversation {
        string id PK
        string name
        string user FK
        bool is_public
        dict data_source
        datetime date_created
        datetime date_updated
    }
    
    User ||--o{ Settings : "has"
    User ||--o{ Conversation : "owns"
```

### Settings State Management

The application maintains settings state through a hierarchical structure that can be flattened for UI components:

```mermaid
graph TD
    subgraph "Default Settings Structure"
        APP_SETTINGS["application.settings<br/>General app config"]
        IDX_SETTINGS["index.settings<br/>Global index config"]
        IDX_OPTIONS["index.options<br/>Per-index config"]
        REASON_SETTINGS["reasoning.settings<br/>General reasoning config"]
        REASON_OPTIONS["reasoning.options<br/>Per-pipeline config"]
    end
    
    subgraph "Flattened Keys"
        FLAT["Flattened dictionary<br/>'application.llm'<br/>'reasoning.use'<br/>'index.options.1.embedding'"]
    end
    
    subgraph "UI Components"
        COMP["Gradio Components<br/>Textbox, Dropdown, etc."]
    end
    
    APP_SETTINGS --> FLAT
    IDX_SETTINGS --> FLAT
    IDX_OPTIONS --> FLAT
    REASON_SETTINGS --> FLAT
    REASON_OPTIONS --> FLAT
    
    FLAT --> COMP
```

**Sources:** [libs/ktem/ktem/db/base_models.py:67-83](), [libs/ktem/ktem/pages/settings.py:74-76]()

## Settings UI and Management

### Settings Page Architecture

The `SettingsPage` class dynamically renders UI components based on the configuration schema:

```mermaid
graph TD
    subgraph "Settings UI Generation"
        SCHEMA["Setting Schema<br/>name, component, choices"]
        RENDER["render_setting_item()<br/>Dynamic UI creation"]
        COMPONENTS["Gradio Components<br/>gr.Textbox, gr.Dropdown"]
    end
    
    subgraph "Tab Organization"
        USER_TAB["User Tab<br/>Password, logout"]
        APP_TAB["General Tab<br/>Application settings"]
        INDEX_TAB["Retrieval Tab<br/>Index-specific settings"]
        REASON_TAB["Reasoning Tab<br/>Pipeline settings"]
    end
    
    subgraph "Component Types"
        SINGLE["Single Value<br/>text, number, checkbox"]
        CHOICES["Choice-based<br/>dropdown, radio, checkboxgroup"]
        SPECIAL["Special Types<br/>llm, embedding"]
    end
    
    SCHEMA --> RENDER
    RENDER --> COMPONENTS
    COMPONENTS --> USER_TAB
    COMPONENTS --> APP_TAB
    COMPONENTS --> INDEX_TAB
    COMPONENTS --> REASON_TAB
    
    RENDER --> SINGLE
    RENDER --> CHOICES
    RENDER --> SPECIAL
```

### Settings Save/Load Flow

```mermaid
sequenceDiagram
    participant UI as "Settings UI"
    participant PAGE as "SettingsPage"
    participant DB as "SQLite Database"
    participant STATE as "Settings State"
    
    UI->>PAGE: "User modifies settings"
    PAGE->>PAGE: "Collect component values<br/>zip(component_names(), args)"
    PAGE->>DB: "Save to Settings table<br/>user_setting.setting = dict"
    DB->>PAGE: "Confirm save"
    PAGE->>STATE: "Update settings_state"
    STATE->>UI: "Reload UI components"
    
    Note over UI,STATE: "Load settings on sign-in"
    DB->>PAGE: "Load user settings<br/>select(Settings).where(user=user_id)"
    PAGE->>UI: "Update component values"
```

**Sources:** [libs/ktem/ktem/pages/settings.py:36-57](), [libs/ktem/ktem/pages/settings.py:368-392](), [libs/ktem/ktem/pages/settings.py:356-366]()

## First-Time Setup System

### Setup Flow Architecture

The `SetupPage` provides a guided setup experience for new users:

```mermaid
graph TD
    subgraph "Provider Selection"
        RADIO["Provider Radio<br/>cohere, google, openai, ollama"]
    end
    
    subgraph "Provider-Specific UI"
        COHERE_UI["Cohere API Key Input"]
        GOOGLE_UI["Google API Key Input"]
        OPENAI_UI["OpenAI API Key Input"]
        OLLAMA_UI["Model Name Inputs<br/>LLM + Embedding"]
    end
    
    subgraph "Setup Process"
        VALIDATE["Validate API Keys<br/>Test connections"]
        PULL["Pull Ollama Models<br/>pull_model() stream"]
        UPDATE["Update Model Managers<br/>llms.update(), embeddings.update()"]
        COMPLETE["Setup Complete<br/>onFirstSetupComplete event"]
    end
    
    RADIO --> COHERE_UI
    RADIO --> GOOGLE_UI
    RADIO --> OPENAI_UI
    RADIO --> OLLAMA_UI
    
    COHERE_UI --> VALIDATE
    GOOGLE_UI --> VALIDATE
    OPENAI_UI --> VALIDATE
    OLLAMA_UI --> PULL
    
    VALIDATE --> UPDATE
    PULL --> UPDATE
    UPDATE --> COMPLETE
```

### Model Manager Integration

The setup process directly updates the model managers with new configurations:

```mermaid
sequenceDiagram
    participant SETUP as "SetupPage"
    participant LLM_MGR as "LLM Manager"
    participant EMB_MGR as "Embedding Manager"
    participant RERANK_MGR as "Reranking Manager"
    participant DB as "Model Database"
    
    SETUP->>LLM_MGR: "llms.update(name, spec, default=True)"
    LLM_MGR->>DB: "Update LLMTable<br/>Turn off old defaults"
    LLM_MGR->>DB: "Insert/update model spec"
    LLM_MGR->>LLM_MGR: "Reload model pool<br/>deserialize(spec)"
    
    SETUP->>EMB_MGR: "embeddings.update(name, spec, default=True)"
    EMB_MGR->>DB: "Update EmbeddingTable"
    
    SETUP->>RERANK_MGR: "rerankers.update(name, spec, default=True)"
    RERANK_MGR->>DB: "Update RerankingTable"
    
    Note over SETUP,DB: "Test connection after setup"
    SETUP->>LLM_MGR: "llm('Hi') - test message"
    SETUP->>EMB_MGR: "emb('Hi') - test embedding"
```

**Sources:** [libs/ktem/ktem/pages/setup.py:189-392](), [libs/ktem/ktem/pages/setup.py:25-46]()

## Feature Flags and Application Settings

### Feature Flag Configuration

The system uses feature flags to enable/disable functionality:

| Flag | Purpose | Default |
|------|---------|---------|
| `KH_DEMO_MODE` | Demo mode restrictions | `False` |
| `KH_SSO_ENABLED` | Single sign-on authentication | `False` |
| `KH_FEATURE_USER_MANAGEMENT` | User management features | `True` |
| `KH_FEATURE_CHAT_SUGGESTION` | Chat suggestions | `False` |
| `USE_GLOBAL_GRAPHRAG` | GraphRAG support | `True` |
| `USE_LIGHTRAG` | LightRAG support | `True` |

### Reasoning Pipeline Configuration

Available reasoning pipelines are configured through `KH_REASONINGS`:

```mermaid
graph LR
    subgraph "Reasoning Pipelines"
        SIMPLE["FullQAPipeline<br/>ktem.reasoning.simple"]
        DECOMPOSE["FullDecomposeQAPipeline<br/>ktem.reasoning.simple"]
        REACT["ReactAgentPipeline<br/>ktem.reasoning.react"]
        REWOO["RewooAgentPipeline<br/>ktem.reasoning.rewoo"]
    end
    
    subgraph "Configuration"
        KH_REASONINGS["KH_REASONINGS<br/>List of pipeline classes"]
        SETTINGS_REASONING["SETTINGS_REASONING<br/>UI configuration"]
    end
    
    KH_REASONINGS --> SIMPLE
    KH_REASONINGS --> DECOMPOSE
    KH_REASONINGS --> REACT
    KH_REASONINGS --> REWOO
    
    SETTINGS_REASONING --> KH_REASONINGS
```

**Sources:** [flowsettings.py:69-84](), [flowsettings.py:319-331](), [flowsettings.py:336-374]()

---

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)

</details>



The Application Framework defines the core architectural patterns and base classes used throughout the kotaemon system. It provides the foundational structure for building the web-based question-answering application, including the main application class, page management system, event-driven communication, and UI component integration.

For configuration management details, see [Configuration System](#2.1). For LLM integration patterns, see [LLM & Embedding Integration](#2.3).

## Framework Architecture

The application framework orchestrates the entire kotaemon system through two primary base classes: `BaseApp` and `BasePage`. The `BaseApp` class serves as the central coordinator managing application lifecycle, state, and inter-component communication, while `BasePage` provides the foundation for all UI components.

### Application Framework Class Hierarchy

```mermaid
classDiagram
    class BaseApp {
        +public_events: list[str]
        +settings_state: gr.State
        +user_id: gr.State
        +default_settings: SettingGroup
        +index_manager: IndexManager
        +exman: pluggy.PluginManager
        +_events: dict[str, list]
        +declare_event(name: str)
        +subscribe_event(name: str, definition: dict)
        +get_event(name: str) list[dict]
        +ui()
        +make() gr.Blocks
        +declare_public_events()
        +subscribe_public_events()
        +register_events()
        +on_app_created()
        +register_extensions()
        +register_reasonings()
        +initialize_indices()
    }
    
    class BasePage {
        +public_events: list[str]
        +_app: BaseApp
        +on_building_ui()
        +on_subscribe_public_events()
        +on_register_events()
        +_on_app_created()
        +as_gradio_component()
        +render()
        +unrender()
        +declare_public_events()
        +subscribe_public_events()
        +register_events()
        +on_app_created()
    }
    
    class App {
        +tabs: gr.Tabs
        +_tabs: dict
        +chat_page: ChatPage
        +settings_page: SettingsPage
        +resources_page: ResourcesTab
        +help_page: HelpPage
        +login_page: LoginPage
        +setup_page: SetupPage
        +ui()
        +on_subscribe_public_events()
        +_on_app_created()
    }
    
    class ChatPage {
        +chat_control: ConversationControl
        +chat_panel: ChatPanel
        +chat_suggestion: ChatSuggestion
        +state_chat: gr.State
        +_indices_input: list
        +on_register_events()
        +submit_msg()
        +chat_fn()
    }
    
    class SettingsPage {
        +setting_save_btn: gr.Button
        +_components: dict
        +_reasoning_mode: dict
        +_llms: list
        +_embeddings: list
        +load_setting()
        +save_setting()
        +change_reasoning_mode()
    }
    
    class ConversationControl {
        +conversation: gr.Dropdown
        +conversation_id: gr.State
        +btn_new: gr.Button
        +btn_del: gr.Button
        +load_chat_history()
        +new_conv()
        +delete_conv()
        +select_conv()
        +rename_conv()
    }
    
    class ChatPanel {
        +chatbot: gr.Chatbot
        +text_input: gr.MultimodalTextbox
        +submit_msg()
    }
    
    BaseApp <|-- App
    BasePage <|-- ChatPage
    BasePage <|-- SettingsPage
    BasePage <|-- ConversationControl
    BasePage <|-- ChatPanel
    App --> ChatPage
    App --> SettingsPage
    ChatPage --> ConversationControl
    ChatPage --> ChatPanel
```

**Sources:** [libs/ktem/ktem/app.py:19-325](), [libs/ktem/ktem/main.py:28-211](), [libs/ktem/ktem/pages/chat/__init__.py:200-1618](), [libs/ktem/ktem/pages/chat/control.py:44-472](), [libs/ktem/ktem/pages/chat/chat_panel.py:21-52](), [libs/ktem/ktem/pages/settings.py:59-448]()

## BaseApp Orchestration

The `BaseApp` class serves as the central orchestrator, coordinating application initialization, component lifecycle, and runtime communication through a structured sequence of operations.

### BaseApp Orchestration Flow

```mermaid
sequenceDiagram
    participant Constructor as "__init__"
    participant Extensions as "register_extensions()"
    participant Reasonings as "register_reasonings()"
    participant Indices as "initialize_indices()"
    participant UI as "make()"
    participant Lifecycle as "App Lifecycle"
    
    Constructor->>Extensions: Load pluggy.PluginManager
    Extensions->>Extensions: Load setuptools entrypoints
    Extensions->>Constructor: Register extension reasonings
    
    Constructor->>Reasonings: Import KH_REASONINGS
    Reasonings->>Constructor: Register reasoning components
    
    Constructor->>Indices: Create IndexManager
    Indices->>Indices: Start all indices
    Indices->>Constructor: Register index settings
    
    Constructor->>Constructor: Finalize default_settings
    Constructor->>Constructor: Create settings_state, user_id
    
    UI->>UI: Create gr.Blocks with theme, CSS, JS
    UI->>UI: Render all components
    UI->>Lifecycle: declare_public_events()
    Lifecycle->>Lifecycle: subscribe_public_events()
    Lifecycle->>Lifecycle: register_events()
    Lifecycle->>Lifecycle: on_app_created()
    UI->>UI: Load PDF viewer JS
```

### Core Orchestration Responsibilities

| Component | Purpose | Implementation | Key Attributes |
|-----------|---------|----------------|-----------------|
| **Extension Management** | Loads and coordinates plugins | `exman: pluggy.PluginManager` | Manages ktem extensions via setuptools |
| **Component Registration** | Registers reasonings and indices | `register_reasonings()`, `initialize_indices()` | Populates `default_settings.reasoning.options` |
| **State Coordination** | Manages application-wide state | `settings_state: gr.State`, `user_id: gr.State` | Flattened settings for Gradio |
| **Event Infrastructure** | Provides pub/sub communication | `_events: dict[str, list]` | Enables loose coupling between components |
| **UI Assembly** | Orchestrates Gradio interface creation | `make() -> gr.Blocks` | Integrates theme, assets, external libraries |

### Application State Management

The `BaseApp` maintains hierarchical state structures:

- **`default_settings: SettingGroup`** - Nested configuration with `application`, `reasoning`, `index` sections
- **`settings_state: gr.State`** - Flattened dict for Gradio component binding  
- **`user_id: gr.State`** - Current user context for multi-user scenarios
- **`index_manager: IndexManager`** - Coordinates all document indexing and retrieval systems
- **`_events: dict[str, list]`** - Event registry mapping event names to handler lists

**Sources:** [libs/ktem/ktem/app.py:40-83](), [libs/ktem/ktem/app.py:109-135](), [libs/ktem/ktem/app.py:84-107]()

## BasePage Framework

The `BasePage` class provides a standardized pattern for creating UI components and pages within the application. Each page follows a consistent lifecycle and event handling pattern.

### BasePage Component Lifecycle

```mermaid
sequenceDiagram
    participant App as "BaseApp.make()"
    participant Page as "BasePage"
    participant Components as "gr.Components"
    participant Events as "Event System"
    
    Note over App,Events: Construction Phase
    App->>Page: __init__(app)
    Page->>Page: on_building_ui()
    Page->>Components: Create gr.Button, gr.Textbox, etc.
    Page->>Page: Store components as attributes
    
    Note over App,Events: Rendering Phase  
    App->>Page: render()
    Page->>Components: component.render()
    Page->>Page: Traverse __dict__ for gr.blocks.Block
    
    Note over App,Events: Event Declaration Phase
    App->>Page: declare_public_events()
    Page->>Events: self._app.declare_event(name)
    Events->>Events: Add to _events[name] = []
    
    Note over App,Events: Event Subscription Phase
    App->>Page: subscribe_public_events()
    Page->>Page: on_subscribe_public_events()
    Page->>Events: self._app.subscribe_event(name, definition)
    Events->>Events: Append handler to _events[name]
    
    Note over App,Events: Event Registration Phase
    App->>Page: register_events()
    Page->>Page: on_register_events()
    Page->>Components: component.click/change/submit(handler)
    
    Note over App,Events: Activation Phase
    App->>Page: on_app_created()
    Page->>Page: _on_app_created()
    Page->>Components: app.load() handlers for initialization
```

**Sources:** [libs/ktem/ktem/app.py:253-325](), [libs/ktem/ktem/app.py:213-250](), [libs/ktem/ktem/app.py:282-294]()

### Page Implementation Pattern

Each page follows this standard implementation pattern:

```python
class ExamplePage(BasePage):
    public_events = ["onExampleEvent"]  # Events this page declares
    
    def __init__(self, app):
        self._app = app
        self.on_building_ui()  # Build UI components
    
    def on_building_ui(self):
        # Create Gradio components
        self.button = gr.Button("Click me")
        self.textbox = gr.Textbox()
    
    def on_subscribe_public_events(self):
        # Subscribe to app-level events
        self._app.subscribe_event("onOtherEvent", {
            "fn": self.handle_event,
            "inputs": [self.textbox],
            "outputs": [self.button]
        })
    
    def on_register_events(self):
        # Register component event handlers
        self.button.click(
            self.button_handler,
            inputs=[self.textbox],
            outputs=[self.button]
        )
```

**Sources:** [libs/ktem/ktem/pages/chat/control.py:44-51](), [libs/ktem/ktem/pages/settings.py:68-115]()

## Event Subscription Patterns

The framework implements a publish-subscribe event system enabling loose coupling between components. The event system operates through a three-phase lifecycle with explicit declaration, subscription, and execution patterns.

### Event System Architecture

```mermaid
flowchart TD
    subgraph "Declaration Phase"
        A["BasePage.public_events = ['onSignIn']"] --> B["BaseApp.declare_public_events()"]
        B --> C["for event in public_events"]
        C --> D["BaseApp.declare_event(name)"]
        D --> E["_events[name] = []"]
    end
    
    subgraph "Subscription Phase"
        F["Page.on_subscribe_public_events()"] --> G["_app.subscribe_event(name, definition)"]
        G --> H["definition = {fn, inputs, outputs, js}"]
        H --> I["_events[name].append(definition)"]
    end
    
    subgraph "Execution Phase"
        J["Event triggered"] --> K["_app.get_event(name)"]
        K --> L["for definition in _events[name]"]
        L --> M["Execute fn with inputs/outputs"]
    end
    
    E --> F
    I --> J
```

### Event Subscription Implementation Pattern

The event system follows a standardized pattern using Gradio event chaining:

```python
# Event declaration in BasePage
public_events = ["onSignIn", "onSignOut"]

# Event subscription in consuming component
def on_subscribe_public_events(self):
    self._app.subscribe_event(
        name="onSignIn", 
        definition={
            "fn": self.load_setting,
            "inputs": [self._user_id],
            "outputs": [self._settings_state] + self.components(),
            "show_progress": "hidden"
        }
    )

# Event execution through Gradio event chaining  
for event in self._app.get_event("onSignOut"):
    onSignOutClick = onSignOutClick.then(**event)
```

### Core Event Patterns

| Event Pattern | Purpose | Implementation | Usage Example |
|---------------|---------|----------------|---------------|
| **onSignIn** | User authentication state change | `SettingsPage.load_setting()` | Reload user-specific settings and component states |
| **onSignOut** | User logout handling | Multiple handlers via `get_event()` | Clear user data, reset UI state |
| **onFirstSetupComplete** | Initial application setup | `toggle_first_setup_visibility()` | Hide setup UI, show main application |

**Sources:** [libs/ktem/ktem/app.py:136-161](), [libs/ktem/ktem/app.py:222-244](), [libs/ktem/ktem/pages/settings.py:133-186](), [libs/ktem/ktem/main.py:171-189]()

## Concrete App Implementation  

The `App` class extends `BaseApp` to implement the complete kotaemon application with dynamic tab management and conditional UI rendering based on configuration flags.

### Application Tab Architecture

```mermaid
graph TD
    subgraph "App.ui()"
        Tabs["self.tabs = gr.Tabs()"] --> TabDict["self._tabs = {}"]
    end
    
    subgraph "Conditional Tab Creation"
        LoginCheck{"self.f_user_management"} -->|True| LoginTab["LoginPage(self)"]
        LoginCheck -->|False| ChatTab["ChatPage(self)"]
        
        IndexCount{"len(index_manager.indices)"} 
        IndexCount -->|"== 1"| SingleIndex["Single Index Tab"]
        IndexCount -->|"> 1"| MultiIndex["Files Tab with Sub-tabs"]
        
        DemoCheck{"KH_DEMO_MODE"} -->|False| ResourcesTab["ResourcesTab(self)"]
        DemoCheck -->|False| SettingsTab["SettingsPage(self)"]
        
        Always --> HelpTab["HelpPage(self)"]
    end
    
    subgraph "Page Instances"
        LoginTab --> LP["self.login_page"]
        ChatTab --> CP["self.chat_page"]
        SingleIndex --> IP1["self._index_{index.id}"]
        MultiIndex --> IP2["self._index_{index.id}"]
        ResourcesTab --> RP["self.resources_page"]
        SettingsTab --> SP["self.settings_page"]
        HelpTab --> HP["self.help_page"]
    end
    
    TabDict --> LoginTab
    TabDict --> ChatTab
    TabDict --> SingleIndex
    TabDict --> MultiIndex
    TabDict --> ResourcesTab
    TabDict --> SettingsTab
    TabDict --> HelpTab
```

### Dynamic Tab Visibility Management

The application implements sophisticated tab visibility control based on configuration and user state:

| Configuration Flag | Source | Controls | Implementation |
|-------------------|--------|----------|----------------|
| `f_user_management` | `BaseApp.__init__()` | User authentication flow | Login tab visibility, tab switching |
| `KH_DEMO_MODE` | `flowsettings` | Demo mode restrictions | Resources/Settings tab hiding |
| `KH_SSO_ENABLED` | `flowsettings` | Authentication method | SSO vs local auth |
| `KH_ENABLE_FIRST_SETUP` | `flowsettings` | First-time setup | Setup page overlay |
| `KH_APP_DATA_EXISTS` | `flowsettings` | Data initialization | Setup flow triggering |

### Tab Visibility Event Handling

```mermaid
sequenceDiagram
    participant User as "User Action"
    participant Event as "Event System"
    participant Visibility as "toggle_login_visibility()"
    participant Tabs as "gr.Tabs"
    
    User->>Event: Sign In/Out
    Event->>Visibility: user_id parameter
    Visibility->>Visibility: Check User.admin in database
    Visibility->>Tabs: Update visibility for each tab
    
    Note over Visibility,Tabs: Tab Visibility Rules
    Visibility->>Tabs: login-tab: visible if no user
    Visibility->>Tabs: resources-tab: visible if admin
    Visibility->>Tabs: other tabs: visible if user exists
    Visibility->>Tabs: Switch to appropriate tab
```

**Sources:** [libs/ktem/ktem/main.py:42-126](), [libs/ktem/ktem/main.py:127-201](), [libs/ktem/ktem/main.py:133-189]()

## UI Component Integration

The framework integrates with Gradio to provide a web-based interface. The `BaseApp.make()` method creates the Gradio application with custom styling and JavaScript integration.

### Gradio Integration Components  

```mermaid
flowchart LR
    BaseApp --> GradioBlocks["gr.Blocks"]
    GradioBlocks --> Theme["KotaemonTheme"]
    GradioBlocks --> CSS["Custom CSS"]
    GradioBlocks --> JS["Custom JavaScript"]
    GradioBlocks --> ExternalJS["External Libraries"]
    
    ExternalJS --> PDFJS["PDF.js Viewer"]
    ExternalJS --> Tribute["Tribute.js (Autocomplete)"]
    ExternalJS --> Markmap["Markmap (Mind Maps)"]
    ExternalJS --> MiniSearch["MiniSearch (Search)"]
    
    CSS --> MainCSS["main.css"]
    JS --> MainJS["main.js"]
    JS --> PDFViewerJS["pdf_viewer.js"]
    JS --> SVGPanZoom["svg-pan-zoom.min.js"]
```

### Asset Management

The framework loads several types of assets:

- **CSS Styling** - Custom theme and component styles from `assets/css/main.css`
- **JavaScript** - Custom functionality from `assets/js/main.js` and `assets/js/pdf_viewer.js`
- **External Libraries** - PDF.js, Tribute.js, Markmap for enhanced functionality
- **Icons** - SVG icons for buttons and UI elements

**Sources:** [libs/ktem/ktem/app.py:47-64](), [libs/ktem/ktem/app.py:175-220]()

---

# Page: LLM & Embedding Integration

# LLM & Embedding Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/base/__init__.py](libs/kotaemon/kotaemon/base/__init__.py)
- [libs/kotaemon/kotaemon/base/schema.py](libs/kotaemon/kotaemon/base/schema.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/kotaemon/llms/__init__.py](libs/kotaemon/kotaemon/llms/__init__.py)
- [libs/kotaemon/kotaemon/llms/chats/__init__.py](libs/kotaemon/kotaemon/llms/chats/__init__.py)
- [libs/kotaemon/kotaemon/llms/chats/langchain_based.py](libs/kotaemon/kotaemon/llms/chats/langchain_based.py)
- [libs/kotaemon/kotaemon/llms/chats/openai.py](libs/kotaemon/kotaemon/llms/chats/openai.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [libs/ktem/ktem/reasoning/prompt_optimization/decompose_question.py](libs/ktem/ktem/reasoning/prompt_optimization/decompose_question.py)
- [sso_app.py](sso_app.py)

</details>



This page covers the Language Model (LLM) and embedding model integration system in kotaemon, including model management, multi-provider support, and configuration mechanisms. For information about how these models are used in reasoning pipelines, see [Chat and Question Answering](#3.2). For details on the overall application configuration system, see [Configuration System](#2.1).

## Model Management Architecture

The kotaemon system implements a sophisticated model management architecture that provides unified access to multiple LLM and embedding providers through manager classes and a flexible configuration system.

### LLM Manager Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        FS["flowsettings.py<br/>KH_LLMS"]
        ENV[".env files<br/>API Keys"]
        DB["SQLite Database<br/>LLMTable"]
    end
    
    subgraph "Manager Layer"
        LLMMan["LLMManager<br/>llms"]
        EmbMan["EmbeddingManager<br/>embedding_models_manager"]
        RerMan["RerankerManager<br/>reranking_models_manager"]
    end
    
    subgraph "Base Classes"
        ChatLLM["ChatLLM<br/>Base Chat Interface"]
        BaseEmb["BaseEmbeddings<br/>Base Embedding Interface"]
        BaseLLM["BaseLLM<br/>Base LLM Interface"]
    end
    
    subgraph "Provider Implementations"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"]
        LCCohereChat["LCCohereChat"]
        LCGeminiChat["LCGeminiChat"]
        LCOllamaChat["LCOllamaChat"]
    end
    
    FS --> LLMMan
    ENV --> FS
    DB --> LLMMan
    
    LLMMan --> ChatLLM
    EmbMan --> BaseEmb
    
    ChatLLM --> ChatOpenAI
    ChatLLM --> AzureChatOpenAI
    ChatLLM --> LCCohereChat
    ChatLLM --> LCGeminiChat
    ChatLLM --> LCOllamaChat
```

Sources: [libs/ktem/ktem/llms/manager.py](), [libs/ktem/ktem/embeddings/manager.py](), [flowsettings.py:105-373]()

### Model Pool Management

The system uses manager classes that maintain pools of instantiated models with methods for adding, updating, and retrieving models:

| Manager Class | Purpose | Key Methods |
|---------------|---------|-------------|
| `LLMManager` | Chat model management | `get()`, `add()`, `update()`, `delete()` |
| `EmbeddingManager` | Embedding model management | `get_default()`, `settings()`, `vendors()` |
| `RerankerManager` | Reranking model management | `options()`, `info()` |

Each manager maintains an internal `_models` dictionary for quick access and a `_default` reference for fallback behavior.

Sources: [libs/ktem/ktem/embeddings/manager.py:13-216]()

## LLM Integration

### Base LLM Architecture

```mermaid
graph TB
    subgraph "LLM Interface Hierarchy"
        ChatLLM["ChatLLM<br/>Base Chat Interface"]
        BaseChatOpenAI["BaseChatOpenAI<br/>OpenAI Base Implementation"]
        LCChatMixin["LCChatMixin<br/>LangChain Integration"]
    end
    
    subgraph "Direct OpenAI Integration"
        ChatOpenAI["ChatOpenAI<br/>Direct OpenAI API"]
        AzureChatOpenAI["AzureChatOpenAI<br/>Azure OpenAI API"]
        StructuredOutputChatOpenAI["StructuredOutputChatOpenAI<br/>Structured Responses"]
    end
    
    subgraph "LangChain-based Integration"
        LCChatOpenAI["LCChatOpenAI<br/>LC OpenAI Wrapper"]
        LCAzureChatOpenAI["LCAzureChatOpenAI<br/>LC Azure Wrapper"]
        LCAnthropicChat["LCAnthropicChat<br/>Claude Integration"]
        LCGeminiChat["LCGeminiChat<br/>Google Gemini"]
        LCCohereChat["LCCohereChat<br/>Cohere Integration"]
        LCOllamaChat["LCOllamaChat<br/>Local Ollama Models"]
    end
    
    ChatLLM --> BaseChatOpenAI
    ChatLLM --> LCChatMixin
    
    BaseChatOpenAI --> ChatOpenAI
    BaseChatOpenAI --> AzureChatOpenAI
    BaseChatOpenAI --> StructuredOutputChatOpenAI
    
    LCChatMixin --> LCChatOpenAI
    LCChatMixin --> LCAzureChatOpenAI
    LCChatMixin --> LCAnthropicChat
    LCChatMixin --> LCGeminiChat
    LCChatMixin --> LCCohereChat
    LCChatMixin --> LCOllamaChat
```

Sources: [libs/kotaemon/kotaemon/llms/chats/openai.py:23-500](), [libs/kotaemon/kotaemon/llms/chats/langchain_based.py:13-398]()

### LLM Provider Configuration

The system supports multiple LLM providers through a unified configuration system in `flowsettings.py`:

```python
# OpenAI Configuration
KH_LLMS["openai"] = {
    "spec": {
        "__type__": "kotaemon.llms.ChatOpenAI",
        "temperature": 0,
        "base_url": "https://api.openai.com/v1",
        "api_key": OPENAI_API_KEY,
        "model": "gpt-4o-mini",
        "timeout": 20,
    },
    "default": IS_OPENAI_DEFAULT,
}

# Azure OpenAI Configuration  
KH_LLMS["azure"] = {
    "spec": {
        "__type__": "kotaemon.llms.AzureChatOpenAI",
        "azure_endpoint": config("AZURE_OPENAI_ENDPOINT"),
        "azure_deployment": config("AZURE_OPENAI_CHAT_DEPLOYMENT"),
        "api_version": "2024-02-15-preview",
    }
}
```

Sources: [flowsettings.py:148-273]()

### Message Format Standardization

All LLM implementations use a standardized message format through the `BaseMessage` hierarchy:

| Message Type | Purpose | OpenAI Format |
|--------------|---------|---------------|
| `HumanMessage` | User input | `{"role": "user", "content": "..."}` |
| `AIMessage` | Assistant response | `{"role": "assistant", "content": "..."}` |
| `SystemMessage` | System instructions | `{"role": "system", "content": "..."}` |

The `prepare_message()` method in base classes converts these to provider-specific formats.

Sources: [libs/kotaemon/kotaemon/base/schema.py:98-119](), [libs/kotaemon/kotaemon/llms/chats/openai.py:140-161]()

## Embedding Integration

### Embedding Provider Architecture

```mermaid
graph TB
    subgraph "Embedding Manager"
        EmbMan["EmbeddingManager<br/>embedding_models_manager"]
        EmbDB["EmbeddingTable<br/>Database Storage"]
    end
    
    subgraph "Base Classes"
        BaseEmb["BaseEmbeddings<br/>Base Interface"]
        LCEmbMixin["LCEmbeddingMixin<br/>LangChain Integration"]
    end
    
    subgraph "Direct Implementations"
        OpenAIEmb["OpenAIEmbeddings<br/>Direct OpenAI API"]
        AzureOpenAIEmb["AzureOpenAIEmbeddings<br/>Azure OpenAI"]
        FastEmbedEmb["FastEmbedEmbeddings<br/>Local FastEmbed"]
        VoyageAIEmb["VoyageAIEmbeddings<br/>VoyageAI API"]
    end
    
    subgraph "LangChain Wrappers"
        LCOpenAIEmb["LCOpenAIEmbeddings<br/>LC OpenAI Wrapper"]
        LCAzureOpenAIEmb["LCAzureOpenAIEmbeddings<br/>LC Azure Wrapper"] 
        LCCohereEmb["LCCohereEmbeddings<br/>Cohere Integration"]
        LCGoogleEmb["LCGoogleEmbeddings<br/>Google Embeddings"]
        LCMistralEmb["LCMistralEmbeddings<br/>Mistral Embeddings"]
        LCHuggingFaceEmb["LCHuggingFaceEmbeddings<br/>HuggingFace Models"]
    end
    
    EmbMan --> BaseEmb
    EmbDB --> EmbMan
    
    BaseEmb --> OpenAIEmb
    BaseEmb --> AzureOpenAIEmb
    BaseEmb --> FastEmbedEmb
    BaseEmb --> VoyageAIEmb
    
    LCEmbMixin --> LCOpenAIEmb
    LCEmbMixin --> LCAzureOpenAIEmb
    LCEmbMixin --> LCCohereEmb
    LCEmbMixin --> LCGoogleEmb
    LCEmbMixin --> LCMistralEmb
    LCEmbMixin --> LCHuggingFaceEmb
```

Sources: [libs/kotaemon/kotaemon/embeddings/__init__.py:1-30](), [libs/ktem/ktem/embeddings/manager.py:55-78]()

### Embedding Configuration

The embedding configuration follows the same pattern as LLMs in `flowsettings.py`:

```python
# OpenAI Embeddings
KH_EMBEDDINGS["openai"] = {
    "spec": {
        "__type__": "kotaemon.embeddings.OpenAIEmbeddings",
        "base_url": "https://api.openai.com/v1",
        "api_key": OPENAI_API_KEY,
        "model": "text-embedding-3-large",
        "timeout": 10,
        "context_length": 8191,
    },
    "default": IS_OPENAI_DEFAULT,
}

# VoyageAI Embeddings
KH_EMBEDDINGS["voyageai"] = {
    "spec": {
        "__type__": "kotaemon.embeddings.VoyageAIEmbeddings",
        "api_key": VOYAGE_API_KEY,
        "model": "voyage-3-large",
    }
}
```

Sources: [flowsettings.py:161-184](), [flowsettings.py:275-300]()

### LangChain Integration Pattern

The `LCEmbeddingMixin` provides a consistent pattern for integrating LangChain embedding models:

1. **Dynamic Class Loading**: Uses `_get_lc_class()` to load the appropriate LangChain class
2. **Parameter Management**: Maintains `_kwargs` dictionary for configuration
3. **Automatic Serialization**: Provides `dump()` method for persistence
4. **Attribute Delegation**: Forwards attribute access to underlying LangChain object

Sources: [libs/kotaemon/kotaemon/embeddings/langchain_based.py:8-87]()

## Configuration and Setup

### Environment-based Configuration

The system uses a multi-layered configuration approach:

1. **Environment Variables**: API keys and base URLs from `.env` files
2. **Flow Settings**: Central configuration in `flowsettings.py`
3. **Database Storage**: Persistent model configurations in SQLite
4. **Runtime Updates**: Dynamic model addition/modification through UI

### First-time Setup Process

```mermaid
graph LR
    subgraph "Setup Flow"
        SetupPage["SetupPage<br/>First Setup UI"]
        RadioModel["radio_model<br/>Provider Selection"]
        TestConnection["update_model()<br/>Connection Testing"]
        UpdateManagers["Manager Updates<br/>LLM/Embedding/Reranker"]
    end
    
    subgraph "Provider Options"
        Cohere["Cohere API<br/>Free Registration"]
        Google["Google API<br/>Free Registration"]  
        OpenAI["OpenAI API<br/>Paid Service"]
        Ollama["Local Ollama<br/>Self-hosted"]
    end
    
    SetupPage --> RadioModel
    RadioModel --> TestConnection
    TestConnection --> UpdateManagers
    
    RadioModel --> Cohere
    RadioModel --> Google
    RadioModel --> OpenAI
    RadioModel --> Ollama
```

Sources: [libs/ktem/ktem/pages/setup.py:49-413]()

The setup process includes:

1. **Provider Selection**: Users choose from Cohere, Google, OpenAI, or Ollama
2. **API Key Entry**: Secure input for authentication credentials  
3. **Model Download**: For Ollama, automatic pulling of required models
4. **Connection Testing**: Verification of LLM and embedding model connectivity
5. **Manager Updates**: Automatic configuration of model managers

### Dynamic Model Management

Models can be added, updated, or removed at runtime through the manager interfaces:

```python
# Adding a new LLM model
llms.add(
    name="custom-openai",
    spec={
        "__type__": "kotaemon.llms.ChatOpenAI",
        "model": "gpt-4",
        "api_key": "sk-...",
        "temperature": 0.7
    },
    default=False
)

# Updating embedding model
embeddings.update(
    name="openai",
    spec={
        "__type__": "kotaemon.embeddings.OpenAIEmbeddings", 
        "model": "text-embedding-3-small"
    },
    default=True
)
```

Sources: [libs/ktem/ktem/embeddings/manager.py:155-209]()

## Provider Support Matrix

The system supports multiple AI providers with varying capabilities:

| Provider | LLM Support | Embedding Support | Reranking Support | Authentication |
|----------|-------------|-------------------|-------------------|----------------|
| OpenAI | ✅ GPT models | ✅ text-embedding-* | ❌ | API Key |
| Azure OpenAI | ✅ Deployed models | ✅ Deployed models | ❌ | API Key + Endpoint |
| Cohere | ✅ Command models | ✅ Embed models | ✅ Rerank models | API Key |
| Google | ✅ Gemini models | ✅ Text embedding | ❌ | API Key |
| Anthropic | ✅ Claude models | ❌ | ❌ | API Key |
| Mistral | ✅ Mistral models | ✅ mistral-embed | ❌ | API Key |
| VoyageAI | ❌ | ✅ Voyage models | ✅ Rerank models | API Key |
| Ollama | ✅ Local models | ✅ Local models | ❌ | Local API |
| FastEmbed | ❌ | ✅ Local models | ❌ | No authentication |

Sources: [flowsettings.py:232-317](), [libs/kotaemon/kotaemon/embeddings/__init__.py:16-30]()

---

# Page: Extension and Customization

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/build-push-docker.yaml](.github/workflows/build-push-docker.yaml)
- [Dockerfile](Dockerfile)
- [docs/pages/app/customize-flows.md](docs/pages/app/customize-flows.md)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/fastembed.py](libs/kotaemon/kotaemon/embeddings/fastembed.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/components.py](libs/ktem/ktem/components.py)
- [libs/ktem/ktem/embeddings/__init__.py](libs/ktem/ktem/embeddings/__init__.py)
- [libs/ktem/ktem/embeddings/db.py](libs/ktem/ktem/embeddings/db.py)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [scripts/download_pdfjs.sh](scripts/download_pdfjs.sh)
- [sso_app.py](sso_app.py)

</details>



This document explains the extension and customization capabilities of kotaemon, focusing on the `BaseComponent` system, custom pipeline creation, model management extensions, and plugin architecture. It covers how to extend the application with new reasoning pipelines, indexing strategies, and AI model providers.

For information about the overall architecture patterns, see [Architecture](#2). For details about LLM and embedding integration, see [LLM & Embedding Integration](#2.3).

## BaseComponent System

The kotaemon framework is built around the `BaseComponent` abstraction, which provides a standardized interface for creating extensible pipelines. All reasoning pipelines, indexing strategies, and AI model integrations inherit from this base class.

### Component Architecture

```mermaid
graph TB
    subgraph "Core Abstraction Layer"
        BC["BaseComponent"]
    end
    
    subgraph "Reasoning Pipeline Extensions"
        FQA["FullQAPipeline"]
        FDQA["FullDecomposeQAPipeline"] 
        RAP["ReactAgentPipeline"]
        RWAP["RewooAgentPipeline"]
    end
    
    subgraph "Indexing Pipeline Extensions"
        FI["FileIndex"]
        GRI["GraphRAGIndex"]
        LRI["LightRAGIndex"]
        NGRI["NanoGraphRAGIndex"]
    end
    
    subgraph "Model Provider Extensions"
        BE["BaseEmbeddings"]
        BLM["BaseLLM"]
        BR["BaseReranking"]
    end
    
    subgraph "Vendor Implementations"
        OAI["OpenAIEmbeddings"]
        AZ["AzureOpenAIEmbeddings"]
        CO["LCCohereEmbeddings"]
        HF["LCHuggingFaceEmbeddings"]
        FE["FastEmbedEmbeddings"]
    end
    
    BC --> FQA
    BC --> FDQA
    BC --> RAP
    BC --> RWAP
    BC --> FI
    BC --> GRI
    BC --> LRI
    BC --> NGRI
    BC --> BE
    BC --> BLM
    BC --> BR
    
    BE --> OAI
    BE --> AZ
    BE --> CO
    BE --> HF
    BE --> FE
```

**Sources:** [libs/ktem/ktem/components.py:11](), [docs/pages/app/customize-flows.md:19](), [flowsettings.py:319-324]()

### Component Interface Pattern

Components implement a standard interface with declarative parameters and a `run` method:

```mermaid
graph LR
    subgraph "Component Definition"
        CP["MyCustomPipeline"]
        CP --> P1["param1: str"]
        CP --> P2["param2: int"] 
        CP --> P3["sub_component: BaseComponent"]
        CP --> RM["run(inputs) -> outputs"]
    end
    
    subgraph "Runtime Execution"
        RM --> IL["Input Validation"]
        IL --> PL["Pipeline Logic"]
        PL --> RO["Return Output"]
    end
    
    subgraph "Configuration"
        CS["Component Spec"]
        CS --> ST["__type__: module.path.ClassName"]
        CS --> PP["param1: value1"]
        CS --> PP2["param2: value2"]
    end
    
    CP -.-> CS
```

**Sources:** [docs/pages/app/customize-flows.md:27-37](), [libs/ktem/ktem/components.py:39]()

## Custom Pipeline Creation

### Reasoning Pipeline Extension

Reasoning pipelines process user questions and generate responses with citations. They must implement the standard reasoning interface:

```mermaid
sequenceDiagram
    participant U as "User Input"
    participant RP as "ReasoningPipeline"
    participant LM as "LLM Manager" 
    participant EM as "Embedding Manager"
    participant VS as "VectorStore"
    participant RO as "Report Output"
    
    U->>RP: "run(question, history, **kwargs)"
    RP->>EM: "Get embedding model"
    RP->>VS: "Retrieve relevant documents"
    RP->>LM: "Get LLM for generation"
    RP->>RO: "report_output({'output': text})"
    RP->>RO: "report_output({'evidence': citations})"
    RP-->>U: "Document response"
```

The reasoning pipeline signature follows this pattern from [docs/pages/app/customize-flows.md:74-85]():

```python
def run(self, question: str, history: list, **kwargs) -> Document:
    """Answer the question
    
    Args:
        question: the user input
        history: the chat history [(user_msg1, bot_msg1), (user_msg2, bot_msg2)...]
    
    Returns:
        kotaemon.base.Document: the final answer
    """
```

**Sources:** [docs/pages/app/customize-flows.md:74-85](), [docs/pages/app/customize-flows.md:180-184](), [flowsettings.py:319-324]()

### Indexing Pipeline Extension

Indexing pipelines process documents and store them in retrievable formats:

```mermaid
graph LR
    subgraph "Indexing Pipeline Interface"
        IP["IndexingPipeline"]
        IP --> IDS["def run(file_paths, reindex=False)"]
    end
    
    subgraph "Processing Steps"
        IDS --> DP["Document Processing"]
        DP --> TS["Text Splitting"]
        TS --> EB["Embedding Generation"]
        EB --> ST["Storage"]
    end
    
    subgraph "Storage Backends"
        ST --> VS["VectorStore"]
        ST --> DS["DocumentStore"]
        ST --> FS["FileStorage"]
    end
```

**Sources:** [docs/pages/app/customize-flows.md:56-70](), [flowsettings.py:370-404]()

## Model Management Extensions

### Manager Pattern Architecture

The framework uses a manager pattern to handle multiple AI model providers dynamically:

```mermaid
graph TB
    subgraph "Manager Layer"
        EM["EmbeddingManager"]
        LM["LLMManager"] 
        RM["RerankingManager"]
    end
    
    subgraph "Database Storage"
        ET["EmbeddingTable"]
        LT["LLMTable"]
        RT["RerankingTable"]
    end
    
    subgraph "Model Instances"
        EM --> OAI["openai: OpenAIEmbeddings"]
        EM --> AZ["azure: AzureOpenAIEmbeddings"]
        EM --> CO["cohere: LCCohereEmbeddings"]
        EM --> LOCAL["ollama: OpenAIEmbeddings"]
    end
    
    subgraph "Vendor Classes"
        VC["_vendors: list[Type]"]
        VC --> OAIC["OpenAIEmbeddings"]
        VC --> AZC["AzureOpenAIEmbeddings"] 
        VC --> COC["LCCohereEmbeddings"]
        VC --> FEC["FastEmbedEmbeddings"]
    end
    
    EM --> ET
    LM --> LT
    RM --> RT
    EM --> VC
```

**Sources:** [libs/ktem/ktem/embeddings/manager.py:13-35](), [libs/ktem/ktem/embeddings/manager.py:55-78](), [libs/ktem/ktem/embeddings/db.py]()

### Adding New Model Providers

New model providers follow the mixin pattern established in [libs/kotaemon/kotaemon/embeddings/langchain_based.py:8-87]():

```mermaid
graph LR
    subgraph "Extension Pattern"
        BE["BaseEmbeddings"]
        LM["LCEmbeddingMixin"]
        NP["NewProviderEmbeddings"]
    end
    
    subgraph "Implementation Requirements"
        NP --> GLC["_get_lc_class()"]
        NP --> RUN["run(text)"]
        NP --> DUMP["dump()"]
        NP --> SPECS["specs(path)"]
    end
    
    subgraph "Registration"
        VM["_vendors list"]
        REG["Manager.load_vendors()"]
        VM --> NP
        REG --> VM
    end
    
    BE --> LM
    LM --> NP
    NP --> REG
```

The embedding manager automatically discovers vendor classes through the `load_vendors` method at [libs/ktem/ktem/embeddings/manager.py:55-78]().

**Sources:** [libs/kotaemon/kotaemon/embeddings/langchain_based.py:8-87](), [libs/ktem/ktem/embeddings/manager.py:55-78](), [libs/kotaemon/kotaemon/embeddings/__init__.py]()

## Registration and Configuration

### Configuration-Driven Extension

Extensions are registered through the `flowsettings.py` configuration system:

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV[".env files"]
        FS["flowsettings.py"]
        DB["SQLite Database"]
    end
    
    subgraph "Model Specifications"
        KH_LLMS["KH_LLMS"]
        KH_EMBEDDINGS["KH_EMBEDDINGS"]
        KH_RERANKINGS["KH_RERANKINGS"]
        KH_REASONINGS["KH_REASONINGS"]
        KH_INDEX_TYPES["KH_INDEX_TYPES"]
    end
    
    subgraph "Dynamic Loading"
        DL["theflow.utils.modules.deserialize"]
        SPEC["{'__type__': 'module.path.Class', 'param': 'value'}"]
        INST["Component Instance"]
    end
    
    ENV --> FS
    FS --> KH_LLMS
    FS --> KH_EMBEDDINGS
    FS --> KH_RERANKINGS
    FS --> KH_REASONINGS
    FS --> KH_INDEX_TYPES
    
    KH_LLMS --> SPEC
    KH_EMBEDDINGS --> SPEC
    SPEC --> DL
    DL --> INST
```

Model specifications use the `__type__` pattern for dynamic instantiation. For example, from [flowsettings.py:114-126]():

```json
{
  "__type__": "kotaemon.llms.AzureChatOpenAI",
  "temperature": 0,
  "azure_endpoint": "...",
  "api_key": "...",
  "azure_deployment": "..."
}
```

**Sources:** [flowsettings.py:92-107](), [flowsettings.py:148-173](), [flowsettings.py:319-324](), [flowsettings.py:370-404]()

### Runtime Configuration Management

The setup system demonstrates dynamic model configuration through [libs/ktem/ktem/pages/setup.py:189-333]():

```mermaid
sequenceDiagram
    participant UI as "Setup UI"
    participant SM as "Setup Manager"
    participant MM as "Model Managers"
    participant DB as "Database"
    
    UI->>SM: "update_model(api_key, provider)"
    SM->>MM: "manager.update(name, spec, default)"
    MM->>DB: "Save model configuration"
    MM->>MM: "Reload model pool"
    SM->>SM: "Test model connection"
    SM-->>UI: "Success/failure feedback"
```

**Sources:** [libs/ktem/ktem/pages/setup.py:189-333](), [libs/ktem/ktem/embeddings/manager.py:155-174]()

## Plugin Architecture Patterns

### Component Specification System

The framework uses a specification-based plugin system where components are defined by their module path and parameters:

```mermaid
graph LR
    subgraph "Plugin Definition"
        PS["Plugin Specification"]
        PS --> MT["__type__: str"]
        PS --> PP["parameters: dict"]
    end
    
    subgraph "Dynamic Loading"
        DL["deserialize(spec)"]
        MT --> IL["import_dotted_string"]
        IL --> CL["Class Loading"]
        PP --> IN["Instance Creation"]
        CL --> IN
    end
    
    subgraph "Registration Points"
        KR["KH_REASONINGS"]
        KI["KH_INDEX_TYPES"] 
        KE["KH_EMBEDDINGS"]
        KL["KH_LLMS"]
    end
    
    IN --> KR
    IN --> KI
    IN --> KE
    IN --> KL
```

This pattern enables hot-swappable components without code changes, supporting different reasoning strategies, indexing approaches, and model providers through configuration.

**Sources:** [libs/ktem/ktem/components.py:21-36](), [flowsettings.py:319-324](), [flowsettings.py:370-404]()

### Extension Point Discovery

The application discovers available extensions through multiple mechanisms:

1. **Static Registration**: Predefined lists in `flowsettings.py`
2. **Dynamic Discovery**: Vendor classes through manager `load_vendors` methods
3. **Database Storage**: Persistent model configurations
4. **Environment Variables**: Runtime configuration overrides

This multi-layered approach enables both built-in extensions and user-defined customizations while maintaining system flexibility.

**Sources:** [flowsettings.py:356-373](), [libs/ktem/ktem/embeddings/manager.py:22-35](), [libs/ktem/ktem/embeddings/manager.py:55-78]()

---

# Page: RAG Pipeline

# RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/index/base.py](libs/ktem/ktem/index/base.py)
- [libs/ktem/ktem/index/file/base.py](libs/ktem/ktem/index/file/base.py)
- [libs/ktem/ktem/index/file/index.py](libs/ktem/ktem/index/file/index.py)
- [libs/ktem/ktem/index/file/pipelines.py](libs/ktem/ktem/index/file/pipelines.py)
- [libs/ktem/ktem/index/file/ui.py](libs/ktem/ktem/index/file/ui.py)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/requirements.txt](libs/ktem/requirements.txt)
- [scripts/migrate/migrate_chroma_db.py](scripts/migrate/migrate_chroma_db.py)

</details>



This document covers the Retrieval-Augmented Generation (RAG) pipeline implementation in kotaemon, including document processing, indexing, retrieval, and answer generation components. The RAG pipeline enables the system to answer questions by retrieving relevant document chunks and using them as context for language model generation.

For information about the chat user interface that invokes the RAG pipeline, see [Chat Interface](#4.1). For details about document processing and indexing strategies, see [Document Processing & Indexing](#3.1). For GraphRAG-specific implementations, see [GraphRAG Implementation](#3.3).

## Pipeline Architecture Overview

The RAG pipeline in kotaemon follows a modular architecture centered around the `FullQAPipeline` class, which orchestrates the entire question-answering process from document retrieval to answer generation.

### Core RAG Flow

```mermaid
graph TB
    User["User Question"] --> ChatPage["ChatPage.chat_fn()"]
    ChatPage --> Pipeline["FullQAPipeline.stream()"]
    
    Pipeline --> QueryProcessing["AddQueryContextPipeline"]
    QueryProcessing --> Retrieval["DocumentRetrievalPipeline.run()"]
    
    Retrieval --> VectorStore["BaseVectorStore"]
    Retrieval --> DocStore["BaseDocumentStore"]
    
    VectorStore --> Evidence["PrepareEvidencePipeline"]
    DocStore --> Evidence
    
    Evidence --> Answering["AnswerWithContextPipeline"]
    Answering --> LLM["ChatLLM"]
    
    LLM --> Citations["prepare_citations()"]
    Citations --> Response["Streamed Response"]
```

**RAG Pipeline Core Components Flow**

The pipeline processes user questions through retrieval, evidence preparation, and answer generation stages, with each component handling specific aspects of the RAG workflow.

Sources: [libs/ktem/ktem/reasoning/simple.py:86-331](), [libs/ktem/ktem/pages/chat/__init__.py:424-547]()

### Main Pipeline Classes

```mermaid
classDiagram
    class FullQAPipeline {
        +retrievers: list[BaseComponent]
        +evidence_pipeline: PrepareEvidencePipeline
        +answering_pipeline: AnswerWithContextPipeline
        +add_query_context: AddQueryContextPipeline
        +stream(message, conv_id, history)
        +retrieve(message, history)
        +show_citations_and_addons()
    }
    
    class DocumentRetrievalPipeline {
        +embedding: BaseEmbeddings
        +rerankers: Sequence[BaseReranking]
        +vector_retrieval: VectorRetrieval
        +top_k: int
        +retrieval_mode: str
        +run(text, doc_ids)
        +generate_relevant_scores()
    }
    
    class IndexPipeline {
        +loader: BaseReader
        +splitter: BaseSplitter
        +vector_indexing: VectorIndexing
        +handle_docs(docs, file_id, file_name)
        +stream(file_path, reindex)
    }
    
    class ChatPage {
        +chat_fn()
        +submit_msg()
        +reasoning_type: Dropdown
        +model_type: Dropdown
    }
    
    FullQAPipeline --> DocumentRetrievalPipeline : uses
    DocumentRetrievalPipeline --> IndexPipeline : retrieves from
    ChatPage --> FullQAPipeline : invokes
```

**Core RAG Pipeline Class Relationships**

The class hierarchy shows how the chat interface invokes reasoning pipelines, which use retrieval components that access indexed documents.

Sources: [libs/ktem/ktem/reasoning/simple.py:86-473](), [libs/ktem/ktem/index/file/pipelines.py:80-326](), [libs/ktem/ktem/pages/chat/__init__.py:200-978]()

## Document Retrieval Process

The retrieval process is handled primarily by the `DocumentRetrievalPipeline` class, which implements hybrid search combining vector similarity and text-based retrieval.

### Retrieval Pipeline Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Vector Retrieval | `VectorRetrieval` | Semantic similarity search using embeddings |
| Text Retrieval | Built into retrieval_mode | Keyword-based search |
| Reranking | `BaseReranking` | Re-score and filter retrieved documents |
| LLM Scoring | `LLMTrulensScoring` | Generate relevance scores using LLM |

The retrieval process supports multiple modes configured via the `retrieval_mode` parameter: `"vector"`, `"text"`, or `"hybrid"`.

```mermaid
sequenceDiagram
    participant QA as "FullQAPipeline"
    participant DR as "DocumentRetrievalPipeline"
    participant VR as "VectorRetrieval"
    participant VS as "VectorStore"
    participant DS as "DocStore"
    participant RR as "Rerankers"
    
    QA->>DR: run(text="user question", doc_ids=selected_files)
    DR->>DR: filter doc_ids to chunk_ids via SQL
    DR->>VR: retrieve with filters and scope
    VR->>VS: query embeddings
    VR->>DS: get document text
    VR->>RR: rerank documents
    RR-->>DR: scored documents
    DR-->>QA: list[RetrievedDocument]
```

**Document Retrieval Sequence**

The retrieval pipeline filters documents by selected files, performs vector/text search, and applies reranking to return the most relevant chunks.

Sources: [libs/ktem/ktem/index/file/pipelines.py:80-222](), [libs/ktem/ktem/reasoning/simple.py:108-164]()

### Retrieval Configuration

The `DocumentRetrievalPipeline.get_user_settings()` method defines configurable parameters:

- `num_retrieval`: Number of chunks to retrieve (default: 10)
- `retrieval_mode`: Search strategy - "vector", "text", or "hybrid"
- `prioritize_table`: Include table context from surrounding pages
- `mmr`: Use Maximum Marginal Relevance for diversity
- `use_reranking`: Enable document reranking
- `use_llm_reranking`: Enable LLM-based relevance scoring

Sources: [libs/ktem/ktem/index/file/pipelines.py:224-278]()

## Answer Generation Pipeline

The answer generation process is handled by the `AnswerWithContextPipeline`, which takes retrieved documents and generates responses using language models.

### Evidence Preparation

```mermaid
graph LR
    Docs["Retrieved Documents"] --> Evidence["PrepareEvidencePipeline"]
    Evidence --> TextEvidence["evidence_mode, evidence, images"]
    
    TextEvidence --> Template["QA Template"]
    Template --> LLM["ChatLLM"]
    
    LLM --> Stream["Streamed Response"]
    Stream --> Citations["Citation Processing"]
    Citations --> Final["Final Answer with Citations"]
```

**Evidence Processing and Answer Generation**

Retrieved documents are processed into evidence context, combined with the question in a template, and fed to the language model for answer generation.

The `PrepareEvidencePipeline` converts `RetrievedDocument` objects into structured evidence that includes:
- Text content organized by document chunks
- Image content for multimodal processing  
- Metadata for citation generation

Sources: [libs/ktem/ktem/reasoning/simple.py:295-296](), [libs/kotaemon/kotaemon/indices/qa/format_context.py]()

### Language Model Integration

The pipeline supports multiple language models through the `ChatLLM` interface:

```python
# From FullQAPipeline.get_pipeline()
llm = llms.get(llm_name, llms.get_default())
answer_pipeline.llm = llm
answer_pipeline.citation_pipeline.llm = llm
```

Key configuration parameters:
- `system_prompt`: System instructions for the LLM
- `qa_template`: Template combining question and evidence context
- `enable_citation`: Whether to generate citations
- `enable_mindmap`: Whether to create mindmap outputs
- `lang`: Response language setting

Sources: [libs/ktem/ktem/reasoning/simple.py:341-395]()

## Chat Interface Integration

The RAG pipeline integrates with the chat interface through the `ChatPage` class, which manages conversation flow and invokes reasoning pipelines.

### Chat Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "ChatPage"
    participant Control as "ConversationControl"
    participant Pipeline as "FullQAPipeline"
    participant DB as "Database"
    
    User->>UI: submit_msg(chat_input)
    UI->>UI: extract file references (@filename)
    UI->>UI: extract URLs
    UI->>Control: create/select conversation
    Control->>DB: persist conversation
    UI->>Pipeline: stream(message, conv_id, history)
    Pipeline-->>UI: yield Document chunks
    UI->>UI: update chat interface
    UI->>DB: persist_data_source()
```

**Chat Interface RAG Integration**

The chat interface handles message submission, file selection, conversation management, and streams responses from the RAG pipeline back to the user.

### Message Processing Features

The chat interface supports several input processing features:

1. **File References**: Users can reference files using `@filename` syntax
2. **URL Processing**: Automatic URL detection and indexing
3. **Web Search**: Special `@web_search` command integration
4. **Multimodal Input**: File uploads and images in chat

The `submit_msg()` method processes these inputs using regex patterns and updates the file selector state accordingly.

Sources: [libs/ktem/ktem/pages/chat/__init__.py:873-978](), [libs/ktem/ktem/utils/__init__.py:29]()

### Settings and Configuration

The chat interface provides runtime configuration through UI components:

| Setting | Component | Purpose |
|---------|-----------|---------|
| Reasoning Type | `reasoning_type` dropdown | Select reasoning pipeline |
| Model Selection | `model_type` dropdown | Choose language model |
| Language | `language` dropdown | Set response language |
| Citation Style | `citation` dropdown | Configure citation format |
| Mindmap Generation | `use_mindmap` checkbox | Enable mindmap creation |

These settings are passed to the `FullQAPipeline.get_pipeline()` method to configure the reasoning pipeline at runtime.

Sources: [libs/ktem/ktem/pages/chat/__init__.py:342-387](), [libs/ktem/ktem/reasoning/simple.py:341-395]()

## Pipeline Extensibility

The RAG pipeline architecture supports extensibility through base classes and configuration systems:

### Custom Reasoning Pipelines

New reasoning pipelines can be implemented by extending `BaseReasoning` and implementing required methods:

- `stream()`: Main processing method that yields response chunks
- `get_pipeline()`: Factory method for pipeline configuration  
- `get_user_settings()`: Define configurable parameters
- `get_info()`: Provide pipeline metadata

### Retriever Pipeline Customization

Custom retrievers extend `BaseFileIndexRetriever` and define:

- `run()`: Core retrieval logic
- `get_pipeline()`: Configuration factory
- `get_user_settings()`: Retrieval parameters

The system supports multiple retriever pipelines per index, configured through `FILE_INDEX_RETRIEVER_PIPELINES` settings.

Sources: [libs/ktem/ktem/reasoning/base.py](), [libs/ktem/ktem/index/file/base.py:7-35](), [libs/ktem/ktem/index/file/index.py:199-237]()

---

# Page: Document Processing & Indexing

# Document Processing & Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/kotaemon/kotaemon/indices/ingests/files.py](libs/kotaemon/kotaemon/indices/ingests/files.py)
- [libs/kotaemon/kotaemon/loaders/__init__.py](libs/kotaemon/kotaemon/loaders/__init__.py)
- [libs/kotaemon/kotaemon/loaders/azureai_document_intelligence_loader.py](libs/kotaemon/kotaemon/loaders/azureai_document_intelligence_loader.py)
- [libs/kotaemon/kotaemon/loaders/docling_loader.py](libs/kotaemon/kotaemon/loaders/docling_loader.py)
- [libs/kotaemon/kotaemon/loaders/utils/adobe.py](libs/kotaemon/kotaemon/loaders/utils/adobe.py)
- [libs/kotaemon/tests/test_reader.py](libs/kotaemon/tests/test_reader.py)
- [libs/kotaemon/tests/test_table_reader.py](libs/kotaemon/tests/test_table_reader.py)
- [libs/ktem/ktem/index/base.py](libs/ktem/ktem/index/base.py)
- [libs/ktem/ktem/index/file/base.py](libs/ktem/ktem/index/file/base.py)
- [libs/ktem/ktem/index/file/index.py](libs/ktem/ktem/index/file/index.py)
- [libs/ktem/ktem/index/file/pipelines.py](libs/ktem/ktem/index/file/pipelines.py)
- [libs/ktem/ktem/index/file/ui.py](libs/ktem/ktem/index/file/ui.py)
- [libs/ktem/requirements.txt](libs/ktem/requirements.txt)
- [scripts/migrate/migrate_chroma_db.py](scripts/migrate/migrate_chroma_db.py)

</details>



This document covers the document processing and indexing system in kotaemon, which handles the ingestion, parsing, chunking, embedding, and storage of documents for retrieval-augmented generation (RAG). The system supports multiple file formats, extraction methods, and storage backends to create searchable document indices.

For information about the chat interface and question answering that utilizes these indices, see [Chat and Question Answering](#3.2). For details about GraphRAG implementations that provide alternative indexing strategies, see [GraphRAG Implementation](#3.3).

## Architecture Overview

The document processing system follows a multi-stage pipeline architecture that transforms raw files into searchable vector and document stores.

```mermaid
graph TB
    subgraph "Input Sources"
        Files["Files<br/>(.pdf, .docx, .txt, etc.)"]
        URLs["Web URLs<br/>(HTTP/HTTPS)"]
        Text["Raw Text Content"]
    end
    
    subgraph "Document Loaders"
        PDFReader["PDFThumbnailReader"]
        UnstructuredReader["UnstructuredReader"]
        AdobeReader["AdobeReader"]
        AzureReader["AzureAIDocumentIntelligenceLoader"]
        DoclingReader["DoclingReader"]
        WebReader["WebReader"]
        OtherReaders["TxtReader, HtmlReader, etc."]
    end
    
    subgraph "Processing Pipeline"
        IndexPipeline["IndexPipeline"]
        DocumentIngestor["DocumentIngestor"]
        TokenSplitter["TokenSplitter"]
        VectorIndexing["VectorIndexing"]
    end
    
    subgraph "Storage Infrastructure"
        SQLiteDB[("SQLite DB<br/>Source & Index tables")]
        VectorStore[("Vector Store<br/>ChromaDB/LanceDB")]
        DocStore[("Document Store<br/>Text chunks")]
        FileStorage[("File Storage<br/>Original files")]
    end
    
    subgraph "Index Management"
        FileIndex["FileIndex"]
        IndexDocumentPipeline["IndexDocumentPipeline"]
        DocumentRetrievalPipeline["DocumentRetrievalPipeline"]
    end
    
    Files --> PDFReader
    Files --> UnstructuredReader
    URLs --> WebReader
    Text --> OtherReaders
    
    PDFReader --> IndexPipeline
    UnstructuredReader --> IndexPipeline
    AdobeReader --> IndexPipeline
    AzureReader --> IndexPipeline
    DoclingReader --> IndexPipeline
    WebReader --> IndexPipeline
    OtherReaders --> IndexPipeline
    
    IndexPipeline --> TokenSplitter
    TokenSplitter --> VectorIndexing
    VectorIndexing --> VectorStore
    VectorIndexing --> DocStore
    
    IndexPipeline --> SQLiteDB
    IndexPipeline --> FileStorage
    
    FileIndex --> IndexDocumentPipeline
    FileIndex --> DocumentRetrievalPipeline
    IndexDocumentPipeline --> IndexPipeline
```

**Sources:** [libs/ktem/ktem/index/file/index.py:24-489](), [libs/ktem/ktem/index/file/pipelines.py:328-838](), [libs/kotaemon/kotaemon/indices/ingests/files.py:61-138]()

## Document Ingestion Pipeline

The document ingestion process begins with the `DocumentIngestor` class and various reader implementations that handle different file formats.

### File Type Routing

The system uses a file extension-based routing mechanism to select appropriate readers:

```mermaid
graph LR
    subgraph "File Extension Mapping"
        PDF[".pdf"]
        DOCX[".docx"]
        XLSX[".xlsx"]
        TXT[".txt"]
        HTML[".html"]
        IMG[".png/.jpg/.tiff"]
        URLs["URLs"]
    end
    
    subgraph "Reader Selection"
        PDFReaders["PDFThumbnailReader<br/>AdobeReader<br/>AzureAIDocumentIntelligenceLoader<br/>DoclingReader"]
        UnstructuredReaderNode["UnstructuredReader"]
        PandasExcelReader["PandasExcelReader"]
        TxtReader["TxtReader"]
        HtmlReader["HtmlReader"]
        WebReaderNode["WebReader"]
    end
    
    subgraph "Processing Modes"
        Normal["Normal PDF parsing"]
        OCR["OCR extraction"]
        Multimodal["Multi-modal extraction<br/>(figures + tables)"]
    end
    
    PDF --> PDFReaders
    DOCX --> UnstructuredReaderNode
    XLSX --> PandasExcelReader
    TXT --> TxtReader
    HTML --> HtmlReader
    IMG --> UnstructuredReaderNode
    URLs --> WebReaderNode
    
    PDFReaders --> Normal
    PDFReaders --> OCR
    PDFReaders --> Multimodal
```

The default file extractor mapping is defined in `KH_DEFAULT_FILE_EXTRACTORS`:

| Extension | Reader Class | Purpose |
|-----------|--------------|---------|
| `.pdf` | `PDFThumbnailReader` | PDF with thumbnail extraction |
| `.docx`, `.pptx` | `UnstructuredReader` | Office documents |
| `.xlsx` | `PandasExcelReader` | Excel spreadsheets |
| `.txt`, `.md` | `TxtReader` | Plain text files |
| `.html` | `HtmlReader` | HTML documents |
| Images | `UnstructuredReader` | Image files with OCR |

**Sources:** [libs/kotaemon/kotaemon/indices/ingests/files.py:42-58](), [libs/ktem/ktem/index/file/pipelines.py:674-687]()

### Advanced PDF Processing

The system supports multiple PDF processing strategies through specialized readers:

```mermaid
graph TB
    subgraph "PDF Processing Options"
        Standard["Standard PDF Parsing<br/>PDFThumbnailReader"]
        Adobe["Adobe PDF Services<br/>AdobeReader"]
        Azure["Azure Document Intelligence<br/>AzureAIDocumentIntelligenceLoader"]
        Docling["Docling Processing<br/>DoclingReader"]
    end
    
    subgraph "Extraction Capabilities"
        Text["Text Content"]
        Tables["Table Detection<br/>& Conversion"]
        Figures["Figure Extraction<br/>& Captioning"]
        Layout["Layout Analysis"]
        Thumbnails["Page Thumbnails"]
    end
    
    subgraph "Multi-modal Features"
        VLMCaptioning["VLM Figure Captioning<br/>generate_single_figure_caption"]
        ImageCropping["Image Cropping<br/>crop_image"]
        Base64Encoding["Base64 Encoding"]
    end
    
    Standard --> Text
    Standard --> Thumbnails
    
    Adobe --> Text
    Adobe --> Tables
    Adobe --> Figures
    Adobe --> Layout
    
    Azure --> Text
    Azure --> Tables
    Azure --> Figures
    Azure --> Layout
    
    Docling --> Text
    Docling --> Tables
    Docling --> Figures
    Docling --> Layout
    
    Figures --> VLMCaptioning
    Figures --> ImageCropping
    Figures --> Base64Encoding
```

**Sources:** [libs/kotaemon/kotaemon/loaders/azureai_document_intelligence_loader.py:59-241](), [libs/kotaemon/kotaemon/loaders/docling_loader.py:14-233](), [libs/kotaemon/kotaemon/loaders/utils/adobe.py:205-222]()

## File Index Infrastructure

The `FileIndex` class provides the core infrastructure for document storage and retrieval, managing multiple storage backends and database tables.

### Database Schema

```mermaid
erDiagram
    Source {
        string id PK
        string name
        string path
        integer size
        datetime date_created
        string user
        json note
    }
    
    Index {
        integer id PK
        string source_id FK
        string target_id
        string relation_type
        string user
    }
    
    FileGroup {
        string id PK
        string name
        string user
        datetime date_created
        json data
    }
    
    Source ||--o{ Index : "source_id"
    FileGroup ||--o{ Source : "groups files"
```

The database tables are dynamically created based on the index ID:

- **Source Table**: `index__{id}__source` - Stores file metadata
- **Index Table**: `index__{id}__index` - Maps files to document/vector chunks  
- **FileGroup Table**: `index__{id}__group` - Groups files for organized retrieval

**Sources:** [libs/ktem/ktem/index/file/index.py:51-164]()

### Storage Backend Architecture

```mermaid
graph TB
    subgraph "FileIndex Resources"
        FileIndexClass["FileIndex<br/>(index.py)"]
        SourceTable["Source Table<br/>(SQLite)"]
        IndexTable["Index Table<br/>(SQLite)"]
        FileGroupTable["FileGroup Table<br/>(SQLite)"]
    end
    
    subgraph "Storage Components"
        VectorStore["BaseVectorStore<br/>get_vectorstore(f'index_{id}')"]
        DocStore["BaseDocumentStore<br/>get_docstore(f'index_{id}')"]
        FileStorage["File Storage<br/>filestorage_path/index_{id}"]
    end
    
    subgraph "Processing Pipelines"
        IndexingPipeline["IndexDocumentPipeline<br/>(configurable)"]
        RetrievalPipeline["DocumentRetrievalPipeline<br/>(configurable)"]
    end
    
    FileIndexClass --> SourceTable
    FileIndexClass --> IndexTable
    FileIndexClass --> FileGroupTable
    FileIndexClass --> VectorStore
    FileIndexClass --> DocStore
    FileIndexClass --> FileStorage
    
    FileIndexClass --> IndexingPipeline
    FileIndexClass --> RetrievalPipeline
    
    IndexingPipeline --> VectorStore
    IndexingPipeline --> DocStore
    IndexingPipeline --> FileStorage
    
    RetrievalPipeline --> VectorStore
    RetrievalPipeline --> DocStore
```

**Sources:** [libs/ktem/ktem/index/file/index.py:153-163](), [libs/ktem/ktem/index/file/index.py:440-488]()

## Document Processing Strategies

### Chunking and Splitting

The system uses the `TokenSplitter` to break documents into manageable chunks for embedding and retrieval:

```mermaid
graph LR
    subgraph "Document Splitting Process"
        InputDoc["Input Document"]
        TokenSplitter["TokenSplitter<br/>(chunk_size, chunk_overlap)"]
        Chunks["Document Chunks"]
    end
    
    subgraph "Splitting Parameters"
        ChunkSize["chunk_size: 1024<br/>(configurable)"]
        ChunkOverlap["chunk_overlap: 256<br/>(configurable)"]
        Separators["separators:<br/>['\\n\\n', '\\n', '.', ' ', '\\u200B']"]
    end
    
    subgraph "Metadata Enhancement"
        PageLabels["page_label"]
        FileInfo["file_name, file_id"]
        ThumbnailIDs["thumbnail_doc_id"]
        ContentType["type: text/table/image"]
    end
    
    InputDoc --> TokenSplitter
    TokenSplitter --> Chunks
    ChunkSize --> TokenSplitter
    ChunkOverlap --> TokenSplitter
    Separators --> TokenSplitter
    
    Chunks --> PageLabels
    Chunks --> FileInfo
    Chunks --> ThumbnailIDs
    Chunks --> ContentType
```

**Sources:** [libs/ktem/ktem/index/file/pipelines.py:755-762](), [libs/ktem/ktem/index/file/pipelines.py:372-382]()

### Multi-modal Content Handling

The indexing pipeline handles different content types with specialized processing:

```mermaid
graph TB
    subgraph "Content Type Processing"
        InputDocs["Input Documents"]
        ContentRouter["Content Type Router<br/>(handle_docs)"]
    end
    
    subgraph "Content Categories"
        TextDocs["Text Documents<br/>type: 'text'"]
        TableDocs["Table Documents<br/>type: 'table'"]
        ImageDocs["Image Documents<br/>type: 'image'"]
        ThumbnailDocs["Thumbnail Documents<br/>type: 'thumbnail'"]
    end
    
    subgraph "Processing Paths"
        TextSplitting["Token Splitting<br/>apply splitter"]
        TablePreservation["Table Preservation<br/>maintain structure"]
        ImageIndexing["Image Indexing<br/>with captions"]
        ThumbnailMapping["Thumbnail Mapping<br/>page_label linkage"]
    end
    
    subgraph "Storage Operations"
        DocStoreAdd["DocStore Addition<br/>add_to_docstore"]
        VectorStoreAdd["VectorStore Addition<br/>add_to_vectorstore"]
        IndexRecording["Index Recording<br/>SQL table updates"]
    end
    
    InputDocs --> ContentRouter
    ContentRouter --> TextDocs
    ContentRouter --> TableDocs
    ContentRouter --> ImageDocs
    ContentRouter --> ThumbnailDocs
    
    TextDocs --> TextSplitting
    TableDocs --> TablePreservation
    ImageDocs --> ImageIndexing
    ThumbnailDocs --> ThumbnailMapping
    
    TextSplitting --> DocStoreAdd
    TablePreservation --> DocStoreAdd
    ImageIndexing --> DocStoreAdd
    ThumbnailMapping --> DocStoreAdd
    
    DocStoreAdd --> VectorStoreAdd
    VectorStoreAdd --> IndexRecording
```

**Sources:** [libs/ktem/ktem/index/file/pipelines.py:352-422](), [libs/ktem/ktem/index/file/pipelines.py:424-463]()

## Retrieval Pipeline

The `DocumentRetrievalPipeline` handles querying the indexed documents with various retrieval strategies.

### Retrieval Flow

```mermaid
graph TB
    subgraph "Query Processing"
        UserQuery["User Query"]
        DocConstraints["Document ID Constraints<br/>(selected files/groups)"]
        RetrievalKwargs["Retrieval Configuration<br/>(filters, scope, mode)"]
    end
    
    subgraph "Vector Retrieval"
        VectorRetrieval["VectorRetrieval<br/>(embedding, vector_store, doc_store)"]
        FilterConstruction["MetadataFilters<br/>file_id IN selected_docs"]
        RetrievalModes["Retrieval Modes<br/>vector/text/hybrid/MMR"]
    end
    
    subgraph "Document Enhancement"
        BaseDocuments["Retrieved Documents"]
        TableExtraction["Table Extraction<br/>(get_extra_table)"]
        LLMScoring["LLM Relevance Scoring<br/>(LLMTrulensScoring)"]
        Reranking["Document Reranking<br/>(reranking models)"]
    end
    
    subgraph "Final Output"
        RetrievedDocuments["RetrievedDocument[]<br/>with scores and metadata"]
    end
    
    UserQuery --> VectorRetrieval
    DocConstraints --> FilterConstruction
    RetrievalKwargs --> VectorRetrieval
    FilterConstruction --> VectorRetrieval
    
    VectorRetrieval --> RetrievalModes
    RetrievalModes --> BaseDocuments
    
    BaseDocuments --> TableExtraction
    TableExtraction --> LLMScoring
    LLMScoring --> Reranking
    Reranking --> RetrievedDocuments
```

**Sources:** [libs/ktem/ktem/index/file/pipelines.py:80-326](), [libs/ktem/ktem/index/file/pipelines.py:144-211]()

## User Interface Components

The file indexing system provides comprehensive UI components for document management through the `FileIndexPage` class.

### File Management Interface

```mermaid
graph TB
    subgraph "Upload Interface"
        FileUpload["File Upload<br/>File() component"]
        URLInput["URL Input<br/>Textbox for web links"]
        AdvancedOptions["Advanced Options<br/>reindex checkbox"]
        UploadButton["Upload and Index<br/>Button trigger"]
    end
    
    subgraph "File List Management"
        FilterBox["Filter Textbox<br/>case-insensitive search"]
        FileListTable["DataFrame<br/>id, name, size, tokens, loader, date"]
        FileSelection["File Selection<br/>click interaction"]
        ChunkViewer["Chunk Viewer<br/>collapsible HTML content"]
    end
    
    subgraph "File Operations"
        DeleteButton["Delete Button<br/>single file removal"]
        DownloadButton["Download Button<br/>zip export"]
        ChatButton["Go to Chat<br/>navigation"]
        SelectAllButton["Delete All<br/>bulk operations"]
    end
    
    subgraph "Group Management"
        GroupList["Group DataFrame<br/>id, name, files, date"]
        GroupCreation["Add Group<br/>file organization"]
        GroupSelector["File Dropdown<br/>multi-select"]
        GroupOperations["Save/Delete/Chat<br/>group actions"]
    end
    
    FileUpload --> UploadButton
    URLInput --> UploadButton
    AdvancedOptions --> UploadButton
    UploadButton --> FileListTable
    
    FilterBox --> FileListTable
    FileListTable --> FileSelection
    FileSelection --> ChunkViewer
    
    FileSelection --> DeleteButton
    FileSelection --> DownloadButton
    FileSelection --> ChatButton
    
    FileListTable --> SelectAllButton
    
    GroupList --> GroupCreation
    GroupCreation --> GroupSelector
    GroupSelector --> GroupOperations
```

**Sources:** [libs/ktem/ktem/index/file/ui.py:131-341](), [libs/ktem/ktem/index/file/ui.py:726-1030]()

The UI supports both individual file management and group-based organization, with real-time progress tracking during upload and indexing operations. The interface integrates with the chat system to enable direct navigation from indexed documents to question-answering workflows.

**Sources:** [libs/ktem/ktem/index/file/ui.py:594-725]()

---

# Page: Chat and Question Answering

# Chat and Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/kotaemon/kotaemon/indices/qa/citation_qa.py](libs/kotaemon/kotaemon/indices/qa/citation_qa.py)
- [libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py](libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py)
- [libs/kotaemon/kotaemon/indices/qa/utils.py](libs/kotaemon/kotaemon/indices/qa/utils.py)
- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/assets/js/pdf_viewer.js](libs/ktem/ktem/assets/js/pdf_viewer.js)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/ktem/utils/render.py](libs/ktem/ktem/utils/render.py)

</details>



This document explains the chat interface and question answering system in kotaemon, covering the conversation interface, reasoning pipelines, document retrieval, and answer generation process. This system coordinates user interactions with the RAG pipeline to provide contextual responses based on indexed documents.

For document processing and indexing operations, see [Document Processing & Indexing](#3.1). For GraphRAG-specific implementations, see [GraphRAG Implementation](#3.3).

## System Architecture

The chat and question answering system consists of several interconnected components that handle user input, document retrieval, reasoning, and response generation.

### Core Components Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        ChatPage["ChatPage<br/>Main Controller"]
        ChatPanel["ChatPanel<br/>UI Components"]
        ConversationControl["ConversationControl<br/>Session Management"]
    end
    
    subgraph "Processing Pipeline"
        FullQAPipeline["FullQAPipeline<br/>Main Reasoning"]
        VectorRetrieval["VectorRetrieval<br/>Document Search"]
        PrepareEvidencePipeline["PrepareEvidencePipeline<br/>Context Preparation"]
        AnswerWithContextPipeline["AnswerWithContextPipeline<br/>Answer Generation"]
    end
    
    subgraph "Supporting Systems"
        CitationPipeline["CitationPipeline<br/>Evidence Linking"]
        CreateCitationVizPipeline["CreateCitationVizPipeline<br/>Visualization"]
        SuggestFollowupQuesPipeline["SuggestFollowupQuesPipeline<br/>Chat Suggestions"]
    end
    
    subgraph "Data Layer"
        VectorStore[("VectorStore<br/>Embeddings")]
        DocStore[("DocStore<br/>Documents")]
        ConversationDB[("Conversation<br/>Database")]
    end
    
    ChatPage --> ChatPanel
    ChatPage --> ConversationControl
    ChatPage --> FullQAPipeline
    
    FullQAPipeline --> VectorRetrieval
    FullQAPipeline --> PrepareEvidencePipeline
    FullQAPipeline --> AnswerWithContextPipeline
    
    VectorRetrieval --> VectorStore
    VectorRetrieval --> DocStore
    
    AnswerWithContextPipeline --> CitationPipeline
    FullQAPipeline --> CreateCitationVizPipeline
    ChatPage --> SuggestFollowupQuesPipeline
    
    ConversationControl --> ConversationDB
```

**Sources:** [libs/ktem/ktem/pages/chat/__init__.py:200-216](), [libs/ktem/ktem/reasoning/simple.py:86-106]()

### Chat Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel
    participant ChatPage
    participant FullQAPipeline
    participant VectorRetrieval
    participant LLM
    participant UI
    
    User->>ChatPanel: "Submit message"
    ChatPanel->>ChatPage: "submit_msg()"
    
    Note over ChatPage: "Process input, handle @file refs, URLs"
    ChatPage->>ChatPage: "parse file references"
    ChatPage->>ChatPage: "extract URLs"
    ChatPage->>ChatPage: "create conversation if needed"
    
    ChatPage->>FullQAPipeline: "stream(message, conv_id, history)"
    
    Note over FullQAPipeline: "Document Retrieval Phase"
    FullQAPipeline->>VectorRetrieval: "retrieve(message, history)"
    VectorRetrieval-->>FullQAPipeline: "relevant documents"
    
    Note over FullQAPipeline: "Evidence Preparation"
    FullQAPipeline->>FullQAPipeline: "evidence_pipeline(docs)"
    
    Note over FullQAPipeline: "Answer Generation"
    FullQAPipeline->>LLM: "stream answer with context"
    LLM-->>FullQAPipeline: "streaming response"
    FullQAPipeline-->>UI: "stream answer tokens"
    
    Note over FullQAPipeline: "Citation & Visualization"
    FullQAPipeline->>FullQAPipeline: "prepare_citations()"
    FullQAPipeline->>FullQAPipeline: "create_citation_viz()"
    FullQAPipeline-->>UI: "citations and evidence"
    
    UI-->>User: "Complete response with citations"
```

**Sources:** [libs/ktem/ktem/pages/chat/__init__.py:873-978](), [libs/ktem/ktem/reasoning/simple.py:281-331]()

## Chat Interface Components

### ChatPage Controller

The `ChatPage` class serves as the main controller that coordinates all chat-related functionality, including UI components, conversation management, and pipeline orchestration.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ChatPanel` | Message input/output UI | `submit_msg()` |
| `ConversationControl` | Session management | `new_conv()`, `select_conv()` |
| `ChatSuggestion` | Follow-up questions | `suggest_chat_conv()` |
| `ReportIssue` | User feedback | `report()` |

The chat interface supports multiple input types:
- **Plain text messages**
- **File references** using `@filename` syntax
- **URL processing** for direct document ingestion  
- **Web search** using `@web` command
- **Multimodal input** with image attachments

**Sources:** [libs/ktem/ktem/pages/chat/__init__.py:217-271](), [libs/ktem/ktem/pages/chat/chat_panel.py:21-48]()

### Message Processing Pipeline

```mermaid
graph LR
    Input["User Input"] --> Parse["parse_input()"]
    Parse --> FileRefs["extract @file references"]
    Parse --> URLs["extract URLs"]  
    Parse --> Commands["detect @web command"]
    
    FileRefs --> IndexFiles["add to file selector"]
    URLs --> QuickIndex["quick_indexing_url_fn()"]
    Commands --> WebSearch["WebSearch execution"]
    
    IndexFiles --> Context["build context"]
    QuickIndex --> Context
    WebSearch --> Context
    
    Context --> QAPipeline["FullQAPipeline.stream()"]
```

**Sources:** [libs/ktem/ktem/pages/chat/__init__.py:895-943](), [libs/ktem/ktem/utils/__init__.py:29-31]()

## Question Answering Pipeline

### FullQAPipeline Architecture

The `FullQAPipeline` class implements the core reasoning logic that transforms user questions into contextual answers through document retrieval and LLM generation.

```mermaid
graph TB
    subgraph "Pipeline Components"
        AddQueryContext["AddQueryContextPipeline<br/>Context Enhancement"]
        Retrievers["retrievers[]<br/>Document Retrieval"]
        EvidencePipeline["PrepareEvidencePipeline<br/>Context Formatting"]
        AnsweringPipeline["AnswerWithContextPipeline<br/>LLM Generation"]
    end
    
    subgraph "Optional Components"
        RewritePipeline["RewriteQuestionPipeline<br/>Query Optimization"]
        CitationViz["CreateCitationVizPipeline<br/>Embedding Visualization"]
    end
    
    Question["User Question"] --> AddQueryContext
    AddQueryContext --> Retrievers
    Question --> RewritePipeline
    RewritePipeline --> Retrievers
    
    Retrievers --> EvidencePipeline
    EvidencePipeline --> AnsweringPipeline
    AnsweringPipeline --> Citations["Citation Processing"]
    AnsweringPipeline --> Mindmap["Mindmap Generation"]
    
    Citations --> CitationViz
    CitationViz --> FinalOutput["Complete Response"]
    Mindmap --> FinalOutput
```

**Sources:** [libs/ktem/ktem/reasoning/simple.py:86-106](), [libs/ktem/ktem/reasoning/simple.py:334-395]()

### Retrieval Process

The document retrieval process supports multiple search strategies and reranking mechanisms:

| Retrieval Mode | Description | Implementation |
|----------------|-------------|----------------|
| `vector` | Semantic similarity search | Uses embeddings and vector store |
| `text` | Full-text keyword search | Uses document store queries |
| `hybrid` | Combined vector + text | Parallel execution with deduplication |

```mermaid
graph LR
    Query["Search Query"] --> VectorSearch["Vector Search<br/>embedding similarity"]
    Query --> TextSearch["Text Search<br/>keyword matching"]
    
    VectorSearch --> VectorResults["Vector Results"]
    TextSearch --> TextResults["Text Results"]
    
    VectorResults --> Combine["Combine & Deduplicate"]
    TextResults --> Combine
    
    Combine --> Rerank["Reranking Pipeline"]
    Rerank --> FilterDocs["Filter by top_k"]
    FilterDocs --> Thumbnails["Add Thumbnails"]
    Thumbnails --> FinalResults["Retrieved Documents"]
```

**Sources:** [libs/kotaemon/kotaemon/indices/vectorindex.py:134-303](), [libs/ktem/ktem/reasoning/simple.py:108-164]()

### Evidence Preparation

The `PrepareEvidencePipeline` processes retrieved documents into structured context for the LLM:

- **Content formatting** with metadata preservation
- **Image handling** for multimodal documents  
- **Context length management** based on model limits
- **Evidence quality scoring** using reranking models

**Sources:** [libs/kotaemon/kotaemon/indices/qa/format_context.py](), [libs/ktem/ktem/reasoning/simple.py:295-296]()

## Answer Generation Process

### LLM Integration

The answer generation uses the `AnswerWithContextPipeline` which supports:

- **Streaming responses** for real-time user feedback
- **Citation integration** with evidence linking
- **Multimodal processing** for text and image inputs
- **Conversation history** for context-aware responses

```mermaid
graph TB
    Context["Formatted Evidence"] --> SystemPrompt["Build System Prompt"]
    Question["User Question"] --> UserPrompt["Build User Message"]
    History["Conversation History"] --> Messages["Message History"]
    
    SystemPrompt --> LLMCall["ChatLLM.stream()"]
    UserPrompt --> LLMCall
    Messages --> LLMCall
    
    LLMCall --> StreamTokens["Stream Response Tokens"]
    StreamTokens --> ProcessThink["Process <think> tags"]
    ProcessThink --> FinalAnswer["Complete Answer"]
    
    FinalAnswer --> CitationGen["Citation Generation"]
    CitationGen --> MindmapGen["Mindmap Creation"]
    MindmapGen --> VizGen["Visualization Creation"]
```

**Sources:** [libs/kotaemon/kotaemon/indices/qa/citation_qa.py](), [libs/ktem/ktem/reasoning/simple.py:308-331]()

### Citation and Evidence Display

The system provides multiple ways to present evidence and citations:

| Citation Style | Description | Implementation |
|----------------|-------------|----------------|
| `highlight` | Evidence with highlighted references | Default citation pipeline |
| `inline` | Citations embedded in answer text | `AnswerWithInlineCitation` |
| `off` | No citation display | Citation disabled |

The citation process includes:
- **Evidence linking** to source documents
- **Relevance scoring** using LLM-based reranking
- **PDF navigation** with clickable references
- **Collapsible sections** for detailed evidence

**Sources:** [libs/ktem/ktem/reasoning/simple.py:223-275](), [libs/kotaemon/kotaemon/indices/qa/citation_qa.py]()

## Advanced Features

### Mindmap Generation

When enabled, the system creates visual mindmaps of the answer structure using Markmap:

```mermaid
graph LR
    Answer["Generated Answer"] --> ExtractMindmap["Extract mindmap metadata"]
    ExtractMindmap --> MarkdownFormat["Convert to Markdown"]
    MarkdownFormat --> MarkmapHTML["Generate Markmap HTML"]
    MarkmapHTML --> InteractiveViz["Interactive Visualization"]
    
    InteractiveViz --> Export["Export Functionality"]
    InteractiveViz --> Expand["Expand/Collapse Controls"]
```

**Sources:** [libs/ktem/ktem/reasoning/simple.py:166-204](), [libs/ktem/ktem/pages/chat/__init__.py:132-182]()

### Citation Visualization

The `CreateCitationVizPipeline` creates 2D projections of document embeddings for visual analysis:

- **UMAP dimensionality reduction** for embedding projection
- **Interactive Plotly charts** showing query-document relationships  
- **Color-coded categories** for different document types
- **Hover tooltips** with document content previews

**Sources:** [libs/ktem/ktem/utils/visualize_cited.py:27-142](), [libs/ktem/ktem/reasoning/simple.py:206-221]()

### Chat Suggestions

The system can generate follow-up questions based on the conversation context:

- **Context analysis** using conversation history
- **Question generation** via `SuggestFollowupQuesPipeline`
- **Interactive selection** with auto-population
- **Relevance filtering** based on document content

**Sources:** [libs/ktem/ktem/reasoning/prompt_optimization/suggest_followup_chat.py](), [libs/ktem/ktem/pages/chat/__init__.py:510-525]()

---

# Page: GraphRAG Implementation

# GraphRAG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/index/file/graph/__init__.py](libs/ktem/ktem/index/file/graph/__init__.py)
- [libs/ktem/ktem/index/file/graph/graph_index.py](libs/ktem/ktem/index/file/graph/graph_index.py)
- [libs/ktem/ktem/index/file/graph/light_graph_index.py](libs/ktem/ktem/index/file/graph/light_graph_index.py)
- [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py](libs/ktem/ktem/index/file/graph/lightrag_pipelines.py)
- [libs/ktem/ktem/index/file/graph/nano_graph_index.py](libs/ktem/ktem/index/file/graph/nano_graph_index.py)
- [libs/ktem/ktem/index/file/graph/nano_pipelines.py](libs/ktem/ktem/index/file/graph/nano_pipelines.py)
- [libs/ktem/ktem/index/file/graph/pipelines.py](libs/ktem/ktem/index/file/graph/pipelines.py)
- [settings.yaml.example](settings.yaml.example)

</details>



This document describes the GraphRAG (Graph Retrieval-Augmented Generation) implementation in kotaemon, which provides knowledge graph-based document retrieval and question answering capabilities. GraphRAG creates structured knowledge graphs from documents by extracting entities and relationships, enabling more sophisticated retrieval compared to traditional vector search.

For information about the broader RAG pipeline architecture, see [RAG Pipeline](#3). For document processing and indexing details, see [Document Processing & Indexing](#3.1).

## Architecture Overview

The GraphRAG implementation in kotaemon supports three different graph construction libraries, each with distinct capabilities and trade-offs:

```mermaid
graph TB
    subgraph "GraphRAG Index Types"
        GRAPHRAG["GraphRAGIndex<br/>Microsoft GraphRAG"]
        LIGHTRAG["LightRAGIndex<br/>LightRAG Library"]
        NANOGRAPHRAG["NanoGraphRAGIndex<br/>NanoGraphRAG Library"]
    end
    
    subgraph "Base Components"
        BASE_INDEX["BaseFileIndexIndexing"]
        BASE_RETRIEVER["BaseFileIndexRetriever"]
        GRAPH_INDEX_BASE["GraphRAGIndexingPipeline"]
    end
    
    subgraph "Indexing Pipelines"
        MS_INDEX["GraphRAGIndexingPipeline"]
        LIGHT_INDEX["LightRAGIndexingPipeline"]
        NANO_INDEX["NanoGraphRAGIndexingPipeline"]
    end
    
    subgraph "Retrieval Pipelines"
        MS_RETRIEVER["GraphRAGRetrieverPipeline"]
        LIGHT_RETRIEVER["LightRAGRetrieverPipeline"]
        NANO_RETRIEVER["NanoGraphRAGRetrieverPipeline"]
    end
    
    subgraph "Storage Layer"
        FILESTORAGE["File Storage<br/>KH_FILESTORAGE_PATH"]
        GRAPHRAG_DIR["graphrag/"]
        LIGHTRAG_DIR["lightrag/"]
        NANO_DIR["nano_graphrag/"]
        INDEX_DB["Index Database<br/>file-to-graph mapping"]
    end
    
    GRAPHRAG --> MS_INDEX
    GRAPHRAG --> MS_RETRIEVER
    LIGHTRAG --> LIGHT_INDEX
    LIGHTRAG --> LIGHT_RETRIEVER
    NANOGRAPHRAG --> NANO_INDEX
    NANOGRAPHRAG --> NANO_RETRIEVER
    
    MS_INDEX --> GRAPH_INDEX_BASE
    LIGHT_INDEX --> GRAPH_INDEX_BASE
    NANO_INDEX --> GRAPH_INDEX_BASE
    
    GRAPH_INDEX_BASE --> BASE_INDEX
    MS_RETRIEVER --> BASE_RETRIEVER
    LIGHT_RETRIEVER --> BASE_RETRIEVER
    NANO_RETRIEVER --> BASE_RETRIEVER
    
    MS_INDEX --> GRAPHRAG_DIR
    LIGHT_INDEX --> LIGHTRAG_DIR
    NANO_INDEX --> NANO_DIR
    
    GRAPHRAG_DIR --> FILESTORAGE
    LIGHTRAG_DIR --> FILESTORAGE
    NANO_DIR --> FILESTORAGE
    
    MS_INDEX --> INDEX_DB
    LIGHT_INDEX --> INDEX_DB
    NANO_INDEX --> INDEX_DB
```

Sources: [libs/ktem/ktem/index/file/graph/__init__.py:1-6](), [libs/ktem/ktem/index/file/graph/graph_index.py:1-37](), [libs/ktem/ktem/index/file/graph/light_graph_index.py:1-78](), [libs/ktem/ktem/index/file/graph/nano_graph_index.py:1-78]()

## Implementation Variants

### Microsoft GraphRAG

The original Microsoft GraphRAG implementation provides the most comprehensive features but requires external API keys and uses subprocess calls to the GraphRAG CLI.

| Feature | Details |
|---------|---------|
| **Class** | `GraphRAGIndexingPipeline`, `GraphRAGRetrieverPipeline` |
| **Dependencies** | `graphrag` package, OpenAI API key |
| **Storage Path** | `{KH_FILESTORAGE_PATH}/graphrag/{graph_id}` |
| **Search Modes** | Local search only |
| **Key Features** | Community detection, hierarchical reports, subprocess-based indexing |

### LightRAG

LightRAG provides a lightweight implementation with both local and global search capabilities.

| Feature | Details |
|---------|---------|
| **Class** | `LightRAGIndexingPipeline`, `LightRAGRetrieverPipeline` |
| **Dependencies** | `lightrag` package |
| **Storage Path** | `{KH_FILESTORAGE_PATH}/lightrag/{graph_id}` |
| **Search Modes** | Local, global, hybrid |
| **Key Features** | Incremental updates, async processing, customizable prompts |

### NanoGraphRAG

NanoGraphRAG offers a minimalist approach with efficient processing and community-based analysis.

| Feature | Details |
|---------|---------|
| **Class** | `NanoGraphRAGIndexingPipeline`, `NanoGraphRAGRetrieverPipeline` |
| **Dependencies** | `nano-graphrag` package |
| **Storage Path** | `{KH_FILESTORAGE_PATH}/nano_graphrag/{graph_id}` |
| **Search Modes** | Local, global |
| **Key Features** | Community reports, efficient processing, minimal dependencies |

Sources: [libs/ktem/ktem/index/file/graph/pipelines.py:47-48](), [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py:54-55](), [libs/ktem/ktem/index/file/graph/nano_pipelines.py:52-53]()

## Indexing Process

The indexing process transforms documents into knowledge graphs through entity extraction and relationship identification:

```mermaid
sequenceDiagram
    participant DOC as "Document Input"
    participant PIPELINE as "IndexingPipeline"
    participant LLM as "LLM Models"
    participant EMBED as "Embedding Models"
    participant STORAGE as "Graph Storage"
    participant DB as "Index Database"
    
    DOC->>PIPELINE: "stream(file_paths)"
    PIPELINE->>PIPELINE: "route() - disable splitter"
    PIPELINE->>PIPELINE: "store_file_id_with_graph_id()"
    PIPELINE->>DB: "Record file->graph mapping"
    
    PIPELINE->>PIPELINE: "call_graphrag_index(graph_id, docs)"
    PIPELINE->>LLM: "get_default_models_wrapper()"
    PIPELINE->>EMBED: "get_default_models_wrapper()"
    
    loop "Batch Processing"
        PIPELINE->>LLM: "Extract entities & relationships"
        LLM-->>PIPELINE: "Structured data"
        PIPELINE->>EMBED: "Generate embeddings"
        EMBED-->>PIPELINE: "Vector representations"
    end
    
    PIPELINE->>STORAGE: "Store graph data"
    STORAGE-->>PIPELINE: "Confirmation"
    PIPELINE-->>DOC: "yield progress updates"
```

### Key Implementation Details

**Model Integration**: All implementations use the same model wrapper pattern:

```python
# Common model setup across implementations
llm_func, embedding_func, default_llm, default_embedding = get_default_models_wrapper()
```

**Batch Processing**: Documents are processed in configurable batches to manage API rate limits:

```python
INDEX_BATCHSIZE = 4  # Default batch size

for doc_id in range(0, len(all_docs), self.index_batch_size):
    cur_docs = all_docs[doc_id : doc_id + self.index_batch_size]
    combined_doc = "\n".join(cur_docs)
    graphrag_func.insert(combined_doc)
```

**Incremental Updates**: LightRAG and NanoGraphRAG support incremental indexing:

```python
# Check if graph already exists
graph_file = input_path / "graph_chunk_entity_relation.graphml"
is_incremental = graph_file.exists()

# Only clear cache if it's a new graph
if not is_incremental:
    json_files = glob.glob(f"{input_path}/*.json")
    for json_file in json_files:
        os.remove(json_file)
```

Sources: [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py:324-403](), [libs/ktem/ktem/index/file/graph/nano_pipelines.py:312-391](), [libs/ktem/ktem/index/file/graph/pipelines.py:66-169]()

## Retrieval Process

GraphRAG retrieval involves querying the knowledge graph to find relevant entities, relationships, and communities:

```mermaid
graph TD
    subgraph "Query Processing"
        QUERY["User Query"]
        GRAPH_SEARCH["_build_graph_search()"]
        QUERY_PARAMS["QueryParam(mode, top_k)"]
    end
    
    subgraph "Graph Components"
        ENTITIES["entities_vdb<br/>Entity Vector Store"]
        RELATIONSHIPS["chunk_entity_relation_graph<br/>Relationship Graph"]
        COMMUNITIES["community_reports<br/>Community Summaries"]
        TEXT_UNITS["text_chunks<br/>Source Text"]
    end
    
    subgraph "Context Building"
        ENTITY_SEARCH["Entity Similarity Search"]
        REL_SEARCH["_find_most_related_edges_from_entities"]
        COMM_SEARCH["_find_most_related_community_from_entities"]
        TEXT_SEARCH["_find_most_related_text_unit_from_entities"]
    end
    
    subgraph "Output Formatting"
        CONTEXT_RECORDS["Context Records<br/>entities, relationships, sources"]
        GRAPH_VIZ["Graph Visualization<br/>create_knowledge_graph()"]
        DOCUMENTS["RetrievedDocument[]"]
    end
    
    QUERY --> GRAPH_SEARCH
    GRAPH_SEARCH --> QUERY_PARAMS
    QUERY_PARAMS --> ENTITY_SEARCH
    
    ENTITY_SEARCH --> ENTITIES
    ENTITIES --> REL_SEARCH
    ENTITIES --> COMM_SEARCH
    ENTITIES --> TEXT_SEARCH
    
    REL_SEARCH --> RELATIONSHIPS
    COMM_SEARCH --> COMMUNITIES
    TEXT_SEARCH --> TEXT_UNITS
    
    REL_SEARCH --> CONTEXT_RECORDS
    COMM_SEARCH --> CONTEXT_RECORDS
    TEXT_SEARCH --> CONTEXT_RECORDS
    
    CONTEXT_RECORDS --> GRAPH_VIZ
    CONTEXT_RECORDS --> DOCUMENTS
    GRAPH_VIZ --> DOCUMENTS
```

### Search Mode Implementation

**Local Search**: Focuses on entities directly related to the query:

```python
# Local search implementation
query_params = QueryParam(mode="local", only_need_context=True)
entities, relationships, sources = await lightrag_build_local_query_context(
    graphrag_func, text, query_params
)
```

**Global Search**: Provides broader context using community summaries:

```python
# Global search implementation  
query_params = QueryParam(mode="global", only_need_context=True)
context = graphrag_func.query(text, query_params)
```

**Context Record Formatting**: Results are structured into retrievable documents:

```python
def format_context_records(self, entities, relationships, sources):
    docs = []
    
    # Entities table
    header = "<b>Entities</b>\n"
    context = entities[["entity", "description"]].to_markdown(index=False)
    docs.append(self._to_document(header, context))
    
    # Relationships table
    header = "\n<b>Relationships</b>\n"
    context = relationships[["source", "target", "description"]].to_markdown(index=False)
    docs.append(self._to_document(header, context))
    
    return docs
```

Sources: [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py:506-551](), [libs/ktem/ktem/index/file/graph/nano_pipelines.py:502-549](), [libs/ktem/ktem/index/file/graph/pipelines.py:354-403]()

## Configuration and Settings

### User-Configurable Settings

Each GraphRAG implementation exposes settings through the `get_user_settings()` class method:

| Setting | LightRAG | NanoGraphRAG | Microsoft GraphRAG |
|---------|----------|--------------|-------------------|
| **Search Type** | local, global, hybrid | local, global | local only |
| **Batch Size** | Configurable | Configurable | Fixed |
| **Custom Prompts** | All prompts | All prompts | Not configurable |

### Environment Configuration

**Global GraphRAG Mode**: When `USE_GLOBAL_GRAPHRAG=true`, all files in a collection share the same graph:

```python
def store_file_id_with_graph_id(self, file_ids: list[str | None]):
    if not settings.USE_GLOBAL_GRAPHRAG:
        return super().store_file_id_with_graph_id(file_ids)
    
    # Use the collection-wide graph ID
    graph_id = self.collection_graph_id
```

**Microsoft GraphRAG Settings**: Supports custom configuration via `settings.yaml.example`:

```yaml
# Key configuration sections
llm:
  api_key: ${GRAPHRAG_API_KEY}
  type: openai_chat
  model: qwen2
  
embeddings:
  llm:
    api_base: http://localhost:11434/v1
    model: nomic-embed-text
    
entity_extraction:
  entity_types: [organization,person,geo,event]
  max_gleanings: 1
```

### Prompt Customization

LightRAG and NanoGraphRAG support runtime prompt modification:

```python
@classmethod
def get_user_settings(cls) -> dict:
    from lightrag.prompt import PROMPTS
    
    settings_dict.update({
        prompt_name: {
            "name": f"Prompt for '{prompt_name}'",
            "value": content,
            "component": "text",
        }
        for prompt_name, content in PROMPTS.items()
        if all(keyword not in prompt_name.lower() for keyword in blacklist_keywords)
    })
```

Sources: [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py:289-323](), [libs/ktem/ktem/index/file/graph/nano_pipelines.py:277-311](), [settings.yaml.example:1-160]()

## Storage and Data Management

### File System Organization

GraphRAG implementations use dedicated storage directories:

```
{KH_FILESTORAGE_PATH}/
├── graphrag/
│   └── {graph_id}/
│       ├── input/           # Source documents
│       ├── output/          # Generated graphs
│       └── settings.yaml    # Configuration
├── lightrag/
│   └── {graph_id}/
│       └── input/           # Graph data files
└── nano_graphrag/
    └── {graph_id}/
        └── input/           # Graph data files
```

### Database Integration

File-to-graph mappings are stored in the relational database:

```python
# Database schema for graph indexing
node = self.Index(
    source_id=file_id,      # Original file ID
    target_id=graph_id,     # Graph identifier
    relation_type="graph",  # Relationship type
)
```

### Graph Data Persistence

**LightRAG/NanoGraphRAG**: Store graph data in JSON and GraphML formats:
- `graph_chunk_entity_relation.graphml` - Main graph structure
- Various JSON files for entities, relationships, and embeddings

**Microsoft GraphRAG**: Uses Parquet files for structured data:
- `create_final_nodes.parquet` - Entity data
- `create_final_relationships.parquet` - Relationship data  
- `create_final_community_reports.parquet` - Community analysis

Sources: [libs/ktem/ktem/index/file/graph/pipelines.py:59-64](), [libs/ktem/ktem/index/file/graph/lightrag_pipelines.py:135-141](), [libs/ktem/ktem/index/file/graph/nano_pipelines.py:135-141]()

---

# Page: Reranking and Evidence Retrieval

# Reranking and Evidence Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pages/app/ext/user-management.md](docs/pages/app/ext/user-management.md)
- [libs/kotaemon/kotaemon/embeddings/tei_endpoint_embed.py](libs/kotaemon/kotaemon/embeddings/tei_endpoint_embed.py)
- [libs/kotaemon/kotaemon/indices/qa/citation_qa.py](libs/kotaemon/kotaemon/indices/qa/citation_qa.py)
- [libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py](libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py)
- [libs/kotaemon/kotaemon/indices/qa/utils.py](libs/kotaemon/kotaemon/indices/qa/utils.py)
- [libs/kotaemon/kotaemon/indices/rankings/cohere.py](libs/kotaemon/kotaemon/indices/rankings/cohere.py)
- [libs/kotaemon/kotaemon/rerankings/base.py](libs/kotaemon/kotaemon/rerankings/base.py)
- [libs/kotaemon/kotaemon/rerankings/cohere.py](libs/kotaemon/kotaemon/rerankings/cohere.py)
- [libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py](libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py)
- [libs/kotaemon/kotaemon/storages/docstores/lancedb.py](libs/kotaemon/kotaemon/storages/docstores/lancedb.py)
- [libs/ktem/ktem/assets/js/pdf_viewer.js](libs/ktem/ktem/assets/js/pdf_viewer.js)
- [libs/ktem/ktem/utils/render.py](libs/ktem/ktem/utils/render.py)

</details>



This document covers the reranking system that reorders retrieved documents by relevance score, and the evidence retrieval system that matches generated citations to source documents and presents them in the user interface. For document processing and initial retrieval, see [Document Processing & Indexing](#3.1). For the overall Q&A pipeline, see [Chat and Question Answering](#3.2).

## Overview

The reranking and evidence system operates in several stages after initial document retrieval: documents are reranked by relevance using specialized models, citations are generated during answer synthesis, evidence spans are matched back to source documents, and finally rendered with interactive previews for users.

## Reranking Architecture

The reranking system uses the `BaseReranking` interface to support multiple reranking models that reorder documents by relevance to the user query.

```mermaid
graph TD
    subgraph "Reranking Pipeline"
        RD["Retrieved Documents"] --> BR["BaseReranking"]
        Q["User Query"] --> BR
        BR --> CR["CohereReranking"]
        BR --> TR["TeiFastReranking"]
        CR --> RSD["Reranked Documents\nwith Scores"]
        TR --> RSD
    end
    
    subgraph "Reranking Models"
        CR --> CA["Cohere API\nrerank-multilingual-v2.0"]
        TR --> TE["TEI Endpoint\nBatch Processing"]
    end
    
    subgraph "Document Scoring"
        RSD --> DS["Document.metadata\n['reranking_score']"]
        DS --> SO["Sorted by\nRelevance Score"]
    end
```

**Sources:** [libs/kotaemon/kotaemon/rerankings/base.py:8-13](), [libs/kotaemon/kotaemon/rerankings/cohere.py:12-65](), [libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py:14-88]()

### Reranking Model Implementations

| Model | Class | API Endpoint | Key Features |
|-------|-------|--------------|--------------|
| Cohere | `CohereReranking` | Cohere API | Multilingual support, high accuracy |
| TEI | `TeiFastReranking` | Custom TEI endpoint | Batch processing, configurable truncation |

The `CohereReranking` implementation adds relevance scores to document metadata:

```python
# From libs/kotaemon/kotaemon/rerankings/cohere.py:61-63
doc.metadata["reranking_score"] = r.relevance_score
```

**Sources:** [libs/kotaemon/kotaemon/rerankings/cohere.py:34-65](), [libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py:55-88]()

## Evidence Storage and Retrieval

Evidence storage uses `LanceDBDocumentStore` for full-text search capabilities and document retrieval by ID.

```mermaid
graph LR
    subgraph "LanceDBDocumentStore"
        DB[(LanceDB\nStorage)]
        FTS["Full-Text Search\nIndex"]
        QE["Query Engine"]
    end
    
    subgraph "Storage Operations"
        AD["add(docs, ids)"] --> DB
        DB --> FTS
        QE --> QRY["query(query, top_k)"]
        QE --> GET["get(ids)"]
    end
    
    subgraph "Document Structure"
        DOC["Document"] --> ID["id"]
        DOC --> TEXT["text"]
        DOC --> META["metadata\n(JSON)"]
    end
    
    AD --> DOC
    QRY --> DOC
    GET --> DOC
```

**Sources:** [libs/kotaemon/kotaemon/storages/docstores/lancedb.py:11-161]()

The LanceDB implementation provides efficient document storage with full-text search:

```python
# Document storage structure from libs/kotaemon/kotaemon/storages/docstores/lancedb.py:36-42
data = [
    {
        "id": doc_id,
        "text": doc.text,
        "attributes": json.dumps(doc.metadata),
    }
    for doc_id, doc in zip(doc_ids, docs)
]
```

**Sources:** [libs/kotaemon/kotaemon/storages/docstores/lancedb.py:26-94]()

## Citation Generation and Evidence Matching

The citation system generates citations during answer synthesis and matches them back to source documents using text similarity algorithms.

```mermaid
graph TB
    subgraph "AnswerWithInlineCitation Pipeline"
        Q["User Question"] --> GP["get_prompt()"]
        E["Evidence Text"] --> GP
        GP --> LLM["LLM Generation"]
        LLM --> AC["answer_to_citations()"]
        AC --> IE["InlineEvidence\nList"]
    end
    
    subgraph "Evidence Matching"
        IE --> ME["match_evidence_with_context()"]
        SD["Source Documents"] --> ME
        ME --> FS["find_start_end_phrase()"]
        FS --> SPANS["Text Spans\nwith Positions"]
    end
    
    subgraph "Citation Structure"
        IE --> SP["start_phrase"]
        IE --> EP["end_phrase"] 
        IE --> IDX["citation_idx"]
    end
```

**Sources:** [libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py:86-361](), [libs/kotaemon/kotaemon/indices/qa/utils.py:44-82]()

### Evidence Matching Algorithm

The `find_start_end_phrase` function uses sequence matching to locate citation spans in source documents:

```python
# From libs/kotaemon/kotaemon/indices/qa/utils.py:58-63
match = SequenceMatcher(
    None, sentence, context, autojunk=False
).find_longest_match()
if match.size > max(len(sentence) * 0.35, min_length):
    matches.append((match.b, match.b + match.size))
```

**Sources:** [libs/kotaemon/kotaemon/indices/qa/utils.py:44-82]()

## Evidence Rendering and Display

The rendering system converts evidence into interactive HTML with collapsible sections, scores, and PDF preview links.

```mermaid
graph TD
    subgraph "Render Class"
        DOC["RetrievedDocument"] --> GH["get_header()"]
        DOC --> CWH["collapsible_with_header_score()"]
        CWH --> COLL["collapsible()"]
        CWH --> PREV["preview()"]
    end
    
    subgraph "Score Display"
        RS["Reranking Score"] --> SF["Score Formatting"]
        LLM_S["LLM Score"] --> SF
        VS["Vector Score"] --> SF
        SF --> COLL
    end
    
    subgraph "Content Rendering"
        DOC --> CR["Content Rendering"]
        CR --> TBL["table()"]
        CR --> IMG["image()"]
        CR --> HL["highlight()"]
    end
    
    subgraph "PDF Integration"
        PREV --> PDL["PDF Link"]
        PDL --> JS["pdf_viewer.js"]
        JS --> MOD["PDF Modal"]
    end
```

**Sources:** [libs/ktem/ktem/utils/render.py:38-237](), [libs/ktem/ktem/assets/js/pdf_viewer.js:1-186]()

### Evidence Display Components

The `Render` class provides multiple rendering formats for different evidence types:

| Method | Purpose | Output |
|--------|---------|--------|
| `collapsible_with_header_score` | Main evidence display | HTML with scores and citations |
| `table` | Markdown table rendering | HTML table from markdown |
| `preview` | PDF preview links | Interactive PDF viewer links |
| `highlight` | Text highlighting | Marked text spans |

**Sources:** [libs/ktem/ktem/utils/render.py:161-237]()

### Citation Pipeline Architecture

The main citation pipeline integrates reranking, evidence matching, and rendering:

```mermaid
graph TB
    subgraph "AnswerWithContextPipeline"
        QES["Question + Evidence"] --> PROMPT["get_prompt()"]
        PROMPT --> LLM["LLM Stream"]
        LLM --> ANS["Generated Answer"]
    end
    
    subgraph "Citation Processing"
        ANS --> CP["CitationPipeline"]
        CP --> CIT["Citation Objects"]
        CIT --> MEC["match_evidence_with_context()"]
        DOCS["Source Documents"] --> MEC
        MEC --> SPANS["Evidence Spans"]
    end
    
    subgraph "Evidence Preparation" 
        SPANS --> PC["prepare_citations()"]
        PC --> WC["With Citation"]
        PC --> WOC["Without Citation"]
        WC --> RENDER["Render.collapsible_with_header_score()"]
        WOC --> RENDER
    end
    
    subgraph "UI Output"
        RENDER --> HTML["HTML Evidence\nPanels"]
        HTML --> UI["Gradio Interface"]
    end
```

**Sources:** [libs/kotaemon/kotaemon/indices/qa/citation_qa.py:83-403]()

### Evidence Score Integration

The system combines multiple scoring mechanisms for evidence ranking:

```python
# From libs/ktem/ktem/utils/render.py:194-199
if llm_reranking_score > 0:
    relevant_score = llm_reranking_score
elif reranking_score > 0:
    relevant_score = reranking_score
else:
    relevant_score = 0.0
```

The evidence display prioritizes LLM relevance scores over reranking scores, with fallback to vector similarity scores.

**Sources:** [libs/ktem/ktem/utils/render.py:176-210]()

## PDF Viewer Integration

The evidence system includes interactive PDF preview functionality for source documents:

```mermaid
graph LR
    subgraph "PDF Viewer Pipeline"
        LINK["PDF Preview Link"] --> JS["pdf_viewer.js"]
        JS --> MODAL["PDF Modal"]
        MODAL --> VIEWER["pdfjs-viewer-element"]
    end
    
    subgraph "Highlight Matching"
        HL["Highlighted Spans"] --> PHRASES["Search Phrases"]
        PHRASES --> CT["compareText()"]
        CT --> MATCH["matchRatio()"]
        MATCH --> PHL["PDF Highlighting"]
    end
    
    subgraph "Modal Controls"
        MODAL --> CLOSE["Close Modal"]
        MODAL --> EXPAND["Expand View"]
        MODAL --> NAV["Page Navigation"]
    end
```

**Sources:** [libs/ktem/ktem/assets/js/pdf_viewer.js:85-172]()

The PDF viewer extracts highlighted text from citation spans and matches them to PDF content using fuzzy string matching for visual highlighting within the PDF viewer.

**Sources:** [libs/ktem/ktem/assets/js/pdf_viewer.js:56-83](), [libs/ktem/ktem/assets/js/pdf_viewer.js:127-172]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)

</details>



This document provides an overview of kotaemon's Gradio-based web interface, covering the page component system, tab navigation structure, and UI customization layer. It explains how the frontend is organized and how different UI components interact with each other and the backend systems.

For detailed information about specific interface components, see [Chat Interface](#4.1), [File Management UI](#4.2), [Resource Management](#4.3), and [Frontend Components](#4.4). For backend integration details, see [Application Framework](#2.2).

## UI Architecture Overview

**Overall UI System Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        BaseApp["BaseApp<br/>libs/ktem/ktem/app.py"]
        App["App<br/>libs/ktem/ktem/main.py"]
    end
    
    subgraph "Page Components"
        BasePage["BasePage<br/>Base Component Class"]
        ChatPage["ChatPage<br/>libs/ktem/ktem/pages/chat/__init__.py"]
        SettingsPage["SettingsPage<br/>libs/ktem/ktem/pages/settings.py"]
        ResourcesTab["ResourcesTab<br/>libs/ktem/ktem/pages/resources"]
        HelpPage["HelpPage<br/>libs/ktem/ktem/pages/help.py"]
    end
    
    subgraph "Chat Sub-Components"
        ChatPanel["ChatPanel<br/>libs/ktem/ktem/pages/chat/chat_panel.py"]
        ConversationControl["ConversationControl<br/>libs/ktem/ktem/pages/chat/control.py"]
        ChatSuggestion["ChatSuggestion<br/>libs/ktem/ktem/pages/chat/chat_suggestion.py"]
    end
    
    subgraph "UI Framework"
        GradioTabs["gr.Tabs<br/>Tab Navigation"]
        GradioComponents["gr.Components<br/>UI Elements"]
        StateManagement["gr.State<br/>State Variables"]
    end
    
    subgraph "Customization Layer"
        CSS["main.css<br/>Custom Styling"]
        JS["main.js<br/>UI Enhancement"]
        PDFViewer["pdf_viewer.js<br/>Document Display"]
    end
    
    BaseApp --> App
    App --> BasePage
    BasePage --> ChatPage
    BasePage --> SettingsPage
    BasePage --> ResourcesTab
    BasePage --> HelpPage
    
    ChatPage --> ChatPanel
    ChatPage --> ConversationControl
    ChatPage --> ChatSuggestion
    
    App --> GradioTabs
    GradioTabs --> GradioComponents
    GradioComponents --> StateManagement
    
    App --> CSS
    App --> JS
    App --> PDFViewer
```

Sources: [libs/ktem/ktem/app.py:19-325](), [libs/ktem/ktem/main.py:28-211](), [libs/ktem/ktem/pages/chat/__init__.py:200-1485]()

The kotaemon UI is built on a hierarchical component system using Gradio as the underlying web framework. The `BaseApp` class provides the foundation for application-level functionality, while `BasePage` serves as the base class for all page components.

## Page Component System

**Page Component Hierarchy and Event Flow**

```mermaid
graph TB
    subgraph "BaseApp Responsibilities"
        EventSystem["Event Declaration & Subscription<br/>declare_event(), subscribe_event()"]
        SettingsManagement["Settings State Management<br/>SettingGroup, gr.State"]
        IndexManager["Index Manager Integration<br/>IndexManager"]
        ExtensionSystem["Extension Registration<br/>pluggy.PluginManager"]
    end
    
    subgraph "BasePage Lifecycle"
        BuildUI["on_building_ui()<br/>Construct Gradio Components"]
        DeclareEvents["declare_public_events()<br/>Register Events"]
        SubscribeEvents["subscribe_public_events()<br/>Listen to Events"]
        RegisterEvents["on_register_events()<br/>Wire Event Handlers"]
        AppCreated["on_app_created()<br/>Final Initialization"]
    end
    
    subgraph "Component Communication"
        PublicEvents["Public Events<br/>Cross-Component Communication"]
        StateSharing["Shared State<br/>settings_state, user_id"]
        EventChaining["Event Chaining<br/>.then(), .success()"]
    end
    
    EventSystem --> PublicEvents
    SettingsManagement --> StateSharing
    
    BuildUI --> DeclareEvents
    DeclareEvents --> SubscribeEvents
    SubscribeEvents --> RegisterEvents
    RegisterEvents --> AppCreated
    
    PublicEvents --> EventChaining
    StateSharing --> EventChaining
```

Sources: [libs/ktem/ktem/app.py:136-162](), [libs/ktem/ktem/app.py:253-325]()

The page component system follows a structured lifecycle pattern. Each `BasePage` subclass implements specific lifecycle methods that are called in sequence during application initialization. This ensures proper component registration, event wiring, and state management.

| Lifecycle Method | Purpose | Timing |
|-----------------|---------|---------|
| `on_building_ui()` | Construct Gradio UI components | During page initialization |
| `declare_public_events()` | Register events for other components | After UI construction |
| `subscribe_public_events()` | Listen to events from other components | After event declaration |
| `on_register_events()` | Wire internal event handlers | After subscription |
| `on_app_created()` | Final initialization tasks | After app is fully constructed |

## Tab Navigation Structure

**Main Application Tab Layout**

```mermaid
graph LR
    subgraph "Core Tabs"
        LoginTab["login-tab<br/>LoginPage<br/>User Authentication"]
        ChatTab["chat-tab<br/>ChatPage<br/>Main Chat Interface"]
    end
    
    subgraph "Content Management"
        IndicesTab["indices-tab<br/>Index Pages<br/>File Management"]
        MultiIndex["Multiple Index Tabs<br/>Per-Index Management"]
    end
    
    subgraph "Configuration"
        ResourcesTab["resources-tab<br/>ResourcesTab<br/>Model Management"]
        SettingsTab["settings-tab<br/>SettingsPage<br/>User Preferences"]
    end
    
    subgraph "Support"
        HelpTab["help-tab<br/>HelpPage<br/>Documentation"]
    end
    
    subgraph "Conditional Logic"
        UserMgmt["f_user_management<br/>Show/Hide Login"]
        DemoMode["KH_DEMO_MODE<br/>Simplified Interface"]
        SSOEnabled["KH_SSO_ENABLED<br/>External Auth"]
    end
    
    UserMgmt --> LoginTab
    UserMgmt --> ChatTab
    DemoMode --> IndicesTab
    SSOEnabled --> ResourcesTab
    
    LoginTab --> ChatTab
    ChatTab --> IndicesTab
    IndicesTab --> ResourcesTab
    ResourcesTab --> SettingsTab
    SettingsTab --> HelpTab
```

Sources: [libs/ktem/ktem/main.py:42-122](), [libs/ktem/ktem/main.py:127-201]()

The application uses a tab-based navigation system implemented through Gradio's `gr.Tabs` component. Tab visibility is controlled by configuration flags and user authentication state. The tab structure adapts based on:

- **User Management**: When enabled, shows login tab initially and reveals other tabs after authentication
- **Demo Mode**: Simplifies interface by hiding file management and administrative features  
- **SSO Integration**: Modifies authentication flow and removes certain configuration options
- **Index Count**: Single index shows dedicated tab, multiple indices group under "Files" tab

## UI Customization Layer

**Frontend Enhancement Architecture**

```mermaid
graph TB
    subgraph "CSS Customization"
        MainCSS["main.css<br/>Core Styling"]
        GradioOverrides["Gradio Component Overrides<br/>Custom Appearance"]
        ResponsiveLayout["Responsive Layout<br/>Mobile & Desktop"]
        ThemeSupport["Dark/Light Theme<br/>CSS Variables"]
    end
    
    subgraph "JavaScript Enhancements"
        MainJS["main.js<br/>UI Interactions"]
        PDFViewerJS["pdf_viewer.js<br/>Document Display"]
        SVGPanZoom["svg-pan-zoom.min.js<br/>Chart Interaction"]
        ExternalLibs["External Libraries<br/>Tribute.js, MiniSearch, Markmap"]
    end
    
    subgraph "Dynamic Features"
        FileSearch["fullTextSearch()<br/>Evidence Highlighting"]
        ChatEnhancements["Chat Input Enhancements<br/>File Tagging, Auto-focus"]
        ModalSystem["PDF Modal System<br/>Document Preview"]
        LocalStorage["Browser Storage<br/>User Preferences"]
    end
    
    MainCSS --> GradioOverrides
    MainCSS --> ResponsiveLayout
    MainCSS --> ThemeSupport
    
    MainJS --> FileSearch
    MainJS --> ChatEnhancements
    MainJS --> ModalSystem
    MainJS --> LocalStorage
    
    PDFViewerJS --> ModalSystem
    ExternalLibs --> FileSearch
    ExternalLibs --> ChatEnhancements
```

Sources: [libs/ktem/ktem/assets/css/main.css:1-459](), [libs/ktem/ktem/assets/js/main.js:1-287](), [libs/ktem/ktem/assets/js/pdf_viewer.js]()

The UI customization layer enhances the base Gradio interface with custom styling and interactive features. Key enhancements include:

### CSS Customizations
- **Layout Control**: Custom height calculations using CSS variables (`--main-area-height`)
- **Component Overrides**: Hiding default Gradio elements (footer, sort buttons) and styling custom ones
- **Responsive Design**: Viewport-based sizing and mobile-friendly layouts
- **Theme Integration**: CSS variable-based theming for dark/light modes

### JavaScript Enhancements
- **Text Search**: Real-time evidence highlighting with `MiniSearch` integration
- **File Tagging**: Auto-complete file references in chat input using `Tribute.js`
- **PDF Integration**: Modal-based document viewing with `pdfjs-viewer-element`
- **UI State Management**: Browser localStorage for persistent user preferences

## Event Handling and State Management

**State Management and Event Flow**

```mermaid
graph TB
    subgraph "Application State"
        SettingsState["settings_state<br/>gr.State<br/>Global Configuration"]
        UserID["user_id<br/>gr.State<br/>Authentication State"]
        ConversationState["conversation_id<br/>gr.State<br/>Active Chat Session"]
    end
    
    subgraph "Page-Level State"
        ChatState["state_chat<br/>Chat Context"]
        RetrievalHistory["state_retrieval_history<br/>Evidence History"]
        PlotHistory["state_plot_history<br/>Visualization Data"]
        IndexInputs["_indices_input<br/>File Selection State"]
    end
    
    subgraph "Event Patterns"
        ChainedEvents["Event Chaining<br/>.then().success()"]
        ConditionalEvents["Conditional Logic<br/>if/else in handlers"]
        StreamingEvents["Streaming Updates<br/>Real-time Response"]
        ConcurrencyControl["Concurrency Limits<br/>concurrency_limit=20"]
    end
    
    subgraph "Cross-Component Events"
        PublicEventSystem["Public Event Declaration<br/>declare_event()"]
        EventSubscription["Event Subscription<br/>subscribe_event()"]
        EventExecution["Event Execution<br/>get_event()"]
    end
    
    SettingsState --> ChatState
    UserID --> ConversationState
    ConversationState --> RetrievalHistory
    
    ChainedEvents --> StreamingEvents
    ConditionalEvents --> ConcurrencyControl
    
    PublicEventSystem --> EventSubscription
    EventSubscription --> EventExecution
    EventExecution --> ChainedEvents
```

Sources: [libs/ktem/ktem/pages/chat/__init__.py:410-547](), [libs/ktem/ktem/app.py:136-162]()

State management in kotaemon follows a multi-layered approach:

### Application-Level State
- **Global Settings**: Managed through `settings_state` containing flattened configuration
- **User Authentication**: Tracked via `user_id` state for session management
- **Cross-Page Communication**: Public event system for component interaction

### Component-Level State  
- **Chat Context**: Conversation history, reasoning state, and UI preferences
- **File Management**: Selected indices, upload status, and file metadata
- **Evidence Tracking**: Retrieval history for citation display and plot data

### Event Handling Patterns
- **Event Chaining**: Sequential execution using `.then()` and `.success()` methods
- **Streaming Support**: Real-time updates for chat responses and file processing
- **Concurrency Control**: Limits on simultaneous operations to prevent UI blocking
- **Conditional Logic**: Dynamic event routing based on user permissions and configuration

The event system enables loose coupling between components while maintaining consistent state across the application. Components can subscribe to public events without direct dependencies, facilitating modular development and extension.

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)

</details>



The Chat Interface is the primary user-facing component of kotaemon that handles conversational interactions between users and the RAG system. This page covers the chat UI components, message processing pipeline, real-time streaming responses, and JavaScript-based client-side interactions. For information about the underlying question answering pipelines, see [Chat and Question Answering](#3.2).

## Architecture Overview

The chat interface is implemented through the `ChatPage` class which orchestrates multiple UI components and manages the conversation flow from user input to response generation:

```mermaid
graph TB
    subgraph "ChatPage Class Structure"
        ChatPage["ChatPage<br/>(BasePage)"]
        chat_panel["self.chat_panel<br/>(ChatPanel)"]
        chat_control["self.chat_control<br/>(ConversationControl)"]
        chat_suggestion["self.chat_suggestion<br/>(ChatSuggestion)"]
        info_panel["self.info_panel<br/>(gr.HTML)"]
        plot_panel["self.plot_panel<br/>(gr.Plot)"]
    end
    
    subgraph "Core Event Handlers"
        submit_msg["submit_msg()<br/>(Input Processing)"]
        chat_fn["chat_fn()<br/>(Response Generation)"]
        on_register_events["on_register_events()<br/>(Event Binding)"]
        message_selected["message_selected()<br/>(Evidence Display)"]
    end
    
    subgraph "State Management"
        state_chat["self.state_chat<br/>(gr.State)"]
        state_retrieval_history["self.state_retrieval_history<br/>(gr.State)"]
        state_plot_history["self.state_plot_history<br/>(gr.State)"]
        conversation_id["conversation_id<br/>(gr.State)"]
    end
    
    subgraph "Reasoning Integration"
        reasonings["ktem.components.reasonings"]
        FullQAPipeline["FullQAPipeline<br/>(BaseReasoning)"]
        stream_response["pipeline.stream()<br/>(Generator)"]
    end
    
    ChatPage --> chat_panel
    ChatPage --> chat_control
    ChatPage --> chat_suggestion
    ChatPage --> info_panel
    ChatPage --> plot_panel
    
    submit_msg --> chat_fn
    chat_fn --> reasonings
    reasonings --> FullQAPipeline
    FullQAPipeline --> stream_response
    
    ChatPage --> state_chat
    ChatPage --> state_retrieval_history
    ChatPage --> state_plot_history
    chat_control --> conversation_id
```

**ChatPage Implementation Architecture**

Sources: [libs/ktem/ktem/pages/chat/__init__.py:200-216](), [libs/ktem/ktem/pages/chat/__init__.py:217-270](), [libs/ktem/ktem/app.py:253-325]()

## Core Components

### ChatPage Implementation

The `ChatPage` class extends `BasePage` and contains the complete chat interface implementation with multiple UI components and event handlers:

```mermaid
classDiagram
    class ChatPage {
        +BaseApp _app
        +list _indices_input
        +gr.State state_chat
        +gr.State state_retrieval_history
        +gr.State state_plot_history
        +gr.State state_plot_panel
        +gr.State _preview_links
        +gr.State _reasoning_type
        +gr.State _conversation_renamed
        +gr.State _use_suggestion
        +gr.State _info_panel_expanded
        +gr.State _command_state
        +ConversationControl chat_control
        +ChatPanel chat_panel
        +ChatSuggestion chat_suggestion
        +gr.HTML info_panel
        +gr.Plot plot_panel
        +gr.HTML modal
        
        +on_building_ui()
        +on_register_events()
        +submit_msg(chat_input, chat_history, user_id, settings, conv_id, conv_name, first_selector_choices, request)
        +chat_fn(conversation_id, chatbot, settings_state, reasoning_type, model_type, use_mindmap, citation, language, state_chat, command_state, user_id, *indices_input)
        +message_selected(retrieval_history, plot_history)
        +get_recommendations(first_selector_choices, file_ids)
        +persist_data_source(conv_id, user_id, info_panel, plot_panel, retrieval_history, plot_history, chatbot, state_chat, *indices_input)
    }
    
    class ChatPanel {
        +gr.Chatbot chatbot
        +gr.MultimodalTextbox text_input
        +on_building_ui()
        +submit_msg(chat_input, chat_history)
    }
    
    class ConversationControl {
        +gr.Dropdown conversation
        +gr.State conversation_id
        +gr.Textbox conversation_rn
        +gr.Checkbox cb_is_public
        +gr.Checkbox cb_suggest_chat
        +new_conv(user_id)
        +select_conv(conversation_id, user_id)
        +delete_conv(conversation_id, user_id)
        +rename_conv(conversation_id, new_name, is_renamed, user_id)
        +load_chat_history(user_id)
    }
    
    ChatPage --> ChatPanel
    ChatPage --> ConversationControl
    ChatPage --> ChatSuggestion
```

**Chat Component Class Structure**

Sources: [libs/ktem/ktem/pages/chat/__init__.py:200-216](), [libs/ktem/ktem/pages/chat/chat_panel.py:21-48](), [libs/ktem/ktem/pages/chat/control.py:44-200]()

### UI Component Configuration

The chat interface uses Gradio components with specific configurations for optimal user experience:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `gr.Chatbot` | `likeable=True`, `show_copy_button=True`, `bubble_full_width=False` | Main conversation display |
| `gr.MultimodalTextbox` | `file_count="multiple"`, `placeholder="Type a message..."` | User input with file support |
| `gr.State` | Various state objects | Session persistence |
| `gr.HTML` | `elem_id="html-info-panel"` | Evidence and citation display |
| `gr.Plot` | `visible=False` | Dynamic visualizations |

Sources: [libs/ktem/ktem/pages/chat/chat_panel.py:27-47](), [libs/ktem/ktem/pages/chat/__init__.py:395-397]()

## Message Processing Pipeline

The message processing involves multiple event handlers in the `ChatPage.on_register_events()` method, creating a complex chain of processing steps:

```mermaid
sequenceDiagram
    participant User
    participant text_input as "chat_panel.text_input"
    participant submit_msg as "submit_msg()"
    participant chat_fn as "chat_fn()"
    participant reasoning_pipeline as "FullQAPipeline"
    participant retrievers as "self.retrievers"
    participant llm as "ChatLLM"
    participant chatbot as "chat_panel.chatbot"
    participant info_panel as "self.info_panel"
    
    User->>text_input: "Submit message via text_input.submit"
    text_input->>submit_msg: "chat_input, chat_history, user_id, settings, conv_id, conv_name, first_selector_choices"
    
    Note over submit_msg: get_file_names_regex(chat_input_text)
    Note over submit_msg: get_urls(chat_input_text)
    Note over submit_msg: Handle WEB_SEARCH_COMMAND
    Note over submit_msg: Create new conversation if needed
    
    submit_msg->>chatbot: "Updated chat_history with user message"
    submit_msg->>chat_fn: "Trigger via .success() chain"
    
    chat_fn->>reasoning_pipeline: "pipeline.stream(message, conv_id, history, **kwargs)"
    reasoning_pipeline->>retrievers: "retrieve(message, history)"
    retrievers-->>reasoning_pipeline: "docs, infos"
    
    loop "Stream response generation"
        reasoning_pipeline->>llm: "answering_pipeline.stream()"
        llm-->>reasoning_pipeline: "Document(channel='chat', content=...)"
        reasoning_pipeline-->>chatbot: "Streaming response text"
    end
    
    reasoning_pipeline->>reasoning_pipeline: "show_citations_and_addons()"
    reasoning_pipeline-->>info_panel: "Document(channel='info', content=evidence)"
    reasoning_pipeline-->>info_panel: "Document(channel='plot', content=visualization)"
    
    Note over chat_fn: persist_data_source() saves conversation state
```

**Message Processing Event Chain**

Sources: [libs/ktem/ktem/pages/chat/__init__.py:424-508](), [libs/ktem/ktem/pages/chat/__init__.py:873-978](), [libs/ktem/ktem/reasoning/simple.py:281-331]()

### Input Processing Implementation

The `submit_msg()` method implements comprehensive input processing with several specialized features:

| Processing Step | Implementation | Variables Used |
|----------------|----------------|----------------|
| **File Reference Parsing** | `get_file_names_regex(chat_input_text)` | `file_names`, `chat_input_text` |
| **URL Extraction** | `get_urls(chat_input_text)` | `urls`, `chat_input_text` |
| **Web Search Command** | Check for `WEB_SEARCH_COMMAND` in file_names | `used_command` |
| **File ID Mapping** | Map file names to `first_selector_choices_map` | `file_ids` |
| **Auto-indexing URLs** | `self.first_indexing_url_fn()` for URL processing | `file_ids` from URL indexing |
| **Default Question Logic** | Set `DEFAULT_QUESTION` when files uploaded without query | `chat_input_text` |
| **Conversation Creation** | Create new conversation if `conv_id` is empty | `new_conv_id`, `conv_update` |

```python
# Key processing steps from submit_msg implementation
first_selector_choices_map = {
    item[0]: item[1] for item in first_selector_choices
}

file_names, chat_input_text = get_file_names_regex(chat_input_text)
urls, chat_input_text = get_urls(chat_input_text)

if WEB_SEARCH_COMMAND in file_names:
    used_command = WEB_SEARCH_COMMAND

# Auto-fill summary question when files are provided without query
if not chat_input_text and file_ids:
    chat_input_text = DEFAULT_QUESTION

# Add file IDs to selector choices for UI updates
first_selector_choices.extend(zip(urls, file_ids))
```

Sources: [libs/ktem/ktem/pages/chat/__init__.py:873-978](), [libs/ktem/ktem/pages/chat/__init__.py:54-58](), [libs/ktem/ktem/utils/__init__.py:29-30]()

## Real-time Streaming and UI Updates

### JavaScript Functions and Event Binding

The `ChatPage` class defines multiple JavaScript functions as string constants that are executed at different points in the event chain:

```mermaid
graph TB
    subgraph "JavaScript Function Definitions"
        chat_input_focus_js["chat_input_focus_js<br/>(Lines 60-65)"]
        quick_urls_submit_js["quick_urls_submit_js<br/>(Lines 67-73)"]
        recommended_papers_js["recommended_papers_js<br/>(Lines 75-103)"]
        clear_bot_message_selection_js["clear_bot_message_selection_js<br/>(Lines 105-114)"]
        pdfview_js["pdfview_js<br/>(Lines 116-189)"]
        fetch_api_key_js["fetch_api_key_js<br/>(Lines 191-197)"]
    end
    
    subgraph "Event Chain Integration"
        text_input_submit["text_input.submit"]
        success_chain[".success() chain"]
        then_chain[".then() chain"]
        js_execution["js= parameter execution"]
    end
    
    subgraph "DOM Manipulation Functions"
        fullTextSearch["fullTextSearch()<br/>(main.js)"]
        scrollToCitation["scrollToCitation()<br/>(main.js)"]
        openModal["openModal()<br/>(PDF viewer)"]
        markmap_autoLoader["markmap.autoLoader.renderAll()"]
    end
    
    text_input_submit --> success_chain
    success_chain --> then_chain
    then_chain --> js_execution
    js_execution --> pdfview_js
    pdfview_js --> fullTextSearch
    pdfview_js --> scrollToCitation
    pdfview_js --> openModal
    pdfview_js --> markmap_autoLoader
    
    recommended_papers_js --> quick_urls_submit_js
    clear_bot_message_selection_js --> chat_input_focus_js
```

**JavaScript Integration in Event Handlers**

The JavaScript functions are integrated into Gradio event chains using the `js=` parameter:

| Event Chain Step | JavaScript Function | Purpose |
|------------------|-------------------|---------|
| `.then(js=pdfview_js)` | Citation links, PDF modals, mindmap rendering | Post-response UI updates |
| `.then(js=chat_input_focus_js)` | Auto-focus chat input | User experience improvement |
| `.then(js=clear_bot_message_selection_js)` | Clear message selection state | UI state management |
| `.then(js=recommended_papers_js)` | Handle paper recommendation clicks | Demo mode functionality |

Sources: [libs/ktem/ktem/pages/chat/__init__.py:60-197](), [libs/ktem/ktem/pages/chat/__init__.py:479-484](), [libs/ktem/ktem/assets/js/main.js:116-256]()

### Response Streaming Implementation

The `chat_fn` method orchestrates response streaming through the reasoning pipeline:

```mermaid
sequenceDiagram
    participant chat_fn as "chat_fn()"
    participant reasonings as "reasonings[reasoning_type]"
    participant pipeline as "pipeline.get_pipeline()"
    participant stream_method as "pipeline.stream()"
    participant chatbot as "self.chat_panel.chatbot"
    participant info_panel as "self.info_panel"
    participant plot_panel as "self.plot_panel"
    
    chat_fn->>reasonings: "Get reasoning class by type"
    reasonings->>pipeline: "pipeline_cls.get_pipeline(settings, states, retrievers)"
    chat_fn->>stream_method: "pipeline.stream(message, conv_id, history, **kwargs)"
    
    loop "Document streaming"
        stream_method-->>chatbot: "Document(channel='chat', content=response_text)"
        stream_method-->>info_panel: "Document(channel='info', content=evidence_html)"
        stream_method-->>plot_panel: "Document(channel='plot', content=plot_json)"
    end
    
    Note over stream_method: Uses yield to stream responses in real-time
    Note over chat_fn: Updates multiple UI components simultaneously
```

**Response Streaming Flow**

The streaming system processes documents with different channels:
- `channel="chat"`: Updates `chatbot` component with response text
- `channel="info"`: Updates `info_panel` with evidence and citations  
- `channel="plot"`: Updates `plot_panel` with visualizations

Sources: [libs/ktem/ktem/pages/chat/__init__.py:1142-1242](), [libs/ktem/ktem/reasoning/simple.py:281-331](), [libs/ktem/ktem/components/reasonings.py:47-123]()

### Conversation State Persistence

The `persist_data_source` method handles saving conversation state to the database:

```mermaid
graph TB
    subgraph "State Collection"
        conv_id["conversation_id"]
        user_id["user_id"]
        info_panel["info_panel (HTML)"]
        plot_panel["plot_panel (JSON)"]
        retrieval_history["state_retrieval_history"]
        plot_history["state_plot_history"]
        chatbot["chat_panel.chatbot"]
        state_chat["state_chat"]
        indices_input["*indices_input"]
    end
    
    subgraph "Data Processing"
        selected_data["selected = {str(index.id): selector_values}"]
        data_source["data_source dict construction"]
        session_update["SQLAlchemy session.commit()"]
    end
    
    subgraph "Persisted Data Structure"
        messages["messages: chatbot conversation"]
        selected_indices["selected: index selector states"]
        retrieval_msgs["retrieval_messages: evidence history"]
        plot_data["plot_history: visualization data"]
        state_data["state: application state"]
    end
    
    conv_id --> data_source
    chatbot --> messages
    indices_input --> selected_indices
    retrieval_history --> retrieval_msgs
    plot_history --> plot_data
    state_chat --> state_data
    
    data_source --> session_update
    selected_data --> data_source
    messages --> data_source
    retrieval_msgs --> data_source
    plot_data --> data_source
    state_data --> data_source
```

**Conversation Persistence Architecture**

Sources: [libs/ktem/ktem/pages/chat/__init__.py:1244-1308](), [libs/ktem/ktem/pages/chat/__init__.py:527-547]()

## State Management and Persistence

### Gradio State Objects

The `ChatPage` class maintains multiple `gr.State` objects for session persistence and UI coordination:

| State Object | Type | Initialization | Purpose |
|--------------|------|----------------|---------|
| `state_chat` | `gr.State` | `STATE` | Current conversation application state |
| `state_retrieval_history` | `gr.State` | `[]` | List of evidence/retrieval HTML strings |
| `state_plot_history` | `gr.State` | `[]` | List of plot JSON data |
| `state_plot_panel` | `gr.State` | `None` | Current plot panel data |
| `first_selector_choices` | `gr.State` | `None` | File selector choices for first index |
| `_preview_links` | `gr.State` | `None` | PDF preview link states |
| `_reasoning_type` | `gr.State` | `None` | Currently selected reasoning method |
| `_conversation_renamed` | `gr.State` | `False` | Flag for conversation rename state |
| `_use_suggestion` | `gr.State` | `KH_FEATURE_CHAT_SUGGESTION` | Chat suggestion feature toggle |
| `_info_panel_expanded` | `gr.State` | `True` | Info panel visibility state |
| `_command_state` | `gr.State` | `None` | Special command processing state |

### ConversationControl Database Operations

The `ConversationControl` class handles all database interactions for conversation management:

```mermaid
graph TB
    subgraph "Database Operations"
        new_conv["new_conv(user_id)"]
        select_conv["select_conv(conversation_id, user_id)"]
        delete_conv["delete_conv(conversation_id, user_id)"]
        rename_conv["rename_conv(conversation_id, new_name, is_renamed, user_id)"]
        load_chat_history["load_chat_history(user_id)"]
    end
    
    subgraph "SQLAlchemy Models"
        Conversation["Conversation table"]
        User["User table"]
        engine["SQLModel engine"]
    end
    
    subgraph "Data Structure"
        data_source["conversation.data_source JSON field"]
        messages["messages: List[Tuple[str, str]]"]
        selected["selected: Dict[str, Any]"]
        retrieval_messages["retrieval_messages: List[str]"]
        chat_suggestions["chat_suggestions: List[List[str]]"]
        plot_history["plot_history: List[Dict]"]
        state["state: Dict"]
    end
    
    new_conv --> Conversation
    select_conv --> Conversation
    delete_conv --> Conversation
    rename_conv --> Conversation
    load_chat_history --> User
    
    Conversation --> data_source
    data_source --> messages
    data_source --> selected
    data_source --> retrieval_messages
    data_source --> chat_suggestions
    data_source --> plot_history
    data_source --> state
```

**Database Integration Architecture**

Sources: [libs/ktem/ktem/pages/chat/__init__.py:218-224](), [libs/ktem/ktem/pages/chat/control.py:259-377](), [libs/ktem/ktem/db/models.py:35-82]()

## Advanced Features

### Citation and Evidence Display

The chat interface integrates with citation pipelines to display evidence and source documents:

- **Evidence Panel**: Shows retrieved documents with relevance scores
- **Citation Links**: Clickable references in the response text
- **PDF Modal**: Embedded PDF viewer for document sources
- **Visualization**: Embedding space visualizations using UMAP

### Mindmap Generation

When enabled, the system generates interactive mindmaps for complex responses:

```html
<div class="markmap">
    <script type="text/template">
    ---
    markmap:
        colorFreezeLevel: 2
        initialExpandLevel: 4
        maxWidth: 200
    ---
    </script>
</div>
```

### Follow-up Question Suggestions

The `ChatSuggestion` component generates contextual follow-up questions using the `SuggestFollowupQuesPipeline` to enhance user engagement.

Sources: [libs/ktem/ktem/reasoning/simple.py:166-204](), [libs/ktem/ktem/pages/chat/__init__.py:510-525](), [libs/ktem/ktem/utils/visualize_cited.py:27-142]()

---

# Page: File Management UI

# File Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/index/base.py](libs/ktem/ktem/index/base.py)
- [libs/ktem/ktem/index/file/base.py](libs/ktem/ktem/index/file/base.py)
- [libs/ktem/ktem/index/file/index.py](libs/ktem/ktem/index/file/index.py)
- [libs/ktem/ktem/index/file/pipelines.py](libs/ktem/ktem/index/file/pipelines.py)
- [libs/ktem/ktem/index/file/ui.py](libs/ktem/ktem/index/file/ui.py)
- [libs/ktem/requirements.txt](libs/ktem/requirements.txt)
- [scripts/migrate/migrate_chroma_db.py](scripts/migrate/migrate_chroma_db.py)

</details>



The File Management UI is the interface component of Kotaemon that handles the uploading, indexing, and management of documents. This page explains the architecture, components, and workflows of the document management system in Kotaemon.

## Purpose and Scope

This document covers:
- The user interface for file uploading and management
- How files are processed and indexed
- File operations (viewing, deleting, downloading)
- Organization features like file grouping

For information about how these files are used in the chat interface, see [Chat Interface](#4.1).

## Architecture Overview

The File Management UI is built on top of the FileIndex system, which provides storage and retrieval capabilities for documents. The UI allows users to interact with this system through a web interface.

### File Management UI Architecture

```mermaid
flowchart TD
    subgraph "FileIndexPage UI Components"
        files["self.files: File"]
        urls["self.urls: gr.Textbox"]
        reindex["self.reindex: gr.Checkbox"]
        upload_button["self.upload_button: gr.Button"]
        file_list["self.file_list: gr.DataFrame"]
        group_list["self.group_list: gr.DataFrame"]
        chunks["self.chunks: gr.HTML"]
        filter["self.filter: gr.Textbox"]
    end

    subgraph "Core Pipeline Classes"
        IndexDocumentPipeline["IndexDocumentPipeline"]
        DocumentRetrievalPipeline["DocumentRetrievalPipeline"]
        IndexPipeline["IndexPipeline"]
        VectorIndexing["VectorIndexing"]
    end

    subgraph "FileIndex._resources Dictionary"
        Source["Source: SQLAlchemy Table"]
        Index["Index: SQLAlchemy Table"]
        FileGroup["FileGroup: SQLAlchemy Table"]
        VectorStore["VectorStore: BaseVectorStore"]
        DocStore["DocStore: BaseDocumentStore"]
        FileStoragePath["FileStoragePath: Path"]
    end

    subgraph "DirectoryUpload Component"
        dir_path["self.path: gr.Textbox"]
        dir_reindex["self.reindex: gr.Checkbox"]
        dir_upload["self.upload_button: gr.Button"]
    end

    files --> IndexDocumentPipeline
    urls --> IndexDocumentPipeline
    dir_path --> IndexDocumentPipeline
    upload_button --> IndexDocumentPipeline
    
    IndexDocumentPipeline --> IndexPipeline
    IndexPipeline --> VectorIndexing
    
    IndexPipeline --> Source
    IndexPipeline --> Index
    VectorIndexing --> VectorStore
    VectorIndexing --> DocStore
    IndexPipeline --> FileStoragePath

    DocumentRetrievalPipeline --> Index
    DocumentRetrievalPipeline --> VectorStore
    DocumentRetrievalPipeline --> DocStore

    file_list --> Source
    group_list --> FileGroup
    chunks --> DocStore
```

Sources: [libs/ktem/ktem/index/file/ui.py:131-149](), [libs/ktem/ktem/index/file/ui.py:286-340](), [libs/ktem/ktem/index/file/index.py:156-163](), [libs/ktem/ktem/index/file/pipelines.py:328-350]()

### File Upload and Indexing Flow

```mermaid
sequenceDiagram
    participant User
    participant FileIndexPage
    participant FileIndex
    participant IndexDocumentPipeline
    participant IndexPipeline
    participant VectorIndexing
    participant engine as "SQLAlchemy engine"
    
    User->>FileIndexPage: self.upload_button.click()
    FileIndexPage->>FileIndexPage: index_fn()
    FileIndexPage->>FileIndex: get_indexing_pipeline()
    FileIndex->>IndexDocumentPipeline: get_pipeline()
    FileIndexPage->>IndexDocumentPipeline: stream()
    
    IndexDocumentPipeline->>IndexPipeline: route()
    IndexDocumentPipeline->>IndexPipeline: stream()
    IndexPipeline->>IndexPipeline: get_id_if_exists()
    IndexPipeline->>IndexPipeline: store_file() / store_url()
    IndexPipeline->>engine: Add to Source table
    
    IndexPipeline->>IndexPipeline: loader.load_data()
    IndexPipeline->>IndexPipeline: handle_docs()
    IndexPipeline->>IndexPipeline: handle_chunks_docstore()
    IndexPipeline->>VectorIndexing: add_to_docstore()
    IndexPipeline->>engine: Add to Index table (relation_type="document")
    
    IndexPipeline->>IndexPipeline: handle_chunks_vectorstore()
    IndexPipeline->>VectorIndexing: add_to_vectorstore()
    IndexPipeline->>engine: Add to Index table (relation_type="vector")
    
    IndexPipeline-->>FileIndexPage: yield Document(channel="debug")
    FileIndexPage->>FileIndexPage: list_file()
    FileIndexPage-->>User: Update self.file_list
    
    User->>FileIndexPage: self.file_list.select()
    FileIndexPage->>FileIndexPage: interact_file_list()
    FileIndexPage->>FileIndexPage: file_selected()
    FileIndexPage->>engine: Query Index & DocStore
    FileIndexPage-->>User: Update self.chunks HTML
```

Sources: [libs/ktem/ktem/index/file/ui.py:863-894](), [libs/ktem/ktem/index/file/pipelines.py:598-654](), [libs/ktem/ktem/index/file/pipelines.py:424-463](), [libs/ktem/ktem/index/file/pipelines.py:781-837]()

## UI Components

The File Management UI is built using Gradio, a Python library for creating web interfaces. It provides several key components:

### File Upload Interfaces

The system offers three ways to add documents:

1. **File Upload** - Upload individual files directly from your device
2. **Web URLs** - Add documents by providing web links
3. **Directory Upload** - Upload entire directories at once

### File Upload UI Components

```mermaid
classDiagram
    class FileIndexPage {
        +_index: FileIndex
        +_supported_file_types: list
        +_supported_file_types_str: str
        +files: File
        +urls: gr.Textbox
        +reindex: gr.Checkbox
        +upload_button: gr.Button
        +file_list: gr.DataFrame
        +file_list_state: gr.State
        +chunks: gr.HTML
        +filter: gr.Textbox
        +selected_file_id: gr.State
        +selected_panel: gr.Markdown
        +upload_progress_panel: gr.Column
        +upload_result: gr.Textbox
        +upload_info: gr.Textbox
        +on_building_ui()
        +on_register_events()
        +on_register_quick_uploads()
        +upload_instruction() str
        +render_file_list()
        +index_fn()
        +list_file()
        +interact_file_list()
        +file_selected()
        +delete_event()
        +download_single_file()
        +download_all_files()
        +delete_all_files()
        +set_file_id_selector()
    }
    
    class DirectoryUpload {
        +_index: FileIndex
        +_supported_file_types: list
        +_supported_file_types_str: str
        +path: gr.Textbox
        +reindex: gr.Checkbox
        +upload_button: gr.Button
        +on_building_ui()
    }
    
    class File {
        +type: str
        +GRADIO_CACHE: Path
        +_process_single_file(f: FileData) NamedString | bytes
    }
    
    FileIndexPage --> File: self.files
    FileIndexPage ..> DirectoryUpload: can contain
    File --|> gr.File: extends
```

Sources: [libs/ktem/ktem/index/file/ui.py:131-149](), [libs/ktem/ktem/index/file/ui.py:78-102](), [libs/ktem/ktem/index/file/ui.py:104-129](), [libs/ktem/ktem/index/file/ui.py:150-234]()

### File Listing and Operations

The UI displays indexed files in a table format with the following operations:

- **View** - Display file content and chunks
- **Delete** - Remove the file from the system
- **Download** - Download the indexed file
- **Chat** - Navigate to chat interface with this file selected

```
+----------------+----------------+-------+--------+-------------+----------------+
| id             | name           | size  | tokens | loader      | date_created   |
+----------------+----------------+-------+--------+-------------+----------------+
| 123abc...      | document1.pdf  | 1.2MB | 12,450 | AdobeReader | 2023-06-01... |
| 456def...      | document2.txt  | 56KB  | 3,200  | Unstructured| 2023-06-02... |
+----------------+----------------+-------+--------+-------------+----------------+
```

Sources: [libs/ktem/ktem/index/file/ui.py:166-220]()

### File Group Management

Users can organize files into groups for easier management and retrieval:

### File Group Management UI

```mermaid
classDiagram
    class FileGroup {
        +__tablename__: f"index__{id}__group"
        +id: String PK
        +name: String
        +date_created: DateTime
        +user: String
        +data: JSON
        +__table_args__: UniqueConstraint
    }
    
    class FileIndexPage {
        +group_list: gr.DataFrame
        +group_list_state: gr.State
        +group_name: gr.Textbox
        +group_files: gr.Dropdown
        +group_save_button: gr.Button
        +group_delete_button: gr.Button
        +group_add_button: gr.Button
        +group_chat_button: gr.Button
        +group_close_button: gr.Button
        +selected_group_id: gr.State
        +_group_info_panel: gr.Column
        +group_label: gr.Markdown
        +render_group_list()
        +save_group()
        +delete_group()
        +list_group()
        +interact_group_list()
        +set_group_id_selector()
        +list_file_names()
    }
    
    FileIndexPage --> FileGroup: manages via _resources
```

Sources: [libs/ktem/ktem/index/file/ui.py:235-284](), [libs/ktem/ktem/index/file/index.py:127-151](), [libs/ktem/ktem/index/file/ui.py:957-1021]()

## Indexing Process

When a file is uploaded, the system processes it through the following steps:

1. **File Storage** - The file is stored on disk and referenced in the database
2. **Text Extraction** - Content is extracted using appropriate loaders based on file type
3. **Document Chunking** - Content is split into manageable chunks
4. **Embedding Generation** - Vector embeddings are created for each chunk
5. **Storage** - Chunks and embeddings are stored in document and vector stores

```mermaid
flowchart TD
    Upload["File Upload"] --> Store["Store File on Disk"]
    Store --> Extract["Extract Content"]
    Extract --> Split["Split into Chunks"]
    Split --> Tables["Extract Tables"]
    Split --> Figures["Extract Figures"]
    Split --> Text["Process Text"]
    Tables & Figures & Text --> Embed["Generate Embeddings"]
    Embed --> VSStore["Store in Vector Store"]
    Embed --> DSStore["Store in Document Store"]
    Embed --> DBIndex["Create Index References"]
```

Sources: [libs/ktem/ktem/index/file/pipelines.py:328-463](), [libs/ktem/ktem/index/file/pipelines.py:657-837]()

### Supported File Types and Loaders

The system supports various file types with specialized loaders configured in `IndexDocumentPipeline.readers`:

| File Type | Loader Options | Features | Code Reference |
|-----------|----------------|----------|----------------|
| `.pdf` | `unstructured` (default) | Basic text extraction | `KH_DEFAULT_FILE_EXTRACTORS[".pdf"]` |
| | `adobe_reader` | Figure+table extraction | `reader_mode == "adobe"` |
| | `azure_reader` | Figure+table extraction | `reader_mode == "azure-di"` |
| | `docling_reader` | Figure+table extraction | `reader_mode == "docling"` |
| `.txt` | `unstructured` | Text extraction | `KH_DEFAULT_FILE_EXTRACTORS[".txt"]` |
| Web URLs | `web_reader` | Website content | `is_url()` detection |
| Other | `unstructured` | Fallback loader | Default for unsupported extensions |

Sources: [libs/ktem/ktem/index/file/pipelines.py:673-687](), [libs/ktem/ktem/index/file/pipelines.py:728-751](), [libs/ktem/ktem/index/file/pipelines.py:689-707](), [libs/ktem/ktem/index/file/pipelines.py:723-727]()

## Data Storage Architecture

The FileIndex system uses several storage components:

### Database Tables

1. **Source Table** - Stores information about indexed files
2. **Index Table** - Maintains relationships between sources and chunks
3. **FileGroup Table** - Stores file grouping information

```mermaid
erDiagram
    Source {
        string id PK
        string name
        string path
        int size
        datetime date_created
        string user
        json note
    }
    
    Index {
        int id PK
        string source_id FK
        string target_id
        string relation_type
        string user
    }
    
    FileGroup {
        string id PK
        string name
        datetime date_created
        string user
        json data
    }
    
    Source ||--o{ Index : "referenced by"
    FileGroup }o--o{ Source : "contains"
```

Sources: [libs/ktem/ktem/index/file/index.py:60-151]()

### Vector and Document Stores

- **Vector Store** - Stores vector embeddings for efficient similarity search
- **Document Store** - Stores document chunks and metadata
- **File Storage** - Stores the actual files on disk

Sources: [libs/ktem/ktem/index/file/index.py:153-163]()

## User Interface Implementation Details

### FileIndexPage Implementation Details

The `FileIndexPage` class extends `BasePage` and implements the complete file management interface:

```mermaid
classDiagram
    class BasePage {
        +_app: BaseApp
        +public_events: list
        +on_subscribe_public_events()
    }
    
    class FileIndexPage {
        +_index: FileIndex
        +_supported_file_types: list[str]
        +_supported_file_types_str: str
        +selected_panel_false: str
        +selected_panel_true: str
        +public_events: list[str]
        
        %% File Upload Components
        +files: File
        +urls: gr.Textbox
        +reindex: gr.Checkbox
        +upload_button: gr.Button
        
        %% File Management Components
        +file_list: gr.DataFrame
        +file_list_state: gr.State
        +filter: gr.Textbox
        +selected_file_id: gr.State
        +selected_panel: gr.Markdown
        +chunks: gr.HTML
        
        %% File Operation Buttons
        +chat_button: gr.Button
        +delete_button: gr.Button
        +download_single_button: gr.DownloadButton
        +deselect_button: gr.Button
        +is_zipped_state: gr.State
        
        %% Bulk Operations
        +download_all_button: gr.DownloadButton
        +delete_all_button: gr.Button
        +delete_all_button_confirm: gr.Button
        +delete_all_button_cancel: gr.Button
        
        %% Progress Tracking
        +upload_progress_panel: gr.Column
        +upload_result: gr.Textbox
        +upload_info: gr.Textbox
        +btn_close_upload_progress_panel: gr.Button
        
        %% Group Management
        +group_list: gr.DataFrame
        +group_list_state: gr.State
        +group_name: gr.Textbox
        +group_files: gr.Dropdown
        +group_save_button: gr.Button
        +group_add_button: gr.Button
        +group_delete_button: gr.Button
        +group_chat_button: gr.Button
        +group_close_button: gr.Button
        +selected_group_id: gr.State
        +_group_info_panel: gr.Column
        +group_label: gr.Markdown
        
        %% Quick Upload Support
        +quick_upload_state: gr.State
        
        %% Core Methods
        +__init__(app, index)
        +upload_instruction() str
        +render_file_list()
        +render_group_list()
        +on_building_ui()
        +on_subscribe_public_events()
        +on_register_events()
        +on_register_quick_uploads()
        
        %% File Operations
        +file_selected(file_id) tuple
        +delete_event(file_id) tuple
        +download_single_file(is_zipped_state, file_id) tuple
        +download_all_files() gr.DownloadButton
        +delete_all_files(file_list)
        +set_file_id_selector(selected_file_id) list
        
        %% List Management
        +list_file(user_id, filter_text) tuple
        +interact_file_list(file_list) tuple
        +list_group(user_id, file_list_state) tuple
        +interact_group_list(group_list_state) tuple
        +save_group(group_id, name, files, user_id)
        +delete_group(group_id)
        +list_file_names(file_list_state) list
        
        %% Indexing Methods
        +index_fn(files, urls, reindex, settings, user_id) tuple
        +index_fn_file_with_default_loaders() list
        +index_fn_url_with_default_loaders() list
    }
    
    FileIndexPage --|> BasePage
    FileIndexPage --> FileIndex: self._index
```

Sources: [libs/ktem/ktem/index/file/ui.py:131-149](), [libs/ktem/ktem/index/file/ui.py:286-340](), [libs/ktem/ktem/index/file/ui.py:342-394](), [libs/ktem/ktem/index/file/ui.py:726-1022]()

### Event Registration

The UI registers several event handlers to process user interactions through `on_register_events()`:

| Event Type | Handler Method | Trigger | Purpose |
|------------|---------------|---------|---------|
| Upload Events | `upload_button.click()` → `index_fn()` | File upload button | Process file uploads and indexing |
| File Selection | `file_list.select()` → `interact_file_list()` | DataFrame row selection | Display file contents and metadata |
| File Operations | `delete_button.click()` → `delete_event()` | Delete button | Remove files from system |
| | `download_single_button.click()` → `download_single_file()` | Download button | Download processed files |
| | `chat_button.click()` → `set_file_id_selector()` | Chat button | Navigate to chat with file selected |
| Group Management | `group_save_button.click()` → `save_group()` | Group save button | Create/update file groups |
| | `group_delete_button.click()` → `delete_group()` | Group delete button | Remove file groups |
| | `group_list.select()` → `interact_group_list()` | Group list selection | Select and edit groups |
| Quick Upload | `quick_file_upload.upload()` → `index_fn_file_with_default_loaders()` | Chat page upload | Fast upload from chat interface |

Sources: [libs/ktem/ktem/index/file/ui.py:726-1022](), [libs/ktem/ktem/index/file/ui.py:863-922](), [libs/ktem/ktem/index/file/ui.py:594-721]()

### Quick Upload Integration from Chat Interface

The file management system integrates with the chat interface through `on_register_quick_uploads()` for seamless file uploading:

```mermaid
flowchart TD
    subgraph "Chat Page Components"
        chat_page["self._app.chat_page"]
        quick_file_upload["quick_file_upload"]
        quick_urls["quick_urls"]
        quick_file_upload_status["quick_file_upload_status"]
        indices_input["_indices_input[0], _indices_input[1]"]
    end
    
    subgraph "FileIndexPage Quick Upload"
        quick_upload_state["self.quick_upload_state"]
        index_fn_file["index_fn_file_with_default_loaders()"]
        index_fn_url["index_fn_url_with_default_loaders()"]
        onFileIndexChanged["onFileIndex{id}Changed events"]
    end
    
    subgraph "JavaScript Integration"
        chat_input_focus_js["chat_input_focus_js"]
        chat_input_focus_js_with_submit["chat_input_focus_js_with_submit"]
        update_file_list_js["update_file_list_js"]
    end
    
    quick_file_upload --> quickUploadedEvent["quickUploadedEvent"]
    quick_urls --> quickURLUploadedEvent["quickURLUploadedEvent"]
    
    quickUploadedEvent --> index_fn_file
    quickURLUploadedEvent --> index_fn_url
    
    index_fn_file --> quick_upload_state
    index_fn_url --> quick_upload_state
    
    quick_upload_state --> onFileIndexChanged
    onFileIndexChanged --> indices_input
    
    quickUploadedEvent --> chat_input_focus_js_with_submit
    quickURLUploadedEvent --> chat_input_focus_js_with_submit
    
    quickUploadedEvent --> list_file["list_file()"]
    list_file --> file_list["self.file_list"]
```

Sources: [libs/ktem/ktem/index/file/ui.py:594-725](), [libs/ktem/ktem/index/file/ui.py:32-75](), [libs/ktem/ktem/index/file/ui.py:607-664](), [libs/ktem/ktem/index/file/ui.py:666-721]()

## Retrieval Process for Chat

When files are used in the chat interface, the system uses the `DocumentRetrievalPipeline` to retrieve relevant document chunks:

1. The selected file IDs are passed to the retrieval pipeline
2. Relevant document chunks are retrieved based on the query
3. Optional reranking can be applied to improve relevance
4. Results are returned to the chat interface for use by the LLM

```mermaid
flowchart TD
    Query["User Query"] --> Retriever["DocumentRetrievalPipeline"]
    FileIDs["Selected File IDs"] --> Retriever
    
    Retriever --> VectorSearch["Vector Similarity Search"]
    VectorSearch --> RetrieveChunks["Retrieve Document Chunks"]
    
    RetrieveChunks --> Reranking["Optional Reranking"]
    Reranking --> RelevanceScoring["LLM Relevance Scoring"]
    
    RelevanceScoring --> Results["Retrieved Documents"]
    Results --> Chat["Chat Interface"]
```

Sources: [libs/ktem/ktem/index/file/pipelines.py:80-221]()

## Configuration Options

The File Management UI can be configured through various settings from `FileIndex.get_admin_settings()` and pipeline user settings:

### Admin Settings (Build-time)

| Setting | Default | Component | Description |
|---------|---------|-----------|-------------|
| `embedding` | "default" | dropdown | Embedding model from `embedding_models_manager` |
| `supported_file_types` | ".pdf, .txt" | text | File extensions that can be uploaded |
| `max_file_size` | 1000 | number | Maximum file size in MB (0 = disabled) |
| `max_number_of_files` | 0 | number | Total file limit (0 = disabled) |
| `private` | False | radio | Files private to each user |
| `chunk_size` | 0 | number | Tokens per chunk (0 = use dev setting) |
| `chunk_overlap` | 0 | number | Overlapping tokens between chunks |

### User Settings (Runtime)

| Setting | Default | Component | Description |
|---------|---------|-----------|-------------|
| `reader_mode` | "default" | dropdown | PDF extraction method |
| `num_retrieval` | 10 | number | Document chunks to retrieve |
| `retrieval_mode` | "hybrid" | dropdown | Vector/text/hybrid search |
| `prioritize_table` | False | checkbox | Extract surrounding tables |
| `mmr` | False | checkbox | Use Maximum Marginal Relevance |
| `use_reranking` | True | checkbox | Apply document reranking |
| `use_llm_reranking` | varies | checkbox | LLM relevance scoring |

Sources: [libs/ktem/ktem/index/file/index.py:376-437](), [libs/ktem/ktem/index/file/pipelines.py:689-706](), [libs/ktem/ktem/index/file/pipelines.py:223-278]()

## Summary

The File Management UI provides a comprehensive interface for uploading, indexing, and managing documents in the Kotaemon RAG system. It supports various file types, extraction methods, and organization features that enable effective document management for retrieval-augmented generation.

The system is built around the `FileIndex` class that manages storage resources, and the `FileIndexPage` class that provides the user interface. Documents are processed through specialized indexing pipelines that extract, chunk, and embed content for efficient retrieval during chat interactions.

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pages/app/ext/user-management.md](docs/pages/app/ext/user-management.md)
- [libs/kotaemon/kotaemon/embeddings/base.py](libs/kotaemon/kotaemon/embeddings/base.py)
- [libs/kotaemon/kotaemon/embeddings/openai.py](libs/kotaemon/kotaemon/embeddings/openai.py)
- [libs/kotaemon/kotaemon/embeddings/tei_endpoint_embed.py](libs/kotaemon/kotaemon/embeddings/tei_endpoint_embed.py)
- [libs/kotaemon/kotaemon/indices/rankings/cohere.py](libs/kotaemon/kotaemon/indices/rankings/cohere.py)
- [libs/kotaemon/kotaemon/rerankings/base.py](libs/kotaemon/kotaemon/rerankings/base.py)
- [libs/kotaemon/kotaemon/rerankings/cohere.py](libs/kotaemon/kotaemon/rerankings/cohere.py)
- [libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py](libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py)
- [libs/kotaemon/kotaemon/storages/docstores/lancedb.py](libs/kotaemon/kotaemon/storages/docstores/lancedb.py)
- [libs/kotaemon/tests/simple_pipeline.py](libs/kotaemon/tests/simple_pipeline.py)
- [libs/ktem/ktem/embeddings/ui.py](libs/ktem/ktem/embeddings/ui.py)
- [libs/ktem/ktem/index/manager.py](libs/ktem/ktem/index/manager.py)
- [libs/ktem/ktem/index/ui.py](libs/ktem/ktem/index/ui.py)
- [libs/ktem/ktem/llms/manager.py](libs/ktem/ktem/llms/manager.py)
- [libs/ktem/ktem/llms/ui.py](libs/ktem/ktem/llms/ui.py)
- [libs/ktem/ktem/pages/resources/__init__.py](libs/ktem/ktem/pages/resources/__init__.py)
- [libs/ktem/ktem/pages/resources/user.py](libs/ktem/ktem/pages/resources/user.py)
- [libs/ktem/ktem/utils/file.py](libs/ktem/ktem/utils/file.py)

</details>



Resource Management provides administrative interfaces for configuring and managing AI resources that power the RAG application. This includes LLM management, embedding model management, reranking model configuration, and user administration.

## Overview

The `ResourcesTab` class coordinates multiple management interfaces for different AI resource types:

```mermaid
flowchart TD
    ResourcesTab["ResourcesTab"]-->LLMManagement["LLMManagement"]
    ResourcesTab-->EmbeddingManagement["EmbeddingManagement"] 
    ResourcesTab-->RerankingManagement["RerankingManagement"]
    ResourcesTab-->UserManagement["UserManagement"]
    
    LLMManagement-->llms["llms (LLMManager)"]
    EmbeddingManagement-->embedding_models_manager["embedding_models_manager"]
    
    llms-->LLMTable["LLMTable (SQLite)"]
    embedding_models_manager-->EmbeddingTable["EmbeddingTable (SQLite)"]
    UserManagement-->User["User (SQLite)"]
    
    subgraph "AI Resource Types"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"]
        LCOllamaChat["LCOllamaChat"]
        OpenAIEmbeddings["OpenAIEmbeddings"]
        CohereReranking["CohereReranking"]
        TeiFastReranking["TeiFastReranking"]
    end
```

## Resource Management Pattern

Each AI resource type follows a consistent CRUD pattern:

| Operation | UI Component | Backend Method | Database Action |
|-----------|--------------|----------------|-----------------|
| Create | `btn_new.click` | `manager.add()` | `session.add()` |
| Read | `list_*()` | `manager.info()` | `select()` |
| Update | `btn_edit_save.click` | `manager.update()` | `session.commit()` |
| Delete | `btn_delete_yes.click` | `manager.delete()` | `session.delete()` |
| Test | `btn_test_connection.click` | `check_connection()` | N/A |

Sources: [libs/ktem/ktem/pages/resources/__init__.py:13-64]()

## LLM Management

The `LLMManagement` class provides a Gradio-based interface for configuring language models. The backend `LLMManager` handles model storage and instantiation.

### LLM Architecture

```mermaid
flowchart TD
    LLMManagement["LLMManagement (UI)"]-->llms["llms (LLMManager)"]
    
    subgraph "LLMManager Internal State"
        _models["_models: dict[str, ChatLLM]"]
        _info["_info: dict[str, dict]"]
        _default["_default: str"]
        _vendors["_vendors: list[Type]"]
    end
    
    llms-->_models
    llms-->_info
    llms-->_default
    llms-->_vendors
    
    subgraph "Vendor Classes"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"] 
        LCAnthropicChat["LCAnthropicChat"]
        LCGeminiChat["LCGeminiChat"]
        LCCohereChat["LCCohereChat"]
        LCOllamaChat["LCOllamaChat"]
        LlamaCppChat["LlamaCppChat"]
    end
    
    _vendors-->ChatOpenAI
    _vendors-->AzureChatOpenAI
    _vendors-->LCAnthropicChat
    _vendors-->LCGeminiChat
    _vendors-->LCCohereChat
    _vendors-->LCOllamaChat
    _vendors-->LlamaCppChat
    
    llms-->LLMTable["LLMTable (SQLite)"]
```

### LLM Configuration Storage

LLM configurations are stored in `LLMTable` with the following schema:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | String | Unique identifier |
| `spec` | JSON | Serialized model configuration |
| `default` | Boolean | Default model flag |

The `spec` field contains the model class and parameters:

```yaml
__type__: kotaemon.llms.ChatOpenAI
api_key: sk-xxx
model: gpt-4
temperature: 0.7
```

Sources: [libs/ktem/ktem/llms/manager.py:13-79](), [libs/ktem/ktem/llms/ui.py:23-30]()

### LLM UI Components

The `LLMManagement` class contains key Gradio components:

| Component | Purpose | Event Handler |
|-----------|---------|---------------|
| `llm_list` | DataFrame showing configured LLMs | `list_llms()` |
| `llm_choices` | Dropdown for vendor selection | `on_llm_vendor_change()` |
| `btn_new` | Add new LLM | `create_llm()` |
| `btn_edit_save` | Save LLM changes | `save_llm()` |
| `btn_test_connection` | Test LLM connectivity | `check_connection()` |
| `btn_delete_yes` | Confirm LLM deletion | `delete_llm()` |

### LLM Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant LLMManagement
    participant llms as "llms (LLMManager)"
    participant LLMTable
    
    User->>LLMManagement: "Select vendor, enter spec"
    User->>LLMManagement: "btn_new.click()"
    LLMManagement->>LLMManagement: "create_llm()"
    LLMManagement->>llms: "add(name, spec, default)"
    llms->>LLMTable: "session.add(LLMTable)"
    LLMTable-->>llms: "commit"
    llms->>llms: "load()"
    llms-->>LLMManagement: "success"
    LLMManagement-->>User: "gr.Info('LLM created')"
```

Sources: [libs/ktem/ktem/llms/ui.py:31-166](), [libs/ktem/ktem/llms/manager.py:161-182]()

### LLM Connection Testing

The `check_connection()` method validates LLM configurations:

```mermaid
sequenceDiagram
    participant User
    participant LLMManagement
    participant deserialize
    participant ChatLLM
    
    User->>LLMManagement: "btn_test_connection.click()"
    LLMManagement->>LLMManagement: "check_connection()"
    LLMManagement->>deserialize: "deserialize(spec)"
    deserialize-->>LLMManagement: "ChatLLM instance"
    LLMManagement->>ChatLLM: "llm('Hi')"
    
    alt Success
        ChatLLM-->>LLMManagement: "response"
        LLMManagement-->>User: "Connection success"
    else Error
        ChatLLM-->>LLMManagement: "Exception"
        LLMManagement-->>User: "Connection failed"
    end
```

The test sends a simple "Hi" message to verify the LLM responds correctly.

Sources: [libs/ktem/ktem/llms/ui.py:332-369]()

### LLM Manager Backend

The `LLMManager` class manages the LLM pool:

| Method | Purpose |
|--------|---------|
| `load()` | Load models from `LLMTable` into `_models` dict |
| `get_default()` | Return default LLM instance |
| `add(name, spec, default)` | Create new LLM configuration |
| `update(name, spec, default)` | Modify existing LLM |
| `delete(name)` | Remove LLM configuration |
| `vendors()` | Return available vendor classes |

The manager uses `deserialize()` from theflow to instantiate LLM objects from stored specifications.

Sources: [libs/ktem/ktem/llms/manager.py:13-224]()

## Embedding Model Management

The `EmbeddingManagement` class provides configuration for embedding models used in vector retrieval. The backend `embedding_models_manager` handles model lifecycle.

### Embedding Management Architecture

```mermaid
flowchart TD
    EmbeddingManagement["EmbeddingManagement (UI)"]-->embedding_models_manager["embedding_models_manager"]
    
    subgraph "Embedding Vendors"
        OpenAIEmbeddings["OpenAIEmbeddings"]
        AzureOpenAIEmbeddings["AzureOpenAIEmbeddings"]
        TeiEndpointEmbeddings["TeiEndpointEmbeddings"]
        OtherEmbeddings["Other Langchain Embeddings"]
    end
    
    embedding_models_manager-->OpenAIEmbeddings
    embedding_models_manager-->AzureOpenAIEmbeddings
    embedding_models_manager-->TeiEndpointEmbeddings
    embedding_models_manager-->OtherEmbeddings
    
    embedding_models_manager-->EmbeddingTable["EmbeddingTable (SQLite)"]
    
    subgraph "Key Methods"
        create_emb["create_emb()"]
        check_connection["check_connection()"]
        save_emb["save_emb()"]
        delete_emb["delete_emb()"]
    end
```

### Embedding UI Components

| Component | Purpose | Method |
|-----------|---------|--------|
| `emb_list` | DataFrame of configured embeddings | `list_embeddings()` |
| `emb_choices` | Vendor selection dropdown | `on_emb_vendor_change()` |
| `btn_new` | Create embedding model | `create_emb()` |
| `btn_test_connection` | Test embedding API | `check_connection()` |

Sources: [libs/ktem/ktem/embeddings/ui.py:23-137]()

### Embedding Configuration Examples

The embedding models support various providers with specific parameter requirements:

**OpenAI Embeddings:**
```yaml
__type__: kotaemon.embeddings.OpenAIEmbeddings
api_key: sk-xxx
model: text-embedding-ada-002
dimensions: 1536
```

**Azure OpenAI Embeddings:**
```yaml
__type__: kotaemon.embeddings.AzureOpenAIEmbeddings
api_key: your-api-key
azure_endpoint: https://your-resource.openai.azure.com/
azure_deployment: your-deployment-name
api_version: 2023-05-15
```

**TEI Endpoint Embeddings:**
```yaml
__type__: kotaemon.embeddings.TeiEndpointEmbeddings
endpoint_url: http://localhost:8080
normalize: true
truncate: true
```

Sources: [libs/kotaemon/kotaemon/embeddings/openai.py:142-257](), [libs/kotaemon/kotaemon/embeddings/tei_endpoint_embed.py:11-33]()

### Embedding Connection Testing

The embedding test validates API connectivity by generating embeddings for test text:

```mermaid
sequenceDiagram
    participant User
    participant EmbeddingManagement
    participant BaseEmbeddings
    
    User->>EmbeddingManagement: "btn_test_connection.click()"
    EmbeddingManagement->>EmbeddingManagement: "check_connection()"
    EmbeddingManagement->>BaseEmbeddings: "emb('Hi')"
    
    alt Success
        BaseEmbeddings-->>EmbeddingManagement: "embedding vector"
        EmbeddingManagement-->>User: "Connection success"
    else Error
        BaseEmbeddings-->>EmbeddingManagement: "Exception"
        EmbeddingManagement-->>User: "Connection failed"
    end
```

The test calls the embedding model's `invoke()` method with the text "Hi" to verify it returns a valid embedding vector.

Sources: [libs/ktem/ktem/embeddings/ui.py:334-371](), [libs/kotaemon/kotaemon/embeddings/base.py:6-29]()

## Reranking Model Management

Reranking models improve retrieval quality by reordering retrieved documents based on relevance scores. The system supports multiple reranking providers.

### Reranking Architecture

```mermaid
flowchart TD
    RerankingManagement["RerankingManagement (UI)"]-->RerankingManager["RerankingManager"]
    
    subgraph "Reranking Models"
        CohereReranking["CohereReranking"]
        TeiFastReranking["TeiFastReranking"]
        OtherRerankers["Other Reranking Models"]
    end
    
    RerankingManager-->CohereReranking
    RerankingManager-->TeiFastReranking
    RerankingManager-->OtherRerankers
    
    subgraph "Reranking Process"
        documents["documents: list[Document]"]
        query["query: str"]
        reranked["reranked: list[Document]"]
    end
    
    documents-->CohereReranking
    query-->CohereReranking
    CohereReranking-->reranked
```

### Reranking Model Examples

**Cohere Reranking:**
```yaml
__type__: kotaemon.rerankings.CohereReranking
model_name: rerank-multilingual-v2.0
cohere_api_key: your-api-key
base_url: https://api.cohere.com
```

**TEI Fast Reranking:**
```yaml
__type__: kotaemon.rerankings.TeiFastReranking
endpoint_url: http://localhost:8081
model_name: rerank-model
is_truncated: true
max_tokens: 512
```

### Reranking Process Flow

The reranking models implement the `BaseReranking.run()` method:

```mermaid
sequenceDiagram
    participant Pipeline as "RAG Pipeline"
    participant Reranker as "BaseReranking"
    participant API as "External API"
    
    Pipeline->>Reranker: "run(documents, query)"
    Reranker->>API: "rerank request"
    API-->>Reranker: "relevance scores"
    Reranker->>Reranker: "update document metadata"
    Reranker-->>Pipeline: "reranked documents"
```

Sources: [libs/kotaemon/kotaemon/rerankings/cohere.py:12-65](), [libs/kotaemon/kotaemon/rerankings/tei_fast_rerank.py:14-88](), [libs/kotaemon/kotaemon/rerankings/base.py:8-13]()


## User Management (Admin Only)

The `UserManagement` class provides administrative control over user accounts, accessible only to admin users.

### User Management Architecture

```mermaid
flowchart TD
    UserManagement["UserManagement"]-->User["User (SQLite Table)"]
    
    subgraph "User Table Schema"
        id["id: int"]
        username["username: str"]
        username_lower["username_lower: str"]
        password["password: str (SHA256)"]
        admin["admin: bool"]
    end
    
    User-->id
    User-->username
    User-->username_lower
    User-->password
    User-->admin
    
    subgraph "Validation Functions"
        validate_username["validate_username()"]
        validate_password["validate_password()"]
        create_user["create_user()"]
    end
    
    UserManagement-->validate_username
    UserManagement-->validate_password
    UserManagement-->create_user
```

### User Operations

| Operation | Method | Validation |
|-----------|--------|------------|
| Create | `create_user()` | Username rules, password complexity |
| List | `list_users()` | Admin privilege check |
| Update | `save_user()` | Username/password validation |
| Delete | `delete_user()` | Cannot delete self |

### Password Security

User passwords are hashed using SHA256:

```python
hashed_password = hashlib.sha256(pwd.encode()).hexdigest()
```

Password validation enforces:
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter  
- At least one digit
- At least one special character

Username validation requires:
- 3-32 characters
- Alphanumeric and underscore only
- Case-insensitive uniqueness

Sources: [libs/ktem/ktem/pages/resources/user.py:30-95](), [libs/ktem/ktem/pages/resources/user.py:120-142]()

## Configuration File Format

All resources in the system use YAML for configuration. The system uses a custom YAML loader that handles timestamps safely:

```python
class YAMLNoDateSafeLoader(yaml.SafeLoader):
    """Load datetime as strings, not dates"""
```

This ensures that date strings in configurations are not automatically converted to datetime objects.

Sources: [libs/ktem/ktem/utils/file.py:1-23]()

## Integration with Configuration System

Resource configurations can also be defined in the application's settings file. For example, LLMs can be configured through the `KH_LLMS` setting:

```python
KH_LLMS = {
    "model-name": {
        "spec": {
            "__type__": "kotaemon.llms.ChatOpenAI",
            "api_key": "sk-xxx",
            "model": "gpt-4"
        },
        "default": True
    }
}
```

This allows pre-configuring resources during application deployment. When the application starts, it will check for these configurations and create them if they don't already exist in the database.

Sources: [libs/ktem/ktem/llms/manager.py:22-35]()

## Resource Management System Architecture

The overall architecture of the resource management system follows this pattern:

```mermaid
classDiagram
    class ResourcesTab {
        +index_management: IndexManagement
        +llm_management: LLMManagement
        +emb_management: EmbeddingManagement
        +rerank_management: RerankingManagement
        +user_management: UserManagement (optional)
        +on_building_ui()
        +on_subscribe_public_events()
        +toggle_user_management()
    }
    
    class BaseManager {
        +load()
        +add(name, spec, default)
        +update(name, spec, default)
        +delete(name)
        +info()
        +get_default()
    }
    
    class LLMManager {
        +_models: dict
        +_info: dict
        +_default: str
        +_vendors: list
        +vendors()
        +load_vendors()
    }
    
    class BaseUI {
        +on_building_ui()
        +on_register_events()
        +create_resource()
        +list_resources()
        +select_resource()
        +save_resource()
        +delete_resource()
        +check_connection()
    }
    
    ResourcesTab --> LLMManagement
    ResourcesTab --> EmbeddingManagement
    ResourcesTab --> IndexManagement
    ResourcesTab --> RerankingManagement
    ResourcesTab --> UserManagement
    
    BaseManager <|-- LLMManager
    BaseManager <|-- EmbeddingManager
    BaseManager <|-- IndexManager
    BaseManager <|-- RerankingManager
    
    BaseUI <|-- LLMManagement
    BaseUI <|-- EmbeddingManagement
    BaseUI <|-- IndexManagement
    BaseUI <|-- RerankingManagement
    
    LLMManagement --> LLMManager
    EmbeddingManagement --> EmbeddingManager
    IndexManagement --> IndexManager
    RerankingManagement --> RerankingManager
```

Each resource type follows a similar pattern with:
1. A manager class that handles backend operations (database interactions, resource initialization)
2. A UI class that provides the user interface components
3. A common interface for CRUD operations

Sources: [libs/ktem/ktem/pages/resources/__init__.py:1-65](), [libs/ktem/ktem/llms/manager.py:13-224](), [libs/ktem/ktem/llms/ui.py:23-387](), [libs/ktem/ktem/embeddings/ui.py:23-393](), [libs/ktem/ktem/index/manager.py:12-201](), [libs/ktem/ktem/index/ui.py:35-329]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/kotaemon/kotaemon/indices/qa/citation_qa.py](libs/kotaemon/kotaemon/indices/qa/citation_qa.py)
- [libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py](libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py)
- [libs/kotaemon/kotaemon/indices/qa/utils.py](libs/kotaemon/kotaemon/indices/qa/utils.py)
- [libs/ktem/ktem/assets/js/pdf_viewer.js](libs/ktem/ktem/assets/js/pdf_viewer.js)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/utils/render.py](libs/ktem/ktem/utils/render.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)

</details>



This document details the rendering utilities, citation display components, PDF viewer integration, and UI component library that power kotaemon's web interface. These components handle the conversion of structured data into HTML, manage interactive elements like citations and PDF previews, and provide a mapping system between application settings and Gradio UI components.

For information about the overall UI structure and page organization, see [User Interface](#4). For chat-specific interface components, see [Chat Interface](#4.1).

## Core Rendering System

The frontend rendering system is built around the `Render` class, which provides static methods for converting various data types into HTML suitable for display in the Gradio interface.

```mermaid
graph TB
    subgraph "Render Class Methods"
        RC["Render"]
        RC --> collapsible["collapsible()"]
        RC --> table["table()"]
        RC --> preview["preview()"]
        RC --> highlight["highlight()"]
        RC --> image["image()"]
        RC --> collapsible_with_header["collapsible_with_header()"]
        RC --> collapsible_with_header_score["collapsible_with_header_score()"]
    end
    
    subgraph "Input Data Types"
        RD["RetrievedDocument"]
        MD["Markdown Text"]
        IT["Image URLs"]
        HT["Highlight Text"]
    end
    
    subgraph "Output Components"
        HC["HTML Collapsibles"]
        HT_OUT["HTML Tables"]
        HL["Highlighted Text"]
        IM["Image Elements"]
        PP["PDF Preview Links"]
    end
    
    RD --> collapsible_with_header
    RD --> collapsible_with_header_score
    MD --> table
    IT --> image
    HT --> highlight
    
    collapsible --> HC
    table --> HT_OUT
    highlight --> HL
    image --> IM
    preview --> PP
    collapsible_with_header --> HC
    collapsible_with_header_score --> HC
```

**Core Rendering Methods**

The `Render` class provides several key methods for HTML generation:

- `collapsible()` - Creates expandable/collapsible sections with headers
- `table()` - Converts markdown tables to HTML with support for code blocks
- `preview()` - Adds PDF preview links with page numbers and search text
- `highlight()` - Wraps text in HTML `<mark>` tags for highlighting
- `image()` - Renders images with optional captions in figure elements

**Document Rendering**

Two specialized methods handle the rendering of retrieved documents:

- `collapsible_with_header()` - Renders documents with file information headers
- `collapsible_with_header_score()` - Includes relevance scores and multiple score types

Sources: [libs/ktem/ktem/utils/render.py:38-238]()

## Settings Component Mapping

The settings system maps application configuration to Gradio UI components through a structured mapping system that converts setting definitions into interactive form elements.

```mermaid
graph LR
    subgraph "Setting Types"
        ST_SINGLE["Single Value Types"]
        ST_SINGLE --> text["text"]
        ST_SINGLE --> number["number"] 
        ST_SINGLE --> checkbox["checkbox"]
        
        ST_CHOICE["Choice Types"]
        ST_CHOICE --> dropdown["dropdown"]
        ST_CHOICE --> radio["radio"]
        ST_CHOICE --> checkboxgroup["checkboxgroup"]
    end
    
    subgraph "Gradio Components"
        GR_SINGLE["gr_cls_single_value"]
        GR_SINGLE --> gr_textbox["gr.Textbox"]
        GR_SINGLE --> gr_number["gr.Number"]
        GR_SINGLE --> gr_checkbox["gr.Checkbox"]
        
        GR_CHOICE["gr_cls_choices"]
        GR_CHOICE --> gr_dropdown["gr.Dropdown"]
        GR_CHOICE --> gr_radio["gr.Radio"]
        GR_CHOICE --> gr_checkboxgroup["gr.CheckboxGroup"]
    end
    
    subgraph "Rendering Function"
        RSI["render_setting_item()"]
    end
    
    text --> gr_textbox
    number --> gr_number
    checkbox --> gr_checkbox
    dropdown --> gr_dropdown
    radio --> gr_radio
    checkboxgroup --> gr_checkboxgroup
    
    ST_SINGLE --> RSI
    ST_CHOICE --> RSI
    GR_SINGLE --> RSI
    GR_CHOICE --> RSI
```

**Component Mappings**

The system uses two dictionaries to map setting types to Gradio components:

| Setting Type | Gradio Component | Use Case |
|--------------|------------------|----------|
| `text` | `gr.Textbox` | String inputs |
| `number` | `gr.Number` | Numeric inputs |
| `checkbox` | `gr.Checkbox` | Boolean flags |
| `dropdown` | `gr.Dropdown` | Single selection from options |
| `radio` | `gr.Radio` | Single selection with radio buttons |
| `checkboxgroup` | `gr.CheckboxGroup` | Multiple selections |

**Settings Page Structure**

The `SettingsPage` class organizes settings into tabs based on functionality:

- **User Tab** - User management and authentication settings
- **General Tab** - Application-level settings
- **Retrieval Settings Tab** - Index-specific configuration
- **Reasoning Settings Tab** - Pipeline-specific options

Sources: [libs/ktem/ktem/pages/settings.py:22-56](), [libs/ktem/ktem/pages/settings.py:277-345]()

## Citation and Evidence Display

The citation system transforms LLM-generated citations into interactive HTML elements that link answers to source documents with precise text highlighting.

```mermaid
graph TB
    subgraph "Citation Processing Pipeline"
        AC["answer_to_citations()"]
        RCL["replace_citation_with_link()"]
        MEI["match_evidence_with_context()"]
        PC["prepare_citations()"]
    end
    
    subgraph "Citation Data Structures"
        IE["InlineEvidence"]
        IE --> start_phrase["start_phrase"]
        IE --> end_phrase["end_phrase"] 
        IE --> idx["idx"]
    end
    
    subgraph "HTML Output"
        CL["Citation Links"]
        HS["Highlighted Spans"]
        CS["Collapsible Sections"]
    end
    
    subgraph "Document Matching"
        FSE["find_start_end_phrase()"]
        FT["find_text()"]
    end
    
    AC --> IE
    IE --> RCL
    RCL --> CL
    
    MEI --> FSE
    MEI --> FT
    MEI --> HS
    
    PC --> CS
    CS --> collapsible_with_header_score
```

**Citation Link Generation**

The system converts citation markers like `【1】` into clickable HTML links:

```html
<a href='#' class='citation' id='mark-1'>【1】</a>
```

**Evidence Highlighting**

Documents are processed to highlight relevant spans that support the generated answer. The highlighting system uses:

- Text matching algorithms to find citation spans in source documents
- HTML `<mark>` tags with unique IDs for cross-referencing
- Score-based ranking to prioritize citation display order

**Citation Visualization Types**

| Citation Type | Pattern | HTML Output |
|---------------|---------|-------------|
| Standard | `【1】` | `<a class='citation' id='mark-1'>【1】</a>` |
| Multiple | `【1,2,3】` | Split into individual links |
| Alternate | `[1]` | Converted to standard format |

Sources: [libs/kotaemon/kotaemon/indices/qa/citation_qa_inline.py:152-191](), [libs/kotaemon/kotaemon/indices/qa/citation_qa.py:322-403]()

## PDF Viewer Integration

The PDF viewer provides interactive document preview functionality with text highlighting and modal display capabilities through client-side JavaScript.

```mermaid
graph TB
    subgraph "PDF Viewer Components"
        PVM["PDF Modal"]
        PVE["pdfjs-viewer-element"]
        MH["Modal Header"]
        MB["Modal Body"]
    end
    
    subgraph "JavaScript Functions"
        CM["createModal()"]
        OM["openModal()"]
        CT["compareText()"]
        APE["assignPdfOnclickEvent()"]
    end
    
    subgraph "User Interactions"
        PL["PDF Links"]
        MC["Modal Close"]
        ME["Modal Expand"]
        TH["Text Highlighting"]
    end
    
    subgraph "Data Attributes"
        DS["data-src"]
        DP["data-page"]
        DSE["data-search"]
    end
    
    PL --> OM
    OM --> PVM
    PVM --> PVE
    
    CM --> PVM
    OM --> CT
    CT --> TH
    
    DS --> OM
    DP --> OM
    DSE --> OM
    
    MC --> close_action["Hide Modal"]
    ME --> expand_action["Toggle Fullscreen"]
```

**Modal Management**

The PDF viewer uses a modal overlay system with:

- Dynamic modal creation on first use
- Expandable/collapsible interface
- Scroll position preservation
- Integration with the main chat interface

**Text Highlighting Algorithm**

The `compareText()` function implements fuzzy text matching:

1. Extracts text spans from PDF pages using DOM queries
2. Computes similarity ratios using longest common subsequence
3. Highlights spans with match ratio > 0.5
4. Applies CSS highlighting classes

**Preview Link Generation**

The `Render.preview()` method generates PDF links with embedded metadata:

```html
<a href="#" class="pdf-link" 
   data-src="/file=path/to/document.pdf" 
   data-page="5" 
   data-search="search text">
   [Preview]
</a>
```

Sources: [libs/ktem/ktem/assets/js/pdf_viewer.js:1-186](), [libs/ktem/ktem/utils/render.py:74-124]()

## HTML Generation and Styling

The frontend components generate semantic HTML with specific CSS classes for consistent styling and JavaScript interaction capabilities.

```mermaid
graph LR
    subgraph "HTML Element Types"
        CE["Collapsible Elements"]
        TE["Table Elements"]
        HE["Highlight Elements"]
        IE_HTML["Image Elements"]
        LE["Link Elements"]
    end
    
    subgraph "CSS Classes"
        EC["evidence"]
        CC["citation"]
        HC["highlight"]
        PC["pdf-link"]
        SC["selected"]
    end
    
    subgraph "Interactive Features"
        CL["Click Handlers"]
        TG["Toggleable Content"]
        SR["Score Rendering"]
        MT["Metadata Display"]
    end
    
    CE --> EC
    LE --> PC
    HE --> HC
    LE --> CC
    
    EC --> TG
    PC --> CL
    CC --> CL
    HC --> SR
    
    TG --> MT
    CL --> openModal
    SR --> score_display["Score Visualization"]
```

**CSS Class Structure**

| Class | Purpose | Applied To |
|-------|---------|------------|
| `evidence` | Collapsible document sections | `<details>` elements |
| `citation` | Clickable citation links | `<a>` elements |
| `highlight` | Highlighted text spans | `<mark>` elements |
| `pdf-link` | PDF preview triggers | `<a>` elements |
| `selected` | Active highlights in PDF | `<span>` elements |

**Score Visualization**

Document relevance scores are rendered in nested collapsible sections showing:

- Overall relevance score (primary display)
- Vector store similarity scores
- LLM relevance scores  
- Reranking scores
- Search type indicators (full-text vs. vector)

**Metadata Integration**

HTML elements include structured metadata for:

- Document file paths and page numbers
- Search text for PDF highlighting
- Citation indices for cross-referencing
- Image origins and captions
- Table structure preservation

Sources: [libs/ktem/ktem/utils/render.py:161-237](), [libs/kotaemon/kotaemon/indices/qa/citation_qa.py:358-377]()

---

# Page: Deployment & Development

# Deployment & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-push-docker.yaml](.github/workflows/build-push-docker.yaml)
- [Dockerfile](Dockerfile)
- [docs/pages/app/customize-flows.md](docs/pages/app/customize-flows.md)
- [libs/kotaemon/kotaemon/embeddings/fastembed.py](libs/kotaemon/kotaemon/embeddings/fastembed.py)
- [libs/ktem/ktem/assets/__init__.py](libs/ktem/ktem/assets/__init__.py)
- [libs/ktem/ktem/assets/theme.py](libs/ktem/ktem/assets/theme.py)
- [libs/ktem/ktem/components.py](libs/ktem/ktem/components.py)
- [libs/ktem/ktem/embeddings/__init__.py](libs/ktem/ktem/embeddings/__init__.py)
- [libs/ktem/ktem/embeddings/db.py](libs/ktem/ktem/embeddings/db.py)
- [pyproject.toml](pyproject.toml)
- [scripts/download_pdfjs.sh](scripts/download_pdfjs.sh)
- [scripts/run_linux.sh](scripts/run_linux.sh)
- [scripts/run_macos.sh](scripts/run_macos.sh)
- [scripts/run_windows.bat](scripts/run_windows.bat)

</details>



This document provides an overview of the deployment and development aspects of kotaemon, covering the setup of development environments, deployment strategies, and the overall development workflow. The material focuses on the infrastructure, build processes, and configuration systems that support kotaemon's operation across multiple platforms and deployment scenarios.

For detailed installation instructions, see [Installation & Setup](#5.1). For container-based deployment, see [Docker Deployment](#5.2). For information about testing and continuous integration, see [Testing & CI/CD](#5.3). Development contribution guidelines are covered in [Contributing](#5.4), and documentation processes are detailed in [Documentation System](#5.5). The repository structure is covered in [Repository Structure](#5.6).

## Development Environment Overview

Kotaemon supports multiple development environments with platform-specific setup scripts and conda-based environment management. The system provides automated installation scripts for Windows, macOS, and Linux that handle dependencies, model setup, and application launching.

### Platform Setup Architecture

```mermaid
graph TB
    subgraph "Platform Setup Scripts"
        WIN_SCRIPT["scripts/run_windows.bat"]
        LINUX_SCRIPT["scripts/run_linux.sh"] 
        MACOS_SCRIPT["scripts/run_macos.sh"]
    end
    
    subgraph "Environment Management"
        MINICONDA["Miniconda3 Installation"]
        CONDA_ENV["install_dir/env"]
        PYTHON_310["Python 3.10"]
        KOTAEMON_LIBS["libs/kotaemon + libs/ktem"]
    end
    
    subgraph "Asset Setup"
        PDF_JS["pdfjs-4.0.379-dist"]
        LOCAL_MODEL["serve_local.py"]
        PDFJS_DIR["libs/ktem/ktem/assets/prebuilt/"]
    end
    
    subgraph "Application Launch"
        APP_PY["app.py"]
        GRADIO_SERVER["Gradio Web Interface"]
        THEFLOW_TEMP["THEFLOW_TEMP_PATH=flow_tmp"]
    end
    
    WIN_SCRIPT --> MINICONDA
    LINUX_SCRIPT --> MINICONDA
    MACOS_SCRIPT --> MINICONDA
    
    MINICONDA --> CONDA_ENV
    CONDA_ENV --> PYTHON_310
    PYTHON_310 --> KOTAEMON_LIBS
    
    KOTAEMON_LIBS --> PDF_JS
    PDF_JS --> PDFJS_DIR
    KOTAEMON_LIBS --> LOCAL_MODEL
    
    LOCAL_MODEL --> APP_PY
    PDFJS_DIR --> APP_PY
    APP_PY --> THEFLOW_TEMP
    THEFLOW_TEMP --> GRADIO_SERVER
```

The setup scripts handle architecture detection, dependency installation, and environment configuration automatically. Each script follows a similar pattern: environment validation, dependency installation, kotaemon library setup, asset download, and application launch.

Sources: [scripts/run_windows.bat:1-301](), [scripts/run_macos.sh:1-230](), [scripts/run_linux.sh:1-226]()

## Deployment Architecture

The deployment architecture supports multiple deployment strategies from local development to containerized production environments. The system provides three main deployment paths: direct installation using platform scripts, multi-variant Docker containers, and automated CI/CD deployments.

### Docker Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BASE_LITE["FROM python:3.10-slim AS lite"]
        BASE_FULL["FROM lite AS full"]
        BASE_OLLAMA["FROM full AS ollama"]
    end
    
    subgraph "Lite Variant Dependencies"
        COMMON_DEPS["gcc, g++, poppler-utils, git, curl"]
        KOTAEMON_CORE["libs/kotaemon"]
        KTEM_LIB["libs/ktem"]
        PDFSERVICES["pdfservices-sdk"]
        GRAPHRAG["graphrag<=0.3.6 (amd64 only)"]
    end
    
    subgraph "Full Variant Additions"
        OCR_DEPS["tesseract-ocr, libsm6, libreoffice"]
        TORCH_DEPS["torch, torchvision, torchaudio"]
        UNSTRUCTURED["unstructured[all-docs]"]
        LIGHTRAG["lightrag-hku<=1.3.0, nano-vectordb"]
        DOCLING["docling<=2.5.2"]
    end
    
    subgraph "Ollama Variant Additions" 
        OLLAMA_INSTALL["curl -fsSL https://ollama.com/install.sh"]
        NOMIC_EMBED["ollama pull nomic-embed-text"]
    end
    
    subgraph "CI/CD Deployment"
        GH_WORKFLOW[".github/workflows/build-push-docker.yaml"]
        GHCR_REGISTRY["ghcr.io/cinnamon/kotaemon"]
        VERSION_TAGS["latest-lite, latest-full, latest-ollama"]
        MULTI_ARCH["linux/amd64, linux/arm64"]
    end
    
    BASE_LITE --> COMMON_DEPS
    COMMON_DEPS --> KOTAEMON_CORE
    KOTAEMON_CORE --> KTEM_LIB
    KTEM_LIB --> PDFSERVICES
    PDFSERVICES --> GRAPHRAG
    
    BASE_FULL --> OCR_DEPS
    OCR_DEPS --> TORCH_DEPS
    TORCH_DEPS --> UNSTRUCTURED
    UNSTRUCTURED --> LIGHTRAG
    LIGHTRAG --> DOCLING
    
    BASE_OLLAMA --> OLLAMA_INSTALL
    OLLAMA_INSTALL --> NOMIC_EMBED
    
    GH_WORKFLOW --> GHCR_REGISTRY
    GHCR_REGISTRY --> VERSION_TAGS
    VERSION_TAGS --> MULTI_ARCH
```

### Container Registry and Deployment Pipeline

```mermaid
graph LR
    subgraph "Trigger Events"
        RELEASE_CREATE["release created"]
        VERSION_TAG["tags: v[0-9]+.[0-9]+.[0-9]+"]
        MANUAL_DISPATCH["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        TARGET_LITE["target: lite"]
        TARGET_FULL["target: full"] 
        TARGET_OLLAMA["target: ollama"]
    end
    
    subgraph "Build Process"
        BUILDX_SETUP["docker/setup-buildx-action"]
        QEMU_SETUP["docker/setup-qemu-action"]
        METADATA_ACTION["docker/metadata-action"]
        BUILD_PUSH["docker/build-push-action"]
    end
    
    subgraph "Registry Output"
        GHCR_LITE["ghcr.io/cinnamon/kotaemon:latest-lite"]
        GHCR_FULL["ghcr.io/cinnamon/kotaemon:latest-full"]
        GHCR_OLLAMA["ghcr.io/cinnamon/kotaemon:latest-ollama"]
    end
    
    RELEASE_CREATE --> TARGET_LITE
    VERSION_TAG --> TARGET_FULL
    MANUAL_DISPATCH --> TARGET_OLLAMA
    
    TARGET_LITE --> BUILDX_SETUP
    TARGET_FULL --> QEMU_SETUP
    TARGET_OLLAMA --> METADATA_ACTION
    
    BUILDX_SETUP --> BUILD_PUSH
    QEMU_SETUP --> BUILD_PUSH
    METADATA_ACTION --> BUILD_PUSH
    
    BUILD_PUSH --> GHCR_LITE
    BUILD_PUSH --> GHCR_FULL
    BUILD_PUSH --> GHCR_OLLAMA
```

Sources: [Dockerfile:1-119](), [.github/workflows/build-push-docker.yaml:1-107]()

## Development Workflow

The development workflow encompasses local setup, custom pipeline development, and automated deployment processes. The system supports extending functionality through `BaseComponent` subclassing and pipeline registration via `flowsettings.py`.

### Custom Pipeline Development Workflow

```mermaid
flowchart TB
    subgraph "Pipeline Development"
        BASE_COMPONENT["from kotaemon.base import BaseComponent"]
        CUSTOM_PIPELINE["class CustomPipeline(BaseComponent)"]
        RUN_METHOD["def run(self, **kwargs)"]
        USER_SETTINGS["get_user_settings() classmethod"]
    end
    
    subgraph "Registration Process"
        FLOWSETTINGS_PY["flowsettings.py"]
        KH_REASONING["KH_REASONING = ['module.path.CustomPipeline']"]
        KH_INDEX["KH_INDEX = 'module.path.IndexPipeline'"]
        DISCOVERY["Python module discovery"]
    end
    
    subgraph "Application Integration"
        APP_PY_LAUNCH["python app.py"]
        DYNAMIC_LOAD["Dynamic pipeline loading"]
        SETTINGS_UI["User settings in UI"]
        PIPELINE_SELECTION["Pipeline selection dropdown"]
    end
    
    subgraph "Access Patterns"
        LLM_MANAGER["from ktem.llms.manager import llms"]
        EMBEDDING_MANAGER["from ktem.embeddings.manager import embeddings"]
        DB_ACCESS["from ktem.db.models import Source, Index"]
        VECTORSTORE["get_vectorstore(), get_docstore()"]
    end
    
    BASE_COMPONENT --> CUSTOM_PIPELINE
    CUSTOM_PIPELINE --> RUN_METHOD
    RUN_METHOD --> USER_SETTINGS
    
    USER_SETTINGS --> FLOWSETTINGS_PY
    FLOWSETTINGS_PY --> KH_REASONING
    FLOWSETTINGS_PY --> KH_INDEX
    KH_REASONING --> DISCOVERY
    
    DISCOVERY --> APP_PY_LAUNCH
    APP_PY_LAUNCH --> DYNAMIC_LOAD
    DYNAMIC_LOAD --> SETTINGS_UI
    SETTINGS_UI --> PIPELINE_SELECTION
    
    DYNAMIC_LOAD --> LLM_MANAGER
    DYNAMIC_LOAD --> EMBEDDING_MANAGER  
    DYNAMIC_LOAD --> DB_ACCESS
    DYNAMIC_LOAD --> VECTORSTORE
```

### Release and Deployment Process

```mermaid
flowchart LR
    subgraph "Version Management"
        VERSION_FILE["VERSION file"]
        PYPROJECT_TOML["pyproject.toml"]
        GIT_TAGS["Git version tags"]
        SETUPTOOLS_GIT["setuptools-git-versioning"]
    end
    
    subgraph "Build Triggers"
        RELEASE_CREATE["GitHub release created"]
        VERSION_TAGS["tags: v[0-9]+.[0-9]+.[0-9]+"]
        MANUAL_TRIGGER["workflow_dispatch"]
    end
    
    subgraph "Automated Build"
        DOCKER_MATRIX["Build matrix: lite, full, ollama"]
        MULTIARCH_BUILD["linux/amd64, linux/arm64"]
        GHCR_PUSH["GitHub Container Registry push"]
        CACHE_OPTIMIZATION["GitHub Actions cache"]
    end
    
    subgraph "Deployment Artifacts"
        CONTAINER_IMAGES["ghcr.io/cinnamon/kotaemon:*"]
        PLATFORM_SCRIPTS["scripts/run_*.sh, run_*.bat"]
        PIP_INSTALL["pip install git+https://github.com/..."]
    end
    
    VERSION_FILE --> SETUPTOOLS_GIT
    PYPROJECT_TOML --> SETUPTOOLS_GIT
    GIT_TAGS --> SETUPTOOLS_GIT
    
    SETUPTOOLS_GIT --> RELEASE_CREATE
    RELEASE_CREATE --> DOCKER_MATRIX
    VERSION_TAGS --> MULTIARCH_BUILD
    MANUAL_TRIGGER --> GHCR_PUSH
    
    DOCKER_MATRIX --> CONTAINER_IMAGES
    MULTIARCH_BUILD --> PLATFORM_SCRIPTS
    GHCR_PUSH --> PIP_INSTALL
    CACHE_OPTIMIZATION --> CONTAINER_IMAGES
```

Sources: [docs/pages/app/customize-flows.md:1-233](), [pyproject.toml:1-49](), [.github/workflows/build-push-docker.yaml:26-33]()

## Key Components and Configuration

The development and deployment system relies on several key configuration files and directories that manage environment setup, application data, and build artifacts.

| Component | Location | Purpose |
|-----------|----------|---------|
| Environment Variables | `.env` | API keys, configuration overrides |
| Application Data | `ktem_app_data/` | User data, conversations, indexes |
| Storage Directory | `storage/` | Document storage, vector databases |
| Logs Directory | `logs/` | Application and error logs |
| Temporary Files | `gradio_tmp/` | Gradio UI temporary files |
| Build Artifacts | `build/`, `dist/` | Package build outputs |
| Documentation | `/site` | Generated MkDocs site |

The configuration system uses a hierarchical approach where environment variables can override default settings, and application data is persisted across deployments.

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV_FILE[".env file"]
        ENV_VARS["Environment variables"]
        DEFAULT_CONFIG["Default configuration"]
    end
    
    subgraph "Configuration Processing"
        FLOWSETTINGS_PY["flowsettings.py"]
        CONFIG_MERGE["Configuration merge"]
        VALIDATION["Setting validation"]
    end
    
    subgraph "Application Components"
        APP_INITIALIZATION["Application initialization"]
        MODEL_MANAGERS["Model managers"]
        UI_COMPONENTS["UI components"]
        DATA_STORES["Data stores"]
    end
    
    ENV_FILE --> FLOWSETTINGS_PY
    ENV_VARS --> FLOWSETTINGS_PY
    DEFAULT_CONFIG --> FLOWSETTINGS_PY
    
    FLOWSETTINGS_PY --> CONFIG_MERGE
    CONFIG_MERGE --> VALIDATION
    
    VALIDATION --> APP_INITIALIZATION
    APP_INITIALIZATION --> MODEL_MANAGERS
    APP_INITIALIZATION --> UI_COMPONENTS
    APP_INITIALIZATION --> DATA_STORES
```

Sources: [.gitignore:7](), [.gitignore:466](), [.gitignore:470-479]()

The deployment and development infrastructure supports both rapid local development and scalable production deployment, with automated processes ensuring code quality and consistent builds across different environments.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-bump-and-release.yaml](.github/workflows/auto-bump-and-release.yaml)
- [README.md](README.md)
- [docs/images/chat-demo.gif](docs/images/chat-demo.gif)
- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)
- [libs/ktem/ktem/assets/__init__.py](libs/ktem/ktem/assets/__init__.py)
- [libs/ktem/ktem/assets/theme.py](libs/ktem/ktem/assets/theme.py)
- [libs/ktem/ktem/pages/help.py](libs/ktem/ktem/pages/help.py)
- [pyproject.toml](pyproject.toml)
- [scripts/run_linux.sh](scripts/run_linux.sh)
- [scripts/run_macos.sh](scripts/run_macos.sh)
- [scripts/run_windows.bat](scripts/run_windows.bat)

</details>



This document covers the installation and setup procedures for kotaemon, including both automated setup scripts and manual installation methods. The installation process creates a self-contained Python environment with all required dependencies, downloads necessary assets, and configures the system for initial use.

For Docker-based deployment, see [Docker Deployment](#5.2). For development environment configuration, see [Contributing](#5.4).

## Prerequisites

kotaemon requires the following system prerequisites:

| Requirement | Windows | Linux/macOS |
|-------------|---------|-------------|
| **Operating System** | Windows 10+ (x86_64) | Linux/macOS (x86_64, arm64) |
| **Python** | 3.10+ (installed via Miniconda) | 3.10+ (installed via Miniconda) |
| **Disk Space** | ~3GB free space | ~3GB free space |
| **Network** | Internet connection for downloads | Internet connection for downloads |
| **Path Requirements** | No whitespace in installation path | No whitespace in installation path |

The installation scripts automatically handle Python environment setup through Miniconda, so no pre-existing Python installation is required.

## Automated Installation

### Setup Script Architecture

The automated installation uses platform-specific scripts that follow a consistent workflow:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPath["check_path_for_spaces()"]
    CheckPath --> InstallMini["install_miniconda()"]
    InstallMini --> CreateEnv["create_conda_env()"]
    CreateEnv --> ActivateEnv["activate_conda_env()"]
    ActivateEnv --> InstallDeps["install_dependencies()"]
    InstallDeps --> DownloadPDF["download_and_extract_pdf_js()"]
    DownloadPDF --> SetupModel["setup_local_model()"]
    SetupModel --> LaunchUI["launch_ui()"]
    LaunchUI --> End["Complete"]
    
    InstallMini --> InstallGit["download_and_install_git() (Windows only)"]
    InstallGit --> CreateEnv
```

Sources: [scripts/run_windows.bat:32-66](), [scripts/run_linux.sh:187-225](), [scripts/run_macos.sh:188-229]()

### Windows Installation

Execute the Windows setup script:

```bash
scripts\run_windows.bat
```

The Windows script performs these operations:

1. **Git Installation**: Downloads and installs Portable Git if not available [scripts/run_windows.bat:94-129]()
2. **7-Zip Installation**: Temporarily installs 7-Zip for archive extraction [scripts/run_windows.bat:68-92]()
3. **Miniconda Setup**: Downloads and installs Miniconda to `install_dir\conda` [scripts/run_windows.bat:131-152]()
4. **Environment Creation**: Creates conda environment at `install_dir\env` with Python 3.10 [scripts/run_windows.bat:154-168]()
5. **Package Installation**: Installs `kotaemon` and `ktem` packages [scripts/run_windows.bat:199-232]()

Key variables used:
- `miniconda_download_url`: Miniconda installer URL
- `conda_root`: `%install_dir%\conda`
- `env_dir`: `%install_dir%\env`
- `python_version`: `3.10`

Sources: [scripts/run_windows.bat:6-12](), [scripts/run_windows.bat:32-66]()

### Linux/macOS Installation

Execute the appropriate setup script:

```bash
# Linux
bash scripts/run_linux.sh

# macOS  
bash scripts/run_macos.sh
```

Both Unix scripts share the same function structure with platform-specific URLs:

```mermaid
flowchart LR
    CheckArch["uname -m"] --> SetURL["Set miniconda_url"]
    SetURL --> Download["curl miniconda installer"]
    Download --> Install["bash installer -b -p conda_root"]
```

Architecture detection logic [scripts/run_linux.sh:13-22]():
- `x86_64` → `Miniconda3-latest-Linux-x86_64.sh`
- `arm64/aarch64` → `Miniconda3-latest-Linux-aarch64.sh`

Sources: [scripts/run_linux.sh:11-46](), [scripts/run_macos.sh:11-46]()

## Installation Directory Structure

After successful installation, the directory structure is:

```mermaid
graph TD
    Root["kotaemon/"] --> InstallDir["install_dir/"]
    Root --> LibsDir["libs/"]
    Root --> ScriptsDir["scripts/"]
    Root --> AppPy["app.py"]
    
    InstallDir --> Conda["conda/ (Miniconda)"]
    InstallDir --> Env["env/ (Python Environment)"]
    
    LibsDir --> Kotaemon["kotaemon/ (Core Library)"]
    LibsDir --> Ktem["ktem/ (KTEM Library)"]
    
    Ktem --> Assets["ktem/assets/"]
    Assets --> Prebuilt["prebuilt/"]
    Prebuilt --> PDFJs["pdfjs-4.0.379-dist/"]
    
    ScriptsDir --> ServeLocal["serve_local.py"]
    ScriptsDir --> RunScripts["run_*.sh / run_windows.bat"]
```

Sources: [scripts/run_windows.bat:7-8](), [scripts/run_linux.sh:192-200](), [libs/ktem/ktem/assets/__init__.py:7-10]()

## Manual Installation

### Environment Setup

1. **Create Python Environment**:
```bash
conda create -n kotaemon python=3.10
conda activate kotaemon
```

2. **Install from Source** (if `pyproject.toml` exists):
```bash
pip install -e libs/kotaemon
pip install -e libs/ktem
pip install --no-deps -e .
```

3. **Install from Git** (remote installation):
```bash
pip install git+https://github.com/Cinnamon/kotaemon.git@main#subdirectory=libs/kotaemon
pip install git+https://github.com/Cinnamon/kotaemon.git@main#subdirectory=libs/ktem
pip install --no-deps git+https://github.com/Cinnamon/kotaemon.git@main
```

Sources: [scripts/run_windows.bat:204-220](), [pyproject.toml:20-23]()

### PDF.js Assets

Download and extract PDF.js assets:

```bash
# Define variables
PDF_JS_VERSION="4.0.379"
PDF_JS_DIST="pdfjs-${PDF_JS_VERSION}-dist"
TARGET_DIR="libs/ktem/ktem/assets/prebuilt/${PDF_JS_DIST}"

# Download and extract
curl -L -o pdfjs.zip "https://github.com/mozilla/pdf.js/releases/download/v${PDF_JS_VERSION}/${PDF_JS_DIST}.zip"
unzip pdfjs.zip -d "${TARGET_DIR}"
rm pdfjs.zip
```

The PDF.js configuration is managed through environment variables:
- `PDFJS_VERSION_DIST`: Defaults to `"pdfjs-4.0.379-dist"` [libs/ktem/ktem/assets/__init__.py:7]()
- `PDFJS_PREBUILT_DIR`: Defaults to computed path [libs/ktem/ktem/assets/__init__.py:8-10]()

Sources: [scripts/run_windows.bat:234-267](), [scripts/run_linux.sh:197-200](), [libs/ktem/ktem/assets/__init__.py:7-10]()

## Package Dependencies

### Core Packages

The installation installs two main packages defined in [pyproject.toml:20-23]():

| Package | Repository Path | Purpose |
|---------|----------------|---------|
| `kotaemon` | `libs/kotaemon` | Core RAG and LLM abstractions |
| `ktem` | `libs/ktem` | Application framework and UI components |

### Installation Methods

```mermaid
flowchart TD
    CheckSource["Check for pyproject.toml"] --> SourceInstall["Source Installation"]
    CheckSource --> RemoteInstall["Remote Installation"]
    
    SourceInstall --> InstallKotaemon["pip install -e libs/kotaemon"]
    InstallKotaemon --> InstallKtem["pip install -e libs/ktem"]
    InstallKtem --> InstallApp["pip install --no-deps -e ."]
    
    RemoteInstall --> GitKotaemon["pip install git+...#subdirectory=libs/kotaemon"]
    GitKotaemon --> GitKtem["pip install git+...#subdirectory=libs/ktem"]
    GitKtem --> GitApp["pip install --no-deps git+..."]
```

The `--no-deps` flag prevents dependency conflicts since dependencies are already satisfied by the individual package installations.

Sources: [scripts/run_windows.bat:204-220](), [scripts/run_linux.sh:104-118]()

## Environment Configuration

### Environment Variables

Key environment variables used during installation and runtime:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `THEFLOW_TEMP_PATH` | Temporary directory for flow operations | `flow_tmp` |
| `PDFJS_PREBUILT_DIR` | PDF.js assets directory | Computed path |
| `CONDA_PREFIX` | Active conda environment path | Set by conda |

Sources: [scripts/run_windows.bat:275-276](), [libs/ktem/ktem/assets/__init__.py:7-10]()

### Package Validation

Installation scripts verify successful installation by checking for the `kotaemon` package:

```bash
# Windows
pip list | findstr /C:"kotaemon"

# Linux/macOS  
pip list | grep -q "kotaemon"
```

If validation fails, the environment is cleaned and the installation exits with an error.

Sources: [scripts/run_windows.bat:200-226](), [scripts/run_linux.sh:92-139]()

## Launch Configuration

### Application Startup

The application is launched through [app.py]() with the following environment:

```bash
# Set PDF.js directory
export PDFJS_PREBUILT_DIR="path/to/pdfjs-dist"

# Launch application
python app.py
```

### Local Model Setup

Before launching the UI, the setup scripts execute [scripts/serve_local.py]() to configure local model services:

```bash
python scripts/serve_local.py
```

This script handles local model server initialization and configuration.

Sources: [scripts/run_windows.bat:269-278](), [scripts/run_linux.sh:172-178]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| **Path with spaces error** | Installation path contains whitespace | Move to path without spaces |
| **Conda not found** | Miniconda installation failed | Remove `install_dir` and retry |
| **Environment broken** | Interrupted installation | Remove `install_dir/env` and retry |
| **Git not available** (Windows) | Git installation failed | Manually install Git or retry script |

### Error Handling

The installation scripts implement error handling through:
- Exit codes: `0` for success, `1` for failure
- Cleanup functions: Remove partial installations on failure
- Validation checks: Verify each installation step

Sources: [scripts/run_windows.bat:287-300](), [scripts/run_linux.sh:4-8]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-push-docker.yaml](.github/workflows/build-push-docker.yaml)
- [Dockerfile](Dockerfile)
- [docs/pages/app/customize-flows.md](docs/pages/app/customize-flows.md)
- [libs/kotaemon/kotaemon/embeddings/fastembed.py](libs/kotaemon/kotaemon/embeddings/fastembed.py)
- [libs/ktem/ktem/components.py](libs/ktem/ktem/components.py)
- [libs/ktem/ktem/embeddings/__init__.py](libs/ktem/ktem/embeddings/__init__.py)
- [libs/ktem/ktem/embeddings/db.py](libs/ktem/ktem/embeddings/db.py)
- [scripts/download_pdfjs.sh](scripts/download_pdfjs.sh)

</details>



This document covers the Docker containerization and deployment system for kotaemon, including the multi-stage build process, image variants, and automated CI/CD pipelines. For information about local installation without Docker, see [Installation & Setup](#5.1). For broader deployment and development topics, see [Deployment & Development](#5).

## Purpose and Scope

The Docker deployment system provides three containerized variants of kotaemon with different feature sets and dependencies. The system uses multi-stage builds to optimize image sizes and supports automated building through GitHub Actions with multi-platform distribution via GitHub Container Registry.

## Docker Image Variants

The build system produces three distinct image variants, each targeting different use cases and resource requirements.

### Build Stage Architecture

```mermaid
graph TB
    subgraph "Base Images"
        PY["python:3.10-slim"]
    end
    
    subgraph "Build Stages"
        LITE["lite<br/>Basic RAG functionality"]
        FULL["full<br/>Advanced document processing"]
        OLLAMA["ollama<br/>Bundled local LLM server"]
    end
    
    subgraph "System Dependencies"
        SYS_LITE["git, gcc, poppler-utils<br/>curl, cargo"]
        SYS_FULL["tesseract-ocr, libreoffice<br/>ffmpeg, libmagic-dev"]
        SYS_OLLAMA["ollama binary<br/>embedded models"]
    end
    
    subgraph "Python Packages"
        PY_LITE["kotaemon, ktem<br/>pdfservices-sdk"]
        PY_FULL["kotaemon[adv], unstructured<br/>torch, lightrag-hku, docling"]
        PY_OLLAMA["Same as full<br/>+ ollama integration"]
    end
    
    subgraph "Features"
        FEAT_LITE["Standard document ingestion<br/>Vector search, Basic QA"]
        FEAT_FULL["OCR, Advanced parsing<br/>GraphRAG, Multi-modal"]
        FEAT_OLLAMA["Self-contained deployment<br/>Local embedding models"]
    end
    
    PY --> LITE
    LITE --> FULL
    FULL --> OLLAMA
    
    LITE --> SYS_LITE
    FULL --> SYS_FULL
    OLLAMA --> SYS_OLLAMA
    
    SYS_LITE --> PY_LITE
    SYS_FULL --> PY_FULL
    SYS_OLLAMA --> PY_OLLAMA
    
    PY_LITE --> FEAT_LITE
    PY_FULL --> FEAT_FULL
    PY_OLLAMA --> FEAT_OLLAMA
```

Sources: [Dockerfile:1-119]()

### Lite Variant

The `lite` stage provides the minimal kotaemon installation with core RAG functionality:

| Component | Purpose |
|-----------|---------|
| System packages | `git`, `gcc`, `poppler-utils`, `curl`, `cargo` for basic compilation and PDF processing |
| Python libraries | Core `kotaemon` and `ktem` packages with `pdfservices-sdk` |
| PDF.js integration | Downloaded via `scripts/download_pdfjs.sh` for document viewing |
| GraphRAG support | AMD64-only installation of `graphrag<=0.3.6` |

Sources: [Dockerfile:2-58](), [scripts/download_pdfjs.sh:1-54]()

### Full Variant

The `full` stage extends `lite` with advanced document processing capabilities:

| Component | Purpose |
|-----------|---------|
| OCR engines | `tesseract-ocr` with Japanese language support |
| Document conversion | `libreoffice` for office document processing |
| Media processing | `ffmpeg` for multimedia file handling |
| ML frameworks | `torch`, `torchvision`, `torchaudio` for AI model execution |
| Advanced parsing | `unstructured[all-docs]` for comprehensive document analysis |
| Graph capabilities | `lightrag-hku<=1.3.0`, `nano-vectordb`, `aioboto3` |
| Modern parsing | `docling<=2.5.2` for enhanced document understanding |

Sources: [Dockerfile:61-105]()

### Ollama Variant

The `ollama` stage bundles a local LLM server for self-contained deployments:

- Installs Ollama binary via official installation script
- Pre-downloads `nomic-embed-text` embedding model
- Provides local LLM serving without external API dependencies

Sources: [Dockerfile:108-118]()

## Build System Architecture

The Docker build system uses several optimization techniques and dependency management strategies.

### Multi-Stage Build Process

```mermaid
flowchart TD
    subgraph "Build Context"
        SRC["Source Code<br/>."]
        LAUNCH["launch.sh"]
        ENV[".env.example"]
        SCRIPTS["scripts/download_pdfjs.sh"]
    end
    
    subgraph "Stage: lite"
        APT_LITE["apt-get install<br/>basic dependencies"]
        PDFJS["Download PDF.js<br/>via script"]
        PIP_LITE["pip install<br/>kotaemon, ktem"]
        GRAPHRAG["Conditional GraphRAG<br/>AMD64 only"]
    end
    
    subgraph "Stage: full"
        APT_FULL["apt-get install<br/>advanced dependencies"]
        TORCH["Install PyTorch<br/>CPU variant"]
        UNSTRUCTURED["Install unstructured<br/>all-docs variant"]
        LIGHTRAG["Install LightRAG<br/>ecosystem"]
        DOCLING["Install docling<br/><=2.5.2"]
        NLTK["Download NLTK data<br/>via LlamaIndex"]
    end
    
    subgraph "Stage: ollama"
        OLLAMA_INSTALL["Install Ollama<br/>via curl script"]
        OLLAMA_MODEL["Download models<br/>nomic-embed-text"]
    end
    
    SRC --> APT_LITE
    LAUNCH --> APT_LITE
    ENV --> APT_LITE
    SCRIPTS --> PDFJS
    
    APT_LITE --> PDFJS
    PDFJS --> PIP_LITE
    PIP_LITE --> GRAPHRAG
    
    GRAPHRAG --> APT_FULL
    APT_FULL --> TORCH
    TORCH --> UNSTRUCTURED
    UNSTRUCTURED --> LIGHTRAG
    LIGHTRAG --> DOCLING
    DOCLING --> NLTK
    
    NLTK --> OLLAMA_INSTALL
    OLLAMA_INSTALL --> OLLAMA_MODEL
```

Sources: [Dockerfile:1-119]()

### Build Optimizations

The build process includes several optimization techniques:

- **Cache mounts**: `--mount=type=cache,target=/root/.cache/pip` for pip package caching
- **SSH mounts**: `--mount=type=ssh` for private repository access
- **Conditional installs**: GraphRAG only installed on AMD64 architecture
- **Layer cleanup**: `apt-get autoremove` and cache removal after package installation
- **Environment variables**: `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1` for production optimization

Sources: [Dockerfile:42-56](), [Dockerfile:75-103]()

## CI/CD Pipeline

The automated build and deployment system uses GitHub Actions to build and distribute Docker images.

### Workflow Architecture

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant GA as "GitHub Actions"
    participant GHCR as "GitHub Container Registry"
    participant USER as "End User"
    
    DEV->>GH: "Push tag v*.*.*"
    GH->>GA: "Trigger workflow"
    
    GA->>GA: "Free disk space"
    GA->>GA: "Setup QEMU & Buildx"
    GA->>GA: "Matrix build: lite, full, ollama"
    
    loop "For each variant"
        GA->>GA: "Build multi-platform image"
        GA->>GHCR: "Push tagged image"
    end
    
    GA->>GHCR: "Tag as latest (if release)"
    
    USER->>GHCR: "docker pull"
    GHCR->>USER: "Return image"
```

Sources: [.github/workflows/build-push-docker.yaml:1-107]()

### Build Matrix Configuration

The CI pipeline builds all three variants with the following strategy:

| Parameter | Value |
|-----------|--------|
| `target` | `lite`, `full`, `ollama` |
| `max-parallel` | `1` (sequential builds to manage resource usage) |
| `platforms` | `linux/amd64`, `linux/arm64` |
| `registry` | `ghcr.io` (GitHub Container Registry) |

Sources: [.github/workflows/build-push-docker.yaml:26-33](), [.github/workflows/build-push-docker.yaml:100]()

### Image Tagging Strategy

The workflow applies multiple tags based on trigger conditions:

```mermaid
graph LR
    subgraph "Tag Sources"
        BRANCH["Branch name"]
        SEMVER["Semantic version"]
        LATEST["Latest release"]
    end
    
    subgraph "Generated Tags"
        BRANCH_TAG["branch-{variant}"]
        VERSION_TAG["v1.2.3-{variant}"]
        LATEST_TAG["latest-{variant}"]
    end
    
    subgraph "Examples"
        EX1["main-lite"]
        EX2["v0.1.0-full"]
        EX3["latest-ollama"]
    end
    
    BRANCH --> BRANCH_TAG
    SEMVER --> VERSION_TAG
    LATEST --> LATEST_TAG
    
    BRANCH_TAG --> EX1
    VERSION_TAG --> EX2
    LATEST_TAG --> EX3
```

Sources: [.github/workflows/build-push-docker.yaml:70-86]()

## Configuration and Environment

Docker containers use environment-based configuration through the copied `.env.example` file and runtime environment variables.

### Environment Setup

The container initialization process:

1. **File preparation**: `.env.example` copied to `/app/.env` during build
2. **Environment variables**: `PYTHONDONTWRITEBYTECODE`, `PYTHONUNBUFFERED`, `PYTHONIOENCODING`, `TARGETARCH`
3. **Working directory**: `/app` as primary application directory
4. **Entry point**: `launch.sh` script for container startup

Sources: [Dockerfile:22-25](), [Dockerfile:28](), [Dockerfile:38-39](), [Dockerfile:58]()

### PDF.js Integration

The PDF viewing capability requires downloading and configuring PDF.js:

- **Download script**: `scripts/download_pdfjs.sh` handles PDF.js acquisition
- **Version**: Fixed at `4.0.379` for consistency
- **Target directory**: `/app/libs/ktem/ktem/assets/prebuilt/pdfjs-dist`
- **Source**: Mozilla PDF.js releases from GitHub

Sources: [Dockerfile:30-34](), [scripts/download_pdfjs.sh:44-46]()

## Multi-Platform Support

The build system supports multiple CPU architectures through QEMU emulation and BuildKit.

### Platform Configuration

| Platform | Support Level | Special Considerations |
|----------|---------------|----------------------|
| `linux/amd64` | Full | GraphRAG enabled, all features available |
| `linux/arm64` | Partial | GraphRAG disabled, core functionality only |

The architecture-specific installation logic:

```bash
if [ "$TARGETARCH" = "amd64" ]; then 
    pip install "graphrag<=0.3.6" future; 
fi
```

Sources: [Dockerfile:18-19](), [Dockerfile:50](), [.github/workflows/build-push-docker.yaml:60-64]()

### Build Infrastructure

The CI system uses specialized GitHub Actions for multi-platform builds:

- **QEMU setup**: `docker/setup-qemu-action@v3` with `tonistiigi/binfmt:latest`
- **BuildKit**: `docker/setup-buildx-action@v3` for advanced build features
- **Cache optimization**: GitHub Actions cache for faster subsequent builds

Sources: [.github/workflows/build-push-docker.yaml:60-68](), [.github/workflows/build-push-docker.yaml:105-106]()

---

# Page: Testing & CI/CD

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style-check.yaml](.github/workflows/style-check.yaml)
- [.github/workflows/unit-test.yaml](.github/workflows/unit-test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [libs/kotaemon/kotaemon/embeddings/voyageai.py](libs/kotaemon/kotaemon/embeddings/voyageai.py)
- [libs/kotaemon/kotaemon/rerankings/__init__.py](libs/kotaemon/kotaemon/rerankings/__init__.py)
- [libs/kotaemon/kotaemon/rerankings/voyageai.py](libs/kotaemon/kotaemon/rerankings/voyageai.py)
- [libs/kotaemon/tests/conftest.py](libs/kotaemon/tests/conftest.py)
- [libs/kotaemon/tests/test_embedding_models.py](libs/kotaemon/tests/test_embedding_models.py)
- [libs/ktem/ktem/rerankings/manager.py](libs/ktem/ktem/rerankings/manager.py)

</details>



This document covers the testing framework and continuous integration/continuous deployment (CI/CD) system used in kotaemon. It explains how automated testing is structured, the CI/CD workflows that ensure code quality, and how the testing system handles optional dependencies and external service integrations.

For information about deployment and Docker build processes, see [Docker Deployment](#5.2). For contributing guidelines and development setup, see [Contributing](#5.4).

## CI/CD Pipeline Overview

The kotaemon project uses GitHub Actions for automated testing and quality assurance. The CI/CD system consists of two main workflows that run on every pull request and push to the main branches.

```mermaid
graph TB
    subgraph "GitHub Events"
        PR["Pull Request"]
        PUSH["Push to main/develop"]
    end
    
    subgraph "CI/CD Workflows"
        UNIT_TEST["unit-test.yaml<br/>Unit Testing"]
        STYLE_CHECK["style-check.yaml<br/>Style & Quality"]
    end
    
    subgraph "Unit Test Jobs"
        MATRIX["Matrix Strategy<br/>Python 3.10, 3.11<br/>Ubuntu Only"]
        CACHE["Dependency Caching<br/>setuptools-git-versioning"]
        OS_DEPS["OS Dependencies<br/>poppler-utils<br/>tesseract-ocr"]
        PYTEST["pytest Execution<br/>libs/kotaemon/tests"]
    end
    
    subgraph "Style Check Jobs"
        PRE_COMMIT["pre-commit/action@v3.0.0<br/>Code Formatting<br/>Linting"]
    end
    
    subgraph "Test Execution Environment"
        TEMP_PATH["THEFLOW_TEMP_PATH=./tmp"]
        TIMEOUT["20 minute timeout"]
        PYTHON_LOC["pythonLocation caching"]
    end
    
    PR --> UNIT_TEST
    PR --> STYLE_CHECK
    PUSH --> UNIT_TEST  
    PUSH --> STYLE_CHECK
    
    UNIT_TEST --> MATRIX
    MATRIX --> CACHE
    CACHE --> OS_DEPS
    OS_DEPS --> PYTEST
    
    STYLE_CHECK --> PRE_COMMIT
    
    PYTEST --> TEMP_PATH
    PYTEST --> TIMEOUT
    CACHE --> PYTHON_LOC
```

**Sources:** [.github/workflows/unit-test.yaml:1-110](), [.github/workflows/style-check.yaml:1-21]()

## Unit Testing Framework

The kotaemon project uses `pytest` as its primary testing framework. Tests are organized in the `libs/kotaemon/tests/` directory and focus on testing core components with appropriate mocking for external dependencies.

### Test Execution Strategy

The unit test workflow implements several key strategies:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Matrix Testing** | Python 3.10, 3.11 on Ubuntu | Ensure compatibility across Python versions |
| **Dependency Caching** | `setuptools-git-versioning` based cache keys | Speed up CI runs by reusing installed packages |
| **Conditional Caching** | `[ignore cache]` commit message support | Allow cache bypass during debugging |
| **OS Dependencies** | `poppler-utils`, `tesseract-ocr` installation | Support document processing tests |
| **Timeout Protection** | 20-minute job timeout | Prevent hanging tests from blocking CI |

```mermaid
sequenceDiagram
    participant "GitHub Action" as GHA
    participant "Cache System" as CACHE  
    participant "Python Environment" as PYENV
    participant "Test Suite" as TESTS
    participant "External APIs" as APIs
    
    GHA->>GHA: "Checkout code"
    GHA->>GHA: "Check commit message for [ignore cache]"
    GHA->>CACHE: "Generate cache key from setuptools-git-versioning"
    CACHE->>GHA: "Return cached dependencies or miss"
    
    alt Cache Miss
        GHA->>PYENV: "pip install kotaemon[all]"
        GHA->>CACHE: "Save new cache"
    end
    
    GHA->>GHA: "Install OS packages (poppler, tesseract)"
    GHA->>TESTS: "Execute pytest in libs/kotaemon/"
    
    TESTS->>APIs: "Mock external API calls"
    APIs->>TESTS: "Return test fixtures"
    TESTS->>GHA: "Test results"
```

**Sources:** [.github/workflows/unit-test.yaml:22-110]()

## Test Structure and Organization

The test suite is structured around component-specific test modules with shared configuration and utilities. The testing system handles optional dependencies gracefully through conditional skipping.

### Test Configuration System

The `conftest.py` file provides the foundation for the testing system:

```mermaid
graph TD
    subgraph "Test Configuration"
        CONFTEST["conftest.py<br/>Central Configuration"]
        FIXTURES["@pytest.fixture<br/>mock_google_search"]
    end
    
    subgraph "Dependency Detection Functions"
        CHECK_HAYSTACK["if_haystack_not_installed()"]
        CHECK_SBERT["if_sentence_bert_not_installed()"]
        CHECK_FASTEMBED["if_sentence_fastembed_not_installed()"]
        CHECK_UNSTRUCTURED["if_unstructured_pdf_not_installed()"]
        CHECK_COHERE["if_cohere_not_installed()"]
        CHECK_LLAMACPP["if_llama_cpp_not_installed()"]
        CHECK_VOYAGEAI["if_voyageai_not_installed()"]
    end
    
    subgraph "Skip Decorators"
        SKIP_HAYSTACK["skip_when_haystack_not_installed"]
        SKIP_SBERT["skip_when_sentence_bert_not_installed"]
        SKIP_FASTEMBED["skip_when_fastembed_not_installed"]
        SKIP_UNSTRUCTURED["skip_when_unstructured_pdf_not_installed"]
        SKIP_COHERE["skip_when_cohere_not_installed"]
        SKIP_LLAMACPP["skip_llama_cpp_not_installed"]
        SKIP_VOYAGEAI["skip_when_voyageai_not_installed"]
    end
    
    subgraph "Test Modules"
        EMB_TESTS["test_embedding_models.py<br/>Embedding API Testing"]
        OTHER_TESTS["Other Test Modules<br/>(Component Specific)"]
    end
    
    CONFTEST --> FIXTURES
    CONFTEST --> CHECK_HAYSTACK
    CONFTEST --> CHECK_SBERT
    CONFTEST --> CHECK_FASTEMBED
    CONFTEST --> CHECK_UNSTRUCTURED
    CONFTEST --> CHECK_COHERE
    CONFTEST --> CHECK_LLAMACPP
    CONFTEST --> CHECK_VOYAGEAI
    
    CHECK_HAYSTACK --> SKIP_HAYSTACK
    CHECK_SBERT --> SKIP_SBERT
    CHECK_FASTEMBED --> SKIP_FASTEMBED
    CHECK_UNSTRUCTURED --> SKIP_UNSTRUCTURED
    CHECK_COHERE --> SKIP_COHERE
    CHECK_LLAMACPP --> SKIP_LLAMACPP
    CHECK_VOYAGEAI --> SKIP_VOYAGEAI
    
    SKIP_SBERT --> EMB_TESTS
    SKIP_FASTEMBED --> EMB_TESTS
    SKIP_COHERE --> EMB_TESTS
    SKIP_VOYAGEAI --> EMB_TESTS
    FIXTURES --> EMB_TESTS
```

**Sources:** [libs/kotaemon/tests/conftest.py:1-113]()

### Embedding Model Testing Architecture

The `test_embedding_models.py` demonstrates the testing approach for external API integrations:

```mermaid
graph LR
    subgraph "Test Functions"
        TEST_AZURE["test_azureopenai_embeddings_raw"]
        TEST_OPENAI["test_openai_embeddings_raw"]
        TEST_HF["test_lchuggingface_embeddings"]
        TEST_COHERE["test_lccohere_embeddings"]
        TEST_FASTEMBED["test_fastembed_embeddings"]
        TEST_VOYAGE["test_voyageai_embeddings"]
    end
    
    subgraph "Mock Strategies"
        OPENAI_MOCK["@patch openai.resources.embeddings.Embeddings.create"]
        LC_HF_MOCK["@patch langchain.embeddings.huggingface.HuggingFaceBgeEmbeddings.embed_documents"]
        LC_COHERE_MOCK["@patch langchain_cohere.CohereEmbeddings.embed_documents"]
        VOYAGE_MOCK["@patch voyageai.Client.embed"]
        SBERT_MOCK["@patch sentence_transformers.SentenceTransformer"]
    end
    
    subgraph "Test Data"
        OPENAI_FIXTURE["embedding_openai.json<br/>CreateEmbeddingResponse"]
        OPENAI_BATCH_FIXTURE["embedding_openai_batch.json<br/>Batch Response"]
        MOCK_EMBEDDINGS["[[1.0, 2.1, 3.2]]<br/>Static Test Vectors"]
    end
    
    subgraph "Embedding Classes Under Test"
        AZURE_EMB["AzureOpenAIEmbeddings"]
        OPENAI_EMB["OpenAIEmbeddings"]
        HF_EMB["LCHuggingFaceEmbeddings"]
        COHERE_EMB["LCCohereEmbeddings"]
        FASTEMBED_EMB["FastEmbedEmbeddings"]
        VOYAGE_EMB["VoyageAIEmbeddings"]
    end
    
    TEST_AZURE --> OPENAI_MOCK
    TEST_OPENAI --> OPENAI_MOCK
    TEST_HF --> LC_HF_MOCK
    TEST_HF --> SBERT_MOCK
    TEST_COHERE --> LC_COHERE_MOCK
    TEST_VOYAGE --> VOYAGE_MOCK
    
    OPENAI_MOCK --> OPENAI_FIXTURE
    OPENAI_MOCK --> OPENAI_BATCH_FIXTURE
    LC_HF_MOCK --> MOCK_EMBEDDINGS
    LC_COHERE_MOCK --> MOCK_EMBEDDINGS
    VOYAGE_MOCK --> MOCK_EMBEDDINGS
    
    TEST_AZURE --> AZURE_EMB
    TEST_OPENAI --> OPENAI_EMB
    TEST_HF --> HF_EMB
    TEST_COHERE --> COHERE_EMB
    TEST_FASTEMBED --> FASTEMBED_EMB
    TEST_VOYAGE --> VOYAGE_EMB
```

**Sources:** [libs/kotaemon/tests/test_embedding_models.py:1-173]()

## Dependency Management and Conditional Testing

The testing system handles optional dependencies through a comprehensive conditional skipping mechanism. This ensures tests only run when their required dependencies are available.

### Conditional Skip Implementation

| Dependency | Detection Function | Skip Decorator | Usage |
|------------|-------------------|----------------|-------|
| **Haystack** | `if_haystack_not_installed()` | `skip_when_haystack_not_installed` | Document processing tests |
| **SentenceTransformers** | `if_sentence_bert_not_installed()` | `skip_when_sentence_bert_not_installed` | Local embedding tests |
| **FastEmbed** | `if_sentence_fastembed_not_installed()` | `skip_when_fastembed_not_installed` | Fast embedding tests |
| **Unstructured** | `if_unstructured_pdf_not_installed()` | `skip_when_unstructured_pdf_not_installed` | PDF processing tests |
| **Cohere** | `if_cohere_not_installed()` | `skip_when_cohere_not_installed` | Cohere API tests |
| **LlamaCpp** | `if_llama_cpp_not_installed()` | `skip_llama_cpp_not_installed` | Local LLM tests |
| **VoyageAI** | `if_voyageai_not_installed()` | `skip_when_voyageai_not_installed` | VoyageAI API tests |

### Mock and Fixture Strategy

The testing approach uses extensive mocking to avoid external API calls during CI:

- **API Response Fixtures**: JSON files containing real API response structures ([test_embedding_models.py:24-28]())
- **Method-Level Mocking**: Direct patching of API client methods ([test_embedding_models.py:38-41]())
- **Assertion Helpers**: Standardized validation of embedding results ([test_embedding_models.py:31-36]())

**Sources:** [libs/kotaemon/tests/conftest.py:18-112](), [libs/kotaemon/tests/test_embedding_models.py:114-173]()

## Style Checking and Code Quality

The project maintains code quality through automated style checking using pre-commit hooks. This ensures consistent formatting and catches common issues before code is merged.

### Style Check Workflow

The `style-check.yaml` workflow runs on every pull request and push to main/develop branches:

- **Trigger Events**: Pull requests and pushes to `main` and `develop` branches
- **Python Version**: Fixed to Python 3.10 for consistency
- **Pre-commit Integration**: Uses `pre-commit/action@v3.0.0` for standardized checks
- **Fast Execution**: Lightweight checks that complete quickly

**Sources:** [.github/workflows/style-check.yaml:1-21]()

## Caching and Performance Optimization

The CI/CD system implements sophisticated caching strategies to reduce build times and resource usage:

### Cache Key Generation

The system uses `setuptools-git-versioning` to generate version-based cache keys:

```
cache_key = "${runner.os}-py${python.version}-v${package_version}"
```

This ensures caches are invalidated when the codebase version changes but remain stable for repeated runs of the same version.

### Cache Control Features

- **Manual Cache Bypass**: Include `[ignore cache]` in commit messages to force fresh installs
- **Partial Cache Matching**: Uses restore keys to leverage caches from previous versions
- **Conditional Saving**: Only saves new caches when there are changes to avoid redundant storage

The caching system targets the `pythonLocation` directory, which contains all installed Python packages, making it highly effective for reducing dependency installation time.

**Sources:** [.github/workflows/unit-test.yaml:46-98]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page details the contribution process, code standards, issue reporting guidelines, and community interaction protocols for the kotaemon project. It covers the complete development workflow from initial setup through code submission and review.

For information about project setup and installation, see [Installation & Setup](#5.1). For details about the testing framework and CI/CD pipelines, see [Testing & CI/CD](#5.3).

## Development Workflow

The kotaemon project follows a standard fork-and-pull-request workflow with mandatory code quality checks and comprehensive CI/CD validation.

### Fork and Clone Process

```mermaid
graph LR
    GH["github.com/Cinnamon/kotaemon"] --> F["Fork Repository"]
    F --> C["git clone forked-repo"]
    C --> B["git checkout -b feature-branch"]
    B --> S["Setup Development Environment"]
    
    S --> DE["pip install -e libs/kotaemon[dev]"]
    DE --> PC["pre-commit install"]
```

**Development Environment Setup**

The development environment requires installing the kotaemon library in editable mode with development dependencies, as specified in [CONTRIBUTING.md:36](). This enables access to testing frameworks, code quality tools, and pre-commit hooks.

Sources: [CONTRIBUTING.md:33-37](), [CONTRIBUTING.md:21-31]()

### Code Quality Pipeline

The project enforces strict code quality standards through automated tools configured in the pre-commit pipeline.

```mermaid
graph TB
    subgraph "Pre-commit Hooks"
        PC["pre-commit run --all-files"]
        PC --> CY["check-yaml"]
        PC --> CT["check-toml"] 
        PC --> EF["end-of-file-fixer"]
        PC --> TW["trailing-whitespace"]
        PC --> CF["check-added-large-files"]
    end
    
    subgraph "Code Formatting"
        PC --> BL["black"]
        PC --> IS["isort --profile black"]
        PC --> AF["autoflake"]
        PC --> PR["prettier"]
    end
    
    subgraph "Code Analysis"
        PC --> FL["flake8 --max-line-length 88"]
        PC --> MY["mypy --check-untyped-defs"]
        PC --> CS["codespell"]
    end
    
    subgraph "Security Checks"
        PC --> DA["detect-aws-credentials"]
        PC --> DP["detect-private-key"]
        PC --> DS["debug-statements"]
    end
```

**Tool Configuration Details**

- **black**: Code formatting with Python 3 language version [.pre-commit-config.yaml:17-22]()
- **isort**: Import sorting with black profile compatibility [.pre-commit-config.yaml:22-27]()
- **flake8**: Linting with 88-character line length and E203 ignore [.pre-commit-config.yaml:28-33]()
- **mypy**: Type checking with additional dependencies for common libraries [.pre-commit-config.yaml:50-64]()
- **autoflake**: Removes unused imports and variables, excluding test files [.pre-commit-config.yaml:33-44]()

Sources: [.pre-commit-config.yaml:1-71](), [CONTRIBUTING.md:41-45]()

## Commit Message Standards

The project uses Angular convention for commit messages with specific formatting requirements.

### Commit Format Structure

```mermaid
graph LR
    subgraph "Commit Message Format"
        GM["gitmoji"] --> T["type"]
        T --> SC["scope"]
        SC --> SB["subject"]
        SB --> BD["body"]
        BD --> FT["footer"]
    end
    
    subgraph "Example Format"
        EX["docs(api): update api doc"]
    end
```

**Commit Types Classification**

| Type | Purpose | Example |
|------|---------|---------|
| `feat` | New features | `feat(chat): add streaming response` |
| `fix` | Bug fixes | `fix(indexing): resolve document parsing error` |
| `docs` | Documentation changes | `docs(readme): update installation guide` |
| `build` | Build system changes | `build(docker): update base image` |
| `ci` | CI configuration | `ci(github): add workflow for tests` |
| `perf` | Performance improvements | `perf(retrieval): optimize vector search` |
| `refactor` | Code refactoring | `refactor(llm): simplify model loading` |
| `test` | Test additions/updates | `test(pipeline): add unit tests for QA` |

Sources: [CONTRIBUTING.md:73-112](), [CONTRIBUTING.md:81-89]()

## Issue Reporting Process

The project provides structured issue templates for bug reports and feature requests through GitHub's issue template system.

### Bug Report Workflow

```mermaid
graph TB
    BR["Bug Report"] --> DE["Description"]
    BR --> RS["Reproduction Steps"] 
    BR --> SS["Screenshots"]
    BR --> LO["Logs"]
    BR --> EN["Environment Info"]
    
    EN --> BW["Browser Selection"]
    EN --> OS["Operating System"]
    
    subgraph "Required Fields"
        DE
        RS
    end
    
    subgraph "Optional Fields"
        SS
        LO
        BW
        OS
    end
```

**Bug Report Template Structure**

The bug report template in [.github/ISSUE_TEMPLATE/bug_report.yml]() requires:
- Explicit description of the issue [.github/ISSUE_TEMPLATE/bug_report.yml:11-17]()
- Detailed reproduction steps [.github/ISSUE_TEMPLATE/bug_report.yml:18-30]()
- Optional screenshots, logs, and environment details [.github/ISSUE_TEMPLATE/bug_report.yml:31-85]()

### Feature Request Process

```mermaid
graph LR
    FR["Feature Request"] --> RI["Reference Issues"]
    FR --> SU["Summary"]
    FR --> BE["Basic Example"]
    FR --> DR["Drawbacks"]
    FR --> AI["Additional Info"]
    
    subgraph "Required Components"
        SU
        BE
        DR
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-86](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-50](), [CONTRIBUTING.md:69-71]()

## Pull Request Lifecycle

The pull request process includes automated CI validation, manual review, and squash merging.

### PR Validation Pipeline

```mermaid
graph TB
    PR["Pull Request Created"] --> CI["GitHub Actions CI"]
    
    subgraph "Automated Checks"
        CI --> CS["Coding Style Validation"]
        CI --> TI["PR Title Validation"]
        CI --> UT["Unit Tests"]
        CI --> QL["Quality Standards"]
    end
    
    subgraph "Manual Review"
        QL --> MR["Maintainer Review"]
        MR --> FB["Feedback/Changes"]
        FB --> UP["Update PR"]
        UP --> MR
    end
    
    MR --> SM["Squash Merge"]
    
    subgraph "PR Template Requirements"
        CH["Change Summary"]
        TY["Change Type Selection"]
        CL["Review Checklist"]
    end
```

**Pull Request Template Components**

The PR template in [.github/PULL_REQUEST_TEMPLATE.md]() requires:
- Summary of changes and related issue references [.github/PULL_REQUEST_TEMPLATE.md:1-4]()
- Change type classification (feature, bug fix, breaking change) [.github/PULL_REQUEST_TEMPLATE.md:6-10]()
- Self-review checklist including testing and documentation [.github/PULL_REQUEST_TEMPLATE.md:12-18]()

**Squash Merge Convention**

The project uses squash merging, which means individual commit messages within a PR are consolidated. Only the PR title needs to follow the Angular convention, not every individual commit [CONTRIBUTING.md:79]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-19](), [CONTRIBUTING.md:61-67](), [CONTRIBUTING.md:79]()

## Testing Requirements

Contributors must ensure their changes pass both local testing and CI validation before submission.

### Local Testing Workflow

```mermaid
graph LR
    LC["Local Changes"] --> PC["pre-commit run --all-files"]
    PC --> TS["pytest libs/kotaemon/tests/"]
    TS --> PS["All Tests Pass"]
    PS --> CM["git commit"]
    
    PC --> ER["Error Found"]
    ER --> FX["Fix Issues"]
    FX --> PC
```

**Test Execution Commands**

- Pre-commit validation: `pre-commit run --all-files` [CONTRIBUTING.md:44]()
- Unit test execution: `pytest libs/kotaemon/tests/` [CONTRIBUTING.md:50]()

The testing framework validates code quality, style compliance, and functional correctness before allowing code submission.

Sources: [CONTRIBUTING.md:39-51]()

## Community Guidelines

The project maintains community standards through the Contributor Covenant Code of Conduct.

### Code of Conduct Framework

```mermaid
graph TB
    CC["Code of Conduct"] --> PL["Our Pledge"]
    CC --> ST["Community Standards"]
    CC --> EN["Enforcement"]
    
    subgraph "Positive Behaviors"
        EM["Empathy and Kindness"]
        RE["Respectful Communication"]
        CF["Constructive Feedback"]
        AC["Accepting Responsibility"]
    end
    
    subgraph "Enforcement Levels"
        CR["Correction"]
        WA["Warning"]
        TB["Temporary Ban"]
        PB["Permanent Ban"]
    end
    
    ST --> EM
    ST --> RE
    ST --> CF
    ST --> AC
    
    EN --> CR
    EN --> WA
    EN --> TB
    EN --> PB
```

**Community Standards**

The Code of Conduct establishes expectations for:
- Demonstrating empathy and kindness toward other people [CODE_OF_CONDUCT.md:20]()
- Being respectful of differing opinions and experiences [CODE_OF_CONDUCT.md:21]()
- Giving and accepting constructive feedback gracefully [CODE_OF_CONDUCT.md:22]()
- Focusing on community benefit over individual interests [CODE_OF_CONDUCT.md:25-26]()

**Enforcement Guidelines**

The enforcement process follows a progressive approach with four levels of consequences based on community impact severity [CODE_OF_CONDUCT.md:69-113]().

Sources: [CODE_OF_CONDUCT.md:1-129](), [CONTRIBUTING.md:17-19]()

## License and Attribution

All contributions are licensed under the Apache License 2.0, ensuring open source compatibility and commercial use rights [CONTRIBUTING.md:115]().

Contributors retain attribution through the project's contributor recognition system, which displays contributor profiles and maintains contribution history [CONTRIBUTING.md:5-7]().

Sources: [CONTRIBUTING.md:113-116](), [CONTRIBUTING.md:5-7]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-bump-and-release.yaml](.github/workflows/auto-bump-and-release.yaml)
- [README.md](README.md)
- [doc_env_reqs.txt](doc_env_reqs.txt)
- [docs/development/index.md](docs/development/index.md)
- [docs/images/chat-demo.gif](docs/images/chat-demo.gif)
- [docs/images/index-embedding.png](docs/images/index-embedding.png)
- [docs/images/llm-default.png](docs/images/llm-default.png)
- [docs/images/retrieval-setting.png](docs/images/retrieval-setting.png)
- [docs/index.md](docs/index.md)
- [docs/local_model.md](docs/local_model.md)
- [docs/usage.md](docs/usage.md)
- [libs/ktem/ktem/pages/help.py](libs/ktem/ktem/pages/help.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

The Documentation System provides comprehensive technical documentation for the kotaemon project using MkDocs with automated API reference generation and integrated help content delivery. This system covers API documentation, development guides, usage instructions, and deployment information. For information about the development environment setup, see [Installation & Setup](#5.1). For details about the CI/CD workflows that build and deploy documentation, see [Testing & CI/CD](#5.3).

The system serves both end users seeking usage guidance and developers requiring technical API references and contribution guidelines, with integration into the application's help interface.

## Documentation Architecture

The documentation system is built on MkDocs with the Material theme, providing a modern, searchable documentation website. The system automatically generates API documentation from Python docstrings and maintains manually authored guides and tutorials.

### MkDocs Configuration Structure

```mermaid
graph TB
    mkdocs_yml["mkdocs.yml"]
    nav_structure["Navigation Structure"]
    plugin_system["Plugin System"]
    material_theme["Material Theme"]
    markdown_ext["Markdown Extensions"]
    
    subgraph "Core Plugins"
        mkdocstrings_plugin["mkdocstrings[python]"]
        gen_files_plugin["gen-files"]
        git_revision_plugin["git-revision-date-localized"]
        search_plugin["search"]
        literate_nav["literate-nav"]
        section_index["section-index"]
    end
    
    subgraph "Content Sources"
        docs_dir["docs/ directory"]
        kotaemon_source["libs/kotaemon/kotaemon"]
        gen_scripts["docs/scripts/generate_reference_docs.py"]
    end
    
    mkdocs_yml --> nav_structure
    mkdocs_yml --> plugin_system
    mkdocs_yml --> material_theme
    mkdocs_yml --> markdown_ext
    
    plugin_system --> mkdocstrings_plugin
    plugin_system --> gen_files_plugin
    plugin_system --> git_revision_plugin
    plugin_system --> search_plugin
    plugin_system --> literate_nav
    plugin_system --> section_index
    
    gen_files_plugin --> gen_scripts
    mkdocstrings_plugin --> kotaemon_source
    nav_structure --> docs_dir
```

**Sources:** [mkdocs.yml:1-122](), [mkdocs.yml:59-84](), [mkdocs.yml:6-32]()

### Documentation Generation Pipeline

```mermaid
graph LR
    subgraph "Source Content"
        kotaemon_libs["libs/kotaemon/kotaemon/"]
        docs_md["docs/*.md files"]
        gen_reference_script["docs/scripts/generate_reference_docs.py"]
        readme_sections["README.md sections"]
    end
    
    subgraph "Processing"
        mkdocstrings_python["mkdocstrings Python handler"]
        gen_files_execution["gen-files plugin execution"]
        include_markdown["include-markdown plugin"]
        pymdownx_extensions["pymdownx extensions"]
    end
    
    subgraph "Output"
        reference_dir["reference/ directory"]
        summary_md["Summary.md navigation"]
        built_site["Built documentation site"]
        search_index["Search index"]
    end
    
    kotaemon_libs --> mkdocstrings_python
    gen_reference_script --> gen_files_execution
    docs_md --> include_markdown
    readme_sections --> include_markdown
    
    mkdocstrings_python --> reference_dir
    gen_files_execution --> summary_md
    include_markdown --> built_site
    pymdownx_extensions --> built_site
    
    reference_dir --> built_site
    summary_md --> built_site
    built_site --> search_index
```

**Sources:** [mkdocs.yml:59-84](), [mkdocs.yml:34-57](), [mkdocs.yml:76](), [docs/development/index.md:1-6]()

## Documentation Types and Structure

The documentation system provides several distinct types of content, each serving different user needs:

| Documentation Type | Source | Purpose | Examples |
|-------------------|--------|---------|----------|
| Getting Started | Manual Markdown | User onboarding | Quick Start, Basic Usage |
| Development Guides | Manual Markdown | Developer guidance | Creating Components, Customizing Flows |
| API Reference | Auto-generated | Technical reference | Class/function documentation |
| Component Documentation | Manual Markdown | Feature-specific guides | File Index, Settings, Extensions |

### Navigation Structure

The documentation follows a hierarchical structure defined in the MkDocs configuration:

```mermaid
graph TB
    kotaemon_docs["kotaemon Docs"]
    
    subgraph "Main Sections"
        getting_started["Getting Started"]
        development_section["Development"]
        api_reference["API Reference"]
        external_links["External Links"]
    end
    
    subgraph "Getting Started Pages"
        index_md["index.md - Quick Start"]
        usage_md["usage.md - Basic Usage"]
    end
    
    subgraph "Development Pages"
        dev_index_md["development/index.md"]
        customize_flows_md["pages/app/customize-flows.md"]
        create_component_md["development/create-a-component.md"]
        components_section["Components section"]
        contributing_md["development/contributing.md"]
    end
    
    subgraph "Components Documentation"
        file_index_md["pages/app/index/file.md"]
        settings_overview["pages/app/settings/overview.md"]
        user_settings["pages/app/settings/user-settings.md"]
        user_management["pages/app/ext/user-management.md"]
    end
    
    subgraph "Generated API Content"
        reference_dir["reference/ directory"]
        summary_nav["Summary.md navigation"]
    end
    
    subgraph "External Resources"
        changelogs["Changelogs"]
        issue_tracker["Issue Tracker"]
        live_demo["Live Demo"]
    end
    
    kotaemon_docs --> getting_started
    kotaemon_docs --> development_section
    kotaemon_docs --> api_reference
    kotaemon_docs --> external_links
    
    getting_started --> index_md
    getting_started --> usage_md
    
    development_section --> dev_index_md
    development_section --> customize_flows_md
    development_section --> create_component_md
    development_section --> components_section
    development_section --> contributing_md
    
    components_section --> file_index_md
    components_section --> settings_overview
    components_section --> user_settings
    components_section --> user_management
    
    api_reference --> reference_dir
    api_reference --> summary_nav
    
    external_links --> changelogs
    external_links --> issue_tracker
    external_links --> live_demo
```

**Sources:** [mkdocs.yml:6-32]()

## Automated Documentation Generation

The system uses several automated processes to maintain up-to-date documentation:

### API Documentation Generation

The `mkdocstrings` plugin automatically extracts documentation from Python source code:

- **Handler Configuration**: Uses Python handler with specific options for docstring processing
- **Source Paths**: Scans `libs/kotaemon/kotaemon` for Python modules 
- **Filtering**: Excludes private members with `"!^_"` filter
- **Organization**: Orders members by source code appearance with `members_order: source`
- **Signature Separation**: Uses `separate_signature: true` for cleaner display
- **Init Summary**: Includes `__init__` method summaries with `ignore_init_summary: false`

**Sources:** [mkdocs.yml:66-76]()

### Reference Documentation Scripts

The `gen-files` plugin executes generation scripts to create structured API documentation:

- **Script Location**: `docs/scripts/generate_reference_docs.py`
- **Navigation Generation**: Creates `Summary.md` for literate navigation
- **Dynamic Content**: Generates documentation structure based on codebase analysis

**Sources:** [mkdocs.yml:61-65]()

### Enhanced Markdown Processing

The system supports advanced markdown features through extensions:

- **Code Highlighting**: Pygments-based syntax highlighting with line numbers
- **Mermaid Diagrams**: Native support for mermaid diagram rendering
- **Tabbed Content**: Multi-tab content organization
- **Admonitions**: Enhanced callout boxes and alerts

**Sources:** [mkdocs.yml:34-57]()

## Theme and Customization

The documentation uses the Material theme with extensive customization:

### Theme Features

```mermaid
graph TB
    material_theme["Material Theme"]
    
    subgraph "Navigation Features"
        nav_tabs["Navigation Tabs"]
        nav_top["Top Navigation"]
        nav_instant["Instant Navigation"]
        nav_indexes["Section Indexes"]
        toc_follow["TOC Following"]
    end
    
    subgraph "Content Features"
        content_edit["Edit Actions"]
        content_tabs["Content Tabs"]
        content_code["Code Features"]
        content_annotations["Code Annotations"]
    end
    
    subgraph "Search Features"
        search_share["Search Sharing"]
        search_highlight["Search Highlighting"]
        search_suggest["Search Suggestions"]
    end
    
    subgraph "Customization"
        custom_dir["docs/theme - Custom Directory"]
        custom_css["extra/css/code_select.css"]
        custom_js["pymdownx-extras JavaScript"]
        color_scheme["Dracula Color Scheme"]
    end
    
    material_theme --> nav_tabs
    material_theme --> nav_top
    material_theme --> nav_instant
    material_theme --> nav_indexes
    material_theme --> toc_follow
    
    material_theme --> content_edit
    material_theme --> content_tabs
    material_theme --> content_code
    material_theme --> content_annotations
    
    material_theme --> search_share
    material_theme --> search_highlight
    material_theme --> search_suggest
    
    material_theme --> custom_dir
    material_theme --> custom_css
    material_theme --> custom_js
    material_theme --> color_scheme
```

**Sources:** [mkdocs.yml:85-116]()

## Documentation Environment

### Dependencies

The documentation system requires specific packages for building and generating content:

| Package | Purpose |
|---------|---------|
| `mkdocs` | Core documentation generator |
| `mkdocs-material` | Material theme |
| `mkdocstrings[python]` | Python API documentation |
| `mkdocs-gen-files` | Dynamic file generation |
| `mkdocs-literate-nav` | Navigation from markdown |
| `mkdocs-git-revision-date-localized-plugin` | Git-based timestamps |
| `mkdocs-section-index` | Section index pages |
| `mkdocs-include-markdown-plugin[cache]` | Markdown inclusion with caching |
| `mdx_truly_sane_lists` | Enhanced list formatting |

**Sources:** [doc_env_reqs.txt:1-10]()

### Content Inclusion

The system supports content inclusion from the main repository:

- **README Integration**: Development index includes portions of the main README
- **Markers**: Uses comment markers to include specific sections
- **Dynamic Updates**: Content updates automatically with source changes

**Sources:** [docs/development/index.md:1-6]()

## Application Integration

The documentation system integrates with the kotaemon application through the `HelpPage` class, providing in-application help content.

### Help System Architecture

```mermaid
graph TB
    help_page_class["HelpPage class"]
    
    subgraph "Content Sources"
        local_docs["Local docs/ directory"]
        remote_content["Remote GitHub content"]
        cached_changelogs["Cached changelogs"]
    end
    
    subgraph "Help Page Components"
        about_md["about.md content"]
        usage_md_help["usage.md content"]
        changelogs_section["Changelogs section"]
        demo_space_button["Demo space creation"]
    end
    
    subgraph "Content Fetching"
        get_remote_doc["get_remote_doc()"]
        download_changelogs["download_changelogs()"]
        changelogs_cache_dir["changelogs cache directory"]
    end
    
    help_page_class --> local_docs
    help_page_class --> remote_content
    help_page_class --> cached_changelogs
    
    help_page_class --> about_md
    help_page_class --> usage_md_help
    help_page_class --> changelogs_section
    help_page_class --> demo_space_button
    
    remote_content --> get_remote_doc
    remote_content --> download_changelogs
    download_changelogs --> changelogs_cache_dir
```

**Sources:** [libs/ktem/ktem/pages/help.py:34-120](), [libs/ktem/ktem/pages/help.py:13-32]()

### Help Content Delivery

The `HelpPage` class provides flexible content delivery with fallback mechanisms:

| Content Type | Local Source | Remote Fallback | Caching |
|-------------|-------------|-----------------|---------|
| About | `docs/about.md` | GitHub raw content | No |
| Usage Guide | `docs/usage.md` | GitHub raw content | No |
| Changelogs | Local cache | GitHub API | Yes, in `changelogs_cache_dir` |
| Version Info | `KH_APP_VERSION` setting | N/A | No |

The system supports both local documentation files and remote content fetching for deployment scenarios where local files may not be available.

**Sources:** [libs/ktem/ktem/pages/help.py:52-92](), [libs/ktem/ktem/pages/help.py:94-120]()

## Quality Assurance

The documentation system includes validation to ensure content quality:

### Link and Content Validation

```mermaid
graph LR
    validation_config["mkdocs.yml validation"]
    
    subgraph "Validation Checks"
        absolute_links_check["absolute_links: warn"]
        omitted_files_check["omitted_files: warn"] 
        unrecognized_links_check["unrecognized_links: warn"]
    end
    
    subgraph "Build Process"
        warning_generation["Warning generation"]
        build_continuation["Build continues"]
        quality_feedback["Quality feedback"]
    end
    
    validation_config --> absolute_links_check
    validation_config --> omitted_files_check
    validation_config --> unrecognized_links_check
    
    absolute_links_check --> warning_generation
    omitted_files_check --> warning_generation
    unrecognized_links_check --> warning_generation
    
    warning_generation --> build_continuation
    warning_generation --> quality_feedback
```

**Sources:** [mkdocs.yml:118-122]()

## Contributing to Documentation

To contribute to the documentation system:

1. **Install Dependencies**: Use `doc_env_reqs.txt` to set up the documentation environment
2. **Local Development**: Run `mkdocs serve` for live preview during editing
3. **API Documentation**: Ensure Python docstrings follow the project's documentation standards
4. **Manual Content**: Edit markdown files in the `docs/` directory
5. **Testing**: Verify links and content using MkDocs validation features

The documentation builds automatically through the CI/CD system and deploys to GitHub Pages, providing immediate access to updated content.

**Sources:** [mkdocs.yml:1-122](), [doc_env_reqs.txt:1-10]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document details the organization of the kotaemon repository, including the two-library structure, directory conventions, gitignore configuration, and development environment patterns. For information about installation procedures, see [Installation & Setup](#5.1). For Docker-specific structure, see [Docker Deployment](#5.2).

## Project Organization

The kotaemon repository follows a dual-library architecture with clear separation between core abstractions and application-specific functionality.

### High-Level Repository Layout

```mermaid
graph TB
    subgraph "Repository Root"
        kotaemon["libs/kotaemon/<br/>Core Library"]
        ktem["libs/ktem/<br/>Application Layer"]
        examples["examples/<br/>Sample Applications"]
        docs["docs/<br/>Documentation"]
        scripts["scripts/<br/>Installation Scripts"]
        docker["Dockerfile variants<br/>Container Images"]
    end
    
    subgraph "Core Library Structure"
        base["kotaemon/base<br/>BaseComponent System"]
        llms["kotaemon/llms<br/>LLM Abstractions"]
        embeddings["kotaemon/embeddings<br/>Embedding Models"]
        indices["kotaemon/indices<br/>Index Implementations"]
        storages["kotaemon/storages<br/>Storage Backends"]
        retrievers["kotaemon/retrievers<br/>Retrieval Components"]
        parsers["kotaemon/parsers<br/>Document Parsers"]
    end
    
    subgraph "Application Layer Structure"
        app["ktem/app.py<br/>BaseApp Orchestrator"]
        pages["ktem/pages/<br/>UI Components"]
        reasoning["ktem/reasoning/<br/>RAG Pipelines"]
        indexing["ktem/index_types/<br/>Index Management"]
        interface["ktem/interface/<br/>User Interface"]
    end
    
    kotaemon --> base
    kotaemon --> llms
    kotaemon --> embeddings
    kotaemon --> indices
    kotaemon --> storages
    kotaemon --> retrievers
    kotaemon --> parsers
    
    ktem --> app
    ktem --> pages
    ktem --> reasoning
    ktem --> indexing
    ktem --> interface
    
    examples --> ktem
    scripts --> kotaemon
    scripts --> ktem
```

**Sources:** [.gitignore:1-480]()

### Core Libraries Structure

The repository implements a clean separation between reusable components and application logic:

| Library | Purpose | Key Components |
|---------|---------|----------------|
| `kotaemon` | Core abstractions and base components | `BaseComponent`, LLM interfaces, storage backends |
| `ktem` | Application layer and UI implementation | `BaseApp`, Gradio pages, reasoning pipelines |

```mermaid
graph LR
    subgraph "kotaemon Core"
        BaseComponent["BaseComponent<br/>Pipeline Interface"]
        LLMInterface["LLM Interface<br/>Chat Models"]
        StorageBackend["Storage Backend<br/>Vector/Document Stores"]
        IndexBase["Index Base<br/>Search Components"]
    end
    
    subgraph "ktem Application"
        BaseApp["BaseApp<br/>Main Orchestrator"]
        ChatPage["ChatPage<br/>Q&A Interface"]
        FileIndexPage["FileIndexPage<br/>Document Management"]
        ReasoningPipeline["Reasoning Pipeline<br/>RAG Implementation"]
    end
    
    BaseComponent --> BaseApp
    LLMInterface --> ChatPage
    StorageBackend --> ReasoningPipeline
    IndexBase --> FileIndexPage
    
    BaseApp --> ChatPage
    BaseApp --> FileIndexPage
    ChatPage --> ReasoningPipeline
```

**Sources:** [.gitignore:1-480]()

## Development Environment Configuration

### Runtime Data Directories

The repository uses several directories for runtime data and application state, as configured in the gitignore:

```mermaid
graph TB
    subgraph "Runtime Data Structure"
        theflow[".theflow/<br/>Framework Data"]
        appdata["ktem_app_data/<br/>Application Data"]
        gradio["gradio_tmp/<br/>UI Temporary Files"]
        storage["storage/*<br/>Document Storage"]
        logs["logs/<br/>Application Logs"]
    end
    
    subgraph "Development Environment"
        envs["Environment Files<br/>.env, .envrc"]
        venvs["Virtual Environments<br/>*-env/, *install_dir/"]
        assets["examples/example1/assets<br/>Example Data"]
    end
    
    subgraph "Build Artifacts"
        pycache["__pycache__/<br/>Python Bytecode"]
        dist["dist/<br/>Distribution Files"]
        build["build/<br/>Build Output"]
    end
```

**Sources:** [.gitignore:457-480]()

### Environment Management

The gitignore configuration reveals the environment management patterns:

| Pattern | Purpose | Location |
|---------|---------|----------|
| `activate*`, `activate/*` | Virtual environment activation scripts | [.gitignore:4-5]() |
| `kotaemon-env*` | Project-specific environment directories | [.gitignore:6]() |
| `.env`, `.envrc` | Environment variable configuration | [.gitignore:7,465]() |
| `*install_dir/`, `doc_env/` | Installation and documentation environments | [.gitignore:474-475]() |

**Sources:** [.gitignore:4-7,465,474-475]()

## File Exclusion Patterns

### Platform-Specific Exclusions

The repository supports cross-platform development with comprehensive exclusions:

```mermaid
graph TB
    subgraph "Platform Support"
        Linux["Linux Systems<br/>.fuse_hidden*, .Trash-*"]
        macOS["macOS Systems<br/>.DS_Store, ._*"]
        Windows["Windows Systems<br/>Thumbs.db, *.lnk"]
    end
    
    subgraph "Editor Support"
        VSCode["VS Code<br/>.vscode/*, .history/"]
        PyCharm["PyCharm/IntelliJ<br/>.idea/**/"]
        Vim["Vim<br/>*.swp, Session.vim"]
        Emacs["Emacs<br/>*~, .#*"]
    end
    
    subgraph "Language Tooling"
        Python["Python<br/>__pycache__/, *.pyc"]
        Poetry["Poetry<br/>poetry.toml"]
        Ruff["Ruff<br/>.ruff_cache/"]
        MyPy["MyPy<br/>.mypy_cache/"]
    end
```

**Sources:** [.gitignore:59-451]()

### Application-Specific Patterns

The project defines several custom exclusion patterns for application data:

| Pattern | Purpose | Description |
|---------|---------|-------------|
| `*.pdf` | PDF exclusion | Excludes PDF files except test resources |
| `!libs/kotaemon/tests/resources/*.pdf` | Test resource exception | Allows PDFs in test directories |
| `.theflow/` | Framework data | Internal framework state |
| `ktem_app_data/` | Application data | User data and application state |
| `gradio_tmp/` | UI temporary files | Gradio interface temporary files |
| `storage/*` | Document storage | User-uploaded document storage |

**Sources:** [.gitignore:453-480]()

## Security and Secrets Management

The repository implements patterns for secure development:

```mermaid
graph LR
    subgraph "Secret Management"
        gitsecret[".gitsecret/keys/random_seed<br/>Git Secret Keys"]
        secretfiles["!*.secret<br/>Encrypted Secret Files"]
        gpgagent["S.gpg-agent*<br/>GPG Agent Sockets"]
    end
    
    subgraph "Environment Security"
        envfiles[".env, .envrc<br/>Environment Variables"]
        vscode[".vscode/settings.json<br/>Editor Settings"]
    end
    
    gitsecret --> secretfiles
    secretfiles --> envfiles
    gpgagent --> gitsecret
```

**Sources:** [.gitignore:463-469]()

### Documentation and Build Systems

The repository supports multiple documentation and build systems:

| System | Exclusion Pattern | Purpose |
|--------|-------------------|---------|
| MkDocs | `/site` | Documentation site generation |
| Sphinx | `docs/_build/` | Alternative documentation system |
| Python Packaging | `dist/`, `build/`, `*.egg-info/` | Distribution artifacts |
| Testing | `.pytest_cache/`, `.coverage`, `htmlcov/` | Test artifacts and coverage |

**Sources:** [.gitignore:228-295,355]()

## Development Workflow Support

The gitignore configuration supports common development workflows:

```mermaid
graph TB
    subgraph "Development Lifecycle"
        coding["Code Development<br/>Editor configs excluded"]
        testing["Testing<br/>Test artifacts excluded"]
        building["Building<br/>Build outputs excluded"]
        documenting["Documentation<br/>Generated docs excluded"]
    end
    
    subgraph "Supported Tools"
        linting["Linting<br/>Ruff, MyPy caches"]
        formatting["Formatting<br/>Editor configs"]
        packaging["Packaging<br/>Dist, build dirs"]
        containers["Containers<br/>Docker contexts"]
    end
    
    coding --> testing
    testing --> building
    building --> documenting
    
    linting --> coding
    formatting --> coding
    packaging --> building
    containers --> building
```

**Sources:** [.gitignore:218-387]()

This repository structure enables clean separation of concerns, supports multiple development environments, and maintains security best practices while accommodating the complex multi-library architecture of the kotaemon RAG application.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-bump-and-release.yaml](.github/workflows/auto-bump-and-release.yaml)
- [README.md](README.md)
- [doc_env_reqs.txt](doc_env_reqs.txt)
- [docs/development/index.md](docs/development/index.md)
- [docs/images/chat-demo.gif](docs/images/chat-demo.gif)
- [docs/images/index-embedding.png](docs/images/index-embedding.png)
- [docs/images/llm-default.png](docs/images/llm-default.png)
- [docs/images/retrieval-setting.png](docs/images/retrieval-setting.png)
- [docs/index.md](docs/index.md)
- [docs/local_model.md](docs/local_model.md)
- [docs/usage.md](docs/usage.md)
- [libs/ktem/ktem/pages/help.py](libs/ktem/ktem/pages/help.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This guide provides practical instructions for using kotaemon effectively, covering common workflows from initial setup through advanced features. For installation instructions, see the main [README.md](). For developer-focused information about extending the system, see [Extension and Customization](#2.4).

## Quick Start Workflow

The typical kotaemon workflow involves three main phases: model configuration, document processing, and question answering. Here's the complete end-to-end process:

```mermaid
flowchart TD
    A["User"] --> B["Configure Models"]
    B --> C["Upload Documents"] 
    C --> D["Index Documents"]
    D --> E["Ask Questions"]
    E --> F["Review Responses"]
    F --> G["Manage Conversations"]
    
    B --> B1["LLM Setup"]
    B --> B2["Embedding Setup"]
    B --> B3["Optional: Reranking"]
    
    C --> C1["File Upload"]
    C --> C2["URL Import"]
    C --> C3["Text Input"]
    
    D --> D1["FileIndex"]
    D --> D2["GraphRAG"]
    D --> D3["LightRAG"]
    
    E --> E1["Simple QA"]
    E --> E2["Agent-based"]
    E --> E3["Multi-modal"]
```

Sources: [README.md:87-177](), [docs/usage.md:1-158]()

## Model Configuration

### Setting Up Language Models

Model configuration is handled through both the UI and configuration files. The system supports multiple providers through a unified interface:

```mermaid
flowchart LR
    UI["Resources Tab"] --> LLMMan["LLMManager"]
    ENV[".env File"] --> FS["flowsettings.py"]
    FS --> LLMMan
    
    LLMMan --> OpenAI["OpenAI"]
    LLMMan --> Azure["Azure OpenAI"]
    LLMMan --> Local["Local Models"]
    LLMMan --> Other["Other APIs"]
    
    Local --> Ollama["Ollama Server"]
    Local --> GGUF["llama-cpp-python"]
    
    UI --> EmbMan["EmbeddingManager"]
    EmbMan --> OpenAIEmb["OpenAI Embeddings"]
    EmbMan --> LocalEmb["Local Embeddings"]
```

**Via UI (Recommended):**
1. Navigate to `Resources` tab
2. Select `LLMs` sub-tab
3. Click `Add` to configure new models
4. Set model name, provider, and specifications
5. Mark as default if desired
6. Repeat for embedding models in `Embedding Models` sub-tab

**Via Configuration File:**
Models can be pre-configured in [.env]() file:

| Provider | Required Variables | Example Values |
|----------|-------------------|----------------|
| OpenAI | `OPENAI_API_KEY`, `OPENAI_CHAT_MODEL` | `gpt-3.5-turbo` |
| Azure | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY` | Enterprise endpoint |
| Local | `LOCAL_MODEL` | Path to GGUF file |

Sources: [docs/usage.md:1-107](), [libs/ktem/ktem/pages/help.py:34-120](), [flowsettings.py]()

### Local Model Setup

For privacy-focused deployments, local models can be configured through several methods:

**Ollama (Recommended):**
```bash
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

Configure in UI with:
- API Key: `ollama`
- Base URL: `http://localhost:11434/v1/`
- Model: `llama3.1:8b`

**GGUF Models:**
```bash
LOCAL_MODEL=<path/to/model.gguf> python scripts/serve_local.py
```

Sources: [docs/local_model.md:1-78](), [README.md:320-354]()

## Document Management

### Document Processing Pipeline

The document processing system supports multiple file formats and indexing strategies:

```mermaid
flowchart TD
    Upload["File Upload"] --> Readers["DocumentReaders"]
    URLImport["URL Import"] --> Readers
    TextInput["Direct Text"] --> Readers
    
    Readers --> PDFReader["PDFReader"]
    Readers --> DoclingReader["DoclingReader"] 
    Readers --> HTMLReader["HTMLReader"]
    
    PDFReader --> Splitters["TextSplitters"]
    DoclingReader --> Splitters
    HTMLReader --> Splitters
    
    Splitters --> Embeddings["EmbeddingGeneration"]
    Embeddings --> IndexTypes["IndexTypes"]
    
    IndexTypes --> FileIndex["FileIndex"]
    IndexTypes --> GraphRAG["GraphRAG"]
    IndexTypes --> LightRAG["LightRAG"]
    IndexTypes --> NanoGraphRAG["NanoGraphRAG"]
    
    FileIndex --> VectorStore["VectorStore"]
    FileIndex --> DocStore["DocumentStore"]
    GraphRAG --> KnowledgeGraph["KnowledgeGraph"]
```

### Upload and Indexing Workflow

1. **Navigate to File Index Tab**
   - Use drag-and-drop or file selector
   - Supported formats: PDF, DOCX, HTML, XLSX, and more

2. **Configure Processing Options**
   - File loader selection in `Settings → Retrieval Settings`
   - Multimodal options: Azure Document Intelligence, Adobe PDF Extract, Docling

3. **Monitor Processing**
   - Processing status displayed in UI
   - Files appear in file list when complete
   - Indexing happens automatically

4. **Organize Documents**
   - Create collections (private/public)
   - Delete unwanted files
   - Manage access permissions

Sources: [docs/usage.md:109-122](), [README.md:232-240]()

### Advanced Document Processing

**Multimodal Document Parsing:**
Enable OCR, table parsing, and figure extraction through:
- Azure Document Intelligence (API-based)
- Adobe PDF Extract (API-based)  
- Docling (local, open-source)

Configuration in [flowsettings.py:KH_REASONINGS_USE_MULTIMODAL]().

**GraphRAG Setup:**
For knowledge graph-based retrieval:

```bash
# NanoGraphRAG (Recommended)
pip install nano-graphrag
USE_NANO_GRAPHRAG=true python app.py

# LightRAG
pip install git+https://github.com/HKUDS/LightRAG.git
USE_LIGHTRAG=true python app.py
```

Sources: [README.md:181-225]()

## Chat and Question Answering

### Chat Interface Overview

The chat interface consists of three main regions optimized for document-based QA:

```mermaid
flowchart LR
    ChatUI["Chat Interface"] --> ConvPanel["Conversation Panel"]
    ChatUI --> ChatPanel["Chat Panel"]
    ChatUI --> InfoPanel["Information Panel"]
    
    ConvPanel --> ConvMgmt["Conversation Management"]
    ConvPanel --> IndexSelect["Index Selection"]
    
    ChatPanel --> MessageInput["Message Input"]
    ChatPanel --> StreamResp["Streaming Responses"]
    
    InfoPanel --> Citations["Citations"]
    InfoPanel --> Evidence["Evidence"]
    InfoPanel --> Scores["Relevance Scores"]
    InfoPanel --> PDFViewer["PDF Viewer"]
```

### Question Answering Workflow

**Basic QA Process:**
1. Select conversation or create new one
2. Choose document scope:
   - `Disabled`: No document context
   - `Search All`: All indexed files
   - `Select`: Choose specific files
3. Enter question in chat panel
4. Review response with citations
5. Examine evidence and scores in information panel

**Understanding Response Quality:**
The system provides multiple relevance scores:

| Score Type | Description | Quality Ranking |
|------------|-------------|-----------------|
| Answer Confidence | LLM's confidence in response | High reliability |
| LLM Relevant Score | LLM-judged relevance | Best quality |
| Reranking Score | Cohere reranking model | Good quality |
| Vector Score | Embedding similarity | Basic quality |

Sources: [docs/usage.md:123-158]()

### Advanced Reasoning Pipelines

The system supports multiple reasoning approaches configurable in [flowsettings.py:KH_REASONINGS]():

**Available Pipelines:**
- `FullQAPipeline`: Standard RAG with hybrid retrieval
- `FullDecomposeQAPipeline`: Multi-step question decomposition
- `ReactAgentPipeline`: Reasoning + Acting agent
- `RewooAgentPipeline`: Reasoning Without Observation agent

**Pipeline Selection:**
Configure active pipelines in [flowsettings.py]() or through settings UI:

```python
KH_REASONINGS = [
    "ktem.reasoning.simple.FullQAPipeline",
    "ktem.reasoning.simple.FullDecomposeQAPipeline", 
    "ktem.reasoning.react.ReactAgentPipeline",
    "ktem.reasoning.rewoo.RewooAgentPipeline",
]
```

Sources: [flowsettings.py:269-275](), [libs/ktem/ktem/reasoning/]()

## Advanced Features

### GraphRAG Implementation

For complex knowledge discovery, kotaemon supports multiple GraphRAG implementations:

```mermaid
flowchart TD
    GraphRAG["GraphRAG Features"] --> MSGraphRAG["MS GraphRAG"]
    GraphRAG --> LightRAG["LightRAG"]
    GraphRAG --> NanoGraphRAG["NanoGraphRAG"]
    
    MSGraphRAG --> OpenAIReq["Requires OpenAI/Ollama"]
    MSGraphRAG --> CustomSettings["settings.yaml.example"]
    
    LightRAG --> AutoLLM["Auto LLM Detection"]
    LightRAG --> LightSetup["Simple Setup"]
    
    NanoGraphRAG --> Recommended["Recommended"]
    NanoGraphRAG --> Integration["Seamless Integration"]
    
    Setup["Setup Process"] --> EnvVar["Environment Variables"]
    Setup --> PipInstall["pip install"]
    Setup --> Launch["Launch kotaemon"]
```

**Setup Instructions:**

For NanoGraphRAG (recommended):
```bash
pip install nano-graphrag
USE_NANO_GRAPHRAG=true python app.py
```

For LightRAG:
```bash
pip install git+https://github.com/HKUDS/LightRAG.git
USE_LIGHTRAG=true python app.py
```

The system automatically detects default LLM and embedding models from Resources settings.

Sources: [README.md:181-225]()

### Storage Backend Configuration

Configure storage backends in [flowsettings.py]():

```python
# Document store (full-text search)
KH_DOCSTORE = (Elasticsearch | LanceDB | SimpleFileDocumentStore)

# Vector store (embeddings)  
KH_VECTORSTORE = (ChromaDB | LanceDB | InMemory | Milvus | Qdrant)
```

**Hybrid Retrieval:**
The default pipeline combines:
- Vector similarity search (embeddings)
- Full-text search (keywords)
- Reranking for optimal relevance

Sources: [flowsettings.py:260-264]()

## Troubleshooting

### Common Issues and Solutions

**Model Connection Issues:**
- Verify API keys in Resources tab
- Check base URLs for local models
- Ensure local model servers are running
- For Docker: use `host.docker.internal` instead of `localhost`

**Document Processing Failures:**
- Check file format support
- Verify sufficient disk space in `./ktem_app_data`
- For large files, increase processing timeout
- Enable verbose logging for detailed errors

**Performance Issues:**
- Use appropriate model sizes for available memory
- Configure chunk sizes in retrieval settings
- Consider using reranking for better quality vs speed tradeoffs
- Monitor vector store performance metrics

**GraphRAG Setup Issues:**
- Install correct dependencies: `pip uninstall hnswlib chroma-hnswlib && pip install chroma-hnswlib`
- Verify environment variables are set
- Check LLM and embedding model availability
- Review logs for initialization errors

Sources: [README.md:192-194](), [docs/local_model.md:6-8]()

### Configuration Backup and Migration

**Backup Application Data:**
The `./ktem_app_data` folder contains all application state:
- User configurations
- Indexed documents
- Conversation history
- Model settings

Copy this folder to transfer installations between machines.

**Configuration Files:**
- [flowsettings.py](): Core application configuration
- [.env](): Environment variables and API keys
- Database files in `ktem_app_data/`

Sources: [README.md:243-249]()

### Getting Help

For additional support:
- Check the in-app Help page via [HelpPage]() class
- Review GitHub issues and documentation
- Access live demos for feature comparison
- Submit bug reports with detailed logs

The [HelpPage]() component automatically fetches the latest documentation and changelogs from the repository.

Sources: [libs/ktem/ktem/pages/help.py:34-120](), [README.md:17-20]()