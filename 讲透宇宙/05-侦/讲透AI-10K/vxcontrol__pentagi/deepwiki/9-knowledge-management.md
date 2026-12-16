<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 9 Knowledge Management · fetched 2026-11-19 -->

# Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/database/knowledge.sql.go](backend/pkg/database/knowledge.sql.go)
- [backend/pkg/database/knowledge/knowledge.go](backend/pkg/database/knowledge/knowledge.go)
- [backend/pkg/database/knowledge/knowledge_test.go](backend/pkg/database/knowledge/knowledge_test.go)
- [backend/pkg/graph/context_test.go](backend/pkg/graph/context_test.go)
- [backend/pkg/graph/schema.resolvers_test.go](backend/pkg/graph/schema.resolvers_test.go)
- [backend/pkg/server/services/knowledge_test.go](backend/pkg/server/services/knowledge_test.go)
- [backend/sqlc/models/knowledge.sql](backend/sqlc/models/knowledge.sql)

</details>



This document provides a high-level overview of PentAGI's knowledge management systems, which empower AI agents to store, retrieve, and leverage persistent institutional memory across penetration testing engagements. The platform implements two complementary systems: **pgvector-backed vector stores** for semantic search of reusable artifacts (guides, code snippets, and technical answers), and **Graphiti knowledge graphs** for episodic and temporal memory of execution traces.

For details on how agents invoke these capabilities during execution, see [Agent Execution & Tool Calling](#7.2). For more on the tool execution layer, see [Tools Framework](#8).

---

## System Architecture

PentAGI coordinates knowledge persistence through a central interface defined as `KnowledgeStore` [backend/pkg/database/knowledge/knowledge.go:37-54](), backed by PostgreSQL tables such as `langchain_pg_embedding` [backend/sqlc/models/knowledge.sql:7-10](). The system separates long-term semantic knowledge from short-term episodic memory, ensuring agents can share learnings globally or scope them to specific users and flows.

### Diagram: Knowledge Store Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        A["AdminDocumentFilter"]
        B["UserScopedQuery"]
        C["VectorSimilaritySearch"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        D["knowledgeStore (*knowledgeStore)"]
        E["NewKnowledgeStore(db, store, embedder, newKnp, maxBytes)"]
        F["SearchKnowledgeDocuments(ctx, arg)"]
        G["langchain_pg_embedding"]
    end

    A --> D
    B --> D
    C --> F
    D --> E
    F --> G
```
**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-95](), [backend/sqlc/models/knowledge.sql:105-124]()

---

## Vector Store & Embeddings

PentAGI uses PostgreSQL with `pgvector` for vector storage and semantic similarity search. The `knowledgeStore` implementation computes embeddings via configured `embeddings.Embedder` instances and queries the database using cosine distance operators [backend/pkg/database/knowledge/knowledge.go:56-62](). Documents are categorized using a `doc_type` field stored inside the metadata JSON column (`cmetadata`) [backend/pkg/database/knowledge/knowledge.go:96-114]().

For deep technical documentation, including embedding generation, document storage strategies, and metadata filtering, see [Vector Store & Embeddings](#9.1).

### Diagram: Agent Tool Execution to Vector Store Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        NL1["SearchGuideTool"]
        NL2["StoreCodeTool"]
        NL3["SearchAnswerTool"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        CE1["database/knowledge.KnowledgeStore"]
        CE2["database.InsertKnowledgeDocumentParams"]
        CE3["langchain_pg_embedding"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE1
    CE1 --> CE3
    CE2 --> CE3
```
**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-54](), [backend/sqlc/models/knowledge.sql:120-137]()

---

## Memory Tools & Document Types

Agents interact with the semantic memory system via specialized tools (`guide`, `code`, `search`, and `memory`) [backend/pkg/database/knowledge/knowledge.go:96-114](). These tools enforce strict metadata schemas, categorize content by `doc_type`, and perform automatic content anonymization before saving artifacts to the database. The frontend provides a dedicated management UI enabling users to inspect, filter, rename, and delete knowledge documents.

For full details on tool categorization, CRUD APIs, anonymization pipelines, and UI integration, see [Memory Tools & Document Types](#9.2).

**Sources:** [backend/pkg/database/knowledge/knowledge.go:96-114](), [backend/sqlc/models/knowledge.sql:24-34]()

---

## Graphiti Knowledge Graph

In addition to vector-based semantic search, PentAGI integrates **Graphiti** with Neo4j to maintain a temporal knowledge graph. This subsystem records episodic memory, tracking agent reasoning chains, tool execution outcomes, and entity relationships across dynamic penetration testing tasks.

For comprehensive documentation on Graphiti integration, Neo4j configuration, and temporal search patterns (`EpisodeContextSearch`, `SuccessfulToolsSearch`, etc.), see [Graphiti Knowledge Graph](#9.3).

**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-54]()

---

