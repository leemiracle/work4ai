<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 11 Examples and Usage Patterns · fetched 2026-11-18 -->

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

