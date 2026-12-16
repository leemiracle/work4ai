<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 8 Data Persistence Layer · fetched 2026-11-16 -->

# Data Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/core/RAGDocumentInfo.java](src/main/java/ghidrassist/core/RAGDocumentInfo.java)
- [src/main/java/ghidrassist/core/RAGEngine.java](src/main/java/ghidrassist/core/RAGEngine.java)
- [src/main/java/ghidrassist/core/SearchResult.java](src/main/java/ghidrassist/core/SearchResult.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/services/RAGManagementService.java](src/main/java/ghidrassist/services/RAGManagementService.java)
- [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java](src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java)

</details>



The Data Persistence Layer in GhidrAssist provides a robust storage architecture for program analysis, chat history, Graph-RAG metadata, and external document indexing. It manages two primary SQLite databases and a Lucene-based search index, coordinated by a versioned migration framework to ensure schema stability across updates.

### Storage Architecture Overview

GhidrAssist separates data into three distinct storage systems based on the nature of the data and the required access patterns:

1.  **AnalysisDB (SQLite):** The primary repository for program-specific metadata, including the Binary Knowledge Graph, function summaries, security analysis, and chat history.
2.  **RLHFDatabase (SQLite):** A specialized database for Reinforcement Learning from Human Feedback (RLHF), storing user ratings and feedback on LLM-generated content.
3.  **Lucene RAG Index:** A filesystem-based index for external documentation (PDFs, text files, etc.), supporting hybrid keyword and semantic search.

#### System Persistence Mapping

The following diagram illustrates how GhidrAssist maps logical code entities to physical storage structures.

**Entity to Storage Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["Program / Binary"]
        B["Function (Address)"]
        C["Decompiled Code"]
    end

    subgraph "Persistence Layer (AnalysisDB)"
        D[("graph_nodes")]
        E[("graph_edges")]
        F[("GHAnalysis")]
        G[("node_fts")]
    end

    subgraph "Search Space (Lucene)"
        H[("RAGEngine Index")]
    end

    A -- "binary_id" --> D
    B -- "address" --> D
    C -- "decompiled_code" --> D
    D -- "FTS5 Virtual Table" --> G
    A -- "program_hash" --> F
    
    I["External Docs"] -- "ingestDocuments" --> H
```
**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:61-125](), [src/main/java/ghidrassist/core/RAGEngine.java:139-170]()

---

### AnalysisDB & RLHFDatabase

The `AnalysisDB` class is the central manager for the SQLite connection. It handles the lifecycle of the database file, which defaults to `ghidrassist_analysis.db` [src/main/java/ghidrassist/AnalysisDB.java:27](). 

*   **AnalysisDB:** Contains tables for `graph_nodes`, `graph_edges`, and `graph_communities` to support Graph-RAG operations [src/main/java/ghidrassist/AnalysisDB.java:62-117](). It also stores chat sessions and messages for persistence across Ghidra restarts.
*   **RLHFDatabase:** Separated to track user feedback (thumbs up/down) on specific LLM responses, allowing for future fine-tuning or prompt optimization.

For detailed schema definitions and table operations, see **[AnalysisDB Schema & Operations](#8.1)**.

**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:25-59]()

---

### Schema Migration Framework

GhidrAssist uses a structured migration framework to evolve the database schema without data loss. The `SchemaMigrationRunner` orchestrates this process by detecting the current version via `PRAGMA user_version` and applying a sequence of `SchemaMigration` implementations [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:18-51]().

**Migration Workflow**
```mermaid
sequenceDiagram
    participant DB as AnalysisDB
    participant SMR as SchemaMigrationRunner
    participant SVD as SchemaVersionDetector
    participant SM as SchemaMigration (V1-V13)

    DB->>SMR: runMigrations()
    SMR->>SVD: detectVersion()
    SVD-->>SMR: currentVersion (e.g., V9)
    SMR->>SM: migrate(connection) for V10+
    Note over SM: ALTER TABLE graph_nodes...
    SM-->>SMR: success
    SMR->>SVD: setUserVersion(10)
    SMR-->>DB: migrations complete
```
**Sources:** [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:59-80](), [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:45-54]()

Key features of the migration framework include:
*   **Fingerprinting:** If `user_version` is missing, the `SchemaVersionDetector` identifies the version by checking for the existence of specific columns (e.g., `network_apis` or `user_edited`) [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:91-126]().
*   **Recovery Strategy:** Failed migrations trigger a "backup-and-recreate" strategy where affected tables are renamed with a `_bak` suffix before attempting a fresh schema application [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:127-154]().

For the complete history of schema changes (V1–V13), see **[Schema Migration Framework](#8.2)**.

---

### Lucene RAG Index

The `RAGEngine` manages a separate persistence layer for non-code documentation using Apache Lucene. Unlike the SQLite-based Graph-RAG, this system focuses on unstructured text ingestion and retrieval.

| Component | Responsibility |
| :--- | :--- |
| **IndexWriter** | Handles document ingestion and `FSDirectory` management [src/main/java/ghidrassist/core/RAGEngine.java:61-66](). |
| **Embedding Cache** | Stores `double[]` vectors in a Guava cache to accelerate semantic search [src/main/java/ghidrassist/core/RAGEngine.java:35-38](). |
| **Hybrid Search** | Combines BM25 (keyword) and Vector (semantic) scores for retrieval [src/main/java/ghidrassist/services/RAGManagementService.java:91-93](). |

Documents are processed into chunks, and their embeddings are serialized into `StoredField` entries within the Lucene index to ensure persistence across sessions [src/main/java/ghidrassist/core/RAGEngine.java:161-172]().

For details on the search pipeline and document management, see **[Chat Persistence & Transcript System](#8.3)**.

**Sources:** [src/main/java/ghidrassist/core/RAGEngine.java:28-46](), [src/main/java/ghidrassist/services/RAGManagementService.java:17-30]()

---

