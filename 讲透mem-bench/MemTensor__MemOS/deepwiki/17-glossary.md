<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 17 Glossary · fetched 2026-11-18 -->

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