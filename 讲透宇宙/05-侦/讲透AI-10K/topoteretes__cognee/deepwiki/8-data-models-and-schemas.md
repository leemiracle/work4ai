<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 8 Data Models and Schemas · fetched 2026-11-19 -->

# Data Models and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/infrastructure/engine/models/DataPoint.py](cognee/infrastructure/engine/models/DataPoint.py)
- [cognee/modules/chunking/models/DocumentChunk.py](cognee/modules/chunking/models/DocumentChunk.py)
- [cognee/modules/engine/models/Entity.py](cognee/modules/engine/models/Entity.py)
- [cognee/modules/engine/models/EntityType.py](cognee/modules/engine/models/EntityType.py)
- [cognee/modules/pipelines/models/PipelineContext.py](cognee/modules/pipelines/models/PipelineContext.py)
- [cognee/modules/pipelines/operations/run_pipeline.py](cognee/modules/pipelines/operations/run_pipeline.py)
- [cognee/modules/pipelines/operations/run_tasks_base.py](cognee/modules/pipelines/operations/run_tasks_base.py)
- [cognee/modules/pipelines/tasks/task.py](cognee/modules/pipelines/tasks/task.py)
- [cognee/pipelines/__init__.py](cognee/pipelines/__init__.py)
- [cognee/pipelines/types.py](cognee/pipelines/types.py)
- [cognee/shared/CodeGraphEntities.py](cognee/shared/CodeGraphEntities.py)
- [cognee/tasks/graph/extract_graph_and_summarize.py](cognee/tasks/graph/extract_graph_and_summarize.py)
- [cognee/tasks/memify/global_context_index/models.py](cognee/tasks/memify/global_context_index/models.py)
- [cognee/tasks/summarization/models.py](cognee/tasks/summarization/models.py)
- [cognee/tasks/summarization/summarize_text.py](cognee/tasks/summarization/summarize_text.py)
- [cognee/tests/unit/infrastructure/engine/test_identity_fields.py](cognee/tests/unit/infrastructure/engine/test_identity_fields.py)
- [cognee/tests/unit/pipelines/test_simplified_pipelines.py](cognee/tests/unit/pipelines/test_simplified_pipelines.py)

</details>



## Purpose and Scope

This page provides an overview of the core data models, graph entities, and relational schemas used across Cognee's knowledge engine. It introduces the foundational `DataPoint` base model, entity representations, relationship structures, triplet embeddings, relational state, and migration systems.

This is a parent page. For deep technical details, refer to the child pages:
- [Core Data Models](#8.1) — DataPoint model, metadata structure, version tracking, provenance fields, lifecycle methods.
- [Graph Entities and Relationships](#8.2) — Node and Edge models, get_graph_from_model extraction, relationship types, edge properties, chunking models.
- [Triplet Embedding Model](#8.3) — Triplet model, triplet creation from graph edges, relationship-aware embedding, triplet-based search.
- [Relational Schemas](#8.4) — Dataset, Data, DatasetData, User, DatasetDatabase, SessionRecord, PipelineRun models and Alembic schema lockstep.
- [Database Migrations](#8.5) — Alembic migrations, run_migrations startup flow, custom migrations registry/runner, backwards-compatibility tests.

Sources: [cognee/infrastructure/engine/models/DataPoint.py:27-40]()

---

## 8.1 Core Data Models

The foundational building block for all stored entities in Cognee is the `DataPoint` Pydantic model (`cognee.infrastructure.engine.models.DataPoint.DataPoint`) [cognee/infrastructure/engine/models/DataPoint.py:27-28](). It standardizes node attributes, metadata definitions, deterministic ID generation via `identity_fields`, vector indexing fields via `index_fields`, and version tracking [cognee/infrastructure/engine/models/DataPoint.py:36-54](). 

As entities flow through pipelines, Cognee stamps them with provenance properties such as `source_pipeline`, `source_task`, `source_user`, and `topological_rank` via `cognee.modules.pipelines.operations.run_tasks_base._stamp_provenance()` [cognee/modules/pipelines/operations/run_tasks_base.py:33-76]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        DP["DataPoint (cognee/infrastructure/engine/models/DataPoint.py)"]
        META["MetaData (cognee/infrastructure/engine/models/DataPoint.py)"]
        STAMP["_stamp_provenance (cognee/modules/pipelines/operations/run_tasks_base.py)"]
    end

    subgraph "Natural Language Space"
        ID["DeterministicIdentity"]
        VERSION["VersionTracking"]
        PROV["ProvenanceLineage"]
    end

    DP --> META
    DP --> STAMP
    DP --> ID
    DP --> VERSION
    DP --> PROV
```
Sources: [cognee/infrastructure/engine/models/DataPoint.py:27-80](), [cognee/modules/pipelines/operations/run_tasks_base.py:33-76]()

For complete details on metadata structure, versioning, and lifecycle methods, see [Core Data Models](#8.1).

---

## 8.2 Graph Entities and Relationships

Cognee maps rich knowledge structures into graph nodes and edges using specialized subclasses of `DataPoint`. These include semantic concepts (`Entity`, `EntityType`), document fragments (`DocumentChunk`), global context summaries (`GlobalContextSummary`), and code graph representations (`CodeFile`, `FunctionDefinition`, `ClassDefinition`, `ImportStatement`, `CodePart`, `SourceCodeChunk`) [cognee/modules/engine/models/Entity.py:5-21](), [cognee/modules/chunking/models/DocumentChunk.py:10-57](), [cognee/shared/CodeGraphEntities.py:4-57]().

Extraction utilities inspect these models to construct graph topologies with typed edges and properties.

```mermaid
graph TD
    subgraph "Code Entity Space"
        ENTITY["Entity (cognee/modules/engine/models/Entity.py)"]
        CHUNK["DocumentChunk (cognee/modules/chunking/models/DocumentChunk.py)"]
        CODE_FILE["CodeFile (cognee/shared/CodeGraphEntities.py)"]
        FUNC_DEF["FunctionDefinition (cognee/shared/CodeGraphEntities.py)"]
    end

    subgraph "Natural Language Space"
        NODE["GraphNode"]
        EDGE["GraphEdge"]
        MODEL["KnowledgeGraphModel"]
    end

    ENTITY --> NODE
    CHUNK --> NODE
    CODE_FILE --> NODE
    FUNC_DEF --> NODE
    NODE --> EDGE
    EDGE --> MODEL
```
Sources: [cognee/modules/engine/models/Entity.py:5-21](), [cognee/modules/chunking/models/DocumentChunk.py:10-57](), [cognee/shared/CodeGraphEntities.py:4-57]()

For detailed documentation on node/edge models, extraction routines, and chunking models, see [Graph Entities and Relationships](#8.2).

---

## 8.3 Triplet Embedding Model

To support graph-aware retrieval and vector search, Cognee transforms graph relationships into structured triplets. The `Triplet` model captures head nodes, relationship predicates, and tail nodes, enabling relationship-aware embeddings and triplet-based search queries across the vector and graph layers.

For implementation details on triplet creation and scoring, see [Triplet Embedding Model](#8.3).

Sources: [cognee/infrastructure/engine/models/DataPoint.py:27-40]()

---

## 8.4 Relational Schemas

Persistent state, execution runs, datasets, users, and session records are managed via SQLAlchemy relational models and tracked alongside Alembic migration states [cognee/modules/graph/models/Node.py:17-47](), [cognee/modules/graph/models/Edge.py:16-43](). These models ensure multi-tenant isolation, dataset routing, and pipeline run auditing.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SQL_NODE["Node (cognee/modules/graph/models/Node.py)"]
        SQL_EDGE["Edge (cognee/modules/graph/models/Edge.py)"]
    end

    subgraph "Relational Database Space"
        DB_NODE[("nodes_table")]
        DB_EDGE[("edges_table")]
    end

    SQL_NODE --> DB_NODE
    SQL_EDGE --> DB_EDGE
```
Sources: [cognee/modules/graph/models/Node.py:17-47](), [cognee/modules/graph/models/Edge.py:16-43]()

For comprehensive relational model references and schema lockstep guidelines, see [Relational Schemas](#8.4).

---

## 8.5 Database Migrations

Schema evolution is handled through Alembic migrations integrated into the application startup lifecycle via `run_migrations` [cognee/modules/graph/models/Node.py:17-47](). A custom migration registry and runner maintain backwards compatibility and validate schema integrity across database adapters.

For guidance on writing migrations and testing backwards compatibility, see [Database Migrations](#8.5).

Sources: [cognee/modules/graph/models/Node.py:17-47]()

---

