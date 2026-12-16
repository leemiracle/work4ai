<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 2 System Architecture · fetched 2026-11-19 -->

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

