<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 5 Memory & Knowledge Systems · fetched 2026-11-12 -->

# Memory & Knowledge Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/prompts.py
- backend/app/services/context_budget_observability.py
- backend/app/services/fractal_memory_service.py
- backend/app/services/graph_context_service.py
- backend/app/services/memory_retrieval_service.py
- backend/app/services/prompt_task_catalog.py
- backend/app/services/vector_rag_service.py
- backend/tests/test_fractal_memory_service.py
- backend/tests/test_graph_context_prompt_block_limits.py
- backend/tests/test_memory_preview_endpoints.py
- frontend/src/pages/PromptStudioPage.tsx
- frontend/src/pages/PromptTemplatesPage.tsx

</details>



The **Memory & Knowledge Systems** in Ai-Novel provide the Large Language Model (LLM) with persistent, structured, and retrieved context to ensure narrative consistency. These systems bridge the gap between the LLM's limited context window and the massive amount of data in a long-form novel (world settings, plot history, and character relationships).

The core orchestration occurs in `retrieve_memory_context_pack`, which aggregates data from multiple subsystems into a unified context block for the LLM [backend/app/services/memory_retrieval_service.py:27-27]().

### Context Orchestration Architecture

The system uses a "Modular Context" approach where different memory types are enabled, budgeted, and formatted independently before being injected into the prompt.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["User Query / Chapter Plan"]
    end

    subgraph "Code Entity Space (FastAPI Service Layer)"
        RMS["memory_retrieval_service.py<br/>retrieve_memory_context_pack()"]
        WBS["worldbook_service.py"]
        VRS["vector_rag_service.py"]
        GCS["graph_context_service.py"]
        FMS["fractal_memory_service.py"]
    end

    subgraph "Data Storage"
        DB_WB[("WorldBookEntry Table")]
        DB_VEC[("pgvector / Chroma")]
        DB_Graph[("MemoryEntity / Relation")]
        DB_Frac[("FractalMemory Table")]
    end

    Query --> RMS
    RMS --> WBS & VRS & GCS & FMS
    WBS --> DB_WB
    VRS --> DB_VEC
    GCS --> DB_Graph
    FMS --> DB_Frac

    RMS --> FinalContext["Unified Context Pack<br/>(XML-tagged Markdown)"]
```
**Sources:** [backend/app/services/memory_retrieval_service.py:27-40](), [backend/app/services/graph_context_service.py:17-27]()

---

### 5.1 World Book
The World Book handles explicit setting definitions. It supports **Constant** entries (always injected) and **Keyword-triggered** entries (injected only when specific terms appear in the query) [backend/app/models/worldbook_entry.py:1-30](). It supports recursive triggering, where one entry's content can trigger another.

For details, see [World Book](#5.1).

### 5.2 Story Memory & Structured Memory
**Story Memory** stores linear plot summaries and metadata per chapter [backend/app/models/story_memory.py:1-25](). **Structured Memory** decomposes these into atomic entities (Characters, Locations) and their relations (Friendship, Rivalry) [backend/app/models/structured_memory.py:1-35]().

For details, see [Story Memory & Structured Memory](#5.2).

### 5.3 Vector RAG & Knowledge Base
The Vector RAG system provides semantic search across the entire project. It supports multiple backends including `pgvector` and `Chroma` [backend/app/services/vector_rag_service.py:92-98](). It utilizes Hybrid Search (Vector + Full-Text Search) with Reciprocal Rank Fusion (RRF) for high-precision retrieval [backend/app/services/vector_rag_service.py:115-123]().

For details, see [Vector RAG & Knowledge Base](#5.3).

### 5.4 Graph Context & Knowledge Graph
The Graph Context system performs n-hop traversal of entities and relations. It uses alias expansion to find entities even when referred to by nicknames [backend/app/services/graph_context_service.py:96-120](). It is specifically designed to provide the LLM with a "social map" of the current scene.

For details, see [Graph Context & Knowledge Graph](#5.4).

### 5.5 Fractal Memory
Fractal Memory implements a hierarchical compression strategy (Scenes → Arcs → Sagas) to maintain long-term plot awareness [backend/app/services/fractal_memory_service.py:82-90](). It maintains three windows: **Recent** (high detail), **Mid-term** (summarized stages), and **Long-term** (highly compressed index) [backend/app/tests/test_fractal_memory_service.py:32-42]().

For details, see [Fractal Memory](#5.5).

---

### Context Budgeting & Observability
Each memory subsystem is subject to a strict character budget to prevent prompt overflow. The `build_budget_observability` utility tracks how many items were "dropped" and for what reason (e.g., `prompt_char_budget`, `edge_budget`) [backend/app/services/context_budget_observability.py:48-62]().

| System | Primary Limit Entity | Budget Logic |
| :--- | :--- | :--- |
| **World Book** | `char_limit` | Priority-based truncation [backend/app/services/worldbook_service.py]() |
| **Vector RAG** | `vector_final_max_chunks` | RRF Rank + Reranking [backend/app/services/vector_rag_service.py:52-56]() |
| **Graph** | `max_nodes` / `max_edges` | Hop-limited traversal [backend/app/services/graph_context_service.py:200-206]() |
| **Fractal** | `recent_window_chapters` | Sliding window + compression [backend/app/services/fractal_memory_service.py:36-41]() |

### Code Entity Mapping

```mermaid
classDiagram
    class MemoryRetrievalService {
        +retrieve_memory_context_pack()
    }
    class VectorRagService {
        +query_project()
        +rerank_candidates()
    }
    class GraphContextService {
        +query_graph_context()
        +match_entities()
    }
    class FractalMemoryService {
        +rebuild_fractal_memory()
        +get_fractal_context()
    }
    
    MemoryRetrievalService --> VectorRagService : "fetches chunks"
    MemoryRetrievalService --> GraphContextService : "fetches n-hop graph"
    MemoryRetrievalService --> FractalMemoryService : "fetches compressed history"
```
**Sources:** [backend/app/services/memory_retrieval_service.py:15-23](), [backend/app/services/graph_context_service.py:122-151](), [backend/app/services/fractal_memory_service.py:22-29]()

---

