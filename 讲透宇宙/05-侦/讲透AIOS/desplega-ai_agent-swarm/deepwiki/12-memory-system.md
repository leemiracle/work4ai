<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 12 Memory System · fetched 2026-11-16 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/architecture/memory.mdx](docs-site/content/docs/(documentation)/architecture/memory.mdx)
- [src/be/memory/boot-reembed.ts](src/be/memory/boot-reembed.ts)
- [src/be/memory/constants.ts](src/be/memory/constants.ts)
- [src/be/memory/providers/openai-embedding.ts](src/be/memory/providers/openai-embedding.ts)
- [src/be/memory/providers/sqlite-store.ts](src/be/memory/providers/sqlite-store.ts)
- [src/be/memory/reranker.ts](src/be/memory/reranker.ts)
- [src/be/memory/types.ts](src/be/memory/types.ts)
- [src/http/memory.ts](src/http/memory.ts)
- [src/tests/memory-e2e.test.ts](src/tests/memory-e2e.test.ts)
- [src/tests/memory-rater-e2e.test.ts](src/tests/memory-rater-e2e.test.ts)
- [src/tests/memory-reranker.test.ts](src/tests/memory-reranker.test.ts)
- [src/tests/memory-store.test.ts](src/tests/memory-store.test.ts)
- [src/tests/memory.test.ts](src/tests/memory.test.ts)

</details>



The **Memory System** provides persistent, searchable knowledge storage for the agent swarm. It enables agents to accumulate experience across sessions, avoiding repeated mistakes and retaining codebase context. The system uses a multi-stage pipeline involving vector embeddings, hybrid search (keyword + semantic), and a sophisticated reranking engine that considers recency, source quality, and usefulness ratings.

### System Architecture Overview

The memory system is built on swappable provider abstractions to ensure flexibility across different environments and LLM backends.

#### Natural Language to Code Entity Mapping

This diagram illustrates how high-level memory concepts map to the underlying implementation in the `agent-swarm` codebase.

Memory Concept Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I remember fixing this bug'"]
        B["'Search for database utils'"]
        C["'This memory was helpful'"]
    end

    subgraph "Code Entity Space"
        A1["SqliteMemoryStore.store()"]
        B1["SqliteMemoryStore.search()"]
        C1["applyRating()"]
        
        D1[("agent_memory table")]
        E1[("memory_fts table")]
        F1[("memory_rating table")]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --> D1
    B1 --> E1
    C1 --> F1
```
**Sources:** [src/be/memory/providers/sqlite-store.ts:154-162](), [src/be/memory/raters/store.ts:11-16](), [src/http/memory.ts:26-48]()

### Core Components

The system is divided into two primary functional areas, detailed in the child pages:

#### 1. [Memory Storage and Embedding](#12.1)
Responsible for the persistence layer and the mathematical representation of text.
*   **Storage**: Uses `SqliteMemoryStore` [src/be/memory/providers/sqlite-store.ts:154-154]() backed by the `agent_memory` table. It utilizes `sqlite-vec` for vector operations [src/be/memory/providers/sqlite-store.ts:1-1]().
*   **Embedding**: The `OpenAIEmbeddingProvider` [src/be/memory/providers/openai-embedding.ts:11-11]() converts text into 512-dimensional vectors (defaulting to `text-embedding-3-small`).
*   **Maintenance**: Includes `runBootReembed` [src/be/memory/boot-reembed.ts:17-17]() to fix dimension mismatches during startup.

For details, see [Memory Storage and Embedding](#12.1).

#### 2. [Memory Retrieval and Rating](#12.2)
Handles the surfacing of relevant knowledge and the feedback loop for quality.
*   **Retrieval**: Supports hybrid search (Vector + Full-Text Search) via `isHybridSearchEnabled` [src/be/memory/constants.ts:63-66]().
*   **Reranking**: The `rerank` function [src/be/memory/reranker.ts:94-94]() calculates a `compositeScore` based on raw similarity, source quality, and recency.
*   **Rating**: Uses a Beta-Binomial usefulness posterior [src/be/memory/reranker.ts:65-70]() to promote memories that agents mark as helpful.

For details, see [Memory Retrieval and Rating](#12.2).

### Memory Lifecycle and Reranking

The system differentiates between various types of knowledge, applying different Time-To-Live (TTL) and quality weights to each.

| Source | Default TTL | Quality Weight | Rationale |
| :--- | :--- | :--- | :--- |
| `manual` | Permanent | 1.5 | Explicitly stored, high-value knowledge. |
| `file_index` | 30 Days | 1.0 | Context from agent workspace files. |
| `task_completion` | 7 Days | 0.7 | Ephemeral output from completed tasks. |
| `session_summary` | 3 Days | 0.5 | High-level summaries of agent interactions. |

**Sources:** [src/be/memory/constants.ts:11-16](), [src/be/memory/constants.ts:47-52]()

### Data Flow: From Task to Retrieval

The following diagram shows the execution flow when an agent interacts with the memory system during a task.

Memory Retrieval Flow
```mermaid
sequenceDiagram
    participant A as Agent Runner
    participant S as SqliteMemoryStore
    participant E as OpenAIEmbeddingProvider
    participant R as Reranker

    A->>E: embed(taskDescription)
    E-->>A: Float32Array (Vector)
    A->>S: search(vector, agentId, options)
    S->>S: KNN Search (sqlite-vec)
    S->>S: FTS5 Match (memory_fts)
    S-->>A: MemoryCandidate[]
    A->>R: rerank(candidates)
    R->>R: apply recencyDecay()
    R->>R: apply accessBoost()
    R->>R: apply usefulness()
    R-->>A: Sorted Top-K Memories
```
**Sources:** [src/be/memory/providers/sqlite-store.ts:23-23](), [src/be/memory/reranker.ts:94-110](), [docs-site/content/docs/(documentation)/architecture/memory.mdx:56-63]()

### Key Constants and Configuration

The memory system behavior is heavily influenced by environment variables defined in `src/be/memory/constants.ts`:

*   `MEMORY_MIN_SIMILARITY`: Minimum cosine similarity floor (default `0.1`) [src/be/memory/constants.ts:55-55]().
*   `MEMORY_CANDIDATE_MULTIPLIER`: Number of candidates to fetch before reranking (default `3x`) [src/be/memory/constants.ts:60-60]().
*   `EMBEDDING_DIMENSIONS`: Dimensions for the vector space (default `512`) [src/be/memory/constants.ts:69-69]().
*   `MEMORY_HYBRID_SEARCH`: Toggle for combining FTS and Vector search [src/be/memory/constants.ts:63-66]().

**Sources:** [src/be/memory/constants.ts:1-75]()

---

