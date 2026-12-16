<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 1 Overview · fetched 2026-11-22 -->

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

