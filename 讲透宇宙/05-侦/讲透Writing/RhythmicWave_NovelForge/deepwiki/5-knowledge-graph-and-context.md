<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 5 Knowledge Graph and Context · fetched 2026-11-12 -->

# Knowledge Graph and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/.env.example
- backend/app/api/endpoints/relation_graph.py
- backend/app/schemas/relation_extract.py
- backend/app/schemas/relation_graph.py
- backend/app/services/relation_graph_service.py

</details>



This section covers how NovelForge tracks named entities and their relationships across a project, and how that accumulated knowledge is surfaced as context during AI generation tasks. The two subsystems involved are the **Relation Graph** (storing and querying entity relationships) and **Context Assembly** (selecting and formatting relationship data for injection into AI prompts).

- For the detailed Relation Graph data model, API, and frontend panel, see [Relation Graph](#5.1).
- For how context is assembled and injected into AI generation requests, see [Context Assembly](#5.2).
- For the `@DSL` syntax that injects card data into prompts, see [Context Injection](#2.4).

---

## Purpose

Long-form fiction accumulates complex networks of relationships between characters, organizations, and locations. NovelForge addresses this in two ways:

1. **Relation Graph** – A persistent, structured store of entity-to-entity relationships, populated automatically during chapter editing (via LLM extraction) or manually via the UI. Each relationship records a type, a stance, addressing terms, and recent event evidence.
2. **Context Assembly** – At generation time, relevant relationships (a "facts subgraph") are queried and formatted as text, then injected alongside the user's prompt so the LLM is aware of the current state of entity relationships.

---

## System Overview

**Diagram: Knowledge Graph subsystem — code-level components**

```mermaid
flowchart TD
    ChapterEditor["ChapterEditor\n(CodeMirrorEditor.vue)"]
    RelationExtract["Relation Extraction\n(LLM structured output\nRelationExtraction schema)"]
    RelationGraphAPI["Relation Graph API\nbackend/app/api/endpoints/relation_graph.py"]
    RelationGraphService["RelationGraphService\nbackend/app/services/relation_graph_service.py"]
    KGProvider["KnowledgeGraphProvider\nbackend/app/services/kg_provider.py"]
    SQLiteBackend["SQLite backend\n(get_provider() → sqlite)"]
    Neo4jBackend["Neo4j backend\n(get_provider() → neo4j)"]
    ContextAssembly["Context Assembly API\n/ai/context/assemble"]
    AIGenerate["AI Generation\n/ai/generate, /ai/generate/continuation"]
    RelationGraphPanel["RelationGraphPanel.vue\n(manual edit / import / export)"]

    ChapterEditor -->|"extract relations on save"| RelationExtract
    RelationExtract -->|"POST /relation-graph/batch/create"| RelationGraphAPI
    RelationGraphPanel -->|"CRUD, batch ops, import/export"| RelationGraphAPI
    RelationGraphAPI --> RelationGraphService
    RelationGraphService --> KGProvider
    KGProvider --> SQLiteBackend
    KGProvider --> Neo4jBackend
    ContextAssembly -->|"queries facts subgraph"| KGProvider
    ContextAssembly -->|"returns formatted context"| AIGenerate
```

Sources: [backend/app/api/endpoints/relation_graph.py:1-118](), [backend/app/services/relation_graph_service.py:1-40](), [backend/.env.example:1-27]()

---

## Provider Abstraction

The backend decouples relation storage from the storage engine via the `KnowledgeGraphProvider` interface in `backend/app/services/kg_provider.py`. The active provider is selected at startup from the `KNOWLEDGE_GRAPH_PROVIDER` environment variable.

| Value | Backend | Notes |
|---|---|---|
| `sqlite` | SQLite via SQLModel | Default; uses the same DB file as the rest of the app |
| `neo4j` | Neo4j graph database | Requires `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` |

The factory function `get_provider()` returns the appropriate implementation. `RelationGraphService` accepts an optional `graph_provider` argument; if omitted, it calls `get_provider()` automatically ([backend/app/services/relation_graph_service.py:36-38]()).

---

## Relation Data Model

**Diagram: Core relation schemas and their fields**

```mermaid
erDiagram
    RelationItem {
        string a "Entity A name"
        string b "Entity B name"
        RelationKind kind "Relation type (Chinese literal)"
        string description "Free-text description"
        string a_to_b_addressing "How A addresses B"
        string b_to_a_addressing "How B addresses A"
        list recent_dialogues "Recent dialogue snippets"
        list recent_event_summaries "RecentEventSummary list"
        RelationStance stance "友好 / 中立 / 敌意"
    }
    RecentEventSummary {
        string summary "One-sentence event summary"
        int volume_number "Volume (optional)"
        int chapter_number "Chapter (optional)"
    }
    RelationItem ||--o{ RecentEventSummary : "recent_event_summaries"
    RelationGraphRecord {
        string source
        string target
        string kind_en "English key"
        RelationKind kind_cn "Chinese label"
        string fact "Fact description"
        string a_to_b_addressing
        string b_to_a_addressing
        list recent_dialogues
        list recent_event_summaries
        RelationStance stance
        string updated_at
    }
```

Sources: [backend/app/schemas/relation_extract.py:53-75](), [backend/app/schemas/relation_graph.py:40-52]()

### Relation Kinds

`RelationKind` is a string literal type defined in [backend/app/schemas/relation_extract.py:9-18](). All kinds are stored and exposed via a bilingual mapping (`CN_TO_EN_KIND` / `EN_TO_CN_KIND`).

| Category | Chinese Labels | English Keys |
|---|---|---|
| Character–Character | 同盟, 队友, 同门, 敌对, 亲属, 师徒, 对手, 伙伴, 上级, 下属, 指导 | ally, team, fellow, enemy, family, mentor, rival, partner, superior, subordinate, guide |
| Character–Organization | 隶属, 成员, 领导, 创立 | member_of, member, lead, found |
| Organization–Location | 控制, 位于 | control, locate_in |
| General | 影响, 克制, 关于, 其他 | influence, counter, about, other |

Sources: [backend/app/schemas/relation_extract.py:23-50]()

### Relation Stances

`RelationStance` is one of three values: `友好` (friendly), `中立` (neutral), `敌意` (hostile). Stances can be set per relation and used as a filter in queries.

Sources: [backend/app/schemas/relation_extract.py:19-20]()

---

## Relation Graph Service Layer

`RelationGraphService` ([backend/app/services/relation_graph_service.py:35-319]()) is the single service class that mediates between API endpoints and the storage provider. It handles:

- **Kind resolution** – `_resolve_kind_en` and `_resolve_kind_cn` translate between Chinese and English kind labels, accepting either form as input.
- **Provider normalization** – `_to_provider_relation` converts `RelationGraphInput` into a flat dict the provider can store.
- **Record hydration** – `_to_record` maps provider dict rows back to typed `RelationGraphRecord` Pydantic objects.
- **Import/Export** – JSON and CSV formats are both supported; import tracks created-vs-updated counts per row.

**Diagram: RelationGraphService operation flow**

```mermaid
sequenceDiagram
    participant API as "relation_graph.py\n(FastAPI router)"
    participant SVC as "RelationGraphService"
    participant KGP as "KnowledgeGraphProvider"
    participant DB as "SQLite / Neo4j"

    API->>SVC: "upsert_relation(req)"
    SVC->>SVC: "_resolve_kind_en(relation)"
    SVC->>SVC: "_to_provider_relation(relation)"
    SVC->>KGP: "upsert_relation(project_id, payload)"
    KGP->>DB: "INSERT OR REPLACE ..."
    DB-->>KGP: "row dict"
    KGP-->>SVC: "row dict"
    SVC->>SVC: "_to_record(row)"
    SVC-->>API: "RelationGraphRecord"
```

Sources: [backend/app/services/relation_graph_service.py:49-118]()

---

## API Endpoints

All endpoints are mounted under a shared router in [backend/app/api/endpoints/relation_graph.py:1-118]().

| Method | Path | Schema In | Schema Out | Notes |
|---|---|---|---|---|
| GET | `/meta` | — | `RelationGraphMetaResponse` | All kind options and stance values |
| POST | `/list` | `RelationGraphListRequest` | `RelationGraphListResponse` | Paginated; filters by keyword, kinds, stances |
| POST | `/upsert` | `RelationGraphUpsertRequest` | `RelationGraphRecord` | Create or update single relation |
| POST | `/delete` | `RelationGraphDeleteRequest` | `RelationGraphWriteResponse` | Delete by (source, target, kind_en) |
| POST | `/batch/delete` | `RelationGraphBatchDeleteRequest` | `RelationGraphWriteResponse` | Delete multiple relations |
| POST | `/batch/update-kind` | `RelationGraphBatchUpdateKindRequest` | `RelationGraphWriteResponse` | Re-categorize selected relations |
| POST | `/batch/update-stance` | `RelationGraphBatchUpdateStanceRequest` | `RelationGraphWriteResponse` | Update stance on selected relations |
| POST | `/batch/append-events` | `RelationGraphBatchAppendEventsRequest` | `RelationGraphWriteResponse` | Append `RecentEventSummary` items |
| POST | `/batch/create` | `RelationGraphBatchCreateRequest` | `RelationGraphWriteResponse` | Bulk upsert |
| POST | `/export` | `RelationGraphExportRequest` | `RelationGraphExportResponse` | JSON or CSV download |
| POST | `/import` | `RelationGraphImportRequest` | `RelationGraphImportResponse` | JSON or CSV upload |

A relation is uniquely identified by the triple `(source, target, kind_en)`, represented by `RelationGraphKey`.

Sources: [backend/app/api/endpoints/relation_graph.py:35-117](), [backend/app/schemas/relation_graph.py:19-22]()

---

## How Relations Enter the Graph

Relations can be created via two paths:

1. **Automatic extraction** — The Chapter Editor ([`CodeMirrorEditor.vue`]) calls the backend after a chapter is saved. The LLM uses the `RelationExtraction` schema ([backend/app/schemas/relation_extract.py:74-75]()) to produce a structured list of `RelationItem` objects. The frontend then calls `POST /relation-graph/batch/create` to persist them.

2. **Manual entry** — The `RelationGraphPanel` frontend component provides a table UI for creating, editing, deleting, and reclassifying relations, as well as import/export.

---

## Relation to Context Assembly

Once relations are stored, the Context Assembly subsystem (see [Context Assembly](#5.2)) constructs a "facts subgraph" for a set of named participants (e.g., the characters in a scene). The assembled facts text is then appended to the AI prompt body before invoking the LLM, providing the model with a structured summary of who the entities are and how they relate to each other at the current point in the story.

```mermaid
flowchart LR
    Participants["Selected participants\n(character names)"]
    ContextPanel["ContextPanel.vue\n(UI: select participants,\nvolume/chapter filter)"]
    AssembleAPI["POST /ai/context/assemble\n(assembleContext backend)"]
    KGProvider["KnowledgeGraphProvider\n(facts subgraph query)"]
    FormattedFacts["Formatted facts text\n(injected into prompt)"]
    AIEndpoint["POST /ai/generate/continuation"]

    ContextPanel -->|"participant list"| AssembleAPI
    AssembleAPI -->|"query relations among participants"| KGProvider
    KGProvider -->|"RelationGraphRecord list"| AssembleAPI
    AssembleAPI -->|"formatted context string"| FormattedFacts
    FormattedFacts --> AIEndpoint
```

Sources: [backend/app/services/relation_graph_service.py:103-113]()

---

## Configuration Reference

The relevant environment variables are set in [backend/.env.example:1-27]():

| Variable | Default | Description |
|---|---|---|
| `KNOWLEDGE_GRAPH_PROVIDER` | `sqlite` | Storage backend: `sqlite` or `neo4j` |
| `NEO4J_URI` | `neo4j://127.0.0.1:7687` | Neo4j connection URI (neo4j only) |
| `NEO4J_USER` | `neo4j` | Neo4j username (neo4j only) |
| `NEO4J_PASSWORD` | — | Neo4j password (neo4j only) |

---

