<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 5 Memory System · fetched 2026-11-16 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Tests/Plugin/PluginRelayReconnectRedeliveryTests.swift](Packages/OsaurusCore/Tests/Plugin/PluginRelayReconnectRedeliveryTests.swift)
- [Packages/OsaurusCore/Tests/Utils/StorageLocationStandardsTests.swift](Packages/OsaurusCore/Tests/Utils/StorageLocationStandardsTests.swift)
- [Packages/OsaurusCore/Utils/StorageLocationStandards.swift](Packages/OsaurusCore/Utils/StorageLocationStandards.swift)
- [docs/MEMORY.md](docs/MEMORY.md)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/STORAGE.md](docs/STORAGE.md)
- [docs/plugins/ABI_VERSIONS.md](docs/plugins/ABI_VERSIONS.md)
- [docs/plugins/EXAMPLE_TELEGRAM.md](docs/plugins/EXAMPLE_TELEGRAM.md)
- [docs/plugins/HOST_API.md](docs/plugins/HOST_API.md)
- [docs/plugins/MESSAGING_PATTERN.md](docs/plugins/MESSAGING_PATTERN.md)

</details>



The memory system provides a persistent, multi-layered architecture designed to supply relevant long-term conversational context to LLMs across chat sessions. Unlike naive approaches that inject entire raw conversation histories, Osaurus uses background distillation, scoring, and hybrid memory search to maintain just the most salient facts, episodic summaries, and personalized identity data within strict token budgets. This design balances context relevance with performance and compactness [Packages/OsaurusCore/Models/Memory/MemoryModels.swift:5-16](), [Packages/OsaurusCore/Models/Memory/MemoryConfiguration.swift:63-66]().

---

## Scoping and Child Pages

This page is a high-level overview parent for the memory architecture and runtime. Detailed mechanics and code-level explanations live in these child pages:

- [Memory Layers and MemoryService](#5.1) — Describes the core memory layers (identity/user edits, pinned facts, episodes, transcript), the `MemoryService` actor orchestration, immediate versus debounced extraction, and background processes like `MemoryConsolidator` and `DistillationCoordinator`.
- [Memory Storage and Search](#5.2) — Covers the `MemoryDatabase` SQLite schema and v10 migrations, core CRUD operations, and the hybrid BM25-plus-vector search logic in `MemorySearchService`, plus memory diagnostics and configuration.
- [Memory Context Assembly](#5.3) — Details how memory is queried, relevance gated, trimmed to token budgets (~800 tokens default), and injected into LLM prompt contexts during chat turn processing.

These child pages together document the full persistent memory lifecycle.

Sources:  
[Packages/OsaurusCore/Models/Memory/MemoryModels.swift:5-16](),  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:59-60](),  
[Packages/OsaurusCore/Services/Memory/MemoryService.swift:23-28]()

---

## Memory Layers

Osaurus organizes memory into four persistent layers, each serving a distinct role and maintained in the `MemoryDatabase` SQLite store [Packages/OsaurusCore/Storage/MemoryDatabase.swift:8-15]():

| Layer          | Core Table / Struct             | Description                                                                                  | Retention & Usage                                        |
|----------------|--------------------------------|----------------------------------------------------------------------------------------------|----------------------------------------------------------|
| **Identity**   | `identity` / `Identity`          | Stores stable user facts and explicit user edits (“overrides”) alongside derived narratives | Permanently retained, always injected                      |
| **Pinned Facts** | `pinned_facts` / `PinnedFact`     | Salience-scored facts promoted from sessions’ episodic distillations                          | Decaying scores over time; evicted below salience floor   |
| **Episodes**   | `episodes` / `Episode`            | Per-session digests: summaries, topics, entities, decisions, action items                     | Pruned after `episodeRetentionDays` (configurable)       |
| **Transcript** | `transcript`                      | Raw conversation turn texts retained for verbatim fallback recall                            | Pruned in tandem with episodes; never default-injected   |

The system selectively injects memory from these layers, focusing on high-value items and often skipping raw transcripts unless specifically requested [Packages/OsaurusCore/Models/Memory/MemoryModels.swift:20-166](), [Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:9-22]().

Sources:  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:8-15](),  
[Packages/OsaurusCore/Models/Memory/MemoryModels.swift:20-166](),  
[Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:9-22]()

---

## System Architecture and Components

The memory subsystem is architected to isolate chat-path latency from heavy memory operations. The chat UI and `ChatSession` interact asynchronously with a central `MemoryService` actor that buffers new conversation signals. The expensive LLM distillation work converting raw signals into episodic summaries and pinned facts happens asynchronously in background components like `MemoryConsolidator` and the `DistillationCoordinator` [Packages/OsaurusCore/Services/Memory/MemoryService.swift:23-89](), [Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:40-50](), [Packages/OsaurusCore/Services/Memory/MemorySearchService.swift:38-45]().

### Memory System Component Map

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        UserMessage["User Message Input"]
        ChatSessionView["ChatSession Execution"]
    end

    subgraph "CodeEntitySpaceCore"
        direction TB
        MemoryServiceActor["MemoryService"]
        MemoryConsolidatorActor["MemoryConsolidator"]
        MemorySearchServiceActor["MemorySearchService"]
        MemoryDatabaseStore["MemoryDatabase"]
    end

    UserMessage -->|"bufferTurn()"| MemoryServiceActor
    ChatSessionView -->|"assembleContext()"| MemorySearchServiceActor
    MemoryServiceActor -->|"SQL Insert" | MemoryDatabaseStore
    MemoryConsolidatorActor -->|"decayAndEvict()"| MemoryDatabaseStore
    MemorySearchServiceActor -->|"hybridSearch()"| MemoryDatabaseStore
```

Sources:  
[Packages/OsaurusCore/Services/Memory/MemoryService.swift:23-89](),  
[Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:40-50](),  
[Packages/OsaurusCore/Services/Memory/MemorySearchService.swift:38-45](),  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:56-60]()

---

## Write Path: Buffering and Distillation

To minimize UI latency and avoid synchronous LLM calls during chat turns, Osaurus uses a deferred, debounced write path [docs/MEMORY.md:91-114]():

1. **Signal Buffering:** Each user+assistant interaction is buffered as a `pending_signal` in the `MemoryDatabase`. This is a cheap SQL insert with no immediate LLM invocation [Packages/OsaurusCore/Services/Memory/MemoryService.swift:72-89]().

2. **Debounced Distillation:** After 60 seconds of inactivity or navigation away from a session, buffered signals are combined and passed to the configured core LLM model for distillation.

3. **Memory Distillation:** The `DistillationCoordinator` uses the core LLM to generate one episode (session summary, metadata) and candidate pinned facts from the buffered signals.

4. **Insert Structured Records:** The freshly distilled episode, new pinned facts (after deduplication), and any updated identity overrides are atomically inserted into the database, marking signals as processed.

5. **Background Consolidation:** Periodic background tasks (`MemoryConsolidator`) decay salience scores, prune stale records, and consolidate episodes and pinned facts to maintain freshness and relevance.

### Write Path Sequence

```mermaid
sequenceDiagram
    participant NL as "NaturalLanguageSpace"
    participant MS as "MemoryService"
    participant MDB as "MemoryDatabase"
    participant DC as "DistillationCoordinator"

    NL->>MS: "bufferTurn(userMessage, assistantMessage)"
    MS->>MDB: "insertPendingSignal()"
    Note over MS,MDB: "Debounce window elapses (~60s)"
    MS->>DC: "distillSession()"
    DC->>MDB: "Upsert episodes & pinned facts"
```

This approach ensures chat responsiveness while maintaining a rich, updated memory store asynchronously.

Sources:  
[Packages/OsaurusCore/Services/Memory/MemoryService.swift:72-113](),  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:13](),  
[Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:7-22](),  
[docs/MEMORY.md:91-114]()

---

## Read Path: Context Assembly

During chat prompt assembly, memory is queried and relevance-gated to inject only useful context, observing a strict token budget (default 800 tokens). The read path uses a combination of heuristic relevance gates, vector and BM25 text search, and layered assembly to efficiently select memory items [Packages/OsaurusCore/Models/Memory/MemoryConfiguration.swift:28-66](), [Packages/OsaurusCore/Services/Memory/MemorySearchService.swift:38-45]().

The read architecture:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        QueryInput["Incoming Chat Prompt"]
    end

    subgraph "CodeEntitySpaceRead"
        SearchService["MemorySearchService"]
        Database["MemoryDatabase"]
        Config["MemoryConfiguration"]
    end

    QueryInput -->|"query-aware retrieval"| SearchService
    SearchService -->|"BM25 + Vector Search"| Database
    Database -->|"Ranked Memory Candidates"| Config
    Config -->|"Trim to memoryBudgetTokens (800)"| QueryInput
```

The system applies explicit relevance gates for memory categories, e.g.:

- Personal identity queries map to *identity* overrides
- Remembrance queries ("remember when") trigger *episodes*
- Entity hits trigger *pinned facts*
- Exact-phrase requests access *transcript* selectively

Only gated items are fetched and compiled into a compact single memory block injected into the prompt [docs/MEMORY.md:122-141]().

Sources:  
[Packages/OsaurusCore/Models/Memory/MemoryConfiguration.swift:28-66](),  
[Packages/OsaurusCore/Services/Memory/MemorySearchService.swift:38-45](),  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:56-60]()

---

## Child Pages

For deep technical exploration, consult these sub-pages:

- **[Memory Layers and MemoryService](#5.1)**  
  In-depth discussion of the identity, pinned facts, episodes, and transcript layers, signal buffering with `MemoryService`, distillation triggers, `MemoryConsolidator` background maintenance, and the `DistillationCoordinator` LLM workflows.

- **[Memory Storage and Search](#5.2)**  
  Full schema and version 10 SQLite migration details for `MemoryDatabase`, CRUD and integrity management, `MemorySearchService` hybrid vector plus BM25 search mechanisms, user-facing memory console, diagnostics, and storage settings.

- **[Memory Context Assembly](#5.3)**  
  Explanation of prompt context assembly ordering, query-aware multi-layer retrieval, cache invalidation strategies, memory budget enforcement via `MemoryConfiguration`, and interactions with `ContextBudgetManager` and `PromptManifest`.

These child documents provide all implementation specifics beyond the high-level view here.

---

This memory design aims to provide Osaurus with efficient, contextually relevant, and scalable persistent memory support that spans sessions without burdening runtime latency or overwhelming LLM context windows.

Sources:  
[Packages/OsaurusCore/Models/Memory/MemoryModels.swift:5-166](),  
[Packages/OsaurusCore/Services/Memory/MemoryService.swift:23-113](),  
[Packages/OsaurusCore/Services/Memory/MemoryConsolidator.swift:7-50](),  
[Packages/OsaurusCore/Services/Memory/MemorySearchService.swift:38-45](),  
[Packages/OsaurusCore/Storage/MemoryDatabase.swift:8-15,56-60]()  
[docs/MEMORY.md:1-142]()

---

