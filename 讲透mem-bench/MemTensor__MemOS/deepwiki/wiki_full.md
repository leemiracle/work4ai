# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



**MemOS** is a Memory Operating System for Large Language Models (LLMs) and AI agents that provides unified **store**, **retrieve**, and **manage** operations for long-term memory. It enables context-aware and personalized interactions through a structured, inspectable memory system built on graph and vector databases [README.md:41-44]().

This page provides an introduction to MemOS architecture, core concepts, and deployment models. For detailed information on specific subsystems:
- **Project Structure**: Repository organization and module hierarchy. See [Project Structure](#1.1).
- **Key Features**: Multi-modal memory, memory cubes, and async scheduling. See [Key Features](#1.2).
- **Installation and Configuration**: Setup guides for Docker, CLI, and local environments. See [Getting Started](#2).
- **API Reference**: REST endpoints and request/response models. See [API Reference](#5).
- **Storage Backends**: Graph database and vector store implementations. See [Storage Backends](#8).

**Sources:** [README.md:41-51](), [src/memos/__init__.py:1-20]()

---

## The Memory Operating System Concept

MemOS applies the **operating system metaphor** to memory management for AI systems. Just as traditional operating systems manage computational resources (CPU, memory, I/O), MemOS orchestrates memory resources across multiple dimensions [src/memos/mem_os/core.py:38-43]():

| OS Function | MemOS Equivalent | Implementation |
|-------------|------------------|----------------|
| Process Management | Multi-user/Multi-tenant Orchestration | `MOSCore`, `UserManager` |
| Memory Management | Memory Cube Allocation & Lifecycle | `GeneralMemCube`, `MOSCore` |
| File System | Graph-based Memory Storage | `TreeTextMemory`, `BaseGraphDB` |
| Scheduler | Asynchronous Memory Processing | `GeneralScheduler`, `SchedulerFactory` |
| I/O System | Memory Read/Write Operations | `MemReaderFactory`, `Searcher` |
| API Layer | User Interface | FastAPI routers and handlers |

The system is structured as a **layered architecture** with clear separation of concerns, enabling modular backend selection and scalable multi-user deployment [src/memos/mem_os/core.py:38-55]().

**Sources:** [src/memos/mem_os/core.py:38-55](), [README.md:41-44]()

---

## Overall Architecture

The following diagram illustrates the request flow from client interfaces through the orchestration layers to the specialized processing and storage backends.

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Dashboard"]
        APIClient["API Clients"]
        OpenClawPlugin["OpenClaw Plugins"]
        CLIInterface["CLI memos"]
    end
    
    subgraph "API Layer - FastAPI"
        ProductRouter["ProductRouter<br/>/product/*"]
        ServerRouter["ServerRouter<br/>/server/*"]
    end
    
    subgraph "MOS Orchestration Layer"
        MOSCore["MOSCore<br/>Base operations"]
        MOS["MOS<br/>CoT enhancement"]
        UserManager["UserManager<br/>MySQL/SQLAlchemy"]
    end
    
    subgraph "Memory Cube Layer"
        GeneralMemCube["GeneralMemCube"]
        TextMem["TreeTextMemory"]
        ActMem["ActivationMemory"]
        PrefMem["PreferenceMemory"]
    end
    
    subgraph "Processing & Scheduling"
        MemReader["MemReaderFactory"]
        GeneralScheduler["GeneralScheduler<br/>Async tasks"]
        LLMs["LLMFactory"]
    end
    
    subgraph "Storage Backends"
        GraphDB["BaseGraphDB<br/>Neo4j/PolarDB/Postgres"]
        VectorDB["Vector Store<br/>Qdrant/Milvus"]
        Redis["Redis Streams<br/>Task queues"]
    end
    
    WebClient --> ProductRouter
    APIClient --> ProductRouter
    OpenClawPlugin --> ProductRouter
    CLIInterface --> MOS
    
    ProductRouter --> MOSCore
    MOSCore --> MOS
    MOSCore --> UserManager
    
    MOSCore --> GeneralMemCube
    GeneralMemCube --> TextMem
    GeneralMemCube --> ActMem
    GeneralMemCube --> PrefMem
    
    MOSCore --> GeneralScheduler
    GeneralScheduler --> Redis
    
    TextMem --> GraphDB
    TextMem --> VectorDB
    
    MOSCore --> MemReader
    MemReader --> LLMs
```

**Sources:** [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-56](), [src/memos/mem_os/core.py:111-139]()

---

## Core Components and Class Hierarchy

### MOS Class Hierarchy

The system uses a layered inheritance structure to manage shared resources while providing specialized behavior for complex reasoning and multi-tenant environments.

```mermaid
graph TD
    MOSCore["MOSCore<br/>src/memos/mem_os/core.py<br/>Base memory operations"]
    MOS["MOS<br/>src/memos/mem_os/main.py<br/>CoT enhancement"]
    MOSForTestScheduler["MOSForTestScheduler<br/>src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py"]
    
    MOSCore -->|"inherits"| MOS
    MOS -->|"inherits"| MOSForTestScheduler
    
    MOSCore -.->|"manages"| MemCubes["mem_cubes: OptimizedThreadSafeDict"]
    MOSCore -.->|"uses"| UserManagerCore["user_manager: UserManager"]
    MOSCore -.->|"uses"| ChatLLM["chat_llm: BaseLLM"]
    MOSCore -.->|"uses"| MemReader["mem_reader: BaseMemReader"]
    
    MOS -.->|"adds"| COTEnhancement["enable_cot: bool<br/>CoT decomposition"]
```

**Component Responsibilities:**

| Class | File | Primary Role |
|-------|------|--------------|
| `MOSCore` | [src/memos/mem_os/core.py:38-43]() | Base memory operations, cube management, and user validation. |
| `MOS` | [src/memos/mem_os/main.py:24-28]() | Advanced chat capabilities including Chain-of-Thought (CoT) decomposition [src/memos/mem_os/main.py:108-129](). |
| `GeneralMemCube` | [src/memos/mem_cube/general.py:6-6]() | Logical container for a user's memory across text, activation, and preference types. |
| `GeneralScheduler` | [src/memos/mem_scheduler/general_scheduler.py:8-8]() | Asynchronous task processing engine for background memory ingestion [src/memos/mem_os/core.py:111-139](). |
| `UserManager` | [src/memos/mem_user/user_manager.py:26-26]() | Manages user identities, roles, and cube access permissions. |

**Sources:** [src/memos/mem_os/core.py:38-139](), [src/memos/mem_os/main.py:24-129](), [src/memos/mem_user/user_manager.py:26-26]()

---

## Memory Cube Architecture

**Memory Cubes** are isolated containers that encapsulate different memory types for a user or project. Each cube composition is defined by its configuration [src/memos/configs/mem_cube.py:6-6]().

- **TreeTextMemory**: Graph-based persistent storage for long-term and working memory [src/memos/mem_os/main.py:13-13]().
- **ActivationMemory**: Short-term context and activation traces [src/memos/mem_os/core.py:27-27]().
- **PreferenceMemory**: Specialized storage for user preferences and personas [pyproject.toml:100-104]().

For details on how these cubes are isolated and composed, see [Memory Cubes](#3.2).

**Sources:** [src/memos/mem_cube/general.py:6-6](), [src/memos/mem_os/core.py:53-55]()

---

## Configuration and Deployment

MemOS is designed for flexibility, supporting both lightweight local use and enterprise-grade multi-tenant deployments.

### Backend Support
The system uses factory patterns to support multiple backends [src/memos/llms/factory.py:9-9](), [src/memos/mem_reader/factory.py:15-15]():
- **Graph Databases**: Neo4j, PolarDB, and PostgreSQL (via optional dependencies) [pyproject.toml:74-78]().
- **LLM Providers**: OpenAI, Ollama, and HuggingFace [pyproject.toml:39-41](), [tests/mem_os/test_memos_core.py:23-40]().
- **Vector Stores**: Milvus, Qdrant, and native DB vector support [pyproject.toml:101-105](), [pyproject.toml:137-137]().

### Deployment Models
- **Cloud Service**: Hosted memory service with multi-agent sharing [README.md:113-116]().
- **Self-hosted**: 100% local deployment with zero cloud dependency [README.md:154-181]().
- **Local Plugin**: Lightweight integration for OpenClaw and Hermes Agents [README.md:62-70]().

For installation instructions, see [Installation](#2.1).

**Sources:** [pyproject.toml:38-145](), [README.md:41-114](), [src/memos/configs/mem_os.py:4-4]()

---

## Version and Package Information

**Current Version:** `2.0.31` [pyproject.toml:7-7](), [src/memos/__init__.py:1-1]()

**Package Name:** `MemoryOS` [pyproject.toml:6-6]()

**Python Support:** >= 3.10 [pyproject.toml:11-11]()

**Key Dependencies:**
- `openai` (>=1.77.0) — Core LLM interaction [pyproject.toml:39-39]()
- `fastapi[all]` — Web API framework [pyproject.toml:43-43]()
- `sqlalchemy` — SQL toolkit for user management [pyproject.toml:44-44]()
- `redis` — Stream processing for `mem-scheduler` [pyproject.toml:82-82]()

**Sources:** [pyproject.toml:1-51](), [src/memos/__init__.py:1-1]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This page describes the organization of the MemOS repository, including directory layout, main packages, entry points, and how the codebase is structured. For detailed information about individual components, see their respective sections: configuration management ([7.1]()), API layer ([4.2]()), memory processing ([4.3]()), and storage backends ([8]()).

---

## Repository Layout

The MemOS repository follows a standard Python package structure with additional deployment configurations and supporting applications.

```
MemOS/
├── src/memos/              # Main Python package
├── apps/                   # Additional applications and plugins
│   ├── memos-local-plugin/     # Reflect2Evolve L1/L2/L3 memory core
│   └── memos-local-openclaw/   # OpenClaw integration
├── tests/                  # Test suites (mem_os, api, memories, etc.)
├── docker/                 # Docker deployment configurations
├── pyproject.toml          # Package metadata and dependencies
├── poetry.lock             # Dependency lock file
├── README.md               # Project documentation
└── .env                    # Environment variable configuration
```

**Sources:** [pyproject.toml:167-167](), [README.md:158-166](), [.gitignore:1-22]()

---

## Package Metadata and Entry Points

The MemOS package is defined in `pyproject.toml` as `MemoryOS` version 2.0.31, supporting Python 3.10+. The package provides multiple entry points for different use cases.

### Package Information

| Property | Value |
|----------|-------|
| Package Name | `MemoryOS` [pyproject.toml:6-6]() |
| Import Name | `memos` [pyproject.toml:167-167]() |
| Version | 2.0.31 [pyproject.toml:7-7]() |
| Python Requirement | >=3.10 [pyproject.toml:11-11]() |
| License | Apache 2.0 [pyproject.toml:9-9]() |
| Description | Intelligence Begins with Memory [pyproject.toml:8-8]() |

### Entry Points

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["CLI Command<br/>'memos'"]
        APIServer["FastAPI Server<br/>uvicorn"]
        PythonImport["Python Import<br/>'import memos'"]
        DreamPlugin["Dream Plugin<br/>entry-point"]
    end
    
    subgraph "Implementation"
        CLIModule["memos.cli:main"]
        ServerModule["memos.api.server_api:app"]
        InitModule["memos.__init__"]
        DreamModule["memos.dream:CommunityDreamPlugin"]
    end
    
    subgraph "Usage Patterns"
        CLIUsage["$ memos <command>"]
        ServerUsage["$ uvicorn memos.api.server_api:app"]
        ImportUsage["from memos import MOS"]
    end
    
    CLI --> CLIModule
    APIServer --> ServerModule
    PythonImport --> InitModule
    DreamPlugin --> DreamModule
    
    CLIModule --> CLIUsage
    ServerModule --> ServerUsage
    InitModule --> ImportUsage
```

**Sources:** [pyproject.toml:63-67](), [src/memos/__init__.py:1-20](), [README.md:177-178]()

---

## Core Package Structure

The `src/memos/` directory contains the main implementation organized into functional modules. The `MOSCore` class serves as the orchestration layer, managing `GeneralMemCube` instances and the `GeneralScheduler`.

### Primary Modules

```mermaid
graph TB
    subgraph "src/memos/"
        API["api/<br/>FastAPI Server"]
        MemOS["mem_os/<br/>MOSCore & Orchestration"]
        MemCube["mem_cube/<br/>Memory Containers"]
        Memories["memories/<br/>Memory Implementations"]
        Scheduler["mem_scheduler/<br/>Task Scheduling"]
        Reader["mem_reader/<br/>Content Extraction"]
        Configs["configs/<br/>Configuration Schemas"]
        LLMs["llms/<br/>LLM Backend Adapters"]
        User["mem_user/<br/>User & Access Management"]
    end
    
    API --> MemOS
    MemOS --> MemCube
    MemOS --> Scheduler
    MemOS --> Reader
    MemOS --> LLMs
    MemOS --> User
    MemCube --> Memories
    Scheduler --> Memories
```

**Sources:** [src/memos/__init__.py:3-9](), [src/memos/mem_os/core.py:38-55](), [src/memos/mem_os/main.py:24-48](), [src/memos/mem_os/core.py:59-62]()

---

## Dependency Management

The project uses Poetry for dependency management with extensive optional feature groups for modular installation, allowing users to tailor the system to their storage and processing needs.

### Optional Dependency Groups

| Group | Key Dependencies | Purpose |
|-------|------------------|---------|
| `tree-mem` | `neo4j`, `schedule` | Graph-based textual memory [pyproject.toml:75-78]() |
| `mem-scheduler` | `redis`, `pika` | Async task scheduling via Redis/RabbitMQ [pyproject.toml:81-84]() |
| `mem-reader` | `chonkie`, `markitdown` | Document parsing and chunking [pyproject.toml:92-98]() |
| `pref-mem` | `pymilvus`, `datasketch` | User preference memory storage [pyproject.toml:100-104]() |
| `all` | `torch`, `qdrant-client`, `tavily-python` | Complete feature set [pyproject.toml:118-142]() |

**Sources:** [pyproject.toml:38-51](), [pyproject.toml:69-145]()

---

## Memory Operating System (MOS) Orchestration

The orchestration layer is centered around `MOSCore` and its subclass `MOS`. These classes connect memory cubes, schedulers, and readers to provide a unified memory interface.

### MOS Class Hierarchy and Relationships

```mermaid
graph TD
    subgraph "MOS Orchestration Layer"
        MOS_Class["MOS (main.py)"]
        MOSCore_Class["MOSCore (core.py)"]
        UserManager_Class["UserManager (mem_user)"]
    end

    subgraph "Component Space"
        MemCube_Instance["GeneralMemCube"]
        Scheduler_Instance["GeneralScheduler"]
        Reader_Instance["MemReader"]
        LLM_Instance["LLMFactory"]
        ChatHistory_Dict["OptimizedThreadSafeDict[str, ChatHistory]"]
    end

    MOS_Class -- "inherits" --> MOSCore_Class
    MOSCore_Class -- "manages" --> MemCube_Instance
    MOSCore_Class -- "uses" --> UserManager_Class
    MOSCore_Class -- "lazy-loads" --> Scheduler_Instance
    MOSCore_Class -- "initializes" --> Reader_Instance
    MOSCore_Class -- "configures" --> LLM_Instance
    MOSCore_Class -- "maintains" --> ChatHistory_Dict

    MOS_Class -- "provides" --> ChatMethod["chat() with CoT"]
    MOSCore_Class -- "provides" --> CoreLogic["_initialize_mem_scheduler()"]
```

**Sources:** [src/memos/mem_os/core.py:38-55](), [src/memos/mem_os/core.py:111-139](), [src/memos/mem_os/main.py:24-30](), [src/memos/mem_os/main.py:108-130]()

---

## Memory Retrieval and Search

MemOS utilizes specialized searchers to traverse memory structures. The `Searcher` class in the tree textual memory module handles complex retrieval logic, including multi-path search and optional reranking.

### Searcher Data Flow

```mermaid
graph TD
    subgraph "Search Input"
        Query["Query String"]
        Mode["Search Mode (fast/fine)"]
    end

    subgraph "Processing Logic"
        GoalParser["TaskGoalParser.parse()"]
        Embedder["Embedder.embed()"]
        Retriever["GraphRetriever.retrieve()"]
        Reranker["BaseReranker.rerank()"]
        Reasoner["Reasoner.reason()"]
    end

    Query --> GoalParser
    GoalParser --> Embedder
    Embedder --> Retriever
    Retriever -- "if rerank=True" --> Reranker
    Retriever -- "if mode='fine'" --> Reasoner
    
    Reranker --> Result["TextualMemoryItem List"]
    Reasoner --> Result
```

**Sources:** [tests/memories/textual/test_tree_searcher.py:11-24](), [tests/memories/textual/test_tree_searcher.py:41-76](), [tests/memories/textual/test_tree_searcher.py:107-127]()

---

## Key Package Exports

The main `__init__.py` exports core classes for programmatic use of MemOS, facilitating quick integration into agentic workflows.

### Exported Classes

| Export | Module | Purpose |
|--------|--------|---------|
| `MOS` | `memos.mem_os.main` | Main memory orchestrator [src/memos/__init__.py:7-7]() |
| `GeneralMemCube` | `memos.mem_cube.general` | Isolated memory container [src/memos/__init__.py:6-6]() |
| `GeneralMemCubeConfig` | `memos.configs.mem_cube` | Cube configuration schema [src/memos/__init__.py:3-3]() |
| `GeneralScheduler` | `memos.mem_scheduler.general_scheduler` | Async task scheduler [src/memos/__init__.py:8-8]() |
| `MOSConfig` | `memos.configs.mem_os` | Global system configuration [src/memos/__init__.py:4-4]() |
| `SchedulerFactory` | `memos.mem_scheduler.scheduler_factory` | Instance generator for schedulers [src/memos/__init__.py:9-9]() |

```python
# Programmatic initialization example
from memos import MOS, MOSConfig

# MOS can be initialized with a specific config or via environment variables
memory = MOS.simple() # Uses _auto_configure() internally
memory.add_memory("User prefers dark mode for UI")
response = memory.chat("How should I style the dashboard?")
```

**Sources:** [src/memos/__init__.py:1-20](), [src/memos/mem_os/main.py:57-77](), [src/memos/mem_os/main.py:79-106]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This page describes MemOS's distinctive capabilities that enable production-grade memory management for LLMs and AI agents. Each feature is presented with its architectural components, implementation details, and code entity references to facilitate deep exploration.

---

## Feature 1: Unified Memory API

MemOS provides a single, consistent API surface for all memory operations—adding, retrieving, updating, and deleting memories across multiple storage backends. The API abstracts away the complexity of graph databases, vector stores, and relational databases.

### Core API Operations

The primary API operations are exposed through the REST API and the Python client. In MemOS 2.0, these are managed by class-based handlers for improved modularity [src/memos/api/routers/server_router.py:4-12]().

| Operation | Endpoint | Implementation Handler | Purpose |
|-----------|----------|------------------------|---------|
| Add | `/product/add` | `AddHandler.handle_add_memories` | Ingest new memories from messages or documents [src/memos/api/routers/server_router.py:127-135]() |
| Search | `/product/search` | `SearchHandler.handle_search_memories` | Retrieve relevant memories via semantic or full-text search [src/memos/api/routers/server_router.py:111-119]() |
| Chat | `/product/chat/complete` | `ChatHandler.handle_chat_complete` | Conversational interface with memory-augmented responses [src/memos/api/routers/server_router.py:214-222]() |
| Get Memory | `/product/get_memory` | `handle_get_memory` | Retrieve a single memory by its unique ID [src/memos/api/handlers/memory_handler.py:163-191]() |
| Feedback | `/product/feedback` | `FeedbackHandler.handle_feedback` | Refine memory with natural-language feedback [src/memos/api/routers/server_router.py:265-273]() |

**Sources:** [src/memos/api/routers/server_router.py:68-104](), [src/memos/api/handlers/memory_handler.py:163-191](), [src/memos/api/product_models.py:136-175]()

### Request Flow to Code Entities

```mermaid
graph TB
    Client["Client Application"]
    Router["server_router.py<br/>FastAPI Router"]
    AddH["AddHandler<br/>add_handler.py"]
    ChatH["ChatHandler<br/>chat_handler.py"]
    Scheduler["GeneralScheduler<br/>general_scheduler.py"]
    Cube["SingleCubeView<br/>single_cube.py"]
    
    Client -->|"POST /product/add"| Router
    Client -->|"POST /product/chat/complete"| Router
    
    Router -->|"handle_add_memories()"| AddH
    Router -->|"handle_chat_complete()"| ChatH
    
    AddH -->|"add_memories()"| Cube
    ChatH -->|"search_memories()"| Cube
    
    Cube -->|"submit_messages()"| Scheduler
    
    subgraph "Storage Layer"
        Cube --> Tree["TreeTextMemory"]
        Tree --> Graph["Neo4jGraphDB"]
    end
```

**Sources:** [src/memos/api/routers/server_router.py:79-95](), [src/memos/multi_mem_cube/single_cube.py:59-133](), [src/memos/memories/textual/tree.py:39-102]()

---

## Feature 2: Asynchronous Scheduler System

The Memory Scheduler is MemOS's most critical component, providing production-grade asynchronous task execution. This system enables millisecond-level response latency by decoupling heavy memory processing (extraction, embedding, graph updates) from the request-response cycle.

### Scheduler Architecture

```mermaid
graph TB
    subgraph "Scheduler Core"
        BS["BaseScheduler<br/>base_scheduler.py"]
        GS["GeneralScheduler<br/>general_scheduler.py"]
        SF["SchedulerFactory<br/>scheduler_factory.py"]
    end
    
    subgraph "Task Types"
        ADD["ADD_TASK_LABEL"]
        READ["MEM_READ_TASK_LABEL"]
        FB["MEM_FEEDBACK_TASK_LABEL"]
    end
    
    subgraph "Tracking"
        Tracker["TaskStatusTracker<br/>status_tracker.py"]
    end
    
    GS -->|"submit_messages()"| ADD
    ADD -.-> Tracker
    FB -.-> Tracker
```

**Sources:** [src/memos/mem_scheduler/general_scheduler.py:1-10](), [src/memos/multi_mem_cube/single_cube.py:136-159](), [src/memos/mem_scheduler/schemas/task_schemas.py:18-22](), [src/memos/mem_scheduler/scheduler_factory.py:1-10]()

### Redis Streams Queue Implementation

The scheduler uses Redis Streams for distributed, persistent message queuing, supporting high concurrency and task persistence.

**Key Capabilities:**
- **Status Tracking:** The `TaskStatusTracker` records lifecycle events using a Redis client [src/memos/api/routers/server_router.py:101-102]().
- **Asynchronous Ingestion:** When `async_mode` is set to "async", memory operations are encapsulated into `ScheduleMessageItem` and submitted to the scheduler [src/memos/multi_mem_cube/single_cube.py:138-153]().
- **Queue Monitoring:** The system provides real-time visibility into task status through dedicated tracker instances [src/memos/api/routers/server_router.py:102]().

**Sources:** [src/memos/multi_mem_cube/single_cube.py:136-159](), [src/memos/api/routers/server_router.py:98-104]()

---

## Feature 3: Multi-Cube Architecture

MemOS organizes memories into composable **MemCubes**—isolated containers that can be shared and dynamically reconfigured across different users or projects.

### MemCube Composition

A `GeneralMemCube` is a composite entity containing specialized memory modules. The system manages these via specialized views:
- **SingleCubeView:** Scopes operations (add, search, feedback) to a specific `cube_id` [src/memos/multi_mem_cube/single_cube.py:48-56]().
- **Multi-Cube Access:** `ChatRequest` supports `readable_cube_ids` and `writable_cube_ids`, allowing an agent to read from shared knowledge bases while writing to a private user cube [src/memos/api/product_models.py:146-151]().
- **Isolation:** Each cube maintains its own filters and context, resolved via `resolve_filter_for_cube` [src/memos/multi_mem_cube/single_cube.py:94-95]().

**Sources:** [src/memos/multi_mem_cube/single_cube.py:48-56](), [src/memos/api/product_models.py:143-175](), [src/memos/search/__init__.py:14]()

---

## Feature 4: Multi-Tenancy and User Management

The system is designed for multi-user environments where thousands of users share infrastructure but remain isolated.

- **User Isolation:** All memory operations require a `user_id`, which is encapsulated in a `UserContext` along with `mem_cube_id` and `session_id` [src/memos/multi_mem_cube/single_cube.py:68-74]().
- **Cube Management:** Users can create and register their own cubes via the `/product/create_cube` and `/product/register_cube` endpoints [src/memos/api/routers/server_router.py:142-185]().
- **Contextual Scoping:** Search filters are resolved specifically for each cube to ensure data boundaries are respected [src/memos/multi_mem_cube/single_cube.py:94-100]().

**Sources:** [src/memos/multi_mem_cube/single_cube.py:68-106](), [src/memos/api/routers/server_router.py:142-185]()

---

## Feature 5: Multi-Modal Memory Processing

MemOS natively handles various content types beyond simple text, including files and images, through its ingestion pipeline.

### Processing Capabilities

- **Document Ingestion:** The `MemoryCreate` model supports `doc_path` for ingesting local or uploaded files [src/memos/api/product_models.py:62]().
- **Specialized Retrieval:** The `GraphMemoryRetriever` support retrieving different memory scopes, including `RawFileMemory`, `SkillMemory`, and `PreferenceMemory` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:108-118]().
- **Memory Types:** Supports specialized memory types such as `text_mem` (knowledge), `act_mem` (activity), `para_mem` (parameters), and `param_mem` [src/memos/api/product_models.py:44-46]().

**Sources:** [src/memos/api/product_models.py:40-65](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:108-118]()

---

## Feature 6: Advanced Retrieval Strategies

MemOS implements a multi-path retrieval system to ensure high recall and precision.

### Retrieval Components

```mermaid
graph LR
    Query["User Query"]
    TP["TaskGoalParser<br/>task_goal_parser.py"]
    GR["GraphMemoryRetriever<br/>recall.py"]
    VS["Vector Recall"]
    GS["Graph Recall"]
    BM["BM25 Recall"]
    RR["Searcher._maybe_rerank<br/>searcher.py"]
    
    Query --> TP
    TP --> GR
    GR --> VS
    GR --> GS
    GR --> BM
    VS --> RR
    GS --> RR
    BM --> RR
    RR --> Final["Final Memories"]
```

- **Hybrid Retrieval:** The `GraphMemoryRetriever` combines graph-based lookup, vector similarity search, and BM25 keyword matching [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:93-107]().
- **Search Modes:** Supports `fast` and `fine` modes, which use different prompt templates (e.g., `COT_PROMPT` vs `SIMPLE_COT_PROMPT`) for reasoning [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:40-43]().
- **Reranking:** Final results are passed through a `BaseReranker` to ensure the most relevant context is presented to the LLM [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:59-182](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-122]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This page provides an overview of how to get started with MemOS, covering deployment options, system architecture, and initial setup steps. For detailed installation instructions, see [Installation](#2.1). For hands-on tutorials with code examples, see [Configuration Quick Start](#2.2) and [Your First Memory Operation](#2.3).

---

## Deployment Options

MemOS supports two primary deployment modes to cater to different infrastructure needs:

| Deployment Mode | Description | Best For | Authentication |
|-----------------|-------------|----------|----------------|
| **Cloud API** | Hosted service at `https://memos.memtensor.cn/api/openmem/v1` | Quick evaluation, production use without infrastructure management | API key via `Token` header [README.md:127-132]() |
| **Self-Hosted** | Local or private infrastructure deployment | Teams requiring full control, data privacy, and custom LLM backends | Optional (configurable) |
| **Local Plugin** | 100% on-device memory with persistent SQLite | DeepSeek Harness, Hermes, or OpenClaw users | None (Local-first) [README.md:62-69]() |

**Cloud API** requires only an API key obtained from the [MemOS dashboard](https://memos-dashboard.openmem.net/). 

**Self-Hosted** deployment runs the full stack locally using Docker [docker/Dockerfile:1-35]() or direct Python execution. The system is exposed via a `memos` CLI entry point [pyproject.toml:64-64](). Configuration is managed through environment variables in `.env` files [docker/.env.example:1-49]().

Sources: [docker/.env.example:1-49](), [pyproject.toml:54-64](), [docker/Dockerfile:1-35](), [README.md:106-114]()

---

## System Components

When deploying MemOS self-hosted, the following components interact to provide the memory operating system functionality:

Title: MemOS Component Interaction and Code Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        User["User_Query"]
        Memory["New_Memory_Content"]
    end

    subgraph "Code_Entity_Space_Application"
        API["FastAPI_Server<br/>memos.api.server_api:app<br/>Port: 8000"]
        MOS["MOS_Core<br/>memos.mem_os.main:MOS"]
        Scheduler["GeneralScheduler<br/>memos.mem_scheduler.general_scheduler:GeneralScheduler"]
    end
    
    subgraph "Code_Entity_Space_Storage"
        Neo4j["Neo4jGraphDB<br/>memos.graph_dbs.neo4j"]
        Qdrant["Qdrant_Client<br/>(Similarity_Search)"]
    end
    
    subgraph "External_AI_Services"
        LLM["LLM_Provider<br/>(OpenAI/Ollama/vLLM)"]
        Embedder["Embedder_Factory<br/>memos.embedders.factory"]
    end
    
    User --> API
    Memory --> API
    API --> MOS
    API --> Scheduler
    MOS --> Neo4j
    MOS --> Qdrant
    MOS --> LLM
    MOS --> Embedder
    
    Scheduler -->|"Redis_Streams"| MOS
```

**Core Components (Required):**
- **MemOS API**: FastAPI application handling REST endpoints such as `/product/add` and `/product/search` [docker/Dockerfile:35]().
- **Neo4j**: Graph database storing hierarchical memory structures (e.g., `TreeTextualMemory`) and knowledge graphs [docker/.env.example:33-41](), [pyproject.toml:75-78]().
- **Qdrant**: Vector database for similarity search and high-dimensional embeddings [docker/docker-compose.yml:49-62]().

**Optional Components:**
- **Redis**: Message queue for async task processing via `GeneralScheduler` [pyproject.toml:81-84](), [docker/.env.example:44]().
- **Milvus**: Alternative vector store specifically used for `PreferenceTextMemory` [pyproject.toml:101-105]().

Sources: [src/memos/__init__.py:1-20](), [docker/docker-compose.yml:1-71](), [docker/.env.example:1-49](), [pyproject.toml:38-116]()

---

## Prerequisites

### For Cloud API Deployment

- **Python**: 3.10 or higher [pyproject.toml:11]().
- **API Key**: Obtained from [MemOS Dashboard](https://memos-dashboard.openmem.net/).
- **Dependencies**: Basic `openai` and `requests` libraries [pyproject.toml:39]().

### For Self-Hosted Deployment

**Docker Method (Recommended):**
- Docker Engine 20.10+
- Docker Compose 2.0+ [docker/docker-compose.yml:1-71]()

**Direct Python Method:**
- Python 3.10 to 3.13 [pyproject.toml:31-34]().
- Neo4j 5.x (Community or Enterprise) [pyproject.toml:120]().
- Qdrant or Milvus running and accessible [docker/docker-compose.yml:49-62]().
- Core dependencies including `fastapi`, `openai`, and `sqlalchemy` [pyproject.toml:39-44]().

Sources: [pyproject.toml:11-52](), [docker/requirements.txt:1-127](), [docker/docker-compose.yml:1-71]()

---

## Configuration Overview

MemOS configuration follows a hierarchical precedence model. System-level settings are defined in `MOSConfig` and cube-level settings in `GeneralMemCubeConfig` [src/memos/__init__.py:3-4]().

Title: Configuration Precedence and Code Mapping
```mermaid
flowchart LR
    subgraph "Input_Sources"
        EnvFile[".env_File<br/>docker/.env.example"]
        EnvVars["Environment_Variables"]
    end

    subgraph "Config_Entities"
        MOSConfig["memos.configs.mem_os:MOSConfig"]
        CubeConfig["memos.configs.mem_cube:GeneralMemCubeConfig"]
    end
    
    EnvFile --> MOSConfig
    EnvVars --> MOSConfig
    
    MOSConfig --> LLMFactory["memos.llms.factory:LLMFactory"]
    MOSConfig --> GraphFactory["memos.graph_dbs.factory:GraphStoreFactory"]
    MOSConfig --> EmbedFactory["memos.embedders.factory:EmbedderFactory"]
    MOSConfig --> SchedFactory["memos.mem_scheduler.scheduler_factory:SchedulerFactory"]
    
    style MOSConfig stroke-width:2px
```

**Key Configuration Categories:**

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| **LLM Services** | `OPENAI_API_KEY`, `MOS_CHAT_MODEL` | Main dialogue and memory reasoning [docker/.env.example:5-10]() |
| **Embeddings** | `MOS_EMBEDDER_BACKEND`, `MOS_EMBEDDER_MODEL` | Vector generation for retrieval [docker/.env.example:21-29]() |
| **Graph DB** | `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` | Memory graph storage backend [docker/.env.example:33-40]() |
| **Scheduler** | `DEFAULT_USE_REDIS_QUEUE` | Async ingestion settings [docker/.env.example:44]() |

Sources: [docker/.env.example:1-49](), [src/memos/__init__.py:3-5](), [pyproject.toml:38-52]()

---

## Setup Workflow

1. **Clone Repository**: `git clone https://github.com/MemTensor/MemOS.git`
2. **Install Dependencies**: `pip install -r ./docker/requirements.txt` [docker/requirements.txt:1-127]()
3. **Configure Environment**: Copy `docker/.env.example` to `.env` and set required variables [docker/.env.example:1-49]()
4. **Launch Services**: Run `docker compose up` from the `docker/` directory to start MemOS API, Neo4j, and Qdrant [docker/docker-compose.yml:1-71]()
5. **Verify Deployment**: Access the auto-generated API documentation at `http://localhost:8000/docs` [docker/Dockerfile:35]().

For detailed installation instructions, see [Installation](#2.1).

Sources: [docker/requirements.txt:1-127](), [docker/.env.example:1-49](), [docker/docker-compose.yml:1-71]()

---

## Basic Usage Patterns

### Using the Python SDK Directly

For programmatic usage within Python applications, the `MOS` class serves as the primary entry point [src/memos/__init__.py:7]().

```python
from memos import MOS, MOSConfig, GeneralMemCubeConfig

# Initialize MOS instance
config = MOSConfig()
mos = MOS(config=config)

# Create or load a memory cube
cube_config = GeneralMemCubeConfig(
    mem_cube_id="my-cube",
    owner_id="alice"
)
# Cube management and memory operations follow
```

The main classes exported from the package [src/memos/__init__.py:12-20]() are:
- `MOS`: Main memory operating system interface [src/memos/mem_os/main.py]().
- `MOSConfig`: System-level configuration.
- `GeneralMemCube`: Memory cube container for isolated knowledge [src/memos/mem_cube/general.py]().
- `GeneralMemCubeConfig`: Cube-level configuration.
- `GeneralScheduler`: Async task scheduler for background ingestion [src/memos/mem_scheduler/general_scheduler.py]().

For comprehensive usage examples, see [Your First Memory Operation](#2.3).

Sources: [src/memos/__init__.py:1-20](), [README.md:191-196]()

---

## Common Setup Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Neo4j connection refused** | Neo4j not started or wrong URI | Verify `NEO4J_URI` in `.env` matches the Bolt port (default 7687) [docker/.env.example:37]() |
| **LLM API errors** | Invalid API key or base URL | Verify `OPENAI_API_KEY` and `OPENAI_API_BASE` [docker/.env.example:6-8]() |
| **Import errors** | Missing optional dependencies | Run `pip install MemoryOS[all]` to include specialized drivers [pyproject.toml:118-145]() |
| **Task queue not moving** | Redis not configured | Set `DEFAULT_USE_REDIS_QUEUE=false` for sync mode if Redis is absent [docker/.env.example:44]() |

Sources: [docker/.env.example:1-49](), [pyproject.toml:69-145]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/cli.py](src/memos/cli.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This document covers the installation and initial setup of MemOS. It includes Cloud API access, Docker deployment, CLI-based deployment, and package installation for integration into Python projects.

---

## Overview

MemOS provides multiple deployment options to suit different use cases:

1.  **Cloud API** — Hosted service requiring only an API key.
2.  **Docker Deployment** — Containerized deployment with all dependencies (recommended for production self-hosted).
3.  **CLI Deployment** — Manual service startup via the `memos` command-line interface.
4.  **Package Integration** — Python package (`pip install MemoryOS`) for embedding in applications.

The following sections detail prerequisites, installation steps, and verification for each method.

---

## Prerequisites

### System Requirements

| Requirement | Specification |
| :--- | :--- |
| Python Version | 3.10, 3.11, 3.12, 3.13 |
| Operating System | Ubuntu, Windows, macOS |
| Build Tool | Poetry ≥ 2.0 (for development) |

**Sources:** [pyproject.toml:11-11](), [pyproject.toml:30-34](), [.github/workflows/python-tests.yml:30-40](), [pyproject.toml:168-168]()

### External Services (Self-Hosted Only)

MemOS self-hosted deployments require several backing services for memory persistence and processing.

**Service Dependency Graph**
Title: MemOS Service Dependency Graph
```mermaid
graph TB
    subgraph "MemOS_Core_Space"
        API["memos.api.server_api:app"]
        MOS["memos.mem_os.main:MOS"]
    end
    
    subgraph "Required_Storage_Backends"
        Neo4j["Neo4j (Graph DB)<br/>Port 7687"]
        Qdrant["Qdrant (Vector DB)<br/>Port 6333"]
    end
    
    subgraph "Optional_Components"
        Redis["Redis (Scheduler Queue)<br/>Port 6379"]
        Milvus["Milvus (Pref Memory)<br/>Port 19530"]
        MySQL["MySQL (User Mgmt)<br/>Port 3306"]
    end
    
    API --> MOS
    MOS --> Neo4j
    MOS --> Qdrant
    MOS -.-> Redis
    MOS -.-> Milvus
    MOS -.-> MySQL
```

**Dependency Matrix:**

| Service | Purpose | Required for | Default Port |
| :--- | :--- | :--- | :--- |
| **Neo4j** | Graph storage for memories | `tree-mem` | 7687 bolt / 7474 http |
| **Qdrant** | Vector similarity search | Default Vector Store | 6333 |
| **Milvus** | Preference memory storage | `pref-mem` | 19530 |
| **Redis** | Async task queue | `mem-scheduler` | 6379 |
| **MySQL** | User/session management | `mem-user` (SQLAlchemy) | 3306 |

**Sources:** [docker/docker-compose.yml:28-62](), [docker/requirements.txt:55-55](), [docker/requirements.txt:81-81](), [docker/requirements.txt:91-91](), [pyproject.toml:74-88](), [pyproject.toml:99-103]()

---

## Installation Method 1: Cloud API (Hosted)

The fastest way to use MemOS without infrastructure setup.

1.  **Obtain API Key**: Sign up on the [MemOS Dashboard](https://memos-dashboard.openmem.net/).
2.  **API Base**: `https://memos.memtensor.cn/api/openmem/v1`
3.  **Authentication**: Uses Token-based authentication in headers.

**Example Request:**
```python
import requests
headers = {"Authorization": "Token mpg-your-key", "Content-Type": "application/json"}
res = requests.post(f"{base}/search/memory", headers=headers, json={"query": "...", "user_id": "alice"})
```

**Sources:** [README.md:113-134](), [README_ZH.md:116-147]()

---

## Installation Method 2: Docker Deployment (Recommended)

Docker Compose orchestrates the FastAPI server along with Neo4j and Qdrant.

### Deployment Architecture
Title: Docker Deployment Entity Mapping
```mermaid
graph LR
    subgraph "Container_Space"
        MemosCont["memos-api-docker"]
        Neo4jCont["neo4j-docker"]
        QdrantCont["qdrant-docker"]
    end

    subgraph "Code_Entity_Space"
        Server["memos.api.server_api:app"]
        Config["docker/.env.example"]
        Reqs["docker/requirements.txt"]
    end

    MemosCont -- "Runs" --> Server
    MemosCont -- "Loads" --> Config
    MemosCont -- "Installs" --> Reqs
    Server -- "Connects (bolt)" --> Neo4jCont
    Server -- "Connects (http)" --> QdrantCont
```

### Step 1: Clone and Prepare
```bash
git clone https://github.com/MemTensor/MemOS.git
cd MemOS
cp docker/.env.example .env
```

### Step 2: Configure Environment
Edit `.env` to provide your LLM credentials. MemOS supports OpenAI-compatible APIs (like Alibaba Bailian DashScope).
```bash
# OpenAI API Key (or Bailian API_KEY)
OPENAI_API_KEY=your_api_key
OPENAI_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
MOS_CHAT_MODEL=qwen3-max

# Backend Selection
NEO4J_BACKEND=neo4j-community
MOS_EMBEDDER_BACKEND=universal_api
```
**Sources:** [docker/.env.example:5-10](), [README.md:159-166](), [README_ZH.md:159-166]()

### Step 3: Launch
```bash
cd docker
docker compose up -d
```
The Docker setup installs dependencies from `docker/requirements.txt` and exposes the API on port 8000.

**Sources:** [README.md:164-166](), [docker/requirements.txt:1-127]()

---

## Installation Method 3: CLI & Dependency Management

For developers wanting to run MemOS natively or extend the codebase.

### Step 1: Install via Poetry
MemOS uses Poetry for dependency management. The project defines several optional dependency groups.

```bash
# Install all dependencies including dev, test, and all storage extras
poetry install --all-extras --with dev,test,eval
```

**Optional Dependency Groups:**

| Group | Purpose | Key Packages |
| :--- | :--- | :--- |
| `tree-mem` | Graph-based memory | `neo4j`, `schedule` |
| `mem-scheduler` | Async task processing | `redis`, `pika` |
| `mem-reader` | Multi-modal file parsing | `chonkie`, `markitdown` |
| `pref-mem` | Preference learning | `pymilvus`, `datasketch` |

**Sources:** [pyproject.toml:73-113](), [pyproject.toml:171-188](), [README.md:172-179]()

### Step 2: CLI Usage
The package provides a command-line entry point `memos`.

```bash
# Entry point defined in pyproject.toml
memos --help
```

**Sources:** [pyproject.toml:63-64](), [src/memos/cli.py:1-5]()

---

## Installation Method 4: Package Integration

To use MemOS as a library within your own Python application.

### Installation
```bash
pip install MemoryOS[all]
```

### Initialization
The system is initialized by configuring the `MOS` orchestrator or `GeneralMemCube`.

```python
from memos import MOS, GeneralMemCube, MOSConfig

# MOS is the main entry point for orchestration
mos = MOS(config=MOSConfig())
```

**Key Implementation Classes:**
- `MOS`: The main orchestration engine defined in `memos.mem_os.main`.
- `GeneralMemCube`: The container for isolated memory segments.
- `GeneralScheduler`: Handles asynchronous memory tasks.

**Sources:** [src/memos/__init__.py:1-20](), [pyproject.toml:6-7]()

---

## Verification and Testing

### Running Unit Tests
MemOS includes a comprehensive test suite using `pytest`.

```bash
# Run all tests with coverage
poetry run pytest tests --cov=src/memos --cov-report=term-missing
```

The CI pipeline requires a minimum coverage of 28% to pass.

**Sources:** [pyproject.toml:214-220](), [.github/workflows/python-tests.yml:105-112]()

### Health Check
Verify the running API:
```bash
curl http://localhost:8000/product/health
```

**Sources:** [README.md:168-168](), [README_ZH.md:168-168]()

---

# Page: Configuration Quick Start

# Configuration Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page explains how to configure MemOS components through environment variables, configuration files, and Nacos integration to get your system operational quickly.

## Configuration Overview

MemOS uses a hierarchical configuration system that loads settings from environment variables (via `.env` files), with optional dynamic updates from Nacos. The configuration system provides typed access to these settings, which are then consumed by various factory classes to instantiate runtime components.

### Configuration Flow and Code Entities

The following diagram bridges the natural language configuration concepts to the specific code entities responsible for processing them.

```mermaid
graph TB
    subgraph "Input_Space"
        EnvFile[".env File"]
        NacosServer["Nacos Config Server"]
    end

    subgraph "Processing_Space_(Code_Entities)"
        LoadDotEnv["load_dotenv()<br/>api/config.py:26"]
        NacosMgr["NacosConfigManager<br/>api/config.py:96"]
        UpdateEnv["_update_env_from_dict()<br/>api/config.py:31"]
        GetConfig["get_config_value()<br/>api/config.py:73"]
    end

    subgraph "Factory_Space_(Code_Entities)"
        LLMFactory["LLMFactory<br/>llms/factory.py:17"]
        LLMConfigFactory["LLMConfigFactory<br/>configs/llm.py:143"]
        GraphFactory["GraphDBConfigFactory<br/>configs/graph_db.py"]
        VectorFactory["VectorDBConfigFactory<br/>configs/vec_db.py"]
    end

    EnvFile --> LoadDotEnv
    LoadDotEnv --> GetConfig
    NacosServer --> NacosMgr
    NacosMgr --> UpdateEnv
    UpdateEnv --> GetConfig
    
    GetConfig -- "Config Dict" --> LLMConfigFactory
    LLMConfigFactory -- "Config Object" --> LLMFactory
    GetConfig -- "Config Dict" --> GraphFactory
    GetConfig -- "Config Dict" --> VectorFactory
```
**Sources:** [src/memos/api/config.py:26-31](), [src/memos/api/config.py:73-96](), [src/memos/api/config.py:143-175]()

---

## Essential Environment Variables

MemOS relies on several core environment variables to initialize its memory cubes and orchestration layer. These are managed via `os.getenv` and can be built into specific component configs.

### Core Runtime Variables
| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `NEO4J_BACKEND` | Graph storage type: `neo4j`, `neo4j-community`, `polardb`, or `postgres` | [docker/.env.example:35]() |
| `NACOS_ENABLE_WATCH` | Toggle for dynamic configuration polling | [src/memos/api/config.py:180]() |
| `NACOS_SERVER_ADDR` | Address of the Nacos configuration server | [src/memos/api/config.py:199]() |
| `CHAT_MODEL_LIST` | JSON string defining available chat models and their backends | [docker/.env.example:49]() |

### LLM and Embedding Providers
| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `OPENAI_API_KEY` | Primary API key for OpenAI-compatible backends | [docker/.env.example:6]() |
| `OPENAI_API_BASE` | Base URL for OpenAI-compatible APIs | [docker/.env.example:8]() |
| `MOS_EMBEDDER_BACKEND` | Configure embedding backend (e.g., `ollama`, `universal_api`) | [docker/.env.example:23]() |
| `EMBEDDING_DIMENSION` | Dimension of vector embeddings (e.g., 1024, 1536) | [docker/.env.example:29]() |

**Sources:** [src/memos/api/config.py:180-205](), [docker/.env.example:1-49]()

---

## Nacos Integration

The `NacosConfigManager` allows for dynamic configuration updates without restarting the service. It polls the Nacos server and updates `os.environ` in real-time.

### Nacos Data Flow
```mermaid
sequenceDiagram
    participant N as Nacos Server
    participant M as NacosConfigManager<br/>(api/config.py:96)
    participant E as os.environ
    participant L as Logger<br/>(api/config.py:28)

    M->>N: init() request (Auth via AK/SK)
    N-->>M: Properties Content (KEY=VALUE)
    M->>M: parse_properties()
    loop For each key-value
        M->>E: Update environment
        alt Sensitive Key (PASSWORD/KEY/TOKEN/SK)
            M->>L: Log masked update (***)
        else Normal Key
            M->>L: Log "Nacos config update: K=V"
        end
    end
```
**Sources:** [src/memos/api/config.py:96-230](), [src/memos/api/config.py:31-59]()

### Key Implementation Details
- **Parsing:** `parse_properties` handles comments (`#`) and performs type inference for `bool`, `int`, and `float` using regex patterns like `_INTEGER_PATTERN` and `_FLOAT_PATTERN` [src/memos/api/config.py:114-170]().
- **Watching:** If `NACOS_ENABLE_WATCH` is true, a `ContextThread` is spawned to poll the server at intervals defined by `NACOS_WATCH_INTERVAL` [src/memos/api/config.py:179-196]().
- **Security:** The `_sign` method implements HMAC-SHA1 signatures using the `SK` (Secret Key) and `namespace` for secure communication with Nacos [src/memos/api/config.py:108-111]().

---

## Database Backend Configuration

MemOS supports multiple graph database backends, each with specific configuration requirements handled by the `GraphStoreFactory`.

### Backend Comparison
| Backend | Class | Key Feature | Code Reference |
| :--- | :--- | :--- | :--- |
| `neo4j` | `Neo4jGraphDB` | Native vector search (Enterprise >= 5.18) | [src/memos/graph_dbs/neo4j.py:99]() |
| `neo4j-community` | `Neo4jCommunityGraphDB` | External VecDB integration via `VecDBFactory` | [src/memos/graph_dbs/neo4j_community.py:22]() |
| `polardb` | `PolarDBGraphDB` | Apache AGE extension with lightweight vector search | [src/memos/graph_dbs/polardb.py:125]() |
| `postgres` | `PostgresGraphDB` | Standard PostgreSQL with `pgvector` extension | [src/memos/graph_dbs/postgres.py:8]() |

### Multi-Tenancy Modes
Both Neo4j and PolarDB implementations support two multi-tenancy patterns:
1. **Dedicated Database Mode (`use_multi_db = True`)**: Each tenant uses a separate physical database [src/memos/graph_dbs/neo4j.py:114-118](), [src/memos/graph_dbs/polardb.py:139-143]().
2. **Shared Database Mode (`use_multi_db = False`)**: Tenants share a database; data is isolated at the node level using a `user_name` property [src/memos/graph_dbs/neo4j.py:120-125](), [src/memos/graph_dbs/polardb.py:145-151]().

**Sources:** [src/memos/graph_dbs/neo4j.py:99-138](), [src/memos/graph_dbs/neo4j_community.py:33-40](), [src/memos/graph_dbs/polardb.py:125-186](), [src/memos/graph_dbs/factory.py:14-19]()

---

## LLM and Embedder Factory Patterns

The system uses factory patterns to instantiate LLM and Vector DB clients based on the provided configurations.

### Graph Store Factory Mapping
```mermaid
graph LR
    subgraph "Factory_Logic"
        F["GraphStoreFactory<br/>graph_dbs/factory.py"]
        FC["backend_to_class<br/>mapping"]
    end

    F --> FC
    FC --> Neo4j["Neo4jGraphDB"]
    FC --> Neo4jComm["Neo4jCommunityGraphDB"]
    FC --> Polar["PolarDBGraphDB"]
    FC --> PG["PostgresGraphDB"]
```
**Sources:** [src/memos/graph_dbs/factory.py:11-27]()

### Vector Search Implementation
- **PolarDB**: Utilizes `ag_catalog.agtype_access_operator` to access properties in Apache AGE and supports `supports_lightweight_vector_search` [src/memos/graph_dbs/polardb.py:24-33](), [src/memos/graph_dbs/polardb.py:128]().
- **Neo4j Community**: Since it lacks native vector indices, it delegates vector operations to an external `vec_db` initialized via `VecDBFactory` [src/memos/graph_dbs/neo4j_community.py:36-37]().
- **Metadata Normalization**: All backends use `_prepare_node_metadata` to ensure `created_at` and `updated_at` timestamps are present in ISO 8601 format [src/memos/graph_dbs/neo4j.py:23-45](), [src/memos/graph_dbs/polardb.py:54-72]().

**Sources:** [src/memos/graph_dbs/neo4j.py:23-45](), [src/memos/graph_dbs/neo4j_community.py:33-40](), [src/memos/graph_dbs/polardb.py:24-72]()

---

# Page: Your First Memory Operation

# Your First Memory Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



This page provides a practical walkthrough of the core memory operations in MemOS: **adding memories**, **searching memories**, and **chatting with memory-augmented context**. By the end of this guide, you will understand how to interact with the MemOS API to store, retrieve, and leverage memories in your applications.

**Prerequisites**: Before proceeding, ensure you have completed [Installation](2.1) and [Configuration Quick Start](2.2). You should have a running MemOS instance and valid user credentials (`user_id` and `mem_cube_id`).

For information about the underlying architecture, see [Overall Architecture](4.1). For comprehensive API documentation, see [REST API Endpoints](5.1).

---

## Core Memory Operations Overview

MemOS provides three primary operations for working with memories via the `MOS` (Memory Operating System) orchestration layer, which inherits from `MOSCore` [src/memos/mem_os/main.py:24-28]().

| Operation | Endpoint | Purpose | Handler Class |
|-----------|----------|---------|---------------|
| **Add** | `POST /product/add` | Store new memories from messages, documents, or content | `AddHandler` |
| **Search** | `POST /product/search` | Retrieve relevant memories based on a query | `SearchHandler` |
| **Chat** | `POST /product/chat/complete` | Generate responses augmented with retrieved memories | `ChatHandler` |

### System to Code Entity Mapping: API Flow

The following diagram maps the logical API operations to the specific code entities in the `memos.api` package and the core orchestration layer.

**Diagram: API Entity Mapping**
```mermaid
flowchart TD
    subgraph "Request_Models_[memos.api.product_models]"
        ADD_REQ["APIADDRequest"]
        SEARCH_REQ["APISearchRequest"]
        CHAT_REQ["ChatRequest"]
    end

    subgraph "API_Router_[memos.api.routers.server_router]"
        SRV_ROUTER["server_router.py"]
    end

    subgraph "Logic_Handlers_[memos.api.handlers]"
        H_ADD["AddHandler"]
        H_SEARCH["SearchHandler"]
        H_CHAT["ChatHandler"]
    end

    subgraph "Core_OS_[memos.mem_os]"
        M_MAIN["MOS"]
        M_CORE["MOSCore"]
    end

    ADD_REQ --> SRV_ROUTER
    SEARCH_REQ --> SRV_ROUTER
    CHAT_REQ --> SRV_ROUTER

    SRV_ROUTER -- "add_memories" --> H_ADD
    SRV_ROUTER -- "search_memories" --> H_SEARCH
    SRV_ROUTER -- "handle_chat" --> H_CHAT

    H_ADD --> M_MAIN
    H_SEARCH --> M_MAIN
    H_CHAT --> M_MAIN
    M_MAIN -- "Inherits" --> M_CORE
```
**Sources:** [src/memos/mem_os/main.py:24-28](), [src/memos/mem_os/core.py:38-43](), [src/memos/api/routers/server_router.py:68-135]()

---

## Operation 1: Adding Your First Memory

The `/product/add` endpoint (handled by `AddHandler`) stores memories from various input types including text messages, documents, or raw content [src/memos/api/routers/server_router.py:127-135]().

### Basic Add Request
The simplest memory addition requires a `user_id`, `mem_cube_id`, and `memory_content` (or `messages`). MemOS supports both simple strings and structured chat history [src/memos/api/product_models.py:58-64]().

```python
import requests

data = {
    "user_id": "test_user_001",
    "mem_cube_id": "default_cube_uuid",
    "memory_content": "I like playing football.",
    "async_mode": "sync"
}

response = requests.post("http://localhost:8001/product/add", json=data)
print(response.json())
```
**Sources:** [src/memos/api/product_models.py:58-64](), [src/memos/multi_mem_cube/single_cube.py:59-86]()

### Async vs Sync Processing
MemOS uses a background processing pipeline via the `OptimizedScheduler` or `GeneralScheduler` [src/memos/mem_os/core.py:111-139](). When `async_mode` is set to `"async"`, the request is queued as a `ScheduleMessageItem` with the `ADD_TASK_LABEL` [src/memos/multi_mem_cube/single_cube.py:141-153]().

**Diagram: Memory Ingestion Data Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant AH as AddHandler
    participant SCV as SingleCubeView [memos.multi_mem_cube.single_cube]
    participant SCHED as OptimizedScheduler [memos.mem_scheduler]
    participant DB as GraphDB [memos.graph_dbs]

    C->>AH: POST /product/add (async_mode="async")
    AH->>SCV: add_memories()
    SCV->>SCHED: submit_messages(ADD_TASK_LABEL)
    SCHED->>DB: Background Persistence
    SCV-->>AH: Return task metadata
    AH-->>C: 200 OK (status: "queued")
```
**Sources:** [src/memos/multi_mem_cube/single_cube.py:59-86](), [src/memos/mem_os/core.py:111-139](), [src/memos/mem_scheduler/schemas/task_schemas.py:19-25]()

---

## Operation 2: Searching Memories

The `/product/search` endpoint retrieves relevant memories using hybrid search strategies across configured `GeneralMemCube` instances [src/memos/api/routers/server_router.py:111-119]().

### Basic Search Request
The `SearchHandler` processes requests and builds a `MemCubeView` (either `SingleCubeView` or `CompositeCubeView`) to execute the search [src/memos/api/handlers/search_handler.py:69-96]().

```python
data = {
    "query": "What sports do I like?",
    "user_id": "test_user_001",
    "readable_cube_ids": ["default_cube_uuid"],
    "top_k": 5,
    "mode": "fast"
}

response = requests.post("http://localhost:8001/product/search", json=data)
```
**Sources:** [src/memos/api/product_models.py:136-174](), [src/memos/api/handlers/search_handler.py:69-85]()

### Search Logic and Retrieval
The `Searcher` class coordinates the retrieval process using a `GraphMemoryRetriever` [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-69](). Retrieval typically involves:
1. **Graph Recall**: Structured lookup based on parsed task goals [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:132-139]().
2. **Vector Recall**: Semantic similarity search using query embeddings [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:141-149]().
3. **Reranking**: Using `BaseReranker` to refine result relevance [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:59-91]()

---

## Operation 3: Chat with Memory

The `chat` method in the `MOS` class provides an enhanced interface with optional **Chain of Thought (CoT)** enhancement [src/memos/mem_os/main.py:108-130]().

### Chat Processing Logic
The `MOS` chat flow orchestrates:
1. **Query Rewriting**: Clarifies the user query using `QUERY_REWRITING_PROMPT` [src/memos/mem_os/core.py:31]().
2. **CoT Decomposition**: If `PRO_MODE` is enabled, complex queries are decomposed using `COT_DECOMPOSE_PROMPT` [src/memos/mem_os/main.py:15-18](), [src/memos/mem_os/main.py:157-162]().
3. **Memory Retrieval**: Searches accessible cubes for relevant context [src/memos/mem_os/main.py:146-150]().
4. **Response Generation**: Uses the `chat_llm` configured via `LLMFactory` [src/memos/mem_os/core.py:49]().

**Sources:** [src/memos/mem_os/main.py:108-161](), [src/memos/mem_os/core.py:49-51]()

---

## Memory Management and Inspection

You can inspect the state of your memory cubes using the dashboard or specific retrieval handlers.

### Getting All Memories as a Tree
The `handle_get_all_memories` function retrieves memories and converts them into a hierarchical tree structure for visualization, categorizing them into `WorkingMemory`, `LongTermMemory`, and `UserMemory` [src/memos/api/handlers/memory_handler.py:31-73]().

### Single Memory Retrieval
Individual memories can be retrieved by ID using `handle_get_memory`, which interacts with the `NaiveMemCube`'s `text_mem` component [src/memos/api/handlers/memory_handler.py:163-191]().

### Scheduler Status
Memory operations like `MEM_READ_TASK_LABEL` and `ADD_TASK_LABEL` can be tracked via the `TaskStatusTracker` [src/memos/api/routers/server_router.py:102](). This allows clients to monitor the progress of background memory consolidation and extraction [src/memos/mem_scheduler/schemas/task_schemas.py:19-25]().

**Sources:** [src/memos/api/handlers/memory_handler.py:31-82](), [src/memos/api/routers/server_router.py:98-104]()

---

## Next Steps
- **[Memory Types and Taxonomy](3.1)**: Learn about the hierarchical structure of memories.
- **[Memory Cubes](3.2)**: Understand how `GeneralMemCube` handles isolation and sharing [src/memos/mem_os/core.py:14-15]().
- **[Memory Scheduling System](4.6)**: Deep dive into `GeneralScheduler` and async task processing [src/memos/mem_os/core.py:111-139]().

**Sources:** [src/memos/mem_os/main.py:79-106](), [src/memos/api/product_models.py:1-26]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This document explains the fundamental concepts and building blocks of MemOS. Understanding these concepts is essential for working with the system, whether you are using it as an end-user, integrating it into an application, or extending its functionality.

This page covers the conceptual framework and high-level architecture. For specific implementation details:
- [Memory Types and Taxonomy](#3.1) — Document memory type hierarchy: WorkingMemory, LongTermMemory, UserMemory, ToolMemory, SkillMemory, PreferenceMemory, etc.
- [Memory Cubes](#3.2) — Explain GeneralMemCube architecture, composition, isolation, and multi-cube access patterns.
- [MOS Architecture](#3.3) — Describe MOS, MOSCore, and MOSProduct classes, their relationships, and the orchestration layer.
- [Multi-Tenancy and User Management](#3.4) — Explain user isolation, cube access control, UserManager, and LRU instance caching.

---

## Memory as a First-Class Concept

MemOS treats memory as a first-class abstraction, similar to how an operating system treats files and processes [README.md:41-43](). The system provides multiple memory types, each optimized for different use cases and access patterns. All memories are strongly typed, versioned, and managed through a unified interface.

### Memory Type Hierarchy

```mermaid
graph TB
    BaseMemory["BaseMemory<br/>(Abstract Base)"]
    
    subgraph "Textual Memories"
        TextMem["TextualMemory<br/>(BaseTextMemory)"]
        TreeText["TreeTextMemory<br/>(tree_text_memory/)"]
        PrefText["PreferenceTextMemory<br/>(prefer_text_memory/)"]
    end
    
    subgraph "Activation Memories"
        ActMem["ActivationMemory<br/>(KV Cache)"]
        KVCache["ActivationMemoryItem<br/>(activation/item.py)"]
    end
    
    subgraph "Parametric Memories"
        ParaMem["ParametricMemory<br/>(LoRA Adapters)"]
        LoRAMem["ParametricMemoryItem<br/>(parametric/item.py)"]
    end
    
    BaseMemory --> TextMem
    BaseMemory --> ActMem
    BaseMemory --> ParaMem
    
    TextMem --> TreeText
    TextMem --> PrefText
    
    ActMem --> KVCache
    ParaMem --> LoRAMem
    
    classDef abstract fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef concrete fill:#fff,stroke:#333,stroke-width:1px
    
    class BaseMemory,TextMem,ActMem,ParaMem abstract
    class TreeText,PrefText,KVCache,LoRAMem concrete
```
**Sources:** [src/memos/memories/textual/item.py:94-161](), [src/memos/memories/textual/item.py:27-29](), [src/memos/mem_os/core.py:27-29]()

---

## Memory Types

MemOS provides several primary memory types, each serving distinct purposes in the memory lifecycle. For details, see [Memory Types and Taxonomy](#3.1).

### Textual Memory
Stores explicit, human-readable knowledge. Memories are captured in `TextualMemoryItem` objects, which include comprehensive metadata like `user_id`, `session_id`, and `source` [src/memos/memories/textual/item.py:94-152](). It supports tracking memory provenance via `SourceMessage` [src/memos/memories/textual/item.py:16-46]().

### Preference Memory
A specialized textual memory for user inclinations. It is implemented in the `prefer_text_memory` module and is often extracted from conversation history to capture user-specific nuances [src/memos/mem_os/core.py:23](), [pyproject.toml:100-104]().

### Memory Evolution and Archiving
Memories in MemOS are not static. When a memory is updated due to conflict or duplication, the previous version is preserved in an `ArchivedTextualMemory` object within the node's history [src/memos/memories/textual/item.py:49-92](). The system supports feedback-driven retrieval and refinement over time [README.md:51]().

---

## Memory Cubes

A **MemCube** is an isolated container that groups related memories together. It is the unit of storage and portability in MemOS. For details, see [Memory Cubes](#3.2).

### GeneralMemCube Architecture
The `GeneralMemCube` acts as a composite object managing different memory instances [src/memos/mem_cube/general.py](). It provides isolation between users and topics and is configured via `GeneralMemCubeConfig` [src/memos/__init__.py:3-6]().

```mermaid
graph TB
    subgraph "GeneralMemCube [GeneralMemCube]"
        CubeConfig["GeneralMemCubeConfig<br/>(configs/mem_cube.py)"]
        
        TextMem["text_mem: BaseTextMemory"]
        ActMem["act_mem: ActivationMemory"]
        ParaMem["para_mem: ParametricMemory"]
    end
    
    CubeConfig --> TextMem
    CubeConfig --> ActMem
    CubeConfig --> ParaMem
```
**Sources:** [src/memos/mem_cube/general.py](), [src/memos/__init__.py:3-6](), [src/memos/mem_os/main.py:13]()

---

## MOS: Memory Operating System

The **Memory Operating System (MOS)** is the central orchestration layer that unifies memory storage, retrieval, and management [README.md:41-43](). For details, see [MOS Architecture](#3.3).

### Class Hierarchy and Roles
- **MOSCore**: The base engine managing multiple `MemCube` objects and their operations [src/memos/mem_os/core.py:38-43]().
- **MOS**: Inherits from `MOSCore`, providing high-level features like Chain-of-Thought (CoT) enhancement and automatic configuration [src/memos/mem_os/main.py:24-30]().
- **GeneralScheduler**: Manages asynchronous ingestion of memories via task labels like `ADD_TASK_LABEL` and `MEM_READ_TASK_LABEL` [src/memos/mem_os/core.py:16-25](), [pyproject.toml:80-84]().

```mermaid
graph TD
    subgraph "Orchestration Layer"
        MOSCore["MOSCore [memos.mem_os.core.MOSCore]"]
        MOS["MOS [memos.mem_os.main.MOS]"]
    end

    subgraph "Components"
        Scheduler["GeneralScheduler [memos.mem_scheduler.general_scheduler.GeneralScheduler]"]
        Cube["GeneralMemCube [memos.mem_cube.general.GeneralMemCube]"]
        Reader["MemReader [memos.mem_reader.factory.MemReaderFactory]"]
    end

    MOS -- "Inherits" --> MOSCore
    MOSCore --> Scheduler
    MOSCore --> Cube
    MOSCore --> Reader
```
**Sources:** [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-48](), [src/memos/__init__.py:7-9]()

---

## Multi-Tenancy and User Management

MemOS is designed for multi-user environments where users and their knowledge bases are isolated. For details, see [Multi-Tenancy and User Management](#3.4).

### User Isolation and Sharing
MemOS supports multi-agent memory sharing and management via `user_id` and `session_id` [src/memos/mem_os/core.py:46-48](). The `UserManager` class handles user validation and access control for cubes [src/memos/mem_os/core.py:59-68](), [tests/mem_os/test_memos_core.py:71-90]().

### Memory Consolidation (Dream System)
The system includes a consolidation mechanism referred to as the "Dream" system, which handles long-term memory maintenance and optimization. It is registered as a plugin `CommunityDreamPlugin` [pyproject.toml:66-67]().

### Search and Retrieval
The retrieval system supports multiple modes, including `fast` and `fine` paths [tests/memories/textual/test_tree_searcher.py:41-128](). The `Searcher` class coordinates between `task_goal_parser`, `graph_retriever`, and `reasoner` to provide context-aware results [tests/memories/textual/test_tree_searcher.py:17-24]().

**Sources:** [src/memos/mem_os/core.py:45-68](), [pyproject.toml:66-67](), [tests/memories/textual/test_tree_searcher.py:6-24]()

---

# Page: Memory Types and Taxonomy

# Memory Types and Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/core_memories/general_textual_memory.py](examples/core_memories/general_textual_memory.py)
- [examples/core_memories/naive_textual_memory.py](examples/core_memories/naive_textual_memory.py)
- [src/memos/llms/hf.py](src/memos/llms/hf.py)
- [src/memos/memories/activation/kv.py](src/memos/memories/activation/kv.py)
- [src/memos/memories/textual/base.py](src/memos/memories/textual/base.py)
- [src/memos/memories/textual/general.py](src/memos/memories/textual/general.py)
- [src/memos/memories/textual/item.py](src/memos/memories/textual/item.py)
- [src/memos/memories/textual/naive.py](src/memos/memories/textual/naive.py)
- [src/memos/memories/textual/prefer_text_memory/adder.py](src/memos/memories/textual/prefer_text_memory/adder.py)
- [src/memos/memories/textual/prefer_text_memory/extractor.py](src/memos/memories/textual/prefer_text_memory/extractor.py)
- [src/memos/memories/textual/prefer_text_memory/retrievers.py](src/memos/memories/textual/prefer_text_memory/retrievers.py)
- [src/memos/memories/textual/tree_text_memory/organize/handler.py](src/memos/memories/textual/tree_text_memory/organize/handler.py)
- [src/memos/templates/instruction_completion.py](src/memos/templates/instruction_completion.py)
- [src/memos/templates/prefer_complete_prompt.py](src/memos/templates/prefer_complete_prompt.py)
- [tests/llms/test_hf.py](tests/llms/test_hf.py)
- [tests/memories/textual/test_general.py](tests/memories/textual/test_general.py)
- [tests/test_hello_world.py](tests/test_hello_world.py)

</details>



MemOS implements a hierarchical memory taxonomy with three core memory types: **Textual Memory**, **Activation Memory**, and **Parametric Memory**. Textual memory is further divided into multiple specialized scopes for different information categories. This page documents the complete memory type hierarchy, their purposes, and implementation details.

For information about MemCubes that contain and manage these memory types, see page 3.2. For storage backend implementations, see page 8.1.

## Overview of Memory Taxonomy

MemOS organizes memories into a three-tier hierarchy:

1.  **Core Memory Types**: The fundamental categories (Textual, Activation, Parametric).
2.  **Memory Scopes**: Specialized categories within Textual Memory (Working, LongTerm, User, Tool, Skill, Preference, RawFile, Outer) [src/memos/memories/textual/item.py:166-175]().
3.  **Memory Implementations**: Backend-specific implementations (general_text, preference_text, naive_text) [src/memos/memories/textual/general.py:24-26]().

**Memory Type Taxonomy Diagram**

```mermaid
graph TB
    subgraph CoreTypes["Core Memory Types"]
        TextMem["TextualMemory (text_mem)"]
        ActMem["ActivationMemory (act_mem)"]
        ParaMem["ParametricMemory (param_mem/para_mem)"]
    end
    
    subgraph TextualScopes["Textual Memory Scopes"]
        WorkingMem["WorkingMemory<br/>Recent context"]
        LongTermMem["LongTermMemory<br/>Persistent knowledge"]
        UserMem["UserMemory<br/>User profiles"]
        ToolSchemaMem["ToolSchemaMemory<br/>API definitions"]
        ToolTrajMem["ToolTrajectoryMemory<br/>Execution history"]
        SkillMem["SkillMemory<br/>Procedural skills"]
        PrefMem["PreferenceMemory<br/>Explicit/implicit"]
        RawFileMem["RawFileMemory<br/>Doc chunks"]
        OuterMem["OuterMemory<br/>Internet content"]
    end
    
    subgraph Implementations["Code Entities"]
        GeneralText["GeneralTextMemory<br/>(Vector only)"]
        PrefText["PreferenceTextMemory<br/>(Multi-stage extraction)"]
        NaiveText["NaiveTextMemory<br/>(Simple storage)"]
        KVCache["KVCacheMemory<br/>(Pickle/vLLM)"]
        LoRAMem["LoRAMemory<br/>(Adapter files)"]
        TreeText["TreeTextMemory<br/>(Graph-based)"]
    end
    
    TextMem --> WorkingMem
    TextMem --> LongTermMem
    TextMem --> UserMem
    TextMem --> ToolSchemaMem
    TextMem --> ToolTrajMem
    TextMem --> SkillMem
    TextMem --> PrefMem
    TextMem --> RawFileMem
    TextMem --> OuterMem
    
    TextMem -.impl.-> GeneralText
    TextMem -.impl.-> PrefText
    TextMem -.impl.-> NaiveText
    TextMem -.impl.-> TreeText
    
    ActMem -.impl.-> KVCache
    ParaMem -.impl.-> LoRAMem
```

Sources: [src/memos/memories/textual/item.py:166-175](), [src/memos/memories/textual/general.py:24-36]()

## Core Memory Types

### Textual Memory (`text_mem`)

Textual Memory stores unstructured and semi-structured text information. It is the primary memory type and supports multiple specialized scopes.

**Key Characteristics:**
- **Storage**: Vector databases like `QdrantVecDB` or `MilvusVecDB` [src/memos/memories/textual/general.py:35]().
- **Item type**: `TextualMemoryItem` which encapsulates the memory content and metadata [src/memos/memories/textual/item.py:163-176]().
- **Extraction**: Handled by LLM-driven components like `GeneralTextMemory.extract` using prompts like `SIMPLE_STRUCT_MEM_READER_PROMPT` [src/memos/memories/textual/general.py:45-79](), [src/memos/templates/mem_reader_prompts.py:15]().

Sources: [src/memos/memories/textual/general.py:24-36](), [src/memos/memories/textual/item.py:163-176]()

### Activation Memory (`act_mem`)

Activation Memory caches transformer key-value (KV) states from LLM inference to accelerate repeated context processing.

**Implementation: KVCacheMemory**
- **Purpose**: Stores and retrieves `KVCacheItem` objects containing `DynamicCache` tensors [src/memos/memories/activation/kv.py:17-20]().
- **Persistence**: Dumps caches to disk using `pickle` [src/memos/memories/activation/kv.py:183-199]().
- **Operations**: Supports merging multiple caches via `_concat_caches` for layered context reconstruction [src/memos/memories/activation/kv.py:200-210]().

Sources: [src/memos/memories/activation/kv.py:16-210]()

### Parametric Memory (`param_mem` / `para_mem`)

Parametric Memory stores model adaptation parameters such as LoRA weights for personalized model behavior.

## Textual Memory Scopes

Textual memory is organized into specialized scopes, indicated by the `type` field in metadata [src/memos/memories/textual/item.py:133]().

| Scope | Description | Code Implementation |
| :--- | :--- | :--- |
| **WorkingMemory** | Recent conversation context with high access frequency. | Managed by `GeneralTextMemory` [src/memos/memories/textual/general.py:24]() |
| **PreferenceMemory** | Explicit and implicit user inclinations extracted from behavior. | `NaiveExtractor` & `NaiveAdder` [src/memos/memories/textual/prefer_text_memory/extractor.py:43]() |
| **LongTermMemory** | Persistent factual knowledge retained indefinitely. | `GeneralTextMemory` or `TreeTextMemory` [src/memos/memories/textual/general.py:24]() |

Sources: [src/memos/memories/textual/item.py:166-175]()

## Preference Memory System

The Preference Memory system is a specialized pipeline for managing user inclinations, distinguishing between what a user says (**explicit**) and what a user implies (**implicit**).

**Preference Data Flow Diagram**

```mermaid
sequenceDiagram
    participant U as "MessageList (qa_pair)"
    participant E as "NaiveExtractor"
    participant L as "LLM (OpenAILLM/OllamaLLM)"
    participant A as "NaiveAdder"
    participant V as "BaseVecDB (Milvus/Qdrant)"
    
    U->>E: extract(messages, type, info)
    E->>L: generate(NAIVE_EXPLICIT_PREFERENCE_EXTRACT_PROMPT)
    L-->>E: JSON list of explicit preferences
    E->>L: generate(NAIVE_IMPLICIT_PREFERENCE_EXTRACT_PROMPT)
    L-->>E: JSON list of implicit preferences
    E->>A: add(memories)
    A->>A: _judge_dup_with_text_mem()
    A->>V: add(vec_db_items)
```

### Key Components:
- **`NaiveExtractor`**: Uses LLM prompts to extract `explicit_preference` (direct statements) and `implicit_preference` (inferred patterns) [src/memos/memories/textual/prefer_text_memory/extractor.py:43-116]().
- **`NaiveAdder`**: Handles deduplication. It can check if a preference already exists in general textual memory via `_judge_dup_with_text_mem` to avoid redundancy [src/memos/memories/textual/prefer_text_memory/adder.py:86-122]().
- **`NaiveRetriever`**: Performs parallel searches for explicit and implicit preferences using `ContextThreadPoolExecutor`, then applies reranking [src/memos/memories/textual/prefer_text_memory/retrievers.py:99-183]().
- **`instruct_completion`**: A utility that converts retrieved preferences into natural language instructions for the LLM prompt [src/memos/templates/instruction_completion.py:7-66]().

Sources: [src/memos/memories/textual/prefer_text_memory/extractor.py:43-116](), [src/memos/memories/textual/prefer_text_memory/adder.py:86-122](), [src/memos/memories/textual/prefer_text_memory/retrievers.py:99-183](), [src/memos/templates/prefer_complete_prompt.py:1-106]()

## Tree and Graph Memory

For complex knowledge structures, MemOS utilizes `TreeTextMemory` (implemented via `Neo4jGraphDB`).

### Conflict Detection and Resolution
- **`NodeHandler.detect`**: Uses embedding similarity (threshold 0.8) and the `MEMORY_RELATION_DETECTOR_PROMPT` to find `contradictory` or `redundant` nodes [src/memos/memories/textual/tree_text_memory/organize/handler.py:22-74]().
- **`NodeHandler.resolve`**: Fuses conflicting memories using `MEMORY_RELATION_RESOLVER_PROMPT`. If fusion fails, it performs a `_hard_update` by keeping the newer timestamp [src/memos/memories/textual/tree_text_memory/organize/handler.py:76-150]().

Sources: [src/memos/memories/textual/tree_text_memory/organize/handler.py:22-150]()

## Memory Metadata and Lifecycle

Memories are tracked using a sophisticated metadata structure that supports versioning and archiving.

### `TextualMemoryMetadata`
Foundational metadata for all text items [src/memos/memories/textual/item.py:94]():
- **`status`**: `activated`, `resolving`, `archived`, or `deleted` [src/memos/memories/textual/item.py:109-112]().
- **`is_fast`**: Boolean indicating if the memory was created in "fast mode" (raw/unedited) [src/memos/memories/textual/item.py:113-116]().
- **`history`**: A list of `ArchivedTextualMemory` objects preserving previous versions [src/memos/memories/textual/item.py:125-128]().
- **`source`**: Origin of the memory, such as `conversation`, `web`, `file`, or `system` [src/memos/memories/textual/item.py:139-141]().

### `ArchivedTextualMemory`
When a memory is updated (due to conflict or duplication), the old version is preserved [src/memos/memories/textual/item.py:49]():
- **`update_type`**: `conflict`, `duplicate`, `extract`, `unrelated`, or `feedback` [src/memos/memories/textual/item.py:72-75]().
- **`archived_memory_id`**: Link to a full archived node in the database [src/memos/memories/textual/item.py:76-79]().

Sources: [src/memos/memories/textual/item.py:49-162]()

---

# Page: Memory Cubes

# Memory Cubes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/chunkers/sentence_chunker.py](src/memos/chunkers/sentence_chunker.py)
- [src/memos/configs/vec_db.py](src/memos/configs/vec_db.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/multi_mem_cube/__init__.py](src/memos/multi_mem_cube/__init__.py)
- [src/memos/multi_mem_cube/composite_cube.py](src/memos/multi_mem_cube/composite_cube.py)
- [src/memos/multi_mem_cube/views.py](src/memos/multi_mem_cube/views.py)
- [src/memos/vec_dbs/qdrant.py](src/memos/vec_dbs/qdrant.py)
- [tests/chunkers/test_sentence_chunker.py](tests/chunkers/test_sentence_chunker.py)
- [tests/configs/test_vec_db.py](tests/configs/test_vec_db.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/vec_dbs/test_qdrant.py](tests/vec_dbs/test_qdrant.py)

</details>



Memory Cubes (MemCubes) are the fundamental modular memory containers in MemOS that encapsulate different types of memory storage and retrieval capabilities. This document covers the architecture, composition, isolation, and multi-cube access patterns within the Memory Operating System.

## MemCube Architecture and Composition

MemCubes implement a modular architecture where different memory types are independently configured and managed. The `GeneralMemCube` class serves as the primary implementation that coordinates multiple memory subsystems, while `NaiveMemCube` provides a lightweight container for loading and dumping memory instances.

```mermaid
graph TB
    subgraph "MemCube_Entities" ["Memory Cube Implementations"]
        General["class: GeneralMemCube"]
        Naive["class: NaiveMemCube"]
    end

    subgraph "Components" ["Memory Subsystems"]
        TextMem["text_mem: TreeTextMemory"]
        ActMem["act_mem: BaseActMemory"] 
        ParaMem["para_mem: BaseParaMemory"]
    end
    
    subgraph "Storage_Backends" ["Storage Layer"]
        GraphDB["class: Neo4jGraphDB"]
        VectorDB["class: QdrantVecDB"]
        FileSystem["Local Storage"]
    end
    
    General --> TextMem
    General --> ActMem  
    General --> ParaMem
    
    Naive --> TextMem
    Naive --> ActMem
    Naive --> ParaMem

    TextMem --> GraphDB
    TextMem --> VectorDB
    ActMem --> VectorDB
    ParaMem --> FileSystem
```

**MemCube Internal Architecture**

Sources: [src/memos/mem_cube/general.py:22-35](), [src/memos/mem_os/core.py:53-55](), [src/memos/memories/textual/item.py:29-30]()

The `GeneralMemCube` and its associated handlers coordinate several distinct memory categories:
- **Textual Memory (`text_mem`)**: Stores knowledge across tiers such as `WorkingMemory`, `LongTermMemory`, and `UserMemory`. It typically utilizes a `TreeTextMemory` structure for organization [src/memos/mem_os/core.py:29-30]().
- **Activation Memory (`act_mem`)**: Handles short-term interaction state and recently activated memory items [src/memos/mem_os/core.py:27-27]().
- **Parametric Memory (`para_mem`)**: Stores model adaptation parameters or specific learned weights [src/memos/mem_os/core.py:28-28]().

## Multi-Cube Access Patterns

MemOS supports accessing multiple cubes simultaneously through a "View" abstraction. This allows for unified searching across personal, shared, and public memory spaces. `MOSCore` manages these instances using an `OptimizedThreadSafeDict` [src/memos/mem_os/core.py:53-55]().

### Single vs. Composite Views

The system uses the `MemCubeView` interface to abstract the difference between a single cube and a collection of cubes.

| View Class | Entity | Behavior |
| :--- | :--- | :--- |
| `SingleCubeView` | [src/memos/multi_mem_cube/composite_cube.py:14-14]() | Scoped to one `cube_id`. Directly interacts with a single `GeneralMemCube` instance. |
| `CompositeCubeView` | [src/memos/multi_mem_cube/composite_cube.py:18-28]() | Aggregates multiple `SingleCubeView` instances for multi-tenancy or shared knowledge base access. |

```mermaid
graph TD
    subgraph "Request_Flow" ["Execution Flow"]
        API["class: APISearchRequest"]
        CompositeView["class: CompositeCubeView"]
        Executor["class: ContextThreadPoolExecutor"]
    end

    subgraph "Fan_Out" ["Parallel Dispatch"]
        SingleViewA["class: SingleCubeView (Cube_A)"]
        SingleViewB["class: SingleCubeView (Cube_B)"]
    end

    API -- "search_memories()" --> CompositeView
    CompositeView -- "submit tasks" --> Executor
    Executor -- "parallel search" --> SingleViewA
    Executor -- "parallel search" --> SingleViewB
    SingleViewA -- "merge results" --> CompositeView
    SingleViewB -- "merge results" --> CompositeView
```

**Multi-Cube Search Data Flow**

Sources: [src/memos/multi_mem_cube/composite_cube.py:46-83](), [src/memos/multi_mem_cube/composite_cube.py:63-66]()

### Parallel Execution and Merging
`CompositeCubeView` utilizes `ContextThreadPoolExecutor` to perform parallel searches across all associated cubes [src/memos/multi_mem_cube/composite_cube.py:63-65](). Results from different cubes are merged into a unified structure. This structure includes `text_mem`, `act_mem`, `para_mem`, `tool_mem`, `skill_mem`, and `pref_mem` (preference memory) [src/memos/multi_mem_cube/composite_cube.py:68-75]().

## Isolation and Multi-Tenancy

In multi-user environments, MemCubes are isolated through ownership and access control managed by the `UserManager`.

- **User Validation**: `MOSCore` validates the `user_id` against the `UserManager` during initialization to ensure the user exists and is active [src/memos/mem_os/core.py:64-69]().
- **Cube Ownership**: The `MySQLUserManager` tracks cube ownership through the `Cube` model, which links a `cube_id` to an `owner_id` [src/memos/mem_user/mysql_user_manager.py:73-91]().
- **Vector Isolation**: Vector backends like `QdrantVecDB` use specific collection names [src/memos/configs/vec_db.py:16-16]() and payload filters (e.g., `user_name`, `memory_type`) to ensure data isolation within shared infrastructure [src/memos/vec_dbs/qdrant.py:27-32]().

Sources: [src/memos/mem_os/core.py:60-69](), [src/memos/mem_user/mysql_user_manager.py:51-71](), [src/memos/vec_dbs/qdrant.py:126-158]()

## Configuration and Persistence

Cubes are configured via `GeneralMemCubeConfig`, which can be merged with defaults while preserving user-specific fields like `user_id` and `cube_id` [src/memos/mem_cube/utils.py:34-60]().

### Configuration Merging Logic
When updating a cube's configuration, MemOS employs a specific merge strategy:
1. **Critical Field Preservation**: Fields like `user_id`, `cube_id`, and `model_schema` are kept from the existing config [src/memos/mem_cube/utils.py:59-60]().
2. **Backend Migration**: If a graph database backend changes (e.g., from Neo4j to another), the system attempts to migrate user-specific fields like `auto_create` and `use_multi_db` to the new backend structure [src/memos/mem_cube/utils.py:77-97]().
3. **Persistence**: The `MySQLPersistentUserManager` allows saving these `MOSConfig` objects as JSON strings in a `user_configs` table [src/memos/mem_user/mysql_persistent_user_manager.py:22-30]().

Sources: [src/memos/mem_cube/utils.py:49-111](), [src/memos/mem_user/mysql_persistent_user_manager.py:92-130]()

## Memory Ingestion Pipeline

Ingestion into cubes is often handled asynchronously via the `GeneralScheduler` to maintain low latency.

1. **Chunking**: Text is processed using components like `SentenceChunker`, which utilizes the `chonkie` library to split text based on token limits and sentence boundaries [src/memos/chunkers/sentence_chunker.py:11-42]().
2. **Scheduling**: `MOSCore` initializes a `GeneralScheduler` (via `SchedulerFactory`) which manages the task queue for memory operations [src/memos/mem_os/core.py:121-138]().
3. **Task Labels**: Operations are categorized using labels such as `ADD_TASK_LABEL`, `QUERY_TASK_LABEL`, and `MEM_READ_TASK_LABEL` [src/memos/mem_os/core.py:19-25]().
4. **Fan-out**: For `CompositeCubeView`, ingestion requests (via `add_memories`) are fanned out to all constituent cubes sequentially [src/memos/multi_mem_cube/composite_cube.py:29-44]().

Sources: [src/memos/mem_os/core.py:111-139](), [src/memos/chunkers/sentence_chunker.py:44-57](), [src/memos/multi_mem_cube/composite_cube.py:33-42]()

---

# Page: MOS Architecture

# MOS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data/config/mem_scheduler/general_scheduler_config.yaml](examples/data/config/mem_scheduler/general_scheduler_config.yaml)
- [examples/data/config/mem_scheduler/mem_cube_config.yaml](examples/data/config/mem_scheduler/mem_cube_config.yaml)
- [examples/data/config/mem_scheduler/mem_cube_config_neo4j.yaml](examples/data/config/mem_scheduler/mem_cube_config_neo4j.yaml)
- [examples/data/config/mem_scheduler/memos_config_w_optimized_scheduler.yaml](examples/data/config/mem_scheduler/memos_config_w_optimized_scheduler.yaml)
- [examples/data/config/mem_scheduler/memos_config_w_scheduler.yaml](examples/data/config/mem_scheduler/memos_config_w_scheduler.yaml)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_os/utils/format_utils.py](src/memos/mem_os/utils/format_utils.py)
- [src/memos/mem_os/utils/reference_utils.py](src/memos/mem_os/utils/reference_utils.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



## Overview

The MOS (Memory Operating System) architecture consists of three primary classes that form the orchestration layer for memory operations in MemOS. These classes provide progressively enhanced functionality:

- **`MOSCore`**: The base class providing single-user memory operations (search, add, chat) and core lifecycle management for memory cubes and the scheduler. [src/memos/mem_os/core.py:38-43]()
- **`MOSProduct`**: A multi-user orchestrator designed for server environments, featuring persistent user management and multi-tenancy support. [src/memos/mem_os/product.py:92-96]() (Note: Class logic detailed in `MOSCore` inheritance).
- **`MOS`**: A CoT-enhanced (Chain of Thought) extension with automatic configuration support and backward compatibility for simple script usage. [src/memos/mem_os/main.py:24-28]()

This page documents the internal architecture, relationships, and responsibilities of these core classes.

**Sources**: [src/memos/mem_os/core.py:38-43](), [src/memos/mem_os/main.py:24-28]()

---

## Architecture Overview

### Class Hierarchy and Code Structure

**Inheritance Relationships**

```mermaid
classDiagram
    class MOSCore {
        +config: MOSConfig
        +user_id: str
        +session_id: str
        +chat_llm: LLMFactory
        +mem_reader: MemReaderFactory
        +mem_cubes: OptimizedThreadSafeDict
        +user_manager: UserManager
        +chat_history_manager: dict
        +_mem_scheduler: GeneralScheduler
        +enable_mem_scheduler: bool
        +__init__(config, user_manager)
        +chat(query, user_id, base_prompt) str
        +search(query, user_id, install_cube_ids, top_k, mode) MOSSearchResult
        +add(messages, memory_content, doc_path, mem_cube_id, user_id)
        +register_mem_cube(mem_cube_name_or_path, mem_cube_id, user_id)
        +create_user(user_id, role, user_name) str
        +_initialize_mem_scheduler() GeneralScheduler
    }
    
    class MOS {
        +enable_cot: bool
        +_auto_registered_cube: GeneralMemCube
        +__init__(config)
        +simple() MOS
        +chat(query, user_id, base_prompt) str
        +cot_decompose(query, llm_config, user_id, llm) dict
        +get_sub_answers(sub_questions, search_engine, llm_config, user_id) tuple
        +_chat_with_cot_enhancement(query, user_id, base_prompt) str
        +_auto_configure() tuple
    }
    
    MOSCore <|-- MOS : "inherits (main.py:24)"
```

**Sources**: [src/memos/mem_os/core.py:38-140](), [src/memos/mem_os/main.py:24-56]()

---

## MOSCore: Single-User Foundation

### Purpose

`MOSCore` is the foundational class that manages memory operations for a single user context. It acts as an operating system layer for handling and orchestrating `GeneralMemCube` instances, ensuring that memory reading, storage, and retrieval are coordinated. [src/memos/mem_os/core.py:38-43]()

### Core Components

```mermaid
graph TB
    MOSCore["MOSCore"]
    
    subgraph "Configuration_Space"
        Config["MOSConfig (config)"]
        UserId["user_id: str"]
    end
    
    subgraph "LLM_Space"
        ChatLLM["LLMFactory (chat_llm)"]
        MemReader["MemReaderFactory (mem_reader)"]
    end
    
    subgraph "Memory_Storage"
        MemCubes["OptimizedThreadSafeDict (mem_cubes)"]
        ChatHistoryMgr["chat_history_manager"]
    end
    
    subgraph "User_Control"
        UserMgr["UserManager (user_manager)"]
    end
    
    subgraph "Scheduling_Layer"
        MemScheduler["GeneralScheduler (_mem_scheduler)"]
        EnableScheduler["enable_mem_scheduler: bool"]
    end
    
    MOSCore --> Config
    MOSCore --> UserId
    MOSCore --> ChatLLM
    MOSCore --> MemReader
    MOSCore --> MemCubes
    MOSCore --> ChatHistoryMgr
    MOSCore --> UserMgr
    MOSCore --> MemScheduler
    MOSCore --> EnableScheduler
```

**Sources**: [src/memos/mem_os/core.py:45-76]()

### Initialization and Validation

The `__init__` method initializes core components like `LLMFactory` and `MemReaderFactory`. [src/memos/mem_os/core.py:49-50](). It validates that the user exists via the `UserManager` before proceeding, preventing unauthorized or uninitialized access. [src/memos/mem_os/core.py:64-68]()

| Component | Type | Purpose |
|-----------|------|---------|
| `config` | `MOSConfig` | Core system configuration including model settings. [src/memos/mem_os/core.py:46]() |
| `chat_llm` | `LLMFactory` | LLM instance for generating chat responses. [src/memos/mem_os/core.py:49]() |
| `mem_reader` | `MemReaderFactory` | Component for extracting memories from raw text/files. [src/memos/mem_os/core.py:50]() |
| `mem_cubes` | `OptimizedThreadSafeDict` | Thread-safe registry of `GeneralMemCube` instances. [src/memos/mem_os/core.py:53]() |
| `user_manager` | `UserManager` | Validates users and manages cube permissions. [src/memos/mem_os/core.py:59-62]() |
| `_mem_scheduler` | `GeneralScheduler` | Orchestrates async memory ingestion and reorganization. [src/memos/mem_os/core.py:73-78]() |

### Memory Scheduler Integration

The `mem_scheduler` is lazy-loaded. When `enable_mem_scheduler` is true, it initializes modules including `chat_llm`, `process_llm` (from `mem_reader`), and the database engine. [src/memos/mem_os/core.py:111-139]()

**Task Submission Points in MOSCore**

| Task Label | Source File Reference | Purpose |
|------------|-----------------------|---------|
| `QUERY_TASK_LABEL` | [src/memos/mem_os/core.py:24]() | Track query frequency for working memory promotion. |
| `ANSWER_TASK_LABEL` | [src/memos/mem_os/core.py:21]() | Extract long-term memories from AI responses. |
| `ADD_TASK_LABEL` | [src/memos/mem_os/core.py:20]() | Process new memory items asynchronously. |
| `MEM_READ_TASK_LABEL` | [src/memos/mem_os/core.py:22]() | Triggers background memory reading tasks. |

**Sources**: [src/memos/mem_os/core.py:82-140](), [src/memos/mem_os/core.py:18-25]()

---

## MOS: CoT-Enhanced Extension

### Purpose

`MOS` provides a high-level interface with automatic configuration and CoT (Chain of Thought) enhancement for complex queries. It is the recommended class for developers using MemOS as a library via the `MOS.simple()` method. [src/memos/mem_os/main.py:24-48](), [src/memos/mem_os/main.py:79-106]()

### CoT Enhancement (PRO_MODE)

When `PRO_MODE` is enabled, the `chat()` method uses query decomposition to handle multi-faceted questions. [src/memos/mem_os/main.py:124-129]()

```mermaid
sequenceDiagram
    participant User
    participant MOS_main as "MOS (main.py)"
    participant LLM as "chat_llm"
    participant Core as "MOSCore (core.py)"
    
    User->>MOS_main: chat(complex_query)
    MOS_main->>LLM: cot_decompose(query)
    LLM-->>MOS_main: sub_questions[]
    par For each sub_question
        MOS_main->>Core: search(sub_question)
        Core-->>MOS_main: sub_memories
        MOS_main->>LLM: get_sub_answers(sub_question, sub_memories)
        LLM-->>MOS_main: sub_answer
    end
    MOS_main->>LLM: SYNTHESIS_PROMPT(query, sub_answers)
    LLM-->>User: final_enhanced_response
```

**Key CoT Functions:**
- `cot_decompose`: Uses `COT_DECOMPOSE_PROMPT` to break down queries into independent sub-questions. [src/memos/mem_os/main.py:159]()
- `get_sub_answers`: Executes parallel searches and answers for sub-questions using `ContextThreadPoolExecutor`. [src/memos/mem_os/main.py:179-185]()
- `_auto_configure`: Automatically pulls configuration from environment variables like `OPENAI_API_KEY` and `MOS_TEXT_MEM_TYPE`. [src/memos/mem_os/main.py:57-77]()

**Sources**: [src/memos/mem_os/main.py:131-231](), [src/memos/mem_os/main.py:31-56]()

---

## User Persistence Layer

The orchestration layer relies on persistent user management for multi-tenant deployments.

| Code Entity | Purpose |
|-------------|---------|
| `MySQLUserManager` | Base class for user authentication and cube access control. [src/memos/mem_user/mysql_user_manager.py:94]() |
| `MySQLPersistentUserManager` | Extends base manager to persist `MOSConfig` objects in a `user_configs` table. [src/memos/mem_user/mysql_persistent_user_manager.py:36-64]() |
| `UserConfig` | SQLAlchemy model for storing JSON-serialized `MOSConfig`. [src/memos/mem_user/mysql_persistent_user_manager.py:22-30]() |

**Sources**: [src/memos/mem_user/mysql_user_manager.py:94-138](), [src/memos/mem_user/mysql_persistent_user_manager.py:22-137]()

---

## Natural Language to Code Entity Space Mapping

| System Name | Code Entity | File Path |
|-------------|-------------|-----------|
| **Memory Orchestrator** | `MOSCore` | [src/memos/mem_os/core.py:38]() |
| **User Manager** | `UserManager` | [src/memos/mem_os/core.py:26]() |
| **Task Scheduler** | `GeneralScheduler` | [src/memos/mem_os/core.py:16]() |
| **Memory Cube** | `GeneralMemCube` | [src/memos/mem_os/core.py:14]() |
| **LLM Factory** | `LLMFactory` | [src/memos/mem_os/core.py:12]() |
| **Memory Reader** | `MemReaderFactory` | [src/memos/mem_os/core.py:15]() |

### Utility Orchestration

The architecture is supported by several specialized utilities for formatting and reference handling:
- **`split_continuous_references`**: Normalizes citation tags in streaming or batch text (e.g., converting `[1, 2]` to `[1][2]`). [src/memos/mem_os/utils/reference_utils.py:6-47]()
- **`analyze_tree_structure_enhanced`**: Evaluates the quality and density of hierarchical memory structures, calculating metrics like `branch_density` and `quality_score`. [src/memos/mem_os/utils/format_utils.py:28-124]()
- **`merge_config_with_default`**: Handles the safe merging of user-specific cube configurations with system defaults, preserving critical fields like `user_id` and `cube_id`. [src/memos/mem_cube/utils.py:34-166]()

**Sources**: [src/memos/mem_os/core.py:38-140](), [src/memos/mem_os/utils/format_utils.py:28-124](), [src/memos/mem_os/utils/reference_utils.py:6-47](), [src/memos/mem_cube/utils.py:34-166]()

---

# Page: Multi-Tenancy and User Management

# Multi-Tenancy and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



## Purpose and Scope

This document describes MemOS's multi-tenancy architecture, which enables isolation between users, per-user configurations, and fine-grained access control to memory cubes. The system supports multiple users sharing the same service instance while maintaining data isolation and independent configurations through persistent storage backends and in-memory caching.

For memory cube internals and structure, see [Memory Cubes](3.2). For user-specific memory operations, see [Memory Management](6).

---

## User Management Architecture

MemOS implements a layered user management system with persistent storage and in-memory caching for performance. The `MOSCore` class provides the foundation for multi-user orchestration, while specialized `UserManager` implementations handle persistence.

### User Management Hierarchy

```mermaid
graph TB
    subgraph "User Management Layer"
        UserManager["UserManager (SQLite/Base)<br/>src/memos/mem_user/user_manager.py"]
        MySQLUserManager["MySQLUserManager<br/>src/memos/mem_user/mysql_user_manager.py"]
        
        subgraph "SQLAlchemy Models"
            UserTable["User Model<br/>user_id, user_name, role, is_active"]
            CubeTable["Cube Model<br/>cube_id, cube_name, owner_id"]
            UserCubeTable["user_cube_association<br/>user_id, cube_id"]
            ConfigTable["UserConfig Model<br/>user_id, config_data (JSON)"]
        end
    end
    
    subgraph "MOS Core Layer"
        MOSCore["MOSCore<br/>src/memos/mem_os/core.py"]
        MemCubes["mem_cubes: OptimizedThreadSafeDict"]
        UserManagerInstance["user_manager: UserManager"]
    end
    
    subgraph "Database Isolation Modes"
        MultiDB["Multi-Database Isolation<br/>(Physical)"]
        SharedDB["Shared-Database Isolation<br/>(Logical)"]
    end
    
    MOSCore --> UserManager
    UserManager --> UserTable
    UserManager --> CubeTable
    UserManager --> UserCubeTable
    
    MultiDB -.-> PolarDBGraphDB
    SharedDB -.-> Neo4jGraphDB
```

**User Management Components**

The system uses `UserManager` as the base interface for user operations `[src/memos/mem_user/user_manager.py:97-98]()`. `MOSCore` initializes this manager to validate users during startup `[src/memos/mem_os/core.py:59-68]()`. For multi-user environments, `MOSCore` utilizes an `OptimizedThreadSafeDict` to manage `GeneralMemCube` instances across different threads and users `[src/memos/mem_os/core.py:53-55]()`.

Sources: `[src/memos/mem_os/core.py:38-80]()`, `[src/memos/mem_user/user_manager.py:97-100]()`, `[src/memos/mem_user/mysql_user_manager.py:94-96]()`

---

## Database Isolation Strategies

MemOS supports two primary modes for tenant isolation at the storage layer, configured via `BaseGraphDBConfig` subclasses.

### 1. Physical Isolation (Multi-Database)
In this mode, each user or logical scope is assigned a dedicated database.
*   **Neo4j**: `use_multi_db = True`. Each user gets a separate Neo4j database (e.g., `db_name = "alice"`) `[src/memos/configs/graph_db.py:26-28]()`.
*   **PolarDB**: Each tenant uses a separate PolarDB database instance `[src/memos/graph_dbs/polardb.py:139-142]()`.

### 2. Logical Isolation (Shared Database)
In this mode, all tenants share a single database instance, but data is tagged with a `user_name`.
*   **Implementation**: All node queries enforce a `user_name` filter in `WHERE` conditions `[src/memos/graph_dbs/polardb.py:146-151]()`.
*   **Neo4j Shared Mode**: Requires `user_name` to be provided. All nodes are tagged with this property, and it is automatically stripped before returning data to the application layer `[src/memos/graph_dbs/neo4j.py:120-127]()`.

| Feature | Physical (Multi-DB) | Logical (Shared-DB) |
| :--- | :--- | :--- |
| **Config Flag** | `use_multi_db = True` | `use_multi_db = False` |
| **Isolation** | Database Level | Row/Node Level (`user_name`) |
| **Complexity** | Higher (DB Management) | Lower (Single DB) |
| **Backends** | Neo4j Enterprise, PolarDB | Neo4j Community, Postgres, PolarDB |

Sources: `[src/memos/configs/graph_db.py:17-80]()`, `[src/memos/graph_dbs/neo4j.py:113-127]()`, `[src/memos/graph_dbs/polardb.py:135-152]()`

---

## Multi-Cube Access Control

Access is governed by the association between users and memory cubes. `MOSCore` validates these permissions during operations like chat or search.

```mermaid
sequenceDiagram
    participant Client
    participant MOS as MOSCore
    participant UM as UserManager
    
    Client->>MOS: chat(query, user_id="alice")
    MOS->>UM: get_user_cubes("alice")
    UM-->>MOS: [Cube_A, Cube_B]
    MOS->>MOS: Filter mem_cubes by authorized IDs
    MOS->>Client: Response (based on authorized cubes)
```

**Access Control Logic**
*   **Validation**: `MOSCore` ensures the `user_id` exists and is active upon initialization `[src/memos/mem_os/core.py:65-68]()`.
*   **Retrieval**: When performing a chat operation, `MOS` retrieves only the cubes accessible to the target `user_id` `[src/memos/mem_os/main.py:146-148]()`.
*   **Association**: The `user_cube_association` table (managed by `UserManager`) defines which users can interact with which `GeneralMemCube` instances `[src/memos/mem_user/mysql_user_manager.py:42-48]()`.

Sources: `[src/memos/mem_os/core.py:59-68]()`, `[src/memos/mem_os/main.py:146-150]()`, `[src/memos/mem_user/mysql_user_manager.py:42-48]()`

---

## Configuration and Environment Management

MemOS uses a dynamic configuration system that can be updated via environment variables or Nacos, supporting multi-tenant settings.

### Nacos Integration
The `NacosConfigManager` allows for dynamic updates of system-wide and user-specific environment variables `[src/memos/api/config.py:96-100]()`.
*   **Watch Mechanism**: A background thread (`ContextThread`) polls Nacos for configuration changes at a set interval `[src/memos/api/config.py:179-195]()`.
*   **Sensitive Data**: The system automatically masks sensitive keys (e.g., `AK`, `SK`, `PASSWORD`) in logs during updates `[src/memos/api/config.py:34-59]()`.

### Config Merging
When new cubes are created or updated, the system merges user-provided configurations with system defaults using `merge_config_with_default` `[src/memos/mem_cube/utils.py:34-49]()`. This ensures critical fields like `user_id` and `cube_id` are preserved while updating shared parameters like LLM settings `[src/memos/mem_cube/utils.py:59-61]()`.

Sources: `[src/memos/api/config.py:31-60]()`, `[src/memos/api/config.py:179-196]()`, `[src/memos/mem_cube/utils.py:34-61]()`

---

## Key Classes and Methods Reference

### User Management Implementation

| Class | Role | Location |
| :--- | :--- | :--- |
| `MOSCore` | Main orchestrator for multi-cube and multi-user logic. | `[src/memos/mem_os/core.py:38]()` |
| `UserManager` | Base class for user, role, and cube association management. | `[src/memos/mem_user/user_manager.py:97]()` |
| `MySQLPersistentUserManager` | Production implementation for persisting user configs to MySQL. | `[src/memos/mem_user/mysql_persistent_user_manager.py:36]()` |
| `OptimizedThreadSafeDict` | Thread-safe storage for active `MemCube` instances. | `[src/memos/mem_os/core.py:53]()` |

### Multi-Tenancy Storage Methods

| Method | Description | Location |
| :--- | :--- | :--- |
| `add_node` | Includes `user_name` in metadata for logical isolation backends. | `[src/memos/graph_dbs/neo4j_community.py:54-59]()` |
| `_prepare_node_metadata` | Normalizes timestamps and embeddings for specific users. | `[src/memos/graph_dbs/polardb.py:54-72]()` |
| `get_user_config` | Retrieves serialized `MOSConfig` for a specific user. | `[src/memos/mem_user/mysql_persistent_user_manager.py:138]()` |
| `validate_user` | Checks if a `user_id` is valid and active. | `[src/memos/mem_os/core.py:65]()` |

Sources: `[src/memos/mem_os/core.py:38-68]()`, `[src/memos/mem_user/mysql_persistent_user_manager.py:36-164]()`, `[src/memos/graph_dbs/neo4j_community.py:54-75]()`, `[src/memos/graph_dbs/polardb.py:54-72]()`

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



This document provides a technical deep dive into the MemOS (Memory Operating System) architecture, covering the core components, their relationships, and how they work together to provide a multi-user memory management platform for AI agents.

For implementation details of specific memory types, see [Memory Types and Taxonomy](#3.1). For API usage patterns, see [API Reference](#5). For configuration specifics, see [Configuration System](#7).

## Core System Overview

MemOS implements a multi-layer architecture with clear separation between client interaction, API handling, core memory operations, processing pipelines, and storage backends. The system is designed around the concept of a Memory Operating System that orchestrates multi-user memory management through asynchronous task processing.

The architecture prioritizes several critical subsystems:
1. **Memory Scheduler** - Asynchronous task processing, Redis Stream-based queues, and worker orchestration [src/memos/mem_scheduler/general_scheduler.py:16-48]().
2. **Memory Cubes** - Logical containers for isolated memory spaces, managed via `GeneralMemCube` [src/memos/mem_os/core.py:53-55]().
3. **Graph Database Layer** - Multi-backend storage foundation, primarily using `Neo4jGraphDB` [src/memos/memories/textual/tree.py:56-57]().

### Overall System Architecture

```mermaid
graph TB
    subgraph "API Layer - FastAPI Server"
        ServerRouter["server_router.py<br/>/product/search, /product/add"]
        Handlers["Handler Classes<br/>ChatHandler, SearchHandler, AddHandler"]
        DI["HandlerDependencies<br/>Dependency Injection Container"]
    end
    
    subgraph "Core Memory Operating System"
        MOSCore["MOSCore<br/>Core orchestration"]
        SingleCubeView["SingleCubeView<br/>Per-cube operations"]
    end
    
    subgraph "Memory Processing & Scheduling"
        GeneralScheduler["GeneralScheduler<br/>Task orchestration"]
        Dispatcher["SchedulerDispatcher<br/>Thread-pool worker routing"]
        TaskQueue["ScheduleTaskQueue<br/>Redis Streams / Local Queue"]
        StatusTracker["TaskStatusTracker<br/>Redis-based lifecycle tracking"]
    end
    
    subgraph "Memory Storage & Retrieval"
        TreeTextMemory["TreeTextMemory<br/>Hierarchical memory logic"]
        Searcher["Searcher / AdvancedSearcher<br/>Hybrid retrieval engine"]
        GraphDB["Neo4jGraphDB / BaseGraphDB<br/>Graph storage"]
    end
    
    subgraph "External Services"
        LLMs["LLMFactory<br/>OpenAI / Ollama / Azure"]
        Embedders["EmbedderFactory<br/>Ollama / Local"]
        Redis["Redis<br/>Queue & Status storage"]
    end
    
    ServerRouter --> Handlers
    Handlers --> DI
    Handlers --> MOSCore
    MOSCore --> SingleCubeView
    
    SingleCubeView --> GeneralScheduler
    GeneralScheduler --> TaskQueue
    TaskQueue --> Redis
    
    GeneralScheduler --> Dispatcher
    Dispatcher --> StatusTracker
    StatusTracker --> Redis
    
    SingleCubeView --> TreeTextMemory
    TreeTextMemory --> Searcher
    Searcher --> GraphDB
    
    Searcher --> LLMs
    Searcher --> Embedders
```

**Sources:** [src/memos/api/routers/server_router.py:68-104](), [src/memos/multi_mem_cube/single_cube.py:47-56](), [src/memos/mem_os/core.py:38-81](), [src/memos/memories/textual/tree.py:39-102]()

## Memory Scheduler System

The `GeneralScheduler` (inheriting from `BaseScheduler`) coordinates all asynchronous memory operations. It manages a `ScheduleTaskQueue` which can use either local memory or `SchedulerRedisQueue` (Redis Streams) for persistence and scalability.

### Scheduler Architecture and Task Flow

```mermaid
graph TB
    subgraph "Task Ingestion"
        Submit["submit_messages()"]
    end
    
    subgraph "Queue Layer"
        RedisQueue["SchedulerRedisQueue<br/>Redis Streams (XADD/XREAD)"]
        TaskQueue["ScheduleTaskQueue<br/>Orchestrator integration"]
    end
    
    subgraph "Execution Layer"
        Dispatcher["SchedulerDispatcher<br/>ContextThreadPoolExecutor"]
        Handlers["Registry Handlers<br/>ADD_TASK, MEM_READ, etc."]
    end
    
    subgraph "Monitoring"
        StatusTracker["TaskStatusTracker<br/>task_started() / task_finished()"]
        Metrics["metrics.py<br/>Wait/Execution durations"]
    end
    
    Submit --> TaskQueue
    TaskQueue --> RedisQueue
    RedisQueue -- "XREADGROUP" --> Dispatcher
    Dispatcher --> Handlers
    Dispatcher --> StatusTracker
    Handlers --> Metrics
```

**Sources:** [src/memos/mem_os/core.py:111-139](), [src/memos/mem_scheduler/general_scheduler.py:16-48](), [src/memos/multi_mem_cube/single_cube.py:136-159]()

## Core Class Architecture

The system uses a class-based handler pattern with dependency injection. The `HandlerDependencies` container centralizes access to shared components, while the `SingleCubeView` provides a simplified interface for memory operations scoped to a specific cube.

- **`MOSCore`**: The central orchestration layer managing multiple `GeneralMemCube` instances and the `GeneralScheduler` [src/memos/mem_os/core.py:38-81]().
- **`SingleCubeView`**: Encapsulates the logic for `add_memories`, `search_memories`, and `feedback_memories` for a single `cube_id` [src/memos/multi_mem_cube/single_cube.py:47-134]().
- **`TreeTextMemory`**: Implements hierarchical textual memory storage and management using a graph backend [src/memos/memories/textual/tree.py:39-102]().

**Sources:** [src/memos/api/routers/server_router.py:73-95](), [src/memos/mem_os/core.py:53-55](), [src/memos/multi_mem_cube/single_cube.py:47-56]()

## Memory Processing Pipeline

The memory processing system transforms raw input into structured hierarchical memories.

| Stage | Component | Role | File Reference |
|-------|-----------|------|----------------|
| **Ingestion** | `AddHandler` | Orchestrates the `APIADDRequest` lifecycle | [src/memos/api/routers/server_router.py:127-134]() |
| **Routing** | `SingleCubeView` | Directs requests to the correct `cube_id` and scheduler | [src/memos/multi_mem_cube/single_cube.py:58-86]() |
| **Consolidation** | `MemoryManager` | Manages graph organization, reorganization, and size limits | [src/memos/memories/textual/tree.py:77-88]() |
| **Visualization** | `format_utils` | Converts graph structures into hierarchical trees for display | [src/memos/api/handlers/memory_handler.py:58-74]() |

**Sources:** [src/memos/multi_mem_cube/single_cube.py:82-86](), [src/memos/memories/textual/tree.py:77-88](), [src/memos/api/handlers/memory_handler.py:31-91]()

## Search and Retrieval System

The `Searcher` implements a multi-path retrieval strategy. It uses a `TaskGoalParser` to understand intent, a `GraphMemoryRetriever` for hybrid search, and a `MemoryReasoner` for final refinement.

### Search and Post-Processing Flow

```mermaid
graph TD
    subgraph "Query Analysis"
        GoalParser["TaskGoalParser<br/>LLM-based intent parsing"]
    end
    
    subgraph "Multi-Path Retrieval"
        GraphRecall["GraphMemoryRetriever<br/>Vector + Graph traversal"]
        BM25["EnhancedBM25<br/>Keyword-based search"]
        Fulltext["_fulltext_recall<br/>Native text search"]
    end
    
    subgraph "Ranking & Refinement"
        Reranker["BaseReranker<br/>BGE / Cosine reranking"]
        Reasoner["MemoryReasoner<br/>LLM verification"]
        Dedup["_deduplicate_results<br/>Similarity Deduplication"]
    end
    
    GoalParser --> GraphRecall
    GoalParser --> BM25
    GoalParser --> Fulltext
    GraphRecall --> Reranker
    BM25 --> Reranker
    Fulltext --> Reranker
    Reranker --> Reasoner
    Reasoner --> Dedup
```

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-79](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:191-209]()

## Monitoring and Status Tracking

System health and task progress are monitored through the `TaskStatusTracker` and exposed via specialized endpoints.

- **Task Tracking**: Uses `redis_client` to track task states and metadata [src/memos/api/routers/server_router.py:101-102]().
- **Task Status API**: The `/product/scheduler/status` endpoint allows clients to query the progress of specific tasks [src/memos/api/routers/server_router.py:192-202]().
- **Diagnostic Tools**: `MOSForTestScheduler` provides enhanced monitoring for assessing memory helpfulness during testing [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:19-25]().

**Sources:** [src/memos/api/routers/server_router.py:192-210](), [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:32-97]()

---

# Page: Overall Architecture

# Overall Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/api/context/dependencies.py](src/memos/api/context/dependencies.py)
- [src/memos/api/exceptions.py](src/memos/api/exceptions.py)
- [src/memos/api/middleware/request_context.py](src/memos/api/middleware/request_context.py)
- [src/memos/api/server_api.py](src/memos/api/server_api.py)
- [src/memos/context/context.py](src/memos/context/context.py)
- [src/memos/log.py](src/memos/log.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py)
- [src/memos/templates/advanced_search_prompts.py](src/memos/templates/advanced_search_prompts.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/api/test_thread_context.py](tests/api/test_thread_context.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)
- [tests/test_log.py](tests/test_log.py)

</details>



This document describes the high-level system architecture of MemOS, focusing on how major subsystems interact to provide a Memory Operating System for LLMs and AI agents. It covers the API layer, core MOS components, the memory scheduler system, storage backends, and external service integrations.

For detailed information about specific subsystems:
- API endpoints and request/response models: see [4.2 API Layer and Request Handling]()
- Memory scheduling internals: see [4.6 Memory Scheduling System]()
- Storage backend configurations: see [4.4 Storage Layer]()
- User and cube management: see [3.4 Multi-Tenancy and User Management]()

## System Overview

MemOS is organized into several major layers that work together to provide memory operations for LLMs. The `GeneralScheduler` and Graph Database backends are critical subsystems, with `MOSCore` and `MOS` providing the primary orchestration logic.

**Overall System Architecture: Component Layers**

```mermaid
graph TB
    subgraph Client["Client Layer"]
        WebClient["Web Clients / Dashboard"]
        APIClient["API Clients"]
        OpenClawPlugin["OpenClaw Plugins"]
        CLI["CLI Interface (memos.cli:main)"]
    end
    
    subgraph APILayer["API Layer - FastAPI Server"]
        ServerRouter["server_router<br/>src/memos/api/routers/server_router.py<br/>Memory ops, Search"]
        Middleware["RequestContextMiddleware<br/>src/memos/api/middleware/request_context.py<br/>Trace ID injection"]
        APIApp["app (FastAPI)<br/>src/memos/api/server_api.py"]
    end
    
    subgraph CoreMOS["Core Memory Operating System"]
        MOSCore["MOSCore<br/>src/memos/mem_os/core.py<br/>Base memory operations"]
        MOS["MOS<br/>src/memos/mem_os/main.py<br/>Enhanced with CoT"]
        
        MemCube["GeneralMemCube<br/>src/memos/mem_cube/general.py<br/>Memory container"]
    end
    
    subgraph Pipeline["Memory Processing Pipeline"]
        MemScheduler["GeneralScheduler<br/>src/memos/mem_scheduler/general_scheduler.py<br/>Async task processing"]
        MemReader["MemReaderFactory<br/>src/memos/mem_reader/factory.py<br/>Content extraction"]
        SchedulerFactory["SchedulerFactory<br/>src/memos/mem_scheduler/scheduler_factory.py"]
    end
    
    subgraph Storage["Memory Storage Layer"]
        TextMem["BaseTextMemory<br/>src/memos/memories/textual/base.py"]
        GraphDB["BaseGraphDB"]
        VectorDB["Vector Database"]
        AdvancedSearcher["AdvancedSearcher<br/>src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py"]
    end
    
    subgraph AIML["AI/ML Services"]
        LLMs["LLMFactory<br/>src/memos/llms/factory.py<br/>OpenAI/Ollama/vLLM"]
        Embedders["EmbedderFactory"]
    end
    
    subgraph External["External Infrastructure"]
        Redis[("Redis<br/>Task queues")]
        MySQL[("SQL Engine<br/>User management")]
        Nacos["NacosConfigManager<br/>Dynamic Config"]
    end
    
    WebClient --> APIApp
    APIClient --> APIApp
    OpenClawPlugin --> APIApp
    CLI --> MOS
    
    APIApp --> Middleware
    Middleware --> ServerRouter
    
    ServerRouter --> MOSCore
    MOSCore --> MOS
    
    MOSCore --> MemScheduler
    MOSCore --> MemCube
    
    MemScheduler --> MemReader
    MemScheduler --> SchedulerFactory
    
    MemCube --> TextMem
    TextMem --> GraphDB
    TextMem --> VectorDB
    TextMem --> AdvancedSearcher
    
    MemReader --> LLMs
    MOSCore --> LLMs
    
    MOSCore --> MySQL
```

**Sources:** [src/memos/api/server_api.py:39-50](), [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-48](), [src/memos/mem_scheduler/general_scheduler.py:8-19](), [src/memos/api/middleware/request_context.py:29-48](), [pyproject.toml:62-63](), [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:25-51]()

## Layer 1: API Layer

The API layer exposes MemOS functionality through FastAPI. It consists of routers that handle user management, chat, and memory operations.

### API Routers and Middleware

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `app` | [src/memos/api/server_api.py:39-44]() | Main FastAPI entry point for multi-user server services. |
| `server_router` | [src/memos/api/routers/server_router.py]() | Primary router for memory operations and searching. |
| `RequestContextMiddleware` | [src/memos/api/middleware/request_context.py:29-37]() | Injects `trace_id` from headers or generates a new one. |
| `APIExceptionHandler` | [src/memos/api/exceptions.py]() | Global handler for validation and business errors [src/memos/api/server_api.py:64-70](). |

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant Client
    participant App as "server_api.py"
    participant Middleware as "RequestContextMiddleware"
    participant Core as "MOSCore"
    participant Scheduler as "GeneralScheduler"
    
    Client->>App: Request (e.g., /product/add)
    App->>Middleware: dispatch()
    Middleware->>Middleware: extract_trace_id_from_headers()
    Middleware->>Middleware: set_request_context(trace_id)
    Middleware->>Core: Operation Call
    
    alt Asynchronous Execution
        Core->>Scheduler: submit_messages()
        Scheduler->>Scheduler: Enqueue task
        Scheduler-->>Core: task_id
    end
    
    Core-->>App: Result
    App-->>Client: HTTP Response
```

**Sources:** [src/memos/api/middleware/request_context.py:50-75](), [src/memos/api/server_api.py:39-50](), [src/memos/mem_os/core.py:71-79](), [src/memos/api/middleware/request_context.py:15-16](), [src/memos/api/middleware/request_context.py:21-26]()

## Layer 2: Core MOS Layer

The Core MOS layer manages multi-user operations and memory cube orchestration. `MOSCore` provides the foundation, while `MOS` adds enhanced capabilities like Chain-of-Thought (CoT).

### Class Hierarchy and Components

```mermaid
graph TB
    MOSCore["MOSCore<br/>src/memos/mem_os/core.py<br/>Base orchestration logic"]
    MOS["MOS<br/>src/memos/mem_os/main.py<br/>Enhanced with CoT"]
    
    MOSCore -->|"Inherited by"| MOS
    
    MOSCore -.->|"uses"| ThreadSafeDict["OptimizedThreadSafeDict<br/>src/memos/memos_tools/thread_safe_dict_segment.py"]
    MOSCore -.->|"uses"| UserManager["UserManager<br/>src/memos/mem_user/user_manager.py"]
    MOSCore -.->|"uses"| LLMFactory["LLMFactory<br/>src/memos/llms/factory.py"]
    MOSCore -.->|"uses"| MemReaderFactory["MemReaderFactory<br/>src/memos/mem_reader/factory.py"]
    MOSCore -.->|"uses"| SchedulerFactory["SchedulerFactory<br/>src/memos/mem_scheduler/scheduler_factory.py"]
```

### MOSCore: Base Operations
`MOSCore` ([src/memos/mem_os/core.py:38-43]()) is responsible for:
- Initializing `chat_llm` and `mem_reader` via factories ([src/memos/mem_os/core.py:49-50]()).
- Managing `mem_cubes` using an `OptimizedThreadSafeDict` for multi-user safety ([src/memos/mem_os/core.py:53-55]()).
- Orchestrating the `GeneralScheduler` for async tasks ([src/memos/mem_os/core.py:71-79]()).
- Validating user status via `UserManager` ([src/memos/mem_os/core.py:65-68]()).

### MOS: Enhanced Operating System
`MOS` ([src/memos/mem_os/main.py:24-28]()) extends `MOSCore` to support:
- **Chain of Thought (CoT)**: Enhanced chat logic that decomposes complex queries into sub-questions ([src/memos/mem_os/main.py:157-170]()).
- **Auto-Configuration**: Simplifies setup using environment variables through `MOS.simple()` ([src/memos/mem_os/main.py:80-106]()).
- **Pro Mode**: Activates advanced features and CoT decomposition ([src/memos/mem_os/main.py:44-47]()).

**Sources:** [src/memos/mem_os/core.py:38-80](), [src/memos/mem_os/main.py:24-56](), [src/memos/mem_os/main.py:108-129]()

## Layer 3: Memory Scheduler System

The `GeneralScheduler` manages asynchronous task execution, such as background memory extraction and archival.

### Scheduler Architecture

```mermaid
graph TB
    subgraph "Task Ingestion"
        Scheduler["GeneralScheduler<br/>src/memos/mem_scheduler/general_scheduler.py"]
        Factory["SchedulerFactory<br/>src/memos/mem_scheduler/scheduler_factory.py"]
    end
    
    subgraph "Execution"
        Dispatcher["SchedulerDispatcher"]
        WorkerPool["ContextThreadPoolExecutor<br/>src/memos/context/context.py"]
    end
    
    Scheduler --> Dispatcher
    Dispatcher -->|"submits to"| WorkerPool
    Factory -->|"creates"| Scheduler
```

### Task Execution Flow
1. **Submission**: `MOSCore` submits tasks (identified by labels like `ADD_TASK_LABEL`, `QUERY_TASK_LABEL`, `MEM_READ_TASK_LABEL`) to the scheduler ([src/memos/mem_os/core.py:19-25]()).
2. **Initialization**: The scheduler initializes required modules including `chat_llm`, `process_llm`, and the `db_engine` from the user manager ([src/memos/mem_os/core.py:133-137]()).
3. **Lifecycle**: The scheduler is started and stopped via `mem_scheduler_on` and `mem_scheduler_off` methods in the core ([src/memos/mem_os/core.py:141-167]()).
4. **Context Preservation**: Tasks run within a `ContextThreadPoolExecutor` to maintain `trace_id` and user context across asynchronous boundaries ([src/memos/context/context.py:11]()).

**Sources:** [src/memos/mem_os/core.py:111-139](), [src/memos/mem_scheduler/schemas/task_schemas.py:20-25](), [src/memos/mem_os/core.py:141-167]()

## Layer 4: Storage & Retrieval Layer

Storage is organized into isolated `GeneralMemCube` instances. Each cube contains different memory types (Textual, Activation, Parametric).

### Storage Backend Architecture

```mermaid
graph TB
    MemCube["GeneralMemCube<br/>src/memos/mem_cube/general.py"]
    
    subgraph "Memory Implementations"
        TextMem["TextualMemoryItem<br/>src/memos/memories/textual/item.py"]
        ActMem["ActivationMemoryItem<br/>src/memos/memories/activation/item.py"]
        ParaMem["ParametricMemoryItem<br/>src/memos/memories/parametric/item.py"]
    end
    
    subgraph "Advanced Retrieval"
        AdvSearcher["AdvancedSearcher<br/>src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py"]
        BM25["EnhancedBM25"]
    end
    
    MemCube --> TextMem
    MemCube --> ActMem
    MemCube --> ParaMem
    TextMem --> AdvSearcher
    AdvSearcher --> BM25
```

### Memory Retrieval
The system uses hybrid search strategies managed by the `GeneralMemCube`. Textual memories include metadata such as `user_id`, `session_id`, and `source` to facilitate precise retrieval ([src/memos/memories/textual/item.py:29-30]()). During chat operations, `MOS` can perform complex query decomposition to search across multiple sub-questions ([src/memos/mem_os/main.py:157-184]()). The `AdvancedSearcher` implements multi-stage thinking for deep search retrieval ([src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:55-57]()).

**Sources:** [src/memos/mem_cube/general.py:6](), [src/memos/memories/textual/item.py:29-30](), [src/memos/mem_os/main.py:157-184](), [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:71-85]()

## Component Summary Table

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **API Entry** | `memos.api.server_api:app` | FastAPI application for server-level REST services ([src/memos/api/server_api.py:39]()). |
| **MOS Core** | `MOSCore` | Manages user validation, cube isolation, and scheduler lifecycle ([src/memos/mem_os/core.py:38]()). |
| **Enhanced MOS** | `MOS` | Provides Chain-of-Thought query decomposition and simple setup ([src/memos/mem_os/main.py:24]()). |
| **Async Scheduler** | `GeneralScheduler` | Handles background memory processing tasks ([src/memos/mem_scheduler/general_scheduler.py:8]()). |
| **Memory Reader** | `MemReaderFactory` | Extracts structured memories from raw content ([src/memos/mem_os/core.py:50]()). |
| **User Manager** | `UserManager` | Validates users and manages database connections ([src/memos/mem_os/core.py:59-62]()). |
| **Advanced Search** | `AdvancedSearcher` | Implements multi-stage reasoning for complex memory retrieval ([src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:25]()). |

**Sources:** [src/memos/api/server_api.py:39](), [src/memos/mem_os/core.py:38-139](), [src/memos/mem_os/main.py:24-48](), [src/memos/mem_scheduler/general_scheduler.py:8](), [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:25-57]()

---

# Page: API Layer and Request Handling

# API Layer and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/context/dependencies.py](src/memos/api/context/dependencies.py)
- [src/memos/api/exceptions.py](src/memos/api/exceptions.py)
- [src/memos/api/handlers/base_handler.py](src/memos/api/handlers/base_handler.py)
- [src/memos/api/handlers/component_init.py](src/memos/api/handlers/component_init.py)
- [src/memos/api/handlers/formatters_handler.py](src/memos/api/handlers/formatters_handler.py)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/handlers/search_handler.py](src/memos/api/handlers/search_handler.py)
- [src/memos/api/middleware/request_context.py](src/memos/api/middleware/request_context.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/api/server_api.py](src/memos/api/server_api.py)
- [src/memos/context/context.py](src/memos/context/context.py)
- [src/memos/log.py](src/memos/log.py)
- [src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py](src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [src/memos/templates/advanced_search_prompts.py](src/memos/templates/advanced_search_prompts.py)
- [tests/api/test_thread_context.py](tests/api/test_thread_context.py)
- [tests/test_log.py](tests/test_log.py)

</details>



The API layer of MemOS is built on **FastAPI**, providing a high-performance RESTful interface for memory operations, chat interactions, and system management. It follows a modular architecture that separates request validation (Pydantic models), routing logic, and business process handling through class-based handlers and dependency injection.

## API Architecture and Data Flow

MemOS utilizes a class-based handler pattern to manage complexity and ensure testability. The `server_router.py` acts as the primary entry point, delegating logic to specialized handler classes such as `AddHandler`, `SearchHandler`, and `ChatHandler` [src/memos/api/routers/server_router.py:20-26]().

### Request Handling Pipeline

The diagram below bridges the gap between the incoming HTTP request and the internal code entities responsible for processing it.

**Request Processing Flow**

```mermaid
graph TD
    Client["Client Request"] --> Middleware["RequestContextMiddleware<br/>(memos.api.middleware.request_context)"]
    Middleware --> Router["FastAPI Router<br/>(memos.api.routers.server_router)"]
    
    subgraph Logic_Layer ["Logic Layer (Handlers)"]
        Router --> Handler["Handler Classes<br/>(AddHandler, SearchHandler, ChatHandler)"]
        Handler --> Deps["HandlerDependencies<br/>(memos.api.handlers.base_handler)"]
    end
    
    subgraph Core_Execution ["Core Execution"]
        Handler --> CubeView["MemCubeView<br/>(SingleCubeView / CompositeCubeView)"]
        CubeView --> Scheduler["OptimizedScheduler<br/>(memos.mem_scheduler.optimized_scheduler)"]
        CubeView --> NaiveCube["NaiveMemCube<br/>(memos.mem_cube.navie)"]
    end
    
    Handler --> Response["Pydantic Response Model<br/>(memos.api.product_models)"]
    Response --> Client
```

1.  **Middleware**: `RequestContextMiddleware` extracts or generates a `trace_id` from headers (prioritizing `g-trace-id`, `x-trace-id`, then `trace-id`) and sets the global `RequestContext` to maintain observability across async boundaries [src/memos/api/middleware/request_context.py:21-68]().
2.  **Routing**: `server_router.py` defines endpoints like `/product/add` and `/product/search`, using `HandlerDependencies` to initialize logic handlers with pre-warmed components [src/memos/api/routers/server_router.py:68-81]().
3.  **Handlers**: Classes like `SearchHandler` orchestrate the flow between memory cubes, LLMs, and the scheduler [src/memos/api/handlers/search_handler.py:49-66]().

Sources: [src/memos/api/middleware/request_context.py:21-101](), [src/memos/api/routers/server_router.py:1-134](), [src/memos/api/handlers/search_handler.py:49-81]()

## Key Components and Dependency Injection

The system uses a centralized initialization routine to prepare all backend components which are then injected into handlers via the `HandlerDependencies` container [src/memos/api/routers/server_router.py:73-80]().

### Component Initialization
The `init_server()` function in `component_init.py` handles:
*   **Redis client**: Initialized for task tracking and status management via `APIRedisDBManager` if `MEMSCHEDULER_USE_REDIS_QUEUE` is enabled [src/memos/api/handlers/component_init.py:134-149]().
*   **Language Models**: Initialized via `LLMFactory` for extraction, chat, and feedback. Chat LLMs are mapped by model name to specific instances [src/memos/api/handlers/component_init.py:77-106]().
*   **Memory Systems**: Instantiation of `NaiveMemCube` and preparation of the `OptimizedScheduler` using `SchedulerFactory` [src/memos/api/handlers/component_init.py:30-34]().
*   **Plugin Discovery**: Discovering and initializing system plugins via `plugin_manager` [src/memos/api/handlers/component_init.py:38-39]().

Sources: [src/memos/api/handlers/component_init.py:109-210](), [src/memos/api/routers/server_router.py:73-104]()

## Request and Response Models

MemOS uses **Pydantic** models to enforce strict data validation. Models are primarily defined in `product_models.py`.

### Common Models

| Model | Purpose | Key Fields |
| :--- | :--- | :--- |
| `BaseRequest` | Base for all requests | Inherits from `pydantic.BaseModel` [src/memos/api/product_models.py:16-17]() |
| `BaseResponse[T]` | Generic response wrapper | `code`, `message`, `data` [src/memos/api/product_models.py:20-25]() |
| `ChatRequest` | Core chat interface | `query`, `readable_cube_ids`, `mode`, `relativity` [src/memos/api/product_models.py:136-175]() |
| `APISearchRequest` | Memory search params | `query`, `top_k`, `dedup`, `relativity` [src/memos/api/product_models.py:257-285]() |
| `APIADDRequest` | Add memory params | `user_id`, `memory_content`, `async_mode` [src/memos/api/product_models.py:221-236]() |

### Backward Compatibility
The `ChatRequest` model includes complex logic to handle legacy fields. For example, it supports `readable_cube_ids` and `writable_cube_ids` lists for multi-cube operations while maintaining compatibility with older developer-facing APIs [src/memos/api/product_models.py:143-171]().

Sources: [src/memos/api/product_models.py:16-285]()

## Specialized Handlers

### Search and Retrieval
The `SearchHandler` manages memory retrieval strategies.
*   **Deduplication**: Supports `sim` (similarity) and `mmr` (Maximal Marginal Relevance) strategies [src/memos/api/handlers/search_handler.py:110-116]().
*   **Thresholding**: Applies a `relativity` filter (default 0.45) to discard low-relevance results. Only memories with `metadata.relativity >= relativity` are returned [src/memos/api/handlers/search_handler.py:105-108]().
*   **Context Recall**: Can merge context buckets based on environment flags `MEMOS_DREAM_CONTEXT_RECALL` and `MEMOS_DREAM_CONTEXT_RECALL_TOP_K` [src/memos/api/handlers/search_handler.py:154-170]().

### Memory Management
The `memory_handler.py` provides functions for direct graph manipulation:
*   `handle_get_all_memories`: Retrieves memories and converts them into a tree structure for visualization, applying specific type ratios for Working, LongTerm, and User memory [src/memos/api/handlers/memory_handler.py:31-91]().
*   `handle_get_subgraph`: Fetches a local neighborhood of nodes based on a query using either embedding or full-text search [src/memos/api/handlers/memory_handler.py:98-156]().

Sources: [src/memos/api/handlers/search_handler.py:49-152](), [src/memos/api/handlers/memory_handler.py:31-220]()

## Memory Cube Views

The API layer interacts with memory through "Views" which abstract the underlying storage architecture (Single vs Composite).

**Memory Access Abstraction**

```mermaid
classDiagram
    class MemCubeView {
        <<interface>>
        +add_memories(APIADDRequest)
        +search_memories(APISearchRequest)
    }
    class SingleCubeView {
        +cube_id: str
        +naive_mem_cube: NaiveMemCube
        +mem_reader: SimpleStructMemReader
        +mem_scheduler: OptimizedScheduler
        +add_memories(APIADDRequest)
        +search_memories(APISearchRequest)
        +feedback_memories(APIFeedbackRequest)
    }
    class CompositeCubeView {
        +cube_views: list[SingleCubeView]
        +search_memories(APISearchRequest)
    }
    MemCubeView <|-- SingleCubeView
    MemCubeView <|-- CompositeCubeView
```

*   `SingleCubeView`: Manages operations for a specific `cube_id`. It handles both synchronous processing and asynchronous submission to the `mem_scheduler` via `ScheduleMessageItem` [src/memos/multi_mem_cube/single_cube.py:48-86]().
*   `CompositeCubeView`: Aggregates results from multiple `SingleCubeView` instances, allowing unified search across multiple user-accessible cubes [src/memos/api/handlers/search_handler.py:23-25](), [src/memos/api/handlers/search_handler.py:95-96]().

Sources: [src/memos/multi_mem_cube/single_cube.py:48-133](), [src/memos/api/handlers/search_handler.py:23-25]()

---

# Page: Memory Processing Pipeline

# Memory Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/chunkers/base.py](src/memos/chunkers/base.py)
- [src/memos/chunkers/charactertext_chunker.py](src/memos/chunkers/charactertext_chunker.py)
- [src/memos/chunkers/markdown_chunker.py](src/memos/chunkers/markdown_chunker.py)
- [src/memos/chunkers/simple_chunker.py](src/memos/chunkers/simple_chunker.py)
- [src/memos/configs/mem_reader.py](src/memos/configs/mem_reader.py)
- [src/memos/mem_reader/factory.py](src/memos/mem_reader/factory.py)
- [src/memos/mem_reader/multi_modal_struct.py](src/memos/mem_reader/multi_modal_struct.py)
- [src/memos/mem_reader/read_multi_modal/__init__.py](src/memos/mem_reader/read_multi_modal/__init__.py)
- [src/memos/mem_reader/read_multi_modal/base.py](src/memos/mem_reader/read_multi_modal/base.py)
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py](src/memos/mem_reader/read_multi_modal/file_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/utils.py](src/memos/mem_reader/read_multi_modal/utils.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/chunkers/test_simple_chunker_fallback.py](tests/chunkers/test_simple_chunker_fallback.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



The Memory Processing Pipeline is responsible for transforming raw multi-modal inputs (text, chat history, files, images) into structured, searchable, and semantically enriched memory items. This pipeline handles extraction, reading, chunking, LLM-based refinement, and embedding generation.

## Overview

The pipeline operates in two primary modes: **Fast** (direct ingestion with minimal processing) and **Fine** (LLM-driven extraction and summarization). It utilizes a specialized `MemReader` architecture to route different content types through appropriate parsers and refinement stages.

### Processing Architecture

```mermaid
graph TD
    subgraph "Input Layer"
        RawInput["Raw Scene Data<br/>(Chat, Docs, Images)"]
        Coerce["coerce_scene_data()<br/>Normalize to MessagesType"]
    end

    subgraph "Routing & Parsing (MultiModalParser)"
        Router["MultiModalParser.parse()"]
        SP["StringParser"]
        UP["UserParser / AssistantParser"]
        FP["FileContentParser<br/>(MarkItDown/OCR)"]
        IP["ImageParser<br/>(Vision LLM)"]
    end

    subgraph "Refinement (SimpleStructMemReader)"
        Windowing["_iter_chat_windows()<br/>Token-based sliding window"]
        LLM_Ext["LLM Extraction<br/>(SIMPLE_STRUCT_MEM_READER_PROMPT)"]
        JSON_Parse["parse_json_result()<br/>Extract key/value/tags"]
    end

    subgraph "Vectorization"
        Embed["EmbedderFactory<br/>Generate vectors"]
        Item["TextualMemoryItem<br/>Structured metadata"]
    end

    RawInput --> Coerce
    Coerce --> Router
    Router --> SP & UP & FP & IP
    SP & UP & FP & IP --> Windowing
    Windowing --> LLM_Ext
    LLM_Ext --> JSON_Parse
    JSON_Parse --> Embed
    Embed --> Item
```

**Memory Processing Flow**: Shows the transformation from raw multi-modal input to structured `TextualMemoryItem` objects.

Sources: [src/memos/mem_reader/simple_struct.py:166-203](), [src/memos/mem_reader/multi_modal_struct.py:31-76](), [src/memos/mem_reader/read_multi_modal/utils.py:207-220]()

---

## Core Components

### MemReader Hierarchy
The system uses a factory pattern in `MemReaderFactory` to instantiate the appropriate reader based on the `backend` specified in `MemReaderConfigFactory`. [src/memos/configs/mem_reader.py:103-127]()

*   **`SimpleStructMemReader`**: The base implementation handling text and basic chat windowing. It manages the primary LLM for extraction and the `Embedder` for vectorization. [src/memos/mem_reader/simple_struct.py:166-187]()
*   **`MultiModalStructMemReader`**: Extends the simple reader with `MultiModalParser` support, enabling handling of files, URLs, and images. It adds support for vision models via `image_parser_llm`. [src/memos/mem_reader/multi_modal_struct.py:34-89]()
*   **`MultiModalParser`**: A unified interface that routes messages to role-specific parsers (`UserParser`, `AssistantParser`, etc.) or type-specific parsers like `FileContentParser` and `ImageParser`. [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:33-102]()

### Parsing Modes
| Mode | Description | Implementation |
| :--- | :--- | :--- |
| **Fast** | Direct ingestion. Uses raw text as memory content. No LLM calls. | `BaseMessageParser.parse_fast()` [src/memos/mem_reader/read_multi_modal/base.py:134-204]() |
| **Fine** | LLM-enhanced. Extracts key facts, resolves pronouns, and generates summaries. | `SimpleStructMemReader._process_chat_data()` (via `_build_node`) [src/memos/mem_reader/simple_struct.py:105-164]() |

Sources: [src/memos/mem_reader/read_multi_modal/base.py:134-204](), [src/memos/mem_reader/simple_struct.py:105-164]()

---

## Extraction and LLM Integration

### Chat Windowing and Extraction
To handle long conversations, the pipeline uses a sliding window approach. 
1.  **Token Counting**: Uses `count_tokens_text` to measure message size and `chat_window_max_tokens` to define window boundaries. [src/memos/mem_reader/simple_struct.py:206-207]()
2.  **LLM Generation**: The internal function `_build_node` calls `llm.generate()` and parses the result into a `TextualMemoryItem`. [src/memos/mem_reader/simple_struct.py:105-115]()
3.  **LLM Prompting**: Windows are sent to the LLM using `SIMPLE_STRUCT_MEM_READER_PROMPT`. The LLM identifies experiences, beliefs, and plans from a third-person perspective. [src/memos/templates/mem_reader_prompts.py:1-36]()
4.  **JSON Parsing**: `parse_json_result` handles raw LLM output, including markdown code blocks and incomplete JSON structures. [src/memos/mem_reader/utils.py:52-105]()

### Multi-Modal Reading
*   **File Processing**: `FileContentParser` handles document chunks, supporting local and remote files. It injects sibling text context into the prompt to improve extraction quality via `_get_doc_llm_response`. [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-98]()
*   **Image Processing**: The `ImageParser` uses a vision-capable LLM (`image_parser_llm`) to extract facts from visual data using `IMAGE_ANALYSIS_PROMPT_EN/ZH`. [src/memos/mem_reader/read_multi_modal/image_parser.py:142-204]()
*   **URL Handling**: `_handle_url` downloads remote files, supporting direct markdown retrieval for specific hostnames defined in `direct_markdown_hostnames`. [src/memos/mem_reader/read_multi_modal/file_content_parser.py:100-131]()

Sources: [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-131](), [src/memos/mem_reader/read_multi_modal/image_parser.py:142-204]()

---

## Chunking and Embedding

### Chunker Strategies
MemOS supports several chunking strategies via `ChunkerFactory`:
*   **`MarkdownChunker`**: Aware of markdown headers and structure, preventing chunks from breaking across sections. [src/memos/mem_reader/read_multi_modal/utils.py:134-136]()
*   **`CharacterTextChunker`**: A standard recursive character splitter for general text. [src/memos/mem_reader/read_multi_modal/utils.py:137-140]()
*   **`SimpleTextSplitter`**: A fallback splitter used when advanced chunkers are unavailable. It includes logic to protect URLs from being split via `protect_urls`. [src/memos/chunkers/simple_chunker.py:4-113]()

### Embedding Generation
Once text is chunked or extracted, it is passed to the `EmbedderFactory`. 
*   **Vectorization**: The `embedder.embed()` function generates vectors stored in the `metadata.embedding` field. [src/memos/mem_reader/simple_struct.py:138]()
*   **Batch Processing**: `MultiModalStructMemReader._embed_memory_items` attempts batch embedding for efficiency, falling back to per-item calls on failure. [src/memos/mem_reader/multi_modal_struct.py:91-114]()
*   **Chunk Splitting**: If a single memory item exceeds `max_tokens`, `_split_large_memory_item` uses the configured chunker to divide the content while preserving metadata. [src/memos/mem_reader/multi_modal_struct.py:115-143]()

Sources: [src/memos/mem_reader/multi_modal_struct.py:91-143](), [src/memos/mem_reader/read_multi_modal/utils.py:134-181](), [src/memos/chunkers/simple_chunker.py:73-113]()

---

## Data Structures

### TextualMemoryItem
The final output of the pipeline is a `TextualMemoryItem`, which encapsulates the processed memory and its rich metadata defined in `TreeNodeTextualMemoryMetadata`. [src/memos/memories/textual/item.py:34-38]()

| Field | Description |
| :--- | :--- |
| `memory` | The refined text content (e.g., "The user planned a meeting for June 27"). |
| `metadata.key` | A unique, concise title for the memory. |
| `metadata.tags` | List of thematic keywords (e.g., `["planning", "deadline"]`). |
| `metadata.embedding` | The vector representation of the `memory` text. |
| `metadata.sources` | References to the original `SourceMessage`. |
| `metadata.memory_type` | Categorization: `LongTermMemory`, `UserMemory`, `SkillMemory`, etc. |

Sources: [src/memos/mem_reader/simple_struct.py:144-161](), [src/memos/memories/textual/item.py:18-38]()

### Code Entity Mapping

```mermaid
classDiagram
    class SimpleStructMemReader {
        +llm: BaseLLM
        +embedder: BaseEmbedder
        +chunker: BaseChunker
        +_process_chat_data(scene_data)
        +_build_node(idx, message)
    }
    class MultiModalStructMemReader {
        +multi_modal_parser: MultiModalParser
        +image_parser_llm: BaseLLM
        +_embed_memory_items(items)
        +_split_large_memory_item(item)
    }
    class MultiModalParser {
        +image_parser: ImageParser
        +file_content_parser: FileContentParser
        +parse(message, info)
    }
    class FileContentParser {
        +llm: BaseLLM
        +_get_doc_llm_response(chunk_text)
        +_handle_url(url_str)
    }
    class ImageParser {
        +llm: BaseLLM
        +parse_fine(message, info)
    }
    
    SimpleStructMemReader <|-- MultiModalStructMemReader
    MultiModalStructMemReader *-- MultiModalParser
    MultiModalParser *-- FileContentParser
    MultiModalParser *-- ImageParser
```

**Class Relationship Diagram**: Bridges the conceptual pipeline to specific code entities in the `memos.mem_reader` package.

Sources: [src/memos/mem_reader/simple_struct.py:166-187](), [src/memos/mem_reader/multi_modal_struct.py:34-89](), [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:33-81]()

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/chunkers/sentence_chunker.py](src/memos/chunkers/sentence_chunker.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/configs/vec_db.py](src/memos/configs/vec_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/memories/textual/preference.py](src/memos/memories/textual/preference.py)
- [src/memos/memories/textual/simple_preference.py](src/memos/memories/textual/simple_preference.py)
- [src/memos/multi_mem_cube/__init__.py](src/memos/multi_mem_cube/__init__.py)
- [src/memos/multi_mem_cube/composite_cube.py](src/memos/multi_mem_cube/composite_cube.py)
- [src/memos/multi_mem_cube/views.py](src/memos/multi_mem_cube/views.py)
- [src/memos/vec_dbs/milvus.py](src/memos/vec_dbs/milvus.py)
- [src/memos/vec_dbs/qdrant.py](src/memos/vec_dbs/qdrant.py)
- [tests/chunkers/test_sentence_chunker.py](tests/chunkers/test_sentence_chunker.py)
- [tests/configs/test_vec_db.py](tests/configs/test_vec_db.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/vec_dbs/test_qdrant.py](tests/vec_dbs/test_qdrant.py)

</details>



## Purpose and Scope

The **Storage Layer** in MemOS provides a high-level abstraction for persistent memory storage, encompassing graph database operations, vector similarity search, and multi-tenant data isolation. It is designed to be backend-agnostic, allowing the system to interface with various graph databases (Neo4j, PolarDB, PostgreSQL) and vector stores (Milvus, Qdrant) through a unified interface.

Key responsibilities include:
- **Graph Abstraction**: Providing a consistent `BaseGraphDB` interface for nodes and relationships [src/memos/graph_dbs/base.py:11-15]().
- **Multi-Backend Support**: Dynamic instantiation of storage engines via `GraphStoreFactory` [src/memos/graph_dbs/factory.py:12-27]().
- **Vector Integration**: Managing embeddings either natively within the graph (Enterprise/Vector-enabled editions) or via external vector databases (Community editions) [src/memos/graph_dbs/neo4j_community.py:33-37]().
- **Tenant Isolation**: Implementing physical (multi-database) or logical (shared database with `user_name` filtering) isolation [src/memos/configs/graph_db.py:17-45]().

---

## Storage Architecture

The storage layer follows a factory pattern where specific database implementations are hidden behind an abstract base class. This allows the core logic to remain independent of the underlying storage engine.

### Code Entity Relationship Diagram
This diagram maps the natural language concepts of "Storage Backends" to the specific Python classes and factory logic used in the codebase.

```mermaid
graph TD
    subgraph "Abstraction_Layer"
        BaseGraphDB["BaseGraphDB<br/>(Abstract Base Class)"]
        GraphStoreFactory["GraphStoreFactory<br/>from_config()"]
    end

    subgraph "Graph_Implementations"
        Neo4jGraphDB["Neo4jGraphDB<br/>(Enterprise/Native Vector)"]
        Neo4jCommunityGraphDB["Neo4jCommunityGraphDB<br/>(External Vector)"]
        PolarDBGraphDB["PolarDBGraphDB<br/>(Apache AGE/Postgres)"]
        PostgresGraphDB["PostgresGraphDB<br/>(pgvector Backend)"]
    end

    subgraph "Vector_Implementations"
        BaseVecDB["BaseVecDB<br/>(Abstract Interface)"]
        MilvusVecDB["MilvusVecDB"]
        QdrantVecDB["QdrantVecDB"]
    end

    GraphStoreFactory -->|"backend: 'neo4j'"| Neo4jGraphDB
    GraphStoreFactory -->|"backend: 'neo4j-community'"| Neo4jCommunityGraphDB
    GraphStoreFactory -->|"backend: 'polardb'"| PolarDBGraphDB
    GraphStoreFactory -->|"backend: 'postgres'"| PostgresGraphDB
    
    Neo4jCommunityGraphDB -->|"uses vec_db"| BaseVecDB
    BaseVecDB --> MilvusVecDB
    BaseVecDB --> QdrantVecDB
```
**Sources**: [src/memos/graph_dbs/factory.py:14-19](), [src/memos/graph_dbs/base.py:11-14](), [src/memos/graph_dbs/neo4j_community.py:37](), [src/memos/vec_dbs/milvus.py:13]()

---

## Storage Backends

### 1. PolarDB (Apache AGE)
The `PolarDBGraphDB` implementation leverages the **Apache AGE** extension for graph capabilities on top of a PostgreSQL-compatible engine.

- **Connection Pooling**: Uses `psycopg2.pool.ThreadedConnectionPool` with configurable `maxconn` and connection wait timeouts [src/memos/graph_dbs/polardb.py:192-193]().
- **Vector Handling**: Detects embedding dimensions (e.g., 1024) and converts them to SQL-compatible vector strings using `convert_to_vector` [src/memos/graph_dbs/polardb.py:93-109]().
- **Optimization**: Supports warm-up queries on startup (`warm_up_on_startup_by_full`) to reduce first-query planning latency [src/memos/graph_dbs/polardb.py:167-186]().
- **Query Construction**: Uses helper functions like `_build_lightweight_return_columns` to generate efficient SQL for Agtype properties [src/memos/graph_dbs/polardb.py:24-33]().

**Sources**: [src/memos/graph_dbs/polardb.py:125-186]()

### 2. Neo4j (Enterprise vs. Community)
MemOS provides two distinct Neo4j implementations based on available features:

| Feature | `Neo4jGraphDB` (Enterprise/V5.18+) | `Neo4jCommunityGraphDB` |
| :--- | :--- | :--- |
| **Vector Search** | Native via `vector.similarity.cosine()` [src/memos/graph_dbs/neo4j.py:102-103]() | External via `VecDBFactory` [src/memos/graph_dbs/neo4j_community.py:37]() |
| **Multi-DB** | Supported (Physical Isolation) [src/memos/configs/graph_db.py:53-60]() | Not Supported [src/memos/configs/graph_db.py:99-100]() |
| **Index Creation** | Native Vector Indexes [src/memos/graph_dbs/neo4j.py:142-154]() | Basic Property Indexes only [src/memos/graph_dbs/neo4j_community.py:41-52]() |

**Sources**: [src/memos/graph_dbs/neo4j.py:99-154](), [src/memos/graph_dbs/neo4j_community.py:22-52](), [src/memos/configs/graph_db.py:17-104]()

### 3. Vector Databases
When using backends without native graph-vector integration (like Neo4j Community), MemOS utilizes standalone vector stores.
- **Milvus**: Supports dense, sparse (BM25), and hybrid search using `MilvusClient`. It implements schema creation for `memory`, `vector`, and `sparse_vector` fields [src/memos/vec_dbs/milvus.py:13-67]().
- **Qdrant**: Used as an alternative high-performance vector backend, particularly in preference memory modules [src/memos/memories/textual/preference.py:42]().

---

## Data Flow: Adding Memories

The process of adding a memory involves metadata normalization, embedding extraction, and dual-writing to graph and vector stores where applicable.

### Memory Insertion Flow
This diagram bridges the "Natural Language Space" (adding a memory) to the "Code Entity Space" (specific methods and data transformations).

```mermaid
sequenceDiagram
    participant MM as "PreferenceTextMemory"
    participant GS as "Neo4jCommunityGraphDB"
    participant VDB as "MilvusVecDB"
    participant DB as "Neo4j Instance"

    MM->>GS: add_node(id, memory, metadata)
    GS->>GS: _prepare_node_metadata(metadata)
    Note right of GS: Normalize timestamps &<br/>float embeddings
    GS->>GS: _flatten_info_fields(metadata)
    
    alt Vector Sync
        GS->>VDB: add([VecDBItem])
        VDB-->>GS: vector_sync: "success"
    end
    
    GS->>DB: MERGE (n:Memory {id: $id}) SET n += $metadata
    DB-->>GS: Transaction Committed
    GS-->>MM: Success
```
**Sources**: [src/memos/graph_dbs/neo4j_community.py:54-117](), [src/memos/graph_dbs/neo4j.py:23-46](), [src/memos/memories/textual/preference.py:163-169]()

---

## Multi-Tenancy and Isolation

MemOS handles multi-tenancy through the `BaseGraphDBConfig` hierarchy, allowing for flexible deployment strategies.

### Isolation Strategies

1.  **Physical Isolation (`use_multi_db = True`)**:
    *   Each tenant is assigned a unique `db_name`. In Neo4j Enterprise, this maps to a separate database instance [src/memos/configs/graph_db.py:53-60]().
    *   In PolarDB, the connection pool connects specifically to the tenant's `db_name` [src/memos/graph_dbs/polardb.py:138-152]().
2.  **Logical Isolation (`use_multi_db = False`)**:
    *   All tenants share a single database instance.
    *   Every node is tagged with a `user_name` property [src/memos/graph_dbs/neo4j_community.py:58-59]().
    *   The storage layer automatically injects `user_name` filters into queries (e.g., `WHERE n.user_name = $user_name`) [src/memos/graph_dbs/neo4j.py:164-165]().

**Sources**: [src/memos/configs/graph_db.py:17-69](), [src/memos/graph_dbs/polardb.py:138-152](), [src/memos/graph_dbs/neo4j.py:158-166]()

---

## Implementation Details

### Metadata Normalization and Sanitization
Before storage, metadata is processed to ensure consistency across different database types.
- **Timestamps**: `_prepare_node_metadata` ensures `created_at` and `updated_at` are present in ISO 8601 format [src/memos/graph_dbs/neo4j.py:30-35]().
- **Flattening**: The `_flatten_info_fields` function moves nested keys from an `info` dictionary to the top-level metadata to enable easier property indexing [src/memos/graph_dbs/neo4j.py:48-72]().
- **Sanitization**: `_sanitize_neo4j_value` converts Python dictionaries and lists into JSON strings, as Neo4j properties do not support nested structures [src/memos/graph_dbs/neo4j.py:75-91]().

### Batch Operations
To optimize performance, backends implement batch methods:
- `add_nodes_batch`: In `Neo4jCommunityGraphDB`, this prepares a list of `VecDBItem` for the vector store and uses a single Neo4j `UNWIND` query to insert multiple nodes [src/memos/graph_dbs/neo4j_community.py:119-181]().
- **PolarDB Batching**: `PolarDBGraphDB` utilizes specialized logic to build return columns and decode values for efficient bulk operations [src/memos/graph_dbs/polardb.py:24-44]().

### Composite Storage Views
In multi-cube environments, the `CompositeCubeView` handles fan-out operations to multiple storage backends.
- **Fan-out Write**: `add_memories` iterates through all registered `cube_views` to persist data across multiple cubes [src/memos/multi_mem_cube/composite_cube.py:29-44]().
- **Parallel Search**: `search_memories` uses a `ContextThreadPoolExecutor` to query multiple cubes concurrently, merging results from `text_mem`, `act_mem`, and `pref_mem` [src/memos/multi_mem_cube/composite_cube.py:46-83]().

**Sources**: [src/memos/graph_dbs/neo4j.py:16-96](), [src/memos/graph_dbs/neo4j_community.py:119-181](), [src/memos/graph_dbs/polardb.py:24-44](), [src/memos/multi_mem_cube/composite_cube.py:18-83]()

---

# Page: Search and Retrieval System

# Search and Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/configs/memory.py](src/memos/configs/memory.py)
- [src/memos/mem_reader/strategy_struct.py](src/memos/mem_reader/strategy_struct.py)
- [src/memos/memories/textual/simple_tree.py](src/memos/memories/textual/simple_tree.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py](src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [src/memos/reranker/base.py](src/memos/reranker/base.py)
- [src/memos/reranker/concat.py](src/memos/reranker/concat.py)
- [src/memos/reranker/cosine_local.py](src/memos/reranker/cosine_local.py)
- [src/memos/reranker/factory.py](src/memos/reranker/factory.py)
- [src/memos/reranker/http_bge.py](src/memos/reranker/http_bge.py)
- [src/memos/reranker/http_bge_strategy.py](src/memos/reranker/http_bge_strategy.py)
- [src/memos/reranker/noop.py](src/memos/reranker/noop.py)
- [src/memos/reranker/strategies/__init__.py](src/memos/reranker/strategies/__init__.py)
- [src/memos/reranker/strategies/base.py](src/memos/reranker/strategies/base.py)
- [src/memos/reranker/strategies/concat_background.py](src/memos/reranker/strategies/concat_background.py)
- [src/memos/templates/mem_reader_strategy_prompts.py](src/memos/templates/mem_reader_strategy_prompts.py)

</details>



The Search and Retrieval System implements hybrid memory search with multi-strategy recall, intelligent reranking, and deduplication. It orchestrates parallel retrieval across graph databases, vector stores, keyword indices, and external sources to find relevant memories based on user queries.

For information about memory processing and extraction, see **4.3 Memory Processing Pipeline**. For storage layer details, see **4.4 Storage Layer**. For API endpoints, see **5.1 REST API Endpoints**.

---

## Architecture Overview

The search system operates across multiple layers, from API request handling to parallel retrieval execution.

### High-Level Search Architecture

```mermaid
graph TB
    APIRequest["APISearchRequest<br/>src/memos/api/product_models.py"]
    SearchHandler["SearchHandler<br/>src/memos/api/handlers/search_handler.py"]
    SingleCubeView["SingleCubeView<br/>src/memos/multi_mem_cube/single_cube.py"]
    TreeTextMemory["TreeTextMemory<br/>src/memos/memories/textual/tree.py"]
    Searcher["AdvancedSearcher<br/>src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py"]
    
    TaskGoalParser["TaskGoalParser<br/>src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py"]
    GraphMemoryRetriever["GraphMemoryRetriever<br/>src/memos/memories/textual/tree_text_memory/retrieve/recall.py"]
    Reranker["BaseReranker<br/>src/memos/reranker/base.py"]
    
    subgraph "Retrieval Paths (Parallel Execution)"
        PathA["WorkingMemory"]
        PathB["LongTermMemory + UserMemory"]
        PathC["Internet (OuterMemory)"]
        PathD["ToolMemory"]
        PathE["SkillMemory"]
        PathF["PreferenceMemory"]
    end
    
    subgraph "Retrieval Methods (GraphMemoryRetriever)"
        GraphRecall["_graph_recall<br/>Keys/Tags matching"]
        VectorRecall["_vector_recall<br/>Embedding similarity"]
        BM25Recall["_bm25_recall<br/>Keyword scoring"]
        FulltextRecall["_fulltext_recall<br/>PostgreSQL tsquery"]
    end
    
    GraphDB["Neo4jGraphDB / PolarDB / Postgres<br/>src/memos/graph_dbs/"]
    
    APIRequest --> SearchHandler
    SearchHandler --> SingleCubeView
    SingleCubeView --> TreeTextMemory
    TreeTextMemory --> Searcher
    
    Searcher --> TaskGoalParser
    Searcher --> PathA
    Searcher --> PathB
    Searcher --> PathC
    Searcher --> PathD
    Searcher --> PathE
    Searcher --> PathF
    
    PathA --> GraphMemoryRetriever
    PathB --> GraphMemoryRetriever
    PathD --> GraphMemoryRetriever
    PathE --> GraphMemoryRetriever
    PathF --> GraphMemoryRetriever
    
    GraphMemoryRetriever --> GraphRecall
    GraphMemoryRetriever --> VectorRecall
    GraphMemoryRetriever --> BM25Recall
    GraphMemoryRetriever --> FulltextRecall
    
    GraphRecall --> GraphDB
    VectorRecall --> GraphDB
    BM25Recall --> GraphDB
    FulltextRecall --> GraphDB
```

**Sources:** [src/memos/api/product_models.py:257-285](), [src/memos/multi_mem_cube/single_cube.py:89-134](), [src/memos/memories/textual/tree.py:157-231](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184]()

---

## Core Components

### Searcher Class

The `Searcher` class is the main orchestrator for all search operations. It coordinates task parsing, parallel retrieval across multiple paths, reranking, and deduplication.

| Component | Description | Location |
|-----------|-------------|----------|
| `Searcher.__init__` | Initializes dispatcher LLM, graph store, embedder, reranker, and search strategies (cot, fast_graph, fulltext) | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:47-79]() |
| `Searcher.search` | Main search entry point with mode selection (`fast` vs `fine`) | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:191-213]() |
| `Searcher.retrieve` | Executes the task parsing and path retrieval logic | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155]() |
| `Searcher.post_retrieve` | Applies deduplication, sorting, and usage tracking | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:157-189]() |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-213]()

### TaskGoalParser

The `TaskGoalParser` transforms natural language queries into structured search goals using `ParsedTaskGoal` objects. It is invoked during the `_parse_task` phase of retrieval.

| Mode | Strategy | Description |
|------|----------|-------------|
| `fast` | `_parse_fast` | Uses simple tokenization and keyword extraction via `FastTokenizer` | [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:55-82]() |
| `fine` | `_parse_fine` | Invokes LLM to extract complex `memories`, `keys`, `tags`, and `internet_search` flags | [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:83-106]() |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:64-64](), [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:18-135]()

### GraphMemoryRetriever Class

The `GraphMemoryRetriever` implements hybrid retrieval, combining multiple search strategies in parallel to maximize recall.

| Method | Strategy | Description |
|--------|----------|-------------|
| `_graph_recall` | Structured | Matches keys/tags from `ParsedTaskGoal` against node metadata | [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:134-141]() |
| `_vector_recall` | Similarity | Embedding-based vector search across memory scopes | [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:142-151]() |
| `_bm25_recall` | Keyword | Uses `EnhancedBM25` for term-frequency based scoring | [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:152-161]() |
| `_fulltext_recall` | Fulltext | Uses database-specific fulltext search (e.g., PostgreSQL `tsquery`) | [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:162-171]() |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:61-184]()

---

## Search Flow

### Request Flow from API to Results

```mermaid
sequenceDiagram
    participant API as "POST /product/search"
    participant SH as "SearchHandler"
    participant SCV as "SingleCubeView"
    participant TTM as "TreeTextMemory"
    participant S as "Searcher"
    participant GMR as "GraphMemoryRetriever"
    participant DB as "GraphDB"
    
    API->>SH: APISearchRequest(query, top_k, mode)
    
    SH->>SCV: search_memories(search_req)
    SCV->>SCV: resolve_filter_for_cube(search_req.filter, cube_id)
    SCV->>SCV: _search_text(search_req, user_context, mode)
    
    SCV->>TTM: search(query, top_k, mode, ...)
    TTM->>S: search(query, top_k, mode, ...)
    
    S->>S: _parse_task(query, mode)
    Note over S: TaskGoalParser extracts keys/tags
    
    par Parallel Path Retrieval
        S->>GMR: retrieve(scope="WorkingMemory")
        S->>GMR: retrieve(scope="LongTermMemory")
        S->>GMR: retrieve(scope="UserMemory")
        S->>GMR: retrieve(scope="PreferenceMemory")
    end
    
    GMR->>DB: Hybrid retrieval (Graph+Vector+BM25)
    DB-->>GMR: Memory Items
    GMR-->>S: List[TextualMemoryItem]
    
    S->>S: post_retrieve()
    Note over S: Deduplication + Sort + Trim
    
    S-->>TTM: List[TextualMemoryItem]
    TTM-->>SCV: List[TextualMemoryItem]
    SCV-->>SH: memories_result
    
    SH-->>API: SearchResponse
```

**Sources:** [src/memos/api/routers/server_router.py:111-119](), [src/memos/multi_mem_cube/single_cube.py:89-134](), [src/memos/memories/textual/tree.py:157-231](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:191-213](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184]()

---

## Deduplication and Reranking

### Deduplication Strategies

The system implements deduplication within the `Searcher.post_retrieve` method to ensure result diversity.

| Method | Logic | Description |
|----------|-------|-------------|
| `_deduplicate_results` | Similarity-based | Filters redundant memories before final sorting. | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:172-175]() |
| `dedup="no"` | Pass-through | Skips deduplication if requested. | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:172-173]() |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:157-189]()

### Reranking

Reranking occurs via the `_maybe_rerank` method in the `Searcher` class, which delegates to a `BaseReranker` implementation.

| Backend | Class | Description |
|-----------|---------|---------------|
| `http_bge` | `HTTPBGEReranker` | Sends (query, documents) to a remote HTTP endpoint for cross-encoder scoring. Supports metadata boosting. | [src/memos/reranker/http_bge.py:52-160]() |
| `cosine_local` | `CosineLocalReranker` | Local numpy-based cosine similarity reranking using embedded representations. | [src/memos/reranker/factory.py:44-50]() |
| `noop` | `NoopReranker` | Disables reranking, returning original order. | [src/memos/reranker/factory.py:51-53]() |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96](), [src/memos/reranker/factory.py:23-72](), [src/memos/reranker/http_bge.py:133-160]()

---

## Configuration and Initialization

### Component Initialization

Search components are typically initialized within the `TreeTextMemory` constructor based on a `TreeTextMemoryConfig`.

| Component | Factory/Method | Description |
|-----------|----------------|-------------|
| LLM | `LLMFactory.from_config` | Extractor and Dispatcher LLMs | [src/memos/memories/textual/tree.py:49-54]() |
| Embedder | `EmbedderFactory.from_config` | Embedding generation for vector search | [src/memos/memories/textual/tree.py:55-55]() |
| Graph Store | `GraphStoreFactory.from_config` | Neo4j, PolarDB, or Postgres backend | [src/memos/memories/textual/tree.py:56-56]() |
| Reranker | `RerankerFactory.from_config` | Scoring engine | [src/memos/memories/textual/tree.py:63-75]() |
| BM25 | `EnhancedBM25` | Keyword indexer (if enabled in strategy) | [src/memos/memories/textual/tree.py:59-61]() |

**Sources:** [src/memos/memories/textual/tree.py:42-102]()

### Search Strategy Options

The search behavior is controlled via the `search_strategy` dictionary in the configuration:

*   **cot**: Enable Chain-of-Thought reasoning for retrieval (`vec_cot`). [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:73-73]()
*   **fast_graph**: Use optimized graph lookup paths. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:74-74]()
*   **fulltext**: Enable database fulltext indexing support. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:75-75]()
*   **bm25**: Enable BM25 keyword retrieval. [src/memos/memories/textual/tree.py:59-61]()

**Sources:** [src/memos/memories/textual/tree.py:58-61](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:71-79]()

---

# Page: Memory Scheduling System

# Memory Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/api_w_scheduler.py](examples/mem_scheduler/api_w_scheduler.py)
- [src/memos/configs/mem_scheduler.py](src/memos/configs/mem_scheduler.py)
- [src/memos/mem_scheduler/analyzer/api_analyzer.py](src/memos/mem_scheduler/analyzer/api_analyzer.py)
- [src/memos/mem_scheduler/base_scheduler.py](src/memos/mem_scheduler/base_scheduler.py)
- [src/memos/mem_scheduler/general_modules/api_misc.py](src/memos/mem_scheduler/general_modules/api_misc.py)
- [src/memos/mem_scheduler/general_modules/misc.py](src/memos/mem_scheduler/general_modules/misc.py)
- [src/memos/mem_scheduler/general_scheduler.py](src/memos/mem_scheduler/general_scheduler.py)
- [src/memos/mem_scheduler/monitors/dispatcher_monitor.py](src/memos/mem_scheduler/monitors/dispatcher_monitor.py)
- [src/memos/mem_scheduler/monitors/general_monitor.py](src/memos/mem_scheduler/monitors/general_monitor.py)
- [src/memos/mem_scheduler/optimized_scheduler.py](src/memos/mem_scheduler/optimized_scheduler.py)
- [src/memos/mem_scheduler/orm_modules/api_redis_model.py](src/memos/mem_scheduler/orm_modules/api_redis_model.py)
- [src/memos/mem_scheduler/orm_modules/base_model.py](src/memos/mem_scheduler/orm_modules/base_model.py)
- [src/memos/mem_scheduler/schemas/api_schemas.py](src/memos/mem_scheduler/schemas/api_schemas.py)
- [src/memos/mem_scheduler/schemas/general_schemas.py](src/memos/mem_scheduler/schemas/general_schemas.py)
- [src/memos/mem_scheduler/schemas/message_schemas.py](src/memos/mem_scheduler/schemas/message_schemas.py)
- [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py](src/memos/mem_scheduler/task_schedule_modules/dispatcher.py)
- [src/memos/mem_scheduler/task_schedule_modules/local_queue.py](src/memos/mem_scheduler/task_schedule_modules/local_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py](src/memos/mem_scheduler/task_schedule_modules/redis_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/task_queue.py](src/memos/mem_scheduler/task_schedule_modules/task_queue.py)
- [src/memos/mem_scheduler/utils/api_utils.py](src/memos/mem_scheduler/utils/api_utils.py)
- [src/memos/mem_scheduler/utils/monitor_event_utils.py](src/memos/mem_scheduler/utils/monitor_event_utils.py)
- [src/memos/mem_scheduler/webservice_modules/redis_service.py](src/memos/mem_scheduler/webservice_modules/redis_service.py)
- [tests/mem_scheduler/test_config.py](tests/mem_scheduler/test_config.py)
- [tests/mem_scheduler/test_dispatcher.py](tests/mem_scheduler/test_dispatcher.py)
- [tests/mem_scheduler/test_scheduler.py](tests/mem_scheduler/test_scheduler.py)

</details>



## Purpose and Scope

The Memory Scheduling System is a critical component of MemOS, responsible for managing asynchronous task execution with priority-based routing, parallel dispatching, and distributed queue processing [src/memos/mem_scheduler/base_scheduler.py:69-77](). This system orchestrates how memory operations (such as adding memories, searching, or reorganizing) are submitted, queued, dispatched to specialized handlers, and tracked through completion.

It provides a unified interface for both local in-memory execution and distributed Redis Stream-based processing, ensuring that memory-intensive operations do not block the main API response cycle [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:24-49]().

**Sources:** [src/memos/mem_scheduler/base_scheduler.py:69-77](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:24-49]()

---

## System Architecture

The Memory Scheduling System consists of several interconnected modules that bridge the gap between high-level API requests and low-level memory operations.

### Natural Language Space to Code Entity Space Mapping

The following diagram maps high-level system concepts to the specific Python classes and modules that implement them.

**Diagram: System Name to Code Entity Mapping**
```mermaid
graph LR
    subgraph "High-Level System"
        TaskScheduler["Task Scheduler"]
        MessageQueue["Message Queue"]
        TaskExecutor["Task Executor"]
        LifecycleTracker["Lifecycle Tracker"]
    end
    
    subgraph "Code Entity Space"
        GeneralScheduler["GeneralScheduler<br/>(general_scheduler.py)"]
        ScheduleTaskQueue["ScheduleTaskQueue<br/>(task_queue.py)"]
        SchedulerDispatcher["SchedulerDispatcher<br/>(dispatcher.py)"]
        TaskStatusTracker["TaskStatusTracker<br/>(status_tracker.py)"]
    end
    
    TaskScheduler --- GeneralScheduler
    MessageQueue --- ScheduleTaskQueue
    TaskExecutor --- SchedulerDispatcher
    LifecycleTracker --- TaskStatusTracker
```
**Sources:** [src/memos/mem_scheduler/general_scheduler.py:16-17](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:23-24](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:38-49](), [src/memos/mem_scheduler/utils/status_tracker.py:1-20]()

### Component Interaction Diagram

The following diagram illustrates the data flow from message submission to final execution.

**Diagram: Scheduler Data Flow**
```mermaid
graph TB
    subgraph "Scheduler Core"
        BaseScheduler["BaseScheduler<br/>(base_scheduler.py)"]
        GeneralScheduler["GeneralScheduler<br/>(general_scheduler.py)"]
    end
    
    subgraph "Queue Layer"
        TaskQueue["ScheduleTaskQueue<br/>(Facade)"]
        RedisQueue["SchedulerRedisQueue<br/>(Redis Streams)"]
        LocalQueue["SchedulerLocalQueue<br/>(In-memory)"]
    end
    
    subgraph "Execution Layer"
        Dispatcher["SchedulerDispatcher"]
        ThreadPool["ContextThreadPoolExecutor"]
        Handlers["Task Handlers<br/>(QUERY/ANSWER/ADD)"]
    end
    
    BaseScheduler --> GeneralScheduler
    GeneralScheduler --> TaskQueue
    TaskQueue --> RedisQueue
    TaskQueue --> LocalQueue
    
    GeneralScheduler --> Dispatcher
    Dispatcher --> ThreadPool
    ThreadPool --> Handlers
    
    Handlers -.-> StatusTracker["TaskStatusTracker"]
```

**Sources:** [src/memos/mem_scheduler/base_scheduler.py:138-154](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:37-48](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:145-154]()

---

## Core Components

### GeneralScheduler

`GeneralScheduler` is the primary implementation used in MemOS [src/memos/mem_scheduler/general_scheduler.py:16-17](). It inherits from `BaseScheduler` and is responsible for registering the specific task handlers that perform memory operations.

**Key Responsibilities:**
- **Handler Registration:** It builds a dispatch map connecting task labels (e.g., `QUERY_TASK_LABEL`) to internal consumer methods via `SchedulerHandlerRegistry` [src/memos/mem_scheduler/general_scheduler.py:47-48]().
- **Service Injection:** It provides `SchedulerHandlerServices` and `SchedulerHandlerContext` to handlers, giving them access to memory cubes, retrievers, searchers, and feedback servers [src/memos/mem_scheduler/general_scheduler.py:23-45]().

**Sources:** [src/memos/mem_scheduler/general_scheduler.py:16-48]()

### ScheduleTaskQueue

The `ScheduleTaskQueue` acts as a facade that abstracts the underlying queue implementation [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:24-49]().

| Implementation | Class | Use Case |
| :--- | :--- | :--- |
| **Redis Streams** | `SchedulerRedisQueue` | Production environments, distributed scaling, and persistence [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:34-44](). |
| **In-Memory** | `SchedulerLocalQueue` | Local development or lightweight single-instance deployments [src/memos/mem_scheduler/task_schedule_modules/local_queue.py:48-48](). |

**Sources:** [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:24-49](), [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:34-44]()

---

## Redis Streams & Async Processing

When `use_redis_queue` is enabled (configured via `DEFAULT_USE_REDIS_QUEUE` [src/memos/mem_scheduler/schemas/general_schemas.py:26-26]()), the system leverages Redis Streams for high-performance, multi-tenant task management [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:38-44]().

### Stream Key Strategy
Streams are logically partitioned using a specific key prefix strategy. The `stream_key_prefix` is used to filter and manage different task streams [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:73-75]().

### Task Broker & Consumption
The `SchedulerRedisQueue` implements logic to manage distributed tasks:
1. **Connection Management:** Automatically initializes Redis connections and checks for server features like `xautoclaim` (v6.2+) [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:120-122](), [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:167-176]().
2. **Task Refilling:** Uses an internal `_refill_thread` and `message_pack_cache` to asynchronously fetch message packs from Redis to maintain throughput [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:93-98](), [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:130-132]().
3. **Orchestration:** Integrates with `SchedulerOrchestrator` to manage task dependencies and flow [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:134-134]().

**Sources:** [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:38-176](), [src/memos/mem_scheduler/schemas/general_schemas.py:26-26]()

---

## Dispatcher and Task Execution

The `SchedulerDispatcher` is the execution engine that manages a `ContextThreadPoolExecutor` [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:81-87]().

### Execution Flow

1. **Task Wrapping:** Every handler call is wrapped in `_create_task_wrapper` to track execution and capture results [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:122-132]().
2. **Context Propagation:** The wrapper ensures that `trace_id` and `user_context` are propagated to the execution thread using `set_request_context` for consistent logging [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:144-150]().
3. **Status Updates:** The dispatcher updates the `TaskStatusTracker` when a task starts (`task_started`) and handles completion states [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:137-139]().
4. **Metrics:** Wait durations (time spent in queue) are observed and recorded via `metrics.observe_task_wait_duration` [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:172-173]().

**Sources:** [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:81-174]()

### Code Entity to Execution State Mapping

This diagram maps code entities to the lifecycle states of a memory task.

**Diagram: Task Lifecycle in Code**
```mermaid
graph TD
    subgraph "Submission"
        API["API Request (e.g., APISearchRequest)"]
        Submit["ScheduleTaskQueue.submit_messages()"]
    end
    
    subgraph "Queued State"
        Redis["Redis Stream (SchedulerRedisQueue)"]
        Local["Local Queue (SchedulerLocalQueue)"]
    end
    
    subgraph "Execution State"
        Dispatch["Dispatcher.dispatch()"]
        Run["_create_task_wrapper()"]
        Handler["Registered Handler (via SchedulerHandlerRegistry)"]
    end
    
    subgraph "Completion State"
        Ack["ScheduleTaskQueue.ack_message()"]
        Status["TaskStatusTracker.task_completed()"]
    end
    
    API --> Submit
    Submit --> Redis
    Submit --> Local
    Redis --> Dispatch
    Local --> Dispatch
    Dispatch --> Run
    Run --> Handler
    Handler --> Ack
    Ack --> Status
```

**Sources:** [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:98-161](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:122-154](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:71-89]()

---

## Optimized Scheduler

The `OptimizedScheduler` extends `GeneralScheduler` to provide specialized logic for API-driven memory operations and session-based history management [src/memos/mem_scheduler/optimized_scheduler.py:37-38]().

- **Mixed Search:** Implements a "fast search + async fine search" pattern. It performs a fast retrieval immediately and submits a background task for more intensive "fine" searching and history reranking [src/memos/mem_scheduler/optimized_scheduler.py:117-123]().
- **History Management:** Uses `history_memory_turns` and `api_module` to incorporate previous conversation context into memory retrieval [src/memos/mem_scheduler/optimized_scheduler.py:43-51]().
- **Async Task Submission:** Specifically handles `API_MIX_SEARCH_TASK_LABEL` for background memory enhancement [src/memos/mem_scheduler/optimized_scheduler.py:64-91]().

**Sources:** [src/memos/mem_scheduler/optimized_scheduler.py:37-123]()

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/api_w_scheduler.py](examples/mem_scheduler/api_w_scheduler.py)
- [src/memos/api/context/dependencies.py](src/memos/api/context/dependencies.py)
- [src/memos/api/exceptions.py](src/memos/api/exceptions.py)
- [src/memos/api/handlers/scheduler_handler.py](src/memos/api/handlers/scheduler_handler.py)
- [src/memos/api/middleware/request_context.py](src/memos/api/middleware/request_context.py)
- [src/memos/api/server_api.py](src/memos/api/server_api.py)
- [src/memos/context/context.py](src/memos/context/context.py)
- [src/memos/log.py](src/memos/log.py)
- [src/memos/mem_scheduler/base_scheduler.py](src/memos/mem_scheduler/base_scheduler.py)
- [src/memos/mem_scheduler/general_scheduler.py](src/memos/mem_scheduler/general_scheduler.py)
- [src/memos/mem_scheduler/schemas/general_schemas.py](src/memos/mem_scheduler/schemas/general_schemas.py)
- [src/memos/mem_scheduler/schemas/message_schemas.py](src/memos/mem_scheduler/schemas/message_schemas.py)
- [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py](src/memos/mem_scheduler/task_schedule_modules/dispatcher.py)
- [src/memos/mem_scheduler/task_schedule_modules/local_queue.py](src/memos/mem_scheduler/task_schedule_modules/local_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py](src/memos/mem_scheduler/task_schedule_modules/redis_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/task_queue.py](src/memos/mem_scheduler/task_schedule_modules/task_queue.py)
- [src/memos/mem_scheduler/utils/monitor_event_utils.py](src/memos/mem_scheduler/utils/monitor_event_utils.py)
- [src/memos/mem_scheduler/utils/status_tracker.py](src/memos/mem_scheduler/utils/status_tracker.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py)
- [src/memos/templates/advanced_search_prompts.py](src/memos/templates/advanced_search_prompts.py)
- [tests/api/test_scheduler_handler_allstatus.py](tests/api/test_scheduler_handler_allstatus.py)
- [tests/api/test_thread_context.py](tests/api/test_thread_context.py)
- [tests/test_log.py](tests/test_log.py)

</details>



This document covers MemOS's monitoring and logging infrastructure, which provides comprehensive observability for the asynchronous task processing system. The monitoring system tracks task lifecycle events, maintains task status in Redis, collects performance metrics, and provides real-time status APIs for clients.

For information about the Memory Scheduling System architecture, see [4.6](). For API reference, see [5.3]().

## Overview

The monitoring and logging system in MemOS consists of four main components:

1.  **MONITOR_EVENT System** - Structured event logging for task lifecycle tracking [src/memos/mem_scheduler/utils/monitor_event_utils.py:1-67]().
2.  **TaskStatusTracker** - Redis-based task status management and aggregation [src/memos/mem_scheduler/utils/status_tracker.py:1-150]().
3.  **Metrics Collection** - Performance metrics for task execution and queue operations [src/memos/mem_scheduler/utils/metrics.py:1-125]().
4.  **Web Log Integration** - Queue-based log submission for dashboard consumption via `BaseSchedulerWebLogMixin` [src/memos/mem_scheduler/base_scheduler.py:73-110]().

This system provides end-to-end visibility into async task processing, from message enqueue through completion or failure, enabling debugging, performance analysis, and user-facing status reporting.

## MONITOR_EVENT System

### Event Emission Architecture

The `MONITOR_EVENT` system provides structured logging for task lifecycle events. The `emit_monitor_event` function emits specially formatted log lines that can be consumed by log aggregation systems.

Title: MONITOR_EVENT Flow
```mermaid
graph TB
    subgraph "EventSources"
        TaskQueue["ScheduleTaskQueue.submit_messages"]
        Dispatcher["SchedulerDispatcher._create_task_wrapper"]
        RedisQueue["SchedulerRedisQueue.put"]
    end
    
    subgraph "emit_monitor_event"
        EmitCall["emit_monitor_event(event, msg, extra)"]
        BuildPayload["Build payload dict:<br/>event, ts, label, user_id<br/>mem_cube_id, item_id, task_id<br/>trace_id, stream_key"]
        MergeExtra["payload.update(extra)"]
        LogJSON["logger.info('MONITOR_EVENT ' + json.dumps(payload))"]
    end
    
    subgraph "EventTypes"
        EnqueueEvent["enqueue:<br/>enqueue_ts, event_duration_ms=0"]
        StartEvent["start:<br/>start_ts, start_delay_ms"]
        FinishEvent["finish:<br/>status=ok/fail<br/>exec_duration_ms"]
    end
    
    TaskQueue --> EmitCall
    Dispatcher --> EmitCall
    RedisQueue --> EmitCall
    
    EmitCall --> BuildPayload
    BuildPayload --> MergeExtra
    MergeExtra --> LogJSON
    
    LogJSON --> EnqueueEvent
    LogJSON --> StartEvent
    LogJSON --> FinishEvent
```
Sources: [src/memos/mem_scheduler/utils/monitor_event_utils.py:1-67](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:180-259](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:132-165]()

**Event Lifecycle:**

| Event | Trigger Point | Key Metrics | Implementation |
| :--- | :--- | :--- | :--- |
| `enqueue` | `ScheduleTaskQueue.submit_messages` | `enqueue_ts` | [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:132-136]() |
| `start` | `SchedulerDispatcher._create_task_wrapper` | `start_delay_ms` | [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:180-191]() |
| `finish` | `SchedulerDispatcher._create_task_wrapper` | `exec_duration_ms`, `status` | [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:206-259]() |

### Event Timing Calculation

The `SchedulerDispatcher` calculates latency metrics by comparing timestamps across the lifecycle:
*   **Wait Duration**: `now - enq_epoch`. Recorded via `metrics.observe_task_wait_duration` [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:172-173]().
*   **Start Delay**: `start_time - dequeue_ts`. Captures thread pool scheduling overhead [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:177-178]().
*   **Execution Duration**: `finish_time - start_time`. Handler execution time [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:204]().

Sources: [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:152-204]()

## TaskStatusTracker

### Redis-Based Status Management

The `TaskStatusTracker` provides a persistent view of task states using Redis. It is used by the `SchedulerDispatcher` to update status as tasks progress. The API layer interacts with this tracker via `handle_scheduler_allstatus` to provide aggregated metrics [src/memos/api/handlers/scheduler_handler.py:38-51]().

Title: Task Status Lifecycle in Code
```mermaid
graph LR
    subgraph "StatusTransitions"
        Queued["TaskStatusTracker.task_queued()"]
        Started["TaskStatusTracker.task_started()"]
        Completed["TaskStatusTracker.task_completed()"]
        Failed["TaskStatusTracker.task_failed()"]
    end

    subgraph "RedisState"
        TaskMeta["memos:task_meta:{user_id}"]
        TaskIndex["memos:task_index:{user_id}"]
    end

    Queued --> Started
    Started --> Completed
    Started --> Failed
    
    Queued -.-> TaskMeta
    Started -.-> TaskMeta
    Completed -.-> TaskMeta
    Failed -.-> TaskMeta
```
Sources: [src/memos/mem_scheduler/utils/status_tracker.py:1-150](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:137-139](), [src/memos/api/handlers/scheduler_handler.py:38-51]()

### Status Aggregation Logic
The system supports two aggregation paths for the `/allstatus` API:
1. **Redis Streaming**: Direct `SCAN` and `HSCAN` of `memos:task_meta:*` keys to aggregate counts without loading full payloads into memory [src/memos/api/handlers/scheduler_handler.py:72-129]().
2. **Local Fallback**: Aggregating from in-memory structures if Redis is not configured [src/memos/api/handlers/scheduler_handler.py:133-139]().

## Metrics Collection

MemOS uses a centralized `metrics` module [src/memos/mem_scheduler/utils/metrics.py:1-125]() to export performance data using `prometheus_client`.

*   **Task Wait Duration**: Summary of time spent in queue [src/memos/mem_scheduler/utils/metrics.py:29-33]().
*   **Task Execution Duration**: Summary of handler run time [src/memos/mem_scheduler/utils/metrics.py:23-27]().
*   **Task Success/Failure**: Counters for task outcomes, labeled by `user_id`, `task_type`, and `error_type` [src/memos/mem_scheduler/utils/metrics.py:35-45]().
*   **Internal Operations**: A `TimingSpan` context manager allows measuring specific code blocks [src/memos/mem_scheduler/utils/metrics.py:98-125]().

The `BaseScheduler` initializes these metrics and provides them to the dispatcher [src/memos/mem_scheduler/base_scheduler.py:136-154]().

Sources: [src/memos/mem_scheduler/base_scheduler.py:136-154](), [src/memos/mem_scheduler/utils/metrics.py:1-125](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:172-218]()

## Web Log Integration

The `BaseScheduler` maintains an `AutoDroppingQueue` for logs intended for the web dashboard [src/memos/mem_scheduler/base_scheduler.py:105-110]().

*   **Submission**: Handlers or the dispatcher call `_submit_web_logs` to enqueue `ScheduleLogForWebItem` objects [src/memos/mem_scheduler/base_scheduler.py:152]().
*   **Data Structure**: Web logs include current memory sizes (e.g., `long_term_memory_size`, `working_memory_size`) and capacities to visualize memory growth [src/memos/mem_scheduler/schemas/message_schemas.py:21-35]().
*   **Automatic Completion Logs**: The `SchedulerDispatcher` generates web logs when a business task is fully completed or fails [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:289-381]().

Sources: [src/memos/mem_scheduler/base_scheduler.py:105-154](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:289-381](), [src/memos/mem_scheduler/schemas/message_schemas.py:21-35]()

## Context-Aware Logging

MemOS implements a context-aware logging system that propagates request metadata (trace IDs, user names) through the asynchronous pipeline.

*   **Context Middleware**: `RequestContextMiddleware` extracts `trace_id` from headers (priority: `g-trace-id` > `x-trace-id` > `trace-id`) and sets it in the thread-local context [src/memos/api/middleware/request_context.py:21-68]().
*   **Context Filter**: The `ContextFilter` class in `memos.log` automatically attaches `trace_id`, `user_name`, and `api_path` to every log record [src/memos/log.py:118-135]().
*   **Async Propagation**: When the dispatcher starts a task, it recreates the `RequestContext` using the `trace_id` stored in the `ScheduleMessageItem` [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:142-150]().
*   **Custom Logger**: A `CustomLoggerRequestHandler` can send logs to an external URL (configured via `CUSTOM_LOGGER_URL`) asynchronously using a `ThreadPoolExecutor` [src/memos/log.py:138-190]().

Title: Log Context Propagation
```mermaid
graph TD
    HTTP["FastAPI Request"] --> MW["RequestContextMiddleware"]
    MW -->|Set ThreadLocal| RC["RequestContext"]
    RC -->|Log Record| CF["ContextFilter"]
    CF -->|Format| STD["Standard Formatter"]
    
    RC -->|Store in Msg| MSG["ScheduleMessageItem.trace_id"]
    MSG -->|Queue| REDIS["Redis Stream"]
    REDIS -->|Dequeue| DISP["SchedulerDispatcher"]
    DISP -->|Restore ThreadLocal| RC2["RequestContext"]
    RC2 -->|Log Record| CF2["ContextFilter"]
```
Sources: [src/memos/api/middleware/request_context.py:21-68](), [src/memos/log.py:118-190](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:142-150]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/base_handler.py](src/memos/api/handlers/base_handler.py)
- [src/memos/api/handlers/component_init.py](src/memos/api/handlers/component_init.py)
- [src/memos/api/handlers/formatters_handler.py](src/memos/api/handlers/formatters_handler.py)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/handlers/search_handler.py](src/memos/api/handlers/search_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py](src/memos/mem_scheduler/general_modules/init_components_for_scheduler.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)

</details>



This page provides a comprehensive reference for all APIs available in MemOS. It covers the REST API endpoints, configuration interfaces, and client integration patterns that enable interaction with the MemOS system.

**Scope**: This page introduces the overall API architecture and common patterns. For detailed endpoint documentation, see [REST API Endpoints](#5.1). For Pydantic models and validation logic, see [Request and Response Models](#5.2). For scheduler monitoring, see [Scheduler Status API](#5.3). For SDK usage, see [Client Integration](#5.4). For the Model Context Protocol, see [MCP Server](#5.5).

---

## API Architecture Overview

MemOS exposes a multi-layered API architecture consisting of FastAPI routers, request/response models, and specialized handlers that bridge the web layer to the core Memory Operating System.

```mermaid
graph TB
    subgraph "Client Space"
        SDK["MemOSClient<br/>(api/client.py)"]
        HTTP["HTTP Client<br/>(requests/curl)"]
    end
    
    subgraph "API Layer (Code Space)"
        Router["server_router.py<br/>(FastAPI APIRouter)"]
        HandlerDep["HandlerDependencies<br/>(DI Container)"]
    end
    
    subgraph "Logic Handlers"
        ChatH["ChatHandler<br/>(handlers/chat_handler.py)"]
        AddH["AddHandler<br/>(handlers/add_handler.py)"]
        SearchH["SearchHandler<br/>(handlers/search_handler.py)"]
        CubeH["CubeHandler<br/>(handlers/cube_handler.py)"]
    end
    
    subgraph "Core Entities"
        Scheduler["BaseScheduler<br/>(Task Management)"]
        Tracker["TaskStatusTracker<br/>(Redis Status)"]
        MemCube["NaiveMemCube<br/>(Memory Operations)"]
    end
    
    SDK --> Router
    HTTP --> Router
    Router --> HandlerDep
    
    HandlerDep --> ChatH
    HandlerDep --> AddH
    HandlerDep --> SearchH
    HandlerDep --> CubeH
    
    AddH --> Scheduler
    SearchH --> MemCube
    ChatH --> MemCube
    CubeH --> MemCube
```

**API Architecture**: The architecture uses a class-based handler pattern with dependency injection [src/memos/api/routers/server_router.py:4-12](). The `server_router.py` defines endpoints that delegate business logic to handlers like `ChatHandler`, `AddHandler`, and `SearchHandler` [src/memos/api/routers/server_router.py:80-95](). Components are initialized via `handlers.init_server()` [src/memos/api/handlers/component_init.py:109-124]() and wrapped in a `HandlerDependencies` container for injection [src/memos/api/routers/server_router.py:74-77]().

**Sources**: [src/memos/api/routers/server_router.py:1-96](), [src/memos/api/handlers/base_handler.py:18-74](), [src/memos/api/handlers/component_init.py:109-124]()

---

## Request/Response Model Hierarchy

All API interactions are governed by Pydantic models defined in `product_models.py`. These models handle validation, type safety, and backward compatibility for deprecated fields.

```mermaid
graph TD
    subgraph "Base Models"
        BR["BaseRequest<br/>(BaseModel)"]
        BResp["BaseResponse[T]<br/>(Generic)"]
    end
    
    subgraph "Functional Requests"
        ChatReq["ChatRequest<br/>(query, history, mode)"]
        AddReq["APIADDRequest<br/>(messages, async_mode)"]
        SearchReq["APISearchRequest<br/>(query, top_k)"]
        CubeReq["CreateCubeRequest<br/>(cube_name, owner_id)"]
    end
    
    subgraph "Functional Responses"
        ChatResp["APIChatCompleteResponse<br/>(BaseResponse[str])"]
        MemResp["MemoryResponse<br/>(BaseResponse[list])"]
        SearchResp["SearchResponse<br/>(BaseResponse[dict])"]
        CubeResp["CreateCubeResponse<br/>(BaseResponse[CreateCubeResponseData])"]
    end
    
    BR --> ChatReq
    BR --> AddReq
    BR --> SearchReq
    BR --> CubeReq
    
    BResp --> ChatResp
    BResp --> MemResp
    BResp --> SearchResp
    BResp --> CubeResp
```

**Request/Response Models**: The `BaseResponse` model provides a standardized envelope containing a `code` (status), `message`, and `data` payload [src/memos/api/product_models.py:20-27](). Models like `ChatRequest` include complex parameters for memory relevance filtering, such as the `relativity` threshold (default 0.45) which filters recalled memories based on metadata scores [src/memos/api/product_models.py:166-174]().

**Sources**: [src/memos/api/product_models.py:16-27](), [src/memos/api/product_models.py:136-174](), [src/memos/api/product_models.py:71-85]()

---

## API Endpoint Categories

MemOS organizes API endpoints into functional categories. For details, see [REST API Endpoints](#5.1).

| Category | Primary Endpoints | Handler Class / Module | Description |
| :--- | :--- | :--- | :--- |
| **Ingestion** | `/product/add` | `AddHandler` | Adds text, files, or messages to memory cubes [src/memos/api/routers/server_router.py:127-134](). |
| **Retrieval** | `/product/search`, `/product/get_memory` | `SearchHandler`, `memory_handler` | Searches or retrieves specific memory nodes [src/memos/api/routers/server_router.py:111-119](). |
| **Interaction** | `/product/chat/complete` | `ChatHandler` | Memory-augmented chat with LLMs and preference injection [src/memos/api/routers/server_router.py:82-93](). |
| **Scheduler** | `/product/scheduler/status` | `TaskStatusTracker` | Monitors async task progress and queue status via Redis [src/memos/api/routers/server_router.py:102](). |
| **Cube Management**| `/product/create_cube`, `/product/register_cube` | `CubeHandler` | Creation and registration of memory cubes [src/memos/api/routers/server_router.py:142-185](). |

**Sources**: [src/memos/api/routers/server_router.py:107-187](), [src/memos/api/handlers/memory_handler.py:31-160](), [src/memos/api/product_models.py:71-134]()

---

## Request Execution Flow

The following diagram illustrates how a request (e.g., `/product/search`) flows from the network into the core search engine.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as server_router.py
    participant H as SearchHandler
    participant V as SingleCubeView
    participant T as TreeTextMemory
    participant S as Searcher
    
    C->>R: POST /product/search (APISearchRequest)
    Note over R: Uses SearchHandler
    R->>H: handle_search_memories(req)
    H->>V: search_memories(req)
    V->>T: search(...)
    T->>S: retrieve(...)
    S-->>C: SearchResponse (JSON)
```

**Execution Flow**: Requests are validated by FastAPI using Pydantic models. The `SearchHandler` builds a `MemCubeView` (either `SingleCubeView` or `CompositeCubeView`) to handle multi-cube logic [src/memos/api/handlers/search_handler.py:95-96](). The view delegates to `TreeTextMemory`, which uses a `Searcher` to perform hybrid retrieval across graph and vector stores [src/memos/memories/textual/tree.py:157-180](). The `Searcher` itself orchestrates `GraphMemoryRetriever` for graph and vector lookups [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:65-67]().

**Sources**: [src/memos/api/handlers/search_handler.py:69-112](), [src/memos/multi_mem_cube/single_cube.py:89-133](), [src/memos/memories/textual/tree.py:139-155](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184]()

---

## Standard Response Format

All successful responses return an HTTP 200 status with a JSON body following the `BaseResponse` schema [src/memos/api/product_models.py:20-27]():

```json
{
  "code": 200,
  "message": "Operation successful",
  "data": { ... }
}
```

### Common Status Codes
- `200`: Success [src/memos/api/product_models.py:23]().
- `400`: Bad Request (logical error).
- `422`: Validation Error (invalid schema).
- `500`: Internal Server Error.

**Sources**: [src/memos/api/product_models.py:23-25]()

---

## Async Processing and Task Tracking

Memory ingestion and feedback processing are often performed asynchronously.

1. **Submission**: The `/product/add` endpoint accepts an `APIADDRequest`. If `async_mode` is enabled, it returns a `task_id` immediately [src/memos/multi_mem_cube/single_cube.py:59-86]().
2. **Scheduling**: The `AddHandler` or `SingleCubeView` submits the task to the `mem_scheduler` (e.g., `OptimizedScheduler`) [src/memos/multi_mem_cube/single_cube.py:152]().
3. **Tracking**: The `TaskStatusTracker` records states in Redis [src/memos/api/routers/server_router.py:102](). Clients use the scheduler status endpoints to poll for these updates.

For details, see [Scheduler Status API](#5.3).

**Sources**: [src/memos/multi_mem_cube/single_cube.py:136-159](), [src/memos/api/routers/server_router.py:189-200](), [src/memos/api/handlers/add_handler.py:1-20]()

---

## Multi-Tenancy and Access Control

The API enforces isolation via `user_id` and cube identifiers. 
- **Cube Identifiers**: The terms `cube_id` and `mem_cube_id` are used interchangeably [src/memos/api/product_models.py:79-84]().
- **Read/Write Access**: Modern endpoints support `readable_cube_ids` and `writable_cube_ids` lists for granular multi-cube access [src/memos/api/product_models.py:146-151]().
- **Formatting**: The `format_memory_item` utility ensures that sensitive fields like `embedding` are stripped from responses unless explicitly requested [src/memos/api/handlers/formatters_handler.py:44-73]().

**Sources**: [src/memos/api/product_models.py:143-163](), [src/memos/api/handlers/formatters_handler.py:44-73](), [src/memos/api/routers/server_router.py:150-160]()

---

## Child Pages

- **[REST API Endpoints](#5.1)** — Detailed documentation of all endpoints including `/product/add`, `/product/search`, and `/product/chat/complete`.
- **[Request and Response Models](#5.2)** — Comprehensive list of Pydantic models, field definitions, and validation logic.
- **[Scheduler Status API](#5.3)** — Documentation for monitoring task queues, tracking specific task IDs, and streaming progress via `TaskStatusTracker`.
- **[Client Integration](#5.4)** — Guide for using the `MemOSClient` Python SDK and integrating with the Cloud API or local instances.
- **[MCP Server](#5.5)** — Document the Model Context Protocol (MCP) server interface and available tools.

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cn/open_source/open_source_api/chat/chat.md](docs/cn/open_source/open_source_api/chat/chat.md)
- [docs/cn/open_source/open_source_api/message/feedback.md](docs/cn/open_source/open_source_api/message/feedback.md)
- [docs/cn/open_source/open_source_api/message/get_suggestion_queries.md](docs/cn/open_source/open_source_api/message/get_suggestion_queries.md)
- [docs/en/open_source/open_source_api/chat/chat.md](docs/en/open_source/open_source_api/chat/chat.md)
- [docs/en/open_source/open_source_api/message/feedback.md](docs/en/open_source/open_source_api/message/feedback.md)
- [docs/en/open_source/open_source_api/message/get_message.md](docs/en/open_source/open_source_api/message/get_message.md)
- [docs/en/open_source/open_source_api/message/get_suggestion_queries.md](docs/en/open_source/open_source_api/message/get_suggestion_queries.md)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)

</details>



This page documents all REST API endpoints exposed by MemOS, including request/response formats, endpoint groupings, and data flow patterns. These endpoints provide the primary interface for memory operations, chat interactions, and system monitoring.

---

## Endpoint Overview

MemOS exposes a RESTful API through FastAPI with all endpoints prefixed under `/product` [src/memos/api/routers/server_router.py:68](). The API is organized into functional categories: memory operations (add, search, retrieve, delete), chat interactions, scheduler monitoring, and internal utilities. All endpoints accept and return JSON payloads using Pydantic models for validation [src/memos/api/product_models.py:16-26]().

The API server is initialized in [src/memos/api/routers/server_router.py:74]() via `handlers.init_server()`, which creates dependency containers and handler instances using dependency injection.

Sources: [src/memos/api/routers/server_router.py:68-74](), [src/memos/api/product_models.py:16-26]()

---

## Endpoint Categories

### Memory Operations

| Endpoint | Method | Request Model | Response Model | Description |
|----------|--------|---------------|----------------|-------------|
| `/product/add` | POST | `APIADDRequest` | `MemoryResponse` | Add memories from messages, files, or plain text [src/memos/api/routers/server_router.py:127]() |
| `/product/search` | POST | `APISearchRequest` | `SearchResponse` | Search memories with hybrid retrieval strategies [src/memos/api/routers/server_router.py:111]() |
| `/product/get_memory` | POST | `GetMemoryRequest` | `GetMemoryResponse` | Retrieve memories with pagination and filters [src/memos/api/handlers/memory_handler.py:218]() |
| `/product/get_memory/{memory_id}` | GET | Path parameter | `GetMemoryResponse` | Get a single memory by ID [src/memos/api/handlers/memory_handler.py:163]() |
| `/product/feedback` | POST | `APIFeedbackRequest` | `StatusResponse` | Submit user feedback to correct or optimize memories [src/memos/api/routers/server_router.py:207]() |

#### Add Memory Endpoint (`/product/add`)

The `/product/add` endpoint handles the ingestion of new information. It uses the `AddHandler` which interfaces with the `mem_scheduler` for background processing [src/memos/api/routers/server_router.py:127-135]().

- **Async Mode**: Default behavior where tasks are enqueued via `mem_scheduler.submit_messages` [src/memos/multi_mem_cube/single_cube.py:152]().
- **Sync Mode**: Processes ingestion immediately within the request cycle if `async_mode` is explicitly set to `sync` [src/memos/multi_mem_cube/single_cube.py:64]().
- **Multi-cube Writing**: Supports writing to multiple cubes via `writable_cube_ids` [src/memos/api/product_models.py:149]().

Sources: [src/memos/api/routers/server_router.py:127-135](), [src/memos/multi_mem_cube/single_cube.py:59-86](), [src/memos/api/product_models.py:136-175]()

#### Search Memory Endpoint (`/product/search`)

The `/product/search` endpoint orchestrates hybrid retrieval. It uses the `SearchHandler` to apply relativity thresholds and deduplication logic [src/memos/api/handlers/search_handler.py:69-103]().

- **Relativity Threshold**: Filters results where `metadata.relativity` is below the requested threshold (default 0.45) [src/memos/api/product_models.py:166-174]().
- **Hybrid Retrieval**: Combines Graph-based lookup, Vector similarity, and optionally BM25 or Fulltext search [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:95-184]().
- **Deduplication**: Supports strategies like MMR (Maximal Marginal Relevance) to ensure diversity [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:175]().

Sources: [src/memos/api/handlers/search_handler.py:69-103](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:95-184](), [src/memos/api/product_models.py:166-174]()

---

### Chat Operations

| Endpoint | Method | Request Model | Response Model | Description |
|----------|--------|---------------|----------------|-------------|
| `/product/chat/complete` | POST | `APIChatCompleteRequest` | JSON | Non-streaming memory-augmented chat [docs/en/open_source/open_source_api/chat/chat.md:11]() |
| `/product/chat/stream` | POST | `ChatRequest` | SSE | Streaming chat with memory retrieval [docs/en/open_source/open_source_api/chat/chat.md:12]() |
| `/product/suggestions` | POST | `SuggestionRequest` | `SuggestionResponse` | Generate follow-up questions based on context or memory [src/memos/api/routers/server_router.py:228]() |

The chat endpoints utilize `ChatHandler` which integrates `SearchHandler` for retrieval and `AddHandler` for persisting new dialogue to memory if `add_message_on_answer` is enabled [src/memos/api/routers/server_router.py:82-93]().

Sources: [src/memos/api/routers/server_router.py:82-93](), [src/memos/api/product_models.py:136-175](), [docs/en/open_source/open_source_api/chat/chat.md:10-22]()

---

### Cube Management

| Endpoint | Method | Request Model | Response Model | Description |
|----------|--------|---------------|----------------|-------------|
| `/product/create_cube` | POST | `CreateCubeRequest` | `CreateCubeResponse` | Create a new isolated memory container [src/memos/api/routers/server_router.py:142]() |
| `/product/register_cube` | POST | `RegisterCubeRequest` | `RegisterCubeResponse` | Register an existing cube from disk [src/memos/api/routers/server_router.py:170]() |

Sources: [src/memos/api/routers/server_router.py:142-187](), [src/memos/api/product_models.py:71-135]()

---

## API Request Flow

The following diagram illustrates how requests flow through the API layer to handlers and core components:

**API Request Routing and Dependency Flow**
```mermaid
graph TB
    Client["Client<br/>(SDK/Web)"]
    
    subgraph "FastAPI Router Layer"
        Router["APIRouter<br/>/product prefix<br/>[server_router.py:68]"]
    end
    
    subgraph "Handler Layer"
        SearchH["SearchHandler<br/>[search_handler.py:49]"]
        AddH["AddHandler<br/>[add_handler.py]"]
        ChatH["ChatHandler<br/>[chat_handler.py]"]
        CubeH["CubeHandler<br/>[cube_handler.py]"]
    end
    
    subgraph "Dependency Injection"
        HandlerDeps["HandlerDependencies<br/>[base_handler.py:18]"]
        Components["init_server components<br/>[server_router.py:74]"]
    end
    
    subgraph "Core Components"
        NaiveCube["NaiveMemCube<br/>[naive.py]"]
        Scheduler["OptimizedScheduler<br/>[optimized_scheduler.py]"]
        GraphDB["Neo4jGraphDB<br/>[factory.py]"]
    end
    
    Client -->|"POST /product/search"| Router
    Router -->|"handle_search_memories"| SearchH
    SearchH --> HandlerDeps
    HandlerDeps --> NaiveCube
    HandlerDeps --> Scheduler
    HandlerDeps --> GraphDB
    
    Components -->|"provides"| HandlerDeps
```

Sources: [src/memos/api/routers/server_router.py:68-103](), [src/memos/api/handlers/base_handler.py:18-92](), [src/memos/api/handlers/search_handler.py:49-67]()

---

## Memory Retrieval Logic

The retrieval process bridges the natural language query to the graph and vector storage entities.

**Retrieval Entity Mapping**
```mermaid
graph LR
    Query["User Query<br/>(Natural Language)"]
    
    subgraph "Searcher Component [searcher.py:46]"
        GoalParser["TaskGoalParser<br/>[searcher.py:64]"]
        Retriever["GraphMemoryRetriever<br/>[recall.py:61]"]
    end
    
    subgraph "Storage Entities"
        GraphNodes["Neo4j Nodes<br/>(Working/LongTerm/UserMemory)"]
        VectorIdx["Vector Index<br/>(Embeddings)"]
    end
    
    Query --> GoalParser
    GoalParser -->|"ParsedTaskGoal"| Retriever
    Retriever -->|"_graph_recall"| GraphNodes
    Retriever -->|"_vector_recall"| VectorIdx
```

Sources: [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-70](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:61-184]()

---

## Request/Response Model Hierarchy

**Model Inheritance and Association**
```mermaid
graph TB
    subgraph "Base Models"
        BaseReq["BaseRequest<br/>[product_models.py:16]"]
        BaseResp["BaseResponse[T]<br/>[product_models.py:20]"]
    end
    
    subgraph "Request Types"
        ChatReq["ChatRequest<br/>[product_models.py:136]"]
        CubeReq["CreateCubeRequest<br/>[product_models.py:71]"]
        SearchReq["APISearchRequest<br/>[product_models.py:17]"]
    end
    
    subgraph "Response Types"
        CubeResp["CreateCubeResponse<br/>[product_models.py:96]"]
        SearchResp["SearchResponse<br/>[product_models.py:17]"]
    end
    
    BaseReq --> ChatReq
    BaseReq --> CubeReq
    BaseReq --> SearchReq
    
    BaseResp --> CubeResp
    BaseResp --> SearchResp
```

Sources: [src/memos/api/product_models.py:16-175]()

---

## Backward Compatibility Patterns

MemOS maintains backward compatibility through field migration in Pydantic models.

- **ChatRequest**: `readable_cube_ids` and `writable_cube_ids` allow for multi-cube operations, while `user_id` ensures backward compatibility with single-user contexts [src/memos/api/product_models.py:144-151]().
- **SingleCubeView**: Resolves filters specifically for a `cube_id` even if the global request contains broader filters, ensuring that legacy filter formats are correctly scoped [src/memos/multi_mem_cube/single_cube.py:94-99]().

Sources: [src/memos/api/product_models.py:136-175](), [src/memos/multi_mem_cube/single_cube.py:94-99]()

---

## Server-Sent Events (SSE) Format

Streaming endpoints (e.g., `/product/chat/stream`) return data in the following SSE structure:

```text
data: {"type": "status", "data": "searching_memory"}
data: {"type": "reference", "data": {"text_mem": [...]}}
data: {"type": "text", "data": "Final answer chunk"}
```

- **type**: Indicates the category of the payload (`status`, `reference`, `text`, `error`) [docs/en/open_source/open_source_api/chat/chat.md:57-60]().
- **data**: The actual content chunk or metadata object.

Sources: [docs/en/open_source/open_source_api/chat/chat.md:12-60]()

---

# Page: Request and Response Models

# Request and Response Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)

</details>



## Purpose and Scope

This page documents the Pydantic models that define the API interface for MemOS. These models handle request validation, response serialization, backward compatibility, and multi-tenant access patterns across all API endpoints.

For information about the actual REST endpoints that use these models, see [5.1 REST API Endpoints](). For scheduler-specific status models and endpoints, see [5.3 Scheduler Status API](). For client-side integration patterns, see [5.4 Client Integration]().

---

## Architecture Overview

MemOS uses Pydantic v2 models for all API request and response handling. The model architecture consists of:

- **Base models** that provide common structure and validation [src/memos/api/product_models.py:16-26]()
- **Request models** for each API operation with field-level validation [src/memos/api/product_models.py:29-172]()
- **Response models** with typed data fields and consistent error handling [src/memos/api/product_models.py:20-26]()
- **Deprecation patterns** that maintain backward compatibility while migrating to new field names [src/memos/api/product_models.py:143-171]()
- **Multi-cube access patterns** that support multi-tenant operations [src/memos/api/product_models.py:146-151]()

### Base Model Structure

```mermaid
classDiagram
    class "BaseRequest" {
        <<Pydantic BaseModel>>
    }
    
    class "BaseResponse~T~" {
        +int code
        +str message
        +T|None data
    }
    
    class "APIADDRequest" {
        +str user_id
        +list~str~ writable_cube_ids
        +MessagesType messages
        +Literal async_mode
        +dict info
        +_convert_deprecated_fields()
    }
    
    class "APISearchRequest" {
        +str user_id
        +list~str~ readable_cube_ids
        +str query
        +SearchMode mode
        +int top_k
        +float relativity
        +dict filter
        +_convert_deprecated_fields()
    }
    
    class "APIChatCompleteRequest" {
        +str user_id
        +list~str~ readable_cube_ids
        +list~str~ writable_cube_ids
        +str query
        +MessageList history
        +SearchMode mode
        +str system_prompt
    }
    
    class "MemoryResponse" {
        +int code
        +str message
        +list data
    }
    
    class "SearchResponse" {
        +int code
        +str message
        +dict data
    }
    
    "BaseRequest" <|-- "APIADDRequest"
    "BaseRequest" <|-- "APISearchRequest"
    "BaseRequest" <|-- "APIChatCompleteRequest"
    "BaseResponse" <|-- "MemoryResponse"
    "BaseResponse" <|-- "SearchResponse"
```

**Sources:** [src/memos/api/product_models.py:16-26](), [src/memos/api/product_models.py:58-275]()

---

## Request Models by Operation Type

### Memory Addition Request Models

#### APIADDRequest

The primary model for adding memories to the system. Supports multi-modal content, async/sync processing, and backward compatibility with deprecated fields.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `user_id` | `str` | Required | User identifier |
| `writable_cube_ids` | `list[str]` | `None` | Target cube IDs for writing |
| `messages` | `MessagesType` | `None` | Multi-modal messages (text/file/image) |
| `async_mode` | `Literal["async", "sync"]` | `"async"` | Processing mode |
| `mode` | `Literal["fast", "fine"]` | `None` | Extraction mode (sync only) |
| `session_id` | `str` | `None` | Session identifier |
| `task_id` | `str` | `None` | Task tracking ID |
| `info` | `dict[str, Any]` | `None` | Arbitrary metadata (searchable) |

**Deprecated fields (converted automatically):**
- `mem_cube_id` → `writable_cube_ids` [src/memos/api/product_models.py:637-650]()
- `memory_content` → `messages` (as text item) [src/memos/api/product_models.py:656-668]()
- `doc_path` → `messages` (as file item) [src/memos/api/product_models.py:670-682]()

```mermaid
graph TB
    subgraph "APIADDRequest_Validation_Flow"
        Request["APIADDRequest_from_client"]
        Validator["@model_validator_convert_deprecated_fields"]
        
        CheckAsync{"async_mode_==_'async'?"}
        ClearMode["Set_mode_=_None_ignored_in_async"]
        
        CheckCubeID{"mem_cube_id_provided?"}
        ConvertCube["writable_cube_ids_=_mem_cube_id"]
        LogCubeWarn["Log_deprecation_warning"]
        
        CheckContent{"memory_content_provided?"}
        ConvertContent["Append_to_messages_as_text_item"]
        LogContentWarn["Log_deprecation_warning"]
        
        CheckDocPath{"doc_path_provided?"}
        ConvertDoc["Append_to_messages_as_file_item"]
        LogDocWarn["Log_deprecation_warning"]
        
        Handler["AddHandler_receives_normalized_request"]
    end
    
    Request --> Validator
    Validator --> CheckAsync
    CheckAsync -->|Yes| ClearMode
    CheckAsync -->|No| CheckCubeID
    ClearMode --> CheckCubeID
    
    CheckCubeID -->|Yes| ConvertCube
    CheckCubeID -->|No| CheckContent
    ConvertCube --> LogCubeWarn
    LogCubeWarn --> CheckContent
    
    CheckContent -->|Yes| ConvertContent
    CheckContent -->|No| CheckDocPath
    ConvertContent --> LogContentWarn
    LogContentWarn --> CheckDocPath
    
    CheckDocPath -->|Yes| ConvertDoc
    CheckDocPath -->|No| Handler
    ConvertDoc --> LogDocWarn
    LogDocWarn --> Handler
```

**Sources:** [src/memos/api/product_models.py:518-716](), [src/memos/api/handlers/add_handler.py:127-134]()

---

### Search Request Models

#### APISearchRequest

Comprehensive search model supporting hybrid retrieval, multiple memory types, and advanced filtering.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `user_id` | `str` | Required | User identifier |
| `query` | `str` | Required | Search query string |
| `readable_cube_ids` | `list[str]` | `None` | Cubes to search across |
| `mode` | `SearchMode` | `FAST` | Search strategy (fast/fine/mixture) |
| `top_k` | `int` | `10` | Number of text memories to retrieve |
| `relativity` | `float` | `0.45` | Minimum relevance threshold (0=disabled) [src/memos/api/product_models.py:335-344]() |
| `dedup` | `Literal["no", "sim", "mmr"]` | `"mmr"` | Deduplication strategy [src/memos/api/product_models.py:350-354]() |
| `filter` | `dict[str, Any]` | `None` | Advanced metadata filters [src/memos/api/product_models.py:361-375]() |

**Sources:** [src/memos/api/product_models.py:301-516]()

---

### Chat Request Models

#### ChatRequest

Model for memory-augmented chat completion with multi-cube access and backward compatibility.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `user_id` | `str` | Required | User identifier |
| `query` | `str` | Required | Chat query message |
| `readable_cube_ids` | `list[str]` | `None` | Cubes for memory search |
| `writable_cube_ids` | `list[str]` | `None` | Cubes for storing conversation |
| `history` | `MessageList` | `None` | Chat history |
| `mode` | `SearchMode` | `FAST` | Memory search mode |
| `relativity` | `float` | `0.45` | Relevance threshold [src/memos/api/product_models.py:166-174]() |
| `add_message_on_answer` | `bool` | `True` | Auto-add conversation to memory [src/memos/api/product_models.py:163]() |

**Sources:** [src/memos/api/product_models.py:136-224]()

---

### Feedback Request Models

#### APIFeedbackRequest

Model for processing user feedback on chat responses.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `user_id` | `str` | Required | User identifier |
| `session_id` | `str` | `"default_session"` | Session identifier |
| `history` | `MessageList` | Required | Chat conversation history |
| `retrieved_memory_ids` | `list[str]` | `None` | Memories used in last response |
| `feedback_content` | `str` | Required | User's feedback text |
| `async_mode` | `Literal["sync", "async"]` | `"async"` | Processing mode |

**Sources:** [src/memos/api/product_models.py:718-760]()

---

## Response Models

### Generic Response Structure

All response models inherit from `BaseResponse[T]` where `T` is the data type:

```mermaid
graph LR
    subgraph "BaseResponse_Generic_Pattern"
        Response["BaseResponse_T"]
        Code["code:_int_default:_200"]
        Message["message:_str_description"]
        Data["data:_T_|_None_typed_payload"]
    end
    
    Response --> Code
    Response --> Message
    Response --> Data
    
    subgraph "Concrete_Examples"
        MemoryResp["MemoryResponse_BaseResponse_list"]
        SearchResp["SearchResponse_BaseResponse_dict"]
        GetMemoryResp["GetMemoryResponse_BaseResponse_dict"]
    end
    
    Response -.inherits.-> MemoryResp
    Response -.inherits.-> SearchResp
    Response -.inherits.-> GetMemoryResp
```

**Sources:** [src/memos/api/product_models.py:20-26]()

---

### Operation-Specific Response Models

#### Memory Operation Responses

| Model | Data Type | Usage |
|-------|-----------|-------|
| `MemoryResponse` | `list` | Add, feedback operations [src/memos/api/product_models.py:227-231]() |
| `SearchResponse` | `dict` | Search operations [src/memos/api/product_models.py:234-238]() |
| `GetMemoryResponse` | `dict` | Memory retrieval [src/memos/api/product_models.py:241-245]() |

**SearchResponse data structure:**
Deduplication and reranking logic in `SearchHandler` determines the final structure of the `data` dictionary, which typically includes `text_mem` and `pref_mem` buckets [src/memos/api/handlers/search_handler.py:105-152]().

**Sources:** [src/memos/api/product_models.py:227-275](), [src/memos/api/handlers/memory_handler.py:163-191]()

---

## Scheduler Status Models

### StatusResponse

Provides status for a specific task tracking ID.

| Field | Type | Description |
|-------|------|-------------|
| `status` | `str` | `waiting`, `in_progress`, `completed`, `failed`, or `cancelled` [src/memos/api/product_models.py:248-251]() |
| `task_id` | `str` | Internal item identifier |

### AllStatusResponse

Aggregated scheduler metrics across all tasks, typically retrieved via the `TaskStatusTracker` in the API router [src/memos/api/routers/server_router.py:102]().

```python
{
    "scheduler_summary": {
        "waiting": 10,
        "in_progress": 5,
        "pending": 2,
        "completed": 100,
        "failed": 1,
        "cancelled": 0,
        "total": 118
    },
    "all_tasks_summary": { ... }
}
```

**Sources:** [src/memos/api/product_models.py:254-261](), [src/memos/api/routers/server_router.py:102]()

---

## Backward Compatibility Patterns

MemOS maintains backward compatibility while migrating to improved field names using Pydantic's `@model_validator(mode="after")` pattern [src/memos/api/product_models.py:143-171]().

### Deprecation Field Mappings

| Deprecated Field | New Field(s) | Model | Conversion Logic |
|------------------|--------------|-------|------------------|
| `mem_cube_id` | `readable_cube_ids`<br/>`writable_cube_ids` | ChatRequest | Single cube → list of one [src/memos/api/product_models.py:154-163]() |
| `memory_content` | `messages` | APIADDRequest | String → text message item [src/memos/api/product_models.py:656-668]() |
| `doc_path` | `messages` | APIADDRequest | Path → file message item [src/memos/api/product_models.py:670-682]() |

### Multi-Cube Access Pattern

MemOS supports operations across multiple memory cubes simultaneously using separate read and write permissions in request models [src/memos/api/product_models.py:146-151]().

```mermaid
graph TB
    subgraph "Multi-Cube_Request_Pattern"
        Request["API_Request"]
        
        subgraph "Read_Permissions"
            ReadableCubes["readable_cube_ids_list_str"]
            SearchOp["SearchHandler_handle_search_memories"]
        end
        
        subgraph "Write_Permissions"
            WritableCubes["writable_cube_ids_list_str"]
            AddOp["AddHandler_handle_add_memories"]
        end
        
        Request --> ReadableCubes
        Request --> WritableCubes
        
        ReadableCubes --> SearchOp
        WritableCubes --> AddOp
    end
```

**Sources:** [src/memos/api/product_models.py:146-151](), [src/memos/api/handlers/search_handler.py:69-118](), [src/memos/api/handlers/add_handler.py:127-134]()

---

# Page: Scheduler Status API

# Scheduler Status API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/core/llm/client.ts](apps/memos-local-plugin/core/llm/client.ts)
- [apps/memos-local-plugin/core/llm/providers/openai.ts](apps/memos-local-plugin/core/llm/providers/openai.ts)
- [apps/memos-local-plugin/tests/unit/llm/client.test.ts](apps/memos-local-plugin/tests/unit/llm/client.test.ts)
- [docs/cn/open_source/open_source_api/scheduler/get_status.md](docs/cn/open_source/open_source_api/scheduler/get_status.md)
- [docs/cn/open_source/open_source_api/scheduler/wait.md](docs/cn/open_source/open_source_api/scheduler/wait.md)
- [docs/en/open_source/open_source_api/scheduler/get_status.md](docs/en/open_source/open_source_api/scheduler/get_status.md)
- [docs/en/open_source/open_source_api/scheduler/wait.md](docs/en/open_source/open_source_api/scheduler/wait.md)
- [src/memos/api/client.py](src/memos/api/client.py)
- [src/memos/api/handlers/scheduler_handler.py](src/memos/api/handlers/scheduler_handler.py)
- [src/memos/api/lifecycle.py](src/memos/api/lifecycle.py)
- [src/memos/mem_scheduler/utils/status_tracker.py](src/memos/mem_scheduler/utils/status_tracker.py)
- [tests/api/test_scheduler_handler_allstatus.py](tests/api/test_scheduler_handler_allstatus.py)

</details>



This page documents the REST API endpoints and underlying infrastructure for monitoring and tracking the status of asynchronous scheduler tasks in MemOS. These APIs enable clients to query task execution state, wait for task completion, and retrieve queue metrics for memory processing operations.

For information about the core scheduler architecture and task processing, see **4.6 Memory Scheduling System**. For general API endpoint documentation, see **5.1 REST API Endpoints**.

---

## Overview

The Scheduler Status API provides real-time visibility into the Memory Scheduler's asynchronous task processing pipeline. It consists of primary REST endpoints and a status tracking system that maintains lifecycle metadata for all scheduler tasks, supporting both local and Redis-backed deployments.

**Key capabilities:**
- Query running/completed/failed tasks for a specific user or task ID [docs/en/open_source/open_source_api/scheduler/get_status.md:23-30]().
- Monitor task queue backlog and pending counts [docs/en/open_source/open_source_api/scheduler/get_status.md:38-49]().
- Block until all tasks complete for a user via polling or streaming [docs/en/open_source/open_source_api/scheduler/wait.md:32-41]().
- Aggregate global scheduler metrics and per-task status [src/memos/api/handlers/scheduler_handler.py:38-51]().

**Sources:** [src/memos/api/handlers/scheduler_handler.py:1-35](), [docs/en/open_source/open_source_api/scheduler/get_status.md:1-20](), [docs/en/open_source/open_source_api/scheduler/wait.md:1-20]().

---

## Architecture Overview

The following diagram bridges the high-level API endpoints to the internal code entities and data flow.

### System Entity Map
```mermaid
graph TB
    subgraph "API Layer - FastAPI"
        AllStatusEP["/product/scheduler/allstatus<br/>(GET)"]
        StatusEP["/product/scheduler/status<br/>(GET)"]
        QueueStatusEP["/product/scheduler/task_queue_status<br/>(GET)"]
        WaitEP["/product/scheduler/wait<br/>(POST)"]
    end
    
    subgraph "Business Logic - Handlers"
        SchedHandler["scheduler_handler.py"]
        HandleAll["handle_scheduler_allstatus"]
        HandleStatus["handle_scheduler_status"]
        HandleWait["handle_scheduler_wait"]
    end
    
    subgraph "Core Components"
        BaseSched["BaseScheduler<br/>(base_scheduler.py)"]
        StatusTracker["TaskStatusTracker<br/>(status_tracker.py)"]
        TaskMonitor["TaskScheduleMonitor<br/>(task_schedule_monitor.py)"]
    end
    
    subgraph "Storage Layer"
        RedisDB[("Redis<br/>memos:task_meta:*")]
        LocalQueue["LocalQueue<br/>(In-Memory)"]
    end
    
    AllStatusEP --> HandleAll
    StatusEP --> HandleStatus
    WaitEP --> HandleWait
    
    HandleAll --> BaseSched
    HandleAll --> StatusTracker
    HandleStatus --> StatusTracker
    
    BaseSched --> TaskMonitor
    StatusTracker --> RedisDB
    TaskMonitor --> LocalQueue
```
**Sources:** [src/memos/api/handlers/scheduler_handler.py:38-41](), [src/memos/mem_scheduler/utils/status_tracker.py:14-17](), [docs/en/open_source/open_source_api/scheduler/get_status.md:57-65]().

---

## Core Components

### TaskStatusTracker
The `TaskStatusTracker` is the primary interface for recording and querying task state. It is initialized with a `redis_client` to persist status across restarts in distributed environments [src/memos/mem_scheduler/utils/status_tracker.py:14-17]().

**Key methods:**
- `task_submitted(task_id, user_id, ...)`: Submits a new task for tracking, defaulting to `waiting` status [src/memos/mem_scheduler/utils/status_tracker.py:29-56]().
- `task_started(task_id, user_id)`: Marks a task as `in_progress` in storage [src/memos/mem_scheduler/utils/status_tracker.py:69-86]().
- `task_completed(task_id, user_id)`: Marks a task as `completed` [src/memos/mem_scheduler/utils/status_tracker.py:88-103]().
- `get_all_tasks_global()`: Retrieves a mapping of all tasks tracked in the system [src/memos/mem_scheduler/utils/status_tracker.py:200-201]().
- `get_task_status_by_business_id(...)`: Aggregates status for a business-level task ID based on its constituent items [src/memos/mem_scheduler/utils/status_tracker.py:141-198]().

### TaskScheduleMonitor
This component provides live metrics on the internal state of the message queues. It is accessed by the `SchedulerHandler` to overlay live queue depth on top of historical task data [src/memos/api/handlers/scheduler_handler.py:165-166]().

- `get_tasks_status()`: Aggregates counts of "running", "remaining", and "pending" tasks. In Redis deployments, it iterates over per-stream keys [src/memos/api/handlers/scheduler_handler.py:166-173]().

**Sources:** [src/memos/mem_scheduler/utils/status_tracker.py:1-201](), [src/memos/api/handlers/scheduler_handler.py:165-173]().

---

## API Endpoints

### GET /product/scheduler/allstatus
Aggregates high-level metrics for the entire scheduler system. It provides two summaries: `scheduler_summary` (live queue depth) and `all_tasks_summary` (historical lifecycle counts) [src/memos/api/handlers/scheduler_handler.py:179-184]().

**Implementation Details:**
- Attempts to stream status counts directly from Redis using `SCAN` and `HSCAN` to avoid memory overhead of loading all task payloads [src/memos/api/handlers/scheduler_handler.py:72-128]().
- Supports a fallback mechanism for local in-memory queues (non-Redis) where it uses flat top-level totals instead of per-stream aggregation [src/memos/api/handlers/scheduler_handler.py:151-164]().
- This fixes issues where Docker/non-Redis deployments previously reported zero counts [tests/api/test_scheduler_handler_allstatus.py:1-11]().

**Sources:** [src/memos/api/handlers/scheduler_handler.py:38-185](), [docs/en/open_source/open_source_api/scheduler/get_status.md:50-58]().

### GET /product/scheduler/status
Queries the status of tasks for a specific user.
- **Parameters:** `user_id` (required), `task_id` (optional) [docs/en/open_source/open_source_api/scheduler/get_status.md:23-30]().
- **Logic:** Fetches metadata from the `TaskStatusTracker`. Returns states such as `waiting`, `in_progress`, `completed`, or `failed` [docs/en/open_source/open_source_api/scheduler/get_status.md:32-37]().

### GET /product/scheduler/task_queue_status
Returns the backlog for a specific user.
- **Logic:** Inspects Redis Stream state via `XLEN` and `XPENDING` to provide `pending_tasks_count` and `remaining_tasks_count` [docs/en/open_source/open_source_api/scheduler/get_status.md:38-49]().

### POST /product/scheduler/wait
A blocking endpoint that polls the scheduler state until all tasks for a specified `user_name` are finished or the `timeout_seconds` is reached [docs/en/open_source/open_source_api/scheduler/wait.md:32-35]().

### GET /product/scheduler/wait/stream
Provides the same functionality as `/wait` but via Server-Sent Events (SSE). It allows real-time progress observation for dashboards [docs/en/open_source/open_source_api/scheduler/wait.md:37-41]().

---

## Task Lifecycle and Status Tracking

The `TaskStatusTracker` manages the state transitions of a task during execution.

### Task Execution Flow
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Scheduler
    participant T as TaskStatusTracker
    participant W as Worker
    
    C->>S: Submit Memory Task
    S->>T: task_submitted(task_id, user_id)
    Note over T: Status: waiting
    S->>W: Dispatch Task
    W->>T: task_started(task_id, user_id)
    Note over T: Status: in_progress
    alt Success
        W->>T: task_completed(task_id, user_id)
        Note over T: Status: completed
    else Failure
        W->>T: task_failed(task_id, user_id, error)
        Note over T: Status: failed
    end
```
**Sources:** [src/memos/mem_scheduler/utils/status_tracker.py:29-124](), [docs/en/open_source/open_source_api/scheduler/get_status.md:13-20]().

---

## Data Models

### Request and Response Models
| Model | Description | Key Fields |
| :--- | :--- | :--- |
| `AllStatusResponse` | Global scheduler health | `scheduler_summary`, `all_tasks_summary` [src/memos/api/handlers/scheduler_handler.py:20-22]() |
| `TaskSummary` | Aggregated counts | `waiting`, `in_progress`, `completed`, `failed`, `total` [src/memos/api/handlers/scheduler_handler.py:27-27]() |
| `TaskQueueResponse` | Per-user queue state | `user_id`, `pending_tasks_count`, `remaining_tasks_count` [src/memos/api/handlers/scheduler_handler.py:25-26]() |

**Sources:** [src/memos/api/handlers/scheduler_handler.py:20-28](), [docs/en/open_source/open_source_api/scheduler/get_status.md:21-58]().

---

## Client Integration

The `MemOSClient` provides a high-level Python interface for interacting with these status APIs.

- `get_task_status(user_id, task_id)`: Wraps the `/status` endpoint to return normalized task metadata [src/memos/api/client.py:214-228]().
- `wait_for_tasks(user_id, timeout_seconds, poll_interval)`: Blocks until the user's queue is empty by calling the `/wait` endpoint [src/memos/api/client.py:230-244]().

**Sources:** [src/memos/api/client.py:214-244]().

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [apps/memos-local-plugin/core/llm/client.ts](apps/memos-local-plugin/core/llm/client.ts)
- [apps/memos-local-plugin/core/llm/providers/openai.ts](apps/memos-local-plugin/core/llm/providers/openai.ts)
- [apps/memos-local-plugin/tests/unit/llm/client.test.ts](apps/memos-local-plugin/tests/unit/llm/client.test.ts)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [docs/cn/open_source/open_source_api/scheduler/get_status.md](docs/cn/open_source/open_source_api/scheduler/get_status.md)
- [docs/cn/open_source/open_source_api/scheduler/wait.md](docs/cn/open_source/open_source_api/scheduler/wait.md)
- [docs/en/open_source/open_source_api/scheduler/get_status.md](docs/en/open_source/open_source_api/scheduler/get_status.md)
- [docs/en/open_source/open_source_api/scheduler/wait.md](docs/en/open_source/open_source_api/scheduler/wait.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/api/client.py](src/memos/api/client.py)
- [src/memos/api/lifecycle.py](src/memos/api/lifecycle.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This page provides a comprehensive guide for integrating client applications with MemOS. It covers REST API usage, the Python SDK, Cloud API integration, and specialized plugin systems like OpenClaw and Hermes.

For detailed REST API endpoint specifications, see [5.1 REST API Endpoints](). For request/response model schemas, see [5.2 Request and Response Models](). For scheduler task tracking, see [5.3 Scheduler Status API]().

---

## Integration Methods Overview

MemOS supports four primary integration methods, each suited to different use cases and deployment scenarios:

Title: Client Integration Data Flow
```mermaid
graph TB
    subgraph "Client Integration Options"
        CloudAPI["Cloud API<br/>(Hosted Service)"]
        SelfHosted["Self-Hosted API<br/>(Docker/uvicorn)"]
        PythonSDK["Python SDK<br/>(Direct Import)"]
        OpenClawPlugin["OpenClaw/Hermes Plugin<br/>(memos-local-plugin)"]
    end
    
    subgraph "MemOS Backend"
        FastAPIServer["FastAPI Server<br/>server_api.py"]
        MOSCore["MOS / GeneralMemCube<br/>Python Classes"]
        JSONRPC["JSON-RPC Bridge<br/>bridge_client.py"]
    end
    
    subgraph "Use Cases"
        WebApps["Web Applications<br/>Mobile Apps"]
        PythonApps["Python Applications<br/>Jupyter Notebooks"]
        AIAgents["AI Agents<br/>OpenClaw/Hermes Framework"]
        EnterpriseApps["Enterprise Systems<br/>Private Deployment"]
    end
    
    CloudAPI --> FastAPIServer
    SelfHosted --> FastAPIServer
    PythonSDK --> MOSCore
    OpenClawPlugin --> JSONRPC
    JSONRPC --> MOSCore
    
    WebApps --> CloudAPI
    PythonApps --> PythonSDK
    AIAgents --> OpenClawPlugin
    EnterpriseApps --> SelfHosted
```

**Sources:** [src/memos/api/client.py:33-61](), [src/memos/api/server_api.py:1-20](), [README.md:106-114]()

---

## Cloud API Integration

The MemOS Cloud API provides a fully hosted memory service accessible via REST endpoints or the `MemOSClient` SDK.

### Getting an API Key

1. Sign up at the [MemOS dashboard](https://memos-dashboard.openmem.net/cn/quickstart/?source=landing).
2. Navigate to the API section to generate your token (starts with `mpg-`).
3. Use this token in the `Authorization` header as `Token <api_key>` [src/memos/api/client.py:61-62]().

### Python Cloud Client SDK

The `MemOSClient` provides a high-level wrapper for interacting with the Cloud API [src/memos/api/client.py:33-34]().

```python
from memos.api.client import MemOSClient

# Initialize client
client = MemOSClient(
    api_key="your_api_key",
    is_global=False  # Set to True for global endpoint: https://api.memt.ai/platform/api/openmem/v1
)

# Add a message to memory
response = client.add_message(
    messages=[{"role": "user", "content": "I like strawberries"}],
    user_id="user_123",
    conversation_id="conv_456"
)

# Search memory
search_results = client.search_memory(
    query="What fruit do I like?",
    user_id="user_123"
)
```

**Sources:** [src/memos/api/client.py:33-61](), [src/memos/api/client.py:142-156](), [src/memos/api/client.py:192-205](), [README.md:124-147]()

---

## Self-Hosted REST API Integration

For private deployments, MemOS can be self-hosted using Docker or Uvicorn [README.md:158-179](). The API layer uses a class-based handler architecture.

### API Component Architecture

The API router initializes specialized handlers to process requests.

Title: API Handler and Core Component Association
```mermaid
graph TD
    subgraph "API Layer (FastAPI)"
        Router["server_api.py / product_router"]
    end

    subgraph "Class-Based Handlers"
        ChatH["ChatHandler"]
        AddH["AddHandler"]
        SearchH["SearchHandler"]
        SchedH["SchedulerHandler"]
        SuggH["SuggestionHandler"]
    end

    subgraph "Core Entities"
        MemSched["GeneralScheduler"]
        Cube["GeneralMemCube"]
        LLM["LlmClient"]
    end

    Router --> ChatH
    Router --> AddH
    Router --> SearchH
    Router --> SchedH
    Router --> SuggH

    AddH --> MemSched
    SuggH --> LLM
    SuggH --> Cube
    SchedH --> MemSched
    SearchH --> Cube
```

**Sources:** [src/memos/api/lifecycle.py:10-21](), [src/memos/__init__.py:6-9](), [src/memos/api/client.py:86-107]()

### Advanced Task Synchronization
Clients can use the `/product/scheduler/wait` endpoint to block until the memory processing queue for a specific user is idle [docs/en/open_source/open_source_api/scheduler/wait.md:12-19]().

- **Blocking Mode**: Standard HTTP response held until tasks clear [docs/en/open_source/open_source_api/scheduler/wait.md:32-35]().
- **Streaming Mode**: Uses Server-Sent Events (SSE) to provide real-time task progress [docs/en/open_source/open_source_api/scheduler/wait.md:37-41]().

**Sources:** [docs/en/open_source/open_source_api/scheduler/wait.md:7-11](), [src/memos/api/client.py:255-265]()

---

## Python SDK Integration

For Python applications requiring deep integration, MemOS provides direct access to its core classes.

### Memory Search and Retrieval
The `Searcher` class is used to perform high-precision retrieval across different memory scopes [tests/memories/textual/test_tree_searcher.py:11-17]().

```python
from memos.memories.textual.tree_text_memory.retrieve.searcher import Searcher

# Search with 'fast' mode (embedding retrieval) or 'fine' mode (reasoning-based)
results = searcher.search(
    query="Tell me about cats",
    top_k=2,
    mode="fast",
    memory_type="WorkingMemory"
)
```

**Sources:** [tests/memories/textual/test_tree_searcher.py:74-83](), [tests/memories/textual/test_tree_searcher.py:107-127]()

---

## OpenClaw and Hermes Plugin Integration

MemOS provides specialized plugins for agent frameworks, utilizing a JSON-RPC bridge for cross-language communication.

### LLM Client and Circuit Breaker
The plugin integration includes a robust `LlmClient` in TypeScript that manages provider calls and error resilience [apps/memos-local-plugin/core/llm/client.ts:50-53]().

- **Circuit Breaker**: Trips on terminal provider errors (e.g., 401 Unauthorized, Insufficient Balance) to prevent repeated failed requests during a cool-down period [apps/memos-local-plugin/core/llm/client.ts:74-88]().
- **Host Fallback**: If the primary provider fails, the client can retry once via a host-provided `HostLlmBridge` [apps/memos-local-plugin/core/llm/client.ts:10-12](), [apps/memos-local-plugin/core/llm/client.ts:184-190]().

**Sources:** [apps/memos-local-plugin/core/llm/client.ts:1-16](), [apps/memos-local-plugin/core/llm/client.ts:91-118]()

---

## Error Handling and Validation

### Parameter Validation
The `MemOSClient` performs client-side validation for required parameters [src/memos/api/client.py:64-69](). Specifically, when identifying a memory profile, exactly one of `user_id` or `agent_id` must be provided [src/memos/api/client.py:70-72]().

### LLM Output Resilience
The `LlmClient` includes a `malformedRetries` budget (defaulting to 1) for `completeJson` calls. If the LLM returns invalid JSON, the client will automatically retry before throwing an `LLM_OUTPUT_MALFORMED` error [apps/memos-local-plugin/tests/unit/llm/client.test.ts:130-141]().

**Sources:** [src/memos/api/client.py:64-72](), [apps/memos-local-plugin/tests/unit/llm/client.test.ts:142-153]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/open_source/open_source_api/core/add_memory.md](docs/en/open_source/open_source_api/core/add_memory.md)
- [docs/en/open_source/open_source_api/core/delete_memory.md](docs/en/open_source/open_source_api/core/delete_memory.md)
- [docs/en/open_source/open_source_api/core/get_memory.md](docs/en/open_source/open_source_api/core/get_memory.md)
- [docs/en/open_source/open_source_api/core/get_memory_by_id.md](docs/en/open_source/open_source_api/core/get_memory_by_id.md)
- [docs/en/open_source/open_source_api/core/search_memory.md](docs/en/open_source/open_source_api/core/search_memory.md)
- [src/memos/api/mcp_serve.py](src/memos/api/mcp_serve.py)
- [src/memos/mem_os/utils/default_config.py](src/memos/mem_os/utils/default_config.py)
- [tests/api/test_mcp_serve.py](tests/api/test_mcp_serve.py)

</details>



The Model Context Protocol (MCP) server provides a standardized interface for AI agents and MCP-compatible clients (such as Claude Desktop or IDE extensions) to interact with MemOS. It exposes the core capabilities of the Memory Operating System—including memory ingestion, multi-cube retrieval, and memory-augmented chat—as a set of discoverable tools.

## Architecture and Data Flow

The MCP server is implemented using the `FastMCP` framework, which wraps an instance of the `MOS` class. It translates MCP tool calls into internal `MOSCore` method invocations.

### MCP Integration Diagram
This diagram shows how the MCP Server bridges the "Natural Language Space" (user tools) to the "Code Entity Space" (internal MOS functions).

**MCP System Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (MCP Client)"
        A["Tool: chat(query)"]
        B["Tool: add_memory(messages)"]
        C["Tool: search_memories(query)"]
    end

    subgraph "MCPServerLayer (memos.api.mcp_serve)"
        D["MOSMCPServer"]
        E["FastMCP Instance"]
    end

    subgraph "CodeEntitySpace (memos.mem_os)"
        F["MOS (memos.mem_os.main)"]
        G["MOSCore (memos.mem_os.core)"]
        H["GeneralMemCube (memos.mem_cube.general)"]
        I["get_default (memos.mem_os.utils.default_config)"]
    end

    A -->|calls| D
    B -->|calls| D
    C -->|calls| D
    D -->|invokes| F
    D -.->|initializes with| I
    F -->|super().chat()| G
    F -->|add_memory()| G
    G -->|search()| H
```
Sources: `[src/memos/api/mcp_serve.py:125-137]()`, `[src/memos/api/mcp_serve.py:10-11]()`

## Implementation Details

The `MOSMCPServer` class handles the lifecycle of the MCP interface. It can either be initialized with an existing `MOS` instance or automatically configure one using environment variables via `load_default_config`.

### Key Class: MOSMCPServer
| Component | Role | Source |
| :--- | :--- | :--- |
| `self.mcp` | Instance of `FastMCP` that manages the JSON-RPC communication. | `[src/memos/api/mcp_serve.py:129-129]()` |
| `self.mos_core` | The underlying `MOS` engine instance. | `[src/memos/api/mcp_serve.py:133-136]()` |
| `_setup_tools()` | Method that registers internal MOS functions as MCP tools using decorators. | `[src/memos/api/mcp_serve.py:139-142]()` |

### Configuration Loading
The server uses `load_default_config` to map environment variables (e.g., `OPENAI_API_KEY`, `NEO4J_URI`) to the `MOSConfig` schema required by the core system. It specifically handles Neo4j Community Edition constraints by setting `use_multi_db=False` and `neo4j_auto_create=False` if detected.

| Env Var | Param Key | Default / Behavior |
| :--- | :--- | :--- |
| `MOS_TEXT_MEM_TYPE` | `text_mem_type` | Defaults to `tree_text`. |
| `NEO4J_DB_NAME` | `neo4j_db_name` | Defaults to `neo4j` for Community Edition. |
| `EMBEDDER_MODEL` | `embedder_model` | Defaults to `nomic-embed-text:latest`. |
| `MOS_NEO4J_SHARED_DB` | `use_multi_db` | Inverts the boolean to set multi-db mode. |

Sources: `[src/memos/api/mcp_serve.py:18-77]()`, `[src/memos/api/mcp_serve.py:104-105]()`, `[src/memos/api/mcp_serve.py:22-28]()`, `[src/memos/api/mcp_serve.py:113-114]()`

## Available Tools

The MCP server exposes the following primary tools to clients:

| Tool Name | Description | Internal Function |
| :--- | :--- | :--- |
| `chat` | Generates a response using relevant memories and optional CoT. | `mos_core.chat()` |
| `add_memory` | Ingests new content into specified memory cubes. | `mos_core.add_memory()` |
| `search_memories` | Performs hybrid search across accessible memory cubes. | `mos_core.search()` |
| `create_user` | Provisions a new user and their associated memory space. | `mos_core.create_user()` |
| `create_mem_cube` | Creates a specialized memory cube (e.g., for a specific project). | `mos_core.create_mem_cube()` |

### Tool Execution Flow
The following diagram illustrates the sequence when a client calls the `chat` tool.

**Chat Tool Sequence**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (e.g. Claude)"
    participant MCP as "MOSMCPServer (FastMCP)"
    participant MOS as "MOS (memos.mem_os.main)"
    participant Core as "MOSCore (memos.mem_os.core)"
    participant Cube as "GeneralMemCube"

    Client->>MCP: Call tool "chat(query='...')"
    MCP->>MOS: chat(query, user_id)
    Note over MOS: Check for CoT / PRO_MODE
    MOS->>Core: super().chat(query)
    Core->>Cube: search(query)
    Cube-->>Core: Return MOSSearchResult
    Core->>Core: Format Context
    Core->>Core: LLM Generate Response
    Core-->>MCP: String Response
    MCP-->>Client: JSON-RPC Result
```
Sources: `[src/memos/api/mcp_serve.py:142-160]()`, `[src/memos/api/mcp_serve.py:159-159]()`

## Search and Filtering

The `search_memories` tool provides granular control over retrieval. It allows clients to specify `user_id`, `cube_ids`, and complex `filter` objects.

*   **Filter Normalization**: The tool handles empty or `None` filters by defaulting to an empty search context to prevent errors in the underlying `mos_core.search` call.
*   **User Isolation**: By passing `cube_ids`, the client can restrict the search to specific isolated memory stores.

Sources: `[tests/api/test_mcp_serve.py:44-51]()`, `[tests/api/test_mcp_serve.py:74-80]()`, `[docs/en/open_source/open_source_api/core/search_memory.md:11-15]()`

## Deployment and Integration

The MCP server is typically started as a subprocess by an MCP client. It requires the environment to be configured with necessary API keys and database credentials.

### Environment Configuration
Key variables used by `mcp_serve.py`:
- `OPENAI_API_KEY`: Required for chat and embedding. `[src/memos/api/mcp_serve.py:32-32]()`
- `MOS_TEXT_MEM_TYPE`: Defaults to `tree_text`. `[src/memos/api/mcp_serve.py:34-34]()`
- `NEO4J_URI`: Connection string for the graph backend. `[src/memos/api/mcp_serve.py:35-35]()`
- `ENABLE_MEM_SCHEDULER`: Set to `true` to enable background memory reorganization. `[src/memos/api/mcp_serve.py:48-48]()`

### Running the Server
The server is executed using standard Python entry points or via the `mcp` CLI. The initialization of `MOSMCPServer` sets up the tool definitions via `_setup_tools()`.

Sources: `[src/memos/api/mcp_serve.py:125-137]()`, `[src/memos/api/mcp_serve.py:139-140]()`

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/configs/mem_reader.py](src/memos/configs/mem_reader.py)
- [src/memos/mem_reader/factory.py](src/memos/mem_reader/factory.py)
- [src/memos/mem_reader/multi_modal_struct.py](src/memos/mem_reader/multi_modal_struct.py)
- [src/memos/mem_reader/read_multi_modal/__init__.py](src/memos/mem_reader/read_multi_modal/__init__.py)
- [src/memos/mem_reader/read_multi_modal/base.py](src/memos/mem_reader/read_multi_modal/base.py)
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py](src/memos/mem_reader/read_multi_modal/file_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/utils.py](src/memos/mem_reader/read_multi_modal/utils.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



This document provides a comprehensive guide to memory operations in MemOS, covering the complete lifecycle from extraction and multi-modal processing to storage, quality control, and retrieval. Memory management in MemOS is centered around the **Memory Operating System (MOS)** metaphor, where different memory types are managed as system resources to augment AI agent interactions.

For detailed information on specific components, see the child pages:
- [Memory Extraction and Reading](#6.1) — Explain `MemReader` architecture, fast vs fine modes, multi-modal parsing, and LLM integration.
- [Multi-Modal Content Processing](#6.2) — Detail handling of text, files, images, and documents including chunking and specialized parsers.
- [Memory Search and Retrieval](#6.3) — Document search modes, hybrid retrieval strategies, graph/vector/BM25/fulltext search, and reranking.
- [Memory Quality and Deduplication](#6.4) — Explain MMR deduplication, hallucination filtering, memory rewriting, and merge strategies.
- [Tree Text Memory](#6.5) — Detail `TreeTextMemory` implementation, graph structure, memory types, and searcher integration.

---

## Memory Lifecycle and Component Architecture

Memory in MemOS follows a pipeline where raw input (conversations, files, images) is transformed into structured `TextualMemoryItem` objects, stored in a graph-based hierarchy, and maintained through background reorganization. The `MemReaderFactory` provides the entry point for creating specialized readers like `MultiModalStructMemReader` [src/memos/mem_reader/factory.py:16-23]().

### System-to-Code Mapping: Processing Pipeline

The following diagram bridges the high-level memory pipeline with the specific classes and files responsible for each stage.

```mermaid
graph TD
    subgraph "Input Layer"
        Raw["Raw Input<br/>(Messages/Files)"]
    end

    subgraph "Extraction & Processing [src/memos/mem_reader/]"
        Factory["MemReaderFactory<br/>[factory.py:16]"]
        SimpleReader["SimpleStructMemReader<br/>[simple_struct.py:167]"]
        MultiModal["MultiModalStructMemReader<br/>[multi_modal_struct.py:34]"]
        Prompt["MemReaderPrompts<br/>[mem_reader_prompts.py:1]"]
    end

    subgraph "Parsing & Chunking [src/memos/mem_reader/read_multi_modal/]"
        MMParser["MultiModalParser<br/>[multi_modal_struct.py:82]"]
        FileParser["FileContentParser<br/>[file_content_parser.py:50]"]
        Chunker["ChunkerFactory<br/>[simple_struct.py:203]"]
    end

    subgraph "Data Entities [src/memos/memories/textual/]"
        Item["TextualMemoryItem<br/>[simple_struct.py:144]"]
        Metadata["TreeNodeMetadata<br/>[simple_struct.py:146]"]
    end

    Raw --> Factory
    Factory --> SimpleReader
    Factory --> MultiModal
    MultiModal --> MMParser
    MMParser --> FileParser
    SimpleReader --> Prompt
    SimpleReader --> Chunker
    SimpleReader --> Item
    Item --> Metadata

    classDef codeNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Factory,SimpleReader,MultiModal,Prompt,MMParser,FileParser,Chunker,Item,Metadata codeNode
```

**Sources:**
- [src/memos/mem_reader/factory.py:16-23]()
- [src/memos/mem_reader/simple_struct.py:167-207]()
- [src/memos/mem_reader/multi_modal_struct.py:34-89]()
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-98]()

---

## Memory Types and Scopes

MemOS categorizes textual memory into primary scopes defined by their persistence and purpose. The extraction process uses specific prompts to categorize memories into `LongTermMemory` or `UserMemory` [src/memos/templates/mem_reader_prompts.py:29-30]().

| Scope | Purpose | Extraction Strategy |
| :--- | :--- | :--- |
| **LongTermMemory** | Persistent facts and shared experiences. | Extracted from both user and assistant (if acknowledged) [src/memos/templates/mem_reader_prompts.py:58-61](). |
| **UserMemory** | Profiles, preferences, and habits. | Focused on user's decisions, plans, and reactions [src/memos/templates/mem_reader_prompts.py:64-67](). |
| **SkillMemory** | Agentic capabilities and patterns. | Processed via specialized logic [src/memos/mem_scheduler/schemas/task_schemas.py:35](). |
| **PreferenceMemory** | User-specific style and interaction preferences. | Handled via `process_preference_fine` [src/memos/mem_reader/multi_modal_struct.py:14](). |

**Sources:**
- [src/memos/templates/mem_reader_prompts.py:1-111]()
- [src/memos/mem_scheduler/schemas/task_schemas.py:31-41]()
- [src/memos/mem_reader/multi_modal_struct.py:14-15]()

---

## Core Memory Operations

### 1. Memory Extraction and Reading
The `MemReader` component, specifically `SimpleStructMemReader`, transforms raw conversation data into `TextualMemoryItem` objects [src/memos/mem_reader/simple_struct.py:167](). It utilizes `SIMPLE_STRUCT_MEM_READER_PROMPT` to ensure third-person perspective, temporal resolution, and pronoun disambiguation [src/memos/templates/mem_reader_prompts.py:1-15](). The `MultiModalStructMemReader` extends this to handle complex message types [src/memos/mem_reader/multi_modal_struct.py:34]().
For details, see [Memory Extraction and Reading](#6.1).

**Sources:**
- [src/memos/mem_reader/simple_struct.py:167-207]()
- [src/memos/mem_reader/multi_modal_struct.py:34-62]()
- [src/memos/templates/mem_reader_prompts.py:1-111]()

### 2. Multi-Modal Content Processing
Processing involves parsing files and images using specialized components. `FileContentParser` handles various extensions including PDF, DOCX, and Markdown [src/memos/mem_reader/read_multi_modal/utils.py:42-45](). It can download content from URLs or process local paths, utilizing dedicated vision LLMs for images [src/memos/mem_reader/read_multi_modal/file_content_parser.py:100-135]().
For details, see [Multi-Modal Content Processing](#6.2).

**Sources:**
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-98]()
- [src/memos/mem_reader/read_multi_modal/utils.py:42-45]()
- [src/memos/mem_reader/multi_modal_struct.py:67-89]()

### 3. Memory Search and Retrieval
The system manages tasks like `QUERY_TASK_LABEL` and `MEM_UPDATE_TASK_LABEL` through a scheduler [src/memos/mem_scheduler/schemas/task_schemas.py:31-37](). Retrieval is triggered during chat turns to find relevant historical context, often delegating to specialized handlers [examples/mem_scheduler/memos_w_scheduler.py:93-101]().
For details, see [Memory Search and Retrieval](#6.3).

**Sources:**
- [src/memos/mem_scheduler/schemas/task_schemas.py:31-41]()
- [examples/mem_scheduler/memos_w_scheduler.py:168-173]()

### 4. Memory Quality and Deduplication
Memory quality is maintained through LLM-based filtering and rewriting. The `MultiModalStructMemReader` includes logic for splitting large memory items that exceed token limits into smaller, manageable chunks [src/memos/mem_reader/multi_modal_struct.py:115-144](). It also supports merging related memories using specialized prompts [src/memos/mem_reader/multi_modal_struct.py:21]().
For details, see [Memory Quality and Deduplication](#6.4).

**Sources:**
- [src/memos/mem_reader/multi_modal_struct.py:115-144]()
- [src/memos/mem_reader/multi_modal_struct.py:21]()
- [src/memos/mem_reader/simple_struct.py:27-33]()

### 5. Tree Text Memory
The memory is structured hierarchically to allow for efficient retrieval and reasoning. The `SimpleStructMemReader` creates `TextualMemoryItem` nodes with metadata like `tags`, `key`, and `embedding` [src/memos/mem_reader/simple_struct.py:144-161](). These nodes are designed to be compatible with a graph structure where relationships can be inferred.
For details, see [Tree Text Memory](#6.5).

**Sources:**
- [src/memos/mem_reader/simple_struct.py:144-161]()
- [src/memos/mem_reader/read_multi_modal/base.py:185-202]()

---

## Memory Management Data Flow

The following diagram illustrates the flow from a raw message to a stored memory item, showing the interaction between the reader, parser, and scheduler.

```mermaid
sequenceDiagram
    participant C as Client/SDK [examples/mem_scheduler/memos_w_scheduler.py]
    participant S as OptimizedScheduler [src/memos/mem_scheduler/optimized_scheduler.py]
    participant R as MultiModalReader [src/memos/mem_reader/multi_modal_struct.py]
    participant P as MultiModalParser [src/memos/mem_reader/read_multi_modal/file_content_parser.py]
    participant L as LLM/Embedder [src/memos/llms/factory.py]

    C->>S: submit_messages(messages, label="add")
    S->>R: process_chat_data(messages)
    R->>P: parse_message(message)
    P->>L: generate(prompt) / embed(text)
    L-->>P: structured_json / vector
    P-->>R: list[TextualMemoryItem]
    R->>R: _split_large_memory_item()
    R-->>S: final_memory_items
    S->>C: TaskStatus: completed
```

**Sources:**
- [examples/mem_scheduler/memos_w_scheduler.py:93-101]()
- [src/memos/mem_reader/multi_modal_struct.py:34-89]()
- [src/memos/mem_reader/multi_modal_struct.py:115-144]()
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-98]()

---

# Page: Memory Extraction and Reading

# Memory Extraction and Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/configs/mem_reader.py](src/memos/configs/mem_reader.py)
- [src/memos/mem_reader/factory.py](src/memos/mem_reader/factory.py)
- [src/memos/mem_reader/multi_modal_struct.py](src/memos/mem_reader/multi_modal_struct.py)
- [src/memos/mem_reader/read_multi_modal/__init__.py](src/memos/mem_reader/read_multi_modal/__init__.py)
- [src/memos/mem_reader/read_multi_modal/base.py](src/memos/mem_reader/read_multi_modal/base.py)
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py](src/memos/mem_reader/read_multi_modal/file_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/utils.py](src/memos/mem_reader/read_multi_modal/utils.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



Memory extraction is the process of converting raw multi-modal input data (chat conversations, documents, images, or files) into structured, searchable memory items within MemOS. The system uses specialized readers and a multi-modal parsing pipeline to identify, extract, and structure meaningful information into `TextualMemoryItem` objects.

This document covers the `MemReader` architecture, the distinction between **Fast** and **Fine** processing modes, multi-modal parsing logic, and the integration of Large Language Models (LLMs) for high-fidelity extraction.

## Architecture Overview

The memory extraction system is built around the `BaseMemReader` interface, which defines how memory is extracted from "scenes" (conversations or document sets). The primary implementation is `MultiModalStructMemReader`, which extends `SimpleStructMemReader` to handle complex message types including images and files.

### Reader Class Hierarchy

```mermaid
classDiagram
    class BaseMemReader {
        <<abstract>>
        +get_memory()
        +set_graph_db()
        +set_searcher()
    }
    
    class SimpleStructMemReader {
        +config: SimpleStructMemReaderConfig
        +llm: BaseLLM
        +general_llm: BaseLLM
        +embedder: BaseEmbedder
        +chunker: BaseChunker
        +get_memory()
        +_process_chat_data()
        +_process_doc_data()
    }
    
    class MultiModalStructMemReader {
        +config: MultiModalStructMemReaderConfig
        +image_parser_llm: BaseLLM
        +document_parser_llm: BaseLLM
        +multi_modal_parser: MultiModalParser
        +_embed_memory_items()
        +_split_large_memory_item()
    }
    
    class MemReaderFactory {
        +from_config(config_factory)
    }
    
    BaseMemReader <|-- SimpleStructMemReader
    SimpleStructMemReader <|-- MultiModalStructMemReader
    MemReaderFactory ..> BaseMemReader : creates
```

**Memory Reader Class Hierarchy**

Sources: [src/memos/mem_reader/base.py:1-20](), [src/memos/mem_reader/simple_struct.py:167-203](), [src/memos/mem_reader/multi_modal_struct.py:34-89](), [src/memos/mem_reader/factory.py:16-58]()

### Multi-Modal Parsing Pipeline

The `MultiModalParser` acts as a router, dispatching specific message parts (text, images, files, tools) to specialized sub-parsers.

```mermaid
graph TD
    subgraph "Input Dispatcher [MultiModalParser]"
        MMP["MultiModalParser.parse()"]
    end

    subgraph "Specialized Parsers"
        UP["UserParser<br/>(role: user)"]
        AP["AssistantParser<br/>(role: assistant)"]
        TP["ToolParser<br/>(role: tool)"]
        IP["ImageParser<br/>(type: image_url)"]
        FP["FileContentParser<br/>(type: file)"]
    end

    subgraph "LLM & Embedding [Code Entities]"
        LLM["LLMFactory<br/>(llm.generate)"]
        EMB["EmbedderFactory<br/>(embedder.embed)"]
    end

    MMP --> UP
    MMP --> AP
    MMP --> TP
    MMP --> IP
    MMP --> FP

    UP & AP & TP & IP & FP --> LLM
    UP & AP & TP & IP & FP --> EMB
```

**Multi-Modal Parsing Architecture**

Sources: [src/memos/mem_reader/multi_modal_struct.py:82-89](), [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:33-134](), [src/memos/llms/factory.py:1-20](), [src/memos/embedders/factory.py:1-20]()

## Processing Modes: Fast vs Fine

MemOS supports two distinct modes for memory extraction, balancing speed and cost against depth of understanding.

### Fast Mode (Direct Extraction)
Fast mode performs minimal processing. It treats the raw content of a message as the memory itself without rephrasing or reasoning.
- **LLM Usage**: None.
- **Logic**: Extracts raw text via `_extract_text_from_content`, assigns a `memory_type` based on the role (e.g., `UserMemory` for user messages), and generates an embedding using `self.embedder.embed`.
- **Tags**: Automatically tagged with `mode:fast`.

Sources: [src/memos/mem_reader/read_multi_modal/base.py:134-204](), [src/memos/mem_reader/read_multi_modal/base.py:35-59]()

### Fine Mode (LLM-Augmented Extraction)
Fine mode uses LLMs to "read" the context, resolve references, and extract structured facts.
- **LLM Usage**: High. Uses specialized prompts like `SIMPLE_STRUCT_MEM_READER_PROMPT`.
- **Logic**: Performs co-reference resolution (changing "I" to "The user"), temporal normalization, and thematic tagging via the `_build_node` logic.
- **Robustness**: If the LLM output is unparseable, `_get_llm_response` falls back to a salvaged `UserMemory` item to ensure no data is lost.

Sources: [src/memos/mem_reader/simple_struct.py:105-164](), [src/memos/templates/mem_reader_prompts.py:1-111](), [tests/mem_reader/test_simple_structure.py:121-149]()

## Multi-Modal Parsing Details

### Image Processing
The `ImageParser` handles `image_url` content parts. In **Fine Mode**, it uses an `image_parser_llm` (which requires vision capabilities) to describe the image and extract relevant memories.

- **Context Integration**: Sibling text parts in the same message are injected into the image prompt to provide intent context for the image.
- **Implementation**: The `ImageParser.parse_fine` method converts the image into a textual description which is then embedded and stored as a memory item.

Sources: [src/memos/mem_reader/multi_modal_struct.py:69-73](), [src/memos/mem_reader/read_multi_modal/image_parser.py:109-200]()

### File and Document Parsing
The `FileContentParser` handles attachments. It supports:
1. **Direct Markdown**: Hostnames defined in `direct_markdown_hostnames` return markdown directly without heavy parsing.
2. **Structured Parsing**: Uses specialized backends (e.g., `markitdown`) to convert PDFs, DOCX, and XLSX into text.
3. **Chunking**: Uses `markdown_text_splitter` or `text_splitter` to split large files before LLM extraction.

Sources: [src/memos/mem_reader/multi_modal_struct.py:75-89](), [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-98](), [src/memos/configs/mem_reader.py:74-78](), [src/memos/mem_reader/read_multi_modal/utils.py:109-126]()

### Skill and Preference Extraction
Beyond general facts, the reader can extract specialized memory types:
- **Skill Memory**: Extracted via `process_skill_memory_fine`, identifying reusable task-oriented procedures.
- **Preference Memory**: Extracted via `process_preference_fine`, identifying user-specific tastes, habits, and constraints.

Sources: [src/memos/mem_reader/multi_modal_struct.py:14-15](), [src/memos/mem_reader/simple_struct.py:187-192]()

## Memory Item Construction

The final output of any extraction is a `TextualMemoryItem`. This object bridges the "Natural Language Space" (the extracted text) with the "Code Entity Space" (metadata used by the Graph and Vector databases).

```mermaid
classDiagram
    class TextualMemoryItem {
        +str memory
        +TreeNodeTextualMemoryMetadata metadata
    }
    class TreeNodeTextualMemoryMetadata {
        +str user_id
        +str session_id
        +str memory_type
        +list tags
        +str key
        +list embedding
        +list sources
        +float confidence
        +dict info
    }
    TextualMemoryItem *-- TreeNodeTextualMemoryMetadata
```

**Memory Entity Structure**

Sources: [src/memos/memories/textual/item.py:18-38](), [src/memos/mem_reader/simple_struct.py:144-161]()

### Key Functions for Node Building
- `_build_node`: Core function that takes LLM output, parses the JSON, generates embeddings via `embedder.embed`, and returns a `TextualMemoryItem`. [src/memos/mem_reader/simple_struct.py:105-164]()
- `parse_json_result`: Robust utility to extract JSON from LLM markdown blocks, handling common formatting errors and unescaped characters. [src/memos/mem_reader/read_multi_modal/utils.py:52-105]()

## Chunking and Windowing

To handle long conversations and documents, the system implements splitting and windowing strategies.

1. **Chat Windowing**: Conversations are grouped into windows controlled by `chat_window_max_tokens` (default 1024). [src/memos/mem_reader/simple_struct.py:206]()
2. **Document Chunking**: Large memory items are split using `self.chunker.chunk` within `_split_large_memory_item`. [src/memos/mem_reader/multi_modal_struct.py:115-138]()
3. **Parallelism**: Chunks and windows are processed in parallel using `ContextThreadPoolExecutor`. [src/memos/mem_reader/multi_modal_struct.py:11-12](), [src/memos/mem_reader/simple_struct.py:16]()

Sources: [src/memos/mem_reader/simple_struct.py:197-206](), [src/memos/mem_reader/multi_modal_struct.py:107-166]()

## LLM Integration and Prompts

The extraction quality relies on engineered prompts stored in `memos.templates.mem_reader_prompts`.

| Prompt Name | Purpose | Language |
| :--- | :--- | :--- |
| `SIMPLE_STRUCT_MEM_READER_PROMPT` | Extract memories from chat logs | EN |
| `SIMPLE_STRUCT_MEM_READER_PROMPT_ZH` | Extract memories from chat logs | ZH |
| `SIMPLE_STRUCT_DOC_READER_PROMPT` | Extract facts from document chunks | EN |
| `GENERAL_STRUCT_STRING_READER_PROMPT` | Extract from raw text strings | EN |

Sources: [src/memos/mem_reader/simple_struct.py:89-102](), [src/memos/templates/mem_reader_prompts.py:1-143]()

---

# Page: Multi-Modal Content Processing

# Multi-Modal Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/chunkers/base.py](src/memos/chunkers/base.py)
- [src/memos/chunkers/charactertext_chunker.py](src/memos/chunkers/charactertext_chunker.py)
- [src/memos/chunkers/markdown_chunker.py](src/memos/chunkers/markdown_chunker.py)
- [src/memos/chunkers/simple_chunker.py](src/memos/chunkers/simple_chunker.py)
- [src/memos/configs/mem_reader.py](src/memos/configs/mem_reader.py)
- [src/memos/mem_reader/factory.py](src/memos/mem_reader/factory.py)
- [src/memos/mem_reader/multi_modal_struct.py](src/memos/mem_reader/multi_modal_struct.py)
- [src/memos/mem_reader/read_multi_modal/__init__.py](src/memos/mem_reader/read_multi_modal/__init__.py)
- [src/memos/mem_reader/read_multi_modal/assistant_parser.py](src/memos/mem_reader/read_multi_modal/assistant_parser.py)
- [src/memos/mem_reader/read_multi_modal/base.py](src/memos/mem_reader/read_multi_modal/base.py)
- [src/memos/mem_reader/read_multi_modal/file_content_parser.py](src/memos/mem_reader/read_multi_modal/file_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/image_parser.py](src/memos/mem_reader/read_multi_modal/image_parser.py)
- [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py](src/memos/mem_reader/read_multi_modal/multi_modal_parser.py)
- [src/memos/mem_reader/read_multi_modal/string_parser.py](src/memos/mem_reader/read_multi_modal/string_parser.py)
- [src/memos/mem_reader/read_multi_modal/system_parser.py](src/memos/mem_reader/read_multi_modal/system_parser.py)
- [src/memos/mem_reader/read_multi_modal/text_content_parser.py](src/memos/mem_reader/read_multi_modal/text_content_parser.py)
- [src/memos/mem_reader/read_multi_modal/tool_parser.py](src/memos/mem_reader/read_multi_modal/tool_parser.py)
- [src/memos/mem_reader/read_multi_modal/user_parser.py](src/memos/mem_reader/read_multi_modal/user_parser.py)
- [src/memos/mem_reader/read_multi_modal/utils.py](src/memos/mem_reader/read_multi_modal/utils.py)
- [src/memos/templates/tool_mem_prompts.py](src/memos/templates/tool_mem_prompts.py)
- [tests/chunkers/test_simple_chunker_fallback.py](tests/chunkers/test_simple_chunker_fallback.py)
- [tests/mem_reader/test_system_parser.py](tests/mem_reader/test_system_parser.py)

</details>



This document describes the multi-modal content processing system in MemOS, which handles the extraction and transformation of diverse content types (text, images, files, chat messages) into structured memory items. For information about memory extraction using LLM prompts, see [Memory Extraction and Reading](6.1). For storage of processed memories, see [Tree Text Memory](6.5).

## Overview

The multi-modal content processing system enables MemOS to ingest and process various input formats in a unified pipeline. It supports:

- **Chat messages** with different roles (user, assistant, system, tool)
- **Files** including documents (PDF, DOCX, etc.), markdown, and text files via URLs or local paths
- **Images** processed through vision-enabled LLMs
- **Mixed-modal content** where a single message contains multiple content types

The system operates in two modes:
- **Fast mode**: Quick extraction with minimal LLM calls, suitable for immediate response.
- **Fine mode**: Detailed extraction with LLM-powered analysis for high-quality structured memories.

**Sources**: [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:33-102](), [src/memos/mem_reader/read_multi_modal/base.py:134-224]()

## Architecture Components

### Core Classes

| Class | Responsibility | File Path |
|-------|---------------|-----------|
| `MultiModalStructMemReader` | Main entry point for multimodal memory reading, managing LLM configurations for specific parsers. | [src/memos/mem_reader/multi_modal_struct.py:34-90]() |
| `MultiModalParser` | Routes messages to specialized parsers based on type/role. | [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:33-102]() |
| `BaseMessageParser` | Abstract base class defining `parse_fast` and `parse_fine` interfaces. | [src/memos/mem_reader/read_multi_modal/base.py:81-224]() |
| `FileContentParser` | Processes file content (URLs, documents, markdown) and handles downloads. | [src/memos/mem_reader/read_multi_modal/file_content_parser.py:50-100]() |
| `ImageParser` | Extracts structured information from images using vision LLMs. | [src/memos/mem_reader/read_multi_modal/image_parser.py:30-41]() |
| `TextContentParser` | Handles plain text content parts in multimodal messages. | [src/memos/mem_reader/read_multi_modal/text_content_parser.py:29-45]() |
| `UserParser` | Processes user chat messages (potentially multimodal). | [src/memos/mem_reader/read_multi_modal/user_parser.py:26-40]() |
| `AssistantParser` | Processes assistant responses including refusals and tool calls. | [src/memos/mem_reader/read_multi_modal/assistant_parser.py:28-43]() |
| `SystemParser` | Processes system messages and extracts `<tool_schema>`. | [src/memos/mem_reader/read_multi_modal/system_parser.py:31-42]() |
| `ToolParser` | Processes tool call outputs and results. | [src/memos/mem_reader/read_multi_modal/tool_parser.py:28-39]() |

**Sources**: [src/memos/mem_reader/multi_modal_struct.py:67-89](), [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:66-101](), [src/memos/mem_reader/read_multi_modal/base.py:81-95]()

## Multi-Modal Parser Architecture

### Parser Routing Mechanism

The `MultiModalParser` acts as a central dispatcher, delegating messages to specific parser implementations based on the message structure.

**Parser Routing Logic Diagram**

```mermaid
graph TB
    Input["Input Message<br/>(MessagesType)"]
    
    MultiModalParser["MultiModalParser<br/>_get_parser()"]
    
    TypeCheck{"Has 'type' field?"}
    RoleCheck{"Has 'role' field?"}
    StringCheck{"Is string?"}
    
    TypeParsers["type_parsers Mapping"]
    RoleParsers["role_parsers Mapping"]
    StringParser["StringParser"]
    
    TextParser["TextContentParser<br/>(type='text')"]
    FileParser["FileContentParser<br/>(type='file')"]
    ImageParser["ImageParser<br/>(type='image_url')"]
    
    UserParser["UserParser<br/>(role='user')"]
    AssistantParser["AssistantParser<br/>(role='assistant')"]
    SystemParser["SystemParser<br/>(role='system')"]
    ToolParser["ToolParser<br/>(role='tool')"]
    
    Output["list[TextualMemoryItem]"]
    
    Input --> MultiModalParser
    MultiModalParser --> StringCheck
    StringCheck -->|Yes| StringParser
    StringCheck -->|No| TypeCheck
    TypeCheck -->|Yes| TypeParsers
    TypeCheck -->|No| RoleCheck
    RoleCheck -->|Yes| RoleParsers
    
    TypeParsers --> TextParser
    TypeParsers --> FileParser
    TypeParsers --> ImageParser
    
    RoleParsers --> UserParser
    RoleParsers --> AssistantParser
    RoleParsers --> SystemParser
    RoleParsers --> ToolParser
    
    StringParser --> Output
    TextParser --> Output
    FileParser --> Output
    ImageParser --> Output
    UserParser --> Output
    AssistantParser --> Output
    SystemParser --> Output
    ToolParser --> Output
```

**Parser Selection Logic**

The `MultiModalParser._get_parser()` method determines the appropriate parser:

1. **String messages** → `StringParser` [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:114-115]().
2. **Type field present** → Check `type_parsers` dictionary (handles `text`, `file`, `image_url`, `tool_input`, etc.) [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:123-127]().
3. **Role field present** → Check `role_parsers` dictionary (handles `system`, `user`, `assistant`, `tool`) [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:130-134]().

**Sources**: [src/memos/mem_reader/read_multi_modal/multi_modal_parser.py:103-137]()

## Fast Mode vs Fine Mode Processing

### Fast Mode

Fast mode provides quick, lightweight processing without LLM calls for most content types:

- **Text Extraction**: Uses `_extract_text_from_content` to handle strings, lists of parts, or file references [src/memos/mem_reader/read_multi_modal/base.py:35-59]().
- **Memory Categorization**: Determines `memory_type` based on role (e.g., `UserMemory` for users, `LongTermMemory` for others) [src/memos/mem_reader/read_multi_modal/base.py:170]().
- **Key Generation**: Generates a default lookup key using the first sentence or 80 characters of the text via `_derive_key` [src/memos/mem_reader/read_multi_modal/base.py:27-32]().
- **Tags**: Automatically adds the `mode:fast` tag to the metadata [src/memos/mem_reader/read_multi_modal/base.py:192]().

**Sources**: [src/memos/mem_reader/read_multi_modal/base.py:134-204]()

### Fine Mode

Fine mode performs deep analysis with LLM calls to extract structured, high-quality memories:

- **LLM Extraction**: Calls LLM (e.g., via `_get_doc_llm_response`) to extract facts and custom tags from chunks [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-98]().
- **Image Analysis**: Uses vision-enabled models to describe and categorize visual content [src/memos/mem_reader/read_multi_modal/image_parser.py:142-215]().
- **Deduplication**: Often involves merging or updating existing memories based on the extracted facts.

**Sources**: [src/memos/mem_reader/read_multi_modal/file_content_parser.py:53-98](), [src/memos/mem_reader/read_multi_modal/image_parser.py:142-215]()

## File Content Processing

### URL and Local File Handling

The `FileContentParser` handles various file sources:

| Source Type | Logic | Implementation |
|-------------|-------|----------------|
| **URLs** | Downloads via `requests`, handles direct markdown hosts, or saves to temp file | [src/memos/mem_reader/read_multi_modal/file_content_parser.py:100-134]() |
| **OSS Markdown** | Detects Aliyun OSS patterns for direct markdown parsing | [src/memos/mem_reader/read_multi_modal/file_content_parser.py:136-145]() |
| **Local Paths** | Currently not supported in fine mode to maintain environment isolation | [src/memos/mem_reader/read_multi_modal/file_content_parser.py:162-165]() |
| **Base64** | Heuristic detection via `_is_base64`; decoding placeholder exists | [src/memos/mem_reader/read_multi_modal/file_content_parser.py:147-160]() |

### Chunking and Parsing Flow

**File Content Data Flow Diagram**

```mermaid
graph LR
    URL["File URL / Path"]
    Download["FileContentParser<br/>_handle_url()"]
    Parser["ParserFactory<br/>(e.g. MarkItDown)"]
    Splitter["get_text_splitter()<br/>(e.g. MarkdownChunker)"]
    LLM["FileContentParser<br/>_get_doc_llm_response()"]
    Memory["TextualMemoryItem"]

    URL --> Download
    Download --> Parser
    Parser --> Splitter
    Splitter --> LLM
    LLM --> Memory
```

**Key Implementation Details**:

1. **Parser Selection**: Uses `ParserFactory` (defaulting to `markitdown`) to convert files to text/markdown [src/memos/mem_reader/read_multi_modal/utils.py:109-126]().
2. **Chunking Strategy**: 
   - Uses `MarkdownChunker` for markdown content to preserve header context [src/memos/mem_reader/read_multi_modal/utils.py:134-136]().
   - Falls back to `CharacterTextChunker` or `SimpleTextSplitter` [src/memos/mem_reader/read_multi_modal/utils.py:137-148]().
   - Default `chunk_size`: 1280 tokens; `chunk_overlap`: 200 tokens [src/memos/mem_reader/read_multi_modal/utils.py:114-115]().
3. **Chunk Splitting**: If a single `TextualMemoryItem` exceeds token limits, `MultiModalStructMemReader` uses the configured `chunker` to split it into multiple items while preserving original metadata [src/memos/mem_reader/multi_modal_struct.py:115-161]().

**Sources**: [src/memos/mem_reader/multi_modal_struct.py:115-161](), [src/memos/mem_reader/read_multi_modal/file_content_parser.py:100-134](), [src/memos/mem_reader/read_multi_modal/utils.py:109-181]()

## Specialized Parsers

### Image Processing (`ImageParser`)

The `ImageParser` extracts structured data from images using vision models:
- **Fast Mode**: Stores the image URL as a reference with `multimodal:image` tags [src/memos/mem_reader/read_multi_modal/image_parser.py:127-129]().
- **Fine Mode**: 
    - Detects language from context [src/memos/mem_reader/read_multi_modal/image_parser.py:188-199]().
    - Uses specialized prompts (`IMAGE_ANALYSIS_PROMPT_ZH/EN`) [src/memos/mem_reader/read_multi_modal/image_parser.py:201-203]().
    - Parses LLM-generated JSON into facts [src/memos/mem_reader/read_multi_modal/image_parser.py:208-215]().

### System Message Processing (`SystemParser`)

Handles system prompts and tool schemas:
- **Tool Schema Extraction**: Detects `<tool_schema>` tags [src/memos/mem_reader/read_multi_modal/system_parser.py:113-114]().
- **Token Optimization**: Recursively removes `description` keys and nested properties from schemas to reduce context window usage [src/memos/mem_reader/read_multi_modal/system_parser.py:150-179]().
- **Filtering**: Regular system prompts and internal review messages are skipped to avoid polluting user memory [src/memos/mem_reader/read_multi_modal/system_parser.py:117-122]().

### User and Assistant Parsers

- **`UserParser`**: Handles multimodal parts by detecting overall language across all text/file parts and creating corresponding `SourceMessage` objects [src/memos/mem_reader/read_multi_modal/user_parser.py:63-131]().
- **`AssistantParser`**: Specifically handles `refusal` content parts and `tool_calls` which may appear when text content is absent [src/memos/mem_reader/read_multi_modal/assistant_parser.py:146-180]().

**Sources**: [src/memos/mem_reader/read_multi_modal/image_parser.py:98-215](), [src/memos/mem_reader/read_multi_modal/system_parser.py:113-179](), [src/memos/mem_reader/read_multi_modal/user_parser.py:63-131](), [src/memos/mem_reader/read_multi_modal/assistant_parser.py:146-180]()

## Configuration and Factory

The `MultiModalStructMemReader` is configured via `MultiModalStructMemReaderConfig`, which allows specifying dedicated LLMs for image and document parsing [src/memos/configs/mem_reader.py:71-91](). The `MemReaderFactory` instantiates the reader based on the `multimodal_struct` backend identifier [src/memos/mem_reader/factory.py:19-23]().

**Sources**: [src/memos/configs/mem_reader.py:71-91](), [src/memos/mem_reader/factory.py:19-58]()

## Language Detection Utility

MemOS uses a ratio-based approach to detect if a text is Chinese or English:
1. **Cleaning**: Removes role prefixes, timestamps, URLs, and technical IDs [src/memos/mem_reader/read_multi_modal/utils.py:341-373]().
2. **Calculation**: If the ratio of Chinese characters to total characters exceeds 30%, it is classified as `zh`; otherwise, `en` [src/memos/mem_reader/read_multi_modal/utils.py:375-394]().

**Sources**: [src/memos/mem_reader/read_multi_modal/utils.py:334-394]()

---

# Page: Memory Search and Retrieval

# Memory Search and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/configs/memory.py](src/memos/configs/memory.py)
- [src/memos/mem_reader/strategy_struct.py](src/memos/mem_reader/strategy_struct.py)
- [src/memos/memories/textual/simple_tree.py](src/memos/memories/textual/simple_tree.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py](src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [src/memos/reranker/base.py](src/memos/reranker/base.py)
- [src/memos/reranker/concat.py](src/memos/reranker/concat.py)
- [src/memos/reranker/cosine_local.py](src/memos/reranker/cosine_local.py)
- [src/memos/reranker/factory.py](src/memos/reranker/factory.py)
- [src/memos/reranker/http_bge.py](src/memos/reranker/http_bge.py)
- [src/memos/reranker/http_bge_strategy.py](src/memos/reranker/http_bge_strategy.py)
- [src/memos/reranker/noop.py](src/memos/reranker/noop.py)
- [src/memos/reranker/strategies/__init__.py](src/memos/reranker/strategies/__init__.py)
- [src/memos/reranker/strategies/base.py](src/memos/reranker/strategies/base.py)
- [src/memos/reranker/strategies/concat_background.py](src/memos/reranker/strategies/concat_background.py)
- [src/memos/templates/mem_reader_strategy_prompts.py](src/memos/templates/mem_reader_strategy_prompts.py)

</details>



Memory search and retrieval is the core mechanism for querying and accessing stored memories in MemOS. This system implements a hybrid retrieval strategy that combines vector similarity, graph traversal, keyword matching, and fulltext search to find the most relevant memories for a given query. The search process supports multiple modes (fast, fine, mixture, deep), multiple memory types (working, long-term, user, tool, skill, preference), and includes advanced features like multi-stage reasoning, reranking, and deduplication.

---

## Search Architecture and Component Flow

The search system is organized in layers, from the API endpoint down to the graph database queries. The `Searcher` class (and its subclass `AdvancedSearcher`) serves as the primary orchestrator for the retrieval pipeline.

### Component Hierarchy

```mermaid
graph TB
    APIRequest["APISearchRequest<br/>src/memos/api/product_models.py"]
    SearchHandler["SearchHandler<br/>src/memos/api/handlers/search_handler.py"]
    SingleCubeView["SingleCubeView<br/>src/memos/multi_mem_cube/single_cube.py"]
    TreeTextMemory["TreeTextMemory<br/>src/memos/memories/textual/tree.py"]
    
    subgraph "Search Orchestration"
        Searcher["Searcher / AdvancedSearcher<br/>src/memos/memories/textual/tree_text_memory/retrieve/searcher.py"]
        TaskGoalParser["TaskGoalParser<br/>src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py"]
    end

    subgraph "Retrieval & Ranking"
        GraphRetriever["GraphMemoryRetriever<br/>src/memos/memories/textual/tree_text_memory/retrieve/recall.py"]
        Reranker["BaseReranker<br/>src/memos/reranker/base.py"]
        Reasoner["MemoryReasoner<br/>src/memos/memories/textual/tree_text_memory/retrieve/reasoner.py"]
    end

    GraphDB["Neo4jGraphDB<br/>src/memos/graph_dbs/neo4j.py"]
    Embedder["OllamaEmbedder<br/>src/memos/embedders/factory.py"]
    
    APIRequest --> SearchHandler
    SearchHandler --> SingleCubeView
    SingleCubeView --> TreeTextMemory
    TreeTextMemory --> Searcher
    Searcher --> TaskGoalParser
    Searcher --> GraphRetriever
    Searcher --> Reranker
    Searcher --> Reasoner
    GraphRetriever --> GraphDB
    GraphRetriever --> Embedder
    Reranker --> Embedder
```

**Sources:** [src/memos/memories/textual/tree.py:139-155](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-70](), [src/memos/memories/textual/simple_tree.py:25-41](), [src/memos/api/handlers/search_handler.py:10-25]()

---

## Search Modes

MemOS supports search modes that balance speed, precision, and reasoning depth, defined in the `SearchMode` enum [src/memos/types/general_types.py:90-96]().

| Mode | Speed | Precision | Description |
|------|-------|-----------|-------------|
| **fast** | High | Medium | Uses simple tokenization and vector similarity. Skips LLM-based goal parsing [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:55-81](). |
| **fine** | Low | High | Invokes LLMs for structured query analysis (topic/keys/tags) and multi-path recall [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:83-105](). |
| **mixture** | Medium | High | Combines aspects of both fast and fine modes for balanced performance [src/memos/types/general_types.py:95-95](). |
| **deep** | Very Low | Maximum | Implemented in `AdvancedSearcher`. Uses iterative reasoning to expand search phrases if initial results are insufficient [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:53-70](). |

### Goal Parsing and Analysis
The `TaskGoalParser` handles the initial processing of the user query:
- **Fast Mode**: Performs simple word splitting using `FastTokenizer` [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:55-61]().
- **Fine Mode**: Uses an LLM with `TASK_PARSE_PROMPT` to extract `memories` (rephrased queries), `keys`, `tags`, and determine if `internet_search` is required [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py:83-102]().

### Advanced Deep Search
The `AdvancedSearcher` implements a multi-stage reasoning loop. It uses `stage_retrieve` to determine if current memories suffice to answer a query via a `MemoryReasoner` [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:71-100](). If the `can_answer` check fails, it generates `missing_phrases` to trigger subsequent retrieval rounds [src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py:17-53]().

---

## Hybrid Retrieval Strategies

The retrieval system implements parallel paths that are merged into a unique candidate set. In `GraphMemoryRetriever`, the retrieval logic combines graph and vector stores [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:61-80]().

### Parallel Retrieval Paths

```mermaid
graph TB
    Goal["ParsedTaskGoal<br/>src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py"]
    
    subgraph "Retrieval Engine (GraphMemoryRetriever)"
        GraphRecall["_graph_recall()<br/>Structured tag/key matching"]
        VectorRecall["_vector_recall()<br/>Embedding similarity"]
        BM25Recall["_bm25_recall()<br/>EnhancedBM25 keyword ranking"]
        FulltextRecall["_fulltext_recall()<br/>Native DB fulltext search"]
    end
    
    Merge["Merge & Deduplicate<br/>by ID"]
    
    Goal --> GraphRecall
    Goal --> VectorRecall
    Goal --> BM25Recall
    Goal --> FulltextRecall
    GraphRecall --> Merge
    VectorRecall --> Merge
    BM25Recall --> Merge
    FulltextRecall --> Merge
```

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184](), [src/memos/memories/textual/simple_tree.py:52-56]()

### Retrieval Components
1. **Graph-Based Recall**: Matches structured metadata stored in the graph database. It uses the `keys` and `tags` generated by the `TaskGoalParser` to traverse nodes [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:134-141]().
2. **Vector Recall**: Uses `OllamaEmbedder` to generate query embeddings and performs similarity search across the specified `memory_scope` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:143-151]().
3. **BM25 Recall**: Utilizes `EnhancedBM25` for statistical keyword matching. This is enabled if the `search_strategy` configuration has `bm25: true` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:152-161]().
4. **Fulltext Recall**: Leverages database-native fulltext indexes (e.g., Neo4j or PolarDB) to search within the `memory` text field [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:162-171]().

---

## Reranking and Quality Control

Once candidates are gathered, they are refined to ensure the highest relevance.

### Reranking Implementation
The `Searcher` uses `_maybe_rerank` to prioritize results [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96](). Backends include:
- **HTTP BGE**: Connects to an external cross-encoder service (e.g., `bge-reranker-v2-m3`) via `HTTPBGEReranker` [src/memos/reranker/http_bge.py:52-75](). It supports metadata-based boosting using `boost_weights` [src/memos/reranker/http_bge.py:117-121]().
- **Cosine Local**: Calculates similarity based on local embeddings and level weights (topic, concept, fact) [src/memos/reranker/cosine_local.py]().
- **Strategy Reranker**: Uses specialized strategies like `concat_background` to include context in the reranking process [src/memos/reranker/http_bge_strategy.py]().

### Post-Processing and Deduplication
After retrieval, the system performs:
- **Deduplication**: The `_deduplicate_results` method removes overlapping memories [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:172-175]().
- **Usage History Updates**: The `_update_usage_history` method tracks which memories were retrieved to inform future consolidation [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:187-188]().
- **Relativity Filtering**: Results can be filtered based on a `relativity` threshold (default 0.45) in the `ChatRequest` [src/memos/api/product_models.py:166-174]().

---

## Specialized Memory Scopes

Retrieval is segmented by `memory_scope` to target specific cognitive layers [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:110-120]().

| Memory Scope | Role | Implementation Detail |
|--------------|------|-----------------------|
| `WorkingMemory` | Short-term context | Retrieves all activated entries for the user without session filtering [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:122-131](). |
| `LongTermMemory` | Episodic/Factual | The primary target for hybrid graph/vector recall [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:112](). |
| `UserMemory` | Personal profile | Stores user-specific preferences and habits [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:113](). |
| `PreferenceMemory`| Soft constraints | Searched during chat to influence response style [src/memos/multi_mem_cube/single_cube.py:113](). |
| `SkillMemory` | Procedural knowledge| Contains induced strategies and task trajectories [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:117](). |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:110-131](), [src/memos/multi_mem_cube/single_cube.py:89-133](), [src/memos/api/handlers/memory_handler.py:54-88]()

---

## Search Configuration

The behavior of the search system is governed by the `TreeTextMemoryConfig` [src/memos/memories/textual/tree.py:42-56]().

| Parameter | Description | Source |
|-----------|-------------|--------|
| `search_strategy` | Dictionary enabling `bm25`, `cot` (Chain of Thought), or `fast_graph`. | [src/memos/memories/textual/tree.py:58-61]() |
| `reranker` | Configures the backend (e.g., `cosine_local`, `http_bge`) and weights. | [src/memos/memories/textual/tree.py:63-75]() |
| `include_embedding` | Boolean to include vector data in the response for downstream tasks. | [src/memos/memories/textual/tree.py:101]() |
| `internet_retriever` | Configures external search (e.g., BochaAI) if internal memory is insufficient. | [src/memos/memories/textual/tree.py:90-99]() |

**Sources:** [src/memos/memories/textual/tree.py:42-102](), [src/memos/memories/textual/simple_tree.py:43-69](), [src/memos/configs/memory.py:143-204]()

---

# Page: Memory Quality and Deduplication

# Memory Quality and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/mem_feedback/feedback.py](src/memos/mem_feedback/feedback.py)
- [src/memos/mem_feedback/simple_feedback.py](src/memos/mem_feedback/simple_feedback.py)
- [src/memos/mem_feedback/utils.py](src/memos/mem_feedback/utils.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/templates/mem_feedback_prompts.py](src/memos/templates/mem_feedback_prompts.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



This document covers memory quality control and deduplication mechanisms in MemOS. It explains how the system ensures high-quality, non-redundant memories through hallucination filtering, rewriting, conflict detection, and multiple deduplication strategies applied at different stages of the memory lifecycle.

For information about memory extraction and initial processing, see [Memory Extraction and Reading](6.1). For search and retrieval strategies, see [Memory Search and Retrieval](6.3).

---

## Overview

MemOS implements quality control and deduplication at three key stages:

1.  **Extraction Time**: Hallucination filtering and rewriting during memory creation in `SimpleStructMemReader` [src/memos/mem_reader/simple_struct.py:167-170]().
2.  **Pre-Add Time**: Conflict detection and similarity-based update filtering before storing new memories via `MemFeedback` logic [src/memos/mem_feedback/feedback.py:144-156]().
3.  **Retrieval Time**: Deduplication of search results in the retrieval pipeline to ensure diverse context for the agent [src/memos/mem_feedback/feedback.py:84-95]().

These mechanisms ensure that stored memories are accurate, non-contradictory, and deduplicated when presented to downstream systems.

---

## Memory Quality Control Pipeline

### Quality Control During Extraction

The `SimpleStructMemReader` class applies quality filters during memory extraction. It utilizes a dual-LLM approach where a main LLM handles extraction and a `general_llm` handles quality tasks like hallucination filtering and rewriting [src/memos/mem_reader/simple_struct.py:178-186]().

```mermaid
flowchart TD
    Input["Input Messages"]
    Extract["SimpleStructMemReader.get_memory()<br/>Extract raw memories"]
    FilterEnabled{"SIMPLE_STRUCT_ADD_FILTER<br/>== 'true'?"}
    HallucinationFilter["filter_hallucination_in_memories()<br/>LLM-based filtering"]
    RewriteFilter["rewrite_memories()<br/>LLM-based rewriting"]
    Store["Store to GraphDB via<br/>MemoryManager.add()"]
    
    Input --> Extract
    Extract --> FilterEnabled
    FilterEnabled -->|Yes| HallucinationFilter
    FilterEnabled -->|No| Store
    HallucinationFilter --> RewriteFilter
    RewriteFilter --> Store
```
Sources: [src/memos/mem_reader/simple_struct.py:178-186](), [src/memos/mem_reader/simple_struct.py:105-165]()

**Hallucination Filtering**

The filtering process uses the `general_llm` to identify and remove hallucinated or unsupported memories by comparing them against the original source messages [src/memos/mem_reader/simple_struct.py:182-186](). The system uses `parse_keep_filter_response` to extract the filtering decision from the LLM output [src/memos/mem_reader/utils.py:31]().

```mermaid
flowchart LR
    Messages["Original Messages"]
    Memories["Extracted Memories"]
    Prompt["Build Prompt<br/>PROMPT_MAPPING['hallucination_filter']"]
    LLM["general_llm.generate()"]
    Parse["parse_keep_filter_response()"]
    Filter["Filter memories<br/>based on 'keep' field"]
    Output["Filtered Memory List"]
    
    Messages --> Prompt
    Memories --> Prompt
    Prompt --> LLM
    LLM --> Parse
    Parse --> Filter
    Memories --> Filter
    Filter --> Output
```
Sources: [src/memos/mem_reader/simple_struct.py:182-186](), [src/memos/mem_reader/utils.py:31](), [src/memos/templates/mem_reader_prompts.py:1-50]()

**Memory Rewriting**

The rewriting logic refines memory text to improve clarity and remove ambiguity while preserving factual content. The `parse_rewritten_response` utility is used to handle the LLM's suggested edits [src/memos/mem_reader/utils.py:32]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `messages` | `list[dict]` | Original conversation messages |
| `memory_list` | `list[TextualMemoryItem]` | Memories to rewrite |
| `user_only` | `bool` | If True, only considers user messages |

Sources: [src/memos/mem_reader/simple_struct.py:105-165](), [src/memos/mem_reader/utils.py:32]()

---

## Memory Feedback and Conflict Detection

MemOS uses a specialized `MemFeedback` component to handle updates and conflict detection [src/memos/mem_feedback/feedback.py:68-70](). It integrates a `MemoryManager` to perform operations on the underlying `graph_store` [src/memos/mem_feedback/feedback.py:79-84]().

### Keyword Replacement Detection
Before adding or updating, the system checks if the user is requesting a specific keyword replacement via `_keyword_replace_judgement` [src/memos/mem_feedback/feedback.py:177-186](). This uses the `KEYWORDS_REPLACE` prompt template [src/memos/templates/mem_feedback_prompts.py:1-55]().

```mermaid
flowchart TD
    Start["User Feedback Content"]
    DetectLang["detect_lang()"]
    Prompt["KEYWORDS_REPLACE prompt"]
    LLM["llm.generate()"]
    Parse["extract_bracket_content()"]
    Decision{"Is Keyword Replace?"}
    Apply["Update Graph via Cypher"]
    Normal["Proceed to Normal Feedback"]
    
    Start --> DetectLang
    DetectLang --> Prompt
    Prompt --> LLM
    LLM --> Parse
    Parse --> Decision
    Decision -->|True| Apply
    Decision -->|False| Normal
```
Sources: [src/memos/mem_feedback/feedback.py:177-186](), [src/memos/mem_feedback/utils.py:155-191](), [src/memos/templates/mem_feedback_prompts.py:1-55]()

### Update Filtering
The system avoids redundant updates by calculating similarity between new and old memory text. The `should_keep_update` function implements a token-based similarity check to decide if a change is significant enough to warrant a database update [src/memos/mem_feedback/utils.py:30-37]().

| Condition | Threshold (Change Ratio) | Action |
| :--- | :--- | :--- |
| `old_len < 200` tokens | `change_ratio < 0.7` | Keep Update |
| `old_len >= 200` tokens | `change_ratio < 0.2` | Keep Update |
| `change_ratio == 0` | - | Skip (No change) |

Sources: [src/memos/mem_feedback/utils.py:30-61]()

---

## Retrieval Time Deduplication

When memories are retrieved, the system applies deduplication to ensure the AI agent receives diverse and relevant information without overwhelming the context window.

### Token Estimation for Deduplication
Deduplication logic relies on token counts to manage context window limits. `estimate_tokens` provides a heuristic for both English and Chinese text by applying different weights to character types [src/memos/mem_feedback/utils.py:7-27]().

```mermaid
flowchart LR
    Text["Memory Text"]
    ZH["Chinese Chars * 1.5"]
    EN["English Words * 1.33"]
    Other["Other Chars * 0.5"]
    Sum["Sum and Max(1, result)"]
    
    Text --> ZH
    Text --> EN
    Text --> Other
    ZH --> Sum
    EN --> Sum
    Other --> Sum
```
Sources: [src/memos/mem_feedback/utils.py:7-27]()

### Memory Chunking
To facilitate batch processing and quality checks, memories are split into chunks based on token limits using `split_into_chunks` [src/memos/mem_feedback/utils.py:95-124]().

---

## Memory Management and Persistence

The `MemoryManager` orchestrates the final storage of high-quality memories into the graph database [src/memos/memories/textual/tree_text_memory/organize/manager.py:31-36]().

**Key Components in Storage Quality:**
- **Embedding Generation**: All memories are embedded using `EmbedderFactory` before storage to ensure retrieval quality [src/memos/mem_reader/simple_struct.py:138]().
- **Metadata Enrichment**: Each `TextualMemoryItem` is assigned a `confidence` score (default 0.99) and source tracking [src/memos/mem_reader/simple_struct.py:144-161]().

```mermaid
classDiagram
    class TextualMemoryItem {
        +str memory
        +TreeNodeTextualMemoryMetadata metadata
    }
    class TreeNodeTextualMemoryMetadata {
        +str user_id
        +str session_id
        +str memory_type
        +list tags
        +list embedding
        +float confidence
        +str status
    }
    TextualMemoryItem *-- TreeNodeTextualMemoryMetadata
```
Sources: [src/memos/mem_reader/simple_struct.py:144-161](), [src/memos/memories/textual/item.py:34-38]()

---

## Quality Configuration Reference

Quality settings are initialized in the server bootstrap phase. The system uses a `MemFeedbackConfig` to control behavior such as whether to trigger reorganization during feedback [src/memos/mem_feedback/feedback.py:69-76]().

| Component | Configuration Class | Source |
| :--- | :--- | :--- |
| Memory Reader | `SimpleStructMemReaderConfig` | [src/memos/configs/mem_reader.py:15]() |
| Feedback System | `MemFeedbackConfig` | [src/memos/configs/memory.py:12]() |
| Task Labels | `MEM_UPDATE_TASK_LABEL` | [src/memos/mem_scheduler/schemas/task_schemas.py:37]() |

Sources: [src/memos/mem_feedback/feedback.py:69-76](), [src/memos/mem_scheduler/schemas/task_schemas.py:31-41]()

---

# Page: Tree Text Memory

# Tree Text Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/organize/manager.py](src/memos/memories/textual/tree_text_memory/organize/manager.py)
- [src/memos/memories/textual/tree_text_memory/organize/relation_reason_detector.py](src/memos/memories/textual/tree_text_memory/organize/relation_reason_detector.py)
- [src/memos/memories/textual/tree_text_memory/organize/reorganizer.py](src/memos/memories/textual/tree_text_memory/organize/reorganizer.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [src/memos/templates/tree_reorganize_prompts.py](src/memos/templates/tree_reorganize_prompts.py)
- [tests/memories/textual/test_tree_manager.py](tests/memories/textual/test_tree_manager.py)

</details>



## Purpose and Scope

`TreeTextMemory` is the hierarchical graph-based implementation of textual memory storage in MemOS. It organizes memories as nodes in a graph database with parent-child relationships, enabling both semantic similarity search and structural traversal. This page documents the tree structure, memory node types, hierarchical organization strategies, and the periodic reorganization process that maintains memory quality.

For information about memory extraction from messages and documents, see [6.1 Memory Extraction and Reading](). For search and retrieval operations, see [6.3 Memory Search and Retrieval]().

**Sources:** [src/memos/memories/textual/tree.py:39-42]()

---

## Architecture Overview

`TreeTextMemory` coordinates multiple subsystems to provide hierarchical memory management. The system consists of a main controller (`TreeTextMemory`), a memory manager for adding and organizing memories, a reorganizer for periodic structure optimization, and an advanced searcher for retrieval operations.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Code Entity Space: TreeTextMemory [src/memos/memories/textual/tree.py]"
        TTM["TreeTextMemory"]
        Config["TreeTextMemoryConfig"]
    end
    
    subgraph "Code Entity Space: Core Logic"
        MM["MemoryManager [src/memos/memories/textual/tree_text_memory/organize/manager.py]"]
        GSR["GraphStructureReorganizer [src/memos/memories/textual/tree_text_memory/organize/reorganizer.py]"]
        Searcher["AdvancedSearcher [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py]"]
    end
    
    subgraph "Code Entity Space: Supporting Services"
        ExtractorLLM["extractor_llm [LLMFactory]"]
        DispatcherLLM["dispatcher_llm [LLMFactory]"]
        Embedder["embedder [EmbedderFactory]"]
        Reranker["reranker [RerankerFactory]"]
    end
    
    subgraph "Storage Layer"
        GraphDB[("graph_store [Neo4jGraphDB / PolarDBGraphDB / NebulaGraphDB]")]
    end
    
    Config --> TTM
    TTM --> MM
    TTM --> GSR
    TTM --> Searcher
    TTM --> ExtractorLLM
    TTM --> DispatcherLLM
    TTM --> Embedder
    TTM --> Reranker
    TTM --> GraphDB
    
    MM --> ExtractorLLM
    MM --> Embedder
    MM --> GraphDB
    MM --> GSR
    
    GSR --> DispatcherLLM
    GSR --> Embedder
    GSR --> GraphDB
    
    Searcher --> DispatcherLLM
    Searcher --> Embedder
    Searcher --> GraphDB
    Searcher --> Reranker
```

**Key Classes and Their Roles:**

| Class | File | Purpose |
|-------|------|---------|
| `TreeTextMemory` | [src/memos/memories/textual/tree.py:39-40]() | Main controller; orchestrates memory operations. |
| `MemoryManager` | [src/memos/memories/textual/tree_text_memory/organize/manager.py:54-55]() | Handles memory addition (batch/parallel) and initial organization. |
| `GraphStructureReorganizer` | [src/memos/memories/textual/tree_text_memory/organize/reorganizer.py:81-82]() | Performs periodic clustering and hierarchy building via consumer loop. |
| `Searcher` | [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-47]() | Base search class executing retrieval queries with hybrid search. |
| `AdvancedSearcher` | [src/memos/memories/textual/tree_text_memory/retrieve/advanced_searcher.py:12-13]() | Extension of Searcher used in TreeTextMemory for sophisticated retrieval. |
| `GraphMemoryRetriever` | [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:59-60]() | Unified retriever combining graph, vector, and full-text logic. |

**Sources:** [src/memos/memories/textual/tree.py:48-101](), [src/memos/memories/textual/tree_text_memory/organize/manager.py:54-88](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-76](), [src/memos/memories/textual/tree.py:24-26]()

---

## Memory Node Structure

Each memory in `TreeTextMemory` is represented as a `TextualMemoryItem` with `TreeNodeTextualMemoryMetadata`. The metadata captures both content-level information (key, tags, embedding) and structural information (type, sources, parent relationships).

### TextualMemoryItem Schema

```python
TextualMemoryItem {
    id: str                              # UUID for the memory node
    memory: str                          # The actual memory content/value
    metadata: TreeNodeTextualMemoryMetadata
}
```

### TreeNodeTextualMemoryMetadata Fields

| Field | Type | Purpose |
|-------|------|---------|
| `user_id` | `str` | User who owns this memory. |
| `memory_type` | `str` | Memory scope classification (e.g., `LongTermMemory`). |
| `status` | `str` | Node lifecycle state (`activated`, `archived`). |
| `key` | `str` | Short title/summary of memory. |
| `tags` | `list[str]` | Semantic keywords for retrieval. |
| `embedding` | `list[float]` | Vector representation. |
| `type` | `str` | Node type classification (`fact`, `experience`, `topic`). |
| `sources` | `list` | Original messages that generated this memory. |
| `background` | `str` | Contextual summary; often contains `[working_binding:<uuid>]`. |
| `created_at` | `datetime` | Creation timestamp. |
| `updated_at` | `datetime` | Last modification timestamp. |

**Sources:** [src/memos/memories/textual/item.py:5-22](), [src/memos/memories/textual/tree.py:22-23](), [src/memos/memories/textual/tree_text_memory/organize/manager.py:23-51]()

---

## Memory Types and Scopes

`TreeTextMemory` segregates memories into scopes with different retention policies. Each scope serves a specific role in the memory hierarchy.

### Memory Scope Characteristics

| Scope | Purpose | Default Size | Retention Policy |
|-------|---------|--------------|------------------|
| **WorkingMemory** | Recent conversation context; active session state. | 20 | FIFO/Cleanup (managed by `MemoryManager`). |
| **LongTermMemory** | Persistent facts and knowledge. | 1500 | Reorganized periodically. |
| **UserMemory** | User-specific profile, preferences, personal info. | 480 | Reorganized periodically. |
| **SkillMemory** | Tool-use skills or procedural knowledge. | N/A | Specialized retrieval via `skill_mem_top_k`. |
| **PreferenceMemory**| User preferences extracted from interactions. | N/A | Specialized retrieval via `pref_mem_top_k`. |

The `MemoryManager` enforces these limits by monitoring the current memory size against configured thresholds.

**Sources:** [src/memos/memories/textual/tree_text_memory/organize/manager.py:67-81](), [src/memos/memories/textual/tree.py:82-86](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:117-121]()

---

## Hierarchical Organization

`TreeTextMemory` builds hierarchical relationships through parent-child edges. Parent nodes summarize clusters of semantically related child nodes, forming a multi-level tree structure.

### Organization Pipeline Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Raw Messages / Documents"]
    end

    subgraph "Code Entity Space: MemoryManager [src/memos/memories/textual/tree_text_memory/organize/manager.py]"
        Add["_add_memories_batch()"]
        Cleanup["_cleanup_working_memory()"]
    end

    subgraph "Code Entity Space: GraphStructureReorganizer [src/memos/memories/textual/tree_text_memory/organize/reorganizer.py]"
        Opt["optimize_structure()"]
        MsgLoop["_run_message_consumer_loop()"]
        Summ["_summarize_cluster() [LLM]"]
        Edge["_link_cluster_nodes() [PARENT edge]"]
    end

    Input --> Add
    Add --> Cleanup
    Add --> MsgLoop
    MsgLoop --> Opt
    Opt --> Summ
    Summ --> Edge
```

### Batch Processing and Cleanup

The `MemoryManager` supports `_add_memories_batch`, which is more efficient for large insertions. It also handles the cleanup of temporary `WorkingMemory` nodes using `working_binding` tags found in the metadata background to link temporary nodes to final consolidated nodes.

**Sources:** [src/memos/memories/textual/tree_text_memory/organize/manager.py:138-197](), [src/memos/memories/textual/tree_text_memory/organize/manager.py:23-51]()

---

## Retrieval and Search Integration

`TreeTextMemory`'s hierarchical structure enables efficient search through multiple strategies managed by the `Searcher` and `GraphMemoryRetriever`.

### Hybrid Retrieval Flow

The `GraphMemoryRetriever.retrieve()` method combines multiple paths:

- **Vector Similarity Search**: Uses embeddings to find semantically similar nodes via `_vector_recall` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:143-151]().
- **Graph-based Lookup**: Runs graph traversal from the dispatch plan via `_graph_recall` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:135-141]().
- **BM25 Search**: Optional keyword-based retrieval via `_bm25_recall` using `EnhancedBM25` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:152-161]().
- **Full-text Search**: Optional text search on indexed properties via `_fulltext_recall` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:162-171]().

### Search Modes

- **`fast` mode**: Directly uses origin task description or simple tokenization via `TaskGoalParser` [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:130-135]().
- **`fine` mode**: Uses LLM to parse structured topics, keys, and tags, often triggering the `MemoryReasoner` [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:69-70]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:79-182](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-156](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:209-213]()

---

## Storage Backends

`TreeTextMemory` supports multiple graph database backends through a unified interface.

### Supported Backends

| Backend | Implementation Class | Key Features |
|---------|----------------------|--------------|
| **Neo4j** | `Neo4jGraphDB` | Native vector indexing, Cypher support, multi-database tenant isolation. |
| **PolarDB** | `PolarDBGraphDB` | SQL/Cypher hybrid via Apache AGE, optimized lightweight search. |

### Vector Indexing Implementation

Backends like `Neo4jGraphDB` create vector indexes on the `embedding` property of `Memory` labels. The system supports a `_LIGHTWEIGHT_VECTOR_RETURN_FIELDS` set to optimize retrieval performance by limiting returned metadata during vector recall.

**Sources:** [src/memos/graph_dbs/factory.py:17-17](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:15-52]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/llm.py](examples/basic_modules/llm.py)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/configs/llm.py](src/memos/configs/llm.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/llms/factory.py](src/memos/llms/factory.py)
- [src/memos/llms/minimax.py](src/memos/llms/minimax.py)
- [src/memos/llms/openai.py](src/memos/llms/openai.py)
- [tests/configs/test_llm.py](tests/configs/test_llm.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/llms/test_enable_thinking.py](tests/llms/test_enable_thinking.py)
- [tests/llms/test_minimax.py](tests/llms/test_minimax.py)

</details>



## Purpose and Scope

The Configuration System provides centralized management of all runtime settings and service credentials in MemOS. It handles configuration from multiple sources including environment variables, `.env` files, and dynamic configuration servers (Nacos), ensuring consistent access to settings across the application.

This page covers the configuration infrastructure, loading mechanisms, and component-specific configuration schemas. 

*   For details on `APIConfig` and dynamic updates, see [System Configuration](#7.1).
*   For details on LLM and embedding service integration, see [LLM and Embedder Configuration](#7.2).
*   For details on backend storage and retrieval settings, see [Backend Configuration](#7.3).

**Sources:** [src/memos/api/config.py:1-258]()

---

## Configuration Architecture Overview

The configuration system is organized into three layers: configuration sources, the central configuration access layer (`APIConfig`), and component-specific configuration factories.

### Configuration Flow: Natural Language to Code Entities

The following diagram illustrates how high-level configuration concepts map to specific code entities, managers, and factories.

**Configuration Mapping Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space (Concepts)"
        Env["Environment Variables"]
        DynConfig["Dynamic Config (Nacos)"]
        LLMSettings["LLM & Model Settings"]
        StorageSettings["Database & Vector Settings"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        ConfigPy["src/memos/api/config.py"]
        NacosMgr["NacosConfigManager"]
        LLMFactory["LLMConfigFactory"]
        GraphDBFactory["GraphDBConfigFactory"]
        ConfigBuilders["config_builders.py"]
    end
    
    Env -.->|Parsed by| ConfigPy
    DynConfig -.->|Managed by| NacosMgr
    LLMSettings -.->|Instantiated by| LLMFactory
    StorageSettings -.->|Instantiated by| GraphDBFactory
    
    NacosMgr -->|Updates| os_environ["os.environ"]
    ConfigPy -->|Data Source| ConfigBuilders
    ConfigBuilders -->|Validates| LLMFactory
    ConfigBuilders -->|Validates| GraphDBFactory
```

**Sources:** [src/memos/api/config.py:25-258](), [src/memos/configs/llm.py:154-185](), [src/memos/graph_dbs/factory.py:1-27]()

---

## Configuration Components

### System Configuration
The core of the system relies on `APIConfig` and `NacosConfigManager`. `APIConfig` acts as a static provider for environment-based settings, while `NacosConfigManager` enables real-time configuration watching and synchronization.

*   **`APIConfig`**: Provides standardized access to LLM, database, and scheduler settings via methods like `get_openai_config` or `get_neo4j_config`.
*   **`NacosConfigManager`**: Implements a watch loop `start_watch_if_enabled` [src/memos/api/config.py:179-195]() to poll Nacos servers and update `os.environ` dynamically using `_update_env_from_dict` [src/memos/api/config.py:31-60](). It supports type inference for booleans, integers, and floats during property parsing [src/memos/api/config.py:114-143]().

For details, see [System Configuration](#7.1).

### LLM and Embedder Configuration
MemOS utilizes a factory pattern to manage diverse AI backends. `LLMConfigFactory` translates raw configuration dictionaries into typed objects for OpenAI, vLLM, Ollama, Azure, DeepSeek, and MiniMax.

**LLM Configuration Mapping**
```mermaid
graph LR
    subgraph "Code Entities (Backends)"
        OAI["OpenAILLMConfig"]
        VLLM["VLLMLLMConfig"]
        OLL["OllamaLLMConfig"]
        AZ["AzureLLMConfig"]
        DS["DeepSeekLLMConfig"]
        MM["MinimaxLLMConfig"]
    end
    
    subgraph "Factory Logic"
        Factory["LLMConfigFactory<br/>src/memos/configs/llm.py"]
    end
    
    Factory -->|backend='openai'| OAI
    Factory -->|backend='vllm'| VLLM
    Factory -->|backend='ollama'| OLL
    Factory -->|backend='azure'| AZ
    Factory -->|backend='deepseek'| DS
    Factory -->|backend='minimax'| MM
```

*   **Thinking Support**: Modern models (e.g., DeepSeek-R1) are supported via the `enable_thinking` field in `OpenAILLMConfig` [src/memos/configs/llm.py:31-35]() and `AzureLLMConfig` [src/memos/configs/llm.py:100-104]().
*   **Backup Clients**: Primary LLM failures can trigger fallback to a secondary provider if `backup_client` is enabled in the configuration [src/memos/configs/llm.py:36-51]().

For details, see [LLM and Embedder Configuration](#7.2).

### Backend Configuration
Storage and retrieval behavior is governed by specific configuration schemas for Graph Databases (Neo4j, PolarDB, PostgreSQL) and Vector Stores.

*   **Graph Databases**: `GraphStoreFactory` creates instances based on the `backend` key [src/memos/graph_dbs/factory.py:14-19](). 
*   **Neo4j Multi-Tenancy**: Supports `use_multi_db` for physical isolation or `user_name` for logical isolation in shared databases [src/memos/configs/graph_db.py:47-70]().
*   **Neo4j Community**: Explicitly requires an external vector database configuration via `vec_config` because the Community edition lacks native vector indexes [src/memos/configs/graph_db.py:83-96]().
*   **PolarDB Integration**: `PolarDBGraphDB` utilizes the Apache AGE extension and supports advanced connection pool settings like `warm_up_on_startup_by_full` to reduce initial query latency [src/memos/configs/graph_db.py:167-173]().

For details, see [Backend Configuration](#7.3).

---

## Configuration Factories and Validation

MemOS uses Pydantic-based factories to ensure that configuration data is valid before components are initialized.

| Factory | Responsibility | Key File |
|---------|----------------|----------|
| `LLMConfigFactory` | Validates backend types and model parameters | [src/memos/configs/llm.py:154-185]() |
| `GraphDBConfigFactory` | Configures Neo4j, PolarDB, or PostgreSQL connections | [src/memos/configs/graph_db.py:9-210]() |
| `EmbedderConfigFactory` | Manages local vs. API-based embedding models | [examples/basic_modules/neo4j_example.py:25-37]() |

**Validation Example:**
The `LLMConfigFactory` uses a `backend_to_class` mapping to resolve the correct configuration model at runtime [src/memos/configs/llm.py:160-171](), ensuring required fields like `model_name_or_path` are present [src/memos/configs/llm.py:11]().

**Sources:** [src/memos/configs/llm.py:154-185](), [src/memos/configs/graph_db.py:1-210]()

---

## Usage in Component Initialization

Configuration is typically loaded from environment variables (often using `dotenv` [src/memos/api/config.py:26]()) and passed to factory methods. For example, the `GraphStoreFactory` takes a `GraphDBConfigFactory` to instantiate the appropriate database driver [src/memos/graph_dbs/factory.py:21-27]().

```python
# Initialization Pattern in examples
config = GraphDBConfigFactory(
    backend="neo4j",
    config={
        "uri": NEO4J_URI,
        "user": NEO4J_USER,
        "password": NEO4J_PASSWORD,
        "db_name": db_name,
        "use_multi_db": True,
    },
)
graph = GraphStoreFactory.from_config(config)
```

**Sources:** [examples/basic_modules/neo4j_example.py:64-78](), [src/memos/graph_dbs/factory.py:11-27](), [src/memos/llms/openai.py:33-51]()

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/open_source/open_source_api/core/add_memory.md](docs/en/open_source/open_source_api/core/add_memory.md)
- [docs/en/open_source/open_source_api/core/delete_memory.md](docs/en/open_source/open_source_api/core/delete_memory.md)
- [docs/en/open_source/open_source_api/core/get_memory.md](docs/en/open_source/open_source_api/core/get_memory.md)
- [docs/en/open_source/open_source_api/core/get_memory_by_id.md](docs/en/open_source/open_source_api/core/get_memory_by_id.md)
- [docs/en/open_source/open_source_api/core/search_memory.md](docs/en/open_source/open_source_api/core/search_memory.md)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/api/mcp_serve.py](src/memos/api/mcp_serve.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/mem_os/utils/default_config.py](src/memos/mem_os/utils/default_config.py)
- [tests/api/test_mcp_serve.py](tests/api/test_mcp_serve.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the configuration system in MemOS, which manages all runtime configuration including LLM settings, database connections, embedder configurations, and service parameters. For specific LLM and embedder configuration details, see [LLM and Embedder Configuration](#7.2). For backend database and storage configuration, see [Backend Configuration](#7.3).

## Overview

The MemOS configuration system provides a unified interface for managing runtime parameters through multiple sources: environment variables, dynamic configuration servers (Nacos), and local files. The system supports hot-reloading of configurations without service restarts and provides type-safe configuration access through factory patterns.

**Sources:** [src/memos/api/config.py:1-257]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFiles[".env Files<br/>dotenv"]
        EnvVars["Environment Variables"]
        NacosServer["Nacos Config Server<br/>Remote KV Store"]
        LocalYAML["Local YAML Files<br/>auth_config.yaml"]
    end
    
    subgraph "Configuration Loading Layer"
        DotenvLoader["load_dotenv()<br/>Line 26"]
        NacosManager["NacosConfigManager<br/>Lines 96-253"]
        UpdateEnv["_update_env_from_dict()<br/>Lines 31-59"]
    end
    
    subgraph "Configuration Access Layer"
        APIConfig["APIConfig<br/>Lines 260-976"]
        GetConfigJSON["get_config_json()<br/>Lines 61-71"]
        GetConfigValue["get_config_value()<br/>Lines 73-94"]
    end
    
    subgraph "Configuration Methods"
        OpenAIConfig["get_openai_config()<br/>Lines 264-275"]
        MemReaderConfig["get_memreader_config()<br/>Lines 323-339"]
        Neo4jConfig["get_neo4j_config()<br/>Lines 693-698"]
        PolarDBConfig["get_polardb_config()<br/>Lines 756-790"]
        SchedulerConfig["get_scheduler_config()<br/>Lines 829-854"]
        EmbedderConfig["get_embedder_config()<br/>Lines 530-566"]
    end
    
    subgraph "Component Factories"
        LLMFactory["LLMFactory"]
        GraphStoreFactory["GraphStoreFactory<br/>Lines 11-28"]
        EmbedderFactory["EmbedderFactory"]
        SchedulerFactory["SchedulerFactory"]
    end
    
    subgraph "Runtime Components"
        LLMInstances["LLM Instances"]
        GraphDBInstances["GraphDB Instances"]
        SchedulerInstance["Scheduler Instance"]
    end
    
    EnvFiles --> DotenvLoader
    DotenvLoader --> EnvVars
    NacosServer --> NacosManager
    NacosManager --> UpdateEnv
    UpdateEnv --> EnvVars
    
    EnvVars --> GetConfigJSON
    EnvVars --> GetConfigValue
    GetConfigJSON --> APIConfig
    GetConfigValue --> APIConfig
    
    APIConfig --> OpenAIConfig
    APIConfig --> MemReaderConfig
    APIConfig --> Neo4jConfig
    APIConfig --> PolarDBConfig
    APIConfig --> SchedulerConfig
    APIConfig --> EmbedderConfig
    
    OpenAIConfig --> LLMFactory
    Neo4jConfig --> GraphStoreFactory
    PolarDBConfig --> GraphStoreFactory
    EmbedderConfig --> EmbedderFactory
    SchedulerConfig --> SchedulerFactory
    
    LLMFactory --> LLMInstances
    GraphStoreFactory --> GraphDBInstances
    SchedulerFactory --> SchedulerInstance
```

**Configuration Flow from Sources to Runtime Components**

**Sources:** [src/memos/api/config.py:1-976](), [src/memos/graph_dbs/factory.py:11-27]()

## Configuration Sources

### Environment Variables

MemOS loads environment variables from `.env` files using `dotenv` at module import time. The `load_dotenv(override=True)` call ensures that `.env` file values take precedence over existing environment variables [src/memos/api/config.py:25-26]().

**Key Patterns:**
- **Simple values**: `MOS_CHAT_MODEL=gpt-4o-mini`
- **JSON objects**: `MONGODB_CONFIG={"base_uri": "mongodb://localhost:27017"}` [src/memos/api/config.py:73-94]()
- **Boolean flags**: `ENABLE_ACTIVATION_MEMORY=true`

### Nacos Dynamic Configuration

Nacos is an optional remote configuration management service that enables hot-reloading of configuration without service restarts. When enabled, MemOS polls Nacos at regular intervals and updates environment variables dynamically [src/memos/api/config.py:179-195]().

**Configuration Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `NACOS_SERVER_ADDR` | Nacos server address | - |
| `NACOS_DATA_ID` | Configuration identifier | - |
| `NACOS_GROUP` | Configuration group | `DEFAULT_GROUP` |
| `NACOS_NAMESPACE` | Tenant isolation namespace | `""` |
| `AK` | Access Key for authentication | - |
| `SK` | Secret Key for authentication | - |
| `NACOS_ENABLE_WATCH` | Enable polling thread | `false` |
| `NACOS_WATCH_INTERVAL` | Poll interval in seconds | `60` |

**Sources:** [src/memos/api/config.py:96-257]()

## NacosConfigManager

The `NacosConfigManager` class handles dynamic configuration synchronization with Nacos servers [src/memos/api/config.py:96-100]().

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant NCM as "NacosConfigManager"
    participant Nacos as "Nacos Server"
    participant Env as "os.environ"
    participant Thread as "Watch Thread"
    
    App->>NCM: init() [Line 198]
    NCM->>Nacos: GET /nacos/v1/cs/configs<br/>with AK/SK signature
    Nacos-->>NCM: properties content
    NCM->>NCM: parse_properties() [Line 146]
    NCM->>NCM: _update_env_from_dict() [Line 244]
    NCM->>Env: Update environment variables
    
    App->>NCM: start_watch_if_enabled() [Line 179]
    alt NACOS_ENABLE_WATCH=true
        NCM->>Thread: ContextThread(target=_loop)
        loop Every NACOS_WATCH_INTERVAL seconds
            Thread->>NCM: init()
            NCM->>Nacos: Poll for updates
            Nacos-->>NCM: Latest config
            NCM->>Env: Update changed values
        end
    end
```

**Nacos Configuration Synchronization Flow**

### Authentication Mechanism

Nacos uses HMAC-SHA1 signature-based authentication. The signature data combines namespace, group, and timestamp [src/memos/api/config.py:108-111](), [src/memos/api/config.py:213-221]().

### Properties Parsing

The `parse_properties()` method parses Java-style properties files with automatic type inference [src/memos/api/config.py:146-170]().

**Supported Types:**
- **Boolean**: `true`, `false` (case-insensitive) [src/memos/api/config.py:125-126]()
- **Integer**: Regex pattern `^[+-]?\d+$` [src/memos/api/config.py:129-133]()
- **Float**: Regex pattern `^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$` [src/memos/api/config.py:136-140]()

### Sensitive Value Masking

The `_update_env_from_dict()` function masks sensitive configuration values in logs based on key name patterns (PASSWORD, SECRET, AK, SK, TOKEN, KEY) [src/memos/api/config.py:31-59]().

## Memory and Tree Configuration

Configuration for the memory system, particularly the `TreeTextMemory`, is defined using Pydantic models to ensure validation.

### TreeTextMemoryConfig

The `TreeTextMemoryConfig` class defines the structural requirements for the hierarchical memory system [src/memos/configs/memory.py:143-203]().

| Field | Type | Description |
|-------|------|-------------|
| `extractor_llm` | `LLMConfigFactory` | Config for extracting memories from text |
| `dispatcher_llm` | `LLMConfigFactory` | Config for dispatching search queries |
| `embedder` | `EmbedderConfigFactory` | Embedding model configuration |
| `graph_db` | `GraphDBConfigFactory` | Neo4j or alternative graph backend |
| `search_strategy` | `dict` | Strategy settings like `bm25` or `cot` |

**Sources:** [src/memos/configs/memory.py:143-203]()

## APIConfig Class

The `APIConfig` class is the central configuration hub, providing static methods for retrieving typed configuration dictionaries for all system components [src/memos/api/config.py:260-976]().

### LLM and Reader Configuration

The memory reader has a specialized configuration hierarchy with separate LLMs for different tasks.

| Config Method | Environment Variable | Purpose |
|---------------|---------------------|---------|
| `get_memreader_config()` | `MEMRADER_MODEL` | Chat/doc extraction [src/memos/api/config.py:323-339]() |
| `get_memreader_general_llm_config()` | `MEMREADER_GENERAL_MODEL` | General tasks (hallucination filter, rewrite, merge) |

**Sources:** [src/memos/api/config.py:323-441]()

## Simplified Configuration Utilities

For quick setup and integration, MemOS provides helper functions to generate default configurations with minimal input.

### get_default_config and get_default_cube_config

These functions in `src/memos/mem_os/utils/default_config.py` generate Pydantic configuration objects using standard defaults for OpenAI and local storage [src/memos/mem_os/utils/default_config.py:18-187]().

```python
from memos.mem_os.utils.default_config import get_default_config, get_default_cube_config

# Generate MOS core config
mos_cfg = get_default_config(openai_api_key="sk-...", text_mem_type="tree_text")
```

### Environment Mapping for MCP

The `load_default_config` function in `src/memos/api/mcp_serve.py` maps a wide range of environment variables to internal configuration parameters [src/memos/api/mcp_serve.py:18-122]().

```mermaid
graph LR
    subgraph "Environment Variable Mapping"
        ENV_AK["OPENAI_API_KEY"] --> K_AK["openai_api_key"]
        ENV_URI["NEO4J_URI"] --> K_URI["neo4j_uri"]
        ENV_SCHED["ENABLE_MEM_SCHEDULER"] --> K_SCHED["enable_mem_scheduler"]
        ENV_MEM["MOS_TEXT_MEM_TYPE"] --> K_MEM["text_mem_type"]
    end
    
    subgraph "Config Generation"
        K_AK --> GET_DEF["get_default()"]
        K_URI --> GET_DEF
        K_SCHED --> GET_DEF
        K_MEM --> GET_DEF
    end
    
    subgraph "MOS Initialization"
        GET_DEF --> MOS_OBJ["MOS(config)"]
        GET_DEF --> CUBE_OBJ["register_mem_cube(cube)"]
    end
```

**Natural Language to Code Entity Space: Configuration Mapping**

**Sources:** [src/memos/api/mcp_serve.py:18-122](), [src/memos/mem_os/utils/default_config.py:18-128]()

## Database Specific Configuration

### Neo4j Multi-Tenancy Modes
Neo4j configuration supports two distinct tenant modes based on the `use_multi_db` flag [src/memos/configs/graph_db.py:53-60]():
1. **Dedicated Database Mode (`use_multi_db = True`)**: Each tenant uses a separate physical Neo4j database.
2. **Shared Database Mode (`use_multi_db = False`)**: Tenants share a single database, with isolation enforced at the node level via a `user_name` property [src/memos/configs/graph_db.py:62-69]().

### Neo4j Community Edition
The `Neo4jCommunityGraphDB` requires a separate vector database configuration (`vec_config`) because the Community Edition does not support native vector indexes [src/memos/configs/graph_db.py:83-95](). It enforces `use_multi_db = False` [src/memos/configs/graph_db.py:99-100]().

### PolarDB Configuration
The `PolarDBGraphDB` utilizes the Apache AGE extension [src/memos/graph_dbs/polardb.py:125-126](). Its configuration (`PolarDBGraphDBConfig`) includes parameters for connection pooling (`maxconn`, `connection_wait_timeout`) and startup optimization (`warm_up_on_startup_by_full`) [src/memos/configs/graph_db.py:150-180]().

**Sources:** [src/memos/configs/graph_db.py:17-187](), [src/memos/graph_dbs/neo4j.py:100-141](), [src/memos/graph_dbs/polardb.py:125-186]()

## Configuration Best Practices

### Type Safety
Always use type casting when reading environment variables. The `NacosConfigManager` implements `_parse_value` to handle this automatically for dynamic updates [src/memos/api/config.py:114-143]().

### Sensitive Data Handling
Never log raw sensitive configuration values. Use masking patterns as implemented in `_update_env_from_dict` [src/memos/api/config.py:34-36]().

### Backend Selection
Use environment variables to switch between backends. The `GraphStoreFactory` resolves backend strings (`neo4j`, `polardb`, `postgres`) to specific implementation classes [src/memos/graph_dbs/factory.py:14-27]().

---

# Page: LLM and Embedder Configuration

# LLM and Embedder Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/embedder.py](examples/basic_modules/embedder.py)
- [examples/basic_modules/llm.py](examples/basic_modules/llm.py)
- [src/memos/api/handlers/config_builders.py](src/memos/api/handlers/config_builders.py)
- [src/memos/configs/embedder.py](src/memos/configs/embedder.py)
- [src/memos/configs/llm.py](src/memos/configs/llm.py)
- [src/memos/embedders/ark.py](src/memos/embedders/ark.py)
- [src/memos/embedders/factory.py](src/memos/embedders/factory.py)
- [src/memos/embedders/ollama.py](src/memos/embedders/ollama.py)
- [src/memos/embedders/sentence_transformer.py](src/memos/embedders/sentence_transformer.py)
- [src/memos/embedders/universal_api.py](src/memos/embedders/universal_api.py)
- [src/memos/llms/base.py](src/memos/llms/base.py)
- [src/memos/llms/deepseek.py](src/memos/llms/deepseek.py)
- [src/memos/llms/factory.py](src/memos/llms/factory.py)
- [src/memos/llms/minimax.py](src/memos/llms/minimax.py)
- [src/memos/llms/ollama.py](src/memos/llms/ollama.py)
- [src/memos/llms/openai.py](src/memos/llms/openai.py)
- [src/memos/llms/qwen.py](src/memos/llms/qwen.py)
- [src/memos/llms/vllm.py](src/memos/llms/vllm.py)
- [src/memos/memos_tools/singleton.py](src/memos/memos_tools/singleton.py)
- [src/memos/parsers/factory.py](src/memos/parsers/factory.py)
- [tests/configs/test_embedder.py](tests/configs/test_embedder.py)
- [tests/configs/test_llm.py](tests/configs/test_llm.py)
- [tests/embedders/test_universal_api.py](tests/embedders/test_universal_api.py)
- [tests/llms/test_deepseek.py](tests/llms/test_deepseek.py)
- [tests/llms/test_enable_thinking.py](tests/llms/test_enable_thinking.py)
- [tests/llms/test_minimax.py](tests/llms/test_minimax.py)
- [tests/llms/test_openai.py](tests/llms/test_openai.py)
- [tests/llms/test_qwen.py](tests/llms/test_qwen.py)
- [tests/llms/test_vllm.py](tests/llms/test_vllm.py)

</details>



This document covers the configuration system for Language Models (LLMs) and embedding services in MemOS. It details the various backends supported, configuration patterns, fallback mechanisms, and how these components integrate with the memory management system.

For information about system-level configuration including API settings, see [7.1 System Configuration](). For backend storage configurations, see [7.3 Backend Configuration]().

## Configuration System Overview

MemOS uses a layered configuration system that supports multiple LLM and embedder backends through factory patterns and Pydantic-based validation. The configuration is centralized through `APIConfig` and instantiated via specialized factory classes like `LLMConfigFactory` and `EmbedderConfigFactory`.

### Configuration Architecture

The following diagram illustrates the flow from environment variables to concrete service instances.

**Natural Language Space to Code Entity Space: Configuration Flow**
```mermaid
graph TD
    subgraph "Environment & APIConfig"
        ENV["Environment Variables<br/>(MOS_*, OPENAI_*, etc.)"]
        APIConfig["APIConfig<br/>(memos.api.config)"]
    end
    
    subgraph "Configuration Factories"
        LLMFact["LLMConfigFactory<br/>(memos.configs.llm.py)"]
        EmbFact["EmbedderConfigFactory<br/>(memos.configs.embedder.py)"]
    end
    
    subgraph "Concrete Config Classes"
        OAI_C["OpenAILLMConfig"]
        VLLM_C["VLLMLLMConfig"]
        AZ_C["AzureLLMConfig"]
        UNI_E_C["UniversalAPIEmbedderConfig"]
        ARK_E_C["ArkEmbedderConfig"]
    end
    
    subgraph "Implementation Factories"
        LLM_Impl["LLMFactory<br/>(memos.llms.factory.py)"]
        Emb_Impl["EmbedderFactory<br/>(memos.embedders.factory.py)"]
    end

    ENV --> APIConfig
    APIConfig --> LLMFact
    APIConfig --> EmbFact
    
    LLMFact -- "validates backend" --> OAI_C
    LLMFact -- "validates backend" --> VLLM_C
    LLMFact -- "validates backend" --> AZ_C
    
    EmbFact -- "validates backend" --> UNI_E_C
    EmbFact -- "validates backend" --> ARK_E_C
    
    OAI_C --> LLM_Impl
    UNI_E_C --> Emb_Impl
```

**Sources:** [src/memos/configs/llm.py:154-185](), [src/memos/configs/embedder.py:80-105](), [src/memos/api/handlers/config_builders.py:73-85](), [src/memos/api/handlers/config_builders.py:118-125]()

## LLM Configuration

MemOS supports a wide array of LLM backends. Each backend is defined by a specific configuration class inheriting from `BaseLLMConfig` [src/memos/configs/llm.py:8-23]().

### Supported LLM Backends

The `LLMConfigFactory` maps backend strings to their respective configuration classes [src/memos/configs/llm.py:160-171]():

| Backend String | Configuration Class | Implementation Class |
|----------------|---------------------|----------------------|
| `openai` | `OpenAILLMConfig` | `OpenAILLM` |
| `vllm` | `VLLMLLMConfig` | `VLLMLLM` |
| `ollama` | `OllamaLLMConfig` | `OllamaLLM` |
| `azure` | `AzureLLMConfig` | `AzureLLM` |
| `qwen` | `QwenLLMConfig` | `QwenLLM` |
| `deepseek` | `DeepSeekLLMConfig` | `DeepSeekLLM` |
| `minimax` | `MinimaxLLMConfig` | `MinimaxLLM` |
| `openai_new` | `OpenAIResponsesLLMConfig` | `OpenAIResponsesLLM` |

### OpenAI and Compatible Backends
The `OpenAILLM` implementation is the primary driver for OpenAI, Qwen, and DeepSeek APIs [src/memos/llms/openai.py:30-51](). It includes several advanced features:
- **Backup Client**: If `backup_client` is enabled, the system will fallback to `backup_api_base` and `backup_api_key` upon primary request failure [src/memos/llms/openai.py:38-51](), [src/memos/llms/openai.py:109-126]().
- **Thinking Mode Control**: Supports the `enable_thinking` parameter, which is merged into the SDK's `extra_body` for models supporting reasoning (e.g., DeepSeek-R1) [src/memos/llms/openai.py:23-27](), [src/memos/llms/openai.py:73-76]().
- **Reasoning Extraction**: It detects `reasoning_content` in responses and wraps it in `<think>` tags [src/memos/llms/openai.py:63-70](). Streaming reasoning is also supported [src/memos/llms/openai.py:148-168]().

### vLLM Configuration
The `VLLMLLM` backend is designed for existing vLLM servers [src/memos/llms/vllm.py:20-41](). 
- **KV Cache Preloading**: The `build_vllm_kv_cache` method reduces latency by sending a prefill request to warm up the model's KV cache with user context [src/memos/llms/vllm.py:43-93]().
- **Reasoning Outputs**: It supports vLLM's specific `reasoning` field in the message delta during streaming, allowing for transparent thought-block rendering [src/memos/llms/vllm.py:130-141](), [src/memos/llms/vllm.py:183-187]().

### Qwen and DashScope Integration
`QwenLLM` extends the OpenAI compatibility layer but injects specific headers like `X-DashScope-Wait-Timeout` to handle DashScope's server-side queuing [src/memos/llms/qwen.py:15-30]().

**Sources:** [src/memos/llms/openai.py:23-168](), [src/memos/llms/vllm.py:20-187](), [src/memos/configs/llm.py:25-185](), [src/memos/llms/qwen.py:15-30]()

## Embedder Configuration

Embedding models are configured via `EmbedderConfigFactory` [src/memos/configs/embedder.py:80-105]().

### Embedder Backend Types

| Backend | Class | Description |
|---------|-------|-------------|
| `universal_api` | `UniversalAPIEmbedder` | Supports OpenAI and Azure Embedding APIs. |
| `ollama` | `OllamaEmbedder` | Local embeddings via Ollama. |
| `ark` | `ArkEmbedder` | ByteDance Ark (Volcengine) embeddings. |
| `sentence_transformer` | `SenTranEmbedder` | Local HuggingFace models via `sentence-transformers`. |

### Universal API Embedder
The `UniversalAPIEmbedder` handles standard API-based embeddings [src/memos/embedders/universal_api.py:30-58]().
- **Unicode Sanitization**: The `_sanitize_unicode` function cleans inputs to prevent `UnicodeEncodeError` by removing surrogates [src/memos/embedders/universal_api.py:15-27]().
- **Matryoshka Dimensions**: It attempts to use the `dimensions` parameter but includes a fallback mechanism if the provider rejects the specific dimension size [src/memos/embedders/universal_api.py:60-92](), [src/memos/embedders/universal_api.py:102-111]().
- **Backup Support**: Similar to the LLM layer, it supports a `backup_client` for high availability [src/memos/embedders/universal_api.py:49-58](), [src/memos/embedders/universal_api.py:127-146]().

### Embedder Factory and Caching
Instances are created via `EmbedderFactory.from_config` [src/memos/embedders/factory.py:24-36](). If `embedding_optimization_enabled` is true, backends like `ollama`, `ark`, and `universal_api` are wrapped in a `CachingEmbedder` to prevent redundant API calls [src/memos/embedders/factory.py:34-35]().

**Sources:** [src/memos/embedders/universal_api.py:15-146](), [src/memos/embedders/factory.py:13-36](), [src/memos/configs/embedder.py:50-78]()

## Reranker Configuration

The reranking layer is used to refine results from vector or graph search.

**Code Entity Space: Reranking and Configuration Flow**
```mermaid
graph LR
    subgraph "Configuration Layer"
        RerankFact["RerankerConfigFactory<br/>(memos.configs.reranker.py)"]
        API_Cfg["APIConfig.get_reranker_config()<br/>(memos.api.config.py)"]
    end
    
    subgraph "Implementation"
        BGE["HTTPBGEReranker<br/>(memos.reranker.http_bge.py)"]
        Clean["_TAG1 Regex Cleaning"]
    end
    
    API_Cfg --> RerankFact
    RerankFact --> BGE
    BGE --> Clean
```

The `HTTPBGEReranker` cleans input text by stripping leading metadata tags using the `_TAG1` regex before sending it to the external reranker API [src/memos/reranker/http_bge.py:27]().

**Sources:** [src/memos/api/handlers/config_builders.py:140-148](), [src/memos/reranker/http_bge.py:27-75]()

## Factory Usage Examples

MemOS uses configuration builders to assemble validated config objects from various sources.

### Building Chat LLM Config
The system supports multiple chat models defined in a JSON list via environment variables.
```python
# From src/memos/api/handlers/config_builders.py
def build_chat_llm_config(env_name: str = "CHAT_MODEL_LIST") -> list[dict[str, Any]]:
    configs = json.loads(os.getenv(env_name, "[]"))
    return [
        {
            "config_class": LLMConfigFactory.model_validate({
                "backend": cfg.get("backend", "openai"),
                "config": {k: v for k, v in cfg.items() if k not in ["backend", "support_models"]}
            }),
            "support_models": cfg.get("support_models", None),
        }
        for cfg in configs
    ]
```
[src/memos/api/handlers/config_builders.py:88-115]()

### Building Embedder Config
```python
# From src/memos/api/handlers/config_builders.py
def build_embedder_config() -> dict[str, Any]:
    return EmbedderConfigFactory.model_validate(APIConfig.get_embedder_config())
```
[src/memos/api/handlers/config_builders.py:118-125]()

**Sources:** [src/memos/api/handlers/config_builders.py:73-240](), [src/memos/configs/llm.py:154-185](), [src/memos/configs/embedder.py:80-105]()

---

# Page: Backend Configuration

# Backend Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This document provides a technical deep dive into the backend configuration of MemOS, focusing on the storage layer (graph databases and vector stores), reranking strategies, and internet retrieval integration. These components form the retrieval backbone of the Memory Operating System.

## Overview

The backend configuration system in MemOS is designed for modularity and multi-tenancy. It uses a factory pattern to instantiate specific database drivers and retrieval services based on configuration objects defined in `memos.configs`.

### Data Flow and Component Interaction

The diagram below illustrates how configuration flows from the factory layer to the operational backend entities.

**Backend Configuration Data Flow**

```mermaid
graph TD
    subgraph "Configuration Space"
        GDB_CFG["GraphDBConfigFactory<br/>src/memos/configs/graph_db.py"]
        VEC_CFG["VectorDBConfigFactory<br/>src/memos/configs/vec_db.py"]
        RER_CFG["RerankerConfigFactory<br/>src/memos/configs/reranker.py"]
        EMB_CFG["EmbedderConfigFactory<br/>src/memos/configs/embedder.py"]
    end

    subgraph "Factory Layer"
        G_FACT["GraphStoreFactory<br/>src/memos/graph_dbs/factory.py"]
        R_FACT["RerankerFactory<br/>src/memos/reranker/factory.py"]
        E_FACT["EmbedderFactory<br/>src/memos/embedders/factory.py"]
    end

    subgraph "Code Entity Space (Backends)"
        NEO4J["Neo4jGraphDB<br/>src/memos/graph_dbs/neo4j.py"]
        POLAR["PolarDBGraphDB<br/>src/memos/graph_dbs/polardb.py"]
        POSTGRES["PostgresGraphDB<br/>src/memos/graph_dbs/postgres.py"]
        BGE_R["HTTPBGERerankerStrategy<br/>src/memos/reranker/http_bge_strategy.py"]
        ARK_E["ArkEmbedder<br/>src/memos/embedders/ark.py"]
        OLL_E["OllamaEmbedder<br/>src/memos/embedders/ollama.py"]
    end

    GDB_CFG --> G_FACT
    VEC_CFG -.->|Required for Community| GDB_CFG
    RER_CFG --> R_FACT
    EMB_CFG --> E_FACT

    G_FACT --> NEO4J
    G_FACT --> POLAR
    G_FACT --> POSTGRES
    R_FACT --> BGE_R
    E_FACT --> ARK_E
    E_FACT --> OLL_E
```

**Sources:** [src/memos/graph_dbs/factory.py:11-27](), [src/memos/reranker/factory.py:23-72](), [src/memos/embedders/factory.py:13-35](), [src/memos/configs/graph_db.py:93-96]()

## Graph Database Configuration

MemOS supports multiple graph backends through the `BaseGraphDBConfig` abstraction [src/memos/configs/graph_db.py:9-15](). Key configuration parameters include connection URIs, credentials, and isolation modes.

### Supported Backends
The `GraphStoreFactory` supports the following backends: `neo4j`, `neo4j-community`, `polardb`, and `postgres` [src/memos/graph_dbs/factory.py:14-19]().

### Isolation Strategies
MemOS implements two primary data isolation strategies defined in `Neo4jGraphDBConfig` [src/memos/configs/graph_db.py:17-45]():

1.  **Physical Isolation (`use_multi_db=True`)**: Each tenant or user is assigned a dedicated database instance within the cluster (e.g., `db_name` matches `user_name`). This is common in Neo4j Enterprise and PolarDB implementations [src/memos/configs/graph_db.py:53-57](), [src/memos/graph_dbs/polardb.py:139-144]().
2.  **Logical Isolation (`use_multi_db=False`)**: Multiple users share a single database. Data is partitioned using a `user_name` property on nodes, and all queries are automatically filtered by this tag [src/memos/configs/graph_db.py:58-69](), [src/memos/graph_dbs/neo4j.py:120-127]().

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `uri` | `str \| list` | - | Connection endpoint(s) for the database [src/memos/configs/graph_db.py:12](). |
| `user` | `str` | - | Database authentication user [src/memos/configs/graph_db.py:13](). |
| `password` | `str` | - | Database authentication password [src/memos/configs/graph_db.py:14](). |
| `embedding_dimension` | `int` | `768` | Dimension for vector search within the graph [src/memos/configs/graph_db.py:71](). |
| `auto_create` | `bool` | `False` | Automatically create target DB if missing [src/memos/configs/graph_db.py:48](). |
| `maxconn` | `int` | `100` | Max connections for PolarDB pool [src/memos/configs/graph_db.py:150](). |
| `connection_wait_timeout`| `int` | `30` | Max seconds to wait for a connection slot [src/memos/configs/graph_db.py:154-159](). |
| `warm_up_on_startup_by_full` | `bool` | `True` | Reduces first-query latency for PolarDB [src/memos/configs/graph_db.py:167-173](). |

**Sources:** [src/memos/configs/graph_db.py:9-81](), [src/memos/configs/graph_db.py:106-188](), [src/memos/graph_dbs/factory.py:22-27](), [src/memos/graph_dbs/polardb.py:135-186]()

## Embedder Configuration

The embedding layer transforms text into vector representations. The `EmbedderFactory` handles various backends including local and API-based models.

### Supported Embedder Backends
*   **Ollama**: Local embedding via Ollama API [src/memos/configs/embedder.py:25-27]().
*   **Sentence Transformer**: Local execution using HuggingFace models [src/memos/configs/embedder.py:41-47]().
*   **Ark**: Volcengine Ark API, supporting both text and multi-modal (vision) embeddings [src/memos/configs/embedder.py:29-38](), [src/memos/embedders/ark.py:56-61]().
*   **Universal API**: Generic provider supporting OpenAI, Azure, and other OpenAI-compatible endpoints with backup client support [src/memos/configs/embedder.py:50-77]().

### Optimization and Caching
Embedders can be wrapped in a `CachingEmbedder` if the backend is listed in `cacheable_backends` and optimization is enabled, reducing redundant API calls [src/memos/embedders/factory.py:22-34]().

**Sources:** [src/memos/configs/embedder.py:8-105](), [src/memos/embedders/factory.py:13-35](), [src/memos/embedders/ark.py:10-37]()

## Reranker Setup

Rerankers refine results from initial searches. The `RerankerFactory` instantiates rerankers based on the `backend` specified in `RerankerConfigFactory` [src/memos/reranker/factory.py:23-30]().

### Reranker Types

*   **HTTP BGE (`http_bge`, `http_bge_strategy`)**: Connects to a remote HTTP endpoint (e.g., BGE-Reranker) for cross-encoder scoring [src/memos/reranker/factory.py:40-49](). It supports different response shapes (e.g., `results` or `data` keys) [src/memos/reranker/http_bge_strategy.py:69-72]().
*   **Cosine Local (`cosine_local`)**: Performs a local cosine similarity calculation between the query embedding and the metadata embeddings of retrieved items [src/memos/reranker/cosine_local.py:25-49](). It can apply `level_weights` to prioritize specific memory hierarchies like "fact" or "concept" [src/memos/reranker/cosine_local.py:59-92]().
*   **Noop (`noop`)**: A pass-through reranker returning top-k results with a default 0.0 score [src/memos/reranker/noop.py:14-19]().

### Contextual Concatenation Strategy
The `HTTPBGERerankerStrategy` allows for sophisticated document preparation via `RerankerStrategyFactory` [src/memos/reranker/http_bge_strategy.py:125-131](). The `concat_original_source` function merges memory items with their original dialogue `sources` (e.g., chat history) to provide the reranker with richer context [src/memos/reranker/concat.py:70-103]().

**Sources:** [src/memos/reranker/factory.py:26-72](), [src/memos/reranker/cosine_local.py:52-110](), [src/memos/reranker/http_bge_strategy.py:52-155](), [src/memos/reranker/concat.py:70-103]()

## Internet Retrieval

The `InternetRetriever` module allows MemOS to augment internal memory with real-time web information.

### Internet Retrieval Component Mapping

```mermaid
graph LR
    subgraph "Request Handling"
        IRF["InternetRetrieverFactory<br/>from_config()"]
    end

    subgraph "API Clients"
        G_API["GoogleCustomSearchAPI<br/>src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py"]
        T_API["InternetTavilyRetriever<br/>src/memos/memories/textual/tree_text_memory/retrieve/tavilysearch.py"]
        X_API["XinyuSearchRetriever<br/>src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py"]
        B_API["BochaAISearchRetriever<br/>src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py"]
    end

    subgraph "Standardization"
        IGR["InternetGoogleRetriever<br/>retrieve_from_internet()"]
        TM_ITEM["TextualMemoryItem<br/>src/memos/memories/textual/item.py"]
    end

    IRF --> G_API
    IRF --> T_API
    IRF --> X_API
    IRF --> B_API
    G_API --> IGR
    IGR --> TM_ITEM
```

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-96](), [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:107-135](), [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-163](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-137]()

### Configuration Backends
The `InternetRetrieverConfigFactory` supports multiple search providers: `google`, `bing`, `xinyu`, `bocha`, and `tavily` [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:33-54](). Each provider requires specific credentials (API keys) and endpoint configurations.

### Implementation Details
*   **Google Custom Search**: Implemented via `GoogleCustomSearchAPI`, which handles request logic and pagination [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:17-105]().
*   **BochaAI Search**: Uses `BochaAISearchAPI` to perform web or AI-based searches, converting nested JSON responses into memory items [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:27-130]().
*   **Xinyu Search**: Utilizes `XinyuSearchAPI` with specific search types like `online_search` and supports concurrent result processing via `ContextThreadPoolExecutor` [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:25-111](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:158-168]().
*   **Standardization**: All retrievers convert raw search results into the internal `TextualMemoryItem` format, including metadata like `source="web"` and `type="OuterMemory"`, ensuring compatibility with the rest of the memory pipeline [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:133-193](), [src/memos/api/handlers/chat_handler.py:148-153]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:17-193](), [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-96](), [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:27-163](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:25-174]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/memories/textual/preference.py](src/memos/memories/textual/preference.py)
- [src/memos/memories/textual/simple_preference.py](src/memos/memories/textual/simple_preference.py)
- [src/memos/vec_dbs/milvus.py](src/memos/vec_dbs/milvus.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the storage layer in MemOS, which provides persistence for textual memories, graph relationships, and vector embeddings. Storage backends implement a unified interface (`BaseGraphDB`) with multiple production-ready implementations including Neo4j, PolarDB, and PostgreSQL.

For information about higher-level memory operations and retrieval, see [Tree Text Memory](#6.5). For configuration details, see [Configuration System](#7).

---

## Backend Architecture Overview

MemOS abstracts storage behind the `BaseGraphDB` interface, allowing runtime selection of different database backends through configuration. All backends support graph operations (nodes/edges), vector similarity search, metadata filtering, and multi-tenancy.

**Storage Backend Selection Architecture**

```mermaid
graph TB
    subgraph "Memory Layer (Code Space)"
        TreeTextMemory["BaseTextMemory<br/>(textual/base.py)"]
        PreferenceMemory["PreferenceTextMemory<br/>(textual/preference.py)"]
    end
    
    subgraph "Factory Pattern"
        GraphStoreFactory["GraphStoreFactory<br/>(graph_dbs/factory.py)"]
        VecDBFactory["VecDBFactory<br/>(vec_dbs/factory.py)"]
    end
    
    subgraph "BaseGraphDB Interface<br/>(graph_dbs/base.py)"
        AddNode["add_node()<br/>add_nodes_batch()"]
        SearchEmbed["search_by_embedding()"]
        GetNode["get_node()<br/>get_nodes()"]
        AddEdge["add_edge()<br/>edge_exists()"]
    end
    
    subgraph "Backend Implementations"
        Neo4jEnterprise["Neo4jGraphDB<br/>(neo4j.py)<br/>Native vector index"]
        Neo4jCommunity["Neo4jCommunityGraphDB<br/>(neo4j_community.py)<br/>External VecDB"]
        PolarDB["PolarDBGraphDB<br/>(polardb.py)<br/>PostgreSQL + Apache AGE"]
        Postgres["PostgresGraphDB<br/>(postgres.py)<br/>Standard PG + pgvector"]
    end
    
    subgraph "External Vector Stores"
        Milvus["MilvusVecDB<br/>(vec_dbs/milvus.py)"]
        Qdrant["QdrantVecDB<br/>(vec_dbs/qdrant.py)"]
    end
    
    PreferenceMemory --> VecDBFactory
    VecDBFactory --> Milvus
    VecDBFactory --> Qdrant
    
    AddNode --> Neo4jEnterprise
    AddNode --> Neo4jCommunity
    AddNode --> PolarDB
    AddNode --> Postgres
    
    Neo4jCommunity --> Milvus
    Neo4jCommunity --> Qdrant
```

**Sources:** [src/memos/graph_dbs/base.py:11-210](), [src/memos/graph_dbs/factory.py:11-27](), [src/memos/graph_dbs/neo4j.py:99-114](), [src/memos/graph_dbs/polardb.py:125-134](), [src/memos/vec_dbs/factory.py:15-23]()

---

## BaseGraphDB Interface

The `BaseGraphDB` abstract class defines the contract all storage backends must implement. It provides methods for node management, edge operations, search/retrieval, and graph utilities. For details, see [Graph Database Architecture](#8.1).

**Core Interface Methods**

| Category | Methods | Purpose |
|----------|---------|---------|
| Node Management | `add_node()`, `add_nodes_batch()`, `update_node()`, `delete_node()` | Create, modify, and remove memory nodes [src/memos/graph_dbs/base.py:34-61]() |
| Node Retrieval | `get_node()`, `get_nodes()` | Fetch individual or bulk nodes [src/memos/graph_dbs/base.py:96-119]() |
| Edge Management | `add_edge()`, `delete_edge()`, `edge_exists()` | Manage relationships between memories [src/memos/graph_dbs/base.py:63-94]() |
| Graph Traversal | `get_neighbors()`, `get_path()`, `get_subgraph()` | Navigate memory graph structure [src/memos/graph_dbs/base.py:121-167]() |
| Search Operations | `search_by_embedding()`, `get_by_metadata()` | Vector similarity and metadata queries [src/memos/graph_dbs/base.py:169-204]() |

**Sources:** [src/memos/graph_dbs/base.py:34-210]()

---

## Multi-Tenancy and Isolation

All storage backends support two multi-tenancy isolation strategies, controlled by the `use_multi_db` configuration parameter in `BaseGraphDBConfig` subclasses.

### Multi-DB Mode (Physical Isolation)
Each tenant receives a dedicated database instance. This is typically used for strong isolation where `db_name` corresponds to a specific tenant or cube. In this mode, `user_name` is optional [src/memos/graph_dbs/neo4j.py:113-118](), [src/memos/configs/graph_db.py:25-40]().

### Shared-DB Mode (Logical Isolation)
All tenants share a single database with `user_name` metadata filtering. In this mode, `user_name` is required to isolate each tenant's data at the node level, and queries automatically enforce this in `WHERE` conditions [src/memos/graph_dbs/polardb.py:146-152](), [src/memos/configs/graph_db.py:41-45]().

**Sources:** [src/memos/graph_dbs/neo4j.py:113-127](), [src/memos/graph_dbs/polardb.py:138-152](), [src/memos/configs/graph_db.py:17-81]()

---

## Neo4j Backend

MemOS provides two Neo4j implementations. For details, see [Neo4j Backend](#8.2).

- **`Neo4jGraphDB`**: Designed for Enterprise Edition, utilizing native vector indexes (e.g., `vector.similarity.cosine()`) and multi-database features [src/memos/graph_dbs/neo4j.py:99-103]().
- **`Neo4jCommunityGraphDB`**: Designed for Community Edition. It avoids enterprise-only features by delegating vector operations to an external vector database (like Milvus or Qdrant) while keeping the graph structure in Neo4j [src/memos/graph_dbs/neo4j_community.py:22-37]().

**Sources:** [src/memos/graph_dbs/neo4j.py:99-141](), [src/memos/graph_dbs/neo4j_community.py:22-39]()

---

## PolarDB and PostgreSQL Backends

The SQL-based backends provide graph storage using extensions or standard relational schemas. For details, see [PolarDB and PostgreSQL Backends](#8.3).

- **PolarDB**: Uses the **Apache AGE** extension for graph operations and supports native vector types for similarity search [src/memos/graph_dbs/polardb.py:125-128](). It includes advanced connection pooling via `psycopg2.pool.ThreadedConnectionPool` [src/memos/graph_dbs/polardb.py:193]().
- **PostgreSQL**: A standard implementation using `pgvector` for vector operations and relational tables for nodes and edges [src/memos/configs/graph_db.py:190-200]().

**Sources:** [src/memos/graph_dbs/polardb.py:125-186](), [src/memos/configs/graph_db.py:190-205]()

---

## Vector Search Implementation

MemOS supports multiple vector search strategies depending on the backend. For details, see [Vector Search Implementation](#8.4).

**Vector Search Flow (Code Entities)**

```mermaid
graph LR
    Query["Query String"] --> Embedder["EmbedderFactory<br/>(embedders/factory.py)"]
    Embedder --> Vector["[float, float, ...]"]
    
    subgraph "Retrieval Strategies"
        Vector --> Native["search_by_embedding()<br/>(neo4j.py / polardb.py)"]
        Vector --> External["VecDBFactory.add()<br/>(vec_dbs/factory.py)"]
        Vector --> Hybrid["_hybrid_search()<br/>(vec_dbs/milvus.py)"]
    end
    
    Native --> DB1[("Neo4j / PolarDB")]
    External --> DB2[("Milvus / Qdrant")]
    Hybrid --> DB3[("Milvus (Dense + BM25)")]
```

- **Native Search**: `Neo4jGraphDB` and `PolarDBGraphDB` use built-in vector indexes and similarity functions [src/memos/graph_dbs/neo4j.py:142-156]().
- **External Search**: `Neo4jCommunityGraphDB` delegates to `BaseVecDB` implementations via `VecDBFactory` [src/memos/graph_dbs/neo4j_community.py:37]().
- **Hybrid Search**: `MilvusVecDB` supports both dense (FLOAT_VECTOR) and sparse (BM25) search for improved retrieval performance, combining them via `RRFRanker` or `WeightedRanker` [src/memos/vec_dbs/milvus.py:58-65](), [src/memos/vec_dbs/milvus.py:166-210]().

**Sources:** [src/memos/vec_dbs/milvus.py:35-81](), [src/memos/graph_dbs/neo4j_community.py:33-37](), [src/memos/vec_dbs/milvus.py:166-210]()

---

## Query Patterns and Optimization

Efficient retrieval is achieved through optimized query patterns and lifecycle management. For details, see [Query Patterns and Optimization](#8.5).

- **Batch Operations**: `add_nodes_batch` in both Neo4j and PolarDB implementations significantly reduces overhead when ingesting large memory sets [src/memos/graph_dbs/neo4j_community.py:119-200]().
- **Metadata Normalization**: Backends include utility functions like `_prepare_node_metadata` and `_sanitize_neo4j_metadata` to ensure data consistency [src/memos/graph_dbs/neo4j.py:23-47](), [src/memos/graph_dbs/neo4j.py:94-97]().
- **Warm-up and Health Checks**: `PolarDBGraphDBConfig` allows for `warm_up_on_startup_by_full` to reduce first-query latency by pre-planning SQL execution [src/memos/configs/graph_db.py:167-180]().

**Sources:** [src/memos/graph_dbs/polardb.py:165-186](), [src/memos/graph_dbs/neo4j_community.py:119-200](), [src/memos/graph_dbs/neo4j.py:23-47](), [src/memos/configs/graph_db.py:167-180]()

---

# Page: Graph Database Architecture

# Graph Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



## Purpose and Scope

This document describes the graph database architecture in MemOS, which provides the foundational abstraction layer for persistent storage of textual memories. The `BaseGraphDB` interface enables MemOS to support multiple graph database backends (Neo4j, PolarDB, PostgreSQL) through a unified API, allowing flexible deployment configurations without changing application code. [src/memos/graph_dbs/base.py:11-14]()

This page focuses on:
- The `BaseGraphDB` abstract interface and its operations. [src/memos/graph_dbs/base.py:11-210]()
- Multi-backend architecture and factory pattern via `GraphStoreFactory`. [src/memos/graph_dbs/factory.py:11-27]()
- Backend-specific implementation details for Neo4j, PolarDB, and PostgreSQL. [src/memos/graph_dbs/neo4j.py:99-103](), [src/memos/graph_dbs/polardb.py:125-126](), [src/memos/graph_dbs/postgres.py:8]()
- Multi-tenancy strategies across different storage engines. [src/memos/configs/graph_db.py:17-190]()

**Sources:** [src/memos/graph_dbs/base.py:11-210](), [src/memos/graph_dbs/factory.py:11-27]()

---

## Architecture Overview

### Role in MemOS

The graph database layer sits at the core of the MemOS storage subsystem. It provides persistent storage for memory items and enables rich semantic relationships (edges) between memory nodes.

**Memory Storage and Backend Abstraction**
```mermaid
graph TB
    subgraph "Memory Management Space"
        MemItem["TextualMemoryItem<br/>(item.py)"]
        TreeTextMem["TreeTextMemory<br/>(tree.py)"]
    end
    
    subgraph "Code Entity Space: Abstraction"
        BaseGraphDB["BaseGraphDB<br/>(base.py)"]
        Factory["GraphStoreFactory<br/>(factory.py)"]
    end
    
    subgraph "Code Entity Space: Backends"
        Neo4jEnt["Neo4jGraphDB<br/>(neo4j.py)"]
        Neo4jCom["Neo4jCommunityGraphDB<br/>(neo4j_community.py)"]
        PolarDB["PolarDBGraphDB<br/>(polardb.py)"]
        Postgres["PostgresGraphDB<br/>(postgres.py)"]
    end
    
    subgraph "Physical Storage"
        Neo4jDB[("Neo4j Database")]
        PolarDBInstance[("PolarDB / PostgreSQL")]
        Qdrant[("Qdrant VecDB")]
    end
    
    TreeTextMem -->|uses| Factory
    Factory -->|instantiates| BaseGraphDB
    
    BaseGraphDB <|-- Neo4jEnt
    BaseGraphDB <|-- Neo4jCom
    BaseGraphDB <|-- PolarDB
    BaseGraphDB <|-- Postgres
    
    Neo4jEnt --> Neo4jDB
    Neo4jCom --> Neo4jDB
    Neo4jCom --> Qdrant
    PolarDB --> PolarDBInstance
```
**Sources:** [src/memos/graph_dbs/factory.py:11-27](), [src/memos/graph_dbs/base.py:11-210](), [src/memos/graph_dbs/neo4j_community.py:22-37]()

### BaseGraphDB Interface

The `BaseGraphDB` abstract class defines the contract that all graph database implementations must fulfill. [src/memos/graph_dbs/base.py:11-14]() It provides abstract methods organized into functional categories:

- **Node Management:** `add_node`, `update_node`, `delete_node`, `get_node`. [src/memos/graph_dbs/base.py:34-106]()
- **Edge Management:** `add_edge`, `delete_edge`, `edge_exists`. [src/memos/graph_dbs/base.py:63-94]()
- **Graph Traversal:** `get_neighbors`, `get_path`, `get_subgraph`, `get_context_chain`. [src/memos/graph_dbs/base.py:121-167]()
- **Search Operations:** `search_by_embedding`, `get_by_metadata`. [src/memos/graph_dbs/base.py:169-210]()

**Sources:** [src/memos/graph_dbs/base.py:11-210]()

---

## Factory Pattern and Backend Instantiation

### GraphStoreFactory

The `GraphStoreFactory` class maps backend strings to implementation classes and instantiates them using a configuration factory. [src/memos/graph_dbs/factory.py:14-27]()

**Backend Mapping:**
| Key | Class | File |
|---|---|---|
| `neo4j` | `Neo4jGraphDB` | [src/memos/graph_dbs/neo4j.py:99]() |
| `neo4j-community` | `Neo4jCommunityGraphDB` | [src/memos/graph_dbs/neo4j_community.py:22]() |
| `polardb` | `PolarDBGraphDB` | [src/memos/graph_dbs/polardb.py:125]() |
| `postgres` | `PostgresGraphDB` | [src/memos/graph_dbs/postgres.py:8]() |

**Sources:** [src/memos/graph_dbs/factory.py:14-27]()

---

## PolarDB Backend

### Overview

`PolarDBGraphDB` utilizes the Apache AGE extension to provide graph capabilities on top of PolarDB (PostgreSQL). [src/memos/graph_dbs/polardb.py:125-126]() It manages connections via a `psycopg2.pool.ThreadedConnectionPool`. [src/memos/graph_dbs/polardb.py:153-193]()

**Key Implementation Details:**
- **Connection Management:** Uses a `threading.BoundedSemaphore` to limit concurrent connections based on `maxconn`. [src/memos/graph_dbs/polardb.py:194-204]()
- **Multi-Tenancy:** Supports `use_multi_db` (physical isolation) and shared database mode (logical isolation via `user_name` metadata). [src/memos/graph_dbs/polardb.py:138-152]()
- **Vector Search:** Supports lightweight vector search directly within the database if `supports_lightweight_vector_search` is enabled. [src/memos/graph_dbs/polardb.py:128]()

**Sources:** [src/memos/graph_dbs/polardb.py:125-204](), [src/memos/graph_dbs/polardb.py:138-152]()

---

## Neo4j Backend and Community Edition

### Neo4jGraphDB (Enterprise/Standard)

The base `Neo4jGraphDB` assumes native vector search capabilities (Neo4j >= 5.18). [src/memos/graph_dbs/neo4j.py:99-103]() It uses the official Neo4j Python driver and supports `use_multi_db` for physical tenant isolation. [src/memos/graph_dbs/neo4j.py:113-119]()

### Neo4jCommunityGraphDB

The `Neo4jCommunityGraphDB` class extends the standard implementation to support the Community Edition, which lacks native vector indexes and multi-database features. [src/memos/graph_dbs/neo4j_community.py:22-31]()

**Dual-Storage Strategy:**
- **Graph Data:** Stored in Neo4j (Nodes/Edges). [src/memos/graph_dbs/neo4j_community.py:102-117]()
- **Vector Data:** Delegated to an external `VecDB` (e.g., Qdrant) via `VecDBFactory`. [src/memos/graph_dbs/neo4j_community.py:37]()

**Vector Synchronization Flow**
```mermaid
sequenceDiagram
    participant App as "MemoryOperation"
    participant GraphDB as "Neo4jCommunityGraphDB"
    participant Neo4j as "Neo4j Instance"
    participant VecDB as "Qdrant Instance"
    
    App->>GraphDB: "add_node(id, memory, metadata)"
    GraphDB->>GraphDB: "_prepare_node_metadata()"
    
    Note over GraphDB, VecDB: "Step 1: External Vector Storage"
    GraphDB->>VecDB: "add([VecDBItem])"
    VecDB-->>GraphDB: "success/fail"
    
    Note over GraphDB, Neo4j: "Step 2: Graph Metadata Storage"
    GraphDB->>Neo4j: "MERGE (n:Memory {id: $id}) SET n += metadata"
    Neo4j-->>GraphDB: "success"
    
    GraphDB-->>App: "return"
```
**Sources:** [src/memos/graph_dbs/neo4j_community.py:22-117](), [src/memos/graph_dbs/neo4j.py:114-127]()

---

## Data Models and Multi-Tenancy

### Configuration Models

Backends are configured using Pydantic models that enforce multi-tenancy constraints. [src/memos/configs/graph_db.py:9-190]()

| Config Class | Key Constraint |
|---|---|
| `Neo4jGraphDBConfig` | If `use_multi_db=False`, `user_name` must be provided for logical isolation. [src/memos/configs/graph_db.py:76-79]() |
| `Neo4jCommunityGraphDBConfig` | `use_multi_db` must be `False`. [src/memos/configs/graph_db.py:99-100]() |
| `PolarDBGraphDBConfig` | Supports connection pool tuning (`maxconn`, `connection_wait_timeout`). [src/memos/configs/graph_db.py:150-159]() |

### Multi-Tenancy Logic

The architecture supports two primary isolation modes: [src/memos/graph_dbs/neo4j.py:113-127]()

1.  **Physical Isolation (`use_multi_db = True`):** Each tenant or logical scope uses a separate database instance (e.g., separate Neo4j databases). [src/memos/graph_dbs/neo4j.py:115-119]()
2.  **Logical Isolation (`use_multi_db = False`):** All tenants share a single database. Data is isolated at the node level by injecting a `user_name` property into every query and node metadata. [src/memos/graph_dbs/neo4j.py:121-126]()

**Sources:** [src/memos/configs/graph_db.py:9-190](), [src/memos/graph_dbs/neo4j.py:113-127](), [src/memos/graph_dbs/polardb.py:138-152]()

---

## Common Graph Operations

### Batch Operations

For efficiency, implementations provide `add_nodes_batch` to reduce network round-trips. `Neo4jCommunityGraphDB` handles batching by simultaneously updating the external vector store and the graph database. [src/memos/graph_dbs/neo4j_community.py:119-200]()

### Memory Cleanup and Counting

The system provides utility methods for managing memory volume and life cycles:
- **Eviction:** `remove_oldest_memory` facilitates FIFO eviction based on the `updated_at` timestamp. [tests/graph_dbs/graph_dbs.py:95-101]()
- **Counting:** `get_memory_count` retrieves the number of nodes for a specific `memory_type` and `user_name`. [src/memos/graph_dbs/neo4j.py:158-175]()

```cypher
-- Typical Cypher cleanup pattern (Neo4j)
MATCH (n:Memory)
WHERE n.memory_type = $memory_type
WITH n ORDER BY n.updated_at DESC
SKIP $keep_latest
DETACH DELETE n
```
**Sources:** [src/memos/graph_dbs/neo4j.py:158-175](), [tests/graph_dbs/graph_dbs.py:95-101](), [src/memos/graph_dbs/neo4j_community.py:119-200]()

---

# Page: Neo4j Backend

# Neo4j Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the Neo4j graph database backend implementations for MemOS. Neo4j serves as a primary storage backend for memory nodes and their relationships, supporting both Enterprise (native vector) and Community (external vector) implementations.

---

## Implementation Overview

MemOS provides two Neo4j backend implementations to support different deployment scenarios. The system uses a factory pattern via `GraphStoreFactory` to instantiate the appropriate backend based on configuration.

| Implementation | File | Vector Search | Multi-Database | Use Case |
|----------------|------|---------------|----------------|----------|
| `Neo4jGraphDB` | [src/memos/graph_dbs/neo4j.py:99-103]() | Native vector index | Yes | Enterprise deployments with Neo4j Enterprise Edition |
| `Neo4jCommunityGraphDB` | [src/memos/graph_dbs/neo4j_community.py:22-31]() | External VecDB | No | Community deployments with external vector database (e.g., Qdrant) |

**Neo4j Backend Class Hierarchy**

```mermaid
graph TB
    subgraph "Base Interface"
        BaseGraphDB["BaseGraphDB<br/>src/memos/graph_dbs/base.py"]
    end
    
    subgraph "Enterprise Implementation"
        Neo4jGraphDB["Neo4jGraphDB<br/>src/memos/graph_dbs/neo4j.py"]
    end
    
    subgraph "Community Implementation"
        Neo4jCommunity["Neo4jCommunityGraphDB<br/>src/memos/graph_dbs/neo4j_community.py"]
    end
    
    subgraph "Factory Layer"
        GraphStoreFactory["GraphStoreFactory<br/>src/memos/graph_dbs/factory.py"]
    end
    
    BaseGraphDB --> GraphStoreFactory
    BaseGraphDB --> Neo4jGraphDB
    Neo4jGraphDB --> Neo4jCommunity
    GraphStoreFactory -- "backend='neo4j'" --> Neo4jGraphDB
    GraphStoreFactory -- "backend='neo4j-community'" --> Neo4jCommunity
```

Sources: [src/memos/graph_dbs/neo4j.py:99-103](), [src/memos/graph_dbs/neo4j_community.py:22-31](), [src/memos/graph_dbs/base.py:11-14](), [src/memos/graph_dbs/factory.py:11-27]()

---

## Neo4jGraphDB (Enterprise Edition)

The `Neo4jGraphDB` class provides full-featured graph database capabilities using Neo4j Enterprise Edition features like native vector indexes and multiple databases. It requires Neo4j >= 5.18 for specific vector similarity pre-filtering support [src/memos/graph_dbs/neo4j.py:102-103]().

### Initialization and Multi-Tenancy

The Enterprise implementation supports two distinct multi-tenancy patterns controlled by `Neo4jGraphDBConfig` flags [src/memos/configs/graph_db.py:17-81]():

1.  **Dedicated Database Mode (`use_multi_db = True`)**: Each tenant uses a separate Neo4j database instance. `db_name` refers to the specific tenant database [src/memos/graph_dbs/neo4j.py:114-118]().
2.  **Shared Database Mode (`use_multi_db = False`)**: All tenants share a single Neo4j database. `user_name` is required to isolate data at the node level. All queries enforce `user_name` in `WHERE` conditions [src/memos/graph_dbs/neo4j.py:120-126]().

### Vector Index Management

The `create_index` method handles the setup of both vector and property indexes [src/memos/graph_dbs/neo4j.py:142-156]().
- **Vector Index**: Created on the `Memory` label and `embedding` property [src/memos/graph_dbs/neo4j.py:153-154]().
- **Basic Indexes**: Created for properties like `created_at` and `updated_at` to optimize temporal queries [src/memos/graph_dbs/neo4j.py:156-156]().

Sources: [src/memos/graph_dbs/neo4j.py:110-141](), [src/memos/graph_dbs/neo4j.py:142-157](), [src/memos/configs/graph_db.py:17-81]()

---

## Neo4jCommunityGraphDB (Community Edition)

The Community implementation provides Neo4j compatibility for deployments without Enterprise features by using an external vector database (initialized via `VecDBFactory`) for embedding storage and search [src/memos/graph_dbs/neo4j_community.py:22-37]().

### Dual Storage Strategy

Community edition performs synchronized writes to both Neo4j (for graph structure) and an external vector database (for embeddings) [src/memos/graph_dbs/neo4j_community.py:82-108]().

**Node Insertion Data Flow**

```mermaid
sequenceDiagram
    participant App as "GraphStore Client"
    participant Community as "Neo4jCommunityGraphDB"
    participant VecDB as "VecDB (via VecDBFactory)"
    participant Neo4j as "Neo4j Community Instance"
    
    App->>Community: add_node(id, memory, metadata)
    Note over Community: Extract 'embedding' from metadata
    
    alt Has Embedding
        Community->>VecDB: add([VecDBItem(id, vector, payload)])
        Note over Community: set vector_sync = "success"
    else No Embedding
        Note over Community: set vector_sync = "skipped"
    end
    
    Community->>Neo4j: MERGE (n:Memory {id: $id}) SET n += metadata
    Neo4j-->>Community: Transaction Complete
    Community-->>App: Return
```

Sources: [src/memos/graph_dbs/neo4j_community.py:82-117](), [src/memos/graph_dbs/neo4j_community.py:37-37](), [src/memos/vec_dbs/factory.py:1-20]()

### Constraints
The Community implementation enforces specific configuration constraints via `Neo4jCommunityGraphDBConfig` [src/memos/configs/graph_db.py:83-104]():
- `auto_create` must be `False` [src/memos/graph_dbs/neo4j_community.py:34-34]().
- `use_multi_db` must be `False` [src/memos/graph_dbs/neo4j_community.py:35-35]().
- A `vec_config` must be provided to initialize the external vector database [src/memos/graph_dbs/neo4j_community.py:37-37]().

---

## Data Normalization and Sanitization

Both implementations utilize internal helper functions to prepare data for Neo4j's property system, which only supports primitive types and flat structures.

| Function | Purpose | Logic |
|----------|---------|-------|
| `_prepare_node_metadata` | Normalizes metadata | Fills `created_at`/`updated_at` and converts embedding to `list[float]` [src/memos/graph_dbs/neo4j.py:23-45](). |
| `_flatten_info_fields` | Flattens nested data | Moves keys from an `info` dictionary to the top-level metadata [src/memos/graph_dbs/neo4j.py:48-72](). |
| `_sanitize_neo4j_value` | Type conversion | Converts dictionaries and complex lists to JSON strings for Neo4j compatibility [src/memos/graph_dbs/neo4j.py:75-91](). |

Sources: [src/memos/graph_dbs/neo4j.py:23-91](), [src/memos/graph_dbs/neo4j_community.py:10-13]()

---

## Search and Retrieval

### Vector Search Strategies

The search behavior differs significantly between the two implementations:

1.  **Enterprise Native Search**:
    - If filters (scope, status, user) are present, it uses `MATCH` + `WHERE` followed by `vector.similarity.cosine()` to perform pre-filtering [src/memos/graph_dbs/neo4j.py:102-103]().
    - If no filters are present, it uses the ANN index `db.index.vector.queryNodes` for maximum performance [src/memos/graph_dbs/neo4j.py:153-154]().

2.  **Community Hybrid Search**:
    - First, it queries the external `vec_db` for candidate IDs [src/memos/graph_dbs/neo4j_community.py:37-37]().
    - Then, it validates these IDs against Neo4j to ensure they match graph-level constraints (like `user_name` isolation).

### Path and Subgraph Retrieval

Both backends implement graph traversal methods defined in `BaseGraphDB`:
- `get_neighbors`: Retrieves connected node IDs in a specific direction [src/memos/graph_dbs/base.py:121-132]().
- `get_path`: Finds the sequence of nodes between two IDs within a `max_depth` [src/memos/graph_dbs/base.py:135-145]().
- `get_context_chain`: Follows a specific relationship type (e.g., `FOLLOWS`) to retrieve ordered context [src/memos/graph_dbs/base.py:158-166]().

Sources: [src/memos/graph_dbs/neo4j.py:102-103](), [src/memos/graph_dbs/base.py:121-166](), [tests/graph_dbs/graph_dbs.py:52-71]()

---

## Technical Citations Summary

- **Core Logic**: [src/memos/graph_dbs/neo4j.py:1-200](), [src/memos/graph_dbs/neo4j_community.py:1-120]()
- **Base Interface**: [src/memos/graph_dbs/base.py:11-200]()
- **Configuration Models**: [src/memos/configs/graph_db.py:17-104]()
- **Testing and Validation**: [tests/graph_dbs/graph_dbs.py:35-130](), [examples/basic_modules/neo4j_example.py:62-110]()

---

# Page: PolarDB and PostgreSQL Backends

# PolarDB and PostgreSQL Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the PolarDB and PostgreSQL-based graph database backends for MemOS. These backends provide production-grade graph storage using PostgreSQL and its extensions: Apache AGE for graph capabilities and pgvector for vector search. The PolarDB backend is specifically optimized for Alibaba Cloud's PolarDB service but works with standard PostgreSQL as well.

For information about the general graph database architecture, see `BaseGraphDB` in [src/memos/graph_dbs/base.py:11-14](). For the Neo4j-based alternative, see [src/memos/graph_dbs/neo4j.py:99-103]().

---

## Architecture Overview

The PolarDB backend implements `BaseGraphDB` using PostgreSQL with Apache AGE (A Graph Extension) for graph operations and pgvector for vector similarity search. This architecture provides a cost-effective alternative to Neo4j while maintaining full graph database capabilities.

**System Architecture**

```mermaid
graph TB
    subgraph "MemOS_Core"
        TreeTextMemory["TreeTextMemory"]
        Searcher["Searcher"]
    end
    
    subgraph "Graph_Database_Layer"
        BaseGraphDB["BaseGraphDB<br/>src/memos/graph_dbs/base.py"]
        PolarDBGraphDB["PolarDBGraphDB<br/>src/memos/graph_dbs/polardb.py"]
        PostgresGraphDB["PostgresGraphDB<br/>src/memos/graph_dbs/postgres.py"]
    end
    
    subgraph "Connection_Layer"
        ConnectionPool["psycopg2.pool.ThreadedConnectionPool"]
        Semaphore["threading.BoundedSemaphore"]
        GetConnection["_get_connection()"]
    end
    
    subgraph "PostgreSQL_Database"
        PolarDB["PolarDB Instance"]
        AGEExtension["Apache AGE Extension"]
        VectorExtension["pgvector Extension"]
        
        MemoryNodes["Node Properties (agtype)"]
        VectorIndex["Vector Index (ivfflat/hnsw)"]
    end
    
    TreeTextMemory --> BaseGraphDB
    Searcher --> BaseGraphDB
    BaseGraphDB --> PolarDBGraphDB
    BaseGraphDB --> PostgresGraphDB
    
    PolarDBGraphDB --> ConnectionPool
    ConnectionPool --> Semaphore
    
    GetConnection --> PolarDB
    PolarDB --> AGEExtension
    PolarDB --> VectorExtension
    
    AGEExtension --> MemoryNodes
    VectorExtension --> VectorIndex
```

Sources: [src/memos/graph_dbs/polardb.py:125-152](), [src/memos/graph_dbs/base.py:11-14](), [src/memos/graph_dbs/factory.py:14-19]()

---

## Configuration and Initialization

The `PolarDBGraphDB` class initializes using `PolarDBGraphDBConfig` with connection pooling and multi-tenancy configuration. It specifically targets the Apache AGE extension for graph storage [src/memos/graph_dbs/polardb.py:125-127](). Similarly, `PostgresGraphDB` uses `PostgresGraphDBConfig` for standard PostgreSQL + pgvector setups without AGE requirements [src/memos/configs/graph_db.py:190-200]().

**Configuration Structure**

```mermaid
classDiagram
    class PolarDBGraphDBConfig {
        +str host
        +int port
        +str user
        +str password
        +str db_name
        +str user_name
        +int maxconn
        +int connection_wait_timeout
        +bool skip_connection_health_check
        +bool warm_up_on_startup_by_full
        +bool warm_up_on_startup_by_all
        +bool use_multi_db
    }
    
    class PolarDBGraphDB {
        -config: PolarDBGraphDBConfig
        -db_name: str
        -user_name: str
        +__init__(config)
        +add_node(id, memory, metadata)
        +search_by_embedding(vector, top_k)
    }
    
    class PostgresGraphDBConfig {
        +str host
        +int port
        +str user
        +str password
        +str db_name
        +int embedding_dimension
    }

    PolarDBGraphDB --> PolarDBGraphDBConfig
```

**Key Initialization Parameters (PolarDB)**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `maxconn` | [src/memos/configs/graph_db.py:150-153]() | Maximum connections in the pool (default 100) |
| `connection_wait_timeout` | [src/memos/configs/graph_db.py:154-159]() | Seconds to wait for an available connection |
| `use_multi_db` | [src/memos/configs/graph_db.py:141-148]() | Dedicated Database Mode (Multi-Database Multi-Tenant) |
| `user_name` | [src/memos/configs/graph_db.py:133-136]() | Shared Database Mode (Row-level Multi-Tenant isolation) |

Sources: [src/memos/graph_dbs/polardb.py:135-186](), [src/memos/configs/graph_db.py:106-187]()

---

## Multi-Tenancy Implementation

MemOS handles multi-tenancy in PolarDB through two distinct modes defined in the configuration and enforced in the backend [src/memos/graph_dbs/polardb.py:138-152]():

1.  **Dedicated Database Mode (`use_multi_db = True`)**: Each tenant uses a separate PolarDB database. `db_name` refers to the specific tenant's database [src/memos/graph_dbs/polardb.py:139-143]().
2.  **Shared Database Mode (`use_multi_db = False`)**: Tenants share a single database. Isolation is enforced at the node level using `user_name` in `WHERE` conditions and metadata [src/memos/graph_dbs/polardb.py:145-151]().

For standard PostgreSQL, multi-tenancy is typically handled via logical isolation in the `memos_memories` and `memos_edges` tables [src/memos/configs/graph_db.py:197-200]().

---

## Connection Management and Pooling

The PolarDB backend utilizes `psycopg2.pool.ThreadedConnectionPool` and a `threading.BoundedSemaphore` to manage database access safely across multiple threads [src/memos/graph_dbs/polardb.py:153-193]().

**Key Logic:**
*   **Health Checks**: If `skip_connection_health_check` is False, the system can execute `SELECT 1` to ensure the connection is alive before use [src/memos/configs/graph_db.py:160-166]().
*   **Warm-up Strategies**: The system supports pre-warming connections on startup to reduce latency for the first requests by running `search_by_fulltext` or other queries [src/memos/configs/graph_db.py:167-180]().

Sources: [src/memos/graph_dbs/polardb.py:153-193](), [src/memos/configs/graph_db.py:150-180]()

---

## Data Flow and Vector Search

PolarDB backend provides `supports_lightweight_vector_search = True` [src/memos/graph_dbs/polardb.py:128](), allowing it to perform vector similarity queries directly within the SQL layer using the `pgvector` extension.

**Vector Search Logic**

```mermaid
sequenceDiagram
    participant S as Searcher
    participant P as PolarDBGraphDB
    participant DB as PolarDB (PostgreSQL)
    
    S->>P: search_by_embedding(vector, top_k)
    P->>P: convert_to_vector(vector)
    Note right of P: Converts list to "[0.1, 0.2...]" string
    P->>P: _build_lightweight_return_columns(fields)
    P->>DB: EXECUTE SQL (pgvector <-> operator)
    DB-->>P: Row results (id, score, properties)
    P->>P: _decode_lightweight_return_value()
    Note right of P: Decodes agtype/json properties
    P-->>S: List[Dict]
```

**Key Utilities:**
*   `convert_to_vector()`: Formats a Python list or numpy array into a PostgreSQL vector string format `[...]` [src/memos/graph_dbs/polardb.py:104-109]().
*   `_build_lightweight_return_columns()`: Constructs the SQL fragment to extract specific fields from the Apache AGE `properties` column using `ag_catalog.agtype_access_operator` [src/memos/graph_dbs/polardb.py:24-33]().
*   `_decode_lightweight_return_value()`: Handles the conversion of returned database types (strings, JSON, agtype) back into Python-native objects [src/memos/graph_dbs/polardb.py:36-44]().

Sources: [src/memos/graph_dbs/polardb.py:24-44](), [src/memos/graph_dbs/polardb.py:104-109]()

---

## Node and Metadata Handling

Before storage, metadata is normalized to ensure consistency across different backends.

**Metadata Normalization (`_prepare_node_metadata`)**:
*   Generates `created_at` and `updated_at` timestamps in ISO 8601 format if missing [src/memos/graph_dbs/polardb.py:61-65]().
*   Normalizes embedding vectors to a list of floats [src/memos/graph_dbs/polardb.py:68-70]().

**Property Cleaning**:
The `clean_properties()` function removes vector-specific fields (like `embedding`, `embedding_1024`, etc.) from the metadata dictionary before they are stored in the graph's property map, preventing redundant storage of large vectors in JSON/agtype fields [src/memos/graph_dbs/polardb.py:112-118]().

Sources: [src/memos/graph_dbs/polardb.py:54-72](), [src/memos/graph_dbs/polardb.py:112-118]()

---

# Page: Vector Search Implementation

# Vector Search Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/embedder.py](examples/basic_modules/embedder.py)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/embedder.py](src/memos/configs/embedder.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/embedders/ark.py](src/memos/embedders/ark.py)
- [src/memos/embedders/factory.py](src/memos/embedders/factory.py)
- [src/memos/embedders/ollama.py](src/memos/embedders/ollama.py)
- [src/memos/embedders/sentence_transformer.py](src/memos/embedders/sentence_transformer.py)
- [src/memos/embedders/universal_api.py](src/memos/embedders/universal_api.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/memories/textual/preference.py](src/memos/memories/textual/preference.py)
- [src/memos/memories/textual/simple_preference.py](src/memos/memories/textual/simple_preference.py)
- [src/memos/memos_tools/singleton.py](src/memos/memos_tools/singleton.py)
- [src/memos/parsers/factory.py](src/memos/parsers/factory.py)
- [src/memos/vec_dbs/milvus.py](src/memos/vec_dbs/milvus.py)
- [tests/configs/test_embedder.py](tests/configs/test_embedder.py)
- [tests/embedders/test_universal_api.py](tests/embedders/test_universal_api.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents vector search implementation across MemOS storage backends, including embedding-based similarity search, indexing strategies, and backend-specific optimizations. Vector search enables semantic retrieval of memories by comparing query embeddings against stored memory embeddings.

For broader retrieval strategies including graph-based and keyword search, see [4.5 Search and Retrieval System](). For graph database abstractions, see [8.1 Graph Database Architecture]().

---

## Overview

Vector search in MemOS performs similarity-based retrieval by comparing embedding vectors. Each memory node or item stores a high-dimensional embedding, and queries are embedded into the same vector space for similarity comparison.

**Key Components:**
- **Embedder**: Generates vector representations of text via `EmbedderFactory` [src/memos/memories/textual/preference.py:43-46]().
- **Vector Index**: Backend-specific indexing for fast similarity search (HNSW, IVFFlat, or Sparse Inverted Indexes) [src/memos/vec_dbs/milvus.py:69-81]().
- **Search Interface**: Unified search methods defined in `BaseVecDB` [src/memos/vec_dbs/base.py:11-30]() and `BaseGraphDB` [src/memos/graph_dbs/base.py:169-191]().
- **Filtering**: Metadata-based pre-filtering using field conditions [src/memos/vec_dbs/qdrant.py:160-174]().

**Backend Support Matrix:**

| Backend | Vector Index Type | Dimensions | Distance Metric | Implementation Class |
|---------|------------------|------------|-----------------|----------------------|
| Milvus | Hybrid (Dense + Sparse) | Configurable | L2/Cosine/IP/BM25 | `MilvusVecDB` |
| Qdrant | HNSW | Configurable | Cosine/Euclid/Dot | `QdrantVecDB` |
| Neo4j Enterprise | Native HNSW | Configurable | Cosine | `Neo4jGraphDB` |
| PolarDB | pgvector (IVFFlat/HNSW) | 1024 | Cosine | `PolarDBGraphDB` |
| Neo4j Community | External (Milvus/Qdrant) | Configurable | Backend-dependent | `Neo4jCommunityGraphDB` |

Sources: [src/memos/vec_dbs/milvus.py:13-21](), [src/memos/vec_dbs/qdrant.py:13-21](), [src/memos/graph_dbs/polardb.py:125-128](), [src/memos/graph_dbs/neo4j.py:99-103](), [src/memos/graph_dbs/neo4j_community.py:22-31]()

---

## Vector Search Architecture

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        Query["User Query Text"]
    end

    subgraph "Code Entity Space"
        Embedder["EmbedderFactory<br/>(src/memos/embedders/factory.py)"]
        Retriever["RetrieverFactory<br/>(src/memos/memories/textual/prefer_text_memory/factory.py)"]
        VecDBFactory["VecDBFactory<br/>(src/memos/vec_dbs/factory.py)"]
        GraphDBFactory["GraphDBFactory<br/>(src/memos/graph_dbs/factory.py)"]
    end

    subgraph "Storage Layer"
        Milvus["MilvusVecDB<br/>(src/memos/vec_dbs/milvus.py)"]
        PolarDB["PolarDBGraphDB<br/>(src/memos/graph_dbs/polardb.py)"]
        Neo4j["Neo4jGraphDB<br/>(src/memos/graph_dbs/neo4j.py)"]
    end

    Query --> Embedder
    Embedder -->|"embed()"| Retriever
    Retriever -->|"search_by_embedding()"| GraphDBFactory
    Retriever -->|"search()"| VecDBFactory
    VecDBFactory -.-> Milvus
    GraphDBFactory -.-> PolarDB
    GraphDBFactory -.-> Neo4j
```

**Diagram: Vector Search Request Flow**

The search flow begins with text embedding, passes through retrieval coordination, and dispatches to backend-specific implementations. Backends like `PolarDBGraphDB` implement `search_by_embedding` directly using SQL-based vector extensions [src/memos/graph_dbs/polardb.py:128]().

Sources: [src/memos/memories/textual/preference.py:61-67](), [src/memos/embedders/factory.py:13-36](), [src/memos/graph_dbs/polardb.py:125-135]()

---

## Embedding Generation and Storage

### Embedder Configuration

MemOS supports multiple embedding providers through a factory pattern. Configuration is validated via `EmbedderConfigFactory` [src/memos/configs/embedder.py:80-105]().

**Supported Backends:**
- **Universal API**: Supports OpenAI and Azure clients with automatic dimension fallback and backup client support [src/memos/embedders/universal_api.py:30-57]().
- **Ollama**: Local embedding via `OllamaEmbedder` [src/memos/embedders/factory.py:7]().
- **Ark/SenTran**: Cloud-based and local sentence transformer providers [src/memos/embedders/factory.py:4-8]().

### API Fallback Logic
The `UniversalAPIEmbedder` includes logic to handle cases where specific embedding dimensions (Matryoshka embeddings) are not supported by the provider, automatically retrying without the dimension parameter [src/memos/embedders/universal_api.py:94-113]().

Sources: [src/memos/embedders/universal_api.py:94-113](), [src/memos/configs/embedder.py:50-77](), [src/memos/embedders/factory.py:13-22]()

---

## Backend Implementations

### PolarDB: Apache AGE + pgvector
`PolarDBGraphDB` uses the Apache AGE extension for graph structures while leveraging `pgvector` for vector operations [src/memos/graph_dbs/polardb.py:125-128]().
- **Lightweight Search**: Supports `supports_lightweight_vector_search` to optimize return columns by accessing `agtype` properties directly [src/memos/graph_dbs/polardb.py:24-33]().
- **Dimension Detection**: Automatically detects embedding fields based on dimension (e.g., 1024) [src/memos/graph_dbs/polardb.py:93-101]().

### Milvus: Hybrid Search
`MilvusVecDB` implements a multi-functional schema that supports both dense and sparse vectors [src/memos/vec_dbs/milvus.py:35-67]().
- **Sparse Search**: Utilizes `SPARSE_INVERTED_INDEX` calculated via a built-in `BM25` function on the memory text [src/memos/vec_dbs/milvus.py:58-65]().
- **Hybrid Search**: Combines dense vector results and BM25 sparse results using `RRFRanker` or `WeightedRanker` [src/memos/vec_dbs/milvus.py:166-203]().

### Neo4j: Native vs. Community
- **Enterprise/Native**: `Neo4jGraphDB` uses native `vector.similarity.cosine()` and HNSW indexes [src/memos/graph_dbs/neo4j.py:99-140]().
- **Community**: `Neo4jCommunityGraphDB` delegates vector storage to an external `VecDB` (Milvus or Qdrant) while keeping graph metadata in Neo4j [src/memos/graph_dbs/neo4j_community.py:33-40]().

Sources: [src/memos/graph_dbs/polardb.py:125-135](), [src/memos/vec_dbs/milvus.py:35-81](), [src/memos/graph_dbs/neo4j_community.py:33-40]()

---

## Data Flow: Text to Vector Storage

```mermaid
sequenceDiagram
    participant App as "Application Logic"
    participant PM as "PreferenceTextMemory"
    participant Emb as "UniversalAPIEmbedder"
    participant GDB as "PolarDBGraphDB"
    participant VDB as "MilvusVecDB"

    App->>PM: add(memories)
    PM->>PM: self.adder.add(memories)
    PM->>Emb: embed(texts)
    Emb-->>PM: list[list[float]]
    
    alt Graph Backend (e.g. PolarDB)
        PM->>GDB: add_node(id, memory, metadata)
        GDB->>GDB: _prepare_node_metadata()
        GDB->>GDB: convert_to_vector(embedding)
    else Vector Backend (e.g. Milvus)
        PM->>VDB: add(collection_name, items)
    end
```

**Diagram: Memory Ingestion and Vectorization Flow**

The ingestion process ensures metadata normalization (filling `created_at`/`updated_at`) and vector type conversion before persistence [src/memos/graph_dbs/polardb.py:54-72](), [src/memos/graph_dbs/neo4j.py:23-45]().

Sources: [src/memos/memories/textual/preference.py:163-169](), [src/memos/graph_dbs/polardb.py:54-72](), [src/memos/graph_dbs/neo4j.py:23-45](), [src/memos/embedders/universal_api.py:116-146]()

---

# Page: Query Patterns and Optimization

# Query Patterns and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/configs/memory.py](src/memos/configs/memory.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/mem_reader/strategy_struct.py](src/memos/mem_reader/strategy_struct.py)
- [src/memos/memories/textual/simple_tree.py](src/memos/memories/textual/simple_tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieval_mid_structs.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py](src/memos/memories/textual/tree_text_memory/retrieve/retrieve_utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py](src/memos/memories/textual/tree_text_memory/retrieve/task_goal_parser.py)
- [src/memos/templates/mem_reader_strategy_prompts.py](src/memos/templates/mem_reader_strategy_prompts.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the query patterns, optimization techniques, and performance strategies used in MemOS's storage layer. It covers filter condition construction, search query optimization, batch operations, and multi-cube filter resolution across Neo4j, PolarDB, and PostgreSQL implementations.

For information about the overall storage architecture and backend selection, see **8.1 Graph Database Architecture**. For details on specific backend implementations, see **8.2 Neo4j Backend** and **8.3 PolarDB and PostgreSQL Backends**. For vector search strategies, see **8.4 Vector Search Implementation**.

## Filter Condition Patterns

MemOS supports complex filter conditions that allow combining multiple criteria using AND/OR logic. All backends implement a common pattern for building type-safe filter queries.

### Filter Condition Structure

Filter conditions follow a nested dictionary structure used across the `SearchContext` [src/memos/search/search_service.py:13-18]() and backend implementations. The system supports simple key-value matching, logical operators, and comparison operators:

```python
# Simple filter
{"status": "activated", "memory_type": "LongTermMemory"}

# AND logic
{"and": [
    {"status": "activated"},
    {"memory_type": "LongTermMemory"}
]}

# OR logic
{"or": [
    {"memory_type": "WorkingMemory"},
    {"memory_type": "LongTermMemory"}
]}

# Comparison operators (supported in backends like PolarDB/Neo4j)
{"created_at": {"gte": "2025-01-01", "lte": "2025-12-31"}}
```
**Sources:** [src/memos/search/search_service.py:13-18](), [src/memos/graph_dbs/base.py:194-201]()

### Multi-Cube Filter Resolution

In multi-tenant or multi-cube scenarios, MemOS provides a resolution utility `resolve_filter_for_cube` to route filters to specific memory cubes [src/memos/search/search_service.py:39-65]().

Title: Filter Resolution Logic in search_service.py
```mermaid
flowchart TD
    Input["raw_filter (dict)"]
    CubeID["cube_id (str)"]
    LogicCheck{"Has 'and' or 'or'?"}
    OtherKeys{"Has other keys?"}
    Unified["Return as Unified Filter"]
    Route["Return raw_filter.get(cube_id)"]
    Error["Raise ValueError (Mixed Mode)"]

    Input --> LogicCheck
    LogicCheck -->|Yes| OtherKeys
    LogicCheck -->|No| Route
    OtherKeys -->|Yes| Error
    OtherKeys -->|No| Unified
```
**Sources:** [src/memos/search/search_service.py:39-65]()

## Search Query Optimization

### Return Fields Pattern

The `return_fields` parameter eliminates N+1 query problems by allowing clients to specify exactly which fields they need in search results. This is handled via the `BaseGraphDB` interface [src/memos/graph_dbs/base.py:17-31]().

Title: Field Retrieval Data Flow for BaseGraphDB
```mermaid
sequenceDiagram
    participant Client as "APISearchRequest"
    participant GraphDB as "BaseGraphDB"
    participant Validator as "_validate_return_fields"
    participant Backend as "Neo4j/PolarDB"
    
    Client->>GraphDB: search_by_embedding(vector, return_fields=["memory", "status"])
    GraphDB->>Validator: Validate field names
    Validator-->>GraphDB: Validated fields
    
    alt "Neo4jGraphDB"
        GraphDB->>Backend: Cypher: RETURN n.id, n.memory, n.status
        Backend-->>GraphDB: Full results
    else "Neo4jCommunityGraphDB"
        GraphDB->>Backend: VecDB search (VecDBItem)
        Backend-->>GraphDB: IDs + scores
        GraphDB->>Backend: _fetch_return_fields(ids)
        Backend-->>GraphDB: Full results
    else "PolarDBGraphDB"
        GraphDB->>Backend: SQL: _build_lightweight_return_columns
        Backend-->>GraphDB: Results
    end
    
    GraphDB-->>Client: List[dict] with id, score, and requested fields
```
**Sources:** [src/memos/graph_dbs/neo4j.py:158-175](), [src/memos/graph_dbs/neo4j_community.py:33-40](), [src/memos/graph_dbs/polardb.py:24-33](), [src/memos/graph_dbs/base.py:17-31]()

### Field Name Validation

All backends validate field names using a strict regex to prevent query injection [src/memos/graph_dbs/base.py:8-31]():

```python
# Pattern from BaseGraphDB
_VALID_FIELD_NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
```
**Sources:** [src/memos/graph_dbs/base.py:8-31]()

## Metadata Handling and Sanitization

Memory metadata undergoes several transformation stages to ensure compatibility with specific database backends.

### Neo4j Sanitization
Neo4j has strict requirements for property types. The system uses `_sanitize_neo4j_metadata` to convert complex Python objects into Neo4j-compatible formats [src/memos/graph_dbs/neo4j.py:94-96]().

*   **Flattening:** The `_flatten_info_fields` function moves nested keys from an `info` dictionary to the top-level metadata to enable easier indexing [src/memos/graph_dbs/neo4j.py:48-72]().
*   **Serialization:** Lists containing complex objects or dictionaries are converted to JSON strings via `_sanitize_neo4j_value` [src/memos/graph_dbs/neo4j.py:75-91]().

### PolarDB Lightweight Returns
For PolarDB, performance is optimized using `_build_lightweight_return_columns`, which generates SQL expressions to access JSONB fields directly in the `SELECT` clause, avoiding full row fetches [src/memos/graph_dbs/polardb.py:24-33]().

**Sources:** [src/memos/graph_dbs/neo4j.py:48-96](), [src/memos/graph_dbs/polardb.py:24-33]()

## Batch Operations and Performance

### Connection Pooling (PolarDB)

`PolarDBGraphDB` uses `psycopg2.pool.ThreadedConnectionPool` with health checking and warm-up strategies to optimize performance for concurrent requests [src/memos/graph_dbs/polardb.py:153-193]().

Title: PolarDBGraphDB Connection Lifecycle
```mermaid
flowchart TD
    PoolInit["ThreadedConnectionPool<br/>maxconn=100"]
    Semaphore["BoundedSemaphore<br/>Controls concurrency"]
    
    WarmupFull["_warm_up_on_startup_by_full"]
    WarmupAll["_warm_up_on_startup_by_all"]
    
    GetConn["_get_connection() context manager"]
    AcquireSem["Acquire semaphore<br/>Wait connection_wait_timeout"]
    
    HealthCheck["Health check: SELECT 1"]
    Broken{"Connection broken?"}
    
    RecreateConn["Recreate connection"]
    SetSearchPath["SET search_path = schema"]
    
    YieldConn["Yield connection"]
    ReturnPool["Return to pool"]
    ReleaseSem["Release semaphore"]
    
    PoolInit --> Semaphore
    PoolInit --> WarmupFull
    PoolInit --> WarmupAll
    
    GetConn --> AcquireSem
    AcquireSem --> HealthCheck
    HealthCheck --> Broken
    
    Broken -->|Yes| RecreateConn
    Broken -->|No| SetSearchPath
    RecreateConn --> SetSearchPath
    
    SetSearchPath --> YieldConn
    YieldConn --> ReturnPool
    ReturnPool --> ReleaseSem
```
**Sources:** [src/memos/graph_dbs/polardb.py:135-193]()

### Batch Node Insertion

MemOS optimizes memory ingestion by grouping nodes into batches. In the `Neo4jCommunityGraphDB` implementation, this involves a synchronized insertion into both the Vector DB and the Graph DB [src/memos/graph_dbs/neo4j_community.py:119-200]().

**Neo4j Community Batch Pattern:**
1.  Prepare nodes and extract embeddings [src/memos/graph_dbs/neo4j_community.py:130-151]().
2.  Batch insert into Vector DB via `self.vec_db.add(vec_items)` [src/memos/graph_dbs/neo4j_community.py:194]().
3.  Execute `UNWIND` Cypher query to batch create/update graph nodes [src/memos/graph_dbs/neo4j_community.py:200]().

```python
# Neo4j Batch Query Template in neo4j_community.py
query = """
    UNWIND $nodes AS node
    MERGE (n:Memory {id: node.id})
    SET n.memory = node.memory,
        n.created_at = datetime(node.created_at),
        n.updated_at = datetime(node.updated_at),
        n += node.metadata
"""
```
**Sources:** [src/memos/graph_dbs/neo4j_community.py:119-200]()

## Query Optimization Summary

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| **Return Fields** | Validated via `_validate_return_fields` [src/memos/graph_dbs/base.py:17-31]() | Prevents N+1 queries by fetching metadata in one go. |
| **Connection Pooling** | `ThreadedConnectionPool` in `PolarDBGraphDB` [src/memos/graph_dbs/polardb.py:153-193]() | Reduces connection overhead for high-concurrency environments. |
| **Metadata Sanitization** | `_sanitize_neo4j_metadata` [src/memos/graph_dbs/neo4j.py:94-96]() | Ensures complex Python types are safely serialized for Neo4j. |
| **Multi-Cube Routing** | `resolve_filter_for_cube` [src/memos/search/search_service.py:39-65]() | Enables efficient filter partitioning in multi-tenant setups. |
| **Vector Sync Tracking** | `vector_sync` property [src/memos/graph_dbs/neo4j_community.py:80-101]() | Tracks consistency between graph and vector storage in community editions. |

**Sources:** [src/memos/graph_dbs/base.py:17-31](), [src/memos/graph_dbs/polardb.py:153-193](), [src/memos/graph_dbs/neo4j.py:94-96](), [src/memos/search/search_service.py:39-65](), [src/memos/graph_dbs/neo4j_community.py:80-101]()

---

# Page: Chat and Interaction

# Chat and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)

</details>



This document covers the chat and interaction system in MemOS, including chat handlers, prompt engineering, memory-augmented response generation, and streaming protocols. For information about memory search mechanisms, see [Memory Search and Retrieval](#6.3). For API endpoint specifications, see [REST API Endpoints](#5.1).

## Purpose and Scope

The Chat and Interaction system orchestrates memory-augmented conversations between users and the MemOS system. It handles:
- Memory search and retrieval for context via `SearchHandler` [src/memos/api/handlers/chat_handler.py:82-87]().
- Prompt construction with memory references and bilingual support [src/memos/templates/mos_prompts.py:65-106]().
- LLM interaction for response generation via `chat_llms` [src/memos/api/handlers/chat_handler.py:186-191]().
- Streaming and non-streaming response delivery via `StreamingResponse` [src/memos/api/handlers/chat_handler.py:20-21]().
- Internet search integration using BochaAI, Xinyu, or Google APIs [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-26]().
- Post-chat memory addition via `AddHandler` [src/memos/api/handlers/chat_handler.py:88-91]().

The system supports multiple chat modes (standard, playground, business) and provides bilingual prompt templates with strict citation protocols to reduce hallucination.

## Chat Handler Architecture

The chat system is implemented through handler classes that compose search and memory operations.

### Chat System Component Interaction
```mermaid
graph TB
    subgraph "Handler Layer"
        ChatHandler["ChatHandler"]
        SearchHandler["SearchHandler"]
        AddHandler["AddHandler"]
    end
    
    subgraph "Dependencies"
        HandlerDeps["HandlerDependencies"]
        ChatLLMs["chat_llms: dict"]
        MemReader["mem_reader"]
        MemScheduler["mem_scheduler"]
        NaiveMemCube["naive_mem_cube"]
    end
    
    subgraph "Chat Methods"
        HandleComplete["handle_chat_complete()"]
        HandleStream["handle_chat_stream()"]
        HandlePlayground["handle_chat_stream_playground()"]
        HandleBusiness["handle_chat_stream_for_business_user()"]
    end
    
    subgraph "Internal Methods"
        FilterMemories["_filter_memories_by_threshold()"]
        BuildPrompt["_build_system_prompt()"]
        BuildEnhancePrompt["_build_enhance_system_prompt()"]
        StartAdd["_start_add_to_memory()"]
        SendScheduler["_send_message_to_scheduler()"]
    end
    
    ChatHandler --> SearchHandler
    ChatHandler --> AddHandler
    ChatHandler --> HandlerDeps
    
    HandlerDeps --> ChatLLMs
    HandlerDeps --> MemReader
    HandlerDeps --> MemScheduler
    HandlerDeps --> NaiveMemCube
    
    ChatHandler --> HandleComplete
    ChatHandler --> HandleStream
    ChatHandler --> HandlePlayground
    ChatHandler --> HandleBusiness
    
    HandleComplete --> FilterMemories
    HandleComplete --> BuildPrompt
    HandleComplete --> StartAdd
    HandleComplete --> SendScheduler
    
    HandleStream --> FilterMemories
    HandleStream --> BuildPrompt
    
    HandlePlayground --> BuildEnhancePrompt
    HandlePlayground --> FilterMemories
```

**Sources:** [src/memos/api/handlers/chat_handler.py:51-104]()

The `ChatHandler` class composes `SearchHandler` for memory retrieval and `AddHandler` for post-chat memory storage [src/memos/api/handlers/chat_handler.py:81-96](). It receives dependencies via dependency injection including LLM instances, memory reader, scheduler, and memory cubes [src/memos/api/handlers/chat_handler.py:59-78]().

## Chat Modes and Request Types

MemOS supports multiple chat modes optimized for different use cases:

| Mode | Request Model | Endpoint | Streaming | Features |
|------|---------------|----------|-----------|----------|
| **Complete** | `APIChatCompleteRequest` | `/product/chat/complete` | No | Non-streaming complete response with reasoning extraction [src/memos/api/handlers/chat_handler.py:105-193]() |
| **Stream** | `ChatRequest` | `/product/chat` | SSE | Server-sent events streaming for real-time responses [src/memos/api/handlers/chat_handler.py:237-420]() |
| **Playground** | `ChatPlaygroundRequest` | `/product/chat/playground` | SSE | Enhanced with deep search, reference processing, suggestions [src/memos/api/handlers/chat_handler.py:422-772]() |
| **Business** | `ChatBusinessRequest` | `/product/chat/business` | SSE | Business key authentication, configurable search [src/memos/api/handlers/chat_handler.py:774-896]() |

**Sources:** [src/memos/api/product_models.py:23-30](), [src/memos/api/handlers/chat_handler.py:105-896]()

## Chat Processing Flow

### Chat Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant API as "FastAPI Router"
    participant ChatHandler as "ChatHandler"
    participant SearchHandler as "SearchHandler"
    participant MemCube as "GeneralMemCube"
    participant LLM as "Chat LLM"
    participant AddHandler as "AddHandler"
    participant Scheduler as "GeneralScheduler"
    
    User->>API: POST /product/chat/complete<br/>{query, user_id, readable_cube_ids}
    API->>ChatHandler: handle_chat_complete(chat_req)
    
    Note over ChatHandler: Step 1: Search Memories
    ChatHandler->>SearchHandler: handle_search_memories(search_req)
    SearchHandler->>MemCube: search(query, top_k, mode)
    MemCube-->>SearchHandler: memories + pref_string
    SearchHandler-->>ChatHandler: search_response
    
    Note over ChatHandler: Step 2: Filter & Build Prompt
    ChatHandler->>ChatHandler: _filter_memories_by_threshold(memories, 0.5)
    ChatHandler->>ChatHandler: _build_system_prompt(query, memories, pref_string)
    
    Note over ChatHandler: Step 3: Generate Response
    ChatHandler->>LLM: generate(system_prompt + history + query)
    LLM-->>ChatHandler: response (with reasoning)
    
    Note over ChatHandler: Step 4: Post-Processing
    ChatHandler->>AddHandler: handle_add(query, response)
    ChatHandler->>Scheduler: submit_messages(QUERY_TASK, ANSWER_TASK)
    ChatHandler-->>API: response_dict
    API-->>User: JSON Response
```

**Sources:** [src/memos/api/handlers/chat_handler.py:105-236](), [src/memos/mem_scheduler/schemas/task_schemas.py:38-42]()

## Reasoning and Citation System

### Reasoning Extraction
The system extracts reasoning from models that use `<think>` tags via regex [src/memos/api/handlers/chat_handler.py:220-224](). This allows the system to track the LLM's reasoning process and present clean responses to users.

### Reference Processing in Streaming
In playground mode, references are processed incrementally to ensure complete `[id:memId]` tags using `process_streaming_references_complete` [src/memos/mem_os/utils/reference_utils.py:35-36](). This prevents broken references from being sent in stream chunks [src/memos/api/handlers/chat_handler.py:664-671]().

## Prompt System

The system uses specialized templates for different chat scenarios:
- **Base Prompt**: `MEMOS_PRODUCT_BASE_PROMPT` defines the role of Little M🧚, mission, values, and strict hallucination control protocols [src/memos/templates/mos_prompts.py:65-106]().
- **Decomposition**: `COT_DECOMPOSE_PROMPT` helps break complex queries into sub-questions [src/memos/templates/mos_prompts.py:1-24]().
- **Synthesis**: `SYNTHESIS_PROMPT` integrates information from multiple sources into a comprehensive answer [src/memos/templates/mos_prompts.py:52-63]().
- **Task Parsing**: `TASK_PARSE_PROMPT` extracts keys, tags, and goal types for search optimization [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33]().

For details, see [Prompt System](#9.2).

## Internet Search Integration

MemOS integrates external knowledge through specialized search retrievers managed by `InternetRetrieverFactory` [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-26]():
- **BochaAI**: `BochaAISearchRetriever` uses `BochaAISearchAPI` to fetch web and AI-driven search results, converting them into `TextualMemoryItem` objects [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-161]().
- **Xinyu**: `XinyuSearchRetriever` provides similar capabilities using the Xinyu search engine interface [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-134]().
- **Google**: `InternetGoogleRetriever` implements Google Custom Search API integration [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:107-132]().
- **Tavily**: `InternetTavilyRetriever` provides advanced search depth options [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:86-93]().

For details, see [Internet Search Integration](#9.3).

## Playground and Advanced Modes

The playground mode provides a feature-rich interface for testing and debugging:
- **Deep Search**: Automatically decomposes queries and performs iterative retrieval.
- **Timing Metrics**: Tracks and returns duration for search and LLM generation [src/memos/api/handlers/chat_handler.py:734-738]().
- **Suggestions**: Generates contextual follow-up questions using `FURTHER_SUGGESTION_PROMPT` [src/memos/templates/mos_prompts.py:45-47]().

For details, see [Playground and Advanced Modes](#9.4).

## Scheduler Integration

Chat operations emit scheduler messages for monitoring and post-processing:
- `QUERY_TASK_LABEL`: Sent when a user query is received [src/memos/mem_scheduler/schemas/task_schemas.py:41]().
- `ANSWER_TASK_LABEL`: Sent when an assistant response is generated [src/memos/mem_scheduler/schemas/task_schemas.py:40]().

These tasks are submitted to the `GeneralScheduler` to track memory helpfulness and system performance [src/memos/api/handlers/chat_handler.py:282-287]().

**Sources:** [src/memos/api/handlers/chat_handler.py:282-287, 712-714](), [src/memos/mem_scheduler/schemas/task_schemas.py:38-42](), [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-96]()

---

# Page: Chat Handler and Flow

# Chat Handler and Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)

</details>



This page documents the `ChatHandler` class and its request processing flows, including non-streaming chat, streaming chat, and the integration between chat operations, memory search, and LLM response generation. For prompt template details, see [9.2 Prompt System](). For internet search integration specifics, see [9.3 Internet Search Integration](). For playground-specific features, see [9.4 Playground and Advanced Modes]().

## Overview

The `ChatHandler` centralizes all chat-related functionality in MemOS, coordinating between memory search, LLM generation, and memory addition. It implements three primary chat modes:

1.  **Chat Complete** (`handle_chat_complete`) - Non-streaming responses with reasoning extraction. [src/memos/api/handlers/chat_handler.py:105-117]()
2.  **Chat Stream** (`handle_chat_stream`) - Server-Sent Events (SSE) streaming for standard chat. [src/memos/api/handlers/chat_handler.py:240-254]()
3.  **Playground Stream** (`handle_chat_stream_playground`) - Enhanced streaming with reference tracking and suggestions. [src/memos/api/handlers/chat_handler.py:449-465]()

All modes follow a common pattern: search memories → build prompt → generate response → add to memory → submit scheduler tasks.

Sources: [src/memos/api/handlers/chat_handler.py:51-103](), [src/memos/api/handlers/chat_handler.py:105-117](), [src/memos/api/handlers/chat_handler.py:240-254](), [src/memos/api/handlers/chat_handler.py:449-465]()

## ChatHandler Architecture

### Class Structure and Dependencies

The `ChatHandler` inherits from `BaseHandler` and composes other functional handlers to provide a unified chat interface.

| Dependency | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Search** | `SearchHandler` | Retrieves relevant memories based on query. [src/memos/api/handlers/chat_handler.py:84-87]() |
| **Add** | `AddHandler` | Processes query/response for storage. [src/memos/api/handlers/chat_handler.py:89-92]() |
| **Scheduler** | `GeneralScheduler` | Handles async tasks like memory extraction. [src/memos/api/handlers/chat_handler.py:100-102]() |
| **LLM** | `chat_llms` | Dictionary of LLM instances for generation. [src/memos/api/handlers/chat_handler.py:93-94]() |

Title: ChatHandler Component Diagram
```mermaid
graph TB
    ChatHandler["ChatHandler"]
    BaseHandler["BaseHandler<br/>(parent class)"]
    HandlerDeps["HandlerDependencies<br/>(DI container)"]
    
    SearchHandler["SearchHandler<br/>(composed)"]
    AddHandler["AddHandler<br/>(composed)"]
    
    LLMs["chat_llms: dict<br/>{model_name: LLM}"]
    MemScheduler["mem_scheduler<br/>(from deps)"]
    MemReader["mem_reader<br/>(from deps)"]
    NaiveMemCube["naive_mem_cube<br/>(from deps)"]
    
    ChatHandler --> BaseHandler
    ChatHandler --> HandlerDeps
    ChatHandler --> SearchHandler
    ChatHandler --> AddHandler
    ChatHandler --> LLMs
    
    HandlerDeps --> MemScheduler
    HandlerDeps --> MemReader
    HandlerDeps --> NaiveMemCube
```

Sources: [src/memos/api/handlers/chat_handler.py:51-104](), [src/memos/api/handlers/base_handler.py:22-22]()

### Initialization Pattern

The handler uses lazy imports to avoid circular dependencies between handler modules. It validates required dependencies upon initialization. [src/memos/api/handlers/chat_handler.py:80-80]()

Title: ChatHandler Initialization Sequence
```mermaid
sequenceDiagram
    participant Init as "__init__"
    participant Validation as "_validate_dependencies"
    participant LazyImport as "Lazy Import"
    participant Handlers as "Handler Instances"
    
    Init->>Validation: Check required deps
    Validation-->>Init: Validated
    
    alt SearchHandler not provided
        Init->>LazyImport: from memos.api.handlers.search_handler
        LazyImport-->>Init: SearchHandler class
        Init->>Handlers: SearchHandler(dependencies)
    end
    
    alt AddHandler not provided
        Init->>LazyImport: from memos.api.handlers.add_handler
        LazyImport-->>Init: AddHandler class
        Init->>Handlers: AddHandler(dependencies)
    end
    
    Init->>Init: Store chat_llms dict
    Init->>Init: Store online_bot (optional)
    Init->>Init: Check enable_mem_scheduler
```

Sources: [src/memos/api/handlers/chat_handler.py:59-103]()

## Chat Complete Flow (Non-Streaming)

The `handle_chat_complete` method provides a blocking, single-response interface. [src/memos/api/handlers/chat_handler.py:105-117]()

Title: Chat Complete Sequence
```mermaid
sequenceDiagram
    participant Client
    participant ChatHandler as "ChatHandler<br/>handle_chat_complete"
    participant SearchHandler as "SearchHandler<br/>handle_search_memories"
    participant PromptBuilder as "_build_system_prompt"
    participant LLM as "chat_llms[model]"
    participant AddHandler as "AddHandler<br/>_start_add_to_memory"
    participant Scheduler as "MemScheduler"
    
    Client->>ChatHandler: APIChatCompleteRequest
    Note over ChatHandler: Resolve readable_cube_ids<br/>(default: [user_id])
    
    ChatHandler->>SearchHandler: APISearchRequest
    SearchHandler-->>ChatHandler: SearchResponse<br/>(memories + pref_string)
    
    Note over ChatHandler: Filter OuterMemory<br/>Apply threshold filter
    
    ChatHandler->>PromptBuilder: query, memories, pref_string
    PromptBuilder-->>ChatHandler: system_prompt
    
    Note over ChatHandler: Prepare messages:<br/>system + history[-20:] + query
    
    ChatHandler->>LLM: generate(messages, model)
    LLM-->>ChatHandler: response (with think tags)
    
    alt add_message_on_answer == true
        ChatHandler->>AddHandler: user_id, query, response, async
        AddHandler->>Scheduler: MEM_READ_TASK
    end
    
    Note over ChatHandler: Extract reasoning<br/>Remove think tags
    ChatHandler-->>Client: Final response + reasoning
```

**Step 5: Response Processing**
Reasoning is extracted and removed from the final response by searching for `<think>` tags using regex. [src/memos/api/handlers/chat_handler.py:224-228]()

**Step 6: Async Memory Addition**
If `add_message_on_answer` is enabled, the handler resolves `writable_cube_ids` and submits the conversation to `AddHandler` with `async_mode="async"`. [src/memos/api/handlers/chat_handler.py:206-221]()

Sources: [src/memos/api/handlers/chat_handler.py:105-238]()

## Chat Stream Flow (SSE)

Standard chat streaming uses `handle_chat_stream` to yield Server-Sent Events. [src/memos/api/handlers/chat_handler.py:240-254]()

Title: Chat Streaming Logic
```mermaid
flowchart TD
    Start["generate_chat_response<br/>(Generator)"]
    ReadChunk["Read chunk from LLM stream"]
    CheckThinkStart{"Chunk contains<br/>'think' start?"}
    CheckThinkEnd{"Chunk contains<br/>'think' end?"}
    CheckInThink{"in_think?"}
    
    SetThinkTrue["in_think = True<br/>continue"]
    SetThinkFalse["in_think = False<br/>continue"]
    
    YieldReasoning["Yield reasoning event<br/>{'type': 'reasoning', 'data': chunk}"]
    
    BufferChunk["buffer += chunk<br/>full_response += chunk"]
    YieldText["Yield text event<br/>{'type': 'text', 'data': chunk}"]
    
    CheckMore{"More chunks?"}
    AddToMemory["_start_add_to_memory<br/>(async)"]
    End["Stream Complete"]
    
    Start-->ReadChunk
    ReadChunk-->CheckThinkStart
    
    CheckThinkStart-->|Yes|SetThinkTrue
    CheckThinkStart-->|No|CheckThinkEnd
    
    CheckThinkEnd-->|Yes|SetThinkFalse
    CheckThinkEnd-->|No|CheckInThink
    
    CheckInThink-->|Yes|YieldReasoning
    CheckInThink-->|No|BufferChunk
    
    BufferChunk-->YieldText
    
    SetThinkTrue-->CheckMore
    SetThinkFalse-->CheckMore
    YieldReasoning-->CheckMore
    YieldText-->CheckMore
    
    CheckMore-->|Yes|ReadChunk
    CheckMore-->|No|AddToMemory
    AddToMemory-->End
```

The stream handler maintains state to distinguish between reasoning (inside `<think>` tags) and regular response text, yielding appropriate SSE events for each. [src/memos/api/handlers/chat_handler.py:347-377]()

Sources: [src/memos/api/handlers/chat_handler.py:347-415]()

## Chat-Memory Integration

### Memory Search and Filtering Pipeline

Memories retrieved via `SearchHandler` undergo filtering before being formatted into the prompt. [src/memos/api/handlers/chat_handler.py:139-166]()

Title: Memory Processing Pipeline
```mermaid
flowchart LR
    ChatReq["Chat Request"]
    SearchReq["APISearchRequest"]
    SearchHandler["SearchHandler"]
    RawMems["Raw Memories"]
    
    DropOuter["Drop OuterMemory<br/>(for non-playground)"]
    ThresholdFilter["_filter_memories_by_threshold<br/>(default: 0.5)"]
    
    FilteredMems["Filtered Memories"]
    PromptBuilder["_build_system_prompt"]
    
    ChatReq-->SearchReq
    SearchReq-->SearchHandler
    SearchHandler-->RawMems
    RawMems-->DropOuter
    DropOuter-->ThresholdFilter
    ThresholdFilter-->FilteredMems
    FilteredMems-->PromptBuilder
```

**Memory Threshold Filtering**
The `_filter_memories_by_threshold` method ensures a baseline number of memories (default 10) while respecting quality thresholds (default 0.5). [src/memos/api/handlers/chat_handler.py:1078-1109]()

Sources: [src/memos/api/handlers/chat_handler.py:1078-1109](), [src/memos/api/handlers/chat_handler.py:139-166]()

### Memory Addition After Response

Conversations are added to memory asynchronously to minimize latency. [src/memos/api/handlers/chat_handler.py:206-221]()

Title: Async Memory Addition Flow
```mermaid
sequenceDiagram
    participant ChatHandler
    participant AddHandler as "AddHandler"
    participant MemReader as "MemReader"
    participant MemScheduler as "MemScheduler"
    participant GraphDB as "GraphDB"
    
    ChatHandler->>ChatHandler: Check add_message_on_answer
    
    alt add_message_on_answer == true
        ChatHandler->>AddHandler: _start_add_to_memory
        Note over ChatHandler,AddHandler: user_id, writable_cube_ids<br/>session_id, query, response<br/>async_mode="async"
        
        AddHandler->>MemReader: get_memory(mode="fast")
        MemReader-->>AddHandler: TextualMemoryItem[]
        
        AddHandler->>GraphDB: add_nodes_batch()
        GraphDB-->>AddHandler: mem_ids
        
        AddHandler->>MemScheduler: submit_messages(MEM_READ_TASK)
        Note over AddHandler,MemScheduler: Background: Fine extraction<br/>via ScheduleTaskQueue
    end
```

Sources: [src/memos/api/handlers/chat_handler.py:206-221](), [src/memos/api/handlers/chat_handler.py:379-398]()

## System Prompt Construction

The `_build_system_prompt` method assembles the prompt context for the LLM. [src/memos/api/handlers/chat_handler.py:1111-1151]()

**Construction Steps:**
1.  **Language Detection**: Uses `detect_lang(query)` to determine `"zh"` or `"en"`. [src/memos/api/handlers/chat_handler.py:1122-1122]()
2.  **Base Prompt Selection**: Calls `get_memos_prompt`. [src/memos/api/handlers/chat_handler.py:1124-1126]()
3.  **Memory Formatting**: Converts memories to citation-ready format. [src/memos/api/handlers/chat_handler.py:1129-1133]()
4.  **Preference Injection**: Appends preference string if provided. [src/memos/api/handlers/chat_handler.py:1135-1138]()

Memories are formatted with sequential IDs and metadata to facilitate LLM citation, governed by the `MEMOS_PRODUCT_BASE_PROMPT` which enforces a Four-Step Memory Verification protocol (Source, Attribution, Relevance, Freshness). [src/memos/templates/mos_prompts.py:65-106]()

Sources: [src/memos/api/handlers/chat_handler.py:1111-1151](), [src/memos/templates/mos_prompts.py:65-106]()

## Scheduler Integration

The `ChatHandler` interacts with the `GeneralScheduler` to track system activity and trigger background memory processing. [src/memos/api/handlers/chat_handler.py:100-102]()

| Task Label | Code Entity | Trigger Point | Purpose |
| :--- | :--- | :--- | :--- |
| `QUERY_TASK_LABEL` | `ScheduleMessageItem` | Search phase | Logs user intent. [src/memos/api/handlers/chat_handler.py:285-290]() |
| `ANSWER_TASK_LABEL` | `ScheduleMessageItem` | Post-generation | Logs AI response. [src/memos/api/handlers/chat_handler.py:231-235]() |
| `MEM_READ_TASK_LABEL` | `ScheduleMessageItem` | Addition phase | Triggers deep memory extraction. [src/memos/api/handlers/chat_handler.py:379-398]() |

Sources: [src/memos/api/handlers/chat_handler.py:100-102](), [src/memos/mem_scheduler/schemas/task_schemas.py:40-42]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



The Prompt System is the core component responsible for constructing system prompts that guide LLM behavior in MemOS chat interactions and memory processing. It provides multilingual prompt templates, memory verification protocols, citation formatting rules, and specialized prompts for tasks including Chain-of-Thought (CoT) decomposition, memory extraction, and internet search integration. This system ensures consistent, hallucination-resistant responses with proper memory attribution.

For information about how these prompts are used during chat interactions, see [9.1 Chat Handler and Flow](). For internet search integration that produces `OuterMemory` content, see [9.3 Internet Search Integration]().

---

## Prompt Template Architecture

The prompt system is built around a hierarchical template structure with base prompts, enhancement prompts, and specialized task prompts. All prompts support bilingual operation (English and Chinese).

### Core Prompt Structure

```mermaid
graph TB
    subgraph "Prompt Template Hierarchy"
        BasePrompt["MEMOS_PRODUCT_BASE_PROMPT<br/>System identity, capabilities, limits"]
        EnhancePrompt["MEMOS_PRODUCT_ENHANCE_PROMPT<br/>Memory selection, response style"]
        BasePromptZH["MEMOS_PRODUCT_BASE_PROMPT_ZH<br/>Chinese variant"]
    end
    
    subgraph "Specialized Prompts"
        COTPrompt["COT_DECOMPOSE_PROMPT<br/>Complex query decomposition"]
        SynthesisPrompt["SYNTHESIS_PROMPT<br/>Multi-source synthesis"]
        TaskParse["TASK_PARSE_PROMPT<br/>Goal extraction"]
        FurtherSuggestion["FURTHER_SUGGESTION_PROMPT<br/>Follow-up generation"]
        ExtractionPrompt["SIMPLE_STRUCT_MEM_READER_PROMPT<br/>Memory extraction"]
    end
    
    subgraph "Prompt Assembly"
        GetMemosPrompt["get_memos_prompt(date, tone, verbosity, mode, lang)"]
        BuildSystemPrompt["_build_system_prompt(query, memories, pref_string)"]
    end
    
    BasePrompt --> GetMemosPrompt
    EnhancePrompt --> GetMemosPrompt
    BasePromptZH --> GetMemosPrompt
    
    GetMemosPrompt --> BuildSystemPrompt
    
    COTPrompt -.used by.-> ChatHandler["ChatHandler"]
    SynthesisPrompt -.used by.-> ChatHandler
    TaskParse -.used by.-> BochaAISearchRetriever["BochaAISearchRetriever"]
    FurtherSuggestion -.used by.-> ChatHandler
    ExtractionPrompt -.used by.-> SimpleStructMemReader["SimpleStructMemReader"]
    
    BuildSystemPrompt --> ChatHandler
```

**Sources:** [src/memos/templates/mos_prompts.py:65-103](), [src/memos/api/handlers/chat_handler.py:161-167](), [src/memos/templates/mos_prompts.py:44-47](), [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33](), [src/memos/mem_reader/simple_struct.py:89-102]()

---

## Memory Extraction Prompts

Memory extraction relies on structured prompts to transform raw conversations or documents into `TextualMemoryItem` objects.

### SimpleStructMemReader Prompts
The `SimpleStructMemReader` uses a dictionary mapping (`PROMPT_DICT`) to select the appropriate extraction prompt based on the content type and language.

| Prompt Type | English Key | Chinese Key | Purpose |
|-------------|-------------|-------------|---------|
| **Chat** | `SIMPLE_STRUCT_MEM_READER_PROMPT` | `..._ZH` | Extracts user-centric memories from dialogues. |
| **Document** | `SIMPLE_STRUCT_DOC_READER_PROMPT` | `..._ZH` | Extracts facts from static text files. |
| **General String** | `GENERAL_STRUCT_STRING_READER_PROMPT` | `..._ZH` | Generic extraction for short strings. |
| **Custom Tags** | `CUSTOM_TAGS_INSTRUCTION` | `..._ZH` | Injects user-defined tagging logic. |

**Key Extraction Logic:**
- **Third-Person Perspective:** The extractor is instructed to refer to the user as "The user" or by name, avoiding "I" or "me" [src/memos/templates/mem_reader_prompts.py:14-16]().
- **Temporal Resolution:** Prompts require converting relative time (e.g., "yesterday") into absolute dates using message timestamps [src/memos/templates/mem_reader_prompts.py:7-10]().
- **JSON Output:** The LLM must return a specific schema containing `memory list` (with `key`, `memory_type`, `value`, `tags`) and a `summary` [src/memos/templates/mem_reader_prompts.py:23-36]().

**Sources:** [src/memos/mem_reader/simple_struct.py:89-102](), [src/memos/templates/mem_reader_prompts.py:1-111](), [src/memos/templates/mem_reader_prompts.py:113-143]()

---

## Four-Step Memory Verification Protocol

The **Four-Step Memory Verification Protocol**, defined in `MEMOS_PRODUCT_BASE_PROMPT`, is the primary defense against hallucinations and misattribution.

### Verification Flow

```mermaid
graph TD
    MemoryInput["Candidate Memory<br/>(TextualMemoryItem)"]
    
    Step1["Step 1: Source Verification<br/>User Direct Input vs AI Inference"]
    Step2["Step 2: Attribution Check<br/>User vs Third Party subject"]
    Step3["Step 3: Relevance Check<br/>Direct query match vs keyword overlap"]
    Step4["Step 4: Freshness Check<br/>Current intent vs past memories"]
    
    Discard["DISCARD MEMORY"]
    UseMemory["USE MEMORY<br/>in response generation"]
    
    MemoryInput --> Step1
    Step1 -->|"Fails: tagged [assistant观点], [summary]"| Discard
    Step1 -->|Passes| Step2
    Step2 -->|"Fails: third-party traits attributed to user"| Discard
    Step2 -->|Passes| Step3
    Step3 -->|"Fails: keyword match in wrong context"| Discard
    Step3 -->|Passes| Step4
    Step4 -->|"Fails: conflicts with current user query"| Discard
    Step4 -->|"Passes: all checks"| UseMemory
```

### Verification Rules Matrix

| Step | Principle | Implementation Detail |
|------|-----------|-----------------------|
| **1. Source** | Direct user input > AI summary | Discard content tagged as `[assistant观点]` or `[summary]`. AI summaries have lower authority. |
| **2. Attribution** | Verify the subject | Never attribute third-party traits, preferences, or attributes to the User. |
| **3. Relevance** | Contextual alignment | Ignore keyword matches that appear in a different context. |
| **4. Freshness** | Current intent is supreme | The current query is the supreme Source of Truth and always takes precedence over past memories. |

**Sources:** [src/memos/templates/mos_prompts.py:83-103]()

---

## Task Parsing and Internet Retrieval

When internet search is enabled, the system uses the `TASK_PARSE_PROMPT` to analyze the user's intent before executing searches via `BochaAISearchAPI` or `XinyuSearchAPI`.

### Task Parsing Structure
The `TASK_PARSE_PROMPT` extracts the following from the query and context:
1.  **Keys**: High-level keywords for search [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:4]().
2.  **Goal Type**: Categorized as `retrieval`, `qa`, or `generation` [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:6]().
3.  **Internet Search Flag**: A boolean determining if external knowledge is required [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:8]().
4.  **Semantic Expansions**: 2-5 rephrasings of the task to improve embedding search coverage [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:9]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33](), [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:164-176](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:201-213]()

---

## Code Entity to Prompt Space Mapping

The following diagram bridges the code implementation classes to the specific prompts they manage and utilize.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CH["ChatHandler"]
        SSMR["SimpleStructMemReader"]
        BASR["BochaAISearchRetriever"]
        LLMF["LLMFactory"]
    end

    subgraph "Prompt Space"
        MPBP["MEMOS_PRODUCT_BASE_PROMPT"]
        SSMRP["SIMPLE_STRUCT_MEM_READER_PROMPT"]
        TPP["TASK_PARSE_PROMPT"]
        CDP["COT_DECOMPOSE_PROMPT"]
        SP["SYNTHESIS_PROMPT"]
    end

    CH -->|Uses| MPBP
    CH -->|Uses| CDP
    CH -->|Uses| SP
    SSMR -->|Uses| SSMRP
    BASR -->|Uses| TPP
    LLMF -->|Executes Prompts| CH
    LLMF -->|Executes Prompts| SSMR
```

**Sources:** [src/memos/api/handlers/chat_handler.py:51-97](), [src/memos/mem_reader/simple_struct.py:167-203](), [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-163](), [src/memos/templates/mos_prompts.py:1-63]()

---

# Page: Internet Search Integration

# Internet Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)

</details>



This document describes the Internet Search Integration system in MemOS, which enables retrieval of external information from web search APIs to augment the memory system with real-time internet knowledge. This system converts internet search results into `TextualMemoryItem` objects tagged as `OuterMemory` for seamless integration with internal memories.

For information about the broader search and retrieval system across all memory types, see **6.3 Memory Search and Retrieval**. For details on how internet search results are used within chat flows, see **9.1 Chat Handler and Flow**.

## Architecture Overview

The Internet Search Integration system provides a pluggable architecture for incorporating external web search results into the MemOS memory system. Search results are converted into `TextualMemoryItem` objects with specialized metadata that distinguishes them as external knowledge.

Title: Internet Search Integration Data Flow
```mermaid
graph TB
    subgraph "Chat/Search Layer"
        ChatHandler["ChatHandler"]
        SearchHandler["SearchHandler"]
    end
    
    subgraph "Search Orchestration"
        Searcher["Searcher"]
        TaskGoalParser["TASK_PARSE_PROMPT"]
        ParsedGoal["ParsedGoal<br/>{keys, tags, internet_search}"]
    end
    
    subgraph "Internet Retriever Backends"
        BochaRetriever["BochaAISearchRetriever"]
        XinyuRetriever["XinyuSearchRetriever"]
        GoogleRetriever["InternetGoogleRetriever"]
        TavilyRetriever["InternetTavilyRetriever"]
        
        BochaAPI["BochaAISearchAPI"]
        XinyuAPI["XinyuSearchAPI"]
        GoogleAPI["GoogleCustomSearchAPI"]
    end
    
    subgraph "Processing Pipeline"
        ThreadPool["ContextThreadPoolExecutor<br/>max_workers=8"]
        ProcessResult["_process_result()"]
        ContentReader["BaseMemReader"]
        Embedder["BaseEmbedder"]
    end
    
    subgraph "Memory Layer"
        OuterMemoryItem["TextualMemoryItem<br/>metadata.memory_type='OuterMemory'"]
        InternetInfo["internet_info<br/>{title, url, site_name}"]
        TreeTextMemory["TreeTextMemory"]
    end
    
    ChatHandler --> SearchHandler
    SearchHandler --> Searcher
    Searcher --> TaskGoalParser
    TaskGoalParser --> ParsedGoal
    
    ParsedGoal --> |"internet_search=True"| BochaRetriever
    ParsedGoal --> |"internet_search=True"| XinyuRetriever
    ParsedGoal --> |"internet_search=True"| GoogleRetriever
    ParsedGoal --> |"internet_search=True"| TavilyRetriever
    
    BochaRetriever --> BochaAPI
    XinyuRetriever --> XinyuAPI
    GoogleRetriever --> GoogleAPI
    
    BochaAPI --> ThreadPool
    XinyuAPI --> ThreadPool
    
    ThreadPool --> ProcessResult
    ProcessResult --> ContentReader
    ProcessResult --> Embedder
    
    ProcessResult --> OuterMemoryItem
    OuterMemoryItem --> InternetInfo
    OuterMemoryItem --> TreeTextMemory
```

**Sources:** `[src/memos/api/handlers/chat_handler.py:121-136]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:27-130]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:25-112]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:17-104]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:20-26]()`

## Search Backend Implementations

MemOS supports multiple internet search backends through a unified retriever interface. Each backend converts external search results into `TextualMemoryItem` objects.

### BochaAI Search Backend

The BochaAI backend provides two search modes: Web Search and AI Search. It is implemented in `BochaAISearchRetriever` `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-132]()`.

Title: BochaAI Search Implementation
```mermaid
graph LR
    subgraph "BochaAI API Client"
        BochaAPI["BochaAISearchAPI"]
        WebURL["web_url: v1/web-search"]
        AIURL["ai_url: v1/ai-search"]
    end
    
    subgraph "Search Methods"
        SearchWeb["search_web()"]
        SearchAI["search_ai()"]
    end
    
    subgraph "Response Processing"
        ParseMessages["Parse messages[]<br/>type=source"]
        ParseWebPages["Parse webPages.value[]"]
    end
    
    subgraph "BochaAISearchRetriever"
        RetrieveInternet["retrieve_from_internet()"]
        ProcessResult["_process_result()"]
        ConvertItems["_convert_to_mem_items()"]
    end
    
    BochaAPI --> WebURL
    BochaAPI --> AIURL
    
    WebURL --> SearchWeb
    AIURL --> SearchAI
    
    SearchWeb --> ParseWebPages
    SearchAI --> ParseMessages
    
    RetrieveInternet --> SearchAI
    SearchAI --> ProcessResult
    ProcessResult --> ConvertItems
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:27-130]()`

#### BochaAISearchAPI Class

The `BochaAISearchAPI` class handles HTTP communication with BochaAI's search endpoints.

| Component | Description |
|-----------|-------------|
| **Initialization** | Requires `api_key` and optional `max_results` (default: 20) `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:30-47]()` |
| **Web Search Endpoint** | `https://api.bochaai.com/v1/web-search` `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:41]()` |
| **AI Search Endpoint** | `https://api.bochaai.com/v1/ai-search` `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:42]()` |
| **Max Results** | Limited to 50 by BochaAI `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:59]()` |

**Key Methods:**

- `search_web(query, summary=True, freshness="noLimit", max_results=None)` - Performs web search with optional summary generation `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:49-70]()`
- `search_ai(query, answer=False, stream=False, freshness="noLimit", max_results=None)` - Performs AI-enhanced search `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:72-100]()`
- `_post(url, body)` - Internal method that handles response parsing for both message-based (AI Search) and value-based (Web Search) response formats `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:102-129]()`

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:27-130]()`

### Xinyu Search Backend

The Xinyu backend provides search through multiple Chinese search engines (Baidu, Bing, Sogou) via the `XinyuSearchRetriever` `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-114]()`.

Title: Xinyu Search Implementation
```mermaid
graph LR
    subgraph "Xinyu API Configuration"
        XinyuAPI["XinyuSearchAPI"]
        ConfigURL["config['url']"]
        Headers["headers<br/>token: access_key"]
    end
    
    subgraph "Search Configuration"
        SearchType["search_type: ['online']"]
        OnlineSearch["online_search"]
        Engines["baidu_field, bing_field, sogou_field"]
    end
    
    subgraph "XinyuSearchRetriever"
        RetrieveInternet["retrieve_from_internet()"]
        ProcessResult["_process_result()"]
        ExtractTags["_extract_tags()"]
        ExtractEntities["_extract_entities()"]
    end
    
    XinyuAPI --> ConfigURL
    XinyuAPI --> Headers
    
    ConfigURL --> SearchType
    SearchType --> OnlineSearch
    OnlineSearch --> Engines
    
    Engines --> RetrieveInternet
    RetrieveInternet --> ProcessResult
    ProcessResult --> ExtractTags
    ProcessResult --> ExtractEntities
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:25-112]()`

#### XinyuSearchAPI Class

The `XinyuSearchAPI` class interfaces with Xinyu's multi-engine search service.

**Configuration:**
- Requires `access_key`, `search_engine_id` (POST URL), and optional `max_results` `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:28-37]()`
- Uses token-based authentication in request headers `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:42-49]()`

**Search Request Body Structure:**
```json
{
  "search_type": ["online"],
  "online_search": {
    "max_entries": max_results,
    "cache_switch": false,
    "baidu_field": {"switch": false, "mode": "relevance", "type": "page"},
    "bing_field": {"switch": true, "mode": "relevance", "type": "page"},
    "sogou_field": {"switch": false, "mode": "relevance", "type": "page"}
  },
  "request_id": "memos<uuid>",
  "queries": query
}
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:84-111]()`

## Task Goal Parsing

Before executing internet search, the system parses the user's query to determine if external knowledge is needed and to optimize the search.

Title: Task Goal Parsing Logic
```mermaid
graph TB
    subgraph "Input Context"
        UserQuery["User Query"]
        Conversation["Former Conversation"]
        MemoryContext["Memory Context"]
    end
    
    subgraph "TaskGoalParser"
        ParsePrompt["TASK_PARSE_PROMPT"]
    end
    
    subgraph "ParsedGoal Output"
        Keys["keys: []"]
        Tags["tags: []"]
        GoalType["goal_type"]
        RephrasedQuery["rephrased_instruction"]
        InternetFlag["internet_search"]
        SemanticExpansions["memories: []"]
    end
    
    subgraph "Decision Flow"
        CheckFlag{"internet_search<br/>= true?"}
        TriggerSearch["Trigger Internet Retrieval"]
        SkipSearch["Use Internal Memories Only"]
    end
    
    UserQuery --> ParsePrompt
    Conversation --> ParsePrompt
    MemoryContext --> ParsePrompt
    
    ParsePrompt --> Keys
    ParsePrompt --> Tags
    ParsePrompt --> GoalType
    ParsePrompt --> RephrasedQuery
    ParsePrompt --> InternetFlag
    ParsePrompt --> SemanticExpansions
    
    InternetFlag --> CheckFlag
    CheckFlag --> |"Yes"| TriggerSearch
    CheckFlag --> |"No"| SkipSearch
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:1-33]()`

### TASK_PARSE_PROMPT Structure

The `TASK_PARSE_PROMPT` in `utils.py` `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33]()` instructs the LLM to extract structured information for optimized search:

| Field | Type | Purpose |
|-------|------|---------|
| `keys` | `list[str]` | High-level keywords directly relevant to the task `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:4]()` |
| `tags` | `list[str]` | Thematic tags for categorization `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:5]()` |
| `goal_type` | `str` | One of: `retrieval`, `qa`, `generation` `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:6]()` |
| `rephrased_instruction` | `str` | Context-aware rephrasing; empty if original is clear `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:7]()` |
| `internet_search` | `bool` | `true` if objective facts or external knowledge needed `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:8]()` |
| `memories` | `list[str]` | 2-5 semantic expansions for improved embedding coverage `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:9]()` |

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/utils.py:2-33]()`

## Memory Item Conversion

Internet search results are converted into `TextualMemoryItem` objects with specialized metadata to distinguish them as external knowledge.

### TextualMemoryItem Structure for OuterMemory

The metadata for internet results often uses `TreeNodeTextualMemoryMetadata` `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:166-184]()`.

Title: Internet Memory Entity Mapping
```mermaid
graph TB
    subgraph "Code Entity: TextualMemoryItem"
        Memory["memory: str"]
        Metadata["metadata: TreeNodeTextualMemoryMetadata"]
    end
    
    subgraph "Metadata Attributes"
        MemoryType["memory_type='OuterMemory'"]
        Source["source='web'"]
        Sources["sources: list[SourceMessage]"]
        InternetInfo["internet_info: dict"]
    end
    
    Memory --> Metadata
    Metadata --> MemoryType
    Metadata --> Source
    Metadata --> Sources
    Metadata --> InternetInfo
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:166-184]()`, `[src/memos/memories/textual/item.py:17-21]()`

### Fast Mode vs Fine Mode Processing

| Aspect | Fast Mode | Fine Mode |
|--------|-----------|-----------|
| **Processing** | Single memory item per search result | Multiple chunked memory items via `BaseMemReader` |
| **Memory Content** | Summary only with title and timestamp | Full content split into chunks |
| **Use Case** | Quick retrieval, reduced token usage | Detailed analysis, comprehensive coverage |

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:330-387]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:351-419]()`

### Parallel Processing

Both retrievers use `ContextThreadPoolExecutor` with 8 workers to process search results in parallel `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:314-327]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:158-173]()`.

```python
with ContextThreadPoolExecutor(max_workers=8) as executor:
    futures = [
        executor.submit(self._process_result, result, query, parsed_goal, info, mode=mode)
        for result in search_results
    ]
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:314-327]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:158-173]()`

## Tag and Metadata Extraction

Both retrievers extract tags and metadata to enhance memory searchability and organization.

### Tag Extraction Strategy

Both backends use keyword-based categorization with predefined category mappings such as economy, politics, technology, sports, etc. `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:164-270]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:201-307]()`.

**Additional Tags:**
- Source identifier: `bocha_search` `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:180]()` or `xinyu_search` `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:217]()`
- Content type: `news` `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:181]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:218]()`

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:164-270]()`, `[src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:201-307]()`

## Integration with Search and Chat Handlers

Internet search integrates into the chat and search flows through the `ChatHandler` `[src/memos/api/handlers/chat_handler.py:51-51]()`.

### OuterMemory Filtering in Chat Handlers

Internet memories are explicitly filtered from the main memory context in standard chat to prioritize personal knowledge `[src/memos/api/handlers/chat_handler.py:145-150]()`.

```python
# Drop internet memories forced
memories_list = [
    mem
    for mem in memories_list
    if mem.get("metadata", {}).get("memory_type") != "OuterMemory"
]
```

**Sources:** `[src/memos/api/handlers/chat_handler.py:145-150]()`

### Prompt System Integration

The MemOS prompt system includes specific instructions for handling OuterMemory `[src/memos/templates/mos_prompts.py:75-81]()`.

**From MEMOS_PRODUCT_BASE_PROMPT:**
- You may use ONLY two knowledge sources: (1) PersonalMemory / Plaintext Memory retrieved by the system; (2) OuterMemory from internet retrieval (if provided).
- You CANNOT call external tools, code execution, plugins, or perform actions beyond text reasoning and the given memories.

**Sources:** `[src/memos/templates/mos_prompts.py:75-81]()`

## Configuration

Internet search integration is configured through the `InternetRetrieverConfigFactory` `[src/memos/configs/internet_retriever.py:83-83]()` and `InternetRetrieverFactory` `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-17]()`.

### Configuration Structure

The system supports multiple backends: `google`, `bing`, `xinyu`, `bocha`, and `tavily` `[src/memos/configs/internet_retriever.py:93-99]()`.

```python
# Factory mapping for retrievers in InternetRetrieverFactory
backend_to_class: ClassVar[dict[str, Any]] = {
    "google": InternetGoogleRetriever,
    "bing": InternetGoogleRetriever,  # TODO: Implement BingRetriever
    "xinyu": XinyuSearchRetriever,
    "bocha": BochaAISearchRetriever,
    "tavily": InternetTavilyRetriever,
}
```

**Sources:** `[src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:19-26]()`, `[src/memos/configs/internet_retriever.py:93-99]()`

### Pro Mode Activation

Users can enable internet search capabilities in their cube configuration by setting the backend in the `internet_retriever` section `[src/memos/templates/mos_prompts.py:33-40]()`.

**Sources:** `[src/memos/templates/mos_prompts.py:26-50]()`

---

# Page: Playground and Advanced Modes

# Playground and Advanced Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [examples/mem_agent/deepsearch_example.py](examples/mem_agent/deepsearch_example.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/configs/mem_agent.py](src/memos/configs/mem_agent.py)
- [src/memos/mem_agent/base.py](src/memos/mem_agent/base.py)
- [src/memos/mem_agent/deepsearch_agent.py](src/memos/mem_agent/deepsearch_agent.py)
- [src/memos/mem_agent/factory.py](src/memos/mem_agent/factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/templates/mem_agent_prompts.py](src/memos/templates/mem_agent_prompts.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)
- [tests/api/test_server_router.py](tests/api/test_server_router.py)
- [tests/mem_agent/test_deepsearch_agent.py](tests/mem_agent/test_deepsearch_agent.py)

</details>



This page documents the advanced interaction modes in MemOS, including Playground mode, Deep Search, and specialized business access. These modes extend the basic chat functionality with iterative search strategies, multi-agent orchestration, and enhanced response protocols designed for production environments and complex knowledge discovery.

For basic chat operations, see [9.1 Chat Handler and Flow](). For prompt engineering details, see [9.2 Prompt System]().

---

## Overview

MemOS provides several advanced chat interaction modes beyond standard RAG:

| Mode | Core Logic | Use Case | Key Features |
|------|------------|----------|--------------|
| **Playground** | `handle_chat_stream_playground` | Interactive Web Dashboard | Two-stage search, goal parsing, SSE streaming, and performance metrics. |
| **Deep Search** | `DeepSearchMemAgent` | Complex Knowledge Discovery | Multi-agent iterative refinement, reflection, and information sufficiency analysis. |
| **Business User** | `handle_chat_stream_for_business_user` | API-Gated Production | Configurable search bypass, business key validation, and optimized latency. |
| **Suggestions** | `handle_get_suggestion_queries` | Engagement & Continuity | LLM-generated follow-up questions based on recent memories or dialogue. |

Sources: [src/memos/api/handlers/chat_handler.py:422-870](), [src/memos/mem_agent/deepsearch_agent.py:121-160](), [src/memos/api/handlers/suggestion_handler.py:62-127]()

---

## Playground Mode Architecture

Playground mode implements a dual-pass search algorithm designed to provide immediate feedback while performing comprehensive background retrieval. It is triggered by the `ChatPlaygroundRequest` model [src/memos/api/product_models.py:28-28]().

### Request Flow and Search Stages

```mermaid
sequenceDiagram
    participant Client as "Web Dashboard"
    participant Handler as "ChatHandler"
    participant Parser as "TaskGoalParser"
    participant Searcher as "SearchHandler"
    participant LLM as "Chat LLM"

    Client->>Handler: "POST /chat/playground"
    
    rect rgb(240, 240, 240)
        Note over Handler,Searcher: "Stage 1: Fast Recall"
        Handler->>Searcher: "handle_search_memories(mode='fast', top_k=20)"
        Searcher-->>Handler: "first_memories"
        Handler->>Client: "SSE: type='reference' (Top 5)"
        Handler->>Client: "SSE: type='pref_md_string'"
    end
    
    rect rgb(240, 240, 240)
        Note over Handler,Parser: "Goal Analysis"
        Handler->>Parser: "parse(query, history)"
        Parser-->>Handler: "ParsedGoal (rephrased, internet_search: bool)"
    end
    
    rect rgb(240, 240, 240)
        Note over Handler,Searcher: "Stage 2: Deep Search"
        Handler->>Searcher: "handle_search_memories(top_k=100, internet=True)"
        Searcher-->>Handler: "second_memories + internet_results"
        Handler->>Handler: "_dedup_and_supplement_memories()"
        Handler->>Client: "SSE: type='reference' (Supplemented)"
    end
    
    Handler->>LLM: "generate_stream(enhanced_prompt)"
    LLM-->>Handler: "stream chunks"
    Handler->>Client: "SSE: type='text' / 'reasoning'"
    
    Handler->>Client: "SSE: type='suggestion' + type='time'"
```

Sources: [src/memos/api/handlers/chat_handler.py:422-772](), [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:1-33]()

### Task Goal Parsing
The system uses `TASK_PARSE_PROMPT` to transform a user's raw input into structured search instructions. It extracts:
- **Keys/Tags**: For thematic categorization [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:26-27]().
- **Rephrased Instruction**: A standalone version of the query incorporating conversation context [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:29]().
- **Internet Search**: A boolean flag indicating if objective external facts are required [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:30]().
- **Memories**: 2–5 semantic expansions for improved embedding coverage [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:31]().

Sources: [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:1-33]()

---

## Deep Search Agent

The `DeepSearchMemAgent` is a sophisticated orchestrator that goes beyond two-stage search by implementing an iterative "Search-Reflect-Refine" loop [src/memos/mem_agent/deepsearch_agent.py:176-210]().

### Multi-Agent Orchestration

```mermaid
graph TD
    subgraph "DeepSearchMemAgent"
        Query["User Query"] --> Rewriter["QueryRewriter"]
        Rewriter --> Loop{"Search Loop<br/>(max_iterations=3)"}
        
        Loop --> Search["_perform_memory_search<br/>(TreeTextMemory)"]
        Search --> Reflector["ReflectionAgent"]
        
        Reflector -->|status: missing_info| Refine["Refine Query<br/>(new_search_query)"]
        Refine --> Loop
        
        Reflector -->|status: sufficient| Synthesizer["_generate_final_answer"]
        Loop -->|Max Iterations| Synthesizer
    end
    
    Synthesizer --> Output["Comprehensive Answer"]
```

### Component Roles
1. **QueryRewriter**: Uses `QUERY_REWRITE_PROMPT` to make queries independent of conversation context [src/memos/mem_agent/deepsearch_agent.py:53-74]().
2. **ReflectionAgent**: Analyzes retrieved context using `REFLECTION_PROMPT`. It determines if the information is `sufficient`, `missing_info`, or `needs_raw` content [src/memos/mem_agent/deepsearch_agent.py:82-119]().
3. **JSONResponseParser**: An internal utility that handles LLM output cleaning and fallback parsing for JSON blocks [src/memos/mem_agent/deepsearch_agent.py:32-51]().

Sources: [src/memos/mem_agent/deepsearch_agent.py:121-160](), [src/memos/templates/mem_agent_prompts.py:1-46]()

---

## Internet Search Integration

When the system determines a need for external knowledge (either via `ParsedGoal` or manual request), it utilizes specialized retrievers managed by the `InternetRetrieverFactory` [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:17-26]().

### Retriever Comparison

| Retriever | Class | Core Functionality |
|-----------|-------|--------------------|
| **BochaAI** | `BochaAISearchRetriever` | Supports `search_web` and `search_ai`. Includes keyword extraction using `jieba.analyse.TextRank` [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-162](). |
| **Xinyu** | `XinyuSearchRetriever` | Provides multi-engine support (Baidu, Bing) and detailed result parsing [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-136](). |
| **Google** | `InternetGoogleRetriever` | Standard Google Custom Search Engine (CSE) integration [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py:107-132](). |
| **Tavily** | `InternetTavilyRetriever` | AI-optimized search with optional generated answers [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:12-25](). |

### Data Flow for OuterMemory
Internet results are transformed into `TextualMemoryItem` objects with `memory_type: "OuterMemory"`.
1. **Retrieval**: Fetches results via API calls like `search_web` or `search_ai` [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:49-101]().
2. **Processing**: Uses `ContextThreadPoolExecutor` for concurrent processing and reading of search results [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:158-168]().
3. **Formatting**: Content is filtered separately in `handle_chat_complete` to distinguish it from personal memories during LLM generation [src/memos/api/handlers/chat_handler.py:149-153]().

Sources: [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:49-101](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:84-112](), [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py:20-26]()

---

## Suggestions and Engagement

The `suggestion_handler` maintains conversation continuity by generating relevant follow-up queries based on the `SuggestionResponse` model [src/memos/api/product_models.py:20-20]().

### Generation Logic
- **Memory-Based**: If no recent dialogue exists, it searches the `naive_mem_cube.text_mem` for the user's "recently memories" and uses `SUGGESTION_QUERY_PROMPT` to generate topics [src/memos/api/handlers/suggestion_handler.py:93-112]().
- **Dialogue-Based**: If chat history is present, it uses `FURTHER_SUGGESTION_PROMPT` to analyze the last two messages and propose logical next questions [src/memos/api/handlers/suggestion_handler.py:26-59]().

Sources: [src/memos/api/handlers/suggestion_handler.py:62-127](), [src/memos/templates/mos_prompts.py:45-47]()

---

## Business User Mode

Designed for high-throughput API integrations, Business User mode emphasizes performance and security via the `ChatBusinessRequest` [src/memos/api/product_models.py:27-27]().

### Key Characteristics
- **Key Validation**: Checks the `business_key` against an allowed list defined in environment variables (`BUSINESS_CHAT_KEYS`) [src/memos/api/handlers/chat_handler.py:781-791]().
- **Latency Optimization**: Allows skipping memory search via the `need_search` flag. If `False`, the system bypasses the retrieval pipeline entirely [src/memos/api/handlers/chat_handler.py:798-810]().
- **Simplified Response**: Focused purely on the answer payload and reasoning without extra dashboard metadata [src/memos/api/handlers/chat_handler.py:815-850]().

Sources: [src/memos/api/handlers/chat_handler.py:774-870](), [src/memos/api/product_models.py:27-30]()

---

# Page: Dream System

# Dream System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/dream/plugin.py](src/memos/dream/plugin.py)
- [src/memos/dream/search.py](src/memos/dream/search.py)
- [src/memos/plugins/base.py](src/memos/plugins/base.py)
- [src/memos/plugins/component_bootstrap.py](src/memos/plugins/component_bootstrap.py)
- [src/memos/plugins/hook_defs.py](src/memos/plugins/hook_defs.py)
- [src/memos/plugins/manager.py](src/memos/plugins/manager.py)
- [tests/dream/test_context_recall.py](tests/dream/test_context_recall.py)
- [tests/plugins/test_plugin_component_init.py](tests/plugins/test_plugin_component_init.py)

</details>



The **Dream System** is the background memory consolidation and reflection engine of MemOS. Unlike standard synchronous processing, it is a motive-driven system that transforms raw interaction traces into structured long-term insights, "crystallized" skills, and periodic diary entries [src/memos/dream/plugin.py:36-43](). By decoupling these computationally expensive reasoning tasks from the main request-response cycle, MemOS enables the memory to "evolve" while maintaining high performance.

The system is implemented as the `CommunityDreamPlugin` [src/memos/dream/plugin.py:36]() and is orchestrated via the `MemScheduler` [src/memos/dream/plugin.py:92-115]().

## Consolidation Pipeline

The Dream system operates as a multi-stage pipeline, defined in `AbstractDreamPipeline` [src/memos/dream/plugin.py:56-63](). It moves memory from "Natural Language Space" (user inputs, chat logs) into "Code Entity Space" (structured graph nodes, vector embeddings, and specialized memory items).

### Pipeline Stages
1.  **Motive Formation (`MotiveFormation`)**: Identifies "why" a dream is worth having (e.g., unresolved goals, conflicting info, or repeated themes) [src/memos/dream/plugin.py:58]().
2.  **Recall (`DirectRecall`)**: Performs semantic retrieval across `UserMemory` and `LongTermMemory` to gather context surrounding the motive [src/memos/dream/plugin.py:59]().
3.  **Reasoning (`ConsolidationReasoning`)**: Uses LLMs to reconstruct problems and produce action items for the memory graph [src/memos/dream/plugin.py:60]().
4.  **Diary Generation (`StructuredDiarySummary`)**: Synthesizes the reasoning into human-readable "Dream Diaries" for explainability [src/memos/dream/plugin.py:61]().
5.  **Persistence (`DreamPersistence`)**: Executes operations against the storage backends and saves the generated diary [src/memos/dream/plugin.py:62]().

For a deep dive into the pipeline implementation and signal thresholds, see **[Dream Architecture and Pipeline](#10.1)**.

### Data Flow Diagram
The following diagram illustrates how the `DreamSignalStore` triggers the pipeline through the scheduler.

**Consolidation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / Chat Log"] -- "H.ADD_AFTER Hook" --> B["on_add_signal"]
        B -- "Accumulate IDs" --> C["DreamSignalStore"]
    end

    subgraph "Code Entity Space"
        C -- "Threshold Reached" --> D["AbstractDreamPipeline"]
        D --> E["MotiveFormation"]
        E --> F["ConsolidationReasoning"]
        F -- "DreamAction" --> G["DreamPersistence"]
        G -- "Write" --> H["BaseGraphDB"]
    end

    subgraph "Scheduler Layer"
        I["GeneralScheduler"] -- "trigger_single_hook" --> J["H.DREAM_EXECUTE"]
        J --> D
    end
```
**Sources:** [src/memos/dream/plugin.py:51-74](), [src/memos/plugins/hook_defs.py:174-185](), [src/memos/dream/signal_store.py:53]()

## Plugin and Hook Architecture

The Dream system is a modular plugin managed by the `PluginManager` [src/memos/plugins/manager.py:22](). It leverages the MemOS Hook system to intercept memory events without modifying core logic.

### Key Components
*   **Hooks**: Extension points like `H.DREAM_EXECUTE` (task execution) and `H.ADD_AFTER` (signal capture) [src/memos/plugins/hook_defs.py:64-95]().
*   **DreamSignalStore**: An in-memory accumulator that tracks memory IDs until a threshold is met to trigger a "dream" [src/memos/dream/plugin.py:53]().
*   **Routers**: Provides endpoints for manual triggers via `create_trigger_router` and diary queries via `create_diary_router` [src/memos/dream/plugin.py:83-84]().

For details on extending the system or registering custom hooks, see **[Dream Plugin and Hooks](#10.2)**.

### Plugin Interaction Diagram
This diagram shows how the `CommunityDreamPlugin` bridges the API layer to the background scheduler.

**Plugin Registration and Execution**
```mermaid
graph LR
    subgraph "API & Hook Space"
        R1["trigger_router"] -- "POST /dream/trigger" --> S1["submit_dream_task"]
        H1["H.ADD_AFTER"] -- "callback" --> P1["on_add_signal"]
    end

    subgraph "Plugin Entity"
        P["CommunityDreamPlugin"]
        PS["AbstractDreamPipeline"]
    end

    subgraph "Execution Space"
        SC["GeneralScheduler"] -- "dispatches" --> H2["H.DREAM_EXECUTE"]
        H2 -- "calls" --> P2["on_dream_execute"]
    end

    S1 --> P
    P1 --> P
    P --> PS
    P2 --> PS
```
**Sources:** [src/memos/dream/plugin.py:51-85](), [src/memos/plugins/hook_defs.py:174-185](), [src/memos/plugins/manager.py:147-165]()

## System Roles and Integration

The Dream System interacts with several core MemOS components to ensure data consistency and retrieval quality:

| Component | Role in Dream System | File Reference |
| :--- | :--- | :--- |
| `DreamSignalStore` | Buffers memory signals and determines when to trigger tasks. | [src/memos/dream/plugin.py:53]() |
| `DreamContextSearchExtension` | Merges "Context" nodes (dream results) into standard search results via `H.SEARCH_MEMORY_RESULTS`. | [src/memos/dream/search.py:29-45]() |
| `H.DREAM_EXECUTE` | The primary hook invoked by the scheduler to start the pipeline. | [src/memos/plugins/hook_defs.py:175-185]() |
| `DreamHeuristicEnricher` | Provides heuristic-based enrichment during the memory extraction phase. | [src/memos/dream/plugin.py:54]() |

**Sources:** [src/memos/dream/plugin.py:51-74](), [src/memos/dream/search.py:29-57](), [src/memos/plugins/hook_defs.py:115-122]()

---

# Page: Dream Architecture and Pipeline

# Dream Architecture and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/dream/plugin.py](src/memos/dream/plugin.py)
- [src/memos/dream/search.py](src/memos/dream/search.py)
- [src/memos/plugins/base.py](src/memos/plugins/base.py)
- [src/memos/plugins/component_bootstrap.py](src/memos/plugins/component_bootstrap.py)
- [src/memos/plugins/hook_defs.py](src/memos/plugins/hook_defs.py)
- [src/memos/plugins/manager.py](src/memos/plugins/manager.py)
- [tests/dream/test_context_recall.py](tests/dream/test_context_recall.py)
- [tests/plugins/test_plugin_component_init.py](tests/plugins/test_plugin_component_init.py)

</details>



The Dream system in MemOS is a motive-driven, offline memory consolidation system. Unlike simple batch summarization, it forms internal motives first, recalls heterogeneous memories around those motives, and persists the results as both **dream diaries** (explainable traces) and **dream memories** (affecting future behavior). It is implemented as a plugin that integrates with the core MemOS Hook system and scheduler [src/memos/dream/plugin.py:36-43]().

## AbstractDreamPipeline and Core Workflow

The `AbstractDreamPipeline` [src/memos/dream/plugin.py:56-63]() orchestrates the transformation of fragmented daytime interactions into structured insights. It treats "daytime failures" (e.g., a user being dissatisfied with fragmented answers) as signals to perform offline problem reframing.

### Data Flow and Execution Stages

The pipeline follows a multi-step process executed by specific strategy classes bound during the `CommunityDreamPlugin.on_load` lifecycle [src/memos/dream/plugin.py:51-63]():

1.  **Motive Formation (`MotiveFormation`)**: LLM-driven analysis of pending memories to identify cross-conversation patterns, unresolved tensions, or repeating themes. These are grouped into "motive clusters" [src/memos/dream/plugin.py:58-58]().
2.  **Direct Recall (`DirectRecall`)**: Semantic retrieval within `UserMemory` and `LongTermMemory` using the source memory embeddings to find related historical context [src/memos/dream/plugin.py:59-59]().
3.  **Consolidation Reasoning (`ConsolidationReasoning`)**: Deep reasoning where the LLM reconstructs the problem and produces `DreamAction` objects (e.g., `CREATE` for an `InsightMemory`) with associated rationale and confidence scores [src/memos/dream/plugin.py:60-60]().
4.  **Diary and Persistence**:
    *   **`StructuredDiarySummary`**: Wraps reasoning into human-readable diary entries [src/memos/dream/plugin.py:61-61]().
    *   **`DreamPersistence`**: Applies `DreamAction` operations to the GraphDB (creating/merging memories) and saves the diary [src/memos/dream/plugin.py:62-62]().

**Dream System Architecture Diagram**
```mermaid
graph TD
    subgraph "Trigger Space"
        ADD["ADD_AFTER Hook"]
        FINE["MEMORY_ITEMS_AFTER_FINE_EXTRACT Hook"]
        TS["DreamSignalStore"]
    end

    subgraph "Pipeline Space (AbstractDreamPipeline)"
        MF["MotiveFormation (Step 1)"]
        DR["DirectRecall (Step 2)"]
        CR["ConsolidationReasoning (Step 3)"]
        DP["DreamPersistence (Step 4)"]
    end

    subgraph "Storage Space"
        GDB["GraphDB (Neo4j/PolarDB)"]
        DIARY["Dream Diary (Trace)"]
        INSIGHT["InsightMemory (LTM)"]
    end

    ADD -->|on_add_signal| TS
    FINE -->|on_memory_items_after_fine_extract| TS
    TS -->|Threshold Reached| MF
    MF --> DR
    DR --> CR
    CR --> DP
    DP -->|Persist| GDB
    DP -->|Write| DIARY
    DP -->|Update| INSIGHT
```
Sources: [src/memos/dream/plugin.py:56-74](), [src/memos/dream/plugin.py:67-73]()

## DreamSignalStore and Trigger Thresholds

The `DreamSignalStore` [src/memos/dream/plugin.py:53-53]() manages the accumulation of memory signals. The system avoids unnecessary computation by waiting for a critical mass of new information before dreaming.

### Signal Accumulation
Signals are captured via several hooks:
*   **`H.ADD_AFTER`**: Captures signals after memories are added [src/memos/dream/plugin.py:69-69]().
*   **`H.MEMORY_ITEMS_AFTER_FINE_EXTRACT`**: Captures signals after fine-grained extraction completes [src/memos/dream/plugin.py:71-73]().

The `DreamHeuristicEnricher` and `on_add_signal` callback update the store with new memory metadata.

### Triggering the Pipeline
*   **Automatic Trigger**: When the accumulated signals in the `DreamSignalStore` reach a defined threshold, the plugin calls `submit_dream_task` [src/memos/dream/plugin.py:92-99]().
*   **Scheduler Integration**: The task is wrapped in a `ScheduleMessageItem` with the label `MEM_DREAM_TASK_LABEL` [src/memos/dream/plugin.py:107-113]() and sent to the `MemScheduler` via the `submit_scheduler_messages` handle [src/memos/dream/plugin.py:100-114]().
*   **Manual Trigger**: The plugin registers a trigger router during `init_app` to allow external manual triggers [src/memos/dream/plugin.py:83-83]().

Sources: [src/memos/dream/plugin.py:92-115](), [src/memos/dream/plugin.py:53-54](), [src/memos/mem_scheduler/schemas/task_schemas.py:28-28]()

## Search and Retrieval Integration

Dream results are actively used to improve future retrieval. The `DreamContextSearchExtension` [src/memos/dream/search.py:29-35]() allows the system to recall "Context" nodes during standard searches.

### Context Recall
When a search is performed, the `H.SEARCH_MEMORY_RESULTS` hook is triggered [src/memos/dream/plugin.py:68-68](). It uses the `DreamContextSearchExtension.merge_context_recall` method to perform a semantic search specifically for `CONTEXT_MEMORY_TYPE` nodes [src/memos/dream/search.py:82-82](). 

Key retrieval details:
*   **Scope**: Searches are restricted to the `Context` scope [src/memos/dream/search.py:82-82]().
*   **Return Fields**: Includes `memory`, `key`, `source`, and `internal_info` [src/memos/dream/search.py:18-25]().
*   **Ranking**: Results are merged into the `text_mem` bucket before core deduplication and reranking [src/memos/dream/search.py:55-57]().

**Natural Language Space to Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Motive["Motive: Why dream?"]
        NL_Recall["Recall: Fetch Context"]
        NL_Action["Action: Update Memory"]
        NL_Diary["Diary: Explain Trace"]
    end

    subgraph "Code Entity Space (Dream Plugin)"
        CE_MF["MotiveFormation (Strategy)"]
        CE_SE["DreamContextSearchExtension"]
        CE_DP["DreamPersistence (Strategy)"]
        CE_SDS["StructuredDiarySummary (Strategy)"]
    end

    NL_Motive --> CE_MF
    NL_Recall --> CE_SE
    NL_Action --> CE_DP
    NL_Diary --> CE_SDS
```
Sources: [src/memos/dream/search.py:29-58](), [src/memos/dream/plugin.py:56-63](), [src/memos/dream/contextualization.py:8-8]()

## Persistence and Lifecycle

The `DreamPersistence` stage performs "dual-track" writing:
1.  **Memory Updates**: Applies operations to the `graph_db` [src/memos/dream/plugin.py:62-62]().
2.  **Diary Storage**: Persists an explainable trace that can be retrieved via the `diary_router` registered during initialization [src/memos/dream/plugin.py:84-84]().

### Plugin Lifecycle
The `CommunityDreamPlugin` manages its own lifecycle:
*   **`on_load`**: Instantiates the `DreamSignalStore`, `DreamHeuristicEnricher`, and the `AbstractDreamPipeline` with its constituent strategies [src/memos/dream/plugin.py:51-63]().
*   **`init_components`**: Binds the runtime context (including `graph_db` and `llm`) to the pipeline [src/memos/dream/plugin.py:76-80]().
*   **`init_app`**: Registers FastAPI routers for triggers and diary access [src/memos/dream/plugin.py:82-85]().
*   **`on_shutdown`**: Cleans up the context and enricher [src/memos/dream/plugin.py:87-90]().

Sources: [src/memos/dream/plugin.py:51-90](), [src/memos/plugins/base.py:71-81]()

---

# Page: Dream Plugin and Hooks

# Dream Plugin and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/dream/plugin.py](src/memos/dream/plugin.py)
- [src/memos/dream/search.py](src/memos/dream/search.py)
- [src/memos/plugins/README.md](src/memos/plugins/README.md)
- [src/memos/plugins/base.py](src/memos/plugins/base.py)
- [src/memos/plugins/component_bootstrap.py](src/memos/plugins/component_bootstrap.py)
- [src/memos/plugins/hook_defs.py](src/memos/plugins/hook_defs.py)
- [src/memos/plugins/manager.py](src/memos/plugins/manager.py)
- [src/memos/search/__init__.py](src/memos/search/__init__.py)
- [src/memos/search/search_service.py](src/memos/search/search_service.py)
- [tests/dream/test_context_recall.py](tests/dream/test_context_recall.py)
- [tests/plugins/test_plugin_component_init.py](tests/plugins/test_plugin_component_init.py)
- [tests/search/test_resolve_filter_for_cube.py](tests/search/test_resolve_filter_for_cube.py)

</details>



The Dream system is the background memory consolidation engine of MemOS, responsible for transforming short-term interaction traces into structured long-term knowledge and insights. This page documents the `CommunityDreamPlugin`, the hook-based extensibility architecture, and the routing mechanisms for triggers and diary generation.

## CommunityDreamPlugin Architecture

The `CommunityDreamPlugin` [src/memos/dream/plugin.py:36-43]() serves as the primary orchestration layer for the Dream lifecycle. It implements the `MemOSPlugin` base class [src/memos/plugins/base.py:15-31]() and provides the necessary wiring to connect the memory processing pipeline with the system's asynchronous scheduler.

### Key Components
*   **Pipeline Orchestration**: Uses `AbstractDreamPipeline` [src/memos/dream/pipeline.py:15-22]() to manage stages including `MotiveFormation`, `DirectRecall`, `ConsolidationReasoning`, and `StructuredDiarySummary` [src/memos/dream/plugin.py:56-63]().
*   **Hook Registration**: Registers core lifecycle hooks such as `H.DREAM_EXECUTE`, `H.ADD_AFTER`, and `H.MEMORY_ITEMS_AFTER_FINE_EXTRACT` during the `on_load` phase [src/memos/dream/plugin.py:67-73]().
*   **Signal Management**: Utilizes `DreamSignalStore` [src/memos/dream/plugin.py:26]() to track triggers that warrant a "dream" or consolidation cycle [src/memos/dream/plugin.py:53]().
*   **Context Extension**: Includes `DreamContextSearchExtension` [src/memos/dream/search.py:29-37]() to merge consolidated insights back into search results via `H.SEARCH_MEMORY_RESULTS` [src/memos/dream/plugin.py:68]().

### Dream Data Flow (Natural Language to Code Entities)

The following diagram illustrates how natural language concepts like "Consolidate Memories" translate into specific code entities and data structures within the Dream system.

Title: Dream System Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Consolidate recent interactions'"] --> B["Memory Signal"]
        C["'Generate structured diary'"] --> D["Diary Synthesis"]
    end

    subgraph "Code Entity Space"
        B --> E["H.ADD_AFTER (Hook)"]
        E --> F["CommunityDreamPlugin.on_add_signal"]
        F --> G["DreamSignalStore"]
        G --> H["CommunityDreamPlugin.submit_dream_task"]
        H --> I["ScheduleMessageItem (label=MEM_DREAM_TASK_LABEL)"]
        I --> J["H.DREAM_EXECUTE (Hook)"]
        J --> K["AbstractDreamPipeline.execute"]
        
        D --> L["StructuredDiarySummary"]
        L --> M["DreamPersistence"]
        M --> N["DiaryRouter (FastAPI)"]
    end

    style A fill:none
    style C fill:none
```
Sources: [src/memos/dream/plugin.py:36-115](), [src/memos/plugins/hook_defs.py:64-94](), [src/memos/dream/plugin.py:56-63]()

## Hook Registration and Execution

MemOS uses a centralized hook system defined in `memos.plugins.hook_defs` [src/memos/plugins/hook_defs.py:64-94](). The Dream system specifically relies on primary hooks to intercept memory lifecycles and trigger consolidation.

| Hook Constant | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `H.DREAM_EXECUTE` | Executes the active Dream pipeline for a scheduler-triggered task. | Bound to `on_dream_execute` in `CommunityDreamPlugin` [src/memos/dream/plugin.py:67](). |
| `H.ADD_AFTER` | Intercepts memory additions to generate signals for the `DreamSignalStore`. | Bound to `on_add_signal` to track consolidation "energy" [src/memos/dream/plugin.py:69](). |
| `H.MEMORY_ITEMS_AFTER_FINE_EXTRACT` | Allows heuristic enrichment of memories immediately after extraction. | Uses `DreamHeuristicEnricher` to tag or modify items [src/memos/dream/plugin.py:70-73](). |
| `H.SEARCH_MEMORY_RESULTS` | Merges consolidated Dream context into standard retrieval results. | Handled by `DreamContextSearchExtension.merge_context_recall` [src/memos/dream/plugin.py:68](). |

### Plugin Lifecycle
The `PluginManager` [src/memos/plugins/manager.py:22-26]() handles the discovery of the Dream plugin via the `memos.plugins` entry point [src/memos/plugins/README.md:37-39]().
1.  **`on_load()`**: Initializes internal stores and registers hooks [src/memos/dream/plugin.py:51-74]().
2.  **`init_components()`**: Binds shared runtime components (LLMs, GraphDB) to the pipeline [src/memos/dream/plugin.py:76-80]().
3.  **`init_app()`**: Registers the FastAPI routers for triggers and diaries [src/memos/dream/plugin.py:82-85]().

Sources: [src/memos/dream/plugin.py:51-85](), [src/memos/plugins/manager.py:100-145](), [src/memos/plugins/hook_defs.py:175-185]()

## Trigger and Diary Routers

The Dream system exposes specialized API endpoints to manage triggers and retrieve the results of consolidation.

### Router Components
*   **Trigger Router**: Created via `create_trigger_router(self)` [src/memos/dream/plugin.py:83](). It allows manual or system-driven invocation of the dream cycle.
*   **Diary Router**: Created via `create_diary_router(self)` [src/memos/dream/plugin.py:84](). It provides access to the `StructuredDiarySummary` outputs persisted in the memory cube.

### Task Submission Logic
When the `DreamSignalStore` determines a threshold is met, the plugin calls `submit_dream_task` [src/memos/dream/plugin.py:92-115](). This creates a `ScheduleMessageItem` [src/memos/dream/plugin.py:107]() with the label `MEM_DREAM_TASK_LABEL` (`"mem_dream"`) [src/memos/dream/plugin.py:110](). This message is then sent to the `GeneralScheduler` for asynchronous execution.

Sources: [src/memos/dream/plugin.py:82-115](), [src/memos/dream/plugin.py:23-24]()

## Extending Dream with Custom Pipeline Stages

The `AbstractDreamPipeline` is designed to be modular. Developers can replace or extend stages by providing custom strategy implementations.

### Pipeline Stage Architecture

Title: Pipeline Strategy Extension
```mermaid
graph LR
    subgraph "Dream Pipeline Stages"
        S1["MotiveFormation"] --> S2["DirectRecall"]
        S2 --> S3["ConsolidationReasoning"]
        S3 --> S4["StructuredDiarySummary"]
        S4 --> S5["DreamPersistence"]
    end

    subgraph "Extension Points"
        E1["H.MEMORY_ITEMS_AFTER_FINE_EXTRACT"] -.-> S1
        E2["H.SEARCH_MEMORY_RESULTS"] -.-> S2
        E3["H.DREAM_EXECUTE"] -.-> S3
    end

    style S1 stroke-dasharray: 5 5
    style S3 stroke-width:4px
```

### Implementation Steps
1.  **Subclass a Strategy**: Create a new class implementing one of the pipeline interfaces (e.g., a custom `ReasoningStrategy`).
2.  **Re-instantiate Pipeline**: In a custom plugin's `on_load`, instantiate `AbstractDreamPipeline` with your new strategy [src/memos/dream/plugin.py:56-63]().
3.  **Register Custom Hooks**: If the new stage requires unique data, define a new hook in `hook_defs.py` using `define_hook` [src/memos/plugins/hook_defs.py:31-48]().

Sources: [src/memos/dream/plugin.py:56-63](), [src/memos/plugins/base.py:47-51](), [src/memos/plugins/hook_defs.py:31-48]()

---

# Page: Examples and Usage Patterns

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



This page provides practical examples and usage patterns for common MemOS scenarios. It demonstrates how to work with the MemOS system through different interfaces, from basic memory operations to advanced multi-user scenarios and asynchronous scheduling.

For deep technical details on specific topics, please refer to the child pages:
- [Basic Memory Operations](#11.1) — Detailed code samples for adding, searching, and deleting memories.
- [Advanced Memory Processing](#11.2) — Examples of async operations, batch processing, and quality control.
- [Chat and Search Patterns](#11.3) — Patterns for chat with memory, multi-strategy search, and reranking.
- [Multi-Cube and Multi-User Patterns](#11.4) — Managing multiple cubes, shared access, and user isolation.

---

## High-Level System Interaction

The following diagram bridges the natural language concepts of "Memory" and "Chat" to the specific code entities used in MemOS.

### Memory Lifecycle and Code Entities
```mermaid
graph TD
    User["User Natural Language"] -- "1. API Request" --> Router["server_router.py"]
    Router -- "2. Handle Request" --> AddHandler["AddHandler<br/>(handlers/add_handler.py)"]
    AddHandler -- "3. Single Cube View" --> SingleCube["SingleCubeView<br/>(single_cube.py)"]
    
    subgraph "MOS Orchestration"
        SingleCube -- "4. Schedule Task" --> Scheduler["OptimizedScheduler<br/>(general_scheduler.py)"]
        Scheduler -- "5. Process" --> Reader["SimpleStructMemReader<br/>(mem_reader/factory.py)"]
    end
    
    SingleCube -- "6. Search/Store" --> TreeMem["TreeTextMemory<br/>(memories/textual/tree.py)"]
    TreeMem -- "7. Graph Ops" --> GraphDB["Neo4jGraphDB<br/>(graph_dbs/factory.py)"]
    TreeMem -- "8. External Recall" --> Internet["InternetRetrieverFactory<br/>(retrieve/internet_retriever_factory.py)"]
```
**Sources:** [src/memos/api/routers/server_router.py:127-135](), [src/memos/multi_mem_cube/single_cube.py:48-56](), [src/memos/memories/textual/tree.py:39-102]()

---

## Basic Memory Operations

Fundamental operations include creating users, registering `MemCubes`, and adding memories. The system supports a "Simple" initialization mode for quick starts using environment variables.

### Example: Quick Start with MOS.simple()
The `MOS.simple()` method allows for rapid deployment by auto-configuring LLMs and default memory cubes from environment variables such as `OPENAI_API_KEY`. [src/memos/mem_os/main.py:79-106]()

```python
# From src/memos/mem_os/main.py
from memos.mem_os.main import MOS

# Auto-configures using OPENAI_API_KEY and MOS_TEXT_MEM_TYPE
memory = MOS.simple()
memory.add_memory("I like playing football")
response = memory.chat("What are my hobbies?")
```

Memories are typically stored as `TextualMemoryItem` objects, which contain the raw memory string and a `TextualMemoryMetadata` object for tracking `user_id`, `session_id`, and `source`. [src/memos/memories/textual/item.py:22-29]()

For more examples of CRUD operations and using `TreeTextMemory` directly, see [Basic Memory Operations](#11.1).

**Sources:** [src/memos/mem_os/main.py:79-106](), [src/memos/memories/textual/item.py:22-29](), [tests/mem_os/test_memos_core.py:101-107]()

---

## Advanced Memory Processing

MemOS utilizes a sophisticated scheduling system to handle background tasks like memory extraction and quality control via the `GeneralScheduler`. This can be toggled via `mem_scheduler_on()` and `mem_scheduler_off()` methods in `MOSCore`. [src/memos/mem_os/core.py:141-167]()

### Scheduler Submission
Asynchronous tasks are submitted using `ScheduleMessageItem` objects, which include labels like `ADD_TASK_LABEL` or `MEM_READ_TASK_LABEL` to route processing logic. [src/memos/multi_mem_cube/single_cube.py:138-153]()

### Memory Helpfulness Analysis
For testing and optimization, `MOSForTestScheduler` provides methods like `_analyze_memory_helpfulness` to compare working memory state before and after scheduler intervention. [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:32-48]()

For details on batch processing and quality control, see [Advanced Memory Processing](#11.2).

**Sources:** [src/memos/mem_os/core.py:141-167](), [src/memos/multi_mem_cube/single_cube.py:138-153](), [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:32-48]()

---

## Chat and Search Patterns

MemOS provides enhanced chat capabilities, including Chain-of-Thought (CoT) decomposition for complex queries and hybrid search strategies.

### Search and Retrieval Flow
The `Searcher` class orchestrates the retrieval process by combining graph-based lookup, vector similarity, and optional BM25 search. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-78]()

```mermaid
graph LR
    Query["User Query"] --> GoalParser["TaskGoalParser"]
    GoalParser --> Retriever["GraphMemoryRetriever"]
    Retriever --> Reranker["BaseReranker"]
    Reranker --> Reasoner["MemoryReasoner"]
    Reasoner --> Final["Ranked Results"]
```
**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:209-215](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:81-184]()

### Chain-of-Thought (CoT) Enhancement
When `PRO_MODE` is enabled, the `MOS` class uses `_chat_with_cot_enhancement` to decompose complex queries into sub-questions, which are then answered individually before synthesis. [src/memos/mem_os/main.py:131-169]()

For more interaction patterns including CoT enhancement, see [Chat and Search Patterns](#11.3).

**Sources:** [src/memos/mem_os/main.py:131-169](), [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155]()

---

## Multi-Cube and Multi-User Patterns

`MOSCore` is designed for multi-tenancy, managing an `OptimizedThreadSafeDict` of `GeneralMemCube` instances to ensure isolation between users. [src/memos/mem_os/core.py:52-55]()

### Single Cube View
The `SingleCubeView` provides a scoped interface for operations restricted to a specific `cube_id`, ensuring that search and add operations do not leak data across cubes. [src/memos/multi_mem_cube/single_cube.py:48-63]()

### User and Cube Management
The `UserManager` is responsible for validating user existence and checking permissions for specific memory cubes. [src/memos/mem_os/core.py:59-68]()

| Component | Role | Code Entity |
|-----------|------|-------------|
| Multi-User Core | Orchestrates cubes and users | `MOSCore` |
| User Manager | Validates roles and access | `UserManager` |
| Memory Cube | Isolated unit of storage | `GeneralMemCube` |
| Cube View | Scoped operation handler | `SingleCubeView` |

For patterns regarding user isolation, cube registration, and configuration merging, see [Multi-Cube and Multi-User Patterns](#11.4).

**Sources:** [src/memos/mem_os/core.py:52-68](), [src/memos/multi_mem_cube/single_cube.py:48-63](), [src/memos/api/routers/server_router.py:142-161]()

---

# Page: Basic Memory Operations

# Basic Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/core_memories/general_textual_memory.py](examples/core_memories/general_textual_memory.py)
- [examples/core_memories/naive_textual_memory.py](examples/core_memories/naive_textual_memory.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/base.py](src/memos/memories/textual/base.py)
- [src/memos/memories/textual/general.py](src/memos/memories/textual/general.py)
- [src/memos/memories/textual/naive.py](src/memos/memories/textual/naive.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_general.py](tests/memories/textual/test_general.py)

</details>



This page provides a technical guide to the fundamental memory operations in MemOS: adding, searching, retrieving, updating, and deleting memories. It details the implementation of the `GeneralTextMemory` and `NaiveTextMemory` classes, the orchestration via `MOSCore`, and the data flow from high-level requests to low-level storage.

---

## Overview

MemOS handles memory operations through a layered architecture. High-level requests are received by the API layer, processed by the `MOSCore` orchestration layer, and executed by specific memory implementations. `MOSCore` acts as the operating system layer, managing multiple `GeneralMemCube` instances which contain the actual memory engines [src/memos/mem_os/core.py:38-43]().

| Operation | Implementation Method | Description |
|-----------|-----------------------|-------------|
| **Add** | `add(memories)` | Encodes and persists memories into vector or graph databases. |
| **Search** | `search(query, top_k)` | Performs semantic or keyword-based retrieval. |
| **Update** | `update(id, new_mem)` | Re-encodes and replaces an existing memory entry. |
| **Delete** | `delete(ids)` | Removes specific memories from the backend storage. |
| **Extract** | `extract(messages)` | Uses an LLM to parse conversation history into structured items. |

**Sources:** [src/memos/memories/textual/base.py:10-94](), [src/memos/memories/textual/general.py:24-174](), [src/memos/memories/textual/naive.py:59-161](), [src/memos/mem_os/core.py:38-43]()

---

## Adding Memories

The "Add" operation is the entry point for persisting information. Depending on the backend configuration, this involves text embedding and storage in a vector database (like `QdrantVecDB`) or a graph database.

### Implementation: GeneralTextMemory

The `GeneralTextMemory.add` method handles the transformation of raw text or dictionary objects into searchable vector database items. It uses an `Embedder` to generate vectors and a `VectorDB` for persistence [src/memos/memories/textual/general.py:81-104]().

**Diagram: Add Memory Data Flow (Code Entity Space)**

```mermaid
graph TD
    Input["List[TextualMemoryItem | dict]"]
    Convert["TextualMemoryItem(**m)"]
    Embedder["OllamaEmbedder / ArkEmbedder"]
    VectorDB["QdrantVecDB"]

    subgraph "GeneralTextMemory.add [general.py:81-104]"
        Encode["self.embedder.embed([m.memory])"]
        CreateItems["VecDBItem(id, payload, vector)"]
    end

    Input --> Convert
    Convert --> Encode
    Encode --> CreateItems
    CreateItems -->|"self.vector_db.add(vec_db_items)"| VectorDB
```

**Sources:** [src/memos/memories/textual/general.py:81-104](), [src/memos/memories/textual/general.py:35-36]()

### Extraction from Conversation

Before adding, memories are often extracted from chat history using the `extract` method. This uses an `extractor_llm` and the `SIMPLE_STRUCT_MEM_READER_PROMPT` to turn a `MessageList` into structured `TextualMemoryItem` objects [src/memos/memories/textual/general.py:45-79]().

**Sources:** [src/memos/memories/textual/general.py:45-79](), [src/memos/memories/textual/naive.py:70-90](), [src/memos/memories/textual/general.py:15]()

---

## Searching Memories

MemOS supports semantic search (vector-based) and simple keyword matching.

### Semantic Search (GeneralTextMemory)
In `GeneralTextMemory`, the search query is first converted into a vector embedding using `_embed_one_sentence`. The vector database then performs a similarity search, and results are sorted by score [src/memos/memories/textual/general.py:121-137]().

**Diagram: Search Flow (Natural Language to Code)**

```mermaid
graph LR
    UserQuery["'What does the user like?'"]
    MOS["MOSCore.chat / search"]
    Embedder["OllamaEmbedder.embed"]
    VecDB["QdrantVecDB.search"]
    Result["List[TextualMemoryItem]"]

    UserQuery --> MOS
    MOS -->|"query"| Embedder
    Embedder -->|"vector"| VecDB
    VecDB -->|"search_results"| Result
```

**Sources:** [src/memos/memories/textual/general.py:121-137](), [src/memos/mem_os/core.py:38-43](), [src/memos/memories/textual/general.py:129-130]()

---

## Updating and Deleting

### Update Operation
Updating a memory requires providing the `memory_id` and the new content. The system re-embeds the updated text to ensure the vector representation remains accurate in the database [src/memos/memories/textual/general.py:106-119]().

```python
# From GeneralTextMemory.update [src/memos/memories/textual/general.py:106-119]
def update(self, memory_id: str, new_memory: TextualMemoryItem | dict[str, Any]) -> None:
    memory_item = (
        TextualMemoryItem(**new_memory) if isinstance(new_memory, dict) else new_memory
    )
    memory_item.id = memory_id

    vec_db_item = VecDBItem(
        id=memory_item.id,
        payload=memory_item.model_dump(),
        vector=self._embed_one_sentence(memory_item.memory),
    )

    self.vector_db.update(memory_id, vec_db_item)
```

**Sources:** [src/memos/memories/textual/general.py:106-119](), [src/memos/memories/textual/naive.py:104-119]()

### Delete Operation
Memories can be deleted by ID or cleared entirely (`delete_all`). For `GeneralTextMemory`, `delete_all` involves dropping and recreating the vector collection [src/memos/memories/textual/general.py:166-173]().

**Sources:** [src/memos/memories/textual/general.py:166-173](), [src/memos/memories/textual/naive.py:151-160]()

---

## Code Samples

### Basic CRUD with GeneralTextMemory
This example demonstrates how to initialize and use the standard textual memory engine directly.

```python
from memos.configs.memory import MemoryConfigFactory
from memos.memories.factory import MemoryFactory

# 1. Configuration [examples/core_memories/general_textual_memory.py:11-40]
config = MemoryConfigFactory(
    backend="general_text",
    config={
        "extractor_llm": {"backend": "openai", "config": {"model_name_or_path": "gpt-4o-mini"}},
        "vector_db": {"backend": "qdrant", "config": {"collection_name": "test_textual_memory"}},
        "embedder": {"backend": "ollama", "config": {"model_name_or_path": "nomic-embed-text:latest"}}
    }
)

# 2. Initialization [examples/core_memories/general_textual_memory.py:43]
memory_store = MemoryFactory.from_config(config)

# 3. Add [examples/core_memories/general_textual_memory.py:70-85]
memory_store.add([{
    "memory": "I'm a RUCer, I'm happy.",
    "metadata": {"tags": ["happy"]}
}])

# 4. Search [examples/core_memories/general_textual_memory.py:92]
results = memory_store.search("Tell me more about the user", top_k=2)
```

**Sources:** [examples/core_memories/general_textual_memory.py:11-142](), [src/memos/memories/textual/general.py:81-137]()

### Multi-User Orchestration with MOSCore
`MOSCore` manages multiple users and their respective memory cubes. It validates user existence and handles lazy loading of components like the `GeneralScheduler` [src/memos/mem_os/core.py:45-88]().

```python
# MOSCore initialization [src/memos/mem_os/core.py:45-63]
mos = MOSCore(config)

# Validating user [src/memos/mem_os/core.py:65-68]
if not mos.user_manager.validate_user(mos.user_id):
    raise ValueError(f"User '{mos.user_id}' does not exist")
```

**Sources:** [src/memos/mem_os/core.py:45-88](), [src/memos/mem_user/user_manager.py:163-190]()

---

## Data Structure: TextualMemoryItem

The `TextualMemoryItem` is the standard data exchange format for all basic memory operations.

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier, often a UUID. |
| `memory` | `str` | The actual text content of the memory. |
| `metadata` | `TextualMemoryMetadata` | Model containing `key`, `source`, `tags`, and `updated_at`. |

**Sources:** [src/memos/memories/textual/item.py:29](), [src/memos/memories/textual/general.py:67-79]()

---

# Page: Advanced Memory Processing

# Advanced Memory Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mem_scheduler/api_w_scheduler.py](examples/mem_scheduler/api_w_scheduler.py)
- [examples/mem_scheduler/memos_w_scheduler.py](examples/mem_scheduler/memos_w_scheduler.py)
- [examples/mem_scheduler/try_schedule_modules.py](examples/mem_scheduler/try_schedule_modules.py)
- [src/memos/mem_reader/simple_struct.py](src/memos/mem_reader/simple_struct.py)
- [src/memos/mem_scheduler/base_scheduler.py](src/memos/mem_scheduler/base_scheduler.py)
- [src/memos/mem_scheduler/general_scheduler.py](src/memos/mem_scheduler/general_scheduler.py)
- [src/memos/mem_scheduler/schemas/general_schemas.py](src/memos/mem_scheduler/schemas/general_schemas.py)
- [src/memos/mem_scheduler/schemas/message_schemas.py](src/memos/mem_scheduler/schemas/message_schemas.py)
- [src/memos/mem_scheduler/schemas/monitor_schemas.py](src/memos/mem_scheduler/schemas/monitor_schemas.py)
- [src/memos/mem_scheduler/schemas/task_schemas.py](src/memos/mem_scheduler/schemas/task_schemas.py)
- [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py](src/memos/mem_scheduler/task_schedule_modules/dispatcher.py)
- [src/memos/mem_scheduler/task_schedule_modules/local_queue.py](src/memos/mem_scheduler/task_schedule_modules/local_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py](src/memos/mem_scheduler/task_schedule_modules/redis_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/task_queue.py](src/memos/mem_scheduler/task_schedule_modules/task_queue.py)
- [src/memos/mem_scheduler/utils/monitor_event_utils.py](src/memos/mem_scheduler/utils/monitor_event_utils.py)
- [src/memos/templates/mem_reader_prompts.py](src/memos/templates/mem_reader_prompts.py)
- [tests/mem_reader/test_simple_structure.py](tests/mem_reader/test_simple_structure.py)

</details>



## Purpose and Scope

This page demonstrates advanced techniques for processing memories in MemOS, focusing on asynchronous scheduling, batch processing, memory merging, and quality control. These techniques enable sophisticated memory management workflows beyond basic add/search operations, leveraging the `GeneralScheduler` and specialized task handlers.

The system is designed to bridge the gap between "Fast" ingestion (raw data) and "Fine" consolidation (structured knowledge) through an asynchronous orchestration layer.

---

## Asynchronous Memory Pipelines

MemOS uses a sophisticated scheduling system to handle memory ingestion and refinement without blocking the main execution thread. The `GeneralScheduler` manages tasks such as initial ingestion, background refinement, and memory updates.

### Scheduler Task Flow

The following diagram illustrates how a user request flows through the scheduler into specialized handlers, utilizing either local memory or Redis Streams for persistence.

Title: "Memory Processing Data Flow"
```mermaid
flowchart TD
    subgraph "API Layer"
        User["User Request"]
        API["FastAPI Router / Handlers"]
    end

    subgraph "Scheduler Core [GeneralScheduler]"
        Scheduler["GeneralScheduler"]
        Orchestrator["SchedulerOrchestrator"]
    end

    subgraph "Queue Layer [ScheduleTaskQueue]"
        Queue["ScheduleTaskQueue"]
        LocalQ["SchedulerLocalQueue"]
        RedisQ["SchedulerRedisQueue"]
    end
    
    subgraph "Execution [SchedulerDispatcher]"
        Dispatcher["SchedulerDispatcher"]
        Pool["ContextThreadPoolExecutor"]
    end

    User --> API
    API -->|submit_messages| Scheduler
    Scheduler --> Orchestrator
    Orchestrator --> Queue
    Queue -.->|if use_redis_queue| RedisQ
    Queue -.->|else| LocalQ
    
    Dispatcher -->|poll| Queue
    Dispatcher -->|submit| Pool
    Pool --> Handler["Task Handlers<br/>(Add/Read/Update)"]
```
Sources: [src/memos/mem_scheduler/general_scheduler.py:16-48](), [src/memos/mem_scheduler/base_scheduler.py:138-154](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:23-56](), [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:38-61]()

### Batch Processing and Threading

The `SchedulerDispatcher` utilizes a `ContextThreadPoolExecutor` to process messages in parallel [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:84-90](). It supports batch processing by grouping messages by `user_id` and `mem_cube_id` to optimize throughput and context loading [src/memos/mem_scheduler/utils/misc_utils.py:28-30]().

The scheduler configuration allows tuning performance through parameters like `thread_pool_max_workers` (default 50) and `consume_batch` (default 3) [src/memos/mem_scheduler/schemas/general_schemas.py:17-19]().

---

## Memory Extraction and Structure

MemOS employs specialized readers to transform raw input into structured `TextualMemoryItem` objects. The `SimpleStructMemReader` uses LLMs to extract memories from a third-person perspective.

### Extraction Pipeline

The extraction process involves parsing LLM outputs into structured JSON, handling failures gracefully, and generating embeddings.

Title: "SimpleStructMemReader Logic"
```mermaid
flowchart LR
    subgraph "Reader [SimpleStructMemReader]"
        Input["Raw Content"]
        LLM["LLM (generate)"]
        Parser["parse_json_result"]
        Embedder["EmbedderFactory"]
        Item["TextualMemoryItem"]
    end

    Input --> LLM
    LLM --> Parser
    Parser -->|Extract Value/Tags| Embedder
    Embedder -->|Vector| Item
    Item --> DB["Storage Layer"]
```
Sources: [src/memos/mem_reader/simple_struct.py:105-164](), [src/memos/mem_reader/simple_struct.py:170-202](), [src/memos/templates/mem_reader_prompts.py:1-36]()

### Memory Quality and Salvage Logic

To ensure high availability, the `SimpleStructMemReader` includes logic to "salvage" memories if the LLM fails to produce valid JSON. If `parse_json_result` fails, the system falls back to creating a single `UserMemory` item from the raw input to prevent data loss [tests/mem_reader/test_simple_structure.py:122-149]().

Extraction rules enforced via prompts include:
- **Perspective**: Always write in third-person ("The user...") [src/memos/templates/mem_reader_prompts.py:14-16]().
- **Resolution**: Convert relative time expressions (e.g., "yesterday") into absolute dates using message timestamps [src/memos/templates/mem_reader_prompts.py:7-10]().
- **Completeness**: Prioritize fidelity over conciseness for personally meaningful details [src/memos/templates/mem_reader_prompts.py:17-20]().

---

## Quality Control and Monitoring

MemOS includes built-in mechanisms to track task status and memory quality.

### Task Status Tracking
The `TaskStatusTracker` provides real-time visibility into the scheduler's operations. It tracks the lifecycle of `RunningTaskItem` objects [src/memos/mem_scheduler/schemas/task_schemas.py:104-122](). The dispatcher updates the tracker when tasks start and finish [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:137-140]().

### Memory Metrics and Events
The system emits monitor events for lifecycle stages:
- `enqueue`: When a task is added to the `ScheduleTaskQueue` [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:132-136]().
- `start`: When a handler begins processing, including tracking `wait_sec` (time spent in queue) [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:172-181]().
- `finish`: When processing is complete, recording `event_duration_ms` [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:205-215]().

---

## Advanced Usage Example: Redis Streams

When `use_redis_queue` is enabled, MemOS utilizes Redis Streams for reliable message delivery. The `SchedulerRedisQueue` manages consumer groups and provides `ack_message` functionality to ensure tasks are not lost if a worker fails.

### Redis Queue Implementation Details
- **Stream Prefix**: Configured via `MEMSCHEDULER_STREAM_KEY_PREFIX` [src/memos/mem_scheduler/schemas/task_schemas.py:79-88]().
- **Consumer Groups**: Uses a default `scheduler_group` for distributed processing [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:50-55]().
- **Message Serialization**: `ScheduleMessageItem` is converted to a dictionary suitable for Redis Stream storage, handling complex types like `chat_history` via JSON serialization [src/memos/mem_scheduler/schemas/message_schemas.py:85-114]().

Title: "Redis Stream Queue Architecture"
```mermaid
graph TD
    subgraph "Redis [SchedulerRedisQueue]"
        Stream["Redis Stream (stream_key_prefix)"]
        Group["Consumer Group (scheduler_group)"]
        Consumer["Consumer (scheduler_consumer)"]
    end

    subgraph "Message Entity [ScheduleMessageItem]"
        ID["item_id"]
        Payload["content / chat_history"]
        Meta["user_id / cube_id"]
    end

    Payload -->|to_dict| Stream
    Stream --> Group
    Group --> Consumer
    Consumer -->|from_dict| Dispatcher["SchedulerDispatcher"]
```

Sources: [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:34-80](), [src/memos/mem_scheduler/task_schedule_modules/task_queue.py:71-89](), [src/memos/mem_scheduler/schemas/message_schemas.py:38-83]()

---

# Page: Chat and Search Patterns

# Chat and Search Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/textual_memory_internet_search_example.py](examples/basic_modules/textual_memory_internet_search_example.py)
- [examples/core_memories/tree_textual_memory.py](examples/core_memories/tree_textual_memory.py)
- [src/memos/api/handlers/chat_handler.py](src/memos/api/handlers/chat_handler.py)
- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/configs/internet_retriever.py](src/memos/configs/internet_retriever.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py](src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py](src/memos/memories/textual/tree_text_memory/retrieve/internet_retriever_factory.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/utils.py](src/memos/memories/textual/tree_text_memory/retrieve/utils.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py](src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [src/memos/templates/mos_prompts.py](src/memos/templates/mos_prompts.py)

</details>



## Purpose and Scope

This page provides practical patterns and code examples for implementing chat and search functionality with MemOS. It demonstrates how to use `ChatHandler` and `SearchHandler` classes to build memory-augmented conversational AI and information retrieval systems.

**What You'll Learn:**
- How to execute multi-strategy searches using `SearchHandler`
- How to build memory-augmented chat responses with `ChatHandler`
- How to integrate internet search results into memory context
- How to handle memory filtering, deduplication, and reranking
- How to implement streaming chat with proper reference handling

For underlying memory operations (add, update, delete), see page 11.1. For async processing and memory merging, see page 11.2. For REST API endpoint details, see page 5.1.

---

## Search Patterns

### Basic Search Pattern

Search in MemOS is exposed through the `SearchHandler.handle_search_memories()` method, which coordinates search across memory cubes and applies deduplication/reranking. The actual execution is delegated to a `SingleCubeView` or `CompositeCubeView` [src/memos/multi_mem_cube/single_cube.py:89-133]().

**Basic Search Pattern - Complete Flow**

```mermaid
graph TB
    Client["Client Request"] --> SearchHandler["SearchHandler.handle_search_memories()"]
    SearchHandler --> BuildView["_build_cube_view()<br/>SingleCubeView or CompositeCubeView"]
    
    BuildView --> SingleCube["SingleCubeView.search_memories()"]
    SingleCube --> ResolveFilter["resolve_filter_for_cube()"]
    SingleCube --> DetermineMode["_get_search_mode()"]
    
    DetermineMode --> SearchText["_search_text()"]
    
    SearchText --> FastPath["_fast_search()<br/>search_text_memories()"]
    SearchText --> FinePath["_fine_search()<br/>searcher.retrieve()"]
    SearchText --> MixPath["_mix_search()<br/>mem_scheduler.mix_search_memories()"]
    
    FastPath --> PostFormat["_postformat_memories()"]
    FinePath --> PostFormat
    MixPath --> PostFormat
    
    PostFormat --> ApplyRelativity["_apply_relativity_threshold()"]
    ApplyRelativity --> Dedup{"dedup mode?"}
    
    Dedup -->|"sim"| DedupSim["_dedup_text_memories()"]
    Dedup -->|"mmr"| DedupMMR["_mmr_dedup_text_memories()"]
    Dedup -->|"no"| SkipDedup["No deduplication"]
    
    DedupSim --> Rerank["rerank_knowledge_mem()"]
    DedupMMR --> Rerank
    SkipDedup --> Rerank
    
    Rerank --> SearchResponse["SearchResponse<br/>{text_mem, pref_mem, ...}"]
```

**Sources:** [src/memos/multi_mem_cube/single_cube.py:89-133](), [src/memos/api/product_models.py:136-175](), [src/memos/api/handlers/search_handler.py:118-119]()

**Example: Basic Search**

```python
from memos.api.handlers.search_handler import SearchHandler
from memos.api.product_models import APISearchRequest

# Initialize handler
search_handler = SearchHandler(dependencies)

# Execute search
search_req = APISearchRequest(
    query="what did we discuss about the project?",
    user_id="user123",
    readable_cube_ids=["user123"],
    mode="fast",  # or "fine" or "mixture"
    top_k=10,
    relativity=0.45  # Relevance threshold
)

response = search_handler.handle_search_memories(search_req)

# Access results
if response.data and "text_mem" in response.data:
    text_memories = response.data["text_mem"][0]["memories"]
    for mem in text_memories:
        print(f"Memory: {mem['memory']}")
        print(f"ID: {mem['id']}")
```

**Sources:** [src/memos/api/product_models.py:136-175](), [src/memos/multi_mem_cube/single_cube.py:89-133]()

### Search Execution Modes

The `Searcher` class in the `tree_text_memory` module implements the core logic for retrieving memories from the graph and vector stores [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-78]().

| Mode | Implementation | LLM Usage | Retrieval Strategy | Best For |
|------|----------------|-----------|-------------------|----------|
| `fast` | `Searcher.retrieve(mode='fast')` | Minimal | Direct vector/BM25 search | High-throughput, simple queries |
| `fine` | `Searcher.retrieve(mode='fine')` | Multiple | LLM-enhanced recall + query rewriting | Complex queries, semantic understanding |

The `Searcher.retrieve` method handles the orchestration by first calling `_parse_task` to handle goal parsing and then `_retrieve_paths` for data fetching [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155](), [src/memos/memories/textual/tree.py:157-209]()

### Internet-Augmented Search

MemOS can augment search results with real-time web content through internet retrieval backends. The `InternetRetrieverFactory` creates specific retrievers based on configuration [src/memos/memories/textual/tree.py:89-99]().

**Internet Search Integration Flow**

```mermaid
graph TB
    SearchReq["APISearchRequest<br/>internet_search=True"] --> SearchHandler["SearchHandler.handle_search_memories()"]
    
    SearchHandler --> InternetPath["_retrieve_from_internet()"]
    
    InternetPath --> Factory["InternetRetrieverFactory.from_config()"]
    
    Factory --> Backend{"Backend Implementation"}
    
    Backend -->|"bocha"| BochaRetriever["BochaAISearchRetriever"]
    Backend -->|"xinyu"| XinyuRetriever["XinyuSearchRetriever"]
    
    BochaRetriever --> BochaAPI["BochaAISearchAPI.search_ai()"]
    XinyuRetriever --> XinyuAPI["XinyuSearchAPI.search()"]
    
    BochaAPI --> ProcessBocha["_process_result()<br/>ContextThreadPoolExecutor"]
    XinyuAPI --> ProcessXinyu["_process_result()<br/>ContextThreadPoolExecutor"]
    
    ProcessBocha --> OuterMem["TextualMemoryItem<br/>memory_type='OuterMemory'"]
    ProcessXinyu --> OuterMem
```

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/bochasearch.py:132-162](), [src/memos/memories/textual/tree_text_memory/retrieve/xinyusearch.py:114-174](), [src/memos/memories/textual/tree.py:89-99]()

---

## Chat Patterns

### Complete Chat Pattern

`ChatHandler.handle_chat_complete()` provides non-streaming chat with memory augmentation [src/memos/api/handlers/chat_handler.py:105-191]().

**Complete Chat Flow with Memory**

```mermaid
sequenceDiagram
    participant Client
    participant ChatHandler["ChatHandler"]
    participant SearchHandler["SearchHandler"]
    participant LLM["chat_llms[model]"]
    
    Client->>ChatHandler: handle_chat_complete(APIChatCompleteRequest)
    
    Note over ChatHandler: Step 1: Search memories
    ChatHandler->>SearchHandler: handle_search_memories(APISearchRequest)
    SearchHandler-->>ChatHandler: search_response.data
    
    Note over ChatHandler: Step 2: Filter & build prompt
    ChatHandler->>ChatHandler: _filter_memories_by_threshold(threshold=0.5)
    ChatHandler->>ChatHandler: _build_system_prompt(query, memories)
    
    Note over ChatHandler: Step 3: Generate response
    ChatHandler->>LLM: generate(messages)
    LLM-->>ChatHandler: response_text
    
    ChatHandler-->>Client: {"response": final_text, "reasoning": reasoning_text}
```

**Sources:** [src/memos/api/handlers/chat_handler.py:105-191](), [src/memos/api/product_models.py:136-175]()

### System Prompt Construction

`ChatHandler._build_system_prompt()` constructs the system prompt using templates from `mos_prompts.py` [src/memos/api/handlers/chat_handler.py:161-166]().

**Key Prompt Components:**

1. **MEMOS_PRODUCT_BASE_PROMPT** [src/memos/templates/mos_prompts.py:65-104]()
   - Role definition as MemOS assistant (Little M).
   - Mission: Human-like long-term memory for LLMs.
   - **Four-Step Memory Verification (CRITICAL):**
     1. **Source Verification**: Distinguish User Input from AI Inference.
     2. **Attribution Check**: Verify if the memory describes the User or a Third Party.
     3. **Relevance Check**: Does it address the current query?
     4. **Freshness Check**: Does it conflict with current intent?

**Sources:** [src/memos/templates/mos_prompts.py:65-104](), [src/memos/api/handlers/chat_handler.py:161-166]()

### Reranking Patterns

MemOS uses a factory pattern to provide multiple reranking strategies. The `Searcher` class calls `_maybe_rerank` to apply these strategies to graph results [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96]().

| Reranker | Implementation | Logic |
|----------|----------------|-------|
| **BGE** | `HTTPBGEReranker` | Cross-encoder via HTTP API for semantic relevance. |
| **Cosine** | `CosineLocalReranker` | Local vector similarity based on query embeddings. |

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:80-96](), [src/memos/memories/textual/tree.py:63-75]()

### Playground Chat Pattern

`ChatHandler.handle_chat_stream_playground()` provides an enhanced streaming chat with status updates and task parsing for internet search [src/memos/api/handlers/chat_handler.py:422-772]().

```mermaid
graph TB
    PlaygroundChat["ChatHandler.handle_chat_stream_playground()"] --> Status0["Yield: status=0<br/>Starting search"]
    
    Status0 --> FirstSearch["First Search<br/>mode=fast"]
    FirstSearch --> Status1["Yield: status=1<br/>Search complete"]
    
    Status1 --> TaskParse["TASK_PARSE_PROMPT<br/>Analyze for internet need"]
    TaskParse --> InternetDecision{internet_search?}
    
    InternetDecision -->|true| InternetStatus["Yield: status=start_internet_search"]
    InternetDecision -->|false| BuildPrompt
    
    InternetStatus --> BuildPrompt["_build_enhance_system_prompt()"]
    BuildPrompt --> LLMStream["LLM streaming"]
    
    LLMStream --> Suggestion["FURTHER_SUGGESTION_PROMPT"]
    Suggestion --> YieldEnd["Yield: type=end"]
```

**Sources:** [src/memos/api/handlers/chat_handler.py:422-772](), [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:1-33]()

---

## Advanced Search Logic

### Reasoning and Synthesis

For complex queries, MemOS uses `COT_DECOMPOSE_PROMPT` to break down questions into sub-questions and `SYNTHESIS_PROMPT` to integrate answers from multiple sources [src/memos/templates/mos_prompts.py:1-24, 52-63]().

### Memory Selection Reasoning

The `MemoryReasoner` uses the `REASON_PROMPT` to ask an LLM to select the most relevant memory cards from a candidate list, clustering them by theme and identifying useful connections [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:36-54]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:69](), [src/memos/memories/textual/tree_text_memory/retrieve/utils.py:36-54]()

---

# Page: Multi-Cube and Multi-User Patterns

# Multi-Cube and Multi-User Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/chunkers/sentence_chunker.py](src/memos/chunkers/sentence_chunker.py)
- [src/memos/configs/vec_db.py](src/memos/configs/vec_db.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/multi_mem_cube/__init__.py](src/memos/multi_mem_cube/__init__.py)
- [src/memos/multi_mem_cube/composite_cube.py](src/memos/multi_mem_cube/composite_cube.py)
- [src/memos/multi_mem_cube/views.py](src/memos/multi_mem_cube/views.py)
- [src/memos/vec_dbs/qdrant.py](src/memos/vec_dbs/qdrant.py)
- [tests/chunkers/test_sentence_chunker.py](tests/chunkers/test_sentence_chunker.py)
- [tests/configs/test_vec_db.py](tests/configs/test_vec_db.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/vec_dbs/test_qdrant.py](tests/vec_dbs/test_qdrant.py)

</details>



## Purpose and Scope

This page documents multi-tenancy patterns in MemOS, focusing on how multiple users can operate independently with isolated memory cubes while sharing infrastructure. It covers user management, cube ownership, access control, and patterns for reading/writing across multiple cubes, including the use of composite views for fan-out operations and persistent user configuration management.

---

## Overview: Multi-Tenancy Architecture

MemOS supports multi-user environments where each user maintains isolated memory cubes while sharing the same service infrastructure. The system provides:

- **User Isolation**: Each user has independent configurations and memory spaces managed via the `UserManager` [src/memos/mem_user/user_manager.py:94-96]() and persistent storage layers.
- **Cube Ownership**: Users own default cubes and can access shared cubes via association mappings [src/memos/mem_user/mysql_user_manager.py:42-48]().
- **Shared Access**: Cubes can be shared with read/write permissions via the `user_cube_association` table [src/memos/mem_user/mysql_user_manager.py:42-48]().
- **Composite Views**: Support for operations across multiple logical cubes using fan-out strategies [src/memos/multi_mem_cube/composite_cube.py:18-24]().
- **Thread Safety**: Concurrent access is handled through thread-safe data structures like `OptimizedThreadSafeDict` [src/memos/mem_os/core.py:53-55]() and `ContextThreadPoolExecutor` for parallel searches [src/memos/multi_mem_cube/composite_cube.py:63-66]().

```mermaid
graph TB
    subgraph "User Management (Code Entity Space)"
        UM["UserManager / MySQLUserManager"]
        PersistUM["MySQLPersistentUserManager"]
        UserConfig["UserConfig (SQLAlchemy Table)"]
        User["User (SQLAlchemy Table)"]
        Cube["Cube (SQLAlchemy Table)"]
    end
    
    subgraph "Cube Access Control"
        MemCubeView["MemCubeView (Protocol)"]
        SingleCube["SingleCubeView (Individual Cube)"]
        CompositeCube["CompositeCubeView (Multi-Cube Wrapper)"]
    end
    
    PersistUM --> UserConfig
    UM --> User
    UM --> Cube
    CompositeCube -->|"fan-out / parallel"| SingleCube
    SingleCube -->|"accesses"| Cube
```

**Diagram: Multi-User Architecture and Code Entities**

Sources: [src/memos/mem_user/mysql_user_manager.py:51-91](), [src/memos/mem_user/mysql_persistent_user_manager.py:36-64](), [src/memos/multi_mem_cube/composite_cube.py:18-27](), [src/memos/multi_mem_cube/views.py:8-15](), [src/memos/mem_os/core.py:53-55]()

---

## Persistent User Management

MemOS provides advanced user management through `MySQLPersistentUserManager`, which extends the base `MySQLUserManager` to store user-specific `MOSConfig` objects directly in the database [src/memos/mem_user/mysql_persistent_user_manager.py:36-64]().

### Configuration Persistence
User configurations are stored in the `user_configs` table [src/memos/mem_user/mysql_persistent_user_manager.py:22-30](). This allows for:
- **Dynamic Updates**: Saving user-specific memory settings, LLM parameters, and backend choices via `save_user_config` [src/memos/mem_user/mysql_persistent_user_manager.py:92-129]().
- **Instance Isolation**: Each user can have a customized `MOSConfig` that dictates which vector store or graph database their memory cube utilizes [src/memos/mem_user/mysql_persistent_user_manager.py:138-156]().
- **Role-Based Access**: Roles like `ROOT`, `ADMIN`, `USER`, and `GUEST` define the scope of permissions for cube creation and management [src/memos/mem_user/mysql_user_manager.py:32-39]().

### Cube Association
A many-to-many relationship exists between users and cubes, managed by the `user_cube_association` table [src/memos/mem_user/mysql_user_manager.py:42-48](). This allows a single user to own multiple cubes and a single cube to be shared among multiple users.

Sources: [src/memos/mem_user/mysql_persistent_user_manager.py:22-129](), [src/memos/mem_user/mysql_user_manager.py:32-91]()

---

## Multi-Cube Access Patterns

### The Composite Cube Pattern

MemOS utilizes the `CompositeCubeView` to manage operations across multiple `SingleCubeView` instances [src/memos/multi_mem_cube/composite_cube.py:18-27](). This implements the `MemCubeView` protocol which defines standard interfaces for adding, searching, and feeding back memories [src/memos/multi_mem_cube/views.py:8-15]().

#### 1. Fan-out Write (Add)
When adding memories to a composite view, the system performs a "fan-out" write to all constituent cubes sequentially, tracking the operation via `timed_stage` [src/memos/multi_mem_cube/composite_cube.py:29-44]().

#### 2. Parallel Search
Search operations are executed in parallel across all cubes using a `ContextThreadPoolExecutor` [src/memos/multi_mem_cube/composite_cube.py:63-66](). Results from different memory types (text, act, para, pref, tool, skill) are merged into a single response, and preference notes are concatenated [src/memos/multi_mem_cube/composite_cube.py:48-83]().

```mermaid
graph TD
    Req["APISearchRequest"] --> Comp["CompositeCubeView.search_memories"]
    Comp --> Exec["ContextThreadPoolExecutor (max_workers=2)"]
    
    subgraph "Parallel Execution"
        Exec --> Task1["_search_single_cube(SingleCubeView A)"]
        Exec --> Task2["_search_single_cube(SingleCubeView B)"]
    end
    
    Task1 --> Merge["merged_results (text_mem, pref_mem, etc.)"]
    Task2 --> Merge
    Merge --> Final["Merged API Response"]
```

**Diagram: Parallel Multi-Cube Search Flow**

Sources: [src/memos/multi_mem_cube/composite_cube.py:46-83](), [src/memos/multi_mem_cube/views.py:8-15]()

---

## Storage Isolation and Vector DB Patterns

In a multi-tenant environment, vector database isolation is critical. MemOS supports different backends (e.g., Qdrant, Milvus) that handle isolation differently.

### Qdrant Isolation
For Qdrant, isolation is typically achieved via `collection_name` in the `QdrantVecDBConfig` [src/memos/configs/vec_db.py:24-31](). The `QdrantVecDB` implementation ensures that payload indexes for `user_name` and `memory_type` exist to support efficient filtered searches [src/memos/vec_dbs/qdrant.py:27-32]().

### Configuration Factory
The `VectorDBConfigFactory` dynamically instantiates the correct configuration based on the `backend` string, allowing the system to switch between isolated local storage and shared cloud storage (like Qdrant Cloud) seamlessly [src/memos/configs/vec_db.py:57-80]().

| Backend | Configuration Class | Key Isolation Parameter |
|---------|---------------------|-------------------------|
| Qdrant  | `QdrantVecDBConfig` [src/memos/configs/vec_db.py:24]() | `collection_name`, `path`, `url` |
| Milvus  | `MilvusVecDBConfig` [src/memos/configs/vec_db.py:45]() | `collection_name` (list), `uri` |

Sources: [src/memos/configs/vec_db.py:24-80](), [src/memos/vec_dbs/qdrant.py:21-64]()

---

## Summary of Key Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `MemCubeView` | [src/memos/multi_mem_cube/views.py]() | Protocol defining the unified interface for single and composite cubes. |
| `CompositeCubeView` | [src/memos/multi_mem_cube/composite_cube.py]() | Manages fan-out and parallel aggregation across multiple `SingleCubeView` instances. |
| `MySQLUserManager` | [src/memos/mem_user/mysql_user_manager.py]() | Manager for user and cube metadata using MySQL. |
| `MySQLPersistentUserManager` | [src/memos/mem_user/mysql_persistent_user_manager.py]() | Extended manager for persistent storage of `MOSConfig` in MySQL. |
| `VectorDBConfigFactory` | [src/memos/configs/vec_db.py]() | Factory for creating backend-specific vector database configurations. |
| `MOSCore` | [src/memos/mem_os/core.py]() | Orchestrates multiple `GeneralMemCube` instances using a thread-safe map. |

Sources: [src/memos/multi_mem_cube/views.py:8](), [src/memos/multi_mem_cube/composite_cube.py:18](), [src/memos/mem_user/mysql_user_manager.py:94](), [src/memos/mem_user/mysql_persistent_user_manager.py:36](), [src/memos/configs/vec_db.py:57](), [src/memos/mem_os/core.py:38]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/cli.py](src/memos/cli.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This guide is for developers who want to contribute to or extend MemOS. It covers environment setup, architectural patterns, extension points, testing strategies, and contribution workflows.

**Related pages:**
- For environment details, see [Development Environment Setup](#12.1)
- For architectural patterns, see [Architecture Deep Dive](#12.2)
- For adding new features, see [Extending MemOS](#12.3)
- For QA processes, see [Testing and Quality Assurance](#12.4)
- For workflow details, see [Contributing Guidelines](#12.5)

---

## Development Environment Setup

MemOS requires **Python 3.10 or higher** [pyproject.toml:11-11]() and uses **Poetry** as its primary dependency management tool [pyproject.toml:153-154](). The project supports a modular installation approach using optional dependency groups to minimize bloat for specific use cases.

### Installation and Dependencies

Developers should install the project with all development and testing tools:

```bash
# Install with all optional features and dev/test groups
poetry install --with dev,test,eval --extras all
```

**Key Dependency Groups:**
*   **Core**: Defined in the main dependencies section, including `fastapi`, `openai`, and `sqlalchemy` [pyproject.toml:38-52]().
*   **Optional Features**: Defined under `[project.optional-dependencies]`. Groups include `tree-mem` (Neo4j), `mem-scheduler` (Redis/RabbitMQ), `mem-reader` (parsers), and `pref-mem` (Milvus) [pyproject.toml:69-105]().
*   **Development & Testing**: Includes `pytest`, `ruff`, and `pre-commit` [pyproject.toml:171-187]().

For details, see [Development Environment Setup](#12.1).

**Sources:** [pyproject.toml:1-154](), [.github/workflows/python-tests.yml:46-52]()

---

## Project Structure and Module Organization

The codebase is organized into a modular hierarchy under `src/memos/`.

### System Component Map
The following diagram bridges the natural language concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Entry Points (API & CLI)"
        CLI["memos.cli:main<br/>(CLI Entry)"]
        API["memos.api.server_api:app<br/>(FastAPI App)"]
    end

    subgraph "Orchestration Layer"
        MOS["memos.mem_os.main:MOS<br/>(Inherits MOSCore)"]
        Cube["memos.mem_cube.general:GeneralMemCube<br/>(Memory Container)"]
    end

    subgraph "Memory Subsystems"
        Scheduler["memos.mem_scheduler:GeneralScheduler<br/>(Task Orchestration)"]
        Searcher["memos.memories.textual.tree_text_memory.retrieve.searcher:Searcher<br/>(Retrieval Logic)"]
        Dream["memos.dream:CommunityDreamPlugin<br/>(Consolidation)"]
    end

    subgraph "Infrastructure Adapters"
        Reranker["memos.reranker.base:BaseReranker<br/>(Ranking Interface)"]
        GraphDB["BaseGraphDB<br/>(Graph Abstraction)"]
    end

    CLI --> MOS
    API --> MOS
    MOS --> Cube
    MOS --> Scheduler
    Cube --> Searcher
    Searcher --> Reranker
    MOS --> Dream
```

The top-level package exposes `MOS`, `GeneralMemCube`, and `MOSConfig` as the primary integration symbols [src/memos/__init__.py:1-20]().

**Sources:** [src/memos/__init__.py:1-20](), [pyproject.toml:63-67](), [tests/memories/textual/test_tree_searcher.py:11-24]()

---

## Architectural Patterns

MemOS utilizes several key design patterns to maintain flexibility across different AI backends and storage providers.

### Hook-Based Extensibility
The system uses a sophisticated hook system to allow plugins and internal modules to intercept execution flows. For example, search results can be modified after reranking using `H.SEARCH_RESULTS_AFTER_RERANK` or rendered differently using `H.SEARCH_CONTEXT_RENDER` [tests/api/test_search_pipeline_hooks.py:40-50]().

### Memory Taxonomy
Memory is categorized into specific types such as `WorkingMemory` and `LongTermMemory`, which dictate how the `Searcher` and `GraphRetriever` handle retrieval scopes [tests/memories/textual/test_tree_searcher.py:54-67]().

### Reranking and Formatting
Search results undergo a pipeline of reranking [tests/memories/textual/test_tree_searcher.py:68-72]() and formatting. The `rerank_knowledge_mem` function handles the final presentation of memories, including language-specific combining of extracted content and original sources [tests/api/test_search_pipeline_hooks.py:93-120]().

For details, see [Architecture Deep Dive](#12.2).

**Sources:** [tests/api/test_search_pipeline_hooks.py:1-120](), [tests/memories/textual/test_tree_searcher.py:41-83]()

---

## Extending MemOS

MemOS is designed to be extensible in several dimensions:
*   **Plugins**: The system uses entry points to register plugins like the `dream` consolidation system [pyproject.toml:66-67]().
*   **Retrieval Strategies**: The `Searcher` supports multiple modes such as `fast` (direct retrieval) and `fine` (reasoning-based retrieval) [tests/memories/textual/test_tree_searcher.py:41-128]().
*   **Custom Rerankers**: New ranking logic can be added by implementing the `BaseReranker` interface [tests/memories/textual/test_tree_searcher.py:16-17]().

For details, see [Extending MemOS](#12.3).

---

## Testing and Quality Assurance

The project maintains high code quality through automated checks and comprehensive testing.

### Automated Linting and Formatting
MemOS uses **Ruff** for linting and formatting. The CI pipeline enforces both `ruff check` and `ruff format --check` [ .github/workflows/python-tests.yml:93-96]().

### Testing Framework
Tests are executed via **pytest** and include coverage reporting.
*   **Multi-Platform CI**: GitHub Actions run tests across Ubuntu, Windows, and macOS [ .github/workflows/python-tests.yml:27-41]().
*   **Coverage Enforcement**: The CI fails if coverage drops below a specific threshold (currently 28%) [ .github/workflows/python-tests.yml:112-112]().
*   **Mocking**: Extensive use of `unittest.mock` is encouraged for isolating components like LLMs and Graph Stores during unit testing [tests/memories/textual/test_tree_searcher.py:11-24]().

For details, see [Testing and Quality Assurance](#12.4).

**Sources:** [ .github/workflows/python-tests.yml:1-113](), [tests/memories/textual/test_tree_searcher.py:1-40]()

---

## Contribution Workflow

We welcome contributions via Pull Requests.

1.  **Issue First**: Open a Bug Report or Feature Request using the provided templates to describe the problem or enhancement [ .github/ISSUE_TEMPLATE/bug-report.yml:1-5]() [ .github/ISSUE_TEMPLATE/feature-request.yml:1-5]().
2.  **Local Verification**: Ensure all dependencies are met, especially when working on optional modules like `mem-reader` or `tree-mem` [pyproject.toml:74-98]().
3.  **PR Submission**: Use the PR template to document changes, implementation approach, and testing performed [ .github/PULL_REQUEST_TEMPLATE.md:1-38]().
4.  **Review Process**: Mention a reviewer and ensure all CI checks (linting, tests, coverage) pass before merging [ .github/PULL_REQUEST_TEMPLATE.md:32-37]().

For details, see [Contributing Guidelines](#12.5).

**Sources:** [ .github/PULL_REQUEST_TEMPLATE.md:1-38](), [ .github/ISSUE_TEMPLATE/bug-report.yml:1-65](), [ .github/ISSUE_TEMPLATE/feature-request.yml:1-38]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/cli.py](src/memos/cli.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page provides a comprehensive guide for setting up a development environment to contribute to the MemOS codebase. It covers installation via Poetry, Docker-based orchestration, dependency management, and testing infrastructure.

## Prerequisites

MemOS requires Python 3.10 or higher for local development. The codebase is designed to be platform-independent, supporting Linux, Windows, and macOS.

**Required Software:**
*   **Python**: 3.10, 3.11, 3.12, or 3.13 [[.github/workflows/python-tests.yml:37-40]()]
*   **Poetry**: >= 2.0 (for dependency management and packaging) [[pyproject.toml:168]()]
*   **Docker & Docker Compose**: For containerized service orchestration [[README_ZH.md:165]()]

**Core External Services:**
*   **Neo4j**: Primary graph database backend (Community edition supported) [[docker/.env.example:35]()]
*   **Qdrant**: Vector database backend [[docker/requirements.txt:90]()]
*   **Redis**: Required if using the distributed task queue for `GeneralScheduler` [[pyproject.toml:82]()]

Sources: [[.github/workflows/python-tests.yml:37-40]()], [[pyproject.toml:168]()], [[README_ZH.md:165]()], [[docker/.env.example:35]()], [[pyproject.toml:82]()]

## Repository Structure

The repository is organized to separate core logic, configuration, and infrastructure.

| Path | Description |
| :--- | :--- |
| `src/memos/` | Main package source code containing core modules [[pyproject.toml:167]()]. |
| `src/memos/api/` | FastAPI server implementations (`server_api.py`) and routers [[README_ZH.md:178]()]. |
| `src/memos/cli.py` | Command-line interface entry point for `memos` commands [[pyproject.toml:64]()]. |
| `docker/` | Dockerfiles, compose configs, and environment templates [[docker/docker-compose.yml:1]()]. |
| `tests/` | Pytest suite for unit and integration testing [[.github/workflows/python-tests.yml:109]()]. |

Sources: [[pyproject.toml:64, 167]()], [[README_ZH.md:178]()], [[docker/docker-compose.yml:1]()], [[.github/workflows/python-tests.yml:109]()]

## Local Development Setup

MemOS uses Poetry for dependency management, allowing for granular installation of feature-specific dependencies.

### 1. Installation via Poetry

To set up a full development environment including testing and optional features:

```bash
# Install core dependencies and all optional features
poetry install --extras all --with dev --with test --with eval
```
[[pyproject.toml:71, 161]()]

### 2. Dependency Management

The project maintains detailed requirement lists for different environments:
*   **`pyproject.toml`**: The source of truth for all dependencies, categorized by features like `tree-mem`, `mem-scheduler`, and `mem-reader` [[pyproject.toml:75-98]()].
*   **`docker/requirements.txt`**: Pin-locked dependencies for the Docker build [[docker/requirements.txt:1-127]()].
*   **`docker/requirements-full.txt`**: All transitive dependencies for production builds [[docker/requirements-full.txt:1-188]()].

Sources: [[pyproject.toml:71-161]()], [[docker/requirements.txt:1-127]()], [[docker/requirements-full.txt:1-188]()]

## Docker Orchestration

The recommended way to run the full stack (API + Databases) is via Docker Compose.

### Service Architecture

```mermaid
graph TD
    subgraph "Host_Machine"
        Client["Developer / SDK / CLI"]
    end

    subgraph "Docker_Network_memos_network"
        API["memos-api-docker<br/>memos.api.server_api:app"]
        Neo4j["neo4j-docker<br/>neo4j:5.28.1"]
        Qdrant["qdrant-docker<br/>qdrant-client:1.14.3"]
    end

    subgraph "Volumes"
        NData["neo4j_data"]
        QData["qdrant_data"]
    end

    Client -- "Port 8000" --> API
    API -- "bolt://neo4j-docker:7687" --> Neo4j
    API -- "http://qdrant-docker:6333" --> Qdrant
    Neo4j --> NData
    Qdrant --> QData
```

**Diagram: Infrastructure Entity Mapping**
This diagram maps the logical services defined in `docker-compose.yml` to their network aliases and persistent volumes.

Sources: [[docker/docker-compose.yml:1-71]()], [[docker/requirements.txt:55, 90]()]

### Starting the Environment

```bash
# 1. Copy environment template
cp docker/.env.example .env

# 2. Start services
cd docker
docker compose up -d
```
[[README_ZH.md:163-165]()]

## Configuration Management

MemOS relies on environment variables for runtime configuration. Key categories include:

*   **LLM Providers**: `OPENAI_API_KEY` and `OPENAI_API_BASE` (compatible with providers like Alibaba Cloud Bailian) [[docker/.env.example:5-8]()].
*   **Embedding**: `MOS_EMBEDDER_BACKEND` (universal_api or ollama) and `MOS_EMBEDDER_MODEL` [[docker/.env.example:21-23]()].
*   **Storage Backends**: `NEO4J_BACKEND` (neo4j-community, neo4j, nebular, or polardb) and connection URIs [[docker/.env.example:33-37]()].
*   **Scheduler**: `DEFAULT_USE_REDIS_QUEUE` for enabling Redis-based task management [[docker/.env.example:44]()].

Sources: [[docker/.env.example:1-49]()]

## Testing Infrastructure

The testing suite is powered by `pytest` and includes coverage reporting.

### Running Tests

Tests are organized within the `tests/` directory and include specialized suites for memory retrieval and CLI operations.

```bash
# Run unit tests with coverage report (threshold 28%)
poetry run pytest tests -vv --cov=src/memos --cov-fail-under=28
```
[[.github/workflows/python-tests.yml:109-112]()]

### CI/CD Integration

The project uses GitHub Actions for automated testing across multiple OS and Python versions [[.github/workflows/python-tests.yml:27-40]()].

The pipeline performs:
1.  **Dependency Validation**: Runs `scripts/check_dependencies.py` [[.github/workflows/python-tests.yml:65]()].
2.  **Linting**: Runs `ruff check` and `ruff format` [[.github/workflows/python-tests.yml:95-96]()].
3.  **Unit Tests**: Executes `pytest` with specific attention to `macos-14/15` and `ubuntu-latest` [[.github/workflows/python-tests.yml:31-34, 109]()].

Sources: [[.github/workflows/python-tests.yml:1-112]()]

## Code Quality Standards

MemOS enforces code quality via `ruff` and `pre-commit`.

### Linting and Formatting

Developers are expected to run linting checks before submitting PRs:
```bash
poetry run ruff check
poetry run ruff format --check
```
[[.github/workflows/python-tests.yml:95-96]()]

### Pre-commit Hooks

Developers should install pre-commit hooks to ensure code compliance before submission:
```bash
poetry run pre-commit install
```
[[pyproject.toml:175]()]

## Code Entity Relationship

The following diagram illustrates how the development environment entities relate to the primary code entry points.

```mermaid
classDiagram
    class DeveloperEnv {
        +Poetry "pyproject.toml"
        +Docker "docker-compose.yml"
        +Env ".env.example"
    }
    class EntryPoints {
        +memos_cli "memos.cli:main"
        +memos_api_server_api "memos.api.server_api:app"
    }
    class Core_Logic {
        +MOS "memos.mem_os.main:MOS"
        +GeneralScheduler "memos.mem_scheduler.general_scheduler:GeneralScheduler"
        +GeneralMemCube "memos.mem_cube.general:GeneralMemCube"
    }

    DeveloperEnv --> EntryPoints : "Configures & Starts"
    EntryPoints --> Core_Logic : "Initializes"
    Core_Logic --> Neo4j : "NEO4J_URI"
    Core_Logic --> Qdrant : "Qdrant Vector DB"
```

**Diagram: Environment to Code Entity Mapping**
This diagram shows the relationship between environment configuration files and the initialization of core components defined in the `memos` package.

Sources: [[pyproject.toml:64]()], [[src/memos/__init__.py:6-9]()], [[docker/.env.example:37]()]

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/api/handlers/memory_handler.py](src/memos/api/handlers/memory_handler.py)
- [src/memos/api/product_models.py](src/memos/api/product_models.py)
- [src/memos/api/routers/server_router.py](src/memos/api/routers/server_router.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [src/memos/memories/textual/tree.py](src/memos/memories/textual/tree.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/recall.py](src/memos/memories/textual/tree_text_memory/retrieve/recall.py)
- [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py](src/memos/memories/textual/tree_text_memory/retrieve/searcher.py)
- [src/memos/multi_mem_cube/single_cube.py](src/memos/multi_mem_cube/single_cube.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)

</details>



This document provides a comprehensive technical overview of the MemOS codebase architecture for developers who need to understand, modify, or extend the system. It covers the core classes, their relationships, data flow patterns, and key architectural decisions.

For higher-level system concepts, see **3. Core Concepts**. For API usage, see **5. API Reference**.

## Layered Architecture Overview

MemOS follows a layered architecture with the **Memory Scheduler** (`GeneralScheduler`) coordinating asynchronous memory processing between the API layer and storage backends.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Clients/Dashboard"]
        APIClient["API Clients"]
        CLI["CLI Interface"]
    end
    
    subgraph "API Layer - FastAPI Server"
        ProductRouter["server_router.router<br/>/product/add, /product/search"]
        Handlers["Handler Classes<br/>ChatHandler, SearchHandler, CubeHandler"]
    end
    
    subgraph "Core Memory Operating System"
        MOSCore["MOSCore<br/>Multi-cube orchestrator"]
        MOS["MOS<br/>Simple entry point"]
        MemCube["GeneralMemCube<br/>Memory container"]
        UserManager["UserManager<br/>User/Cube validation"]
    end
    
    subgraph "Memory Processing Pipeline"
        MemScheduler["GeneralScheduler<br/>Async task processing"]
        MemReader["MemReaderFactory<br/>Content extraction"]
        SchedulerFactory["SchedulerFactory<br/>Initialization"]
    end
    
    subgraph "Memory Storage Layer"
        TreeTextMem["TreeTextMemory<br/>Textual memories"]
        GraphDB["Neo4jGraphDB<br/>Graph Storage"]
        Searcher["Searcher<br/>Hybrid Retrieval"]
    end
    
    subgraph "AI/ML Services"
        LLMs["LLMFactory<br/>OpenAI/Ollama/vLLM"]
        Embedders["EmbedderFactory<br/>OpenAI/Local"]
    end
    
    WebClient --> ProductRouter
    APIClient --> ProductRouter
    CLI --> MOS
    
    ProductRouter --> Handlers
    
    Handlers --> MOSCore
    MOS --> MOSCore
    MOSCore --> MemCube
    MOSCore --> UserManager
    
    MOSCore --> MemScheduler
    MemScheduler --> MemReader
    
    MemCube --> TreeTextMem
    TreeTextMem --> GraphDB
    TreeTextMem --> Searcher
    
    MemReader --> LLMs
    MemReader --> Embedders
```

**Key Architectural Principles:**
- **Async-First Design**: The Memory Scheduler enables millisecond-level API responses through background processing by offloading tasks like `ADD_TASK_LABEL` and `MEM_READ_TASK_LABEL` [src/memos/mem_os/core.py:71-78](), [src/memos/mem_os/core.py:19-25]().
- **Multi-Backend Flexibility**: The provider matrix uses factory patterns (e.g., `LLMFactory`, `GraphStoreFactory`) to support various backends [src/memos/memories/textual/tree.py:49-56]().
- **Multi-Tenancy**: `MOSCore` provides per-user memory cubes managed via `UserManager` and an `OptimizedThreadSafeDict` for multi-user scaling [src/memos/mem_os/core.py:53-62]().
- **Interchangeable Identifiers**: The system treats `cube_id` and `mem_cube_id` as interchangeable terms for the canonical identifier of a memory container [src/memos/api/routers/server_router.py:150-155]().

**Sources:** [src/memos/mem_os/core.py:38-140](), [src/memos/api/routers/server_router.py:73-104](), [src/memos/memories/textual/tree.py:42-101]().

## Memory Scheduler Architecture

The `GeneralScheduler` is the primary orchestrator for background tasks, enabling asynchronous processing with production-grade monitoring and parallel execution.

### Scheduler Core Components

```mermaid
graph TB
    subgraph "GeneralScheduler Initialization"
        MOSCore_Init["MOSCore._initialize_mem_scheduler()"]
        MOSCore_Init --> SchedulerFactory["SchedulerFactory.from_config()"]
        SchedulerFactory --> GeneralScheduler["GeneralScheduler.start()"]
    end
    
    subgraph "Task Dispatching"
        GeneralScheduler --> ReadHandler["MEM_READ_TASK_LABEL"]
        GeneralScheduler --> AddHandler["ADD_TASK_LABEL"]
        GeneralScheduler --> QueryHandler["QUERY_TASK_LABEL"]
        GeneralScheduler --> PrefHandler["PREF_ADD_TASK_LABEL"]
    end
    
    subgraph "Monitoring & Analysis"
        GeneralScheduler --> TestMOS["MOSForTestScheduler<br/>_analyze_memory_helpfulness()"]
    end
```

**Key Scheduler Logic:**
- **Initialization**: `MOSCore` lazily initializes the scheduler, validating that the `mem_reader` has a required LLM attribute before starting the service [src/memos/mem_os/core.py:111-139]().
- **Task Submission**: The system uses `ScheduleMessageItem` to encapsulate tasks like feedback, which are then submitted to the scheduler for tracking and execution [src/memos/multi_mem_cube/single_cube.py:141-152]().
- **Helpfulness Analysis**: In testing environments, `MOSForTestScheduler` performs a "before and after" analysis of working memory quality to ensure the scheduler is improving retrieval results [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:32-48]().

**Sources:** [src/memos/mem_os/core.py:111-139](), [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py:19-166](), [src/memos/multi_mem_cube/single_cube.py:136-159]().

## Memory Operating System Layer

The MOS layer consists of `MOSCore` and its user-friendly subclass `MOS`.

### MOSCore Deep Dive

`MOSCore` manages the lifecycle of `GeneralMemCube` instances and coordinates with the `UserManager`.

- **User Validation**: Ensures users exist and are active before initializing cubes [src/memos/mem_os/core.py:64-68]().
- **Thread Safety**: Uses `OptimizedThreadSafeDict` to manage `mem_cubes` in multi-user scenarios [src/memos/mem_os/core.py:53-55]().
- **Lazy Loading**: The `mem_scheduler` is lazily initialized on first access if enabled in configuration [src/memos/mem_os/core.py:82-88]().

**Sources:** [src/memos/mem_os/core.py:38-140]().

### MOS: The High-Level Interface

The `MOS` class provides a simpler interface for developers, including auto-configuration and Chain-of-Thought (CoT) enhancement.

- **Auto-Configuration**: `MOS.simple()` allows for one-line initialization using environment variables like `OPENAI_API_KEY` [src/memos/mem_os/main.py:79-106]().
- **CoT Enhancement**: When `PRO_MODE` is enabled, the `chat` method uses `_chat_with_cot_enhancement` to decompose complex queries into sub-questions [src/memos/mem_os/main.py:108-130]().
- **Query Decomposition**: Complex queries are processed via `cot_decompose` and answers are aggregated using `get_sub_answers` before final synthesis [src/memos/mem_os/main.py:157-185]().

**Sources:** [src/memos/mem_os/main.py:24-185]().

## Memory Search and Retrieval System

The retrieval system uses a hybrid approach combining graph-based lookups and vector similarity.

### Hybrid Retrieval Flow

```mermaid
sequenceDiagram
    participant S as Searcher
    participant P as TaskGoalParser
    participant R as GraphMemoryRetriever
    participant G as Neo4jGraphDB
    participant E as OllamaEmbedder
    participant RK as BaseReranker

    S->>P: parse_task(query)
    P-->>S: parsed_goal (keys, intent)
    S->>R: retrieve(parsed_goal, query_embedding)
    par Graph Recall
        R->>G: _graph_recall(parsed_goal)
    and Vector Recall
        R->>E: embed_query(query)
        E-->>R: embedding
        R->>G: _vector_recall(embedding)
    end
    R-->>S: combined_results
    S->>RK: rerank(combined_results)
    RK-->>S: final_ranked_memories
```

**Key Search Components:**
- **Searcher**: The main entry point for retrieval, coordinating goal parsing, recall, and reranking [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:105-155]().
- **GraphMemoryRetriever**: Implements hybrid recall by executing graph-based lookups and vector similarity searches in parallel using `ContextThreadPoolExecutor` [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:133-176]().
- **Tree Structure Formatting**: Results are often converted into a tree structure for the frontend, utilizing `convert_graph_to_tree_forworkmem` to balance memory types like `WorkingMemory`, `LongTermMemory`, and `UserMemory` [src/memos/api/handlers/memory_handler.py:58-75]().

**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-155](), [src/memos/memories/textual/tree_text_memory/retrieve/recall.py:61-184](), [src/memos/api/handlers/memory_handler.py:31-96]().

## Memory Storage Backends

MemOS abstracts storage through the `BaseGraphDB` and `BaseTextMemory` interfaces.

### Configuration and Merging
When memory cubes are registered, MemOS handles configuration merging to preserve user-specific settings while updating system-wide parameters [src/memos/mem_cube/utils.py:34-57]().

- **Backend Migration**: If a `graph_db` backend changes (e.g., Neo4j to PolarDB), the system attempts to migrate configuration fields while preserving `user_name` and `use_multi_db` settings [src/memos/mem_cube/utils.py:77-96]().
- **TreeTextMemory**: A sophisticated implementation that manages memory types through a `MemoryManager` and supports reorganize operations to maintain memory quality [src/memos/memories/textual/tree.py:76-88]().

**Sources:** [src/memos/mem_cube/utils.py:34-164](), [src/memos/memories/textual/tree.py:39-101]().

## Component Initialization and Factories

MemOS uses a factory-based initialization sequence to build its complex dependency graph.

| Provider Category | Base Class | Factory Class | Example Backends |
| :--- | :--- | :--- | :--- |
| **LLM** | `BaseLLM` | `LLMFactory` | `openai`, `ollama`, `vllm`, `azure` |
| **Embedder** | `BaseEmbedder` | `EmbedderFactory` | `ollama`, `sentence_transformer` |
| **Graph DB** | `BaseGraphDB` | `GraphStoreFactory` | `neo4j`, `polardb`, `postgres` |
| **Memory** | `BaseTextMemory` | `MemoryFactory` | `general_text`, `tree_text` |
| **Scheduler** | `BaseScheduler` | `SchedulerFactory` | `general`, `optimized` |

**Implementation Pattern:**
Every provider follows a pattern involving a base abstract class, a factory registry, and a Pydantic config. This allows `MOSCore` to swap storage backends or model providers without changing orchestration logic [src/memos/mem_os/core.py:49-50](), [src/memos/memories/textual/tree.py:49-56]().

**Sources:** [src/memos/mem_os/core.py:38-140](), [src/memos/memories/textual/tree.py:42-101](), [src/memos/api/routers/server_router.py:73-104]().

---

# Page: Extending MemOS

# Extending MemOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memos/dream/plugin.py](src/memos/dream/plugin.py)
- [src/memos/dream/search.py](src/memos/dream/search.py)
- [src/memos/plugins/README.md](src/memos/plugins/README.md)
- [src/memos/plugins/base.py](src/memos/plugins/base.py)
- [src/memos/plugins/component_bootstrap.py](src/memos/plugins/component_bootstrap.py)
- [src/memos/plugins/hook_defs.py](src/memos/plugins/hook_defs.py)
- [src/memos/plugins/manager.py](src/memos/plugins/manager.py)
- [src/memos/reranker/base.py](src/memos/reranker/base.py)
- [src/memos/reranker/concat.py](src/memos/reranker/concat.py)
- [src/memos/reranker/cosine_local.py](src/memos/reranker/cosine_local.py)
- [src/memos/reranker/factory.py](src/memos/reranker/factory.py)
- [src/memos/reranker/http_bge.py](src/memos/reranker/http_bge.py)
- [src/memos/reranker/http_bge_strategy.py](src/memos/reranker/http_bge_strategy.py)
- [src/memos/reranker/noop.py](src/memos/reranker/noop.py)
- [src/memos/reranker/strategies/__init__.py](src/memos/reranker/strategies/__init__.py)
- [src/memos/reranker/strategies/base.py](src/memos/reranker/strategies/base.py)
- [src/memos/reranker/strategies/concat_background.py](src/memos/reranker/strategies/concat_background.py)
- [src/memos/search/__init__.py](src/memos/search/__init__.py)
- [src/memos/search/search_service.py](src/memos/search/search_service.py)
- [tests/dream/test_context_recall.py](tests/dream/test_context_recall.py)
- [tests/plugins/test_plugin_component_init.py](tests/plugins/test_plugin_component_init.py)
- [tests/search/test_resolve_filter_for_cube.py](tests/search/test_resolve_filter_for_cube.py)

</details>



This guide provides technical documentation for developers who want to extend MemOS with custom components. It covers the factory-based extension points, base class contracts, the plugin system, and hook-based extensibility.

For general development setup and architecture, see [Development Environment](12.1) and [Architecture Deep Dive](12.2).

---

## Extension Points Overview

MemOS uses a factory-based architecture that allows extension through:

1.  **Storage Backends**: Custom graph databases and vector stores via `GraphStoreFactory` [src/memos/graph_dbs/factory.py:16-16]().
2.  **Memory Readers**: Custom extraction strategies and LLM-based parsers via `MemReaderFactory` [src/memos/mem_reader/factory.py:16-16]().
3.  **AI Components**: Custom LLMs [src/memos/llms/factory.py:17-17](), embedders [src/memos/embedders/factory.py:15-15](), and rerankers [src/memos/reranker/factory.py:23-23]().
4.  **Plugins & Hooks**: System-wide behavior modification via `MemOSPlugin` and `trigger_single_hook` [src/memos/plugins/base.py:16-16](), [src/memos/plugins/hooks.py:14-14]().

**System Component Initialization Flow**

```mermaid
graph TD
    subgraph "Initialization [src/memos/api/handlers/component_init.py]"
        Start["init_server()"] --> BuildCfg["build_graph_db_config()<br/>build_llm_config()<br/>build_embedder_config()"]
        BuildCfg --> Factory["GraphStoreFactory.from_config()<br/>LLMFactory.from_config()<br/>EmbedderFactory.from_config()"]
        Factory --> PluginContext["build_plugin_context()"]
        PluginContext --> PM_Init["plugin_manager.init_components(context)"]
    end

    subgraph "Plugin Lifecycle [src/memos/plugins/manager.py]"
        PM_Init --> Discover["plugin_manager.discover()"]
        Discover --> OnLoad["plugin.on_load()"]
        OnLoad --> InitComp["plugin.init_components(context)"]
        InitComp --> InitApp["plugin.init_app()"]
    end
```
Sources: [src/memos/api/handlers/component_init.py:109-192](), [src/memos/plugins/manager.py:100-164]()

---

## Plugin System and Hooks

MemOS features a robust plugin system that allows contributors to add FastAPI routes, middleware, and Hook callbacks without modifying core request handlers [src/memos/plugins/README.md:5-8]().

### Plugin Lifecycle
All plugins inherit from `MemOSPlugin` [src/memos/plugins/base.py:15-15](). The lifecycle methods are:
1.  `on_load()`: Lightweight state setup and Hook registration [src/memos/plugins/base.py:71-72]().
2.  `init_components(context)`: Access shared runtime components like scheduler handles [src/memos/plugins/base.py:77-78]().
3.  `init_app()`: Register routers and middleware with the FastAPI app [src/memos/plugins/base.py:74-75]().
4.  `on_shutdown()`: Resource cleanup [src/memos/plugins/base.py:80-81]().

### Hook System
Hooks allow plugins to intercept and modify data flow at specific points. Hooks are declared in the `H` class constants [src/memos/plugins/hook_defs.py:64-94]().

| Hook Name | Description | Parameters |
| :--- | :--- | :--- |
| `H.ADD_AFTER` | Triggered after memory addition | `request`, `result` |
| `H.SEARCH_MEMORY_RESULTS` | Merge results before reranking | `handler`, `search_req`, `results` |
| `H.MEMORY_ITEMS_AFTER_FINE_EXTRACT` | Post-process LLM extraction | `items`, `user_context`, `mem_reader` |
| `H.DREAM_EXECUTE` | Execute Dream consolidation | `mem_cube_id`, `user_id`, `signal_snapshot` |

Sources: [src/memos/plugins/hook_defs.py:64-185](), [src/memos/plugins/README.md:22-88]()

---

## Adding Custom Rerankers

MemOS supports multiple reranking backends to refine retrieval results. Rerankers are instantiated via `RerankerFactory.from_config()` [src/memos/reranker/factory.py:24-26]().

**Reranker Implementation Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space [src/memos/reranker/]"
        Factory["RerankerFactory"]
        Base["BaseReranker"]
        Cosine["CosineLocalReranker"]
        BGE["HTTPBGEReranker"]
        Strategy["HTTPBGERerankerStrategy"]
    end

    subgraph "Natural Language Space"
        User["User Configuration"]
        Backend["'cosine_local'"]
        URL["'http_bge'"]
        Strat["'http_bge_strategy'"]
    end

    User --> Factory
    Factory -- "backend == 'cosine'" --> Cosine
    Factory -- "backend == 'bge'" --> BGE
    Factory -- "backend == 'bge_strategy'" --> Strategy
    Cosine -- "inherits" --> Base
    BGE -- "inherits" --> Base
    Strategy -- "inherits" --> Base
```
Sources: [src/memos/reranker/factory.py:23-72](), [src/memos/reranker/cosine_local.py:52-52](), [src/memos/reranker/http_bge_strategy.py:52-52]()

### Implementation Example: CosineLocalReranker
The `CosineLocalReranker` implements local vector similarity. It can apply weights to different metadata fields (e.g., `background` levels like topic, concept, fact) [src/memos/reranker/cosine_local.py:53-60]().

### Strategy-based Reranking
The `HTTPBGERerankerStrategy` allows for more complex document preparation via `RerankerStrategyFactory` [src/memos/reranker/http_bge_strategy.py:125-125](). It supports merging memory items with original dialogue history using `concat_original_source` [src/memos/reranker/concat.py:70-73]().

Sources: [src/memos/reranker/cosine_local.py:63-110](), [src/memos/reranker/http_bge_strategy.py:163-165](), [src/memos/reranker/concat.py:85-103]()

---

## Extending Memory Consolidation (Dream System)

The Dream system consolidates memories using a modular pipeline. Developers can extend it by implementing new strategies in the `AbstractDreamPipeline` [src/memos/dream/plugin.py:56-63]().

**Dream Pipeline Stages**
*   `MotiveFormation`: Decides what needs consolidation [src/memos/dream/plugin.py:58-58]().
*   `DirectRecall`: Retrieves relevant memories for the consolidation context [src/memos/dream/plugin.py:59-59]().
*   `ConsolidationReasoning`: Performs LLM-based reasoning [src/memos/dream/plugin.py:60-60]().
*   `StructuredDiarySummary`: Generates a human-readable diary [src/memos/dream/plugin.py:61-61]().
*   `DreamPersistence`: Handles the final storage of consolidated memories [src/memos/dream/plugin.py:62-62]().

The `CommunityDreamPlugin` registers hooks like `H.DREAM_EXECUTE` and `H.SEARCH_MEMORY_RESULTS` to wire these stages into the asynchronous scheduler and search flow [src/memos/dream/plugin.py:67-68]().

Sources: [src/memos/dream/plugin.py:36-74](), [src/memos/plugins/hook_defs.py:174-185]()

---

## Best Practices for Extension

1.  **Singleton Factories**: Use the `@singleton_factory("FactoryName")` decorator to ensure component instances are cached and reused [src/memos/reranker/factory.py:25-25]().
2.  **Hook Safety**: Register callbacks for specific hook points defined in `H` to avoid direct modification of core logic [src/memos/plugins/base.py:47-57]().
3.  **Discovery via Entry Points**: Register new plugins in `pyproject.toml` under the `memos.plugins` group to enable automatic discovery by the `PluginManager` [src/memos/plugins/README.md:36-39](), [src/memos/plugins/manager.py:19-19]().
4.  **Priority Resolution**: When multiple plugins provide the same logical name, the `PluginManager` uses the `priority` attribute to resolve conflicts [src/memos/plugins/manager.py:52-98]().

Sources: [src/memos/plugins/manager.py:175-175](), [src/memos/reranker/factory.py:9-9](), [src/memos/plugins/base.py:30-30]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [Makefile](Makefile)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/cli.py](src/memos/cli.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This document covers testing strategies, quality assurance practices, and evaluation frameworks in MemOS. It focuses on unit testing patterns, integration testing for distributed components, and the comprehensive evaluation system used to benchmark MemOS against other memory frameworks.

## Testing Philosophy and Infrastructure

MemOS employs a multi-layered testing strategy that combines traditional software testing (unit, integration, E2E) with LLM-based evaluation benchmarks. The infrastructure is automated via GitHub Actions to ensure cross-platform compatibility and dependency integrity.

### CI/CD and Build Validation

The project uses GitHub Actions to validate the codebase across multiple environments.

*   **Multi-Platform Matrix**: Tests run on `ubuntu-latest`, `windows-latest`, `macos-14`, and `macos-15` [.github/workflows/python-tests.yml:30-34]().
*   **Python Version Support**: Compatibility is verified for Python 3.10 through 3.13 [.github/workflows/python-tests.yml:37-40]().
*   **Dependency Integrity**: A specialized script `scripts/check_dependencies.py` ensures no top-level optional dependencies are accidentally required [.github/workflows/python-tests.yml:63-65]().
*   **Installation Testing**: The workflow builds both `sdist` and `wheel` packages and tests their installation on all target operating systems [.github/workflows/python-tests.yml:66-87]().

### Quality Gates

| Gate | Tool | Configuration |
| :--- | :--- | :--- |
| **Linting** | Ruff | `ruff check` [.github/workflows/python-tests.yml:95]() |
| **Formatting** | Ruff | `ruff format --check` [.github/workflows/python-tests.yml:96]() |
| **Unit Testing** | PyTest | `pytest tests -vv` [.github/workflows/python-tests.yml:109]() |
| **Coverage** | pytest-cov | Minimum threshold: 28% [.github/workflows/python-tests.yml:112]() |

**Sources:** [.github/workflows/python-tests.yml:1-112]()

---

## Storage and Backend Validation

Testing backend implementations like Neo4j, PolarDB, and PostgreSQL involves verifying isolation modes and vector search integrity.

### Backend Testing Utilities
MemOS provides utility functions to generate random data for backend testing, such as `generate_vector` which creates random embedding vectors for PolarDB testing [src/memos/graph_dbs/polardb.py:75-77]().

### Multi-Tenant Isolation Tests
Backends are tested for two primary isolation modes:
1.  **Physical Isolation**: `use_multi_db = True`. Each tenant gets a dedicated database instance [src/memos/configs/graph_db.py:36-39]().
2.  **Logical Isolation**: `use_multi_db = False`. Tenants share a database but nodes are tagged with `user_name` [src/memos/configs/graph_db.py:41-44]().

### Integration Example: Neo4j
The `examples/basic_modules/neo4j_example.py` serves as a living test for Neo4j integration, demonstrating:
*   Instantiating the store via `GraphStoreFactory.from_config` [examples/basic_modules/neo4j_example.py:58-59]().
*   Creating memory nodes with `TextualMemoryItem` and `TreeNodeTextualMemoryMetadata` [examples/basic_modules/neo4j_example.py:82-105]().
*   Linking nodes via `graph.add_edge` to verify relationship persistence [examples/basic_modules/neo4j_example.py:190]().

**Sources:** [src/memos/graph_dbs/polardb.py:75-77](), [src/memos/configs/graph_db.py:17-81](), [examples/basic_modules/neo4j_example.py:45-190]()

---

## Configuration and Quality Assurance Tools

MemOS ensures quality through strict configuration validation and developer-friendly automation.

### Dynamic Configuration Validation
The `NacosConfigManager` provides real-time configuration watching and type-safe parsing for system settings [.src/memos/api/config.py:96-170](). It handles sensitive data by masking keys like `PASSWORD` or `SECRET` in logs [.src/memos/api/config.py:34-58]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Config_Source"
        "Validation_Rules"
    end

    subgraph "Code_Entity_Space"
        NCM["NacosConfigManager"]
        Parse["parse_properties()"]
        Watch["start_config_watch()"]
        UpdateEnv["_update_env_from_dict()"]
        GDBCF["GraphDBConfigFactory"]
    end

    "Config_Source" -- "watched_by" --> Watch
    Watch -- "calls" --> Parse
    Parse -- "updates" --> UpdateEnv
    UpdateEnv -- "populates" --> GDBCF
    GDBCF -- "enforces" --> "Validation_Rules"
```
**Sources:** [src/memos/api/config.py:31-196](), [src/memos/configs/graph_db.py:73-81]()

### Developer Quality Tools
The project includes a `Makefile` to standardize quality checks across local development environments.

| Command | Action |
| :--- | :--- |
| `make install` | Installs dependencies including `test` groups |
| `make test` | Executes PyTest suite |
| `make format` | Runs Ruff formatter |

### Contribution Quality Gates
The `PULL_REQUEST_TEMPLATE.md` enforces a checklist for every code change:
*   **Type of Change**: Must be categorized (Bug fix, New feature, etc.) [.github/PULL_REQUEST_TEMPLATE.md:7-15]().
*   **Testing Evidence**: Contributors must describe the unit tests or manual steps taken to verify the change [.github/PULL_REQUEST_TEMPLATE.md:17-23]().
*   **Self-Review**: Requires verification of code comments in complex areas [.github/PULL_REQUEST_TEMPLATE.md:27-28]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Bug_Report"
        "Feature_Request"
    end

    subgraph "Code_Entity_Space"
        B_TPL["bug-report.yml"]
        F_TPL["feature-request.yml"]
        PR_TPL["PULL_REQUEST_TEMPLATE.md"]
        Checklist["Pre-submission checklist"]
    end

    "Bug_Report" --> B_TPL
    "Feature_Request" --> F_TPL
    B_TPL --> Checklist
    F_TPL --> Checklist
    Checklist -- "leads_to" --> PR_TPL
```
**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-37](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-64](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-37]()

---

## Quality Assurance in Data Flows

MemOS implements sanitization and validation at the database interface layer to prevent query injection and data corruption.

### Data Sanitization
The `BaseGraphDB` provides `_validate_return_fields` to ensure only alphanumeric characters and underscores are used in field names, preventing injection [.src/memos/graph_dbs/base.py:17-31](). Backend-specific sanitizers, like `_sanitize_neo4j_metadata`, ensure data types are compatible with specific storage engines (e.g., converting dicts to JSON strings for Neo4j) [.src/memos/graph_dbs/neo4j.py:94-96]().

### Connection Reliability
For high-performance backends like PolarDB, the system implements:
*   **Connection Pooling**: Managed via `psycopg2.pool` with configurable `maxconn` [.src/memos/graph_dbs/polardb.py:165-192]().
*   **Health Checks**: Optional `SELECT 1` checks to verify connection viability before use [.src/memos/graph_dbs/polardb.py:167]().
*   **Warm-up Logic**: `warm_up_on_startup_by_full` to reduce first-query latency by pre-planning search queries [.src/memos/graph_dbs/polardb.py:168-186]().

**Sources:** [src/memos/graph_dbs/base.py:17-31](), [src/memos/graph_dbs/neo4j.py:75-98](), [src/memos/graph_dbs/polardb.py:135-192]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/backend-dev.md](.claude/agents/backend-dev.md)
- [.claude/agents/code-reviewer.md](.claude/agents/code-reviewer.md)
- [.claude/agents/design-reviewer.md](.claude/agents/design-reviewer.md)
- [.claude/agents/explorer.md](.claude/agents/explorer.md)
- [.claude/agents/integration-tester.md](.claude/agents/integration-tester.md)
- [.codex/agents/backend-dev.toml](.codex/agents/backend-dev.toml)
- [.codex/agents/code-reviewer.toml](.codex/agents/code-reviewer.toml)
- [.codex/agents/design-reviewer.toml](.codex/agents/design-reviewer.toml)
- [.codex/agents/explorer.toml](.codex/agents/explorer.toml)
- [.codex/agents/integration-tester.toml](.codex/agents/integration-tester.toml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [src/memos/cli.py](src/memos/cli.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page provides comprehensive guidelines for contributing code, documentation, and other improvements to the MemOS project. It covers code style standards, development workflow, testing requirements, pull request processes, and quality assurance practices.

For information about setting up your development environment, see [Development Environment Setup](#12.1). For architectural patterns and design decisions, see [Architecture Deep Dive](#12.2).

---

## Code Style and Formatting Standards

MemOS enforces consistent code style across the Python and TypeScript codebases using automated linting and formatting tools.

### Python Code Standards

The project uses **Ruff** as the primary linter and formatter for Python code. Ruff is configured to enforce modern Python best practices and maintain consistency across the codebase.

#### Ruff Configuration

Key configuration details (defined in `pyproject.toml`):
- **Line length**: 100 characters maximum [[pyproject.toml:217]()]
- **Target version**: Python 3.10+ [[pyproject.toml:218]()]
- **Auto-fix**: Automatically fixes issues where possible [[pyproject.toml:216]()]

#### Enabled Linting Rules

The following rule categories are enabled [[pyproject.toml:219-232]()]:

| Rule Code | Category | Purpose |
|-----------|----------|---------|
| `B` | flake8-bugbear | Catches common bugs and design problems |
| `C4` | flake8-comprehensions | Improves list/dict/set comprehensions |
| `ERA` | flake8-eradicate | Removes commented-out code |
| `I` | isort | Organizes imports |
| `N` | pep8-naming | Enforces PEP 8 naming conventions |
| `PIE` | flake8-pie | Miscellaneous linting improvements |
| `PGH` | pygrep | Catches anti-patterns via regex |
| `RUF` | ruff-specific | Ruff's own checks |
| `SIM` | flake8-simplify | Simplifies code |
| `TC` | flake8-type-checking | Type-checking import optimization |
| `TID` | flake8-tidy-imports | Import style enforcement |
| `UP` | pyupgrade | Modernizes Python code |

#### Import Organization

Ruff's isort integration organizes imports with the following rules:
- **1 line between import types** (standard library, third-party, local) [[pyproject.toml:237]()]
- **2 lines after all imports** before code begins [[pyproject.toml:238]()]

#### Ignored Rules

Two rules are intentionally ignored:
- `RUF001`: Allows ambiguous Unicode characters in strings (for multilingual support) [[pyproject.toml:234]()]
- `PGH003`: Allows blanket type ignores (for gradual typing adoption) [[pyproject.toml:235]()]

**Sources**: [[pyproject.toml:211-239]()]

---

### TypeScript Code Standards

The OpenClaw plugin component uses ESLint for TypeScript code quality.

```json
{
  "scripts": {
    "lint": "eslint src --ext .ts"
  }
}
```

[[apps/memos-local-openclaw/package.json:28]()]

**Sources**: [[apps/memos-local-openclaw/package.json:1-62]()]

---

## Development Workflow

### Setting Up Pre-commit Hooks

MemOS uses `pre-commit` to run automated checks before each commit, ensuring code quality and preventing common issues.

#### Installation and Execution

The project provides a `Makefile` to simplify setup and formatting [[Makefile:1-42]()]:

```bash
# Install dependencies and pre-commit hooks
make install

# Manually run ruff checks and formatting
make format

# Manually run all pre-commit hooks
make pre_commit
```

**Workflow Diagram: Pre-commit Hook Execution**

```mermaid
flowchart TB
    ["Developer_makes_changes"] --> ["git_commit"]
    ["git_commit"] --> ["pre-commit_hooks_execute"]
    
    subgraph "Hooks_Pipeline"
    ["Ruff_linting"]
    ["Ruff_formatting"]
    ["Import_sorting"]
    ["Whitespace_cleanup"]
    end
    
    ["pre-commit_hooks_execute"] --> ["Ruff_linting"]
    ["pre-commit_hooks_execute"] --> ["Ruff_formatting"]
    ["pre-commit_hooks_execute"] --> ["Import_sorting"]
    ["pre-commit_hooks_execute"] --> ["Whitespace_cleanup"]
    
    ["Ruff_linting"] --> Pass{All_checks_pass?}
    ["Ruff_formatting"] --> Pass
    ["Import_sorting"] --> Pass
    ["Whitespace_cleanup"] --> Pass
    
    Pass -->|Yes| ["Commit_created"]
    Pass -->|No| ["Commit_blocked_Fix_issues"]
    ["Commit_blocked_Fix_issues"] -->|Fix_and_retry| ["git_commit"]
```

**Sources**: [[Makefile:3-5](), [Makefile:31-36](), [pyproject.toml:160-165]()]

---

### Issue and Feature Lifecycle

Before submitting code, contributors should interact with the community through structured templates:

1.  **Bug Reports**: Use the `bug-report.yml` template, providing reproduction steps and environment info (Python version, OS, MemOS version) [[.github/ISSUE_TEMPLATE/bug-report.yml:1-64]()].
2.  **Feature Requests**: Use the `feature-request.yml` template to state the problem and your willingness to implement it [[.github/ISSUE_TEMPLATE/feature-request.yml:1-37]()].
3.  **Discussions**: Join the Discord or WeChat groups for real-time collaboration [[.github/ISSUE_TEMPLATE/config.yml:1-14]()].

**Sources**: [[.github/ISSUE_TEMPLATE/bug-report.yml:1-64](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-37]()]

---

## Testing Requirements

MemOS uses `pytest` for Python testing and `vitest` for TypeScript testing. All contributions must include appropriate test coverage.

### Running Python Tests

The `Makefile` defines several test targets:

| Command | Action |
|---------|--------|
| `make test` | Runs basic pytest suite [[Makefile:15-16]()] |
| `make test-cov` | Runs tests with coverage report in terminal and HTML [[Makefile:25-29]()] |
| `make test-report` | Runs tests with durations and HTML report [[Makefile:18-23]()] |

#### Pytest Configuration

The project uses the following pytest settings in `pyproject.toml` [[pyproject.toml:199-209]()]:
- **Async mode**: `auto` detects and runs async tests [[pyproject.toml:204]()]
- **Python path**: Sets `src` as the base path [[pyproject.toml:205]()]
- **Coverage Threshold**: CI enforces a minimum coverage (currently set to 28% for the whole repo) [[.github/workflows/python-tests.yml:112]()]

### Test Organization

The codebase includes specialized test suites:
- **CLI Tests**: Verifies `memos` command line functionality like `download_examples` and `export_openapi` [[tests/test_cli.py:1-106]()].
- **User Management Tests**: Verifies `UserManager` operations, database initialization, and role assignments [[tests/mem_user/test_mem_user.py:1-210]()].

**Natural Language to Code Entity Mapping: Test System**

```mermaid
graph LR
    subgraph "Test_Execution_CLI"
        ["memos_CLI"] -- "calls" --> ["export_openapi()"]
        ["memos_CLI"] -- "calls" --> ["download_examples()"]
    end

    subgraph "Test_Code_Space"
        ["tests/test_cli.py"] -- "validates" --> ["export_openapi"]
        ["tests/test_cli.py"] -- "validates" --> ["download_examples"]
        ["tests/mem_user/test_mem_user.py"] -- "validates" --> ["UserManager_class"]
    end

    subgraph "Code_Entities"
        ["export_openapi"] -- "defined_in" --> ["src/memos/cli.py"]
        ["download_examples"] -- "defined_in" --> ["src/memos/cli.py"]
        ["UserManager_class"] -- "defined_in" --> ["src/memos/mem_user/user_manager.py"]
    end
```

**Sources**: [[Makefile:15-29](), [tests/test_cli.py:1-106](), [tests/mem_user/test_mem_user.py:20-115]()]

---

## Pull Request Process

### PR Submission Checklist

When opening a PR, the `PULL_REQUEST_TEMPLATE.md` requires the following information [[.github/PULL_REQUEST_TEMPLATE.md:1-37]()]:

1.  **Description**: Summary of changes and problem solved.
2.  **Related Issue**: Must link to a GitHub issue using `Fixes #issue_number`.
3.  **Type of Change**: Bug fix, New feature, Breaking change, Refactor, or Documentation.
4.  **Test Verification**: Instructions on how the change was tested (Unit Test, Script, or Pipeline).
5.  **Checklist**: Self-review, comments in hard areas, and documentation updates in `MemOS-Docs`.

### CI Pipeline

The CI pipeline (`python-tests.yml`) runs on push/PR to `main`, `dev`, `feat/*`, and `test` branches [[.github/workflows/python-tests.yml:9-24]()].

**CI Execution Flow**

```mermaid
sequenceDiagram
    participant Dev as "Contributor"
    participant GH as "GitHub Actions"
    
    Dev->>GH: Push to feat/* branch
    GH->>GH: Install poetry & dependencies
    GH->>GH: Run ruff check & format --check
    GH->>GH: Run pytest with coverage
    GH->>GH: Build sdist and wheel
    GH->>GH: Test installation on Linux/Windows/Mac
    Note over GH: Matrix: Python 3.10 to 3.13
    GH-->>Dev: Report Pass/Fail Status
```

**Sources**: [[.github/PULL_REQUEST_TEMPLATE.md:1-37](), [.github/workflows/python-tests.yml:25-112]()]

---

## AI Sub-Agents and Roles

MemOS utilizes specialized AI sub-agents to assist in the development process. These are defined in `.claude/agents/` and `.codex/agents/` [[AGENTS.md:36]()].

| Agent Name | Role | Responsibilities |
|------------|------|------------------|
| `backend-dev` | Implementation | Writes code under `src/memos/`, strictly follows TDD, and self-checks against backend checklist [[.claude/agents/backend-dev.md:3-13]()]. |
| `explorer` | Investigation | Read-only agent that traces call chains and gathers evidence under `src/memos/` [[.claude/agents/explorer.md:3-14]()]. |
| `design-reviewer` | Design Quality | Reviews design docs across architecture, interface, performance, and security [[.codex/agents/design-reviewer.toml:2-15]()]. |
| `code-reviewer` | Code Quality | Reviews diffs for contract consistency, typing, and optional-dependency handling [[.claude/agents/code-reviewer.md:3-21]()]. |
| `integration-tester` | Validation | Authors and executes pytest cases under `tests/` based on requirements [[.claude/agents/integration-tester.md:3-13]()]. |

### Contribution Boundaries

- **TDD Requirement**: The `backend-dev` agent must write a failing test first (RED), followed by a minimal implementation (GREEN), then refactor (REFACTOR) [[.claude/agents/backend-dev.md:9]()].
- **Optional Dependencies**: Usage of packages like `neo4j`, `redis`, `pika`, or `pymilvus` must be guarded with `try/except ImportError` and declared in `pyproject.toml` extras [[.claude/agents/backend-dev.md:17](), [.claude/agents/code-reviewer.md:16]()].
- **Logging**: Use `memos.log.get_logger(__name__)`. Sensitive data must be redacted, and trace info should be routed through `memos.context.context` [[.claude/agents/backend-dev.md:19](), [.claude/agents/code-reviewer.md:19]()].

**Natural Language to Code Entity Mapping: Agent Framework**

```mermaid
graph TD
    subgraph "Natural_Language_Intent"
        ["Add_New_Provider"]
        ["Review_Pull_Request"]
        ["Trace_Bug_Location"]
    end

    subgraph "Agent_Entity_Space"
        ["backend-dev"] -- "implements" --> ["Add_New_Provider"]
        ["code-reviewer"] -- "reviews" --> ["Review_Pull_Request"]
        ["explorer"] -- "investigates" --> ["Trace_Bug_Location"]
    end

    subgraph "Configuration_Space"
        ["backend-dev"] -- "rules_in" --> [".claude/agents/backend-dev.md"]
        ["code-reviewer"] -- "rules_in" --> [".claude/agents/code-reviewer.md"]
        ["explorer"] -- "rules_in" --> [".claude/agents/explorer.md"]
    end
```

**Sources**: [[AGENTS.md:36](), [.claude/agents/backend-dev.md:1-40](), [.claude/agents/explorer.md:1-35](), [.codex/agents/design-reviewer.toml:1-27](), [.claude/agents/code-reviewer.md:1-40](), [.claude/agents/integration-tester.md:1-39]()]

---

## Dependency Management

MemOS uses **Poetry** for Python dependency management.

### Adding Dependencies

1.  **Core**: `poetry add <package>` [[pyproject.toml:38-51]()]
2.  **Extras**: Add to `[project.optional-dependencies]` in `pyproject.toml` [[pyproject.toml:75-135]()].
3.  **Dev/Test**: `poetry add --group dev <package>` [[pyproject.toml:160-174]()].

### Dependency Verification

The project includes a script `scripts/check_dependencies.py` which is executed during CI to ensure no top-level optional dependencies are accidentally included in the core build [[.github/workflows/python-tests.yml:65]()]

**Sources**: [[pyproject.toml:38-174](), [.github/workflows/python-tests.yml:60-65]()]

---

## Documentation Standards

### Python Docstring Format

Use Google-style docstrings. All public functions must include type hints and clear descriptions of parameters and return values.

### CLI and API Documentation

New API endpoints must be exportable via the CLI. The `memos export_openapi` command generates the `openapi.json` file used for documentation [[src/memos/cli.py:14-34]()].

```bash
# Export latest API schema
make openapi
```

**Sources**: [[src/memos/cli.py:14-34](), [Makefile:41-42]()]

---

## Summary of Contribution Commands

| Task | Command | Source |
|------|---------|--------|
| Install Environment | `make install` | [[Makefile:3]()] |
| Run Tests | `make test` | [[Makefile:15]()] |
| Format Code | `make format` | [[Makefile:31]()] |
| Start API Server | `make serve` | [[Makefile:38]()] |
| Export OpenAPI | `make openapi` | [[Makefile:41]()] |
| Download Examples | `memos download_examples` | [[src/memos/cli.py:88]()] |

**Sources**: [[Makefile:1-42](), [src/memos/cli.py:77-113]()]

---

# Page: OpenClaw Plugin Integration

# OpenClaw Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/README.md](apps/memos-local-openclaw/README.md)
- [apps/memos-local-openclaw/index.ts](apps/memos-local-openclaw/index.ts)
- [apps/memos-local-openclaw/package.json](apps/memos-local-openclaw/package.json)
- [apps/memos-local-openclaw/src/client/connector.ts](apps/memos-local-openclaw/src/client/connector.ts)
- [apps/memos-local-openclaw/src/config.ts](apps/memos-local-openclaw/src/config.ts)
- [apps/memos-local-openclaw/src/hub/server.ts](apps/memos-local-openclaw/src/hub/server.ts)
- [apps/memos-local-openclaw/src/ingest/providers/index.ts](apps/memos-local-openclaw/src/ingest/providers/index.ts)
- [apps/memos-local-openclaw/src/recall/engine.ts](apps/memos-local-openclaw/src/recall/engine.ts)
- [apps/memos-local-openclaw/src/storage/sqlite.ts](apps/memos-local-openclaw/src/storage/sqlite.ts)
- [apps/memos-local-openclaw/src/types.ts](apps/memos-local-openclaw/src/types.ts)
- [apps/memos-local-openclaw/src/viewer/html.ts](apps/memos-local-openclaw/src/viewer/html.ts)
- [apps/memos-local-openclaw/src/viewer/server.ts](apps/memos-local-openclaw/src/viewer/server.ts)
- [apps/memos-local-openclaw/tests/client-connector.test.ts](apps/memos-local-openclaw/tests/client-connector.test.ts)
- [apps/memos-local-openclaw/tests/config.test.ts](apps/memos-local-openclaw/tests/config.test.ts)
- [apps/memos-local-openclaw/tests/hub-server.test.ts](apps/memos-local-openclaw/tests/hub-server.test.ts)
- [apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts](apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts)

</details>



This page provides an overview of the MemOS OpenClaw plugins, focusing on the `memos-local-openclaw` plugin and its integration within the OpenClaw ecosystem. MemOS offers both local and collaborative solutions to enhance AI agents with robust memory capabilities.

The `memos-local-openclaw` plugin provides a full-write local memory system with hybrid retrieval, task summarization, and skill evolution. It operates entirely on-device, ensuring data privacy and persistence. For details on its internal architecture, including the ingestion pipeline, SQLite storage, recall engine, and viewer server, see [memos-local-openclaw Architecture](#13.1).

MemOS also supports team collaboration and memory sharing through its Hub/Client architecture. This enables multi-agent memory sharing, skill distribution, and secure authentication. For a deeper dive into these features, refer to [Hub Sharing and Team Features](#13.2).

For users requiring a hosted memory service, the MemOS Cloud OpenClaw Plugin offers a scalable solution with optimized token usage and advanced recall capabilities. More information can be found in [Cloud OpenClaw Plugin](#13.3).

## OpenClaw Plugin Ecosystem Overview

The MemOS OpenClaw plugins extend OpenClaw's capabilities by providing sophisticated memory management. This includes storing, retrieving, and managing long-term memory, enabling context-aware and personalized interactions. The ecosystem offers two primary deployment models:

*   **Local Plugin (`memos-local-openclaw`)**: An on-device solution that keeps all data local, offering hybrid search, task summarization, and skill evolution. It includes a web-based Memory Viewer for management.
*   **Cloud Plugin**: A hosted memory service designed for scalability and multi-agent memory sharing across instances.

The `memos-local-openclaw` plugin is identified by `id: "memos-local-openclaw-plugin"` in its configuration [apps/memos-local-openclaw/package.json:21-21](). It registers various memory-related functionalities with the OpenClaw host, such as `memory_search`, `memory_get`, `memory_timeline`, `task_summary`, `skill_get`, `skill_install`, and `memory_viewer` [apps/memos-local-openclaw/index.ts:4-6]().

### Plugin Configuration

The `memos-local-openclaw` plugin can be configured via the `pluginConfigSchema` [apps/memos-local-openclaw/index.ts:152-171](). Key configuration options include:

*   `viewerPort`: Specifies the HTTP port for the Memory Viewer (default 18799) [apps/memos-local-openclaw/index.ts:156-159]().
*   `telemetry`: Controls anonymous usage analytics [apps/memos-local-openclaw/index.ts:160-169]().

The plugin also handles the dynamic loading and verification of native bindings for `better-sqlite3` to ensure compatibility across different Node.js environments [apps/memos-local-openclaw/index.ts:15-16]().

```mermaid
graph TD
    subgraph "OpenClaw_Host"
        OCAPI["OpenClawPluginApi"]
    end

    subgraph "memos-local-openclaw_Plugin"
        direction LR
        PluginEntry["index.ts (memosLocalPlugin)"]
        Config["pluginConfigSchema"]
        SqliteBinding["ensureSqliteBinding"]
        SqliteStore["SqliteStore (src/storage/sqlite.ts)"]
        Embedder["Embedder (src/embedding/index.ts)"]
        IngestWorker["IngestWorker (src/ingest/worker.ts)"]
        RecallEngine["RecallEngine (src/recall/engine.ts)"]
        ViewerServer["ViewerServer (src/viewer/server.ts)"]
        HubServer["HubServer (src/hub/server.ts)"]
        SkillEvolver["SkillEvolver (src/skill/evolver.ts)"]
        SkillInstaller["SkillInstaller (src/skill/installer.ts)"]
        Telemetry["Telemetry (src/telemetry.ts)"]
    end

    PluginEntry -- "Registers" --> OCAPI
    PluginEntry -- "Uses" --> Config
    PluginEntry -- "Ensures" --> SqliteBinding
    PluginEntry -- "Initializes" --> SqliteStore
    PluginEntry -- "Initializes" --> Embedder
    PluginEntry -- "Initializes" --> IngestWorker
    PluginEntry -- "Initializes" --> RecallEngine
    PluginEntry -- "Initializes" --> ViewerServer
    PluginEntry -- "Initializes" --> HubServer
    PluginEntry -- "Initializes" --> SkillEvolver
    PluginEntry -- "Initializes" --> SkillInstaller
    PluginEntry -- "Initializes" --> Telemetry

    SqliteBinding -- "Loads" --> "better-sqlite3"
    SqliteStore -- "Manages" --> "SQLite_Database"
    Embedder -- "Generates" --> "Embeddings"
    IngestWorker -- "Processes" --> "Incoming_Messages"
    RecallEngine -- "Performs" --> "Memory_Search"
    ViewerServer -- "Serves" --> "Memory_Viewer_UI"
    HubServer -- "Manages" --> "Team_Sharing"
    SkillEvolver -- "Evolves" --> "Skills"
    SkillInstaller -- "Installs" --> "Skills"
    Telemetry -- "Collects" --> "Anonymous_Usage_Data"
```
**Diagram: `memos-local-openclaw` Plugin High-Level Architecture**
Sources: [apps/memos-local-openclaw/index.ts:1-35](), [apps/memos-local-openclaw/package.json:20-29]()

## memos-local-openclaw Architecture

The `memos-local-openclaw` plugin is designed for on-device memory management. It features a robust ingestion pipeline, persistent SQLite storage, a sophisticated recall engine, and a web-based viewer server. This architecture ensures that all memory operations, from capturing conversations to retrieving relevant information, are handled locally.

The plugin's core components include:
*   **Ingestion Pipeline**: Responsible for processing incoming messages, summarizing them using LLMs via `Summarizer`, generating embeddings, and handling deduplication [apps/memos-local-openclaw/src/viewer/server.ts:10-14]().
*   **SQLite Storage**: A local database managed by `SqliteStore` [apps/memos-local-openclaw/src/storage/sqlite.ts:8-17](). It uses FTS5 for full-text search and supports extensive migrations for schema evolution, such as adding `provider` and `model` columns to embedding tables [apps/memos-local-openclaw/src/storage/sqlite.ts:45-51](), [apps/memos-local-openclaw/src/storage/sqlite.ts:133-158]().
*   **Recall Engine**: Implements hybrid search strategies in `RecallEngine`, combining FTS5, vector similarity search, and pattern-based fallback [apps/memos-local-openclaw/src/recall/engine.ts:31-91]().
*   **Viewer Server**: A local HTTP server (`ViewerServer`) that provides a web interface (`viewerHTML`) for users to inspect and manage memories, tasks, and skills [apps/memos-local-openclaw/src/viewer/server.ts:109-130](), [apps/memos-local-openclaw/src/viewer/html.ts:1-3]().

For a detailed breakdown of these components and their interactions, see [memos-local-openclaw Architecture](#13.1).

Sources: [apps/memos-local-openclaw/src/storage/sqlite.ts:8-124](), [apps/memos-local-openclaw/src/recall/engine.ts:31-140](), [apps/memos-local-openclaw/src/viewer/server.ts:109-165]()

## Hub Sharing and Team Features

MemOS extends its memory capabilities to support collaborative environments through its Hub/Client architecture. This allows multiple agents or users to share and access a common pool of memories and skills.

Key aspects of the Hub Sharing and Team Features include:
*   **Hub Server**: The `HubServer` class manages shared resources, rate limiting, and online user tracking [apps/memos-local-openclaw/src/hub/server.ts:27-48](). It uses an `authStatePath` (typically `hub-auth.json`) to persist admin tokens and instance identifiers [apps/memos-local-openclaw/src/hub/server.ts:178-194]().
*   **Client Hub Integration**: The `connectToHub` function handles the connection lifecycle, including registration status checks for pending users and automatic re-joining [apps/memos-local-openclaw/src/client/connector.ts:28-91]().
*   **Skill Synchronization**: Capabilities for publishing and pulling skill bundles to/from the hub, enabling teams to share evolved agent capabilities [apps/memos-local-openclaw/index.ts:28-30]().
*   **Multi-Instance Support**: Hub ports are derived or configured to avoid conflicts in multi-instance setups, with automatic port retry on `EADDRINUSE` [apps/memos-local-openclaw/src/hub/server.ts:84-109]().

For an in-depth explanation of the Hub/Client architecture, team memory sharing, skill distribution, and authentication mechanisms, see [Hub Sharing and Team Features](#13.2).

Sources: [apps/memos-local-openclaw/src/hub/server.ts:27-109](), [apps/memos-local-openclaw/src/client/connector.ts:28-115](), [apps/memos-local-openclaw/README.md:51-62]()

## Cloud OpenClaw Plugin

The MemOS Cloud OpenClaw Plugin offers a robust, hosted memory service for AI agents. This plugin is designed for scenarios where scalability and centralized management are critical. It provides a seamless integration with the MemOS Cloud infrastructure, allowing agents to leverage powerful memory recall features without maintaining a local database.

The Cloud Plugin focuses on:
*   **Recall Engine**: Leveraging the cloud-based MemOS recall engine for efficient and scalable memory retrieval.
*   **Lifecycle Hooks**: Integrating with the cloud service to manage memory ingestion and processing via specialized hooks.
*   **Optimized Retrieval**: Designed to minimize token consumption by intelligently retrieving only the most relevant context.
*   **Multi-agent Sharing**: Facilitating memory sharing across multiple agent instances through a centralized cloud service.

For detailed information on how to integrate and utilize the MemOS Cloud OpenClaw Plugin, refer to [Cloud OpenClaw Plugin](#13.3).

Sources: [apps/memos-local-openclaw/README.md:8-12](), [apps/memos-local-openclaw/index.ts:65-100]()

---

# Page: memos-local-openclaw Architecture

# memos-local-openclaw Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/README.md](apps/memos-local-openclaw/README.md)
- [apps/memos-local-openclaw/index.ts](apps/memos-local-openclaw/index.ts)
- [apps/memos-local-openclaw/package.json](apps/memos-local-openclaw/package.json)
- [apps/memos-local-openclaw/src/client/connector.ts](apps/memos-local-openclaw/src/client/connector.ts)
- [apps/memos-local-openclaw/src/config.ts](apps/memos-local-openclaw/src/config.ts)
- [apps/memos-local-openclaw/src/embedding/index.ts](apps/memos-local-openclaw/src/embedding/index.ts)
- [apps/memos-local-openclaw/src/embedding/providers/openai.ts](apps/memos-local-openclaw/src/embedding/providers/openai.ts)
- [apps/memos-local-openclaw/src/hub/server.ts](apps/memos-local-openclaw/src/hub/server.ts)
- [apps/memos-local-openclaw/src/index.ts](apps/memos-local-openclaw/src/index.ts)
- [apps/memos-local-openclaw/src/ingest/providers/index.ts](apps/memos-local-openclaw/src/ingest/providers/index.ts)
- [apps/memos-local-openclaw/src/ingest/task-processor.ts](apps/memos-local-openclaw/src/ingest/task-processor.ts)
- [apps/memos-local-openclaw/src/ingest/worker.ts](apps/memos-local-openclaw/src/ingest/worker.ts)
- [apps/memos-local-openclaw/src/openclaw-api.ts](apps/memos-local-openclaw/src/openclaw-api.ts)
- [apps/memos-local-openclaw/src/recall/engine.ts](apps/memos-local-openclaw/src/recall/engine.ts)
- [apps/memos-local-openclaw/src/storage/sqlite.ts](apps/memos-local-openclaw/src/storage/sqlite.ts)
- [apps/memos-local-openclaw/src/types.ts](apps/memos-local-openclaw/src/types.ts)
- [apps/memos-local-openclaw/src/viewer/html.ts](apps/memos-local-openclaw/src/viewer/html.ts)
- [apps/memos-local-openclaw/src/viewer/server.ts](apps/memos-local-openclaw/src/viewer/server.ts)
- [apps/memos-local-openclaw/tests/client-connector.test.ts](apps/memos-local-openclaw/tests/client-connector.test.ts)
- [apps/memos-local-openclaw/tests/config.test.ts](apps/memos-local-openclaw/tests/config.test.ts)
- [apps/memos-local-openclaw/tests/embedding-input-type.test.ts](apps/memos-local-openclaw/tests/embedding-input-type.test.ts)
- [apps/memos-local-openclaw/tests/hub-server.test.ts](apps/memos-local-openclaw/tests/hub-server.test.ts)
- [apps/memos-local-openclaw/tests/task-processor.test.ts](apps/memos-local-openclaw/tests/task-processor.test.ts)
- [apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts](apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts)

</details>



The `memos-local-openclaw` plugin is a full-write local memory implementation for the OpenClaw ecosystem. It provides persistent conversation memory with hybrid retrieval (RRF + MMR + recency), task summarization, and a local web viewer for memory management.

## Ingestion Pipeline

The ingestion pipeline transforms raw conversation turns into structured, searchable memory chunks. It operates asynchronously to ensure that memory storage does not block the agent's response time.

### Message Capture and Cleaning
The pipeline begins with `captureMessages`, which filters out system boilerplate, heartbeat signals, and tool results from the plugin itself to prevent infinite recursion loops [apps/memos-local-openclaw/src/capture/index.ts:57-126](). It also strips OpenClaw-specific inbound metadata and "thinking" tags from reasoning models [apps/memos-local-openclaw/src/capture/index.ts:139-196]().

### Processing Flow
1.  **Worker Dispatch**: Captured messages are sent to the `IngestWorker`, which manages the background processing queue [apps/memos-local-openclaw/src/ingest/worker.ts:10-35]().
2.  **Summarization**: The `Summarizer` class uses a priority chain (Strong Config -> Plugin Config -> OpenClaw Fallback) to generate concise summaries for each chunk [apps/memos-local-openclaw/src/ingest/providers/index.ts:164-183]().
3.  **Deduplication**: New chunks are compared against existing memories using `findActiveChunkByHash` for exact matches and `findTopSimilar` for semantic duplicates [apps/memos-local-openclaw/src/ingest/worker.ts:158-175]().
4.  **Embedding**: The `Embedder` generates vector representations of the summaries for semantic search [apps/memos-local-openclaw/src/embedding/index.ts:45-56]().

**Sources:** [apps/memos-local-openclaw/src/capture/index.ts](), [apps/memos-local-openclaw/src/ingest/providers/index.ts](), [apps/memos-local-openclaw/src/ingest/worker.ts](), [apps/memos-local-openclaw/src/embedding/index.ts]()

### Pipeline Architecture Diagram
This diagram maps the logical ingestion stages to the classes and functions responsible for them.

```mermaid
graph TD
    subgraph "Inbound Space"
        A["OpenClaw Message Stream"] --> B["captureMessages()"]
    end

    subgraph "Processing Space (IngestWorker)"
        B --> C["Summarizer.summarize()"]
        C --> D["ingestMessage() / storeChunk()"]
        D --> E["Embedder.embed()"]
    end

    subgraph "Storage Space (SqliteStore)"
        E --> F[("better-sqlite3 DB")]
        F --> G["chunks Table"]
        F --> H["embeddings Table"]
        F --> I["chunks_fts (Virtual)"]
    end

    style F stroke-width:2px
```
**Sources:** [apps/memos-local-openclaw/src/capture/index.ts:57-126](), [apps/memos-local-openclaw/src/ingest/worker.ts:52-127](), [apps/memos-local-openclaw/src/storage/sqlite.ts:21-75]()

## SQLite Storage & Schema

The plugin uses `better-sqlite3` as its primary storage engine, implementing a multi-modal schema that supports relational data, full-text search (FTS), and vector storage.

### Key Tables
| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `chunks` | Stores the primary text and metadata for memory segments. | `id`, `content`, `summary`, `session_key`, `dedup_status` |
| `chunks_fts` | FTS5 virtual table for trigram-based keyword search. | `summary`, `content` |
| `embeddings` | Stores vector representations as BLOBs. | `chunk_id`, `vector`, `dimensions`, `provider`, `model` |
| `tasks` | Tracks high-level conversation goals and summaries. | `id`, `title`, `status`, `started_at` |
| `hub_memories` | Stores memories synced from the team Hub. | `id`, `content`, `source_agent`, `original_owner` |

**Sources:** [apps/memos-local-openclaw/src/storage/sqlite.ts:21-97](), [apps/memos-local-openclaw/src/storage/sqlite.ts:133-158](), [apps/memos-local-openclaw/src/storage/sqlite.ts:164-172]()

### Performance Optimizations
*   **WAL Mode**: The database uses `PRAGMA journal_mode = WAL` to allow concurrent reads and writes [apps/memos-local-openclaw/src/storage/sqlite.ts:14]().
*   **Trigram Tokenizer**: The FTS5 table uses a `trigram` tokenizer to support partial matches and non-English languages [apps/memos-local-openclaw/src/storage/sqlite.ts:50]().
*   **Automatic Triggers**: SQLite triggers automatically synchronize the FTS index when the `chunks` table is modified [apps/memos-local-openclaw/src/storage/sqlite.ts:53-68]().

## Recall Engine

The `RecallEngine` implements a sophisticated retrieval strategy designed to balance relevance, diversity, and recency.

### Retrieval Stages
1.  **Candidate Gathering**:
    *   **FTS Search**: Trigram-based keyword matching via `SqliteStore.ftsSearch` [apps/memos-local-openclaw/src/recall/engine.ts:56-58]().
    *   **Vector Search**: Cosine similarity via `vectorSearch` function [apps/memos-local-openclaw/src/recall/engine.ts:60-71]().
    *   **Pattern Search**: Fallback `LIKE` queries for short terms (bigrams) via `SqliteStore.patternSearch` [apps/memos-local-openclaw/src/recall/engine.ts:73-95]().
2.  **Fusion (RRF)**: `rrfFuse` combines the ranked lists from different search methods into a single unified score [apps/memos-local-openclaw/src/recall/engine.ts:138-145]().
3.  **Reranking (MMR)**: `mmrRerank` reduces redundancy by penalizing candidates that are too similar to already selected results [apps/memos-local-openclaw/src/recall/engine.ts:160-163]().
4.  **Recency Decay**: `applyRecencyDecay` applies a time-based decay function (half-life) to favor newer memories [apps/memos-local-openclaw/src/recall/engine.ts:166-170]().

**Sources:** [apps/memos-local-openclaw/src/recall/engine.ts:31-170](), [apps/memos-local-openclaw/src/storage/vector.ts](), [apps/memos-local-openclaw/src/recall/rrf.ts](), [apps/memos-local-openclaw/src/recall/mmr.ts]()

### Retrieval Logic Diagram

```mermaid
graph LR
    Query["User Query"] --> FTS["SqliteStore.ftsSearch()"]
    Query --> VEC["vectorSearch()"]
    Query --> PAT["SqliteStore.patternSearch()"]

    FTS --> RRF["rrfFuse()"]
    VEC --> RRF
    PAT --> RRF

    RRF --> MMR["mmrRerank()"]
    MMR --> DECAY["applyRecencyDecay()"]
    DECAY --> Final["SearchResult"]
```
**Sources:** [apps/memos-local-openclaw/src/recall/engine.ts:31-170]()

## Hub and Team Sharing

The `HubServer` enables multi-user memory sharing and skill distribution within a team.

### Architecture
*   **Hub Role**: Acts as a central coordinator for a team, managing users via `HubUserManager` and storing shared memories [apps/memos-local-openclaw/src/hub/server.ts:27-48]().
*   **Client Role**: Connects to a Hub via `connectToHub` to publish local memories or pull team skills [apps/memos-local-openclaw/src/client/connector.ts:28-91]().
*   **Identity**: Users are identified by an `identityKey` and authenticated via tokens managed in `hub-auth.json` [apps/memos-local-openclaw/src/hub/server.ts:178-194]().

**Sources:** [apps/memos-local-openclaw/src/hub/server.ts](), [apps/memos-local-openclaw/src/client/connector.ts](), [apps/memos-local-openclaw/src/hub/user-manager.ts]()

## Viewer Server

The `ViewerServer` is a Node.js HTTP server that provides a web-based UI for users to inspect and manage their local memories.

### Features
*   **Memory Visualization**: Browsing conversation chunks and task summaries [apps/memos-local-openclaw/src/viewer/server.ts:172-188]().
*   **Search Interface**: Testing the recall engine directly via a GUI.
*   **Authentication**: Secure access via password hashing and session management [apps/memos-local-openclaw/src/viewer/server.ts:111-117]().
*   **Migration Tracking**: Real-time progress monitoring for background tasks like re-embedding or skill evolution [apps/memos-local-openclaw/src/viewer/server.ts:132-142]().

### Implementation Details
The server is built using the native `http` module. It serves a single-page application (SPA) embedded as a template literal in `viewerHTML` [apps/memos-local-openclaw/src/viewer/html.ts:1-3](). It also uses Server-Sent Events (SSE) to provide real-time updates on background processing tasks [apps/memos-local-openclaw/src/viewer/server.ts:135-141]().

**Sources:** [apps/memos-local-openclaw/src/viewer/server.ts](), [apps/memos-local-openclaw/src/viewer/html.ts]()

---

# Page: Hub Sharing and Team Features

# Hub Sharing and Team Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/index.ts](apps/memos-local-openclaw/index.ts)
- [apps/memos-local-openclaw/package.json](apps/memos-local-openclaw/package.json)
- [apps/memos-local-openclaw/plugin-impl.ts](apps/memos-local-openclaw/plugin-impl.ts)
- [apps/memos-local-openclaw/src/client/connector.ts](apps/memos-local-openclaw/src/client/connector.ts)
- [apps/memos-local-openclaw/src/client/hub.ts](apps/memos-local-openclaw/src/client/hub.ts)
- [apps/memos-local-openclaw/src/hub/server.ts](apps/memos-local-openclaw/src/hub/server.ts)
- [apps/memos-local-openclaw/src/recall/engine.ts](apps/memos-local-openclaw/src/recall/engine.ts)
- [apps/memos-local-openclaw/src/sharing/types.ts](apps/memos-local-openclaw/src/sharing/types.ts)
- [apps/memos-local-openclaw/src/storage/sqlite.ts](apps/memos-local-openclaw/src/storage/sqlite.ts)
- [apps/memos-local-openclaw/src/tools/memory-get.ts](apps/memos-local-openclaw/src/tools/memory-get.ts)
- [apps/memos-local-openclaw/src/tools/memory-search.ts](apps/memos-local-openclaw/src/tools/memory-search.ts)
- [apps/memos-local-openclaw/src/tools/memory-timeline.ts](apps/memos-local-openclaw/src/tools/memory-timeline.ts)
- [apps/memos-local-openclaw/src/viewer/html.ts](apps/memos-local-openclaw/src/viewer/html.ts)
- [apps/memos-local-openclaw/src/viewer/server.ts](apps/memos-local-openclaw/src/viewer/server.ts)
- [apps/memos-local-openclaw/tests/client-connector.test.ts](apps/memos-local-openclaw/tests/client-connector.test.ts)
- [apps/memos-local-openclaw/tests/hub-server.test.ts](apps/memos-local-openclaw/tests/hub-server.test.ts)
- [apps/memos-local-openclaw/tests/integration.test.ts](apps/memos-local-openclaw/tests/integration.test.ts)
- [apps/memos-local-openclaw/tests/plugin-impl-access.test.ts](apps/memos-local-openclaw/tests/plugin-impl-access.test.ts)
- [apps/memos-local-openclaw/tests/shutdown-lifecycle.test.ts](apps/memos-local-openclaw/tests/shutdown-lifecycle.test.ts)

</details>



This page documents the Hub/Client architecture within the `memos-local-openclaw` plugin, which enables team-based memory sharing, skill distribution, and federated search across multiple MemOS instances.

## Hub/Client Architecture Overview

MemOS Local operates in two primary sharing roles: `hub` or `client`. A Hub acts as a central repository for a team, while Clients are individual instances that can contribute to and search from the Hub.

*   **Hub Role**: Manages user authentication, group-based access control, and hosts shared memories and skills [apps/memos-local-openclaw/src/hub/server.ts:27-30]().
*   **Client Role**: Connects to a Hub to synchronize skills and perform federated memory searches [apps/memos-local-openclaw/src/client/connector.ts:28-35]().

### System Component Interaction

The following diagram illustrates how the Hub and Client components interact within the OpenClaw ecosystem, mapping the high-level concepts to specific code entities.

**Hub and Client Interaction Flow**
```mermaid
graph TD
    subgraph "Hub_Instance"
        HS["HubServer (src/hub/server.ts)"]
        HUM["HubUserManager (src/hub/user-manager.ts)"]
        HDB[("SqliteStore (hub_tables)")]
        
        HS --> HUM
        HUM --> HDB
    end

    subgraph "Client_Instance"
        CC["connectToHub (src/client/connector.ts)"]
        RE["RecallEngine (src/recall/engine.ts)"]
        CDB[("SqliteStore (local_tables)")]
        
        RE --> CDB
        CC --> CDB
    end

    CC -- "POST /api/v1/hub/registration-status" --> HS
    RE -- "POST /api/v1/hub/search" --> HS
    CC -- "GET /api/v1/hub/me" --> HS
```
Sources: [apps/memos-local-openclaw/src/hub/server.ts:27-48](), [apps/memos-local-openclaw/src/client/connector.ts:28-45](), [apps/memos-local-openclaw/src/recall/engine.ts:31-38](), [apps/memos-local-openclaw/src/storage/sqlite.ts:116-122]()

## Authentication and User Management

The Hub uses a token-based authentication system. Initial setup is handled via a bootstrap admin token generated upon first start and persisted to `hub-auth.json` [apps/memos-local-openclaw/src/hub/server.ts:110-122]().

### Key Entities
*   **`HubUserManager`**: Manages the lifecycle of users, including registration, approval, and role assignments (`admin`, `member`) [apps/memos-local-openclaw/src/hub/user-manager.ts:9-10]().
*   **Identity Keys**: Users are identified by an `identity_key` in the `hub_users` table, which persists across sessions to ensure consistent ownership [apps/memos-local-openclaw/src/storage/sqlite.ts:150-158]().
*   **Registration Status**: Clients can request to join a Hub using a `teamToken`. The Hub administrator must approve these requests, moving the user status from `pending` to `active` [apps/memos-local-openclaw/src/client/connector.ts:46-52]().

### Authentication Data Flow
The `HubServer` handles requests by verifying the `Authorization` header against tokens issued via `issueUserToken` [apps/memos-local-openclaw/src/hub/server.ts:8-9]().

**Authentication Sequence**
```mermaid
sequenceDiagram
    participant C as Client (src/client/connector.ts)
    participant H as HubServer (src/hub/server.ts)
    participant DB as SqliteStore (hub_users)

    C->>H: GET /api/v1/hub/me (Authorization: Bearer Token)
    H->>H: verifyUserToken (src/hub/auth.ts)
    H->>DB: getHubUserByToken
    DB-->>H: UserRecord (role, status, identity_key)
    H-->>C: 200 OK (UserInfo JSON)
```
Sources: [apps/memos-local-openclaw/src/hub/server.ts:71-82](), [apps/memos-local-openclaw/src/client/connector.ts:98-115](), [apps/memos-local-openclaw/src/storage/sqlite.ts:150-160]()

## Team Memory Sharing

MemOS supports sharing conversation "chunks" and "tasks" with specific visibility levels. The Hub stores these in specialized tables to isolate them from local agent memory.

### Federated Search Implementation
When a Client performs a memory search, the retrieval logic can optionally extend the query to the connected Hub via the `hubSearchMemories` utility [apps/memos-local-openclaw/src/client/hub.ts:82-86]().

1.  **Local Search**: Executes hybrid search (FTS5 + Vector) on the local `chunks` table [apps/memos-local-openclaw/src/storage/sqlite.ts:45-51]().
2.  **Hub Search**: The Client calls the Hub's `/api/v1/hub/search` endpoint [apps/memos-local-openclaw/src/client/hub.ts:88-95]().
3.  **Source Attribution**: Hub memories include a `source_agent` field to identify which remote agent originally generated the memory [apps/memos-local-openclaw/src/storage/sqlite.ts:164-171]().

### Data Schema for Sharing
The `SqliteStore` includes specific tables for hub-side storage, initialized in `migrateHubTables` [apps/memos-local-openclaw/src/storage/sqlite.ts:116]():
*   `hub_tasks`: Metadata for shared tasks including `visibility` and `group_id`.
*   `hub_chunks`: Content segments shared with the hub.
*   `hub_users`: Registry of team members with `identity_key` and status fields [apps/memos-local-openclaw/src/storage/sqlite.ts:150-166]().
*   **Embedding Producers**: All hub-side embedding tables (`hub_embeddings`, `hub_skill_embeddings`, `hub_memory_embeddings`) include `provider` and `model` columns to track which LLM/Embedder generated the vector [apps/memos-local-openclaw/src/storage/sqlite.ts:133-158]().

Sources: [apps/memos-local-openclaw/src/client/hub.ts:82-96](), [apps/memos-local-openclaw/src/storage/sqlite.ts:116-171]()

## Skill Distribution

Skills are bundles of Markdown and logic. The Hub acts as a "Skill Store" for the team.

### Skill Synchronization Functions
| Function | Location | Purpose |
| :--- | :--- | :--- |
| `publishSkillBundleToHub` | `src/client/skill-sync.ts` | Uploads a local skill to the Hub repository [apps/memos-local-openclaw/index.ts:28](). |
| `fetchHubSkillBundle` | `src/client/skill-sync.ts` | Downloads skill content from the Hub [apps/memos-local-openclaw/src/viewer/server.ts:20](). |
| `restoreSkillBundleFromHub` | `src/client/skill-sync.ts` | Installs a downloaded skill into the local environment [apps/memos-local-openclaw/src/viewer/server.ts:20](). |
| `unpublishSkillBundleFromHub` | `src/client/skill-sync.ts` | Removes a skill from the Hub's shared list [apps/memos-local-openclaw/index.ts:28](). |

### Skill Search and Retrieval
Clients can search the Hub for relevant skills using `hubSearchSkills`. This allows agents to discover and install new capabilities on-demand based on the current task context [apps/memos-local-openclaw/src/client/hub.ts:99-111]().

Sources: [apps/memos-local-openclaw/src/client/skill-sync.ts:20-28](), [apps/memos-local-openclaw/src/client/hub.ts:99-111]()

## Hub Server Configuration

The Hub is configured via the `sharing` section of the plugin configuration.

### Implementation Details: `HubServer`
The `HubServer` class manages the lifecycle of the team server:
*   **Port Selection**: Attempts to bind to the configured port (default 18800), with fallback logic if the address is in use [apps/memos-local-openclaw/src/hub/server.ts:84-108]().
*   **Rate Limiting**: Protects the Hub using `checkRateLimit`, with separate thresholds for general requests (60/min) and search operations (30/min) [apps/memos-local-openclaw/src/hub/server.ts:34-61]().
*   **Online Tracking**: Maintains `knownOnlineUsers` and issues `hub_shutdown` notifications to active members via `insertHubNotification` when stopping [apps/memos-local-openclaw/src/hub/server.ts:132-153]().
*   **Persistence**: Auth state and the `hubInstanceId` are persisted in `hub-auth.json` [apps/memos-local-openclaw/src/hub/server.ts:178-194]().

Sources: [apps/memos-local-openclaw/src/hub/server.ts:27-194](), [apps/memos-local-openclaw/src/storage/sqlite.ts:116-122]()

---

# Page: Cloud OpenClaw Plugin

# Cloud OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/openclaw-plugin-publish.yml](.github/workflows/openclaw-plugin-publish.yml)
- [apps/memos-local-openclaw/.env.example](apps/memos-local-openclaw/.env.example)
- [apps/memos-local-openclaw/openclaw.plugin.json](apps/memos-local-openclaw/openclaw.plugin.json)
- [apps/memos-local-openclaw/scripts/generate-telemetry-credentials.cjs](apps/memos-local-openclaw/scripts/generate-telemetry-credentials.cjs)
- [apps/memos-local-openclaw/src/telemetry.ts](apps/memos-local-openclaw/src/telemetry.ts)
- [apps/memos-local-openclaw/tests/esm-module-format.test.ts](apps/memos-local-openclaw/tests/esm-module-format.test.ts)
- [apps/memos-local-openclaw/tests/package-manifest.test.ts](apps/memos-local-openclaw/tests/package-manifest.test.ts)
- [apps/memos-local-openclaw/tests/verify-npm-package.sh](apps/memos-local-openclaw/tests/verify-npm-package.sh)
- [apps/memos-local-openclaw/tsconfig.json](apps/memos-local-openclaw/tsconfig.json)
- [apps/memos-local-openclaw/types/openclaw__plugin-sdk/index.d.ts](apps/memos-local-openclaw/types/openclaw__plugin-sdk/index.d.ts)

</details>



The MemOS Cloud OpenClaw Plugin (implemented as `@memtensor/memos-local-openclaw-plugin`) provides a high-performance memory integration for the OpenClaw ecosystem. It features a full-write local ingestion pipeline with hybrid retrieval, task summarization, and a centralized "Hub-Client" architecture for team-based memory sharing [apps/memos-local-openclaw/openclaw.plugin.json:2-6]().

## Overview and Purpose

The plugin acts as a specialized memory layer that replaces standard chat history with structured memory recall. Its primary objectives include:
1.  **Hybrid Retrieval**: Combines Reciprocal Rank Fusion (RRF), Maximal Marginal Relevance (MMR), and recency-based scoring to provide high-precision context [apps/memos-local-openclaw/openclaw.plugin.json:4-4]().
2.  **Lifecycle Integration**: Automatically captures conversation turns and injects relevant memories into the agent's prompt via standard OpenClaw hooks [apps/memos-local-openclaw/openclaw.plugin.json:29-30]().
3.  **Team Collaboration**: Enables distributed memory sharing through a Hub architecture that manages shared skills and memories across multiple agent instances [apps/memos-local-openclaw/openclaw.plugin.json:4-4]().
4.  **Telemetry and Observability**: Includes anonymous usage analytics via Aliyun ARMS RUM to monitor tool latencies and versioning while maintaining user privacy [apps/memos-local-openclaw/src/telemetry.ts:2-9]().

Sources: [apps/memos-local-openclaw/openclaw.plugin.json:1-6](), [apps/memos-local-openclaw/src/telemetry.ts:1-9]()

## Implementation Architecture

The plugin is built on a modular stack utilizing `better-sqlite3` for storage, HuggingFace Transformers for local embeddings, and a dedicated HTTP server for memory visualization.

### Code Entity Space to System Space Mapping

The following diagram maps the plugin's internal components to their corresponding roles within the OpenClaw environment.

**Diagram: OpenClaw Plugin Component Mapping**
```mermaid
graph TD
    subgraph "OpenClaw Plugin Environment"
        OC_API["OpenClawPluginApi"]
        SDK["plugin-sdk"]
    end

    subgraph "Core Plugin Entities (apps/memos-local-openclaw)"
        ENTRY["index.ts (Plugin Entry)"]
        IMPL["plugin-impl.ts"]
        TELE["Telemetry"]
        CONTRACTS["openclaw.plugin.json"]
    end

    subgraph "Storage & Processing"
        SQL["better-sqlite3 (Native)"]
        PRE["prebuilds/ (Platform Binary)"]
    end

    ENTRY -->|"Registers"| OC_API
    ENTRY -->|"Implements"| IMPL
    ENTRY -->|"Tracks"| TELE
    CONTRACTS -->|"Defines Tools"| OC_API
    IMPL -->|"Uses"| SQL
    SQL -->|"Loads"| PRE
```
Sources: [apps/memos-local-openclaw/openclaw.plugin.json:36-62](), [apps/memos-local-openclaw/tsconfig.json:19-23](), [apps/memos-local-openclaw/types/openclaw__plugin-sdk/index.d.ts:6-11](), [.github/workflows/openclaw-plugin-publish.yml:61-65]()

## Lifecycle Hooks and Data Flow

The plugin integrates into the agent's execution lifecycle through tool registration and specialized ingestion workers.

### 1. Memory Recall and Search
The plugin exposes a suite of tools to the OpenClaw gateway, allowing agents to explicitly search or retrieve memories [apps/memos-local-openclaw/openclaw.plugin.json:39-61]().
- **Tool Suite**: Includes `memory_search`, `memory_get`, and `memory_timeline` for structured access to historical data [apps/memos-local-openclaw/openclaw.plugin.json:41-44]().
- **Hybrid Search**: Implements RRF + MMR + recency-based retrieval to ensure context is both relevant and diverse [apps/memos-local-openclaw/openclaw.plugin.json:4-4]().

### 2. Telemetry and Analytics
The `Telemetry` class manages anonymous usage tracking to ensure plugin stability across different environments [apps/memos-local-openclaw/src/telemetry.ts:58-71]().
- **Privacy-First**: Never sends memory content or user queries; only aggregate counts, tool names, and latencies [apps/memos-local-openclaw/src/telemetry.ts:4-8]().
- **Session Management**: Uses local `.anonymous-id` and `.session` files to track unique (but anonymous) usage patterns without PII [apps/memos-local-openclaw/src/telemetry.ts:101-141]().

**Diagram: Data Flow and Hook Sequence**
```mermaid
sequenceDiagram
    participant OC as "OpenClaw Gateway"
    participant IDX as "index.js (dist)"
    participant TM as "Telemetry"
    participant DB as "better-sqlite3"

    Note over OC, DB: Initialization
    OC->>IDX: Load Plugin Extension
    IDX->>TM: new Telemetry(config, stateDir)
    TM->>DB: Check .anonymous-id

    Note over OC, DB: Tool Execution
    OC->>IDX: executeTool("memory_search")
    IDX->>DB: Query Chunks/FTS5
    DB-->>IDX: Result Set
    IDX->>TM: capture("tool_usage", { name: "memory_search" })
    IDX-->>OC: Memory Context
```
Sources: [apps/memos-local-openclaw/openclaw.plugin.json:36-62](), [apps/memos-local-openclaw/src/telemetry.ts:58-99](), [apps/memos-local-openclaw/src/telemetry.ts:164-197]()

## Key Classes and Configuration

### Core Components

| Class / Entity | Source Reference | Purpose |
| :--- | :--- | :--- |
| `OpenClawPluginApi` | [apps/memos-local-openclaw/types/openclaw__plugin-sdk/index.d.ts:6]() | Interface for registering tools and interacting with the OpenClaw runtime. |
| `Telemetry` | [apps/memos-local-openclaw/src/telemetry.ts:58]() | Manages anonymous analytics via Aliyun ARMS RUM; handles session TTL and buffering. |
| `openclaw.plugin.json` | [apps/memos-local-openclaw/openclaw.plugin.json:1]() | Manifest defining plugin metadata, configuration schema, and tool contracts. |
| `better-sqlite3` | [.github/workflows/openclaw-plugin-publish.yml:56-60]() | Native SQLite driver used for high-performance local memory storage. |

### Configuration and Deployment
The plugin utilizes an ESM module format to ensure compatibility with Node 22+ environments [apps/memos-local-openclaw/tests/esm-module-format.test.ts:25-59]().
- **Prebuilds**: Native `better-sqlite3` binaries are collected for `darwin-arm64`, `darwin-x64`, `linux-x64`, and `win32-x64` during the CI process to avoid local compilation issues [.github/workflows/openclaw-plugin-publish.yml:31-42]().
- **Environment Variables**: Supports configuration for embedding providers (OpenAI compatible or local) and summarizer settings via `.env` [apps/memos-local-openclaw/.env.example:1-15]().
- **Telemetry Credentials**: CI generates `telemetry.credentials.json` from secret environment variables during the build process to enable ARMS RUM reporting [apps/memos-local-openclaw/scripts/generate-telemetry-credentials.cjs:1-31]().

Sources: [apps/memos-local-openclaw/openclaw.plugin.json:11-21](), [apps/memos-local-openclaw/src/telemetry.ts:21-40](), [.github/workflows/openclaw-plugin-publish.yml:31-42](), [apps/memos-local-openclaw/scripts/generate-telemetry-credentials.cjs:1-31]()

---

# Page: memos-local-plugin (Reflect2Evolve)

# memos-local-plugin (Reflect2Evolve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/.gitignore](apps/memos-local-plugin/.gitignore)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py](apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py](apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py](apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py)
- [apps/memos-local-plugin/agent-contract/dto.ts](apps/memos-local-plugin/agent-contract/dto.ts)
- [apps/memos-local-plugin/agent-contract/memory-core.ts](apps/memos-local-plugin/agent-contract/memory-core.ts)
- [apps/memos-local-plugin/bridge.cts](apps/memos-local-plugin/bridge.cts)
- [apps/memos-local-plugin/core/pipeline/memory-core.ts](apps/memos-local-plugin/core/pipeline/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/orchestrator.ts](apps/memos-local-plugin/core/pipeline/orchestrator.ts)
- [apps/memos-local-plugin/core/pipeline/recovery-constants.ts](apps/memos-local-plugin/core/pipeline/recovery-constants.ts)
- [apps/memos-local-plugin/core/pipeline/types.ts](apps/memos-local-plugin/core/pipeline/types.ts)
- [apps/memos-local-plugin/core/retrieval/retrieve.ts](apps/memos-local-plugin/core/retrieval/retrieve.ts)
- [apps/memos-local-plugin/server/routes/auth.ts](apps/memos-local-plugin/server/routes/auth.ts)
- [apps/memos-local-plugin/server/routes/health.ts](apps/memos-local-plugin/server/routes/health.ts)
- [apps/memos-local-plugin/tests/python/test_bridge_client.py](apps/memos-local-plugin/tests/python/test_bridge_client.py)
- [apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py](apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py)
- [apps/memos-local-plugin/tests/unit/bridge/methods.test.ts](apps/memos-local-plugin/tests/unit/bridge/methods.test.ts)
- [apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts](apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts](apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts](apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts)

</details>



The `memos-local-plugin` (codenamed **Reflect2Evolve**) is the high-performance, local-first memory engine for MemOS. It implements a multi-tier memory architecture (L1/L2/L3) designed to transform raw agent interactions into structured skills and world knowledge. Unlike the standard `GeneralMemCube`, this plugin focuses on the **Reflect2Evolve** algorithm—a pipeline that captures agent traces, evaluates them via reflection, and "crystallizes" successful patterns into a permanent skill library. [apps/memos-local-plugin/package.json:4-4]()

It serves as the backend for both the **OpenClaw** and **Hermes** agent frameworks, providing a unified memory interface via a JSON-RPC bridge. [apps/memos-local-plugin/core/pipeline/memory-core.ts:13-14]()

### Core Architecture Overview

The system is built around the `MemoryCore` facade, which abstracts a complex pipeline of session management, retrieval, and algorithmic induction. [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-15]()

Title: System Architecture and Code Entity Mapping
```mermaid
graph TD
    subgraph "Agent Framework Space (Python/TS)"
        [OpenClawAdapter] -- "Direct TS Call" --> [MemoryCore]
        [HermesAdapter] -- "JSON-RPC (stdio)" --> [MemosBridgeClient]
    end

    subgraph "memos-local-plugin Core (Code Entity Space)"
        [MemosBridgeClient] -- "JSON-RPC" --> [bridge_cts]
        [bridge_cts] -- "bootstrap" --> [MemoryCore]
        [MemoryCore] -- "façade" --> [PipelineHandle]
        
        subgraph "Memory Pipeline (Reflect2Evolve)"
            [PipelineHandle] --> [L1_Trace_Capture]
            [L1_Trace_Capture] --> [L2_Policy_Induction]
            [L2_Policy_Induction] --> [L3_World_Model]
            [L3_World_Model] --> [Skill_Crystallization]
        end

        [PipelineHandle] --> [StorageRepos]
        [PipelineHandle] --> [LlmClient]
        [PipelineHandle] --> [Embedder]
    end

    [StorageRepos] -- "repos/traces.ts" --> [TraceRow]
    [StorageRepos] -- "repos/skills.ts" --> [SkillRow]
    [StorageRepos] -- "repos/episodes.ts" --> [EpisodeRow]
```
**Sources:** [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-24](), [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-27](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:131-142]()

---

## L1/L2/L3 Memory Architecture (#14.1)

The Reflect2Evolve algorithm organizes memory into three distinct tiers of abstraction, managed by the `MemoryCore` pipeline:

*   **L1 (Trace):** Grounded, step-level records of every interaction. Each "turn" is captured as a `TraceDTO` containing user input, agent text, tool execution results, and reflection data. [apps/memos-local-plugin/agent-contract/dto.ts:165-210]()
*   **L2 (Policy):** Induced strategies and procedures. The system analyzes successful L1 traces to derive policies (`PolicyDTO`) that guide future agent behavior. [apps/memos-local-plugin/agent-contract/dto.ts:272-290]()
*   **L3 (World Model):** Compressed cognition and environmental facts derived from L1 and L2 interactions. [apps/memos-local-plugin/agent-contract/dto.ts:292-310]()

The `createPipeline` orchestrator maintains the lifecycle of these tiers, triggering the "capture → reward → L2 → L3 → skill" chain. [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-11]()

For details, see [L1/L2/L3 Memory Architecture](#14.1).

---

## Retrieval and Skill Crystallization (#14.2)

Retrieval in Reflect2Evolve is multi-path, occurring at various triggers such as `turn_start`, `tool_driven`, and `skill_invoke`. [apps/memos-local-plugin/core/retrieval/retrieve.ts:1-18]()

*   **Three-Tier Retriever:** The system picks the right mix of tiers (Skill, Trace, World Model) based on the trigger context to construct an `InjectionPacket`. [apps/memos-local-plugin/core/retrieval/retrieve.ts:5-13]()
*   **Skill Crystallization:** This is the terminal stage of the evolution pipeline. High-value patterns from L1/L2 are "crystallized" into reusable `SkillDTO` objects that the agent can invoke directly. [apps/memos-local-plugin/agent-contract/dto.ts:246-270]()

The system uses a `skillEvolver` model (configured via `ReasoningConfig`) to perform reflection-weighted reward backpropagation and skill packaging. [apps/memos-local-plugin/agent-contract/memory-core.ts:60-67](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:134-145]()

For details, see [Retrieval and Skill Crystallization](#14.2).

---

## Adapters and Integration (#14.3)

MemOS Local Plugin provides first-class support for two major agent ecosystems through specialized adapters.

| Component | Integration Method | Key Code Entity |
| :--- | :--- | :--- |
| **OpenClaw** | Direct TypeScript Plugin | `createMemoryCore` [apps/memos-local-plugin/core/pipeline/memory-core.ts:18-19]() |
| **Hermes** | Python JSON-RPC Bridge | `MemosBridgeClient` [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:131-132]() |

### The JSON-RPC Bridge
For Python-based agents (like Hermes), the plugin provides a `bridge.cts` daemon that communicates over JSON-RPC. [apps/memos-local-plugin/bridge.cts:4-7]() The bridge maps the `MemoryCore` interface to RPC methods, allowing remote agents to manage sessions and turns. [apps/memos-local-plugin/core/pipeline/memory-core.ts:8-15]()

Title: Bridge Communication Flow
```mermaid
sequenceDiagram
    participant A as MemosBridgeClient (Python)
    participant B as bridge.cts (Node Daemon)
    participant C as MemoryCore (TS Façade)
    participant P as PipelineHandle (Orchestrator)

    A->>B: JSON-RPC: onTurnStart(TurnInputDTO)
    B->>C: core.onTurnStart()
    C->>P: pipeline.onTurnStart()
    P-->>C: RetrievalResult
    C-->>B: RetrievalResultDTO
    B-->>A: JSON-RPC Response (Context)
```
**Sources:** [apps/memos-local-plugin/core/pipeline/orchestrator.ts:100-111](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:211-213](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:1-11]()

For details, see [Adapters and Integration](#14.3).

---

### Key System Components
*   **MemoryCore:** The primary interface façade for all memory operations, handling lifecycle transitions from `init` to `shutdown`. [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-24]()
*   **Orchestrator:** The internal engine (`createPipeline`) managing the session/episode lifecycle and event buses. [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-27]()
*   **Storage Layer:** Uses `openDb` to manage persistence for traces, skills, and episodes via SQLite. [apps/memos-local-plugin/core/pipeline/memory-core.ts:80-87]()
*   **Bridge Daemon:** A CommonJS trampoline (`bridge.cts`) that manages the Node process lifecycle and PID files for the stdio bridge. [apps/memos-local-plugin/bridge.cts:83-92]()

**Sources:**
*   `apps/memos-local-plugin/core/pipeline/memory-core.ts`
*   `apps/memos-local-plugin/core/pipeline/orchestrator.ts`
*   `apps/memos-local-plugin/core/retrieval/retrieve.ts`
*   `apps/memos-local-plugin/bridge.cts`
*   `apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py`

---

# Page: L1/L2/L3 Memory Architecture

# L1/L2/L3 Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/agent-contract/dto.ts](apps/memos-local-plugin/agent-contract/dto.ts)
- [apps/memos-local-plugin/agent-contract/memory-core.ts](apps/memos-local-plugin/agent-contract/memory-core.ts)
- [apps/memos-local-plugin/core/capture/step-extractor.ts](apps/memos-local-plugin/core/capture/step-extractor.ts)
- [apps/memos-local-plugin/core/memory/l2/induce.ts](apps/memos-local-plugin/core/memory/l2/induce.ts)
- [apps/memos-local-plugin/core/memory/l2/l2.ts](apps/memos-local-plugin/core/memory/l2/l2.ts)
- [apps/memos-local-plugin/core/memory/l2/subscriber.ts](apps/memos-local-plugin/core/memory/l2/subscriber.ts)
- [apps/memos-local-plugin/core/memory/l3/abstract.ts](apps/memos-local-plugin/core/memory/l3/abstract.ts)
- [apps/memos-local-plugin/core/pipeline/memory-core.ts](apps/memos-local-plugin/core/pipeline/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/orchestrator.ts](apps/memos-local-plugin/core/pipeline/orchestrator.ts)
- [apps/memos-local-plugin/core/pipeline/types.ts](apps/memos-local-plugin/core/pipeline/types.ts)
- [apps/memos-local-plugin/core/retrieval/retrieve.ts](apps/memos-local-plugin/core/retrieval/retrieve.ts)
- [apps/memos-local-plugin/core/reward/human-scorer.ts](apps/memos-local-plugin/core/reward/human-scorer.ts)
- [apps/memos-local-plugin/core/session/intent-classifier.ts](apps/memos-local-plugin/core/session/intent-classifier.ts)
- [apps/memos-local-plugin/core/session/relation-classifier.ts](apps/memos-local-plugin/core/session/relation-classifier.ts)
- [apps/memos-local-plugin/core/skill/crystallize.ts](apps/memos-local-plugin/core/skill/crystallize.ts)
- [apps/memos-local-plugin/tests/unit/bridge/methods.test.ts](apps/memos-local-plugin/tests/unit/bridge/methods.test.ts)
- [apps/memos-local-plugin/tests/unit/capture/step-extractor.test.ts](apps/memos-local-plugin/tests/unit/capture/step-extractor.test.ts)
- [apps/memos-local-plugin/tests/unit/memory/l2/l2.integration.test.ts](apps/memos-local-plugin/tests/unit/memory/l2/l2.integration.test.ts)
- [apps/memos-local-plugin/tests/unit/memory/l2/subscriber.test.ts](apps/memos-local-plugin/tests/unit/memory/l2/subscriber.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts](apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts](apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts)
- [apps/memos-local-plugin/tests/unit/session/relation-classifier.test.ts](apps/memos-local-plugin/tests/unit/session/relation-classifier.test.ts)

</details>



The **memos-local-plugin** implements a three-tier hierarchical memory model designed for autonomous agent evolution. This architecture enables an AI agent to learn from raw execution traces (L1), induce tactical strategies (L2), and synthesize a high-level conceptual world model (L3).

## Purpose and Scope

The L1/L2/L3 architecture provides a structured pipeline for **Reflect2Evolve**, a mechanism that transforms ephemeral conversation history into permanent, executable skills.
*   **L1 (Trace):** Grounded records of every decision point (tool calls and responses).
*   **L2 (Policy):** Induced behavioral strategies derived from clusters of successful L1 traces.
*   **L3 (World Model):** Compressed cognition that abstracts multiple policies into domain knowledge.

## Hierarchical Memory Model

The system organizes memory by levels of abstraction and "distance" from the raw data.

| Tier | Name | Data Entity | Content | Persistence Logic |
| :--- | :--- | :--- | :--- | :--- |
| **L1** | **Trace** | `TraceRow` | Step-level (s, a, o, ρ, r) records. | Extracted from `EpisodeSnapshot` via `step-extractor.ts`. |
| **L2** | **Policy** | `PolicyRow` | Tactical strategies ("When X, do Y"). | Induced via `runL2` from clusters in `l2_candidate_pool`. |
| **L3** | **World Model** | `WorldModelRow` | Compressed domain constraints. | Abstracted from multiple active policies via `runL3`. |

### L1: Grounded Traces
L1 memories are the atomic building blocks. Each trace represents a single decision point—either a tool invocation or a final text response [apps/memos-local-plugin/core/capture/step-extractor.ts:7-10]().
*   **Granularity:** One tool call equals one step [apps/memos-local-plugin/core/capture/step-extractor.ts:8-8]().
*   **Components:** State ($s$), Action ($a$), Observation ($o$), Reflection ($\rho$), and Value ($r$) [apps/memos-local-plugin/core/capture/step-extractor.ts:27-29]().
*   **Extraction:** `extractSteps` segments an episode into `StepCandidate` objects by splitting on user-role turns and creating sub-steps for each tool call [apps/memos-local-plugin/core/capture/step-extractor.ts:40-61]().

### L2: Tactical Policies
L2 policies are induced when the system detects recurring patterns of success.
*   **Association:** Incoming high-value traces are compared against existing policies using cosine similarity of their vector signatures [apps/memos-local-plugin/core/memory/l2/l2.ts:80-89]().
*   **Candidate Pool:** Unmatched traces enter a `l2_candidate_pool` keyed by `PatternSignature` [apps/memos-local-plugin/core/memory/l2/l2.ts:121-145]().
*   **Induction:** Once a bucket reaches `minEpisodesForInduction`, the `L2_INDUCTION_PROMPT` is used to induce a new policy draft [apps/memos-local-plugin/core/memory/l2/l2.ts:164-184]().

### L3: World Model
L3 represents compressed cognition. It clusters related L2 policies to form broader understandings of environment dynamics or user preferences.
*   **Abstraction:** The `runL3` process (via `abstract.ts`) consumes multiple active policies to synthesize high-level `WorldModelRow` entries.

Sources: [apps/memos-local-plugin/core/capture/step-extractor.ts:1-32](), [apps/memos-local-plugin/core/memory/l2/l2.ts:1-59](), [apps/memos-local-plugin/core/pipeline/types.ts:84-94]()

---

## MemoryCore Pipeline and Orchestrator

The `MemoryCore` is the primary façade for agent adapters. It encapsulates the `PipelineHandle` which manages the asynchronous flow of memory processing and event dispatching.

### System Data Flow: Trace to Policy

The following diagram illustrates how raw messages from the adapter are processed through the tiers into the storage layer.

**Memory Tier Transition Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (Adapter)"
        A["onTurnStart()"] --> B["RetrievalResultDTO"]
        B --> C["EpisodeSnapshot"]
    end

    subgraph "Code Entity Space (Core Pipeline)"
        C --> D["step-extractor.ts"]
        D --> E["StepCandidate (L1)"]
        
        subgraph "Capture Pipeline"
            E --> F["batch-scorer.ts"]
            F --> G["TraceRow (DB)"]
        end
        
        G --> H["runL2() Orchestrator"]
        H --> I["associate.ts"]
        H --> J["induce.ts"]
        
        I --> K["PolicyRow (L2)"]
        J --> K
        
        K --> L["runL3() / abstract.ts"]
        L --> M["WorldModelRow (L3)"]
    end

    subgraph "Storage Layer (SQLite)"
        G --- DB[("Repos (traces)")]
        K --- DB
        M --- DB
    end
```
Sources: [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-24](), [apps/memos-local-plugin/core/capture/step-extractor.ts:1-32](), [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-27](), [apps/memos-local-plugin/core/memory/l2/l2.ts:1-19]()

---

## Implementation Details

### The Orchestrator (`orchestrator.ts`)
The orchestrator owns the session lifecycle and event buses. It aggregates internal buses into a single `CoreEvent` stream [apps/memos-local-plugin/core/pipeline/orchestrator.ts:13-19]().
1.  **Session Management:** `buildPipelineSession` handles the transition between turns and episode boundaries [apps/memos-local-plugin/core/pipeline/orchestrator.ts:136-136]().
2.  **Turn Lifecycle:** `onTurnStart` triggers intent classification and retrieval, while `onTurnEnd` initiates the capture and reward subscribers [apps/memos-local-plugin/core/pipeline/orchestrator.ts:6-11]().
3.  **Relation Classification:** The `RelationClassifier` decides if a new turn is a `revision`, `follow_up`, or `new_task` [apps/memos-local-plugin/core/session/relation-classifier.ts:7-12]().

### MemoryCore Interface
The `MemoryCore` façade provides stable methods for adapters (OpenClaw, Hermes) to interact with the hierarchy [apps/memos-local-plugin/agent-contract/memory-core.ts:169-216]().
*   `onTurnStart`: Returns context to inject before the agent acts [apps/memos-local-plugin/agent-contract/memory-core.ts:211-211]().
*   `onTurnEnd`: Records the agent's action and schedules asynchronous work [apps/memos-local-plugin/agent-contract/memory-core.ts:220-220]().
*   `health`: Reports the status of LLM and Embedder providers [apps/memos-local-plugin/agent-contract/memory-core.ts:39-67]().

**MemoryCore Bootstrap and Execution**
```mermaid
sequenceDiagram
    participant Adapter as OpenClaw Adapter
    participant Core as MemoryCore (Façade)
    participant Pipe as Pipeline (Orchestrator)
    participant DB as SQLite (Repos)

    Adapter->>Core: bootstrapMemoryCore(options)
    Core->>DB: openDb() & runMigrations()
    Core->>Pipe: createPipeline(deps)
    
    Note over Adapter, DB: Conversation Turn Starts
    Adapter->>Core: onTurnStart(TurnInputDTO)
    Core->>Pipe: turnStartRetrieve() (Tier 1+2+3)
    Pipe-->>Adapter: RetrievalResultDTO

    Note over Adapter, DB: Conversation Turn Ends
    Adapter->>Core: onTurnEnd(TurnResultDTO)
    Core->>Pipe: session.onTurnEnd()
    Pipe->>Pipe: trigger Reward -> L2 -> L3 chain
    Pipe->>DB: update records
```
Sources: [apps/memos-local-plugin/core/pipeline/memory-core.ts:18-24](), [apps/memos-local-plugin/core/pipeline/orchestrator.ts:123-148](), [apps/memos-local-plugin/agent-contract/memory-core.ts:170-173](), [apps/memos-local-plugin/core/retrieval/retrieve.ts:97-121]()

---

## Retrieval Strategy by Tier

The system employs different retrieval entry points based on the V7 injection triggers [apps/memos-local-plugin/core/retrieval/retrieve.ts:1-13]().

| Trigger | Tiers | Tier 1 (Skill) | Tier 2 (Trace) | Tier 3 (World) | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `turn_start` | 1+2+3 | Yes | Yes | Yes | Full context injection before user message [apps/memos-local-plugin/core/retrieval/retrieve.ts:97-121](). |
| `tool_driven` | 2+3 | No | Yes | Yes | Shrunk context for `memory_*` tool calls [apps/memos-local-plugin/core/retrieval/retrieve.ts:125-141](). |
| `skill_invoke`| 1 | Primary | Yes | No | Just-in-time guidance for a specific skill [apps/memos-local-plugin/core/retrieval/retrieve.ts:145-170](). |
| `sub_agent` | 2+3 | No | Yes | Yes | Context for sub-agent tasks [apps/memos-local-plugin/core/retrieval/retrieve.ts:174-187](). |
| `repair` | 1+2 | Yes | Yes | No | Unblocking loops via decision repair [apps/memos-local-plugin/core/retrieval/retrieve.ts:191-204](). |

Sources: [apps/memos-local-plugin/core/retrieval/retrieve.ts:1-18](), [apps/memos-local-plugin/core/pipeline/orchestrator.ts:35-43](), [apps/memos-local-plugin/core/pipeline/types.ts:84-94]()

---

# Page: Retrieval and Skill Crystallization

# Retrieval and Skill Crystallization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/agent-contract/dto.ts](apps/memos-local-plugin/agent-contract/dto.ts)
- [apps/memos-local-plugin/agent-contract/memory-core.ts](apps/memos-local-plugin/agent-contract/memory-core.ts)
- [apps/memos-local-plugin/core/llm/prompts/index.ts](apps/memos-local-plugin/core/llm/prompts/index.ts)
- [apps/memos-local-plugin/core/llm/prompts/l2-induction.ts](apps/memos-local-plugin/core/llm/prompts/l2-induction.ts)
- [apps/memos-local-plugin/core/llm/prompts/l3-abstraction.ts](apps/memos-local-plugin/core/llm/prompts/l3-abstraction.ts)
- [apps/memos-local-plugin/core/llm/prompts/retrieval-filter.ts](apps/memos-local-plugin/core/llm/prompts/retrieval-filter.ts)
- [apps/memos-local-plugin/core/pipeline/memory-core.ts](apps/memos-local-plugin/core/pipeline/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/orchestrator.ts](apps/memos-local-plugin/core/pipeline/orchestrator.ts)
- [apps/memos-local-plugin/core/pipeline/types.ts](apps/memos-local-plugin/core/pipeline/types.ts)
- [apps/memos-local-plugin/core/retrieval/ALGORITHMS.md](apps/memos-local-plugin/core/retrieval/ALGORITHMS.md)
- [apps/memos-local-plugin/core/retrieval/injector.ts](apps/memos-local-plugin/core/retrieval/injector.ts)
- [apps/memos-local-plugin/core/retrieval/llm-filter.ts](apps/memos-local-plugin/core/retrieval/llm-filter.ts)
- [apps/memos-local-plugin/core/retrieval/retrieve.ts](apps/memos-local-plugin/core/retrieval/retrieve.ts)
- [apps/memos-local-plugin/core/retrieval/tier2-trace.ts](apps/memos-local-plugin/core/retrieval/tier2-trace.ts)
- [apps/memos-local-plugin/docs/PROMPT-INJECTION-AND-RETRIEVAL-FILTER.md](apps/memos-local-plugin/docs/PROMPT-INJECTION-AND-RETRIEVAL-FILTER.md)
- [apps/memos-local-plugin/tests/unit/bridge/methods.test.ts](apps/memos-local-plugin/tests/unit/bridge/methods.test.ts)
- [apps/memos-local-plugin/tests/unit/llm/prompts.test.ts](apps/memos-local-plugin/tests/unit/llm/prompts.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts](apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts](apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts)
- [apps/memos-local-plugin/tests/unit/retrieval/injector.test.ts](apps/memos-local-plugin/tests/unit/retrieval/injector.test.ts)
- [apps/memos-local-plugin/tests/unit/retrieval/llm-filter.test.ts](apps/memos-local-plugin/tests/unit/retrieval/llm-filter.test.ts)
- [apps/memos-local-plugin/tests/unit/retrieval/tier2.test.ts](apps/memos-local-plugin/tests/unit/retrieval/tier2.test.ts)
- [apps/memos-local-plugin/viewer/src/views/LogsView.tsx](apps/memos-local-plugin/viewer/src/views/LogsView.tsx)

</details>



This page documents the multi-tier retrieval pipeline and the skill crystallization system within the `memos-local-plugin`. These systems bridge the gap between raw execution traces and high-level agent capabilities.

## Multi-Tier Retrieval Pipeline

The retrieval system is designed as a three-tier architecture that balances granular execution history with abstract cognitive models. It uses a combination of vector search, Full-Text Search (FTS), and structural matching to surface relevant context.

### Retrieval Entry Points

Retrieval is triggered by specific agent events via the `createPipeline` orchestrator [apps/memos-local-plugin/core/pipeline/orchestrator.ts:36-41](). Each entry point in `retrieve.ts` picks a specific mix of tiers and constraints [apps/memos-local-plugin/core/retrieval/retrieve.ts:1-18]().

| Trigger | Tiers | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `turn_start` | 1 + 2 + 3 | Full | Full context injection before a user turn [apps/memos-local-plugin/core/retrieval/retrieve.ts:97-121](). |
| `tool_driven` | 2 (+ 3) | Shrunk | Context for a specific `memory_*` tool call [apps/memos-local-plugin/core/retrieval/retrieve.ts:125-141](). |
| `skill_invoke` | 1 | Shrunk | Just-in-time retrieval of a Skill's invocation guide [apps/memos-local-plugin/core/retrieval/retrieve.ts:145-170](). |
| `sub_agent` | 2 + 3 | Shrunk | Context for delegated sub-agents (excludes L1 traces) [apps/memos-local-plugin/core/retrieval/retrieve.ts:174-187](). |
| `decision_repair` | 1 + 2 | Full | Retrieval of anti-patterns to unblock loops [apps/memos-local-plugin/core/retrieval/retrieve.ts:191-205](). |

### Tier Architecture

1.  **Tier 1 (Skill):** Retrieves `SkillCandidate` entities. These are crystallized procedures and invocation guides [apps/memos-local-plugin/core/retrieval/types.ts:102-113]().
2.  **Tier 2 (Experience/Trace/Episode):** Retrieves `TraceCandidate` (step-level records), `ExperienceCandidate` (induced L2 policies), and `EpisodeCandidate` (session rollups) [apps/memos-local-plugin/core/retrieval/types.ts:116-175]().
3.  **Tier 3 (World Model):** Retrieves `WorldModelCandidate` entities, providing structural information about the environment or domain [apps/memos-local-plugin/core/retrieval/types.ts:178-188]().

### Retrieval Data Flow

The following diagram illustrates the flow from a natural language query to the final `InjectionPacket` sent to the agent.

**Title: Retrieval Pipeline and Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Text / Query"]
    end

    subgraph "Code Entity Space (Retrieval Logic)"
        RB["buildQuery() in query-builder.ts"]
        RA["runAll() in retrieve.ts"]
        LF["llmFilterCandidates() in llm-filter.ts"]
        RK["rank() in ranker.ts"]
        INJ["toPacket() in injector.ts"]
    end

    subgraph "Storage Layer (SQLite Repos)"
        T1["skills repo"]
        T2["traces / experience repos"]
        T3["world_model repo"]
    end

    UserQuery --> RB
    RB --> RA
    RA --> T1
    RA --> T2
    RA --> T3
    T1 & T2 & T3 --> RK
    RK --> LF
    LF --> INJ
    INJ --> FinalPacket["InjectionPacket (DTO)"]
```
Sources: [apps/memos-local-plugin/core/retrieval/retrieve.ts:233-280](), [apps/memos-local-plugin/core/retrieval/llm-filter.ts:99-136](), [apps/memos-local-plugin/core/retrieval/injector.ts:92-140]()

## LLM Relevance Filtering

Mechanical retrieval (vector/FTS) often suffers from noise. The system employs an LLM-based precision pass to prune irrelevant candidates before injection [apps/memos-local-plugin/core/retrieval/llm-filter.ts:1-21]().

*   **Implementation:** The `llmFilterCandidates` function sends the query and a numbered list of candidates to an LLM [apps/memos-local-plugin/core/retrieval/llm-filter.ts:131-166]().
*   **Prompting:** It uses the `RETRIEVAL_FILTER_PROMPT`, which instructs the model to pick truly relevant candidates [apps/memos-local-plugin/core/retrieval/llm-filter.ts:25]().
*   **Sufficiency Check:** The LLM reports a `sufficient` boolean, indicating if the kept candidates are enough to answer the query [apps/memos-local-plugin/core/retrieval/llm-filter.ts:171]().
*   **Safe Cutoff:** If the LLM call fails or the deadline is exceeded, the system falls back to a mechanical `safeCutoff` based on relevance scores [apps/memos-local-plugin/core/retrieval/llm-filter.ts:124-127]().
*   **Empty Result Handling:** Unlike legacy versions, new calls no longer mechanically refill a valid empty LLM result, allowing the system to broaden search elsewhere if the LLM deems current candidates irrelevant [apps/memos-local-plugin/core/retrieval/llm-filter.ts:81-84]().

Sources: [apps/memos-local-plugin/core/retrieval/llm-filter.ts:99-205](), [apps/memos-local-plugin/tests/unit/retrieval/llm-filter.test.ts:142-160]()

## Skill Crystallization

Skill crystallization is the process of packaging L2 policies and L1 evidence into a formal, executable `Skill`.

### The Crystallization Process

The crystallization logic is managed through the pipeline's algorithm subscribers [apps/memos-local-plugin/core/pipeline/orchestrator.ts:138-148]().

1.  **Induction:** L2 induction processes traces to form policies [apps/memos-local-plugin/core/pipeline/types.ts:88]().
2.  **Abstraction:** L3 abstraction clusters policies into world-model facts [apps/memos-local-plugin/core/pipeline/types.ts:89]().
3.  **Skill Evolution:** The `reflectLlm` (or `skillEvolver` in health DTOs) reflects on episodes to backpropagate values and identify candidates for skill crystallization [apps/memos-local-plugin/agent-contract/memory-core.ts:61-67](), [apps/memos-local-plugin/core/pipeline/types.ts:146-152]().

### Skill Entity Mapping

The following diagram bridges the conceptual "Skill" to the database schema and code structures.

**Title: Skill Mapping and Code Entities**
```mermaid
graph LR
    subgraph "Input Context"
        P["PolicyRow (types.ts)"]
        T["TraceRow (types.ts)"]
    end

    subgraph "Logic: pipeline/orchestrator.ts"
        BS["buildPipelineSubscribers()"]
        SR["SkillSubscriberHandle"]
    end

    subgraph "Data Structures: types.ts"
        SK["SkillRow"]
        IG["invocationGuide"]
        PJ["procedureJson"]
    end

    P & T --> BS
    BS --> SR
    SR --> SK
    SK --> IG
    SK --> PJ
```
Sources: [apps/memos-local-plugin/core/pipeline/orchestrator.ts:142-148](), [apps/memos-local-plugin/core/types.ts:104-126](), [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts:103-127]()

## Decision Guidance and Injection

The system uses `decisionGuidance` to store structured preferences and anti-patterns. These are rendered as a dedicated section in the injection packet to ensure the agent reads them before choosing its next action [apps/memos-local-plugin/core/retrieval/injector.ts:76-83]().

*   **Suppression:** To avoid redundancy, the injector suppresses Tier-2 experiences if they are already covered by a retrieved Tier-1 Skill, unless the experience is newer than the skill [apps/memos-local-plugin/core/retrieval/injector.ts:159-187]().
*   **Security Delimiters:** Injected memories are wrapped in `UNTRUSTED_MEMORY_NOTICE` blocks to prevent prompt injection from historical data [apps/memos-local-plugin/core/retrieval/injector.ts:38-41]().
*   **XML Wrapping:** Hostile traces containing potential injection strings are wrapped in XML-delimited context tags [apps/memos-local-plugin/tests/unit/retrieval/injector.test.ts:213-230]().

Sources: [apps/memos-local-plugin/core/retrieval/injector.ts:92-140](), [apps/memos-local-plugin/tests/unit/retrieval/injector.test.ts:153-191]()

---

# Page: Adapters and Integration

# Adapters and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/.gitignore](apps/memos-local-plugin/.gitignore)
- [apps/memos-local-plugin/adapters/hermes/install.hermes.sh](apps/memos-local-plugin/adapters/hermes/install.hermes.sh)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py](apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py](apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py](apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py)
- [apps/memos-local-plugin/adapters/openclaw/bridge.ts](apps/memos-local-plugin/adapters/openclaw/bridge.ts)
- [apps/memos-local-plugin/adapters/openclaw/index.ts](apps/memos-local-plugin/adapters/openclaw/index.ts)
- [apps/memos-local-plugin/adapters/openclaw/runtime-lock.ts](apps/memos-local-plugin/adapters/openclaw/runtime-lock.ts)
- [apps/memos-local-plugin/adapters/openclaw/tools.ts](apps/memos-local-plugin/adapters/openclaw/tools.ts)
- [apps/memos-local-plugin/bridge.cts](apps/memos-local-plugin/bridge.cts)
- [apps/memos-local-plugin/core/config/index.ts](apps/memos-local-plugin/core/config/index.ts)
- [apps/memos-local-plugin/core/config/writer.ts](apps/memos-local-plugin/core/config/writer.ts)
- [apps/memos-local-plugin/core/pipeline/recovery-constants.ts](apps/memos-local-plugin/core/pipeline/recovery-constants.ts)
- [apps/memos-local-plugin/core/pipeline/retrieval-repos.ts](apps/memos-local-plugin/core/pipeline/retrieval-repos.ts)
- [apps/memos-local-plugin/core/storage/migrator.ts](apps/memos-local-plugin/core/storage/migrator.ts)
- [apps/memos-local-plugin/install.ps1](apps/memos-local-plugin/install.ps1)
- [apps/memos-local-plugin/install.sh](apps/memos-local-plugin/install.sh)
- [apps/memos-local-plugin/openclaw.plugin.json](apps/memos-local-plugin/openclaw.plugin.json)
- [apps/memos-local-plugin/server/routes/auth.ts](apps/memos-local-plugin/server/routes/auth.ts)
- [apps/memos-local-plugin/server/routes/health.ts](apps/memos-local-plugin/server/routes/health.ts)
- [apps/memos-local-plugin/tests/integration/diagnostic-mode.test.ts](apps/memos-local-plugin/tests/integration/diagnostic-mode.test.ts)
- [apps/memos-local-plugin/tests/python/test_bridge_client.py](apps/memos-local-plugin/tests/python/test_bridge_client.py)
- [apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py](apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py)
- [apps/memos-local-plugin/tests/unit/adapters/openclaw-bridge.test.ts](apps/memos-local-plugin/tests/unit/adapters/openclaw-bridge.test.ts)
- [apps/memos-local-plugin/tests/unit/adapters/openclaw-e2e.test.ts](apps/memos-local-plugin/tests/unit/adapters/openclaw-e2e.test.ts)
- [apps/memos-local-plugin/tests/unit/adapters/openclaw-runtime-lock.test.ts](apps/memos-local-plugin/tests/unit/adapters/openclaw-runtime-lock.test.ts)
- [apps/memos-local-plugin/tests/unit/adapters/openclaw-runtime.test.ts](apps/memos-local-plugin/tests/unit/adapters/openclaw-runtime.test.ts)
- [apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts](apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts)
- [apps/memos-local-plugin/tests/unit/config/writer.test.ts](apps/memos-local-plugin/tests/unit/config/writer.test.ts)
- [apps/memos-local-plugin/tests/unit/install/hermes-provider-link.test.ts](apps/memos-local-plugin/tests/unit/install/hermes-provider-link.test.ts)
- [apps/memos-local-plugin/tests/unit/install/production-peer-deps.test.ts](apps/memos-local-plugin/tests/unit/install/production-peer-deps.test.ts)
- [apps/memos-local-plugin/tests/unit/retrieval/integration.test.ts](apps/memos-local-plugin/tests/unit/retrieval/integration.test.ts)

</details>



This section documents the integration layer that connects the **Reflect2Evolve** memory core with external agent frameworks, specifically **OpenClaw** and **Hermes**. The integration relies on a language-agnostic JSON-RPC bridge that allows Python-based agents to consume the TypeScript-based memory services.

## Architecture Overview

The integration architecture follows a bridge pattern. The memory core runs as a standalone Node.js process (`bridge.cts`), while agents communicate with it through a lightweight Python client or direct plugin injection.

### Integration Data Flow

The following diagram illustrates the lifecycle of a memory-augmented turn, from the agent host through the JSON-RPC bridge to the `MemoryCore` facade.

**Turn Lifecycle and Bridge Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent Host (Hermes/OpenClaw)"
    participant PyClient as "MemosBridgeClient (Python)"
    participant Bridge as "bridge.cts (Node.js)"
    participant Core as "MemoryCore (TypeScript)"

    Note over Agent, Core: Turn Start
    Agent->>PyClient: prefetch(user_text)
    PyClient->>Bridge: JSON-RPC "turn.start"
    Bridge->>Core: onTurnStart(TurnInputDTO)
    Core-->>Bridge: RetrievalResultDTO
    Bridge-->>PyClient: { injectedContext: "..." }
    PyClient-->>Agent: context string

    Note over Agent, Core: Agent Execution (Tools)
    Agent->>PyClient: handle_tool_call(name, args)
    PyClient->>Bridge: JSON-RPC "tool.record"
    Bridge->>Core: recordToolOutcome(ToolOutcomeDTO)

    Note over Agent, Core: Turn End
    Agent->>PyClient: sync_turn(user_text, agent_text)
    PyClient->>Bridge: JSON-RPC "turn.end"
    Bridge->>Core: onTurnEnd(TurnResultDTO)
    Core-->>Bridge: { traceId: "..." }
    Bridge-->>PyClient: ok
```
Sources: [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py:25-40](), [apps/memos-local-plugin/adapters/openclaw/index.ts:4-16](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:159-166]()

## The JSON-RPC Bridge

The bridge is the primary entry point for non-TypeScript hosts. It is implemented in `bridge.cts` and uses dynamic imports to bridge the CommonJS entry point to the ESM-based memory core.

### Key Components
- **`bridge.cts`**: Entry point that manages process singletons using PID files (`bridge.pid` for viewer-enabled and `bridge-stdio.pid` for headless instances) to prevent process leaks [apps/memos-local-plugin/bridge.cts:87-99]().
- **PID Guarding**: Each new bridge kills its predecessor if the PID file exists, ensuring only one instance owns the agent's memory slot [apps/memos-local-plugin/bridge.cts:141-168]().
- **`bootstrapMemoryCoreFull`**: Bootstraps the full pipeline, including storage, migrations, and LLM providers [apps/memos-local-plugin/bridge.cts:199-201]().
- **Viewer Lifecycle**: Each agent owns its own HTTP port (OpenClaw: `18799`, Hermes: `18800`) [apps/memos-local-plugin/bridge.cts:15-19]().

Sources: [apps/memos-local-plugin/bridge.cts:1-26](), [apps/memos-local-plugin/bridge.cts:83-113]()

## Python Bridge Client

The `MemosBridgeClient` class in Python manages the Node.js subprocess and provides a thread-safe interface for sending requests over `stdio`.

### Implementation Details
- **Binary Resolution**: It picks the best entry point, preferring `dist/bridge.mjs` (pure ESM) over legacy `dist/bridge.cjs` to avoid CJS/ESM interop issues in newer Node.js versions [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:96-118]().
- **Process Management**: Spawns the bridge with `--agent` and `--no-viewer` flags. It uses `tsx` as a loader if source files (`.mts`, `.cts`) are used instead of compiled output [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:174-184]().
- **Runtime Scope**: Uses a stable, path-private token safe for use in a PID filename to isolate distinct databases [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:79-82]().
- **Reverse RPC**: Supports reverse-direction calls where the Node.js bridge can request services from the Python host (e.g., using the host's LLM via `host.llm.complete`) [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:159-166]().

Sources: [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:1-11](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:144-153]()

## OpenClaw Adapter

The OpenClaw adapter (`adapters/openclaw/index.ts`) is a native TypeScript plugin that integrates directly into the OpenClaw host.

### Hook Integration
It wires OpenClaw hooks to the `MemoryCore` pipeline:
- **`before_prompt_build`**: Triggers `onTurnStart` for Tier 1+2+3 retrieval and prepends context to the agent's prompt [apps/memos-local-plugin/adapters/openclaw/index.ts:10-10]().
- **`agent_end`**: Triggers `onTurnEnd` for capture and reward chain [apps/memos-local-plugin/adapters/openclaw/index.ts:11-11]().
- **`after_tool_call`**: Records tool outcomes to support decision-repair logic [apps/memos-local-plugin/adapters/openclaw/index.ts:13-13]().

### Runtime Lock
The adapter implements a cross-process lock to prevent duplicate instances from corrupting the SQLite database. It uses an `owner.json` file in the `daemon` directory to track the active PID and viewer port [apps/memos-local-plugin/adapters/openclaw/runtime-lock.ts:7-20](). A "diagnostic mode" (`skipLock`) allows read-only processes like `openclaw doctor` to bypass the lock [apps/memos-local-plugin/adapters/openclaw/runtime-lock.ts:36-40]().

**OpenClaw Runtime Component Map**
```mermaid
graph TD
    subgraph "Code Entities"
        OCP["index.ts (OpenClawPlugin)"]
        MC["MemoryCore"]
        RL["runtime-lock.ts"]
        B["bridge.ts (OpenClawBridge)"]
    end

    subgraph "System Concepts"
        TS["Turn Start Hook"]
        TE["Turn End Hook"]
        LOCK["openclaw-runtime.lock"]
        DB["memos.db"]
    end

    OCP -- "calls" --> B
    B -- "triggers" --> MC
    OCP -- "guards with" --> RL
    RL -- "manages" --> LOCK
    MC -- "writes to" --> DB
    OCP -- "hook: before_prompt_build" --> TS
    OCP -- "hook: agent_end" --> TE
```
Sources: [apps/memos-local-plugin/adapters/openclaw/index.ts:4-16](), [apps/memos-local-plugin/adapters/openclaw/runtime-lock.ts:63-95]()

## Hermes Adapter

The Hermes adapter implements the `MemoryProvider` interface for the Python-based Hermes agent.

### Lifecycle Mapping
| Hermes Hook | MemOS Action | Bridge Method |
| :--- | :--- | :--- |
| `initialize` | Spawn bridge, open session | `session.open` |
| `prefetch` | Tier 1+2+3 retrieval | `turn.start` |
| `sync_turn` | Queue deferred turn end | `turn.end` |
| `on_delegation` | Record subagent outcome | `subagent.record` |
| `handle_tool_call`| Dispatch to JSON-RPC tools | `tool.call` |

Sources: [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py:25-40](), [apps/memos-local-plugin/tests/python/test_bridge_client.py:100-154]()

### Shared Bridge Runtime
To avoid leaking processes, the adapter uses a process-scoped `SharedBridgeRegistry`. This registry tracks bridge instances by their `runtime_home` and `agent` type, ensuring that multiple provider instances within the same Hermes process share a single Node.js bridge [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py:42-44]().

Sources: [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py:69-79](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:40-50]()

## Installation Scripts

MemOS provides self-contained installation scripts for both Unix (`install.sh`) and Windows (`install.ps1`).

### Implementation Details
- **Node.js Bootstrap**: Automatically installs Node.js 22 if missing or outdated [apps/memos-local-plugin/install.sh:182-188]().
- **Native Rebuilds**: Rebuilds `better-sqlite3` to match the local system's Node.js architecture [apps/memos-local-plugin/install.sh:32]().
- **Binary Path Locking**: Writes the path of the Node.js binary to `.memos-node-bin` within the plugin directory to ensure consistency during agent execution [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:85-93]().
- **Agent Configuration**: Patches the `config.yaml` or `openclaw.json` files of the detected agents to register the MemOS provider [apps/memos-local-plugin/install.sh:25-28]().

Sources: [apps/memos-local-plugin/install.sh:1-32](), [apps/memos-local-plugin/install.ps1:1-14](), [apps/memos-local-plugin/install.ps1:94-129]()

## Viewer Authentication

The Memory Viewer includes an opt-in password protection system.

### Auth Implementation
- **Storage**: Credentials are stored in `$HOME/.auth.json` with restricted permissions (`0600`) [apps/memos-local-plugin/server/routes/auth.ts:11-20]().
- **Hashing**: Uses Node's built-in `scrypt` for password hashing [apps/memos-local-plugin/server/routes/auth.ts:22-23]().
- **Cookie Scoping**: To prevent session conflicts when multiple agents share the same `localhost` origin, cookies are named per-agent: `memos_sess_openclaw` and `memos_sess_hermes` [apps/memos-local-plugin/server/routes/auth.ts:26-43]().

Sources: [apps/memos-local-plugin/server/routes/auth.ts:1-59](), [apps/memos-local-plugin/server/routes/auth.ts:87-90]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/scripts/PrefEval/pref_mem0.py](evaluation/scripts/PrefEval/pref_mem0.py)
- [evaluation/scripts/PrefEval/pref_memobase.py](evaluation/scripts/PrefEval/pref_memobase.py)
- [evaluation/scripts/PrefEval/pref_memos.py](evaluation/scripts/PrefEval/pref_memos.py)
- [evaluation/scripts/PrefEval/pref_memu.py](evaluation/scripts/PrefEval/pref_memu.py)
- [evaluation/scripts/PrefEval/pref_supermemory.py](evaluation/scripts/PrefEval/pref_supermemory.py)
- [evaluation/scripts/PrefEval/pref_zep.py](evaluation/scripts/PrefEval/pref_zep.py)
- [evaluation/scripts/locomo/locomo_eval.py](evaluation/scripts/locomo/locomo_eval.py)
- [evaluation/scripts/locomo/locomo_ingestion.py](evaluation/scripts/locomo/locomo_ingestion.py)
- [evaluation/scripts/locomo/locomo_metric.py](evaluation/scripts/locomo/locomo_metric.py)
- [evaluation/scripts/locomo/locomo_responses.py](evaluation/scripts/locomo/locomo_responses.py)
- [evaluation/scripts/locomo/locomo_search.py](evaluation/scripts/locomo/locomo_search.py)
- [evaluation/scripts/locomo/prompts.py](evaluation/scripts/locomo/prompts.py)
- [evaluation/scripts/longmemeval/lme_eval.py](evaluation/scripts/longmemeval/lme_eval.py)
- [evaluation/scripts/longmemeval/lme_ingestion.py](evaluation/scripts/longmemeval/lme_ingestion.py)
- [evaluation/scripts/longmemeval/lme_metric.py](evaluation/scripts/longmemeval/lme_metric.py)
- [evaluation/scripts/longmemeval/lme_responses.py](evaluation/scripts/longmemeval/lme_responses.py)
- [evaluation/scripts/longmemeval/lme_search.py](evaluation/scripts/longmemeval/lme_search.py)
- [evaluation/scripts/personamem/pm_ingestion.py](evaluation/scripts/personamem/pm_ingestion.py)
- [evaluation/scripts/personamem/pm_metric.py](evaluation/scripts/personamem/pm_metric.py)
- [evaluation/scripts/personamem/pm_responses.py](evaluation/scripts/personamem/pm_responses.py)
- [evaluation/scripts/personamem/pm_search.py](evaluation/scripts/personamem/pm_search.py)
- [evaluation/scripts/run_prefeval_eval.sh](evaluation/scripts/run_prefeval_eval.sh)
- [evaluation/scripts/utils/client.py](evaluation/scripts/utils/client.py)
- [evaluation/scripts/utils/prompts.py](evaluation/scripts/utils/prompts.py)

</details>



The MemOS Evaluation Framework is a comprehensive benchmarking suite designed to assess the performance of Memory Operating Systems. It supports several industry-standard datasets and provides a unified interface to compare MemOS against other memory frameworks such as `mem0`, `zep`, `memobase`, `memu`, and `supermemory`.

The framework automates the entire evaluation lifecycle: ingesting historical conversation data, performing memory-augmented searches, generating LLM responses based on retrieved context, and scoring those responses using both traditional NLP metrics and LLM-as-a-Judge protocols.

## Evaluation Pipeline Architecture

The evaluation process is divided into four distinct stages, typically executed via Python modules or shell scripts that orchestrate the flow for each dataset.

### High-Level Evaluation Flow
The following diagram illustrates the transition from raw dataset entities to the code-level execution flow within the `evaluation/scripts` directory, mapping dataset types to specific processing scripts.

```mermaid
graph TD
    subgraph "Natural Language Space (Datasets)"
        D1["LoCoMo (locomo10.json)"]
        D2["LongMemEval (longmemeval_s.json)"]
        D3["PrefEval (pref_processed.jsonl)"]
        D4["PersonaMem (pm_data)"]
    end

    subgraph "Code Entity Space (Evaluation Pipeline)"
        INGEST["Ingestion Scripts<br/>(locomo_ingestion.py / lme_ingestion.py / pm_ingestion.py)"]
        SEARCH["Search Scripts<br/>(locomo_search.py / lme_search.py / pm_search.py)"]
        GEN["Response Generation<br/>(locomo_responses.py / lme_responses.py / pm_responses.py)"]
        EVAL["Metric Calculation<br/>(locomo_eval.py / lme_eval.py / pm_metric.py)"]
        
        CLIENT["MemosApiClient / MemosApiOnlineClient<br/>(utils/client.py)"]
    end

    D1 --> INGEST
    D2 --> INGEST
    D3 --> INGEST
    D4 --> INGEST
    INGEST --> CLIENT
    CLIENT -->|"POST /product/add"| MOS["MemOS Instance"]
    
    MOS -->|"POST /product/search"| SEARCH
    SEARCH --> GEN
    GEN --> EVAL
```
**Sources:** [evaluation/scripts/utils/client.py:145-172](), [evaluation/scripts/locomo/locomo_ingestion.py:22-88](), [evaluation/scripts/longmemeval/lme_search.py:80-168](), [evaluation/scripts/personamem/pm_ingestion.py:124-187]()

## Supported Benchmarks

MemOS includes specialized scripts for several memory-intensive benchmarks. For detailed documentation on each, see [Evaluation Benchmarks](#15.1).

| Benchmark | Focus | Primary Metrics |
| :--- | :--- | :--- |
| **LoCoMo** | Long-term conversation memory (35+ sessions) | LLM-as-a-Judge (Correct/Wrong), ROUGE, BLEU |
| **LongMemEval** | Long-context retrieval over sessions | F1, METEOR, BERTScore, Semantic Similarity |
| **PrefEval** | User preference extraction | Accuracy of preference-based reasoning |
| **PersonaMem** | Personal attribute recall | Multiple-choice accuracy (a, b, c, d) |

### Multi-Framework Comparison
The framework includes a `ZepClient`, `Mem0Client`, `MemobaseClient`, `MemuClient`, and `SupermemoryClient` in `evaluation/scripts/utils/client.py` to allow side-by-side performance comparisons using the same datasets.

**Sources:** [evaluation/scripts/utils/client.py:19-144](), [evaluation/scripts/locomo/locomo_eval.py:123-175](), [evaluation/scripts/longmemeval/lme_search.py:113-146]()

## Core Components

### 1. Unified Client Interface
The `MemosApiClient` and `MemosApiOnlineClient` classes wrap the MemOS REST API, providing standardized `add` and `search` methods. These methods handle JSON payload construction for endpoints like `/product/add` and `/product/search`.

```python
# [evaluation/scripts/utils/client.py:145-172]
class MemosApiClient:
    def add(self, messages, user_id, conv_id, batch_size): 
        # Calls /product/add with user_id and mem_cube_id
        ...
    def search(self, query, user_id, top_k):
        # Calls /product/search with mode and preference flags
        ...
```
**Sources:** [evaluation/scripts/utils/client.py:145-197]()

### 2. Search & Retrieval Integration
Each benchmark implements a search module (e.g., `locomo_search.py`, `lme_search.py`, `pm_search.py`) that maps dataset queries to MemOS search parameters. It supports various search modes and incorporates `reference_time` to handle temporal reasoning queries.

**Sources:** [evaluation/scripts/locomo/locomo_search.py:99-125](), [evaluation/scripts/longmemeval/lme_search.py:44-55](), [evaluation/scripts/personamem/pm_search.py:82-92]()

### 3. Automated Scoring (LLM-as-a-Judge)
The framework uses `gpt-4o-mini` as a default judge to evaluate if generated answers match "Gold" answers. The `locomo_grader` and `lme_grader` functions use specific prompt templates to ensure the judge is "generous" with semantic matches while remaining strict on factual accuracy, especially for dates.

```mermaid
sequenceDiagram
    participant S as Evaluation Script (locomo_eval.py)
    participant L as LLM Judge (gpt-4o-mini)
    participant U as Utility (extract_label_json)
    S->>L: Question + Gold Answer + Generated Answer
    Note over L: Apply accuracy_prompt
    L-->>S: Raw String Response
    S->>U: extract_label_json(text)
    U-->>S: {"label": "CORRECT/WRONG"}
    S->>S: Update category_scores
```
**Sources:** [evaluation/scripts/locomo/locomo_eval.py:51-117](), [evaluation/scripts/longmemeval/lme_responses.py:18-33]()

## Running Evaluations

Evaluations are typically triggered via shell scripts or Python entry points. For example, `run_prefeval_eval.sh` orchestrates a 3-step process: `add` (ingestion), `search` (retrieval), and `response` (generation), followed by `pref_eval.py` for scoring. Results are saved in the `results/` directory as JSON and success logs.

For instructions on setting up your environment and executing these scripts, see [Running Evaluations](#15.2).

**Sources:** [evaluation/scripts/run_prefeval_eval.sh:84-142](), [evaluation/scripts/PrefEval/pref_memos.py:177-212]()

---

### Child Pages
- **[Evaluation Benchmarks](#15.1)**: Deep dive into the datasets (LoCoMo, LongMemEval, PrefEval, PersonaMem, LongBench-v2) and their evaluation scripts.
- **[Running Evaluations](#15.2)**: Guide for configuring and running evaluation scripts against local or cloud MemOS instances.

---

# Page: Evaluation Benchmarks

# Evaluation Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/scripts/PrefEval/pref_mem0.py](evaluation/scripts/PrefEval/pref_mem0.py)
- [evaluation/scripts/PrefEval/pref_memobase.py](evaluation/scripts/PrefEval/pref_memobase.py)
- [evaluation/scripts/PrefEval/pref_memos.py](evaluation/scripts/PrefEval/pref_memos.py)
- [evaluation/scripts/PrefEval/pref_memu.py](evaluation/scripts/PrefEval/pref_memu.py)
- [evaluation/scripts/PrefEval/pref_supermemory.py](evaluation/scripts/PrefEval/pref_supermemory.py)
- [evaluation/scripts/PrefEval/pref_zep.py](evaluation/scripts/PrefEval/pref_zep.py)
- [evaluation/scripts/locomo/locomo_eval.py](evaluation/scripts/locomo/locomo_eval.py)
- [evaluation/scripts/locomo/locomo_ingestion.py](evaluation/scripts/locomo/locomo_ingestion.py)
- [evaluation/scripts/locomo/locomo_metric.py](evaluation/scripts/locomo/locomo_metric.py)
- [evaluation/scripts/locomo/locomo_responses.py](evaluation/scripts/locomo/locomo_responses.py)
- [evaluation/scripts/locomo/locomo_search.py](evaluation/scripts/locomo/locomo_search.py)
- [evaluation/scripts/locomo/prompts.py](evaluation/scripts/locomo/prompts.py)
- [evaluation/scripts/long_bench-v2/longbench_v2_ingestion.py](evaluation/scripts/long_bench-v2/longbench_v2_ingestion.py)
- [evaluation/scripts/long_bench-v2/longbench_v2_metric.py](evaluation/scripts/long_bench-v2/longbench_v2_metric.py)
- [evaluation/scripts/long_bench-v2/longbench_v2_responses.py](evaluation/scripts/long_bench-v2/longbench_v2_responses.py)
- [evaluation/scripts/long_bench-v2/longbench_v2_search.py](evaluation/scripts/long_bench-v2/longbench_v2_search.py)
- [evaluation/scripts/long_bench-v2/wait_scheduler.py](evaluation/scripts/long_bench-v2/wait_scheduler.py)
- [evaluation/scripts/longmemeval/lme_eval.py](evaluation/scripts/longmemeval/lme_eval.py)
- [evaluation/scripts/longmemeval/lme_ingestion.py](evaluation/scripts/longmemeval/lme_ingestion.py)
- [evaluation/scripts/longmemeval/lme_metric.py](evaluation/scripts/longmemeval/lme_metric.py)
- [evaluation/scripts/longmemeval/lme_responses.py](evaluation/scripts/longmemeval/lme_responses.py)
- [evaluation/scripts/longmemeval/lme_search.py](evaluation/scripts/longmemeval/lme_search.py)
- [evaluation/scripts/personamem/pm_ingestion.py](evaluation/scripts/personamem/pm_ingestion.py)
- [evaluation/scripts/personamem/pm_metric.py](evaluation/scripts/personamem/pm_metric.py)
- [evaluation/scripts/personamem/pm_responses.py](evaluation/scripts/personamem/pm_responses.py)
- [evaluation/scripts/personamem/pm_search.py](evaluation/scripts/personamem/pm_search.py)
- [evaluation/scripts/run_longbench_v2_eval.sh](evaluation/scripts/run_longbench_v2_eval.sh)
- [evaluation/scripts/run_prefeval_eval.sh](evaluation/scripts/run_prefeval_eval.sh)
- [evaluation/scripts/utils/client.py](evaluation/scripts/utils/client.py)
- [evaluation/scripts/utils/prompts.py](evaluation/scripts/utils/prompts.py)

</details>



The MemOS Evaluation Framework provides a standardized suite of scripts and utilities to benchmark the performance of the Memory Operating System against state-of-the-art memory-augmented LLM solutions. It supports several industry-standard datasets, focusing on long-term memory retrieval, persona consistency, and preference management.

## Supported Benchmarks

The framework evaluates the system across five primary benchmarks, each targeting specific capabilities of the memory architecture:

| Benchmark | Focus Area | Key Metrics |
| :--- | :--- | :--- |
| **LoCoMo** | Long-context conversation memory | BLEU, ROUGE, METEOR, BERTScore, LLM-as-a-Judge |
| **LongMemEval** | Retrieval of specific facts from long histories | Accuracy, Evidence retrieval, Latency |
| **PrefEval** | User preference retention and application | Retrieval precision, Response alignment |
| **PersonaMem** | Consistent persona-based interactions | Multiple-choice accuracy (Persona-driven) |
| **LongBench-v2** | Extreme long-context understanding | Knowledge retrieval accuracy (A/B/C/D) |

**Sources:** [evaluation/scripts/locomo/locomo_eval.py:123-174](), [evaluation/scripts/PrefEval/pref_memos.py:178-212](), [evaluation/scripts/personamem/pm_responses.py:20-48]()

## Code Entity Space: Evaluation Architecture

The evaluation system is structured as a multi-stage pipeline: Ingestion, Search, Response Generation, and Metric Calculation. It utilizes a unified client interface to interact with MemOS and other baseline frameworks (e.g., Mem0, Zep, Memobase).

### Evaluation Data Flow

The following diagram illustrates how raw benchmark data transitions through the code entities to produce evaluation results.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW_DATA["Benchmark JSON/CSV"]
        QUERY["User Question"]
        GOLD["Gold Answer"]
    end

    subgraph "CodeEntitySpace"
        INGEST["ingest_session / ingest_conv<br/>(e.g., locomo_ingestion.py)"]
        CLIENT["MemosApiClient / ZepClient<br/>(utils/client.py)"]
        SEARCH["process_user / search_query<br/>(e.g., pm_search.py)"]
        RESP["pm_response / lme_response<br/>(e.g., pm_responses.py)"]
        EVAL["locomo_grader / calculate_accuracy<br/>(e.g., locomo_eval.py)"]
    end

    RAW_DATA --> INGEST
    INGEST -->|add| CLIENT
    QUERY --> SEARCH
    SEARCH -->|search| CLIENT
    CLIENT -->|Context| RESP
    RESP -->|Generated Answer| EVAL
    GOLD --> EVAL
    EVAL --> RESULTS["Final Metrics (JSON)"]
```

**Sources:** [evaluation/scripts/locomo/locomo_ingestion.py:22-88](), [evaluation/scripts/personamem/pm_search.py:174-216](), [evaluation/scripts/personamem/pm_responses.py:51-66](), [evaluation/scripts/locomo/locomo_eval.py:74-117](), [evaluation/scripts/utils/client.py:145-197]()

## Implementation Details

### 1. Unified Client Interface
The evaluation scripts rely on client wrappers in `evaluation/scripts/utils/client.py` to abstract the REST API calls to the MemOS server or other frameworks.

*   **`MemosApiClient.add()`**: Sends a batch of messages to the `/product/add` endpoint. It supports `user_id`, `mem_cube_id`, and `conversation_id` parameters [evaluation/scripts/utils/client.py:150-172]().
*   **`MemosApiClient.search()`**: Queries the `/product/search` endpoint. It defaults to `fast` mode and includes preference memory retrieval (`include_preference=True`) [evaluation/scripts/utils/client.py:174-195]().
*   **External Baselines**: The framework includes clients for `ZepClient` [evaluation/scripts/utils/client.py:19-48](), `Mem0Client` [evaluation/scripts/utils/client.py:51-92](), and `MemobaseClient` [evaluation/scripts/utils/client.py:95-142]().

### 2. LoCoMo Evaluation Pipeline
LoCoMo focuses on complex conversational history. The ingestion process maps speakers to `user_id` strings to simulate multi-user memory cubes.

*   **Ingestion**: `locomo_ingestion.py` processes sessions and maps speaker A/B to specific MemOS `user_id` formats: `locomo_exp_user_{idx}_speaker_a_{version}` [evaluation/scripts/locomo/locomo_ingestion.py:97-98]().
*   **Grading**: The `locomo_grader` function uses an LLM-as-a-Judge approach, specifically looking for "CORRECT" or "WRONG" labels in a JSON format using the `extract_label_json` utility [evaluation/scripts/locomo/locomo_eval.py:51-71](), [evaluation/scripts/locomo/locomo_eval.py:74-117]().

### 3. PrefEval Pipeline
PrefEval measures how well the system handles user preferences over time, often adding "irrelevant turns" to test retrieval robustness.

*   **Pipeline Stages**: Managed via `run_prefeval_eval.sh`, which executes `pref_memos.py` (or other library-specific scripts) in three distinct modes: `add`, `search`, and `response` [evaluation/scripts/run_prefeval_eval.sh:84-133]().
*   **Irrelevant Turns**: The script can inject 10 or 300 irrelevant conversation turns (via `irre_10` and `irre_300`) to stress-test the memory's noise filtering capabilities [evaluation/scripts/PrefEval/pref_memos.py:44-47]().

### 4. PersonaMem and LongMemEval
These benchmarks evaluate consistency and long-context retrieval.

*   **PersonaMem Choice Extraction**: The function `extract_choice_answer` uses regex to find patterns like `(a)` or `\b[a-d]\b` within the LLM's generated response to validate multiple-choice accuracy [evaluation/scripts/personamem/pm_responses.py:20-48]().
*   **LongMemEval Retrieval**: `lme_search.py` retrieves context using `memos_search`, which combines text memories and preference strings [evaluation/scripts/longmemeval/lme_search.py:44-55]().

## System Mapping: Benchmarks to Code Entities

This diagram maps specific benchmark components to the corresponding Python classes and functions within the `evaluation/` directory.

```mermaid
classDiagram
    class BenchmarkDataset {
        +locomo10.json
        +longmemeval_s.json
        +pref_processed.jsonl
    }

    class ClientInterface {
        <<utils/client.py>>
        +MemosApiClient
        +ZepClient
        +Mem0Client
        +MemobaseClient
    }

    class SearchHandlers {
        <<pm_search.py>>
        +memos_search()
        +zep_search()
        <<lme_search.py>>
        +memos_search()
        +mem0_search()
    }

    class Evaluators {
        <<locomo_eval.py>>
        +locomo_grader()
        +calculate_rouge_scores()
        <<personamem/pm_responses.py>>
        +extract_choice_answer()
    }

    BenchmarkDataset --> SearchHandlers : provides queries
    SearchHandlers --> ClientInterface : calls add() / search()
    ClientInterface --> Evaluators : returns results
```

**Sources:** [evaluation/scripts/personamem/pm_search.py:25-92](), [evaluation/scripts/locomo/locomo_eval.py:74-133](), [evaluation/scripts/longmemeval/lme_search.py:23-77](), [evaluation/scripts/utils/client.py:19-145]()

## Metric Calculation Details

The framework implements standard NLP metrics alongside LLM-based evaluation:

| Metric | Implementation Entity | Purpose |
| :--- | :--- | :--- |
| **ROUGE** | `calculate_rouge_scores` | Measures n-gram overlap (1, 2, L) between gold and generated answers [evaluation/scripts/locomo/locomo_eval.py:123-133](). |
| **BLEU** | `calculate_bleu_scores` | Measures precision of n-grams with smoothing [evaluation/scripts/locomo/locomo_eval.py:136-152](). |
| **METEOR** | `calculate_meteor_score` | Alignment-based metric for translation quality [evaluation/scripts/locomo/locomo_eval.py:155-160](). |
| **Semantic Similarity** | `calculate_semantic_similarity` | Uses `SentenceTransformer` (Qwen3-Embedding-0.6B) and cosine distance [evaluation/scripts/locomo/locomo_eval.py:163-174](). |
| **LLM-as-a-Judge** | `locomo_grader` | Uses `gpt-4o-mini` (default) to verify factual correctness [evaluation/scripts/locomo/locomo_eval.py:74-117](). |

**Sources:** [evaluation/scripts/locomo/locomo_eval.py:74-174](), [evaluation/scripts/personamem/pm_responses.py:20-48]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/.env-example](evaluation/.env-example)
- [evaluation/scripts/locomo/locomo_eval.py](evaluation/scripts/locomo/locomo_eval.py)
- [evaluation/scripts/locomo/locomo_ingestion.py](evaluation/scripts/locomo/locomo_ingestion.py)
- [evaluation/scripts/locomo/locomo_metric.py](evaluation/scripts/locomo/locomo_metric.py)
- [evaluation/scripts/locomo/locomo_openai.py](evaluation/scripts/locomo/locomo_openai.py)
- [evaluation/scripts/locomo/locomo_rag.py](evaluation/scripts/locomo/locomo_rag.py)
- [evaluation/scripts/locomo/locomo_responses.py](evaluation/scripts/locomo/locomo_responses.py)
- [evaluation/scripts/locomo/locomo_search.py](evaluation/scripts/locomo/locomo_search.py)
- [evaluation/scripts/locomo/prompts.py](evaluation/scripts/locomo/prompts.py)
- [evaluation/scripts/longmemeval/lme_eval.py](evaluation/scripts/longmemeval/lme_eval.py)
- [evaluation/scripts/longmemeval/lme_ingestion.py](evaluation/scripts/longmemeval/lme_ingestion.py)
- [evaluation/scripts/longmemeval/lme_metric.py](evaluation/scripts/longmemeval/lme_metric.py)
- [evaluation/scripts/longmemeval/lme_rag.py](evaluation/scripts/longmemeval/lme_rag.py)
- [evaluation/scripts/longmemeval/lme_responses.py](evaluation/scripts/longmemeval/lme_responses.py)
- [evaluation/scripts/longmemeval/lme_search.py](evaluation/scripts/longmemeval/lme_search.py)
- [evaluation/scripts/run_openai_eval.sh](evaluation/scripts/run_openai_eval.sh)
- [evaluation/scripts/run_rag_eval.sh](evaluation/scripts/run_rag_eval.sh)
- [evaluation/scripts/utils/client.py](evaluation/scripts/utils/client.py)
- [evaluation/scripts/utils/prompts.py](evaluation/scripts/utils/prompts.py)
- [src/memos/mem_cube/navie.py](src/memos/mem_cube/navie.py)
- [src/memos/memories/textual/prefer_text_memory/factory.py](src/memos/memories/textual/prefer_text_memory/factory.py)

</details>



The MemOS evaluation framework provides a standardized suite for benchmarking memory-augmented AI systems. It supports multiple datasets including **LoCoMo**, **LongMemEval**, **PrefEval**, and **PersonaMem**. The framework is designed to test ingestion performance, retrieval accuracy (Recall/Precision), and the quality of memory-augmented generation (LLM-as-a-judge).

## Evaluation Architecture

The evaluation process follows a four-stage pipeline: **Ingestion**, **Search**, **Response Generation**, and **Metric Calculation**. This pipeline is implemented across various scripts that interact with either a local MemOS instance or the MemOS Cloud API.

### Data Flow and Component Interaction

The diagram below illustrates how evaluation scripts bridge the gap between raw datasets and the MemOS API entities.

**Evaluation Pipeline to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Dataset Space"
        D1["LoCoMo (locomo10.json)"]
        D2["LongMemEval (longmemeval_s.json)"]
    end

    subgraph "Execution Layer (Scripts)"
        ING["Ingestion Scripts<br/>(locomo_ingestion.py, lme_ingestion.py)"]
        SRCH["Search Scripts<br/>(locomo_search.py, lme_search.py)"]
        RAG["RAG Managers<br/>(locomo_rag.py, lme_rag.py)"]
        MET["Metric Scripts<br/>(locomo_metric.py, lme_metric.py)"]
    end

    subgraph "MemOS Code Entities"
        Client["MemosApiClient / MemosApiOnlineClient"]
        Add["POST /product/add"]
        Search["POST /product/search"]
    end

    D1 --> ING
    D2 --> ING
    ING -- "calls add()" --> Client
    Client -- "Request" --> Add
    
    SRCH -- "calls search()" --> Client
    Client -- "Request" --> Search
    
    RAG -- "Vector Similarity" --> SRCH
    Search -- "Returns context" --> MET
```
**Sources:** [evaluation/scripts/utils/client.py:145-197](), [evaluation/scripts/longmemeval/lme_search.py:113-146](), [evaluation/scripts/locomo/locomo_rag.py:38-44](), [evaluation/scripts/longmemeval/lme_rag.py:29-31]()

## Client Implementation

Evaluations utilize the `MemosApiClient` (for local instances) or `MemosApiOnlineClient` (for cloud). These clients abstract the REST communication with the MemOS server.

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `MemosApiClient` | Interfaces with local MemOS instances via `MEMOS_URL`. | `add()`, `search()` |
| `MemosApiOnlineClient` | Interfaces with MemOS Cloud via `MEMOS_ONLINE_URL`. | `add()`, `search()` |
| `ZepClient` | Baseline implementation for Zep Cloud benchmarking. | `add()`, `search()` |
| `Mem0Client` | Baseline implementation for Mem0 (with graph support). | `add()`, `search()` |
| `MemobaseClient` | Integration for Memobase baseline comparison. | `add()`, `search()`, `delete_user()` |

**Sources:** [evaluation/scripts/utils/client.py:19-210](), [evaluation/scripts/utils/client.py:95-143]()

## Running Benchmarks

### 1. Environment Setup
Before running evaluations, configure the `.env` file in the `evaluation/` directory using the provided example:
*   `MODEL`: Model used for memory processing (e.g., `gpt-4o-mini`).
*   `CHAT_MODEL`: The LLM used for generating responses.
*   `MEMOS_URL`: URL of your local server (default: `http://127.0.0.1:8001`).
*   `MEMOS_KEY`: Your API authorization token.

**Sources:** [evaluation/.env-example:1-23]()

### 2. LoCoMo Evaluation
LoCoMo focuses on long-term conversations. The framework supports ingestion, search, and response generation phases.

*   **Ingestion:** The `locomo_ingestion.py` script handles session-by-session data loading. It converts speaker dialogues into memory messages with specific roles and timestamps [evaluation/scripts/locomo/locomo_ingestion.py:22-88]().
*   **Search:** `locomo_search.py` performs queries against the ingested data. For MemOS, it calls `client.search` and formats the results using `TEMPLATE_MEMOS` [evaluation/scripts/locomo/locomo_search.py:99-125]().
*   **Response Generation:** `locomo_responses.py` uses an `AsyncOpenAI` client to generate answers based on retrieved context and the `ANSWER_PROMPT_MEMOS` template [evaluation/scripts/locomo/locomo_responses.py:26-51]().

**Command for LoCoMo Baseline:**
```bash
./scripts/run_openai_eval.sh
```
This script executes `locomo_openai.py`, followed by `locomo_eval.py` for judging and `locomo_metric.py` for final scoring [evaluation/scripts/run_openai_eval.sh:10-29]().

### 3. LongMemEval (LME)
LME evaluates retrieval across haystack sessions. The `lme_search.py` script uses `ThreadPoolExecutor` to process multiple users in parallel [evaluation/scripts/longmemeval/lme_search.py:197-201]().

*   **Ingestion:** `lme_ingestion.py` processes multi-session conversations, deleting existing user data before re-ingesting to ensure a clean state [evaluation/scripts/longmemeval/lme_ingestion.py:63-117]().
*   **Response:** `lme_responses.py` generates answers using the `LME_ANSWER_PROMPT` and saves them to `lme_responses.json` for metric calculation [evaluation/scripts/longmemeval/lme_responses.py:18-33]().

## Metrics and Grading

The framework uses an "LLM-as-a-judge" approach and traditional NLP metrics to evaluate response quality.

### LLM-as-a-Judge (Grader)
The `locomo_grader` and `lme_grader` functions use a judge model (default: `gpt-4o-mini`) to compare generated answers against gold standards. The grader returns a JSON object with a `label` of "CORRECT" or "WRONG" [evaluation/scripts/locomo/locomo_eval.py:74-120](), [evaluation/scripts/longmemeval/lme_eval.py:161-181]().

### Traditional NLP Metrics
The framework calculates several lexical and semantic metrics:
*   **Lexical:** ROUGE (1, 2, L), BLEU (1-4), METEOR, and F1 score [evaluation/scripts/longmemeval/lme_eval.py:56-128]().
*   **Semantic:** Semantic similarity using `SentenceTransformer` (Qwen/Qwen3-Embedding-0.6B) and BERTScore [evaluation/scripts/longmemeval/lme_eval.py:96-108](), [evaluation/scripts/longmemeval/lme_eval.py:150-157]().

**Evaluation Grading Flow:**
```mermaid
graph LR
    subgraph "Evaluation Logic (locomo_eval.py / lme_eval.py)"
        Judge["LLM Grader (locomo_grader)"]
        Lex["Lexical Metrics (calculate_rouge_scores)"]
        Sem["Semantic Metrics (calculate_semantic_similarity)"]
    end

    GenAns["Generated Answer"] --> Judge
    GenAns --> Lex
    GenAns --> Sem
    GoldAns["Gold Standard Answer"] --> Judge
    GoldAns --> Lex
    GoldAns --> Sem
    
    Judge -- "CORRECT/WRONG" --> Result["Final Metrics Report"]
    Lex -- "ROUGE/BLEU" --> Result
    Sem -- "Cosine/BERTScore" --> Result
```
**Sources:** [evaluation/scripts/locomo/locomo_eval.py:74-133](), [evaluation/scripts/longmemeval/lme_eval.py:130-158]()

## Implementation Details

### Batch Ingestion and Search
The `MemosApiClient` implements batching for memory ingestion to optimize network overhead, defaulting to a large batch size (9999) for high-throughput evaluation [evaluation/scripts/utils/client.py:150-172]().

### Search Configuration
Evaluation search requests to MemOS include parameters for `top_k`, `mode` (fast/fine), and preference memory inclusion:
*   `mode`: Controlled via `SEARCH_MODE` environment variable [evaluation/scripts/utils/client.py:184]().
*   `include_preference`: Set to `True` to evaluate MemOS's ability to retrieve user preferences alongside text memories [evaluation/scripts/utils/client.py:185]().
*   `pref_top_k`: Defaults to 6 for preference retrieval [evaluation/scripts/utils/client.py:186]().

**Sources:** [evaluation/scripts/utils/client.py:174-197](), [evaluation/scripts/longmemeval/lme_search.py:44-55]()

---

# Page: Openwork Desktop Integration

# Openwork Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts](apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts)
- [apps/memos-local-openclaw/src/skill/evolver.ts](apps/memos-local-openclaw/src/skill/evolver.ts)
- [apps/memos-local-openclaw/tests/skill-auto-install.test.ts](apps/memos-local-openclaw/tests/skill-auto-install.test.ts)
- [apps/memos-local-plugin/package-lock.json](apps/memos-local-plugin/package-lock.json)
- [apps/memos-local-plugin/package.json](apps/memos-local-plugin/package.json)
- [apps/memos-local-plugin/viewer/src/stores/i18n.ts](apps/memos-local-plugin/viewer/src/stores/i18n.ts)
- [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx](apps/memos-local-plugin/viewer/src/views/SettingsView.tsx)
- [packages/memos-core/src/skill/evolver.ts](packages/memos-core/src/skill/evolver.ts)

</details>



This page documents the integration between **MemOS** and the **Openwork** open-source AI desktop agent ecosystem. The integration provides desktop agents with persistent, evolving memory through a specialized Electron-compatible architecture and high-performance production deployment strategies.

## High-Level Architecture

The integration bridges the "Natural Language Space" of user intent with the "Code Entity Space" of MemOS via a shared contract layer. This allows desktop agents to treat memory as a first-class operating system service.

### System Mapping: Intent to Implementation

The following diagram illustrates how high-level desktop agent requirements map to specific code entities within the MemOS integration layer.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["'Remember this task outcome'"]
        B["'What did I do last time?'"]
        C["'Follow this new procedure'"]
    end

    subgraph "Integration-Layer-Code-Entities"
        D["MemoryCore-Facade"]
        E["BaseMemoryAdapter"]
        F["RetrievalPipeline"]
    end

    subgraph "MemOS-Core-Code-Entities"
        G["L1-Trace"]
        H["L2-Policy"]
        I["Skill-Crystallization"]
        J["SkillEvolver"]
    end

    A -->|Dispatched-via| D
    B -->|Invokes| F
    C -->|Induces| H

    D -->|Implements| E
    E -->|Wraps| G
    F -->|Queries| G
    F -->|Queries| H
    H -->|Crystallizes-to| I
    I -->|Managed-by| J
```
**Sources:** [apps/memos-local-plugin/package.json:2-15](), [apps/memos-local-openclaw/src/skill/evolver.ts:17-36](), [packages/memos-core/src/skill/evolver.ts:17-36]()

## Key Components

The Openwork integration relies on several core packages and interfaces that facilitate communication between the Electron-based desktop environment and the MemOS backend.

| Component | Role | Primary Code Entities |
| :--- | :--- | :--- |
| **memos-local-plugin** | The core Reflect2Evolve algorithm implementation. | `MemoryCore`, `SkillEvolver` |
| **memos-core** | Shared memory logic and evolution engines. | `SkillEvolver`, `SkillGenerator` |
| **viewer** | A Preact-based UI for inspecting and configuring memory. | `SettingsView`, `i18n.ts` |
| **adapters** | Framework-specific bridges for OpenClaw and Hermes. | `SkillInstaller`, `RecallEngine` |

**Sources:** [apps/memos-local-plugin/package.json:2-15](), [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:115-184](), [apps/memos-local-openclaw/src/skill/evolver.ts:17-36]()

## Desktop Agent Lifecycle and Skill Evolution

The integration manages the lifecycle of agent interactions and the automatic "crystallization" of experiences into reusable skills. The `SkillEvolver` monitors task completion to determine if new skills should be generated or existing ones upgraded.

```mermaid
sequenceDiagram
    participant Agent as "Openwork Agent"
    participant Evolver as "SkillEvolver [evolver.ts]"
    participant Store as "SqliteStore [sqlite.ts]"
    participant LLM as "LLM Provider"

    Agent->>Evolver: onTaskCompleted(task)
    Evolver->>Store: getChunksByTask(taskId)
    Evolver->>Evolver: passesRuleFilter()
    Evolver->>LLM: findRelatedSkill(task)
    alt Related Skill Found
        Evolver->>LLM: handleExistingSkill (Upgrade)
    else New Skill Needed
        Evolver->>LLM: handleNewSkill (Generate)
    end
    Evolver->>Store: setTaskSkillMeta(status)
```
**Sources:** [apps/memos-local-openclaw/src/skill/evolver.ts:53-115](), [packages/memos-core/src/skill/evolver.ts:53-115](), [apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts:38-71]()

## Deployment and Production

For production environments, MemOS supports containerized deployment and fine-grained configuration via a dedicated Settings UI.

*   **Model Configuration**: Users can configure Embedding, LLM, and **Skill Evolver** slots independently via the `SettingsView`.
*   **Skill Installation**: The system supports automatic installation of recommended skills (e.g., those with 3+ scripts) when `autoInstall` is enabled.
*   **Internationalization**: The desktop viewer provides a multi-lingual interface (EN/ZH) for global accessibility.

For details, see [Production Deployment](#16.2).

**Sources:** [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:1-14](), [apps/memos-local-plugin/viewer/src/stores/i18n.ts:24-56](), [apps/memos-local-openclaw/tests/skill-auto-install.test.ts:102-170]()

---

## Child Pages

- [Openwork App and MemOS Integration](#16.1) — Detailed explanation of the Electron desktop agent integration, shared packages (`memos-core`, `adapter-base`), and the `BaseMemoryAdapter` interface.
- [Production Deployment](#16.2) — Technical guide for Helm/Kubernetes deployment, Docker Compose configuration, and production-grade database integration.

---

# Page: Openwork App and MemOS Integration

# Openwork App and MemOS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts](apps/memos-local-openclaw/src/skill/__tests__/evolver.test.ts)
- [apps/memos-local-openclaw/src/skill/evolver.ts](apps/memos-local-openclaw/src/skill/evolver.ts)
- [apps/memos-local-openclaw/tests/skill-auto-install.test.ts](apps/memos-local-openclaw/tests/skill-auto-install.test.ts)
- [apps/memos-local-plugin/package-lock.json](apps/memos-local-plugin/package-lock.json)
- [apps/memos-local-plugin/package.json](apps/memos-local-plugin/package.json)
- [apps/memos-local-plugin/viewer/src/stores/i18n.ts](apps/memos-local-plugin/viewer/src/stores/i18n.ts)
- [apps/memos-local-plugin/viewer/src/views/SettingsView.tsx](apps/memos-local-plugin/viewer/src/views/SettingsView.tsx)
- [packages/memos-core/src/skill/evolver.ts](packages/memos-core/src/skill/evolver.ts)

</details>



This page documents the integration between the **Openwork Electron desktop agent** and the **MemOS** persistent memory system. The integration is primarily facilitated through the `memos-local-plugin`, which implements the **Reflect2Evolve** algorithm to provide layered memory (L1/L2/L3) and skill crystallization for AI agents.

## 1. Overview and Architecture

The Openwork desktop application integrates MemOS as a local-first memory provider. The integration is built on a modular architecture where the core memory logic is decoupled from the agent-specific communication layer.

### Integration Layers
1.  **MemoryCore**: The central engine implementing the Reflect2Evolve algorithm (L1 traces, L2 policies, L3 world models) [[apps/memos-local-plugin/package.json:2-4]]().
2.  **OpenClaw Adapter**: A TypeScript-based adapter that bridges the OpenClaw SDK (used by Openwork) to the `MemoryCore` [[apps/memos-local-plugin/package.json:8-15]]().
3.  **Skill Evolver**: A component that manages the transformation of task experiences into reusable skills, supporting auto-evaluation and auto-installation [[apps/memos-local-plugin/src/skill/evolver.ts:17-36]]().
4.  **Viewer Server**: An integrated HTTP server providing a Vite-based UI for inspecting memory state, managing settings, and monitoring system health [[apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:1-14]]().

### Data Flow Diagram: Natural Language to Code Entities
The following diagram maps high-level system interactions to specific code entities and files.

**Diagram: System Interaction Mapping**
```mermaid
graph TD
    subgraph "Openwork / OpenClaw (Host)"
        "Agent_Hooks"["Plugin Hooks (onTaskCompleted)"]
    end

    subgraph "memos-local-plugin (Adapter Layer)"
        "SE_Entry"["src/skill/evolver.ts::SkillEvolver"]
        "SE_Callback"["src/skill/evolver.ts::SkillEvolvedCallback"]
    end

    subgraph "MemoryCore (Algorithm Layer)"
        "SE_Eval"["src/skill/evaluator.ts::SkillEvaluator"]
        "SE_Gen"["src/skill/generator.ts::SkillGenerator"]
        "SE_Inst"["src/skill/installer.ts::SkillInstaller"]
    end

    "Agent_Hooks" -- "Triggers" --> "SE_Entry"
    "SE_Entry" -- "Evaluates via" --> "SE_Eval"
    "SE_Entry" -- "Generates via" --> "SE_Gen"
    "SE_Entry" -- "Installs via" --> "SE_Inst"
    "SE_Entry" -- "Notifies" --> "SE_Callback"
```
Sources: [[apps/memos-local-plugin/src/skill/evolver.ts:15-36]](), [[apps/memos-local-plugin/src/skill/evolver.ts:53-65]]()

## 2. Skill Evolution and Persistent Memory

The integration utilizes a `SkillEvolver` to manage the lifecycle of agent skills derived from memory traces.

### 2.1 Skill Lifecycle Management
The `SkillEvolver` processes completed tasks to determine if they should contribute to a new or existing skill [[apps/memos-local-plugin/src/skill/evolver.ts:89-115]]().

*   **Rule Filtering**: Tasks are first passed through a `SkillEvaluator` to see if they meet the criteria for skill evolution [[apps/memos-local-plugin/src/skill/evolver.ts:92-97]]().
*   **Similarity Search**: The system uses both FTS (Full-Text Search) and vector similarity to find related existing skills [[apps/memos-local-plugin/src/skill/evolver.ts:128-174]]().
*   **Auto-Installation**: Skills identified as "install_recommended" (e.g., containing multiple scripts) can be automatically installed into the agent's workspace if `autoInstall` is enabled in the config [[apps/memos-local-plugin/tests/skill-auto-install.test.ts:102-170]]().

### 2.2 Shared Package Architecture
The plugin leverages shared logic across the `memos-core` and `memos-local-plugin` packages to ensure consistency in memory processing [[packages/memos-core/src/skill/evolver.ts:17-36]]().

| Component | Role | Source |
| :--- | :--- | :--- |
| `SkillEvaluator` | Filters tasks based on quality and complexity rules | [[apps/memos-local-plugin/src/skill/evolver.ts:32]]() |
| `SkillGenerator` | Creates new skill definitions from task chunks | [[apps/memos-local-plugin/src/skill/evolver.ts:33]]() |
| `SkillInstaller` | Deploys skill assets to the agent's runtime directory | [[apps/memos-local-plugin/src/skill/evolver.ts:35]]() |
| `SqliteStore` | Provides persistent storage for tasks, chunks, and skills | [[apps/memos-local-plugin/src/skill/evolver.ts:27]]() |

Sources: [[apps/memos-local-plugin/src/skill/evolver.ts:17-36]](), [[packages/memos-core/src/skill/evolver.ts:17-36]]()

## 3. Configuration and User Interface

The integration provides a comprehensive settings interface and a multi-lingual viewer for managing the MemOS state.

### 3.1 Viewer and Settings
The `SettingsView` allows users to configure AI models, team sharing (Hub), and general system preferences [[apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:1-14]]().

**Diagram: Configuration Flow**
```mermaid
graph LR
    subgraph "UI (SettingsView.tsx)"
        "UI_Form"["Config Form"]
        "UI_Save"["saveSettingsAndRestart()"]
    end

    subgraph "API (Server)"
        "API_Patch"["PATCH /api/v1/config"]
        "API_Restart"["POST /api/v1/admin/restart"]
    end

    subgraph "Storage"
        "Config_File"["config.json / SQLite"]
    end

    "UI_Form" -- "User Input" --> "UI_Save"
    "UI_Save" -- "Updates" --> "API_Patch"
    "API_Patch" -- "Persists" --> "Config_File"
    "API_Patch" -- "Triggers" --> "API_Restart"
```
Sources: [[apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:11-14]](), [[apps/memos-local-plugin/viewer/src/views/SettingsView.tsx:141-164]]()

### 3.2 Internationalization (i18n)
The system uses a flat-keyed translation store powered by `@preact/signals` for reactive UI updates [[apps/memos-local-plugin/viewer/src/stores/i18n.ts:1-17]]().
*   **Supported Languages**: English (`en`) and Chinese (`zh`) [[apps/memos-local-plugin/viewer/src/stores/i18n.ts:24-56]]().
*   **Key Categories**: Navigation, Header, Common Actions, Settings, and Auth [[apps/memos-local-plugin/viewer/src/stores/i18n.ts:25-174]]().

## 4. Implementation Details

### 4.1 Skill Similarity Search
The `findRelatedSkill` function combines multiple search strategies to find existing skills that match a new task [[apps/memos-local-plugin/src/skill/evolver.ts:128-137]]().
1.  **FTS Search**: Searches skill names and descriptions [[apps/memos-local-plugin/src/skill/evolver.ts:140-149]]().
2.  **Vector Search**: Calculates cosine similarity between the task summary and skill embeddings [[apps/memos-local-plugin/src/skill/evolver.ts:152-173]]().
3.  **Combined Scoring**: Uses a weighted average (70% Vector, 30% FTS) to rank candidates [[apps/memos-local-plugin/src/skill/evolver.ts:177-179]]().

### 4.2 Auto-Install Logic
The system automatically installs skills when specific thresholds are met and configuration allows [[apps/memos-local-plugin/src/skill/__tests__/evolver.test.ts:73-103]]().
*   **Thresholds**: Skills with 3 or more scripts or large file sizes trigger "install_recommended" [[apps/memos-local-plugin/src/skill/__tests__/evolver.test.ts:45-46]]().
*   **Config Overrides**: The `autoInstall` flag in `skillEvolution` configuration can disable this behavior even for recommended skills [[apps/memos-local-plugin/src/skill/__tests__/evolver.test.ts:38-71]]().

Sources: [[apps/memos-local-plugin/src/skill/evolver.ts:128-181]](), [[apps/memos-local-plugin/tests/skill-auto-install.test.ts:32-100]]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.env.example](docker/.env.example)
- [docker/.env.example-full](docker/.env.example-full)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/requirements-full.txt](docker/requirements-full.txt)
- [docker/requirements.txt](docker/requirements.txt)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page provides technical documentation for deploying MemOS in production environments. It covers containerization with Docker, orchestration using Docker Compose and Kubernetes (Helm), and the configuration of critical external dependencies such as Graph Databases (Neo4j/PolarDB) and Vector Stores (Qdrant).

## Deployment Architecture Overview

MemOS is designed as a microservice-oriented system that requires several stateful backends to function. The core application logic is served via a FastAPI server, while heavy lifting for memory processing is handled by the `GeneralScheduler`.

### System Data Flow
The following diagram illustrates the interaction between the MemOS API, the storage backends, and the asynchronous task queue in a production environment.

**MemOS Production Data Flow**
```mermaid
graph TD
    subgraph "Client Layer"
        "UserAgent"["User Agent / SDK"]
    end

    subgraph "Application Layer"
        "FastAPI"["server_api.py (FastAPI)"]
        "Scheduler"["GeneralScheduler (Async Tasks)"]
    end

    subgraph "Storage Layer"
        "Neo4j"["Neo4j / PolarDB (Graph)"]
        "Qdrant"["Qdrant (Vector)"]
        "Redis"["Redis (Streams/Cache)"]
    end

    subgraph "AI Services"
        "LLM"["LLM Provider (OpenAI/vLLM)"]
        "Embedder"["Embedding API"]
    end

    "UserAgent" -- "REST/WebSocket" --> "FastAPI"
    "FastAPI" -- "Push Task" --> "Redis"
    "Redis" -- "Poll" --> "Scheduler"
    "Scheduler" -- "Cypher/SQL" --> "Neo4j"
    "Scheduler" -- "gRPC/REST" --> "Qdrant"
    "Scheduler" -- "Inference" --> "LLM"
    "Scheduler" -- "Vectors" --> "Embedder"
    "FastAPI" -- "Query" --> "Neo4j"
```
**Sources:** `docker/docker-compose.yml` [4-26](), `docker/Dockerfile` [35-35]()

---

## Docker Configuration

The production environment utilizes a multi-stage build process defined in the `Dockerfile`. It includes necessary build tools for C-extensions required by `psycopg2` and `neo4j` drivers.

### Container Specifications
- **Base Image**: `python:3.11-slim` [docker/Dockerfile:2-2]()
- **Working Directory**: `/app` [docker/Dockerfile:15-15]()
- **Entrypoint**: `uvicorn memos.api.server_api:app` [docker/Dockerfile:35-35]()
- **Dependencies**: The production build uses `requirements.txt` [docker/Dockerfile:21-22](). A comprehensive dependency list including `psycopg2-binary` and `neo4j` is maintained in `requirements-full.txt` [docker/requirements-full.txt:74-74](), [docker/requirements-full.txt:182-182]().

### Key Environment Variables for Production
The system behavior is controlled via environment variables loaded in `src/memos/api/config.py` [26-26]().

| Variable | Description | Default/Example |
| :--- | :--- | :--- |
| `NEO4J_BACKEND` | Choice of graph database implementation (neo4j, neo4j-community, polardb, postgres) | `neo4j-community` |
| `MOS_EMBEDDER_BACKEND` | Embedding generation service type (ollama, universal_api) | `universal_api` |
| `DEFAULT_USE_REDIS_QUEUE` | Enables Redis-backed task scheduling | `false` |
| `EMBEDDING_DIMENSION` | Dimension of the vector embedding | `1024` |

**Sources:** `docker/Dockerfile` [1-35](), `docker/.env.example` [23-44](), `src/memos/api/config.py` [80-93](), `docker/requirements-full.txt` [1-189]()

---

## Storage Backend Integration

MemOS supports multiple graph and vector database backends through a factory pattern implemented in `GraphStoreFactory` [src/memos/graph_dbs/factory.py:11-27]().

### Neo4j Implementation
The `Neo4jGraphDB` class manages connections using the official Bolt driver [src/memos/graph_dbs/neo4j.py:131-131]().

- **Multi-Tenancy**: Controlled by `use_multi_db`. If `True`, the system can use Neo4j's multi-database feature for physical isolation [src/memos/graph_dbs/neo4j.py:114-117]().
- **Vector Integration**:
    - `Neo4jGraphDB` (Enterprise): Uses native Neo4j vector indexes [src/memos/graph_dbs/neo4j.py:142-154]().
    - `Neo4jCommunityGraphDB`: Bridges Neo4j with an external vector database (e.g., Qdrant) via `VecDBFactory` [src/memos/graph_dbs/neo4j_community.py:37-37](). It synchronizes embeddings to the vector store during `add_node` operations [src/memos/graph_dbs/neo4j_community.py:85-94]().

### PolarDB Implementation
For high-concurrency cloud environments, `PolarDBGraphDB` utilizes the Apache AGE extension [src/memos/graph_dbs/polardb.py:126-126](). 
- **Connection Pooling**: It uses `psycopg2.pool.ThreadedConnectionPool` to manage high volumes of concurrent requests [src/memos/graph_dbs/polardb.py:193-193]().
- **Performance Optimization**: Supports `warm_up_on_startup_by_full` to reduce first-query planning latency [src/memos/graph_dbs/polardb.py:167-173]().

**Storage Entity Mapping**
```mermaid
classDiagram
    class BaseGraphDB {
        <<interface>>
        +add_node(id, memory, metadata)
        +search_by_embedding(vector, top_k)
    }
    class Neo4jGraphDB {
        +driver: GraphDatabase.driver
        +create_index()
    }
    class PolarDBGraphDB {
        +connection_pool: ThreadedConnectionPool
        +execute_cypher(query)
    }
    class Neo4jCommunityGraphDB {
        +vec_db: BaseVecDB
        +add_node(id, memory, metadata)
    }

    BaseGraphDB <|-- Neo4jGraphDB
    BaseGraphDB <|-- PolarDBGraphDB
    Neo4jGraphDB <|-- Neo4jCommunityGraphDB
```
**Sources:** `src/memos/graph_dbs/base.py` [11-12](), `src/memos/graph_dbs/neo4j.py` [99-131](), `src/memos/graph_dbs/polardb.py` [125-153](), `src/memos/graph_dbs/neo4j_community.py` [22-39](), `src/memos/graph_dbs/factory.py` [14-19]()

---

## Production Deployment with Docker Compose

The `docker-compose.yml` provides a blueprint for a production-ready stack including the API, Neo4j, and Qdrant.

```yaml
services:
  memos:
    container_name: memos-api-docker
    build:
      context: ..
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - QDRANT_HOST=qdrant-docker
      - NEO4J_URI=bolt://neo4j-docker:7687
  neo4j:
    image: neo4j:5.26.6
    environment:
      NEO4J_AUTH: "neo4j/12345678"
  qdrant:
    image: qdrant/qdrant:v1.15.3
```
**Sources:** `docker/docker-compose.yml` [4-62]()

---

## Dynamic Configuration Management

MemOS includes a `NacosConfigManager` for production environments requiring dynamic updates without service restarts [src/memos/api/config.py:96-96]().

### Nacos Integration
The system can watch a Nacos server for configuration changes [src/memos/api/config.py:173-176](). When a change is detected, the `_update_env_from_dict` function updates `os.environ` in real-time [src/memos/api/config.py:31-49]().

- **Auth**: Supports HMAC-SHA1 signatures for Alibaba Cloud Spas authentication [src/memos/api/config.py:108-111]().
- **Type Inference**: The `_parse_value` method automatically parses Nacos property strings into Python `bool`, `int`, or `float` types [src/memos/api/config.py:114-143]().

**Configuration Watch Flow**
```mermaid
sequenceDiagram
    participant N as Nacos Server
    participant CM as NacosConfigManager
    participant ENV as os.environ
    participant APP as MemOS Core

    CM->>CM: start_watch_if_enabled()
    loop Every NACOS_WATCH_INTERVAL
        CM->>N: GET /nacos/v1/cs/configs
        N-->>CM: Config Content (Properties)
        CM->>CM: parse_properties()
        CM->>ENV: _update_env_from_dict()
        ENV-->>APP: Updated Configs via os.getenv()
    end
```
**Sources:** `src/memos/api/config.py` [31-60](), [96-111](), [179-195]()

---

## Ingress and Networking

In a production environment:
1. **API Port**: The FastAPI server exposes port `8000` [docker/Dockerfile:32-32]().
2. **Neo4j Ports**: 
    - `7474`: HTTP (Management/Browser) [docker/docker-compose.yml:32-32]().
    - `7687`: Bolt (Application traffic) [docker/docker-compose.yml:33-33]().
3. **Qdrant Ports**:
    - `6333`: REST API [docker/docker-compose.yml:53-53]().
    - `6334`: gRPC (High-performance search) [docker/docker-compose.yml:54-54]().

**Sources:** `docker/Dockerfile` [32-32](), `docker/docker-compose.yml` [32-54]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [apps/memos-local-plugin/agent-contract/dto.ts](apps/memos-local-plugin/agent-contract/dto.ts)
- [apps/memos-local-plugin/agent-contract/memory-core.ts](apps/memos-local-plugin/agent-contract/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/memory-core.ts](apps/memos-local-plugin/core/pipeline/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/orchestrator.ts](apps/memos-local-plugin/core/pipeline/orchestrator.ts)
- [apps/memos-local-plugin/core/pipeline/types.ts](apps/memos-local-plugin/core/pipeline/types.ts)
- [apps/memos-local-plugin/core/retrieval/retrieve.ts](apps/memos-local-plugin/core/retrieval/retrieve.ts)
- [apps/memos-local-plugin/tests/unit/bridge/methods.test.ts](apps/memos-local-plugin/tests/unit/bridge/methods.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts](apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts](apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [examples/mem_scheduler/api_w_scheduler.py](examples/mem_scheduler/api_w_scheduler.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/mem_cube/utils.py](src/memos/mem_cube/utils.py)
- [src/memos/mem_os/core.py](src/memos/mem_os/core.py)
- [src/memos/mem_os/main.py](src/memos/mem_os/main.py)
- [src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py](src/memos/mem_scheduler/analyzer/mos_for_test_scheduler.py)
- [src/memos/mem_scheduler/base_scheduler.py](src/memos/mem_scheduler/base_scheduler.py)
- [src/memos/mem_scheduler/general_scheduler.py](src/memos/mem_scheduler/general_scheduler.py)
- [src/memos/mem_scheduler/schemas/general_schemas.py](src/memos/mem_scheduler/schemas/general_schemas.py)
- [src/memos/mem_scheduler/schemas/message_schemas.py](src/memos/mem_scheduler/schemas/message_schemas.py)
- [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py](src/memos/mem_scheduler/task_schedule_modules/dispatcher.py)
- [src/memos/mem_scheduler/task_schedule_modules/local_queue.py](src/memos/mem_scheduler/task_schedule_modules/local_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py](src/memos/mem_scheduler/task_schedule_modules/redis_queue.py)
- [src/memos/mem_scheduler/task_schedule_modules/task_queue.py](src/memos/mem_scheduler/task_schedule_modules/task_queue.py)
- [src/memos/mem_scheduler/utils/monitor_event_utils.py](src/memos/mem_scheduler/utils/monitor_event_utils.py)
- [src/memos/mem_user/mysql_persistent_user_manager.py](src/memos/mem_user/mysql_persistent_user_manager.py)
- [src/memos/mem_user/mysql_user_manager.py](src/memos/mem_user/mysql_user_manager.py)
- [src/memos/mem_user/user_manager.py](src/memos/mem_user/user_manager.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)
- [tests/mem_os/test_memos_core.py](tests/mem_os/test_memos_core.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the MemOS codebase. It serves as a reference for onboarding engineers to understand the mapping between abstract concepts and their concrete implementation in the code.

## Core Architectural Terms

### Memory Operating System (MOS)
The high-level orchestration layer that treats memory management as an operating system concern. It manages resources, scheduling, and multi-tenancy.
*   **MOS**: The entry point for the system, coordinating the interaction between `MOSCore` and `MOSProduct`. [src/memos/mem_os/main.py:7-7]().
*   **MOSCore**: The kernel-like layer managing `MemCube` instances, user validation, and the `GeneralScheduler`. [src/memos/mem_os/core.py:38-43]().
*   **MOSConfig**: The configuration object that defines system-wide parameters like LLM backends and storage types. [src/memos/configs/mem_os.py:1-20]().

### Memory Cube (MemCube)
A logical container or "disk partition" for memories. A cube encapsulates specific storage backends (Graph, Vector) and retrieval logic.
*   **GeneralMemCube**: The standard implementation that composes multiple memory types into a single searchable unit, managing its own `MemoryManager` and `Searcher`. [src/memos/mem_cube/general.py:1-50]().
*   **GeneralMemCubeConfig**: Configuration for a specific memory cube, including storage and LLM settings. [src/memos/configs/mem_cube.py:3-3]().

### Memory Types
MemOS classifies data into functional categories to optimize retrieval:
*   **Working Memory**: Ephemeral context used during an active session, typically limited in size. [src/memos/memories/textual/tree.py:83-83]().
*   **Long-Term Memory**: Persisted data stored in graph or vector databases, managed via a reorganization process. [src/memos/memories/textual/tree.py:84-84]().
*   **User Memory**: Specialized memory for storing user-specific preferences and profile information. [src/memos/memories/textual/tree.py:85-85]().
*   **Tool Memory**: Traces and results from external tool executions. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:115-115]().

## System Components Mapping

The following diagram bridges the gap between natural language system concepts and the specific Python/TypeScript classes and files that implement them.

**Diagram: Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Request"]
        TaskSched["Task Scheduling"]
        Store["Data Storage"]
        Logic["Business Logic"]
        LocalPlug["Local Extension"]
    end

    subgraph "Code Entity Space"
        UserReq --> Router["server_router.py"]
        Router --> Handler["ChatHandler / AddHandler"]
        
        TaskSched --> Scheduler["GeneralScheduler"]
        Scheduler --> Dispatcher["SchedulerDispatcher"]
        Dispatcher --> RedisQ["SchedulerRedisQueue"]
        
        Logic --> MOS["MOS"]
        Logic --> MOSCore["MOSCore"]
        Logic --> Cube["GeneralMemCube"]
        
        Store --> PolarDB["PolarDBGraphDB"]
        Store --> Neo4j["Neo4jGraphDB"]
        Store --> SQLite["SqliteStore"]

        LocalPlug --> Core["MemoryCore"]
        Core --> Orch["Orchestrator"]
    end
```
**Sources:** [src/memos/mem_os/main.py:7-7](), [src/memos/mem_os/core.py:38-43](), [src/memos/mem_scheduler/general_scheduler.py:16-48](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:8-24]().

## Memory Scheduling Jargon

### Scheduler Dispatcher
A thread-pool based component that routes internal messages (tasks) to specific handlers based on labels.
*   **Implementation**: `SchedulerDispatcher` uses a `ContextThreadPoolExecutor` to process batches of messages. [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:38-58]().
*   **Parallel Dispatch**: A mode where tasks are executed across multiple threads simultaneously to improve throughput. [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:81-90]().

### Redis Stream Queue
A persistent, distributed task queue used by the scheduler for asynchronous processing, providing better scalability than local queues.
*   **Stream Key Prefix**: The base name for Redis streams, often derived from environment variables via `get_stream_key_prefix()`. [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:68-71]().
*   **XAUTOCLAIM**: A Redis command used by the queue to recover tasks from failed consumers (supported in Redis 6.2+). [src/memos/mem_scheduler/task_schedule_modules/redis_queue.py:167-178]().

### Task Status Tracker
A component that monitors the lifecycle of a background task, providing visibility into whether a memory ingestion or search is `PENDING`, `STARTED`, or `COMPLETED`. [src/memos/mem_scheduler/utils/status_tracker.py:45-45]().

## Retrieval and Reasoning

### Searcher
The component responsible for executing the multi-path retrieval process.
*   **Implementation**: `Searcher` coordinates `TaskGoalParser`, `GraphMemoryRetriever`, and `MemoryReasoner`. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:46-69]().
*   **Fast vs Fine Mode**: `fast` mode sacrifices precision for speed, while `fine` mode uses LLM-heavy reasoning for higher precision. [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:110-110]().

### Tree Text Memory
A memory structure where information is organized hierarchically (e.g., facts, concepts, topics) within a graph database. [src/memos/memories/textual/tree.py:39-43]().

**Diagram: Memory Search Pipeline**
```mermaid
graph LR
    subgraph "Query Analysis"
        Parser["TaskGoalParser"]
    end

    subgraph "Recall Path"
        Graph["GraphMemoryRetriever"]
        BM25["EnhancedBM25"]
        Internet["InternetRetriever"]
    end

    subgraph "Post-Processing"
        Rerank["BaseReranker"]
        Reason["MemoryReasoner"]
    end

    Parser --> Graph
    Parser --> BM25
    Parser --> Internet
    Graph --> Rerank
    BM25 --> Rerank
    Internet --> Rerank
    Rerank --> Reason
    Reason --> Final["Final Results"]
```
**Sources:** [src/memos/memories/textual/tree_text_memory/retrieve/searcher.py:191-209](), [src/memos/memories/textual/tree.py:178-180]().

## Local Plugin Architecture (Reflect2Evolve)

### MemoryCore
The primary façade for the `memos-local-plugin`, managing the transition between JSON DTOs and internal storage rows.
*   **Bootstrap**: The `bootstrapMemoryCore` function initializes SQLite, runs migrations, and wires the internal pipeline. [apps/memos-local-plugin/core/pipeline/memory-core.ts:202-205]().

### Three-Tier Memory (L1/L2/L3)
A hierarchical model for agent learning:
*   **L1 (Trace)**: Step-level grounded records of agent actions. [apps/memos-local-plugin/core/types.ts:73-73]().
*   **L2 (Policy)**: Induced strategies or guidelines derived from traces. [apps/memos-local-plugin/core/types.ts:69-69]().
*   **L3 (World Model)**: Highly compressed cognitive structures representing general knowledge. [apps/memos-local-plugin/core/types.ts:75-75]().

## Technical Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Apache AGE** | A PostgreSQL extension providing graph database functionality used by PolarDB. | [src/memos/graph_dbs/polardb.py:126-126]() |
| **BGE Reranker** | A cross-encoder model used to re-score search results for higher precision. | [src/memos/mem_scheduler/base_scheduler.py:62-62]() |
| **Context Context** | A mechanism to propagate `trace_id` and `user_name` across asynchronous thread boundaries. | [src/memos/context/context.py:10-15]() |
| **Nacos** | A dynamic service discovery and configuration platform used for MemOS settings. | [src/memos/api/config.py:96-100]() |
| **PolarDB** | A cloud-native database used as a high-performance graph/vector backend with Apache AGE. | [src/memos/graph_dbs/polardb.py:125-126]() |
| **Trace ID** | A unique UUID generated per request to track logs across async boundaries. | [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:142-146]() |
| **Tree Mode** | Defines the structure of the memory graph (e.g., `simple`, `advanced`). | [src/memos/memories/textual/tree.py:45-46]() |
| **Skill Crystallization** | The process of packaging L1/L2 memories into reusable "Skills" for an agent. | [apps/memos-local-plugin/core/types.ts:70-70]() |

**Sources:** [src/memos/mem_scheduler/task_schedule_modules/dispatcher.py:138-146](), [src/memos/api/config.py:96-100](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:8-24](), [src/memos/graph_dbs/polardb.py:125-126]().