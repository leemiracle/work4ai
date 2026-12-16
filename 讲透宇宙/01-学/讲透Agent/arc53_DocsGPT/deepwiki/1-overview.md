<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 1 Overview · fetched 2026-11-13 -->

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

