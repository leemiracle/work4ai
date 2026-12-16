<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/api/01-overview.md](docs/en/api/01-overview.md)
- [docs/en/api/05-sessions.md](docs/en/api/05-sessions.md)
- [docs/en/api/12-acl.md](docs/en/api/12-acl.md)
- [docs/en/api/17-tasks.md](docs/en/api/17-tasks.md)
- [docs/en/concepts/04-viking-uri.md](docs/en/concepts/04-viking-uri.md)
- [docs/en/concepts/15-acl.md](docs/en/concepts/15-acl.md)
- [docs/en/faq/faq.md](docs/en/faq/faq.md)
- [docs/zh/api/01-overview.md](docs/zh/api/01-overview.md)
- [docs/zh/api/05-sessions.md](docs/zh/api/05-sessions.md)
- [docs/zh/api/12-acl.md](docs/zh/api/12-acl.md)
- [docs/zh/api/17-tasks.md](docs/zh/api/17-tasks.md)
- [docs/zh/concepts/04-viking-uri.md](docs/zh/concepts/04-viking-uri.md)
- [docs/zh/concepts/15-acl.md](docs/zh/concepts/15-acl.md)
- [docs/zh/faq/faq.md](docs/zh/faq/faq.md)
- [openviking/core/namespace.py](openviking/core/namespace.py)
- [openviking/core/uri_validation.py](openviking/core/uri_validation.py)
- [openviking/message/message.py](openviking/message/message.py)
- [openviking/server/routers/sessions.py](openviking/server/routers/sessions.py)
- [openviking/service/session_service.py](openviking/service/session_service.py)
- [openviking/session/session.py](openviking/session/session.py)
- [openviking/storage/acl.py](openviking/storage/acl.py)
- [openviking/storage/collection_schemas.py](openviking/storage/collection_schemas.py)
- [openviking/storage/viking_vector_index_backend.py](openviking/storage/viking_vector_index_backend.py)
- [openviking/storage/vikingdb_manager.py](openviking/storage/vikingdb_manager.py)
- [openviking_cli/utils/uri.py](openviking_cli/utils/uri.py)
- [tests/server/test_api_sessions.py](tests/server/test_api_sessions.py)
- [tests/server/test_api_watches.py](tests/server/test_api_watches.py)
- [tests/server/test_http_client_sdk.py](tests/server/test_http_client_sdk.py)
- [tests/session/test_session_commit.py](tests/session/test_session_commit.py)
- [tests/session/test_session_context.py](tests/session/test_session_context.py)
- [tests/storage/test_collection_schemas.py](tests/storage/test_collection_schemas.py)
- [tests/storage/test_transfer_merge_binding.py](tests/storage/test_transfer_merge_binding.py)
- [tests/storage/test_vector_transfer.py](tests/storage/test_vector_transfer.py)
- [tests/storage/test_viking_vector_scope_filter.py](tests/storage/test_viking_vector_scope_filter.py)
- [tests/unit/test_cli_uri_windows_safe.py](tests/unit/test_cli_uri_windows_safe.py)
- [tests/unit/test_context.py](tests/unit/test_context.py)
- [tests/unit/test_message.py](tests/unit/test_message.py)
- [tests/unit/test_namespace_uri_classification.py](tests/unit/test_namespace_uri_classification.py)
- [tests/unit/test_time_utils_comprehensive.py](tests/unit/test_time_utils_comprehensive.py)
- [tests/unit/test_uri_short_format.py](tests/unit/test_uri_short_format.py)
- [tests/unit/test_uri_validation.py](tests/unit/test_uri_validation.py)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used throughout the OpenViking codebase. It is intended to help onboarding engineers navigate the multi-language implementation (Python, Go, Rust, C++) and understand the specialized "Context Database" paradigm.

## Core System Concepts

### Viking URI
The unified resource identifier used to address all content within OpenViking. It abstracts physical storage paths into a logical hierarchy that defines the "owner space" for multi-tenancy.
*   **Format**: `viking://[scope]/[path]` [README.md:59-59]()
*   **Common Scopes**: `resources` (shared), `user`, `agent`, `session`.
*   **Implementation**: `VikingURI` class in `openviking_cli/utils/uri.py` [openviking_cli/utils/uri.py:69-69]().
*   **Data Flow**: The `VikingFS` layer converts these URIs into physical paths for the underlying AGFS storage [openviking/storage/viking_fs.py:8-13]().

### L0/L1/L2 (Three-Level Context Model)
OpenViking organizes data into three hierarchical levels to optimize token consumption and retrieval precision.
*   **L0 (Abstract)**: A highly condensed summary, typically a one-sentence summary for quick relevance checks, stored as `.abstract.md`. Used for initial broad scanning during recursive retrieval [README.md:90-90]().
*   **L1 (Overview)**: A more detailed summary, providing core information and usage scenarios for planning, stored as `.overview.md` [README.md:91-91]().
*   **L2 (Details)**: The full original data, loaded only when needed [README.md:92-92]().
*   **Code Pointer**: The `level` field in the context collection schema distinguishes between L0, L1, and L2 [openviking/storage/collection_schemas.py:115-123]().

### ContextType
An enumeration defining the nature of the information stored, used for filtering in the vector database.
*   **resource**: Static knowledge (docs, code).
*   **memory**: Extracted long-term memory from sessions.
*   **skill**: Executable tools or prompt templates.
*   **Code Pointer**: Definition and inference logic are found in `openviking.core.context.ContextType` [openviking/core/context.py:19-21]().

---

## Storage & Retrieval

### AGFS (Agent File System)
The low-level storage abstraction layer. It supports multiple backends (Local, S3, Memory) and is implemented as a Go-based server for high-performance file I/O.
*   **Integration**: Accessed via `AsyncAGFSClient` [openviking/storage/viking_fs.py:37-37]() which is initialized in `OpenVikingService` [openviking/service/core.py:90-90]().
*   **RAGFS**: The Rust-based implementation of AGFS, providing a robust and performant filesystem layer. It includes features like caching and snapshotting. [docs/zh/faq/faq.md:78-78]()

### VikingFS
The high-level filesystem abstraction that adds "Agent intelligence" to AGFS. It handles URI conversion, L0/L1 metadata management, and synchronizing file operations (like `mv` or `rm`) with the Vector Database.
*   **Class**: `VikingFS` in `openviking/storage/viking_fs.py` [openviking/storage/viking_fs.py:200-200](). It encapsulates the AGFS binding client [openviking/storage/viking_fs.py:6-6]().

### HierarchicalRetriever
The core retrieval engine that implements "Directory Recursive Retrieval". It traverses the filesystem hierarchy, using L0/L1 summaries to decide which subdirectories to "drill down" into.
*   **Algorithm**: Combines directory positioning with semantic search to achieve recursive context acquisition [README.md:60-60]().
*   **Implementation**: `HierarchicalRetriever` class [openviking/retrieve/hierarchical_retriever.py:50-50]().

### VikingVectorIndexBackend
The abstraction layer for vector databases. It handles multi-tenancy by enforcing account isolation and owner space filters.
*   **Implementation**: `VikingVectorIndexBackend` [openviking/storage/viking_vector_index_backend.py:33-34]() and its internal `_SingleAccountBackend` [openviking/storage/viking_vector_index_backend.py:53-55]().

### RAGFS Cache
A caching layer within RAGFS designed to improve performance by storing frequently accessed file content.
*   **Configuration**: Configured under `agfs.cachefs` in `ov.conf` [examples/ov.conf.example:80-84]().
*   **Backends**: Supports `local` (filesystem), `redis`, `mooncake`, `yuanrong`.

### Snapshot / Commit_OID
OpenViking uses a Git-based snapshot system to manage versions of the filesystem.
*   **Snapshot**: A point-in-time capture of the filesystem state.
*   **Commit_OID**: The unique identifier for a snapshot, similar to a Git commit hash.
*   **Implementation**: Built on `gitoxide` in RAGFS, providing primitives like `commit`, `log`, `show`, `restore`.

### Viking URI to Code Entity Space
The following diagram illustrates how logical Viking URIs map to the internal service architecture and storage entities.

**Viking URI Mapping & Service Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space (User Query)"
        UQ["'Find my project notes'"]
    end

    subgraph "Viking URI Space"
        URI["viking://user/docs/notes.md"]
    end

    subgraph "Code Entity Space (Service Layer)"
        VS["VikingFS (openviking/storage/viking_fs.py)"]
        RS["ResourceService (openviking/service/resource_service.py)"]
        SS["SearchService (openviking/service/search_service.py)"]
        HR["HierarchicalRetriever (openviking/retrieve/hierarchical_retriever.py)"]
    end

    subgraph "Physical Storage Space"
        AGFS["AGFS (Go-based server)"]
        RAGFS["RAGFS (Rust-based filesystem)"]
        VDB["VikingVectorIndexBackend (openviking/storage/viking_vector_index_backend.py)"]
        L0[".abstract.md"]
        L1[".overview.md"]
        L2["raw_content"]
    end

    UQ -->|"Parsed to URI"| URI
    URI --> VS
    VS --> RS
    RS --> SS
    SS --> HR
    HR -->|"Vector Lookup"| VDB
    VS -->|"File I/O"| AGFS
    AGFS --> RAGFS
    RAGFS --> L0
    RAGFS --> L1
    RAGFS --> L2
```
Sources: [openviking/storage/viking_fs.py:4-13](), [openviking/retrieve/hierarchical_retriever.py:50-109](), [openviking_cli/utils/uri.py:69-69](), [openviking/service/core.py:90-90](), [docs/zh/faq/faq.md:78-78]()

---

## AI & Model Integration

### VLM (Vision Language Model)
Used for content understanding, summarization (L0/L1 generation), and processing multimodal inputs.
*   **Providers**: Volcengine (Doubao), OpenAI, Gemini, Kimi, GLM [docs/zh/faq/faq.md:108-113]().
*   **Usage**: Configured via the `vlm` section in `ov.conf` [docs/zh/faq/faq.md:108-113]().

### EmbedderBase
The base interface for all embedding providers. It supports dense, sparse, and hybrid modes.
*   **Implementation**: `EmbedderBase` defined in `openviking/models/embedder/base.py` [openviking/models/embedder/base.py:19-19]().
*   **Integration**: Utilized during vectorization by `TextEmbeddingHandler` [openviking/storage/collection_schemas.py:25-25]().

### Circuit Breaker
A stability mechanism that temporarily halts requests to an AI provider if it detects repeated transient failures.
*   **Implementation**: Configured via `circuit_breaker` in `ov.conf` [tests/storage/test_collection_schemas.py:152-156]().
*   **Logic**: Handles exponential backoff with jitter after reaching a failure threshold [openviking/utils/circuit_breaker.py:48-50]().

---

## Session & Memory

### SessionCompressor
Responsible for managing the context window and triggering long-term memory extraction to keep the Agent "smart" over time.
*   **Implementation**: `SessionCompressorV3` [openviking/session/compressor_v3.py:25-25]() is the current version, replacing `SessionCompressorV2`.

### PolicyTrainingEngine
A component responsible for training and refining policies based on session data, contributing to agent evolution.
*   **Context**: Mentioned in the context of session and memory management [docs/en/concepts/04-subsystems.md]().

### MemoryUpdater
The system executor that applies LLM-generated memory operations to the storage system.
*   **Implementation**: `MemoryUpdater` logic in `openviking/session/memory/memory_updater.py` [openviking/session/memory/memory_updater.py:4-8]().
*   **Function**: Applies `ResolvedOperations` to `VikingFS` [openviking/session/memory/memory_updater.py:24-25]().

### Working Memory (WM)
A structured document summarizing the current state of a session, often used as the "Overview" of a session directory.
*   **Format**: Includes goals, facts, decisions, and open issues [openviking/session/session.py:59-63]().

---

## Infrastructure & Build System

### QueueManager
Manages asynchronous tasks for background processing, specifically for embedding and semantic (L0/L1) generation.
*   **Implementation**: `QueueManager` in `openviking/storage/queuefs/queue_manager.py` [openviking/storage/queuefs/queue_manager.py:29-29]().

### LockManager
Handles distributed locking for file operations to ensure consistency during concurrent access.
*   **Implementation**: `LockManager` in `openviking/storage/transaction/lock_manager.py` [openviking/storage/transaction/lock_manager.py:30-30]().

### RequestContext
The object carrying identity and authorization metadata through the call stack.
*   **Fields**: `user`, `role` (ROOT/ADMIN/USER), `actor_peer_id`.
*   **Implementation**: `RequestContext` in `openviking/server/identity.py` [openviking/server/identity.py:50-50]().

### Watch Scheduler
A component responsible for monitoring changes in resources and triggering re-ingestion or re-processing.
*   **Implementation**: `WatchScheduler` in `openviking/resource/watch_scheduler.py` [openviking/resource/watch_scheduler.py:14-14]().

### Peer_ID / Actor_Peer_ID
Identifiers used in multi-agent scenarios to distinguish between different agents or users interacting with the system.
*   **Context**: `peer_id` is used in `Message` objects [openviking/message/message.py:100-100]() and `actor_peer_id` is part of `RequestContext` for identity management [openviking/server/identity.py:50-50]().

### Privacy Config
Configuration settings related to data privacy, including encryption and sensitive value handling.
*   **Implementation**: `UserPrivacyConfigService` [openviking/privacy/user_privacy_config_service.py:14-14]().
*   **Features**: At-rest encryption, multi-tenant key isolation, skill sensitive value versioning.

### Ingest Module
Refers to the overall process and components involved in bringing external data into OpenViking, including parsing, processing, and indexing.
*   **Key Component**: `ResourceProcessor` [openviking/utils/resource_processor.py:53-53]().

### ACL (Access Control List)
A mechanism for defining permissions on resources within OpenViking, enabling fine-grained access control for multi-tenant environments.
*   **Implementation**: `AclManager` [openviking/storage/acl.py:28-28]() and related fields in `CollectionSchemas` [openviking/storage/collection_schemas.py:138-150]().

### Build System & Tooling
*   **Maturin**: Tool used for building Rust-based components like the CLI.
*   **Setuptools_scm**: Manages versioning based on Git tags.
*   **ovpack**: A packaging format for importing/exporting context data.
*   **manylinux / abi3**: CI/CD standards to ensure binary compatibility.

**Data Processing Pipeline**
```mermaid
graph LR
    subgraph "Ingestion Phase"
        Input["Raw File/URL"] --> RP["ResourceProcessor (openviking/utils/resource_processor.py)"]
        RP -->|"Queue SemanticMsg"| QM["QueueManager (openviking/storage/queuefs/queue_manager.py)"]
    end

    subgraph "Async Semantic Processing"
        QM --> SP["SemanticProcessor (openviking/storage/queuefs/semantic_processor.py)"]
        SP -->|"VLM Calls"| VLM["VLM Provider (e.g., Volcengine, OpenAI)"]
        VLM --> L0[".abstract.md"]
        VLM --> L1[".overview.md"]
    end

    subgraph "Async Embedding & Indexing"
        QM --> EP["EmbeddingProcessor (openviking/storage/queuefs/embedding_processor.py)"]
        EP -->|"EmbedderBase Calls"| EB["EmbedderBase (openviking/models/embedder/base.py)"]
        EB -->|"Vectors"| VDB["VikingVectorIndexBackend (openviking/storage/viking_vector_index_backend.py)"]
        L0 & L1 & Input --> VDB
    end
```
Sources: [openviking/storage/viking_fs.py:4-13](), [openviking/retrieve/hierarchical_retriever.py:50-109](), [openviking/session/memory/memory_updater.py:74-130](), [openviking/storage/queuefs/queue_manager.py:29-29](), [openviking/storage/queuefs/semantic_processor.py:79-81](), [openviking/utils/resource_processor.py:53-53]()

---

## Agent Frameworks & Integrations

### VikingBot
The integrated AI agent framework built on OpenViking.
*   **Architecture**: Includes agent loop, context management, memory integration, tool factory, and session manager.

### OpenClaw
A plugin for AI coding assistants that integrates with OpenViking for memory operations.
*   **Features**: Auto-Capture, Auto-Recall, manual tool usage, context engine assembly/compaction.
*   **Integration**: Detailed in [docs/en/agent-integrations/01-openclaw-plugin.md]().

### LoCoMo (Long-Conversation User Memory Benchmark)
A benchmark suite for evaluating long-term conversation memory.
*   **Purpose**: Measures accuracy, token reduction, and latency improvements with OpenViking.
*   **Results**: Show significant improvements over native memory systems [README.md:104-105]().

### Web Studio
The web-based management UI for OpenViking.
*   **Features**: Context playground, semantic search, multi-agent hub, resource/session/retrieval management.
*   **Access**: Available as a live demo at [https://openviking.ai/studio](https://openviking.ai/studio) [README.md:55-55]().

### OAuth 2.1
The authentication and authorization framework used for secure access, particularly for MCP clients and external integrations.
*   **Features**: Dynamic Client Registration (DCR), authorization flows, token management.

### SemanticMsg
A message type used in the `QueueManager` for tasks related to semantic processing, such as L0/L1 generation.
*   **Implementation**: `SemanticMsg` in `openviking/storage/queuefs/semantic_msg.py` [openviking/storage/queuefs/semantic_msg.py:20-20]().

### ovpack
A packaging format used for exporting and importing OpenViking context data, including resources, memories, and skills.
*   **Purpose**: Facilitates sharing and migration of agent knowledge bases.

### openviking-sdk
A lightweight, HTTP-only Python SDK for interacting with an OpenViking server.
*   **Purpose**: Provides client functionality without requiring the full OpenViking server dependencies.
*   **Location**: `openviking-sdk` package [docs/en/api/01-overview.md:23-23]().

### @openviking/sdk
The TypeScript/JavaScript SDK for OpenViking.
*   **Features**: Provides client functionality for Node.js 18+ environments, zero-dependency design, automatic local file upload, and directory zipping [docs/en/api/01-overview.md:70-70]().

### langchain-openviking
An integration package providing adapters for LangChain and LangGraph frameworks.
*   **Components**: `OpenVikingRetriever`, `with_openviking_context()`, `create_openviking_tools()`, `OpenVikingStore`.
*   **Purpose**: Allows LangChain agents to leverage OpenViking as a long-term memory and context store.

### Agent Plugins 1.0
A portable package standard for agent integrations, enabling OpenViking to be used across various agent frameworks.
*   **Context**: Mentioned as a general guidance for building custom integrations.

---
Sources:
*   [docs/en/api/01-overview.md:23-23]()
*   [docs/en/api/01-overview.md:70-70]()
*   [docs/en/concepts/04-subsystems.md]()
*   [docs/en/agent-integrations/01-openclaw-plugin.md]()
*   [docs/zh/faq/faq.md:108-113]()
*   [docs/zh/faq/faq.md:78-78]()
*   [examples/ov.conf.example:80-84]()
*   [openviking/core/context.py:19-21]()
*   [openviking/message/message.py:100-100]()
*   [openviking/models/embedder/base.py:19-19]()
*   [openviking/privacy/user_privacy_config_service.py:14-14]()
*   [openviking/retrieve/hierarchical_retriever.py:50-109]()
*   [openviking/resource/watch_scheduler.py:14-14]()
*   [openviking/server/identity.py:50-50]()
*   [openviking/service/core.py:90-90]()
*   [openviking/session/compressor_v3.py:25-25]()
*   [openviking/session/session.py:59-63]()
*   [openviking/session/memory/memory_updater.py:4-8]()
*   [openviking/session/memory/memory_updater.py:24-25]()
*   [openviking/storage/acl.py:28-28]()
*   [openviking/storage/collection_schemas.py:25-25]()
*   [openviking/storage/collection_schemas.py:115-123]()
*   [openviking/storage/collection_schemas.py:138-150]()
*   [openviking/storage/queuefs/queue_manager.py:29-29]()
*   [openviking/storage/queuefs/semantic_msg.py:20-20]()
*   [openviking/storage/queuefs/semantic_processor.py:79-81]()
*   [openviking/storage/transaction/lock_manager.py:30-30]()
*   [openviking/storage/viking_fs.py:4-13]()
*   [openviking/storage/viking_fs.py:6-6]()
*   [openviking/storage/viking_fs.py:200-200]()
*   [openviking/storage/viking_vector_index_backend.py:33-34]()
*   [openviking/storage/viking_vector_index_backend.py:53-55]()
*   [openviking/utils/circuit_breaker.py:48-50]()
*   [openviking/utils/resource_processor.py:53-53]()
*   [openviking_cli/utils/uri.py:69-69]()
*   [README.md:55-55]()
*   [README.md:59-59]()
*   [README.md:60-60]()
*   [README.md:90-92]()
*   [README.md:104-105]()
*   [tests/storage/test_collection_schemas.py:152-156]()