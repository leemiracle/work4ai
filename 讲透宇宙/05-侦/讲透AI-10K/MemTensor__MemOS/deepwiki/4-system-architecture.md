<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 4 System Architecture · fetched 2026-11-19 -->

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

