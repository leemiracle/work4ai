<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 2 Getting Started · fetched 2026-11-18 -->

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

