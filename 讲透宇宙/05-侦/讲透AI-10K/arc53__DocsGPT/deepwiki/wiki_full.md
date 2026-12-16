# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [package-lock.json](package-lock.json)

</details>



DocsGPT is an open-source AI platform for building intelligent agents and assistants with private AI capabilities. It provides Agent Builder functionality, deep research tools, document analysis (PDF, Office, web content), multi-model support (choose your provider or run locally), and rich API connectivity for agents with actionable tools and integrations. The platform can be deployed anywhere with complete privacy control, making it suitable for both individual use and enterprise search applications.

This page provides a high-level overview of DocsGPT's architecture, core capabilities, and system components. For detailed installation instructions, see page [1.2]() Installation and Setup. For in-depth technical architecture details, see page [2]() System Architecture.

Sources: [README.md:10-11]()
</thinking>

## Key Capabilities

DocsGPT offers a comprehensive set of features for building AI-powered documentation and knowledge systems:

| Capability | Description |
|------------|-------------|
| **Document Support** | Reads PDF, DOCX, CSV, XLSX, EPUB, MD, RST, HTML, MDX, JSON, PPTX, and images |
| **Data Integration** | Ingests from URLs, sitemaps, Reddit, GitHub, Google Drive, and web crawlers |
| **Reliable Answers** | Provides hallucination-free responses with source citations in a clean UI |
| **Agent System** | Build and configure intelligent agents with custom prompts, tools, and sources |
| **API Keys** | Generate scoped keys linked to settings, documents, and models for integrations |
| **Actionable Tools** | Connect to APIs, tools, and MCP servers to enable LLM actions |
| **Pre-built Widgets** | HTML/React chat widgets, search tools, Discord/Telegram bots |
| **Multi-Model Support** | Works with OpenAI, Google Gemini, Anthropic Claude, Azure OpenAI, and local models (Ollama, llama_cpp) |
| **Flexible Deployment** | Run locally, in cloud, or on Kubernetes with complete privacy control |

Sources: [README.md:44-53]()

## System Architecture

DocsGPT follows a microservices-inspired architecture with clear separation between frontend, backend API, background processing, and storage layers. The system supports multiple deployment scenarios through environment configuration.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        WebUI["Web UI<br/>React + Vite<br/>Port 5173"]
        ReactWidget["React Widget<br/>docsgpt-react npm package"]
        HTMLWidget["HTML Widget<br/>Standalone Script"]
    end
    
    subgraph "Frontend State Management"
        Redux["Redux Store<br/>conversationSlice<br/>preferenceSlice<br/>uploadSlice"]
    end
    
    subgraph "Backend Services"
        FlaskAPI["app.py<br/>Flask Application<br/>Port 7091"]
        AuthLayer["authenticate_request()<br/>JWT Validation"]
        UserAPI["user/routes.py<br/>Agents, Sources, Prompts"]
        AnswerAPI["answer/routes.py<br/>Question Answering"]
        InternalAPI["internal/routes.py<br/>Index Uploads"]
        ConnectorAPI["connector/routes.py<br/>Google Drive, GitHub"]
    end
    
    subgraph "Background Processing"
        CeleryWorker["Celery Workers<br/>Document Processing"]
        CeleryBeat["Celery Beat<br/>Scheduled Syncs"]
        RedisBroker["Redis :6379/0<br/>Task Broker"]
        RedisResult["Redis :6379/1<br/>Task Results"]
        RedisCache["Redis :6379/2<br/>LLM Cache"]
    end
    
    subgraph "Data Storage"
        MongoDB["MongoDB :27017<br/>docsgpt database<br/>agents, sources,<br/>conversations"]
        VectorStores["Vector Stores<br/>FAISS, Elasticsearch,<br/>Qdrant, Milvus, LanceDB"]
        LocalFiles["Local Storage<br/>/inputs directory"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br/>OpenAI, Google Gemini,<br/>Anthropic, Azure, Ollama"]
        MCPServers["MCP Servers<br/>External Tools"]
        CloudStorage["Cloud Storage<br/>Google Drive, GitHub"]
    end
    
    WebUI --> Redux
    ReactWidget --> FlaskAPI
    HTMLWidget --> FlaskAPI
    Redux --> FlaskAPI
    
    FlaskAPI --> AuthLayer
    AuthLayer --> UserAPI
    AuthLayer --> AnswerAPI
    AuthLayer --> InternalAPI
    AuthLayer --> ConnectorAPI
    
    UserAPI --> RedisBroker
    AnswerAPI --> MongoDB
    AnswerAPI --> VectorStores
    AnswerAPI --> LLMProviders
    ConnectorAPI --> RedisBroker
    
    RedisBroker --> CeleryWorker
    CeleryBeat --> RedisBroker
    CeleryWorker --> RedisResult
    
    CeleryWorker --> MongoDB
    CeleryWorker --> VectorStores
    CeleryWorker --> LocalFiles
    CeleryWorker --> LLMProviders
    
    UserAPI --> MCPServers
    ConnectorAPI --> CloudStorage
```

Sources: [application/app.py:30-42](), [application/core/settings.py:12-138](), [application/celery_init.py:1-20]()

### Architecture Layers

DocsGPT's architecture is organized into five main layers:

1. **User Interface Layer**: Multiple interface options including a web UI (React + Vite on port 5173), an embeddable React widget (`docsgpt-react` npm package), and a standalone HTML widget. See page [5.1]() and [5.2]() for widget details.

2. **Frontend State Management**: Redux store manages application state through slices including `conversationSlice`, `preferenceSlice`, `uploadSlice`, and `sharedConversationSlice`. See page [2.1]() for frontend architecture.

3. **Backend API Services**: Flask application ([application/app.py:30-42]()) with blueprint-based routing:
   - `user/routes.py`: Agent, source, prompt, and API key management
   - `answer/routes.py`: Question answering with streaming responses
   - `internal/routes.py`: Internal index upload operations
   - `connector/routes.py`: Cloud connector integrations (Google Drive, GitHub)
   
   Authentication is handled via `authenticate_request()` middleware ([application/app.py:91-101]()) supporting JWT tokens. See page [6.3]() for authentication details.

4. **Background Processing Layer**: Celery workers handle asynchronous document processing, agent execution, and scheduled synchronization. Redis serves as both message broker (`:6379/0`), result backend (`:6379/1`), and LLM cache (`:6379/2`). See page [2.3]() for background processing architecture.

5. **Data Storage Layer**: 
   - MongoDB ([application/core/settings.py:21-22]()): Stores conversations, agents, sources, prompts, API keys
   - Vector Stores: FAISS, Elasticsearch, Qdrant, Milvus, or LanceDB for document embeddings
   - Local/S3 Storage: Document files in `/inputs` directory or S3-compatible storage
   
   See page [2.4]() for detailed storage architecture.

Sources: [application/app.py:1-115](), [application/core/settings.py:12-138](), [application/celery_init.py:1-20]()

## Core Components

### Frontend

The frontend is built with React, TypeScript, and Vite, providing a modern and responsive user interface. It uses Redux for state management and is organized around several key components:

- **Navigation**: Manages the sidebar and navigation between different sections
- **Conversation**: Handles the chat interface for user queries
- **Settings**: Provides configuration options for documents, API keys, and tools

```mermaid
classDiagram
    class App {
        +render()
    }
    
    class Navigation {
        +navOpen: boolean
        +setNavOpen: function
        +resetConversation()
        +fetchConversations()
        +newChat()
    }
    
    class Conversation {
        +queries: array
        +getAnswer()
        +handleQuestion()
        +streamAnswer()
    }
    
    class ReduxStore {
        +conversationSlice
        +preferenceSlice
        +sharedConversationSlice
    }
    
    class PreferenceState {
        +apiKey: string
        +prompt: object
        +selectedDocs: Doc
        +token: string
        +agents: Agent[]
    }
    
    App --> Navigation
    App --> Conversation
    Navigation --> ReduxStore: uses
    Conversation --> ReduxStore: uses
    ReduxStore --> PreferenceState: contains
```

Sources: [frontend/src/Navigation.tsx:55-105](), [frontend/src/store.ts:48-57](), [frontend/src/preferences/preferenceSlice.ts:13-55]()

### Backend API Blueprints

The Flask backend ([application/app.py:30-42]()) is organized into four main blueprints, each registered with the application:

| Blueprint | Purpose | Key Routes |
|-----------|---------|------------|
| `answer` | Question answering and streaming responses | `/api/answer`, `/api/stream`, `/api/feedback` |
| `user` | Agent, source, prompt, and analytics management | `/api/create_agent`, `/api/upload`, `/api/create_api_key` |
| `internal` | Internal system operations | `/api/upload_index` (index file uploads) |
| `connector` | Cloud integrations | `/api/connectors/google_drive`, `/api/connectors/github` |

The backend runs on port 7091 with Gunicorn WSGI server in production ([application/Dockerfile:87]()) and uses Flask development server locally. Authentication is enforced via `authenticate_request()` middleware ([application/app.py:91-101]()) which validates JWT tokens from the `Authorization` header.

Celery workers handle long-running tasks including document ingestion (`ingest_task`, `ingest_remote_task`), agent execution, and scheduled synchronization via Celery Beat. See page [2.3]() for Celery architecture details.

Sources: [application/app.py:30-42](), [application/Dockerfile:86-87](), [application/app.py:91-101]()

### RAG System Architecture

The Retrieval-Augmented Generation (RAG) system is the core of DocsGPT, enabling accurate question answering with source citations. It consists of three main subsystems:

#### 1. Document Ingestion Pipeline

Documents are processed through a multi-stage pipeline:

```mermaid
graph LR
    subgraph "Input Sources"
        LocalUpload["Local File Upload"]
        URLCrawl["Web Crawler"]
        Connectors["Google Drive<br/>GitHub"]
    end
    
    subgraph "API Layer"
        UploadEndpoint["/api/upload"]
        RemoteEndpoint["/api/remote"]
        ConnectorEndpoint["/api/connectors/*"]
    end
    
    subgraph "Task Queue"
        IngestTask["ingest_task()"]
        IngestRemoteTask["ingest_remote_task()"]
        IngestConnectorTask["ingest_connector_task()"]
    end
    
    subgraph "Worker Processing"
        Extract["SimpleDirectoryReader<br/>Extract & Parse"]
        Chunk["Chunker<br/>Split Documents"]
        Embed["embed_and_store_documents()"]
        VectorIndex["Build Vector Index"]
    end
    
    subgraph "Storage"
        SaveFiles["Save to /inputs<br/>index.faiss, index.pkl"]
        UpdateMongo["Update sources<br/>collection in MongoDB"]
        VectorStore["FAISS/Elasticsearch/Qdrant"]
    end
    
    LocalUpload --> UploadEndpoint
    URLCrawl --> RemoteEndpoint
    Connectors --> ConnectorEndpoint
    
    UploadEndpoint --> IngestTask
    RemoteEndpoint --> IngestRemoteTask
    ConnectorEndpoint --> IngestConnectorTask
    
    IngestTask --> Extract
    IngestRemoteTask --> Extract
    IngestConnectorTask --> Extract
    
    Extract --> Chunk
    Chunk --> Embed
    Embed --> VectorIndex
    
    VectorIndex --> SaveFiles
    VectorIndex --> UpdateMongo
    VectorIndex --> VectorStore
```

See page [2.5]() for detailed RAG system architecture and page [3.4.1]() for document upload details.

Sources: [application/core/settings.py:35-45](), [application/celery_init.py:1-20]()

#### 2. Question Answering Flow

When a user asks a question, the system follows this process:

```mermaid
graph TB
    subgraph "Request Handling"
        UserQuestion["User Question<br/>+ conversation_id<br/>+ agent_id"]
        AnswerEndpoint["/api/answer<br/>or /api/stream"]
        AuthCheck["authenticate_request()"]
    end
    
    subgraph "Agent & Retrieval"
        AgentRetrieval["Retrieve Agent Config<br/>from MongoDB"]
        AgentCreator["AgentCreator.create_agent()"]
        RetrieverCreator["RetrieverCreator.create_retriever()"]
        VectorSearch["Vector Store Query"]
        ContextChunks["Relevant Document Chunks"]
    end
    
    subgraph "LLM Generation"
        PromptConstruction["Construct Prompt<br/>system + context + query"]
        LLMCreator["LLMCreator.create_llm()"]
        StreamingResponse["Server-Sent Events<br/>id, thought, source,<br/>tool_calls, answer"]
    end
    
    subgraph "Persistence"
        SaveConversation["save_conversation()<br/>to MongoDB"]
    end
    
    UserQuestion --> AnswerEndpoint
    AnswerEndpoint --> AuthCheck
    AuthCheck --> AgentRetrieval
    AgentRetrieval --> AgentCreator
    AgentCreator --> RetrieverCreator
    RetrieverCreator --> VectorSearch
    VectorSearch --> ContextChunks
    
    ContextChunks --> PromptConstruction
    AgentCreator --> PromptConstruction
    PromptConstruction --> LLMCreator
    LLMCreator --> StreamingResponse
    StreamingResponse --> SaveConversation
```

The system uses factory classes (`AgentCreator`, `RetrieverCreator`, `LLMCreator`) to instantiate components based on configuration. Responses are streamed via Server-Sent Events with multiple event types (id, thought, source, tool_calls, answer, error, end). See page [3.1]() for conversation interface details and page [4.3]() for streaming architecture.

Sources: [application/api/answer/routes.py:1-540]()

#### 3. Supported Vector Stores

DocsGPT supports multiple vector store backends, configurable via `VECTOR_STORE` environment variable ([application/core/settings.py:38-39]()):

| Vector Store | Configuration | Use Case |
|--------------|---------------|----------|
| **FAISS** | Local file-based | Default, good for local deployments |
| **Elasticsearch** | `ELASTIC_URL`, `ELASTIC_CLOUD_ID` | Production, full-text + vector search |
| **Qdrant** | `QDRANT_URL`, `QDRANT_LOCATION` | Cloud-native, high performance |
| **Milvus** | `MILVUS_URI`, `MILVUS_TOKEN` | Scalable, enterprise deployments |
| **LanceDB** | `LANCEDB_PATH` | Embedded, local deployments |

See page [2.4]() for detailed vector store configuration.

Sources: [application/core/settings.py:38-122]()

## Agent System

DocsGPT implements a comprehensive agent-based architecture where agents encapsulate complete AI configurations. Agents are composable entities that bind together:

- **Prompts**: System instructions and behavior templates
- **Sources**: Knowledge base documents and vector indices
- **Tools**: External capabilities and MCP servers
- **Retriever Settings**: Search parameters and chunk configuration

### Agent Types and Lifecycle

```mermaid
graph TB
    subgraph "Agent Types"
        PersonalAgent["Personal Agent<br/>User-created<br/>Can be pinned"]
        SharedAgent["Shared Agent<br/>Public token<br/>Adoptable"]
        TemplateAgent["Template Agent<br/>Base configuration"]
    end
    
    subgraph "Agent Configuration"
        AgentMetadata["name, description,<br/>avatar, model"]
        SourceBinding["Source Documents<br/>Vector indices"]
        PromptBinding["Prompt Template<br/>System instructions"]
        ToolBinding["Tool Selection<br/>MCP servers"]
        RetrieverConfig["chunks, search params"]
    end
    
    subgraph "Agent API"
        CreateAgent["/api/create_agent"]
        UpdateAgent["/api/update_agent"]
        ShareAgent["/api/share_agent"]
        AdoptAgent["/api/adopt_agent"]
    end
    
    subgraph "Usage Contexts"
        Conversation["Regular Conversation"]
        SharedConversation["Shared Conversation"]
        APIKey["API Key Authentication"]
        Webhook["Webhook Execution"]
    end
    
    PersonalAgent --> AgentMetadata
    PersonalAgent --> SourceBinding
    PersonalAgent --> PromptBinding
    PersonalAgent --> ToolBinding
    PersonalAgent --> RetrieverConfig
    
    PersonalAgent --> CreateAgent
    PersonalAgent --> UpdateAgent
    PersonalAgent --> ShareAgent
    
    TemplateAgent -.adopts to.-> PersonalAgent
    PersonalAgent -.shares to.-> SharedAgent
    
    PersonalAgent --> Conversation
    SharedAgent --> SharedConversation
    PersonalAgent --> APIKey
    PersonalAgent --> Webhook
```

Agents can be managed through the Agents page in the UI or via API endpoints. Personal agents can be shared publicly (generating a unique identifier) or adopted from templates. Agents can also be linked to API keys for programmatic access and webhooks for external triggers.

See page [3.3]() for detailed agent management and page [5.4]() for API key integration.

Sources: [application/core/settings.py:42-43](), [README.md:44-53]()

## Multi-Model LLM Support

DocsGPT supports multiple LLM providers through a unified interface, allowing users to choose between cloud providers, local models, or hybrid setups.

### Supported LLM Providers

| Provider | Configuration | Models |
|----------|---------------|--------|
| **DocsGPT** | Public API (default) | gpt-4o-mini via DocsGPT Cloud |
| **OpenAI** | `API_KEY`, `LLM_NAME` | gpt-4o, gpt-4o-mini, gpt-3.5-turbo |
| **Google Gemini** | `API_KEY`, `LLM_PROVIDER=google` | gemini-2.5-flash, gemini-pro |
| **Anthropic** | `API_KEY`, `LLM_PROVIDER=anthropic` | claude-3-opus, claude-3-sonnet |
| **Azure OpenAI** | `OPENAI_API_BASE`, `AZURE_DEPLOYMENT_NAME` | Deployed Azure models |
| **Ollama** | `LLM_PROVIDER=ollama`, `OPENAI_BASE_URL` | llama3, mistral, custom models |
| **llama_cpp** | `LLM_PROVIDER=llama_cpp`, `LLM_PATH` | Local GGUF models |

Configuration is managed through environment variables in [application/core/settings.py:14-78]() or the `.env` file. The system also supports fallback LLMs via `FALLBACK_LLM_PROVIDER` and `FALLBACK_LLM_NAME` settings.

See page [4.1]() for detailed LLM provider information and page [4.2]() for configuration details.

Sources: [application/core/settings.py:14-78](), [application/requirements.txt:17-18, 26, 32-36, 47]()

## Multi-Tenancy and Authentication

DocsGPT supports three authentication modes configured via the `AUTH_TYPE` environment variable:

| Auth Mode | Description | User Model |
|-----------|-------------|------------|
| **None** | No authentication (default for development) | No user isolation |
| **simple_jwt** | Single-user mode with JWT | Single "local" user |
| **session_jwt** | Multi-user mode with JWT | Unique user IDs per session |

In JWT modes, authentication is enforced via `authenticate_request()` middleware ([application/app.py:91-101]()) which:
1. Extracts JWT token from `Authorization: Bearer <token>` header
2. Validates token signature using `JWT_SECRET_KEY`
3. Sets `request.decoded_token` for downstream processing
4. Returns 401 Unauthorized for invalid tokens

All user-owned resources (agents, sources, conversations, API keys) are scoped to the authenticated user's token. MongoDB queries filter by `user` field, and vector stores use user-specific indices.

### Sharing Mechanisms

DocsGPT supports controlled resource sharing:

- **Conversation Sharing**: Generate public identifiers via `/api/share` for read-only or promptable conversations
- **Agent Sharing**: Create public tokens via `/api/share_agent` that can be adopted into personal agents
- **API Key Sharing**: Scoped credentials for programmatic access to specific agents and sources

See page [6.3]() for authentication details and page [3.5]() for shared conversations.

Sources: [application/app.py:44-101](), [application/core/settings.py:13]()

## Deployment and Configuration

DocsGPT provides flexible deployment options ranging from simple local setups to enterprise Kubernetes clusters.

### Deployment Modes

DocsGPT can be deployed in multiple configurations:

1. **Docker Compose** (default): All services run locally in containers
   - Frontend container: Vite dev server or static build
   - Backend container: Flask + Gunicorn on Python 3.12
   - Worker container: Celery workers for document processing
   - Redis container: 3 databases (broker, results, cache)
   - MongoDB container: Document storage

2. **Kubernetes**: Production-grade deployment with auto-scaling
   - Manifests available in repository
   - Supports horizontal pod scaling
   - Persistent volumes for data retention

3. **Hybrid Cloud**: Mix of local and cloud components
   - Local vector stores with cloud LLMs
   - Local LLMs (Ollama) with cloud storage
   - Cloud vector stores (Elasticsearch Cloud, Qdrant Cloud)

### Quick Start

The interactive setup scripts (`setup.sh` for macOS/Linux, `setup.ps1` for Windows) guide users through five deployment scenarios:

1. Public DocsGPT API (zero configuration)
2. Local Ollama (CPU/GPU model selection)
3. Local inference engine (llama_cpp, vLLM, TGI)
4. Cloud API provider (OpenAI, Google, Anthropic, Azure)
5. Custom build from source

Scripts automatically configure the `.env` file and start Docker containers based on user selections.

See page [1.2]() for detailed installation instructions and page [7.5]() for CI/CD deployment strategies.

Sources: [application/Dockerfile:1-87](), [application/wsgi.py:1-5](), [docs/pages/quickstart.mdx:1-121]()

### Key Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables (LLM provider, API keys, vector store) |
| `application/core/settings.py` | Settings schema with Pydantic validation |
| `deployment/docker-compose.yaml` | Docker service definitions |
| `.jwt_secret_key` | Auto-generated JWT signing key |

All configuration is loaded via Pydantic Settings ([application/core/settings.py:12-138]()), providing strong typing and validation for 100+ configuration parameters including LLM providers, vector stores, authentication, and storage options.

Sources: [application/core/settings.py:12-138](), [application/app.py:44-60]()

## Deployment Options

DocsGPT can be deployed in several ways:

1. **Local Development**: Using Docker Compose for development environments
2. **Docker Deployment**: Containerized deployment for production use
3. **Cloud Deployment**: Deployment on cloud platforms with support for Kubernetes
4. **Hybrid Setups**: Mix of local and cloud components

The system provides Docker configurations for easy deployment in various environments.

Sources: [application/Dockerfile:1-87](), [README.md:76-115]()

---

As shown in this overview, DocsGPT combines document processing, vector search, and LLM integration to provide a powerful RAG system that can answer questions based on a wide variety of knowledge sources. Its modular architecture allows for flexible configuration and deployment in different environments, while its extensions enable integration with other systems and platforms.

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [package-lock.json](package-lock.json)

</details>



This document details the key features and capabilities of DocsGPT as an open-source AI platform for building intelligent agents and assistants. It covers supported document formats, AI model providers, deployment options, integration mechanisms, and extensibility features.

For installation instructions, see [Installation and Setup](#1.2). For architectural details on how these features are implemented, see [System Architecture](#2).

---

## Overview of Core Features

DocsGPT provides a comprehensive platform for building AI-powered documentation assistants with the following capabilities:

| Feature Category | Key Capabilities |
|-----------------|------------------|
| **Document Processing** | PDF, DOCX, XLSX, CSV, PPTX, EPUB, MD, RST, HTML, MDX, JSON, images |
| **Data Sources** | Local files, URLs, sitemaps, web crawlers, Reddit, GitHub, Google Drive |
| **LLM Providers** | OpenAI, Google (Gemini), Anthropic (Claude), Azure OpenAI, AWS SageMaker, Ollama, llama_cpp, DocsGPT API |
| **Vector Stores** | FAISS, Elasticsearch, Qdrant, Milvus, LanceDB, PGVector |
| **Authentication** | No auth, Simple JWT, Session JWT (multi-tenant) |
| **Deployment** | Docker Compose, Kubernetes, local development, cloud providers |
| **Integrations** | React widget, HTML widget, SearchBar, API keys, webhooks, MCP tools |
| **Background Processing** | Celery workers with Redis broker for async document ingestion and agent execution |

Sources: [README.md:44-53](), [application/requirements.txt:1-92](), [application/core/settings.py:12-138]()

---

## Multi-Model LLM Support

DocsGPT supports multiple LLM providers through a unified abstraction layer, allowing users to switch between providers via environment configuration without code changes.

```mermaid
graph TB
    subgraph "LLM Provider Configuration"
        EnvConfig["Environment Variables<br/>LLM_PROVIDER<br/>LLM_NAME<br/>API_KEY"]
        SettingsClass["Settings class<br/>application/core/settings.py"]
    end
    
    subgraph "Supported Providers"
        DocsgptAPI["docsgpt<br/>Public API endpoint"]
        OpenAI["openai<br/>gpt-4, gpt-3.5-turbo"]
        Google["google<br/>gemini-2.5-flash"]
        Anthropic["anthropic<br/>claude-2, claude-3"]
        Azure["azure<br/>Azure OpenAI Service"]
        Sagemaker["sagemaker<br/>AWS SageMaker endpoints"]
        PremAI["premai<br/>Prem AI platform"]
        Ollama["ollama<br/>Local models via Ollama"]
        LlamaCPP["llama_cpp<br/>GGUF models direct"]
    end
    
    subgraph "Fallback LLM System"
        PrimaryLLM["Primary LLM<br/>LLM_PROVIDER + LLM_NAME"]
        FallbackLLM["Fallback LLM<br/>FALLBACK_LLM_PROVIDER<br/>FALLBACK_LLM_NAME"]
        FallbackLogic["Fallback on error/timeout"]
    end
    
    EnvConfig --> SettingsClass
    SettingsClass --> DocsgptAPI
    SettingsClass --> OpenAI
    SettingsClass --> Google
    SettingsClass --> Anthropic
    SettingsClass --> Azure
    SettingsClass --> Sagemaker
    SettingsClass --> PremAI
    SettingsClass --> Ollama
    SettingsClass --> LlamaCPP
    
    SettingsClass --> PrimaryLLM
    SettingsClass --> FallbackLLM
    PrimaryLLM --> FallbackLogic
    FallbackLogic --> FallbackLLM
```

### LLM Configuration Variables

The following environment variables control LLM provider selection:

- `LLM_PROVIDER`: Provider identifier (`docsgpt`, `openai`, `google`, `anthropic`, `azure`, `sagemaker`, `premai`, `ollama`, `llama_cpp`)
- `LLM_NAME`: Model name within provider (e.g., `gpt-4o-mini`, `gemini-2.5-flash`, `claude-3-opus`)
- `API_KEY`: API key for cloud providers
- `OPENAI_BASE_URL`: Base URL for OpenAI-compatible endpoints
- `FALLBACK_LLM_PROVIDER`, `FALLBACK_LLM_NAME`, `FALLBACK_LLM_API_KEY`: Fallback LLM configuration

### Token Limits and Context Windows

Token limits per model are defined in `LLM_TOKEN_LIMITS`:

```python
LLM_TOKEN_LIMITS = {
    "gpt-4o-mini": 128000,
    "gpt-3.5-turbo": 4096,
    "claude-2": 100000,
    "gemini-2.5-flash": 1000000,
}
```

Sources: [application/core/settings.py:14-46](), [application/core/settings.py:66-78](), [application/core/settings.py:25-30]()

---

## Document Format Support

DocsGPT processes diverse document formats through specialized parsers integrated via LangChain's `SimpleDirectoryReader` and custom extractors.

```mermaid
graph LR
    subgraph "Document Formats"
        PDF["PDF<br/>pypdf library"]
        DOCX["DOCX<br/>docx2txt"]
        XLSX["XLSX/CSV<br/>pandas, openpyxl"]
        PPTX["PPTX<br/>python-pptx"]
        EPUB["EPUB<br/>ebooklib"]
        Markdown["MD/MDX/RST<br/>Text extraction"]
        HTML["HTML<br/>BeautifulSoup"]
        JSON["JSON<br/>Direct parsing"]
        Images["Images<br/>Pillow + OCR"]
    end
    
    subgraph "Processing Pipeline"
        SimpleDirectoryReader["SimpleDirectoryReader<br/>LangChain loader"]
        CustomExtractors["Custom extractors<br/>Per format"]
        TextChunks["Text chunks<br/>Chunker class"]
    end
    
    PDF --> SimpleDirectoryReader
    DOCX --> SimpleDirectoryReader
    XLSX --> SimpleDirectoryReader
    PPTX --> SimpleDirectoryReader
    EPUB --> SimpleDirectoryReader
    Markdown --> SimpleDirectoryReader
    HTML --> SimpleDirectoryReader
    JSON --> SimpleDirectoryReader
    Images --> CustomExtractors
    
    SimpleDirectoryReader --> TextChunks
    CustomExtractors --> TextChunks
```

### Format-Specific Dependencies

| Format | Library | Purpose |
|--------|---------|---------|
| PDF | `pypdf==5.5.0` | Extract text and metadata from PDF files |
| DOCX | `docx2txt==0.8` | Parse Microsoft Word documents |
| XLSX/CSV | `pandas==2.2.3`, `openpyxl==3.1.5` | Process spreadsheet data |
| PPTX | `python-pptx==1.0.2` | Extract text from presentations |
| EPUB | `ebooklib==0.18` | Parse e-book formats |
| HTML | `beautifulsoup4==4.13.4` | Parse HTML content |
| Images | `pillow==11.1.0` | Image processing and OCR support |

### Image Parsing Configuration

Two environment variables control image processing behavior:

- `PARSE_PDF_AS_IMAGE`: If `True`, renders PDF pages as images for OCR-based extraction
- `PARSE_IMAGE_REMOTE`: If `True`, sends images to remote vision API for processing

Sources: [application/requirements.txt:3-7](), [application/requirements.txt:52-54](), [application/requirements.txt:66-69](), [application/core/settings.py:36-37]()

---

## Data Source Connectors

DocsGPT ingests documents from multiple sources through a unified connector architecture managed by Celery background tasks.

```mermaid
graph TB
    subgraph "Local Sources"
        LocalUpload["POST /api/upload<br/>File upload endpoint"]
        LocalFiles["Local filesystem<br/>inputs/ directory"]
    end
    
    subgraph "Remote Sources"
        URLIngest["POST /api/remote<br/>URL/sitemap crawler"]
        Crawler["Web crawler<br/>BeautifulSoup + requests"]
    end
    
    subgraph "Cloud Connectors"
        GoogleDrive["POST /api/connectors/google_drive<br/>OAuth 2.0 authenticated"]
        GitHub["POST /api/connectors/github<br/>PAT authenticated"]
        Reddit["Reddit connector<br/>API integration"]
    end
    
    subgraph "Celery Tasks"
        IngestTask["ingest_task<br/>Local file processing"]
        IngestRemoteTask["ingest_remote_task<br/>URL fetching"]
        IngestConnectorTask["ingest_connector_task<br/>Cloud file download"]
        ScheduleSyncs["schedule_syncs<br/>Daily/weekly/monthly"]
    end
    
    subgraph "OAuth Configuration"
        GoogleClientID["GOOGLE_CLIENT_ID"]
        GoogleClientSecret["GOOGLE_CLIENT_SECRET"]
        RedirectURI["CONNECTOR_REDIRECT_BASE_URI"]
        GitHubToken["GITHUB_ACCESS_TOKEN"]
    end
    
    LocalUpload --> IngestTask
    LocalFiles --> IngestTask
    URLIngest --> IngestRemoteTask
    Crawler --> IngestRemoteTask
    GoogleDrive --> IngestConnectorTask
    GitHub --> IngestConnectorTask
    Reddit --> IngestConnectorTask
    
    GoogleClientID --> GoogleDrive
    GoogleClientSecret --> GoogleDrive
    RedirectURI --> GoogleDrive
    GitHubToken --> GitHub
    
    ScheduleSyncs --> IngestRemoteTask
    ScheduleSyncs --> IngestConnectorTask
```

### Cloud Connector Configuration

Google Drive integration requires OAuth 2.0 credentials:

- `GOOGLE_CLIENT_ID`: OAuth client ID from Google Cloud Console
- `GOOGLE_CLIENT_SECRET`: OAuth client secret
- `CONNECTOR_REDIRECT_BASE_URI`: Callback URL (default: `http://127.0.0.1:7091/api/connectors/callback`)

GitHub integration uses a Personal Access Token:

- `GITHUB_ACCESS_TOKEN`: GitHub PAT with `repo` read access

### Scheduled Synchronization

The `schedule_syncs` Celery Beat task automatically re-ingests remote sources on a configurable schedule (daily, weekly, or monthly) to keep documents synchronized.

Sources: [application/core/settings.py:47-59](), [application/requirements.txt:18-21](), [application/app.py:19]()

---

## Vector Store Backends

DocsGPT supports multiple vector databases for semantic search, selectable via the `VECTOR_STORE` environment variable.

```mermaid
graph TB
    subgraph "Vector Store Selection"
        VectorStoreEnv["VECTOR_STORE env variable<br/>Default: faiss"]
    end
    
    subgraph "Supported Backends"
        FAISS["faiss<br/>Local, CPU-based<br/>faiss-cpu==1.9.0"]
        Elasticsearch["elasticsearch<br/>Distributed search<br/>ELASTIC_URL, ELASTIC_CLOUD_ID"]
        Qdrant["qdrant<br/>Vector-native DB<br/>QDRANT_URL, QDRANT_LOCATION"]
        Milvus["milvus<br/>GPU-accelerated<br/>MILVUS_URI, MILVUS_TOKEN"]
        LanceDB["lancedb<br/>Embedded DB<br/>LANCEDB_PATH, LANCEDB_TABLE_NAME"]
        PGVector["pgvector<br/>PostgreSQL extension<br/>PGVECTOR_CONNECTION_STRING"]
    end
    
    subgraph "Configuration Variables"
        FAISSFiles["index.faiss<br/>index.pkl files"]
        ElasticConfig["ELASTIC_URL<br/>ELASTIC_USERNAME<br/>ELASTIC_PASSWORD<br/>ELASTIC_INDEX"]
        QdrantConfig["QDRANT_URL<br/>QDRANT_COLLECTION_NAME<br/>QDRANT_API_KEY"]
        MilvusConfig["MILVUS_URI<br/>MILVUS_COLLECTION_NAME"]
        LanceDBConfig["LANCEDB_PATH<br/>LANCEDB_TABLE_NAME"]
    end
    
    VectorStoreEnv --> FAISS
    VectorStoreEnv --> Elasticsearch
    VectorStoreEnv --> Qdrant
    VectorStoreEnv --> Milvus
    VectorStoreEnv --> LanceDB
    VectorStoreEnv --> PGVector
    
    FAISS --> FAISSFiles
    Elasticsearch --> ElasticConfig
    Qdrant --> QdrantConfig
    Milvus --> MilvusConfig
    LanceDB --> LanceDBConfig
```

### Vector Store Comparison

| Backend | Use Case | Configuration Required |
|---------|----------|----------------------|
| **FAISS** | Default, single-machine deployment | None (local files) |
| **Elasticsearch** | Distributed, full-text + vector search | `ELASTIC_URL` or `ELASTIC_CLOUD_ID` |
| **Qdrant** | Cloud-native vector search | `QDRANT_URL`, `QDRANT_API_KEY` |
| **Milvus** | GPU-accelerated, large-scale | `MILVUS_URI`, `MILVUS_TOKEN` |
| **LanceDB** | Embedded, local-first | `LANCEDB_PATH` |
| **PGVector** | PostgreSQL-based | `PGVECTOR_CONNECTION_STRING` |

### Embedding Models

Embeddings are generated using models specified in `EMBEDDINGS_NAME`:

- Default: `huggingface_sentence-transformers/all-mpnet-base-v2`
- OpenAI embeddings: Requires `EMBEDDINGS_KEY`
- Azure OpenAI embeddings: `AZURE_EMBEDDINGS_DEPLOYMENT_NAME`

The default embedding model is downloaded during Docker image build and stored in `/app/models`.

Sources: [application/core/settings.py:38-40](), [application/core/settings.py:80-122](), [application/core/settings.py:18](), [application/Dockerfile:20-23]()

---

## Agent System with Tools and Webhooks

DocsGPT implements an agent-based architecture where agents encapsulate complete AI configurations including prompts, tools, sources, and retriever settings.

```mermaid
graph TB
    subgraph "Agent Components"
        AgentMetadata["Agent metadata<br/>name, description, avatar"]
        PromptTemplate["Prompt template<br/>System instructions"]
        ToolSelection["Tool selection<br/>MCP server tools"]
        SourceBinding["Source binding<br/>Document collections"]
        RetrieverConfig["Retriever config<br/>chunks, search params"]
        WebhookURL["Webhook URL<br/>External triggers"]
    end
    
    subgraph "Agent Types"
        PersonalAgent["Personal agent<br/>User-created, private"]
        SharedAgent["Shared agent<br/>Public via token"]
        TemplateAgent["Template agent<br/>Adoptable base"]
    end
    
    subgraph "MongoDB Collections"
        AgentsCollection["agents collection<br/>Agent configurations"]
        PromptsCollection["prompts collection<br/>Prompt templates"]
        ToolsCollection["tools collection<br/>MCP tool definitions"]
    end
    
    subgraph "MCP Integration"
        MCPServers["MCP servers<br/>OAuth 2.0 enabled"]
        ToolExecution["Tool execution<br/>Agent runtime"]
        ToolStatus["Tool status<br/>enabled/disabled"]
    end
    
    AgentMetadata --> AgentsCollection
    PromptTemplate --> PromptsCollection
    ToolSelection --> ToolsCollection
    SourceBinding --> AgentsCollection
    RetrieverConfig --> AgentsCollection
    WebhookURL --> AgentsCollection
    
    AgentsCollection --> PersonalAgent
    AgentsCollection --> SharedAgent
    AgentsCollection --> TemplateAgent
    
    ToolsCollection --> MCPServers
    MCPServers --> ToolExecution
    ToolExecution --> ToolStatus
```

### Agent API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/create_agent` | POST | Create new agent |
| `/api/update_agent` | POST | Update agent configuration |
| `/api/delete_agent` | POST | Delete agent |
| `/api/share_agent` | POST | Generate public share token |
| `/api/adopt_agent` | POST | Clone template agent to personal |

### Tool Integration via MCP

DocsGPT integrates with Model Context Protocol (MCP) servers for external tool capabilities:

- `fastmcp==2.11.0` library provides MCP server communication
- Tools can be OAuth 2.0 authenticated for secure API access
- Tool status (enabled/disabled) controlled per-agent
- Tool calls logged and displayed in conversation UI

### Webhook Integration

Agents can be triggered externally via webhooks, enabling:
- Automated document processing workflows
- Integration with third-party systems
- Scheduled agent execution
- Event-driven AI actions

Sources: [application/requirements.txt:16](), [README.md:58-70]()

---

## Authentication and Multi-Tenancy

DocsGPT supports three authentication modes for different deployment scenarios.

```mermaid
graph TB
    subgraph "Authentication Modes"
        NoAuth["AUTH_TYPE = None<br/>Development only"]
        SimpleJWT["AUTH_TYPE = simple_jwt<br/>Single user 'local'"]
        SessionJWT["AUTH_TYPE = session_jwt<br/>Multi-tenant"]
    end
    
    subgraph "JWT Token Management"
        JWTSecretKey["JWT_SECRET_KEY<br/>Auto-generated if missing"]
        JWTFile[".jwt_secret_key file<br/>Persistent storage"]
        TokenGeneration["POST /api/generate_token<br/>New user tokens"]
    end
    
    subgraph "Middleware"
        AuthenticateRequest["authenticate_request()<br/>app.before_request"]
        HandleAuth["handle_auth()<br/>Token validation"]
        DecodedToken["request.decoded_token<br/>User context"]
    end
    
    subgraph "Resource Scoping"
        MongoFilter["MongoDB queries<br/>Filtered by user field"]
        VectorStorePartition["Vector store indexes<br/>User-specific paths"]
        FileStorage["File storage<br/>inputs/{user}/"]
    end
    
    NoAuth --> AuthenticateRequest
    SimpleJWT --> JWTSecretKey
    SessionJWT --> JWTSecretKey
    
    JWTSecretKey --> JWTFile
    SessionJWT --> TokenGeneration
    
    AuthenticateRequest --> HandleAuth
    HandleAuth --> DecodedToken
    
    DecodedToken --> MongoFilter
    DecodedToken --> VectorStorePartition
    DecodedToken --> FileStorage
```

### Authentication Configuration

The `AUTH_TYPE` environment variable controls authentication:

- `None`: No authentication (development only)
- `simple_jwt`: Single-user mode with pre-generated token for user `"local"`
- `session_jwt`: Multi-user mode with dynamic token generation per user

JWT secret key management:
1. If `JWT_SECRET_KEY` not set, generate 32-byte hex key
2. Store in `.jwt_secret_key` file for persistence
3. Read on subsequent startups

### Token Generation Endpoints

- `/api/config`: Returns auth configuration (`auth_type`, `requires_auth`)
- `/api/generate_token`: Generates new user token (session_jwt mode only)

### Resource Isolation

All user-owned resources are scoped by `user` field extracted from JWT token:
- MongoDB documents include `user` field filter
- Vector store indexes created per-user
- File storage organized by user directories
- API keys scoped to specific user

Sources: [application/app.py:44-60](), [application/app.py:71-88](), [application/app.py:91-101](), [application/core/settings.py:13]()

---

## Streaming Response Architecture

DocsGPT implements real-time streaming responses using Server-Sent Events (SSE) for incremental answer delivery.

```mermaid
graph LR
    subgraph "Frontend Request"
        MessageInput["Message input<br/>User question"]
        ConversationSlice["conversationSlice<br/>Redux state"]
        AnswerEndpoint["POST /api/answer<br/>Streaming enabled"]
    end
    
    subgraph "Backend Processing"
        ContextRetrieval["Vector store query<br/>Retrieve relevant chunks"]
        PromptConstruction["Prompt construction<br/>System + context + query"]
        LLMStream["LLM streaming<br/>Token-by-token generation"]
    end
    
    subgraph "SSE Event Types"
        EventID["id: conversation_id"]
        EventThought["thought: reasoning"]
        EventSource["source: citation"]
        EventToolCall["tool_calls: action"]
        EventAnswer["answer: token"]
        EventError["error: message"]
        EventEnd["end: completion"]
    end
    
    subgraph "Frontend Updates"
        UpdateStreamingQuery["updateStreamingQuery<br/>Append answer tokens"]
        UpdateThought["updateThought<br/>Show reasoning"]
        UpdateSource["updateStreamingSource<br/>Add citations"]
        UpdateToolCalls["updateToolCalls<br/>Display actions"]
    end
    
    MessageInput --> ConversationSlice
    ConversationSlice --> AnswerEndpoint
    AnswerEndpoint --> ContextRetrieval
    ContextRetrieval --> PromptConstruction
    PromptConstruction --> LLMStream
    
    LLMStream --> EventID
    LLMStream --> EventThought
    LLMStream --> EventSource
    LLMStream --> EventToolCall
    LLMStream --> EventAnswer
    LLMStream --> EventError
    LLMStream --> EventEnd
    
    EventID --> UpdateStreamingQuery
    EventThought --> UpdateThought
    EventSource --> UpdateSource
    EventToolCall --> UpdateToolCalls
    EventAnswer --> UpdateStreamingQuery
```

### SSE Event Structure

Server-Sent Events follow this format:

```
event: answer
data: {"token": " world"}

event: source
data: {"source": "document.pdf", "page": 5}

event: tool_calls
data: {"name": "search_api", "arguments": {"query": "..."}}

event: end
data: {}
```

### Event Types

| Event Type | Purpose | Data Payload |
|------------|---------|--------------|
| `id` | Conversation identifier | `conversation_id` string |
| `thought` | Agent reasoning process | Reasoning text |
| `source` | Document citation | Source metadata |
| `tool_calls` | External tool invocation | Tool name, arguments, response |
| `answer` | Answer token | Single token or text chunk |
| `error` | Processing error | Error message |
| `end` | Stream completion | Empty or summary |

### Frontend Processing

The frontend processes streaming events via Redux actions:
- `updateStreamingQuery`: Appends answer tokens to current query
- `updateThought`: Updates collapsible thought section
- `updateStreamingSource`: Adds citation to sources list
- `updateToolCalls`: Logs tool execution details
- `raiseError`: Displays error notification

Sources: [application/app.py:16]()

---

## Conversation Sharing and Public Access

DocsGPT enables sharing conversations and agents through public identifiers that bypass authentication requirements.

```mermaid
graph TB
    subgraph "Sharing Mechanisms"
        ConversationShare["Conversation sharing<br/>POST /api/share"]
        AgentShare["Agent sharing<br/>POST /api/share_agent"]
        APIKeyShare["API key sharing<br/>POST /api/create_api_key"]
    end
    
    subgraph "Share Types"
        ReadOnly["Read-only share<br/>View conversation"]
        Promptable["Promptable share<br/>Continue conversation"]
        AgentToken["Agent public token<br/>Adopt to personal"]
        APIKeyScoped["API key scoped<br/>Agent + sources"]
    end
    
    subgraph "Public Routes"
        SharedConvRoute["GET /share/:identifier<br/>Public conversation view"]
        SharedAgentRoute["GET /shared/agent/:agentId<br/>Public agent interaction"]
    end
    
    subgraph "Access Control"
        ShareIdentifier["Share identifier validation"]
        BypassAuth["Bypass authentication<br/>for shared routes"]
        OwnershipCheck["Resource ownership<br/>for private routes"]
    end
    
    ConversationShare --> ReadOnly
    ConversationShare --> Promptable
    AgentShare --> AgentToken
    APIKeyShare --> APIKeyScoped
    
    ReadOnly --> SharedConvRoute
    Promptable --> SharedConvRoute
    AgentToken --> SharedAgentRoute
    
    SharedConvRoute --> ShareIdentifier
    SharedAgentRoute --> ShareIdentifier
    ShareIdentifier --> BypassAuth
```

### Conversation Sharing Workflow

1. User creates conversation in authenticated session
2. User clicks "Share" button to generate public identifier
3. `POST /api/share` creates share record in MongoDB with:
   - Unique identifier
   - Conversation ID reference
   - Share type (read-only or promptable)
   - Original user reference
4. Public URL: `/share/{identifier}` accessible without authentication
5. If promptable, new users can continue conversation

### Agent Sharing Workflow

1. User creates personal agent with custom configuration
2. User enables sharing to generate public token
3. `POST /api/share_agent` updates agent with share token
4. Other users can view agent at `/shared/agent/{agentId}`
5. Users can "adopt" agent via `POST /api/adopt_agent` to clone configuration to their own account

### API Key Integration

API keys provide programmatic access scoped to specific agents and sources:
- Generated via `POST /api/create_api_key`
- Linked to agent ID and source IDs
- Used as Bearer token: `Authorization: Bearer {api_key}`
- Enables headless AI deployments

Sources: [README.md:48]()

---

## Embeddable Widgets

DocsGPT provides pre-built widgets for integrating AI chat into external applications.

```mermaid
graph TB
    subgraph "Widget Types"
        ReactWidget["@docsgpt/react<br/>npm package"]
        HTMLWidget["@docsgpt/widget<br/>Standalone script"]
        SearchBar["SearchBar component<br/>Search-to-chat"]
    end
    
    subgraph "React Widget Props"
        ApiKey["apiKey: string<br/>Backend API key"]
        ApiHost["apiHost: string<br/>Backend URL"]
        Theme["theme: 'light' | 'dark'"]
        Size["size: 'small' | 'medium'"]
        ShowSources["showSources: boolean"]
    end
    
    subgraph "HTML Widget Config"
        ScriptTag["<script> tag inclusion"]
        ConfigObject["DocsGPTWidget.configure()"]
        AutoInit["Automatic initialization"]
    end
    
    subgraph "Integration Points"
        FlaskAPI["Flask API backend<br/>POST /api/answer"]
        AuthLayer["API key authentication"]
        ConversationAPI["Conversation endpoints"]
    end
    
    ReactWidget --> ApiKey
    ReactWidget --> ApiHost
    ReactWidget --> Theme
    ReactWidget --> Size
    ReactWidget --> ShowSources
    
    HTMLWidget --> ScriptTag
    HTMLWidget --> ConfigObject
    HTMLWidget --> AutoInit
    
    ReactWidget --> FlaskAPI
    HTMLWidget --> FlaskAPI
    SearchBar --> ReactWidget
    
    FlaskAPI --> AuthLayer
    AuthLayer --> ConversationAPI
```

### React Widget Installation

```bash
npm install @docsgpt/react
```

Example usage:

```jsx
import { DocsGPTWidget } from '@docsgpt/react';

<DocsGPTWidget
  apiKey="your-api-key"
  apiHost="https://your-docsgpt-instance.com"
  theme="light"
  size="medium"
  showSources={true}
/>
```

### HTML Widget Installation

```html
<script src="https://unpkg.com/@docsgpt/widget@latest/dist/index.js"></script>
<script>
  DocsGPTWidget.configure({
    apiKey: 'your-api-key',
    apiHost: 'https://your-docsgpt-instance.com',
    theme: 'light'
  });
</script>
```

### SearchBar Component

The `SearchBar` widget provides a search interface that transitions to AI chat:
- Debounced search input
- Instant results from vector store
- "Ask AI" button to convert search to conversation
- Integrates with `DocsGPTWidget` for seamless transition

Sources: [README.md:50]()

---

## Deployment Flexibility

DocsGPT supports multiple deployment configurations through the `setup.sh` and `setup.ps1` scripts.

```mermaid
graph TB
    subgraph "Setup Options"
        Option1["1. DocsGPT Public API<br/>No local infrastructure"]
        Option2["2. Local Ollama<br/>CPU/GPU models"]
        Option3["3. Local Inference Engine<br/>llama.cpp, vLLM, TGI"]
        Option4["4. Cloud API Provider<br/>OpenAI, Google, Anthropic"]
        Option5["5. Build Locally<br/>Custom source build"]
    end
    
    subgraph "Docker Compose Services"
        FrontendContainer["frontend<br/>Vite dev server<br/>Port 5173"]
        BackendContainer["backend<br/>Flask + Gunicorn<br/>Port 7091"]
        WorkerContainer["celery-worker<br/>Document processing"]
        RedisContainer["redis<br/>3 databases"]
        MongoContainer["mongo<br/>docsgpt database"]
    end
    
    subgraph "Kubernetes Deployment"
        K8sManifests["deployment/*.yaml<br/>Kubernetes manifests"]
        HorizontalScaling["Horizontal pod autoscaling"]
        PersistentVolumes["Persistent volumes<br/>Data retention"]
    end
    
    subgraph "Environment Configuration"
        EnvFile[".env file<br/>Generated by setup"]
        ComposeFile["docker-compose.yaml<br/>Base configuration"]
        ComposeOverrides["Optional compose files<br/>ollama, local build"]
    end
    
    Option1 --> EnvFile
    Option2 --> EnvFile
    Option3 --> EnvFile
    Option4 --> EnvFile
    Option5 --> EnvFile
    
    EnvFile --> ComposeFile
    ComposeFile --> FrontendContainer
    ComposeFile --> BackendContainer
    ComposeFile --> WorkerContainer
    ComposeFile --> RedisContainer
    ComposeFile --> MongoContainer
    
    K8sManifests --> HorizontalScaling
    K8sManifests --> PersistentVolumes
```

### Setup Script Workflow

The `setup.sh` (Linux/macOS) and `setup.ps1` (Windows) scripts provide interactive setup:

1. Display 5 deployment options
2. Prompt for configuration based on selected option
3. Generate `.env` file with appropriate variables
4. Select correct Docker Compose file(s)
5. Start services via `docker compose up`

### Docker Compose Architecture

Base services defined in `docker-compose.yaml`:

- **frontend**: Vite development server on port 5173
- **backend**: Gunicorn WSGI server on port 7091, 1 worker, 120s timeout
- **celery-worker**: Background task processing
- **redis**: 3 databases (broker=0, results=1, cache=2)
- **mongo**: MongoDB for persistent storage

Optional compose files:
- `docker-compose-ollama.yaml`: Adds Ollama service for local models
- `docker-compose-local-build.yaml`: Builds images from source

### Kubernetes Support

Kubernetes manifests enable production deployment:
- Pod autoscaling based on CPU/memory
- Persistent volumes for MongoDB and file storage
- Service mesh for load balancing
- ConfigMaps for environment configuration

### Multi-Stage Docker Build

The `Dockerfile` uses multi-stage builds for optimization:

1. **Builder stage**: 
   - Install Python 3.12, Rust compiler
   - Download embedding model from CDN
   - Install dependencies in virtual environment
   - Size: ~2GB

2. **Final stage**:
   - Copy virtual environment and models
   - Run as non-root `appuser`
   - Expose port 7091
   - Start Gunicorn with single worker
   - Size: ~1.5GB

Sources: [README.md:106-122](), [application/Dockerfile:1-88](), [application/app.py:35-40](), [docs/pages/quickstart.mdx:36-61]()

---

## Background Processing with Celery

DocsGPT uses Celery for asynchronous task processing, enabling non-blocking document ingestion and agent execution.

```mermaid
graph TB
    subgraph "Celery Configuration"
        CeleryBrokerURL["CELERY_BROKER_URL<br/>redis://localhost:6379/0"]
        CeleryResultBackend["CELERY_RESULT_BACKEND<br/>redis://localhost:6379/1"]
        CeleryInit["celery_init.py<br/>Celery app initialization"]
    end
    
    subgraph "Task Types"
        IngestTask["ingest_task<br/>Local file processing"]
        IngestRemoteTask["ingest_remote_task<br/>URL/sitemap fetching"]
        IngestConnectorTask["ingest_connector_task<br/>Cloud file download"]
        ReingestSourceTask["reingest_source_task<br/>Incremental updates"]
        ScheduleSyncs["schedule_syncs<br/>Celery Beat periodic"]
    end
    
    subgraph "Redis Databases"
        Redis0["Redis DB 0<br/>Message broker"]
        Redis1["Redis DB 1<br/>Task results"]
        Redis2["Redis DB 2<br/>LLM cache"]
    end
    
    subgraph "Worker Container"
        CeleryWorker["celery worker<br/>Docker container"]
        TaskExecution["Task execution<br/>Document processing"]
        ProgressTracking["Progress tracking<br/>Task status polling"]
    end
    
    CeleryBrokerURL --> Redis0
    CeleryResultBackend --> Redis1
    CeleryInit --> IngestTask
    CeleryInit --> IngestRemoteTask
    CeleryInit --> IngestConnectorTask
    CeleryInit --> ReingestSourceTask
    CeleryInit --> ScheduleSyncs
    
    Redis0 --> CeleryWorker
    Redis1 --> CeleryWorker
    CeleryWorker --> TaskExecution
    TaskExecution --> ProgressTracking
```

### Celery Configuration

Configuration defined in `celeryconfig.py` and referenced in Flask app:

```python
app.config.update(
    CELERY_BROKER_URL=settings.CELERY_BROKER_URL,
    CELERY_RESULT_BACKEND=settings.CELERY_RESULT_BACKEND,
)
celery.config_from_object("application.celeryconfig")
```

### Task Queue Architecture

Celery tasks are submitted to Redis DB 0 (broker) and results stored in Redis DB 1:

1. Flask API receives upload request
2. Creates task in Redis queue
3. Returns task ID to client
4. Client polls `GET /api/task_status?task_id={id}`
5. Celery worker picks up task from queue
6. Processes document (extract, chunk, embed, index)
7. Stores result in Redis DB 1
8. Client receives completion status

### Celery Beat Scheduled Tasks

`schedule_syncs` task runs periodically via Celery Beat to:
- Check remote sources for updates
- Trigger re-ingestion if changes detected
- Synchronize cloud connectors (Google Drive, GitHub)
- Run at configured intervals (daily, weekly, monthly)

### LLM Caching

Redis DB 2 serves as LLM response cache:
- `CACHE_REDIS_URL`: `redis://localhost:6379/2`
- Caches repeated queries to reduce API costs
- Configurable TTL per query pattern

Sources: [application/core/settings.py:19-21](), [application/core/settings.py:62](), [application/app.py:35-40](), [application/app.py:20]()

---

## Text-to-Speech Integration

DocsGPT supports audio output through configurable TTS providers.

```mermaid
graph LR
    subgraph "TTS Configuration"
        TTSProvider["TTS_PROVIDER<br/>google_tts or elevenlabs"]
        ElevenLabsKey["ELEVENLABS_API_KEY<br/>Optional API key"]
    end
    
    subgraph "Supported Providers"
        GoogleTTS["google_tts<br/>gTTS library<br/>Free, no API key"]
        ElevenLabs["elevenlabs<br/>elevenlabs library<br/>API key required"]
    end
    
    subgraph "Implementation"
        gTTSLib["gTTS==2.5.4<br/>Google TTS client"]
        ElevenLabsLib["elevenlabs==2.17.0<br/>ElevenLabs client"]
    end
    
    TTSProvider --> GoogleTTS
    TTSProvider --> ElevenLabs
    ElevenLabsKey --> ElevenLabs
    
    GoogleTTS --> gTTSLib
    ElevenLabs --> ElevenLabsLib
```

### TTS Provider Configuration

- `TTS_PROVIDER`: Set to `google_tts` (default) or `elevenlabs`
- `ELEVENLABS_API_KEY`: Required only if using ElevenLabs

Google TTS is the default provider as it requires no API key and provides basic text-to-speech capabilities.

Sources: [application/core/settings.py:133-134](), [application/requirements.txt:22](), [application/requirements.txt:13]()

---

## Summary

DocsGPT provides a comprehensive feature set for building AI-powered documentation assistants:

- **Multi-model LLM support**: 9 provider integrations with fallback capability
- **Document processing**: 12+ file formats with OCR support
- **Data ingestion**: Local, remote, and cloud connectors with scheduled sync
- **Vector stores**: 6 backend options from local FAISS to distributed Elasticsearch
- **Agent system**: Composable agents with tools, prompts, and webhooks
- **Authentication**: 3 modes supporting single-user to multi-tenant deployments
- **Streaming**: Real-time SSE responses with 7 event types
- **Sharing**: Conversations, agents, and API keys with granular access control
- **Widgets**: Pre-built React and HTML components for easy embedding
- **Deployment**: 5 setup options from public API to custom builds
- **Background processing**: Celery-based async task queue with Redis
- **TTS**: Text-to-speech output via Google TTS or ElevenLabs

All features are configurable through environment variables and Docker Compose, enabling flexible deployment from development laptops to production Kubernetes clusters.

Sources: [README.md:1-174](), [application/requirements.txt:1-92](), [application/core/settings.py:12-138]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [package-lock.json](package-lock.json)

</details>



This document provides comprehensive instructions for installing and setting up DocsGPT in various environments. It covers system requirements, setup methods, configuration options, and deployment processes for both local and cloud environments. For information about features and capabilities, see [Features and Capabilities](#1.1), and for system architecture details, see [System Architecture](#2).

## System Requirements

Before installing DocsGPT, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux, macOS, or Windows |
| Docker | Docker Engine 20.10.0+ |
| Browser | Chrome, Firefox, Safari, Edge (latest versions) |
| Storage | At least 2GB free space (more for storing document embeddings) |
| RAM | Minimum 4GB (8GB+ recommended for local LLM deployment) |
| GPU (optional) | NVIDIA GPU with CUDA support for GPU-accelerated LLM inference |

Sources: [README.md:78-88](), [application/Dockerfile:1-96]()

## Installation Methods

DocsGPT offers several installation methods depending on your preference and requirements:

```mermaid
flowchart TD
    Start["Start Installation"]
    Script["Setup Script (Recommended)"]
    Manual["Manual Setup"]
    Docker["Docker Deployment"]
    DevEnv["Development Environment"]
    
    Start --> Script
    Start --> Manual
    Start --> Docker
    Start --> DevEnv
    
    subgraph "Setup Script Options"
        PublicAPI["1. Use DocsGPT Public API"]
        LocalOllama["2. Serve Local with Ollama"]
        LocalInference["3. Connect Local Inference Engine"]
        CloudAPI["4. Connect Cloud API Provider"]
    end
    
    Script --> PublicAPI
    Script --> LocalOllama
    Script --> LocalInference
    Script --> CloudAPI
    
    PublicAPI --> Done
    LocalOllama --> Done
    LocalInference --> Done
    CloudAPI --> Done
    Manual --> Done
    Docker --> Done
    DevEnv --> Done
    
    Done["DocsGPT Running"]
```

Sources: [README.md:76-116](), [setup.sh:76-492]()

### Using the Setup Script (Recommended)

The easiest way to install DocsGPT is using the provided setup scripts, which automate the configuration process and Docker deployment.

#### For macOS and Linux:

1. Clone the repository and navigate to the DocsGPT directory:
   ```bash
   git clone https://github.com/arc53/DocsGPT.git
   cd DocsGPT
   ```

2. Run the setup script:
   ```bash
   ./setup.sh
   ```

3. Choose from one of the following installation options:
   - **Use DocsGPT Public API Endpoint**: Simplest option, uses the free public API
   - **Serve Local with Ollama**: Run LLMs locally using Ollama (CPU or GPU)
   - **Connect Local Inference Engine**: Connect to an existing local LLM server
   - **Connect Cloud API Provider**: Use commercial cloud LLM providers (requires API key)

#### For Windows:

1. Clone the repository and navigate to the DocsGPT directory:
   ```powershell
   git clone https://github.com/arc53/DocsGPT.git
   cd DocsGPT
   ```

2. Run the PowerShell setup script:
   ```powershell
   PowerShell -ExecutionPolicy Bypass -File .\setup.ps1
   ```

3. Follow the same interactive setup process as described for macOS/Linux.

Sources: [README.md:83-115](), [setup.sh:76-495](), [docs/pages/quickstart.mdx:12-109]()

## Setup Options in Detail

### 1. DocsGPT Public API Endpoint

This option uses the public DocsGPT API and requires no API keys or local model setup:

```mermaid
sequenceDiagram
    participant User
    participant "Setup Script"
    participant "Docker"
    participant "DocsGPT Frontend"
    participant "DocsGPT Public API"
    
    User->>+"Setup Script": Select option 1
    "Setup Script"->>+"Setup Script": Configure .env
    "Setup Script"->>+"Docker": Start containers
    "Docker"->>+"DocsGPT Frontend": Start frontend service
    User->>+"DocsGPT Frontend": Access http://localhost:5173
    "DocsGPT Frontend"->>+"DocsGPT Public API": Send queries
    "DocsGPT Public API"->>-"DocsGPT Frontend": Return responses
```

The setup script:
1. Creates a minimal `.env` file with `LLM_NAME=docsgpt`
2. Starts Docker containers with the frontend only 
3. Configures the application to use the public API

Sources: [setup.sh:169-192](), [docs/pages/quickstart.mdx:51-52]()

### 2. Serve Local with Ollama

This option runs an LLM locally using Ollama:

```mermaid
sequenceDiagram
    participant User
    participant "Setup Script"
    participant "Docker"
    participant "DocsGPT Frontend"
    participant "Ollama Container"
    participant "DocsGPT Backend"
    
    User->>+"Setup Script": Select option 2
    User->>+"Setup Script": Choose CPU/GPU
    User->>+"Setup Script": Select model
    "Setup Script"->>+"Setup Script": Configure .env
    "Setup Script"->>+"Docker": Start containers with Ollama
    "Docker"->>+"DocsGPT Frontend": Start frontend service
    "Docker"->>+"Ollama Container": Start Ollama
    "Docker"->>+"DocsGPT Backend": Start backend service
    "Setup Script"->>+"Ollama Container": Pull selected model
    User->>+"DocsGPT Frontend": Access http://localhost:5173
    "DocsGPT Frontend"->>+"DocsGPT Backend": Send queries
    "DocsGPT Backend"->>+"Ollama Container": Forward to LLM
    "Ollama Container"->>-"DocsGPT Backend": Return responses
    "DocsGPT Backend"->>-"DocsGPT Frontend": Return responses
```

The setup script:
1. Prompts for CPU or GPU mode and model name (default: llama3.2:1b)
2. Creates `.env` file with OpenAI-compatible configuration pointing to Ollama
3. Starts Docker containers including Ollama
4. Automatically pulls the selected model

Sources: [setup.sh:194-288](), [docs/pages/quickstart.mdx:53-54]()

### 3. Connect Local Inference Engine

This option connects to an existing local LLM inference engine:

```mermaid
flowchart TD
    Start["Connect Local Inference Engine"]
    ChooseEngine{"Choose Engine"}
    
    Start --> ChooseEngine
    
    ChooseEngine --> LlamaCpp["LLaMa.cpp<br/>http://localhost:8000/v1"]
    ChooseEngine --> Ollama["Ollama<br/>http://localhost:11434/v1"]
    ChooseEngine --> TGI["Text Generation Inference<br/>http://localhost:8080/v1"]
    ChooseEngine --> SGLang["SGLang<br/>http://localhost:30000/v1"]
    ChooseEngine --> vLLM["vLLM<br/>http://localhost:8000/v1"]
    ChooseEngine --> Aphrodite["Aphrodite<br/>http://localhost:2242/v1"]
    ChooseEngine --> FriendliAI["FriendliAI<br/>http://localhost:8997/v1"]
    ChooseEngine --> LMDeploy["LMDeploy<br/>http://localhost:23333/v1"]
    
    LlamaCpp --> ConfigEnv["Configure .env file with<br/>OPENAI_BASE_URL and MODEL_NAME"]
    Ollama --> ConfigEnv
    TGI --> ConfigEnv
    SGLang --> ConfigEnv
    vLLM --> ConfigEnv
    Aphrodite --> ConfigEnv
    FriendliAI --> ConfigEnv
    LMDeploy --> ConfigEnv
    
    ConfigEnv --> StartDocker["Start Docker containers"]
    StartDocker --> Running["DocsGPT running with<br/>local inference engine"]
```

The setup script:
1. Prompts for the type of local inference engine
2. Configures the application to use the OpenAI API format with the appropriate base URL
3. Starts Docker containers for DocsGPT frontend and backend
4. The inference engine must be started and managed separately

Sources: [setup.sh:290-379](), [docs/pages/quickstart.mdx:55-56]()

### 4. Connect Cloud API Provider

This option connects to a commercial cloud LLM provider:

```mermaid
flowchart TD
    Start["Connect Cloud API Provider"]
    ChooseProvider{"Choose Provider"}
    
    Start --> ChooseProvider
    
    ChooseProvider --> OpenAI["OpenAI<br/>MODEL_NAME=gpt-4o"]
    ChooseProvider --> Google["Google<br/>MODEL_NAME=gemini-2.0-flash"]
    ChooseProvider --> Anthropic["Anthropic<br/>MODEL_NAME=claude-3-5-sonnet-latest"]
    ChooseProvider --> Groq["Groq<br/>MODEL_NAME=llama-3.1-8b-instant"]
    ChooseProvider --> HuggingFace["HuggingFace<br/>MODEL_NAME=meta-llama/Llama-3.1-8B-Instruct"]
    ChooseProvider --> Azure["Azure OpenAI<br/>MODEL_NAME=gpt-4o"]
    ChooseProvider --> Novita["Novita<br/>MODEL_NAME=deepseek/deepseek-r1"]
    
    OpenAI --> ApiKey["Enter API Key"]
    Google --> ApiKey
    Anthropic --> ApiKey
    Groq --> ApiKey
    HuggingFace --> ApiKey
    Azure --> ApiKey
    Novita --> ApiKey
    
    ApiKey --> ConfigEnv["Configure .env file with<br/>LLM_NAME, MODEL_NAME, and API_KEY"]
    ConfigEnv --> StartDocker["Start Docker containers"]
    StartDocker --> Running["DocsGPT running with<br/>cloud API provider"]
```

The setup script:
1. Prompts for the cloud provider and API key
2. Configures the application with the appropriate LLM name, model name, and API key
3. Starts Docker containers for DocsGPT frontend and backend

Sources: [setup.sh:382-466](), [docs/pages/quickstart.mdx:57-58](), [application/llm/novita.py:1-33]()

## Manual Installation and Configuration

You can manually install and configure DocsGPT if you prefer not to use the setup scripts or need a more customized setup.

### Environment Configuration

Create a `.env` file in the application directory with the following key configuration options:

| Setting | Description | Default/Example |
|---------|-------------|-----------------|
| `LLM_NAME` | LLM provider name | `"openai"`, `"google"`, `"anthropic"`, etc. |
| `MODEL_NAME` | Specific model to use | `"gpt-4o"`, `"gemini-2.0-flash"`, etc. |
| `API_KEY` | API key for the LLM provider | Your API key |
| `VECTOR_STORE` | Vector database for embeddings | `"faiss"`, `"elasticsearch"`, `"qdrant"`, etc. |
| `EMBEDDINGS_NAME` | Embedding model | `"huggingface_sentence-transformers/all-mpnet-base-v2"` |
| `CELERY_BROKER_URL` | Redis URL for Celery tasks | `"redis://localhost:6379/0"` |
| `CELERY_RESULT_BACKEND` | Redis URL for Celery results | `"redis://localhost:6379/1"` |
| `MONGO_URI` | MongoDB connection string | `"mongodb://localhost:27017/docsgpt"` |

Sources: [application/core/settings.py:1-106](), [docs/pages/quickstart.mdx:117-118]()

### Docker Deployment

To deploy DocsGPT using Docker manually:

1. Create and configure the `.env` file as described above
2. Start the containers using Docker Compose:
   ```bash
   docker compose -f deployment/docker-compose.yaml up -d
   ```
3. Access DocsGPT at http://localhost:5173

To stop DocsGPT:
```bash
docker compose -f deployment/docker-compose.yaml down
```

Sources: [README.md:110-116](), [docs/pages/quickstart.mdx:65-72]()

## Docker Architecture

DocsGPT uses a multi-container Docker architecture for deployment:

```mermaid
graph TD
    subgraph "DocsGPT Docker Deployment"
        Frontend["Frontend Container<br/>Port: 5173<br/>React + Vite"]
        Backend["Backend Container<br/>Port: 7091<br/>Flask + Gunicorn"]
        MongoDB["MongoDB Container<br/>Port: 27017<br/>Document Storage"]
        Redis["Redis Container<br/>Port: 6379<br/>Message Broker"]
        Worker["Celery Worker<br/>Async Processing"]
        
        Frontend <--> Backend
        Backend <--> MongoDB
        Backend <--> Redis
        Worker <--> Redis
        Worker <--> MongoDB
        Worker <--> Backend
    end
    
    subgraph "External/Optional Components"
        LLM["LLM Provider<br/>(Local or Cloud)"]
        Ollama["Ollama Container<br/>(Optional)"]
        Elasticsearch["Elasticsearch<br/>(Optional Vector Store)"]
        Qdrant["Qdrant<br/>(Optional Vector Store)"]
    end
    
    Backend <--> LLM
    Backend <--> Ollama
    Backend <--> Elasticsearch
    Backend <--> Qdrant
```

The architecture consists of:
- **Frontend container**: Serves the React-based UI
- **Backend container**: Runs the Flask API server using Gunicorn
- **MongoDB container**: Stores document metadata, conversations, and settings
- **Redis container**: Acts as message broker for Celery
- **Celery worker**: Handles asynchronous tasks like document processing
- **Optional containers**: Ollama, Elasticsearch, or other components based on configuration

Sources: [application/Dockerfile:1-87](), [application/app.py:1-117](), [application/wsgi.py:1-6]()

## Flask Backend Configuration

The DocsGPT backend is built with Flask and includes various configuration options:

```mermaid
graph TD
    subgraph "Flask Application Structure"
        Main["app.py<br/>Main Flask Application"]
        Settings["settings.py<br/>Configuration Settings"]
        Routes["API Routes<br/>answer, user, internal"]
        WSGI["wsgi.py<br/>WSGI Entry Point"]
        Extensions["Extensions<br/>API, Celery"]
        Auth["auth.py<br/>Authentication"]
    end
    
    Main --> Settings
    Main --> Routes
    Main --> Extensions
    Main --> Auth
    WSGI --> Main
    
    subgraph "Deployment"
        Gunicorn["Gunicorn<br/>WSGI Server"]
        Docker["Docker<br/>Container"]
    end
    
    WSGI --> Gunicorn
    Gunicorn --> Docker
```

The backend is configured in `app.py` and includes:
- API route registration for answer, user, and internal endpoints
- CORS configuration
- Authentication setup
- Integration with Celery for async tasks

Sources: [application/app.py:1-117](), [application/wsgi.py:1-6](), [application/core/settings.py:1-106]()

## Dependencies and Requirements

DocsGPT requires several Python packages and dependencies:

| Category | Key Dependencies |
|----------|-----------------|
| Core Framework | Flask, Gunicorn, Celery, Redis |
| LLM Integration | OpenAI, Anthropic, Google Generative AI, Transformers |
| Document Processing | PyPDF, DOCX2TXT, BeautifulSoup4, HTML2Text |
| Vector Stores | FAISS, Elasticsearch, Qdrant, MongoDB |
| Embeddings | Sentence-Transformers, HuggingFace |
| Utilities | Python-dotenv, Pydantic, Jinja2, TikToken |

Sources: [application/requirements.txt:1-97]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Docker not running | Ensure Docker is installed and running. Use `docker info` to check status. |
| Port conflicts | Check if ports 5173, 7091, 6379, or 27017 are already in use. |
| API key issues | Verify your LLM provider API key is correct and has sufficient credits/permissions. |
| MongoDB connection failure | Check if MongoDB is running and the connection string is correct. |
| Model download failures | Ensure you have sufficient disk space and a stable internet connection. |

### Logging and Debugging

The backend uses a configured logging system that can help with troubleshooting:

- Log files are generated based on the logging configuration
- Debug mode can be enabled by setting `FLASK_DEBUG_MODE=True` in your `.env` file
- Docker logs can be viewed with `docker logs [container_name]`

Sources: [application/app.py:11-13](), [application/core/settings.py:100](), [application/wsgi.py:5]()

## Next Steps

After successful installation, you can:
- Configure additional settings in the web UI
- Upload and process documents
- Set up integrations and extensions
- Create custom API keys for external applications

For more information about using DocsGPT features, refer to [Core Components](#3) and [Extensions and Integrations](#5).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/worker.py](application/worker.py)
- [application/wsgi.py](application/wsgi.py)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of DocsGPT's system architecture, covering the frontend, backend, background processing, data storage, and deployment layers. It describes how components interact, key code entities, and data flow patterns.

For information about specific features and capabilities, see [Features and Capabilities](#1.1). For deployment and configuration details, see [Installation and Setup](#1.2). For API endpoint documentation, see [API Reference](#6). For development workflows, see [Development Guide](#7).

---

## High-Level Architecture Overview

DocsGPT follows a microservices-inspired architecture with clear separation of concerns. The system comprises a React frontend, Flask backend API, Celery-based background processing, and multiple data storage layers.

### System Component Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        Vite["Vite Dev Server<br/>Port 5173"]
        App["App.tsx<br/>Router & Layout"]
        Navigation["Navigation.tsx<br/>Sidebar & Routes"]
        Redux["Redux Store<br/>conversationSlice<br/>preferenceSlice<br/>uploadSlice"]
    end
    
    subgraph "Backend Layer - Flask App"
        FlaskApp["app.py<br/>Flask(__name__)<br/>Port 7091"]
        AuthMiddleware["authenticate_request()<br/>handle_auth()"]
        AnswerBlueprint["answer Blueprint<br/>/api/answer"]
        UserBlueprint["user Blueprint<br/>/api/user/*"]
        InternalBlueprint["internal Blueprint<br/>/api/upload_index"]
        ConnectorBlueprint["connector Blueprint<br/>/api/connectors/*"]
    end
    
    subgraph "Background Processing"
        CeleryApp["celery_init.py<br/>Celery instance"]
        WorkerTasks["worker.py<br/>ingest_worker()<br/>remote_worker()<br/>reingest_source_worker()"]
        TasksAPI["tasks.py<br/>ingest.delay()<br/>ingest_remote.delay()"]
        CeleryBeat["Celery Beat Scheduler<br/>schedule_syncs"]
    end
    
    subgraph "Data Storage"
        MongoDB["MongoDB<br/>settings.MONGO_DB_NAME<br/>sources, agents,<br/>conversations, prompts"]
        RedisDB0["Redis DB 0<br/>CELERY_BROKER_URL<br/>Task Queue"]
        RedisDB1["Redis DB 1<br/>CELERY_RESULT_BACKEND<br/>Task Results"]
        RedisDB2["Redis DB 2<br/>CACHE_REDIS_URL<br/>LLM Cache"]
        VectorStore["Vector Store<br/>FAISS/Elasticsearch/<br/>Qdrant/Milvus/LanceDB"]
        LocalFiles["Local Storage<br/>inputs/ directory"]
    end
    
    Vite --> App
    App --> Navigation
    App --> Redux
    Navigation --> FlaskApp
    Redux --> FlaskApp
    
    FlaskApp --> AuthMiddleware
    AuthMiddleware --> AnswerBlueprint
    AuthMiddleware --> UserBlueprint
    AuthMiddleware --> InternalBlueprint
    AuthMiddleware --> ConnectorBlueprint
    
    UserBlueprint --> TasksAPI
    TasksAPI --> RedisDB0
    RedisDB0 --> CeleryApp
    CeleryApp --> WorkerTasks
    CeleryBeat --> RedisDB0
    
    WorkerTasks --> MongoDB
    WorkerTasks --> VectorStore
    WorkerTasks --> LocalFiles
    FlaskApp --> MongoDB
    FlaskApp --> RedisDB2
    CeleryApp --> RedisDB1
```

**Sources:** [application/app.py:1-116](), [application/worker.py:1-816](), [application/core/settings.py:1-138](), [frontend/src/App.tsx:1-96](), [frontend/src/Navigation.tsx:1-654](), [application/api/user/tasks.py:1-113]()

---

## Frontend Architecture

The frontend is a React 19 single-page application built with Vite, using Redux Toolkit for state management and React Router for navigation. It runs on port 5173 in development mode.

### Frontend Technology Stack

| Component | Technology | Location |
|-----------|------------|----------|
| Build Tool | Vite 6.3.5 | [frontend/package.json:72]() |
| Framework | React 19.1.0 | [frontend/package.json:31]() |
| State Management | Redux Toolkit 2.8.2 | [frontend/package.json:22]() |
| Routing | React Router DOM 7.6.1 | [frontend/package.json:39]() |
| Styling | Tailwind CSS 4.1.11 | [frontend/package.json:70]() |
| Internationalization | react-i18next 15.4.0 | [frontend/package.json:36]() |

### Application Structure and Routing

```mermaid
graph LR
    App["App.tsx<br/>Routes container"]
    AuthWrapper["AuthWrapper<br/>isAuthLoading check"]
    MainLayout["MainLayout<br/>Navigation + Outlet"]
    Conversation["Conversation.tsx<br/>Route: /"]
    Settings["Setting<br/>Route: /settings/*"]
    Agents["Agents<br/>Route: /agents/*"]
    SharedConv["SharedConversation<br/>Route: /share/:identifier"]
    SharedAgent["SharedAgentGate<br/>Route: /shared/agent/:agentId"]
    
    App --> AuthWrapper
    AuthWrapper --> MainLayout
    MainLayout --> Conversation
    MainLayout --> Settings
    MainLayout --> Agents
    App --> SharedConv
    App --> SharedAgent
```

The routing structure is defined in [frontend/src/App.tsx:77-92](). The `MainLayout` component [frontend/src/App.tsx:33-53]() wraps authenticated routes and manages the navigation sidebar state.

### Redux State Architecture

```mermaid
graph TB
    Store["Redux Store<br/>configureStore"]
    ConvSlice["conversationSlice<br/>queries, status,<br/>conversationId"]
    PrefSlice["preferenceSlice<br/>agents, conversations,<br/>selectedAgent, token"]
    UploadSlice["uploadSlice<br/>file attachments"]
    SharedSlice["sharedConversationSlice<br/>public share state"]
    
    Store --> ConvSlice
    Store --> PrefSlice
    Store --> UploadSlice
    Store --> SharedSlice
    
    ConvSlice -->|"updateStreamingQuery"| UI1["ConversationBubble"]
    PrefSlice -->|"setSelectedAgent"| UI2["Navigation"]
    UploadSlice -->|"file upload status"| UI3["Upload Modal"]
```

Key Redux slices referenced in [frontend/src/Navigation.tsx:26-53]():
- `conversationSlice`: Manages conversation queries and streaming state
- `preferenceSlice`: Stores user preferences, agent selection, and authentication token
- `uploadSlice`: Tracks document upload progress
- `sharedConversationSlice`: Handles shared conversation state

### Navigation Component Flow

The `Navigation` component [frontend/src/Navigation.tsx:61-653]() implements the sidebar with several key responsibilities:

| Function | Purpose | Lines |
|----------|---------|-------|
| `fetchRecentAgents()` | Loads pinned and recently used agents | [106-139]() |
| `fetchConversations()` | Retrieves conversation history | [141-151]() |
| `handleConversationClick()` | Loads selected conversation | [201-252]() |
| `resetConversation()` | Clears active conversation state | [254-263]() |

**Sources:** [frontend/src/App.tsx:1-96](), [frontend/src/Navigation.tsx:1-654](), [frontend/package.json:1-76]()

---

## Backend Architecture

The backend is a Flask 3.1.1 application running on port 7091, served by Gunicorn WSGI server with environment-based configuration. It implements a blueprint-based modular architecture with authentication middleware.

### Flask Application Initialization

```mermaid
graph TB
    AppPy["app.py<br/>Flask app creation"]
    Blueprints["Blueprint Registration"]
    Settings["settings.py<br/>Settings(BaseSettings)"]
    Auth["authenticate_request()<br/>@app.before_request"]
    CORS["after_request()<br/>CORS headers"]
    
    AppPy --> Settings
    AppPy --> Blueprints
    AppPy --> Auth
    AppPy --> CORS
    
    Blueprints --> UserBP["user Blueprint<br/>api/user/routes.py"]
    Blueprints --> AnswerBP["answer Blueprint<br/>api/answer"]
    Blueprints --> InternalBP["internal Blueprint<br/>api/internal/routes.py"]
    Blueprints --> ConnectorBP["connector Blueprint<br/>api/connector/routes.py"]
    
    Settings --> EnvVars["Environment Variables<br/>AUTH_TYPE, LLM_PROVIDER,<br/>VECTOR_STORE, etc."]
```

The Flask application is initialized in [application/app.py:30-42]() with blueprint registration on lines 31-34. The `Settings` class [application/core/settings.py:12-135]() uses Pydantic for configuration validation.

### Authentication Middleware

```mermaid
graph LR
    Request["HTTP Request"]
    BeforeReq["@app.before_request<br/>authenticate_request()"]
    HandleAuth["handle_auth(request)"]
    AuthType{"settings.AUTH_TYPE"}
    NoAuth["None<br/>Skip validation"]
    SimpleJWT["simple_jwt<br/>Use SIMPLE_JWT_TOKEN"]
    SessionJWT["session_jwt<br/>Validate JWT from header"]
    DecodedToken["request.decoded_token"]
    
    Request --> BeforeReq
    BeforeReq --> HandleAuth
    HandleAuth --> AuthType
    AuthType -->|"None"| NoAuth
    AuthType -->|"simple_jwt"| SimpleJWT
    AuthType -->|"session_jwt"| SessionJWT
    NoAuth --> DecodedToken
    SimpleJWT --> DecodedToken
    SessionJWT --> DecodedToken
```

Authentication is handled in [application/app.py:91-101]() which calls `handle_auth()` from [application/auth.py](). The decoded token is attached to `request.decoded_token` for use in route handlers.

JWT token generation for `session_jwt` mode occurs at [application/app.py:80-88]() using the `python-jose` library.

### Blueprint Organization

The API is organized into namespaces registered in [application/api/user/routes.py:1-49]():

| Namespace | Purpose | Registration Line |
|-----------|---------|-------------------|
| `analytics_ns` | Analytics endpoints | [22]() |
| `attachments_ns` | File attachment handling | [25]() |
| `conversations_ns` | Conversation CRUD | [28]() |
| `agents_ns` | Agent management | [31]() |
| `agents_sharing_ns` | Agent sharing endpoints | [32]() |
| `agents_webhooks_ns` | Agent webhook triggers | [33]() |
| `prompts_ns` | Prompt template management | [36]() |
| `sharing_ns` | Conversation sharing | [39]() |
| `sources_ns` | Document source management | [42]() |
| `sources_chunks_ns` | Chunk-level operations | [43]() |
| `sources_upload_ns` | Upload endpoints | [44]() |
| `tools_ns` | Tool management | [47]() |
| `tools_mcp_ns` | MCP OAuth integration | [48]() |

### Configuration Management

The `Settings` class [application/core/settings.py:12-135]() uses environment variables with Pydantic validation:

```python
class Settings(BaseSettings):
    AUTH_TYPE: Optional[str] = None  # Line 13
    LLM_PROVIDER: str = "docsgpt"  # Line 14
    VECTOR_STORE: str = "faiss"  # Line 38-39
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"  # Line 19
    MONGO_URI: str = "mongodb://localhost:27017/docsgpt"  # Line 21
```

**Sources:** [application/app.py:1-116](), [application/core/settings.py:1-138](), [application/api/user/routes.py:1-49]()

---

## Background Processing System

DocsGPT uses Celery 5.4.0 for asynchronous task processing with Redis as the message broker and result backend. Background tasks handle document ingestion, embeddings generation, scheduled syncs, and webhook processing.

### Celery Architecture

```mermaid
graph TB
    TaskAPI["tasks.py<br/>@celery.task decorators"]
    CeleryInit["celery_init.py<br/>Celery('application')"]
    RedisDB0["Redis DB 0<br/>localhost:6379/0<br/>CELERY_BROKER_URL"]
    RedisDB1["Redis DB 1<br/>localhost:6379/1<br/>CELERY_RESULT_BACKEND"]
    Worker["worker.py<br/>Task implementations"]
    Beat["Celery Beat<br/>Periodic task scheduler"]
    
    TaskAPI -->|"task.delay()"| RedisDB0
    RedisDB0 --> CeleryInit
    CeleryInit --> Worker
    Worker --> RedisDB1
    Beat -->|"schedule_syncs"| RedisDB0
    
    Worker --> IngestWorker["ingest_worker()<br/>Line 218"]
    Worker --> RemoteWorker["remote_worker()<br/>Line 692"]
    Worker --> ReingestWorker["reingest_source_worker()<br/>Line 363"]
    Worker --> ConnectorWorker["ingest_connector()<br/>Line 735"]
```

### Celery Task Definitions

Tasks are defined in [application/api/user/tasks.py:1-113]() as Celery task wrappers:

```python
@celery.task(bind=True)
def ingest(self, directory, formats, job_name, user, file_path, filename):
    resp = ingest_worker(self, directory, formats, job_name, file_path, filename, user)
    return resp
```

| Task Name | Worker Function | Purpose | Definition |
|-----------|----------------|---------|------------|
| `ingest` | `ingest_worker()` | Local file ingestion | [16-18]() |
| `ingest_remote` | `remote_worker()` | Remote URL/crawler ingestion | [22-24]() |
| `ingest_connector_task` | `ingest_connector()` | Cloud connector ingestion | [54-84]() |
| `reingest_source_task` | `reingest_source_worker()` | Incremental updates | [28-32]() |
| `schedule_syncs` | `sync_worker()` | Scheduled source synchronization | [36-38]() |
| `store_attachment` | `attachment_worker()` | Chat attachment processing | [42-44]() |
| `process_agent_webhook` | `agent_webhook_worker()` | Webhook execution | [48-50]() |

### Document Ingestion Pipeline

```mermaid
graph LR
    Upload["File Upload<br/>POST /api/upload"]
    Task["ingest.delay()"]
    TempDir["tempfile.TemporaryDirectory()"]
    Storage["StorageCreator.get_storage()"]
    Reader["SimpleDirectoryReader"]
    Chunker["Chunker<br/>classic_chunk strategy"]
    Embeddings["embed_and_store_documents()"]
    VectorStore["Vector Store Index"]
    UploadIndex["POST /api/upload_index"]
    MongoDB["sources_collection.insert_one()"]
    
    Upload --> Task
    Task --> TempDir
    Task --> Storage
    Storage --> Reader
    Reader --> Chunker
    Chunker --> Embeddings
    Embeddings --> VectorStore
    VectorStore --> UploadIndex
    UploadIndex --> MongoDB
```

The `ingest_worker()` function [application/worker.py:218-361]() follows this flow:

1. **Lines 249-296**: Download files from storage to temporary directory
2. **Lines 300-308**: Use `SimpleDirectoryReader` to parse files
3. **Lines 313-321**: Chunk documents with `Chunker` class
4. **Line 328**: Call `embed_and_store_documents()` for embeddings
5. **Line 349**: Upload index files via `/api/upload_index`

### Periodic Task Scheduling

Celery Beat schedules periodic tasks in [application/api/user/tasks.py:87-101]():

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(timedelta(days=1), schedule_syncs.s("daily"))
    sender.add_periodic_task(timedelta(weeks=1), schedule_syncs.s("weekly"))
    sender.add_periodic_task(timedelta(days=30), schedule_syncs.s("monthly"))
```

The `schedule_syncs` task [application/api/user/tasks.py:36-38]() triggers `sync_worker()` which re-ingests sources with matching `sync_frequency` values.

### Incremental Re-ingestion

```mermaid
graph TB
    Trigger["reingest_source_task(source_id, user)"]
    LoadSource["sources_collection.find_one()"]
    ScanFiles["SimpleDirectoryReader<br/>Build directory_structure"]
    CompareStructs["Compare old vs new<br/>directory_structure"]
    Detect["Detect added_files<br/>and removed_files"]
    DeleteChunks["vector_store.delete_chunk(cid)"]
    IngestNew["Chunk and embed<br/>new files only"]
    UpdateDB["Update MongoDB<br/>directory_structure"]
    
    Trigger --> LoadSource
    LoadSource --> ScanFiles
    ScanFiles --> CompareStructs
    CompareStructs --> Detect
    Detect --> DeleteChunks
    Detect --> IngestNew
    IngestNew --> UpdateDB
```

The `reingest_source_worker()` [application/worker.py:363-666]() implements delta detection:

- **Lines 450-457**: Parse old `directory_structure` from MongoDB
- **Lines 458-497**: Compare old vs new file lists using `_flatten_directory_structure()`
- **Lines 519-550**: Delete chunks for removed files
- **Lines 552-629**: Process and embed only new files

**Sources:** [application/api/user/tasks.py:1-113](), [application/worker.py:1-816](), [application/celery_init.py](), [application/core/settings.py:19-21]()

---

## Data Storage Layer

DocsGPT uses a multi-database architecture with MongoDB for document storage, Redis for caching and task queuing, and pluggable vector stores for semantic search.

### Storage Components

```mermaid
graph TB
    subgraph "MongoDB Collections"
        Sources["sources<br/>Document metadata,<br/>file_path, directory_structure"]
        Agents["agents<br/>Agent configs,<br/>source bindings, prompts"]
        Conversations["conversations<br/>Chat history,<br/>agent_id, user"]
        Prompts["prompts<br/>System prompt templates"]
        APIKeys["api_keys<br/>Scoped credentials"]
        Tools["tools<br/>MCP tool definitions"]
    end
    
    subgraph "Redis Databases"
        RDB0["DB 0: Celery Broker<br/>CELERY_BROKER_URL<br/>Task queue messages"]
        RDB1["DB 1: Result Backend<br/>CELERY_RESULT_BACKEND<br/>Task results"]
        RDB2["DB 2: LLM Cache<br/>CACHE_REDIS_URL<br/>Response caching"]
    end
    
    subgraph "Vector Stores"
        FAISS["FAISS<br/>indexes/{id}/index.faiss<br/>indexes/{id}/index.pkl"]
        ES["Elasticsearch<br/>ELASTIC_INDEX: docsgpt"]
        Qdrant["Qdrant<br/>QDRANT_COLLECTION_NAME"]
        Milvus["Milvus<br/>MILVUS_COLLECTION_NAME"]
        LanceDB["LanceDB<br/>LANCEDB_PATH"]
    end
    
    Settings["settings.VECTOR_STORE"] --> FAISS
    Settings --> ES
    Settings --> Qdrant
    Settings --> Milvus
    Settings --> LanceDB
```

### MongoDB Schema

MongoDB connection is established via [application/core/mongo_db.py]() using the URI from [application/core/settings.py:21-22]():

```python
MONGO_URI: str = "mongodb://localhost:27017/docsgpt"
MONGO_DB_NAME: str = "docsgpt"
```

Key collections accessed in worker and API code:

| Collection | Purpose | Key Fields | Usage Location |
|------------|---------|------------|----------------|
| `sources` | Document metadata | `_id`, `user`, `file_path`, `directory_structure`, `tokens`, `retriever` | [application/worker.py:38]() |
| `agents` | Agent configurations | `name`, `source` (DBRef), `prompt_id`, `tools`, `chunks` | [application/worker.py:151-172]() |
| `conversations` | Chat history | `user`, `agent_id`, `queries`, `shared_token` | [application/api/internal/routes.py:16]() |
| `prompts` | Prompt templates | `name`, `content` | Referenced in worker |

### Redis Database Allocation

Redis is used for three distinct purposes with separate database indices [application/core/settings.py:19-21,62]():

```python
CELERY_BROKER_URL: str = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
CACHE_REDIS_URL: str = "redis://localhost:6379/2"
```

### Vector Store Configuration

The system supports multiple vector store backends via [application/core/settings.py:38-39]():

```python
VECTOR_STORE: str = "faiss"  # or "elasticsearch" or "qdrant" or "milvus" or "lancedb"
```

**FAISS Storage:** Index files are stored at `indexes/{source_id}/index.faiss` and `indexes/{source_id}/index.pkl`. Upload occurs in [application/api/internal/routes.py:67-86]():

```python
if settings.VECTOR_STORE == "faiss":
    faiss_storage_path = f"{index_base_path}/index.faiss"
    pkl_storage_path = f"{index_base_path}/index.pkl"
    storage.save_file(file_faiss, faiss_storage_path)
    storage.save_file(file_pkl, pkl_storage_path)
```

**Elasticsearch Configuration:** [application/core/settings.py:80-85]()
- `ELASTIC_CLOUD_ID`, `ELASTIC_USERNAME`, `ELASTIC_PASSWORD`, `ELASTIC_URL`
- Index name: `ELASTIC_INDEX` (default: `"docsgpt"`)

**Qdrant Configuration:** [application/core/settings.py:96-109]()
- Collection: `QDRANT_COLLECTION_NAME` (default: `"docsgpt"`)
- Connection: `QDRANT_URL`, `QDRANT_PORT`, `QDRANT_API_KEY`
- Distance function: `QDRANT_DISTANCE_FUNC` (default: `"Cosine"`)

### File Storage Abstraction

```mermaid
graph LR
    StorageCreator["StorageCreator.get_storage()"]
    Settings{"settings.STORAGE_TYPE"}
    LocalStorage["LocalStorage<br/>inputs/ directory"]
    S3Storage["S3Storage<br/>AWS S3 bucket"]
    
    StorageCreator --> Settings
    Settings -->|"local"| LocalStorage
    Settings -->|"s3"| S3Storage
    
    LocalStorage --> Methods["save_file()<br/>get_file()<br/>list_files()<br/>is_directory()"]
    S3Storage --> Methods
```

Storage abstraction defined in [application/storage/storage_creator.py]() with `settings.STORAGE_TYPE` [application/core/settings.py:125]() controlling local vs S3 storage.

The worker uses this abstraction in [application/worker.py:243-296]() for downloading files during ingestion.

**Sources:** [application/core/settings.py:1-138](), [application/worker.py:36-40](), [application/api/internal/routes.py:36-128]()

---

## Deployment Architecture

DocsGPT uses Docker containers for deployment with multi-stage builds to optimize image size. The application can run on various platforms from single-machine Docker Compose to Kubernetes clusters.

### Container Architecture

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BuilderStage["Builder Stage<br/>Ubuntu 24.04<br/>Python 3.12 install"]
        ModelDownload["wget mpnet-base-v2.zip<br/>Extract to /models"]
        VenvSetup["python3.12 -m venv /venv<br/>pip install requirements"]
        FinalStage["Final Stage<br/>Ubuntu 24.04<br/>Python 3.12 runtime"]
    end
    
    subgraph "Runtime Container"
        AppUser["appuser:appuser<br/>Non-root user"]
        WorkDir["/app<br/>Working directory"]
        VenvCopy["Copy /venv from builder"]
        ModelsCopy["Copy /models from builder"]
        AppCode["Copy application code"]
        Gunicorn["gunicorn -w 1<br/>--bind 0.0.0.0:7091<br/>application.wsgi:app"]
    end
    
    BuilderStage --> ModelDownload
    ModelDownload --> VenvSetup
    VenvSetup --> FinalStage
    FinalStage --> AppUser
    AppUser --> WorkDir
    WorkDir --> VenvCopy
    WorkDir --> ModelsCopy
    WorkDir --> AppCode
    AppCode --> Gunicorn
```

The Dockerfile [application/Dockerfile:1-88]() uses a two-stage build:

**Builder Stage (Lines 2-43):**
- Base: Ubuntu 24.04
- Python 3.12 installation via deadsnakes PPA
- Downloads pre-trained embedding model (`mpnet-base-v2.zip`)
- Creates virtual environment at `/venv`
- Installs requirements from [application/requirements.txt:1-92]()

**Final Stage (Lines 46-88):**
- Minimal Ubuntu 24.04 runtime
- Copies `/venv` and `/models` from builder
- Creates non-root `appuser` for security [application/Dockerfile:59-60]()
- Exposes port 7091 [application/Dockerfile:81]()
- Runs Gunicorn with 1 worker and 120s timeout [application/Dockerfile:87]()

### Multi-Container Deployment

```mermaid
graph TB
    subgraph "Docker Compose Services"
        Frontend["frontend<br/>Vite dev server<br/>Port 5173"]
        Backend["backend<br/>Flask + Gunicorn<br/>Port 7091"]
        Worker["worker<br/>Celery worker<br/>document processing"]
        Redis["redis<br/>Port 6379<br/>3 databases"]
        MongoDB["mongodb<br/>Port 27017<br/>docsgpt database"]
    end
    
    Frontend -->|"API requests"| Backend
    Backend -->|"Enqueue tasks"| Redis
    Worker -->|"Consume tasks"| Redis
    Backend -->|"Store data"| MongoDB
    Worker -->|"Store data"| MongoDB
    Worker -->|"Result backend"| Redis
```

Docker Compose configuration (not shown in provided files) typically defines these services with the environment variables from [application/core/settings.py:1-138]().

### Python Dependencies

Key dependencies from [application/requirements.txt:1-92]():

| Category | Packages | Lines |
|----------|----------|-------|
| Web Framework | `Flask==3.1.1`, `gunicorn==23.0.0` | [14, 23]() |
| Task Queue | `celery==5.4.0`, `redis==5.2.1` | [4, 70]() |
| Database | `pymongo==4.11.3` | [64]() |
| AI/ML | `langchain==0.3.20`, `sentence-transformers==3.3.1`, `faiss-cpu==1.9.0.post1` | [32, 75, 15]() |
| LLM Providers | `openai==1.78.1`, `anthropic==0.49.0`, `google-genai==1.3.0` | [47, 1, 18]() |
| Document Parsing | `pypdf==5.5.0`, `docx2txt==0.8`, `beautifulsoup4==4.13.4` | [65, 7, 3]() |

### Environment Configuration

The application loads configuration from `.env` file [application/core/settings.py:137]():

```python
settings = Settings(_env_file=path.joinpath(".env"), _env_file_encoding="utf-8")
```

Critical environment variables:
- `AUTH_TYPE`: Authentication mode (None, `simple_jwt`, `session_jwt`)
- `LLM_PROVIDER`: LLM backend selection
- `VECTOR_STORE`: Vector database selection
- `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`: Redis URLs
- `MONGO_URI`: MongoDB connection string

### Kubernetes Considerations

For Kubernetes deployments (manifests not shown in provided files), the architecture typically includes:

- **Deployments**: Separate deployments for frontend, backend, and worker
- **Services**: LoadBalancer for frontend, ClusterIP for internal services
- **PersistentVolumeClaims**: For MongoDB data and FAISS indexes
- **ConfigMaps/Secrets**: For environment variables and API keys
- **HorizontalPodAutoscaler**: For worker scaling based on queue length

**Sources:** [application/Dockerfile:1-88](), [application/requirements.txt:1-92](), [application/core/settings.py:1-138](), [application/wsgi.py:1-6]()

---

## Request Flow: Document Ingestion

This section traces a complete document ingestion flow from upload to vector storage, demonstrating how frontend, backend, and worker components interact.

### Upload Flow Diagram

```mermaid
sequenceDiagram
    participant UI as Upload Modal<br/>(Upload.tsx)
    participant Redux as uploadSlice
    participant API as POST /api/upload
    participant Auth as authenticate_request()
    participant Task as ingest.delay()
    participant Redis as Redis DB 0
    participant Worker as ingest_worker()
    participant Storage as StorageCreator
    participant Mongo as sources_collection
    
    UI->>Redux: Dispatch file upload
    UI->>API: POST multipart/form-data
    API->>Auth: Validate JWT token
    Auth-->>API: request.decoded_token
    API->>Storage: save_file(file, file_path)
    API->>Task: ingest.delay(directory, formats, job_name, user, file_path, filename)
    Task->>Redis: Enqueue task
    API-->>UI: Return task_id
    UI->>Redux: Set upload status
    
    Redis->>Worker: Dequeue task
    Worker->>Storage: get_file(file_path)
    Worker->>Worker: SimpleDirectoryReader.load_data()
    Worker->>Worker: Chunker.chunk()
    Worker->>Worker: embed_and_store_documents()
    Worker->>API: POST /api/upload_index
    API->>Storage: save_file(index.faiss)
    API->>Mongo: sources_collection.insert_one()
    Worker-->>Redis: Store result
    UI->>API: Poll GET /api/task_status?task_id=...
    API-->>UI: Task complete
```

### Step-by-Step Code Flow

**1. Frontend Upload Initialization**

User selects files via drag-and-drop or file picker in the Upload modal. The file is uploaded via XHR with progress tracking.

**2. Backend Upload Endpoint**

The upload endpoint (likely in a sources upload namespace) receives the file:
- Authentication middleware [application/app.py:91-101]() validates the JWT
- File is saved to storage using `StorageCreator.get_storage()` [application/worker.py:243]()
- Task is enqueued: `ingest.delay()` [application/api/user/tasks.py:16-18]()

**3. Celery Task Execution**

The `ingest` task wrapper calls `ingest_worker()` [application/worker.py:218-361]():

```python
def ingest_worker(self, directory, formats, job_name, file_path, filename, user, retriever="classic"):
    storage = StorageCreator.get_storage()  # Line 243
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Download from storage to temp (Lines 253-296)
        file_data = storage.get_file(file_path)
        
        # Parse documents (Lines 300-308)
        reader = SimpleDirectoryReader(input_dir=temp_dir, ...)
        raw_docs = reader.load_data()
        
        # Chunk documents (Lines 313-319)
        chunker = Chunker(chunking_strategy="classic_chunk", ...)
        raw_docs = chunker.chunk(documents=raw_docs)
        
        # Generate embeddings (Line 328)
        embed_and_store_documents(docs, vector_store_path, id, self)
        
        # Upload index (Line 349)
        upload_index(vector_store_path, file_data)
```

**4. Index Upload**

The `upload_index()` function [application/worker.py:109-145]() sends index files to `/api/upload_index`:

```python
if settings.VECTOR_STORE == "faiss":
    files = {
        "file_faiss": open(faiss_path, "rb"),
        "file_pkl": open(pkl_path, "rb"),
    }
    response = requests.post(
        urljoin(settings.API_URL, "/api/upload_index"),
        files=files,
        data=file_data,
    )
```

**5. Internal API Persistence**

The `/api/upload_index` endpoint [application/api/internal/routes.py:36-128]() saves index files and updates MongoDB:

```python
storage.save_file(file_faiss, faiss_storage_path)  # Line 84
storage.save_file(file_pkl, pkl_storage_path)  # Line 85

sources_collection.insert_one({
    "_id": ObjectId(id),
    "user": user,
    "name": job_name,
    "file_path": file_path,
    "directory_structure": directory_structure,
    ...
})  # Lines 110-126
```

**6. Frontend Status Polling**

The UI polls task status via an endpoint (not shown in provided files) that queries Redis DB 1 for task results using the `task_id`.

**Sources:** [application/worker.py:218-361](), [application/api/user/tasks.py:16-18](), [application/api/internal/routes.py:36-128](), [application/app.py:91-101]()

---

## Request Flow: Question Answering

This section traces a question answering request through the RAG (Retrieval-Augmented Generation) pipeline.

### Answer Flow Diagram

```mermaid
sequenceDiagram
    participant UI as MessageInput.tsx
    participant Redux as conversationSlice
    participant API as POST /api/answer
    participant Auth as authenticate_request()
    participant Agent as AgentCreator.create_agent()
    participant Retriever as RetrieverCreator.create_retriever()
    participant VectorStore as Vector Store Query
    participant LLM as LLM Provider
    participant SSE as Server-Sent Events
    
    UI->>Redux: Dispatch sendQuery
    Redux->>API: POST {question, conversation_id, agent_id}
    API->>Auth: Validate token
    Auth-->>API: request.decoded_token
    API->>Agent: Create agent instance
    API->>Retriever: Setup retriever with source
    API->>VectorStore: Search for relevant chunks
    VectorStore-->>Retriever: Return top-k documents
    Retriever-->>Agent: Context documents
    Agent->>LLM: Generate response with context
    
    loop Streaming Response
        LLM-->>Agent: Token chunk
        Agent->>SSE: Send event (id, thought, source, answer)
        SSE-->>Redux: Update streaming state
        Redux-->>UI: Render incremental answer
    end
    
    LLM-->>Agent: Final response
    Agent->>SSE: Send "end" event
    SSE-->>Redux: Mark query complete
```

### RAG Pipeline Code Flow

**1. Frontend Query Submission**

User types message and submits via `MessageInput` component. The query is dispatched to Redux and sent to `/api/answer`.

**2. Backend Answer Endpoint**

The answer blueprint (in `application/api/answer/`) receives the request:
- Authentication: [application/app.py:91-101]()
- Agent retrieval from MongoDB based on `agent_id` or `selectedAgent`
- Agent creation using `AgentCreator.create_agent()` [application/worker.py:164-175]()

**3. Retriever Setup**

The retriever is configured with source and embeddings:

```python
retriever = RetrieverCreator.create_retriever(
    retriever,
    source=source,
    chat_history=[],
    prompt=prompt,
    chunks=chunks,
    token_limit=settings.DEFAULT_MAX_HISTORY,
    gpt_model=settings.LLM_NAME,
    user_api_key=user_api_key,
    decoded_token=decoded_token,
)  # Lines 176-186
```

**4. Vector Store Query**

The retriever queries the vector store for semantically similar chunks. For FAISS, this involves:
- Loading `index.faiss` and `index.pkl` from storage
- Computing query embedding
- Performing similarity search to retrieve top-k documents

**5. LLM Generation with Streaming**

The agent generates a response with streaming output:

```python
answer = agent.gen(query=input_data, retriever=retriever)  # Line 187

for line in answer:
    if "answer" in line:
        response_full += str(line["answer"])  # Line 195
    elif "sources" in line:
        source_log_docs.extend(line["sources"])  # Line 197
    elif "tool_calls" in line:
        tool_calls.extend(line["tool_calls"])  # Line 199
    elif "thought" in line:
        thought += line["thought"]  # Line 201
```

**6. Server-Sent Events**

The backend streams events to the frontend:
- `id`: Unique identifier
- `thought`: Agent reasoning process
- `source`: Retrieved document citations
- `tool_calls`: External tool invocations
- `answer`: Incremental response tokens
- `end`: Final event

**7. Frontend Rendering**

Redux reducers update state for each event type:
- `updateStreamingQuery`: Appends answer tokens
- `updateThought`: Displays reasoning
- `updateStreamingSource`: Shows citations
- `updateToolCalls`: Logs tool usage

The `ConversationBubble` component renders the final UI with markdown support, code highlighting, and expandable sources.

**Sources:** [application/worker.py:147-213](), [application/app.py:91-101](), [application/core/settings.py:24]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/index.css](frontend/src/index.css)

</details>



This document provides a detailed overview of DocsGPT's frontend architecture, including its component structure, state management, and data flow patterns. It focuses on the client-side implementation that powers the user interface and interactions with the backend services. For information about the backend architecture, see page 2.2 (Backend Architecture), and for details about the RAG system, see page 2.5 (RAG System).

## Overview

DocsGPT's frontend is built with React 19 and TypeScript, using a modern architecture that emphasizes component reusability, state management with Redux Toolkit, and responsive design. The application is bundled with Vite and uses Tailwind CSS v4 for styling.

**Technology Stack Diagram**

```mermaid
graph TD
    subgraph "Core Framework"
        React["React 19.1.0"]
        ReactDOM["react-dom 19.0.0"]
        TypeScript["TypeScript 5.8.3"]
    end
    
    subgraph "State Management"
        ReduxToolkit["@reduxjs/toolkit 2.8.2"]
        ReactRedux["react-redux 9.2.0"]
    end
    
    subgraph "Routing & Navigation"
        ReactRouter["react-router-dom 7.6.1"]
    end
    
    subgraph "UI & Styling"
        TailwindCSS["tailwindcss 4.1.11"]
        ReactMarkdown["react-markdown 9.0.1"]
        SyntaxHighlighter["react-syntax-highlighter 15.6.1"]
        Mermaid["mermaid 11.12.0"]
    end
    
    subgraph "Internationalization"
        i18next["i18next 25.5.3"]
        ReactI18next["react-i18next 15.4.0"]
        LanguageDetector["i18next-browser-languagedetector 8.0.2"]
    end
    
    subgraph "Build Tools"
        Vite["Vite 6.3.5"]
        ViteReact["@vitejs/plugin-react 4.3.4"]
        ViteSVGR["vite-plugin-svgr 4.3.0"]
    end
    
    React --> ReduxToolkit
    React --> ReactRouter
    React --> TailwindCSS
    React --> i18next
    Vite --> ViteReact
```

Sources: [frontend/package.json:21-44](), [frontend/package.json:46-73]()

## Component Structure

The frontend application follows a hierarchical component structure with the main routing defined in `App.tsx`. The layout consists of a navigation sidebar and main content area that changes based on the current route.

**Application Component Hierarchy**

```mermaid
graph TD
    App["App.tsx\nRoot component"] --> AuthWrapper["AuthWrapper\nHandles auth loading state"]
    App --> Routes["React Router\nDefines application routes"]
    
    AuthWrapper --> MainLayout["MainLayout\nShared layout wrapper"]
    
    MainLayout --> Navigation["Navigation.tsx\nSidebar navigation"]
    MainLayout --> ActionButtons["ActionButtons\nNew chat & share buttons"]
    MainLayout --> Outlet["Outlet\nRoute content"]
    MainLayout --> UploadToast["UploadToast\nUpload progress notifications"]
    
    Routes --> Route1["Route: /"]
    Routes --> Route2["Route: /settings/*"]
    Routes --> Route3["Route: /agents/*"]
    Routes --> Route4["Route: /share/:identifier"]
    Routes --> Route5["Route: /shared/agent/:agentId"]
    
    Route1 --> Conversation["Conversation.tsx\nMain chat interface"]
    Route2 --> Setting["Setting\nSettings pages"]
    Route3 --> Agents["Agents\nAgent management"]
    Route4 --> SharedConversation["SharedConversation\nPublic conversation view"]
    Route5 --> SharedAgentGate["SharedAgentGate\nPublic agent interface"]
    
    Conversation --> ConversationMessages["ConversationMessages.tsx\nMessage display"]
    Conversation --> MessageInput["MessageInput.tsx\nUser input component"]
    
    ConversationMessages --> ConversationBubble["ConversationBubble.tsx\nIndividual message bubble"]
    ConversationMessages --> Hero["Hero.tsx\nEmpty state with examples"]
    
    Navigation --> ConversationTile["ConversationTile\nConversation history item"]
    Navigation --> AgentImage["AgentImage\nAgent avatar display"]
```

**Key Components**

| Component | File | Purpose |
|-----------|------|---------|
| `App` | [frontend/src/App.tsx:54-95]() | Root component with routing and theme setup |
| `MainLayout` | [frontend/src/App.tsx:33-52]() | Shared layout with navigation and content area |
| `Navigation` | [frontend/src/Navigation.tsx:61-653]() | Sidebar with agents, conversations, and settings links |
| `Conversation` | [frontend/src/conversation/Conversation.tsx:32-197]() | Main chat interface with message history and input |
| `ConversationMessages` | [frontend/src/conversation/ConversationMessages.tsx:44-240]() | Scrollable message list with streaming updates |
| `ConversationBubble` | [frontend/src/conversation/ConversationBubble.tsx:45-627]() | Individual message rendering with markdown, sources, and tool calls |
| `MessageInput` | [frontend/src/components/MessageInput.tsx]() | Text input with file attachments and source/tool selection |
| `Hero` | [frontend/src/Hero.tsx:4-56]() | Welcome screen with example queries |

Sources: [frontend/src/App.tsx:54-95](), [frontend/src/Navigation.tsx:61-653](), [frontend/src/conversation/Conversation.tsx:32-197](), [frontend/src/conversation/ConversationMessages.tsx:44-240]()

## State Management

DocsGPT uses Redux Toolkit for state management, organizing application state into multiple slices for different concerns. The store is configured with Redux DevTools for debugging.

**Redux Store Architecture**

```mermaid
graph TD
    subgraph "Store Configuration"
        Store["store.ts\nconfigureStore()"]
        Store --> Middleware["Middleware\nserializableCheck disabled"]
    end
    
    subgraph "State Slices"
        conversationSlice["conversationSlice.ts"]
        preferenceSlice["preferenceSlice.ts"]
        sharedConversationSlice["sharedConversationSlice.ts"]
        uploadSlice["uploadSlice.ts"]
    end
    
    Store --> conversationSlice
    Store --> preferenceSlice
    Store --> sharedConversationSlice
    Store --> uploadSlice
    
    subgraph "conversationSlice State"
        queries["queries: Query[]"]
        status["status: idle | loading | failed"]
        conversationId["conversationId: string | null"]
    end
    
    subgraph "preferenceSlice State"
        apiKey["apiKey: string"]
        selectedDocs["selectedDocs: Doc | null"]
        sourceDocs["sourceDocs: Doc[] | null"]
        conversations["conversations: {data, loading}"]
        token["token: string | null"]
        prompt["prompt: PromptInfo"]
        chunks["chunks: string"]
        selectedAgent["selectedAgent: Agent | null"]
        agents["agents: Agent[] | null"]
    end
    
    subgraph "uploadSlice State"
        attachments["attachments: Attachment[]"]
        uploadStatus["status: uploading | processing | completed"]
    end
    
    conversationSlice --> queries
    conversationSlice --> status
    conversationSlice --> conversationId
    
    preferenceSlice --> apiKey
    preferenceSlice --> selectedDocs
    preferenceSlice --> conversations
    preferenceSlice --> token
    preferenceSlice --> selectedAgent
    
    uploadSlice --> attachments
    uploadSlice --> uploadStatus
```

**Key Redux Slices**

| Slice | File | State Properties | Key Actions |
|-------|------|------------------|-------------|
| `conversationSlice` | [frontend/src/conversation/conversationSlice.ts:17-398]() | `queries`, `status`, `conversationId` | `addQuery`, `updateQuery`, `fetchAnswer`, `updateStreamingQuery`, `updateConversationId` |
| `preferenceSlice` | [frontend/src/preferences/preferenceSlice.ts]() | `apiKey`, `selectedDocs`, `token`, `agents`, `selectedAgent`, `conversations` | `setApiKey`, `setSelectedDocs`, `setAgents`, `setSelectedAgent`, `setConversations` |
| `sharedConversationSlice` | [frontend/src/conversation/sharedConversationSlice.ts]() | Shared conversation state | `setSharedQueries`, `updateSharedQuery` |
| `uploadSlice` | [frontend/src/upload/uploadSlice.ts]() | `attachments`, file upload status | `addAttachment`, `updateAttachment`, `clearAttachments` |

**Async Thunks**

The `fetchAnswer` thunk in `conversationSlice` handles the core chat interaction:

```typescript
// Simplified structure from conversationSlice.ts
export const fetchAnswer = createAsyncThunk<Answer, { question: string; indx?: number }>(
  'fetchAnswer',
  async ({ question, indx }, { dispatch, getState }) => {
    // Create abort controller for cancellation
    // Get current state (attachments, agent, docs, etc.)
    // Make streaming or non-streaming API request
    // Dispatch updates as data arrives
  }
);
```

The thunk dispatches incremental updates during streaming responses via `updateStreamingQuery` actions, enabling real-time UI updates.

Sources: [frontend/src/store.ts]() (inferred), [frontend/src/conversation/conversationSlice.ts:33-398](), [frontend/src/upload/uploadSlice.ts]() (inferred from imports)

## Data Flow

The data flow in DocsGPT follows a unidirectional pattern, where user interactions dispatch actions, which update the Redux store, and then components re-render based on the new state.

```mermaid
sequenceDiagram
    participant User
    participant Components
    participant Redux
    participant API
    participant Backend
    
    User->>Components: Enter question
    Components->>Redux: Dispatch addQuery
    Redux->>Components: Update UI with query
    Components->>Redux: Dispatch fetchAnswer
    
    Redux->>API: Make API call
    API->>Backend: /stream or /api/answer
    
    alt Streaming enabled
        Backend-->>API: Stream response chunks
        loop For each chunk
            API-->>Redux: Update with chunk
            Redux-->>Components: Render partial response
        end
    else Non-streaming
        Backend-->>API: Complete response
        API-->>Redux: Update with complete answer
        Redux-->>Components: Render complete response
    end
    
    Redux->>Redux: Update conversationId
    Redux->>Components: Update conversation history
```

The streaming implementation allows for real-time updates as the AI generates responses, providing a better user experience.

Sources: [frontend/src/conversation/conversationHandlers.ts:92-187](), [frontend/src/conversation/conversationSlice.ts:35-213]()

## API Integration

The frontend communicates with the backend through a structured API client layer that handles authentication, request formatting, and response processing.

```mermaid
classDiagram
    class apiClient {
        +get(url, token, headers, signal)
        +post(url, data, token, headers, signal)
        +put(url, data, token, headers, signal)
        +delete(url, token, headers, signal)
    }
    
    class endpoints {
        +USER: Object
        +CONVERSATION: Object
    }
    
    class conversationService {
        +answer(data, token, signal)
        +answerStream(data, token, signal)
        +search(data, token)
        +feedback(data, token)
        +getConversation(id, token)
        +getConversations(token)
    }
    
    class userService {
        +getDocs(token)
        +getDocsWithPagination(query, token)
        +checkDocs(data, token)
        +getAPIKeys(token)
        +createAPIKey(data, token)
        +getAgents(token)
    }
    
    apiClient <-- conversationService : uses
    apiClient <-- userService : uses
    endpoints <-- conversationService : references
    endpoints <-- userService : references
```

The API services are organized by domain:
- **conversationService**: Handles chat interactions, answers, and feedback
- **userService**: Manages user-related operations like documents, API keys, and settings

Sources: [frontend/src/api/client.ts:1-77](), [frontend/src/api/endpoints.ts:1-59](), [frontend/src/api/services/conversationService.ts:1-59](), [frontend/src/api/services/userService.ts:1-89]()

## Authentication Flow

DocsGPT supports different authentication mechanisms through a flexible auth system:

```mermaid
flowchart TD
    AppInit["Application Initialization"] --> checkAuth["Check Auth Type"]
    
    checkAuth --> |"session_jwt"| sessionAuth["Auto-generate token"]
    checkAuth --> |"simple_jwt"| simpleAuth["Prompt for token"]
    checkAuth --> |"none"| noAuth["Local mode"]
    
    sessionAuth --> storeToken["Store token in localStorage"]
    simpleAuth --> JWTModal["Show JWT Modal"]
    JWTModal --> |"User enters token"| validateToken["Validate token"]
    validateToken --> storeToken
    
    storeToken --> dispatchToken["Update Redux store"]
    dispatchToken --> authenticatedState["Application in authenticated state"]
    
    noAuth --> authenticatedState
```

The authentication logic is implemented in the `useTokenAuth` hook, which handles token generation, storage, and validation.

Sources: [frontend/src/hooks/useTokenAuth.ts:1-55](), [frontend/src/modals/JWTModal.tsx:1-47](), [application/auth.py:1-28]()

## Conversation Implementation

The conversation feature is the core of DocsGPT, allowing users to interact with AI through a chat interface.

```mermaid
flowchart TD
    ConversationComponent["Conversation.tsx"] --> ConversationMessages["ConversationMessages.tsx"]
    ConversationComponent --> MessageInput["MessageInput.tsx"]
    
    MessageInput --> |"User types message"| handleSubmit
    handleSubmit --> |"Dispatch"| addQuery["addQuery action"]
    addQuery --> |"Updates"| reduxState["Redux State"]
    handleSubmit --> |"Dispatch"| fetchAnswer["fetchAnswer thunk"]
    
    fetchAnswer --> |"API streaming enabled?"| streamingYes["Create streaming request"]
    fetchAnswer --> |"API streaming disabled?"| streamingNo["Create normal request"]
    
    streamingYes --> streamHandler["Process stream chunks"]
    streamHandler --> |"For each chunk"| updateStreamingQuery["updateStreamingQuery action"]
    updateStreamingQuery --> reduxState
    
    streamingNo --> responseHandler["Process complete response"]
    responseHandler --> updateQuery["updateQuery action"]
    updateQuery --> reduxState
    
    reduxState --> |"Triggers re-render"| ConversationMessages
    ConversationMessages --> |"Renders"| ConversationBubble["ConversationBubble (for each message)"]
```

The conversation implementation supports both streaming and non-streaming modes, with real-time updates as the AI generates responses.

Sources: [frontend/src/conversation/conversationHandlers.ts:6-187](), [frontend/src/conversation/ConversationMessages.tsx:29-184](), [frontend/src/components/MessageInput.tsx:50-735]()

## State Models and Types

DocsGPT uses TypeScript interfaces to define the structure of its state and data models, ensuring type safety throughout the application.

**Core Type Definitions**

```mermaid
classDiagram
    class ConversationState {
        +Query[] queries
        +Status status
        +string conversationId
    }
    
    class Query {
        +string prompt
        +string response
        +FEEDBACK feedback
        +string thought
        +SourceReference[] sources
        +ToolCallsType[] tool_calls
        +string error
        +Attachment[] attachments
        +boolean structured
        +object schema
    }
    
    class Attachment {
        +string id
        +string fileName
        +string status
        +number progress
        +string taskId
        +number token_count
    }
    
    class ToolCallsType {
        +string call_id
        +string tool_name
        +string action_name
        +object arguments
        +string status
        +object result
        +string error
    }
    
    class PreferenceState {
        +string apiKey
        +Doc selectedDocs
        +Doc[] sourceDocs
        +string token
        +Agent selectedAgent
        +Agent[] agents
        +Conversation[] conversations
        +PromptInfo prompt
        +string chunks
    }
    
    class Agent {
        +string id
        +string name
        +string description
        +string image
        +boolean pinned
        +string shared_token
    }
    
    ConversationState "1" --> "*" Query
    Query "1" --> "*" Attachment
    Query "1" --> "*" ToolCallsType
    PreferenceState "1" --> "0..1" Agent
```

**Key Type Definitions**

| Type | File | Description |
|------|------|-------------|
| `Query` | [frontend/src/conversation/conversationModels.ts:40-53]() | Single question-answer pair with metadata |
| `MESSAGE_TYPE` | [frontend/src/conversation/conversationModels.ts:3]() | `'QUESTION'` \| `'ANSWER'` \| `'ERROR'` |
| `Status` | [frontend/src/conversation/conversationModels.ts:4]() | `'idle'` \| `'loading'` \| `'failed'` |
| `FEEDBACK` | [frontend/src/conversation/conversationModels.ts:5]() | `'LIKE'` \| `'DISLIKE'` \| `null` |
| `Attachment` | [frontend/src/conversation/conversationModels.ts:12-19]() | File upload metadata with progress tracking |
| `ToolCallsType` | [frontend/src/conversation/types.ts]() (inferred) | Tool execution details with arguments and results |
| `Agent` | [frontend/src/agents/types.ts]() (inferred) | Agent configuration with name, image, and settings |

Sources: [frontend/src/conversation/conversationModels.ts:1-69](), [frontend/src/conversation/ConversationBubble.tsx:41]()

## Custom Hooks

DocsGPT implements several custom hooks to encapsulate reusable logic and manage cross-cutting concerns.

**Custom Hooks Overview**

| Hook | File | Purpose | Return Value |
|------|------|---------|--------------|
| `useDarkTheme` | [frontend/src/hooks/index.ts:68-114]() | Manages theme state with system preference detection | `[isDarkTheme, toggleTheme, componentMounted]` |
| `useMediaQuery` | [frontend/src/hooks/index.ts:36-66]() | Detects device type (mobile/tablet/desktop) | `{ isMobile, isTablet, isDesktop }` |
| `useOutsideAlerter` | [frontend/src/hooks/index.ts:3-34]() | Detects clicks outside a ref element | `void` (calls handler on outside click) |
| `useTokenAuth` | [frontend/src/hooks/useTokenAuth.ts]() (inferred) | Manages JWT authentication flow | `{ showTokenModal, handleTokenSubmit, isAuthLoading }` |
| `useDefaultDocument` | [frontend/src/hooks/useDefaultDocument.ts]() (inferred) | Sets default document on mount | `void` |
| `useLoaderState` | [frontend/src/hooks/index.ts:116-134]() | Manages loading state with delay | `[state, setLoaderState]` |

**Hook Usage Example: useDarkTheme**

```typescript
// From hooks/index.ts:68-114
export function useDarkTheme() {
  const getInitialTheme = () => {
    const storedTheme = localStorage.getItem('selectedTheme');
    if (storedTheme === 'Dark' || storedTheme === 'Light') {
      return storedTheme === 'Dark';
    }
    return getSystemThemePreference();
  };

  const [isDarkTheme, setIsDarkTheme] = useState<boolean>(getInitialTheme());
  const [componentMounted, setComponentMounted] = useState(false);

  useEffect(() => {
    localStorage.setItem('selectedTheme', isDarkTheme ? 'Dark' : 'Light');
    if (isDarkTheme) {
      document.body?.classList.add('dark');
    } else {
      document.body?.classList.remove('dark');
    }
    setComponentMounted(true);
  }, [isDarkTheme]);

  const toggleTheme = () => setIsDarkTheme(!isDarkTheme);
  return [isDarkTheme, toggleTheme, componentMounted] as const;
}
```

**Hook Usage Example: useMediaQuery**

```typescript
// Usage in Navigation.tsx
const { isMobile, isTablet } = useMediaQuery();

// Conditionally close navigation on mobile
useEffect(() => {
  if ((isMobile || isTablet) && navOpen) {
    setNavOpen(false);
  }
}, [isMobile, isTablet]);
```

Sources: [frontend/src/hooks/index.ts:3-134](), [frontend/src/Navigation.tsx:76-105]()

## Responsive Design

The frontend implements a responsive design approach using Tailwind CSS utility classes and custom hooks for device detection:

```mermaid
flowchart TD
    useMediaQuery["useMediaQuery hook"] --> |"provides"| isMobile["isMobile state"]
    useMediaQuery --> |"provides"| isDesktop["isDesktop state"]
    
    isMobile --> |"conditions"| conditionalClasses["Conditional CSS classes"]
    isMobile --> |"controls"| navigationState["Navigation sidebar state"]
    
    App["App.tsx"] --> |"uses"| MainLayout["MainLayout"]
    MainLayout --> |"conditional width"| contentArea["Content area styling"]
    MainLayout --> |"conditional display"| Navigation["Navigation component"]
    
    useMediaQuery --> |"on resize"| updateMediaQueries["Re-evaluate media queries"]
    updateMediaQueries --> isMobile
```

The responsive design ensures that the application works well on both desktop and mobile devices, with appropriate layout changes.

Sources: [frontend/src/hooks/index.ts:36-66](), [frontend/src/App.tsx:30-47](), [frontend/src/Navigation.tsx:201-203]()

## Internationalization (i18n)

DocsGPT supports multiple languages through the i18next library with automatic language detection.

**i18n System Architecture**

```mermaid
graph TD
    i18nInit["i18n initialization\nfrontend/src/locale/i18n.ts"] --> LanguageDetector["i18next-browser-languagedetector"]
    i18nInit --> TranslationFiles["Translation JSON files\nfrontend/src/locale/*"]
    
    Component["React Component"] --> useTranslation["useTranslation() hook"]
    useTranslation --> tFunction["t() function"]
    
    tFunction --> |"key lookup"| TranslationFiles
    TranslationFiles --> |"translated text"| tFunction
    tFunction --> |"renders"| UI["UI Text"]
    
    LanguageSettings["Language Settings"] --> changeLanguage["i18next.changeLanguage()"]
    changeLanguage --> |"updates"| i18nInit
    i18nInit --> |"re-renders"| Component
```

**Supported Languages**

DocsGPT includes translations for multiple languages. The translation system is used throughout the application:

```typescript
// Usage example from ConversationBubble.tsx
import { useTranslation } from 'react-i18next';

function ConversationBubble() {
  const { t } = useTranslation();
  
  return (
    <p>{t('conversation.sources.title')}</p>
    // Outputs translated text like "Sources" or "Fuentes" based on current language
  );
}
```

Translation keys are accessed using dot notation (e.g., `'conversation.answer'`, `'newChat'`, `'settings.label'`) and the system automatically falls back to English if a translation is missing.

Sources: [frontend/src/locale/i18n.ts]() (inferred from imports), [frontend/src/conversation/ConversationBubble.tsx:84](), [frontend/package.json:26-27]()

## Conclusion

DocsGPT's frontend architecture is designed to be modular, maintainable, and responsive. The combination of React, Redux, and TypeScript provides a solid foundation for the application, with clear separation of concerns between components, state management, and API interactions.

Key strengths of the architecture include:

1. Well-structured component hierarchy
2. Strong typing with TypeScript interfaces
3. Centralized state management with Redux
4. Flexible authentication system
5. Support for streaming responses
6. Responsive design for different devices
7. Internationalization support

This architecture allows DocsGPT to provide a smooth, interactive experience for users while maintaining code quality and developer experience.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/worker.py](application/worker.py)
- [application/wsgi.py](application/wsgi.py)

</details>



This document details the Flask-based backend API server architecture of DocsGPT, including application initialization, blueprint organization, authentication middleware, and WSGI server configuration. The backend provides a RESTful API that handles HTTP requests from the frontend and coordinates with background workers, databases, and external services.

For information about the frontend architecture, see [Frontend Architecture](#2.1). For details about background task processing, see [Background Processing System](#2.3). For database and vector store information, see [Data Storage and Databases](#2.4).

## Overview

The DocsGPT backend is a Flask application served by Gunicorn WSGI server. It exposes multiple API blueprints for different functional areas (user management, conversation handling, internal operations, and connector integrations). The application uses `flask-restx` for API documentation and namespace organization.

### Backend Architecture Diagram

```mermaid
graph TB
    subgraph "WSGI Layer"
        Gunicorn["Gunicorn WSGI Server<br/>Port 7091<br/>--timeout 120"]
    end
    
    subgraph "Flask Application"
        FlaskApp["Flask App<br/>application.app"]
        AuthMiddleware["Authentication Middleware<br/>@app.before_request"]
        CORSMiddleware["CORS Middleware<br/>@app.after_request"]
    end
    
    subgraph "API Blueprints"
        UserBP["user Blueprint<br/>/api/user/*"]
        AnswerBP["answer Blueprint<br/>/api/answer"]
        InternalBP["internal Blueprint<br/>/api/upload_index<br/>/api/download"]
        ConnectorBP["connector Blueprint<br/>/api/connectors/*"]
    end
    
    subgraph "flask-restx API Namespaces"
        AgentsNS["agents_ns<br/>/api/agents"]
        AnalyticsNS["analytics_ns<br/>/api/analytics"]
        ConversationsNS["conversations_ns<br/>/api/conversations"]
        PromptsNS["prompts_ns<br/>/api/prompts"]
        SourcesNS["sources_ns<br/>/api/sources"]
        ToolsNS["tools_ns<br/>/api/tools"]
        SharingNS["sharing_ns<br/>/api/shared"]
    end
    
    subgraph "External Dependencies"
        Redis["Redis<br/>Celery broker & cache"]
        MongoDB["MongoDB<br/>docsgpt database"]
        CeleryWorkers["Celery Workers<br/>Background tasks"]
    end
    
    Gunicorn --> FlaskApp
    FlaskApp --> AuthMiddleware
    AuthMiddleware --> CORSMiddleware
    
    FlaskApp --> UserBP
    FlaskApp --> AnswerBP
    FlaskApp --> InternalBP
    FlaskApp --> ConnectorBP
    
    UserBP --> AgentsNS
    UserBP --> AnalyticsNS
    UserBP --> ConversationsNS
    UserBP --> PromptsNS
    UserBP --> SourcesNS
    UserBP --> ToolsNS
    UserBP --> SharingNS
    
    FlaskApp --> Redis
    FlaskApp --> MongoDB
    FlaskApp --> CeleryWorkers
```

Sources: [application/app.py:1-116](), [application/wsgi.py:1-6](), [application/api/user/routes.py:1-49](), [application/Dockerfile:86-87]()
</thinking>

## Flask Application Initialization

The Flask application is initialized in `application/app.py` and configured with essential settings for Celery, MongoDB, and file uploads.

### Application Setup Flow

```mermaid
sequenceDiagram
    participant Docker
    participant Gunicorn
    participant WSGI as "wsgi.py"
    participant App as "app.py"
    participant Blueprints
    participant API as "flask-restx API"
    participant Config as "settings.py"
    
    Docker->>Gunicorn: Start server
    Gunicorn->>WSGI: Import app
    WSGI->>App: Initialize Flask app
    
    App->>Config: Load environment variables
    Config->>App: Return Settings instance
    
    App->>App: Create Flask(__name__)
    App->>Blueprints: Register user blueprint
    App->>Blueprints: Register answer blueprint
    App->>Blueprints: Register internal blueprint
    App->>Blueprints: Register connector blueprint
    
    App->>App: Configure app settings<br/>UPLOAD_FOLDER, CELERY_BROKER_URL, etc.
    
    App->>API: api.init_app(app)
    API->>API: Register all namespaces
    
    App->>App: Setup JWT secret key
    
    Gunicorn->>App: Start serving requests
```

Sources: [application/app.py:1-116](), [application/wsgi.py:1-6](), [application/core/settings.py:1-138]()

### Key Configuration

The application is configured through the `Settings` class which loads from environment variables or a `.env` file:

| Configuration Key | Purpose | Default |
|------------------|---------|---------|
| `FLASK_DEBUG_MODE` | Enable debug mode | `False` |
| `UPLOAD_FOLDER` | Directory for uploaded files | `"inputs"` |
| `CELERY_BROKER_URL` | Redis URL for Celery message broker | `"redis://localhost:6379/0"` |
| `CELERY_RESULT_BACKEND` | Redis URL for Celery results | `"redis://localhost:6379/1"` |
| `MONGO_URI` | MongoDB connection string | `"mongodb://localhost:27017/docsgpt"` |
| `AUTH_TYPE` | Authentication mode | `None` (also supports `"simple_jwt"`, `"session_jwt"`) |
| `API_URL` | Backend URL for workers | `"http://localhost:7091"` |

Sources: [application/app.py:35-40](), [application/core/settings.py:12-138]()

## Blueprint Architecture

The Flask application is organized into four primary blueprints, each handling a distinct functional area:

### Blueprint Organization

```mermaid
graph TB
    subgraph "Flask App"
        App["app = Flask(__name__)"]
    end
    
    subgraph "user Blueprint"
        UserBP["user = Blueprint('user', __name__)"]
        UserBP --> AgentsNS["agents_ns<br/>/api/agents<br/>CRUD for agents"]
        UserBP --> AgentsSharingNS["agents_sharing_ns<br/>/api/share_agent<br/>/api/adopt_agent"]
        UserBP --> AgentsWebhooksNS["agents_webhooks_ns<br/>/api/agents/webhook"]
        UserBP --> AnalyticsNS["analytics_ns<br/>/api/analytics"]
        UserBP --> AttachmentsNS["attachments_ns<br/>/api/user/store_attachment"]
        UserBP --> ConversationsNS["conversations_ns<br/>/api/conversations"]
        UserBP --> PromptsNS["prompts_ns<br/>/api/prompts"]
        UserBP --> SharingNS["sharing_ns<br/>/api/shared"]
        UserBP --> SourcesNS["sources_ns<br/>/api/sources"]
        UserBP --> SourcesChunksNS["sources_chunks_ns<br/>/api/sources/chunks"]
        UserBP --> SourcesUploadNS["sources_upload_ns<br/>/api/upload<br/>/api/remote"]
        UserBP --> ToolsNS["tools_ns<br/>/api/tools"]
        UserBP --> ToolsMCPNS["tools_mcp_ns<br/>/api/tools/mcp"]
    end
    
    subgraph "answer Blueprint"
        AnswerBP["answer = Blueprint('answer', __name__)"]
        AnswerBP --> AnswerRoute["/api/answer<br/>Question answering"]
        AnswerBP --> StreamRoute["/api/stream<br/>Streaming responses"]
    end
    
    subgraph "internal Blueprint"
        InternalBP["internal = Blueprint('internal', __name__)"]
        InternalBP --> UploadIndexRoute["/api/upload_index<br/>Store vector indexes"]
        InternalBP --> DownloadRoute["/api/download<br/>Download files"]
    end
    
    subgraph "connector Blueprint"
        ConnectorBP["connector = Blueprint('connector', __name__)"]
        ConnectorBP --> ConnectorRoutes["/api/connectors/*<br/>OAuth callbacks<br/>Google Drive, GitHub, etc."]
    end
    
    App --> UserBP
    App --> AnswerBP
    App --> InternalBP
    App --> ConnectorBP
```

Sources: [application/app.py:30-34](), [application/api/user/routes.py:1-49](), [application/api/answer/__init__.py](), [application/api/internal/routes.py:1-128](), [application/api/connector/routes.py]()

### flask-restx API Namespaces

The `user` blueprint uses `flask-restx` for API documentation and organization. Each namespace is registered through the `api` object:

| Namespace | Path | Purpose |
|-----------|------|---------|
| `agents_ns` | `/api/agents` | Agent CRUD operations |
| `agents_sharing_ns` | `/api/share_agent`, `/api/adopt_agent` | Agent sharing and adoption |
| `agents_webhooks_ns` | `/api/agents/webhook` | Webhook configuration for agents |
| `analytics_ns` | `/api/analytics` | Usage analytics and logs |
| `attachments_ns` | `/api/user/store_attachment` | File attachment handling |
| `conversations_ns` | `/api/conversations` | Conversation management |
| `prompts_ns` | `/api/prompts` | Prompt template management |
| `sharing_ns` | `/api/shared` | Shared conversation access |
| `sources_ns` | `/api/sources` | Document source management |
| `sources_chunks_ns` | `/api/sources/chunks` | Chunk-level operations |
| `sources_upload_ns` | `/api/upload`, `/api/remote` | Document upload endpoints |
| `tools_ns` | `/api/tools` | Tool management |
| `tools_mcp_ns` | `/api/tools/mcp` | MCP OAuth integration |

Sources: [application/api/user/routes.py:1-49]()

## Authentication Middleware

The backend supports three authentication modes configured via the `AUTH_TYPE` environment variable. Authentication is handled by the `@app.before_request` middleware that runs before every request.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant BeforeRequest as "@app.before_request<br/>authenticate_request()"
    participant HandleAuth as "handle_auth(request)"
    participant JWT as "JWT Verification"
    participant Endpoint as "API Endpoint"
    
    Client->>BeforeRequest: HTTP Request<br/>Authorization: Bearer <token>
    
    BeforeRequest->>BeforeRequest: Check if OPTIONS request
    
    alt Method is OPTIONS
        BeforeRequest->>Client: Return 200 (CORS preflight)
    else Normal request
        BeforeRequest->>HandleAuth: Pass request
        
        alt AUTH_TYPE is None
            HandleAuth->>BeforeRequest: decoded_token = None
        else AUTH_TYPE is "simple_jwt"
            HandleAuth->>JWT: Verify token with JWT_SECRET_KEY
            JWT->>HandleAuth: decoded_token = {"sub": "local"}
        else AUTH_TYPE is "session_jwt"
            HandleAuth->>JWT: Verify token with JWT_SECRET_KEY
            JWT->>HandleAuth: decoded_token = {"sub": "<user_id>"}
        end
        
        alt Token valid or no auth required
            BeforeRequest->>Endpoint: request.decoded_token = decoded_token
            Endpoint->>Client: Response
        else Token invalid
            BeforeRequest->>Client: 401 Unauthorized<br/>{"error": "..."}
        end
    end
```

Sources: [application/app.py:91-102](), [application/auth.py]()

### JWT Secret Key Management

The application generates and stores a JWT secret key on first startup if `AUTH_TYPE` is set to `"simple_jwt"` or `"session_jwt"`:

```mermaid
flowchart TD
    Start["Application Startup"]
    CheckAuthType{"AUTH_TYPE in<br/>('simple_jwt', 'session_jwt')"}
    CheckEnv{"JWT_SECRET_KEY<br/>in environment?"}
    CheckFile{"File .jwt_secret_key<br/>exists?"}
    ReadFile["Read secret from file"]
    GenerateKey["Generate new key<br/>os.urandom(32).hex()"]
    WriteFile["Write key to<br/>.jwt_secret_key"]
    SetSetting["settings.JWT_SECRET_KEY = key"]
    GenerateSimpleToken{"AUTH_TYPE ==<br/>'simple_jwt'?"}
    CreateToken["Create token<br/>jwt.encode({'sub': 'local'}, key)"]
    PrintToken["Print SIMPLE_JWT_TOKEN"]
    Continue["Continue application startup"]
    
    Start --> CheckAuthType
    CheckAuthType -->|No| Continue
    CheckAuthType -->|Yes| CheckEnv
    CheckEnv -->|Yes| SetSetting
    CheckEnv -->|No| CheckFile
    CheckFile -->|Yes| ReadFile
    CheckFile -->|No| GenerateKey
    GenerateKey --> WriteFile
    WriteFile --> SetSetting
    ReadFile --> SetSetting
    SetSetting --> GenerateSimpleToken
    GenerateSimpleToken -->|Yes| CreateToken
    GenerateSimpleToken -->|No| Continue
    CreateToken --> PrintToken
    PrintToken --> Continue
```

Sources: [application/app.py:44-60]()

### Token Generation Endpoints

The application provides endpoints for token generation:

| Endpoint | Method | Purpose | Availability |
|----------|--------|---------|--------------|
| `/api/config` | GET | Returns `auth_type` and `requires_auth` flags | Always |
| `/api/generate_token` | GET | Generates a new session JWT token | Only when `AUTH_TYPE="session_jwt"` |

Sources: [application/app.py:71-89]()

## Asynchronous Processing with Celery

DocsGPT uses Celery for handling resource-intensive tasks asynchronously, allowing the main API server to remain responsive.

### Celery Workers

The system defines several worker tasks for processing different types of document operations:

```mermaid
classDiagram
    class CeleryApp {
        +task(bind=True)
        +on_after_configure.connect()
    }
    
    class IngestTask {
        +ingest(directory, formats, name_job, filename, user)
    }
    
    class RemoteTask {
        +ingest_remote(source_data, job_name, user, loader)
    }
    
    class SyncTask {
        +schedule_syncs(frequency)
    }
    
    class AttachmentTask {
        +store_attachment(directory, saved_files, user)
    }
    
    CeleryApp --> IngestTask : registers
    CeleryApp --> RemoteTask : registers
    CeleryApp --> SyncTask : registers
    CeleryApp --> AttachmentTask : registers
```

Sources: [application/worker.py:1-397](), [application/api/user/tasks.py:1-45](), [application/celery_init.py]()

### Scheduled Tasks

The system also supports scheduled tasks for automatically syncing document sources at different intervals:

```mermaid
classDiagram
    class PeriodicTasks {
        +setup_periodic_tasks(sender)
    }
    
    class DailySync {
        +schedule_syncs("daily")
    }
    
    class WeeklySync {
        +schedule_syncs("weekly")
    }
    
    class MonthlySync {
        +schedule_syncs("monthly")
    }
    
    PeriodicTasks --> DailySync : schedules daily
    PeriodicTasks --> WeeklySync : schedules weekly
    PeriodicTasks --> MonthlySync : schedules monthly
```

Sources: [application/api/user/tasks.py:31-44](), [application/worker.py:292-314]()

## Document Processing Pipeline

DocsGPT implements a sophisticated document processing pipeline to ingest, chunk, embed, and store documents for later retrieval.

### Document Ingestion Flow

When a document is uploaded to the system, it goes through several processing steps:

```mermaid
flowchart TD
    subgraph "User Upload"
        UPLOAD["Upload Files API"]
        REMOTE_UPLOAD["Remote Source API"]
    end
    
    subgraph "Celery Tasks"
        INGEST_TASK["ingest_worker Task"]
        REMOTE_TASK["remote_worker Task"]
    end
    
    subgraph "Document Processing"
        DIR_READER["SimpleDirectoryReader"]
        CHUNKER["Chunker"]
        EMBEDDING["Embedding Pipeline"]
    end
    
    subgraph "Storage"
        VECTOR_STORE["Vector Store"]
        DB_SOURCES["MongoDB Sources Collection"]
    end
    
    UPLOAD --> INGEST_TASK
    REMOTE_UPLOAD --> REMOTE_TASK
    
    INGEST_TASK --> DIR_READER
    DIR_READER --> CHUNKER
    CHUNKER --> EMBEDDING
    
    REMOTE_TASK --> REMOTE_TASK_LOADER["RemoteCreator.create_loader()"]
    REMOTE_TASK_LOADER --> CHUNKER
    
    EMBEDDING --> VECTOR_STORE
    EMBEDDING --> DB_SOURCES
```

Sources: [application/worker.py:106-193](), [application/worker.py:195-261](), [application/parser/embedding_pipeline.py]()

### Document Chunking and Embedding

The chunking process splits documents into smaller segments for efficient retrieval:

```mermaid
sequenceDiagram
    participant App as "API/Worker"
    participant Reader as "SimpleDirectoryReader"
    participant Chunker as "Chunker"
    participant Embed as "embed_and_store_documents"
    participant VStore as "Vector Store"
    participant Mongo as "MongoDB Sources"
    
    App->>Reader: load_data()
    Reader->>App: raw_docs
    
    App->>Chunker: chunk(documents=raw_docs)
    Chunker->>App: chunked_docs
    
    App->>Embed: embed_and_store_documents(docs, path, id)
    Embed->>VStore: Create embeddings
    Embed->>VStore: Store vector embeddings
    
    App->>Mongo: Store metadata
```

Sources: [application/worker.py:106-193](), [application/parser/chunking.py](), [application/parser/embedding_pipeline.py]()

## Vector Stores

DocsGPT supports multiple vector store backends for flexibility in deployment scenarios.

### Vector Store Abstraction

All vector stores implement a common interface defined in `BaseVectorStore`:

```mermaid
classDiagram
    class BaseVectorStore {
        <<abstract>>
        +search(query, k, *args, **kwargs)
        +add_texts(texts, metadatas, ids, *args, **kwargs)
        +delete_index(*args, **kwargs)
        #_get_embeddings(embeddings_name, embeddings_key)
    }
    
    class FaissStore {
        +source_id: str
        +path: str
        +embeddings: Embeddings
        +docsearch: FAISS
        +search(*args, **kwargs)
        +add_texts(*args, **kwargs)
        +save_local(*args, **kwargs)
        +delete_index(*args, **kwargs)
    }
    
    class ElasticsearchStore {
        +source_id: str
        +embeddings_key: str
        +index_name: str
        +docsearch: Elasticsearch
        +search(*args, **kwargs)
        +add_texts(*args, **kwargs)
        +delete_index(*args, **kwargs)
    }
    
    class MongoDBVectorStore {
        +source_id: str
        +embeddings_key: str
        +collection: str
        +index_name: str
        +search(*args, **kwargs)
        +add_texts(*args, **kwargs)
        +delete_index(*args, **kwargs)
    }
    
    BaseVectorStore <|-- FaissStore
    BaseVectorStore <|-- ElasticsearchStore
    BaseVectorStore <|-- MongoDBVectorStore
```

Sources: [application/vectorstore/base.py:1-90](), [application/vectorstore/faiss.py:1-90](), [application/vectorstore/elasticsearch.py:1-213](), [application/vectorstore/mongodb.py:1-177]()

### Vector Store Factory

The system uses a factory pattern to create vector store instances based on configuration:

```mermaid
flowchart TD
    CONFIG["settings.VECTOR_STORE"]
    
    CREATOR["VectorCreator.create_vectorstore()"]
    
    FAISS["FaissStore"]
    ELASTIC["ElasticsearchStore"]
    MONGODB["MongoDBVectorStore"]
    QDRANT["QdrantStore"]
    
    CONFIG --> CREATOR
    CREATOR --> |"faiss"| FAISS
    CREATOR --> |"elasticsearch"| ELASTIC
    CREATOR --> |"mongodb"| MONGODB
    CREATOR --> |"qdrant"| QDRANT
```

Sources: [application/vectorstore/vector_creator.py](), [application/core/settings.py:32-34]()

## Retrieval System

The retrieval system is responsible for finding relevant document chunks based on user queries.

### RAG Implementation

The classic RAG implementation (`ClassicRAG`) performs these steps:

```mermaid
sequenceDiagram
    participant User
    participant RAG as "ClassicRAG"
    participant VS as "Vector Store"
    participant LLM as "LLM Provider"
    
    User->>RAG: search(query)
    
    alt Has chat history
        RAG->>LLM: Rephrase query with context
        LLM->>RAG: Rephrased query
    end
    
    RAG->>VS: search(query, k=chunks)
    VS->>RAG: relevant_docs
    
    RAG->>User: Return document chunks
```

Sources: [application/retriever/classic_rag.py:1-122]()

### Web Search Integration

In addition to document retrieval, DocsGPT supports web search retrieval:

```mermaid
flowchart TD
    subgraph "Retriever Types"
        CLASSIC["ClassicRAG"]
        DUCK["DuckDuckSearch"]
        BRAVE["BraveRetSearch"]
    end
    
    subgraph "Search APIs"
        DUCK_API["DuckDuckGoSearchAPIWrapper"]
        BRAVE_API["BraveSearch"]
    end
    
    DUCK --> DUCK_API
    BRAVE --> BRAVE_API
    
    RESULT["Search Results"]
    
    DUCK_API --> RESULT
    BRAVE_API --> RESULT
```

Sources: [application/retriever/duckduck_search.py:1-112](), [application/retriever/brave_search.py:1-113]()

## LLM Integration

DocsGPT uses an abstraction layer to support multiple LLM providers, making it adaptable to different deployment scenarios.

### LLM Provider Abstraction

The LLM integration is built on the `BaseLLM` abstract class:

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
        +supports_tools()
    }
    
    class OpenAILLM {
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class GoogleLLM {
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class AnthropicLLM {
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class LlamaCpp {
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- LlamaCpp
```

Sources: [application/llm/base.py:1-67](), [application/llm/llm_creator.py:1-36]()

### LLM Factory Pattern

The system uses a factory pattern to create LLM provider instances:

```mermaid
flowchart TD
    CONFIG["settings.LLM_NAME"]
    
    CREATOR["LLMCreator.create_llm()"]
    
    OPENAI["OpenAILLM"]
    AZURE["AzureOpenAILLM"]
    GOOGLE["GoogleLLM"]
    ANTHROPIC["AnthropicLLM"]
    LLAMA["LlamaCpp"]
    HF["HuggingFaceLLM"]
    
    CONFIG --> CREATOR
    CREATOR --> |"openai"| OPENAI
    CREATOR --> |"azure_openai"| AZURE
    CREATOR --> |"google"| GOOGLE
    CREATOR --> |"anthropic"| ANTHROPIC
    CREATOR --> |"llama.cpp"| LLAMA
    CREATOR --> |"huggingface"| HF
```

Sources: [application/llm/llm_creator.py:1-36](), [application/core/settings.py:14-17]()

## Data Storage

DocsGPT uses MongoDB as its primary database for storing metadata, conversation history, and other persistent data.

### MongoDB Collections

The system uses several MongoDB collections for different types of data:

| Collection Name | Purpose | Key Fields |
|-----------------|---------|------------|
| `sources` | Document metadata | `_id`, `name`, `user`, `type`, `tokens` |
| `conversations` | User conversation history | `user_id`, `messages`, `title`, `timestamp` |
| `token_usage` | LLM token usage tracking | `user_id`, `prompt_tokens`, `generated_tokens` |
| `attachments` | Uploaded file attachments | `user`, `path`, `content`, `token_count` |

Sources: [application/core/mongo_db.py:1-25](), [application/api/internal/routes.py:12-14](), [application/usage.py:7-9](), [application/worker.py:336-339]()

### MongoDB Singleton Pattern

MongoDB connections are managed through a singleton pattern to ensure efficient connection usage:

```mermaid
classDiagram
    class MongoDB {
        <<singleton>>
        -_client: MongoClient
        +get_client(): MongoClient
        +close_client()
    }
```

Sources: [application/core/mongo_db.py:1-25]()

## Configuration System

The backend is highly configurable through environment variables and defaults defined in `settings.py`.

### Key Configuration Settings

The most important configuration options include:

| Setting | Description | Default |
|---------|-------------|---------|
| `LLM_NAME` | Name of the LLM provider | `"docsgpt"` |
| `EMBEDDINGS_NAME` | Model used for embeddings | `"huggingface_sentence-transformers/all-mpnet-base-v2"` |
| `VECTOR_STORE` | Vector store backend | `"faiss"` |
| `CELERY_BROKER_URL` | Redis URL for Celery broker | `"redis://localhost:6379/0"` |
| `MONGO_URI` | MongoDB connection string | `"mongodb://localhost:27017/docsgpt"` |
| `AUTH_TYPE` | Authentication type | `None` |
| `RETRIEVERS_ENABLED` | Enabled retriever types | `["classic_rag", "duckduck_search"]` |

Sources: [application/core/settings.py:1-107]()

## Deployment Architecture

The DocsGPT backend is containerized using Docker for easy deployment in various environments.

### Docker Configuration

The Docker setup includes the following components:

```mermaid
flowchart TD
    subgraph "Docker Containers"
        FLASK["Flask API Container"]
        CELERY["Celery Worker Container"]
        REDIS["Redis Container"]
        MONGO["MongoDB Container"]
    end
    
    FLASK <--> REDIS
    FLASK <--> MONGO
    CELERY <--> REDIS
    CELERY <--> MONGO
```

Sources: [application/Dockerfile:1-87](), [docker-compose.yml]()

### Application Startup

The application is started using Gunicorn as the WSGI server:

```mermaid
flowchart LR
    DOCKER["Docker Entry"]
    GUNICORN["Gunicorn"]
    WSGI["application.wsgi:app"]
    FLASK["Flask Application"]
    
    DOCKER --> GUNICORN
    GUNICORN --> WSGI
    WSGI --> FLASK
```

Sources: [application/Dockerfile:86-87](), [application/wsgi.py:1-6]()

## Conclusion

The DocsGPT backend architecture provides a flexible and scalable foundation for document-based AI interactions. Its modular design allows for easy extension with new vector stores, LLM providers, and retrieval methods. The combination of Flask, Celery, MongoDB, and various vector stores creates a robust system capable of handling a wide range of document types and query patterns.

For more details about the RAG system specifically, see [RAG (Retrieval-Augmented Generation) System](#2.3).

---

# Page: Background Processing System

# Background Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/worker.py](application/worker.py)
- [application/wsgi.py](application/wsgi.py)

</details>



## Purpose and Scope

This document describes the asynchronous background processing system in DocsGPT, which is built on Celery with Redis as the message broker and result backend. The system handles computationally expensive operations including document ingestion, embedding generation, incremental re-ingestion, scheduled synchronization, attachment processing, and agent webhook execution.

For information about document ingestion workflows, see [Document Upload and Ingestion](#3.4.1). For details on how agents interact with the background system via webhooks, see [Agent Management System](#3.3). For API endpoints that trigger tasks, see [User API Endpoints](#6.1).

## Architecture Overview

The background processing system operates independently from the Flask application, using Celery workers to process tasks asynchronously. The architecture consists of three primary Redis databases, a Celery worker pool, a Celery Beat scheduler for periodic tasks, and worker functions that perform the actual processing.

```mermaid
graph TB
    subgraph "Flask Application"
        APIEndpoints["API Endpoints<br/>/api/upload<br/>/api/remote<br/>/api/connectors/*"]
        TaskTrigger["Task Submission<br/>task.apply_async()"]
    end
    
    subgraph "Redis Instances"
        RedisBroker["Redis Database 0<br/>CELERY_BROKER_URL<br/>Message Queue"]
        RedisResults["Redis Database 1<br/>CELERY_RESULT_BACKEND<br/>Task Results"]
        RedisCache["Redis Database 2<br/>CACHE_REDIS_URL<br/>LLM Cache"]
    end
    
    subgraph "Celery Beat Scheduler"
        BeatScheduler["celery.on_after_configure<br/>Periodic Tasks"]
        DailySync["schedule_syncs('daily')<br/>Every 1 day"]
        WeeklySync["schedule_syncs('weekly')<br/>Every 7 days"]
        MonthlySync["schedule_syncs('monthly')<br/>Every 30 days"]
    end
    
    subgraph "Celery Workers"
        WorkerPool["Celery Worker Pool<br/>application.worker"]
        IngestTask["ingest()<br/>Local file processing"]
        IngestRemoteTask["ingest_remote()<br/>Web crawling, URLs"]
        ReingestTask["reingest_source_task()<br/>Incremental updates"]
        SyncTask["schedule_syncs()<br/>Sync scheduler"]
        AttachmentTask["store_attachment()<br/>Chat attachments"]
        WebhookTask["process_agent_webhook()<br/>Agent webhooks"]
        ConnectorTask["ingest_connector_task()<br/>Cloud connectors"]
    end
    
    subgraph "Worker Functions"
        IngestWorker["ingest_worker()<br/>Document parsing & chunking"]
        RemoteWorker["remote_worker()<br/>Remote source fetching"]
        ReingestWorker["reingest_source_worker()<br/>Delta detection"]
        SyncWorker["sync_worker()<br/>Frequency filtering"]
        AttachmentWorker["attachment_worker()<br/>Content extraction"]
        AgentWebhookWorker["agent_webhook_worker()<br/>Agent execution"]
        ConnectorWorker["ingest_connector()<br/>OAuth download"]
    end
    
    subgraph "External Systems"
        MongoDB[("MongoDB<br/>sources collection<br/>attachments collection<br/>agents collection")]
        VectorStore[("Vector Store<br/>FAISS/Elasticsearch/etc.")]
        Storage[("Storage<br/>Local/S3<br/>StorageCreator")]
    end
    
    APIEndpoints --> TaskTrigger
    TaskTrigger --> RedisBroker
    
    BeatScheduler --> DailySync
    BeatScheduler --> WeeklySync
    BeatScheduler --> MonthlySync
    DailySync --> RedisBroker
    WeeklySync --> RedisBroker
    MonthlySync --> RedisBroker
    
    RedisBroker --> WorkerPool
    WorkerPool --> IngestTask
    WorkerPool --> IngestRemoteTask
    WorkerPool --> ReingestTask
    WorkerPool --> SyncTask
    WorkerPool --> AttachmentTask
    WorkerPool --> WebhookTask
    WorkerPool --> ConnectorTask
    
    IngestTask --> IngestWorker
    IngestRemoteTask --> RemoteWorker
    ReingestTask --> ReingestWorker
    SyncTask --> SyncWorker
    AttachmentTask --> AttachmentWorker
    WebhookTask --> AgentWebhookWorker
    ConnectorTask --> ConnectorWorker
    
    IngestTask --> RedisResults
    IngestRemoteTask --> RedisResults
    ReingestTask --> RedisResults
    
    IngestWorker --> MongoDB
    IngestWorker --> VectorStore
    IngestWorker --> Storage
    RemoteWorker --> MongoDB
    RemoteWorker --> VectorStore
    ReingestWorker --> MongoDB
    ReingestWorker --> VectorStore
    AttachmentWorker --> MongoDB
    AttachmentWorker --> Storage
    AgentWebhookWorker --> MongoDB
    AgentWebhookWorker --> VectorStore
    ConnectorWorker --> MongoDB
    ConnectorWorker --> VectorStore
    ConnectorWorker --> Storage
```

**Sources:** [application/celery_init.py](), [application/api/user/tasks.py:1-113](), [application/core/settings.py:19-21](), [application/worker.py:1-1390]()

## Celery Configuration

### Initialization

Celery is initialized in the Flask application context and configured to use Redis for both the message broker and result backend. The configuration is loaded from environment variables via the `Settings` class.

[application/celery_init.py]() instantiates the Celery application:

```python
celery = Celery(__name__)
```

[application/app.py:35-41]() configures Celery with Flask application settings:

```python
app.config.update(
    CELERY_BROKER_URL=settings.CELERY_BROKER_URL,
    CELERY_RESULT_BACKEND=settings.CELERY_RESULT_BACKEND,
    MONGO_URI=settings.MONGO_URI,
)
celery.config_from_object("application.celeryconfig")
```

### Redis Database Allocation

The system uses three separate Redis databases to isolate different concerns:

| Database | Environment Variable | Purpose | Default Value |
|----------|---------------------|---------|---------------|
| Database 0 | `CELERY_BROKER_URL` | Message queue for task distribution | `redis://localhost:6379/0` |
| Database 1 | `CELERY_RESULT_BACKEND` | Storage for task results and status | `redis://localhost:6379/1` |
| Database 2 | `CACHE_REDIS_URL` | LLM response caching | `redis://localhost:6379/2` |

**Sources:** [application/core/settings.py:19-21](), [application/core/settings.py:62]()

### Celery Configuration Settings

The Celery configuration file defines task execution settings, serialization formats, and result expiration:

[application/celeryconfig.py]() (assumed to exist based on [application/app.py:41]())

**Sources:** [application/app.py:35-41]()

## Task Definitions

Tasks are defined in [application/api/user/tasks.py]() as decorated functions that delegate to worker functions. Each task is bound to `self` to enable state updates during execution.

### Task Registration Table

| Task Name | Function | Worker Function | Purpose |
|-----------|----------|-----------------|---------|
| `ingest` | [tasks.py:15-18]() | `ingest_worker()` | Process local file uploads |
| `ingest_remote` | [tasks.py:21-24]() | `remote_worker()` | Process remote sources (web, URLs) |
| `reingest_source_task` | [tasks.py:27-32]() | `reingest_source_worker()` | Incremental re-ingestion with delta detection |
| `schedule_syncs` | [tasks.py:35-38]() | `sync_worker()` | Execute scheduled synchronization tasks |
| `store_attachment` | [tasks.py:41-44]() | `attachment_worker()` | Process chat attachments without vectorization |
| `process_agent_webhook` | [tasks.py:47-50]() | `agent_webhook_worker()` | Execute agent logic via webhook |
| `ingest_connector_task` | [tasks.py:53-84]() | `ingest_connector()` | Process cloud connector sources (Google Drive, etc.) |
| `mcp_oauth_task` | [tasks.py:103-106]() | `mcp_oauth()` | Handle MCP OAuth flow |
| `mcp_oauth_status_task` | [tasks.py:109-112]() | `mcp_oauth_status()` | Check MCP OAuth status |

**Sources:** [application/api/user/tasks.py:1-113]()

### Task Invocation Pattern

Tasks are invoked using Celery's `apply_async()` method, which returns an `AsyncResult` object containing a task ID. API endpoints can then poll for task status using this ID.

Example invocation pattern (typical in API routes):

```python
task = ingest.apply_async(args=[directory, formats, job_name, user, file_path, filename])
task_id = task.id
```

**Sources:** [application/api/user/tasks.py:15-18]()

## Worker Functions

Worker functions contain the actual processing logic. They are defined in [application/worker.py]() and imported by task definitions.

### Local File Ingestion Worker

```mermaid
graph LR
    Start["ingest_worker()"]
    Storage["StorageCreator.get_storage()"]
    Download["Download from storage<br/>to temp directory"]
    Extract["Extract zip files<br/>extract_zip_recursive()"]
    Read["SimpleDirectoryReader<br/>Load documents"]
    Chunk["Chunker.chunk()<br/>classic_chunk strategy<br/>MIN_TOKENS=150<br/>MAX_TOKENS=1250"]
    Embed["embed_and_store_documents()<br/>Generate embeddings"]
    Count["count_tokens_docs()<br/>Calculate token count"]
    Upload["upload_index()<br/>POST /api/upload_index"]
    MongoDB["Update sources collection<br/>Store metadata & directory_structure"]
    
    Start --> Storage
    Storage --> Download
    Download --> Extract
    Extract --> Read
    Read --> Chunk
    Chunk --> Embed
    Embed --> Count
    Count --> Upload
    Upload --> MongoDB
```

The `ingest_worker()` function processes local files through the following stages:

1. **Storage Retrieval**: Uses `StorageCreator.get_storage()` to get either local or S3 storage adapter
2. **File Download**: Downloads files from storage to a temporary directory, preserving directory structure
3. **Zip Extraction**: Recursively extracts nested zip files up to `RECURSION_DEPTH=2`
4. **Document Loading**: Uses `SimpleDirectoryReader` to load and parse documents
5. **Chunking**: Splits documents using `Chunker` with token-based chunking (150-1250 tokens per chunk)
6. **Embedding**: Generates embeddings and stores in vector store via `embed_and_store_documents()`
7. **Token Counting**: Calculates total token count for cost estimation
8. **Index Upload**: POSTs index files and metadata to `/api/upload_index`
9. **MongoDB Update**: Updates `sources` collection with metadata and directory structure

**State Updates**: The function calls `self.update_state(state="PROGRESS", meta={"current": percentage})` at key milestones to enable progress tracking.

**Sources:** [application/worker.py:218-361]()

### Remote Source Ingestion Worker

The `remote_worker()` function handles web crawling, URL scraping, and other remote sources:

1. **Loader Initialization**: Creates appropriate loader using `RemoteCreator.create_loader(loader)`
2. **Data Fetching**: Calls `remote_loader.load_data(source_data)` to retrieve raw documents
3. **Chunking**: Processes documents through the same chunking pipeline
4. **Operation Mode**: Supports both `upload` (new source) and `sync` (update existing) modes
5. **Metadata Storage**: Stores `remote_data` and `sync_frequency` for scheduled re-ingestion

**Sources:** [application/worker.py:680-750]()

### Incremental Re-ingestion Worker

```mermaid
graph TB
    Start["reingest_source_worker()"]
    Fetch["Fetch source from MongoDB<br/>sources_collection.find_one()"]
    Download["Download all files to temp_dir<br/>Preserve directory structure"]
    Scan["SimpleDirectoryReader<br/>Build new directory_structure"]
    Compare["Compare directory structures<br/>_flatten_directory_structure()"]
    Delta["Calculate delta:<br/>added_files = new - old<br/>removed_files = old - new"]
    
    DeleteChunks["Delete chunks from removed files<br/>vector_store.delete_chunk()"]
    AddChunks["Add chunks from new files<br/>SimpleDirectoryReader(input_files)<br/>Chunker.chunk()<br/>vector_store.add_chunk()"]
    UpdateDB["Update MongoDB:<br/>directory_structure<br/>tokens<br/>date"]
    
    Start --> Fetch
    Fetch --> Download
    Download --> Scan
    Scan --> Compare
    Compare --> Delta
    Delta --> DeleteChunks
    Delta --> AddChunks
    DeleteChunks --> UpdateDB
    AddChunks --> UpdateDB
```

The `reingest_source_worker()` implements smart incremental updates:

1. **Directory Structure Comparison**: Flattens old and new directory structures to identify changes
2. **Delta Detection**: Computes `added_files = new_files - old_files` and `removed_files = old_files - new_files`
3. **Chunk Deletion**: Iterates through vector store chunks and deletes those matching removed file paths
4. **Selective Addition**: Only processes new files through the ingestion pipeline
5. **Token Count Update**: Recalculates token counts only for added files
6. **Structure Update**: Stores updated `directory_structure` with timestamp

This approach minimizes reprocessing and avoids regenerating embeddings for unchanged content.

**Sources:** [application/worker.py:363-677]()

### Attachment Processing Worker

The `attachment_worker()` handles chat attachments differently from document sources:

1. **No Vectorization**: Extracts text content but does not generate embeddings
2. **Token Limit**: Truncates content to 100,000 tokens (approximately 250,000 characters)
3. **Storage Location**: Stores in `attachments` collection instead of `sources`
4. **Content Extraction**: Uses `SimpleDirectoryReader` to extract text from files
5. **Metadata Preservation**: Stores filename, path, mime type, and custom metadata

**Sources:** [application/worker.py:807-884]()

### Agent Webhook Worker

The `agent_webhook_worker()` executes agent logic in response to webhook triggers:

1. **Agent Retrieval**: Fetches agent configuration from `agents` collection
2. **Agent Initialization**: Creates agent using `AgentCreator.create_agent()`
3. **Retriever Setup**: Configures retriever with agent's source binding
4. **Execution**: Calls `agent.gen(query=input_data, retriever=retriever)`
5. **Response Streaming**: Collects answer, sources, tool_calls, and thought from generator
6. **Result Return**: Returns structured result for webhook response

**Sources:** [application/worker.py:887-924]()

### Sync Scheduler Worker

The `sync_worker()` orchestrates periodic synchronization:

1. **Frequency Filtering**: Queries `sources` collection for matching `sync_frequency`
2. **Batch Processing**: Iterates through all matching sources
3. **Sync Invocation**: Calls `sync()` which delegates to `remote_worker()` in sync mode
4. **Statistics Tracking**: Maintains counters for total, success, and failure counts

**Sources:** [application/worker.py:783-804]()

### Cloud Connector Ingestion Worker

The `ingest_connector()` function handles OAuth-authenticated cloud sources:

1. **Connector Initialization**: Creates connector using `ConnectorCreator.create_connector()`
2. **OAuth Authentication**: Uses `session_token` for authenticated access
3. **File/Folder Download**: Downloads specified files or recursively downloads folders
4. **Operation Modes**: Supports both `upload` (initial) and `sync` (incremental) operations
5. **Sync Frequency**: Stores `sync_frequency` for scheduled re-synchronization

**Sources:** [application/worker.py:927-1055]()

## Periodic Tasks with Celery Beat

Celery Beat is configured to automatically execute scheduled synchronization tasks. The schedule is set up using the `celery.on_after_configure` signal:

```mermaid
graph LR
    BeatScheduler["Celery Beat Scheduler"]
    DailyTask["schedule_syncs.s('daily')<br/>timedelta(days=1)"]
    WeeklyTask["schedule_syncs.s('weekly')<br/>timedelta(weeks=1)"]
    MonthlyTask["schedule_syncs.s('monthly')<br/>timedelta(days=30)"]
    
    SyncWorker["sync_worker(frequency)"]
    Query["Filter sources by<br/>sync_frequency == frequency"]
    Execute["Call sync() for each source"]
    
    BeatScheduler --> DailyTask
    BeatScheduler --> WeeklyTask
    BeatScheduler --> MonthlyTask
    
    DailyTask --> SyncWorker
    WeeklyTask --> SyncWorker
    MonthlyTask --> SyncWorker
    
    SyncWorker --> Query
    Query --> Execute
```

The periodic task configuration is defined in [application/api/user/tasks.py:87-100]():

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        timedelta(days=1),
        schedule_syncs.s("daily"),
    )
    sender.add_periodic_task(
        timedelta(weeks=1),
        schedule_syncs.s("weekly"),
    )
    sender.add_periodic_task(
        timedelta(days=30),
        schedule_syncs.s("monthly"),
    )
```

Each periodic task calls `schedule_syncs` with a frequency parameter. The `sync_worker()` then queries MongoDB for all sources matching that frequency and initiates sync operations.

**Sources:** [application/api/user/tasks.py:87-100](), [application/worker.py:783-804]()

## Task State Updates and Progress Tracking

Workers update their state during execution to enable real-time progress tracking via the `/api/task_status` endpoint (documented in [API Reference](#6)).

### State Update Pattern

Tasks call `self.update_state()` at key milestones:

```python
self.update_state(state="PROGRESS", meta={"current": 10, "status": "Initializing"})
# ... processing ...
self.update_state(state="PROGRESS", meta={"current": 50, "status": "Processing files"})
# ... more processing ...
self.update_state(state="PROGRESS", meta={"current": 100, "status": "Complete"})
```

### Progress Percentage Milestones

Different workers use different progress checkpoints based on their processing stages:

| Worker | Progress % | Stage |
|--------|------------|-------|
| `ingest_worker` | 1% | Started |
| `ingest_worker` | 100% | Embeddings complete |
| `reingest_source_worker` | 10% | Initializing scan |
| `reingest_source_worker` | 20% | Scanning current files |
| `reingest_source_worker` | 40% | Processing file changes |
| `reingest_source_worker` | 100% | Re-ingestion completed |
| `attachment_worker` | 10% | Started |
| `attachment_worker` | 30% | Processing content |
| `attachment_worker` | 80% | Storing in database |
| `attachment_worker` | 100% | Complete |

**Sources:** [application/worker.py:297](), [application/worker.py:380-383](), [application/worker.py:514-517](), [application/worker.py:822](), [application/worker.py:843](), [application/worker.py:868]()

## Index Upload and MongoDB Persistence

After processing, workers must persist vector indexes and metadata. This is handled by the `upload_index()` function which POSTs to the internal `/api/upload_index` endpoint.

```mermaid
graph LR
    Worker["Worker Function<br/>ingest_worker, remote_worker, etc."]
    PrepareData["Prepare file_data:<br/>name, user, tokens,<br/>retriever, type, id,<br/>file_path, directory_structure"]
    
    UploadIndex["upload_index(full_path, file_data)"]
    CheckVectorStore{"VECTOR_STORE<br/>== 'faiss'?"}
    
    OpenFiles["Open index.faiss<br/>and index.pkl"]
    PostWithFiles["POST /api/upload_index<br/>files + data"]
    PostDataOnly["POST /api/upload_index<br/>data only"]
    
    InternalRoute["/api/upload_index<br/>internal.py"]
    SaveStorage["StorageCreator.save_file()<br/>indexes/ID/index.faiss<br/>indexes/ID/index.pkl"]
    UpdateMongo["sources_collection.update_one()<br/>or insert_one()"]
    
    Worker --> PrepareData
    PrepareData --> UploadIndex
    UploadIndex --> CheckVectorStore
    CheckVectorStore -->|Yes| OpenFiles
    CheckVectorStore -->|No| PostDataOnly
    OpenFiles --> PostWithFiles
    PostWithFiles --> InternalRoute
    PostDataOnly --> InternalRoute
    InternalRoute --> SaveStorage
    InternalRoute --> UpdateMongo
```

### Index Upload Process

1. **Data Preparation**: Worker assembles metadata dictionary with name, user, tokens, retriever type, source type, file_path, and directory_structure
2. **FAISS Special Handling**: If `VECTOR_STORE == "faiss"`, opens `index.faiss` and `index.pkl` files as multipart form data
3. **HTTP POST**: Sends POST request to `API_URL + "/api/upload_index"`
4. **Storage Backend**: Internal route uses `StorageCreator` to save files to local filesystem or S3 at `indexes/{id}/`
5. **MongoDB Update**: Updates or inserts document in `sources` collection with metadata

**Sources:** [application/worker.py:109-145](), [application/api/internal/routes.py:36-127]()

### Directory Structure Storage

The `directory_structure` field stores a nested dictionary representing the file hierarchy with token counts:

```json
{
  "folder1": {
    "file1.txt": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 250
    },
    "subfolder": {
      "file2.md": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 500
      }
    }
  }
}
```

This structure enables incremental re-ingestion by allowing comparison between old and new directory states.

**Sources:** [application/worker.py:310](), [application/worker.py:446-448](), [application/api/internal/routes.py:53-62]()

## Helper Functions and Utilities

### File Extraction

The `extract_zip_recursive()` function handles nested zip files with recursion depth limiting:

- **Recursion Limit**: `max_depth=5` prevents infinite loops
- **Automatic Cleanup**: Removes zip files after extraction
- **Nested Support**: Recursively extracts zip files found within extracted contents

**Sources:** [application/worker.py:67-96]()

### Metadata Generation

The `metadata_from_filename()` function creates simple metadata from filenames:

```python
def metadata_from_filename(title):
    return {"title": title}
```

**Sources:** [application/worker.py:51-52]()

### File Download

The `download_file()` function downloads remote files with error handling:

```python
def download_file(url, params, dest_path):
    response = requests.get(url, params=params)
    response.raise_for_status()
    with open(dest_path, "wb") as f:
        f.write(response.content)
```

**Sources:** [application/worker.py:98-106]()

## Chunking Configuration

Document chunking is configured with consistent parameters across all ingestion paths:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunking_strategy` | `"classic_chunk"` | Token-based chunking algorithm |
| `max_tokens` | `1250` | Maximum tokens per chunk |
| `min_tokens` | `150` | Minimum tokens per chunk |
| `duplicate_headers` | `False` | Do not repeat section headers in chunks |

These values are defined as constants in [application/worker.py:43-45]():

```python
MIN_TOKENS = 150
MAX_TOKENS = 1250
RECURSION_DEPTH = 2
```

**Sources:** [application/worker.py:43-45](), [application/worker.py:313-318]()

## Error Handling and Logging

Workers implement comprehensive error handling with structured logging:

### Logging Pattern

```python
try:
    # Processing logic
    logging.info(f"Processing started", extra={"user": user, "job": job_name})
except Exception as e:
    logging.error(f"Error in worker: {e}", exc_info=True)
    raise
```

### Error Propagation

Exceptions in worker functions are raised back to Celery, which marks the task as `FAILURE` and stores the exception in the result backend. API endpoints can then retrieve error details via task status polling.

**Sources:** [application/worker.py:245](), [application/worker.py:351](), [application/worker.py:675-677]()

## Container Deployment

The Celery worker runs in a separate container from the Flask application in production deployments.

### Docker Configuration

The same Dockerfile builds both the Flask and worker containers:

- **Base Image**: Ubuntu 24.04 with Python 3.12
- **Virtual Environment**: `/venv` for dependencies
- **Embedding Model**: Pre-downloaded `mpnet-base-v2` model included in image
- **User**: Non-root `appuser` for security

### Worker Container Command

While the Flask container runs Gunicorn, the worker container executes:

```bash
celery -A application.celery_init.celery worker --loglevel=info
```

This command starts a Celery worker that connects to the Redis broker specified by `CELERY_BROKER_URL`.

**Sources:** [application/Dockerfile:1-88](), [application/wsgi.py:1-6]()

## Storage Backend Integration

Workers interact with storage through the `StorageCreator` abstraction, which supports both local filesystem and S3:

```mermaid
graph TB
    Worker["Worker Function"]
    Creator["StorageCreator.get_storage()"]
    Storage["Storage Instance"]
    
    IsDir["storage.is_directory(path)"]
    ListFiles["storage.list_files(path)"]
    GetFile["storage.get_file(path)"]
    SaveFile["storage.save_file(file, path)"]
    ProcessFile["storage.process_file(path, callback)"]
    
    Local["Local Storage<br/>inputs/ directory"]
    S3["S3 Storage<br/>Bucket storage"]
    
    Worker --> Creator
    Creator --> Storage
    Storage --> IsDir
    Storage --> ListFiles
    Storage --> GetFile
    Storage --> SaveFile
    Storage --> ProcessFile
    
    Storage -.STORAGE_TYPE=local.-> Local
    Storage -.STORAGE_TYPE=s3.-> S3
```

The `STORAGE_TYPE` environment variable determines which backend is used. All storage operations in workers use this abstraction, enabling transparent switching between local and cloud storage.

**Sources:** [application/worker.py:243](), [application/worker.py:389](), [application/worker.py:823]()

---

# Page: Data Storage and Databases

# Data Storage and Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/worker.py](application/worker.py)
- [application/wsgi.py](application/wsgi.py)

</details>



This document describes the data storage and database systems used in DocsGPT, including MongoDB for structured data, Redis for caching and task queuing, vector stores for semantic search, and file storage for documents. For information about the background processing that uses these storage systems, see [Background Processing System](#2.3). For the document ingestion pipeline that populates these stores, see [RAG System](#2.5).

## Storage Architecture Overview

DocsGPT uses a multi-tier storage architecture with different systems optimized for different data types:

```mermaid
graph TB
    subgraph "Application Layer"
        FlaskAPI["Flask API<br/>(app.py)"]
        CeleryWorkers["Celery Workers<br/>(worker.py)"]
    end
    
    subgraph "Structured Data Storage"
        MongoDB[(MongoDB<br/>docsgpt database<br/>Port 27017)]
        MongoCollections["Collections:<br/>conversations<br/>agents<br/>sources<br/>prompts<br/>tools<br/>api_keys<br/>attachments"]
    end
    
    subgraph "Cache and Queue Storage"
        Redis0[("Redis DB 0<br/>Celery Broker<br/>:6379/0")]
        Redis1[("Redis DB 1<br/>Celery Results<br/>:6379/1")]
        Redis2[("Redis DB 2<br/>LLM Cache<br/>:6379/2")]
    end
    
    subgraph "Vector Storage"
        VectorStore["Vector Store<br/>FAISS (default)<br/>or Elasticsearch<br/>or Qdrant<br/>or Milvus<br/>or LanceDB<br/>or PGVector"]
        VectorIndexes["Indexes:<br/>index.faiss + index.pkl<br/>or service-specific storage"]
    end
    
    subgraph "File Storage"
        LocalStorage["Local Storage<br/>inputs/ directory"]
        S3Storage["S3 Storage<br/>(optional)"]
        StorageCreator["StorageCreator<br/>abstraction layer"]
    end
    
    FlaskAPI --> MongoDB
    FlaskAPI --> Redis0
    FlaskAPI --> Redis2
    FlaskAPI --> VectorStore
    FlaskAPI --> StorageCreator
    
    CeleryWorkers --> MongoDB
    CeleryWorkers --> Redis0
    CeleryWorkers --> Redis1
    CeleryWorkers --> VectorStore
    CeleryWorkers --> StorageCreator
    
    MongoDB --> MongoCollections
    
    VectorStore --> VectorIndexes
    
    StorageCreator --> LocalStorage
    StorageCreator --> S3Storage
```

**Sources:** [application/core/settings.py:1-138](), [application/app.py:1-116](), [application/worker.py:36-38]()

## MongoDB Database

MongoDB serves as the primary database for all structured data in DocsGPT. The database name is configurable via `MONGO_DB_NAME` (default: `docsgpt`).

### Connection Configuration

The MongoDB connection is configured through the `MONGO_URI` setting and accessed via the `MongoDB` singleton:

```mermaid
graph LR
    Settings["settings.py<br/>MONGO_URI<br/>MONGO_DB_NAME"]
    MongoDBClass["MongoDB.get_client()"]
    DBInstance["db = mongo[settings.MONGO_DB_NAME]"]
    Collections["Collections:<br/>sources_collection<br/>conversations_collection<br/>agents_collection<br/>etc."]
    
    Settings --> MongoDBClass
    MongoDBClass --> DBInstance
    DBInstance --> Collections
```

**Sources:** [application/core/settings.py:21-22](), [application/worker.py:36-38](), [application/api/internal/routes.py:14-17]()

### MongoDB Collections

DocsGPT uses the following MongoDB collections:

| Collection | Purpose | Primary Keys | Referenced By |
|------------|---------|--------------|---------------|
| `conversations` | Stores chat conversation history and metadata | `_id`, `user` | Conversation management endpoints |
| `agents` | Agent configurations including prompts, tools, sources | `_id`, `user` | Agent API, conversation context |
| `sources` | Document source metadata, directory structure, tokens | `_id`, `user` | Vector store lookups, retrieval |
| `prompts` | System prompt templates | `_id`, `user` | Agent configuration |
| `tools` | External tool definitions and status | `_id`, `user` | Agent tool binding |
| `api_keys` | API key authentication records | `_id`, `user` | API authentication |
| `attachments` | Chat attachment content and metadata | `_id`, `user` | Conversation attachments |

**Sources:** [application/api/internal/routes.py:14-17](), [application/worker.py:36-38]()

### Sources Collection Schema

The `sources` collection is central to DocsGPT's document management. Each document contains:

```mermaid
graph TB
    SourceDoc["sources document"]
    
    SourceDoc --> ID["_id: ObjectId<br/>Unique source identifier"]
    SourceDoc --> User["user: string<br/>Owner user ID"]
    SourceDoc --> Name["name: string<br/>Display name"]
    SourceDoc --> Date["date: datetime<br/>Last updated"]
    SourceDoc --> Model["model: string<br/>Embedding model used"]
    SourceDoc --> Type["type: string<br/>local, crawler, reddit,<br/>google_drive, github"]
    SourceDoc --> Tokens["tokens: int<br/>Total token count"]
    SourceDoc --> Retriever["retriever: string<br/>Retriever type"]
    SourceDoc --> FilePath["file_path: string<br/>Storage path"]
    SourceDoc --> DirStructure["directory_structure: dict<br/>File tree with token counts"]
    SourceDoc --> RemoteData["remote_data: dict<br/>(optional) Remote source config"]
    SourceDoc --> SyncFreq["sync_frequency: string<br/>(optional) never/daily/weekly/monthly"]
```

The `directory_structure` field stores a nested dictionary representing the file hierarchy with token counts:

```
{
  "folder1": {
    "file1.md": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 300
    },
    "subfolder": {
      "file2.txt": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 500
      }
    }
  }
}
```

**Sources:** [application/api/internal/routes.py:88-127](), [application/worker.py:385-389](), [application/worker.py:446-449]()

### Attachments Collection Schema

The `attachments` collection stores conversation attachment content:

```mermaid
graph LR
    AttachmentDoc["attachments document"]
    
    AttachmentDoc --> ID["_id: ObjectId<br/>Attachment ID"]
    AttachmentDoc --> User["user: string"]
    AttachmentDoc --> Path["path: string<br/>Storage path"]
    AttachmentDoc --> Filename["filename: string"]
    AttachmentDoc --> Content["content: string<br/>Extracted text"]
    AttachmentDoc --> TokenCount["token_count: int"]
    AttachmentDoc --> MimeType["mime_type: string"]
    AttachmentDoc --> Date["date: datetime"]
    AttachmentDoc --> Metadata["metadata: dict"]
```

**Sources:** [application/worker.py:807-885](), [application/worker.py:849-862]()

## Redis Databases

Redis serves three distinct purposes in DocsGPT, each using a separate database index:

### Redis Database 0: Celery Broker

The Celery message broker uses Redis database 0 to queue asynchronous tasks. Configured via `CELERY_BROKER_URL`:

```python
CELERY_BROKER_URL: str = "redis://localhost:6379/0"
```

This database stores:
- Pending task messages
- Task routing information
- Task acknowledgments

**Sources:** [application/core/settings.py:19](), [application/app.py:37]()

### Redis Database 1: Celery Results Backend

Celery stores task results in Redis database 1. Configured via `CELERY_RESULT_BACKEND`:

```python
CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
```

This database stores:
- Task completion status
- Task return values
- Task metadata (timestamps, exceptions)

Task status is polled by the frontend to display progress indicators.

**Sources:** [application/core/settings.py:20](), [application/app.py:38]()

### Redis Database 2: LLM Cache

Redis database 2 caches LLM responses to reduce API costs and latency. Configured via `CACHE_REDIS_URL`:

```python
CACHE_REDIS_URL: str = "redis://localhost:6379/2"
```

The cache stores:
- Semantic cache for similar queries
- Exact cache for identical queries
- TTL-based expiration

**Sources:** [application/core/settings.py:62]()

## Vector Store Systems

DocsGPT supports multiple vector store backends for semantic search. The active vector store is configured via the `VECTOR_STORE` setting.

### Vector Store Architecture

```mermaid
graph TB
    Settings["settings.py<br/>VECTOR_STORE setting"]
    VectorCreator["VectorCreator.create_vectorstore()"]
    
    Settings --> VectorCreator
    
    VectorCreator --> FAISS["FAISS<br/>(default)<br/>Local file-based"]
    VectorCreator --> Elasticsearch["Elasticsearch<br/>Distributed search"]
    VectorCreator --> Qdrant["Qdrant<br/>Cloud or self-hosted"]
    VectorCreator --> Milvus["Milvus<br/>Cloud or local"]
    VectorCreator --> LanceDB["LanceDB<br/>Local embedded"]
    VectorCreator --> PGVector["PGVector<br/>PostgreSQL extension"]
    
    FAISS --> FAISSFiles["index.faiss<br/>index.pkl<br/>stored in indexes/{source_id}/"]
    Elasticsearch --> ESIndex["Elasticsearch index<br/>ELASTIC_INDEX setting"]
    Qdrant --> QdrantCollection["Qdrant collection<br/>QDRANT_COLLECTION_NAME"]
    Milvus --> MilvusCollection["Milvus collection<br/>MILVUS_COLLECTION_NAME"]
    LanceDB --> LanceTable["LanceDB table<br/>LANCEDB_TABLE_NAME"]
    PGVector --> PGTable["PostgreSQL table"]
```

**Sources:** [application/core/settings.py:38-40](), [application/worker.py:508-512]()

### FAISS Vector Store (Default)

FAISS (Facebook AI Similarity Search) is the default vector store. It stores embeddings in local files:

**Index Storage Structure:**
```
indexes/
  └── {source_id}/
      ├── index.faiss  # Binary FAISS index
      └── index.pkl    # Metadata pickle file
```

During ingestion, FAISS files are generated in a temporary directory and then uploaded:

**Sources:** [application/worker.py:109-145](), [application/worker.py:325-349]()

### Elasticsearch Vector Store

Elasticsearch configuration requires multiple settings:

| Setting | Purpose | Default |
|---------|---------|---------|
| `ELASTIC_CLOUD_ID` | Cloud instance ID | None |
| `ELASTIC_URL` | Self-hosted URL | None |
| `ELASTIC_USERNAME` | Authentication username | None |
| `ELASTIC_PASSWORD` | Authentication password | None |
| `ELASTIC_INDEX` | Index name | `"docsgpt"` |

**Sources:** [application/core/settings.py:80-85]()

### Qdrant Vector Store

Qdrant supports multiple deployment modes:

**Connection Options:**
1. Local mode: `QDRANT_PATH` specifies local storage
2. Server mode: `QDRANT_URL` + `QDRANT_PORT` for HTTP
3. Cloud mode: `QDRANT_URL` + `QDRANT_API_KEY`

**Configuration Parameters:**
```python
QDRANT_COLLECTION_NAME: Optional[str] = "docsgpt"
QDRANT_LOCATION: Optional[str] = None
QDRANT_URL: Optional[str] = None
QDRANT_PORT: Optional[int] = 6333
QDRANT_GRPC_PORT: int = 6334
QDRANT_PREFER_GRPC: bool = False
QDRANT_HTTPS: Optional[bool] = None
QDRANT_API_KEY: Optional[str] = None
QDRANT_DISTANCE_FUNC: str = "Cosine"
```

**Sources:** [application/core/settings.py:96-109]()

### Milvus Vector Store

Milvus defaults to local embedded mode (`milvus_local.db`) but supports cloud deployment:

```python
MILVUS_COLLECTION_NAME: Optional[str] = "docsgpt"
MILVUS_URI: Optional[str] = "./milvus_local.db"  # Local by default
MILVUS_TOKEN: Optional[str] = ""
```

**Sources:** [application/core/settings.py:113-116]()

### LanceDB Vector Store

LanceDB is a local embedded vector database:

```python
LANCEDB_PATH: str = "/tmp/lancedb"
LANCEDB_TABLE_NAME: Optional[str] = "docsgpts"
```

**Sources:** [application/core/settings.py:118-122]()

### PGVector Store

PGVector uses PostgreSQL's vector extension:

```python
PGVECTOR_CONNECTION_STRING: Optional[str] = None
```

**Sources:** [application/core/settings.py:111-112]()

## File Storage Systems

DocsGPT abstracts file storage through the `StorageCreator` pattern, supporting both local and S3 storage.

### Storage Configuration

```mermaid
graph TB
    Settings["settings.py<br/>STORAGE_TYPE<br/>URL_STRATEGY"]
    StorageCreator["StorageCreator.get_storage()"]
    
    Settings --> StorageCreator
    
    StorageCreator --> LocalStorage["LocalStorage<br/>File system operations"]
    StorageCreator --> S3Storage["S3Storage<br/>S3 API operations"]
    
    LocalStorage --> InputsDir["inputs/<br/>User document storage"]
    LocalStorage --> IndexesDir["indexes/<br/>Vector index storage"]
    
    S3Storage --> S3Bucket["S3 Bucket<br/>Configurable bucket"]
```

**Storage Type Setting:**
```python
STORAGE_TYPE: str = "local"  # "local" or "s3"
URL_STRATEGY: str = "backend"  # "backend" or "s3"
```

**Sources:** [application/core/settings.py:125-126](), [application/worker.py:243](), [application/api/internal/routes.py:64]()

### Local File Storage

Local storage organizes files by user and source:

**Directory Structure:**
```
inputs/
  └── {user}/
      └── {job_name}/
          └── uploaded files

indexes/
  └── {source_id}/
      ├── index.faiss
      └── index.pkl
```

The upload folder is configured via `UPLOAD_FOLDER`:

```python
UPLOAD_FOLDER: str = "inputs"
```

**Sources:** [application/core/settings.py:35](), [application/app.py:36]()

### S3 Storage

S3 storage provides an alternative for cloud deployments. When `STORAGE_TYPE="s3"`, the `StorageCreator` returns an S3-backed implementation.

The `URL_STRATEGY` setting controls how file URLs are generated:
- `"backend"`: URLs route through the Flask backend
- `"s3"`: URLs point directly to S3 (requires appropriate bucket policies)

**Sources:** [application/core/settings.py:125-126]()

## Storage Operations During Ingestion

The ingestion pipeline demonstrates how all storage systems interact:

```mermaid
sequenceDiagram
    participant Worker as Celery Worker
    participant Storage as StorageCreator
    participant TempDir as Temporary Directory
    participant VectorStore as Vector Store
    participant MongoDB as MongoDB
    participant API as Flask API
    
    Worker->>Storage: get_file(file_path)
    Storage-->>Worker: file data
    Worker->>TempDir: Write files locally
    Worker->>TempDir: Extract, parse, chunk
    Worker->>TempDir: Generate embeddings
    Worker->>VectorStore: Build vector index
    
    alt VECTOR_STORE == faiss
        VectorStore->>TempDir: Save index.faiss + index.pkl
        Worker->>API: POST /api/upload_index (files)
        API->>Storage: save_file(index files)
    else Other vector stores
        VectorStore->>VectorStore: Store directly in service
        Worker->>API: POST /api/upload_index (metadata only)
    end
    
    API->>MongoDB: Insert/update sources collection
    MongoDB-->>API: Confirmation
    API-->>Worker: Success
```

**Key Operations:**

1. **File Download** ([application/worker.py:243-296]()):
   - `StorageCreator.get_storage()` returns storage implementation
   - `storage.get_file(file_path)` retrieves file data
   - Files written to `tempfile.TemporaryDirectory()`

2. **Vector Indexing** ([application/worker.py:325-349]()):
   - `embed_and_store_documents()` generates embeddings
   - Index built in temporary directory
   - For FAISS: files saved to `indexes/{source_id}/`

3. **Metadata Storage** ([application/api/internal/routes.py:36-127]()):
   - `POST /api/upload_index` receives index files (FAISS) or metadata
   - `sources_collection.insert_one()` or `update_one()` stores metadata
   - Directory structure and token counts persisted

**Sources:** [application/worker.py:218-360](), [application/api/internal/routes.py:36-127]()

## Incremental Re-ingestion Storage Updates

The re-ingestion system demonstrates coordinated storage updates:

```mermaid
graph TB
    Trigger["reingest_source_task"]
    
    Trigger --> LoadSource["Load source from<br/>sources_collection"]
    LoadSource --> CompareStructure["Compare old vs new<br/>directory_structure"]
    CompareStructure --> AddedFiles["Identify added files"]
    CompareStructure --> RemovedFiles["Identify removed files"]
    
    RemovedFiles --> DeleteChunks["vector_store.delete_chunk()<br/>for each removed file"]
    AddedFiles --> IngestNew["Parse, chunk, embed<br/>new files"]
    IngestNew --> AddChunks["vector_store.add_chunk()<br/>for each new chunk"]
    
    DeleteChunks --> UpdateMongo["Update sources_collection:<br/>- directory_structure<br/>- date<br/>- tokens"]
    AddChunks --> UpdateMongo
```

**Re-ingestion Process:**

1. **Directory Comparison** ([application/worker.py:450-496]()):
   - Load existing `directory_structure` from MongoDB
   - Build new directory structure from current files
   - Flatten both structures to file path sets
   - Compute `added_files` and `removed_files`

2. **Chunk Deletion** ([application/worker.py:519-550]()):
   - Iterate through `vector_store.get_chunks()`
   - Match chunk metadata `source` against removed files
   - Call `vector_store.delete_chunk(doc_id)` for matches

3. **Chunk Addition** ([application/worker.py:552-634]()):
   - Load only added files with `SimpleDirectoryReader(input_files=added_local_files)`
   - Chunk and embed new documents
   - Call `vector_store.add_chunk(text, metadata)` for each chunk

4. **Metadata Update** ([application/worker.py:637-653]()):
   - Update `sources_collection` with new directory structure
   - Update token counts and timestamp

**Sources:** [application/worker.py:363-678]()

## Storage Configuration Summary

The following table summarizes all storage-related environment variables:

| Setting | Purpose | Default | Location |
|---------|---------|---------|----------|
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017/docsgpt` | [settings.py:21]() |
| `MONGO_DB_NAME` | MongoDB database name | `docsgpt` | [settings.py:22]() |
| `CELERY_BROKER_URL` | Redis broker for Celery | `redis://localhost:6379/0` | [settings.py:19]() |
| `CELERY_RESULT_BACKEND` | Redis results for Celery | `redis://localhost:6379/1` | [settings.py:20]() |
| `CACHE_REDIS_URL` | Redis cache for LLM | `redis://localhost:6379/2` | [settings.py:62]() |
| `VECTOR_STORE` | Vector store backend | `faiss` | [settings.py:38-40]() |
| `STORAGE_TYPE` | File storage backend | `local` | [settings.py:125]() |
| `URL_STRATEGY` | File URL strategy | `backend` | [settings.py:126]() |
| `UPLOAD_FOLDER` | Local upload directory | `inputs` | [settings.py:35]() |

**Vector Store Specific Settings:**

- **Elasticsearch:** `ELASTIC_CLOUD_ID`, `ELASTIC_URL`, `ELASTIC_USERNAME`, `ELASTIC_PASSWORD`, `ELASTIC_INDEX`
- **Qdrant:** `QDRANT_URL`, `QDRANT_PORT`, `QDRANT_API_KEY`, `QDRANT_COLLECTION_NAME`, etc.
- **Milvus:** `MILVUS_URI`, `MILVUS_TOKEN`, `MILVUS_COLLECTION_NAME`
- **LanceDB:** `LANCEDB_PATH`, `LANCEDB_TABLE_NAME`
- **PGVector:** `PGVECTOR_CONNECTION_STRING`

**Sources:** [application/core/settings.py:1-138]()

---

# Page: RAG (Retrieval-Augmented Generation) System

# RAG (Retrieval-Augmented Generation) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/assets/git_nav.svg](frontend/src/assets/git_nav.svg)
- [frontend/src/components/ConnectorAuth.tsx](frontend/src/components/ConnectorAuth.tsx)
- [frontend/src/components/FilePicker.tsx](frontend/src/components/FilePicker.tsx)
- [frontend/src/components/GoogleDrivePicker.tsx](frontend/src/components/GoogleDrivePicker.tsx)
- [frontend/src/components/Table.tsx](frontend/src/components/Table.tsx)
- [frontend/src/upload/Upload.tsx](frontend/src/upload/Upload.tsx)
- [frontend/src/upload/types/ingestor.ts](frontend/src/upload/types/ingestor.ts)

</details>



This document describes the Retrieval-Augmented Generation (RAG) system in DocsGPT, covering document ingestion, chunking, embedding generation, vector storage, and retrieval for context-aware question answering. The RAG system is the core pipeline that transforms documents into searchable knowledge and retrieves relevant context for LLM-based responses.

## Overview

The RAG system in DocsGPT consists of two primary workflows:

1. **Ingestion Pipeline**: Documents → Parsing → Chunking → Embedding → Vector Storage
2. **Retrieval Pipeline**: Query → Vector Search → Context Retrieval → LLM Generation

**High-Level RAG Architecture:**

```mermaid
flowchart TB
    subgraph "Frontend Upload"
        UploadComponent["Upload.tsx"]
        IngestorTypes["IngestorType:\nlocal_file, crawler,\nurl, github, reddit,\ngoogle_drive"]
    end

    subgraph "Backend API"
        UploadEndpoint["/api/upload"]
        RemoteEndpoint["/api/remote"]
        UploadIndexEndpoint["/api/upload_index"]
    end

    subgraph "Celery Workers"
        IngestTask["ingest_task()"]
        IngestRemoteTask["ingest_remote_task()"]
        ReingestTask["reingest_source_task()"]
    end

    subgraph "Processing Pipeline"
        SimpleDirectoryReader["SimpleDirectoryReader"]
        Chunker["Chunker\n(classic_chunk)"]
        EmbedStore["embed_and_store_documents()"]
    end

    subgraph "Storage Layer"
        VectorStore["Vector Store:\nFAISS, Elasticsearch,\nQdrant, MongoDB"]
        SourcesCollection["sources_collection\n(MongoDB)"]
    end

    UploadComponent --> IngestorTypes
    IngestorTypes --> UploadEndpoint
    IngestorTypes --> RemoteEndpoint
    
    UploadEndpoint --> IngestTask
    RemoteEndpoint --> IngestRemoteTask
    
    IngestTask --> SimpleDirectoryReader
    IngestRemoteTask --> SimpleDirectoryReader
    
    SimpleDirectoryReader --> Chunker
    Chunker --> EmbedStore
    
    EmbedStore --> VectorStore
    EmbedStore --> UploadIndexEndpoint
    UploadIndexEndpoint --> SourcesCollection
    
    ReingestTask -.->|"Incremental Updates"| Chunker
```

Sources: [frontend/src/upload/Upload.tsx:38-620](), [application/worker.py:218-361](), [application/worker.py:680-750](), [application/api/internal/routes.py:36-127]()

## 1. Document Ingestion Pipeline

### 1.1 Ingestor Types and Configuration

DocsGPT defines multiple ingestor types in `IngestorFormSchemas`, each with specific configuration fields:

| Ingestor Type | Key | Description | Required Fields |
|---------------|-----|-------------|----------------|
| Local File | `local_file` | Upload files from local disk | `files` (local_file_picker) |
| Web Crawler | `crawler` | Crawl website from starting URL | `url` |
| Direct URL | `url` | Single webpage content | `url` |
| GitHub | `github` | Repository content | `repo_url` |
| Reddit | `reddit` | Reddit posts and comments | `client_id`, `client_secret`, `user_agent`, `search_queries`, `number_posts` |
| Google Drive | `google_drive` | Google Drive files | `files` (google_drive_picker) |

**Accepted File Formats:**

The `Upload` component accepts the following MIME types via `react-dropzone`:

- Documents: `.pdf`, `.docx`, `.txt`, `.md`, `.rst`, `.html`, `.json`, `.csv`, `.epub`
- Spreadsheets: `.xlsx`
- Presentations: `.pptx`
- Archives: `.zip`
- Images: `.png`, `.jpeg`, `.jpg`

Sources: [frontend/src/upload/types/ingestor.ts:56-150](), [frontend/src/upload/Upload.tsx:663-691]()

### 1.2 Upload Component Workflow

The `Upload` component manages the complete ingestion workflow from the frontend:

**Upload Component Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Upload["Upload.tsx"]
    participant XHR["XMLHttpRequest"]
    participant API["Flask API:\n/api/upload or\n/api/remote"]
    participant CeleryTask["Celery Task:\ningest_task or\ningest_remote_task"]
    
    User->>Upload: "Select ingestor type"
    Upload->>Upload: "handleIngestorTypeChange()"
    User->>Upload: "Configure fields & select files"
    Upload->>Upload: "isUploadDisabled() validation"
    
    User->>Upload: "Click Train button"
    Upload->>Upload: "handleUpload()"
    Upload->>Upload: "addUploadTask(clientTaskId)"
    
    alt "Local File Upload"
        Upload->>XHR: "uploadFile(clientTaskId)"
        XHR->>API: "POST /api/upload\n(FormData with files)"
    else "Remote Source"
        Upload->>XHR: "uploadRemote(clientTaskId)"
        XHR->>API: "POST /api/remote\n(source config + data)"
    end
    
    API->>CeleryTask: "Create async task"
    API-->>XHR: "{ task_id }"
    XHR->>Upload: "updateUploadTask(status: 'training')"
    
    Upload->>Upload: "trackTraining(taskId, clientTaskId)"
    
    loop "Poll every 5 seconds"
        Upload->>API: "GET /api/task_status?task_id=..."
        API-->>Upload: "{ status: 'PROGRESS', current: X }"
        Upload->>Upload: "updateUploadTask(progress: X)"
    end
    
    CeleryTask-->>API: "Status: SUCCESS"
    API-->>Upload: "{ status: 'SUCCESS' }"
    Upload->>Upload: "updateUploadTask(status: 'completed')"
    Upload-->>User: "Show success notification"
```

**Key Functions:**

- `handleUpload()` [frontend/src/upload/Upload.tsx:627-661]() - Initiates upload process
- `uploadFile()` [frontend/src/upload/Upload.tsx:431-503]() - Handles local file uploads with XHR
- `uploadRemote()` [frontend/src/upload/Upload.tsx:505-619]() - Handles remote source ingestion
- `trackTraining()` [frontend/src/upload/Upload.tsx:304-408]() - Polls task status until completion

Sources: [frontend/src/upload/Upload.tsx:38-913](), [frontend/src/upload/uploadSlice.ts]()

### 1.3 Backend Processing Pipeline

The backend processing occurs in Celery worker tasks that execute asynchronously:

**Worker Task: `ingest_worker()`**

```mermaid
flowchart TB
    IngestWorker["ingest_worker()\nCelery Task"]
    
    IngestWorker --> TempDir["Create temporary\nworking directory"]
    TempDir --> StorageCheck{"Is directory\nor file?"}
    
    StorageCheck -->|"Directory"| DownloadDir["Download all files\nfrom storage path"]
    StorageCheck -->|"File"| DownloadFile["Download single file"]
    
    DownloadFile --> ZipCheck{"Is .zip file?"}
    ZipCheck -->|"Yes"| ExtractZip["extract_zip_recursive()\nmax depth: RECURSION_DEPTH=2"]
    ZipCheck -->|"No"| LoadDocs
    
    DownloadDir --> LoadDocs["SimpleDirectoryReader()\n- input_dir: temp_dir\n- required_exts: formats\n- exclude_hidden: True"]
    ExtractZip --> LoadDocs
    
    LoadDocs --> ReadDocs["reader.load_data()"]
    ReadDocs --> GetStructure["directory_structure =\nreader.directory_structure"]
    
    GetStructure --> ChunkDocs["Chunker(\nchunking_strategy='classic_chunk',\nmax_tokens=MAX_TOKENS=1250,\nmin_tokens=MIN_TOKENS=150\n)"]
    
    ChunkDocs --> ToLangchain["Document.to_langchain_format()"]
    
    ToLangchain --> CreateVectorPath["Create vector_store_path\nin temp directory"]
    CreateVectorPath --> EmbedStore["embed_and_store_documents(\ndocs, vector_store_path, id, self\n)"]
    
    EmbedStore --> CountTokens["count_tokens_docs(docs)"]
    CountTokens --> UploadIndex["upload_index(\nvector_store_path, file_data\n)"]
    
    UploadIndex --> SaveMetadata["POST /api/upload_index:\n- Save FAISS index files\n- Update sources_collection"]
    
    SaveMetadata --> Return["Return:\n{ name_job, filename,\nuser, limited: False }"]
```

**Key Processing Steps:**

1. **Storage Retrieval** [application/worker.py:243-296]()
   - Uses `StorageCreator.get_storage()` to access files from local storage or S3
   - Downloads files to temporary directory preserving directory structure

2. **Zip Extraction** [application/worker.py:67-95]()
   - `extract_zip_recursive()` handles nested zip files up to `RECURSION_DEPTH=2`
   - Prevents infinite loops from malicious archives

3. **Document Loading** [application/worker.py:300-311]()
   - `SimpleDirectoryReader` parses files and extracts text
   - Builds `directory_structure` mapping files to metadata

4. **Chunking** [application/worker.py:313-319]()
   - `Chunker` with strategy `'classic_chunk'`
   - Splits documents into segments between `MIN_TOKENS=150` and `MAX_TOKENS=1250`

5. **Embedding & Storage** [application/worker.py:328]()
   - `embed_and_store_documents()` generates embeddings and stores in vector database
   - Updates task progress via `self.update_state()`

6. **Metadata Upload** [application/worker.py:337-349]()
   - Prepares `file_data` with tokens, retriever type, directory structure
   - Calls `upload_index()` to save index and update MongoDB

Sources: [application/worker.py:218-361](), [application/worker.py:43-45](), [application/worker.py:67-95]()

### 1.4 Remote Source Processing

The `remote_worker()` function handles ingestion from remote sources:

**Remote Worker Function Flow:**

```mermaid
flowchart TB
    RemoteWorker["remote_worker(\nsource_data, name_job,\nuser, loader, directory,\nretriever, sync_frequency,\noperation_mode, doc_id\n)"]
    
    RemoteWorker --> CreatePath["Create full_path:\ndirectory/user/name_job"]
    CreatePath --> UpdateProgress["self.update_state(\nPROGRESS: 1\n)"]
    
    UpdateProgress --> CreateLoader["RemoteCreator.create_loader(loader)"]
    CreateLoader --> LoadData["remote_loader.load_data(source_data)"]
    
    LoadData --> ChunkData["Chunker(\nchunking_strategy='classic_chunk',\nmax_tokens=MAX_TOKENS,\nmin_tokens=MIN_TOKENS\n)"]
    
    ChunkData --> ToLangchain["Document.to_langchain_format()"]
    ToLangchain --> CountTokens["count_tokens_docs(docs)"]
    
    CountTokens --> ModeCheck{"operation_mode?"}
    ModeCheck -->|"'upload'"| CreateNewID["id = ObjectId()"]
    ModeCheck -->|"'sync'"| UseExistingID["id = ObjectId(doc_id)"]
    
    CreateNewID --> EmbedStore["embed_and_store_documents(\ndocs, full_path, id, self\n)"]
    UseExistingID --> EmbedStore
    
    EmbedStore --> PrepareData["file_data = {\nname, user, tokens,\nretriever, type: loader,\nremote_data, sync_frequency\n}"]
    
    PrepareData --> SyncCheck{"operation_mode\n== 'sync'?"}
    SyncCheck -->|"Yes"| AddLastSync["file_data['last_sync'] =\ndatetime.now()"]
    SyncCheck -->|"No"| UploadIndex
    AddLastSync --> UploadIndex["upload_index(\nfull_path, file_data\n)"]
    
    UploadIndex --> Cleanup["shutil.rmtree(full_path)"]
    Cleanup --> Return["Return:\n{ id, urls, name_job,\nuser, limited: False }"]
```

**Remote Loader Types:**

The `RemoteCreator.create_loader(loader)` instantiates different loader classes based on the source type:

- `'crawler'` - Web crawler for sitemaps and recursive crawling
- `'url'` - Single URL content loader
- `'github'` - GitHub repository loader
- `'reddit'` - Reddit API loader for posts and comments

**Operation Modes:**

- `'upload'` - Initial ingestion, creates new ObjectId
- `'sync'` - Update existing source, uses provided `doc_id`

Sources: [application/worker.py:680-750](), [application/worker.py:701-707](), [application/worker.py:712-720]()

### 1.5 Scheduled Synchronization

DocsGPT automatically updates remote sources on configurable schedules using Celery Beat:

**Sync Scheduling Setup:**

Periodic tasks are configured in `setup_periodic_tasks()`:

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        timedelta(days=1),
        schedule_syncs.s("daily"),
    )
    sender.add_periodic_task(
        timedelta(weeks=1),
        schedule_syncs.s("weekly"),
    )
    sender.add_periodic_task(
        timedelta(days=30),
        schedule_syncs.s("monthly"),
    )
```

**Sync Worker Flow:**

```mermaid
flowchart TB
    CeleryBeat["Celery Beat Scheduler"]
    
    CeleryBeat -->|"Daily"| ScheduleSyncsDaily["schedule_syncs.s('daily')"]
    CeleryBeat -->|"Weekly"| ScheduleSyncsWeekly["schedule_syncs.s('weekly')"]
    CeleryBeat -->|"Monthly"| ScheduleSyncsMonthly["schedule_syncs.s('monthly')"]
    
    ScheduleSyncsDaily --> SyncWorker["sync_worker(self, frequency)"]
    ScheduleSyncsWeekly --> SyncWorker
    ScheduleSyncsMonthly --> SyncWorker
    
    SyncWorker --> QuerySources["sources_collection.find({\n'sync_frequency': frequency\n})"]
    
    QuerySources --> LoopSources["For each source doc:"]
    LoopSources --> ExtractData["Extract:\nname, user, source_type,\nsource_data, retriever, doc_id"]
    
    ExtractData --> CallSync["sync(\nself, source_data, name,\nuser, source_type, frequency,\nretriever, doc_id\n)"]
    
    CallSync --> RemoteWorker["remote_worker(\n...,\noperation_mode='sync',\ndoc_id=doc_id\n)"]
    
    RemoteWorker --> UpdateCounter["Counter:\nsync_success or sync_failure"]
    UpdateCounter --> LoopSources
    
    LoopSources --> Return["Return:\n{ total_sync_count,\nsync_success, sync_failure }"]
```

**Key Functions:**

- `schedule_syncs(frequency)` [application/api/user/tasks.py:36-38]() - Celery task triggered by Beat
- `sync_worker(self, frequency)` [application/worker.py:783-804]() - Queries and syncs sources
- `sync()` [application/worker.py:753-780]() - Wrapper that calls `remote_worker` in sync mode

Sources: [application/api/user/tasks.py:87-100](), [application/worker.py:783-804](), [application/worker.py:753-780]()

## 2. Incremental Re-Ingestion

DocsGPT supports incremental updates to existing document sources, avoiding full re-processing:

### 2.1 Reingest Source Worker

The `reingest_source_worker()` performs smart delta detection and applies changes:

**Incremental Re-Ingestion Flow:**

```mermaid
flowchart TB
    ReingestTask["reingest_source_task(source_id, user)"]
    ReingestTask --> Initialize["Initialize:\nself.update_state(PROGRESS: 10)"]
    
    Initialize --> FetchSource["sources_collection.find_one({\n'_id': ObjectId(source_id),\n'user': user\n})"]
    
    FetchSource --> DownloadFiles["Download all files from\nstorage to temp directory"]
    DownloadFiles --> BuildStructure["SimpleDirectoryReader.load_data()\nBuild new directory_structure"]
    
    BuildStructure --> LoadOldStructure["Load old directory_structure\nfrom source document"]
    LoadOldStructure --> FlattenOld["_flatten_directory_structure(\nold_directory_structure\n)"]
    LoadOldStructure --> FlattenNew["_flatten_directory_structure(\nnew directory_structure\n)"]
    
    FlattenOld --> ComputeDiff["Compute:\nadded_files = new - old\nremoved_files = old - new"]
    FlattenNew --> ComputeDiff
    
    ComputeDiff --> CheckChanges{"Changes\ndetected?"}
    CheckChanges -->|"No changes"| ReturnNoChanges["Return:\n{ status: 'no_changes' }"]
    
    CheckChanges -->|"Has changes"| CreateVectorStore["VectorCreator.create_vectorstore(\nsettings.VECTOR_STORE, source_id\n)"]
    
    CreateVectorStore --> DeleteLoop["For each removed_file:"]
    DeleteLoop --> GetChunks["vector_store.get_chunks()"]
    GetChunks --> FilterChunks["Filter chunks where\nmetadata.source == removed_file"]
    FilterChunks --> DeleteChunk["vector_store.delete_chunk(chunk_id)"]
    DeleteChunk --> DeleteLoop
    
    DeleteLoop --> AddLoop["For each added_file:"]
    AddLoop --> LoadNewDocs["SimpleDirectoryReader(\ninput_files=[added_local_files]\n).load_data()"]
    
    LoadNewDocs --> ChunkNew["Chunker.chunk(documents)"]
    ChunkNew --> AddToVector["For each chunk:\nvector_store.add_chunk(\nchunk.text, metadata\n)"]
    
    AddToVector --> AddLoop
    AddLoop --> UpdateDB["sources_collection.update_one({\n'directory_structure': new_structure,\n'date': datetime.now(),\n'tokens': total_tokens\n})"]
    
    UpdateDB --> ReturnSuccess["Return:\n{ status: 'completed',\nadded_files, removed_files,\nchunks_added, chunks_deleted }"]
```

**Key Operations:**

1. **Delta Detection** [application/worker.py:458-496]()
   - Compares old and new `directory_structure` to identify added/removed files
   - `_flatten_directory_structure()` converts nested dict to flat set of file paths

2. **Chunk Deletion** [application/worker.py:519-550]()
   - Iterates through vector store chunks
   - Deletes chunks matching removed file paths in metadata

3. **Chunk Addition** [application/worker.py:552-634]()
   - Loads only new files with `SimpleDirectoryReader(input_files=added_local_files)`
   - Chunks and adds to vector store with relative path metadata

4. **Metadata Update** [application/worker.py:636-653]()
   - Updates `directory_structure`, `date`, and `tokens` in `sources_collection`

Sources: [application/worker.py:363-677](), [application/api/user/tasks.py:28-32]()

## 3. Chunking and Embedding

### 3.1 Chunking Strategy

The `Chunker` class implements text segmentation with configurable parameters:

**Chunking Parameters:**

```python
MIN_TOKENS = 150   # Minimum tokens per chunk
MAX_TOKENS = 1250  # Maximum tokens per chunk
```

Chunks are created using the `'classic_chunk'` strategy which:
- Splits text into segments within the token range
- Optionally duplicates headers across chunks for context preservation
- Maintains document metadata (source path, title, etc.)

**Chunker Initialization:**

```python
chunker = Chunker(
    chunking_strategy="classic_chunk",
    max_tokens=MAX_TOKENS,
    min_tokens=MIN_TOKENS,
    duplicate_headers=False,
)
raw_docs = chunker.chunk(documents=raw_docs)
```

Sources: [application/worker.py:43-45](), [application/worker.py:313-319]()

### 3.2 Embedding Generation and Storage

The `embed_and_store_documents()` function coordinates embedding and vector storage:

**Embedding Pipeline:**

```mermaid
flowchart LR
    EmbedFunc["embed_and_store_documents(\ndocs, path, source_id, task\n)"]
    
    EmbedFunc --> CreateVectorStore["VectorCreator.create_vectorstore(\nsettings.VECTOR_STORE,\nsource_id,\nsettings.EMBEDDINGS_KEY\n)"]
    
    CreateVectorStore --> AddTexts["vector_store.add_texts(\ntexts=[doc.page_content],\nmetadatas=[doc.metadata]\n)"]
    
    AddTexts --> SaveLocal{"VECTOR_STORE\n== 'faiss'?"}
    SaveLocal -->|"Yes"| SaveFAISS["vector_store.save_local(path):\nSave index.faiss and index.pkl"]
    SaveLocal -->|"No"| Complete["Complete"]
    SaveFAISS --> Complete
```

**Vector Store Options:**

DocsGPT supports multiple vector store backends via `VectorCreator`:
- **FAISS**: Local index files (`index.faiss`, `index.pkl`)
- **Elasticsearch**: Remote Elasticsearch cluster
- **Qdrant**: Qdrant vector database
- **MongoDB**: MongoDB Atlas Vector Search
- **Milvus**: Milvus vector database
- **LanceDB**: LanceDB vector database

The vector store type is configured via `settings.VECTOR_STORE`.

Sources: [application/parser/embedding_pipeline.py](), [application/vectorstore/vector_creator.py]()

## 4. Index Upload and Metadata Storage

### 4.1 Upload Index Endpoint

After embedding generation, the worker calls `/api/upload_index` to persist metadata:

**Upload Index Flow:**

```mermaid
flowchart TB
    UploadIndex["upload_index(\nfull_path, file_data\n)"]
    
    UploadIndex --> CheckVectorStore{"settings.VECTOR_STORE\n== 'faiss'?"}
    
    CheckVectorStore -->|"Yes"| PrepareFiles["Open files:\nindex.faiss, index.pkl"]
    PrepareFiles --> PostFiles["POST /api/upload_index\nfiles={'file_faiss': ...,\n'file_pkl': ...}\ndata=file_data"]
    
    CheckVectorStore -->|"No"| PostData["POST /api/upload_index\ndata=file_data"]
    
    PostFiles --> UploadIndexEndpoint["/api/upload_index"]
    PostData --> UploadIndexEndpoint
    
    UploadIndexEndpoint --> SaveFAISS{"VECTOR_STORE\n== 'faiss'?"}
    SaveFAISS -->|"Yes"| SaveToStorage["storage.save_file(\nfile_faiss, 'indexes/{id}/index.faiss'\n)\nstorage.save_file(\nfile_pkl, 'indexes/{id}/index.pkl'\n)"]
    SaveFAISS -->|"No"| CheckExisting
    SaveToStorage --> CheckExisting
    
    CheckExisting{"Source exists?"}
    CheckExisting -->|"Yes"| UpdateSource["sources_collection.update_one({\n'_id': ObjectId(id)\n}, {\n'$set': {\nuser, name, date,\nmodel, type, tokens,\nretriever, remote_data,\nsync_frequency, file_path,\ndirectory_structure\n}\n})"]
    
    CheckExisting -->|"No"| InsertSource["sources_collection.insert_one({\n'_id': ObjectId(id),\nuser, name, date,\nmodel, type, tokens,\nretriever, remote_data,\nsync_frequency, file_path,\ndirectory_structure\n})"]
    
    UpdateSource --> ReturnOK["Return:\n{ status: 'ok' }"]
    InsertSource --> ReturnOK
```

**Key Data Fields:**

The `file_data` dictionary contains:
- `name`: Source name
- `user`: User identifier
- `tokens`: Total token count
- `retriever`: Retriever type (e.g., `'classic'`)
- `id`: Source ObjectId as string
- `type`: Source type (`'local'`, `'crawler'`, `'github'`, etc.)
- `file_path`: Storage path for local sources
- `directory_structure`: JSON representation of file tree with token counts
- `remote_data`: Configuration for remote sources
- `sync_frequency`: `'daily'`, `'weekly'`, `'monthly'`, or `'never'`

Sources: [application/worker.py:109-144](), [application/api/internal/routes.py:36-127]()

### 3.2 Retrieval Process

The `ClassicRAG` class forms the core of the retrieval system:

```mermaid
sequenceDiagram
    participant User
    participant API
    participant ClassicRAG
    participant VectorStore
    participant LLM
    
    User->>API: Ask Question
    API->>ClassicRAG: Initialize(source, chat_history, question)
    
    alt Has Chat History
        ClassicRAG->>ClassicRAG: self.original_question = query
        ClassicRAG->>ClassicRAG: _rephrase_query()
        ClassicRAG->>LLM: Generate standalone query
        LLM-->>ClassicRAG: Rephrased query
        ClassicRAG->>ClassicRAG: self.question = rephrased_query
    end
    
    ClassicRAG->>ClassicRAG: _get_data()
    ClassicRAG->>VectorStore: docsearch.search(question, k=chunks)
    VectorStore-->>ClassicRAG: Return matching documents
    
    ClassicRAG->>ClassicRAG: Format documents
    ClassicRAG-->>API: Return formatted context chunks
    
    API->>LLM: Generate response with context + query 
    LLM-->>API: Return response
    API-->>User: Display response
```

The search method in `ClassicRAG` is responsible for:
1. Storing the original question
2. Optionally rephrasing the query for better context
3. Retrieving relevant chunks from the vector store
4. Formatting the results with metadata

Sources: [application/retriever/classic_rag.py:8-121]()

### 3.3 Query Rephrasing

An important feature of the retrieval system is the ability to rephrase follow-up questions into standalone queries:

```python
def _rephrase_query(self):
    if (
        not self.original_question
        or not self.chat_history
        or self.chat_history == []
    ):
        return self.original_question

    prompt = f"""Given the following conversation history:
    {self.chat_history}

    Rephrase the following user question to be a standalone search query 
    that captures all relevant context from the conversation:
    """

    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": self.original_question},
    ]

    try:
        rephrased_query = self.llm.gen(model=self.gpt_model, messages=messages)
        print(f"Rephrased query: {rephrased_query}")
        return rephrased_query if rephrased_query else self.original_question
    except Exception as e:
        print(f"Error rephrasing query: {e}")
        return self.original_question
```

This helps maintain context across a multi-turn conversation, improving retrieval quality for follow-up questions.

Sources: [application/retriever/classic_rag.py:50-76]()

### 3.4 Alternative Retrievers

Besides the classic vector retrieval, DocsGPT supports web search retrievers:

1. **DuckDuckGo Retriever** - Uses DuckDuckGoSearchAPIWrapper to fetch web results
2. **Brave Search Retriever** - Uses BraveSearch to fetch web results

Both follow the same interface pattern as `ClassicRAG` but source information from the web instead of vector stores.

Sources: [application/retriever/duckduck_search.py:9-111](), [application/retriever/brave_search.py:10-112]()

## 4. LLM Integration for Response Generation

### 4.1 LLM Abstraction Layer

DocsGPT uses a robust abstraction layer to interface with various LLM providers:

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +token_usage
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
        +supports_tools()
        #_supports_tools()
        +get_supported_attachment_types()
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    class LLMCreator {
        +llms: Dict
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    LLMCreator ..> BaseLLM : creates
```

The `LLMCreator` class uses a factory pattern to instantiate the appropriate LLM implementation based on the requested type.

Sources: [application/llm/base.py:7-67](), [application/llm/llm_creator.py:13-35]()

### 4.2 Token Usage Tracking

DocsGPT tracks token usage for analytics and quota management:

```mermaid
flowchart TD
    GenMethod["gen() method"] -->|"Decorated by"| GenTokenUsage["gen_token_usage decorator"]
    StreamMethod["gen_stream() method"] -->|"Decorated by"| StreamTokenUsage["stream_token_usage decorator"]
    
    GenTokenUsage --> CountPrompt["Count prompt tokens"]
    GenTokenUsage --> GenerateResponse["Generate response"]
    GenerateResponse --> CountGenerated["Count generated tokens"]
    CountGenerated --> UpdateUsage["update_token_usage()"]
    
    StreamTokenUsage --> CountPrompt
    StreamTokenUsage --> StreamResponse["Stream response"]
    StreamResponse --> AccumulateTokens["Accumulate tokens"]
    AccumulateTokens --> UpdateUsage
    
    UpdateUsage --> MongoDB[("MongoDB\nusage_collection")]
```

This system uses decorators to track token usage without modifying the core LLM interface implementation.

Sources: [application/usage.py:12-64](), [application/utils.py:18-36]()

## 5. End-to-End RAG Process

When a user interacts with DocsGPT, the complete RAG process flows as follows:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant ClassicRAG
    participant VectorStore
    participant LLM
    
    User->>Frontend: Upload Document
    Frontend->>API: POST /api/upload
    API->>Celery: Process Document
    Celery->>VectorStore: Store Embeddings
    Celery-->>API: Confirm Completion
    API-->>Frontend: Document Ready
    
    User->>Frontend: Ask Question
    Frontend->>API: POST /api/generate
    API->>ClassicRAG: Initialize with source
    
    alt Has Conversation History
        ClassicRAG->>LLM: Rephrase Query
        LLM-->>ClassicRAG: Standalone Query
    end
    
    ClassicRAG->>VectorStore: Search for Relevant Chunks
    VectorStore-->>ClassicRAG: Return Matching Documents
    ClassicRAG-->>API: Return Document Context
    
    API->>LLM: Generate Response with Context
    
    loop Stream Response
        LLM-->>API: Stream Token
        API-->>Frontend: Stream Token
        Frontend-->>User: Display Token
    end
    
    API->>MongoDB: Record Token Usage
```

This end-to-end process allows DocsGPT to deliver accurate, contextual responses based on user-provided documents.

Sources: [application/worker.py](), [application/retriever/classic_rag.py](), [application/llm/base.py]()

## 6. Performance and Scaling Considerations

### 6.1 Chunking Strategy

The chunking strategy is critical to RAG system performance:

- **Small chunks**: Improve precision but may lack context
- **Large chunks**: Provide more context but can introduce noise
- **DocsGPT default**: MIN_TOKENS=150, MAX_TOKENS=1250

The chunking parameters can be adjusted in the `worker.py` file to optimize for different document types and use cases.

Sources: [application/worker.py:26-28](), [application/worker.py:156-163]()

### 6.2 Vector Store Selection

Each vector store has different characteristics:

| Vector Store | Strengths | Considerations |
|--------------|-----------|----------------|
| FAISS | Simple setup, works without external services | Limited scaling, no distributed search |
| Elasticsearch | Powerful search, scales horizontally | Requires Elasticsearch setup |
| MongoDB | Integrated with document storage, Atlas Vector Search | Requires MongoDB setup |

The vector store can be configured via environment variables in the system settings.

Sources: [application/vectorstore/faiss.py](), [application/vectorstore/elasticsearch.py](), [application/vectorstore/mongodb.py]()

## Summary

The RAG system in DocsGPT integrates document ingestion, vector storage, context retrieval, and LLM response generation into a cohesive pipeline. This architecture enables accurate, contextual responses by retrieving relevant information from user-provided documents before generating answers. The modularity of the system allows for different vector stores, LLM providers, and retrieval strategies to be used interchangeably.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/index.css](frontend/src/index.css)

</details>



This page provides a technical overview of the core components that make up the DocsGPT system. It explains the main building blocks of both frontend and backend, their responsibilities, and how they interact with each other. For installation instructions, see [Installation and Setup](#1.2). For a higher-level system architecture overview, see [System Architecture](#2).

## Component Overview

DocsGPT is composed of several key components that work together to provide document retrieval, conversation management, and AI-powered responses. The following diagram illustrates the main components and their relationships:

```mermaid
graph TD
    subgraph "Frontend Components"
        UI["Conversation UI"]
        Nav["Navigation System"]
        Settings["Settings Panel"]
        Upload["Document Upload"]
    end
    
    subgraph "Backend Components"
        API["Flask API Server"]
        RAG["RAG System"]
        subgraph "Retriever System"
            CR["Classic RAG"]
            DS["DuckDuck Search"]
            BS["Brave Search"]
        end
        LLM["LLM Abstraction Layer"]
    end
    
    subgraph "Storage"
        MongoDB[(MongoDB)]
        VectorStore["Vector Stores<br>(FAISS/Elasticsearch/MongoDB)"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br>(OpenAI, Google, Anthropic, etc.)"]
    end
    
    UI --> API
    Nav --> API
    Settings --> API
    Upload --> API
    
    API --> RAG
    RAG --> Retriever
    Retriever --> CR
    Retriever --> DS
    Retriever --> BS
    
    CR --> VectorStore
    RAG --> LLM
    LLM --> LLMProviders
    
    API --> MongoDB
```

Sources: [application/api/answer/routes.py:1-654](). [application/retriever/classic_rag.py:1-122](), [application/retriever/duckduck_search.py:1-112](), [application/retriever/brave_search.py:1-113]()

## Frontend Components

The frontend of DocsGPT is built with React, TypeScript, and Vite. It provides an intuitive interface for users to interact with the system, manage documents, and have AI-powered conversations.

### Conversation Interface

The conversation interface is the central component where users interact with the AI. It consists of several key parts:

1. **Conversation Component**: Manages the overall conversation state, handles question submissions, and coordinates with other components.
   - Implemented in [frontend/src/conversation/Conversation.tsx](). 
   - Uses Redux for state management through `conversationSlice`.

2. **ConversationBubble Component**: Renders individual messages in the conversation, including user questions, AI responses, sources, and feedback controls.
   - Implemented in [frontend/src/conversation/ConversationBubble.tsx]().
   - Handles rendering of markdown, code highlighting, math formulas, and tables.

3. **MessageInput Component**: Provides the input field for users to type their questions.

```mermaid
classDiagram
    class Conversation {
        -queries: Query[]
        -status: string
        -conversationId: string
        +handleQuestion(question, isRetry, index)
        +handleFeedback(query, feedback, index)
        +handleQuestionSubmission()
        +resetConversation()
    }
    
    class ConversationBubble {
        -message: string
        -type: MESSAGE_TYPE
        -feedback?: FEEDBACK
        -sources?: Source[]
        -toolCalls?: ToolCall[]
        +handleFeedback(feedback)
    }
    
    class MessageInput {
        -value: string
        -onChange(e)
        -onSubmit()
        -loading: boolean
    }
    
    class ConversationMessages {
        -queries: Query[]
        -status: string
        +handleQuestion()
        +handleFeedback()
    }
    
    Conversation --> ConversationMessages
    Conversation --> MessageInput
    ConversationMessages --> ConversationBubble
```

Sources: [frontend/src/conversation/Conversation.tsx:1-296](), [frontend/src/conversation/ConversationBubble.tsx:1-800]()

### Navigation System

The Navigation component provides the sidebar for navigating between different sections of the application, managing conversations, and accessing agents:

1. **Navigation Bar**: Shows the main navigation options, including recent conversations, agents, and settings.
   - Implemented in [frontend/src/Navigation.tsx]().
   - Handles conversation selection, deletion, and creation of new chats.

2. **Agent Management**: Provides access to AI agents that can perform specialized tasks.

```mermaid
graph TD
    subgraph "Navigation Component"
        NavMain["Navigation"]
        ConvList["Conversation List"]
        AgentList["Agents List"]
        SettingsNav["Settings Navigation"]
    end
    
    subgraph "Main Content"
        Conv["Conversation"]
        Settings["Settings Panel"]
        Agents["Agents Management"]
    end
    
    NavMain --> ConvList
    NavMain --> AgentList
    NavMain --> SettingsNav
    
    ConvList -- "Select Conversation" --> Conv
    AgentList -- "Select Agent" --> Conv
    SettingsNav -- "Navigate" --> Settings
```

Sources: [frontend/src/Navigation.tsx:1-521]()

## Backend Components

The backend of DocsGPT is built with Flask and provides the API endpoints, core RAG functionality, and integrations with various external services.

### Flask API Server

The Flask API server provides the endpoints for:

1. **Answer Generation**: Handles user questions and generates AI responses.
   - Main endpoint: `/stream` - Implemented in [application/api/answer/routes.py:366-541]()
   - Takes user questions, retrieves relevant document chunks, and generates AI responses

2. **User Operations**: Manages user-related operations like conversation management and document uploads.
   - Implemented in [application/api/user/routes.py]()
   - Endpoints for managing conversations, documents, and feedback

```mermaid
flowchart TD
    Client["Client"]
    
    subgraph "API Endpoints"
        StreamEndpoint["/stream"]
        AnswerEndpoint["/api/answer"]
        ConversationEndpoints["/api/get_conversations<br>/api/get_single_conversation<br>/api/update_conversation_name"]
        FeedbackEndpoint["/api/feedback"]
        UploadEndpoints["/api/upload<br>/api/remote"]
        SourcesEndpoints["/api/sources<br>/api/sources/paginated"]
    end
    
    Client --> StreamEndpoint
    Client --> AnswerEndpoint
    Client --> ConversationEndpoints
    Client --> FeedbackEndpoint
    Client --> UploadEndpoints
    Client --> SourcesEndpoints
    
    StreamEndpoint --> CompleteStream["complete_stream()"]
    AnswerEndpoint --> AgentCreator["AgentCreator.create_agent()"]
    
    CompleteStream --> RetrieverCreator["RetrieverCreator.create_retriever()"]
    CompleteStream --> SaveConversation["save_conversation()"]
    
    AgentCreator --> RetrieverCreator
```

Sources: [application/api/answer/routes.py:1-654](), [application/api/user/routes.py:1-800]()

### RAG System Components

The Retrieval-Augmented Generation (RAG) system is a core component that enables AI responses to be grounded in document content:

1. **Retrievers**: Different implementations for retrieving relevant document chunks.
   - `ClassicRAG`: Uses vector store for semantic search ([application/retriever/classic_rag.py]())
   - `DuckDuckSearch`: Uses the DuckDuckGo search API ([application/retriever/duckduck_search.py]())
   - `BraveRetSearch`: Uses the Brave search API ([application/retriever/brave_search.py]())

2. **Vector Store Integration**: Manages embeddings and vector search.
   - Abstract via `VectorCreator` to support FAISS, Elasticsearch, and MongoDB

```mermaid
classDiagram
    class BaseRetriever {
        <<abstract>>
        +search(query: string)
        +gen()
        +get_params()
    }
    
    class ClassicRAG {
        -vectorstore: string
        -question: string
        -chat_history: list
        -prompt: string
        -chunks: int
        +_rephrase_query()
        +_get_data()
        +search(query: string)
    }
    
    class DuckDuckSearch {
        -question: string
        -source: dict
        -chat_history: list
        -prompt: string
        -chunks: int
        +_get_data()
        +search(query: string)
        +gen()
    }
    
    class BraveRetSearch {
        -question: string
        -source: dict
        -chat_history: list
        -prompt: string
        -chunks: int
        +_get_data()
        +search(query: string)
        +gen()
    }
    
    BaseRetriever <|-- ClassicRAG
    BaseRetriever <|-- DuckDuckSearch
    BaseRetriever <|-- BraveRetSearch
```

Sources: [application/retriever/classic_rag.py:1-122](), [application/retriever/duckduck_search.py:1-112](), [application/retriever/brave_search.py:1-113]()

### LLM Integration System

The LLM Integration System provides a unified interface to multiple Large Language Model providers:

1. **BaseLLM**: Abstract base class defining the interface for all LLM implementations.
   - Implemented in [application/llm/base.py]()
   - Defines core methods like `gen()` and `gen_stream()`

2. **LLM Implementations**: Concrete implementations for various LLM providers.
   - OpenAI, Google, Anthropic, HuggingFace, etc.

3. **LLMCreator**: Factory class for creating LLM instances.
   - Implemented in [application/llm/llm_creator.py]()
   - Creates the appropriate LLM implementation based on configuration

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
    }
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    class OpenAILLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class GoogleLLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class AnthropicLLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    LLMCreator --> BaseLLM : creates
```

Sources: [application/llm/base.py:1-67](), [application/llm/llm_creator.py:1-36]()

## Data Storage Components

DocsGPT uses MongoDB for persistent storage and various vector stores for document embeddings and semantic search.

### MongoDB Collections

The system uses several MongoDB collections to store different types of data:

1. **conversations**: Stores user conversations with the AI.
2. **sources**: Stores metadata about document sources.
3. **prompts**: Stores custom prompts for different use cases.
4. **feedback**: Stores user feedback on AI responses.
5. **agents**: Stores agent configurations.
6. **token_usage**: Tracks token usage for API calls.
7. **shared_conversations**: Stores conversations that have been shared.
8. **user_logs**: Stores user activity logs.
9. **user_tools**: Stores user-defined tools.

```mermaid
erDiagram
    conversations {
        ObjectID _id
        string user
        datetime date
        string name
        array queries
        string agent_id
    }
    
    sources {
        ObjectID _id
        string user
        string name
        datetime date
        string retriever
        int tokens
    }
    
    agents {
        ObjectID _id
        string user
        string name
        string key
        string type
        DBRef source
        datetime last_used_at
    }
    
    token_usage {
        ObjectID _id
        string user_id
        string api_key
        int prompt_tokens
        int generated_tokens
        datetime timestamp
    }
    
    conversations ||--o{ agents : uses
    agents ||--o{ sources : references
```

Sources: [application/api/user/routes.py:25-35](), [application/api/answer/routes.py:25-32](), [application/core/mongo_db.py:1-25]()

### Vector Stores

Vector stores are used to store document embeddings for semantic search:

1. **FAISS**: Default vector store implementation for local deployments.
2. **Elasticsearch**: Alternative vector store for scalable deployments.
3. **MongoDB**: Vector store implementation using MongoDB's vector search capabilities.

```mermaid
graph TD
    subgraph "Document Processing"
        Upload["Upload Component"]
        IngestWorker["Ingest Worker"]
    end
    
    subgraph "Vector Stores"
        FAISS["FAISS Vector Store"]
        Elasticsearch["Elasticsearch"]
        MongoVectors["MongoDB Vector Collection"]
    end
    
    subgraph "Retrieval"
        ClassicRAG["ClassicRAG Retriever"]
    end
    
    Upload --> IngestWorker
    IngestWorker --> FAISS
    IngestWorker --> Elasticsearch
    IngestWorker --> MongoVectors
    
    ClassicRAG --> FAISS
    ClassicRAG --> Elasticsearch
    ClassicRAG --> MongoVectors
```

Sources: [application/retriever/classic_rag.py:78-101](), [application/api/user/routes.py:70-82]()

## State Management

DocsGPT uses Redux for state management in the frontend:

1. **conversationSlice**: Manages conversation state, including queries, responses, and conversation ID.
2. **preferenceSlice**: Manages user preferences, including API keys, selected documents, and UI settings.
3. **sharedConversationSlice**: Manages shared conversation state.

```mermaid
flowchart TD
    subgraph "Redux Store"
        conversation["conversationSlice<br>- queries<br>- status<br>- conversationId"]
        preference["preferenceSlice<br>- apiKey<br>- selectedDocs<br>- conversations<br>- token<br>- agents"]
        shared["sharedConversationSlice<br>- queries<br>- status"]
    end
    
    subgraph "Components"
        Conv["Conversation"]
        Nav["Navigation"]
        Settings["Settings"]
    end
    
    Conv <--> conversation
    Conv --> preference
    Nav <--> preference
    Nav --> conversation
    Settings <--> preference
```

Sources: [frontend/src/preferences/preferenceSlice.ts:1-190](), [frontend/src/store.ts:1-66](), [frontend/src/preferences/preferenceApi.ts:1-126]()

## Component Styling

DocsGPT uses Tailwind CSS for styling components:

1. **Tailwind Config**: Defines custom colors and extensions to the base Tailwind functionality.
   - Implemented in [frontend/tailwind.config.cjs]()

2. **Global Styles**: Global CSS styles defined in [frontend/src/index.css]()

3. **Component-Specific Styles**: Tailwind classes applied directly in component JSX.

The styling system uses a combination of:
- Light and dark mode support
- Responsive design for different screen sizes
- Custom color palette for consistent branding

```mermaid
graph TD
    TC["tailwind.config.cjs<br>Custom theme configuration"]
    GS["index.css<br>Global styles"]
    
    subgraph "Component Styling"
        InlineClasses["Inline Tailwind Classes"]
        DarkMode["Dark Mode Toggle"]
        Responsive["Responsive Breakpoints"]
    end
    
    TC --> InlineClasses
    GS --> InlineClasses
    GS --> DarkMode
    TC --> Responsive
```

Sources: [frontend/tailwind.config.cjs:1-87](), [frontend/src/index.css:1-562]()

## Integration Points

DocsGPT provides several integration points for extending functionality:

1. **LLM Provider Integration**: Add new LLM providers by implementing the `BaseLLM` interface.
2. **Retriever Integration**: Add new retrieval methods by implementing the `BaseRetriever` interface.
3. **Vector Store Integration**: Support additional vector stores through the `VectorCreator`.
4. **API Key Management**: Integration with external services via API keys.

This modular architecture allows DocsGPT to be extended and customized for different use cases and environments.

Sources: [application/llm/base.py:1-67](), [application/llm/llm_creator.py:1-36](), [application/usage.py:1-65](), [application/utils.py:1-112]()

---

# Page: Conversation Interface

# Conversation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/assets/sources.svg](frontend/src/assets/sources.svg)
- [frontend/src/components/MessageInput.tsx](frontend/src/components/MessageInput.tsx)
- [frontend/src/components/Sidebar.tsx](frontend/src/components/Sidebar.tsx)
- [frontend/src/components/SourcesPopup.tsx](frontend/src/components/SourcesPopup.tsx)
- [frontend/src/components/ToolsPopup.tsx](frontend/src/components/ToolsPopup.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/ConversationTile.tsx](frontend/src/conversation/ConversationTile.tsx)
- [frontend/src/conversation/SharedConversation.tsx](frontend/src/conversation/SharedConversation.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/conversation/sharedConversationSlice.ts](frontend/src/conversation/sharedConversationSlice.ts)
- [frontend/src/index.css](frontend/src/index.css)
- [frontend/src/modals/ShareConversationModal.tsx](frontend/src/modals/ShareConversationModal.tsx)

</details>



## Purpose and Scope

The Conversation Interface is the primary user-facing component for interacting with DocsGPT's AI assistant. This page documents the UI components, state management, and rendering logic that enable real-time chat conversations with streaming responses, source citations, tool execution visibility, and advanced markdown rendering.

For information about the message input system (text entry, file attachments, source/tool selection), see [Message Input System](#3.2). For details on agent configuration that determines conversation behavior, see [Agent Management System](#3.3). For programmatic conversation access and public sharing mechanics, see [Shared Conversations](#3.5).

---

## Component Hierarchy

The conversation interface is structured as a hierarchical set of React components with Redux state management:

```mermaid
graph TB
    Conversation["Conversation<br/>(Conversation.tsx)"]
    SharedConversation["SharedConversation<br/>(SharedConversation.tsx)"]
    ConversationMessages["ConversationMessages<br/>(ConversationMessages.tsx)"]
    ConversationBubble["ConversationBubble<br/>(ConversationBubble.tsx)"]
    Hero["Hero<br/>(Hero.tsx)"]
    MessageInput["MessageInput<br/>(MessageInput.tsx)"]
    ToolCalls["ToolCalls<br/>(inline component)"]
    Thought["Thought<br/>(inline component)"]
    AllSources["AllSources<br/>(inline component)"]
    Sidebar["Sidebar<br/>(Sidebar.tsx)"]
    ReactMarkdown["ReactMarkdown<br/>(react-markdown)"]
    MermaidRenderer["MermaidRenderer<br/>(MermaidRenderer.tsx)"]
    
    Conversation --> ConversationMessages
    Conversation --> MessageInput
    SharedConversation --> ConversationMessages
    SharedConversation --> MessageInput
    
    ConversationMessages --> Hero
    ConversationMessages --> ConversationBubble
    
    ConversationBubble --> ToolCalls
    ConversationBubble --> Thought
    ConversationBubble --> AllSources
    ConversationBubble --> ReactMarkdown
    ConversationBubble --> MermaidRenderer
    ConversationBubble --> Sidebar
    
    Sidebar --> AllSources
```

**Sources:** [frontend/src/conversation/Conversation.tsx:1-198](), [frontend/src/conversation/SharedConversation.tsx:1-191](), [frontend/src/conversation/ConversationMessages.tsx:1-241](), [frontend/src/conversation/ConversationBubble.tsx:1-797]()

---

## State Management Architecture

Conversations are managed through Redux slices that coordinate streaming updates, query history, and conversation metadata:

```mermaid
graph LR
    subgraph "Redux Store"
        conversationSlice["conversationSlice<br/>queries[], status, conversationId"]
        sharedConversationSlice["sharedConversationSlice<br/>queries[], apiKey, identifier"]
        preferenceSlice["preferenceSlice<br/>selectedDocs, selectedAgent, token"]
        uploadSlice["uploadSlice<br/>attachments[]"]
    end
    
    subgraph "Actions"
        addQuery["addQuery"]
        fetchAnswer["fetchAnswer (thunk)"]
        updateStreamingQuery["updateStreamingQuery"]
        updateStreamingSource["updateStreamingSource"]
        updateThought["updateThought"]
        updateToolCall["updateToolCall"]
        raiseError["raiseError"]
    end
    
    subgraph "Components"
        Conversation["Conversation"]
        ConversationBubble["ConversationBubble"]
    end
    
    Conversation -->|dispatch| addQuery
    Conversation -->|dispatch| fetchAnswer
    fetchAnswer -->|streaming events| updateStreamingQuery
    fetchAnswer -->|streaming events| updateStreamingSource
    fetchAnswer -->|streaming events| updateThought
    fetchAnswer -->|streaming events| updateToolCall
    fetchAnswer -->|on error| raiseError
    
    conversationSlice -->|selectQueries| ConversationBubble
    conversationSlice -->|selectStatus| Conversation
    preferenceSlice -->|selectSelectedDocs| Conversation
    uploadSlice -->|selectCompletedAttachments| Conversation
```

| State Slice | Key Properties | Purpose |
|------------|---------------|---------|
| `conversationSlice` | `queries`, `status`, `conversationId` | Main conversation state for authenticated users |
| `sharedConversationSlice` | `queries`, `apiKey`, `identifier` | State for publicly shared conversations |
| `preferenceSlice` | `selectedDocs`, `selectedAgent`, `chunks`, `token` | User preferences that affect query behavior |
| `uploadSlice` | `attachments` | File attachment state during message composition |

**Sources:** [frontend/src/conversation/conversationSlice.ts:17-21](), [frontend/src/conversation/sharedConversationSlice.ts:16-29](), [frontend/src/conversation/Conversation.tsx:36-42]()

---

## Message Types and Query Structure

The conversation interface renders three distinct message types, each with specific visual treatments:

```mermaid
graph TB
    Query["Query<br/>{prompt, response, feedback,<br/>thought, sources, tool_calls,<br/>error, attachments}"]
    
    QuestionBubble["QUESTION Bubble<br/>User message with avatar,<br/>gradient background,<br/>collapsible long text,<br/>edit functionality"]
    
    AnswerBubble["ANSWER Bubble<br/>AI response with avatar,<br/>streaming updates,<br/>markdown rendering,<br/>sources & tool calls"]
    
    ErrorBubble["ERROR Bubble<br/>Error message with<br/>red background,<br/>retry button"]
    
    Query -->|type: QUESTION| QuestionBubble
    Query -->|type: ANSWER| AnswerBubble
    Query -->|type: ERROR| ErrorBubble
    
    AnswerBubble --> Sources["Sources Display<br/>Max 3 preview cards<br/>+ 'View More' button"]
    AnswerBubble --> ToolCallsDisplay["Tool Calls Accordion<br/>Collapsible with<br/>arguments & responses"]
    AnswerBubble --> ThoughtDisplay["Thought Section<br/>Collapsible reasoning<br/>with markdown"]
    AnswerBubble --> FeedbackButtons["Feedback Buttons<br/>Like/Dislike with<br/>visual state"]
```

**Message Type Definitions:**

| Type | Properties | Visual Treatment |
|------|-----------|-----------------|
| `QUESTION` | `prompt`, `attachments` | Gradient purple background, right-aligned, user avatar, edit icon on hover |
| `ANSWER` | `response`, `thought`, `sources`, `tool_calls`, `feedback` | Gray background, left-aligned, AI avatar, action buttons (copy, speak, like/dislike) |
| `ERROR` | `error` | Red background, retry button, error message display |

**Sources:** [frontend/src/conversation/conversationModels.ts:3-6](), [frontend/src/conversation/conversationModels.ts:40-53](), [frontend/src/conversation/ConversationBubble.tsx:45-65]()

---

## Streaming Response Architecture

The conversation interface uses Server-Sent Events (SSE) to stream responses incrementally, with distinct event types for different content updates:

```mermaid
sequenceDiagram
    participant User
    participant MessageInput
    participant conversationSlice
    participant fetchAnswer
    participant BackendAPI
    participant ConversationBubble
    
    User->>MessageInput: Type message & submit
    MessageInput->>conversationSlice: dispatch(addQuery)
    MessageInput->>conversationSlice: dispatch(fetchAnswer)
    
    conversationSlice->>fetchAnswer: Async thunk executes
    fetchAnswer->>BackendAPI: POST /api/answer (streaming)
    
    loop Streaming Events
        BackendAPI-->>fetchAnswer: SSE event {type, data}
        
        alt type === 'id'
            fetchAnswer->>conversationSlice: updateConversationId
        else type === 'thought'
            fetchAnswer->>conversationSlice: updateThought (append)
        else type === 'source'
            fetchAnswer->>conversationSlice: updateStreamingSource
        else type === 'tool_call'
            fetchAnswer->>conversationSlice: updateToolCall
        else type === 'answer'
            fetchAnswer->>conversationSlice: updateStreamingQuery (append)
        else type === 'error'
            fetchAnswer->>conversationSlice: raiseError
        else type === 'end'
            fetchAnswer->>conversationSlice: setStatus('idle')
        end
        
        conversationSlice-->>ConversationBubble: State update
        ConversationBubble->>ConversationBubble: Re-render
    end
```

**Event Type Handling:**

The streaming logic processes events from the backend and dispatches corresponding Redux actions:

| Event Type | Redux Action | Purpose |
|-----------|-------------|---------|
| `id` | `updateConversationId` | Set conversation ID for persistence |
| `thought` | `updateThought` | Append reasoning process text |
| `source` | `updateStreamingSource` | Replace sources array with citations |
| `tool_call` | `updateToolCall` | Update or add tool execution info |
| `answer` | `updateStreamingQuery` | Append response text incrementally |
| `error` | `raiseError` | Display error and allow retry |
| `end` | `setStatus('idle')` | Mark streaming complete |

**Sources:** [frontend/src/conversation/conversationSlice.ts:54-160](), [frontend/src/conversation/conversationSlice.ts:248-273](), [frontend/src/conversation/conversationSlice.ts:281-327]()

---

## Source Citations Display

Sources are displayed as clickable cards with preview text and optional external links:

```mermaid
graph TB
    SourcesSection["Sources Section<br/>(if sources.length > 0)"]
    
    PreviewCards["Preview Cards (max 3)<br/>Hoverable with tooltip,<br/>clickable if external link"]
    
    ViewMoreCard["'View More' Card<br/>(if sources.length > 3)<br/>Opens sidebar"]
    
    Sidebar["Sidebar Component<br/>Scrollable list of all sources,<br/>full text display"]
    
    SourceCard["Source Card<br/>{title, text, link}"]
    
    SourcesSection --> PreviewCards
    SourcesSection --> ViewMoreCard
    ViewMoreCard -->|onClick| Sidebar
    Sidebar --> SourceCard
    
    PreviewCards --> SourceCard
```

**Source Card Structure:**

Each source object contains:
- `title`: Document or page title (displayed truncated)
- `text`: Excerpt from the relevant section (displayed in card and tooltip)
- `link`: URL or "local" for local documents

**Display Logic:**

1. First 3 sources shown as preview cards
2. Hover shows full text in tooltip
3. Click opens external link (if `link !== 'local'`)
4. Additional sources accessible via "View More" button that opens sidebar
5. Sources icon with gradient coloring from [frontend/src/assets/sources.svg:1-26]()

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:281-378](), [frontend/src/conversation/ConversationBubble.tsx:613-691](), [frontend/src/components/Sidebar.tsx:1-55]()

---

## Tool Calls Visualization

Tool execution is displayed in collapsible accordions showing arguments, responses, and execution status:

```mermaid
graph TB
    ToolCallsSection["Tool Calls Section<br/>(collapsible header)"]
    
    ToolCallAccordion["Accordion per Tool Call<br/>{tool_name}-{action_name}"]
    
    ArgumentsPanel["Arguments Panel<br/>JSON display with copy button"]
    
    ResponsePanel["Response Panel<br/>JSON result or error message"]
    
    StatusIndicator["Status Indicator"]
    
    ToolCallsSection --> ToolCallAccordion
    ToolCallAccordion --> ArgumentsPanel
    ToolCallAccordion --> ResponsePanel
    ResponsePanel --> StatusIndicator
    
    StatusIndicator -->|pending| Spinner["Spinner Animation"]
    StatusIndicator -->|completed| SuccessJSON["JSON Result Display"]
    StatusIndicator -->|error| ErrorMessage["Red Error Text"]
```

**Tool Call Type Structure:**

```typescript
{
  tool_name: string,          // e.g., "web_search"
  action_name: string,        // e.g., "search_web_action"
  arguments: object,          // Input parameters as JSON
  result?: object,            // Output data (if completed)
  error?: string,             // Error message (if failed)
  status: 'pending' | 'completed' | 'error',
  call_id: string            // Unique identifier
}
```

**Display Features:**
- Collapsible chevron icon to toggle visibility
- Each tool call in separate accordion
- Arguments and response in separate panels with copy buttons
- Monospaced font (IBMPlexMono-Medium) for JSON
- Color-coded status: pending (spinner), completed (normal), error (red)

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:694-797](), [frontend/src/conversation/types.ts:1-10](), [frontend/src/conversation/conversationSlice.ts:309-327]()

---

## Thought Process Display

The "thought" section displays the AI's reasoning process in a collapsible section with markdown support:

**Component Structure:**

```mermaid
graph LR
    ThoughtHeader["Thought Header<br/>Cloud icon + 'Reasoning' label<br/>Chevron toggle"]
    
    ThoughtContent["Thought Content<br/>Gray rounded container<br/>ReactMarkdown rendering"]
    
    ThoughtHeader -->|isThoughtOpen: true| ThoughtContent
    
    ThoughtContent --> MarkdownFeatures["Markdown Features<br/>Code blocks, LaTeX,<br/>syntax highlighting"]
```

**Streaming Behavior:**

The thought text is streamed incrementally similar to the main response:
1. Backend sends `{type: 'thought', thought: 'partial text'}`
2. Redux action `updateThought` appends to existing thought string
3. Component re-renders with updated text
4. Default state: open (user can collapse)

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:799-897](), [frontend/src/conversation/conversationSlice.ts:281-296]()

---

## Advanced Markdown Rendering

The conversation interface renders rich markdown content with multiple extensions and custom component overrides:

```mermaid
graph TB
    MessageContent["Message Content<br/>(response string)"]
    
    Preprocessor["LaTeX Preprocessor<br/>Convert \\[ \\] to $$ $$<br/>Convert \\( \\) to $ $"]
    
    MermaidExtractor["Mermaid Diagram Extractor<br/>Split content into segments"]
    
    TextSegment["Text Segment<br/>ReactMarkdown"]
    MermaidSegment["Mermaid Segment<br/>MermaidRenderer"]
    
    MessageContent --> Preprocessor
    Preprocessor --> MermaidExtractor
    MermaidExtractor --> TextSegment
    MermaidExtractor --> MermaidSegment
    
    TextSegment --> CodeBlock["Code Blocks<br/>SyntaxHighlighter<br/>with copy button"]
    TextSegment --> InlineCode["Inline Code<br/>Gray background"]
    TextSegment --> Tables["Tables<br/>Styled with borders"]
    TextSegment --> Lists["Lists<br/>ul/ol with markers"]
    TextSegment --> Math["Math Equations<br/>rehype-katex"]
```

**Markdown Extensions:**

| Plugin | Purpose |
|--------|---------|
| `remarkGfm` | GitHub Flavored Markdown (tables, strikethrough, task lists) |
| `remarkMath` | Parse LaTeX math notation |
| `rehypeKatex` | Render LaTeX equations |

**Custom Component Overrides:**

| Element | Override Behavior |
|---------|------------------|
| `code` | If language detected: syntax-highlighted block with copy button. Else: inline gray badge |
| `table` | Border styling, dark mode support, responsive wrapper |
| `ul`/`ol` | Custom list styling with proper indentation |
| `th`/`td` | Padding and border styling for table cells |

**Code Block Features:**
- Language detection from markdown fence info
- Syntax highlighting using `react-syntax-highlighter` with theme based on dark mode
- Copy button in top-right corner
- Language label in header
- Rounded corners with border

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:231-275](), [frontend/src/conversation/ConversationBubble.tsx:416-525](), [frontend/src/conversation/ConversationBubble.tsx:526-540]()

---

## Mermaid Diagram Rendering

Mermaid diagrams are extracted from markdown and rendered separately to handle streaming updates:

**Extraction Logic:**

```javascript
const regex = /```mermaid\n([\s\S]*?)```/g;
// Splits content into text and mermaid segments
```

**Rendering Flow:**

1. Markdown content is scanned for ` ```mermaid` blocks
2. Each mermaid block is extracted into a separate segment
3. Text segments rendered with ReactMarkdown
4. Mermaid segments rendered with MermaidRenderer component
5. During streaming, MermaidRenderer delays rendering until streaming completes (indicated by `isStreaming` prop)

This separation prevents incomplete diagram syntax from causing render errors during streaming.

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:246-275](), [frontend/src/conversation/ConversationBubble.tsx:526-540](), [frontend/src/components/MermaidRenderer.tsx]()

---

## Feedback Mechanism

Users can provide feedback on AI responses using like/dislike buttons:

```mermaid
graph LR
    ConversationBubble["ConversationBubble<br/>(ANSWER type)"]
    
    FeedbackButtons["Feedback Button Group<br/>Like & Dislike icons"]
    
    handleFeedback["handleFeedback<br/>(passed from parent)"]
    
    updateQuery["Redux: updateQuery<br/>Set feedback property"]
    
    handleSendFeedback["API: handleSendFeedback<br/>POST to backend"]
    
    ConversationBubble --> FeedbackButtons
    FeedbackButtons -->|onClick| handleFeedback
    handleFeedback --> updateQuery
    handleFeedback --> handleSendFeedback
    
    handleSendFeedback -->|success| Backend["Backend stores feedback"]
    handleSendFeedback -->|failure retry| handleSendFeedback
    handleSendFeedback -->|final failure| updateQuery
```

**Feedback State:**

| Value | Meaning | Visual Indicator |
|-------|---------|-----------------|
| `'LIKE'` | User liked response | Filled like icon with purple stroke |
| `'DISLIKE'` | User disliked response | Filled dislike icon with red stroke |
| `null` | No feedback given | Outline icons in gray |

**Feedback Flow:**
1. User clicks like/dislike button
2. Optimistically update UI state
3. Send feedback to backend API
4. If API call fails, retry once
5. If both attempts fail, revert to previous state

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:560-606](), [frontend/src/conversation/Conversation.tsx:91-113](), [frontend/src/conversation/conversationHandlers.ts:100-125]()

---

## Message Actions

Each message bubble provides contextual actions based on message type and state:

**Question Bubble Actions:**

```mermaid
graph LR
    QuestionBubble["Question Bubble"]
    
    EditButton["Edit Button<br/>(hover visible)"]
    
    EditMode["Edit Mode<br/>Textarea with<br/>Update/Cancel buttons"]
    
    QuestionBubble -->|hover| EditButton
    EditButton -->|onClick| EditMode
    EditMode -->|Update| handleUpdatedQuestionSubmission["handleUpdatedQuestion<br/>Submission"]
    EditMode -->|Cancel| QuestionBubble
```

**Answer Bubble Actions (non-streaming):**

| Action | Icon | Functionality |
|--------|------|---------------|
| Copy | Copy icon | Copy response text to clipboard |
| Speak | Speaker icon | Text-to-speech playback |
| Like | Thumbs up | Positive feedback |
| Dislike | Thumbs down | Negative feedback |

**Error Bubble Actions:**

| Action | Purpose |
|--------|---------|
| Retry | Re-execute failed query with same prompt |

**Edit Question Flow:**

1. User clicks edit icon on question bubble
2. Bubble transforms into textarea with existing prompt
3. User modifies text
4. On "Update": dispatches `resendQuery` with updated prompt and index
5. Conversation re-executes from that point, discarding subsequent messages

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:89-227](), [frontend/src/conversation/ConversationBubble.tsx:544-611](), [frontend/src/conversation/ConversationMessages.tsx:161-177]()

---

## Scroll Behavior and Auto-Scroll

The conversation container implements intelligent scroll management with user interruption detection:

```mermaid
stateDiagram-v2
    [*] --> AutoScroll: Initial state
    
    AutoScroll --> UserInterrupted: User scrolls/wheels<br/>during loading
    
    UserInterrupted --> AutoScroll: Status changes to idle
    
    AutoScroll --> AtBottom: scrollHeight - scrollTop<br/>< SCROLL_THRESHOLD
    
    AtBottom --> ShowScrollButton: User scrolls up
    ShowScrollButton --> AtBottom: User clicks<br/>scroll button
    
    note right of AutoScroll
        scrollConversationToBottom()
        called on new messages
    end note
    
    note right of UserInterrupted
        setUserInterruptedScroll(true)
        prevents auto-scroll
    end note
```

**Scroll Logic:**

1. **Auto-scroll during streaming**: Scroll to bottom on each content update
2. **User interruption detection**: If user scrolls/wheels while `status === 'loading'`, set `userInterruptedScroll = true`
3. **Scroll button visibility**: Show "scroll to bottom" button when not at bottom
4. **Reset on idle**: When streaming completes (`status === 'idle'`), reset `userInterruptedScroll`

**Scroll Behavior Differences:**

| Condition | Scroll Type | Behavior |
|-----------|------------|----------|
| `status === 'idle'` | Smooth | `scrollTo({ behavior: 'smooth' })` |
| `status === 'loading'` | Instant | Direct scrollTop assignment |

**Sources:** [frontend/src/conversation/ConversationMessages.tsx:58-110](), [frontend/src/conversation/ConversationMessages.tsx:67-83]()

---

## Conversation List and Management

Conversations are managed through a sidebar interface with tiles for each conversation:

```mermaid
graph TB
    ConversationList["Conversation List<br/>(Navigation sidebar)"]
    
    ConversationTile["ConversationTile<br/>(ConversationTile.tsx)"]
    
    ContextMenu["Context Menu<br/>Share, Rename, Delete"]
    
    ShareModal["ShareConversationModal<br/>Generate public link"]
    
    EditMode["Edit Mode<br/>Inline rename"]
    
    DeleteModal["Confirmation Modal<br/>Delete warning"]
    
    ConversationList --> ConversationTile
    ConversationTile -->|hover/selected| ContextMenu
    
    ContextMenu -->|Share| ShareModal
    ContextMenu -->|Rename| EditMode
    ContextMenu -->|Delete| DeleteModal
```

**Conversation Tile Features:**

| Feature | Trigger | Behavior |
|---------|---------|----------|
| Select | Click tile | Load conversation messages |
| Rename | Edit from context menu | Inline text input with Enter/Escape handling |
| Share | Share from context menu | Open modal to generate public share link |
| Delete | Delete from context menu | Show confirmation modal, then delete |
| Visual state | Hover/selected | Gray background highlight |

**Context Menu Options:**

1. **Share**: Opens `ShareConversationModal` with options for read-only or promptable sharing
2. **Rename**: Enters inline edit mode with auto-focus
3. **Delete**: Shows confirmation modal with warning message

**Sources:** [frontend/src/conversation/ConversationTile.tsx:1-286](), [frontend/src/modals/ShareConversationModal.tsx:1-170]()

---

## Shared Conversation Feature

Conversations can be shared publicly via unique identifiers with optional prompt capability:

**Sharing Architecture:**

```mermaid
graph TB
    ConversationTile["Conversation Tile<br/>Context menu"]
    
    ShareModal["ShareConversationModal<br/>Configuration UI"]
    
    TogglePromptable["Toggle: Allow Prompting<br/>(read-only vs interactive)"]
    
    SelectSource["Source Dropdown<br/>(if promptable)"]
    
    GenerateLink["Generate Public Link<br/>POST /api/share_conversation"]
    
    PublicURL["Public URL<br/>/share/:identifier"]
    
    SharedConvRoute["SharedConversation Component<br/>(SharedConversation.tsx)"]
    
    ConversationTile -->|Share| ShareModal
    ShareModal --> TogglePromptable
    TogglePromptable -->|enabled| SelectSource
    ShareModal --> GenerateLink
    GenerateLink --> PublicURL
    PublicURL --> SharedConvRoute
```

**Sharing Modes:**

| Mode | User Can | Backend Payload |
|------|----------|----------------|
| Read-only | View conversation history only | `{conversation_id}` |
| Promptable | View history + ask follow-up questions | `{conversation_id, chunks, prompt_id, source}` |

**Promptable Share Configuration:**

When "Allow Prompting" is toggled on, the modal requires:
- **Source selection**: Which document source to use for answers
- **Prompt template**: Inherited from current prompt settings
- **Chunk settings**: Inherited from current chunk settings

These settings are embedded in the share configuration so that public users get consistent behavior.

**SharedConversation Component:**

1. Fetches conversation data via GET `/api/shared_conversation/:identifier`
2. Displays conversation history
3. If `api_key` is present in response (promptable mode):
   - Shows MessageInput for follow-up questions
   - Uses special `fetchSharedAnswer` thunk with embedded API key
4. If no `api_key` (read-only mode):
   - Shows "Try DocsGPT" button linking to home page

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:26-169](), [frontend/src/conversation/SharedConversation.tsx:1-191](), [frontend/src/conversation/sharedConversationSlice.ts:1-304]()

---

## Empty State and Hero Display

When a conversation is empty, the interface displays a hero screen with demo questions:

```mermaid
graph LR
    ConversationMessages["ConversationMessages<br/>queries.length === 0"]
    
    Hero["Hero Component<br/>Logo + Demo questions"]
    
    DemoButton["Demo Question Button<br/>(pre-populated prompts)"]
    
    handleQuestion["handleQuestion<br/>Submit demo query"]
    
    ConversationMessages -->|showHeroOnEmpty: true| Hero
    Hero --> DemoButton
    DemoButton -->|onClick| handleQuestion
```

**Hero Component Elements:**

1. **DocsGPT logo and title**: Large centered branding
2. **Demo questions grid**: 2-4 pre-configured example questions
3. **Question cards**: Each with header and full query text
4. **Responsive layout**: 2 columns on desktop, 1 column on mobile

**Demo Question Structure:**

Each demo is an internationalized object with:
- `header`: Short title for the question
- `query`: Full question text sent to backend

Demo questions are loaded from translation files and are language-specific.

**Sources:** [frontend/src/Hero.tsx:1-57](), [frontend/src/conversation/ConversationMessages.tsx:234-236]()

---

## Visual Theme and Styling

The conversation interface supports both light and dark themes with distinct color schemes:

**Theme-Specific Colors:**

| Element | Light Theme | Dark Theme |
|---------|------------|------------|
| Question bubble | Gradient purple (`medium-purple` to `slate-blue`) | Same gradient |
| Answer bubble | `gray-1000` (#f6f6f6) | `gun-metal` (#2e303e) |
| Error bubble | Light red (#FFE7E7) | Dark red with red border |
| Source cards | `gray-1000` | `gun-metal` |
| Hover states | `#F1F1F1` | `#2C2E3C` |
| Text color | `eerie-black` | `bright-gray` |

**Animations:**

| Animation | Usage | CSS Class |
|-----------|-------|-----------|
| Fade in | Answer bubble entry | `fade-in-bubble` |
| Fade in | General content | `fade-in` |
| Chevron rotation | Collapsible sections | `transform rotate-180` |

**Typography:**

- **Body text**: Inter font, 14-16px
- **Code blocks**: IBMPlexMono-Medium font
- **Headings**: Semi-bold weight

**Sources:** [frontend/src/index.css:8-81](), [frontend/src/index.css:680-705](), [frontend/src/conversation/ConversationBubble.tsx:152-177]()

---

## File Attachments Display

File attachments are shown above question bubbles with visual indicators:

```mermaid
graph LR
    QuestionBubble["Question Bubble"]
    
    AttachmentsSection["Attachments Section<br/>(above message)"]
    
    AttachmentCard["Attachment Card<br/>Icon + filename"]
    
    QuestionBubble --> AttachmentsSection
    AttachmentsSection --> AttachmentCard
    
    AttachmentCard --> DocIcon["Document Icon<br/>(purple background)"]
    AttachmentCard --> FileName["Truncated Filename<br/>(max 150px)"]
```

**Attachment Card Styling:**

- Gray rounded background (`#EFF3F4` light, `#393B3D` dark)
- Purple circle with document icon
- Truncated filename with tooltip showing full name
- Compact size (14px text on desktop)

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:117-138]()

---

## Performance Optimizations

The conversation interface includes several optimizations for smooth rendering during streaming:

**Optimization Techniques:**

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| Request animation frame | Wrap scroll operations | Sync with browser paint cycle |
| Conditional rendering | Only show sources if length > 0 | Reduce DOM nodes |
| Mermaid delay | Wait until `isStreaming: false` | Prevent syntax errors |
| Throttled scroll checks | Use callback refs for scroll events | Reduce event handler calls |
| Lazy tooltip rendering | Only render on hover state | Reduce initial render cost |

**Streaming Performance:**

- Append-only updates for response text (no full text replacement)
- Incremental DOM updates via React's reconciliation
- Smooth scroll disabled during rapid updates (instant scrollTop instead)

**Sources:** [frontend/src/conversation/ConversationMessages.tsx:67-83](), [frontend/src/conversation/ConversationBubble.tsx:526-540]()

---

# Page: Message Input System

# Message Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/assets/git_nav.svg](frontend/src/assets/git_nav.svg)
- [frontend/src/assets/sources.svg](frontend/src/assets/sources.svg)
- [frontend/src/components/ConnectorAuth.tsx](frontend/src/components/ConnectorAuth.tsx)
- [frontend/src/components/FilePicker.tsx](frontend/src/components/FilePicker.tsx)
- [frontend/src/components/GoogleDrivePicker.tsx](frontend/src/components/GoogleDrivePicker.tsx)
- [frontend/src/components/MessageInput.tsx](frontend/src/components/MessageInput.tsx)
- [frontend/src/components/Sidebar.tsx](frontend/src/components/Sidebar.tsx)
- [frontend/src/components/SourcesPopup.tsx](frontend/src/components/SourcesPopup.tsx)
- [frontend/src/components/Table.tsx](frontend/src/components/Table.tsx)
- [frontend/src/components/ToolsPopup.tsx](frontend/src/components/ToolsPopup.tsx)
- [frontend/src/conversation/ConversationTile.tsx](frontend/src/conversation/ConversationTile.tsx)
- [frontend/src/conversation/SharedConversation.tsx](frontend/src/conversation/SharedConversation.tsx)
- [frontend/src/conversation/sharedConversationSlice.ts](frontend/src/conversation/sharedConversationSlice.ts)
- [frontend/src/modals/ShareConversationModal.tsx](frontend/src/modals/ShareConversationModal.tsx)
- [frontend/src/upload/Upload.tsx](frontend/src/upload/Upload.tsx)
- [frontend/src/upload/types/ingestor.ts](frontend/src/upload/types/ingestor.ts)

</details>



## Purpose and Scope

The Message Input System provides the primary interface for users to interact with the AI assistant through text queries, file attachments, source selection, and tool configuration. This system encompasses the input textarea, attachment management, drag-and-drop functionality, source/tool selection popups, and integration with the document upload pipeline. For information about the conversation display and response handling, see [Conversation Interface](#3.1). For details about the document ingestion pipeline after files are uploaded, see [Document Upload and Ingestion](#3.4.1).

## Architecture Overview

The message input system consists of several interconnected components that handle user input, file attachments, and configuration options:

```mermaid
graph TB
    subgraph "MessageInput Component"
        TextArea["textarea<br/>Auto-resize, Enter to submit"]
        AttachmentDisplay["Attachment Pills<br/>Drag-to-reorder"]
        ActionButtons["Action Buttons<br/>Sources, Tools, Attach, Send"]
    end
    
    subgraph "Popups and Modals"
        SourcesPopup["SourcesPopup<br/>Source selection"]
        ToolsPopup["ToolsPopup<br/>Tool management"]
        UploadModal["Upload Modal<br/>Document ingestion"]
    end
    
    subgraph "Redux State"
        uploadSlice["uploadSlice<br/>attachments[]"]
        preferenceSlice["preferenceSlice<br/>selectedDocs[]"]
    end
    
    subgraph "File Upload Pipeline"
        XHRUpload["XMLHttpRequest<br/>Progress tracking"]
        AttachmentEndpoint["/api/user/store_attachment"]
        TaskStatus["/api/task_status"]
    end
    
    subgraph "User Actions"
        TypeText["Type Message"]
        DragDrop["Drag & Drop Files"]
        ClickSource["Click Sources Button<br/>(Ctrl+K / Cmd+K)"]
        ClickTool["Click Tools Button"]
        ClickAttach["Click Attach Button"]
    end
    
    TypeText --> TextArea
    DragDrop --> AttachmentDisplay
    ClickSource --> SourcesPopup
    ClickTool --> ToolsPopup
    ClickAttach --> UploadModal
    
    TextArea --> ActionButtons
    AttachmentDisplay --> uploadSlice
    
    SourcesPopup --> preferenceSlice
    ToolsPopup --> preferenceSlice
    
    DragDrop --> XHRUpload
    ClickAttach --> XHRUpload
    
    XHRUpload --> AttachmentEndpoint
    AttachmentEndpoint --> uploadSlice
    uploadSlice --> TaskStatus
    TaskStatus --> AttachmentDisplay
    
    ActionButtons --> |"onSubmit(text)"| ConversationHandler["Conversation Handler"]
```

**Sources**: [frontend/src/components/MessageInput.tsx:1-606](), [frontend/src/upload/uploadSlice.ts](), [frontend/src/preferences/preferenceSlice.ts]()

## Text Input Component

The core text input is implemented as an auto-resizing textarea with keyboard shortcuts and accessibility features:

### Input Field Structure

| Feature | Implementation | Location |
|---------|---------------|----------|
| Component | `<textarea>` with ref | [MessageInput.tsx:455-466]() |
| Auto-resize | Dynamic height calculation (64px - 96px max) | [MessageInput.tsx:277-286]() |
| Submit shortcut | Enter key (Shift+Enter for newline) | [MessageInput.tsx:298-307]() |
| Auto-focus | Conditional focus on mount | [MessageInput.tsx:288-291]() |
| Placeholder | i18n key `inputPlaceholder` | [MessageInput.tsx:461]() |

### Keyboard Shortcuts

The system implements keyboard shortcuts for enhanced usability:

```mermaid
graph LR
    Enter["Enter Key"] --> Submit["Submit Message<br/>(if not Shift)"]
    ShiftEnter["Shift + Enter"] --> NewLine["Insert Newline"]
    CtrlK["Ctrl+K (Win/Linux)<br/>Cmd+K (Mac)"] --> OpenSources["Open Sources Popup"]
    
    Submit --> handleSubmit["handleSubmit()"]
    OpenSources --> setIsSourcesPopupOpen["setIsSourcesPopupOpen(true)"]
```

**Sources**: [frontend/src/components/MessageInput.tsx:71-88](), [frontend/src/components/MessageInput.tsx:298-307]()

## File Attachment System

The attachment system supports multiple upload methods with real-time progress tracking and visual feedback.

### Attachment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Uploading: File selected/dropped
    Uploading --> Processing: XHR complete
    Processing --> Completed: Task SUCCESS
    Processing --> Failed: Task FAILURE
    Uploading --> Failed: XHR error
    Completed --> [*]: User removes
    Failed --> [*]: User removes
    
    note right of Uploading
        Progress: 0-100%
        XHR progress events
    end note
    
    note right of Processing
        Progress: 10-100%
        Poll /api/task_status
        Every 2 seconds
    end note
```

### Upload Methods

The system supports two primary upload methods:

| Method | Trigger | Handler | Accepted Formats |
|--------|---------|---------|------------------|
| File Input | Click attach button | `handleFileAttachment` | PDF, DOCX, TXT, MD, etc. |
| Drag & Drop | Drop files on input area | `onDrop` via react-dropzone | Same as file input |

**Sources**: [frontend/src/components/MessageInput.tsx:164-172](), [frontend/src/components/MessageInput.tsx:175-181](), [frontend/src/components/MessageInput.tsx:183-216]()

### Attachment Display and Reordering

Attachments are displayed as draggable pills with status indicators:

```mermaid
graph LR
    subgraph "Attachment State"
        UploadingState["uploading<br/>Progress spinner"]
        ProcessingState["processing<br/>Progress spinner"]
        CompletedState["completed<br/>Document icon"]
        FailedState["failed<br/>Alert icon"]
    end
    
    subgraph "User Actions"
        DragStart["onDragStart<br/>Set draggingId"]
        DragOver["onDragOver<br/>Allow drop"]
        Drop["onDrop<br/>Reorder in Redux"]
        Remove["Click X<br/>removeAttachment"]
    end
    
    DragStart --> DragOver
    DragOver --> Drop
    Drop --> reorderAttachments["reorderAttachments()<br/>uploadSlice"]
    Remove --> removeAttachment["removeAttachment()<br/>uploadSlice"]
```

The attachment component structure at [MessageInput.tsx:365-448]():
- Purple square with icon (document/alert/spinner)
- Truncated filename
- Remove button (X icon)
- Drag-and-drop enabled for reordering

**Sources**: [frontend/src/components/MessageInput.tsx:324-358](), [frontend/src/components/MessageInput.tsx:365-448](), [frontend/src/upload/uploadSlice.ts]()

### XHR Upload with Progress Tracking

File attachments are uploaded via `XMLHttpRequest` to enable progress tracking:

```mermaid
sequenceDiagram
    participant User
    participant MessageInput
    participant XHR as XMLHttpRequest
    participant API as /api/user/store_attachment
    participant Celery as Celery Worker
    participant Redux
    
    User->>MessageInput: Select/Drop file
    MessageInput->>Redux: addAttachment(id, status='uploading')
    MessageInput->>XHR: Create FormData + send
    
    loop Upload Progress
        XHR->>MessageInput: progress event
        MessageInput->>Redux: updateAttachment(progress)
    end
    
    XHR->>API: POST file
    API->>Celery: Trigger ingest_task
    API->>XHR: {task_id: "..."}
    XHR->>Redux: updateAttachment(status='processing', taskId)
    
    loop Every 2 seconds
        MessageInput->>API: GET /api/task_status
        API->>MessageInput: {status: 'PROGRESS', current: X}
        MessageInput->>Redux: updateAttachment(progress: X)
    end
    
    API->>MessageInput: {status: 'SUCCESS', attachment_id}
    MessageInput->>Redux: updateAttachment(status='completed')
```

Key implementation details:

1. **Upload Request** [MessageInput.tsx:90-162]():
   - Creates `FormData` with file
   - Sets Authorization header with JWT token
   - Posts to `/api/user/store_attachment`

2. **Progress Tracking** [MessageInput.tsx:110-120]():
   - Listens to `xhr.upload.addEventListener('progress')`
   - Calculates percentage: `(loaded / total) * 100`
   - Updates Redux state incrementally

3. **Task Status Polling** [MessageInput.tsx:218-275]():
   - Polls every 2 seconds for attachments with `status === 'processing'`
   - Handles status transitions: PROGRESS → SUCCESS/FAILURE
   - Updates `token_count` on completion

**Sources**: [frontend/src/components/MessageInput.tsx:90-162](), [frontend/src/components/MessageInput.tsx:218-275]()

## Source Selection Popup

The `SourcesPopup` component provides a searchable interface for selecting document sources that the AI should reference:

### Component Structure

```mermaid
graph TB
    subgraph "SourcesPopup Positioning"
        Anchor["Source Button<br/>(anchorRef)"]
        Position["Position Calculation<br/>useLayoutEffect"]
        Portal["createPortal<br/>(document.body)"]
    end
    
    subgraph "Popup Content"
        Header["Title & Search Input"]
        List["Document List<br/>(scrollable)"]
        Actions["Upload New | Go to Sources"]
    end
    
    subgraph "Redux State"
        sourceDocs["sourceDocs[]<br/>(all available)"]
        selectedDocs["selectedDocs[]<br/>(user selection)"]
    end
    
    Anchor --> Position
    Position --> Portal
    Portal --> Header
    Header --> List
    List --> Actions
    
    List --> selectedDocs
    sourceDocs --> List
```

### Positioning Logic

The popup dynamically positions itself above or below the trigger button based on available viewport space:

| Calculation | Logic | Location |
|-------------|-------|----------|
| Space above | `rect.top` | [SourcesPopup.tsx:63]() |
| Space below | `viewportHeight - rect.bottom` | [SourcesPopup.tsx:64]() |
| Show above | `spaceAbove > spaceBelow && spaceAbove >= 300` | [SourcesPopup.tsx:65]() |
| Max height | `Math.min(600, availableSpace - 16)` | [SourcesPopup.tsx:75]() |

### Document Selection

Documents are displayed in a scrollable list with multi-select capability:

```mermaid
graph LR
    subgraph "Document Item"
        Icon["Source Icon"]
        Name["Document Name<br/>(truncated)"]
        Checkbox["Checkbox<br/>(visual only)"]
    end
    
    Click["Click Item"] --> Toggle["Toggle Selection"]
    Toggle --> UpdateRedux["dispatch(setSelectedDocs)"]
    UpdateRedux --> Callback["handlePostDocumentSelect()"]
```

The selection state is managed at [SourcesPopup.tsx:165-187]():
- Checks if document is in `selectedDocs` array
- On click: adds or removes from array
- Filters by `id` or `date` for comparison
- Only shows docs matching `embeddingsName` model

**Sources**: [frontend/src/components/SourcesPopup.tsx:1-247](), [frontend/src/preferences/preferenceSlice.ts]()

## Tool Selection Popup

The `ToolsPopup` provides a similar interface for enabling/disabling external tools (MCP integrations):

### Tool Management Flow

```mermaid
sequenceDiagram
    participant User
    participant ToolsPopup
    participant API as /api/user/tools
    participant Redux
    
    User->>ToolsPopup: Click Tools Button
    ToolsPopup->>API: GET /api/user/tools
    API->>ToolsPopup: {tools: [...]}
    ToolsPopup->>ToolsPopup: Display tools list
    
    User->>ToolsPopup: Click tool item
    ToolsPopup->>API: POST /api/update_tool_status
    API->>ToolsPopup: Success
    ToolsPopup->>ToolsPopup: Update local state
```

### Tool Display

Each tool item shows:
- Tool icon from `/toolIcons/tool_${name}.svg`
- Display name or custom name
- Checkbox indicating enabled/disabled status
- Click to toggle handler at [ToolsPopup.tsx:116-129]()

**Sources**: [frontend/src/components/ToolsPopup.tsx:1-248](), [frontend/src/api/services/userService.ts]()

## Upload Modal Integration

The `Upload` component provides a comprehensive document ingestion interface accessible from the message input:

### Ingestor Types

The system supports multiple document sources through a unified ingestor framework:

| Ingestor Type | Key | Fields | Icon |
|---------------|-----|--------|------|
| Local File | `local_file` | `files` (local_file_picker) | FileUploadIcon |
| Web Crawler | `crawler` | `url` (string) | CrawlerIcon |
| Direct URL | `url` | `url` (string) | UrlIcon |
| GitHub | `github` | `repo_url` (string) | GithubIcon |
| Reddit | `reddit` | `client_id`, `client_secret`, `user_agent`, etc. | RedditIcon |
| Google Drive | `google_drive` | `files` (google_drive_picker) | DriveIcon |

**Sources**: [frontend/src/upload/types/ingestor.ts:56-150]()

### Upload Modal Flow

```mermaid
stateDiagram-v2
    [*] --> IngestorSelection: Open modal
    IngestorSelection --> IngestorConfig: Select type
    IngestorConfig --> Validation: Fill form
    Validation --> Upload: Click Train
    Upload --> TaskPolling: XHR complete
    TaskPolling --> Success: Task SUCCESS
    TaskPolling --> Failed: Task FAILURE
    Success --> [*]: Update sources
    Failed --> [*]: Show error
    
    note right of IngestorConfig
        - Name field
        - Type-specific fields
        - Optional advanced options
    end note
    
    note right of TaskPolling
        Poll /api/task_status
        Every 5 seconds
        Update progress: 0-100%
    end note
```

### Form Field Rendering

The upload modal dynamically renders fields based on the selected ingestor type at [Upload.tsx:64-97]():

1. **Field Type Mapping**:
   - `string` → `<Input type="text">`
   - `number` → `<Input type="number">`
   - `enum` → `<Dropdown>` with options
   - `boolean` → `<ToggleSwitch>`
   - `local_file_picker` → Drag-and-drop zone
   - `remote_file_picker` → `<FilePicker>` component
   - `google_drive_picker` → `<GoogleDrivePicker>` component

2. **Advanced Options**:
   - Fields marked with `advanced: true` are collapsible
   - Toggled via "Show Advanced" button at [Upload.tsx:882-890]()

**Sources**: [frontend/src/upload/Upload.tsx:64-97](), [frontend/src/upload/Upload.tsx:99-258]()

## State Management

The message input system relies on multiple Redux slices to manage state:

### uploadSlice Structure

```mermaid
graph TB
    subgraph "uploadSlice State"
        attachments["attachments[]"]
        uploadTasks["uploadTasks[]"]
    end
    
    subgraph "Attachment Object"
        id["id: string (UUID)"]
        fileName["fileName: string"]
        progress["progress: number (0-100)"]
        status["status: 'uploading' | 'processing' | 'completed' | 'failed'"]
        taskId["taskId?: string"]
        token_count["token_count?: number"]
    end
    
    subgraph "Actions"
        addAttachment["addAttachment"]
        updateAttachment["updateAttachment"]
        removeAttachment["removeAttachment"]
        reorderAttachments["reorderAttachments"]
        clearAttachments["clearAttachments"]
    end
    
    attachments --> Attachment
    addAttachment --> attachments
    updateAttachment --> attachments
    removeAttachment --> attachments
    reorderAttachments --> attachments
```

### Key Selectors

| Selector | Returns | Usage |
|----------|---------|-------|
| `selectAttachments` | All attachments | Display in MessageInput |
| `selectCompletedAttachments` | Attachments with `status === 'completed'` | Include in API request |

**Sources**: [frontend/src/upload/uploadSlice.ts](), [frontend/src/components/MessageInput.tsx:64]()

### preferenceSlice Integration

Source and tool selections are persisted in `preferenceSlice`:

```mermaid
graph LR
    subgraph "preferenceSlice State"
        selectedDocs["selectedDocs[]"]
        sourceDocs["sourceDocs[]"]
        token["token: string"]
    end
    
    SourcesPopup --> |"setSelectedDocs"| selectedDocs
    ToolsPopup --> |"Update via API"| Backend
    MessageInput --> |"Read"| selectedDocs
    MessageInput --> |"Read"| token
```

**Sources**: [frontend/src/preferences/preferenceSlice.ts](), [frontend/src/components/SourcesPopup.tsx:4-14]()

## Drag and Drop Implementation

The message input uses `react-dropzone` for file drop handling:

### Dropzone Configuration

```mermaid
graph TB
    Root["getRootProps()"] --> InputArea["Input Container"]
    Input["getInputProps()"] --> HiddenInput["Hidden <input>"]
    
    subgraph "Dropzone Config"
        noClick["noClick: true"]
        noKeyboard["noKeyboard: true"]
        multiple["multiple: true"]
        maxSize["maxSize: 25MB"]
        accept["accept: {...}"]
    end
    
    subgraph "Event Handlers"
        onDrop["onDrop(files)"]
        onDragEnter["onDragEnter"]
        onDragLeave["onDragLeave"]
    end
    
    onDrop --> uploadFiles["uploadFiles(files)"]
    onDragEnter --> setHandleDragActive["setHandleDragActive(true)"]
    onDragLeave --> setHandleDragActive["setHandleDragActive(false)"]
    setHandleDragActive --> DragOverlay["Show Drag Overlay<br/>(createPortal)"]
```

### Drag Overlay

When files are dragged over the input area, a full-screen overlay appears at [MessageInput.tsx:591-603]():
- Portal to `document.body`
- Semi-transparent background
- "Drop your files here" message
- Automatically hidden on drop or drag leave

**Sources**: [frontend/src/components/MessageInput.tsx:183-216](), [frontend/src/components/MessageInput.tsx:591-603]()

## Submit Flow

When the user submits a message, the system coordinates multiple pieces of state:

```mermaid
sequenceDiagram
    participant User
    participant MessageInput
    participant Redux
    participant Parent as Conversation Component
    
    User->>MessageInput: Press Enter / Click Send
    MessageInput->>MessageInput: handleSubmit()
    
    alt Has text and not loading
        MessageInput->>Redux: selectCompletedAttachments
        Redux->>MessageInput: completedAttachments[]
        MessageInput->>Redux: selectSelectedDocs
        Redux->>MessageInput: selectedDocs[]
        MessageInput->>Parent: onSubmit(text)
        MessageInput->>MessageInput: setValue('')
        MessageInput->>MessageInput: Clear input height
    end
```

The parent component (Conversation or SharedConversation) receives:
- Text content from the input
- Completed attachments from Redux
- Selected sources from Redux
- Enabled tools (implicitly from user preferences)

**Sources**: [frontend/src/components/MessageInput.tsx:313-318](), [frontend/src/conversation/Conversation.tsx](), [frontend/src/conversation/SharedConversation.tsx:80-100]()

## Responsive Design

The message input adapts to different screen sizes:

| Breakpoint | Adjustments | Classes |
|------------|-------------|---------|
| Mobile (<350px) | Auto-resize disabled | `window.innerWidth < 350` |
| Small screens | Smaller text, compact buttons | `xs:` prefix classes |
| Medium+ | Full-size buttons and spacing | `sm:` prefix classes |

Button sizes at [MessageInput.tsx:471-517]():
- Icons: `h-3.5 w-3.5 sm:h-4 sm:w-4`
- Text: `text-[10px] sm:text-[14px]`
- Padding: `px-2 py-1 sm:px-3 sm:py-1.5`

**Sources**: [frontend/src/components/MessageInput.tsx:277-286](), [frontend/src/components/MessageInput.tsx:471-517]()

---

# Page: Agent Management System

# Agent Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



## Overview and Purpose

The Agent Management System is DocsGPT's core abstraction for configuring and managing AI assistant behaviors. An agent is a composable entity that binds together a prompt template (system instructions), document sources (knowledge base), tools (external capabilities), and retriever settings (search parameters) into a reusable configuration. This system enables users to create specialized AI assistants for different use cases, share them publicly, adopt community templates, and trigger them programmatically via webhooks.

For information about tool integration with agents, see [External Tool Integration (MCP)](#5.5). For prompt template management, see section 3.3's discussion of prompt binding. For document sources that agents query, see [Document Management](#3.4).

**Sources:** High-level system diagram (Diagram 4), [application/api/user/routes.py:1-49]()

---

## Agent Types and Visibility

DocsGPT supports three agent types with different visibility and usage patterns:

| Agent Type | Ownership | Visibility | Key Characteristics |
|------------|-----------|------------|---------------------|
| **Personal Agent** | User-created | Private to user | Can be pinned, full CRUD operations, can be converted to shared |
| **Shared Agent** | Originally personal | Public via token | Read-only for others, can be adopted, optional promptability |
| **Template Agent** | System/community | Public | Pre-configured starting points, can be adopted to create personal copy |

```mermaid
graph TB
    subgraph "Agent Types"
        PersonalAgent["Personal Agent<br/>user-scoped<br/>full control"]
        SharedAgent["Shared Agent<br/>shared_token<br/>public access"]
        TemplateAgent["Template Agent<br/>status='template'<br/>adoptable"]
    end
    
    subgraph "Agent State"
        Published["status: 'published'"]
        Draft["status: 'draft'"]
        Template["status: 'template'"]
    end
    
    subgraph "Lifecycle Transitions"
        Create["Create Personal"]
        Share["Share Action"]
        Adopt["Adopt Action"]
        Pin["Pin/Unpin"]
    end
    
    Create --> PersonalAgent
    PersonalAgent -->|"shareAgent API"| Share
    Share --> SharedAgent
    SharedAgent -->|"keeps original"| PersonalAgent
    
    TemplateAgent -->|"adoptAgent API"| Adopt
    Adopt --> PersonalAgent
    
    PersonalAgent --> Published
    PersonalAgent --> Draft
    TemplateAgent --> Template
    
    PersonalAgent --> Pin
    Pin -->|"togglePinAgent"| PersonalAgent
```

**Agent Pinning:** Personal and shared agents can be pinned for quick access in the navigation bar. The system fetches up to 3 pinned agents, backfilling with recently-used agents if fewer than 3 are pinned.

**Sources:** [frontend/src/Navigation.tsx:106-139](), [frontend/src/api/services/userService.ts:19-48]()

---

## Agent Configuration Components

An agent's configuration consists of six interconnected components:

```mermaid
graph LR
    Agent["Agent<br/>MongoDB: agents collection<br/>_id, user, status"]
    
    Metadata["Agent Metadata<br/>name, description,<br/>image, model"]
    
    PromptBinding["Prompt Template<br/>DBRef to prompts<br/>system instructions"]
    
    SourceBinding["Source Binding<br/>DBRef to sources<br/>knowledge base"]
    
    ToolBinding["Tool Selection<br/>array of tool_ids<br/>external capabilities"]
    
    RetrieverConfig["Retriever Config<br/>chunks, search params,<br/>retriever type"]
    
    WebhookConfig["Webhook Config<br/>webhook_url,<br/>external triggers"]
    
    Agent --> Metadata
    Agent --> PromptBinding
    Agent --> SourceBinding
    Agent --> ToolBinding
    Agent --> RetrieverConfig
    Agent --> WebhookConfig
    
    PromptBinding -->|"db.dereference"| PromptsCollection["MongoDB: prompts"]
    SourceBinding -->|"db.dereference"| SourcesCollection["MongoDB: sources"]
    ToolBinding -->|"tool lookup"| ToolsCollection["MongoDB: tools"]
```

### Metadata Fields

- **name**: Display name shown in navigation and agent lists
- **description**: Optional description of agent purpose
- **image**: Optional avatar/icon (base64 or URL)
- **model**: LLM model identifier (overrides system default)
- **pinned**: Boolean flag for navigation bar pinning
- **last_used_at**: Timestamp of last conversation with this agent

### Source and Prompt Binding

Agents reference sources and prompts via MongoDB DBRef, enabling shared ownership and updates:

```python
# Agent document structure (MongoDB)
{
    "_id": ObjectId("..."),
    "user": "user_identifier",
    "name": "Customer Support Bot",
    "source": DBRef("sources", ObjectId("...")),  # Single source reference
    "prompt_id": DBRef("prompts", ObjectId("...")),  # Prompt template
    "retriever": "classic",  # or "duckduckgo", "brave", etc.
    "chunks": 2,  # Number of chunks to retrieve
    "status": "published",  # or "draft", "template"
    "shared_token": null,  # Non-null when shared
    "webhook_url": null,  # Optional webhook endpoint
}
```

**Sources:** [application/worker.py:147-186](), High-level system diagram (Diagram 4)

---

## Frontend Agent Management

### Navigation Bar Integration

The navigation bar displays up to 3 agents (pinned + recently used) for quick access:

```mermaid
graph TB
    NavigationComponent["Navigation.tsx<br/>React Component"]
    
    FetchAgents["fetchRecentAgents()<br/>lines 106-139"]
    
    GetPinned["userService.getPinnedAgents<br/>GET /api/pinned_agents"]
    
    GetAll["userService.getAgents<br/>GET /api/get_agents"]
    
    FilterSort["Filter published<br/>Sort by last_used_at<br/>Slice to 3 total"]
    
    RenderTiles["Agent Tiles<br/>lines 420-459<br/>name, image, pin button"]
    
    Redux["Redux Store<br/>preferenceSlice<br/>selectedAgent, agents"]
    
    NavigationComponent --> FetchAgents
    FetchAgents --> GetPinned
    FetchAgents --> GetAll
    GetPinned --> FilterSort
    GetAll --> FilterSort
    FilterSort --> Redux
    Redux --> RenderTiles
    
    RenderTiles -->|"handleAgentClick"| SelectAgent["setSelectedAgent<br/>navigate('/')"]
    RenderTiles -->|"handleTogglePin"| TogglePinAPI["POST /api/pin_agent?id=..."]
```

**Agent Selection Flow:** When a user clicks an agent in navigation:
1. `handleAgentClick` dispatches `setSelectedAgent(agent)` to Redux
2. Navigation resets conversation state via `resetConversation()`
3. Router navigates to `/` (main conversation interface)
4. Conversation component reads `selectedAgent` from Redux and uses it for context

**Sources:** [frontend/src/Navigation.tsx:183-188](), [frontend/src/Navigation.tsx:190-199](), [frontend/src/Navigation.tsx:420-459]()

### Agents Management Page

The dedicated agents management interface (route `/agents/*`) provides full CRUD operations:

```mermaid
graph LR
    AgentsRoute["/agents/*<br/>Route in App.tsx"]
    
    AgentsIndex["Agents Component<br/>frontend/src/agents/"]
    
    CreateForm["Create Agent Form<br/>name, description,<br/>image, source, prompt"]
    
    AgentsList["Agents List<br/>personal + shared<br/>status badges"]
    
    EditModal["Edit Agent Modal<br/>update configuration"]
    
    ShareModal["Share Agent Modal<br/>generate shared_token<br/>promptable option"]
    
    DeleteConfirm["Delete Confirmation<br/>remove agent"]
    
    AgentsRoute --> AgentsIndex
    AgentsIndex --> CreateForm
    AgentsIndex --> AgentsList
    AgentsIndex --> EditModal
    AgentsIndex --> ShareModal
    AgentsIndex --> DeleteConfirm
    
    CreateForm -->|"userService.createAgent"| CreateAPI["POST /api/create_agent"]
    EditModal -->|"userService.updateAgent"| UpdateAPI["PUT /api/update_agent/:id"]
    ShareModal -->|"userService.shareAgent"| ShareAPI["PUT /api/share_agent"]
    DeleteConfirm -->|"userService.deleteAgent"| DeleteAPI["DELETE /api/delete_agent?id=..."]
```

**Sources:** [frontend/src/App.tsx:87](), [frontend/src/api/services/userService.ts:23-48]()

---

## Backend API Architecture

The backend organizes agent operations into three API namespaces:

### Primary Agents Namespace (`agents_ns`)

Handles core CRUD operations on agents:

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_agent` | GET | Retrieve single agent | Query: `id` | Agent object |
| `/api/get_agents` | GET | List user's agents | None | Array of agents |
| `/api/create_agent` | POST | Create new agent | FormData: name, description, image, source_id, prompt_id, retriever, chunks | Created agent with `_id` |
| `/api/update_agent/:agent_id` | PUT | Update agent config | FormData: same as create | Updated agent |
| `/api/delete_agent` | DELETE | Delete agent | Query: `id` | Success status |
| `/api/pinned_agents` | GET | Get pinned agents | None | Array of pinned agents |
| `/api/pin_agent` | POST | Toggle pin status | Query: `id` | Updated agent |

### Agent Sharing Namespace (`agents_sharing_ns`)

Manages public sharing and template adoption:

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/shared_agent` | GET | Get shared agent by token | Query: `token` | Shared agent object |
| `/api/shared_agents` | GET | List user's shared agents | None | Array of shared agents |
| `/api/share_agent` | PUT | Share an agent publicly | JSON: `agent_id`, `isPromptable` | Agent with `shared_token` |
| `/api/remove_shared_agent` | DELETE | Unshare an agent | Query: `id` | Success status |
| `/api/template_agents` | GET | List template agents | None | Array of templates |
| `/api/adopt_agent` | POST | Adopt template as personal | Query: `id` | New personal agent copy |

**Shared Agent Promptability:** When sharing, the `isPromptable` flag determines whether others can create new conversations with the agent or only view existing shared conversations.

### Agent Webhooks Namespace (`agents_webhooks_ns`)

Enables programmatic agent triggering:

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/agent_webhook` | GET | Get agent's webhook URL | Query: `id` | JSON with `webhook_url` |
| `/api/agent_webhook` | POST | Trigger agent via webhook | JSON: payload data | Queued task ID |

**Sources:** [application/api/user/routes.py:31-33](), [frontend/src/api/endpoints.ts:10-23](), [frontend/src/api/services/userService.ts:19-50]()

---

## Agent Execution and Webhooks

### Webhook Execution Flow

Agents with configured webhook URLs can be triggered asynchronously via Celery:

```mermaid
graph TB
    WebhookTrigger["Webhook POST Request<br/>external system"]
    
    WebhookEndpoint["POST /api/agent_webhook<br/>agents_webhooks_ns"]
    
    AuthCheck["authenticate_request<br/>JWT validation"]
    
    QueueTask["process_agent_webhook.delay<br/>Celery task queue"]
    
    CeleryWorker["Celery Worker<br/>application/worker.py"]
    
    AgentWebhookWorker["agent_webhook_worker<br/>lines 147-213"]
    
    RetrieveConfig["Retrieve agent config<br/>from MongoDB agents"]
    
    AgentCreator["AgentCreator.create_agent<br/>agent_type, llm_name, prompt"]
    
    RetrieverSetup["RetrieverCreator.create_retriever<br/>source, chunks, token_limit"]
    
    AgentGen["agent.gen(query, retriever)<br/>streaming response"]
    
    Response["Return response<br/>answer, sources,<br/>tool_calls, thought"]
    
    WebhookTrigger --> WebhookEndpoint
    WebhookEndpoint --> AuthCheck
    AuthCheck --> QueueTask
    QueueTask --> CeleryWorker
    CeleryWorker --> AgentWebhookWorker
    AgentWebhookWorker --> RetrieveConfig
    RetrieveConfig --> AgentCreator
    RetrieveConfig --> RetrieverSetup
    AgentCreator --> AgentGen
    RetrieverSetup --> AgentGen
    AgentGen --> Response
```

### Worker Implementation

The `agent_webhook_worker` function orchestrates agent execution:

1. **Configuration Resolution**: Dereferences `DBRef` to resolve source and retriever settings
2. **Prompt Loading**: Fetches prompt template from `prompts` collection via `get_prompt()`
3. **Agent Creation**: Instantiates agent using `AgentCreator.create_agent()` with specified agent_type
4. **Retriever Setup**: Creates retriever with source documents and chunk configuration
5. **Execution**: Calls `agent.gen(query=input_data, retriever=retriever)` which streams response
6. **Response Aggregation**: Collects answer chunks, sources, tool calls, and reasoning (thought)

**Sources:** [application/worker.py:147-213](), [application/api/user/tasks.py:48-50]()

---

## Data Storage Schema

### MongoDB Collections

Agents are stored in the `agents` collection with the following schema:

```javascript
// agents collection document
{
    "_id": ObjectId("..."),
    "user": "user_identifier",           // User who owns the agent
    "name": "Agent Name",
    "description": "Optional description",
    "image": "base64_or_url",           // Optional avatar
    "model": "gpt-4",                    // LLM model override
    "source": DBRef("sources", ObjectId("...")),  // Reference to sources document
    "prompt_id": DBRef("prompts", ObjectId("...")), // Reference to prompt template
    "retriever": "classic",              // Retriever type
    "chunks": 2,                         // Number of chunks to retrieve
    "agent_type": "classic",             // Agent implementation type
    "status": "published",               // "published", "draft", or "template"
    "shared_token": "random_token",      // Non-null when shared publicly
    "isPromptable": false,               // Allow others to prompt when shared
    "pinned": true,                      // Pinned in navigation
    "last_used_at": ISODate("..."),      // Last conversation timestamp
    "webhook_url": "https://...",        // Optional webhook endpoint
    "created_at": ISODate("..."),
    "updated_at": ISODate("...")
}
```

### Related Collections

- **prompts**: Stores prompt templates that agents reference
- **sources**: Stores document sources with vector indexes
- **tools**: Stores tool definitions that agents can use
- **conversations**: Stores conversation history with `agent_id` reference

### Agent-Conversation Relationship

```mermaid
graph LR
    Conversation["conversations collection<br/>_id, user, agent_id,<br/>is_shared_usage, shared_token"]
    
    Agent["agents collection<br/>_id, user, name,<br/>shared_token"]
    
    Queries["queries array<br/>question, answer, sources"]
    
    Conversation -->|"agent_id reference"| Agent
    Conversation --> Queries
    
    Agent -->|"used in navigation"| LoadConversation["Load conversation<br/>Navigation.tsx:201-252"]
    
    LoadConversation -->|"if is_shared_usage"| GetShared["getSharedAgent<br/>by shared_token"]
    LoadConversation -->|"else"| GetPersonal["getAgent<br/>by agent_id"]
```

When loading a conversation from navigation, the system:
1. Fetches conversation document with `agent_id` and `is_shared_usage` flag
2. If `is_shared_usage=true`, retrieves agent via `shared_token` (allows access to public agent)
3. If `is_shared_usage=false`, retrieves agent via `agent_id` (requires ownership)
4. Routes to appropriate page: `/` for personal agent, `/agents/shared/:token` for shared agent

**Sources:** [application/api/internal/routes.py:88-127](), [frontend/src/Navigation.tsx:201-252]()

---

## Agent Lifecycle Operations

### Creating an Agent

```mermaid
sequenceDiagram
    participant User
    participant CreateForm
    participant FormData
    participant API
    participant MongoDB
    participant VectorStore
    
    User->>CreateForm: Fill form (name, source, prompt)
    CreateForm->>FormData: Build FormData with image
    FormData->>API: POST /api/create_agent
    API->>MongoDB: Insert agents document
    MongoDB-->>API: Return _id
    API->>MongoDB: Update source with agent reference
    API-->>CreateForm: Return created agent
    CreateForm->>CreateForm: Refresh agents list
```

The create operation uses FormData to support file uploads for agent avatars. The backend generates an `_id`, stores metadata, and establishes DBRef relationships to sources and prompts.

### Sharing an Agent

Sharing converts a personal agent to a publicly accessible shared agent:

```mermaid
sequenceDiagram
    participant User
    participant ShareModal
    participant API
    participant MongoDB
    
    User->>ShareModal: Click "Share" button
    ShareModal->>User: Show promptable option
    User->>ShareModal: Select options
    ShareModal->>API: PUT /api/share_agent
    API->>API: Generate random shared_token
    API->>MongoDB: Update agent with shared_token, isPromptable
    MongoDB-->>API: Return updated agent
    API-->>ShareModal: Return agent with shared_token
    ShareModal->>User: Display shareable URL
```

The `shared_token` is a randomly generated identifier that serves as the public access key. The original agent remains in the user's personal collection with a non-null `shared_token` field.

### Adopting a Template

Template adoption creates a personal copy of a shared or template agent:

```mermaid
sequenceDiagram
    participant User
    participant TemplateList
    participant API
    participant MongoDB
    
    User->>TemplateList: Click "Adopt" on template
    TemplateList->>API: POST /api/adopt_agent?id=template_id
    API->>MongoDB: Find template agent
    API->>API: Deep copy configuration
    API->>MongoDB: Insert new agent with current user
    MongoDB-->>API: Return new agent _id
    API-->>TemplateList: Return personal copy
    TemplateList->>TemplateList: Refresh agents list
```

Adoption creates a full copy of the agent's configuration (sources, prompt, tools, retriever settings) but assigns it to the adopting user. The original template remains unchanged.

**Sources:** [frontend/src/api/services/userService.ts:23-48](), [frontend/src/api/endpoints.ts:12-22]()

---

## Agent Selection and Context

### Redux State Management

The application maintains agent context in the Redux `preferenceSlice`:

```typescript
// preferenceSlice state structure
interface PreferenceState {
    selectedAgent: Agent | null;        // Currently active agent for conversation
    agents: Agent[] | null;             // User's personal agents
    sharedAgents: Agent[] | null;       // User's shared agents (they created)
    // ... other preferences
}
```

### Agent Context in Conversations

When a conversation is initiated:

1. **Agent Selection**: User clicks agent in navigation or starts new conversation
2. **State Update**: `setSelectedAgent(agent)` updates Redux store
3. **Context Binding**: Conversation component reads `selectedAgent` from Redux
4. **API Request**: Answer API includes `agent_id` in request payload
5. **Backend Resolution**: Server loads agent config, dereferences sources/prompts
6. **RAG Execution**: Retriever queries agent's bound sources, prompt template formats system message

**Shared Agent Context**: For shared agents, the conversation route `/shared/agent/:agentId` uses the `SharedAgentGate` component to load the public agent configuration and set it as the active context.

**Sources:** [frontend/src/Navigation.tsx:183-188](), [frontend/src/preferences/preferenceSlice.ts:41-53]() (inferred from Navigation usage), [frontend/src/App.tsx:90]()

---

## Integration with Other Systems

### Tool Integration

Agents can bind to tools stored in the `tools` collection. During agent execution:
- Agent configuration includes `tool_ids` array
- Worker retrieves tool definitions and passes to `AgentCreator`
- Agent can invoke tools during generation via `tool_calls` events

For detailed tool management, see [External Tool Integration (MCP)](#5.5).

### Source Integration

Agents reference a single source document via `DBRef("sources", ObjectId)`. The source contains:
- Vector store path for semantic search
- Document metadata and directory structure
- Token counts and indexing information

For source management details, see [Document Management](#3.4).

### API Key Scoping

API keys can be scoped to specific agents and sources, enabling programmatic access with predefined context. See [API Keys and Programmatic Integration](#5.4).

**Sources:** [application/worker.py:147-186](), High-level system diagram (Diagram 4)

---

# Page: Document Management

# Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/git_nav.svg](frontend/src/assets/git_nav.svg)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/components/ConnectorAuth.tsx](frontend/src/components/ConnectorAuth.tsx)
- [frontend/src/components/FilePicker.tsx](frontend/src/components/FilePicker.tsx)
- [frontend/src/components/GoogleDrivePicker.tsx](frontend/src/components/GoogleDrivePicker.tsx)
- [frontend/src/components/Table.tsx](frontend/src/components/Table.tsx)
- [frontend/src/components/UploadToast.tsx](frontend/src/components/UploadToast.tsx)
- [frontend/src/locale/en.json](frontend/src/locale/en.json)
- [frontend/src/locale/es.json](frontend/src/locale/es.json)
- [frontend/src/locale/jp.json](frontend/src/locale/jp.json)
- [frontend/src/locale/ru.json](frontend/src/locale/ru.json)
- [frontend/src/locale/zh-TW.json](frontend/src/locale/zh-TW.json)
- [frontend/src/locale/zh.json](frontend/src/locale/zh.json)
- [frontend/src/settings/Sources.tsx](frontend/src/settings/Sources.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)
- [frontend/src/upload/Upload.tsx](frontend/src/upload/Upload.tsx)
- [frontend/src/upload/types/ingestor.ts](frontend/src/upload/types/ingestor.ts)
- [frontend/src/upload/uploadSlice.ts](frontend/src/upload/uploadSlice.ts)

</details>



This page provides an overview of document source management in DocsGPT, including how documents are uploaded, organized, and viewed. Document management provides the knowledge base that DocsGPT uses for retrieval-augmented generation. For information about how documents are used during question answering, see page 2.5.

## Overview

The document management system handles the complete lifecycle of document sources:

1. **Upload and Ingestion** - Importing documents from local files or remote sources (see page 3.4.1)
2. **Chunking and Indexing** - Processing documents into searchable chunks with embeddings (see page 3.4.2)
3. **Organization and Viewing** - Managing document sources through the Settings interface
4. **Incremental Updates** - Synchronizing remote sources to keep content current (see page 3.4.3)

**High-Level Architecture**

```mermaid
graph TB
    subgraph "Frontend UI"
        UploadModal["Upload Modal<br/>(Upload.tsx)"]
        SourcesPage["Sources Page<br/>(Sources.tsx)"]
        ChunksView["Chunks View<br/>(Chunks.tsx)"]
    end
    
    subgraph "Backend API"
        UploadAPI["/api/upload"]
        RemoteAPI["/api/remote"]
        SourcesAPI["/api/sources"]
        ChunksAPI["/api/get_chunks"]
        SyncAPI["/api/manage_sync"]
    end
    
    subgraph "Background Processing"
        IngestTask["ingest_task"]
        RemoteTask["ingest_remote_task"]
        SyncTask["schedule_syncs"]
    end
    
    subgraph "Storage Layer"
        MongoDB["MongoDB<br/>sources collection"]
        VectorStore["Vector Store<br/>(FAISS/Elasticsearch/etc)"]
        FileSystem["File System<br/>/inputs directory"]
    end
    
    UploadModal -->|"POST"| UploadAPI
    UploadModal -->|"POST"| RemoteAPI
    UploadAPI --> IngestTask
    RemoteAPI --> RemoteTask
    
    IngestTask --> VectorStore
    RemoteTask --> VectorStore
    IngestTask --> MongoDB
    RemoteTask --> MongoDB
    IngestTask --> FileSystem
    
    SourcesPage -->|"GET"| SourcesAPI
    SourcesPage -->|"POST"| SyncAPI
    SourcesAPI --> MongoDB
    SyncAPI --> SyncTask
    SyncTask --> RemoteTask
    
    ChunksView -->|"GET/POST/PUT/DELETE"| ChunksAPI
    ChunksAPI --> VectorStore
    ChunksAPI --> MongoDB
```

Sources:
- [frontend/src/upload/Upload.tsx]()
- [frontend/src/settings/Sources.tsx]()
- [frontend/src/components/Chunks.tsx]()
- [frontend/src/api/services/userService.ts]()
- [frontend/src/api/endpoints.ts]()

## Sources Management Interface

The primary interface for managing documents is the **Sources** page in Settings. This page displays all uploaded document sources and provides tools for organizing and maintaining them.

**Sources Page Layout**

```mermaid
graph TB
    subgraph "Sources.tsx"
        SearchBar["Search Input"]
        AddButton["Add New Button"]
        SourcesTable["Sources Table"]
        Pagination["Pagination Controls"]
    end
    
    subgraph "Table Columns"
        NameCol["Source Name"]
        DateCol["Vector Date"]
        TypeCol["Type (Pre-loaded/Private)"]
        TokenCol["Token Usage"]
        ActionsCol["Actions Menu"]
    end
    
    subgraph "Context Menu Actions"
        ViewAction["View (open file tree)"]
        SyncAction["Sync (configure frequency)"]
        DeleteAction["Delete"]
    end
    
    SourcesTable --> NameCol
    SourcesTable --> DateCol
    SourcesTable --> TypeCol
    SourcesTable --> TokenCol
    SourcesTable --> ActionsCol
    
    ActionsCol --> ViewAction
    ActionsCol --> SyncAction
    ActionsCol --> DeleteAction
    
    ViewAction --> FileTreeView["FileTree.tsx or ConnectorTree.tsx"]
    FileTreeView --> ChunksView["Chunks.tsx"]
```

Sources:
- [frontend/src/settings/Sources.tsx:142-352]()
- [frontend/src/locale/en.json:55-107]()

### Viewing Document Structure

When viewing a source, DocsGPT displays the document structure in one of two ways:

**FileTree Component** - For local file uploads, shows a hierarchical directory structure with files and folders. Users can navigate folders, view file details (tokens, size), and open individual files to view/edit chunks.

**ConnectorTree Component** - For remote sources (e.g., Google Drive, GitHub), displays the cloud provider's folder structure. Provides similar navigation and file viewing capabilities.

Sources:
- [frontend/src/components/FileTree.tsx]()
- [frontend/src/components/ConnectorTree.tsx]()
- [frontend/src/settings/Sources.tsx:354-424]()

### Source Types

The system tracks two source types:

| Type | Description | Badge Color |
|------|-------------|-------------|
| Pre-loaded | Default sources included with DocsGPT | Purple |
| Private | User-uploaded sources | Green |

Sources:
- [frontend/src/settings/Sources.tsx:246-259]()

## Document Upload Overview

Document upload in DocsGPT supports multiple input methods through the Upload modal. Users can select from various **ingestors**, each with its own configuration requirements.

**Available Ingestors**

```mermaid
graph LR
    UploadModal["Upload Modal"]
    
    subgraph "Ingestor Types"
        LocalFile["local_file<br/>(Local File Picker)"]
        Crawler["crawler<br/>(URL input)"]
        URLLink["url<br/>(Single URL)"]
        GitHub["github<br/>(Repo URL)"]
        Reddit["reddit<br/>(API credentials)"]
        GoogleDrive["google_drive<br/>(OAuth picker)"]
    end
    
    UploadModal --> LocalFile
    UploadModal --> Crawler
    UploadModal --> URLLink
    UploadModal --> GitHub
    UploadModal --> Reddit
    UploadModal --> GoogleDrive
```

Sources:
- [frontend/src/upload/Upload.tsx:260-265]()
- [frontend/src/upload/types/ingestor.ts:56-150]()

Each ingestor type has a defined schema with required and optional fields. The Upload component dynamically renders form fields based on the selected ingestor type.

For detailed information about the upload process, supported formats, and ingestion pipeline, see page 3.4.1.

## Chunk Management Overview

Once documents are uploaded and processed, users can view and edit the individual chunks that make up each document. The Chunks component provides a spreadsheet-like interface for managing chunks.

**Chunk Operations**

| Operation | Description | API Endpoint |
|-----------|-------------|--------------|
| View Chunks | Display all chunks with pagination | GET /api/get_chunks |
| Search Chunks | Filter chunks by text content | GET /api/get_chunks?search=... |
| Add Chunk | Create a new chunk | POST /api/add_chunk |
| Edit Chunk | Modify chunk title/content | PUT /api/update_chunk |
| Delete Chunk | Remove a chunk | DELETE /api/delete_chunk |

Sources:
- [frontend/src/components/Chunks.tsx:110-421]()
- [frontend/src/api/services/userService.ts:87-108]()
- [frontend/src/api/endpoints.ts:43-56]()

For detailed information about chunk structure, indexing, and the vector store architecture, see page 3.4.2.

## Synchronization Overview

For remote document sources, DocsGPT supports scheduled synchronization to keep content up-to-date. Users can configure sync frequency through the Sources interface.

**Sync Frequency Options**

| Frequency | Description |
|-----------|-------------|
| Never | No automatic sync |
| Daily | Sync once per day |
| Weekly | Sync once per week |
| Monthly | Sync once per month |

When a sync is triggered (either manually or by schedule), the system re-fetches content from the remote source, compares it with the existing indexed content, and updates only the changed portions.

Sources:
- [frontend/src/settings/Sources.tsx:287-318]()
- [frontend/src/locale/en.json:69-77]()
- [frontend/src/api/services/userService.ts:73-74]()

For detailed information about the incremental re-ingestion process and sync implementation, see page 3.4.3.

## Upload Progress Tracking

When documents are uploaded, DocsGPT displays real-time progress through the `UploadToast` component. This provides visibility into the multi-stage upload process.

**Upload Task Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> preparing: Upload initiated
    preparing --> uploading: File transfer starts
    uploading --> training: Upload complete
    training --> completed: Processing complete
    training --> failed: Error occurs
    completed --> [*]
    failed --> [*]
    
    note right of preparing: Task created with unique ID
    note right of uploading: XHR upload with progress %
    note right of training: Background Celery task
    note right of completed: Vector store updated
```

The upload process uses `uploadSlice` in Redux to track multiple concurrent upload tasks. Each task has:

- `id` - Unique identifier (nanoid)
- `fileName` - Display name
- `progress` - Percentage (0-100)
- `status` - One of: preparing, uploading, training, completed, failed
- `taskId` - Backend task ID (from Celery)
- `errorMessage` - Error details if failed

Sources:
- [frontend/src/upload/uploadSlice.ts:20-28]()
- [frontend/src/components/UploadToast.tsx:13-45]()
- [frontend/src/upload/Upload.tsx:431-503]()

### Progress Tracking Implementation

The upload flow uses XMLHttpRequest for file uploads to enable progress tracking:

1. **Preparing** - Task created in Redux store
2. **Uploading** - XHR progress events update the percentage
3. **Training** - Backend returns `task_id`, frontend polls `/api/task_status`
4. **Completed/Failed** - Final status displayed with option to dismiss

Sources:
- [frontend/src/upload/Upload.tsx:441-503]()
- [frontend/src/api/services/userService.ts:63-64]()

## API and Storage Integration

The document management system interacts with several backend components:

### MongoDB Collections

1. **sources_collection**: Stores document metadata and configuration
   - Document name, date, type
   - Token count
   - Sync configuration for remote sources

2. **attachments_collection**: Stores attachment metadata
   - File path
   - Content
   - Token count
   - MIME type

Sources:
- [application/api/internal/routes.py:12-13]()
- [application/worker.py:21-22]()
- [application/worker.py:334-336]()

### API Endpoints

Key API endpoints for document management:

| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/upload | POST | Upload local files |
| /api/remote | POST | Ingest remote sources |
| /api/download | GET | Download document files |
| /api/upload_index | POST | Store vector indices |

Sources:
- [application/api/internal/routes.py:23-104]()
- [frontend/src/upload/Upload.tsx:417]()
- [frontend/src/upload/Upload.tsx:473]()

## Conclusion

The Document Management system in DocsGPT provides comprehensive features for handling documents throughout their lifecycle. From initial ingestion from various sources to processing, storage, and maintenance, the system offers a flexible and extensible architecture that supports different vector stores and document types.

This system forms the foundation of DocsGPT's RAG capabilities, providing the knowledge base that enables the application to answer questions with context from the uploaded documents.

---

# Page: Document Upload and Ingestion

# Document Upload and Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/assets/git_nav.svg](frontend/src/assets/git_nav.svg)
- [frontend/src/components/ConnectorAuth.tsx](frontend/src/components/ConnectorAuth.tsx)
- [frontend/src/components/FilePicker.tsx](frontend/src/components/FilePicker.tsx)
- [frontend/src/components/GoogleDrivePicker.tsx](frontend/src/components/GoogleDrivePicker.tsx)
- [frontend/src/components/Table.tsx](frontend/src/components/Table.tsx)
- [frontend/src/upload/Upload.tsx](frontend/src/upload/Upload.tsx)
- [frontend/src/upload/types/ingestor.ts](frontend/src/upload/types/ingestor.ts)

</details>



This document describes the complete document upload and ingestion pipeline in DocsGPT, covering the frontend upload modal, supported ingestor types, OAuth authentication for cloud providers, file upload mechanisms, and the background processing system that transforms uploaded documents into searchable vector embeddings.

For information about managing uploaded sources after ingestion, see [Document Chunks and Indexing](#3.4.2). For details on incremental updates and synchronization, see [Incremental Re-ingestion and Sync](#3.4.3).

## Overview

The document ingestion system follows a multi-stage asynchronous architecture:

1. **Frontend Upload Modal** - User selects ingestor type and configures upload parameters
2. **File Upload/Selection** - Local files are uploaded via XHR, or cloud files are selected through OAuth-authenticated pickers
3. **Task Submission** - Frontend submits a Celery task and receives a task ID
4. **Background Processing** - Celery worker downloads, parses, chunks, and embeds documents
5. **Vector Store Indexing** - Processed chunks are stored in a vector database for semantic search
6. **Database Updates** - Source metadata is persisted to MongoDB

```mermaid
graph TB
    User["User"]
    UploadModal["Upload.tsx<br/>Upload Modal Component"]
    IngestorSelection["Ingestor Selection<br/>local_file, crawler, url,<br/>github, reddit, google_drive"]
    FileSelection["File Selection UI"]
    LocalFilePicker["Drag & Drop<br/>react-dropzone"]
    CloudFilePicker["FilePicker.tsx<br/>OAuth + File Browser"]
    GooglePicker["GoogleDrivePicker.tsx<br/>Google Drive Picker"]
    
    UploadEndpoint["/api/upload<br/>Local file upload"]
    RemoteEndpoint["/api/remote<br/>Remote source upload"]
    
    IngestTask["ingest_task<br/>Celery worker"]
    IngestRemoteTask["ingest_remote_task<br/>Celery worker"]
    IngestConnectorTask["ingest_connector_task<br/>Celery worker"]
    
    IngestWorker["ingest_worker()<br/>application/worker.py"]
    RemoteWorker["remote_worker()<br/>application/worker.py"]
    ConnectorWorker["ingest_connector()<br/>application/worker.py"]
    
    Parser["SimpleDirectoryReader<br/>File parsing"]
    Chunker["Chunker<br/>Document chunking"]
    Embedder["embed_and_store_documents()<br/>Embedding generation"]
    
    UploadIndexEndpoint["/api/upload_index<br/>Index upload endpoint"]
    VectorStore["Vector Store<br/>FAISS/Elasticsearch/etc."]
    MongoDB["MongoDB<br/>sources collection"]
    
    User --> UploadModal
    UploadModal --> IngestorSelection
    IngestorSelection --> FileSelection
    FileSelection --> LocalFilePicker
    FileSelection --> CloudFilePicker
    FileSelection --> GooglePicker
    
    LocalFilePicker --> UploadEndpoint
    CloudFilePicker --> RemoteEndpoint
    GooglePicker --> RemoteEndpoint
    
    UploadEndpoint --> IngestTask
    RemoteEndpoint --> IngestRemoteTask
    RemoteEndpoint --> IngestConnectorTask
    
    IngestTask --> IngestWorker
    IngestRemoteTask --> RemoteWorker
    IngestConnectorTask --> ConnectorWorker
    
    IngestWorker --> Parser
    RemoteWorker --> Parser
    ConnectorWorker --> Parser
    
    Parser --> Chunker
    Chunker --> Embedder
    Embedder --> UploadIndexEndpoint
    
    UploadIndexEndpoint --> VectorStore
    UploadIndexEndpoint --> MongoDB
```

**Sources:** [frontend/src/upload/Upload.tsx](), [application/worker.py](), [application/api/internal/routes.py:36-128](), [application/api/user/tasks.py]()

## Upload Modal and User Interface

The upload modal is implemented in the `Upload` component and provides a two-step interface: ingestor selection followed by configuration.

### Component Structure

The `Upload` component [frontend/src/upload/Upload.tsx:38-913]() manages the complete upload flow using React state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `ingestor` | `IngestorConfig` | Current ingestor type, name, and configuration |
| `files` | `File[]` | Selected local files |
| `selectedFiles` | `string[]` | Selected cloud file IDs |
| `selectedFolders` | `string[]` | Selected cloud folder IDs |
| `showAdvancedOptions` | `boolean` | Toggle for advanced configuration fields |

### Ingestor Selection Interface

Users first select an ingestor type from a grid of options [frontend/src/upload/Upload.tsx:791-822](). Each option is rendered as a clickable card showing an icon and label.

```mermaid
graph LR
    IngestorOptions["IngestorFormSchemas"]
    ValidateFilter["validate() check"]
    RenderGrid["Grid of Ingestor Cards"]
    IngestorState["ingestor.type state"]
    ConfigForm["Configuration Form"]
    
    IngestorOptions --> ValidateFilter
    ValidateFilter --> RenderGrid
    RenderGrid --> IngestorState
    IngestorState --> ConfigForm
```

The available ingestors are filtered by their `validate()` function. For example, Google Drive is only shown if `VITE_GOOGLE_CLIENT_ID` is configured [frontend/src/upload/types/ingestor.ts:137-140]().

### Configuration Forms

Once an ingestor is selected, the component renders a dynamic form based on `IngestorFormSchemas` [frontend/src/upload/types/ingestor.ts:56-150](). The form includes:

- **Name input** - Required for all ingestors [frontend/src/upload/Upload.tsx:858-873]()
- **Dynamic fields** - Rendered by `renderFormFields()` based on field type [frontend/src/upload/Upload.tsx:64-97]()
- **Advanced options** - Collapsible section for optional fields [frontend/src/upload/Upload.tsx:79-94]()

#### Field Types

The component supports six field types, each rendered differently:

| Field Type | Rendered As | Example Usage |
|-----------|-------------|---------------|
| `string` | `Input` text field | URL, repository URL |
| `number` | `Input` number field | Number of posts |
| `enum` | `Dropdown` select | Choice options |
| `boolean` | `ToggleSwitch` | Enable/disable flags |
| `local_file_picker` | Drag & drop zone | Local file upload |
| `remote_file_picker` | `FilePicker` | Cloud file browser |
| `google_drive_picker` | `GoogleDrivePicker` | Google Drive picker |

**Sources:** [frontend/src/upload/Upload.tsx:99-258](), [frontend/src/upload/types/ingestor.ts:29-54]()

## Ingestor Types

DocsGPT supports six ingestor types, each with specific configuration requirements:

| Ingestor | Key | Icon | Fields | Description |
|----------|-----|------|--------|-------------|
| Local File | `local_file` | FileUploadIcon | `files` (local_file_picker) | Upload files from local filesystem |
| Web Crawler | `crawler` | CrawlerIcon | `url` (string) | Crawl website starting from URL |
| Link | `url` | UrlIcon | `url` (string) | Fetch content from single URL |
| GitHub | `github` | GithubIcon | `repo_url` (string) | Clone GitHub repository |
| Reddit | `reddit` | RedditIcon | `client_id`, `client_secret`, `user_agent`, `search_queries`, `number_posts` | Scrape Reddit posts |
| Google Drive | `google_drive` | DriveIcon | `files` (google_drive_picker) | Import from Google Drive |

### Ingestor Configuration Schema

Each ingestor is defined in `IngestorFormSchemas` [frontend/src/upload/types/ingestor.ts:56-150]() with the following structure:

```typescript
interface IngestorSchema {
  key: IngestorType;
  label: string;
  icon: string;
  heading: string;
  validate?: () => boolean;
  fields: FormField[];
}
```

### Default Configurations

Default configurations for each ingestor are stored in `IngestorDefaultConfigs` [frontend/src/upload/types/ingestor.ts:152-178]():

```typescript
const IngestorDefaultConfigs: Record<IngestorType, Omit<IngestorConfig, 'type'>> = {
  crawler: { name: '', config: { url: '' } },
  url: { name: '', config: { url: '' } },
  reddit: { name: '', config: { client_id: '', client_secret: '', user_agent: '', search_queries: '', number_posts: 10 } },
  github: { name: '', config: { repo_url: '' } },
  google_drive: { name: '', config: { file_ids: '', folder_ids: '', recursive: true } },
  local_file: { name: '', config: { files: [] } }
};
```

**Sources:** [frontend/src/upload/types/ingestor.ts:1-192]()

## File Upload Process

The upload process differs between local files and remote sources, but both follow a similar pattern: submit upload request → receive task ID → poll for status → update UI.

### Local File Upload via XHR

For local files, the `uploadFile()` function [frontend/src/upload/Upload.tsx:431-503]() uses XMLHttpRequest to enable upload progress tracking:

```mermaid
graph TB
    PrepareFormData["Prepare FormData<br/>files + name + user"]
    CreateXHR["Create XMLHttpRequest"]
    AddProgressListener["xhr.upload.addEventListener<br/>'progress'"]
    UpdateProgress["updateUploadTask<br/>progress percentage"]
    OnLoad["xhr.onload<br/>Parse response"]
    ExtractTaskId["Extract task_id"]
    StartTracking["trackTraining()<br/>Poll task status"]
    
    PrepareFormData --> CreateXHR
    CreateXHR --> AddProgressListener
    AddProgressListener --> UpdateProgress
    CreateXHR --> OnLoad
    OnLoad --> ExtractTaskId
    ExtractTaskId --> StartTracking
```

Key implementation details:

1. **FormData construction** [frontend/src/upload/Upload.tsx:432-438]()
   - Appends each file with key `'file'`
   - Includes `name` and `user` fields

2. **Progress tracking** [frontend/src/upload/Upload.tsx:450-461]()
   - Calculates percentage: `(loaded / total) * 100`
   - Dispatches `updateUploadTask` Redux action

3. **Response handling** [frontend/src/upload/Upload.tsx:463-494]()
   - Parses JSON response to extract `task_id`
   - Initiates task status polling if task_id is present

### Remote Source Upload

For remote sources (crawler, URL, GitHub, Reddit), the `uploadRemote()` function [frontend/src/upload/Upload.tsx:505-619]() constructs a different payload:

```typescript
formData.append('name', ingestor.name);
formData.append('user', 'local');
formData.append('source', ingestor.type as string);
formData.append('data', JSON.stringify(configData));
```

The endpoint selection logic [frontend/src/upload/Upload.tsx:552-555]():
- `local_file` → `/api/upload`
- All others → `/api/remote`

### Cloud Connector Upload

Cloud providers (Google Drive) use the connector flow [frontend/src/upload/Upload.tsx:539-547]():

```typescript
configData = {
  provider: ingestor.type as string,
  session_token: sessionToken,
  file_ids: selectedFiles,
  folder_ids: selectedFolders,
};
```

The `session_token` is retrieved from session storage using `getSessionToken()` [frontend/src/upload/Upload.tsx:540]().

**Sources:** [frontend/src/upload/Upload.tsx:431-619]()

## OAuth Authentication for Cloud Connectors

Cloud connectors (Google Drive, GitHub) require OAuth authentication before file selection.

### ConnectorAuth Component

The `ConnectorAuth` component [frontend/src/components/ConnectorAuth.tsx:18-194]() provides a reusable OAuth flow:

```mermaid
graph TB
    ClickConnect["User clicks<br/>Connect button"]
    FetchAuthURL["Fetch /api/connectors/auth<br/>with provider param"]
    OpenPopup["window.open()<br/>OAuth popup"]
    ListenMessage["window.addEventListener<br/>'message'"]
    ReceiveCallback["OAuth callback posts<br/>message to opener"]
    ExtractToken["Extract session_token<br/>from event.data"]
    CallOnSuccess["onSuccess callback<br/>with session_token"]
    StoreToken["setSessionToken()<br/>localStorage"]
    
    ClickConnect --> FetchAuthURL
    FetchAuthURL --> OpenPopup
    OpenPopup --> ListenMessage
    ListenMessage --> ReceiveCallback
    ReceiveCallback --> ExtractToken
    ExtractToken --> CallOnSuccess
    CallOnSuccess --> StoreToken
```

### Authentication Flow

1. **Initiate OAuth** [frontend/src/components/ConnectorAuth.tsx:65-98]()
   - Fetch authorization URL from `/api/connectors/auth?provider={provider}`
   - Open popup window with dimensions `500x600`

2. **Message Handling** [frontend/src/components/ConnectorAuth.tsx:42-63]()
   - Listen for `postMessage` events with type `connector_auth_success` or `{provider}_auth_success`
   - Extract `session_token` and `user_email` from event data

3. **Session Storage** [frontend/src/utils/providerUtils.ts]()
   - Store `session_token` in localStorage with key `{provider}_session_token`
   - Token is used for subsequent API calls

### Session Validation

Before displaying file pickers, the system validates the stored session [frontend/src/components/FilePicker.tsx:159-220]():

```typescript
const validateResponse = await fetch(`${apiHost}/api/connectors/validate-session`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`,
  },
  body: JSON.stringify({
    provider: provider,
    session_token: sessionToken,
  }),
});
```

If validation fails, the user is prompted to reconnect [frontend/src/components/FilePicker.tsx:184-188]().

**Sources:** [frontend/src/components/ConnectorAuth.tsx:1-195](), [frontend/src/components/FilePicker.tsx:159-220](), [frontend/src/components/GoogleDrivePicker.tsx:51-105]()

## Cloud File Pickers

Once authenticated, users can browse and select files from cloud providers.

### FilePicker Component

The `FilePicker` component [frontend/src/components/FilePicker.tsx:47-538]() provides a file browser interface for generic cloud providers:

#### Features

| Feature | Implementation | Description |
|---------|---------------|-------------|
| Folder Navigation | `folderPath` state | Breadcrumb-style navigation |
| File Listing | `/api/connectors/files` | Paginated file list |
| Search | Debounced search | Filter files by name |
| Infinite Scroll | `scrollContainerRef` | Load more on scroll |
| Multi-Select | Checkboxes | Select files and folders |

#### File Loading

Files are loaded via the `/api/connectors/files` endpoint [frontend/src/components/FilePicker.tsx:103-157]():

```typescript
const response = await fetch(`${apiHost}/api/connectors/files`, {
  method: 'POST',
  body: JSON.stringify({
    provider: provider,
    session_token: sessionToken,
    folder_id: folderId,
    limit: 10,
    page_token: pageToken,
    search_query: searchQuery,
  }),
});
```

The response includes:
- `files`: Array of file metadata
- `next_page_token`: Token for pagination
- `success`: Boolean status

### GoogleDrivePicker Component

The `GoogleDrivePicker` component [frontend/src/components/GoogleDrivePicker.tsx:26-419]() uses the official Google Drive Picker API for a native Google Drive experience:

```typescript
openPicker({
  clientId: clientId,
  appId: appId,
  viewId: 'DOCS',
  multiselect: true,
  token: accessToken,
  viewMimeTypes: 'application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,...',
  callbackFunction: (data) => {
    if (data.action === 'picked') {
      const docs = data.docs;
      // Process selected files
    }
  },
});
```

The picker is configured to show only supported file types [frontend/src/components/GoogleDrivePicker.tsx:148-149](), including PDFs, Office documents, and plain text files.

**Sources:** [frontend/src/components/FilePicker.tsx:1-539](), [frontend/src/components/GoogleDrivePicker.tsx:1-420]()

## Background Processing Pipeline

Once files are uploaded or selected, background Celery tasks handle the heavy processing.

### Celery Task Routing

Three main Celery tasks handle document ingestion [application/api/user/tasks.py:15-84]():

```mermaid
graph LR
    IngestTask["ingest()<br/>Local files"]
    IngestRemoteTask["ingest_remote()<br/>Remote sources"]
    IngestConnectorTask["ingest_connector_task()<br/>Cloud connectors"]
    
    IngestWorker["ingest_worker()"]
    RemoteWorker["remote_worker()"]
    ConnectorWorker["ingest_connector()"]
    
    IngestTask --> IngestWorker
    IngestRemoteTask --> RemoteWorker
    IngestConnectorTask --> ConnectorWorker
```

### Local File Processing (ingest_worker)

The `ingest_worker()` function [application/worker.py:218-361]() processes locally uploaded files:

#### Processing Steps

1. **File Download from Storage** [application/worker.py:249-295]()
   - Creates temporary directory
   - Downloads files from storage backend (local/S3)
   - Preserves directory structure
   - Extracts ZIP files recursively [application/worker.py:67-95]()

2. **Document Parsing** [application/worker.py:300-308]()
   ```python
   reader = SimpleDirectoryReader(
       input_dir=temp_dir,
       input_files=input_files,
       recursive=recursive,
       required_exts=formats,
       exclude_hidden=exclude,
       file_metadata=metadata_from_filename,
   )
   raw_docs = reader.load_data()
   ```

3. **Chunking** [application/worker.py:313-319]()
   ```python
   chunker = Chunker(
       chunking_strategy="classic_chunk",
       max_tokens=MAX_TOKENS,  # 1250
       min_tokens=MIN_TOKENS,  # 150
       duplicate_headers=False,
   )
   raw_docs = chunker.chunk(documents=raw_docs)
   ```

4. **Embedding Generation** [application/worker.py:328-330]()
   ```python
   embed_and_store_documents(docs, vector_store_path, id, self)
   ```
   This function generates embeddings for each chunk and stores them in the vector store.

5. **Token Counting** [application/worker.py:330]()
   ```python
   tokens = count_tokens_docs(docs)
   ```

6. **Index Upload** [application/worker.py:337-349]()
   Constructs metadata and calls `upload_index()`:
   ```python
   file_data = {
       "name": job_name,
       "file": filename,
       "user": user,
       "tokens": tokens,
       "retriever": retriever,
       "id": str(id),
       "type": "local",
       "file_path": file_path,
       "directory_structure": json.dumps(directory_structure),
   }
   upload_index(vector_store_path, file_data)
   ```

### Remote Source Processing (remote_worker)

The `remote_worker()` function [application/worker.py:680-751]() handles web crawling and remote fetching:

#### Key Differences from Local Processing

1. **Remote Loader** [application/worker.py:697-699]()
   ```python
   remote_loader = RemoteCreator.create_loader(loader)
   raw_docs = remote_loader.load_data(source_data)
   ```
   The `RemoteCreator` factory returns specialized loaders for different source types (crawler, GitHub, Reddit, etc.).

2. **Metadata Structure** [application/worker.py:723-732]()
   Includes `remote_data` and `sync_frequency` for scheduled re-ingestion:
   ```python
   file_data = {
       "name": name_job,
       "user": user,
       "tokens": tokens,
       "retriever": retriever,
       "id": str(id),
       "type": loader,
       "remote_data": source_data,
       "sync_frequency": sync_frequency,
   }
   ```

### Connector Processing (ingest_connector)

The connector worker [application/worker.py:877-1040]() handles OAuth-authenticated cloud providers:

#### Connector Flow

1. **Session Validation** [application/worker.py:894-903]()
   Validates the OAuth session token before proceeding

2. **File Download** [application/worker.py:906-960]()
   Uses provider-specific connector to download files:
   ```python
   connector = ConnectorCreator.create_connector(
       source_type, session_token=session_token
   )
   connector.download_files(
       file_ids=file_ids,
       folder_ids=folder_ids,
       destination=temp_dir,
       recursive=recursive,
   )
   ```

3. **Processing** [application/worker.py:970-1040]()
   Same as local file processing: parse → chunk → embed → index

**Sources:** [application/worker.py:218-361](), [application/worker.py:680-751](), [application/worker.py:877-1040](), [application/api/user/tasks.py:15-84]()

## Vector Store and Database Updates

After processing, the system uploads the index and updates MongoDB.

### Index Upload Endpoint

The `/api/upload_index` endpoint [application/api/internal/routes.py:36-128]() receives the processed index:

```mermaid
graph TB
    ReceiveRequest["POST /api/upload_index"]
    ExtractData["Extract form data<br/>name, tokens, id, type, etc."]
    CheckVectorStore["settings.VECTOR_STORE == 'faiss'?"]
    SaveFAISS["Save index.faiss<br/>and index.pkl to storage"]
    SkipFiles["Skip file save<br/>(other vector stores)"]
    CheckExisting["sources_collection.find_one<br/>by _id"]
    UpdateDocument["update_one()<br/>Set metadata"]
    InsertDocument["insert_one()<br/>New source document"]
    
    ReceiveRequest --> ExtractData
    ExtractData --> CheckVectorStore
    CheckVectorStore -->|Yes| SaveFAISS
    CheckVectorStore -->|No| SkipFiles
    SaveFAISS --> CheckExisting
    SkipFiles --> CheckExisting
    CheckExisting -->|Exists| UpdateDocument
    CheckExisting -->|Not exists| InsertDocument
```

### MongoDB Source Document

The sources collection stores metadata for each ingested source [application/api/internal/routes.py:88-127]():

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Unique source identifier |
| `user` | string | Owner user identifier |
| `name` | string | Display name |
| `date` | datetime | Last updated timestamp |
| `model` | string | Embedding model used |
| `type` | string | Ingestor type (local, crawler, etc.) |
| `tokens` | int | Total token count |
| `retriever` | string | Retriever type (classic, etc.) |
| `remote_data` | object | Remote source configuration (if applicable) |
| `sync_frequency` | string | Sync schedule (never, daily, weekly, monthly) |
| `file_path` | string | Storage path for local files |
| `directory_structure` | object | Nested directory structure with file metadata |

### Directory Structure

The `directory_structure` field [application/worker.py:310-311](), [application/api/internal/routes.py:53-62]() stores a nested representation of the source's file hierarchy:

```json
{
  "folder1": {
    "file1.pdf": {
      "type": "file",
      "size_bytes": 12345,
      "token_count": 5000
    },
    "subfolder": {
      "file2.txt": {
        "type": "file",
        "size_bytes": 6789,
        "token_count": 2500
      }
    }
  }
}
```

This structure is used for incremental re-ingestion (see [Incremental Re-ingestion and Sync](#3.4.3)) to detect which files have been added or removed.

**Sources:** [application/api/internal/routes.py:36-128](), [application/worker.py:337-349]()

## Task Status Polling and Progress Updates

The frontend polls the backend for task status to provide real-time progress updates.

### Frontend Polling Loop

The `trackTraining()` function [frontend/src/upload/Upload.tsx:304-408]() implements the polling mechanism:

```mermaid
graph TB
    StartPolling["trackTraining()<br/>Called with task_id"]
    InitPoll["setTimeout(poll, 3000)<br/>Initial 3s delay"]
    FetchStatus["userService.getTaskStatus()<br/>/api/task_status"]
    CheckStatus["Check data.status"]
    Success["status === 'SUCCESS'"]
    Failure["status === 'FAILURE'"]
    Progress["status === 'PROGRESS'"]
    UpdateRedux["updateUploadTask()<br/>Redux action"]
    RefreshDocs["getDocs() + setSourceDocs<br/>Refresh source list"]
    ScheduleNext["setTimeout(poll, 5000)<br/>Next poll in 5s"]
    
    StartPolling --> InitPoll
    InitPoll --> FetchStatus
    FetchStatus --> CheckStatus
    CheckStatus --> Success
    CheckStatus --> Failure
    CheckStatus --> Progress
    Success --> RefreshDocs
    Success --> UpdateRedux
    Failure --> UpdateRedux
    Progress --> UpdateRedux
    Progress --> ScheduleNext
    ScheduleNext --> FetchStatus
```

### Task Status Response Format

The `/api/task_status` endpoint returns different response structures based on task state:

| Status | Response Fields | Frontend Action |
|--------|----------------|-----------------|
| `PROGRESS` | `status`, `result.current` (0-100) | Update progress bar [frontend/src/upload/Upload.tsx:381-391]() |
| `SUCCESS` | `status`, `result.limited` (boolean) | Mark completed or show limit warning [frontend/src/upload/Upload.tsx:322-374]() |
| `FAILURE` | `status`, `result.message` | Display error message [frontend/src/upload/Upload.tsx:375-380]() |
| Error | `success: false`, `message` | Display error and stop polling [frontend/src/upload/Upload.tsx:313-320]() |

### Redux State Management

Upload tasks are managed through the `uploadSlice` [frontend/src/upload/uploadSlice.ts]() with actions:

1. **addUploadTask** - Initialize new task with `preparing` status
   ```typescript
   dispatch(addUploadTask({
     id: clientTaskId,
     fileName: displayName,
     progress: 0,
     status: 'preparing',
   }))
   ```

2. **updateUploadTask** - Update task state
   ```typescript
   dispatch(updateUploadTask({
     id: clientTaskId,
     updates: {
       status: 'training',
       progress: 50,
     },
   }))
   ```

Task statuses include: `preparing`, `uploading`, `training`, `completed`, `failed`.

### Source List Update

Upon successful completion, the frontend refreshes the source list [frontend/src/upload/Upload.tsx:328-349]():

1. Fetch updated docs via `getDocs(token)`
2. Dispatch `setSourceDocs` to update Redux store
3. Identify newly added source by comparing IDs
4. Dispatch `setSelectedDocs` to auto-select the new source

This ensures the UI immediately reflects the new source without requiring a page refresh.

**Sources:** [frontend/src/upload/Upload.tsx:304-408](), [frontend/src/upload/uploadSlice.ts]()

## Supported File Formats

The system supports a wide range of document formats through the drag-and-drop configuration [frontend/src/upload/Upload.tsx:670-691]():

| Format | Extension | MIME Type |
|--------|-----------|-----------|
| PDF | `.pdf` | `application/pdf` |
| Plain Text | `.txt` | `text/plain` |
| reStructuredText | `.rst` | `text/x-rst` |
| Markdown | `.md` | `text/x-markdown` |
| Word | `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| ZIP Archive | `.zip` | `application/zip` |
| JSON | `.json` | `application/json` |
| CSV | `.csv` | `text/csv` |
| HTML | `.html` | `text/html` |
| EPUB | `.epub` | `application/epub+zip` |
| Excel | `.xlsx` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| PowerPoint | `.pptx` | `application/vnd.openxmlformats-officedocument.presentationml.presentation` |
| Images | `.png`, `.jpg`, `.jpeg` | `image/png`, `image/jpeg` |

The maximum file size is 25 MB [frontend/src/upload/Upload.tsx:669]().

**Sources:** [frontend/src/upload/Upload.tsx:663-691]()

## Error Handling

The system implements comprehensive error handling at multiple levels:

### Frontend Error Handling

1. **Upload Validation** [frontend/src/upload/Upload.tsx:693-754]()
   - Checks for required fields
   - Validates file selection
   - Disables submit button when invalid

2. **XHR Error Handling** [frontend/src/upload/Upload.tsx:492-498]()
   ```typescript
   xhr.onerror = () => {
     handleTaskFailure(clientTaskId);
   };
   ```

3. **Task Status Error Handling** [frontend/src/upload/Upload.tsx:313-320]()
   - Displays error messages from backend
   - Stops polling on failure
   - Updates Redux state with error

### Backend Error Handling

1. **Worker Try-Catch** [application/worker.py:250-252](), [application/worker.py:696-738]()
   - Wraps processing in try-catch blocks
   - Logs errors with traceback
   - Re-raises exceptions for Celery to handle

2. **File Download Errors** [application/worker.py:273-277]()
   - Continues processing remaining files if one fails
   - Logs individual file errors

3. **Validation Errors**
   - Session validation failures [frontend/src/components/FilePicker.tsx:184-188]()
   - OAuth callback errors [frontend/src/components/ConnectorAuth.tsx:56-62]()

**Sources:** [frontend/src/upload/Upload.tsx:289-302](), [frontend/src/upload/Upload.tsx:693-754](), [application/worker.py:250-252]()

---

# Page: Document Chunks and Indexing

# Document Chunks and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This page explains the chunk management system in DocsGPT, including the UI for viewing and editing chunks, CRUD operations, pagination, search filtering, and the relationship between documents, paths, and chunks stored in vector databases.

For information about the initial document upload and ingestion process that creates chunks, see [Document Upload and Ingestion](#3.4.1). For information about incremental updates to chunks when sources are re-ingested, see [Incremental Re-ingestion and Sync](#3.4.3).

## Overview

After documents are ingested through the upload pipeline, they are split into **chunks**—smaller text segments that serve as the atomic units for semantic search and retrieval-augmented generation (RAG). Each chunk is:

- Embedded as a vector and stored in a vector database (FAISS, Elasticsearch, Qdrant, etc.)
- Associated with metadata including source file path, token count, and title
- Searchable through the chunk management interface
- Editable through CRUD operations

The chunk management system provides a UI for viewing, searching, adding, editing, and deleting chunks within a source document, with support for directory-based navigation when sources contain multiple files.

Sources: [application/worker.py:313-328](), [frontend/src/components/Chunks.tsx:1-698]()

## Chunk Data Model

### Chunk Structure

```mermaid
graph TB
    Chunk["Chunk Object"]
    
    subgraph "Core Fields"
        DocId["doc_id<br/>(unique identifier)"]
        Text["text<br/>(chunk content)"]
    end
    
    subgraph "Metadata Fields"
        Source["metadata.source<br/>(file path)"]
        SourceId["metadata.source_id<br/>(document ID)"]
        Title["metadata.title<br/>(chunk title)"]
        TokenCount["metadata.token_count<br/>(number of tokens)"]
    end
    
    Chunk --> DocId
    Chunk --> Text
    Chunk --> Source
    Chunk --> SourceId
    Chunk --> Title
    Chunk --> TokenCount
    
    VectorStore["Vector Store<br/>(FAISS/Elasticsearch/Qdrant)"]
    MongoDB["MongoDB sources collection"]
    
    Chunk -.stored in.-> VectorStore
    Source -.references.-> MongoDB
```

**Chunk Type Definition**

The TypeScript type for chunks in the frontend is defined as:

| Field | Type | Description |
|-------|------|-------------|
| `doc_id` | `string` | Unique identifier for the chunk in the vector store |
| `text` | `string` | The actual text content of the chunk |
| `metadata` | `object` | Additional information about the chunk |
| `metadata.source` | `string` | Relative file path within the source (e.g., `"docs/intro.md"`) |
| `metadata.source_id` | `string` | MongoDB ObjectId of the parent source document |
| `metadata.title` | `string` | Optional title or heading for the chunk |
| `metadata.token_count` | `number` | Number of tokens in the chunk text |

Sources: [frontend/src/components/Chunks.tsx:18](), [application/worker.py:176-180]()

## Chunk Management UI Component

### Component Architecture

```mermaid
graph TB
    ChunksComponent["Chunks Component<br/>frontend/src/components/Chunks.tsx"]
    
    subgraph "Props"
        DocumentId["documentId: string"]
        DocumentName["documentName: string"]
        HandleGoBack["handleGoBack: () => void"]
        Path["path?: string"]
        OnFileSearch["onFileSearch?: (query) => SearchResult[]"]
        OnFileSelect["onFileSelect?: (path) => void"]
    end
    
    subgraph "State"
        PaginatedChunks["paginatedChunks: ChunkType[]"]
        Page["page: number"]
        PerPage["perPage: number"]
        TotalChunks["totalChunks: number"]
        SearchTerm["searchTerm: string"]
        EditingChunk["editingChunk: ChunkType | null"]
        IsAddingChunk["isAddingChunk: boolean"]
    end
    
    subgraph "Child Components"
        LineNumberedTextarea["LineNumberedTextarea<br/>(chunk editor)"]
        PaginationComp["Pagination<br/>(page controls)"]
        ConfirmationModal["ConfirmationModal<br/>(delete confirm)"]
    end
    
    subgraph "API Services"
        GetChunks["userService.getDocumentChunks()"]
        AddChunk["userService.addChunk()"]
        UpdateChunk["userService.updateChunk()"]
        DeleteChunk["userService.deleteChunk()"]
    end
    
    ChunksComponent --> DocumentId
    ChunksComponent --> Path
    ChunksComponent --> PaginatedChunks
    ChunksComponent --> EditingChunk
    
    ChunksComponent --> LineNumberedTextarea
    ChunksComponent --> PaginationComp
    ChunksComponent --> ConfirmationModal
    
    ChunksComponent --> GetChunks
    ChunksComponent --> AddChunk
    ChunksComponent --> UpdateChunk
    ChunksComponent --> DeleteChunk
```

The `Chunks` component is the main UI for chunk management. It displays chunks in a paginated grid view, with each chunk shown as a card containing the token count and a preview of the text content.

Sources: [frontend/src/components/Chunks.tsx:97-113]()

### View Modes

The component operates in three distinct modes:

1. **List View**: Displays paginated chunk cards with search filtering
2. **Edit View**: Shows a single chunk with a line-numbered editor for modification
3. **Add View**: Provides an empty line-numbered editor to create a new chunk

Mode transitions are controlled by state variables `editingChunk` and `isAddingChunk`.

Sources: [frontend/src/components/Chunks.tsx:128-135]()

### Line-Numbered Text Editor

```mermaid
graph LR
    LineNumberedTextarea["LineNumberedTextarea Component"]
    
    subgraph "Features"
        LineNumbers["Dynamic line numbers<br/>(left gutter)"]
        AutoHeight["Auto-height calculation<br/>(based on content + viewport)"]
        ReadOnly["Read-only mode<br/>(editable prop)"]
        DoubleClick["Double-click to edit<br/>(onDoubleClick handler)"]
    end
    
    LineNumberedTextarea --> LineNumbers
    LineNumberedTextarea --> AutoHeight
    LineNumberedTextarea --> ReadOnly
    LineNumberedTextarea --> DoubleClick
    
    Textarea["<textarea> element<br/>(synchronized height)"]
    LineNumberDiv["Line number div<br/>(absolute positioned)"]
    
    LineNumberedTextarea --> Textarea
    LineNumberedTextarea --> LineNumberDiv
```

The line-numbered textarea provides a code-editor-like experience for viewing and editing chunk text. It automatically calculates the required number of lines based on content length and viewport height, ensuring the editor fills the available space.

Sources: [frontend/src/components/Chunks.tsx:23-90]()

## CRUD Operations

### API Endpoints

| Operation | Method | Endpoint | Request Body | Response |
|-----------|--------|----------|--------------|----------|
| **Read** | GET | `/api/get_chunks` | Query params: `id`, `page`, `per_page`, `path`, `search` | `{ chunks: [], page: number, per_page: number, total: number }` |
| **Create** | POST | `/api/add_chunk` | `{ id: string, text: string, metadata: object }` | Success status |
| **Update** | PUT | `/api/update_chunk` | `{ id: string, chunk_id: string, text: string, metadata: object }` | Success status |
| **Delete** | DELETE | `/api/delete_chunk` | Query params: `id`, `chunk_id` | Success status |

Sources: [frontend/src/api/endpoints.ts:43-56]()

### Read: Fetching Chunks

```mermaid
sequenceDiagram
    participant UI as "Chunks Component"
    participant Service as "userService"
    participant API as "GET /api/get_chunks"
    participant VectorStore as "Vector Store"
    
    UI->>Service: getDocumentChunks(docId, page, perPage, token, path, search)
    Service->>API: GET request with params
    API->>VectorStore: Query chunks with filters
    VectorStore-->>API: Chunk data
    API-->>Service: { chunks: [], page, per_page, total }
    Service-->>UI: Response
    UI->>UI: setPaginatedChunks(data.chunks)
    UI->>UI: setTotalChunks(data.total)
```

The `fetchChunks` function retrieves paginated chunks from the backend with optional filtering by file path and search term. The response includes the chunk array, current page number, items per page, and total chunk count.

Sources: [frontend/src/components/Chunks.tsx:139-168](), [frontend/src/api/services/userService.ts:87-98]()

### Create: Adding a Chunk

When adding a new chunk, the user enters text in the line-numbered editor and clicks "Add". The frontend constructs metadata including the source path and source ID:

```typescript
const metadata = {
  source: path || documentName,
  source_id: documentId,
  title: title,
};

userService.addChunk({
  id: documentId,
  text: text,
  metadata: metadata,
}, token);
```

After successful creation, the chunk list is refreshed to show the new chunk.

Sources: [frontend/src/components/Chunks.tsx:170-200]()

### Update: Editing a Chunk

```mermaid
graph TB
    ClickCard["User clicks chunk card"]
    SetEditingChunk["setEditingChunk(chunk)"]
    DisplayEditor["Display LineNumberedTextarea<br/>in read-only mode"]
    
    ClickCard --> SetEditingChunk
    SetEditingChunk --> DisplayEditor
    
    ClickEdit["User clicks Edit button"]
    SetIsEditing["setIsEditing(true)"]
    EnableEditor["Enable text editing"]
    
    DisplayEditor --> ClickEdit
    ClickEdit --> SetIsEditing
    SetIsEditing --> EnableEditor
    
    ModifyText["User modifies text"]
    ClickSave["User clicks Save"]
    CheckChanges["Compare with original"]
    
    EnableEditor --> ModifyText
    ModifyText --> ClickSave
    ClickSave --> CheckChanges
    
    HasChanges{"Has changes?"}
    CallUpdateAPI["userService.updateChunk()"]
    RefreshList["fetchChunks()"]
    
    CheckChanges --> HasChanges
    HasChanges -->|Yes| CallUpdateAPI
    HasChanges -->|No| DisplayEditor
    CallUpdateAPI --> RefreshList
    RefreshList --> DisplayEditor
```

The update flow uses a two-phase editing model:
1. Clicking a chunk card opens it in read-only view mode
2. Clicking "Edit" enables the textarea for modification
3. Changes are only saved when the user clicks "Save" and the text differs from the original

The update endpoint only modifies the `text` and `metadata.title` fields. Other metadata like `source` and `token_count` are managed by the backend.

Sources: [frontend/src/components/Chunks.tsx:202-236](), [frontend/src/components/Chunks.tsx:345-408]()

### Delete: Removing a Chunk

Deletion requires confirmation through a modal dialog. When confirmed, the `deleteChunk` API is called with the document ID and chunk ID:

```
DELETE /api/delete_chunk?id={documentId}&chunk_id={chunkId}
```

The vector store removes the chunk by its `doc_id`, and the UI refreshes to reflect the deletion.

Sources: [frontend/src/components/Chunks.tsx:238-270](), [frontend/src/api/endpoints.ts:54-55]()

## Pagination and Search

### Pagination Controls

```mermaid
graph LR
    PaginationState["Pagination State"]
    
    subgraph "State Variables"
        CurrentPage["page: number<br/>(current page)"]
        RowsPerPage["perPage: number<br/>(5, 10, 15, 25)"]
        TotalItems["totalChunks: number"]
    end
    
    PaginationState --> CurrentPage
    PaginationState --> RowsPerPage
    PaginationState --> TotalItems
    
    PaginationComponent["Pagination Component<br/>frontend/src/components/DocumentPagination"]
    
    subgraph "Controls"
        FirstPage["First Page button"]
        PrevPage["Previous Page button"]
        NextPage["Next Page button"]
        LastPage["Last Page button"]
        PerPageSelect["Rows per page dropdown"]
    end
    
    PaginationComponent --> FirstPage
    PaginationComponent --> PrevPage
    PaginationComponent --> NextPage
    PaginationComponent --> LastPage
    PaginationComponent --> PerPageSelect
    
    TotalPages["totalPages = Math.ceil(totalChunks / perPage)"]
    TotalItems --> TotalPages
```

The pagination component appears at the bottom of the chunk list when `totalChunks > perPage`. It provides navigation buttons and a dropdown to select the number of items per page (5, 10, 15, or 25).

Changing the page or rows per page triggers a new API call to fetch the corresponding chunk data.

Sources: [frontend/src/components/Chunks.tsx:669-679]()

### Search Filtering

The chunk management interface supports two types of search:

#### Text Search (Within Chunks)

A search input field at the top of the chunk list filters chunks by their text content:

```typescript
const [searchTerm, setSearchTerm] = useState<string>('');

// Debounced search with 300ms delay
useEffect(() => {
  const delayDebounceFn = setTimeout(() => {
    if (page !== 1) {
      setPage(1);  // Reset to first page
    } else {
      fetchChunks();
    }
  }, 300);
  return () => clearTimeout(delayDebounceFn);
}, [searchTerm]);
```

The search term is passed as a query parameter to the backend, which performs the filtering before returning results.

Sources: [frontend/src/components/Chunks.tsx:127](), [frontend/src/components/Chunks.tsx:272-282]()

#### File Search (Within Directory Structure)

When a source contains multiple files, a separate file search input allows users to search for specific files or directories:

```typescript
const handleFileSearchChange = (query: string) => {
  setFileSearchQuery(query);
  if (query.trim() && onFileSearch) {
    const results = onFileSearch(query);  // Returns SearchResult[]
    setFileSearchResults(results);
  }
};
```

Search results display in a dropdown with file/folder icons, and clicking a result navigates to that path.

Sources: [frontend/src/components/Chunks.tsx:440-463](), [frontend/src/components/Chunks.tsx:475-528]()

## Directory Structure and Navigation

### Path-Based Chunk Filtering

When a source document is actually a directory containing multiple files, chunks can be filtered by file path. The `path` prop determines which file's chunks are displayed:

```
GET /api/get_chunks?id={docId}&page=1&per_page=10&path=docs/intro.md
```

This returns only chunks where `metadata.source` matches the specified path.

Sources: [frontend/src/api/endpoints.ts:43-52]()

### Breadcrumb Navigation

```mermaid
graph LR
    Breadcrumb["Path Breadcrumb Display"]
    
    BackButton["Back Button<br/>(ArrowLeft icon)"]
    DocumentName["Document Name<br/>(purple highlight)"]
    Separator1["/"]
    PathPart1["Path Part 1<br/>(purple if navigable)"]
    Separator2["/"]
    PathPart2["Path Part 2<br/>(gray if current)"]
    
    Breadcrumb --> BackButton
    Breadcrumb --> DocumentName
    Breadcrumb --> Separator1
    Breadcrumb --> PathPart1
    Breadcrumb --> Separator2
    Breadcrumb --> PathPart2
```

The breadcrumb navigation shows the document name followed by the path parts, separated by forward slashes. The path is split by `/` and each segment is rendered with different styling:

- Earlier segments (navigable directories) appear in purple
- The final segment (current file) appears in gray
- Separators use gray color

The back button's behavior depends on the current context:
- If editing a chunk: returns to chunk list view
- If adding a chunk: cancels and returns to list view
- Otherwise: calls `handleGoBack()` to return to the parent view

Sources: [frontend/src/components/Chunks.tsx:137-138](), [frontend/src/components/Chunks.tsx:295-342]()

### Directory Structure API

The directory structure for a source is stored in MongoDB and can be retrieved via:

```
GET /api/directory_structure?id={docId}
```

This endpoint returns a nested object representing the file tree, with each file containing metadata like token count and file size:

```json
{
  "docs": {
    "intro.md": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 250
    },
    "api": {
      "endpoints.md": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 500
      }
    }
  }
}
```

Sources: [frontend/src/api/endpoints.ts:58-59](), [application/api/internal/routes.py:53-62]()

## Backend Storage and Retrieval

### Vector Store Integration

Chunks are stored in the configured vector store (FAISS, Elasticsearch, Qdrant, Milvus, or LanceDB). The vector store interface provides methods for chunk operations:

```python
# VectorCreator creates the appropriate vector store instance
vector_store = VectorCreator.create_vectorstore(
    settings.VECTOR_STORE,
    source_id,
    settings.EMBEDDINGS_KEY,
)

# CRUD operations
vector_store.add_chunk(text, metadata=meta)
vector_store.get_chunks()  # Returns all chunks
vector_store.delete_chunk(chunk_id)
```

Sources: [application/worker.py:508-512]()

### Chunk Creation During Ingestion

When documents are ingested, the `Chunker` class splits them into appropriately-sized chunks:

```python
chunker = Chunker(
    chunking_strategy="classic_chunk",
    max_tokens=MAX_TOKENS,  # 1250
    min_tokens=MIN_TOKENS,  # 150
    duplicate_headers=False,
)
raw_docs = chunker.chunk(documents=raw_docs)
```

After chunking, the chunks are embedded and stored:

```python
docs = [Document.to_langchain_format(raw_doc) for raw_doc in raw_docs]
embed_and_store_documents(docs, vector_store_path, id, self)
```

Each chunk's metadata includes the source file path (relative to the document root) and token count.

Sources: [application/worker.py:313-328](), [application/parser/chunking.py]()

### MongoDB Metadata Storage

While chunk embeddings and text content live in the vector store, the source document metadata is stored in MongoDB's `sources` collection:

```python
sources_collection.insert_one({
    "_id": ObjectId(id),
    "user": user,
    "name": job_name,
    "tokens": tokens,  # Total token count
    "retriever": retriever,
    "type": type,
    "file_path": file_path,
    "directory_structure": directory_structure,  # Nested file tree
    "date": datetime.datetime.now(),
})
```

The `directory_structure` field contains a nested dictionary mapping file paths to metadata, enabling the file tree navigation and path-based filtering.

Sources: [application/api/internal/routes.py:110-126](), [application/worker.py:337-347]()

### Incremental Updates

When a source is re-ingested (see [Incremental Re-ingestion and Sync](#3.4.3)), the system compares the old and new directory structures to determine which files were added or removed:

```python
old_files = _flatten_directory_structure(old_directory_structure)
new_files = _flatten_directory_structure(directory_structure)

added_files = sorted(new_files - old_files)
removed_files = sorted(old_files - new_files)

# Delete chunks from removed files
for chunk in vector_store.get_chunks():
    if chunk.metadata.get("source") in removed_files:
        vector_store.delete_chunk(chunk.doc_id)

# Add chunks from new files
# (process only added_files through the ingestion pipeline)
```

This ensures the vector store stays synchronized with the source document's actual file contents.

Sources: [application/worker.py:458-550]()

---

# Page: Incremental Re-ingestion and Sync

# Incremental Re-ingestion and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)

</details>



## Purpose and Scope

This document covers DocsGPT's incremental update system for document sources. When a source is re-ingested, the system intelligently detects changes by comparing directory structures, adding only new content and removing deleted content without re-processing unchanged files. The system also supports scheduled automatic synchronization for remote sources (web crawlers, connectors) on daily, weekly, or monthly intervals.

For information about initial document ingestion, see [Document Upload and Ingestion](#3.4.1). For managing document chunks after ingestion, see [Document Chunks and Indexing](#3.4.2).

## System Overview

The incremental update system consists of three primary mechanisms:

1. **On-demand Re-ingestion**: Manually triggered re-processing of a source that uses directory structure comparison to detect changes
2. **Scheduled Syncs**: Periodic background tasks that automatically re-ingest remote sources (crawlers, connectors) based on configured frequency
3. **Operation Mode Parameter**: Both remote sources and connectors support `operation_mode='sync'` for updating existing sources

```mermaid
graph TB
    subgraph "Trigger Mechanisms"
        Manual["Manual Re-ingestion<br/>User-initiated"]
        CeleryBeat["Celery Beat<br/>Periodic scheduler"]
        ConnectorSync["Connector Sync<br/>Cloud provider updates"]
    end
    
    subgraph "Task Queue"
        ReingestTask["reingest_source_task<br/>application/api/user/tasks.py:28-32"]
        ScheduleSyncs["schedule_syncs<br/>application/api/user/tasks.py:36-38"]
        IngestConnector["ingest_connector_task<br/>application/api/user/tasks.py:54-84"]
    end
    
    subgraph "Worker Functions"
        ReingestWorker["reingest_source_worker<br/>application/worker.py:363-677"]
        SyncWorker["sync_worker<br/>application/worker.py:783-804"]
        ConnectorWorker["ingest_connector<br/>operation_mode='sync'<br/>application/worker.py:927-1128"]
    end
    
    subgraph "Core Operations"
        CompareStructure["Compare Directory<br/>Structures"]
        DetectDelta["Detect Added/<br/>Removed Files"]
        UpdateChunks["Add/Delete<br/>Chunks"]
        UpdateMongo["Update MongoDB<br/>sources collection"]
    end
    
    Manual --> ReingestTask
    CeleryBeat --> ScheduleSyncs
    ConnectorSync --> IngestConnector
    
    ReingestTask --> ReingestWorker
    ScheduleSyncs --> SyncWorker
    IngestConnector --> ConnectorWorker
    
    ReingestWorker --> CompareStructure
    CompareStructure --> DetectDelta
    DetectDelta --> UpdateChunks
    UpdateChunks --> UpdateMongo
    
    SyncWorker -.iterates sources.-> ConnectorWorker
    ConnectorWorker -.full re-ingest.-> UpdateMongo
    
    style ReingestWorker fill:#7D54D1,color:#fff
    style SyncWorker fill:#9B7ED9,color:#fff
    style UpdateChunks fill:#2196F3,color:#fff
```

**Sources**: [application/worker.py:363-677](), [application/api/user/tasks.py:1-113]()

## Directory Structure Tracking

Every ingested source stores a `directory_structure` field in the MongoDB `sources` collection. This structure is a nested dictionary representing the file hierarchy with metadata for each file.

### Directory Structure Format

```mermaid
graph LR
    Root["Root Directory<br/>dictionary"]
    Folder1["Subfolder<br/>nested dict"]
    Folder2["Another Folder<br/>nested dict"]
    File1["file1.md<br/>{type, size_bytes, token_count}"]
    File2["file2.pdf<br/>{type, size_bytes, token_count}"]
    File3["doc.txt<br/>{type, size_bytes, token_count}"]
    
    Root --> Folder1
    Root --> Folder2
    Root --> File1
    Folder1 --> File2
    Folder2 --> File3
```

**Sources**: [application/worker.py:310-311](), [application/worker.py:445-449]()

### Example Directory Structure

```json
{
  "docs": {
    "getting-started.md": {
      "type": "file",
      "size_bytes": 2048,
      "token_count": 512
    },
    "api": {
      "authentication.md": {
        "type": "file",
        "size_bytes": 4096,
        "token_count": 1024
      }
    }
  }
}
```

The directory structure is:
- Built during initial ingestion by `SimpleDirectoryReader` at [application/worker.py:310]()
- Stored as JSON in MongoDB via `upload_index` endpoint at [application/api/internal/routes.py:53-62]()
- Retrieved and parsed during re-ingestion at [application/worker.py:451-456]()

**Sources**: [application/worker.py:300-312](), [application/api/internal/routes.py:36-127]()

## Incremental Re-ingestion Process

The `reingest_source_worker` function implements delta detection by comparing old and new directory structures.

### Workflow Diagram

```mermaid
sequenceDiagram
    participant API as "API Endpoint"
    participant Task as "reingest_source_task"
    participant Worker as "reingest_source_worker"
    participant Storage as "Storage Backend"
    participant Reader as "SimpleDirectoryReader"
    participant VS as "Vector Store"
    participant Mongo as "MongoDB sources"
    
    API->>Task: Trigger re-ingestion
    Task->>Worker: source_id, user
    
    Worker->>Mongo: Find source by _id
    Mongo-->>Worker: source document
    
    Worker->>Storage: Download all files
    Storage-->>Worker: File contents
    
    Worker->>Reader: Load from temp directory
    Reader-->>Worker: New directory_structure
    
    Worker->>Worker: Load old directory_structure
    Worker->>Worker: _flatten_directory_structure(old)
    Worker->>Worker: _flatten_directory_structure(new)
    Worker->>Worker: Compute added_files, removed_files
    
    alt Changes detected
        Worker->>VS: get_chunks()
        loop For each chunk
            alt Chunk source in removed_files
                Worker->>VS: delete_chunk(chunk_id)
            end
        end
        
        alt New files exist
            Worker->>Reader: Load added files only
            Reader-->>Worker: Raw documents
            Worker->>Worker: Chunk documents
            loop For each chunk
                Worker->>VS: add_chunk(text, metadata)
            end
        end
        
        Worker->>Mongo: Update directory_structure, date, tokens
    else No changes
        Worker-->>Task: {status: "no_changes"}
    end
    
    Worker-->>Task: {status, added_files, removed_files, chunks_added, chunks_deleted}
```

**Sources**: [application/worker.py:363-677]()

### Delta Detection Algorithm

The system flattens both old and new directory structures into sets of file paths for comparison:

| Step | Function | Purpose |
|------|----------|---------|
| 1. Retrieve source | [application/worker.py:385-387]() | Load source metadata from MongoDB |
| 2. Download files | [application/worker.py:398-419]() | Copy all files from storage to temp directory |
| 3. Build new structure | [application/worker.py:421-448]() | Use `SimpleDirectoryReader` to scan current files |
| 4. Load old structure | [application/worker.py:451-456]() | Parse stored `directory_structure` from MongoDB |
| 5. Flatten structures | [application/worker.py:458-473]() | Convert nested dicts to flat file path sets |
| 6. Compute delta | [application/worker.py:475-479]() | `added_files = new - old`, `removed_files = old - new` |

**Sources**: [application/worker.py:363-506]()

### Flattening Algorithm

The `_flatten_directory_structure` function recursively traverses the nested dictionary:

```python
def _flatten_directory_structure(struct, prefix=""):
    files = set()
    if isinstance(struct, dict):
        for name, meta in struct.items():
            current_path = os.path.join(prefix, name) if prefix else name
            if isinstance(meta, dict) and ("type" in meta and "size_bytes" in meta):
                # This is a file entry
                files.add(current_path)
            elif isinstance(meta, dict):
                # This is a directory, recurse
                files |= _flatten_directory_structure(meta, current_path)
    return files
```

**Sources**: [application/worker.py:458-473]()

### Chunk Operations

Once file deltas are identified, the worker updates the vector store:

#### Deletion Process

```mermaid
graph LR
    GetChunks["Get all chunks<br/>vector_store.get_chunks()"]
    Iterate["Iterate chunks"]
    CheckSource["Extract metadata.source"]
    Match["source in removed_files?"]
    Delete["vector_store.delete_chunk(cid)"]
    
    GetChunks --> Iterate
    Iterate --> CheckSource
    CheckSource --> Match
    Match -->|Yes| Delete
    Match -->|No| Iterate
    Delete --> Iterate
```

**Sources**: [application/worker.py:519-550]()

#### Addition Process

```mermaid
graph LR
    BuildList["Build list of<br/>added file paths"]
    LoadDocs["SimpleDirectoryReader<br/>input_files=added_local_files"]
    ChunkDocs["Chunker.chunk()"]
    NormalizeSource["Convert absolute paths<br/>to relative paths"]
    AddChunks["vector_store.add_chunk()"]
    
    BuildList --> LoadDocs
    LoadDocs --> ChunkDocs
    ChunkDocs --> NormalizeSource
    NormalizeSource --> AddChunks
```

The code at [application/worker.py:554-634]() implements this process:

1. Build `added_local_files` list from `added_files` relative paths
2. Use `SimpleDirectoryReader(input_files=added_local_files)` to load only new files
3. Chunk with same parameters as initial ingestion (`MAX_TOKENS=1250`, `MIN_TOKENS=150`)
4. Normalize `metadata.source` to relative paths by computing `os.path.relpath(raw_src, start=temp_dir)`
5. Call `vector_store.add_chunk(d.text, metadata=meta)` for each chunk

**Sources**: [application/worker.py:552-634]()

### MongoDB Update

After updating chunks, the source document is updated:

```python
sources_collection.update_one(
    {"_id": ObjectId(source_id)},
    {
        "$set": {
            "directory_structure": directory_structure,  # New structure
            "date": datetime.datetime.now(),              # Last updated timestamp
            "tokens": total_tokens,                       # Updated token count
        }
    },
)
```

**Sources**: [application/worker.py:637-653]()

## Scheduled Synchronization

DocsGPT supports automatic periodic synchronization for remote sources using Celery Beat.

### Sync Frequencies

Three sync frequencies are supported and configured in the `sources` collection:

| Frequency | Celery Beat Schedule | Task Definition |
|-----------|---------------------|-----------------|
| `"daily"` | `timedelta(days=1)` | [application/api/user/tasks.py:89-92]() |
| `"weekly"` | `timedelta(weeks=1)` | [application/api/user/tasks.py:93-96]() |
| `"monthly"` | `timedelta(days=30)` | [application/api/user/tasks.py:97-100]() |
| `"never"` | N/A | No automatic sync |

**Sources**: [application/api/user/tasks.py:87-100]()

### Periodic Task Setup

Celery Beat periodic tasks are registered using the `@celery.on_after_configure.connect` decorator:

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        timedelta(days=1),
        schedule_syncs.s("daily"),
    )
    sender.add_periodic_task(
        timedelta(weeks=1),
        schedule_syncs.s("weekly"),
    )
    sender.add_periodic_task(
        timedelta(days=30),
        schedule_syncs.s("monthly"),
    )
```

**Sources**: [application/api/user/tasks.py:87-100]()

### Sync Execution Flow

```mermaid
graph TB
    Beat["Celery Beat<br/>Periodic Scheduler"]
    
    DailyTask["schedule_syncs.s('daily')<br/>Every 24 hours"]
    WeeklyTask["schedule_syncs.s('weekly')<br/>Every 7 days"]
    MonthlyTask["schedule_syncs.s('monthly')<br/>Every 30 days"]
    
    SyncWorker["sync_worker(frequency)<br/>application/worker.py:783-804"]
    
    QuerySources["Query sources_collection<br/>Filter: sync_frequency == frequency"]
    
    IterateSources["For each matching source"]
    
    SyncFunction["sync(source_data, name, user, loader, ...)<br/>application/worker.py:753-780"]
    
    RemoteWorker["remote_worker(..., operation_mode='sync')<br/>application/worker.py:680-750"]
    
    Beat --> DailyTask
    Beat --> WeeklyTask
    Beat --> MonthlyTask
    
    DailyTask --> SyncWorker
    WeeklyTask --> SyncWorker
    MonthlyTask --> SyncWorker
    
    SyncWorker --> QuerySources
    QuerySources --> IterateSources
    IterateSources --> SyncFunction
    SyncFunction --> RemoteWorker
    RemoteWorker -.updates.-> QuerySources
    
    style SyncWorker fill:#7D54D1,color:#fff
    style RemoteWorker fill:#9B7ED9,color:#fff
```

**Sources**: [application/worker.py:753-804](), [application/api/user/tasks.py:36-38]()

### Sync Worker Implementation

The `sync_worker` function at [application/worker.py:783-804]() performs the following:

1. Query all sources: `sources = sources_collection.find()`
2. Filter by frequency: `if doc.get("sync_frequency") == frequency`
3. Extract source metadata: `name`, `user`, `source_type`, `source_data`, `retriever`, `doc_id`
4. Call `sync()` function which invokes `remote_worker` with `operation_mode='sync'`
5. Track success/failure counts using `Counter`

**Return value**:
```python
{
    "total_sync_count": <int>,
    "sync_success": <int>,
    "sync_failure": <int>
}
```

**Sources**: [application/worker.py:783-804]()

### Sync vs Upload Modes

The `remote_worker` function supports two operation modes:

| Mode | Behavior | ID Generation |
|------|----------|---------------|
| `"upload"` | Initial ingestion | `id = ObjectId()` creates new ID |
| `"sync"` | Update existing source | `id = ObjectId(doc_id)` uses existing ID |

When `operation_mode='sync'`:
- Requires `doc_id` parameter at [application/worker.py:716-719]()
- Reuses existing source `_id` for vector store updates
- Sets `last_sync` timestamp at [application/worker.py:735]()
- Updates same MongoDB document via `upload_index` at [application/worker.py:736]()

**Sources**: [application/worker.py:712-721](), [application/worker.py:734-736]()

## Connector Synchronization

Cloud connectors (Google Drive, GitHub, etc.) support scheduled synchronization through the `ingest_connector` function.

### Connector Sync Architecture

```mermaid
graph TB
    subgraph "Initial Upload"
        Upload["User uploads from connector"]
        UploadMode["operation_mode='upload'"]
        NewID["id = ObjectId()"]
        CreateSource["Create new source in MongoDB"]
    end
    
    subgraph "Scheduled Sync"
        SyncTrigger["Celery Beat trigger<br/>sync_frequency"]
        SyncMode["operation_mode='sync'"]
        ExistingID["id = ObjectId(doc_id)"]
        UpdateSource["Update existing source"]
    end
    
    subgraph "Common Processing"
        ConnectorCreator["ConnectorCreator.create_connector<br/>application/parser/connectors/"]
        Download["download_to_directory(temp_dir)"]
        SimpleReader["SimpleDirectoryReader"]
        Chunker["Chunker.chunk()"]
        EmbedStore["embed_and_store_documents()"]
        UploadIndex["upload_index(vector_store_path)"]
    end
    
    Upload --> UploadMode
    UploadMode --> NewID
    NewID --> ConnectorCreator
    
    SyncTrigger --> SyncMode
    SyncMode --> ExistingID
    ExistingID --> ConnectorCreator
    
    ConnectorCreator --> Download
    Download --> SimpleReader
    SimpleReader --> Chunker
    Chunker --> EmbedStore
    EmbedStore --> UploadIndex
    
    UploadIndex --> CreateSource
    UploadIndex --> UpdateSource
    
    style ConnectorCreator fill:#7D54D1,color:#fff
    style EmbedStore fill:#9B7ED9,color:#fff
```

**Sources**: [application/worker.py:927-1128]()

### Connector Configuration

When creating or syncing a connector source, the following configuration is stored:

```python
file_data = {
    "user": user,
    "name": job_name,
    "tokens": tokens,
    "retriever": retriever,
    "id": str(id),
    "type": "connector:file",
    "remote_data": json.dumps({
        "provider": source_type,      # e.g., "google_drive"
        "file_ids": file_ids or [],
        "folder_ids": folder_ids or [],
        "recursive": recursive
    }),
    "directory_structure": json.dumps(directory_structure),
    "sync_frequency": sync_frequency,  # "never", "daily", "weekly", "monthly"
    "last_sync": datetime.datetime.now()
}
```

**Sources**: [application/worker.py:1089-1108]()

### Sync Operation Parameters

The `ingest_connector_task` accepts parameters for sync operations:

| Parameter | Type | Purpose | Required for Sync |
|-----------|------|---------|-------------------|
| `job_name` | `str` | Name of the ingestion job | Yes |
| `user` | `str` | User identifier | Yes |
| `source_type` | `str` | Connector type (e.g., `"google_drive"`) | Yes |
| `session_token` | `str` | OAuth session token | Yes |
| `file_ids` | `list` | Specific file IDs to download | No |
| `folder_ids` | `list` | Folder IDs to download | No |
| `recursive` | `bool` | Download folders recursively | No (default: `True`) |
| `retriever` | `str` | Retriever type | No (default: `"classic"`) |
| `operation_mode` | `str` | `"upload"` or `"sync"` | Yes |
| `doc_id` | `str` | Source `_id` for sync | Yes (when mode=`"sync"`) |
| `sync_frequency` | `str` | Sync schedule | No (default: `"never"`) |

**Sources**: [application/api/user/tasks.py:54-84]()

### Full Re-ingestion Approach

Unlike local sources which use incremental re-ingestion, connector syncs perform **full re-ingestion**:

1. Download all configured files from the connector
2. Process and chunk all documents from scratch
3. Call `embed_and_store_documents()` with the existing `doc_id`
4. Replace the entire vector index for that source

This approach is simpler than incremental updates for connectors because:
- Cloud provider APIs efficiently download only changed files
- Connector file structures may not map cleanly to local paths
- The overhead of full re-embedding is acceptable for scheduled syncs

**Sources**: [application/worker.py:1066-1084](), [application/worker.py:1011-1084]()

## Task Status Tracking

All background ingestion tasks support progress tracking via `self.update_state()`:

### Progress Updates

```python
self.update_state(
    state="PROGRESS",
    meta={
        "current": 40,  # Progress percentage (0-100)
        "status": "Processing file changes"  # Status message
    }
)
```

**Re-ingestion progress stages**:
- 10%: "Initializing re-ingestion scan"
- 20%: "Scanning current files"
- 40%: "Processing file changes"
- 100%: "Re-ingestion completed"

**Sources**: [application/worker.py:380-383](), [application/worker.py:392-394](), [application/worker.py:514-517](), [application/worker.py:655-658]()

### API Task Status Endpoint

The frontend polls task status using `GET /api/task_status?task_id=<celery_task_id>` to display progress indicators during re-ingestion operations.

**Sources**: [application/worker.py:363-677]()

## Key API Endpoints and Tasks

### Celery Tasks

| Task Name | File | Purpose |
|-----------|------|---------|
| `reingest_source_task` | [application/api/user/tasks.py:28-32]() | Trigger incremental re-ingestion for a source |
| `schedule_syncs` | [application/api/user/tasks.py:36-38]() | Periodic sync trigger (daily/weekly/monthly) |
| `ingest_connector_task` | [application/api/user/tasks.py:54-84]() | Connector upload or sync with `operation_mode` parameter |

**Sources**: [application/api/user/tasks.py:1-113]()

### Worker Functions

| Function | File | Purpose |
|----------|------|---------|
| `reingest_source_worker` | [application/worker.py:363-677]() | Implements delta detection and incremental chunk updates |
| `sync_worker` | [application/worker.py:783-804]() | Iterator for all sources matching a sync frequency |
| `sync` | [application/worker.py:753-780]() | Wrapper that calls `remote_worker` in sync mode |
| `remote_worker` | [application/worker.py:680-750]() | Remote source ingestion with `operation_mode` support |
| `ingest_connector` | [application/worker.py:927-1128]() | Connector ingestion with `operation_mode` support |

**Sources**: [application/worker.py:1-1245]()

### Internal API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/upload_index` | POST | Stores index files and updates `sources` collection with metadata |

The `upload_index` endpoint at [application/api/internal/routes.py:36-127]() accepts:
- `directory_structure`: JSON string of nested file structure
- `sync_frequency`: Sync schedule setting
- `remote_data`: Configuration for remote sources
- `last_sync`: Timestamp (added during sync operations)

**Sources**: [application/api/internal/routes.py:36-127]()

## Configuration Examples

### Setting Sync Frequency on Upload

When uploading a remote source or connector, specify `sync_frequency`:

```python
# Remote source (crawler)
file_data = {
    "type": "crawler",
    "remote_data": {"urls": ["https://docs.example.com"]},
    "sync_frequency": "daily"  # Auto-sync every 24 hours
}

# Connector source (Google Drive)
file_data = {
    "type": "connector:file",
    "remote_data": json.dumps({
        "provider": "google_drive",
        "folder_ids": ["abc123"],
        "recursive": True
    }),
    "sync_frequency": "weekly"  # Auto-sync every 7 days
}
```

**Sources**: [application/worker.py:723-732](), [application/worker.py:1089-1101]()

### MongoDB Source Document Fields

The `sources` collection stores sync-related fields:

```json
{
  "_id": ObjectId("..."),
  "user": "user_id",
  "name": "My Documentation",
  "type": "crawler",
  "remote_data": "{\"urls\": [...]}",
  "sync_frequency": "daily",
  "last_sync": ISODate("2024-01-15T10:30:00Z"),
  "directory_structure": "{\"docs\": {...}}",
  "file_path": "inputs/user_id/job_name",
  "tokens": 15000,
  "retriever": "classic",
  "date": ISODate("2024-01-15T10:30:00Z")
}
```

**Sources**: [application/api/internal/routes.py:88-126]()

---

# Page: Shared Conversations

# Shared Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/assets/sources.svg](frontend/src/assets/sources.svg)
- [frontend/src/components/MessageInput.tsx](frontend/src/components/MessageInput.tsx)
- [frontend/src/components/Sidebar.tsx](frontend/src/components/Sidebar.tsx)
- [frontend/src/components/SourcesPopup.tsx](frontend/src/components/SourcesPopup.tsx)
- [frontend/src/components/ToolsPopup.tsx](frontend/src/components/ToolsPopup.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/ConversationTile.tsx](frontend/src/conversation/ConversationTile.tsx)
- [frontend/src/conversation/SharedConversation.tsx](frontend/src/conversation/SharedConversation.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/conversation/sharedConversationSlice.ts](frontend/src/conversation/sharedConversationSlice.ts)
- [frontend/src/index.css](frontend/src/index.css)
- [frontend/src/modals/ShareConversationModal.tsx](frontend/src/modals/ShareConversationModal.tsx)

</details>



## Purpose and Scope

Shared Conversations is a feature that allows users to generate public URLs for their conversations with DocsGPT, enabling others to view the conversation history and optionally continue the dialogue. This document covers the conversation sharing mechanism, the distinction between read-only and promptable shares, state management, and the frontend-backend interaction flow.

For information about regular (non-shared) conversations, see [Conversation Interface](#3.1). For agent sharing (a separate concept), see [Agent Management System](#3.3).

---

## System Overview

Shared Conversations enable users to:
1. Generate a unique public identifier for any conversation
2. Share conversations in two modes: **read-only** (display only) or **promptable** (allows new questions)
3. Access shared conversations via `/share/:identifier` without authentication
4. Store additional queries locally when promptable mode is enabled
5. Optionally scope promptable shares to specific sources, prompts, and retriever configurations

```mermaid
graph TB
    subgraph "Conversation Sharing Flow"
        User[User with Conversation]
        ShareButton["Share Button<br/>(ConversationTile)"]
        ShareModal["ShareConversationModal"]
        Toggle["Promptable Toggle"]
        SourceSelect["Source Selection<br/>(Dropdown)"]
        
        User --> ShareButton
        ShareButton --> ShareModal
        ShareModal --> Toggle
        Toggle -->|Yes| SourceSelect
        Toggle -->|No| ReadOnlyConfig[Read-Only Config]
    end
    
    subgraph "Backend Processing"
        ShareAPI["/api/share<br/>POST"]
        ConvDB[(conversations<br/>collection)]
        IdentifierGen["Generate UUID<br/>identifier"]
        
        ShareModal --> ShareAPI
        ShareAPI --> IdentifierGen
        IdentifierGen --> ConvDB
        ConvDB --> APIKeyGen{Create API Key?}
        APIKeyGen -->|Promptable| APIKey["api_key field"]
        APIKeyGen -->|Read-only| NoKey[null]
    end
    
    subgraph "Public Access"
        PublicURL["/share/{identifier}"]
        SharedConvRoute["SharedConversation<br/>component"]
        ViewMode{Mode?}
        
        PublicURL --> SharedConvRoute
        SharedConvRoute --> ViewMode
        ViewMode -->|Read-only| DisplayOnly["Display queries only"]
        ViewMode -->|Promptable| MessageInput["MessageInput enabled"]
    end
    
    ShareAPI --> PublicURL
```

**Sources:** [frontend/src/conversation/ConversationTile.tsx:1-286](), [frontend/src/modals/ShareConversationModal.tsx:1-170](), [frontend/src/conversation/SharedConversation.tsx:1-191]()

---

## Creating a Shared Conversation

### ShareConversationModal Component

The `ShareConversationModal` component orchestrates the sharing process. It provides:
- Toggle for promptable mode
- Source selection dropdown (when promptable)
- URL display with copy functionality
- Status tracking (idle, loading, fetched, failed)

```mermaid
graph LR
    subgraph "ShareConversationModal State"
        ModalState["useState hooks:<br/>identifier, isCopied,<br/>status, allowPrompt,<br/>sourcePath"]
    end
    
    subgraph "User Actions"
        ToggleSwitch["ToggleSwitch<br/>allowPrompt state"]
        DropdownSelect["Dropdown<br/>sourcePath selection"]
        CreateButton["Create Button<br/>shareCoversationPublicly()"]
        CopyButton["Copy Button<br/>handleCopyKey()"]
    end
    
    subgraph "API Call"
        Payload["Payload:<br/>conversation_id,<br/>chunks?, prompt_id?,<br/>source?"]
        ShareService["conversationService<br/>.shareConversation()"]
        Response["Response:<br/>{success, identifier}"]
    end
    
    ToggleSwitch --> ModalState
    DropdownSelect --> ModalState
    ModalState --> CreateButton
    CreateButton --> Payload
    Payload --> ShareService
    ShareService --> Response
    Response --> ModalState
    ModalState --> CopyButton
```

**Promptable Mode Payload:**
When `isPromptable` is true, the payload includes:
- `chunks`: Retriever chunk size from `selectChunks` selector
- `prompt_id`: System prompt ID from `selectPrompt` selector  
- `source`: Selected source document ID from dropdown

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:26-104]()

### Backend Identifier Generation

The backend creates a unique UUID identifier and optionally generates an API key for promptable shares. The identifier is stored in the MongoDB `conversations` collection with metadata about permissions.

**Key Request Flow:**
1. User clicks "Create" in `ShareConversationModal`
2. `shareCoversationPublicly()` function constructs payload at [frontend/src/modals/ShareConversationModal.tsx:76-103]()
3. `conversationService.shareConversation()` sends POST request
4. Backend generates UUID identifier
5. Response contains `{success: true, identifier: "uuid-string"}`
6. Modal displays `${domain}/share/${identifier}` URL

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:76-103]()

---

## Viewing a Shared Conversation

### SharedConversation Component Architecture

The `SharedConversation` component handles the public view of shared conversations. It fetches conversation data, manages state, and conditionally renders the message input based on promptable status.

```mermaid
graph TB
    subgraph "Route Handling"
        Route["/share/:identifier"]
        UseParams["useParams()<br/>extract identifier"]
    end
    
    subgraph "Data Fetching"
        FetchQueries["fetchQueries()<br/>useEffect on mount"]
        GetSharedConv["conversationService<br/>.getSharedConversation()"]
        ResponseData["Response:<br/>queries[], title,<br/>timestamp, api_key?"]
    end
    
    subgraph "State Management"
        DispatchActions["dispatch actions:<br/>setFetchedData,<br/>setClientApiKey,<br/>setIdentifier"]
        SharedSlice["sharedConversationSlice"]
    end
    
    subgraph "Rendering"
        ConvMessages["ConversationMessages"]
        ApiKeyCheck{api_key exists?}
        MessageInputComp["MessageInput"]
        ButtonNav["Navigate Home Button"]
    end
    
    Route --> UseParams
    UseParams --> FetchQueries
    FetchQueries --> GetSharedConv
    GetSharedConv --> ResponseData
    ResponseData --> DispatchActions
    DispatchActions --> SharedSlice
    SharedSlice --> ConvMessages
    SharedSlice --> ApiKeyCheck
    ApiKeyCheck -->|Yes| MessageInputComp
    ApiKeyCheck -->|No| ButtonNav
```

**Sources:** [frontend/src/conversation/SharedConversation.tsx:28-129]()

### Initial Data Loading

On component mount, the `useEffect` at [frontend/src/conversation/SharedConversation.tsx:126-128]() triggers `fetchQueries()`:

1. **API Call:** `conversationService.getSharedConversation(identifier, token)` at [frontend/src/conversation/SharedConversation.tsx:58-77]()
2. **Error Handling:** Navigates to `/pagenotfound` if status is 404 or 400
3. **Success Path:** Dispatches `setFetchedData` with queries, title, and formatted date
4. **API Key:** If response includes `api_key`, dispatches `setClientApiKey`

The `setFetchedData` reducer merges server-provided queries with any locally stored queries from previous sessions:

```typescript
// From sharedConversationSlice.ts:155-173
setFetchedData(state, action: PayloadAction<{...}>) {
  const { queries, title, identifier, date } = action.payload;
  const previousQueriesStr = localStorage.getItem(identifier);
  const localySavedQueries: Query[] = previousQueriesStr
    ? JSON.parse(previousQueriesStr)
    : [];
  state.queries = [...queries, ...localySavedQueries];
  // ...
}
```

**Sources:** [frontend/src/conversation/SharedConversation.tsx:56-78](), [frontend/src/conversation/sharedConversationSlice.ts:155-173]()

---

## Promptable vs Read-Only Mode

### Mode Detection

The presence of an `api_key` in the API response determines the mode:

| Mode | Condition | Behavior |
|------|-----------|----------|
| **Promptable** | `api_key` exists | `MessageInput` rendered, new queries allowed |
| **Read-Only** | `api_key` is null | Button to navigate home, no input |

**Implementation at [frontend/src/conversation/SharedConversation.tsx:163-181]():**

```typescript
{apiKey ? (
  <div className="w-full px-2">
    <MessageInput
      onSubmit={(text) => {
        handleQuestionSubmission(text);
      }}
      loading={status === 'loading'}
      showSourceButton={false}
      showToolButton={false}
    />
  </div>
) : (
  <button onClick={() => navigate('/')}>
    {t('sharedConv.button')}
  </button>
)}
```

**Sources:** [frontend/src/conversation/SharedConversation.tsx:163-181]()

### Promptable Mode Constraints

When a conversation is shared as promptable, the backend enforces specific constraints that were configured during sharing:

```mermaid
graph LR
    subgraph "Share Configuration"
        ChunkSize["chunks value"]
        PromptID["prompt_id"]
        SourceID["source ID"]
    end
    
    subgraph "Stored in Backend"
        ConvDoc["Conversation Document<br/>in MongoDB"]
    end
    
    subgraph "Query Execution"
        NewQuery["User submits question"]
        APIKey["api_key validates access"]
        ConstrainedExec["Backend uses stored:<br/>chunks, prompt_id, source"]
    end
    
    ChunkSize --> ConvDoc
    PromptID --> ConvDoc
    SourceID --> ConvDoc
    ConvDoc --> ConstrainedExec
    NewQuery --> APIKey
    APIKey --> ConstrainedExec
```

Users cannot change these parameters when asking new questions in promptable mode. The source, prompt, and retriever settings are fixed to those selected during share creation.

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:86-90]()

---

## State Management

### sharedConversationSlice Architecture

The `sharedConversationSlice` manages state for shared conversations independently from the main `conversationSlice`. This isolation prevents shared conversation state from interfering with the user's active conversations.

```mermaid
graph TB
    subgraph "State Structure"
        SliceState["sharedConversationSlice<br/>initialState"]
        Queries["queries: Query[]"]
        Status["status: Status"]
        Identifier["identifier: string"]
        APIKey["apiKey?: string"]
        Date["date?: string"]
        Title["title?: string"]
        
        SliceState --> Queries
        SliceState --> Status
        SliceState --> Identifier
        SliceState --> APIKey
        SliceState --> Date
        SliceState --> Title
    end
    
    subgraph "Reducers"
        SetFetchedData["setFetchedData"]
        SetClientApiKey["setClientApiKey"]
        AddQuery["addQuery"]
        UpdateStreamingQuery["updateStreamingQuery"]
        UpdateThought["updateThought"]
        UpdateSource["updateStreamingSource"]
        UpdateToolCalls["updateToolCalls"]
        RaiseError["raiseError"]
        SaveLocal["saveToLocalStorage"]
    end
    
    subgraph "Async Thunks"
        FetchSharedAnswer["fetchSharedAnswer"]
    end
    
    SliceState --> SetFetchedData
    SliceState --> SetClientApiKey
    SliceState --> AddQuery
    SliceState --> UpdateStreamingQuery
    SliceState --> UpdateThought
    SliceState --> UpdateSource
    SliceState --> UpdateToolCalls
    SliceState --> RaiseError
    SliceState --> SaveLocal
    SliceState --> FetchSharedAnswer
```

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:1-304]()

### Local Storage Integration

Promptable shared conversations persist new queries to `localStorage` using the identifier as the key. This enables:
1. Persistence across browser sessions
2. Multi-session conversation continuity
3. Offline access to previous queries

**Storage Flow:**
```mermaid
graph LR
    NewQuery["New query submitted"]
    AddQueryReducer["addQuery reducer<br/>adds to state.queries"]
    FetchAnswer["fetchSharedAnswer thunk"]
    StreamEnd["Stream 'end' event"]
    SaveReducer["saveToLocalStorage reducer"]
    LocalStorage["localStorage.setItem(<br/>identifier,<br/>JSON.stringify(queries))"]
    
    NewQuery --> AddQueryReducer
    AddQueryReducer --> FetchAnswer
    FetchAnswer --> StreamEnd
    StreamEnd --> SaveReducer
    SaveReducer --> LocalStorage
```

**Implementation at [frontend/src/conversation/sharedConversationSlice.ts:245-259]():**

```typescript
saveToLocalStorage(state) {
  const previousQueriesStr = localStorage.getItem(state.identifier);
  previousQueriesStr
    ? localStorage.setItem(
        state.identifier,
        JSON.stringify([
          ...JSON.parse(previousQueriesStr),
          state.queries[state.queries.length - 1],
        ]),
      )
    : localStorage.setItem(
        state.identifier,
        JSON.stringify([state.queries[state.queries.length - 1]]),
      );
}
```

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:245-259](), [frontend/src/conversation/sharedConversationSlice.ts:155-173]()

---

## Streaming Response Handling

### fetchSharedAnswer Thunk

The `fetchSharedAnswer` async thunk at [frontend/src/conversation/sharedConversationSlice.ts:31-143]() manages streaming responses for promptable shared conversations. It mirrors the behavior of the main `fetchAnswer` thunk but uses the shared conversation's API key.

**Event Type Processing:**

| Event Type | Reducer Called | Purpose |
|------------|----------------|---------|
| `thought` | `updateThought` | Append to reasoning section |
| `source` | `updateStreamingSource` | Add source citations |
| `tool_calls` | `updateToolCalls` | Record tool executions |
| `error` | `raiseError` | Set error message, status='failed' |
| `end` | `setStatus('idle')` + `saveToLocalStorage` | Complete stream, persist query |
| default | `updateStreamingQuery` | Append answer text |

**Streaming Implementation:**
```mermaid
graph TB
    Dispatch["dispatch(fetchSharedAnswer)"]
    CheckAPIKey{apiKey exists?}
    StreamOrStandard{API_STREAMING?}
    
    HandleStream["handleFetchSharedAnswerStreaming()"]
    SSELoop["Process SSE events"]
    EventSwitch{event.type}
    
    ThoughtReducer["updateThought"]
    SourceReducer["updateStreamingSource"]
    ToolReducer["updateToolCalls"]
    ErrorReducer["raiseError"]
    AnswerReducer["updateStreamingQuery"]
    EndReducer["setStatus + saveToLocalStorage"]
    
    HandleStandard["handleFetchSharedAnswer()"]
    UpdateFinal["updateQuery with response"]
    
    Dispatch --> CheckAPIKey
    CheckAPIKey -->|Yes| StreamOrStandard
    StreamOrStandard -->|true| HandleStream
    StreamOrStandard -->|false| HandleStandard
    
    HandleStream --> SSELoop
    SSELoop --> EventSwitch
    EventSwitch -->|thought| ThoughtReducer
    EventSwitch -->|source| SourceReducer
    EventSwitch -->|tool_calls| ToolReducer
    EventSwitch -->|error| ErrorReducer
    EventSwitch -->|end| EndReducer
    EventSwitch -->|default| AnswerReducer
    
    HandleStandard --> UpdateFinal
```

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:31-143](), [frontend/src/conversation/sharedConversationSlice.ts:45-101]()

---

## API Integration

### Conversation Service Methods

The `conversationService` provides two key methods for shared conversations:

**1. getSharedConversation(identifier, token)**

Fetches the shared conversation data. Does not require authentication if the identifier is valid.

```typescript
// Called at SharedConversation.tsx:58-77
conversationService
  .getSharedConversation(identifier || '', token)
  .then((res) => {
    if (res.status === 404 || res.status === 400)
      navigate('/pagenotfound');
    return res.json();
  })
  .then((data) => {
    if (data.success) {
      dispatch(setFetchedData({
        queries: data.queries,
        title: data.title,
        date: formatDate(data.timestamp),
        identifier,
      }));
      data.api_key && dispatch(setClientApiKey(data.api_key));
    }
  });
```

**2. shareConversation(isPromptable, payload, token)**

Creates a new shared conversation identifier.

**Payload Structure:**
```typescript
{
  conversation_id: string;
  chunks?: string;           // If isPromptable
  prompt_id?: string;        // If isPromptable
  source?: string;           // If isPromptable
}
```

**Response Structure:**
```typescript
{
  success: boolean;
  identifier: string;  // UUID for /share/{identifier}
}
```

**Sources:** [frontend/src/conversation/SharedConversation.tsx:56-78](), [frontend/src/modals/ShareConversationModal.tsx:91-102]()

### Answer Generation API

Promptable shared conversations use the same `/api/answer` endpoint but authenticated with the conversation's API key rather than the user's token. The `handleFetchSharedAnswerStreaming` function at [frontend/src/conversation/conversationHandlers.ts]() handles this by passing the `apiKey` parameter.

**Key Difference from Regular Conversations:**
- Regular: Uses `token` from `selectToken` selector
- Shared: Uses `apiKey` from `selectClientAPIKey` selector
- Both: Support streaming via Server-Sent Events if `VITE_API_STREAMING=true`

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:46-51]()

---

## UI Components

### ShareConversationModal Layout

The modal provides a three-stage interface:

```mermaid
graph TB
    subgraph "Modal Structure"
        Header["<h2>Share Conversation</h2>"]
        Description["Note about public access"]
        
        ToggleRow["Promptable Toggle + Label"]
        DropdownRow["Source Dropdown<br/>(conditional on promptable)"]
        
        URLRow["URL Display + Button"]
        URLDisplay["Domain/share/{identifier}"]
        CreateBtn["Create Button<br/>(status=idle)"]
        CopyBtn["Copy Button<br/>(status=fetched)"]
    end
    
    Header --> Description
    Description --> ToggleRow
    ToggleRow --> DropdownRow
    DropdownRow --> URLRow
    URLRow --> URLDisplay
    URLDisplay --> CreateBtn
    URLDisplay --> CopyBtn
```

**Component Hierarchy:**
- `WrapperModal` (container)
  - `<h2>` Title
  - `<p>` Description text
  - `ToggleSwitch` for promptable mode
  - `Dropdown` for source selection (conditionally rendered)
  - URL display `<span>` with border
  - Action button (Create or Copy, based on status)

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:105-169]()

### SharedConversation Page Layout

The shared conversation page displays:

1. **Header Section** - Title, subtitle with DocsGPT link, date
2. **ConversationMessages** - All queries and responses
3. **Footer Section** - MessageInput (if promptable) or navigation button

**DocumentHead Integration:**
The component sets Open Graph metadata for social sharing at [frontend/src/conversation/SharedConversation.tsx:132-140]():

```typescript
<DocumentHead
  title={`DocsGPT | ${title}`}
  description="Shared conversations with DocsGPT"
  ogTitle={title}
  ogDescription="Shared conversations with DocsGPT"
  twitterCard="summary_large_image"
  twitterTitle={title}
  twitterDescription="Shared conversations with DocsGPT"
/>
```

**Sources:** [frontend/src/conversation/SharedConversation.tsx:130-189]()

---

## ConversationTile Integration

Users initiate sharing from the conversation sidebar. The `ConversationTile` component displays a three-dot menu with a "Share" option.

### Menu Options

```mermaid
graph LR
    ThreeDots["Three-dot Menu"]
    ContextMenu["ContextMenu component"]
    
    ShareOption["Share<br/>icon: Share.svg"]
    RenameOption["Rename<br/>icon: Edit.svg"]
    DeleteOption["Delete<br/>icon: Trash.svg"]
    
    ShareModal["ShareConversationModal"]
    
    ThreeDots --> ContextMenu
    ContextMenu --> ShareOption
    ContextMenu --> RenameOption
    ContextMenu --> DeleteOption
    
    ShareOption --> ShareModal
```

**Menu Option Configuration at [frontend/src/conversation/ConversationTile.tsx:134-165]():**

```typescript
const menuOptions: MenuOption[] = [
  {
    icon: Share,
    label: t('convTile.share'),
    onClick: (event: SyntheticEvent) => {
      event.stopPropagation();
      setShareModalState(true);
      setOpen(false);
    },
    variant: 'primary',
    iconWidth: 14,
    iconHeight: 14,
  },
  // ... other options
];
```

**Sources:** [frontend/src/conversation/ConversationTile.tsx:134-165](), [frontend/src/conversation/ConversationTile.tsx:274-282]()

---

## Translation Keys

Shared conversation UI uses i18n translation keys:

| Key | Usage | Location |
|-----|-------|----------|
| `modals.shareConv.label` | Modal title | ShareConversationModal header |
| `modals.shareConv.note` | Public access warning | ShareConversationModal description |
| `modals.shareConv.option` | Promptable toggle label | ShareConversationModal toggle row |
| `modals.shareConv.create` | Create button text | ShareConversationModal action button |
| `modals.saveKey.copied` / `modals.saveKey.copy` | Copy button states | ShareConversationModal copy button |
| `sharedConv.subtitle` | Page subtitle | SharedConversation header |
| `sharedConv.button` | Navigate home button | SharedConversation footer (read-only) |
| `sharedConv.meta` | Footer metadata text | SharedConversation footer |
| `convTile.share` | Menu option label | ConversationTile context menu |

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:109-162](), [frontend/src/conversation/SharedConversation.tsx:147-185](), [frontend/src/conversation/ConversationTile.tsx:137]()

---

## Security Considerations

### Access Control Model

```mermaid
graph TB
    PublicURL["Public URL:<br/>/share/{identifier}"]
    
    CheckIdentifier{Identifier<br/>valid?}
    
    ReadOnlyPath["Read-Only Access"]
    DisplayQueries["Display all queries<br/>from database"]
    NoInput["No MessageInput"]
    
    PromptablePath["Promptable Access"]
    CheckAPIKey{API key<br/>valid?}
    DisplayQueriesP["Display queries +<br/>localStorage queries"]
    EnableInput["MessageInput enabled"]
    ConstrainedExec["Execute with fixed:<br/>source, prompt, chunks"]
    
    PublicURL --> CheckIdentifier
    CheckIdentifier -->|No| Error404[404 Not Found]
    CheckIdentifier -->|Yes| ModeCheck{Has api_key?}
    
    ModeCheck -->|No| ReadOnlyPath
    ReadOnlyPath --> DisplayQueries
    DisplayQueries --> NoInput
    
    ModeCheck -->|Yes| PromptablePath
    PromptablePath --> CheckAPIKey
    CheckAPIKey -->|No| Error403[403 Forbidden]
    CheckAPIKey -->|Yes| DisplayQueriesP
    DisplayQueriesP --> EnableInput
    EnableInput --> ConstrainedExec
```

**Key Security Features:**
1. **Identifier Validation:** Backend verifies UUID exists before returning data
2. **API Key Scoping:** Promptable mode API keys are scoped to specific source/prompt combinations
3. **No User Context:** Shared conversations don't expose user identity or other user conversations
4. **Local Storage Isolation:** Each identifier has separate localStorage space
5. **Fixed Parameters:** Users cannot modify source, prompt, or chunk settings in promptable mode

**Sources:** [frontend/src/conversation/SharedConversation.tsx:56-78](), [frontend/src/modals/ShareConversationModal.tsx:86-90]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/components/SkeletonLoader.tsx](frontend/src/components/SkeletonLoader.tsx)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/settings/Analytics.tsx](frontend/src/settings/Analytics.tsx)
- [frontend/src/settings/Logs.tsx](frontend/src/settings/Logs.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This document provides a comprehensive explanation of the settings and configuration panel in DocsGPT. The settings interface allows users to customize the behavior of the system, manage documents, configure API integrations, view analytics, and more. For information about document uploading and processing, see [Document Management](#3.2).

## Overview

The Settings section in DocsGPT is divided into multiple tabs, each handling different aspects of the system configuration. The settings interface is built using React components with Redux for state management and communicates with the backend through a RESTful API.

```mermaid
graph TD
    subgraph "Settings Interface"
        Settings["Settings Container"]
        SettingsBar["Settings Navigation Bar"]
        
        Settings --> SettingsBar
        Settings --> Routes["Route Components"]
        
        Routes --> General["General Settings"]
        Routes --> Documents["Document Management"]
        Routes --> Analytics["Analytics Dashboard"]
        Routes --> Logs["System Logs"]
        Routes --> Tools["External Tools"]
        Routes --> Widgets["Widget Configuration"]
    end
    
    subgraph "Backend Services"
        API["Flask API"]
        DB[(MongoDB)]
        VectorStore[(Vector Store)]
    end
    
    General -..-> API
    Documents -..-> API
    Analytics -..-> API
    Logs -..-> API
    Tools -..-> API
    Widgets -..-> API
    
    API -..-> DB
    API -..-> VectorStore
```

Sources: [frontend/src/settings/index.tsx:1-140]()

## Settings Sections

The DocsGPT settings interface is organized into the following main sections:

| Section   | Purpose                                                |
|-----------|--------------------------------------------------------|
| General   | Basic system preferences, language, theme, etc.        |
| Documents | Upload, view, and manage document sources              |
| Analytics | View usage statistics and performance metrics          |
| Logs      | Monitor system activity and debug issues               |
| Tools     | Configure and manage external tool integrations        |
| Widgets   | Configure embeddable DocsGPT widgets                   |

### Navigation and Routing

The settings interface uses React Router for navigation between different settings tabs. The active tab is highlighted in the navigation bar, and the corresponding component is rendered in the main content area.

```mermaid
sequenceDiagram
    participant User
    participant SettingsNav as "Settings Navigation"
    participant Router as "React Router"
    participant Component as "Settings Component"
    participant API as "Backend API"
    
    User->>SettingsNav: Click tab
    SettingsNav->>Router: Navigate to route
    Router->>Component: Render component
    Component->>API: Fetch required data
    API-->>Component: Return data
    Component-->>User: Display settings interface
```

Sources: [frontend/src/settings/index.tsx:30-73]()

## General Settings

The General settings tab provides basic configuration options for the DocsGPT interface and behavior.

### Configurable Options

- **Theme Selection**: Toggle between light and dark themes
- **Language Selection**: Choose from multiple supported languages (English, Spanish, Japanese, Chinese, etc.)
- **Chunks**: Set the number of document chunks to retrieve per query (0-10)
- **Conversation History**: Configure token limits for conversation history
- **Prompts**: Select, create, edit, or delete custom prompts

```mermaid
graph TD
    subgraph "General Settings Component"
        ThemeSelector["Theme Selector"]
        LanguageSelector["Language Selector"]
        ChunksSelector["Chunks Selector"]
        TokenLimitSelector["Token Limit Selector"]
        PromptSelector["Prompt Management"]
        DeleteAllButton["Delete All Conversations"]
    end
    
    subgraph "Redux Store"
        preferenceSlice["preferenceSlice"]
    end
    
    ThemeSelector -- "updates" --> preferenceSlice
    LanguageSelector -- "updates" --> preferenceSlice
    ChunksSelector -- "setChunks()" --> preferenceSlice
    TokenLimitSelector -- "setTokenLimit()" --> preferenceSlice
    PromptSelector -- "setPrompt()" --> preferenceSlice
    DeleteAllButton -- "setModalStateDeleteConv()" --> preferenceSlice
```

Sources: [frontend/src/settings/General.tsx:1-186](), [frontend/src/settings/Prompts.tsx:1-207]()

### Prompt Management

Prompts can be created, edited, and managed from the General settings tab:

1. Custom prompts can be created with a name and content
2. System prompts can be selected from predefined options
3. Prompts can be deleted when no longer needed

The system uses Redux to store and manage the selected prompt across the application.

Sources: [frontend/src/settings/Prompts.tsx:1-207]()

## Document Management

The Documents tab allows users to view, manage, and organize all uploaded document sources. This is a key part of DocsGPT as it manages the knowledge base that the system uses for answering questions.

### Document List Features

- View all uploaded documents with name, date, and token usage
- Search documents by name
- Sort documents by date or token usage
- Paginate through large document collections
- View detailed chunks within documents
- Delete documents
- Configure document sync frequency

```mermaid
graph TD
    subgraph "Document Management Components"
        DocumentList["Documents Component"]
        DocumentSearch["Search Input"]
        DocumentPagination["Pagination"]
        DocumentSorting["Sorting Controls"]
        DocumentChunks["Chunks Viewer"]
        AddDocumentButton["Upload Button"]
    end
    
    subgraph "Backend Services"
        getDocsAPI["getDocsWithPagination API"]
        deleteDocAPI["deletePath API"]
        getChunksAPI["getDocumentChunks API"]
        addChunkAPI["addChunk API"]
        updateChunkAPI["updateChunk API"]
        deleteChunkAPI["deleteChunk API"]
    end
    
    DocumentSearch --> getDocsAPI
    DocumentPagination --> getDocsAPI
    DocumentSorting --> getDocsAPI
    DocumentList --> deleteDocAPI
    DocumentList --> DocumentChunks
    DocumentChunks --> getChunksAPI
    DocumentChunks --> addChunkAPI
    DocumentChunks --> updateChunkAPI
    DocumentChunks --> deleteChunkAPI
    AddDocumentButton --> Upload["Upload Component"]
```

Sources: [frontend/src/settings/Documents.tsx:1-785]()

### Document Synchronization

Documents that come from external sources (URLs, GitHub, etc.) can be configured to sync automatically at different frequencies:

- Never (default)
- Daily
- Weekly
- Monthly

This ensures that document content stays up-to-date when the source changes.

Sources: [frontend/src/settings/Documents.tsx:117-121](), [frontend/src/settings/Documents.tsx:182-210]()

### Document Chunks Management

Users can view, add, edit, and delete individual chunks within a document. This provides fine-grained control over the content that DocsGPT uses for retrieval:

1. Each chunk has a title and body text
2. Chunks can be searched by title
3. Users can add new chunks manually
4. Existing chunks can be edited or deleted

Sources: [frontend/src/settings/Documents.tsx:519-784](), [frontend/src/modals/ChunkModal.tsx:1-198]()

## API Keys Management

The API Keys tab allows users to create and manage API keys for external integration with DocsGPT.

### API Key Features

- Create new API keys with specific configurations
- View existing API keys
- Delete API keys when they're no longer needed

```mermaid
graph TD
    subgraph "API Keys Component"
        KeysList["API Keys List"]
        CreateKeyButton["Create Key Button"]
        DeleteKeyButton["Delete Key Button"]
        CreateKeyModal["Create API Key Modal"]
        SaveKeyModal["Save API Key Modal"]
    end
    
    subgraph "Backend Services"
        getKeysAPI["getAPIKeys API"]
        createKeyAPI["createAPIKey API"]
        deleteKeyAPI["deleteAPIKey API"]
    end
    
    KeysList --> getKeysAPI
    CreateKeyButton --> CreateKeyModal
    CreateKeyModal --> createKeyAPI
    createKeyAPI --> SaveKeyModal
    DeleteKeyButton --> deleteKeyAPI
```

Sources: [frontend/src/settings/APIKeys.tsx:1-233](), [frontend/src/modals/CreateAPIKeyModal.tsx:1-155](), [frontend/src/modals/SaveAPIKeyModal.tsx:1-52]()

### API Key Configuration Options

When creating a new API key, users can configure:

1. API Key Name: A descriptive name for the key
2. Source Document: The document the key will have access to
3. Prompt: The prompt template to use
4. Chunks: Number of chunks to retrieve per query

These configurations determine how the API key will behave when used to access DocsGPT.

Sources: [frontend/src/modals/CreateAPIKeyModal.tsx:17-156]()

## Analytics Dashboard

The Analytics tab provides visualizations and metrics about system usage and performance.

### Analytics Features

- Message statistics over time
- Token usage tracking
- User feedback (positive vs negative) analysis
- Time period filtering (hour, 24 hours, 7 days, 15 days, 30 days)

```mermaid
graph TD
    subgraph "Analytics Components"
        MessageChart["Message Statistics Chart"]
        TokenChart["Token Usage Chart"]
        FeedbackChart["User Feedback Chart"]
        TimeFilter["Time Period Filter"]
    end
    
    subgraph "Backend Services"
        messageAPI["getMessageAnalytics API"]
        tokenAPI["getTokenAnalytics API"]
        feedbackAPI["getFeedbackAnalytics API"]
    end
    
    TimeFilter --> messageAPI
    TimeFilter --> tokenAPI
    TimeFilter --> feedbackAPI
    
    messageAPI --> MessageChart
    tokenAPI --> TokenChart
    feedbackAPI --> FeedbackChart
```

Sources: [frontend/src/settings/Analytics.tsx:1-426]()

### Data Visualization

The analytics data is visualized using Chart.js with the following chart types:

1. Bar charts for message count over time
2. Bar charts for token usage over time
3. Stacked bar charts for positive/negative feedback over time

All charts can be filtered by time period to focus on specific date ranges.

Sources: [frontend/src/settings/Analytics.tsx:367-425]()

## System Logs

The Logs tab provides access to system logs for monitoring and debugging purposes.

### Logs Features

- View system activity logs with timestamps
- See log levels (info, warning, error)
- Expand logs to view detailed information
- Automatically load more logs as you scroll
- Copy log data for sharing or debugging

```mermaid
graph TD
    subgraph "Logs Components"
        LogsList["Logs Table"]
        LogItem["Log Entry"]
        LogExpander["Detail Expander"]
        LogCopy["Copy Button"]
    end
    
    subgraph "Backend Services"
        getLogsAPI["getLogs API"]
    end
    
    LogsList --> getLogsAPI
    LogsList --> LogItem
    LogItem --> LogExpander
    LogExpander --> LogCopy
```

Sources: [frontend/src/settings/Logs.tsx:1-193]()

### Log Structure

Each log entry contains:

1. Timestamp
2. Action type
3. Log level (color-coded)
4. Question text
5. Expandable detailed information including response and sources

Sources: [frontend/src/settings/Logs.tsx:135-192](), [frontend/src/settings/types/index.ts:16-26]()

## External Tools Configuration

The Tools tab allows users to configure and manage integrations with external tools and services.

### Tools Features

- View available tools
- Add new tools from available options
- Configure tool settings (API keys, endpoints, etc.)
- Enable/disable tools
- Delete tools when no longer needed

```mermaid
graph TD
    subgraph "Tools Components"
        ToolsList["Tools List"]
        AddToolButton["Add Tool Button"]
        ToolConfig["Tool Configuration"]
        AddActionModal["Add Action Modal"]
    end
    
    subgraph "Backend Services"
        getUserToolsAPI["getUserTools API"]
        getAvailableToolsAPI["getAvailableTools API"]
        createToolAPI["createTool API"]
        updateToolAPI["updateTool API"]
        updateToolStatusAPI["updateToolStatus API"]
        deleteToolAPI["deleteTool API"]
    end
    
    ToolsList --> getUserToolsAPI
    AddToolButton --> getAvailableToolsAPI
    getAvailableToolsAPI --> AddToolModal["Add Tool Modal"]
    AddToolModal --> createToolAPI
    ToolConfig --> updateToolAPI
    ToolsList --> updateToolStatusAPI
    ToolConfig --> deleteToolAPI
    ToolConfig --> AddActionModal
    AddActionModal --> ToolConfig
```

Sources: [frontend/src/settings/Tools.tsx:1-226](), [frontend/src/settings/ToolConfig.tsx:1-442](), [frontend/src/modals/AddToolModal.tsx:1-172](), [frontend/src/modals/ConfigToolModal.tsx:1-91](), [frontend/src/modals/AddActionModal.tsx:1-97]()

### Tool Types and Configuration

DocsGPT supports different types of tools:

1. **API Tools**: Configure custom API endpoints and actions
2. **Specialized Tools**: Pre-configured tools for specific services (e.g., search engines, knowledge bases)

Each tool can have multiple actions, and actions can have parameters that can be filled by the LLM during runtime or pre-configured.

Sources: [frontend/src/settings/ToolConfig.tsx:18-416](), [frontend/src/settings/types/index.ts:40-87]()

## Common Components and Patterns

Throughout the settings interface, several common components and patterns are used:

### API Service Pattern

All API calls are routed through the `userService` module, which provides methods for interacting with the backend API:

```mermaid
graph TD
    subgraph "Frontend Components"
        SettingsComponents["Settings Components"]
    end
    
    subgraph "API Layer"
        userService["userService"]
        apiClient["apiClient"]
    end
    
    subgraph "Backend"
        FlaskAPI["Flask API"]
    end
    
    SettingsComponents --> userService
    userService --> apiClient
    apiClient --> FlaskAPI
```

Sources: [frontend/src/api/services/userService.ts:1-90](), [frontend/src/api/client.ts:1-78](), [frontend/src/api/endpoints.ts:1-60]()

### Authentication Flow

The settings interface requires authentication to function. DocsGPT supports different authentication methods, including:

1. Simple JWT authentication
2. Session JWT authentication

The authentication token is stored in Redux and included in API requests.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Auth as "Auth Service"
    participant API as "Backend API"
    
    Frontend->>Auth: Check auth type
    Auth-->>Frontend: Return auth type
    
    alt session_jwt
        Frontend->>Auth: Generate new token
        Auth-->>Frontend: Return JWT token
    else simple_jwt
        Frontend->>User: Request JWT token
        User-->>Frontend: Provide JWT token
    end
    
    Frontend->>API: Make authenticated request
    API->>API: Validate JWT token
    API-->>Frontend: Return response
```

Sources: [frontend/src/hooks/useTokenAuth.ts:1-56](), [application/auth.py:1-29]()

## Summary

The Settings and Configuration system in DocsGPT provides a comprehensive interface for managing all aspects of the system. It allows users to customize the behavior of DocsGPT, manage documents, configure integrations, and monitor system performance.

Key features include:

1. General settings for basic preferences
2. Document management for organizing the knowledge base
3. API key management for external integrations
4. Analytics for monitoring system usage
5. Logs for debugging and tracking activity
6. Tool configuration for extending functionality

These features are implemented through a combination of React components, Redux state management, and RESTful API calls to the backend services.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)

</details>



This document provides a technical overview of how DocsGPT integrates with various Large Language Model (LLM) providers and manages LLM configurations. The system uses an abstraction layer that enables seamless switching between different providers through environment-based configuration.

## Architecture Overview

DocsGPT employs an object-oriented design pattern to abstract LLM interactions. The system is built around a base abstract class with concrete implementations for each supported LLM provider, and uses a factory pattern to instantiate the appropriate implementation.

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
        +supports_tools()
        +get_supported_attachment_types()
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    LLMCreator --> BaseLLM : creates
```

Sources:
- [application/llm/base.py:7-67]()
- [application/llm/llm_creator.py:13-35]()

### BaseLLM Abstract Class

The `BaseLLM` class defines the interface that all LLM implementations must follow:

```python
class BaseLLM(ABC):
    def __init__(self, decoded_token=None):
        self.decoded_token = decoded_token
        self.token_usage = {"prompt_tokens": 0, "generated_tokens": 0}
        
    @abstractmethod
    def _raw_gen(self, model, messages, stream, tools, *args, **kwargs):
        pass
        
    def gen(self, model, messages, stream=False, tools=None, *args, **kwargs):
        decorators = [gen_token_usage, gen_cache]
        return self._apply_decorator(
            self._raw_gen,
            decorators=decorators,
            model=model,
            messages=messages,
            stream=stream,
            tools=tools,
            *args,
            **kwargs
        )
```

Key methods include:
- `gen()`: For generating non-streaming responses
- `gen_stream()`: For generating streaming responses
- `_raw_gen()`: Abstract method that concrete implementations must override
- `_raw_gen_stream()`: Abstract method for streaming implementation
- `supports_tools()`: Determines if the LLM can use functions/tools

Both `gen()` and `gen_stream()` apply decorators for token usage tracking and caching before calling the implementation-specific methods.

Sources:
- [application/llm/base.py:7-67]()
- [application/usage.py:29-64]()

### LLMCreator Factory Pattern

The `LLMCreator` serves as a factory for instantiating LLM implementations:

```python
class LLMCreator:
    llms = {
        "openai": OpenAILLM,
        "azure_openai": AzureOpenAILLM,
        "sagemaker": SagemakerAPILLM,
        "huggingface": HuggingFaceLLM,
        "llama.cpp": LlamaCpp,
        "anthropic": AnthropicLLM,
        "docsgpt": DocsGPTAPILLM,
        "premai": PremAILLM,
        "groq": GroqLLM,
        "google": GoogleLLM,
        "novita": NovitaLLM,
    }

    @classmethod
    def create_llm(cls, type, api_key, user_api_key, decoded_token, *args, **kwargs):
        llm_class = cls.llms.get(type.lower())
        if not llm_class:
            raise ValueError(f"No LLM class found for type {type}")
        return llm_class(
            api_key, user_api_key, decoded_token=decoded_token, *args, **kwargs
        )
```

This factory pattern centralizes the creation logic and makes it easy to add new providers.

Sources:
- [application/llm/llm_creator.py:13-35]()

## Request Processing Flow

When a user sends a query to DocsGPT, the following sequence describes how the LLM integration processes the request:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant RAG as "ClassicRAG"
    participant Creator as "LLMCreator"
    participant LLM as "LLM Implementation"
    participant External as "External LLM API"
    
    Client->>RAG: User query
    RAG->>Creator: create_llm(type, api_key, ...)
    Creator->>LLM: Instantiate LLM class
    RAG->>RAG: Search vector store
    RAG->>RAG: Prepare context & messages
    RAG->>LLM: gen() or gen_stream()
    LLM->>LLM: Token usage tracking
    LLM->>LLM: Check cache
    LLM->>LLM: _raw_gen() or _raw_gen_stream()
    LLM->>External: Format & send request
    External->>LLM: Response
    LLM->>RAG: Return formatted response
    RAG->>Client: Response with context
```

Sources:
- [application/retriever/classic_rag.py:8-121]()
- [application/llm/base.py:17-49]()

## 4.1 Supported LLM Providers

DocsGPT integrates with numerous LLM providers through a unified abstraction layer. Each provider is implemented as a subclass of `BaseLLM` and registered in the `LLMCreator` factory.

### Provider Overview

| Provider | Identifier | Class | Streaming | Tools Support | File Attachments |
|----------|-----------|-------|-----------|--------------|------------------|
| DocsGPT Cloud API | `docsgpt` | `DocsGPTAPILLM` | Yes | Yes | No |
| OpenAI | `openai` | `OpenAILLM` | Yes | Yes | Yes (images, PDFs) |
| Azure OpenAI | `azure_openai` | `AzureOpenAILLM` | Yes | Yes | Yes (images, PDFs) |
| Google AI (Gemini) | `google` | `GoogleLLM` | Yes | Yes | Yes (images, PDFs) |
| Anthropic (Claude) | `anthropic` | `AnthropicLLM` | Yes | No | No |
| AWS Sagemaker | `sagemaker` | `SagemakerAPILLM` | Yes | No | No |
| Prem AI | `premai` | `PremAILLM` | Yes | No | No |
| Groq | `groq` | `GroqLLM` | Yes | No | No |
| Novita | `novita` | `NovitaLLM` | Yes | No | No |
| Hugging Face | `huggingface` | `HuggingFaceLLM` | No | No | No |
| Llama.cpp (Local) | `llama.cpp` | `LlamaCpp` | Yes | No | No |

### Provider Selection

The active LLM provider is determined by the `LLM_PROVIDER` environment variable (default: `docsgpt`). The system also supports a fallback LLM configuration for scenarios where the primary provider fails or for specific use cases.

```mermaid
graph TB
    Request["API Request"] --> CheckAgent{"Agent has<br/>custom LLM?"}
    CheckAgent -- Yes --> AgentLLM["Use Agent's LLM Config"]
    CheckAgent -- No --> CheckUser{"User has<br/>API key?"}
    CheckUser -- Yes --> UserLLM["Use User's LLM<br/>(from API key)"]
    CheckUser -- No --> EnvLLM["Use Environment LLM<br/>(LLM_PROVIDER)"]
    
    AgentLLM --> Creator["LLMCreator.create_llm()"]
    UserLLM --> Creator
    EnvLLM --> Creator
    
    Creator --> Factory{"Provider Type"}
    Factory -- "openai" --> OpenAI["OpenAILLM"]
    Factory -- "google" --> Google["GoogleLLM"]
    Factory -- "anthropic" --> Anthropic["AnthropicLLM"]
    Factory -- "llama.cpp" --> Local["LlamaCpp"]
    Factory -- "other" --> Other["Other LLM Implementation"]
    
    OpenAI --> Response["Generate Response"]
    Google --> Response
    Anthropic --> Response
    Local --> Response
    Other --> Response
```

Sources:
- [application/core/settings.py:14-17]()
- [application/core/settings.py:43-45]()
- [application/llm/llm_creator.py:13-35]()

### Provider-Specific Configuration

Each LLM provider requires specific configuration parameters:

**OpenAI:**
- `API_KEY`: OpenAI API key
- `LLM_NAME`: Model name (e.g., `gpt-4o-mini`, `gpt-3.5-turbo`)
- `OPENAI_BASE_URL`: Optional custom base URL for OpenAI-compatible APIs

**Azure OpenAI:**
- `API_KEY`: Azure OpenAI API key
- `OPENAI_API_BASE`: Azure OpenAI endpoint URL
- `OPENAI_API_VERSION`: API version
- `AZURE_DEPLOYMENT_NAME`: Deployment name for answering
- `AZURE_EMBEDDINGS_DEPLOYMENT_NAME`: Deployment name for embeddings

**Google AI (Gemini):**
- `API_KEY`: Google AI API key
- `LLM_NAME`: Model name (e.g., `gemini-2.5-flash`)

**Anthropic:**
- `API_KEY`: Anthropic API key
- `LLM_NAME`: Model name (e.g., `claude-2`)

**AWS Sagemaker:**
- `SAGEMAKER_ENDPOINT`: Endpoint name
- `SAGEMAKER_REGION`: AWS region
- `SAGEMAKER_ACCESS_KEY`: AWS access key
- `SAGEMAKER_SECRET_KEY`: AWS secret key

**Prem AI:**
- `API_KEY`: Prem AI API key
- `PREMAI_PROJECT_ID`: Project ID

**Llama.cpp (Local):**
- `LLM_PATH`: Path to GGUF model file (default: `models/docsgpt-7b-f16.gguf`)

Sources:
- [application/core/settings.py:66-78]()
- [application/core/settings.py:88-94]()
- [application/core/settings.py:23]()

## Message Format Handling

Different LLM providers expect different message formats. DocsGPT handles this by converting messages to the appropriate format before sending them to the provider.

```mermaid
flowchart TB
    Input["Input Messages"] --> FormatCheck{"Provider Type?"}
    FormatCheck -- "OpenAI/Azure" --> OpenAIFormat["_clean_messages_openai()"]
    FormatCheck -- "Google AI" --> GoogleFormat["_clean_messages_google()"]
    FormatCheck -- "Anthropic" --> CustomFormat["Custom Prompt Format"]
    FormatCheck -- "Local Models" --> SimpleFormat["Simple Prompt Format"]
    
    OpenAIFormat --> AttachCheck{"Has Attachments?"}
    GoogleFormat --> AttachCheck
    
    AttachCheck -- Yes --> ProcessAttach["prepare_messages_with_attachments()"]
    AttachCheck -- No --> NoAttach["Standard Request"]
    
    ProcessAttach --> ToolsCheck
    NoAttach --> ToolsCheck
    
    ToolsCheck{"Has Tools?"}
    ToolsCheck -- Yes --> FormatTools["Format Tools for Provider"]
    ToolsCheck -- No --> NoTools["Standard Request"]
    
    FormatTools --> Request["Send to LLM API"]
    NoTools --> Request
    CustomFormat --> Request
    SimpleFormat --> Request
```

Each LLM implementation includes methods to clean and format messages for the specific provider:

### OpenAI Format Handling

```python
def _clean_messages_openai(self, messages):
    cleaned_messages = []
    for message in messages:
        role = message.get("role")
        content = message.get("content")

        if role == "model":
            role = "assistant"

        # Convert content format for OpenAI
        # ...
```

### Google AI Format Handling

```python
def _clean_messages_google(self, messages):
    cleaned_messages = []
    for message in messages:
        role = message.get("role")
        content = message.get("content")

        if role == "assistant":
            role = "model"

        # Convert to Google AI's format
        # ...
```

Sources:
- [application/llm/openai.py:24-88]()
- [application/llm/google_ai.py:149-197]()
- [application/llm/anthropic.py:19-34]()

## Tools and Function Calling

Some LLM providers support tools/function calling, which allows the model to execute functions or make API calls. DocsGPT provides an abstraction for this:

```python
def _supports_tools(self):
    return True
```

For providers that support tools, implementation-specific methods convert tools to the appropriate format:

```python
def _clean_tools_format(self, tools_list):
    # Convert generic tools format to provider-specific format
    # ...
```

### File Attachment Support

Recent LLM providers support file attachments (images, PDFs). DocsGPT includes methods to handle these:

```python
def get_supported_attachment_types(self):
    """Return a list of MIME types supported by this LLM for file uploads."""
    return [
        'application/pdf',
        'image/png',
        'image/jpeg',
        'image/jpg',
        'image/webp',
        'image/gif'
    ]

def prepare_messages_with_attachments(self, messages, attachments=None):
    # Process and attach files to messages
    # ...
```

Sources:
- [application/llm/base.py:51-66]()
- [application/llm/openai.py:146-325]()
- [application/llm/google_ai.py:18-147]()

## 4.2 LLM Configuration

DocsGPT's LLM configuration is managed primarily through environment variables, with support for runtime overrides through agents and API keys.

### Configuration Hierarchy

LLM configuration follows a three-tier hierarchy:

```mermaid
graph TB
    subgraph "Configuration Priority (Highest to Lowest)"
        Agent["Agent-Level Config<br/>Stored in MongoDB agents collection<br/>Per-agent LLM provider and model"]
        APIKey["API Key Config<br/>Stored in MongoDB api_keys collection<br/>Scoped to specific agent"]
        Env["Environment Config<br/>From .env file or environment variables<br/>LLM_PROVIDER, LLM_NAME, API_KEY"]
    end
    
    Agent --> APIKey
    APIKey --> Env
    
    Env --> Primary["Primary LLM<br/>Used for main operations"]
    Env --> Fallback["Fallback LLM<br/>Used when primary fails"]
    
    Primary --> Settings["Settings Object"]
    Fallback --> Settings
    
    Settings --> Runtime["Runtime LLM Creation"]
```

Sources:
- [application/core/settings.py:1-138]()

### Core Environment Variables

The following environment variables control LLM behavior:

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | Primary LLM provider identifier | `docsgpt` |
| `LLM_NAME` | Model name for primary provider | `None` |
| `API_KEY` | API key for primary LLM provider | `None` |
| `EMBEDDINGS_NAME` | Embedding model identifier | `huggingface_sentence-transformers/all-mpnet-base-v2` |
| `EMBEDDINGS_KEY` | API key for embeddings (if separate) | `None` |
| `FALLBACK_LLM_PROVIDER` | Fallback provider identifier | `None` |
| `FALLBACK_LLM_NAME` | Fallback model name | `None` |
| `FALLBACK_LLM_API_KEY` | Fallback provider API key | `None` |

### Token Limits Configuration

DocsGPT maintains per-model token limit configuration to prevent context overflow:

```python
LLM_TOKEN_LIMITS: dict = {
    "gpt-4o-mini": 128000,
    "gpt-3.5-turbo": 4096,
    "claude-2": 1e5,
    "gemini-2.5-flash": 1e6,
}
```

These limits are used to:
- Truncate conversation history when necessary
- Calculate maximum retrievable context
- Validate request sizes before submission

The default maximum history is controlled by `DEFAULT_MAX_HISTORY` (150 tokens).

Sources:
- [application/core/settings.py:14-30]()
- [application/core/settings.py:43-45]()

### Settings Object

The `Settings` class (using `pydantic_settings.BaseSettings`) loads configuration from environment variables and provides type-safe access:

```python
class Settings(BaseSettings):
    AUTH_TYPE: Optional[str] = None
    LLM_PROVIDER: str = "docsgpt"
    LLM_NAME: Optional[str] = None
    EMBEDDINGS_NAME: str = "huggingface_sentence-transformers/all-mpnet-base-v2"
    # ... additional settings
```

The settings object is instantiated once at application startup:

```python
settings = Settings(_env_file=path.joinpath(".env"), _env_file_encoding="utf-8")
```

This singleton instance is imported throughout the application for consistent configuration access.

Sources:
- [application/core/settings.py:12-137]()

### API Key Management

DocsGPT supports multiple levels of API key configuration:

1. **System-level keys**: Set via environment variables (`API_KEY`, `EMBEDDINGS_KEY`)
2. **User-level keys**: Stored in MongoDB `api_keys` collection, linked to specific agents and sources
3. **Runtime keys**: Passed directly in API requests for programmatic access

API keys can be scoped to:
- Specific agents (limiting LLM configuration)
- Specific sources (limiting knowledge base access)
- Token limits (rate limiting)
- Request limits (quota management)

Sources:
- [application/core/settings.py:66-69]()

### Model Selection

Model selection occurs in the following order:

1. **Agent Configuration**: If an agent specifies a custom LLM provider and model, those values take precedence
2. **API Key Configuration**: If authenticated via API key, the key's linked agent configuration is used
3. **User API Key**: If the user provides their own LLM API key, it overrides the system key
4. **Environment Configuration**: Default to `LLM_PROVIDER` and `LLM_NAME` from environment

The `LLMCreator.create_llm()` method handles this resolution:

```python
@classmethod
def create_llm(cls, type, api_key, user_api_key, decoded_token, *args, **kwargs):
    llm_class = cls.llms.get(type.lower())
    if not llm_class:
        raise ValueError(f"No LLM class found for type {type}")
    return llm_class(
        api_key, user_api_key, decoded_token=decoded_token, *args, **kwargs
    )
```

Sources:
- [application/llm/llm_creator.py:27-35]()

### Fallback LLM Configuration

DocsGPT supports a fallback LLM configuration for resilience:

```python
FALLBACK_LLM_PROVIDER: Optional[str] = None
FALLBACK_LLM_NAME: Optional[str] = None
FALLBACK_LLM_API_KEY: Optional[str] = None
```

When configured, the fallback LLM is used when:
- The primary LLM provider experiences errors
- Rate limits are exceeded
- Specific operations require a different model

Sources:
- [application/core/settings.py:43-45]()

## 4.3 Streaming and Response Handling

DocsGPT implements real-time streaming responses using Server-Sent Events (SSE), enabling progressive display of LLM output as it's generated.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Answer as "/api/answer endpoint"
    participant RAG as "ClassicRAG.gen_answer_stream()"
    participant LLM as "LLM._raw_gen_stream()"
    participant Provider as "External LLM API"
    
    Client->>Answer: POST /api/answer<br/>(stream=true)
    Answer->>RAG: Initialize RAG pipeline
    RAG->>RAG: Retrieve context from vector store
    RAG->>LLM: gen_stream(model, messages, tools)
    LLM->>Provider: Stream request
    
    loop For each chunk
        Provider->>LLM: Response chunk
        LLM->>RAG: Yield chunk
        RAG->>Answer: Process chunk
        Answer->>Client: SSE event
    end
    
    RAG->>Answer: Complete with sources
    Answer->>Client: Final events (source, end)
```

Sources:
- [application/api/answer.py]() (referenced in system diagrams)

### Server-Sent Events Protocol

DocsGPT streams responses using SSE with a structured event format. Each event has a `type` field that determines how the client should process it:

| Event Type | Description | Payload |
|------------|-------------|---------|
| `id` | Conversation identifier | `{"id": "conv_123"}` |
| `thought` | Reasoning/planning output | `{"thought": "Analyzing the question..."}` |
| `source` | Retrieved document sources | `{"title": "doc.pdf", "text": "...", "page": 5}` |
| `tool_calls` | Tool/function invocations | `{"name": "search", "arguments": {...}, "response": "..."}` |
| `answer` | Incremental answer text | `{"answer": "partial response"}` |
| `error` | Error information | `{"error": "Error message"}` |
| `end` | Stream completion | `{}` |

Example SSE stream:

```
data: {"type": "id", "id": "conv_abc123"}

data: {"type": "thought", "thought": "Searching through documentation..."}

data: {"type": "source", "source": {"title": "Installation Guide", "text": "...", "page": 1}}

data: {"type": "answer", "answer": "To install"}

data: {"type": "answer", "answer": " DocsGPT, you"}

data: {"type": "answer", "answer": " need to..."}

data: {"type": "end"}
```

Sources:
- System Diagram 3 (Conversation and Question-Answering Flow)

### Frontend Streaming Integration

The frontend consumes SSE streams and updates the UI incrementally:

```mermaid
graph TB
    SSE["EventSource<br/>/api/answer"] --> Parser["Parse SSE Events"]
    
    Parser --> TypeCheck{"Event Type"}
    
    TypeCheck -- "id" --> UpdateID["updateStreamingQuery()<br/>Set conversation ID"]
    TypeCheck -- "thought" --> UpdateThought["updateThought()<br/>Display reasoning"]
    TypeCheck -- "source" --> UpdateSource["updateStreamingSource()<br/>Add citation"]
    TypeCheck -- "tool_calls" --> UpdateTools["updateToolCalls()<br/>Show tool execution"]
    TypeCheck -- "answer" --> UpdateAnswer["updateStreamingQuery()<br/>Append text"]
    TypeCheck -- "error" --> HandleError["raiseError()<br/>Display error"]
    TypeCheck -- "end" --> Complete["Complete query<br/>Save to MongoDB"]
    
    UpdateID --> Redux["Redux Store<br/>conversationSlice"]
    UpdateThought --> Redux
    UpdateSource --> Redux
    UpdateTools --> Redux
    UpdateAnswer --> Redux
    HandleError --> Redux
    Complete --> Redux
    
    Redux --> UI["ConversationBubble<br/>Live updates"]
```

The Redux `conversationSlice` manages streaming state with actions for each event type:
- `updateStreamingQuery`: Appends answer chunks and updates status
- `updateThought`: Sets reasoning text
- `updateStreamingSource`: Adds document sources
- `updateToolCalls`: Records tool invocations
- `raiseError`: Handles error states

Sources:
- System Diagram 3 (Conversation and Question-Answering Flow)
- [frontend/src/conversation/conversationSlice.ts]() (referenced in diagrams)

### Token Usage Tracking

During streaming, DocsGPT tracks token usage for analytics and billing:

```mermaid
graph LR
    Stream["LLM Stream"] --> Count["Token Counter"]
    Count --> Prompt["Prompt Tokens"]
    Count --> Generated["Generated Tokens"]
    
    Prompt --> Usage["token_usage object"]
    Generated --> Usage
    
    Usage --> Decorator["gen_token_usage decorator"]
    Decorator --> Update["update_token_usage()"]
    Update --> MongoDB["MongoDB usage collection"]
    
    MongoDB --> Analytics["Analytics Dashboard"]
```

The `gen_token_usage` decorator wraps all LLM calls to:
1. Count input tokens from messages
2. Count output tokens from response
3. Store usage data in MongoDB with:
   - User ID (from JWT token)
   - API key (if applicable)
   - Prompt tokens
   - Generated tokens
   - Timestamp

This enables:
- Per-user usage analytics
- API key quota enforcement
- Cost tracking and reporting
- Rate limiting

Sources:
- [application/usage.py]() (referenced in old content)

### Caching Strategy

DocsGPT implements LLM response caching to reduce costs and latency:

```python
def gen_cache(func):
    def wrapper(self, model, messages, stream, tools, **kwargs):
        # Generate cache key from messages
        cache_key = generate_cache_key(messages)
        
        # Check Redis cache
        cached_response = redis_client.get(cache_key)
        if cached_response:
            return cached_response
        
        # Generate response
        result = func(self, model, messages, stream, tools, **kwargs)
        
        # Cache for future requests
        redis_client.setex(cache_key, 3600, result)
        return result
    return wrapper
```

The cache:
- Uses Redis (database 2, configured via `CACHE_REDIS_URL`)
- Keys are hashed from message content
- TTL is typically 1 hour
- Only caches non-streaming responses
- Respects user authentication (keys include user context)

Sources:
- [application/core/settings.py:62]()

## Adding a New LLM Provider

To add a new LLM provider to DocsGPT:

1. Create a new class that inherits from `BaseLLM`
2. Implement the required methods:
   - `_raw_gen()` for non-streaming responses
   - `_raw_gen_stream()` for streaming responses
   - Optionally, `_supports_tools()` if the provider supports tools
   - Optionally, `get_supported_attachment_types()` and `prepare_messages_with_attachments()`

3. Add the new class to the `llms` dictionary in `LLMCreator`

Here's a simplified example:

```python
class NewProviderLLM(BaseLLM):
    def __init__(self, api_key=None, user_api_key=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_key = api_key
        self.user_api_key = user_api_key
        self.client = NewProviderClient(api_key=self.api_key)

    def _raw_gen(self, baseself, model, messages, stream=False, tools=None, **kwargs):
        # Format messages for this provider
        # Make API request
        # Return response
        pass

    def _raw_gen_stream(self, baseself, model, messages, stream=True, tools=None, **kwargs):
        # Format messages for this provider
        # Make streaming API request
        # Yield chunks of the response
        pass

    def _supports_tools(self):
        # Return True if this provider supports tools
        return False
```

Then add it to the `LLMCreator`:

```python
class LLMCreator:
    llms = {
        # Existing providers...
        "new_provider": NewProviderLLM,
    }
```

Sources:
- [application/llm/base.py:7-67]()
- [application/llm/llm_creator.py:13-35]()

## Key Implementation Features

Different LLM providers have specific implementation features:

### OpenAI and Azure OpenAI

- Full support for function calling/tools
- Image and PDF attachment support
- Streaming response support
- Token usage tracking

### Google AI (Gemini)

- Tools support with format conversion
- File attachment support
- System instruction handling
- Streaming response support

### Local Models (Llama.cpp)

- Simple wrapper around llama.cpp
- Thread-safe singleton pattern for model loading
- Basic streaming support
- Simplified prompt format

### Anthropic Claude

- Custom prompt format with `HUMAN_PROMPT` and `AI_PROMPT`
- Streaming response support
- Limited to text-only interactions

Sources:
- [application/llm/openai.py:11-344]()
- [application/llm/google_ai.py:11-325]()
- [application/llm/llama_cpp.py:5-55]()
- [application/llm/anthropic.py:5-50]()

## Conclusion

The LLM integration in DocsGPT provides a flexible and extensible way to work with various language model providers. The abstraction layer makes it easy to add new providers and use them in different parts of the application. This modular design ensures that the core functionality (RAG, search) can work with any supported LLM provider, allowing users to choose the one that best fits their needs and budget.

---

# Page: Supported LLM Providers

# Supported LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [package-lock.json](package-lock.json)

</details>



This page provides a comprehensive overview of the Large Language Model (LLM) providers integrated into DocsGPT. It details which LLM services are supported, their implementation details, and their specific capabilities within the system. For information about configuring these providers, see [LLM Configuration](#4.2).

## LLM Architecture Overview

DocsGPT implements a modular architecture for integrating with various LLM providers. All provider implementations inherit from a common `BaseLLM` abstract class that provides a standard interface for interacting with different LLM services.

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    LLMCreator --> BaseLLM : creates
```

Sources: [application/llm/base.py]()

## Supported LLM Providers

### OpenAI

OpenAI integration provides access to GPT models through their official Python SDK.

**Key Features:**
- Supports streaming responses
- Supports function calling (tools API)
- Handles file attachments (PDFs, images)
- Compatible with all OpenAI chat completion models

**Implementation Details:**
- Class: `OpenAILLM`
- Configurable with custom base URL
- Handles message formatting for OpenAI-specific API requirements

```mermaid
flowchart TD
    A["User Query"] --> B["OpenAILLM"]
    B --> C["OpenAI API Client"]
    B --> D["Message Formatting"]
    D --> E["_clean_messages_openai()"]
    B --> F["File Handling"]
    F --> G["prepare_messages_with_attachments()"]
    C --> H["chat.completions.create()"]
    H --> I["Streaming Response"]
    H --> J["Function Calling"]
```

Sources: [application/llm/openai.py:11-147]()

### Azure OpenAI

Azure OpenAI implementation extends the base OpenAI implementation to work with Azure-hosted models.

**Key Features:**
- Inherits all OpenAI features
- Uses Azure-specific endpoints and authentication
- Configurable with deployment name

**Implementation Details:**
- Class: `AzureOpenAILLM` (extends `OpenAILLM`)
- Uses Azure OpenAI SDK with Azure-specific parameters

Sources: [application/llm/openai.py:327-343]()

### Google AI

Google AI integration provides access to Google's Gemini models through their official SDK.

**Key Features:**
- Supports Gemini model family
- Supports function calling (tools)
- Handles file attachments (PDFs, images)
- Special handling for system instructions

**Implementation Details:**
- Class: `GoogleLLM`
- Configurable with API key
- Supports file uploads to Google for more efficient processing
- Custom message formatting for Google's API requirements

```mermaid
flowchart TD
    A["User Query"] --> B["GoogleLLM"]
    B --> C["genai Client"]
    B --> D["File Handling"]
    D --> E["_upload_file_to_google()"]
    B --> F["Message Formatting"]
    F --> G["_clean_messages_google()"]
    B --> H["Tool Formatting"]
    H --> I["_clean_tools_format()"]
    C --> J["models.generate_content()"]
    C --> K["models.generate_content_stream()"]
```

Sources: [application/llm/google_ai.py:11-326]()

### Anthropic

Anthropic integration provides access to the Claude family of models.

**Key Features:**
- Supports Claude model family
- Streaming support
- Uses human/AI prompt formatting

**Implementation Details:**
- Class: `AnthropicLLM`
- Uses Anthropic's official Python SDK
- Special prompt formatting with `HUMAN_PROMPT` and `AI_PROMPT` markers

Sources: [application/llm/anthropic.py:5-51]()

### DocsGPT API

DocsGPT API implementation provides access to DocsGPT's hosted API service.

**Key Features:**
- Compatible with OpenAI-style interface
- Uses hosted API at "https://oai.arc53.com"
- Supports function calling (tools)

**Implementation Details:**
- Class: `DocsGPTAPILLM`
- Uses a fixed API key "sk-docsgpt-public"
- Message format compatible with OpenAI

Sources: [application/llm/docsgpt_provider.py:7-131]()

### Llama CPP

Llama CPP integration enables local inference using the llama.cpp library.

**Key Features:**
- Local model inference with no external API calls
- Singleton pattern for efficient model instance management
- Custom prompt formatting

**Implementation Details:**
- Class: `LlamaCpp`
- Requires llama-cpp-python package
- Uses specific prompt structure with instruction, context, and answer sections
- Not compatible with function calling

Sources: [application/llm/llama_cpp.py:5-55]()

### Hugging Face

Hugging Face integration enables the use of models hosted on Hugging Face's model hub.

**Key Features:**
- Supports local or hosted models
- Optional 4-bit quantization for optimized performance
- Uses text generation pipeline

**Limitations:**
- Streaming not supported yet

**Implementation Details:**
- Class: `HuggingFaceLLM`
- Uses transformers and LangChain's HuggingFacePipeline
- Custom prompt formatting with instruction/context/answer structure

Sources: [application/llm/huggingface.py:4-68]()

### SageMaker

SageMaker integration enables the use of models deployed on AWS SageMaker.

**Key Features:**
- Uses AWS SageMaker endpoints
- Supports streaming responses
- Custom handling for chunked responses

**Implementation Details:**
- Class: `SagemakerAPILLM`
- Includes `LineIterator` helper class for parsing response streams
- Uses boto3 for AWS API integration
- Custom prompt formatting with instruction/context/answer structure

Sources: [application/llm/sagemaker.py:7-141]()

### PremAI

PremAI integration provides access to PremAI's language models.

**Key Features:**
- Configurable with project ID
- Supports streaming

**Implementation Details:**
- Class: `PremAILLM`
- Uses PremAI's SDK
- Configurable with project ID from settings

Sources: [application/llm/premai.py:5-39]()

## LLM Provider Compatibility Matrix

The following table summarizes the features supported by each LLM provider:

| Provider | Function Calling | Streaming | File Attachments | Local Inference |
|----------|-----------------|-----------|-----------------|-----------------|
| OpenAI | ✅ | ✅ | ✅ | ❌ |
| Azure OpenAI | ✅ | ✅ | ✅ | ❌ |
| Google AI | ✅ | ✅ | ✅ | ❌ |
| Anthropic | ❌ | ✅ | ❌ | ❌ |
| DocsGPT API | ✅ | ✅ | ❌ | ❌ |
| Llama CPP | ❌ | ✅ | ❌ | ✅ |
| Hugging Face | ❌ | ❌ | ❌ | ✅ |
| SageMaker | ❌ | ✅ | ❌ | ❌ |
| PremAI | ❌ | ✅ | ❌ | ❌ |

Sources: [application/llm/openai.py](), [application/llm/google_ai.py](), [application/llm/anthropic.py](), [application/llm/docsgpt_provider.py](), [application/llm/llama_cpp.py](), [application/llm/huggingface.py](), [application/llm/sagemaker.py](), [application/llm/premai.py]()

## LLM Provider Selection and Configuration

DocsGPT implements a factory pattern for creating LLM provider instances based on configuration or user selection. The `LLMCreator` class handles instantiating the appropriate LLM implementation.

```mermaid
flowchart TD
    A["User LLM Selection"] --> B["LLMCreator"]
    B --> C{"Provider Type"}
    C -->|"openai"| D["OpenAILLM"]
    C -->|"google"| E["GoogleLLM"]
    C -->|"anthropic"| F["AnthropicLLM"]
    C -->|"huggingface"| G["HuggingFaceLLM"]
    C -->|"llama_cpp"| H["LlamaCpp"]
    C -->|"docsgpt"| I["DocsGPTAPILLM"]
    C -->|"azure"| J["AzureOpenAILLM"]
    C -->|"sagemaker"| K["SagemakerAPILLM"]
    C -->|"premai"| L["PremAILLM"]
    B --> M["API Key Management"]
    M --> N["Environment Variables"]
    M --> O["User-Provided Keys"]
```

Sources: [application/llm/base.py]()

## File Attachment Support

Some LLM providers (OpenAI, Google AI) have special handling for file attachments, allowing for efficient processing of PDFs and images.

**OpenAI File Handling:**
- Images are encoded as base64 data URLs
- PDFs are uploaded to OpenAI's files API
- Supported types: PNG, JPEG, WebP, GIF, PDF

**Google AI File Handling:**
- Files are uploaded to Google's files API
- Supported types: PNG, JPEG, WebP, GIF, PDF

Sources: [application/llm/openai.py:149-325](), [application/llm/google_ai.py:18-147]()

## Message Formatting

Each LLM provider requires specific message formatting for their API. DocsGPT handles this through provider-specific methods:

- OpenAI: `_clean_messages_openai()`
- Google AI: `_clean_messages_google()`
- Others: Custom formatting in `_raw_gen()` methods

This abstraction allows the rest of the application to use a consistent message format, with provider-specific conversions happening internally.

Sources: [application/llm/openai.py:24-88](), [application/llm/google_ai.py:149-197]()

## Function Calling Support

Function calling (also known as tools API) allows LLMs to invoke functions or tools during conversation. Providers that support this feature include:

- OpenAI
- Azure OpenAI
- Google AI
- DocsGPT API

Each provider implementation has a `_supports_tools()` method that indicates whether function calling is supported.

Sources: [application/llm/openai.py:146-147](), [application/llm/google_ai.py:324-325](), [application/llm/docsgpt_provider.py:130-131]()

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)

</details>



This page explains how to configure and customize Language Model (LLM) providers in DocsGPT. For information about the different supported LLM providers, see [Supported LLM Providers](#4.1). This document focuses on the configuration mechanisms, environment settings, and integration options for connecting DocsGPT to various LLM backends.

## LLM Architecture Overview

DocsGPT implements a flexible and modular architecture for integrating different LLM providers. At its core is an abstraction layer that allows DocsGPT to communicate with various language models through a consistent interface.

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
        #_supports_tools()
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    LLMCreator --> BaseLLM : creates
```

Sources: `application/llm/openai.py`, `application/llm/docsgpt_provider.py`, `application/llm/llama_cpp.py`, `application/llm/anthropic.py`, `application/llm/huggingface.py`, `application/llm/novita.py`, `application/llm/premai.py`, `application/llm/sagemaker.py`

Each LLM provider extends the `BaseLLM` abstract class and implements the specific logic needed to interact with that provider's API or local models. The `LLMCreator` factory class instantiates the appropriate implementation based on configuration settings.

## Configuration Methods

DocsGPT offers several ways to configure which LLM provider to use and how to interact with it:

### 1. Setup Script (Recommended for New Installations)

The included `setup.sh` script provides an interactive way to configure DocsGPT with your preferred LLM provider. Running this script gives you four main options:

```mermaid
flowchart TD
    Start["Run ./setup.sh"] --> Menu["Main Menu"]
    Menu --> Option1["1. Use DocsGPT Public API Endpoint"]
    Menu --> Option2["2. Serve Local (with Ollama)"]
    Menu --> Option3["3. Connect Local Inference Engine"]
    Menu --> Option4["4. Connect Cloud API Provider"]
    
    Option3 --> LocalOptions["Choose Local Engine:
                             - LLaMa.cpp
                             - Ollama
                             - TGI
                             - SGLang
                             - vLLM
                             - Aphrodite
                             - FriendliAI
                             - LMDeploy"]
                             
    Option4 --> CloudOptions["Choose Cloud Provider:
                             - OpenAI
                             - Google (Vertex AI, Gemini)
                             - Anthropic (Claude)
                             - Groq
                             - HuggingFace Inference API
                             - Azure OpenAI
                             - Novita"]
                             
    Option1 --> ConfigEnv1["Configure .env file"]
    Option2 --> ConfigEnv2["Configure .env file"] 
    LocalOptions --> ConfigEnv3["Configure .env file"]
    CloudOptions --> ConfigEnv4["Configure .env file"]
    
    ConfigEnv1 --> Launch["Launch DocsGPT"]
    ConfigEnv2 --> Launch
    ConfigEnv3 --> Launch
    ConfigEnv4 --> Launch
```

Sources: `setup.sh`

### 2. Environment Variables (Manual Configuration)

You can manually configure the LLM settings by editing the `.env` file at the root of the project. The key environment variables for LLM configuration are:

| Variable | Description | Example Values |
|----------|-------------|----------------|
| `LLM_NAME` | The LLM provider to use | `openai`, `google`, `anthropic`, `docsgpt`, `huggingface`, `llama_cpp` |
| `MODEL_NAME` | The specific model to use | `gpt-4o`, `claude-3.5-sonnet-latest`, `llama3.2:1b` |
| `API_KEY` | API key for the selected provider | `sk-...` |
| `VITE_API_STREAMING` | Enable streaming responses | `true`, `false` |
| `OPENAI_BASE_URL` | Custom base URL for OpenAI-compatible APIs | `http://localhost:11434/v1` |

Provider-specific variables may also be required, such as:

| Variable | Used By | Purpose |
|----------|---------|---------|
| `AZURE_DEPLOYMENT_NAME` | Azure OpenAI | The deployment name for your Azure OpenAI resource |
| `OPENAI_API_BASE` | Azure OpenAI | Base URL for Azure OpenAI API |
| `OPENAI_API_VERSION` | Azure OpenAI | API version for Azure OpenAI |
| `PREMAI_PROJECT_ID` | PremAI | Project ID for PremAI |
| `SAGEMAKER_ENDPOINT` | Sagemaker | Endpoint name for Sagemaker model |

Sources: `setup.sh`, `application/llm/openai.py`, `application/llm/premai.py`, `application/llm/sagemaker.py`

### 3. UI Configuration (Cloud Version)

In the cloud version of DocsGPT, you can change the LLM provider directly from the chat interface:

1. Visit the chat screen where you'll see the currently selected LLM
2. Click on it to see a dropdown of available LLM options
3. Select your preferred LLM

Sources: `docs/pages/Guides/How-to-use-different-LLM.mdx`

## Provider-Specific Configuration

### OpenAI Configuration

The OpenAI provider is one of the most versatile, supporting various models and features:

```mermaid
flowchart TD
    subgraph "OpenAILLM Configuration"
        API["API Key Setting"] --> Client["OpenAI Client"]
        BaseURL["Optional Custom Base URL"] --> Client
        Client --> Features
        
        subgraph "Features"
            Stream["Streaming Support"]
            Tools["Function Calling/Tools"]
            Attachments["File/Image Attachments"]
        end
    end
```

Key configuration options:
- `API_KEY`: Your OpenAI API key
- `OPENAI_BASE_URL`: Optional custom endpoint (useful for OpenAI-compatible APIs)
- `MODEL_NAME`: The model to use (e.g., `gpt-4o`, `gpt-3.5-turbo`)

Sources: `application/llm/openai.py`

### Azure OpenAI Configuration

Azure OpenAI extends the OpenAI provider with Azure-specific settings:

```
API_KEY=your-azure-openai-key
LLM_NAME=azure_openai
MODEL_NAME=gpt-4o
OPENAI_API_BASE=https://your-resource-name.openai.azure.com
OPENAI_API_VERSION=2024-02-01
AZURE_DEPLOYMENT_NAME=your-deployment-name
```

Sources: `application/llm/openai.py`

### Local Model Configuration

For local inference engines like Llama.cpp, configuration focuses on the model path and performance settings:

```
LLM_NAME=llama_cpp
MODEL_PATH=/path/to/your/model.gguf
```

For Ollama:

```
LLM_NAME=openai
MODEL_NAME=llama3.2:1b
OPENAI_BASE_URL=http://host.docker.internal:11434/v1
API_KEY=xxxx
```

Sources: `application/llm/llama_cpp.py`, `setup.sh`

### DocsGPT Public API

For the simplest setup, you can use the DocsGPT public API:

```
LLM_NAME=docsgpt
VITE_API_STREAMING=true
```

This connects to DocsGPT's hosted API service using a public key.

Sources: `application/llm/docsgpt_provider.py`, `setup.sh`

## Advanced Configuration

### Message Formatting and Context Handling

Different LLM providers require different message formats. DocsGPT handles this automatically based on the selected provider:

- OpenAI-compatible providers use a chat format with roles (user, assistant, system)
- Anthropic uses a specific format with `HUMAN_PROMPT` and `AI_PROMPT` markers
- Local models may use a custom prompt template

Example of context and question formatting for local models:

```
### Instruction 
{user_question} 
### Context 
{context} 
### Answer 
```

Sources: `application/llm/llama_cpp.py`, `application/llm/anthropic.py`

### Streaming Responses

Most providers support streaming responses for a better user experience. This is controlled by:

1. The `VITE_API_STREAMING` environment variable (set to `true` to enable)
2. The `stream` parameter passed to the LLM's generation methods

The base LLM interface provides both streaming and non-streaming methods:
- `gen()` for complete responses
- `gen_stream()` for streaming responses

Sources: `application/llm/openai.py`, `application/llm/anthropic.py`, `application/llm/premai.py`

### Attachment Handling

Some providers (notably OpenAI) support file attachments like images and PDFs. DocsGPT includes special handling for these:

```mermaid
flowchart TD
    subgraph "Attachment Processing"
        Upload["User Uploads File"] --> DetectType["Detect MIME Type"]
        DetectType --> CheckSupport["Check Provider Support"]
        
        CheckSupport -->|"Image (PNG, JPEG, etc.)"| ProcessImage["Convert to Base64"]
        CheckSupport -->|"PDF"| ProcessPDF["Upload to OpenAI Files API"]
        
        ProcessImage --> AddToMessage["Add to Message Content"]
        ProcessPDF --> AddToMessage
        
        AddToMessage --> SendToLLM["Send to LLM"]
    end
```

Sources: `application/llm/openai.py`

## Example Configurations

### OpenAI Configuration

```
API_KEY=sk-your-openai-key
LLM_NAME=openai
MODEL_NAME=gpt-4o
VITE_API_STREAMING=true
```

### Anthropic (Claude) Configuration

```
API_KEY=sk-ant-your-anthropic-key
LLM_NAME=anthropic
MODEL_NAME=claude-3.5-sonnet-latest
VITE_API_STREAMING=true
```

### Local Ollama Configuration

```
API_KEY=xxxx
LLM_NAME=openai
MODEL_NAME=llama3.2:1b
VITE_API_STREAMING=true
OPENAI_BASE_URL=http://localhost:11434/v1
EMBEDDINGS_NAME=huggingface_sentence-transformers/all-mpnet-base-v2
```

Sources: `setup.sh`

## Troubleshooting Common Issues

### API Key Issues

If you encounter "Invalid API key" or "Authentication error" messages:
- Verify your API key is correct and not expired
- Check you're using the right LLM provider for your key
- Ensure any necessary billing is set up for the API service

### Connection Issues

If DocsGPT cannot connect to your LLM provider:
- For local models, ensure the server is running (e.g., Ollama server)
- For custom endpoints, check the base URL is correct
- Verify network connectivity and firewall settings

### Model Loading Issues

If a local model fails to load:
- Check that you have sufficient RAM for the model
- Verify the model path is correct
- Ensure you have the required dependencies installed

Sources: `application/llm/llama_cpp.py`, `setup.sh`

---

# Page: Streaming and Response Handling

# Streaming and Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/index.css](frontend/src/index.css)

</details>



This page documents the streaming response architecture in DocsGPT, which enables real-time incremental display of AI-generated answers using Server-Sent Events (SSE). The streaming system provides a responsive user experience by updating the UI progressively as the LLM generates tokens, rather than waiting for the complete response.

For information about LLM configuration and provider selection, see [LLM Configuration](#4.2). For details about the complete conversation flow including retrieval, see Diagram 3 in the system architecture overview.

## Overview

DocsGPT implements streaming responses using Server-Sent Events (SSE), a unidirectional protocol that allows the backend to push multiple events to the frontend over a single HTTP connection. The streaming mode is controlled by the `VITE_API_STREAMING` environment variable and processes six distinct event types to provide granular updates for answers, sources, reasoning, tool execution, and errors.

The architecture separates streaming logic between the main web application and embeddable widgets, sharing common patterns while adapting to each interface's requirements.

Sources: [frontend/.env.development:4](), [frontend/src/conversation/conversationSlice.ts:23]()

## Streaming Architecture

The following diagram illustrates the complete flow from API request through event streaming to UI rendering:

```mermaid
graph TB
    UserInput["User submits question<br/>Conversation.tsx"]
    
    subgraph "Redux Layer"
        Dispatch["dispatch(fetchAnswer)"]
        FetchThunk["fetchAnswer thunk<br/>conversationSlice.ts:33-227"]
        CheckMode{"API_STREAMING<br/>enabled?"}
        StreamHandler["handleFetchAnswerSteaming<br/>conversationHandlers.ts"]
        NonStreamHandler["handleFetchAnswer<br/>conversationHandlers.ts"]
    end
    
    subgraph "Network Layer"
        AbortController["AbortController<br/>conversationSlice.ts:25-31"]
        SSEConnection["SSE Connection<br/>/api/answer"]
        EventStream["EventSource stream"]
    end
    
    subgraph "Event Processing"
        OnEvent["onEvent callback<br/>conversationSlice.ts:64-154"]
        ParseEvent["JSON.parse(event.data)"]
        EventRouter{"data.type"}
        
        IdHandler["'id' → updateConversationId"]
        ThoughtHandler["'thought' → updateThought"]
        SourceHandler["'source' → updateStreamingSource"]
        ToolHandler["'tool_call' → updateToolCall"]
        AnswerHandler["'answer' → updateStreamingQuery"]
        ErrorHandler["'error' → raiseError"]
        EndHandler["'end' → setStatus('idle')"]
        StructuredHandler["'structured_answer'<br/>→ updateStreamingQuery"]
    end
    
    subgraph "Redux Store Updates"
        ConvSlice["conversationSlice state<br/>queries[], status"]
        QueryUpdate["queries[index].response += data.answer"]
        ThoughtUpdate["queries[index].thought += data.thought"]
        SourceUpdate["queries[index].sources = data.source"]
        ToolUpdate["queries[index].tool_calls[]"]
        ErrorUpdate["queries[index].error"]
    end
    
    subgraph "UI Rendering"
        ConvBubble["ConversationBubble<br/>ConversationBubble.tsx"]
        MarkdownRender["ReactMarkdown<br/>with incremental content"]
        ThoughtSection["Thought section<br/>collapsible"]
        SourcesGrid["Sources display<br/>grid layout"]
        ToolAccordion["Tool calls accordion"]
        Spinner["Loading spinner<br/>isStreaming=true"]
    end
    
    UserInput --> Dispatch
    Dispatch --> FetchThunk
    FetchThunk --> CheckMode
    
    CheckMode -->|"true"| StreamHandler
    CheckMode -->|"false"| NonStreamHandler
    
    StreamHandler --> AbortController
    AbortController --> SSEConnection
    SSEConnection --> EventStream
    
    EventStream --> OnEvent
    OnEvent --> ParseEvent
    ParseEvent --> EventRouter
    
    EventRouter --> IdHandler
    EventRouter --> ThoughtHandler
    EventRouter --> SourceHandler
    EventRouter --> ToolHandler
    EventRouter --> AnswerHandler
    EventRouter --> ErrorHandler
    EventRouter --> EndHandler
    EventRouter --> StructuredHandler
    
    IdHandler --> ConvSlice
    ThoughtHandler --> ThoughtUpdate
    SourceHandler --> SourceUpdate
    ToolHandler --> ToolUpdate
    AnswerHandler --> QueryUpdate
    ErrorHandler --> ErrorUpdate
    EndHandler --> ConvSlice
    StructuredHandler --> QueryUpdate
    
    ConvSlice --> ConvBubble
    QueryUpdate --> MarkdownRender
    ThoughtUpdate --> ThoughtSection
    SourceUpdate --> SourcesGrid
    ToolUpdate --> ToolAccordion
    
    ConvBubble --> Spinner
```

**Streaming Request Lifecycle**

The streaming process begins when `fetchAnswer` is dispatched with a question. An `AbortController` is created to enable request cancellation if the user navigates away or submits a new question. The backend establishes an SSE connection and streams events incrementally. Each event is parsed, routed by type, and dispatches corresponding Redux actions to update the store. React components subscribed to the store re-render incrementally, displaying progressively updated content to the user.

Sources: [frontend/src/conversation/conversationSlice.ts:33-227](), [frontend/src/conversation/Conversation.tsx:50-55]()

## Event Types and Payload Structure

The streaming protocol defines eight event types, each carrying specific data:

| Event Type | Purpose | Payload Fields | Redux Action |
|------------|---------|---------------|--------------|
| `id` | Initialize conversation ID | `id: string` | `updateConversationId` |
| `thought` | Stream reasoning/thinking process | `thought: string` (incremental) | `updateThought` |
| `source` | Send retrieved source documents | `source: Array<{title, text, link}>` | `updateStreamingSource` |
| `tool_call` | Report tool execution status | `data: {call_id, tool_name, action_name, arguments, status, result, error}` | `updateToolCall` |
| `answer` | Stream answer tokens | `answer: string` (incremental token) | `updateStreamingQuery` |
| `structured_answer` | Send structured response | `answer: string, structured: boolean, schema: object` | `updateStreamingQuery` |
| `error` | Report errors | `error: string` | `raiseError` |
| `end` | Signal completion | (no payload) | `setStatus('idle')` |

**Event Ordering and Timing**

Events arrive in a specific order to support progressive rendering:
1. `id` - sent first if creating new conversation
2. `source` - sent after retrieval, before answer generation
3. `thought` - streamed during reasoning phase (if enabled)
4. `tool_call` - sent multiple times per tool with status updates
5. `answer` - streamed continuously as tokens are generated
6. `end` - sent last to signal completion

Sources: [frontend/src/conversation/conversationSlice.ts:88-154](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:738-766]()

## Redux State Management

The `conversationSlice` manages streaming state through specialized reducers that handle incremental updates:

```mermaid
graph LR
    subgraph "conversationSlice State"
        State["queries: Query[]<br/>status: Status<br/>conversationId: string | null"]
    end
    
    subgraph "Streaming Reducers"
        USQ["updateStreamingQuery<br/>conversationSlice.ts:248-273"]
        UT["updateThought<br/>conversationSlice.ts:281-296"]
        USS["updateStreamingSource<br/>conversationSlice.ts:297-308"]
        UTC["updateToolCall<br/>conversationSlice.ts:309-327"]
        RE["raiseError<br/>conversationSlice.ts:341-353"]
        UCI["updateConversationId<br/>conversationSlice.ts:274-280"]
    end
    
    subgraph "Query Object"
        Query["Query {<br/>  prompt: string<br/>  response?: string<br/>  thought?: string<br/>  sources?: Array<br/>  tool_calls?: Array<br/>  error?: string<br/>  feedback?: FEEDBACK<br/>}"]
    end
    
    subgraph "Conversation ID Guard"
        Guard["if (conversationId !== state.conversationId)<br/>return // Ignore stale events"]
    end
    
    State --> USQ
    State --> UT
    State --> USS
    State --> UTC
    State --> RE
    State --> UCI
    
    USQ --> Guard
    UT --> Guard
    USS --> Guard
    
    Guard --> Query
    
    USQ -->|"response += token"| Query
    UT -->|"thought += token"| Query
    USS -->|"sources = array"| Query
    UTC -->|"tool_calls.push/update"| Query
    RE -->|"error = message"| Query
```

**Conversation ID Guard Pattern**

The streaming reducers implement a conversation ID guard to prevent race conditions when users submit multiple questions rapidly. Each reducer checks whether the incoming event's `conversationId` matches the current `state.conversationId` before applying updates. This ensures that events from a previous request are ignored if a new conversation has started.

```typescript
// conversationSlice.ts:256-259
if (state.status === 'idle' || state.conversationId !== conversationId)
  return;
```

**Incremental String Concatenation**

The `updateStreamingQuery` and `updateThought` reducers implement incremental string concatenation to build up the full response token by token:

```typescript
// conversationSlice.ts:261-264
if (query.response != undefined) {
  state.queries[index].response =
    (state.queries[index].response || '') + query.response;
}
```

This pattern allows the UI to display partial responses as they arrive, creating a typewriter effect.

Sources: [frontend/src/conversation/conversationSlice.ts:248-327](), [frontend/src/conversation/conversationModels.ts:40-53]()

## Component Rendering During Streaming

The `ConversationBubble` component adapts its rendering behavior based on the `isStreaming` prop to provide appropriate visual feedback and prevent premature user interactions:

```mermaid
graph TB
    CB["ConversationBubble component"]
    
    subgraph "Props"
        Message["message?: string"]
        Type["type: MESSAGE_TYPE"]
        Thought["thought?: string"]
        Sources["sources?: Array"]
        ToolCalls["toolCalls?: ToolCallsType[]"]
        IsStreaming["isStreaming?: boolean"]
    end
    
    subgraph "Conditional Rendering"
        CheckStreaming{"isStreaming?"}
        HideFeedback["Hide feedback buttons<br/>ConversationBubble.tsx:552-607"]
        ShowFeedback["Show Like/Dislike<br/>Copy/Speak buttons"]
        HideSpinner["Hide loading state"]
        ShowSpinner["Show processing indicator"]
    end
    
    subgraph "Content Processing"
        PreprocessLaTeX["preprocessLaTeX<br/>ConversationBubble.tsx:231-245"]
        ProcessMarkdown["processMarkdownContent<br/>ConversationBubble.tsx:246-275"]
        SegmentContent["Split text/mermaid segments"]
    end
    
    subgraph "Rendering Pipeline"
        ReactMarkdown["ReactMarkdown<br/>with plugins"]
        CodeHighlight["SyntaxHighlighter<br/>ConversationBubble.tsx:447-463"]
        MermaidRender["MermaidRenderer<br/>isLoading=isStreaming"]
        ThoughtComp["Thought component<br/>ConversationBubble.tsx:799-896"]
        ToolCallsComp["ToolCalls component<br/>ConversationBubble.tsx:694-797"]
        SourcesComp["Sources display<br/>ConversationBubble.tsx:286-378"]
    end
    
    CB --> Message
    CB --> IsStreaming
    
    IsStreaming --> CheckStreaming
    CheckStreaming -->|"true"| HideFeedback
    CheckStreaming -->|"false"| ShowFeedback
    CheckStreaming -->|"true"| ShowSpinner
    CheckStreaming -->|"false"| HideSpinner
    
    Message --> PreprocessLaTeX
    PreprocessLaTeX --> ProcessMarkdown
    ProcessMarkdown --> SegmentContent
    
    SegmentContent --> ReactMarkdown
    SegmentContent --> MermaidRender
    
    Thought --> ThoughtComp
    ToolCalls --> ToolCallsComp
    Sources --> SourcesComp
    
    ReactMarkdown --> CodeHighlight
```

**Mermaid Diagram Streaming**

Mermaid diagrams are rendered with special handling during streaming. The `MermaidRenderer` component receives the `isLoading` prop (mapped from `isStreaming`) to prevent premature rendering of incomplete mermaid syntax:

```typescript
// ConversationBubble.tsx:530-533
<MermaidRenderer
  code={segment.content}
  isLoading={isStreaming}
/>
```

This prevents parser errors and visual glitches when mermaid code blocks are partially transmitted.

**Feedback Button Visibility**

Feedback buttons (like, dislike, copy, speak) are conditionally hidden during streaming to prevent users from providing feedback on incomplete responses:

```typescript
// ConversationBubble.tsx:552-607
{!isStreaming && (
  <>
    <CopyButton textToCopy={message} />
    <SpeakButton text={message} />
    {handleFeedback && (
      // Like/Dislike buttons
    )}
  </>
)}
```

Sources: [frontend/src/conversation/ConversationBubble.tsx:45-627](), [frontend/src/components/MermaidRenderer.tsx]()

## Auto-Scrolling and User Interruption

Both the main application and widget implement sophisticated auto-scrolling behavior that respects user agency:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading : User submits question
    Loading --> Streaming : SSE connection established
    
    state Streaming {
        [*] --> AutoScrolling
        AutoScrolling --> UserInterrupted : onWheel/onTouchMove
        UserInterrupted --> AutoScrolling : status becomes idle
        
        state AutoScrolling {
            [*] --> CheckingScroll
            CheckingScroll --> ScrollToBottom : New event arrives
            ScrollToBottom --> CheckingScroll
        }
    }
    
    Streaming --> Idle : End event received
    Streaming --> Failed : Error event
```

**Main Application Implementation**

The `ConversationMessages` component uses a ref-based scroll mechanism with user interruption detection:

```typescript
// ConversationMessages.tsx:61-64
const handleUserScrollInterruption = useCallback(() => {
  if (!userInterruptedScroll && status === 'loading') {
    setUserInterruptedScroll(true);
  }
}, [userInterruptedScroll, status]);
```

Event listeners on the conversation container detect user-initiated scrolling:

```typescript
// ConversationMessages.tsx:194-195
onWheel={handleUserScrollInterruption}
onTouchMove={handleUserScrollInterruption}
```

When streaming completes (`status === 'idle'`), the interruption flag is cleared to resume auto-scrolling on the next message:

```typescript
// ConversationMessages.tsx:107-110
useEffect(() => {
  if (status === 'idle') {
    setUserInterruptedScroll(false);
  }
}, [status]);
```

**Widget Implementation**

The widget uses a similar pattern with an `eventInterrupt` state flag:

```typescript
// DocsGPTWidget.tsx:637-639
const handleUserInterrupt = () => {
  if (!eventInterrupt && status === 'loading') setEventInterrupt(true);
}
```

The `scrollIntoView` function checks this flag before scrolling:

```typescript
// DocsGPTWidget.tsx:641-653
const scrollIntoView = () => {
  if (!conversationRef?.current || eventInterrupt) return;
  // ... scroll logic
  setHasScrolledToLast(true);
};
```

**Scroll-to-Bottom Button**

When the user has scrolled away during streaming, a "scroll to bottom" button appears:

```typescript
// ConversationMessages.tsx:198-213
{queries.length > 0 && !hasScrolledToLast && (
  <button
    onClick={() => {
      setUserInterruptedScroll(false);
      scrollConversationToBottom();
    }}
  >
    <img src={ArrowDown} alt="arrow down" />
  </button>
)}
```

Sources: [frontend/src/conversation/ConversationMessages.tsx:61-122](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:637-669]()

## Widget Streaming Implementation

The embeddable widget implements streaming with a simplified architecture optimized for compact integration:

```mermaid
graph TB
    subgraph "Widget Component"
        WidgetCore["WidgetCore<br/>DocsGPTWidget.tsx:595-934"]
        QueryState["queries: Query[]<br/>status: Status<br/>conversationId: string | null"]
    end
    
    subgraph "Stream Function"
        StreamFn["stream(question)<br/>DocsGPTWidget.tsx:728-776"]
        FetchAPI["fetchAnswerStreaming<br/>from streamingApi.ts"]
    end
    
    subgraph "Event Handling"
        OnEventCB["onEvent callback<br/>DocsGPTWidget.tsx:738-766"]
        ParseData["JSON.parse(event.data)"]
        TypeRouter{"data.type"}
        
        IdCase["'id' → setConversationId"]
        ErrorCase["'error' → set query.error"]
        SourceCase["'source' → set query.sources"]
        AnswerCase["default → append to response"]
        EndCase["'end' → setStatus('idle')"]
    end
    
    subgraph "Direct State Update"
        UpdateQueries["const updatedQueries = [...queries]<br/>updatedQueries[index].property = value<br/>setQueries(updatedQueries)"]
    end
    
    subgraph "Rendering"
        MessageBubble["MessageBubble<br/>styled component"]
        Markdown["Markdown<br/>dangerouslySetInnerHTML"]
        DotAnimation["DotAnimation<br/>loading state"]
        ErrorAlert["ErrorAlert<br/>error display"]
        SourcesComp["SourcesComponent<br/>DocsGPTWidget.tsx:516-541"]
    end
    
    WidgetCore --> StreamFn
    StreamFn --> FetchAPI
    FetchAPI --> OnEventCB
    
    OnEventCB --> ParseData
    ParseData --> TypeRouter
    
    TypeRouter --> IdCase
    TypeRouter --> ErrorCase
    TypeRouter --> SourceCase
    TypeRouter --> AnswerCase
    TypeRouter --> EndCase
    
    IdCase --> UpdateQueries
    ErrorCase --> UpdateQueries
    SourceCase --> UpdateQueries
    AnswerCase --> UpdateQueries
    EndCase --> QueryState
    
    UpdateQueries --> QueryState
    QueryState --> MessageBubble
    MessageBubble --> Markdown
    MessageBubble --> DotAnimation
    MessageBubble --> ErrorAlert
    QueryState --> SourcesComp
```

**Direct State Manipulation**

Unlike the main application which uses Redux, the widget directly manipulates a local `queries` array and calls `setQueries()`:

```typescript
// DocsGPTWidget.tsx:759-763
const result = data.answer ? data.answer : '';
const streamingResponse = queries[queries.length - 1].response ? queries[queries.length - 1].response : '';
const updatedQueries = [...queries];
updatedQueries[updatedQueries.length - 1].response = streamingResponse + result;
setQueries(updatedQueries);
```

This approach is simpler but requires careful array copying to ensure React detects changes.

**Markdown Rendering**

The widget uses `markdown-it` with `DOMPurify` for sanitization, rendering via `dangerouslySetInnerHTML`:

```typescript
// DocsGPTWidget.tsx:849-851
<Markdown
  dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(md.render(query.response)) }}
/>
```

This differs from the main app's `ReactMarkdown` component approach but achieves similar results with a smaller bundle size.

**Sources Display**

The widget implements a collapsible sources list with "Show more" functionality:

```typescript
// DocsGPTWidget.tsx:516-541
const SourcesComponent = ({ sources }) => {
  const [showAll, setShowAll] = React.useState(false);
  const visibleSources = showAll ? sources : sources.slice(0, 3);
  const extraCount = sources.length - 3;
  
  return (
    <SourcesList>
      {visibleSources.map((source, idx) => (
        <SourceLink href={source.source} target="_blank">
          {source.title}
        </SourceLink>
      ))}
      {sources.length > 3 && (
        <ExtraButton onClick={() => setShowAll(!showAll)}>
          {showAll ? "Show less" : `+ ${extraCount} more`}
        </ExtraButton>
      )}
    </SourcesList>
  );
};
```

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:595-934](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:516-541]()

## Abort Controller and Request Cancellation

The streaming system uses `AbortController` to enable request cancellation, preventing memory leaks and stale updates:

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant Redux
    participant AbortController
    participant SSE as SSE Connection
    
    User->>Component: Submit question 1
    Component->>Redux: dispatch(fetchAnswer)
    Redux->>AbortController: Create new controller
    AbortController->>SSE: Open connection
    SSE->>Redux: Event: answer token 1
    SSE->>Redux: Event: answer token 2
    
    User->>Component: Submit question 2 (before Q1 finishes)
    Component->>Redux: dispatch(fetchAnswer)
    Redux->>AbortController: Check existing controller
    AbortController->>AbortController: Call abort()
    AbortController->>SSE: Close connection
    
    Redux->>AbortController: Create new controller
    AbortController->>SSE: Open new connection
    SSE->>Redux: Event: answer token 1
```

**Implementation in conversationSlice**

A module-level variable stores the current abort controller:

```typescript
// conversationSlice.ts:25
let abortController: AbortController | null = null;
```

Each time `fetchAnswer` is invoked, any existing controller is aborted before creating a new one:

```typescript
// conversationSlice.ts:37-39
if (abortController) abortController.abort();
abortController = new AbortController();
const { signal } = abortController;
```

The signal is passed to the fetch handler, which propagates it to the underlying fetch call. When aborted, the fetch throws an error that is caught and handled gracefully:

```typescript
// conversationSlice.ts:367-371
.addCase(fetchAnswer.rejected, (state, action) => {
  if (action.meta.aborted) {
    state.status = 'idle';
    return state;
  }
  // ... error handling
```

**Widget Abort Implementation**

The widget maintains a similar pattern with a ref-based controller:

```typescript
// SearchBar.tsx:365,418-419
const abortControllerRef = React.useRef<AbortController | null>(null);

if (abortControllerRef.current) {
  abortControllerRef.current.abort();
}
const abortController = new AbortController();
abortControllerRef.current = abortController;
```

Sources: [frontend/src/conversation/conversationSlice.ts:25-39](), [frontend/src/conversation/conversationSlice.ts:367-375](), [extensions/react-widget/src/components/SearchBar.tsx:365-430]()

## Error Handling and Retry Logic

The streaming system implements comprehensive error handling with retry capabilities:

```mermaid
graph TB
    subgraph "Error Detection"
        NetworkErr["Network error<br/>fetch rejection"]
        SSEErr["SSE error event<br/>type: 'error'"]
        AbortErr["Abort error<br/>action.meta.aborted"]
    end
    
    subgraph "Error State Updates"
        RaiseError["raiseError action<br/>conversationSlice.ts:341-353"]
        SetError["queries[index].error = message"]
        SetStatusFailed["status = 'failed'"]
    end
    
    subgraph "UI Error Display"
        ErrorBubble["ConversationBubble<br/>type='ERROR'"]
        ErrorAlert["Error message display<br/>ConversationBubble.tsx:404-407"]
        RetryButton["Retry button<br/>ConversationMessages.tsx:162-177"]
    end
    
    subgraph "Retry Flow"
        ClickRetry["User clicks retry"]
        HandleQuestion["handleQuestion({<br/>  question: queries[index].prompt,<br/>  isRetry: true,<br/>  indx: index<br/>})"]
        ResendQuery["resendQuery action<br/>removes subsequent queries"]
        FetchAgain["fetchAnswer dispatched<br/>with same question"]
    end
    
    NetworkErr --> SetError
    SSEErr --> RaiseError
    AbortErr --> SetStatusFailed
    
    RaiseError --> SetError
    SetError --> ErrorBubble
    
    ErrorBubble --> ErrorAlert
    ErrorAlert --> RetryButton
    
    RetryButton --> ClickRetry
    ClickRetry --> HandleQuestion
    HandleQuestion --> ResendQuery
    ResendQuery --> FetchAgain
```

**Error Event Processing**

When the backend sends an error event, the `raiseError` action updates the query with an error message:

```typescript
// conversationSlice.ts:341-353
raiseError(
  state,
  action: PayloadAction<{
    conversationId: string | null;
    index: number;
    message: string;
  }>,
) {
  const { conversationId, index, message } = action.payload;
  if (state.conversationId !== conversationId) return;
  
  state.queries[index].error = message;
}
```

**Error Bubble Rendering**

The `ConversationBubble` component displays errors with a distinctive style and retry button:

```typescript
// ConversationBubble.tsx:404-407
className={`fade-in-bubble bg-gray-1000 dark:bg-gun-metal ...
  ${type === 'ERROR'
    ? 'text-red-3000 dark:border-red-2000 ... border bg-[#FFE7E7]'
    : 'flex-col rounded-3xl'
  }`}
```

**Retry Logic**

The retry button invokes `handleQuestion` with the original prompt and index, which dispatches `resendQuery` to truncate the conversation at that point, then dispatches `fetchAnswer` to reattempt the request:

```typescript
// ConversationMessages.tsx:166-172
onClick={() => {
  const questionToRetry = queries[index].prompt;
  handleQuestion({
    question: questionToRetry,
    isRetry: true,
    indx: index,
  });
}}
```

**Widget Error Display**

The widget shows errors in an `ErrorAlert` component with network error details:

```typescript
// DocsGPTWidget.tsx:888-895
{query.error ? <ErrorAlert>
  <ExclamationTriangleIcon width={22} height={22} color='#b91c1c' />
  <div>
    <h5 style={{ margin: 2 }}>Network Error</h5>
    <span style={{ margin: 2, fontSize: '13px' }}>{query.error}</span>
  </div>
</ErrorAlert>
```

Sources: [frontend/src/conversation/conversationSlice.ts:341-353](), [frontend/src/conversation/ConversationBubble.tsx:404-407](), [frontend/src/conversation/ConversationMessages.tsx:161-189](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:888-895]()

## Performance Considerations

**Incremental Rendering Optimization**

The streaming architecture is designed to minimize re-renders. The `updateStreamingQuery` reducer only modifies the specific query at the target index, and React's reconciliation detects the minimal change:

```typescript
// conversationSlice.ts:261-264
if (query.response != undefined) {
  state.queries[index].response =
    (state.queries[index].response || '') + query.response;
}
```

**useCallback for Event Handlers**

Event handlers are memoized with `useCallback` to prevent unnecessary re-creation on every render:

```typescript
// ConversationMessages.tsx:61-65
const handleUserScrollInterruption = useCallback(() => {
  if (!userInterruptedScroll && status === 'loading') {
    setUserInterruptedScroll(true);
  }
}, [userInterruptedScroll, status]);
```

**Smooth vs. Instant Scrolling**

The scroll behavior adapts based on whether content is actively streaming:

```typescript
// ConversationMessages.tsx:73-81
if (status === 'idle' || !queries[queries.length - 1]?.response) {
  conversationRef.current.scrollTo({
    behavior: 'smooth',
    top: conversationRef.current.scrollHeight,
  });
} else {
  conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
}
```

When streaming (`status === 'loading'`), instant scrolling prevents animation lag. When idle, smooth scrolling provides better UX.

Sources: [frontend/src/conversation/conversationSlice.ts:248-273](), [frontend/src/conversation/ConversationMessages.tsx:61-83]()

---

# Page: Extensions and Integrations

# Extensions and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)
- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)

</details>



This page provides a comprehensive overview of the ways you can extend and integrate with DocsGPT. We will explore the available extensions like the React Widget and Discord Bot, as well as integration methods through API keys and webhooks. This documentation is intended for developers who want to incorporate DocsGPT's document Q&A capabilities into their own applications or platforms.

## Integration Architecture Overview

Below is a high-level diagram showing how external systems can interact with DocsGPT through various integration points:

```mermaid
graph TD
    subgraph "External Systems"
        WEB["External Websites"]
        DC["Discord Server"]
        CUSTOM["Custom Applications"]
        TOOLS["External Tool APIs"]
    end
    
    subgraph "Integration Layer"
        WIDGET["React Widget"]
        DISCORD["Discord Bot"]
        API_KEYS["API Keys"]
        SEARCH["SearchBar Component"]
    end
    
    subgraph "DocsGPT Core"
        API["DocsGPT API Server"]
        DB[(MongoDB)]
        VEC[(Vector Stores)]
        LLM["LLM Provider"]
    end
    
    WEB <--> WIDGET
    DC <--> DISCORD
    CUSTOM <--> API_KEYS
    
    WIDGET <--> API
    DISCORD <--> API
    API_KEYS <--> API
    SEARCH <--> API
    
    API <--> DB
    API <--> VEC
    API <--> LLM
    API <--> TOOLS
```

Sources:
- extensions/react-widget/src/components/DocsGPTWidget.tsx
- extensions/discord/bot.py
- frontend/src/modals/CreateAPIKeyModal.tsx

## 5.1 React Widget

The React Widget is a customizable chat component that can be embedded in any website to provide DocsGPT's question-answering capabilities directly to users.

### Installation

The widget can be installed from npm:

```bash
npm install docsgpt
# or
yarn add docsgpt
```

### Component Structure

```mermaid
classDiagram
    class DocsGPTWidget {
        +render()
    }
    
    class WidgetCore {
        -conversations: Query[]
        -status: Status
        -handleFeedback()
        -stream()
        -scrollIntoView()
    }
    
    class SearchBar {
        -results: Result[]
        -loading: boolean
        -handleSearch()
        -openWidget()
    }
    
    DocsGPTWidget --> WidgetCore: uses
    SearchBar --> WidgetCore: opens
```

### Basic Usage

```javascript
import { DocsGPTWidget } from 'docsgpt';

function MyApp() {
  return (
    <div>
      <DocsGPTWidget 
        apiHost="https://gptcloud.arc53.com"
        apiKey="your-api-key"
        theme="light"
        size="medium"
      />
    </div>
  );
}
```

### Configuration Options

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiHost` | string | "https://gptcloud.arc53.com" | API endpoint for DocsGPT |
| `apiKey` | string | - | API key for authentication |
| `avatar` | string | - | URL for the avatar image |
| `title` | string | "Get AI assistance" | Widget title |
| `description` | string | "DocsGPT's AI Chatbot is here to help" | Widget description |
| `size` | string or object | "small" | Widget size ("small", "medium", "large" or custom) |
| `theme` | string | "dark" | Widget theme ("light" or "dark") |
| `collectFeedback` | boolean | true | Enable feedback collection |
| `showSources` | boolean | true | Show source documents |
| `defaultOpen` | boolean | false | Open widget by default |

### SearchBar Component

The widget package also includes a SearchBar component for quick document search functionality:

```javascript
import { SearchBar } from 'docsgpt';

function MySearchComponent() {
  return (
    <SearchBar 
      apiHost="https://gptcloud.arc53.com"
      apiKey="your-api-key"
      theme="dark"
      placeholder="Search documentation..."
      width="300px"
    />
  );
}
```

Sources:
- extensions/react-widget/src/components/DocsGPTWidget.tsx
- extensions/react-widget/src/components/SearchBar.tsx
- extensions/react-widget/src/types/index.ts
- extensions/react-widget/package.json

## 5.2 Discord Bot

The Discord Bot integration allows users to interact with DocsGPT directly through Discord channels, making documentation accessible within team communication platforms.

### Bot Architecture

```mermaid
sequenceDiagram
    participant User as "Discord User"
    participant Bot as "DocsGPT Discord Bot"
    participant API as "DocsGPT API"
    participant DB as "Vector Store"
    
    User->>Bot: "!start" or "@mention query"
    Bot->>API: generate_answer(question, history, conversation_id)
    API->>DB: Query relevant documents
    DB->>API: Return document chunks
    API->>Bot: JSON response with answer
    Bot->>User: Display formatted answer
```

### Setup and Configuration

The Discord bot requires the following environment variables:

```
DISCORD_TOKEN=your_discord_bot_token
API_BASE=https://gptcloud.arc53.com  # or your custom DocsGPT instance
API_KEY=your_docsgpt_api_key
```

### Commands and Usage

The bot supports the following commands:

- `!start` - Begin a new conversation
- `!custom_help` - Display help information
- Direct message or mention with query - Ask a question

### Conversation Management

The bot maintains conversation history per user to provide context-aware answers:

```python
# Conversation history is stored in a dictionary by user ID
conversation_histories = {}

# When a user sends a message
user_id = message.author.id
if user_id not in conversation_histories:
    conversation_histories[user_id] = {
        "history": [],
        "conversation_id": None
    }

# Update conversation with new message
conversation = conversation_histories[user_id]
conversation["history"].append({"prompt": content})
```

The bot also handles message chunking for large responses, as Discord has a 2000 character limit per message.

Sources:
- extensions/discord/bot.py

## 5.3 API Keys and Integration

DocsGPT provides an API service that allows developers to integrate its document retrieval and question-answering capabilities into their own applications.

### API Key Management

API keys can be created and managed through the DocsGPT web interface:

```mermaid
graph TD
    A["Settings Panel"] --> B["API Keys Tab"]
    B --> C["Create New API Key"]
    C --> D["Configure Key Parameters"]
    D --> E["Save API Key"]
    E --> F["Copy and Store API Key"]
```

When creating an API key, you can specify:

1. A name for the API key
2. The knowledge source/document to query
3. The prompt template to use
4. The number of document chunks to retrieve per query

### Integration Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "DocsGPT API"
    participant VectorDB as "Vector Database"
    participant LLM as "LLM Provider"
    
    Client->>API: POST /api/answer with API key
    API->>VectorDB: Retrieve relevant chunks
    VectorDB->>API: Return document chunks
    API->>LLM: Generate answer with context
    LLM->>API: Return generated answer
    API->>Client: JSON response or stream
```

### API Endpoints

The main endpoint for question answering is:

`POST /api/answer`

Request format:
```json
{
  "question": "How do I integrate the React widget?",
  "api_key": "your-api-key",
  "history": [{"prompt": "previous question", "response": "previous answer"}],
  "conversation_id": "optional-conversation-id"
}
```

Response format:
```json
{
  "answer": "The detailed answer to your question...",
  "conversation_id": "conversation-id",
  "sources": [{"title": "Source title", "text": "Source text", "source": "Source URL"}]
}
```

### Streaming API

DocsGPT supports streaming responses for a better user experience. The client can receive partial responses as they're generated:

```javascript
// Example of using streaming API from the widget component
async function fetchAnswerStreaming(params) {
  const { question, apiKey, apiHost, history, conversationId, onEvent } = params;
  
  const response = await fetch(`${apiHost}/api/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      api_key: apiKey,
      history,
      conversation_id: conversationId
    })
  });
  
  // Handle server-sent events
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value);
    onEvent(new MessageEvent('message', { data: chunk }));
  }
}
```

Sources:
- frontend/src/modals/CreateAPIKeyModal.tsx
- frontend/src/modals/SaveAPIKeyModal.tsx
- extensions/react-widget/src/components/DocsGPTWidget.tsx

## Tools System

DocsGPT includes a tools system that allows it to connect with external services and APIs, extending its capabilities beyond the knowledge base.

### Tools Architecture

```mermaid
graph TD
    subgraph "DocsGPT Settings"
        TM["Tools Management"]
        TC["Tool Configuration"]
    end
    
    subgraph "Tool System"
        AT["Available Tools"]
        UT["User Tools"]
        ACTION["Tool Actions"]
    end
    
    subgraph "External Services"
        EXT_API["External APIs"]
    end
    
    TM --> AT
    AT --> TC
    TC --> UT
    UT --> ACTION
    ACTION --> EXT_API
```

### Adding Tools

Tools can be added through the Settings > Tools interface:

1. Navigate to the Tools section
2. Click "Add Tool"
3. Select a tool from the available options
4. Configure authentication (API keys)
5. Configure actions and parameters
6. Enable/disable the tool

### Tool Configuration

Each tool can have:
- Authentication configuration (API keys, tokens)
- Specific actions that can be triggered
- Parameters for each action
- Status (enabled/disabled)

```javascript
// Example of a tool configuration
{
  name: "api_tool",
  displayName: "API Tool",
  description: "Connect to external API endpoints",
  config: { token: "api_key_here" },
  actions: [
    {
      name: "get_weather",
      description: "Get weather information",
      active: true,
      parameters: {
        properties: {
          location: {
            type: "string",
            description: "City name",
            filled_by_llm: true
          }
        }
      }
    }
  ],
  status: true
}
```

Sources:
- frontend/src/settings/Tools.tsx
- frontend/src/modals/AddToolModal.tsx
- frontend/src/modals/ConfigToolModal.tsx
- frontend/src/settings/ToolConfig.tsx

## LLM Provider Integration

DocsGPT supports multiple Large Language Model (LLM) providers, allowing you to choose the best model for your use case.

### Supported Providers

```mermaid
graph TD
    subgraph "LLM Abstraction Layer"
        BL["BaseLLM Abstract Class"]
    end
    
    subgraph "LLM Implementations"
        OPENAI["OpenAILLM"]
        GOOGLE["GoogleLLM"]
        ANTHROPIC["AnthropicLLM"]
        HUGGINGFACE["HuggingFaceLLM"]
        LLAMACPP["LlamaCpp"]
        AZURE["AzureOpenAILLM"]
        GROQ["GroqLLM"]
        NOVITA["NovitaLLM"]
    end
    
    BL --> OPENAI
    BL --> GOOGLE
    BL --> ANTHROPIC
    BL --> HUGGINGFACE
    BL --> LLAMACPP
    BL --> AZURE
    BL --> GROQ
    BL --> NOVITA
```

### Configuration

The setup script (`setup.sh`) provides an interactive way to configure the LLM provider:

```bash
./setup.sh
```

The script offers four main options:
1. Use DocsGPT Public API Endpoint
2. Serve Local (with Ollama)
3. Connect Local Inference Engine
4. Connect Cloud API Provider

For example, to configure Novita as the LLM provider:

```bash
# Environment variables set in .env
API_KEY=your_novita_api_key
LLM_NAME=novita
MODEL_NAME=deepseek/deepseek-r1
VITE_API_STREAMING=true
```

### LLM Implementation Example

Here's how the Novita provider is implemented:

```python
class NovitaLLM(BaseLLM):
    def __init__(self, api_key=None, user_api_key=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.client = OpenAI(api_key=api_key, base_url="https://api.novita.ai/v3/openai")
        self.api_key = api_key
        self.user_api_key = user_api_key

    def _raw_gen(self, baseself, model, messages, stream=False, tools=None, **kwargs):
        if tools:
            response = self.client.chat.completions.create(
                model=model, messages=messages, stream=stream, tools=tools, **kwargs
            )
            return response.choices[0]
        else:
            response = self.client.chat.completions.create(
                model=model, messages=messages, stream=stream, **kwargs
            )
            return response.choices[0].message.content
```

Sources:
- setup.sh
- application/llm/novita.py

## Publishing Extensions

For developers maintaining or extending the React widget, DocsGPT provides a publishing script to release new versions:

```bash
./publish.sh [version-type]
```

Where `version-type` can be:
- `patch` - for minor bug fixes (default)
- `minor` - for new features
- `major` - for breaking changes
- Specific version number (e.g., `0.6.0`)

The script handles publishing both the HTML bundle and React component library.

Sources:
- extensions/react-widget/publish.sh

## Conclusion

DocsGPT offers multiple integration options that make it adaptable to various use cases and platforms. Whether you need to embed a Q&A widget on your website, create a Discord bot for your team, or build a custom application using the API, DocsGPT provides the necessary tools and interfaces to make integration seamless.

For implementation details, refer to the specific component documentation and code examples provided in this guide.

---

# Page: React Widget

# React Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)
- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)

</details>



The React Widget is an embeddable component distributed via npm that provides DocsGPT chat functionality. It consists of React components that connect to the DocsGPT backend API via HTTP streaming.

## Package Distribution

The widget is published to npm under two package names with different build targets:

| Package Name | Build Target | Purpose |
|--------------|--------------|---------|
| `docsgpt` | HTML/Browser | Standalone script for non-React applications [extensions/react-widget/package.json:2]() |
| `docsgpt-react` | React Library | React component library for React applications [extensions/react-widget/publish.sh:70]() |

Both packages are built from the same source code in [extensions/react-widget/]() using Parcel bundler. The `publish.sh` script handles building and publishing both variants sequentially [extensions/react-widget/publish.sh:66-70]().

The main package exports `DocsGPTWidget`, `WidgetCore`, and `SearchBar` components [extensions/react-widget/src/components/DocsGPTWidget.tsx:554]().

Sources: [extensions/react-widget/publish.sh:66-70](), [extensions/react-widget/package.json:2-3](), [extensions/react-widget/package.json:7-9]()

## Component Architecture

**Component Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Exported Components"
        DocsGPTWidget["DocsGPTWidget<br/>(lines 554-593)"]
        WidgetCore["WidgetCore<br/>(lines 595-934)"]
        SearchBar["SearchBar<br/>(SearchBar.tsx:349-586)"]
    end
    
    subgraph "Styled Components"
        FloatingButton["FloatingButton<br/>(lines 197-222)"]
        WidgetContainer["WidgetContainer<br/>(lines 144-163)"]
        StyledContainer["StyledContainer<br/>(lines 165-195)"]
        Conversation["Conversation<br/>(lines 271-278)"]
        MessageBubble["MessageBubble<br/>(lines 287-297)"]
        PromptContainer["PromptContainer<br/>(lines 390-395)"]
    end
    
    subgraph "API Functions"
        fetchAnswerStreaming["fetchAnswerStreaming()<br/>(streamingApi.ts)"]
        sendFeedback["sendFeedback()<br/>(streamingApi.ts)"]
        getSearchResults["getSearchResults()<br/>(searchAPI.ts)"]
    end
    
    DocsGPTWidget --> FloatingButton
    DocsGPTWidget --> WidgetCore
    WidgetCore --> StyledContainer
    StyledContainer --> Conversation
    StyledContainer --> PromptContainer
    Conversation --> MessageBubble
    SearchBar --> getSearchResults
    
    WidgetCore --> fetchAnswerStreaming
    WidgetCore --> sendFeedback
```

**Component State and Props**

```mermaid
classDiagram
    class DocsGPTWidget {
        +WidgetProps props
        +boolean open
        +boolean isAnimatingButton
        +boolean isFloatingButtonVisible
        +handleClose()
        +handleOpen()
    }
    
    class WidgetCore {
        +WidgetCoreProps props
        +Query[] queries
        +string prompt
        +Status status
        +string conversationId
        +boolean eventInterrupt
        +boolean hasScrolledToLast
        +stream(question)
        +handleSubmit(e)
        +handleFeedback(feedback, index)
        +scrollIntoView()
    }
    
    class SearchBar {
        +SearchBarProps props
        +string input
        +boolean loading
        +Result[] results
        +boolean isWidgetOpen
        +boolean isResultVisible
        +handleKeyDown(event)
        +openWidget()
    }
    
    class WidgetProps {
        +string apiHost
        +string apiKey
        +string avatar
        +string title
        +string description
        +string heroTitle
        +string heroDescription
        +string theme
        +string size
        +boolean showSources
        +boolean collectFeedback
        +boolean defaultOpen
    }
    
    class Query {
        +string prompt
        +string response
        +FEEDBACK feedback
        +string error
        +Source[] sources
    }
    
    DocsGPTWidget --> WidgetCore
    WidgetCore ..> Query
    DocsGPTWidget ..> WidgetProps
```

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:554-593](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:595-934](), [extensions/react-widget/src/components/SearchBar.tsx:349-586](), [extensions/react-widget/src/types/index.ts:1-64]()

## Core Components

### DocsGPTWidget

Entry point component that renders a floating button and conditionally mounts `WidgetCore` [extensions/react-widget/src/components/DocsGPTWidget.tsx:554-593]().

**State Management:**
- `open`: Controls widget visibility (line 564)
- `isAnimatingButton`: Triggers button scale animation (line 565)
- `isFloatingButtonVisible`: Controls button display (line 566)

**Render Logic:**
- Renders `FloatingButton` when `!isFloatingButtonVisible` (lines 586-589)
- Renders `WidgetCore` with `isOpen={open}` prop (line 590)
- Passes through all `WidgetProps` to `WidgetCore` (line 590)

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:554-593]()

### WidgetCore

Core chat interface component that handles conversation state and API communication [extensions/react-widget/src/components/DocsGPTWidget.tsx:595-934]().

**State Variables:**
- `queries`: Array of `Query` objects containing prompt/response pairs (line 614)
- `prompt`: Current user input text (line 611)
- `status`: Loading state (`'idle' | 'loading' | 'failed'`) (line 613)
- `conversationId`: Persistent conversation ID from API (line 615)
- `eventInterrupt`: Stops auto-scroll when user manually scrolls (line 616)

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `stream(question)` | Lines 728-776 | Calls `fetchAnswerStreaming()` and processes SSE events |
| `handleSubmit(e)` | Lines 778-781 | Form submission handler that calls `appendQuery()` |
| `handleFeedback(feedback, index)` | Lines 671-726 | Sends feedback via `sendFeedback()` API |
| `scrollIntoView()` | Lines 641-653 | Auto-scrolls conversation to latest message |

**Event Processing:**
The `stream()` function handles Server-Sent Events from the API:
- `type: 'id'`: Sets `conversationId` (lines 744-746)
- `type: 'error'`: Updates query with error message (lines 747-751)
- `type: 'source'`: Appends sources to query (lines 753-757)
- `type: 'end'`: Sets status to idle (lines 741-743)
- Default: Appends answer text incrementally (lines 759-764)

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:595-934]()

### SearchBar

Alternative interface component that provides debounced search with instant results [extensions/react-widget/src/components/SearchBar.tsx:349-586]().

**Debounce Logic:**
- Uses `debounceTimeout` ref to delay API calls by 500ms (lines 411-426)
- Uses `abortControllerRef` to cancel in-flight requests (lines 415-419)
- Calls `getSearchResults()` from `searchAPI.ts` (line 422)

**Keyboard Shortcuts:**
- `Ctrl+K` (Windows/Linux) or `⌘+K` (Mac): Opens search overlay (lines 383-389)
- `Escape`: Closes search overlay (lines 390-392)
- `Enter`: Opens widget with current input (lines 435-438)

**Integration with DocsGPTWidget:**
The `openWidget()` function sets `isWidgetOpen={true}` and passes `input` as `prefilledQuery` to `WidgetCore` (lines 441-444).

Sources: [extensions/react-widget/src/components/SearchBar.tsx:349-586]()

## Configuration Props

**WidgetProps Interface Definition**

The `WidgetProps` interface defines all configurable properties [extensions/react-widget/src/types/index.ts:19-42]():

| Prop | Type | Default Value | Source Line |
|------|------|---------------|-------------|
| `apiHost` | `string` | `"https://gptcloud.arc53.com"` | 596 |
| `apiKey` | `string` | `"82962c9a-aa77-4152-94e5-a4f84fd44c6a"` | 597 |
| `avatar` | `string` | `"https://d3dg1063dc54p9.cloudfront.net/cute-docsgpt.png"` | 598 |
| `title` | `string` | `"Get AI assistance"` | 599 |
| `description` | `string` | `"DocsGPT's AI Chatbot is here to help"` | 600 |
| `heroTitle` | `string` | `"Welcome to DocsGPT !"` | 601 |
| `heroDescription` | `string` | `"This chatbot is built with DocsGPT..."` | 602 |
| `size` | `'small' \| 'medium' \| 'large' \| {custom: {...}}` | `"small"` | 603 |
| `theme` | `'light' \| 'dark'` | `"dark"` | 604 |
| `collectFeedback` | `boolean` | `true` | 605 |
| `showSources` | `boolean` | `true` | 607 |
| `defaultOpen` | `boolean` | `false` | 560 |
| `buttonIcon` | `string` | `"https://d3dg1063dc54p9.cloudfront.net/widget/chat.svg"` | 557 |
| `buttonText` | `string` | `"Ask a question"` | 558 |
| `buttonBg` | `string` | `"linear-gradient(to bottom right, #5AF0EC, #E80D9D)"` | 559 |

**Size Configuration**

The `sizesConfig` object defines preset dimensions [extensions/react-widget/src/components/DocsGPTWidget.tsx:40-51]():

```typescript
sizesConfig = {
  small: { width: '320px', height: '400px' },
  medium: { width: '400px', height: '80vh' },
  large: { width: '666px', height: '75vh' },
  getCustom: (custom) => ({
    width: custom.width,
    height: custom.height,
    maxWidth: custom.maxWidth || '968px',
    maxHeight: custom.maxHeight || '70vh'
  })
}
```

The `dimensions` are computed at line 796-799 and passed to `ThemeProvider` at line 802.

**WidgetCoreProps Extension**

`WidgetCoreProps` extends `WidgetProps` with additional internal props [extensions/react-widget/src/types/index.ts:43-48]():
- `isOpen`: Boolean controlling widget visibility
- `handleClose`: Callback function to close widget
- `prefilledQuery`: Initial text for the input field (used when SearchBar opens widget)

Sources: [extensions/react-widget/src/types/index.ts:19-48](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:40-51](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:595-610]()

## Integration Methods

### React Applications

Import and render `DocsGPTWidget` component directly [docs/pages/_app.mdx:1-10]():

```jsx
import { DocsGPTWidget } from 'docsgpt-react';

function App() {
  return (
    <>
      {/* App content */}
      <DocsGPTWidget 
        apiKey="your-api-key"
        apiHost="https://gptcloud.arc53.com"
        theme="dark"
        size="medium"
        showSources={true}
      />
    </>
  );
}
```

### Next.js / Nextra Documentation Sites

The widget integrates with Nextra by rendering in `_app.js` [docs/pages/_app.mdx:1-10]():

```jsx
import { DocsGPTWidget } from "docsgpt-react";

export default function MyApp({ Component, pageProps }) {
  return (
    <>
      <Component {...pageProps} />
      <DocsGPTWidget 
        showSources={true} 
        apiKey="5d8270cb-735f-484e-9dc9-5b407f24e652" 
        theme="dark" 
        size="medium" 
      />
    </>
  )
}
```

This configuration is live on the DocsGPT documentation site [docs/theme.config.jsx:1-160]().

### HTML/Vanilla JavaScript

For non-React applications, use the `docsgpt` package via CDN:

```html
<script src="https://unpkg.com/docsgpt/dist/legacy/main.js" type="module"></script>
<div id="docsgpt-widget"></div>
<script type="module">
  renderDocsGPTWidget('docsgpt-widget', {
    apiHost: 'https://gptcloud.arc53.com',
    apiKey: 'your-api-key',
    theme: 'dark'
  });
</script>
```

The `renderDocsGPTWidget` function is exported by the browser build target [extensions/react-widget/package.json:14-24]().

Sources: [docs/pages/_app.mdx:1-10](), [docs/theme.config.jsx:1-160](), [extensions/react-widget/package.json:14-24]()

## Request/Response Flow

**Streaming Answer Request Sequence**

```mermaid
sequenceDiagram
    participant User
    participant WidgetCore
    participant fetchAnswerStreaming
    participant API["DocsGPT API<br/>/api/answer"]
    
    User->>WidgetCore: handleSubmit(e)
    WidgetCore->>WidgetCore: appendQuery(prompt)
    WidgetCore->>WidgetCore: queries.push({prompt})
    WidgetCore->>WidgetCore: stream(question)
    WidgetCore->>WidgetCore: setStatus('loading')
    WidgetCore->>fetchAnswerStreaming: fetchAnswerStreaming({question, apiKey, history, conversationId})
    fetchAnswerStreaming->>API: POST with EventSource
    
    loop SSE Events
        API-->>fetchAnswerStreaming: event: {type, data}
        fetchAnswerStreaming->>WidgetCore: onEvent(event)
        
        alt type === 'id'
            WidgetCore->>WidgetCore: setConversationId(data.id)
        else type === 'error'
            WidgetCore->>WidgetCore: queries[n].error = data.error
        else type === 'source'
            WidgetCore->>WidgetCore: queries[n].sources = data.source
        else type === 'answer'
            WidgetCore->>WidgetCore: queries[n].response += data.answer
        else type === 'end'
            WidgetCore->>WidgetCore: setStatus('idle')
        end
        
        WidgetCore->>WidgetCore: setQueries([...queries])
    end
```

**Function Call Chain:**

1. User types in `StyledInput` and presses Enter
2. `handleSubmit()` prevents default and calls `appendQuery(prompt)` [lines 778-781]()
3. `appendQuery()` pushes query object and calls `stream(userQuery)` [lines 783-791]()
4. `stream()` calls `fetchAnswerStreaming()` with config object [lines 731-767]()
5. `fetchAnswerStreaming()` creates EventSource connection and invokes `onEvent` callback for each SSE message
6. `onEvent` parses `event.data` JSON and updates `queries` array based on `data.type` [lines 738-765]()

**Feedback Request Sequence**

```mermaid
sequenceDiagram
    participant User
    participant WidgetCore
    participant sendFeedback
    participant API["DocsGPT API<br/>/api/feedback"]
    
    User->>WidgetCore: Click Like/Dislike button
    WidgetCore->>WidgetCore: handleFeedback(feedback, index)
    
    alt Same feedback clicked
        WidgetCore->>sendFeedback: sendFeedback({feedback: null})
        sendFeedback->>API: POST /api/feedback
        API-->>sendFeedback: {status: 200}
        sendFeedback-->>WidgetCore: response
        WidgetCore->>WidgetCore: delete queries[index].feedback
    else New feedback
        WidgetCore->>sendFeedback: sendFeedback({feedback: 'LIKE'|'DISLIKE'})
        sendFeedback->>API: POST /api/feedback
        API-->>sendFeedback: {status: 200}
        sendFeedback-->>WidgetCore: response
        WidgetCore->>WidgetCore: queries[index].feedback = feedback
    end
    
    WidgetCore->>WidgetCore: setQueries([...queries])
```

**Feedback Toggle Logic:**

The `handleFeedback()` function implements toggle behavior [lines 671-726]():
- If `query.feedback === feedback`, send `feedback: null` to remove the feedback (lines 679-701)
- Otherwise, send the new feedback value (lines 703-725)
- Updates local state only after successful API response (lines 690-695, 714-721)

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:728-776](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:671-726](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:778-791]()

## Theming System

The widget uses `styled-components` v6 [extensions/react-widget/package.json:60]() with a `ThemeProvider` wrapper [extensions/react-widget/src/components/DocsGPTWidget.tsx:802-932]().

**Theme Object Structure**

The `themes` constant defines two color schemes [extensions/react-widget/src/components/DocsGPTWidget.tsx:13-38]():

```typescript
themes = {
  dark: {
    bg: '#222327',
    text: '#fff',
    primary: { text: "#FAFAFA", bg: '#222327' },
    secondary: { text: "#A1A1AA", bg: "#38383b" }
  },
  light: {
    bg: '#fff',
    text: '#000',
    primary: { text: "#222327", bg: "#fff" },
    secondary: { text: "#A1A1AA", bg: "#F6F6F6" }
  }
}
```

The selected theme is merged with `dimensions` and passed to `ThemeProvider`:

```typescript
<ThemeProvider theme={{ ...themes[theme], dimensions }}>
```

This occurs at line 802. The `theme` prop defaults to `"dark"` (line 604).

**Styled Component Usage**

Theme values are accessed via `props.theme` in styled components:

| Component | Theme Property Usage | Line |
|-----------|---------------------|------|
| `StyledContainer` | `background-color: ${props => props.theme.primary.bg}` | 176 |
| `Title` | `color: ${props => props.theme.primary.text}` | 260 |
| `Description` | `color: ${props => props.theme.secondary.text}` | 266 |
| `Message` | `background: ${props => props.type === 'QUESTION' ? 'linear-gradient(...)' : props.theme.secondary.bg}` | 299-301 |
| `Conversation` | `scrollbar-color: ${props => props.theme.secondary.bg} transparent` | 277 |

**CSS Isolation**

All styled components use `all: initial` to reset inherited styles:
- `WidgetContainer`: line 145
- `StyledContainer`: line 166

This prevents CSS conflicts with the host application.

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:13-38](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:802](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:145](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:166]()

## Package Distribution

The React Widget is distributed through npm as both a standalone HTML bundle (`docsgpt`) and a React component library (`docsgpt-react`). This allows for flexible integration options depending on the target application's technology stack.

The package is built using Parcel and includes TypeScript type definitions for improved developer experience.

Sources: [extensions/react-widget/package.json:2-97](), [extensions/react-widget/publish.sh:1-91]()

## Conclusion

The DocsGPT React Widget provides a powerful yet simple way to integrate DocsGPT's AI capabilities into web applications. With extensive customization options and a user-friendly interface, it allows developers to quickly add AI-powered documentation assistance to their websites.

For information about the Discord Bot integration, see section [5.2](#5.2).
For details on API Keys and integration methods, see section [5.3](#5.3).

---

# Page: HTML Widget

# HTML Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)

</details>



The HTML Widget is a standalone JavaScript bundle that enables embedding DocsGPT's chat interface into any website using a simple script tag. This document covers the standalone `docsgpt` npm package, which provides a pre-built JavaScript bundle for non-React applications.

For integrating DocsGPT into React applications as a component, see [React Widget](#5.1). For the SearchBar widget variant, see [SearchBar Widget](#5.3).

## Purpose and Scope

The HTML Widget provides a zero-dependency chat interface that can be embedded into any HTML page without requiring React or other frontend frameworks. It is built from the same `DocsGPTWidget` and `WidgetCore` components as the React widget but bundled into a standalone script that can be loaded via CDN or self-hosted.

The widget supports:
- Streaming AI responses with source citations
- Light and dark themes
- Customizable sizing (small, medium, large, custom)
- Feedback collection
- File attachment support
- Markdown rendering with code highlighting

## Package Structure

The HTML Widget is distributed as the `docsgpt` npm package, while the React component library is distributed as `docsgpt-react`. Both are built from the same source code in the `extensions/react-widget/` directory.

**Package Outputs**

The package configuration defines multiple output formats:

```
extensions/react-widget/package.json:
- "main": "dist/main.js"        # CommonJS bundle
- "module": "dist/module.js"    # ES Module bundle
- "types": "dist/types.d.ts"    # TypeScript definitions
- "source": "./src/index.html"  # Source entry point for HTML widget
```

**Build Targets**

Two browser compatibility targets are configured for the HTML widget:

| Target | Browser Support | Purpose |
|--------|----------------|---------|
| `modern` | Chrome 80+ | Optimized bundle for modern browsers |
| `legacy` | `> 0.5%, last 2 versions, not dead` | Transpiled bundle for wider compatibility |

Sources: [extensions/react-widget/package.json:1-98]()

## Build Process

### Dual Package Publishing

The publishing workflow creates two separate npm packages from the same source code:

```mermaid
graph TB
    Source["Source Code<br/>extensions/react-widget/src/"]
    
    subgraph "Build Process"
        BuildHTML["npm run build<br/>Parcel build src/browser.tsx"]
        BuildReact["npm run build:react<br/>Parcel build src/index.ts"]
    end
    
    subgraph "Published Packages"
        PackageHTML["docsgpt<br/>Standalone HTML bundle<br/>With targets config"]
        PackageReact["docsgpt-react<br/>React component library<br/>No targets config"]
    end
    
    Source --> BuildHTML
    Source --> BuildReact
    BuildHTML --> PackageHTML
    BuildReact --> PackageReact
```

**Publishing Script Workflow**

The `publish.sh` script orchestrates the dual package publishing process:

1. Backs up original `package.json` and `package-lock.json`
2. Publishes `docsgpt` package:
   - Sets package name to `"docsgpt"`
   - Keeps browser targets configuration
   - Runs `npm run build` (builds `src/browser.tsx`)
   - Publishes to npm
3. Publishes `docsgpt-react` package:
   - Sets package name to `"docsgpt-react"`
   - Removes targets configuration (library mode)
   - Runs `npm run build:react` (builds `src/index.ts`)
   - Publishes to npm
4. Restores original `package.json` with updated version

Sources: [extensions/react-widget/publish.sh:1-90](), [extensions/react-widget/package.json:14-25]()

## Component Architecture

The HTML Widget is built from the same React components as the React widget but bundled differently:

```mermaid
graph TB
    subgraph "Shared Components"
        DocsGPTWidget["DocsGPTWidget<br/>Wrapper with floating button"]
        WidgetCore["WidgetCore<br/>Core chat interface"]
        SearchBar["SearchBar<br/>Search + AI widget"]
    end
    
    subgraph "Entry Points"
        BrowserEntry["src/browser.tsx<br/>HTML widget entry<br/>For script tag usage"]
        IndexEntry["src/index.ts<br/>React widget entry<br/>For npm import"]
    end
    
    subgraph "Build Outputs"
        HTMLBundle["dist/main.js + dist/module.js<br/>Standalone bundles<br/>docsgpt package"]
        ReactLib["dist/index.js + dist/types.d.ts<br/>React library<br/>docsgpt-react package"]
    end
    
    DocsGPTWidget --> WidgetCore
    WidgetCore --> BrowserEntry
    WidgetCore --> IndexEntry
    DocsGPTWidget --> IndexEntry
    SearchBar --> IndexEntry
    
    BrowserEntry --> HTMLBundle
    IndexEntry --> ReactLib
```

**DocsGPTWidget Component**

The `DocsGPTWidget` provides the floating button interface and wraps `WidgetCore`:

- **Props**: `buttonIcon`, `buttonText`, `buttonBg`, `defaultOpen` (extends `WidgetCoreProps`)
- **State**: `open`, `isAnimatingButton`, `isFloatingButtonVisible`
- **Renders**: Floating button + `WidgetCore` component

**WidgetCore Component**

The `WidgetCore` is the actual chat interface:

- **Props**: `apiHost`, `apiKey`, `avatar`, `title`, `description`, `size`, `theme`, `collectFeedback`, `showSources`, `isOpen`, `handleClose`, `prefilledQuery`
- **State**: `prompt`, `queries[]`, `conversationId`, `status`, `eventInterrupt`
- **Features**:
  - Streaming responses via `fetchAnswerStreaming()`
  - Markdown rendering with `MarkdownIt` and `DOMPurify`
  - Source citations display
  - Feedback collection (LIKE/DISLIKE)
  - Auto-scrolling with user interrupt detection

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:1-935](), [extensions/react-widget/src/types/index.ts:1-64]()

## Integration Methods

### Script Tag Integration

For the HTML widget, users load the bundled JavaScript file:

```html
<!-- CDN Integration -->
<script src="https://unpkg.com/docsgpt@latest/dist/main.js"></script>

<!-- Or self-hosted -->
<script src="/path/to/docsgpt/dist/main.js"></script>
```

The script should expose the widget components globally (via the browser entry point).

### NPM Installation

```bash
npm install docsgpt
```

Then include the built files from `node_modules/docsgpt/dist/` in your HTML.

Sources: [extensions/react-widget/package.json:1-98]()

## Configuration

### Widget Properties

The widget accepts the following configuration options:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiHost` | `string` | `'https://gptcloud.arc53.com'` | Backend API endpoint |
| `apiKey` | `string` | `"82962c9a-aa77-4152-94e5-a4f84fd44c6a"` | API authentication key |
| `avatar` | `string` | `'https://d3dg1063dc54p9.cloudfront.net/cute-docsgpt.png'` | Bot avatar image URL |
| `title` | `string` | `'Get AI assistance'` | Widget header title |
| `description` | `string` | `'DocsGPT\'s AI Chatbot is here to help'` | Widget header description |
| `heroTitle` | `string` | `'Welcome to DocsGPT !'` | Initial hero card title |
| `heroDescription` | `string` | `'This chatbot is built with DocsGPT...'` | Initial hero card description |
| `size` | `'small' \| 'medium' \| 'large' \| {custom: {...}}` | `'small'` | Widget dimensions |
| `theme` | `'light' \| 'dark'` | `'dark'` | Color theme |
| `buttonIcon` | `string` | `'https://d3dg1063dc54p9.cloudfront.net/widget/chat.svg'` | Floating button icon |
| `buttonText` | `string` | `'Ask a question'` | Floating button text |
| `buttonBg` | `string` | `'linear-gradient(...)'` | Floating button background |
| `collectFeedback` | `boolean` | `true` | Enable feedback buttons |
| `showSources` | `boolean` | `true` | Display source citations |
| `defaultOpen` | `boolean` | `false` | Open widget on load |

**Size Configuration**

The `sizesConfig` object defines preset dimensions:

| Size | Width | Height | Max Width | Max Height |
|------|-------|--------|-----------|------------|
| `small` | `320px` | `400px` | - | - |
| `medium` | `400px` | `80vh` | - | - |
| `large` | `666px` | `75vh` | - | - |
| `custom` | User-defined | User-defined | `968px` (default) | `70vh` (default) |

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:554-610](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:40-51](), [extensions/react-widget/src/types/index.ts:19-42]()

## Streaming Response Architecture

```mermaid
graph LR
    subgraph "Frontend Widget"
        PromptInput["User Input<br/>StyledInput"]
        StreamHandler["stream() function<br/>Manages SSE connection"]
        QueryState["queries[] state<br/>Query objects"]
        UIRender["ConversationBubble<br/>Markdown + Sources"]
    end
    
    subgraph "API Communication"
        FetchAPI["fetchAnswerStreaming()<br/>src/requests/streamingApi"]
        SSE["Server-Sent Events<br/>EventSource stream"]
    end
    
    subgraph "Backend"
        AnswerEndpoint["/api/answer<br/>Streaming endpoint"]
    end
    
    PromptInput --> StreamHandler
    StreamHandler --> FetchAPI
    FetchAPI --> SSE
    SSE --> AnswerEndpoint
    
    AnswerEndpoint --> SSE
    SSE --> StreamHandler
    StreamHandler --> QueryState
    QueryState --> UIRender
```

**Event Types Processed**

The widget processes six Server-Sent Event types:

| Event Type | Handler | Updates |
|------------|---------|---------|
| `id` | Sets `conversationId` | Initializes conversation tracking |
| `answer` | Appends to `queries[last].response` | Incrementally builds response text |
| `source` | Sets `queries[last].sources[]` | Adds source citations |
| `thought` | (Not used in widget) | - |
| `tool_calls` | (Not used in widget) | - |
| `error` | Sets `queries[last].error` | Displays error message |
| `end` | Sets `status = 'idle'` | Completes streaming |

**Auto-scrolling with User Interrupt**

The widget implements smart scrolling behavior:

- `eventInterrupt` state tracks user interaction (wheel, touch)
- `scrollIntoView()` respects `eventInterrupt` flag
- `checkScroll()` updates `hasScrolledToLast` state
- Smooth scrolling for idle state, instant scrolling during streaming

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:728-776](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:637-670]()

## Styled Components Architecture

The widget uses `styled-components` for styling with theme support:

```mermaid
graph TB
    ThemeProvider["ThemeProvider<br/>themes[theme]"]
    
    subgraph "Theme Objects"
        DarkTheme["themes.dark<br/>bg: '#222327'<br/>text: '#fff'"]
        LightTheme["themes.light<br/>bg: '#fff'<br/>text: '#000'"]
    end
    
    subgraph "Styled Components"
        WidgetContainer["WidgetContainer<br/>Fixed positioning<br/>Animations"]
        StyledContainer["StyledContainer<br/>Size dimensions<br/>Theme colors"]
        FloatingButton["FloatingButton<br/>Custom bgcolor<br/>Hover effects"]
        Message["Message<br/>Question/Answer styles<br/>Gradient backgrounds"]
        Markdown["Markdown<br/>Code highlighting<br/>Typography"]
    end
    
    ThemeProvider --> DarkTheme
    ThemeProvider --> LightTheme
    DarkTheme --> WidgetContainer
    LightTheme --> WidgetContainer
    WidgetContainer --> StyledContainer
    StyledContainer --> FloatingButton
    StyledContainer --> Message
    Message --> Markdown
```

**Animation Keyframes**

The widget defines several CSS animations:

- `createBox` / `closeBox`: Floating button scale animation
- `openContainer` / `closeContainer`: Widget expand/collapse (small/medium sizes)
- `fadeIn` / `fadeOut`: Widget appear/disappear (large size)
- `scaleAnimation`: Floating button initial appearance
- `dotBounce`: Loading indicator animation

**Responsive Behavior**

At viewport width ≤ 768px (mobile):
- `max-height: 100vh`
- `max-width: 80vw`
- Widget fills most of screen

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:13-38](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:52-195](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:197-222]()

## Feedback System

```mermaid
graph LR
    subgraph "User Actions"
        LikeButton["Like Button<br/>onClick handler"]
        DislikeButton["Dislike Button<br/>onClick handler"]
    end
    
    subgraph "Frontend Logic"
        HandleFeedback["handleFeedback()<br/>Toggle or set feedback"]
        SendAPI["sendFeedback()<br/>API request"]
    end
    
    subgraph "State Management"
        QueryFeedback["queries[index].feedback<br/>'LIKE' | 'DISLIKE' | undefined"]
    end
    
    LikeButton --> HandleFeedback
    DislikeButton --> HandleFeedback
    HandleFeedback --> SendAPI
    SendAPI --> QueryFeedback
    QueryFeedback --> LikeButton
    QueryFeedback --> DislikeButton
```

**Feedback Toggle Behavior**

The `handleFeedback()` function implements toggle logic:

1. If clicking the same feedback that's already active, send `feedback: null` to remove it
2. Otherwise, set the new feedback value
3. Update local `queries[]` state to reflect the change
4. Show visual feedback with colored icons (purple for LIKE, red for DISLIKE)

**API Payload**

```typescript
{
  question: string,
  answer: string,
  feedback: 'LIKE' | 'DISLIKE' | null,
  apikey: string,
  conversation_id: string,
  question_index: number
}
```

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:671-726](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:854-884]()

## Source Citations Display

The `SourcesComponent` renders clickable source links with show more/less functionality:

```mermaid
graph TB
    Sources["sources[] prop<br/>Array of {source, title}"]
    
    ShowAll["showAll state<br/>boolean"]
    
    subgraph "Rendering Logic"
        Filter["Filter out 'local' sources"]
        Slice["visibleSources =<br/>showAll ? all : first 3"]
        ExtraCount["extraCount = length - 3"]
    end
    
    subgraph "UI Elements"
        SourceLinks["SourceLink components<br/>max-width: 25%<br/>ellipsis overflow"]
        ExtraButton["ExtraButton<br/>'+ N more' or 'Show less'"]
    end
    
    Sources --> Filter
    Filter --> Slice
    Slice --> ShowAll
    ShowAll --> SourceLinks
    ShowAll --> ExtraButton
    ExtraCount --> ExtraButton
```

**Source Link Styling**

- Pill-shaped design (`border-radius: 85px`)
- 25% max width with text ellipsis
- Opens in new tab with `target="_blank" rel="noopener noreferrer"`
- Hover opacity effect

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:516-541](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:473-499](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:842-844]()

## Markdown Rendering

The widget uses `MarkdownIt` for parsing and `DOMPurify` for sanitization:

```mermaid
graph LR
    subgraph "Rendering Pipeline"
        RawMarkdown["query.response<br/>Raw markdown string"]
        MarkdownIt["md.render()<br/>Parse to HTML"]
        DOMPurify["DOMPurify.sanitize()<br/>XSS protection"]
        ReactRender["dangerouslySetInnerHTML<br/>Render in Markdown div"]
    end
    
    subgraph "Styled Markdown"
        CodeBlocks["pre blocks<br/>Dark background<br/>Horizontal scroll"]
        InlineCode["code (not pre)<br/>Gray background<br/>Small padding"]
        Headings["h1, h2, h3<br/>Scaled font sizes"]
        Lists["ul elements<br/>list-style-position: inside"]
    end
    
    RawMarkdown --> MarkdownIt
    MarkdownIt --> DOMPurify
    DOMPurify --> ReactRender
    ReactRender --> CodeBlocks
    ReactRender --> InlineCode
    ReactRender --> Headings
    ReactRender --> Lists
```

**Markdown Styled Component**

The `Markdown` styled component provides syntax-highlighted code rendering:

- `pre` blocks: Dark background (`#1B1C1F`), white text, horizontal scroll
- Inline `code`: Gray background (`#646464`), white text, rounded corners
- Text wrapping: `white-space: pre-wrap`, `overflow-wrap: break-word`

Sources: [extensions/react-widget/src/components/DocsGPTWidget.tsx:622](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:849-851](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:313-359]()

## Deployment Considerations

### CDN Distribution

The HTML widget is designed for CDN distribution via unpkg or similar services:

```html
<script src="https://unpkg.com/docsgpt@0.5.1/dist/main.js"></script>
```

### Browser Compatibility

The dual-target build ensures compatibility:

- **Modern bundle**: Optimized for Chrome 80+, smaller file size
- **Legacy bundle**: Transpiled for `> 0.5%, last 2 versions, not dead`

Parcel automatically generates both bundles based on the `targets` configuration.

### Security Considerations

- **XSS Protection**: All markdown content is sanitized with `DOMPurify` before rendering
- **CSP Headers**: Widget loads external resources (avatar, button icons) from CDN URLs
- **API Key Exposure**: API key is visible in client-side code (consider rate limiting on backend)

Sources: [extensions/react-widget/package.json:14-25](), [extensions/react-widget/src/components/DocsGPTWidget.tsx:849-851]()

## Comparison with React Widget

| Aspect | HTML Widget (`docsgpt`) | React Widget (`docsgpt-react`) |
|--------|-------------------------|--------------------------------|
| **Package Name** | `docsgpt` | `docsgpt-react` |
| **Entry Point** | `src/browser.tsx` | `src/index.ts` |
| **Build Command** | `npm run build` | `npm run build:react` |
| **Target Config** | Includes browser targets | No targets (library mode) |
| **Integration** | Script tag in HTML | `import` statement in React |
| **Dependencies** | Bundled (self-contained) | Peer dependencies on React |
| **Use Case** | Static sites, WordPress, vanilla JS | React applications, Next.js |
| **Exports** | Global variables (browser) | Named exports (ES modules) |

Sources: [extensions/react-widget/publish.sh:20-71](), [extensions/react-widget/package.json:32-35]()

---

# Page: SearchBar Widget

# SearchBar Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)

</details>



The SearchBar widget is an embeddable search interface component that provides keyword-based document search with seamless transition to AI-powered chat. It combines traditional search functionality with the ability to escalate queries to the DocsGPT conversational interface, offering users both precise keyword matching and conversational AI assistance.

This page documents the SearchBar component specifically. For the full-featured chat widget, see [React Widget](#5.1). For the standalone HTML widget, see [HTML Widget](#5.2).

## Purpose and Scope

The SearchBar widget serves as a lightweight entry point for documentation queries, providing:
- Keyword-based search with debounced API calls
- Markdown-aware result rendering with syntax highlighting
- Keyboard shortcut activation (⌘K on Mac, Ctrl+K on Windows/Linux)
- One-click transition from search results to AI chat via the WidgetCore component
- Responsive modal interface with backdrop blur effects

## Component Architecture

```mermaid
graph TB
    SearchButton["SearchButton<br/>(styled button)"]
    SearchOverlay["SearchOverlay<br/>(backdrop blur)"]
    SearchResults["SearchResults<br/>(modal container)"]
    TextField["TextField<br/>(input element)"]
    AskAIButton["AskAIButton"]
    SearchResultsScroll["SearchResultsScroll<br/>(scrollable results)"]
    WidgetCore["WidgetCore<br/>(from DocsGPTWidget.tsx)"]
    
    SearchBar["SearchBar Component<br/>src/components/SearchBar.tsx:349"]
    
    SearchBar --> SearchButton
    SearchBar --> SearchOverlay
    SearchBar --> SearchResults
    SearchBar --> WidgetCore
    
    SearchResults --> TextField
    SearchResults --> AskAIButton
    SearchResults --> SearchResultsScroll
    
    SearchResultsScroll --> ResultWrapper["ResultWrapper<br/>(individual result)"]
    ResultWrapper --> ContentWrapper["ContentWrapper"]
    ResultWrapper --> IconTitleWrapper["IconTitleWrapper"]
    ResultWrapper --> Content["Content<br/>(parsed markdown segments)"]
    
    AskAIButton --> WidgetCore
    
    style SearchBar fill:#f9f9f9
    style WidgetCore fill:#e8e8e8
```

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:1-575]()

## State Management

The SearchBar component manages its state using React hooks without external state management libraries:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `input` | `string` | Current search query text |
| `loading` | `boolean` | Search API request status |
| `isWidgetOpen` | `boolean` | Controls WidgetCore visibility |
| `isResultVisible` | `boolean` | Controls search modal visibility |
| `results` | `Result[]` | Array of search results from API |
| `debounceTimeout` | `Ref<ReturnType<typeof setTimeout>>` | Timeout handle for debouncing |
| `abortControllerRef` | `Ref<AbortController>` | Abort controller for canceling requests |

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:357-365]()

## Search Flow and Debouncing

```mermaid
sequenceDiagram
    participant User
    participant TextField
    participant Debounce["debounceTimeout<br/>(500ms)"]
    participant AbortController["abortControllerRef"]
    participant API["getSearchResults()<br/>searchAPI.ts"]
    participant Results["results state"]
    participant UI["SearchResultsScroll"]
    
    User->>TextField: Type query
    TextField->>Debounce: Clear previous timeout
    TextField->>AbortController: Abort previous request
    TextField->>Debounce: Set new timeout (500ms)
    
    Note over Debounce: Wait 500ms
    
    Debounce->>API: getSearchResults(input, apiKey, apiHost, signal)
    API-->>Results: Update results array
    Results-->>UI: Render ResultWrapper components
    
    Note over UI: Display with<br/>processMarkdownString<br/>highlighting
    
    User->>ResultWrapper: Click result
    ResultWrapper->>User: Open source URL in new tab
```

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:404-432]()

The debouncing mechanism prevents excessive API calls by waiting 500ms after the last keystroke before sending a request. Each new input aborts any pending request using the AbortController pattern [extensions/react-widget/src/components/SearchBar.tsx:415-419]().

## Keyboard Shortcuts and Event Handling

The SearchBar implements platform-aware keyboard shortcuts:

```mermaid
graph LR
    KeyboardEvent["document.addEventListener('keydown')"]
    OSCheck{"getOS() result"}
    
    KeyboardEvent --> OSCheck
    
    OSCheck -->|"mac"| MacShortcut["event.metaKey && event.key === 'k'"]
    OSCheck -->|"win/linux"| WinShortcut["event.ctrlKey && event.key === 'k'"]
    
    MacShortcut --> OpenModal["setIsResultVisible(true)<br/>inputRef.current.focus()"]
    WinShortcut --> OpenModal
    
    KeyboardEvent --> EscapeKey["event.key === 'Escape'"]
    EscapeKey --> CloseModal["setIsResultVisible(false)"]
    
    EnterKey["TextField onKeyDown<br/>event.key === 'Enter'"] --> OpenWidget["openWidget()<br/>setIsWidgetOpen(true)"]
```

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:382-393](), [extensions/react-widget/src/utils/helper.ts:1-26]()

The keyboard instruction displayed to users adapts based on platform detection [extensions/react-widget/src/components/SearchBar.tsx:369-372]().

## Result Rendering and Markdown Processing

Search results are processed through the `processMarkdownString` utility to extract and highlight matching content:

```mermaid
graph TB
    RawResult["Result from API<br/>{text, title, source}"]
    Processor["processMarkdownString(res.text, input)"]
    
    RawResult --> Processor
    
    Processor --> ParseLines["Split by newlines<br/>Parse each line"]
    ParseLines --> DetectType{"Detect element type"}
    
    DetectType -->|"```"| CodeBlock["tag: 'code'<br/>CodeIcon"]
    DetectType -->|"#"| Heading["tag: 'heading'<br/>HeadingIcon"]
    DetectType -->|"- or *"| BulletList["tag: 'bulletList'<br/>ListBulletIcon"]
    DetectType -->|"1."| NumberedList["tag: 'numberedList'<br/>ListBulletIcon"]
    DetectType -->|">"| Blockquote["tag: 'blockquote'<br/>QuoteIcon"]
    DetectType -->|"default"| Text["tag: 'text'<br/>TextAlignLeftIcon"]
    
    CodeBlock --> Highlight["Keyword highlighting<br/><span class='highlight'>"]
    Heading --> Highlight
    BulletList --> Highlight
    NumberedList --> Highlight
    Blockquote --> Highlight
    Text --> Highlight
    
    Highlight --> Render["ContentSegment<br/>with icon + sanitized HTML"]
    
    style Processor fill:#f0f0f0
```

**Sources:** [extensions/react-widget/src/utils/helper.ts:33-151](), [extensions/react-widget/src/components/SearchBar.tsx:494-533]()

Each parsed element includes:
- `tag`: Element type identifier (code, heading, bulletList, etc.)
- `content`: Processed HTML content with highlighted search terms

Results are sanitized using DOMPurify before rendering [extensions/react-widget/src/components/SearchBar.tsx:523]().

## Transition to AI Chat

The "Ask the AI" button provides seamless escalation from search to conversational AI:

```mermaid
graph LR
    AskAIButton["AskAIButton<br/>line 480"]
    WidgetCore["WidgetCore Component<br/>line 563-570"]
    
    User["User clicks<br/>'Ask the AI'"]
    
    User --> AskAIButton
    AskAIButton --> SetState["setIsWidgetOpen(true)<br/>setIsResultVisible(false)"]
    
    SetState --> WidgetCore
    
    WidgetCore --> Props["Props passed:<br/>- prefilledQuery={input}<br/>- isOpen={isWidgetOpen}<br/>- handleClose={handleClose}<br/>- size='large'"]
    
    Props --> StreamingAnswer["WidgetCore renders<br/>with user's search query<br/>pre-filled"]
    
    style WidgetCore fill:#e8e8e8
```

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:441-449](), [extensions/react-widget/src/components/SearchBar.tsx:563-570]()

The `prefilledQuery` prop passes the current search input to WidgetCore, which automatically initiates a streaming conversation when opened [extensions/react-widget/src/components/DocsGPTWidget.tsx:625-627]().

The `handleClose` callback returns users to the search results view [extensions/react-widget/src/components/SearchBar.tsx:446-449]().

## Theme System

The SearchBar implements a dual-theme system matching DocsGPTWidget:

| Theme | Background | Text | Blur Effects |
|-------|-----------|------|--------------|
| `dark` | `#202124` | `#EDEDED` | `rgba(0, 0, 0, 0.15)` with blur |
| `light` | `#EAEAEA` | `#171717` | `rgba(255, 255, 255, 0.4)` with blur |

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:17-44]()

The theme affects:
- Background colors and overlay tints
- Text and border colors  
- Highlight colors for search terms (dark: `#4B9EFF`, light: `#0066CC`) [extensions/react-widget/src/components/SearchBar.tsx:46-51]()
- Loader spinner colors [extensions/react-widget/src/components/SearchBar.tsx:235-252]()

Glassmorphism effects use `backdrop-filter: blur()` for modern browsers [extensions/react-widget/src/components/SearchBar.tsx:93-94](), [extensions/react-widget/src/components/SearchBar.tsx:119-120]().

## Configuration Props

The SearchBar component accepts the following props defined in `SearchBarProps`:

```typescript
interface SearchBarProps { 
  apiHost?: string;      // Backend API endpoint
  apiKey?: string;       // API authentication key
  theme?: THEME;         // 'light' | 'dark'
  placeholder?: string;  // Input placeholder text
  width?: string;        // Search button width (e.g., "256px")
  buttonText?: string;   // Search button label
}
```

**Sources:** [extensions/react-widget/src/types/index.ts:50-57]()

Default values [extensions/react-widget/src/components/SearchBar.tsx:349-356]():

| Prop | Default Value |
|------|---------------|
| `apiKey` | `"74039c6d-bff7-44ce-ae55-2973cbf13837"` |
| `apiHost` | `"https://gptcloud.arc53.com"` |
| `theme` | `"dark"` |
| `placeholder` | `"Search or Ask AI..."` |
| `width` | `"256px"` |
| `buttonText` | `"Search here"` |

## Search Result Structure

Results returned from the API conform to the `Result` interface:

```typescript
interface Result {
  text: string;    // Markdown content
  title: string;   // Result title
  source: string;  // URL or 'local'
}
```

**Sources:** [extensions/react-widget/src/types/index.ts:59-63]()

Results with `source !== 'local'` are clickable and open in new tabs [extensions/react-widget/src/components/SearchBar.tsx:493-502]().

## Integration Example

The SearchBar is designed for standalone embedding and coordinates with WidgetCore rather than being nested within it. The integration pattern:

```
SearchBar (standalone)
  ├── Search UI (modal with results)
  └── WidgetCore (conditionally rendered)
      └── Full AI chat interface
```

When users click "Ask the AI", the search modal closes and WidgetCore opens in `size="large"` mode (full-screen modal) [extensions/react-widget/src/components/SearchBar.tsx:569]().

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:349-575]()

## Font Loading

The SearchBar loads the Geist font family dynamically to ensure consistent typography:

```javascript
const loadGeistFont = () => {
  const link = document.createElement('link');
  link.href = 'https://fonts.googleapis.com/css2?family=Geist:wght@100..900&display=swap';
  link.rel = 'stylesheet';
  document.head.appendChild(link);
};
```

The font is loaded once when the component mounts [extensions/react-widget/src/components/SearchBar.tsx:375]().

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:53-58]()

## Accessibility Features

The SearchBar includes several accessibility considerations:

- **Keyboard navigation**: Full keyboard control with platform-specific shortcuts
- **Focus management**: Auto-focus on input field when modal opens [extensions/react-widget/src/components/SearchBar.tsx:474]()
- **Click-outside detection**: Closes modal when clicking outside the container [extensions/react-widget/src/components/SearchBar.tsx:376-380]()
- **Touch device support**: Displays "Tap" instruction instead of keyboard shortcuts on touch devices [extensions/react-widget/src/components/SearchBar.tsx:547-561]()
- **Escape key**: Closes both search modal and result view

**Sources:** [extensions/react-widget/src/components/SearchBar.tsx:374-402](), [extensions/react-widget/src/components/SearchBar.tsx:367]()

---

# Page: API Keys and Programmatic Integration

# API Keys and Programmatic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This document explains API key creation, agent and source scoping, webhook configuration, and programmatic API access in DocsGPT. API keys enable external applications to authenticate and interact with DocsGPT programmatically, either through direct API calls or webhook-triggered agent execution.

## Overview

DocsGPT supports two primary programmatic integration mechanisms:

1. **API Keys**: Token-based authentication for direct API access, scoped to specific agents and sources
2. **Agent Webhooks**: HTTP endpoints that trigger agent execution asynchronously via background workers

```mermaid
flowchart TB
    subgraph "External Systems"
        MobileApp["Mobile App"]
        WebhookTrigger["External Service<br/>with Webhook"]
        CustomIntegration["Custom Integration"]
    end

    subgraph "DocsGPT API Layer"
        AnswerEndpoint["/api/answer<br/>POST"]
        AgentWebhookEndpoint["/api/agent_webhook<br/>POST"]
    end

    subgraph "Processing"
        APIKeyValidation["API Key Validation<br/>authenticate_request"]
        WebhookWorker["process_agent_webhook<br/>Celery task"]
        AgentLogic["run_agent_logic<br/>application/worker.py"]
    end

    subgraph "Storage"
        APIKeysCollection[("api_keys<br/>MongoDB")]
        AgentsCollection[("agents<br/>MongoDB")]
    end

    MobileApp -- "API Key in header" --> AnswerEndpoint
    CustomIntegration -- "API Key in header" --> AnswerEndpoint
    WebhookTrigger -- "Payload" --> AgentWebhookEndpoint
    
    AnswerEndpoint --> APIKeyValidation
    AgentWebhookEndpoint --> WebhookWorker
    
    APIKeyValidation --> APIKeysCollection
    WebhookWorker --> AgentLogic
    AgentLogic --> AgentsCollection
```

Sources:
- [application/api/user/routes.py:1-49]()
- [application/worker.py:147-213]()
- [application/worker.py:887-925]()
- [application/api/user/tasks.py:47-50]()

## API Key Scoping to Agents and Sources

API keys in DocsGPT are scoped to specific agents and their associated sources. This scoping mechanism ensures that each API key operates within a predefined context, controlling which documents are searched and which agent configuration is used.

### API Key Data Model

```mermaid
classDiagram
    class APIKey {
        +_id: ObjectId
        +user: string
        +name: string
        +key: string
        +agent_id: ObjectId
        +created_at: datetime
    }
    
    class Agent {
        +_id: ObjectId
        +name: string
        +source: DBRef
        +prompt_id: ObjectId
        +chunks: int
        +retriever: string
        +tools: array
    }
    
    class Source {
        +_id: ObjectId
        +name: string
        +type: string
        +file_path: string
        +tokens: int
        +retriever: string
    }
    
    APIKey --> Agent : "scoped to"
    Agent --> Source : "references via DBRef"
```

When an API key is created, it is linked to an agent. The agent configuration includes:
- **Source binding**: Which document collection to search
- **Prompt template**: System instructions for the LLM
- **Retriever settings**: Number of chunks and search parameters
- **Tool bindings**: External capabilities the agent can use

Sources:
- [application/worker.py:147-186]()
- [frontend/src/api/services/userService.ts:13-18]()
- [frontend/src/api/endpoints.ts:7-9]()

### Creating API Keys via UI

The Settings > General page provides an interface for managing API keys:

1. Navigate to Settings > General
2. Click "Create New" in the API Keys section
3. Configure the key:
   - **Name**: Descriptive identifier for the key
   - **Agent**: The agent configuration to associate with this key
4. The system generates a unique API key token
5. Copy the key immediately (displayed only once)

API Key Creation Flow:

```mermaid
sequenceDiagram
    participant User
    participant CreateAPIKeyModal
    participant userService
    participant Backend["/api/create_api_key"]
    participant MongoDB[("api_keys collection")]
    
    User->>CreateAPIKeyModal: "Enter name, select agent"
    CreateAPIKeyModal->>userService: "createAPIKey(data, token)"
    userService->>Backend: "POST {name, agent_id}"
    Backend->>MongoDB: "Insert API key document"
    MongoDB-->>Backend: "Return key with _id"
    Backend-->>userService: "Return API key response"
    userService-->>CreateAPIKeyModal: "Display key for copying"
    CreateAPIKeyModal->>User: "Show SaveAPIKeyModal"
    Note over User: "Key shown only once"
```

Sources:
- [frontend/src/api/services/userService.ts:13-18]()
- [frontend/src/api/endpoints.ts:7-9]()
- [frontend/src/settings/index.tsx:29-120]()

### API Key Configuration Parameters

When an API key is used, the system loads the associated agent configuration:

| Configuration | Source | Description |
|--------------|--------|-------------|
| `source` / `active_docs` | Agent.source (DBRef) | Document collection ID to search |
| `prompt_id` | Agent.prompt_id | Prompt template for system instructions |
| `chunks` | Agent.chunks | Number of context chunks to retrieve |
| `retriever` | Agent.retriever or Source.retriever | Retrieval strategy (classic, brave, etc.) |
| `tools` | Agent.tools | Enabled external tools |
| `user_api_key` | Agent.key | User-provided LLM API key (if applicable) |

Sources:
- [application/worker.py:148-162]()

## Agent Webhook Configuration

Agents can be configured with webhook URLs that allow external systems to trigger agent execution asynchronously. When a webhook is triggered, the system queues a Celery task to execute the agent logic with the provided payload.

### Webhook Architecture

```mermaid
flowchart TB
    subgraph "External System"
        ExternalService["External Service<br/>(CI/CD, monitoring, etc.)"]
    end
    
    subgraph "DocsGPT API"
        WebhookEndpoint["/api/agent_webhook<br/>POST endpoint"]
    end
    
    subgraph "Background Processing"
        CeleryBroker[("Redis Broker<br/>:6379/0")]
        CeleryWorker["Celery Worker"]
        WebhookTask["process_agent_webhook<br/>tasks.py"]
        AgentLogic["run_agent_logic<br/>worker.py"]
    end
    
    subgraph "Data & AI"
        AgentsDB[("agents<br/>MongoDB")]
        RetrieverCreator["RetrieverCreator"]
        AgentCreator["AgentCreator"]
        LLM["LLM Provider"]
    end
    
    ExternalService -- "POST webhook_url<br/>with payload" --> WebhookEndpoint
    WebhookEndpoint -- "Queue task" --> CeleryBroker
    CeleryBroker --> CeleryWorker
    CeleryWorker --> WebhookTask
    WebhookTask --> AgentLogic
    
    AgentLogic -- "Load agent config" --> AgentsDB
    AgentLogic --> RetrieverCreator
    AgentLogic --> AgentCreator
    AgentCreator --> LLM
```

Sources:
- [application/worker.py:887-925]()
- [application/api/user/tasks.py:47-50]()
- [application/api/user/routes.py:8-8]()

### Retrieving Webhook URL

Each agent has an associated webhook URL that can be retrieved via the API:

```
GET /api/agent_webhook?id={agent_id}
```

This endpoint returns the webhook URL that external systems should POST to.

Sources:
- [frontend/src/api/services/userService.ts:49-50]()
- [frontend/src/api/endpoints.ts:23-23]()

### Webhook Execution Flow

When a webhook is triggered:

1. **External POST**: External service sends JSON payload to webhook URL
2. **Task Queuing**: `process_agent_webhook` Celery task is queued with `agent_id` and `payload`
3. **Agent Loading**: Worker retrieves agent configuration from MongoDB `agents` collection
4. **Context Setup**: System loads agent's source, prompt, retriever settings
5. **Agent Execution**: `run_agent_logic` creates and executes the agent
6. **Response Generation**: Agent processes payload, retrieves context, generates answer
7. **Result Return**: Response includes `answer`, `sources`, `tool_calls`, and `thought`

Webhook Processing Sequence:

```mermaid
sequenceDiagram
    participant External["External System"]
    participant Webhook["/api/agent_webhook"]
    participant Celery["Celery Broker"]
    participant Worker["process_agent_webhook"]
    participant AgentWorker["run_agent_logic"]
    participant MongoDB[("agents collection")]
    participant Retriever["RetrieverCreator"]
    participant Agent["AgentCreator"]
    
    External->>Webhook: "POST {payload}"
    Webhook->>Celery: "Queue task(agent_id, payload)"
    Celery->>Worker: "Execute task"
    Worker->>MongoDB: "Find agent by agent_id"
    MongoDB-->>Worker: "Return agent config"
    Worker->>AgentWorker: "run_agent_logic(config, payload)"
    AgentWorker->>Retriever: "Create retriever with source"
    AgentWorker->>Agent: "Create agent with prompt"
    Agent->>Agent: "gen(query=payload)"
    Agent-->>AgentWorker: "Stream response"
    AgentWorker-->>Worker: "Collect answer, sources, tools"
    Worker-->>External: "Return result"
```

Sources:
- [application/worker.py:887-925]()
- [application/worker.py:147-213]()
- [application/api/user/tasks.py:47-50]()

### Webhook Payload Processing

The webhook worker (`agent_webhook_worker`) processes payloads as follows:

1. Converts payload to JSON string: `input_data = json.dumps(payload)`
2. Extracts agent configuration including `source`, `prompt_id`, `chunks`, `retriever`
3. Resolves source DBRef if present: `source_doc = db.dereference(source)`
4. Creates agent and retriever with configuration
5. Generates response using `agent.gen(query=input_data, retriever=retriever)`

The response is a generator that yields events with keys: `answer`, `sources`, `tool_calls`, `thought`.

Sources:
- [application/worker.py:887-925]()
- [application/worker.py:147-213]()

## Programmatic API Access

API keys enable direct programmatic access to the `/api/answer` endpoint with scoped agent context.

### Authentication

Include the API key in the `Authorization` header:

```
Authorization: Bearer YOUR_API_KEY
```

The backend `authenticate_request` middleware validates the token and loads the associated user context.

### Answer API Request

```
POST /api/answer
Content-Type: application/json
Authorization: Bearer YOUR_API_KEY

{
  "question": "How do I configure embeddings?",
  "history": [],
  "conversation_id": null,
  "agent_id": null,
  "sources": null,
  "attachments": []
}
```

When using an API key, the system automatically scopes the request to the key's associated agent configuration.

Sources:
- [frontend/src/api/endpoints.ts:67-68]()

### Streaming Responses

The `/stream` endpoint supports Server-Sent Events (SSE) for streaming responses:

```
POST /stream
Content-Type: application/json
Authorization: Bearer YOUR_API_KEY

{
  "question": "Explain the RAG pipeline",
  "history": [],
  "stream": true
}
```

The response stream includes event types: `id`, `thought`, `source`, `tool_calls`, `answer`, `error`, `end`.

Sources:
- [frontend/src/api/endpoints.ts:68-68]()

## Integration Examples

### Python Example with API Key

```python
import requests

api_key = "your_api_key_here"
base_url = "https://your-docsgpt-instance.com"

# Non-streaming request
response = requests.post(
    f"{base_url}/api/answer",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "question": "How do I configure vector stores?",
        "history": [],
        "stream": False
    }
)

data = response.json()
print("Answer:", data.get("answer"))
print("Sources:", data.get("sources"))
```

### Streaming Request Example

```python
import requests
import json

response = requests.post(
    f"{base_url}/stream",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    },
    json={
        "question": "Explain RAG architecture",
        "history": [],
        "stream": True
    },
    stream=True
)

for line in response.iter_lines():
    if line:
        event_data = line.decode('utf-8')
        if event_data.startswith('data: '):
            data = json.loads(event_data[6:])
            if 'answer' in data:
                print(data['answer'], end='', flush=True)
```

### Webhook Trigger Example

```python
import requests

webhook_url = "https://your-docsgpt-instance.com/api/agent_webhook"
payload = {
    "event": "deployment_completed",
    "data": {
        "version": "v2.3.1",
        "environment": "production"
    }
}

response = requests.post(webhook_url, json=payload)
result = response.json()

print("Status:", result.get("status"))
print("Answer:", result.get("result", {}).get("answer"))
print("Sources:", result.get("result", {}).get("sources"))
```

Sources:
- [frontend/src/api/endpoints.ts:67-68]()
- [application/worker.py:147-213]()
- [application/worker.py:887-925]()

## Backend Implementation Details

### API Key Validation

When a request includes an API key in the `Authorization` header, the authentication middleware validates it against the `api_keys` collection in MongoDB. The middleware extracts the user context and makes it available to downstream handlers.

### Agent Configuration Loading

The `run_agent_logic` function in [application/worker.py:147-213]() demonstrates how agent configuration is loaded:

1. Retrieve `source`, `retriever`, `chunks`, `prompt_id` from agent config
2. Dereference source DBRef if present: `db.dereference(source)`
3. Create retriever using `RetrieverCreator.create_retriever`
4. Create agent using `AgentCreator.create_agent`
5. Execute agent with `agent.gen(query=input_data, retriever=retriever)`

The function returns a structured result containing:
- `answer`: Generated response text
- `sources`: Retrieved document chunks with metadata
- `tool_calls`: External tool invocations
- `thought`: Reasoning process (if available)

Sources:
- [application/worker.py:147-213]()
- [application/api/user/tasks.py:47-50]()

### Celery Task Processing

Webhook requests are processed asynchronously via Celery:

1. `process_agent_webhook` task defined in [application/api/user/tasks.py:47-50]()
2. Task calls `agent_webhook_worker` in [application/worker.py:887-925]()
3. Worker updates task state with progress metadata
4. Final result includes status and agent response

Sources:
- [application/api/user/tasks.py:47-50]()
- [application/worker.py:887-925]()

## Security Considerations

When working with API keys, keep these security practices in mind:

1. **Store keys securely**: Never hardcode API keys in your application source code
2. **Limit key scope**: Create keys with the minimum necessary permissions
3. **Rotate keys regularly**: Create new keys and deprecate old ones periodically
4. **Monitor usage**: Keep track of how your keys are being used
5. **Revoke compromised keys**: If a key is compromised, delete it immediately

Remember that the full API key is shown only once when created. If you lose access to a key, you'll need to create a new one and update your integrations.

Sources:
- [frontend/src/modals/SaveAPIKeyModal.tsx:7-50]()

## Analytics and Logging

DocsGPT provides analytics for API key usage, allowing you to track:

- Message counts
- Token usage
- User feedback (positive/negative)

This data helps you understand how your integrations are performing and identify opportunities for improvement.

Sources:
- [frontend/src/settings/Analytics.tsx:38-425]()
- [frontend/src/settings/Logs.tsx:18-192]()

## Conclusion

API keys provide a secure, flexible way to integrate DocsGPT into your existing applications and workflows. By creating keys with specific configurations, you can tailor DocsGPT's capabilities to different use cases while maintaining security and control over your document data.

---

# Page: External Tool Integration (MCP)

# External Tool Integration (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/assets/sources.svg](frontend/src/assets/sources.svg)
- [frontend/src/components/MessageInput.tsx](frontend/src/components/MessageInput.tsx)
- [frontend/src/components/Sidebar.tsx](frontend/src/components/Sidebar.tsx)
- [frontend/src/components/SourcesPopup.tsx](frontend/src/components/SourcesPopup.tsx)
- [frontend/src/components/ToolsPopup.tsx](frontend/src/components/ToolsPopup.tsx)
- [frontend/src/conversation/ConversationTile.tsx](frontend/src/conversation/ConversationTile.tsx)
- [frontend/src/conversation/SharedConversation.tsx](frontend/src/conversation/SharedConversation.tsx)
- [frontend/src/conversation/sharedConversationSlice.ts](frontend/src/conversation/sharedConversationSlice.ts)
- [frontend/src/modals/ShareConversationModal.tsx](frontend/src/modals/ShareConversationModal.tsx)

</details>



## Purpose and Scope

This document describes DocsGPT's external tool integration system, which enables agents to invoke external capabilities through the Model Context Protocol (MCP). MCP provides a standardized way to connect AI agents with external tools and services using OAuth 2.0 authentication. This document covers tool management, OAuth authentication flows, tool status control, and how tools are invoked during agent execution.

For information about agent configuration and how agents use tools, see [Agent Management System](#3.3). For details on API keys and programmatic access, see [API Keys and Programmatic Integration](#5.4).

---

## System Overview

DocsGPT's tool integration system allows users to:
- Register external MCP-compliant tools with OAuth 2.0 authentication
- Enable/disable tools for use in conversations
- Select which tools are available to specific agents
- View tool invocations and responses in conversation UI
- Manage tool configurations through settings

```mermaid
graph TB
    subgraph "Frontend UI"
        ToolsPopup["ToolsPopup Component<br/>frontend/src/components/ToolsPopup.tsx"]
        MessageInput["MessageInput Component<br/>Tool selection button"]
        ConversationBubble["ConversationBubble<br/>Tool call display"]
        SettingsTools["Settings - Tools Page<br/>CRUD operations"]
    end
    
    subgraph "API Layer"
        ToolsNS["tools_ns Blueprint<br/>application/api/user/tools.py"]
        ToolsMCPNS["tools_mcp_ns Blueprint<br/>application/api/user/tools.py"]
    end
    
    subgraph "Background Processing"
        MCPOAuthTask["mcp_oauth_task<br/>OAuth flow worker"]
        MCPStatusTask["mcp_oauth_status_task<br/>Status polling worker"]
    end
    
    subgraph "Storage"
        ToolsCollection[("MongoDB: tools collection<br/>Tool configurations")]
    end
    
    subgraph "External Services"
        MCPServers["MCP Servers<br/>OAuth 2.0 enabled<br/>External capabilities"]
    end
    
    subgraph "Agent Execution"
        AgentCreator["AgentCreator<br/>Tool-enabled agents"]
        LLMGeneration["LLM Generation<br/>Tool call requests"]
    end
    
    MessageInput --> ToolsPopup
    ToolsPopup --> ToolsNS
    SettingsTools --> ToolsNS
    SettingsTools --> ToolsMCPNS
    
    ToolsNS --> ToolsCollection
    ToolsMCPNS --> MCPOAuthTask
    
    MCPOAuthTask --> MCPServers
    MCPStatusTask --> MCPOAuthTask
    
    ToolsCollection --> AgentCreator
    AgentCreator --> LLMGeneration
    LLMGeneration --> MCPServers
    
    MCPServers --> ConversationBubble
    
    style ToolsNS fill:#7D54D1,color:#fff
    style MCPOAuthTask fill:#9B7ED9,color:#fff
    style ToolsCollection fill:#4CAF50,color:#fff
    style MCPServers fill:#FF9800,color:#fff
```

**Diagram: Tool Integration Architecture**

Sources: [application/api/user/routes.py:16](), [frontend/src/components/ToolsPopup.tsx:1-249](), [application/api/user/tasks.py:103-112]()

---

## Tool Data Model

Tools are stored in MongoDB's `tools` collection with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Unique tool identifier |
| `user` | string | User who owns the tool |
| `name` | string | Internal tool name (e.g., "github_search") |
| `displayName` | string | Human-readable name |
| `customName` | string (optional) | User-defined custom name |
| `status` | boolean | Whether tool is enabled (true) or disabled (false) |
| `config` | object | Tool-specific configuration (OAuth tokens, API keys, etc.) |
| `date` | datetime | Creation/update timestamp |

Sources: [frontend/src/settings/types.ts (implied)](), [frontend/src/components/ToolsPopup.tsx:7]()

---

## MCP OAuth Authentication Flow

MCP tools require OAuth 2.0 authentication before they can be used. The authentication flow is handled asynchronously through Celery workers.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant ToolsAPI as "tools_mcp_ns Blueprint"
    participant CeleryWorker
    participant MCPServer as "MCP Server"
    participant MongoDB
    
    User->>Frontend: Click "Authenticate Tool"
    Frontend->>ToolsAPI: POST /api/user/tools/mcp/oauth<br/>{config: {tool_name, ...}}
    ToolsAPI->>CeleryWorker: mcp_oauth_task.delay(config, user)
    ToolsAPI-->>Frontend: {task_id: "..."}
    
    Frontend->>Frontend: Poll task status
    Frontend->>ToolsAPI: GET /api/task_status?task_id=...
    
    CeleryWorker->>MCPServer: OAuth authorization request
    MCPServer-->>CeleryWorker: Authorization code
    CeleryWorker->>MCPServer: Exchange code for tokens
    MCPServer-->>CeleryWorker: Access token + refresh token
    
    CeleryWorker->>MongoDB: Store tool config with tokens<br/>tools collection
    CeleryWorker-->>ToolsAPI: Task SUCCESS
    
    Frontend->>ToolsAPI: GET /api/task_status?task_id=...
    ToolsAPI-->>Frontend: {status: "SUCCESS", result: {...}}
    Frontend->>User: Display success message
```

**Diagram: MCP OAuth Authentication Sequence**

The OAuth flow uses a background worker to handle the asynchronous nature of OAuth exchanges, including:
1. Initiating OAuth authorization with the MCP server
2. Handling redirect callbacks
3. Exchanging authorization codes for access tokens
4. Storing encrypted tokens in MongoDB
5. Reporting success/failure status to the frontend

Sources: [application/api/user/tasks.py:103-106](), [application/worker.py:8-9]()

---

## Tool Management API

### Tool CRUD Operations

The `tools_ns` Blueprint provides endpoints for managing tools:

```mermaid
graph LR
    subgraph "Tools API Endpoints"
        CreateTool["POST /api/user/create_tool<br/>Create new tool"]
        GetTools["GET /api/user/tools<br/>List user's tools"]
        UpdateTool["UPDATE /api/user/update_tool<br/>Modify tool config"]
        UpdateStatus["PUT /api/user/update_tool_status<br/>Enable/disable tool"]
        DeleteTool["DELETE /api/user/delete_tool<br/>Remove tool"]
    end
    
    subgraph "MongoDB Operations"
        Insert["tools.insert_one()"]
        Find["tools.find({user: ...})"]
        Update["tools.update_one()"]
        Delete["tools.delete_one()"]
    end
    
    CreateTool --> Insert
    GetTools --> Find
    UpdateTool --> Update
    UpdateStatus --> Update
    DeleteTool --> Delete
```

**Diagram: Tool Management Endpoints**

### Tool Status Management

Tools can be enabled or disabled without deleting them. The status is stored in the `status` field:

```typescript
// Frontend: Update tool status
userService.updateToolStatus({ id: toolId, status: newStatus }, token)
```

When a tool's status is updated:
1. Frontend sends PUT request to `/api/user/update_tool_status`
2. Backend updates `status` field in MongoDB
3. Frontend updates local state to reflect change
4. Enabled tools appear with checkmarks in UI

Sources: [frontend/src/components/ToolsPopup.tsx:116-129]()

---

## Tool Selection in Conversations

Users can select which tools are available during a conversation through the `ToolsPopup` component.

### ToolsPopup Component Structure

```mermaid
graph TB
    subgraph "ToolsPopup Layout"
        Header["Header<br/>Title: 'Tools'"]
        SearchInput["Search Input<br/>Filter by tool name"]
        ToolsList["Scrollable Tools List"]
        ManageLink["Link to /settings/tools"]
    end
    
    subgraph "Tool Item"
        ToolIcon["Tool Icon<br/>/toolIcons/tool_{name}.svg"]
        ToolName["Tool Name<br/>customName || displayName"]
        StatusCheckbox["Status Checkbox<br/>Enabled/disabled"]
    end
    
    Header --> SearchInput
    SearchInput --> ToolsList
    ToolsList --> ToolIcon
    ToolsList --> ToolName
    ToolsList --> StatusCheckbox
    ToolsList --> ManageLink
```

**Diagram: ToolsPopup Component Structure**

The popup is triggered from the message input area:

```typescript
// MessageInput component integration
<button
  ref={toolButtonRef}
  onClick={() => setIsToolsPopupOpen(!isToolsPopupOpen)}
>
  <img src={ToolIcon} alt="Tools" />
  <span>{t('settings.tools.label')}</span>
</button>

<ToolsPopup
  isOpen={isToolsPopupOpen}
  onClose={() => setIsToolsPopupOpen(false)}
  anchorRef={toolButtonRef}
/>
```

Sources: [frontend/src/components/MessageInput.tsx:502-579](), [frontend/src/components/ToolsPopup.tsx:137-244]()

### Tool Filtering and Search

Users can search for tools by display name:

```typescript
const filteredTools = userTools.filter((tool) =>
  tool.displayName.toLowerCase().includes(searchTerm.toLowerCase())
);
```

The filtered list updates in real-time as the user types in the search input.

Sources: [frontend/src/components/ToolsPopup.tsx:133-135]()

---

## Tool Usage by Agents

### Agent-Tool Binding

Tools are associated with agents through the `ToolBinding` configuration in the agent setup. When an agent is configured, users can select which tools it should have access to.

```mermaid
graph LR
    subgraph "Agent Configuration"
        AgentMetadata["Agent Metadata"]
        ToolSelection["Tool Selection<br/>Enabled tools only"]
        PromptTemplate["Prompt Template"]
    end
    
    subgraph "Runtime"
        AgentCreator["AgentCreator.create_agent()"]
        AgentInstance["Agent Instance<br/>With tool bindings"]
    end
    
    subgraph "Execution"
        LLM["LLM Generation"]
        ToolInvocation["Tool Invocation<br/>External API calls"]
        ToolResponse["Tool Response"]
    end
    
    AgentMetadata --> AgentCreator
    ToolSelection --> AgentCreator
    PromptTemplate --> AgentCreator
    
    AgentCreator --> AgentInstance
    AgentInstance --> LLM
    LLM --> ToolInvocation
    ToolInvocation --> ToolResponse
    ToolResponse --> LLM
```

**Diagram: Agent-Tool Integration Flow**

### Tool Call Execution

During answer generation, when an LLM decides to invoke a tool:

1. LLM generates a tool call request with function name and arguments
2. Agent executor validates the tool is enabled for this agent
3. Tool credentials are retrieved from MongoDB
4. External API call is made to the MCP server
5. Tool response is returned to the LLM
6. LLM incorporates the result into its answer

Tool calls are streamed to the frontend as a separate event type:

```javascript
// Streaming event: tool_calls
{
  type: "tool_calls",
  tool_calls: [
    {
      name: "github_search",
      arguments: { query: "react hooks" },
      response: { /* tool result */ }
    }
  ]
}
```

Sources: [application/worker.py:198-199]()

---

## Tool Call Display in UI

Tool invocations are displayed in the conversation interface within an expandable accordion.

### ConversationBubble Tool Display

```mermaid
graph TB
    subgraph "ConversationBubble Structure"
        QuestionText["Question Text"]
        ThoughtSection["Thought Section<br/>Collapsible reasoning"]
        ToolCallsAccordion["Tool Calls Accordion<br/>Expandable list"]
        SourcesSection["Sources Section<br/>Citations"]
        AnswerText["Answer Text<br/>Markdown rendered"]
    end
    
    subgraph "Tool Call Item"
        ToolName["Tool Name"]
        ToolArguments["Arguments JSON<br/>Formatted display"]
        ToolResponse["Response Data<br/>Formatted display"]
    end
    
    QuestionText --> ThoughtSection
    ThoughtSection --> ToolCallsAccordion
    ToolCallsAccordion --> ToolName
    ToolCallsAccordion --> ToolArguments
    ToolCallsAccordion --> ToolResponse
    ToolCallsAccordion --> SourcesSection
    SourcesSection --> AnswerText
```

**Diagram: Tool Call Display Structure**

Tool calls are updated incrementally as they arrive via streaming:

```typescript
// Redux action: Update tool calls
updateToolCalls({
  index: queries.length - 1,
  query: { tool_calls: data.tool_calls }
})
```

The UI displays:
- Tool name with icon
- Input arguments (formatted JSON)
- Tool response/output (formatted)
- Expandable/collapsible sections for long outputs

Sources: [frontend/src/conversation/ConversationTile.tsx (implied)](), [frontend/src/conversation/sharedConversationSlice.ts:75-81]()

---

## Tool Icons and Visual Assets

Each tool has a corresponding SVG icon stored in `/toolIcons/tool_{name}.svg`:

```typescript
<img
  src={`/toolIcons/tool_${tool.name}.svg`}
  alt={`${tool.displayName} icon`}
  className="mr-4 h-5 w-5 shrink-0"
/>
```

These icons are displayed:
- In the ToolsPopup component
- In tool call displays within conversations
- In the settings tools management page

Sources: [frontend/src/components/ToolsPopup.tsx:198-202]()

---

## Tool Settings Page

The full tool management interface is available at `/settings/tools`, providing:

- Complete list of all configured tools
- OAuth authentication management
- Tool creation and deletion
- Detailed configuration editing
- Batch enable/disable operations

The ToolsPopup provides a quick link to this page:

```typescript
<a href="/settings/tools" className="text-purple-30">
  {t('settings.tools.manageTools')}
  <img src={RedirectIcon} alt="Go to tools" />
</a>
```

Sources: [frontend/src/components/ToolsPopup.tsx:230-242]()

---

## Task Status Polling

Since OAuth authentication and tool operations are asynchronous, the frontend polls for task completion:

```mermaid
graph LR
    InitTask["Initiate Task<br/>Returns task_id"]
    PollStatus["Poll Task Status<br/>GET /api/task_status"]
    CheckStatus{"Status?"}
    Continue["Continue Polling<br/>2-second interval"]
    Success["Display Success"]
    Failure["Display Error"]
    
    InitTask --> PollStatus
    PollStatus --> CheckStatus
    CheckStatus -->|PENDING| Continue
    CheckStatus -->|PROGRESS| Continue
    CheckStatus -->|SUCCESS| Success
    CheckStatus -->|FAILURE| Failure
    Continue --> PollStatus
```

**Diagram: Asynchronous Task Polling Pattern**

This pattern is used for:
- MCP OAuth authentication (`mcp_oauth_task`)
- Tool configuration updates
- Any long-running tool operations

Sources: [application/api/user/tasks.py:109-112]()

---

## Security Considerations

### OAuth Token Storage

- OAuth tokens are stored encrypted in MongoDB
- Tokens are scoped to individual users
- Refresh tokens enable long-term access without re-authentication

### Tool Access Control

- Tools are user-scoped; users cannot access others' tools
- Tool status (enabled/disabled) is enforced at execution time
- Agents can only invoke tools that are both enabled and bound to the agent

### Authentication Middleware

All tool management endpoints require authentication:

```python
# Authentication required for tool operations
@authenticate_request
def create_tool():
    # Tool creation logic
```

Sources: [application/api/user/routes.py:16]()

---

## Summary

DocsGPT's MCP tool integration system provides:

1. **Flexible Tool Management**: CRUD operations for external tools with OAuth 2.0 authentication
2. **User Control**: Enable/disable tools without deletion, search and filter capabilities
3. **Agent Integration**: Tools are bound to specific agents and invoked during answer generation
4. **Rich UI**: Tool selection popups, tool call displays, and comprehensive settings pages
5. **Asynchronous Processing**: Background workers handle OAuth flows and long-running operations
6. **Security**: User-scoped tools, encrypted token storage, and authentication enforcement

The system bridges DocsGPT's AI agents with external capabilities, enabling sophisticated multi-step workflows that combine document retrieval, LLM reasoning, and external tool invocations.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



This document provides a comprehensive reference for all HTTP API endpoints exposed by the DocsGPT backend. The API is organized into functional blueprints that handle user management, conversation processing, document ingestion, agent configuration, and more. All endpoints accept and return JSON unless otherwise specified.

For information about LLM provider integration and configuration, see [LLM Configuration](#4.2). For details on authentication mechanisms and JWT token management, see [Authentication and Authorization](#6.3).

---

## API Architecture Overview

The DocsGPT API is structured as a Flask application with multiple blueprints, each handling a specific functional domain. The main blueprints are registered in [application/api/user/routes.py:1-49]().

```mermaid
graph TB
    subgraph "Flask Application"
        API["API Base<br/>/api"]
    end
    
    subgraph "User Blueprint Namespaces"
        AnalyticsNS["analytics_ns<br/>Analytics & Metrics"]
        AttachmentsNS["attachments_ns<br/>Chat Attachments"]
        ConversationsNS["conversations_ns<br/>Conversation CRUD"]
        AgentsNS["agents_ns<br/>Agent Management"]
        AgentsSharingNS["agents_sharing_ns<br/>Agent Sharing"]
        AgentsWebhooksNS["agents_webhooks_ns<br/>Agent Webhooks"]
        PromptsNS["prompts_ns<br/>Prompt Templates"]
        SharingNS["sharing_ns<br/>Conversation Sharing"]
        SourcesNS["sources_ns<br/>Document Sources"]
        SourcesChunksNS["sources_chunks_ns<br/>Chunk Management"]
        SourcesUploadNS["sources_upload_ns<br/>Document Upload"]
        ToolsNS["tools_ns<br/>Tool Management"]
        ToolsMCPNS["tools_mcp_ns<br/>MCP Integration"]
    end
    
    subgraph "Other Blueprints"
        InternalBP["internal<br/>Internal Endpoints"]
        AnswerBP["answer<br/>Question Answering"]
    end
    
    API --> AnalyticsNS
    API --> AttachmentsNS
    API --> ConversationsNS
    API --> AgentsNS
    API --> AgentsSharingNS
    API --> AgentsWebhooksNS
    API --> PromptsNS
    API --> SharingNS
    API --> SourcesNS
    API --> SourcesChunksNS
    API --> SourcesUploadNS
    API --> ToolsNS
    API --> ToolsMCPNS
    API --> InternalBP
    API --> AnswerBP
```

**Sources:** [application/api/user/routes.py:1-49]()

---

## Endpoint Organization

The following table maps functional areas to their corresponding endpoint prefixes and namespaces:

| Functional Area | Endpoint Prefix | Namespace | Description |
|----------------|----------------|-----------|-------------|
| Configuration | `/api/config` | - | System configuration retrieval |
| Authentication | `/api/generate_token` | - | JWT token generation |
| Agents | `/api/*_agent*` | `agents_ns`, `agents_sharing_ns`, `agents_webhooks_ns` | Agent CRUD, sharing, and webhook management |
| Sources | `/api/sources*` | `sources_ns`, `sources_chunks_ns`, `sources_upload_ns` | Document sources, chunks, and upload |
| Prompts | `/api/*_prompt*` | `prompts_ns` | Prompt template management |
| Tools | `/api/*_tool*`, `/api/mcp_server/*` | `tools_ns`, `tools_mcp_ns` | Tool and MCP server management |
| Conversations | `/api/*_conversation*`, `/api/share*` | `conversations_ns`, `sharing_ns` | Conversation CRUD and sharing |
| Answer | `/api/answer`, `/stream` | `answer` blueprint | Question answering with streaming |
| Analytics | `/api/get_*_analytics` | `analytics_ns` | Usage analytics and metrics |
| Logs | `/api/get_user_logs` | `analytics_ns` | User activity logs |
| Attachments | `/api/store_attachment` | `attachments_ns` | Chat file attachments |
| Internal | `/api/upload_index`, `/api/download` | `internal` blueprint | Internal worker communication |

**Sources:** [frontend/src/api/endpoints.ts:1-84]()

---

## Common Request/Response Patterns

### Authentication Header

Most endpoints require JWT authentication. The token must be included in the request headers:

```
Authorization: Bearer <jwt_token>
```

The authentication is validated by middleware that checks the JWT signature and extracts user information. See [Authentication and Authorization](#6.3) for details on token generation and validation.

**Sources:** [frontend/src/api/services/userService.ts:1-137]()

### Standard Response Format

Successful responses typically return:
- **200 OK**: Request succeeded with data
- **201 Created**: Resource created successfully

Error responses include:
- **400 Bad Request**: Invalid parameters
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server-side error

### Pagination Pattern

Endpoints that return lists support pagination with query parameters:
- `page`: Page number (1-indexed)
- `per_page`: Items per page
- Response includes: `page`, `per_page`, `total`, `items`

**Sources:** [frontend/src/api/endpoints.ts:43-52]()

---

## Configuration Endpoints

### GET /api/config

Retrieves system configuration including available LLM providers, embeddings models, and feature flags.

**Authentication:** Not required

**Response:**
```json
{
  "api_key_set": true,
  "llm_provider": "openai",
  "llm_name": "gpt-4",
  "embeddings_name": "text-embedding-ada-002",
  "auth_type": "session_jwt",
  "available_llms": [...],
  "available_embeddings": [...]
}
```

**Sources:** [frontend/src/api/endpoints.ts:3](), [frontend/src/api/services/userService.ts:6]()

### GET /api/generate_token

Generates a new JWT token for authentication. Used in simple_jwt mode.

**Authentication:** Not required (in simple_jwt mode)

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Sources:** [frontend/src/api/endpoints.ts:4](), [frontend/src/api/services/userService.ts:7-8]()

---

## Agent Endpoints

Agent endpoints handle the creation, configuration, and management of AI agents. Agents encapsulate prompts, sources, tools, and retriever settings.

```mermaid
graph LR
    subgraph "Agent Lifecycle"
        Create["POST /api/create_agent"]
        Get["GET /api/get_agent"]
        Update["PUT /api/update_agent/{id}"]
        Delete["DELETE /api/delete_agent"]
        List["GET /api/get_agents"]
    end
    
    subgraph "Agent Features"
        Pin["POST /api/pin_agent"]
        Share["PUT /api/share_agent"]
        Adopt["POST /api/adopt_agent"]
        Webhook["GET /api/agent_webhook"]
    end
    
    Create --> Get
    Get --> Update
    Update --> Delete
    List --> Pin
    Get --> Share
    Share --> Adopt
    Get --> Webhook
```

**Sources:** [frontend/src/api/endpoints.ts:10-23]()

### POST /api/create_agent

Creates a new agent with specified configuration.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `name` (string): Agent name
- `description` (string): Agent description
- `prompt_id` (string): Associated prompt template ID
- `source` (string, optional): Source document ID
- `model` (string): LLM model identifier
- `chunks` (integer): Number of chunks to retrieve
- `retriever` (string): Retriever type (e.g., "classic")
- `avatar` (file, optional): Agent avatar image

**Response:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "Technical Support Agent",
  "status": "created"
}
```

**Sources:** [frontend/src/api/endpoints.ts:12](), [frontend/src/api/services/userService.ts:23-24]()

### GET /api/get_agent

Retrieves a single agent's configuration.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Technical Support Agent",
  "description": "Helps with technical questions",
  "prompt_id": "default",
  "source": {"$ref": "sources", "$id": "..."},
  "model": "gpt-4",
  "chunks": 2,
  "retriever": "classic",
  "avatar": "path/to/avatar.png",
  "user": "local"
}
```

**Sources:** [frontend/src/api/endpoints.ts:10](), [frontend/src/api/services/userService.ts:19-20]()

### GET /api/get_agents

Lists all agents for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Agent 1",
    "description": "...",
    ...
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:11](), [frontend/src/api/services/userService.ts:21-22]()

### PUT /api/update_agent/{agent_id}

Updates an existing agent's configuration.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Path Parameters:**
- `agent_id` (string): Agent ID to update

**Request Body:** Same fields as `create_agent`

**Response:**
```json
{
  "success": true,
  "message": "Agent updated"
}
```

**Sources:** [frontend/src/api/endpoints.ts:13](), [frontend/src/api/services/userService.ts:25-30]()

### DELETE /api/delete_agent

Deletes an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:14](), [frontend/src/api/services/userService.ts:31-32]()

### POST /api/pin_agent

Toggles the pinned status of an agent (for quick access in navigation).

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "pinned": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:16](), [frontend/src/api/services/userService.ts:35-36]()

### GET /api/pinned_agents

Lists all pinned agents for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Pinned Agent",
    ...
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:15](), [frontend/src/api/services/userService.ts:33-34]()

### PUT /api/share_agent

Creates or updates a shared public link for an agent.

**Authentication:** Required

**Request Body:**
```json
{
  "agent_id": "507f1f77bcf86cd799439011",
  "is_promptable": false
}
```

**Response:**
```json
{
  "token": "abc123xyz",
  "url": "https://example.com/shared/agent/abc123xyz"
}
```

**Sources:** [frontend/src/api/endpoints.ts:19](), [frontend/src/api/services/userService.ts:41-42]()

### GET /api/shared_agent

Retrieves a shared agent by its public token (no authentication required).

**Authentication:** Not required

**Query Parameters:**
- `token` (string): Shared agent token

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Shared Agent",
  "description": "Public agent",
  "is_promptable": true,
  ...
}
```

**Sources:** [frontend/src/api/endpoints.ts:17](), [frontend/src/api/services/userService.ts:37-38]()

### GET /api/shared_agents

Lists all agents that the authenticated user has shared publicly.

**Authentication:** Required

**Response:**
```json
[
  {
    "agent_id": "507f1f77bcf86cd799439011",
    "token": "abc123xyz",
    "is_promptable": false,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:18](), [frontend/src/api/services/userService.ts:39-40]()

### DELETE /api/remove_shared_agent

Removes public sharing for an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:20](), [frontend/src/api/services/userService.ts:43-44]()

### GET /api/template_agents

Lists pre-configured template agents that can be adopted.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "template_001",
    "name": "Customer Support Template",
    "description": "Pre-configured for customer support",
    "is_template": true,
    ...
  }
]
```

**Sources:** [frontend/src/api/endpoints.ts:21](), [frontend/src/api/services/userService.ts:45-46]()

### POST /api/adopt_agent

Creates a personal copy of a template or shared agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID to adopt

**Response:**
```json
{
  "new_agent_id": "507f1f77bcf86cd799439012",
  "message": "Agent adopted successfully"
}
```

**Sources:** [frontend/src/api/endpoints.ts:22](), [frontend/src/api/services/userService.ts:47-48]()

### GET /api/agent_webhook

Retrieves the webhook configuration for an agent.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Agent ID

**Response:**
```json
{
  "webhook_url": "https://api.example.com/webhook/agent/507f1f77bcf86cd799439011",
  "webhook_secret": "secret_key_here"
}
```

**Sources:** [frontend/src/api/endpoints.ts:23](), [frontend/src/api/services/userService.ts:49-50]()

---

## Source Management Endpoints

Source endpoints handle document upload, organization, and chunk management. Documents are ingested asynchronously via Celery tasks.

```mermaid
graph TB
    subgraph "Document Upload Flow"
        List["GET /api/sources"]
        Upload["POST /api/upload (local file)"]
        Remote["POST /api/remote (web/URL)"]
        Connector["POST /api/connectors/* (cloud)"]
    end
    
    subgraph "Processing"
        Task["Celery ingest_task"]
        Status["GET /api/task_status"]
        Index["POST /api/upload_index (internal)"]
    end
    
    subgraph "Post-Processing"
        Chunks["GET /api/get_chunks"]
        Structure["GET /api/directory_structure"]
        Delete["GET /api/delete_old"]
        Sync["POST /api/manage_sync"]
    end
    
    Upload --> Task
    Remote --> Task
    Connector --> Task
    Task --> Status
    Task --> Index
    Index --> List
    List --> Chunks
    List --> Structure
    List --> Delete
    List --> Sync
```

**Sources:** [application/worker.py:218-361](), [application/api/internal/routes.py:36-128]()

### GET /api/sources

Lists all document sources for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Documentation",
    "type": "local",
    "date": "2024-01-01T00:00:00Z",
    "tokens": 50000,
    "retriever": "classic",
    "file_path": "uploads/user123/docs"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:5](), [frontend/src/api/services/userService.ts:9-10]()

### GET /api/sources/paginated

Lists document sources with pagination support.

**Authentication:** Required

**Query Parameters:**
- `page` (integer): Page number (default: 1)
- `per_page` (integer): Items per page (default: 10)

**Response:**
```json
{
  "page": 1,
  "per_page": 10,
  "total": 45,
  "sources": [...]
}
```

**Sources:** [frontend/src/api/endpoints.ts:6](), [frontend/src/api/services/userService.ts:11-12]()

### GET /api/delete_old

Deletes a document source and all associated chunks.

**Authentication:** Required

**Query Parameters:**
- `source_id` (string): Source ID to delete

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:29](), [frontend/src/api/services/userService.ts:61-62]()

### GET /api/task_status

Polls the status of an asynchronous task (e.g., document ingestion).

**Authentication:** Required

**Query Parameters:**
- `task_id` (string): Celery task ID

**Response:**
```json
{
  "state": "PROGRESS",
  "current": 75,
  "status": "Processing chunks"
}
```

**Sources:** [frontend/src/api/endpoints.ts:30](), [frontend/src/api/services/userService.ts:63-64](), [application/api/user/tasks.py:1-113]()

### POST /api/manage_sync

Configures or triggers synchronization for remote sources.

**Authentication:** Required

**Request Body:**
```json
{
  "source_id": "507f1f77bcf86cd799439011",
  "sync_frequency": "daily"
}
```

**Response:**
```json
{
  "success": true,
  "next_sync": "2024-01-02T00:00:00Z"
}
```

**Sources:** [frontend/src/api/endpoints.ts:35](), [frontend/src/api/services/userService.ts:73-74]()

### POST /api/connectors/sync

Manually triggers synchronization for a connector source.

**Authentication:** Required

**Request Body:**
```json
{
  "source_id": "507f1f77bcf86cd799439011",
  "session_token": "google_drive_token",
  "provider": "google_drive"
}
```

**Response:**
```json
{
  "task_id": "abc123",
  "status": "started"
}
```

**Sources:** [frontend/src/api/endpoints.ts:42](), [frontend/src/api/services/userService.ts:119-134]()

---

## Chunk Management Endpoints

Chunk endpoints provide CRUD operations on individual document chunks within a source.

### GET /api/get_chunks

Retrieves chunks for a document source with pagination and filtering.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID
- `page` (integer): Page number
- `per_page` (integer): Chunks per page
- `path` (string, optional): Filter by file path
- `search` (string, optional): Search term

**Response:**
```json
{
  "page": 1,
  "per_page": 5,
  "total": 123,
  "chunks": [
    {
      "doc_id": "chunk_001",
      "text": "This is the chunk content...",
      "metadata": {
        "source": "docs/intro.md",
        "title": "Introduction",
        "token_count": 150
      }
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:43-52](), [frontend/src/api/services/userService.ts:87-98](), [frontend/src/components/Chunks.tsx:139-168]()

### POST /api/add_chunk

Adds a new chunk to a document source.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "text": "New chunk content...",
  "metadata": {
    "source": "docs/new.md",
    "title": "New Section"
  }
}
```

**Response:**
```json
{
  "doc_id": "chunk_new",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:53](), [frontend/src/api/services/userService.ts:99-100](), [frontend/src/components/Chunks.tsx:170-200]()

### DELETE /api/delete_chunk

Deletes a specific chunk from a document source.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID
- `chunk_id` (string): Chunk ID to delete

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:54-55](), [frontend/src/api/services/userService.ts:101-106](), [frontend/src/components/Chunks.tsx:238-252]()

### PUT /api/update_chunk

Updates an existing chunk's content and metadata.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "chunk_id": "chunk_001",
  "text": "Updated chunk content...",
  "metadata": {
    "title": "Updated Title"
  }
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:56](), [frontend/src/api/services/userService.ts:107-108](), [frontend/src/components/Chunks.tsx:202-236]()

### GET /api/directory_structure

Retrieves the hierarchical directory structure for a document source.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Source ID

**Response:**
```json
{
  "docs": {
    "type": "directory",
    "intro.md": {
      "type": "file",
      "size_bytes": 1024,
      "token_count": 150
    },
    "guides": {
      "type": "directory",
      "setup.md": {
        "type": "file",
        "size_bytes": 2048,
        "token_count": 300
      }
    }
  }
}
```

**Sources:** [frontend/src/api/endpoints.ts:58-59](), [frontend/src/api/services/userService.ts:109-110]()

### POST /api/manage_source_files

Manages files within a source (add, delete, rename operations).

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `source_id` (string): Source ID
- `operation` (string): "add", "delete", or "rename"
- `path` (string): Target file path
- `file` (file, for "add" operation)
- `new_path` (string, for "rename" operation)

**Response:**
```json
{
  "success": true,
  "message": "File added successfully"
}
```

**Sources:** [frontend/src/api/endpoints.ts:60](), [frontend/src/api/services/userService.ts:111-112]()

---

## Prompt Management Endpoints

Prompt endpoints manage system prompt templates that define agent behavior.

### GET /api/get_prompts

Lists all prompt templates for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "prompt_001",
    "name": "Technical Support",
    "content": "You are a helpful technical support assistant...",
    "user": "local"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:24](), [frontend/src/api/services/userService.ts:51-52]()

### GET /api/get_single_prompt

Retrieves a single prompt template by ID.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Prompt ID

**Response:**
```json
{
  "_id": "prompt_001",
  "name": "Technical Support",
  "content": "You are a helpful technical support assistant...",
  "user": "local"
}
```

**Sources:** [frontend/src/api/endpoints.ts:28](), [frontend/src/api/services/userService.ts:59-60]()

### POST /api/create_prompt

Creates a new prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "name": "Customer Service",
  "content": "You are a friendly customer service agent..."
}
```

**Response:**
```json
{
  "id": "prompt_002",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:25](), [frontend/src/api/services/userService.ts:53-54]()

### POST /api/update_prompt

Updates an existing prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "prompt_001",
  "name": "Updated Name",
  "content": "Updated prompt content..."
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:27](), [frontend/src/api/services/userService.ts:57-58]()

### POST /api/delete_prompt

Deletes a prompt template.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "prompt_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:26](), [frontend/src/api/services/userService.ts:55-56]()

---

## Conversation Endpoints

Conversation endpoints handle chat history, question answering, and conversation sharing.

```mermaid
graph LR
    subgraph "Answer Generation"
        Question["POST /api/answer<br/>or /stream"]
        Streaming["Server-Sent Events<br/>EventSource"]
    end
    
    subgraph "Conversation Management"
        List["GET /api/get_conversations"]
        Get["GET /api/get_single_conversation"]
        Update["POST /api/update_conversation_name"]
        Delete["DELETE /api/delete_conversation"]
        DeleteAll["DELETE /api/delete_all_conversations"]
    end
    
    subgraph "Feedback & Sharing"
        Feedback["POST /api/feedback"]
        Share["POST /api/share"]
        GetShared["GET /api/shared_conversation/{id}"]
    end
    
    Question --> Streaming
    Streaming --> Feedback
    Question --> List
    List --> Get
    Get --> Update
    Get --> Delete
    List --> DeleteAll
    Get --> Share
    Share --> GetShared
```

**Sources:** [frontend/src/api/endpoints.ts:66-80]()

### POST /api/answer

Submits a question and receives an AI-generated answer. Supports both standard and streaming responses.

**Authentication:** Required (or shared conversation authentication)

**Request Body:**
```json
{
  "question": "How do I install DocsGPT?",
  "history": [
    {"prompt": "Previous question", "response": "Previous answer"}
  ],
  "conversation_id": "507f1f77bcf86cd799439011",
  "agent_id": "agent_001",
  "sources": ["source_001"],
  "attachments": ["attachment_001"]
}
```

**Response (non-streaming):**
```json
{
  "answer": "To install DocsGPT, follow these steps...",
  "sources": [
    {
      "title": "Installation Guide",
      "text": "Excerpt from source...",
      "source": "docs/install.md"
    }
  ],
  "conversation_id": "507f1f77bcf86cd799439011",
  "query_id": "query_001"
}
```

**Response (streaming via /stream):** Server-Sent Events with types:
- `id`: Query ID
- `thought`: Reasoning process
- `source`: Retrieved document excerpts
- `tool_calls`: External tool invocations
- `answer`: Incremental answer text
- `error`: Error message
- `end`: Stream termination

**Sources:** [frontend/src/api/endpoints.ts:67-68]()

### GET /api/get_conversations

Lists all conversations for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Installation Questions",
    "date": "2024-01-01T00:00:00Z",
    "query_count": 5
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:72]()

### GET /api/get_single_conversation

Retrieves a specific conversation with all queries and responses.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Conversation ID

**Response:**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "name": "Installation Questions",
  "queries": [
    {
      "query_id": "query_001",
      "prompt": "How do I install?",
      "response": "To install...",
      "sources": [...],
      "feedback": "positive"
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:71]()

### POST /api/update_conversation_name

Updates the name of a conversation.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "name": "New Conversation Name"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:79]()

### DELETE /api/delete_conversation

Deletes a specific conversation.

**Authentication:** Required

**Query Parameters:**
- `id` (string): Conversation ID

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:77]()

### DELETE /api/delete_all_conversations

Deletes all conversations for the authenticated user.

**Authentication:** Required

**Response:**
```json
{
  "success": true,
  "deleted_count": 15
}
```

**Sources:** [frontend/src/api/endpoints.ts:78]()

### POST /api/share

Creates a public share link for a conversation.

**Authentication:** Required

**Query Parameters:**
- `isPromptable` (boolean): Whether viewers can ask follow-up questions

**Request Body:**
```json
{
  "conversation_id": "507f1f77bcf86cd799439011"
}
```

**Response:**
```json
{
  "identifier": "abc123xyz",
  "url": "https://example.com/share/abc123xyz"
}
```

**Sources:** [frontend/src/api/endpoints.ts:73-74]()

### GET /api/shared_conversation/{identifier}

Retrieves a shared conversation (no authentication required).

**Authentication:** Not required

**Path Parameters:**
- `identifier` (string): Share identifier

**Response:**
```json
{
  "conversation": {
    "name": "Shared Conversation",
    "queries": [...]
  },
  "is_promptable": true,
  "agent_id": "agent_001"
}
```

**Sources:** [frontend/src/api/endpoints.ts:75-76]()

### POST /api/feedback

Submits user feedback (positive/negative) for a specific query response.

**Authentication:** Required

**Request Body:**
```json
{
  "query_id": "query_001",
  "feedback": "positive",
  "comment": "Very helpful!"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:70]()

### POST /api/search

Performs a search across document sources without generating a full answer.

**Authentication:** Required

**Request Body:**
```json
{
  "question": "installation",
  "sources": ["source_001"]
}
```

**Response:**
```json
{
  "results": [
    {
      "title": "Installation Guide",
      "text": "Excerpt...",
      "source": "docs/install.md",
      "score": 0.95
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:69]()

---

## Tool Management Endpoints

Tool endpoints manage external capabilities that agents can invoke, including MCP (Model Context Protocol) server integration.

### GET /api/available_tools

Lists all available tool types that can be created.

**Authentication:** Required

**Response:**
```json
[
  {
    "type": "web_search",
    "name": "Web Search",
    "description": "Search the internet for information"
  },
  {
    "type": "calculator",
    "name": "Calculator",
    "description": "Perform mathematical calculations"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:36](), [frontend/src/api/services/userService.ts:75-76]()

### GET /api/get_tools

Lists all tools configured by the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "tool_001",
    "type": "web_search",
    "name": "Google Search",
    "config": {...},
    "status": "enabled",
    "user": "local"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:37](), [frontend/src/api/services/userService.ts:77-78]()

### POST /api/create_tool

Creates a new tool instance.

**Authentication:** Required

**Request Body:**
```json
{
  "type": "web_search",
  "name": "My Search Tool",
  "config": {
    "api_key": "...",
    "max_results": 5
  }
}
```

**Response:**
```json
{
  "id": "tool_002",
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:38](), [frontend/src/api/services/userService.ts:79-80]()

### POST /api/update_tool_status

Enables or disables a tool.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001",
  "status": "disabled"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:39](), [frontend/src/api/services/userService.ts:81-82]()

### POST /api/update_tool

Updates a tool's configuration.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001",
  "name": "Updated Name",
  "config": {
    "max_results": 10
  }
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:40](), [frontend/src/api/services/userService.ts:83-84]()

### POST /api/delete_tool

Deletes a tool.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "tool_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:41](), [frontend/src/api/services/userService.ts:85-86]()

### POST /api/mcp_server/test

Tests connection to an MCP server.

**Authentication:** Required

**Request Body:**
```json
{
  "server_url": "https://mcp.example.com",
  "auth_config": {...}
}
```

**Response:**
```json
{
  "success": true,
  "available_tools": ["tool_a", "tool_b"]
}
```

**Sources:** [frontend/src/api/endpoints.ts:61](), [frontend/src/api/services/userService.ts:113-114]()

### POST /api/mcp_server/save

Saves MCP server configuration (may initiate OAuth flow).

**Authentication:** Required

**Request Body:**
```json
{
  "server_url": "https://mcp.example.com",
  "auth_type": "oauth2",
  "auth_config": {...}
}
```

**Response:**
```json
{
  "success": true,
  "task_id": "oauth_task_123",
  "oauth_url": "https://oauth.example.com/authorize"
}
```

**Sources:** [frontend/src/api/endpoints.ts:62](), [frontend/src/api/services/userService.ts:115-116]()

### GET /api/mcp_server/oauth_status/{task_id}

Polls OAuth completion status for MCP server setup.

**Authentication:** Required

**Path Parameters:**
- `task_id` (string): OAuth task ID

**Response:**
```json
{
  "state": "SUCCESS",
  "status": "OAuth completed",
  "server_id": "mcp_001"
}
```

**Sources:** [frontend/src/api/endpoints.ts:63-64](), [frontend/src/api/services/userService.ts:117-118]()

---

## Analytics and Logging Endpoints

Analytics endpoints provide insights into system usage, token consumption, and user feedback.

### POST /api/get_message_analytics

Retrieves message volume analytics over a time period.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "granularity": "daily"
}
```

**Response:**
```json
{
  "data": [
    {"date": "2024-01-01", "count": 42},
    {"date": "2024-01-02", "count": 38},
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:31](), [frontend/src/api/services/userService.ts:65-66]()

### POST /api/get_token_analytics

Retrieves token usage analytics.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response:**
```json
{
  "total_tokens": 1500000,
  "prompt_tokens": 750000,
  "completion_tokens": 750000,
  "by_model": {
    "gpt-4": 1000000,
    "gpt-3.5-turbo": 500000
  }
}
```

**Sources:** [frontend/src/api/endpoints.ts:32](), [frontend/src/api/services/userService.ts:67-68]()

### POST /api/get_feedback_analytics

Retrieves user feedback statistics.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response:**
```json
{
  "total_feedback": 100,
  "positive": 85,
  "negative": 15,
  "feedback_rate": 0.65
}
```

**Sources:** [frontend/src/api/endpoints.ts:33](), [frontend/src/api/services/userService.ts:69-70]()

### POST /api/get_user_logs

Retrieves user activity logs with filtering.

**Authentication:** Required

**Request Body:**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "log_type": "query",
  "page": 1,
  "per_page": 50
}
```

**Response:**
```json
{
  "page": 1,
  "per_page": 50,
  "total": 234,
  "logs": [
    {
      "timestamp": "2024-01-15T10:30:00Z",
      "type": "query",
      "message": "User asked: How to install?",
      "metadata": {...}
    },
    ...
  ]
}
```

**Sources:** [frontend/src/api/endpoints.ts:34](), [frontend/src/api/services/userService.ts:71-72]()

---

## API Key Endpoints

API key endpoints manage programmatic access tokens scoped to specific agents and sources.

### GET /api/get_api_keys

Lists all API keys for the authenticated user.

**Authentication:** Required

**Response:**
```json
[
  {
    "_id": "key_001",
    "name": "Production Key",
    "key": "dgpt_abc123...",
    "agent_id": "agent_001",
    "source_ids": ["source_001", "source_002"],
    "created_at": "2024-01-01T00:00:00Z",
    "last_used": "2024-01-15T10:30:00Z"
  },
  ...
]
```

**Sources:** [frontend/src/api/endpoints.ts:7](), [frontend/src/api/services/userService.ts:13-14]()

### POST /api/create_api_key

Creates a new API key.

**Authentication:** Required

**Request Body:**
```json
{
  "name": "Development Key",
  "agent_id": "agent_001",
  "source_ids": ["source_001"]
}
```

**Response:**
```json
{
  "key": "dgpt_xyz789...",
  "id": "key_002",
  "message": "Save this key, it won't be shown again"
}
```

**Sources:** [frontend/src/api/endpoints.ts:8](), [frontend/src/api/services/userService.ts:15-16]()

### POST /api/delete_api_key

Deletes an API key.

**Authentication:** Required

**Request Body:**
```json
{
  "id": "key_001"
}
```

**Response:**
```json
{
  "success": true
}
```

**Sources:** [frontend/src/api/endpoints.ts:9](), [frontend/src/api/services/userService.ts:17-18]()

---

## Attachment Endpoints

Attachment endpoints handle file uploads for chat messages.

### POST /api/store_attachment

Uploads and processes a file attachment for use in a conversation.

**Authentication:** Required

**Content-Type:** `multipart/form-data`

**Request Body:**
- `file` (file): File to upload
- `metadata` (JSON string, optional): Additional metadata

**Response:**
```json
{
  "attachment_id": "att_001",
  "filename": "document.pdf",
  "token_count": 5000,
  "mime_type": "application/pdf",
  "task_id": "task_123"
}
```

The file is processed asynchronously. Use `/api/task_status` to poll completion.

**Sources:** [frontend/src/api/endpoints.ts:57](), [application/worker.py:807-885](), [application/api/user/tasks.py:41-44]()

---

## Internal Endpoints

Internal endpoints are used for communication between backend services (e.g., Celery workers and Flask app). These are typically not called directly by frontend clients.

### POST /api/upload_index

Called by Celery workers to store processed index files after document ingestion.

**Authentication:** Internal (no JWT required)

**Content-Type:** `multipart/form-data`

**Request Body:**
- `user` (string): User identifier
- `name` (string): Source name
- `tokens` (integer): Total token count
- `retriever` (string): Retriever type
- `id` (string): Source ID
- `type` (string): Source type (local, remote, connector)
- `file_path` (string, optional): File path in storage
- `directory_structure` (JSON string, optional): Directory hierarchy
- `file_faiss` (file, for FAISS): Index file
- `file_pkl` (file, for FAISS): Pickle file

**Response:**
```json
{
  "status": "ok"
}
```

This endpoint updates the `sources` collection in MongoDB with metadata and saves index files to storage.

**Sources:** [application/api/internal/routes.py:36-128](), [application/worker.py:109-145]()

### GET /api/download

Downloads a file from local storage.

**Authentication:** Internal

**Query Parameters:**
- `user` (string): User identifier
- `name` (string): Job name
- `file` (string): Filename

**Response:** File download

**Sources:** [application/api/internal/routes.py:27-33]()

---

## Request Flow Diagram

The following diagram illustrates the typical request flow for a document upload and subsequent query:

```mermaid
sequenceDiagram
    participant Frontend
    participant FlaskAPI as "Flask API<br/>/api"
    participant Redis as "Redis<br/>Celery Broker"
    participant Worker as "Celery Worker"
    participant Mongo as "MongoDB<br/>sources collection"
    participant Storage as "Storage<br/>(Local/S3)"
    participant VectorDB as "Vector Store<br/>(FAISS/etc)"
    
    Note over Frontend,VectorDB: Document Upload Flow
    Frontend->>FlaskAPI: POST /api/upload (multipart)
    FlaskAPI->>Storage: Save file to uploads/
    FlaskAPI->>Redis: Queue ingest_task
    FlaskAPI->>Frontend: task_id
    
    Frontend->>FlaskAPI: GET /api/task_status?task_id=...
    FlaskAPI->>Redis: Check task state
    FlaskAPI->>Frontend: state: PROGRESS, current: 50
    
    Worker->>Redis: Dequeue ingest_task
    Worker->>Storage: Load file
    Worker->>Worker: Parse & chunk documents
    Worker->>Worker: Generate embeddings
    Worker->>VectorDB: Store vectors
    Worker->>FlaskAPI: POST /api/upload_index (internal)
    FlaskAPI->>Storage: Save index files
    FlaskAPI->>Mongo: Update sources collection
    FlaskAPI->>Worker: Response: ok
    Worker->>Redis: Mark task SUCCESS
    
    Frontend->>FlaskAPI: GET /api/task_status?task_id=...
    FlaskAPI->>Redis: Check task state
    FlaskAPI->>Frontend: state: SUCCESS
    
    Note over Frontend,VectorDB: Question Answering Flow
    Frontend->>FlaskAPI: POST /api/answer<br/>{question, sources, agent_id}
    FlaskAPI->>Mongo: Load agent config
    FlaskAPI->>VectorDB: Query for relevant chunks
    VectorDB->>FlaskAPI: Retrieved documents
    FlaskAPI->>FlaskAPI: Construct prompt with context
    FlaskAPI->>Frontend: SSE: source events
    FlaskAPI->>Frontend: SSE: answer (streaming)
    FlaskAPI->>Mongo: Save conversation
    FlaskAPI->>Frontend: SSE: end
```

**Sources:** [application/worker.py:218-361](), [application/api/internal/routes.py:36-128]()

---

## Error Handling Patterns

API endpoints follow consistent error handling patterns:

### Error Response Format

```json
{
  "error": "Error message description",
  "code": "ERROR_CODE",
  "details": {
    "field": "Additional context"
  }
}
```

### Common Error Codes

| HTTP Status | Error Code | Description |
|------------|-----------|-------------|
| 400 | `INVALID_PARAMETERS` | Missing or invalid request parameters |
| 401 | `UNAUTHORIZED` | Missing or invalid authentication token |
| 403 | `FORBIDDEN` | User lacks permission for resource |
| 404 | `NOT_FOUND` | Requested resource does not exist |
| 409 | `CONFLICT` | Resource already exists or state conflict |
| 429 | `RATE_LIMITED` | Too many requests |
| 500 | `INTERNAL_ERROR` | Server-side error |
| 503 | `SERVICE_UNAVAILABLE` | Temporary service disruption |

### Task Error Handling

For asynchronous tasks polled via `/api/task_status`, errors are reported in the response:

```json
{
  "state": "FAILURE",
  "error": "Error message",
  "traceback": "..."
}
```

**Sources:** [application/api/user/tasks.py:15-113]()

---

## Rate Limiting and Quotas

The API may enforce rate limits based on authentication credentials. Rate limit information is included in response headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1704153600
```

When rate limited, the API returns HTTP 429 with a `Retry-After` header indicating when to retry.

---

This API reference provides comprehensive documentation for all DocsGPT backend endpoints. For authentication details, see [Authentication and Authorization](#6.3). For information on frontend integration patterns, see [Frontend Development](#7.2).

---

# Page: User API Endpoints

# User API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/api/endpoints.ts](frontend/src/api/endpoints.ts)
- [frontend/src/api/services/userService.ts](frontend/src/api/services/userService.ts)
- [frontend/src/assets/search.svg](frontend/src/assets/search.svg)
- [frontend/src/components/Chunks.tsx](frontend/src/components/Chunks.tsx)
- [frontend/src/settings/index.tsx](frontend/src/settings/index.tsx)

</details>



## Purpose and Scope

This document describes all User API endpoints in the DocsGPT backend. These endpoints handle configuration, document source management, agent management, prompts, tools, analytics, and other user-scoped operations. All endpoints require authentication except where noted (see [Authentication and Authorization](#6.3) for details).

For conversation-related endpoints (answer generation, feedback, conversation history), see [Conversation API Endpoints](#6.2).

## Namespace Organization

The User API is organized into Flask-RESTX namespaces, each grouping related functionality. The main registration occurs in [application/api/user/routes.py:1-49]().

```mermaid
graph TB
    user["User Blueprint<br/>application/api/user/routes.py"]
    
    analytics["analytics_ns<br/>Analytics endpoints"]
    attachments["attachments_ns<br/>File attachments"]
    conversations["conversations_ns<br/>Conversation management"]
    agents_main["agents_ns<br/>Agent CRUD"]
    agents_sharing["agents_sharing_ns<br/>Agent sharing"]
    agents_webhooks["agents_webhooks_ns<br/>Agent webhooks"]
    prompts["prompts_ns<br/>Prompt templates"]
    sharing["sharing_ns<br/>Conversation sharing"]
    sources_main["sources_ns<br/>Document sources"]
    sources_chunks["sources_chunks_ns<br/>Chunk management"]
    sources_upload["sources_upload_ns<br/>Document ingestion"]
    tools_main["tools_ns<br/>Tool management"]
    tools_mcp["tools_mcp_ns<br/>MCP server integration"]
    
    user --> analytics
    user --> attachments
    user --> conversations
    user --> agents_main
    user --> agents_sharing
    user --> agents_webhooks
    user --> prompts
    user --> sharing
    user --> sources_main
    user --> sources_chunks
    user --> sources_upload
    user --> tools_main
    user --> tools_mcp
```

**Sources:** [application/api/user/routes.py:1-49]()

## Endpoint Overview

```mermaid
graph LR
    subgraph "Configuration"
        config["GET /api/config"]
        token["GET /api/generate_token"]
    end
    
    subgraph "Sources"
        sources["GET /api/sources"]
        sources_pag["GET /api/sources/paginated"]
        delete_src["GET /api/delete_old"]
        chunks["GET /api/get_chunks<br/>POST /api/add_chunk<br/>DELETE /api/delete_chunk<br/>PUT /api/update_chunk"]
        dir_struct["GET /api/directory_structure"]
        sync["POST /api/manage_sync<br/>POST /api/connectors/sync"]
        manage_files["POST /api/manage_source_files"]
    end
    
    subgraph "Agents"
        agents_crud["GET /api/get_agents<br/>GET /api/get_agent<br/>POST /api/create_agent<br/>PUT /api/update_agent<br/>DELETE /api/delete_agent"]
        agents_pin["GET /api/pinned_agents<br/>POST /api/pin_agent"]
        agents_share["GET /api/shared_agents<br/>GET /api/shared_agent<br/>PUT /api/share_agent<br/>DELETE /api/remove_shared_agent"]
        agents_template["GET /api/template_agents<br/>POST /api/adopt_agent"]
        agents_webhook["GET /api/agent_webhook"]
    end
    
    subgraph "Prompts"
        prompts_crud["GET /api/get_prompts<br/>GET /api/get_single_prompt<br/>POST /api/create_prompt<br/>POST /api/update_prompt<br/>POST /api/delete_prompt"]
    end
    
    subgraph "Tools"
        tools_crud["GET /api/available_tools<br/>GET /api/get_tools<br/>POST /api/create_tool<br/>POST /api/update_tool<br/>POST /api/update_tool_status<br/>POST /api/delete_tool"]
        mcp["POST /api/mcp_server/test<br/>POST /api/mcp_server/save<br/>GET /api/mcp_server/oauth_status"]
    end
    
    subgraph "API Keys"
        keys["GET /api/get_api_keys<br/>POST /api/create_api_key<br/>POST /api/delete_api_key"]
    end
    
    subgraph "Analytics & Logs"
        analytics["POST /api/get_message_analytics<br/>POST /api/get_token_analytics<br/>POST /api/get_feedback_analytics"]
        logs["POST /api/get_user_logs"]
    end
    
    subgraph "Tasks & Attachments"
        task["GET /api/task_status"]
        attachment["POST /api/store_attachment"]
    end
```

**Sources:** [frontend/src/api/endpoints.ts:1-84](), [frontend/src/api/services/userService.ts:1-138]()

## Configuration Endpoints

| Endpoint | Method | Purpose | Request | Response |
|----------|--------|---------|---------|----------|
| `/api/config` | GET | Retrieve application configuration including authentication mode, LLM provider, vector store type | None | `{ "auth_mode": string, "llm_provider": string, "vector_store": string, ... }` |
| `/api/generate_token` | GET | Generate a new JWT token (simple_jwt mode only) | None | `{ "token": string }` |

These endpoints provide system-level configuration to the frontend. The `/api/config` endpoint is typically called on application startup to determine authentication requirements and available features.

**Sources:** [frontend/src/api/endpoints.ts:3-4](), [frontend/src/api/services/userService.ts:6-8]()

## Document Sources Endpoints

### Source Listing and Management

| Endpoint | Method | Purpose | Parameters | Response |
|----------|--------|---------|------------|----------|
| `/api/sources` | GET | List all document sources for authenticated user | None | Array of source objects with `_id`, `name`, `type`, `tokens`, `date`, etc. |
| `/api/sources/paginated` | GET | List sources with pagination | `page`, `per_page`, `search` (query params) | `{ "sources": [...], "total": number, "page": number, "per_page": number }` |
| `/api/delete_old` | GET | Delete a document source | `source_id` (query param) | `{ "status": "ok" }` |
| `/api/manage_sync` | POST | Trigger manual sync or update sync frequency | `{ "source_id": string, "sync_frequency": string }` | Task ID for background processing |
| `/api/connectors/sync` | POST | Sync connector-based source (Google Drive, etc.) | `{ "source_id": string, "session_token": string, "provider": string }` | Task ID |
| `/api/directory_structure` | GET | Get directory structure of a source | `id` (query param) | Directory tree with file metadata and token counts |
| `/api/manage_source_files` | POST | Manage files within a source (upload/delete) | FormData with operation details | Task ID or status |

The sources collection in MongoDB stores metadata about each ingested document set. The `type` field indicates whether it's `"local"`, `"crawler"`, `"github"`, `"google_drive"`, etc. The `directory_structure` field contains a nested JSON object representing the file hierarchy with token counts for each file.

**Sources:** [frontend/src/api/endpoints.ts:5-6,29,35,42,58-60](), [frontend/src/api/services/userService.ts:9-12,61-62,73-74,109-112,119-134](), [frontend/src/settings/index.tsx:75-91]()

### Chunk Management

Chunks are the individual text segments stored in the vector database. These endpoints provide CRUD operations for fine-grained control over the knowledge base.

| Endpoint | Method | Purpose | Parameters | Response |
|----------|--------|---------|------------|----------|
| `/api/get_chunks` | GET | Get paginated chunks for a source | `id`, `page`, `per_page`, `path` (optional), `search` (optional) | `{ "chunks": [...], "total": number, "page": number, "per_page": number }` |
| `/api/add_chunk` | POST | Add a new chunk to a source | `{ "id": string, "text": string, "metadata": {...} }` | `{ "status": "ok" }` |
| `/api/delete_chunk` | DELETE | Delete a specific chunk | `id`, `chunk_id` (query params) | `{ "status": "ok" }` |
| `/api/update_chunk` | PUT | Update chunk text and metadata | `{ "id": string, "chunk_id": string, "text": string, "metadata": {...} }` | `{ "status": "ok" }` |

Each chunk object contains:
- `doc_id`: Unique identifier for the chunk
- `text`: The actual text content
- `metadata`: Object with `source`, `title`, `token_count`, etc.

The chunk endpoints interact directly with the vector store implementation. For FAISS, chunks are stored in the index files. For other vector stores (Elasticsearch, Qdrant, etc.), operations are translated to the appropriate backend API calls.

**Sources:** [frontend/src/api/endpoints.ts:43-56](), [frontend/src/api/services/userService.ts:87-108](), [frontend/src/components/Chunks.tsx:139-252]()

## Agent Management Endpoints

### Core Agent Operations

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_agents` | GET | List all agents for user | None | Array of agent objects |
| `/api/get_agent` | GET | Get single agent by ID | `id` (query param) | Agent object with full configuration |
| `/api/create_agent` | POST | Create new agent | FormData with agent config + optional avatar | `{ "_id": string, "name": string, ... }` |
| `/api/update_agent/:agent_id` | PUT | Update existing agent | FormData with updated fields | `{ "_id": string, ... }` |
| `/api/delete_agent` | DELETE | Delete agent | `id` (query param) | `{ "status": "ok" }` |

Agent objects stored in the `agents` MongoDB collection contain:
- `name`, `description`: Basic metadata
- `avatar`: Optional image path
- `model`: LLM model identifier (e.g., `"gpt-4"`, `"gemini-pro"`)
- `source`: DBRef to sources collection (linked knowledge base)
- `prompt_id`: ID of system prompt template
- `tools`: Array of enabled tool IDs
- `chunks`: Number of chunks to retrieve (default: 2)
- `retriever`: Retriever type (`"classic"`, `"duckduck_search"`, etc.)
- `user`: Owner user identifier

**Sources:** [frontend/src/api/endpoints.ts:10-14](), [frontend/src/api/services/userService.ts:19-32]()

### Agent Pinning

```mermaid
graph LR
    pin_state["Agent Pin State<br/>in agents collection"]
    pinned_agents["GET /api/pinned_agents<br/>Returns pinned agent list"]
    toggle["POST /api/pin_agent?id=<br/>Toggle pin status"]
    nav["Navigation Bar<br/>Shows pinned agents"]
    
    pin_state --> pinned_agents
    pinned_agents --> nav
    nav --> toggle
    toggle --> pin_state
```

| Endpoint | Method | Purpose | Parameters | Response |
|----------|--------|---------|------------|----------|
| `/api/pinned_agents` | GET | Get list of pinned agents | None | Array of pinned agent objects |
| `/api/pin_agent` | POST | Toggle agent pin status | `id` (query param) | Updated agent object |

Pinned agents appear in the navigation bar for quick access. The pin status is stored as a boolean field in the agent document.

**Sources:** [frontend/src/api/endpoints.ts:15-16](), [frontend/src/api/services/userService.ts:33-36]()

### Agent Sharing and Templates

```mermaid
graph TB
    personal["Personal Agent<br/>User-owned"]
    shared["Shared Agent<br/>Public token-based access"]
    template["Template Agent<br/>Adoptable configuration"]
    
    share["PUT /api/share_agent<br/>Generate public token"]
    unshare["DELETE /api/remove_shared_agent<br/>Revoke token"]
    get_shared["GET /api/shared_agent?token=<br/>Public access"]
    list_shared["GET /api/shared_agents<br/>User's shared agents"]
    
    list_templates["GET /api/template_agents<br/>Available templates"]
    adopt["POST /api/adopt_agent<br/>Copy to personal"]
    
    personal -->|share| share
    share --> shared
    shared -->|unshare| unshare
    unshare --> personal
    shared --> get_shared
    personal --> list_shared
    
    template --> list_templates
    template -->|adopt| adopt
    adopt --> personal
```

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/shared_agents` | GET | List user's shared agents | None | Array of shared agents with tokens |
| `/api/shared_agent` | GET | Get shared agent by token | `token` (query param) | Agent configuration (public access) |
| `/api/share_agent` | PUT | Share an agent publicly | `{ "agent_id": string, "is_promptable": boolean }` | `{ "token": string, ... }` |
| `/api/remove_shared_agent` | DELETE | Revoke agent sharing | `id` (query param) | `{ "status": "ok" }` |
| `/api/template_agents` | GET | List template agents | None | Array of template agent configurations |
| `/api/adopt_agent` | POST | Adopt template as personal agent | `id` (query param) | New agent object |

Shared agents have a `public_token` field that allows unauthenticated access. The `is_promptable` flag determines whether users can modify the prompt when using the shared agent. Template agents are pre-configured agents that users can adopt into their personal workspace.

**Sources:** [frontend/src/api/endpoints.ts:17-22](), [frontend/src/api/services/userService.ts:37-48]()

### Agent Webhooks

| Endpoint | Method | Purpose | Parameters | Response |
|----------|--------|---------|------------|----------|
| `/api/agent_webhook` | GET | Get webhook URL for agent | `id` (query param) | `{ "webhook_url": string }` |

Agent webhooks enable external systems to trigger agent execution. The webhook URL includes an authentication token. When a POST request is sent to the webhook URL with JSON payload, it triggers the `process_agent_webhook` Celery task defined in [application/api/user/tasks.py:48-50]().

The worker function `agent_webhook_worker` in [application/worker.py:887-925]() handles the execution:
1. Retrieves agent configuration from MongoDB
2. Constructs the agent with `AgentCreator`
3. Creates a retriever with `RetrieverCreator`
4. Executes the agent's `gen()` method with the payload
5. Returns the answer, sources, tool calls, and thought process

**Sources:** [frontend/src/api/endpoints.ts:23](), [frontend/src/api/services/userService.ts:49-50](), [application/api/user/tasks.py:48-50](), [application/worker.py:887-925]()

## Prompt Template Endpoints

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_prompts` | GET | List all prompt templates | None | Array of prompt objects |
| `/api/get_single_prompt` | GET | Get specific prompt | `id` (query param) | Prompt object |
| `/api/create_prompt` | POST | Create new prompt | `{ "name": string, "content": string, "type": string }` | Created prompt object |
| `/api/update_prompt` | POST | Update existing prompt | `{ "id": string, "name": string, "content": string }` | Updated prompt object |
| `/api/delete_prompt` | POST | Delete prompt | `{ "id": string }` | `{ "status": "ok" }` |

Prompt templates are stored in the `prompts` MongoDB collection. Each prompt contains:
- `name`: Display name
- `content`: The actual prompt text with placeholders like `{context}`, `{question}`, `{history}`
- `type`: Either `"default"` (system-provided) or `"custom"` (user-created)
- `user`: Owner identifier

Agents reference prompts via the `prompt_id` field. During answer generation, the prompt is retrieved and populated with context from the retriever and the user's question.

**Sources:** [frontend/src/api/endpoints.ts:24-28](), [frontend/src/api/services/userService.ts:51-60]()

## Tool Management Endpoints

### Tool CRUD Operations

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/available_tools` | GET | List available built-in tools | None | Array of available tool definitions |
| `/api/get_tools` | GET | List user's enabled tools | None | Array of user tool configurations |
| `/api/create_tool` | POST | Enable/configure a tool | `{ "tool_id": string, "config": {...} }` | Created tool object |
| `/api/update_tool` | POST | Update tool configuration | `{ "tool_id": string, "config": {...} }` | Updated tool object |
| `/api/update_tool_status` | POST | Enable/disable tool | `{ "tool_id": string, "enabled": boolean }` | `{ "status": "ok" }` |
| `/api/delete_tool` | POST | Remove tool from user tools | `{ "tool_id": string }` | `{ "status": "ok" }` |

Tools are external capabilities that agents can invoke during answer generation. Built-in tools include DuckDuckGo search, Wikipedia search, and others. User tools are stored in the `tools` MongoDB collection with configuration specific to each user.

**Sources:** [frontend/src/api/endpoints.ts:36-41](), [frontend/src/api/services/userService.ts:75-86]()

### MCP Server Integration

MCP (Model Context Protocol) servers provide OAuth-enabled external tools. The integration flow involves:

```mermaid
sequenceDiagram
    participant Frontend
    participant Backend
    participant CeleryWorker
    participant MCPServer
    participant OAuthProvider
    
    Frontend->>Backend: POST /api/mcp_server/test
    Backend->>CeleryWorker: mcp_oauth_task
    CeleryWorker->>MCPServer: Initialize connection
    MCPServer->>OAuthProvider: Request OAuth flow
    OAuthProvider-->>CeleryWorker: OAuth URL
    CeleryWorker-->>Backend: Task ID + OAuth URL
    Backend-->>Frontend: { task_id, oauth_url }
    
    Frontend->>Frontend: Open OAuth window
    Frontend->>Backend: GET /api/mcp_server/oauth_status/:task_id (polling)
    Backend->>CeleryWorker: Check task status
    CeleryWorker-->>Backend: Status update
    Backend-->>Frontend: { status, progress }
    
    Note over Frontend,OAuthProvider: User completes OAuth in popup
    
    Frontend->>Backend: POST /api/mcp_server/save
    Backend->>Backend: Store MCP config
    Backend-->>Frontend: { status: "ok" }
```

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/mcp_server/test` | POST | Test MCP server connection and initiate OAuth | `{ "server_config": {...} }` | `{ "task_id": string, "oauth_url": string }` |
| `/api/mcp_server/oauth_status/:task_id` | GET | Poll OAuth completion status | None | `{ "status": string, "progress": number, "oauth_url": string }` |
| `/api/mcp_server/save` | POST | Save MCP server configuration | `{ "server_config": {...} }` | `{ "status": "ok" }` |

The OAuth flow uses Celery tasks (`mcp_oauth_task` and `mcp_oauth_status_task`) to handle the asynchronous nature of the OAuth process. The worker functions `mcp_oauth` and `mcp_oauth_status` in [application/worker.py]() manage the OAuth state.

**Sources:** [frontend/src/api/endpoints.ts:61-64](), [frontend/src/api/services/userService.ts:113-118](), [application/api/user/tasks.py:103-113]()

## API Key Endpoints

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_api_keys` | GET | List user's API keys | None | Array of API key objects |
| `/api/create_api_key` | POST | Generate new API key | `{ "name": string, "agent_id": string, "source_id": string }` | `{ "key": string, "name": string, ... }` |
| `/api/delete_api_key` | POST | Revoke API key | `{ "id": string }` | `{ "status": "ok" }` |

API keys enable programmatic access to DocsGPT. Each key is scoped to:
- A specific **agent** (defines the LLM, prompt, and tools to use)
- A specific **source** (defines the knowledge base to query)

API keys are stored in the `api_keys` MongoDB collection with fields:
- `key`: The actual API key string (hashed)
- `name`: User-friendly name
- `user`: Owner identifier
- `agent_id`: Linked agent ID
- `source_id`: Linked source ID
- `created_at`: Timestamp

When authenticating with an API key, the backend validates the key and loads the associated agent and source configuration to process the request.

**Sources:** [frontend/src/api/endpoints.ts:7-9](), [frontend/src/api/services/userService.ts:13-18]()

## Analytics Endpoints

Analytics endpoints provide aggregated statistics about system usage. All endpoints use POST method to allow filtering parameters.

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_message_analytics` | POST | Get message count analytics | `{ "start_date": string, "end_date": string, "granularity": string }` | Time-series data of message counts |
| `/api/get_token_analytics` | POST | Get token usage analytics | `{ "start_date": string, "end_date": string, "granularity": string }` | Time-series data of token consumption |
| `/api/get_feedback_analytics` | POST | Get feedback statistics | `{ "start_date": string, "end_date": string }` | Aggregated like/dislike counts |

The `granularity` parameter accepts values: `"hour"`, `"day"`, `"week"`, `"month"`. Analytics data is computed from the `conversations` collection in MongoDB, aggregating across all conversations for the authenticated user.

**Sources:** [frontend/src/api/endpoints.ts:31-33](), [frontend/src/api/services/userService.ts:65-70]()

## Logs Endpoint

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/get_user_logs` | POST | Retrieve conversation logs | `{ "start_date": string, "end_date": string, "page": number, "per_page": number }` | `{ "logs": [...], "total": number }` |

Logs include detailed conversation history with:
- User questions
- AI responses
- Sources used
- Tool calls made
- Timestamps
- Feedback status

Logs are retrieved from the `conversations` MongoDB collection, filtered by user and date range. Each log entry corresponds to a question-answer pair within a conversation.

**Sources:** [frontend/src/api/endpoints.ts:34](), [frontend/src/api/services/userService.ts:71-72]()

## Task Status Endpoint

| Endpoint | Method | Purpose | Parameters | Response |
|----------|--------|---------|------------|----------|
| `/api/task_status` | GET | Poll Celery task status | `task_id` (query param) | `{ "state": string, "current": number, "status": string, ... }` |

Background tasks (document ingestion, connector sync, re-ingestion, attachment processing, agent webhooks, MCP OAuth) are executed asynchronously via Celery. The frontend polls this endpoint to track progress:

```mermaid
sequenceDiagram
    participant Frontend
    participant FlaskAPI
    participant CeleryWorker
    participant RedisResults
    
    Frontend->>FlaskAPI: POST /api/upload
    FlaskAPI->>CeleryWorker: ingest.delay()
    CeleryWorker->>RedisResults: Store task ID
    FlaskAPI-->>Frontend: { task_id: "abc123" }
    
    loop Poll every 1-2 seconds
        Frontend->>FlaskAPI: GET /api/task_status?task_id=abc123
        FlaskAPI->>RedisResults: Query task state
        RedisResults-->>FlaskAPI: { state: "PROGRESS", current: 50 }
        FlaskAPI-->>Frontend: { state: "PROGRESS", current: 50 }
    end
    
    CeleryWorker->>RedisResults: Update state to SUCCESS
    Frontend->>FlaskAPI: GET /api/task_status?task_id=abc123
    FlaskAPI->>RedisResults: Query task state
    RedisResults-->>FlaskAPI: { state: "SUCCESS", result: {...} }
    FlaskAPI-->>Frontend: { state: "SUCCESS", result: {...} }
```

Task states include:
- `"PENDING"`: Task waiting to start
- `"PROGRESS"`: Task running (includes `current` percentage and `status` message)
- `"SUCCESS"`: Task completed successfully (includes `result` object)
- `"FAILURE"`: Task failed (includes `error` message)

Tasks are defined in [application/api/user/tasks.py:1-113]() and include:
- `ingest`: Local file ingestion
- `ingest_remote`: Remote source ingestion (web crawler, URL)
- `reingest_source_task`: Incremental re-ingestion
- `ingest_connector_task`: Cloud connector ingestion (Google Drive, GitHub, etc.)
- `store_attachment`: Chat attachment processing
- `process_agent_webhook`: Webhook execution
- `mcp_oauth_task`: MCP OAuth flow
- `schedule_syncs`: Periodic sync (daily, weekly, monthly)

**Sources:** [frontend/src/api/endpoints.ts:30](), [frontend/src/api/services/userService.ts:63-64](), [application/api/user/tasks.py:1-113]()

## Attachment Endpoint

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/store_attachment` | POST | Process and store chat attachment | FormData with file | `{ "task_id": string }` |

Chat attachments (files uploaded during a conversation) are processed asynchronously. The workflow:

1. Frontend uploads file via `/api/store_attachment`
2. Backend saves file to storage and triggers `store_attachment` Celery task
3. Worker extracts text content using `SimpleDirectoryReader`
4. Content stored in `attachments` MongoDB collection (not vectorized)
5. During answer generation, attachment content is included in the context

The `attachment_worker` function in [application/worker.py:807-885]() handles processing:
- Reads file content
- Counts tokens (truncates if > 100K tokens)
- Stores in MongoDB with metadata
- Returns attachment ID

Unlike regular document sources, attachments are not chunked or embedded into the vector store. They're included directly in the prompt context when referenced in a conversation.

**Sources:** [frontend/src/api/endpoints.ts:57](), [application/api/user/tasks.py:42-44](), [application/worker.py:807-885]()

## Internal Endpoints

These endpoints are used internally by the Celery workers and are not typically called directly by the frontend.

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/upload_index` | POST | Store index files and source metadata | FormData with index files + metadata | `{ "status": "ok" }` |
| `/api/download` | GET | Download original files | `user`, `name`, `file` (query params) | File download |

The `/api/upload_index` endpoint is called by `upload_index()` in [application/worker.py:109-145]() after document processing completes. It:
1. Saves FAISS index files (for FAISS vector store) or updates other vector stores
2. Stores source metadata in MongoDB `sources` collection
3. Records directory structure and token counts

**Sources:** [application/api/internal/routes.py:27-128](), [application/worker.py:109-145]()

## Authentication Flow

All user endpoints (except shared agent/conversation access) require authentication:

```mermaid
graph LR
    request["API Request<br/>with Authorization header"]
    middleware["authenticate_request()<br/>Validates JWT"]
    decode["Decode JWT token"]
    user_check["Extract user identifier<br/>from token payload"]
    inject["Inject user into<br/>decoded_token"]
    handler["Endpoint handler<br/>with user scope"]
    
    request --> middleware
    middleware --> decode
    decode --> user_check
    user_check --> inject
    inject --> handler
    
    handler --> query["MongoDB query<br/>filtered by user field"]
```

The authentication process:
1. Frontend includes JWT in `Authorization: Bearer <token>` header
2. Backend middleware validates JWT signature
3. User identifier extracted from token's `sub` claim
4. All database queries filtered by user field
5. Resources (agents, sources, prompts, etc.) isolated per user

**Sources:** See [Authentication and Authorization](#6.3) for detailed authentication documentation.

## Request/Response Patterns

### Standard Success Response

Most endpoints return a standard success structure:

```json
{
  "status": "ok",
  "data": { ... }
}
```

For list endpoints:

```json
{
  "items": [...],
  "total": 42,
  "page": 1,
  "per_page": 10
}
```

### Error Response

```json
{
  "error": "Error message",
  "status": "error"
}
```

HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad request (validation error)
- `401`: Unauthorized (missing/invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not found
- `500`: Internal server error

### FormData Endpoints

Some endpoints accept `multipart/form-data` for file uploads:
- `/api/create_agent`: Agent config + optional avatar image
- `/api/update_agent/:agent_id`: Agent config + optional avatar image
- `/api/manage_source_files`: File operations + metadata
- `/api/store_attachment`: Chat attachment file

The frontend uses `apiClient.postFormData()` and `apiClient.putFormData()` from [frontend/src/api/services/userService.ts:24,30,112]() to send these requests.

**Sources:** [frontend/src/api/services/userService.ts:1-138]()

## Usage in Frontend

The frontend abstracts API calls through the `userService` object:

```mermaid
graph LR
    component["React Component"]
    service["userService<br/>frontend/src/api/services/userService.ts"]
    client["apiClient<br/>Wraps fetch with auth"]
    endpoints["endpoints object<br/>URL definitions"]
    backend["Flask Backend"]
    
    component --> service
    service --> client
    service --> endpoints
    client --> backend
    endpoints --> backend
```

Example usage from [frontend/src/settings/index.tsx:75-91]():

```typescript
// Delete a document source
userService
  .deletePath(doc.id ?? '', token)
  .then((response) => {
    if (response.ok) {
      // Update local state
      dispatch(setSourceDocs(updateDocumentsList(documents, index)));
    }
  })
  .catch((error) => console.error(error));
```

The `token` is retrieved from Redux state via `useSelector(selectToken)`. All service methods accept `token` as their final parameter.

**Sources:** [frontend/src/settings/index.tsx:75-91](), [frontend/src/api/services/userService.ts:1-138]()

---

# Page: Conversation API Endpoints

# Conversation API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/worker.py](application/worker.py)
- [frontend/src/assets/sources.svg](frontend/src/assets/sources.svg)
- [frontend/src/components/MessageInput.tsx](frontend/src/components/MessageInput.tsx)
- [frontend/src/components/Sidebar.tsx](frontend/src/components/Sidebar.tsx)
- [frontend/src/components/SourcesPopup.tsx](frontend/src/components/SourcesPopup.tsx)
- [frontend/src/components/ToolsPopup.tsx](frontend/src/components/ToolsPopup.tsx)
- [frontend/src/conversation/ConversationTile.tsx](frontend/src/conversation/ConversationTile.tsx)
- [frontend/src/conversation/SharedConversation.tsx](frontend/src/conversation/SharedConversation.tsx)
- [frontend/src/conversation/sharedConversationSlice.ts](frontend/src/conversation/sharedConversationSlice.ts)
- [frontend/src/modals/ShareConversationModal.tsx](frontend/src/modals/ShareConversationModal.tsx)

</details>



This page documents the HTTP API endpoints related to conversations, including question answering, conversation management, sharing, and feedback submission. These endpoints handle the core interaction between users and the DocsGPT AI system.

For information about authentication and authorization mechanisms, see [Authentication and Authorization](#6.3). For user management endpoints (agents, sources, prompts, tools), see [User API Endpoints](#6.1).

## Overview

The conversation API endpoints are organized into several functional groups:
- **Answer Generation**: Streaming and non-streaming question answering with RAG
- **Conversation Management**: CRUD operations for conversation history
- **Conversation Sharing**: Public and promptable conversation sharing
- **Feedback**: User feedback submission for improving responses

```mermaid
graph TB
    subgraph "Frontend Components"
        MessageInput["MessageInput.tsx<br/>User input collection"]
        ConversationTile["ConversationTile.tsx<br/>Conversation list item"]
        SharedConversation["SharedConversation.tsx<br/>Public conversation view"]
        ShareModal["ShareConversationModal.tsx<br/>Sharing configuration"]
    end
    
    subgraph "Redux State"
        conversationSlice["conversationSlice<br/>queries[], status,<br/>conversationId"]
        sharedSlice["sharedConversationSlice<br/>queries[], identifier,<br/>apiKey"]
    end
    
    subgraph "API Layer - conversations_ns"
        AnswerEndpoint["POST /api/answer<br/>Generate AI response"]
        GetConversations["GET /api/conversations<br/>List user conversations"]
        GetConversation["GET /api/conversations/:id<br/>Retrieve specific conversation"]
        UpdateConversation["PUT /api/conversations/:id<br/>Update conversation name"]
        DeleteConversation["DELETE /api/conversations/:id<br/>Delete conversation"]
        ShareConversation["POST /api/share_conversation<br/>Create shareable link"]
        GetSharedConversation["GET /api/share/:identifier<br/>Access shared conversation"]
        SubmitFeedback["POST /api/feedback<br/>Submit response feedback"]
    end
    
    subgraph "Backend Processing"
        AuthCheck["authenticate_request()<br/>JWT validation"]
        AgentRetrieval["agents_collection.find_one()<br/>Get agent config"]
        RetrieverSetup["RetrieverCreator.create_retriever()<br/>Initialize vector search"]
        LLMGeneration["AgentCreator.create_agent()<br/>Generate streaming response"]
        MongoStorage["conversations_collection<br/>Store conversation history"]
    end
    
    MessageInput --> conversationSlice
    conversationSlice --> AnswerEndpoint
    
    ConversationTile --> GetConversations
    ConversationTile --> UpdateConversation
    ConversationTile --> DeleteConversation
    ConversationTile --> ShareModal
    
    ShareModal --> ShareConversation
    SharedConversation --> sharedSlice
    sharedSlice --> GetSharedConversation
    sharedSlice --> AnswerEndpoint
    
    AnswerEndpoint --> AuthCheck
    GetConversations --> AuthCheck
    UpdateConversation --> AuthCheck
    DeleteConversation --> AuthCheck
    ShareConversation --> AuthCheck
    
    AuthCheck --> AgentRetrieval
    AgentRetrieval --> RetrieverSetup
    RetrieverSetup --> LLMGeneration
    
    LLMGeneration --> MongoStorage
    ShareConversation --> MongoStorage
    GetConversations --> MongoStorage
```

**Sources:** [application/api/user/routes.py:12](), [frontend/src/components/MessageInput.tsx:1-607](), [frontend/src/conversation/ConversationTile.tsx:1-286](), [frontend/src/conversation/SharedConversation.tsx:1-191](), [frontend/src/modals/ShareConversationModal.tsx:1-170]()

## Answer Generation Endpoint

### POST /api/answer

Generates an AI response to a user's question using Retrieval-Augmented Generation (RAG). Supports both streaming and non-streaming response modes.

#### Request Format

```json
{
  "question": "string",
  "history": [
    {
      "prompt": "string",
      "response": "string"
    }
  ],
  "conversation_id": "string | null",
  "agent_id": "string | null",
  "sources": ["source_id_1", "source_id_2"],
  "attachments": [
    {
      "id": "attachment_id",
      "fileName": "document.pdf"
    }
  ]
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `question` | string | Yes | User's question text |
| `history` | array | No | Previous conversation turns for context |
| `conversation_id` | string | No | Existing conversation ID or null for new conversation |
| `agent_id` | string | No | Specific agent configuration to use |
| `sources` | array | No | Source document IDs to search |
| `attachments` | array | No | Uploaded file attachments to include in context |

#### Streaming Response Format

When `VITE_API_STREAMING=true`, the endpoint returns Server-Sent Events (SSE) with the following event types:

```mermaid
sequenceDiagram
    participant Client as "Frontend<br/>(conversationSlice)"
    participant API as "/api/answer"
    participant Agent as "AgentCreator"
    participant Retriever as "RetrieverCreator"
    participant LLM as "LLM Provider"
    
    Client->>API: POST /api/answer<br/>{question, history, sources}
    API->>API: authenticate_request()
    API->>Agent: create_agent(agent_type)
    API->>Retriever: create_retriever(source)
    Retriever-->>API: Retriever instance
    Agent->>Retriever: gen(query, retriever)
    
    loop Streaming Response
        Retriever->>LLM: Query with context
        LLM-->>Agent: Stream chunk
        Agent-->>API: Event: type=id
        API-->>Client: SSE: conversation_id
        Agent-->>API: Event: type=thought
        API-->>Client: SSE: reasoning process
        Agent-->>API: Event: type=source
        API-->>Client: SSE: citation
        Agent-->>API: Event: type=tool_calls
        API-->>Client: SSE: tool invocation
        Agent-->>API: Event: type=answer
        API-->>Client: SSE: answer chunk
    end
    
    Agent-->>API: Event: type=end
    API-->>Client: SSE: end of stream
```

**Event Types:**

| Event Type | Payload | Description |
|------------|---------|-------------|
| `id` | `{"id": "conversation_id"}` | Initial conversation ID assignment |
| `thought` | `{"thought": "string"}` | Agent's reasoning process (incremental) |
| `source` | `{"source": [{...}]}` | Source citations with metadata |
| `tool_calls` | `{"tool_calls": [{...}]}` | External tool invocations and responses |
| `answer` | `{"answer": "string"}` | Answer text (incremental chunks) |
| `error` | `{"error": "string"}` | Error message if generation fails |
| `end` | `{}` | Signals end of streaming response |

#### Frontend Integration

The frontend processes streaming events through Redux actions:

```mermaid
graph LR
    SSE["Server-Sent Events<br/>from /api/answer"]
    
    subgraph "Event Processing (sharedConversationSlice.ts)"
        ParseEvent["JSON.parse(event.data)"]
        CheckType["switch(data.type)"]
    end
    
    subgraph "Redux Actions"
        UpdateAnswer["updateStreamingQuery()<br/>Append answer chunks"]
        UpdateThought["updateThought()<br/>Append reasoning"]
        UpdateSource["updateStreamingSource()<br/>Add citations"]
        UpdateTools["updateToolCalls()<br/>Add tool logs"]
        SetIdle["setStatus('idle')<br/>Mark complete"]
        SetFailed["setStatus('failed')<br/>raiseError()"]
    end
    
    SSE --> ParseEvent
    ParseEvent --> CheckType
    
    CheckType -->|"type='answer'"| UpdateAnswer
    CheckType -->|"type='thought'"| UpdateThought
    CheckType -->|"type='source'"| UpdateSource
    CheckType -->|"type='tool_calls'"| UpdateTools
    CheckType -->|"type='end'"| SetIdle
    CheckType -->|"type='error'"| SetFailed
```

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:31-143](), [frontend/src/components/MessageInput.tsx:313-318]()

#### Non-Streaming Response Format

When streaming is disabled, the endpoint returns a complete JSON response:

```json
{
  "answer": "string",
  "sources": [
    {
      "title": "string",
      "text": "string",
      "source": "string"
    }
  ],
  "conversation_id": "string",
  "thought": "string",
  "tool_calls": [
    {
      "name": "string",
      "arguments": {},
      "response": "string"
    }
  ]
}
```

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:103-130]()

## Conversation Management Endpoints

### GET /api/conversations

Retrieves all conversations for the authenticated user.

#### Response Format

```json
{
  "conversations": [
    {
      "id": "string",
      "name": "string",
      "user": "string",
      "date": "ISO-8601 timestamp"
    }
  ]
}
```

Conversations are returned sorted by creation date (most recent first) and filtered by the authenticated user's token.

### GET /api/conversations/:id

Retrieves a specific conversation with its complete query history.

#### Response Format

```json
{
  "conversation_id": "string",
  "name": "string",
  "queries": [
    {
      "prompt": "string",
      "response": "string",
      "sources": [...],
      "thought": "string",
      "tool_calls": [...],
      "attachments": [...]
    }
  ]
}
```

**Sources:** [application/api/internal/routes.py:16]()

### PUT /api/conversations/:id

Updates conversation metadata (primarily the conversation name).

#### Request Format

```json
{
  "name": "string"
}
```

The endpoint validates that the user owns the conversation before allowing updates.

**Sources:** [frontend/src/conversation/ConversationTile.tsx:66-73]()

### DELETE /api/conversations/:id

Deletes a conversation and all associated query history.

#### Behavior

- Validates conversation ownership via `authenticate_request()`
- Removes conversation document from `conversations_collection`
- Returns success/failure status

**Sources:** [frontend/src/conversation/ConversationTile.tsx:33]()

## Conversation Sharing Endpoints

```mermaid
graph TB
    subgraph "Sharing Modes"
        ReadOnly["Read-Only Mode<br/>allowPrompt=false"]
        Promptable["Promptable Mode<br/>allowPrompt=true"]
    end
    
    subgraph "Share Creation"
        ShareModal["ShareConversationModal<br/>User configuration"]
        ToggleSwitch["ToggleSwitch<br/>allowPrompt setting"]
        SourceDropdown["Dropdown<br/>Source selection"]
    end
    
    subgraph "Backend Processing"
        ShareEndpoint["POST /api/share_conversation"]
        GenerateIdentifier["Generate UUID identifier"]
        StoreConfig["Store in conversations_collection<br/>{identifier, conversation_id,<br/>is_promptable, source, chunks}"]
    end
    
    subgraph "Access Methods"
        PublicURL["Public URL<br/>/share/:identifier"]
        GetShared["GET /api/share/:identifier"]
        ValidateIdentifier["Validate identifier"]
        ReturnData["Return conversation +<br/>api_key if promptable"]
    end
    
    ShareModal --> ToggleSwitch
    ToggleSwitch -->|false| ReadOnly
    ToggleSwitch -->|true| Promptable
    
    Promptable --> SourceDropdown
    SourceDropdown --> ShareEndpoint
    ReadOnly --> ShareEndpoint
    
    ShareEndpoint --> GenerateIdentifier
    GenerateIdentifier --> StoreConfig
    StoreConfig --> PublicURL
    
    PublicURL --> GetShared
    GetShared --> ValidateIdentifier
    ValidateIdentifier --> ReturnData
```

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:26-169](), [frontend/src/conversation/SharedConversation.tsx:56-78]()

### POST /api/share_conversation

Creates a shareable link for a conversation. Supports two modes: read-only and promptable.

#### Request Format

**Read-Only Mode:**
```json
{
  "conversation_id": "string"
}
```

**Promptable Mode:**
```json
{
  "conversation_id": "string",
  "chunks": "2",
  "prompt_id": "string",
  "source": "source_id"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `conversation_id` | string | Yes | ID of conversation to share |
| `chunks` | string | Promptable only | Number of chunks for retrieval |
| `prompt_id` | string | Promptable only | System prompt template ID |
| `source` | string | Promptable only | Source document to query |

#### Response Format

```json
{
  "success": true,
  "identifier": "uuid-string"
}
```

The `identifier` is a UUID used to access the shared conversation at `/share/:identifier`.

**Sources:** [frontend/src/modals/ShareConversationModal.tsx:76-103]()

### GET /api/share/:identifier

Retrieves a shared conversation by its public identifier.

#### Response Format

**Read-Only Conversation:**
```json
{
  "success": true,
  "title": "string",
  "timestamp": "ISO-8601",
  "queries": [
    {
      "prompt": "string",
      "response": "string",
      "sources": [...],
      "attachments": [...]
    }
  ]
}
```

**Promptable Conversation:**
```json
{
  "success": true,
  "title": "string",
  "timestamp": "ISO-8601",
  "queries": [...],
  "api_key": "string"
}
```

The `api_key` field is only present for promptable conversations, enabling the frontend to submit follow-up questions via the `/api/answer` endpoint.

**Sources:** [frontend/src/conversation/SharedConversation.tsx:56-78](), [frontend/src/conversation/sharedConversationSlice.ts:155-173]()

## Feedback Endpoint

### POST /api/feedback

Submits user feedback on AI-generated responses for quality improvement.

#### Request Format

```json
{
  "conversation_id": "string",
  "query_index": 0,
  "feedback": "positive | negative",
  "comment": "string (optional)"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `conversation_id` | string | Yes | Conversation containing the response |
| `query_index` | integer | Yes | Index of query in conversation.queries array |
| `feedback` | string | Yes | Either "positive" or "negative" |
| `comment` | string | No | Optional user comment |

#### Behavior

- Validates conversation ownership via `authenticate_request()`
- Stores feedback in MongoDB for analytics
- Returns success/failure status

**Sources:** Based on the conversation architecture in [frontend/src/conversation/ConversationTile.tsx:1-286]()

## Attachment Processing

```mermaid
graph TB
    subgraph "Upload Flow"
        FileInput["File Input<br/>MessageInput.tsx"]
        XHRUpload["XMLHttpRequest<br/>POST /api/user/store_attachment"]
        FormData["FormData with file blob"]
    end
    
    subgraph "Backend Processing"
        StoreEndpoint["POST /api/user/store_attachment"]
        CreateTask["celery.send_task()<br/>store_attachment"]
        CeleryWorker["attachment_worker()<br/>in worker.py"]
    end
    
    subgraph "Processing Steps"
        ExtractContent["SimpleDirectoryReader<br/>Extract text content"]
        TokenCount["num_tokens_from_string()<br/>Count tokens"]
        TruncateLarge["Truncate if > 100k tokens"]
        StoreMongo["attachments_collection.insert_one()"]
    end
    
    subgraph "Status Tracking"
        PollStatus["GET /api/task_status/:task_id"]
        UpdateRedux["updateAttachment()<br/>progress updates"]
        Complete["Status: completed<br/>attachment_id returned"]
    end
    
    FileInput --> FormData
    FormData --> XHRUpload
    XHRUpload --> StoreEndpoint
    
    StoreEndpoint --> CreateTask
    CreateTask --> CeleryWorker
    
    CeleryWorker --> ExtractContent
    ExtractContent --> TokenCount
    TokenCount --> TruncateLarge
    TruncateLarge --> StoreMongo
    
    FileInput --> PollStatus
    PollStatus --> UpdateRedux
    UpdateRedux --> Complete
```

**Sources:** [frontend/src/components/MessageInput.tsx:90-162](), [frontend/src/components/MessageInput.tsx:218-275](), [application/worker.py:807-885]()

### Attachment Upload Flow

1. **Frontend Initiation**: User drags/drops or selects files in `MessageInput` component
2. **XHR Upload**: File uploaded via XMLHttpRequest with progress tracking
3. **Task Creation**: Backend creates Celery task returning `task_id`
4. **Background Processing**: `attachment_worker()` extracts text, counts tokens, stores in MongoDB
5. **Status Polling**: Frontend polls `/api/task_status/:task_id` every 2 seconds
6. **Completion**: Final `attachment_id` returned for inclusion in `/api/answer` request

Attachments are included in the answer request payload:

```json
{
  "question": "...",
  "attachments": [
    {
      "id": "attachment_id",
      "fileName": "document.pdf"
    }
  ]
}
```

The backend retrieves attachment content from the `attachments_collection` and includes it in the LLM context.

**Sources:** [frontend/src/components/MessageInput.tsx:90-275](), [application/worker.py:807-885]()

## Error Handling

All conversation endpoints follow a consistent error handling pattern:

| Status Code | Meaning | Example Response |
|-------------|---------|------------------|
| 200 | Success | `{"success": true, ...}` |
| 400 | Bad Request | `{"error": "Invalid request format"}` |
| 401 | Unauthorized | `{"error": "Invalid or missing token"}` |
| 403 | Forbidden | `{"error": "Access denied"}` |
| 404 | Not Found | `{"error": "Conversation not found"}` |
| 500 | Server Error | `{"error": "Internal server error"}` |

Streaming responses use the `error` event type to communicate failures:

```json
{
  "type": "error",
  "error": "Error message describing the failure"
}
```

The frontend handles errors by updating the Redux state and displaying user-friendly error messages in the conversation UI.

**Sources:** [frontend/src/conversation/sharedConversationSlice.ts:82-90](), [frontend/src/conversation/sharedConversationSlice.ts:266-273]()

## Authentication

All conversation endpoints (except `GET /api/share/:identifier`) require authentication via JWT token. The authentication middleware validates tokens and extracts user information:

```mermaid
graph LR
    Request["HTTP Request"]
    Middleware["authenticate_request()"]
    ValidateJWT["Validate JWT token"]
    ExtractUser["Extract decoded_token['sub']"]
    FilterQuery["Add user filter to DB query"]
    Endpoint["Execute endpoint logic"]
    
    Request --> Middleware
    Middleware --> ValidateJWT
    ValidateJWT -->|Valid| ExtractUser
    ValidateJWT -->|Invalid| Return401["Return 401 Unauthorized"]
    ExtractUser --> FilterQuery
    FilterQuery --> Endpoint
```

The `decoded_token['sub']` field identifies the user and is used to filter all conversation queries, ensuring users can only access their own conversations.

**Sources:** [application/api/user/routes.py:1-49]()

## MongoDB Collections

Conversation data is stored in the following MongoDB collections:

### conversations_collection

```javascript
{
  "_id": ObjectId,
  "user": "string",          // User identifier from JWT
  "name": "string",          // Conversation title
  "date": ISODate,           // Creation timestamp
  "queries": [               // Array of Q&A pairs
    {
      "prompt": "string",
      "response": "string",
      "sources": [...],
      "thought": "string",
      "tool_calls": [...],
      "attachments": [...]
    }
  ]
}
```

### shared_conversations (inferred structure)

```javascript
{
  "_id": ObjectId,
  "identifier": "uuid",      // Public share identifier
  "conversation_id": "string",
  "is_promptable": Boolean,
  "source": "string",        // For promptable shares
  "chunks": "string",        // For promptable shares
  "prompt_id": "string",     // For promptable shares
  "created_at": ISODate
}
```

### attachments_collection

```javascript
{
  "_id": ObjectId,
  "user": "string",
  "path": "string",          // Storage path
  "filename": "string",
  "content": "string",       // Extracted text content
  "token_count": Integer,
  "mime_type": "string",
  "date": ISODate,
  "metadata": {}
}
```

**Sources:** [application/api/internal/routes.py:16](), [application/worker.py:850-862]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)

</details>



## Purpose and Scope

This document describes the authentication and authorization system in DocsGPT. It covers the three authentication modes (None, Simple JWT, Session JWT), JWT token generation and validation, the authentication middleware that protects API endpoints, and how multi-tenancy is enforced through user scoping. For information about API key creation and programmatic access, see [API Keys and Programmatic Integration](#5.4). For details on conversation sharing mechanisms, see [Shared Conversations](#3.5).

---

## Authentication Modes

DocsGPT supports three authentication modes configured via the `AUTH_TYPE` environment variable:

| Mode | Value | Description | Use Case |
|------|-------|-------------|----------|
| **No Auth** | `None` or unset | No authentication required | Development and testing |
| **Simple JWT** | `simple_jwt` | Single user with pre-generated token | Single-tenant deployments |
| **Session JWT** | `session_jwt` | Dynamic user token generation | Multi-tenant production |

The authentication mode is determined at application startup in [application/core/settings.py:13]():

```python
AUTH_TYPE: Optional[str] = None  # simple_jwt, session_jwt, or None
```

### No Auth Mode

When `AUTH_TYPE` is `None` or unset, no authentication is enforced. The middleware allows all requests through without token validation. This mode is intended for development environments only.

### Simple JWT Mode

In Simple JWT mode, a single JWT token is generated for a hardcoded user `"local"` when the application starts. This token is printed to the console and must be included in all API requests.

**Token Generation:**
[application/app.py:56-60]()

```python
SIMPLE_JWT_TOKEN = None
if settings.AUTH_TYPE == "simple_jwt":
    payload = {"sub": "local"}
    SIMPLE_JWT_TOKEN = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")
    print(f"Generated Simple JWT Token: {SIMPLE_JWT_TOKEN}")
```

All requests in this mode will have `decoded_token["sub"]` set to `"local"`, effectively creating a single-user system.

### Session JWT Mode

In Session JWT mode, each user receives a unique token generated via the `/api/generate_token` endpoint. Each token contains a unique user ID (UUID v4) that serves as the user's identity throughout the system.

**Token Generation Endpoint:**
[application/app.py:80-88]()

```python
@app.route("/api/generate_token")
def generate_token():
    if settings.AUTH_TYPE == "session_jwt":
        new_user_id = str(uuid.uuid4())
        token = jwt.encode(
            {"sub": new_user_id}, settings.JWT_SECRET_KEY, algorithm="HS256"
        )
        return jsonify({"token": token})
    return jsonify({"error": "Token generation not allowed in current auth mode"}), 400
```

**Sources:**
- [application/core/settings.py:13]()
- [application/app.py:56-60]()
- [application/app.py:80-88]()

---

## JWT Secret Key Management

The JWT secret key is critical for token security. DocsGPT manages this key automatically through a file-based persistence mechanism.

### Authentication Mode Detection Diagram

```mermaid
graph TB
    AppStart["Application Startup<br/>application/app.py"]
    CheckAuth{"AUTH_TYPE in<br/>('simple_jwt', 'session_jwt')"}
    CheckSecret{"JWT_SECRET_KEY<br/>already set?"}
    TryReadFile["Try reading<br/>.jwt_secret_key file"]
    FileExists{"File exists?"}
    ReadSecret["Read existing secret<br/>from file"]
    GenerateNew["Generate new secret:<br/>os.urandom(32).hex()"]
    WriteFile["Write new secret<br/>to .jwt_secret_key"]
    SetSecret["Set settings.JWT_SECRET_KEY"]
    CheckSimple{"AUTH_TYPE ==<br/>'simple_jwt'?"}
    GenerateToken["Generate SIMPLE_JWT_TOKEN<br/>payload = {'sub': 'local'}"]
    PrintToken["Print token to console"]
    Ready["Application Ready"]
    
    AppStart --> CheckAuth
    CheckAuth -->|Yes| CheckSecret
    CheckAuth -->|No| Ready
    CheckSecret -->|No| TryReadFile
    CheckSecret -->|Yes| CheckSimple
    TryReadFile --> FileExists
    FileExists -->|Yes| ReadSecret
    FileExists -->|No| GenerateNew
    ReadSecret --> SetSecret
    GenerateNew --> WriteFile
    WriteFile --> SetSecret
    SetSecret --> CheckSimple
    CheckSimple -->|Yes| GenerateToken
    CheckSimple -->|No| Ready
    GenerateToken --> PrintToken
    PrintToken --> Ready
```

**Key Management Logic:**
[application/app.py:44-55]()

```python
if settings.AUTH_TYPE in ("simple_jwt", "session_jwt") and not settings.JWT_SECRET_KEY:
    key_file = ".jwt_secret_key"
    try:
        with open(key_file, "r") as f:
            settings.JWT_SECRET_KEY = f.read().strip()
    except FileNotFoundError:
        new_key = os.urandom(32).hex()
        with open(key_file, "w") as f:
            f.write(new_key)
        settings.JWT_SECRET_KEY = new_key
    except Exception as e:
        raise RuntimeError(f"Failed to setup JWT_SECRET_KEY: {e}")
```

The secret key is:
1. Read from the `.jwt_secret_key` file if it exists
2. Generated as a 64-character hex string (32 random bytes) if not found
3. Written to `.jwt_secret_key` for persistence across restarts
4. Stored in `settings.JWT_SECRET_KEY` for runtime use

**Sources:**
- [application/app.py:44-55]()
- [application/core/settings.py:128]()

---

## Configuration Endpoint

The frontend queries the `/api/config` endpoint to determine the authentication mode:

**Endpoint Implementation:**
[application/app.py:71-77]()

```python
@app.route("/api/config")
def get_config():
    response = {
        "auth_type": settings.AUTH_TYPE,
        "requires_auth": settings.AUTH_TYPE in ["simple_jwt", "session_jwt"],
    }
    return jsonify(response)
```

This endpoint returns:
- `auth_type`: The current `AUTH_TYPE` value
- `requires_auth`: Boolean indicating whether authorization headers are required

**Sources:**
- [application/app.py:71-77]()

---

## Authentication Middleware

All incoming requests pass through the `authenticate_request` middleware function registered via `@app.before_request`. This middleware validates JWT tokens and attaches the decoded user information to the request object.

### Request Authentication Flow

```mermaid
graph LR
    Request["Incoming Request"]
    OptionsCheck{"request.method<br/>== 'OPTIONS'?"}
    OptionsReturn["Return '', 200"]
    HandleAuth["handle_auth(request)<br/>application/auth.py"]
    DecodeCheck{"decoded_token<br/>valid?"}
    HasError{"'error' in<br/>decoded_token?"}
    AttachNull["request.decoded_token = None"]
    ReturnError["Return error, 401"]
    AttachToken["request.decoded_token = decoded_token"]
    Continue["Continue to route handler"]
    
    Request --> OptionsCheck
    OptionsCheck -->|Yes| OptionsReturn
    OptionsCheck -->|No| HandleAuth
    HandleAuth --> DecodeCheck
    DecodeCheck -->|None| AttachNull
    DecodeCheck -->|Has value| HasError
    AttachNull --> Continue
    HasError -->|Yes| ReturnError
    HasError -->|No| AttachToken
    AttachToken --> Continue
```

**Middleware Implementation:**
[application/app.py:91-101]()

```python
@app.before_request
def authenticate_request():
    if request.method == "OPTIONS":
        return "", 200
    decoded_token = handle_auth(request)
    if not decoded_token:
        request.decoded_token = None
    elif "error" in decoded_token:
        return jsonify(decoded_token), 401
    else:
        request.decoded_token = decoded_token
```

The middleware:
1. **Bypasses OPTIONS requests** - CORS preflight requests pass through
2. **Calls `handle_auth(request)`** - Delegates validation to [application/auth.py]()
3. **Sets `request.decoded_token`** - Attaches decoded JWT payload or `None`
4. **Returns 401 on error** - Authentication failures abort the request

### Token Validation

The `handle_auth` function (defined in [application/auth.py]()) performs the actual token validation:

1. **Extracts the token** from the `Authorization` header (format: `Bearer <token>`)
2. **Checks authentication mode**:
   - If `AUTH_TYPE` is `None`, returns `None` (no auth)
   - If `simple_jwt`, validates against the pre-generated token
   - If `session_jwt`, validates the token signature
3. **Decodes the JWT** using `jwt.decode()` with `settings.JWT_SECRET_KEY`
4. **Returns the decoded payload** containing `{"sub": "<user_id>"}`

**Token Structure:**
```json
{
  "sub": "local"  // In simple_jwt mode
}
```
or
```json
{
  "sub": "a3c5f891-1234-5678-9abc-def012345678"  // In session_jwt mode
}
```

**JWT Dependency:**
[application/requirements.txt:68]() - `python-jose==3.4.0`

**Sources:**
- [application/app.py:91-101]()
- [application/app.py:9]()

---

## User Scoping and Multi-Tenancy

Once a request is authenticated, the user ID from `request.decoded_token["sub"]` is used to scope all data access. This enforces multi-tenancy by ensuring users can only access their own resources.

### User Scope Enforcement

```mermaid
graph TB
    AuthMiddleware["authenticate_request<br/>middleware"]
    DecodeToken["decoded_token = {'sub': 'user_id'}"]
    AttachRequest["request.decoded_token = decoded_token"]
    
    RouteHandler["Route Handler<br/>(e.g., /api/user/agents)"]
    ExtractUser["user = request.decoded_token['sub']"]
    
    MongoQuery["MongoDB Query"]
    AddFilter["Add filter: {'user': user}"]
    ExecuteQuery["db.agents.find({'user': user, ...})"]
    
    VectorOps["Vector Store Operations"]
    UserIndex["Use user-specific index path:<br/>'inputs/{user}/...'"]
    
    FileOps["File Storage Operations"]
    UserDir["Use user directory:<br/>'inputs/{user}/'"]
    
    AuthMiddleware --> DecodeToken
    DecodeToken --> AttachRequest
    AttachRequest --> RouteHandler
    
    RouteHandler --> ExtractUser
    ExtractUser --> MongoQuery
    ExtractUser --> VectorOps
    ExtractUser --> FileOps
    
    MongoQuery --> AddFilter
    AddFilter --> ExecuteQuery
    
    VectorOps --> UserIndex
    FileOps --> UserDir
```

### Resource Ownership

All user-owned resources in MongoDB include a `user` field that stores the user ID from the JWT token:

| Collection | User Field | Examples |
|------------|------------|----------|
| `agents` | `user` | Personal agents, shared agents |
| `sources` | `user` | Uploaded documents, ingested sources |
| `conversations` | `user` | Chat conversations |
| `api_keys` | `user` | API keys for programmatic access |
| `prompts` | `user` | Custom prompt templates |
| `tools` | `user` | Tool configurations |

**Query Pattern Example:**
```python
# All MongoDB queries include the user filter
user = request.decoded_token["sub"]
agents = db.agents.find({"user": user, "name": "My Agent"})
```

### Data Partitioning

**MongoDB Collections:**
Resources are partitioned by adding `{"user": user}` to all queries. This is enforced in the API blueprint handlers (e.g., [application/api/user/routes.py]()).

**Vector Store Indexes:**
Each user has a separate vector index directory structure:
```
inputs/
  local/           # simple_jwt user 'local'
    index.faiss
    index.pkl
  <uuid>/          # session_jwt user UUID
    index.faiss
    index.pkl
```

**File Storage:**
Uploaded files are stored in user-specific directories:
```
inputs/
  local/
    document.pdf
  <uuid>/
    document.pdf
```

**Sources:**
- [application/app.py:91-101]()
- [application/core/settings.py:13]()

---

## Access Control and Ownership Validation

API endpoints validate resource ownership before allowing access. This prevents users from accessing or modifying resources they don't own.

### Ownership Validation Pattern

```mermaid
graph TB
    Request["API Request<br/>(e.g., DELETE /api/delete_agent)"]
    ExtractUser["user = request.decoded_token['sub']"]
    ExtractResource["resource_id from request params"]
    
    QueryDB["Query MongoDB:<br/>db.agents.find_one({'_id': resource_id})"]
    ResourceExists{"Resource<br/>exists?"}
    CheckOwner{"resource['user']<br/>== user?"}
    
    AllowAccess["Allow access:<br/>Perform operation"]
    Deny404["Return 404:<br/>Resource not found"]
    Deny403["Return 403:<br/>Unauthorized"]
    
    Request --> ExtractUser
    Request --> ExtractResource
    ExtractUser --> QueryDB
    ExtractResource --> QueryDB
    
    QueryDB --> ResourceExists
    ResourceExists -->|No| Deny404
    ResourceExists -->|Yes| CheckOwner
    CheckOwner -->|Yes| AllowAccess
    CheckOwner -->|No| Deny403
```

**Typical Implementation Pattern:**
```python
@user.route("/api/delete_agent", methods=["POST"])
def delete_agent():
    user = request.decoded_token["sub"]
    agent_id = request.json.get("agent_id")
    
    # Query with user filter enforces ownership
    agent = db.agents.find_one({"_id": ObjectId(agent_id), "user": user})
    
    if not agent:
        return jsonify({"error": "Agent not found"}), 404
    
    # User owns the agent, proceed with deletion
    db.agents.delete_one({"_id": ObjectId(agent_id), "user": user})
    return jsonify({"message": "Agent deleted"})
```

**Sources:**
- [application/api/user/routes.py]() (not provided but referenced in architecture)

---

## Public Sharing and Access Bypass

DocsGPT supports public sharing of resources through special identifiers that bypass normal ownership checks. This enables users to share conversations and agents without requiring recipients to authenticate.

### Sharing Mechanisms

| Resource Type | Share Method | Access Control |
|---------------|--------------|----------------|
| **Conversations** | Public identifier (UUID) | Read-only or promptable (can send follow-up messages) |
| **Agents** | Public share token | Can be viewed and adopted into personal agents |
| **API Keys** | Scoped keys | Programmatic access to specific agents/sources |

### Share Validation Flow

```mermaid
graph TB
    Request["Request to shared resource<br/>(e.g., /share/:identifier)"]
    SharedRoute{"Route pattern:<br/>/share/* or<br/>/shared/agent/*?"}
    
    NormalAuth["Normal authentication:<br/>authenticate_request"]
    CheckOwnership["Validate ownership:<br/>resource['user'] == user"]
    
    ExtractIdentifier["Extract share identifier<br/>from URL"]
    QueryShare["Query MongoDB:<br/>find by identifier"]
    ValidateShare{"Identifier<br/>valid?"}
    CheckSharePerms{"Share permissions<br/>allow action?"}
    
    AllowPublic["Allow public access:<br/>Bypass ownership check"]
    Deny401["Return 401:<br/>Invalid share link"]
    Deny403["Return 403:<br/>Action not permitted"]
    Success["Return resource"]
    
    Request --> SharedRoute
    SharedRoute -->|No| NormalAuth
    SharedRoute -->|Yes| ExtractIdentifier
    
    NormalAuth --> CheckOwnership
    CheckOwnership --> Success
    
    ExtractIdentifier --> QueryShare
    QueryShare --> ValidateShare
    ValidateShare -->|No| Deny401
    ValidateShare -->|Yes| CheckSharePerms
    CheckSharePerms -->|No| Deny403
    CheckSharePerms -->|Yes| AllowPublic
    AllowPublic --> Success
```

### Shared Conversation Access

Shared conversations use a public `identifier` field stored in the `conversations` collection:

**MongoDB Document Example:**
```json
{
  "_id": ObjectId("..."),
  "user": "original-user-id",
  "identifier": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "promptable": true,
  "queries": [...]
}
```

When accessing `/share/:identifier`, the backend:
1. Queries `conversations` by `identifier` (not by `user`)
2. Returns the conversation if found
3. If `promptable: true`, allows follow-up questions

### Shared Agent Access

Agents can be shared similarly using a `shared_identifier` field:

**MongoDB Document Example:**
```json
{
  "_id": ObjectId("..."),
  "user": "original-user-id",
  "shared": true,
  "shared_identifier": "agent-token-xyz",
  "name": "Customer Support Agent",
  "prompt": {...},
  "sources": [...]
}
```

When accessing `/shared/agent/:agentId`, users can:
1. View the agent configuration
2. Adopt the agent into their own agent collection (creates a copy)
3. Interact with the agent without authentication

### API Key Access

API keys created via [API Keys and Programmatic Integration](#5.4) are stored with:
- `user`: Owner's user ID
- `key_hash`: Hashed API key
- `agent_id`: Optional specific agent
- `source_ids`: Optional specific sources

When authenticating with an API key:
1. The key is validated against the hash
2. The associated `user`, `agent_id`, and `source_ids` are loaded
3. The request is scoped to that context

**Sources:**
- [application/api/user/routes.py]() (conversation and agent sharing endpoints)
- See [Shared Conversations](#3.5) for detailed implementation

---

## CORS Configuration

The application includes CORS (Cross-Origin Resource Sharing) headers to allow frontend access from different origins:

**CORS Headers:**
[application/app.py:104-111]()

```python
@app.after_request
def after_request(response):
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type, Authorization")
    response.headers.add(
        "Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS"
    )
    return response
```

This allows:
- **All origins** to access the API (`*`)
- **Authorization header** for JWT tokens
- **Standard HTTP methods** including OPTIONS for CORS preflight

**Sources:**
- [application/app.py:104-111]()

---

## Authentication Summary Table

| Aspect | No Auth | Simple JWT | Session JWT |
|--------|---------|------------|-------------|
| **Use Case** | Development | Single-tenant | Multi-tenant production |
| **User Identity** | N/A | `"local"` | Unique UUID per user |
| **Token Generation** | N/A | At startup | `/api/generate_token` |
| **Token Lifetime** | N/A | Permanent | Permanent (no expiry) |
| **Multi-tenancy** | No | No (single user) | Yes (full isolation) |
| **Share Links** | N/A | Work if shared | Work if shared |
| **API Keys** | N/A | Supported | Supported |

**Sources:**
- [application/app.py:44-88]()
- [application/core/settings.py:13]()
- [application/requirements.txt:68]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)
- [package-lock.json](package-lock.json)

</details>



This guide provides comprehensive information for developers who want to contribute to DocsGPT. It covers setting up a development environment, understanding the project structure, following coding standards, and the workflow for submitting contributions.

For information about deploying DocsGPT, see [Deployment and CI/CD](#6.3). For documentation on available integrations, see [Extensions and Integrations](#5).

## Development Environment Setup

### Prerequisites

To develop for DocsGPT, you'll need:

- Node.js (v14+)
- Python (v3.9+)
- Git
- Docker (optional, for containerized development)

### Setting Up the Development Environment

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Clone Repository"] --> B["Setup Frontend"]
        A --> C["Setup Backend"]
        B --> D["Start Development Server"]
        C --> E["Start API Server"]
        D --> F["Development Environment Ready"]
        E --> F
    end
```

#### 1. Clone the Repository

```bash
git clone https://github.com/arc53/DocsGPT.git
cd DocsGPT
```

#### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend development server will start at `http://localhost:5173`.

#### 3. Backend Setup

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
python -m application.app
```

The backend API will be available at `http://localhost:7091`.

Sources: 
- [frontend/package.json:6-14]()
- [CONTRIBUTING.md:28-30]()

## Project Structure

The DocsGPT codebase is organized into several key areas:

```mermaid
flowchart TD
    subgraph "Project Structure"
        ROOT["DocsGPT Repository"] --- FRONT["frontend/"]
        ROOT --- BACK["application/"]
        ROOT --- DOCS["docs/"]
        ROOT --- TESTS["tests/"]
        
        FRONT --- COMPONENTS["src/components/"]
        FRONT --- HOOKS["src/hooks/"]
        FRONT --- PAGES["src/conversation/"]
        FRONT --- STORE["src/store/"]
        
        BACK --- CORE["core/"]
        BACK --- API["api/"]
        BACK --- INGEST["ingest/"]
        BACK --- LLMS["llm/"]
        BACK --- VECTOR["vectorstore/"]
    end
```

### Frontend Structure

The frontend is a React application built with TypeScript and Vite. Key directories include:

- `src/components/`: Reusable UI components
- `src/conversation/`: Main conversation interface
- `src/hooks/`: Custom React hooks
- `src/store/`: Redux state management
- `src/settings/`: Application settings UI

### Backend Structure

The backend is a Flask application with several key modules:

- `core/`: Core RAG functionality
- `api/`: REST API endpoints
- `ingest/`: Document ingestion and processing
- `llm/`: LLM provider integrations
- `vectorstore/`: Vector database integrations

Sources:
- [frontend/src/App.tsx:1-75]()
- [frontend/package.json:1-70]()

## Development Workflow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Feature Branch"]
        C --> D["Make Changes"]
        D --> E["Run Tests & Linting"]
        E --> F["Commit Changes"]
        F --> G["Push to Fork"]
        G --> H["Create Pull Request"]
        H --> I["Code Review"]
        I --> J["Merge to Main"]
    end
```

### Git Workflow

DocsGPT follows a standard fork and pull request workflow:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch
4. Make your changes
5. Test your changes
6. Commit and push to your fork
7. Create a pull request against the main repository

### Code Style and Linting

#### Frontend

The frontend codebase uses ESLint and Prettier for code formatting and linting:

- Run linting: `npm run lint`
- Fix linting issues: `npm run lint-fix`
- Format code: `npm run format`

The project uses Husky for pre-commit hooks to ensure code quality.

#### Backend

The backend follows PEP 8 style guidelines and uses `ruff` for linting:

- All Python code should include type hints
- Docstrings should follow Google style format
- Code must pass all linting checks before submission

Sources:
- [frontend/package.json:10-13]()
- [CONTRIBUTING.md:80-141]()

## Component Architecture

The following diagram shows the key components and their relationships in the frontend application:

```mermaid
classDiagram
    class App {
        -Routes
        -MainLayout
        -AuthWrapper
    }
    
    class MainLayout {
        -Navigation
        -Outlet
    }
    
    class Navigation {
        -NavOpen: boolean
        -setNavOpen()
    }
    
    class Conversation {
        -Messages
        -MessageInput
        -Upload
    }
    
    class Setting {
        -Documents
        -APIKeys
        -General
        -Tools
    }
    
    class Agents {
        -AgentSettings
        -AgentList
    }
    
    class ReduxStore {
        -conversationSlice
        -preferenceSlice
        -sharedConversationSlice
    }
    
    App --> MainLayout
    MainLayout --> Navigation
    MainLayout --> Conversation
    MainLayout --> Setting
    MainLayout --> Agents
    Conversation --> ReduxStore
    Navigation --> ReduxStore
    Setting --> ReduxStore
```

Sources:
- [frontend/src/App.tsx:16-75]()
- [frontend/src/hooks/index.ts:1-134]()

## Frontend Development

The frontend is built with React, TypeScript, and uses Vite as the build tool. It follows a component-based architecture with Redux for state management.

### Key Technologies

| Technology | Purpose |
|------------|---------|
| React | UI library |
| TypeScript | Type safety |
| Vite | Build tool |
| Redux | State management |
| React Router | Application routing |
| Tailwind CSS | Styling |
| i18next | Internationalization |

### Development Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run preview` | Preview production build |
| `npm run lint` | Run linter |
| `npm run lint-fix` | Fix linting issues |
| `npm run format` | Format code with Prettier |

Sources:
- [frontend/package.json:5-14]()
- [frontend/package.json:21-40]()

## Backend Development

The backend is built with Python and Flask, with Celery for background tasks. It integrates with various vector stores and LLM providers.

### Key Libraries

| Library | Purpose |
|---------|---------|
| Flask | Web framework |
| Celery | Background tasks |
| FAISS/Elasticsearch/MongoDB | Vector storage |
| Langchain | LLM operations |
| pytest | Testing |

### Testing

Backend tests are written using pytest. To run tests:

```bash
python -m pytest
```

All new code should be covered with appropriate unit tests in the `/tests` directory.

Sources:
- [CONTRIBUTING.md:45-72]()
- [CONTRIBUTING.md:73-78]()

## LLM Integration Development

DocsGPT has a modular LLM integration system that allows for easy addition of new LLM providers. The following diagram shows the class structure:

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
    }
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    LLMCreator --> BaseLLM : creates
```

To add a new LLM provider:

1. Create a new class that extends `BaseLLM`
2. Implement the required methods
3. Add the provider to the `LLMCreator` factory

Sources:
- Derived from system architecture diagrams and LLM integration architecture

## Localization

DocsGPT supports multiple languages through i18next. The localization system is set up in the frontend.

### Localization Structure

```mermaid
flowchart TD
    subgraph "Localization System"
        A["i18next Configuration"] --> B["Language Detection"]
        B --> C["Translation Files"]
        C --> D["Component Translation"]
        A --> E["Language Switching"]
        E --> D
    end
```

### Adding a New Language

To add a new language:

1. Create a new translation file in `frontend/src/locale/translations/`
2. Add language code to the supported languages list
3. Translate all strings in the new file
4. Update language selector component

Sources:
- [frontend/package.json:24-25]()
- [frontend/src/App.tsx:1-1]()

## Contributing Guidelines

### Code Standards

#### Frontend

- Follow the established code style enforced by ESLint and Prettier
- Use functional components and hooks over class components
- Create small, reusable components
- Use Redux for state management
- Follow the Figma design guidelines

#### Backend

- Follow PEP 8 style guidelines
- Use type hints for all function arguments and return values
- Include Google-style docstrings for all functions and classes
- Ensure all code passes linting checks

### Pull Request Process

1. Ensure your code follows the project's style guidelines
2. Add tests for new functionality
3. Update documentation if needed
4. Create a pull request with a clear description of changes
5. Be responsive to review comments

Sources:
- [CONTRIBUTING.md:15-37]()
- [CONTRIBUTING.md:38-72]()

## Conclusion

This guide provides an overview of the development process for DocsGPT. By following these guidelines, you can contribute effectively to the project. Remember to join the Discord community for questions and collaboration.

For more information about the project structure, see [Project Structure](#6.1). For details on localization, see [Localization](#6.2).

Sources:
- [CONTRIBUTING.md:149-151]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [package-lock.json](package-lock.json)

</details>



This page provides a comprehensive overview of the DocsGPT repository's file and directory organization. It explains how the codebase is structured, the relationships between different components, and where to find key functionality. For information about deployment configuration, see [Deployment and CI/CD](#6.3), and for localization details, see [Localization](#6.2).

## High-Level Organization

DocsGPT is organized into five main directories and several root-level configuration files:

```mermaid
graph TD
    subgraph "DocsGPT Repository"
        Backend["application/<br/>(Flask Backend)"]
        Frontend["frontend/<br/>(React + TypeScript)"]
        Docs["docs/<br/>(Next.js Documentation)"]
        Extensions["extensions/<br/>(React Widget, HTML Widget,<br/>Discord Bot)"]
        Scripts["scripts/<br/>(Setup Scripts, Utilities)"]
        
        RootFiles["Root Configuration Files:<br/>setup.sh, setup.ps1,<br/>.env, docker-compose.yaml"]
    end

    Backend --- Frontend
    Backend --- Extensions
    Frontend --- Extensions
    RootFiles -.- Backend
    RootFiles -.- Frontend
```

### Directory Structure

1. **`application/`**: A Flask-based backend that handles:
   - RAG (Retrieval-Augmented Generation) processing
   - Document ingestion and chunking via Celery workers
   - LLM provider integration
   - API endpoints (answer, user, internal, connector blueprints)
   - Vector store management

2. **`frontend/`**: A React application built with:
   - TypeScript for type safety
   - Redux Toolkit for state management
   - Vite for building and development
   - Tailwind CSS for styling
   - React Router for navigation

3. **`extensions/`**: Embeddable components and integrations:
   - React Widget (`docsgpt-react` npm package)
   - HTML Widget (`docsgpt` standalone script)
   - Discord bot
   - Telegram bot

4. **`docs/`**: A Next.js documentation site using:
   - Nextra theme for documentation
   - MDX for content
   - DocsGPT widget integration for live demos

5. **`scripts/`**: Miscellaneous utilities:
   - Database migration scripts
   - Development utilities

### Root Configuration Files

| File | Purpose |
|------|---------|
| `setup.sh` | Interactive setup script for macOS/Linux |
| `setup.ps1` | Interactive setup script for Windows |
| `.env` | Environment configuration (created by setup scripts) |
| `docker-compose.yaml` | Docker orchestration configuration |
| `README.md` | Project overview and quickstart guide |
| `requirements.txt` | Backend Python dependencies |
| `package.json` | Root-level npm configuration |

Sources: 
- [README.md:144-153]()
- [application/app.py:1-116]()
- [frontend/package.json:1-75]()

## Backend Structure (`application/`)

The backend is structured as a Flask application with several key subdirectories:

```mermaid
graph TD
    subgraph "application/ Directory"
        AppPy["app.py"]
        WsgiPy["wsgi.py"]
        RequirementsTxt["requirements.txt"]
        DockerFile["Dockerfile"]
        AuthPy["auth.py"]
        
        subgraph "api/ - API Routes"
            ApiAnswer["answer/__init__.py<br/>(answer blueprint)"]
            ApiUser["user/routes.py<br/>(user blueprint)"]
            ApiInternal["internal/routes.py<br/>(internal blueprint)"]
            ApiConnector["connector/routes.py<br/>(connector blueprint)"]
        end
        
        subgraph "core/ - Configuration"
            CoreSettings["settings.py<br/>(Settings class)"]
            CoreLogging["logging_config.py"]
        end
        
        subgraph "Background Processing"
            CeleryInit["celery_init.py"]
            CeleryConfig["celeryconfig.py"]
            TasksIngest["tasks/ingest.py"]
        end
        
        subgraph "llm/ - LLM Integration"
            LLMFactory["__init__.py"]
            LLMProviders["openai.py, google.py,<br/>anthropic.py, ollama.py, etc."]
        end
        
        subgraph "vectorstore/ - Vector Stores"
            VectorFactory["__init__.py"]
            VectorStores["faiss.py, elasticsearch.py,<br/>qdrant.py, milvus.py, etc."]
        end
        
        subgraph "retriever/ - Retrievers"
            RetrieverBase["base.py"]
            ClassicRAG["classic_rag.py"]
        end
        
        AppPy --> WsgiPy
        AppPy --> ApiAnswer
        AppPy --> ApiUser
        AppPy --> ApiInternal
        AppPy --> ApiConnector
        AppPy --> CoreSettings
        AppPy --> CeleryInit
        AppPy --> AuthPy
    end
```

### Main Application Files

| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `app.py` | Flask application entry point | `home()`, `get_config()`, `generate_token()`, `authenticate_request()` |
| `wsgi.py` | WSGI entry point for Gunicorn | Imports `app` from `application.app` |
| `auth.py` | Authentication handling | `handle_auth()` for JWT validation |
| `requirements.txt` | Python dependencies | 92 packages including Flask, Celery, langchain, etc. |
| `Dockerfile` | Multi-stage Docker build | Builder stage + final stage with Python 3.12 |

### API Blueprints

The backend uses Flask blueprints to organize API endpoints:

| Blueprint | Module | Registered in app.py |
|-----------|--------|---------------------|
| `user` | `api/user/routes.py` | Line 31 |
| `answer` | `api/answer/__init__.py` | Line 32 |
| `internal` | `api/internal/routes.py` | Line 33 |
| `connector` | `api/connector/routes.py` | Line 34 |

### Core Configuration

The `core/` directory contains:

- **`settings.py`**: A Pydantic `Settings` class that defines configuration parameters:
  - `AUTH_TYPE`: Authentication mode (`"simple_jwt"`, `"session_jwt"`, or `None`)
  - `LLM_PROVIDER`: LLM service (`"docsgpt"`, `"openai"`, `"google"`, etc.)
  - `LLM_NAME`: Model name (e.g., `"gpt-4o-mini"`)
  - `EMBEDDINGS_NAME`: Embedding model (default: `"huggingface_sentence-transformers/all-mpnet-base-v2"`)
  - `CELERY_BROKER_URL`: Redis URL for Celery broker (default: `"redis://localhost:6379/0"`)
  - `CELERY_RESULT_BACKEND`: Redis URL for results (default: `"redis://localhost:6379/1"`)
  - `MONGO_URI`: MongoDB connection string (default: `"mongodb://localhost:27017/docsgpt"`)
  - `VECTOR_STORE`: Vector database type (`"faiss"`, `"elasticsearch"`, `"qdrant"`, `"milvus"`, `"lancedb"`)
  - Integration keys: `GOOGLE_CLIENT_ID`, `GITHUB_ACCESS_TOKEN`, `API_KEY`, etc.

- **`logging_config.py`**: Configures application logging with `setup_logging()`

### Background Processing

Celery is configured for asynchronous task processing:

- **`celery_init.py`**: Initializes Celery app with Redis broker
- **`celeryconfig.py`**: Celery configuration (task routes, serialization, etc.)
- **`tasks/ingest.py`**: Document ingestion tasks (`ingest_task()`, `ingest_remote_task()`, etc.)

### LLM Integration (`llm/`)

The `llm/` directory provides a factory pattern for LLM providers:

- **`__init__.py`**: `LLMCreator` class that instantiates LLM wrappers
- Provider modules: `openai.py`, `google.py`, `anthropic.py`, `sagemaker.py`, `premai.py`, `ollama.py`, `llama_cpp.py`

### Vector Store Integration (`vectorstore/`)

The `vectorstore/` directory provides vector database abstractions:

- **`__init__.py`**: `VectorCreator` class for instantiating vector stores
- Store modules: `faiss.py`, `elasticsearch.py`, `qdrant.py`, `milvus.py`, `lancedb.py`

### Retriever System (`retriever/`)

The `retriever/` directory implements document retrieval strategies:

- **`base.py`**: `BaseRetriever` abstract class
- **`classic_rag.py`**: Standard RAG retrieval implementation

Sources:
- [application/app.py:1-116]()
- [application/wsgi.py:1-6]()
- [application/core/settings.py:1-138]()
- [application/requirements.txt:1-92]()
- [application/Dockerfile:1-88]()

## Flask API Structure

The Flask application in `app.py` registers four blueprints and configures middleware:

```mermaid
graph TD
    subgraph "Flask Application"
        App["app = Flask(__name__)<br/>(line 30)"]
        
        subgraph "Blueprint Registration (lines 31-34)"
            UserBP["user<br/>(api/user/routes.py)"]
            AnswerBP["answer<br/>(api/answer/__init__.py)"]
            InternalBP["internal<br/>(api/internal/routes.py)"]
            ConnectorBP["connector<br/>(api/connector/routes.py)"]
        end
        
        subgraph "Configuration (lines 35-42)"
            Config["app.config.update()<br/>UPLOAD_FOLDER='inputs'<br/>CELERY_BROKER_URL<br/>CELERY_RESULT_BACKEND<br/>MONGO_URI"]
            CeleryConfig["celery.config_from_object()<br/>('application.celeryconfig')"]
            ApiInit["api.init_app(app)"]
        end
        
        subgraph "Middleware"
            BeforeReq["@app.before_request<br/>authenticate_request()<br/>(lines 91-101)"]
            AfterReq["@app.after_request<br/>after_request()<br/>(lines 104-111)"]
        end
        
        subgraph "Routes"
            HomeRoute["@app.route('/')<br/>home() (lines 63-68)"]
            ConfigRoute["@app.route('/api/config')<br/>get_config() (lines 71-77)"]
            TokenRoute["@app.route('/api/generate_token')<br/>generate_token() (lines 80-88)"]
        end
        
        App --> UserBP
        App --> AnswerBP
        App --> InternalBP
        App --> ConnectorBP
        App --> Config
        App --> CeleryConfig
        App --> ApiInit
        App --> BeforeReq
        App --> AfterReq
        App --> HomeRoute
        App --> ConfigRoute
        App --> TokenRoute
    end
    
    subgraph "External Dependencies"
        AuthModule["handle_auth()<br/>(auth.py, line 9)"]
        SettingsModule["settings<br/>(core/settings.py, line 21)"]
        CeleryModule["celery<br/>(celery_init.py, line 20)"]
        ApiModule["api<br/>(extensions.py)"]
    end
    
    BeforeReq --> AuthModule
    Config --> SettingsModule
    CeleryConfig --> CeleryModule
    ApiInit --> ApiModule
```

### Blueprint Endpoints

Each blueprint provides specific API functionality:

1. **`user` blueprint** (`api/user/routes.py`):
   - Agent management: `/api/create_agent`, `/api/update_agent`, `/api/delete_agent`
   - Source management: `/api/upload`, `/api/remote`, `/api/delete_source`
   - Prompt management: `/api/create_prompt`, `/api/update_prompt`
   - Tool management: `/api/create_tool`, `/api/update_tool`
   - API keys: `/api/create_api_key`, `/api/delete_api_key`
   - Analytics: `/api/get_analytics`, `/api/get_logs`

2. **`answer` blueprint** (`api/answer/__init__.py`):
   - Question answering: `/api/answer` (streaming and non-streaming)
   - Conversation management: `/api/conversations`, `/api/conversation`
   - Feedback: `/api/feedback`
   - Sharing: `/api/share`, `/api/get_shared_conversation`

3. **`internal` blueprint** (`api/internal/routes.py`):
   - Document indexing: `/api/upload_index`
   - Chunk management: `/api/get_chunks`, `/api/update_chunk`, `/api/delete_chunk`
   - Task status: `/api/task_status`

4. **`connector` blueprint** (`api/connector/routes.py`):
   - Google Drive: `/api/connectors/google-drive`
   - GitHub: `/api/connectors/github`
   - OAuth callbacks: `/api/connectors/callback`

### Authentication Flow

The `@app.before_request` decorator calls `authenticate_request()` which:

1. Checks `settings.AUTH_TYPE` (lines 44-60 in `app.py`)
2. If `"simple_jwt"`: generates a single token for user `"local"`
3. If `"session_jwt"`: requires unique tokens per user via `/api/generate_token`
4. Calls `handle_auth(request)` from `auth.py`
5. Sets `request.decoded_token` with user information

### CORS Configuration

The `@app.after_request` decorator adds CORS headers (lines 104-111):
- `Access-Control-Allow-Origin: *`
- `Access-Control-Allow-Headers: Content-Type, Authorization`
- `Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS`

Sources:
- [application/app.py:30-42]() (blueprints and configuration)
- [application/app.py:44-60]() (JWT setup)
- [application/app.py:63-88]() (routes)
- [application/app.py:91-101]() (authentication middleware)
- [application/app.py:104-111]() (CORS middleware)

## Frontend Structure (`frontend/`)

The frontend is a React + TypeScript application built with Vite:

```mermaid
graph TD
    subgraph "frontend/ Directory"
        PackageJSON["package.json"]
        ViteConfig["vite.config.ts"]
        TsConfig["tsconfig.json"]
        TailwindConfig["tailwind.config.js"]
        
        subgraph "src/ Directory"
            Main["main.tsx"]
            AppTsx["App.tsx"]
            NavTsx["Navigation.tsx"]
            
            subgraph "conversation/ - Chat UI"
                ConversationTsx["Conversation.tsx"]
                SharedConvTsx["SharedConversation.tsx"]
                ConvSlice["conversationSlice.ts"]
                SharedConvSlice["sharedConversationSlice.ts"]
            end
            
            subgraph "agents/ - Agent Management"
                AgentsIndex["index.tsx"]
                AgentTypes["types.ts"]
                SharedAgentGate["SharedAgentGate.tsx"]
            end
            
            subgraph "settings/ - Settings Pages"
                SettingsIndex["index.tsx"]
                SourcesTab["SourcesTab.tsx"]
                GeneralTab["GeneralTab.tsx"]
            end
            
            subgraph "upload/ - Document Upload"
                UploadModal["Upload.tsx"]
                UploadSlice["uploadSlice.ts"]
            end
            
            subgraph "preferences/ - Redux State"
                PrefSlice["preferenceSlice.ts"]
                PrefApi["preferenceApi.ts"]
            end
            
            subgraph "components/ - Reusable UI"
                Components["AgentImage.tsx,<br/>ActionButtons.tsx,<br/>Spinner.tsx, etc."]
            end
            
            subgraph "api/services/ - API Layer"
                UserService["userService.ts"]
                ConvService["conversationService.ts"]
            end
            
            subgraph "hooks/ - Custom Hooks"
                HooksIndex["index.ts<br/>(useMediaQuery, useDarkTheme,<br/>useOutsideAlerter, useLoaderState)"]
                TokenAuth["useTokenAuth.ts"]
            end
            
            subgraph "locale/ - i18n"
                I18n["i18n.ts"]
                Translations["en/, es/, fr/, de/, etc."]
            end
        end
        
        Main --> AppTsx
        AppTsx --> NavTsx
        AppTsx --> ConversationTsx
        AppTsx --> AgentsIndex
        AppTsx --> SettingsIndex
        AppTsx --> SharedConvTsx
        AppTsx --> SharedAgentGate
    end
```

### Main Application Files

| File | Purpose | Key Components/Functions |
|------|---------|--------------------------|
| `main.tsx` | Entry point | Renders `<App />` with Redux Provider and React Router |
| `App.tsx` | Root component | `AuthWrapper`, `MainLayout`, route definitions |
| `Navigation.tsx` | Sidebar navigation | Agent list, conversation history, settings links |

### Route Structure

The application defines these routes in `App.tsx` (lines 77-92):

```
<Routes>
  <Route element={<AuthWrapper><MainLayout /></AuthWrapper>}>
    <Route index element={<Conversation />} />
    <Route path="/settings/*" element={<Setting />} />
    <Route path="/agents/*" element={<Agents />} />
  </Route>
  <Route path="/share/:identifier" element={<SharedConversation />} />
  <Route path="/shared/agent/:agentId" element={<SharedAgentGate />} />
  <Route path="/*" element={<PageNotFound />} />
</Routes>
```

### Redux State Management

The application uses Redux Toolkit with these slices:

| Slice | File | State Managed |
|-------|------|---------------|
| `conversationSlice` | `conversation/conversationSlice.ts` | Active conversation queries, streaming status |
| `sharedConversationSlice` | `conversation/sharedConversationSlice.ts` | Shared conversation data |
| `preferenceSlice` | `preferences/preferenceSlice.ts` | User preferences, agents, sources, conversations |
| `uploadSlice` | `upload/uploadSlice.ts` | Document upload state and progress |

### Custom Hooks

Located in `hooks/index.ts` and `hooks/useTokenAuth.ts`:

| Hook | Purpose | Returns |
|------|---------|---------|
| `useMediaQuery()` | Responsive design | `{ isMobile, isTablet, isDesktop }` |
| `useDarkTheme()` | Theme management | `[isDarkTheme, toggleTheme, componentMounted]` |
| `useOutsideAlerter()` | Click outside detection | `void` (side effect) |
| `useLoaderState()` | Loading state with delay | `[state, setLoaderState]` |
| `useTokenAuth()` | JWT authentication | `{ isAuthLoading, showTokenModal, handleTokenSubmit }` |

### API Services

The `api/services/` directory provides abstraction over fetch calls:

- **`userService.ts`**: Agent, source, prompt, tool, API key operations
- **`conversationService.ts`**: Conversation CRUD, sharing operations

### Component Organization

| Directory | Purpose | Example Components |
|-----------|---------|-------------------|
| `conversation/` | Chat interface | `Conversation.tsx`, `ConversationBubble.tsx`, `ConversationTile.tsx` |
| `agents/` | Agent management | `index.tsx`, `SharedAgentGate.tsx` |
| `settings/` | Settings pages | `SourcesTab.tsx`, `GeneralTab.tsx`, `APIKeysTab.tsx` |
| `upload/` | Document upload | `Upload.tsx`, `IngestorModal.tsx` |
| `components/` | Reusable UI | `AgentImage.tsx`, `ActionButtons.tsx`, `Spinner.tsx` |
| `modals/` | Modal dialogs | `DeleteConvModal.tsx`, `JWTModal.tsx` |

### Internationalization

The `locale/` directory contains i18n configuration:

- **`i18n.ts`**: Configures react-i18next with 6 languages
- Translation directories: `en/`, `es/`, `fr/`, `de/`, `zh/`, `pt/`

### Build Configuration

| File | Purpose |
|------|---------|
| `vite.config.ts` | Vite build configuration with React plugin and SVGR |
| `tsconfig.json` | TypeScript compiler options |
| `tailwind.config.js` | Tailwind CSS configuration with custom theme |
| `.eslintrc.json` | ESLint rules for code quality |
| `.prettierrc` | Prettier formatting rules |

Sources:
- [frontend/src/App.tsx:1-96]()
- [frontend/src/Navigation.tsx:1-654]()
- [frontend/package.json:1-75]()
- [frontend/src/hooks/index.ts:1-135]()

## Documentation Structure (`docs/`)

The documentation is built with Next.js and Nextra:

```mermaid
graph TD
    subgraph "docs/ Directory"
        NextConfig["next.config.js"]
        ThemeConfig["theme.config.jsx"]
        PackageJSON["package.json"]
        
        subgraph "pages/ Directory"
            Index["index.mdx"]
            AppMdx["_app.mdx"]
            
            subgraph "Content Pages (MDX)"
                Quickstart["quickstart.mdx"]
                Deploying["Deploying/*.mdx"]
                Developing["Developing/*.mdx"]
                Extensions["Extensions/*.mdx"]
            end
        end
        
        subgraph "Configuration"
            NextConfig -- "withNextra(nextraConfig)" --> ThemeConfig
            ThemeConfig -- "logo, project, chat, etc." --> Config["Theme Configuration"]
        end
        
        subgraph "Widget Integration"
            AppMdx -- "DocsGPTWidget component" --> WidgetIntegration["Live Widget in Docs"]
        end
        
        PackageJSON -- "dependencies" --> NextraTheme["nextra-theme-docs"]
        PackageJSON -- "dependencies" --> NextJS["next"]
    end
```

### Key Files

| File | Purpose | Key Features |
|------|---------|--------------|
| `next.config.js` | Next.js configuration | `withNextra()` wrapper, theme settings |
| `theme.config.jsx` | Nextra theme config | Logo, navigation, footer, chat links, feedback |
| `pages/_app.mdx` | Custom App component | Integrates DocsGPTWidget for live demos |
| `pages/index.mdx` | Documentation homepage | Feature cards, quickstart links |

### Documentation Pages

The `pages/` directory is organized by topic:

```
pages/
├── index.mdx                    # Homepage
├── quickstart.mdx               # Getting started guide
├── Deploying/
│   ├── Docker-Deploying.mdx
│   ├── DocsGPT-Settings.mdx
│   └── Development-Environment.mdx
├── Developing/
│   ├── Frontend.mdx
│   ├── Backend.mdx
│   └── Architecture.mdx
└── Extensions/
    ├── React-Widget.mdx
    ├── HTML-Widget.mdx
    └── Discord-Bot.mdx
```

### Theme Configuration

`theme.config.jsx` configures:

- **Logo**: DocsGPT branding
- **Project links**: GitHub repository
- **Chat**: Discord community link
- **Footer**: Copyright and social links
- **Navigation**: Automatic page navigation
- **Search**: Algolia DocSearch integration (if configured)
- **Dark mode**: System preference detection

### Widget Integration

The `pages/_app.mdx` file embeds the DocsGPT widget:

```jsx
<DocsGPTWidget
  apiHost="https://app.docsgpt.cloud"
  selectDocs={["default"]}
  apiKey="..."
/>
```

This provides live chat functionality throughout the documentation.

### Build Process

| Command | Purpose |
|---------|---------|
| `yarn dev` | Start development server on port 3000 |
| `yarn build` | Build static site for production |
| `yarn start` | Serve production build |

Sources:
- [docs/quickstart.mdx:1-122]()

## Dependencies and Build Tools

### Backend Dependencies (`application/requirements.txt`)

The Python backend has 92 dependencies:

| Category | Key Packages | Version |
|----------|-------------|---------|
| Web Framework | Flask, flask-restx, gunicorn | 3.1.1, 1.3.0, 23.0.0 |
| Task Processing | celery, redis, kombu | 5.4.0, 5.2.1, 5.4.2 |
| Database | pymongo, psycopg2-binary | 4.11.3, 2.9.10 |
| LLM Integration | openai, anthropic, google-genai | 1.78.1, 0.49.0, 1.3.0 |
| Langchain | langchain, langchain-community, langchain-core, langchain-openai | 0.3.20, 0.3.19, 0.3.59, 0.3.16 |
| Vector Stores | faiss-cpu, elasticsearch (via langchain) | 1.9.0.post1 |
| Embeddings | sentence-transformers, torch, transformers | 3.3.1, 2.7.0, 4.51.3 |
| Document Processing | pypdf, python-docx, beautifulsoup4, docx2txt, python-pptx, openpyxl, ebooklib | 5.5.0, 1.0.2, 4.13.4, 0.8, 1.0.2, 3.1.5, 0.18 |
| Authentication | python-jose, cryptography | 3.4.0, 42.0.8 |
| MCP Integration | fastmcp | 2.11.0 |
| Utilities | python-dotenv, requests, tiktoken, pydantic | -, 2.32.3, 0.8.0, - |

### Frontend Dependencies (`frontend/package.json`)

Production dependencies (22 packages):

| Category | Packages |
|----------|----------|
| Core | react@19.1.0, react-dom@19.0.0 |
| State Management | @reduxjs/toolkit@2.8.2, react-redux@9.2.0 |
| Routing | react-router-dom@7.6.1 |
| UI Libraries | chart.js@4.4.4, react-chartjs-2@5.3.0, mermaid@11.12.0 |
| Internationalization | i18next@25.5.3, react-i18next@15.4.0, i18next-browser-languagedetector@8.0.2 |
| Markdown | react-markdown@9.0.1, remark-gfm@4.0.0, remark-math@6.0.0, rehype-katex@7.0.1, react-syntax-highlighter@15.6.1 |
| File Upload | react-dropzone@14.3.8 |
| Google Drive | react-google-drive-picker@1.2.2 |
| Utilities | lodash@4.17.21, clsx@2.1.1, copy-to-clipboard@3.3.3, tailwind-merge@3.3.1 |

Development dependencies (29 packages):

| Category | Packages |
|----------|----------|
| Build Tools | vite@6.3.5, @vitejs/plugin-react@4.3.4, vite-plugin-svgr@4.3.0 |
| TypeScript | typescript@5.8.3, @types/react@19.1.8, @types/react-dom@19.0.0, etc. |
| Styling | tailwindcss@4.1.11, @tailwindcss/postcss@4.1.10, postcss@8.4.49 |
| Linting | eslint@8.57.1, prettier@3.5.3, husky@8.0.0, lint-staged@15.3.0 |

### Extensions Dependencies

The `extensions/` directory contains additional packages:

- **`react-widget/`**: Standalone React widget published as `docsgpt-react` on npm
- **`discord-bot/`**: Discord bot integration
- **`html-widget/`**: Vanilla JavaScript widget published as `docsgpt`

### Build Scripts

Frontend build scripts (`frontend/package.json`):

```json
{
  "dev": "vite",
  "build": "tsc && vite build",
  "preview": "vite preview",
  "lint": "eslint ./src --ext .jsx,.js,.ts,.tsx",
  "lint-fix": "eslint ./src --ext .jsx,.js,.ts,.tsx --fix",
  "format": "prettier ./src --write"
}
```

Backend deployment:

- Development: `python -m application.app` (port 7091)
- Production: `gunicorn -w 1 --timeout 120 --bind 0.0.0.0:7091 --preload application.wsgi:app`

Sources:
- [application/requirements.txt:1-92]()
- [frontend/package.json:21-74]()
- [README.md:144-153]()

## Data Flow Architecture

The following diagram shows how data flows through the DocsGPT system:

```mermaid
flowchart TD
    subgraph "User Interaction"
        UI["Frontend UI (React)"]
        Query["User Query"]
    end
    
    subgraph "API Layer (Flask)"
        Endpoints["API Endpoints"]
        Auth["Authentication Middleware"]
        Celery["Celery Tasks"]
    end
    
    subgraph "Core Processing"
        RAG["RAG Pipeline"]
        LLM["LLM Service"]
        Retriever["Vector Store Retriever"]
    end
    
    subgraph "Storage"
        VectorDB["Vector Store (FAISS/Elasticsearch/etc)"]
        MongoDB["MongoDB (Conversations/Settings)"]
    end
    
    Query --> UI
    UI -- "HTTP Request" --> Endpoints
    Endpoints -- "validate_token()" --> Auth
    
    Endpoints -- "async tasks" --> Celery
    Endpoints -- "gen()" --> RAG
    
    RAG -- "query()" --> Retriever
    RAG -- "prompt + context" --> LLM
    Retriever -- "similarity search" --> VectorDB
    
    LLM -- "Response" --> Endpoints
    Endpoints -- "JSON Response" --> UI
    
    Endpoints -- "save()" --> MongoDB
```

This diagram shows the complete flow from user input to response generation, including how different components interact with each other.

Sources:
- [application/app.py:63-88]() (endpoints)
- [application/app.py:91-102]() (authentication)

## Deployment Configuration

DocsGPT includes Docker configuration for containerized deployment:

```mermaid
graph TD
    subgraph "Docker Setup (application/Dockerfile)"
        Builder["Builder Stage"]
        Final["Final Stage"]
        
        subgraph "Builder Stage Steps"
            Python["Install Python 3.12"]
            Model["Download Embeddings Model"]
            Rust["Install Rust"]
            Venv["Setup Python venv"]
            Reqs["Install Requirements"]
        end
        
        subgraph "Final Stage Steps"
            SetupPy["Install Python 3.12"]
            CopyVenv["Copy venv from builder"]
            CopyModels["Copy models from builder"]
            CopyApp["Copy application code"]
            SetupUser["Create non-root user"]
            ConfigureApp["Set environment variables"]
        end
        
        Builder --> Python
        Builder --> Model
        Builder --> Rust
        Builder --> Venv
        Builder --> Reqs
        
        Builder -- "COPY --from=builder" --> Final
        
        Final --> SetupPy
        Final --> CopyVenv
        Final --> CopyModels
        Final --> CopyApp
        Final --> SetupUser
        Final --> ConfigureApp
        
        Final -- "CMD" --> Gunicorn["gunicorn application.wsgi:app"]
    end
```

The Docker configuration:
- Uses a multi-stage build process to optimize image size
- Sets up Python 3.12
- Pre-downloads embedding models for faster startup
- Creates a virtual environment with all dependencies
- Sets up a non-root user for security
- Configures Gunicorn for production deployment

Sources:
- [application/Dockerfile:1-87]()
- [application/wsgi.py:1-6]()

## Development Environment

For local development:

1. **Backend**: Run the Flask development server:
   ```bash
   python -m application.app
   ```

2. **Frontend**: Use Vite development server:
   ```bash
   cd frontend
   npm run dev
   ```

3. **Documentation**: Run Next.js development server:
   ```bash
   cd docs
   yarn dev
   ```

The development environment includes:
- Hot reloading for the frontend (Vite)
- Automatic code formatting (ESLint, Prettier)
- Type checking (TypeScript)
- Git hooks for pre-commit validation (Husky)

Sources:
- [frontend/package.json:6-14]() (scripts)
- [docs/package.json:2-6]() (scripts)
- [application/app.py:115-116]() (Flask development server)

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/index.css](frontend/src/index.css)

</details>



This guide covers development practices and architectural patterns for the DocsGPT frontend application. It documents the React component structure, Redux state management, TypeScript conventions, and styling patterns used throughout the codebase.

For backend development patterns, see [Backend Development](#7.3). For internationalization, see [Internationalization (i18n)](#7.4).

---

## Technology Stack

The frontend is built with the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.1.0 | UI component framework |
| TypeScript | 5.8.3 | Type-safe JavaScript |
| Vite | 6.3.5 | Build tool and dev server |
| Redux Toolkit | 2.8.2 | State management |
| React Router | 7.6.1 | Client-side routing |
| Tailwind CSS | 4.1.11 | Utility-first styling |
| React Markdown | 9.0.1 | Markdown rendering |
| i18next | 25.5.3 | Internationalization |

The project uses Vite for fast development builds and hot module replacement. The development server runs on port 5173 by default.

**Sources:** [frontend/package.json:1-76]()

---

## Project Structure

```mermaid
graph TB
    subgraph "Frontend Directory"
        SrcDir["src/"]
        PublicDir["public/"]
        ConfigFiles["Configuration Files"]
    end
    
    subgraph "src/ Organization"
        Components["components/<br/>Reusable UI components"]
        Conversation["conversation/<br/>ConversationBubble,<br/>ConversationMessages,<br/>conversationSlice"]
        Agents["agents/<br/>Agent management UI"]
        Settings["settings/<br/>Settings pages"]
        Upload["upload/<br/>Upload components,<br/>uploadSlice"]
        Preferences["preferences/<br/>preferenceSlice"]
        API["api/<br/>API service layer"]
        Assets["assets/<br/>SVG icons, images"]
        Locale["locale/<br/>i18n translations"]
        Hooks["hooks/<br/>Custom React hooks"]
    end
    
    subgraph "Key Entry Points"
        MainTs["main.tsx<br/>React root mount"]
        AppTsx["App.tsx<br/>Route configuration"]
        IndexCss["index.css<br/>Tailwind & global styles"]
    end
    
    subgraph "Configuration"
        ViteConfig["vite.config.ts"]
        TsConfig["tsconfig.json"]
        TailwindConfig["tailwind.config.ts"]
        EslintConfig[".eslintrc"]
    end
    
    SrcDir --> Components
    SrcDir --> Conversation
    SrcDir --> Agents
    SrcDir --> Settings
    SrcDir --> Upload
    SrcDir --> Preferences
    SrcDir --> API
    SrcDir --> Assets
    SrcDir --> Locale
    SrcDir --> Hooks
    SrcDir --> MainTs
    SrcDir --> AppTsx
    SrcDir --> IndexCss
    
    ConfigFiles --> ViteConfig
    ConfigFiles --> TsConfig
    ConfigFiles --> TailwindConfig
    ConfigFiles --> EslintConfig
```

**Sources:** [frontend/package.json:1-76](), [frontend/src/App.tsx:1-96]()

---

## Application Architecture

### Component Hierarchy and Routing

```mermaid
graph TB
    Main["main.tsx<br/>ReactDOM.createRoot"]
    App["App.tsx<br/>Routes container"]
    
    subgraph "Authenticated Routes"
        MainLayout["MainLayout<br/>Navigation + Outlet"]
        Navigation["Navigation.tsx<br/>Sidebar with agents/chats"]
        ActionButtons["ActionButtons<br/>New chat, Share"]
        UploadToast["UploadToast<br/>Upload progress"]
    end
    
    subgraph "Main Routes"
        ConversationRoute["/ → Conversation.tsx"]
        SettingsRoute["/settings/* → Setting.tsx"]
        AgentsRoute["/agents/* → Agents.tsx"]
    end
    
    subgraph "Public Routes"
        SharedConv["/share/:identifier<br/>SharedConversation"]
        SharedAgent["/shared/agent/:agentId<br/>SharedAgentGate"]
    end
    
    subgraph "Core Conversation Components"
        Conversation["Conversation.tsx<br/>Main chat interface"]
        ConvMessages["ConversationMessages.tsx<br/>Message list renderer"]
        ConvBubble["ConversationBubble.tsx<br/>Individual messages"]
        MessageInput["MessageInput.tsx<br/>Text input with attachments"]
        Hero["Hero.tsx<br/>Empty state"]
    end
    
    Main --> App
    App --> MainLayout
    App --> SharedConv
    App --> SharedAgent
    
    MainLayout --> Navigation
    MainLayout --> ActionButtons
    MainLayout --> UploadToast
    MainLayout --> ConversationRoute
    MainLayout --> SettingsRoute
    MainLayout --> AgentsRoute
    
    ConversationRoute --> Conversation
    Conversation --> ConvMessages
    Conversation --> MessageInput
    ConvMessages --> ConvBubble
    ConvMessages --> Hero
```

The `App` component wraps authenticated routes with `AuthWrapper` that checks JWT token validity before rendering. The `MainLayout` provides the navigation sidebar and action buttons that persist across route changes.

**Sources:** [frontend/src/App.tsx:1-96](), [frontend/src/Navigation.tsx:1-654](), [frontend/src/conversation/Conversation.tsx:1-198]()

---

## Redux State Management

### Store Architecture

```mermaid
graph LR
    subgraph "Redux Store"
        Store["store.ts<br/>configureStore"]
    end
    
    subgraph "State Slices"
        ConvSlice["conversationSlice<br/>queries[], status,<br/>conversationId"]
        PrefSlice["preferenceSlice<br/>selectedDocs, chunks,<br/>token, selectedAgent"]
        UploadSlice["uploadSlice<br/>attachments[],<br/>uploadProgress"]
        SharedConvSlice["sharedConversationSlice<br/>Public conversation state"]
    end
    
    subgraph "Async Thunks"
        FetchAnswer["fetchAnswer<br/>createAsyncThunk"]
        HandleStreaming["handleFetchAnswerSteaming<br/>Server-Sent Events"]
    end
    
    subgraph "Selectors"
        SelectQueries["selectQueries"]
        SelectStatus["selectStatus"]
        SelectToken["selectToken"]
        SelectAgent["selectSelectedAgent"]
    end
    
    Store --> ConvSlice
    Store --> PrefSlice
    Store --> UploadSlice
    Store --> SharedConvSlice
    
    ConvSlice --> FetchAnswer
    FetchAnswer --> HandleStreaming
    
    ConvSlice --> SelectQueries
    ConvSlice --> SelectStatus
    PrefSlice --> SelectToken
    PrefSlice --> SelectAgent
```

**Sources:** [frontend/src/conversation/conversationSlice.ts:1-399]()

### Conversation State Flow

```mermaid
sequenceDiagram
    participant UI as "Component"
    participant Dispatch as "dispatch"
    participant Slice as "conversationSlice"
    participant Thunk as "fetchAnswer"
    participant API as "API Handler"
    participant SSE as "Server-Sent Events"
    
    UI->>Dispatch: handleQuestion(question)
    Dispatch->>Slice: addQuery({prompt, attachments})
    Dispatch->>Thunk: fetchAnswer({question, indx})
    Thunk->>API: handleFetchAnswerSteaming()
    
    API->>SSE: Connect to /api/answer
    
    loop Streaming Response
        SSE-->>Thunk: {type: 'id', id: conversationId}
        Thunk->>Slice: updateConversationId()
        
        SSE-->>Thunk: {type: 'thought', thought: text}
        Thunk->>Slice: updateThought()
        
        SSE-->>Thunk: {type: 'source', source: [...]}
        Thunk->>Slice: updateStreamingSource()
        
        SSE-->>Thunk: {type: 'tool_call', data: {...}}
        Thunk->>Slice: updateToolCall()
        
        SSE-->>Thunk: {type: 'answer', answer: chunk}
        Thunk->>Slice: updateStreamingQuery()
    end
    
    SSE-->>Thunk: {type: 'end'}
    Thunk->>Slice: setStatus('idle')
```

The conversation slice uses `createAsyncThunk` for handling asynchronous answer generation. When streaming is enabled (`VITE_API_STREAMING=true`), the system processes Server-Sent Events incrementally, updating the UI in real-time as each event arrives.

**Sources:** [frontend/src/conversation/conversationSlice.ts:33-227](), [frontend/src/conversation/Conversation.tsx:50-89]()

### State Slice Patterns

Each Redux slice follows a consistent pattern:

| Pattern | Implementation | Example |
|---------|----------------|---------|
| Initial State | Define TypeScript interface | `ConversationState` with `queries[]`, `status`, `conversationId` |
| Reducers | Synchronous state updates | `addQuery`, `updateQuery`, `setStatus` |
| Async Thunks | Asynchronous operations | `fetchAnswer` for API calls |
| Selectors | Memoized state access | `selectQueries`, `selectStatus` |
| Extra Reducers | Handle thunk lifecycle | `pending`, `fulfilled`, `rejected` |

Example reducer pattern from [frontend/src/conversation/conversationSlice.ts:232-376]():

```typescript
conversationSlice = createSlice({
  name: 'conversation',
  initialState,
  reducers: {
    addQuery(state, action: PayloadAction<Query>) { ... },
    updateStreamingQuery(state, action) { ... }
  },
  extraReducers(builder) {
    builder
      .addCase(fetchAnswer.pending, (state) => { ... })
      .addCase(fetchAnswer.rejected, (state, action) => { ... })
  }
})
```

**Sources:** [frontend/src/conversation/conversationSlice.ts:229-376]()

---

## Component Patterns

### Conversation Components

The conversation UI is built from nested components with clear separation of concerns:

```mermaid
graph TB
    subgraph "Conversation.tsx"
        ConvRoot["Conversation Component<br/>- Manages question submission<br/>- Handles feedback<br/>- Coordinates state"]
    end
    
    subgraph "ConversationMessages.tsx"
        ConvMessages["ConversationMessages<br/>- Renders message list<br/>- Auto-scroll behavior<br/>- Empty state (Hero)"]
    end
    
    subgraph "ConversationBubble.tsx"
        BubbleRoot["ConversationBubble<br/>forwardRef component"]
        
        QuestionBubble["Question Rendering<br/>- User avatar<br/>- Edit functionality<br/>- Attached files<br/>- Collapsible text"]
        
        AnswerBubble["Answer Rendering<br/>- DocsGPT avatar<br/>- Markdown content<br/>- Sources display<br/>- Tool calls<br/>- Feedback buttons"]
        
        MarkdownProc["Markdown Processing<br/>- preprocessLaTeX()<br/>- processMarkdownContent()<br/>- Mermaid detection"]
        
        ReactMarkdown["ReactMarkdown<br/>- Code highlighting<br/>- Tables<br/>- Math (KaTeX)<br/>- Custom components"]
        
        MermaidRenderer["MermaidRenderer<br/>Diagram rendering"]
    end
    
    subgraph "Supporting Components"
        Sources["Sources Component<br/>Clickable citations"]
        ToolCalls["ToolCalls Component<br/>Accordion with args/response"]
        Thought["Thought Component<br/>Collapsible reasoning"]
        CopyButton["CopyButton"]
        SpeakButton["TextToSpeechButton"]
    end
    
    ConvRoot --> ConvMessages
    ConvMessages --> BubbleRoot
    BubbleRoot --> QuestionBubble
    BubbleRoot --> AnswerBubble
    
    AnswerBubble --> MarkdownProc
    MarkdownProc --> ReactMarkdown
    MarkdownProc --> MermaidRenderer
    
    AnswerBubble --> Sources
    AnswerBubble --> ToolCalls
    AnswerBubble --> Thought
    AnswerBubble --> CopyButton
    AnswerBubble --> SpeakButton
```

**Sources:** [frontend/src/conversation/Conversation.tsx:1-198](), [frontend/src/conversation/ConversationMessages.tsx:1-241](), [frontend/src/conversation/ConversationBubble.tsx:1-900]()

### ConversationBubble Implementation

The `ConversationBubble` component is a sophisticated message renderer that handles both questions and answers:

**Question Rendering** [frontend/src/conversation/ConversationBubble.tsx:113-229]():
- User avatar and message text
- Attached files displayed as chips with file names
- Edit mode with textarea and update/cancel buttons
- Collapsible text for long questions with chevron toggle

**Answer Rendering** [frontend/src/conversation/ConversationBubble.tsx:230-625]():
- Sources displayed as grid of cards (up to 3 visible, "view more" for additional)
- Tool calls in expandable accordions showing arguments and responses
- Thought/reasoning section (collapsible)
- Main answer with markdown processing:
  - LaTeX preprocessing (`\[...\]` → `$$...$$`, `\(...\)` → `$...$`)
  - Mermaid diagram extraction and rendering
  - Code blocks with syntax highlighting via `react-syntax-highlighter`
  - Tables, lists, and inline code
- Action buttons: Copy, Text-to-Speech, Like/Dislike feedback

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:45-627]()

### Message Input Component

The `MessageInput` component provides the chat input interface:

```mermaid
graph TB
    subgraph "MessageInput Component"
        Input["Textarea<br/>- Auto-resize<br/>- Enter to submit<br/>- Shift+Enter for newline"]
        
        SourceBtn["Source Selection Button<br/>Opens SourcePopup"]
        ToolBtn["Tool Selection Button<br/>Opens ToolPopup"]
        AttachBtn["Attachment Button<br/>File upload trigger"]
        SubmitBtn["Submit Button<br/>Disabled while loading"]
    end
    
    subgraph "Popups"
        SourcePopup["SourcePopup.tsx<br/>- List of sources<br/>- Chunks configuration<br/>- Token limit"]
        
        ToolPopup["ToolPopup.tsx<br/>- Available tools<br/>- Enable/disable toggles"]
    end
    
    subgraph "Attachment Flow"
        FileInput["Hidden file input"]
        XHRUpload["XHR upload with progress"]
        UploadSlice["uploadSlice state<br/>Track upload progress"]
        AttachmentChip["Display uploaded files"]
    end
    
    Input --> SubmitBtn
    SourceBtn --> SourcePopup
    ToolBtn --> ToolPopup
    AttachBtn --> FileInput
    FileInput --> XHRUpload
    XHRUpload --> UploadSlice
    UploadSlice --> AttachmentChip
```

The message input supports file attachments through XHR uploads with progress tracking. Files are uploaded immediately when selected, and their IDs are included when submitting the question.

**Sources:** [frontend/src/components/MessageInput.tsx]() (referenced in conversation context)

### Navigation Component

The `Navigation` component renders the sidebar with agent selection and conversation history:

**Key Features** [frontend/src/Navigation.tsx:61-653]():
- **Pinned Agents Section**: Shows up to 3 pinned agents, then fills with recently used agents
- **Agent Selection**: Clicking an agent resets conversation and sets `selectedAgent`
- **Conversation List**: Displays past conversations with edit/delete actions
- **Settings Link**: Navigate to settings page
- **Social Links**: Discord, Twitter/X, GitHub

**Responsive Behavior**:
- Desktop: Toggle sidebar open/closed
- Mobile/Tablet: Overlay with backdrop, auto-close on navigation

**State Management**:
- Fetches agents and conversations on mount
- Updates conversation list after deletions
- Toggles agent pin status via API calls

**Sources:** [frontend/src/Navigation.tsx:1-654]()

---

## TypeScript Patterns

### Type Definitions

The codebase uses TypeScript extensively for type safety. Key type definitions are colocated with their respective modules:

**Conversation Types** [frontend/src/conversation/conversationModels.ts:1-69]():
```typescript
type MESSAGE_TYPE = 'QUESTION' | 'ANSWER' | 'ERROR'
type Status = 'idle' | 'loading' | 'failed'
type FEEDBACK = 'LIKE' | 'DISLIKE' | null

interface Query {
  prompt: string
  response?: string
  feedback?: FEEDBACK
  conversationId?: string | null
  thought?: string
  sources?: { title: string; text: string; link: string }[]
  tool_calls?: ToolCallsType[]
  error?: string
  attachments?: { id: string; fileName: string }[]
  structured?: boolean
  schema?: object
}
```

**Component Props**:
- Use inline interfaces for component props
- Export shared interfaces when reused across components
- Prefer explicit types over `any`

**Redux State**:
- Define state interfaces separately from slice definitions
- Use `PayloadAction<T>` for typed action payloads
- Typed selectors with `RootState`

**Sources:** [frontend/src/conversation/conversationModels.ts:1-69]()

---

## Styling with Tailwind CSS

### Tailwind Configuration

The project uses Tailwind CSS 4.x with custom theme extensions defined in [frontend/src/index.css:1-706]():

**Custom Colors** [frontend/src/index.css:8-81]():
- Extended color palette with semantic names: `eerie-black`, `purple-30`, `raisin-black`, `bright-gray`, etc.
- Dark mode colors: `chinese-black`, `dark-charcoal`, `gun-metal`
- Consistent naming across light/dark themes

**Custom Utilities** [frontend/src/index.css:101-149]():
```css
@utility no-scrollbar { /* Hide scrollbar completely */ }
@utility scrollbar-thin { /* Thin scrollbar with custom colors */ }
@utility table-default { /* Styled table defaults */ }
```

**Dark Mode**:
- Uses `.dark` class on body element
- Conditional styles via `dark:` prefix
- Theme toggled via `useDarkTheme` hook

**Sources:** [frontend/src/index.css:1-706]()

### Component Styling Patterns

**Responsive Classes**:
```tsx
className="hidden md:block lg:flex"
```

**Dark Mode Variants**:
```tsx
className="bg-gray-100 dark:bg-raisin-black text-black dark:text-white"
```

**Hover States**:
```tsx
className="hover:bg-gray-200 dark:hover:bg-dark-charcoal transition-colors"
```

**Conditional Classes with Template Literals**:
```tsx
className={`flex ${isActive ? 'bg-purple-30' : 'bg-transparent'} rounded-lg`}
```

**Sources:** [frontend/src/Navigation.tsx:1-654](), [frontend/src/conversation/ConversationBubble.tsx:1-900]()

---

## Custom Hooks

The codebase includes several custom React hooks for common functionality:

```mermaid
graph TB
    subgraph "hooks/index.ts"
        useOutsideAlerter["useOutsideAlerter<br/>Click outside detection<br/>Escape key handling"]
        
        useMediaQuery["useMediaQuery<br/>Responsive breakpoints<br/>isMobile, isTablet, isDesktop"]
        
        useDarkTheme["useDarkTheme<br/>Theme state management<br/>localStorage persistence<br/>System preference detection"]
        
        useLoaderState["useLoaderState<br/>Delayed state transitions<br/>For smoother UX"]
    end
    
    subgraph "Other Custom Hooks"
        useTokenAuth["useTokenAuth<br/>JWT validation<br/>Auth modal control"]
        
        useDefaultDocument["useDefaultDocument<br/>Set default source<br/>On app mount"]
    end
```

### useOutsideAlerter

Detects clicks outside a referenced element and calls a handler. Optionally handles Escape key:

```typescript
useOutsideAlerter(ref, () => setIsOpen(false), [isOpen], true)
```

**Sources:** [frontend/src/hooks/index.ts:3-34]()

### useMediaQuery

Provides reactive breakpoint detection:

```typescript
const { isMobile, isTablet, isDesktop } = useMediaQuery()
```

Breakpoints:
- Mobile: ≤768px
- Tablet: ≤1023px (and not mobile)
- Desktop: ≥1024px

**Sources:** [frontend/src/hooks/index.ts:36-66]()

### useDarkTheme

Manages dark mode state with localStorage persistence and system preference detection:

```typescript
const [isDarkTheme, toggleTheme, componentMounted] = useDarkTheme()
```

- Reads initial theme from localStorage or system preference
- Toggles `.dark` class on body element
- Persists selection to localStorage
- Returns `componentMounted` to prevent hydration mismatches

**Sources:** [frontend/src/hooks/index.ts:68-114]()

---

## Development Workflow

### Running the Development Server

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server starts on `http://localhost:5173` with hot module replacement enabled.

**Environment Variables**:
Create `.env` file in `frontend/` directory:
```env
VITE_API_STREAMING=true
VITE_API_HOST=http://localhost:7091
VITE_DISABLE_SOURCE_FE=false
```

**Sources:** [frontend/package.json:6-13]()

### Build Process

```bash
npm run build
```

1. TypeScript compilation via `tsc`
2. Vite production build
3. Output to `dist/` directory
4. Static assets optimized and fingerprinted

The build process uses the following configuration:
- Vite plugin for React with Fast Refresh
- SVGR plugin for importing SVGs as React components
- PostCSS with Tailwind CSS processing

**Sources:** [frontend/package.json:8]()

### Linting and Formatting

The project uses ESLint and Prettier for code quality:

```bash
npm run lint          # Check for issues
npm run lint-fix      # Auto-fix issues
npm run format        # Format with Prettier
```

**Husky Git Hooks**:
Pre-commit hook runs `lint-staged` which:
1. Runs `lint-fix` on staged files
2. Runs `format` on staged files

**Configuration**:
- ESLint: TypeScript, React, and Prettier rules
- Prettier: Tailwind plugin for class sorting
- Lint-staged: Only checks staged files

**Sources:** [frontend/package.json:10-19]()

---

## Key Development Patterns

### State Updates in Streaming Mode

When processing streaming responses, the slice must validate that updates belong to the current conversation to avoid race conditions:

```typescript
updateStreamingQuery(state, action: PayloadAction<{
  conversationId: string | null;
  index: number;
  query: Partial<Query>;
}>) {
  const { conversationId, index, query } = action.payload;
  // Only update if this update is for the current conversation
  if (state.status === 'idle' || state.conversationId !== conversationId)
    return;
  
  if (query.response != undefined) {
    state.queries[index].response =
      (state.queries[index].response || '') + query.response;
  }
}
```

**Sources:** [frontend/src/conversation/conversationSlice.ts:248-273]()

### Abort Controller Pattern

API calls use `AbortController` to cancel in-flight requests when starting new ones:

```typescript
let abortController: AbortController | null = null;

export function handleAbort() {
  if (abortController) {
    abortController.abort();
    abortController = null;
  }
}

// In fetchAnswer thunk:
if (abortController) abortController.abort();
abortController = new AbortController();
const { signal } = abortController;
```

**Sources:** [frontend/src/conversation/conversationSlice.ts:25-39]()

### Markdown Processing Pipeline

The `ConversationBubble` implements a multi-stage markdown processing pipeline:

1. **LaTeX Preprocessing** [frontend/src/conversation/ConversationBubble.tsx:231-245]():
   - Convert `\[...\]` to `$$...$$` for block math
   - Convert `\(...\)` to `$...$` for inline math

2. **Mermaid Extraction** [frontend/src/conversation/ConversationBubble.tsx:246-275]():
   - Parse content for ````mermaid` blocks
   - Separate into text and mermaid segments
   - Render each segment appropriately

3. **ReactMarkdown Rendering** [frontend/src/conversation/ConversationBubble.tsx:416-524]():
   - Custom code component with syntax highlighting
   - Custom table styling
   - GFM (GitHub Flavored Markdown) support
   - Math rendering with KaTeX

**Sources:** [frontend/src/conversation/ConversationBubble.tsx:231-540]()

### Responsive Navigation Behavior

The navigation sidebar adapts to screen size with different interaction patterns:

```typescript
useEffect(() => {
  setNavOpen(!(isMobile || isTablet));
}, [isMobile, isTablet]);

useEffect(() => {
  function handleClickOutside(event: MouseEvent) {
    if (navRef.current && !navRef.current.contains(event.target as Node) &&
        (isMobile || isTablet) && navOpen) {
      setNavOpen(false);
    }
  }
  
  if ((isMobile || isTablet) && navOpen) {
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }
}, [navOpen, isMobile, isTablet, setNavOpen]);
```

**Desktop**: Navigation toggles open/closed, content shifts margin  
**Mobile/Tablet**: Navigation overlays with backdrop, closes on outside click

**Sources:** [frontend/src/Navigation.tsx:86-105](), [frontend/src/Navigation.tsx:289-291]()

---

## Component Communication Patterns

### Props Drilling vs Context

The codebase primarily uses Redux for global state and props for component communication:

**Redux for**:
- Conversation queries and status
- User preferences and settings
- Upload progress
- Authentication token

**Props for**:
- Component-specific callbacks
- UI state (modal open/close)
- Presentation data

**Example**: [frontend/src/conversation/Conversation.tsx:32-197]()
```typescript
<ConversationMessages
  handleQuestion={handleQuestion}
  handleQuestionSubmission={handleQuestionSubmission}
  handleFeedback={handleFeedback}
  queries={queries}
  status={status}
/>
```

**Sources:** [frontend/src/conversation/Conversation.tsx:32-197]()

### Event Handler Composition

Complex user interactions compose multiple state updates:

```typescript
const handleQuestion = useCallback(({
  question,
  isRetry = false,
  index = undefined,
}: {
  question: string;
  isRetry?: boolean;
  index?: number;
}) => {
  const trimmedQuestion = question.trim();
  if (trimmedQuestion === '') return;

  const filesAttached = completedAttachments
    .filter((a) => a.id)
    .map((a) => ({ id: a.id as string, fileName: a.fileName }));

  if (index !== undefined) {
    if (!isRetry) dispatch(resendQuery({ index, prompt: trimmedQuestion }));
    handleFetchAnswer({ question: trimmedQuestion, index });
  } else {
    if (!isRetry)
      dispatch(addQuery({
        prompt: trimmedQuestion,
        attachments: filesAttached,
      }));
    handleFetchAnswer({ question: trimmedQuestion, index });
  }
}, [dispatch, handleFetchAnswer, completedAttachments]);
```

This pattern separates concerns:
1. Input validation
2. Attachment processing
3. State updates (via dispatch)
4. API calls (via handleFetchAnswer)

**Sources:** [frontend/src/conversation/Conversation.tsx:57-89]()

---

## Testing Considerations

While the codebase doesn't currently include comprehensive tests, the architecture supports testing through:

**Component Testing**:
- Components accept all dependencies as props
- Redux actions can be dispatched in isolation
- Custom hooks are independently testable

**Integration Testing**:
- Mock Redux store for component integration tests
- Mock API responses for end-to-end flows
- Test routing with React Router's memory router

**Recommended Testing Tools**:
- Vitest for unit tests (already in Vite ecosystem)
- React Testing Library for component tests
- MSW (Mock Service Worker) for API mocking

---

## Common Patterns Reference

### Redux Dispatch with TypeScript

```typescript
import { useDispatch, useSelector } from 'react-redux';
import { AppDispatch } from '../store';

const dispatch = useDispatch<AppDispatch>();
const token = useSelector(selectToken);

dispatch(updateQuery({ index: 0, query: { response: 'answer' } }));
```

### Conditional Rendering

```typescript
{queries.length > 0 ? (
  queries.map((query, index) => (
    <ConversationBubble key={index} {...query} />
  ))
) : showHeroOnEmpty ? (
  <Hero handleQuestion={handleQuestion} />
) : null}
```

### useEffect Dependencies

Always include all used values in dependency arrays:
```typescript
useEffect(() => {
  fetchData(token, id);
}, [token, id]); // Include both token and id
```

### Async State Updates

For async operations, use Redux Toolkit's `createAsyncThunk`:
```typescript
export const fetchAnswer = createAsyncThunk<Answer, { question: string }>(
  'fetchAnswer',
  async ({ question }, { dispatch, getState }) => {
    // Async logic here
  }
);
```

**Sources:** [frontend/src/conversation/conversationSlice.ts:33-227]()

---

## Performance Considerations

### Memoization

Use `useCallback` for event handlers passed to child components:
```typescript
const handleQuestion = useCallback(({ question }) => {
  // Handler logic
}, [dispatch, selectedAgent]); // Only recreate if dependencies change
```

### Scroll Performance

The conversation list uses `requestAnimationFrame` for smooth scrolling:
```typescript
const scrollConversationToBottom = useCallback(() => {
  if (!conversationRef.current || userInterruptedScroll) return;

  requestAnimationFrame(() => {
    if (!conversationRef?.current) return;
    
    if (status === 'idle' || !queries[queries.length - 1]?.response) {
      conversationRef.current.scrollTo({
        behavior: 'smooth',
        top: conversationRef.current.scrollHeight,
      });
    } else {
      conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
    }
  });
}, [userInterruptedScroll, status, queries]);
```

**Sources:** [frontend/src/conversation/ConversationMessages.tsx:67-83]()

### Code Splitting

React Router automatically code-splits routes when using lazy imports. Consider lazy loading heavy components:

```typescript
const Settings = lazy(() => import('./settings'));
```

---

This development guide provides the foundation for contributing to the DocsGPT frontend. For specific features like agents, settings, or uploads, refer to their respective component files and the comprehensive type definitions throughout the codebase.

---

# Page: Backend Development

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [application/Dockerfile](application/Dockerfile)
- [application/api/internal/routes.py](application/api/internal/routes.py)
- [application/api/user/routes.py](application/api/user/routes.py)
- [application/api/user/tasks.py](application/api/user/tasks.py)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/worker.py](application/worker.py)
- [application/wsgi.py](application/wsgi.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers working on the DocsGPT backend. It covers the Flask application architecture, API blueprint patterns, Celery background processing, database operations, and how to extend the system with new features.

For frontend development patterns, see [Frontend Development](#7.2). For deployment considerations, see [Deployment and CI/CD](#7.5). For overall system architecture, see [System Architecture](#2) and [Backend Architecture](#2.2).

## Flask Application Structure

The DocsGPT backend is built on Flask, a lightweight Python web framework, with Gunicorn as the WSGI server in production deployments.

### Application Initialization

The main Flask application is initialized in [application/app.py:30]() and configured with multiple blueprints:

```mermaid
graph TB
    subgraph "Application Initialization"
        AppPy["app.py<br/>Flask(__name__)"]
        Settings["Settings<br/>from core.settings"]
        JWTSetup["JWT Secret Key Setup<br/>.jwt_secret_key file"]
    end
    
    subgraph "Blueprint Registration"
        UserBP["user Blueprint<br/>User API namespace modules"]
        AnswerBP["answer Blueprint<br/>Conversation/QA endpoints"]
        InternalBP["internal Blueprint<br/>Index upload endpoints"]
        ConnectorBP["connector Blueprint<br/>Cloud connector OAuth"]
    end
    
    subgraph "API Namespaces (flask-restx)"
        AgentsNS["agents_ns<br/>prompts_ns<br/>tools_ns"]
        SourcesNS["sources_ns<br/>sources_chunks_ns<br/>sources_upload_ns"]
        ConversationsNS["conversations_ns<br/>analytics_ns<br/>sharing_ns"]
    end
    
    subgraph "Middleware"
        AuthMiddleware["@app.before_request<br/>authenticate_request()"]
        CORSMiddleware["@app.after_request<br/>after_request()"]
    end
    
    subgraph "External Systems"
        CeleryInit["celery<br/>from celery_init"]
        MongoDBClient["MongoDB Client<br/>via settings.MONGO_URI"]
        RedisClient["Redis Client<br/>Celery broker + cache"]
    end
    
    AppPy --> Settings
    AppPy --> JWTSetup
    AppPy --> UserBP
    AppPy --> AnswerBP
    AppPy --> InternalBP
    AppPy --> ConnectorBP
    
    UserBP --> AgentsNS
    UserBP --> SourcesNS
    UserBP --> ConversationsNS
    
    AppPy --> AuthMiddleware
    AppPy --> CORSMiddleware
    
    AppPy --> CeleryInit
    AppPy --> MongoDBClient
    CeleryInit --> RedisClient
```

**Sources:** [application/app.py:1-116]()

The application follows these initialization steps:

1. **Environment Loading**: Loads `.env` file via `dotenv.load_dotenv()` [application/app.py:28]()
2. **Flask Instance**: Creates Flask app with configuration [application/app.py:30-42]()
3. **Blueprint Registration**: Registers four main blueprints [application/app.py:31-34]()
4. **Celery Configuration**: Connects Celery with Flask context [application/app.py:41]()
5. **JWT Setup**: Generates or loads JWT secret key [application/app.py:44-60]()
6. **Middleware Registration**: Adds authentication and CORS handlers [application/app.py:91-111]()

### Blueprint Organization

DocsGPT uses Flask blueprints to organize related endpoints into logical modules:

| Blueprint | Import Path | Purpose | Key Routes |
|-----------|-------------|---------|------------|
| `user` | `application.api.user.routes` | User-owned resources (agents, sources, prompts) | `/api/*` via namespaces |
| `answer` | `application.api.answer` | Question answering and streaming | `/api/answer`, `/api/stream` |
| `internal` | `application.api.internal.routes` | Internal endpoints for worker communication | `/api/upload_index`, `/api/download` |
| `connector` | `application.api.connector.routes` | OAuth flow for cloud connectors | `/api/connectors/*` |

**Sources:** [application/app.py:15-34](), [application/api/user/routes.py:1-49]()

### Flask-RESTX Namespace Pattern

The `user` blueprint uses `flask-restx` to organize API endpoints into namespaces. Each namespace is defined in its own module:

```mermaid
graph LR
    subgraph "Namespace Modules"
        AgentsModule["agents.py<br/>agents_ns<br/>agents_sharing_ns<br/>agents_webhooks_ns"]
        PromptsModule["prompts.py<br/>prompts_ns"]
        SourcesModule["sources.py<br/>sources_ns<br/>sources_chunks_ns<br/>sources_upload_ns"]
        ToolsModule["tools.py<br/>tools_ns<br/>tools_mcp_ns"]
        ConversationsModule["conversations.py<br/>conversations_ns"]
        AnalyticsModule["analytics.py<br/>analytics_ns"]
    end
    
    Routes["routes.py<br/>user Blueprint"] --> AgentsModule
    Routes --> PromptsModule
    Routes --> SourcesModule
    Routes --> ToolsModule
    Routes --> ConversationsModule
    Routes --> AnalyticsModule
    
    APIInit["api/__init__.py<br/>Api instance"] --> Routes
```

**Sources:** [application/api/user/routes.py:1-49]()

Each namespace module defines endpoints using decorators:
- `@namespace.route('/path')` - Define route path
- `@namespace.doc()` - Add documentation
- `@namespace.expect()` - Define expected request body
- `@namespace.marshal_with()` - Define response model

## Authentication and Authorization

### Request Authentication Flow

Every request passes through the authentication middleware before reaching endpoint handlers:

```mermaid
sequenceDiagram
    participant Client
    participant Flask["Flask App"]
    participant AuthMiddleware["authenticate_request()"]
    participant AuthHandler["handle_auth()"]
    participant Endpoint["Route Handler"]
    
    Client->>Flask: HTTP Request + Authorization Header
    Flask->>AuthMiddleware: @app.before_request
    
    alt OPTIONS request
        AuthMiddleware-->>Client: 200 OK (CORS preflight)
    else Regular request
        AuthMiddleware->>AuthHandler: handle_auth(request)
        
        alt AUTH_TYPE = None
            AuthHandler-->>AuthMiddleware: None (no auth)
            AuthMiddleware->>Flask: request.decoded_token = None
        else AUTH_TYPE = simple_jwt
            AuthHandler->>AuthHandler: Validate JWT from header
            alt Valid token
                AuthHandler-->>AuthMiddleware: {"sub": "local"}
            else Invalid token
                AuthHandler-->>AuthMiddleware: {"error": "..."}
                AuthMiddleware-->>Client: 401 Unauthorized
            end
        else AUTH_TYPE = session_jwt
            AuthHandler->>AuthHandler: Validate JWT from header
            alt Valid token
                AuthHandler-->>AuthMiddleware: {"sub": "user_id"}
            else Invalid token
                AuthHandler-->>AuthMiddleware: {"error": "..."}
                AuthMiddleware-->>Client: 401 Unauthorized
            end
        end
        
        AuthMiddleware->>Flask: request.decoded_token = payload
        Flask->>Endpoint: Call route handler
        Endpoint-->>Client: Response
    end
```

**Sources:** [application/app.py:91-102](), [application/auth.py]() (referenced but not shown)

### Authentication Modes

The system supports three authentication modes configured via `AUTH_TYPE` environment variable:

| Mode | `AUTH_TYPE` Value | Description | Token Generation |
|------|-------------------|-------------|------------------|
| **No Auth** | `None` or empty | Development mode, no authentication required | N/A |
| **Simple JWT** | `"simple_jwt"` | Single-user mode with fixed user `"local"` | Generated at startup [application/app.py:57-60]() |
| **Session JWT** | `"session_jwt"` | Multi-user mode with unique user IDs | Generated via `/api/generate_token` [application/app.py:80-88]() |

**Sources:** [application/app.py:44-88](), [application/core/settings.py:13]()

### User Context Propagation

Authenticated user information is stored in `request.decoded_token` and used throughout the request lifecycle:

```python
# In endpoint handlers
user = request.decoded_token.get("sub") if request.decoded_token else None

# In MongoDB queries (user isolation)
sources_collection.find({"user": user})

# Passed to Celery tasks
ingest_task.delay(user=user, ...)
```

**Sources:** Various endpoint implementations in `application/api/`

## Background Processing with Celery

### Celery Architecture

DocsGPT uses Celery for asynchronous background processing of long-running tasks:

```mermaid
graph TB
    subgraph "Flask Application"
        Endpoint["API Endpoint<br/>e.g., /api/upload"]
        TaskSubmit["task.delay()<br/>Submit to queue"]
    end
    
    subgraph "Redis Broker"
        Queue["Task Queue<br/>redis://localhost:6379/0"]
        Results["Result Backend<br/>redis://localhost:6379/1"]
        Cache["Cache Backend<br/>redis://localhost:6379/2"]
    end
    
    subgraph "Celery Workers"
        Worker1["Worker Process 1<br/>Document ingestion"]
        Worker2["Worker Process 2<br/>Agent webhooks"]
        WorkerN["Worker Process N<br/>Connector downloads"]
    end
    
    subgraph "Celery Beat"
        Beat["Scheduled Task Executor"]
        DailySync["Daily sync task"]
        WeeklySync["Weekly sync task"]
        MonthlySync["Monthly sync task"]
    end
    
    subgraph "Worker Functions"
        IngestWorker["ingest_worker()<br/>Process documents"]
        RemoteWorker["remote_worker()<br/>Fetch remote sources"]
        ReingestWorker["reingest_source_worker()<br/>Incremental updates"]
        AttachmentWorker["attachment_worker()<br/>Process attachments"]
        WebhookWorker["agent_webhook_worker()<br/>Execute agent logic"]
        ConnectorWorker["ingest_connector()<br/>Cloud file downloads"]
    end
    
    Endpoint --> TaskSubmit
    TaskSubmit --> Queue
    
    Queue --> Worker1
    Queue --> Worker2
    Queue --> WorkerN
    
    Worker1 --> IngestWorker
    Worker2 --> RemoteWorker
    WorkerN --> ConnectorWorker
    
    IngestWorker --> Results
    RemoteWorker --> Results
    WebhookWorker --> Results
    
    Beat --> DailySync
    Beat --> WeeklySync
    Beat --> MonthlySync
    
    DailySync --> Queue
    WeeklySync --> Queue
    MonthlySync --> Queue
```

**Sources:** [application/worker.py:1-1390](), [application/celery_init.py]() (referenced), [application/core/settings.py:19-20]()

### Task Definition Pattern

Celery tasks follow a two-layer pattern:

1. **Task wrapper** in [application/api/user/tasks.py]() - Defines the Celery task with `@celery.task(bind=True)`
2. **Worker function** in [application/worker.py]() - Contains actual business logic

Example task definition:

```mermaid
graph LR
    subgraph "tasks.py"
        TaskDecorator["@celery.task(bind=True)<br/>def ingest(self, ...)"]
    end
    
    subgraph "worker.py"
        WorkerFunc["def ingest_worker(self, ...)<br/>Business logic"]
    end
    
    subgraph "API Endpoint"
        EndpointCall["ingest.delay(args...)<br/>Async submission"]
        StatusPoll["GET /api/task_status?task_id=..."]
    end
    
    EndpointCall --> TaskDecorator
    TaskDecorator --> WorkerFunc
    WorkerFunc --> StatusPoll
```

**Sources:** [application/api/user/tasks.py:15-18](), [application/worker.py:218-360]()

### Progress Tracking

Workers report progress using `self.update_state()`:

```python
def ingest_worker(self, ...):
    # Initial progress
    self.update_state(state='PROGRESS', meta={'current': 1})
    
    # Processing...
    self.update_state(state='PROGRESS', meta={'current': 50})
    
    # Completion
    self.update_state(state='PROGRESS', meta={'current': 100})
    return result
```

Frontend polls `/api/task_status` with the task ID to display progress.

**Sources:** [application/worker.py:297](), [application/worker.py:332]()

### Key Background Tasks

| Task Name | Worker Function | Purpose | Trigger |
|-----------|----------------|---------|---------|
| `ingest` | `ingest_worker()` | Process uploaded documents, generate embeddings | User upload |
| `ingest_remote` | `remote_worker()` | Fetch and process remote sources (URL, web crawler) | Remote source submission |
| `reingest_source_task` | `reingest_source_worker()` | Incremental re-ingestion of changed files | Manual re-ingest trigger |
| `store_attachment` | `attachment_worker()` | Process chat attachments | Message with files |
| `process_agent_webhook` | `agent_webhook_worker()` | Execute agent logic from webhook | External webhook trigger |
| `ingest_connector_task` | `ingest_connector()` | Download from cloud providers (Drive, GitHub) | Cloud connector submission |
| `schedule_syncs` | `sync_worker()` | Sync all sources with given frequency | Celery Beat schedule |

**Sources:** [application/api/user/tasks.py:15-113](), [application/worker.py:218-1390]()

### Scheduled Tasks

Periodic synchronization is configured using Celery Beat:

```python
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        timedelta(days=1),
        schedule_syncs.s("daily"),
    )
    sender.add_periodic_task(
        timedelta(weeks=1),
        schedule_syncs.s("weekly"),
    )
    sender.add_periodic_task(
        timedelta(days=30),
        schedule_syncs.s("monthly"),
    )
```

**Sources:** [application/api/user/tasks.py:87-101]()

## MongoDB Operations

### Database Client Setup

MongoDB client is initialized through a singleton pattern in [application/core/mongo_db.py]():

```python
from application.core.mongo_db import MongoDB
from application.core.settings import settings

mongo = MongoDB.get_client()
db = mongo[settings.MONGO_DB_NAME]  # Default: "docsgpt"
```

**Sources:** [application/worker.py:36-38](), [application/api/internal/routes.py:14-17]()

### Collections Overview

```mermaid
graph TB
    subgraph "MongoDB Collections"
        Sources["sources<br/>Document sources metadata"]
        Conversations["conversations<br/>Chat history"]
        Agents["agents<br/>Agent configurations"]
        Prompts["prompts<br/>Prompt templates"]
        Tools["tools<br/>MCP tool definitions"]
        APIKeys["api_keys<br/>API key credentials"]
        Attachments["attachments<br/>Chat attachment content"]
        Analytics["analytics<br/>Usage statistics"]
    end
    
    subgraph "Source Document Schema"
        SourceFields["_id: ObjectId<br/>user: str<br/>name: str<br/>type: str (local/remote)<br/>file_path: str<br/>tokens: int<br/>retriever: str<br/>directory_structure: dict<br/>date: datetime<br/>sync_frequency: str"]
    end
    
    subgraph "Agent Document Schema"
        AgentFields["_id: ObjectId<br/>user: str<br/>name: str<br/>description: str<br/>source: DBRef to sources<br/>prompt_id: str<br/>chunks: int<br/>model: str<br/>tools: list<br/>webhook_url: str"]
    end
    
    subgraph "Conversation Document Schema"
        ConvFields["_id: ObjectId<br/>user: str<br/>name: str<br/>queries: list<br/>agent_id: str<br/>date: datetime<br/>public: bool<br/>identifier: str"]
    end
    
    Sources --> SourceFields
    Agents --> AgentFields
    Conversations --> ConvFields
```

**Sources:** Various MongoDB operations throughout the codebase

### Common CRUD Patterns

#### Creating Documents

```python
# Insert with pre-generated ObjectId
id = ObjectId()
sources_collection.insert_one({
    "_id": id,
    "user": user,
    "name": job_name,
    "date": datetime.datetime.now(),
    # ... other fields
})
```

**Sources:** [application/api/internal/routes.py:110-126]()

#### Querying Documents

```python
# Find by user (multi-tenancy)
sources = sources_collection.find({"user": user})

# Find by ID
source = sources_collection.find_one({"_id": ObjectId(source_id), "user": user})

# Query with DBRef resolution
agent = agents_collection.find_one({"_id": ObjectId(agent_id)})
if isinstance(agent["source"], DBRef):
    source_doc = db.dereference(agent["source"])
```

**Sources:** [application/worker.py:385-387](), [application/worker.py:151-154]()

#### Updating Documents

```python
# Update existing document
sources_collection.update_one(
    {"_id": ObjectId(id)},
    {
        "$set": {
            "directory_structure": directory_structure,
            "date": datetime.datetime.now(),
            "tokens": total_tokens,
        }
    }
)
```

**Sources:** [application/worker.py:640-649](), [application/api/internal/routes.py:90-108]()

#### Deleting Documents

```python
# Delete by ID
sources_collection.delete_one({"_id": ObjectId(id), "user": user})
```

### User Isolation Pattern

All MongoDB queries include user filtering to enforce multi-tenancy:

```python
# Always include user in queries
{"user": user}

# For user-owned resources
sources_collection.find({"user": user, "name": source_name})

# For shared resources (public=True)
conversations_collection.find({"identifier": share_id, "public": True})
```

**Sources:** Various endpoint implementations

## Vector Store Integration

### VectorCreator Pattern

The system uses a factory pattern to abstract vector store implementations:

```mermaid
graph TB
    subgraph "Vector Store Factory"
        VectorCreator["VectorCreator.create_vectorstore()<br/>factory method"]
        Setting["settings.VECTOR_STORE<br/>Configuration"]
    end
    
    subgraph "Vector Store Implementations"
        FAISS["FAISSVectorStore<br/>Local file-based"]
        Elasticsearch["ElasticsearchVectorStore<br/>Elastic Cloud/self-hosted"]
        Qdrant["QdrantVectorStore<br/>Qdrant Cloud/self-hosted"]
        Milvus["MilvusVectorStore<br/>Milvus server"]
        LanceDB["LanceDBVectorStore<br/>Local columnar DB"]
    end
    
    subgraph "Common Interface"
        Methods["add_chunk(text, metadata)<br/>get_chunks()<br/>delete_chunk(id)<br/>search(query, k)"]
    end
    
    Setting --> VectorCreator
    VectorCreator --> FAISS
    VectorCreator --> Elasticsearch
    VectorCreator --> Qdrant
    VectorCreator --> Milvus
    VectorCreator --> LanceDB
    
    FAISS --> Methods
    Elasticsearch --> Methods
    Qdrant --> Methods
    Milvus --> Methods
    LanceDB --> Methods
```

**Sources:** [application/vectorstore/vector_creator.py]() (referenced in worker), [application/worker.py:508-512]()

### Embedding and Storage Pipeline

Document ingestion follows this pipeline:

```mermaid
sequenceDiagram
    participant Worker["Celery Worker"]
    participant Reader["SimpleDirectoryReader"]
    participant Chunker["Chunker"]
    participant Embedder["embed_and_store_documents()"]
    participant VectorStore["Vector Store"]
    participant MongoDB["MongoDB sources"]
    
    Worker->>Reader: load_data()
    Reader-->>Worker: raw_docs + directory_structure
    
    Worker->>Chunker: chunk(documents)
    Chunker-->>Worker: chunked_docs
    
    Worker->>Embedder: embed_and_store_documents(docs, path, id)
    Embedder->>Embedder: Generate embeddings
    Embedder->>VectorStore: Store vectors + metadata
    VectorStore-->>Embedder: Success
    
    Worker->>MongoDB: Insert/update source record
    MongoDB-->>Worker: Success
    
    Worker-->>Worker: Return task result
```

**Sources:** [application/worker.py:297-349](), [application/parser/embedding_pipeline.py]() (referenced)

### Vector Store Configuration

Each vector store requires specific settings in [application/core/settings.py]():

| Vector Store | Required Settings | Storage Location |
|--------------|-------------------|------------------|
| FAISS | None (default) | `indexes/{source_id}/index.faiss`, `index.pkl` |
| Elasticsearch | `ELASTIC_URL`, `ELASTIC_USERNAME`, `ELASTIC_PASSWORD` | Elasticsearch cluster |
| Qdrant | `QDRANT_URL`, `QDRANT_API_KEY` | Qdrant server |
| Milvus | `MILVUS_URI`, `MILVUS_TOKEN` | Milvus server |
| LanceDB | `LANCEDB_PATH` | Local directory |

**Sources:** [application/core/settings.py:38-122]()

## Settings and Configuration

### Settings Class Pattern

Configuration is managed through a Pydantic `BaseSettings` class:

```python
class Settings(BaseSettings):
    # Authentication
    AUTH_TYPE: Optional[str] = None
    JWT_SECRET_KEY: str = ""
    
    # LLM Configuration
    LLM_PROVIDER: str = "docsgpt"
    LLM_NAME: Optional[str] = None
    API_KEY: Optional[str] = None
    
    # Vector Store
    VECTOR_STORE: str = "faiss"
    EMBEDDINGS_NAME: str = "huggingface_sentence-transformers/all-mpnet-base-v2"
    
    # Storage
    MONGO_URI: str = "mongodb://localhost:27017/docsgpt"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
```

**Sources:** [application/core/settings.py:12-137]()

### Configuration Precedence

Settings are loaded in this order:
1. Default values in class definition
2. `.env` file in `application/` directory
3. Environment variables (override everything)

```python
# Loading settings
path = Path(__file__).parent.parent.absolute()
settings = Settings(_env_file=path.joinpath(".env"), _env_file_encoding="utf-8")
```

**Sources:** [application/core/settings.py:136-137]()

### Key Configuration Categories

```mermaid
graph TB
    subgraph "Settings Categories"
        Auth["Authentication<br/>AUTH_TYPE<br/>JWT_SECRET_KEY"]
        LLM["LLM Configuration<br/>LLM_PROVIDER<br/>LLM_NAME<br/>API_KEY"]
        Embedding["Embeddings<br/>EMBEDDINGS_NAME<br/>EMBEDDINGS_KEY"]
        VectorStore["Vector Store<br/>VECTOR_STORE<br/>Store-specific settings"]
        Database["Databases<br/>MONGO_URI<br/>CELERY_BROKER_URL<br/>CACHE_REDIS_URL"]
        Connectors["Connectors<br/>GOOGLE_CLIENT_ID<br/>GITHUB_ACCESS_TOKEN"]
        Storage["Storage<br/>STORAGE_TYPE<br/>UPLOAD_FOLDER"]
    end
```

**Sources:** [application/core/settings.py:12-137]()

## Adding New Features

### Adding a New API Endpoint

To add a new endpoint to the user API:

**Step 1: Create or modify namespace module**

Create `application/api/user/my_feature.py`:

```python
from flask import request
from flask_restx import Namespace, Resource

my_feature_ns = Namespace('my_feature', description='My feature operations')

@my_feature_ns.route('/my_endpoint')
class MyEndpoint(Resource):
    def get(self):
        user = request.decoded_token.get("sub") if request.decoded_token else None
        # Implementation
        return {"status": "success"}
    
    def post(self):
        user = request.decoded_token.get("sub") if request.decoded_token else None
        data = request.json
        # Implementation
        return {"status": "success"}
```

**Step 2: Register namespace in routes.py**

Edit [application/api/user/routes.py]():

```python
from .my_feature import my_feature_ns

# Add to namespace registration
api.add_namespace(my_feature_ns)
```

**Step 3: Add database operations if needed**

```python
from application.core.mongo_db import MongoDB
from application.core.settings import settings

mongo = MongoDB.get_client()
db = mongo[settings.MONGO_DB_NAME]
my_collection = db["my_collection"]

# Use in endpoint
@my_feature_ns.route('/items')
class Items(Resource):
    def get(self):
        user = request.decoded_token.get("sub") if request.decoded_token else None
        items = list(my_collection.find({"user": user}))
        return items
```

**Sources:** Pattern derived from [application/api/user/routes.py:1-49]() and existing namespace implementations

### Adding a New Background Task

To add a new Celery background task:

**Step 1: Define worker function in worker.py**

Edit [application/worker.py]():

```python
def my_worker_function(self, param1, param2, user):
    """
    Description of what this worker does.
    
    Args:
        self: Task instance for progress updates
        param1: Description
        param2: Description
        user: User identifier for multi-tenancy
    
    Returns:
        dict: Result information
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 10})
        
        # Your processing logic here
        
        self.update_state(state='PROGRESS', meta={'current': 50})
        
        # More processing
        
        self.update_state(state='PROGRESS', meta={'current': 100})
        
        return {
            "status": "success",
            "result": result_data
        }
    except Exception as e:
        logging.error(f"Error in my_worker_function: {e}", exc_info=True)
        raise
```

**Step 2: Define Celery task wrapper in tasks.py**

Edit [application/api/user/tasks.py]():

```python
@celery.task(bind=True)
def my_task(self, param1, param2, user):
    from application.worker import my_worker_function
    resp = my_worker_function(self, param1, param2, user)
    return resp
```

**Step 3: Call task from endpoint**

```python
from application.api.user.tasks import my_task

@my_feature_ns.route('/process')
class ProcessEndpoint(Resource):
    def post(self):
        user = request.decoded_token.get("sub")
        data = request.json
        
        # Submit task
        task = my_task.delay(
            param1=data['param1'],
            param2=data['param2'],
            user=user
        )
        
        return {
            "status": "processing",
            "task_id": task.id
        }
```

**Step 4: Add task status endpoint (if not already present)**

```python
@my_feature_ns.route('/task_status/<task_id>')
class TaskStatus(Resource):
    def get(self, task_id):
        from application.celery_init import celery
        task = celery.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            response = {'state': task.state, 'current': 0}
        elif task.state == 'PROGRESS':
            response = {'state': task.state, 'current': task.info.get('current', 0)}
        elif task.state == 'SUCCESS':
            response = {'state': task.state, 'result': task.result}
        else:
            response = {'state': task.state, 'error': str(task.info)}
        
        return response
```

**Sources:** Pattern derived from [application/api/user/tasks.py:15-18](), [application/worker.py:218-360]()

### Integrating a New LLM Provider

To add support for a new LLM provider:

**Step 1: Create LLM wrapper in llm module**

Create `application/llm/my_provider.py`:

```python
from langchain.llms.base import LLM
from typing import Optional, List

class MyProviderLLM(LLM):
    api_key: str
    model_name: str = "default-model"
    
    @property
    def _llm_type(self) -> str:
        return "my_provider"
    
    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        # Implementation to call your LLM provider's API
        response = call_my_provider_api(prompt, self.api_key, self.model_name)
        return response
    
    def _stream(self, prompt: str, stop: Optional[List[str]] = None):
        # Implementation for streaming responses
        for chunk in stream_my_provider_api(prompt, self.api_key):
            yield chunk
```

**Step 2: Register in LLM creator**

Edit `application/llm/llm_creator.py`:

```python
from application.llm.my_provider import MyProviderLLM

class LLMCreator:
    @staticmethod
    def create_llm(provider: str, **kwargs):
        if provider == "my_provider":
            return MyProviderLLM(
                api_key=kwargs.get("api_key"),
                model_name=kwargs.get("model_name", "default-model")
            )
        # ... existing providers
```

**Step 3: Add configuration to Settings**

Edit [application/core/settings.py]():

```python
class Settings(BaseSettings):
    # ... existing settings
    
    # My Provider configuration
    MY_PROVIDER_API_KEY: Optional[str] = None
    MY_PROVIDER_MODEL: Optional[str] = "default-model"
```

**Step 4: Use in agent creation**

The new provider will be available when `LLM_PROVIDER="my_provider"` is set:

```python
agent = AgentCreator.create_agent(
    agent_type="classic",
    llm_name="my_provider",
    gpt_model=settings.MY_PROVIDER_MODEL,
    api_key=settings.MY_PROVIDER_API_KEY,
    # ... other params
)
```

**Sources:** Pattern derived from existing LLM integrations in `application/llm/`

### Integrating a New Vector Store

To add a new vector store backend:

**Step 1: Create vector store wrapper**

Create `application/vectorstore/my_vectorstore.py`:

```python
from typing import List, Dict, Any
from application.vectorstore.base import BaseVectorStore

class MyVectorStore(BaseVectorStore):
    def __init__(self, source_id: str, embeddings_key: str, **kwargs):
        self.source_id = source_id
        self.embeddings_key = embeddings_key
        self.client = initialize_my_vectorstore_client(**kwargs)
    
    def add_chunk(self, text: str, metadata: Dict[str, Any]) -> str:
        """Add a single chunk to the vector store."""
        embedding = self._generate_embedding(text)
        chunk_id = self.client.insert(
            vector=embedding,
            metadata=metadata,
            collection=self.source_id
        )
        return chunk_id
    
    def get_chunks(self) -> List[Dict]:
        """Get all chunks for this source."""
        return self.client.get_all(collection=self.source_id)
    
    def delete_chunk(self, chunk_id: str) -> bool:
        """Delete a specific chunk."""
        return self.client.delete(chunk_id, collection=self.source_id)
    
    def search(self, query: str, k: int = 4) -> List[Dict]:
        """Semantic search for relevant chunks."""
        query_embedding = self._generate_embedding(query)
        results = self.client.search(
            vector=query_embedding,
            k=k,
            collection=self.source_id
        )
        return results
```

**Step 2: Register in VectorCreator**

Edit `application/vectorstore/vector_creator.py`:

```python
from application.vectorstore.my_vectorstore import MyVectorStore

class VectorCreator:
    @staticmethod
    def create_vectorstore(vector_store: str, source_id: str, embeddings_key: str):
        if vector_store == "my_vectorstore":
            return MyVectorStore(
                source_id=source_id,
                embeddings_key=embeddings_key,
                # Pass additional config from settings
                api_key=settings.MY_VECTORSTORE_API_KEY,
                endpoint=settings.MY_VECTORSTORE_ENDPOINT
            )
        # ... existing vector stores
```

**Step 3: Add configuration to Settings**

Edit [application/core/settings.py]():

```python
class Settings(BaseSettings):
    # ... existing settings
    
    # My Vector Store configuration
    MY_VECTORSTORE_API_KEY: Optional[str] = None
    MY_VECTORSTORE_ENDPOINT: Optional[str] = None
    MY_VECTORSTORE_INDEX_NAME: Optional[str] = "docsgpt"
```

**Step 4: Set VECTOR_STORE environment variable**

```bash
export VECTOR_STORE=my_vectorstore
export MY_VECTORSTORE_API_KEY=your_api_key
export MY_VECTORSTORE_ENDPOINT=https://api.example.com
```

**Sources:** Pattern derived from [application/worker.py:508-512]() and existing vector store implementations

## Development Workflow

### Local Development Setup

```mermaid
graph TB
    subgraph "Local Development Environment"
        EnvFile[".env file<br/>Configuration"]
        VirtualEnv["Python Virtual Environment<br/>python3.12 -m venv venv"]
        Requirements["requirements.txt<br/>Dependencies"]
    end
    
    subgraph "Running Services"
        FlaskDev["Flask Development Server<br/>python application/app.py<br/>Port 7091"]
        CeleryWorker["Celery Worker<br/>celery -A application.celery_init worker"]
        CeleryBeat["Celery Beat<br/>celery -A application.celery_init beat"]
    end
    
    subgraph "External Dependencies"
        MongoDB["MongoDB<br/>Port 27017"]
        Redis["Redis<br/>Ports 6379"]
        VectorDB["Vector Store<br/>(Optional)"]
    end
    
    EnvFile --> VirtualEnv
    Requirements --> VirtualEnv
    VirtualEnv --> FlaskDev
    VirtualEnv --> CeleryWorker
    VirtualEnv --> CeleryBeat
    
    FlaskDev --> MongoDB
    FlaskDev --> Redis
    CeleryWorker --> MongoDB
    CeleryWorker --> Redis
    CeleryWorker --> VectorDB
    CeleryBeat --> Redis
```

**Setup steps:**

1. **Create virtual environment:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   .\venv\Scripts\activate  # Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r application/requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cd application
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run Flask development server:**
   ```bash
   python application/app.py
   # Runs on http://localhost:7091
   ```

5. **Run Celery worker (separate terminal):**
   ```bash
   celery -A application.celery_init worker --loglevel=info
   ```

6. **Run Celery beat for scheduled tasks (separate terminal):**
   ```bash
   celery -A application.celery_init beat --loglevel=info
   ```

**Sources:** [application/app.py:114-115](), [application/Dockerfile:1-88](), [application/requirements.txt:1-92]()

### Testing Approaches

#### Manual API Testing

Use curl or tools like Postman to test endpoints:

```bash
# Get configuration
curl http://localhost:7091/api/config

# Upload document (requires authentication)
curl -X POST http://localhost:7091/api/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@document.pdf" \
  -F "name=test-upload" \
  -F "user=test-user"

# Check task status
curl http://localhost:7091/api/task_status?task_id=TASK_ID
```

#### Unit Testing

Create test files in `tests/` directory:

```python
import unittest
from application.app import app

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
    
    def test_config_endpoint(self):
        response = self.app.get('/api/config')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('auth_type', data)
```

#### Integration Testing

Test with real MongoDB and Redis:

```python
def test_document_upload_flow(self):
    # Upload document
    response = self.app.post('/api/upload', data={...})
    task_id = response.get_json()['task_id']
    
    # Wait for completion
    while True:
        status_response = self.app.get(f'/api/task_status?task_id={task_id}')
        state = status_response.get_json()['state']
        if state in ['SUCCESS', 'FAILURE']:
            break
        time.sleep(1)
    
    # Verify in database
    source = sources_collection.find_one({'name': 'test-upload'})
    self.assertIsNotNone(source)
```

### Debugging Tips

#### Flask Debug Mode

Enable debug mode in [application/core/settings.py]():

```python
FLASK_DEBUG_MODE: bool = True
```

This provides:
- Detailed error traces in browser
- Auto-reload on code changes
- Interactive debugger

#### Logging Configuration

Logging is configured in `application/core/logging_config.py`:

```python
import logging

# Add debug logging for specific modules
logging.getLogger('application.worker').setLevel(logging.DEBUG)
logging.getLogger('celery').setLevel(logging.INFO)
```

#### Celery Task Debugging

Monitor Celery tasks:

```bash
# View worker logs
celery -A application.celery_init worker --loglevel=debug

# Inspect active tasks
celery -A application.celery_init inspect active

# Inspect scheduled tasks
celery -A application.celery_init inspect scheduled

# Inspect registered tasks
celery -A application.celery_init inspect registered
```

#### MongoDB Query Debugging

Enable MongoDB query logging:

```python
import logging
logging.getLogger('pymongo').setLevel(logging.DEBUG)
```

#### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Connection refused" to MongoDB | MongoDB not running | Start MongoDB: `mongod --dbpath /data/db` |
| "Connection refused" to Redis | Redis not running | Start Redis: `redis-server` |
| Task never completes | Worker not running | Start worker: `celery -A application.celery_init worker` |
| JWT authentication fails | No JWT_SECRET_KEY | Check `.jwt_secret_key` file exists or set in `.env` |
| Import errors | Dependencies not installed | Run `pip install -r requirements.txt` |

**Sources:** [application/app.py:1-116](), [application/core/settings.py:124](), development patterns throughout codebase

## Production Deployment

### WSGI Server Configuration

Production deployments use Gunicorn as the WSGI server:

```python
# application/wsgi.py
from application.app import app
from application.core.settings import settings

if __name__ == "__main__":
    app.run(debug=settings.FLASK_DEBUG_MODE, port=7091)
```

Gunicorn command in Docker container:

```bash
gunicorn -w 1 --timeout 120 --bind 0.0.0.0:7091 --preload application.wsgi:app
```

**Configuration options:**
- `-w 1`: Number of worker processes (increase for higher throughput)
- `--timeout 120`: Request timeout in seconds
- `--bind 0.0.0.0:7091`: Listen on all interfaces, port 7091
- `--preload`: Load application code before forking workers

**Sources:** [application/Dockerfile:87](), [application/wsgi.py:1-6]()

### Docker Multi-Stage Build

The Dockerfile uses a multi-stage build to optimize image size:

```mermaid
graph LR
    subgraph "Builder Stage"
        BuilderBase["ubuntu:24.04 base"]
        Python312["Install Python 3.12"]
        ModelDownload["Download embedding model"]
        RustInstall["Install Rust compiler"]
        VenvSetup["Create virtual environment"]
        PipInstall["Install dependencies"]
    end
    
    subgraph "Final Stage"
        FinalBase["ubuntu:24.04 base"]
        CopyVenv["Copy /venv from builder"]
        CopyModels["Copy /models from builder"]
        CopyApp["Copy application code"]
        NonRootUser["Create appuser"]
        GunicornCmd["CMD gunicorn"]
    end
    
    BuilderBase --> Python312 --> ModelDownload --> RustInstall --> VenvSetup --> PipInstall
    PipInstall --> CopyVenv
    ModelDownload --> CopyModels
    
    FinalBase --> CopyVenv --> CopyModels --> CopyApp --> NonRootUser --> GunicornCmd
```

**Key optimizations:**
1. Separate build dependencies from runtime
2. Download models once during build
3. Use virtual environment for clean dependency isolation
4. Run as non-root user (`appuser`)
5. Multi-stage build reduces final image size

**Sources:** [application/Dockerfile:1-88]()

### Environment Variables for Production

Production deployments require these environment variables:

```bash
# Authentication
AUTH_TYPE=session_jwt
JWT_SECRET_KEY=your-secret-key

# LLM Configuration
LLM_PROVIDER=openai
LLM_NAME=gpt-4o-mini
API_KEY=your-openai-key

# Database
MONGO_URI=mongodb://mongo:27017/docsgpt
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
CACHE_REDIS_URL=redis://redis:6379/2

# Vector Store
VECTOR_STORE=faiss
EMBEDDINGS_KEY=your-embeddings-key

# Storage
STORAGE_TYPE=s3  # or local
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret

# API URL for Celery workers
API_URL=http://backend:7091
```

**Sources:** [application/core/settings.py:12-137]()

For comprehensive deployment guides, see [Deployment and CI/CD](#7.5).

---

**Sources:** [application/app.py:1-116](), [application/api/user/routes.py:1-49](), [application/worker.py:1-1390](), [application/core/settings.py:1-137](), [application/api/internal/routes.py:1-128](), [application/api/user/tasks.py:1-113](), [application/Dockerfile:1-88](), [application/wsgi.py:1-6](), [application/requirements.txt:1-92]()

---

# Page: Internationalization (i18n)

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/UploadToast.tsx](frontend/src/components/UploadToast.tsx)
- [frontend/src/locale/en.json](frontend/src/locale/en.json)
- [frontend/src/locale/es.json](frontend/src/locale/es.json)
- [frontend/src/locale/jp.json](frontend/src/locale/jp.json)
- [frontend/src/locale/ru.json](frontend/src/locale/ru.json)
- [frontend/src/locale/zh-TW.json](frontend/src/locale/zh-TW.json)
- [frontend/src/locale/zh.json](frontend/src/locale/zh.json)
- [frontend/src/settings/Sources.tsx](frontend/src/settings/Sources.tsx)
- [frontend/src/upload/uploadSlice.ts](frontend/src/upload/uploadSlice.ts)

</details>



This document explains how the localization system works in the DocsGPT codebase. It covers the technical implementation of internationalization (i18n), how translation files are structured, and how to add new languages to the application.

## Overview

DocsGPT implements a multi-language user interface using the `react-i18next` library, allowing users to interact with the application in their preferred language. The localization system centralizes all text strings in JSON files, making it easy to add or modify translations without changing the codebase.

```mermaid
flowchart TD
    User["User"] --> Settings["Settings Panel"]
    Settings --> LanguageSelector["Language Selector\n(settings.general.selectLanguage)"]
    LanguageSelector --> I18nSystem["react-i18next System"]
    I18nSystem --> LocaleFiles["Locale JSON Files\n(/frontend/src/locale/)"]
    I18nSystem --> Components["React Components\n(useTranslation hook)"]
    Components --> UI["User Interface"]
```

Sources: [frontend/src/Hero.tsx:15-16](), [frontend/src/conversation/Conversation.tsx:35]()

## Supported Languages

DocsGPT currently supports the following languages:

| Language Code | Language Name | File |
|---------------|---------------|------|
| en | English | en.json |
| es | Español (Spanish) | es.json |
| zh | 普通话 (Simplified Chinese) | zh.json |
| jp | 日本語 (Japanese) | jp.json |
| zh-TW | 繁體中文（臺灣）(Traditional Chinese - Taiwan) | zh-TW.json |
| ru | Русский (Russian) | ru.json |

New languages can be added by creating additional locale files following the same structure.

Sources: [frontend/src/locale/en.json:2](), [frontend/src/locale/es.json:2](), [frontend/src/locale/zh.json:2](), [frontend/src/locale/jp.json:2](), [frontend/src/locale/zh-TW.json:2](), [frontend/src/locale/ru.json:2]()

## Translation File Structure

The translation files are structured as nested JSON objects with hierarchical keys that organize translations by feature or component. This structure makes it easy to find and update translations related to specific parts of the application.

```mermaid
flowchart TD
    RootJSON["Locale JSON File"] --> TopLevel["Top-level keys\n(language, chat, tagline, etc.)"]
    RootJSON --> Features["Feature Sections"]
    
    Features --> Settings["settings: {...}"]
    Features --> Modals["modals: {...}"]
    Features --> Conversation["conversation: {...}"]
    Features --> SharedConv["sharedConv: {...}"]
    
    Settings --> General["general: {...}"]
    Settings --> Documents["documents: {...}"]
    Settings --> APIKeys["apiKeys: {...}"]
    Settings --> Tools["tools: {...}"]
    
    Modals --> UploadDoc["uploadDoc: {...}"]
    Modals --> CreateAPIKey["createAPIKey: {...}"]
    Modals --> ShareConv["shareConv: {...}"]
    
    Conversation --> Sources["sources: {...}"]
    Conversation --> Edit["edit: {...}"]
```

Sources: [frontend/src/locale/en.json]()

## Implementation in Components

The localization system is integrated throughout the application's React components using the `useTranslation` hook from `react-i18next`.

### Key Usage Patterns

1. **Importing the translation hook**:
```javascript
import { useTranslation } from 'react-i18next';
```

2. **Initializing the hook in the component**:
```javascript
const { t } = useTranslation();
```

3. **Basic text translation**:
```javascript
// Simple text element
<p>{t('conversation.answer')}</p>
```

4. **Translations with variables**:
```javascript
// With variable substitution
t('conversation.sources.view_more', { count: sources.length - 3 })
```

5. **Retrieving structured data**:
```javascript
// For arrays or objects
const demos = t('demo', { returnObjects: true }) as Array<{
  header: string;
  query: string;
}>;
```

Sources: [frontend/src/conversation/Conversation.tsx:35](), [frontend/src/conversation/ConversationBubble.tsx:77](), [frontend/src/Hero.tsx:15-16]()

### Usage Example: Hero Component

```mermaid
sequenceDiagram
    participant HeroComponent as "Hero.tsx"
    participant I18n as "i18next"
    participant LocaleFile as "locale/[lang].json"
    
    HeroComponent->>I18n: useTranslation()
    I18n->>LocaleFile: Look up "demo" key
    LocaleFile-->>I18n: Return demo array
    I18n-->>HeroComponent: Translated demo items
    HeroComponent->>HeroComponent: Map demo items to buttons
```

The Hero component displays a set of demo questions that are translated based on the user's selected language:

```javascript
// Getting structured data for demos
const demos = t('demo', { returnObjects: true }) as Array<{
  header: string;
  query: string;
}>;

// Later in the JSX, mapping over the translated demo items
{demos?.map(
  (demo, key) => demo.header && demo.query && (
    <button key={key} onClick={() => handleQuestion({ question: demo.query })}>
      <p>{demo.header}</p>
      <span>{demo.query}</span>
    </button>
  )
)}
```

Sources: [frontend/src/Hero.tsx:15-53]()

### Usage Example: Conversation Component

The Conversation component uses translations for various UI elements including the tagline and placeholder text:

```javascript
// Tagline at the bottom of the conversation
<p className="hidden w-[100vw] self-center bg-transparent py-2 text-center text-xs text-gray-4000 dark:text-sonic-silver md:inline md:w-full">
  {t('tagline')}
</p>

// Placeholder in file upload
<label htmlFor="file-upload" className="sr-only">
  {t('modals.uploadDoc.label')}
</label>
```

Sources: [frontend/src/conversation/Conversation.tsx:270-273](), [frontend/src/conversation/Conversation.tsx:256-258]()

## Adding a New Language

To add a new language to DocsGPT, follow these steps:

```mermaid
flowchart TD
    Start["Start"] --> CreateFile["1. Create new JSON file in\n/frontend/src/locale/\n(e.g., fr.json)"]
    CreateFile --> CopyStructure["2. Copy structure from en.json"]
    CopyStructure --> SetLanguage["3. Set 'language' field to\nnative language name"]
    SetLanguage --> TranslateValues["4. Translate all values\n(keeping keys identical)"]
    TranslateValues --> TestUI["5. Test in UI"]
    TestUI --> End["End"]
```

### Example: New Language File Structure

When creating a new language file, you must maintain the exact same key structure as in the English version (`en.json`), only changing the values:

```json
{
  "language": "Français",
  "chat": "Discussion",
  "chats": "Discussions",
  "newChat": "Nouvelle discussion",
  "inputPlaceholder": "Comment DocsGPT peut-il vous aider?",
  "tagline": "DocsGPT utilise l'IA générative, veuillez vérifier les informations critiques en utilisant les sources.",
  // ... remaining translations
}
```

The "language" field should contain the name of the language in its native form, as this is what will appear in the language selector dropdown.

## Handling Special Cases

### HTML in Translations

Some translations may contain HTML elements. These are handled directly by React components:

```javascript
<ReactMarkdown>
  {preprocessLaTeX(message)}
</ReactMarkdown>
```

### Pluralization

For pluralization, use the count parameter:

```javascript
t('conversation.sources.view_more', { count: sources.length - 3 })
```

Sources: [frontend/src/conversation/ConversationBubble.tsx:322-323]()

## Best Practices

When working with the localization system in DocsGPT:

1. **Never hardcode text strings** in components
2. **Test with different languages**, especially for layout issues with longer text
3. **Keep all language files in sync** when adding new features
4. **Use variables for dynamic content** rather than string concatenation
5. **Consider text length differences** between languages in UI design
6. **Maintain the exact same key structure** across all language files

## Technical Implementation Details

### File Organization

All localization files are stored in:
- `/frontend/src/locale/` directory
- Each language has a dedicated JSON file (e.g., `en.json`, `es.json`)

### CSS Considerations

The application uses Tailwind CSS for styling, which is largely independent of the localization system. However, some text elements may need responsive styling to accommodate different text lengths in various languages:

```css
.ellipsis-text {
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  text-overflow: ellipsis;
}
```

Sources: [frontend/src/index.css:525-531]()

## Conclusion

The localization system in DocsGPT provides a flexible way to support multiple languages, making the application accessible to users worldwide. By following the established patterns and best practices, developers can easily maintain existing translations and add support for new languages.

---

# Page: Deployment and CI/CD

# Deployment and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [application/Dockerfile](application/Dockerfile)
- [application/app.py](application/app.py)
- [application/core/settings.py](application/core/settings.py)
- [application/requirements.txt](application/requirements.txt)
- [application/wsgi.py](application/wsgi.py)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [package-lock.json](package-lock.json)

</details>



This document describes the deployment options and continuous integration/continuous deployment (CI/CD) procedures for DocsGPT. It covers Docker-based deployment configurations, environment setup, and automated deployment workflows. For information about initial installation and setup, see [Installation and Setup](#1.2).

## Deployment Architecture

DocsGPT is designed to be deployed using Docker and Docker Compose, which provides a consistent deployment experience across different environments. The system can be deployed with different configurations depending on the use case.

### High-Level Deployment Architecture

```mermaid
flowchart TD
    subgraph "Client Side"
        Browser["Web Browser"]
        Widget["Embeddable Widget"]
        Discord["Discord Bot"]
    end

    subgraph "DocsGPT Deployment"
        NGINX["NGINX Web Server<br>Port 5173"]
        
        subgraph "Docker Containers"
            Frontend["Frontend Container<br>(React App)"]
            Backend["Backend Container<br>(Flask API/Gunicorn)<br>Port 7091"]
            Celery["Celery Worker<br>Container"]
            Redis["Redis Container<br>Cache & Message Broker"]
            MongoDB["MongoDB Container<br>Document Storage"]
        end

        subgraph "Vector Store Options"
            FAISS["FAISS<br>(Local Vector DB)"]
            ES["Elasticsearch<br>(Optional)"]
            Qdrant["Qdrant<br>(Optional)"]
            Milvus["Milvus<br>(Optional)"]
            LanceDB["LanceDB<br>(Optional)"]
        end
    end

    subgraph "External Services"
        LLM["LLM Provider<br>(OpenAI, Anthropic, etc.)"]
        Ollama["Ollama<br>(Local LLM Option)"]
    end

    Browser --> NGINX
    Widget --> Backend
    Discord --> Backend
    NGINX --> Frontend
    Frontend --> Backend
    Backend --> Celery
    Backend --> Redis
    Backend --> MongoDB
    Backend --> FAISS
    Backend --> ES
    Backend --> Qdrant
    Backend --> Milvus
    Backend --> LanceDB
    Celery --> Redis
    Backend --> LLM
    Backend --> Ollama
```

Sources: 
- [application/app.py:1-116]()
- [application/Dockerfile:1-87]()
- [setup.sh:1-495]()
- [application/core/settings.py:1-106]()

## Docker-Based Deployment

DocsGPT uses a multi-stage Docker build process to create efficient container images for deployment. The `Dockerfile` defines two stages:

1. **Builder Stage**: Sets up the environment and installs dependencies
2. **Final Stage**: Creates a minimal runtime environment for the application

### Docker Container Architecture

```mermaid
flowchart TD
    subgraph "Docker Compose Deployment"
        Frontend["Frontend Container<br>Node.js/Vite"]
        Backend["Backend Container<br>Python 3.12/Flask/Gunicorn"]
        MongoDB["MongoDB Container"]
        Redis["Redis Container"]
        VectorStore["Vector Store Container<br>(FAISS/Elasticsearch/etc.)"]
        LLM["LLM Container<br>(Optional Ollama)"]
    end

    subgraph "Backend Container Details"
        WSGI["wsgi.py<br>Entry Point"]
        App["app.py<br>Flask Application"]
        Settings["settings.py<br>Configuration"]
        CeleryWorker["Celery Worker<br>Task Processing"]
    end

    Frontend --> Backend
    Backend --> MongoDB
    Backend --> Redis
    Backend --> VectorStore
    Backend --> LLM
    WSGI --> App
    App --> Settings
    App --> CeleryWorker
```

The `Dockerfile` for the backend service demonstrates several best practices:

1. Uses a specific Python version (3.12) for consistency
2. Creates a non-root user (`appuser`) for running the application securely
3. Sets up a virtual environment for dependency isolation
4. Uses multi-stage build to reduce the final image size

Sources:
- [application/Dockerfile:1-87]()
- [application/wsgi.py:1-6]()
- [application/requirements.txt:1-97]()

## Deployment Options

DocsGPT provides a flexible deployment setup script (`setup.sh`) that allows users to deploy the application with different configurations based on their needs.

### Deployment Workflow

```mermaid
flowchart TD
    Start["Start setup.sh"]
    CheckDocker["Check if Docker is running"]
    Menu["Display deployment options"]
    
    subgraph "Deployment Options"
        PublicAPI["1. Use DocsGPT Public API Endpoint"]
        LocalOllama["2. Serve Local (with Ollama)"]
        LocalInference["3. Connect Local Inference Engine"]
        CloudAPI["4. Connect Cloud API Provider"]
    end
    
    EnvSetup["Set up .env file with configuration"]
    DockerCompose["Run docker-compose"]
    Complete["Deployment Complete"]
    
    Start --> CheckDocker
    CheckDocker --> Menu
    Menu --> PublicAPI
    Menu --> LocalOllama
    Menu --> LocalInference
    Menu --> CloudAPI
    
    PublicAPI --> EnvSetup
    LocalOllama --> EnvSetup
    LocalInference --> EnvSetup
    CloudAPI --> EnvSetup
    
    EnvSetup --> DockerCompose
    DockerCompose --> Complete
```

The four main deployment options are:

1. **Use DocsGPT Public API Endpoint**: Simplest option that connects to the public hosted API
2. **Serve Local (with Ollama)**: Deploys with a local Ollama LLM instance
3. **Connect Local Inference Engine**: Connects to a local inference engine like LLaMA.cpp, TGI, SGLang, etc.
4. **Connect Cloud API Provider**: Connects to cloud LLM providers like OpenAI, Google AI, Anthropic, etc.

For each option, the script sets up the appropriate environment variables and starts the application using Docker Compose.

Sources:
- [setup.sh:110-492]()

### Environment Configuration

Environment variables are used to configure the application for different deployment scenarios. The setup script creates a `.env` file that is used by Docker Compose to pass configuration to the containers.

The key configuration parameters include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `LLM_NAME` | Name of the LLM provider | `openai`, `anthropic`, `google`, `docsgpt` |
| `MODEL_NAME` | Model to use with the provider | `gpt-4o`, `claude-3.5-sonnet-latest` |
| `API_KEY` | API key for the LLM provider | `sk-...` |
| `VITE_API_STREAMING` | Enable/disable response streaming | `true` |
| `OPENAI_BASE_URL` | Base URL for custom OpenAI-compatible APIs | `http://localhost:11434/v1` |
| `VECTOR_STORE` | Vector database to use | `faiss`, `elasticsearch`, `qdrant` |
| `CELERY_BROKER_URL` | URL for Celery message broker | `redis://localhost:6379/0` |
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017/docsgpt` |

Sources:
- [application/core/settings.py:12-102]()
- [setup.sh:169-465]()

## Container Configuration and Orchestration

DocsGPT uses Docker Compose for container orchestration. The main Docker Compose file is located at `deployment/docker-compose.yaml` and it defines the services needed for the application.

### Flask Application Container

The backend Flask application is served using Gunicorn, which is a production-ready WSGI server. The configuration is specified in the `Dockerfile` with the following command:

```
CMD ["gunicorn", "-w", "2", "--timeout", "120", "--bind", "0.0.0.0:7091", "application.wsgi:app"]
```

This configuration:
- Uses 2 worker processes (`-w 2`)
- Sets a request timeout of 120 seconds
- Binds to port 7091
- Uses the WSGI application defined in `application.wsgi:app`

Sources:
- [application/Dockerfile:86-87]()
- [application/wsgi.py:1-6]()

## Extending DocsGPT

### Discord Bot Deployment

DocsGPT can be extended with a Discord bot that provides conversation capabilities through Discord channels. The bot can be deployed as a separate service that connects to the main DocsGPT API.

```mermaid
flowchart TD
    subgraph "Discord Bot Deployment"
        DiscordAPI["Discord API"]
        DiscordBot["DocsGPT Discord Bot<br>(bot.py)"]
        DocsGPT["DocsGPT API"]
    end

    DiscordAPI -- "Events<br>(Messages, Commands)" --> DiscordBot
    DiscordBot -- "API Requests" --> DocsGPT
    DocsGPT -- "Responses" --> DiscordBot
    DiscordBot -- "Replies" --> DiscordAPI
```

The Discord bot configuration requires:
- `DISCORD_TOKEN`: Discord bot token from the Discord Developer Portal
- `API_BASE`: Base URL of the DocsGPT API (default: `https://gptcloud.arc53.com`)
- `API_KEY`: API key for the DocsGPT API

Sources:
- [extensions/discord/bot.py:1-157]()

## Production Deployment Considerations

When deploying DocsGPT in production, consider the following:

1. **Security**:
   - Use the non-root user in the Docker container
   - Set up proper authentication using the JWT token system
   - Secure API keys and sensitive configuration

2. **Scaling**:
   - Adjust the Gunicorn worker count based on available CPU cores
   - Consider using a load balancer for high-traffic deployments
   - Scale the Celery workers independently based on workload

3. **Persistence**:
   - Use persistent volumes for MongoDB and vector databases
   - Backup critical data regularly

4. **Monitoring**:
   - Set up logging and monitoring for the application
   - Monitor container health and resource usage

5. **Updates**:
   - Implement a strategy for updating the application without downtime
   - Consider using rolling updates with Docker Compose or Kubernetes

Sources:
- [application/app.py:30-116]()
- [application/Dockerfile:58-84]()

## Authentication in Deployment

DocsGPT supports multiple authentication types that can be configured based on deployment needs:

| Auth Type | Description | Use Case |
|-----------|-------------|----------|
| `None` | No authentication required | Development, private deployments |
| `simple_jwt` | Simple JWT token generated at startup | Basic protection |
| `session_jwt` | JWT tokens with session management | Production deployments |

For JWT-based authentication, a secret key is automatically generated if not provided and stored in a `.jwt_secret_key` file.

Sources:
- [application/app.py:43-59]()
- [application/app.py:80-102]()

## Deployment Environment Examples

### Example: Deploying with OpenAI Integration

```bash
# In .env file
API_KEY=your_openai_api_key
LLM_NAME=openai
MODEL_NAME=gpt-4o
VITE_API_STREAMING=true
VECTOR_STORE=faiss
```

### Example: Deploying with Local Ollama

```bash
# In .env file
API_KEY=xxxx
LLM_NAME=openai
MODEL_NAME=llama3.2:1b
VITE_API_STREAMING=true
OPENAI_BASE_URL=http://host.docker.internal:11434/v1
EMBEDDINGS_NAME=huggingface_sentence-transformers/all-mpnet-base-v2
```

Sources:
- [setup.sh:150-458]()

## Summary

DocsGPT deployment is primarily Docker-based, providing a flexible and scalable way to deploy the application in various environments. The setup script simplifies the process by handling configuration and orchestration. While there isn't an explicit CI/CD pipeline configuration in the provided files, the Docker-based architecture makes it straightforward to integrate with standard CI/CD systems like GitHub Actions, Jenkins, or GitLab CI.

For more detailed information about the overall architecture of DocsGPT, see [System Architecture](#2).

---

# Page: Documentation Site Development

# Documentation Site Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)

</details>



## Purpose and Scope

This document covers the development, configuration, and maintenance of the DocsGPT documentation website located in the `docs/` directory. The documentation site is built with Next.js and Nextra, providing a modern, searchable, and interactive documentation experience with integrated AI chat capabilities.

For information about the React widget component itself, see [React Widget](#5.1). For the HTML widget standalone version, see [HTML Widget](#5.2).

---

## Technology Stack

The DocsGPT documentation site uses the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | ^15.3.3 | React-based static site generation framework |
| **Nextra** | ^2.13.2 | Documentation theme and MDX processing |
| **nextra-theme-docs** | ^2.13.2 | Pre-built documentation theme with search and navigation |
| **React** | ^18.2.0 | UI component library |
| **MDX** | 2.x | Markdown with JSX support for documentation pages |
| **docsgpt-react** | ^0.5.1 | Embedded chat widget for live AI assistance |
| **@vercel/analytics** | ^1.1.1 | Page view and user interaction analytics |

The stack prioritizes static site generation for fast loading times, MDX for rich content authoring, and built-in search capabilities through Nextra.

**Sources:** [docs/package.json:1-17]()

---

## Project Structure

```mermaid
graph TB
    subgraph "docs/ Directory"
        pages["pages/<br/>MDX content files"]
        public["public/<br/>Static assets"]
        appFile["pages/_app.mdx<br/>Global app wrapper"]
        themeConfig["theme.config.jsx<br/>Nextra theme settings"]
        nextConfig["next.config.js<br/>Next.js config"]
        packageJson["package.json<br/>Dependencies"]
    end
    
    subgraph "Page Types"
        indexMdx["index.mdx<br/>Homepage"]
        guideMdx["*.mdx files<br/>Documentation pages"]
        metaJson["_meta.json<br/>Navigation structure"]
    end
    
    subgraph "Public Assets"
        images["cute-docsgpt.png<br/>Logo images"]
        favicons["favicons/<br/>Site icons"]
        videos["Video files"]
    end
    
    pages --> indexMdx
    pages --> guideMdx
    pages --> metaJson
    public --> images
    public --> favicons
    public --> videos
    
    nextConfig --> themeConfig
    themeConfig --> appFile
    appFile --> pages
```

### Directory Structure

The `docs/` directory follows the standard Nextra documentation structure:

- **`pages/`**: Contains all MDX documentation files. Each `.mdx` file becomes a page, with URL paths matching the file structure.
- **`pages/_app.mdx`**: Global application wrapper that includes the DocsGPTWidget on every page.
- **`public/`**: Static assets including images, favicons, and videos served directly.
- **`theme.config.jsx`**: Nextra theme configuration defining branding, navigation, and SEO settings.
- **`next.config.js`**: Minimal Next.js configuration that wraps the site with Nextra.
- **`package.json`**: Dependency declarations and npm scripts for development and build.

**Sources:** [docs/README.md:16-20](), [docs/package.json:1-17](), [docs/next.config.js:1-10]()

---

## Configuration System

### Next.js Configuration

```mermaid
graph LR
    nextConfig["next.config.js"]
    withNextra["withNextra()"]
    nextraConfig["Nextra Config<br/>theme: nextra-theme-docs<br/>themeConfig: theme.config.jsx"]
    themeFile["theme.config.jsx"]
    
    nextConfig --> withNextra
    withNextra --> nextraConfig
    nextraConfig --> themeFile
```

The site uses a minimal Next.js configuration that delegates to Nextra for documentation-specific features:

[docs/next.config.js:1-9]()

The `withNextra()` higher-order function wraps the Next.js configuration and injects:
- MDX processing pipeline
- Search indexing
- Navigation generation from file structure
- Theme application from `theme.config.jsx`

### Theme Configuration

The `theme.config.jsx` file defines the complete documentation site appearance and behavior:

| Configuration Area | Key Properties | Description |
|-------------------|----------------|-------------|
| **Branding** | `logo()`, `primaryHue` | Custom logo component and color scheme |
| **Repository** | `docsRepositoryBase`, `project.link` | GitHub integration for "Edit this page" links |
| **Navigation** | `sidebar.defaultMenuCollapseLevel` | Sidebar behavior and structure |
| **Social** | `chat.link` | Discord community link |
| **SEO** | `head()`, `useNextSeoProps()` | Meta tags, Open Graph, Twitter cards |
| **Footer** | `footer.text` | Custom footer content with links |
| **Analytics** | Embedded in sidebar | Vercel Analytics integration |

**Sources:** [docs/theme.config.jsx:1-161]()

#### Logo Component

```mermaid
graph LR
    useTheme["useTheme hook"]
    Logo["Logo component"]
    CuteLogo["cute-docsgpt.png"]
    ThemeValue["theme value<br/>light/dark"]
    
    useTheme --> ThemeValue
    ThemeValue --> Logo
    CuteLogo --> Logo
    Logo --> Render["Image + Text<br/>DocsGPT Docs"]
```

The custom logo component defined in [docs/theme.config.jsx:11-22]() uses Next.js Image optimization and theme detection to display the DocsGPT logo with text. The logo appears in both the navbar and sidebar separator sections.

#### SEO Configuration

The `head()` function in [docs/theme.config.jsx:85-137]() dynamically generates meta tags for each page:

- **Title**: Constructed from frontmatter `title` field with `"– DocsGPT Documentation"` suffix
- **Description**: Falls back from frontmatter to default value
- **Open Graph**: Full support for Facebook/LinkedIn link previews
- **Twitter Card**: Summary with large image format
- **Favicons**: Multiple sizes for iOS, Android, and desktop browsers

**Sources:** [docs/theme.config.jsx:24-161]()

---

## Content Management

### MDX Page Structure

Documentation pages use MDX (Markdown + JSX), allowing rich content with React components:

```mermaid
graph TB
    mdxFile["*.mdx file"]
    frontmatter["Frontmatter<br/>title, description"]
    imports["Import statements<br/>components, images"]
    content["Markdown content<br/>headings, text, tables"]
    jsxComponents["JSX components<br/>Cards, Tabs, Video"]
    
    mdxFile --> frontmatter
    mdxFile --> imports
    mdxFile --> content
    mdxFile --> jsxComponents
    
    frontmatter --> SEO["Used for SEO meta tags"]
    imports --> nextraComponents["nextra/components"]
    jsxComponents --> nextImage["next/image"]
```

Example page structure from [docs/pages/index.mdx:1-95]():

```markdown
---
title: 'Home'
description: Documentation of DocsGPT...
---
import { Cards, Card } from 'nextra/components'
import Image from 'next/image'

# **DocsGPT 🦖**

Content with markdown formatting...

<Cards>
  <Card title="Title" href="/path" />
</Cards>
```

The frontmatter YAML block at the top provides metadata, imports bring in components, and the body mixes standard Markdown with JSX components for rich interactions.

### Navigation Structure

Nextra automatically generates navigation from the file structure in `pages/`. Page ordering and grouping can be controlled with `_meta.json` files in each directory:

```json
{
  "index": "Home",
  "quickstart": "Quickstart",
  "Deploying": "Deployment",
  "Models": "LLM Configuration"
}
```

These meta files define:
- Display names for pages (keys are filenames without extension)
- Page ordering in the sidebar
- Section grouping and separators

**Sources:** [docs/pages/index.mdx:1-95](), [docs/README.md:16-20]()

---

## Widget Integration

### Global Widget Embedding

```mermaid
graph TB
    appFile["pages/_app.mdx"]
    Component["Component prop<br/>Current page"]
    DocsGPTWidget["DocsGPTWidget<br/>docsgpt-react"]
    AllPages["All pages in site"]
    
    appFile --> Component
    appFile --> DocsGPTWidget
    Component --> AllPages
    DocsGPTWidget --> AllPages
    
    DocsGPTWidget --> apiKey["apiKey:<br/>5d8270cb-735f-484e-9dc9-5b407f24e652"]
    DocsGPTWidget --> theme["theme: dark"]
    DocsGPTWidget --> size["size: medium"]
    DocsGPTWidget --> showSources["showSources: true"]
```

The DocsGPTWidget is embedded globally through the custom App component:

[docs/pages/_app.mdx:1-11]()

This configuration:
- **API Key**: Links to a specific DocsGPT API key scoped to the documentation sources
- **Theme**: Matches the dark theme of the documentation site
- **Size**: Medium provides good visibility without overwhelming the page
- **Show Sources**: Enables citation display for transparency

The widget appears as a floating button in the bottom-right corner on all pages, providing context-aware assistance based on the documentation content.

### Widget Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `apiKey` | `5d8270cb-735f-484e-9dc9-5b407f24e652` | Authentication with DocsGPT API backend |
| `showSources` | `true` | Display source citations for answers |
| `theme` | `dark` | Match documentation site dark theme |
| `size` | `medium` | Balance visibility and screen space |

The widget connects to the DocsGPT API (default: `https://gptcloud.arc53.com`) and retrieves answers from the indexed documentation, providing an interactive help system for readers.

**Sources:** [docs/pages/_app.mdx:1-11](), [docs/pages/Extensions/chat-widget.mdx:1-159]()

---

## Development Workflow

### Local Development Setup

```mermaid
graph TB
    clone["git clone<br/>arc53/DocsGPT"]
    navigate["cd DocsGPT/docs"]
    checkNode["node --version<br/>npm --version"]
    installYarn["npm install --global yarn"]
    installDeps["yarn install"]
    startDev["yarn dev"]
    browser["http://localhost:3000"]
    
    clone --> navigate
    navigate --> checkNode
    checkNode --> installYarn
    installYarn --> installDeps
    installDeps --> startDev
    startDev --> browser
```

**Setup Steps:**

1. **Clone Repository**: `git clone https://github.com/arc53/DocsGPT.git`
2. **Navigate**: `cd DocsGPT/docs`
3. **Verify Node.js**: Ensure Node.js and npm are installed
4. **Install Yarn**: `npm install --global yarn`
5. **Install Dependencies**: `yarn install`
6. **Start Development Server**: `yarn dev`

The development server runs on port 3000 with hot module replacement, instantly reflecting changes to MDX files and configuration.

**Sources:** [docs/README.md:1-52](), [docs/package.json:2-6]()

### Available Scripts

| Command | Purpose | Description |
|---------|---------|-------------|
| `yarn dev` | Development | Starts Next.js dev server on port 3000 with HMR |
| `yarn build` | Production Build | Generates static HTML for all pages |
| `yarn start` | Production Server | Serves built site (after `yarn build`) |

**Development Workflow:**

1. Make changes to MDX files in `pages/`
2. Browser automatically refreshes showing updates
3. Add new pages by creating new `.mdx` files
4. Update navigation with `_meta.json` files
5. Modify theme settings in `theme.config.jsx`
6. Test thoroughly before committing

**Sources:** [docs/package.json:2-6]()

---

## Page Rendering Flow

```mermaid
graph TB
    Request["HTTP Request<br/>/path/to/page"]
    NextJS["Next.js Router"]
    AppWrapper["_app.mdx<br/>Global wrapper"]
    MDXFile["page.mdx<br/>Content file"]
    ProcessMDX["MDX Processor<br/>Nextra plugin"]
    ReactTree["React Component Tree"]
    DocsGPTWidget["DocsGPTWidget<br/>Floating chat"]
    HTML["HTML Response"]
    
    Request --> NextJS
    NextJS --> AppWrapper
    AppWrapper --> MDXFile
    MDXFile --> ProcessMDX
    ProcessMDX --> ReactTree
    AppWrapper --> DocsGPTWidget
    ReactTree --> HTML
    DocsGPTWidget --> HTML
    
    subgraph "MDX Processing"
        ProcessMDX --> ParseMD["Parse Markdown"]
        ParseMD --> TransformJSX["Transform JSX"]
        TransformJSX --> ReactComponents["React Components"]
    end
```

**Rendering Steps:**

1. **Request**: Browser requests a documentation page
2. **Routing**: Next.js router matches URL to file in `pages/`
3. **App Wrapper**: `_app.mdx` wraps the page and adds DocsGPTWidget
4. **MDX Processing**: Nextra transforms MDX to React components
5. **Component Tree**: React renders the complete component tree
6. **Response**: HTML is sent to browser (SSG) or rendered client-side

During build (`yarn build`), this process runs for all pages, generating static HTML files for optimal performance. The DocsGPTWidget hydrates on the client side to provide interactivity.

**Sources:** [docs/pages/_app.mdx:1-11](), [docs/next.config.js:1-9]()

---

## Theme Customization

### Color Scheme

The documentation site uses a custom color scheme defined in [docs/theme.config.jsx:47-50]():

```javascript
primaryHue: {
  dark: 207,
  light: 212,
}
```

These HSL hue values control the primary accent color:
- **Dark mode**: Hue 207 (blue tones)
- **Light mode**: Hue 212 (slightly lighter blue)

### Dark Mode Configuration

The site defaults to dark mode via [docs/theme.config.jsx:44-46]():

```javascript
darkMode: true,
nextThemes: {
  defaultTheme: 'dark',
}
```

Users can toggle between light and dark modes using the theme switcher in the navigation bar, with their preference persisted to localStorage.

### Sidebar Customization

```mermaid
graph LR
    sidebar["Sidebar Config"]
    collapse["defaultMenuCollapseLevel: 1"]
    titleComponent["titleComponent function"]
    
    sidebar --> collapse
    sidebar --> titleComponent
    
    titleComponent --> separator["type === 'separator'"]
    titleComponent --> regular["type === regular"]
    
    separator --> LogoTitle["Logo + Title + Analytics"]
    regular --> PlainTitle["Title + Analytics"]
```

The sidebar configuration in [docs/theme.config.jsx:138-154]() customizes:

- **Collapse Level**: Top-level items expanded, children collapsed
- **Title Components**: Different rendering for separators vs. regular items
- **Analytics Injection**: Vercel Analytics embedded in sidebar title components

**Sources:** [docs/theme.config.jsx:24-161]()

---

## Build and Deployment

### Static Site Generation

```mermaid
graph TB
    buildCmd["yarn build"]
    nextBuild["next build"]
    generateStatic["Generate Static HTML"]
    optimizeImages["Optimize Images<br/>next/image"]
    bundleJS["Bundle JavaScript"]
    outputDir["out/ directory<br/>Static files"]
    
    buildCmd --> nextBuild
    nextBuild --> generateStatic
    nextBuild --> optimizeImages
    nextBuild --> bundleJS
    
    generateStatic --> outputDir
    optimizeImages --> outputDir
    bundleJS --> outputDir
    
    subgraph "Generated Files"
        outputDir --> htmlFiles["index.html<br/>*.html"]
        outputDir --> assets["_next/<br/>JS, CSS, images"]
        outputDir --> publicFiles["favicon, images"]
    end
```

The build process:

1. **Execution**: `yarn build` triggers Next.js build
2. **Page Generation**: All `.mdx` files are transformed to static HTML
3. **Asset Optimization**: Images are optimized, JavaScript is bundled and minified
4. **Output**: Static files ready for deployment to any web server

### Deployment Options

| Platform | Method | Configuration |
|----------|--------|---------------|
| **Vercel** | Connect GitHub repo | Automatic detection of Next.js |
| **Netlify** | Connect GitHub repo | Build: `yarn build`, Publish: `out/` |
| **GitHub Pages** | Manual or CI/CD | Export static files, configure `basePath` |
| **AWS S3** | Static hosting | Upload `out/` directory contents |
| **Docker** | Custom Nginx container | Serve static files from `out/` |

The site is framework-agnostic after build, serving only static HTML, CSS, and JavaScript with no server-side runtime requirements.

**Sources:** [docs/package.json:2-6]()

---

## Analytics Integration

Vercel Analytics is embedded throughout the site for visitor tracking:

```mermaid
graph TB
    Analytics["@vercel/analytics"]
    themeConfig["theme.config.jsx"]
    sidebar["Sidebar Title Component"]
    pageViews["Page Views"]
    interactions["User Interactions"]
    dashboard["Vercel Dashboard"]
    
    themeConfig --> Analytics
    Analytics --> sidebar
    sidebar --> pageViews
    sidebar --> interactions
    pageViews --> dashboard
    interactions --> dashboard
```

The Analytics component appears in [docs/theme.config.jsx:145, 150]() within the sidebar title component, tracking:
- Page views and navigation patterns
- Time spent on pages
- User geography and device types
- Custom events (if configured)

Data is accessible through the Vercel dashboard for the project, providing insights into documentation usage patterns.

**Sources:** [docs/theme.config.jsx:2, 145, 150]()

---

## Adding New Documentation Pages

To add a new documentation page:

1. **Create MDX File**: Add `pages/your-section/new-page.mdx`
2. **Add Frontmatter**: Include `title` and `description`
3. **Write Content**: Use Markdown with optional JSX components
4. **Update Navigation**: Add entry to `_meta.json` in the directory
5. **Test Locally**: Run `yarn dev` and verify rendering
6. **Commit Changes**: Push to repository

Example new page structure:

```mdx
---
title: 'Your Page Title'
description: Brief description for SEO
---
import { Tabs } from 'nextra/components'

# Your Page Title

## Section 1

Content goes here...

<Tabs items={['Tab 1', 'Tab 2']}>
  <Tabs.Tab>Tab 1 content</Tabs.Tab>
  <Tabs.Tab>Tab 2 content</Tabs.Tab>
</Tabs>
```

The page will automatically appear in navigation based on its location in the file structure and `_meta.json` configuration.

**Sources:** [docs/pages/index.mdx:1-95](), [docs/pages/Extensions/chat-widget.mdx:1-159]()