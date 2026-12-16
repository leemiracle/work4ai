<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 4 Knowledge Graph · fetched 2026-11-13 -->

# Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/cmd_audit.py](mempalace/cli/cmd_audit.py)
- [mempalace/cli/cmd_kg.py](mempalace/cli/cmd_kg.py)
- [mempalace/knowledge_graph.py](mempalace/knowledge_graph.py)
- [mempalace/revisions.py](mempalace/revisions.py)
- [tests/test_kg_import.py](tests/test_kg_import.py)
- [tests/test_kg_normalize.py](tests/test_kg_normalize.py)
- [tests/test_knowledge_graph.py](tests/test_knowledge_graph.py)
- [tests/test_knowledge_graph_extra.py](tests/test_knowledge_graph_extra.py)
- [tests/test_revision_write_failures.py](tests/test_revision_write_failures.py)

</details>



The MemPalace Knowledge Graph (KG) is a temporal entity-relationship store implemented in SQLite [mempalace/knowledge_graph.py:2-15](). It provides a structured relational layer that complements the semantic vector store (ChromaDB). While the vector store excels at similarity search and fuzzy retrieval, the KG tracks precise entities, typed relationships, and exact temporal validity windows [mempalace/knowledge_graph.py:5-9]().

### Core Concepts

*   **Entities**: Nodes representing people, projects, tools, or concepts. Each entity is normalized to ensure consistent keys while preserving display names and metadata [tests/test_knowledge_graph.py:16-50]().
*   **Triples**: Directed edges structured as `Subject -> Predicate -> Object` (e.g., `Max -> does -> swimming`) [mempalace/knowledge_graph.py:21-24]().
*   **Temporal Validity**: Triples support `valid_from` and `valid_to` bounds, enabling point-in-time historical queries via the `as_of` parameter [mempalace/knowledge_graph.py:8-9](), [mempalace/knowledge_graph.py:25-30]().
*   **Source Linking**: Triples record provenance references (`source_file`, `source_drawer_id`, `source_closet`) linking facts back to verbatim memory chunks [tests/test_kg_normalize.py:101-120]().

### System Architecture & Data Flow

The Knowledge Graph runs on a local SQLite database utilizing Write-Ahead Logging (WAL) for concurrency [mempalace/knowledge_graph.py:11-15](). The architecture bridges natural language extractions into relational rows.

**Entity and Triple Resolution Flow**

This diagram maps how natural language inputs are processed through the codebase into the `KnowledgeGraph` storage layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Alice""]
        B[""works at""]
        C[""Acme Corp""]
    end

    subgraph "Code Entity Space (mempalace/knowledge_graph.py)"
        KG[""KnowledgeGraph Class""]
        AT[""add_triple() method""]
    end

    subgraph "SQLite Storage (knowledge_graph.sqlite3)"
        T_ENT[""Table: entities""]
        T_TRIP[""Table: triples""]
    end

    A --> AT
    C --> AT
    B --> AT
    
    AT -->|"INSERT OR REPLACE"| T_ENT
    AT -->|"INSERT (with t_... ID)"| T_TRIP
```
Sources: [mempalace/knowledge_graph.py:20-36](), [tests/test_knowledge_graph.py:100-110]()

### Comparison with Vector Store

The KG and Vector Store work in tandem to support comprehensive memory retrieval.

| Feature | Vector Store (ChromaDB) | Knowledge Graph (SQLite) |
| :--- | :--- | :--- |
| **Data Type** | Unstructured text chunks (Drawers) | Structured Triples (S-P-O) |
| **Search Method** | Semantic similarity (Cosine) | Relational joins & Time filtering |
| **Temporal Logic** | Implicit (metadata timestamps) | Explicit (`valid_from` / `valid_to`) |
| **Best For** | "Find conversations about X" | "Who is the lead on project Y?" |

Sources: [mempalace/knowledge_graph.py:5-15]()

### Ingestion, Revisions & Coordination Bridge

During ingestion, source adapters populate both the vector store and the knowledge graph. When drawers are updated, prior versions are safely preserved via append-only drawer revisions (`drawer_revisions.jsonl`) managed in `mempalace/revisions.py` [mempalace/revisions.py:1-7]().

**Ingestion & Knowledge Graph Bridge**

```mermaid
graph LR
    subgraph "Ingestion & Code Space"
        SA[""SourceAdapter / CLI""]
        REV[""append_drawer_revision()""]
    end

    subgraph "Persistence Layer"
        DB_VEC[("ChromaDB / Vector Store")]
        DB_KG[("knowledge_graph.sqlite3")]
        DB_REV[("drawer_revisions.jsonl")]
    end

    SA -->|"upsert_drawer()"| DB_VEC
    SA -->|"add_triple()"| DB_KG
    SA -->|"supersede / update"| REV
    REV --> DB_REV
    
    DB_KG -.->|"provenance links"| DB_VEC
```
Sources: [mempalace/revisions.py:1-35](), [mempalace/cli/cmd_kg.py:5-25]()

### Child Pages

For detailed implementation and query mechanics, refer to the following sub-pages:

*   **[Schema & Data Model](#4.1)** — SQLite schema (`entities`, `triples`, attributes), index design, temporal validity fields, confidence scores, and canonicalization (`kg_normalize`).
*   **[KnowledgeGraph API & Temporal Queries](#4.2)** — The `KnowledgeGraph` class methods (`add_triple`, `query_entity` with `as_of`, `invalidate`, timeline, stats), revisions, and contradiction detection.
*   **[Palace Graph: Hallways & Tunnels](#4.3)** — `palace_graph.py` and `hallways.py`: graph construction from drawer metadata, BFS traversal, explicit/topic/entity tunnels, and L7 dynamics.

Sources: [mempalace/knowledge_graph.py:1-45](), [mempalace/revisions.py:1-35](), [mempalace/cli/cmd_kg.py:1-35]()

---

