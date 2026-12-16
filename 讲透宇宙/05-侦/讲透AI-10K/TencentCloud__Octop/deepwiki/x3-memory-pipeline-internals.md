<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · extra page Memory Pipeline Internals · fetched 2026-11-19 -->

# Memory Pipeline Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/memoryDashboard.ts](dashboard/src/api/modules/memoryDashboard.ts)
- [dashboard/src/pages/Agent/Memory/AtomsList.test.tsx](dashboard/src/pages/Agent/Memory/AtomsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/AtomsList.tsx](dashboard/src/pages/Agent/Memory/AtomsList.tsx)
- [dashboard/src/pages/Agent/Memory/JournalList.test.tsx](dashboard/src/pages/Agent/Memory/JournalList.test.tsx)
- [dashboard/src/pages/Agent/Memory/JournalList.tsx](dashboard/src/pages/Agent/Memory/JournalList.tsx)
- [dashboard/src/pages/Agent/Memory/MemoryTree.tsx](dashboard/src/pages/Agent/Memory/MemoryTree.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.tsx)
- [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx](dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx)
- [src/octop/api/routers/memory.py](src/octop/api/routers/memory.py)
- [tests/integration/test_memory_api.py](tests/integration/test_memory_api.py)

</details>



The Memory Pipeline in Octop is a multi-stage distillation process that transforms transient conversation logs into structured, long-term semantic knowledge. This system enables agents to maintain continuity across sessions by identifying user preferences, tasks, facts, and emotional episodes.

## Pipeline Overview

The pipeline operates as a directed flow from unstructured "Raw Events" to validated "Atoms" linked to "Entities".

```mermaid
graph TD
    subgraph "Capture Layer"
        A["RawEvent (User/Assistant Message)"]
    end

    subgraph "Distillation Layer (aux_model)"
        B["Candidate Generation"]
        C["Episode Creation (Emotional Diary)"]
    end

    subgraph "Review Layer"
        D{"Human-in-the-Loop / Auto-Promote"}
        E["Promoted (Atom)"]
        F["Rejected"]
    end

    subgraph "Knowledge Layer"
        G["Entity (Subject/Object)"]
        H["Atom (Fact/Preference/Task)"]
        I["Journal (Audit Log)"]
    end

    A --> B
    A --> C
    B --> D
    D --> E
    D --> F
    E --> H
    H --> G
    E -.-> I
    F -.-> I
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-61`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:154-177`

---

## 1. RawEvent Capture
The pipeline begins by capturing `RawEvent` objects. These represent the ground truth of the conversation, including user messages and assistant responses [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx:38-47]().

Key attributes include:
- `session_id` and `thread_id` for context grouping.
- `event_type` (e.g., `user_message`, `assistant_message`, `tool_call`, `tool_result`) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:52-62]().
- `content` (the actual text) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:171-172]().
- `timestamp` (ISO string) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:44]().

The `RawEventsList` component in the dashboard provides a paginated view of these events, allowing filtering by `event_type` and content search [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:88-89]().

**Sources:**
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:1-9`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:38-47`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:52-62`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:88-89`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:171-172`

---

## 2. Candidate Generation & `aux_model`
Distillation is triggered based on agent configuration. The `AgentManager` handles mapping the `memory.aux_model` setting to the underlying Harness extraction tiers.

### Trigger Modes
The system supports three primary trigger modes for extraction:
1.  **Idle:** Triggers after `extract_idle_seconds` of inactivity.
2.  **Interval:** Triggers periodically based on `extract_interval_seconds`.
3.  **Session End:** Triggers when a conversation session is explicitly closed.

### Candidate Schema
The `aux_model` analyzes raw events to produce `Candidate` objects. A candidate represents a "proposed" memory that has not yet been integrated into the long-term store.
- **Assertion:** The distilled fact (e.g., "User prefers Americano").
- **Verbatim Quote:** The specific text from the `RawEvent` that justifies the assertion.
- **Confidence/Importance:** Scoring used to prioritize review.

**Sources:**
- `src/octop/api/routers/memory.py:57-66`

---

## 3. Promotion, Rejection, and Deprecation
The workflow for moving data from the Candidate stage to the Knowledge stage is tracked in the `Journal`.

| Action | Result | Code Context |
| :--- | :--- | :--- |
| **Promote** | Candidate becomes an `AtomCard` linked to an `Entity`. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-42]() |
| **Reject** | Candidate is discarded; noted in Journal to prevent re-extraction. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:43-51]() |
| **Deprecate** | An existing `Atom` is marked as stale or incorrect. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:43-51]() |

### Code Entity Association
The following diagram bridges the logical workflow to the internal data structures used in the `harness_memory` integration.

```mermaid
classDiagram
    class RawEvent {
        +String id
        +String content
        +DateTime timestamp
        +String event_type
    }
    class Candidate {
        +String assertion
        +String verbatim_quote
        +String status
        +String recommended_action
    }
    class AtomCard {
        +String entity_id
        +String assertion
        +List search_terms
    }
    class JournalEntry {
        +String action
        +String target_atom_id
        +String actor
        +String target_summary
        +String note
    }

    RawEvent ..> Candidate : "Extracted by aux_model"
    Candidate --> AtomCard : "Promote action"
    AtomCard ..> JournalEntry : "Audit log"
    Candidate ..> JournalEntry : "Audit log"
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-61`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:154-177`

---

## 4. Episode Creation
Unlike `Atoms` (which are atomic facts), `Episodes` represent emotional diary entries or narrative summaries of interactions.
- They include `emotion` (e.g., "happy"), `intensity` (1-5), and `topics`.
- **Purpose:** Episodes are not used for standard RAG (Retrieval-Augmented Generation) during chat but feed into **Proactive Care** and periodic summaries.

---

## 5. Journal Audit Log
The `Journal` provides a "story-style" timeline of the pipeline's internal operations. It aggregates high-frequency pipeline actions (capture, extract, page_regen) into groups to reduce noise while keeping significant manual actions (promote, reject) as standalone entries [dashboard/src/pages/Agent/Memory/JournalList.tsx:1-7]().

The `JournalList` component in the dashboard displays these entries, showing the action, actor, and a summary of the target, with specific handling for `extract_run` actions to summarize the extraction statistics [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-116]().

### Grouping Logic
Internal pipeline actions are grouped if they occur within a 60-second window (`GROUP_GAP_MS`).

```mermaid
stateDiagram-v2
    [*] --> PipelineAction: capture / extract
    PipelineAction --> AggregatedGroup: Time < 60s
    PipelineAction --> NewGroup: Time > 60s
    [*] --> ManualAction: promote / reject / deprecate
    ManualAction --> StandaloneEntry: Always
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.tsx:1-7`
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-116`

---

## 6. Implementation Details

### Memory Client and Caching
The backend manages `harness_memory.core.Memory` instances for each agent. This is a thread-safe LRU cache that stores instances keyed by `agent_id`.

- **`_MemoryCache.get_or_open`**: This method retrieves an existing `Memory` instance from the cache or creates a new one if not found or if the fingerprint has changed.
- **`memory_namespace`**: Each agent's memory is isolated using a unique namespace.
- **`memory_db_path`**: For SQLite backends, the default memory database file is `memory.sqlite` within the agent's workspace directory.
- **`call_memory_rpc`**: This function acts as a bridge, forwarding RPC calls to the `harness_memory` backend and handling potential errors.

### Frontend Display with `MemoryLayerView`
The dashboard components for displaying memory-related lists (like `RawEventsList`, `JournalList`, etc.) leverage a shared `MemoryLayerView` component [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7](). This component provides:
- **Pagination**: Handles current page, page size, and total counts [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:20-26]().
- **Toolbar**: A slot for filters and controls, such as the event type filter in `RawEventsList` [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:15]().
- **Loading and Empty States**: Displays skeletons during loading or an empty message/component when no items are present [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-100]().
- **Detail Drawer**: A common pattern for showing detailed information about a selected item [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:37-45]().

```mermaid
flowchart TD
    subgraph "Frontend (Dashboard)"
        RawEventsList[RawEventsList.tsx] --> MemoryLayerView[MemoryLayerView.tsx]
        JournalList[JournalList.tsx] --> MemoryLayerView
        MemoryLayerView -- "props: items, total, page, renderItem, renderDrawer" --> UI[Ant Design Components]
    end

    subgraph "Backend (Octop API)"
        API_Router[memory.py] -- "POST /agents/{agent_id}/memory/*" --> call_memory_rpc[call_memory_rpc]
        call_memory_rpc -- "JSON-RPC bridge" --> MemoryClient[_MemoryCache]
        MemoryClient --> HarnessMemory[harness_memory.core.Memory]
        HarnessMemory --> DB[SQLite/PostgreSQL]
    end

    RawEventsList -- "memoryDashboardApi.listRawEvents" --> API_Router
    JournalList -- "memoryDashboardApi.listJournal" --> API_Router
```

**Sources:**
- `src/octop/api/routers/memory.py:1-33`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:15`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:20-26`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:37-45`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-100`

---

