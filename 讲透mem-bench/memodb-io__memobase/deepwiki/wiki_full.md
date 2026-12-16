# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [LICENSE](LICENSE)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/900-chats/readme.md](docs/experiments/900-chats/readme.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [docs/site/cost.mdx](docs/site/cost.mdx)
- [docs/site/features.mdx](docs/site/features.mdx)
- [docs/site/introduction.mdx](docs/site/introduction.mdx)
- [docs/site/quickstart.mdx](docs/site/quickstart.mdx)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to Memobase, a user memory system for LLM applications. It covers the fundamental architecture, core concepts, and primary components that enable Memobase to build and maintain long-term user profiles from conversational data.

For detailed information on specific subsystems:
- Installation and setup instructions: see [Getting Started]()
- Server architecture and components: see [Server Architecture]()
- Client SDKs and API usage: see [Client SDKs]()
- Data model details: see [Data Models]()
- Deployment configurations: see [Deployment]()

**Sources:** [readme.md:53-55](), [docs/site/introduction.mdx:5-11]()

## What is Memobase

Memobase is a **profile-based memory backend** designed to transform unstructured conversational data into organized, queryable user profiles and event timelines [readme.md:53-54](). Unlike traditional RAG systems that perform semantic search at query time, Memobase pre-processes user data into structured memory that can be retrieved with simple SQL operations, keeping online latency under 100ms [readme.md:61-62]().

The system is designed around three core metrics:

| Metric | Implementation Strategy |
|-----------|----------------|
| **Performance** | Top-tier search performance in LOCOMO benchmark via structured profiles and event gists [readme.md:59-60](). |
| **LLM Cost** | Built-in buffer for each user to batch-process chats, distributing overhead efficiently [readme.md:60-61](). |
| **Latency** | Pre-compiled user profiles and event timelines available for instant access [readme.md:61-62](). |

**Sources:** [readme.md:53-62](), [docs/site/features.mdx:5-15]()

## System Architecture

### High-Level Component Diagram

This diagram bridges the conceptual system layers to the specific code entities in the `src/server/api/` directory.

```mermaid
graph TB
    subgraph "Client Layer"
        PythonSDK["Python SDK<br/>(memobase)"]
        NodeSDK["Node/Deno SDK<br/>(@memobase/memobase)"]
        GoSDK["Go SDK<br/>(memobase-go)"]
        RESTAPI["Direct REST API"]
    end
    
    subgraph "API Gateway - src/server/api/api.py"
        FastAPI["FastAPI Application"]
        AuthMiddleware["AuthMiddleware"]
        TelemetryMiddleware["telemetry_middleware"]
    end
    
    subgraph "Core Controllers - src/server/api/controllers/"
        UserController["user_controller.py"]
        BlobController["blob_controller.py"]
        BufferController["buffer_controller.py"]
        ProfileController["profile_controller.py"]
        EventController["event_controller.py"]
        ContextController["context_controller.py"]
    end
    
    subgraph "Processing Layer - src/server/api/modals/"
        ChatModal["chat_modal.py<br/>process_chat_blob()"]
        SummaryModal["summary_modal.py<br/>process_summary_blob()"]
        ExtractProfile["extract_profile_from_user_memo()"]
        MergeProfile["merge_or_valid_new_memos()"]
    end
    
    subgraph "LLM Layer - src/server/api/llm/"
        LLMComplete["llm_complete()"]
        EmbeddingService["get_embedding()"]
    end
    
    subgraph "Storage Layer"
        PostgreSQL["PostgreSQL + pgvector<br/>src/server/api/models/"]
        Redis["Redis<br/>Buffer & Cache"]
    end
    
    PythonSDK --> FastAPI
    NodeSDK --> FastAPI
    GoSDK --> FastAPI
    RESTAPI --> FastAPI
    
    FastAPI --> AuthMiddleware
    AuthMiddleware --> TelemetryMiddleware
    
    TelemetryMiddleware --> UserController
    TelemetryMiddleware --> BlobController
    TelemetryMiddleware --> ProfileController
    TelemetryMiddleware --> EventController
    TelemetryMiddleware --> ContextController
    
    BlobController --> BufferController
    BufferController --> ChatModal
    
    ChatModal --> ExtractProfile
    ExtractProfile --> MergeProfile
    
    ExtractProfile --> LLMComplete
    MergeProfile --> LLMComplete
    ChatModal --> EmbeddingService
    
    ProfileController --> PostgreSQL
    EventController --> PostgreSQL
    ContextController --> PostgreSQL
    BufferController --> Redis
    ChatModal --> PostgreSQL
```

**Sources:** [readme.md:153-155](), [docs/site/introduction.mdx:9-11](), [Changelog.md:61-64]()

### Request Flow and Data Entity Mapping

The following diagram maps REST endpoints to their internal function calls and the SQLAlchemy models they interact with.

```mermaid
graph LR
    subgraph "REST Endpoints"
        InsertBlob["POST /api/v1/blobs/insert/{user_id}"]
        FlushBuffer["POST /api/v1/users/buffer/{user_id}/{blob_type}"]
        GetProfile["GET /api/v1/users/profile/{user_id}"]
        GetContext["GET /api/v1/users/context/{user_id}"]
    end
    
    subgraph "Controller Methods"
        InsertBlobFunc["blob_controller.insert_blob_to_buffer()"]
        FlushFunc["buffer_controller.flush_buffer_by_ids()"]
        GetProfileFunc["profile_controller.get_user_profiles_data()"]
        GetContextFunc["context_controller.get_user_context()"]
    end
    
    subgraph "Core Logic"
        ProcessChat["chat_modal.process_chat_blob()"]
        Extract["extract_profile_from_user_memo()"]
        YOLOMerge["merge_or_valid_new_memos()"]
    end
    
    subgraph "Database Models (src/server/api/models/)"
        GeneralBlobModel["GeneralBlob"]
        BufferZoneModel["BufferZone"]
        UserProfileModel["UserProfile"]
        UserEventModel["UserEvent"]
        UserEventGistModel["UserEventGist"]
    end
    
    InsertBlob --> InsertBlobFunc
    FlushBuffer --> FlushFunc
    GetProfile --> GetProfileFunc
    GetContext --> GetContextFunc
    
    InsertBlobFunc --> GeneralBlobModel
    InsertBlobFunc --> BufferZoneModel
    
    FlushFunc --> ProcessChat
    ProcessChat --> Extract
    Extract --> YOLOMerge
    YOLOMerge --> UserProfileModel
    ProcessChat --> UserEventModel
    ProcessChat --> UserEventGistModel
    
    GetProfileFunc --> UserProfileModel
    GetContextFunc --> UserEventGistModel
```

**Sources:** [docs/site/api-reference/blobs/insert_data.mdx:1-6](), [Changelog.md:32-37](), [readme.md:153-155]()

## Core Concepts

### Blobs: Data Input Units

Blobs are the primary data input format. Each blob represents a discrete unit of user interaction that gets buffered before processing [docs/site/features.mdx:22-23]().

| Blob Type | Purpose | Implementation |
|-----------|---------|----------------|
| `ChatBlob` | Conversational messages between user and assistant | [docs/site/api-reference/blobs/modal/chat.mdx:1-10]() |
| `SummaryBlob` | Direct insertion of pre-summarized user information | [docs/site/api-reference/blobs/modal/summary.mdx:1-6]() |
| `DocBlob` | Document-based context | [docs/site/api-reference/blobs/insert_data.mdx:13-13]() (In Progress) |

**Sources:** [docs/site/api-reference/blobs/insert_data.mdx:1-16](), [Changelog.md:15-16]()

### Profiles: Structured User Memory

User profiles organize extracted facts into a hierarchical structure of topics and subtopics [docs/site/features.mdx:12-14]().

```json
{
  "basic_info": {
    "name": "오*영",
    "language_spoken": ["English", "Korean"]
  },
  "education": {
    "major": "국어국문학과 (Korean Language and Literature)"
  },
  "interest": {
    "games": "Cyberpunk 2077"
  }
}
```

This structured format allows for predictable recall and easy parsing in AI logic [docs/site/features.mdx:13-15]().

**Sources:** [readme.md:72-96](), [docs/site/features.mdx:11-15]()

### Events and Gists: Temporal Memory

Memobase records a timeline of user events to answer time-related questions [readme.md:137-140](). 
- **UserEvent**: Stores the raw event data and tags (e.g., `emotion`, `goal`) [Changelog.md:139-143]().
- **UserEventGist**: Fine-grained gists that enable detailed semantic search on the user's timeline [Changelog.md:32-36]().

**Sources:** [readme.md:137-140](), [Changelog.md:32-36](), [Changelog.md:139-143]()

### Buffer System: Batch Processing

Memobase utilizes a buffer for each user to batch-process interactions [readme.md:151-152]().
1. **Insertion**: Data is added to a temporary buffer [docs/site/features.mdx:23-24]().
2. **Buffering**: Recent data is held until a threshold is met or a manual flush is triggered [docs/site/features.mdx:23-24]().
3. **Flush**: The buffer is processed by the LLM pipeline to update long-term profiles and events [docs/site/features.mdx:23-24]().

**Sources:** [readme.md:151-152](), [docs/site/features.mdx:21-25]()

## Data Processing Pipeline

### Extract-Merge-Organize Workflow

Memobase has optimized its internal workflow to reduce LLM calls and token costs.

1. **Extraction**: The system analyzes the buffered messages to extract new facts [Changelog.md:37-38]().
2. **YOLO Merge**: Introduced in version `0.0.40`, this uses a single "YOLO" profile merge instead of multiple iterative merges, reducing token costs by approximately 30-50% [Changelog.md:1-6](), [readme.md:99-100]().
3. **Event Gist Generation**: Detailed gists are created for the event timeline to support high-performance temporal queries [Changelog.md:100-101]().

**Sources:** [Changelog.md:1-6](), [Changelog.md:99-101](), [readme.md:99-100]()

## Key Features

- **Multi-Lingual Support**: Built-in prompts for English (default), Chinese (`zh`), and Japanese (`ja`) [docs/site/introduction.mdx:14-21]().
- **Time-aware Memory**: Superior performance on temporal memory benchmarks (SOTA on LOCOMO) [readme.md:137-140]().
- **Controllable Profiles**: Flexible configuration for custom memory slots and profile validation [readme.md:141-144](), [Changelog.md:141-143]().
- **Production Ready**: Built with FastAPI, PostgreSQL (pgvector), and Redis; supports telemetry and authentication [readme.md:153-155]().
- **Easy Integration**: SDKs available for Python, Node/TypeScript, and Go [readme.md:145-148]().

**Sources:** [readme.md:127-155](), [docs/site/introduction.mdx:14-21](), [Changelog.md:141-143]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [docs/site/quickstart.mdx](docs/site/quickstart.mdx)
- [readme.md](readme.md)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)

</details>



This document provides an overview of the steps required to begin using Memobase in your application. It covers the prerequisites, basic workflow, and client SDK structure needed to integrate long-term user memory into your LLM applications.

For detailed installation instructions, see [Installation](#2.1). For a complete walkthrough with code examples, see [Quick Start Guide](#2.2). For conceptual background on how Memobase works, see [Core Concepts](#2.3).

## Prerequisites

Before you can use Memobase, you need two components:

### Server Instance

You must have access to a running Memobase server. You have two options:

| Option | Description | Setup |
|--------|-------------|-------|
| **Self-hosted** | Run your own server using Docker | See [Docker Deployment](#8.1) |
| **Memobase Cloud** | Use the hosted service with free tier | Sign up at https://www.memobase.io |

Once your server is running, you will have:
- **Project URL**: The base URL for API requests (e.g., `http://localhost:8019` or `https://api.memobase.dev`) [src/client/memobase/core/entry.py:32-33]()
- **API Key**: Authentication token (e.g., `secret` for local, `sk-proj-xxxxx` for cloud) [src/client/memobase/core/entry.py:31]()

### Client SDK

Install the appropriate SDK for your programming language:

| Language | Installation Command |
|----------|---------------------|
| Python | `pip install memobase` |
| Node.js | `npm install @memobase/memobase` |
| Deno | `deno add jsr:@memobase/memobase` |
| Go | `go get github.com/memodb-io/memobase/src/client/memobase-go@latest` |

**Sources:** [readme.md:9-23](), [docs/site/quickstart.mdx:25-43]()

## Basic Usage Workflow

Memobase follows a simple workflow pattern that separates data ingestion from memory processing:

```mermaid
graph LR
    A["1. Initialize Client"] --> B["2. Get/Create User"]
    B --> C["3. Insert Blobs"]
    C --> D["4. Flush Buffer"]
    D --> E["5. Retrieve Memory"]
    E --> F["6. Use in Context"]
    
    C -.->|"Batch Processing"| C
    D -.->|"Async by default"| D
```

**Workflow: Basic Memobase Usage Pattern**

### 1. Initialize Client

Create a `MemoBaseClient` instance with your credentials:

```python
from memobase import MemoBaseClient

client = MemoBaseClient(
    project_url="http://localhost:8019",  # or your cloud URL
    api_key="secret"                       # or your API key
)

# Verify connection
assert client.ping()
```

The `MemoBaseClient` class manages HTTP communication with the server and provides methods for project-level operations.

**Sources:** [src/client/memobase/core/entry.py:29-63](), [docs/site/quickstart.mdx:54-138]()

### 2. Get or Create User

Every memory operation is scoped to a specific user:

```python
# Create new user
user_id = client.add_user({"name": "Gustavo"})

# Get existing user
user = client.get_user(user_id)

# Or get-or-create pattern
user = client.get_or_create_user("gustavo-123")
```

The `User` object encapsulates all user-scoped operations.

**Sources:** [src/client/memobase/core/entry.py:81-104](), [docs/site/quickstart.mdx:141-198]()

### 3. Insert Data (Blobs)

Insert conversation data or documents as "blobs":

```python
from memobase import ChatBlob

blob = ChatBlob(messages=[
    {"role": "user", "content": "Hi, I'm Gus from San Francisco"},
    {"role": "assistant", "content": "Hello Gus! Nice to meet you."}
])

blob_id = user.insert(blob)
```

Blobs are temporarily stored in a buffer zone before processing. Supported blob types include `ChatBlob` and `SummaryBlob`. [docs/site/api-reference/blobs/insert_data.mdx:10-16]()

**Sources:** [src/client/memobase/core/entry.py:136-143](), [docs/site/quickstart.mdx:228-277]()

### 4. Flush Buffer

Trigger memory processing explicitly:

```python
# Asynchronous flush (returns immediately)
user.flush()

# Synchronous flush (waits for completion)
user.flush(sync=True)
```

Flushing converts buffered blobs into structured profiles and events through LLM processing. This reduces the number of LLM calls by batching chats. [readme.md:99](), [readme.md:149-151]()

**Sources:** [src/client/memobase/core/entry.py:165-171](), [Changelog.md:58-62]()

### 5. Retrieve Memory

Access structured user memory:

```python
# Get user profiles as structured data
profiles = user.profile(need_json=True)

# Get formatted context string for LLM prompts
context = user.context(max_token_size=500)

# Get recent events or gists
events = user.event()
gists = user.event_gist()
```

**Sources:** [src/client/memobase/core/entry.py:197-233](), [src/client/memobase/core/entry.py:355-411](), [Changelog.md:36]()

### 6. Use in LLM Context

Inject memory into your LLM prompts. You can even pass a prompt template to the context API to pack memories directly. [Changelog.md:43](), [readme.md:101]()

```python
memory_context = user.context(max_token_size=500)

system_prompt = f"You are a helpful assistant.\n\n{memory_context}"
# Use system_prompt with your LLM provider
```

**Sources:** [readme.md:115](), [docs/site/quickstart.mdx:431-462]()

## Client SDK Architecture

The client SDK follows a two-tier structure that maps directly to the API endpoints:

```mermaid
graph TB
    subgraph "Client Layer"
        Client["MemoBaseClient<br/>(entry.py:30)"]
        AClient["AsyncMemoBaseClient<br/>(async_entry.py:29)"]
    end
    
    subgraph "User Object Layer"
        User["User<br/>(entry.py:131)"]
        AUser["AsyncUser<br/>(async_entry.py:143)"]
    end
    
    subgraph "Data Models"
        Blobs["Blob Types<br/>ChatBlob, SummaryBlob<br/>(blob.py)"]
        Profile["UserProfile<br/>(user.py:8)"]
        Event["UserEventData<br/>(user.py:62)"]
    end
    
    subgraph "HTTP Communication"
        HTTPX["httpx.Client<br/>httpx.AsyncClient"]
        API["FastAPI Server<br/>/api/v1/*"]
    end
    
    Client -->|"get_user()"| User
    AClient -->|"get_user()"| AUser
    
    User -->|"insert()"| Blobs
    User -->|"profile()"| Profile
    User -->|"event()"| Event
    User -->|"context()"| API
    
    Client --> HTTPX
    AClient --> HTTPX
    HTTPX --> API
```

**Diagram: SDK Architecture and Code Entity Mapping**

### Key Classes and Methods

#### MemoBaseClient

The top-level client for project operations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `ping()` | Test server connectivity | `bool` |
| `add_user(data, id)` | Create new user | `str` (user_id) |
| `get_user(user_id)` | Get User object | `User` |
| `get_config()` | Get profile configuration | `str` (YAML) |
| `get_usage()` | Get billing/usage data | `dict` |

**Sources:** [src/client/memobase/core/entry.py:29-128]()

#### User

User-scoped operations for memory management:

| Method | Purpose | Returns |
|--------|---------|---------|
| `insert(blob, sync)` | Add data to buffer | `str` (blob_id) |
| `flush(blob_type, sync)` | Process buffered data | `bool` |
| `profile(...)` | Get user profiles | `list[UserProfile]` |
| `context(...)` | Get formatted context | `str` |
| `event(...)` | Get recent events | `list[UserEventData]` |
| `event_gist(...)` | Get fine-grained event gists | `list[UserEventGistData]` |

**Sources:** [src/client/memobase/core/entry.py:131-412]()

### Async Variants

For asynchronous Python applications, use `AsyncMemoBaseClient` and `AsyncUser`:

```python
from memobase import AsyncMemoBaseClient

async with AsyncMemoBaseClient(...) as client:
    user = await client.get_user(user_id)
    profiles = await user.profile()
```

**Sources:** [src/client/memobase/core/async_entry.py:29-140]()

## Request-Response Flow

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant SDK as "MemoBaseClient<br/>(entry.py)"
    participant HTTP as "httpx.Client"
    participant API as "FastAPI<br/>(api.py)"
    
    App->>SDK: "client.get_user(user_id)"
    SDK->>HTTP: "GET /api/v1/users/{user_id}"
    HTTP->>API: "HTTP Request + Bearer token"
    API-->>HTTP: "BaseResponse{data: {...}}"
    HTTP-->>SDK: "unpack_response()"
    SDK-->>App: "User object"
    
    App->>SDK: "user.insert(ChatBlob(...))"
    SDK->>HTTP: "POST /api/v1/blobs/insert/{user_id}"
    HTTP-->>SDK: "unpack_response()"
    SDK-->>App: "blob_id"
```

**Diagram: Client-Server Communication Flow**

All API responses follow the `BaseResponse` pattern. The SDK's `unpack_response()` function handles error checking and extracts the data field. [src/client/memobase/network.py]()

**Sources:** [src/client/memobase/core/entry.py:42-48](), [docs/site/quickstart.mdx:131-137]()

## Memory Processing Pipeline Overview

When you call `user.flush()`, Memobase processes buffered chats to reduce token costs and improve temporal memory. [readme.md:99](), [readme.md:139]()

```mermaid
graph LR
    A["Buffer Zone"] -->|"flush triggered"| B["LLM Pipeline"]
    B --> C["Profile Update"]
    B --> D["Event Gist Creation"]
    
    subgraph "Pipeline (0.0.40+)"
        B1["Extract"] --> B2["YOLO Profile Merge"]
        B2 --> B3["Event Summary"]
    end
```

**Diagram: High-Level Memory Processing Flow**

The processing extracts facts and uses a "YOLO" profile merge strategy to reduce token costs by ~30%. [Changelog.md:5]()

**Sources:** [readme.md:149-151](), [Changelog.md:5](), [Changelog.md:36]()

## Configuration and Customization

Memobase behavior can be customized through profile configuration:

```python
config_yaml = client.get_config()
# Update configuration to design exactly what user info to capture
client.update_config(new_config)
```

**Sources:** [src/client/memobase/core/entry.py:65-75](), [readme.md:143]()

## Error Handling

The SDK raises `ServerError` exceptions when API calls fail, such as during healthchecks or user retrieval. [src/client/memobase/core/entry.py:60-61](), [src/client/memobase/core/entry.py:102]()

**Sources:** [src/client/memobase/error.py](), [src/client/tests/conftest.py:3]()

## Next Steps

- **[Installation](#2.1)**: Detailed setup for SDKs and server
- **[Quick Start Guide](#2.2)**: Step-by-step code walkthrough
- **[Core Concepts](#2.3)**: Deep dive into profiles and events
- **[Deployment](#8)**: Deploy your own Memobase instance

**Sources:** [readme.md:105-125]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [setup.py](setup.py)
- [src/server/.env.example](src/server/.env.example)
- [src/server/api/.python-version](src/server/api/.python-version)
- [src/server/api/Dockerfile](src/server/api/Dockerfile)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/example_config/ollama_embedding/config.yaml](src/server/api/example_config/ollama_embedding/config.yaml)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/memobase_server/llms/embeddings/__init__.py](src/server/api/memobase_server/llms/embeddings/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py](src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py](src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/utils.py](src/server/api/memobase_server/llms/embeddings/utils.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)
- [src/server/readme.md](src/server/readme.md)

</details>



This document provides detailed installation instructions for both Memobase client SDKs and server deployment. It covers installing the Python, JavaScript/TypeScript, and Go client libraries, as well as deploying the Memobase server using Docker.

For a quick overview of basic usage after installation, see [Quick Start Guide](#2.2). For detailed server configuration options, see [Configuration Guide](#8.2).

---

## Overview

Memobase consists of two main components that need to be installed:

| Component | Purpose | Installation Method |
|-----------|---------|---------------------|
| **Client SDKs** | Interact with Memobase API from your application | Package managers (pip, npm, go get) |
| **Server** | Backend service that processes and stores user memories | Docker / Docker Compose |

The installation workflow follows this pattern:

```mermaid
graph TB
    subgraph "Development Setup"
        PREREQ["Prerequisites<br/>Docker, API Keys"]
        SERVER["Deploy Memobase Server<br/>docker-compose up"]
        SDK["Install Client SDK<br/>pip/npm/go"]
        CONFIG["Configure Connection<br/>PROJECT_URL, API_KEY"]
        VERIFY["Verify Installation<br/>client.ping()"]
    end
    
    PREREQ --> SERVER
    SERVER --> SDK
    SDK --> CONFIG
    CONFIG --> VERIFY
```

Sources: [src/server/readme.md:17-66](), [setup.py:25-44]()

---

## Prerequisites

Before installation, ensure you have the following:

### System Requirements

| Component | Requirement | Notes |
|-----------|------------|-------|
| Docker | 20.10+ | For server deployment [src/server/readme.md:50-51]() |
| Docker Compose | 2.0+ | For orchestrated deployment [src/server/readme.md:50-51]() |
| Python | 3.12+ | For Server and Python SDK [src/server/api/.python-version:1-1]() |

### API Keys

Memobase requires external API access for LLM operations:

| Service | Required For | Configuration |
|---------|-------------|---------------|
| **LLM API** | Profile extraction, event processing | `llm_api_key` in `config.yaml` [src/server/api/config.yaml.example:1-1]() |
| **Embedding API** (optional) | Event semantic search | `embedding_api_key` in `config.yaml` [src/server/api/config.yaml.example:6-6]() |

Supported LLM providers: OpenAI, vLLM, Ollama, or any OpenAI-compatible endpoint [src/server/readme.md:31-31]().

Supported embedding providers: OpenAI, Jina AI, Ollama, LMStudio [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]().

Sources: [src/server/readme.md:29-33](), [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19](), [src/server/api/config.yaml.example:1-12]()

---

## Client SDK Installation

### Python SDK

The Python SDK is distributed as the `memobase` package on PyPI.

**Installation:**

```bash
pip install memobase
```

**Package Structure:**

The package is built using `setuptools` and requires Python >= 3.11 [setup.py:42-42](). It defines the package directory as `src/client` [setup.py:34-34]().

**Verification:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(
    project_url="http://localhost:8019",
    api_key="secret"
)

# Test connection
assert client.ping()
```

Sources: [setup.py:25-44](), [src/server/readme.md:65-65]()

### JavaScript/TypeScript SDK

The JavaScript/TypeScript SDK is available on npm and JSR (for Deno).

**Installation via npm:**

```bash
npm install @memobase/memobase
```

**Installation via Deno:**

```bash
deno add jsr:@memobase/memobase
```

Sources: [src/server/readme.md:65-65]()

### Go SDK

The Go SDK is available via Go modules.

**Installation:**

```bash
go get github.com/memodb-io/memobase/src/client/memobase-go@latest
```

Sources: [src/server/readme.md:65-65]()

---

## SDK Client Architecture

The following diagram bridges the high-level SDK interaction with the internal server controllers:

```mermaid
graph TB
    subgraph "Client SDK Layer"
        PY_CLIENT["MemoBaseClient"]
        PY_USER["User Instance"]
    end
    
    subgraph "Memobase Server (Code Entity Space)"
        subgraph "Controllers"
            USER_CTRL["memobase_server.controllers.user"]
            BLOB_CTRL["memobase_server.controllers.blob"]
            PROF_CTRL["memobase_server.controllers.profile"]
        end
        
        subgraph "Models"
            DB_USER["models.database.User"]
            DB_BLOB["models.database.GeneralBlob"]
            DB_PROF["models.database.UserProfile"]
        end
    end
    
    PY_CLIENT --> USER_CTRL
    PY_USER --> BLOB_CTRL
    
    USER_CTRL -- "create_user()" --> DB_USER
    BLOB_CTRL -- "insert_blob()" --> DB_BLOB
    PROF_CTRL -- "get_user_profiles()" --> DB_PROF
```

Sources: [src/server/api/memobase_server/controllers/user.py:9-16](), [src/server/api/tests/test_controller.py:27-48](), [src/server/api/memobase_server/models/database.py:1-20]()

---

## Server Deployment

### Docker Compose Deployment (Recommended)

Docker Compose orchestrates all required services: Memobase server, PostgreSQL (with pgvector), and Redis.

**Step 1: Prepare Configuration Files**

```bash
cd src/server
cp .env.example .env
cp ./api/config.yaml.example ./api/config.yaml
```

**Step 2: Configure Environment Variables**

Edit `.env` to set ports and credentials. Key variables include:
- `DATABASE_URL`: `postgresql://${DATABASE_USER}:${DATABASE_PASSWORD}@memobase-server-db:5432/${DATABASE_NAME}` [src/server/docker-compose.yml:41-41]()
- `REDIS_URL`: `redis://:${REDIS_PASSWORD}@memobase-server-redis:6379/0` [src/server/docker-compose.yml:42-42]()
- `API_EXPORT_PORT`: Default is `8019` [src/server/.env.example:10-10]()

**Step 3: Launch Services**

```bash
docker-compose build && docker-compose up
```

This starts three containers:
1. `memobase-server-db`: Using `pgvector/pgvector:pg17` [src/server/docker-compose.yml:4-6]()
2. `memobase-server-redis`: Using `redis:7.4` [src/server/docker-compose.yml:23-25]()
3. `memobase-server-api`: The FastAPI application [src/server/docker-compose.yml:37-39]()

Sources: [src/server/readme.md:49-63](), [src/server/docker-compose.yml:1-60](), [src/server/.env.example:1-19]()

### Standalone Docker Container

Run only the Memobase core if you have existing infrastructure:

```bash
docker run --env-file env.list \
  -v ./api/config.yaml:/app/config.yaml \
  -p 8019:8000 \
  ghcr.io/memodb-io/memobase:main
```

Sources: [src/server/readme.md:79-84]()

---

## Server Component Architecture

The following diagram maps deployment components to code entities:

```mermaid
graph TB
    subgraph "memobase-server-api (Dockerfile)"
        FASTAPI["api.py:app"]
        UV["uv sync (dependency manager)"]
        ENV["memobase_server.env.CONFIG"]
    end
    
    subgraph "memobase-server-db"
        PG["pgvector/pgvector:pg17"]
    end
    
    subgraph "memobase-server-redis"
        RD["redis:7.4"]
    end
    
    FASTAPI -- "SQLAlchemy Session" --> PG
    FASTAPI -- "Redis Queue/Cache" --> RD
    ENV -- "loads" --> CONFIG_FILE["config.yaml"]
    UV -- "installs" --> DEPS["pyproject.toml"]
```

Sources: [src/server/api/Dockerfile:1-28](), [src/server/docker-compose.yml:1-60](), [src/server/api/memobase_server/env.py:1-10]()

---

## Embedding Provider Configuration

Memobase uses a factory pattern to support various embedding providers [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]().

### Configuration in `config.yaml`

```yaml
embedding_provider: lmstudio # or openai, jina, ollama
embedding_api_key: lm_XXX
embedding_model: text-embedding-qwen3-embedding-8b
embedding_base_url: http://host.docker.internal:1234/v1
embedding_dim: 4096
```

### Provider Verification

At startup, the server performs a sanity check to ensure the embedding service is reachable and returns the expected dimensions [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]().

```python
# From memobase_server/llms/embeddings/__init__.py
async def check_embedding_sanity():
    # ...
    r = await get_embedding(DEFAULT_PROJECT_ID, ["Hello, world!"])
    # ...
    embedding_dim = d.shape[-1]
    if embedding_dim != CONFIG.embedding_dim:
        raise ValueError(f"Embedding dimension mismatch!")
```

Sources: [src/server/api/memobase_server/llms/embeddings/__init__.py:16-37](), [src/server/api/config.yaml.example:5-11](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-46]()

---

## Development Setup

For local development without full Docker orchestration:

1. **Start DB/Redis**: `sh script/up-dev.sh` [src/server/readme.md:90-90]()
2. **Install Dependencies**: Use `uv sync` in the `./api` directory [src/server/readme.md:92-92]()
3. **Run Tests**: `uv run pytest` [src/server/readme.md:93-93]()
4. **Launch Server**: `uv run -m fastapi dev --port 8019` [src/server/readme.md:94-94]()

Sources: [src/server/readme.md:88-96](), [src/server/api/Dockerfile:12-13]()

---

## Migrations

When upgrading Memobase, database schema changes are handled via `alembic` [src/server/readme.md:104-104]().

1. Configure `sqlalchemy.url` in `api/alembic.ini` [src/server/readme.md:106-106]().
2. Run migration:
   ```bash
   cd api
   alembic upgrade head
   ```

Sources: [src/server/readme.md:100-118]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/blogs/remember_forget.py](assets/blogs/remember_forget.py)
- [assets/episodic_memory.py](assets/episodic_memory.py)
- [assets/quickstart.py](assets/quickstart.py)
- [docs/experiments/900-chats/run.py](docs/experiments/900-chats/run.py)
- [docs/experiments/chat_sessions/extract.py](docs/experiments/chat_sessions/extract.py)
- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [docs/site/quickstart.mdx](docs/site/quickstart.mdx)
- [readme.md](readme.md)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)

</details>



## Purpose and Scope

This guide provides a practical walkthrough for using Memobase with your first application. It demonstrates the complete workflow from client initialization through memory retrieval and usage in prompts. This guide assumes you have already completed installation (see [Installation](#2.1)) and focuses on hands-on code examples using the Python SDK.

For detailed explanations of the underlying concepts like profiles, events, and blobs, see [Core Concepts](#2.3). For comprehensive API documentation, see [API Reference](#7).

## Quick Start Workflow

The following diagram illustrates the essential steps in a typical Memobase integration:

```mermaid
flowchart TD
    START["Start"]
    INIT["Initialize MemoBaseClient"]
    CREATE_USER["Create or Get User"]
    INSERT["Insert ChatBlob"]
    CHECK_BUFFER{"Buffer Full?"}
    FLUSH["Call user.flush()"]
    GET_CONTEXT["Get user.context()"]
    USE_PROMPT["Use context in LLM prompt"]
    END["End"]
    
    START --> INIT
    INIT --> CREATE_USER
    CREATE_USER --> INSERT
    INSERT --> CHECK_BUFFER
    CHECK_BUFFER -->|"No"| INSERT
    CHECK_BUFFER -->|"Yes or Manual"| FLUSH
    FLUSH --> GET_CONTEXT
    GET_CONTEXT --> USE_PROMPT
    USE_PROMPT --> END
```

Sources: [readme.md:169-175](), [docs/site/quickstart.mdx:5-17]()

## Prerequisites

Before proceeding, ensure you have:

| Requirement | Description |
|------------|-------------|
| **Memobase Server** | Either a local instance or cloud deployment |
| **Project URL** | Server endpoint (e.g., `http://localhost:8019` or `https://api.memobase.dev`) |
| **API Key** | Project token (local default: `secret`, cloud: `sk-proj-*`) |
| **SDK Installed** | Python: `pip install memobase` |

Sources: [readme.md:145-148](), [docs/site/quickstart.mdx:22-49]()

## Initialize the Client

### Code Entity Mapping

```mermaid
graph LR
    APP["Your Application"]
    CLIENT["MemoBaseClient"]
    API["FastAPI /api/v1"]
    
    APP -->|"instantiate"| CLIENT
    CLIENT -->|"HTTP requests"| API
    
    CLIENT -->|"properties"| PROJECT_URL["project_url"]
    CLIENT -->|"properties"| API_KEY["api_key"]
    CLIENT -->|"properties"| BASE_URL["base_url"]
    CLIENT -->|"methods"| PING["ping()"]
    CLIENT -->|"methods"| GET_USER["get_user()"]
    CLIENT -->|"methods"| ADD_USER["add_user()"]
```

Sources: [src/client/memobase/core/entry.py:29-53]()

### Basic Client Initialization

The `MemoBaseClient` class is the primary interface for interacting with Memobase. Initialize it with your project credentials:

```python
from memobase import MemoBaseClient

client = MemoBaseClient(
    project_url="http://localhost:8019",  # or cloud URL
    api_key="secret"  # or your project token
)

# Verify connection
assert client.ping()
```

The client automatically:
- Constructs the full API base URL by appending `/api/v1` to `project_url` [src/client/memobase/core/entry.py:40-40]()
- Sets up authentication headers with the Bearer token [src/client/memobase/core/entry.py:44-46]()
- Creates an `httpx.Client` with 60-second timeout [src/client/memobase/core/entry.py:42-48]()

Sources: [src/client/memobase/core/entry.py:35-48](), [src/client/memobase/core/entry.py:54-63]()

### Environment Variables

Alternatively, set the API key via environment variable:

```python
import os
os.environ["MEMOBASE_API_KEY"] = "your_api_key"

client = MemoBaseClient(project_url="http://localhost:8019")
```

Sources: [src/client/memobase/core/entry.py:36-39]()

## User Management

### User Object Structure

```mermaid
graph TB
    CLIENT["MemoBaseClient"]
    USER["User"]
    
    CLIENT -->|"add_user(data, id)"| USER_ID["user_id: str"]
    CLIENT -->|"get_user(user_id)"| USER
    CLIENT -->|"update_user(user_id, data)"| USER_ID
    CLIENT -->|"delete_user(user_id)"| SUCCESS["bool"]
    
    USER -->|"properties"| USER_ID2["user_id"]
    USER -->|"properties"| FIELDS["fields: dict"]
    USER -->|"properties"| PROJECT_CLIENT["project_client"]
    
    USER -->|"methods"| INSERT["insert(blob)"]
    USER -->|"methods"| FLUSH["flush(sync)"]
    USER -->|"methods"| PROFILE["profile()"]
    USER -->|"methods"| CONTEXT["context()"]
    USER -->|"methods"| EVENT["event()"]
```

Sources: [src/client/memobase/core/entry.py:130-135]()

### Create a User

Users in Memobase are identified by UUIDs and can store arbitrary metadata in the `data` field:

```python
# Create user with metadata
uid = client.add_user({"name": "Alice", "age": 28})
print(uid)  # e.g., "550e8400-e29b-41d4-a716-446655440000"

# Create user with specific UUID
from memobase.utils import string_to_uuid
custom_uid = string_to_uuid("alice@example.com")
uid = client.add_user({"name": "Alice"}, id=custom_uid)
```

The `add_user` method sends a POST request to `/api/v1/users` and returns the created user's UUID. [src/client/memobase/core/entry.py:81-83]()

Sources: [src/client/memobase/core/entry.py:81-83](), [docs/site/quickstart.mdx:146-171]()

### Get or Create User

For idempotent user creation, use `get_or_create_user`:

```python
user = client.get_or_create_user(uid)
print(user.fields)  # {"name": "Alice", "age": 28}
```

This method attempts to fetch the user and creates it if not found, useful for handling external user IDs. [src/client/memobase/core/entry.py:99-104]()

Sources: [src/client/memobase/core/entry.py:99-104]()

### Update User Metadata

```python
client.update_user(uid, {"age": 29, "city": "San Francisco"})
```

Sources: [src/client/memobase/core/entry.py:85-87]()

## Insert Data

### Blob Types and Structure

```mermaid
graph TB
    BLOB["Blob (Abstract)"]
    CHAT["ChatBlob"]
    SUMMARY["SummaryBlob"]
    DOC["DocBlob"]
    
    BLOB -->|"subclass"| CHAT
    BLOB -->|"subclass"| SUMMARY
    BLOB -->|"subclass"| DOC
    
    CHAT -->|"field"| MESSAGES["messages: list[OpenAICompatibleMessage]"]
    SUMMARY -->|"field"| SUMMARY_TEXT["summary: str"]
    DOC -->|"field"| CONTENT["content: str"]
    
    MESSAGES -->|"structure"| MSG_ROLE["role: user|assistant|system"]
    MESSAGES -->|"structure"| MSG_CONTENT["content: str"]
```

Sources: [src/client/memobase/core/blob.py:1-200]()

### Insert Chat Messages

The `ChatBlob` type is the most common data format, representing conversational exchanges:

```python
from memobase import ChatBlob

user = client.get_user(uid)

blob = ChatBlob(messages=[
    {
        "role": "user",
        "content": "Hi, I'm Alice and I love hiking"
    },
    {
        "role": "assistant",
        "content": "Nice to meet you Alice! Hiking is a great activity."
    }
])

blob_id = user.insert(blob)
print(blob_id)  # UUID of the inserted blob
```

The `insert` method:
- Serializes the blob using `blob_data.to_request()` [src/client/memobase/core/entry.py:140-140]()
- Sends POST to `/api/v1/blobs/insert/{user_id}` [src/client/memobase/core/entry.py:138-139]()
- Returns the blob UUID [src/client/memobase/core/entry.py:143-143]()
- By default, processes asynchronously (`sync=False`) [src/client/memobase/core/entry.py:136-136]()

Sources: [src/client/memobase/core/entry.py:136-143](), [docs/site/quickstart.mdx:233-276]()

### Synchronous vs Asynchronous Insert

```python
# Asynchronous (default) - returns immediately
blob_id = user.insert(blob, sync=False)

# Synchronous - waits for processing to complete
blob_id = user.insert(blob, sync=True)
```

The `wait_process` query parameter controls whether the API blocks until the blob is processed. [src/client/memobase/core/entry.py:139-139]()

Sources: [src/client/memobase/core/entry.py:136-143]()

### Retrieve Inserted Blobs

```python
# Get specific blob
blob = user.get(blob_id)
print(blob.messages)

# Get all blobs of a type
from memobase.core.blob import BlobType
blob_ids = user.get_all(BlobType.chat, page=0, page_size=10)
print(f"Found {len(blob_ids)} chat blobs")
```

Sources: [src/client/memobase/core/entry.py:145-158]()

## Buffer System and Flush

### Buffer Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant User as "User Object"
    participant Buffer as "BufferZone Table"
    participant Processor as "Chat Processor"
    participant DB as "Database"
    
    App->>User: insert(ChatBlob)
    User->>Buffer: Store blob
    Note over Buffer: Status: idle
    
    alt Buffer Full or Manual Flush
        App->>User: flush(sync=True)
        User->>Processor: Trigger processing
        Processor->>Buffer: Get pending blobs
        Note over Buffer: Status: processing
        Processor->>Processor: Extract profiles
        Processor->>Processor: Extract events
        Processor->>DB: Save UserProfile
        Processor->>DB: Save UserEvent
        Note over Buffer: Status: done
        Processor-->>User: Processing complete
    end
```

Sources: [readme.md:149-152](), [src/client/memobase/core/entry.py:165-171]()

### Understanding the Buffer

Memobase uses a buffer system to optimize LLM processing costs:

- Inserted blobs accumulate in a buffer for each user [readme.md:151-151]()
- Processing is triggered when:
  - Buffer reaches capacity or manual `flush()` is called [src/client/memobase/core/entry.py:165-171]()
- Batch processing reduces LLM API calls and token costs by approximately 40-50% [readme.md:99-99]()

Sources: [readme.md:99-152]()

### Manual Flush

Call `flush()` to trigger immediate processing:

```python
# Asynchronous flush - returns immediately
user.flush()

# Synchronous flush - waits for completion
user.flush(sync=True)
```

Common pattern: flush after a conversation session ends:

```python
# User conversation loop
for message in conversation:
    user.insert(ChatBlob(messages=[message]))

# Session ends, process accumulated data
user.flush(sync=True)
```

Sources: [src/client/memobase/core/entry.py:165-171](), [assets/quickstart.py:38-38]()

### Check Buffer Status

```python
from memobase.core.blob import BlobType

# Get blob IDs in buffer by status
idle_blobs = user.buffer(BlobType.chat, status="idle")
processing_blobs = user.buffer(BlobType.chat, status="processing")
done_blobs = user.buffer(BlobType.chat, status="done")

print(f"Pending: {len(idle_blobs)}, Processing: {len(processing_blobs)}")
```

Sources: [src/client/memobase/core/entry.py:185-195]()

## Retrieve User Memories

### Memory Retrieval Architecture

```mermaid
graph TB
    subgraph "User Methods"
        PROFILE_METHOD["user.profile()"]
        EVENT_METHOD["user.event()"]
        CONTEXT_METHOD["user.context()"]
    end
    
    subgraph "API Endpoints"
        PROFILE_API["/users/profile/{user_id}"]
        EVENT_API["/users/event/{user_id}"]
        CONTEXT_API["/users/context/{user_id}"]
    end
    
    subgraph "Database"
        PROFILE_TABLE["UserProfile Table"]
        EVENT_TABLE["UserEvent Table"]
        CACHE["Redis Cache"]
    end
    
    PROFILE_METHOD -->|"GET"| PROFILE_API
    EVENT_METHOD -->|"GET"| EVENT_API
    CONTEXT_METHOD -->|"GET"| CONTEXT_API
    
    PROFILE_API --> CACHE
    CACHE --> PROFILE_TABLE
    EVENT_API --> EVENT_TABLE
    CONTEXT_API --> PROFILE_TABLE
    CONTEXT_API --> EVENT_TABLE
```

Sources: [src/client/memobase/core/entry.py:197-411]()

### Get User Profile

The `profile()` method retrieves structured user information extracted from conversations:

```python
profiles = user.profile()

for p in profiles:
    print(f"{p.topic}:{p.sub_topic} - {p.content}")
    print(f"Created: {p.created_at}, Updated: {p.updated_at}")

# Example output:
# basic_info:name - Alice
# basic_info:age - 28
# interest:hobbies - hiking
```

The profile is organized hierarchically with `topic` and `sub_topic` attributes. [src/client/memobase/core/user.py:12-14]()

Sources: [src/client/memobase/core/entry.py:197-233](), [src/client/memobase/core/user.py:8-36]()

### Profile Filtering Options

```python
profiles = user.profile(
    max_token_size=500,              # Limit total token count
    prefer_topics=["basic_info"],    # Prioritize these topics
    only_topics=["interest", "work"], # Include only these topics
    max_subtopic_size=100,           # Limit tokens per subtopic
    topic_limits={"basic_info": 200} # Per-topic token limits
)
```

These parameters control which profiles are returned and how much detail to include. [src/client/memobase/core/entry.py:199-204]()

Sources: [src/client/memobase/core/entry.py:197-233]()

### Get User Events

The `event()` method retrieves temporal memories:

```python
events = user.event(topk=10)

for e in events:
    print(f"Event ID: {e.id}")
    print(f"Tip: {e.event_data.event_tip}")
    print(f"Tags: {e.event_data.event_tags}")
    print(f"Created: {e.created_at}")
```

Events represent specific interactions or occurrences in the user's timeline. [src/client/memobase/core/user.py:62-72]()

Sources: [src/client/memobase/core/entry.py:257-268](), [src/client/memobase/core/user.py:62-72]()

### Search Events Semantically

```python
# Search by semantic similarity
relevant_events = user.search_event(
    query="discussions about outdoor activities",
    topk=5,
    similarity_threshold=0.2,
    time_range_in_days=180
)

for e in relevant_events:
    print(f"Similarity: {e.similarity}")
    print(f"Event: {e.event_data.event_tip}")
```

Sources: [src/client/memobase/core/entry.py:284-297]()

### Search Events by Tags

```python
# Search by configured tags
events = user.search_event_by_tags(
    tags=["emotion", "romance"],
    tag_values={"emotion": "happy"}
)
```

Event tags must be configured in the server's `config.yaml` file. [src/client/memobase/core/entry.py:314-353]()

Sources: [src/client/memobase/core/entry.py:314-353]()

## Get Context for Prompts

### Context API Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant User as "User Object"
    participant Context_API as "/users/context API"
    participant Profile_Ctrl as "Profile Controller"
    participant Event_Ctrl as "Event Controller"
    
    App->>User: context(max_token_size=1000)
    User->>Context_API: GET with params
    Context_API->>Profile_Ctrl: Retrieve filtered profiles
    Context_API->>Event_Ctrl: Search relevant events
    Context_API->>Context_API: Combine into template
    Context_API-->>User: Formatted context string
    User-->>App: Return context
    App->>App: Insert into system prompt
```

Sources: [src/client/memobase/core/entry.py:355-411]()

### Basic Context Retrieval

The `context()` method returns a formatted string containing both profiles and events, ready to insert into LLM prompts:

```python
context = user.context(max_token_size=1000)
print(context)
```

The method constructs a query string with parameters like `max_token_size` and `prefer_topics` to fetch the optimized context. [src/client/memobase/core/entry.py:355-411]()

Sources: [src/client/memobase/core/entry.py:355-411](), [assets/quickstart.py:53-61]()

### Context Parameters

The `context()` method supports extensive configuration:

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_token_size` | int | Total token budget for context |
| `prefer_topics` | list[str] | Topics to prioritize |
| `only_topics` | list[str] | Include only these topics |
| `profile_event_ratio` | float | Ratio of tokens for profiles vs events |
| `require_event_summary` | bool | Include event summaries |
| `chats` | list | Current conversation for relevance |
| `event_similarity_threshold` | float | Minimum similarity for event inclusion |
| `time_range_in_days` | int | Time window for events |
| `customize_context_prompt` | str | Custom template for output |

Sources: [src/client/memobase/core/entry.py:355-411]()

### Custom Context Template

```python
custom_template = """
USER PROFILE:
{profile_section}

RECENT HISTORY:
{event_section}
"""

context = user.context(
    max_token_size=800,
    customize_context_prompt=custom_template
)
```

The template uses `{profile_section}` and `{event_section}` placeholders that are replaced with the actual content. [src/client/memobase/core/entry.py:400-402]()

Sources: [src/client/memobase/core/entry.py:400-402]()

## Integration with LLM Applications

### Complete Integration Example

```python
from memobase import MemoBaseClient, ChatBlob
from openai import OpenAI

# Initialize clients
memobase = MemoBaseClient(
    project_url="http://localhost:8019",
    api_key="secret"
)
openai_client = OpenAI(api_key="your-openai-key")

# Get or create user
user = memobase.get_or_create_user("user-123")

# Store conversation
conversation_messages = [
    {"role": "user", "content": "I'm planning a hiking trip next month"},
    {"role": "assistant", "content": "That sounds exciting! Where are you thinking of going?"}
]

user.insert(ChatBlob(messages=conversation_messages))

# Get personalized context
context = user.context(max_token_size=500)

# Create prompt with memory
system_prompt = f"""You are a helpful assistant.

{context}

Respond naturally and use relevant memories when appropriate."""

# Call LLM with context
response = openai_client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "What should I prepare?"}
    ]
)

print(response.choices[0].message.content)
```

Sources: [assets/quickstart.py:1-62](), [docs/experiments/900-chats/run.py:37-65]()

### Async Client Usage

For async applications, use `AsyncMemoBaseClient`:

```python
from memobase import AsyncMemoBaseClient

async def process_user_message(user_id: str, message: str):
    client = AsyncMemoBaseClient(
        project_url="http://localhost:8019",
        api_key="secret"
    )
    
    user = await client.get_user(user_id)
    await user.insert(ChatBlob(messages=[
        {"role": "user", "content": message}
    ]))
    
    context = await user.context(max_token_size=500)
    await client.close()
    
    return context
```

The async client provides identical methods with `await` support. [src/client/memobase/core/async_entry.py:29-140]()

Sources: [src/client/memobase/core/async_entry.py:28-140]()

## Testing Your Integration

### Verify Basic Workflow

```python
from memobase import MemoBaseClient, ChatBlob

client = MemoBaseClient(project_url="http://localhost:8019", api_key="secret")

# Test connection
assert client.ping(), "Server not reachable"

# Test user operations
uid = client.add_user({"test": "user"})
user = client.get_user(uid)
assert user.user_id == uid

# Test data insertion
blob_id = user.insert(ChatBlob(messages=[
    {"role": "user", "content": "Test message"}
]))
assert blob_id is not None

# Test flush
user.flush(sync=True)

# Test profile retrieval
profiles = user.profile()
print(f"Profiles: {len(profiles)}")

# Test context
context = user.context(max_token_size=500)
print(f"Context length: {len(context)}")

# Cleanup
client.delete_user(uid)
```

Sources: [src/client/tests/test_user.py:12-33](), [src/client/tests/conftest.py:6-14]()

## Common Patterns

### Pattern: Session-Based Processing

```python
# Start of conversation session
user = client.get_user(user_id)

# During conversation, accumulate messages
for msg in conversation_turns:
    user.insert(ChatBlob(messages=[msg]))

# End of session, process accumulated data
user.flush(sync=True)
```

### Pattern: Real-Time Context

```python
# Get context before each LLM call
current_chat = [{"role": "user", "content": user_message}]

context = user.context(
    max_token_size=800,
    chats=current_chat  # Use current conversation for relevance
)
```

Sources: [src/client/memobase/core/entry.py:136-171](), [src/client/memobase/core/entry.py:355-411]()

## Next Steps

After completing this quick start:

- **Configure Profiles**: Learn how to customize profile extraction at [Profile Management](#3.6)
- **Work with Events**: Explore event tagging and search capabilities at [Event Management](#3.7)
- **Deploy to Production**: See deployment options at [Deployment](#8)
- **Explore Advanced Features**: Check the [API Reference](#7) for all available methods

Sources: [readme.md:105-125]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/DOC.md](docs/site/DOC.md)
- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event.mdx](docs/site/features/event/event.mdx)
- [docs/site/features/event/event_summary.mdx](docs/site/features/event/event_summary.mdx)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/features/profile/profile.mdx](docs/site/features/profile/profile.mdx)
- [docs/site/features/profile/profile_desc.mdx](docs/site/features/profile/profile_desc.mdx)
- [docs/site/flat_docs.py](docs/site/flat_docs.py)
- [docs/site/openapi.json](docs/site/openapi.json)
- [docs/site/quickstart.mdx](docs/site/quickstart.mdx)
- [docs/site/references/cloud_config.mdx](docs/site/references/cloud_config.mdx)
- [docs/site/references/local_config.mdx](docs/site/references/local_config.mdx)
- [readme.md](readme.md)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)

</details>



This page explains the fundamental concepts and data structures that form the foundation of Memobase. Understanding these concepts is essential for effectively integrating Memobase into your application.

For installation instructions, see [Installation](#2.1). For hands-on examples, see [Quick Start Guide](#2.2). For detailed implementation of these concepts, see [Server Architecture](#3) and [Data Models](#5).

---

## Overview

Memobase operates on a simple principle: **data flows in as blobs, gets processed through a buffer, and emerges as structured memory (profiles and events)**. The system maintains two primary types of memory for each user:

1. **Profile Memory** - Structured, hierarchical facts about the user. [docs/site/features/profile/profile.mdx:1-15]()
2. **Event Memory** - Temporal records of what has happened. [docs/site/features/event/event.mdx:1-6]()

These memories can then be retrieved and combined into **context** that you inject into your LLM prompts. [docs/site/api-reference/prompt/get_context.mdx:1-10]()

---

## Users

A **User** is the fundamental entity in Memobase. Each user has a unique identifier (UUID) and optional metadata stored as JSON in the `data` field. [docs/site/quickstart.mdx:141-171]()

### User Data Model

The following diagram bridges the high-level concept of a User to the internal system entities.

**User to Code Entity Mapping**
```mermaid
graph TB
    User["User Entity<br/>(Logical)"]
    
    subgraph "Code Entity Space (SQLAlchemy Models)"
        UserModel["User Model<br/>(id, project_id, data)"]
        UserProfile["UserProfile Model<br/>(topic, sub_topic, content)"]
        UserEvent["UserEvent Model<br/>(event_data, embedding)"]
        GeneralBlob["GeneralBlob Model<br/>(blob_type, blob_data)"]
        BufferZone["BufferZone Model<br/>(status, token_size)"]
    end
    
    User -->|"identifies"| UserModel
    UserModel -->|"has many"| UserProfile
    UserModel -->|"has many"| UserEvent
    UserModel -->|"has many"| GeneralBlob
    UserModel -->|"has many"| BufferZone
```

**User Lifecycle Operations:**

| Operation | API Endpoint | SDK Method (Python) |
|-----------|--------------|---------------------|
| Create | `POST /api/v1/users` | `client.add_user(data)` |
| Read | `GET /api/v1/users/{user_id}` | `client.get_user(uid)` |
| Update | `PUT /api/v1/users/{user_id}` | `client.update_user(uid, data)` |
| Delete | `DELETE /api/v1/users/{user_id}` | `client.delete_user(uid)` |

All user records use composite primary keys `(id, project_id)` for multi-tenant isolation. [docs/site/openapi.json:1200-1250]()

**Sources:** [docs/site/quickstart.mdx:141-225](), [docs/site/openapi.json:1150-1350]()

---

## Blobs: Data Ingestion Format

**Blobs** are the primary way to insert data into Memobase. A blob represents a unit of user interaction or information that will be processed to extract memories. [docs/site/DOC.md:30-39]()

### Blob Types

Memobase supports multiple types of blobs:

```mermaid
graph TB
    Blob["Blob (Abstract)"]
    ChatBlob["ChatBlob"]
    SummaryBlob["SummaryBlob"]
    DocBlob["DocBlob (WIP)"]
    
    Blob --> ChatBlob
    Blob --> SummaryBlob
    Blob --> DocBlob
    
    ChatBlob --> Messages["messages: list[Message]<br/>role + content"]
    SummaryBlob --> Summary["summary: str<br/>Pre-summarized text"]
    DocBlob --> Document["document: str<br/>Raw document content"]
```

#### ChatBlob

The most common blob type, representing a conversation between user and assistant. Messages follow OpenAI's format with optional `alias` and `created_at` fields. [docs/site/DOC.md:47-96]()

**Structure:**
```json
{
  "role": "user" | "assistant",
  "content": "string",
  "alias": "string, optional",
  "created_at": "string, optional"
}
```

#### SummaryBlob

A pre-summarized text block about the user. Useful when you've already processed user information elsewhere and want to import it. [docs/site/DOC.md:121-125]()

**Sources:** [docs/site/DOC.md:30-96](), [docs/site/quickstart.mdx:228-276]()

### Blob Lifecycle and Processing

```mermaid
sequenceDiagram
    participant Client
    participant InsertAPI["POST /blobs/insert/{user_id}"]
    participant GenBlob["GeneralBlob table"]
    participant BufferZone["BufferZone table"]
    participant BgWorker["flush_buffer_by_ids_in_background()"]
    
    Client->>InsertAPI: blob_type + blob_data
    InsertAPI->>GenBlob: Store blob
    InsertAPI->>BufferZone: Create buffer record (status=idle)
    
    Note over InsertAPI: Check if buffer full (>1024 tokens)
    
    alt Buffer full
        InsertAPI->>BgWorker: Trigger background flush
    end
    
    InsertAPI-->>Client: blob_id (immediate return)
    
    BgWorker->>GenBlob: Retrieve and process blobs
    BgWorker->>BufferZone: Update status to 'done'
    
    Note over GenBlob: Blob deleted unless persistent_chat_blobs=true
```

By default, raw blobs are deleted after processing to minimize storage costs. Set `persistent_chat_blobs: true` in configuration to retain them. [docs/site/references/local_config.mdx:53-54]()

**Sources:** [docs/site/DOC.md:250-252](), [docs/site/references/local_config.mdx:53-57]()

---

## Profile Memory: Structured User Identity

**Profiles** are structured facts about a user, organized in a hierarchy: **Topic -> Subtopic -> Content**. [docs/site/references/local_config.mdx:84-105]()

### Profile Evolution Pipeline

Profiles evolve through a pipeline that extracts, merges, and organizes information. Starting from version `0.0.40`, Memobase uses a fixed 3-call LLM process to reduce costs by 40-50%. [readme.md:98-100]()

```mermaid
graph TB
    Input["Buffered Blobs"]
    
    subgraph "LLM Processing Pipeline"
        Summary["Generate Interaction Summary"]
        Extract["Extract Structured Facts"]
        Merge["YOLO Merge with Existing Profiles"]
    end
    
    DB["PostgreSQL Storage"]
    
    Input --> Summary
    Summary --> Extract
    Extract --> Merge
    Merge --> DB
```

### Profile Configuration

You can define exactly what information to capture via `additional_user_profiles` or `overwrite_user_profiles` in `config.yaml`. [docs/site/references/local_config.mdx:84-105]()

```yaml
additional_user_profiles:
  - topic: "gaming"
    sub_topics:
      - "Soul-Like"
      - "RPG"
```

**Sources:** [readme.md:141-144](), [docs/site/references/local_config.mdx:84-105]()

---

## Event Memory: Temporal Timeline

**Events** capture what has happened in a user's life over time. Unlike profiles (current state), events represent discrete occurrences with timestamps. [docs/site/features/event/event.mdx:1-6]()

### Event Structure and Tags

Each event contains a summary (`event_tip`), a list of `event_tags`, and the `profile_delta` (what changed in the profile). [docs/site/features/event/event.mdx:25-35]()

**Event Tags** are used for semantic categorization (e.g., `emotion`, `romance`). These are configurable in `config.yaml`. [docs/site/features/event/event_tag.mdx:11-24]()

### Event Search

Memobase supports semantic search on events and fine-grained "Event Gists" (fractions of an event) to improve retrieval accuracy. [readme.md:100-101]()

**Event Search APIs:**

| Endpoint | Purpose |
|----------|---------|
| `GET /users/event/{user_id}` | Get recent events chronologically. [docs/site/DOC.md:127-135]() |
| `GET /users/event/search/{user_id}` | Semantic search using embeddings. [docs/site/DOC.md:157-162]() |
| `GET /users/event_gist/search/{user_id}` | Detailed search on event fractions. [docs/site/DOC.md:138-154]() |
| `GET /users/event_tags/search/{user_id}` | Search events by specific tags. [docs/site/DOC.md:192-194]() |

**Sources:** [docs/site/features/event/event.mdx:1-35](), [docs/site/features/event/event_tag.mdx:1-24](), [docs/site/DOC.md:127-175]()

---

## Buffer System: Batch Processing

The **Buffer System** accumulates data and processes it in batches to reduce LLM costs and overhead. [readme.md:149-152]()

### Buffer Configuration

Key parameters in `config.yaml` control the buffer behavior: [docs/site/references/local_config.mdx:54-57]()

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_chat_blob_buffer_token_size` | 1024 | Token threshold to trigger auto-flush. |
| `buffer_flush_interval` | 3600 | Max time (seconds) to wait before flushing. |

**Sources:** [readme.md:149-152](), [docs/site/references/local_config.mdx:54-57](), [docs/site/DOC.md:99-115]()

---

## Context Generation: Memory Retrieval

**Context** is the final output that combines profiles and events into a format ready for injection into LLM prompts. [docs/site/DOC.md:160-163]()

### Retrieval Logic

The context generation process uses token budgeting to balance profiles and events. [readme.md:101-102]()

```mermaid
graph TB
    Query["Context Request<br/>(search_query, max_token_size)"]
    
    subgraph "Retrieval Engine"
        Profiles["Fetch & Truncate Profiles"]
        Events["Semantic Search Events"]
    end
    
    Format["Format via Template"]
    Output["LLM-Ready Context"]
    
    Query --> Profiles
    Query --> Events
    Profiles --> Format
    Events --> Format
    Format --> Output
```

**Key API:** `GET /api/v1/prompt/context/{user_id}`. You can pass a custom prompt template to pack memories directly into your desired format. [readme.md:101-102]()

**Sources:** [readme.md:101-102](), [docs/site/DOC.md:159-163](), [docs/site/openapi.json:1500-1550]()

---

## Configuration Overview

Core concepts are controlled through `config.yaml` or environment variables (prefix: `MEMOBASE_`). [docs/site/references/local_config.mdx:115-118]()

### LLM and Embedding Providers
Memobase supports various providers for LLM (OpenAI, Doubao) and Embeddings (OpenAI, Jina, Ollama, LM Studio). [docs/site/references/local_config.mdx:64-83]()

**Sources:** [docs/site/references/local_config.mdx:1-138]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document provides an overview of the Memobase server architecture, including the FastAPI application structure, request processing flow, and core subsystem components. It describes how the server components interact and the role of each major architectural element.

For detailed information about specific subsystems, see:
- [FastAPI Application and Routes](#3.1) — Document the FastAPI app structure, all API endpoints, middleware, and request/response flow
- [Configuration System](#3.2) — Explain the config.yaml structure, environment variables, and configuration loading
- [Buffer System and Async Processing](#3.3) — Detail the buffering mechanism, Redis queue system, and background worker architecture
- [Memory Processing Pipeline](#3.4) — Explain the blob-to-profile-to-event processing flow with all LLM stages
- [LLM Integration](#3.5) — Document LLM provider abstraction, llm_complete function, billing, and telemetry
- [Profile Management](#3.6) — Explain profile structure (topic/subtopic), caching, truncation, and CRUD operations
- [Event Management](#3.7) — Document event storage, tagging, semantic search, and gist generation
- [Context Generation](#3.8) — Explain how user context is assembled from profiles and events with token budgeting
- [Database and Storage](#3.9) — Document database schema, models, pgvector integration, and Redis usage
- [Authentication and Middleware](#3.10) — Explain authentication, CORS, telemetry middleware, and request validation
- [Embedding Service Integration](#3.11) — Document embedding providers (OpenAI, Jina, Ollama, LM Studio) and vector storage

---

## High-Level Architecture

The server follows a layered architecture with clear separation between API, controller, and storage layers. The system is built on FastAPI and uses PostgreSQL with `pgvector` for storage and Redis for caching and async task queuing.

**System Layers Diagram**

```mermaid
graph TB
    subgraph "API Layer"
        FastAPIApp["FastAPI Application<br/>(api.py)"]
        Router["APIRouter<br/>(/api/v1)"]
        Middleware["Middleware Stack"]
    end
    
    subgraph "Middleware Stack"
        AuthMiddleware["AuthMiddleware"]
        GlobalWrapper["global_wrapper_middleware"]
        CORS["CORSMiddleware"]
        Telemetry["FastAPIInstrumentor"]
    end
    
    subgraph "Controller Layer"
        BlobCtrl["blob controller<br/>(api_layer.blob)"]
        BufferCtrl["buffer controller<br/>(api_layer.buffer)"]
        ProfileCtrl["profile controller<br/>(api_layer.profile)"]
        EventCtrl["event controller<br/>(api_layer.event)"]
        ModalCtrl["modal.chat.process_blobs"]
    end
    
    subgraph "Processing Layer"
        BufferMgmt["Buffer Management<br/>(controllers/buffer.py)"]
        BgWorker["Background Worker<br/>(controllers/buffer_background.py)"]
        ChatPipeline["Chat Processing Pipeline<br/>(controllers/modal/chat/__init__.py)"]
    end
    
    subgraph "LLM Integration"
        LLMComplete["llm_complete<br/>(llms/__init__.py)"]
        Factories["FACTORIES dict<br/>openai, doubao_cache"]
    end
    
    subgraph "Storage Layer"
        DBSession["Session<br/>(connectors.py)"]
        RedisClient["get_redis_client<br/>(connectors.py)"]
        Models["SQLAlchemy Models<br/>(models.database)"]
    end
    
    subgraph "External Dependencies"
        Postgres["PostgreSQL<br/>DB_ENGINE"]
        Redis["Redis<br/>REDIS_POOL"]
        LLMAPIs["LLM APIs<br/>(OpenAI, Doubao)"]
        EmbedAPIs["Embedding APIs"]
    end
    
    FastAPIApp --> Router
    FastAPIApp --> Middleware
    Router --> BlobCtrl
    Router --> BufferCtrl
    Router --> ProfileCtrl
    Router --> EventCtrl
    
    BlobCtrl --> BufferMgmt
    BufferCtrl --> BufferMgmt
    BufferMgmt --> BgWorker
    BgWorker --> ChatPipeline
    ChatPipeline --> ModalCtrl
    
    ProfileCtrl --> Models
    EventCtrl --> Models
    ModalCtrl --> LLMComplete
    LLMComplete --> Factories
    
    Models --> DBSession
    ProfileCtrl --> RedisClient
    BufferMgmt --> RedisClient
    
    DBSession --> Postgres
    RedisClient --> Redis
    Factories --> LLMAPIs
    Factories --> EmbedAPIs
```

**Sources:** [src/server/api/api.py:31-250](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-118](), [src/server/api/memobase_server/models/database.py:1-42]()

---

## FastAPI Application Initialization

The server initializes through a lifecycle management pattern using FastAPI's lifespan context manager. The initialization sequence ensures all dependencies are available before accepting requests.

**Initialization Sequence**

```mermaid
graph TB
    Start["Application Start"]
    Lifespan["@asynccontextmanager<br/>lifespan(app)"]
    InitRedis["init_redis_pool()"]
    CheckEmbed["check_embedding_sanity()"]
    CheckLLM["llm_sanity_check()"]
    LogStart["LOG.info('Start Memobase...')"]
    Yield["yield"]
    Shutdown["await close_connection()"]
    
    Start --> Lifespan
    Lifespan --> InitRedis
    InitRedis --> CheckEmbed
    CheckEmbed --> CheckLLM
    CheckLLM --> LogStart
    LogStart --> Yield
    Yield --> Shutdown
    
    subgraph "App Configuration"
        LoadConfig["Config.load_config()"]
        EnvVars["Environment Variables"]
        ConfigYAML["config.yaml"]
    end
    
    LoadConfig --> ConfigYAML
    LoadConfig --> EnvVars
```

**Sources:** [src/server/api/api.py:21-33](), [src/server/api/memobase_server/env.py:175-191](), [src/server/api/memobase_server/api_layer/chore.py:1-20]()

### Application Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `FastAPI()` | [src/server/api/api.py:31]() | Main application instance with lifespan management |
| `APIRouter(prefix="/api/v1")` | [src/server/api/api.py:88]() | API route namespace |
| `lifespan` | [src/server/api/api.py:21-29]() | Async context manager for startup/shutdown logic |
| `CONFIG` | [src/server/api/memobase_server/env.py:175]() | Global configuration singleton loaded via `Config.load_config()` |
| `NO_AUTH` | [src/server/api/api.py:51]() | Set of routes that bypass authentication |

**Sources:** [src/server/api/api.py:21-88](), [src/server/api/memobase_server/env.py:175-191]()

---

## Request Processing Flow

Each API request flows through multiple layers before reaching storage. The system uses a `Promise` pattern for async error handling and result propagation.

**API Request Flow Diagram**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "APIRouter"
    participant Ctrl as "Controller<br/>(api_layer.blob)"
    participant Buffer as "buffer.insert_blob_to_buffer"
    participant Detect as "buffer.detect_buffer_full_or_not"
    participant BgWorker as "Background Task"
    
    Client->>Router: POST /blobs/insert/{user_id}
    Router->>Ctrl: insert_blob()
    Ctrl->>Buffer: insert_blob_to_buffer()
    Buffer-->>Ctrl: Promise.resolve(IdData)
    
    Ctrl->>Detect: detect_buffer_full_or_not()
    
    alt Buffer Full
        Detect->>BgWorker: asyncio.create_task(flush_buffer_by_ids_in_background)
    end
    
    Ctrl-->>Router: BaseResponse(errno=0)
    Router-->>Client: JSON Response
```

**Sources:** [src/server/api/api.py:170-173](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-40](), [src/server/api/memobase_server/models/response.py:251-255]()

### Promise Pattern

Controllers use the `Promise` class defined in `models/utils.py` for consistent error handling. All controller functions return `Promise[T]` which can be checked with `.ok()` and unwrapped with `.data()`. Failed promises contain an error code from the `CODE` IntEnum.

**Sources:** [src/server/api/memobase_server/models/utils.py:1-50](), [src/server/api/memobase_server/models/response.py:12-32]()

---

## Memory Processing Pipeline

The core logic of Memobase lies in the transformation of raw data (blobs) into structured memory (profiles and events). This pipeline is orchestrated by `process_blobs`.

**Pipeline Orchestration Diagram**

```mermaid
graph TB
    Start["process_blobs()"]
    Truncate["truncate_chat_blobs()"]
    Summary["entry_chat_summary()"]
    
    subgraph "Parallel Processing"
        ProfileFlow["process_profile_res()"]
        EventFlow["process_event_res()"]
    end
    
    Extract["extract_topics()"]
    Merge["merge_or_valid_new_memos()"]
    Organize["organize_profiles()"]
    ReSummary["re_summary()"]
    
    Tag["tag_event()"]
    
    DBUpdate["handle_user_profile_db()"]
    EventUpdate["handle_session_event()"]
    
    Start --> Truncate
    Truncate --> Summary
    Summary --> ProfileFlow
    Summary --> EventFlow
    
    ProfileFlow --> Extract
    Extract --> Merge
    Merge --> Organize
    Organize --> ReSummary
    
    EventFlow --> Tag
    
    ReSummary --> DBUpdate
    Tag --> EventUpdate
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-118](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-32](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:15-23]()

### Key Pipeline Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `extract_topics` | [extract.py:26]() | Uses LLM to extract facts from the summarized user interaction |
| `merge_or_valid_new_memos` | [merge.py:15]() | Compares extracted facts with existing profiles to decide on ADD/UPDATE/ABORT |
| `organize_profiles` | [organize.py:12]() | Triggers when a topic has too many sub-topics to keep context manageable |
| `re_summary` | [summary.py:1-20]() | Re-summarizes profile content if it exceeds token limits |
| `tag_event` | [event_summary.py:1-20]() | Extracts metadata and tags for the specific interaction event |

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:15-184](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-58]()

---

## Database and Storage Architecture

Memobase uses SQLAlchemy ORM for structured data and Redis for caching and transient state management.

**Primary Database Models:**

- `UserProfile`: Stores the long-term memory facts, categorized by `topic` and `sub_topic` [models/database.py:440-480]().
- `UserEvent`: Stores the history of interactions and the `profile_delta` resulting from them [models/database.py:530-570]().
- `GeneralBlob`: Stores raw input data before it is processed [models/database.py:350-390]().
- `BufferZone`: Manages the state of blobs waiting to be flushed [models/database.py:395-435]().

**Redis Usage:**

- **Profile Cache**: `get_user_profiles` attempts to fetch from Redis using key `user_profiles::{project_id}::{user_id}` before falling back to DB [controllers/profile.py:75-117]().
- **Async Queue**: Redis lists are used to queue buffer IDs for the background worker [controllers/buffer_background.py:40-99]().

**Sources:** [src/server/api/memobase_server/models/database.py:350-570](), [src/server/api/memobase_server/controllers/profile.py:75-117]()

---

## Configuration System

The configuration is managed by the `Config` dataclass, which supports loading from `config.yaml` and environment variable overrides.

- **Precedence**: `Environment Variables` > `config.yaml` > `Dataclass Defaults`.
- **Environment Variable Pattern**: `MEMOBASE_{FIELD_NAME_UPPER}` [env.py:144]().
- **Validation**: Uses `typeguard.check_type` to ensure overrides match expected types [env.py:153]().

**Sources:** [src/server/api/memobase_server/env.py:74-226]()

---

# Page: FastAPI Application and Routes

# FastAPI Application and Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/api_layer/blob.py](src/server/api/memobase_server/api_layer/blob.py)
- [src/server/api/memobase_server/api_layer/buffer.py](src/server/api/memobase_server/api_layer/buffer.py)
- [src/server/api/memobase_server/api_layer/docs/blob.py](src/server/api/memobase_server/api_layer/docs/blob.py)
- [src/server/api/memobase_server/api_layer/docs/profile.py](src/server/api/memobase_server/api_layer/docs/profile.py)
- [src/server/api/memobase_server/api_layer/docs/project.py](src/server/api/memobase_server/api_layer/docs/project.py)
- [src/server/api/memobase_server/api_layer/docs/user.py](src/server/api/memobase_server/api_layer/docs/user.py)
- [src/server/api/memobase_server/api_layer/profile.py](src/server/api/memobase_server/api_layer/profile.py)
- [src/server/api/memobase_server/api_layer/project.py](src/server/api/memobase_server/api_layer/project.py)
- [src/server/api/memobase_server/api_layer/roleplay.py](src/server/api/memobase_server/api_layer/roleplay.py)
- [src/server/api/memobase_server/api_layer/user.py](src/server/api/memobase_server/api_layer/user.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



## Purpose and Scope

This document describes the FastAPI application structure, route definitions, middleware configuration, and request handling mechanisms in the Memobase server. It covers the entry point of all HTTP API requests, the routing architecture, and how requests flow through the application stack.

For details about the underlying business logic that routes invoke, see [Server Architecture](#3). For authentication mechanisms, see [Authentication and Middleware](#3.10). For complete API endpoint specifications, see [API Reference](#7).

## Application Initialization

The FastAPI application is initialized in [src/server/api/api.py:31-33]() with a lifespan context manager that handles startup and shutdown procedures.

### Lifespan Management

The application lifespan is managed through an async context manager that initializes critical services on startup and cleans them up on shutdown:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_redis_pool()
    await check_embedding_sanity()
    await llm_sanity_check()
    LOG.info(f"Start Memobase Server {memobase_server.__version__} 🖼️")
    yield
    await close_connection()
```

**Startup sequence:**
1. **Redis Pool Initialization** - Establishes connection pool to Redis for caching and queuing via `init_redis_pool` [src/server/api/api.py:23]().
2. **Embedding Sanity Check** - Validates configured embedding service (OpenAI, Jina, Ollama, or LMStudio) is accessible via `check_embedding_sanity` [src/server/api/api.py:24]().
3. **LLM Sanity Check** - Verifies LLM provider connectivity and configuration via `llm_sanity_check` [src/server/api/api.py:25]().
4. **Logging** - Records server version in startup logs [src/server/api/api.py:26]().

**Shutdown sequence:**
1. **Connection Cleanup** - Closes database connections and Redis pool via `close_connection` [src/server/api/api.py:28]().

Sources: [src/server/api/api.py:21-28]()

### Application Lifespan Diagram

```mermaid
sequenceDiagram
    participant Main as "api.py"
    participant App as "FastAPI(lifespan)"
    participant Redis as "init_redis_pool()"
    participant Embed as "check_embedding_sanity()"
    participant LLM as "llm_sanity_check()"
    participant Connectors as "close_connection()"
    
    Main->>App: "Create FastAPI app"
    App->>Redis: "Initialize connection pool"
    Redis-->>App: "Pool ready"
    App->>Embed: "Validate embedding service"
    Embed-->>App: "Embedding service OK"
    App->>LLM: "Validate LLM service"
    LLM-->>App: "LLM service OK"
    App->>App: "Log server version"
    Note over App: "Server is running"
    App->>App: "Shutdown signal received"
    App->>Connectors: "Close connections"
    Connectors-->>App: "Cleanup complete"
```

Sources: [src/server/api/api.py:21-28]()

## CORS Configuration

CORS (Cross-Origin Resource Sharing) is conditionally enabled via environment variables to allow browser-based clients to access the API from different domains [src/server/api/api.py:36-49]():

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `USE_CORS` | Enable/disable CORS middleware | `False` |
| `API_HOSTS` | Comma-separated list of allowed origins | `https://api.memobase.dev,https://api.memobase.cn` |

When enabled, the `CORSMiddleware` allows all methods (`*`), all headers (`*`), and credentials [src/server/api/api.py:43-49]().

Sources: [src/server/api/api.py:35-49]()

## Route Organization

All API routes are mounted under the `/api/v1` prefix using a FastAPI `APIRouter` [src/server/api/api.py:88](). The routes are organized by resource type and follow RESTful conventions where applicable.

### Route Structure Overview

```mermaid
graph TB
    App["FastAPI app"]
    Router["APIRouter<br/>/api/v1"]
    
    subgraph "Chore Routes"
        Health["/healthcheck<br/>GET"]
        Admin["/admin/status_check<br/>GET"]
    end
    
    subgraph "Project Routes"
        ProfConfig["/project/profile_config<br/>GET/POST"]
        Billing["/project/billing<br/>GET"]
        ProjUsers["/project/users<br/>GET"]
        Usage["/project/usage<br/>GET"]
    end
    
    subgraph "User Routes"
        UserCRUD["/users<br/>POST"]
        UserGet["/users/{user_id}<br/>GET/PUT/DELETE"]
        UserBlobs["/users/blobs/{user_id}/{blob_type}<br/>GET"]
    end
    
    subgraph "Blob Routes"
        BlobInsert["/blobs/insert/{user_id}<br/>POST"]
        BlobGet["/blobs/{user_id}/{blob_id}<br/>GET/DELETE"]
    end
    
    subgraph "Profile Routes"
        ProfileGet["/users/profile/{user_id}<br/>GET/POST"]
        ProfileImport["/users/profile/import/{user_id}<br/>POST"]
        ProfileMod["/users/profile/{user_id}/{profile_id}<br/>PUT/DELETE"]
    end
    
    subgraph "Buffer Routes"
        BufferFlush["/users/buffer/{user_id}/{buffer_type}<br/>POST"]
        BufferCap["/users/buffer/capacity/{user_id}/{buffer_type}<br/>GET"]
    end
    
    subgraph "Event Routes"
        EventGet["/users/event/{user_id}<br/>GET/PUT/DELETE"]
        EventSearch["/users/event/search/{user_id}<br/>GET"]
        EventGist["/users/event_gist/search/{user_id}<br/>GET"]
        EventTags["/users/event_tags/search/{user_id}<br/>GET"]
    end
    
    subgraph "Context Routes"
        Context["/users/context/{user_id}<br/>GET"]
    end
    
    subgraph "Roleplay Routes"
        Proactive["/users/roleplay/proactive/{user_id}<br/>POST"]
    end
    
    App --> Router
    Router --> Health
    Router --> Admin
    Router --> ProfConfig
    Router --> Billing
    Router --> ProjUsers
    Router --> Usage
    Router --> UserCRUD
    Router --> UserGet
    Router --> UserBlobs
    Router --> BlobInsert
    Router --> BlobGet
    Router --> ProfileGet
    Router --> ProfileImport
    Router --> ProfileMod
    Router --> BufferFlush
    Router --> BufferCap
    Router --> EventGet
    Router --> EventSearch
    Router --> EventGist
    Router --> EventTags
    Router --> Context
    Router --> Proactive
```

Sources: [src/server/api/api.py:88-278]()

### Route-to-Handler Mapping

Routes are connected to handler functions from the `api_layer` modules. Each route is registered with its HTTP method, path, tags, and OpenAPI documentation [src/server/api/api.py:91-278]().

```mermaid
graph LR
    subgraph "Routes (api.py)"
        R1["/users (POST)"]
        R2["/blobs/insert/{user_id} (POST)"]
        R3["/users/profile/{user_id} (GET)"]
        R4["/users/buffer/{user_id}/{buffer_type} (POST)"]
    end
    
    subgraph "API Layer Handlers (api_layer/*)"
        H1["user.create_user"]
        H2["blob.insert_blob"]
        H3["profile.get_user_profile"]
        H4["buffer.flush_buffer"]
    end
    
    subgraph "Controllers (controllers/full.py)"
        C1["user.create_user"]
        C2["blob.insert_blob"]
        C3["profile.get_user_profiles"]
        C4["buffer.flush_buffer_by_ids"]
    end
    
    R1 --> H1
    R2 --> H2
    R3 --> H3
    R4 --> H4
    
    H1 --> C1
    H2 --> C2
    H3 --> C3
    H4 --> C4
```

Sources: [src/server/api/api.py:91-278](), [src/server/api/memobase_server/api_layer/user.py](), [src/server/api/memobase_server/api_layer/blob.py](), [src/server/api/memobase_server/api_layer/profile.py](), [src/server/api/memobase_server/api_layer/buffer.py]()

## Route Categories

### Health and Administration Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/healthcheck` | GET | `api_layer.chore.healthcheck` | Health check endpoint (no auth required) [src/server/api/api.py:91-93]() |
| `/api/v1/admin/status_check` | GET | `api_layer.chore.root_running_status_check` | Admin status check [src/server/api/api.py:95-99]() |

### Project Management Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/project/profile_config` | GET/POST | `get_project_profile_config_string` / `update_project_profile_config` | Manage project-level profile configuration [src/server/api/api_layer/project.py:12-33]() |
| `/api/v1/project/billing` | GET | `get_project_billing` | Retrieve billing information and token usage [src/server/api/api_layer/project.py:36-39]() |
| `/api/v1/project/users` | GET | `get_project_users` | List all users in project with sorting/pagination [src/server/api/api_layer/project.py:42-59]() |
| `/api/v1/project/usage` | GET | `get_project_usage` | Get daily usage statistics [src/server/api/api_layer/project.py:62-71]() |

Sources: [src/server/api/api.py:101-132](), [src/server/api/memobase_server/api_layer/project.py:12-71]()

### User CRUD Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/users` | POST | `create_user` | Create new user with optional initial data [src/server/api/api_layer/user.py:10-19]() |
| `/api/v1/users/{user_id}` | GET | `get_user` | Get user details [src/server/api/api_layer/user.py:22-28]() |
| `/api/v1/users/{user_id}` | PUT | `update_user` | Update user metadata [src/server/api/api_layer/user.py:31-38]() |
| `/api/v1/users/{user_id}` | DELETE | `delete_user` | Delete user and associated data [src/server/api/api_layer/user.py:41-47]() |
| `/api/v1/users/blobs/{user_id}/{blob_type}` | GET | `get_user_all_blobs` | Paginated list of user's blobs [src/server/api/api_layer/user.py:50-61]() |

Sources: [src/server/api/api.py:135-166](), [src/server/api/memobase_server/api_layer/user.py:10-61]()

### Blob Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/blobs/insert/{user_id}` | POST | `insert_blob` | Insert blob, trigger buffer logic, and optionally wait for sync flush [src/server/api/api_layer/blob.py:14-98]() |
| `/api/v1/blobs/{user_id}/{blob_id}` | GET | `get_blob` | Retrieve blob details [src/server/api/api_layer/blob.py:101-108]() |
| `/api/v1/blobs/{user_id}/{blob_id}` | DELETE | `delete_blob` | Delete specific blob [src/server/api/api_layer/blob.py:111-118]() |

Sources: [src/server/api/api.py:169-187](), [src/server/api/memobase_server/api_layer/blob.py:14-118]()

### Profile Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/users/profile/{user_id}` | GET | `get_user_profile` | Get user profiles with complex filtering (topk, max_token_size, topic limits, semantic filtering with chats) [src/server/api/api_layer/profile.py:14-80]() |
| `/api/v1/users/profile/{user_id}` | POST | `add_user_profile` | Add new profile manually [src/server/api/api_layer/profile.py:112-128]() |
| `/api/v1/users/profile/import/{user_id}` | POST | `import_user_context` | Import raw context string by inserting it as a chat blob and flushing [src/server/api/api_layer/profile.py:131-186]() |
| `/api/v1/users/profile/{user_id}/{profile_id}` | PUT | `update_user_profile` | Update profile content or attributes [src/server/api/api_layer/profile.py:94-109]() |
| `/api/v1/users/profile/{user_id}/{profile_id}` | DELETE | `delete_user_profile` | Delete profile [src/server/api/api_layer/profile.py:83-91]() |

Sources: [src/server/api/api.py:190-217](), [src/server/api/memobase_server/api_layer/profile.py:14-186]()

### Buffer Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/users/buffer/{user_id}/{buffer_type}` | POST | `flush_buffer` | Trigger processing of unprocessed blobs into memory (sync or async) [src/server/api/api_layer/buffer.py:10-49]() |
| `/api/v1/users/buffer/capacity/{user_id}/{buffer_type}` | GET | `get_processing_buffer_ids` | Query buffer items by status (idle, processing, failed, done) [src/server/api/api_layer/buffer.py:51-64]() |

Sources: [src/server/api/api.py:219-229](), [src/server/api/memobase_server/api_layer/buffer.py:10-64]()

### Context and Roleplay Routes

| Route | Method | Handler | Purpose |
|-------|--------|---------|---------|
| `/api/v1/users/context/{user_id}` | GET | `api_layer.context.get_user_context` | Get combined profile + event context [src/server/api/api.py:267-271]() |
| `/api/v1/users/roleplay/proactive/{user_id}` | POST | `infer_proactive_topics` | Detect interests and generate personalized topics from message history [src/server/api/api_layer/roleplay.py:12-61]() |

Sources: [src/server/api/api.py:274-278](), [src/server/api/memobase_server/api_layer/roleplay.py:12-61]()

## OpenAPI Specification

The server generates a customized OpenAPI schema with security definitions and server configuration via `custom_openapi` [src/server/api/api.py:54-82]().

**Key customizations:**
1. **Bearer Authentication** - Defines `BearerAuth` security scheme for all routes [src/server/api/api.py:69-75]().
2. **Multiple Servers** - Populates server list from `API_HOSTS` environment variable [src/server/api/api.py:59-60]().
3. **Route-Specific Security** - Routes in `NO_AUTH` set (like `/healthcheck`) have empty security requirements [src/server/api/api.py:76-80]().
4. **Extended Documentation** - Each route includes code snippets for Python, JS, and Go from `API_X_CODE_DOCS` [src/server/api/api.py:92-276]().

Sources: [src/server/api/api.py:54-85]()

## Response Models

All responses follow a consistent structure using Pydantic models from `src/server/api/memobase_server/models/response.py`.

### Response Code Enum

The `CODE` enum defines standard HTTP-style error codes [src/server/api/memobase_server/models/response.py:12-31]():

| Code | Value | Description |
|------|-------|-------------|
| `SUCCESS` | 0 | Successful operation |
| `BAD_REQUEST` | 400 | Malformed request |
| `UNAUTHORIZED` | 401 | Missing or invalid authentication |
| `NOT_FOUND` | 404 | Resource not found |
| `INTERNAL_SERVER_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service unavailable (e.g., token limit reached) |

### Key Data Models

| Model | Purpose | Fields |
|-------|---------|--------|
| `UserData` | User metadata | `id`, `data`, `created_at`, `updated_at` [src/server/api/memobase_server/models/response.py:139-147]() |
| `ProfileData` | User profile fact | `id`, `content`, `attributes` (topic/sub_topic) [src/server/api/memobase_server/models/response.py:71-84]() |
| `EventData` | User event record | `profile_delta`, `event_tip`, `event_tags` [src/server/api/memobase_server/models/response.py:103-109]() |
| `IdData` | Single ID return | `id` (UUID) [src/server/api/memobase_server/models/response.py:45-46]() |

Sources: [src/server/api/memobase_server/models/response.py:12-182]()

## Request Processing Flow

### Insert Blob Example

When a client calls `POST /blobs/insert/{user_id}`, the following flow occurs in `insert_blob` [src/server/api/memobase_server/api_layer/blob.py:14-98]():

1. **Billing Check**: Verifies if the project has remaining tokens [src/server/api/memobase_server/api_layer/blob.py:28-40]().
2. **Database Insertion**: Saves the raw blob via `controllers.blob.insert_blob` [src/server/api/memobase_server/api_layer/blob.py:43-48]().
3. **Buffer Insertion**: Adds the blob to the processing buffer via `controllers.buffer.insert_blob_to_buffer` [src/server/api/memobase_server/api_layer/blob.py:50-54]().
4. **Buffer Threshold Check**: Detects if the buffer is full enough to trigger processing via `controllers.buffer.detect_buffer_full_or_not` [src/server/api/memobase_server/api_layer/blob.py:56-60]().
5. **Flush Logic**:
   - If `wait_process` is `True`, it calls `controllers.buffer.flush_buffer_by_ids` synchronously [src/server/api/memobase_server/api_layer/blob.py:67-73]().
   - Otherwise, it schedules a background task `flush_buffer_by_ids_in_background` [src/server/api/memobase_server/api_layer/blob.py:76-82]().

Sources: [src/server/api/memobase_server/api_layer/blob.py:14-98]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/.env.example](src/server/.env.example)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/example_config/event_tag/config.yaml](src/server/api/example_config/event_tag/config.yaml)
- [src/server/api/example_config/jina_embedding/config.yaml](src/server/api/example_config/jina_embedding/config.yaml)
- [src/server/api/example_config/profile_for_assistant/config.yaml](src/server/api/example_config/profile_for_assistant/config.yaml)
- [src/server/api/example_config/profile_for_companion/config.yaml](src/server/api/example_config/profile_for_companion/config.yaml)
- [src/server/api/example_config/profile_for_education/config.yaml](src/server/api/example_config/profile_for_education/config.yaml)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)

</details>



The configuration system provides centralized management of application settings, environment variables, and project-specific configurations. This system handles both global server configuration through the `Config` class and per-project profile settings through the `ProfileConfig` class.

For information about API authentication and middleware configuration, see page 3.10 (Authentication and Middleware). For database configuration details, see page 3.9 (Database and Storage). For embedding provider configuration, see page 3.11 (Embedding Service Integration).

## Configuration Architecture

The configuration system is built around two primary classes and supports multiple configuration sources with a clear precedence hierarchy.

### Configuration Loading Flow

**Global Configuration Loading Process**

```mermaid
graph TD
    Start["Application Startup"] --> LoadEnv["load_dotenv()"]
    LoadEnv --> CheckYAML{"os.path.exists('config.yaml')?"}
    CheckYAML -->|No| EmptyConfig["overwrite_config = {}"]
    CheckYAML -->|Yes| LoadYAML["with open('config.yaml') as f:<br/>overwrite_config = yaml.safe_load(f)<br/>LOG.info('Load ./config.yaml')"]
    
    LoadYAML --> ProcessEnv["overwrite_config = Config._process_env_vars(overwrite_config)"]
    EmptyConfig --> ProcessEnv
    
    ProcessEnv --> FilterFields["fields = {field.name for field in dataclasses.fields(Config)}<br/>filtered_config = {k: v for k, v in overwrite_config.items() if k in fields}"]
    FilterFields --> CreateConfig["Config(**filtered_config)"]
    CreateConfig --> PostInit["Config.__post_init__()"]
    PostInit --> LogConfig["LOG.info(str(overwrite_config))"]
    LogConfig --> GlobalCONFIG["CONFIG = Config.load_config()"]
    
    GlobalCONFIG --> GlobalEncoder["ENCODER = tiktoken.encoding_for_model('gpt-4o')"]
    GlobalEncoder --> InitLogger["Initialize LOG and TRACE_LOG"]
    
    GlobalCONFIG --> ImportedBy1["controllers/modal/chat/*"]
    GlobalCONFIG --> ImportedBy2["llms/__init__.py"]
    GlobalCONFIG --> ImportedBy3["llms/embeddings/__init__.py"]
    GlobalCONFIG --> ImportedBy4["api.py"]
```

**Project-Specific Configuration Flow**

```mermaid
graph TD
    ProjectRequest["Chat Processing Request"] --> GetProjectConfig["p = await get_project_profile_config(project_id)"]
    GetProjectConfig --> DBQuery["SELECT profile_config FROM project"]
    DBQuery --> LoadString["ProfileConfig.load_config_string(config_string)"]
    LoadString --> YAMLParse["overwrite_config = yaml.safe_load(config_string)"]
    YAMLParse --> CheckNull{"overwrite_config is None?"}
    CheckNull -->|Yes| EmptyProfile["return ProfileConfig()"]
    CheckNull -->|No| FilterProfileFields["Filter dataclass fields"]
    FilterProfileFields --> CreateProfile["ProfileConfig(**filtered_config)"]
    CreateProfile --> ProfilePostInit["ProfileConfig.__post_init__()"]
    
    EmptyProfile --> UseInChat["process_blobs(..., project_profiles)"]
    ProfilePostInit --> UseInChat
    UseInChat --> ExtractTopics["extract_topics(config=project_profiles)"]
    UseInChat --> MergeProfiles["merge_or_valid_new_memos(config=...)"]
    UseInChat --> TagEvent["tag_event(config=...)"]
```

Sources: [src/server/api/memobase_server/env.py:175-191](), [src/server/api/memobase_server/env.py:291](), [src/server/api/memobase_server/env.py:247-257]()

### Configuration Classes Relationship

**Configuration System Class Diagram**

```mermaid
classDiagram
    class Config {
        +persistent_chat_blobs: bool
        +use_timezone: Optional~Literal~
        +buffer_flush_interval: int
        +max_chat_blob_buffer_token_size: int
        +max_chat_blob_buffer_process_token_size: int
        +max_profile_subtopics: int
        +max_pre_profile_token_size: int
        +llm_tab_separator: str
        +cache_user_profiles_ttl: int
        +language: Literal~en_zh~
        +llm_style: Literal~openai_doubao_cache~
        +llm_base_url: str
        +llm_api_key: str
        +llm_openai_default_query: dict
        +llm_openai_default_header: dict
        +best_llm_model: str
        +thinking_llm_model: str
        +summary_llm_model: str
        +enable_event_embedding: bool
        +embedding_provider: Literal~openai_jina_ollama_lmstudio~
        +embedding_api_key: str
        +embedding_base_url: str
        +embedding_dim: int
        +embedding_model: str
        +additional_user_profiles: list~dict~
        +overwrite_user_profiles: Optional~list~
        +event_tags: list~dict~
        +load_config()$ Config
        +_process_env_vars()$ dict
        +timezone() timezone
        +__post_init__()
    }
    
    class ProfileConfig {
        +language: Literal~en_zh~
        +profile_strict_mode: Optional~bool~
        +profile_validate_mode: Optional~bool~
        +additional_user_profiles: list~dict~
        +overwrite_user_profiles: Optional~list~
        +event_theme_requirement: Optional~str~
        +event_tags: list~dict~
        +load_config_string()$ ProfileConfig
        +__post_init__()
    }
    
    class ContanstTable {
        <<constant>>
        +topic = "topic"
        +sub_topic = "sub_topic"
        +memo = "memo"
        +update_hits = "update_hits"
        +roleplay_plot_status = "roleplay_plot_status"
    }
    
    class BillingStatus {
        <<constant>>
        +free = "free"
        +pro = "pro"
        +usage_based = "usage_based"
    }
    
    class ProjectStatus {
        <<constant>>
        +ultra = "ultra"
        +pro = "pro"
        +active = "active"
        +suspended = "suspended"
    }
    
    class BufferStatus {
        <<constant>>
        +idle = "idle"
        +processing = "processing"
        +done = "done"
        +failed = "failed"
    }
    
    class TelemetryKeyName {
        <<constant>>
        +insert_blob_request = "insert_blob_request"
        +insert_blob_success_request = "insert_blob_success_request"
        +llm_input_tokens = "llm_input_tokens"
        +llm_output_tokens = "llm_output_tokens"
        +has_request = "has_request"
    }
    
    Config ..> ContanstTable : uses
    ProfileConfig ..> ContanstTable : uses
    Config ..> BillingStatus : references
    Config ..> ProjectStatus : references
    Config ..> BufferStatus : references
    Config ..> TelemetryKeyName : references
```

Sources: [src/server/api/memobase_server/env.py:74-227](), [src/server/api/memobase_server/env.py:228-258](), [src/server/api/memobase_server/env.py:25-72]()

## Main Configuration Class

The `Config` class serves as the primary configuration container for the entire Memobase server. It uses Python dataclasses with type annotations and validation.

### Core Configuration Fields

The `Config` dataclass defines all server-wide settings. Key fields include:

| Category | Field | Type | Default | Description |
|----------|-------|------|---------|-------------|
| **Chat Processing** | `persistent_chat_blobs` | `bool` | `False` | Whether to persist chat blobs in database |
| | `buffer_flush_interval` | `int` | `3600` | Buffer flush interval in seconds (1 hour) |
| | `max_chat_blob_buffer_token_size` | `int` | `1024` | Token threshold to trigger buffer flush |
| | `max_chat_blob_buffer_process_token_size` | `int` | `16384` | Maximum tokens to process per buffer flush |
| **LLM Configuration** | `language` | `Literal["en", "zh"]` | `"en"` | Default language for prompts |
| | `llm_style` | `Literal["openai", "doubao_cache"]` | `"openai"` | LLM provider factory key |
| | `llm_base_url` | `str` | `None` | LLM API base URL (OpenAI compatible) |
| | `llm_api_key` | `str` | `None` | **Required** LLM API key |
| | `llm_openai_default_query` | `dict[str, str]` | `None` | Additional query parameters |
| | `llm_openai_default_header` | `dict[str, str]` | `None` | Additional headers |
| | `best_llm_model` | `str` | `"gpt-4o-mini"` | Primary model for processing |
| | `thinking_llm_model` | `str` | `"o4-mini"` | Model for reasoning tasks |
| | `summary_llm_model` | `str` | `None` | Model for summarization (defaults to best_llm_model) |
| **Embedding** | `enable_event_embedding` | `bool` | `True` | Enable event embedding generation |
| | `embedding_provider` | `Literal` | `"openai"` | One of: `openai`, `jina`, `ollama`, `lmstudio` |
| | `embedding_api_key` | `str` | `None` | Embedding API key (defaults to llm_api_key if same provider) |
| | `embedding_base_url` | `str` | `None` | Embedding API base URL |
| | `embedding_dim` | `int` | `1536` | Embedding vector dimensions |
| | `embedding_model` | `str` | `"text-embedding-3-small"` | Embedding model name |
| | `embedding_max_token_size` | `int` | `8192` | Maximum tokens for embedding input |
| **Profile Management** | `max_profile_subtopics` | `int` | `15` | Maximum subtopics per topic before reorganization |
| | `max_pre_profile_token_size` | `int` | `128` | Maximum tokens per profile entry |
| | `llm_tab_separator` | `str` | `"::"` | Separator for topic::subtopic format |
| | `cache_user_profiles_ttl` | `int` | `1200` | Redis cache TTL for profiles (20 minutes) |
| | `profile_strict_mode` | `bool` | `False` | Strict validation for profile topics |
| | `profile_validate_mode` | `bool` | `True` | Enable profile merge validation |
| | `additional_user_profiles` | `list[dict]` | `[]` | Additional profile topic definitions |
| | `overwrite_user_profiles` | `Optional[list[dict]]` | `None` | Override default profile topics |
| **Event Processing** | `minimum_chats_token_size_for_event_summary` | `int` | `256` | Minimum tokens to generate event summary |
| | `event_theme_requirement` | `Optional[str]` | `"Focus on..."` | Constraint for event extraction |
| | `event_tags` | `list[dict]` | `[]` | Custom event tag definitions |
| **System** | `system_prompt` | `str` | `None` | Global system prompt override |
| | `use_timezone` | `Optional[Literal]` | `None` | Timezone for timestamps |
| | `telemetry_deployment_environment` | `str` | `"local"` | Environment tag for metrics |

Sources: [src/server/api/memobase_server/env.py:74-124]()

### Configuration Validation

The `Config.__post_init__()` method validates configuration consistency and sets defaults:

**Configuration Validation Flow**

```mermaid
graph TD
    ConfigInit["Config.__post_init__()"] --> CheckLLMKey{"assert self.llm_api_key is not None"}
    CheckLLMKey -->|No| RaiseError1["AssertionError: 'llm_api_key is required'"]
    CheckLLMKey -->|Yes| CheckEmbedding{"self.enable_event_embedding?"}
    
    CheckEmbedding -->|No| ValidateProfiles["Validate profile topics"]
    CheckEmbedding -->|Yes| CheckEmbedKey{"self.embedding_api_key is None?"}
    
    CheckEmbedKey -->|No| CheckProvider{"self.embedding_provider?"}
    CheckEmbedKey -->|Yes| CheckSameProvider{"llm_style == embedding_provider == 'openai'?"}
    
    CheckSameProvider -->|Yes| DefaultEmbedCreds["self.embedding_api_key = self.llm_api_key<br/>self.embedding_base_url = self.llm_base_url"]
    CheckSameProvider -->|No| RaiseError2["AssertionError: 'embedding_api_key is required'"]
    
    DefaultEmbedCreds --> CheckProvider
    CheckProvider -->|jina| SetJinaDefaults["embedding_base_url = 'https://api.jina.ai/v1'<br/>assert model in {'jina-embeddings-v3'}"]
    CheckProvider -->|other| ValidateProfiles
    
    SetJinaDefaults --> ValidateProfiles
    ValidateProfiles --> ValidateAdditional["[UserProfileTopic(**up) for up in additional_user_profiles]"]
    ValidateAdditional --> CheckOverwrite{"self.overwrite_user_profiles?"}
    CheckOverwrite -->|Yes| ValidateOverwrite["[UserProfileTopic(**up) for up in overwrite_user_profiles]"]
    CheckOverwrite -->|No| Complete["Configuration validated"]
    ValidateOverwrite --> Complete
```

**Validation Rules**:
- `llm_api_key` is mandatory [src/server/api/memobase_server/env.py:194]()
- If `enable_event_embedding=True`, `embedding_api_key` is required unless both providers are `"openai"` [src/server/api/memobase_server/env.py:195-204]()
- Jina provider requires `jina-embeddings-v3` model [src/server/api/memobase_server/env.py:206-212]()
- Profile topics must conform to `UserProfileTopic` schema [src/server/api/memobase_server/env.py:215-218]()

Sources: [src/server/api/memobase_server/env.py:193-218]()

## Environment Variable System

The configuration system supports environment variable overrides using the `MEMOBASE_` prefix with automatic type conversion and validation. The `Config._process_env_vars()` class method handles this processing during configuration loading.

### Environment Variable Processing

**Environment Variable Processing Algorithm**

```mermaid
graph TD
    ProcessEnvVars["Config._process_env_vars(cls, config_dict)"] --> IterateFields["for field in dataclasses.fields(cls)"]
    IterateFields --> BuildEnvName["env_var_name = f'MEMOBASE_{field_name.upper()}'"]
    BuildEnvName --> CheckEnvVar{"env_var_name in os.environ?"}
    CheckEnvVar -->|No| NextField["Next field"]
    CheckEnvVar -->|Yes| GetEnvValue["env_value = os.environ[env_var_name]"]
    
    GetEnvValue --> TryJSON["try: parsed_value = json.loads(env_value)"]
    TryJSON -->|Success| TypeCheckJSON["check_type(parsed_value, field.type)"]
    TryJSON -->|JSONDecodeError| TryRawString["Try raw string value"]
    
    TypeCheckJSON -->|Pass| SetConfigValue["config_dict[field_name] = parsed_value"]
    TypeCheckJSON -->|TypeError| TryRawString
    
    TryRawString --> TypeCheckRaw["check_type(env_value, field.type)"]
    TypeCheckRaw -->|Pass| SetConfigValue
    TypeCheckRaw -->|TypeError| LogWarning["LOG.warning() - incompatible type"]
    
    SetConfigValue --> NextField
    LogWarning --> NextField
    NextField --> IterateFields
```

Sources: [src/server/api/memobase_server/env.py:125-172]()

### Environment Variable Examples

Any field in the `Config` dataclass can be overridden via environment variables:

| Environment Variable | Config Field | Example Value | Parsed Type | Notes |
|---------------------|--------------|---------------|-------------|-------|
| `MEMOBASE_LLM_API_KEY` | `llm_api_key` | `"sk-abc123"` | `str` | Direct string |
| `MEMOBASE_LLM_BASE_URL` | `llm_base_url` | `"https://api.openai.com/v1"` | `str` | Direct string |
| `MEMOBASE_BUFFER_FLUSH_INTERVAL` | `buffer_flush_interval` | `"7200"` | `int` | Parsed as string "7200" |
| `MEMOBASE_ENABLE_EVENT_EMBEDDING` | `enable_event_embedding` | `"false"` or `"true"` | `bool` | String "false"/"true" |
| `MEMOBASE_ADDITIONAL_USER_PROFILES` | `additional_user_profiles` | `'[{"topic": "hobby"}]'` | `list[dict]` | JSON parsing |
| `MEMOBASE_EMBEDDING_PROVIDER` | `embedding_provider` | `"ollama"` | `Literal` | One of allowed values |
| `MEMOBASE_LANGUAGE` | `language` | `"zh"` | `Literal` | "en" or "zh" |

**Type Conversion Logic**: The system first attempts JSON parsing (`json.loads()`), which handles booleans, numbers, lists, and dicts [src/server/api/memobase_server/env.py:149-161](). If JSON parsing fails, it tries the raw string value [src/server/api/memobase_server/env.py:164-166](). If neither matches the field type, a warning is logged and the environment variable is ignored.

Sources: [src/server/api/memobase_server/env.py:125-172](), [src/server/api/memobase_server/env.py:145-170]()

## Project-Specific Configuration

The `ProfileConfig` class allows per-project customization of profile processing behavior. Projects store their configuration as YAML strings in the database, which are loaded and parsed at runtime.

### ProfileConfig Fields

```python
@dataclass
class ProfileConfig:
    language: Literal["en", "zh"] = None
    profile_strict_mode: bool | None = None
    profile_validate_mode: bool | None = None
    additional_user_profiles: list[dict] = field(default_factory=list)
    overwrite_user_profiles: Optional[list[dict]] = None
    event_theme_requirement: Optional[str] = None
    event_tags: list[dict] = None
```

All fields default to `None` or empty, meaning they inherit from global `CONFIG` if not specified. [src/server/api/memobase_server/env.py:228-245]()

### ProfileConfig Loading Flow

**Project Configuration Loading**

```mermaid
graph TD
    ProcessBlobs["process_blobs(user_id, project_id, blobs)"] --> GetConfig["get_project_profile_config(project_id)"]
    GetConfig --> DBQuery["SELECT profile_config FROM project WHERE id=project_id"]
    DBQuery --> CheckNull{"profile_config is NULL?"}
    
    CheckNull -->|Yes| EmptyConfig["ProfileConfig()"]
    CheckNull -->|No| LoadString["ProfileConfig.load_config_string(config_string)"]
    
    LoadString --> YAMLParse["yaml.safe_load(config_string)"]
    YAMLParse --> FilterFields["fields = {f.name for f in dataclasses.fields(cls)}<br/>filtered_config = {k: v for k, v in ... if k in fields}"]
    FilterFields --> CreateInstance["ProfileConfig(**filtered_config)"]
    CreateInstance --> PostInit["__post_init__() validation"]
    
    PostInit --> ValidateLanguage["if language not in ['en', 'zh']: language = None"]
    ValidateLanguage --> ValidateProfiles["[UserProfileTopic(**up) for up in additional_user_profiles]"]
    ValidateProfiles --> ReturnInstance["Return ProfileConfig instance"]
    
    EmptyConfig --> ReturnInstance
    ReturnInstance --> UseInProcessing["extract_topics(config=project_profiles)<br/>merge_or_valid_new_memos(config=...)<br/>tag_event(config=...)"]
```

### Configuration Override Pattern

Per-project settings override global settings using a fallback pattern:

```python
# Extract language selection (extract.py:38)
USE_LANGUAGE = CURRENT_PROFILE_INFO["use_language"]
# where CURRENT_PROFILE_INFO["use_language"] = config.language or CONFIG.language

# Validation mode selection (merge.py:74-78)
PROFILE_VALIDATE_MODE = (
    config.profile_validate_mode
    if config.profile_validate_mode is not None
    else CONFIG.profile_validate_mode
)

# Strict mode selection (organize.py:20-24)
STRICT_MODE = (
    config.profile_strict_mode
    if config.profile_strict_mode is not None
    else CONFIG.profile_strict_mode
)
```

This pattern allows projects to selectively override only the settings they need while inheriting others from the global configuration.

Sources: [src/server/api/memobase_server/env.py:228-258](), [src/server/api/memobase_server/env.py:247-257](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:48-51](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:35-39]()

## Configuration Usage Across Components

The global `CONFIG` instance and per-project `ProfileConfig` instances are imported and used throughout the codebase.

### Configuration Dependencies by Component

**Configuration Usage Map**

```mermaid
graph TD
    EnvModule["env.py"] --> LoadConfig["CONFIG = Config.load_config()"]
    LoadConfig --> GlobalCONFIG["Global CONFIG instance"]
    EnvModule --> InitEncoder["ENCODER = tiktoken.encoding_for_model('gpt-4o')"]
    
    GlobalCONFIG --> ChatModal["controllers/modal/chat/__init__.py"]
    GlobalCONFIG --> ExtractPy["controllers/modal/chat/extract.py"]
    GlobalCONFIG --> MergePy["controllers/modal/chat/merge.py"]
    GlobalCONFIG --> OrganizePy["controllers/modal/chat/organize.py"]
    GlobalCONFIG --> SummaryPy["controllers/modal/chat/summary.py"]
    GlobalCONFIG --> LLMComplete["llms/__init__.py::llm_complete()"]
    GlobalCONFIG --> GetEmbedding["llms/embeddings/__init__.py::get_embedding()"]
    
    ChatModal --> GetProjectConfig["get_project_profile_config(project_id)"]
    GetProjectConfig --> ProfileConfigInst["ProfileConfig instance"]
    
    ProfileConfigInst --> ExtractTopics["extract_topics(config=project_profiles)"]
    ProfileConfigInst --> MergeProfiles["merge_or_valid_new_memos(config=...)"]
    ProfileConfigInst --> TagEvent["tag_event(config=...)"]
    
    ExtractTopics --> UseLanguage["USE_LANGUAGE = config.language or CONFIG.language"]
    UseLanguage --> PromptSelection["PROMPTS[USE_LANGUAGE]['extract']"]
    
    MergeProfiles --> UseValidateMode["PROFILE_VALIDATE_MODE = config.profile_validate_mode"]
    OrganizePy --> MaxSubtopics["CONFIG.max_profile_subtopics"]
    SummaryPy --> MaxTokenSize["CONFIG.max_pre_profile_token_size"]
    
    LLMComplete --> LLMConfig["CONFIG.llm_style<br/>CONFIG.llm_api_key<br/>CONFIG.best_llm_model"]
    GetEmbedding --> EmbedConfig["CONFIG.embedding_provider<br/>CONFIG.embedding_api_key<br/>CONFIG.embedding_dim"]
```

### Key Configuration Access Patterns

**Global Configuration Access**:
```python
from .env import CONFIG

# Buffer management
if token_count > CONFIG.max_chat_blob_buffer_token_size:
    flush_buffer()

# LLM calls
model = CONFIG.best_llm_model
language = CONFIG.language

# Profile limits
if len(subtopics) > CONFIG.max_profile_subtopics:
    organize_profiles()
```

**Per-Project Configuration**:
```python
from .project import get_project_profile_config

# Load project-specific config
p = await get_project_profile_config(project_id)
project_profiles: ProfileConfig = p.data()

# Use project overrides or fallback to global
USE_LANGUAGE = project_profiles.language or CONFIG.language
STRICT_MODE = (
    project_profiles.profile_strict_mode 
    if project_profiles.profile_strict_mode is not None 
    else CONFIG.profile_strict_mode
)
```

### Language-Specific Configuration

The `PROMPTS` dictionary in [src/server/api/memobase_server/controllers/modal/chat/types.py:38-55]() maps language codes to prompt modules:

| Language | PROMPTS Key | Prompt Modules | Usage |
|----------|------------|----------------|-------|
| English | `"en"` | `extract_profile`, `merge_profile`, `user_profile_topics`, `summary_entry_chats` | Default language |
| Chinese | `"zh"` | `zh_extract_profile`, `zh_merge_profile`, `zh_user_profile_topics`, `zh_summary_entry_chats` | Configured via `language: "zh"` |

**Language Selection Logic**:
```python
USE_LANGUAGE = config.language or CONFIG.language  # Project overrides global
system_prompt = PROMPTS[USE_LANGUAGE]["extract"].get_prompt(...)
```

Sources: [src/server/api/memobase_server/env.py:291](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:4](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:1,38](), [src/server/api/memobase_server/controllers/modal/chat/types.py:38-55]()

## Logging and Telemetry Configuration

The configuration system sets up logging infrastructure with support for multiple output formats and request tracing.

### Logger Initialization

**Logger Setup Flow**

```mermaid
graph TD
    LoadDotenv["load_dotenv()"] --> GetLogFormat["log_format = os.getenv('LOG_FORMAT', 'plain')"]
    GetLogFormat --> CheckFormat{"log_format == 'json'?"}
    
    CheckFormat -->|Yes| ConfigureStructlog["configure_logger()"]
    ConfigureStructlog --> GetStructlog["logger = structlog.get_logger()"]
    GetStructlog --> BindAppName["LOG = logger.bind(app_name='memobase_server')"]
    BindAppName --> CreateTraceLogger1["TRACE_LOG = ProjectStructLogger(LOG)"]
    
    CheckFormat -->|No| CreateStdLogger["LOG = logging.getLogger('memobase_server')"]
    CreateStdLogger --> SetLevel["LOG.setLevel(logging.INFO)"]
    SetLevel --> CreateFormatter["formatter = logging.Formatter(...)"]
    CreateFormatter --> AddHandler["handler = logging.StreamHandler()<br/>handler.setFormatter(formatter)<br/>LOG.addHandler(handler)"]
    AddHandler --> CreateTraceLogger2["TRACE_LOG = ProjectLogger(LOG)"]
    
    CreateTraceLogger1 --> GlobalLogger["Global LOG instance"]
    CreateTraceLogger2 --> GlobalLogger
    GlobalLogger --> GlobalTraceLog["Global TRACE_LOG instance"]
```

### Logger Types

| Logger | Type | Purpose | Usage |
|--------|------|---------|-------|
| `LOG` | `logging.Logger` or `structlog.BoundLogger` | General application logging | `LOG.info("message")` |
| `TRACE_LOG` | `ProjectLogger` or `ProjectStructLogger` | Request tracing with project/user context | `TRACE_LOG.info(project_id, user_id, "message")` |

**Plain Text Format** (default):
```python
LOG = logging.getLogger("memobase_server")
LOG.setLevel(logging.INFO)
formatter = logging.Formatter(
    f"{Colors.BOLD}{Colors.BLUE}%(name)s |{Colors.END}  %(levelname)s - %(asctime)s  -  %(message)s"
)
```

**JSON Format** (`LOG_FORMAT=json`):
```python
configure_logger()  # Sets up structlog processors
logger = structlog.get_logger()
LOG = logger.bind(app_name="memobase_server")
```

### Project Tracing Loggers

The `ProjectLogger` and `ProjectStructLogger` classes add project/user context to all log messages:

```python
# ProjectLogger methods (plain text)
TRACE_LOG.info(project_id: str, user_id: str, message: str)
TRACE_LOG.debug(project_id: str, user_id: str, message: str)
TRACE_LOG.warning(project_id: str, user_id: str, message: str)
TRACE_LOG.error(project_id: str, user_id: str, message: str, exc_info: bool = False)
```

Each method prepends `{"project_id": "...", "user_id": "..."}` to messages, enabling log aggregation and filtering by project/user. [src/server/api/memobase_server/env.py:294-328]()

Sources: [src/server/api/memobase_server/env.py:267-333](), [src/server/api/memobase_server/env.py:294-328]()

## Constants and Enums

The configuration system defines several constant classes used throughout the application:

| Class | Purpose | Key Constants |
|-------|---------|---------------|
| `ContanstTable` | Database field names | `topic`, `sub_topic`, `memo`, `update_hits` |
| `BillingStatus` | Billing tier definitions | `free`, `pro`, `usage_based` |
| `ProjectStatus` | Project state management | `active`, `pro`, `ultra`, `suspended` |
| `BufferStatus` | Buffer processing states | `idle`, `processing`, `done`, `failed` |
| `TelemetryKeyName` | Metrics tracking keys | `insert_blob_request`, `llm_input_tokens` |

Sources: [src/server/api/memobase_server/env.py:25-72]()

---

# Page: Buffer System and Async Processing

# Buffer System and Async Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/.env.example](src/server/api/.env.example)
- [src/server/api/memobase_server/api_layer/__init__.py](src/server/api/memobase_server/api_layer/__init__.py)
- [src/server/api/memobase_server/api_layer/chore.py](src/server/api/memobase_server/api_layer/chore.py)
- [src/server/api/memobase_server/api_layer/middleware.py](src/server/api/memobase_server/api_layer/middleware.py)
- [src/server/api/memobase_server/auth/admin_api.py](src/server/api/memobase_server/auth/admin_api.py)
- [src/server/api/memobase_server/connectors.py](src/server/api/memobase_server/connectors.py)
- [src/server/api/memobase_server/controllers/buffer.py](src/server/api/memobase_server/controllers/buffer.py)
- [src/server/api/memobase_server/controllers/buffer_background.py](src/server/api/memobase_server/controllers/buffer_background.py)
- [src/server/api/memobase_server/llms/__init__.py](src/server/api/memobase_server/llms/__init__.py)
- [src/server/api/memobase_server/struct_logger.py](src/server/api/memobase_server/struct_logger.py)
- [src/server/api/pyproject.toml](src/server/api/pyproject.toml)
- [src/server/api/uv.lock](src/server/api/uv.lock)

</details>



The buffer system manages asynchronous processing of user data blobs to optimize LLM token usage and improve system performance. This page documents the buffering mechanism, Redis-backed queue system, and background worker architecture.

For information about blob types and serialization, see [Blob Types](#5.3). For LLM processing operations that consume buffered data, see [Memory Processing Pipeline](#3.4).

## Purpose and Architecture Overview

The buffer system accumulates incoming data blobs (chat messages, documents, summaries) before processing them through LLM-powered extraction pipelines. This batching approach reduces LLM API calls by accumulating multiple small interactions into a single processing window.

**Key Design Principles:**
- **Token-based capacity management**: Buffers flush when accumulated token size exceeds `CONFIG.max_chat_blob_buffer_token_size` [src/server/api/memobase_server/controllers/buffer.py:85-86]().
- **Status-driven workflow**: Each buffer entry transitions through states: `idle` → `processing` → `done` or `failed` [src/server/api/memobase_server/controllers/buffer.py:157-210]().
- **Background processing**: A Redis-backed queue system with distributed locking ensures reliable processing without blocking API responses [src/server/api/memobase_server/controllers/buffer_background.py:74-92]().
- **Per-user isolation**: Buffers are scoped by `user_id`, `project_id`, and `blob_type` [src/server/api/memobase_server/controllers/buffer.py:106-110]().

Sources: [src/server/api/memobase_server/controllers/buffer.py:1-114](), [src/server/api/memobase_server/controllers/buffer_background.py:1-110]()

## BufferZone Data Model

### Database Schema and Status States

The `BufferZone` table serves as the central staging area for unprocessed blobs.

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key [src/server/api/memobase_server/models/database.py]() |
| `user_id` | String | User identifier [src/server/api/memobase_server/controllers/buffer.py:38]() |
| `project_id` | String | Project identifier [src/server/api/memobase_server/controllers/buffer.py:42]() |
| `blob_id` | String | Foreign key to `GeneralBlob.id` [src/server/api/memobase_server/controllers/buffer.py:39]() |
| `blob_type` | String | Type: "chat", "doc", or "summary" [src/server/api/memobase_server/controllers/buffer.py:40]() |
| `token_size` | Integer | Token count for this blob [src/server/api/memobase_server/controllers/buffer.py:41]() |
| `status` | String | Current processing status (`idle`, `processing`, `done`, `failed`) [src/server/api/memobase_server/env.py]() |

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> idle: "insert_blob_to_buffer"
    idle --> processing: "flush_buffer_by_ids"
    processing --> done: "Processing success"
    processing --> failed: "Processing error"
    
    note right of idle
        Status: BufferStatus.idle
        Buffer awaits processing
    end note
    
    note right of processing
        Status: BufferStatus.processing
        LLM extraction in progress
    end note
```

Sources: [src/server/api/memobase_server/controllers/buffer.py:33-47](), [src/server/api/memobase_server/controllers/buffer.py:157-210]()

## Buffer Insertion Flow

### API Entry Point and Auto-Flush

When a blob is inserted via `insert_blob_to_buffer`, the system calculates its token size and persists it to the `BufferZone` table [src/server/api/memobase_server/controllers/buffer.py:33-47](). Immediately after, `detect_buffer_full_or_not` checks if the total idle token size for that user exceeds the configured threshold [src/server/api/memobase_server/controllers/buffer.py:66-94]().

```mermaid
sequenceDiagram
    participant C as "Client SDK"
    participant API as "POST /api/v1/blobs/insert"
    participant BC as "controllers.blob.insert_blob"
    participant BFC as "controllers.buffer.insert_blob_to_buffer"
    participant DB as "PostgreSQL (BufferZone)"
    participant DET as "detect_buffer_full_or_not"
    participant BG as "flush_buffer_by_ids_in_background"
    
    C->>API: "Insert ChatBlob"
    API->>BC: "blob_data"
    BC->>DB: "Insert GeneralBlob"
    BC->>BFC: "blob_id, blob_data"
    BFC->>DB: "INSERT BufferZone (status=idle)"
    BC->>DET: "Check if buffer full"
    DET->>DB: "SUM(token_size) WHERE status=idle"
    alt "token_size > CONFIG.max_chat_blob_buffer_token_size"
        DET->>BG: "Auto-flush triggered"
        BG->>BG: "Enqueue to Redis"
    end
    API-->>C: "Response with blob_id"
```

Sources: [src/server/api/memobase_server/controllers/buffer.py:33-94](), [src/server/api/memobase_server/api_layer/middleware.py:37-38]()

## Buffer Flush Process

### Synchronous Flush Operation

The core flush operation in `flush_buffer_by_ids` retrieves the blobs and delegates them to the appropriate processor defined in `BLOBS_PROCESS` [src/server/api/memobase_server/controllers/buffer.py:190]().

```mermaid
flowchart TD
    A["flush_buffer_by_ids"] --> B["Acquire DB Session"]
    B --> C["JOIN BufferZone with GeneralBlob"]
    C --> D["Filter by buffer_ids, status, user_id"]
    D --> E["UPDATE status='processing'"]
    E --> F["session.commit()"]
    
    F --> G["Pack blobs from joined data"]
    G --> H["BLOBS_PROCESS[blob_type]"]
    
    H --> I{"Processing<br/>successful?"}
    I -->|"Yes"| J["UPDATE status='done'"]
    I -->|"No"| K["UPDATE status='failed'"]
    
    J --> L["session.commit()"]
    K --> L
```

### Data Retrieval Optimization

The system uses a JOIN query to fetch both the buffer metadata and the actual blob content in a single database round-trip [src/server/api/memobase_server/controllers/buffer.py:135-156](). This prevents N+1 query issues when processing batches of blobs.

Sources: [src/server/api/memobase_server/controllers/buffer.py:117-210]()

## Background Processing with Redis

### Distributed Lock and Queue Architecture

Memobase uses Redis to manage background tasks. When a flush is triggered in the background, buffer IDs are packed into a string and pushed to a Redis list [src/server/api/memobase_server/controllers/buffer_background.py:78-82]().

```mermaid
graph TB
    subgraph "Redis Keys"
        LOCK["memobase:user_lock:[PROJECT_ID]:[scope]:[project_id]:[user_id]"]
        QUEUE["memobase:user_buffer_queue:[PROJECT_ID]:[scope]:[project_id]:[user_id]"]
    end
    
    subgraph "Background Worker Entities"
        FBG["flush_buffer_by_ids_in_background"]
        FBR["flush_buffer_background_running"]
        REDIS_CLIENT["get_redis_client()"]
    end
    
    FBG --> QUEUE
    FBG --> FBR
    
    FBR --> LOCK
    FBR --> REDIS_CLIENT
    REDIS_CLIENT --> QUEUE
```

### Distributed Locking and Safeguards

The background runner `flush_buffer_background_running` implements a distributed lock using `SET NX` to ensure only one worker processes a specific user's buffer at a time [src/server/api/memobase_server/controllers/buffer_background.py:123-124]().

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `asleep_waiting_s` | 0.1s | Interval between queue polls [src/server/api/memobase_server/controllers/buffer_background.py:105]() |
| `max_iterations` | 200 | Limit on tasks per run to prevent runaway processes [src/server/api/memobase_server/controllers/buffer_background.py:106]() |
| `process_interval_s` | 300s | Lock expiration and renewal interval [src/server/api/memobase_server/controllers/buffer_background.py:107]() |
| `max_processing_time_s`| 900s | Maximum total runtime for the worker [src/server/api/memobase_server/controllers/buffer_background.py:108]() |

Sources: [src/server/api/memobase_server/controllers/buffer_background.py:101-200](), [src/server/api/memobase_server/connectors.py:99-103]()

## Error Handling and Monitoring

### Database Connection Pool

The system monitors the SQLAlchemy connection pool status during buffer operations. If utilization exceeds 80%, a warning is logged [src/server/api/memobase_server/connectors.py:126-133]().

```python
# From connectors.py:106-120
def get_pool_status() -> dict:
    pool = DB_ENGINE.pool
    return {
        "size": pool.size(),
        "checked_out": pool.checkedout(),
        "utilization_percent": ...
    }
```

### Health Checks

The system provides health check utilities for both PostgreSQL and Redis to ensure the async pipeline is operational [src/server/api/memobase_server/connectors.py:65-84]().

| Function | File | Purpose |
|----------|------|---------|
| `db_health_check` | `connectors.py` | Verifies DB_ENGINE connectivity [src/server/api/memobase_server/connectors.py:65]() |
| `redis_health_check`| `connectors.py` | Pings REDIS_POOL [src/server/api/memobase_server/connectors.py:76]() |

Sources: [src/server/api/memobase_server/connectors.py:65-133](), [src/server/api/memobase_server/api_layer/chore.py:11-23]()

---

# Page: Memory Processing Pipeline

# Memory Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/controllers/billing.py](src/server/api/memobase_server/controllers/billing.py)
- [src/server/api/memobase_server/controllers/modal/__init__.py](src/server/api/memobase_server/controllers/modal/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py](src/server/api/memobase_server/controllers/modal/chat/entry_summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/modal/summary/__init__.py](src/server/api/memobase_server/controllers/modal/summary/__init__.py)
- [src/server/api/memobase_server/controllers/post_process/profile.py](src/server/api/memobase_server/controllers/post_process/profile.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/models/blob.py](src/server/api/memobase_server/models/blob.py)
- [src/server/api/memobase_server/prompts/pick_related_profiles.py](src/server/api/memobase_server/prompts/pick_related_profiles.py)
- [src/server/api/memobase_server/prompts/summary_entry_chats.py](src/server/api/memobase_server/prompts/summary_entry_chats.py)
- [src/server/api/memobase_server/prompts/zh_summary_entry_chats.py](src/server/api/memobase_server/prompts/zh_summary_entry_chats.py)
- [src/server/api/tests/conftest.py](src/server/api/tests/conftest.py)
- [src/server/api/tests/test_summary_modal.py](src/server/api/tests/test_summary_modal.py)

</details>



## Purpose and Scope

The Memory Processing Pipeline is the core data transformation layer that converts raw conversation data (blobs) into structured user memory consisting of **profiles** and **events**. This pipeline executes when buffers are flushed, orchestrating multiple LLM stages to extract facts, merge information, organize profiles, and generate semantic metadata.

This page covers the end-to-end processing flow from blob ingestion to database persistence.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-119](), [src/server/api/memobase_server/env.py:59-63]()

---

## Pipeline Architecture Overview

The processing pipeline consists of three primary phases executed in sequence:

| Phase | Primary Functions | Output |
|-------|------------------|--------|
| **Entry Summarization** | `entry_chat_summary` | User memo string |
| **Parallel Processing** | `process_profile_res`, `process_event_res` | Profile changes, event tags |
| **Database Persistence** | `handle_session_event`, `handle_user_profile_db` | Stored profiles and events |

**Entry Point:** The pipeline is triggered by the `process_blobs` function which receives a list of `Blob` objects for a specific user.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-41](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:75-82]()

---

## Complete Pipeline Flow

The following diagram bridges the high-level logic with specific code entities responsible for each stage.

```mermaid
sequenceDiagram
    participant API as "API Layer"
    participant PB as "process_blobs"
    participant ES as "entry_chat_summary"
    participant PP as "process_profile_res"
    participant PE as "process_event_res"
    participant DB as "Database / Models"
    
    API->>PB: "Flush buffer with blobs[]"
    
    Note over PB: "Phase 1: Preparation"
    PB->>PB: "truncate_chat_blobs()"
    PB->>PB: "get_project_profile_config()"
    PB->>PB: "get_user_profiles()"
    
    PB->>ES: "entry_chat_summary(blobs)"
    Note right of ES: "LLM: summary_entry_chats"
    ES-->>PB: "user_memo_str"
    
    Note over PB: "Phase 2: Parallel Processing"
    par "Profile and Event Processing"
        PB->>PP: "process_profile_res(memo)"
        Note over PP: "extract → merge → organize → summary"
        PP-->>PB: "intermediate_profile, delta_profile_data"
    and
        PB->>PE: "process_event_res(memo)"
        Note over PE: "tag_event()"
        PE-->>PB: "event_tags"
    end
    
    Note over PB: "Phase 3: Persistence"
    PB->>DB: "handle_session_event()"
    Note right of DB: "Calls append_user_event"
    DB-->>PB: "event_id"
    
    PB->>DB: "handle_user_profile_db()"
    Note right of DB: "Calls add_update_delete_user_profiles"
    DB-->>PB: "profile_ids"
    
    PB-->>API: "ChatModalResponse"
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-119](), [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-61]()

---

## Phase 1: Entry Summarization

### Truncation and Validation

Before processing, blobs are truncated to fit within the token budget defined by `CONFIG.max_chat_blob_buffer_process_token_size` (default: 16384 tokens). The `truncate_chat_blobs` function processes blobs in reverse chronological order.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:23-35](), [src/server/api/memobase_server/env.py:87-87]()

### Entry Chat Summary Generation

The `entry_chat_summary` function converts chat blobs into a structured memo string. This serves as the primary input for downstream extraction. It utilizes the `summary_entry_chats` prompt (or `zh_summary_entry_chats` for Chinese) to extract a clean list of events and info.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-61](), [src/server/api/memobase_server/prompts/summary_entry_chats.py:6-68]()

---

## Phase 2: Profile Processing

Profile processing transforms the memo string into structured user profiles through four sequential stages:

```mermaid
graph TD
    Memo["user_memo_str"] --> Extract["extract_topics()"]
    Extract --> ExtractOut["fact_contents[]<br/>fact_attributes[]"]
    ExtractOut --> Merge["merge_or_valid_new_memos()"]
    Merge --> MergeOut["MergeAddResult<br/>{add, update, delete}"]
    MergeOut --> OrgCheck{"Profile count ><br/>max_profile_subtopics?"}
    OrgCheck -->|Yes| Organize["organize_profiles()"]
    OrgCheck -->|No| Summary["re_summary()"]
    Organize --> Summary
    Summary --> Final["Final profile changes"]
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:121-183]()

### Stage 1: Topic Extraction

The `extract_topics` function uses an LLM to identify facts from the memo string and structure them into `topic`/`sub_topic`/`memo` format.

1.  **Context Packing**: Existing profiles are packed into the prompt to provide context and prevent redundancy.
2.  **LLM Extraction**: Calls `llm_complete` with the `extract` prompt.
3.  **Attribute Unification**: Normalizes topic and subtopic names using `attribute_unify`.
4.  **Strict Mode**: If `profile_strict_mode` is enabled, facts not matching the project's predefined topics are filtered out.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/env.py:117-118]()

### Stage 2: Profile Merging

The system validates and integrates extracted facts with existing profiles. Memobase primarily uses `merge_yolo.py` (imported as `merge_or_valid_new_memos`) for batch validation, which is more token-efficient than individual validation.

**Merge Actions**:
*   **UPDATE**: Replaces the content of an existing profile.
*   **APPEND**: Concatenates new information to an existing profile.
*   **ABORT**: Discards the fact if it's redundant or invalid.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:15-15](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:15-56](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:132-184]()

### Stage 3: Profile Organization

When a single topic accumulates too many sub-topics (exceeding `CONFIG.max_profile_subtopics`), `organize_profiles` is triggered.

*   **Logic**: It groups existing profiles by topic and uses an LLM to consolidate multiple sub-topics into a more concise set (target size: `max_profile_subtopics // 2 + 1`).
*   **Deduplication**: Merges any overlapping content after reorganization.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-58](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:126-137]()

### Stage 4: Profile Re-Summary

The `re_summary` function ensures individual profile strings do not exceed `CONFIG.max_pre_profile_token_size` (default: 128). If a profile is too long, it triggers an LLM call to summarize the content while retaining key information.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/summary.py:12-26](), [src/server/api/memobase_server/controllers/modal/chat/summary.py:29-53]()

---

## Phase 3: Event Processing

### Event Tagging

While profiles are being processed, `process_event_res` calls `tag_event` to classify the current session.

*   **Function**: `tag_event` uses the LLM to assign values to tags defined in the project configuration (e.g., "emotion", "goal").
*   **Theme Requirement**: It respects the `event_theme_requirement` from the configuration to focus the summary on specific user aspects.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:185-201](), [src/server/api/memobase_server/env.py:114-116]()

---

## Phase 4: Database Persistence

The final stage involves persisting the structured data into the database.

| Entity | Function | Role |
|--------|----------|------|
| **UserEvent** | `handle_session_event` | Stores the event memo, tags, and the `profile_delta`. |
| **UserProfile** | `handle_user_profile_db` | Executes `add`, `update`, and `delete` operations on `UserProfile` records. |

**Cache Invalidation**: After successful database persistence, `refresh_user_profile_cache` is called to clear the user's profile cache in Redis, ensuring subsequent context generation uses the latest data.

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:204-223](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:226-245](), [src/server/api/memobase_server/controllers/profile.py:226-316]()

---

## Performance and Billing

Every LLM operation within the pipeline is tracked for billing purposes. The `llm_complete` function records input and output tokens, which are then processed by `project_cost_token_billing`.

*   **Input Tokens**: Tracked via `TelemetryKeyName.llm_input_tokens`.
*   **Output Tokens**: Tracked via `TelemetryKeyName.llm_output_tokens`.
*   **Limits**: Project status (e.g., `active`, `pro`) determines the monthly token limit.

**Sources:** [src/server/api/memobase_server/controllers/billing.py:108-116](), [src/server/api/memobase_server/env.py:43-47]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [src/server/api/memobase_server/auth/__init__.py](src/server/api/memobase_server/auth/__init__.py)
- [src/server/api/memobase_server/auth/token.py](src/server/api/memobase_server/auth/token.py)
- [src/server/api/memobase_server/connectors.py](src/server/api/memobase_server/connectors.py)
- [src/server/api/memobase_server/controllers/buffer.py](src/server/api/memobase_server/controllers/buffer.py)
- [src/server/api/memobase_server/controllers/buffer_background.py](src/server/api/memobase_server/controllers/buffer_background.py)
- [src/server/api/memobase_server/controllers/project.py](src/server/api/memobase_server/controllers/project.py)
- [src/server/api/memobase_server/llms/__init__.py](src/server/api/memobase_server/llms/__init__.py)
- [src/server/api/memobase_server/llms/utils.py](src/server/api/memobase_server/llms/utils.py)
- [src/server/api/memobase_server/telemetry/__init__.py](src/server/api/memobase_server/telemetry/__init__.py)
- [src/server/api/memobase_server/telemetry/capture_key.py](src/server/api/memobase_server/telemetry/capture_key.py)
- [src/server/api/memobase_server/telemetry/open_telemetry.py](src/server/api/memobase_server/telemetry/open_telemetry.py)

</details>



## Purpose and Scope

This document describes the Large Language Model (LLM) integration layer in Memobase, which provides a unified interface for all LLM-powered operations including profile extraction, merging, event summarization, and tagging. The LLM integration handles provider abstraction, token billing, telemetry collection, and health monitoring.

For information about the prompt system and specific LLM operations (extract, merge, organize), see [Prompt System and LLM Operations](#6). For embedding services (used for event search), see [Event Management](#3.7) and [Embedding Service Configuration](#8.4).

## Architecture Overview

Memobase abstracts LLM provider interactions through a factory pattern, supporting multiple providers with consistent interfaces for token tracking, billing, and telemetry.

```mermaid
graph TB
    subgraph "LLM Operations Layer"
        EXTRACT["extract_profile<br/>controllers.modal.chat"]
        MERGE["merge_profile<br/>controllers.modal.chat"]
        ORGANIZE["organize_profile<br/>controllers.modal.chat"]
        EVENT_TAG["event_tagging<br/>controllers.modal.chat"]
        EVENT_SUM["event_summary<br/>controllers.modal.chat"]
    end
    
    subgraph "Unified LLM Interface"
        LLM_COMPLETE["llm_complete()<br/>llms/__init__.py"]
        TOKEN_TRACK["Token Tracking<br/>get_encoded_tokens()"]
        BILLING["project_cost_token_billing()<br/>controllers.billing"]
        TELEMETRY["telemetry_manager<br/>Metrics collection"]
    end
    
    subgraph "Provider Factory"
        FACTORY["FACTORIES dict<br/>{'openai': openai_complete,<br/>'doubao_cache': doubao_cache_complete}"]
        OPENAI["openai_complete<br/>openai_model_llm.py"]
        DOUBAO["doubao_cache_complete<br/>doubao_cache_llm.py"]
    end
    
    subgraph "Configuration"
        CONFIG_LLM["CONFIG.llm_style<br/>CONFIG.best_llm_model<br/>CONFIG.llm_api_key<br/>CONFIG.llm_base_url"]
    end
    
    subgraph "External Services"
        OPENAI_API["OpenAI API<br/>GPT models"]
        DOUBAO_API["Doubao API<br/>Chinese LLM"]
    end
    
    EXTRACT --> LLM_COMPLETE
    MERGE --> LLM_COMPLETE
    ORGANIZE --> LLM_COMPLETE
    EVENT_TAG --> LLM_COMPLETE
    EVENT_SUM --> LLM_COMPLETE
    
    LLM_COMPLETE --> TOKEN_TRACK
    LLM_COMPLETE --> FACTORY
    LLM_COMPLETE --> BILLING
    LLM_COMPLETE --> TELEMETRY
    
    FACTORY --> OPENAI
    FACTORY --> DOUBAO
    
    CONFIG_LLM --> FACTORY
    
    OPENAI --> OPENAI_API
    DOUBAO --> DOUBAO_API
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:1-99](), [src/server/api/memobase_server/llms/utils.py:1-33]()

## The llm_complete Function

The `llm_complete()` function is the central interface for all LLM operations in Memobase. It provides a unified API that abstracts provider-specific details while handling token tracking, billing, and telemetry.

### Function Signature

```python
async def llm_complete(
    project_id,
    prompt,
    system_prompt=None,
    history_messages=[],
    json_mode=False,
    model=None,
    max_tokens=1024,
    **kwargs,
) -> Promise[str | dict]
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:20-29]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_id` | `str` | Project identifier for billing and telemetry tracking |
| `prompt` | `str` | Main user prompt or instruction |
| `system_prompt` | `str` | Optional system-level instruction (role definition) |
| `history_messages` | `list[dict]` | Conversation history in OpenAI format |
| `json_mode` | `bool` | Enable structured JSON output mode |
| `model` | `str` | Override default model (uses `CONFIG.best_llm_model` if None) |
| `max_tokens` | `int` | Maximum tokens to generate (default: 1024) |
| `**kwargs` | `dict` | Additional provider-specific parameters (e.g., `prompt_id`) |

**Sources:** [src/server/api/memobase_server/llms/__init__.py:20-30]()

### Execution Flow

```mermaid
graph TB
    START["llm_complete() called"]
    MODEL_SELECT["Select model<br/>model or CONFIG.best_llm_model"]
    JSON_CHECK{"json_mode?"}
    SET_JSON["Set response_format<br/>{'type': 'json_object'}"]
    
    FACTORY_CALL["Call FACTORIES[CONFIG.llm_style]<br/>with params"]
    
    ERROR_CHECK{"Exception?"}
    ERROR_RETURN["Return Promise.reject<br/>CODE.SERVICE_UNAVAILABLE"]
    
    TOKEN_COUNT["Count tokens<br/>get_encoded_tokens()"]
    
    BILLING["project_cost_token_billing()<br/>async task"]
    
    TELEMETRY["Record metrics<br/>LLM_TOKENS_INPUT<br/>LLM_TOKENS_OUTPUT<br/>LLM_INVOCATIONS<br/>LLM_LATENCY_MS"]
    
    JSON_MODE_CHECK{"json_mode?"}
    PARSE_JSON["convert_response_to_json()"]
    PARSE_CHECK{"Parse success?"}
    PARSE_ERROR["Return Promise.reject<br/>UNPROCESSABLE_ENTITY"]
    SUCCESS["Return Promise.resolve<br/>with results"]
    
    START --> MODEL_SELECT
    MODEL_SELECT --> JSON_CHECK
    JSON_CHECK -->|Yes| SET_JSON
    JSON_CHECK -->|No| FACTORY_CALL
    SET_JSON --> FACTORY_CALL
    
    FACTORY_CALL --> ERROR_CHECK
    ERROR_CHECK -->|Yes| ERROR_RETURN
    ERROR_CHECK -->|No| TOKEN_COUNT
    
    TOKEN_COUNT --> BILLING
    BILLING --> TELEMETRY
    
    TELEMETRY --> JSON_MODE_CHECK
    JSON_MODE_CHECK -->|No| SUCCESS
    JSON_MODE_CHECK -->|Yes| PARSE_JSON
    
    PARSE_JSON --> PARSE_CHECK
    PARSE_CHECK -->|No| PARSE_ERROR
    PARSE_CHECK -->|Yes| SUCCESS
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:31-89]()

### Token Tracking Implementation

Token tracking occurs after the LLM call completes. The system counts both input and output tokens using the `get_encoded_tokens()` utility function.

```python
# Input tokens include: prompt + system_prompt + history_messages
in_tokens = len(
    get_encoded_tokens(
        prompt
        + (system_prompt or "")
        + "\n".join([m["content"] for m in history_messages])
    )
)
# Output tokens from LLM response
out_tokens = len(get_encoded_tokens(results))
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:48-55](), [src/server/api/memobase_server/utils.py]()

## Token Billing and Cost Management

Memobase tracks token usage for billing purposes through the `project_cost_token_billing()` function, which is called asynchronously to avoid blocking LLM operations.

```mermaid
graph LR
    LLM_CALL["llm_complete()"]
    COUNT_TOKENS["Count tokens<br/>in_tokens + out_tokens"]
    ASYNC_TASK["asyncio.create_task()"]
    BILLING_FUNC["project_cost_token_billing()<br/>project_id, in_tokens, out_tokens"]
    DB_UPDATE["Update billing records<br/>in database"]
    
    LLM_CALL --> COUNT_TOKENS
    COUNT_TOKENS --> ASYNC_TASK
    ASYNC_TASK --> BILLING_FUNC
    BILLING_FUNC --> DB_UPDATE
```

The billing call is non-blocking to prevent database operations from slowing down LLM responses:

```python
# Non-blocking billing update
asyncio.create_task(project_cost_token_billing(project_id, in_tokens, out_tokens))
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:57-58](), [src/server/api/memobase_server/controllers/billing.py]()

## Telemetry and Monitoring

The LLM integration collects four key metrics for each operation using the `telemetry_manager`, enabling performance monitoring and usage analytics via OpenTelemetry and Prometheus.

### Metrics Collection

| Metric | Type | Purpose |
|--------|------|---------|
| `LLM_TOKENS_INPUT` | Counter | Track input token consumption |
| `LLM_TOKENS_OUTPUT` | Counter | Track output token generation |
| `LLM_INVOCATIONS` | Counter | Count total LLM API calls |
| `LLM_LATENCY_MS` | Histogram | Measure response latency in milliseconds |

All metrics are tagged with `project_id` for per-project analytics:

```python
telemetry_manager.increment_counter_metric(
    CounterMetricName.LLM_TOKENS_INPUT,
    in_tokens,
    {"project_id": project_id},
)
telemetry_manager.increment_counter_metric(
    CounterMetricName.LLM_TOKENS_OUTPUT,
    out_tokens,
    {"project_id": project_id},
)
telemetry_manager.increment_counter_metric(
    CounterMetricName.LLM_INVOCATIONS,
    1,
    {"project_id": project_id},
)
telemetry_manager.record_histogram_metric(
    HistogramMetricName.LLM_LATENCY_MS,
    latency,
    {"project_id": project_id},
)
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:60-79](), [src/server/api/memobase_server/telemetry/open_telemetry.py:30-96]()

## Provider Factory Pattern

Memobase uses a factory pattern to support multiple LLM providers through a unified interface. The factory is a simple dictionary mapping provider names to implementation functions.

### Factory Registration

```python
FACTORIES = {
    "openai": openai_complete, 
    "doubao_cache": doubao_cache_complete
}
assert CONFIG.llm_style in FACTORIES, f"Unsupported LLM style: {CONFIG.llm_style}"
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:12-16]()

### Provider Selection

The active provider is determined by `CONFIG.llm_style` from the configuration file. The factory validates this configuration at startup.

```python
results = await FACTORIES[CONFIG.llm_style](
    use_model,
    prompt,
    system_prompt=system_prompt,
    history_messages=history_messages,
    max_tokens=max_tokens,
    **kwargs,
)
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:35-42]()

## LLM Provider Implementations

### OpenAI Provider

The OpenAI provider (`openai_complete`) supports any OpenAI-compatible API. The `get_openai_async_client_instance` helper ensures a singleton `AsyncOpenAI` client is used.

Configuration is controlled via `CONFIG.llm_base_url` and `CONFIG.llm_api_key`.

**Sources:** [src/server/api/memobase_server/llms/openai_model_llm.py](), [src/server/api/memobase_server/llms/utils.py:9-18]()

### Doubao Provider

The Doubao provider (`doubao_cache_complete`) is optimized for Chinese language models and includes caching capabilities specific to the Doubao API via the `AsyncArk` client.

**Sources:** [src/server/api/memobase_server/llms/doubao_cache_llm.py](), [src/server/api/memobase_server/llms/utils.py:21-26]()

## Configuration Reference

### Required Configuration

| Config Key | Environment Variable | Description |
|------------|---------------------|-------------|
| `llm_style` | `MEMOBASE_LLM_STYLE` | Provider name (e.g., "openai", "doubao_cache") |
| `llm_api_key` | `MEMOBASE_LLM_API_KEY` | API key for LLM provider |
| `llm_base_url` | `MEMOBASE_LLM_BASE_URL` | Base URL for LLM API endpoint |
| `best_llm_model` | `MEMOBASE_BEST_LLM_MODEL` | Default model name (e.g., "gpt-4o") |

**Sources:** [src/server/api/memobase_server/env.py](), [src/server/api/memobase_server/llms/__init__.py:5-16]()

## JSON Mode and Response Parsing

When `json_mode=True`, the LLM is instructed to return structured JSON output. The system attempts to parse this response using `convert_response_to_json()` and handles malformed JSON gracefully.

```mermaid
graph TB
    JSON_MODE["json_mode=True"]
    SET_FORMAT["Set response_format<br/>{'type': 'json_object'}"]
    LLM_CALL["LLM API call"]
    RESPONSE["Raw response string"]
    
    PARSE["convert_response_to_json()"]
    PARSE_CHECK{"Parse success?"}
    
    ERROR["Return Promise.reject<br/>UNPROCESSABLE_ENTITY"]
    SUCCESS["Return Promise.resolve<br/>with parsed dict"]
    
    JSON_MODE --> SET_FORMAT
    SET_FORMAT --> LLM_CALL
    LLM_CALL --> RESPONSE
    RESPONSE --> PARSE
    
    PARSE --> PARSE_CHECK
    PARSE_CHECK -->|Yes| SUCCESS
    PARSE_CHECK -->|No| ERROR
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:81-89](), [src/server/api/memobase_server/prompts/utils.py:3]()

## Health Checks and Sanity Testing

### LLM Sanity Check

On startup, Memobase performs a sanity check to validate LLM connectivity and configuration:

```python
async def llm_sanity_check():
    r = await llm_complete(
        DEFAULT_PROJECT_ID, "Test", max_tokens=16, prompt_id="__test__"
    )
    if not r.ok():
        raise ValueError(f"LLM sanity check failed: {r.msg()}")
    LOG.info("LLM sanity check passed")
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:92-98]()

## Error Handling and Resilience

The `llm_complete()` function wraps all provider calls in try-catch blocks and utilizes a `Promise` pattern for consistent error handling across the codebase.

```python
try:
    # ... execution ...
except Exception as e:
    LOG.error(f"Error in llm_complete: {e}")
    return Promise.reject(CODE.SERVICE_UNAVAILABLE, f"Error in llm_complete: {e}")
```

**Sources:** [src/server/api/memobase_server/llms/__init__.py:33-46](), [src/server/api/memobase_server/models/utils.py:7]()

## Integration with Buffer System

The LLM integration is invoked primarily through the buffer flush process. The `flush_buffer_by_ids` function in the buffer controller triggers the processing of accumulated blobs.

```mermaid
graph TB
    subgraph "Buffer Control"
        BUFFER_ZONE["BufferZone (DB Table)"]
        FLUSH_IDS["flush_buffer_by_ids<br/>controllers.buffer"]
    end
    
    subgraph "Processing Pipeline"
        BLOBS_PROC["BLOBS_PROCESS mapping<br/>controllers.modal"]
        LLM_CALL["llm_complete<br/>llms/__init__.py"]
    end
    
    BUFFER_ZONE --> FLUSH_IDS
    FLUSH_IDS --> BLOBS_PROC
    BLOBS_PROC --> LLM_CALL
```

**Sources:** [src/server/api/memobase_server/controllers/buffer.py:117-190](), [src/server/api/memobase_server/controllers/buffer_background.py:40-92]()

---

# Page: Profile Management

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/api_layer/blob.py](src/server/api/memobase_server/api_layer/blob.py)
- [src/server/api/memobase_server/api_layer/buffer.py](src/server/api/memobase_server/api_layer/buffer.py)
- [src/server/api/memobase_server/api_layer/profile.py](src/server/api/memobase_server/api_layer/profile.py)
- [src/server/api/memobase_server/api_layer/roleplay.py](src/server/api/memobase_server/api_layer/roleplay.py)
- [src/server/api/memobase_server/api_layer/user.py](src/server/api/memobase_server/api_layer/user.py)
- [src/server/api/memobase_server/controllers/billing.py](src/server/api/memobase_server/controllers/billing.py)
- [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py](src/server/api/memobase_server/controllers/modal/chat/entry_summary.py)
- [src/server/api/memobase_server/controllers/post_process/profile.py](src/server/api/memobase_server/controllers/post_process/profile.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/pick_related_profiles.py](src/server/api/memobase_server/prompts/pick_related_profiles.py)
- [src/server/api/memobase_server/prompts/summary_entry_chats.py](src/server/api/memobase_server/prompts/summary_entry_chats.py)
- [src/server/api/memobase_server/prompts/zh_summary_entry_chats.py](src/server/api/memobase_server/prompts/zh_summary_entry_chats.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document describes the profile management subsystem in Memobase, which handles the storage, retrieval, and processing of user memory profiles. Profiles store structured facts about users in a hierarchical topic/subtopic format (e.g., `basic_info::name::Alice`). This page covers the data model, CRUD operations, caching strategy, truncation/filtering mechanisms, and the processing pipeline that creates and maintains profiles.

---

## Profile Data Model

Profiles follow a hierarchical structure with three key components:

| Component | Description | Example |
|-----------|-------------|---------|
| **topic** | Top-level category | `basic_info`, `interest`, `education`, `work` |
| **sub_topic** | Specific attribute within topic | `name`, `age`, `foods`, `level` |
| **content** | Actual profile value | `"Alice"`, `"25 years old"`, `"Chinese food"` |

The full profile representation in code uses this pattern: `{topic}::{sub_topic}: {content}` [src/server/api/memobase_server/controllers/profile.py:66-66]().

**Data Models:**

```mermaid
classDiagram
    class UserProfile {
        +UUID id
        +UUID user_id
        +UUID project_id
        +str content
        +dict attributes
        +datetime created_at
        +datetime updated_at
    }
    
    class ProfileData {
        +UUID id
        +str content
        +datetime created_at
        +datetime updated_at
        +dict attributes
    }
    
    class ProfileAttributes {
        +str topic
        +str sub_topic
    }
    
    class AIUserProfile {
        +str topic
        +str sub_topic
        +str memo
    }
    
    UserProfile --> ProfileAttributes : contains
    ProfileData --> ProfileAttributes : contains
    AIUserProfile --> ProfileAttributes : contains
```

**Sources:** [src/server/api/memobase_server/models/response.py:34-83](), [src/server/api/memobase_server/models/database.py]()

---

## Profile Storage and Caching

### Database Storage

Profiles are stored in the `UserProfile` table. The system uses SQLAlchemy for ORM mapping, and controllers interact with the DB via the `Session` object [src/server/api/memobase_server/controllers/profile.py:92-92]().

**Storage Architecture:**

```mermaid
graph TB
    subgraph "Database Layer"
        UP["UserProfile Table<br/>id, user_id, project_id<br/>content, attributes<br/>created_at, updated_at"]
    end
    
    subgraph "Cache Layer"
        Redis["Redis Cache<br/>key: user_profiles::{project_id}::{user_id}<br/>TTL: CONFIG.cache_user_profiles_ttl"]
    end
    
    subgraph "Controller Layer"
        GUP["get_user_profiles"]
        RAPC["refresh_user_profile_cache"]
    end
    
    GUP --> Redis
    Redis -->|miss| UP
    UP -->|set| Redis
    RAPC -->|delete| Redis
```

### Caching Strategy

Profiles are cached in Redis with key format `user_profiles::{project_id}::{user_id}` [src/server/api/memobase_server/controllers/profile.py:78-78]().

- **TTL**: Configurable via `CONFIG.cache_user_profiles_ttl` [src/server/api/memobase_server/controllers/profile.py:115-115]().
- **Storage Format**: Serialized `UserProfilesData` model as JSON [src/server/api/memobase_server/controllers/profile.py:114-114]().
- **Invalidation**: Explicit deletion via `refresh_user_profile_cache` on any profile modification [src/server/api/memobase_server/controllers/profile.py:146-146]().

**Sources:** [src/server/api/memobase_server/controllers/profile.py:75-117](), [src/server/api/memobase_server/controllers/profile.py:146-146]()

---

## Profile CRUD Operations

### Core Operations

The profile controller provides primary operations for manual and automated profile management:

| Function | Purpose | Key Behavior |
|----------|---------|--------------|
| `get_user_profiles` | Retrieve all profiles for a user | Checks Redis first, then DB; sorts by `updated_at DESC` [src/server/api/memobase_server/controllers/profile.py:75-117]() |
| `add_user_profiles` | Create new profiles | Validates `ProfileAttributes`, commits to DB, refreshes cache [src/server/api/memobase_server/controllers/profile.py:120-147]() |
| `update_user_profiles` | Modify existing profiles | Updates content/attributes, refreshes cache [src/server/api/memobase_server/controllers/profile.py:150-184]() |
| `delete_user_profile` | Remove single profile | Deletes from DB by ID, refreshes cache [src/server/api/memobase_server/controllers/profile.py:187-200]() |

### API Layer Integration

The API layer (`memobase_server.api_layer.profile`) wraps these controllers and handles request parsing. For example, `add_user_profile` extracts the `project_id` from the request state before calling the controller [src/server/api/memobase_server/api_layer/profile.py:112-128]().

**Sources:** [src/server/api/memobase_server/controllers/profile.py:120-200](), [src/server/api/memobase_server/api_layer/profile.py:83-128]()

---

## Profile Truncation and Filtering

The `truncate_profiles` function provides logic to filter and limit profiles for LLM context optimization [src/server/api/memobase_server/controllers/profile.py:10-72]().

### Filtering Flow

```mermaid
graph TD
    Input["truncate_profiles<br/>(profiles, params)"]
    
    Input --> Sort["Sort by updated_at DESC"]
    Sort --> PreferTopics{"prefer_topics?"}
    PreferTopics -->|yes| PrioritySort["Reorder: prioritized topics first"]
    PreferTopics -->|no| OnlyTopics
    PrioritySort --> OnlyTopics
    
    OnlyTopics{"only_topics?"}
    OnlyTopics -->|yes| FilterTopics["Filter: keep only specified topics"]
    OnlyTopics -->|no| MaxSubtopic
    FilterTopics --> MaxSubtopic
    
    MaxSubtopic{"max_subtopic_size<br/>or topic_limits?"}
    MaxSubtopic -->|yes| LimitSubtopics["Limit subtopics per topic"]
    MaxSubtopic -->|no| Topk
    LimitSubtopics --> Topk
    
    Topk{"topk?"}
    Topk -->|yes| ApplyTopk["Take first topk profiles"]
    Topk -->|no| MaxToken
    ApplyTopk --> MaxToken
    
    MaxToken{"max_token_size?"}
    MaxToken -->|yes| TokenTrunc["Truncate by token budget"]
    MaxToken -->|no| Return["Return filtered profiles"]
    TokenTrunc --> Return
```

### Token-Based Truncation

When `max_token_size` is specified, profiles are accumulated until the token budget is reached using `get_encoded_tokens` [src/server/api/memobase_server/controllers/profile.py:62-71]().

**Sources:** [src/server/api/memobase_server/controllers/profile.py:10-72](), [src/server/api/memobase_server/api_layer/profile.py:71-79]()

---

## Profile Processing Pipeline

Profiles are primarily generated through the chat processing pipeline. When chat blobs are flushed, the system extracts new facts and merges them into the profile.

### Pipeline Stage: Entry Summary

The `entry_chat_summary` function acts as the first stage for chat blobs, preparing the prompt and calling the LLM to extract potential facts [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-60]().

**Data Flow:**

```mermaid
sequenceDiagram
    participant Pipeline as "chat_modal_pipeline"
    participant Summary as "entry_chat_summary"
    participant LLM as "llm_complete"
    participant Prompt as "summary_entry_chats.py"
    
    Pipeline->>Summary: blobs, project_profiles, current_profiles
    Summary->>Prompt: get_prompt(topics, attributes)
    Prompt-->>Summary: System Prompt
    Summary->>LLM: Complete with context
    LLM-->>Summary: Raw extracted facts
    Summary-->>Pipeline: Facts String
```

### Prompting Strategy

The system uses specific templates like `summary_entry_chats.py` to guide the LLM. It provides:
- **Already Logged**: Previous profile state to avoid redundancy [src/server/api/memobase_server/prompts/summary_entry_chats.py:37-40]().
- **Input Chats**: The new conversation segments [src/server/api/memobase_server/prompts/summary_entry_chats.py:42-47]().
- **Topics/Attributes**: Predefined schemas the LLM must follow [src/server/api/memobase_server/prompts/summary_entry_chats.py:25-33]().

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-60](), [src/server/api/memobase_server/prompts/summary_entry_chats.py:6-68]()

---

## Semantic Filtering

The API layer supports `filter_profiles_with_chats`, which uses an LLM to pick profiles semantically related to the current conversation [src/server/api/memobase_server/controllers/post_process/profile.py:30-95]().

1. **Input**: Current chat messages and all user profiles.
2. **Process**: The LLM analyzes the conversation and returns indices of relevant profiles [src/server/api/memobase_server/controllers/post_process/profile.py:77-77]().
3. **Output**: A reduced set of profiles specifically relevant to the immediate context.

**Sources:** [src/server/api/memobase_server/controllers/post_process/profile.py:30-95](), [src/server/api/memobase_server/api_layer/profile.py:60-70]()

---

## API Reference

### Profile Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/users/profile/{user_id}` | Retrieve filtered/truncated user profiles [src/server/api/api.py:191-194]() |
| `POST` | `/api/v1/users/profile/{user_id}` | Manually add a profile entry [src/server/api/api.py:196-200]() |
| `PUT` | `/api/v1/users/profile/{user_id}/{profile_id}` | Update an existing profile [src/server/api/api.py:207-211]() |
| `DELETE` | `/api/v1/users/profile/{user_id}/{profile_id}` | Delete a specific profile entry [src/server/api/api.py:213-217]() |
| `POST` | `/api/v1/users/profile/import/{user_id}` | Import a raw context string into profiles via chat buffer [src/server/api/api.py:202-205]() |

**Sources:** [src/server/api/api.py:190-217](), [src/server/api/memobase_server/api_layer/profile.py:14-137]()

---

# Page: Event Management

# Event Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/api_layer/context.py](src/server/api/memobase_server/api_layer/context.py)
- [src/server/api/memobase_server/api_layer/event.py](src/server/api/memobase_server/api_layer/event.py)
- [src/server/api/memobase_server/controllers/context.py](src/server/api/memobase_server/controllers/context.py)
- [src/server/api/memobase_server/controllers/event.py](src/server/api/memobase_server/controllers/event.py)
- [src/server/api/memobase_server/controllers/event_gist.py](src/server/api/memobase_server/controllers/event_gist.py)
- [src/server/api/memobase_server/controllers/modal/chat/event_summary.py](src/server/api/memobase_server/controllers/modal/chat/event_summary.py)
- [src/server/api/memobase_server/prompts/chat_context_pack.py](src/server/api/memobase_server/prompts/chat_context_pack.py)
- [src/server/api/memobase_server/types.py](src/server/api/memobase_server/types.py)

</details>



## Purpose and Scope

Event Management handles the creation, storage, retrieval, and search of temporal user memory records in Memobase. Events capture discrete user interactions and life occurrences, storing them with semantic embeddings and structured tags for efficient retrieval. Each event contains profile changes (`profile_delta`), optional summaries (`event_tip`), and searchable tags (`event_tags`) that enable both semantic and structured queries.

The system also utilizes **Event Gists**, which are compressed, searchable summaries of events designed for efficient long-term context assembly. While `UserEvent` stores the full structural delta and metadata, `UserEventGist` provides the primary text-based representation used in semantic search and context windows.

---

## Event Data Structure

Events are stored as structured JSON documents with semantic embeddings for search capabilities. The data model supports both profile changes and standalone event records.

### Core Data Models

The event system uses primary data structures defined in `src/server/api/memobase_server/models/response.py`:

| Model | Description | Key Fields |
|-------|-------------|------------|
| `EventTag` | Tag key-value pair for categorization | `tag`, `value` [src/server/api/memobase_server/models/response.py:86-92]() |
| `EventData` | Core event information | `profile_delta`, `event_tip`, `event_tags` [src/server/api/memobase_server/models/response.py:94-101]() |
| `UserEventData` | Complete event record | `id`, `event_data`, `created_at`, `similarity` [src/server/api/memobase_server/models/response.py:103-111]() |
| `UserEventGistData` | Complete gist record | `id`, `gist_data`, `created_at`, `similarity` [src/server/api/memobase_server/models/response.py:126-133]() |

### Event Structure Diagram

```mermaid
graph TB
    subgraph "UserEventData Model"
        UED["UserEventData"]
        UED_ID["id: UUID"]
        UED_DATA["event_data: EventData"]
        UED_CREATED["created_at: datetime"]
        UED_SIM["similarity: float (optional)"]
        
        UED --> UED_ID
        UED --> UED_DATA
        UED --> UED_CREATED
        UED --> UED_SIM
    end
    
    subgraph "EventData Model"
        ED["EventData"]
        ED_DELTA["profile_delta: list[ProfileDelta]"]
        ED_TIP["event_tip: str (optional)"]
        ED_TAGS["event_tags: list[EventTag]"]
        
        ED --> ED_DELTA
        ED --> ED_TIP
        ED --> ED_TAGS
    end
    
    subgraph "ProfileDelta"
        PD["ProfileDelta"]
        PD_CONTENT["content: str"]
        PD_ATTRS["attributes: dict"]
        PD_ATTRS_TOPIC["topic, sub_topic"]
        
        PD --> PD_CONTENT
        PD --> PD_ATTRS
        PD_ATTRS --> PD_ATTRS_TOPIC
    end
    
    subgraph "EventTag"
        ET["EventTag"]
        ET_TAG["tag: str"]
        ET_VALUE["value: str"]
        
        ET --> ET_TAG
        ET --> ET_VALUE
    end
    
    UED_DATA -.-> ED
    ED_DELTA -.-> PD
    ED_TAGS -.-> ET
```

**Sources:** [src/server/api/memobase_server/models/response.py:86-133](), [src/server/api/memobase_server/models/database.py:113-132]()

### Database Schema

Events and their gists are persisted in PostgreSQL with `pgvector` embeddings:

```mermaid
erDiagram
    UserEvent {
        uuid id PK
        uuid user_id FK
        uuid project_id FK
        jsonb event_data
        vector embedding
        datetime created_at
    }
    
    UserEventGist {
        uuid id PK
        uuid user_id FK
        uuid project_id FK
        uuid event_id FK
        jsonb gist_data
        vector embedding
        datetime created_at
    }
    
    UserEvent ||--o{ UserEventGist : "summarized_into"
```

**Sources:** [src/server/api/memobase_server/models/database.py:113-146]()

---

## Event Creation and Gist Generation

Events are typically generated during chat blob processing. When an event is appended, the system automatically processes the `event_tip` to generate gists and embeddings.

### Event Generation Flow

The `append_user_event` function in `controllers.event` handles the orchestration of storing the main event and its corresponding gists [src/server/api/memobase_server/controllers/event.py:68-164]().

```mermaid
graph TB
    subgraph "append_user_event"
        INPUT["event_data dict"]
        VALIDATE["EventData(**event_data)<br/>Pydantic Validation"]
        
        subgraph "Embedding Generation"
            EMB_EVENT["get_embedding(event_str)<br/>Full Event Vector"]
            EMB_GIST["get_embedding(gist_lines)<br/>Individual Gist Vectors"]
        end
        
        subgraph "Database Transaction"
            DB_E["Insert UserEvent"]
            DB_G["Insert UserEventGist(s)"]
        end
    end
    
    INPUT --> VALIDATE
    VALIDATE --> EMB_EVENT
    VALIDATE --> EMB_GIST
    EMB_EVENT --> DB_E
    EMB_GIST --> DB_G
```

**Sources:** [src/server/api/memobase_server/controllers/event.py:68-164](), [src/server/api/memobase_server/utils.py:44-65]()

### Event Tag Extraction

Event tags are extracted using LLM-based processing. The `tag_event` function identifies categorical tags from an event summary based on project configuration [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:14-40]().

| Step | Operation | Source |
|------|-----------|--------|
| 1 | Read available tags from project config | [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:17]() |
| 2 | LLM completion with `event_tagging` prompt | [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:22-29]() |
| 3 | Parse and unify attributes (lowercase, strip) | [src/server/api/memobase_server/types.py:6-7]() |
| 4 | Strict filtering against available tags | [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:37-39]() |

---

## Event Search and Retrieval

Memobase supports three primary retrieval methods: temporal fetching, semantic search, and tag-based filtering.

### Semantic Search (Gists)

Semantic search is primarily performed on the `UserEventGist` table using cosine distance [src/server/api/memobase_server/controllers/event_gist.py:65-142]().

```mermaid
graph TB
    subgraph "search_user_event_gists"
        QUERY["Search Query String"]
        EMB["get_embedding(query)<br/>phase='query'"]
        
        subgraph "SQLAlchemy / pgvector"
            STMT["SELECT UserEventGist<br/>1 - (embedding <=> query_vector) AS similarity"]
            WHERE["WHERE user_id, project_id<br/>AND created_at > time_cutoff<br/>AND similarity > threshold"]
            ORDER["ORDER BY similarity DESC"]
        end
    end
    
    QUERY --> EMB
    EMB --> STMT
    STMT --> WHERE
    WHERE --> ORDER
    ORDER --> RESULTS["UserEventGistsData"]
```

**Sources:** [src/server/api/memobase_server/controllers/event_gist.py:65-142](), [src/server/api/memobase_server/api_layer/event.py:87-90]()

### Tag-Based Filtering

The `filter_user_events` function allows structured queries based on `event_tags` stored within the JSONB `event_data` field [src/server/api/memobase_server/api_layer/event.py:93-124]().

- **`has_event_tag`**: Filters events that contain specific tag names.
- **`event_tag_equal`**: Filters events with exact tag-value matches.

**Sources:** [src/server/api/memobase_server/api_layer/event.py:93-124](), [src/server/api/memobase_server/controllers/event.py:15-48]()

---

## Context Generation Integration

Events play a crucial role in assembling the user context for LLM prompts. The `get_user_context` controller coordinates profile and event retrieval in parallel [src/server/api/memobase_server/controllers/context.py:115-131]().

### Context Assembly Logic

1.  **Parallel Retrieval**: Fetches profiles and event gists simultaneously [src/server/api/memobase_server/controllers/context.py:149-170]().
2.  **Semantic Search**: If recent chats are provided, `search_user_event_gists` is called to find relevant memories [src/server/api/memobase_server/controllers/context.py:97-104]().
3.  **Token Budgeting**: 
    - The `profile_event_ratio` determines the split between profile and event tokens [src/server/api/memobase_server/controllers/context.py:135]().
    - Events are truncated via `truncate_event_gists` to fit the remaining window [src/server/api/memobase_server/controllers/context.py:206]().
4.  **Prompt Packaging**: Uses `CONTEXT_PROMPT_PACK` to format the final string with `profile_section` and `event_section` [src/server/api/memobase_server/controllers/context.py:142]().

**Sources:** [src/server/api/memobase_server/controllers/context.py:86-112](), [src/server/api/memobase_server/prompts/chat_context_pack.py:6-35]()

---

## API Endpoints

The event system is exposed via the following REST endpoints in `src/server/api/memobase_server/api_layer/event.py`:

| Method | Path | Controller Function | Description |
|--------|------|---------------------|-------------|
| GET | `/users/event/{user_id}` | `get_user_events` | List recent events [src/server/api/memobase_server/api_layer/event.py:8-28]() |
| GET | `/users/event/search/{user_id}` | `search_user_events` | Semantic search on full events [src/server/api/memobase_server/api_layer/event.py:54-71]() |
| GET | `/users/event_gist/search/{user_id}` | `search_user_event_gists` | Semantic search on gists [src/server/api/memobase_server/api_layer/event.py:74-90]() |
| GET | `/users/event_tags/search/{user_id}` | `filter_user_events` | Filter by tags/values [src/server/api/memobase_server/api_layer/event.py:93-124]() |
| PUT | `/users/event/{user_id}/{event_id}` | `update_user_event` | Update event data [src/server/api/memobase_server/api_layer/event.py:41-51]() |
| DELETE | `/users/event/{user_id}/{event_id}` | `delete_user_event` | Delete event [src/server/api/memobase_server/api_layer/event.py:31-38]() |

---

## Utility Functions

### Token Truncation
`truncate_event_gists` iterates through retrieved gists and counts tokens using `get_encoded_tokens`. It stops once the `max_token_size` is reached to ensure context window compliance [src/server/api/memobase_server/controllers/event_gist.py:48-62]().

### String Representation
`event_embedding_str` (found in `utils.py`) prepares the event data for the embedding model by concatenating the profile delta, event tip, and tags into a unified string [src/server/api/memobase_server/utils.py:44-65]().

**Sources:** [src/server/api/memobase_server/controllers/event_gist.py:48-62](), [src/server/api/memobase_server/utils.py:44-65]()

---

# Page: Context Generation

# Context Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/prompt/get_context.mdx](docs/site/api-reference/prompt/get_context.mdx)
- [docs/site/features/context.mdx](docs/site/features/context.mdx)
- [docs/site/features/profile/profile_filter.mdx](docs/site/features/profile/profile_filter.mdx)
- [docs/site/features/profile/profile_search.mdx](docs/site/features/profile/profile_search.mdx)
- [docs/site/practices/bad.mdx](docs/site/practices/bad.mdx)
- [docs/site/practices/tips.mdx](docs/site/practices/tips.mdx)
- [src/server/api/memobase_server/api_layer/context.py](src/server/api/memobase_server/api_layer/context.py)
- [src/server/api/memobase_server/api_layer/event.py](src/server/api/memobase_server/api_layer/event.py)
- [src/server/api/memobase_server/controllers/context.py](src/server/api/memobase_server/controllers/context.py)
- [src/server/api/memobase_server/controllers/event.py](src/server/api/memobase_server/controllers/event.py)
- [src/server/api/memobase_server/prompts/chat_context_pack.py](src/server/api/memobase_server/prompts/chat_context_pack.py)

</details>



Context Generation is Memobase's core system for assembling user-specific memory context that can be directly injected into AI application prompts. This system retrieves, filters, and formats user profiles and events into a structured context string optimized for AI consumption with strict token budgeting.

## Overview

The Context Generation system operates as a retrieval-augmented generation (RAG) pipeline that:

1.  **Retrieves** user profiles and event gists from the database [src/server/api/memobase_server/controllers/context.py:43-46](), [src/server/api/memobase_server/controllers/context.py:106-111]().
2.  **Filters** content based on relevance to current chat history, topic preferences, and time ranges [src/server/api/memobase_server/controllers/context.py:49-56](), [src/server/api/memobase_server/controllers/context.py:97-104]().
3.  **Formats** the filtered data into a prompt-ready context string using multilingual templates or custom user-provided templates [src/server/api/memobase_server/controllers/context.py:141-146]().
4.  **Optimizes** token usage through ratio-based allocation between long-term profiles and short-term event gists [src/server/api/memobase_server/controllers/context.py:134-135]().

## System Architecture

### Context Generation Pipeline
This diagram maps the functional flow from the API layer to the internal controllers and prompt packaging.

```mermaid
flowchart TD
    API["api_layer.context.get_user_context"] -->|calls| CTRL["controllers.context.get_user_context"]
    
    subgraph "Parallel Retrieval"
        CTRL -->|asyncio.gather| P_DATA["get_user_profiles_data"]
        CTRL -->|asyncio.gather| E_DATA["get_user_event_gists_data"]
    end
    
    P_DATA -->|1. Fetch| GP["get_user_profiles"]
    P_DATA -->|2. Semantic Filter| FP["filter_profiles_with_chats"]
    P_DATA -->|3. Budgeting| TP["truncate_profiles"]
    
    E_DATA -->|Option A: RAG| SE["search_user_event_gists"]
    E_DATA -->|Option B: Recent| GE["get_user_event_gists"]
    
    CTRL -->|Token Math| TE["truncate_event_gists"]
    
    CTRL -->|Format| PACK["CONTEXT_PROMPT_PACK"]
    PACK -->|Result| FINAL["ContextData (String)"]
```
Sources: [src/server/api/memobase_server/controllers/context.py:115-212](), [src/server/api/memobase_server/api_layer/context.py:12-122]()

### Data Flow and Token Management
This diagram illustrates how user parameters influence the `Code Entity Space` for token budgeting.

```mermaid
flowchart LR
    subgraph "Input Parameters (api_layer.context)"
        MS["max_token_size"]
        PER["profile_event_ratio"]
        FW["fill_window_with_events"]
    end
    
    subgraph "Budgeting Logic (controllers.context)"
        MPTS["max_profile_token_size"]
        METS["max_event_token_size"]
    end
    
    subgraph "Data Entities"
        UP["UserProfile (Database)"]
        UEG["UserEventGist (Database)"]
    end

    MS & PER -->|Calculate| MPTS
    MPTS -->|Constraint| TP_FUNC["truncate_profiles"]
    UP --> TP_FUNC
    
    TP_FUNC -->|Actual Usage| PST["profile_section_tokens"]
    
    PST & MS & FW -->|Calculate| METS
    METS -->|Constraint| TE_FUNC["truncate_event_gists"]
    UEG --> TE_FUNC
```
Sources: [src/server/api/memobase_server/controllers/context.py:134-135](), [src/server/api/memobase_server/controllers/context.py:191-198]()

## Core Components

### Main Context Controller
The `get_user_context` function in `controllers/context.py` orchestrates the retrieval. It first calculates the `max_profile_token_size` based on the `profile_event_ratio` [src/server/api/memobase_server/controllers/context.py:134-135](). It then executes profile and event retrieval in parallel using `asyncio.gather` [src/server/api/memobase_server/controllers/context.py:149-170]().

### Profile Processing
The `get_user_profiles_data` function handles the "Long-term Memory" aspect:
*   **Filtering**: If recent `chats` are provided, it calls `filter_profiles_with_chats` to use LLM-based reasoning to identify which profile attributes are relevant to the current conversation [src/server/api/memobase_server/controllers/context.py:49-58]().
*   **Truncation**: It applies `truncate_profiles` to ensure the content fits within the allocated `max_profile_token_size`, respecting `prefer_topics` and `topic_limits` [src/server/api/memobase_server/controllers/context.py:61-68]().
*   **String Representation**: Profiles are formatted as `- topic::subtopic: content` [src/server/api/memobase_server/controllers/context.py:73-78]().

### Event Gist Processing
The `get_user_event_gists_data` function handles "Short-term/Recent Memory":
*   **Search**: If `CONFIG.enable_event_embedding` is true and `chats` exist, it performs a vector search using `search_user_event_gists` [src/server/api/memobase_server/controllers/context.py:95-104]().
*   **Gist Usage**: Unlike full events, context generation uses `UserEventGist`, which are concise bullet points extracted from events, saving tokens while preserving meaning [src/server/api/memobase_server/controllers/context.py:211-212]().

### Prompt Template System
Memobase uses predefined templates to wrap the sections. The `CONTEXT_PROMPT_PACK` contains functions for English (`en`) and Chinese (`zh`) [src/server/api/memobase_server/prompts/chat_context_pack.py:32-35]().

| Language | Function | Structure |
| :--- | :--- | :--- |
| English | `en_context_prompt` | Includes "# Memory", "## User Current Profile", and "## Past Events" [src/server/api/memobase_server/prompts/chat_context_pack.py:6-16](). |
| Chinese | `zh_context_prompt` | Includes "# 记忆", "## 用户当前状态", and "## 过去事件" [src/server/api/memobase_server/prompts/chat_context_pack.py:19-29](). |

## Token Budgeting Strategy

The system uses a dynamic allocation strategy to maximize the information density of the returned string:

1.  **Initial Split**: Tokens are initially divided based on `profile_event_ratio` (default 0.6) [src/server/api/memobase_server/api_layer/context.py:35-38]().
2.  **Profile Priority**: Profiles are processed first. The actual tokens used by the profile section are measured using `get_encoded_tokens` [src/server/api/memobase_server/controllers/context.py:191]().
3.  **Event Backfilling**:
    *   If `fill_window_with_events` is `True`, all remaining tokens in the `max_token_size` are allocated to events [src/server/api/memobase_server/controllers/context.py:192-193]().
    *   If `False`, events are limited to their original ratio-based allocation to prevent them from overwhelming the context [src/server/api/memobase_server/controllers/context.py:195-198]().

Sources: [src/server/api/memobase_server/controllers/context.py:134-135](), [src/server/api/memobase_server/controllers/context.py:191-209](), [src/server/api/memobase_server/api_layer/context.py:90-93]()

## API Integration

The context is requested via `GET /api/v1/users/context/{user_id}`. Key parameters include:
*   `chats_str`: A JSON list of recent OpenAI-compatible messages used for semantic search [src/server/api/memobase_server/api_layer/context.py:43-55]().
*   `full_profile_and_only_search_event`: If `False`, triggers the expensive LLM-based profile filtering [src/server/api/memobase_server/api_layer/context.py:82-89]().
*   `customize_context_prompt`: A string template using `{profile_section}` and `{event_section}` placeholders [src/server/api/memobase_server/api_layer/context.py:64-81]().

Sources: [src/server/api/memobase_server/api_layer/context.py:12-94]()

---

# Page: Database and Storage

# Database and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/memobase/core/blob.py](src/client/memobase/core/blob.py)
- [src/server/api/alembic.ini](src/server/api/alembic.ini)
- [src/server/api/build_init_sql.py](src/server/api/build_init_sql.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/migrations/.gitignore](src/server/api/migrations/.gitignore)
- [src/server/api/migrations/README](src/server/api/migrations/README)
- [src/server/api/migrations/env.py](src/server/api/migrations/env.py)
- [src/server/api/migrations/script.py.mako](src/server/api/migrations/script.py.mako)
- [src/server/script/sync-types.sh](src/server/script/sync-types.sh)

</details>



This document details the database models, connection management, event handling, and embedding systems that form the storage layer of Memobase. The storage architecture uses PostgreSQL with the `pgvector` extension for vector embeddings and Redis for caching, locking, and session management.

For information about the API layer that interfaces with these storage systems, see [API Layer](). For details about the memory processing pipeline that generates the data stored here, see [Memory Processing Pipeline]().

## Storage Architecture Overview

Memobase uses a multi-layered storage architecture with PostgreSQL as the primary database and Redis for caching, queueing, and coordination. The system leverages the `pgvector` extension for efficient vector similarity search on user event embeddings.

**Storage Architecture Diagram**

```mermaid
graph TB
    subgraph "Application Layer"
        APILayer["FastAPI Application<br/>api.py"]
        Controllers["Controller Layer<br/>controllers/*"]
    end
    
    subgraph "Connection Management"
        DBEngine["DB_ENGINE<br/>SQLAlchemy create_engine()"]
        SessionManager["Session<br/>sessionmaker(bind=DB_ENGINE)"]
        RedisPool["REDIS_POOL<br/>redis.ConnectionPool"]
    end
    
    subgraph "PostgreSQL Database"
        subgraph "Core Tables"
            Projects["projects"]
            Users["users"]
            Billings["billings"]
            ProjectBillings["project_billings"]
        end
        
        subgraph "Memory Tables"
            UserProfiles["user_profiles"]
            UserEvents["user_events"]
            UserEventGists["user_event_gists"]
            UserStatuses["user_statuses"]
        end
        
        subgraph "Buffer Tables"
            GeneralBlobs["general_blobs"]
            BufferZones["buffer_zones"]
        end
        
        PgVectorExt["pgvector Extension<br/>CREATE EXTENSION vector"]
    end
    
    subgraph "Redis Cache & Queue"
        ProfileCache["user_profiles::{project_id}::{user_id}"]
        AuthCache["memobase::auth::token::{project_id}"]
        BufferLocks["memobase:user_lock:{...}"]
        BufferQueues["memobase:user_buffer_queue:{...}"]
    end
    
    Controllers --> SessionManager
    Controllers --> RedisPool
    SessionManager --> DBEngine
    DBEngine --> Projects
    DBEngine --> Users
    UserEvents -.uses.- PgVectorExt
    UserEventGists -.uses.- PgVectorExt
    RedisPool --> ProfileCache
    RedisPool --> AuthCache
    RedisPool --> BufferLocks
    RedisPool --> BufferQueues
```

Sources: [src/server/api/memobase_server/models/database.py:1-41](), [src/server/api/memobase_server/models/database.py:42-121]()

## Database Models and Schema

The database schema is defined using SQLAlchemy ORM with a registry-based approach. All models inherit from a common `Base` class that provides standard auditing fields.

### Complete Database Schema

```mermaid
erDiagram
    Billing {
        uuid id PK
        integer usage_left
        datetime next_refill_at
        datetime created_at
        datetime updated_at
    }
    
    ProjectBilling {
        string project_id PK,FK
        uuid billing_id PK,FK
        datetime created_at
    }
    
    Project {
        string project_id PK
        string project_secret
        text profile_config
        string status
        datetime created_at
        datetime updated_at
    }
    
    User {
        uuid id PK
        string project_id PK,FK
        jsonb additional_fields
        datetime created_at
        datetime updated_at
    }
    
    UserProfile {
        uuid id PK
        string project_id PK,FK
        uuid user_id FK
        text content
        jsonb attributes
        datetime created_at
        datetime updated_at
    }
    
    UserEvent {
        uuid id PK
        string project_id PK,FK
        uuid user_id FK
        jsonb event_data
        vector embedding
        datetime created_at
        datetime updated_at
    }
    
    UserEventGist {
        uuid id PK
        string project_id PK,FK
        uuid event_id FK
        uuid user_id FK
        jsonb gist_data
        vector embedding
        datetime created_at
        datetime updated_at
    }
    
    GeneralBlob {
        uuid id PK
        string project_id PK,FK
        uuid user_id FK
        string blob_type
        jsonb blob_data
        jsonb additional_fields
        datetime created_at
        datetime updated_at
    }
    
    BufferZone {
        uuid id PK
        string project_id PK,FK
        uuid user_id FK
        uuid blob_id FK
        string blob_type
        integer token_size
        string status
        datetime created_at
        datetime updated_at
    }
    
    Billing ||--o{ ProjectBilling : "billing_id"
    Project ||--o{ ProjectBilling : "project_id"
    Project ||--o{ User : "project_id"
    User ||--o{ UserProfile : "user_id,project_id"
    User ||--o{ UserEvent : "user_id,project_id"
    User ||--o{ UserEventGist : "user_id,project_id"
    User ||--o{ GeneralBlob : "user_id,project_id"
    User ||--o{ BufferZone : "user_id,project_id"
    UserEvent ||--o{ UserEventGist : "event_id,project_id"
    GeneralBlob ||--o{ BufferZone : "blob_id,project_id"
```

Sources: [src/server/api/memobase_server/models/database.py:126-183](), [src/server/api/memobase_server/models/database.py:186-211](), [src/server/api/memobase_server/models/database.py:286-416]()

### Base Model Definition

The `Base` class in [src/server/api/memobase_server/models/database.py:103-121]() provides common functionality for all models:

| Field | Type | SQLAlchemy Type | Description |
|-------|------|-----------------|-------------|
| `id` | `Mapped[str]` | `UUID(as_uuid=True)` | Primary key with automatic UUID generation |
| `created_at` | `Mapped[datetime]` | `TIMESTAMP(timezone=True)` | Automatically set on creation |
| `updated_at` | `Mapped[datetime]` | `TIMESTAMP(timezone=True)` | Automatically updated on every modification |

All models use SQLAlchemy's `@REG.mapped_as_dataclass` decorator at [src/server/api/memobase_server/models/database.py:126]() for modern ORM integration.

#### Core Models

| Model | Purpose | Key Features |
|-------|---------|--------------|
| **`Billing`** | Usage tracking | `usage_left: int`, `next_refill_at: datetime` [database.py:127-140]() |
| **`Project`** | Tenant configuration | `project_id`, `project_secret`, `profile_config` [database.py:186-194]() |
| **`User`** | Individual users | Composite PK `(id, project_id)`, `additional_fields: JSONB` [database.py:242-283]() |
| **`UserProfile`** | Structured memory | `content: TEXT`, `attributes: JSONB` [database.py:419-456]() |
| **`UserEvent`** | Semantic events | `event_data: JSONB`, `embedding: Vector` [database.py:459-512]() |
| **`GeneralBlob`** | Raw data ingestion | `blob_type`, `blob_data: JSONB` [database.py:286-343]() |
| **`BufferZone`** | Pipeline management | `status`, `token_size`, links to blobs [database.py:346-416]() |

Sources: [src/server/api/memobase_server/models/database.py:126-629]()

## Database Initialization and Project Management

Memobase initializes a root project and uses specific billing refill logic.

### Root Project Initialization

The `initialize_root_project` method at [src/server/api/memobase_server/models/database.py:213-224]() ensures the system has a default tenant:

```python
def initialize_root_project(cls, session):
    root_project = session.query(cls).filter_by(project_id=DEFAULT_PROJECT_ID).first()
    if not root_project:
        root_project = cls(
            project_id=DEFAULT_PROJECT_ID,
            project_secret=DEFAULT_PROJECT_SECRET,
            profile_config=None,
        )
        session.add(root_project)
```

**Constants**:
- `DEFAULT_PROJECT_ID`: `"__root__"` [database.py:43]()
- `DEFAULT_PROJECT_SECRET`: `"__root__"` [database.py:44]()

### Billing Refill Logic

The system calculates the next billing refill date using `next_month_first_day` at [src/server/api/memobase_server/models/database.py:47-53](), ensuring users receive their free tier quota at the start of every month.

Sources: [src/server/api/memobase_server/models/database.py:43-53](), [src/server/api/memobase_server/models/database.py:213-237]()

## Vector Embeddings and pgvector Integration

Memobase uses `pgvector` for storing and searching semantic embeddings.

### Embedding Dimension Validation

To prevent runtime errors during insertion, the system validates that the `CONFIG.embedding_dim` matches the actual database column definition using `check_legal_embedding_dim` at [src/server/api/memobase_server/models/database.py:56-100]().

It queries the PostgreSQL catalog:
```sql
SELECT atttypmod
FROM pg_attribute
JOIN pg_class ON pg_attribute.attrelid = pg_class.oid
WHERE pg_class.relname = :table_name AND pg_attribute.attname = 'embedding';
```
The result (`atttypmod - 8`) is compared against the application configuration [database.py:85-90]().

### Embedding Providers

The system supports multiple embedding backends:
- **OpenAI**: Uses `openai_embedding` at [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21]().
- **Jina**: Uses `jina_embedding` with specific tasks like `retrieval.passage` [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:13-34]().

Sources: [src/server/api/memobase_server/models/database.py:56-100](), [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:7-34]()

## Migration and SQL Export

The codebase includes utility scripts for managing the database lifecycle:
- **Alembic**: Migrations are managed via `alembic.ini` and the `migrations/env.py` script [src/server/api/migrations/env.py:1-78]().
- **SQL Export**: `build_init_sql.py` generates the raw SQL schema by inspecting the SQLAlchemy models [src/server/api/build_init_sql.py:10-27]().

Sources: [src/server/api/migrations/env.py:7-22](), [src/server/api/build_init_sql.py:11-27]()

---

# Page: Authentication and Middleware

# Authentication and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/.env.example](src/server/api/.env.example)
- [src/server/api/memobase_server/api_layer/__init__.py](src/server/api/memobase_server/api_layer/__init__.py)
- [src/server/api/memobase_server/api_layer/chore.py](src/server/api/memobase_server/api_layer/chore.py)
- [src/server/api/memobase_server/api_layer/middleware.py](src/server/api/memobase_server/api_layer/middleware.py)
- [src/server/api/memobase_server/auth/__init__.py](src/server/api/memobase_server/auth/__init__.py)
- [src/server/api/memobase_server/auth/admin_api.py](src/server/api/memobase_server/auth/admin_api.py)
- [src/server/api/memobase_server/auth/token.py](src/server/api/memobase_server/auth/token.py)
- [src/server/api/memobase_server/controllers/project.py](src/server/api/memobase_server/controllers/project.py)
- [src/server/api/memobase_server/llms/utils.py](src/server/api/memobase_server/llms/utils.py)
- [src/server/api/memobase_server/struct_logger.py](src/server/api/memobase_server/struct_logger.py)
- [src/server/api/memobase_server/telemetry/capture_key.py](src/server/api/memobase_server/telemetry/capture_key.py)
- [src/server/api/pyproject.toml](src/server/api/pyproject.toml)
- [src/server/api/uv.lock](src/server/api/uv.lock)

</details>



This document covers the authentication, authorization, and middleware systems in Memobase. It describes how requests are processed, authenticated, and monitored throughout the API layer. For information about the API endpoints themselves, see [FastAPI Application and Routes](#3.1). For database-level security and access patterns, see [Database and Storage](#3.9).

## Overview

Memobase implements a multi-layered middleware system that handles authentication, request logging, telemetry collection, and error handling. The system supports two authentication modes: root access for administrative operations and project-based access for standard API usage.

```mermaid
graph TD
    Request["Incoming Request"] --> GlobalWrapper["global_wrapper_middleware"]
    GlobalWrapper --> AuthMiddleware["AuthMiddleware.dispatch"]
    AuthMiddleware --> AuthCheck{"Authentication Check"}
    AuthCheck -->|"Bearer Token"| TokenValidation["Token Validation"]
    AuthCheck -->|"No Token"| Reject["401 Unauthorized"]
    TokenValidation --> RootCheck{"is_valid_root()"}
    RootCheck -->|"Yes"| SetRoot["Set is_memobase_root=True"]
    RootCheck -->|"No"| ProjectAuth["parse_project_token()"]
    ProjectAuth --> ProjectValidation["Project Token Validation"]
    ProjectValidation -->|"Valid"| SetProject["Set memobase_project_id"]
    ProjectValidation -->|"Invalid"| Reject
    SetRoot --> Telemetry["Record Metrics"]
    SetProject --> Telemetry
    Telemetry --> NextMiddleware["call_next(request)"]
    NextMiddleware --> Response["Response"]
```

Sources: [src/server/api/memobase_server/api_layer/middleware.py:42-200]()

## Middleware Stack

The Memobase middleware stack consists of two primary components that process requests in sequence:

### Global Wrapper Middleware

The `global_wrapper_middleware` function provides core request processing functionality:

- **Request ID Management**: Generates or extracts `X-Request-ID` headers for request tracing [src/server/api/memobase_server/api_layer/middleware.py:43-45]().
- **Structured Logging Context**: Binds request metadata including `request_id`, `project_id`, and `memobase_version` to structured log entries [src/server/api/memobase_server/api_layer/middleware.py:47-50]().
- **Performance Monitoring**: Measures request processing time in nanoseconds and attaches it to the `X-Process-Time` response header [src/server/api/memobase_server/api_layer/middleware.py:58-98]().
- **Error Handling**: Catches and formats unhandled exceptions into structured JSON responses with tracebacks [src/server/api/memobase_server/api_layer/middleware.py:65-75]().

```mermaid
graph LR
    RequestID["Request ID Generation"] --> LogContext["Structured Log Context"]
    LogContext --> Timer["Performance Timer Start"]
    Timer --> CallNext["call_next(request)"]
    CallNext --> ErrorHandling["Exception Handling"]
    ErrorHandling --> Timing["Add X-Process-Time Header"]
    Timing --> AccessLog["Access Log Entry"]
```

Sources: [src/server/api/memobase_server/api_layer/middleware.py:42-101]()

### Authentication Middleware

The `AuthMiddleware` class extends `BaseHTTPMiddleware` and implements the core authentication logic:

| Component | Function | Description |
|-----------|----------|-------------|
| `dispatch` | Main entry point | Routes requests through authentication flow and records telemetry [src/server/api/memobase_server/api_layer/middleware.py:115-176](). |
| `normalize_path` | Path standardization | Maps dynamic routes to static patterns in `PATH_MAPPINGS` for metrics [src/server/api/memobase_server/api_layer/middleware.py:104-113](). |
| `is_valid_root` | Root authentication | Validates against the `ACCESS_TOKEN` environment variable [src/server/api/memobase_server/api_layer/middleware.py:178-182](). |
| `parse_project_token` | Project authentication | Validates project existence, secret keys, and suspension status [src/server/api/memobase_server/api_layer/middleware.py:184-199](). |

Sources: [src/server/api/memobase_server/api_layer/middleware.py:103-200]()

## Authentication Flow

### Root Authentication

Root authentication uses a simple bearer token mechanism. If the `ACCESS_TOKEN` environment variable is not set, the system defaults to allowing root access [src/server/api/memobase_server/api_layer/middleware.py:179-181]().

```mermaid
sequenceDiagram
    participant Client
    participant AuthMiddleware
    participant Environment
    
    Client->>AuthMiddleware: Request with Bearer TOKEN
    AuthMiddleware->>AuthMiddleware: is_valid_root(token)
    AuthMiddleware->>Environment: os.getenv("ACCESS_TOKEN")
    Environment-->>AuthMiddleware: access_token or None
    alt ACCESS_TOKEN is None
        AuthMiddleware-->>Client: Allow (no root token configured)
    else token == ACCESS_TOKEN
        AuthMiddleware-->>Client: Allow (root access granted)
    else token != ACCESS_TOKEN
        AuthMiddleware-->>Client: Continue to project auth
    end
```

Sources: [src/server/api/memobase_server/api_layer/middleware.py:178-182](), [src/server/api/.env.example:3-3]()

### Project Authentication

Project-based authentication involves multiple validation steps, including format parsing and checking against both Redis (cache) and the primary database [src/server/api/memobase_server/auth/token.py:30-39]().

```mermaid
graph TD
    ProjectToken["Project Bearer Token"] --> ParseProjectId["parse_project_id()"]
    ParseProjectId --> ValidFormat{"Valid Format?"}
    ValidFormat -->|"No"| RejectFormat["UNAUTHORIZED: Invalid format"]
    ValidFormat -->|"Yes"| CheckSecret["check_project_secret()"]
    CheckSecret --> SecretValid{"Secret Valid?"}
    SecretValid -->|"No"| RejectSecret["UNAUTHORIZED: Wrong secret"]
    SecretValid -->|"Yes"| CheckStatus["get_project_status()"]
    CheckStatus --> StatusCheck{"Project Status"}
    StatusCheck -->|"suspended"| RejectSuspended["FORBIDDEN: Project suspended"]
    StatusCheck -->|"active"| AllowAccess["Allow Access"]
```

Sources: [src/server/api/memobase_server/api_layer/middleware.py:184-199](), [src/server/api/memobase_server/auth/token.py:12-53]()

## Request State Management

The middleware system sets request state variables that are used throughout the application to enforce project scoping:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `request.state.is_memobase_root` | `bool` | Indicates root-level access [src/server/api/memobase_server/api_layer/middleware.py:137-137](). |
| `request.state.memobase_project_id` | `str` | Project identifier for scoped operations, defaults to `DEFAULT_PROJECT_ID` for root [src/server/api/memobase_server/api_layer/middleware.py:138-149](). |

Sources: [src/server/api/memobase_server/api_layer/middleware.py:137-149]()

## Telemetry and Monitoring

### Request Metrics

The authentication middleware integrates with the `telemetry_manager` to track usage metrics. It uses `normalize_path` to ensure that requests to specific users or blobs are aggregated under general categories [src/server/api/memobase_server/api_layer/middleware.py:152-162]().

- **Request Counters**: Total requests per project/path/method combination via `CounterMetricName.REQUEST` [src/server/api/memobase_server/api_layer/middleware.py:154-162]().
- **Latency Histograms**: Request processing time distribution via `HistogramMetricName.REQUEST_LATENCY_MS` [src/server/api/memobase_server/api_layer/middleware.py:167-175]().

The `PATH_MAPPINGS` constant defines the aggregation boundaries [src/server/api/memobase_server/api_layer/middleware.py:28-39]().

Sources: [src/server/api/memobase_server/api_layer/middleware.py:28-39](), [src/server/api/memobase_server/api_layer/middleware.py:152-176]()

### Structured Logging

The logging system uses `structlog` for structured JSON output. The `ProjectStructLogger` class allows binding `project_id` and `user_id` to the context of every log message generated during a request [src/server/api/memobase_server/struct_logger.py:57-78]().

```mermaid
graph TD
    LoggerConfig["configure_logger()"] --> SharedProcessors["Shared Processors"]
    SharedProcessors --> ContextVars["merge_contextvars"]
    ContextVars --> LogLevel["add_log_level"]
    LogLevel --> Timestamp["TimeStamper"]
    Timestamp --> Callsite["CallsiteParameterAdder"]
    Callsite --> JSONRenderer["JSONRenderer"]
```

Sources: [src/server/api/memobase_server/struct_logger.py:8-78]()

## Health Checking

The system provides endpoints to verify the operational status of internal components.

### Basic Health Check

The `healthcheck` function performs minimal validation of the core storage layer [src/server/api/memobase_server/api_layer/chore.py:11-23]():
- **Database**: Verified via `db_health_check()` [src/server/api/memobase_server/api_layer/chore.py:13-17]().
- **Redis**: Verified via `redis_health_check()` [src/server/api/memobase_server/api_layer/chore.py:18-22]().

### Root Status Check

The `root_running_status_check` function provides comprehensive system validation, including external LLM and Embedding providers, and is restricted to root users [src/server/api/memobase_server/api_layer/chore.py:26-53]().

```mermaid
graph TD
    StatusCheck["root_running_status_check"] --> ProjectCheck{"project_id == DEFAULT_PROJECT_ID"}
    ProjectCheck -->|"No"| RejectMethod["405 METHOD_NOT_ALLOWED"]
    ProjectCheck -->|"Yes"| DatabaseCheck["db_health_check()"]
    DatabaseCheck --> RedisCheck["redis_health_check()"]
    RedisCheck --> EmbeddingCheck["check_embedding_sanity()"]
    EmbeddingCheck --> LLMCheck["llm_sanity_check()"]
    LLMCheck --> SuccessResponse["200 OK"]
```

Sources: [src/server/api/memobase_server/api_layer/chore.py:26-53]()

## Admin API Integration

The `admin_api` module allows Memobase to communicate with an optional central administrative service for usage tracking and billing [src/server/api/memobase_server/auth/admin_api.py:9-62]().

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_project_usage` | Retrieve token usage data | GET request to `/api/v1/billing/project/{project_id}` [src/server/api/memobase_server/auth/admin_api.py:16-17](). |
| `cost_project_usage` | Record new token consumption | PUT request with token sums to the admin service [src/server/api/memobase_server/auth/admin_api.py:45-49](). |

Sources: [src/server/api/memobase_server/auth/admin_api.py:9-62]()

---

# Page: Embedding Service Integration

# Embedding Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/server/api/example_config/ollama_embedding/config.yaml](src/server/api/example_config/ollama_embedding/config.yaml)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/__init__.py](src/server/api/memobase_server/llms/embeddings/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py](src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py](src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/utils.py](src/server/api/memobase_server/llms/embeddings/utils.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/readme.md](src/server/readme.md)

</details>



## Purpose and Scope

This document describes the embedding service integration layer in Memobase, which provides vector representations of text for semantic search capabilities. The system supports multiple embedding providers through a factory pattern abstraction and integrates with PostgreSQL's pgvector extension for vector storage and similarity search.

The embedding service is primarily used for semantic search of user events and event gists, enabling retrieval of contextually relevant memories. For information about how embeddings are used in context generation, see [Context Generation](#3.8). For details on event storage and tagging, see [Event Management](#3.7).

---

## Provider Architecture

Memobase implements a factory pattern to support multiple embedding providers without code changes. The `get_embedding()` function serves as the unified interface, routing requests to the appropriate provider based on configuration.

### Factory Pattern Implementation

The following diagram bridges the high-level embedding request to the specific code entities responsible for execution.

**Embedding Request Flow: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "API & Controller Space"
        UserReq["Semantic Search Request"] -- "calls" --> GetEmbed["get_embedding() in llms/embeddings/__init__.py"]
    end
    
    subgraph "Logic & Factory Space"
        GetEmbed -- "looks up" --> FACTORIES["FACTORIES dict in llms/embeddings/__init__.py"]
        FACTORIES -- "selects based on" --> CONFIG["CONFIG.embedding_provider in env.py"]
    end
    
    subgraph "Provider Implementation Space"
        FACTORIES -- "routes to" --> OpenAI["openai_embedding() in openai_embedding.py"]
        FACTORIES -- "routes to" --> Jina["jina_embedding() in jina_embedding.py"]
        FACTORIES -- "routes to" --> Ollama["ollama_embedding() in ollama_embedding.py"]
        FACTORIES -- "routes to" --> LMStudio["lmstudio_embedding() in lmstudio_embedding.py"]
    end
    
    subgraph "Utility & Client Space"
        OpenAI -- "uses" --> OAIClient["get_openai_async_client_instance() in utils.py"]
        Jina -- "uses" --> JinaClient["get_jina_async_client_instance() in utils.py"]
        Ollama -- "uses" --> OllamaClient["get_ollama_async_client_instance() in utils.py"]
        LMStudio -- "uses" --> LMStudioClient["get_lmstudio_async_client_instance() in utils.py"]
    end
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:1-66](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-46]()

The `FACTORIES` dictionary maps provider names to implementation functions:

| Provider | Configuration Value | Function | Client Type |
|----------|-------------------|----------|-------------|
| OpenAI | `openai` | `openai_embedding()` | `AsyncOpenAI` |
| Jina | `jina` | `jina_embedding()` | `AsyncClient` |
| Ollama | `ollama` | `ollama_embedding()` | `AsyncClient` |
| LM Studio | `lmstudio` | `lmstudio_embedding()` | `AsyncClient` |

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19]()

---

## Supported Embedding Providers

### OpenAI

The OpenAI provider uses the official `AsyncOpenAI` client. It supports dimension configuration and returns embeddings in float format.

**Implementation Details:**
- Function: `openai_embedding()` in [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21]()
- Client: `AsyncOpenAI` instance from [src/server/api/memobase_server/llms/embeddings/utils.py:11-18]()
- API endpoint: `CONFIG.embedding_base_url` (defaults to `https://api.openai.com/v1/`)
- Dimension control: Passed via `dimensions=CONFIG.embedding_dim` [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:15]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:1-22](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-18]()

### Jina AI

The Jina provider integrates with Jina AI's embedding API, supporting task-specific embeddings for retrieval.

**Implementation Details:**
- Function: `jina_embedding()` in [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:13-34]()
- Client: `AsyncClient` with custom headers from [src/server/api/memobase_server/llms/embeddings/utils.py:21-28]()
- Task mapping: `query` → `retrieval.query`, `document` → `retrieval.passage` [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:7-10]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:1-35](), [src/server/api/memobase_server/llms/embeddings/utils.py:21-28]()

### Ollama

The Ollama provider enables self-hosted embedding models. Note that the `embedding_base_url` should not include the `/v1` suffix for Ollama.

**Implementation Details:**
- Function: `ollama_embedding()` in [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py:13-34]()
- Client: `AsyncClient` from [src/server/api/memobase_server/llms/embeddings/utils.py:39-46]()
- API endpoint: `CONFIG.embedding_base_url/api/embed` [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py:22]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py:1-35](), [src/server/api/example_config/ollama_embedding/config.yaml:5-9]()

### LM Studio

The LM Studio provider supports local embeddings from LM Studio's server.

**Implementation Details:**
- Function: `lmstudio_embedding()` in [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py:12-33]()
- Client: `AsyncClient` from [src/server/api/memobase_server/llms/embeddings/utils.py:30-37]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py:1-34](), [src/server/api/memobase_server/llms/embeddings/utils.py:30-37]()

---

## Configuration System

Embedding service configuration is managed through `config.yaml` and environment variables with the `MEMOBASE_` prefix.

### Required Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `embedding_provider` | string | Provider name: `openai`, `jina`, `ollama`, or `lmstudio` |
| `embedding_api_key` | string | API key for authentication |
| `embedding_base_url` | string | Base URL for embedding API |
| `embedding_model` | string | Model identifier (e.g., `text-embedding-3-small`) |
| `embedding_dim` | integer | Vector dimension (must match model output) |
| `enable_event_embedding` | boolean | Enable/disable event embedding feature |

**Sources:** [src/server/readme.md:23-32](), [src/server/api/example_config/ollama_embedding/config.yaml:5-9]()

---

## Vector Storage and Database Integration

Embeddings are stored in PostgreSQL using the `pgvector` extension.

### Database Schema with Vector Columns

**Data Persistence Flow: Code Entity Space to Storage Space**

```mermaid
graph LR
    subgraph "ORM Model Space"
        UserEvent["UserEvent Class in models/database.py"]
        UserEventGist["UserEventGist Class in models/database.py"]
    end
    
    subgraph "SQLAlchemy Mapping"
        VectorCol["mapped_column(Vector(dim=CONFIG.embedding_dim))"]
    end
    
    subgraph "PostgreSQL Storage"
        TableEvent["user_events table"]
        TableGist["user_event_gists table"]
        PGVector["pgvector extension"]
    end
    
    UserEvent -- "defines" --> VectorCol
    UserEventGist -- "defines" --> VectorCol
    VectorCol -- "maps to" --> TableEvent
    VectorCol -- "maps to" --> TableGist
    TableEvent -- "uses" --> PGVector
    TableGist -- "uses" --> PGVector
```

Both `UserEvent` and `UserEventGist` tables contain vector columns:

```python
embedding: Mapped[Vector] = mapped_column(
    Vector(dim=CONFIG.embedding_dim), nullable=True, default=None
)
```

**Sources:** [src/server/api/memobase_server/models/database.py:484-486](), [src/server/api/memobase_server/models/database.py:553-555](), [src/server/api/memobase_server/models/database.py:40]()

---

## Dimension Validation

Memobase enforces strict dimension matching between configuration and database schema.

### Validation Logic

1. **Startup Sanity Check:** `check_embedding_sanity()` embeds a test string "Hello, world!" and verifies the returned dimension against `CONFIG.embedding_dim` [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]().
2. **Database Metadata Check:** `check_legal_embedding_dim()` queries `pg_attribute` to ensure the table's `embedding` column matches the configured dimension [src/server/api/memobase_server/models/database.py:56-100]().

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37](), [src/server/api/memobase_server/models/database.py:56-100]()

---

## Telemetry and Monitoring

Embedding operations are instrumented for monitoring and token usage tracking.

### Metrics Collection in `get_embedding`

- **Token Counting:** Uses `get_encoded_tokens()` to calculate total tokens for the request [src/server/api/memobase_server/llms/embeddings/__init__.py:54]().
- **Counter Metric:** `CounterMetricName.EMBEDDING_TOKENS` is incremented per project [src/server/api/memobase_server/llms/embeddings/__init__.py:55-59]().
- **Histogram Metric:** `HistogramMetricName.EMBEDDING_LATENCY_MS` records the duration of the API call [src/server/api/memobase_server/llms/embeddings/__init__.py:60-64]().

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:40-66](), [src/server/api/memobase_server/telemetry.py:1-20]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [src/client/memobase-go/core/client.go](src/client/memobase-go/core/client.go)
- [src/client/memobase-go/core/client_test.go](src/client/memobase-go/core/client_test.go)
- [src/client/memobase-go/core/types.go](src/client/memobase-go/core/types.go)
- [src/client/memobase-go/core/types_test.go](src/client/memobase-go/core/types_test.go)
- [src/client/memobase-go/core/user.go](src/client/memobase-go/core/user.go)
- [src/client/memobase-go/core/user_test.go](src/client/memobase-go/core/user_test.go)
- [src/client/memobase-go/examples/main.go](src/client/memobase-go/examples/main.go)
- [src/client/memobase-go/go.mod](src/client/memobase-go/go.mod)
- [src/client/memobase-go/go.sum](src/client/memobase-go/go.sum)
- [src/client/memobase-go/network/network.go](src/client/memobase-go/network/network.go)
- [src/client/memobase-ts/README.md](src/client/memobase-ts/README.md)
- [src/client/memobase-ts/jsr.json](src/client/memobase-ts/jsr.json)
- [src/client/memobase-ts/package-lock.json](src/client/memobase-ts/package-lock.json)
- [src/client/memobase-ts/package.json](src/client/memobase-ts/package.json)
- [src/client/memobase-ts/src/client.ts](src/client/memobase-ts/src/client.ts)
- [src/client/memobase-ts/src/types.ts](src/client/memobase-ts/src/types.ts)
- [src/client/memobase-ts/src/user.ts](src/client/memobase-ts/src/user.ts)
- [src/client/memobase-ts/tests/client.test.ts](src/client/memobase-ts/tests/client.test.ts)
- [src/client/memobase-ts/tests/user.test.ts](src/client/memobase-ts/tests/user.test.ts)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)

</details>



The Memobase Client SDKs provide programmatic access to the Memobase API across multiple programming languages. These SDKs enable developers to integrate user memory functionality into AI applications, handling user profiles, conversation data, events, and context generation. The SDKs abstract the underlying REST API calls and provide language-specific interfaces for memory operations.

For information about the server-side API endpoints that these SDKs interact with, see [API Reference](#7). For details about the data models used throughout the SDKs, see [Data Models](#5).

## Available SDKs

Memobase provides official SDKs for three programming languages, each offering similar functionality with language-appropriate patterns and conventions.

| SDK | Package Name | Installation | Version |
|-----|--------------|--------------|---------|
| Python | `memobase` | `pip install memobase` | 0.0.27 |
| TypeScript/JavaScript | `@memobase/memobase` | `npm install @memobase/memobase` | 0.0.18 |
| Go | `memobase-go` | `go get github.com/memodb-io/memobase/src/client/memobase-go` | Latest |

Sources: [src/client/memobase/__init__.py:7-7](), [src/client/memobase-ts/package.json:2-3](), [src/client/memobase-go/go.mod:1-3]()

## SDK Architecture Overview

The following diagram shows how the client SDKs relate to the Memobase server architecture and the core entities defined in the code:

**Client SDK Architecture**
```mermaid
graph TB
    subgraph "Client Applications"
        PyApp["Python Application"]
        JSApp["JS/TS Application"]  
        GoApp["Go Application"]
    end
    
    subgraph "Python Code Space"
        MemoBaseClient["MemoBaseClient"]
        AsyncMemoBaseClient["AsyncMemoBaseClient"]
        User["User"]
        AsyncUser["AsyncUser"]
        ChatBlob["ChatBlob"]
    end
    
    subgraph "TypeScript Code Space"
        TSMemoBaseClient["MemoBaseClient"]
        TSUser["User"]
        TSBlob["Blob"]
        TSChatBlob["ChatBlob"]
    end
    
    subgraph "Go Code Space"
        GoMemoBaseClient["core.MemoBaseClient"]
        GoUser["core.User"]
        GoBlob["blob.BlobInterface"]
    end
    
    subgraph "Server API Layer"
        HealthCheck["/healthcheck"]
        UsersAPI["/users"]
        BlobsAPI["/blobs/insert/{user_id}"]
        ProfilesAPI["/users/profile/{user_id}"]
        BufferAPI["/users/buffer/{user_id}/{blob_type}"]
    end
    
    PyApp --> MemoBaseClient
    JSApp --> TSMemoBaseClient
    GoApp --> GoMemoBaseClient
    
    MemoBaseClient --> User
    AsyncMemoBaseClient --> AsyncUser
    TSMemoBaseClient --> TSUser
    GoMemoBaseClient --> GoUser
    
    User -- "httpx.Client" --> UsersAPI
    AsyncUser -- "httpx.AsyncClient" --> BlobsAPI
    TSUser -- "fetch" --> ProfilesAPI
    GoUser -- "http.Client" --> BufferAPI
```

Sources: [src/client/memobase/core/entry.py:29-48](), [src/client/memobase/core/async_entry.py:28-47](), [src/client/memobase-ts/src/client.ts:5-25](), [src/client/memobase-go/core/user.go:14-18]()

## Core SDK Operations

All SDKs provide a consistent set of operations mapped to the underlying REST API. The following diagram illustrates the relationship between SDK methods and API endpoints:

**SDK Method to API Endpoint Mapping**
```mermaid
graph LR
    subgraph "Client SDK Methods"
        ping["ping()"]
        addUser["add_user() / addUser()"]
        insert["insert() / Insert()"]
        profile["profile() / Profile()"]
        event["event() / Event()"]
        context["context() / Context()"]
        flush["flush() / Flush()"]
    end
    
    subgraph "Server API Endpoints"
        R_health["/healthcheck"]
        R_users["/users"]
        R_blobs["/blobs/insert/{user_id}"]
        R_profile["/users/profile/{user_id}"]
        R_event["/users/event/{user_id}"]
        R_context["/users/context/{user_id}"]
        R_buffer["/users/buffer/{user_id}/{blob_type}"]
    end
    
    ping --> R_health
    addUser --> R_users
    insert --> R_blobs
    profile --> R_profile
    event --> R_event
    context --> R_context
    flush --> R_buffer
```

Sources: [src/client/memobase/core/entry.py:54-108](), [src/client/memobase/core/entry.py:136-240](), [src/client/memobase-ts/src/client.ts:38-120](), [src/client/memobase-go/core/user.go:20-155]()

## SDK Sub-pages

For detailed documentation on each SDK, please refer to the following pages:

### [Python SDK](#4.1)
Covers the `MemoBaseClient` and `AsyncMemoBaseClient` classes. Details how to use `ChatBlob`, `SummaryBlob`, and `DocBlob` with both synchronous and asynchronous `User` instances.
For details, see [Python SDK](#4.1).

### [JavaScript/TypeScript SDK](#4.2)
Covers the Node.js/Deno compatible SDK using `fetch` and `zod` for type safety. Includes details on `MemoBaseClient` and `User` classes in the `@memobase/memobase` package.
For details, see [JavaScript/TypeScript SDK](#4.2).

### [Go SDK](#4.3)
Covers the Go implementation, including `core.MemoBaseClient` and `core.User`. Details the `blob.BlobInterface` and how to perform CRUD operations in Go.
For details, see [Go SDK](#4.3).

### [Usage Patterns and Best Practices](#4.4)
Explains common strategies for integrating Memobase into your application, including when to `flush` buffers, how to optimize `context` generation for LLM token limits, and using the OpenAI patch for seamless memory integration.
For details, see [Usage Patterns and Best Practices](#4.4).

## Authentication and Configuration

All SDKs use Bearer token authentication and support both environment variable and explicit configuration:

| Configuration | Environment Variable | Default Value |
|---------------|---------------------|---------------|
| API Key | `MEMOBASE_API_KEY` | Required |
| Project URL | `MEMOBASE_PROJECT_URL` | `https://api.memobase.dev` |
| API Version | - | `api/v1` |

Sources: [src/client/memobase/core/entry.py:30-48](), [src/client/memobase-ts/src/client.ts:9-25](), [src/client/memobase-go/core/client_test.go:12-14]()

## Error Handling

All SDKs implement consistent error handling patterns:
- HTTP errors are caught and logged or wrapped in SDK-specific exception types.
- Network timeouts default to 60 seconds (in Python/httpx).
- Authentication failures return clear error messages if the `api_key` is missing.

Sources: [src/client/memobase/core/entry.py:37-39](), [src/client/memobase/core/entry.py:47-47](), [src/client/memobase-ts/src/client.ts:16-18]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/__init__.py](src/client/memobase/core/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/blob.py](src/client/memobase/core/blob.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/type.py](src/client/memobase/core/type.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/memobase/error.py](src/client/memobase/error.py)
- [src/client/tests/__init__.py](src/client/tests/__init__.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/build_init_sql.py](src/server/api/build_init_sql.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)
- [src/server/script/sync-types.sh](src/server/script/sync-types.sh)

</details>



The Python SDK provides a comprehensive client library for interacting with the Memobase user memory backend. This document covers the synchronous and asynchronous Python client implementations, their core classes, data models, and usage patterns. The SDK abstracts the underlying REST API calls and provides a Pythonic interface for user memory management, data ingestion, profile operations, and context generation.

For information about the underlying REST API that this SDK communicates with, see [API Reference](). For details about the data models and schemas used by the SDK, see [Data Models]().

## Architecture Overview

The Python SDK is structured around two main client classes and their associated user management classes, providing both synchronous and asynchronous interfaces to the Memobase API.

### SDK Class Hierarchy

```mermaid
graph TB
    subgraph "Synchronous Interface [src/client/memobase/core/entry.py]"
        MemoBaseClient["MemoBaseClient"]
        User["User"]
        MemoBaseClient --> User
    end
    
    subgraph "Asynchronous Interface [src/client/memobase/core/async_entry.py]"
        AsyncMemoBaseClient["AsyncMemoBaseClient"]
        AsyncUser["AsyncUser"]
        AsyncMemoBaseClient --> AsyncUser
    end
    
    subgraph "Data Models [src/client/memobase/core/blob.py]"
        UserProfile["UserProfile"]
        UserEventData["UserEventData"]
        ChatBlob["ChatBlob"]
        DocBlob["DocBlob"]
        SummaryBlob["SummaryBlob"]
        BlobData["BlobData"]
    end
    
    subgraph "Network Layer [src/client/memobase/network.py]"
        httpx_Client["httpx.Client"]
        httpx_AsyncClient["httpx.AsyncClient"]
        unpack_response["unpack_response"]
    end
    
    subgraph "Error Handling [src/client/memobase/error.py]"
        ServerError["ServerError"]
        LOG["LOG"]
    end
    
    MemoBaseClient --> httpx_Client
    AsyncMemoBaseClient --> httpx_AsyncClient
    User --> unpack_response
    AsyncUser --> unpack_response
    
    User --> UserProfile
    User --> UserEventData
    User --> ChatBlob
    AsyncUser --> UserProfile
    AsyncUser --> UserEventData
    AsyncUser --> ChatBlob
    
    User --> ServerError
    AsyncUser --> ServerError
```

Sources: [src/client/memobase/__init__.py:1-9](), [src/client/memobase/core/entry.py:30-48](), [src/client/memobase/core/async_entry.py:29-47](), [src/client/memobase/core/blob.py:31-78]()

### API Communication Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MemoBaseClient [src/client/memobase/core/entry.py]"
    participant User as "User [src/client/memobase/core/entry.py]"
    participant HTTP as "httpx.Client"
    participant API as "Memobase API"
    
    App->>Client: Initialize with api_key
    Client->>HTTP: Create HTTP client
    
    App->>Client: get_user(user_id)
    Client->>HTTP: GET /users/{user_id}
    HTTP->>API: HTTP Request
    API->>HTTP: User data response
    HTTP->>Client: Response
    Client->>User: Create User instance
    Client->>App: Return User
    
    App->>User: insert(blob_data)
    User->>HTTP: POST /blobs/insert/{user_id}
    HTTP->>API: Blob data
    API->>HTTP: Success response
    HTTP->>User: Response
    User->>App: Return blob_id
    
    App->>User: context(max_token_size=1000)
    User->>HTTP: GET /users/context/{user_id}
    HTTP->>API: Context request
    API->>HTTP: Generated context
    HTTP->>User: Response
    User->>App: Return context string
```

Sources: [src/client/memobase/core/entry.py:42-52](), [src/client/memobase/core/entry.py:89-97](), [src/client/memobase/core/entry.py:136-144](), [src/client/memobase/core/entry.py:300-313]()

## Core Classes

### MemoBaseClient

The `MemoBaseClient` class serves as the main entry point for synchronous operations. It handles authentication, HTTP client initialization, and project-level operations.

| Method | Description | Return Type |
|--------|-------------|-------------|
| `ping()` | Health check endpoint | `bool` |
| `get_config()` | Get profile configuration | `str` |
| `update_config(config)` | Update profile configuration | `bool` |
| `get_usage()` | Get project usage statistics | `dict` |
| `add_user(data, id)` | Create new user | `str` |
| `get_user(user_id)` | Get user instance | `User` |
| `get_or_create_user(user_id)` | Get or create user | `User` |
| `delete_user(user_id)` | Delete user | `bool` |
| `get_all_users()` | List all users | `list[dict]` |

The client initializes with authentication and base URL configuration:

```python
# From src/client/memobase/core/entry.py:35-48
def __post_init__(self):
    self.api_key = self.api_key or os.getenv("MEMOBASE_API_KEY")
    assert (
        self.api_key is not None
    ), "api_key of memobase client is required..."
    self.base_url = str(HttpUrl(self.project_url)) + self.api_version.strip("/")

    self._client = httpx.Client(
        base_url=self.base_url,
        headers={
            "Authorization": f"Bearer {self.api_key}",
        },
        timeout=60,
    )
```

Sources: [src/client/memobase/core/entry.py:30-128]()

### User Class

The `User` class represents a specific user and provides methods for user-specific operations including data ingestion, profile management, and context generation.

#### Data Operations

| Method | Description | Parameters |
|--------|-------------|------------|
| `insert(blob_data, sync)` | Insert blob data | `Blob`, `bool` [src/client/memobase/core/entry.py:136]() |
| `get(blob_id)` | Retrieve blob by ID | `str` [src/client/memobase/core/entry.py:145]() |
| `get_all(blob_type, page, page_size)` | List blobs by type | `BlobType`, `int`, `int` [src/client/memobase/core/entry.py:151]() |
| `delete(blob_id)` | Delete blob | `str` [src/client/memobase/core/entry.py:159]() |
| `flush(blob_type, sync)` | Process buffer | `BlobType`, `bool` [src/client/memobase/core/entry.py:165]() |

#### Profile Management

| Method | Description | Parameters |
|--------|-------------|------------|
| `profile(...)` | Get user profiles | Various filtering options [src/client/memobase/core/entry.py:197]() |
| `add_profile(content, topic, sub_topic)` | Add new profile | `str`, `str`, `str` [src/client/memobase/core/entry.py:173]() |
| `update_profile(...)` | Update profile | `str`, `str`, `str`, `str` [src/client/memobase/core/entry.py:236]() |
| `delete_profile(profile_id)` | Delete profile | `str` [src/client/memobase/core/entry.py:253]() |

#### Event Management

| Method | Description | Parameters |
|--------|-------------|------------|
| `event(...)` | Get user events | `int`, `int`, `bool` [src/client/memobase/core/entry.py:259]() |
| `search_event(...)` | Search events | `str`, `int`, `float`, `int` [src/client/memobase/core/entry.py:273]() |
| `update_event(event_id, event_data)` | Update event | `str`, `dict` [src/client/memobase/core/entry.py:288]() |
| `delete_event(event_id)` | Delete event | `str` [src/client/memobase/core/entry.py:294]() |

#### Context Generation

The `context()` method is the primary interface for generating user memory context for AI applications:

```python
# From src/client/memobase/core/entry.py:300-313
def context(
    self,
    max_token_size: int = 1000,
    prefer_topics: list[str] = None,
    only_topics: list[str] = None,
    max_subtopic_size: int = None,
    topic_limits: dict[str, int] = None,
    profile_event_ratio: float = None,
    require_event_summary: bool = None,
    chats: list[OpenAICompatibleMessage] = None,
    event_similarity_threshold: float = None,
    customize_context_prompt: str = None,
    full_profile_and_only_search_event: bool = None,
) -> str:
```

Sources: [src/client/memobase/core/entry.py:130-351]()

### Asynchronous Classes

The SDK provides complete async equivalents: `AsyncMemoBaseClient` and `AsyncUser`. These classes mirror the synchronous API but return awaitable coroutines using `httpx.AsyncClient`.

#### Context Manager Support

```python
# From src/client/memobase/core/async_entry.py:135-139
async def __aenter__(self):
    return self

async def __aexit__(self, exc_type, exc_val, exc_tb):
    await self.close()
```

Sources: [src/client/memobase/core/async_entry.py:28-140]()

## Data Models and Blob Types

### Blob System

The SDK supports multiple blob types for different data ingestion scenarios, defined in `src/client/memobase/core/blob.py`.

```mermaid
graph TB
    subgraph "Blob Types [src/client/memobase/core/blob.py]"
        BlobType["BlobType enum"]
        ChatBlob["ChatBlob"]
        DocBlob["DocBlob"]
        SummaryBlob["SummaryBlob"]
        CodeBlob["CodeBlob"]
        TranscriptBlob["TranscriptBlob"]
        BlobData["BlobData"]
    end
    
    subgraph "Message Types"
        OpenAICompatibleMessage["OpenAICompatibleMessage"]
        TranscriptStamp["TranscriptStamp"]
    end
    
    BlobType --> ChatBlob
    BlobType --> DocBlob
    BlobType --> SummaryBlob
    BlobType --> CodeBlob
    BlobType --> TranscriptBlob
    
    ChatBlob --> OpenAICompatibleMessage
    TranscriptBlob --> TranscriptStamp
    
    BlobData -- "to_blob()" --> ChatBlob
    BlobData -- "to_blob()" --> DocBlob
    BlobData -- "to_blob()" --> SummaryBlob
```

Sources: [src/client/memobase/core/blob.py:8-103]()

### User Profile Structure

Profiles are organized by `topic` and `sub_topic`.

```python
# From src/client/memobase/core/user.py:8-14
@dataclass
class UserProfile:
    id: str
    created_at: datetime
    updated_at: datetime
    topic: str
    sub_topic: str
    content: str
```

The `profiles_to_json` utility converts a list of `UserProfile` objects into a nested dictionary structure keyed by topic and sub-topic.

Sources: [src/client/memobase/core/user.py:7-20](), [src/client/memobase/core/entry.py:17-26]()

### Event Data Structure

User events represent changes to the user profile or specific interactions, containing profile deltas and tags.

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `UserEventData` | Container for event metadata | `id`, `event_data`, `similarity` |
| `EventData` | The actual event payload | `profile_delta`, `event_tip`, `event_tags` |
| `ProfileDelta` | Individual profile change | `content`, `attributes` |
| `EventTag` | Key-value pair for tagging | `tag`, `value` |

Sources: [src/client/memobase/core/user.py:39-72]()

## Usage Patterns

### Basic Client Setup

```python
from memobase import MemoBaseClient, ChatBlob

# Initialize client [src/client/memobase/core/entry.py:30]
client = MemoBaseClient(api_key="your_api_key")

# Health check [src/client/memobase/core/entry.py:54]
if client.ping():
    print("Connection successful")

# Get or create user [src/client/memobase/core/entry.py:99]
user = client.get_or_create_user("user_123")
```

### Data Ingestion

```python
# Chat data ingestion [src/client/memobase/core/blob.py:47]
chat_blob = ChatBlob(messages=[
    {"role": "user", "content": "Hello, I'm Gus"},
    {"role": "assistant", "content": "Hi Gus, nice to meet you!"}
])

# Insert and flush [src/client/memobase/core/entry.py:136, 165]
blob_id = user.insert(chat_blob)
user.flush(sync=True)  
```

### Profile and Context Operations

```python
# Get user profiles [src/client/memobase/core/entry.py:197]
profiles = user.profile(max_token_size=1000)

# Generate context [src/client/memobase/core/entry.py:300]
context = user.context(max_token_size=1500)
```

Sources: [src/client/tests/test_user.py:57-84](), [src/client/tests/test_blob.py:7-19]()

## Error Handling

The SDK uses `ServerError` for API failures. Responses are validated using `BaseResponse` and the `unpack_response` utility.

```python
# From src/client/memobase/core/type.py:11-13
def raise_for_status(self):
    if self.errno != 0:
        raise ServerError(self.errmsg)
```

Sources: [src/client/memobase/core/type.py:6-14](), [src/client/memobase/error.py:1-5]()

---

# Page: JavaScript/TypeScript SDK

# JavaScript/TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/memobase-ts/.eslintrc.js](src/client/memobase-ts/.eslintrc.js)
- [src/client/memobase-ts/.prettierignore](src/client/memobase-ts/.prettierignore)
- [src/client/memobase-ts/.prettierrc.json](src/client/memobase-ts/.prettierrc.json)
- [src/client/memobase-ts/README.md](src/client/memobase-ts/README.md)
- [src/client/memobase-ts/index.ts](src/client/memobase-ts/index.ts)
- [src/client/memobase-ts/jest.config.ts](src/client/memobase-ts/jest.config.ts)
- [src/client/memobase-ts/jsr.json](src/client/memobase-ts/jsr.json)
- [src/client/memobase-ts/package-lock.json](src/client/memobase-ts/package-lock.json)
- [src/client/memobase-ts/package.json](src/client/memobase-ts/package.json)
- [src/client/memobase-ts/scripts/format](src/client/memobase-ts/scripts/format)
- [src/client/memobase-ts/scripts/lint](src/client/memobase-ts/scripts/lint)
- [src/client/memobase-ts/src/client.ts](src/client/memobase-ts/src/client.ts)
- [src/client/memobase-ts/src/types.ts](src/client/memobase-ts/src/types.ts)
- [src/client/memobase-ts/src/user.ts](src/client/memobase-ts/src/user.ts)
- [src/client/memobase-ts/tests/client.test.ts](src/client/memobase-ts/tests/client.test.ts)
- [src/client/memobase-ts/tests/user.test.ts](src/client/memobase-ts/tests/user.test.ts)

</details>



The JavaScript/TypeScript SDK provides a client library for Node.js, Deno, and Bun to interact with the Memobase API. It implements a promise-based asynchronous interface that mirrors the core functionality of the server-side memory system, allowing developers to manage users, blobs, profiles, and events within the JavaScript ecosystem.

**Scope**: This page documents the `@memobase/memobase` package. For other client SDKs, see [Python SDK](#4.1) and [Go SDK](#4.3).

**Sources**: [src/client/memobase-ts/package.json:1-52](), [src/client/memobase-ts/README.md:25-26]()

## Installation

The SDK is distributed via NPM and JSR for compatibility across different runtimes.

| Environment | Command |
|-------------|---------|
| **Node.js / Bun** | `npm install @memobase/memobase` |
| **Deno** | `deno add jsr:@memobase/memobase` |
| **JSR (General)** | `npx jsr add @memobase/memobase` |

**Sources**: [src/client/memobase-ts/README.md:29-40](), [src/client/memobase-ts/jsr.json:1-6]()

## Architecture and Data Flow

The SDK architecture bridges the application's natural language interactions with the Memobase server's structured entities. It uses `Zod` for runtime type validation and `fetch` for network communication.

### SDK Component Mapping

The following diagram maps SDK classes and methods to the corresponding server-side concepts and endpoints.

```mermaid
graph TD
    subgraph "Application Layer"
        App["App Code"]
    end

    subgraph "SDK (Code Entity Space)"
        MBC["MemoBaseClient (client.ts)"]
        U["User (user.ts)"]
        T["Types & Schemas (types.ts)"]
    end

    subgraph "Server API (System Space)"
        HC["/healthcheck"]
        UB["/users"]
        BLB["/blobs/insert/{user_id}"]
        PRF["/users/profile/{user_id}"]
        EVT["/users/event/{user_id}"]
        CTX["/users/context/{user_id}"]
    end

    App -->|init| MBC
    MBC -->|ping()| HC
    MBC -->|addUser()| UB
    MBC -->|getUser()| U
    U -->|insert()| BLB
    U -->|profile()| PRF
    U -->|event()| EVT
    U -->|context()| CTX
    U -.->|validates with| T
```

**Sources**: [src/client/memobase-ts/src/client.ts:5-131](), [src/client/memobase-ts/src/user.ts:16-216](), [src/client/memobase-ts/src/types.ts:1-215]()

## Client Initialization

The `MemoBaseClient` is the entry point for all operations. It requires a project URL and an API key.

```typescript
import { MemoBaseClient } from '@memobase/memobase';

const client = new MemoBaseClient(
  'https://your-memobase-server.com',
  process.env.MEMOBASE_API_KEY // Or pass as string
);

// Check connectivity
const isAlive = await client.ping();
```

The constructor automatically attempts to load `MEMOBASE_API_KEY` from the environment if not explicitly provided [src/client/memobase-ts/src/client.ts:14-18]().

**Sources**: [src/client/memobase-ts/src/client.ts:9-25](), [src/client/memobase-ts/src/client.ts:38-45]()

## User Management

The client provides methods to manage users at the project level. Most user operations return a `User` instance which encapsulates the `userId` for subsequent calls.

| Method | Description | Source |
|--------|-------------|--------|
| `addUser(data?, id?)` | Creates a new user with optional metadata and custom ID. | [src/client/memobase-ts/src/client.ts:64-70]() |
| `getUser(userId, noGet?)` | Fetches an existing user's data and returns a `User` instance. | [src/client/memobase-ts/src/client.ts:95-101]() |
| `getOrCreateUser(userId)` | Convenience method to ensure a user exists. | [src/client/memobase-ts/src/client.ts:103-110]() |
| `getUsers(...)` | Lists project users with search and pagination. | [src/client/memobase-ts/src/client.ts:80-93]() |
| `deleteUser(userId)` | Removes a user and all their associated data. | [src/client/memobase-ts/src/client.ts:112-119]() |

**Sources**: [src/client/memobase-ts/src/client.ts:64-120]()

## Blob Operations

Blobs are the raw data units (chats, documents, etc.) sent to Memobase.

### Supported Blob Types
The SDK supports several blob types defined in `BlobType`: `chat`, `doc`, `image`, `code`, and `transcript` [src/client/memobase-ts/src/types.ts:8-9]().

### Inserting Data
```typescript
import { BlobType } from '@memobase/memobase';

const user = await client.getUser('user_123');
const blobId = await user.insert({
  type: 'chat',
  messages: [
    { role: 'user', content: 'My favorite color is blue.' },
    { role: 'assistant', content: 'Noted!' }
  ]
}, true); // sync = true waits for processing
```

**Sources**: [src/client/memobase-ts/src/user.ts:23-36](), [src/client/memobase-ts/src/types.ts:37-76]()

## Memory Retrieval: Profiles and Events

Memobase processes blobs into two primary memory structures: **Profiles** (long-term facts) and **Events** (short-term conversation gists).

### User Profiles
Profiles represent structured facts extracted from user interactions.

```typescript
// Fetch profiles with token limits and topic preferences
const profiles = await user.profile(
  1000,                // maxTokenSize
  ['hobbies'],         // preferTopics
  undefined,           // onlyTopics
  5                    // maxSubtopicSize
);
```

**Sources**: [src/client/memobase-ts/src/user.ts:70-111](), [src/client/memobase-ts/src/types.ts:79-87]()

### User Events and Semantic Search
Events capture the context of specific interactions. The SDK supports semantic search over these events.

```typescript
// Search for specific events
const events = await user.searchEvent('What is my favorite color?', 5, 0.5);

// Search for event gists (summaries)
const gists = await user.searchEventGist('color preferences', 3);
```

**Sources**: [src/client/memobase-ts/src/user.ts:154-188](), [src/client/memobase-ts/src/types.ts:122-164]()

## Context Generation

The `context()` method is the primary way to retrieve a formatted string suitable for LLM system prompts. It combines profiles and relevant events based on the current conversation.

```mermaid
graph LR
    subgraph "Input Parameters"
        MT["maxTokenSize"]
        CH["chats (OpenAIMessages)"]
        RT["profileEventRatio"]
    end

    subgraph "SDK User.context()"
        API_CALL["POST /users/context/{id}"]
    end

    subgraph "Output"
        CS["Context String"]
    end

    MT & CH & RT --> API_CALL
    API_CALL --> CS
```

```typescript
const context = await user.context(
  2000, // max tokens
  undefined,
  undefined,
  undefined,
  undefined,
  0.5, // 50/50 ratio between profiles and events
  true, // require summary
  [{ role: 'user', content: 'What should we talk about?' }] // current conversation
);
```

**Sources**: [src/client/memobase-ts/src/user.ts:190-216](), [src/client/memobase-ts/src/types.ts:178-181]()

## Project Configuration

The SDK allows programmatic management of the memory extraction configuration (e.g., changing the profile schema).

```typescript
// Get current YAML config
const currentConfig = await client.getConfig();

// Update config
await client.updateConfig("new_config_yaml_content");
```

**Sources**: [src/client/memobase-ts/src/client.ts:47-62]()

## Data Models and Types

The SDK uses `Zod` to ensure type safety. Key interfaces include:

| Type | Fields | Source |
|------|--------|--------|
| `OpenAICompatibleMessage` | `role`, `content`, `alias?`, `created_at?` | [src/client/memobase-ts/src/types.ts:12-18]() |
| `UserProfile` | `id`, `content`, `topic`, `sub_topic`, `created_at`, `updated_at` | [src/client/memobase-ts/src/types.ts:79-87]() |
| `UserEvent` | `id`, `event_data` (deltas, tags, tips), `created_at`, `updated_at` | [src/client/memobase-ts/src/types.ts:122-149]() |
| `ProjectUsageItem` | `date`, `total_insert`, `total_input_token`, `total_output_token` | [src/client/memobase-ts/src/types.ts:208-215]() |

**Sources**: [src/client/memobase-ts/src/types.ts:1-216]()

---

# Page: Go SDK

# Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/memobase-go/README.md](src/client/memobase-go/README.md)
- [src/client/memobase-go/blob/blob.go](src/client/memobase-go/blob/blob.go)
- [src/client/memobase-go/core/client.go](src/client/memobase-go/core/client.go)
- [src/client/memobase-go/core/client_test.go](src/client/memobase-go/core/client_test.go)
- [src/client/memobase-go/core/types.go](src/client/memobase-go/core/types.go)
- [src/client/memobase-go/core/types_test.go](src/client/memobase-go/core/types_test.go)
- [src/client/memobase-go/core/user.go](src/client/memobase-go/core/user.go)
- [src/client/memobase-go/core/user_test.go](src/client/memobase-go/core/user_test.go)
- [src/client/memobase-go/error/error.go](src/client/memobase-go/error/error.go)
- [src/client/memobase-go/examples/go.mod](src/client/memobase-go/examples/go.mod)
- [src/client/memobase-go/examples/go.sum](src/client/memobase-go/examples/go.sum)
- [src/client/memobase-go/examples/main.go](src/client/memobase-go/examples/main.go)
- [src/client/memobase-go/go.mod](src/client/memobase-go/go.mod)
- [src/client/memobase-go/go.sum](src/client/memobase-go/go.sum)
- [src/client/memobase-go/network/network.go](src/client/memobase-go/network/network.go)

</details>



The Go SDK provides a native Go client for interacting with Memobase servers. It implements the complete Memobase API, offering type-safe access to user management, memory operations, and context retrieval functionality. The SDK follows idiomatic Go patterns with explicit error handling and supports both synchronous and asynchronous processing modes.

For information about the Python SDK, see [4.1](). For the JavaScript/TypeScript SDK, see [4.2](). For general SDK usage patterns and best practices, see [4.4]().

**Sources**: [src/client/memobase-go/README.md:1-15](), [src/client/memobase-go/core/client.go:14-20]()

## Installation

Install the Go SDK using `go get`:

```bash
go get github.com/memodb-io/memobase/src/client/memobase-go
```

The SDK requires Go 1.22.3 or higher.

**Sources**: [src/client/memobase-go/README.md:5-9](), [src/client/memobase-go/go.mod:1-3]()

## Client Initialization

The SDK exposes its primary API through the `core.MemoBaseClient` struct [src/client/memobase-go/core/client.go:14-20](). Initialize a client by providing your project URL and API key:

```go
import (
    "log"
    "github.com/memodb-io/memobase/src/client/memobase-go/core"
)

func main() {
    projectURL := "YOUR_PROJECT_URL"
    apiKey := "YOUR_API_KEY"
    
    client, err := core.NewMemoBaseClient(projectURL, apiKey)
    if err != nil {
        log.Fatalf("Failed to create client: %v", err)
    }
    
    // Verify connection
    if !client.Ping() {
        log.Fatal("Failed to connect to server")
    }
}
```

The `NewMemoBaseClient` constructor [src/client/memobase-go/core/client.go:22-49]() validates the provided credentials and returns an error if initialization fails. If an empty string is passed for the API key, it attempts to load it from the `MEMOBASE_API_KEY` environment variable [src/client/memobase-go/core/client.go:24-29](). The `Ping()` method [src/client/memobase-go/core/client.go:62-71]() performs a health check against the Memobase server.

**Sources**: [src/client/memobase-go/core/client.go:22-49](), [src/client/memobase-go/core/client.go:62-71]()

## Architecture Overview

```mermaid
graph TB
    Application["Application Code"]
    
    subgraph "memobase-go SDK"
        Client["core.MemoBaseClient"]
        UserObj["core.User"]
        
        subgraph "Blob Types"
            ChatBlob["blob.ChatBlob"]
            DocBlob["blob.DocBlob"]
            BlobInterface["blob.BlobInterface"]
        end
        
        subgraph "Network Layer"
            Auth["authTransport"]
            Unpack["network.UnpackResponse"]
        end
    end
    
    subgraph "Memobase Server"
        API["FastAPI REST API"]
    end
    
    Application -->|"NewMemoBaseClient()"| Client
    Client -->|"GetUser()"| UserObj
    Client -->|"AddUser()"| API
    UserObj -->|"Insert()"| ChatBlob
    UserObj -->|"Insert()"| DocBlob
    ChatBlob --> BlobInterface
    DocBlob --> BlobInterface
    UserObj -->|"Profile(), Event(), Context()"| API
    UserObj -->|"Flush()"| API
    Client --> Auth
    Auth --> API
    API -->|"JSON Response"| Unpack
```

The SDK follows a two-tier object model: the `MemoBaseClient` [src/client/memobase-go/core/client.go:14-20]() handles project-level operations and user lookup, while `User` objects [src/client/memobase-go/core/user.go:14-18]() encapsulate all user-scoped operations including blob insertion, memory retrieval, and buffer management. All network requests are intercepted by an `authTransport` [src/client/memobase-go/core/client.go:52-60]() to inject Bearer tokens.

**Sources**: [src/client/memobase-go/core/client.go:14-60](), [src/client/memobase-go/core/user.go:14-18](), [src/client/memobase-go/network/network.go:1-31]()

## User Management

### Creating Users

Users are identified by strings. You can either provide your own ID (typically a UUID) or let Memobase generate one:

```go
// Add User with custom metadata
data := map[string]interface{}{"tier": "premium"}
userID, err := client.AddUser(data, "custom-uuid-string")

// Or let Memobase generate one
userID, err := client.AddUser(data, "")
```

The `AddUser` method [src/client/memobase-go/core/client.go:73-107]() accepts arbitrary metadata that is stored in the `data` field of the user record.

**Sources**: [src/client/memobase-go/core/client.go:73-107]()

### Retrieving Users

Retrieve a `User` object by ID using `GetUser` [src/client/memobase-go/core/client.go:144-173]() or the convenience method `GetOrCreateUser` [src/client/memobase-go/core/client.go:175-189]():

```go
// Get user and their metadata
user, err := client.GetUser(userID, false)

// Get or create user if they don't exist
user, err := client.GetOrCreateUser(userID)
```

The `User` struct contains the `UserID`, a reference to the `ProjectClient`, and a `Fields` map containing user metadata [src/client/memobase-go/core/user.go:14-18]().

**Sources**: [src/client/memobase-go/core/client.go:144-189](), [src/client/memobase-go/core/user.go:14-18]()

### Updating and Deleting Users

```go
// Update user metadata
newData := map[string]interface{}{"tier": "enterprise"}
_, err := client.UpdateUser(userID, newData)

// Delete user (cascades to all associated data)
err := client.DeleteUser(userID)
```

**Sources**: [src/client/memobase-go/core/client.go:109-142](), [src/client/memobase-go/core/client.go:191-209]()

## Data Insertion with Blobs

Memobase stores user data as "blobs" — typed data containers. The SDK defines a `BlobInterface` [src/client/memobase-go/blob/blob.go:15-21]() that all blob types must implement.

### Blob Types

The SDK supports several blob types:
- `ChatBlob`: For conversation messages [src/client/memobase-go/blob/blob.go:50-54]()
- `DocBlob`: For unstructured text documents [src/client/memobase-go/blob/blob.go:71-74]()

```mermaid
graph TB
    subgraph "blob Package"
        Interface["BlobInterface"]
        Base["BaseBlob"]
        Chat["ChatBlob"]
        Doc["DocBlob"]
    end
    
    Base -->|"implements"| Interface
    Chat -->|"embeds"| Base
    Doc -->|"embeds"| Base
    
    Chat -->|"Role/Content"| Msg["OpenAICompatibleMessage"]
```

**Sources**: [src/client/memobase-go/blob/blob.go:1-80]()

### Inserting Blobs

```go
import "github.com/memodb-io/memobase/src/client/memobase-go/blob"

doc := &blob.DocBlob{
    BaseBlob: blob.BaseBlob{Type: blob.DocType},
    Content:  "The user's favorite color is blue.",
}

// Insert blob. Set sync=true to wait for processing.
blobID, err := user.Insert(doc, false)
```

The `Insert` method [src/client/memobase-go/core/user.go:20-56]() takes a `BlobInterface` and a `sync` boolean. If `sync` is true, the request includes the `wait_process=true` query parameter [src/client/memobase-go/core/user.go:36]().

**Sources**: [src/client/memobase-go/core/user.go:20-56]()

## Memory Operations

### Buffer Management

Memobase uses a buffering system. You can manually trigger a flush to process buffered blobs into profiles and events:

```go
// Flush chat blobs
err := user.Flush(blob.ChatType, true)
```

The `Flush` method [src/client/memobase-go/core/user.go:142-155]() triggers the processing pipeline for the specified `blobType`.

**Sources**: [src/client/memobase-go/core/user.go:142-155]()

### Retrieving User Profiles

Profiles are retrieved using the `Profile` method [src/client/memobase-go/core/user.go:239-286](), which accepts `ProfileOptions` for filtering and token budgeting:

```go
options := &core.ProfileOptions{
    MaxTokenSize: 1000,
    PreferTopics: []string{"personal_info"},
}
profiles, err := user.Profile(options)
```

Profiles are returned as `UserProfileData` structs [src/client/memobase-go/core/types.go:9-18]().

**Sources**: [src/client/memobase-go/core/user.go:239-286](), [src/client/memobase-go/core/types.go:9-18]()

### Searching Events

The SDK provides two methods for semantic search over user events:

1.  **`SearchEvent`**: Searches the full event data [src/client/memobase-go/core/user.go:384-405]().
2.  **`SearchEventGist`**: Searches over event "gists" (short summaries) for more focused retrieval [src/client/memobase-go/core/user.go:407-428]().

```go
// Semantic search for events from the last 7 days
events, err := user.SearchEvent("hobbies", 10, 0.5, 7)
```

**Sources**: [src/client/memobase-go/core/user.go:384-428]()

## Context Retrieval

The `Context` method [src/client/memobase-go/core/user.go:336-382]() generates a formatted string of user memory suitable for insertion into LLM system prompts:

```go
options := &core.ContextOptions{
    MaxTokenSize: 2000,
}
contextStr, err := user.Context(options)
```

This method calls the `/users/context/{user_id}` endpoint, which aggregates profiles and events based on the provided `ContextOptions` [src/client/memobase-go/core/user.go:294-301]().

**Sources**: [src/client/memobase-go/core/user.go:336-382]()

## Project Configuration

You can manage the project's profile extraction configuration (YAML format) through the client:

```go
// Get current config
config, err := client.GetConfig()

// Update config
err = client.UpdateConfig("language: en\ntopics: ...")
```

**Sources**: [src/client/memobase-go/core/client.go:212-260]()

## Type Definitions

The SDK uses several key structs for data exchange:

| Struct | Purpose | File |
| :--- | :--- | :--- |
| `UserProfileData` | Represents a single memory profile entry | [src/client/memobase-go/core/types.go:9-18]() |
| `UserEventData` | Represents a processed event with profile deltas | [src/client/memobase-go/core/types.go:36-42]() |
| `UserGistEventData`| Represents a summarized event for search | [src/client/memobase-go/core/types.go:45-53]() |
| `BaseResponse` | Standard API response wrapper | [src/client/memobase-go/network/network.go:10-14]() |

**Sources**: [src/client/memobase-go/core/types.go:1-75](), [src/client/memobase-go/network/network.go:10-14]()

---

# Page: Usage Patterns and Best Practices

# Usage Patterns and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/openai_memory.py](assets/openai_memory.py)
- [assets/tutorials/livekit+memobase/.env.example](assets/tutorials/livekit+memobase/.env.example)
- [assets/tutorials/livekit+memobase/livekit_example.py](assets/tutorials/livekit+memobase/livekit_example.py)
- [assets/tutorials/livekit+memobase/readme.md](assets/tutorials/livekit+memobase/readme.md)
- [assets/tutorials/livekit+memobase/requirements.txt](assets/tutorials/livekit+memobase/requirements.txt)
- [docs/site/api-reference/prompt/get_context.mdx](docs/site/api-reference/prompt/get_context.mdx)
- [docs/site/features/context.mdx](docs/site/features/context.mdx)
- [docs/site/features/message.mdx](docs/site/features/message.mdx)
- [docs/site/features/profile/profile_filter.mdx](docs/site/features/profile/profile_filter.mdx)
- [docs/site/features/profile/profile_search.mdx](docs/site/features/profile/profile_search.mdx)
- [docs/site/images/dify_memobase_dashboard.png](docs/site/images/dify_memobase_dashboard.png)
- [docs/site/images/dify_memobase_flush_workflow_example.png](docs/site/images/dify_memobase_flush_workflow_example.png)
- [docs/site/images/dify_memobase_marketplace.png](docs/site/images/dify_memobase_marketplace.png)
- [docs/site/images/dify_memobase_workflow.png](docs/site/images/dify_memobase_workflow.png)
- [docs/site/images/openai_client.png](docs/site/images/openai_client.png)
- [docs/site/practices/bad.mdx](docs/site/practices/bad.mdx)
- [docs/site/practices/openai.mdx](docs/site/practices/openai.mdx)
- [docs/site/practices/tips.mdx](docs/site/practices/tips.mdx)
- [docs/site/templates/dify.mdx](docs/site/templates/dify.mdx)
- [docs/site/templates/livekit.mdx](docs/site/templates/livekit.mdx)
- [docs/site/templates/ollama.mdx](docs/site/templates/ollama.mdx)
- [docs/site/templates/openai.mdx](docs/site/templates/openai.mdx)
- [src/client/memobase/patch/__init__.py](src/client/memobase/patch/__init__.py)
- [src/client/memobase/patch/openai.py](src/client/memobase/patch/openai.py)
- [src/client/memobase/utils.py](src/client/memobase/utils.py)

</details>



This document covers recommended usage patterns and best practices for integrating Memobase client SDKs into your applications. It focuses on common implementation scenarios, context optimization, error handling, the OpenAI patch, and integration templates for platforms like Dify.

## Client Initialization Patterns

### Standard Initialization

The client initialization pattern is consistent across all SDKs. The client requires a project URL and API key for authentication.

**Python Synchronous Client:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(
    project_url="http://localhost:8019",  # or "https://api.memobase.dev"
    api_key="secret"  # or "sk-proj-xxxxx" for cloud
)
```

**Python Asynchronous Client:**

```python
from memobase import AsyncMemoBaseClient

async_client = AsyncMemoBaseClient(
    project_url="http://localhost:8019",
    api_key="secret"
)
```

The client automatically loads the API key from the `MEMOBASE_API_KEY` environment variable if not provided explicitly [src/client/memobase/core/entry.py:36-39]().

### Connection Validation

Always validate connectivity after initialization using the `ping()` method:

```python
# Synchronous
assert client.ping()

# Asynchronous
assert await async_client.ping()
```

This sends a request to the `/healthcheck` endpoint and ensures the server is reachable before proceeding with operations [src/client/memobase/core/entry.py:54-63]().

## Buffer Management Best Practices

Memobase uses a **buffer system** to optimize processing costs and efficiency by preventing immediate LLM extraction for every single message [docs/site/templates/dify.mdx:46-49]().

### Flush Strategies

| Strategy | Description | Best Use Case |
| :--- | :--- | :--- |
| **Automatic Flush** | Triggers when the buffer reaches a token threshold (e.g., 512 or 1024 tokens) or an idle timeout [docs/site/templates/dify.mdx:48-49](). | General production use where real-time profile updates aren't critical. |
| **Manual Flush** | Triggered via `user.flush()` or `client.flush(user_id)`. | Testing, debugging, or critical information updates [docs/site/templates/dify.mdx:50-51](). |
| **Session End Flush** | Calling flush when a user closes a chat or leaves the application. | Ensuring the long-term memory is fully updated before the next session [docs/site/templates/dify.mdx:55-55](). |

### Manual Flush Implementation

```python
# Python SDK
user.flush(sync=True) # Blocks until processing is complete

# OpenAI Patch helper
client.flush("user_id") # Patched method on OpenAI client
```

Avoid flushing after every single message as it significantly increases token consumption and costs [docs/site/templates/dify.mdx:58-58]().

Sources: [docs/site/templates/dify.mdx:44-58](), [src/client/memobase/patch/openai.py:70-75](), [docs/site/practices/tips.mdx:54-59]()

## OpenAI Integration Pattern

The `openai_memory` patch allows you to add long-term memory to standard OpenAI calls without changing your prompt logic [docs/site/practices/openai.mdx:9-10]().

### The Patch Pattern

```python
from openai import OpenAI
from memobase import MemoBaseClient
from memobase.patch.openai import openai_memory

# 1. Initialize standard clients
client = OpenAI()
mb_client = MemoBaseClient(project_url="...", api_key="...")

# 2. Apply the patch
client = openai_memory(client, mb_client)

# 3. Use with user_id to enable memory
response = client.chat.completions.create(
    messages=[{"role": "user", "content": "My name is Gus"}],
    model="gpt-4o",
    user_id="user_123" # Triggers Memobase logic
)
```

### Data Flow in OpenAI Patch

The patch wraps `client.chat.completions.create` to handle context injection and memory storage automatically [src/client/memobase/patch/openai.py:102-179]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'My name is Gus'"]
        AIResponse["'Hello Gus!'"]
    end

    subgraph "Code Entity Space"
        OP["openai_memory patch"]
        MB["MemoBaseClient"]
        OAI["OpenAI SDK"]
        UCI["user_context_insert"]
        AMU["add_message_to_user"]
    end

    UserQuery --> OP
    OP --> UCI
    UCI -->|"u.context()"| MB
    MB -->|"System Prompt Injection"| OAI
    OAI --> AIResponse
    AIResponse --> AMU
    AMU -->|"threading.Thread(user.insert)"| MB
```

**OpenAI Patch Execution Flow**

Sources: [src/client/memobase/patch/openai.py:102-179](), [docs/site/practices/openai.mdx:100-124](), [assets/openai_memory.py:11-48]()

## Context Optimization and Filtering

To manage costs and prevent context window overflow, use Memobase's filtering parameters during retrieval [docs/site/features/profile/profile_filter.mdx:7-8]().

### Rule-Based vs. Semantic Filtering

1.  **Rule-Based**: Use `max_token_size`, `only_topics`, or `prefer_topics` to set hard constraints [docs/site/features/profile/profile_filter.mdx:11-15]().
2.  **Context-Aware (Semantic)**: Pass the current chat history to `user.context(chats=...)`. Memobase uses an LLM to select the most relevant memory attributes for that specific conversation [docs/site/features/profile/profile_filter.mdx:19-25]().

### Example: Targeted Retrieval

```python
# Retrieve only food interests and city for a restaurant recommendation
contextual_profile = user.profile(
    chats=[{"role": "user", "content": "Find some restaurants for me"}],
    only_topics=["interests", "contact_info"],
    max_token_size=500
)
```

Sources: [docs/site/features/profile/profile_filter.mdx:9-41](), [docs/site/features/context.mdx:51-80](), [docs/site/api-reference/prompt/get_context.mdx:7-18]()

## Troubleshooting and Refinement

If memory extraction is inaccurate or cluttered, use these configuration best practices in your `config.yaml` [docs/site/practices/bad.mdx:5-7]().

### Improving Extraction Accuracy

1.  **Slot Descriptions**: Provide detailed descriptions for each profile slot to guide the extraction LLM [docs/site/practices/bad.mdx:32-33]().
2.  **Strict Mode**: Enable `strict: true` in your profile config to prevent the AI from saving information that doesn't strictly match your defined slots [docs/site/practices/bad.mdx:11-11]().
3.  **Event Theme Requirement**: Use `event_theme_requirement` to filter out irrelevant event noise (e.g., focus on user facts rather than instructions) [docs/site/practices/bad.mdx:21-25]().

### Metadata Enrichment

When inserting messages, include metadata to help the pipeline build a better timeline [docs/site/practices/tips.mdx:69-72]().

```python
user.insert(ChatBlob(messages=[
    {
        "role": "assistant",
        "content": "Hi, I'm HerAI!",
        "alias": "HerAI", # Identifies specific agent persona
        "created_at": "2025-01-14T10:00:00Z" # Maintains timeline
    }
]))
```

Sources: [docs/site/practices/bad.mdx:5-37](), [docs/site/practices/tips.mdx:9-22](), [docs/site/practices/tips.mdx:69-88]()

## Integration Templates

### Dify Workflow Pattern

In Dify, the Memobase plugin can be used to manage long-term memory for agents [docs/site/templates/dify.mdx:5-6]().

```mermaid
graph LR
    subgraph "Dify Workflow"
        START["Start Node"]
        MB_RECALL["Memobase: Recall Memory"]
        LLM["LLM Node"]
        MB_STORE["Memobase: Store Conversation"]
        MB_FLUSH["Memobase: Flush Buffer"]
        END["End Node"]
    end

    START --> MB_RECALL
    MB_RECALL -->|"Inject Context"| LLM
    LLM --> MB_STORE
    MB_STORE --> MB_FLUSH
    MB_FLUSH --> END
```

**Dify Memory Workflow with Flush**

Sources: [docs/site/templates/dify.mdx:33-42](), [docs/site/templates/dify.mdx:74-88]()

### User ID Management Pattern

For AI Role-Playing or multi-agent systems, use a one-to-many mapping between your app's user ID and Memobase user IDs [docs/site/practices/tips.mdx:61-64]().

*   **App User ID**: `user_abc`
*   **Memobase User IDs**: `user_abc_tutor`, `user_abc_writer`

This keeps memories for different agent personas distinct and prevents context contamination [docs/site/practices/tips.mdx:65-67]().

Sources: [docs/site/practices/tips.mdx:61-67]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This page provides an architectural overview of the data models used throughout Memobase. The system uses three main categories of models:

1.  **Database Models** (page 5.1): SQLAlchemy ORM models that map to PostgreSQL tables.
2.  **Blob Models** (page 5.3): Pydantic models for different types of input data.
3.  **API Response Models** (page 5.4): Pydantic models for API responses.

The data models implement strict multi-tenancy through composite primary keys and support semantic search via `pgvector` embeddings. For details on how these models are processed in the memory pipeline, see [Memory Processing Pipeline](#3.4).

## Architecture Overview

Memobase uses PostgreSQL with the `pgvector` extension for persistent storage. The database schema enforces multi-tenancy through composite primary keys `(id, project_id)` on all user-scoped entities.

### Complete Entity Relationship Diagram

```mermaid
erDiagram
    "Project" ||--o{ "User" : "contains"
    "Project" ||--|| "ProjectBilling" : "has"
    "Billing" ||--o{ "ProjectBilling" : "tracks"
    
    "User" ||--o{ "GeneralBlob" : "creates"
    "User" ||--o{ "BufferZone" : "has"
    "User" ||--o{ "UserProfile" : "has"
    "User" ||--o{ "UserEvent" : "has"
    "User" ||--o{ "UserEventGist" : "has"
    
    "GeneralBlob" ||--|| "BufferZone" : "buffered in"
    "UserEvent" ||--o{ "UserEventGist" : "summarized as"
    
    "Project" {
        string project_id PK
        string project_secret
        string profile_config
        string status
        datetime created_at
        datetime updated_at
    }
    
    "User" {
        UUID id PK
        string project_id PK,FK
        dict additional_fields
        datetime created_at
        datetime updated_at
    }
    
    "GeneralBlob" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        string blob_type
        dict blob_data
        dict additional_fields
        datetime created_at
        datetime updated_at
    }
    
    "BufferZone" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        UUID blob_id FK
        string blob_type
        string status
        int token_size
        datetime created_at
        datetime updated_at
    }
    
    "UserProfile" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        string content
        dict attributes
        datetime created_at
        datetime updated_at
    }
    
    "UserEvent" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        dict event_data
        Vector embedding
        datetime created_at
        datetime updated_at
    }
    
    "UserEventGist" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        UUID event_id FK
        dict gist_data
        Vector embedding
        datetime created_at
        datetime updated_at
    }
```
Sources: [src/server/api/memobase_server/models/database.py:127-628]()

## Model Categories

### Database Models (ORM)

The database layer uses SQLAlchemy dataclasses with the following table structure:

| Table | Primary Key | Purpose |
|-------|-------------|---------|
| `projects` | `project_id` | Project configuration and settings [src/server/api/memobase_server/models/database.py:186-210]() |
| `billings` | `id` | Usage tracking and billing information [src/server/api/memobase_server/models/database.py:127-149]() |
| `project_billings` | `(project_id, billing_id)` | Links projects to billing records [src/server/api/memobase_server/models/database.py:153-182]() |
| `users` | `(id, project_id)` | User entities within a project [src/server/api/memobase_server/models/database.py:245-282]() |
| `general_blobs` | `(id, project_id)` | Raw input data (chat, doc, etc.) [src/server/api/memobase_server/models/database.py:285-335]() |
| `buffer_zones` | `(id, project_id)` | Staging area for blob processing [src/server/api/memobase_server/models/database.py:345-408]() |
| `user_profiles` | `(id, project_id)` | Structured user facts by topic/subtopic [src/server/api/memobase_server/models/database.py:418-455]() |
| `user_events` | `(id, project_id)` | Interaction records with embeddings [src/server/api/memobase_server/models/database.py:458-511]() |
| `user_event_gists` | `(id, project_id)` | Event summaries with embeddings [src/server/api/memobase_server/models/database.py:514-567]() |

All user-scoped tables use composite primary keys `(id, project_id)` with foreign key constraints that cascade deletions. This ensures data isolation between projects. For details, see [Database Models](#5.1).

Sources: [src/server/api/memobase_server/models/database.py:127-628]()

### Blob Models (Input)

Blob models define the structure of input data. The `BlobType` enum specifies supported types:

```python
class BlobType(StrEnum):
    chat = "chat"      # Conversations
    doc = "doc"        # Documents
    summary = "summary" # Summaries
```
Sources: [src/server/api/memobase_server/models/blob.py:7-14]()

Each blob type has a corresponding Pydantic model (e.g., `ChatBlob`, `DocBlob`) that validates and structures the data. See [Blob Types](#5.3) for details.

### Response Models (Output)

API responses follow a consistent pattern using the `BaseResponse` class:

```python
class BaseResponse(BaseModel):
    data: Optional[dict] = None
    errno: CODE = CODE.SUCCESS  # 0 = success
    errmsg: str = ""
```
Sources: [src/server/api/memobase_server/models/response.py:251-255]()

Specialized response types include `UserDataResponse`, `UserProfileResponse`, and `UserEventsDataResponse`. See [API Response Models](#5.4) for the complete list.

## Multi-Tenancy Architecture

Memobase enforces strict data isolation between projects through composite primary keys.

### Composite Key Pattern

```mermaid
graph LR
    subgraph "Single-Tenant Tables"
        projects["projects<br/>PK: project_id"]
        billings["billings<br/>PK: id"]
    end
    
    subgraph "Multi-Tenant Tables"
        users["users<br/>PK: (id, project_id)"]
        general_blobs["general_blobs<br/>PK: (id, project_id)"]
        buffer_zones["buffer_zones<br/>PK: (id, project_id)"]
        user_profiles["user_profiles<br/>PK: (id, project_id)"]
        user_events["user_events<br/>PK: (id, project_id)"]
        user_event_gists["user_event_gists<br/>PK: (id, project_id)"]
    end
    
    projects -->|"FK: project_id"| users
    users -->|"FK: (user_id, project_id)"| general_blobs
    users -->|"FK: (user_id, project_id)"| buffer_zones
    users -->|"FK: (user_id, project_id)"| user_profiles
    users -->|"FK: (user_id, project_id)"| user_events
    users -->|"FK: (user_id, project_id)"| user_event_gists
```

All foreign key constraints include `project_id` and are configured with `ondelete="CASCADE"`. This ensures deleting a user removes all associated data across all multi-tenant tables.

Sources: [src/server/api/memobase_server/models/database.py:279-282](), [src/server/api/memobase_server/models/database.py:445-455]()

## Profile and Event Structure

### Profile Attributes

Profiles in the `user_profiles` table use a hierarchical `attributes` JSONB field containing `topic` and `sub_topic`.

```python
class ProfileAttributes(BaseModel):
    topic: str = Field(..., description="The topic of the profile")
    sub_topic: str = Field(..., description="The sub-topic of the profile")
```
Sources: [src/server/api/memobase_server/models/response.py:66-69]()

The system provides logic to `truncate_profiles` based on `topic_limits` or `max_token_size`. For details, see [User Profiles and Events](#5.2).

Sources: [src/server/api/memobase_server/controllers/profile.py:10-72]()

### Event Structure

Events in the `user_events` table contain rich metadata in the `event_data` field, including `event_tags` and `profile_delta`.

```python
class EventData(BaseModel):
    profile_delta: Optional[list[ProfileDelta]] = Field(
        None, description="List of profile data"
    )
    event_tip: Optional[str] = Field(None, description="Event tip")
    event_tags: Optional[list[EventTag]] = Field(None, description="List of event tags")
```
Sources: [src/server/api/memobase_server/models/response.py:103-109]()

## Vector Embeddings

The `user_events` and `user_event_gists` tables include `pgvector` columns for semantic search.

```mermaid
graph TB
    subgraph "Embedding Storage"
        UserEvent["UserEvent table"]
        UserEventGist["UserEventGist table"]
    end
    
    subgraph "Vector Column"
        embedding1["embedding: Vector(CONFIG.embedding_dim)"]
        embedding2["embedding: Vector(CONFIG.embedding_dim)"]
    end
    
    subgraph "Embedding Generation"
        providers["openai_embedding<br/>jina_embedding"]
    end
    
    subgraph "Search Operations"
        search_events["search_user_events()"]
        search_gists["search_user_event_gists()"]
    end
    
    UserEvent --> embedding1
    UserEventGist --> embedding2
    
    providers --> embedding1
    providers --> embedding2
    
    embedding1 --> search_events
    embedding2 --> search_gists
```

The embedding dimension is validated at startup with `check_legal_embedding_dim` to ensure configuration matches the database schema.

Sources: [src/server/api/memobase_server/models/database.py:56-99](), [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:13-34]()

---

# Page: Database Models

# Database Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/memobase/core/blob.py](src/client/memobase/core/blob.py)
- [src/server/api/build_init_sql.py](src/server/api/build_init_sql.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/action.py](src/server/api/memobase_server/models/action.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/script/sync-types.sh](src/server/script/sync-types.sh)

</details>



This page documents the SQLAlchemy ORM models that define the database schema for Memobase. These models are defined in [src/server/api/memobase_server/models/database.py]() and represent the core data structures for users, projects, billing, blobs, buffers, profiles, and events.

For detailed information about the structure and behavior of `UserProfile` and `UserEvent` models including their attributes and embedding usage, see **5.2 User Profiles and Events**. For information about blob types and their serialization, see **5.3 Blob Types**. For API response models, see **5.4 API Response Models**.

## Database Schema Overview

Memobase uses PostgreSQL with the `pgvector` extension for vector similarity search. All models inherit from a common `Base` class and use SQLAlchemy's declarative mapping with dataclasses via the `registry` object [src/server/api/memobase_server/models/database.py:42-43]().

### Complete Schema Diagram

```mermaid
erDiagram
    Billing ||--o{ ProjectBilling : "manages billing for"
    Project ||--o{ ProjectBilling : "has billing"
    Project ||--o{ User : "contains"
    User ||--o{ GeneralBlob : "creates"
    User ||--o{ BufferZone : "has buffers"
    User ||--o{ UserProfile : "has profiles"
    User ||--o{ UserEvent : "has events"
    User ||--o{ UserEventGist : "has gists"
    User ||--o{ UserStatus : "has statuses"
    GeneralBlob ||--o{ BufferZone : "stored in"
    UserEvent ||--o{ UserEventGist : "summarized as"

    Billing {
        uuid id "PK"
        int usage_left
        timestamp next_refill_at
        timestamp created_at
        timestamp updated_at
    }

    ProjectBilling {
        varchar project_id "PK, FK"
        uuid billing_id "PK, FK"
        timestamp created_at
    }

    Project {
        varchar project_id "PK"
        varchar project_secret
        text profile_config
        varchar status
        timestamp created_at
        timestamp updated_at
    }

    User {
        uuid id "PK"
        varchar project_id "PK, FK"
        jsonb additional_fields
        timestamp created_at
        timestamp updated_at
    }

    GeneralBlob {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        varchar blob_type
        jsonb blob_data
        jsonb additional_fields
        timestamp created_at
        timestamp updated_at
    }

    BufferZone {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        uuid blob_id "FK"
        varchar blob_type
        int token_size
        varchar status
        timestamp created_at
        timestamp updated_at
    }

    UserProfile {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        text content
        jsonb attributes
        timestamp created_at
        timestamp updated_at
    }

    UserEvent {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        jsonb event_data
        vector embedding
        timestamp created_at
        timestamp updated_at
    }

    UserEventGist {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        uuid event_id "FK"
        jsonb gist_data
        vector embedding
        timestamp created_at
        timestamp updated_at
    }

    UserStatus {
        uuid id "PK"
        varchar project_id "PK, FK"
        uuid user_id "FK"
        varchar type
        jsonb attributes
        timestamp created_at
        timestamp updated_at
    }
```

**Sources:** [src/server/api/memobase_server/models/database.py:126-629]()

## Base Model and Common Columns

All database models inherit from the `Base` class, which provides common fields for tracking entity lifecycle.

### Base Class Structure

| Column | Type | Description |
|--------|------|-------------|
| `id` | `UUID` | Primary key, auto-generated using `uuid.uuid4()` |
| `created_at` | `TIMESTAMP` | Record creation timestamp, server default `func.now()` |
| `updated_at` | `TIMESTAMP` | Last update timestamp, auto-updated via `onupdate=func.now()` |

The `Base` class is defined as an abstract dataclass:

[src/server/api/memobase_server/models/database.py:102-121]()

**Key implementation details:**
- Uses SQLAlchemy's `mapped_column` with `Mapped` type hints.
- `id` field uses `init=False` to prevent manual setting during instantiation.
- Timestamps use `server_default` for database-level defaults.
- All inheriting models get these columns automatically.

**Sources:** [src/server/api/memobase_server/models/database.py:102-121]()

## Multi-Tenancy and Composite Keys

Memobase implements multi-tenancy through `project_id` scoping. Most tables use composite primary keys combining `(id, project_id)` to ensure data isolation across projects.

### Multi-Tenancy Architecture

```mermaid
graph TB
    subgraph ProjectIsolationLayer["Project Isolation Layer"]
        ROOT["DEFAULT_PROJECT_ID = '__root__'"]
        P1["project_id = 'project-1'"]
        P2["project_id = 'project-2'"]
    end
    
    subgraph UserDataPartitioning["User Data Partitioning"]
        ROOT --> U1["User<br/>id=uuid1<br/>project_id='__root__'"]
        P1 --> U2["User<br/>id=uuid2<br/>project_id='project-1'"]
        P2 --> U3["User<br/>id=uuid3<br/>project_id='project-2'"]
    end
    
    subgraph DataIsolation["Data Isolation"]
        U1 --> B1["GeneralBlob<br/>PK: id, project_id"]
        U1 --> PR1["UserProfile<br/>PK: id, project_id"]
        U1 --> E1["UserEvent<br/>PK: id, project_id"]
        
        U2 --> B2["GeneralBlob<br/>PK: id, project_id"]
        U2 --> PR2["UserProfile<br/>PK: id, project_id"]
        U2 --> E2["UserEvent<br/>PK: id, project_id"]
    end
    
    B1 -.->|"Isolated"| B2
    PR1 -.->|"Isolated"| PR2
    E1 -.->|"Isolated"| E2
```

### Foreign Key Constraints Pattern

All foreign key relationships use composite keys to maintain referential integrity within project boundaries:

```mermaid
graph LR
    UserTable["User Table<br/>PK: id, project_id"]
    
    UserTable -->|"FK: user_id, project_id"| Blob["GeneralBlob<br/>PK: id, project_id"]
    UserTable -->|"FK: user_id, project_id"| Buffer["BufferZone<br/>PK: id, project_id"]
    UserTable -->|"FK: user_id, project_id"| Profile["UserProfile<br/>PK: id, project_id"]
    UserTable -->|"FK: user_id, project_id"| Event["UserEvent<br/>PK: id, project_id"]
```

**Implementation example:**
- User table composite primary key: [src/server/api/memobase_server/models/database.py:279-282]()
- GeneralBlob composite foreign key constraint: [src/server/api/memobase_server/models/database.py:329-335]()

**Sources:** [src/server/api/memobase_server/models/database.py:240-335]()

## Project and Billing Models

### Project Model

The `Project` model represents a tenant. Projects are essentially read-only once created, except for the `profile_config` field.

| Column | Type | Description |
|--------|------|-------------|
| `project_id` | `VARCHAR(64)` | Unique project identifier, primary key |
| `project_secret` | `VARCHAR(255)` | Authentication secret |
| `profile_config` | `TEXT` | JSON configuration for profile extraction |
| `status` | `VARCHAR(16)` | Project status (active/inactive) |

[src/server/api/memobase_server/models/database.py:186-210]()

**Special behavior:**
- Root project (`__root__`) initialized automatically via `initialize_root_project`: [src/server/api/memobase_server/models/database.py:212-237]()
- Event listeners are used to prevent unauthorized modifications to projects: [src/server/api/memobase_server/models/database.py:632-661]()

### Billing Models

The billing system tracks usage and quotas:

**Billing Table:**
| Column | Type | Description |
|--------|------|-------------|
| `usage_left` | `INTEGER` | Remaining token quota |
| `next_refill_at` | `TIMESTAMP` | Next quota refill time, calculated via `next_month_first_day` [src/server/api/memobase_server/models/database.py:47-53]() |

**ProjectBilling Table (Join Table):**
| Column | Type | Description |
|--------|------|-------------|
| `project_id` | `VARCHAR(64)` | Foreign key to Project |
| `billing_id` | `UUID` | Foreign key to Billing |

[src/server/api/memobase_server/models/database.py:127-183]()

**Sources:** [src/server/api/memobase_server/models/database.py:47-237]()

## User Model

The `User` model is the central entity owning all user-specific data. It uses a composite primary key and establishes relationships with all user-related tables.

### User Table Structure

| Column | Type | Description |
|--------|------|-------------|
| `id` | `UUID` | User identifier (part of composite PK) |
| `project_id` | `VARCHAR(64)` | Project identifier (part of composite PK, FK) |
| `additional_fields` | `JSONB` | Optional metadata |

[src/server/api/memobase_server/models/database.py:241-283]()

### User Relationships

All relationships use `cascade="all, delete-orphan"`, meaning when a User is deleted, all related records (blobs, profiles, events) are automatically purged.

**Sources:** [src/server/api/memobase_server/models/database.py:241-283]()

## Blob and Buffer Models

### GeneralBlob Model

The `GeneralBlob` model stores arbitrary blob data (chat logs, summaries, documents) before processing.

| Column | Type | Description |
|--------|------|-------------|
| `blob_type` | `VARCHAR(16)` | Type: 'chat', 'summary', 'doc', etc. (from `BlobType` [src/client/memobase/core/blob.py:22-29]()) |
| `blob_data` | `JSONB` | Serialized blob content |
| `additional_fields` | `JSONB` | Optional metadata |

[src/server/api/memobase_server/models/database.py:286-343]()

### BufferZone Model

The `BufferZone` model acts as a queue for blob processing, implementing the buffer system for cost optimization.

| Column | Type | Description |
|--------|------|-------------|
| `token_size` | `INTEGER` | Estimated token count |
| `status` | `VARCHAR(16)` | Processing status (idle, processing, done, failed) |

[src/server/api/memobase_server/models/database.py:346-416]()

**Sources:** [src/server/api/memobase_server/models/database.py:286-416](), [src/client/memobase/core/blob.py:22-29]()

## Profile and Event Models

### UserProfile Model

Stores structured user profile information in topic/subtopic hierarchy.

| Column | Type | Description |
|--------|------|-------------|
| `content` | `TEXT` | Profile content/value |
| `attributes` | `JSONB` | Metadata including `topic`, `sub_topic`, and `update_hits` |

[src/server/api/memobase_server/models/database.py:419-456]()

### UserEvent Model

Stores temporal event data with vector embeddings for semantic search.

| Column | Type | Description |
|--------|------|-------------|
| `event_data` | `JSONB` | Event details: `profile_delta`, `event_tip`, `event_tags` |
| `embedding` | `Vector` | `pgvector` embedding for semantic search |

[src/server/api/memobase_server/models/database.py:459-512]()

### UserEventGist Model

Stores compressed summaries of events for long-term retrieval.

| Column | Type | Description |
|--------|------|-------------|
| `gist_data` | `JSONB` | Compressed event summary |
| `embedding` | `Vector` | `pgvector` embedding for gist search |

[src/server/api/memobase_server/models/database.py:515-587]()

**Embedding dimension check:** The function `check_legal_embedding_dim` validates that the database vector dimension matches `CONFIG.embedding_dim` [src/server/api/memobase_server/models/database.py:56-100]().

**Sources:** [src/server/api/memobase_server/models/database.py:419-587]()

## Index Strategy

All models include composite indexes optimized for multi-tenant query patterns:

| Model | Indexes | Purpose |
|-------|---------|---------|
| `User` | `(id, project_id)` | Primary lookup within project |
| `GeneralBlob` | `(user_id, project_id, blob_type)` | Filter user's blobs by type |
| `BufferZone` | `(user_id, project_id, status)` | Query idle buffers for flush |
| `UserProfile` | `(user_id, project_id)` | User's profile lookup |
| `UserEvent` | `(user_id, project_id)` | User's events lookup |

**Sources:** [src/server/api/memobase_server/models/database.py:387-408]() (Example: BufferZone indexes)

---

# Page: User Profiles and Events

# User Profiles and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/DOC.md](docs/site/DOC.md)
- [docs/site/features/event/event.mdx](docs/site/features/event/event.mdx)
- [docs/site/features/event/event_summary.mdx](docs/site/features/event/event_summary.mdx)
- [docs/site/features/profile/profile.mdx](docs/site/features/profile/profile.mdx)
- [docs/site/features/profile/profile_desc.mdx](docs/site/features/profile/profile_desc.mdx)
- [docs/site/flat_docs.py](docs/site/flat_docs.py)
- [docs/site/references/cloud_config.mdx](docs/site/references/cloud_config.mdx)
- [docs/site/references/local_config.mdx](docs/site/references/local_config.mdx)
- [src/server/api/memobase_server/api_layer/context.py](src/server/api/memobase_server/api_layer/context.py)
- [src/server/api/memobase_server/api_layer/event.py](src/server/api/memobase_server/api_layer/event.py)
- [src/server/api/memobase_server/controllers/context.py](src/server/api/memobase_server/controllers/context.py)
- [src/server/api/memobase_server/controllers/event.py](src/server/api/memobase_server/controllers/event.py)
- [src/server/api/memobase_server/prompts/chat_context_pack.py](src/server/api/memobase_server/prompts/chat_context_pack.py)
- [src/server/api/memobase_server/prompts/user_profile_topics.py](src/server/api/memobase_server/prompts/user_profile_topics.py)
- [src/server/api/memobase_server/prompts/zh_user_profile_topics.py](src/server/api/memobase_server/prompts/zh_user_profile_topics.py)

</details>



This page documents the core data structures that represent user memory in Memobase. User profiles store persistent facts in a hierarchical `topic::subtopic` format, while events capture temporal interactions with profile changes (`ProfileDelta`), semantic tags (`EventTag`), and vector embeddings for search.

## Overview of Profile and Event Structures

Memobase organizes user memory through three related concepts:

**UserProfile**: Stores individual facts about a user in a structured hierarchy. Each profile has:
- `topic`: Top-level category (e.g., `"basic_info"`, `"interest"`, `"work"`) [src/server/api/memobase_server/prompts/user_profile_topics.py:9-78]()
- `sub_topic`: Specific attribute within the topic (e.g., `"name"`, `"foods"`, `"title"`) [src/server/api/memobase_server/prompts/user_profile_topics.py:9-78]()
- `content`: The actual value or fact (e.g., `"John Smith"`, `"likes spicy food"`) [src/server/api/memobase_server/models/database.py:423]()

**UserEvent**: Records a conversation or interaction session, containing:
- `profile_delta`: List of profile changes that occurred during the event [src/server/api/memobase_server/models/response.py:105]()
- `event_tip`: LLM-generated summary of what happened [src/server/api/memobase_server/models/response.py:107]()
- `event_tags`: Semantic metadata tags configured per project [src/server/api/memobase_server/models/response.py:108]()
- `embedding`: Vector for semantic search [src/server/api/memobase_server/models/database.py:465]()

**UserEventGist**: Compressed summaries of events for efficient retrieval with separate embeddings. [src/server/api/memobase_server/models/database.py:514-535]()

Sources: [src/server/api/memobase_server/models/database.py:418-587](), [src/server/api/memobase_server/models/response.py:66-109]()

## Database Models Overview

Memobase stores user memory through three primary database models defined in `src/server/api/memobase_server/models/database.py`:

### Database Schema Relationships

```mermaid
erDiagram
    "User" ||--o{ "UserProfile" : "has"
    "User" ||--o{ "UserEvent" : "has"
    "User" ||--o{ "UserEventGist" : "has"
    "UserEvent" ||--o{ "UserEventGist" : "generates"
    
    "User" {
        UUID id PK
        VARCHAR project_id PK
        JSONB additional_fields
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    "UserProfile" {
        UUID id PK
        VARCHAR project_id PK
        UUID user_id FK
        TEXT content
        JSONB attributes
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    "UserEvent" {
        UUID id PK
        VARCHAR project_id PK
        UUID user_id FK
        JSONB event_data
        Vector embedding
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    "UserEventGist" {
        UUID id PK
        VARCHAR project_id PK
        UUID user_id FK
        UUID event_id FK
        JSONB gist_data
        Vector embedding
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
```

All models use composite primary keys `(id, project_id)` to support multi-tenancy. Foreign keys cascade on delete, ensuring data consistency when users are removed. [src/server/api/memobase_server/models/database.py:445-456](), [src/server/api/memobase_server/models/database.py:488-494]()

Sources: [src/server/api/memobase_server/models/database.py:242-283](), [src/server/api/memobase_server/models/database.py:418-456](), [src/server/api/memobase_server/models/database.py:458-512](), [src/server/api/memobase_server/models/database.py:514-587]()

## UserProfile Model

The `UserProfile` model stores persistent user attributes in a structured format. Each profile entry represents a single fact or attribute about the user. [src/server/api/memobase_server/models/database.py:418-428]()

### UserProfile Database Schema

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key (part of composite key) |
| `project_id` | VARCHAR(64) | Project identifier (part of composite key) |
| `user_id` | UUID | Foreign key to User table |
| `content` | TEXT | The profile content/value |
| `attributes` | JSONB | Structured metadata containing `topic` and `sub_topic` |
| `created_at` | TIMESTAMP | Creation timestamp |
| `updated_at` | TIMESTAMP | Last update timestamp (auto-updated) |

### Profile Hierarchical Structure

The `attributes` JSONB field contains a `ProfileAttributes` structure validated by Pydantic. This creates a three-level hierarchy: `topic::sub_topic::content`. [src/server/api/memobase_server/models/response.py:66-69]()

**Profile Hierarchy Diagram**

```mermaid
graph TB
    subgraph "ProfileAttributes_Model"
        PA["ProfileAttributes"]
        Topic["topic: str"]
        SubTopic["sub_topic: str"]
        PA --> Topic
        PA --> SubTopic
    end
    
    subgraph "UserProfile_Model"
        UP["UserProfile"]
        Content["content: str"]
        Attrs["attributes: dict"]
        UP --> Content
        UP --> Attrs
    end
    
    subgraph "Profile_Hierarchy_Examples"
        E1["basic_info::name::John Smith"]
        E2["basic_info::age::25"]
        E3["interest::foods::likes spicy food"]
        E4["interest::sports::plays basketball"]
        E5["work::title::Software Engineer"]
        E6["work::company::Google"]
    end
    
    Attrs --> PA
    Topic --> E1
    Topic --> E3
    Topic --> E5
    SubTopic --> E1
    SubTopic --> E3
    SubTopic --> E5
    Content --> E1
    Content --> E3
    Content --> E5
```

**Profile Structure Pattern**

The hierarchy follows the pattern: `{topic}::{sub_topic}: {content}`. [src/server/api/memobase_server/controllers/context.py:75]()

| Level | Example Value | Code Reference |
|-------|---------------|----------------|
| `topic` | `"basic_info"`, `"interest"`, `"work"` | `ProfileAttributes.topic` [src/server/api/memobase_server/models/response.py:67]() |
| `sub_topic` | `"name"`, `"foods"`, `"title"` | `ProfileAttributes.sub_topic` [src/server/api/memobase_server/models/response.py:68]() |
| `content` | `"John Smith"`, `"likes spicy food"` | `UserProfile.content` [src/server/api/memobase_server/models/database.py:423]() |

Sources: [src/server/api/memobase_server/models/database.py:418-456](), [src/server/api/memobase_server/models/response.py:66-69](), [src/server/api/memobase_server/controllers/context.py:73-78]()

### ProfileData Response Model

The API returns profiles using the `ProfileData` model defined in `src/server/api/memobase_server/models/response.py`:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Profile identifier |
| `content` | str | Profile content/value |
| `created_at` | datetime | Creation timestamp |
| `updated_at` | datetime | Last update timestamp |
| `attributes` | dict | Contains `topic` and `sub_topic` |

Sources: [src/server/api/memobase_server/models/response.py:71-84]()

## UserEvent Model

The `UserEvent` model captures temporal interactions and changes to user profiles. Each event represents a single conversation or interaction session, with structured data about profile changes and contextual tags. [src/server/api/memobase_server/models/database.py:458-472]()

### EventData Structure

The `event_data` JSONB field contains an `EventData` structure that records what happened during a conversation. It consists of profile changes, event summary, and semantic tags. [src/server/api/memobase_server/models/response.py:103-109]()

**EventData Component Diagram**

```mermaid
graph TB
    subgraph "EventData_Model"
        ED["EventData"]
        PD["profile_delta: list[ProfileDelta]"]
        ET["event_tip: Optional[str]"]
        TAGS["event_tags: list[EventTag]"]
        ED --> PD
        ED --> ET
        ED --> TAGS
    end
    
    subgraph "ProfileDelta_Model"
        PDContent["content: str"]
        PDAttrs["attributes: dict"]
        PD --> PDContent
        PD --> PDAttrs
    end
    
    subgraph "EventTag_Model"
        TagName["tag: str"]
        TagValue["value: str"]
        TAGS --> TagName
        TAGS --> TagValue
    end
```

**EventData Field Descriptions**

| Field | Type | Code Model | Description |
|-------|------|------------|-------------|
| `profile_delta` | `list[ProfileDelta]` | [src/server/api/memobase_server/models/response.py:105]() | Profile facts discovered/changed in this event |
| `event_tip` | `Optional[str]` | [src/server/api/memobase_server/models/response.py:107]() | LLM-generated summary of the conversation |
| `event_tags` | `list[EventTag]` | [src/server/api/memobase_server/models/response.py:108]() | Semantic tags configured in project config |

Sources: [src/server/api/memobase_server/models/response.py:86-109](), [src/server/api/memobase_server/models/database.py:458-512]()

### Event Vector Embeddings

The `embedding` column uses pgvector to store semantic embeddings of event content. [src/server/api/memobase_server/models/database.py:465]()

**Embedding Generation Process:**

```mermaid
flowchart LR
    subgraph "Input_Data"
        EventData["EventData"]
        ProfileDelta["profile_delta"]
        EventTip["event_tip"]
        EventTags["event_tags"]
    end
    
    subgraph "Logic_Flow"
        FormatStr["event_embedding_str()"]
        EmbedAPI["get_embedding()"]
    end
    
    subgraph "Storage"
        VectorEmbed["Vector embedding"]
        DBStorage["UserEvent.embedding"]
    end
    
    ProfileDelta --> FormatStr
    EventTip --> FormatStr
    EventTags --> FormatStr
    FormatStr --> EmbedAPI
    EmbedAPI --> VectorEmbed
    VectorEmbed --> DBStorage
```

The system generates embeddings for both the main `UserEvent` [src/server/api/memobase_server/controllers/event.py:149]() and individual `UserEventGist` entries [src/server/api/memobase_server/controllers/event.py:160]() if `enable_event_embedding` is active.

Sources: [src/server/api/memobase_server/controllers/event.py:84-162](), [src/server/api/memobase_server/utils.py:44-66]()

### Event Tag Filtering and Search

Events can be filtered by tag names or specific tag values. The `filter_user_events` controller function implements these filters. [src/server/api/memobase_server/api_layer/event.py:120]()

**Tag Search Capabilities**

```mermaid
graph TB
    subgraph "API_Layer"
        SearchAPI["search_user_events_by_tags"]
        TagsParam["tags: str"]
        ValuesParam["tag_values: str"]
        SearchAPI --> TagsParam
        SearchAPI --> ValuesParam
    end
    
    subgraph "Controller_Logic"
        Controller["filter_user_events"]
        HasTag["has_event_tag filter"]
        EqualTag["event_tag_equal filter"]
        Controller --> HasTag
        Controller --> EqualTag
    end
    
    subgraph "SQL_Operations"
        JSONB1["JSONB containment @>"]
        HasTag --> JSONB1
        EqualTag --> JSONB1
    end
```

Sources: [src/server/api/memobase_server/api_layer/event.py:93-124](), [src/server/api/memobase_server/controllers/event.py:120]()

## UserEventGist Model

The `UserEventGist` model stores compressed summaries of events for efficient retrieval. Each event can have multiple associated gists (e.g., individual points from an `event_tip`). [src/server/api/memobase_server/controllers/event.py:113-115]()

### UserEventGist Database Schema

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key |
| `event_id` | UUID | Foreign key to parent UserEvent [src/server/api/memobase_server/models/database.py:537]() |
| `gist_data` | JSONB | Contains the `content` of the gist [src/server/api/memobase_server/models/response.py:99]() |
| `embedding` | Vector | pgvector embedding for semantic search [src/server/api/memobase_server/models/database.py:535]() |

Sources: [src/server/api/memobase_server/models/database.py:514-587](), [src/server/api/memobase_server/controllers/event.py:153-161]()

## Profile Topic Configuration

Memobase uses a configurable profile schema. The schema determines which topics and subtopics the system extracts from conversations.

**Example Default Schema (English)** [src/server/api/memobase_server/prompts/user_profile_topics.py:9-78]():
- **basic_info**: Name, Age, Gender, Language, etc.
- **work**: Company, Title, Industry, Skills.
- **interest**: Books, Movies, Music, Foods.
- **psychological**: Personality, Values, Goals.

### Configuration Features

| Feature | Config Key | Description |
|---------|-----------|-------------|
| Additional Topics | `additional_user_profiles` | Add custom topics to default schema [docs/site/references/local_config.mdx:86]() |
| Overwrite Schema | `overwrite_user_profiles` | Replace default schema entirely [docs/site/references/local_config.mdx:102]() |
| Strict Mode | `profile_strict_mode` | Enforce strict structure validation [docs/site/references/local_config.mdx:105]() |

Sources: [src/server/api/memobase_server/prompts/user_profile_topics.py:9-78](), [docs/site/references/local_config.mdx:84-106]()

## Integration with Context Generation

Profiles and events are assembled into a context prompt for LLMs using `get_user_context`. [src/server/api/memobase_server/controllers/context.py:115]()

### Context Assembly Flow

```mermaid
flowchart TD
    subgraph "Retrieval_Stage"
        RetProfiles["get_user_profiles_data()"]
        RetEvents["get_user_event_gists_data()"]
    end
    
    subgraph "Processing_Stage"
        TruncProfiles["truncate_profiles()"]
        TruncEvents["truncate_event_gists()"]
    end
    
    subgraph "Assembly_Stage"
        PromptFunc["CONTEXT_PROMPT_PACK"]
        FinalContext["User Context String"]
    end
    
    RetProfiles --> TruncProfiles
    RetEvents --> TruncEvents
    TruncProfiles --> PromptFunc
    TruncEvents --> PromptFunc
    PromptFunc --> FinalContext
```

The system balances profiles and events based on `profile_event_ratio` [src/server/api/memobase_server/controllers/context.py:135]() and ensures the total token count stays within `max_token_size` [src/server/api/memobase_server/controllers/context.py:118]().

Sources: [src/server/api/memobase_server/controllers/context.py:115-213](), [src/server/api/memobase_server/prompts/chat_context_pack.py:32-35]()

---

# Page: Blob Types

# Blob Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [src/client/memobase/core/blob.py](src/client/memobase/core/blob.py)
- [src/server/api/build_init_sql.py](src/server/api/build_init_sql.py)
- [src/server/api/memobase_server/controllers/modal/__init__.py](src/server/api/memobase_server/controllers/modal/__init__.py)
- [src/server/api/memobase_server/controllers/modal/summary/__init__.py](src/server/api/memobase_server/controllers/modal/summary/__init__.py)
- [src/server/api/memobase_server/models/blob.py](src/server/api/memobase_server/models/blob.py)
- [src/server/api/tests/conftest.py](src/server/api/tests/conftest.py)
- [src/server/api/tests/test_summary_modal.py](src/server/api/tests/test_summary_modal.py)
- [src/server/script/sync-types.sh](src/server/script/sync-types.sh)

</details>



## Purpose and Scope

This page documents the blob type system in Memobase. Blobs are the fundamental data units that clients insert to store user memory data. Each blob type represents a different format of user interaction or information that Memobase processes into structured profiles and events.

This page covers the core blob types (`ChatBlob`, `SummaryBlob`, `DocBlob`, `TranscriptBlob`), their structures, validation rules, and processing behavior. For information about the buffer system that manages blob processing, see [Buffer System and Async Processing](). For details on how blobs are transformed into profiles and events, see [Memory Processing Pipeline]().

**Sources:** [docs/site/api-reference/blobs/insert_data.mdx:1-16](), [src/server/api/memobase_server/models/blob.py:30-44]()

---

## Blob Type System Overview

The blob system uses a polymorphic design where all blob types are stored in the `GeneralBlob` table with a discriminator field (`blob_type`). The `to_blob` method (and server-side equivalents) deserializes the JSON `blob_data` into strongly-typed Pydantic models based on this discriminator.

**Natural Language to Code Entity Space: Blob Processing**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserChat["User Chat History"]
        UserSummary["User Bio/Summary"]
        UserDoc["User Document/Note"]
    end
    
    subgraph "Code Entity Space (src/server/api/memobase_server/models/blob.py)"
        BlobTypeEnum["BlobType (Enum)"]
        ChatBlobClass["ChatBlob (Class)"]
        SummaryBlobClass["SummaryBlob (Class)"]
        DocBlobClass["DocBlob (Class)"]
        BlobDataClass["BlobData (BaseModel)"]
    end

    subgraph "Database Space (src/server/api/memobase_server/models/database.py)"
        GeneralBlobTable["GeneralBlob (SQLAlchemy Table)"]
    end

    UserChat --> ChatBlobClass
    UserSummary --> SummaryBlobClass
    UserDoc --> DocBlobClass

    ChatBlobClass -- "discriminator: chat" --> BlobDataClass
    SummaryBlobClass -- "discriminator: summary" --> BlobDataClass
    DocBlobClass -- "discriminator: doc" --> BlobDataClass

    BlobDataClass -- "JSON serialization" --> GeneralBlobTable
```
**Diagram: Mapping User Content to Code Entities**

**Sources:** [src/server/api/memobase_server/models/blob.py:21-102](), [src/server/api/memobase_server/models/database.py:13-16]()

---

## BlobType Enumeration

The `BlobType` enum defines the supported and planned blob types. As of version 0.0.39, `SummaryBlob` is fully supported for direct user summary uploads.

| Enum Value | String Value | Status | Purpose |
|------------|--------------|--------|---------|
| `BlobType.chat` | `"chat"` | ✅ Supported | Conversational messages between user and assistant |
| `BlobType.summary` | `"summary"` | ✅ Supported | Pre-summarized user information (added v0.0.39) |
| `BlobType.doc` | `"doc"` | 🚧 In Progress | Document or narrative content |
| `BlobType.image` | `"image"` | 🚧 Planned | Image-based memories |
| `BlobType.code` | `"code"` | 🚧 Planned | Code snippets and programming interactions |
| `BlobType.transcript` | `"transcript"` | 🚧 Planned | Audio/video transcriptions with timestamps |

**Sources:** [src/server/api/memobase_server/models/blob.py:21-28](), [Changelog.md:16](), [docs/site/api-reference/blobs/insert_data.mdx:10-16]()

---

## ChatBlob Structure

`ChatBlob` represents conversational interactions. It is the primary format for real-time chat applications and is processed into profiles through the extraction pipeline.

### Data Model

```mermaid
classDiagram
    class ChatBlob {
        +BlobType type = "chat"
        +List~OpenAICompatibleMessage~ messages
        +Optional~dict~ fields
        +Optional~datetime~ created_at
    }
    
    class OpenAICompatibleMessage {
        +Literal["user", "assistant"] role
        +str content
        +Optional~str~ alias
        +Optional~str~ created_at
    }
    
    ChatBlob "1" *-- "many" OpenAICompatibleMessage : contains
```
**Diagram: ChatBlob Internal Model**

### Message Format

Each message in a `ChatBlob` follows the OpenAI-compatible message format:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `role` | `str` | Yes | Either `"user"` or `"assistant"` |
| `content` | `str` | Yes | The message text content |
| `alias` | `str` | No | Display name for the speaker (e.g., "Her", "Gus") |
| `created_at` | `str` | No | Timestamp for the specific message |

**Sources:** [src/server/api/memobase_server/models/blob.py:7-12](), [src/server/api/memobase_server/models/blob.py:46-49]()

---

## SummaryBlob Structure

Introduced in `v0.0.39`, `SummaryBlob` allows users to upload a pre-existing summary. Memobase automatically extracts structured profiles and events from this summary.

### Data Model

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `summary` | `str` | Yes | The text summary of user information |
| `type` | `Literal` | Yes | Fixed to `BlobType.summary` |

### Implementation Example

```python
from memobase import SummaryBlob

# Creating a SummaryBlob
b = SummaryBlob(summary="User is a software engineer who works at Memobase....")

# The underlying model (src/server/api/memobase_server/models/blob.py:51-54)
class SummaryBlob(Blob):
    summary: str
    type: Literal[BlobType.summary] = BlobType.summary
```

**Sources:** [Changelog.md:16](), [src/server/api/memobase_server/models/blob.py:51-54](), [docs/site/api-reference/blobs/modal/summary.mdx:12-19]()

---

## DocBlob and Planned Types

### DocBlob
Handles document or long-form narrative content. 
- **Fields**: `content` (str).
- **Status**: Basic structure implemented in `src/server/api/memobase_server/models/blob.py:56-59`.

### TranscriptBlob
Designed for timestamped audio/video transcripts.
- **Fields**: `transcripts` (list of `TranscriptStamp`).
- **TranscriptStamp**: Includes `content`, `start_timestamp_in_seconds`, `end_time_timestamp_in_seconds`, and `speaker`.

**Sources:** [src/server/api/memobase_server/models/blob.py:15-19](), [src/server/api/memobase_server/models/blob.py:73-76]()

---

## Data Flow: Insertion to Storage

When a blob is inserted via the API, it is encapsulated in a `BlobData` model before being persisted.

**Code Entity Space: Data Transformation Flow**
```mermaid
sequenceDiagram
    participant Client as "SDK (Python/Go/JS)"
    participant API as "FastAPI (insert_blob)"
    participant Model as "BlobData (Pydantic)"
    participant DB as "GeneralBlob (SQLAlchemy)"

    Client->>API: POST /api/v1/blobs/insert/{user_id}
    Note right of API: Payload contains blob_type and blob_data
    API->>Model: Instantiate BlobData(**request_json)
    Model->>Model: Validate fields/type
    API->>DB: session.add(GeneralBlob(blob_type, blob_data, ...))
    DB-->>API: commit
    API-->>Client: 200 OK (blob_id)
```
**Diagram: Insertion Sequence and Entity Association**

**Sources:** [src/server/api/memobase_server/models/blob.py:78-102](), [src/server/api/memobase_server/models/database.py:13-16](), [docs/site/api-reference/blobs/insert_data.mdx:3-6]()

---

## Technical Details: BlobData Conversion

The `BlobData` class acts as a container for all blob types during transit and storage. It includes a `to_blob()` method to cast the generic `blob_data` dictionary back into a specific class instance.

```python
# From src/server/api/memobase_server/models/blob.py:85-102
def to_blob(self) -> Blob:
    if self.blob_type == BlobType.chat:
        return ChatBlob(**self.blob_data, fields=self.fields, created_at=self.created_at)
    elif self.blob_type == BlobType.summary:
        return SummaryBlob(**self.blob_data, fields=self.fields, created_at=self.created_at)
    elif self.blob_type == BlobType.doc:
        return DocBlob(**self.blob_data, fields=self.fields, created_at=self.created_at)
    # ... other types raise NotImplementedError ...
```

### Key Methods
- `get_blob_data()`: Serializes the typed blob (like `ChatBlob`) into a dictionary for storage, excluding metadata fields like `created_at`. [src/server/api/memobase_server/models/blob.py:35-37]()
- `to_request()`: Prepares the payload for API calls. [src/server/api/memobase_server/models/blob.py:38-43]()

**Sources:** [src/server/api/memobase_server/models/blob.py:35-102]()

---

# Page: API Response Models

# API Response Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/models/action.py](src/server/api/memobase_server/models/action.py)
- [src/server/api/memobase_server/models/claim.py](src/server/api/memobase_server/models/claim.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document describes the standardized response formats and data structures returned by the Memobase API. Memobase utilizes Pydantic models to enforce schema validation and provide a consistent `BaseResponse` wrapping pattern, including a custom integer-based error coding system (`CODE`).

## Response Model Architecture

The response architecture is designed to wrap all data payloads in a consistent envelope. This allows client SDKs to first check the status code (`errno`) before attempting to parse the specific data payload.

### Entity Mapping: Code to Response Space

The following diagram maps internal system components and data entities to their respective Pydantic response models used in the API layer.

**Entity to Response Model Mapping**
```mermaid
graph TD
    subgraph "Data Entity Space"
        UserEntity["User (SQLAlchemy)"]
        ProfileEntity["UserProfile (SQLAlchemy)"]
        EventEntity["UserEvent (SQLAlchemy)"]
        BlobEntity["GeneralBlob (SQLAlchemy)"]
    end

    subgraph "Pydantic Response Model Space"
        UserData["UserData"]
        ProfileData["ProfileData"]
        UserEventData["UserEventData"]
        IdData["IdData"]
        BaseResponse["BaseResponse[T]"]
    end

    subgraph "API Routes (src/server/api/api.py)"
        GetUser["GET /users/{user_id}"]
        GetProfile["GET /users/profile/{user_id}"]
        InsertBlob["POST /blobs/insert/{user_id}"]
    end

    UserEntity --> UserData
    ProfileEntity --> ProfileData
    EventEntity --> UserEventData
    
    UserData --> BaseResponse
    ProfileData --> BaseResponse
    IdData --> BaseResponse

    BaseResponse --> GetUser
    BaseResponse --> GetProfile
    BaseResponse --> InsertBlob
```
Sources: [src/server/api/memobase_server/models/response.py:139-149](), [src/server/api/memobase_server/models/response.py:71-84](), [src/server/api/api.py:143-146](), [src/server/api/api.py:170-173]()

## The BaseResponse and CODE Pattern

Every API response is wrapped in a `BaseResponse` generic class. This ensures that even in error states, the client receives a structured JSON object rather than a raw string or unformatted HTML error page.

### Response Envelope Structure

| Field | Type | Description |
|-------|------|-------------|
| `errno` | `CODE` (int) | Integer error code. `0` indicates success. |
| `msg` | `str` | Human-readable message, typically "success" or an error description. |
| `data` | `T` (Generic) | The actual payload (e.g., `UserData`, `ProfileData`). |

Sources: [src/server/api/memobase_server/models/response.py:186-190]()

### Error Codes (CODE Enum)

Memobase uses an internal `IntEnum` to categorize response statuses, mapping closely to HTTP semantics but allowing for more granular internal tracking.

| Enum Name | Value | Description |
|-----------|-------|-------------|
| `SUCCESS` | 0 | Operation completed successfully. |
| `BAD_REQUEST` | 400 | Malformed syntax or invalid parameters. |
| `UNAUTHORIZED` | 401 | Authentication required or failed. |
| `NOT_FOUND` | 404 | Resource matching the URI was not found. |
| `INTERNAL_SERVER_ERROR` | 500 | Unexpected server-side condition. |
| `SERVER_PARSE_ERROR` | 520 | Server could not parse the internal request or data. |

Sources: [src/server/api/memobase_server/models/response.py:12-32]()

## Core Data Models

### User and Profile Models

The `ProfileData` model represents a single atomic piece of memory (a "memo") associated with a user, categorized by topic and sub-topic.

| Model | Field | Description |
|-------|-------|-------------|
| `ProfileData` | `id` | UUID of the profile entry. |
| | `content` | The actual text of the memory. |
| | `attributes` | JSON containing `topic` and `sub_topic`. |
| `UserProfilesData` | `profiles` | A list of `ProfileData` objects. |

Sources: [src/server/api/memobase_server/models/response.py:71-84](), [src/server/api/memobase_server/models/response.py:150-151]()

### Event and Gist Models

Events represent specific occurrences or interactions. `UserEventGistData` provides a summarized "gist" of events, often used for semantic search results.

```mermaid
graph LR
    subgraph "Event Response Structures"
        EventData["EventData"]
        UserEventData["UserEventData"]
        EventGistData["EventGistData"]
        UserEventGistData["UserEventGistData"]
    end

    UserEventData -->|"contains"| EventData
    UserEventGistData -->|"contains"| EventGistData
    
    EventData -->|"includes"| ProfileDelta["ProfileDelta (Changes to Memory)"]
    EventData -->|"includes"| EventTag["EventTag (Metadata Tags)"]
```
Sources: [src/server/api/memobase_server/models/response.py:103-109](), [src/server/api/memobase_server/models/response.py:123-132](), [src/server/api/memobase_server/models/response.py:111-121]()

## Specialized Response Models

### ChatModalResponse
Returned after processing a buffer (e.g., via `flush_buffer`). it tracks the side effects of the processing pipeline on the user's permanent memory.

- `event_id`: The ID of the event created from the buffer.
- `add_profiles`: List of IDs for newly created profiles.
- `update_profiles`: List of IDs for profiles that were modified.
- `delete_profiles`: List of IDs for profiles that were removed as redundant.

Sources: [src/server/api/memobase_server/models/response.py:53-64](), [src/server/api/api.py:220-223]()

### Id and Ids Data
Simple wrappers for returning database identifiers after `POST` or `PUT` operations.
- `IdData`: Returns a single `id` (UUID).
- `IdsData`: Returns a list of `ids` (List[UUID]).

Sources: [src/server/api/memobase_server/models/response.py:45-50]()

## Implementation in Controllers

Controllers utilize a `Promise` pattern to return these models. If an operation fails, the controller returns `Promise.reject(CODE.ERROR_TYPE, "message")`. On success, it returns `Promise.resolve(DataModel)`.

Example from `get_user_profiles`:
1. Checks Redis cache for `UserProfilesData`.
2. If miss, queries SQLAlchemy `UserProfile` models.
3. Validates data into `UserProfilesData` Pydantic model.
4. Returns `Promise.resolve(return_profiles)`.

Sources: [src/server/api/memobase_server/controllers/profile.py:75-117](), [src/server/api/memobase_server/controllers/profile.py:130-135]()

---

# Page: Prompt System and LLM Operations

# Prompt System and LLM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)

</details>



## Purpose and Scope

This document provides an overview of Memobase's prompt system architecture and LLM operation management. It covers the organization of prompt templates, LLM provider abstraction, response parsing, token management, and embedding generation. The prompt system is the foundation for all AI-powered memory operations in Memobase, converting user data into structured profiles and events.

For detailed information about:
- Specific prompt templates and their content, see [Prompt Templates](#6.1)
- The multi-stage pipeline that uses these prompts, see [Profile Extract and Merge Pipeline](#6.2)
- Language-specific prompt implementations, see [Multi-Language Support](#6.3)
- Event processing specifics, see [Event Tagging and Summarization](#6.4)

## System Architecture

The prompt system is organized into language-specific modules that provide consistent functional interfaces. Each language module contains the same set of prompt operations (extract, merge, organize, summarize, tag) with culturally-appropriate examples and instructions.

**High-Level Prompt System Organization**

```mermaid
graph TB
    subgraph "Prompt Modules"
        EN["English Prompts<br/>extract_profile.py<br/>merge_profile.py<br/>organize_profile.py<br/>summary_profile.py<br/>event_tagging.py"]
        ZH["Chinese Prompts<br/>zh_extract_profile.py<br/>zh_merge_profile.py<br/>zh_organize_profile.py<br/>zh_summary_profile.py<br/>zh_event_tagging.py"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["CONFIG object<br/>language setting<br/>llm_tab_separator<br/>system_prompt override"]
        TopicTemplates["Topic Templates<br/>user_profile_topics.py<br/>zh_user_profile_topics.py"]
    end
    
    subgraph "Prompt Utilities"
        Utils["utils.py<br/>pack_profiles_into_string()<br/>parse_string_into_profiles()<br/>parse_string_into_merge_action()<br/>meaningless_profile_memo()"]
    end
    
    subgraph "LLM Integration"
        Router["Language Router<br/>selects prompt module<br/>based on CONFIG.language"]
        Complete["llm_complete()<br/>provider abstraction<br/>token counting<br/>telemetry"]
    end
    
    CONFIG --> Router
    TopicTemplates --> EN
    TopicTemplates --> ZH
    
    Router --> EN
    Router --> ZH
    
    EN --> Complete
    ZH --> Complete
    
    Complete --> Utils
    Utils --> Complete
```

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:1-8](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:1-9](), [src/server/api/memobase_server/prompts/utils.py:1-12]()

## LLM Completion Flow

The `llm_complete` function serves as the central abstraction for all LLM interactions, handling provider selection, token counting, and telemetry in a unified interface.

**Complete LLM Invocation Pipeline**

```mermaid
sequenceDiagram
    participant Caller
    participant llm_complete
    participant Provider["LLM Provider<br/>(OpenAI/Doubao)"]
    participant Billing["project_cost_token_billing"]
    participant Parser["Response Parser<br/>(utils.py)"]
    
    Caller->>llm_complete: prompt, project_id, add_kwargs
    Note over llm_complete: Count input tokens
    
    llm_complete->>Provider: call completion API
    Provider-->>llm_complete: response text
    
    Note over llm_complete: Count output tokens
    
    llm_complete->>Billing: fire_and_forget()
    Note over Billing: Async billing update
    
    llm_complete-->>Caller: response text
    
    Caller->>Parser: parse_string_into_profiles(response)
    Parser->>Parser: validate format<br/>filter meaningless memos
    Parser-->>Caller: AIUserProfiles object
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:209-214](), [src/server/api/memobase_server/models/database.py:126-150]()

## Prompt Template Structure

All prompt templates follow a consistent structure with four main components:

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| **System Prompt** | Defines the AI's role and responsibility | [src/server/api/memobase_server/prompts/extract_profile.py:39-43]() |
| **Few-Shot Examples** | Provides input-output pairs to guide behavior | [src/server/api/memobase_server/prompts/extract_profile.py:9-37]() |
| **Format Instructions** | Specifies exact output format requirements | [src/server/api/memobase_server/prompts/extract_profile.py:60-81]() |
| **Input Template** | Structured placeholder for runtime data | [src/server/api/memobase_server/prompts/extract_profile.py:110-120]() |

Each prompt module exports three key functions:
- `get_prompt()`: Returns the formatted prompt template string.
- `get_kwargs()`: Returns additional metadata (e.g., `prompt_id`).
- `pack_input()`: Formats the runtime input data (e.g., existing topics and memos).

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:127-154](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:134-161]()

### Tab Separator Configuration

The `CONFIG.llm_tab_separator` (default: `" :: "`) is used to delimit structured data fields. This allows the system to parse LLM responses reliably without requiring strict JSON formatting.

**Example Output Format:**
```
- basic_info :: name :: Alice Johnson
- work :: title :: software engineer
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:149-152](), [src/server/api/memobase_server/prompts/extract_profile.py:73-74]()

## Response Parsing Strategy

Memobase uses string-based parsing with multiple fallback mechanisms to handle non-standard or malformed LLM responses.

**Response Parsing Architecture**

```mermaid
graph TB
    subgraph "Primary Parsers"
        ProfileParser["parse_string_into_profiles()<br/>utils.py:209"]
        MergeParser["parse_string_into_merge_action()<br/>utils.py:153"]
        YoloMergeParser["parse_string_into_merge_yolo_action()<br/>utils.py:168"]
    end
    
    subgraph "Internal Logic"
        JSONExtract["extract_first_complete_json()<br/>utils.py:60"]
        Meaningless["meaningless_profile_memo()<br/>utils.py:199"]
        ValueParser["parse_value()<br/>utils.py:89"]
    end
    
    ProfileParser --> Meaningless
    MergeParser --> JSONExtract
    JSONExtract --> ValueParser
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:60-147](), [src/server/api/memobase_server/prompts/utils.py:199-214]()

### Meaningless Value Filtering

The parser filters out common placeholder responses produced by LLMs when information is missing.

| Category | Excluded Values |
|----------|-----------------|
| **Chinese** | `无`, `未提及`, `不清楚`, `未知`, `不详` |
| **English** | `none`, `unknown`, `not mentioned`, `unclear`, `n/a` |

**Sources:** [src/server/api/memobase_server/prompts/utils.py:20-51]()

### Merge Action Parsing

Merge operations determine how new information updates existing profiles via `MERGE_ACTION_SPACE`:
- `APPEND`: Directly add new information.
- `UPDATE`: Rewrite the memo to resolve conflicts or simplify.
- `ABORT`: Abandon the merge if information is redundant or valueless.

**Sources:** [src/server/api/memobase_server/prompts/utils.py:15-19](), [src/server/api/memobase_server/prompts/merge_profile.py:14-18]()

## Embedding Operations

Embedding generation is abstracted to support multiple providers (OpenAI, Jina, Ollama, LM Studio).

**Embedding Provider Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        OpenAI["openai_embedding()<br/>openai_embedding.py"]
        Jina["jina_embedding()<br/>jina_embedding.py"]
    end
    
    subgraph "Validation"
        DimCheck["check_legal_embedding_dim()<br/>database.py:56"]
    end
    
    OpenAI --> DimCheck
    Jina --> DimCheck
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/models/database.py:56-100]()

### Query vs Document Phase

Providers distinguish between `"document"` (storage) and `"query"` (search) phases. For example, OpenAI allows setting the `dimensions` parameter based on `CONFIG.embedding_dim`.

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-16]()

## Token Management and Billing

All LLM interactions are metered. The system uses model-specific token counting and updates the `Billing` table asynchronously.

**Token Tracking Flow**

```mermaid
graph LR
    subgraph "Billing Logic"
        CostCalc["project_cost_token_billing()"]
        BillingModel["Billing Class<br/>usage_left<br/>next_refill_at"]
    end
    
    CostCalc --> BillingModel
```

**Sources:** [src/server/api/memobase_server/models/database.py:126-150]()

## Prompt Operation Types

Memobase defines five core prompt operations:

| Operation | Module | Purpose |
|-----------|--------|---------|
| **Extract** | `extract_profile.py` | Extract structured facts from user memos. |
| **Merge** | `merge_profile.py` | Determine how to combine new facts with old ones. |
| **Organize** | `organize_profile.py` | Consolidate subtopics to keep profiles concise. |
| **Summarize** | `summary_profile.py` | Extract high-level preferences from profiles. |
| **Tag** | `event_tagging.py` | Extract specific tag values (e.g., emotion) from events. |

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py](), [src/server/api/memobase_server/prompts/merge_profile.py](), [src/server/api/memobase_server/prompts/organize_profile.py](), [src/server/api/memobase_server/prompts/summary_profile.py](), [src/server/api/memobase_server/prompts/event_tagging.py]()

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/billing.py](src/server/api/memobase_server/controllers/billing.py)
- [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py](src/server/api/memobase_server/controllers/modal/chat/entry_summary.py)
- [src/server/api/memobase_server/controllers/post_process/profile.py](src/server/api/memobase_server/controllers/post_process/profile.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/__init__.py](src/server/api/memobase_server/prompts/__init__.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/pick_related_profiles.py](src/server/api/memobase_server/prompts/pick_related_profiles.py)
- [src/server/api/memobase_server/prompts/summary_entry_chats.py](src/server/api/memobase_server/prompts/summary_entry_chats.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/prompts/zh_summary_entry_chats.py](src/server/api/memobase_server/prompts/zh_summary_entry_chats.py)

</details>



## Purpose and Scope

This document describes the prompt template system used by Memobase to orchestrate LLM operations for memory processing. Prompt templates define the structured instructions sent to Language Models for extracting user profiles, merging information, organizing data, tagging events, and selecting relevant context for RAG (Retrieval-Augmented Generation). The templates are a critical component of the LLM Processing layer that transforms raw conversational data into structured user memories.

For information about how these templates are invoked during processing, see [Profile Extract and Merge Pipeline](#6.2). For details on language-specific processing strategies, see [Multi-Language Support](#6.3). For event-specific operations, see [Event Tagging and Summarization](#6.4).

Sources: [src/server/api/memobase_server/prompts/summary_entry_chats.py:1-68](), [src/server/api/memobase_server/prompts/organize_profile.py:31-75](), [src/server/api/memobase_server/prompts/pick_related_profiles.py:54-89]()

## Template Organization

### Directory Structure

All prompt templates are located in the `src/server/api/memobase_server/prompts/` directory. The templates follow a bilingual organization pattern for core extraction tasks while utility and management templates are shared.

| Template Type | English Version | Chinese Version | Purpose |
|--------------|----------------|-----------------|---------|
| Chat Entry Summary | `summary_entry_chats.py` | `zh_summary_entry_chats.py` | Initial extraction of info/events from raw chats |
| Profile Organization | `organize_profile.py` | - | Consolidate profiles when count exceeds threshold |
| Related Profile Picking | `pick_related_profiles.py` | - | Select relevant memories for a given conversation context |
| Event Tagging | `event_tagging.py` | - | Extract specific event tags from summaries |
| Profile Summary | `summary_profile.py` | - | Generate high-level preference summaries |

Each template module typically exports:
- `get_prompt()`: Returns the formatted prompt string with injected configuration.
- `get_kwargs()`: Returns additional metadata (e.g., `prompt_id`).
- `pack_input()`: Formats user-specific input data (where applicable).

Sources: [src/server/api/memobase_server/prompts/summary_entry_chats.py:1-5](), [src/server/api/memobase_server/prompts/organize_profile.py:1-8](), [src/server/api/memobase_server/prompts/pick_related_profiles.py:1-6]()

### Prompt Template Architecture

```mermaid
graph TB
    subgraph "Prompt Module Structure"
        [Prompt_Module] -- "get_prompt()" --> [Formatted_System_Prompt]
        [Prompt_Module] -- "get_kwargs()" --> [Prompt_Metadata]
        [Prompt_Module] -- "pack_input()" --> [User_Input_String]
    end
    
    subgraph "Configuration Integration"
        [CONFIG] -- "llm_tab_separator" --> [Prompt_Module]
        [CONFIG] -- "summary_llm_model" --> [llm_complete_call]
    end
    
    subgraph "Execution Context"
        [entry_chat_summary] -- "Calls" --> [Prompt_Module]
        [entry_chat_summary] -- "Calls" --> [llm_complete]
        [llm_complete] -- "Uses" --> [Prompt_Metadata]
    end
    
    [User_Input_String] --> [llm_complete]
    [Formatted_System_Prompt] --> [llm_complete]
```

Sources: [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-54](), [src/server/api/memobase_server/prompts/summary_entry_chats.py:78-90]()

## Core Templates

### Chat Entry Summary (summary_entry_chats.py)

This template is the entry point for the memory pipeline. It instructs the LLM to act as an expert in logging personal info, schedules, and events from chat logs.

**Key Requirements:**
- **Time Conversion**: The LLM must convert relative time mentions (e.g., "yesterday") into absolute dates based on the provided `[TIME]` metadata in the chat [src/server/api/memobase_server/prompts/summary_entry_chats.py:12-23]().
- **Topic Adherence**: It uses `<topics>` and `<attributes>` tags to guide the LLM toward specific categories defined in the project configuration [src/server/api/memobase_server/prompts/summary_entry_chats.py:25-33]().
- **Output Format**: Uses a Markdown unordered list with specific annotation syntax: `- LOGGING[TIME INFO] // TYPE` [src/server/api/memobase_server/prompts/summary_entry_chats.py:49-59]().

Sources: [src/server/api/memobase_server/prompts/summary_entry_chats.py:6-68]()

### Profile Organization (organize_profile.py)

Used when a user's memos under a specific topic become too numerous or messy. It consolidates information into a maximum number of sub-topics.

**Mechanism:**
- **Merging**: LLM merges related memos into a single sub-topic [src/server/api/memobase_server/prompts/organize_profile.py:36]().
- **Discarding**: Irrelevant or redundant information is pruned [src/server/api/memobase_server/prompts/organize_profile.py:35]().
- **Formatting**: Output uses the `CONFIG.llm_tab_separator` to separate the new sub-topic from the consolidated content [src/server/api/memobase_server/prompts/organize_profile.py:54-63]().

Sources: [src/server/api/memobase_server/prompts/organize_profile.py:31-75]()

### Related Profile Selection (pick_related_profiles.py)

This template powers the context generation for RAG. It selects the most relevant memos from a user's profile to enrich a current conversation.

**Input Structure:**
- `<memos>`: A numbered list of existing user profile entries [src/server/api/memobase_server/prompts/pick_related_profiles.py:59-63]().
- `<context>`: The recent chat history [src/server/api/memobase_server/prompts/pick_related_profiles.py:65-70]().

**Output Requirement:**
- A plain JSON object containing a "reason" for the selection and a list of memo "ids" [src/server/api/memobase_server/prompts/pick_related_profiles.py:78-82]().
- The controller `filter_profiles_with_chats` uses `find_list_int_or_none` and `try_json_reason` to parse this output [src/server/api/memobase_server/controllers/post_process/profile.py:77-78]().

Sources: [src/server/api/memobase_server/prompts/pick_related_profiles.py:54-89](), [src/server/api/memobase_server/controllers/post_process/profile.py:30-95]()

## Prompt Invocation Flow

The following diagram bridges the Natural Language space (Prompts) to the Code Entity space (Controllers and LLM wrappers).

```mermaid
graph TD
    subgraph "Code Entity Space"
        [entry_chat_summary] -- "1. Fetches" --> [PROMPTS_Dict]
        [PROMPTS_Dict] -- "Returns" --> [Prompt_Module]
        [entry_chat_summary] -- "2. Calls" --> [Prompt_Module_get_prompt]
        [entry_chat_summary] -- "3. Calls" --> [llm_complete]
        [llm_complete] -- "4. Invokes" --> [OpenAI_Async_Client]
    end

    subgraph "Natural Language Space"
        [Prompt_Module_get_prompt] -- "Formats" --> [SUMMARY_PROMPT_String]
        [SUMMARY_PROMPT_String] -- "Contains" --> [Requirement_Instructions]
        [SUMMARY_PROMPT_String] -- "Contains" --> [Output_Format_Rules]
    end

    [llm_complete] -- "Sends" --> [SUMMARY_PROMPT_String]
```

Sources: [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:15-54](), [src/server/api/memobase_server/prompts/summary_entry_chats.py:6-68]()

## Template Variables and Constants

Templates utilize Python string formatting or f-strings to inject dynamic content at runtime.

| Variable | Source | Used In |
|----------|--------|---------|
| `{tab}` | `CONFIG.llm_tab_separator` | `organize_profile.py`, `extract_profile.py` |
| `{topics}` | `ProfileConfig` | `summary_entry_chats.py` |
| `{max_num}` | Controller argument | `pick_related_profiles.py` |
| `{max_subtopics}` | Controller argument | `organize_profile.py` |

### Configuration Integration
The `CONFIG` object from `src/server/api/memobase_server/env.py` is heavily used to ensure consistency across the pipeline. For example, `CONFIG.llm_tab_separator` ensures that the LLM uses the same character that the parsing utilities expect when splitting strings into `topic`, `sub_topic`, and `content`.

Sources: [src/server/api/memobase_server/prompts/summary_entry_chats.py:86](), [src/server/api/memobase_server/prompts/organize_profile.py:82-84](), [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:31-33]()

## Parsing LLM Outputs

Since most prompts return structured text (Markdown lists or specific delimiters), the system relies on parsing utilities.

1. **Markdown List Parsing**: `entry_chat_summary` expects a list format which is then processed into `FactResponse` or similar structures [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:10-11]().
2. **JSON Extraction**: For templates like `pick_related_profiles.py`, the system uses regex-based JSON extraction to handle LLM conversational "chatter" surrounding the JSON block [src/server/api/memobase_server/controllers/post_process/profile.py:20-27]().
3. **ID Extraction**: The `find_list_int_or_none` utility is used to grab indices from the LLM response to map back to the original database records [src/server/api/memobase_server/controllers/post_process/profile.py:77]().

Sources: [src/server/api/memobase_server/controllers/post_process/profile.py:20-27](), [src/server/api/memobase_server/controllers/modal/chat/entry_summary.py:43-54]()

---

# Page: Profile Extract and Merge Pipeline

# Profile Extract and Merge Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge_yolo.py](src/server/api/memobase_server/controllers/modal/chat/merge_yolo.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/modal/chat/utils.py](src/server/api/memobase_server/controllers/modal/chat/utils.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)

</details>



The Profile Extract and Merge Pipeline is the core processing system that transforms raw chat conversations into structured user profiles. This pipeline executes four sequential stages: extraction of facts from memos, merging with existing profiles, organization when profile counts exceed limits, and re-summarization to maintain token budgets. The pipeline is optimized to minimize LLM calls while maintaining high-quality profile data.

**Scope**: This document covers the profile processing stages only. For event tagging and summarization, see [6.4](). For the complete blob-to-event processing flow including buffer management, see [3.4](). For prompt template details, see [6.1]().

## Pipeline Architecture

The pipeline is orchestrated by the `process_profile_res` function, which sequentially executes extraction, merging, organization, and summarization stages. Each stage operates on the outputs of the previous stage, with error handling and logging at each step.

### High-Level Flow

```mermaid
graph TB
    EntryPoint["process_profile_res()<br/>chat/__init__.py:121"]
    
    Extract["extract_topics()<br/>extract.py:26"]
    ExtractPrompt["PROMPTS[language]['extract']<br/>extract_profile.py / zh_extract_profile.py"]
    
    Merge["merge_or_valid_new_memos()<br/>merge_yolo.py:15"]
    MergePrompt["PROMPTS[language]['merge_yolo']<br/>merge_profile_yolo.py"]
    
    Organize["organize_profiles()<br/>organize.py:12"]
    OrganizePrompt["PROMPTS[language]['organize']<br/>organize_profile.py"]
    
    Summary["re_summary()<br/>summary.py:12"]
    SummaryPrompt["summary_profile.get_prompt()"]
    
    DB["add_update_delete_user_profiles()<br/>profile controller"]
    
    EntryPoint --> Extract
    Extract --> ExtractPrompt
    ExtractPrompt --> Merge
    Merge --> MergePrompt
    MergePrompt --> Organize
    Organize --> OrganizePrompt
    OrganizePrompt --> Summary
    Summary --> SummaryPrompt
    SummaryPrompt --> DB
    
    Extract -.->|"AIUserProfiles<br/>fact_contents[]<br/>fact_attributes[]"| Merge
    Merge -.->|"MergeAddResult<br/>add[], update[], delete[]"| Organize
    Organize -.->|"Modified MergeAddResult"| Summary
    Summary -.->|"Truncated profiles"| DB
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/__init__.py:121-182](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/controllers/modal/chat/merge_yolo.py:15-148](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-123](), [src/server/api/memobase_server/controllers/modal/chat/summary.py:12-53]()

## Stage 1: Topic Extraction

The extraction stage analyzes a user memo string and identifies facts that can be organized into topic/subtopic pairs. The `extract_topics` function sends the memo to an LLM with a structured prompt that requests facts in the format: `TOPIC::SUB_TOPIC::MEMO`.

### Extraction Process Flow

```mermaid
sequenceDiagram
    participant Caller as "process_profile_res()"
    participant Extract as "extract_topics()"
    participant Pack as "pack_current_user_profiles()"
    participant LLM as "llm_complete()"
    participant Parse as "parse_string_into_profiles()"
    
    Caller->>Extract: user_memo_str, project_profiles, current_user_profiles
    Extract->>Pack: Build context (allowed topics, existing profiles)
    Pack-->>Extract: CURRENT_PROFILE_INFO dict
    
    Extract->>LLM: pack_input(already_topics, memo, strict_mode)
    Note over LLM: Uses extract_profile.py or zh_extract_profile.py
    LLM-->>Extract: Raw response string
    
    Extract->>Parse: parse_string_into_profiles(results)
    Parse-->>Extract: AIUserProfiles (facts list)
    
    Extract->>Extract: merge_by_topic_sub_topics(new_facts)
    Extract->>Extract: Filter by allowed_topic_subtopics
    Extract-->>Caller: fact_contents[], fact_attributes[], profiles
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/prompts/extract_profile.py:45-107](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:47-112]()

### Extraction Configuration

The extraction behavior is controlled by configuration parameters and the current profile state:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `USE_LANGUAGE` | `ProfileConfig.language` or `CONFIG.language` | Selects prompt template (en/zh) |
| `STRICT_MODE` | `ProfileConfig.profile_strict_mode` or `CONFIG.profile_strict_mode` | Restricts extraction to predefined topics only |
| `allowed_topic_subtopics` | Computed from `project_profiles_slots` | Filters extracted facts to allowed combinations |
| `already_topics_prompt` | Built from `current_user_profiles` | Suggests existing topic/subtopic names for consistency |

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/extract.py:34-48](), [src/server/api/memobase_server/env.py:117-119]()

### Extraction Output Processing

After receiving the LLM response, the pipeline performs several transformations:

1. **Parse**: `parse_string_into_profiles` converts the line-based response into structured `AIUserProfiles` objects [src/server/api/memobase_server/prompts/utils.py:209-216]()
2. **Normalize**: `attribute_unify` standardizes topic and subtopic names (lowercase, replace spaces with underscores) [src/server/api/memobase_server/controllers/modal/chat/extract.py:85-87]()
3. **Merge duplicates**: `merge_by_topic_sub_topics` combines multiple facts with the same topic/subtopic [src/server/api/memobase_server/controllers/modal/chat/extract.py:15-23]()
4. **Filter**: Removes facts not in `allowed_topic_subtopics` when strict mode is enabled [src/server/api/memobase_server/controllers/modal/chat/extract.py:94-99]()
5. **Validate**: `meaningless_profile_memo` filters out empty or meaningless values [src/server/api/memobase_server/prompts/utils.py:199-206]()

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/extract.py:68-114](), [src/server/api/memobase_server/prompts/utils.py:199-231]()

### Extraction Prompt Structure

The extraction prompt guides the LLM through a thinking process:

```
SYSTEM PROMPT (extract_profile.py or zh_extract_profile.py)
├── Role definition (professional psychologist)
├── Topics Guidelines (focus areas)
├── User Before Topics (existing topics for consistency)
├── Output format specification
│   ├── THINKING section
│   └── Profile list: - TOPIC::SUB_TOPIC::MEMO
└── Examples with input/output pairs

USER INPUT (pack_input)
├── Header (strict mode warning if enabled)
├── Already topics (existing user profiles)
└── Memo (the text to analyze)
```

**Sources**: [src/server/api/memobase_server/prompts/extract_profile.py:45-154](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:47-162]()

## Stage 2: Profile Merging and Validation

The merge stage determines how each extracted fact should be integrated with existing profiles. The system uses a YOLO (You Only Look Once) approach where all facts are processed in parallel with a single LLM call per fact.

### Merge Decision Logic

```mermaid
graph TB
    Start["handle_profile_merge_or_valid()"]
    
    CheckValidation{"PROFILE_VALIDATE_MODE<br/>OR define_sub_topic.validate_value?"}
    CheckRuntime{"runtime_profile exists?"}
    
    SkipValidation["Skip validation<br/>Add to session_merge_validate_results['add']"]
    
    LLMCall["llm_complete()<br/>merge prompt"]
    Parse["parse_string_into_merge_action()"]
    
    ActionSwitch{"action type?"}
    
    UpdateNew["Add to ['add']<br/>with updated memo"]
    UpdateExisting["Add to ['update']<br/>Increment update_hits<br/>Add to ['update_delta']"]
    
    AppendNew["Add to ['add']<br/>with original memo"]
    AppendExisting["Add to ['update']<br/>Append to content<br/>Increment update_hits<br/>Add to ['update_delta']"]
    
    Abort["Log ABORT<br/>Take no action"]
    
    Start --> CheckValidation
    CheckValidation -->|"No validation needed<br/>AND no runtime_profile"| SkipValidation
    CheckValidation -->|"Validation required"| LLMCall
    
    LLMCall --> Parse
    Parse --> ActionSwitch
    
    ActionSwitch -->|"UPDATE"| CheckRuntime
    CheckRuntime -->|"None"| UpdateNew
    CheckRuntime -->|"Exists"| UpdateExisting
    
    ActionSwitch -->|"APPEND"| CheckRuntime
    CheckRuntime -->|"None"| AppendNew
    CheckRuntime -->|"Exists"| AppendExisting
    
    ActionSwitch -->|"ABORT"| Abort
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/merge.py:59-209]()

### Merge Actions

The LLM returns one of three actions for each fact:

| Action | Meaning | When Runtime Profile Exists | When No Runtime Profile |
|--------|---------|----------------------------|------------------------|
| `UPDATE` | Replace existing content | Updates profile with new merged content, increments `update_hits` | Creates new profile with merged content |
| `APPEND` | Add new information | Appends new content with semicolon separator, increments `update_hits` | Creates new profile with original content |
| `ABORT` | Reject the fact | Logs rejection, no database changes | Logs rejection, no database changes |

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/merge.py:132-198](), [src/server/api/memobase_server/prompts/merge_profile.py:9-73]()

### YOLO vs Standard Merge

The codebase includes two merge implementations:

**YOLO Merge** (default, `merge_yolo.py`):
- Processes all facts in a single batched LLM call.
- Uses numbered list format: `1. ACTION::MEMO`.
- Enabled by importing `merge_or_valid_new_memos` from `merge_yolo` in [src/server/api/memobase_server/controllers/modal/chat/__init__.py:15]().

**Standard Merge** (legacy, `merge.py`):
- One LLM call per fact via `handle_profile_merge_or_valid` [src/server/api/memobase_server/controllers/modal/chat/merge.py:59]().
- Can be enabled by changing import in [src/server/api/memobase_server/controllers/modal/chat/__init__.py:14]().

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/__init__.py:14-15](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:1-209]()

### Merge Prompt Structure

The merge prompt provides context for decision-making:

```
SYSTEM PROMPT (merge_profile.py or zh_merge_profile.py)
├── Role (maintaining user memos)
├── Decision criteria
│   ├── Direct addition (new information)
│   ├── Update memo (conflicting or needs modification)
│   └── Abandon merge (no value or redundant)
├── Thinking section instructions
├── Output format
│   ├── - APPEND::APPEND
│   ├── - UPDATE::[UPDATED_MEMO]
│   └── - ABORT::ABORT
└── Guidelines (preserve time, keep concise, no fabrication)

USER INPUT (get_input)
├── Today's date
├── Memo Update Instruction (from SubTopic.update_description)
├── Memo Topic Description (from SubTopic.description)
├── Memo Topic (topic, subtopic)
├── Current Memo (existing content or "[empty]")
└── Supplementary Information (new fact)
```

**Sources**: [src/server/api/memobase_server/prompts/merge_profile.py:9-106](), [src/server/api/memobase_server/prompts/zh_merge_profile.py:7-104]()

### MergeAddResult Structure

The merge stage builds a `MergeAddResult` dictionary that tracks all profile changes:

```python
MergeAddResult = {
    "add": list[AddProfile],           # New profiles to create
    "update": list[UpdateProfile],     # Existing profiles to modify
    "delete": list[str],               # Profile IDs to remove
    "before_profiles": list[ProfileData],  # Original profiles for reference
    "update_delta": list[AddProfile]   # Delta information for events
}
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/types.py:27-35]()

## Stage 3: Profile Organization

When a topic accumulates more than `max_profile_subtopics` subtopics, the organization stage consolidates them. This prevents unbounded growth and maintains context window efficiency.

### Organization Trigger and Flow

```mermaid
graph TB
    Start["organize_profiles()"]
    GroupByTopic["Group profiles by topic<br/>using defaultdict"]
    CheckCounts{"Any topic has<br/>> max_profile_subtopics?"}
    
    NoOrg["Return Promise.resolve(None)"]
    
    ProcessTopics["For each oversized topic:<br/>organize_profiles_by_topic()"]
    
    LLMCall["llm_complete()<br/>organize prompt<br/>with suggest_subtopics"]
    ParseSubtopics["parse_string_into_subtopics()"]
    
    BuildNew["Build reorganized_profiles[]<br/>with consolidated subtopics"]
    Truncate["Truncate to max_profile_subtopics // 2 + 1"]
    
    UpdateResult["Extend profile_options['add']<br/>with new profiles<br/>Extend profile_options['delete']<br/>with old profile IDs"]
    
    Dedupe["deduplicate_profiles()<br/>on add list"]
    
    Start --> GroupByTopic
    GroupByTopic --> CheckCounts
    CheckCounts -->|"No"| NoOrg
    CheckCounts -->|"Yes"| ProcessTopics
    
    ProcessTopics --> LLMCall
    LLMCall --> ParseSubtopics
    ParseSubtopics --> BuildNew
    BuildNew --> Truncate
    Truncate --> UpdateResult
    UpdateResult --> Dedupe
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-138]()

### Organization Process Details

**Trigger Condition**: `len(group) > CONFIG.max_profile_subtopics` (default: 15) [src/server/api/memobase_server/controllers/modal/chat/organize.py:31]().

**Processing Steps**:
1. Group all profiles by their `topic` attribute using `defaultdict` [src/server/api/memobase_server/controllers/modal/chat/organize.py:25-27]().
2. Identify topics where subtopic count exceeds threshold [src/server/api/memobase_server/controllers/modal/chat/organize.py:29-32]().
3. For each oversized topic:
   - Extract suggested subtopics from `CANDIDATE_PROFILE_TOPICS` [src/server/api/memobase_server/controllers/modal/chat/organize.py:80-82]().
   - Format all subtopics and content as LLM input [src/server/api/memobase_server/controllers/modal/chat/organize.py:84-92]().
   - Request consolidation into `max_profile_subtopics // 2 + 1` subtopics [src/server/api/memobase_server/controllers/modal/chat/organize.py:93-101]().
4. Mark all original profiles in the topic for deletion [src/server/api/memobase_server/controllers/modal/chat/organize.py:48-50]().
5. Add consolidated profiles to the `add` list and run deduplication [src/server/api/memobase_server/controllers/modal/chat/organize.py:55-57]().

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/organize.py:27-58]()

### Organization Prompt

The organization prompt instructs the LLM to merge related subtopics. It is language-agnostic and works for both English and Chinese configurations.

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/organize.py:84-101]()

### Deduplication

After organization, `deduplicate_profiles` merges any profiles with the same `(topic, sub_topic)` key by appending their content with a semicolon [src/server/api/memobase_server/controllers/modal/chat/organize.py:126-137]().

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/organize.py:126-137]()

## Stage 4: Profile Re-summarization

The re-summary stage truncates profiles that exceed `max_pre_profile_token_size` (default: 128 tokens). This ensures each profile slot remains within context window budgets.

### Summarization Flow

```mermaid
graph TB
    Start["re_summary()"]
    
    CreateTasks["Create async tasks for:<br/>add_profile[] and update_profile[]"]
    
    CheckSize{"Token count<br/>> max_pre_profile_token_size?"}
    
    Skip["Return Promise.resolve(None)"]
    
    LLMSummary["llm_complete()<br/>summary_profile.get_prompt()"]
    
    Truncate["truncate_string()<br/>to max_pre_profile_token_size // 2"]
    
    UpdateContent["content_pack['content'] = truncated"]
    
    Start --> CreateTasks
    CreateTasks --> CheckSize
    CheckSize -->|"No"| Skip
    CheckSize -->|"Yes"| LLMSummary
    LLMSummary --> Truncate
    Truncate --> UpdateContent
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/summary.py:12-53]()

### Summarization Details

**Token Counting**: Uses `get_encoded_tokens` to measure profile content length [src/server/api/memobase_server/controllers/modal/chat/summary.py:33]().

**Target Length**: Truncates to `max_pre_profile_token_size // 2` after summarization to provide a safety margin for future appends [src/server/api/memobase_server/controllers/modal/chat/summary.py:50-52]().

**LLM Model**: Uses `CONFIG.summary_llm_model` if specified [src/server/api/memobase_server/controllers/modal/chat/summary.py:40]().

**Async Execution**: All summarizations run in parallel using `asyncio.gather` [src/server/api/memobase_server/controllers/modal/chat/summary.py:18-21]().

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/summary.py:29-53](), [src/server/api/memobase_server/env.py:89-102]()

## Data Structures and Types

### Core Type Definitions

```python
# From types.py:17-35
FactResponse = TypedDict("Facts", {"topic": str, "sub_topic": str, "memo": str})
Attributes = TypedDict("Attributes", {"topic": str, "sub_topic": str})
AddProfile = TypedDict("AddProfile", {"content": str, "attributes": Attributes})
UpdateProfile = TypedDict("UpdateProfile", {"profile_id": str, "content": str, "attributes": Attributes})
MergeAddResult = TypedDict("MergeAddResult", {
    "add": list[AddProfile],
    "update": list[UpdateProfile],
    "delete": list[str],
    "before_profiles": list[ProfileData],
    "update_delta": list[AddProfile]
})
```

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/types.py:17-35]()

### Profile Attributes Schema

Profiles in the database use a flexible attributes JSON field:

| Attribute Key | Type | Purpose |
|---------------|------|---------|
| `topic` | str | Primary category (e.g., "basic_info", "interest") |
| `sub_topic` | str | Subcategory (e.g., "name", "movie") |
| `update_hits` | int | Counter incremented on each merge/append |

**Sources**: [src/server/api/memobase_server/env.py:50-54](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:141-144]()

## Language Support

The pipeline supports multiple languages through the `PROMPTS` dictionary [src/server/api/memobase_server/controllers/modal/chat/types.py:38-55]().

**Language Selection**: The `USE_LANGUAGE` variable is determined by `config.language` or `CONFIG.language` [src/server/api/memobase_server/controllers/modal/chat/extract.py:38]().

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/types.py:38-55](), [src/server/api/memobase_server/env.py:94]()

## Configuration Parameters

### Pipeline Configuration

| Parameter | Default | Source | Purpose |
|-----------|---------|--------|---------|
| `max_profile_subtopics` | 15 | `CONFIG` | Triggers organization when exceeded |
| `max_pre_profile_token_size` | 128 | `CONFIG` | Maximum tokens per profile slot |
| `profile_strict_mode` | False | `CONFIG` | Restricts extraction to predefined topics |
| `profile_validate_mode` | True | `CONFIG` | Enables merge validation |
| `llm_tab_separator` | "::" | `CONFIG` | Delimiter for topic::subtopic::memo |

**Sources**: [src/server/api/memobase_server/env.py:85-119]()

### LLM Configuration for Pipeline Stages

| Stage | Temperature | Model Override | Prompt ID |
|-------|-------------|----------------|-----------|
| Extract | 0.2 | None | `extract_profile` |
| Merge | 0.2 | None | `merge_profile` |
| Organize | 0.2 | None | `organize_profile` |
| Summary | 0.2 | `summary_llm_model` | `summary_profile` |

**Sources**: [src/server/api/memobase_server/controllers/modal/chat/extract.py:53](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:110](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:99](), [src/server/api/memobase_server/controllers/modal/chat/summary.py:39]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/user_profile_topics.py](src/server/api/memobase_server/prompts/user_profile_topics.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)
- [src/server/api/memobase_server/prompts/zh_user_profile_topics.py](src/server/api/memobase_server/prompts/zh_user_profile_topics.py)

</details>



Memobase implements multi-language support to optimize LLM performance across different languages. The system provides native-language prompts that improve accuracy and natural language output quality for profile extraction, merging, and event processing operations.

## Supported Languages

Currently supported languages:

| Language | Code | Status | Prompt Files |
|----------|------|--------|--------------|
| English | `en` | Default | `extract_profile.py`, `merge_profile.py`, `user_profile_topics.py` |
| Chinese | `zh` | Full Support | `zh_extract_profile.py`, `zh_merge_profile.py`, `zh_user_profile_topics.py` |
| Japanese | `ja` | Full Support | `ja_*.py` prompt modules |

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:1-155](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:1-162](), [src/server/api/memobase_server/prompts/user_profile_topics.py:87-89](), [src/server/api/memobase_server/prompts/zh_user_profile_topics.py:100-101]()

## Architecture Overview

Memobase's multi-language architecture consists of:

- **Parallel Prompt Modules**: Separate Python modules for each language (e.g., `extract_profile.py` vs `zh_extract_profile.py`).
- **Shared Processing Utilities**: Language-agnostic parsing and validation in `prompts/utils.py`.
- **Unified Data Models**: Common data structures (`AIUserProfiles`, `AIUserProfile`) across all languages.
- **Configuration-Based Selection**: Language selection via `CONFIG.language` setting.

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:1-155](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:1-162](), [src/server/api/memobase_server/prompts/utils.py:1-218](), [src/server/api/memobase_server/env.py:1-100]()

## Language Selection Flow

The following diagram illustrates how the system selects language-specific prompts and processes the results back into unified code entities.

**Language Selection and Parsing Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Memo/ChatBlob"]
        LLM_Output["LLM Response<br/>(EN/ZH/JA)"]
    end

    subgraph "Code Entity Space"
        Config["CONFIG.language"]
        
        subgraph "Prompt Selection"
            ExtractProfile["extract_profile_from_memo()"]
            ZH_Module["zh_extract_profile.py"]
            EN_Module["extract_profile.py"]
        end

        subgraph "Parsing & Validation"
            ParseProfiles["utils.py::parse_string_into_profiles()"]
            FilterMeaningless["utils.py::meaningless_profile_memo()"]
            ExcludeList["EXCLUDE_PROFILE_VALUES"]
        end

        Result["AIUserProfiles Object"]
    end

    Input --> ExtractProfile
    Config --> ExtractProfile
    ExtractProfile -->|"if zh"| ZH_Module
    ExtractProfile -->|"if en"| EN_Module
    
    ZH_Module --> LLM_Output
    EN_Module --> LLM_Output
    
    LLM_Output --> ParseProfiles
    ParseProfiles --> FilterMeaningless
    FilterMeaningless --> ExcludeList
    FilterMeaningless --> Result
```

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:127-146](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:134-153](), [src/server/api/memobase_server/prompts/utils.py:20-51](), [src/server/api/memobase_server/prompts/utils.py:199-206](), [src/server/api/memobase_server/prompts/utils.py:209-214]()

## Prompt Module Structure

Each language has parallel implementations of core prompt modules, maintaining consistent structure while adapting content for language-specific nuances.

### Common Module Interface

All language-specific prompt modules implement the same interface to ensure compatibility with the core processing logic:

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `get_prompt(topic_examples: str)` | `str` | Returns formatted prompt template with examples. |
| `get_kwargs()` | `dict` | Returns additional kwargs including `prompt_id` for telemetry. |
| `get_default_profiles()` | `str` | Returns default topic/subtopic examples for the language. |
| `pack_input(already_input, memo_str, strict_mode: bool)` | `str` | Formats input for LLM processing. |

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:110-154](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:115-161]()

## Profile Extraction Prompts

### English Extraction Prompt

The `DEFAULT_JOB` [src/server/api/memobase_server/prompts/extract_profile.py:39-43]() establishes the system role as a professional psychologist. The `FACT_RETRIEVAL_PROMPT` [src/server/api/memobase_server/prompts/extract_profile.py:45-107]() defines:

- **Formatting**: Uses `{tab}` placeholders (mapped to `CONFIG.llm_tab_separator`).
- **Logic**: Instructs the LLM to infer implied information and use specific dates instead of relative ones.
- **Example Data**: Uses `EXAMPLES` [src/server/api/memobase_server/prompts/extract_profile.py:9-37]() containing English movie preferences (e.g., Inception, Tenet).

### Chinese Extraction Prompt

The Chinese version `zh_extract_profile.py` mirrors the English structure but provides localized instructions and examples.

- **Localized Role**: `你是一位专业的心理学家` [src/server/api/memobase_server/prompts/zh_extract_profile.py:40-45]().
- **Topic Guidelines**: Includes specific Chinese warnings against extracting irrelevant topics [src/server/api/memobase_server/prompts/zh_extract_profile.py:52-55]().
- **Temporal Handling**: Explicitly mentions handling two types of time: recording time and event time [src/server/api/memobase_server/prompts/zh_extract_profile.py:106-107]().

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:39-107](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:40-112]()

## Profile Merging Prompts

The merging stage determines how new information updates existing memos. Both English and Chinese modules implement the `APPEND`, `UPDATE`, and `ABORT` logic.

**Merge Decision Logic (Code to Prompt Association)**
```mermaid
graph TD
    subgraph "Code Logic (utils.py)"
        ActionSpace["MERGE_ACTION_SPACE"]
        ParseAction["parse_string_into_merge_action()"]
    end

    subgraph "Prompt Space (merge_profile.py / zh_merge_profile.py)"
        Append["APPEND: Direct addition"]
        Update["UPDATE: Rewrite memo"]
        Abort["ABORT: Abandon merge"]
    end

    Append --> ActionSpace
    Update --> ActionSpace
    Abort --> ActionSpace
    ActionSpace --> ParseAction
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:15-19](), [src/server/api/memobase_server/prompts/utils.py:153-165](), [src/server/api/memobase_server/prompts/merge_profile.py:14-17](), [src/server/api/memobase_server/prompts/zh_merge_profile.py:12-15]()

### Merge Action Definitions

| Action | English Definition | Chinese Definition |
|--------|--------------------|--------------------|
| **APPEND** | Direct addition of new information [src/server/api/memobase_server/prompts/merge_profile.py:15]() | 直接添加新信息 [src/server/api/memobase_server/prompts/zh_merge_profile.py:13]() |
| **UPDATE** | Conflict resolution or refinement [src/server/api/memobase_server/prompts/merge_profile.py:16]() | 冲突处理或信息细化 [src/server/api/memobase_server/prompts/zh_merge_profile.py:14]() |
| **ABORT** | No value or already covered [src/server/api/memobase_server/prompts/merge_profile.py:17]() | 无价值或已包含 [src/server/api/memobase_server/prompts/zh_merge_profile.py:15]() |

## Language-Agnostic Parsing

The `utils.py` module contains logic to handle LLM outputs regardless of the target language.

### Meaningless Value Filtering
The system maintains a list of `EXCLUDE_PROFILE_VALUES` [src/server/api/memobase_server/prompts/utils.py:20-51]() that contains variations of "unknown" or "not mentioned" in both English and Chinese:
- **English**: "none", "unknown", "not mentioned", "n/a".
- **Chinese**: "无", "未提及", "不清楚", "未知".

The function `meaningless_profile_memo` [src/server/api/memobase_server/prompts/utils.py:199-206]() uses fuzzy matching via `difflib.get_close_matches` to filter these out.

### JSON and String Parsing
- `extract_first_complete_json` [src/server/api/memobase_server/prompts/utils.py:60-86](): A robust parser that uses a brace-tracking stack to extract JSON objects even from conversational LLM output.
- `parse_string_into_profiles` [src/server/api/memobase_server/prompts/utils.py:209-214](): Splits the LLM response by newlines and uses `parse_line_into_profile` to reconstruct `AIUserProfiles`.

**Sources:** [src/server/api/memobase_server/prompts/utils.py:20-86](), [src/server/api/memobase_server/prompts/utils.py:199-214]()

## User Profile Topics Configuration

Language support extends to the default topic hierarchy used to guide extraction.

- **English Topics**: Defined in `user_profile_topics.py` [src/server/api/memobase_server/prompts/user_profile_topics.py:9-78](), using categories like `basic_info`, `education`, and `psychological`.
- **Chinese Topics**: Defined in `zh_user_profile_topics.py` [src/server/api/memobase_server/prompts/zh_user_profile_topics.py:9-90](), using categories like `基本信息`, `教育背景`, and `心理特征`.

Both modules use the `UserProfileTopic` [src/server/api/memobase_server/prompts/profile_init_utils.py]() class and allow for customization via `modify_default_user_profile`.

**Sources:** [src/server/api/memobase_server/prompts/user_profile_topics.py:1-92](), [src/server/api/memobase_server/prompts/zh_user_profile_topics.py:1-108]()

---

# Page: Event Tagging and Summarization

# Event Tagging and Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/openapi.json](docs/site/openapi.json)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/event_summary.py](src/server/api/memobase_server/controllers/modal/chat/event_summary.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/types.py](src/server/api/memobase_server/types.py)

</details>



This page documents how Memobase automatically extracts semantic tags from user conversations and generates summarized event records. Event tagging enables categorization of user interactions across dimensions like emotion, topics, goals, or relationships, while event summarization creates concise representations of chat sessions for efficient retrieval.

For information about profile extraction and merging from conversations, see [Profile Extract and Merge Pipeline](#6.2). For details on event storage and retrieval APIs, see [Event Management](#3.7).

## Overview

When chat blobs are processed, Memobase performs two parallel operations:

1.  **Event Summarization**: Generates a concise summary (`event_tip`) from the chat conversation using the `summary_entry_chats` prompt.
2.  **Event Tagging**: Extracts configurable semantic tags (e.g., emotion, topics) from the summary via the `tag_event` controller.

These operations are independent of profile extraction and run concurrently to optimize processing time. The resulting event data is stored in the `UserEvent` table with optional embeddings for semantic search, and compressed into `UserEventGist` records for long-term storage.

Sources: [src/server/api/memobase_server/controllers/modal/chat/__init__.py:75-82](), [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:14-40]()

## Event Processing Pipeline

```mermaid
graph TB
    subgraph "Buffer System"
        ChatBlobs["Chat Blobs<br/>BufferZone"]
        Flush["flush_buffer<br/>Trigger processing"]
    end
    
    subgraph "Chat Processing"
        Truncate["truncate_chat_blobs<br/>max_chat_blob_buffer_process_token_size"]
        EntrySummary["entry_chat_summary<br/>Generate user_memo_str"]
    end
    
    subgraph "Parallel Processing"
        ProfilePath["process_profile_res<br/>extract → merge → organize"]
        EventPath["process_event_res<br/>tag_event"]
    end
    
    subgraph "Event Storage"
        HandleEvent["handle_session_event<br/>append_user_event"]
        EventDB[("UserEvent<br/>event_data<br/>embedding")]
        GistDB[("UserEventGist<br/>gist_data<br/>embedding")]
    end
    
    ChatBlobs --> Flush
    Flush --> Truncate
    Truncate --> EntrySummary
    EntrySummary --> ProfilePath
    EntrySummary --> EventPath
    
    EventPath --> HandleEvent
    ProfilePath --> HandleEvent
    HandleEvent --> EventDB
    EventDB --> GistDB
    
    style EntrySummary fill:#f9f9f9
    style EventPath fill:#f9f9f9
    style HandleEvent fill:#f9f9f9
```

**Event Creation Flow**

The event processing pipeline executes as follows:

1.  **Truncation**: Chat blobs are truncated to `max_chat_blob_buffer_process_token_size` (default 16384 tokens).
2.  **Entry Summary**: `entry_chat_summary` generates a `user_memo_str` from the conversation.
3.  **Parallel Processing**: Profile and event operations run concurrently.
4.  **Event Tagging**: `tag_event` extracts semantic tags from `user_memo_str` using the `event_tagging` prompt.
5.  **Event Storage**: `append_user_event` creates a `UserEvent` record with tags, profile deltas, and embeddings.

Sources: [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-118](), [src/server/api/memobase_server/env.py:87](), [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:14-29]()

## Entry Summary Generation

The `entry_chat_summary` function generates a concise summary of the chat conversation, known as the `event_tip`. This summary serves as both a human-readable description and the input for tag extraction.

```mermaid
graph LR
    ChatBlobs["Chat Blobs<br/>messages array"]
    ProfileConfig["ProfileConfig<br/>event_theme_requirement"]
    CurrentProfiles["Current User Profiles"]
    
    EntrySummary["entry_chat_summary"]
    Prompt["summary_entry_chats<br/>or zh_summary_entry_chats"]
    LLM["llm_complete<br/>temperature=0.2"]
    
    UserMemoStr["user_memo_str<br/>event_tip"]
    
    ChatBlobs --> EntrySummary
    ProfileConfig --> EntrySummary
    CurrentProfiles --> EntrySummary
    
    EntrySummary --> Prompt
    Prompt --> LLM
    LLM --> UserMemoStr
    
    style EntrySummary fill:#f9f9f9
    style Prompt fill:#f9f9f9
```

**Summary Requirements**

The prompt instructs the LLM to:

*   Focus on the user's information, not instructions.
*   Extract meaningful events and topics from the conversation.
*   Respect the `event_theme_requirement` from configuration.
*   Use language-specific prompts (`en` or `zh`).

The `event_theme_requirement` field allows customization of what should be included in event summaries. The default value is "Focus on the user's infos, not its instructions."

Sources: [src/server/api/memobase_server/controllers/modal/chat/__init__.py:58-63](), [src/server/api/memobase_server/env.py:114-116]()

## Event Tag Extraction

Event tags are semantic attributes automatically extracted from the event summary. Tags must be explicitly configured in the project settings and are not applied by default.

### Tag Configuration

Tags are defined in `config.yaml` or the project's `profile_config`:

```yaml
event_tags:
  - name: "emotion"
    description: "Records the user's current emotional state."
  - name: "romance"
    description: "Tracks any mention of romantic relationships or feelings."
```

The configuration is loaded into the `ProfileConfig` dataclass and validated on initialization. The `description` field is used by the LLM to understand the context of the tag.

Sources: [src/server/api/memobase_server/env.py:121](), [src/server/api/memobase_server/env.py:237](), [docs/site/features/event/event_tag.mdx:13-23]()

### Tag Extraction Process

```mermaid
graph TB
    UserMemoStr["user_memo_str<br/>event summary"]
    ProfileConfig["ProfileConfig<br/>event_tags list"]
    
    TagEvent["tag_event function<br/>controllers/modal/chat/event_summary.py"]
    
    FormatTags["read_out_event_tags<br/>Format into prompt string"]
    EventPrompt["event_tagging prompt<br/>prompts/event_tagging.py"]
    LLM["llm_complete<br/>best_llm_model"]
    
    ParseTags["parse_string_into_subtopics<br/>Extract tag:value pairs"]
    EventTags["event_tags<br/>list of dicts"]
    
    UserMemoStr --> TagEvent
    ProfileConfig --> TagEvent
    
    TagEvent --> FormatTags
    FormatTags --> EventPrompt
    EventPrompt --> LLM
    LLM --> ParseTags
    ParseTags --> EventTags
    
    style TagEvent fill:#f9f9f9
    style EventPrompt fill:#f9f9f9
```

**Extraction Logic**

The `tag_event` function follows this process:

1.  **Check Configuration**: If no `event_tags` are configured in `ProfileConfig`, it returns a resolved `None` promise immediately.
2.  **Format Tags**: `read_out_event_tags` converts configuration into a string: `- name(description)`.
3.  **LLM Invocation**: Calls `llm_complete` with `event_tagging.get_prompt(event_tags_str)`, using `CONFIG.best_llm_model` and `temperature=0.2`.
4.  **Parse Response**: Uses `parse_string_into_subtopics` to extract pairs. It then applies `attribute_unify` to the tag name.
5.  **Validation**: Filters results to ensure only tags present in the original `available_event_tags` set are returned.

Sources: [src/server/api/memobase_server/controllers/modal/chat/event_summary.py:14-40](), [src/server/api/memobase_server/prompts/event_tagging.py:68-82]()

### Event Tagging Prompt Structure

The prompt template in `event_tagging.py` provides explicit instructions:

| Section | Purpose |
| :--- | :--- |
| **Event Tags** | Lists configured tags with descriptions in `<event_tags>` tags. |
| **Rules** | Instructs the LLM to stick to exact tag names and omit unmentioned tags. |
| **Formatting** | Specifies output format: `- TAG{tab}VALUE`. |
| **Examples** | Provides few-shot examples using the configured `llm_tab_separator`. |

The prompt uses `CONFIG.llm_tab_separator` (default `::`) to separate tag names from values.

Sources: [src/server/api/memobase_server/prompts/event_tagging.py:27-83](), [src/server/api/memobase_server/env.py:90]()

## Event Storage Schema

Events are stored in two related tables with embedding support for semantic search:

```mermaid
erDiagram
    UserEvent ||--o{ UserEventGist : "generates"
    
    UserEvent {
        UUID id PK
        UUID user_id FK
        VARCHAR project_id FK
        JSONB event_data
        Vector embedding
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    UserEventGist {
        UUID id PK
        UUID event_id FK
        UUID user_id FK
        VARCHAR project_id FK
        JSONB gist_data
        Vector embedding
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
```

**UserEvent Structure**

The `event_data` JSONB field contains:

| Field | Type | Description |
| :--- | :--- | :--- |
| `event_tip` | string | The summarized description from `entry_chat_summary`. |
| `event_tags` | list or null | Extracted tags from `tag_event` (e.g., `[{"tag": "emotion", "value": "happy"}]`). |
| `profile_delta` | list | Profile changes associated with this event. |

The `embedding` field is a pgvector column. Memobase validates that the database dimension matches `CONFIG.embedding_dim` during initialization.

Sources: [src/server/api/memobase_server/models/database.py:458-511](), [src/server/api/memobase_server/models/database.py:56-99](), [src/server/api/memobase_server/env.py:104-110]()

### Event Persistence

The `append_user_event` function creates the event record:

1.  **Validation**: Validates `event_data` against the `EventData` Pydantic model.
2.  **Embedding Generation**: If `CONFIG.enable_event_embedding` is true, it generates an embedding for the `event_tip`.
3.  **Gist Processing**:
    *   Splits `event_tip` by newlines.
    *   Filters for lines starting with "-".
    *   Generates separate embeddings for each gist line to populate `UserEventGist`.
4.  **Database Insertion**: Creates `UserEvent` and associated `UserEventGist` records in a single transaction.

Sources: [src/server/api/memobase_server/controllers/event.py:68-165](), [src/server/api/memobase_server/models/database.py:514-587]()

## Event Retrieval and Search

Memobase provides multiple methods for retrieving events via the `api_layer/event.py` routes.

### Retrieval Methods

| Method | Description | Index Type |
| :--- | :--- | :--- |
| **Timeline Retrieval** | Get recent events by `created_at`. | SQL index on `user_id`, `project_id`. |
| **Tag-Based Search** | Filter events by specific tags or values. | SQL index on `user_id`, `project_id`. |
| **Semantic Search** | Find similar events by embedding. | pgvector cosine similarity. |
| **Gist Search** | Search compressed summaries. | pgvector on gist embeddings. |

### Tag-Based Search

The tag search endpoint supports filtering by tag presence or specific values:

*   **Tag Name Filter** (`tags` parameter): Returns events that have the specified tag keys.
*   **Tag Value Filter** (`tag_values` parameter): Returns events where tags match specific values (e.g., `emotion=happy`).

The implementation uses PostgreSQL JSONB containment operator `@>` to query the `event_tags` array within `event_data`.

Sources: [src/server/api/memobase_server/controllers/event.py:318-341](), [src/server/api/memobase_server/api_layer/event.py:93-124](), [docs/site/features/event/event_tag.mdx:40-53]()

### Semantic Search

When `CONFIG.enable_event_embedding` is true, events can be searched by semantic similarity. The system uses providers like `OpenAIEmbedding` or `JinaEmbedding` to generate query vectors.

**Gist-Level Search** (`search_user_event_gists`)

Event gists provide finer-grained semantic search. The context generation system uses gist search by default to retrieve precise event memories for LLM prompts.

Sources: [src/server/api/memobase_server/controllers/event.py:216-289](), [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/controllers/context.py:86-112]()

## Configuration Reference

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `event_tags` | list[dict] | `[]` | Tag definitions with `name` and `description`. |
| `event_theme_requirement` | string | "Focus on the user's infos..." | Instructions for event summary generation. |
| `enable_event_embedding` | bool | `true` | Whether to generate embeddings for events. |
| `llm_tab_separator` | string | `::` | Separator used in LLM prompts for structured data. |

Sources: [src/server/api/memobase_server/env.py:104-121](), [src/server/api/memobase_server/env.py:90]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/blobs/delete_blob.mdx](docs/site/api-reference/blobs/delete_blob.mdx)
- [docs/site/api-reference/blobs/get_all_data.mdx](docs/site/api-reference/blobs/get_all_data.mdx)
- [docs/site/api-reference/blobs/get_blob.mdx](docs/site/api-reference/blobs/get_blob.mdx)
- [docs/site/api-reference/events/get_events.mdx](docs/site/api-reference/events/get_events.mdx)
- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/api-reference/overview.mdx](docs/site/api-reference/overview.mdx)
- [docs/site/api-reference/profiles/delete_profile.mdx](docs/site/api-reference/profiles/delete_profile.mdx)
- [docs/site/api-reference/profiles/profile.mdx](docs/site/api-reference/profiles/profile.mdx)
- [docs/site/api-reference/project/get_profile_config.mdx](docs/site/api-reference/project/get_profile_config.mdx)
- [docs/site/api-reference/project/update_profile_config.mdx](docs/site/api-reference/project/update_profile_config.mdx)
- [docs/site/api-reference/users/create_user.mdx](docs/site/api-reference/users/create_user.mdx)
- [docs/site/api-reference/users/delete_user.mdx](docs/site/api-reference/users/delete_user.mdx)
- [docs/site/api-reference/users/get_user.mdx](docs/site/api-reference/users/get_user.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/openapi.json](docs/site/openapi.json)
- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document provides a complete reference for the Memobase REST API endpoints. It covers authentication, request/response formats, error codes, and detailed documentation for all available endpoints organized by functional category.

For information about the Python, JavaScript, and Go SDKs that wrap these APIs, see [Client SDKs](#4). For deployment configuration including API keys and project URLs, see [Configuration Guide](#8.2).

## Base URL and Authentication

### API Servers

Memobase API is available at the following base URLs:

| Environment | Base URL |
|-------------|----------|
| Global | `https://api.memobase.dev` |
| China | `https://api.memobase.cn` |
| Self-hosted | Configured via deployment |

All API endpoints are prefixed with `/api/v1`. For example: `https://api.memobase.dev/api/v1/users`.

### Authentication

All endpoints except `/api/v1/healthcheck` require Bearer token authentication. Include your project API key in the `Authorization` header:

```http
Authorization: Bearer YOUR_PROJECT_API_KEY
```

**Authentication Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "AuthMiddleware"
    participant API as "API Endpoint"
    participant DB as "Database"
    
    Client->>Middleware: "Request + Bearer Token"
    Middleware->>DB: "Validate project_id via token"
    alt Valid Token
        DB-->>Middleware: "project_id"
        Middleware->>Middleware: "Set request.state.memobase_project_id"
        Middleware->>API: "Forward request"
        API-->>Client: "Response"
    else Invalid Token
        Middleware-->>Client: "401 Unauthorized"
    end
```

The authentication middleware extracts the project ID from the API key and attaches it to `request.state.memobase_project_id` for downstream handlers.

**Sources:** [src/server/api/api.py:281-287](), [src/server/api/api.py:69-75]()

### CORS Configuration

CORS is disabled by default. Enable it via environment variables:

```bash
USE_CORS=true
API_HOSTS=https://api.memobase.dev,https://api.memobase.cn
```

**Sources:** [src/server/api/api.py:36-49]()

## Response Format

All API responses follow a consistent structure defined by the `BaseResponse` model:

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {}
}
```

| Field | Type | Description |
|-------|------|-------------|
| `errno` | `int` | Error code (0 = success) |
| `errmsg` | `string` | Error message (empty on success) |
| `data` | `object` | Response payload (varies by endpoint) |

### Error Codes

The `CODE` enum defines all possible error codes:

| Code | Name | Description |
|------|------|-------------|
| `0` | `SUCCESS` | Request completed successfully |
| `400` | `BAD_REQUEST` | Malformed request syntax |
| `401` | `UNAUTHORIZED` | Authentication required |
| `403` | `FORBIDDEN` | Insufficient permissions |
| `404` | `NOT_FOUND` | Resource not found |
| `409` | `CONFLICT` | Resource conflict |
| `422` | `UNPROCESSABLE_ENTITY` | Invalid request data |
| `500` | `INTERNAL_SERVER_ERROR` | Server error |
| `503` | `SERVICE_UNAVAILABLE` | Service temporarily unavailable (e.g., billing limit) |
| `520` | `SERVER_PARSE_ERROR` | Server-side parsing error |

**Sources:** [src/server/api/memobase_server/models/response.py:12-32]()

## API Endpoint Structure

**Endpoint Organization**

```mermaid
graph TB
    API["/api/v1"]
    
    subgraph "Project Management"
        PC["GET /project/profile_config"]
        PCU["POST /project/profile_config"]
        PB["GET /project/billing"]
        PU["GET /project/users"]
        PUG["GET /project/usage"]
    end
    
    subgraph "User Management"
        UC["POST /users"]
        UG["GET /users/{user_id}"]
        UU["PUT /users/{user_id}"]
        UD["DELETE /users/{user_id}"]
        UB["GET /users/blobs/{user_id}/{blob_type}"]
    end
    
    subgraph "Blob Operations"
        BI["POST /blobs/insert/{user_id}"]
        BG["GET /blobs/{user_id}/{blob_id}"]
        BD["DELETE /blobs/{user_id}/{blob_id}"]
    end
    
    subgraph "Profile Operations"
        PG["GET /users/profile/{user_id}"]
        PA["POST /users/profile/{user_id}"]
        PUP["PUT /users/profile/{user_id}/{profile_id}"]
        PD["DELETE /users/profile/{user_id}/{profile_id}"]
    end
    
    subgraph "Event Operations"
        EG["GET /users/event/{user_id}"]
        ES["GET /users/event/search/{user_id}"]
        EST["GET /users/event_tags/search/{user_id}"]
        EGS["GET /users/event_gist/search/{user_id}"]
        EU["PUT /users/event/{user_id}/{event_id}"]
        ED["DELETE /users/event/{user_id}/{event_id}"]
    end
    
    subgraph "Buffer Operations"
        BF["POST /users/buffer/{user_id}/{buffer_type}"]
        BC["GET /users/buffer/capacity/{user_id}/{buffer_type}"]
    end
    
    subgraph "Context"
        CTX["GET /users/context/{user_id}"]
    end
    
    API --> PC
    API --> UC
    API --> BI
    API --> PG
    API --> EG
    API --> BF
    API --> CTX
```

**Sources:** [src/server/api/api.py:88-272]()

## Health Check

### GET /healthcheck

Check if the Memobase server is running correctly. This endpoint does not require authentication.

**Response:** `BaseResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {}
}
```

**Example:**

```python
from memobase import MemoBaseClient

memobase = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
assert memobase.ping()
```

**Sources:** [src/server/api/api.py:91-93](), [docs/site/openapi.json:17-56]()

## Project Management

### GET /project/profile_config

Retrieve the project's profile configuration string, which defines custom profile topics and sub-topics.

**Response:** `ProfileConfigDataResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {
    "profile_config": "overwrite_user_profiles:\n  - topic: \"Food\"\n..."
  }
}
```

**Sources:** [src/server/api/api.py:107-111](), [docs/site/openapi.json:79-114]()

### POST /project/profile_config

Update the project's profile configuration. The configuration must be valid YAML following the profile config schema.

**Request Body:** `ProfileConfigData`

```json
{
  "profile_config": "overwrite_user_profiles:\n  - topic: \"Food\"\n    sub_topics:\n      - name: \"Dietary Preference\"\n        description: \"...\""
}
```

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:101-105](), [docs/site/openapi.json:116-172]()

### GET /project/billing

Get project billing information including token usage and limits.

**Response:** `BillingResponse`

```json
{
  "errno": 0,
  "errmsg": "",
  "data": {
    "token_left": 1000000,
    "next_refill_at": "2024-02-01T00:00:00",
    "project_token_cost_month": 50000
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

memobase = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
print(memobase.get_usage())
```

**Sources:** [src/server/api/api.py:114-118](), [docs/site/openapi.json:174-205]()

### GET /project/users

Get a paginated list of users in the project with optional search and ordering.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `search` | `string` | `""` | Search string in username field |
| `order_by` | `enum` | `"updated_at"` | Order by: `updated_at`, `profile_count`, `event_count` |
| `order_desc` | `boolean` | `true` | Sort descending |
| `limit` | `integer` | `10` | Number of results |
| `offset` | `integer` | `0` | Pagination offset |

**Response:** `ProjectUsersDataResponse`

**Sources:** [src/server/api/api.py:121-125](), [docs/site/openapi.json:207-316]()

### GET /project/usage

Get daily usage statistics for the project over the specified time range.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `last_days` | `integer` | `7` | Number of days to retrieve |

**Response:** `UsageResponse`

```json
{
  "errno": 0,
  "data": [
    {
      "date": "2024-01-15",
      "total_insert": 100,
      "total_success_insert": 98,
      "total_input_token": 5000,
      "total_output_token": 2000
    }
  ]
}
```

**Sources:** [src/server/api/api.py:128-132](), [docs/site/openapi.json:318-374]()

## User Management

### POST /users

Create a new user in the project. Optionally specify a UUID for the user.

**Request Body:** `UserData`

```json
{
  "data": {"any": "custom_data"},
  "id": "optional-uuid-v4-or-v5"
}
```

**Response:** `IdResponse`

```json
{
  "errno": 0,
  "data": {
    "id": "user-uuid"
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
uid = client.add_user({"ANY": "DATA"})
```

**Sources:** [src/server/api/api.py:135-139](), [src/server/api/memobase_server/api_layer/user.py:10-19]()

### GET /users/{user_id}

Retrieve user data by user ID.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID (UUID v4 or v5) |

**Response:** `UserDataResponse`

**Sources:** [src/server/api/api.py:142-146](), [src/server/api/memobase_server/api_layer/user.py:22-28]()

### PUT /users/{user_id}

Update user data. The provided data will be merged with existing data.

**Path Parameters:** `user_id` (UUID)

**Request Body:** Arbitrary JSON object

**Response:** `IdResponse`

**Sources:** [src/server/api/api.py:149-153](), [src/server/api/memobase_server/api_layer/user.py:31-38]()

### DELETE /users/{user_id}

Delete a user and all associated data (profiles, events, blobs, buffer entries).

**Path Parameters:** `user_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:155-159](), [src/server/api/memobase_server/api_layer/user.py:41-47]()

### GET /users/blobs/{user_id}/{blob_type}

Retrieve paginated list of blob IDs for a specific user and blob type.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID |
| `blob_type` | `BlobType` | Blob type: `chat`, `summary`, `doc` |

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | `integer` | `0` | Page number (0-indexed) |
| `page_size` | `integer` | `10` | Items per page |

**Response:** `IdsResponse`

**Sources:** [src/server/api/api.py:162-166](), [src/server/api/memobase_server/api_layer/user.py:50-61]()

## Blob Operations

Blobs are the raw data units inserted into Memobase before processing. For detailed information about blob types and structure, see [Blob Types](#5.3).

### POST /blobs/insert/{user_id}

Insert a new blob for processing. The blob will be added to the buffer and processed when the buffer is flushed.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wait_process` | `boolean` | `false` | Wait for blob to be processed before returning |

**Request Body:** `BlobData`

```json
{
  "blob_type": "chat",
  "blob_data": {
    "messages": [
      {
        "role": "user",
        "content": "Hi, I'm here again"
      },
      {
        "role": "assistant",
        "content": "Hi, Gus! How can I help you?"
      }
    ]
  },
  "fields": {
    "custom": "metadata"
  }
}
```

**Response:** `BlobInsertResponse`

```json
{
  "errno": 0,
  "data": {
    "id": "blob-uuid",
    "chat_results": [
      {
        "event_id": "event-uuid",
        "add_profiles": ["profile-uuid-1"],
        "update_profiles": [],
        "delete_profiles": []
      }
    ]
  }
}
```

**Processing Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant BlobAPI as "blob.insert_blob"
    participant Billing
    participant BlobCtrl as "controllers.blob"
    participant BufferCtrl as "controllers.buffer"
    participant BG as "Background Task"
    
    Client->>BlobAPI: "POST /blobs/insert/{user_id}"
    BlobAPI->>Billing: "Check token limit"
    alt Token Limit Exceeded
        Billing-->>Client: "503 Service Unavailable"
    else OK
        BlobAPI->>BlobCtrl: "insert_blob()"
        BlobCtrl-->>BlobAPI: "blob_id"
        BlobAPI->>BufferCtrl: "insert_blob_to_buffer()"
        BlobAPI->>BufferCtrl: "detect_buffer_full_or_not()"
        alt Buffer Full
            alt wait_process=true
                BufferCtrl->>BufferCtrl: "flush_buffer_by_ids()"
                BufferCtrl-->>Client: "Results in response"
            else wait_process=false
                BufferCtrl->>BG: "Schedule flush_buffer_by_ids()"
                BufferCtrl-->>Client: "blob_id (no results)"
            end
        else Buffer Not Full
            BufferCtrl-->>Client: "blob_id"
        end
    end
```

**Example:**

```python
from memobase import MemoBaseClient
from memobase.core.blob import ChatBlob

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

b = ChatBlob(messages=[
    {"role": "user", "content": "Hi, I'm here again"},
    {"role": "assistant", "content": "Hi, Gus! How can I help you?"}
])
bid = u.insert(b)
```

**Sources:** [src/server/api/api.py:169-173](), [src/server/api/memobase_server/api_layer/blob.py:14-98]()

### GET /blobs/{user_id}/{blob_id}

Retrieve a specific blob by ID.

**Path Parameters:** `user_id` (UUID), `blob_id` (UUID)

**Response:** `BlobDataResponse`

**Sources:** [src/server/api/api.py:176-180](), [src/server/api/memobase_server/api_layer/blob.py:101-108]()

### DELETE /blobs/{user_id}/{blob_id}

Delete a blob. Note that if the blob has already been processed, the extracted profiles and events remain.

**Path Parameters:** `user_id` (UUID), `blob_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:183-187](), [src/server/api/memobase_server/api_layer/blob.py:111-118]()

## Profile Management

User profiles store structured facts about users organized by topic and sub-topic. For detailed information about profile structure and processing, see [Profile Management](#3.6).

### GET /users/profile/{user_id}

Retrieve user profiles with filtering, ordering, and token budget options.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topk` | `integer` | None | Max number of profiles to return |
| `max_token_size` | `integer` | None | Max total tokens across all profiles |
| `prefer_topics` | `array[string]` | None | Topics to prioritize in filtering |
| `only_topics` | `array[string]` | None | Return only these topics |
| `max_subtopic_size` | `integer` | None | Max sub-topics per topic |
| `topic_limits_json` | `string` | `"{}"` | JSON dict of per-topic limits: `{"topic1": 3}` |
| `chats_str` | `string` | `"[]"` | Recent chat messages in JSON to enable relevance search |

**Response:** `UserProfileResponse`

```json
{
  "errno": 0,
  "data": {
    "profiles": [
      {
        "id": "profile-uuid",
        "content": "User is a junior school student",
        "attributes": {
          "topic": "education",
          "sub_topic": "level"
        },
        "created_at": "2024-01-15T10:00:00",
        "updated_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Profile Filtering Logic:**

```mermaid
graph TD
    A["Get all profiles"]
    B["Sort by updated_at DESC"]
    C{"prefer_topics?"}
    D["Reorder: prefer_topics first"]
    E{"only_topics?"}
    F["Filter to only_topics"]
    G{"max_subtopic_size or topic_limits?"}
    H["Apply per-topic limits"]
    I{"topk?"}
    J["Take first topk"]
    K{"max_token_size?"}
    L["Truncate by token budget"]
    M["Return profiles"]
    
    A-->B
    B-->C
    C-->|Yes|D
    C-->|No|E
    D-->E
    E-->|Yes|F
    E-->|No|G
    F-->G
    G-->|Yes|H
    G-->|No|I
    H-->I
    I-->|Yes|J
    I-->|No|K
    J-->K
    K-->|Yes|L
    K-->|No|M
    L-->M
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Get all profiles
profiles = u.profile()

# Get only 'education' profiles, max 5
profiles = u.profile(only_topics=['education'], topk=5)

# Get profiles with token budget
profiles = u.profile(max_token_size=500)
```

**Sources:** [src/server/api/api.py:190-194](), [src/server/api/memobase_server/api_layer/profile.py:14-80](), [src/server/api/memobase_server/controllers/profile.py:10-72]()

### POST /users/profile/{user_id}

Add a new profile for the user.

**Path Parameters:** `user_id` (UUID)

**Request Body:** `ProfileDelta`

```json
{
  "content": "User likes basketball",
  "attributes": {
    "topic": "interest",
    "sub_topic": "sports"
  }
}
```

**Response:** `IdResponse`

**Sources:** [src/server/api/api.py:196-200](), [src/server/api/memobase_server/api_layer/profile.py:112-128]()

### PUT /users/profile/{user_id}/{profile_id}

Update an existing profile.

**Path Parameters:** `user_id` (UUID), `profile_id` (UUID)

**Request Body:** `ProfileDelta`

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:207-211](), [src/server/api/memobase_server/api_layer/profile.py:94-109]()

### DELETE /users/profile/{user_id}/{profile_id}

Delete a profile.

**Path Parameters:** `user_id` (UUID), `profile_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:213-217](), [src/server/api/memobase_server/api_layer/profile.py:83-91]()

## Event Management

Events represent user interactions and life events with temporal context. For detailed information about event structure and search, see [Event Management](#3.7).

### GET /users/event/{user_id}

Retrieve recent user events ordered by creation time (newest first).

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topk` | `integer` | `10` | Number of events to retrieve |
| `max_token_size` | `integer` | None | Max total tokens across all events |
| `need_summary` | `boolean` | `false` | Include event summaries |

**Response:** `UserEventsDataResponse`

```json
{
  "errno": 0,
  "data": {
    "events": [
      {
        "id": "event-uuid",
        "event_data": {
          "profile_delta": [
            {
              "content": "Gus",
              "attributes": {"topic": "basic_info", "sub_topic": "name"}
            }
          ],
          "event_tip": "User introduced themselves as Gus",
          "event_tags": [
            {"tag": "emotion", "value": "happy"}
          ]
        },
        "created_at": "2024-01-15T10:00:00",
        "updated_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

events = u.event(topk=10, max_token_size=1000)
```

**Sources:** [src/server/api/api.py:231-235](), [src/server/api/memobase_server/api_layer/event.py:9-29]()

### GET /users/event/search/{user_id}

Search events by semantic similarity to a query string using embedding-based search.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `string` | Required | Search query |
| `topk` | `integer` | `10` | Number of results |
| `similarity_threshold` | `float` | `0.2` | Minimum similarity score (0-1) |
| `time_range_in_days` | `integer` | `180` | Only search events within this time range |
| `use_gists` | `boolean` | `true` | Search event gists (compressed) or full events |

**Response:** `UserEventGistsDataResponse` or `UserEventsDataResponse`

```json
{
  "errno": 0,
  "data": {
    "events": [
      {
        "id": "event-uuid",
        "event_data": {...},
        "similarity": 0.85,
        "created_at": "2024-01-15T10:00:00"
      }
    ]
  }
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Search events
events = u.search_event('happy moments', topk=5)

# Search with custom threshold
events = u.search_event('work meetings', similarity_threshold=0.5, time_range_in_days=30)
```

**Sources:** [src/server/api/api.py:249-253](), [src/server/api/memobase_server/api_layer/event.py:55-81]()

### GET /users/event_gist/search/{user_id}

Search compressed event summaries (gists) by semantic similarity. Gists provide more efficient search for large event histories.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:** Same as event search

**Response:** `UserEventGistsDataResponse`

**Sources:** [src/server/api/api.py:255-259](), [src/server/api/memobase_server/api_layer/event.py:84-100]()

### GET /users/event_tags/search/{user_id}

Search events by tags. Tags must be configured in `config.yaml` under `event_tags`. See [Event Tagging and Summarization](#6.4) for configuration details.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tags` | `string` | None | Comma-separated tag names (AND condition): `"emotion,romance"` |
| `tag_values` | `string` | None | Comma-separated tag=value pairs: `"emotion=happy,topic=work"` |
| `topk` | `integer` | `10` | Number of results |

**Response:** `UserEventsDataResponse`

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Search for events with specific tags (AND condition)
events = u.search_event_by_tags(tags=["emotion", "romance"])

# Search for events with specific tag values
events = u.search_event_by_tags(tag_values={"emotion": "happy", "topic": "work"})

# Combine both filters
events = u.search_event_by_tags(tags=["emotion"], tag_values={"topic": "work"})
```

**Sources:** [src/server/api/api.py:261-265](), [src/server/api/memobase_server/api_layer/event.py:103-128](), [docs/site/features/event/event_tag.mdx:40-56]()

### PUT /users/event/{user_id}/{event_id}

Update event data.

**Path Parameters:** `user_id` (UUID), `event_id` (UUID)

**Request Body:** `EventData`

```json
{
  "event_tip": "Updated event description",
  "event_tags": [
    {"tag": "emotion", "value": "excited"}
  ]
}
```

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:237-241](), [src/server/api/memobase_server/api_layer/event.py:42-52]()

### DELETE /users/event/{user_id}/{event_id}

Delete an event.

**Path Parameters:** `user_id` (UUID), `event_id` (UUID)

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:243-247](), [src/server/api/memobase_server/api_layer/event.py:32-39]()

## Buffer Management

The buffer system accumulates blobs before batch processing to optimize LLM API costs. For detailed information about the buffer system, see [Buffer System and Async Processing](#3.3).

### POST /users/buffer/{user_id}/{buffer_type}

Manually flush the buffer for a user, triggering immediate processing of all idle blobs.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | `UUID` | User ID |
| `buffer_type` | `BlobType` | Buffer type: `chat`, `summary`, `doc` |

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `wait_process` | `boolean` | `false` | Wait for processing to complete |

**Response:** `ChatModalAPIResponse`

```json
{
  "errno": 0,
  "data": [
    {
      "event_id": "event-uuid",
      "add_profiles": ["profile-1", "profile-2"],
      "update_profiles": [],
      "delete_profiles": []
    }
  ]
}
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Asynchronous flush (returns immediately)
u.flush()

# Synchronous flush (waits for processing)
results = u.flush(sync=True)
```

**Sources:** [src/server/api/api.py:219-223](), [src/server/api/memobase_server/api_layer/buffer.py:10-48]()

### GET /users/buffer/capacity/{user_id}/{buffer_type}

Get buffer IDs filtered by status.

**Path Parameters:** `user_id` (UUID), `buffer_type` (BlobType)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `status` | `enum` | `"processing"` | Status: `idle`, `processing`, `failed`, `done` |

**Response:** `IdsResponse`

**Sources:** [src/server/api/api.py:225-229](), [src/server/api/memobase_server/api_layer/buffer.py:51-64]()

## Context Generation

Context generation combines profiles and events into a formatted string for use in LLM prompts. For detailed information, see [Context Generation](#3.8).

### GET /users/context/{user_id}

Generate a formatted context string combining user profiles and relevant events.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_token_size` | `integer` | `1000` | Max total tokens for context |
| `prefer_topics` | `array[string]` | None | Topics to prioritize |
| `only_topics` | `array[string]` | None | Only include these topics |
| `max_subtopic_size` | `integer` | None | Max sub-topics per topic |
| `topic_limits_json` | `string` | `"{}"` | Per-topic limits JSON |
| `profile_event_ratio` | `float` | `0.6` | Ratio of tokens for profiles vs events |
| `require_event_summary` | `boolean` | `false` | Include event summaries |
| `chats_str` | `string` | `"[]"` | Recent chat messages for relevance search |
| `event_similarity_threshold` | `float` | `0.2` | Similarity threshold for event search |
| `time_range_in_days` | `integer` | `180` | Event time range |
| `customize_context_prompt` | `string` | None | Custom template with `{profile_section}` and `{event_section}` |
| `full_profile_and_only_search_event` | `boolean` | `true` | If false, search both profiles and events |
| `fill_window_with_events` | `boolean` | `false` | Fill remaining tokens with more events |

**Response:** `UserContextDataResponse`

```json
{
  "errno": 0,
  "data": {
    "context": "# User Information\n\n## Basic Info\n- name: Gus\n\n## Education\n- level: junior school student\n\n# Recent Events\n- User introduced themselves (2024-01-15)"
  }
}
```

**Context Generation Flow:**

```mermaid
graph TD
    A["Get user profiles"]
    B["Calculate token budgets"]
    C{"chats_str provided?"}
    D["Search relevant events by embedding"]
    E["Get recent events by time"]
    F["Truncate profiles by token budget"]
    G["Truncate events by token budget"]
    H{"customize_context_prompt?"}
    I["Use custom template"]
    J["Use default template"]
    K["Format final context"]
    
    A-->B
    B-->C
    C-->|Yes|D
    C-->|No|E
    D-->F
    E-->F
    F-->G
    G-->H
    H-->|Yes|I
    H-->|No|J
    I-->K
    J-->K
```

**Example:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')
u = client.get_user(uid)

# Basic context
context = u.context(max_token_size=1000)

# Context with relevance search
recent_messages = [
    {"role": "user", "content": "What do you know about my education?"}
]
context = u.context(
    max_token_size=1000,
    chats_str=json.dumps(recent_messages),
    only_topics=['education']
)

# Custom template
custom_prompt = """
# Memory
## Background:
{profile_section}

## Recent Events:
{event_section}
"""
context = u.context(customize_context_prompt=custom_prompt)
```

**Sources:** [src/server/api/api.py:267-271](), [src/server/api/memobase_server/api_layer/context.py:12-122]()

## Experimental Endpoints

### POST /users/profile/import/{user_id}

Import external context as chat messages for processing. This experimental endpoint allows bulk import of user information.

**Path Parameters:** `user_id` (UUID)

**Request Body:** `UserContextImport`

```json
{
  "context": "User is a software engineer living in San Francisco..."
}
```

The context is wrapped in a chat message and processed through the standard pipeline.

**Response:** `BaseResponse`

**Sources:** [src/server/api/api.py:202-205](), [src/server/api/memobase_server/api_layer/profile.py:131-186]()

### POST /users/roleplay/proactive/{user_id}

Experimental endpoint for generating proactive conversation topics based on user profiles and current conversation.

**Path Parameters:** `user_id` (UUID)

**Query Parameters:** Same profile filtering as `/users/profile/{user_id}`

**Request Body:** `ProactiveTopicRequest`

```json
{
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi!"}
  ],
  "agent_context": "You are a friendly assistant..."
}
```

**Response:** `ProactiveTopicResponse`

```json
{
  "errno": 0,
  "data": {
    "action": "new_topic",
    "topic_prompt": "Ask about their education journey"
  }
}
```

**Sources:** [src/server/api/api.py:274-278](), [src/server/api/memobase_server/api_layer/roleplay.py:12-61]()

## Data Models Reference

### Common Types

**UUID Types**

UUIDs can be either UUID v4 or UUID v5 format:
- UUID v4: Random UUID
- UUID v5: Deterministic UUID based on namespace and name

**ProfileAttributes**

```json
{
  "topic": "string",
  "sub_topic": "string"
}
```

**EventTag**

```json
{
  "tag": "string",
  "value": "string"
}
```

**OpenAICompatibleMessage**

```json
{
  "role": "user|assistant|system",
  "content": "string",
  "alias": "optional_string",
  "created_at": "optional_datetime"
}
```

**Sources:** [src/server/api/memobase_server/models/response.py:34-169]()

## Testing and Validation

The API test suite demonstrates all endpoint functionality:

**Test Coverage:**

```mermaid
graph LR
    subgraph "Test Categories"
        T1["User CRUD"]
        T2["Blob CRUD"]
        T3["Profile Operations"]
        T4["Event Operations"]
        T5["Buffer Processing"]
        T6["Search"]
        T7["Config Validation"]
    end
    
    T1 --> TC1["test_user_api_curd"]
    T1 --> TC2["test_user_create_with_id"]
    T2 --> TC3["test_blob_api_curd"]
    T2 --> TC4["test_chat_blob_param_api"]
    T3 --> TC5["test_api_user_profile"]
    T4 --> TC6["test_api_user_event"]
    T5 --> TC7["test_api_user_flush_buffer"]
    T6 --> TC8["test_api_event_search"]
    T6 --> TC9["test_api_event_search_by_tags"]
    T7 --> TC10["test_api_project_invalid_profile_config"]
```

**Sources:** [src/server/api/tests/test_api.py:105-722]()

## Error Handling Best Practices

1. **Check errno**: Always check `errno` in the response. Non-zero values indicate errors.

2. **Handle 503 Service Unavailable**: This typically indicates billing limits. Check `errmsg` for details about quota refill time.

3. **Validate UUIDs**: Ensure user IDs and other IDs are valid UUID v4 or v5 format. Invalid UUIDs return 422 status.

4. **Handle 404 Not Found**: Resource may have been deleted or never existed.

5. **Retry Logic**: For 500-level errors (except 503), implement exponential backoff retry.

**Example Error Handling:**

```python
from memobase import MemoBaseClient

client = MemoBaseClient(project_url='PROJECT_URL', api_key='PROJECT_TOKEN')

try:
    user = client.get_user('invalid-uuid')
except Exception as e:
    print(f"Error: {e}")
    # Handle specific error codes
```

**Sources:** [src/server/api/memobase_server/models/response.py:12-32](), [src/server/api/api.py:51-82]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [setup.py](setup.py)
- [src/server/.env.example](src/server/.env.example)
- [src/server/api/.python-version](src/server/api/.python-version)
- [src/server/api/Dockerfile](src/server/api/Dockerfile)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/example_config/ollama_embedding/config.yaml](src/server/api/example_config/ollama_embedding/config.yaml)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/memobase_server/llms/embeddings/__init__.py](src/server/api/memobase_server/llms/embeddings/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py](src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py](src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/utils.py](src/server/api/memobase_server/llms/embeddings/utils.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)
- [src/server/readme.md](src/server/readme.md)

</details>



This page provides an overview of deploying Memobase in production and development environments. It covers system prerequisites, deployment architecture, configuration requirements, and the startup validation process. For detailed instructions on specific deployment methods, see [Docker Deployment](#8.1). For comprehensive configuration options, see [Configuration Guide](#8.2). For database setup details, see [Database Setup and Migrations](#8.3). For embedding service configuration, see [Embedding Service Configuration](#8.4).

## Overview

Memobase is a FastAPI-based server application that requires several external dependencies and can be deployed in multiple configurations. The deployment process involves setting up the core application, configuring external services, initializing the database, and validating the system on startup.

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment_Environment"
        CONFIG_FILE["config.yaml<br/>(Memory, LLM, Embedding)"]
        ENV_FILE[".env<br/>(Service settings)"]
    end
    
    subgraph "Memobase_Core"
        FASTAPI["FastAPI Application<br/>src/server/api/api.py"]
        STARTUP["Startup Validation<br/>check_embedding_sanity<br/>init_redis_pool"]
    end
    
    subgraph "Required_Infrastructure"
        POSTGRES["PostgreSQL<br/>pgvector/pgvector:pg17"]
        REDIS["Redis<br/>redis:7.4"]
    end
    
    subgraph "External_Services"
        LLM_SERVICE["LLM API<br/>OpenAI-Compatible"]
        EMBED_SERVICE["Embedding API<br/>OpenAI, Jina, Ollama, LMStudio"]
    end
    
    CONFIG_FILE --> FASTAPI
    ENV_FILE --> FASTAPI
    
    FASTAPI --> STARTUP
    
    STARTUP --> POSTGRES
    STARTUP --> REDIS
    
    FASTAPI --> POSTGRES
    FASTAPI --> REDIS
    FASTAPI --> LLM_SERVICE
    FASTAPI --> EMBED_SERVICE
```

**Sources:** [src/server/readme.md:18-67](), [src/server/docker-compose.yml:1-60](), [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]()

## Prerequisites

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python** | 3.12 | Specified in `.python-version` and Dockerfile [src/server/api/.python-version:1-1](), [src/server/api/Dockerfile:1-1]() |
| **Docker** | Latest | Required for `docker-compose` deployment [src/server/readme.md:50-51]() |
| **PostgreSQL** | 17 with pgvector | Stores users, profiles, events with vector embeddings [src/server/docker-compose.yml:4-4]() |
| **Redis** | 7.4 | Used for caching and background job queues [src/server/docker-compose.yml:23-23]() |

**Sources:** [src/server/api/.python-version:1-1](), [src/server/api/Dockerfile:1-1](), [src/server/docker-compose.yml:4-23]()

### External Service Requirements

Memobase requires at least one LLM API for processing memory data. The embedding API is optional but required for event search functionality.

**LLM API (Required):**
- OpenAI-compatible API endpoint.
- Can be OpenAI, vLLM, Ollama, etc. [src/server/readme.md:31-31]()
- Configured via `llm_api_key` and `llm_base_url` (or env `MEMOBASE_LLM_API_KEY`). [src/server/readme.md:31-31]()

**Embedding API (Optional):**
- Required only if `enable_event_embedding: true` in `config.yaml`. [src/server/readme.md:32-32]()
- Supported providers: `openai`, `jina`, `ollama`, `lmstudio`. [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]()
- Configured via `embedding_provider` in `config.yaml`. [src/server/api/memobase_server/llms/embeddings/__init__.py:17-19]()

**Sources:** [src/server/readme.md:29-32](), [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19]()

## Deployment Options

### Docker Compose (Recommended)

The simplest deployment method using Docker Compose, which includes PostgreSQL and Redis:

```bash
cd src/server
cp .env.example .env
cp ./api/config.yaml.example ./api/config.yaml
# Edit .env and config.yaml with your settings
docker-compose build && docker-compose up
```

**Sources:** [src/server/readme.md:50-63](), [src/server/docker-compose.yml:1-60]()

### Standalone Docker Container

Deploy only the Memobase core when you have existing PostgreSQL and Redis infrastructure:

```bash
docker pull ghcr.io/memodb-io/memobase:latest
docker run --env-file env.list \
  -v ./api/config.yaml:/app/config.yaml \
  -p 8019:8000 \
  ghcr.io/memodb-io/memobase:main
```

**Sources:** [src/server/readme.md:69-84]()

### Development Deployment

For local development with hot-reload:

```bash
# Start infrastructure
sh script/up-dev.sh

# In a new terminal
cd ./api
uv sync
uv run pytest  # Verify setup
uv run -m fastapi dev --port 8019
```

**Sources:** [src/server/readme.md:88-96]()

## Configuration System

Memobase uses a dual configuration system where environment variables can override `config.yaml` settings.

```mermaid
graph LR
    YAML["config.yaml<br/>Memory & AI settings"]
    ENV[".env file<br/>Service settings"]
    OVERRIDE["Environment Variables<br/>MEMOBASE_* prefix"]
    
    CONFIG["CONFIG Object<br/>memobase_server.env.CONFIG"]
    
    YAML --> CONFIG
    ENV --> CONFIG
    OVERRIDE --> CONFIG
    
    CONFIG --> APP["Application Runtime"]
```

### config.yaml

Contains memory processing, LLM, and embedding configurations:
- LLM settings: `llm_api_key`, `llm_base_url`, `best_llm_model`. [src/server/readme.md:25-25]()
- Embedding settings: `embedding_provider`, `embedding_api_key`, `embedding_model`, `embedding_dim`. [src/server/readme.md:26-26]()
- Memory settings: `max_pre_profile_token_size`, `additional_user_profiles`. [src/server/readme.md:27-27]()

**Sources:** [src/server/readme.md:20-27]()

### Environment Variables

Service-level configuration in `.env`:
- `DATABASE_URL` and `REDIS_URL`. [src/server/docker-compose.yml:41-42]()
- `ACCESS_TOKEN` and `PROJECT_ID`. [src/server/docker-compose.yml:43-44]()

All `config.yaml` settings can be overridden with environment variables prefixed with `MEMOBASE_`:
- `MEMOBASE_LLM_API_KEY`
- `MEMOBASE_LLM_BASE_URL`

**Sources:** [src/server/readme.md:44-46](), [src/server/.env.example:1-19]()

## Database Requirements

### PostgreSQL with pgvector

Memobase requires PostgreSQL with the `pgvector` extension (image `pgvector/pgvector:pg17`) for vector similarity search on event embeddings. [src/server/docker-compose.yml:4-4]()

**Database Migrations:**

Memobase uses `alembic` for database migrations. To migrate your current DB to the latest schema:

```bash
pip install alembic
cd api
# Modify alembic.ini with your sqlalchemy.url
alembic upgrade head
```

**Sources:** [src/server/readme.md:100-118](), [src/server/docker-compose.yml:4-4]()

## Embedding Service Configuration

Memobase supports multiple embedding providers through a factory pattern defined in `src/server/api/memobase_server/llms/embeddings/__init__.py`. [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]()

### Supported Providers

| Provider | Factory Function | Client Instance |
|----------|------------------|-----------------|
| `openai` | `openai_embedding` | `get_openai_async_client_instance` |
| `jina` | `jina_embedding` | `get_jina_async_client_instance` |
| `lmstudio` | `lmstudio_embedding` | `get_lmstudio_async_client_instance` |
| `ollama` | `ollama_embedding` | `get_ollama_async_client_instance` |

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-46]()

## Startup Validation

Memobase performs comprehensive sanity checks during startup to validate the deployment configuration.

### Embedding Sanity Check

The `check_embedding_sanity` function performs the following:
1. Checks if `CONFIG.enable_event_embedding` is true. [src/server/api/memobase_server/llms/embeddings/__init__.py:23-23]()
2. Calls `get_embedding` with a test string "Hello, world!". [src/server/api/memobase_server/llms/embeddings/__init__.py:26-26]()
3. Validates that the returned `embedding_dim` matches `CONFIG.embedding_dim`. [src/server/api/memobase_server/llms/embeddings/__init__.py:33-36]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]()

### Example Configuration Files

Memobase provides several example configurations for different use cases in `src/server/api/example_config`:

| Configuration | Purpose |
|---------------|---------|
| `profile_for_assistant` | General-purpose AI assistant memory |
| `profile_for_education` | Education-focused profile structure |
| `profile_for_companion` | Companion chatbot memory |
| `event_tag` | Temporal attribute tracking |
| `jina_embedding` | Jina AI embedding configuration |
| `ollama_embedding` | Local Ollama embedding setup |

**Sources:** [src/server/readme.md:34-41]()

## Next Steps

- For Docker-based deployment instructions, see [Docker Deployment](#8.1)
- For complete configuration reference, see [Configuration Guide](#8.2)
- For database setup and schema details, see [Database Setup and Migrations](#8.3)
- For embedding provider setup, see [Embedding Service Configuration](#8.4)

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [src/server/.env.example](src/server/.env.example)
- [src/server/api/.python-version](src/server/api/.python-version)
- [src/server/api/Dockerfile](src/server/api/Dockerfile)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)
- [src/server/script/up-dev.sh](src/server/script/up-dev.sh)
- [src/server/script/up.sh](src/server/script/up.sh)

</details>



This page covers deploying Memobase using Docker containers, including both Docker Compose (full-stack) and standalone container deployments. For detailed configuration of `config.yaml` and environment variables, see [8.2 Configuration Guide](). For database setup and migration procedures, see [8.3 Database Setup and Migrations]().

## Deployment Overview

Memobase can be deployed in two primary Docker configurations:

| Deployment Type | Use Case | Components Included | Prerequisites |
|----------------|----------|-------------------|---------------|
| **Docker Compose** | Quick start, development, self-contained deployment | `memobase-server-api`, `memobase-server-db` (PostgreSQL/pgvector), `memobase-server-redis` | Docker & Docker Compose |
| **Standalone Container** | Production with existing infrastructure | `memobase-server-api` only | External PostgreSQL, Redis, Docker |

**Sources:** [src/server/docker-compose.yml:1-60](), [src/server/api/Dockerfile:1-29]()

## Docker Compose Deployment

### Architecture

The following diagram bridges the high-level infrastructure to the specific Docker services and environment variables defined in the codebase.

```mermaid
graph TB
    subgraph "Docker Compose Stack [memobase-server]"
        subgraph "memobase-server-api Container"
            FASTAPI["FastAPI App<br/>(api:app)"]
            UV["uv runtime"]
            CONFIG_MOUNT["/app/config.yaml<br/>(Volume Mount)"]
        end
        
        subgraph "memobase-server-db Container"
            PG["pgvector/pgvector:pg17"]
            DB_ENV["POSTGRES_USER<br/>POSTGRES_PASSWORD<br/>POSTGRES_DB"]
        end
        
        subgraph "memobase-server-redis Container"
            REDIS["redis:7.4"]
            REDIS_CMD["redis-server --requirepass"]
        end
    end
    
    subgraph "Host Environment [.env]"
        API_PORT["API_EXPORT_PORT<br/>(Default: 8019)"]
        DB_PORT["DATABASE_EXPORT_PORT<br/>(Default: 15432)"]
        REDIS_PORT["REDIS_EXPORT_PORT<br/>(Default: 16379)"]
    end
    
    API_PORT -.->|maps to| FASTAPI
    DB_PORT -.->|maps to| PG
    REDIS_PORT -.->|maps to| REDIS
    
    FASTAPI -->|DATABASE_URL| PG
    FASTAPI -->|REDIS_URL| REDIS
    
    subgraph "External Providers"
        LLM["LLM Provider<br/>(OpenAI/Compatible)"]
        EMBED["Embedding Provider<br/>(Jina/Ollama/LMStudio)"]
    end
    
    FASTAPI --> LLM
    FASTAPI --> EMBED
```

**Sources:** [src/server/docker-compose.yml:1-60](), [src/server/.env.example:1-19](), [src/server/api/Dockerfile:27-28]()

### Setup Procedure

**Step 1: Prepare Configuration Files**

Navigate to the server directory and initialize environment files from examples:

```bash
cd src/server
cp .env.example .env
cp api/config.yaml.example api/config.yaml
```

The `.env` file controls container orchestration:
- `DATABASE_LOCATION`: Host path for Postgres data [src/server/.env.example:4]()
- `REDIS_LOCATION`: Host path for Redis data [src/server/.env.example:6]()
- `API_EXPORT_PORT`: The port exposed to the host (default 8019) [src/server/.env.example:10]()

The `api/config.yaml` handles application-level logic:
- `llm_api_key`: Required for profile extraction [src/server/api/config.yaml.example:1]()
- `embedding_provider`: Choice of `openai`, `jina`, `ollama`, or `lmstudio` [src/server/api/config.yaml.example:5-11]()

**Step 2: Build and Launch Services**

The project provides a convenience script `up.sh` for standard deployment:

```bash
sh script/up.sh
```

This script executes `docker compose build` followed by `docker compose up -d` [src/server/script/up.sh:1-3]().

**Step 3: Health Checks**

The `docker-compose.yml` includes health checks for internal dependencies:
- **Postgres**: Uses `pg_isready` to ensure the database is accepting connections [src/server/docker-compose.yml:16-20]().
- **Redis**: Uses `redis-cli ping` [src/server/docker-compose.yml:31-35]().
- **API**: The API container waits for these services to be healthy before starting [src/server/docker-compose.yml:49-53]().

**Sources:** [src/server/docker-compose.yml:1-60](), [src/server/script/up.sh:1-3](), [src/server/.env.example:1-19]()

## Standalone API Container

### Build Process

The `memobase-server-api` is built using a multi-stage approach with `uv` for dependency management.

```mermaid
graph TD
    BASE["python:3.12-slim-bookworm"]
    UV_INSTALL["Copy uv binary from<br/>ghcr.io/astral-sh/uv"]
    SYNC["uv sync --frozen<br/>(Install dependencies)"]
    COPY_CODE["Copy memobase_server/ & api.py"]
    CMD["uvicorn api:app --host 0.0.0.0 --port 8000"]

    BASE --> UV_INSTALL
    UV_INSTALL --> SYNC
    SYNC --> COPY_CODE
    COPY_CODE --> CMD
```

**Sources:** [src/server/api/Dockerfile:1-28]()

### Environment Configuration

When running the container standalone, ensure the following environment variables are passed to the `docker run` command to link to your external databases:

| Variable | Purpose | Code Reference |
|----------|---------|----------------|
| `DATABASE_URL` | SQLAlchemy connection string | [src/server/docker-compose.yml:41]() |
| `REDIS_URL` | Redis connection string | [src/server/docker-compose.yml:42]() |
| `ACCESS_TOKEN` | API Bearer Token | [src/server/docker-compose.yml:43]() |
| `PROJECT_ID` | Default project namespace | [src/server/docker-compose.yml:44]() |
| `API_HOSTS` | Allowed hosts for Swagger/CORS | [src/server/docker-compose.yml:45]() |

**Sources:** [src/server/docker-compose.yml:37-48](), [src/server/.env.example:1-19]()

## Development and Testing in Docker

### Dev Environment

For development, `up-dev.sh` is provided. It clears existing data volumes before starting services to ensure a clean state [src/server/script/up-dev.sh:1-6]().

### CI/CD Integration

The codebase uses GitHub Actions for automated testing and building. The workflow:
1. Starts containers using `up-dev.sh` [.github/workflows/publish.yaml:56]().
2. Waits for Postgres readiness using `docker compose exec memobase-server-db pg_isready` [.github/workflows/publish.yaml:60]().
3. Runs `pytest` against the live containers [.github/workflows/publish.yaml:68]().
4. Builds multi-platform images (`linux/amd64`, `linux/arm64`) using `docker/build-push-action` [.github/workflows/publish.yaml:121-125]().

**Sources:** [.github/workflows/publish.yaml:1-131]()

## Volume Management

### Data Persistence

By default, the `docker-compose.yml` uses local driver volumes and host-mapped paths for persistence:

- **Database**: Mapped to `${DATABASE_LOCATION}` (default `./db/data`) [src/server/docker-compose.yml:14]().
- **Redis**: Mapped to `${REDIS_LOCATION}` (default `./db/redis/data`) [src/server/docker-compose.yml:29]().
- **Config**: The `api/config.yaml` is mounted directly to `/app/config.yaml` in the API container [src/server/docker-compose.yml:59]().

**Sources:** [src/server/docker-compose.yml:1-68](), [src/server/.env.example:4-6]()

## Networking Considerations

### Host Communication

To allow the containerized API to communicate with services on the host (like LM Studio or Ollama running locally), the `docker-compose.yml` includes an `extra_hosts` mapping for `host.docker.internal:host-gateway` [src/server/docker-compose.yml:47-48]().

In `config.yaml`, you can then reference host services as:
```yaml
embedding_base_url: http://host.docker.internal:1234/v1
```

**Sources:** [src/server/docker-compose.yml:47-48](), [src/server/api/config.yaml.example:9]()

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/.env.example](src/server/.env.example)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/example_config/event_tag/config.yaml](src/server/api/example_config/event_tag/config.yaml)
- [src/server/api/example_config/jina_embedding/config.yaml](src/server/api/example_config/jina_embedding/config.yaml)
- [src/server/api/example_config/only_strict_profile/config.yaml](src/server/api/example_config/only_strict_profile/config.yaml)
- [src/server/api/example_config/profile_for_assistant/config.yaml](src/server/api/example_config/profile_for_assistant/config.yaml)
- [src/server/api/example_config/profile_for_companion/config.yaml](src/server/api/example_config/profile_for_companion/config.yaml)
- [src/server/api/example_config/profile_for_education/config.yaml](src/server/api/example_config/profile_for_education/config.yaml)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)

</details>



## Purpose and Scope

This document provides a comprehensive reference for configuring Memobase through `config.yaml` and environment variables. Configuration controls all aspects of system behavior including LLM integration, embedding providers, memory processing parameters, and buffer management settings.

For deployment-specific setup instructions, see [Docker Deployment](#8.1). For embedding provider-specific configuration details, see [Embedding Service Configuration](#8.4). For database configuration, see [Database Setup and Migrations](#8.3).

---

## Configuration Sources

Memobase loads configuration from two sources in the following priority order:

1. **Environment variables** with `MEMOBASE_` prefix (highest priority) [src/server/api/memobase_server/env.py:144-145]()
2. **`config.yaml`** file in the working directory (fallback) [src/server/api/memobase_server/env.py:176-182]()

### Configuration Loading Mechanism

```mermaid
flowchart TD
    Start["Application Start"] --> CheckYAML{"config.yaml<br/>exists?"}
    CheckYAML -->|Yes| LoadYAML["Load config.yaml<br/>yaml.safe_load()"]
    CheckYAML -->|No| EmptyDict["overwrite_config = {}"]
    LoadYAML --> ProcessEnv["_process_env_vars()<br/>Scan MEMOBASE_* env vars"]
    EmptyDict --> ProcessEnv
    ProcessEnv --> ParseEnv["For each env var:<br/>1. Try JSON parse<br/>2. Type check against field<br/>3. Override config value"]
    ParseEnv --> FilterFields["Filter keys not in<br/>Config dataclass fields"]
    FilterFields --> Instantiate["Config(**filtered_config)"]
    Instantiate --> PostInit["__post_init__()<br/>Validate required fields"]
    PostInit --> GlobalCONFIG["Global CONFIG object<br/>available"]
    
    style Start fill:#f9f9f9
    style GlobalCONFIG fill:#f9f9f9
```

**Sources:** [src/server/api/memobase_server/env.py:174-191]()

The `Config` class implements configuration loading in [src/server/api/memobase_server/env.py:125-172](). Environment variables are processed by scanning for `MEMOBASE_` prefixed variables, attempting JSON parsing first [src/server/api/memobase_server/env.py:149-151](), then falling back to raw string values if the parsed JSON doesn't match the expected type [src/server/api/memobase_server/env.py:164-166]().

### Environment Variable Override Syntax

Any field in the `Config` dataclass can be overridden using environment variables:

```bash
# General pattern
MEMOBASE_<FIELD_NAME>=<value>

# Examples
MEMOBASE_LANGUAGE=zh
MEMOBASE_BEST_LLM_MODEL=gpt-4o-mini
MEMOBASE_MAX_PROFILE_SUBTOPICS=20
MEMOBASE_ENABLE_EVENT_EMBEDDING=false

# Complex types require JSON
MEMOBASE_ADDITIONAL_USER_PROFILES='[{"topic": "hobby", "sub_topics": [{"name": "sports"}]}]'
MEMOBASE_EVENT_TAGS='[{"name": "emotion", "values": ["happy", "sad"]}]'
```

**Sources:** [src/server/api/memobase_server/env.py:126-172]()

---

## Configuration Structure

### Config Dataclass Overview

```mermaid
classDiagram
    class Config {
        <<dataclass>>
        +bool persistent_chat_blobs
        +str use_timezone
        +str system_prompt
        +int buffer_flush_interval
        +int max_chat_blob_buffer_token_size
        +int max_chat_blob_buffer_process_token_size
        +int max_profile_subtopics
        +int max_pre_profile_token_size
        +str llm_tab_separator
        +int cache_user_profiles_ttl
        +str language
        +str llm_style
        +str llm_base_url
        +str llm_api_key
        +dict llm_openai_default_query
        +dict llm_openai_default_header
        +str best_llm_model
        +str thinking_llm_model
        +str summary_llm_model
        +bool enable_event_embedding
        +str embedding_provider
        +str embedding_api_key
        +str embedding_base_url
        +int embedding_dim
        +str embedding_model
        +int embedding_max_token_size
        +list additional_user_profiles
        +list overwrite_user_profiles
        +str event_theme_requirement
        +bool profile_strict_mode
        +bool profile_validate_mode
        +int minimum_chats_token_size_for_event_summary
        +list event_tags
        +str telemetry_deployment_environment
        +load_config() Config
    }
    
    class ProfileConfig {
        <<dataclass>>
        +str language
        +bool profile_strict_mode
        +bool profile_validate_mode
        +list additional_user_profiles
        +list overwrite_user_profiles
        +str event_theme_requirement
        +list event_tags
    }
    
    Config --> ProfileConfig : "per-project overrides"
```

**Sources:** [src/server/api/memobase_server/env.py:74-123](), [src/server/api/memobase_server/env.py:228-245]()

The global `CONFIG` object is instantiated and used throughout the codebase, notably in controllers like `process_blobs` [src/server/api/memobase_server/controllers/modal/chat/__init__.py:42]().

---

## LLM Configuration

### Required Settings

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `llm_api_key` | `str` | **Yes** | API key for LLM provider [src/server/api/memobase_server/env.py:194]() |
| `llm_base_url` | `str` | No | Base URL for LLM API (defaults to OpenAI) [src/server/api/memobase_server/env.py:96]() |
| `llm_style` | `"openai"` \| `"doubao_cache"` | No | LLM provider style (default: `"openai"`) [src/server/api/memobase_server/env.py:95]() |
| `best_llm_model` | `str` | No | Primary model for processing (default: `"gpt-4o-mini"`) [src/server/api/memobase_server/env.py:100]() |
| `thinking_llm_model` | `str` | No | Model for reasoning tasks (default: `"o4-mini"`) [src/server/api/memobase_server/env.py:101]() |
| `summary_llm_model` | `str` | No | Model for summarization [src/server/api/memobase_server/env.py:102]() |
| `language` | `"en"` \| `"zh"` | No | Prompt language (default: `"en"`) [src/server/api/memobase_server/env.py:94]() |

**Sources:** [src/server/api/memobase_server/env.py:93-102]()

### LLM Integration Pattern

The system uses `llm_complete` to route requests based on `llm_style`.

```mermaid
flowchart LR
    subgraph "LLM Provider Selection"
        Config["CONFIG.llm_style"]
        Call["llm_complete()"]
        OpenAI["openai_complete"]
        Doubao["doubao_cache_complete"]
    end
    
    Config -->|"openai"| Call
    Config -->|"doubao_cache"| Call
    Call --> OpenAI
    Call --> Doubao
    
    subgraph "Optional Customization"
        DefaultQuery["llm_openai_default_query"]
        DefaultHeader["llm_openai_default_header"]
    end
    
    OpenAI -.->|"uses"| DefaultQuery
    OpenAI -.->|"uses"| DefaultHeader
```

**Sources:** [src/server/api/memobase_server/env.py:95-99](), [src/server/api/memobase_server/llms/__init__.py]()

---

## Embedding Configuration

### Required Settings

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `enable_event_embedding` | `bool` | No | Enable semantic search for events (default: `true`) [src/server/api/memobase_server/env.py:104]() |
| `embedding_provider` | `"openai"` \| `"jina"` \| `"ollama"` | No | Provider for embeddings [src/server/api/memobase_server/env.py:105]() |
| `embedding_api_key` | `str` | Conditional | API key (required if embedding enabled) [src/server/api/memobase_server/env.py:202-204]() |
| `embedding_base_url` | `str` | No | Base URL for embedding API [src/server/api/memobase_server/env.py:107]() |
| `embedding_model` | `str` | No | Model name [src/server/api/memobase_server/env.py:109]() |
| `embedding_dim` | `int` | No | Embedding dimensions (default: `1536`) [src/server/api/memobase_server/env.py:108]() |

**Sources:** [src/server/api/memobase_server/env.py:104-110]()

### Provider-Specific Behavior

**Jina:**
If `embedding_provider` is set to `"jina"`, the `embedding_base_url` defaults to `https://api.jina.ai/v1` and the model must be `jina-embeddings-v3` [src/server/api/memobase_server/env.py:206-212]().

**LM Studio:**
Configured via `embedding_provider: lmstudio` in `config.yaml` [src/server/api/config.yaml.example:5-11](). Requires setting `embedding_dim` (e.g., 4096) and `embedding_base_url` [src/server/api/config.yaml.example:11]().

---

## Buffer Configuration

The buffer system accumulates incoming blobs before triggering LLM processing.

### Buffer Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `buffer_flush_interval` | `int` | `3600` | Seconds between automatic buffer flushes [src/server/api/memobase_server/env.py:85]() |
| `max_chat_blob_buffer_token_size` | `int` | `1024` | Token threshold to trigger automatic flush [src/server/api/memobase_server/env.py:86]() |
| `max_chat_blob_buffer_process_token_size` | `int` | `16384` | Maximum tokens to process in a single flush [src/server/api/memobase_server/env.py:87]() |

**Sources:** [src/server/api/memobase_server/env.py:85-87]()

### Buffer Processing Flow

```mermaid
sequenceDiagram
    participant API as "FastAPI Endpoint"
    participant Buffer as "BufferZone Table"
    participant Worker as "Background Worker"
    participant Modal as "process_blobs()<br/>modal/chat/__init__.py"
    
    API->>Buffer: "insert_blob_to_buffer()"
    
    Worker->>Buffer: "Get blobs with status=idle"
    Worker->>Modal: "truncate_chat_blobs(blobs,<br/>max_chat_blob_buffer_process_token_size)"
    Modal->>Modal: "process_blobs()"
    Modal-->>Buffer: "Update status: processing → done"
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:23-42]()

---

## Profile Configuration

### Profile Structure Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_profile_subtopics` | `int` | `15` | Max subtopics per topic before reorganization [src/server/api/memobase_server/env.py:88]() |
| `max_pre_profile_token_size` | `int` | `128` | Max tokens per profile content slot [src/server/api/memobase_server/env.py:89]() |
| `profile_strict_mode` | `bool` | `false` | Only allow predefined topics/subtopics [src/server/api/memobase_server/env.py:117]() |
| `profile_validate_mode` | `bool` | `true` | Validate new facts against existing profiles [src/server/api/memobase_server/env.py:118]() |

**Sources:** [src/server/api/memobase_server/env.py:88-118]()

### Profile Processing Pipeline

```mermaid
flowchart TD
    Extract["extract_topics()<br/>extract.py"]
    Merge["merge_or_valid_new_memos()<br/>merge_yolo.py"]
    Organize["organize_profiles()<br/>organize.py"]
    Summary["re_summary()<br/>summary.py"]
    
    Extract --> Merge
    Merge --> Organize
    Organize --> Summary
    Summary --> Done["Final Profile Update"]
    
    subgraph Logic["Configuration Logic"]
        ConfigStrictMode["CONFIG.profile_strict_mode"]
        ConfigMaxSub["CONFIG.max_profile_subtopics"]
        ConfigMaxToken["CONFIG.max_pre_profile_token_size"]
    end
    
    ConfigStrictMode -.-> Extract
    ConfigMaxSub -.-> Organize
    ConfigMaxToken -.-> Summary
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:121-182](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-58](), [src/server/api/memobase_server/controllers/modal/chat/summary.py:12-26]()

---

## Event Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `minimum_chats_token_size_for_event_summary` | `int` | `256` | Min tokens to generate event [src/server/api/memobase_server/env.py:120]() |
| `event_theme_requirement` | `str` | `"Focus on..."` | Constraint on event content [src/server/api/memobase_server/env.py:114-116]() |
| `event_tags` | `list[dict]` | `[]` | Custom event tag definitions [src/server/api/memobase_server/env.py:121]() |

**Sources:** [src/server/api/memobase_server/env.py:114-121]()

---

## Deployment Environment Variables

These variables are primarily used in `docker-compose.yml` and `.env`.

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string [src/server/docker-compose.yml:41]() |
| `REDIS_URL` | Redis connection string [src/server/docker-compose.yml:42]() |
| `ACCESS_TOKEN` | Bearer token for API authentication [src/server/docker-compose.yml:43]() |
| `PROJECT_ID` | Default project identifier [src/server/docker-compose.yml:44]() |
| `USE_CORS` | Enable/Disable CORS middleware [src/server/docker-compose.yml:46]() |

**Sources:** [src/server/docker-compose.yml:37-46](), [src/server/.env.example:1-19]()

---

## Per-Project Configuration Overrides

The `ProfileConfig` class allows per-project configuration overrides stored in the database [src/server/api/memobase_server/env.py:228-245]().

```mermaid
classDiagram
    class Project {
        +str id
        +str profile_config_yaml
    }
    
    class ProfileConfig {
        <<dataclass>>
        +str language
        +bool profile_strict_mode
        +bool profile_validate_mode
        +list additional_user_profiles
        +list overwrite_user_profiles
        +str event_theme_requirement
        +list event_tags
    }
    
    Project --> ProfileConfig : "loaded from DB"
```

**Sources:** [src/server/api/memobase_server/env.py:228-258]()

Projects can override global configuration by storing a YAML string in the database. This is loaded via `get_project_profile_config` [src/server/api/memobase_server/controllers/modal/chat/__init__.py:48]().

---

# Page: Database Setup and Migrations

# Database Setup and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/memobase/core/blob.py](src/client/memobase/core/blob.py)
- [src/server/api/alembic.ini](src/server/api/alembic.ini)
- [src/server/api/build_init_sql.py](src/server/api/build_init_sql.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/migrations/.gitignore](src/server/api/migrations/.gitignore)
- [src/server/api/migrations/README](src/server/api/migrations/README)
- [src/server/api/migrations/env.py](src/server/api/migrations/env.py)
- [src/server/api/migrations/script.py.mako](src/server/api/migrations/script.py.mako)
- [src/server/script/sync-types.sh](src/server/script/sync-types.sh)

</details>



## Purpose and Scope

This page covers the database setup requirements, schema structure, and migration procedures for Memobase. It includes PostgreSQL configuration, pgvector extension installation, SQLAlchemy ORM model definitions, and Alembic migration workflows.

For configuration of embedding services that populate vector fields, see [8.4 Embedding Service Configuration](). For general deployment configuration, see [8.2 Configuration Guide](). For details on data model structures and relationships, see [5.1 Database Models]() and [5.2 User Profiles and Events]().

---

## PostgreSQL and pgvector Requirements

Memobase requires **PostgreSQL** with the **pgvector** extension to support vector similarity search for user events and event gists.

### Why pgvector?

The system stores embedding vectors for semantic search capabilities:
- **UserEvent** table stores embeddings for individual events [src/server/api/memobase_server/models/database.py:516-520]()
- **UserEventGist** table stores embeddings for compressed event summaries [src/server/api/memobase_server/models/database.py:591-595]()

Both tables use the `Vector` column type from pgvector, with dimensions configured in `CONFIG.embedding_dim` [src/server/api/memobase_server/models/database.py:40]().

### Required Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| PostgreSQL | Primary relational database | Connection via `DATABASE_URL` environment variable |
| pgvector extension | Vector storage and similarity search | Must be enabled before table creation |
| Redis | Caching and queue management | Connection via `REDIS_URL` environment variable |

Sources: [src/server/api/memobase_server/models/database.py:40](), [src/server/api/memobase_server/models/database.py:516-595]()

---

## Database Connection Configuration

### Environment Variables

Memobase uses standard environment variables for database connections, loaded via `dotenv` in utility scripts [src/server/api/build_init_sql.py:1-3]().

```bash
# PostgreSQL connection
DATABASE_URL=postgresql://user:password@localhost:5432/memobase

# Redis connection
REDIS_URL=redis://localhost:6379/0
```

The database URL follows the SQLAlchemy connection string format: `postgresql://[user]:[password]@[host]:[port]/[database]`.

### Connection Pooling

Database connections are managed through SQLAlchemy's engine and session management system, referenced via the `connectors.py` module which provides `DB_ENGINE` [src/server/api/build_init_sql.py:10-10]().

Sources: [src/server/api/build_init_sql.py:1-10](), [src/server/api/memobase_server/models/database.py:1-6]()

---

## Database Schema Overview

The following diagram shows the core database tables and their relationships:

**Database Schema and Relationships**

```mermaid
erDiagram
    "Project" ||--o{ "User" : "has many"
    "Project" ||--o{ "ProjectBilling" : "has"
    "Billing" ||--o{ "ProjectBilling" : "linked to"
    
    "User" ||--o{ "GeneralBlob" : "creates"
    "User" ||--o{ "BufferZone" : "has"
    "User" ||--o{ "UserProfile" : "has"
    "User" ||--o{ "UserEvent" : "has"
    "User" ||--o{ "UserEventGist" : "has"
    "User" ||--o{ "UserStatus" : "has"
    
    "GeneralBlob" ||--o{ "BufferZone" : "queued in"
    "UserEvent" ||--o{ "UserEventGist" : "summarized as"
    
    "Project" {
        varchar project_id PK
        varchar project_secret
        text profile_config
        varchar status
        uuid id
        timestamp created_at
        timestamp updated_at
    }
    
    "Billing" {
        uuid id PK
        int usage_left
        timestamp next_refill_at
        timestamp created_at
        timestamp updated_at
    }
    
    "ProjectBilling" {
        varchar project_id PK,FK
        uuid billing_id PK,FK
        timestamp created_at
    }
    
    "User" {
        uuid id PK
        varchar project_id PK,FK
        jsonb additional_fields
        timestamp created_at
        timestamp updated_at
    }
    
    "GeneralBlob" {
        uuid id PK
        varchar project_id PK,FK
        uuid user_id FK
        varchar blob_type
        jsonb blob_data
        jsonb additional_fields
        timestamp created_at
        timestamp updated_at
    }
    
    "BufferZone" {
        uuid id PK
        varchar project_id PK,FK
        uuid user_id FK
        uuid blob_id FK
        varchar blob_type
        int token_size
        varchar status
        timestamp created_at
        timestamp updated_at
    }
    
    "UserProfile" {
        uuid id PK
        varchar project_id PK,FK
        uuid user_id FK
        text content
        jsonb attributes
        timestamp created_at
        timestamp updated_at
    }
    
    "UserEvent" {
        uuid id PK
        varchar project_id PK,FK
        uuid user_id FK
        jsonb event_data
        vector embedding
        timestamp created_at
        timestamp updated_at
    }
```

Sources: [src/server/api/memobase_server/models/database.py:127-629]()

---

## Database Models

### Base Model Structure

All database models inherit from the `Base` dataclass which provides common fields [src/server/api/memobase_server/models/database.py:103-121]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Primary key, auto-generated [src/server/api/memobase_server/models/database.py:107-111]() |
| `created_at` | `TIMESTAMP` | Record creation time, auto-set [src/server/api/memobase_server/models/database.py:112-114]() |
| `updated_at` | `TIMESTAMP` | Last update time, auto-maintained [src/server/api/memobase_server/models/database.py:115-120]() |

**Multi-Tenancy Pattern**: Most tables use composite primary keys with `(id, project_id)` to enable multi-tenant isolation. All user-related operations are scoped by both `project_id` and `user_id`.

Sources: [src/server/api/memobase_server/models/database.py:102-121]()

### Core Tables

#### Project and Billing Tables

**Project** [src/server/api/memobase_server/models/database.py:186-211]()
- Primary table for multi-tenant project management.
- Default root project: `__root__` with secret `__root__` [src/server/api/memobase_server/models/database.py:43-44]().

**Billing and ProjectBilling** [src/server/api/memobase_server/models/database.py:127-183]()
- Track token usage limits per project.
- `usage_left`: remaining tokens for current billing period [src/server/api/memobase_server/models/database.py:132-136]().
- `next_refill_at`: automatic monthly token refresh timestamp [src/server/api/memobase_server/models/database.py:138-140]().

Sources: [src/server/api/memobase_server/models/database.py:126-238]()

#### User and Data Tables

**User** [src/server/api/memobase_server/models/database.py:241-285]()
- Minimal user record with `id`, `project_id`, and optional `additional_fields`.

**GeneralBlob** [src/server/api/memobase_server/models/database.py:288-344]()
- Stores raw user data blobs (chat logs, documents, summaries).
- `blob_type`: enum of `BlobType` [src/client/memobase/core/blob.py:22-28]().
- `blob_data`: JSONB field containing serialized blob content.

**BufferZone** [src/server/api/memobase_server/models/database.py:347-416]()
- Queue system for asynchronous blob processing.
- `status`: enum of `BufferStatus` (idle, processing, done).

Sources: [src/server/api/memobase_server/models/database.py:241-416]()

---

## Initial Database Setup

### Step 1: Initialize Database Schema

On first startup, Memobase automatically:

1. **Creates all tables** from SQLAlchemy models.
2. **Initializes root project** via `Project.initialize_root_project()` [src/server/api/memobase_server/models/database.py:213-224]():
   - Creates project with `project_id="__root__"` and `project_secret="__root__"`.
   - Creates associated billing record with free tier limits [src/server/api/memobase_server/models/database.py:231-232]().

3. **Validates embedding dimensions** via `check_legal_embedding_dim()` [src/server/api/memobase_server/models/database.py:56-100]():
   - Queries `pg_attribute` system catalog for vector column metadata [src/server/api/memobase_server/models/database.py:62-72]().
   - Compares database dimension (`atttypmod`) with `CONFIG.embedding_dim` [src/server/api/memobase_server/models/database.py:85-90]().

**Natural Language to Code: Embedding Validation**

```mermaid
graph TB
    subgraph "Natural Language Concept"
        DIM["Check Embedding Dimension"]
    end
    
    subgraph "Code Entity Space"
        FUNC["check_legal_embedding_dim()"]
        CONFIG["CONFIG.embedding_dim"]
        SQL["pg_attribute.atttypmod"]
    end
    
    DIM --> FUNC
    FUNC --> CONFIG
    FUNC --> SQL
```

Sources: [src/server/api/memobase_server/models/database.py:56-100](), [src/server/api/memobase_server/models/database.py:213-237]()

---

## Running Migrations with Alembic

Memobase uses **Alembic** for database schema migrations.

### Alembic Setup

The migration environment is configured in `src/server/api/migrations/env.py`, which links the Alembic context to the SQLAlchemy registry `REG` [src/server/api/migrations/env.py:7-22]().

1. **Target Metadata**: Alembic uses `REG.metadata` to track schema changes [src/server/api/migrations/env.py:22]().
2. **Online Migrations**: The `run_migrations_online()` function creates an engine from the config file and applies migrations within a transaction [src/server/api/migrations/env.py:54-72]().

### Migration Workflow

**Generate Migration**

```bash
cd src/server/api
# Auto-generate migration from model changes
alembic revision --autogenerate -m "describe changes here"
```

The `--autogenerate` flag compares the current database schema with the SQLAlchemy models in `database.py`.

**Apply Migration**

```bash
# Apply all pending migrations
alembic upgrade head
```

Sources: [src/server/api/migrations/env.py:1-78](), [src/server/api/alembic.ini:1-10]()

---

## Embedding Dimension Validation

### Why Dimension Validation Matters

The `embedding` columns in `UserEvent` and `UserEventGist` tables use pgvector's `Vector` type with a fixed dimension. If the dimension in the database differs from `CONFIG.embedding_dim`, insertion operations will fail.

### Validation Logic

The `check_legal_embedding_dim` function performs a direct system catalog query to ensure the database matches the application configuration [src/server/api/memobase_server/models/database.py:56-100]().

**Code Flow: Startup Dimension Check**

```mermaid
sequenceDiagram
    participant App as "FastAPI Application"
    participant DB as "PostgreSQL"
    App->>DB: "SELECT atttypmod FROM pg_attribute..."
    DB-->>App: "Returns actual_dim"
    Note over App: "Compares actual_dim with CONFIG.embedding_dim"
    alt "Mismatch"
        App->>App: "Raise ValueError"
    else "Match"
        App->>App: "Log Success & Continue"
    end
```

Sources: [src/server/api/memobase_server/models/database.py:56-100]()

---

## SQL Export Utility

For manual setup or inspection, the `build_init_sql.py` script can generate the complete DDL for the core tables [src/server/api/build_init_sql.py:1-27]().

```bash
python src/server/api/build_init_sql.py > init.sql
```

This script iterates through the `User`, `GeneralBlob`, `BufferZone`, and `UserProfile` models and compiles their SQL table definitions and indexes [src/server/api/build_init_sql.py:20-26]().

Sources: [src/server/api/build_init_sql.py:1-27]()

---

# Page: Embedding Service Configuration

# Embedding Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/tutorials/ollama+memobase/config_ollama.yaml.example](assets/tutorials/ollama+memobase/config_ollama.yaml.example)
- [assets/tutorials/ollama+memobase/ollama_memory.py](assets/tutorials/ollama+memobase/ollama_memory.py)
- [assets/tutorials/ollama+memobase/readme.md](assets/tutorials/ollama+memobase/readme.md)
- [setup.py](setup.py)
- [src/server/api/example_config/ollama_embedding/config.yaml](src/server/api/example_config/ollama_embedding/config.yaml)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/__init__.py](src/server/api/memobase_server/llms/embeddings/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py](src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py](src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/utils.py](src/server/api/memobase_server/llms/embeddings/utils.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/readme.md](src/server/readme.md)

</details>



## Purpose and Scope

This document provides detailed configuration instructions for embedding service providers in Memobase deployments. Embedding services generate vector representations of text for semantic search capabilities in event memory. This page focuses on deployment-time configuration of supported embedding providers: OpenAI, Jina AI, Ollama, and LM Studio.

For general deployment configuration, see [Configuration Guide](#8.2). For database setup including pgvector extension, see [Database Setup and Migrations](#8.3). For information about how embeddings are used in event management, see [Event Management](#3.7).

## Embedding System Overview

Memobase uses embeddings primarily for semantic search over user events. The embedding system can be optionally disabled by setting `enable_event_embedding: false` in configuration, which disables event-based semantic retrieval but maintains profile-based memory functionality [src/server/readme.md:32]().

### Architecture

The embedding system uses a factory pattern to abstract different providers behind a unified `get_embedding` interface [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT_TEXTS["texts: list[str]"]
    end

    subgraph "Code Entity Space"
        CONFIG["CONFIG<br/>(src/server/api/memobase_server/env.py)"]
        GET_EMBEDDING["get_embedding()<br/>(src/server/api/memobase_server/llms/embeddings/__init__.py:40)"]
        FACTORIES["FACTORIES dict<br/>(src/server/api/memobase_server/llms/embeddings/__init__.py:16)"]
        
        subgraph "Provider Implementations"
            OPENAI_IMPL["openai_embedding()<br/>(src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7)"]
            JINA_IMPL["jina_embedding()<br/>(src/server/api/memobase_server/llms/embeddings/jina_embedding.py)"]
            OLLAMA_IMPL["ollama_embedding()<br/>(src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)"]
            LMSTUDIO_IMPL["lmstudio_embedding()<br/>(src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py:12)"]
        end
        
        subgraph "Client Utilities"
            OPENAI_CLIENT["get_openai_async_client_instance()<br/>(src/server/api/memobase_server/llms/embeddings/utils.py:11)"]
            JINA_CLIENT["get_jina_async_client_instance()<br/>(src/server/api/memobase_server/llms/embeddings/utils.py:21)"]
            OLLAMA_CLIENT["get_ollama_async_client_instance()<br/>(src/server/api/memobase_server/llms/embeddings/utils.py:39)"]
            LMSTUDIO_CLIENT["get_lmstudio_async_client_instance()<br/>(src/server/api/memobase_server/llms/embeddings/utils.py:30)"]
        end
    end

    INPUT_TEXTS --> GET_EMBEDDING
    CONFIG -->|"embedding_provider"| FACTORIES
    FACTORIES --> OPENAI_IMPL
    FACTORIES --> JINA_IMPL
    FACTORIES --> OLLAMA_IMPL
    FACTORIES --> LMSTUDIO_IMPL

    OPENAI_IMPL --> OPENAI_CLIENT
    JINA_IMPL --> JINA_CLIENT
    OLLAMA_IMPL --> OLLAMA_CLIENT
    LMSTUDIO_IMPL --> LMSTUDIO_CLIENT
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19](), [src/server/api/memobase_server/llms/embeddings/utils.py:1-47](), [src/server/api/memobase_server/llms/embeddings/__init__.py:40-45]()

### Provider Selection and Validation

Memobase validates the embedding service during startup to ensure the configured dimension matches the actual model output and database schema [src/server/api/memobase_server/llms/embeddings/__init__.py:22-38]().

```mermaid
graph TB
    subgraph "Startup Logic"
        START["check_embedding_sanity()<br/>(src/server/api/memobase_server/llms/embeddings/__init__.py:22)"]
        CHECK_ENABLED{"CONFIG.enable_event_embedding?"}
        TEST_CALL["get_embedding('Hello, world!')<br/>(src/server/api/memobase_server/llms/embeddings/__init__.py:26)"]
        DIM_CHECK{"embedding_dim == CONFIG.embedding_dim?"}
    end

    subgraph "Database Sync"
        DB_CHECK["check_legal_embedding_dim()<br/>(src/server/api/memobase_server/models/database.py:56)"]
        PG_QUERY["Query pg_attribute for atttypmod<br/>(src/server/api/memobase_server/models/database.py:62-71)"]
    end

    START --> CHECK_ENABLED
    CHECK_ENABLED -->|"True"| TEST_CALL
    CHECK_ENABLED -->|"False"| EXIT["Skip Sanity Check"]
    TEST_CALL --> DIM_CHECK
    DIM_CHECK -->|"Mismatch"| ERROR["Raise ValueError"]
    DIM_CHECK -->|"Match"| DB_CHECK
    DB_CHECK --> PG_QUERY
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:22-38](), [src/server/api/memobase_server/models/database.py:56-95]()

## Configuration Parameters

All embedding configuration parameters are set in `config.yaml` and can be overridden using environment variables with the `MEMOBASE_` prefix [src/server/readme.md:46]().

### Core Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `enable_event_embedding` | boolean | No | Enable/disable embedding-based event search. Default: `true` [src/server/readme.md:32]() |
| `embedding_provider` | string | Yes* | Provider identifier: `openai`, `jina`, `ollama`, or `lmstudio` [src/server/api/memobase_server/llms/embeddings/__init__.py:16]() |
| `embedding_api_key` | string | Yes* | API key for the embedding provider [src/server/api/memobase_server/llms/embeddings/utils.py:16]() |
| `embedding_base_url` | string | Yes* | Base URL for the embedding service API [src/server/api/memobase_server/llms/embeddings/utils.py:15]() |
| `embedding_model` | string | Yes* | Model identifier for the embedding provider [src/server/api/memobase_server/llms/embeddings/__init__.py:46]() |
| `embedding_dim` | integer | Yes* | Expected embedding dimension (must match model output and DB) [src/server/api/memobase_server/models/database.py:85]() |

*Required only if `enable_event_embedding` is `true`.

## Provider-Specific Configuration

### OpenAI Configuration

OpenAI embeddings use the `AsyncOpenAI` client. It is the default provider if not specified otherwise.

#### Configuration Example
```yaml
embedding_provider: openai
embedding_api_key: sk-...
embedding_base_url: https://api.openai.com/v1/
embedding_model: text-embedding-3-small
embedding_dim: 1536
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-18]()

### Jina AI Configuration

Jina AI provides specialized embedding models. Memobase uses the `AsyncClient` from `httpx` to interact with Jina's API.

#### Configuration Example
```yaml
embedding_provider: jina
embedding_api_key: jina_...
embedding_base_url: https://api.jina.ai/v1/
embedding_model: jina-embeddings-v3
embedding_dim: 1024
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/utils.py:21-28](), [src/server/readme.md:39]()

### Ollama Configuration

Ollama enables local embedding generation. Note that the `embedding_base_url` for Ollama should typically not include the `/v1/` suffix if using the native `/api/embed` endpoint [src/server/api/example_config/ollama_embedding/config.yaml:7]().

#### Configuration Example
```yaml
embedding_provider: ollama
embedding_api_key: ollama  # Often ignored by local Ollama
embedding_base_url: "http://127.0.0.1:11434/"
embedding_model: "qwen3-embedding:4b-q4_K_M"
embedding_dim: 2560
```

**Sources:** [src/server/api/example_config/ollama_embedding/config.yaml:5-9](), [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py:13-34]()

### LM Studio Configuration

LM Studio provides an OpenAI-compatible local server. It uses the `lmstudio_embedding` implementation which targets the `/embeddings` endpoint [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py:12-33]().

#### Configuration Example
```yaml
embedding_provider: lmstudio
embedding_api_key: lm-studio
embedding_base_url: "http://127.0.0.1:1234/v1/"
embedding_model: "nomic-ai/nomic-embed-text-v1.5-GGUF"
embedding_dim: 768
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py:12-33](), [src/server/api/memobase_server/llms/embeddings/utils.py:30-37]()

## Telemetry and Monitoring

The embedding service tracks usage and performance metrics via the `telemetry_manager` [src/server/api/memobase_server/llms/embeddings/__init__.py:13]().

| Metric Name | Type | Description |
|-------------|------|-------------|
| `EMBEDDING_TOKENS` | Counter | Total tokens processed for embeddings [src/server/api/memobase_server/llms/embeddings/__init__.py:55-59]() |
| `EMBEDDING_LATENCY_MS` | Histogram | Latency of embedding API requests [src/server/api/memobase_server/llms/embeddings/__init__.py:60-64]() |

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:40-65]()

## Troubleshooting

### Dimension Mismatch
If the `embedding_dim` in `config.yaml` does not match the dimension returned by the provider, the `check_embedding_sanity` function will raise a `ValueError` [src/server/api/memobase_server/llms/embeddings/__init__.py:33-36](). Furthermore, the `check_legal_embedding_dim` function verifies that the configuration matches the existing PostgreSQL table schema for the `embedding` column [src/server/api/memobase_server/models/database.py:85-90]().

### API Key Validation
During startup, `check_embedding_sanity` performs a test request. If it fails (e.g., due to an invalid API key), it returns a `Promise.reject` with `CODE.SERVICE_UNAVAILABLE` [src/server/api/memobase_server/llms/embeddings/__init__.py:26-30]().

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:22-38](), [src/server/api/memobase_server/models/database.py:56-99]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [src/mcp/.dockerignore](src/mcp/.dockerignore)
- [src/mcp/.env.example](src/mcp/.env.example)
- [src/mcp/.gitattributes](src/mcp/.gitattributes)
- [src/mcp/.gitignore](src/mcp/.gitignore)
- [src/mcp/Dockerfile](src/mcp/Dockerfile)
- [src/mcp/README.md](src/mcp/README.md)
- [src/mcp/pyproject.toml](src/mcp/pyproject.toml)
- [src/mcp/src/main.py](src/mcp/src/main.py)
- [src/mcp/src/utils.py](src/mcp/src/utils.py)
- [src/mcp/uv.lock](src/mcp/uv.lock)
- [src/server/api/DEVELOPMENT.md](src/server/api/DEVELOPMENT.md)
- [src/server/api/readme.md](src/server/api/readme.md)

</details>



This guide provides technical information for developers who want to contribute to, extend, or deeply understand the Memobase codebase. It covers development environment setup, testing infrastructure, code organization, and key architectural patterns.

For deployment and configuration of Memobase in production environments, see [Deployment](#8). For API usage and integration patterns, see [Client SDKs](#4).

---

## Development Environment Overview

Memobase is structured as a monorepo containing the server API, client SDKs, and documentation. Development requires Python 3.11+, PostgreSQL with pgvector extension, and Redis for async task processing.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Machine"
        Code["Source Code<br/>src/server/api"]
        Venv["Python venv<br/>.venv"]
        TestDB["Test PostgreSQL<br/>memobase_test"]
        TestRedis["Test Redis<br/>localhost:6379"]
    end
    
    subgraph "Development Tools"
        Pytest["pytest<br/>test runner"]
        Alembic["alembic<br/>migrations"]
        Uvicorn["uvicorn<br/>--reload"]
        Docker["docker compose<br/>infra services"]
    end
    
    subgraph "External Dependencies"
        LLMDev["LLM Services<br/>OpenAI/Doubao"]
        EmbedDev["Embedding Services<br/>OpenAI/Jina/Ollama"]
    end
    
    Code --> Venv
    Venv --> Uvicorn
    Venv --> Pytest
    Venv --> Alembic
    
    Docker --> TestDB
    Docker --> TestRedis
    
    Pytest --> TestDB
    Pytest --> TestRedis
    
    Uvicorn --> TestDB
    Uvicorn --> TestRedis
    Uvicorn --> LLMDev
    Uvicorn --> EmbedDev
```

**Sources**: [CONTRIBUTING.md:15-42](), [src/server/api/readme.md:1-117]()

---

## Code Organization

The codebase follows a layered architecture with clear separation between API routes, business logic controllers, data models, and external integrations.

### Directory Structure and Key Modules

```mermaid
graph TB
    subgraph "src/server/api"
        API["api.py<br/>FastAPI app + routes"]
        Env["env.py<br/>CONFIG, ENCODER, LOG"]
        Connectors["connectors.py<br/>DB & Redis Connections"]
    end
    
    subgraph "Controllers Layer"
        UserCtrl["controllers/user/<br/>User Management"]
        BlobCtrl["controllers/blob/<br/>Blob Data Handling"]
        BufferCtrl["controllers/buffer/<br/>Buffer Operations"]
        ProfileCtrl["controllers/profile/<br/>Profile Management"]
    end
    
    subgraph "Modal Processing"
        ModalProc["controllers/modal/<br/>Chat/Summary Processing<br/>Extraction & Merging"]
    end
    
    subgraph "Models"
        DBModels["models/database.py<br/>SQLAlchemy Models"]
        BlobModels["models/blob.py<br/>Blob Definitions"]
        RespModels["models/response.py<br/>API Structures"]
        UtilModels["models/utils.py<br/>Promise Pattern"]
    end
    
    subgraph "Integrations"
        LLM["llms/<br/>OpenAI Integration"]
        Prompts["prompts/<br/>Templates & Logic"]
    end
    
    API --> UserCtrl
    API --> BlobCtrl
    API --> BufferCtrl
    
    UserCtrl --> DBModels
    BlobCtrl --> DBModels
    BufferCtrl --> ModalProc
    
    ModalProc --> LLM
    ModalProc --> Prompts
    ModalProc --> ProfileCtrl
```

**Sources**: [src/server/api/readme.md:5-84](), [src/server/api/DEVELOPMENT.md:28-51]()

---

## Development Workflow

### Local Development Setup

For details, see [Development Setup](#9.1).

| Step | Command | Purpose |
|------|---------|---------|
| 1. Clone repository | `git clone https://github.com/memodb-io/memobase.git` | Get source code |
| 2. Enter API directory | `cd src/server/api` | Navigate to server code |
| 3. Create virtual environment | `python3 -m venv .venv` | Isolate Python dependencies |
| 4. Install dependencies | `pip3 install -r requirements.txt` | Install packages |
| 5. Start infrastructure | `docker compose up -d` | Launch PostgreSQL + Redis |
| 6. Start development server | `uvicorn api:app --reload` | Launch with hot-reload |

**Sources**: [CONTRIBUTING.md:24-42](), [src/server/api/DEVELOPMENT.md:155-164]()

---

## Testing Infrastructure

Memobase uses `pytest` with fixtures for database isolation and LLM mocking. For details, see [Testing](#9.2).

### Key Test Patterns

- **Database Isolation**: Uses fixtures to ensure clean database state per test.
- **LLM Mocking**: Mocks `llm_complete` calls to ensure deterministic results and avoid costs.
- **Promise Assertion**: All controller functions return `Promise[T]`. Tests verify success with `.ok()` and extract data with `.data()`.

**Sources**: [src/server/api/readme.md:103-115](), [CONTRIBUTING.md:59-61]()

---

## Core Development Patterns

For details, see [Architecture Decisions and Design Patterns](#9.3).

### Promise Pattern for Error Handling

Memobase implements a custom `Promise[T]` pattern for consistent error handling. This pattern replaces standard exception-based flows with explicit success/failure states.

```mermaid
graph LR
    subgraph "Promise[T] States"
        Resolve["Promise.resolve(data)<br/>CODE.OK"]
        Reject["Promise.reject(code, msg)<br/>Error State"]
    end
    
    Call["Controller Function"] --> Resolve
    Call --> Reject
```

**Sources**: [src/server/api/readme.md:110-115](), [src/server/api/DEVELOPMENT.md:38-38]()

### Buffer-First Design

Data is not processed immediately upon insertion. It is first stored in a `BufferZone` and processed in batches to optimize LLM token usage and context coherence.

**Sources**: [src/server/api/readme.md:68-73](), [src/server/api/DEVELOPMENT.md:115-121]()

---

## MCP Integration

Memobase provides a Model Context Protocol (MCP) server implementation, allowing AI agents (like Cursor or Claude Desktop) to use Memobase as a persistent memory layer.

```mermaid
graph LR
    Agent["AI Agent<br/>(Cursor/Claude)"] -- "MCP Protocol" --> MCPServer["MCP Server<br/>src/mcp/src/main.py"]
    MCPServer -- "AsyncMemoBaseClient" --> API["Memobase API"]
```

**Sources**: [src/mcp/README.md:1-58](), [src/mcp/src/utils.py:1-11]()

---

## Contributing

Guidelines for contributing to the project, including branch naming, commit message styles (Conventional Commits), and the PR review process. For details, see [Contributing](#9.4).

### PR Checklist
1. All tests pass.
2. Code follows the `async/await` pattern for DB operations.
3. Documentation is updated.
4. Proper typing with Pydantic models.

**Sources**: [CONTRIBUTING.md:45-87](), [src/server/api/readme.md:102-109]()

---

## Roadmap & Changelog

- **Changelog**: Tracks version history from `0.0.29` to `0.0.40`, highlighting features like YOLO profile merge and multi-language support. [Changelog.md:1-168]()
- **Roadmap**: Future plans include Multi-Profile Schemas, Social Graphs, and Profile Slot data types. [ROADMAP.md:1-12]()

**Sources**: [Changelog.md:1-168](), [ROADMAP.md:1-12]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/.env.example](src/server/.env.example)
- [src/server/api/DEVELOPMENT.md](src/server/api/DEVELOPMENT.md)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/readme.md](src/server/api/readme.md)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)

</details>



This page provides instructions for setting up a local development environment for the Memobase codebase. This includes server-side development with hot-reloading, local infrastructure services via Docker, and verification through the test suite.

## Prerequisites

The following tools are required for Memobase development:

| Tool | Minimum Version | Purpose | Code Reference |
|------|----------------|---------|----------------|
| Python | 3.11 | Server runtime | [src/server/api/tests/test_controller.py:1-9]() |
| Docker | Latest | Local PostgreSQL and Redis services | [src/server/docker-compose.yml:1-37]() |
| uv | Latest | Python dependency management | [src/server/api/readme.md:92]() |
| PostgreSQL | 17 | Database with pgvector extension | [src/server/docker-compose.yml:4]() |
| Redis | 7.4 | Cache and buffer queue | [src/server/docker-compose.yml:23]() |

Sources: [src/server/docker-compose.yml:1-37](), [src/server/api/readme.md:85-92]()

## Infrastructure Setup

Memobase requires a vector-enabled PostgreSQL database and a Redis instance. These are managed via Docker Compose.

### 1. Configure Environment Variables
Copy the example environment file and adjust values as needed. These variables control container configuration and internal networking.

```bash
cd src/server
cp .env.example .env
```

Key variables in `.env`:
- `DATABASE_EXPORT_PORT`: Local port for PostgreSQL (default `15432`) [src/server/.env.example:8]()
- `REDIS_EXPORT_PORT`: Local port for Redis (default `16379`) [src/server/.env.example:9]()
- `API_EXPORT_PORT`: Local port for the FastAPI server (default `8019`) [src/server/.env.example:10]()

Sources: [src/server/.env.example:1-19]()

### 2. Start Services
Launch the infrastructure containers:

```bash
docker-compose up -d
```

**Service Architecture Diagram:**

```mermaid
graph TD
    subgraph "Docker Infrastructure"
        DB["memobase-server-db<br/>(pgvector/pgvector:pg17)"]
        REDIS["memobase-server-redis<br/>(redis:7.4)"]
    end

    subgraph "Local Development"
        API["FastAPI App<br/>(uv run fastapi dev)"]
        TESTS["Pytest Suite<br/>(tests/test_controller.py)"]
    end

    API -- "postgresql://{USER}:{PASS}@localhost:15432" --> DB
    API -- "redis://:password@localhost:16379/0" --> REDIS
    TESTS --> API
    
    DB --- VOL1["${DATABASE_LOCATION}:/var/lib/postgresql/data"]
    REDIS --- VOL2["${REDIS_LOCATION}:/data"]
```

Sources: [src/server/docker-compose.yml:1-55](), [src/server/.env.example:1-13]()

## Server Development Setup

### 1. Install Dependencies
Navigate to the API directory and use `uv` to sync the environment.

```bash
cd src/server/api
uv sync
```

Sources: [src/server/api/readme.md:92]()

### 2. Configure Memobase
Create a `config.yaml` from the example. This file contains LLM keys and embedding provider settings.

```bash
cp config.yaml.example config.yaml
```

**Configuration Options:**
- `llm_api_key`: Your OpenAI or compatible provider key [src/server/api/config.yaml.example:1]()
- `embedding_provider`: Set to `lmstudio` or `openai` [src/server/api/config.yaml.example:5]()
- `embedding_base_url`: Use `http://host.docker.internal:1234/v1` if accessing local providers from within Docker [src/server/api/config.yaml.example:9]()

Sources: [src/server/api/config.yaml.example:1-13]()

### 3. Run with Hot-Reload
Start the FastAPI server in development mode. This enables automatic reloading when code changes are detected.

```bash
# From src/server/api
uv run fastapi dev --port 8019
```

The server will be accessible at `http://localhost:8019`. You can view interactive Swagger documentation at `http://localhost:8019/docs` if `API_HOSTS` is configured correctly in `.env` [src/server/.env.example:11-13]().

Sources: [src/server/api/readme.md:7-15](), [src/server/.env.example:10-13]()

## Verification and Testing

To ensure the environment is correctly configured, run the controller and modal tests.

### 1. Run Test Suite
```bash
# From src/server/api
uv run pytest
```

### 2. Implementation Details of Tests
Tests use the `db_env` fixture to manage database state and `mock_event_get_embedding` to simulate vector generation without calling external APIs.

**Natural Language to Code Entity Space: Testing Flow**

```mermaid
sequenceDiagram
    participant T as "pytest (test_user_curd)"
    participant C as "controllers.user"
    participant DB as "SQLAlchemy (User Model)"
    participant R as "Response (Promise Pattern)"

    T->>C: create_user(UserData, project_id)
    Note over C: [controllers/user.py:9-16]
    C->>DB: User(additional_fields=data.data)
    DB-->>C: db_user.id
    C->>R: Promise.resolve(IdData)
    R-->>T: p.ok() == True
```

Sources: [src/server/api/tests/test_controller.py:26-48](), [src/server/api/memobase_server/controllers/user.py:9-16]()

## Development Workflow Details

### Data Flow for Blob Insertion
When developing new blob types or processing logic, follow the flow from the API layer to the database:

1.  **API Route**: `POST /api/v1/blobs/insert/{user_id}` handles the incoming `BlobData`.
2.  **Controller**: `controllers.blob.insert_blob` processes the request [src/server/api/tests/test_controller.py:88-97]().
3.  **Model**: Data is persisted into the `GeneralBlob` table [src/server/api/memobase_server/controllers/user.py:66-84]().
4.  **Buffer**: If applicable, the blob enters the `BufferZone` for async profile extraction [src/server/api/readme.md:22]().

### Common Development Tasks

| Task | File/Directory to Modify | Reference |
|------|-------------------------|-----------|
| Add new API endpoint | `api.py` | [src/server/api/readme.md:7-15]() |
| Modify User logic | `controllers/user.py` | [src/server/api/memobase_server/controllers/user.py:1-85]() |
| Change DB Schema | `models/database.py` | [src/server/api/readme.md:17-30]() |
| Update LLM Prompts | `prompts/` | [src/server/api/readme.md:60-65]() |

Sources: [src/server/api/readme.md:5-65](), [src/server/api/memobase_server/controllers/user.py:1-85]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/controllers/modal/__init__.py](src/server/api/memobase_server/controllers/modal/__init__.py)
- [src/server/api/memobase_server/controllers/modal/summary/__init__.py](src/server/api/memobase_server/controllers/modal/summary/__init__.py)
- [src/server/api/memobase_server/models/blob.py](src/server/api/memobase_server/models/blob.py)
- [src/server/api/memobase_server/utils.py](src/server/api/memobase_server/utils.py)
- [src/server/api/tests/conftest.py](src/server/api/tests/conftest.py)
- [src/server/api/tests/test_chat_modal.py](src/server/api/tests/test_chat_modal.py)
- [src/server/api/tests/test_db.py](src/server/api/tests/test_db.py)
- [src/server/api/tests/test_summary_modal.py](src/server/api/tests/test_summary_modal.py)

</details>



This page documents the testing infrastructure and methodologies for the Memobase server. It covers test organization, fixtures, mocking strategies for external services, and execution procedures.

## Test Organization

Memobase uses `pytest` as its testing framework with an asynchronous test architecture. The test suite is organized into specialized modules covering database models, controller logic, and complex LLM processing pipelines.

| Test Module | Purpose | Scope |
|-------------|---------|-------|
| `test_db.py` | ORM and Schema validation | SQLAlchemy models (`User`, `GeneralBlob`) |
| `test_chat_modal.py` | Chat processing pipeline | `ChatBlob` to `UserProfile` and `UserEvent` flow |
| `test_summary_modal.py` | Summary processing pipeline | `SummaryBlob` extraction and merging |
| `conftest.py` | Shared infrastructure | Fixtures, configuration overrides, and environment setup |

```mermaid
graph TB
    subgraph "Test Suite [tests/]"
        T_DB["test_db.py<br/>(Model Validation)"]
        T_CHAT["test_chat_modal.py<br/>(Chat Pipeline)"]
        T_SUMM["test_summary_modal.py<br/>(Summary Pipeline)"]
        CONF["conftest.py<br/>(Fixtures)"]
    end
    
    subgraph "Code Entities [memobase_server/]"
        MODELS["models.database<br/>(User, GeneralBlob)"]
        CTRL_BLOB["controllers.blob<br/>(insert_blob)"]
        CTRL_BUFF["controllers.buffer<br/>(flush_buffer)"]
        MODAL_CHAT["controllers.modal.chat<br/>(process_blobs)"]
        MODAL_SUMM["controllers.modal.summary<br/>(process_blobs)"]
    end

    T_DB --> MODELS
    T_CHAT --> CTRL_BLOB
    T_CHAT --> CTRL_BUFF
    T_CHAT --> MODAL_CHAT
    T_SUMM --> MODAL_SUMM
    CONF --> T_DB
    CONF --> T_CHAT
    CONF --> T_SUMM
```

**Sources:** [src/server/api/tests/test_db.py:1-52](), [src/server/api/tests/test_chat_modal.py:1-372](), [src/server/api/tests/test_summary_modal.py:1-218]()

## Test Environment Setup

### Configuration Overrides
The `conftest.py` file modifies global `CONFIG` settings to ensure a deterministic and test-friendly environment. Key overrides include:
- `profile_strict_mode = False`: Relaxes validation for easier fixture creation [src/server/api/tests/conftest.py:8]().
- `enable_event_embedding = True`: Ensures vector generation logic is exercised [src/server/api/tests/conftest.py:14]().
- `persistent_chat_blobs = True`: Keeps blobs in DB after processing for verification [src/server/api/tests/conftest.py:15]().

### Database Environment Fixture
The `db_env` fixture provides an isolated environment by checking service availability via a FastAPI `TestClient` healthcheck before proceeding [src/server/api/tests/conftest.py:27-36]().

```mermaid
graph LR
    subgraph "Setup Flow"
        START["pytest"]
        CONF["conftest.py"]
        APP["api.app"]
        HEALTH["GET /healthcheck"]
    end

    subgraph "Services"
        DB["PostgreSQL<br/>(pgvector)"]
        REDIS["Redis<br/>(Buffer)"]
    end

    START --> CONF
    CONF --> APP
    APP --> HEALTH
    HEALTH -- "errno: 0" --> DB
    HEALTH -- "errno: 0" --> REDIS
```

**Sources:** [src/server/api/tests/conftest.py:1-36]()

## Mocking External Dependencies

### LLM Mocking
External LLM calls are mocked using `unittest.mock.patch` to return structured strings that simulate extraction and merging results.

| Mock Fixture | Target Controller Path | Simulated Output |
|--------------|------------------------|------------------|
| `mock_extract_llm_complete` | `controllers.modal.chat.extract.llm_complete` | Structured facts (e.g., `- topic::sub::content`) [src/server/api/tests/test_chat_modal.py:58-67]() |
| `mock_merge_llm_complete` | `controllers.modal.chat.merge_yolo.llm_complete` | Merge commands (e.g., `1. UPDATE::...`) [src/server/api/tests/test_chat_modal.py:71-80]() |
| `mock_event_tag_llm_complete` | `controllers.modal.chat.event_summary.llm_complete` | Event tags (e.g., `- emotion::happy`) [src/server/api/tests/test_chat_modal.py:97-107]() |

### Embedding Mocking
The `mock_event_get_embedding` fixture simulates vector generation by returning a constant `numpy` array of the configured dimension [src/server/api/tests/test_chat_modal.py:125-136]().

**Sources:** [src/server/api/tests/test_chat_modal.py:57-136](), [src/server/api/tests/test_summary_modal.py:57-136]()

## Pipeline Testing

### Chat Modal Pipeline
The `test_chat_buffer_modal` function exercises the full flow from message insertion to profile persistence.

1. **User Creation**: Uses `controllers.user.create_user` [src/server/api/tests/test_chat_modal.py:147]().
2. **Blob Insertion**: Inserts `ChatBlob` objects into the persistent store and the buffer [src/server/api/tests/test_chat_modal.py:179-198]().
3. **Buffer Flushing**: Calls `controllers.buffer.flush_buffer`, which triggers the modal processing logic [src/server/api/tests/test_chat_modal.py:205]().
4. **Verification**: Asserts that `controllers.profile.get_user_profiles` returns the expected number of extracted facts [src/server/api/tests/test_chat_modal.py:207-209]().

### Summary Modal Pipeline
Similar to chat, `test_summary_buffer_modal` validates that raw summaries are correctly processed into structured profiles [src/server/api/tests/test_summary_modal.py:139-218](). It specifically tests the `controllers.modal.summary.process_blobs` function [src/server/api/controllers/modal/summary/__init__.py:23-48]().

```mermaid
sequenceDiagram
    participant T as Test (test_summary_buffer_modal)
    participant B as controllers.buffer
    participant S as controllers.modal.summary
    participant P as controllers.profile
    participant E as controllers.event

    T->>B: flush_buffer(user_id, summary_type)
    B->>S: process_blobs(blobs)
    par Profile Extraction
        S->>S: process_profile_res()
    and Event Tagging
        S->>S: process_event_res()
    end
    S->>E: handle_session_event()
    S->>P: handle_user_profile_db()
    S-->>T: ChatModalResponse(event_id, add_profiles, ...)
```

**Sources:** [src/server/api/tests/test_chat_modal.py:139-235](), [src/server/api/tests/test_summary_modal.py:139-218](), [src/server/api/controllers/modal/summary/__init__.py:23-84]()

## Database Model Testing

Tests in `test_db.py` verify the integrity of the SQLAlchemy ORM and the underlying schema.

- **Table Presence**: Uses `sqlalchemy.inspection.inspect` to confirm that `users` and `general_blobs` tables exist [src/server/api/tests/test_db.py:11-14]().
- **CRUD Operations**: Validates that the `User` model correctly handles `additional_fields` and automatic timestamps (`created_at`, `updated_at`) [src/server/api/tests/test_db.py:17-36]().
- **Constraint Validation**: Ensures that `GeneralBlob` raises `AssertionError` if an invalid `blob_type` is provided [src/server/api/tests/test_db.py:39-46]().

**Sources:** [src/server/api/tests/test_db.py:1-52](), [src/server/api/memobase_server/models/database.py]()

## Running Tests

Tests are executed using `pytest`. Ensure the server environment is configured with access to a test database and Redis instance.

```bash
# Run all tests
pytest src/server/api/tests

# Run a specific test with logging
pytest src/server/api/tests/test_chat_modal.py -s
```

**Sources:** [src/server/api/tests/conftest.py:27-36]()

---

# Page: Architecture Decisions and Design Patterns

# Architecture Decisions and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/openai_memory.py](assets/openai_memory.py)
- [docs/site/images/openai_client.png](docs/site/images/openai_client.png)
- [docs/site/practices/openai.mdx](docs/site/practices/openai.mdx)
- [src/client/memobase/patch/__init__.py](src/client/memobase/patch/__init__.py)
- [src/client/memobase/patch/openai.py](src/client/memobase/patch/openai.py)
- [src/client/memobase/utils.py](src/client/memobase/utils.py)
- [src/mcp/.dockerignore](src/mcp/.dockerignore)
- [src/mcp/.env.example](src/mcp/.env.example)
- [src/mcp/.gitattributes](src/mcp/.gitattributes)
- [src/mcp/.gitignore](src/mcp/.gitignore)
- [src/mcp/Dockerfile](src/mcp/Dockerfile)
- [src/mcp/README.md](src/mcp/README.md)
- [src/mcp/pyproject.toml](src/mcp/pyproject.toml)
- [src/mcp/src/main.py](src/mcp/src/main.py)
- [src/mcp/src/utils.py](src/mcp/src/utils.py)
- [src/mcp/uv.lock](src/mcp/uv.lock)
- [src/server/api/memobase_server/api_layer/docs/__init__.py](src/server/api/memobase_server/api_layer/docs/__init__.py)
- [src/server/api/memobase_server/api_layer/docs/basic_docs.py](src/server/api/memobase_server/api_layer/docs/basic_docs.py)
- [src/server/api/memobase_server/connectors.py](src/server/api/memobase_server/connectors.py)
- [src/server/api/memobase_server/controllers/buffer.py](src/server/api/memobase_server/controllers/buffer.py)
- [src/server/api/memobase_server/controllers/buffer_background.py](src/server/api/memobase_server/controllers/buffer_background.py)
- [src/server/api/memobase_server/controllers/modal/roleplay/predict_new_topics.py](src/server/api/memobase_server/controllers/modal/roleplay/predict_new_topics.py)
- [src/server/api/memobase_server/llms/__init__.py](src/server/api/memobase_server/llms/__init__.py)
- [src/server/api/memobase_server/llms/doubao_cache_llm.py](src/server/api/memobase_server/llms/doubao_cache_llm.py)
- [src/server/api/memobase_server/models/utils.py](src/server/api/memobase_server/models/utils.py)

</details>



This document explains the key architectural decisions made in Memobase and the design patterns employed throughout the codebase. It covers the rationale behind major design choices, performance optimizations, and trade-offs that shape the system's behavior.

---

## 1. Cold-Path Processing with Buffer Zone

### Design Decision
Memobase avoids "hot-path" memory updates where each interaction immediately triggers LLM processing. Instead, it uses a **buffer zone pattern** where user data (blobs) accumulate before being processed in batches.

**Diagram: Data Flow from Blob to Profile via Buffer**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MSG["User: 'I love sushi'<br/>Assistant: 'Noted!'"]
    end

    subgraph "Code Entity Space (Server)"
        CB["ChatBlob"]
        GB["GeneralBlob Table"]
        BZ["BufferZone Table<br/>status='idle'"]
        
        subgraph "Processing Trigger"
            DET["detect_buffer_full_or_not"]
            FLU["flush_buffer_by_ids"]
        end
        
        WORKER["flush_buffer_by_ids_in_background"]
        PROC["BLOBS_PROCESS['chat']"]
    end

    MSG -->|"Client.insert()"| CB
    CB --> GB
    GB --> BZ
    BZ --> DET
    DET -->|"Threshold Exceeded"| FLU
    FLU --> WORKER
    WORKER --> PROC
```

### Rationale
*   **Cost Efficiency**: Batching multiple chat turns together amortizes the LLM processing cost.
*   **Performance**: Insertions are fast because they only write to the `BufferZone` and `GeneralBlob` tables without waiting for LLM completion.
*   **Token Utilization**: Maximizes context efficiency by processing up to `CONFIG.max_chat_blob_buffer_token_size` in one go.

### Implementation
The buffer logic is centralized in `src/server/api/memobase_server/controllers/buffer.py`. When a blob is inserted, `insert_blob_to_buffer` creates an entry with `BufferStatus.idle` [src/server/api/memobase_server/controllers/buffer.py:33-47](). The function `detect_buffer_full_or_not` checks if the cumulative `token_size` exceeds the configured limit [src/server/api/memobase_server/controllers/buffer.py:66-94]().

Sources: [src/server/api/memobase_server/controllers/buffer.py:33-47](), [src/server/api/memobase_server/controllers/buffer.py:66-94](), [src/server/api/memobase_server/controllers/buffer_background.py:40-72]()

---

## 2. Promise Pattern for Error Handling

### Design Decision
Memobase uses a custom `Promise` class to wrap return values from internal controllers and LLM calls. This pattern ensures consistent error propagation without relying solely on exceptions for flow control.

### Implementation
The `Promise` class [src/server/api/memobase_server/models/utils.py:17-62]() provides:
*   `Promise.resolve(data)`: Success state.
*   `Promise.reject(errcode, errmsg)`: Error state with a specific `CODE`.
*   `ok()`: Boolean check for success [src/server/api/memobase_server/models/utils.py:32-33]().

### Rationale
This allows the server to return structured error responses (using `CODE` enums) all the way from the LLM driver to the FastAPI response model.

Sources: [src/server/api/memobase_server/models/utils.py:17-62](), [src/server/api/memobase_server/llms/__init__.py:46-46]()

---

## 3. LLM Driver Factory Pattern

### Design Decision
The system uses a factory pattern to abstract different LLM providers (OpenAI, Doubao, etc.), allowing the core logic to remain provider-agnostic.

**Diagram: LLM Abstraction Layer**
```mermaid
graph LR
    subgraph "Core Logic"
        PC["predict_new_topics"]
        MC["merge_profile"]
    end

    subgraph "Abstraction Layer"
        LLM_C["llm_complete"]
        FACT["FACTORIES Dictionary"]
    end

    subgraph "Drivers"
        OAI["openai_complete"]
        DB["doubao_cache_complete"]
    end

    PC --> LLM_C
    MC --> LLM_C
    LLM_C --> FACT
    FACT -->|"CONFIG.llm_style"| OAI
    FACT -->|"CONFIG.llm_style"| DB
```

### Implementation
In `src/server/api/memobase_server/llms/__init__.py`, the `FACTORIES` dictionary maps configuration strings to specific implementation functions [src/server/api/memobase_server/llms/__init__.py:15-16](). The `llm_complete` function acts as the single entry point, handling:
1.  Model selection [src/server/api/memobase_server/llms/__init__.py:30-30]().
2.  Telemetry recording (latency, tokens) [src/server/api/memobase_server/llms/__init__.py:60-79]().
3.  Asynchronous billing updates [src/server/api/memobase_server/llms/__init__.py:58-58]().

Sources: [src/server/api/memobase_server/llms/__init__.py:15-36](), [src/server/api/memobase_server/llms/__init__.py:58-79]()

---

## 4. OpenAI SDK Patch Pattern

### Design Decision
To lower the barrier for integration, Memobase provides a "monkey-patch" for the official OpenAI Python SDK. This allows developers to add long-term memory to existing applications by changing only two lines of code.

### Implementation
The `openai_memory` function wraps the `client.chat.completions.create` method [src/client/memobase/patch/openai.py:19-42]().

**Workflow of the Patched Client:**
1.  **Context Injection**: Before calling OpenAI, it fetches the user's memory context using `mb_client.get_user(user_id).context()` and injects it into the system prompt [src/client/memobase/patch/openai.py:89-99]().
2.  **Interception**: It captures the resulting assistant response.
3.  **Background Sync**: It starts a new thread to `insert` the exchange into Memobase without blocking the primary chat response [src/client/memobase/patch/openai.py:160-160]().

Sources: [src/client/memobase/patch/openai.py:19-42](), [src/client/memobase/patch/openai.py:102-179](), [assets/openai_memory.py:12-17]()

---

## 5. Model Context Protocol (MCP) Integration

### Design Decision
Memobase implements an MCP server to allow AI Agents (like Cursor or Claude Desktop) to use Memobase as a standardized tool.

### Implementation
The MCP server [src/mcp/src/main.py]() exposes three primary tools:
*   `save_memory`: Converts agent observations into Memobase blobs.
*   `get_user_profiles`: Retrieves the structured profile.
*   `search_memories`: Performs semantic search over events.

It supports both `sse` (HTTP-based) and `stdio` transports for maximum compatibility with different agent hosts [src/mcp/.env.example:1-2]().

Sources: [src/mcp/README.md:27-32](), [src/mcp/.env.example:1-14]()

---

## 6. Async Background Worker with Redis Locking

### Design Decision
To prevent race conditions when multiple blobs for the same user are flushed simultaneously, Memobase uses a Redis-based distributed locking mechanism in its background worker.

### Implementation
The background worker in `src/server/api/memobase_server/controllers/buffer_background.py` follows this sequence:
1.  **Marking**: Moves buffer IDs from `idle` to `processing` in the database [src/server/api/memobase_server/controllers/buffer_background.py:48-72]().
2.  **Queuing**: Pushes the IDs to a Redis list [src/server/api/memobase_server/controllers/buffer_background.py:75-82]().
3.  **Locking**: Uses a Redis key with a UUID value and TTL to ensure only one worker processes a specific user's buffer at a time [src/server/api/memobase_server/controllers/buffer_background.py:111-132]().
4.  **Renewal**: Periodically renews the lock if processing takes a long time [src/server/api/memobase_server/controllers/buffer_background.py:170-171]().

Sources: [src/server/api/memobase_server/controllers/buffer_background.py:111-132](), [src/server/api/memobase_server/controllers/buffer_background.py:151-171]()

---

## 7. Database Connection Management

### Design Decision
Memobase utilizes SQLAlchemy's `QueuePool` with aggressive recycling and pre-pinging to handle the high concurrency requirements of background LLM processing.

### Configuration
The `DB_ENGINE` is configured with:
*   `pool_size=75`: High base capacity [src/server/api/memobase_server/connectors.py:28-28]().
*   `max_overflow=50`: Large buffer for spikes [src/server/api/memobase_server/connectors.py:29-29]().
*   `pool_pre_ping=True`: Ensures connections are alive before use [src/server/api/memobase_server/connectors.py:31-31]().

The system also includes a `log_pool_status` utility that triggers warnings if pool utilization exceeds 80% [src/server/api/memobase_server/connectors.py:123-134]().

Sources: [src/server/api/memobase_server/connectors.py:26-35](), [src/server/api/memobase_server/connectors.py:123-134]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [src/server/api/.gitignore](src/server/api/.gitignore)

</details>



This page provides comprehensive guidelines for contributing to the Memobase project, including development setup, coding standards, pull request processes, and release management. Memobase is a user memory system for LLM applications that processes various data "blobs" into structured profiles and events.

## Development Environment Setup

Contributing to Memobase requires setting up both server and client development environments. The project follows a modular architecture with separate components for the API server, client SDKs, and documentation.

### Core Requirements

The development environment requires specific tools and versions:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | >= 3.11 | Server API development |
| Docker | Latest | Database and service containers |
| Git | Latest | Version control and collaboration |
| Node.js | >= 16 | Documentation and TypeScript SDK |

### Server Development Setup

The server development environment centers around the FastAPI application.

**Prerequisites**: Python >= 3.11, Docker, Git [CONTRIBUTING.md:19-22]()

**Setup Steps**:

1. Fork the repository at `https://github.com/memodb-io/memobase` [CONTRIBUTING.md:25]()
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/memobase.git
   cd memobase
   ``` [CONTRIBUTING.md:26-30]()

3. Set up Python virtual environment:
   ```bash
   cd src/server/api
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip3 install -r requirements.txt
   ``` [CONTRIBUTING.md:32-38]()

4. Start development dependencies (PostgreSQL, Redis) via Docker Compose.
5. Configure `config.yaml` with development settings. Note that `config*.yaml` is ignored by git to prevent credential leaks [src/server/api/.gitignore:3]().
6. Run the FastAPI server in development mode.

```mermaid
graph TD
    Fork["Fork Repository<br/>memodb-io/memobase"]
    Clone["Clone Fork"]
    
    subgraph "src/server/api"
        VEnv[".venv<br/>Virtual Environment"]
        Requirements["requirements.txt<br/>Dependencies"]
        API["FastAPI App"]
        Config["config.yaml<br/>Configuration"]
    end
    
    subgraph "External Services"
        Docker["Docker Compose"]
        Postgres["PostgreSQL<br/>+ pgvector"]
        RedisCache["Redis"]
        LLMAPIs["LLM APIs<br/>(OpenAI, Jina, etc.)"]
    end
    
    Fork --> Clone
    Clone --> VEnv
    VEnv --> Requirements
    Requirements --> API
    API --> Config
    
    API --> Docker
    Docker --> Postgres
    Docker --> RedisCache
    API --> LLMAPIs
```

**Server Development Environment Setup**
Sources: [CONTRIBUTING.md:17-43](), [src/server/api/.gitignore:1-3]()

### Client SDK Development

Client SDKs are located in separate directories and require language-specific toolchains. Memobase supports several blob types including `ChatBlob` and `SummaryBlob` [docs/site/api-reference/blobs/insert_data.mdx:10-16]().

| SDK | Language | Key Entities |
|-----|----------|--------------|
| Python | Python | `SummaryBlob`, `ChatBlob` |
| TypeScript/Node | TS | `insert` method |
| Go | Go | Updated to latest in v0.0.35 |

Client SDKs must maintain API compatibility with the server's REST endpoints, such as the data insertion endpoint `/api/v1/blobs/insert/{user_id}` [docs/site/api-reference/blobs/insert_data.mdx:3]().

Sources: [CONTRIBUTING.md:17-43](), [Changelog.md:54-55](), [docs/site/api-reference/blobs/insert_data.mdx:1-16]()

## Development Workflow

The contribution process follows a structured Git workflow with feature branches, conventional commits, and testing requirements.

```mermaid
graph TD
    MainRepo["memodb-io/memobase<br/>(upstream)"]
    Fork["your-username/memobase<br/>(origin)"]
    Local["Local Repository"]
    
    subgraph "Development Process"
        DevBranch["dev branch"]
        FeatureBranch["feature/your-feature-name"]
        Commits["Conventional Commits<br/>(feat:, fix:, docs:)"]
        Tests["Test Suite"]
    end
    
    subgraph "Integration Process"
        Rebase["Rebase onto dev"]
        Cleanup["Clean Commit History"]
        PR["Pull Request"]
        Review["Code Review"]
        Merge["Merge to dev"]
    end
    
    MainRepo --> Fork
    Fork --> Local
    Local --> DevBranch
    DevBranch --> FeatureBranch
    FeatureBranch --> Commits
    Commits --> Tests
    
    Tests --> Rebase
    Rebase --> Cleanup
    Cleanup --> PR
    PR --> Review
    Review --> Merge
    Merge --> MainRepo
```

**Git Contribution Workflow**
Sources: [CONTRIBUTING.md:45-76]()

### Branch Management

The project uses a development branch strategy where all contributions target the `dev` branch [CONTRIBUTING.md:65-68]():

1. **Feature branches**: Created from `dev` for new features (`feature/your-feature-name`) [CONTRIBUTING.md:47-50]().
2. **Bugfix branches**: Created from `dev` for bug fixes.

### Commit Convention

All commits should follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification [CONTRIBUTING.md:57]().

**Common commit types used in Memobase**:
- `feat`: New features (e.g., `feat: Add background task for insert/flush` [Changelog.md:62]())
- `fix`: Bug fixes (e.g., `fix: Reduct Token Cost` [ROADMAP.md:3]())
- `docs`: Documentation changes [Changelog.md:95]()
- `impr`: Improvements to existing features [Changelog.md:98]()

Sources: [CONTRIBUTING.md:45-62](), [Changelog.md:58-65](), [ROADMAP.md:1-7]()

## Code Standards and Testing

### Code Quality Requirements

All contributions must meet the following standards before submission:
- **All tests pass**: Verified via local test runs [CONTRIBUTING.md:79]().
- **Code Formatting**: Ensure code is properly formatted [CONTRIBUTING.md:80]().
- **Documentation**: Update documentation as needed [CONTRIBUTING.md:81]().

### Performance Benchmarking
For performance-related contributions (like search latency), the project uses scripts to compute metrics like P95 latency [docs/experiments/locomo-benchmark/compute_p95_latency.py:3-7](). The `LatencyAnalyzer` class is used to compute statistics including `p50_ms`, `p90_ms`, and `p95_ms` [docs/experiments/locomo-benchmark/compute_p95_latency.py:19-47]().

Sources: [CONTRIBUTING.md:78-82](), [docs/experiments/locomo-benchmark/compute_p95_latency.py:19-72]()

## Pull Request Process

The pull request process ensures code quality through systematic review.

### PR Submission Checklist
1. Rebase your branch onto the latest `dev` branch [CONTRIBUTING.md:65-71]().
2. Maintain a clean history using interactive rebase (`git rebase -i dev`) [CONTRIBUTING.md:74-76]().
3. Submit the PR with a clear title following the commit message format and a comprehensive description [CONTRIBUTING.md:83-87]().

### Restrictions
- **Documentation Typos**: Do not submit PRs for simple document typo fixes; instead, create an issue [CONTRIBUTING.md:91-92]().

Sources: [CONTRIBUTING.md:63-92]()

## Release Management and Roadmap

Memobase follows a rapid release cycle, focusing on token optimization and feature expansion.

### Version Strategy
Memobase uses semantic versioning (e.g., `0.0.40`). Recent versions have introduced significant optimizations:
- **v0.0.40**: Introduced "YOLO profile merge" to reduce token costs by ~30% [Changelog.md:5]().
- **v0.0.39**: Added support for `SummaryBlob` [Changelog.md:16]().
- **v0.0.37**: Added an event gist table, requiring a DB migration [Changelog.md:32]().
- **v0.0.31**: Added support for Jina and OpenAI embeddings [Changelog.md:116-118]().

### Roadmap (2025-Q3)
Future contributions are encouraged in the following areas:
- Multi-Profile Schema support in a single project [ROADMAP.md:4]().
- Social Graph features to record user entities like friends and items [ROADMAP.md:5]().
- Data type support for Profile Slots (number, bool, date) [ROADMAP.md:6]().

Sources: [Changelog.md:1-46](), [ROADMAP.md:1-7]()

## Project Communication

If you have questions or need help during the contribution process:

- **Check Documentation**: Review existing issues and docs [CONTRIBUTING.md:98]().
- **Discussions**: Create a new issue for technical discussion [CONTRIBUTING.md:99]().
- **Real-time**: Join the Memobase [Discord](https://discord.com/invite/YdgwU4d9NB) [CONTRIBUTING.md:100]().

Sources: [CONTRIBUTING.md:94-101]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/openapi.json](docs/site/openapi.json)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)
- [src/server/api/memobase_server/connectors.py](src/server/api/memobase_server/connectors.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/buffer.py](src/server/api/memobase_server/controllers/buffer.py)
- [src/server/api/memobase_server/controllers/buffer_background.py](src/server/api/memobase_server/controllers/buffer_background.py)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/llms/__init__.py](src/server/api/memobase_server/llms/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Memobase system. It serves as a reference for onboarding engineers to understand the relationships between high-level concepts and their implementation in the codebase.

## Core Concepts

### Blob
A **Blob** is the primary unit of raw data ingestion in Memobase. It represents unstructured or semi-structured information about a user (e.g., a chat transcript, a document, or a summary) before it has been processed into the long-term memory structures (Profiles and Events).

*   **ChatBlob**: Represents a dialogue between a user and an assistant. [src/client/memobase/core/entry.py:10]()
*   **SummaryBlob**: Represents a pre-summarized piece of information. [src/client/memobase/core/blob.py:2]()
*   **DocBlob**: Represents a static document. [src/server/api/tests/test_api.py:168]()

### Profile
A **Profile** is a structured, long-term memory entity. It is organized into a hierarchy of `topic` and `sub_topic` with a specific `memo` (content). Profiles are continuously updated and merged as new Blobs are processed.

*   **Implementation**: Represented by `UserProfile` in the SDK [src/client/memobase/core/user.py]() and `AIUserProfile` in the API response models [src/server/api/memobase_server/models/response.py:34-38]().
*   **Structure**: Consists of `topic`, `sub_topic`, and `memo`. [src/server/api/memobase_server/env.py:51-53]()

### Event
An **Event** represents a discrete occurrence or a "point in time" memory derived from Blobs. Unlike Profiles, which are stateful and evolve, Events are typically archival and searchable via semantic similarity or tags.

*   **Event Gist**: A short, searchable summary of an event. [src/server/api/memobase_server/models/response.py:99-101]()
*   **Event Tags**: Metadata extracted from events (e.g., emotions, locations) used for filtering. [src/server/api/memobase_server/models/response.py:94-97]()

### Buffer
The **Buffer** is a staging area where Blobs reside before being processed by the LLM pipeline. This allows for batching multiple chat messages into a single processing run to save costs and improve context coherence.

*   **Buffer Status**: Tracks the lifecycle of data in the buffer: `idle`, `processing`, `done`, `failed`. [src/server/api/memobase_server/env.py:59-63]()
*   **Flush**: The act of triggering the transformation of buffered Blobs into Profiles and Events. [src/server/api/memobase_server/api_layer/buffer.py]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Promise** | A wrapper class used internally to handle async LLM results, providing `ok()`, `data()`, and `msg()` methods. | [src/server/api/memobase_server/models/utils.py:7]() |
| **llm_complete** | The core abstraction function for making LLM calls, handling provider routing, billing, and telemetry. | [src/server/api/memobase_server/llms/__init__.py:20-29]() |
| **Project ID** | A unique identifier for a Memobase tenant/application. Defaults to a system-defined ID if not specified. | [src/server/api/memobase_server/models/database.py:8]() |
| **Token Billing** | The mechanism that tracks input/output tokens per project for usage limits. | [src/server/api/memobase_server/controllers/billing.py]() |
| **Sanity Check** | Startup routines that verify LLM and Embedding provider connectivity. | [src/server/api/memobase_server/api/api.py:24-25]() |

---

## Data Flow: Natural Language to Code Entities

The following diagram illustrates how raw user input (Natural Language Space) is transformed into persistent system entities (Code Entity Space).

**Entity Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Chat / Document"]
    end

    subgraph "Code Entity Space (Ingestion)"
        CB["ChatBlob (src/client/memobase/core/entry.py)"]
        BZ["BufferZone (src/server/api/memobase_server/models/database.py)"]
    end

    subgraph "LLM Processing (Controllers)"
        EXT["extract.py (modal/chat/extract.py)"]
        MRG["merge.py (modal/chat/merge.py)"]
    end

    subgraph "Persistent Storage (Models)"
        UP["UserProfile (models/database.py)"]
        UE["UserEvent (models/database.py)"]
    end

    Input -->|"client.insert()"| CB
    CB -->|"Storage"| BZ
    BZ -->|"flush_buffer()"| EXT
    EXT -->|"llm_complete()"| MRG
    MRG -->|"Commit"| UP
    MRG -->|"Commit"| UE
```
**Sources:** [src/client/memobase/core/entry.py:136-143](), [src/server/api/memobase_server/api/api.py:170-173](), [src/server/api/memobase_server/llms/__init__.py:20-29]()

---

## Component Interaction

The following diagram shows the relationship between the API layer, the environment configuration, and the LLM integration.

**System Component Map**
```mermaid
graph LR
    subgraph "API Layer (api.py)"
        R_Blob["/blobs/insert"]
        R_Profile["/users/profile"]
        R_Buffer["/users/buffer/flush"]
    end

    subgraph "Logic & Config (env.py)"
        CONFIG["Config Class (memobase_server/env.py)"]
        LOG["structlog (memobase_server/env.py)"]
    end

    subgraph "LLM Service (llms/)"
        LC["llm_complete (llms/__init__.py)"]
        OC["openai_complete (llms/openai_model_llm.py)"]
        DC["doubao_cache_complete (llms/doubao_cache_llm.py)"]
    end

    R_Blob --> CONFIG
    R_Buffer --> LC
    LC --> OC
    LC --> DC
    CONFIG --> LOG
```
**Sources:** [src/server/api/api.py:88-250](), [src/server/api/memobase_server/env.py:75-125](), [src/server/api/memobase_server/llms/__init__.py:15-29]()

---

## Abbreviations

*   **TPM**: Tokens Per Minute (Rate limiting concept). [src/server/api/memobase_server/llms/__init__.py:19]()
*   **TTL**: Time To Live (Used for caching profiles in Redis). [src/server/api/memobase_server/env.py:91]()
*   **CORS**: Cross-Origin Resource Sharing (Configured in the FastAPI app). [src/server/api/api.py:36-50]()
*   **UUID**: Universally Unique Identifier (Used for all primary keys in models). [src/server/api/memobase_server/models/response.py:9]()

**Sources:** [src/server/api/memobase_server/env.py](), [src/server/api/api.py](), [src/server/api/memobase_server/models/response.py]()