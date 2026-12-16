<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 10 Dream System · fetched 2026-11-18 -->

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

