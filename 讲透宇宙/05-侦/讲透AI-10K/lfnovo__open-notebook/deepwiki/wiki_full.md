# Page: Overview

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

# Page: What is Open Notebook

# What is Open Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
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
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)

</details>



Open Notebook is a self-hosted, privacy-first AI research assistant designed as an open-source alternative to Google Notebook LM, prioritizing complete data sovereignty, multi-provider AI support, and extensible workflows [README.md:21-21](), [README.md:62-63](). 

The system allows users to ingest diverse content types (PDFs, videos, audio, web pages), organize them into domain entities (`Notebook`, `Source`, `Note`), generate AI-powered insights, search semantically using native vector storage, chat with research materials, and construct multi-speaker podcasts [README.md:64-67](), [open_notebook/ai/provider_registry.py:32-35]().

Sources:
- [README.md:21-21]()
- [README.md:62-67]()
- [open_notebook/ai/provider_registry.py:32-35]()

---

## Privacy-First Philosophy & Data Sovereignty

Open Notebook addresses cloud-bound vendor lock-in and privacy risks through three core design tenets:

1. **Data Sovereignty**: Research materials reside exclusively within user-managed infrastructure via SurrealDB [README.md:78-78](). Raw documents and database volumes remain under local control, while queries are dispatched only to user-configured AI endpoints [README.md:62-62]().
2. **AI Provider Freedom**: The system abstracts AI backends using the `PROVIDERS` registry [open_notebook/ai/provider_registry.py:2-7]() and the `Credential` domain model [api/credentials_service.py:26-26](), supporting over 20 distinct providers (OpenAI, Anthropic, Google, Ollama, and OpenAI-compatible gateways) [README.md:63-63](), [docs/4-AI-PROVIDERS/index.md:85-107]().
3. **Open Source Transparency**: Licensed under the MIT license [README.md:7-7](), the entire codebase—from FastAPI routers [api/routers/models.py:32-32]() to background workers—is auditable and extensible [README.md:85-85]().

Sources:
- [README.md:7-7]()
- [README.md:62-63]()
- [README.md:78-78]()
- [api/credentials_service.py:26-26]()
- [open_notebook/ai/provider_registry.py:2-7]()
- [docs/4-AI-PROVIDERS/index.md:85-107]()

---

## Comparison to Google Notebook LM

| Feature | Open Notebook | Google Notebook LM | Advantage |
|---------|---------------|--------------------|-----------|
| **Privacy & Control** | Self-hosted, local/private infrastructure | Google cloud infrastructure only | Complete data sovereignty [README.md:78-78]() |
| **AI Provider Choice** | 20+ providers (OpenAI, Anthropic, Ollama, LM Studio, etc.) [README.md:79-79]() | Google models only [README.md:79-79]() | Cost optimization & model flexibility [README.md:79-79]() |
| **Podcast Speakers** | 1-4 speakers with custom profiles [README.md:80-80]() | 2 speakers only [README.md:80-80]() | Granular voice and script control [README.md:91-91]() |
| **Content Transformations** | Custom and built-in templates [README.md:81-81]() | Limited built-in options [README.md:81-81]() | Unlimited programmatic processing [README.md:81-81]() |
| **API Access** | Full REST FastAPI backend [README.md:82-82]() | No direct API access [README.md:82-82]() | Full automation capability [README.md:82-82]() |
| **Deployment** | Docker, bare-metal, cloud [README.md:83-83]() | Google hosted service only [README.md:83-83]() | Universal deployment flexibility [README.md:83-83]() |
| **Cost Control** | Pay-per-use API keys or 100% free local models [README.md:86-86]() | Free tier + monthly subscription [README.md:86-86]() | Transparent operational expenses [README.md:86-86]() |

Sources:
- [README.md:78-86]()
- [README.md:91-91]()

---

## Core Interaction Models

Open Notebook bridges raw research data and model inference through specialized execution pathways:

- **Chat**: Conversational interface mapping explicitly selected sources and notes into the active context window [docs/2-CORE-CONCEPTS/index.md:14-17]() without running vector searches.
- **Ask**: One-shot Question & Answering workflow performing semantic vector retrieval across notebooks, synthesizing context-grounded responses [docs/2-CORE-CONCEPTS/index.md:14-17]().
- **Transformations**: Automated execution pipelines applying prompt templates to source content to extract structured insights and metadata [docs/2-CORE-CONCEPTS/index.md:21-24]().

Sources:
- [docs/2-CORE-CONCEPTS/index.md:14-24]()

---

## System Architecture & Data Flow

The architecture decouples the frontend presentation tier from the backend API services and SurrealDB data layer. Credentials are encrypted via PBKDF2 (`OPEN_NOTEBOOK_ENCRYPTION_KEY`) before persistence [api/credentials_service.py:27-32](), [docs/5-CONFIGURATION/ai-providers.md:3-5]().

### Diagram: Component Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI["WebUIClient"]
    end
    
    subgraph "Code Entity Space"
        FastAPIApp["api/main.py"]
        ModelRouter["api/routers/models.py"]
        CredService["api/credentials_service.py"]
        Registry["open_notebook/ai/provider_registry.py"]
        Tester["open_notebook/ai/connection_tester.py"]
        Disc["open_notebook/ai/model_discovery.py"]
    end

    UI --> FastAPIApp
    FastAPIApp --> ModelRouter
    ModelRouter --> CredService
    CredService --> Registry
    CredService --> Tester
    ModelRouter --> Disc
```

Sources:
- [api/credentials_service.py:10-39]()
- [api/routers/models.py:1-32]()
- [open_notebook/ai/connection_tester.py:1-29]()
- [open_notebook/ai/model_discovery.py:1-23]()
- [open_notebook/ai/provider_registry.py:1-25]()

### Diagram: Content Processing & Credential Workflow

```mermaid
graph LR
    subgraph "Input Layer"
        UserReq["API Request / UI Form"]
    end

    subgraph "Code Entity Space"
        Enc["open_notebook/utils/encryption.py"]
        DBModel["open_notebook/domain/credential.py"]
        Discover["open_notebook/ai/model_discovery.py"]
        Repo["open_notebook/database/repository.py"]
    end

    subgraph "Persistence Layer"
        DB["SurrealDB Instance"]
    end

    UserReq --> Enc
    Enc --> DBModel
    DBModel --> Repo
    Repo --> DB
    UserReq --> Discover
    Discover --> Repo
```

Sources:
- [api/credentials_service.py:26-32]()
- [open_notebook/ai/model_discovery.py:17-22]()
- [open_notebook/domain/credential.py:1-20]()

---

## Key Technology Stack

| Component | Technology | Role |
|-----------|-----------|------|
| **Frontend** | Next.js 16 / React 19 | Client application utilizing App Router and Radix UI components [README.md:97-97]() |
| **Backend** | FastAPI | High-performance asynchronous API framework managing routes and services [api/routers/models.py:6-32]() |
| **Database** | SurrealDB | Multi-model database storing domain entities and native vector embeddings [README.md:97-97]() |
| **AI Abstraction** | Esperanto | Unified integration layer for language, embedding, STT, and TTS models [open_notebook/ai/connection_tester.py:17-23]() |
| **Job Queue** | surreal-commands | Asynchronous background command processing system for long-running ingestion and tasks |

Sources:
- [README.md:97-97]()
- [api/routers/models.py:6-32]()
- [open_notebook/ai/connection_tester.py:17-23]()

---

# Page: Key Features & Capabilities

# Key Features & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/2-CORE-CONCEPTS/podcasts-explained.md](docs/2-CORE-CONCEPTS/podcasts-explained.md)
- [docs/3-USER-GUIDE/adding-sources.md](docs/3-USER-GUIDE/adding-sources.md)
- [docs/3-USER-GUIDE/api-configuration.md](docs/3-USER-GUIDE/api-configuration.md)
- [docs/3-USER-GUIDE/content-processing-engines.md](docs/3-USER-GUIDE/content-processing-engines.md)
- [docs/3-USER-GUIDE/creating-podcasts.md](docs/3-USER-GUIDE/creating-podcasts.md)
- [docs/3-USER-GUIDE/index.md](docs/3-USER-GUIDE/index.md)
- [docs/3-USER-GUIDE/interface-overview.md](docs/3-USER-GUIDE/interface-overview.md)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of Open Notebook's core features and capabilities, detailing their implementation, data flows, and key classes. It covers multi-modal content ingestion, AI interaction patterns, vector/text retrieval, podcast creation, and the multi-provider abstraction layer. For broader architectural context, see [System Architecture](3.1).

Sources: [README.md:55-87](), [docs/4-AI-PROVIDERS/index.md:81-107]()

---

## Research Organization & Multi-Modal Content

Open Notebook organizes research via a container hierarchy. Raw inputs are processed into vector embeddings, structured insights, and notes within scoped notebooks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery[""User Input & Documents""]
    end
    
    subgraph "Code Entity Space"
        Source[""Source (docs/3-USER-GUIDE/adding-sources.md)""]
        RepoQuery[""repo_query (open_notebook/database/repository.py)""]
        SurrealDB[""SurrealDB Storage Layer""]
    end

    UserQuery --> Source
    Source --> RepoQuery
    RepoQuery --> SurrealDB
```
**Diagram: Ingestion Flow - From User Input to SurrealDB Persistence**

Sources: [docs/3-USER-GUIDE/adding-sources.md:34-75](), [open_notebook/database/repository.py:1-50]()

### Multi-Modal Source Ingestion
*   **Documents & Web**: Parsed using `content-core` [pyproject.toml:35-40](), supporting PDFs, office documents, Markdown, and scraped URLs [docs/3-USER-GUIDE/adding-sources.md:38-44]().
*   **Multimedia**: Audio and video files are transcribed using configured Speech-to-Text models via `connection_tester.py` and `model_discovery.py` [open_notebook/ai/connection_tester.py:17-22]().

Sources: [docs/3-USER-GUIDE/adding-sources.md:34-48](), [open_notebook/ai/connection_tester.py:17-22]()

---

## AI Interaction Modes

Open Notebook implements distinct execution patterns for chat, automated RAG question-answering (`Ask`), and document transformations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatPrompt[""Conversational Chat Prompt""]
    end
    
    subgraph "Code Entity Space"
        ChatRouter[""api/routers/models.py""]
        ChatSession[""ChatSession Domain Entity""]
        ModelManager[""ModelManager (esperanto)""]
    end

    ChatPrompt --> ChatRouter
    ChatRouter --> ChatSession
    ChatSession --> ModelManager
```
**Diagram: Chat Request Routing to Model Manager**

Sources: [api/routers/models.py:173-195](), [open_notebook/ai/model_discovery.py:1-23]()

### Context Management & Privacy
Users select context specificity per chat session:
*   **Full Content**: Sends complete document payloads.
*   **Insights Only**: Sends derived `SourceInsight` items to save tokens.
*   **Off**: Excludes content entirely.

Sources: [frontend/src/lib/locales/en-US/index.ts:131-136]()

---

## Search & Retrieval (RAG)

The system utilizes a dual-strategy retrieval architecture combining semantic vector search with keyword-based text search.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SearchQuery[""Semantic Vector Query""]
    end

    subgraph "Code Entity Space"
        ModelDiscovery[""model_discovery.py""]
        ConnTester[""connection_tester.py""]
        SurrealRepo[""repo_query (database/repository.py)""]
    end

    SearchQuery --> ModelDiscovery
    ModelDiscovery --> ConnTester
    ConnTester --> SurrealRepo
```
**Diagram: Query Mapping to Database Retrieval Layers**

Sources: [open_notebook/ai/model_discovery.py:1-25](), [open_notebook/ai/connection_tester.py:1-30]()

### Retrieval Implementation
*   **Vector Search**: Embeddings generated via active embedding models are queried in SurrealDB using cosine similarity [open_notebook/ai/model_discovery.py:17-22]().
*   **Text Search**: Traditional full-text indexing indexes document chunks for exact matching [README.md:66]().

Sources: [README.md:66](), [open_notebook/ai/model_discovery.py:17-22]()

---

## Podcast Generation System

The podcast subsystem leverages external audio creation pipelines (`podcast-creator`) to transform text summaries and source notes into multi-speaker dialogue.

*   **Profiles**: Configured via `EpisodeProfile` and `SpeakerProfile` domain objects.
*   **Synthesis**: Uses Text-to-Speech models configured in `provider_registry.py` with timeouts controlled via `ESPERANTO_TTS_TIMEOUT` [open_notebook/ai/provider_registry.py:31-75]().

Sources: [open_notebook/ai/provider_registry.py:31-75](), [pyproject.toml:35-42]()

---

## Multi-Provider AI & Credential Management

Open Notebook supports 24+ AI providers via the `esperanto` library abstraction layer, managing authentication, key encryption, and automatic model discovery [open_notebook/ai/provider_registry.py:1-25]().

### Provider Registry & Specifications
The single source of truth for provider metadata is `PROVIDERS`, defined in `open_notebook/ai/provider_registry.py` using `ProviderSpec` dataclasses [open_notebook/ai/provider_registry.py:31-75]().

```python
@dataclass(frozen=True)
class ProviderSpec:
    name: str
    display_name: str
    modalities: Tuple[str, ...]
    required_env: Tuple[str, ...] = ()
    test_model: Optional[str] = None
    test_model_type: str = "language"
    docs_url: Optional[str] = None
    openai_compat_discovery_url: Optional[str] = None
```
*Source: `open_notebook/ai/provider_registry.py`* [open_notebook/ai/provider_registry.py:31-55]()

### Credential Encryption & Services
API keys are encrypted in SurrealDB using PBKDF2 hashing managed in `api/credentials_service.py` [api/credentials_service.py:27-32](). 

*   `require_encryption_key()`: Validates `OPEN_NOTEBOOK_ENCRYPTION_KEY` presence [api/credentials_service.py:64-70]().
*   `credential_to_response()`: Serializes database records to client-safe DTOs [api/credentials_service.py:73-98]().
*   `discover_with_config()`: Performs dynamic model discovery via `open_notebook/ai/model_discovery.py` [tests/test_credentials_api.py:143-164]().

Sources: [api/credentials_service.py:1-180](), [open_notebook/ai/provider_registry.py:31-170](), [tests/test_credentials_api.py:100-192]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docker-compose.yml](docker-compose.yml)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/vitest.config.ts](frontend/vitest.config.ts)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the underlying technology stack powering Open Notebook, detailing the core frameworks, libraries, database systems, and tooling across the frontend, backend, AI orchestration, and data layers. It serves as a technical reference for developers understanding the architectural dependencies and runtime components.

## Technology Stack Overview

The following diagram illustrates the major technology layers and their primary runtime components within Open Notebook:

```mermaid
graph TB
    subgraph "FrontendLayer"
        NextJS["Next.js 16.3.8<br/>frontend/package.json"]
        React["React 19.3.0<br/>frontend/package.json"]
        TanStack["TanStack Query 5.103.3<br/>frontend/package.json"]
        Zustand["Zustand 5.0.15<br/>frontend/package.json"]
    end
    
    subgraph "BackendLayer"
        FastAPI["FastAPI 0.104+<br/>pyproject.toml"]
        Uvicorn["Uvicorn ASGI<br/>pyproject.toml"]
        Pydantic["Pydantic 2.9.2<br/>pyproject.toml"]
    end
    
    subgraph "AIOrchestrationLayer"
        LangGraph["LangGraph 1.0.5+<br/>pyproject.toml"]
        Esperanto["Esperanto 2.28.0+<br/>pyproject.toml"]
    end
    
    subgraph "DataStorageLayer"
        SurrealDB["SurrealDB 1.0.4+<br/>docker-compose.yml"]
    end
    
    NextJS --> React
    React --> TanStack
    React --> Zustand
    FastAPI --> Uvicorn
    FastAPI --> Pydantic
    FastAPI --> LangGraph
    FastAPI --> Esperanto
    FastAPI --> SurrealDB
    NextJS -.->|HTTP/REST| FastAPI
```

**Sources:** [pyproject.toml:15-44](), [frontend/package.json:15-62](), [docker-compose.yml:1-62]()

## Frontend Stack

### Core Framework

Open Notebook's frontend is built on Next.js App Router and React 19, providing server-side rendering and client-side hydration for the research workspace:

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | ^16.3.8 | App-router framework and build system |
| React | ^19.3.0 | UI component rendering engine |
| React DOM | ^19.3.0 | DOM-specific React renderer |
| TypeScript | ^5.x | Static typing and interface checking |

**Sources:** [frontend/package.json:41](), [frontend/package.json:42](), [frontend/package.json:43](), [frontend/package.json:74]()

### UI Components & Styling

The frontend incorporates Radix UI primitives styled with Tailwind CSS, along with specialized markdown rendering and math support:

| Package | Version | Purpose |
|---------|---------|---------|
| @radix-ui/react-* | Various | Accessible unstyled UI primitives |
| tailwindcss | ^4 | Utility-first CSS framework |
| @tailwindcss/typography | ^0.5.20 | Prose and text formatting |
| react-markdown | ^10.1.0 | Markdown parsing and rendering |
| katex | ^0.16.47 | Math expression layout engine |
| @uiw/react-md-editor | ^4.1.2 | Rich markdown editing component |

**Sources:** [frontend/package.json:11-36](), [frontend/package.json:46-56]()

### State Management & Data Fetching

| Package | Version | Purpose |
|---------|---------|---------|
| @tanstack/react-query | ^5.103.3 | Server state caching and synchronization |
| zustand | ^5.0.15 | Client-side reactive store |
| axios | ^1.20.0 | HTTP client communication layer |
| react-hook-form | ^7.89.0 | Form state and submission handling |
| zod | ^4.6.5 | Runtime schema validation |

**Sources:** [frontend/package.json:29](), [frontend/package.json:32](), [frontend/package.json:44](), [frontend/package.json:55](), [frontend/package.json:56]()

## Backend Stack

### Core Framework & Server

The backend application is driven by FastAPI running on Uvicorn, leveraging asynchronous request processing for high-throughput AI streams:

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | >=0.104.0 | REST API route routing and dependency injection |
| uvicorn | >=0.24.0 | High-performance ASGI web server |
| pydantic | >=2.9.2 | Schema validation and settings management |
| httpx | >=0.27.0 | Asynchronous HTTP client with SOCKS support |

**Sources:** [pyproject.toml:16-19](), [pyproject.toml:39]()

### Python Version Constraints

```toml
requires-python = ">=3.11,<3.13"
```

The codebase requires Python 3.11 or 3.12, ensuring compatibility with async features and library bindings.

**Sources:** [pyproject.toml:14]()

## Database Layer

### SurrealDB Multi-Model Database

Open Notebook interacts with SurrealDB through its Python client library, leveraging document and vector capabilities.

| Package | Version | Purpose |
|---------|---------|---------|
| surrealdb | >=1.0.4 | Asynchronous SurrealDB driver client |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Domain["Domain Entity Layer"]
        NS_Repo["Repository Abstraction"]
        NS_DB["SurrealDB Instance"]
    end

    subgraph "CodeEntitySpace"
        CE_Model["ObjectModel<br/>open_notebook/domain/base.py"]
        CE_Repo["Repository Functions<br/>open_notebook/database/repository.py"]
        CE_Conn["Database Connection<br/>open_notebook/database/connection.py"]
    end

    NS_Domain -->|inherits| CE_Model
    NS_Repo -->|invokes| CE_Repo
    NS_DB -->|connects via ws://| CE_Conn
    CE_Model --> CE_Repo
    CE_Repo --> CE_Conn
```

**Sources:** [pyproject.toml:43](), [docker-compose.yml:16-43]()

## AI Orchestration Layer

### LangChain & LangGraph

Complex multi-step workflows are governed by LangChain components and LangGraph state machines:

| Package | Version | Purpose |
|---------|---------|---------|
| langchain | >=1.3.9,<2 | LLM interaction primitives |
| langchain-core | >=1.4.6,<2 | Core types and prompt structures |
| langgraph | >=1.0.5,<2 | StateGraph execution framework |
| langgraph-checkpoint-sqlite | >=3.1.1,<4 | SQLite checkpoint persistence |
| tiktoken | >=0.12.0 | Token counting utilities |

**Sources:** [pyproject.toml:20-25]()

### Multi-Provider Abstraction (Esperanto)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Manager["Model Manager Factory"]
        NL_Abstract["Provider Abstraction"]
    end

    subgraph "CodeEntitySpace"
        CE_Esperanto["esperanto<br/>pyproject.toml"]
        CE_LangChainOpenAI["langchain-openai<br/>pyproject.toml"]
        CE_LangChainAnthropic["langchain-anthropic<br/>pyproject.toml"]
    end

    NL_Manager --> CE_Esperanto
    NL_Abstract --> CE_Esperanto
    CE_Esperanto --> CE_LangChainOpenAI
    CE_Esperanto --> CE_LangChainAnthropic
```

**Sources:** [pyproject.toml:31-32](), [pyproject.toml:42]()

## Content Processing & Background Workers

### Ingestion and Template Processing

| Package | Version | Purpose |
|---------|---------|---------|
| content-core | >=2.2.0,<3 | Document ingestion (PDF, DOCX, ODT, HTML) |
| ai-prompter | >=0.4,<1 | Jinja2-based sandboxed template generation |
| podcast-creator | >=0.13.1,<1 | Multi-speaker TTS generation pipeline |
| surreal-commands | >=1.3.1,<2 | Async command processing and worker pool queue |

**Sources:** [pyproject.toml:40-45]()

## Code Quality & Development Tooling

### Python & Frontend Testing Tools

| Package | Version | Purpose |
|---------|---------|---------|
| ruff | >=0.14.13 | Fast linter and code formatter |
| mypy | >=1.11.1 | Static type checking |
| pytest | >=9.0.3 | Backend unit and integration test runner |
| vitest | ^4.1.8 | Frontend test framework using jsdom | [frontend/vitest.config.ts:14-18]()

**Sources:** [pyproject.toml:64-69](), [frontend/package.json:75-80](), [frontend/vitest.config.ts:14-18]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)

</details>



This page provides an overview of the initial setup, configuration, and troubleshooting process for Open Notebook. It covers deployment options, core configuration requirements, and the high-level workflow for getting your first instance running. For step-by-step installation instructions, environment details, and AI provider configuration, see the child pages.

**Related child pages:**
- For step-by-step Docker Compose installation, see [Quick Start Guide](#2.1)
- For comprehensive environment variables, see [Environment Configuration](#2.2)
- For AI provider UI configuration and credential management, see [AI Provider Setup](#2.3)
- For troubleshooting common issues and error resolution, see [Troubleshooting Common Issues](#2.4)

Sources: [docs/1-INSTALLATION/docker-compose.md:1-20](), [docs/0-START-HERE/index.md:1-23]()

---

## Prerequisites & Architecture Overview

Before deploying Open Notebook, ensure you meet the system requirements and understand how the container architecture interacts with database storage and background job execution.

### System Requirements

| Requirement | Purpose | Minimum Version / Spec |
|-------------|---------|------------------------|
| **Docker with Compose v2** | Container orchestration for multi-service setup | Docker Desktop 20.10+ / Compose v2 [docs/1-INSTALLATION/docker-compose.md:16-16]() |
| **RAM** | Application memory and local model caching | 4 GB free (8+ GB recommended for local models) [docs/1-INSTALLATION/docker-compose.md:17-17](), [docs/0-START-HERE/quick-start-local.md:10-10]() |
| **Disk Space** | Storage for SurrealDB, uploads, and caches | 5–10 GB free [docs/1-INSTALLATION/docker-compose.md:7-10]() |
| **AI Provider Access** | Cloud API key or local model server (Ollama) | API credentials or local instance [docs/1-INSTALLATION/docker-compose.md:18-18]() |

Sources: [docs/1-INSTALLATION/docker-compose.md:14-19](), [docs/0-START-HERE/quick-start-local.md:7-12]()

### Diagram: Deployment Architecture to Code Entities

This diagram bridges natural language deployment components to their underlying configuration files, runtime binaries, and entrypoints.

```mermaid
graph TB
    subgraph "Deployment Configuration"
        DC["docker-compose.yml"]
    end

    subgraph "Container Space"
        subgraph "open_notebook Service"
            API["FastAPI App<br/>run_api.py"]
            Worker["Background Worker<br/>surreal_commands.cli.worker"]
            UI["Next.js Frontend<br/>frontend/"]
        end

        subgraph "surrealdb Service"
            DB["SurrealDB Instance<br/>surreal start"]
        end
    end

    DC -->|"builds/starts"| API
    DC -->|"builds/starts"| DB
    API -->|"ws://surrealdb:8000/rpc"| DB
    Worker -->|"async jobs"| DB
    UI -->|"proxy API requests"| API
```
Sources: [docs/1-INSTALLATION/docker-compose.md:3-10](), [docs/1-INSTALLATION/windows-native.md:54-65]()

---

## Quick Start Guide

The standard installation method uses Docker Compose to provision SurrealDB and the Open Notebook application container (which runs the FastAPI backend, Next.js frontend, and background worker concurrently). 

For detailed single-container, multi-container, and native installation pathways, see [Quick Start Guide](#2.1).

Sources: [docs/1-INSTALLATION/docker-compose.md:3-11](), [docs/1-INSTALLATION/index.md:5-11]()

---

## Environment Configuration

Open Notebook relies on environment variables for security encryption, database connectivity, and optional runtime parameters. The most critical setting is `OPEN_NOTEBOOK_ENCRYPTION_KEY`, which secures stored AI provider credentials in the database.

For a comprehensive reference of all environment variables, including `CORS_ORIGINS`, embedding batch sizes, and worker thread limits, see [Environment Configuration](#2.2).

Sources: [docs/1-INSTALLATION/docker-compose.md:34-54](), [docs/1-INSTALLATION/docker-compose.md:111-118]()

---

## AI Provider Setup

Once the application is running, AI capabilities must be configured via the web UI. This includes storing credentials securely, discovering available models, setting default models for chat and embeddings, and testing provider connectivity.

For step-by-step instructions on credential management and model provisioning, see [AI Provider Setup](#2.3).

Sources: [docs/1-INSTALLATION/docker-compose.md:84-88](), [docs/0-START-HERE/quick-start-cloud.md:42-55]()

---

## Troubleshooting Common Issues

If you encounter connection drops, database timeout errors, or failing background worker tasks, common fixes include verifying the `SURREAL_URL` endpoint, checking container health endpoints, and inspecting logs.

For detailed solutions to connection errors and deployment problems, see [Troubleshooting Common Issues](#2.4).

Sources: [docs/1-INSTALLATION/docker-compose.md:77-82](), [docs/1-INSTALLATION/windows-native.md:148-186]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)

</details>



This page provides step-by-step instructions for installing and running Open Notebook using Docker Compose, covering single-container and multi-container deployment options, initial configuration, and underlying service architectures.

## Deployment Modes Overview

Open Notebook supports multiple deployment strategies depending on the target environment, ranging from production-ready multi-container setups to isolated local development instances.

### System Orchestration Diagram
The following diagram bridges high-level deployment concepts with the specific code entities, containers, and orchestration units (`supervisord` or `docker-compose`) managing them.

```mermaid
graph TB
    User["User"]
    
    subgraph Local["Local Development (Manual)"]
        LocalDB["surrealdb:v2<br/>Port 8000"]
        LocalAPI["api.main:app<br/>uvicorn<br/>Port 5055"]
        LocalWorker["surreal_commands.cli.worker<br/>--import-modules commands"]
        LocalFrontend["Next.js App Router<br/>Port 3000"]
    end
    
    subgraph Compose["Docker Compose (Recommended)"]
        ComposeDB["surrealdb service<br/>surrealdb:v2<br/>Port 8000"]
        ComposeApp["open_notebook service<br/>lfnovo/open_notebook:v1-latest<br/>Ports 8502, 5055"]
        ComposeOllama["ollama service<br/>ollama:latest<br/>Port 11434"]
    end
    
    subgraph Single["Single Container (Deprecated)"]
        SingleImage["lfnovo/open_notebook:v1-latest-single<br/>supervisord.single.conf"]
        SingleDB["program:surrealdb<br/>Priority 5"]
        SingleAPI["program:api<br/>Priority 10"]
        SingleWorker["program:worker<br/>Priority 20"]
        SingleFrontend["program:frontend<br/>Priority 30"]
    end
    
    User -->|"Fastest iteration"| Local
    User -->|"Production deployment"| Compose
    User -->|"Hosting platforms"| Single
    
    SingleImage --> SingleDB
    SingleDB -.->|"priority order"| SingleAPI
    SingleAPI -.->|"priority order"| SingleWorker
    SingleWorker -.->|"priority order"| SingleFrontend
```

**Deployment Mode Comparison**

| Mode | Setup Time | Complexity | Use Case | Status |
|------|------------|------------|----------|--------|
| **Docker Compose** | 3 min | Medium | Production, testing, home servers | **Recommended** [docs/1-INSTALLATION/docker-compose.md:1-3]() |
| **Single Container** | 2 min | Low | Cloud platforms (PikaPods, Railway) | **Deprecated** [docs/1-INSTALLATION/single-container.md:1-3]() |
| **Local Machine** | 10 min | High | Development, code contributors | Active [docs/1-INSTALLATION/from-source.md:1-3]() |

Sources: [docs/1-INSTALLATION/docker-compose.md:1-5](), [docs/1-INSTALLATION/single-container.md:1-8](), [docs/1-INSTALLATION/from-source.md:1-13]()

---

## Recommended Path: Docker Compose Setup

Docker Compose separates the application container from the SurrealDB database container, ensuring that database persistence remains intact across application image updates.

### Prerequisites

- **Docker Compose v2**: [Docker Desktop](https://www.docker.com/products/docker-desktop/) on macOS and Windows; Docker Engine with the Compose plugin on Linux [docs/1-INSTALLATION/docker-compose.md:16-16]().
- **System Memory**: 4 GB of free RAM minimum [docs/1-INSTALLATION/docker-compose.md:17-17]().
- **AI Provider**: An API key from a cloud provider (e.g., OpenAI, Anthropic) or a local model server (e.g., Ollama) [docs/1-INSTALLATION/docker-compose.md:18-18]().

### Configuration File Setup

Create a dedicated directory, download the official compose configuration, and configure the mandatory encryption key [docs/1-INSTALLATION/docker-compose.md:22-30]():

```bash
mkdir open-notebook
cd open-notebook
curl -o docker-compose.yml https://raw.githubusercontent.com/lfnovo/open-notebook/main/docker-compose.yml
```

Open `docker-compose.yml` and locate the environment variables for the `open_notebook` service [docs/1-INSTALLATION/docker-compose.md:36-40]():

```yaml
      - OPEN_NOTEBOOK_ENCRYPTION_KEY=change-me-to-a-secret-string
```

Generate a cryptographically secure random key using OpenSSL or PowerShell, and replace `change-me-to-a-secret-string` with the generated value [docs/1-INSTALLATION/docker-compose.md:42-50]():

```bash
openssl rand -hex 32
```

> **Warning:** Retain this key. If modified later, previously stored API keys cannot be decrypted [docs/1-INSTALLATION/docker-compose.md:54-54]().

Sources: [docs/1-INSTALLATION/docker-compose.md:14-55]()

### Service Startup and Verification

Start the services in detached mode [docs/1-INSTALLATION/docker-compose.md:65-69]():

```bash
docker compose up -d
```

Verify that the containers are running and that the FastAPI backend successfully executes database migrations upon startup [docs/1-INSTALLATION/docker-compose.md:71-82]():

```bash
docker compose ps
curl http://localhost:5055/health
# {"status":"healthy"}
```

Access the Next.js web interface at **http://localhost:8502** [docs/1-INSTALLATION/docker-compose.md:84-86]().

Sources: [docs/1-INSTALLATION/docker-compose.md:65-89]()

---

## Local AI Setup with Ollama

To run Open Notebook entirely offline without sending data to external APIs, you can add an `ollama` service container using a `docker-compose.override.yml` file [docs/1-INSTALLATION/docker-compose.md:124-136]().

### Ollama Override Configuration

Create `docker-compose.override.yml` in the same directory [docs/1-INSTALLATION/docker-compose.md:126-126]():

```yaml
services:
  ollama:
    image: ollama/ollama:latest
    volumes:
      - ./ollama_models:/root/.ollama
    restart: always
```

Start the stack and download a chat model and embedding model [docs/1-INSTALLATION/docker-compose.md:139-143]():

```bash
docker compose up -d
docker compose exec ollama ollama pull qwen3
docker compose exec ollama ollama pull nomic-embed-text
```

When connecting the provider via the UI, select **Ollama**, configure the **Base URL** as `http://ollama:11434`, register models, and auto-assign defaults [docs/0-START-HERE/quick-start-local.md:63-71]().

Sources: [docs/1-INSTALLATION/docker-compose.md:122-146](), [docs/0-START-HERE/quick-start-local.md:31-74]()

---

## System Architecture & Data Flow

The following diagram details the interaction between network entrypoints, the FastAPI backend routes, background workers, and the SurrealDB backend instance.

```mermaid
graph LR
    subgraph Frontend["Frontend Container"]
        Web["Browser UI<br/>Port 8502"]
        Server["Next.js standalone<br/>server.js"]
    end

    subgraph API["FastAPI Application"]
        FastAPIApp["api.main:app<br/>Port 5055"]
        Endpoints["REST & SSE Routers<br/>/api/v1/"]
    end

    subgraph Worker["Background Engine"]
        WorkerCLI["surreal_commands.cli.worker<br/>--import-modules commands"]
        TaskQueue["Async Job Dispatcher"]
    end

    subgraph Database["SurrealDB Container"]
        SurrealInstance["surrealdb:v2<br/>Port 8000"]
        RocksStorage["RocksDB Storage Engine<br/>/mydata/mydatabase.db"]
    end

    Web -->|"HTTP / SSE"| Server
    Server -->|"Proxy / API Calls"| FastAPIApp
    FastAPIApp -->|"Database RPC"| SurrealInstance
    WorkerCLI -->|"Poll Queue"| SurrealInstance
    WorkerCLI -->|"Execute Job"| TaskQueue
    TaskQueue -->|"Persist State"| SurrealInstance
    SurrealInstance --- RocksStorage
```

**Key Code Entities:**
- **Frontend Server**: Built via Next.js standalone output and executed through `node server.js` [Dockerfile:107-110]().
- **API Entrypoint**: Defined in `api.main:app`, served via `uvicorn` [supervisord.conf:8-8]().
- **Background Worker**: Managed via `surreal_commands.cli.worker` to process document ingestion, embedding generation, and podcast creation [supervisord.conf:18-18]().
- **Process Supervisor**: Multi-service containers rely on `supervisord` configuration files for service orchestration [Dockerfile:137-137](), [supervisord.conf:1-41]().

Sources: [Dockerfile:107-137](), [supervisord.conf:1-41](), [docs/1-INSTALLATION/docker-compose.md:1-10]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIGURATION.md](CONFIGURATION.md)
- [docs/5-CONFIGURATION/advanced.md](docs/5-CONFIGURATION/advanced.md)
- [docs/5-CONFIGURATION/environment-reference.md](docs/5-CONFIGURATION/environment-reference.md)
- [docs/5-CONFIGURATION/reverse-proxy.md](docs/5-CONFIGURATION/reverse-proxy.md)
- [docs/6-TROUBLESHOOTING/faq.md](docs/6-TROUBLESHOOTING/faq.md)
- [frontend/src/lib/types/config.ts](frontend/src/lib/types/config.ts)
- [open_notebook/config.py](open_notebook/config.py)

</details>



This page provides a comprehensive technical reference for the environment variables, configuration files, and bootstrapping logic that govern Open Notebook's runtime behavior. This includes credential encryption keys, SurrealDB connection pools, network binding parameters, and worker concurrency tuning.

Sources: [docs/5-CONFIGURATION/environment-reference.md:1-80](), [open_notebook/config.py:1-47]()

---

## Security & Credential Encryption

Open Notebook stores sensitive AI provider credentials (API keys) in SurrealDB. To protect these values at rest, the application utilizes a derived cryptographic key set via environment variables.

| Variable | Default | Read by | Description |
|----------|---------|---------|-------------|
`OPEN_NOTEBOOK_ENCRYPTION_KEY` | None | API + Worker | Secret used to derive encryption parameters for provider credentials. |
| `OPEN_NOTEBOOK_ENCRYPTION_KEY_FILE` | None | API + Worker | Path to a file containing the encryption key (Docker secrets integration). Checked prior to `OPEN_NOTEBOOK_ENCRYPTION_KEY`. |
| `OPEN_NOTEBOOK_PASSWORD` | None | API | Authentication password for UI and REST API. Unset disables authentication. |
| `OPEN_NOTEBOOK_PASSWORD_FILE` | None | API | Path to a file containing the authentication password. |
| `CORS_ORIGINS` | `*` | API | Comma-separated allowlist of origins for Cross-Origin Resource Sharing. |

```mermaid
graph TD
    subgraph "Code Entity Space"
        EnvVar["os.environ['OPEN_NOTEBOOK_ENCRYPTION_KEY']"]
        SecretFile["os.environ['OPEN_NOTEBOOK_ENCRYPTION_KEY_FILE']"]
        ConfigLoader["open_notebook.config"]
        CredentialRepo["SurrealDB Credential Table"]
    end

    subgraph "Natural Language Space"
        UserKey["User Generated Secret"]
        DockerSecret["Docker Container Secret File"]
    end

    UserKey -->|"Supplied via"| EnvVar
    DockerSecret -->|"Mounted at path"| SecretFile
    EnvVar -->|"Read by"| ConfigLoader
    SecretFile -->|"Read by"| ConfigLoader
    ConfigLoader -->|"Encrypts/Decrypts"| CredentialRepo
```
**Diagram: Credential Encryption Configuration Flow**

Sources: [docs/5-CONFIGURATION/environment-reference.md:40-49]()

---

## Database Configuration (SurrealDB)

The system communicates with SurrealDB exclusively over WebSockets. Both the FastAPI backend and the background task queue (`surreal-commands`) rely on `SURREAL_*` variables. If left unconfigured, the API and worker use mismatched defaults (e.g., namespace `open_notebook` vs `test`), which causes task routing failures.

| Variable | Default (API) | Default (Worker Queue) | Description |
|----------|---------------|------------------------|-------------|
| `SURREAL_URL` | Derived from address/port | Derived from address/port | Full WebSocket RPC endpoint (e.g., `ws://surrealdb:8000/rpc`). |
| `SURREAL_USER` | None | `test` | Database authentication username. |
| `SURREAL_PASSWORD` | `root` | `test` | Database authentication password. |
| `SURREAL_NAMESPACE` | `open_notebook` | `test` | Active SurrealDB namespace. |
| `SURREAL_DATABASE` | `open_notebook` | `test` | Active SurrealDB database name. |

```mermaid
graph TD
    subgraph "Code Entity Space"
        ApiProcess["FastAPI Process (api/main.py)"]
        WorkerProcess["Background Worker Process"]
        EnvReader["os.environ['SURREAL_URL']"]
        Database[("SurrealDB WebSocket /rpc")]
    end

    ApiProcess -->|"Connects via"| EnvReader
    WorkerProcess -->|"Connects via"| EnvReader
    EnvReader -->|"WS RPC"| Database
```
**Diagram: Database Connection Resolution**

Sources: [docs/5-CONFIGURATION/environment-reference.md:52-68]()

---

## Network, Ports, and URL Routing

The frontend (Next.js) and backend (FastAPI) coordinate network routes using binding configuration and proxy endpoints.

| Variable | Default | Read by | Description |
|----------|---------|---------|-------------|
| `API_URL` | Auto-detected | Frontend | Public API address reached by the client browser. Required behind a reverse proxy. |
| `INTERNAL_API_URL` | `http://localhost:5055` | Frontend | Internal route where Next.js server forwards `/api/*` proxies. |
| `API_HOST` | `0.0.0.0` (Image) / `127.0.0.1` (Source) | API | Interface network binding for uvicorn. Use `::` for IPv6. |
| `FRONTEND_BIND_HOST` | `0.0.0.0` | Container | Network interface for the Next.js process inside container environments. |

Sources: [docs/5-CONFIGURATION/environment-reference.md:70-80](), [docs/5-CONFIGURATION/reverse-proxy.md:1-25]()

---

## Performance Tuning & LLM Timeouts

Model calls, background tasks, and embedding pipelines are governed by operational constraints defined in `open_notebook/config.py` and environment overrides.

| Variable | Default | Description |
|----------|---------|-------------|
| `OPEN_NOTEBOOK_WORKER_MAX_TASKS` | `5` | Maximum concurrent background jobs handled by the worker queue. Set to `1` for single-GPU local model setups [docs/5-CONFIGURATION/advanced.md:11-24](). |
| `ESPERANTO_LLM_TIMEOUT` | `180` | Enforced timeout in seconds for every LLM provider call [open_notebook/config.py:31-44](). |
| `OPEN_NOTEBOOK_EMBEDDING_BATCH_SIZE` | `50` | Text chunk batch size sent during vector indexing [docs/5-CONFIGURATION/advanced.md:38-41](). |
| `TTS_BATCH_SIZE` | `5` | Concurrent text-to-speech requests generated during podcast construction [docs/5-CONFIGURATION/advanced.md:34-37](). |

```mermaid
graph TD
    subgraph "Code Entity Space"
        ConfigModule["open_notebook.config"]
        TimeoutFunc["ensure_llm_timeout_default()"]
        EnvCheck["os.environ['ESPERANTO_LLM_TIMEOUT']"]
        DefaultVal["DEFAULT_LLM_TIMEOUT_SECONDS = 180"]
    end

    subgraph "Natural Language Space"
        UserTimeout["Custom Environment Override"]
    end

    UserTimeout -->|"Optional Input"| EnvCheck
    ConfigModule -->|"Executes on Import"| TimeoutFunc
    TimeoutFunc -->|"Checks if empty"| EnvCheck
    EnvCheck -->|"Unset/Blank Fallback"| DefaultVal
    DefaultVal -->|"Sets os.environ"| EnvCheck
```
**Diagram: LLM Timeout Enforcement Architecture**

Sources: [open_notebook/config.py:31-47](), [docs/5-CONFIGURATION/advanced.md:9-42]()

---

# Page: AI Provider Setup

# AI Provider Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [docs/5-CONFIGURATION/local-stt.md](docs/5-CONFIGURATION/local-stt.md)
- [docs/5-CONFIGURATION/local-tts.md](docs/5-CONFIGURATION/local-tts.md)
- [docs/5-CONFIGURATION/ollama.md](docs/5-CONFIGURATION/ollama.md)
- [docs/5-CONFIGURATION/omlx.md](docs/5-CONFIGURATION/omlx.md)
- [docs/5-CONFIGURATION/openai-compatible.md](docs/5-CONFIGURATION/openai-compatible.md)
- [docs/5-CONFIGURATION/security.md](docs/5-CONFIGURATION/security.md)
- [frontend/src/components/settings/CredentialItem.tsx](frontend/src/components/settings/CredentialItem.tsx)
- [frontend/src/components/settings/DeleteCredentialDialog.tsx](frontend/src/components/settings/DeleteCredentialDialog.tsx)
- [frontend/src/components/settings/DiscoverModelsDialog.tsx](frontend/src/components/settings/DiscoverModelsDialog.tsx)
- [frontend/src/components/settings/ProviderSection.tsx](frontend/src/components/settings/ProviderSection.tsx)
- [frontend/src/components/settings/index.ts](frontend/src/components/settings/index.ts)
- [frontend/src/lib/providers.tsx](frontend/src/lib/providers.tsx)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)

</details>



This page guides you through configuring AI providers in Open Notebook using the credential-based management system. You will learn how to add provider credentials via the Settings UI, test connections, discover available models, and register them for use throughout the application.

---

## Overview

Open Notebook uses a **credential-based provider management system** where AI provider API keys and configuration are stored securely in SurrealDB with field-level encryption. This system provides a unified interface for retrieving API keys while falling back to environment variables for backward compatibility.

**Key features:**
- **UI-driven configuration**: Add and manage credentials through the Settings interface [api/credentials_service.py:1-8]().
- **Encrypted storage**: API keys are encrypted at rest using Fernet (AES-128-CBC + HMAC-SHA256) via `OPEN_NOTEBOOK_ENCRYPTION_KEY` [open_notebook/utils/encryption.py:27-32]().
- **Model discovery**: Automatically fetch available models from providers using the `model_discovery.py` module [open_notebook/ai/model_discovery.py:1-6]().
- **Multi-provider support**: 24+ supported providers including OpenAI, Anthropic, Google Gemini, Groq, Ollama, Azure OpenAI, Vertex AI, and more [api/credentials_service.py:25-36]().

**Sources:** [api/credentials_service.py:4-8](), [open_notebook/ai/model_discovery.py:1-6](), [docs/5-CONFIGURATION/ai-providers.md:1-5](), [open_notebook/utils/encryption.py:27-32]()

---

## Architecture: Credential Flow

The following diagram shows how credentials flow from the Settings UI to the database and are used by the AI provisioning layer.

### System Flow: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Frontend Layer (Next.js)"
        UI["Settings Page<br/>(ProviderSection.tsx)"]
        Hook["Credential Hooks<br/>(frontend/src/lib/providers.tsx)"]
        Client["API Client<br/>(api/credentials_service.py)"]
    end
    
    subgraph "API Layer (FastAPI)"
        Router["Models Router<br/>(api/routers/models.py)"]
        Service["Credentials Service<br/>(api/credentials_service.py)"]
        Tester["Connection Tester<br/>(open_notebook/ai/connection_tester.py)"]
    end
    
    subgraph "Domain & Storage"
        Model["Credential Domain Model<br/>(open_notebook/domain/credential.py)"]
        Encryption["Encryption Utils<br/>(open_notebook/utils/encryption.py)"]
        DB[("SurrealDB<br/>(credential table)")]
    end
    
    subgraph "AI Provider Layer"
        KeyProv["Key Provisioner<br/>(open_notebook/ai/key_provider.py)"]
    end
    
    UI --> Hook
    Hook --> Client
    Client --> Router
    Router --> Service
    Service --> Tester
    Service --> Model
    Model --> Encryption
    Encryption --> DB
    
    DB --> KeyProv
```

**Sources:** [api/credentials_service.py:10-40](), [open_notebook/ai/connection_tester.py:1-16](), [open_notebook/ai/model_discovery.py:1-10](), [api/routers/models.py:16-25]()

---

## Prerequisites

Before configuring AI providers, ensure:

1. **Encryption key is set**: The `OPEN_NOTEBOOK_ENCRYPTION_KEY` environment variable is required for the credential system to store and retrieve encrypted keys [api/credentials_service.py:64-70]().
2. **Provider Credentials**: Obtain an API key or endpoint for your chosen provider (e.g., OpenAI API Key, Anthropic Key, or Ollama Base URL) [docs/5-CONFIGURATION/ai-providers.md:13-17]().

**Warning**: If you change or lose the `OPEN_NOTEBOOK_ENCRYPTION_KEY`, all stored credentials in the database become unreadable as decryption will fail [docs/5-CONFIGURATION/security.md:34-37]().

**Sources:** [api/credentials_service.py:64-70](), [docs/5-CONFIGURATION/ai-providers.md:13-17](), [docs/5-CONFIGURATION/security.md:34-37]()

---

## Credential Lifecycle Management

### 1. Creation and Configuration
Users create credentials through the UI. Different providers require specific fields handled by `credential_to_response` and validation logic [api/credentials_service.py:73-125]():
- **Standard**: API Key and optional Base URL [api/credentials_service.py:170-179]().
- **Azure**: API Key, Endpoint, and API Version [api/credentials_service.py:157-169]().
- **Vertex AI**: Project, Location, and Credentials Path [api/credentials_service.py:148-156]().
- **Ollama / oMLX**: Base URL and optional context window overrides [api/credentials_service.py:132-147]().

### 2. Connection Testing
The `connection_tester.py` module validates credentials using minimal cost models defined in `TEST_MODELS` [open_notebook/ai/connection_tester.py:72-74]().
- **Azure**: Validated by listing models via `_test_azure_connection` [open_notebook/ai/connection_tester.py:89-110]().
- **Ollama**: Validated via the `/api/tags` endpoint (`_test_ollama_connection`) [open_notebook/ai/connection_tester.py:158-164]().
- **OpenAI Compatible**: Validated via the `/models` endpoint.

### 3. Model Discovery & Registration
Once a credential is saved, users can trigger model discovery [open_notebook/ai/model_discovery.py:1-6]().
- **Discovery**: The system calls provider-specific discovery functions (e.g., `discover_openai_compatible_provider`) to fetch available IDs [tests/test_model_discovery.py:107-124]().
- **Classification**: Discovered models are automatically classified into types (`language`, `embedding`, `speech_to_text`, `text_to_speech`) using pattern matchers [open_notebook/ai/model_discovery.py:46-62]().
- **Registration**: Selected models are saved to the database via `api/routers/models.py` [api/routers/models.py:205-218]().

### 4. Deletion and Migration
When deleting a credential, Open Notebook supports two modes [tests/test_credentials_api.py:22-24]():
- **Cascade Delete**: Automatically deletes all models linked to that credential [tests/test_credentials_api.py:27-54]().
- **Migration**: Reassigns linked models to a different credential via the `migrate_to` parameter [tests/test_credentials_api.py:73-99]().

**Sources:** [api/credentials_service.py:73-179](), [open_notebook/ai/connection_tester.py:72-164](), [open_notebook/ai/model_discovery.py:46-62](), [api/routers/models.py:205-218](), [tests/test_credentials_api.py:22-99]()

---

## Supported Providers & Modalities

The system defines supported modalities and configurations for each provider through the registry `PROVIDERS` in `open_notebook/ai/provider_registry.py` [open_notebook/ai/provider_registry.py:81-170]().

| Provider | Modalities | Key Config Variable |
| :--- | :--- | :--- |
| **OpenAI** | LLM, Embed, STT, TTS | `OPENAI_API_KEY` [open_notebook/ai/provider_registry.py:83-90]() |
| **Anthropic** | LLM | `ANTHROPIC_API_KEY` [open_notebook/ai/provider_registry.py:91-98]() |
| **Google AI** | LLM, Embed, STT, TTS | `GOOGLE_API_KEY` / `GEMINI_API_KEY` [open_notebook/ai/provider_registry.py:99-106]() |
| **Azure OpenAI** | LLM, Embed, STT, TTS | `AZURE_OPENAI_API_KEY` [docs/5-CONFIGURATION/ai-providers.md:36]() |
| **Ollama** | LLM, Embed | `OLLAMA_API_BASE` [docs/5-CONFIGURATION/ai-providers.md:52]() |
| **Groq** | LLM, STT | `GROQ_API_KEY` [open_notebook/ai/provider_registry.py:107-115]() |
| **OpenRouter** | LLM, Embed, STT, TTS | `OPENROUTER_API_KEY` [open_notebook/ai/provider_registry.py:144-151]() |

**Sources:** [open_notebook/ai/provider_registry.py:81-170](), [docs/5-CONFIGURATION/ai-providers.md:30-56]()

---

## Implementation Detail: Provisioning Flow

When an AI task starts, `provision_provider_keys` sets the necessary environment variables for the current execution context from stored credentials [open_notebook/ai/key_provider.py:1-6]().

### Provisioning Sequence Diagram

```mermaid
sequenceDiagram
    participant Worker as Background Task
    participant KP as open_notebook/ai/key_provider.py
    participant Cred as open_notebook/domain/credential.py
    participant DB as SurrealDB
    participant Env as OS Environment
    
    Worker->>KP: provision_provider_keys("openai")
    KP->>Cred: get_by_provider("openai")
    Cred->>DB: Fetch credential record
    DB-->>Cred: Encrypted Payload
    Cred->>Cred: decrypt_value()
    Cred-->>KP: Credential Instance
    
    KP->>Env: set os.environ["OPENAI_API_KEY"]
    Note over KP, Env: Environment ready for execution
```

**Sources:** [open_notebook/ai/key_provider.py:1-6](), [open_notebook/domain/credential.py:1-30]()

---

## URL Validation & Security

To prevent SSRF (Server-Side Request Forgery), the URL validation module enforces strict checks on user-provided endpoints [api/credentials_service.py:34-39]():
- **Scheme Validation**: Only `http` and `https` protocols are permitted.
- **Private IP & Link-Local Protection**: Blocks metadata endpoints and local loopback abuses unless explicitly configured for local containers.
- **DNS Pinning**: Rebind protections are handled via `prepare_pinned_http_target` during connection testing and model discovery [open_notebook/ai/connection_tester.py:115-117]().

**Sources:** [api/credentials_service.py:34-39](), [open_notebook/ai/connection_tester.py:115-117]()

---

## Troubleshooting

- **"Invalid API Key"**: Verify the key matches the provider's expected format and that your account has active credits [docs/4-AI-PROVIDERS/index.md:72-73]().
- **Ollama Connection**: Ensure `OLLAMA_HOST` is accessible from the container network and use `http://host.docker.internal:11434` or service names when running via Docker Compose [docs/5-CONFIGURATION/ollama.md:50-56]().
- **Decryption Error**: If credentials cannot be decrypted, verify `OPEN_NOTEBOOK_ENCRYPTION_KEY` matches the secret used when the record was created [docs/5-CONFIGURATION/security.md:34-37]().

**Sources:** [docs/4-AI-PROVIDERS/index.md:70-78](), [docs/5-CONFIGURATION/ollama.md:48-56](), [docs/5-CONFIGURATION/security.md:34-37]()

---

# Page: Troubleshooting Common Issues

# Troubleshooting Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/5-CONFIGURATION/advanced.md](docs/5-CONFIGURATION/advanced.md)
- [docs/5-CONFIGURATION/environment-reference.md](docs/5-CONFIGURATION/environment-reference.md)
- [docs/5-CONFIGURATION/index.md](docs/5-CONFIGURATION/index.md)
- [docs/5-CONFIGURATION/reverse-proxy.md](docs/5-CONFIGURATION/reverse-proxy.md)
- [docs/6-TROUBLESHOOTING/ai-chat-issues.md](docs/6-TROUBLESHOOTING/ai-chat-issues.md)
- [docs/6-TROUBLESHOOTING/connection-issues.md](docs/6-TROUBLESHOOTING/connection-issues.md)
- [docs/6-TROUBLESHOOTING/faq.md](docs/6-TROUBLESHOOTING/faq.md)
- [docs/6-TROUBLESHOOTING/index.md](docs/6-TROUBLESHOOTING/index.md)
- [docs/6-TROUBLESHOOTING/quick-fixes.md](docs/6-TROUBLESHOOTING/quick-fixes.md)
- [open_notebook/config.py](open_notebook/config.py)

</details>



This page provides technical guidance for diagnosing and resolving common issues encountered during the setup, configuration, and operation of Open Notebook. It focuses on interactions between the FastAPI backend (`run_api.py`), SurrealDB database persistence, content processing pipelines, and AI provider integrations managed via `config.py` [open_notebook/config.py:1-47]() and environment configurations [docs/5-CONFIGURATION/environment-reference.md:1-80]().

---

## Diagnostic Decision Tree

The following flowchart bridges user-facing error symptoms ("Natural Language Space") to underlying system components and configuration parameters ("Code Entity Space").

```mermaid
graph TD
    Start["UserProblemEncountered"] --> Q1{"UIAccessible_8502"}

    Q1 -->|No| Q2{"DockerContainersRunning_dockercomposeps"}
    Q1 -->|Yes| Q5{"CanCreateNotebook_DatabaseActive"}

    Q2 -->|No| Fix1["StartupFailure_checklogs_open_notebook"]
    Q2 -->|Yes| Q3{"PortPublished_5055_or_8502"}

    Q3 -->|No| Fix2["PortConflict_lsof_i_8502"]
    Q3 -->|Yes| Fix3["ProxyConfig_API_URL_reverse_proxy"]

    Q5 -->|No| Q6{"MissingEncryptionKey_OPEN_NOTEBOOK_ENCRYPTION_KEY"}
    Q5 -->|Yes| Q7{"CanAddAIProvider_ManageModels"}

    Q6 -->|Yes| Fix4["EncryptionKeyNotConfigured_config_py"]
    Q6 -->|No| Fix5["DatabaseConnectionFailed_SURREAL_URL"]

    Q7 -->|No| Fix6["CredentialConfig_TestConnection_Fail"]
    Q7 -->|Yes| Fix7["ModelDiscovery_TimeoutOrNotFound"]
```

Sources: [docs/6-TROUBLESHOOTING/index.md:26-31](), [open_notebook/config.py:31-47]()

---

## Service Startup and Connectivity

### Architecture & Connection Flow
Open Notebook relies on a multi-tier structure where the Next.js frontend proxies `/api/*` requests to the FastAPI backend, which in turn establishes WebSocket SurrealQL connections to SurrealDB [docs/6-TROUBLESHOOTING/connection-issues.md:1-10]().

```mermaid
graph TB
    subgraph "FrontendLayer_NextJS"
        Browser["BrowserClient_Port8502"]
        Proxy["NextJSProxy_RouteConfig"]
    end

    subgraph "APILayer_FastAPI"
        FastAPIApp["FastAPIApp_run_api"]
        HealthRoute["HealthEndpoint_GET_health"]
        ConfigModule["ConfigModule_config_py"]
    end

    subgraph "DatabaseLayer_SurrealDB"
        SurrealDBInstance["SurrealDBInstance_Port8000"]
        Driver["SurrealDBAsyncDriver_SURREAL_URL"]
    end

    Browser -->|HTTP_GET| Proxy
    Proxy -->|ForwardAPIRequests| FastAPIApp
    FastAPIApp --> HealthRoute
    FastAPIApp --> ConfigModule
    FastAPIApp -->|SurrealQL_WebSocket| Driver
    Driver --> SurrealDBInstance
```

Sources: [docs/5-CONFIGURATION/environment-reference.md:52-65](), [open_notebook/config.py:1-47](), [docs/6-TROUBLESHOOTING/connection-issues.md:1-10]()

### Common Connectivity Errors & Fixes

| Symptom / Error | Root Cause | Resolution |
| :--- | :--- | :--- |
| **"Unable to Connect to API Server"** | Port 5055 not reachable or `API_URL` misconfigured behind reverse proxy. | Verify `curl http://localhost:5055/health` [docs/6-TROUBLESHOOTING/connection-issues.md:37-43](). Set `API_URL` to your public domain [docs/5-CONFIGURATION/environment-reference.md:72-76](). |
| **"Database Connection Failed"** | `SURREAL_URL` uses `localhost` inside Docker network instead of service name. | Update `SURREAL_URL` to `ws://surrealdb:8000/rpc` in compose settings [docs/6-TROUBLESHOOTING/connection-issues.md:60-79](). |
| **Bind for 0.0.0.0:8502 failed** | Port conflict with another local service. | Inspect with `lsof -i :8502` and change host port mapping in compose file [docs/6-TROUBLESHOOTING/connection-issues.md:13-25](). |

Sources: [docs/5-CONFIGURATION/environment-reference.md:52-65](), [docs/6-TROUBLESHOOTING/connection-issues.md:13-79]()

---

## AI Provider & Model Issues

### Timeout and Model Configuration
Model execution timeout is governed by `DEFAULT_LLM_TIMEOUT_SECONDS` inside `open_notebook/config.py`, which initializes `ESPERANTO_LLM_TIMEOUT` to 180 seconds to prevent premature cancellation on complex local or remote provider calls [open_notebook/config.py:31-47]().

```mermaid
sequenceDiagram
    participant UI as FrontendClient_UI
    participant API as FastAPIBackend_API
    participant CFG as ConfigManager_config_py
    participant ESP as EsperantoLibrary_ModelManager
    participant Provider as ExternalAIProvider

    UI->>API: HTTP_POST_ChatOrTransform
    API->>CFG: ensure_llm_timeout_default()
    CFG->>ESP: Set ESPERANTO_LLM_TIMEOUT=180
    API->>ESP: AIFactory.create_language()
    ESP->>Provider: LLMInvocation_HTTPRequest
    Note over Provider: Slow Local Model / Heavy Context
    Provider-->>ESP: Timeout Exceeded / Response
    ESP-->>API: OpenNotebookError_Or_Result
    API-->>UI: SanitizedError_Classification
```

Sources: [open_notebook/config.py:31-47](), [docs/6-TROUBLESHOOTING/ai-chat-issues.md:35-55]()

### Common AI & Credential Errors

| Error Message | Underlying Issue | Corrective Action |
| :--- | :--- | :--- |
| **"Encryption key not configured"** | `OPEN_NOTEBOOK_ENCRYPTION_KEY` environment variable is unset. | Generate a key using `openssl rand -hex 32` and assign it in environment settings [docs/5-CONFIGURATION/environment-reference.md:40-45](). |
| **"No model configured for default for type=chat"** | Default model assignment is uninitialized in the UI. | Navigate to **Manage → Models → Default Model Assignments** and pick a model [docs/6-TROUBLESHOOTING/ai-chat-issues.md:9-18](). |
| **"The AI provider took too long to respond"** | Execution exceeded `ESPERANTO_LLM_TIMEOUT` limit. | Raise `ESPERANTO_LLM_TIMEOUT` (e.g., to 420 seconds) in environment variables [docs/6-TROUBLESHOOTING/ai-chat-issues.md:35-53](). |

Sources: [docs/5-CONFIGURATION/environment-reference.md:40-45](), [docs/6-TROUBLESHOOTING/ai-chat-issues.md:9-53]()

---

## Content Processing & Podcast Failures

### Pipeline Execution & Worker Tasks
Background task scheduling is handled by the worker service, which processes document chunking, embeddings, text extraction engines, and podcast generation [docs/5-CONFIGURATION/advanced.md:9-42]().

- **Queued Sources**: If sources remain in the `Queued` state, verify that the background worker process is running and bound to the same `SURREAL_NAMESPACE` and `SURREAL_DATABASE` values as the API [docs/5-CONFIGURATION/environment-reference.md:52-65]().
- **Podcast Generation Failures**: Navigate to **Podcasts → Episodes** to view explicit error traces [docs/6-TROUBLESHOOTING/quick-fixes.md:75-84](). Common triggers include unassigned speaker profile voice models or invalid TTS entity bindings.

Sources: [docs/5-CONFIGURATION/environment-reference.md:52-65](), [docs/5-CONFIGURATION/advanced.md:9-42](), [docs/6-TROUBLESHOOTING/quick-fixes.md:75-84]()

---

## Resource & Performance Tuning

### Concurrency and Batch Controls
Tuning resource usage avoids Out-Of-Memory (OOM) exceptions and database transaction contention under high load:

- **Worker Concurrency**: Adjust `OPEN_NOTEBOOK_WORKER_MAX_TASKS` (default `5`) downward to `1` or `2` when running local inference models on limited GPU resources [docs/5-CONFIGURATION/advanced.md:11-24]().
- **Embedding Batch Size**: Lower `OPEN_NOTEBOOK_EMBEDDING_BATCH_SIZE` (default `50`) to reduce memory pressure during bulk document vectorization [docs/5-CONFIGURATION/advanced.md:38-41]().
- **Reverse Proxy Timeouts**: Ensure proxy read and write timeouts (e.g., Nginx `proxy_read_timeout` or Caddy `read_timeout`) are set to at least `600s` to accommodate long-running LLM completions and transcription operations [docs/5-CONFIGURATION/reverse-proxy.md:43-127]().

Sources: [docs/5-CONFIGURATION/advanced.md:9-42](), [docs/5-CONFIGURATION/reverse-proxy.md:43-127]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)

</details>



This document provides a comprehensive overview of Open Notebook's internal architecture, focusing on the structural organization of code components, data flow patterns, and the interaction between major subsystems. It establishes the foundational concepts needed to understand the codebase organization.

**Scope**: This page covers the high-level architectural patterns and component organization. For specific implementation details, see:
- Three-tier communication patterns: [Three-Tier Architecture Overview](#3.1)
- Domain model implementation: [Domain Model Layer](#3.2) and [Core Domain Entities](#3.3)
- Database operations: [Database Layer](#3.4)
- Async job processing: [Background Worker System](#3.5)
- Exception Handling patterns: [Exception Handling](#3.6)
- Security and credential encryption: [Security & Credential Encryption](#3.7)

Sources: [docs/7-DEVELOPMENT/architecture.md:1-35](), [api/main.py:1-22]()

---

## 3.1. Three-Tier Architecture Overview

Open Notebook implements a **three-tier architecture** separating presentation, business logic, and data persistence into distinct layers. This separation enables independent scaling, technology choices per layer, and clear separation of concerns across the Next.js frontend [frontend/], FastAPI backend [api/], and SurrealDB data tier.

```mermaid
graph TB
    subgraph "Presentation Tier"
        NextJS["Next.js Application<br/>frontend/"]
        ReactComponents["React Components<br/>frontend/src/components/"]
        StateManagement["Zustand Stores<br/>frontend/src/store/"]
        APIClient["API Client<br/>frontend/src/lib/api/"]
    end
    
    subgraph "Application Tier"
        FastAPI["FastAPI Application<br/>api/main.py"]
        APIRouters["API Routers<br/>api/routers/"]
        ServiceLayer["Service Layer<br/>api/*_service.py"]
        DomainModels["Domain Models<br/>open_notebook/domain/"]
        LangGraphWorkflows["LangGraph Workflows<br/>open_notebook/graphs/"]
        BackgroundWorker["Background Worker<br/>open_notebook/commands/"]
    end
    
    subgraph "Data Tier"
        SurrealDB["SurrealDB Instance<br/>Port 8000"]
        Repository["Repository Layer<br/>open_notebook/database/repository.py"]
        Migrations["Migration Manager<br/>open_notebook/database/async_migrate.py"]
    end
    
    NextJS -->|"HTTP REST (port 5055)"| FastAPI
    StateManagement --> APIClient
    APIClient -->|"Axios requests"| FastAPI
    
    FastAPI --> APIRouters
    APIRouters --> ServiceLayer
    ServiceLayer --> DomainModels
    ServiceLayer --> LangGraphWorkflows
    
    DomainModels --> Repository
    BackgroundWorker --> Repository
    Repository -->|"WebSocket RPC"| SurrealDB
    Migrations -->|"Schema updates"| SurrealDB
```

Sources: [api/main.py:1-22](), [docker-compose.yml:1-43](), [docs/7-DEVELOPMENT/architecture.md:14-26]()

For detailed documentation on how these layers communicate, proxy requests, and handle network boundaries, see [Three-Tier Architecture Overview](#3.1).

---

## 3.2. Domain Model Layer

The domain model layer provides an object-oriented abstraction over database records, implementing the `ObjectModel` base class [open_notebook/domain/base.py:32-37]() and `RecordModel` singleton patterns [tests/test_domain.py:37-61](). Pydantic is used extensively for schema validation, type safety, and runtime data integrity checks during model creation and serialization.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseModel["ObjectModel<br/>open_notebook/domain/base.py"]
        RecordModel["RecordModel<br/>open_notebook/domain/base.py"]
        Notebook["Notebook<br/>open_notebook/domain/notebook.py"]
        Source["Source<br/>open_notebook/domain/notebook.py"]
        Note["Note<br/>open_notebook/domain/notebook.py"]
    end
    
    subgraph "Repository Integration"
    RepoCreate["repo_create()<br/>open_notebook/database/repository.py"]
    RepoQuery["repo_query()<br/>open_notebook/database/repository.py"]
    end
    
    Notebook -- "inherits" --> BaseModel
    Source -- "inherits" --> BaseModel
    Note -- "inherits" --> BaseModel
    BaseModel -->|"calls"| RepoCreate
    BaseModel -->|"calls"| RepoQuery
```

Sources: [open_notebook/domain/base.py:32-37](), [open_notebook/domain/notebook.py:20-26](), [open_notebook/database/repository.py:103-142]()

For a deep dive into the base classes, record lifecycle management, and validation rules, see [Domain Model Layer](#3.2).

---

## 3.3. Core Domain Entities

Core domain entities model the primary concepts in Open Notebook: `Notebook`, `Source`, `Note`, `ChatSession`, and `SourceInsight`. These entities manage relationships via graph edges rather than traditional foreign keys, supporting flexible many-to-many associations such as sources belonging to multiple notebooks.

```mermaid
graph LR
    subgraph "Core Domain Entities"
        NotebookEntity["Notebook<br/>open_notebook/domain/notebook.py"]
        SourceEntity["Source<br/>open_notebook/domain/notebook.py"]
        NoteEntity["Note<br/>open_notebook/domain/notebook.py"]
        ChatSessionEntity["ChatSession<br/>open_notebook/domain/notebook.py"]
        InsightEntity["SourceInsight<br/>open_notebook/domain/notebook.py"]
    end
    
    subgraph "Graph Edges"
        Reference["reference (Source -> Notebook)"]
        Artifact["artifact (Note -> Notebook)"]
        RefersTo["refers_to (ChatSession -> Notebook/Source)"]
    end
    
    SourceEntity --> Reference
    Reference --> NotebookEntity
    NoteEntity --> Artifact
    Artifact --> NotebookEntity
    ChatSessionEntity --> RefersTo
```

Sources: [open_notebook/domain/notebook.py:20-73](), [docs/7-DEVELOPMENT/architecture.md:53-76]()

For comprehensive details on each entity's attributes, methods, and relationship structures, see [Core Domain Entities](#3.3).

---

## 3.4. Database Layer

The database layer utilizes SurrealDB for document storage, graph relationships, and vector embeddings [docs/7-DEVELOPMENT/architecture.md:31](). Interaction is mediated by the repository module [open_notebook/database/repository.py:103-190](), which manages WebSocket RPC connections, connection lifecycle contexts, and query parameter binding.

```mermaid
sequenceDiagram
    participant App as "Application / Domain"
    participant Repo as "Repository Layer<br/>open_notebook/database/repository.py"
    participant Conn as "db_connection()<br/>AsyncSurreal"
    participant DB as "SurrealDB Instance"
    
    App->>Repo: repo_query(query_str, vars)
    Repo->>Conn: async with db_connection() as connection
    Conn->>DB: signin() & use(ns, db)
    Conn->>DB: connection.query(query_str, vars)
    DB-->>Conn: Raw Result
    Conn-->>Repo: Parsed RecordIDs
    Repo-->>App: List[Dict[str, Any]]
```

Sources: [open_notebook/database/repository.py:87-121](), [open_notebook/database/migrate.py:1-26]()

For details on connection pooling policies, transaction handling, and automated migrations, see [Database Layer](#3.4).

---

## 3.5. Background Worker System

Long-running operations such as source ingestion, text chunking, embedding generation, and podcast creation are offloaded to an asynchronous background worker using the `surreal-commands` library [docs/7-DEVELOPMENT/architecture.md:30](). Tasks are submitted via database queues and processed concurrently by worker processes defined in `commands/`.

```mermaid
graph TB
    subgraph "Job Dispatch"
        API["FastAPI App / Service"]
        Submit["submit_command()<br/>surreal_commands"]
    end
    
    subgraph "Queue Storage"
        DB["SurrealDB Job Queue"]
    end
    
    subgraph "Worker Execution"
        Worker["surreal-commands-worker<br/>commands/"]
        ProcessSource["process_source()"]
        EmbedSource["embed_source()"]
        GeneratePodcast["generate_podcast()"]
    end
    
    API --> Submit
    Submit -->|"enqueue"| DB
    DB -->|"poll & execute"| Worker
    Worker --> ProcessSource
    Worker --> EmbedSource
    Worker --> GeneratePodcast
```

Sources: [docs/7-DEVELOPMENT/architecture.md:30](), [open_notebook/domain/notebook.py:8-9]()

For full documentation on command registration, retry semantics, and task orchestration, see [Background Worker System](#3.5).

---

## 3.6. Exception Handling

Open Notebook implements a centralized error handling hierarchy rooted in `OpenNotebookError`. Custom exceptions are mapped to appropriate HTTP status codes by global exception handlers in FastAPI, ensuring predictable error contracts across the API [docs/7-DEVELOPMENT/api-reference.md:83-97]().

| Exception Class | Description | Mapped HTTP Status |
|-----------------|-------------|--------------------|
| `NotFoundError` | Requested entity does not exist in the database [open_notebook/domain/base.py:127-127]() | 404 Not Found [docs/7-DEVELOPMENT/api-reference.md:90]() |
| `InvalidInputError` | Validation failure or malformed input [open_notebook/domain/notebook.py:31-31]() | 400 Bad Request [docs/7-DEVELOPMENT/api-reference.md:89]() |
| `DatabaseOperationError` | Failures during repository execution or transaction conflicts [open_notebook/domain/base.py:136-136]() | 500 Internal Server Error [docs/7-DEVELOPMENT/api-reference.md:97]() |

Sources: [open_notebook/exceptions.py:1-26](), [open_notebook/domain/base.py:124-136](), [docs/7-DEVELOPMENT/api-reference.md:83-97]()

For detailed coverage of the error hierarchy, classification logic, and recovery patterns, see [Exception Handling](#3.6).

---

## 3.7. Security & Credential Encryption

Security mechanisms encompass PBKDF2 credential encryption for stored AI provider API keys, Bearer token authentication middleware, URL validation checks, and sanitization protocols for error payloads [docs/7-DEVELOPMENT/api-reference.md:22-39]().

```mermaid
graph LR
    subgraph "Security Components"
        AuthMiddleware["Auth Middleware<br/>api/auth.py"]
        Encryption["PBKDF2 Encryption<br/>open_notebook/utils/encryption.py"]
        URLValidation["URL Validator<br/>open_notebook/utils/url.py"]
        CredentialService["Credentials Service<br/>api/credentials_service.py"]
    end
    
    AuthMiddleware -->|"Validates Token"| FastAPIApp["FastAPI Endpoints"]
    CredentialService -->|"Encrypts/Decrypts Keys"| Encryption
    URLValidation -->|"Sanitizes Inputs"| SourceCreation["Source Ingestion"]
```

Sources: [docs/7-DEVELOPMENT/api-reference.md:22-39](), [docs/7-DEVELOPMENT/architecture.md:41-49]()

For complete details on encryption parameters, authentication configuration, and endpoint security, see [Security & Credential Encryption](#3.7).

---

# Page: Three-Tier Architecture Overview

# Three-Tier Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [api/CLAUDE.md](api/CLAUDE.md)
- [api/main.py](api/main.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)

</details>



## Purpose and Scope

This document describes Open Notebook's three-tier architecture: the frontend presentation layer, the API business logic layer, and the database persistence layer. It explains the communication protocols between layers, the technologies used in each tier, and how they are organized in the codebase.

Open Notebook is designed as an async-first system, ensuring non-blocking operations across all layers, particularly during heavy AI workloads like podcast generation or document embedding [commands/__init__.py:1-29]().

---

## Architecture Overview

Open Notebook uses a classic three-tier architecture with clear separation of concerns. The system can be deployed as a multi-container setup (standard) or a single-container variant for simplified local use [docker-compose.yml:1-43](), [Makefile:69-77]().

Title: "System Component Interaction"
```mermaid
graph TB
    subgraph "Tier1FrontendLayer"
        Frontend["Next.js Application<br/>Port 8502 (prod) / 3000 (dev)<br/>frontend/"]
        ProxyMiddleware["Internal Proxy Rewrite<br/>/api/* → INTERNAL_API_URL"]
        Frontend --> ProxyMiddleware
    end

    subgraph "Tier2APILayer"
        FastAPI["FastAPI Application<br/>Port 5055<br/>api/main.py"]
        Routers["API Routers<br/>api/routers/"]
        Workflows["LangGraph Workflows<br/>open_notebook/graphs/"]

        FastAPI --> Routers
        Routers --> Workflows
    end

    subgraph "Tier3DatabaseLayer"
        SurrealDB["SurrealDB (rocksdb)<br/>Port 8000<br/>ws://surrealdb:8000/rpc"]
        Repos["Repository Pattern<br/>open_notebook/database/repository.py"]
        ObjectModel["ObjectModel Base<br/>open_notebook/domain/base.py"]

        Repos --> SurrealDB
        ObjectModel --> Repos
    end

    ProxyMiddleware -->|"HTTP REST<br/>/api/*"| FastAPI
    Workflows -->|"ObjectModel methods"| ObjectModel
    
    User["User Browser"] -->|"HTTP"| Frontend
```

Sources: [api/main.py:1-250](), [open_notebook/database/repository.py:85-98](), [open_notebook/domain/base.py:32-38]()

---

## Tier 1: Frontend Layer

### Technology Stack

The frontend is built with Next.js and React, providing a modern, responsive user interface.

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | Next.js | Server-side rendering and App Router |
| UI Library | React | Component-based UI |
| Styling | Tailwind CSS | Responsive design system |
| Package Manager| npm | Frontend dependency management |
| Languages | i18next | Internationalization support |

### Runtime Configuration and Proxying

Open Notebook uses a proxying mechanism to simplify deployment. Next.js typically proxies `/api/*` requests to the backend, which simplifies reverse proxy setup for users.

1.  **Browser Access**: Users access the interface via port 8502 (production) or 3000 (development) [docker-compose.yml:22-22]().
2.  **API Communication**: The frontend communicates with the FastAPI backend running on port 5055 [docker-compose.yml:23-23]().
3.  **CORS Configuration**: The API's `CORSMiddleware` [api/main.py:18-18]() is configured via the `CORS_ORIGINS` environment variable [api/main.py:73-74](). For production, it's recommended to explicitly set this to the frontend's origin(s) [docs/5-CONFIGURATION/environment-reference.md:79-81]().
4.  **Timeout Handling**: The frontend uses `NEXT_PUBLIC_API_TIMEOUT_MS` (default 10 minutes) to manage long-running AI requests.

Sources: [docker-compose.yml:19-43](), [api/main.py:18-18](), [api/main.py:73-74](), [docs/5-CONFIGURATION/environment-reference.md:79-81]()

---

## Tier 2: API Layer

### FastAPI Application Structure

The API layer is implemented using FastAPI and is organized into functional routers. It orchestrates domain models, repository operations, and LangGraph workflows.

Title: "API Internal Routing and Logic"
```mermaid
graph TD
    subgraph "api/main.py - Entry Point"
        App["FastAPI Instance"]
        Lifespan["Lifespan (Startup/Shutdown)"]
        Middleware["MaxBodySizeMiddleware<br/>PasswordAuthMiddleware<br/>CORSMiddleware"]
    end

    subgraph "API Routers (api/routers/)"
        NB_Router["notebooks.py (CRUD)"]
        SRC_Router["sources.py (Ingestion)"]
        CHAT_Router["chat.py (Sessions)"]
        MODEL_Router["models.py (AI Providers)"]
    end

    subgraph "Business Logic & Workflows"
        Workflows["LangGraph State Machines"]
        Esperanto["Esperanto AI Abstraction"]
        Worker["surreal-commands Worker"]
    end

    App --> Middleware
    App --> Lifespan
    App --> NB_Router
    App --> SRC_Router
    App --> CHAT_Router
    App --> MODEL_Router

    NB_Router --> Workflows
    SRC_Router --> Worker
    Workflows --> Esperanto
```

Sources: [api/main.py:1-250](), [api/routers/notebooks.py:1-21](), [api/routers/sources.py:1-21](), [api/routers/chat.py:1-21](), [api/routers/models.py:1-21]()

### Key Responsibilities

1.  **Workflows**: Uses LangGraph for complex operations like chat sessions, search synthesis, and source transformations.
2.  **AI Abstraction**: Integrates with the **Esperanto** library to provide a unified interface for 14+ AI providers.
3.  **Async Jobs**: Submits long-running tasks like podcast generation or source processing to the `surreal-commands` worker [commands/__init__.py:1-29]().
4.  **Resilience**: The API lifespan includes a readiness probe for SurrealDB to prevent crashes during race conditions on startup [api/main.py:129-162]().
5.  **Security**: Implements `PasswordAuthMiddleware` [api/main.py:23-23]() for optional password protection and `MaxBodySizeMiddleware` [api/main.py:24-24]() to limit upload sizes, configurable via `OPEN_NOTEBOOK_MAX_UPLOAD_SIZE_MB` [docs/5-CONFIGURATION/environment-reference.md:18-18]().
6.  **Encryption**: Requires `OPEN_NOTEBOOK_ENCRYPTION_KEY` [api/main.py:193-193]() for secure storage of AI provider credentials [docs/5-CONFIGURATION/environment-reference.md:15-15]().

Sources: [api/main.py:1-250](), [commands/__init__.py:1-29](), [docs/5-CONFIGURATION/environment-reference.md:15-18]()

---

## Tier 3: Database Layer

### SurrealDB and Repository Pattern

Open Notebook uses **SurrealDB** as its primary persistence engine. It stores records, handles relationships, and provides vector search capabilities [docker-compose.yml:16-21]().

Title: "Database Access and Repository Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        ObjectModel["ObjectModel (open_notebook/domain/base.py)"]
        NotebookDomain["Notebook (open_notebook/domain/notebook.py)"]
        Repo["repo_query/create/update/relate (open_notebook/database/repository.py)"]
    end

    subgraph "SurrealDB Entity Space"
        SurrealDB["SurrealDB (v2)"]
        NotebookTable["Table: notebook"]
        SourceTable["Table: source"]
        ReferenceEdge["Edge: reference (source->notebook)"]
        ArtifactEdge["Edge: artifact (note->notebook)"]
        RefersToEdge["Edge: refers_to (chat_session->notebook)"]
    end

    ObjectModel -- "save(), get(), get_all()" --> Repo
    NotebookDomain -- "get_sources(), get_notes(), get_chat_sessions()" --> Repo
    Repo -- "db_connection() via AsyncSurreal" --> SurrealDB
    SurrealDB -- "Stores data for" --> NotebookTable
    SurrealDB -- "Stores data for" --> SourceTable
    SurrealDB -- "Manages relationships" --> ReferenceEdge
    SurrealDB -- "Manages relationships" --> ArtifactEdge
    SurrealDB -- "Manages relationships" --> RefersToEdge
```

-   **`repository.py`**: Provides low-level CRUD operations using `AsyncSurreal` [open_notebook/database/repository.py:85-98](). It handles environment-based configuration for URL, namespace, and credentials [open_notebook/database/repository.py:40-61](). The `ensure_internal_no_proxy` function [open_notebook/database/repository.py:11-11]() is crucial for preventing internal database connections from being routed through external HTTP proxies [open_notebook/utils/proxy.py:1-18]().
-   **`ObjectModel`**: The base class for domain entities [open_notebook/domain/base.py:32-38](). It utilizes `repo_query`, `repo_create`, and `repo_delete` to manage the lifecycle of objects like Notebooks and Sources [open_notebook/domain/base.py:148-208]().
-   **Relationship Management**: Uses SurrealDB's `RELATE` syntax (via `repo_relate` [open_notebook/database/repository.py:142-165]()) to define graph connections between entities. For example, `Notebook.get_sources` [open_notebook/domain/notebook.py:30-46]() and `Notebook.get_notes` [open_notebook/domain/notebook.py:48-69]() query these relationships.
-   **Migrations**: The `AsyncMigrationManager` [open_notebook/database/async_migrate.py:1-1]() handles database schema evolution, ensuring the database is at the latest version on startup [api/main.py:164-182]().

Sources: [open_notebook/database/repository.py:1-208](), [docker-compose.yml:16-21](), [open_notebook/domain/base.py:32-38](), [open_notebook/domain/notebook.py:30-69](), [api/main.py:164-182](), [open_notebook/utils/proxy.py:1-18]()

---

## Communication and Data Flow

### Data Flow: Content Ingestion

Title: "Content Ingestion Sequence"
```mermaid
sequenceDiagram
    participant UI as "Next.js UI"
    participant API as "FastAPI (api/routers/sources.py)"
    participant Worker as "Background Worker (commands/__init__.py)"
    participant DB as "SurrealDB (open_notebook/database/repository.py)"
    
    UI->>API: POST /api/sources (CreateSourceRequest)
    API->>DB: repo_create('source', data)
    API->>Worker: submit_command('process_source', source_id)
    API-->>UI: 201 Created (SourceResponse with command_id)
    
    Note over Worker: Async Processing (process_source_command)
    Worker->>DB: repo_update('source', id, {status: 'processing'})
    Worker->>DB: repo_insert('source_chunk', chunks)
    Worker->>DB: repo_update('source', id, {status: 'completed'})
    UI->>API: GET /api/sources/{id}/status (polling)
    API->>DB: repo_query('SELECT status, processing_info FROM source WHERE id = $id')
    API-->>UI: SourceStatusResponse
```

1.  **Request**: The frontend initiates source creation via the `POST /api/sources` endpoint [api/routers/sources.py:100-130](). The request body is a `CreateSourceRequest` [frontend/src/lib/types/api.ts:105-121]().
2.  **Immediate Persistence**: The API creates the initial source record with a `pending` status using `repo_create` [open_notebook/database/repository.py:121-140]().
3.  **Delegation**: Long-running ingestion tasks (chunking, embedding) are delegated to the background worker by submitting a `process_source_command` [commands/__init__.py:28-28]() to the `surreal-commands` queue. This keeps the API responsive.
4.  **Completion**: The worker updates the record status in SurrealDB once processing is finished using `repo_update` [open_notebook/database/repository.py:181-208](). The frontend can poll the `/api/sources/{id}/status` endpoint [api/routers/sources.py:200-219]() to track progress.

Sources: [api/routers/sources.py:100-130](), [open_notebook/database/repository.py:121-140](), [open_notebook/database/repository.py:181-208](), [commands/__init__.py:28-28](), [api/routers/sources.py:200-219](), [frontend/src/lib/types/api.ts:105-121]()

---

# Page: Domain Model Layer

# Domain Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)

</details>



The Domain Model Layer provides the foundational base classes for all persistent entities in Open Notebook, implementing domain-driven design patterns with Pydantic validation and SurrealDB graph database integration. This layer sits between the application layer (FastAPI endpoints, background workers) and the database layer (repository pattern, SurrealDB).

The layer consists of two primary base classes in `open_notebook/domain/base.py`:
- `ObjectModel`: Regular entities with unique IDs supporting full CRUD operations.
- `RecordModel`: Singleton configuration records with fixed identifiers.

All domain entities inherit from these base classes, gaining standardized persistence, relationship management, and optional vector embedding support.

Sources: [open_notebook/domain/base.py:31-369]()

## Base Class Architecture

The domain layer uses inheritance to provide common functionality across all persistent entities. Two distinct base classes serve different purposes in the system.

### Class Hierarchy Diagram

```mermaid
graph TB
    BaseModel["pydantic.BaseModel"]
    
    ObjectModel["ObjectModel<br/>open_notebook/domain/base.py:32"]
    RecordModel["RecordModel<br/>open_notebook/domain/base.py:231"]
    
    subgraph ObjectModelEntities["ObjectModel Subclasses"]
        Notebook["Notebook<br/>open_notebook/domain/notebook.py:20"]
        Source["Source<br/>open_notebook/domain/source.py:19"]
        Note["Note<br/>open_notebook/domain/note.py:19"]
        ChatSession["ChatSession<br/>open_notebook/domain/chat_session.py:19"]
        SourceInsight["SourceInsight<br/>open_notebook/domain/source_insight.py:19"]
        EpisodeProfile["EpisodeProfile<br/>open_notebook/podcasts/models.py:37"]
        SpeakerProfile["SpeakerProfile<br/>open_notebook/podcasts/models.py:27"]
        PodcastEpisode["PodcastEpisode<br/>open_notebook/podcasts/models.py:48"]
        Model["Model<br/>open_notebook/ai/models.py:21"]
        Credential["Credential<br/>open_notebook/domain/credential.py:28"]
    end
    
    subgraph RecordModelEntities["RecordModel Subclasses"]
        DefaultModels["DefaultModels<br/>open_notebook/ai/models.py:28"]
        ContentSettings["ContentSettings<br/>open_notebook/domain/content_settings.py:19"]
        ProviderConfig["ProviderConfig<br/>open_notebook/domain/provider_config.py:175"]
    end
    
    BaseModel --> ObjectModel
    BaseModel --> RecordModel
    
    ObjectModel --> Notebook
    ObjectModel --> Source
    ObjectModel --> Note
    ObjectModel --> ChatSession
    ObjectModel --> SourceInsight
    ObjectModel --> EpisodeProfile
    ObjectModel --> SpeakerProfile
    ObjectModel --> PodcastEpisode
    ObjectModel --> Model
    ObjectModel --> Credential
    
    RecordModel --> DefaultModels
    RecordModel --> ContentSettings
    RecordModel --> ProviderConfig
```

Sources: [open_notebook/domain/base.py:32-229](), [open_notebook/domain/base.py:231-353](), [open_notebook/domain/notebook.py:20-20](), [open_notebook/domain/source.py:19-19](), [open_notebook/domain/note.py:19-19](), [open_notebook/domain/chat_session.py:19-19](), [open_notebook/domain/source_insight.py:19-19](), [open_notebook/podcasts/models.py:27-50](), [open_notebook/ai/models.py:21-70](), [open_notebook/domain/credential.py:28-28](), [open_notebook/domain/content_settings.py:19-19](), [open_notebook/domain/provider_config.py:175-175]()

## ObjectModel Base Class

`ObjectModel` [open_notebook/domain/base.py:32]() provides the foundation for all regular domain entities. Each instance has a unique ID in the format `table_name:ulid` and supports full CRUD operations and graph relationships.

### Core Fields and Configuration

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `Optional[str]` | Record identifier in format `table_name:ulid` [open_notebook/domain/base.py:33]() |
| `created` | `Optional[datetime]` | Timestamp when record was first created [open_notebook/domain/base.py:36]() |
| `updated` | `Optional[datetime]` | Timestamp of last modification [open_notebook/domain/base.py:37]() |
| `table_name` | `ClassVar[str]` | SurrealDB table name for the entity type [open_notebook/domain/base.py:34]() |
| `nullable_fields` | `ClassVar[set[str]]` | Fields allowed to be `None` in database [open_notebook/domain/base.py:35]() |

### CRUD Operations

#### Creating and Updating Records

The `save()` method handles both creation and updates. It automatically manages timestamps and delegates to repository functions `repo_create()` [open_notebook/database/repository.py:123-142]() or `repo_update()` [open_notebook/database/repository.py:183-195]().

```mermaid
sequenceDiagram
    participant Client
    participant save["ObjectModel.save()"]
    participant prepare["_prepare_save_data()"]
    participant repo_create["repo_create()"]
    participant repo_update["repo_update()"]
    participant SurrealDB
    
    Client->>save: "await entity.save()"
    save->>save: "self.model_validate()"
    save->>prepare: "Filter None values"
    prepare-->>save: "data dict"
    save->>save: "data['updated'] = now()"
    
    alt "self.id is None"
        save->>save: "data['created'] = now()"
        save->>repo_create: "repo_create(table_name, data)"
    else "self.id exists"
        save->>repo_update: "repo_update(table_name, id, data)"
    end
    
    SurrealDB-->>save: "result dict"
    save->>save: "Update instance attributes"
    save-->>Client: "None"
```

Sources: [open_notebook/domain/base.py:154-185](), [open_notebook/database/repository.py:123-195]()

#### Retrieving Records

| Method | Signature | Purpose |
|--------|-----------|---------|
| `get()` | `async def get(cls: Type[T], id: str) -> T` | Fetch single record by ID with polymorphic resolution [open_notebook/domain/base.py:106-137]() |
| `get_all()` | `async def get_all(cls: Type[T], order_by=None) -> List[T]` | Fetch all records of this type with injection-safe ordering [open_notebook/domain/base.py:73-104]() |

The `get()` method extracts the table name from the ID [open_notebook/domain/base.py:111]() and uses `_get_class_by_table_name()` [open_notebook/domain/base.py:139-152]() to find the correct Python subclass to instantiate.

Sources: [open_notebook/domain/base.py:73-137](), [open_notebook/domain/base.py:139-152]()

### Relationship Management

SurrealDB's graph database capabilities are exposed through relationship query wrappers, which create directed edges between records.

```mermaid
graph LR
    Source["source:abc"]
    Notebook["notebook:xyz"]
    Note["note:def"]
    ChatSession["chat_session:ghi"]
    
    Source -- "reference" --> Notebook
    Note -- "artifact" --> Notebook
    ChatSession -- "refers_to" --> Notebook
    
    Note1["Code: await source.relate('reference', notebook_id)"]
    Note2["Code: await note.relate('artifact', notebook_id)"]
    Note3["Code: await chat_session.relate('refers_to', notebook_id)"]
```

These methods call `repo_relate()` [open_notebook/database/repository.py:144-167](), executing a `RELATE` query. Common relationship types include `reference` (source to notebook), `artifact` (note to notebook), and `refers_to` (chat session to notebook).

Sources: [open_notebook/database/repository.py:144-167]()

## RecordModel Base Class

`RecordModel` implements the singleton pattern for configuration records that have a fixed `record_id` (e.g., `"open_notebook:default_models"`).

### Singleton Pattern Implementation

The singleton is enforced in `__new__()`, which checks a class-level cache dictionary.

1.  **Phase 1: Creation**: `cls()` returns the cached instance or creates a new one.
2.  **Phase 2: Database Loading**: `get_instance()` calls `_load_from_db()` to populate the instance from SurrealDB. Note that subclasses may override initialization hooks to always fetch fresh from the database.

Sources: [open_notebook/domain/base.py:231-353]()

## Domain Entity Lifecycle

### ObjectModel Lifecycle (e.g., Notebook)

The `Notebook` entity demonstrates a complex lifecycle including cascade deletions and relationship querying.

```mermaid
flowchart TD
    Init["nb = Notebook(name='Research')<br/>open_notebook/domain/notebook.py:20"]
    Save["await nb.save()<br/>Calls repo_create()"]
    FetchSources["await nb.get_sources()<br/>open_notebook/domain/notebook.py:34"]
    FetchNotes["await nb.get_notes()<br/>open_notebook/domain/notebook.py:52"]
    FetchChatSessions["await nb.get_chat_sessions()<br/>open_notebook/domain/notebook.py:140"]
    PreviewDelete["await nb.get_delete_preview()<br/>open_notebook/domain/notebook.py:165"]
    
    Init --> Save
    Save --> FetchSources
    FetchSources --> FetchNotes
    FetchNotes --> FetchChatSessions
    FetchChatSessions --> PreviewDelete
```

Sources: [open_notebook/domain/notebook.py:20-178]()

### RecordModel Lifecycle (e.g., DefaultModels)

```mermaid
flowchart TD
    Get["dm = await DefaultModels.get_instance()"]
    Load["_load_from_db()<br/>SELECT FROM open_notebook:default_models"]
    Modify["dm.default_chat_model = 'model:xyz'"]
    Persist["await dm.update()<br/>Calls repo_upsert()"]
    
    Get --> Load
    Load --> Modify
    Modify --> Persist
```

Sources: [open_notebook/ai/models.py:28-33](), [open_notebook/domain/base.py:300-348]()

## Key Domain Logic & Patterns

### Polymorphic Fetching
The `ObjectModel.get(id)` method allows the system to fetch any record by ID without knowing its type beforehand. It identifies the correct class via the ID prefix (e.g., `notebook:123` -> `Notebook` class) [open_notebook/domain/base.py:110-120]().

Sources: [open_notebook/domain/base.py:105-129]()

### Fire-and-Forget Processing
Domain entities often trigger background work. For example, `Note.save()` submits background embedding commands after saving, and source workflows submit insight and chunk processing jobs. These use `submit_command()` [open_notebook/domain/notebook.py:8-8]() to avoid blocking the main execution flow.

Sources: [open_notebook/domain/notebook.py:8-8]()

---

# Page: Core Domain Entities

# Core Domain Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2-CORE-CONCEPTS/ai-context-rag.md](docs/2-CORE-CONCEPTS/ai-context-rag.md)
- [docs/2-CORE-CONCEPTS/chat-vs-transformations.md](docs/2-CORE-CONCEPTS/chat-vs-transformations.md)
- [docs/2-CORE-CONCEPTS/index.md](docs/2-CORE-CONCEPTS/index.md)
- [docs/2-CORE-CONCEPTS/notebooks-sources-notes.md](docs/2-CORE-CONCEPTS/notebooks-sources-notes.md)
- [docs/3-USER-GUIDE/chat-effectively.md](docs/3-USER-GUIDE/chat-effectively.md)
- [docs/3-USER-GUIDE/citations.md](docs/3-USER-GUIDE/citations.md)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)

</details>



This page details the core domain entities in Open Notebook: `Notebook`, `Source`, `Note`, `ChatSession`, `SourceInsight`, and configuration entities such as `Transformation` and `Credential`. These classes inherit from `ObjectModel` [open_notebook/domain/base.py:32]() and represent the primary business objects in the system. Each entity corresponds directly to a SurrealDB table and provides methods for database queries, relationship management, and domain-specific behaviors.

---

## Entity Overview

Open Notebook's domain model consists of entities organized into three functional categories:

1. **Container Entities**: `Notebook` acts as the top-level organizational container.
2. **Content Entities**: `Source` (ingested external data), `Note` (user or AI-authored text), and `SourceInsight` (AI-extracted metadata).
3. **Supporting & Configuration Entities**: `ChatSession` (conversation history), `Credential` (encrypted AI provider keys), and `Transformation` (reusable prompt templates).

### Domain Entity Class Hierarchy

The following diagram illustrates the inheritance structure and key methods binding domain classes to the underlying data layer.

```mermaid
graph TB
    subgraph "Base Layer"
        ObjectModel["ObjectModel"]
    end

    subgraph "Domain Entities"
        Notebook["Notebook<br/>table: 'notebook'"]
        Source["Source<br/>table: 'source'"]
        Note["Note<br/>table: 'note'"]
        ChatSession["ChatSession<br/>table: 'chat_session'"]
        SourceInsight["SourceInsight<br/>table: 'source_insight'"]
        Transformation["Transformation<br/>table: 'transformation'"]
        Credential["Credential<br/>table: 'credential'"]
    end

    ObjectModel -.->|"inherits"| Notebook
    ObjectModel -.->|"inherits"| Source
    ObjectModel -.->|"inherits"| Note
    ObjectModel -.->|"inherits"| ChatSession
    ObjectModel -.->|"inherits"| SourceInsight
    ObjectModel -.->|"inherits"| Transformation
    ObjectModel -.->|"inherits"| Credential

    Notebook -->|"get_sources()"| Source
    Notebook -->|"get_notes()"| Note
    Notebook -->|"get_chat_sessions()"| ChatSession
    
    Source -->|"add_insight()"| SourceInsight
```

Sources: [open_notebook/domain/notebook.py:20-22](), [open_notebook/domain/base.py:32-33]()

---

## Container Entity: Notebook

The `Notebook` class manages collections of sources, notes, and chat sessions. It implements business rules for name validation, cascade deletion previews, and long-form context assembly.

### Notebook Relationship Methods

* **`get_sources(include_full_text: bool)`**: Queries sources connected via the `reference` edge using `repo_query`. Omits `full_text` by default unless explicitly requested. [open_notebook/domain/notebook.py:34-46]()
* **`get_notes(include_content: bool)`**: Fetches connected notes via the `artifact` edge, stripping embeddings and optional content fields for lightweight listing. [open_notebook/domain/notebook.py:52-68]()
* **`get_context()`**: Assembles a comprehensive context string combining full source texts, notes, and associated `SourceInsight` items for LLM workflows and podcast generation. [open_notebook/domain/notebook.py:74-138]()
* **`get_chat_sessions()`**: Retrieves associated chat sessions linked through the `refers_to` edge. [open_notebook/domain/notebook.py:140-163]()

Sources: [open_notebook/domain/notebook.py:20-163]()

---

## Content Entities

### Source Entity

Represents external research materials such as documents, URLs, or audio files. Processing status is tracked via background worker commands.

| Method | Description |
|--------|-------------|
| `get_status()` | Retrieves job execution status from the linked background command record. |
| `vectorize()` | Submits an asynchronous `embed_source` job to the background worker. |
| `add_insight()` | Generates an AI insight and establishes a graph relationship to the source. |
| `delete()` | Cleans up database records and unlinks associated local files stored under `Asset.file_path`. |

Sources: [open_notebook/domain/notebook.py:295-472]()

### Note Entity

Represents user or AI-generated markdown notes. Unlike sources, notes automatically trigger background vectorization (`embed_note`) when saved with active content.

* **`save()`**: Extends `ObjectModel.save()` to submit note embedding tasks to the worker queue. [open_notebook/domain/base.py:154-171]()
* **`add_to_notebook()`**: Relates a note to a target notebook via the `artifact` edge.

Sources: [open_notebook/domain/base.py:154-171]()

### SourceInsight Entity

Stores structured AI-extracted metadata derived from a `Source`. 

* **Timestamps**: Managed via SurrealDB schema definitions, ensuring `created` and `updated` tracking on all insight records.
* **`save_as_note()`**: Converts an insight into an independent `Note` and links it to a designated `Notebook`.

Sources: [open_notebook/domain/notebook.py:474-487]()

---

## Configuration & Infrastructure Entities

### Credential Entity

Manages encrypted authentication tokens and provider configurations for external AI services.

* **Encryption**: Sensitive fields like `api_key` are encrypted/decrypted transparently via `open_notebook.utils.encryption` during database transactions.
* **Provider Config**: Stores flexible JSON dictionaries (e.g., Ollama context windows) without rigid schema migrations.

Sources: [open_notebook/domain/credential.py:29-172]()

### Transformation Entity

Defines reusable prompt templates and parameters applied to source content during ingestion or post-processing.

Sources: [api/models.py:112-154]()

---

## Natural Language Space to Code Entity Space

The following mapping connects high-level user interface concepts to their corresponding backend classes and SurrealDB graph edges.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UI_Notebook["Research Notebook"]
        UI_File["Uploaded PDF/URL"]
        UI_Note["User Note"]
        UI_Insight["AI-Generated Insight"]
        UI_Chat["Conversation History"]
        UI_Cred["AI Provider Key"]
    end

    subgraph "CodeEntitySpace"
        NotebookClass["Notebook<br/>(open_notebook/domain/notebook.py)"]
        SourceClass["Source<br/>(open_notebook/domain/notebook.py)"]
        NoteClass["Note<br/>(open_notebook/domain/notebook.py)"]
        SourceInsightClass["SourceInsight<br/>(open_notebook/domain/notebook.py)"]
        ChatSessionClass["ChatSession<br/>(open_notebook/domain/notebook.py)"]
        CredClass["Credential<br/>(open_notebook/domain/credential.py)"]
        
        RefEdge["reference edge"]
        ArtEdge["artifact edge"]
        InsightEdge["insight_of edge"]
        RefersToEdge["refers_to edge"]
    end

    UI_Notebook --- NotebookClass
    UI_File --- SourceClass
    UI_Note --- NoteClass
    UI_Insight --- SourceInsightClass
    UI_Chat --- ChatSessionClass
    UI_Cred --- CredClass

    SourceClass -- RefEdge --> NotebookClass
    NoteClass -- ArtEdge --> NotebookClass
    SourceInsightClass -- InsightEdge --> SourceClass
    ChatSessionClass -- RefersToEdge --> NotebookClass
```

Sources: [open_notebook/domain/notebook.py:20-163](), [open_notebook/domain/credential.py:29-172]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/5-CONFIGURATION/database.md](docs/5-CONFIGURATION/database.md)
- [open_notebook/database/async_migrate.py](open_notebook/database/async_migrate.py)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/migrations/10.surrealql](open_notebook/database/migrations/10.surrealql)
- [open_notebook/database/migrations/10_down.surrealql](open_notebook/database/migrations/10_down.surrealql)
- [open_notebook/database/migrations/25.surrealql](open_notebook/database/migrations/25.surrealql)
- [open_notebook/database/migrations/25_down.surrealql](open_notebook/database/migrations/25_down.surrealql)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)
- [tests/test_text_search_parent.py](tests/test_text_search_parent.py)

</details>



This document describes the database abstraction layer that interfaces with SurrealDB, including connection management, the repository pattern, CRUD operations, RecordID handling, and the migration system.

## Purpose and Scope

The Database Layer provides a consistent, async-first interface for all database operations in Open Notebook. It abstracts SurrealDB-specific details behind a repository pattern, handles connection lifecycle, manages RecordID serialization, and provides a robust migration system. All database access throughout the application flows through this layer.

**Key Responsibilities:**
- Establish and manage WebSocket connections to SurrealDB via `AsyncSurreal` [open_notebook/database/repository.py:87-101]().
- Provide CRUD operations via repository functions like `repo_create` and `repo_update` [open_notebook/database/repository.py:123-190]().
- Parse and serialize `RecordID` objects recursively [open_notebook/database/repository.py:69-77]().
- Execute SurrealQL queries with variable binding via `repo_query` [open_notebook/database/repository.py:103-121]().
- Manage database schema migrations through a versioned SQL system [open_notebook/database/async_migrate.py:1-124]().

Sources: [open_notebook/database/repository.py:1-190](), [open_notebook/database/async_migrate.py:1-124]()

---

## Database Connection Architecture

### Connection Configuration

The database layer supports flexible configuration via environment variables with backward compatibility for legacy deployment patterns.

**Configuration Priority:**
1. `SURREAL_URL` - Full WebSocket URL (e.g., `ws://surrealdb:8000/rpc`) [open_notebook/database/repository.py:40-44]().
2. `SURREAL_ADDRESS` + `SURREAL_PORT` - Legacy format (fallback) [open_notebook/database/repository.py:47-51]().

**Authentication and Namespace:**
- `SURREAL_USER` - Database username [open_notebook/database/repository.py:92]().
- `SURREAL_PASSWORD` or `SURREAL_PASS` - Database password (defaults to "root") [open_notebook/database/repository.py:54-57]().
- `SURREAL_NAMESPACE` - Database namespace (defaults to "open_notebook") [open_notebook/database/repository.py:59-62]().
- `SURREAL_DATABASE` - Database name (defaults to "open_notebook") [open_notebook/database/repository.py:64-67]().

Sources: [open_notebook/database/repository.py:35-67](), [open_notebook/database/repository.py:87-96]()

### Connection Management Diagram

This diagram bridges Natural Language configuration concepts to Code Entity Space by mapping settings functions (`get_database_url`, `get_database_password`, etc.) and database connection classes (`AsyncSurreal`, `db_connection`) to repository operations.

```mermaid
graph TB
    subgraph "Natural Language & Configuration Space"
        ENV["EnvironmentVariables"]
        get_database_url["get_database_url()"]
        get_database_password["get_database_password()"]
        get_database_namespace["get_database_namespace()"]
        get_database_name["get_database_name()"]
        
        ENV --> get_database_url
        ENV --> get_database_password
        ENV --> get_database_namespace
        ENV --> get_database_name
    end
    
    subgraph "Code Entity Space: Connection Manager"
        db_connection["db_connection()"]
        AsyncSurreal["AsyncSurreal"]
        signin["signin()"]
        use["use()"]
        
        db_connection --> AsyncSurreal
        AsyncSurreal --> signin
        signin --> use
    end
    
    subgraph "Code Entity Space: Repository Operations"
        repo_query["repo_query()"]
        repo_create["repo_create()"]
        repo_update["repo_update()"]
        repo_upsert["repo_upsert()"]
        repo_relate["repo_relate()"]
        
        repo_query --> db_connection
        repo_create --> db_connection
        repo_update --> db_connection
        repo_upsert --> db_connection
        repo_relate --> db_connection
    end
    
    get_database_url --> db_connection
    get_database_password --> db_connection
    get_database_namespace --> db_connection
    get_database_name --> db_connection
    
    use --> |"yield db"| repo_query
```

Sources: [open_notebook/database/repository.py:35-101]()

### Connection Context Manager

The `db_connection()` context manager ensures proper lifecycle management by opening a connection and closing it in a `finally` block [open_notebook/database/repository.py:87-101]().

**Connection Lifecycle:**
1. Create `AsyncSurreal` client with WebSocket URL [open_notebook/database/repository.py:89]().
2. Authenticate using `signin()` with credentials from environment [open_notebook/database/repository.py:90-95]().
3. Select namespace and database using `use()` [open_notebook/database/repository.py:96]().
4. Yield connection to caller [open_notebook/database/repository.py:97-98]().
5. Ensure cleanup via `await db.close()` [open_notebook/database/repository.py:100]().

Sources: [open_notebook/database/repository.py:87-101]()

---

## RecordID Handling

SurrealDB uses a native `RecordID` type for primary keys (format: `table:id`). The database layer provides utilities for converting between `RecordID` objects and strings.

### RecordID Type Diagram

This diagram bridges the conceptual ID string representation to native `RecordID` classes and code entities like `parse_record_ids` and `ensure_record_id`.

```mermaid
graph LR
    subgraph "Natural Language & API Space"
        String_ID["StringID<br/>'notebook:abc123'"]
    end
    
    subgraph "Code Entity Space: Parsing Logic"
        parse_record_ids["parse_record_ids(obj)"]
        ensure_record_id["ensure_record_id(value)"]
        RecordID_Obj["RecordID"]
    end
    
    subgraph "Database Space"
        SurrealDB[("SurrealDB<br/>NativeDatabase")]
    end
    
    SurrealDB --> |"QueryResult"| parse_record_ids
    parse_record_ids --> String_ID
    
    String_ID --> ensure_record_id
    ensure_record_id --> RecordID_Obj
    RecordID_Obj --> |"QueryParameters"| SurrealDB
```

Sources: [open_notebook/database/repository.py:69-85]()

### Parsing Functions

**`parse_record_ids(obj)` - Recursive RecordID → String Conversion**

Used when reading from the database to convert all `RecordID` objects (including those nested in dicts or lists) to strings [open_notebook/database/repository.py:69-77]().

**`ensure_record_id(value)` - String → RecordID Conversion**

Used when writing to the database or performing deletions to ensure proper `RecordID` type enforcement [open_notebook/database/repository.py:80-85]().

Sources: [open_notebook/database/repository.py:69-85]()

---

## Repository Operations

The repository pattern provides a consistent interface for all database operations, abstracting SurrealQL syntax.

### CRUD Operations Overview

| Operation | Function | Purpose | Timestamp Management |
|-----------|----------|---------|---------------------|
| **Create** | `repo_create()` | Insert new record; auto-removes `id` if passed | Sets `created` and `updated` [open_notebook/database/repository.py:123-128]() |
| **Read** | `repo_query()` | Execute arbitrary SurrealQL with variables | N/A [open_notebook/database/repository.py:103-121]() |
| **Update** | `repo_update()` | Update existing record by ID | Updates `updated` field [open_notebook/database/repository.py:183-190]() |
| **Upsert** | `repo_upsert()` | MERGE operation for create-or-update | Optional `updated` timestamp [open_notebook/database/repository.py:170-181]() |
| **Relate** | `repo_relate()` | Create graph relationship edge | No automatic timestamps [open_notebook/database/repository.py:144-167]() |

Sources: [open_notebook/database/repository.py:103-190]()

### Create and Update Logic

- **`repo_create`**: Automatically sets `created` and `updated` timestamps using `datetime.now(timezone.utc)` [open_notebook/database/repository.py:127-128]().
- **`repo_update`**: Automatically updates the `updated` timestamp and handles `RecordID` parsing for the target ID [open_notebook/database/repository.py:183-190](). It uses `UPDATE ... MERGE` syntax.

Sources: [open_notebook/database/repository.py:123-142](), [open_notebook/database/repository.py:183-190]()

---

## Migration System

The migration system manages database schema evolution using versioned `.surrealql` files.

### Migration Architecture Diagram

This diagram displays how the `AsyncMigrationManager` sequences migrations from disk via `AsyncMigration` and `AsyncMigrationRunner`.

```mermaid
graph TB
    subgraph "Migration Files Space"
        SQL_UP["1.surrealql to 25.surrealql"]
        SQL_DOWN["1_down.surrealql to 25_down.surrealql"]
    end
    
    subgraph "Code Entity Space: Migration Components"
        AsyncMigrationManager["AsyncMigrationManager"]
        AsyncMigrationRunner["AsyncMigrationRunner"]
        AsyncMigration["AsyncMigration"]
    end
    
    SQL_UP --> AsyncMigration
    SQL_DOWN --> AsyncMigration
    AsyncMigration --> AsyncMigrationRunner
    AsyncMigrationRunner --> AsyncMigrationManager
```

Sources: [open_notebook/database/async_migrate.py:13-124]()

### Migration Components

- **`AsyncMigration`**: Loads SQL from files and executes it via `db_connection()` [open_notebook/database/async_migrate.py:13-50]().
- **`AsyncMigrationRunner`**: Manages the sequence of migrations, comparing the current database version against available migration files [open_notebook/database/async_migrate.py:52-90]().
- **`AsyncMigrationManager`**: Hard-codes the list of 25 migrations (including index creation, field type overwrites, and text search adjustments such as migration 25) [open_notebook/database/async_migrate.py:91-124](), [open_notebook/database/migrations/25.surrealql:1-79]().

Sources: [open_notebook/database/async_migrate.py:13-124](), [open_notebook/database/migrations/25.surrealql:1-79]()

---

# Page: Background Worker System

# Background Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/__init__.py](commands/__init__.py)
- [commands/embedding_commands.py](commands/embedding_commands.py)
- [commands/source_commands.py](commands/source_commands.py)
- [docs/7-DEVELOPMENT/credentials.md](docs/7-DEVELOPMENT/credentials.md)
- [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)
- [docs/7-DEVELOPMENT/decisions/README.md](docs/7-DEVELOPMENT/decisions/README.md)
- [open_notebook/utils/proxy.py](open_notebook/utils/proxy.py)
- [tests/test_background_retry_visibility.py](tests/test_background_retry_visibility.py)
- [tests/test_embed_source_partial_cleanup.py](tests/test_embed_source_partial_cleanup.py)
- [tests/test_proxy.py](tests/test_proxy.py)
- [tests/test_source_deleted_before_processing.py](tests/test_source_deleted_before_processing.py)

</details>



## Purpose and Scope

The Background Worker System provides asynchronous task processing for long-running operations in Open Notebook. Built on the `surreal-commands` library, it enables the API to respond quickly by offloading computationally intensive work—such as content processing, embedding generation, AI transformations, and podcast creation—to a background worker process [CHANGELOG.md:27](). Commands are stored in SurrealDB and processed with configurable retry strategies [commands/source_commands.py:47-62]().

For information about the domain models that interact with this system, see [Core Domain Entities](3.3). For database operations used by commands, see [Database Layer](3.4). For the AI workflows orchestrated by commands, see [LangGraph Workflows](5).

Sources: [CHANGELOG.md:27](), [commands/source_commands.py:47-62]()

## System Architecture

The worker system consists of three layers: command submission (synchronous), job queue storage (SurrealDB), and command execution (asynchronous worker process).

### Worker Process in Deployment

The `surreal-commands-worker` process is managed by `supervisord` in the Docker container, ensuring it starts and restarts correctly alongside the API and frontend [CHANGELOG.md:16](). The worker imports the `commands` module, which registers all available commands. A critical step during initialization is `ensure_internal_no_proxy()` [commands/__init__.py:7-9](), which prevents the SurrealDB websocket connection from being routed through an external HTTP proxy, a common issue in containerized environments [open_notebook/utils/proxy.py:1-17]().

```mermaid
graph TB
    subgraph "DockerContainer"
        Supervisord["supervisord<br/>(Process Manager)"]
        
        API["program:api<br/>uvicorn api.main:app<br/>priority=10"]
        Worker["program:worker<br/>surreal-commands-worker<br/>--import-modules commands<br/>priority=20"]
        Frontend["program:frontend<br/>node server.js<br/>priority=30"]
        
        Supervisord --> API
        Supervisord --> Worker
        Supervisord --> Frontend
    end
    
    subgraph "SurrealDB"
        CommandTable["command table<br/>(job queue)"]
    end
    
    subgraph "commands/__init__.py"
        ProxyConfig["ensure_internal_no_proxy()"]
        EmbeddingCmds["commands/embedding_commands.py"]
        PodcastCmds["commands/podcast_commands.py"]
        SourceCmds["commands/source_commands.py"]
    end
    
    API -->|"submit_command()"| CommandTable
    Worker -->|"fetch & execute"| CommandTable
    Worker -->|"imports"| commands_init_py[commands/__init__.py]
    commands_init_py --> ProxyConfig
    commands_init_py --> EmbeddingCmds
    commands_init_py --> PodcastCmds
    commands_init_py --> SourceCmds
```

Sources: [CHANGELOG.md:16](), [commands/source_commands.py:47-62](), [commands/embedding_commands.py:14-15](), [commands/__init__.py:7-9](), [open_notebook/utils/proxy.py:1-17]()

### Command Submission Flow

The API layer submits commands to the queue using the `submit_command` utility [commands/embedding_commands.py:14-15](). This function inserts a record into the SurrealDB `command` table, which the worker then polls and processes.

```mermaid
sequenceDiagram
    participant API as "API Endpoint (e.g., /sources)"
    participant Submit as "surreal_commands.submit_command()"
    participant DB as "SurrealDB (command table)"
    participant Worker as "surreal-commands-worker"
    participant Handler as "@command Handler (commands/)"
    
    API->>Submit: submit_command("open_notebook", "process_source", input_data)
    Submit->>DB: INSERT command record (status="pending", input_data)
    Submit-->>API: command_id (synchronous return)
    
    Note over Worker: Polling loop
    Worker->>DB: SELECT pending commands
    DB-->>Worker: [command record]
    Worker->>Handler: process_source_command(input_data)
    Handler->>Handler: Process task (e.g., source_graph.ainvoke)
    Handler-->>Worker: SourceProcessingOutput (success/failure, results)
    Worker->>DB: UPDATE command (status="completed" or "failed", output_data)
```

Sources: [commands/source_commands.py:44-66](), [commands/embedding_commands.py:14-15]()

## Command Types

Open Notebook defines commands across three primary modules: `source_commands`, `embedding_commands`, and `podcast_commands` [commands/__init__.py:11-18]().

### Source Processing Commands

| Command | Purpose | Retry Strategy | Usage |
|---------|---------|----------------|-------|
| `process_source` | Execute `source_graph` workflow [commands/source_commands.py:64-69]() | 15 attempts, exp jitter 1-120s [commands/source_commands.py:47-51]() | Initial source ingestion, content extraction, chunking, and optional embedding. |
| `run_transformation` | Apply transformation to source | 5 attempts, exp jitter 1-60s | Generate new insights from a source using a defined transformation. |

Sources: [commands/source_commands.py:47-69](), [commands/__init__.py:18]()

### Embedding Commands

| Command | Purpose | Retry Strategy | Usage |
|---------|---------|----------------|-------|
| `embed_source` | Chunk & embed source `full_text` | 5 attempts, exp jitter 1-60s [commands/embedding_commands.py:31-36]() | Creates multiple embedding records for a source's content. |
| `embed_note` | Embed note content via `_embed_markdown_record` [commands/embedding_commands.py:107-143]() | 5 attempts, exp jitter 1-60s [commands/embedding_commands.py:31-36]() | Stores a single embedding in the `note.embedding` field. |
| `embed_insight` | Embed insight content via `_embed_markdown_record` [commands/embedding_commands.py:107-143]() | 5 attempts, exp jitter 1-60s [commands/embedding_commands.py:31-36]() | Stores a single embedding in the `insight.embedding` field. |
| `create_insight` | Create insight record & submit embed | 5 attempts, exp jitter 1-60s [commands/embedding_commands.py:31-36]() | Called by transformation workflow to persist a new insight and trigger its embedding. |
| `rebuild_embeddings` | Submit embed commands for all items [commands/embedding_commands.py:145-160]() | No retry (coordinator) | A meta-command that queries for existing sources, notes, and insights and submits individual embed commands. |

Sources: [commands/embedding_commands.py:31-42](), [commands/embedding_commands.py:107-160](), [commands/__init__.py:11-16]()

### Podcast Commands

| Command | Purpose | Retry Strategy | Usage |
|---------|---------|----------------|-------|
| `generate_podcast` | Creates audio/transcript via `podcast-creator` [commands/podcast_commands.py:17]() | 1 attempt (No retry) | Generates a multi-speaker podcast episode based on an episode profile and associated content. |

Sources: [commands/podcast_commands.py:17]()

## Command Definition Pattern

Commands are defined using the `@command` decorator with Pydantic `CommandInput`/`CommandOutput` subclasses and robust retry configurations [commands/source_commands.py:44-63]().

### Command Handler Structure

```mermaid
graph LR
    subgraph "Command Definition"
        Input["SourceProcessingInput<br/>(CommandInput subclass)"]
        Output["SourceProcessingOutput<br/>(CommandOutput subclass)"]
        Decorator["@command(<br/>'process_source',<br/>app='open_notebook',<br/>retry={...})"]
        Handler["async def process_source_command(<br/>input_data: SourceProcessingInput<br/>) -> SourceProcessingOutput"]
    end
    
    Decorator --> Handler
    Input --> Handler
    Handler --> Output
```

Sources: [commands/source_commands.py:27-66]()

### Retry Configuration

Each command defines retry behavior in the `@command` decorator [commands/source_commands.py:44-63]() or shared config maps (`EMBED_RETRY_CONFIG`) [commands/embedding_commands.py:31-42](). The system uses a **blocklist approach** via `stop_on` to define permanent failures (e.g., `ValueError`, `ConfigurationError`, `NotFoundError`), which should not be retried [commands/source_commands.py:52-59]().

```python
EMBED_RETRY_CONFIG = {
    "max_attempts": 5,
    "wait_strategy": "exponential_jitter",
    "wait_min": 1,
    "wait_max": 60,
    "stop_on": [
        ValueError,
        ConfigurationError,
        ContextLengthExceededError,
    ],  # Don't retry validation/config errors
    "retry_log_level": "warning",
}
```

Sources: [commands/embedding_commands.py:31-42](), [commands/source_commands.py:44-63]()

## Command Lifecycle & Error Handling

### Execution Flow and ADR-013 Error Contracts

The worker distinguishes between permanent errors (such as `ValueError` or a missing record `NotFoundError` governed by ADR-013) which result in a `success=False` outcome or immediate failure without retries, and transient errors (like database connection issues or transaction conflicts) which trigger the retry mechanism [commands/embedding_commands.py:77-104](). Under ADR-013, `ObjectModel.get()` raises `NotFoundError` *only* for missing records, preventing database transaction conflicts from being misclassified as missing items and avoiding worker queue starvation [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:9-14]().

```mermaid
stateDiagram-v2
    [*] --> Pending: submit_command()
    
    Pending --> Running: Worker picks up command
    
    Running --> Success: Command handler returns CommandOutput(success=True)
    Running --> PermanentFailure: Command handler raises ValueError / NotFoundError (stop_on)
    Running --> TransientFailure: Command handler raises DatabaseOperationError / ConnectionError
    
    TransientFailure --> Retry: attempt < max_attempts
    TransientFailure --> Exhausted: attempt == max_attempts
    
    Retry --> Running: Wait with exponential jitter
    
    Success --> Completed: Update command status in DB
    PermanentFailure --> Failed: Update command status in DB (no retry)
    Exhausted --> Failed: Update command status in DB
```

Sources: [commands/embedding_commands.py:77-104](), [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:1-30]()

## Content-Aware Processing & Batch Management

### Embedding Helper Architecture

Embedding tasks utilize shared helper modules like `_embed_record` and `_embed_markdown_record` in `commands/embedding_commands.py` to encapsulate timing, logging, validation, and database UPSERT routines [commands/embedding_commands.py:52-143](). Furthermore, batched database inserts (such as `repo_insert` writing chunks in batches) implement partial-cleanup safeguards to prevent leaving orphaned records behind if a downstream websocket failure occurs midway [tests/test_embed_source_partial_cleanup.py:1-7]().

```mermaid
graph TD
    Sub["_embed_markdown_record()"]
    Load["loader(record_id) -> record"]
    Check{"record.content empty?"}
    Gen["generate_embedding(record.content, ...)"]
    Upsert["repo_query('UPDATE ... SET embedding = $embedding')"]
    
    Sub --> Load
    Load --> Check
    Check -- "Yes" --> Err[Raise ValueError]
    Check -- "No" --> Gen
    Gen --> Upsert
```

Sources: [commands/embedding_commands.py:107-143](), [tests/test_embed_source_partial_cleanup.py:1-7]()

## Troubleshooting & Status Tracking

### Command Status Tracking

The `Source` model tracks its processing status via the `command` field, which stores the `RecordID` of the associated `surreal-commands` job [commands/source_commands.py:110-115](). This allows the UI to monitor progress, display status updates, and surface failure messages.

### Transaction Conflicts

The `process_source_command` is configured with a high `max_attempts=15` and an exponential jitter wait strategy (up to 120 seconds) [commands/source_commands.py:47-51](). This aggressive retry mechanism handles transient SurrealDB v2 transaction conflicts during high concurrency, ensuring that source processing eventually succeeds under load [commands/source_commands.py:48]().

Sources: [commands/source_commands.py:47-51](), [commands/source_commands.py:110-115]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/exceptions.py](open_notebook/exceptions.py)
- [open_notebook/utils/error_classifier.py](open_notebook/utils/error_classifier.py)
- [tests/test_context_length_no_retry.py](tests/test_context_length_no_retry.py)
- [tests/test_source_create_array_limits.py](tests/test_source_create_array_limits.py)
- [tests/test_transformation_output.py](tests/test_transformation_output.py)
- [tests/test_transformations_api.py](tests/test_transformations_api.py)
- [tests/test_typed_exceptions_reach_handlers.py](tests/test_typed_exceptions_reach_handlers.py)
- [tests/test_upload_toctou_race.py](tests/test_upload_toctou_race.py)
- [tests/test_upload_type_mitigations.py](tests/test_upload_type_mitigations.py)

</details>



## Purpose and Scope

This document covers the custom exception hierarchy, error classification, and error handling patterns implemented across Open Notebook. The system ensures robust error propagation from domain and database layers through AI provider integrations and API routers up to the Next.js frontend. For domain models, see section 3.2 (Domain Model Layer) and section 3.3 (Core Domain Entities). For database error patterns, see section 3.4 (Database Layer).

## Exception Hierarchy

Open Notebook defines a centralized exception hierarchy rooted at `OpenNotebookError`. All custom application errors inherit from this base class, enabling targeted exception handling across backend services.

Title: OpenNotebookError Hierarchy
```mermaid
graph TD
    Exception["Exception"]
    OpenNotebookError["OpenNotebookError"]
    
    DatabaseOperationError["DatabaseOperationError"]
    UnsupportedTypeException["UnsupportedTypeException"]
    InvalidInputError["InvalidInputError"]
    NotFoundError["NotFoundError"]
    AuthenticationError["AuthenticationError"]
    ConfigurationError["ConfigurationError"]
    ExternalServiceError["ExternalServiceError"]
    IncompleteGenerationError["IncompleteGenerationError"]
    ContextLengthExceededError["ContextLengthExceededError"]
    RateLimitError["RateLimitError"]
    FileOperationError["FileOperationError"]
    NetworkError["NetworkError"]
    NoTranscriptFound["NoTranscriptFound"]
    
    Exception --> OpenNotebookError
    OpenNotebookError --> DatabaseOperationError
    OpenNotebookError --> UnsupportedTypeException
    OpenNotebookError --> InvalidInputError
    OpenNotebookError --> NotFoundError
    OpenNotebookError --> AuthenticationError
    OpenNotebookError --> ConfigurationError
    OpenNotebookError --> ExternalServiceError
    OpenNotebookError --> RateLimitError
    OpenNotebookError --> FileOperationError
    OpenNotebookError --> NetworkError
    OpenNotebookError --> NoTranscriptFound
    ExternalServiceError --> IncompleteGenerationError
    ExternalServiceError --> ContextLengthExceededError
```

Sources: [open_notebook/exceptions.py:1-83]()

## Core Exception Classes

The custom exception classes defined in `open_notebook/exceptions.py` map specific failure domains to structured error types:

| Exception Class | Parent Class | Purpose / Trigger |
| :--- | :--- | :--- |
| `DatabaseOperationError` | `OpenNotebookError` | Raised when SurrealDB queries or repository operations fail [open_notebook/exceptions.py:7-10](). |
| `UnsupportedTypeException` | `OpenNotebookError` | Raised when an unsupported file or content type is encountered [open_notebook/exceptions.py:13-16](). |
| `InvalidInputError` | `OpenNotebookError` | Raised when invalid input data or malformed payloads are provided [open_notebook/exceptions.py:19-22](). |
| `NotFoundError` | `OpenNotebookError` | Raised when a requested resource or record ID does not exist [open_notebook/exceptions.py:25-28](). |
| `AuthenticationError` | `OpenNotebookError` | Raised when API key or token verification fails [open_notebook/exceptions.py:31-34](). |
| `ConfigurationError` | `OpenNotebookError` | Raised when required system settings or model configurations are missing [open_notebook/exceptions.py:37-40](). |
| `ExternalServiceError` | `OpenNotebookError` | Base wrapper for third-party AI provider failures [open_notebook/exceptions.py:43-46](). |
| `IncompleteGenerationError` | `ExternalServiceError` | Raised when an LLM returns truncated or empty output; excluded from automatic retries [open_notebook/exceptions.py:49-52](). |
| `ContextLengthExceededError` | `ExternalServiceError` | Raised when content exceeds the target model's context window; prevents redundant retries of oversized payloads [open_notebook/exceptions.py:55-59](). |
| `RateLimitError` | `OpenNotebookError` | Raised when provider rate limits are hit [open_notebook/exceptions.py:62-65](). |
| `FileOperationError` | `OpenNotebookError` | Raised when local file system reads/writes fail [open_notebook/exceptions.py:68-71](). |
| `NetworkError` | `OpenNotebookError` | Raised on connection drops or timeouts when contacting external services [open_notebook/exceptions.py:74-77](). |
| `NoTranscriptFound` | `OpenNotebookError` | Raised when video transcript extraction yields no results [open_notebook/exceptions.py:80-83](). |

Sources: [open_notebook/exceptions.py:1-83]()

## AI Provider Error Classification

Raw exceptions originating from LLM providers, LangChain, or Esperanto are intercepted and normalized by `classify_error()` in `open_notebook/utils/error_classifier.py`. 

Title: AI Provider Error Classification Pipeline
```mermaid
graph TD
    A["BaseException from LLM/Esperanto"] --> B["classify_error(exception: BaseException)"]
    B --> C["_CLASSIFICATION_RULES matching loop"]
    C -- "Matches keyword rules" --> D["Map to OpenNotebookError Subclass"]
    C -- "No matching rule" --> E["Log warning and fallback to ExternalServiceError"]
    D --> F["Return (exception_class, user_message)"]
    E --> F
```

Sources: [open_notebook/utils/error_classifier.py:1-124]()

The classification engine evaluates exception message strings against `_CLASSIFICATION_RULES` using keyword matching:
*   **Authentication**: Keywords like `unauthorized`, `invalid_api_key`, `401` map to `AuthenticationError` [open_notebook/utils/error_classifier.py:23-27]().
*   **Rate Limits**: Keywords like `rate_limit`, `429`, `quota exceeded` map to `RateLimitError` [open_notebook/utils/error_classifier.py:29-33]().
*   **Network & Timeouts**: Connection errors map to `NetworkError` [open_notebook/utils/error_classifier.py:47-56](), and read timeouts map to `NetworkError` with guidance on `ESPERANTO_LLM_TIMEOUT` [open_notebook/utils/error_classifier.py:60-64]().
*   **Context Length**: Keywords like `context_length_exceeded`, `token limit` map to `ContextLengthExceededError` [open_notebook/utils/error_classifier.py:67-76]().

Sources: [open_notebook/utils/error_classifier.py:20-96]()

## API Exception Handlers and Error Propagation

Routers in `api/routers/` allow typed domain exceptions (such as `ConfigurationError`, `NotFoundError`, `UnsupportedTypeException`) to propagate cleanly to global exception handlers in `api/main.py`. Untyped runtime exceptions are caught by router fallback blocks and sanitized to prevent internal detail leaks.

Title: Natural Language Space to Code Entity Space Error Translation
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["User sees 'Authentication Failed'"]
        NL2["User sees 'Resource Not Found'"]
        NL3["User sees sanitized 500 error"]
    end

    subgraph "CodeEntitySpace"
        E1["AuthenticationError in open_notebook/exceptions.py"] --> H1["Global Handler in api/main.py"]
        E2["NotFoundError in open_notebook/exceptions.py"] --> H2["Global Handler in api/main.py"]
        E3["RuntimeError in api/routers/sources.py"] --> H3["Generic fallback in api/main.py"]
    end

    H1 --> NL1
    H2 --> NL2
    H3 --> NL3
```

Sources: [tests/test_typed_exceptions_reach_handlers.py:1-209](), [api/main.py:1-291]()

## Frontend Error Translation and i18n

The Next.js frontend maps incoming API error strings to localized translation keys using `ERROR_MAP` in `frontend/src/lib/utils/error-handler.ts`.

Title: Frontend Error Translation Pipeline
```mermaid
graph TD
    A["API Error Response String"] --> B["getApiErrorKey(error: unknown)"]
    B --> C["Check ERROR_MAP exact match"]
    C -- "Match found" --> D["Return i18n translation key"]
    C -- "No match" --> E["Check startsWith partial match rules"]
    E --> F["Return dynamic or fallback key"]
    D --> G["i18next translation lookup"]
    F --> G
    G --> H["Rendered UI Error Message"]
```

Sources: [frontend/src/lib/utils/error-handler.ts:1-93]()

---

# Page: Security & Credential Encryption

# Security & Credential Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/CLAUDE.md](api/CLAUDE.md)
- [api/auth.py](api/auth.py)
- [api/main.py](api/main.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [mypy.ini](mypy.ini)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [open_notebook/utils/ssl_config.py](open_notebook/utils/ssl_config.py)
- [tests/test_auth.py](tests/test_auth.py)
- [tests/test_cors_credentials.py](tests/test_cors_credentials.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)
- [tests/test_repository_config.py](tests/test_repository_config.py)
- [tests/test_ssl_config.py](tests/test_ssl_config.py)

</details>



## Purpose and Scope

This document details the security architecture of Open Notebook, focusing on field-level credential encryption using PBKDF2 and Fernet symmetric encryption, authentication middleware, CORS origin handling, URL validation, and error sanitization. It covers implementation mechanics, cryptographic parameters, and request flow enforcement across the backend services.

Sources: `api/auth.py`, `open_notebook/utils/encryption.py`, `api/main.py`, `docs/7-DEVELOPMENT/security.md`

---

## Field-Level Credential Encryption (PBKDF2 & Fernet)

Open Notebook secures sensitive provider attributes (such as API keys stored in the database) using field-level symmetric encryption provided by the `cryptography.fernet.Fernet` module (AES-128-CBC with HMAC-SHA256 authenticated encryption) [open_notebook/utils/encryption.py:1-10].

### Key Derivation and Storage
The application requires an encryption key supplied via `OPEN_NOTEBOOK_ENCRYPTION_KEY` or the Docker secret path `OPEN_NOTEBOOK_ENCRYPTION_KEY_FILE` [open_notebook/utils/encryption.py:64-90]. Because users may supply an arbitrary passphrase, raw input strings are transformed into valid 32-byte Fernet keys using PBKDF2-HMAC-SHA256 with 600,000 iterations and a fixed application salt (`b"open-notebook-credential-v1"`) [open_notebook/utils/encryption.py:108-138].

Ciphertext values are prefixed with the version marker `pbkdf2v1:` upon writing [open_notebook/utils/encryption.py:106-108]. During decryption:
1. Marked values decrypt using the PBKDF2-derived key [open_notebook/utils/encryption.py:1-11].
2. Unmarked legacy values attempt decryption using an unsalted SHA-256 legacy key derivation, falling back to plaintext for pre-encryption records [open_notebook/utils/encryption.py:1-11].

```mermaid
graph TD
    subcode["open_notebook/utils/encryption.py"]
    subclass["open_notebook/domain/credential.py"]
    
    Start["PlainText API Key"] --> EncryptFunc["encrypt_value()"]
    EnvKey["OPEN_NOTEBOOK_ENCRYPTION_KEY"] --> GetKey["_get_encryption_key()"]
    GetKey --> Derive["derive_fernet_key()"]
    Derive --> PBKDF2["PBKDF2-HMAC-SHA256 (600k iter)"]
    PBKDF2 --> FernetInstance["Fernet Instance Cache"]
    
    FernetInstance --> EncryptFunc
    EncryptFunc --> MarkedCiphertext["Marked Ciphertext ('pbkdf2v1:...')"]
    MarkedCiphertext --> DB[("SurrealDB 'credential' Table")]
    
    DB --> ReadRow["Credential.get()"]
    ReadRow --> DecryptFunc["decrypt_value()"]
    DecryptFunc --> CheckMarker{"Has 'pbkdf2v1:' marker?"}
    CheckMarker -- "Yes" --> DecryptPBKDF2["Decrypt via PBKDF2 Fernet"]
    CheckMarker -- "No" --> DecryptLegacy["Decrypt via Legacy SHA-256"]
    DecryptPBKDF2 --> PlaintextOut["SecretStr Object"]
    DecryptLegacy --> PlaintextOut
```
*Figure 1: Credential encryption and decryption pipeline showing key derivation and version marker routing.*

Sources: `open_notebook/utils/encryption.py`, `open_notebook/domain/credential.py`, `docs/7-DEVELOPMENT/content-processing.md`

---

## Authentication Middleware (`PasswordAuthMiddleware`)

API requests are authenticated via `PasswordAuthMiddleware`, a custom Starlette/FastAPI middleware subclassing `BaseHTTPMiddleware` [api/auth.py:12-18].

### Behavior and Validation
- **Disabled State**: If `OPEN_NOTEBOOK_PASSWORD` (or `OPEN_NOTEBOOK_PASSWORD_FILE`) is unset, authentication is fully disabled, allowing all requests to pass through unhindered [api/auth.py:36-38].
- **Excluded Paths**: Requests to public endpoints (`/`, `/health`, `/docs`, `/openapi.json`, `/redoc`) and `OPTIONS` preflight requests bypass authentication [api/auth.py:25-46].
- **Bearer Scheme**: Requests must supply an `Authorization` header formatted as `Bearer {password}` [api/auth.py:48-68].
- **Timing-Safe Comparison**: Passwords are verified using `secrets.compare_digest()` to prevent timing side-channel attacks [api/auth.py:70-78].

```mermaid
graph TD
    subapi["api/auth.py"]
    
    Incoming["Incoming HTTP Request"] --> CheckPasswordConfig{"OPEN_NOTEBOOK_PASSWORD set?"}
    CheckPasswordConfig -- "No" --> AllowAll["Proceed via call_next()"]
    CheckPasswordConfig -- "Yes" --> CheckPath{"Path in excluded_paths or OPTIONS?"}
    
    CheckPath -- "Yes" --> AllowAll
    CheckPath -- "No" --> CheckHeader{"Authorization Header Present?"}
    
    CheckHeader -- "No" --> Return401Missing["Return 401 (Missing header)"]
    CheckHeader -- "Yes" --> ParseScheme{"Matches 'Bearer <token>'?"}
    
    ParseScheme -- "No" --> Return401Format["Return 401 (Invalid format)"]
    ParseScheme -- "Yes" --> CompareDigest["secrets.compare_digest()"]
    
    CompareDigest -- "Match" --> AllowAll
    CompareDigest -- "Mismatch" --> Return401Password["Return 401 (Invalid password)"]
```
*Figure 2: `PasswordAuthMiddleware` execution path for incoming HTTP requests.*

Sources: `api/auth.py`, `tests/test_auth.py`

---

## CORS & Origin Security Configuration

Cross-Origin Resource Sharing (CORS) is managed in `api/main.py` using FastAPI's `CORSMiddleware` [api/main.py:18-81].

### Wildcard and Credential Safety
To prevent browser security errors caused by combining `Access-Control-Allow-Origin: *` with credentialed requests, `CORS_ALLOW_CREDENTIALS` is dynamically calculated based on parsed origins [api/main.py:76-80]:
- If `CORS_ORIGINS` is unset (default) or explicitly set to `*`, `CORS_ALLOW_CREDENTIALS` is forced to `False` [api/main.py:76-80].
- When specific origins are configured, `CORS_ALLOW_CREDENTIALS` is set to `True` [api/main.py:76-80].
- The `_cors_headers()` helper mirrors this exact logic for pre-middleware error responses [api/main.py:94-119].

Sources: `api/main.py`, `tests/test_cors_credentials.py`

---

## URL Validation & Path Traversal Protections

Open Notebook enforces strict input validation boundaries to prevent Server-Side Request Forgery (SSRF), Local File Inclusion (LFI), and path traversal vulnerabilities [docs/7-DEVELOPMENT/security.md:1-139].

### Credential URL Fields
When creating or updating credentials, all URL parameters (`base_url`, `endpoint`, `endpoint_llm`, `endpoint_embedding`, `endpoint_stt`, `endpoint_tts`) are validated through service-layer URL checkers before persistence [api/routers/credentials.py:176-190].

### File Handling and Path Safety
File uploads and path inputs adhere to strict sanitization rules:
1. **Filename Stripping**: `os.path.basename()` is utilized to strip directory traversal components from user-supplied filenames [docs/7-DEVELOPMENT/security.md:105].
2. **Resolved Path Verification**: Target paths are resolved using `Path.resolve()` and checked with `startswith(target_directory + os.sep)` to ensure access remains within designated bounds and prevents sibling directory bypasses [docs/7-DEVELOPMENT/security.md:107-117].

Sources: `api/routers/credentials.py`, `docs/7-DEVELOPMENT/security.md`

---

## Error Sanitization & Safe API Responses

To prevent internal implementation details, raw database exceptions, or unmasked stack traces from leaking to clients, router layers catch validation and service errors and wrap them securely [api/routers/credentials.py:71-75].

For example, `_handle_value_error()` truncates exception messages to 200 characters when converting service-layer `ValueError` exceptions into `HTTPException` responses, limiting upstream leakage [api/routers/credentials.py:71-75].

Sources: `api/routers/credentials.py`, `api/main.py`

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/models.py](open_notebook/ai/models.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [open_notebook/ai/provision.py](open_notebook/ai/provision.py)
- [open_notebook/utils/url_validation.py](open_notebook/utils/url_validation.py)
- [tests/test_anthropic_compatible_provider.py](tests/test_anthropic_compatible_provider.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_models_api.py](tests/test_models_api.py)
- [tests/test_podcast_anthropic_compatible.py](tests/test_podcast_anthropic_compatible.py)
- [tests/test_url_validation.py](tests/test_url_validation.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the AI integration architecture in Open Notebook, covering credential management, model provisioning, and provider abstraction. Open Notebook supports 24+ AI providers for chat, embedding, speech-to-text (STT), and text-to-speech (TTS) modalities [docs/4-AI-PROVIDERS/index.md:83-107]().

This is a parent page. For detailed technical implementations, refer to the child pages:
- **Multi-Provider Support**: Documenting supported AI providers, their capabilities across LLM, embedding, STT, and TTS modalities, the provider registry, and the credential system. For details, see [Multi-Provider Support](#4.1).
- **Esperanto Abstraction Layer**: Explaining the role of the `esperanto` library in abstracting AI providers, `provision.py`, and the factory pattern. For details, see [Esperanto Abstraction Layer](#4.2).
- **Model Configuration & Selection**: Documenting model discovery, registration, default models, endpoint overrides, and the fallback system. For details, see [Model Configuration & Selection](#4.3).

Sources: [docs/4-AI-PROVIDERS/index.md:83-107]()

---

## Architecture Overview

The AI integration layer sits between application workflows (such as chat, search, and podcast generation) and external AI service providers. It unifies cloud-native models, enterprise setups, and local runners through a secure credential storage system and provider registry.

### AI Integration Architecture

```mermaid
graph TB
    subgraph "Frontend"
        FE_APIKeys["frontend/src/app/(dashboard)/settings/api-keys/page.tsx"]:::code
        FE_useCredentials["useCredentials"]:::code
        FE_credentialsApi["credentialsApi"]:::code

        FE_APIKeys --> FE_useCredentials
        FE_useCredentials --> FE_credentialsApi
    end
    
    subgraph "API_Layer"
        API_RouterCred["api.routers.credentials.py"]:::code
        API_CredService["api.credentials_service.py"]:::code
        Domain_Credential["open_notebook.domain.credential.Credential"]:::code

        FE_credentialsApi -- "POST /api/credentials" --> API_RouterCred
        API_RouterCred --> API_CredService
        API_CredService --> Domain_Credential
    end

    subgraph "AI_Core"
        AI_AIFactory["esperanto.AIFactory"]:::code
        AI_provisionKeys["open_notebook.ai.key_provider.provision_provider_keys"]:::code
        AI_ModelRegistry["open_notebook.ai.provider_registry.PROVIDERS"]:::code

        AI_provisionKeys -- "Loads from" --> Domain_Credential
        AI_AIFactory -- "Abstracts" --> AI_ModelRegistry
    end

    subgraph "Storage"
        DB_CredentialTable["SurrealDB_credential_table"]
        Domain_Credential -- "Persists to" --> DB_CredentialTable
    end

    classDef code font-family:monospace, font-weight:bold;
```

For detailed multi-provider support details, see [Multi-Provider Support](#4.1). For abstraction details, see [Esperanto Abstraction Layer](#4.2).

Sources: [open_notebook/ai/provider_registry.py:1-76](), [api/credentials_service.py:10-58]()

---

## Credential Management & Security

Open Notebook manages AI provider keys through database-backed `Credential` records encrypted using `OPEN_NOTEBOOK_ENCRYPTION_KEY` [api/credentials_service.py:64-70](). The provider registry (`open_notebook/ai/provider_registry.py`) serves as the single source of truth for provider metadata, environment configuration, and modalities [open_notebook/ai/provider_registry.py:1-25]().

| Provider Category | Examples | Key Configuration Fields |
|:---|:---|:---|
| **Cloud** | OpenAI, Anthropic, OpenRouter, DeepSeek | `api_key` |
| **Local** | Ollama, oMLX, OpenAI-Compatible | `base_url`, `api_key` (optional) |
| **Enterprise** | Azure OpenAI, Vertex AI | `endpoint`, `project`, `location`, `credentials_path` |

For deep dives into the credential system and supported provider capabilities, see [Multi-Provider Support](#4.1).

Sources: [api/credentials_service.py:50-180](), [open_notebook/ai/provider_registry.py:31-76]()

---

## Model Provisioning & Abstraction Layer

The application uses the `esperanto` library to abstract underlying provider APIs into unified model types (`LanguageModel`, `EmbeddingModel`, `SpeechToTextModel`, `TextToSpeechModel`) [open_notebook/ai/connection_tester.py:17-23](). Provisioning utilities handle fallback configuration, environment variable migration, and dynamic endpoint resolution.

### Provisioning Flow

```mermaid
sequenceDiagram
    participant App as Workflow
    participant MM as ModelManager
    participant DB as SurrealDB
    participant KP as open_notebook.ai.key_provider
    participant ESP as esperanto.AIFactory

    App->>MM: get_model(model_id)
    MM->>DB: Fetch Model Record
    DB-->>MM: Model(provider, credential_id)
    alt Has Credential
        MM->>DB: Get Credential Object
        DB-->>MM: Credential
        MM->>MM: to_esperanto_config()
    else No Credential
        MM->>KP: provision_provider_keys(provider)
        KP-->>MM: Env Vars Loaded
    end
    MM->>ESP: AIFactory create methods
    ESP-->>MM: Model Instance
    MM-->>App: Ready-to-use Model
```

For details on the `esperanto` abstraction layer, `provision.py`, and factory patterns, see [Esperanto Abstraction Layer](#4.2).

Sources: [open_notebook/ai/models.py:1-79](), [open_notebook/ai/connection_tester.py:17-23]()

---

## Model Configuration, Discovery & Selection

Models can be automatically discovered from providers via endpoints like `/models` or registered manually [open_notebook/ai/model_discovery.py:1-29](). Discovered models are classified into modalities using name-pattern rules and capability flags [open_notebook/ai/model_discovery.py:44-209](). Default model assignments (chat, embedding, TTS, STT) are managed globally via the `DefaultModels` record [open_notebook/ai/models.py:165-179]().

For detailed model discovery, registration, default model assignments, and the fallback system, see [Model Configuration & Selection](#4.3).

Sources: [open_notebook/ai/model_discovery.py:1-209](), [open_notebook/ai/models.py:165-179]()

---

# Page: Multi-Provider Support

# Multi-Provider Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/models.py](api/models.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [docs/5-CONFIGURATION/local-stt.md](docs/5-CONFIGURATION/local-stt.md)
- [docs/5-CONFIGURATION/local-tts.md](docs/5-CONFIGURATION/local-tts.md)
- [docs/5-CONFIGURATION/ollama.md](docs/5-CONFIGURATION/ollama.md)
- [docs/5-CONFIGURATION/omlx.md](docs/5-CONFIGURATION/omlx.md)
- [docs/5-CONFIGURATION/openai-compatible.md](docs/5-CONFIGURATION/openai-compatible.md)
- [docs/5-CONFIGURATION/security.md](docs/5-CONFIGURATION/security.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/key_provider.py](open_notebook/ai/key_provider.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credential_provider_validation.py](tests/test_credential_provider_validation.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation for Open Notebook's multi-provider AI architecture. It details how the system supports over 24 distinct AI service providers, manages credentials securely with PBKDF2 encryption, maintains a centralized provider registry as a single source of truth, discovers and classifies models dynamically, and tests connections across various AI modalities (Language LLM, Embedding, Speech-to-Text STT, and Text-to-Speech TTS).

---

## 1. Provider Registry: The Single Source of Truth

The multi-provider architecture relies on `open_notebook/ai/provider_registry.py` as the canonical source of truth for provider metadata [open_notebook/ai/provider_registry.py:1-7](). Previously requiring synchronization across multiple independent dictionaries, the backend now derives all configuration schemas, modalities, test models, and discovery rules from `ProviderSpec` definitions [open_notebook/ai/provider_registry.py:31-75]().

### Registry Architecture and Code Mapping

The following diagram bridges natural language provider concepts to the underlying code entities in the registry and service layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP["Provider Metadata & Settings"]
        NLC["Model Capabilities & Discovery"]
    end

    subgraph "Code Entity Space"
        Registry["open_notebook/ai/provider_registry.py"]
        Spec["ProviderSpec (frozen dataclass)"]
        CredService["api/credentials_service.py"]
        Tester["open_notebook/ai/connection_tester.py"]
        Discovery["open_notebook/ai/model_discovery.py"]
    end

    NLP -->|Defines metadata| Registry
    Registry -->|Contains| Spec
    Spec -->|Drives| CredService
    Spec -->|Configures| Tester
    Spec -->|Drives endpoints| Discovery
```

**Sources:** [open_notebook/ai/provider_registry.py:1-76](), [tests/test_credential_provider_validation.py:58-87]()

Each provider is represented by a `ProviderSpec` object which declares its name, display name, supported modalities, required and optional environment variables, test models, documentation URLs, and OpenAI-compatible discovery endpoints [open_notebook/ai/provider_registry.py:31-55]().

**Sources:** [open_notebook/ai/provider_registry.py:1-76](), [tests/test_credential_provider_validation.py:58-87]()

---

## 2. System Data Flow & Credential Architecture

User requests flow from the frontend settings or chat interfaces through FastAPI routers to the database-backed `Credential` records and underlying AI abstraction layers.

### Credential and Model Flow

```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["settings/api-keys/page.tsx"]
        ChatUI["Chat & Source Interface"]
    end

    subgraph "Backend API Layer"
        CredRouter["api/routers/credentials.py"]
        CredService["api/credentials_service.py"]
        ModelManager["open_notebook/ai/models.py"]
        KeyProv["open_notebook/ai/key_provider.py"]
    end

    subgraph "Database Persistence"
        CredTable[("Credential Record")]
        ModelTable[("Model Record")]
    end

    subgraph "AI Integration Layer"
        Esperanto["Esperanto Library"]
        ConnTester["open_notebook/ai/connection_tester.py"]
    end

    UI -->|POST /api/credentials| CredRouter
    CredRouter -->|Credential.save| CredTable
    ChatUI -->|Invoke Workflow| ModelManager
    ModelManager -->|get_linked_credential| CredTable
    KeyProv -->|provision_provider_keys| CredTable
    CredTable -->|to_esperanto_config| Esperanto
    Esperanto -->|API Call| ExternalProvider["AI Provider"]
    CredRouter -->|discover| CredService
    CredService -->|discover_with_config| ExternalProvider
    CredRouter -->|test| ConnTester
```

**Sources:** [api/credentials_service.py:1-8](), [open_notebook/ai/key_provider.py:1-13](), [open_notebook/ai/connection_tester.py:1-7]()

---

## 3. Credential Management & Encryption

API keys and sensitive configurations are stored securely within SurrealDB records using the `Credential` domain model.

### Credential Fields and Encryption

- **`api_key`**: Stored as an encrypted `SecretStr` [api/credentials_service.py:15-15](). Encryption is enforced via `encrypt_value` during the persistence lifecycle using `OPEN_NOTEBOOK_ENCRYPTION_KEY` [api/credentials_service.py:64-70]().
- **Decryption**: Retrieved securely via `decrypt_value` when executing model provisioning or connection tests.
- **Validation**: `ensure_provider_required_fields` validates provider-specific mandatory parameters (such as `base_url` for local servers or `project`/`location` for Google Vertex AI) prior to database insertion [api/credentials_service.py:119-125]().

**Sources:** [api/credentials_service.py:15-71](), [api/credentials_service.py:119-125]()

---

## 4. Supported Providers & Capabilities Matrix

Open Notebook supports 24 providers across four distinct modalities: Language (`language`), Embedding (`embedding`), Speech-to-Text (`speech_to_text`), and Text-to-Speech (`text_to_speech`) [docs/4-AI-PROVIDERS/index.md:85-107]().

| Provider Name | Language (LLM) | Embedding | Speech-to-Text (STT) | Text-to-Speech (TTS) | Registry Slug |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **OpenAI** | ✅ | ✅ | ✅ | ✅ | `openai` |
| **Anthropic** | ✅ | ❌ | ❌ | ❌ | `anthropic` |
| **Google AI (Gemini)** | ✅ | ✅ | ✅ | ✅ | `google` |
| **Google Vertex AI** | ✅ | ✅ | ❌ | ✅ | `vertex` |
| **Azure OpenAI** | ✅ | ✅ | ✅ | ✅ | `azure` |
| **Groq** | ✅ | ❌ | ✅ | ❌ | `groq` |
| **Mistral AI** | ✅ | ✅ | ✅ | ✅ | `mistral` |
| **DeepSeek** | ✅ | ❌ | ❌ | ❌ | `deepseek` |
| **xAI (Grok)** | ✅ | ❌ | ❌ | ✅ | `xai` |
| **OpenRouter** | ✅ | ✅ | ✅ | ✅ | `openrouter` |
| **DashScope (Qwen)** | ✅ | ❌ | ❌ | ❌ | `dashscope` |
| **MiniMax** | ✅ | ❌ | ❌ | ✅ | `minimax` |
| **Novita** | ✅ | ❌ | ❌ | ❌ | `novita` |
| **SiliconFlow** | ✅ | ❌ | ❌ | ❌ | `siliconflow` |
| **Z.ai** | ✅ | ❌ | ❌ | ❌ | `zai` |
| **PayPerQ (PPQ)** | ✅ | ✅ | ✅ | ✅ | `ppq` |
| **Cohere** | ✅ | ✅ | ❌ | ❌ | `cohere` |
| **Voyage AI** | ❌ | ✅ | ❌ | ❌ | `voyage` |
| **ElevenLabs** | ❌ | ❌ | ✅ | ✅ | `elevenlabs` |
| **Deepgram** | ❌ | ❌ | ✅ | ✅ | `deepgram` |
| **Ollama (local)** | ✅ | ✅ | ❌ | ❌ | `ollama` |
| **oMLX (local)** | ✅ | ✅ | ❌ | ❌ | `omlx` |
| **OpenAI Compatible** | ✅ | ✅ | ✅ | ✅ | `openai_compatible` |
| **Anthropic Compatible** | ✅ | ❌ | ❌ | ❌ | `anthropic_compatible` |

**Sources:** [open_notebook/ai/provider_registry.py:81-170](), [docs/4-AI-PROVIDERS/index.md:85-107]()

---

## 5. Model Discovery & Registration

Model discovery is automated via `open_notebook/ai/model_discovery.py`, querying provider metadata endpoints (`/models`) or utilizing fallback lists (such as `ANTHROPIC_FALLBACK_MODELS` for Anthropic) [open_notebook/ai/model_discovery.py:1-29](), [open_notebook/ai/model_discovery.py:64-75]().

### Entity Relationship: Credential to Discovered Models

```mermaid
erDiagram
    "Credential" ||--o{ "Model" : "manages"
    "Credential" {
        string id PK
        string name
        string provider
        string api_key "Encrypted"
        string base_url
    }
    "Model" {
        string id PK
        string name
        string provider
        string model_type "language|embedding|speech_to_text|text_to_speech"
        string credential FK
    }
```

**Sources:** [api/models.py:97-120](), [open_notebook/ai/model_discovery.py:31-40]()

Discovered items are classified into specific modalities using provider-specific naming pattern maps (e.g., `OPENAI_MODEL_TYPES`, `GOOGLE_MODEL_TYPES`, `OLLAMA_MODEL_TYPES`) before registration in SurrealDB [open_notebook/ai/model_discovery.py:46-176]().

**Sources:** [open_notebook/ai/model_discovery.py:1-209](), [tests/test_model_discovery.py:50-68]()

---

## 6. Connection Testing

Connection testing verifies provider credentials and endpoint reachability prior to operational use via `open_notebook/ai/connection_tester.py` [open_notebook/ai/connection_tester.py:1-7]().

- **Test Models**: Derived dynamically from `TEST_MODELS` mapping provider specifications to low-cost or test-specific model references [open_notebook/ai/connection_tester.py:72-74]().
- **Specialized Testers**:
  - **Azure OpenAI**: Validates access by requesting `/openai/models` with API version query parameters [open_notebook/ai/connection_tester.py:89-117]().
  - **Ollama**: Connects to the local container endpoint at `/api/tags` [open_notebook/ai/connection_tester.py:158-165]().
  - **Vertex AI**: Intercepts Google auth exceptions (`FileNotFoundError`, `JSONDecodeError`, `GoogleAuthError`) to prevent filesystem oracle attacks, returning generalized error messages [open_notebook/ai/connection_tester.py:31-58]().

**Sources:** [open_notebook/ai/connection_tester.py:1-74](), [open_notebook/ai/connection_tester.py:89-167]()

---

## 7. Environment Variable Fallback & Migration

The `open_notebook/ai/key_provider.py` module manages backward compatibility with legacy environment variables and handles runtime provisioning:
- **Provisioning**: `provision_provider_keys(provider)` populates SDK environment variables from active SurrealDB `Credential` records at execution time [api/routers/models.py:17-17]().
- **Migration**: Legacy environment variables can be imported into database-backed credentials via migration utility functions in `api/credentials_service.py` [api/credentials_service.py:127-180]().

**Sources:** [api/credentials_service.py:127-180](), [api/routers/models.py:1-24]()

---

# Page: Esperanto Abstraction Layer

# Esperanto Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/ai/models.py](open_notebook/ai/models.py)
- [open_notebook/ai/provision.py](open_notebook/ai/provision.py)
- [open_notebook/utils/url_validation.py](open_notebook/utils/url_validation.py)
- [tests/test_anthropic_compatible_provider.py](tests/test_anthropic_compatible_provider.py)
- [tests/test_llm_timeout_default.py](tests/test_llm_timeout_default.py)
- [tests/test_models_api.py](tests/test_models_api.py)
- [tests/test_podcast_anthropic_compatible.py](tests/test_podcast_anthropic_compatible.py)
- [tests/test_url_validation.py](tests/test_url_validation.py)

</details>



## Purpose and Scope

The **Esperanto library** serves as the unified AI abstraction layer for Open Notebook, providing a consistent interface to over 14 AI providers. It abstracts the complexities of different API protocols (REST, gRPC, WebSocket) and SDKs, allowing the system to perform Large Language Model (LLM), Embedding, Text-to-Speech (TTS), and Speech-to-Text (STT) operations through a single set of interfaces.

The `ModelManager` class acts as the internal factory and configuration resolver, bridging Open Notebook's database-stored credentials with the Esperanto factory pattern. Additionally, `open_notebook/ai/provision.py` provides runtime context-aware model routing via `provision_langchain_model()`.

Sources: [open_notebook/ai/models.py:3-16](), [open_notebook/ai/provision.py:10-61](), [open_notebook/ai/models.py:98-100]()

---

## Architecture Overview

Open Notebook integrates Esperanto through a multi-stage resolution process that prioritizes encrypted database credentials over environment variables, while enforcing strict URL re-validation and default request timeouts (`ESPERANTO_LLM_TIMEOUT` defaulted to 180 seconds).

### Component Relationships (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "Domain Space"
        Model["Model [ObjectModel]<br/>(open_notebook/ai/models.py)"]
        Credential["Credential [RecordModel]<br/>(open_notebook/domain/credential.py)"]
        ModelManager["ModelManager<br/>(open_notebook/ai/models.py)"]
        Provisioner["provision_langchain_model()<br/>(open_notebook/ai/provision.py)"]
    end
    
    subgraph "Abstraction Layer"
        AIFactory["AIFactory<br/>(esperanto.factory)"]
        LanguageModel["LanguageModel<br/>(esperanto.models)"]
        EmbeddingModel["EmbeddingModel<br/>(esperanto.models)"]
    end

    Provisioner -- "calls" --> ModelManager
    ModelManager -- "calls Model.get()" --> Model
    Model -- "links to" --> Credential
    ModelManager -- "create_language()" --> AIFactory
    AIFactory -- "returns" --> LanguageModel
    AIFactory -- "returns" --> EmbeddingModel
```

**Architecture: From Domain Records to Esperanto Instances**

Sources: [open_notebook/ai/models.py:19-25](), [open_notebook/ai/models.py:81-164](), [open_notebook/ai/provision.py:10-61]()

---

## The Credential-Driven Factory Pattern & Provisioning

Open Notebook uses a **Credential-based system** for managing AI providers. Every AI operation flows through the `ModelManager` and `provision_langchain_model()`, which resolves configuration using the following workflow:

1.  **Context Size Evaluation**: `provision_langchain_model()` checks token counts via `token_count(content)` [open_notebook/ai/provision.py:19](). If tokens exceed `105_000`, it selects the `large_context` default model [open_notebook/ai/provision.py:23-28]().
2.  **Explicit vs Default Model**: If an explicit `model_id` is supplied, it fetches that specific model; otherwise, it falls back to the `default_type` configuration [open_notebook/ai/provision.py:29-34]().
3.  **Credential & URL Re-Validation**: `ModelManager` fetches the linked `Credential`, extracts configuration dictionaries via `credential.to_esperanto_config()`, and invokes `_revalidate_config_urls()` to mitigate DNS-rebinding TOCTOU vulnerabilities immediately before making outbound requests [open_notebook/ai/models.py:34-54]().
4.  **Timeout Enforcement**: All LangChain models instantiated via `.to_langchain()` inherit the application-wide request timeout configuration (`ESPERANTO_LLM_TIMEOUT`, defaulting to `180` seconds) [tests/test_llm_timeout_default.py:1-17]().

### Sequence: Runtime Model Instantiation & Provisioning

```mermaid
sequenceDiagram
    participant Svc as "Caller (Workflow / Chat)"
    participant Prov as "provision_langchain_model()"
    participant MM as "ModelManager"
    participant M as "Model (ObjectModel)"
    participant C as "Credential"
    participant EF as "esperanto.AIFactory"

    Svc->>Prov: provision_langchain_model(content, model_id, default_type)
    Prov->>Prov: token_count(content)
    alt Tokens > 105,000
        Prov->>MM: get_default_model("large_context")
    else Explicit model_id
        Prov->>MM: get_model(model_id)
    else Default type
        Prov->>MM: get_default_model(default_type)
    end
    MM->>M: get(model_id)
    M-->>MM: model_instance
    MM->>M: get_credential_obj()
    M->>C: get(credential_id)
    C-->>MM: credential_config
    MM->>MM: _revalidate_config_urls(config, provider)
    MM->>EF: create_language(model_name, provider, config)
    EF-->>MM: LanguageModel Instance
    MM-->>Prov: LanguageModel Instance
    Prov->>EF: model.to_langchain()
    EF-->>Svc: BaseChatModel Instance
```

Sources: [open_notebook/ai/provision.py:10-61](), [open_notebook/ai/models.py:34-78](), [tests/test_llm_timeout_default.py:1-49]()

---

## Supported Providers and Modalities

Esperanto enables Open Notebook to support a diverse matrix of AI capabilities. Discovered models are classified into four types: `language`, `embedding`, `speech_to_text`, and `text_to_speech`.

| Provider | LLM | Embedding | TTS | STT | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **OpenAI** | ✓ | ✓ | ✓ | ✓ | Standard bearer for all modalities [open_notebook/ai/connection_tester.py:19]() |
| **Anthropic** | ✓ | - | - | - | Claude models [open_notebook/ai/connection_tester.py:20]() |
| **Google Gemini** | ✓ | - | - | - | Long context support [open_notebook/ai/connection_tester.py:21]() |
| **Groq** | ✓ | - | - | - | Ultra-fast inference [open_notebook/ai/connection_tester.py:22]() |
| **Ollama** | ✓ | ✓ | - | - | Local-first, private [open_notebook/ai/connection_tester.py:30]() |
| **Mistral** | ✓ | - | - | - | Mistral Small/Large [open_notebook/ai/connection_tester.py:23]() |
| **DeepSeek** | ✓ | - | - | - | DeepSeek models [open_notebook/ai/connection_tester.py:24]() |
| **Anthropic Compatible** | ✓ | - | - | - | Custom base URLs with Anthropic wire format [tests/test_anthropic_compatible_provider.py:15-28]() |
| **Voyage AI** | - | ✓ | - | - | Specialized embedding models [open_notebook/ai/connection_tester.py:27]() |
| **ElevenLabs** | - | - | ✓ | - | High-fidelity speech [open_notebook/ai/connection_tester.py:28]() |

Sources: [open_notebook/ai/connection_tester.py:18-37](), [tests/test_anthropic_compatible_provider.py:15-28]()

---

## Model Discovery and Registration

Open Notebook uses provider APIs to automatically populate the `Model` table via connection tests and discovery handlers.

### Discovery Workflow
1.  **Trigger**: User initiates model discovery in the Settings UI.
2.  **Authentication**: The system retrieves the decrypted `Credential` to authenticate the request against the provider endpoint.
3.  **Fetch**: Queries provider model endpoints (e.g., `/models` or `/api/tags`) [open_notebook/ai/connection_tester.py:102](). Anthropic-compatible endpoints normalize base URLs and inject custom headers (`x-api-key`, `anthropic-version`) [tests/test_anthropic_compatible_provider.py:68-114]().
4.  **Registration**: Selected items are persisted as `Model` records linked to the corresponding `Credential` ID [open_notebook/ai/models.py:81-88]().

Sources: [open_notebook/ai/connection_tester.py:40-168](), [tests/test_anthropic_compatible_provider.py:68-114]()

---

## Connection Testing & Security Validation

The `connection_tester.py` module executes smoke tests using lightweight models to verify API keys and connectivity [open_notebook/ai/connection_tester.py:1-7](). 

To prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks, Open Notebook enforces strict URL validation across `validate_url()` and `prepare_pinned_http_target()` [open_notebook/utils/url_validation.py:43-122](). Link-local addresses (`169.254.x.x`) and cloud metadata endpoints like AWS IMDSv6 (`fd00:ec2::254`) are strictly blocked [open_notebook/utils/url_validation.py:54-55](), while private IPs and localhost are permitted for self-hosted local inference engines like Ollama [open_notebook/utils/url_validation.py:47-49]().

Sources: [open_notebook/ai/connection_tester.py:18-37](), [open_notebook/utils/url_validation.py:43-122](), [tests/test_url_validation.py:30-77]()

---

## Error Classification

Esperanto normalizes underlying provider exceptions, which Open Notebook maps to user-friendly domain exceptions via `classify_error()` [open_notebook/utils/error_classifier.py:72-81]().

| Raw Keyword | Open Notebook Exception | User Message |
| :--- | :--- | :--- |
| `authentication`, `401` | `AuthenticationError` | "Authentication failed. Please check your API key..." [open_notebook/utils/error_classifier.py:23-26]() |
| `rate limit`, `429` | `RateLimitError` | "Rate limit exceeded. Please wait a moment..." [open_notebook/utils/error_classifier.py:29-32]() |
| `context length`, `token limit` | `ExternalServiceError` | "Content too large for the selected model..." [open_notebook/utils/error_classifier.py:53-56]() |
| `timeout`, `connection error` | `NetworkError` | "Could not connect to the AI provider..." [open_notebook/utils/error_classifier.py:47-50]() |

Sources: [open_notebook/utils/error_classifier.py:20-69](), [open_notebook/utils/error_classifier.py:72-96]()

---

## Implementation Details: ModelManager & Provisioning Functions

The `ModelManager` class (`open_notebook/ai/models.py`) and `provision_langchain_model()` (`open_notebook/ai/provision.py`) manage the instantiation lifecycle for Esperanto models.

### Key Functions and Classes

*   **`ModelManager.get_model(model_id, **kwargs)`**: Resolves `Model` and `Credential` records, executes `_revalidate_config_urls()` to prevent TOCTOU DNS rebinding, and delegates to `AIFactory.create_language()` or modality equivalents [open_notebook/ai/models.py:34-54](), [tests/test_anthropic_compatible_provider.py:127-168]().
*   **`resolve_anthropic_compatible_config(config, **overrides)`**: Resolves custom Anthropic-compatible provider contracts, ensuring both base URL and API key are present, normalizing endpoints, and setting appropriate headers [open_notebook/ai/models.py:55-78](), [tests/test_anthropic_compatible_provider.py:68-114]().
*   **`provision_langchain_model(content, model_id, default_type, **kwargs)`**: Evaluates context size tokens, determines whether to load the large-context model, explicit model ID, or default type, validates that the returned instance is a `LanguageModel`, and calls `.to_langchain()` [open_notebook/ai/provision.py:10-61]().

Sources: [open_notebook/ai/models.py:34-78](), [open_notebook/ai/provision.py:10-61](), [tests/test_anthropic_compatible_provider.py:68-168]()

---

# Page: Model Configuration & Selection

# Model Configuration & Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md](docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md)
- [frontend/src/components/settings/DefaultModelSelectors.tsx](frontend/src/components/settings/DefaultModelSelectors.tsx)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)

</details>



This page documents model discovery, registration, default configuration, endpoint overrides, and the runtime fallback system in Open Notebook. It covers how models are discovered from providers via the provider registry [open_notebook/ai/provider_registry.py:1-25](), stored in the database [open_notebook/ai/models.py:1-30](), selected as defaults, and provisioned at runtime using either specific credential configuration or environment variable fallback [open_notebook/ai/key_provider.py:1-20]().

## Purpose and Scope

The model subsystem manages the bridge between user-configured AI provider credentials and the `Esperanto` abstraction layer. Its core responsibilities include provider metadata management [open_notebook/ai/provider_registry.py:31-75](), automated model discovery [open_notebook/ai/model_discovery.py:1-25](), robust connection testing with error classification [open_notebook/ai/connection_tester.py:1-30](), default slot management [api/routers/models.py:91-116](), and dynamic runtime provisioning [open_notebook/ai/key_provider.py:1-50]().

---

## 1. Provider Registry & Metadata

The single source of truth for AI provider metadata is the `PROVIDERS` registry defined in `open_notebook/ai/provider_registry.py` [open_notebook/ai/provider_registry.py:1-25](). Every provider is represented by a `ProviderSpec` dataclass which defines its modalities, environment variables, test models, documentation URLs, and OpenAI-compatible discovery endpoints [open_notebook/ai/provider_registry.py:31-55]().

### Provider Metadata Mapping

Title: Provider Registry to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserProvider["User Selected Provider (e.g., OpenAI, Groq, Mistral)"]
        ProviderCapabilities["Supported Modalities (Language, Embedding, STT, TTS)"]
    end

    subgraph "Code Entity Space"
        Registry["open_notebook/ai/provider_registry.py: PROVIDERS dict"]
        Spec["ProviderSpec dataclass"]
        EnvConfig["ProviderSpec.env_config()"]
        TestModel["ProviderSpec.test_model"]
    end

    UserProvider --> Registry
    Registry --> Spec
    Spec --> ProviderCapabilities
    Spec --> EnvConfig
    Spec --> TestModel
```

Sources: [open_notebook/ai/provider_registry.py:1-75]()

---

## 2. Model Discovery & Connection Testing

Model discovery queries providers to populate available model catalogs, preceded by connection testing to validate user credentials [open_notebook/ai/connection_tester.py:1-74](), [open_notebook/ai/model_discovery.py:1-25]().

### Connection Testing & Error Classification
The `connection_tester` module verifies credentials via minimal API calls [open_notebook/ai/connection_tester.py:1-7]. It utilizes `TEST_MODELS` derived from `PROVIDERS` [open_notebook/ai/connection_tester.py:72-74](). 

Crucially, the system separates provider-level tests from individual model tests [tests/test_connection_test_classification.py:1-12](). Under the `#970` durability fix, if a hard-coded test model is retired or returns a 404/deprecations notice, `classify_provider_test_error` treats this as a valid connection (the provider was reached and authenticated successfully) rather than a hard failure [open_notebook/ai/connection_tester.py:67-71](), [tests/test_connection_test_classification.py:95-122]().

### Discovery Logic
Discovery functions in `open_notebook/ai/model_discovery.py` query provider endpoints (e.g., `openai_compat_discovery_url`) [tests/test_model_discovery.py:107-135](). Because many providers return mixed model types, `classify_model_type` uses capability flags and naming patterns to categorize models into `language`, `embedding`, `speech_to_text`, or `text_to_speech` [open_notebook/ai/model_discovery.py:31-209]().

Sources: [open_notebook/ai/connection_tester.py:1-74](), [open_notebook/ai/model_discovery.py:31-209](), [tests/test_connection_test_classification.py:1-122](), [tests/test_model_discovery.py:107-135]()

---

## 3. Model Registration & Storage

Discovered models are persisted as `Model` domain entities [open_notebook/ai/models.py:1-30](). These records link a specific model identifier to its provider, modality, and parent `Credential` record [api/routers/models.py:205-225]().

### Model Domain Schema
- `name`: Model identifier string (e.g., `gpt-4o`) [api/routers/models.py:40-47]()
- `provider`: Parent provider identifier (e.g., `openai`) [api/routers/models.py:40-47]()
- `type`: Modality category (`language`, `embedding`, `text_to_speech`, `speech_to_text`) [api/routers/models.py:210-215]()
- `credential`: Reference to the `Credential` entity providing access [api/routers/models.py:185-195]()

The API enforces unique constraints per provider, name, and type to prevent duplicate registrations [api/routers/models.py:217-225]().

Sources: [open_notebook/ai/models.py:1-30](), [api/routers/models.py:40-225]()

---

## 4. Default Models Configuration

Default assignments for system operations are managed via the `DefaultModels` singleton and configured through the UI [open_notebook/ai/models.py:53-70](), [frontend/src/components/settings/DefaultModelSelectors.tsx:121-161]().

### Configuration Slots & Fallback Behavior
- **default_chat_model**: Required primary model for chat sessions [frontend/src/components/settings/DefaultModelSelectors.tsx:150-150]().
- **default_embedding_model**: Required model for vectorization and search [frontend/src/components/settings/DefaultModelSelectors.tsx:151-151]().
- **default_transformation_model**: Optional; falls back to the chat model if unset [frontend/src/components/settings/DefaultModelSelectors.tsx:23-26](), [frontend/src/components/settings/DefaultModelSelectors.tsx:157-157]().
- **default_tools_model**: Optional; falls back to the chat model [frontend/src/components/settings/DefaultModelSelectors.tsx:158-158]().
- **large_context_model**: Optional; falls back to the chat model for prompts over ~105K tokens [frontend/src/components/settings/DefaultModelSelectors.tsx:159-159]().
- **default_text_to_speech_model** & **default_speech_to_text_model**: Audio modalities [frontend/src/components/settings/DefaultModelSelectors.tsx:152-153]().

Sources: [open_notebook/ai/models.py:53-70](), [frontend/src/components/settings/DefaultModelSelectors.tsx:23-161]()

---

## 5. Runtime Selection & Credential Provisioning

When an operation requires an AI client, the system executes a resolution flow to obtain credentials and endpoint configurations.

### Database vs. Environment Fallback

Title: Key Provisioning & Fallback Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["User Request for AI Model Client"]
        DbLookup["Check SurrealDB for Encrypted Credentials"]
        EnvFallback["Fallback to Environment Variables"]
    end

    subgraph "Code Entity Space"
        ProvFunc["open_notebook/ai/key_provider.py: provision_provider_keys()"]
        GetSecret["open_notebook/utils/encryption.py: get_secret_from_env()"]
        ConfigMap["open_notebook/ai/key_provider.py: PROVIDER_CONFIG"]
        Esperanto["esperanto.AIFactory"]
    end

    Req --> ProvFunc
    ProvFunc --> DbLookup
    DbLookup -- "Found credential record" --> ConfigMap
    DbLookup -- "Not found" --> EnvFallback
    EnvFallback --> GetSecret
    GetSecret --> ConfigMap
    ConfigMap --> Esperanto
```

Sources: [open_notebook/ai/key_provider.py:1-157](), [open_notebook/utils/encryption.py:1-35]()

---

## 6. API Endpoints

Model configuration and discovery operations are exposed through FastAPI routes in `api/routers/models.py`:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/models` | Lists all registered models [api/routers/models.py:173-177]() |
| `POST` | `/api/models` | Manually registers a model configuration [api/routers/models.py:205-207]() |
| `GET` | `/api/models/defaults` | Returns current default model assignments [api/routers/models.py:324-324]() |
| `POST` | `/api/models/auto-assign` | Automatically assigns default slots based on priority [api/routers/models.py:391-391]() |
| `POST` | `/api/models/{model_id}/test` | Tests a specific model configuration end-to-end [api/routers/models.py:449-449]() |
| `GET` | `/api/models/providers` | Checks provider availability based on environment [api/routers/models.py:254-254]() |

Sources: [api/routers/models.py:173-449]()

---

# Page: LangGraph Workflows

# LangGraph Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)

</details>



This document provides a high-level overview of the LangGraph-based state machine workflows that orchestrate complex AI operations in Open Notebook, such as multi-turn conversations, RAG-enhanced retrieval, multi-stage question answering, and content transformations. 

LangGraph coordinates AI model calls, manages conversation history, and handles persistence via state graphs. For deep technical details, refer to the child pages:
- **Workflow Architecture & StateGraph**: For core patterns, nodes, edges, prompt templates, tools, and `SqliteSaver` state management. For details, see [Workflow Architecture & StateGraph](#5.1).
- **Chat Workflows**: For `open_notebook/graphs/chat.py` and `open_notebook/graphs/source_chat.py`, including `ThreadState`, `ContextBuilder`, and message handling. For details, see [Chat Workflows](#5.2).
- **Question Answering Workflow**: For `open_notebook/graphs/ask.py` featuring multi-step strategy generation, parallel vector searches, and answer synthesis. For details, see [Question Answering Workflow](#5.3).
- **Transformation Workflow**: For `open_notebook/graphs/transformation.py` applying AI transformations to sources and generating insights using Jinja prompt templates. For details, see [Transformation Workflow](#5.4).
- **Source Processing Workflow**: For `open_notebook/graphs/source.py` covering content extraction via `content-core`, chunking, transformations, and embeddings. For details, see [Source Processing Workflow](#5.5).

---

## 1. LangGraph Architecture Overview

Open Notebook uses `StateGraph` from LangGraph to construct directed graphs where nodes represent execution steps (such as calling an LLM or running a search) and edges define control flow [open_notebook/graphs/chat.py:9-11](). 

### Core Concepts

- **StateGraph & TypedDict**: Workflows define strict data contracts using `TypedDict` classes (e.g., `ThreadState` in `open_notebook/graphs/chat.py:22-28]`).
- **Model Provisioning**: Models are dynamically provisioned via `provision_langchain_model()` in `open_notebook/ai/provision.py`, allowing workflows to remain agnostic to underlying AI providers [open_notebook/graphs/chat.py:13]().
- **Checkpointing**: Conversations and persistent threads leverage `SqliteSaver` backed by SQLite to maintain state across invocations [open_notebook/graphs/chat.py:8-9]().

### Workflow Catalog

| Workflow | Module | Purpose | Checkpointing |
|----------|--------|---------|---------------|
| `graph` | `open_notebook/graphs/chat.py` | General notebook chat with RAG context | ✓ |
| `graph` | `open_notebook/graphs/source_chat.py` | Source-specific chat with insights | ✓ |
| `graph` | `open_notebook/graphs/ask.py` | Multi-stage Q&A with parallel searches | ✗ |
| `graph` | `transformation.py` | Content transformation and insight generation | ✗ |
| `graph` | `source.py` | Source content extraction and processing | ✗ |

Sources: [open_notebook/graphs/chat.py:9-105](), [open_notebook/graphs/source_chat.py:26-34](), [open_notebook/graphs/ask.py:55-62](), [open_notebook/graphs/transformation.py:20-111]()

---

## 2. State Management & Checkpointing

Workflows use reducers (such as `add_messages`) to accumulate state changes across graph transitions. Persistent workflows (`chat.py` and `source_chat.py`) utilize `SqliteSaver` to store execution checkpoints [open_notebook/graphs/chat.py:8-10]().

Diagram: Checkpointing & State Persistence Flow

```mermaid
graph TB
    subgraph "Execution Space"
        API["api/routers/chat.py"]
        Graph["open_notebook/graphs/chat.py:StateGraph"]
        Node["call_model_with_messages"]
    end
    
    subgraph "Persistence Space"
        Saver["langgraph.checkpoint.sqlite.SqliteSaver"]
        DB["sqlite3.Connection (LANGGRAPH_CHECKPOINT_FILE)"]
    end
    
    API -->|"invoke(input, config)"| Graph
    Graph -->|"get_state / update_state"| Saver
    Saver -->|"SQLite queries"| DB
    Graph --> Node
    Node -->|"Return state delta"| Graph
```

Sources: [open_notebook/graphs/chat.py:8-10](), [open_notebook/graphs/chat.py:95-105](), [open_notebook/config.py:14]()

---

## 3. Workflow Summaries

### Chat & Source Chat Workflows
General chat (`open_notebook/graphs/chat.py`) processes notebook messages against optional user context [open_notebook/graphs/chat.py:22-28](). Source chat (`open_notebook/graphs/source_chat.py`) injects specific source text and insight context built via `build_source_context()` [open_notebook/graphs/source_chat.py:18-21](). Both workflows automatically discard unanswered messages if a generation fails, ensuring clean thread histories [open_notebook/utils/graph_utils.py:24-42]().
For details, see [Chat Workflows](#5.2).

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/graphs/source_chat.py:48-67](), [open_notebook/utils/graph_utils.py:24-42]()

### Question Answering (Ask) Workflow
The `open_notebook/graphs/ask.py` workflow operates in three distinct phases:
1. **Strategy Generation**: The `call_model_with_messages` node analyzes the user question and returns a `Strategy` containing search terms [open_notebook/graphs/ask.py:65-104]().
2. **Parallel Retrieval**: The `trigger_queries` node fans out queries using LangGraph `Send` to execute `vector_search` operations concurrently [open_notebook/graphs/ask.py:112-140]().
3. **Synthesis**: The `write_final_answer` node combines partial responses into a final synthesized answer [open_notebook/graphs/ask.py:169-180]().
For details, see [Question Answering Workflow](#5.3).

Sources: [open_notebook/graphs/ask.py:65-180]()

### Transformation & Source Processing Workflows
Transformations (`open_notebook/graphs/transformation.py`) apply AI prompts to source content and save the output as `SourceInsight` records [open_notebook/graphs/transformation.py:27-96](). Source processing (`open_notebook/graphs/source.py`) coordinates document parsing, chunking, and embedding generation.
For details, see [Transformation Workflow](#5.4) and [Source Processing Workflow](#5.5).

Sources: [open_notebook/graphs/transformation.py:27-111]()

---

## 4. Async-Sync Bridge & Error Handling

Because LangGraph nodes often execute synchronously while Open Notebook's underlying AI provisioning and database clients are asynchronous, workflows employ bridge helpers [open_notebook/graphs/chat.py:38-51]() and utility functions [open_notebook/utils/text_utils.py:106-125]() to clean model outputs and handle extended thinking tags (``).

Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Chat["Notebook Chat Operation"]
        NL_Ask["Multi-Stage Ask / Search"]
        NL_Trans["Document Transformation"]
    end
    
    subgraph "Code Entity Space"
        GChat["open_notebook/graphs/chat.py:call_model_with_messages"]
        GAsk["open_notebook/graphs/ask.py:call_model_with_messages"]
        GTrans["open_notebook/graphs/transformation.py:run_transformation"]
        Provision["open_notebook/ai/provision.py:provision_langchain_model"]
        CleanUtils["open_notebook/utils/text_utils.py:clean_thinking_content"]
    end
    
    NL_Chat --> GChat
    NL_Ask --> GAsk
    NL_Trans --> GTrans
    
    GChat --> Provision
    GChat --> CleanUtils
    GAsk --> Provision
    GTrans --> Provision
    GTrans --> CleanUtils
```

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/graphs/ask.py:65-104](), [open_notebook/graphs/transformation.py:27-105](), [open_notebook/ai/provision.py](), [open_notebook/utils/text_utils.py:106-125]()

---

# Page: Workflow Architecture & StateGraph

# Workflow Architecture & StateGraph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/graphs/tools.py](open_notebook/graphs/tools.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)

</details>



This document covers the fundamental architecture of LangGraph workflows in Open Notebook. It explains the `StateGraph` pattern, state management, node/edge definitions, checkpointing mechanisms with `SqliteSaver`, and error resilience routines that form the foundation for all AI workflows in the system.

---

## Purpose and Scope

Open Notebook utilizes **LangGraph's StateGraph** as the core orchestration engine for multi-step AI tasks. These workflows handle user conversations, source-specific contextual chats, complex search-and-synthesis queries (`ask.py`), and AI transformations (`transformation.py`). 

The architecture guarantees:
1. **Persistent State**: Checkpointing conversational and workflow state to SQLite (`SqliteSaver`).
2. **Robust Error Handling**: Automatic classification of external provider errors and prevention of blank replies via `IncompleteGenerationError` [open_notebook/exceptions.py]().
3. **Turn Rollback**: Automatic purging of unanswered user prompts from checkpoints when a model call fails mid-turn [open_notebook/utils/graph_utils.py:24-42]().

Sources: [open_notebook/graphs/chat.py:1-105](), [open_notebook/graphs/ask.py:1-203](), [open_notebook/graphs/source_chat.py:1-233](), [open_notebook/graphs/transformation.py:1-111]()

---

## StateGraph Fundamentals

A `StateGraph` is a state machine where nodes represent computational steps, edges dictate transitions, and a shared state flows through with automatic persistence [open_notebook/graphs/chat.py:101-105]().

All graphs follow a modular design located under `open_notebook/graphs/`:
* `chat.py`: General conversation graph with message history (`agent_state` in [open_notebook/graphs/chat.py:101-105]()).
* `source_chat.py`: Source-focused context-aware chat (`source_chat_graph`).
* `ask.py`: Multi-step reasoning and parallel vector search pipeline (`ask_graph`).
* `transformation.py`: Content transformation pipeline (`agent_state` in [open_notebook/graphs/transformation.py:107-111]()).

Title: Workflow Graph Registry and Mapping
```mermaid
graph TB
    subgraph "Graph Module Space"
        GC["open_notebook.graphs.chat.graph"]
        GS["open_notebook.graphs.source_chat.source_chat_graph"]
        GA["open_notebook.graphs.ask.graph"]
        GT["open_notebook.graphs.transformation.graph"]
    end
    
    subgraph "Execution / Router Space"
        R_Chat["api/routers/chat.py"] --> GC
        R_Source["api/routers/source_chat.py"] --> GS
        R_Ask["api/routers/search.py"] --> GA
        R_Trans["open_notebook.domain.transformation"] --> GT
    end
```

Sources: [open_notebook/graphs/chat.py:94-105](), [open_notebook/graphs/transformation.py:107-111]()

---

## State Definition Patterns

State structures are defined using `TypedDict` for static type checking combined with runtime dictionary behavior [open_notebook/graphs/chat.py:22-28]().

Title: Workflow State Schema Hierarchy
```mermaid
graph TB
    subgraph "State Schemas (Code Space)"
        TD["TypedDict Base Class"]
        TS["ThreadState<br/>open_notebook/graphs/chat.py:22-28"]
        SCS["SourceChatState<br/>open_notebook/graphs/source_chat.py:26-34"]
        ATS["ThreadState (Ask)<br/>open_notebook/graphs/ask.py:55-62"]
        TTS["TransformationState<br/>open_notebook/graphs/transformation.py:20-25"]
        
        TD --> TS
        TD --> SCS
        TD --> ATS
        TD --> TTS
        
        TS --> TS_Msg["messages: Annotated[list, add_messages]"]
        TS --> TS_Notebook["notebook: Optional[Notebook]"]
        
        SCS --> SCS_Msg["messages: Annotated[list, add_messages]"]
        SCS --> SCS_Id["source_id: str"]
        
        ATS --> ATS_Quest["question: str"]
        ATS --> ATS_Strat["strategy: Strategy"]
        ATS --> ATS_Ans["answers: Annotated[list, operator.add]"]
        
        TTS --> TTS_In["input_text: str"]
        TTS --> TTS_Trans["transformation: Transformation"]
    end
```

### Annotated Reducer Patterns
* **`add_messages`**: Used in `ThreadState` and `SourceChatState` via `messages: Annotated[list, add_messages]` to append message objects correctly to conversation history [open_notebook/graphs/chat.py:23](), [open_notebook/graphs/source_chat.py:27]().
* **`operator.add`**: Used in `ask.py` via `answers: Annotated[list, operator.add]` to aggregate parallel results generated across fan-out search tasks [open_notebook/graphs/ask.py:58]().

Sources: [open_notebook/graphs/chat.py:22-28](), [open_notebook/graphs/source_chat.py:26-34](), [open_notebook/graphs/ask.py:55-62](), [open_notebook/graphs/transformation.py:20-25]()

---

## Node Implementation Patterns

Nodes encapsulate business logic, template rendering via `ai_prompter.Prompter` [open_notebook/graphs/chat.py:32](), AI model provisioning via `provision_langchain_model` [open_notebook/graphs/chat.py:45](), and response cleaning [open_notebook/graphs/chat.py:76-77]().

Title: Node Execution Flow for `call_model_with_messages`
```mermaid
graph LR
    subgraph "Code Entity Space"
        State["ThreadState"] --> Node["call_model_with_messages<br/>open_notebook/graphs/chat.py:30"]
        Node --> Prompt["Prompter(prompt_template='chat/system').render(data=state)<br/>open_notebook/graphs/chat.py:32"]
        Prompt --> Payload["SystemMessage + state.get('messages')<br/>open_notebook/graphs/chat.py:33"]
        Payload --> Prov["provision_langchain_model(...)<br/>open_notebook/graphs/chat.py:45"]
        Prov --> Invoke["model.invoke(payload)<br/>open_notebook/graphs/chat.py:73"]
        Invoke --> Extract["extract_text_content(...)<br/>open_notebook/utils/text_utils.py:128"]
        Extract --> Clean["clean_thinking_content(...)<br/>open_notebook/utils/text_utils.py:106"]
        Clean --> Check{"Non-empty?"}
        Check -- No --> Err["Raise IncompleteGenerationError<br/>open_notebook/graphs/chat.py:81"]
        Check -- Yes --> Out["Return {'messages': cleaned_message}<br/>open_notebook/graphs/chat.py:87"]
    end
```

### Async/Sync Bridging ("Loop-in-Thread")
Because LangGraph nodes can be invoked synchronously while `provision_langchain_model` is asynchronous, nodes wrap async execution using an event loop check and a `ThreadPoolExecutor` if an active event loop is detected [open_notebook/graphs/chat.py:38-71]().

### Empty Generation Protection
To prevent models from returning empty responses or spending their entire output budget on hidden reasoning blocks (e.g., ``), nodes check for blank contents after text extraction and cleaning, immediately raising an `IncompleteGenerationError` [open_notebook/graphs/chat.py:75-84](), [open_notebook/graphs/transformation.py:83-92]().

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/graphs/transformation.py:27-105](), [open_notebook/utils/text_utils.py:42-125]()

---

## Edge Types and Routing Patterns

Workflows use standard start/end edges and dynamic conditional routing:

| Edge Type | Code Pattern | Purpose | Example |
|-----------|--------------|---------|---------|
| Start Edge | `agent_state.add_edge(START, "agent")` | Entry transition | [open_notebook/graphs/chat.py:103]() |
| Terminal Edge | `agent_state.add_edge("agent", END)` | Exit transition | [open_notebook/graphs/chat.py:104]() |
| Dynamic Fan-Out | `Send("provide_answer", ...)` | Parallel query execution | [open_notebook/graphs/ask.py:112-125]() |

### The Ask Fan-Out Mechanism
In `ask.py`, the `trigger_queries` node returns a list of `Send` primitives to fan out execution across multiple `provide_answer` nodes concurrently [open_notebook/graphs/ask.py:112-125]().

Sources: [open_notebook/graphs/chat.py:101-105](), [open_notebook/graphs/ask.py:112-125]()

---

## Checkpointing and Persistence with SqliteSaver

State persistence is handled by `SqliteSaver` backed by an SQLite connection file configured with `check_same_thread=False` to accommodate multi-threaded access from FastAPI web workers [open_notebook/graphs/chat.py:95-105]().

Title: Persistence Architecture (`SqliteSaver`)
```mermaid
graph TB
    subgraph "Configuration & Storage"
        CFG["LANGGRAPH_CHECKPOINT_FILE<br/>open_notebook/config.py:14"] --> CONN["sqlite3.connect(..., check_same_thread=False)<br/>open_notebook/graphs/chat.py:95"]
        CONN --> SAVER["SqliteSaver(conn)<br/>open_notebook/graphs/chat.py:99"]
    end
    
    subgraph "Graph Compilation"
        SAVER --> COMP["agent_state.compile(checkpointer=memory)<br/>open_notebook/graphs/chat.py:105"]
    end
```

Sources: [open_notebook/graphs/chat.py:95-105](), [open_notebook/config.py:14]()

---

## Turn Rollback and Resilience

When a workflow turn fails (e.g., due to an `IncompleteGenerationError`), LangGraph's checkpointing records the initial user message before node execution. Open Notebook implements cleanup routines in `graph_utils.py` to discard unanswered messages, preventing duplicate prompts on user retry [open_notebook/utils/graph_utils.py:24-42]().

* `discard_unanswered_message`: Removes the pending user message from the thread state via `RemoveMessage` [open_notebook/utils/graph_utils.py:24-42]().
* `invoke_chat_turn`: Executes the graph turn in a protected wrapper, automatically rolling back the user message on unhandled exceptions [open_notebook/utils/graph_utils.py:44-61]().

Sources: [open_notebook/utils/graph_utils.py:24-61](), [tests/test_empty_model_reply.py:1-183]()

---

# Page: Chat Workflows

# Chat Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/utils/__init__.py](open_notebook/utils/__init__.py)
- [open_notebook/utils/context_builder.py](open_notebook/utils/context_builder.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [tests/test_ask_graph.py](tests/test_ask_graph.py)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document covers the two LangGraph-based chat workflows in Open Notebook: the general notebook chat workflow ([open_notebook/graphs/chat.py]()) and the source-specific chat workflow ([open_notebook/graphs/source_chat.py]()). These workflows handle conversational AI interactions with stateful message history, context management, persistent SQLite checkpointing, and robust error/empty-reply handling.

For information about the question-answering workflow with multi-step strategy generation, see **5.3 Question Answering Workflow**. For content transformation workflows, see **5.4 Transformation Workflow**. For general workflow architecture concepts, see **5.1 Workflow Architecture & StateGraph**.

Sources: [open_notebook/graphs/chat.py:1-105](), [open_notebook/graphs/source_chat.py:1-187]()

## Overview of Chat Systems

Open Notebook provides two distinct chat workflows built on LangGraph:

| Workflow | File | Purpose | Context Source |
|----------|------|---------|----------------|
| **General Chat** | [open_notebook/graphs/chat.py]() | Notebook-wide conversational AI | Optional notebook context, user-provided context |
| **Source Chat** | [open_notebook/graphs/source_chat.py]() | Source-focused conversational AI | Source content, insights, automatic context building |

Both workflows use LangGraph's `StateGraph` pattern combined with SQLite-based checkpointing (`SqliteSaver`) for persistent conversation history [open_notebook/graphs/chat.py:8-105](), [open_notebook/graphs/source_chat.py:8-9](). They share common patterns for asynchronous model provisioning from synchronous graph nodes, thinking content cleaning, and rolling back unanswered questions on generation failure.

Sources: [open_notebook/graphs/chat.py:1-105](), [open_notebook/graphs/source_chat.py:1-187]()

## General Chat Workflow (chat.py)

### ThreadState Structure

The general chat workflow uses `ThreadState` to manage conversation state across turns:

```python
class ThreadState(TypedDict):
    messages: Annotated[list, add_messages]
    notebook: Optional[Notebook]
    context: Optional[str]
    context_config: Optional[dict]
    model_override: Optional[str]
```

**State Fields:**
- `messages`: List of conversation messages with automatic merging via the `add_messages` reducer [open_notebook/graphs/chat.py:23]().
- `notebook`: Optional reference to the active notebook object [open_notebook/graphs/chat.py:24]().
- `context`: Optional text context provided by the user or system [open_notebook/graphs/chat.py:25]().
- `context_config`: Configuration dictionary for context retrieval [open_notebook/graphs/chat.py:26]().
- `model_override`: Optional model identifier string to override the default model [open_notebook/graphs/chat.py:27]().

Sources: [open_notebook/graphs/chat.py:22-28]()

### StateGraph Architecture

The general chat workflow is structured as a direct linear graph connecting `START` to the `agent` node and terminating at `END`:

```mermaid
graph "GeneralChatGraphArchitecture"
    START["START"] --> agent["call_model_with_messages<br/>(open_notebook/graphs/chat.py:30)"]
    agent --> END["END"]
    
    subgraph "State Management Layer"
        memory["SqliteSaver<br/>(LANGGRAPH_CHECKPOINT_FILE)"]
    end
    
    agent -.->|"checkpoint save/load"| memory
```

Sources: [open_notebook/graphs/chat.py:95-105](), [open_notebook/config.py:14]()

### Message Processing Pipeline

The `call_model_with_messages` function orchestrates prompt rendering, asynchronous model provisioning from synchronous execution contexts, model invocation, and validation against empty replies:

```mermaid
graph "ChatMessageProcessingPipeline"
    Start["ThreadState Input"] --> BuildPrompt["Build System Prompt<br/>Prompter('chat/system').render()"]
    BuildPrompt --> PreparePayload["Prepare Payload<br/>[SystemMessage + messages]"]
    PreparePayload --> GetModel["Resolve Model ID<br/>config.configurable.model_id or state.model_override"]
    
    GetModel --> CheckLoop{"Event Loop<br/>Running?"}
    CheckLoop -->|Yes| ThreadPool["ThreadPoolExecutor<br/>New Event Loop"]
    CheckLoop -->|No| AsyncRun["asyncio.run()"]
    
    ThreadPool --> Provision["provision_langchain_model()<br/>max_tokens=8192"]
    AsyncRun --> Provision
    
    Provision --> Invoke["model.invoke(payload)"]
    Invoke --> Extract["extract_text_content()<br/>Normalize structured formats"]
    Extract --> Clean["clean_thinking_content()<br/>Remove &lt;think&gt; tags"]
    Clean --> CheckEmpty{"Content Empty?<br/>(or only reasoning)"}
    CheckEmpty -->|Yes| RaiseError["Raise IncompleteGenerationError"]
    CheckEmpty -->|No| Result["Return Updated messages"]
```

Sources: [open_notebook/graphs/chat.py:30-87](), [open_notebook/utils/text_utils.py:128-153](), [open_notebook/utils/text_utils.py:106-125]()

## Source Chat Workflow (source_chat.py)

The source chat workflow is designed for focused interaction with an individual source document and its associated insights.

### SourceChatState Structure

```python
class SourceChatState(TypedDict):
    messages: Annotated[list, add_messages]
    source_id: str
    source: Optional[Source]
    insights: Optional[List[SourceInsight]]
    context: Optional[str]
    model_override: Optional[str]
    context_indicators: Optional[Dict[str, List[str]]]
```

**Key State Fields:**
- `source_id`: Mandatory identifier of the target source [open_notebook/graphs/source_chat.py:28]().
- `source`: Optional `Source` domain entity loaded during context assembly [open_notebook/graphs/source_chat.py:29]().
- `insights`: Optional list of `SourceInsight` domain objects [open_notebook/graphs/source_chat.py:30]().
- `context_indicators`: Tracks which source and insight IDs were utilized in the active prompt context [open_notebook/graphs/source_chat.py:33]().

Sources: [open_notebook/graphs/source_chat.py:26-34]()

### Context Building and Formatting

The workflow invokes `build_source_context` to assemble content and insights up to a token budget [open_notebook/graphs/source_chat.py:83-86]().

1. **Context Building**: Fetches the target source record and related insights through `build_source_context` [open_notebook/utils/context_builder.py:8-10]().
2. **Content Availability Check**: Validates whether text content is available via `_source_content_is_available` [open_notebook/graphs/source_chat.py:36-45]().
3. **Formatting**: Renders source content and markdown insights using `_format_source_context` [open_notebook/utils/context_builder.py:42-74]().
4. **Prompting**: Applies the `source_chat/system` template and provisions the LLM model with model override support [open_notebook/graphs/source_chat.py:146-166]().

Sources: [open_notebook/graphs/source_chat.py:36-166](), [open_notebook/utils/context_builder.py:42-74]()

## Implementation Details & Cross-Cutting Utilities

### Event Loop Bridging

Because LangGraph's `SqliteSaver` operates synchronously [open_notebook/graphs/chat.py:95-99](), model provisioning functions running inside graph nodes must safely handle environments where an event loop may already be running or absent. Both `chat.py` and `source_chat.py` check for running event loops and dispatch async provisioning via `concurrent.futures.ThreadPoolExecutor` when necessary [open_notebook/graphs/chat.py:39-71](), [open_notebook/graphs/source_chat.py:77-105]().

Sources: [open_notebook/graphs/chat.py:39-71](), [open_notebook/graphs/source_chat.py:77-105]()

### Thinking Content Cleaning

Open Notebook supports reasoning models (such as DeepSeek R1 or local variants) that emit internal thought blocks enclosed in `` tags or malformed variants. The `parse_thinking_content` and `clean_thinking_content` functions in `open_notebook/utils/text_utils.py` clean these responses:
- **Standard Tags**: Removes `` blocks [open_notebook/utils/text_utils.py:12-125]().
- **Malformed Tags**: Handles missing opening tags like `content</think>` [open_notebook/utils/text_utils.py:14]().
- **Size Guards**: Limits text processing to 100KB to protect against runaway inputs [open_notebook/utils/text_utils.py:70]().

Sources: [open_notebook/utils/text_utils.py:12-125](), [open_notebook/graphs/chat.py:75-87]()

### Failed Turn Rollback

When a model generation fails or returns an empty response (raising `IncompleteGenerationError`), LangGraph's checkpointing mechanism would ordinarily preserve the incoming user message in the thread state, causing subsequent retries to duplicate the question. Open Notebook addresses this with `invoke_chat_turn` and `discard_unanswered_message` in `open_notebook/utils/graph_utils.py`, which removes the unanswered message from the thread checkpoint on failure [open_notebook/utils/graph_utils.py:24-61]().

Sources: [open_notebook/utils/graph_utils.py:24-61](), [tests/test_empty_model_reply.py:1-183]()

## Code Entity Map & System Architecture

```mermaid
graph "ChatSystemToCodeMapping"
    subgraph "Natural Language & API Space"
        API_Chat["POST /api/chat/sessions/{id}"]:::system
        API_Source["POST /sources/{id}/chat/sessions"]:::system
    end

    subgraph "FastAPI Router Entity Space"
        RouterChat["api/routers/chat.py"]:::code
        RouterSource["api/routers/source_chat.py"]:::code
    end

    subgraph "LangGraph Workflow Entity Space"
        GraphChat["open_notebook/graphs/chat.py<br/>(chat_graph)"]:::code
        GraphSource["open_notebook/graphs/source_chat.py<br/>(source_chat_graph)"]:::code
    end

    subgraph "Core Domain & Utility Space"
        CallModelChat["call_model_with_messages()"]:::code
        CallModelSource["call_model_with_source_context()"]:::code
        ContextBuilder["open_notebook/utils/context_builder.py<br/>(build_source_context)"]:::code
        TextClean["open_notebook/utils/text_utils.py<br/>(clean_thinking_content)"]:::code
    end

    API_Chat --> RouterChat
    API_Source --> RouterSource
    RouterChat --> GraphChat
    RouterSource --> GraphSource
    GraphChat --> CallModelChat
    GraphSource --> CallModelSource
    CallModelSource --> ContextBuilder
    CallModelChat --> TextClean
    CallModelSource --> TextClean
```

### Key Component Reference

| System Component | Code Path | Description |
|---|---|---|
| General Chat Graph | [open_notebook/graphs/chat.py:101-105]() | Compiled StateGraph for notebook chat sessions |
| Source Chat Graph | [open_notebook/graphs/source_chat.py:26]() | Compiled StateGraph for source chat sessions |
| General Chat Node | [open_notebook/graphs/chat.py:30-87]() | `call_model_with_messages` execution node |
| Source Chat Node | [open_notebook/graphs/source_chat.py:48-66]() | `call_model_with_source_context` execution node |
| Context Builder | [open_notebook/utils/context_builder.py:1-512]() | Assembles and budgets context for source and chat sessions |
| Text Utilities | [open_notebook/utils/text_utils.py:1-153]() | Thinking block parsers and text extraction helpers |
| Graph Utilities | [open_notebook/utils/graph_utils.py:1-61]() | Turn invocation and rollback handlers |

Sources: [open_notebook/graphs/chat.py:30-105](), [open_notebook/graphs/source_chat.py:26-66](), [open_notebook/utils/context_builder.py:1-512](), [open_notebook/utils/text_utils.py:1-153](), [open_notebook/utils/graph_utils.py:1-61]()

---

# Page: Question Answering Workflow

# Question Answering Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md](docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md)
- [frontend/src/components/search/NotebookScopeSelector.test.tsx](frontend/src/components/search/NotebookScopeSelector.test.tsx)
- [frontend/src/components/search/NotebookScopeSelector.tsx](frontend/src/components/search/NotebookScopeSelector.tsx)
- [frontend/src/lib/api/client.ts](frontend/src/lib/api/client.ts)
- [frontend/src/lib/api/search.ts](frontend/src/lib/api/search.ts)
- [frontend/src/lib/hooks/use-ask.test.tsx](frontend/src/lib/hooks/use-ask.test.tsx)
- [frontend/src/lib/hooks/use-ask.ts](frontend/src/lib/hooks/use-ask.ts)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)

</details>



## Purpose and Scope

This document describes the Q&A workflow implementation centered around `ask_graph`, which enables users to ask complex questions across their research knowledge base. The workflow employs a multi-step approach consisting of strategy generation, parallel search execution with notebook scoping, and structured answer synthesis. It leverages LangGraph's parallel routing capabilities (`Send`) to dispatch concurrent semantic searches and aggregates partial outputs into a cohesive response with verifiable source citations.

The workflow is primarily defined in `[open_notebook/graphs/ask.py]()` and exposed via the SSE-streaming endpoint in `[api/routers/search.py]()`.

Sources: `[open_notebook/graphs/ask.py:1-203]()`, `[api/routers/search.py:77-138]()`

---

## Workflow Overview

The question answering workflow follows a three-phase pipeline:
1. **Strategy Generation**: Analyzes the natural language question to produce a structured `Strategy` containing search terms and extraction instructions.
2. **Parallel Search Execution**: Fan-outs concurrent vector searches against the database using the `Send` API.
3. **Answer Synthesis**: Merges all partial extractions via an accumulator into a final, comprehensive response.

### System to Code Entity Mapping

The following diagram bridges the high-level conceptual phases to the concrete Python functions and graph nodes in the codebase.

```mermaid
graph TB
    UserQuestion["UserQuestion"]
    
    subgraph "Phase1StrategyGeneration"
        AgentNode["call_model_with_messages<br/>(ask.py:65)"]
        Prompter1["Prompter('ask/entry')<br/>(ask.py:70)"]
        StrategyModel["provision_langchain_model<br/>(ask.py:73)"]
        StrategyOutput["StrategyModel<br/>(ask.py:47)"]
    end
    
    subgraph "Phase2ParallelExecution"
        TriggerNode["trigger_queries<br/>(ask.py:112)"]
        ProvideAnswerNode["provide_answer<br/>(ask.py:128)"]
        VectorSearch["vector_search<br/>(notebook.py:13)"]
        AnswerModel["provision_langchain_model<br/>(ask.py:149)"]
    end
    
    subgraph "Phase3Synthesis"
        FinalAnswerNode["write_final_answer<br/>(ask.py:169)"]
        FinalModel["provision_langchain_model<br/>(ask.py:172)"]
        FinalAnswer["final_content<br/>(ask.py:179)"]
    end
    
    UserQuestion --> AgentNode
    AgentNode --> Prompter1
    Prompter1 --> StrategyModel
    StrategyModel --> StrategyOutput
    StrategyOutput --> TriggerNode
    
    TriggerNode -- "Send" --> ProvideAnswerNode
    ProvideAnswerNode --> VectorSearch
    VectorSearch --> AnswerModel
    AnswerModel -- "Annotated[list, operator.add]" --> FinalAnswerNode
    
    FinalAnswerNode --> FinalModel
    FinalModel --> FinalAnswer
```
**Diagram: Question Answering Workflow Overview**

Sources: `[open_notebook/graphs/ask.py:65-180]()`, `[open_notebook/domain/notebook.py:13]()`

---

## State Structures

Data flows through the graph using typed dictionaries and Pydantic validation structures.

### ThreadState & SubGraphState

| State Class | Key Fields | Description |
| :--- | :--- | :--- |
| `ThreadState` | `question`, `strategy`, `answers`, `notebook_ids` | Primary state for the main graph; `answers` uses `operator.add` to accumulate parallel results. |
| `SubGraphState` | `question`, `term`, `instructions`, `results`, `ids`, `notebook_ids` | Payload for individual parallel search branches spawned via `Send`. |
| `Strategy` | `reasoning`, `searches` | Pydantic model parsed from the strategy LLM output, containing up to 5 `Search` definitions. |
| `Search` | `term`, `instructions` | Individual query term and specific extraction guidance for workers. |

Sources: `[open_notebook/graphs/ask.py:30-63]()`

---

## Phase 1: Strategy Generation

The `call_model_with_messages` node acts as the planning engine. It accepts the `ThreadState`, renders the prompt using `[prompts/ask/entry.jinja]()`, and invokes a structured model.

1. **Prompt & Parser**: Uses `PydanticOutputParser` configured for the `Strategy` schema `[open_notebook/graphs/ask.py:67-72]`.
2. **Model Provisioning**: Requests a model with JSON structured output support (`max_tokens=8192`, matching `ASK_MAX_TOKENS`) `[open_notebook/graphs/ask.py:73-79]`.
3. **Thinking Clean-up & Safety**: Strips `<think>` tags using `clean_thinking_content` and validates that search terms exist. If a reasoning model exhausts its token budget on thinking and returns empty terms, an `ExternalServiceError` is raised rather than proceeding with blank searches `[open_notebook/graphs/ask.py:82-102]()`.

Sources: `[open_notebook/graphs/ask.py:65-110]()`, `[open_notebook/utils/text_utils.py:106-125]()`

---

## Phase 2: Parallel Search Execution

LangGraph's map-reduce pattern is implemented using the `Send` utility in `trigger_queries`.

### Query Fan-Out
The `trigger_queries` function iterates over `state["strategy"].searches`, producing a list of `Send` commands routed to the `provide_answer` node `[open_notebook/graphs/ask.py:112-125]()`. Each sub-task forwards the optional `notebook_ids` scope (`#574`, `#87`) to isolate searches to specific notebooks.

### Semantic Search & Sub-Extraction
The `provide_answer` node executes the following operations:
1. Calls `vector_search` with the specific search term, limit=10, and notebook scoping filters `[open_notebook/graphs/ask.py:134-140]()`.
2. Formats results and renders `[prompts/ask/query_process.jinja]()` to guide the worker model in extracting relevant facts while referencing document IDs `[open_notebook/graphs/ask.py:143-154]()`.
3. Cleans the response and returns partial answers accumulated into `ThreadState["answers"]` `[open_notebook/graphs/ask.py:155-161]()`.

Sources: `[open_notebook/graphs/ask.py:112-167]()`, `[open_notebook/domain/notebook.py:13]()`

---

## Phase 3: Answer Synthesis

Once all parallel search worker nodes finish, the accumulated `answers` are combined.

The `write_final_answer` node invokes the final synthesis model:
1. Renders `[prompts/ask/final_answer.jinja]` passing all partial answers and original strategy reasoning `[open_notebook/graphs/ask.py:171]()`.
2. Enforces citation rules so that the final answer correctly preserves source identifiers (`source:`, `note:`, `insight:`).
3. Produces `final_answer` which is returned to the graph state `[open_notebook/graphs/ask.py:172-180]()`.

Sources: `[open_notebook/graphs/ask.py:169-203]()`

---

## Graph Topology and API Streaming

The workflow compiles into a directed graph where control flows from the entry agent to parallel workers and finally to the synthesizer.

```mermaid
graph LR
    STARTNode([START])
    AgentNode["agent<br/>(call_model_with_messages)"]
    ProvideAnswerNode["provide_answer"]
    FinalAnswerNode["write_final_answer"]
    ENDNode([END])

    STARTNode --> AgentNode
    AgentNode -- "trigger_queries<br/>(Send)" --> ProvideAnswerNode
    ProvideAnswerNode --> FinalAnswerNode
    FinalAnswerNode --> ENDNode
```
**Diagram: LangGraph Topology for Question Answering**

Sources: `[open_notebook/graphs/ask.py:180-203]()`

### Streaming Integration
The API router exposes this workflow via `stream_ask_response` in `[api/routers/search.py]()`, which streams graph execution chunks as Server-Sent Events (SSE). The frontend custom hook `useAsk` (`[frontend/src/lib/hooks/use-ask.ts]()`) reads these events and updates the UI state in real time.

```mermaid
graph LR
    subgraph "FrontendSpace"
        UI["useAsk<br/>(use-ask.ts:108)"] --> Fetch["searchApi.askKnowledgeBase<br/>(search.ts:13)"]
    end
    subgraph "BackendAPISpace"
        Fetch --> Route["ask_knowledge_base<br/>(search.py:141)"]
        Route --> Stream["stream_ask_response<br/>(search.py:77)"]
    end
    subgraph "LangGraphEngine"
        Stream --> Graph["ask_graph.astream<br/>(search.py:90)"]
    end
    Stream -- "SSE events" --> UI
```
**Diagram: API Streaming & Frontend Integration**

Sources: `[api/routers/search.py:77-138]()`, `[frontend/src/lib/hooks/use-ask.ts:108-201]()`, `[frontend/src/lib/api/search.ts:13-51]()`

---

## Model Configuration & Token Budgets

Granular configuration allows selecting distinct models for each phase via `RunnableConfig` parameters:

| Config Key | Default Role | Code Reference |
| :--- | :--- | :--- |
| `strategy_model` | Planning & Strategy generation | `[open_notebook/graphs/ask.py:75]()` |
| `answer_model` | Worker sub-query extraction | `[open_notebook/graphs/ask.py:151]()` |
| `final_answer_model` | Final answer synthesis | `[open_notebook/graphs/ask.py:174]()` |

All models share an output token budget defined by `ASK_MAX_TOKENS = 8192` to prevent truncation during reasoning and token-dense generations `[open_notebook/graphs/ask.py:27]()`.

Sources: `[open_notebook/graphs/ask.py:27-176]()`

---

# Page: Transformation Workflow

# Transformation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/3-USER-GUIDE/transformations.md](docs/3-USER-GUIDE/transformations.md)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)

</details>



## Purpose and Scope

This document details the transformation workflow implemented via the `transformation.py` LangGraph state machine. This workflow applies AI-powered prompt transformations to source content or arbitrary text inputs, producing structured outputs known as insights (e.g., summaries, key takeaways, or custom analyses). 

The transformation workflow operates as a single-pass processing node within background job pipelines or manual user-triggered operations.

Sources: [open_notebook/graphs/transformation.py:1-111]()

---

## Workflow Overview

The transformation workflow uses a linear LangGraph `StateGraph` executing a single functional node (`agent`). It processes text through an LLM provider and optionally persists the resulting analysis as a `SourceInsight` attached to a `Source` entity.

### Key Capabilities
- **Dual Input Handling**: Accepts either a `Source` domain object (extracting `full_text`) or raw `input_text`.
- **Model Provisioning**: Dynamically provisions language models using `provision_langchain_model`, honoring per-transformation model selections or system defaults.
- **Prompt Templating**: Renders instructions via the `ai_prompter` framework using the `transformation/execute` Jinja template.
- **Completion Validation**: Inspects model metadata (`finish_reason`, `stop_reason`, `done_reason`) to catch truncated generations before persistence.
- **Thinking Token Stripping**: Cleans internal model reasoning (e.g., `` tags) from responses.
- **Automatic Persistence**: Automatically appends generated output to the source via `source.add_insight()` when a source object is present.

Sources: [open_notebook/graphs/transformation.py:27-105](), [prompts/transformation/execute.jinja:1-6]()

---

## Workflow State Definition

State management is handled through a `TypedDict` named `TransformationState` that tracks the input parameters, entity associations, and final output.

| Field | Type | Description |
| :--- | :--- | :--- |
| `input_text` | `str` | The raw text to be transformed (optional if `source` is provided). |
| `source` | `Source` | The target `Source` domain entity. |
| `transformation` | `Transformation` | The transformation definition containing prompt instructions and title. |
| `output` | `str` | The final cleaned text generated by the AI model. |

Sources: [open_notebook/graphs/transformation.py:20-25]()

---

## Graph Architecture

The workflow graph consists of a single execution node (`agent`) bound between `START` and `END`.

### Natural Language to Code Entity Mapping
This diagram bridges user-facing transformation concepts with the underlying code functions and classes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPromptInstructions"]
        SourceContent["SourceFullText"]
    end

    subgraph "CodeEntitySpace"
        State["TransformationState"]
        Node["run_transformation"]
        PrompterInstance["Prompter.render()"]
        ModelProvision["provision_langchain_model"]
        InsightMethod["source.add_insight"]
    end

    UserPrompt --> State
    SourceContent --> State
    State --> Node
    Node --> PrompterInstance
    PrompterInstance --> ModelProvision
    ModelProvision --> InsightMethod
```

Sources: [open_notebook/graphs/transformation.py:20-96]()

### StateGraph State Machine
The graph compiled via LangGraph executes a straightforward direct path.

```mermaid
graph LR
    START["START"] --> agent["agent"]
    agent --> END["END"]
```

Sources: [open_notebook/graphs/transformation.py:107-111]()

---

## Transformation Execution Logic

The execution of transformations is managed by `run_transformation`, which implements validation, prompt rendering, model invocation, and error handling.

### 1. Content Resolution
The workflow checks whether `input_text` is provided; if absent, it falls back to `source.full_text`. If neither exists or the text is empty, an `InvalidInputError` is raised to prevent generating hallucinations on empty data.

Sources: [open_notebook/graphs/transformation.py:27-41]()

### 2. Prompt Assembly
Instructions are extracted from `transformation.prompt`. The system prompt is rendered using the `ai_prompter` framework with the `transformation/execute` template, combining instructions and system state.

Sources: [open_notebook/graphs/transformation.py:42-57](), [prompts/transformation/execute.jinja:1-6]()

### 3. Model Provisioning and Invocation
The graph invokes `provision_langchain_model` with a token limit of `8192`. It passes the system and human message payload to the model chain via `chain.ainvoke(payload)`.

Sources: [open_notebook/graphs/transformation.py:59-70]()

### 4. Termination and Quality Validation
Response metadata is inspected for termination flags (`finish_reason`, `stop_reason`, `done_reason`). If token limits were reached (`length`, `max_tokens`), an `IncompleteGenerationError` is raised. Thinking tags are cleaned via `clean_thinking_content`, and empty responses trigger an error.

Sources: [open_notebook/graphs/transformation.py:72-92]()

### 5. Persistence and Error Classification
If a `Source` object is present, `source.add_insight(transformation.title, cleaned_content)` is called. Any unexpected exceptions are intercepted and classified using `classify_error`.

Sources: [open_notebook/graphs/transformation.py:94-105]()

---

## Jinja Prompt Templates

Transformations rely on developer-authored Jinja templates located in the `prompts/` directory to structure instructions safely without evaluating user input as template code.

```jinja
{{ instructions }}

# MATH FORMATTING

When showing math, write display math as $$...$$ and inline math as $...$ so formulas render properly. Only use fenced ```latex code blocks when the user explicitly asks for the LaTeX source itself.

# INPUT
```

Sources: [prompts/transformation/execute.jinja:1-6](), [open_notebook/graphs/transformation.py:42-57]()

---

## Key Functions and Classes

### TransformationState
A `TypedDict` schema representing the inputs and outputs of the transformation state machine.

Sources: [open_notebook/graphs/transformation.py:20-25]()

### run_transformation
The primary async node function executing content resolution, prompt compilation, LLM execution, response cleaning, and insight saving.

Sources: [open_notebook/graphs/transformation.py:27-105]()

### graph
The compiled `StateGraph` object exporting the runnable workflow.

Sources: [open_notebook/graphs/transformation.py:107-111]()

---

# Page: Source Processing Workflow

# Source Processing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/embedding_commands.py](commands/embedding_commands.py)
- [commands/source_commands.py](commands/source_commands.py)
- [docs/7-DEVELOPMENT/credentials.md](docs/7-DEVELOPMENT/credentials.md)
- [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)
- [docs/7-DEVELOPMENT/decisions/README.md](docs/7-DEVELOPMENT/decisions/README.md)
- [open_notebook/domain/content_settings.py](open_notebook/domain/content_settings.py)
- [open_notebook/graphs/source.py](open_notebook/graphs/source.py)
- [tests/test_content_core_errors.py](tests/test_content_core_errors.py)
- [tests/test_content_core_integration.py](tests/test_content_core_integration.py)
- [tests/test_embed_source_partial_cleanup.py](tests/test_embed_source_partial_cleanup.py)
- [tests/test_graphs.py](tests/test_graphs.py)
- [tests/test_source_deleted_before_processing.py](tests/test_source_deleted_before_processing.py)

</details>



## Purpose and Scope

This document provides complete technical documentation of the source processing workflow, which is the core pipeline for ingesting and analyzing content in Open Notebook. The workflow handles extraction of content from URLs, uploaded files, or raw text via `content-core`; saves it to the database; generates embeddings for semantic search; and applies AI transformations to generate insights.

The source processing workflow is orchestrated by the `source_graph` LangGraph workflow [open_notebook/graphs/source.py:8-11](), invoked through the `process_source_command` [commands/source_commands.py:44-63]() which is submitted by the Sources API endpoints [api/routers/sources.py:279-548]().

**Sources:** [open_notebook/graphs/source.py:1-168](), [commands/source_commands.py:44-171]()

---

## Workflow Overview

The source processing workflow consists of four major stages:

1.  **API Entry**: User submits source via HTTP endpoint with content (URL/file/text) [api/routers/sources.py:279-347]().
2.  **Command Orchestration**: Processing is queued via the `surreal-commands` job queue system using `process_source_command` [commands/source_commands.py:44-63]().
3.  **Graph Execution**: LangGraph workflow extracts content and applies transformations [open_notebook/graphs/source.py:8-11]().
4.  **Post-Processing**: Embeddings are generated via background embedding commands and status is tracked [commands/embedding_commands.py:145-210]().

The workflow supports multiple ingestion modalities including links, uploads, and raw text.

**Sources:** [commands/source_commands.py:44-171](), [open_notebook/graphs/source.py:1-168]()

---

## End-to-End Processing Flow

The following diagram illustrates the complete flow from API request to final database state:

### Diagram: Complete Source Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant API as "POST /sources<br/>(sources.py)"
    participant Worker as "surreal-commands-worker"
    participant SourceGraph as "source_graph<br/>(source.py)"
    participant ContentCore as "extract_content()<br/>(content-core)"
    participant TransformGraph as "transform_graph<br/>(transformation.py)"
    participant SurrealDB as "SurrealDB"

    User->>API: "POST /sources<br/>{type, url/file/content,<br/>transformations, embed}"
    
    API->>SurrealDB: "Create Source record"
    
    API->>SurrealDB: "submit_command('process_source')"
    API-->>User: "202 Accepted<br/>{source_id, command_id}"
    
    Worker->>Worker: "process_source_command()"
    Worker->>SourceGraph: "ainvoke(SourceState)"
    
    SourceGraph->>SourceGraph: "content_process node"
    SourceGraph->>ContentCore: "extract_content()"
    ContentCore-->>SourceGraph: "ExtractionOutput"
    
    SourceGraph->>SourceGraph: "save_source node"
    SourceGraph->>SurrealDB: "Source.save()"
    
    opt Embedding Enabled
        SourceGraph->>SurrealDB: "Source.vectorize()<br/>submits 'embed_source'"
    end
    
    opt Transformations Requested
        par For Each Transformation
            SourceGraph->>SourceGraph: "trigger_transformations edge"
            SourceGraph->>SourceGraph: "transform_content node"
            SourceGraph->>TransformGraph: "transform_graph.ainvoke()"
            TransformGraph-->>SourceGraph: "Generated insight"
            SourceGraph->>SurrealDB: "Source.add_insight()"
        end
    end
    
    Worker->>SurrealDB: "Update Command Status"
```

**Sources:** [open_notebook/graphs/source.py:1-168](), [commands/source_commands.py:44-171]()

---

## Source Graph State Machine

The `source_graph` is a compiled `StateGraph` that orchestrates content extraction, saving, vectorization, and transformation pipelines.

### Diagram: Source Graph Nodes and Edges

```mermaid
graph TB
    START(("START"))
    ContentProcess["content_process<br/>(extract_content)"]
    SaveSource["save_source<br/>(Source.save + vectorize)"]
    TriggerTransformations{"trigger_transformations<br/>(Conditional Edge)"}
    TransformContent["transform_content<br/>(transform_graph.ainvoke)"]
    END(("END"))
    
    START --> ContentProcess
    ContentProcess --> SaveSource
    SaveSource --> TriggerTransformations
    TriggerTransformations -->|"Send() per transformation"| TransformContent
    TriggerTransformations -->|"Empty list"| END
    TransformContent --> END
```

**Sources:** [open_notebook/graphs/source.py:8-13]()

### State Definition

The `SourceState` TypedDict defines the workflow state managed across nodes [open_notebook/graphs/source.py:46-57]():

```python
class SourceState(TypedDict):
    content_state: Dict[str, Any]
    extraction: ExtractionOutput
    apply_transformations: List[Transformation]
    source_id: str
    notebook_ids: List[str]
    source: Source
    transformation: Annotated[list, operator.add]
    embed: bool
```

**Sources:** [open_notebook/graphs/source.py:46-57]()

---

## Content Extraction and Saving

### Content Extraction Node & Engine Resolution
The `content_process` node extracts content utilizing `content-core` [open_notebook/graphs/source.py:6-8, 160-168](). It evaluates configured processing engines through `_usable_engine()` [open_notebook/graphs/source.py:64-83](). If an opt-in runtime such as Docling or Crawl4AI is selected in `ContentSettings` but its corresponding environment flag (`OPEN_NOTEBOOK_ENABLE_DOCLING`, etc.) is missing, it automatically falls back to `"auto"` to prevent hard failures [open_notebook/graphs/source.py:64-83]().

### Typed Error Handling
Content-core raises typed exceptions (`cc.NoTranscriptFound`, `cc.NetworkError`, `cc.NotFoundError`, etc.) [open_notebook/graphs/source.py:99-158](). The `_extraction_error()` utility maps these exceptions to user-facing permanent `ValueError` failures while isolating raw diagnostics (such as local file paths or proxy credentials) to worker logs [open_notebook/graphs/source.py:99-158]().

**Sources:** [open_notebook/graphs/source.py:6-8, 64-168](), [open_notebook/domain/content_settings.py:1-47]()

---

## Vectorization and Embeddings

Embedding generation transforms raw text blocks and chunks into vector representations stored in SurrealDB.

### Diagram: Natural Language to Code Entity Space (Embeddings)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Doc["RawDocumentText"]
        Insight["GeneratedInsight"]
        Note["UserNoteContent"]
    end

    subgraph "CodeEntitySpace"
        Chunker["chunk_text()<br/>(chunking.py)"]
        Batcher["generate_embeddings()<br/>(embedding.py)"]
        Pooler["mean_pool_embeddings()<br/>(embedding.py)"]
        E_Source["embed_source_command<br/>(embedding_commands.py)"]
        E_Note["embed_note_command<br/>(embedding_commands.py)"]
        E_Insight["embed_insight_command<br/>(embedding_commands.py)"]
    end

    Doc --> Chunker
    Chunker --> E_Source
    E_Source --> Batcher
    
    Insight --> Pooler
    Pooler --> E_Insight
    E_Insight --> Batcher
    
    Note --> Pooler
    Pooler --> E_Note
    E_Note --> Batcher
```

**Sources:** [commands/embedding_commands.py:52-143](), [open_notebook/utils/chunking.py:1-124]()

### Processing Logic and Atomicity
1.  **Chunking & Detection**: Content is analyzed by `detect_content_type` and split using token-aware chunkers [commands/embedding_commands.py:24-25]().
2.  **Batch Insertion**: Embeddings are written in batches (`repo_insert`). To prevent partial writes on transaction or network failures, existing embeddings are scoped and cleaned up safely [tests/test_embed_source_partial_cleanup.py:1-121]().

**Sources:** [commands/embedding_commands.py:1-210](), [tests/test_embed_source_partial_cleanup.py:1-121]()

---

## Transformation and Insights

Transformations apply AI prompts across extracted source text chunks using LangGraph's `Send` mechanism [open_notebook/graphs/source.py:11-19]().

### Diagram: Natural Language to Code Entity Space (Transformations)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SourceText["ExtractedSourceText"]
        PromptTpl["JinjaPromptTemplate"]
        OutputInsight["AIInsightSummary"]
    end

    subgraph "CodeEntitySpace"
        SendPrim["Send()<br/>(source.py)"]
        TransformGraph["transform_graph<br/>(transformation.py)"]
        RunTrans["run_transformation()<br/>(transformation.py)"]
        AddInsight["Source.add_insight()<br/>(notebook.py)"]
    end

    SourceText --> SendPrim
    SendPrim --> TransformGraph
    PromptTpl --> RunTrans
    TransformGraph --> RunTrans
    RunTrans --> OutputInsight
    OutputInsight --> AddInsight
```

**Sources:** [open_notebook/graphs/source.py:11-19](), [tests/test_graphs.py:106-186]()

**Sources:** [open_notebook/graphs/source.py:11-19](), [tests/test_graphs.py:106-186]()

---

## Retry and Error Handling

The processing workflow handles failures via structured retry policies:
-   **`process_source`**: Configured with up to 15 attempts using exponential jitter to resolve SurrealDB transaction conflicts, while immediately stopping on permanent validation/not-found errors via `stop_on` [commands/source_commands.py:44-63]().
-   **Record Deletion Checks**: If a source or transformation record is deleted prior to processing, `NotFoundError` is caught and converted to a permanent `ValueError` to prevent background worker starvation [commands/source_commands.py:78-108](), [tests/test_source_deleted_before_processing.py:1-178]().

**Sources:** [commands/source_commands.py:44-171](), [tests/test_source_deleted_before_processing.py:1-178]()

---

# Page: Content Processing

# Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/domain/content_settings.py](open_notebook/domain/content_settings.py)
- [open_notebook/domain/provider_config.py](open_notebook/domain/provider_config.py)
- [open_notebook/graphs/source.py](open_notebook/graphs/source.py)
- [open_notebook/utils/chunking.py](open_notebook/utils/chunking.py)
- [open_notebook/utils/embedding.py](open_notebook/utils/embedding.py)
- [tests/test_chunking.py](tests/test_chunking.py)
- [tests/test_content_core_errors.py](tests/test_content_core_errors.py)
- [tests/test_content_core_integration.py](tests/test_content_core_integration.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_graphs.py](tests/test_graphs.py)

</details>



## Purpose and Scope

Content Processing in Open Notebook manages the complete lifecycle of ingesting raw data, extracting structured text, chunking, embedding, running AI transformations, and enabling multi-modal search. This page serves as a high-level parent guide linking to specialized child subsystems.

For detailed technical documentation, refer to the child pages:
- For source creation, file uploads, and job queue management, see [Source Management](#6.1).
- For text splitting strategies and context assembly, see [Text Chunking & Context Building](#6.2).
- For vector generation, batching, and embedding commands, see [Vectorization & Embeddings](#6.3).
- For AI-driven insight extraction, see [Transformations & Insights](#6.4).
- For text and semantic search APIs, see [Search & Retrieval](#6.5).

---

## 1. Source Ingestion & Management

The system ingests content from three primary modalities (`link`, `upload`, `text`) [open_notebook/graphs/source.py:46-57](). Ingestion is orchestrated either synchronously within the API request lifecycle or asynchronously via background workers using `surreal_commands` [open_notebook/graphs/source.py:160-168](). Content settings like `ContentSettings` define default processing engines such as `content_core` extractors [open_notebook/domain/content_settings.py:8-15]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction[""User Uploads File Or URL"" ]
    end
    subgraph "CodeEntitySpace"
        Router[""api/routers/sources.py"" ]
        Graph[""open_notebook/graphs/source.py:content_process"" ]
        Core[""content_core.extract_content"" ]
        ModelMgr[""open_notebook/ai/models.ModelManager"" ]
    end
    UserAction --> Router
    Router --> Graph
    Graph --> ModelMgr
    Graph --> Core
```
Sources:
- [open_notebook/graphs/source.py:160-168]()
- [open_notebook/domain/content_settings.py:8-15]()

For comprehensive details on source tracking, retries, and file handling, see [Source Management](#6.1).

---

## 2. Text Chunking & Context Building

Extracted text is split into semantic chunks prior to vectorization using content-type-aware splitters [open_notebook/utils/chunking.py:127-133](). Configuration is governed by environment variables such as `OPEN_NOTEBOOK_CHUNK_SIZE`, `OPEN_NOTEBOOK_CHUNK_OVERLAP`, and `OPEN_NOTEBOOK_MIN_CHUNK_SIZE` [open_notebook/utils/chunking.py:33-112]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawText[""Raw Extracted Document"" ]
    end
    subgraph "CodeEntitySpace"
        Detector[""open_notebook/utils/chunking.py:detect_content_type"" ]
        Splitter[""open_notebook/utils/chunking.py:chunk_text"" ]
        TokenUtils[""open_notebook/utils/token_utils.token_count"" ]
    end
    RawText --> Detector
    Detector --> Splitter
    Splitter --> TokenUtils
```
Sources:
- [open_notebook/utils/chunking.py:33-133]()
- [open_notebook/utils/token_utils.py:1-25]()

For details on chunking heuristics and context construction, see [Text Chunking & Context Building](#6.2).

---

## 3. Vectorization & Embeddings

Once text is chunked, vectors are generated in batches via `generate_embeddings()` using the active embedding model configured in `ModelManager` [open_notebook/utils/embedding.py:106-138](). Large texts or multi-chunk documents are synthesized using `mean_pool_embeddings()` [open_notebook/utils/embedding.py:50-104]().

Sources:
- [open_notebook/utils/embedding.py:50-138]()

For implementation specifics on batch limits, retry logic, and rebuild tools, see [Vectorization & Embeddings](#6.3).

---

## 4. Transformations & Insights

Post-ingestion and vectorization, the pipeline can apply declarative AI transformations via LangGraph workflows (`transform_graph`) [open_notebook/graphs/source.py:19-27](). Outputs are stored as structured insights linked to the source entity.

Sources:
- [open_notebook/graphs/source.py:19-27]()
- [tests/test_graphs.py:106-185]()

For transformation schema definitions and execution patterns, see [Transformations & Insights](#6.4).

---

## 5. Search & Retrieval

Stored chunks, insights, and notes form the basis of the retrieval system, which supports full-text SurrealDB keyword queries alongside cosine similarity vector searches.

Sources:
- [open_notebook/database/migrations/10.surrealql:5-9]()

For query construction, notebook scoping, and ranking logic, see [Search & Retrieval](#6.5).

---

# Page: Source Management

# Source Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/podcast_service.py](api/podcast_service.py)
- [api/routers/sources.py](api/routers/sources.py)
- [commands/embedding_commands.py](commands/embedding_commands.py)
- [commands/source_commands.py](commands/source_commands.py)
- [docs/3-USER-GUIDE/adding-sources.md](docs/3-USER-GUIDE/adding-sources.md)
- [docs/3-USER-GUIDE/api-configuration.md](docs/3-USER-GUIDE/api-configuration.md)
- [docs/3-USER-GUIDE/content-processing-engines.md](docs/3-USER-GUIDE/content-processing-engines.md)
- [docs/3-USER-GUIDE/index.md](docs/3-USER-GUIDE/index.md)
- [docs/7-DEVELOPMENT/credentials.md](docs/7-DEVELOPMENT/credentials.md)
- [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)
- [docs/7-DEVELOPMENT/decisions/README.md](docs/7-DEVELOPMENT/decisions/README.md)
- [tests/test_config_endpoint_no_leak.py](tests/test_config_endpoint_no_leak.py)
- [tests/test_embed_source_partial_cleanup.py](tests/test_embed_source_partial_cleanup.py)
- [tests/test_error_message_sanitization.py](tests/test_error_message_sanitization.py)
- [tests/test_source_deleted_before_processing.py](tests/test_source_deleted_before_processing.py)
- [tests/test_sources_api.py](tests/test_sources_api.py)

</details>



## Purpose and Scope

This document details the source management subsystem in Open Notebook, responsible for ingesting, validating, processing, and maintaining references for external content. It covers the API ingestion routes (`api/routers/sources.py`), file safety mechanisms, domain models (`open_notebook/domain/notebook.py`), asynchronous background execution via `surreal-commands` (`commands/source_commands.py`), error sanitization, and notebook associations.

Sources: [api/routers/sources.py:1-46](), [commands/source_commands.py:1-68](), [open_notebook/domain/notebook.py:17-115]()

---

## Source Ingestion & Types

Open Notebook accepts three content ingestion modalities through `api/routers/sources.py`: **links** (URLs), **uploads** (files), and **text** (direct input). Each path initializes a `Source` domain record linked to zero or more notebooks [api/routers/sources.py:187-200]().

### 1. Link Sources (URLs)
Links capture remote web pages or video transcripts.
- **Validation**: Incoming URLs pass through `api/credentials.py:validate_url()` for SSRF protection and scheme validation [api/routers/credentials.py:48]().
- **Asset Mapping**: The target URL is stored inside an `Asset` object (`asset.url`) linked directly to the `Source` record [open_notebook/domain/notebook.py:89-92]().

### 2. Upload Sources (Files)
Files uploaded via multipart form data undergo strict validation and atomic filesystem reservation.
- **Pre-flight Validation**: Before queuing or processing, `api/routers/sources.py:_assert_file_supported()` executes header-level validation via `content_core.check_file_support()` [api/routers/sources.py:49-73](). Unsupported file types are rejected immediately with an HTTP `415 Unsupported Media Type` (`UnsupportedTypeException`), avoiding wasted background job retries [api/routers/sources.py:50-56]().
- **Atomic Filename Generation**: `api/routers/sources.py:generate_unique_filename()` strips path traversal components and uses an atomic `resolved.touch(exist_ok=False)` loop to claim a unique filename inside `UPLOADS_FOLDER`, preventing TOCTOU race conditions between concurrent uploads [api/routers/sources.py:117-158]().
- **Thread-safe Disk Writes**: File writing is handled asynchronously via `asyncio.to_thread(_write_uploaded_file, ...)` to prevent blocking the event loop [api/routers/sources.py:159-183]().

### 3. Text Sources (Direct Input)
Direct text inputs are committed straight into the `full_text` property of the `Source` model without creating an underlying `Asset` entity [open_notebook/domain/notebook.py:31-43]().

```mermaid
graph TD
    subgraph "Natural Language Space: Ingestion Request"
        A["Client Form Data"] --> B{{"Source Type"}}
    end

    subgraph "Code Entity Space: api/routers/sources.py"
        B -->|link| C["api/credentials.py:validate_url"]
        B -->|upload| D["api/routers/sources.py:_assert_file_supported"]
        B -->|text| E["Direct full_text Assignment"]
        
        D --> F["api/routers/sources.py:generate_unique_filename"]
        F --> G["api/routers/sources.py:save_uploaded_file"]
        
        C --> H["SourceRecord Creation"]
        G --> H
        E --> H
    end

    Sources: [api/routers/sources.py:49-183](), [api/credentials.py:48-50](), [open_notebook/domain/notebook.py:17-43]()
```

Sources: [api/routers/sources.py:49-183](), [api/credentials.py:48](), [open_notebook/domain/notebook.py:17-43]()

---

## Domain Model Architecture

The source architecture bridges relational database records with Python objects through `ObjectModel` [open_notebook/domain/base.py:31-153]().

### Core Classes and Inheritance

```mermaid
classDiagram
    direction LR
    class ObjectModel {
        +id: str
        +created: datetime
        +updated: datetime
        +save()
        +get(id)
        +delete()
    }
    class Source {
        +title: str
        +full_text: str
        +topics: List[str]
        +asset: Asset
        +command: RecordID
        +get_status()
        +get_insights()
    }
    class Asset {
        +file_path: Optional[str]
        +url: Optional[str]
    }
    ObjectModel <|-- Source
    Source *-- Asset
```

Sources: [open_notebook/domain/base.py:31-153](), [open_notebook/domain/notebook.py:17-115]()

---

## Async vs Sync Processing & Lifecycle

Sources can be processed synchronously or asynchronously based on the `async_processing` form parameter [api/routers/sources.py:197]().

### Execution Modes
1. **Synchronous Processing**: Calls `execute_command_sync` [api/routers/sources.py:19](), blocking the HTTP response until extraction, chunking, embedding, and insight generation complete.
2. **Asynchronous Processing (Recommended)**: Submits a background command via `submit_command` [api/routers/sources.py:19]() or `CommandService.submit_command_job()`, returning a `202 Accepted` response immediately with a command reference identifier.

### Background Command Processing (`process_source`)
Managed by `commands/source_commands.py`, the `@command("process_source")` decorator configures robust retry parameters [commands/source_commands.py:44-63]():
- **Max Attempts**: `15` attempts with an exponential jitter wait strategy (min `1s`, max `120s`) to tolerate database transaction contention [commands/source_commands.py:47-51]().
- **Terminal Exceptions (`stop_on`)**: Skips retries on `ValueError`, `ConfigurationError`, `ContextLengthExceededError`, `IncompleteGenerationError`, and `NotFoundError` (e.g., if a source is deleted mid-processing) to prevent starving the job queue [commands/source_commands.py:52-60]().

```mermaid
sequenceDiagram
    participant API as "FastAPI api/routers/sources.py"
    participant DB as "SurrealDB"
    participant WRK as "Background Worker commands/source_commands.py"
    participant LG as "LangGraph open_notebook/graphs/source.py"

    API->>DB: Upsert Source record with Asset
    API->>WRK: submit_command("process_source", SourceProcessingInput)
    API-->>Client: HTTP 202 Accepted

    WRK->>DB: Fetch Source & load Transformation objects
    WRK->>LG: source_graph.ainvoke(content_state)
    LG-->>WRK: Return processed source content & insights
    WRK->>DB: Update Source (full_text, status)
    WRK->>DB: Mark command record completed
```

Sources: [api/routers/sources.py:19-20](), [commands/source_commands.py:27-68](), [commands/source_commands.py:122-133]()

---

## Error Sanitization & Truncation

To protect internal system topology and database details from leaking to API clients, error responses from source operations are sanitized and truncated [api/routers/sources.py:75-85]().

- **`_truncate_error()`**: Caps any raw exception or stack trace message at `200` characters, appending an ellipsis (`…`) if exceeded [api/routers/sources.py:75-84]().
- **Safe Error Contracts**: General database or runtime exceptions caught during source listing, deletion, or updating are caught server-side (`logger.error()`) and replaced with clean, generic messages (`"Error fetching sources"`, `"Error deleting source"`) [tests/test_error_message_sanitization.py:28-82](). Explicit `InvalidInputError` messages remain intact for client validation feedback [tests/test_error_message_sanitization.py:83-104]().

Sources: [api/routers/sources.py:75-85](), [tests/test_error_message_sanitization.py:28-104]()

---

## Notebook Associations & Retry Logic

Sources connect to notebooks via graph reference edges in SurrealDB.

### Managing Associations and Retries
- **Retry Endpoint**: `POST /api/sources/{id}/retry` queries the source, locates its associated notebooks through the reference edge (`in`/`out`), and re-submits the background processing job [tests/test_sources_api.py:151-183]().
- **Array Limits**: The `SourceCreate` model restricts association lists (notebooks, transformations) to a maximum of `50` items to prevent unbounded database overhead [tests/test_source_create_array_limits.py:22-57]().

Sources: [api/routers/sources.py:383-414](), [tests/test_sources_api.py:151-183](), [tests/test_source_create_array_limits.py:22-57]()

---

# Page: Text Chunking & Context Building

# Text Chunking & Context Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_notebook/domain/provider_config.py](open_notebook/domain/provider_config.py)
- [open_notebook/utils/__init__.py](open_notebook/utils/__init__.py)
- [open_notebook/utils/chunking.py](open_notebook/utils/chunking.py)
- [open_notebook/utils/context_builder.py](open_notebook/utils/context_builder.py)
- [open_notebook/utils/embedding.py](open_notebook/utils/embedding.py)
- [tests/test_ask_graph.py](tests/test_ask_graph.py)
- [tests/test_chunking.py](tests/test_chunking.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page explains content-aware text chunking, token-based chunk size configuration, token utilities, and the `ContextBuilder` logic implemented in Open Notebook. These systems prepare documents for vector embedding generation and assemble token-aware context packages for LLM consumption during chat and retrieval workflows.

For embedding generation details, see [Vectorization & Embeddings](6.3). For context usage in workflows, see [Chat Workflows](5.2) and [Question Answering Workflow](5.3).

Sources: `[open_notebook/utils/chunking.py:1-20]()`, `[open_notebook/utils/context_builder.py:1-15]()`

## Text Chunking System

The text chunking system splits large documents into appropriately sized segments for embedding generation, using content-type aware splitters to preserve document structure and semantic meaning.

**Key components:**
- `ContentType`: Enum defining supported content formats (`HTML`, `MARKDOWN`, `PLAIN`) `[open_notebook/utils/chunking.py:127-133]`.
- `chunk_text()`: Main entry point for content chunking `[open_notebook/utils/chunking.py:255-322]()`.
- `detect_content_type()`: Content type detection combining extension lookup and heuristic analysis `[open_notebook/utils/chunking.py:231-252]()`.
- LangChain Splitters: `HTMLHeaderTextSplitter`, `MarkdownHeaderTextSplitter`, and `RecursiveCharacterTextSplitter` `[open_notebook/utils/chunking.py:23-27]()`.

**Configuration:**
- `CHUNK_SIZE`: Configured via `OPEN_NOTEBOOK_CHUNK_SIZE` (default: 400 tokens) `[open_notebook/utils/chunking.py:33-57]()`.
- `CHUNK_OVERLAP`: Configured via `OPEN_NOTEBOOK_CHUNK_OVERLAP` (default: 15% of `CHUNK_SIZE`) `[open_notebook/utils/chunking.py:60-86]()`.
- `MIN_CHUNK_SIZE`: Minimum tokens for a chunk to be retained (default: 5 tokens) `[open_notebook/utils/chunking.py:88-113]()`.

Sources: `[open_notebook/utils/chunking.py:1-125]()`

### Content-to-Code Entity Flow: Chunking Pipeline

Title: Content-to-Code Entity Flow: Chunking Pipeline

```mermaid
flowchart TD
    Start["chunk_text(text, content_type, file_path)"]
    Detect["detect_content_type(text, file_path)"]
    Ext["detect_content_type_from_extension(file_path)"]
    Heuristic["detect_content_type_from_heuristics(text)"]
    HtmlSplit["HTMLHeaderTextSplitter.split_text()"]
    MdSplit["MarkdownHeaderTextSplitter.split_text()"]
    PlainSplit["RecursiveCharacterTextSplitter.split_text()"]
    Secondary["_apply_secondary_chunking()"]
    Filter["Filter chunks < MIN_CHUNK_SIZE"]
    Return["Return List[str]"]

    Start --> Detect
    Detect --> Ext
    Ext -->|None or Plain| Heuristic
    Ext -->|Recognized| HtmlSplit
    Ext -->|Recognized| MdSplit
    Heuristic --> HtmlSplit
    Heuristic --> MdSplit
    Heuristic --> PlainSplit
    HtmlSplit --> Secondary
    MdSplit --> Secondary
    PlainSplit --> Filter
    Secondary --> Filter
    Filter --> Return
```

Sources: `[open_notebook/utils/chunking.py:173-381]()`

### Secondary Chunking & Filtering

When structural splitters (`HTMLHeaderTextSplitter` or `MarkdownHeaderTextSplitter`) produce chunks exceeding `CHUNK_SIZE` tokens, `_apply_secondary_chunking()` re-splits those segments using `RecursiveCharacterTextSplitter` `[open_notebook/utils/chunking.py:334-351]()`. Additionally, chunks smaller than `MIN_CHUNK_SIZE` are dropped to prevent null or punctuation-only embedding errors from downstream model endpoints `[open_notebook/utils/chunking.py:88-113]()`.

Sources: `[open_notebook/utils/chunking.py:88-113]`, `[open_notebook/utils/chunking.py:334-351]()`

## Token Utilities

Token management governs context window budgeting across embedding generation and prompt construction.

- `token_count()`: Computes token length using the `o200k_base` encoding via `tiktoken`, falling back to word count estimation (`word_count * 1.3`) if `tiktoken` is unavailable or offline `[open_notebook/utils/token_utils.py:15-36]`, `[tests/test_utils.py:159-174]()`.

Sources: `[open_notebook/utils/token_utils.py:15-43]`, `[tests/test_utils.py:159-174]()`

## Context Building System

The context building system assembles context from sources, notes, and insights under strict token budgets.

**Key functions:**
- `build_notebook_context()`: Assembles notebook context from inclusion configurations `[open_notebook/utils/context_builder.py:43-137]()`.
- `build_source_context()`: Assembles context for a single source plus insights under `max_tokens` `[open_notebook/utils/context_builder.py:140-200]()`.
- `format_source_context()`: Renders the Markdown payload supplied to source chat `[open_notebook/utils/context_builder.py:42-74]()`.
- `_truncate_source_to_token_budget()`: Truncates full source text to fit token budgets while retaining metadata and truncation notices `[open_notebook/utils/context_builder.py:102-164]()`.

Sources: `[open_notebook/utils/context_builder.py:1-200]()`

### Content-to-Code Entity Flow: Context Building & Budgeting

Title: Content-to-Code Entity Flow: Context Building & Budgeting

```mermaid
flowchart TD
    CallNotebook["build_notebook_context(notebook, config)"]
    CallSource["build_source_context(source_id, max_tokens)"]
    Format["format_source_context(context_data)"]
    CountTokens["_rendered_source_context_tokens()"]
    Budget["_truncate_source_to_token_budget()"]
    ReturnContext["Return assembled context dict"]

    CallNotebook --> Format
    CallSource --> Format
    Format --> CountTokens
    CountTokens --> Budget
    Budget --> ReturnContext
```

Sources: `[open_notebook/utils/context_builder.py:42-200]()`

---

# Page: Vectorization & Embeddings

# Vectorization & Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/embedding_commands.py](commands/embedding_commands.py)
- [commands/source_commands.py](commands/source_commands.py)
- [docs/7-DEVELOPMENT/credentials.md](docs/7-DEVELOPMENT/credentials.md)
- [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)
- [docs/7-DEVELOPMENT/decisions/README.md](docs/7-DEVELOPMENT/decisions/README.md)
- [open_notebook/domain/provider_config.py](open_notebook/domain/provider_config.py)
- [open_notebook/utils/chunking.py](open_notebook/utils/chunking.py)
- [open_notebook/utils/embedding.py](open_notebook/utils/embedding.py)
- [tests/test_chunking.py](tests/test_chunking.py)
- [tests/test_embed_source_partial_cleanup.py](tests/test_embed_source_partial_cleanup.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_source_deleted_before_processing.py](tests/test_source_deleted_before_processing.py)

</details>



## Purpose and Scope

This document covers the vectorization and embedding system in Open Notebook, which converts text content into numerical vectors for semantic search. The system provides:

- **Unified embedding generation** with automatic chunking and mean pooling for large content via `open_notebook/utils/embedding.py` [open_notebook/utils/embedding.py:1-271]().
- **Content-type aware text chunking** supporting HTML, Markdown, and plain text formats via `open_notebook/utils/chunking.py` [open_notebook/utils/chunking.py:1-133]().
- **Async embedding commands** for background processing via the `surreal-commands` job queue (`commands/embedding_commands.py`) [commands/embedding_commands.py:1-210]().
- **Batch processing** with automatic retry logic and configurable batch sizes via `OPEN_NOTEBOOK_EMBEDDING_BATCH_SIZE` [open_notebook/utils/embedding.py:24-48]().
- **Vector storage** in SurrealDB for similarity search across `Source`, `Note`, and `SourceInsight` records [commands/embedding_commands.py:17-18]().

---

## Architecture Overview

The embedding system consists of three tiers: a utility layer for text chunking and vector calculations, an asynchronous command layer coordinating background work, and a storage layer persisting vectors in SurrealDB.

```mermaid
graph TB
    subgraph "Content_Layer"
        Source["Source<br/>(full_text)"]
        Note["Note<br/>(content)"]
        Insight["SourceInsight<br/>(content)"]
    end
    
    subgraph "Processing_Layer"
        DetectType["detect_content_type()<br/>chunking.py"]
        ChunkText["chunk_text()<br/>chunking.py"]
        GenerateEmbed["generate_embedding()<br/>embedding.py"]
        BatchEmbed["generate_embeddings()<br/>embedding.py"]
        MeanPool["mean_pool_embeddings()<br/>embedding.py"]
    end
    
    subgraph "Command_Layer"
        EmbedSource["embed_source_command<br/>embedding_commands.py"]
        EmbedNote["embed_note_command<br/>embedding_commands.py"]
        EmbedInsight["embed_insight_command<br/>embedding_commands.py"]
    end
    
    subgraph "Storage_Layer"
        SourceEmbedTable["source_embedding_table<br/>(chunks + vectors)"]
        DirectEmbed["DirectEmbeddingFields<br/>note.embedding, insight.embedding"]
    end
    
    subgraph "AI_Provider_Layer"
        EmbedModel["EmbeddingModel<br/>model_manager.get_embedding_model()"]
    end
    
    Source --> EmbedSource
    Note --> EmbedNote
    Insight --> EmbedInsight
    
    EmbedSource --> DetectType
    EmbedNote --> GenerateEmbed
    EmbedInsight --> GenerateEmbed
    
    DetectType --> ChunkText
    ChunkText --> BatchEmbed
    GenerateEmbed --> ChunkText
    GenerateEmbed --> BatchEmbed
    BatchEmbed --> EmbedModel
    
    ChunkText --> MeanPool
    MeanPool --> SourceEmbedTable
    MeanPool --> DirectEmbed
    
    BatchEmbed --> SourceEmbedTable
    GenerateEmbed --> DirectEmbed
```

**Sources:** [open_notebook/utils/embedding.py:1-271](), [open_notebook/utils/chunking.py:1-133](), [commands/embedding_commands.py:1-210]()

---

## Embedding Generation Pipeline

### Single Text Embedding with Mean Pooling

The `generate_embedding()` function provides unified embedding generation with automatic handling of large content via chunking and mean pooling.

```mermaid
graph TD
    Start["generate_embedding(text, content_type, file_path)"]
    Validate["Validate: text not empty"]
    CheckSize{"token_count(text) <= CHUNK_SIZE"}
    DirectEmbed["Direct embedding:<br/>generate_embeddings([text])"]
    ChunkText["Chunk text:<br/>chunk_text(text, content_type)"]
    CheckChunks{"Single chunk?"}
    EmbedChunks["Embed all chunks:<br/>generate_embeddings(chunks)"]
    MeanPool["Mean pool embeddings:<br/>mean_pool_embeddings()"]
    Return["Return embedding vector"]
    
    Start --> Validate
    Validate --> CheckSize
    CheckSize -->|Yes| DirectEmbed
    CheckSize -->|No| ChunkText
    DirectEmbed --> Return
    ChunkText --> CheckChunks
    CheckChunks -->|Yes| DirectEmbed
    CheckChunks -->|No| EmbedChunks
    EmbedChunks --> MeanPool
    MeanPool --> Return
```

**Key Implementation Details:**

| Aspect | Implementation |
|--------|---------------|
| **Short Text** | Text ≤ `CHUNK_SIZE` (tokens) → direct embedding [open_notebook/utils/embedding.py:228-232]() |
| **Long Text** | Text > `CHUNK_SIZE` → chunk → embed each → mean pool [open_notebook/utils/embedding.py:234-250]() |
| **Mean Pooling** | Normalize each vector → compute element-wise mean → normalize result [open_notebook/utils/embedding.py:55-108]() |
| **Empty Text** | Raises `ValueError` [open_notebook/utils/embedding.py:222-223]() |
| **Token Counting** | Uses `token_count()` utility [open_notebook/utils/token_utils.py:1-57]() |

**Mean Pooling Algorithm (`mean_pool_embeddings`):**
1. Normalizes each chunk embedding to unit length using NumPy norms [open_notebook/utils/embedding.py:89-93]().
2. Computes the element-wise mean vector [open_notebook/utils/embedding.py:95-96]().
3. Normalizes the final mean vector to maintain unit length [open_notebook/utils/embedding.py:98-102]().

**Sources:** [open_notebook/utils/embedding.py:55-108](), [open_notebook/utils/embedding.py:210-256]()

### Batch Embedding with Automatic Batching

The `generate_embeddings()` function handles multiple texts with automatic batching and retry logic [open_notebook/utils/embedding.py:106-207]().

**Batch Processing Configuration:**

| Parameter | Default | Environment Variable / Source |
|-----------|---------|-------------------------------|
| `EMBEDDING_BATCH_SIZE` | 50 | `OPEN_NOTEBOOK_EMBEDDING_BATCH_SIZE` [open_notebook/utils/embedding.py:24-45]() |
| `EMBEDDING_MAX_RETRIES` | 3 | Constant [open_notebook/utils/embedding.py:46]() |
| `EMBEDDING_RETRY_DELAY` | 2 seconds | Constant [open_notebook/utils/embedding.py:47]() |

**Batch Processing Flow:**
1. **Model Retrieval:** Fetches the configured embedding model via `model_manager.get_embedding_model()` [open_notebook/utils/embedding.py:133]().
2. **Batch Splitting:** Texts are sliced into chunks of size `EMBEDDING_BATCH_SIZE` [open_notebook/utils/embedding.py:167-172]().
3. **Execution & Retry:** Each batch invokes `embedding_model.aembed(batch)` with retry limits [open_notebook/utils/embedding.py:174-196]().

**Sources:** [open_notebook/utils/embedding.py:24-48](), [open_notebook/utils/embedding.py:106-207]()

---

## Content-Type Aware Chunking

The chunking system detects content type and applies appropriate text splitters to preserve document structure.

### Configuration

Chunking behavior is controlled by token-based limits defined in `open_notebook/utils/chunking.py`:

| Variable | Default | Min | Purpose |
|----------|---------|-----|---------|
| `OPEN_NOTEBOOK_CHUNK_SIZE` | 400 | 100 | Max tokens per chunk [open_notebook/utils/chunking.py:33-57]() |
| `OPEN_NOTEBOOK_CHUNK_OVERLAP` | 15% (60) | 0 | Overlap tokens between chunks [open_notebook/utils/chunking.py:60-86]() |
| `OPEN_NOTEBOOK_MIN_CHUNK_SIZE` | 5 | 0 | Minimum tokens to keep a chunk [open_notebook/utils/chunking.py:88-113]() |

### Content Type Detection

The system uses file extension mappings first, falling back to content heuristics when extensions are absent or ambiguous [open_notebook/utils/chunking.py:136-205]().

**Sources:** [open_notebook/utils/chunking.py:33-113](), [open_notebook/utils/chunking.py:136-205]()

---

## Async Embedding Commands & Rebuild Tooling

Embedding tasks run asynchronously via `surreal-commands` registered in `commands/embedding_commands.py` [commands/embedding_commands.py:1-210]().

### Command Implementations

| Command Function | Target Entity | Core Logic |
|------------------|---------------|------------|
| `embed_source_command` | `Source` | Splits `full_text` into chunks via `chunk_text()`, clears existing embeddings, and performs batched insertions into `source_embedding` [commands/embedding_commands.py:284-338]() |
| `embed_note_command` | `Note` | Loads note record, checks content, calls `generate_embedding()`, and updates `note.embedding` [commands/embedding_commands.py:188-232]() |
| `embed_insight_command` | `SourceInsight` | Loads insight record, generates embedding via `generate_embedding()`, and updates `source_insight.embedding` [commands/embedding_commands.py:243-273]() |

### Rebuild Workflow

The `rebuild_embeddings_command` coordinates bulk re-vectorization across records [commands/embedding_commands.py:408-512]().

1. **Mode Selection:** Supports `mode="existing"` (only missing embeddings) or `mode="all"` (rebuild all) [commands/embedding_commands.py:145-150]().
2. **Queue Submission:** Submits individual embedding commands for enabled entities (`include_sources`, `include_notes`, `include_insights`) [commands/embedding_commands.py:447-495]().
3. **Retry Configuration:** Wrapped with `EMBED_RETRY_CONFIG` specifying exponential jitter and retry boundaries [commands/embedding_commands.py:31-42]().

**Sources:** [commands/embedding_commands.py:1-210](), [commands/embedding_commands.py:284-338]()

---

## Storage & Retrieval Integration

Embeddings bridge Natural Language Space to Code Entity Space by translating textual inputs into numerical representations stored against SurrealDB record models.

```mermaid
graph LR
    UserQuery["UserQuery<br/>(Natural Language)"] -- "generate_embeddings()" --> Vector["Vector<br/>List[float]"]
    
    subgraph "SurrealDB_Entity_Space"
        Vector -- "vector_search()" --> SE["source_embedding_table"]
        Vector -- "vector_search()" --> N["note.embedding_field"]
        Vector -- "vector_search()" --> SI["source_insight.embedding_field"]
    end
    
    subgraph "Domain_Objects"
        SE -- "linked_to" --> SourceObj["Source<br/>(open_notebook/domain/notebook.py)"]
        N -- "part_of" --> NoteObj["Note<br/>(open_notebook/domain/notebook.py)"]
        SI -- "part_of" --> InsightObj["SourceInsight<br/>(open_notebook/domain/notebook.py)"]
    end
```

**Sources:** [commands/embedding_commands.py:226-232](), [commands/embedding_commands.py:330-338]()

---

# Page: Transformations & Insights

# Transformations & Insights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/sources/SourceInsightDialog.tsx](frontend/src/components/sources/SourceInsightDialog.tsx)
- [open_notebook/database/migrations/19.surrealql](open_notebook/database/migrations/19.surrealql)
- [open_notebook/database/migrations/19_down.surrealql](open_notebook/database/migrations/19_down.surrealql)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)
- [tests/test_add_insight_failure_propagation.py](tests/test_add_insight_failure_propagation.py)
- [tests/test_insight_timestamps.py](tests/test_insight_timestamps.py)
- [tests/test_note_save_embed_resilience.py](tests/test_note_save_embed_resilience.py)

</details>



This page covers the transformation system that applies AI-powered content processing operations to sources, generating structured insights. Transformations are user-defined prompts that extract specific information, create summaries, or perform custom analysis on source content.

**Scope**: This page documents transformation definitions, the LangGraph transformation workflow, insight generation via async commands, error handling, and integration with the source processing pipeline.

---

## Overview

**Transformations** are customizable AI operations defined by prompt templates that process source content. When applied, they generate **Insights** — structured outputs saved as `SourceInsight` entities linked to the source.

The system supports:
- Custom transformation definitions with Jinja2 prompt templates [open_notebook/domain/transformation.py:9-23]().
- Standalone transformation application to existing sources via the `run_transformation` node in LangGraph [open_notebook/graphs/transformation.py:27-111]().
- Cleaning of "thinking" content (e.g., `<think>` tags) from AI responses to ensure clean output [open_notebook/graphs/transformation.py:83-85]().
- Global default instructions that can be prepended to every transformation [open_notebook/domain/transformation.py:26-30]().

Sources: [open_notebook/domain/transformation.py:9-30](), [open_notebook/graphs/transformation.py:27-111](), [api/routers/transformations.py:87-129]()

---

## Transformation Definition Model

Transformations are defined by the `Transformation` domain entity, which inherits from `ObjectModel`.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Machine-readable identifier [open_notebook/domain/transformation.py:12](). |
| `title` | `str` | Human-readable title used as the insight type [open_notebook/domain/transformation.py:13](). |
| `description` | `str` | Brief explanation of the transformation's purpose [open_notebook/domain/transformation.py:14](). |
| `prompt` | `str` | The LLM prompt template [open_notebook/domain/transformation.py:15](). |
| `apply_default` | `bool` | Whether to apply this transformation during default source processing [open_notebook/domain/transformation.py:16](). |
| `model_id` | `Optional[str]` | Specific model to use for this transformation, overriding system defaults [open_notebook/domain/transformation.py:17](). |

Sources: [open_notebook/domain/transformation.py:9-23]()

---

## The Transformation Workflow

The core logic for executing transformations is encapsulated in a LangGraph `StateGraph` defined in `open_notebook/graphs/transformation.py`.

### Transformation State
The workflow operates on a `TransformationState` TypedDict:
- `input_text`: The raw text to transform [open_notebook/graphs/transformation.py:21]().
- `source`: The `Source` domain object (if applicable) [open_notebook/graphs/transformation.py:22]().
- `transformation`: The `Transformation` definition being executed [open_notebook/graphs/transformation.py:23]().
- `output`: The generated result [open_notebook/graphs/transformation.py:24]().

### Execution Logic (`run_transformation`)
1. **Context Loading**: If `input_text` is missing, it pulls from `source.full_text` [open_notebook/graphs/transformation.py:35-36](). If no content is found, an `InvalidInputError` is raised [open_notebook/graphs/transformation.py:37-41]().
2. **Prompt Construction**: It combines `DefaultPrompts.transformation_instructions` with the transformation's specific prompt [open_notebook/graphs/transformation.py:46-53](). The `Prompter` uses the `transformation/execute` Jinja template [prompts/transformation/execute.jinja:1-7]() to construct the system prompt, ensuring user-controlled `transformation.prompt` is passed as a plain render variable for security [open_notebook/graphs/transformation.py:42-57]().
3. **Model Provisioning**: Calls `provision_langchain_model` with a specific `model_id` if provided in the config [open_notebook/graphs/transformation.py:63-68]().
4. **Validation & Completion Check**: Inspects model response metadata (`finish_reason`, `stop_reason`, `done_reason`) to raise `IncompleteGenerationError` if limits are hit [open_notebook/graphs/transformation.py:72-81]().
5. **Insight Persistence**: If a `source` is present, the result is saved via `source.add_insight(transformation.title, cleaned_content)` [open_notebook/graphs/transformation.py:94-95]().

Sources: [open_notebook/graphs/transformation.py:27-105](), [open_notebook/domain/transformation.py:26-30](), [prompts/transformation/execute.jinja:1-7]()

Title: Internal Transformation Workflow
```mermaid
graph TD
    subgraph "Transformation Graph"
        START --> AgentNode["run_transformation"]
        AgentNode --> PERSIST["source.add_insight"]
        PERSIST --> END
    end

    subgraph "Logic Flow"
        AgentNode --> PROMPT_BUILD["Prompter.render"]
        PROMPT_BUILD --> LLM_INVOKE["chain.ainvoke"]
        LLM_INVOKE --> CLEAN["clean_thinking_content"]
    end
```
Sources: [open_notebook/graphs/transformation.py:27-111](), [prompts/transformation/execute.jinja:1-7]()

---

## Insight Generation & Error Handling

When `source.add_insight()` is called, it submits an async command to the backend job queue. Submission failures raise a `DatabaseOperationError` to ensure failures are not silently swallowed, propagating out of `run_transformation` for job-level retry and error tracking [tests/test_add_insight_failure_propagation.py:6-11]().

Additionally, thinking content is stripped using `clean_thinking_content()` [open_notebook/graphs/transformation.py:85](), and any generic runtime exceptions are caught and passed through `classify_error()` to map them into domain-specific exceptions [open_notebook/graphs/transformation.py:102-104]().

Sources: [open_notebook/graphs/transformation.py:83-104](), [tests/test_add_insight_failure_propagation.py:1-12]()

---

## API Integration & Execution

The backend provides endpoints for managing and executing transformations.

### Transformation Execution
The `/transformations/execute` endpoint allows ad-hoc execution of a transformation on provided text.
- It validates the existence of the transformation and the optional model [api/routers/transformations.py:92-103]().
- It invokes the `transformation_graph` asynchronously [api/routers/transformations.py:106-112]().

### Insight Management
The `/insights` API routes handle CRUD operations for `SourceInsight` entities.
- `GET /insights/{insight_id}`: Retrieves a specific insight [api/routers/insights.py:15-41]().
- `DELETE /insights/{insight_id}`: Deletes an insight [api/routers/insights.py:44-60]().
- `POST /insights/{insight_id}/save-as-note`: Converts an insight into a `Note` [api/routers/insights.py:63-92]().

### Default Prompt Management
The `DefaultPrompts` singleton (stored in `open_notebook:default_prompts`) allows administrators to set a global context for all transformations [open_notebook/domain/transformation.py:26-30]().
- `GET /transformations/default-prompt`: Retrieves global instructions [api/routers/transformations.py:131-145]().
- `PUT /transformations/default-prompt`: Updates global instructions [api/routers/transformations.py:148-166]().

Sources: [api/routers/transformations.py:87-166](), [api/routers/insights.py:15-92](), [open_notebook/domain/transformation.py:26-30]()

---

## Frontend Integration

Users manage transformations through a dedicated editor and apply them to sources using UI components such as `SourceInsightDialog` [frontend/src/components/sources/SourceInsightDialog.tsx:28-148]().

### Source Insight Display & Management
Insights are fetched and displayed within the context of a `Notebook` or `Source`.
- `Notebook.get_context()`: Aggregates insights from all sources to build long-form context for LLM workflows or podcast generation [open_notebook/domain/notebook.py:87-108]().
- The `insightsApi` client in the frontend handles interaction with the `/insights` and `/sources/{sourceId}/insights` endpoints, including polling logic for command status to track asynchronous insight creation [frontend/src/lib/api/insights.ts:33-94]().
- `SourceInsightDialog` handles rendering Markdown content of the insight [frontend/src/components/sources/SourceInsightDialog.tsx:137-139]() and offers a deletion workflow [frontend/src/components/sources/SourceInsightDialog.tsx:55-65]().

Sources: [frontend/src/components/sources/SourceInsightDialog.tsx:28-148](), [open_notebook/domain/notebook.py:71-129](), [frontend/src/lib/api/insights.ts:33-94]()

---

## Data Flow: Code Entity Space

This diagram bridges the natural language concept of running a transformation to the specific code entities involved in the backend and frontend layers.

Title: Transformation and Insight Creation Flow
```mermaid
sequenceDiagram
    participant FE_UI as "SourceInsightDialog.tsx"
    participant FE_API as "insights.ts"
    participant API_Router as "transformations.py"
    participant LangGraph as "transformation.py"
    participant AI_Prov as "provision.py"
    participant Prompter as "ai_prompter.Prompter"
    participant SurrealDB as "SurrealDB"

    FE_UI->>FE_API: "insightsApi.create"
    FE_API->>API_Router: "POST /sources/{sourceId}/insights"
    API_Router->>SurrealDB: "Transformation.get"
    API_Router->>LangGraph: "transformation_graph.ainvoke"
    LangGraph->>Prompter: "Prompter.render"
    LangGraph->>AI_Prov: "provision_langchain_model"
    AI_Prov-->>LangGraph: "ChatModel"
    LangGraph->>LangGraph: "chain.ainvoke"
    LangGraph->>LangGraph: "clean_thinking_content"
    LangGraph->>SurrealDB: "Source.add_insight"
    LangGraph-->>API_Router: "output"
    API_Router-->>FE_API: "InsightCreationResponse"
    FE_API->>FE_API: "waitForCommand"
    FE_API-->>FE_UI: "Render insight content"
```
Sources: [api/routers/transformations.py:87-129](), [open_notebook/graphs/transformation.py:27-111](), [open_notebook/utils/text_utils.py:100-119](), [frontend/src/lib/api/insights.ts:33-94](), [prompts/transformation/execute.jinja:1-7]()

---

## Summary of Key Entities

| Entity / Function | File | Role |
|-------------------|------|------|
| `Transformation` | `open_notebook/domain/transformation.py` | Domain model for transformation prompt templates [open_notebook/domain/transformation.py:9](). |
| `SourceInsight` | `open_notebook/domain/notebook.py` | Domain model for generated insights linked to a source [open_notebook/domain/notebook.py:131](). |
| `run_transformation` | `open_notebook/graphs/transformation.py` | Main LangGraph node for executing AI transformations [open_notebook/graphs/transformation.py:27](). |
| `execute_transformation` | `api/routers/transformations.py` | FastAPI route for ad-hoc transformation execution [api/routers/transformations.py:87](). |
| `get_insight`, `delete_insight`, `save_insight_as_note` | `api/routers/insights.py` | FastAPI routes for managing `SourceInsight` entities [api/routers/insights.py:15](). |
| `clean_thinking_content`| `open_notebook/utils/text_utils.py` | Utility to strip `<think>` tags from model output [open_notebook/utils/text_utils.py:100](). |
| `DefaultPrompts` | `open_notebook/domain/transformation.py` | Singleton model for global transformation instructions [open_notebook/domain/transformation.py:26](). |
| `insightsApi` | `frontend/src/lib/api/insights.ts` | Frontend API client for interacting with insight endpoints [frontend/src/lib/api/insights.ts:33](). |
| `transformation/execute.jinja` | `prompts/transformation/execute.jinja` | Jinja template used by `Prompter` for transformation execution [prompts/transformation/execute.jinja:1](). |

Sources: [open_notebook/domain/transformation.py:9-30](), [open_notebook/graphs/transformation.py:27-111](), [api/routers/transformations.py:87-129](), [open_notebook/utils/text_utils.py:100-119](), [open_notebook/domain/notebook.py:131](), [api/routers/insights.py:15](), [frontend/src/lib/api/insights.ts:33](), [prompts/transformation/execute.jinja:1]()

---

# Page: Search & Retrieval

# Search & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/3-USER-GUIDE/search.md](docs/3-USER-GUIDE/search.md)
- [docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md](docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md)
- [frontend/src/components/search/NotebookScopeSelector.test.tsx](frontend/src/components/search/NotebookScopeSelector.test.tsx)
- [frontend/src/components/search/NotebookScopeSelector.tsx](frontend/src/components/search/NotebookScopeSelector.tsx)
- [frontend/src/lib/api/client.ts](frontend/src/lib/api/client.ts)
- [frontend/src/lib/api/search.ts](frontend/src/lib/api/search.ts)
- [frontend/src/lib/hooks/use-ask.test.tsx](frontend/src/lib/hooks/use-ask.test.tsx)
- [frontend/src/lib/hooks/use-ask.ts](frontend/src/lib/hooks/use-ask.ts)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)

</details>



## Purpose and Scope

This document covers Open Notebook's search and retrieval systems, including text-based search, semantic vector search, notebook-scoped filtering, search API endpoints, and the multi-step Ask workflow. It details how the system bridges natural language queries to database entities like `Source`, `Note`, and `SourceInsight` through concrete backend logic and database queries.

---

## Search Architecture Overview

Open Notebook provides two complementary search mechanisms that retrieve content from sources and notes stored in SurrealDB. The architecture utilizes a three-tier approach: frontend hooks for state management, FastAPI routers for request handling, and domain logic for executing SurrealQL queries.

### Search System Data Flow

Title: Search System Data Flow

```mermaid
graph TB
    subgraph "Frontend Layer"
        SearchPage[""SearchPage<br/>frontend/src/app/(dashboard)/search/page.tsx""]
        useSearch[""useSearch hook""]
        useAsk[""useAsk hook<br/>frontend/src/lib/hooks/use-ask.ts""]
        apiClient[""apiClient<br/>frontend/src/lib/api/client.ts""]
        searchApi[""searchApi<br/>frontend/src/lib/api/search.ts""]
    end
    
    subgraph "API Layer"
        SearchRouter[""Search Router<br/>api/routers/search.py""]
        SearchKB[""search_knowledge_base()<br/>POST /api/search""]
        AskKB[""ask_knowledge_base()<br/>POST /api/search/ask""]
    end
    
    subgraph "Domain Layer"
        ObjectModel[""ObjectModel<br/>open_notebook/domain/base.py""]
        SearchLogic[""text_search / vector_search<br/>open_notebook/domain/notebook.py""]
        AskGraph[""ask_graph (StateGraph)<br/>open_notebook/graphs/ask.py""]
    end
    
    subgraph "Database Layer"
        Repo[""repository.py<br/>open_notebook/database/repository.py""]
        SourceTable[""source table""]
        NoteTable[""note table""]
    end
    
    SearchPage --> useSearch
    SearchPage --> useAsk
    useSearch --> searchApi
    useAsk --> searchApi
    searchApi --> apiClient
    apiClient --> SearchKB
    searchApi --> AskKB
    
    SearchKB --> SearchLogic
    AskKB --> AskGraph
    
    SearchLogic --> Repo
    Repo --> SourceTable
    Repo --> NoteTable
    
    AskGraph -.-> Repo
```

**Sources:** [frontend/src/app/(dashboard)/search/page.tsx:85-114](), [api/routers/search.py:17-59](), [open_notebook/domain/notebook.py:31-69](), [frontend/src/lib/api/client.ts:21-27](), [frontend/src/lib/api/search.ts:5-51]()

---

## Natural Language Space to Code Entity Space

To understand how queries are resolved, the system maps high-level user intents in natural language space directly to domain functions and database operations in the codebase.

Title: Natural Language Space to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLKeyword[""Find Exact Keyword or Phrase""]
        NLSemantic[""Find Conceptual Similarity""]
        NLAsk[""Multi-step Complex Question Synthesis""]
    end
    
    subgraph "CodeEntitySpace"
        TextSearch[""text_search()<br/>open_notebook/domain/notebook.py""]
        VectorSearch[""vector_search()<br/>open_notebook/domain/notebook.py""]
        AskGraph[""ask_graph<br/>open_notebook/graphs/ask.py""]
        RepoQuery[""repo_query()<br/>open_notebook/database/repository.py""]
    end
    
    NLKeyword --> TextSearch
    NLSemantic --> VectorSearch
    NLAsk --> AskGraph
    TextSearch --> RepoQuery
    VectorSearch --> RepoQuery
    TextSearch -.->|"Highlight Overflow Fallback"| VectorSearch
```

**Sources:** [open_notebook/domain/notebook.py:31-75](), [open_notebook/database/repository.py:103-121](), [tests/test_search_api.py:47-114]()

---

## Search Types & Implementation

### Text Search vs. Vector Search

Open Notebook distinguishes between keyword matching and semantic similarity. Users can toggle these modes in the search interface [docs/3-USER-GUIDE/search.md:22-24]().

| Feature | Text Search | Vector Search |
|---------|-------------|---------------|
| **Technology** | Full-text indexing / stemming | Semantic embeddings & cosine similarity |
| **Match Type** | Keyword/phrase matching | Semantic meaning |
| **Requirements** | None (built-in SurrealDB search) | Configured embedding model (`default_embedding_model`) |
| **Best For** | Exact terms, names, technical codes | Concepts, themes, natural questions |

**Sources:** [docs/3-USER-GUIDE/search.md:28-36](), [api/routers/search.py:21-43]()

### Implementation Details & Fallback Handling

#### Text Search
Text search is executed via the `text_search` function [tests/test_search_api.py:36-45](). It queries the `source` and `note` tables. If SurrealDB raises a position overflow `RuntimeError` during result highlighting (e.g., `position overflow: ...`), `text_search()` automatically falls back to `vector_search()` to ensure query execution succeeds without returning errors to the user [tests/test_search_api.py:47-75]().

#### Vector Search
Vector search requires an embedding model and computes similarity scores [docs/3-USER-GUIDE/search.md:34](). Results from `vector_search()` are ordered in descending similarity order, with deterministic tie-breaking by record ID [tests/test_search_api.py:116-196]().

---

## Notebook-Scoped Search

Both standard search and Ask workflows support scoping queries to specific notebooks via the `notebook_ids` parameter [frontend/src/lib/hooks/use-ask.ts:18-20](), [frontend/src/lib/hooks/use-ask.test.tsx:86-119](). When `notebook_ids` are provided, database queries restrict matching entities to those linked via relationship tables (such as `reference` and `artifact`) to the specified notebooks [open_notebook/domain/notebook.py:34-72](). If `notebook_ids` is empty or omitted, the search executes globally across the entire knowledge base [frontend/src/lib/hooks/use-ask.ts:18-20]().

**Sources:** [frontend/src/lib/hooks/use-ask.ts:18-20](), [frontend/src/lib/hooks/use-ask.test.tsx:86-119](), [open_notebook/domain/notebook.py:34-72]()

---

## Ask Workflow: AI-Powered Retrieval

The "Ask" feature is a multi-step process powered by a LangGraph workflow that synthesizes answers from retrieved context [docs/3-USER-GUIDE/search.md:7-13]().

### Ask Workflow Sequence

Title: Ask Workflow Sequence

```mermaid
sequenceDiagram
    participant UI as SearchPage
    participant UseAsk as useAsk (use-ask.ts)
    participant SearchAPI as searchApi (search.ts)
    participant API as SearchRouter (search.py)
    participant Graph as ask_graph (ask.py)
    participant DB as SurrealDB (repository.py)

    UI->>UseAsk: sendAsk(question, models)
    UseAsk->>SearchAPI: askKnowledgeBase(params, signal)
    SearchAPI->>API: fetch POST /api/search/ask
    API->>Graph: ask_graph.astream()
    
    rect rgb(240, 240, 240)
        Note over Graph,DB: Phase 1: Strategy Generation
        Graph->>Graph: agent node (generate strategy & search terms)
        Graph-->>API: chunk["agent"]
        API-->>UseAsk: SSE: type='strategy'
        UseAsk->>UI: Update state with strategy
    end

    rect rgb(245, 245, 245)
        Note over Graph,DB: Phase 2: Parallel Search & Partial Answers
        Graph->>DB: repo_query() parallel searches
        Graph-->>API: chunk["provide_answer"]
        API-->>UseAsk: SSE: type='answer'
        UseAsk->>UI: Update state with answers
    end

    rect rgb(240, 240, 240)
        Note over Graph,DB: Phase 3: Synthesis
        Graph->>Graph: write_final_answer node
        Graph-->>API: chunk["write_final_answer"]
        API-->>UseAsk: SSE: type='final_answer'
        UseAsk->>UI: Update state with final answer
    end
    
    API-->>UseAsk: SSE: type='complete'
    UseAsk->>UI: Stop streaming, clear timeout
```

**Sources:** [api/routers/search.py:61-111](), [frontend/src/lib/api/search.ts:13-50](), [frontend/src/lib/hooks/use-ask.ts:140-201]()

### Model Selection in Ask
The Ask workflow utilizes three configurable model roles [docs/3-USER-GUIDE/search.md:67-69]():
1. **Strategy Model**: Plans search terms and reasoning.
2. **Answer Model**: Extracts information from retrieved chunks.
3. **Final Answer Model**: Combines extracts into a cohesive response with citations.

**Sources:** [docs/3-USER-GUIDE/search.md:67-69](), [frontend/src/lib/hooks/use-ask.ts:11-15]()

---

## API Endpoints and Data Models

### Search Request (`/api/search`)
The `/search` endpoint validates inputs using strict limits (e.g., `limit` must be a positive integer $\le 1000$) [tests/test_search_api.py:18-35](). It accepts parameters for query text, search type (`text` or `vector`), source/note toggles, and optional notebook scoping.

### Ask Request (`/api/search/ask`)
The `/api/search/ask` endpoint initiates a Server-Sent Events (SSE) stream returning `StreamingResponse` with `media_type="text/event-stream"` [frontend/src/lib/hooks/use-ask.test.tsx:24-34](). The frontend `useAsk` hook processes events (`strategy`, `answer`, `final_answer`, `complete`, `error`) and includes an idle watchdog (`STREAM_IDLE_TIMEOUT_MS`) tied to `API_TIMEOUT_MS` to abort dangling or stalled streams [frontend/src/lib/hooks/use-ask.ts:44-95]().

**Sources:** [tests/test_search_api.py:18-45](), [frontend/src/lib/hooks/use-ask.ts:44-95](), [frontend/src/lib/hooks/use-ask.test.tsx:24-34]()

---

# Page: Podcast Generation System

# Podcast Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/podcasts.py](api/routers/podcasts.py)
- [commands/podcast_commands.py](commands/podcast_commands.py)
- [docs/2-CORE-CONCEPTS/podcasts-explained.md](docs/2-CORE-CONCEPTS/podcasts-explained.md)
- [docs/3-USER-GUIDE/creating-podcasts.md](docs/3-USER-GUIDE/creating-podcasts.md)
- [docs/3-USER-GUIDE/interface-overview.md](docs/3-USER-GUIDE/interface-overview.md)
- [frontend/src/components/podcasts/EpisodeCard.test.tsx](frontend/src/components/podcasts/EpisodeCard.test.tsx)
- [open_notebook/podcasts/models.py](open_notebook/podcasts/models.py)
- [tests/test_podcast_audio_containment.py](tests/test_podcast_audio_containment.py)
- [tests/test_podcast_episode_model_resolution.py](tests/test_podcast_episode_model_resolution.py)
- [tests/test_podcast_job_status_batching.py](tests/test_podcast_job_status_batching.py)
- [tests/test_podcast_path.py](tests/test_podcast_path.py)
- [tests/test_podcast_speaker_profile.py](tests/test_podcast_speaker_profile.py)

</details>



## Purpose & Scope

The Podcast Generation System is an AI-powered pipeline that transforms research sources and notes into structured audio dialogues. It orchestrates multi-stage workflows—generating outlines, writing conversational transcripts, and synthesizing speech via text-to-speech (TTS) providers—running asynchronously via a background job queue. 

This is a parent overview page. For deep technical details, implementation specifics, and user workflows, refer to the following child pages:
- [Episode & Speaker Profiles](#7.1) — Detailed documentation of speaker personas, episode configurations, database models, API endpoints, and UI configuration panels.
- [Generation Pipeline](#7.2) — Technical breakdowns of the execution workflow, prompt templates, file containment (`PODCASTS_FOLDER`), TTS integration, and failure classification / retry logic.
- [Podcast UI & Playback](#7.3) — Frontend components including `GeneratePodcastDialog`, content selection trees, `EpisodeCard`, and podcast playback management.

---

## System Architecture

The podcast subsystem bridges user-defined configuration profiles with asynchronous execution layers via `surreal-commands`. 

### Component & Code Entity Mapping

The following diagram bridges natural language subsystem concepts to exact code entities across the API backend, command runner, and domain models.

```mermaid
graph TB
    subgraph "Frontend_And_API_Layer"
        Router["api/routers/podcasts.py"]
        Service["PodcastService (api/podcast_service.py)"]
    end
    
    subgraph "Domain_Model_Layer"
        EProfile["EpisodeProfile (open_notebook/podcasts/models.py)"]
        SProfile["SpeakerProfile (open_notebook/podcasts/models.py)"]
        Episode["PodcastEpisode (open_notebook/podcasts/models.py)"]
    end
    
    subgraph "Job_Execution_Layer"
        Cmd["generate_podcast_command (commands/podcast_commands.py)"]
        Builder["build_episode_output_dir (commands/podcast_commands.py)"]
        Failure["explain_generation_failure (commands/podcast_commands.py)"]
    end
    
    subgraph "External_Integration"
        PC["podcast_creator library"]
    end

    Router -->|"calls"| Service
    Service -->|"submits job"| Cmd
    Cmd -->|"loads config"| EProfile
    Cmd -->|"resolves speakers"| SProfile
    Cmd -->|"creates storage"| Builder
    Cmd -->|"invokes engine"| PC
    PC -->|"returns assets"| Cmd
    Cmd -->|"records state"| Episode
    Cmd -->|"handles errors"| Failure
```
**Sources:** [api/routers/podcasts.py:124-185](), [commands/podcast_commands.py:27-165](), [open_notebook/podcasts/models.py:39-180]()

---

## Domain Models & Profiles Overview

Podcast generation relies on two primary configuration entities managed in SurrealDB:
- **`EpisodeProfile`**: Defines the "director" settings, including language models for outline generation (`outline_llm`) and transcript writing (`transcript_llm`), token limits (`max_tokens`), segment counts (`num_segments`), and default briefing instructions [open_notebook/podcasts/models.py:39-83]().
- **`SpeakerProfile`**: Defines the "cast" (1 to 4 speakers), storing each participant's name, `voice_id`, backstory, personality, and associated TTS voice model [open_notebook/podcasts/models.py:132-166]().

| Natural Language Concept | Code Entity | Core Responsibilities |
| :--- | :--- | :--- |
| **Episode Profile** | `EpisodeProfile` | Controls outline/transcript LLMs, segments, language, and briefing templates [open_notebook/podcasts/models.py:39-83]() |
| **Speaker Profile** | `SpeakerProfile` | Manages voice models, speaker personas, and per-speaker overrides [open_notebook/podcasts/models.py:132-166]() |
| **Podcast Episode** | `PodcastEpisode` | Tracks execution job status, storage paths, and audio streaming metadata [api/routers/podcasts.py:109-122]() |

For full details, see [Episode & Speaker Profiles](#7.1).

**Sources:** [open_notebook/podcasts/models.py:39-180](), [api/routers/podcasts.py:109-122]()

---

## Generation Pipeline Overview

The podcast generation workflow executes asynchronously inside the worker framework when `generate_podcast_command` is invoked [commands/podcast_commands.py:120-123]().

### Pipeline Execution Flow

The sequence below illustrates how content and profiles flow through model resolution, output directory construction, and the `podcast-creator` library integration.

```mermaid
sequenceDiagram
    participant Worker as "Background Worker"
    participant Cmd as "generate_podcast_command (commands/podcast_commands.py)"
    participant Profiles as "EpisodeProfile & SpeakerProfile (open_notebook/podcasts/models.py)"
    participant Builder as "build_episode_output_dir (commands/podcast_commands.py)"
    participant Engine as "podcast_creator library"

    Worker->>Cmd: "PodcastGenerationInput"
    Cmd->>Profiles: "get_by_name() / resolve()"
    Cmd->>Profiles: "_resolve_model_config()"
    Cmd->>Builder: "build_episode_output_dir()"
    Cmd->>Engine: "configure() & create_podcast()"
    Note over Engine: 1. Generate Outline (LLM)
    Note over Engine: 2. Generate Transcript (LLM)
    Note over Engine: 3. Synthesize Audio (TTS)
    Engine-->>Cmd: "PodcastGenerationOutput"
    Cmd->>Worker: "Save audio path & transcript"
```
**Sources:** [commands/podcast_commands.py:27-165](), [open_notebook/podcasts/models.py:11-36]()

Key aspects of the pipeline covered in detail on child pages include:
- **Audio Containment**: Storing audio paths relative to `PODCASTS_FOLDER` and enforcing strict path resolution via `resolve_contained_audio_path()` [tests/test_podcast_path.py:32-46](), [tests/test_podcast_audio_containment.py:5-10]().
- **Error Classification**: Translating raw model errors (e.g., mismatched speaker names or unsupported TTS voices) into actionable hints using `explain_generation_failure()` [commands/podcast_commands.py:46-96]().

For full details, see [Generation Pipeline](#7.2).

**Sources:** [commands/podcast_commands.py:27-165](), [tests/test_podcast_path.py:32-46](), [tests/test_podcast_audio_containment.py:5-10]()

---

## Podcast UI & Playback Overview

The frontend layer provides interactive dialogs for initiating generation, content selection trees, and status tracking cards:
- **`GeneratePodcastDialog`**: Manages source and note selection across notebooks, calculates estimated token sizes, and accepts additional instructions [docs/3-USER-GUIDE/creating-podcasts.md:53-65]().
- **`EpisodeCard`**: Renders episode states (processing, queued, completed, failed), integrated audio players, expandable outlines/transcripts, and retry actions [docs/3-USER-GUIDE/creating-podcasts.md:71-80]().

For full details, see [Podcast UI & Playback](#7.3).

**Sources:** [docs/3-USER-GUIDE/creating-podcasts.md:53-80](), [frontend/src/components/podcasts/EpisodeCard.test.tsx:1-137]()

---

# Page: Episode & Speaker Profiles

# Episode & Speaker Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/episode_profiles.py](api/routers/episode_profiles.py)
- [api/routers/speaker_profiles.py](api/routers/speaker_profiles.py)
- [frontend/src/components/podcasts/EpisodeProfilesPanel.tsx](frontend/src/components/podcasts/EpisodeProfilesPanel.tsx)
- [frontend/src/components/podcasts/SpeakerProfilesPanel.tsx](frontend/src/components/podcasts/SpeakerProfilesPanel.tsx)
- [frontend/src/components/podcasts/forms/EpisodeProfileFormDialog.tsx](frontend/src/components/podcasts/forms/EpisodeProfileFormDialog.tsx)
- [tests/test_podcast_legacy_field_removal.py](tests/test_podcast_legacy_field_removal.py)

</details>



This page documents the profile system that customizes podcast generation in Open Notebook. Episode Profiles define generation parameters (LLM models, format, briefing), while Speaker Profiles configure Text-to-Speech (TTS) voices and speaker personas (1-4 speakers with personality, backstory, and voice identifiers).

---

## 1. Profile System Architecture

The podcast generation system uses a two-tier profile configuration that decouples speaker personas from episode formatting. All legacy provider and model string fields have been fully deprecated and removed via database migrations, transitioning entirely to model record references (`outline_llm`, `transcript_llm`, and `voice_model`) [tests/test_podcast_legacy_field_removal.py:17-23]().

Title: "Podcast Profile Architecture"
```mermaid
graph TB
    subgraph "Profile Configuration Layer"
        SP["SpeakerProfile open_notebook.podcasts.models.SpeakerProfile"]
        EP["EpisodeProfile open_notebook.podcasts.models.EpisodeProfile"]
    end
    
    subgraph "Execution Layer"
        Command["generate_podcast_command commands.podcast_commands.generate_podcast_command"]
        Creator["podcast_creator external_library"]
    end
    
    subgraph "Episode Record Layer"
        PE["PodcastEpisode open_notebook.podcasts.models.PodcastEpisode"]
    end
    
    EP -->|"references by ID"| SP
    PE -->|"snapshots as dict"| EP
    PE -->|"snapshots as dict"| SP
    Command -->|"loads profiles via EpisodeProfile.get_by_name"| EP
    Command -->|"loads profiles via SpeakerProfile.get_by_name"| SP
    Command -->|"executes via create_podcast"| Creator
    PE -->|"tracks status of"| Command
```
Sources: [frontend/src/lib/types/podcasts.ts:8-41](), [commands/podcast_commands.py:70-100](), [tests/test_podcast_legacy_field_removal.py:17-23]()

**Key Design Components:**
- **`SpeakerProfile`**: Reusable TTS configuration containing 1-4 speaker personas and a base voice model reference [frontend/src/lib/types/podcasts.ts:27-41]().
- **`EpisodeProfile`**: Reusable generation settings including model record IDs for outlines and transcripts, along with segment counts [frontend/src/lib/types/podcasts.ts:8-25]().
- **`PodcastEpisode`**: Stores immutable snapshots of both profiles as dictionaries to ensure historical consistency even if underlying templates are modified later.

Sources: [frontend/src/lib/types/podcasts.ts:8-41](), [commands/podcast_commands.py:70-100]()

---

## 2. Speaker Profile Domain Model & API

The `SpeakerProfile` class handles voice and personality configuration [api/routers/speaker_profiles.py:8](). It supports multiple speakers for flexible formats (e.g., solo, interview, or roundtable).

### Data Model & Backend API (`api/routers/speaker_profiles.py`)

Speaker profiles store a global `voice_model` pointing to a SurrealDB model record ID, along with a list of speaker configuration dictionaries (`speakers`) containing individual voice IDs, backstories, and personalities [api/routers/speaker_profiles.py:13-28]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Record ID in SurrealDB. |
| `name` | string | Unique profile identifier [api/routers/speaker_profiles.py:69-69](). |
| `description` | string | Profile description [api/routers/speaker_profiles.py:70-70](). |
| `voice_model` | Optional[str] | Global TTS model record ID [api/routers/speaker_profiles.py:71-71](). |
| `speakers` | List[Dict[str, Any]] | Array of 1 to 4 speaker configuration dicts [api/routers/speaker_profiles.py:72-74](). |

The router provides REST endpoints for CRUD operations and duplication:
- `GET /speaker-profiles` [api/routers/speaker_profiles.py:31-44]()
- `GET /speaker-profiles/{profile_name}` [api/routers/speaker_profiles.py:46-66]()
- `POST /speaker-profiles` [api/routers/speaker_profiles.py:77-98]()
- `PUT /speaker-profiles/{profile_id}` [api/routers/speaker_profiles.py:100-124]()
- `DELETE /speaker-profiles/{profile_id}` [api/routers/speaker_profiles.py:126-148]()
- `POST /speaker-profiles/{profile_id}/duplicate` [api/routers/speaker_profiles.py:150-181]()

Sources: [api/routers/speaker_profiles.py:1-181]()

---

## 3. Episode Profile Domain Model & API

The `EpisodeProfile` class defines how an episode is structured and which LLMs are used for outline and transcript generation [api/routers/episode_profiles.py:13-29]().

### Data Model & Backend API (`api/routers/episode_profiles.py`)

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Record ID in SurrealDB. |
| `name` | string | Unique profile name [api/routers/episode_profiles.py:121-121](). |
| `description` | string | Profile description [api/routers/episode_profiles.py:122-122](). |
| `speaker_config` | string | Speaker profile record ID [api/routers/episode_profiles.py:17-19](). |
| `outline_llm` | Optional[str] | Model record ID for segment outlines [api/routers/episode_profiles.py:130-130](). |
| `transcript_llm` | Optional[str] | Model record ID for dialogue generation [api/routers/episode_profiles.py:131-133](). |
| `language` | Optional[str] | Podcast language BCP 47 code [api/routers/episode_profiles.py:134-134](). |
| `default_briefing` | string | Default briefing template (Jinja) [api/routers/episode_profiles.py:135-135](). |
| `num_segments` | int | Number of podcast segments (3 to 20) [api/routers/episode_profiles.py:136-136](). |
| `max_tokens` | Optional[int] | Max output tokens for LLM generation [api/routers/episode_profiles.py:137-140](). |

The associated router exposes endpoints for listing, fetching, creating, updating, and deleting episode profiles, while dynamically resolving speaker profile names for front-end rendering via `_speaker_name_for` [api/routers/episode_profiles.py:37-118]().

Title: "Episode Profile Resolution Flow"
```mermaid
graph TD
    ClientReq["GET /api/episode-profiles api/routers/episode_profiles.py"]
    ListProfiles["EpisodeProfile.get_all api/routers/episode_profiles.py"]
    GetSpeakers["SpeakerProfile.get_all api/routers/episode_profiles.py"]
    MapResponse["_profile_to_response api/routers/episode_profiles.py"]
    
    ClientReq --> ListProfiles
    ListProfiles --> GetSpeakers
    GetSpeakers --> MapResponse
```
Sources: [api/routers/episode_profiles.py:31-94]()

---

## 4. Generation Pipeline & Migration Context

Migration 22 permanently dropped legacy provider and model strings (`outline_provider`, `outline_model`, `transcript_provider`, `transcript_model`, `tts_provider`, `tts_model`) from both profile types [tests/test_podcast_legacy_field_removal.py:17-23](). 

Title: "Migration 22 Field Cleanup"
```mermaid
graph LR
    LegacyCols["Legacy Fields outline_provider, tts_provider tests/test_podcast_legacy_field_removal.py"]
    Mig22["Migration 22 22.surrealql tests/test_podcast_legacy_field_removal.py"]
    ModernRefs["Model Record IDs outline_llm, voice_model api/routers/episode_profiles.py"]
    
    LegacyCols -->|"mapped before drop"| Mig22
    Mig22 -->|"drops legacy columns"| ModernRefs
```
Sources: [tests/test_podcast_legacy_field_removal.py:17-77]()

---

## 5. UI Implementation & Validation

The frontend manages speaker and episode profiles using specialized panels and Zod-validated dialog forms [frontend/src/components/podcasts/EpisodeProfilesPanel.tsx:58-61](), [frontend/src/components/podcasts/SpeakerProfilesPanel.tsx:47-50]().

### UI Components & Validation Rules

- **`EpisodeProfileFormDialog`**: Validates input constraints such as segment counts (integer between 3 and 20) and requires a valid speaker profile reference [frontend/src/components/podcasts/forms/EpisodeProfileFormDialog.tsx:38-55]().
- **`EpisodeProfilesPanel` & `SpeakerProfilesPanel`**: Render profile lists, track usage statistics to prevent deletion of in-use speaker profiles, and flag unconfigured models using the `needsModelSetup` helper [frontend/src/components/podcasts/EpisodeProfilesPanel.tsx:113-118](), [frontend/src/components/podcasts/SpeakerProfilesPanel.tsx:92-94]().

Sources: [frontend/src/components/podcasts/forms/EpisodeProfileFormDialog.tsx:38-55](), [frontend/src/components/podcasts/EpisodeProfilesPanel.tsx:113-118](), [frontend/src/components/podcasts/SpeakerProfilesPanel.tsx:92-94]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/podcasts.py](api/routers/podcasts.py)
- [commands/podcast_commands.py](commands/podcast_commands.py)
- [docs/7-DEVELOPMENT/podcasts.md](docs/7-DEVELOPMENT/podcasts.md)
- [frontend/src/components/podcasts/EpisodeCard.test.tsx](frontend/src/components/podcasts/EpisodeCard.test.tsx)
- [open_notebook/database/migrations/21.surrealql](open_notebook/database/migrations/21.surrealql)
- [open_notebook/database/migrations/21_down.surrealql](open_notebook/database/migrations/21_down.surrealql)
- [open_notebook/podcasts/audio_paths.py](open_notebook/podcasts/audio_paths.py)
- [open_notebook/podcasts/models.py](open_notebook/podcasts/models.py)
- [prompts/podcast/outline.jinja](prompts/podcast/outline.jinja)
- [prompts/podcast/transcript.jinja](prompts/podcast/transcript.jinja)
- [tests/test_podcast_audio_containment.py](tests/test_podcast_audio_containment.py)
- [tests/test_podcast_audio_paths.py](tests/test_podcast_audio_paths.py)
- [tests/test_podcast_episode_model_resolution.py](tests/test_podcast_episode_model_resolution.py)
- [tests/test_podcast_error_hints.py](tests/test_podcast_error_hints.py)
- [tests/test_podcast_job_status_batching.py](tests/test_podcast_job_status_batching.py)
- [tests/test_podcast_path.py](tests/test_podcast_path.py)
- [tests/test_podcast_prompt_templates.py](tests/test_podcast_prompt_templates.py)
- [tests/test_podcast_speaker_profile.py](tests/test_podcast_speaker_profile.py)

</details>



This document covers the podcast generation pipeline, which asynchronously transforms notebook content into multi-speaker audio episodes. The pipeline orchestrates outline generation, dialogue transcription, and text-to-speech (TTS) conversion through a command-based workflow integrated with the `surreal-commands` job queue.

---

## Overview of the Generation Process

Podcast generation is a multi-stage asynchronous operation powered by the `podcast-creator` library, while the Open Notebook backend manages profiles, states, and job tracking [docs/7-DEVELOPMENT/podcasts.md:1-3]().

**Key characteristics:**
- **Asynchronous execution**: Jobs run in the background via `surreal-commands` workers using the `@command("generate_podcast", ...)` decorator [commands/podcast_commands.py:120-120]().
- **Multi-stage workflow**: The process moves sequentially through outline generation, transcript generation, TTS synthesis, and audio post-processing [docs/7-DEVELOPMENT/podcasts.md:1-3]().
- **Profile-Driven Configuration**: Parameters are dictated by `EpisodeProfile` and `SpeakerProfile` domain entities referencing concrete `Model` records [open_notebook/podcasts/models.py:39-83, 132-152]().
- **UUID-based Storage**: Each episode is generated into a unique directory named with a UUID to prevent filesystem collisions and path traversal vulnerabilities [commands/podcast_commands.py:27-43]().

Sources: [commands/podcast_commands.py:27-43, 120-120](), [open_notebook/podcasts/models.py:39-83, 132-152](), [docs/7-DEVELOPMENT/podcasts.md:1-3]()

---

## Domain Model & Code Entity Space

The generation pipeline relies on structured models stored in SurrealDB and manipulated via Python classes.

**Podcast Generation Entity Map**

```mermaid
classDiagram
    class PodcastEpisode {
        <<SurrealDB Table: podcast_episode>>
        +String id
        +String name
        +RecordID command
        +Dict episode_profile
        +Dict speaker_profile
        +String audio_file
    }
    class EpisodeProfile {
        <<SurrealDB Table: episode_profile>>
        +String name
        +RecordID outline_llm
        +RecordID transcript_llm
        +String default_briefing
        +Int num_segments
        +Optional[int] max_tokens
    }
    class SpeakerProfile {
        <<SurrealDB Table: speaker_profile>>
        +String name
        +RecordID voice_model
        +List speakers
    }
    class Model {
        <<SurrealDB Table: model>>
        +String provider
        +String name
        +RecordID credential
    }
    PodcastEpisode --> EpisodeProfile : "snapshots"
    PodcastEpisode --> SpeakerProfile : "snapshots"
    EpisodeProfile --> Model : "outline_llm"
    EpisodeProfile --> Model : "transcript_llm"
    SpeakerProfile --> Model : "voice_model"
```

Sources: [open_notebook/podcasts/models.py:39-179](), [docs/7-DEVELOPMENT/podcasts.md:5-19]()

---

## Generation Workflow Implementation

The generation logic is encapsulated in `generate_podcast_command`, registered as a `surreal-commands` worker task [commands/podcast_commands.py:120-121]().

### 1. Configuration & Resolution
Before generation starts, the command resolves abstract model record IDs into concrete provider configurations and credentials. It validates that all necessary models (`outline_llm`, `transcript_llm`, and `voice_model`) are properly set [commands/podcast_commands.py:135-161](). The helper function `_resolve_model_config` fetches the `Model` record, loads its associated credential, applies provider key provisioning if needed, and injects optional `max_tokens` constraints [open_notebook/podcasts/models.py:11-36]().

### 2. Execution Flow

**Technical Execution Flow**

```mermaid
sequenceDiagram
    participant Worker as "surreal-commands Worker"
    participant Cmd as "generate_podcast_command()"
    participant DB as "SurrealDB"
    participant PC as "podcast_creator"
    participant AI as "Model / AI Provider"

    Worker->>Cmd: "invoke(input_data: PodcastGenerationInput)"
    Cmd->>DB: "EpisodeProfile.get_by_name()"
    Cmd->>DB: "SpeakerProfile.resolve()"
    Cmd->>Cmd: "_resolve_model_config() for models"
    Cmd->>PC: "create_podcast()"
    activate PC
    PC->>AI: "Generate Outline (outline.jinja)"
    AI-->>PC: "JSON Outline"
    PC->>AI: "Generate Transcript (transcript.jinja)"
    AI-->>PC: "JSON Transcript"
    PC->>AI: "TTS Synthesis"
    AI-->>PC: "Audio Chunks"
    PC->>PC: "Stitch & Save MP3"
    deactivate PC
    PC-->>Cmd: "Podcast Generation Results"
    Cmd->>Worker: "PodcastGenerationOutput"
```

Sources: [commands/podcast_commands.py:121-164](), [open_notebook/podcasts/models.py:11-36]()

---

## Prompt Engineering & Templates

The pipeline uses Jinja2 templates in `prompts/podcast/` that shadow the underlying library's bundled templates [docs/7-DEVELOPMENT/podcasts.md:21-24]().

### Outline Generation (`outline.jinja`)
This template guides the model to produce a structured JSON outline given a briefing, context, and speakers [prompts/podcast/outline.jinja:1-33](). It requires a fixed number of segments (`num_segments`), each with a name, detailed description, and a sizing parameter (`short`, `medium`, or `long`) [prompts/podcast/outline.jinja:33-51]().

### Transcript Generation (`transcript.jinja`)
This template generates the dialogue script. It adapts dynamically based on whether the episode features a solo speaker or multiple speakers [prompts/podcast/transcript.jinja:47-78](). It incorporates strict formatting instructions and enforces language constraints via the `language` variable [prompts/podcast/transcript.jinja:30-34](). Extended thinking models are instructed to enclose reasoning inside `<think>` blocks, leaving raw JSON outside [prompts/podcast/transcript.jinja:129-132]().

Sources: [prompts/podcast/outline.jinja:1-74](), [prompts/podcast/transcript.jinja:1-132](), [docs/7-DEVELOPMENT/podcasts.md:21-29]()

---

## TTS Integration and Audio Paths

The TTS stage maps speakers to voice IDs and models via `podcast-creator` [commands/podcast_commands.py:21-25]().

- **Output Directory Structure**: Output directories are constructed securely via `build_episode_output_dir()`, which utilizes a random UUID to avoid issues with special characters or path traversal [commands/podcast_commands.py:27-43]().
- **Audio Containment**: The `PodcastEpisode.audio_file` field stores a path relative to `PODCASTS_FOLDER` [docs/7-DEVELOPMENT/podcasts.md:9](). Write operations validate paths via `to_relative_audio_path()` and reads are guarded by `resolve_contained_audio_path()`, which rejects absolute paths, `file://` URIs, and directory traversal attempts (`..`) [open_notebook/podcasts/audio_paths.py]().

Sources: [commands/podcast_commands.py:27-43](), [open_notebook/podcasts/audio_paths.py](), [docs/7-DEVELOPMENT/podcasts.md:9]()

---

## Failure Handling, Error Hints, and Retry Logic

Podcast generation failures can stem from invalid speaker names, unsupported TTS voices, API entity lookup errors, or malformed JSON responses [commands/podcast_commands.py:46-96]().

- **Error Hints**: The function `explain_generation_failure()` inspects exception messages and maps them to actionable user guidance (e.g., verifying speaker profile voices or adjusting `max_tokens` limits) [commands/podcast_commands.py:46-96]().
- **Retry Policy**: The job decorator configures `max_attempts: 1` — **no automatic retries** are performed at the worker level [commands/podcast_commands.py:120-120](), [docs/7-DEVELOPMENT/podcasts.md:36](). This prevents duplicate episode creation on mid-run failures. Retries are explicitly user-initiated through the API retry endpoint [docs/7-DEVELOPMENT/podcasts.md:36]().

Sources: [commands/podcast_commands.py:46-96, 120-120](), [docs/7-DEVELOPMENT/podcasts.md:31-38]()

---

# Page: Podcast UI & Playback

# Podcast UI & Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/podcasts/ContentSelectionPanel.tsx](frontend/src/components/podcasts/ContentSelectionPanel.tsx)
- [frontend/src/components/podcasts/EpisodeCard.tsx](frontend/src/components/podcasts/EpisodeCard.tsx)
- [frontend/src/components/podcasts/GeneratePodcastDialog.tsx](frontend/src/components/podcasts/GeneratePodcastDialog.tsx)
- [frontend/src/components/podcasts/generate-podcast-selection.ts](frontend/src/components/podcasts/generate-podcast-selection.ts)
- [frontend/src/lib/types/podcasts.ts](frontend/src/lib/types/podcasts.ts)

</details>



This page documents the frontend architecture and implementation for Open Notebook's podcast generation and playback system. It covers the core TypeScript data models, the `GeneratePodcastDialog` workflow, granular content selection panels, utility functions for context mapping, and the `EpisodeCard` component handling audio playback, asset fetching, and metadata visualization.

---

## 1. Podcast Domain Types & Data Structures

The frontend typing layer for podcasts is defined in `frontend/src/lib/types/podcasts.ts`. It models episodes, execution statuses, speaker and episode profiles, and historical profile snapshots captured at generation time.

Key types include:
- `EpisodeStatus`: Tracks execution lifecycle states (`running`, `processing`, `completed`, `failed`, `error`, `pending`, `submitted`, `unknown`) [frontend/src/lib/types/podcasts.ts:1-9]().
- `EpisodeProfile` & `SpeakerProfile`: Define configuration templates for generating audio briefings and voice assignments [frontend/src/lib/types/podcasts.ts:11-41]().
- `EpisodeProfileSnapshot` & `SpeakerProfileSnapshot`: Historical immutable snapshots of configuration settings serialized directly onto generated episodes [frontend/src/lib/types/podcasts.ts:54-71]().
- `PodcastEpisode`: Represents a single generated episode, including metadata, references to snapshots, optional outline/transcript JSON objects, and asset storage paths [frontend/src/lib/types/podcasts.ts:78-91]().

Helper functions assist with status groupings and usage calculation:
- `groupEpisodesByStatus(episodes)`: Categorizes an array of episodes into `running`, `completed`, `failed`, and `pending` status groups [frontend/src/lib/types/podcasts.ts:124-149]().
- `speakerUsageMap(speakerProfiles, episodeProfiles)`: Computes reference counts for speaker profile utilization across episode profiles [frontend/src/lib/types/podcasts.ts:151-178]().
- `needsModelSetup(profile)`: Validates whether a given profile lacks required LLM or TTS model bindings [frontend/src/lib/types/podcasts.ts:180-188]().

Sources: `frontend/src/lib/types/podcasts.ts`

---

## 2. Podcast Generation Dialog & State Management

The `GeneratePodcastDialog` component (`frontend/src/components/podcasts/GeneratePodcastDialog.tsx`) provides the modal interface for initiating new podcast generation jobs. It coordinates notebook fetching, dynamic per-notebook source/note loading, token calculations, and job submission.

Key responsibilities and state elements:
- Queries notebooks via `useNotebooks()` and episode profiles via `useEpisodeProfiles()` [frontend/src/components/podcasts/GeneratePodcastDialog.tsx:59-60]().
- Uses TanStack Query's `useQueries` hook to lazily fetch sources and notes for expanded or selected notebooks [frontend/src/components/podcasts/GeneratePodcastDialog.tsx:73-91]().
- Manages local states for `selections`, `episodeProfileId`, `episodeName`, and custom `instructions` [frontend/src/components/podcasts/GeneratePodcastDialog.tsx:49-54]().
- Triggers background mutations via the `useGeneratePodcast` hook when a user confirms generation [frontend/src/components/podcasts/GeneratePodcastDialog.tsx:61]().

Sources: `frontend/src/components/podcasts/GeneratePodcastDialog.tsx`

---

## 3. Granular Content Selection & Context Configuration

The content selection subsystem relies on `ContentSelectionPanel` (`frontend/src/components/podcasts/ContentSelectionPanel.tsx`) and selection helper utilities (`frontend/src/components/podcasts/generate-podcast-selection.ts`).

### Selection Modes and Data Flow
Each source and note within a notebook can be assigned a granular inclusion mode:
- `SourceMode`: `'off' | 'insights' | 'full'` [frontend/src/components/podcasts/generate-podcast-selection.ts:3]().
- `getSourceDefaultMode(source)`: Automatically defaults sources with existing insights to `'insights'`, falling back to `'full'` [frontend/src/components/podcasts/generate-podcast-selection.ts:45-47]().
- `selectionsToContextConfigs(selections)`: Transforms nested UI selection states into structured `NotebookContextConfig` objects ready for backend consumption, stripping out unselected items [frontend/src/components/podcasts/generate-podcast-selection.ts:53-89]().

```mermaid
title "Podcast Content Selection Data Flow"
graph TD
    A["UserInteractions"] --> B["ContentSelectionPanel"]
    B --> C["NotebookSelectionRecord"]
    C --> D["selectionsToContextConfigs"]
    D --> E["NotebookContextConfigArray"]
    E --> F["PodcastGenerationRequest"]
    
    subgraph "Selection Helpers"
    C
    D
    E
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
Sources: `frontend/src/components/podcasts/ContentSelectionPanel.tsx`, `frontend/src/components/podcasts/generate-podcast-selection.ts`

---

## 4. Episode Playback & Management

The `EpisodeCard` component (`frontend/src/components/podcasts/EpisodeCard.tsx`) handles individual episode rendering, status badge visualization, transcript and outline modal drawers, deletion triggers, retry actions, and secure audio asset loading.

### Protected Audio Asset Loading
Because generated podcast audio assets may require authentication, `EpisodeCard` resolves asset URLs asynchronously:
1. Calls `resolvePodcastAssetUrl(episode.audio_url ?? episode.audio_file)` to obtain the target path [frontend/src/components/podcasts/EpisodeCard.tsx:172]().
2. Uses `apiClient.get<Blob>()` with `responseType: 'blob'` to pass authorization headers when fetching protected endpoints [frontend/src/components/podcasts/EpisodeCard.tsx:182-184]().
3. Creates a local object URL via `URL.createObjectURL(response.data)` and cleans up memory on unmount using `URL.revokeObjectURL()` [frontend/src/components/podcasts/EpisodeCard.tsx:186,198-200]().

Sources: `frontend/src/components/podcasts/EpisodeCard.tsx`

---

## 5. Component Interaction & Architecture Mapping

The following diagrams map user-facing interface components to their underlying TypeScript definitions, API integration modules, and data transformation routines.

```mermaid
title "Podcast UI Component & Code Entity Mapping"
graph TD
    UI1["GeneratePodcastDialog"] --> TS1["PodcastGenerationRequest"]
    UI1 --> COMP1["ContentSelectionPanel"]
    COMP1 --> UTIL1["selectionsToContextConfigs"]
    COMP1 --> UTIL2["getSourceDefaultMode"]
    
    UI2["EpisodeCard"] --> TS2["PodcastEpisode"]
    UI2 --> TS3["EpisodeStatus"]
    UI2 --> API1["resolvePodcastAssetUrl"]
    UI2 --> API2["apiClient"]

    subgraph "Types Layer"
    TS1
    TS2
    TS3
    end

    subgraph "API & Utils Layer"
    UTIL1
    UTIL2
    API1
    API2
    end

    style UI1 fill:none
    style UI2 fill:none
    style COMP1 fill:none
    style TS1 fill:none
    style TS2 fill:none
    style TS3 fill:none
    style UTIL1 fill:none
    style UTIL2 fill:none
    style API1 fill:none
    style API2 fill:none
```

```mermaid
title "Podcast Generation Workflow Entity Mapping"
graph LR
    User["User Selection"] --> Panel["ContentSelectionPanel.tsx"]
    Panel --> Helper["generate-podcast-selection.ts"]
    Helper --> Dialog["GeneratePodcastDialog.tsx"]
    Dialog --> Hook["useGeneratePodcast"]
    Hook --> Payload["PodcastGenerationRequest"]

    style User fill:none
    style Panel fill:none
    style Helper fill:none
    style Dialog fill:none
    style Hook fill:none
    style Payload fill:none
```
Sources: `frontend/src/components/podcasts/GeneratePodcastDialog.tsx`, `frontend/src/components/podcasts/ContentSelectionPanel.tsx`, `frontend/src/components/podcasts/generate-podcast-selection.ts`, `frontend/src/lib/types/podcasts.ts`

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md)
- [docs/assets/asset_list.png](docs/assets/asset_list.png)
- [docs/assets/hero.svg](docs/assets/hero.svg)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/vitest.config.ts](frontend/vitest.config.ts)

</details>



## Purpose and Scope

This page serves as a high-level overview of the Next.js 16 frontend architecture for Open Notebook. The frontend provides a responsive browser-based user interface built with React 19, Tailwind CSS, and TanStack Query, interacting directly with the FastAPI backend. 

As a parent page, this document summarizes core architectural layers and routes readers to detailed child pages for specific subsystems:
- For Next.js App Router structure, layouts, and proxying, see [Application Structure & Routing](#8.1)
- For Radix UI primitives, design tokens, and Markdown rendering, see [UI Components & Design System](#8.2)
- For multilingual localization, `i18next`, and date formatting, see [Internationalization System](#8.3)
- For TanStack Query caching and Zustand client stores, see [State Management & Data Fetching](#8.4)
- For real-time SSE streaming chat and scoped search, see [Chat & Search Interface](#8.5)
- For notebook organization, file uploads, and source management, see [Source & Notebook Management UI](#8.6)
- For Axios configuration, interceptors, and error handling, see [API Client Architecture](#8.7)
- For settings forms, credential dialogs, and transformation editors, see [Settings & Transformations UI](#8.8)

Sources: [frontend/package.json:15-62](), [frontend/AGENTS.md:1-36]()

---

## Technology Stack & Core Layers

The frontend stack leverages modern React 19 concurrent features and type-safe utilities. All styling complies with a strict design token contract defined in global CSS [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]().

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Next.js** | 16.3.8 | Framework with App Router and standalone Node server output |
| **React** | 19.3.0 | Component rendering engine |
| **TanStack Query** | 5.103.3 | Server state synchronization, caching, and cache invalidation |
| **Zustand** | 5.0.15 | Client state management (auth, theme) |
| **Axios** | 1.20.0 | HTTP client for REST requests (`apiClient`) |
| **Tailwind CSS** | 4.x | Utility-first styling via semantic tokens |
| **i18next** | 25.7.3 | Internationalization and multi-language support |

Sources: [frontend/package.json:15-62](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

---

## Architecture Overview

### Natural Language to Code Entity Mapping

The diagram below bridges natural language concepts of the frontend architecture to concrete code entities and file paths within the repository.

```mermaid
graph TB
    subgraph "Natural Language Space"
        LayoutSystem["App Layout & Navigation"]
        StateEngine["Server & Client State"]
        APIClient["HTTP Request Interceptor"]
        DesignTokens["Design Token System"]
    end

    subgraph "Code Entity Space"
        AppShell["src/components/layout/AppShell.tsx"]
        AppSidebar["src/components/layout/AppSidebar.tsx"]
        QueryHooks["src/lib/hooks/"]
        ZustandStores["src/lib/stores/"]
        AxiosClient["src/lib/api/client.ts"]
        GlobalCSS["src/app/globals.css"]
    end

    LayoutSystem --> AppShell
    LayoutSystem --> AppSidebar
    StateEngine --> QueryHooks
    StateEngine --> ZustandStores
    APIClient --> AxiosClient
    DesignTokens --> GlobalCSS
```

Sources: [frontend/AGENTS.md:1-36](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-20]()

---

## Subsystem Overviews and Child Pages

### 1. Application Structure & Routing
The application utilizes the Next.js App Router convention, separating routes into authentication groups `(auth)` and protected dashboard groups `(dashboard)`. Custom runtime configuration handles dynamic backend URL discovery, and `next.config.ts` rewrites proxy API requests to the FastAPI backend.
- For details, see [Application Structure & Routing](#8.1)

Sources: [frontend/AGENTS.md:1-36]()

### 2. UI Components & Design System
The UI relies on accessible Radix UI primitives styled via Tailwind CSS. Visual identity is strictly enforced through semantic tokens defined in `globals.css` [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-15](), ensuring consistent theming across light and dark modes without manual color twins.
- For details, see [UI Components & Design System](#8.2)

Sources: [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

### 3. Internationalization System
Open Notebook supports extensive localization (14 locales) through `i18next`. Every user-facing string is routed through the translation function `t('section.key')`, backed by parity checks and integration with `date-fns` for locale-aware formatting.
- For details, see [Internationalization System](#8.3)

Sources: [frontend/AGENTS.md:14-14]()

### 4. State Management & Data Fetching
Server state is managed through TanStack Query hooks in `src/lib/hooks/`, featuring automatic cache invalidation and mutation toasts via Sonner. Client-side state (such as authentication and themes) is handled by persisted Zustand stores with strict SSR hydration guards.
- For details, see [State Management & Data Fetching](#8.4)

Sources: [frontend/AGENTS.md:16-28]()

### 5. Chat & Search Interface
Interactive chat panels utilize Server-Sent Events (SSE) for real-time token streaming (`useAsk`). Advanced buffering ensures safe parsing of JSON fragments, markdown rendering, and math typesetting via KaTeX.
- For details, see [Chat & Search Interface](#8.5)

Sources: [frontend/AGENTS.md:25-25]()

### 6. Source & Notebook Management UI
This subsystem manages hierarchical notes, source document ingestion wizards, file uploads with multipart boundary handling, and real-time status polling via hooks like `useSourceStatus`.
- For details, see [Source & Notebook Management UI](#8.6)

Sources: [frontend/AGENTS.md:18-26]()

### 7. API Client Architecture
All HTTP traffic flows through a single centralized Axios instance (`apiClient`), which automatically injects Bearer tokens retrieved from local storage and handles multipart serialization.
- For details, see [API Client Architecture](#8.7)

Sources: [frontend/AGENTS.md:16-18]()

### 8. Settings & Transformations UI
Provides user-facing configuration screens for provider credentials, model discovery, and prompt template playgrounds for custom AI transformations.
- For details, see [Settings & Transformations UI](#8.8)

Sources: [frontend/AGENTS.md:1-36]()

---

## Data Flow & Request Lifecycle

The following diagram illustrates how user interactions trigger data fetching and state updates across the client-server boundary.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Component as "React Component"
    participant Hook as "TanStack Query Hook"
    participant Client as "apiClient (Axios)"
    participant API as "FastAPI Backend"

    User->>Component: "Trigger Action (e.g. Create Notebook)"
    Component->>Hook: "Invoke Mutation / Query"
    Hook->>Client: "HTTP POST /api/notebooks"
    Client->>API: "Send Request with Bearer Token"
    API-->>Client: "JSON Response"
    Client-->>Hook: "Return Typed Data"
    Hook->>Component: "Invalidate Cache & Update UI"
```

Sources: [frontend/AGENTS.md:16-17]()

---

# Page: Application Structure & Routing

# Application Structure & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.worktreeinclude](.worktreeinclude)
- [frontend/next.config.ts](frontend/next.config.ts)
- [frontend/src/app/(dashboard)/layout.tsx](frontend/src/app/(dashboard)/layout.tsx)
- [frontend/src/app/config/route.test.ts](frontend/src/app/config/route.test.ts)
- [frontend/src/app/config/route.ts](frontend/src/app/config/route.ts)
- [frontend/src/components/common/CommandPalette.tsx](frontend/src/components/common/CommandPalette.tsx)
- [frontend/src/components/common/ThemeToggle.tsx](frontend/src/components/common/ThemeToggle.tsx)
- [frontend/src/components/layout/AppShell.tsx](frontend/src/components/layout/AppShell.tsx)
- [frontend/src/components/layout/AppSidebar.test.tsx](frontend/src/components/layout/AppSidebar.test.tsx)
- [frontend/src/components/layout/AppSidebar.tsx](frontend/src/components/layout/AppSidebar.tsx)
- [frontend/src/components/layout/SetupBanner.tsx](frontend/src/components/layout/SetupBanner.tsx)
- [frontend/src/lib/config.ts](frontend/src/lib/config.ts)
- [frontend/src/lib/hooks/use-create-dialogs.tsx](frontend/src/lib/hooks/use-create-dialogs.tsx)
- [frontend/src/test/setup.ts](frontend/src/test/setup.ts)

</details>



This document covers the Next.js 16 frontend application structure, including the App Router architecture, directory organization, routing patterns, proxy middleware, layout shells, and the runtime configuration route. The frontend provides the user interface for all Open Notebook features and serves as the primary gateway for interacting with the FastAPI backend.

## Next.js App Router & Directory Structure

Open Notebook utilizes the Next.js App Router for its frontend architecture. The project is organized into a modular structure that separates routing logic, UI components, and business logic.

| Directory | Purpose | Code Reference |
|---|---|---|
| `frontend/src/app` | App Router routes, layouts, and page components. | [frontend/tsconfig.json:26-29]() |
| `frontend/src/components` | Shared UI components, layout shells, and feature-specific components. | [frontend/tsconfig.json:26-29]() |
| `frontend/src/lib` | Core libraries, API clients, custom hooks, and state management stores. | [frontend/tsconfig.json:26-29]() |
| `frontend/public` | Static assets like the application logo and images. | |

### Routing Organization
The application uses file-based routing within the `src/app` directory:
*   **Root Layout**: Defines the global HTML structure and base context providers in [frontend/src/app/layout.tsx:20-46]().
*   **Dashboard Group `(dashboard)`**: Uses a route group to apply a shared layout (sidebar, command palette, error boundaries) to authenticated pages without altering the URL path, defined in [frontend/src/app/(dashboard)/layout.tsx:13-63]().
*   **Feature Routes**: Specific paths like `/notebooks`, `/sources`, `/search`, and `/settings` correspond to the main application modules mapped in [frontend/src/components/layout/AppSidebar.tsx:46-75]().

Sources: [frontend/src/app/(dashboard)/layout.tsx:1-63](), [frontend/src/app/layout.tsx:1-46](), [frontend/src/components/layout/AppSidebar.tsx:46-75](), [frontend/tsconfig.json:25-30]()

---

## Application Shell, Dashboard Layout & Navigation

The `DashboardLayout` component (`[frontend/src/app/(dashboard)/layout.tsx:13-63]()`) serves as the primary wrapper for the authenticated experience. It handles session-based version checks via `useVersionCheck` [frontend/src/app/(dashboard)/layout.tsx:23](), authentication checks via `useAuth` [frontend/src/app/(dashboard)/layout.tsx:18](), and provides global UI utilities and context providers.

### Initialization & Auth Guard
The layout implements an authentication check using `useAuth`. If a user is not authenticated, it stores the current path in `sessionStorage` for post-login redirection and routes the user to `/login` via `useRouter` [frontend/src/app/(dashboard)/layout.tsx:25-38]().

### UI Providers & Wrapping Components
The dashboard wraps children in several essential providers:
*   `ErrorBoundary` [frontend/src/app/(dashboard)/layout.tsx:55]()
*   `CreateDialogsProvider` [frontend/src/app/(dashboard)/layout.tsx:56]()
*   `ModalProvider` [frontend/src/app/(dashboard)/layout.tsx:58]()
*   `CommandPalette` [frontend/src/app/(dashboard)/layout.tsx:59]()

### Navigation Mapping Diagram
The following diagram bridges navigation concepts with specific code entities and components in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        AuthCheck["Authentication Guard"]
        SidebarNav["Sidebar Navigation"]
        CmdPalette["Command Palette (Ctrl+K)"]
    end

    subgraph "Code Entity Space"
        DashboardLayout["DashboardLayout() in frontend/src/app/(dashboard)/layout.tsx"]
        UseAuth["useAuth() in frontend/src/lib/hooks/use-auth.ts"]
        AppSidebar["AppSidebar() in frontend/src/components/layout/AppSidebar.tsx"]
        CommandPalette["CommandPalette() in frontend/src/components/common/CommandPalette.tsx"]
        CreateDialogs["CreateDialogsProvider() in frontend/src/lib/hooks/use-create-dialogs.tsx"]
    end

    AuthCheck -->|Validates session| UseAuth
    DashboardLayout -->|Protects routes| UseAuth
    SidebarNav -->|Renders links| AppSidebar
    CmdPalette -->|Triggers actions| CommandPalette
    CommandPalette -->|Opens dialogs| CreateDialogs
```

Sources: [frontend/src/app/(dashboard)/layout.tsx:1-63](), [frontend/src/components/layout/AppSidebar.tsx:46-105](), [frontend/src/components/common/CommandPalette.tsx:35-131](), [frontend/src/lib/hooks/use-create-dialogs.tsx:16-39]()

---

## API Proxy & Middleware (`next.config.ts`)

To simplify deployment and avoid Cross-Origin Resource Sharing (CORS) complexities, the Next.js server acts as a proxy for the FastAPI backend.

### Rewrites Configuration
In `frontend/next.config.ts`, the application defines a rewrite rule (`rewrites()`) that forwards all requests starting with `/api/` to the `INTERNAL_API_URL` (defaulting to `http://localhost:5055`) [frontend/next.config.ts:28-42](). This allows the frontend to call relative API paths, which the Next.js server transparently proxies to the backend.

### Large File Support
The configuration increases `proxyClientMaxBodySize` to `'100mb'` within the `experimental` block to support large file uploads through the `/api/*` rewrite proxy to FastAPI [frontend/next.config.ts:19-23]().

### Legacy Redirects
A redirect rule maps the legacy API key settings route to the canonical models route (`/settings/api-keys` -> `/settings/models`) for backward compatibility [frontend/next.config.ts:46-54]().

Sources: [frontend/next.config.ts:1-57]()

---

## Runtime Configuration Discovery & `/config` Route

Open Notebook supports a "Build Once, Run Anywhere" philosophy using a runtime configuration discovery mechanism in `frontend/src/lib/config.ts` paired with a server-side route in `frontend/src/app/config/route.ts`.

### Configuration Resolution Priority (`fetchConfig`)
The `fetchConfig` function determines the API URL using the following priority order:
1.  **Runtime Endpoint**: Attempts to fetch from the Next.js `/config` route via `fetch('/config')` [frontend/src/lib/config.ts:73-75]().
2.  **Build-time Variable**: Falls back to `process.env.NEXT_PUBLIC_API_URL` [frontend/src/lib/config.ts:92]().
3.  **Smart Default**: Uses a relative path (`''`) to leverage Next.js Rewrites [frontend/src/lib/config.ts:97]().

### Runtime Configuration Endpoint (`/config`)
The Next.js server exposes an API route at `frontend/src/app/config/route.ts` to supply environment variables to the client at runtime. The `GET` handler implements strict hostname validation using `isValidHostname` [frontend/src/app/config/route.ts:13-19]() and `extractHostname` [frontend/src/app/config/route.ts:29-39]() to prevent host header injection attacks.

### Runtime Configuration Flow Diagram
The following diagram bridges the runtime configuration process to underlying code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientInit["Client Initialization"]
        RuntimeFetch["Fetch /config Route"]
        HostValidation["Host Header Validation"]
    end

    subgraph "Code Entity Space"
        GetConfig["getConfig() in frontend/src/lib/config.ts"]
        FetchConfig["fetchConfig() in frontend/src/lib/config.ts"]
        RouteHandler["GET() in frontend/src/app/config/route.ts"]
        ValidHost["isValidHostname() in frontend/src/app/config/route.ts"]
        ExtractHost["extractHostname() in frontend/src/app/config/route.ts"]
    end

    ClientInit -->|Calls| GetConfig
    GetConfig -->|Invokes| FetchConfig
    FetchConfig -->|HTTP GET /config| RouteHandler
    RouteHandler -->|Parses headers| ExtractHost
    RouteHandler -->|Sanitizes input| ValidHost
    ValidHost -->|Returns apiUrl JSON| FetchConfig
```

Sources: [frontend/src/lib/config.ts:22-140](), [frontend/src/app/config/route.ts:1-115]()

---

## Data Flow: Frontend to Backend Proxy

The following sequence diagram illustrates how a client request travels through the Next.js frontend proxy to reach the FastAPI backend:

```mermaid
sequenceDiagram
    participant B as "Browser Client"
    participant N_FE as "Next.js Server (frontend/next.config.ts)"
    participant F_API as "FastAPI Backend (port 5055)"

    Note over B: User action (e.g., file upload)
    B->>N_FE: POST /api/v1/sources/upload
    Note right of N_FE: rewrites() matches '/api/:path*'
    Note right of N_FE: proxyClientMaxBodySize: '100mb'
    N_FE->>F_API: Forward to INTERNAL_API_URL/api/v1/sources/upload
    F_API-->>N_FE: 201 Created / Response JSON
    N_FE-->>B: 201 Created / Response JSON
```

Sources: [frontend/next.config.ts:25-42](), [frontend/src/lib/config.ts:95-97]()

---

# Page: UI Components & Design System

# UI Components & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md)
- [docs/assets/asset_list.png](docs/assets/asset_list.png)
- [docs/assets/hero.svg](docs/assets/hero.svg)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/src/app/(dashboard)/transformations/components/TransformationPlayground.tsx](frontend/src/app/(dashboard)/transformations/components/TransformationPlayground.tsx)
- [frontend/src/app/globals.css](frontend/src/app/globals.css)
- [frontend/src/components/sources/AddSourceDialog.tsx](frontend/src/components/sources/AddSourceDialog.tsx)
- [frontend/src/components/ui/dialog.tsx](frontend/src/components/ui/dialog.tsx)
- [frontend/src/components/ui/markdown-editor.test.tsx](frontend/src/components/ui/markdown-editor.test.tsx)
- [frontend/src/components/ui/markdown-editor.tsx](frontend/src/components/ui/markdown-editor.tsx)
- [frontend/src/components/ui/markdown-renderer.test.tsx](frontend/src/components/ui/markdown-renderer.test.tsx)
- [frontend/src/components/ui/markdown-renderer.tsx](frontend/src/components/ui/markdown-renderer.tsx)
- [frontend/src/components/ui/textarea.tsx](frontend/src/components/ui/textarea.tsx)
- [frontend/src/components/ui/wizard-container.tsx](frontend/src/components/ui/wizard-container.tsx)
- [frontend/src/lib/stores/theme-store.ts](frontend/src/lib/stores/theme-store.ts)
- [frontend/src/lib/utils/katex-options.ts](frontend/src/lib/utils/katex-options.ts)

</details>



This page documents the UI component architecture, styling design tokens, themes, and rich text editors/renderers used in Open Notebook's Next.js 16 frontend. The application leverages Radix UI primitives and Tailwind CSS v4 to enforce a cohesive, accessible, and theme-aware visual language known as "Quiet Green" [frontend/src/app/globals.css:7-19]().

For application routing and structure, see page 8.1. For state management and data fetching, see page 8.4.

## Design System Overview & "Quiet Green" Foundation

Open Notebook’s visual system is defined in `frontend/src/app/globals.css` and governed by [ADR-011](../docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md). Instead of scattering raw Tailwind palette classes (e.g. `text-red-600`, `bg-amber-50`) or hardcoding dark mode twins across components, all visual elements consume semantic custom-property tokens.

### Key Architectural Laws of the Design System
- **Fern acts, Teal speaks**: Fern (`--fern`) is the action/primary brand color; Teal (`--teal`) represents the AI/system voice.
- **Red destroys, and only destroys**: Destructive states and actions use the system error color exclusively for operations that remove data.
- **Warn is clay**: Warnings use clay/warn tokens rather than hijacking primary action colors.
- **Surface preservation**: Colors never wash a reading surface (`--surface` and `--card` maintain clean background tones).
- **Depth & Geometry**: Hairline borders separate structures; popovers own the single real shadow (`--shadow-pop`). Geometry is squared (`--radius-sm` through `--radius-xl` ranging from 4px to 6px) to project a precise tool aesthetic.

**Design Foundation & Component Layering Architecture**
```mermaid
graph TD
    subgraph "Design_Foundation_globals.css"
        RawPalette["Raw Hues (fern, sage, gold, teal, clay...)"]
        SemanticSlots["Semantic Slots (surfaces, ink, hairlines, danger)"]
        ProductVocab["Product Vocabularies (--type-*, --cite-*, --ctx-*)"]
        ThemeStore["Zustand Theme Store (theme-store.ts)"]
    end
    
    subgraph "UI_Component_Layer"
        RadixPrimitives["Radix UI Primitives (@radix-ui/*)"]
        TailwindV4["Tailwind CSS v4 (@theme inline)"]
        DialogComp["dialog.tsx"]
        MarkdownEditor["markdown-editor.tsx"]
        MarkdownRenderer["markdown-renderer.tsx"]
    end
    
    subgraph "Domain_Components"
        AddSourceDialog["AddSourceDialog.tsx"]
        TransformationPlayground["TransformationPlayground.tsx"]
        NoteEditorDialog["NoteEditorDialog.tsx"]
    end
    
    ThemeStore -->|Applies .dark class to root| TailwindV4
    RawPalette --> SemanticSlots
    SemanticSlots --> TailwindV4
    ProductVocab --> TailwindV4
    TailwindV4 --> DialogComp
    TailwindV4 --> MarkdownEditor
    TailwindV4 --> MarkdownRenderer
    RadixPrimitives --> DialogComp
    DialogComp --> AddSourceDialog
    MarkdownEditor --> NoteEditorDialog
    MarkdownRenderer --> TransformationPlayground
```

Sources: [frontend/src/app/globals.css:1-133](), [frontend/src/lib/stores/theme-store.ts:1-62](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

## Theming & Design Tokens

The frontend supports `light`, `dark`, and `system` theme modes managed by `useThemeStore` (`frontend/src/lib/stores/theme-store.ts`) [frontend/src/lib/stores/theme-store.ts:1-62](). 

### Theme Hydration and Application
The `theme-storage` Zustand store persists user preference to `localStorage`. To prevent server-client hydration mismatches during SSR, components check `hasHydrated` before rendering state-dependent themes [frontend/AGENTS.md:23](). 

```typescript
export function useTheme() {
  const { theme, hasHydrated, setTheme, getEffectiveTheme } = useThemeStore()
  
  return {
    theme,
    hasHydrated,
    setTheme,
    effectiveTheme: getEffectiveTheme(),
    isDark: getEffectiveTheme() === 'dark'
  }
}
```

Sources: [frontend/src/lib/stores/theme-store.ts:64-75]()

When a theme change is dispatched, the root document element updates its classes (`.light` or `.dark`) and `data-theme` attribute, enabling CSS custom properties declared in `:root` to re-resolve automatically via `.dark` overrides [frontend/src/app/globals.css:16-19](), [frontend/src/lib/stores/theme-store.ts:27-39]().

## Radix UI Components & Dialog System

Interactive widgets leverage unstyled `@radix-ui` primitives, ensuring robust accessibility, keyboard navigation, and focus trapping.

### Dialog Implementation

The dialog component system (`frontend/src/components/ui/dialog.tsx`) [frontend/src/components/ui/dialog.tsx:1-143]() wraps `@radix-ui/react-dialog`. It incorporates customized overlays with entry/exit animations (`data-[state=open]:animate-in`) and localized close buttons.

**Dialog Layout & Component Structure**
```mermaid
graph TD
    subgraph "Radix_Dialog_Primitives"
        Root["DialogPrimitive.Root"]
        Portal["DialogPrimitive.Portal"]
        Overlay["DialogPrimitive.Overlay"]
        Content["DialogPrimitive.Content"]
        Close["DialogPrimitive.Close"]
    end
    
    subgraph "dialog.tsx Wrappers"
        Dialog["Dialog"]
        DialogContent["DialogContent"]
        DialogHeader["DialogHeader"]
        DialogFooter["DialogFooter"]
        DialogTitle["DialogTitle"]
        DialogDescription["DialogDescription"]
    end
    
    subgraph "Consuming Features"
        AddSourceDialog["AddSourceDialog.tsx"]
        NoteEditorDialog["NoteEditorDialog.tsx"]
    end
    
    Root --> Dialog
    Portal --> DialogContent
    Overlay --> DialogContent
    Content --> DialogContent
    Close --> DialogContent
    DialogContent --> AddSourceDialog
    DialogContent --> NoteEditorDialog
```

Sources: [frontend/src/components/ui/dialog.tsx:10-143]()

## Markdown Editor and Renderer

Open Notebook includes dual rich text handling: an interactive editing component (`MarkdownEditor`) and a secure display component (`MarkdownRenderer`).

### MarkdownEditor Security and Sanitization

`MarkdownEditor` (`frontend/src/components/ui/markdown-editor.tsx`) [frontend/src/components/ui/markdown-editor.tsx:1-94]() is a dynamic import of `@uiw/react-md-editor` with SSR disabled. Because notes can store AI-generated content or untrusted pastes susceptible to indirect prompt injection, live previews pass through `rehypeSanitize` with a custom `SANITIZE_SCHEMA`.

```typescript
const SANITIZE_SCHEMA = {
  ...defaultSchema,
  tagNames: [...(defaultSchema.tagNames ?? []), 'svg', 'path'],
  attributes: {
    ...defaultSchema.attributes,
    div: [...(defaultSchema.attributes?.div ?? []), ['class', 'copied'], 'data-code'],
    svg: [['className', 'octicon-copy', 'octicon-check'], 'ariaHidden', 'viewBox', 'fill', 'height', 'width'],
    path: ['fillRule', 'd'],
  },
}

export const PREVIEW_OPTIONS = {
  remarkPlugins: [remarkMath] as PluggableList,
  rehypePlugins: [[rehypeSanitize, SANITIZE_SCHEMA], [rehypeKatex, KATEX_OPTIONS]] as PluggableList,
}
```

Sources: [frontend/src/components/ui/markdown-editor.tsx:39-53]()

> **Load-Bearing Order**: `rehypeSanitize` must execute *before* `rehypeKatex`. If sanitization runs after KaTeX, generated markup spans (`katex-html`, MathML) get stripped as unrecognized tags.

### MarkdownRenderer & Syntax Highlighting

`MarkdownRenderer` (`frontend/src/components/ui/markdown-renderer.tsx`) [frontend/src/components/ui/markdown-renderer.tsx:58-111]() renders formatted markdown inside AI chats, transformations, and search results. It optimizes client bundle size by using `react-syntax-highlighter/dist/esm/prism-light` and registering explicitly required language grammars (Python, TypeScript, SQL, Bash, Go, etc.) rather than bundling the entire Prism library [frontend/src/components/ui/markdown-renderer.tsx:12-52]().

**Markdown Processing Data Flow**
```mermaid
graph TD
    RawMarkdown["Raw Markdown Source (AI Response / Note)"] --> MarkdownRenderer["MarkdownRenderer.tsx / MarkdownEditor.tsx"]
    MarkdownRenderer --> RemarkPlugins["remark-gfm & remark-math"]
    RemarkPlugins --> RehypePlugins["rehypeSanitize & rehypeKatex"]
    RehypePlugins --> CustomComponents["Custom Component Mapping (p, table, code)"]
    CustomComponents --> SyntaxHighlighter["SyntaxHighlighter (prism-light.ts)"]
    SyntaxHighlighter --> LanguageRegistry["Registered LANGUAGES (python, typescript, sql...)"]
    SyntaxHighlighter --> ThemeSwitch["Theme Selector (oneDark / oneLight)"]
    SyntaxHighlighter --> FinalDOM["Secure, Highlighted DOM Elements"]
```

Sources: [frontend/src/components/ui/markdown-editor.tsx:39-53](), [frontend/src/components/ui/markdown-renderer.tsx:45-108](), [frontend/src/components/ui/markdown-editor.test.tsx:17-33]()

Sources: [frontend/src/components/ui/markdown-editor.tsx:1-94](), [frontend/src/components/ui/markdown-editor.test.tsx:1-166](), [frontend/src/components/ui/markdown-renderer.tsx:1-111](), [frontend/src/app/(dashboard)/transformations/components/TransformationPlayground.tsx:1-158](), [frontend/src/lib/stores/theme-store.ts:1-75](), [frontend/src/app/globals.css:1-133](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/common/LanguageToggle.tsx](frontend/src/components/common/LanguageToggle.tsx)
- [frontend/src/components/notebooks/CreateNotebookDialog.tsx](frontend/src/components/notebooks/CreateNotebookDialog.tsx)
- [frontend/src/lib/hooks/use-translation.ts](frontend/src/lib/hooks/use-translation.ts)
- [frontend/src/lib/locales/bn-IN/index.ts](frontend/src/lib/locales/bn-IN/index.ts)
- [frontend/src/lib/locales/ca-ES/index.ts](frontend/src/lib/locales/ca-ES/index.ts)
- [frontend/src/lib/locales/de-DE/index.ts](frontend/src/lib/locales/de-DE/index.ts)
- [frontend/src/lib/locales/en-US/index.ts](frontend/src/lib/locales/en-US/index.ts)
- [frontend/src/lib/locales/es-ES/index.ts](frontend/src/lib/locales/es-ES/index.ts)
- [frontend/src/lib/locales/fr-FR/index.ts](frontend/src/lib/locales/fr-FR/index.ts)
- [frontend/src/lib/locales/index.test.ts](frontend/src/lib/locales/index.test.ts)
- [frontend/src/lib/locales/index.ts](frontend/src/lib/locales/index.ts)
- [frontend/src/lib/locales/it-IT/index.ts](frontend/src/lib/locales/it-IT/index.ts)
- [frontend/src/lib/locales/ja-JP/index.ts](frontend/src/lib/locales/ja-JP/index.ts)
- [frontend/src/lib/locales/pl-PL/index.ts](frontend/src/lib/locales/pl-PL/index.ts)
- [frontend/src/lib/locales/pt-BR/index.ts](frontend/src/lib/locales/pt-BR/index.ts)
- [frontend/src/lib/locales/ru-RU/index.ts](frontend/src/lib/locales/ru-RU/index.ts)
- [frontend/src/lib/locales/tr-TR/index.ts](frontend/src/lib/locales/tr-TR/index.ts)
- [frontend/src/lib/locales/zh-CN/index.ts](frontend/src/lib/locales/zh-CN/index.ts)
- [frontend/src/lib/locales/zh-TW/index.ts](frontend/src/lib/locales/zh-TW/index.ts)
- [frontend/src/lib/utils/date-locale.ts](frontend/src/lib/utils/date-locale.ts)

</details>



## Purpose and Scope

The Internationalization System provides multi-language UI support for the Open Notebook frontend using `i18next`. This system ensures that the application is accessible to a global audience by providing localized strings, error messages, and date formatting across 14 supported locales: English (`en-US`), Simplified Chinese (`zh-CN`), Traditional Chinese (`zh-TW`), Portuguese (`pt-BR`), Japanese (`ja-JP`), French (`fr-FR`), German (`de-DE`), Spanish (`es-ES`), Italian (`it-IT`), Russian (`ru-RU`), Bengali (`bn-IN`), Polish (`pl-PL`), Turkish (`tr-TR`), and Catalan (`ca-ES`).

This document covers:
- Translation resource structure and locale organization.
- Language detection and persistence mechanisms.
- UI components for language switching.
- Date localization via `date-fns` integration.
- Type-safe translation access patterns.

For frontend state management and data fetching patterns, see [State Management & Data Fetching](8.4). For overall frontend architecture, see [Application Structure & Routing](8.1).

Sources: [frontend/src/lib/locales/zh-CN/index.ts:1-10](), [frontend/src/lib/locales/zh-TW/index.ts:1-10](), [frontend/src/lib/locales/ja-JP/index.ts:1-10](), [frontend/src/lib/locales/en-US/index.ts:1-5](), [frontend/src/lib/locales/pt-BR/index.ts:1-10](), [frontend/src/lib/locales/it-IT/index.ts:1-10](), [frontend/src/lib/locales/ru-RU/index.ts:1-10](), [frontend/src/lib/locales/bn-IN/index.ts:1-10](), [frontend/src/lib/locales/de-DE/index.ts:1-10](), [frontend/src/lib/locales/es-ES/index.ts:1-10](), [frontend/src/lib/locales/ca-ES/index.ts:1-10]()

---

## Architecture Overview

The i18n system bridges natural language UI strings to code entities through `i18next`, a custom React hook `useTranslation`, and utility functions for date localization.

### Natural Language Space to Code Entity Mapping

Title: "I18nSystemArchitecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserLanguageSelection["UserLanguageSelection"]
        LocalizedUIDisplay["LocalizedUIDisplay"]
        LocalizedTimestamps["LocalizedTimestamps"]
    end

    subgraph "CodeEntitySpace"
        LanguageToggle["LanguageToggle.tsx"]
        useTranslation["use-translation.ts:useTranslation()"]
        i18nInstance["i18next:i18n"]
        localesRegistry["locales/index.ts:resources"]
        getDateLocale["date-locale.ts:getDateLocale()"]
        dateFns["date-fns/locale"]
    end

    UserLanguageSelection -->|"triggers"| LanguageToggle
    LanguageToggle -->|"calls"| useTranslation
    useTranslation -->|"invokes"| i18nInstance
    i18nInstance -->|"loads dictionary"| localesRegistry
    localesRegistry -->|"returns string map"| LocalizedUIDisplay
    LocalizedTimestamps -->|"calls"| getDateLocale
    getDateLocale -->|"maps to"| dateFns
```

**Key Files**:

| File | Purpose |
|------|---------|
| [frontend/src/lib/locales/index.ts]() | Central registry exporting all locales, `LanguageCode` type, and `languages` array. |
| [frontend/src/components/common/LanguageToggle.tsx]() | UI component for switching languages and updating the global state. |
| [frontend/src/lib/utils/date-locale.ts]() | Maps language codes to `date-fns` locales for date formatting. |
| [frontend/src/lib/hooks/use-translation.ts]() | Custom hook wrapping i18next for component-level translation access. |

Sources: [frontend/src/lib/locales/index.ts:1-50](), [frontend/src/lib/utils/date-locale.ts:1-29]()

---

## Translation Resource Structure

All translation resources are organized as nested JavaScript objects exported from locale-specific modules. The `en-US` locale serves as the canonical structure (`TranslationShape`) that all other locales must match.

### Resource Registry

The central registry at [frontend/src/lib/locales/index.ts:13-35]() exports the `resources` object used by i18next:

```typescript
export const resources = {
  'zh-CN': { translation: zhCN },
  'en-US': { translation: enUS },
  'zh-TW': { translation: zhTW },
  'pt-BR': { translation: ptBR },
  'ja-JP': { translation: jaJP },
  'it-IT': { translation: itIT },
  'fr-FR': { translation: frFR },
  'ru-RU': { translation: ruRU },
  'bn-IN': { translation: bnIN },
  'es-ES': { translation: esES },
  'de-DE': { translation: deDE },
  'ca-ES': { translation: caES },
} as const;
```

### Supported Locales

The system supports 14 primary locales defined in the `languages` array [frontend/src/lib/locales/index.ts:36-55]():

| Code | Language | Source Module Reference |
|------|----------|-------------------------|
| `en-US` | English | `enUS` |
| `zh-CN` | 简体中文 | `zhCN` |
| `zh-TW` | 繁體中文 | `zhTW` |
| `pt-BR` | Português | `ptBR` |
| `ja-JP` | 日本語 | `jaJP` |
| `it-IT` | Italiano | `itIT` |
| `fr-FR` | Français | `frFR` |
| `ru-RU` | Русский | `ruRU` |
| `bn-IN` | বাংলা | `bnIN` |
| `es-ES` | Español | `esES` |
| `de-DE` | Deutsch | `deDE` |
| `ca-ES` | Català | `caES` |
| `pl-PL` | Polski | `plPL` |
| `tr-TR` | Türkçe | `trTR` |

Sources: [frontend/src/lib/locales/index.ts:1-55]()

---

## Language Switching & UI

### LanguageToggle Component and Execution Flow

The `LanguageToggle` component provides a dropdown interface for users to change the application's language. It interacts with the `useTranslation` hook to update the global i18n state [frontend/src/components/common/LanguageToggle.tsx:1-50]().

Title: "LanguageSwitchingFlow"
```mermaid
sequenceDiagram
    participant User as "User"
    participant LT as "LanguageToggle.tsx"
    participant UT as "use-translation.ts:useTranslation()"
    participant I18N as "i18next:i18n"
    participant LS as "Browser LocalStorage"

    User->>LT: "Selects language option (e.g. ja-JP)"
    LT->>UT: "Invokes setLanguage('ja-JP')"
    UT->>I18N: "Calls i18n.changeLanguage('ja-JP')"
    I18N->>LS: "Persists 'i18nextLng' key"
    I18N-->>UT: "Triggers React state update"
    UT-->>LT: "Re-renders components with new dictionary"
```

The component performs logic to highlight the active language in the dropdown menu by checking if `currentLang` matches or starts with the specific language prefix [frontend/src/components/common/LanguageToggle.tsx:10-58]().

Sources: [frontend/src/components/common/LanguageToggle.tsx:1-58](), [frontend/src/lib/hooks/use-translation.ts:1-30]()

---

## Date Localization

The system integrates with `date-fns` for locale-aware date formatting through the `date-locale.ts` utility. This ensures that timestamps use correct linguistic rules.

### date-fns Locale Mapping

The `getDateLocale` function at [frontend/src/lib/utils/date-locale.ts:7-29]() maps internal language codes to `date-fns` locale objects:

```typescript
const LOCALE_MAP: Record<string, Locale> = {
  'zh-CN': zhCN,
  'zh-TW': zhTW,
  'en-US': enUS,
  'pt-BR': ptBR,
  'ja-JP': ja,
  'fr-FR': fr,
  'ru-RU': ru,
  'bn-IN': bn,
  'es-ES': es,
  'de-DE': de,
  'ca-ES': ca,
}

export function getDateLocale(language: string): Locale {
  return LOCALE_MAP[language] || enUS
}
```

Sources: [frontend/src/lib/utils/date-locale.ts:1-29]()

---

## Type Safety & Translation Keys

The i18n system provides compile-time type safety through TypeScript type inference.

### Type Definitions

The `TranslationKeys` type is derived from the structure of the `enUS` object, which serves as the base schema [frontend/src/lib/locales/index.ts:20-30]().

```typescript
export type TranslationShape = typeof enUS;
export type LanguageCode = 'zh-CN' | 'en-US' | 'zh-TW' | 'pt-BR' | 'ja-JP' | 'it-IT' | 'fr-FR' | 'ru-RU' | 'bn-IN' | 'es-ES' | 'de-DE' | 'ca-ES' | 'pl-PL' | 'tr-TR';
```

### Key Categories

Translation strings are grouped into logical sections across all locale files:
- `common`: Shared UI elements like buttons, labels, and accessibility strings [frontend/src/lib/locales/en-US/index.ts:1-131]().
- `apiErrors`: Translations for backend-returned error codes (e.g., `notebookNotFound`, `embeddingModelRequired`) [frontend/src/lib/locales/en-US/index.ts:132-163]().
- `connectionErrors`: Diagnostics for API/Database connectivity issues, including troubleshooting steps and technical details [frontend/src/lib/locales/en-US/index.ts:164-182]().
- `navigation`: Sidebar and menu navigation items.
- `notebooks`: Specific strings for notebook management, archiving, and deletion workflows.

Sources: [frontend/src/lib/locales/index.ts:1-40](), [frontend/src/lib/locales/en-US/index.ts:1-182]()

---

# Page: State Management & Data Fetching

# State Mechanisms & Data Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev-init.sh](dev-init.sh)
- [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx](frontend/src/app/(dashboard)/notebooks/[id]/page.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/ChatColumn.test.tsx](frontend/src/app/(dashboard)/notebooks/components/ChatColumn.test.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/ChatColumn.tsx](frontend/src/app/(dashboard)/notebooks/components/ChatColumn.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/SourcesColumn.tsx](frontend/src/app/(dashboard)/notebooks/components/SourcesColumn.tsx)
- [frontend/src/components/notebooks/CollapsibleColumn.tsx](frontend/src/components/notebooks/CollapsibleColumn.tsx)
- [frontend/src/components/providers/ModalProvider.tsx](frontend/src/components/providers/ModalProvider.tsx)
- [frontend/src/components/sources/ModelSelector.tsx](frontend/src/components/sources/ModelSelector.tsx)
- [frontend/src/lib/api/query-client.ts](frontend/src/lib/api/query-client.ts)
- [frontend/src/lib/hooks/use-media-query.ts](frontend/src/lib/hooks/use-media-query.ts)
- [frontend/src/lib/hooks/use-notes.ts](frontend/src/lib/hooks/use-notes.ts)
- [frontend/src/lib/hooks/use-sources.ts](frontend/src/lib/hooks/use-sources.ts)
- [frontend/src/lib/hooks/use-version-check.ts](frontend/src/lib/hooks/use-version-check.ts)
- [frontend/src/lib/stores/notebook-columns-store.ts](frontend/src/lib/stores/notebook-columns-store.ts)

</details>



## Purpose and Scope

This page documents the frontend state management and data fetching architecture in Open Notebook. It details the implementation of TanStack Query (React Query) for server state synchronization, Zustand for persistent local state, cache invalidation strategies, and component state coordination within the Next.js 16 App Router. For API communication layers, see [API Client Architecture](#8.7). For specific feature implementations leveraging these hooks, see [Chat & Search Interface](#8.5) and [Source & Notebook Management UI](#8.6).

---

## Architecture Overview

The frontend architecture separates concerns into server-side state (managed by TanStack Query) and local client state (managed by Zustand and React `useState`).

```mermaid
graph TB
    subgraph "ComponentLayer"
        NotebookPage["NotebookPage<br/>[frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:35-152]()"]
        SourcesColumn["SourcesColumn<br/>[frontend/src/app/(dashboard)/notebooks/components/SourcesColumn.tsx:43-54]()"]
        ChatColumn["ChatColumn<br/>[frontend/src/app/(dashboard)/notebooks/components/ChatColumn.tsx:21-33]()"]
    end
    
    subgraph "HooksLayer"
        UseNotebookSources["useNotebookSources()<br/>[frontend/src/lib/hooks/use-sources.ts:32-77]()"]
        UseNotes["useNotes()<br/>[frontend/src/lib/hooks/use-notes.ts:9-15]()"]
        UseColumnsStore["useNotebookColumnsStore()<br/>[frontend/src/lib/stores/notebook-columns-store.ts:13-27]()"]
    end
    
    subgraph "StateLayer"
        TanStackQuery["TanStack QueryClient<br/>[frontend/src/lib/api/query-client.ts:4-18]()"]
        ZustandStore["Zustand Persist Store<br/>[frontend/src/lib/stores/notebook-columns-store.ts:13-27]()"]
        ApiClient["apiClient<br/>(Axios)"]
    end
    
    subgraph "BackendLayer"
        FastAPI["FastAPI Backend<br/>port 5055"]
    end
    
    NotebookPage --> UseNotebookSources
    NotebookPage --> UseNotes
    SourcesColumn --> UseColumnsStore
    ChatColumn --> UseNotes
    
    UseNotebookSources --> TanStackQuery
    UseNotes --> TanStackQuery
    UseColumnsStore --> ZustandStore
    
    TanStackQuery --> ApiClient
    ApiClient --> FastAPI
    
    TanStackQuery -.->|"Cache invalidation"| TanStackQuery
```

**Sources:** [frontend/src/lib/api/query-client.ts:4-18](), [frontend/src/lib/hooks/use-sources.ts:32-77](), [frontend/src/lib/stores/notebook-columns-store.ts:13-27]()

---

## TanStack Query Configuration

### QueryClient Setup

The global `QueryClient` instance is configured in `frontend/src/lib/api/query-client.ts` with explicit defaults tuned for responsive AI workflows and resource caching:

```mermaid
graph LR
    Root["QueryProvider"] --> Client["QueryClient<br/>[frontend/src/lib/api/query-client.ts:4-18]()"]
    Client --> Options["DefaultOptions"]
    
    Options --> QOpts["Queries:<br/>staleTime: 5 min<br/>gcTime: 10 min<br/>retry: !isNotFoundError"]
    Options --> MOpts["Mutations:<br/>retry: 1"]
```

- **staleTime**: Set to `5 * 60 * 1000` (5 minutes) globally [frontend/src/lib/api/query-client.ts:6-7], though specific reactive hooks override this (e.g., `useSources` uses a 5-second stale time for immediate feedback on background ingestion) [frontend/src/lib/hooks/use-sources.ts:18-26]().
- **gcTime**: Garbage collection time defaults to 10 minutes [frontend/src/lib/api/query-client.ts:8-8]().
- **Retry Logic**: Queries implement custom retry functions that omit retries for `404 Not Found` errors since missing resources cannot be recovered by retrying [frontend/src/lib/api/query-client.ts:9-11]().

**Sources:** [frontend/src/lib/api/query-client.ts:4-18](), [frontend/src/lib/hooks/use-sources.ts:18-26]()

### Query Key Structure

Query keys are centralized in the `QUERY_KEYS` object to guarantee consistency across data invalidation sweeps:

| Entity Type | Key Factory / Pattern | Source Definition |
|-------------|-----------------------|-------------------|
| Notebooks | `['notebooks']` | [frontend/src/lib/api/query-client.ts:21-21]() |
| Single Notebook | `['notebooks', id]` | [frontend/src/lib/api/query-client.ts:22-22]() |
| Notes List | `['notes', notebookId]` | [frontend/src/lib/api/query-client.ts:23-23]() |
| Sources List | `['sources', notebookId]` | [frontend/src/lib/api/query-client.ts:25-25]() |
| Infinite Sources | `['sources', 'infinite', notebookId]` | [frontend/src/lib/api/query-client.ts:26-26]() |
| Podcast Episodes | `['podcasts', 'episodes']` | [frontend/src/lib/api/query-client.ts:33-33]() |

**Sources:** [frontend/src/lib/api/query-client.ts:20-38]()

---

## Query Patterns & Infinite Scrolling

### Source Pagination (`useNotebookSources`)

Notebook sources can scale into hundreds of items. The frontend implements infinite scrolling via `useInfiniteQuery` in `useNotebookSources`:

```mermaid
sequenceDiagram
    participant Component as "SourcesColumn"
    participant Hook as "useNotebookSources()"
    participant QueryClient as "QueryClient"
    participant API as "sourcesApi.list()"
    
    Component->>Hook: Scroll near bottom (<=200px)
    Hook->>QueryClient: fetchNextPage()
    QueryClient->>API: list({ notebook_id, limit: 30, offset })
    API-->>QueryClient: SourceListResponse[]
    QueryClient->>Hook: Append new page
    Hook-->>Component: Flattened sources array
```

- **Page Size**: `NOTEBOOK_SOURCES_PAGE_SIZE` is fixed at `30` items per fetch [frontend/src/lib/hooks/use-sources.ts:16-16]().
- **Flattening**: Pages are flattened via `useMemo` to prevent unnecessary re-renders across the component tree [frontend/src/lib/hooks/use-sources.ts:57-61]().
- **Scroll Detection**: `SourcesColumn` attaches a DOM scroll event listener to trigger `fetchNextPage()` when within `200px` of the container bottom [frontend/src/app/(dashboard)/notebooks/components/SourcesColumn.tsx:80-89]().

**Sources:** [frontend/src/lib/hooks/use-sources.ts:32-77](), [frontend/src/app/(dashboard)/notebooks/components/SourcesColumn.tsx:80-98]()

---

## Mutation Patterns & Cache Invalidation

### Mutation Workflow

Mutations modify server state through REST endpoints and subsequently trigger cache invalidation to propagate updates to active UI observers.

```mermaid
sequenceDiagram
    participant Component as "SourceForm"
    participant Mutation as "useCreateSource()"
    participant API as "sourcesApi.create()"
    participant QC as "QueryClient"
    
    Component->>Mutation: mutate(CreateSourceRequest)
    Mutation->>API: POST /api/sources
    API-->>Mutation: SourceResponse
    Mutation->>QC: invalidateQueries(QUERY_KEYS.sources(notebookId))
    QC->>QC: Mark queries stale & refetch active
    Mutation->>Component: onSuccess toast notification
```

### Mutation Implementation Detail

The `useCreateSource` hook handles multi-notebook assignments and asynchronous processing feedback:
- Invalidates both standard and infinite query keys for impacted notebooks [frontend/src/lib/hooks/use-sources.ts:98-118]().
- Uses `refetchType: 'active'` to immediately refresh queries mounted in the viewport [frontend/src/lib/hooks/use-sources.ts:102-106]().
- Branches toast messaging based on whether `async_processing` is enabled [frontend/src/lib/hooks/use-sources.ts:127-137]().

**Sources:** [frontend/src/lib/hooks/use-sources.ts:89-147](), [frontend/src/lib/hooks/use-notes.ts:26-50]()

---

## Zustand Store Patterns

### Local Persistent State

Zustand manages UI configurations that must persist across browser sessions without requiring backend persistence.

- **Column Collapse State**: `useNotebookColumnsStore` tracks whether the left (`sourcesCollapsed`) and right (`notesCollapsed`) columns are collapsed in the notebook workspace [frontend/src/lib/stores/notebook-columns-store.ts:4-11]().
- **Middleware**: Utilizes Zustand's `persist` middleware backed by `localStorage` under the storage key `notebook-columns-storage` [frontend/src/lib/stores/notebook-columns-store.ts:13-27]().

```mermaid
graph TD
    Store["useNotebookColumnsStore"] --> Persist["Zustand persist middleware"]
    Persist --> LocalStorage["localStorage<br/>('notebook-columns-storage')"]
    LocalStorage -.->|Hydration| Store
```

**Sources:** [frontend/src/lib/stores/notebook-columns-store.ts:1-27](), [frontend/src/components/notebooks/CollapsibleColumn.tsx:17-65]()

---

## Component State Coordination

### Notebook Page State Hierarchy

The core notebook workspace (`NotebookPage`) orchestrates multiple TanStack Query hooks alongside local context selection states (`contextSelections`) [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:35-75]().

```mermaid
graph TB
    Page["NotebookPage<br/>[notebooks/[id]/page.tsx]()"] --> NBQuery["useNotebook(id)"]
    Page --> SrcQuery["useNotebookSources(id)"]
    Page --> NoteQuery["useNotes(id)"]
    Page --> ColStore["useNotebookColumnsStore()"]
    
    Page --> ContextState["contextSelections<br/>(sources & notes inclusion state)"]
    
    ContextState --> SrcCol["SourcesColumn"]
    ContextState --> NoteCol["NotesColumn"]
    ContextState --> ChatCol["ChatColumn"]
```

- **Context Selections**: Tracks inclusion modes (`include`, `insights`, `full`, or `off`) for sources and notes passed into the chat generation context [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:63-74]().
- **Default Propagation**: When pagination loads additional sources via infinite scroll, `useEffect` hooks automatically reconcile newly fetched items against default inclusion rules (`sourceContextDefault`) [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:77-93]().

**Sources:** [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:35-152](), [frontend/src/app/(dashboard)/notebooks/components/ChatColumn.tsx:21-66]()

---

# Page: Chat & Search Interface

# Chat & Search Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/commands.py](api/routers/commands.py)
- [api/routers/insights.py](api/routers/insights.py)
- [api/routers/settings.py](api/routers/settings.py)
- [frontend/src/app/(dashboard)/search/page.test.tsx](frontend/src/app/(dashboard)/search/page.test.tsx)
- [frontend/src/app/(dashboard)/search/page.tsx](frontend/src/app/(dashboard)/search/page.tsx)
- [frontend/src/components/sources/AddExistingSourceDialog.test.tsx](frontend/src/components/sources/AddExistingSourceDialog.test.tsx)
- [frontend/src/components/sources/AddExistingSourceDialog.tsx](frontend/src/components/sources/AddExistingSourceDialog.tsx)
- [frontend/src/components/sources/ChatPanel.test.tsx](frontend/src/components/sources/ChatPanel.test.tsx)
- [frontend/src/components/sources/ChatPanel.tsx](frontend/src/components/sources/ChatPanel.tsx)
- [frontend/src/lib/hooks/use-modal-manager.ts](frontend/src/lib/hooks/use-modal-manager.ts)
- [frontend/src/lib/hooks/use-source-chat.test.tsx](frontend/src/lib/hooks/use-source-chat.test.tsx)
- [frontend/src/lib/hooks/use-source-chat.ts](frontend/src/lib/hooks/use-source-chat.ts)
- [tests/test_chat_routers_characterization.py](tests/test_chat_routers_characterization.py)

</details>



## Purpose and Scope

This page documents the frontend chat and search interfaces in Open Notebook, including the unified search page with text/vector search capabilities, the Ask feature with multi-stage AI workflow, notebook scope selector, and the chat interfaces for notebooks and sources. It details the implementation of Server-Sent Events (SSE) streaming for real-time AI responses and the management of chat sessions.

---

## Overview

Open Notebook provides three primary ways to interact with your knowledge base:

| Interface | Purpose | Backend Workflow | Streaming |
|-----------|---------|------------------|-----------|
| **Search** | Find sources/notes by keyword or semantic similarity | Direct database query | No |
| **Ask** | Multi-stage AI workflow: strategy → retrieve → synthesize | `ask.py` LangGraph workflow | Yes (SSE) |
| **Chat** | Conversational interface with message history and context | `chat.py` or `source_chat.py` | Yes (SSE) |

Sources: `[frontend/src/app/(dashboard)/search/page.tsx:27-48]()`, `[frontend/src/lib/hooks/use-source-chat.ts:17-31]()`

---

## Architecture: Component Hierarchy

The interface is built on React 19 and Next.js, utilizing specialized hooks to bridge user input with the FastAPI backend.

### Component Structure Diagram
```mermaid
graph TB
    SearchPage["SearchPage"]
    
    subgraph AskTab["Ask Tab"]
        AskInput["Textarea"]
        AdvancedModelsDialog["AdvancedModelsDialog"]
        StreamingResponse["StreamingResponse"]
        SaveDialog["SaveToNotebooksDialog"]
        
        AskInput --> AskHook["useAsk"]
        AdvancedModelsDialog --> AskHook
        AskHook --> StreamingResponse
        StreamingResponse --> SaveDialog
    end
    
    subgraph SearchTab["Search Tab"]
        SearchInput["Input"]
        SearchOptions["RadioGroup"]
        SearchResults["SearchResults"]
        
        SearchInput --> SearchHook["useSearch"]
        SearchOptions --> SearchHook
        SearchHook --> SearchResults
    end
    
    SearchPage --> TabAsk["Ask Tab Selection"]
    SearchPage --> TabSearch["Search Tab Selection"]
    
    TabAsk --> AskInput
    TabSearch --> SearchInput
    
    AskHook --> BackendAsk["/api/search/ask"]
    SearchHook --> BackendSearch["/api/search"]
```
Sources: `[frontend/src/app/(dashboard)/search/page.tsx:27-69]`, `[frontend/src/lib/hooks/use-source-chat.ts:17-31]`

---

## Search Interface

### Components and State
The search tab at `/search` provides text and vector search with configurable options managed via local state and a shared notebook scope selector (`NotebookScopeSelector`) that restricts queries to specific notebooks or the entire knowledge base (`[frontend/src/app/(dashboard)/search/page.tsx:47-48]()`).

```typescript
// State management in SearchPage
const [searchQuery, setSearchQuery] = useState('')
const [searchType, setSearchType] = useState<'text' | 'vector'>('text')
const [searchSources, setSearchSources] = useState(true)
const [searchNotes, setSearchNotes] = useState(true)
const [scopeNotebookIds, setScopeNotebookIds] = useState<string[]>([])
```
Sources: `[frontend/src/app/(dashboard)/search/page.tsx:41-49]()`

### Search Execution Flow
The `handleSearch` callback triggers the `useSearch` mutation, passing notebook scopes when defined (`[frontend/src/app/(dashboard)/search/page.tsx:89-101]()`).

### Search Sequence Diagram
```mermaid
sequenceDiagram
    participant User
    participant SearchPage
    participant SearchHook["useSearch"]
    participant Backend["POST /api/search"]
    
    User->>SearchPage: "Enter query and scope"
    User->>SearchPage: "Click Search"
    SearchPage->>SearchHook: "mutate({ query, type, notebook_ids })"
    SearchHook->>Backend: "Axios POST request"
    Backend-->>SearchHook: "Return results"
    SearchHook-->>SearchPage: "Update state"
    SearchPage->>User: "Render result cards"
```
Sources: `[frontend/src/app/(dashboard)/search/page.tsx:89-101]`, `[frontend/src/app/(dashboard)/search/page.tsx:427-476]`

---

## Ask Feature: Multi-Stage AI Workflow

The Ask feature implements a question-answering workflow with strategy generation, parallel answer retrieval, and final synthesis.

### Workflow Stages and UI
The `StreamingResponse` component visualizes the multi-step `ask.py` workflow, showing reasoning, individual search answers, and the final synthesized response (`[frontend/app/(dashboard)/search/page.tsx:109-120]()`).

Sources: `[frontend/src/app/(dashboard)/search/page.tsx:109-120]`, `[frontend/src/lib/hooks/use-source-chat.ts:106-140]`

---

## Chat Interfaces

Open Notebook provides chat contexts for sources and notebooks using the `ChatPanel` component (`[frontend/src/components/sources/ChatPanel.tsx:58-77]()`).

### ChatPanel and Hook Management
The `useSourceChat` hook manages sessions, message lists, and SSE token streaming for source chats (`[frontend/src/lib/hooks/use-source-chat.ts:17-31]()`). It handles optimistic user message insertion and reads SSE chunk events (`[frontend/src/lib/hooks/use-source-chat.ts:126-160]()`).

Sources: `[frontend/src/components/sources/ChatPanel.tsx:58-77]`, `[frontend/src/lib/hooks/use-source-chat.ts:17-160]`, `[tests/test_chat_routers_characterization.py:1-23]`

---

## Token Counting and Modal Management

Context selection and record navigation rely on utility modules and hooks like `useModalManager` (`[frontend/src/lib/hooks/use-modal-manager.ts:8-31]()`), which parses URL parameters to open source, note, or insight modals without triggering full-page navigation.

Sources: `[frontend/src/lib/hooks/use-modal-manager.ts:8-31]`, `[api/routers/insights.py:15-41]`

---

## Summary: Data Flow and References

### Data Flow Diagram
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserMsg["User Message / Question"]
        AIResp["AI Response (Markdown)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ChatPanel["ChatPanel.tsx"]
        useSourceChat["use-source-chat.ts"]
        useModalManager["use-modal-manager.ts"]
        MarkdownRenderer["MarkdownRenderer.tsx"]
    end

    UserMsg --> ChatPanel
    ChatPanel --> useSourceChat
    ChatPanel --> useModalManager
    useSourceChat --> MarkdownRenderer
    MarkdownRenderer --> AIResp
```
Sources: `[frontend/src/components/sources/ChatPanel.tsx:58-77]`, `[frontend/src/lib/hooks/use-source-chat.ts:17-31]`, `[frontend/src/lib/hooks/use-modal-manager.ts:8-48]`, `[tests/test_chat_routers_characterization.py:1-15]`

---

# Page: Source & Notebook Management UI

# Source & Notebook Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/embedding.py](api/routers/embedding.py)
- [api/routers/notes.py](api/routers/notes.py)
- [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx](frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookList.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookList.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookRow.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookRow.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.test.tsx](frontend/src/app/(dashboard)/notebooks/components/NotesColumn.test.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx](frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx)
- [frontend/src/app/(dashboard)/notebooks/page.tsx](frontend/src/app/(dashboard)/notebooks/page.tsx)
- [frontend/src/app/(dashboard)/sources/[id]/page.tsx](frontend/src/app/(dashboard)/sources/[id]/page.tsx)
- [frontend/src/app/(dashboard)/sources/page.tsx](frontend/src/app/(dashboard)/sources/page.tsx)
- [frontend/src/components/common/ContextToggle.tsx](frontend/src/components/common/ContextToggle.tsx)
- [frontend/src/components/common/InlineEdit.tsx](frontend/src/components/common/InlineEdit.tsx)
- [frontend/src/components/search/StreamingResponse.tsx](frontend/src/components/search/StreamingResponse.tsx)
- [frontend/src/components/sources/SourceCard.tsx](frontend/src/components/sources/SourceCard.tsx)
- [frontend/src/components/sources/SourceDetailContent.test.tsx](frontend/src/components/sources/SourceDetailContent.test.tsx)
- [frontend/src/components/sources/SourceDetailContent.tsx](frontend/src/components/sources/SourceDetailContent.tsx)
- [frontend/src/components/sources/SourceDialog.tsx](frontend/src/components/sources/SourceDialog.tsx)
- [frontend/src/components/sources/steps/SourceTypeStep.tsx](frontend/src/components/sources/steps/SourceTypeStep.tsx)
- [frontend/src/lib/api/insights.test.ts](frontend/src/lib/api/insights.test.ts)
- [frontend/src/lib/api/insights.ts](frontend/src/lib/api/insights.ts)
- [frontend/src/lib/types/notebook-context.ts](frontend/src/lib/types/notebook-context.ts)
- [frontend/src/lib/utils/source-context.ts](frontend/src/lib/utils/source-context.ts)
- [frontend/src/lib/utils/source-references.tsx](frontend/src/lib/utils/source-references.tsx)
- [open_notebook/utils/token_utils.py](open_notebook/utils/token_utils.py)
- [tests/test_notes_api.py](tests/test_notes_api.py)

</details>



**Purpose**: This page documents the frontend components, hooks, and patterns that enable users to create, manage, and monitor Notebooks, Sources, and Notes through the web interface. It covers the file upload system, batch source creation, async processing status tracking, note editing, and the data flow between UI and API.

**Scope**: This page focuses on the **user interface layer**. For backend API endpoints and services, see [Notebooks & Notes API](#9.2) and [Sources API](#9.3). For domain models, see [Core Domain Entities](#3.3). For the API client architecture, see [API Client Architecture](#8.7).

---

## Architecture Overview

The Notebook and Source management UI follows Open Notebook's three-layer frontend pattern: **Pages** (Next.js routes) → **Feature Components** (`notebooks/`, `sources/`) → **Hooks** (TanStack Query wrappers) → **API Client** (`apiClient`).

```mermaid
graph TB
    subgraph "Page Layer (Next.js App Router)"
        NotebooksPage["NotebooksPage<br/>(notebooks/page.tsx)"]
        NotebookDetailPage["NotebookPage<br/>(notebooks/[id]/page.tsx)"]
        SourceDetailPage["SourcePage<br/>(sources/[id]/page.tsx)"]
    end
    
    subgraph "Component Layer"
        NotebookList["NotebookList"]
        NotebookCard["NotebookCard"]
        NotebookRow["NotebookRow"]
        SourcesColumn["SourcesColumn"]
        NotesColumn["NotesColumn"]
        NoteEditorDialog["NoteEditorDialog"]
        SourceCard["SourceCard"]
        AddSourceDialog["AddSourceDialog"]
        SourceTypeStep["SourceTypeStep"]
        SourceDetailContent["SourceDetailContent"]
    end
    
    subgraph "Hook Layer (TanStack Query)"
        useNotebooks["useNotebooks()"]
        useNotebookSources["useNotebookSources()"]
        useSources["useSources()"]
        useSource["useSource()"]
        useCreateSource["useCreateSource()"]
        useUpdateSource["useUpdateSource()"]
        useDeleteSource["useDeleteSource()"]
        useFileUpload["useFileUpload()"]
        useSourceStatus["useSourceStatus()"]
        useNotes["useNotes()"]
        useCreateNote["useCreateNote()"]
        useUpdateNote["useUpdateNote()"]
    end
    
    subgraph "API Client Layer"
        notebooksApi["notebooksApi"]
        sourcesApi["sourcesApi"]
        notesApi["notesApi"]
        insightsApi["insightsApi"]
    end
    
    subgraph "Backend FastAPI Routers"
        NotebooksRouter["NotebooksRouter<br/>(routers/notebooks.py)"]
        SourcesRouter["SourcesRouter<br/>(routers/sources.py)"]
        NotesRouter["NotesRouter<br/>(routers/notes.py)"]
    end
    
    NotebooksPage --> NotebookList
    NotebookList --> NotebookCard
    NotebookList --> NotebookRow
    NotebooksPage --> useNotebooks
    
    NotebookDetailPage --> SourcesColumn
    NotebookDetailPage --> NotesColumn
    NotebookDetailPage --> useNotebookSources
    NotebookDetailPage --> useNotes

    SourcesColumn --> SourceCard
    SourcesColumn --> AddSourceDialog
    AddSourceDialog --> SourceTypeStep
    AddSourceDialog --> useCreateSource
    AddSourceDialog --> useFileUpload

    NotesColumn --> NoteEditorDialog
    NoteEditorDialog --> useCreateNote
    NoteEditorDialog --> useUpdateNote
    NoteEditorDialog --> useNote

    SourceDetailPage --> SourceDetailContent
    SourceDetailContent --> useSource
    SourceDetailContent --> useUpdateSource
    SourceDetailContent --> insightsApi

    useNotebooks --> notebooksApi
    useNotebookSources --> sourcesApi
    useSources --> sourcesApi
    useSource --> sourcesApi
    useCreateSource --> sourcesApi
    useUpdateSource --> sourcesApi
    useDeleteSource --> sourcesApi
    useFileUpload --> sourcesApi
    useSourceStatus --> sourcesApi
    useNotes --> notesApi
    useCreateNote --> notesApi
    useUpdateNote --> notesApi

    notebooksApi --> NotebooksRouter
    sourcesApi --> SourcesRouter
    notesApi --> NotesRouter
```
**Diagram: Frontend Architecture for Notebook and Source Management**  
Sources: [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:5-15](), [frontend/src/app/(dashboard)/notebooks/page.tsx:10-14](), [frontend/src/components/sources/SourceCard.tsx:28-32](), [frontend/src/lib/hooks/use-sources.ts:18-25](), [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:10-16](), [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:23-27](), [frontend/src/components/sources/steps/SourceTypeStep.tsx:100-106]()

---

## Notebook Management Interface

### Notebook List & View Modes

The notebook dashboard (`frontend/src/app/(dashboard)/notebooks/page.tsx`) allows users to create, view, and manage notebooks with view-mode toggling and search capabilities [frontend/src/app/(dashboard)/notebooks/page.tsx:16-24]().

- **View Modes**: Users toggle between tile (`LayoutGrid`) and list (`List`) view using `useNotebookViewStore` [frontend/src/app/(dashboard)/notebooks/page.tsx:20-21]().
- **Search & Filtering**: Real-time filtering evaluates notebook names against a lowercase normalized query across active and archived notebook collections [frontend/src/app/(dashboard)/notebooks/page.tsx:25-49]().
- **Data Fetching**: The `useNotebooks(archived)` hook fetches active and archived notebooks respectively [frontend/src/app/(dashboard)/notebooks/page.tsx:22-23]().

Sources: [frontend/src/app/(dashboard)/notebooks/page.tsx:16-53]()

---

## Source Management Interface & Source Wizard

The `SourcesColumn` component manages sources within a notebook, utilizing infinite scrolling and pagination backed by `useNotebookSources` [frontend/src/app/(dashboard)/notebooks/[id]/page.tsx:47-50]().

### Source Creation & Wizard Steps (`SourceTypeStep`)

Sources are added via `AddSourceDialog`, which embeds `SourceTypeStep` (`frontend/src/components/sources/steps/SourceTypeStep.tsx`).
- **Source Types**: Supports `link` (URL), `upload` (file upload), and `text` (raw text input with HTML paste handling) [frontend/src/components/sources/steps/SourceTypeStep.tsx:16-25]().
- **Batch Processing**: Automatically detects batch mode when multiple URLs or files are provided (`urlCount > 1` or `fileCount > 1`), enforcing a maximum batch limit of `MAX_BATCH_SIZE = 50` [frontend/src/components/sources/steps/SourceTypeStep.tsx:98-155]().
- **URL Validation**: `parseAndValidateUrls` parses newline-separated URLs and checks them via `new URL()` [frontend/src/components/sources/steps/SourceTypeStep.tsx:28-64]().

### Source Status Tracking Flow

```mermaid
graph TD
    subgraph "API Layer"
        sourcesApi["sourcesApi<br/>(lib/api/sources.ts)"]
        useSourceStatus["useSourceStatus()<br/>(lib/hooks/use-sources.ts)"]
    end

    subgraph "Component Layer"
        SourceCard["SourceCard<br/>(SourceCard.tsx)"]
        getStatusConfig["getStatusConfig(t)<br/>(SourceCard.tsx)"]
    end

    SourceCard -- "evaluates shouldFetchStatus" --> useSourceStatus
    useSourceStatus -- "polls status" --> sourcesApi
    sourcesApi -- "returns status Data" --> useSourceStatus
    useSourceStatus -- "provides statusData" --> SourceCard
    SourceCard -- "maps raw status" --> getStatusConfig
    getStatusConfig --> RenderStatus["Renders Badge & Icon<br/>(new/queued/running/completed/failed)"]
    SourceCard -- "detects completion" --> TriggerRefresh["onRefresh() callback"]
```
**Diagram: Source Status Tracking & Polling Lifecycle**  
Sources: [frontend/src/components/sources/SourceCard.tsx:54-96](), [frontend/src/components/sources/SourceCard.tsx:132-151](), [frontend/src/lib/hooks/use-sources.ts:301-324]()

- **Polling Logic**: `SourceCard` polls via `useSourceStatus` only when the status is non-terminal (`new`, `queued`, `running`) or when a `command_id` lacks a resolved status [frontend/src/components/sources/SourceCard.tsx:132-151](). Once completed or failed, it halts polling and invokes `onRefresh()` [frontend/src/components/sources/SourceCard.tsx:162-180]().

Sources: [frontend/src/components/sources/steps/SourceTypeStep.tsx:28-155](), [frontend/src/components/sources/SourceCard.tsx:54-180](), [frontend/src/lib/hooks/use-sources.ts:301-324]()

---

## Note Management Interface & Note Editor

Notes represent user-authored or AI-generated artifacts (`NoteResponse`) [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:4-4]().

### `NotesColumn` & Bulk Actions
- **Note Types**: Visually distinguished using `Bot` (teal) for AI-generated notes and `User` (muted) for human notes [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:146-155]().
- **Bulk Context Menu**: Allows users to include or exclude all notes from the LLM context via `onBulkContextModeChange` [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:100-117]().

### `NoteEditorDialog` Implementation
The `NoteEditorDialog` (`frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx`) handles creating and updating notes.

```mermaid
graph TD
    subgraph "UI Trigger & State"
        NotesColumn["NotesColumn.tsx"]
        NoteEditorDialog["NoteEditorDialog.tsx"]
    end

    subgraph "Validation & Data"
        zodSchema["createNoteSchema<br/>(Zod Validation)"]
        useForm["react-hook-form useForm()"]
        useNoteQuery["useNote(noteIdWithPrefix)<br/>(TanStack Query)"]
    end

    subgraph "Mutations & Backend"
        useCreateNote["useCreateNote()<br/>mutation"]
        useUpdateNote["useUpdateNote()<br/>mutation"]
        NotesRouter["NotesRouter<br/>(api/routers/notes.py)"]
    end

    NotesColumn -- "handleOpenEditor(note)" --> NoteEditorDialog
    NoteEditorDialog -- "isEditing = true" --> useNoteQuery
    NoteEditorDialog -- "form submit" --> zodSchema
    zodSchema --> useForm
    useForm --> useCreateNote
    useForm --> useUpdateNote
    useCreateNote --> NotesRouter
    useUpdateNote --> NotesRouter
```
**Diagram: Note Editing and Creation Data Flow**  
Sources: [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:19-50](), [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:95-120](), [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:67-70](), [api/routers/notes.py:56-107]()

- **Dangling Reference Protection**: When editing an existing note, if `useNote` encounters a 404 error (`noteUnavailable`), the editor renders a `ContentUnavailable` state instead of an empty form to prevent ghost edits [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:45-54]().
- **Fullscreen Mutation Observer**: Observes `.w-md-editor-fullscreen` class changes on `document.body` to adjust dialog bounds dynamically [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:85-93]().
- **Backend Auto-Title**: When creating an AI note without a title, the FastAPI backend invokes `prompt_graph` to generate a title [api/routers/notes.py:59-74]().

Sources: [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:19-123](), [frontend/src/app/(dashboard)/notebooks/components/NotesColumn.tsx:67-155](), [api/routers/notes.py:56-107]()

---

## Source Details & Insights Management

The `SourceDetailContent` component (`frontend/src/components/sources/SourceDetailContent.tsx`) renders the full text, insights, metadata, and download controls for a source [frontend/src/components/sources/SourceDetailContent.tsx:89-125]().

- **Insights Generation**: Users can trigger transformations (`transformationsApi.list()`) to generate insights via `insightsApi.create(sourceId, data)` [frontend/src/components/sources/SourceDetailContent.tsx:145-177]().
- **Command Polling**: The client polls command progress asynchronously using `insightsApi.waitForCommand(commandId, ...)` until terminal status (`completed`, `failed`, `canceled`) is reached [frontend/lib/api/insights.ts:67-113]().
- **Orphan Reference Handling**: Failed fetches due to 404 responses immediately trigger the `ContentUnavailable` component, overriding stale React Query cache [frontend/src/components/sources/SourceDetailContent.tsx:119-123](), [frontend/src/components/sources/SourceDetailContent.test.tsx:166-195]().

Sources: [frontend/src/components/sources/SourceDetailContent.tsx:105-185](), [frontend/src/lib/api/insights.ts:32-114](), [frontend/src/components/sources/SourceDetailContent.test.tsx:166-195]()

---

## Context Management & References

The notebook context and reference linking system coordinate how sources and notes feed into RAG searches and AI chat sessions.

- **Reference Parsing**: `parseSourceReferences` extracts identifiers for sources, notes, and insights (`[source:abc]`, `[note:xyz]`, `[insight:123]`) [frontend/src/lib/utils/source-references.tsx:46-72]().
- **Markdown Conversion**: `convertReferencesToMarkdownLinks` transforms references into interactive markdown links rendered via custom reference link components [frontend/src/lib/utils/source-references.tsx:179-195](), [frontend/src/components/search/StreamingResponse.tsx:161-180]().

Sources: [frontend/src/lib/utils/source-references.tsx:46-195](), [frontend/src/components/search/StreamingResponse.tsx:161-180]()

---

# Page: API Client Architecture

# API Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md](docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md)
- [frontend/src/components/search/NotebookScopeSelector.test.tsx](frontend/src/components/search/NotebookScopeSelector.test.tsx)
- [frontend/src/components/search/NotebookScopeSelector.tsx](frontend/src/components/search/NotebookScopeSelector.tsx)
- [frontend/src/lib/api/client.ts](frontend/src/lib/api/client.ts)
- [frontend/src/lib/api/notebooks.ts](frontend/src/lib/api/notebooks.ts)
- [frontend/src/lib/api/search.ts](frontend/src/lib/api/search.ts)
- [frontend/src/lib/hooks/use-ask.test.tsx](frontend/src/lib/hooks/use-ask.test.tsx)
- [frontend/src/lib/hooks/use-ask.ts](frontend/src/lib/hooks/use-ask.ts)
- [frontend/src/lib/types/api.ts](frontend/src/lib/types/api.ts)

</details>



## Purpose and Scope

This document describes the frontend API client architecture, covering the structure of API client modules, TypeScript type definitions, and the Axios configuration. The API client layer provides a typed interface for communicating with the FastAPI backend, serving as the bridge between React components and server endpoints.

The architecture is designed to handle long-running AI operations, complex multi-modal file uploads, and Server-Sent Events (SSE) for streaming responses.

---

## API Client Module Organization

The API client layer is organized into resource-specific modules under `frontend/src/lib/api/`. Each module exports a namespaced object (e.g., `sourcesApi`) containing methods that return typed responses directly from `response.data`.

| Module | Backend Router | Primary Entities |
|--------|---------------|------------------|
| `notebooks.ts` | `/api/notebooks` | Notebooks, notebook-source relationships |
| `sources.ts` | `/api/sources` | Sources, file uploads |
| `insights.ts` | `/api/sources/{id}/insights` | Source insights and background command status |
| `notes.ts` | `/api/notes` | Notes and note embeddings |
| `chat.ts` | `/api/chat` | Notebook chat sessions and messages |
| `search.ts` | `/api/search` | Text search, vector search, ask workflow |
| `models.ts` | `/api/models` | AI model configuration |
| `settings.ts` | `/api/settings` | Application settings |
| `credentials.ts` | `/api/credentials` | AI provider API keys and endpoints |
| `podcasts.ts` | `/api/podcasts` | Podcast generation and profiles |

Sources: [frontend/src/lib/api/search.ts:5-5](), [frontend/src/lib/api/notebooks.ts:11-62]()

---

## Axios Configuration and Interceptors

The central Axios instance is defined in `frontend/src/lib/api/client.ts`. It includes specific configurations to accommodate slow AI operations and dynamic environment setups.

### Key Configuration
- **Timeout**: Set to 600,000ms (10 minutes) by default to support slow LLM operations like transcript generation or complex reasoning on local hardware (Ollama/LM Studio). This is configurable via the `NEXT_PUBLIC_API_TIMEOUT_MS` environment variable [frontend/src/lib/api/client.ts:7-25]().
- **Base URL**: Resolved dynamically at runtime via `getApiUrl()`, allowing the frontend to adapt to different backend environments without re-builds [frontend/src/lib/api/client.ts:35-39]().

### Interceptors
- **Request Interceptor**:
    - **Authentication**: Automatically injects the `Authorization: Bearer {token}` header by reading from the auth token store [frontend/src/lib/api/client.ts:41-44]().
    - **FormData Handling**: If the request data is an instance of `FormData`, it deletes the `Content-Type` header to allow the browser to automatically set the multipart boundary [frontend/src/lib/api/client.ts:47-49]().
    - **JSON Handling**: For `POST`, `PUT`, and `PATCH` methods not using `FormData`, it explicitly sets `application/json` [frontend/src/lib/api/client.ts:50-52]().
- **Response Interceptor**:
    - **Auth Recovery**: If a `401 Unauthorized` response is received, it clears the local auth storage and redirects the user to `/login` [frontend/src/lib/api/client.ts:62-67]().

Sources: [frontend/src/lib/api/client.ts:1-71]()

---

## Data and Control Flow

The following diagram bridges the React component space to the underlying API client entities.

**Diagram: Request Lifecycle for Source Creation**

```mermaid
sequenceDiagram
    participant UI as "SourceDialog"
    participant Hook as "useFileUpload"
    participant API as "sourcesApi"
    participant Client as "apiClient"
    participant Backend as "FastAPI"

    UI->>Hook: "trigger upload(file, notebookId)"
    Note over Hook: "Converts JSON metadata to strings"<br/>"Appends File to FormData"
    Hook->>API: "create(formData)"
    API->>Client: "post('/sources', formData)"
    Note over Client: "Request Interceptor:"<br/>"1. Resolves dynamic BaseURL"<br/>"2. Adds Bearer Token"<br/>"3. Deletes Content-Type"
    Client->>Backend: "POST multipart/form-data"
    Backend-->>Client: "201 Created (SourceResponse)"
    Client-->>API: "response.data"
    API-->>Hook: "SourceResponse"
    Hook->>UI: "Success Toast / Invalidate Query"
```

Sources: [frontend/src/lib/api/client.ts:35-57]()

---

## TypeScript Type System

The frontend maintains a robust type system that mirrors the Pydantic models in the backend.

### Domain Model Mapping

| Frontend Type (TS) | Backend Model (Python) | Purpose |
|-------------------|------------------------|---------|
| `NotebookResponse` | `NotebookResponse` | Notebook metadata and counts |
| `SourceResponse` | `SourceResponse` | Source metadata and processing status |
| `Credential` | `Credential` | AI provider config (excluding keys) |
| `SettingsResponse` | `SettingsResponse` | Global application settings |
| `SourceInsightResponse`| `SourceInsight` | AI-generated source transformations |

### Complex Data Handling
Because the API client often uses `FormData` for multi-modal uploads, nested objects (like arrays of notebook IDs or transformation configs) must be serialized before being appended to the `FormData` object. The backend then parses these strings back into Pydantic models.

Sources: [frontend/src/lib/api/client.ts:47-49](), [frontend/src/lib/types/api.ts:1-70]()

---

## Error Handling and Classification

Errors are handled through a multi-layered approach involving the backend's classification system and the frontend's internationalization (i18n) system.

### Global Error Mapping
The utility `getApiErrorMessage` resolves error messages using the following priority:
1. **i18n Mapping**: Checks localized error definitions for a translation key.
2. **Backend Message**: If no mapping exists, it displays the backend's descriptive error message directly.

### Integration with Mutations
Mutation hooks utilize these utilities to provide user feedback via toast notifications.

```typescript
// Example from frontend/src/lib/hooks/use-settings.ts
onError: (error: unknown) => {
  toast({
    title: t('common.error'),
    description: getApiErrorMessage(error, (key) => t(key), 'common.error'),
    variant: 'destructive',
  })
}
```

Sources: [frontend/src/lib/hooks/use-ask.ts:4-8](), [frontend/src/lib/utils/error-handler.ts:1-30]()

---

## Specialized API Modules

### Credentials API (`credentials.ts`)
Manages AI provider credentials stored encrypted in SurrealDB. It supports unique operations like connection testing and model discovery.

- `test(credentialId)`: Validates the API key/endpoint against the provider.
- `discover(credentialId)`: Fetches available models (e.g., from OpenAI's `/models` endpoint).
- `migrateFromEnv()`: Moves legacy environment variable configurations into the encrypted database.

### Search and Streaming API
The `searchApi.askKnowledgeBase` function in `frontend/src/lib/api/search.ts` uses the native `fetch` API with `ReadableStream` for Server-Sent Events (SSE) to handle streaming responses from the `/api/search/ask` endpoint [frontend/src/lib/api/search.ts:13-50](). The `useAsk` hook then manually parses newline-delimited JSON (NDJSON) from this stream. It handles incomplete buffers between stream reads to ensure UI updates are smooth even if a JSON packet is split across network chunks [frontend/src/lib/hooks/use-ask.ts:155-174](). An idle watchdog (`STREAM_IDLE_TIMEOUT_MS`) is implemented to detect and abort dangling connections, aligning with the `API_TIMEOUT_MS` for long-running AI operations [frontend/src/lib/hooks/use-ask.ts:44-95]().

### Insights and Commands API (`insights.ts`)
Handles AI transformations that run asynchronously. The insights API includes utility methods that poll command execution endpoints until a background task completes or fails.

Sources: [frontend/src/lib/api/search.ts:13-50](), [frontend/src/lib/hooks/use-ask.ts:44-174]()

---

## Query Client and Cache Keys

Open Notebook uses TanStack Query for state management. A hierarchical structure of query keys defines cache invalidation boundaries across resources.

**Entity Association Diagram**

```mermaid
graph TD
    subgraph "Query Keys"
        K_NB["QUERY_KEYS.notebooks"]
        K_NB_ID["QUERY_KEYS.notebook(id)"]
        K_SRC["QUERY_KEYS.sources(notebookId)"]
        K_CHAT["QUERY_KEYS.notebookChatSessions(notebookId)"]
        K_SET["QUERY_KEYS.settings"]
    end

    subgraph "API Client Methods"
        M_NB_L["notebooksApi.list()"]
        M_NB_U["notebooksApi.update()"]
        M_SRC_C["sourcesApi.create()"]
        M_SET_U["settingsApi.update()"]
    end

    M_NB_L --> K_NB
    M_NB_U -.->|Invalidates| K_NB
    M_NB_U -.->|Invalidates| K_NB_ID
    M_SRC_C -.->|Invalidates| K_SRC
    M_SET_U -.->|Invalidates| K_SET
    
    style K_NB stroke-dasharray: 5 5
```

Sources: [frontend/src/lib/api/client.ts:24-24](), [frontend/src/lib/api/notebooks.ts:11-62]()

---

# Page: Settings & Transformations UI

# Settings & Transformations UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app/(dashboard)/settings/components/SettingsForm.tsx](frontend/src/app/(dashboard)/settings/components/SettingsForm.tsx)
- [frontend/src/app/(dashboard)/transformations/components/TransformationsList.test.tsx](frontend/src/app/(dashboard)/transformations/components/TransformationsList.test.tsx)
- [frontend/src/app/(dashboard)/transformations/components/TransformationsList.tsx](frontend/src/app/(dashboard)/transformations/components/TransformationsList.tsx)
- [frontend/src/components/settings/CredentialFormDialog.tsx](frontend/src/components/settings/CredentialFormDialog.tsx)
- [frontend/src/components/settings/CredentialItem.tsx](frontend/src/components/settings/CredentialItem.tsx)
- [frontend/src/components/settings/DeleteCredentialDialog.tsx](frontend/src/components/settings/DeleteCredentialDialog.tsx)
- [frontend/src/components/settings/DiscoverModelsDialog.tsx](frontend/src/components/settings/DiscoverModelsDialog.tsx)
- [frontend/src/components/settings/ProviderSection.tsx](frontend/src/components/settings/ProviderSection.tsx)
- [frontend/src/components/settings/index.ts](frontend/src/components/settings/index.ts)
- [frontend/src/lib/providers.tsx](frontend/src/lib/providers.tsx)

</details>



## Purpose & Scope
This page documents the technical implementation of the settings forms, AI provider credential dialogs, model discovery workflows, and transformation editor interfaces in the Open Notebook frontend. It covers the React components, state management integration via React Hook Form and Zod, and UI interaction flows located in `frontend/src/components/settings/` and `frontend/src/app/(dashboard)/transformations/`.

---

## 1. General Settings Form Architecture
The global application settings interface is managed by `SettingsForm`, which uses `react-hook-form` combined with a Zod validation schema (`settingsSchema`) to control content processing engines, default embedding behaviors, and OCR flags [frontend/src/app/(dashboard)/settings/components/SettingsForm.tsx:20-70].

Capability flags (such as Docling or Crawl4AI availability) are fetched asynchronously via `useCapabilities()`. The form dynamically enables or disables processing engines based on backend probes to fail closed if a heavy runtime cannot be verified [frontend/src/app/(dashboard)/settings/components/SettingsForm.tsx:35-44].

```mermaid
graph TD
    A["SettingsForm"] --> B["useSettings()"]
    A --> C["useCapabilities()"]
    A --> D["React Hook Form & Zod Schema"]
    D --> E["Settings API Mutation useUpdateSettings()"]
    
    sub5["Capabilities Probe"]
    C -->|docling_available| F["Docling Select Item"]
    C -->|crawl4ai_available| G["URL Processing Engine"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Settings Form Component Data Flow and Capabilities Probe Integration*

**Sources:**
- `frontend/src/app/(dashboard)/settings/components/SettingsForm.tsx`: [20-95]()

---

## 2. AI Provider & Credential Management UI
Credential and model configurations are structured hierarchically: `ProviderSection` displays each AI provider's capabilities, connection status, and linked credentials [frontend/src/components/settings/ProviderSection.tsx:30-116]. Each individual configuration record is rendered via `CredentialItem`, which provides actions for testing connections, discovering available models, editing, and deletion [frontend/src/components/settings/CredentialItem.tsx:42-140].

```mermaid
graph TD
    A["ProviderSection"] --> B["CredentialItem"]
    B -->|Test Connection| C["useTestCredential()"]
    B -->|Discover Models| D["DiscoverModelsDialog"]
    B -->|Edit Config| E["CredentialFormDialog"]
    B -->|Delete Config| F["DeleteCredentialDialog"]
    D -->|Register Models| G["useRegisterModels()"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Credential and Model Management Component Tree*

### Credential Form Dialog (`CredentialFormDialog`)
The `CredentialFormDialog` handles both creation and editing of provider configurations [frontend/src/components/settings/CredentialFormDialog.tsx:29-122]. It adapts its input fields based on the target provider:
- **Vertex AI (`vertex`)**: Requires Google Cloud project ID, location, and credentials path [frontend/src/components/settings/CredentialFormDialog.tsx:47-116].
- **Ollama (`ollama`)**: Exposes context window configuration (`num_ctx`) [frontend/src/components/settings/CredentialFormDialog.tsx:48-118].
- **oMLX (`omlx`)**: Prefills local endpoints (`http://localhost:11435/v1`) bypassing mandatory API keys by default [frontend/src/components/settings/CredentialFormDialog.tsx:20-52].

### Model Discovery (`DiscoverModelsDialog`)
When users click the models button on a credential item, `DiscoverModelsDialog` queries the backend provider registry to fetch available models [frontend/src/components/settings/DiscoverModelsDialog.tsx:30-75]. Users can filter discovered models by search query, select specific modalities, or register custom model names before saving them to the backend [frontend/src/components/settings/DiscoverModelsDialog.tsx:94-126].

### Deletion and Model Migration (`DeleteCredentialDialog`)
Deleting a credential with active models prompts the user via `DeleteCredentialDialog` [frontend/src/components/settings/DeleteCredentialDialog.tsx:28-96]. Users can choose to either:
1. Delete the credential alongside all linked models (`delete_models: true`) [frontend/src/components/settings/DeleteCredentialDialog.tsx:42-47].
2. Migrate existing models to another valid credential of the same provider (`migrate_to: migrateToId`) [frontend/src/components/settings/DeleteCredentialDialog.tsx:49-55].

**Sources:**
- `frontend/src/components/settings/ProviderSection.tsx`: [30-116]()
- `frontend/src/components/settings/CredentialItem.tsx`: [42-140]()
- `frontend/src/components/settings/CredentialFormDialog.tsx`: [29-122]()
- `frontend/src/components/settings/DiscoverModelsDialog.tsx`: [30-126]()
- `frontend/src/components/settings/DeleteCredentialDialog.tsx`: [28-96]()

---

## 3. Transformation Editor & Playground Screens
Transformations are managed through `TransformationsList`, which handles the rendering of existing transformation templates, empty states, and triggers for the transformation editor dialog [frontend/src/app/(dashboard)/transformations/components/TransformationsList.tsx:20-96].

```mermaid
graph TD
    A["TransformationsList"] -->|Empty State| B["EmptyState / Wand2 Icon"]
    A -->|Has Items| C["TransformationCard Array"]
    A -->|Create or Edit| D["TransformationEditorDialog"]
    C -->|Trigger Playground| E["onPlayground Callback"]
    C -->|Trigger Edit| D

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 3: Transformations List and Editor Interaction Flow*

The transformation system supports creating and editing prompt templates, configuring default application flags, and binding specific model IDs to transformations [frontend/src/app/(dashboard)/transformations/components/TransformationsList.test.tsx:17-27].

**Sources:**
- `frontend/src/app/(dashboard)/transformations/components/TransformationsList.tsx`: [20-96]()
- `frontend/src/app/(dashboard)/transformations/components/TransformationsList.test.tsx`: [1-45]()

---

# Page: API Backend

# API Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [api/CLAUDE.md](api/CLAUDE.md)
- [api/main.py](api/main.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)

</details>



The API Backend is the core HTTP interface layer of Open Notebook, implemented using FastAPI (Python 3.12). It serves as the bridge between the Next.js frontend and the data/business logic layers, providing RESTful endpoints for notebook management, source processing, AI chat, search, podcast generation, model provisioning, and credentials.

**Role in System Architecture:**
- Receives HTTP requests from the Next.js frontend [api/main.py:10-12]().
- Processes requests through middleware (CORS, authentication) [api/main.py:18-24]().
- Delegates business logic to domain models and LangGraph workflows [api/routers/notebooks.py:1-40]().
- Interacts with SurrealDB through the repository layer [api/routers/notebooks.py:25-35]().
- Submits background jobs to the `surreal-commands` worker [api/routers/commands.py:1-40]().
- Returns JSON responses with Pydantic-validated schemas [api/models.py:1-30]().

This page provides a high-level overview of the API backend and its sub-systems. For detailed technical specifications, see the child pages:
- [API Architecture & Middleware](#9.1) — FastAPI app structure, middleware, exception handlers, config/capabilities endpoints, and lifespan events
- [Notebooks & Notes API](#9.2) — Notebook and note CRUD endpoints, deletion cascade logic, transformations router, and relationship management
- [Sources API](#9.3) — Source creation, status tracking, retry endpoint, insights generation, upload safety, and download endpoints
- [Chat & Search API](#9.4) — Chat streaming endpoints, search endpoints (text/vector), settings/commands routers, and the Ask workflow endpoint
- [Models & Credentials API](#9.5) — Models router, credentials service, provider availability, discovery/sync endpoints, and env migration

---

## 9.1 API Architecture & Middleware

The FastAPI application is initialized in `api/main.py`, where app-level settings, CORS policies, password authentication middleware, and exception handlers are configured [api/main.py:17-48](). The application lifespan manager handles database connection probes and runs asynchronous database migrations on startup [api/main.py:129-181](). 

For comprehensive details on app structure, middleware execution, exception mapping, config/capabilities endpoints, and lifespan events, see [API Architecture & Middleware](#9.1).

Sources: [api/main.py:17-48](), [api/main.py:129-181]()

---

## 9.2 Notebooks & Notes API

The notebooks and notes routers manage the core organizational entities of Open Notebook. They handle full CRUD operations, notebook-source relationship linking, deletion cascade logic, and prompt-based transformations [api/routers/notebooks.py:1-50](), [api/routers/notes.py:1-40]().

For detailed documentation on notebook/note endpoints, relationship management, deletion cascades, and the transformations router, see [Notebooks & Notes API](#9.2).

Sources: [api/routers/notebooks.py:1-50](), [api/routers/notes.py:1-40]()

---

## 9.3 Sources API

The sources API router handles multi-modal source ingestion (file uploads, URLs, and raw text), asynchronous processing status tracking, retry triggers, insight generation, upload security validation, and asset downloads [api/routers/sources.py:1-60]().

For detailed information on source creation, upload safety, status polling, retry endpoints, and download handlers, see [Sources API](#9.3).

Sources: [api/routers/sources.py:1-60]()

---

## 9.4 Chat & Search API

The chat and search routers power interactive AI conversations and retrieval workflows [api/routers/chat.py:1-30](), [api/routers/search.py:1-30](). This includes Server-Sent Events (SSE) streaming endpoints for multi-step Ask workflows, vector and full-text search, session management, and settings/commands routers [api/routers/search.py:1-40]().

For deep dives into chat streaming, search routing, settings, commands, and the multi-step Ask workflow endpoint, see [Chat & Search API](#9.4).

Sources: [api/routers/chat.py:1-30](), [api/routers/search.py:1-40]()

---

## 9.5 Models & Credentials API

The models and credentials routers manage AI provider provisioning, discovery, model synchronization, and encrypted credential storage [api/routers/credentials.py:1-60](), [api/routers/models.py:1-40](). They interact with `api/credentials_service.py` to handle provider availability checks, secret encryption, environment variable migration, and connection testing [api/credentials_service.py:1-50]().

For comprehensive documentation on provider configuration, discovery endpoints, model defaults, and encryption migration, see [Models & Credentials API](#9.5).

Sources: [api/routers/credentials.py:1-60](), [api/routers/models.py:1-40](), [api/credentials_service.py:1-50]()

---

# Page: API Architecture & Middleware

# API Architecture & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/CLAUDE.md](api/CLAUDE.md)
- [api/auth.py](api/auth.py)
- [api/main.py](api/main.py)
- [api/routers/capabilities.py](api/routers/capabilities.py)
- [api/routers/config.py](api/routers/config.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [frontend/src/app/(dashboard)/advanced/components/RebuildEmbeddings.tsx](frontend/src/app/(dashboard)/advanced/components/RebuildEmbeddings.tsx)
- [frontend/src/app/(dashboard)/advanced/components/SystemInfo.tsx](frontend/src/app/(dashboard)/advanced/components/SystemInfo.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookCard.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookCard.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookDeleteDialog.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookDeleteDialog.tsx)
- [frontend/src/lib/hooks/use-notebooks.ts](frontend/src/lib/hooks/use-notebooks.ts)
- [mypy.ini](mypy.ini)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [open_notebook/utils/runtime_capabilities.py](open_notebook/utils/runtime_capabilities.py)
- [tests/test_auth.py](tests/test_auth.py)
- [tests/test_capabilities_api.py](tests/test_capabilities_api.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)
- [tests/test_repository_config.py](tests/test_repository_config.py)
- [tests/test_runtime_capabilities.py](tests/test_runtime_capabilities.py)

</details>



## Purpose and Scope

This page documents the FastAPI application structure, middleware configuration, exception handling system, config/capabilities endpoints, and lifecycle management for the Open Notebook API backend. It covers the foundational architecture that all API endpoints build upon, including authentication, CORS, error handling, and startup/shutdown procedures.

For specific API endpoint implementations, see:
- **Notebooks & Notes API (9.2)** - Notebook and note CRUD operations
- **Sources API (9.3)** - Source management and processing
- **Chat & Search API (9.4)** - Chat streaming and search endpoints
- **Models & Credentials API (9.5)** - Models router and credentials service

## FastAPI Application Structure

The API backend is a FastAPI application defined in `api/main.py` with automatic startup migrations, middleware stack, and global exception handlers. The application entry point loads environment variables via `load_dotenv()` [api/main.py:2-4]() and initializes core infrastructure.

### Directory Organization
- `api/main.py`: Main entry point, middleware registration, and exception handlers [api/main.py:1-188]().
- `api/auth.py`: Logic for the `PasswordAuthMiddleware` [api/auth.py:12-82]().
- `api/routers/`: Modular endpoint definitions for different domain entities [api/main.py:25-48]().
- `open_notebook/exceptions.py`: Custom exception hierarchy [api/main.py:50-60]().

**Application Initialization Flow:**

```mermaid
graph TB
    LoadEnv["load_dotenv()"]
    EnsureNoProxy["ensure_internal_no_proxy()"]
    CreateApp["FastAPI(lifespan=lifespan)"]
    AddMaxBodySizeMW["MaxBodySizeMiddleware<br/>api/middleware.py"]
    AddAuthMW["PasswordAuthMiddleware<br/>api/auth.py"]
    AddCORS["CORSMiddleware<br/>allow_origins=CORS_ALLOWED_ORIGINS"]
    RegisterExHandlers["Register exception handlers<br/>NotFoundError, InvalidInputError, etc."]
    RegisterRouters["Include routers<br/>notebooks, sources, chat, credentials, etc."]
    
    LoadEnv --> EnsureNoProxy
    EnsureNoProxy --> CreateApp
    CreateApp --> AddMaxBodySizeMW
    AddMaxBodySizeMW --> AddAuthMW
    AddAuthMW --> AddCORS
    AddCORS --> RegisterExHandlers
    RegisterExHandlers --> RegisterRouters
    RegisterRouters --> AppReady["API Ready on Port 5055"]
```
**Sources:** [api/main.py:1-188](), [api/auth.py:12-82]()

---

## Middleware Stack

Middleware in Open Notebook follows the FastAPI standard where execution occurs in **reverse order of registration**. The CORS middleware, being added last, processes incoming requests first and outgoing responses last.

```mermaid
graph LR
    Request["HTTP Request"]
    MaxBodySize["MaxBodySizeMiddleware<br/>(Executes First)"]
    CORS["CORSMiddleware<br/>(Executes Second)"]
    Auth["PasswordAuthMiddleware<br/>(Executes Third)"]
    Endpoint["API Endpoint Handler"]
    Response["HTTP Response"]
    
    Request --> MaxBodySize
    MaxBodySize --> CORS
    CORS --> Auth
    Auth --> Endpoint
    Endpoint --> Auth
    Auth --> CORS
    CORS --> MaxBodySize
    MaxBodySize --> Response
```
**Sources:** [api/main.py:1-188]()

### Max Body Size Middleware

The `MaxBodySizeMiddleware` enforces a maximum request body size to prevent denial-of-service attacks from large uploads. It is configured by the `OPEN_NOTEBOOK_MAX_UPLOAD_SIZE_MB` environment variable [api/main.py:82-83](), defaulting to 100MB.

It performs two checks:
1.  **Content-Length Pre-check**: If the `Content-Length` header is present and exceeds the limit, the request is rejected immediately with a `413 Payload Too Large` status.
2.  **Streaming Enforcement**: If `Content-Length` is missing or malformed, the middleware monitors the incoming request body as it streams. If the total bytes received exceed the limit, the connection is terminated, and a `413` response is sent.

This middleware is crucial for handling large file uploads (e.g., audio/video for source processing) and must be configured to match any limits set by a fronting reverse proxy.

**Sources:** [api/main.py:24-24](), [api/main.py:82-83]()

### Password Authentication Middleware

The `PasswordAuthMiddleware` [api/auth.py:12-82]() provides simple bearer token authentication using the `OPEN_NOTEBOOK_PASSWORD` environment variable, retrieved via `get_secret_from_env` [api/auth.py:9-24]().

**Excluded Paths (Public Access):**
To allow health checks and documentation access, several paths bypass authentication [api/auth.py:25-31]():
- `/`, `/health`, `/docs`, `/openapi.json`, `/redoc`

**Authentication Mechanism:**
Requests must include an `Authorization: Bearer <password>` header [api/auth.py:48-50](). If the password matches the environment variable, the request proceeds; otherwise, it returns a `401 Unauthorized` with a `WWW-Authenticate: Bearer` header [api/auth.py:51-78](). The password comparison uses `secrets.compare_digest` to prevent timing side-channel attacks [api/auth.py:70-73]().

**Sources:** [api/auth.py:12-82](), [api/main.py:23-23]()

### CORS Middleware

The `CORSMiddleware` is configured using the `CORS_ORIGINS` environment variable [api/main.py:73-75](). Origins are parsed from a comma-separated string [api/main.py:64-69]().

A critical aspect of the CORS configuration is the handling of `Access-Control-Allow-Credentials`. By default, if `CORS_ORIGINS` is not explicitly set (or set to `*`), `CORS_ALLOW_CREDENTIALS` is `False` [api/main.py:76-80](). This prevents browsers from reflecting any `Origin` header alongside credentials, which is a security best practice. If `CORS_ORIGINS` is explicitly scoped to specific origins, `CORS_ALLOW_CREDENTIALS` becomes `True` [api/main.py:80-80]().

To ensure CORS headers are present even when exceptions occur before the middleware finishes, a custom `_cors_headers` utility [api/main.py:94-119]() manually injects CORS headers into error responses, mirroring the `CORSMiddleware`'s policy regarding `Access-Control-Allow-Credentials` [api/main.py:112-114]().

**Sources:** [api/main.py:64-119]()

---

## Exception Handling System

Open Notebook uses a structured exception hierarchy to map internal logic errors to appropriate HTTP status codes via custom exception handlers.

### Custom Exception Hierarchy

| Exception Class | HTTP Status | Description |
|:---|:---|:---|
| `NotFoundError` | 404 | Resource (Notebook, Source) does not exist [api/main.py:56-56]() |
| `InvalidInputError` | 400 | Malformed request or validation failure [api/main.py:54-54]() |
| `AuthenticationError` | 401 | Invalid or missing password [api/main.py:51-51]() |
| `RateLimitError` | 429 | AI provider or API rate limits exceeded [api/main.py:58-58]() |
| `ConfigurationError` | 422 | Missing API keys or encryption settings [api/main.py:52-52]() |
| `ExternalServiceError` | 502 | Upstream AI provider (Ollama, OpenAI) failure [api/main.py:53-53]() |
| `UnsupportedTypeException` | 415 | Unsupported media type for upload [api/main.py:59-59]() |

**Sources:** [api/main.py:50-60]()

---

## Config & Capabilities Endpoints

The API exposes lightweight configuration and capability checking endpoints that allow the frontend to discover available backend runtimes and update statuses.

### Configuration Router (`api/routers/config.py`)
- **`GET /config`**: Returns version information read from `pyproject.toml`, whether a GitHub update is available (with a 24-hour in-memory cache), and database health status (`online` or `offline`) [api/routers/config.py:30-159]().
- **Database Health Probe**: Executes a lightweight `RETURN 1` query with a 2-second timeout [api/routers/config.py:101-120]().

### Capabilities Router (`api/routers/capabilities.py`)
- **`GET /capabilities`**: Reports the actual runtime availability of optional heavy processing engines like Docling and local/remote Crawl4AI so the frontend can gate engine options [tests/test_capabilities_api.py:1-124]().
- **Composition Rule**: `crawl4ai_available` evaluates to true if either a local package with a valid Chromium browser installation is ready (`crawl4ai_local_ready()`) or a remote Crawl4AI server is configured [tests/test_capabilities_api.py:5-8]().

**Sources:** [api/routers/config.py:30-159](), [tests/test_capabilities_api.py:1-124]()

---

## Lifespan Events & Startup Logic

The `lifespan` asynchronous context manager manages the application's lifecycle, specifically handling database readiness and schema migrations.

### Startup Sequence
1.  **Security Check**: Verifies if `OPEN_NOTEBOOK_ENCRYPTION_KEY` is set via `get_secret_from_env` [api/main.py:61-61](). If missing, API key encryption is unavailable.
2.  **Database Connectivity**: Executes `_wait_for_database` which pings the `AsyncMigrationManager` [api/main.py:129-162](). It uses an exponential backoff retry strategy [api/main.py:161-162]() for up to 12 attempts [api/main.py:85-85]() with per-probe timeouts [api/main.py:91-91]().
3.  **Database Migrations**: Checks `needs_migration()` and executes `run_migration_up()` if the schema is outdated [api/main.py:172-178]().
4.  **Fail-Fast Policy**: If database migrations fail or the database is unreachable, the API raises an exception and terminates startup to prevent running against an inconsistent schema [api/main.py:149-153]().

```mermaid
graph TD
    Start["API Startup (lifespan)"]
    WaitDB["_wait_for_database() <br/> (Retry Probe via AsyncMigrationManager)"]
    MigCheck{"needs_migration()?"}
    RunMig["AsyncMigrationManager.run_migration_up()"]
    Ready["API Ready (Yield)"]
    Fail["Raise Exception (Abort Startup)"]

    Start --> WaitDB
    WaitDB -- Unreachable --> Fail
    WaitDB -- Reachable --> MigCheck
    MigCheck -- Yes --> RunMig
    MigCheck -- No --> Ready
    RunMig -- Success --> Ready
    RunMig -- Error --> Fail
```

**Sources:** [api/main.py:85-92](), [api/main.py:129-188]()

---

## Router Registration

Endpoints are grouped by domain and included in the FastAPI app in `api/main.py` [api/main.py:25-48]().

| Domain | Router Import Variable | Route Prefix / Tag |
|:---|:---|:---|
| Auth | `auth` | `/api/auth` |
| Capabilities | `capabilities` | `/api/capabilities` |
| Chat | `chat` | `/api/chat` |
| Config | `config` | `/api/config` |
| Credentials | `credentials` | `/api/credentials` |
| Embedding | `embedding` | `/api/embedding` |
| Episode Profiles | `episode_profiles` | `/api/episode-profiles` |
| Insights | `insights` | `/api/insights` |
| Languages | `languages` | `/api/languages` |
| Models | `models` | `/api/models` |
| Notebooks | `notebooks` | `/api/notebooks` |
| Notes | `notes` | `/api/notes` |
| Podcasts | `podcasts` | `/api/podcasts` |
| Providers | `providers` | `/api/providers` |
| Search | `search` | `/api/search` |
| Settings | `settings` | `/api/settings` |
| Source Chat | `source_chat` | `/api/source-chat` |
| Sources | `sources` | `/api/sources` |
| Speaker Profiles | `speaker_profiles` | `/api/speaker-profiles` |
| Transformations | `transformations` | `/api/transformations` |
| Background Jobs | `commands_router` | `/api/commands` |

**Sources:** [api/main.py:25-48]()

---

# Page: Notebooks & Notes API

# Notebooks & Notes API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/embedding.py](api/routers/embedding.py)
- [api/routers/notebooks.py](api/routers/notebooks.py)
- [api/routers/notes.py](api/routers/notes.py)
- [api/routers/transformations.py](api/routers/transformations.py)
- [docs/3-USER-GUIDE/working-with-notes.md](docs/3-USER-GUIDE/working-with-notes.md)
- [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx](frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.test.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.test.tsx)
- [frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.tsx](frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.tsx)
- [frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.test.tsx](frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.test.tsx)
- [frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.tsx](frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.tsx)
- [frontend/src/components/common/InlineEdit.tsx](frontend/src/components/common/InlineEdit.tsx)
- [frontend/src/components/sources/SourceCard.tsx](frontend/src/components/sources/SourceCard.tsx)
- [tests/test_clear_description.py](tests/test_clear_description.py)
- [tests/test_notes_api.py](tests/test_notes_api.py)

</details>



## Purpose and Scope

The Notebooks & Notes API provides RESTful endpoints for managing `Notebook` entities, `Note` entities, and the `Transformation` router in Open Notebook. This API handles full CRUD operations, relationship management between notebooks, sources, and notes, cascade deletion logic, and AI-powered text transformations. The routers are implemented in FastAPI and delegate business logic to their respective domain models and LangGraph workflows.

For information about the `Notebook` and `Note` domain models, see [Core Domain Entities](#3.3). For source management, see [Sources API](#9.3). For chat session management, see [Chat & Search API](#9.4).

Sources: [api/routers/notebooks.py:1-458](), [api/routers/notes.py:1-206](), [api/routers/transformations.py:1-275]()

---

## Notebooks Endpoints & CRUD Operations

The Notebooks router (`api/routers/notebooks.py`) manages notebook entities, recently viewed tracking, and sorting/filtering.

| Endpoint | Method | Purpose | Key Features |
|----------|--------|---------|--------------|
| `/notebooks` | GET | List all notebooks | Filtering by archived status, strict allowlist ordering, source/note counts |
| `/notebooks` | POST | Create a new notebook | Validates name and description |
| `/recently-viewed` | GET | Recent items | Unified list of recently viewed notebooks and sources |
| `/notebooks/{notebook_id}` | GET | Get a specific notebook | Stamps view timestamp via `_stamp_notebook_view()` |
| `/notebooks/{notebook_id}` | PUT | Update a notebook | Partial updates, handles description clearing (`""` or `null`) |
| `/notebooks/{notebook_id}/delete-preview` | GET | Preview deletion effects | Computes exclusive vs shared sources and note counts |
| `/notebooks/{notebook_id}` | DELETE | Delete a notebook | Cascade deletion with optional exclusive source deletion |

**Notebook Request Flow Diagram**

Title: "Notebooks Router Request Flow"
```mermaid
graph TB
    Client["API Client"]
    
    subgraph "api/routers/notebooks.py"
        GetNotebooks["get_notebooks()"]
        PostNotebooks["create_notebook()"]
        GetNotebook["get_notebook()"]
        PutNotebook["update_notebook()"]
        DeleteNotebook["delete_notebook()"]
    end
    
    subgraph "open_notebook/domain/notebook.py"
        NotebookModel["Notebook Class"]
        SaveMethod["Notebook.save()"]
        DeleteMethod["Notebook.delete()"]
    end
    
    subgraph "open_notebook/database/repository.py"
        RepoQuery["repo_query()"]
    end
    
    Client --> GetNotebooks
    Client --> PostNotebooks
    Client --> GetNotebook
    Client --> PutNotebook
    Client --> DeleteNotebook
    
    GetNotebooks --> RepoQuery
    PostNotebooks --> NotebookModel
    NotebookModel --> SaveMethod
    GetNotebook --> RepoQuery
    PutNotebook --> NotebookModel
    NotebookModel --> SaveMethod
    DeleteNotebook --> DeleteMethod
    DeleteMethod --> RepoQuery
```

Sources: [api/routers/notebooks.py:61-158](), [open_notebook/domain/notebook.py:17-302]()

---

## Notes Endpoints & CRUD Operations

The Notes router (`api/routers/notes.py`) handles CRUD operations for notes (`human` or `ai` types) and their associations with notebooks via the `artifact` edge.

| Endpoint | Method | Purpose | Key Features |
|----------|--------|---------|--------------|
| `/notes` | GET | List notes | Optional `notebook_id` filtering, fallback to all notes ordered by updated desc |
| `/notes` | POST | Create note | Auto-generates title for AI notes via prompt graph if missing; triggers embedding |
| `/notes/{note_id}` | GET | Retrieve note | Fetches note details by ID |
| `/notes/{note_id}` | PUT | Update note | Partial update for title, content, or note type |
| `/notes/{note_id}` | DELETE | Delete note | Removes note and associated artifact edges |

**Notes Request Flow Diagram**

Title: "Notes Router Request Flow and Embedding Trigger"
```mermaid
graph TB
    Client["API Client"]
    
    subgraph "api/routers/notes.py"
        GetNotes["get_notes()"]
        PostNote["create_note()"]
        PutNote["update_note()"]
        DeleteNote["delete_note()"]
    end
    
    subgraph "open_notebook/domain/notebook.py"
        NoteModel["Note Class"]
        SaveNote["Note.save()"]
        AddToNotebook["Note.add_to_notebook()"]
    end
    
    subgraph "open_notebook/graphs/prompt.py"
        PromptGraph["prompt_graph.ainvoke()"]
    end
    
    Client --> GetNotes
    Client --> PostNote
    Client --> PutNote
    Client --> DeleteNote
    
    PostNote -- "AI note without title" --> PromptGraph
    PostNote --> NoteModel
    NoteModel --> SaveNote
    PostNote -- "with notebook_id" --> AddToNotebook
    PutNote --> NoteModel
    NoteModel --> SaveNote
```

Sources: [api/routers/notes.py:17-190](), [tests/test_notes_api.py:15-113]()

---

## Transformations Router & Execution

The Transformations router (`api/routers/transformations.py`) manages reusable prompt transformations and their execution against text using LangGraph workflows.

| Endpoint | Method | Purpose | Key Features |
|----------|--------|---------|--------------|
| `/transformations` | GET | List transformations | Returns all transformations ordered by name |
| `/transformations` | POST | Create transformation | Validates model reference, stores prompt and instructions |
| `/transformations/execute` | POST | Execute transformation | Invokes `transformation_graph` with input text and model config |
| `/transformations/default-prompt` | GET/PUT | Manage default prompt | Retrieves or updates global default transformation instructions |

**Transformation Execution Flow Diagram**

Title: "Transformation Execution Data Flow"
```mermaid
graph TB
    Client["API Client"]
    
    subgraph "api/routers/transformations.py"
        ExecuteRoute["execute_transformation()"]
    end
    
    subgraph "open_notebook/domain/transformation.py"
        TransformationModel["Transformation.get()"]
    end
    
    subgraph "open_notebook/ai/models.py"
        ModelCheck["Model.get()"]
    end
    
    subgraph "open_notebook/graphs/transformation.py"
        TransGraph["transformation_graph.ainvoke()"]
    end
    
    Client --> ExecuteRoute
    ExecuteRoute --> TransformationModel
    ExecuteRoute --> ModelCheck
    ExecuteRoute --> TransGraph
```

Sources: [api/routers/transformations.py:37-181](), [tests/test_clear_description.py:64-87]()

---

## Relationship Management

Notebooks organize sources via the `reference` graph relationship and notes via the `artifact` graph relationship in SurrealDB.

### Source Relationships
- **Add Source (`POST /notebooks/{notebook_id}/sources/{source_id}`)**: Validates existence and creates a `reference` edge using `repo_relate` [api/routers/notebooks.py:254-296]().
- **Remove Source (`DELETE /notebooks/{notebook_id}/sources/{source_id}`)**: Deletes the `reference` edge without deleting the underlying source [api/routers/notebooks.py:299-326]().

**Relationship Graph**

Title: "SurrealDB Graph Relationships for Notebooks"
```mermaid
graph LR
    subgraph "Notebook Entity"
        NB["notebook:xyz"]
    end
    
    subgraph "Source Entities"
        S1["source:1"]
        S2["source:2"]
    end
    
    subgraph "Note Entities"
        N1["note:1"]
    end
    
    S1 -- "reference edge" --> NB
    S2 -- "reference edge" --> NB
    N1 -- "artifact edge" --> NB
```

Sources: [api/routers/notebooks.py:254-326](), [open_notebook/domain/notebook.py:31-65]()

---

## Cascade Deletion Logic

Notebook deletion implements robust cascade logic, previewing affected items, cleaning up notes, and optionally deleting exclusive sources.

- **Delete Preview (`GET /notebooks/{notebook_id}/delete-preview`)**: Evaluates exclusive versus shared sources and counts attached notes [open_notebook/domain/notebook.py:156-204]().
- **Delete Execution (`DELETE /notebooks/{notebook_id}`)**: Deletes notes via `get_notes()`, removes `artifact` and `reference` edges, and optionally removes exclusive sources if `delete_exclusive_sources=true` [open_notebook/domain/notebook.py:206-302]().

Sources: [open_notebook/domain/notebook.py:156-302](), [api/routers/notebooks.py:329-363]()

---

## Frontend Integration & UI Synchronization

The frontend interacts with the notebooks, notes, and transformations APIs using TanStack Query hooks and Axios clients.

- **Note Editor Dialog (`NoteEditorDialog.tsx`)**: Manages creation and editing of notes within notebooks, verifying note availability and handling error states [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:33-145]().
- **Notebook Header (`NotebookHeader.tsx`)**: Supports inline editing for name and description, archive toggles, and deletion triggers [frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.tsx:19-130]().
- **Transformation Editor Dialog (`TransformationEditorDialog.tsx`)**: Provides form controls for configuring transformation prompts, default application flags, and model selection [frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.tsx:51-146]().

Sources: [frontend/src/app/(dashboard)/notebooks/components/NoteEditorDialog.tsx:33-145](), [frontend/src/app/(dashboard)/notebooks/components/NotebookHeader.tsx:19-130](), [frontend/src/app/(dashboard)/transformations/components/TransformationEditorDialog.tsx:51-146]()

---

# Page: Sources API

# Sources API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/podcast_service.py](api/podcast_service.py)
- [api/routers/sources.py](api/routers/sources.py)
- [tests/test_config_endpoint_no_leak.py](tests/test_config_endpoint_no_leak.py)
- [tests/test_error_message_sanitization.py](tests/test_error_message_sanitization.py)
- [tests/test_source_create_array_limits.py](tests/test_source_create_array_limits.py)
- [tests/test_sources_api.py](tests/test_sources_api.py)
- [tests/test_typed_exceptions_reach_handlers.py](tests/test_typed_exceptions_reach_handlers.py)
- [tests/test_upload_toctou_race.py](tests/test_upload_toctou_race.py)
- [tests/test_upload_type_mitigations.py](tests/test_upload_type_mitigations.py)

</details>



## Purpose and Scope

This document describes the Sources API router, which provides HTTP endpoints for managing source content in Open Notebook. Sources represent ingested content (web links, uploaded files, or text) that can be processed, embedded, transformed, and searched. This API handles source CRUD operations, file uploads, processing status tracking, and insight retrieval.

For information about the source processing workflow that executes after source creation, see [Source Processing Workflow](). For details on how sources are embedded and searched, see [Vectorization & Embeddings]() and [Search & Retrieval](). For the domain model implementation, see [Core Domain Entities]().

Sources: [api/routers/sources.py:1-38]()

---

## API Endpoints Overview

The Sources API provides comprehensive source management capabilities through the following endpoints:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/sources` | List sources with pagination, filtering, and sorting |
| POST | `/sources` | Create new source (multipart form data for file uploads) |
| POST | `/sources/json` | Create new source (JSON payload, legacy compatibility) |
| GET | `/sources/{source_id}` | Retrieve specific source with full details |
| PUT | `/sources/{source_id}` | Update source metadata (title, topics) |
| DELETE | `/sources/{source_id}` | Delete source and cleanup associated data |
| GET | `/sources/{source_id}/status` | Get processing status for async operations |
| POST | `/sources/{source_id}/retry` | Retry failed or stuck source processing |
| GET | `/sources/{source_id}/insights` | List all insights generated for source |
| HEAD | `/sources/{source_id}/download` | Check if source has downloadable file |
| GET | `/sources/{source_id}/download` | Download original uploaded file |

Sources: [api/routers/sources.py:187-1065]()

---

## Source Creation Workflow

### Command Service Flow

The system uses an asynchronous job pattern. When a source is created, a record is saved to `SurrealDB` with a placeholder title, and a command is submitted to the `surreal-commands` worker via `submit_command` [api/routers/sources.py:19]().

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant CreateEndpoint as "create_source()"
    participant SourceModel as "Source"
    participant CommandService as "CommandService"
    participant SurrealDB as "SurrealDB"
    participant Worker as "surreal-commands worker"
    participant ProcessSource as "process_source_command"
    participant SourceGraphWorkflow as "source_graph.ainvoke()"
    
    Client->>CreateEndpoint: "POST /api/sources (async_processing=true)"
    CreateEndpoint->>SourceModel: "Source(title='Processing...')"
    CreateEndpoint->>SourceModel: "source.save()"
    SourceModel->>SurrealDB: "CREATE source:ulid"
    
    CreateEndpoint->>SourceModel: "source.add_to_notebook(notebook_id)"
    SourceModel->>SurrealDB: "CREATE reference edge"
    
    CreateEndpoint->>CommandService: "CommandService.submit_command_job('open_notebook', 'process_source', SourceProcessingInput)"
    CommandService->>SurrealDB: "CREATE command:ulid status='new'"
    CommandService-->>CreateEndpoint: "command_id"
    
    CreateEndpoint->>SourceModel: "source.command = ensure_record_id(command_id)"
    SourceModel->>SurrealDB: "UPDATE source SET command"
    CreateEndpoint-->>Client: "202 Accepted SourceResponse(status='new')"
    
    Note over Worker,SurrealDB: "Worker polls command table"
    Worker->>SurrealDB: "SELECT FROM command WHERE status='new'"
    SurrealDB-->>Worker: "command record"
    
    Worker->>SurrealDB: "UPDATE command SET status='running'"
    Worker->>ProcessSource: "execute_command()"
    ProcessSource->>SourceGraphWorkflow: "ainvoke(SourceState)"
    
    SourceGraphWorkflow->>SourceGraphWorkflow: "content_process node"
    SourceGraphWorkflow->>SourceGraphWorkflow: "save_source node"
    SourceGraphWorkflow->>SourceGraphWorkflow: "transform_content node"
    SourceGraphWorkflow->>SourceGraphWorkflow: "embed_source node"
    
    SourceGraphWorkflow-->>ProcessSource: "CommandResult"
    ProcessSource-->>Worker: "result"
    Worker->>SurrealDB: "UPDATE command status='completed'"
    
    Note over Client,SurrealDB: "Client polls for completion"
    Client->>CreateEndpoint: "GET /api/sources/{id}/status"
    CreateEndpoint->>SourceModel: "source.get_status()"
    SourceModel->>SurrealDB: "FETCH command"
    SurrealDB-->>SourceModel: "command.status"
    SourceModel-->>CreateEndpoint: "status, processing_info"
    CreateEndpoint-->>Client: "SourceStatusResponse status='completed'"
```

Sources: [api/routers/sources.py:448-522](), [api/command_service.py:14-48](), [commands/source_commands.py:43-138]()

### Form Data Parsing

The API accepts multipart form data to support file uploads via `parse_source_form_data()` [api/routers/sources.py:187-200]():

```python
# Form fields parsed by parse_source_form_data()
type: str              # "link", "upload", or "text" (required)
notebook_id: str       # Legacy single notebook
notebooks: str         # JSON array of notebook IDs (primary field)
url: str              # Required for type="link"
content: str          # Required for type="text"
title: str            # Optional display title
transformations: str  # JSON array of transformation IDs
embed: str           # "true"/"false" string
delete_source: str   # "true"/"false" for file cleanup
async_processing: str # "true"/"false"
file: UploadFile     # Required for type="upload"
```

The parsing function performs string-to-boolean conversion and JSON decoding for array fields before returning a `SourceCreate` model instance [api/routers/sources.py:200-200](). The `notebooks` and `transformations` fields have a `max_length` of 50 to prevent amplification attacks [tests/test_source_create_array_limits.py:23-24](). If validation fails, a 422 Unprocessable Entity error is returned [tests/test_source_create_array_limits.py:87-91]().

Sources: [api/routers/sources.py:187-200](), [tests/test_source_create_array_limits.py:23-24](), [tests/test_source_create_array_limits.py:87-91]()

### Source Creation Flow Diagram

The following diagram maps the logical creation flow to specific code entities and conditional branches.

```mermaid
graph TB
    Client["HTTP Client"]
    ParseForm["parse_source_form_data()"]
    SaveFile["save_uploaded_file()"]
    CreateEndpoint["create_source()"]
    
    ValidateNotebooks["Notebook.get()"]
    ValidateTransformations["Transformation.get()"]
    
    AsyncBranch{"async_processing?"}
    
    subgraph AsyncPath["Async Path"]
        CreateRecord["Source() title='Processing...'"]
        SourceSave["source.save()"]
        LinkNotebooks["source.add_to_notebook()"]
        SubmitCommand["CommandService.submit_command_job() app='open_notebook' cmd='process_source'"]
        UpdateCommand["source.command = command_id source.save()"]
        ReturnAsync["HTTPStatus 202 SourceResponse status='new'"]
    end
    
    subgraph SyncPath["Sync Path (Legacy)"]
        CreateRecordSync["Source() title='Processing...'"]
        SourceSaveSync["source.save()"]
        LinkNotebooksSync["source.add_to_notebook()"]
        ExecuteSync["execute_command_sync() timeout=300s via asyncio.to_thread()"]
        ValidateResult["CommandResult.is_success()"]
        GetProcessed["Source.get(source_id)"]
        GetEmbedded["source.get_embedded_chunks()"]
        ReturnSync["HTTPStatus 200 SourceResponse with full_text"]
    end
    
    CleanupOnError["Error Cleanup source.delete() os.unlink(file_path)"]
    
    Client --> CreateEndpoint
    CreateEndpoint --> ParseForm
    ParseForm --> SaveFile
    SaveFile --> ValidateNotebooks
    ValidateNotebooks --> ValidateTransformations
    ValidateTransformations --> AsyncBranch
    
    AsyncBranch -->|"true"| CreateRecord
    CreateRecord --> SourceSave
    SourceSave --> LinkNotebooks
    LinkNotebooks --> SubmitCommand
    SubmitCommand --> UpdateCommand
    UpdateCommand --> ReturnAsync
    
    AsyncBranch -->|"false"| CreateRecordSync
    CreateRecordSync --> SourceSaveSync
    SourceSaveSync --> LinkNotebooksSync
    LinkNotebooksSync --> ExecuteSync
    ExecuteSync --> ValidateResult
    ValidateResult --> GetProcessed
    GetProcessed --> GetEmbedded
    GetEmbedded --> ReturnSync
    
    SubmitCommand -.->|"Exception"| CleanupOnError
    ExecuteSync -.->|"is_success() == False"| CleanupOnError
```

Sources: [api/routers/sources.py:378-650]()

---

## Endpoint Details

### GET /sources - List Sources

Lists sources with pagination and sorting. It uses `repo_query` to perform efficient selection and uses `FETCH command` to resolve background job status [api/routers/sources.py:202-277](). The `SOURCE_SORT_FIELDS` dictionary defines valid sortable fields, including a computed alias `title_sort` for case-insensitive title sorting [api/routers/sources.py:87-94]().

Query Parameters:
- `notebook_id`: Filter by notebook [api/routers/sources.py:189]().
- `limit` (1-100, default 50) [api/routers/sources.py:190-192]().
- `sort_by`: Validated against `SOURCE_SORT_FIELDS` [api/routers/sources.py:194-197]().
- `sort_order`: "asc" or "desc" [api/routers/sources.py:198]().

Sources: [api/routers/sources.py:187-277](), [api/routers/sources.py:87-94]()

### POST /sources - Create Source

Handles the ingestion of content. It persists the `Asset` (URL or file path) to the database *before* async processing begins to ensure data integrity [tests/test_sources_api.py:21-27]().

Content Types:
1. **Link**: Requires `url`.
2. **Upload**: Requires `file`. Filenames are sanitized and made unique via `generate_unique_filename` [api/routers/sources.py:117-157](). A pre-flight check `_assert_file_supported` is performed to reject unsupported file types at ingestion time, preventing doomed background jobs [api/routers/sources.py:49-74](), [tests/test_upload_type_mitigations.py:98-123]().
3. **Text**: Requires `content`.

Sources: [api/routers/sources.py:378-648](), [api/routers/sources.py:117-157](), [api/routers/sources.py:49-74](), [tests/test_upload_type_mitigations.py:98-123](), [tests/test_sources_api.py:21-27]()

### File Upload Security

Files are saved to `UPLOADS_FOLDER`. The system prevents path traversal by stripping directory components via `os.path.basename` and resolving paths to ensure they stay within the intended directory [api/routers/sources.py:126-147](). The `generate_unique_filename` function atomically claims filenames using `Path.touch(exist_ok=False)` to prevent Time-of-Check-to-Time-of-Use (TOCTOU) race conditions where concurrent uploads could clobber each other [api/routers/sources.py:150-155](), [tests/test_upload_toctou_race.py:88-96](). Downloads are always served with `Content-Type: application/octet-stream` to prevent browsers from rendering potentially malicious content (e.g., HTML, SVG) [tests/test_upload_type_mitigations.py:63-64]().

Sources: [api/routers/sources.py:117-157](), [api/routers/sources.py:126-147](), [api/routers/sources.py:150-155](), [tests/test_upload_toctou_race.py:88-96](), [tests/test_upload_type_mitigations.py:63-64]()

---

### GET /sources/{source_id}/status - Processing Status

Returns the state of the background command. It fetches the command linked to the source and returns `status` (e.g., "running", "completed", "failed") and `processing_info` [api/routers/sources.py:833-846]().

Sources: [api/routers/sources.py:787-846]()

---

### POST /sources/{source_id}/retry - Retry Processing

Allows re-triggering processing for a source that failed. It reconstructs the `SourceProcessingInput` from the existing source asset and submits a new job via `submit_command` [api/routers/sources.py:963-983](). This endpoint correctly identifies associated notebooks by querying the `reference` edge's `in` column, addressing a previous regression [tests/test_sources_api.py:173-174]().

Sources: [api/routers/sources.py:891-1013](), [tests/test_sources_api.py:173-174]()

---

### GET /sources/{source_id}/insights - List Insights

Retrieves all generated insights for a source by querying the `source_insight` table [api/routers/sources.py:1046-1055](). Insights include `created` and `updated` timestamps, which are serialized as ISO strings when present and `null` when absent (for legacy insights created before migration 19) [open_notebook/database/migrations/19.surrealql:1-5]().

Sources: [api/routers/sources.py:1034-1065](), [open_notebook/database/migrations/19.surrealql:1-5]()

---

## Request and Response Models

The API uses `Pydantic` models for data validation and serialization.

```mermaid
classDiagram
    class SourceCreate {
        +type: str
        +notebook_id: Optional[str]
        +notebooks: Optional[List[str]]
        +url: Optional[str]
        +content: Optional[str]
        +title: Optional[str]
        +file_path: Optional[str]
        +transformations: List[str]
        +embed: bool
        +delete_source: bool
        +async_processing: bool
    }
    
    class SourceResponse {
        +id: str
        +title: str
        +topics: List[str]
        +asset: Optional[AssetModel]
        +full_text: Optional[str]
        +embedded: bool
        +embedded_chunks: int
        +file_available: Optional[bool]
        +created: str
        +updated: str
        +command_id: Optional[str]
        +status: Optional[str]
        +processing_info: Optional[dict]
        +notebooks: Optional[List[str]]
    }
    
    class SourceListResponse {
        +id: str
        +title: Optional[str]
        +topics: List[str]
        +asset: Optional[AssetModel]
        +embedded: bool
        +embedded_chunks: int
        +insights_count: int
        +created: str
        +updated: str
        +command_id: Optional[str]
        +status: Optional[str]
        +processing_info: Optional[dict]
    }

    class SourceInsightResponse {
        +id: string
        +source_id: string
        +insight_type: string
        +content: string
        +created: string | null
        +updated: string | null
    }
    
    class AssetModel {
        +file_path: Optional[str]
        +url: Optional[str]
    }
    
    SourceResponse --> AssetModel
    SourceListResponse --> AssetModel
    SourceInsightResponse --> Source
```

Sources: [api/models.py:21-29](), [api/models.py:134-166]()

---

## Integration with Background Processing

### Source Processing Input Model

The `SourceProcessingInput` model defined in `commands/source_commands.py` is the data contract between the API and the background worker.

```python
class SourceProcessingInput(BaseModel):
    source_id: str
    content_state: Dict[str, Any]
    notebook_ids: Optional[List[str]]
    transformations: List[str]
    embed: bool
```

Sources: [commands/source_commands.py:31-40]()

---

## Error Handling and Validation

The API uses `HTTPException` for standard errors and `OpenNotebookError` subclasses for domain-specific issues. The `_truncate_error` function limits the length of error messages surfaced to clients to prevent leaking internal exception details [api/routers/sources.py:75-83](). Global exception handlers in `api/main.py` map specific `OpenNotebookError` types to appropriate HTTP status codes (e.g., `NotFoundError` to 404, `ConfigurationError` to 422, `UnsupportedTypeException` to 415) [tests/test_typed_exceptions_reach_handlers.py:69-77](), [tests/test_typed_exceptions_reach_handlers.py:100-114](). Untyped exceptions are caught and return a generic 500 error with sanitized details [tests/test_typed_exceptions_reach_handlers.py:123-131]().

| Status | Scenario |
|--------|----------|
| 400 | Invalid input (e.g., missing URL for link type) [api/routers/sources.py:403-419]() |
| 403 | Path traversal detected [api/routers/sources.py:93]() |
| 404 | Source or Notebook not found [api/routers/sources.py:277](), [api/routers/sources.py:665]() |
| 415 | Unsupported file type detected during pre-flight check [api/routers/sources.py:68-73]() |
| 422 | Invalid form data (e.g., too many notebooks/transformations) [tests/test_source_create_array_limits.py:87-91]() |
| 202 | Accepted (for async processing) [api/routers/sources.py:522]() |

Sources: [api/routers/sources.py:203-206](), [api/routers/sources.py:403-419](), [api/routers/sources.py:75-83](), [api/routers/sources.py:68-73](), [tests/test_typed_exceptions_reach_handlers.py:69-77](), [tests/test_typed_exceptions_reach_handlers.py:100-114](), [tests/test_typed_exceptions_reach_handlers.py:123-131](), [tests/test_source_create_array_limits.py:87-91]()

---

# Page: Chat & Search API

# Chat & Service API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/commands.py](api/routers/commands.py)
- [api/routers/insights.py](api/routers/insights.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/settings.py](api/routers/settings.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [frontend/src/lib/hooks/use-source-chat.test.tsx](frontend/src/lib/hooks/use-source-chat.test.tsx)
- [frontend/src/lib/hooks/use-source-chat.ts](frontend/src/lib/hooks/use-source-chat.ts)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [tests/test_chat_routers_characterization.py](tests/test_chat_routers_characterization.py)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)

</details>



## Purpose and Scope
This page documents the backend chat streaming endpoints, search endpoints (text and vector), settings/commands routers, and the deep-research Ask workflow endpoint within Open Notebook (`api/routers/chat.py`, `api/routers/source_chat.py`, `api/routers/search.py`, `api/routers/settings.py`, `api/routers/commands.py`). It covers state management via LangGraph, session lifecycle persistence with SQLite checkpointing, thinking-content filtering, and error handling mechanisms.

Sources: [api/routers/chat.py:1-420](), [api/routers/source_chat.py:1-481](), [api/routers/search.py:1-267](), [open_notebook/graphs/chat.py:1-105](), [open_notebook/graphs/ask.py:1-203]()

---

## 1. Chat API Architecture & Session Management
The chat system implements conversation modes across general notebook chat and source-specific chat. Both utilize SurrealDB graph relations for ownership and persistent session management through `SqliteSaver` checkpointing.

### Chat Session Management
- `ChatSession` domain instances are linked via `Notebook` or `Source` references.
- General chat sessions are tied using notebook-scoped relationships [api/routers/chat.py:159-160]().
- Source-specific chat sessions use the `refers_to` graph edge via `repo_query` [api/routers/source_chat.py:112-114]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: Chat Session Lifecycle"]
        ClientUser["Client User Session"]
        NotebookScope["Notebook or Source Context"]
        SessionPersistence["Persistent Chat History"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Routers & Domain Models"]
        ChatRouter["api/routers/chat.py:create_session"]
        SourceChatRouter["api/routers/source_chat.py:create_source_chat_session"]
        ChatSessionModel["open_notebook.domain.notebook.ChatSession"]
        RepoQuery["open_notebook.database.repository.repo_query"]
        SqliteSaverState["langgraph.checkpoint.sqlite.SqliteSaver"]

        ClientUser -->|"POST /chat/sessions"| ChatRouter
        ClientUser -->|"POST /sources/{id}/chat/sessions"| SourceChatRouter
        ChatRouter -->|"Instantiates"| ChatSessionModel
        SourceChatRouter -->|"Instantiates & Relates"| ChatSessionModel
        ChatSessionModel -->|"Saves Edge (refers_to)"| RepoQuery
        ChatSessionModel -->|"Checkpoints State"| SqliteSaverState
    end
```
**Diagram: Chat Session Natural Language to Code Entity Mapping**

Sources: [api/routers/chat.py:142-170](), [api/routers/source_chat.py:93-135](), [open_notebook/graphs/chat.py:95-100]()

---

## 2. Chat Workflows & Streaming Execution
Chat turns are managed through LangGraph `StateGraph` definitions (`open_notebook/graphs/chat.py` and `open_notebook/graphs/source_chat.py`). When a chat execution route is invoked, messages are processed through the `call_model_with_messages` or `call_model_with_source_context` nodes.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space: Streaming Chat Turn"]
        UserMessage["User Prompt Submission"]
        ModelReasoning["LLM Reasoning & Generation"]
        CleanedResponse["User-Facing Streamed Token Response"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Graph Nodes & Invocation"]
        ExecuteRoute["api/routers/chat.py:execute_chat"]
        InvokeTurn["open_notebook.utils.graph_utils.invoke_chat_turn"]
        ChatGraph["open_notebook.graphs.chat.graph"]
        ModelNode["open_notebook.graphs.chat.call_model_with_messages"]
        ProvisionModel["open_notebook.ai.provision.provision_langchain_model"]
        TextCleaner["open_notebook.utils.text_utils.clean_thinking_content"]

        UserMessage -->|"POST /chat/sessions/{id}/execute"| ExecuteRoute
        ExecuteRoute -->|"Invokes"| InvokeTurn
        InvokeTurn -->|"graph.invoke()"| ChatGraph
        ChatGraph -->|"Triggers Node"| ModelNode
        ModelNode -->|"Provision Model"| ProvisionModel
        ProvisionModel -->|"Returns AIMessage"| ModelNode
        ModelNode -->|"Clean Tags"| TextCleaner
        TextCleaner -->|"Yields Chunks"| CleanedResponse
    end
```
**Diagram: Chat Turn Execution and Stream Flow**

If a model execution fails or yields an empty response, `discard_unanswered_message` removes the un-answered user prompt from the SQLite checkpoint to prevent duplicate entries on retry [open_notebook/utils/graph_utils.py:24-42]().

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/utils/graph_utils.py:24-61](), [open_notebook/utils/text_utils.py:106-125]()

---

## 3. Thinking Content & Empty Reply Handling
Reasoning models (such as DeepSeek R1 or models emitting `<think>` tags) require specialized parsing. 

- `parse_thinking_content` extracts internal reasoning blocks from LLM responses [open_notebook/utils/text_utils.py:42-104]().
- `clean_thinking_content` strips out reasoning blocks to isolate the final user answer [open_notebook/utils/text_utils.py:106-125]().
- If a model returns an empty reply or only reasoning tags without a response, `IncompleteGenerationError` is raised to prevent checkpointing blank states [open_notebook/graphs/chat.py:75-84](), [tests/test_empty_model_reply.py:38-48]().

Sources: [open_notebook/utils/text_utils.py:42-153](), [open_notebook/graphs/chat.py:75-87](), [tests/test_empty_model_reply.py:1-97]()

---

## 4. Search Endpoints (Text & Vector Search)
The search router provides entrypoints for querying the knowledge base across notebooks and sources (`api/routers/search.py`).

- **Vector Search**: Executes embedding generation and similarity matching (`vector_search`) requiring an active embedding model [api/routers/search.py:31-46]().
- **Text Search**: Performs lexical text matching (`text_search`) across notes and sources [api/routers/search.py:48-55]().
- **Scoping**: Both routines accept `notebook_ids` resolved via `resolve_notebook_scope` [api/routers/search.py:29]() to isolate queries.

Sources: [api/routers/search.py:25-75]()

---

## 5. Ask Workflow & Deep Research
The Ask feature (`open_notebook/graphs/ask.py`) decomposes complex questions into parallel research sub-tasks.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space: Deep Research Ask Workflow"]
        UserQuestion["Complex User Question"]
        MultiStepStrategy["Decomposed Sub-Searches & Instructions"]
        ParallelExtraction["Parallel Evidence Extraction"]
        SynthesizedAnswer["Final Synthesized Answer"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Ask Graph Nodes"]
        AskRoute["api/routers/search.py:ask_knowledge_base"]
        AskGraph["open_notebook.graphs.ask.graph"]
        StrategyNode["open_notebook.graphs.ask.call_model_with_messages"]
        TriggerQueries["open_notebook.graphs.ask.trigger_queries"]
        ProvideAnswer["open_notebook.graphs.ask.provide_answer"]
        FinalAnswer["open_notebook.graphs.ask.write_final_answer"]
        VectorSearch["open_notebook.domain.notebook.vector_search"]

        UserQuestion -->|"POST /search/ask"| AskRoute
        AskRoute -->|"astream()"| AskGraph
        AskGraph -->|"START"| StrategyNode
        StrategyNode -->|"Returns Strategy"| TriggerQueries
        TriggerQueries -->|"Send()"| ProvideAnswer
        ProvideAnswer -->|"vector_search()"| VectorSearch
        ProvideAnswer -->|"Answers"| FinalAnswer
        FinalAnswer -->|"Synthesized Output"| SynthesizedAnswer
    end
```
**Diagram: Ask Workflow Architecture and Data Flow**

### Ask Workflow Stages
1. **Strategy Generation**: `call_model_with_messages` uses a `PydanticOutputParser` to generate up to five `Search` objects containing terms and extraction instructions [open_notebook/graphs/ask.py:40-104]().
2. **Parallel Fan-Out**: `trigger_queries` uses LangGraph `Send` to distribute queries across multiple `provide_answer` execution nodes [open_notebook/graphs/ask.py:112-125]().
3. **Evidence Extraction**: `provide_answer` queries SurrealDB via `vector_search` and invokes an LLM to distill context matching the sub-instructions [open_notebook/graphs/ask.py:128-167]().
4. **Final Synthesis**: `write_final_answer` aggregates all parallel sub-answers into an integrated response [open_notebook/graphs/ask.py:169-180]().
5. **SSE Streaming**: `stream_ask_response` yields Server-Sent Events containing strategies, partial answers, and final completion status [api/routers/search.py:77-138]().

Sources: [open_notebook/graphs/ask.py:30-203](), [api/routers/search.py:77-175]()

---

## 6. Settings & Commands Routers
In addition to chat and search, the API layer provides administrative and execution routing:
- **Settings Router (`api/routers/settings.py`)**: Manages system configurations, application keys, and provider settings.
- **Commands Router (`api/routers/commands.py`)**: Triggers background tasks, job queues, and asynchronous batch operations.

Sources: [api/routers/settings.py:1](), [api/routers/commands.py:1]()

---

# Page: Models & Credentials API

# Models & Credentials API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/CLAUDE.md](api/CLAUDE.md)
- [api/credentials_service.py](api/credentials_service.py)
- [api/main.py](api/main.py)
- [api/models.py](api/models.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [api/routers/models.py](api/routers/models.py)
- [docs/4-AI-PROVIDERS/index.md](docs/4-AI-PROVIDERS/index.md)
- [docs/5-CONFIGURATION/ai-providers.md](docs/5-CONFIGURATION/ai-providers.md)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [open_notebook/ai/connection_tester.py](open_notebook/ai/connection_tester.py)
- [open_notebook/ai/key_provider.py](open_notebook/ai/key_provider.py)
- [open_notebook/ai/model_discovery.py](open_notebook/ai/model_discovery.py)
- [open_notebook/ai/provider_registry.py](open_notebook/ai/provider_registry.py)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [tests/test_connection_test_classification.py](tests/test_connection_test_classification.py)
- [tests/test_credential_provider_validation.py](tests/test_credential_provider_validation.py)
- [tests/test_credentials_api.py](tests/test_credentials_api.py)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)

</details>



## Purpose and Scope
This document provides a comprehensive technical reference for the Models & Credentials API subsystem of Open Notebook. It covers the FastAPI routers (`api/routers/models.py`, `api/routers/credentials.py`), the underlying business logic services (`api/credentials_service.py`), provider registry metadata (`open_notebook/ai/provider_registry.py`), model discovery (`open_notebook/ai/model_discovery.py`), and connection testing (`open_notebook/ai/connection_tester.py`). 

The subsystem manages secure API keys and provider configurations, synchronizes available capabilities across 24+ AI providers, maps custom endpoints, and handles database persistence and legacy environment variable migration.

---

## 1. Provider Registry & Metadata Layer
The single source of truth for AI provider definitions, modalities, and environment variable requirements is declared in `open_notebook/ai/provider_registry.py`. This pure data module defines the `ProviderSpec` dataclass and the global `PROVIDERS` dictionary, avoiding circular dependencies across the application.

### Key Data Structures
- `ProviderSpec`: Encapsulates provider metadata, supported modalities (`language`, `embedding`, `speech_to_text`, `text_to_speech`), required or optional environment variables for legacy migration, default test models, documentation URLs, and OpenAI-compatible discovery endpoints [open_notebook/ai/provider_registry.py:31-55]().
- `PROVIDERS`: A tuple-backed collection of `ProviderSpec` instances whose declaration order establishes the frontend display sequence [open_notebook/ai/provider_registry.py:81-170]().

```mermaid
graph TD
    A["ProviderRegistry"] --> B["ProviderSpec:openai"]
    A --> C["ProviderSpec:anthropic"]
    A --> D["ProviderSpec:ollama"]
    B --> E["modalities: _ALL_MODALITIES"]
    C --> F["modalities: _LANGUAGE_ONLY"]
    D --> G["modalities: language, embedding"]
    
    subCode["Code Entities"]
    subCode --> H["open_notebook/ai/provider_registry.py:PROVIDERS"]
    subCode --> I["api/credentials_service.py:PROVIDER_ENV_CONFIG"]
```
*Diagram 1: Mapping Natural Language Provider concepts to `PROVIDERS` specifications in Code Entity Space.*

Sources: `open_notebook/ai/provider_registry.py:31-75` [open_notebook/ai/provider_registry.py:31-75]()

---

## 2. Credentials Service & Encryption
Business logic for managing provider credentials is cleanly separated from the FastAPI router and implemented in `api/credentials_service.py`. It enforces encryption prerequisites, handles database domain mappings, and processes environment-based credential bootstrapping.

### Key Functions and Classes
- `require_encryption_key()`: Validates that `OPEN_NOTEBOOK_ENCRYPTION_KEY` is present in the environment before saving any sensitive credentials [api/credentials_service.py:64-70]().
- `credential_to_response()`: Transforms a `Credential` domain object into a `CredentialResponse` DTO, masking raw secrets and exposing metadata such as `has_api_key` and `model_count` [api/credentials_service.py:73-98]().
- `create_credential_from_env()`: Inspects legacy environment variables (`OLLAMA_API_BASE`, `OPENAI_API_KEY`, `VERTEX_PROJECT`, etc.) and instantiates a `Credential` domain model during migration phases [api/credentials_service.py:127-180]().

```mermaid
graph TD
    Req["API Request"] --> Service["credentials_service.py:create_credential_from_env"]
    Service --> CheckKey["utils/encryption.py:encrypt_value"]
    CheckKey --> DB["Credential Domain Model"]
    DB --> Resp["CredentialResponse DTO"]
```
*Diagram 2: Credential persistence and encryption flow through `credentials_service.py`.*

Sources: `api/credentials_service.py:10-180`, `open_notebook/utils/encryption.py:27-32` [api/credentials_service.py:10-180]()

---

## 3. Models Router & CRUD Endpoints
The models router (`api/routers/models.py`) exposes endpoints for querying, creating, testing, and auto-assigning models. Data schemas are defined via Pydantic models in `api/models.py`.

### Endpoints and Schemas
- `GET /api/models`: Retrieves all configured models with optional type filtering (`language`, `embedding`, `text_to_speech`, `speech_to_text`) [api/routers/models.py:173-176]().
- `POST /api/models`: Creates a new model configuration after validating its type against `ModelCreate` [api/models.py:97-110](), [api/routers/models.py:205-216]().
- `DefaultModelsResponse`: Aggregates system default assignments (`default_chat_model`, `default_embedding_model`, etc.) [api/models.py:121-129]().

```mermaid
graph TD
    Client["HTTP Client"] --> Router["api/routers/models.py:get_models"]
    Router --> ModelModel["open_notebook/ai/models.py:Model"]
    ModelModel --> DBQuery["database/repository.py:repo_query"]
    DBQuery --> Response["List[ModelResponse]"]
```
*Diagram 3: Execution path for model retrieval requests.*

Sources: `api/routers/models.py:173-203`, `api/models.py:97-129` [api/routers/models.py:173-203]()

---

## 4. Model Discovery & Synchronization Subsystem
Model discovery (`open_notebook/ai/model_discovery.py`) automates fetching available models from upstream providers via OpenAI-compatible endpoints or bespoke discovery handlers.

### Key Implementations
- `discover_openai_compatible_provider()`: Dynamically queries an upstream `/models` endpoint using bearer token authentication or API keys derived from configuration [tests/test_model_discovery.py:107-135]().
- `PROVIDER_AUDIO_SEEDS`: Static fallback and audio capability seeds (such as `OPENROUTER_AUDIO_MODELS` and `MINIMAX_AUDIO_MODELS`) injected into providers whose live catalogs omit audio modalities [open_notebook/ai/model_discovery.py:192-207]().
- Sync operations (`sync_provider_models`, `sync_all_providers`) reconcile discovered models against the database, categorizing them into new, existing, and total counts [api/routers/models.py:49-65]().

```mermaid
graph TD
    Trigger["POST /api/credentials/{id}/sync"] --> SyncFn["open_notebook/ai/model_discovery.py:sync_provider_models"]
    SyncFn --> Discover["discover_openai_compatible_provider"]
    Discover --> HTTP["httpx.AsyncClient GET /models"]
    HTTP --> Reconcile["Database Upsert"]
    Reconcile --> Result["ProviderSyncResponse"]
```
*Diagram 4: Model discovery and synchronization lifecycle.*

Sources: `open_notebook/ai/model_discovery.py:31-209`, `tests/test_model_discovery.py:107-135` [open_notebook/ai/model_discovery.py:31-209]()

---

## 5. Connection Testing & Provider Availability
The connection testing module (`open_notebook/ai/connection_tester.py`) verifies API keys and base URL connectivity by making lightweight requests to provider endpoints.

### Key Mechanisms
- `TEST_MODELS`: A mapping derived from `PROVIDERS` specifying the minimal or cheapest test model and model type for each provider [open_notebook/ai/connection_tester.py:72-74]().
- `_test_azure_connection()` & `_test_ollama_connection()`: Specialized asynchronous testers incorporating DNS pinning via `prepare_pinned_http_target()` to mitigate DNS rebinding security vulnerabilities [open_notebook/ai/connection_tester.py:89-165]().
- `ProviderAvailabilityResponse`: Returns lists of available and unavailable providers along with their supported model types based on environment presence and database credentials [api/models.py:131-137]().

```mermaid
graph TD
    TestReq["POST /api/credentials/test"] --> Tester["open_notebook/ai/connection_tester.py:test_individual_model"]
    Tester --> Pin["utils/url_validation.py:prepare_pinned_http_target"]
    Pin --> Client["httpx.AsyncClient"]
    Client --> Upstream["Upstream AI Provider Endpoint"]
    Upstream --> Result["Tuple[bool, str]"]
```
*Diagram 5: Connection testing execution flow with DNS pinning.*

Sources: `open_notebook/ai/connection_tester.py:16-165`, `api/models.py:131-137` [open_notebook/ai/connection_tester.py:16-165]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)
- [supervisord.conf](supervisord.conf)

</details>



This document provides comprehensive technical documentation for deploying Open Notebook in various configurations. It covers container image variants, Docker build processes, service orchestration, environment configuration, and health monitoring.

For initial setup instructions, see [Quick Start Guide](#2.1). For environment variable reference, see [Environment Variables & Configuration](#10.5). For local development setup, see [Development Setup](#11.1).

---

## Deployment Architecture Overview

Open Notebook supports two primary deployment patterns: multi-container (recommended for production) and single-container (optimized for simplicity). Both use Docker images orchestrated with `supervisord` [supervisord.conf:1-50]().

**Diagram: Deployment Options and Associated Code Entities**
```mermaid
graph TB
    subgraph NaturalLanguage["Deployment Scenarios"]
        NL_Multi["Multi-Container Production"]
        NL_Single["Single-Container Bundled DB"]
        NL_Local["Local Compose Stack"]
    end

    subgraph CodeSpace["Code Entities & Containers"]
        MC_Image["Image: lfnovo/open_notebook:v1-latest<br/>Dockerfile:158"]
        SC_Image["Image: lfnovo/open_notebook:v1-latest-single<br/>Dockerfile:145"]
        ComposeFile["Config: docker-compose.yml<br/>docker-compose.yml:1-62"]
        SupervisordConf["Config: supervisord.conf<br/>supervisord.conf:1-51"]
        SurrealBinary["Service: surrealdb/surrealdb:v2<br/>Dockerfile:66"]
        ApiProgram["Program: api<br/>supervisord.conf:11"]
        WorkerProgram["Program: worker<br/>supervisord.conf:22"]
        FrontendProgram["Program: frontend<br/>supervisord.conf:35"]
    end

    NL_Multi --> MC_Image
    NL_Single --> SC_Image
    NL_Local --> ComposeFile
    
    MC_Image --> SupervisordConf
    SC_Image --> SupervisordConf
    SupervisordConf --> ApiProgram
    SupervisordConf --> WorkerProgram
    SupervisordConf --> FrontendProgram
    SC_Image -.-> SurrealBinary
```
Sources: [Dockerfile:66-158](), [supervisord.conf:1-50](), [docker-compose.yml:1-62]()

**Architecture Comparison Table**

| Aspect | Multi-Container | Single-Container |
|--------|----------------|------------------|
| **Image** | `lfnovo/open_notebook:v1-latest` | `lfnovo/open_notebook:v1-latest-single` |
| **SurrealDB** | External container | Embedded via `supervisord.conf` (appended) [Dockerfile:154]() |
| **Services** | 3 processes | 4 processes |
| **Use Case** | Production, scalability | PikaPods, Railway, minimal setups |
| **Flexibility** | High (separate database) | Low (bundled) |

Sources: [Dockerfile:1-158](), [supervisord.conf:1-50]()

---

## Deployment Options Overview

Open Notebook provides multiple ways to get started, ranging from 100% local setups to cloud-integrated instances. For a detailed comparison of these scenarios, see [Deployment Options Overview](#10.1).

- **Local Machine**: Running via Docker Desktop with Ollama for privacy.
- **Remote Server**: Deploying to a NAS or server using standard `docker-compose.yml` [docker-compose.yml:1-62]().
- **Development**: Using specialized compose files for development workflows, such as `examples/docker-compose-dev.yml` [Makefile:149-150]().
- **Full Local**: A comprehensive local setup including optional services like Ollama and Speaches, defined in `examples/docker-compose-full-local.yml` [Makefile:152-153]().

Sources: [docker-compose.yml:1-62](), [Makefile:149-153]()

---

## Single-Container Deployment

The single-container variant embeds SurrealDB within the application image using `rocksdb` for persistence. This is ideal for platforms that only allow a single container per service. It is built using the `--target single` Docker build argument [Dockerfile:145]() and appends a SurrealDB program definition to the `supervisord.conf` [Dockerfile:154]().

For setup details, see [Single-Container Deployment](#10.2).

Sources: [Dockerfile:145-155]()

---

## Multi-Container Deployment

The standard deployment uses `docker-compose.yml` to orchestrate separate services. This is the recommended approach for production as it allows independent scaling and management of the database.

For configuration details, see [Multi-Container Deployment](#10.3).

**Core Services:**
- `surrealdb`: The primary data store using `surrealdb/surrealdb:v2` [docker-compose.yml:2-25]().
- `open_notebook`: The application image containing the API, Worker, and Frontend [docker-compose.yml:27-62]().

Sources: [docker-compose.yml:1-62]()

---

## Docker Build System

Open Notebook utilizes a multi-stage build system to minimize image size and ensure all dependencies are correctly isolated.

**Diagram: Docker Build Pipeline and Stage Code Entities**
```mermaid
graph TD
    subgraph NaturalLanguage["Build Pipeline Layers"]
        NL_Frontend["Frontend Asset Compilation"]
        NL_Backend["Python Dependency Sync"]
        NL_Runtime["Production Runtime Assembly"]
    end

    subgraph CodeSpace["Dockerfile Build Targets & Stages"]
        FrontendBuilder["Stage: frontend-builder<br/>Dockerfile:8"]
        BackendBuilder["Stage: backend-builder<br/>Dockerfile:31"]
        SurrealBinary["Stage: surreal-binary<br/>Dockerfile:66"]
        RuntimeBase["Stage: runtime-base<br/>Dockerfile:69"]
        SingleTarget["Stage: single<br/>Dockerfile:145"]
        RuntimeTarget["Stage: runtime<br/>Dockerfile:158"]
        
        NpmBuild["Command: npm run build<br/>Dockerfile:28"]
        UvSync["Command: uv sync --frozen --no-dev<br/>Dockerfile:55"]
        TiktokenCache["Path: /app/tiktoken-cache<br/>Dockerfile:61"]
        SupervisordConfig["Config: supervisord.conf<br/>Dockerfile:123"]
        EntrypointScript["Script: scripts/docker-entrypoint.sh<br/>Dockerfile:140"]
    end

    NL_Frontend --> FrontendBuilder
    NL_Backend --> BackendBuilder
    NL_Runtime --> RuntimeBase

    FrontendBuilder --> NpmBuild
    BackendBuilder --> UvSync
    BackendBuilder --> TiktokenCache
    SurrealBinary --> SingleTarget
    RuntimeBase --> SupervisordConfig
    RuntimeBase --> EntrypointScript
    RuntimeBase --> RuntimeTarget
    RuntimeBase --> SingleTarget
```
Sources: [Dockerfile:8-158]()

The build process uses `uv` for Python dependency management [Dockerfile:55]() and includes pre-downloaded `tiktoken` encodings to support offline operation [Dockerfile:57-63](). The frontend is built into a standalone Next.js server [Dockerfile:95-99](). The `Makefile` defines targets like `docker-build-local`, `docker-push`, and `docker-push-latest` for building and publishing images across multiple platforms using `docker buildx` [Makefile:69-137]().

For deep dive into the build logic, see [Docker Build System](#10.4).

Sources: [Dockerfile:1-158](), [Makefile:69-137]()

---

## Environment Variables & Configuration

Configuration is handled primarily through environment variables. The most critical variable is `OPEN_NOTEBOOK_ENCRYPTION_KEY`, which is used to secure AI provider credentials stored in the database [docker-compose.yml:33-35]().

**Essential Variables:**
- `SURREAL_URL`: Database connection string, typically `ws://surrealdb:8000/rpc` for multi-container setups [docker-compose.yml:39]().
- `TIKTOKEN_CACHE_DIR`: Location for pre-downloaded tokenizer files, set to `/app/tiktoken-cache` within the container [Dockerfile:105]().
- `API_HOST`: Binds the API to all IPv4 interfaces (`0.0.0.0`) by default [Dockerfile:107]().
- `API_URL`: External URL for the frontend to reach the API, can be set at runtime [Dockerfile:130-131]().
- `OPEN_NOTEBOOK_WORKER_MAX_TASKS`: Configures the maximum concurrent background tasks the worker processes [docker-compose.yml:52-55]().
- `UV_CACHE_DIR`, `PLAYWRIGHT_BROWSERS_PATH`, `HF_HOME`: Caches for heavy extraction runtimes like Docling and Crawl4AI, located under `/app/data` for volume persistence [Dockerfile:114-116]().

For a full reference, see [Environment Variables & Configuration](#10.5).

Sources: [Dockerfile:101-116](), [docker-compose.yml:33-55]()

---

## Service Orchestration & Health Checks

Open Notebook uses `supervisord` to manage multiple processes within the application container. This ensures that if the background worker or API crashes, they are automatically restarted [supervisord.conf:17,27,47]().

**Service Priorities:**
- **API** (`uvicorn api.main:app`): Priority 10 [supervisord.conf:18]().
- **Worker** (`surreal-commands-worker`): Priority 20 [supervisord.conf:31]().
- **Frontend** (`node server.js`): Priority 30 [supervisord.conf:48]().
- **SurrealDB** (Single-container only): Appended to `supervisord.conf` by the `single` Docker stage [Dockerfile:154]().

The frontend uses a `wait-for-api.sh` script to ensure the API is healthy before attempting to serve traffic [supervisord.conf:39](). The `docker-entrypoint.sh` script handles the installation of opt-in heavy runtimes before `supervisord` starts [Dockerfile:138-141]().

For details on orchestration logic, see [Service Orchestration & Health Checks](#10.6).

Sources: [supervisord.conf:1-50](), [Dockerfile:138-141]()

---

# Page: Deployment Options Overview

# Deployment Options Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)
- [examples/README.md](examples/README.md)
- [examples/docker-compose-full-local.yml](examples/docker-compose-full-local.yml)
- [examples/docker-compose-ollama.yml](examples/docker-compose-ollama.yml)
- [examples/docker-compose-speaches.yml](examples/docker-compose-speaches.yml)
- [examples/easypanel/README.md](examples/easypanel/README.md)
- [examples/easypanel/index.ts](examples/easypanel/index.ts)
- [examples/easypanel/meta.yaml](examples/easypanel/meta.yaml)

</details>



## Purpose and Scope

This document compares the deployment modes supported by Open Notebook: local development, Docker Compose multi-container, single-container, and reverse proxy scenarios, alongside the specialized `examples/` Docker Compose variants (`ollama`, `speaches`, `full-local`, and `easypanel`). It provides technical details on architecture, orchestration, and data flow to aid in selecting the appropriate deployment strategy for your infrastructure.

Sources: `[docs/1-INSTALLATION/index.md:1-12]()`, `[examples/README.md:1-11]()`

---

## Deployment Modes Comparison

Open Notebook supports multiple deployment architectures, each optimized for different operating environments and privacy requirements:

| Mode | Orchestration | Database | Use Case |
|------|---------------|----------|----------|
| **Local Development** | `make start-all` | Docker or Host | Development, debugging, hot reload |
| **Multi-Container** | Docker Compose | Separate container | Production, scaling, isolation |
| **Single-Container** | supervisord | Embedded process | PaaS (Railway, PikaPods), minimal setup (Deprecated) |

---

### 1. Local Development Mode

Designed for contributors and local debugging, this mode runs services as separate host processes. The frontend runs with hot reload via the Next.js dev server (`npm run dev`), the backend uses FastAPI with `uvicorn`, and background tasks are handled by a dedicated worker [docs/1-INSTALLATION/from-source.md:5-13]().

Diagram: Local Development Process Architecture

```mermaid
graph TB
    subgraph "Host Machine (Natural Language Space)"
        Make["make start-all"]
        
        subgraph "Code Entity Space (Processes)"
            API["uvicorn api.main:app"]
            Worker["surreal-commands-worker"]
            Frontend["npm run dev"]
        end
        
        DotEnv[".env<br/>Environment Variables"]
    end
    
    subgraph "Database Tier"
        DB["surrealdb:v2"]
    end
    
    Make -->|"make database"| DB
    Make -->|"make api"| API
    Make -->|"make worker"| Worker
    Make -->|"npm run dev"| Frontend
    
    API -->|"SURREAL_URL"| DB
    Worker -->|"SURREAL_URL"| DB
    Frontend -->|"NEXT_PUBLIC_API_URL"| API
```

**Startup Sequence:**
1. **Database Start**: `make database` launches SurrealDB v2 via Docker `[docs/1-INSTALLATION/from-source.md:78-83]()`.
2. **API Start**: `make api` runs the FastAPI app via `uv run` `[docs/1-INSTALLATION/from-source.md:85-93]()`.
3. **Worker Start**: `make worker` starts the `surreal-commands-worker` to process background jobs like embeddings and insights `[docs/1-INSTALLATION/from-source.md:95-102]()`.
4. **Frontend Start**: `npm run dev` starts the Next.js development server on port 3000 `[docs/1-INSTALLATION/from-source.md:104-113]()`.

Sources: `[docs/1-INSTALLATION/from-source.md:5-115]()`

---

### 2. Multi-Container Mode (Docker Compose)

This is the **recommended deployment method** for production and home servers `[docs/1-INSTALLATION/docker-compose.md:3]()`. It uses a multi-stage Docker build to produce a production-ready image.

Diagram: Docker Compose Multi-Container Architecture

```mermaid
graph TB
    subgraph "Docker Compose Stack (Natural Language Space)"
        subgraph "Database Tier"
            DB["surrealdb/surrealdb:v2<br/>rocksdb:/mydata/mydatabase.db"]
        end
        
        subgraph "Application Tier (Code Entity Space)"
            App["lfnovo/open_notebook:v1-latest"]
            API["FastAPI api.main:app<br/>Port 5055"]
            Worker["surreal-commands-worker"]
            Frontend["Next.js Standalone<br/>Port 8502"]
        end
    end
    
    App -->|"SURREAL_URL"| DB
    API --- App
    Worker --- App
    Frontend --- App
```

**Volume Persistence:**
- `./surreal_data`: Maps to `/mydata` in the database container `[docs/1-INSTALLATION/docker-compose.md:7-8]()`.
- `./notebook_data`: Maps to `/app/data` for source file storage `[docs/1-INSTALLATION/docker-compose.md:8]()`.

Sources: `[docs/1-INSTALLATION/docker-compose.md:1-118]()`

---

### 3. Single-Container Mode

The single-container image (`v1-latest-single`) is **deprecated** and scheduled for removal in v2 `[docs/1-INSTALLATION/single-container.md:3]()`. It bundles SurrealDB, the API, the worker, and the frontend into one container using `supervisord` `[docs/1-INSTALLATION/single-container.md:5]()`.

Diagram: Single-Container Supervisord Orchestration

```mermaid
graph TB
    subgraph "Single Container (Code Entity Space)"
        Supervisord["supervisord<br/>Entrypoint Process"]
        
        subgraph "Managed Sub-processes"
            SDB["surreal start<br/>(Priority 5)"]
            SAPI["uvicorn api.main:app<br/>(Priority 10)"]
            SWorker["surreal-commands-worker<br/>(Priority 20)"]
            SFront["node server.js<br/>(Priority 30)"]
        end
    end
    
    Supervisord --> SDB
    Supervisord --> SAPI
    Supervisord --> SWorker
    Supervisord --> SFront
```

Sources: `[docs/1-INSTALLATION/single-container.md:1-40]()`

---

### 4. Reverse Proxy & Network Configuration

For production deployments exposed to networks, Open Notebook should be placed behind a reverse proxy (such as Nginx, Caddy, or Traefik) to handle TLS termination and custom domains `[docs/1-INSTALLATION/index.md:39-44]()`.

Diagram: Reverse Proxy Data Flow

```mermaid
graph LR
    Browser["User Browser"] -->|"HTTPS (Port 443)"| Proxy["Reverse Proxy<br/>(Nginx/Caddy/Traefik)"]
    Proxy -->|"HTTP (Port 8502)"| Frontend["Next.js Frontend"]
    Frontend -->|"Internal Proxy<br/>(Port 5055)"| API["FastAPI API"]
```

**Key Environment Variables for Networking:**
- `API_URL`: Set to your public domain URL (e.g., `https://notebook.example.com`) when the frontend proxies requests `[docs/1-INSTALLATION/single-container.md:21]()`.
- `CORS_ORIGINS`: Restricts allowed CORS origins for API requests `[docs/1-INSTALLATION/index.md:41]()`.

Sources: `[docs/1-INSTALLATION/index.md:39-46]`, `[docs/1-INSTALLATION/single-container.md:15-22]()`

---

## Docker Compose Variants in `examples/`

Open Notebook provides pre-configured Docker Compose variants in the `examples/` directory to support different local AI models and deployment platforms `[examples/README.md:1-11]`:

### 1. Ollama (`docker-compose-ollama.yml`)
- **Purpose:** Runs local LLMs and embeddings via Ollama without requiring cloud API keys `[examples/README.md:57-64]()`.
- **Integration:** Exposes `ollama` service on port `11434`, accessed by Open Notebook via `http://ollama:11434` `[examples/README.md:67-70]()`.

### 2. Speaches (`docker-compose-speaches.yml`)
- **Purpose:** Provides local Text-to-Speech (TTS) and Speech-to-Text (STT) processing for podcasts and audio transcription while using cloud LLMs `[examples/README.md:36-44]()`.
- **Integration:** Runs a Speaches container compatible with OpenAI audio endpoints.

### 3. Full-Local (`docker-compose-full-local.yml`)
- **Purpose:** Combines Ollama and Speaches for a 100% air-gapped, offline environment with zero external API dependencies `[examples/README.md:11-19]()`.
- **Requirements:** Higher resource consumption (16GB+ RAM, NVIDIA GPU recommended) `[examples/README.md:26-29]()`.

### 4. EasyPanel (`examples/easypanel/`)
- **Purpose:** Provides an EasyPanel template provisioning Open Notebook and a separate SurrealDB instance with auto-generated credentials `[docs/1-INSTALLATION/single-container.md:65-72]()`.

Sources: `[examples/README.md:1-108]`, `[docs/1-INSTALLATION/single-container.md:65-72]()`

---

## Decision Matrix

| Requirement | Local Dev | Multi-Container | Single-Container |
|-------------|-----------|-----------------|------------------|
| **Hot Reload** | Yes | No | No |
| **Setup Time** | ~10 mins | ~5 mins | ~2 mins |
| **Scalability** | Low | High | Limited |
| **Complexity** | High | Moderate | Minimal |
| **Stability** | Development | Production | Deprecated |
| **Memory Usage** | High | ~1.2GB | ~800MB |

Sources: `[docs/1-INSTALLATION/single-container.md:1-40]`, `[docs/1-INSTALLATION/from-source.md:5-115]()`

---

# Page: Single-Container Deployment

# Single-Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)
- [supervisord.conf](supervisord.conf)

</details>



## Purpose and Scope

This page documents the single-container deployment variant of Open Notebook, where all services (SurrealDB, FastAPI, background worker, and Next.js frontend) run within a single Docker container managed by `supervisord`. This deployment option simplifies hosting for platforms that prefer single-container architectures (PikaPods, Railway, Render) but trades flexibility for simplicity.

> [!WARNING]
> **Deprecation Notice:** The single-container image (`v1-latest-single`) is **deprecated** and will be removed in v2. Users are encouraged to migrate to the [Multi-Container Deployment](10.3) via Docker Compose.

Sources: [Dockerfile:1-158](), [docs/1-INSTALLATION/single-container.md:1-92]()

---

## Architecture Overview

The single-container deployment bundles all services into one Docker image using `supervisord` to orchestrate multiple processes. The image is identified by the `-single` suffix (e.g., `lfnovo/open_notebook:v1-latest-single`).

### Single Container Process Architecture

```mermaid
graph TB
    subgraph Container["Docker Container runtime-base & single"]
        Supervisor["supervisord /usr/bin/supervisord"]
        
        subgraph Processes["Managed Processes in supervisord.conf"]
            DB["surrealdb process<br/>surreal start<br/>port :8000"]
            API["api process<br/>api.main:app<br/>port :5055"]
            Worker["worker process<br/>surreal-commands-worker<br/>commands/"]
            Frontend["frontend process<br/>wait-for-api.sh & server.js<br/>port :8502"]
        end
        
        Supervisor --> DB
        Supervisor --> API
        Supervisor --> Worker
        Supervisor --> Frontend
        
        API -->|"SURREAL_URL=ws://localhost:8000/rpc"| DB
        Worker -->|"SURREAL_URL=ws://localhost:8000/rpc"| DB
        Frontend -->|"/api/* proxy"| API
    end
    
    subgraph Volumes["Host Volumes"]
        AppData["/app/data<br/>notebook_data"]
        DBData["/mydata<br/>surreal_data"]
    end
    
    subgraph External["External Access"]
        Browser["User Browser<br/>:8502"]
        APIClient["API Clients<br/>:5055"]
    end
    
    Browser --> Frontend
    APIClient --> API
    
    DB -.->|"volume mount"| DBData
    Frontend -.->|"volume mount"| AppData
```

**Key Architectural Differences from Multi-Container:**

| Aspect | Single-Container | Multi-Container |
|--------|-----------------|-----------------|
| Process Manager | `supervisord` (`supervisord.conf`) | Docker Compose |
| Database Location | Embedded binary (`/usr/local/bin/surreal`) | Separate container (`surrealdb`) |
| Service Isolation | Process-level | Container-level |
| Database URL | `ws://localhost:8000/rpc` | `ws://surrealdb:8000/rpc` |
| Resource Sharing | Shared container resources | Isolated resources |

Sources: [Dockerfile:144-155](), [supervisord.conf:1-50]()

---

## Build Process & Code Entities

The single-container image is built using the root `Dockerfile`, targeting the `single` stage, which employs a multi-stage build process to optimize image size and include the SurrealDB binary [Dockerfile:3-4]().

### Multi-Stage Build Architecture

```mermaid
graph LR
subgraph Stage1["Stage 1: frontend-builder"]
    FNode["node:22-slim"]
    FBuild["npm run build"]
    FOutput[".next/standalone"]
end

subgraph Stage2["Stage 2: backend-builder"]
    BPython["python:3.12-slim-trixie"]
    BSync["uv sync pyproject.toml uv.lock"]
    BVenv[".venv/"]
    BTik["tiktoken-cache"]
end

subgraph Stage3["Stage 3: surreal-binary"]
    SBin["surrealdb/surrealdb:v2"]
end

subgraph Stage4["Stage 4: runtime-base"]
    RBase["python:3.12-slim-trixie"]
    RDeps["ffmpeg, supervisor, nodejs"]
    RImage["Shared Runtime Base"]
end

subgraph Stage5["Stage 5: single"]
    SingleBase["FROM runtime-base"]
    SingleDB["COPY --from=surreal-binary /surreal /usr/local/bin/surreal"]
    SingleConfig["supervisord.surrealdb.conf"]
    SingleImage["lfnovo/open_notebook:v1-latest-single"]
end

FOutput -.->|"COPY"| Stage4
BVenv -.->|"COPY"| Stage4
BTik -.->|"COPY"| Stage4

Stage4 --> SingleBase
SBin -.->|"COPY /surreal"| SingleDB
SingleDB --> SingleImage
SingleConfig --> SingleImage
```

### Build Stage Details

**1. Frontend Builder (`frontend-builder`)**
Builds the Next.js frontend using Node.js 22. It runs `npm ci` [Dockerfile:20-24]() and `npm run build` [Dockerfile:28-28]().

**2. Backend Builder (`backend-builder`)**
Uses `uv` to sync dependencies into a virtual environment [Dockerfile:55-55](). It also pre-downloads the `tiktoken` encoding to `TIKTOKEN_CACHE_DIR` (`/app/tiktoken-cache`) to ensure the application works offline [Dockerfile:61-63]().

**3. SurrealDB Binary (`surreal-binary`)**
Pulls the `surrealdb/surrealdb:v2` image solely to extract the `surreal` binary [Dockerfile:66-66]().

**4. Shared Runtime Base (`runtime-base`)**
Installs runtime system dependencies: `ffmpeg`, `supervisor`, and `nodejs` [Dockerfile:73-79](). It copies the virtual environment, source code, pre-downloaded `tiktoken` cache, and built frontend assets [Dockerfile:86-99]().

**5. Single-Container Variant (`single`)**
This stage is built `FROM runtime-base` [Dockerfile:145-145](). It copies the `surreal` binary to `/usr/local/bin/surreal` [Dockerfile:148-148]() and appends configuration to the main `supervisord.conf` to enable the SurrealDB process [Dockerfile:153-153]().

Sources: [Dockerfile:1-158]()

---

## Service Orchestration & Code Entity Mapping

Process management is handled by `supervisord`, which ensures services start in the correct order and auto-restart on failure according to `supervisord.conf`.

### Process Management Configuration

| Program | Command | Priority | Role |
|---------|---------|----------|------|
| `surrealdb` | Embedded `surreal start` binary | 5 | Embedded Database |
| `api` | `uv run --no-sync uvicorn api.main:app --host %(ENV_API_HOST)s --port 5055` [supervisord.conf:12-12]() | 10 | FastAPI Backend |
| `worker` | `uv run --no-sync surreal-commands-worker --import-modules commands` [supervisord.conf:25-25]() | 20 | Background Jobs |
| `frontend` | `bash -c "/app/scripts/wait-for-api.sh && node server.js"` [supervisord.conf:39-39]() | 30 | Next.js Frontend |

### Startup Sequence & Code Mapping

```mermaid
graph TD
subgraph Initialization["Container Entrypoint"]
    Entry["/app/scripts/docker-entrypoint.sh"]
    Supervisord["/usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf"]
    Entry --> Supervisord
end

subgraph SupervisordPrograms["supervisord.conf Programs"]
    P1["program:api<br/>api.main:app"]
    P2["program:worker<br/>surreal-commands-worker"]
    P3["program:frontend<br/>wait-for-api.sh & server.js"]
end

Supervisord --> P1
Supervisord --> P2
Supervisord --> P3

P3 -->|"Executes"| WaitScript["scripts/wait-for-api.sh"]
WaitScript -->|"Polls HTTP /health"| FastAPIEndpoint["api.main:app<br/>GET /health"]
```

Sources: [Dockerfile:140-141](), [supervisord.conf:1-50]()

---

## Configuration Reference

### Environment Variables

The single-container deployment requires specific environment variable values due to its embedded architecture.

| Variable | Purpose | Value for Single-Container |
|----------|---------|----------------------------|
| `OPEN_NOTEBOOK_ENCRYPTION_KEY` | Credential encryption | User-defined secret [docs/1-INSTALLATION/single-container.md:17-17]() |
| `SURREAL_URL` | DB Connection | `ws://localhost:8000/rpc` [docs/1-INSTALLATION/single-container.md:18-18]() |
| `SURREAL_USER` | DB Username | `root` [docs/1-INSTALLATION/single-container.md:19-19]() |
| `SURREAL_PASSWORD` | DB Password | `root` [docs/1-INSTALLATION/single-container.md:19-19]() |
| `TIKTOKEN_CACHE_DIR` | Offline tokenization | `/app/tiktoken-cache` [Dockerfile:105-105]() |
| `API_HOST` | API binding | `0.0.0.0` [Dockerfile:107-107]() |
| `FRONTEND_BIND_HOST` | Next.js binding | `0.0.0.0` (default) [supervisord.conf:39-39]() |

### Volume Persistence

To avoid data loss, two specific paths must be mounted as persistent volumes:
1. `/app/data`: Stores application data, such as notebook assets and source files [Dockerfile:119-119](), [docs/1-INSTALLATION/single-container.md:16-16]().
2. `/mydata`: Stores the SurrealDB RocksDB database files [Dockerfile:151-151](), [docs/1-INSTALLATION/single-container.md:16-16]().

Sources: [Dockerfile:103-151](), [docs/1-INSTALLATION/single-container.md:1-92]()

---

# Page: Multi-Container Deployment

# Multi-Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [examples/README.md](examples/README.md)
- [examples/docker-compose-full-local.yml](examples/docker-compose-full-local.yml)
- [examples/docker-compose-ollama.yml](examples/docker-compose-ollama.yml)
- [examples/docker-compose-speaches.yml](examples/docker-compose-speaches.yml)
- [examples/easypanel/README.md](examples/easypanel/README.md)
- [examples/easypanel/index.ts](examples/easypanel/index.ts)
- [examples/easypanel/meta.yaml](examples/easypanel/meta.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document covers the multi-container deployment architecture using Docker Compose, where Open Notebook is deployed as separate cooperating services. This is the **recommended production deployment method** as it provides separation of concerns, independent service scaling, and easier maintenance [docker-compose.yml:1-62]().

The multi-container setup utilizes separate images for the database and the application, allowing for robust persistence and the optional integration of local AI providers like Ollama or Speaches [examples/docker-compose-ollama.yml:1-12](), [examples/docker-compose-full-local.yml:1-27](). For simplified deployments on platforms requiring a single image, see [Single-Container Deployment](10.2).

Sources: [docker-compose.yml:1-62](), [examples/docker-compose-ollama.yml:1-12](), [examples/docker-compose-full-local.yml:1-27]()

## Architecture Overview

The multi-container deployment separates Open Notebook into three primary services: the application container (`open_notebook`), the database container (`surrealdb`), and optional AI model containers (`ollama`, `speaches`) [docker-compose.yml:1-62](), [examples/docker-compose-ollama.yml:13-63](), [examples/docker-compose-full-local.yml:28-98]().

### Multi-Container Service Architecture

```mermaid
graph TB
    subgraph "Docker Network: default"
        subgraph "open_notebook Container [lfnovo/open_notebook:v1-latest]"
            api["FastAPI<br/>:5055"]
            frontend["Next.js<br/>:8502"]
        end
        
        subgraph "surrealdb Container [surrealdb/surrealdb:v2]"
            db["SurrealDB Server<br/>:8000<br/>rocksdb engine"]
        end
        
        subgraph "ollama Container Optional [ollama/ollama:latest]"
            ollama_api["Ollama API<br/>:11434"]
            ollama_models["Model Storage<br/>/root/.ollama"]
            ollama_api --- ollama_models
        end

        subgraph "speaches Container Optional [ghcr.io/speaches-ai/speaches:latest-cpu]"
            speaches_api["Speaches API<br/>:8969"]
            speaches_cache["HuggingFace Cache<br/>/home/ubuntu/.cache/huggingface/hub"]
            speaches_api --- speaches_cache
        end
        
        api -->|"SURREAL_URL<br/>ws://surrealdb:8000/rpc"| db
        api -->|"OLLAMA_API_BASE<br/>http://ollama:11434"| ollama_api
        api -->|"SPEACHES_API_BASE<br/>http://speaches:8969"| speaches_api
    end
    
    subgraph "Host Volumes"
        notebook_vol["./notebook_data<br/>/app/data"]
        surreal_vol["./surreal_data<br/>/mydata"]
        ollama_vol["ollama_models<br/>/root/.ollama"]
        speaches_vol["hf-hub-cache<br/>/home/ubuntu/.cache/huggingface/hub"]
    end
    
    subgraph "Host Ports"
        port_8502["localhost:8502<br/>Web UI"]
        port_5055["localhost:5055<br/>REST API"]
        port_8000["localhost:8000<br/>Database"]
        port_11434["localhost:11434<br/>Ollama"]
        port_8969["localhost:8969<br/>Speaches"]
    end
    
    open_notebook -->|bind mount| notebook_vol
    surrealdb -->|bind mount| surreal_vol
    ollama -->|bind mount| ollama_vol
    speaches -->|bind mount| speaches_vol
    
    port_8502 --> frontend
    port_5055 --> api
    port_8000 --> db
    port_11434 --> ollama_api
    port_8969 --> speaches_api
```
Sources: [docker-compose.yml:1-62](), [examples/docker-compose-ollama.yml:13-63](), [examples/docker-compose-full-local.yml:28-98]()

## Core Services

### SurrealDB Service
The `surrealdb` service runs the multi-model database. It uses the RocksDB storage engine for persistent data and supports experimental GraphQL features [docker-compose.yml:10-22]().

*   **Image:** `surrealdb/surrealdb:v2` [docker-compose.yml:3-3]()
*   **Command:** `start --log info --user ${SURREAL_USER:-root} --pass ${SURREAL_PASSWORD:-root} rocksdb:/mydata/mydatabase.db` [docker-compose.yml:10-10]()
*   **Ports:** `127.0.0.1:8000:8000` (bound to localhost by default for security) [docker-compose.yml:18-18]()
*   **Volumes:** `./surreal_data:/mydata` [docker-compose.yml:20-20]()
*   **Environment:** `SURREAL_EXPERIMENTAL_GRAPHQL=true` [docker-compose.yml:22-22]()

Sources: [docker-compose.yml:1-25]()

### Open Notebook Application Service
The `open_notebook` service is the core application container. It includes the FastAPI backend, a background worker, and the Next.js frontend. It is configured via environment variables to connect to the `surrealdb` service [docker-compose.yml:26-62]().

1.  **API**: The FastAPI backend serves the REST API on port 5055 [docker-compose.yml:30-30]().
2.  **Worker**: A background task processor that consumes jobs from the SurrealDB-backed queue.
3.  **Frontend**: The Next.js server running on port 8502 [docker-compose.yml:29-29]().

*   **Image:** `lfnovo/open_notebook:v1-latest` [docker-compose.yml:27-27]()
*   **Ports:** `8502:8502` (Web UI), `5055:5055` (REST API) [docker-compose.yml:29-30]()
*   **Environment:**
    *   `OPEN_NOTEBOOK_ENCRYPTION_KEY`: Required secret for encrypting API keys [docker-compose.yml:34-34]()
    *   `SURREAL_URL`: `ws://surrealdb:8000/rpc` [docker-compose.yml:39-39]()
    *   `SURREAL_USER`, `SURREAL_PASSWORD`, `SURREAL_NAMESPACE`, `SURREAL_DATABASE` [docker-compose.yml:40-43]()
    *   Optional: `OPEN_NOTEBOOK_ENABLE_DOCLING`, `OPEN_NOTEBOOK_ENABLE_CRAWL4AI`, `CRAWL4AI_API_URL`, `OPEN_NOTEBOOK_WORKER_MAX_TASKS` [docker-compose.yml:45-56]()
*   **Volumes:** `./notebook_data:/app/data` [docker-compose.yml:58-58]()
*   **Dependencies:** `surrealdb` [docker-compose.yml:59-60]()

Sources: [docker-compose.yml:26-62]()

### Optional AI Services
For users seeking privacy or cost-reduction, the deployment can include local AI providers. These are typically defined in separate `docker-compose` files in the `examples/` directory, such as `examples/docker-compose-ollama.yml` and `examples/docker-compose-full-local.yml` [examples/README.md:11-64]().

#### Ollama Service
Integrates local LLM inference and embeddings [examples/docker-compose-ollama.yml:1-5]().

*   **Image:** `ollama/ollama:latest` [examples/docker-compose-ollama.yml:30-30]()
*   **Ports:** `11434:11434` [examples/docker-compose-ollama.yml:31-31]()
*   **Volumes:** `ollama_models:/root/.ollama` [examples/docker-compose-ollama.yml:34-34]()
*   **Open Notebook Configuration:** `OLLAMA_API_BASE=http://ollama:11434` [examples/docker-compose-ollama.yml:55-55]()

Sources: [examples/docker-compose-ollama.yml:29-63]()

#### Speaches Service
Integrates local Text-to-Speech (TTS) and Speech-to-Text (STT) capabilities [examples/docker-compose-full-local.yml:2-6]().

*   **Image:** `ghcr.io/speaches-ai/speaches:latest-cpu` [examples/docker-compose-full-local.yml:62-62]()
*   **Container Name:** `speaches` [examples/docker-compose-full-local.yml:63-63]()
*   **Ports:** `8969:8000` [examples/docker-compose-full-local.yml:65-65]()
*   **Volumes:** `hf-hub-cache:/home/ubuntu/.cache/huggingface/hub` [examples/docker-compose-full-local.yml:66-66]()
*   **Open Notebook Configuration:** The Speaches service is typically configured via the UI as an "OpenAI-Compatible" provider, with the Base URL pointing to `http://speaches:8969/v1` [examples/docker-compose-full-local.yml:133-138]().

Sources: [examples/docker-compose-full-local.yml:61-71]()

## Network and Data Flow

Communication between services happens over the Docker internal network. The `open_notebook` service connects to `surrealdb` using `ws://surrealdb:8000/rpc` [docker-compose.yml:39-39](). If Ollama is enabled, `open_notebook` connects to it via `http://ollama:11434` [examples/docker-compose-ollama.yml:55-55](). Similarly, Speaches is accessed via `http://speaches:8969` [examples/docker-compose-full-local.yml:133-138]().

### Code Entity Data Flow

```mermaid
graph LR
    subgraph "Frontend Next.js"
        UI["ReactComponents"]
        API_Client["apiClient Axios"]
    end

    subgraph "Backend FastAPI"
        Router["api.main:app"]
        Repo["open_notebook.database.repository"]
        ModelManager["esperanto.ModelManager"]
    end

    subgraph "Worker surreal-commands"
        JobQueue["surreal-commands-worker"]
        Cmds["commands/ module"]
    end

    subgraph "Database SurrealDB"
        SDB["surrealdb:8000 rocksdb:/mydata/mydatabase.db"]
    end

    subgraph "Ollama Optional"
        OllamaAPI["ollama:11434 Ollama API"]
    end

    subgraph "Speaches Optional"
        SpeachesAPI["speaches:8969 Speaches API"]
    end

    UI --> API_Client
    API_Client --> Router
    Router --> Repo
    Router --> ModelManager
    Repo -->|"SURREAL_URL ws://surrealdb:8000/rpc"| SDB
    JobQueue -->|"SURREAL_URL ws://surrealdb:8000/rpc"| SDB
    JobQueue --> Cmds
    ModelManager -->|"OLLAMA_API_BASE http://ollama:11434"| OllamaAPI
    ModelManager -->|"OpenAI-Compatible http://speaches:8969/v1"| SpeachesAPI
```
Sources: [docker-compose.yml:39-39](), [examples/docker-compose-ollama.yml:55-55](), [examples/docker-compose-full-local.yml:133-138]()

## Configuration and Environment

Multi-container deployment relies on a `.env` file or environment variables in the `docker-compose.yml` to link services and secure the instance [.env.example:1-12]().

### Key Environment Variables

| Variable | Purpose | Default / Example |
| :--- | :--- | :--- |
| `OPEN_NOTEBOOK_ENCRYPTION_KEY` | **Required**: Key for encrypting API credentials [docker-compose.yml:34-34]() | `change-me-to-a-secret-string` |
| `SURREAL_URL` | WebSocket URL for the database connection [docker-compose.yml:39-39]() | `ws://surrealdb:8000/rpc` |
| `SURREAL_USER` | Database root username [docker-compose.yml:40-40]() | `root` |
| `SURREAL_PASSWORD` | Database root password [docker-compose.yml:41-41]() | `root` |
| `OLLAMA_API_BASE` | Endpoint for local Ollama service [examples/docker-compose-ollama.yml:55-55]() | `http://ollama:11434` |
| `OPEN_NOTEBOOK_ENABLE_DOCLING` | Enables Docling engine for OCR and image sources [docker-compose.yml:48-48]() | `true` / `false` |
| `OPEN_NOTEBOOK_ENABLE_CRAWL4AI` | Enables local Crawl4AI for web scraping [docker-compose.yml:49-49]() | `true` / `false` |
| `CRAWL4AI_API_URL` | URL for a remote Crawl4AI server [docker-compose.yml:50-50]() | `http://crawl4ai:11235` |
| `OPEN_NOTEBOOK_WORKER_MAX_TASKS` | Max concurrent background tasks for the worker [docker-compose.yml:53-56]() | `5` |

Sources: [docker-compose.yml:31-62](), [examples/docker-compose-ollama.yml:43-56]()

## Deployment Steps

1.  **Download Configuration**: Obtain the desired `docker-compose.yml` (e.g., default or `examples/docker-compose-ollama.yml`, `examples/docker-compose-full-local.yml`) from the repository [examples/README.md:109-121]().
2.  **Initialize Environment**: Create a `.env` file in the same directory as `docker-compose.yml`. Set a secure `OPEN_NOTEBOOK_ENCRYPTION_KEY` and optionally override `SURREAL_USER`/`SURREAL_PASSWORD` [.env.example:8-23]().
3.  **Start Services**: Run `docker compose up -d` from the directory containing `docker-compose.yml` [examples/README.md:117-120]().
4.  **Verify Health**:
    *   Web UI: Access `http://localhost:8502` in a browser [docker-compose.yml:29-29]().
    *   API: The API is exposed on `http://localhost:5055` [docker-compose.yml:30-30]().
    *   Database: SurrealDB is exposed on `http://127.0.0.1:8000` for local debugging [docker-compose.yml:18-18]().
    *   Ollama (if enabled): `http://localhost:11434` [examples/docker-compose-ollama.yml:31-31]().
    *   Speaches (if enabled): `http://localhost:8969` [examples/docker-compose-full-local.yml:65-65]().

Sources: [docker-compose.yml:1-62](), [examples/docker-compose-ollama.yml:1-12](), [examples/docker-compose-full-local.yml:1-27]()

## Volume Persistence

To ensure data persistence across container restarts and updates, several host volumes are configured:
*   `./surreal_data:/mydata`: Persists the SurrealDB database files [docker-compose.yml:19-20]().
*   `./notebook_data:/app/data`: Persists uploaded files, documents, and processed assets for the `open_notebook` service [docker-compose.yml:57-58]().
*   `ollama_models:/root/.ollama`: Persists downloaded Ollama models [examples/docker-compose-ollama.yml:33-34]().
*   `hf-hub-cache:/home/ubuntu/.cache/huggingface/hub`: Persists HuggingFace models for Speaches [examples/docker-compose-full-local.yml:66-66]().

Sources: [docker-compose.yml:1-62](), [examples/docker-compose-ollama.yml:29-63](), [examples/docker-compose-full-local.yml:28-98]()

---

# Page: Docker Build System

# Docker Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [supervisord.conf](supervisord.conf)

</details>



This page documents the Docker build system used to package Open Notebook into distributable container images. It covers the multi-stage build architecture, Makefile build targets, supervisord process orchestration, caching strategies, and multi-platform support.

For information about deploying the built images, see [Quick Start Guide](), [Single-Container Deployment](), and [Multi-Container Deployment]().

Sources: [Dockerfile:1-158](), [Makefile:1-196]()

---

## Build Architecture Overview

Open Notebook uses a **multi-stage Docker build** strategy defined in the root `Dockerfile` to produce optimized runtime images [Dockerfile:1-158](). The build system creates two image variants:

| Variant | Dockerfile Target | Use Case | Size Impact |
|---------|-------------------|----------|-------------|
| **Regular** | `runtime` | Multi-container deployment with external SurrealDB | Smaller (~1.5GB) |
| **Single** | `single` | All-in-one deployment with embedded SurrealDB | Larger (~1.8GB) |

Both variants support **multi-platform builds** for `linux/amd64` and `linux/arm64` architectures via `docker buildx` [Makefile:14-14]().

**Multi-Stage Build Architecture**

```mermaid
graph TD
    subgraph "Stage 1: Frontend Builder (frontend-builder)"
        FB_Node["FROM node:22-slim AS frontend-builder"]
        FB_CopyDeps["COPY frontend/package.json frontend/package-lock.json"]
        FB_NpmConfig["RUN npm config set registry ..."]
        FB_NpmCi["RUN npm ci (with retries)"]
        FB_CopySrc["COPY frontend/ ./"]
        FB_Build["RUN npm run build"]
        FB_Output["Output: /app/frontend/.next/standalone"]
        FB_Node --> FB_CopyDeps --> FB_NpmConfig --> FB_NpmCi --> FB_CopySrc --> FB_Build --> FB_Output
    end

    subgraph "Stage 2: Backend Builder (backend-builder)"
        BB_Python["FROM python:3.12-slim-trixie AS backend-builder"]
        BB_AptGet["RUN apt-get install build-essential"]
        BB_CopyUv["COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/"]
        BB_CopyDeps["COPY pyproject.toml uv.lock open_notebook/__init__.py"]
        BB_UvSync["RUN uv sync --frozen --no-dev"]
        BB_Tiktoken["RUN tiktoken.get_encoding('o200k_base')"]
        BB_Output["Output: /app/.venv, /app/tiktoken-cache"]
        BB_Python --> BB_AptGet --> BB_CopyUv --> BB_CopyDeps --> BB_UvSync --> BB_Tiktoken --> BB_Output
    end

    subgraph "Stage 3: SurrealDB Binary (surreal-binary)"
        SB_Surreal["FROM surrealdb/surrealdb:v2 AS surreal-binary"]
        SB_Output["Output: /surreal"]
        SB_Surreal --> SB_Output
    end

    subgraph "Stage 4: Shared Runtime Base (runtime-base)"
        RB_Python["FROM python:3.12-slim-trixie AS runtime-base"]
        RB_AptGet["RUN apt-get install ffmpeg supervisor curl nodejs"]
        RB_CopyUv["COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/"]
        RB_CopyVenv["COPY --from=backend-builder /app/.venv /app/.venv"]
        RB_CopySrc["COPY . /app"]
        RB_CopyTiktoken["COPY --from=backend-builder /app/tiktoken-cache /app/tiktoken-cache"]
        RB_CopyFrontend["COPY --from=frontend-builder /app/frontend/.next/standalone ..."]
        RB_EnvVars["ENV UV_NO_SYNC=1 VIRTUAL_ENV=/app/.venv TIKTOKEN_CACHE_DIR=..."]
        RB_Mkdir["RUN mkdir -p /app/data /var/log/supervisor"]
        RB_CopySupervisord["COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf"]
        RB_Expose["EXPOSE 8502 5055"]
        RB_Entrypoint["ENTRYPOINT /app/scripts/docker-entrypoint.sh"]
        RB_Cmd["CMD /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf"]

        RB_Python --> RB_AptGet --> RB_CopyUv --> RB_CopyVenv --> RB_CopySrc --> RB_CopyTiktoken --> RB_CopyFrontend --> RB_EnvVars --> RB_Mkdir --> RB_CopySupervisord --> RB_Expose --> RB_Entrypoint --> RB_Cmd
    end

    subgraph "Stage 5: Single-Container Variant (single)"
        S_Base["FROM runtime-base AS single"]
        S_CopySurreal["COPY --from=surreal-binary /surreal /usr/local/bin/surreal"]
        S_Mkdir["RUN mkdir -p /mydata"]
        S_AppendSupervisord["RUN cat /app/supervisord.surrealdb.conf >> /etc/supervisor/conf.d/supervisord.conf"]
        S_Base --> S_CopySurreal --> S_Mkdir --> S_AppendSupervisord
    end

    subgraph "Stage 6: Regular Multi-Container Variant (runtime)"
        R_Base["FROM runtime-base AS runtime"]
    end

    FB_Output -- "Copies frontend standalone artifacts" --> RB_CopyFrontend
    BB_Output -- "Copies Python venv and tiktoken cache" --> RB_CopyVenv
    BB_Output -- "Copies Python venv and tiktoken cache" --> RB_CopyTiktoken
    SB_Output -- "Copies SurrealDB binary" --> S_CopySurreal
```
Sources: [Dockerfile:1-158]()

---

## Multi-Stage Build Process

### Builder Stages

The builder stages compile and assemble dependencies independently. They use `node:22-slim` for the frontend (`frontend-builder`) and `python:3.12-slim-trixie` for the backend (`backend-builder`) [Dockerfile:8-8](), [Dockerfile:31-31](). 

A critical optimization in `backend-builder` is pre-downloading the `tiktoken` encoding (`o200k_base`) into `/app/tiktoken-cache` so that the application functions properly in air-gapped or offline environments [Dockerfile:57-63]().

**Builder Data Flow and Caching:**

```mermaid
graph LR
    subgraph "frontend-builder"
        FB_Deps["frontend/package.json<br/>frontend/package-lock.json"] --> FB_NpmCi["npm ci<br/>(with retry loop)"]
        FB_Src["frontend/"] --> FB_NpmBuild["npm run build"]
        FB_NpmCi --> FB_NpmBuild
        FB_NpmBuild --> FB_Output[".next/standalone<br/>.next/static<br/>public"]
    end

    subgraph "backend-builder"
        BB_Deps["pyproject.toml<br/>uv.lock"] --> BB_UvSync["uv sync<br/>--frozen --no-dev"]
        BB_UvSync --> BB_Venv["/app/.venv"]
        BB_Venv --> BB_Tiktoken["tiktoken.get_encoding('o200k_base')"]
        BB_Tiktoken --> BB_Cache["/app/tiktoken-cache"]
    end
```

**Builder Stage Configuration & Caching Strategies:**

| Layer / Target | Command / Tool | Caching Strategy |
|----------------|----------------|------------------|
| Frontend Dependencies | `npm ci` [Dockerfile:20-24]() | Configured with retries (up to 5 attempts) to survive transient network issues on QEMU/arm64 emulated builds [Dockerfile:13-24]() |
| Backend Dependencies | `uv sync --frozen --no-dev` [Dockerfile:55-55]() | Uses `uv` for lightning-fast wheel installation, cached until `pyproject.toml` or `uv.lock` changes [Dockerfile:51-55]() |
| Tokenizer Cache | `tiktoken.get_encoding('o200k_base')` [Dockerfile:63-63]() | Stored in `/app/tiktoken-cache` outside `/app/data/` so user volume mounts do not mask it [Dockerfile:57-60]() |

Sources: [Dockerfile:7-63]()

### Runtime Stage and Caching Strategy

The shared runtime stage (`runtime-base`) consolidates artifacts from builders, installing system runtimes (`ffmpeg`, `supervisor`, `curl`, and Node.js 22.x LTS) [Dockerfile:69-80]().

To persist heavy optional runtimes (such as Docling ML models, Crawl4AI local Chromium browsers, and `uv` wheel caches) across container restarts and upgrades, key cache paths are explicitly redirected under the user-mounted data directory [Dockerfile:109-116]().

**Runtime Environment Caching Directories:**

| Environment Variable | Path Inside Container | Purpose |
|----------------------|-----------------------|---------|
| `UV_CACHE_DIR` | `/app/data/.cache/uv` | Caches downloaded wheels for opt-in dependencies [Dockerfile:114-114]() |
| `PLAYWRIGHT_BROWSERS_PATH` | `/app/data/.cache/playwright` | Caches Chromium binaries for web extraction [Dockerfile:115-115]() |
| `HF_HOME` | `/app/data/.cache/huggingface` | Caches Docling and Hugging Face ML models [Dockerfile:116-116]() |

Sources: [Dockerfile:69-142]()

---

## Build Variants

### Regular Build (`runtime` target)

The regular image target is designed for multi-container architectures where SurrealDB runs as a separate companion container [Dockerfile:157-158](). 

**Process Orchestration (`supervisord.conf`):**

```mermaid
graph TD
    subgraph "supervisord [supervisord.conf]"
        S["supervisord<br/>nodaemon=true"]
        
        API["program:api<br/>priority=10<br/>uvicorn api.main:app"]
        WORKER["program:worker<br/>priority=20<br/>surreal-commands-worker"]
        FRONTEND["program:frontend<br/>priority=30<br/>wait-for-api.sh && node server.js"]
        
        S --> API
        S --> WORKER
        S --> FRONTEND
    end
    
    API --> FastAPI["FastAPI Server<br/>Port 5055"]
    WORKER --> TaskWorker["Background Command Worker"]
    FRONTEND --> NextServer["Next.js Standalone Server<br/>Port 8502"]
```
Sources: [supervisord.conf:1-50]()

### Single-Container Build (`single` target)

The single-container variant bundles the official SurrealDB binary directly inside the container image [Dockerfile:147-148]().

**Key Differences:**

| Aspect | Regular Build (`runtime`) | Single-Container Build (`single`) |
|--------|---------------------------|-----------------------------------|
| SurrealDB Source | External Docker service | Copied from `surrealdb/surrealdb:v2` [Dockerfile:147-148]() |
| Supervisord config | `supervisord.conf` [Dockerfile:123-123]() | `supervisord.conf` + appended `supervisord.surrealdb.conf` [Dockerfile:154-154]() |
| Process Count | 3 (`api`, `worker`, `frontend`) [supervisord.conf:11-50]() | 4 (`surrealdb`, `api`, `worker`, `frontend`) [supervisord.conf:11-50](), [supervisord.surrealdb.conf:1-13]() |
| Database Storage | External database connection | Local RocksDB instance stored in `/mydata/` [Dockerfile:151-152]() |

Sources: [Dockerfile:144-158](), [supervisord.conf:1-50]()

---

## Makefile Build Targets

The `Makefile` exposes standardized automation commands for building, tagging, and releasing Open Notebook images across registries (`lfnovo/open_notebook` and `ghcr.io/lfnovo/open-notebook`) [Makefile:1-196]().

**Makefile Build Workflow:**

```mermaid
graph TD
    subgraph "Makefile Targets"
        PREP["make docker-buildx-prepare"] --> BUILD_PUSH["make docker-push / docker-push-latest"]
        VERSION["pyproject.toml (VERSION)"] --> LOCAL["make docker-build-local"]
        VERSION --> BUILD_PUSH
        
        LOCAL --> LocalDocker["Builds lfnovo/open_notebook:local"]
        BUILD_PUSH --> MultiPlatform["Builds linux/amd64,linux/arm64 via Buildx"]
    end
```
Sources: [Makefile:1-147]()

### Key Makefile Commands

- **`docker-buildx-prepare`**: Initializes or reuses a multi-platform Docker Buildx builder instance named `multi-platform-builder` [Makefile:33-36]().
- **`docker-build-local`**: Builds the production image for the local host architecture and tags it as `:local` and `:${VERSION}` [Makefile:69-76]().
- **`docker-push`**: Builds and pushes versioned multi-platform images (`:${VERSION}` and `:${VERSION}-single`) to both Docker Hub and GitHub Container Registry (GHCR) without updating `latest` tags [Makefile:79-105]().
- **`docker-push-latest`**: Updates the `v1-latest` and `v1-latest-single` tags to point to the current project version [Makefile:107-137]().
- **`release-test`**: Runs automated release integration tests against specified tags [Makefile:51-56]().

Sources: [Makefile:1-196]()

---

## Supervisord Configuration & Lifecycle

Supervisord manages all runtime processes inside the container with `nodaemon=true` [supervisord.conf:5-6](). 

### Process Priority and Startup Order

1. **SurrealDB** (`priority=5`, Single-container only): Starts the database instance first [supervisord.surrealdb.conf:11-11]().
2. **API Backend** (`priority=10`): Launches `uvicorn api.main:app` bound to `API_HOST` on port `5055` [supervisord.conf:11-21]().
3. **Background Worker** (`priority=20`): Launches `surreal-commands-worker` to process asynchronous tasks and jobs [supervisord.conf:22-34]().
4. **Frontend Server** (`priority=30`): Executes `wait-for-api.sh` to poll the API health endpoint before booting the Next.js standalone server on port `8502` [supervisord.conf:35-50]().

Sources: [supervisord.conf:1-50]()

---

# Page: Environment Variables & Configuration

# Environment Variables & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONFIGURATION.md](CONFIGURATION.md)
- [docs/5-CONFIGURATION/advanced.md](docs/5-CONFIGURATION/advanced.md)
- [docs/5-CONFIGURATION/environment-reference.md](docs/5-CONFIGURATION/environment-reference.md)
- [docs/5-CONFIGURATION/reverse-proxy.md](docs/5-CONFIGURATION/reverse-proxy.md)
- [docs/6-TROUBLESHOOTING/faq.md](docs/6-TROUBLESHOOTING/faq.md)
- [frontend/src/lib/types/config.ts](frontend/src/lib/types/config.ts)
- [open_notebook/config.py](open_notebook/config.py)

</details>



This page provides a comprehensive technical reference for configuring Open Notebook through environment variables, covering loading precedence, security keys, database parameters, network options, AI timeouts, background worker tuning, and local data directory paths.

## Purpose and Scope

Open Notebook relies heavily on environment variables for container orchestration, security credential encryption, external database connectivity, and backend tuning. This reference details how variables are resolved, their default values, code linkages, and validation patterns across the FastAPI backend, background worker, and frontend services.

Sources: [docs/5-CONFIGURATION/environment-reference.md:1-5](), [open_notebook/config.py:1-47]()

---

## 1. Configuration Loading Hierarchy & Precedence

Open Notebook uses a multi-layered configuration resolution strategy. Settings are loaded according to the following precedence order (highest to lowest):

1. **Environment variables** — Directly exported in the shell or injected via container environment blocks [docs/5-CONFIGURATION/environment-reference.md:7-17]().
2. **Docker secrets** — Variables utilizing the `_FILE` suffix (e.g., `OPEN_NOTEBOOK_ENCRYPTION_KEY_FILE`) pointing to secret files [docs/5-CONFIGURATION/environment-reference.md:45]().
3. **`.env` files** — Loaded from the project root via `python-dotenv` [pyproject.toml:38]().
4. **Hardcoded defaults** — Defined in application code (e.g., `open_notebook/config.py`) [open_notebook/config.py:1-47]().

Title: Configuration Loading and Validation Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        Env["Shell Environment / docker-compose.yml"]
        SecretFiles["Docker Secrets Files (_FILE)"]
        DotEnv[".env File"]
    end

    subgraph "Code Entity Space"
        Loader["python-dotenv / os.environ"]
        ConfigPy["open_notebook/config.py<br/>ensure_llm_timeout_default()"]
        MainLifespan["api/main.py<br/>lifespan startup handler"]
    end

    Env --> Loader
    SecretFiles --> Loader
    DotEnv --> Loader
    Loader --> ConfigPy
    ConfigPy --> MainLifespan
```

Sources: [docs/5-CONFIGURATION/environment-reference.md:7-24](), [open_notebook/config.py:41-47](), [api/main.py:137-162]()

---

## 2. Security & Access Control

Security variables govern credential encryption keys, administrative passwords, and Cross-Origin Resource Sharing (CORS) limits.

| Variable | Default | Read by | Description |
| :--- | :--- | :--- | :--- |
| `OPEN_NOTEBOOK_ENCRYPTION_KEY` | None | API + Worker | Secret used via PBKDF2 to encrypt AI provider API keys in SurrealDB [docs/5-CONFIGURATION/environment-reference.md:44](). |
| `OPEN_NOTEBOOK_ENCRYPTION_KEY_FILE` | None | API + Worker | Path to a file containing the encryption key for Docker secrets [docs/5-CONFIGURATION/environment-reference.md:45](). |
| `OPEN_NOTEBOOK_PASSWORD` | None | API | Password for UI and REST API authentication; unset disables authentication [docs/5-CONFIGURATION/environment-reference.md:46](). |
| `OPEN_NOTEBOOK_PASSWORD_FILE` | None | API | Path to a file holding the administrative password [docs/5-CONFIGURATION/environment-reference.md:47](). |
| `CORS_ORIGINS` | `*` | API | Comma-separated list of origins permitted to call the API endpoints [docs/5-CONFIGURATION/environment-reference.md:48](). |

Sources: [docs/5-CONFIGURATION/environment-reference.md:40-49]()

---

## 3. Database (SurrealDB) Configuration

SurrealDB connection properties must be configured consistently between the FastAPI API service and the background worker queue (`surreal-commands`).

| Variable | Default (API / Worker) | Read by | Description |
| :--- | :--- | :--- | :--- |
| `SURREAL_URL` | Built from address/port | API + Worker | WebSocket connection URL (e.g., `ws://surrealdb:8000/rpc`) [docs/5-CONFIGURATION/environment-reference.md:58](). |
| `SURREAL_USER` | None / `test` | API + Worker | Database authentication username [docs/5-CONFIGURATION/environment-reference.md:59](). |
| `SURREAL_PASSWORD` | `root` / `test` | API + Worker | Database authentication password [docs/5-CONFIGURATION/environment-reference.md:60](). |
| `SURREAL_NAMESPACE` | `open_notebook` / `test` | API + Worker | SurrealDB namespace identifier [docs/5-CONFIGURATION/environment-reference.md:61](). |
| `SURREAL_DATABASE` | `open_notebook` / `test` | API + Worker | SurrealDB database identifier [docs/5-CONFIGURATION/environment-reference.md:62](). |

Sources: [docs/5-CONFIGURATION/environment-reference.md:52-65]()

---

## 4. Network, Ports & URLs

Network bindings and URL routing configuration control how the frontend, API, and reverse proxies communicate.

| Variable | Default | Read by | Description |
| :--- | :--- | :--- | :--- |
| `API_URL` | Auto-detected | Frontend | Public API URL reached by the browser [docs/5-CONFIGURATION/environment-reference.md:74](). |
| `INTERNAL_API_URL` | `http://localhost:5055` | Frontend | Internal proxy target where Next.js forwards `/api/*` traffic [docs/5-CONFIGURATION/environment-reference.md:76](). |
| `API_HOST` | `0.0.0.0` (Image) / `127.0.0.1` (Source) | API | Network interface for Uvicorn to bind to [docs/5-CONFIGURATION/environment-reference.md:77](). |
| `API_PORT` | `5055` | API | Port utilized when running from source via `run_api.py` [docs/5-CONFIGURATION/environment-reference.md:78](). |
| `FRONTEND_BIND_HOST` | `0.0.0.0` | Container | Network interface for the Next.js server instance inside containers [docs/5-CONFIGURATION/environment-reference.md:80](). |

Sources: [docs/5-CONFIGURATION/environment-reference.md:70-80](), [docs/5-CONFIGURATION/reverse-proxy.md:7-15]()

---

## 5. Content Processing, Chunking & AI Model Configuration

AI inference timeouts, embedding parameters, chunk sizes, and extraction engine credentials are managed through dedicated environment variables.

### Timeouts and Batch Sizes

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ESPERANTO_LLM_TIMEOUT` | `180` | LLM invocation timeout in seconds [open_notebook/config.py:38](). Automatically injected by `ensure_llm_timeout_default()` if unset [open_notebook/config.py:41-47](). |
| `ESPERANTO_TTS_TIMEOUT` | `300` | Text-to-speech generation timeout in seconds [docs/5-CONFIGURATION/advanced.md:32](). |
| `TTS_BATCH_SIZE` | `5` | Parallel text-to-speech request concurrency limit [docs/5-CONFIGURATION/advanced.md:36](). |
| `OPEN_NOTEBOOK_EMBEDDING_BATCH_SIZE` | `50` | Batch size for generating vector embeddings [docs/5-CONFIGURATION/advanced.md:40](). |

Title: LLM Timeout Injection and Application Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["Environment Variable<br/>ESPERANTO_LLM_TIMEOUT"]
    end

    subgraph "Code Entity Space"
        ConfigModule["open_notebook/config.py<br/>ensure_llm_timeout_default()"]
        EsperantoLayer["Esperanto Abstraction Layer<br/>to_langchain()"]
        ModelExec["LLM Provider Call"]
    end

    UserEnv -->|"Read os.environ"| ConfigModule
    ConfigModule -->|"Set default 180s if blank"| EsperantoLayer
    EsperantoLayer -->|"Enforce timeout on SDK"| ModelExec
```

Sources: [open_notebook/config.py:31-47](), [docs/5-CONFIGURATION/advanced.md:25-41]()

### Content Extraction Engines

| Variable | Default | Description |
| :--- | :--- | :--- |
| `FIRECRAWL_API_KEY` | None | API key for Firecrawl advanced web scraping [docs/5-CONFIGURATION/advanced.md:150](). |
| `FIRECRAWL_API_URL` | None | Base URL for self-hosted Firecrawl instances [docs/5-CONFIGURATION/advanced.md:150](). |
| `JINA_API_KEY` | None | Optional Jina AI API key [docs/5-CONFIGURATION/advanced.md:151](). |
| `OPEN_NOTEBOOK_ENABLE_CRAWL4AI` | `false` | Installs Crawl4AI on container startup when set to `true` [docs/5-CONFIGURATION/advanced.md:152](). |
| `OPEN_NOTEBOOK_ENABLE_DOCLING` | `false` | Installs Docling for image and advanced PDF processing on startup [docs/5-CONFIGURATION/advanced.md:153](). |

Sources: [docs/5-CONFIGURATION/advanced.md:146-156]()

---

## 6. Background Worker & Concurrency Settings

Background processing tasks (source parsing, embedding generation, transformation workflows, and podcast generation) are scheduled and executed via the `surreal-commands` job queue.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `OPEN_NOTEBOOK_WORKER_MAX_TASKS` | `5` | Maximum number of concurrent tasks executed by the worker [docs/5-CONFIGURATION/advanced.md:13](). Set to `1` for single-GPU local model setups [docs/5-CONFIGURATION/advanced.md:17](). |
| `SURREAL_COMMANDS_RETRY_ENABLED` | `true` | Enables automatic task retry upon failure [docs/5-CONFIGURATION/environment-reference.md:39]() |
| `SURREAL_COMMANDS_RETRY_MAX_ATTEMPTS` | `3` | Maximum retry attempts for failed jobs [docs/5-CONFIGURATION/environment-reference.md:40]() |

Sources: [docs/5-CONFIGURATION/advanced.md:11-24]()

---

## 7. Data Folders, Caching & Storage Paths

Internal storage paths and cache directories are defined and initialized in `open_notebook/config.py`.

| Variable / Constant | Default Path | Description |
| :--- | :--- | :--- |
| `DATA_FOLDER` | `./data` | Root directory for local state storage [open_notebook/config.py:5](). |
| `LANGGRAPH_CHECKPOINT_FILE` | `./data/sqlite-db/checkpoints.sqlite` | SQLite database file used for LangGraph checkpoints [open_notebook/config.py:10](). |
| `UPLOADS_FOLDER` | `./data/uploads` | Directory for raw uploaded file storage [open_notebook/config.py:13](). |
| `PODCASTS_FOLDER` | `./data/podcasts` | Directory for generated podcast audio files [open_notebook/config.py:19](). |
| `TIKTOKEN_CACHE_DIR` | `./data/tiktoken-cache` | Cache directory for tokenizer encodings [open_notebook/config.py:27](). Overridden by the `TIKTOKEN_CACHE_DIR` environment variable [open_notebook/config.py:23](). |

**Directory Initialization:**
At startup, `open_notebook/config.py` uses `os.makedirs` to ensure all necessary runtime subdirectories exist before services bind [open_notebook/config.py:9, open_notebook/config.py:14, open_notebook/config.py:20, open_notebook/config.py:29]().

Sources: [open_notebook/config.py:4-29]()

---

Sources: [docs/5-CONFIGURATION/environment-reference.md](), [open_notebook/config.py](), [docs/5-CONFIGURATION/advanced.md]()

---

# Page: Service Orchestration & Health Checks

# Service Orchestration & Health Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [scripts/wait-for-api.sh](scripts/wait-for-api.sh)
- [supervisord.conf](supervisord.conf)

</details>



## Purpose and Scope

This document details how Open Notebook orchestrates its multi-service architecture (database, API backend, background worker, and Next.js frontend) across different deployment profiles. It covers process supervision using `supervisord` inside containerized environments [supervisord.conf:1-50](), service startup ordering via priorities [supervisord.conf:18,31,48](), runtime synchronization through the `wait-for-api.sh` script [scripts/wait-for-api.sh:1-25](), and auto-restart behavior.

For high-level deployment strategies, see [Deployment Options Overview](). For image packaging details, see [Docker Build System]().

Sources: [supervisord.conf:1-50](), [scripts/wait-for-api.sh:1-25]()

---

## Orchestration Modes

Open Notebook provides multiple execution modes tailored to development and production targets:

| Mode | Orchestration Mechanism | Primary Configuration Files | Target Environment |
|------|--------------------------|-----------------------------|--------------------|
| **Local Development** | Make tasks & background jobs | `Makefile` [Makefile:176-192]() | Local machine with hot-reload |
| **Multi-Container** | Docker Compose & `supervisord` | `docker-compose.yml`, `supervisord.conf` [supervisord.conf:1-50]() | Production with external SurrealDB |
| **Single-Container** | `supervisord` (bundled DB) | `Dockerfile` [Dockerfile:143-155](), `supervisord.conf` | Standalone deployment with embedded SurrealDB |

Sources: [Dockerfile:143-155](), [Makefile:176-192](), [supervisord.conf:1-50]()

---

## Supervisord Process Management

### Configuration Variants

Process supervision is managed via `supervisord`, operating in foreground mode (`nodaemon=true`) with logs channeled directly to standard output [supervisord.conf:5-8](). 

Depending on the container target, `supervisord` configures different program sets:
- **Multi-Container Runtime (`runtime`)**: Manages `api` (priority 10), `worker` (priority 20), and `frontend` (priority 30) [supervisord.conf:11-50]().
- **Single-Container Runtime (`single`)**: Appends an embedded `surrealdb` service (priority 5) to the shared `supervisord.conf` [Dockerfile:143-155]().

Sources: [Dockerfile:143-155](), [supervisord.conf:1-50]()

### Program Specifications

Each service definition inside `supervisord.conf` defines explicit restart thresholds, logging redirection, and command invocation:

- **API Program (`[program:api]`)**: Executes `uvicorn` via `uv run` bound to `API_HOST` on port `5055` [supervisord.conf:11-21]().
- **Worker Program (`[program:worker]`)**: Launches `surreal-commands-worker` using a POSIX shell wrapper to evaluate task concurrency bounds (`OPEN_NOTEBOOK_WORKER_MAX_TASKS`) [supervisord.conf:22-34]().
- **Frontend Program (`[program:frontend]`)**: Runs `wait-for-api.sh` prior to starting the Next.js standalone server on port `8502`, enforcing proper hostname bindings (`FRONTEND_BIND_HOST`) [supervisord.conf:35-50]().

Sources: [supervisord.conf:11-50]()

---

## Priority-Based Startup Ordering

Supervisord starts programs sequentially based on their `priority` integer attributes, ensuring dependent layers initialize only after their prerequisites become active.

```mermaid
sequenceDiagram
    participant Supervisor as "[supervisord]<br/>(supervisord.conf:5)"
    participant SurrealDB as "[program:surrealdb]<br/>(Dockerfile:148)"
    participant API as "[program:api]<br/>(supervisord.conf:11)"
    participant Worker as "[program:worker]<br/>(supervisord.conf:22)"
    participant Frontend as "[program:frontend]<br/>(supervisord.conf:35)"
    participant Script as "wait-for-api.sh<br/>(scripts/wait-for-api.sh:1)"

    Supervisor->>SurrealDB: "Start embedded DB (Single mode)"
    SurrealDB-->>Supervisor: "Ready"
    Supervisor->>API: "Start uvicorn api.main:app"
    API-->>Supervisor: "Listening on port 5055"
    Supervisor->>Worker: "Start surreal-commands-worker"
    Worker-->>Supervisor: "Polling task queue"
    Supervisor->>Frontend: "Execute wait-for-api.sh"
    Frontend->>Script: "Poll GET /health"
    Script->>API: "HTTP GET /health"
    API-->>Script: "200 OK"
    Script-->>Frontend: "Exit 0"
    Frontend->>Frontend: "Start node server.js on port 8502"
```

Sources: [Dockerfile:143-155](), [supervisord.conf:1-50](), [scripts/wait-for-api.sh:1-25]()

---

## Health Check System (`wait-for-api.sh`)

To eliminate race conditions where the Next.js frontend attempts to proxy or query endpoints before FastAPI has initialized, the frontend container executes `/app/scripts/wait-for-api.sh` as part of its startup command [supervisord.conf:39]().

```mermaid
flowchart TD
    Start["Frontend Boot<br/>(supervisord.conf:39)"] --> Exec["Run wait-for-api.sh<br/>(scripts/wait-for-api.sh:1)"]
    Exec --> ReadEnv["Read INTERNAL_API_URL<br/>(scripts/wait-for-api.sh:6)"]
    ReadEnv --> LoopCheck{"Attempt < 60<br/>(scripts/wait-for-api.sh:7)"}
    LoopCheck --> CurlCall["curl -s -f ${INTERNAL_API_URL}/health<br/>(scripts/wait-for-api.sh:14)"]
    CurlCall --> CheckStatus{"HTTP 200?"}
    CheckStatus -->|Yes| Success["Echo API ready<br/>(scripts/wait-for-api.sh:15)"]
    Success --> ExitSuccess["exit 0<br/>(scripts/wait-for-api.sh:16)"]
    ExitSuccess --> NodeStart["node server.js<br/>(supervisord.conf:39)"]
    CheckStatus -->|No| WaitSleep["sleep 5<br/>(scripts/wait-for-api.sh:20)"]
    WaitSleep --> Incr["Increment retry counter<br/>(scripts/wait-for-api.sh:18)"]
    Incr --> LoopCheck
```

### Implementation Mechanics
- **Polling Loop**: Executes up to 60 retries spaced by 5-second intervals, granting a 5-minute timeout window [scripts/wait-for-api.sh:7-8]().
- **Health Probe**: Issues a silent, fail-on-error `curl` request against `${INTERNAL_API_URL}/health` [scripts/wait-for-api.sh:14]().
- **Graceful Fallback**: If the retry ceiling is exhausted without a successful health response, the script exits with `0` so the container still starts up, allowing users to load the UI shell while inspecting potential backend connection errors [scripts/wait-for-api.sh:23-25]().

Sources: [scripts/wait-for-api.sh:1-25](), [supervisord.conf:35-50]()

---

## Restart Policies & Lifecycle Management

All managed processes inside `supervisord.conf` enable automatic recovery via `autorestart=true` [supervisord.conf:17,30,47](). 

- **Startup Stability Threshold (`startsecs`)**:
  - `api`: 3 seconds [supervisord.conf:20]()
  - `worker`: 3 seconds [supervisord.conf:33]()
  - `frontend`: 10 seconds [supervisord.conf:50]()
- If a program exits prior to completing its `startsecs` duration, `supervisord` flags the start as a failure and retries. If it crashes after running successfully past this threshold, it is automatically restarted.

Sources: [supervisord.conf:17-50]()

---

## Logging & Observability

To satisfy containerized logging standards, `supervisord` aggregates all child process outputs directly to the container stream:
- **Supervisord Master Log**: Directed to `/dev/stdout` with byte-size caps disabled (`logfile_maxbytes=0`) [supervisord.conf:6-8]().
- **Child Stream Redirection**: Individual stdout and stderr streams for `api`, `worker`, and `frontend` pipe directly into `/dev/stdout` and `/dev/stderr`, delegating log rotation entirely to the outer container host daemon [supervisord.conf:13-16,26-29,43-46]().

Sources: [supervisord.conf:5-46]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [api/routers/auth.py](api/routers/auth.py)
- [cubic.yaml](cubic.yaml)
- [docs/7-DEVELOPMENT/contributing.md](docs/7-DEVELOPMENT/contributing.md)
- [docs/7-DEVELOPMENT/development-setup.md](docs/7-DEVELOPMENT/development-setup.md)
- [docs/7-DEVELOPMENT/index.md](docs/7-DEVELOPMENT/index.md)
- [docs/7-DEVELOPMENT/maintainer-guide.md](docs/7-DEVELOPMENT/maintainer-guide.md)
- [docs/7-DEVELOPMENT/quick-start.md](docs/7-DEVELOPMENT/quick-start.md)
- [open_notebook/AGENTS.md](open_notebook/AGENTS.md)

</details>



This guide provides comprehensive information for developers who want to contribute to Open Notebook, set up a local development environment, or understand the codebase architecture. It covers prerequisites, project structure, development workflows, code quality standards, and testing practices.

**Scope**: This page provides an overview of development practices and links to detailed guides. For specific topics, see:
- [Development Setup](#11.1) — Step-by-step guide to setting up local development environment with all services
- [Project Structure](#11.2) — Overview of the repository structure, key directories (`api`, `open_notebook`, `commands`, `prompts`, `scripts`, `docs`), and file organization
- [Development Workflows](#11.3) — Document `Makefile` commands, change playbooks, maintainer gotchas, local vs containerized development, and testing workflows
- [Frontend Development](#11.4) — Guide to frontend development including hot reload, component development, Vitest testing, and conventions in `frontend/AGENTS.md`
- [Backend Development](#11.5) — Guide to backend development including API development, LangGraph workflows, prompts, and database migrations
- [Code Quality & CI/CD](#11.6) — Document linting (Ruff), type checking (MyPy), testing (Pytest/Vitest), GitHub Actions workflows, issue templates, and the release process
- [Architecture Decision Records](#11.7) — Summarize the ADRs in `docs/7-DEVELOPMENT/decisions` covering encryption, migration granularity, scoped search, design tokens, and error contracts

---

## Development Environment Overview

Open Notebook uses a multi-service development architecture with hot-reloading for both frontend and backend. The development setup runs services directly on the host (except SurrealDB) for easier debugging and faster iteration.

### Development Architecture Diagram

```mermaid
graph TB
    subgraph "Developer Workstation"
        Editor[Editor] -->|Edit Code| Frontend[frontend/]
        Editor -->|Edit Code| API[api/main.py]
        Editor -->|Edit Code| Worker[commands/]
        Browser[Browser] -->|HTTP GET /| Frontend
        Browser -->|HTTP /api/*| API
    end
    
    subgraph "Development Services Host"
        NextDev["Next.js Dev Server"] -- "npm run dev Port 3000" --> Frontend
        FastAPI["FastAPI Server api/main.py"] -- "uvicorn api.main:app Port 5055" --> API
        WorkerProc["surreal-commands worker"] -- "--import-modules commands" --> Worker
    end
    
    subgraph "Development Services Docker"
        DB["SurrealDB surrealdb/surrealdb:v2 Port 8000"]
    end
    
    subgraph "Development Tools"
        UV["uv sync / uv run"]
        Make["Makefile targets"]
        Ruff["ruff check --fix"]
        MyPy["mypy ."]
    end
    
    Frontend -->|Proxy /api/*| API
    API -->|SurrealQL| DB
    Worker -->|SurrealQL| DB
    
    Make -->|Start/Stop| Frontend
    Make -->|Start/Stop| API
    Make -->|Start/Stop| Worker
    Make -->|Start/Stop| DB
```

Sources: [AGENTS.md:9-18](), [docs/7-DEVELOPMENT/development-setup.md:130](), [docs/7-DEVELOPMENT/development-setup.md:130]()

---

## Development Stack & Technologies

Open Notebook uses a modern Python/TypeScript stack with specific tooling choices for developer productivity:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend Language** | Python 3.11+ | API and background processing [docs/7-DEVELOPMENT/development-setup.md:18]() |
| **Backend Framework** | FastAPI (`api/main.py`) | REST API server with auto-docs [AGENTS.md:9]() |
| **Frontend Framework** | Next.js 16 (React 19) | Modern UI with App Router [AGENTS.md:9]() |
| **Database** | SurrealDB v2 | Graph database with vector support [AGENTS.md:9]() |
| **Package Manager** | uv | Fast Python dependency management [docs/7-DEVELOPMENT/development-setup.md:19]() |
| **AI Abstraction** | Esperanto (`open_notebook/ai/`) | Multi-provider AI integration [docs/7-DEVELOPMENT/index.md:40]() |
| **Workflow Orchestration** | LangGraph (`open_notebook/graphs/`) | State machine workflows [AGENTS.md:29]() |
| **Background Jobs** | surreal-commands (`commands/`) | Async task queue for long-running jobs [AGENTS.md:15]() |
| **Linting/Formatting** | Ruff | Python code quality [AGENTS.md:23]() |
| **Type Checking** | MyPy | Static type analysis [AGENTS.md:24]() |

Sources: [AGENTS.md:9-24](), [docs/7-DEVELOPMENT/development-setup.md:18-21](), [docs/7-DEVELOPMENT/index.md:40]()

---

## Quick Start for Developers

The fastest way to get started with development:

### Prerequisites

Before starting, ensure you have:
- **Python 3.11 or 3.12** [docs/7-DEVELOPMENT/development-setup.md:18]()
- **Node.js 20.9+** with npm [docs/7-DEVELOPMENT/development-setup.md:20]()
- **Docker** with Compose plugin (for SurrealDB) [docs/7-DEVELOPMENT/development-setup.md:21]()
- **uv** package manager [docs/7-DEVELOPMENT/development-setup.md:19]()

### Initial Setup

```bash
# 1. Clone repository
git clone https://github.com/lfnovo/open-notebook.git
cd open-notebook

# 2. Install Python dependencies with uv
uv sync

# 3. Install frontend dependencies
cd frontend && npm install && cd ..

# 4. Copy environment template
cp .env.example .env

# 5. Start all services (database, API, worker, frontend)
make start-all
```

Sources: [docs/7-DEVELOPMENT/development-setup.md:24-45](), [docs/7-DEVELOPMENT/development-setup.md:63]()

---

## Repository Structure & Code Entities

The repository is organized into functional areas separating the core logic, API, and frontend.

### System Mapping: Code Entities to Domain Space

```mermaid
graph TD
    subgraph "Repository Root"
        Root[open-notebook/] --> OpenNotebookDir[open_notebook/]
        Root --> FrontendDir[frontend/]
        Root --> ApiDir[api/]
        Root --> CommandsDir[commands/]
        Root --> TestsDir[tests/]
        Root --> DocsDir[docs/]
    end
    
    subgraph "Backend Core open_notebook/"
        OpenNotebookDir --> AiLogic[open_notebook/ai/]
        OpenNotebookDir --> DomainModels[open_notebook/domain/]
        OpenNotebookDir --> GraphWorkflows[open_notebook/graphs/]
        OpenNotebookDir --> DbLayer[open_notebook/database/]
    end
    
    subgraph "Key Code Entities"
        ApiDir -. "api/routers/"
        DomainModels -. "ObjectModel RecordModel Credential"
        GraphWorkflows -. "source.py chat.py ask.py"
        DbLayer -. "repository.py async_migrate.py"
        AiLogic -. "ModelManager key_provider.py"
        CommandsDir -. "embedding_commands.py podcast_commands.py"
        TestsDir -. "pytest tests/"
    end
```

Sources: [AGENTS.md:5](), [docs/7-DEVELOPMENT/index.md:11-12]()

---

## Code Quality Standards

Open Notebook enforces code quality through automated tooling defined in the `Makefile` and pre-commit hooks.

### Linting & Formatting
The project uses **Ruff** for fast linting and formatting. It targets the entire project and applies fixes automatically.
```bash
uv run ruff check . --fix
uv run ruff format .
```
Sources: [AGENTS.md:23](), [.pre-commit-config.yaml:23-34]()

### Type Checking
**MyPy** is used for static type analysis across the Python codebase.
```bash
uv run python -m mypy .
```
Sources: [AGENTS.md:23](), [.pre-commit-config.yaml:45-51]()

### Testing
**Pytest** is the standard testing framework. The project includes tests for core functionality like search validation and API behavior.
```bash
uv run pytest tests/
```
Sources: [AGENTS.md:22]()

---

## Makefile Command Reference

The `Makefile` provides a unified interface for development tasks.

| Command | Action |
|---------|--------|
| `make start-all` | Starts SurrealDB (Docker), API, Worker, and Frontend [docs/7-DEVELOPMENT/development-setup.md:63]() |
| `make stop-all` | Stops all background processes and Docker containers [docs/7-DEVELOPMENT/development-setup.md:65]() |
| `make status` | Checks the running status of all four main services [docs/7-DEVELOPMENT/development-setup.md:64]() |
| `make worker-start` | Starts the `surreal-commands-worker` for background tasks [docs/7-DEVELOPMENT/development-setup.md:73]() |
| `make docker-build-local` | Builds a production image for local testing [docs/7-DEVELOPMENT/development-setup.md:118]() |
| `make api` | Runs the FastAPI API server via `run_api.py` [docs/7-DEVELOPMENT/development-setup.md:72]() |
| `make database` | Starts SurrealDB via Docker Compose [docs/7-DEVELOPMENT/development-setup.md:71]() |

Sources: [docs/7-DEVELOPMENT/development-setup.md:63-75](), [docs/7-DEVELOPMENT/development-setup.md:118]()

---

## Child Pages

For detailed deep-dives into specific development areas, refer to the following child pages:

- **[Development Setup](#11.1)**: Step-by-step guide to setting up local development environment with all services.
- **[Project Structure](#11.2)**: Overview of the repository structure, key directories (`api`, `open_notebook`, `commands`, `prompts`, `scripts`, `docs`), and file organization.
- **[Development Workflows](#11.3)**: Document `Makefile` commands, change playbooks, maintainer gotchas, local vs containerized development, and testing workflows.
- **[Frontend Development](#11.4)**: Guide to frontend development including hot reload, component development, Vitest testing, and conventions in `frontend/AGENTS.md`.
- **[Backend Development](#11.5)**: Guide to backend development including API development, LangGraph workflows, prompts, and database migrations.
- **[Code Quality & CI/CD](#11.6)**: Document linting (Ruff), type checking (MyPy), testing (Pytest/Vitest), GitHub Actions workflows, issue templates, and the release process.
- **[Architecture Decision Records](#11.7)**: Summarize the ADRs in `docs/7-DEVELOPMENT/decisions` covering encryption, migration granularity, scoped search, design tokens, and error contracts.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [api/routers/auth.py](api/routers/auth.py)
- [docs/7-DEVELOPMENT/development-setup.md](docs/7-DEVELOPMENT/development-setup.md)
- [docs/7-DEVELOPMENT/quick-start.md](docs/7-DEVELOPMENT/quick-start.md)
- [open_notebook/AGENTS.md](open_notebook/AGENTS.md)
- [supervisord.conf](supervisord.conf)

</details>



This page provides a comprehensive, step-by-step guide to setting up a local development environment for Open Notebook from source. It details the required prerequisites, environment configuration, service orchestration, verification procedures, and local code quality workflows.

Open Notebook's local development environment orchestrates four primary services simultaneously to support live code reloading across both frontend and backend components [docs/7-DEVELOPMENT/development-setup.md:5-13]().

Sources: [docs/7-DEVELOPMENT/development-setup.md:1-15]()

---

## Prerequisites and System Requirements

Before initializing the workspace, ensure your host system provides the required runtimes, package managers, and container runtimes.

| Requirement | Minimum Version | Code / Config Reference | Purpose |
|-------------|-----------------|-------------------------|---------|
| **Python** | `>=3.11,<3.13` (3.12 recommended) | `pyproject.toml` | Backend runtime & type checking |
| **uv** | Latest | `docs/7-DEVELOPMENT/development-setup.md:19` | Fast Python dependency resolver & virtualenv runner |
| **Node.js** | `20.9+` (Node 22 recommended) | `Dockerfile:8` | Frontend compilation & Next.js 16 server |
| **Docker** | Latest with Compose plugin | `Makefile:17` | Containerized SurrealDB v2 service instance |
| **ffmpeg** | Latest | `Dockerfile:74` | Audio and video processing for transcription & podcast pipelines |

Sources: [docs/7-DEVELOPMENT/development-setup.md:16-23](), [Dockerfile:8-74](), [Makefile:17]()

---

## Initial Setup & Repository Installation

Clone the repository, configure your upstream remotes, install Python dependencies via `uv`, and prepare the frontend package dependencies.

```bash
git clone https://github.com/<your-user>/open-notebook.git
cd open-notebook
git remote add upstream https://github.com/lfnovo/open-notebook.git

# Install Python backend dependencies including development group (pytest, ruff, mypy)
uv sync

# Install Next.js frontend dependencies
cd frontend && npm install && cd ..
```

Sources: [docs/7-DEVELOPMENT/development-setup.md:24-33]()

---

## Environment Configuration

Open Notebook relies on a root `.env` file loaded dynamically by the FastAPI backend (`api/main.py`) and background worker processes (`commands/__init__.py`). 

1. Copy the example template to create your local `.env`:
   ```bash
   cp .env.example .env
   ```
2. Update key configuration parameters within `.env`:
   ```bash
   # SurrealDB WebSocket endpoint (must point to localhost for host-native API/worker processes)
   SURREAL_URL=ws://localhost:8000/rpc
   SURREAL_USER=root
   SURREAL_PASSWORD=root
   SURREAL_NAMESPACE=open_notebook
   SURREAL_DATABASE=development

   # Encryption key for securing stored AI provider credentials (any strong random string)
   OPEN_NOTEBOOK_ENCRYPTION_KEY=some-local-dev-secret

   # Optional API authentication password (leave blank to disable login flow in dev)
   OPEN_NOTEBOOK_PASSWORD=
   ```

Sources: [docs/7-DEVELOPMENT/development-setup.md:35-56](), [api/routers/auth.py:20]()

---

## Service Architecture & Process Topology

The local development stack executes four distinct runtime processes. Each downstream process depends on the successful availability of its upstream dependency.

**Diagram: Local Development Service Topology & Code Entities**
```mermaid
graph TB
    subgraph "Host Machine"
        Browser["Browser<br/>localhost:3000"]
        
        subgraph "Node Runtime"
            Frontend["frontend/ (Next.js Dev Server)<br/>Port 3000"]
        end
        
        subgraph "Python Runtime"
            API["api/main.py (FastAPI)<br/>Port 5055"]
            Worker["commands/ (surreal-commands-worker)<br/>Job Queue Processor"]
        end
        
        subgraph "Docker Container"
            DB["SurrealDB v2<br/>Port 8000"]
        end
    end
    
    Browser -->|HTTP requests| Frontend
    Frontend -->|"/api/* proxy"| API
    API -->|"ws://localhost:8000/rpc"| DB
    Worker -->|"ws://localhost:8000/rpc"| DB
    API -.->|"Queues async tasks"| DB
    Worker -.->|"Polls/executes tasks"| DB
```
Sources: [docs/7-DEVELOPMENT/development-setup.md:5-14](), [Makefile:156-185](), [supervisord.conf:11-50]()

---

## Starting Services

You can start all services concurrently using the root `Makefile`, or run each service in an isolated terminal for granular log inspection.

### All-in-One Execution
```bash
make start-all    # Starts SurrealDB, API backend, background worker, and frontend
make status       # Inspect running processes
make stop-all     # Stops all services and brings down Docker containers
```
Sources: [docs/7-DEVELOPMENT/development-setup.md:58-66](), [Makefile:176-196]()

### Granular Terminal Execution
```bash
make database       # Terminal 1: Starts SurrealDB in Docker (data persisted to ./surreal_data)
make api            # Terminal 2: Runs FastAPI via uvicorn on 127.0.0.1:5055 with auto-reload
make worker-start   # Terminal 3: Runs surreal-commands-worker processing background tasks
make frontend       # Terminal 4: Runs Next.js dev server inside frontend/ on port 3000
```
Sources: [docs/7-DEVELOPMENT/development-setup.md:68-75](), [Makefile:16-24](), [Makefile:156-166]()

---

## Verification and Database Migrations

Verify that all services are operational using standard command-line tools:

```bash
curl http://localhost:5055/health        # Expected output: {"status":"healthy"}
open http://localhost:5055/docs          # FastAPI Swagger UI documentation
open http://localhost:3000               # Next.js application frontend
```

When the FastAPI API backend starts (`make api`), database migrations execute automatically. Check the API console output to confirm migration status:
- If up to date: `Database is already at the latest version. No migrations needed.` [docs/7-DEVELOPMENT/development-setup.md:92-93]()
- If pending: `Database migrations are pending. Running migrations...` [docs/7-DEVELOPMENT/development-setup.md:98-102]()

Sources: [docs/7-DEVELOPMENT/development-setup.md:81-105]()

---

## Frontend-to-Backend Code Integration

The Next.js frontend communicates with the FastAPI backend through an Axios-based client layer (`frontend/src/lib/api/client.ts`), utilizing TanStack Query for remote state caching and synchronization.

**Diagram: Frontend Client to Backend Repository Flow**
```mermaid
graph LR
    subgraph "Frontend Layer"
        UI["frontend/src/app/(dashboard)/notebooks"]
        QueryHook["TanStack Query hooks"]
        ApiClient["frontend/src/lib/api/client.ts"]
    end

    subgraph "Backend API Layer"
        FastAPI["api/main.py"]
        Router["api/routers/notebooks.py"]
    end

    subgraph "Data Persistence Layer"
        Repo["open_notebook/database/repositories/"]
        SurrealDB["SurrealDB v2 Instance"]
    end

    UI --> QueryHook
    QueryHook --> ApiClient
    ApiClient -->|"/api/v1/*"| FastAPI
    FastAPI --> Router
    Router --> Repo
    Repo --> SurrealDB
```
Sources: [open_notebook/AGENTS.md:12-21](), [frontend/src/CLAUDE.md:7-11]()

---

## Code Quality & Pre-commit Hooks

Developers must ensure code changes satisfy project linting, formatting, and typing gates prior to submission.

1. **Python Linting & Formatting (Ruff)**:
   ```bash
   uv run ruff check . --fix
   uv run ruff format .
   ```
   Sources: [open_notebook/AGENTS.md:10](), [.pre-commit-config.yaml:23-34]()

2. **Python Type Checking (MyPy)**:
   ```bash
   uv run python -m mypy .
   ```
   Sources: [open_notebook/AGENTS.md:10](), [.pre-commit-config.yaml:43-51]()

3. **Pre-commit Automation**:
   Install git hooks to run formatting and linting automatically on every commit:
   ```bash
   uv run pre-commit install
   ```
   Sources: [docs/7-DEVELOPMENT/development-setup.md:110](), [.pre-commit-config.yaml:1-6]()

---

## Troubleshooting Common Issues

- **Sources Stay "Queued" or Background Tasks Hang**: The background worker process is not running. Start it via `make worker-start` and inspect its logs for errors.
- **API Connection Failures to SurrealDB**: Verify that `SURREAL_URL` in your root `.env` points to `ws://localhost:8000/rpc` rather than the Docker internal network hostname (`surrealdb`), and confirm the database container is healthy (`docker compose ps surrealdb`).
- **Port Conflicts**: If ports `3000`, `5055`, or `8000` are bound by other applications, override them locally (e.g., run the frontend with `PORT=3001 npm run dev` inside `frontend/` or the API with `API_PORT=5056 make api`).
- **Stale Python Dependencies**: If import errors occur after pulling upstream changes, re-run `uv sync` to align your virtual environment with updated lock files (`uv.lock`).

Sources: [docs/7-DEVELOPMENT/development-setup.md:122-130]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [frontend/.gitignore](frontend/.gitignore)
- [open_notebook/CLAUDE.md](open_notebook/CLAUDE.md)
- [scripts/README.md](scripts/README.md)
- [scripts/export_docs.py](scripts/export_docs.py)

</details>



## Purpose and Scope

This page documents the physical organization of the Open Notebook codebase—directories, modules, key files, and their relationships. It maps the repository structure to system components and provides a reference for locating specific code entities.

For information about:
- The three-tier architecture and system components, see [Three-Tier Architecture Overview]()
- Domain models and database entities, see [Core Domain Entities]()
- Deployment configurations, see [Deployment Options Overview]()
- Development workflows and commands, see [Development Setup]()

---

## Repository Root Layout

```mermaid
graph TB
    Root["/"]
    
    Frontend["frontend/<br/>(Next.js/React App)"]
    API["api/<br/>(FastAPI Routers)"]
    OpenNotebook["open_notebook/<br/>(Core Python Package)"]
    Migrations["migrations/<br/>(SurrealDB Schema)"]
    Scripts["scripts/<br/>(Dev/Deploy Scripts)"]
    Docs["docs/<br/>(Documentation)"]
    Tests["tests/<br/>(Test Suite)"]
    Commands["commands/<br/>(Async Job Handlers)"]
    Examples["examples/<br/>(Docker Compose Examples)"]
    
    PyProject["pyproject.toml"]
    Makefile["Makefile"]
    Docker["Dockerfile<br/>Dockerfile.single"]
    Compose["docker-compose.yml<br/>docker-compose.dev.yml"]
    Supervisord["supervisord.conf<br/>supervisord.single.conf"]
    PreCommit["`.pre-commit-config.yaml`"]
    
    Root --> Frontend
    Root --> API
    Root --> OpenNotebook
    Root --> Migrations
    Root --> Scripts
    Root --> Docs
    Root --> Tests
    Root --> Commands
    Root --> Examples
    
    Root --> PyProject
    Root --> Makefile
    Root --> Docker
    Root --> Compose
    Root --> Supervisord
    Root --> PreCommit
```

**Sources:** [CLAUDE.md:1](), [open_notebook/CLAUDE.md:1](), [Makefile:1-209](), [examples/README.md:1-166](), [.pre-commit-config.yaml:1-51]()

### Directory Responsibilities

| Directory | Purpose | Key Technologies |
|-----------|---------|------------------|
| `frontend/` | Next.js web application with App Router, client components, and UI library | TypeScript, React 19, Next.js 16, Tailwind CSS, shadcn/ui |
| `api/` | FastAPI HTTP routers and service layer for REST endpoints | Python 3.11+, FastAPI, Pydantic |
| `open_notebook/` | Core Python package: domain models, LangGraph workflows, AI integration, utilities | LangChain, LangGraph, Esperanto, SurrealDB |
| `commands/` | Async command handlers for the `surreal-commands` job queue | Python, surreal-commands, podcast-creator |
| `migrations/` | SurrealDB schema definition and migration files (`.surql`) | SurrealQL |
| `scripts/` | Development and deployment automation scripts | Shell scripts |
| `docs/` | User and developer documentation (Markdown) | MkDocs-compatible |
| `tests/` | Test suite for backend components | Pytest, pytest-asyncio |
| `examples/` | Contains various `docker-compose.yml` configurations for different deployment scenarios (e.g., local AI, development) | Docker Compose, YAML |

**Sources:** [CLAUDE.md:1](), [api/CLAUDE.md:1](), [open_notebook/CLAUDE.md:1](), [examples/README.md:1-166]()

---

## Backend Package Structure (`open_notebook/`)

```mermaid
graph TB
    OpenNotebook["open_notebook/"]
    
    Domain["domain/<br/>ObjectModel, RecordModel<br/>Notebook, Source, Note<br/>Credential, Transformation"]
    
    Graphs["graphs/<br/>LangGraph Workflows<br/>source_graph, chat<br/>ask, transformation"]
    
    AI["ai/<br/>ModelManager<br/>provision_langchain_model<br/>Esperanto integration"]
    
    Database["database/<br/>AsyncSurrealClient<br/>repository.py<br/>AsyncMigrationManager"]
    
    Utils["utils/<br/>chunking.py, embedding.py<br/>context_builder.py<br/>error_classifier.py"]
    
    Podcasts["podcasts/<br/>SpeakerProfile<br/>EpisodeProfile<br/>PodcastEpisode"]
    
    Exceptions["exceptions.py<br/>Custom exception hierarchy"]
    
    OpenNotebook --> Domain
    OpenNotebook --> Graphs
    OpenNotebook --> AI
    OpenNotebook --> Database
    OpenNotebook --> Utils
    OpenNotebook --> Podcasts
    OpenNotebook --> Exceptions
```

**Sources:** [open_notebook/domain/CLAUDE.md:1-106](), [open_notebook/ai/CLAUDE.md:1-15](), [open_notebook/podcasts/CLAUDE.md:1-15](), [open_notebook/CLAUDE.md:1]()

### Module Breakdown

#### `open_notebook/domain/`
Core data models with async persistence, auto-embedding, and relationship management.

**Key Files:**
- `base.py`: `ObjectModel` (mutable records), `RecordModel` (singleton configuration) [open_notebook/domain/CLAUDE.md:11-24]()
- `notebook.py`: `Notebook`, `Source`, `Note`, `SourceInsight` [open_notebook/domain/CLAUDE.md:25-41]()
- `credential.py`: `Credential` - Encrypted API keys and provider configs [open_notebook/domain/CLAUDE.md:56-71]()
- `transformation.py`: `Transformation`, `DefaultPrompts` [open_notebook/domain/CLAUDE.md:52-55]()

#### `open_notebook/podcasts/`
Domain models for podcast generation featuring speaker and episode profile management.

**Key Files:**
- `models.py`: `SpeakerProfile`, `EpisodeProfile`, `PodcastEpisode` [open_notebook/podcasts/CLAUDE.md:20-55]()
- `migration.py`: Data migration for legacy provider strings to Model registry IDs [open_notebook/podcasts/CLAUDE.md:56-63]()

#### `open_notebook/ai/`
Model configuration, provisioning, and management for multi-provider AI integration via Esperanto.

**Key Files:**
- `models.py`: `Model` (metadata), `DefaultModels` (defaults), `ModelManager` (factory) [open_notebook/ai/CLAUDE.md:19-41]()
- `provision.py`: `provision_langchain_model()` factory for LangGraph nodes [open_notebook/ai/CLAUDE.md:43-52]()
- `key_provider.py`: Provides API keys from database first, falling back to environment variables [open_notebook/ai/CLAUDE.md:53-70]()

#### `open_notebook/utils/`
Cross-cutting utilities for content processing and context assembly.

**Key Files:**
- `error_classifier.py`: `classify_error()` maps raw LLM provider exceptions to typed `OpenNotebookError` subclasses [open_notebook/CLAUDE.md:1](), [api/CLAUDE.md:1]()
- `encryption.py`: Encryption integration for `Credential` secrets using PBKDF2/Fernet [open_notebook/domain/CLAUDE.md:61-62]()

---

## API Layer Structure (`api/`)

```mermaid
graph LR
    APIRoot["api/"]
    
    Main["main.py<br/>FastAPI app<br/>Lifespan (Migrations)"]
    
    Routers["routers/<br/>chat.py, sources.py<br/>credentials.py, models.py<br/>podcasts.py, commands.py"]
    
    Services["services/<br/>chat_service.py<br/>sources_service.py<br/>podcast_service.py"]
    
    Models["models.py<br/>Pydantic schemas"]
    
    APIRoot --> Main
    APIRoot --> Routers
    APIRoot --> Services
    APIRoot --> Models
```

**Sources:** [api/CLAUDE.md:1]()

### Key API Components
- **`main.py`**: Initializes FastAPI, CORS, and `AsyncMigrationManager` on lifespan startup [api/CLAUDE.md:1]().
- **`routers/credentials.py`**: CRUD for AI provider credentials and model discovery [api/CLAUDE.md:1]().
- **`routers/commands.py`**: Exposes `GET /commands/{command_id}` for polling async job status [api/CLAUDE.md:1]().
- **`services/podcast_service.py`**: Submits `generate_podcast_command` to the queue and handles transcript generation [api/CLAUDE.md:1]().

**Sources:** [api/CLAUDE.md:1]()

---

## Code Entity Mapping

This table bridges Natural Language concepts to specific Code Entities.

| Concept | Code Entity | File Path |
|---------|-------------|-----------|
| **AI Model Management** | `ModelManager` | `open_notebook/ai/models.py` [open_notebook/ai/CLAUDE.md:34-41]() |
| **Provider Credentials** | `Credential` | `open_notebook/domain/credential.py` [open_notebook/domain/CLAUDE.md:56-63]() |
| **Error Classification** | `classify_error` | `open_notebook/utils/error_classifier.py` [open_notebook/CLAUDE.md:1]() |
| **Language Provisioning** | `provision_langchain_model` | `open_notebook/ai/provision.py` [open_notebook/ai/CLAUDE.md:43-52]() |
| **Semantic Search** | `vector_search` | `open_notebook/domain/notebook.py` [open_notebook/domain/CLAUDE.md:47-48]() |
| **Podcast Profiles** | `SpeakerProfile`, `EpisodeProfile` | `open_notebook/podcasts/models.py` [open_notebook/podcasts/CLAUDE.md:27-47]() |
| **Database Migrations** | `AsyncMigrationManager` | `open_notebook/database/migration.py` [api/CLAUDE.md:1]() |
| **Background Worker** | `surreal-commands-worker` | `Makefile` [Makefile:143-145]() |
| **EasyPanel Deployment** | `examples/easypanel/` | `examples/easypanel/README.md` [examples/easypanel/README.md:1-26]() |
| **Pre-commit Hooks** | `.pre-commit-config.yaml` | `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-51]() |

**Sources:** [open_notebook/domain/CLAUDE.md:56-63](), [open_notebook/ai/CLAUDE.md:34-52](), [open_notebook/podcasts/CLAUDE.md:27-47](), [api/CLAUDE.md:1](), [Makefile:143-145](), [examples/easypanel/README.md:1-26](), [.pre-commit-config.yaml:1-51]()

---

# Page: Development Workflows

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.maintainer/gotchas.md](.maintainer/gotchas.md)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [cubic.yaml](cubic.yaml)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/contributing.md](docs/7-DEVELOPMENT/contributing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [docs/7-DEVELOPMENT/index.md](docs/7-DEVELOPMENT/index.md)
- [docs/7-DEVELOPMENT/maintainer-guide.md](docs/7-DEVELOPMENT/maintainer-guide.md)

</details>



## Purpose and Scope

This document covers the day-to-day development workflows for Open Notebook, including service management, testing, code quality checks, and Docker build processes. It focuses on the practical execution of `Makefile` targets, local vs. containerized execution paths, change playbooks, testing suites, and maintainer gotchas to enable efficient iteration across the Next.js frontend, FastAPI API backend, and `surreal-commands` background worker system.

Sources: [docs/7-DEVELOPMENT/index.md:1-12](), [Makefile:1-30]()

---

## Workflow Selection Matrix

Open Notebook supports multiple development workflows optimized for different scenarios. The choice depends on iteration speed, production parity, or containerization verification needs.

| Workflow | Primary Use Case | Iteration Speed | Production Parity | Resource Usage |
|----------|-----------------|-----------------|-------------------|----------------|
| **Local Services** (`make start-all`) | Daily development, debugging | ⚡⚡⚡ Fast | Medium | Low |
| **Docker Compose Dev** (`make dev`) | Testing containerization | ⚡⚡ Medium | High | Medium |
| **Local Docker Build** (`make docker-build-local`) | Dockerfile verification | ⚡ Slow | Very High | High |
| **Multi-platform Build** (`make docker-push`) | Release publishing | 🐌 Very Slow | Exact | Very High |

**Diagram: Workflow Selection to Code Entity Mapping**

```mermaid
graph TD
    Start[""Development Task""] --> Q1{"Testing<br/>Dockerfile<br/>changes?"}
    Q1 -->|Yes| Q2{"Need multi-<br/>platform<br/>build?"}
    Q1 -->|No| Q3{"Need Docker<br/>environment?"}
    
    Q2 -->|Yes| MultiPlatform[""make docker-push<br/>(CI/Release)""]
    Q2 -->|No| LocalBuild[""make docker-build-local<br/>(Dockerfile:1-159)""]
    
    Q3 -->|Yes| DockerDev[""make dev<br/>(examples/docker-compose-dev.yml)""]
    Q3 -->|No| Q4{"Which<br/>services<br/>needed?"}
    
    Q4 -->|All| StartAll[""make start-all<br/>(Makefile:156-172)""]
    Q4 -->|One| Individual[""make api / worker-start / frontend""]
    Q4 -->|Database only| DB[""make database<br/>(docker-compose.dev.yml)""]
```

Sources: [Makefile:1-154]()

---

## Local Development Workflow

The recommended workflow for daily development runs services natively on the host machine (except for SurrealDB), enabling rapid hot-reload and direct debugging access.

**Diagram: Local Services Architecture and Code Entities**

```mermaid
graph LR
    subgraph "Host_Machine"
        Developer[""Developer<br/>(Terminal)""]
    end
    
    subgraph "Docker_Container"
        SurrealDB[""surrealdb/surrealdb:v2<br/>Port 8000""]
    end
    
    subgraph "Native_Python_and_Node_Processes"
        API[""run_api.py<br/>(uvicorn FastAPI)<br/>Port 5055""]
        Worker[""surreal-commands-worker<br/>(--import-modules commands)<br/>Background Job Queue""]
        Frontend[""next dev<br/>(Next.js 16)<br/>Port 3000""]
    end
    
    Developer -->|make_start-all| API
    Developer -->|make_start-all| Worker
    Developer -->|make_start-all| Frontend
    Developer -->|make_database| SurrealDB
    
    API -->|ws://localhost:8000| SurrealDB
    Worker -->|ws://localhost:8000| SurrealDB
    Frontend -->|HTTP_Proxy_:5055| API
```

Sources: [Makefile:15-16](), [Makefile:156-192]()

### Starting All Services

The `make start-all` target orchestrates the complete local stack in sequence [Makefile:156-172]().

**Startup Sequence Implementation [Makefile:156-172]():**
1.  **SurrealDB**: Starts container via `docker compose -f docker-compose.dev.yml up -d surrealdb` [Makefile:179]().
2.  **API Backend**: Executes `uv run run_api.py` with environment variables loaded [Makefile:182]().
3.  **Background Worker**: Runs `uv run --env-file .env surreal-commands-worker --import-modules commands` [Makefile:185]().
4.  **Frontend**: Executes `npm run dev` inside the `frontend/` directory [Makefile:192]().

### Individual Service Management

*   **Database**: `make database` launches only the SurrealDB container [Makefile:15-16]().
*   **API**: `make api` starts FastAPI via `run_api.py` [Makefile:156-157]().
*   **Worker**: `make worker-start` initializes `surreal-commands-worker` for async background tasks (podcasts, embeddings, source processing) [Makefile:163-166]().
*   **Frontend**: `make frontend` boots the Next.js development server [Makefile:22-23]().

Sources: [Makefile:15-23](), [Makefile:156-192]()

---

## Containerized Development Workflow

For parity testing or container isolation, Docker Compose variants are available.

*   **Development Compose (`make dev`)**: Runs `docker compose -f examples/docker-compose-dev.yml --project-directory . up --build` [Makefile:149-150]().
*   **Full Local Compose (`make full`)**: Runs `docker compose -f examples/docker-compose-full-local.yml --project-directory . up --build` [Makefile:152-153](), incorporating optional providers (e.g., Ollama, Speaches).
*   **Process Supervision**: Inside the container image, `supervisord.conf` orchestrates the API, worker, and frontend concurrently [supervisord.conf:1-50]().

Sources: [Makefile:149-154](), [supervisord.conf:1-50]()

---

## Testing & Quality Workflows

Automated checks maintain codebase integrity and must pass locally prior to submission.

*   **Backend Testing**: Run `uv run pytest tests/ -v --cov=open_notebook --cov=api` using `pytest` [AGENTS.md:22]().
*   **Frontend Testing**: Run `npm run test:coverage` inside the `frontend/` directory using `vitest` [AGENTS.md:24-25]().
*   **Linting & Formatting**: Run `uv run ruff check . --fix` and `uv run ruff format .` via **Ruff** [AGENTS.md:23]().
*   **Type Checking**: Run `uv run python -m mypy .` via **MyPy** [AGENTS.md:23]().

Sources: [AGENTS.md:20-27]()

---

## Docker Build and Release Pipeline

Open Notebook uses a multi-stage Docker build process supporting multi-platform architectures (AMD64 and ARM64) [Makefile:13-14]().

**Diagram: Build Targets and Artifact Flow**

```mermaid
graph TD
    A[""Dockerfile""] --> B{"Frontend Builder<br/>(node:22-slim)"}
    A --> C{"Backend Builder<br/>(python:3.12-slim-trixie)"}
    A --> D{"SurrealDB Binary<br/>(surrealdb:v2)"}
    
    B --> E[""Frontend Assets""]
    C --> F[""Python Virtual Environment & Dependencies""]
    
    E & F & D --> G{"Runtime Base<br/>(python:3.12-slim-trixie)"}
    
    G --> H[""Runtime Image<br/>(supervisord.conf)""]
    
    H --> I[""make docker-build-local<br/>(Standard Image)""]
    H --> J[""make docker-push<br/>(Multi-Platform / GHCR & Docker Hub)""]
    H --> K[""make docker-release<br/>(v1-latest & v1-latest-single)""]
```

Sources: [Makefile:67-140](), [Dockerfile:1-158]()

**Build Targets [Makefile:67-140]():**
*   `make docker-build-local`: Builds local production image tagged as `local` [Makefile:69-76]().
*   `make docker-push`: Builds and pushes versioned standard and `-single` images [Makefile:79-105]().
*   `make docker-release`: Updates `v1-latest` and `v1-latest-single` tags [Makefile:107-137]().

Sources: [Makefile:67-140](), [Dockerfile:1-158]()

---

## Documentation Export Workflow

Documentation files can be consolidated for offline reading or LLM processing via a dedicated Makefile target.

```bash
make export-docs
```

**Implementation [scripts/export_docs.py:1-96]():**
1.  Scans subdirectories inside `docs/` [scripts/export_docs.py:75-78]().
2.  Concatenates Markdown files excluding `index.md` [scripts/export_docs.py:20-23]().
3.  Writes consolidated outputs to `doc_exports/{folder_name}.md` [scripts/export_docs.py:34-35]().

Sources: [Makefile:225-228](), [scripts/export_docs.py:1-96]()

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md)
- [docs/assets/asset_list.png](docs/assets/asset_list.png)
- [docs/assets/hero.svg](docs/assets/hero.svg)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/vitest.config.ts](frontend/vitest.config.ts)

</details>



This page guides developers working on the Open Notebook frontend, covering hot reload, component development, Vitest testing, design token conventions, and rules defined in `frontend/AGENTS.md`.

---

## Development Server Setup

The frontend is built with **Next.js 16** and **React 19**, utilizing the App Router for routing and React Server Components [frontend/package.json:41-43]().

### Starting Development Server

```bash
# Terminal 1: Start Next.js dev server (port 3000)
cd frontend
npm install  # First time only
npm run dev
```

The development server runs on `http://localhost:3000` and expects the backend API to be running at `http://localhost:5055` [frontend/AGENTS.md:7]().

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev` | Start development server with Hot Module Replacement (HMR) |
| `build` | `next build` | Build production bundle |
| `start` | `node start-server.js` | Start production standalone server |
| `lint` | `eslint src/` | Run ESLint linter |
| `test` | `vitest run` | Run tests once |
| `test:watch` | `vitest` | Run tests in watch mode |
| `test:ui` | `vitest --ui` | Run tests with Vitest UI |
| `test:coverage` | `vitest run --coverage` | Generate test coverage report |

Sources: [frontend/package.json:5-13]()

---

## Technology Stack Overview

### Frontend Architecture & Dependencies

```mermaid
graph TB
    subgraph "Core Framework"
        NextJS["Next.js 16<br/>App Router"]
        React["React 19"]
    end
    
    subgraph "State Management"
        TanStack["@tanstack/react-query 5<br/>Server State"]
        Zustand["zustand 5<br/>Client State"]
    end
    
    subgraph "UI Layer"
        RadixUI["@radix-ui/*<br/>Primitives"]
        Tailwind["tailwindcss 4<br/>Styling"]
        Lucide["lucide-react<br/>Icons"]
        Sonner["sonner<br/>Toasts"]
    end
    
    subgraph "Forms & Validation"
        ReactHookForm["react-hook-form 7"]
        Zod["zod 4"]
    end
    
    subgraph "Internationalization"
        i18next["i18next 25"]
        ReactI18next["react-i18next 16"]
    end
    
    subgraph "HTTP & API"
        Axios["axios"]
    end
    
    NextJS --> React
    React --> RadixUI
    React --> TanStack
    React --> Zustand
    React --> i18next
    TanStack --> Axios
```

**Key Dependencies:**
- **State:** TanStack Query 5 for server-state caching and Zustand 5 for lightweight client-side stores [frontend/package.json:29,56]().
- **UI:** Radix UI primitives styled with Tailwind CSS 4 [frontend/package.json:12-27,72]().
- **Markdown:** `react-markdown` with `remark-gfm`, `remark-math`, and `rehype-katex` for mathematical rendering [frontend/package.json:46,48,50,51]().
- **Editor:** `@uiw/react-md-editor` for Markdown editing [frontend/package.json:31]().

Sources: [frontend/package.json:15-89]()

---

## Conventions & Rules (`frontend/AGENTS.md`)

When developing frontend components and features, contributors must abide by the normative rules defined in `frontend/AGENTS.md`:

- **i18n is mandatory**: Every UI string must go through `t('section.key')`, and the key must exist in all localized files under `src/lib/locales/` [frontend/AGENTS.md:14](). `en-US` serves as the reference locale.
- **Styling goes through design tokens** ([ADR-011](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md) [()]): Use semantic utilities (`text-destructive`, `bg-warn-tint`, `text-teal`, `text-type-video`) defined in `frontend/src/app/globals.css` [frontend/AGENTS.md:15](). Raw Tailwind palette classes (e.g., `text-red-600`) and manual `dark:` color variants are prohibited [frontend/AGENTS.md:15]().
- **Single API Client**: All HTTP requests must go through `apiClient` (`src/lib/api/client.ts`); creating secondary Axios instances is forbidden [frontend/AGENTS.md:16](). Auth tokens are automatically injected from the `auth-storage` localStorage item [frontend/AGENTS.md:16]().
- **Data Fetching**: Use TanStack Query hooks in `src/lib/hooks/` with predefined `QUERY_KEYS` [frontend/AGENTS.md:17](). Mutations must invalidate appropriate cache keys and surface toasts via `sonner` [frontend/AGENTS.md:17]().

Sources: [frontend/AGENTS.md:1-36]()

---

## State Management Architecture

### TanStack Query (Server State)

All server communication uses TanStack Query hooks to handle background refetching, caching, and synchronization:
- **Query Keys:** Centralized constants for cache consistency [frontend/src/lib/hooks/use-settings.ts:3,11]().
- **Invalidation:** Mutations invalidate relevant query scopes to trigger automatic re-fetching [frontend/src/lib/hooks/use-settings.ts:24]().
- **Polling:** Specialized hooks like `useSourceStatus` poll endpoints every 2 seconds while items remain in `running`, `queued`, or `new` states [frontend/AGENTS.md:26]().

Sources: [frontend/AGENTS.md:17,26](), [frontend/src/lib/hooks/use-settings.ts:9-37]()

### Zustand (Client State)

Zustand manages client-side stores, modal dialog states, and persistence:
- **`auth-store.ts`**: Manages auth tokens and login states with local storage persistence [frontend/AGENTS.md:23]()
- **`theme-store.ts`**: Controls the `.dark` class application on the document root for the design token system [frontend/AGENTS.md:28]()

Sources: [frontend/AGENTS.md:23,28]()

---

## Testing with Vitest

Component testing, sanitization verification, and localization integrity checks are executed via Vitest and React Testing Library [frontend/package.json:66-80]().

### Configuration

The Vitest configuration (`frontend/vitest.config.ts`) runs tests inside a `jsdom` environment with path aliases configured for `@/` mapping to `src/` [frontend/vitest.config.ts:14-21]().

```typescript
export default defineConfig({
  plugins: [react()],
  css: { postcss: { plugins: [] } },
  test: {
    environment: 'jsdom',
    globals: true,
    css: false,
    setupFiles: ['./src/test/setup.ts'],
    alias: {
      '@': path.resolve(__dirname, './src')
    },
    ...
  }
})
```

Sources: [frontend/vitest.config.ts:1-28]()

### Running Tests

```bash
npm run test         # Run unit tests once
npm run test:watch   # Run tests in watch mode
npm run test:ui      # Launch Vitest interactive UI
npm run test:coverage # Generate V8 code coverage reports
```

Sources: [frontend/package.json:10-13]()

---
Sources: [frontend/package.json:1-89](), [frontend/AGENTS.md:1-45](), [frontend/vitest.config.ts:1-28](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

---

# Page: Backend Development

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/CLAUDE.md](api/CLAUDE.md)
- [api/main.py](api/main.py)
- [api/routers/credentials.py](api/routers/credentials.py)
- [docs/7-DEVELOPMENT/content-processing.md](docs/7-DEVELOPMENT/content-processing.md)
- [docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)
- [docs/7-DEVELOPMENT/security.md](docs/7-DEVELOPMENT/security.md)
- [open_notebook/database/async_migrate.py](open_notebook/database/async_migrate.py)
- [open_notebook/database/migrations/25.surrealql](open_notebook/database/migrations/25.surrealql)
- [open_notebook/database/migrations/25_down.surrealql](open_notebook/database/migrations/25_down.surrealql)
- [open_notebook/domain/credential.py](open_notebook/domain/credential.py)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [open_notebook/utils/encryption.py](open_notebook/utils/encryption.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)
- [tests/test_encryption.py](tests/test_encryption.py)
- [tests/test_order_by_validation.py](tests/test_order_by_validation.py)
- [tests/test_text_search_parent.py](tests/test_text_search_parent.py)

</details>



This page provides a comprehensive reference and technical guide for backend development in Open Notebook. It covers FastAPI application setup and middleware, adding API endpoints and routers, extending domain models and database entities, implementing secure database query and template patterns, building LangGraph-based AI workflows, content processing utilities, and managing asynchronous SurrealDB migrations.

---

## 1. FastAPI Application Architecture & Middleware

The backend application is built using FastAPI and orchestrated via `api/main.py`. Upon startup, it loads environment variables, initializes proxies via `ensure_internal_no_proxy()` [api/main.py:6-11](), parses allowed CORS origins using `_parse_cors_origins()` [api/main.py:64-70](), configures upload limits via `MAX_UPLOAD_SIZE_BYTES` [api/main.py:83-83](), and establishes a robust database readiness probe before executing startup migrations.

### Startup Lifespan & Database Readiness

The FastAPI `lifespan` context manager handles automated database migration execution upon application startup [api/main.py:183-188](). Because Docker Compose environments may start the API process before SurrealDB accepts incoming TCP or WebSocket connections, `_wait_for_database()` polls the database using exponential backoff with configurable retry attempts and probe timeouts [api/main.py:129-162]().

```mermaid
graph TB
    Start["FastAPI Startup lifespan()"] --> WaitDB["_wait_for_database()"]
    WaitDB --> Ping["migration_manager.ping()"]
    Ping -- "Unreachable" --> Sleep["Asyncio Sleep & Retry"]
    Sleep --> WaitDB
    Ping -- "Reachable" --> RunMigrate["_run_database_migrations()"]
    RunMigrate --> CheckVersion["migration_manager.get_current_version()"]
    CheckVersion --> NeedsMigrate{"needs_migration()?"}
    NeedsMigrate -- "Yes" --> ExecUp["AsyncMigrationManager.run_migration_up()"]
    NeedsMigrate -- "No" --> Ready["App Ready to Serve Requests"]
    ExecUp --> Ready
```

**Sources:** [api/main.py:1-188]()

---

## 2. API Endpoints & Routing

API endpoints are implemented as modular FastAPI routers located in `api/routers/`. Each router module maps specific HTTP methods to domain actions, relying on Pydantic models for request validation and response serialization.

### Router Implementation Pattern

Routers such as `api/routers/credentials.py` define resource paths and leverage service layer functions [api/routers/credentials.py:1-75](). Input payloads and output serialization are strictly typed using Pydantic classes defined in `api.models`.

```mermaid
graph TB
    HTTPRequest["HTTP Request<br/>api/routers/credentials.py"] --> ValidateParams["Pydantic Request Validation<br/>api/models.py"]
    ValidateParams --> ServiceLayer["Service Layer<br/>api/credentials_service.py"]
    ServiceLayer --> DomainModel["Domain Model<br/>open_notebook/domain/credential.py"]
    DomainModel --> RepoQuery["repo_query()<br/>open_notebook/database/repository.py"]
    RepoQuery --> SurrealDB[(SurrealDB Database)]
```

**Sources:** [api/routers/credentials.py:1-75](), [api/main.py:25-48]()

---

## 3. Domain Models & Security

Domain entities inherit from the `ObjectModel` or `RecordModel` base classes, providing standard persistence methods (`save()`, `load()`, `delete()`, `get_all()`) [open_notebook/domain/credential.py:28-36]().

### Credential Model & Config Bag

The `Credential` class manages AI provider credentials, storing API keys encrypted at rest and supporting flexible provider configurations via the `config` object and `CONFIG_EXTRAS` [open_notebook/domain/credential.py:28-56](). The `to_esperanto_config()` method maps these stored settings into dictionary payloads required by underlying AI provisioning factories [open_notebook/domain/credential.py:101-141]().

### Security Rules: SurrealQL Injection & Validation

To prevent SurrealQL injection vulnerabilities, raw user input must never be interpolated into queries via Python f-strings [docs/7-DEVELOPMENT/security.md:16-38](). Parameterized bind variables (`$variable`) must be used for query parameters [docs/7-DEVELOPMENT/security.md:24-30](). For clauses that cannot accept bind variables (such as `ORDER BY`), strict allowlist validation via `ObjectModel._validate_order_by()` is enforced [docs/7-DEVELOPMENT/security.md:39-55](), ensuring malicious strings or arbitrary SQL commands are rejected with an `InvalidInputError` [tests/test_order_by_validation.py:46-54]().

```mermaid
graph TB
    UserInput["User Input (order_by clause)"] --> Validate["ObjectModel._validate_order_by()<br/>open_notebook/domain/base.py"]
    Validate --> Check{"In Allowlist?"}
    Check -- "No" --> Raise["Raise InvalidInputError (400)<br/>tests/test_order_by_validation.py"]
    Check -- "Yes" --> Normalize["Normalize & Return Safe Clause"]
    Normalize --> Query["Execute repo_query() safely"]
```

**Sources:** [open_notebook/domain/credential.py:28-142](), [docs/7-DEVELOPMENT/security.md:16-91](), [tests/test_order_by_validation.py:1-109]()

---

## 4. LangGraph Workflows & AI Integration

Complex AI operations are orchestrated using LangGraph state machines defined in `open_notebook/graphs/`.

### Transformation Workflow

The transformation graph defined in `open_notebook/graphs/transformation.py` processes source text or user input through a language model [open_notebook/graphs/transformation.py:20-111](). 

- **State Definition**: `TransformationState` manages `input_text`, `source`, `transformation`, and `output` [open_notebook/graphs/transformation.py:20-25]().
- **Prompt Rendering**: Uses `ai_prompter.Prompter` with safe templates to render execution instructions [open_notebook/graphs/transformation.py:55-57]().
- **Model Provisioning**: Calls `provision_langchain_model()` to instantiate the model runner [open_notebook/graphs/transformation.py:63-68]().
- **Safety Checks**: Validates response metadata for finish reasons to raise `IncompleteGenerationError` if output is truncated [open_notebook/graphs/transformation.py:72-81](), cleans thinking tokens via `clean_thinking_content()` [open_notebook/graphs/transformation.py:83-85](), and saves insights back to the source record [open_notebook/graphs/transformation.py:94-95]().

### Generic Pattern Chains

The generic pattern chain in `open_notebook/graphs/prompt.py` defines `PatternChainState` and `call_model()` to execute prompt templates with optional output parsers [open_notebook/graphs/prompt.py:1-41]().

```mermaid
graph TB
    InputState["TransformationState<br/>open_notebook/graphs/transformation.py"] --> RenderPrompt["Prompter.render()<br/>ai_prompter"]
    RenderPrompt --> BuildPayload["SystemMessage & HumanMessage Payload"]
    BuildPayload --> ProvisionModel["provision_langchain_model()<br/>open_notebook/ai/provision.py"]
    ProvisionModel --> InvokeModel["chain.ainvoke(payload)"]
    InvokeModel --> CheckFinish{"Incomplete Generation?"}
    CheckFinish -- "Yes" --> RaiseErr["Raise IncompleteGenerationError"]
    CheckFinish -- "No" --> Clean["clean_thinking_content()<br/>open_notebook/utils/text_utils.py"]
    Clean --> Save["source.add_insight()<br/>open_notebook/domain/notebook.py"]
```

**Sources:** [open_notebook/graphs/transformation.py:20-111](), [open_notebook/graphs/prompt.py:1-49]()

---

## 5. Content Processing, Utilities & Encryption

Cross-cutting content processing utilities in `open_notebook/utils/` transform raw text and files into searchable, LLM-ready context:

- **Chunking (`utils/chunking.py`)**: Utilizes LangChain content-aware splitters with a default chunk size of 400 tokens and 15% overlap [docs/7-DEVELOPMENT/content-processing.md:5-17]().
- **Embedding (`utils/embedding.py`)**: Generates single and batch embeddings (`generate_embedding`, `generate_embeddings`) with mean pooling and automatic batching to stay under provider payload limits [docs/7-DEVELOPMENT/content-processing.md:18-34]().
- **Context Building (`utils/context_builder.py`)**: Assembles notebook and source contexts (`build_notebook_context`, `build_source_context`) honoring token budgets and inclusion configurations [docs/7-DEVELOPMENT/content-processing.md:36-44]().
- **Encryption (`utils/encryption.py`)**: Implements field-level Fernet encryption (AES-128-CBC + HMAC-SHA256) keyed via PBKDF2-HMAC-SHA256 with explicit `pbkdf2v1:` markers [docs/7-DEVELOPMENT/content-processing.md:45-54]().

**Sources:** [docs/7-DEVELOPMENT/content-processing.md:1-57]()

---

## 6. Database Migrations

Open Notebook utilizes an asynchronous migration runner for SurrealDB schema and function definitions located in `open_notebook/database/migrations/` [open_notebook/database/async_migrate.py:1-124]().

### Migration Architecture

- **`AsyncMigration`**: Reads individual `.surrealql` migration files, cleaning comment lines and whitespace [open_notebook/database/async_migrate.py:13-34]().
- **`AsyncMigrationRunner` & `AsyncMigrationManager`**: Sequences up and down migrations, tracking versions against the database [open_notebook/database/async_migrate.py:52-124]().
- **Function Definitions**: Complex database logic, such as text and vector search retrieval functions (e.g., migration 25), are defined directly in SurrealQL and verified through regression tests [open_notebook/database/migrations/25.surrealql:1-79](), [tests/test_text_search_parent.py:22-127]().

```mermaid
graph TB
    Startup["API Startup Lifecycle<br/>api/main.py"] --> Manager["AsyncMigrationManager<br/>open_notebook/database/async_migrate.py"]
    Manager --> ReadFiles["Read .surrealql Files<br/>open_notebook/database/migrations/"]
    ReadFiles --> Runner["AsyncMigrationRunner.run_all()"]
    Runner --> DBQuery["connection.query(self.sql)<br/>SurrealDB"]
    DBQuery --> Verify["Regression Tests<br/>tests/test_text_search_parent.py"]
```

**Sources:** [open_notebook/database/async_migrate.py:1-124](), [open_notebook/database/migrations/25.surrealql:1-79](), [tests/test_text_search_parent.py:22-127]()

---

# Page: Code Quality & CI/CD

# Code Quality & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/ideas.yml](.github/DISCUSSION_TEMPLATE/ideas.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/installation_issue.yml](.github/ISSUE_TEMPLATE/installation_issue.yml)
- [.github/RELEASE_PROCESS.md](.github/RELEASE_PROCESS.md)
- [.github/workflows/build-and-release.yml](.github/workflows/build-and-release.yml)
- [.github/workflows/build-dev.yml](.github/workflows/build-dev.yml)
- [.github/workflows/docs-links.yml](.github/workflows/docs-links.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/7-DEVELOPMENT/decisions/ADR-005-release-confidence-process.md](docs/7-DEVELOPMENT/decisions/ADR-005-release-confidence-process.md)
- [examples/docker-compose-single.yml](examples/docker-compose-single.yml)
- [scripts/release-test/docker-compose.release-test.yml](scripts/release-test/docker-compose.release-test.yml)
- [scripts/release-test/nginx.conf](scripts/release-test/nginx.conf)
- [scripts/release-test/rc-stack.sh](scripts/release-test/rc-stack.sh)
- [scripts/release-test/release-image-test.sh](scripts/release-test/release-image-test.sh)
- [supervisord.surrealdb.conf](supervisord.surrealdb.conf)

</details>



This page documents the code quality tools, automated testing infrastructure, continuous integration/continuous deployment (CI/CD) pipelines, issue governance templates, and release processes used in Open Notebook.

For local development workflows and instructions, see [Development Setup](). For backend-specific extensions, consult [Backend Development](); for frontend component conventions, see [Frontend Development]().

---

## Purpose and Scope

Open Notebook maintains high software reliability and correctness by combining static code analysis, strict type checking, comprehensive unit/integration test suites, path-filtered continuous integration, and a rigorous risk-based release confidence process.

Sources: [.github/workflows/test.yml:1-12](), [.github/RELEASE_PROCESS.md:1-22]()

---

## Quality Tooling Architecture

The project employs isolated tooling pipelines for the Python backend and the TypeScript/React frontend, integrated centrally through GitHub Actions.

```mermaid
graph TB
    subgraph "Frontend Quality Tools"
        TS["TypeScriptCompiler"]
        Vitest["VitestTestRunner"]
        ESLint["ESLintLinter"]
    end
    
    subgraph "Backend Quality Tools"
        Ruff["RuffLinterAndFormatter"]
        Mypy["MypyTypeChecker"]
        Pytest["PytestTestRunner"]
    end
    
    subgraph "CI Pipelines"
        GHA_Test["TestWorkflow<br/>test.yml"]
        GHA_BuildDev["DevBuildWorkflow<br/>build-dev.yml"]
        GHA_Release["ReleaseWorkflow<br/>build-and-release.yml"]
    end
    
    subgraph "Release & Verification"
        ReleaseTest["ReleaseImageTest<br/>release-image-test.sh"]
        RCStack["RCStack<br/>rc-stack.sh"]
    end
    
    GHA_Test --> Pytest
    GHA_Test --> Mypy
    GHA_Test --> Ruff
    GHA_Test --> Vitest
    GHA_Test --> ESLint
    
    GHA_Dev --> GHA_BuildDev
    GHA_Release --> ReleaseTest
    ReleaseTest --> RCStack
```

**Quality Tooling Ecosystem**

Sources: [.github/workflows/test.yml:1-162](), [.github/workflows/build-dev.yml:1-104](), [.github/RELEASE_PROCESS.md:32-84]()

---

## Backend and Frontend Quality Tools

### Ruff: Python Linting and Formatting
Ruff is utilized for checking code quality and enforcing consistent formatting across the entire backend package. The CI backend lint task executes Ruff checks and style verification [.github/workflows/test.yml:62-66]().

### MyPy: Python Static Type Checking
MyPy checks type correctness across the Python modules. Configuration rules in `mypy.ini` allow gradual strictness with specific exclusions for highly dynamic components [mypy.ini:1-19]().

### Pytest: Python Testing Framework
Pytest executes unit and API integration tests under `tests/`, producing XML coverage reports for validation [.github/workflows/test.yml:35-42]().

### Vitest & ESLint: Frontend Quality Stack
Frontend testing utilizes Vitest with the `v8` coverage provider [frontend/vitest.config.ts:1-20](), alongside ESLint for code style enforcement and `npm run build` for production artifact verification [.github/workflows/test.yml:109-162]().

Sources: [.github/workflows/test.yml:35-162](), [mypy.ini:1-19](), [frontend/vitest.config.ts:1-20]()

---

## GitHub Actions CI Workflows

The repository uses multiple specialised GitHub Actions workflows to govern pull requests, pushes, and release publication.

```mermaid
graph LR
    PR["Pull Request / Push"] --> TestYML["tests.yml<br/>Backend & Frontend Suites"]
    PR --> BuildDevYML["build-dev.yml<br/>Path Filter & Dev Build"]
    PR --> DocsLinksYML["docs-links.yml<br/>Markdown Link Check"]
    Release["GitHub Release Published"] --> ReleaseYML["build-and-release.yml<br/>Multi-Platform Artifacts"]
```

**Workflow Execution Graph**

### 1. Test Workflow (`test.yml`)
Triggers on pull requests and pushes to `main` (ignoring markdown and doc files) [.github/workflows/test.yml:3-11](). It concurrently runs:
- **Backend Tests**: Sets up `uv`, installs dependencies, and runs `pytest` with XML coverage output [.github/workflows/test.yml:24-43]().
- **Backend Lint & Typecheck**: Executes Ruff lint/format checks [.github/workflows/test.yml:62-66]() and MyPy type analysis [.github/workflows/test.yml:86-87]().
- **Frontend Suite**: Runs `npm ci`, `npm run test:coverage`, ESLint, and a full production build [.github/workflows/test.yml:107-162]().

### 2. Development Build Workflow (`build-dev.yml`)
Handles path-filtered Docker builds on pushes to `main` and pull requests [.github/workflows/build-dev.yml:1-104](). It uses `dorny/paths-filter` to detect changes in core application directories (`open_notebook/`, `api/`, `commands/`, `frontend/`, `Dockerfile*`, `pyproject.toml`) [.github/workflows/build-dev.yml:90-103](). On pushes to `main`, it builds and pushes `v1-dev` tags to GHCR and Docker Hub [.github/workflows/build-dev.yml:162-170]().

### 3. Build and Release Workflow (`build-and-release.yml`)
Triggered via release publications or manual dispatch (`workflow_dispatch`) [.github/workflows/build-and-release.yml:3-13](). Extracts the semantic version from `pyproject.toml` [.github/workflows/build-and-release.yml:32-37](), logs into GHCR and Docker Hub, and concurrently builds multi-platform (`linux/amd64`, `linux/arm64`) regular and single-container variants [.github/workflows/build-and-release.yml:128-135, 210-215]().

### 4. Documentation Link Check (`docs-links.yml`)
Scans modified markdown files and validates relative cross-references using `scripts/check_md_links.py` [.github/workflows/docs-links.yml:1-19]().

Sources: [.github/workflows/test.yml:1-162](), [.github/workflows/build-dev.yml:1-104](), [.github/workflows/build-and-release.yml:1-215](), [.github/workflows/docs-links.yml:1-19]()

---

## Issue and Discussion Templates

To structure contributions, bug reports, and setup troubleshooting, Open Notebook provides curated templates:
- **Bug Report (`bug_report.yml`)**: Enforces reproducibility confirmation, step capture, logs/screenshots, and environment metadata [.github/ISSUE_TEMPLATE/bug_report.yml:1-115]().
- **Installation Issue (`installation_issue.yml`)**: Guides users through setup diagnostics, environment files, and Docker compose snippets with redaction warnings [.github/ISSUE_TEMPLATE/installation_issue.yml:1-148]().
- **Idea / Feature Proposal (`ideas.yml`)**: Focuses discussions on goals, friction points, and outcomes prior to code implementation [.github/DISCUSSION_TEMPLATE/ideas.yml:1-73]().
- **Configuration (`config.yml`)**: Disables blank issues and provides direct links to the CustomGPT Installation Assistant, Discord, and GitHub Discussions [.github/ISSUE_TEMPLATE/config.yml:1-17]().

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-17](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-115](), [.github/ISSUE_TEMPLATE/installation_issue.yml:1-148](), [.github/DISCUSSION_TEMPLATE/ideas.yml:1-73]()

---

## Release Process & Confidence Framework

The release process follows a flow-driven model defined in [.github/RELEASE_PROCESS.md:1-146]() and is structured around maintainer confidence and rigorous artifact testing.

### The Confidence Process
1. **Changelog Audit**: Diffs `git log <last-tag>..main` against the `[Unreleased]` changelog section [.github/RELEASE_PROCESS.md:37-43]().
2. **Risk-Based Test Matrix**: Categorizes verification needs into automated high-confidence checks (Bucket A), automatable items (Bucket B), and manual/maintainer verification (Bucket C) [.github/RELEASE_PROCESS.md:44-61]().
3. **The Image Gate**: Tests built artifacts rather than raw source code using `scripts/release-test/release-image-test.sh` [.github/RELEASE_PROCESS.md:64-84]().

```mermaid
sequenceDiagram
    participant Maintainer as ReleaseOwner
    participant Script as release-image-test.sh
    participant Compose as docker-compose.release-test.yml
    participant DB as SurrealDBContainer
    participant App as OpenNotebookAppContainer

    Maintainer->>Script: Run release-image-test.sh all <new-image> <old-image>
    Script->>Compose: Boot fresh stack (fresh install scenario)
    Compose->>DB: Start surrealdb:v2
    Compose->>App: Start app container, apply migrations on boot
    Script->>App: Create test notebook and source, verify worker processing
    Script->>Compose: Tear down fresh stack
    Script->>Compose: Boot old image (upgrade scenario)
    Script->>App: Seed data on old image version
    Script->>Compose: Swap container image to <new-image> on same volume
    Script->>App: Verify schema migrations and data survival
```

**Image Gate Validation Flow**

### Release Utilities
- `scripts/release-test/release-image-test.sh`: Executes automated `fresh`, `upgrade`, and probe tests against real container instances [.scripts/release-test/release-image-test.sh:1-150]().
- `scripts/release-test/docker-compose.release-test.yml`: Configures isolated SurrealDB, application, and Nginx proxy services for validation [.scripts/release-test/docker-compose.release-test.yml:1-49]().
- `scripts/release-test/rc-stack.sh`: Spawns an isolated browsable release candidate stack, optionally importing production data dumps for visual inspection [.scripts/release-test/rc-stack.sh:1-96]().

Sources: [.github/RELEASE_PROCESS.md:1-146](), [scripts/release-test/release-image-test.sh:1-150](), [scripts/release-test/docker-compose.release-test.yml:1-48](), [scripts/release-test/rc-stack.sh:1-95]()

---

## Documentation Export Utility

To aid LLM context bundling and external reference generation, the repository includes `scripts/export_docs.py`, which traverses the `docs/` hierarchy, concatenates Markdown chapters, and constructs automated table of contents mappings.

Sources: [scripts/export_docs.py:1-108]()

---

# Page: Architecture Decision Records

# Architecture Decision Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.dev.md](README.dev.md)
- [api/AGENTS.md](api/AGENTS.md)
- [commands/embedding_commands.py](commands/embedding_commands.py)
- [commands/source_commands.py](commands/source_commands.py)
- [docs/7-DEVELOPMENT/api-reference.md](docs/7-DEVELOPMENT/api-reference.md)
- [docs/7-DEVELOPMENT/architecture.md](docs/7-DEVELOPMENT/architecture.md)
- [docs/7-DEVELOPMENT/change-playbooks.md](docs/7-DEVELOPMENT/change-playbooks.md)
- [docs/7-DEVELOPMENT/credentials.md](docs/7-DEVELOPMENT/credentials.md)
- [docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)
- [docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md](docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md)
- [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)
- [docs/7-DEVELOPMENT/decisions/README.md](docs/7-DEVELOPMENT/decisions/README.md)
- [tests/test_embed_source_partial_cleanup.py](tests/test_embed_source_partial_cleanup.py)
- [tests/test_source_deleted_before_processing.py](tests/test_source_deleted_before_processing.py)

</details>



## Purpose and Scope
This page summarizes the Architecture Decision Records (ADRs) established for Open Notebook (`https://github.com/lfnovo/open-notebook`), detailing the structural choices, technical constraints, and rationale governing the codebase. ADRs serve as the immutable project memory located in `docs/7-DEVELOPMENT/decisions/`, capturing *why* systems are architected in a specific manner to prevent regressions or undocumented refactoring [docs/7-DEVELOPMENT/decisions/README.md:1-18]().

Sources: [docs/7-DEVELOPMENT/decisions/README.md:1-18]()

---

## 1. Credential Encryption and Versioned Ciphertext (ADR-009)

### Context & Decision
Open Notebook stores user-configured AI provider credentials as individual `Credential` records in SurrealDB [docs/7-DEVELOPMENT/credentials.md:5-8](). To protect sensitive API keys at rest while maintaining backwards compatibility, **ADR-009** dictates that credential values are encrypted using PBKDF2 key derivation with versioned ciphertext prefixed by a `pbkdf2v1:` marker [docs/7-DEVELOPMENT/decisions/README.md:53-53](). 

The core encryption utility operates within `open_notebook/domain/credential.py`, where `api_key` values are encrypted via `encrypt_value()` before database persistence and transparently decrypted during `ObjectModel.get()` and list operations [docs/7-DEVELOPMENT/credentials.md:25-26]().

### Data Flow & Migration
Existing legacy unencrypted or older-format keys are migrated via the admin REST endpoint `POST /api/credentials/migrate-encryption` [docs/7-DEVELOPMENT/credentials.md:35-38](). The migration routine reads raw database rows, attempts decryption, writes back only on success, and supports idempotent execution [docs/7-DEVELOPMENT/credentials.md:62-66]().

```mermaid
graph TD
    subgraph "Client / API"
        A["POST /api/credentials/migrate-encryption"] --> B["credentials_service.py"]
    end

    subgraph "Domain & Encryption Layer"
        B --> C["Credential.get()"]
        C --> D["decrypt_value()"]
        D --> E{"Has pbkdf2v1: marker?"}
        E -- "No (Legacy)" --> F["Upgrade via PBKDF2 Key Derivation"]
        E -- "Yes" --> G["Decrypt with OPEN_NOTEBOOK_ENCRYPTION_KEY"]
        F --> H["Credential.save()"]
        G --> H
    end

    subgraph "SurrealDB"
        H --> I[("Credential Record")]
    end
```
*Figure 1: Credential encryption migration flow showing versioned ciphertext processing.*

Sources: [docs/7-DEVELOPMENT/decisions/README.md:53-53](), [docs/7-DEVELOPMENT/credentials.md:5-66]()

---

## 2. Migration Granularity (ADR-006)

### Context & Decision
Database schema changes and backend code evolutions must remain tightly synchronized. **ADR-006** establishes that **migration granularity follows merge granularity, not release granularity** [docs/7-DEVELOPMENT/decisions/README.md:50-50](). 

Every pull request that modifies database schemas must introduce its own numbered schema migration file (`N.surrealql`) and corresponding down-migration (`N_down.surrealql`) under `open_notebook/database/migrations/` [docs/7-DEVELOPMENT/change-playbooks.md:15-18](). This prevents massive, monolithic migration scripts at release boundaries and ensures atomic, incremental evolution of SurrealDB schemas.

Sources: [docs/7-DEVELOPMENT/decisions/README.md:50-50](), [docs/7-DEVELOPMENT/change-playbooks.md:15-18]()

---

## 3. Notebook-Scoped Search (ADR-008)

### Context & Decision
Users often need to restrict full-text and vector search results to specific notebooks rather than querying the entire global corpus. **ADR-008** specifies that **notebook scope is implemented as an optional filter on existing search functions** rather than spawning distinct, specialized search subsystems [docs/7-DEVELOPMENT/decisions/README.md:52-52]().

SurrealDB search functions (`fn::text_search` and `fn::vector_search`) accept an optional `notebook_id` parameter [docs/7-DEVELOPMENT/architecture.md:77-78](). When provided, the database graph edges (`reference` pointing from sources to notebooks) are evaluated as part of the query predicate, keeping search ranking logic unified across scoped and unscoped contexts.

Sources: [docs/7-DEVELOPMENT/decisions/README.md:52-52](), [docs/7-DEVELOPMENT/architecture.md:77-78]()

---

## 4. Design Token System (ADR-011)

### Context & Decision
To maintain visual consistency across the Next.js 16 frontend without UI regressions, **ADR-011** mandates that **visual identity is governed by a strict token contract defined in `globals.css`** [docs/7-DEVELOPMENT/decisions/README.md:54-54](). 

All color palettes, typography scales, spacing variables, and component styling map directly to these CSS custom properties. UI components leverage Tailwind CSS classes configured against these tokens, and visual changes undergo interactive review through the dedicated development route (`/dev/design`) before acceptance into production components.

Sources: [docs/7-DEVELOPMENT/decisions/README.md:54-54]()

---

## 5. Domain Error Contracts and Fetch Safety (ADR-013 & ADR-004)

### Context & Decision
Background worker queues (managed via `surreal-commands`) and REST API routers interact heavily with domain entities. Under legacy implementations, generic fetch failures and missing records were conflated, causing background jobs to mistakenly treat temporary database transaction conflicts as permanent record deletions (or vice-versa), leading to worker queue starvation.

**ADR-013** resolves this by enforcing that `ObjectModel.get()` raises `NotFoundError` **only** when a record is verifiably missing from the database [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:1-14](). Any infrastructural or SurrealDB v2 transaction conflict raises `DatabaseOperationError` chained to the original exception [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:7-13]().

### Background Worker Retry Integration
Background commands (`commands/source_commands.py`, `commands/embedding_commands.py`) leverage this error contract within their `@command` decorators [commands/source_commands.py:44-63](). Transient errors (`DatabaseOperationError`, network hiccups) trigger exponential backoff retries, while permanent errors (`ValueError`, `NotFoundError`) trigger `stop_on` clauses to fail the job immediately without stalling downstream queue processing [commands/source_commands.py:47-62](), [commands/embedding_commands.py:31-42]().

```mermaid
graph TD
    subgraph "Execution Layer"
        A["process_source_command()"] --> B["Source.get(source_id)"]
    end

    subgraph "ObjectModel Error Contract (ADR-013)"
        B --> C{"Record exists in SurrealDB?"}
        C -- "No" --> D["Raise NotFoundError"]
        C -- "Yes / DB Error" --> E{"Transaction Conflict?"}
        E -- "Yes" --> F["Raise DatabaseOperationError"]
        E -- "No" --> G["Return Source Instance"]
    end

    subgraph "Surreal-Commands Retry Policy (ADR-004)"
        D --> H["Caught by command: stop_on=[NotFoundError, ValueError]"]
        F --> I["Transient Retry: Exponential Jitter (max_attempts=15)"]
        H --> J["Mark Job Permanently Failed (Prevents Queue Starvation)"]
    end
```
*Figure 2: Error contract segregation and background worker retry flow.*

Sources: [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:1-30](), [commands/source_commands.py:44-63](), [commands/embedding_commands.py:31-42]()

---

## Summary Table of Key Architecture Decisions

| Record | Title | Core Rationale & Impact |
| :--- | :--- | :--- |
| **[ADR-001](docs/7-DEVELOPMENT/decisions/ADR-001-surrealdb.md)** | SurrealDB as the database | Unifies documents, graph edges, full-text (BM25), and vector search into a single engine [docs/7-DEVELOPMENT/architecture.md:31-31](). |
| **[ADR-004](docs/7-DEVELOPMENT/decisions/ADR-004-background-workers.md)** | Long-running work runs on background workers | Offloads heavy tasks (`process_source`, `generate_podcast`, embedding) to `surreal-commands` [docs/7-DEVELOPMENT/architecture.md:30-30](). |
| **[ADR-006](docs/7-DEVELOPMENT/decisions/ADR-006-migration-granularity.md)** | Migration granularity follows merge granularity | Database schemas evolve atomically per PR rather than bundled into major releases [docs/7-DEVELOPMENT/decisions/README.md:50-50](). |
| **[ADR-008](docs/7-DEVELOPMENT/decisions/ADR-008-notebook-scoped-search.md)** | Notebook scope is an optional search filter | Avoids duplicate search index pipelines by passing `notebook_id` filters directly into `fn::text_search` [docs/7-DEVELOPMENT/decisions/README.md:52-52](). |
| **[ADR-009](docs/7-DEVELOPMENT/decisions/ADR-009-pbkdf2-credential-encryption.md)** | PBKDF2 credential key derivation | Secures API keys at rest using versioned ciphertext (`pbkdf2v1:`) and migration tooling [docs/7-DEVELOPMENT/decisions/README.md:53-53](). |
| **[ADR-011](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md)** | Visual identity token contract in `globals.css` | Enforces centralized styling rules reviewed via `/dev/design` [docs/7-DEVELOPMENT/decisions/README.md:54-54](). |
| **[ADR-012](docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md)** | Provider endpoint overrides declared in registry | Maps regional base URLs (e.g. SiliconFlow) securely through `optional_env` specs [docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md:1-29](). |
| **[ADR-013](docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md)** | `ObjectModel.get` raises `NotFoundError` only for missing records | Prevents DB transaction conflicts from being misclassified as permanent missing records [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:1-14](). |

Sources: [docs/7-DEVELOPMENT/decisions/README.md:43-58](), [docs/7-DEVELOPMENT/architecture.md:30-31](), [docs/7-DEVELOPMENT/decisions/ADR-012-provider-endpoint-overrides.md:1-29](), [docs/7-DEVELOPMENT/decisions/ADR-013-objectmodel-get-error-contract.md:1-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/2-CORE-CONCEPTS/ai-context-rag.md](docs/2-CORE-CONCEPTS/ai-context-rag.md)
- [docs/2-CORE-CONCEPTS/chat-vs-transformations.md](docs/2-CORE-CONCEPTS/chat-vs-transformations.md)
- [docs/2-CORE-CONCEPTS/index.md](docs/2-CORE-CONCEPTS/index.md)
- [docs/2-CORE-CONCEPTS/notebooks-sources-notes.md](docs/2-CORE-CONCEPTS/notebooks-sources-notes.md)
- [docs/3-USER-GUIDE/chat-effectively.md](docs/3-USER-GUIDE/chat-effectively.md)
- [docs/3-USER-GUIDE/citations.md](docs/3-USER-GUIDE/citations.md)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used within the Open Notebook codebase. It is designed to help onboarding engineers navigate the technical language and architectural patterns of the system.

## Core Domain Entities

These entities represent the primary data structures within the system, managed via the `ObjectModel` base class.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Notebook** | The top-level organizational unit. Acts as a container for Sources, Notes, and Chat Sessions. | [open_notebook/domain/notebook.py:20-26]() |
| **Source** | Research material ingested into a Notebook. Contains extracted `full_text` and metadata. | [open_notebook/domain/notebook.py:34-46]() |
| **Note** | User-created content or AI-generated summaries associated with a Notebook. | [open_notebook/domain/notebook.py:52-68]() |
| **Insight** | AI-generated transformations applied to a specific Source, stored as first-class records. | [open_notebook/domain/notebook.py:85-92]() |
| **ChatSession** | A persisted conversation thread within a Notebook, managed by LangGraph. | [open_notebook/domain/notebook.py:140-157]() |

Sources: [open_notebook/domain/notebook.py:20-157]()

## Technical Jargon & Abbreviations

### AI & LLM Space
*   **Esperanto**: The internal abstraction library used to provide a unified interface for multiple AI providers (OpenAI, Anthropic, Ollama, etc.). [pyproject.toml:42-42]()
*   **Model Provisioning**: The process of dynamically selecting and configuring a LangChain-compatible model instance based on user settings or overrides. [tests/test_domain.py:18-18]()
*   **Vectorization**: The process of converting text chunks into high-dimensional numerical vectors (embeddings) using configured embedding models. [tests/test_search_api.py:131-154]()
*   **Prompting Engine**: The `ai-prompter` library used to manage Jinja2-based templates for LLM interactions. [pyproject.toml:41-41]()

### Infrastructure & Patterns
*   **ObjectModel**: A Pydantic-based base class that implements a Repository-like pattern for SurrealDB, providing `save()`, `get()`, and `get_all()` methods. [open_notebook/domain/base.py:32-37]()
*   **Surreal Commands**: A background task queue system where commands (like embedding or transformations) are submitted to SurrealDB and processed by an async worker. [pyproject.toml:45-45](), [open_notebook/domain/notebook.py:8-8]()
*   **Repository Pattern**: An abstraction layer over SurrealDB queries (`repo_query`, `repo_create`, `repo_update`, `repo_delete`) ensuring safe parameterization and connection management. [open_notebook/database/repository.py:103-190]()

Sources: [pyproject.toml:41-45](), [open_notebook/domain/notebook.py:8-8](), [open_notebook/domain/base.py:32-37](), [open_notebook/database/repository.py:103-190](), [tests/test_domain.py:18-18](), [tests/test_search_api.py:131-154]()

## Natural Language to Code Mapping

The following diagrams bridge the gap between conceptual system behavior and the specific code entities responsible for them.

### Chat Execution Workflow
This diagram shows how a user query flows through the domain and model integration logic.

```mermaid
graph LR
    Input[""User asks a question""] --> NotebookCtx["Notebook.get_context()"]
    
    subgraph "Domain Context Building"
        NotebookCtx --> GetSrc["Notebook.get_sources()"]
        NotebookCtx --> GetNotes["Notebook.get_notes()"]
    end
    
    subgraph "Model Integration"
        GetSrc --> MM["ModelManager"]
        MM --> ESP["esperanto (Library)"]
    end
    
    ESP --> AI["AI Provider Endpoint"]
    AI --> Output[""AI Response""]
```
Sources: [pyproject.toml:42-42](), [open_notebook/domain/notebook.py:34-82](), [tests/test_domain.py:18-18]()

### Notebook Deletion (Cascade Logic)
This diagram illustrates the cascade deletion preview and execution logic implemented in the domain layer to handle resources.

```mermaid
graph TD
    User[""Delete Notebook""] -- "notebook.get_delete_preview()" --> Preview["open_notebook/domain/notebook.py"]
    Preview -- "Calculates" --> Counts["note_count, exclusive_source_count"]
    
    User -- "notebook.delete()" --> DB_Logic["open_notebook/domain/base.py"]
    
    subgraph "Cascade Operations"
        DB_Logic --> DN["Delete linked Notes"]
        DB_Logic --> CS["Check reference counts for Sources"]
        CS -- "Exclusive" --> DS["Delete Exclusive Source"]
        CS -- "Shared" --> US["Unlink Source"]
    end
```
Sources: [open_notebook/domain/notebook.py:165-179](), [open_notebook/domain/base.py:32-37]()

## Data Flow & Implementation Details

### Repository Pattern (`ObjectModel`)
The system avoids direct DB drivers in domain logic. Instead, it uses `ObjectModel` to wrap repository functions.

| Method | Implementation Detail | Source |
| :--- | :--- | :--- |
| `get(id)` | Parses table name from ID and instantiates the correct subclass via `_get_class_by_table_name`. | [open_notebook/domain/base.py:106-127]() |
| `save()` | Validates the Pydantic model and performs either `repo_create` or `repo_update`. Updates timestamps. | [open_notebook/domain/base.py:154-171]() |
| `get_all(order_by)` | Implements regex-based validation on `order_by` strings to prevent SurrealQL injection. | [open_notebook/domain/base.py:40-71]() |

Sources: [open_notebook/domain/base.py:40-171]()

### Configuration & Persistence
The system uses environment variables and SurrealDB for persistent storage.

*   **Environment Configuration**: Configured via `.env` or environment variables such as `SURREAL_URL`, `OPEN_NOTEBOOK_ENCRYPTION_KEY`, and `OPEN_NOTEBOOK_CHUNK_SIZE`. [.env.example:10-24](), [.env.example:66-67]()
*   **Database Management**: SurrealDB is used as the primary data store, managed asynchronously through `db_connection()`. [open_notebook/database/repository.py:87-101]()

Sources: [.env.example:10-67](), [open_notebook/database/repository.py:87-101]()