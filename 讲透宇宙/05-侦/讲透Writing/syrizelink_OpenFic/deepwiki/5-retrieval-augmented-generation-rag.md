<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 5 Retrieval-Augmented Generation (RAG) · fetched 2026-11-12 -->

# Retrieval-Augmented Generation (RAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/tools/impls/chapter/diff_preview.py
- backend/app/agent_runtime/tools/impls/chapter/edit_chapter.py
- backend/app/agent_runtime/tools/impls/note/edit_note.py
- backend/app/api/routers/model_providers.py
- backend/app/api/routers/retrieval_index.py
- backend/app/retrieval/chapter_index.py
- backend/app/skills/loader.py
- backend/app/storage/repos/chapter_repo.py
- backend/app/storage/repos/retrieval_chapter_index_state_repo.py
- backend/app/storage/repos/retrieval_index_repo.py
- backend/tests/agent_runtime/tools/test_chapter_tools.py
- backend/tests/agent_runtime/tools/test_note_tools.py
- backend/tests/agent_runtime/tools/test_skill_tools.py
- frontend/src/features/world-info/components/entry-editor.tsx

</details>



The Retrieval-Augmented Generation (RAG) system in OpenFic provides the AI agents with the ability to perform semantic and full-text searches over extensive project data. This system bridges the gap between the LLM's static training data and the dynamic, evolving content of a creative writing project, such as thousands of chapters and complex world-building notes.

## System Overview

The RAG architecture is divided into an **Indexing Engine** (responsible for data ingestion and vectorization) and a **Retrieval Service** (responsible for querying and ranking). It primarily targets `Chapter` entities and `WorldInfo` (notes/characters), allowing the agent to "remember" details from early in a story without exhausting the LLM's context window.

### High-Level Architecture

The following diagram illustrates the flow from raw content in the SQLite database to the vector space in LanceDB, and finally to the Agent via tools.

**Diagram: RAG Data Flow**
```mermaid
graph TD
    subgraph "Relational Space (SQLite)"
        DB_Chapter["Chapter Table"]
        DB_State["RetrievalChapterIndexState"]
    end

    subgraph "Indexing Pipeline"
        Chunker["RecursiveCharacterChunker"]
        Embedder["Embedding Model (LLM Provider)"]
        LanceDB[("LanceDB Vector Store")]
    end

    subgraph "Agent Runtime"
        SearchTool["SearchChaptersTool"]
        RetService["OpenFicRetrievalService"]
    end

    DB_Chapter -->|Fetch Content| Chunker
    Chunker -->|Text Chunks| Embedder
    Embedder -->|Vectors| LanceDB
    DB_State -->|Track Freshness| Chunker

    SearchTool -->|Query| RetService
    RetService -->|Hybrid Search| LanceDB
    LanceDB -->|Top K Results| SearchTool
```
**Sources:** [backend/app/retrieval/chapter_index.py:18-41](), [backend/app/retrieval/service.py:1-20]()

---

## Indexing Engine & Lifecycle

The indexing process is managed as an asynchronous background task. It monitors the state of chapters and triggers updates when content changes.

*   **Chunking Strategy**: Uses `RecursiveCharacterChunker` to split long chapters into manageable pieces while maintaining semantic coherence [backend/app/retrieval/internal/indexing/chunking.py]().
*   **Vector Storage**: Powered by **LanceDB**, utilizing `IvfHnswSq` indexes for efficient vector similarity searches and `ngram` FTS for Chinese full-text search [backend/app/retrieval/chapter_index.py:75-88]().
*   **Freshness Tracking**: The `RetrievalChapterIndexState` table tracks whether an index is `ready`, `stale`, or `needs_rebuild` [backend/app/retrieval/chapter_index.py:43-49]().

For technical details on the indexing pipeline and concurrency locks, see **[LanceDB Retrieval Engine & Indexing (#5.1)]**.

**Sources:** [backend/app/storage/models/retrieval_chapter_index_state.py:1-20](), [backend/app/retrieval/chapter_index.py:75-88]()

---

## Retrieval Service & Agent Integration

The `OpenFicRetrievalService` provides a unified interface for the AI Agent to interact with the indexed data.

*   **Hybrid Search**: Combines vector similarity (semantic) with BM25 (keyword) results to ensure high recall for specific names and broad concepts [backend/app/retrieval/service.py]().
*   **Agent Tools**: The `SearchChaptersTool` allows the ReAct agent to programmatically search the project history during its planning or writing phases [backend/app/api/routers/retrieval_index.py:68-85]().
*   **Reranking**: Supports an optional reranking step using a dedicated cross-encoder model to improve the precision of the final results [backend/app/retrieval/chapter_index.py:58-59]().

For details on search parameters, reranking, and tool integration, see **[Retrieval Service & Search Tools (#5.2)]**.

**Sources:** [backend/app/retrieval/service.py:18-30](), [backend/app/api/routers/retrieval_index.py:68-85]()

---

## Natural Language to Code Mapping

The following diagram maps the conceptual "Search" actions in the UI/Agent to the specific code entities that handle them.

**Diagram: Search Execution Path**
```mermaid
sequenceDiagram
    participant Agent as "Agent (LangGraph)"
    participant Tool as "SearchChaptersTool"
    participant Svc as "OpenFicRetrievalService"
    participant Engine as "LanceDBRetrievalEngine"

    Agent->>Tool: ainvoke({"query": "Who is the antagonist?"})
    Tool->>Svc: search_chapters(project_id, query)
    Svc->>Engine: vector_search(query_vector)
    Svc->>Engine: fts_search(query_text)
    Engine-->>Svc: merge_results()
    Svc-->>Tool: list[SearchResult]
    Tool-->>Agent: JSON formatted snippets
```
**Sources:** [backend/app/retrieval/service.py:1-50](), [backend/app/agent_runtime/tools/impls/chapter/read_chapter.py:68]()

### Key Data Structures

| Code Entity | Description | File Path |
| :--- | :--- | :--- |
| `RetrievalIndexContract` | Defines chunk size, overlap, and the embedding model used. | [backend/app/retrieval/types.py]() |
| `RetrievalChapterIndexState` | ORM model tracking the sync status of each chapter. | [backend/app/storage/models/retrieval_chapter_index_state.py]() |
| `IndexSettingsConfig` | Snapshot of global RAG settings (mode, auto-strategy). | [backend/app/retrieval/chapter_index.py:161-173]() |
| `ChapterIndexSource` | Lightweight view of chapter content for indexing. | [backend/app/storage/repos/chapter_repo.py:19-25]() |

**Sources:** [backend/app/retrieval/types.py:28-29](), [backend/app/retrieval/chapter_index.py:161-173](), [backend/app/storage/repos/chapter_repo.py:19-25]()

---

