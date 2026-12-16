<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Memory & Search · fetched 2026-11-19 -->

# Memory & Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/memory-wiki-bridge-ownership.txt](config/test-lines-allocations/memory-wiki-bridge-ownership.txt)
- [docs/cli/wiki.md](docs/cli/wiki.md)
- [docs/plugins/memory-wiki.md](docs/plugins/memory-wiki.md)
- [extensions/memory-wiki/README.md](extensions/memory-wiki/README.md)
- [extensions/memory-wiki/openclaw.plugin.json](extensions/memory-wiki/openclaw.plugin.json)
- [extensions/memory-wiki/src/agent-vault-isolation.test.ts](extensions/memory-wiki/src/agent-vault-isolation.test.ts)
- [extensions/memory-wiki/src/apply.ts](extensions/memory-wiki/src/apply.ts)
- [extensions/memory-wiki/src/chatgpt-import-text.test.ts](extensions/memory-wiki/src/chatgpt-import-text.test.ts)
- [extensions/memory-wiki/src/chatgpt-import.test.ts](extensions/memory-wiki/src/chatgpt-import.test.ts)
- [extensions/memory-wiki/src/chatgpt-import.ts](extensions/memory-wiki/src/chatgpt-import.ts)
- [extensions/memory-wiki/src/claim-health.test.ts](extensions/memory-wiki/src/claim-health.test.ts)
- [extensions/memory-wiki/src/claim-health.ts](extensions/memory-wiki/src/claim-health.ts)
- [extensions/memory-wiki/src/cli.test.ts](extensions/memory-wiki/src/cli.test.ts)
- [extensions/memory-wiki/src/cli.ts](extensions/memory-wiki/src/cli.ts)
- [extensions/memory-wiki/src/compile.related-index.test.ts](extensions/memory-wiki/src/compile.related-index.test.ts)
- [extensions/memory-wiki/src/compile.test.ts](extensions/memory-wiki/src/compile.test.ts)
- [extensions/memory-wiki/src/compile.ts](extensions/memory-wiki/src/compile.ts)
- [extensions/memory-wiki/src/config.test.ts](extensions/memory-wiki/src/config.test.ts)
- [extensions/memory-wiki/src/config.ts](extensions/memory-wiki/src/config.ts)
- [extensions/memory-wiki/src/import-insights.test.ts](extensions/memory-wiki/src/import-insights.test.ts)
- [extensions/memory-wiki/src/import-runs.test.ts](extensions/memory-wiki/src/import-runs.test.ts)
- [extensions/memory-wiki/src/ingest-human-notes.test.ts](extensions/memory-wiki/src/ingest-human-notes.test.ts)
- [extensions/memory-wiki/src/ingest.test.ts](extensions/memory-wiki/src/ingest.test.ts)
- [extensions/memory-wiki/src/ingest.ts](extensions/memory-wiki/src/ingest.ts)
- [extensions/memory-wiki/src/lint.test.ts](extensions/memory-wiki/src/lint.test.ts)
- [extensions/memory-wiki/src/markdown-links.ts](extensions/memory-wiki/src/markdown-links.ts)
- [extensions/memory-wiki/src/markdown.test.ts](extensions/memory-wiki/src/markdown.test.ts)
- [extensions/memory-wiki/src/markdown.ts](extensions/memory-wiki/src/markdown.ts)
- [extensions/memory-wiki/src/mutation-coordinator.test.ts](extensions/memory-wiki/src/mutation-coordinator.test.ts)
- [extensions/memory-wiki/src/mutation-coordinator.ts](extensions/memory-wiki/src/mutation-coordinator.ts)
- [extensions/memory-wiki/src/okf-stale-notes.test.ts](extensions/memory-wiki/src/okf-stale-notes.test.ts)
- [extensions/memory-wiki/src/okf.test.ts](extensions/memory-wiki/src/okf.test.ts)
- [extensions/memory-wiki/src/okf.ts](extensions/memory-wiki/src/okf.ts)
- [extensions/memory-wiki/src/query-page-lookup.ts](extensions/memory-wiki/src/query-page-lookup.ts)
- [extensions/memory-wiki/src/query-pages.ts](extensions/memory-wiki/src/query-pages.ts)
- [extensions/memory-wiki/src/query.path-lookup.test.ts](extensions/memory-wiki/src/query.path-lookup.test.ts)
- [extensions/memory-wiki/src/query.test.ts](extensions/memory-wiki/src/query.test.ts)
- [extensions/memory-wiki/src/query.ts](extensions/memory-wiki/src/query.ts)
- [extensions/memory-wiki/src/related-pages.ts](extensions/memory-wiki/src/related-pages.ts)
- [extensions/memory-wiki/src/source-page-shared.test.ts](extensions/memory-wiki/src/source-page-shared.test.ts)
- [extensions/memory-wiki/src/source-sync.test.ts](extensions/memory-wiki/src/source-sync.test.ts)
- [extensions/memory-wiki/src/wiki-notes-read-retry.test.ts](extensions/memory-wiki/src/wiki-notes-read-retry.test.ts)
- [extensions/oc-path/src/oc-path/parse.ts](extensions/oc-path/src/oc-path/parse.ts)
- [extensions/oc-path/src/oc-path/slug.ts](extensions/oc-path/src/oc-path/slug.ts)
- [extensions/oc-path/src/oc-path/tests/parse.test.ts](extensions/oc-path/src/oc-path/tests/parse.test.ts)
- [extensions/qa-lab/src/evidence-gallery.ts](extensions/qa-lab/src/evidence-gallery.ts)
- [extensions/xai/realtime-voice-provider.test.ts](extensions/xai/realtime-voice-provider.test.ts)
- [scripts/perf/regexp-pass-deletion-measure.ts](scripts/perf/regexp-pass-deletion-measure.ts)
- [src/auto-reply/reply/commands-context-report.test.ts](src/auto-reply/reply/commands-context-report.test.ts)
- [src/auto-reply/reply/commands-context-report.ts](src/auto-reply/reply/commands-context-report.ts)
- [src/auto-reply/reply/context-treemap.ts](src/auto-reply/reply/context-treemap.ts)
- [src/config/sessions/session-system-prompt-report.ts](src/config/sessions/session-system-prompt-report.ts)
- [src/secrets/runtime-matrix-shadowing.test.ts](src/secrets/runtime-matrix-shadowing.test.ts)
- [src/secrets/runtime-state-clone.ts](src/secrets/runtime-state-clone.ts)
- [src/secrets/runtime-state.test.ts](src/secrets/runtime-state.test.ts)
- [src/secrets/runtime-state.ts](src/secrets/runtime-state.ts)
- [src/talk/consult-question.test.ts](src/talk/consult-question.test.ts)
- [src/talk/consult-question.ts](src/talk/consult-question.ts)
- [ui/src/pages/activity/session-activity-view.test.ts](ui/src/pages/activity/session-activity-view.test.ts)

</details>



## Purpose and Scope

The memory system in OpenClaw provides a robust mechanism for indexing Markdown files, conversation transcripts, and curated knowledge vaults, enabling agents to perform semantic and keyword-based retrieval. This system integrates the bundled `memory-core` extension, a hybrid search engine (vector + Full-Text Search), background "dreaming" for long-term memory promotion, an embedding cache, active memory maintenance, structured memory tools, the optional `memory-wiki` vault extension, and an OpenAI-compatible `/v1/embeddings` HTTP endpoint [docs/concepts/memory-search.md:10-13](), [extensions/memory-core/src/memory/manager.ts:65-87](), [src/gateway/embeddings-http.ts:165-181](), [extensions/memory-wiki/README.md:1-8]().

Sources: [docs/concepts/memory-search.md:10-13](), [extensions/memory-core/src/memory/manager.ts:65-87](), [src/gateway/embeddings-http.ts:165-181](), [extensions/memory-wiki/README.md:1-8]()

---

## Architecture Overview

The memory system bridges unstructured natural language data into a structured "Code Entity Space." It monitors the agent's workspace, session history, and optional memory-wiki vaults, converting text into searchable indices stored in SQLite [extensions/memory-core/src/memory/manager.ts:28-31](), [docs/concepts/memory-search.md:10-13](), [extensions/memory-wiki/README.md:126-144]().

Title: "Memory Indexing and Search Pipeline"
```mermaid
graph TB
    subgraph "AgentWorkspace"
        MEMORY["MEMORY.md"]
        DailyLogs["memory/YYYY-MM-DD.md"]
    end

    subgraph "Sessions"
        SessionFiles["sessions/*.jsonl"]
    end

    subgraph "MemoryWikiVault"
        WikiPages["vault/sources/ and vault/concepts/"]
    end

    MEMORY --> Indexer
    DailyLogs --> Indexer
    SessionFiles --> Indexer
    WikiPages --> Indexer

    subgraph "IndexingPipeline"
        Indexer["FileScanner<br/>listMemoryFiles()"]
        Chunker["TextChunker<br/>chunkMarkdown()"]
        Embedder["EmbeddingProvider<br/>OpenAI/Gemini/Batch"]
    end

    Indexer --> Chunker
    Chunker --> Embedder

    subgraph "StorageBackend"
        ChunksTable["memory_index_chunks"]
        VectorTable["memory_index_chunks_vec"]
        FTSTable["memory_index_chunks_fts"]
        WikiCache["memory_wiki_compiled_cache"]
    end

    Embedder --> ChunksTable
    Embedder --> VectorTable
    Chunker --> FTSTable
    WikiPages --> WikiCache

    subgraph "SearchPipeline"
        VectorSearch["searchVector()"]
        FTSSearch["searchKeyword()"]
        HybridMerge["mergeHybridResults()"]
    end

    VectorTable --> VectorSearch
    FTSTable --> FTSSearch
    VectorSearch --> HybridMerge
    FTSSearch --> HybridMerge

    HybridMerge --> MemorySearchTool["memory_search tool"]
```
Sources: [extensions/memory-core/src/memory/manager.ts:65-87](), [docs/concepts/memory-search.md:65-80](), [extensions/memory-wiki/README.md:126-144]()

---

## Memory Index Management

The `MemoryIndexManager` orchestrates the lifecycle of memory indices, handling high-level indexing operations, database admission, and provider coordination [extensions/memory-core/src/memory/manager.ts:65-87](), [src/state/agent-database-startup.ts:146-158]().

### Core Components
- **`MemoryIndexManager`**: The primary controller for an agent's memory database. It manages the database connection and handles the transition between keyword-only and semantic search [extensions/memory-core/src/memory/manager.ts:65-118]().
- **`MemorySearchOrchestration`**: The base class providing search execution logic, including hybrid merging and result ranking [extensions/memory-core/src/memory/manager-search-orchestration.ts:42-84]().
- **`MemoryManagerRegistry`**: Ensures singleton access to index managers per agent and purpose to prevent SQLite locking conflicts [extensions/memory-core/src/memory/manager.ts:66-71]().

### Synchronization & Reindexing
The system uses a shadow reindexing strategy to update the index without blocking search availability:
- **Shadow Reindexing**: A temporary SQLite database is created for full reindexes, which is then published to the main agent database [extensions/memory-core/src/memory/manager-sync-ops.ts:1-49]().
- **Incremental Sync**: The `sync` method handles periodic updates, resolving targeted session transcripts or workspace file changes [extensions/memory-core/src/memory/manager-sync-ops.ts:180-181]().
- **Provider Identity Guard**: To prevent index corruption, the manager verifies that the current embedding provider matches the one used for existing vectors [extensions/memory-core/src/memory/manager.ts:109-118](), [docs/concepts/memory-search.md:129-144]().

Sources: [extensions/memory-core/src/memory/manager.ts:65-118](), [extensions/memory-core/src/memory/manager-sync-ops.ts:1-49](), [docs/concepts/memory-search.md:129-144](), [src/state/agent-database-startup.ts:146-158]()

---

## Embedding Cache, Hybrid Search & Embeddings HTTP API

The built-in memory engine optimizes vector computation and retrieval through caching, hybrid scoring, and an OpenAI-compatible embeddings gateway endpoint [docs/concepts/memory-builtin.md:15-24](), [src/gateway/embeddings-http.ts:165-181](), [extensions/memory-core/src/memory/manager-embedding-cache-ops.ts:43-57]().

- **Embedding Cache**: Cached API responses from embedding providers are stored in `memory_embedding_cache` to avoid redundant generation costs during reindexing. `MemoryManagerEmbeddingCacheOps` manages cache pruning, collection, and persistence [extensions/memory-core/src/memory/manager-embedding-cache-ops.ts:43-57](), [extensions/memory-core/src/memory/manager-embedding-cache-ops.ts:73-106]().
- **Hybrid Scoring**: Combines FTS5 full-text keyword search (BM25 ranking) with vector cosine similarity scores [docs/concepts/memory-builtin.md:17-20]().
- **Diversity Ordering**: Applies Maximal Marginal Relevance (MMR) re-ranking by default to hybrid results to reduce redundancy [docs/concepts/memory-builtin.md:21-21]().
- **CJK Tokenization**: Supports Chinese, Japanese, and Korean via SQLite trigram tokenization [docs/concepts/memory-builtin.md:23-23]().
- **Embeddings HTTP API**: The Gateway exposes a `POST /v1/embeddings` endpoint backed by `handleOpenAiEmbeddingsHttpRequest` in `src/gateway/embeddings-http.ts`, allowing clients to generate embeddings using the agent's configured embedding provider [src/gateway/embeddings-http.ts:165-181]().

Sources: [docs/concepts/memory-builtin.md:15-32](), [src/gateway/embeddings-http.ts:165-181](), [extensions/memory-core/src/memory/manager-embedding-cache-ops.ts:43-106]()

---

## Dreaming & Background Processing

Dreaming is a background multi-agent sweep where the system analyzes short-term activity to distill long-term insights through light, REM, and deep phases [docs/concepts/dreaming.md:11-63]().

### Short-Term Promotion & Phase Model
- **Light Phase**: Sorts and stages recent short-term material, daily memory files, and redacted session transcripts without writing to `MEMORY.md` [docs/concepts/dreaming.md:65-72]().
- **REM Phase**: Reflects on themes and recurring ideas, writing managed `## REM Sleep` blocks [docs/concepts/dreaming.md:73-79]().
- **Deep Phase**: Scores and promotes durable candidates to `MEMORY.md` using deterministic score, recall-count, and query-diversity thresholds [docs/concepts/dreaming.md:80-88]().
- **Provenance Tracking**: SQLite-owned provenance records origin classes (`owner`, `agent`, `untrusted`, `system`), session kinds, and observation times independently of Markdown text [docs/concepts/memory-provenance.md](), [docs/concepts/dreaming.md:99-106]().

Sources: [docs/concepts/dreaming.md:11-106](), [docs/concepts/memory-provenance.md]()

---

## Active Memory Maintenance & Session Sync

During agent execution, memory is maintained through flushes, compaction, and targeted synchronization.

### Memory Flush & Compaction
- **Memory Flush**: When a session nears its token limit, memory flush mechanisms trigger specialized agent runs to summarize and write critical information to the memory workspace [docs/concepts/memory-search.md:10-13]().
- **Compaction Lifecycle**: Session compaction reduces the size of conversation transcripts stored in session files, followed by post-compaction memory sync to refresh the agent's immediate context with summarized state [extensions/memory-core/src/memory/manager-sync-ops.ts:1-49]().
- **Session Sync**: Sessions are synchronized using `MemoryManagerSessionSyncOps`, listening to internal session transcript updates and scheduling targeted file reindexing [extensions/memory-core/src/memory/manager-session-sync-ops.ts:44-160]().

Sources: [docs/concepts/memory-search.md:10-13](), [extensions/memory-core/src/memory/manager-sync-ops.ts:1-49](), [extensions/memory-core/src/memory/manager-session-sync-ops.ts:44-160]()

---

## Memory Wiki & Knowledge Scribes

The optional `memory-wiki` plugin provides an Obsidian-friendly vault compiler that organizes knowledge into structured pages, claims, sources, and relationship graphs separately from active recall [extensions/memory-wiki/README.md:1-8]().

### Vault Modes & Scopes
- **`isolated`**: Operates its own vault and sources without dependencies on `memory-core` [extensions/memory-wiki/README.md:11-11]().
- **`bridge`**: Reads public memory artifacts, daily notes, and memory events through public seams [extensions/memory-wiki/README.md:12-12]().
- **`unsafe-local`**: Explicit same-machine escape hatch for private local paths [extensions/memory-wiki/README.md:13-13]().
- **Vault Scopes**: Vaults can be shared globally (`global`) or isolated per agent (`agent`), resolving paths under `<state-dir>/wiki/<agentId>` [extensions/memory-wiki/README.md:17-19](), [extensions/memory-wiki/README.md:87-107]().

### Knowledge Scribes & Compaction
- **Compile Engine**: `compileMemoryWikiVault` rebuilds indexes, backlinks, dashboards, and structured claim/evidence snapshots stored in plugin state [extensions/memory-wiki/README.md:143-152]().
- **Open Knowledge Format (OKF) Import**: Bundles can be imported into concept pages via `openclaw wiki okf import`, converting structured documentation into searchable markdown [docs/cli/wiki.md:27-27](), [extensions/memory-wiki/src/okf.ts:60-98]().
- **ChatGPT Importer**: Supports importing conversation exports (`chatgpt import`), transforming chat threads into timestamped markdown sources with provenance tracking [docs/cli/wiki.md:45-46](), [extensions/memory-wiki/src/chatgpt-import.ts:108-131]().

Sources: [extensions/memory-wiki/README.md:1-165](), [docs/cli/wiki.md:20-53](), [extensions/memory-wiki/src/okf.ts:60-98](), [extensions/memory-wiki/src/chatgpt-import.ts:108-131]()

---

## Memory Tools & CLI Reference

Agents interact with memory subsystems through standardized tools, while operators utilize CLI command groups.

1. **`memory_search` tool**: Performs semantic and keyword search across memory files and session transcripts [extensions/memory-core/src/memory/manager-search-orchestration.ts:59-84]().
2. **`memory_get` tool**: Retrieves specific lines and excerpts from indexed memory files [extensions/memory-core/src/memory/manager-search-orchestration.ts:86-98]().
3. **`memory-wiki` CLI (`openclaw wiki`)**: Provides vault administration commands including `status`, `doctor`, `init`, `ingest`, `compile`, `lint`, `search`, `get`, `okf import`, and `chatgpt import` [docs/cli/wiki.md:23-53]().

Sources: [extensions/memory-core/src/memory/manager-search-orchestration.ts:59-98](), [docs/cli/wiki.md:23-53]()

---

## Bridging "Natural Language Space" to "Code Entity Space"

### Diagram 1: Memory Tool Execution Flow
This diagram maps natural language tool calls made by an agent to specific implementation functions and underlying SQLite tables.

Title: "Tool Call to Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["memory_search"]
        T2["memory_get"]
        T3["wiki_search"]
        T4["wiki_get"]
    end

    subgraph "CodeEntitySpace"
        C1["createMemorySearchTool()"]
        C2["MemoryIndexManager.search()"]
        C3["createMemoryGetTool()"]
        C4["MemorySearchOrchestration.searchVector()"]
        C5["MemoryKeywordRetrieval.searchKeyword()"]
        C6["searchMemoryWiki()"]
        C7["getMemoryWikiPage()"]
    end

    T1 --> C1
    C1 --> C2
    C2 --> C4
    C2 --> C5
    T2 --> C3
    T3 --> C6
    T4 --> C7

    subgraph "DataStore"
        D1[("openclaw-agent.sqlite")]
        D2["memory_index_chunks_vec"]
        D3["memory_index_chunks_fts"]
        D4["memory_wiki_compiled_cache"]
    end

    C4 --> D2
    C5 --> D3
    C6 --> D2
    C6 --> D3
    C6 --> D4
    C7 --> D4
    D2 --> D1
    D3 --> D1
    D4 --> D1
```
Sources: [extensions/memory-core/src/memory/manager.ts:65-87](), [extensions/memory-core/src/memory/manager-search-orchestration.ts:42-84](), [extensions/memory-wiki/src/query.ts:174-207]()

### Diagram 2: Session to Memory Sync Flow
This diagram shows the flow of conversation data from JSONL transcripts into the searchable SQLite index via the targeted sync manager.

Title: "Session Transcript Ingestion Pipeline"
```mermaid
graph LR
    subgraph "ConversationSpace"
        S1["sessions/*.jsonl"]
    end

    subgraph "SyncLogic"
        F1["enqueueMemoryTargetedSessionSync()"]
        F2["runMemoryTargetedSessionSync()"]
        F3["MemoryIndexManager.sync()"]
        F4["MemoryManagerSyncOps.runSync()"]
        F5["listSessionCorpusEntries()"]
        F6["ensureSessionStartupCatchup()"]
        F7["MemoryManagerSessionSyncOps"]
    end

    subgraph "MemorySpace"
        M1["openclaw-agent.sqlite"]
        M2["memory_index_chunks_fts"]
        M3["memory_index_chunks_vec"]
    end

    S1 --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F4 --> F6
    F4 --> F7
    F4 --> M1
    F4 --> M2
    F4 --> M3
```
Sources: [extensions/memory-core/src/memory/manager.ts:58-60](), [extensions/memory-core/src/memory/manager-sync-ops.ts:46-48](), [extensions/memory-core/src/memory/manager-sync-ops.ts:180-181](), [extensions/memory-core/src/memory/manager-session-sync-ops.ts:44-107]()

---

