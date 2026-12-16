<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/2-CORE-CONCEPTS/ai-context-rag.md](docs/2-CORE-CONCEPTS/ai-context-rag.md)
- [docs/2-CORE-CONCEPTS/chat-vs-transformations.md](docs/2-CORE-CONCEPTS/chat-vs-transformations.md)
- [docs/2-CORE-CONCEPTS/index.md](docs/2-CORE-CONCEPTS/index.md)
- [docs/2-CORE-CONCEPTS/notebooks-sources-notes.md](docs/2-CORE-CONCEPTS/notebooks-sources-notes.md)
- [docs/3-USER-GUIDE/chat-effectively.md](docs/3-USER-GUIDE/chat-effectively.md)
- [docs/3-USER-GUIDE/citations.md](docs/3-USER-GUIDE/citations.md)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [uv.lock](uv.lock)

</details>



Open Notebook is an open-source, privacy-focused AI research assistant designed as a self-hosted alternative to Google's Notebook LM. It allows users to ingest multi-modal research materials (PDFs, videos, audio, web pages), converse via context-aware AI chats, and generate professional multi-speaker podcasts, while retaining complete sovereignty over data and model providers [README.md:21](), [README.md:61-66]().

**Version**: 1.15.0 (as specified in [pyproject.toml:3]())

**Key Differentiators:**
- **Privacy First**: Complete self-hosted deployment ensures research data remains within local infrastructure [README.md:78]().
- **Multi-Provider AI**: Unified integration with 20+ cloud and local AI providers via the `esperanto` abstraction library [pyproject.toml:42](), [README.md:63]().
- **Advanced Podcasts**: Flexible multi-speaker podcast generation (1–4 speakers) with customizable voice profiles and templates [README.md:80]().
- **Robust Extensibility**: Fully documented REST API via FastAPI and modular backend architecture [README.md:82]().

**This Page**: Provides a high-level architectural overview and maps natural language concepts to concrete code entities. For deeper subsystem documentation, see the child pages:
- [What is Open Notebook](#1.1)
- [Key Features & Capabilities](#1.2)
- [Technology Stack](#1.3)

**Sources**: [pyproject.toml:1-49](), [README.md:21-94]()

---

## Architecture at a Glance

Open Notebook implements a multi-tier client-server architecture with asynchronous background execution, bridging the Next.js frontend, FastAPI backend, SurrealDB storage, and LangGraph workflow orchestration.

### System Layers Diagram

```mermaid
graph TB
    subgraph Browser ["Browser Client"]
        Client["Next.js 16 UI<br/>frontend/app/"]
    end

    subgraph BackendLayer ["Backend Layer (Port 5055)"]
        FastAPI["FastAPI Application<br/>api/main.py"]
        Routers["API Routers<br/>api/routers/"]
        DomainModels["Domain Models<br/>open_notebook/domain/"]
    end

    subgraph WorkerLayer ["Background Processing"]
        Worker["surreal-commands-worker<br/>Background Jobs"]
        Commands["Commands Engine<br/>open_notebook/commands/"]
    end

    subgraph DataLayer ["Data Layer (Port 8000)"]
        SurrealDB["SurrealDB v2<br/>Tables: notebook, source, note, credential"]
        Encryption["PBKDF2 Encryption<br/>OPEN_NOTEBOOK_ENCRYPTION_KEY"]
    end

    subgraph AILayer ["AI Integration Layer"]
        ModelManager["Model Provisioning<br/>open_notebook/ai/models.py"]
        Esperanto["Esperanto Library<br/>Abstraction Layer"]
        LangGraph["LangGraph Workflows<br/>open_notebook/graphs/"]
    end

    Client -->|"HTTP /api/*"| FastAPI
    FastAPI --- Routers
    Routers --- DomainModels
    FastAPI -->|"Dispatch"| Worker
    Worker --- Commands
    Commands --- DomainModels
    DomainModels --- SurrealDB
    DomainModels --- ModelManager
    ModelManager --> Esperanto
    Esperanto --> LangGraph
```

**Sources**: [README.md:113-142](), [api/credentials_service.py:1-40](), [open_notebook/ai/provider_registry.py:1-30]()

---

## Component Mapping: Natural Language to Code Entity Space

To connect user-facing research concepts directly to the codebase implementation, the system maps high-level entities to underlying domain classes, database tables, and workflow modules.

### Component Mapping Diagram

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        C_Notebook["Research Notebook"]
        C_Source["Uploaded Source<br/>(PDF, URL, Audio)"]
        C_Note["User / AI Note"]
        C_Podcast["Generated Podcast"]
    end

    subgraph DomainSpace ["Domain Entity Space (open_notebook/domain/)"]
        M_Notebook["Notebook<br/>open_notebook/domain/notebook.py"]
        M_Source["Source<br/>open_notebook/domain/notebook.py"]
        M_Note["Note<br/>open_notebook/domain/notebook.py"]
        M_Podcast["PodcastEpisode<br/>open_notebook/domain/podcast.py"]
    end

    subgraph DatabaseSpace ["SurrealDB Entity Space"]
        T_Notebook["table: notebook"]
        T_Source["table: source"]
        T_Note["table: note"]
        T_Podcast["table: podcast_episode"]
        T_Embedding["table: source_embedding"]
    end

    subgraph WorkflowSpace ["Execution Workflow Space (open_notebook/graphs/)"]
        W_Source["source.py<br/>(Processing & Chunking)"]
        W_Chat["chat.py<br/>(Conversational RAG)"]
        W_Ask["ask.py<br/>(Multi-step Q&A)"]
    end

    C_Notebook --> M_Notebook
    C_Source --> M_Source
    C_Note --> M_Note
    C_Podcast --> M_Podcast

    M_Notebook --> T_Notebook
    M_Source --> T_Source
    M_Note --> T_Note
    M_Podcast --> T_Podcast

    M_Source -.->|"Vectorize"| T_Embedding
    M_Source --> W_Source
    M_Notebook --> W_Ask
    M_Notebook --> W_Chat
```

**Sources**: [open_notebook/domain/notebook.py:1-50](), [open_notebook/domain/podcast.py:1-30](), [open_notebook/graphs/]()

---

## Summary of Child Pages

For detailed architectural specifications and subsystem guides, refer to the following child pages:

- **[What is Open Notebook](#1.1)**: Detailed exploration of core purpose, design philosophy, and comparisons with alternative systems [README.md:74-87]().
- **[Key Features & Capabilities](#1.2)**: Comprehensive breakdown of multi-modal ingestion, RAG chat, vector retrieval, and podcast pipelines [README.md:61-68]().
- **[Technology Stack](#1.3)**: Technical reference covering FastAPI, Next.js 16, SurrealDB, LangGraph, and supporting libraries [pyproject.toml:15-49]().

**Sources**: [README.md:61-94](), [pyproject.toml:15-49]()

---

