<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · extra page Explorer Backend API & Routes · fetched 2026-11-19 -->

# Explorer Backend API & Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/explorer/app.py](semantica/explorer/app.py)
- [semantica/explorer/routes/ontology.py](semantica/explorer/routes/ontology.py)
- [semantica/explorer/session.py](semantica/explorer/session.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/ingest/tableau_ingestor.py](semantica/ingest/tableau_ingestor.py)
- [semantica/provenance/__init__.py](semantica/provenance/__init__.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/provenance/test_manager.py](tests/provenance/test_manager.py)
- [tests/test_bigquery_ingestor.py](tests/test_bigquery_ingestor.py)
- [tests/test_issue_1513_slim_core.py](tests/test_issue_1513_slim_core.py)
- [tests/test_pyproject_extras.py](tests/test_pyproject_extras.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



## Purpose and Scope
This page documents the Semantica Knowledge Explorer backend API, detailing its comprehensive FastAPI implementation. It covers the primary application factory method `create_app()`, the thread-safe session wrapper `GraphSession`, request-scoped FastAPI dependencies for handling authentication and resource injection, core Pydantic data schemas, real-time WebSocket communication infrastructure, and all backend route modules. These modules include ontology management (SHACL Studio with SSRF/DNS pinning defenses and alignment), read-only SPARQL querying, audit provenance, authentication controls, enrichment pipelines, and temporal graph analytics.

Sources: [semantica/explorer/app.py:62-131](), [semantica/explorer/session.py:40-208]()

---

## 1. Application Factory: `create_app()`

The Explorer backend instance is constructed via the asynchronous factory function `create_app()` in `semantica/explorer/app.py` [semantica/explorer/app.py:62-131]().

### Key Responsibilities
- Reads environment settings through `_read_explorer_settings()`, extracting CORS allowed origins, FalkorDB connection parameters, and provenance SQLite database paths [semantica/explorer/app.py:37-57]().
- Instantiates or accepts an existing `GraphSession` instance wrapping the live `ContextGraph` [semantica/explorer/app.py:87-93](), [semantica/context/context_graph]().
- Integrates optional `AgentMemory` instances to support the memory workspace [semantica/explorer/app.py:63-73]().
- Configures FastAPI metadata, lifespan context managers, and exception handlers for standard python exceptions (`KeyError`, `ValueError`, `HTTPException`) [semantica/explorer/app.py:148-167]().
- Initializes application state components including the WebSocket connection manager (`ConnectionManager`), markdown resource registry (`MarkdownResourceRegistry`), and mutation bridge (`install_mutation_bridge`) [semantica/explorer/app.py:116-121]().

```mermaid
graph TD
    A["create_app"] --> B["_read_explorer_settings"]
    B --> C["GraphSession"]
    C --> D["MarkdownResourceRegistry"]
    D --> E["FastAPI"]
    E --> F["CORSMiddleware"]
    E --> G["LifespanContext"]
    G --> H["app_state_session"]
    G --> I["app_state_ws_manager"]
    G --> J["install_mutation_bridge"]
    E --> K["RouterRegistration"]
```
Sources: [semantica/explorer/app.py:26-167]()

### Configuration Environment Variables
- `ALLOWED_ORIGINS` / `EXPLORER_CORS_ORIGINS`: Allowed origins list for cross-origin resource sharing [semantica/explorer/app.py:38-42]().
- `FALKORDB_HOST` / `FALKORDB_PORT`: Target FalkorDB server parameters [semantica/explorer/app.py:54-55]().
- `SEMANTICA_API_KEY`: Expected API token for authentication [semantica/explorer/app.py:108-109]().
- `SEMANTICA_ALLOW_ANONYMOUS`: Flag enabling unauthenticated access when set to `true` [semantica/explorer/app.py:102-107]().

Sources: [semantica/explorer/app.py:26-158]()

---

## 2. Session Management: `GraphSession`

`GraphSession`, implemented in `semantica/explorer/session.py`, provides a thread-safe wrapper around a loaded `ContextGraph` [semantica/explorer/session.py:40-52](). It uses a reentrant lock (`threading.RLock()`) to coordinate concurrent operations across async route handlers.

### Core Components & Lazy Analytics
- **Graph & Search Index**: Stores the core `ContextGraph` instance alongside a `GraphSearchIndex` for performant text and attribute searches [semantica/explorer/session.py:48-51]().
- **Analytics Subsystems**: Lazily loads graph analysis engines:
  - `CentralityCalculator` for PageRank and degree analysis [semantica/explorer/session.py:135-139]().
  - `CommunityDetector` for graph partitioning [semantica/explorer/session.py:141-146]().
  - `ConnectivityAnalyzer`, `PathFinder`, `NodeEmbedder`, `SimilarityCalculator`, and `LinkPredictor` [semantica/explorer/session.py:149-182]().
  - `GraphValidator` for structural consistency checks [semantica/explorer/session.py:194-198]().
- **Provenance Integration**: Manages lineage tracking via `ProvenanceManager` [semantica/explorer/session.py:200-208]().

```mermaid
graph TD
    GS["GraphSession"]
    CG["ContextGraph"]
    SI["GraphSearchIndex"]
    PM["ProvenanceManager"]
    CC["CentralityCalculator"]
    CD["CommunityDetector"]
    CA["ConnectivityAnalyzer"]
    PF["PathFinder"]
    NE["NodeEmbedder"]
    SC["SimilarityCalculator"]
    LP["LinkPredictor"]
    GV["GraphValidator"]

    GS --> CG
    GS --> SI
    GS --> PM
    GS --> CC
    GS --> CD
    GS --> CA
    GS --> PF
    GS --> NE
    GS --> SC
    GS --> LP
    GS --> GV
```
Sources: [semantica/explorer/session.py:40-208]()

---

## 3. Dependencies, Authentication & Security

- **Session Injection**: `get_session()` provides request-scoped access to the active `GraphSession` [semantica/explorer/dependencies.py]().
- **Authentication**: `require_auth()` validates incoming `X-API-Key` or `Authorization` headers against `SEMANTICA_API_KEY`, unless bypassed by `SEMANTICA_ALLOW_ANONYMOUS=true` [semantica/explorer/app.py:102-116](), [semantica/explorer/dependencies.py]().
- **SSRF Defenses**: Ontology loading utilities validate target URLs and IP addresses to prevent local network scanning and DNS rebinding attacks [semantica/explorer/routes/ontology.py:5-14]().
- **Payload & Size Limits**: Import files are capped at `50 MB` (`_IMPORT_MAX_BYTES`) [semantica/explorer/routes/export_import.py:21-21](), and SHACL validation payloads are restricted by byte and triple constraints [semantica/explorer/routes/ontology.py:136-141]().
- **Header Injection Mitigations**: Filenames for provenance downloads are sanitized via `_safe_content_disposition_filename()` to neutralize CRLF injection vectors [semantica/explorer/routes/provenance.py:31-40]().

Sources: [semantica/explorer/dependencies.py](), [semantica/explorer/routes/ontology.py:5-14](), [semantica/explorer/routes/export_import.py:21-84](), [semantica/explorer/routes/provenance.py:31-40]()

---

## 4. Shared Schemas (Pydantic)

Data contracts for request validation and response serialization are defined in `semantica/explorer/schemas.py` [semantica/explorer/schemas.py:1-222]().

| Schema Name | Description |
| :--- | :--- |
| `NodeResponse` | Knowledge graph node representation with ID, type, content, properties, and valid time ranges [semantica/explorer/schemas.py:11-18](). |
| `EdgeResponse` | Directed graph edge with weight, family ID, type, and temporal attributes [semantica/explorer/schemas.py:20-30](). |
| `NodeListResponse` | Paginated collection of nodes containing cursors and totals [semantica/explorer/schemas.py:32-38](). |
| `DecisionResponse` | Decision entity schema with epoch-to-ISO8601 timestamp normalization [semantica/explorer/schemas.py:132-171](). |
| `EnrichExtractRequest` | Text extraction payload with strict maximum character length [semantica/explorer/schemas.py:196-200](). |
| `LinkPredictionRequest` | Parameters for missing link estimation queries [semantica/explorer/schemas.py:207-212](). |

Sources: [semantica/explorer/schemas.py:1-222]()

---

## 5. Real-Time WebSocket Infrastructure

Real-time notification of graph mutations is handled via WebSockets (`ConnectionManager`) and installed through `install_graph_updates_websocket()` in `semantica/explorer/ws.py` [semantica/explorer/ws.py:1-134](). It broadcasts node and edge changes instantly to connected clients without requiring polling loops [semantica/explorer/app.py:23-23]().

Sources: [semantica/explorer/ws.py:1-134](), [semantica/explorer/app.py:23-23]()

---

## 6. Core API Route Modules

### 6.1 Graph Routes (`graph.py`)
- Prefix: `/api/graph` [semantica/explorer/routes/graph.py:35-35]()
- Endpoints provide node and edge search, cursor pagination (`paginate_nodes()`, `paginate_edges()`), exact lookups, neighborhood expansion, and BFS/Dijkstra pathfinding enriched with distance banding and bottleneck detection [semantica/explorer/routes/graph.py:102-208]().

Sources: [semantica/explorer/routes/graph.py:1-645]()

### 6.2 Decisions and Reasoning (`decisions.py`)
- Manages decision record persistence, scenario tracking, outcome logging, and causal chain analysis [semantica/explorer/routes/decisions.py]().

Sources: [semantica/explorer/routes/decisions.py]()

### 6.3 Temporal Analytics (`temporal.py`)
- Prefix: `/api/temporal` [semantica/explorer/routes/temporal.py:25-25]()
- Exposes historical graph snapshots, temporal diff computations (`TemporalDiffResponse`), and pattern detection over time ranges [semantica/explorer/routes/temporal.py:1-183](), [semantica/explorer/schemas.py:185-190]().

Sources: [semantica/explorer/routes/temporal.py:1-183]()

### 6.4 Enrichment & Reasoning (`enrich.py`)
- Prefix: `/api/enrich` [semantica/explorer/routes/enrich.py:28-28]()
- Implements semantic extraction, link prediction (`predict_links`), node deduplication, and fallback Datalog rule reasoning [semantica/explorer/routes/enrich.py:32-188](). Bounded by strict node/edge caps (`_LINK_PREDICTION_MAX_NODES = 10_000`) for resource protection [semantica/explorer/routes/enrich.py:45-46]().

Sources: [semantica/explorer/routes/enrich.py:1-438]()

### 6.5 Analytics (`analytics.py`)
- Computes graph-wide network metrics, centrality scores, and connectivity analyses.

Sources: [semantica/explorer/routes/analytics.py]()

### 6.6 Annotations (`annotations.py`)
- Attaches custom metadata, comments, and tags to graph elements.

Sources: [semantica/explorer/routes/annotations.py]()

### 6.7 Export & Import (`export_import.py`)
- Handles CSV and JSON dataset imports up to `50 MB`, sanitized against header injection attacks (`_sanitize_import_node_id`) [semantica/explorer/routes/export_import.py:21-51](), alongside structured export endpoints.

Sources: [semantica/explorer/routes/export_import.py:1-430]()

### 6.8 Ontology Hub: SHACL Studio & SSRF Pinning (`ontology.py`)
- Prefix: `/api/ontology` [semantica/explorer/routes/ontology.py:33-33]()
- Core features include ontology registry browsing, format autodetection, SSRF IP-pinning checks, and SHACL constraint validation restricted by concurrency semaphores (`_MAX_SHACL_CONCURRENCY = 4`), timeouts (`15.0s`), and size caps (`256 KB`) [semantica/explorer/routes/ontology.py:5-168]().

```mermaid
graph TD
    REQ["LoadOntologyURLorUpload"]
    ROUTE["POST_api_ontology_load"]
    SSRF["SSRFIGuard"]
    PARSE["_safe_parse_rdf"]
    SESSION["GraphSession"]
    SHACL["SHACLValidationEngine"]

    REQ --> ROUTE
    ROUTE --> SSRF
    SSRF --> PARSE
    PARSE --> SESSION
    SESSION --> SHACL
```
Sources: [semantica/explorer/routes/ontology.py:1-213]()

### 6.9 Provenance & Audit Lineage (`provenance.py`)
- Prefix: `/api/provenance` [semantica/explorer/routes/provenance.py:21-21]()
- Serves lineage graphs and audit reports, classifying entities into swimlane groups (`Entity`, `Agent`, `Activity`) via `_classify_prov()` and sanitizing export filenames [semantica/explorer/routes/provenance.py:31-51]().

Sources: [semantica/explorer/routes/provenance.py:1-363]()

### 6.10 SPARQL Read-Only Query Engine (`sparql.py`)
- Prefix: `/api/sparql` [semantica/explorer/routes/sparql.py:31-31]()
- Implements an in-memory `rdflib` SPARQL query engine enforcing strict read-only semantics (`_ALLOWED_QUERY_TYPES`, `_FORBIDDEN_KEYWORDS`), stripping comments and prefix declarations, and capping graph size to prevent memory exhaustion [semantica/explorer/routes/sparql.py:33-140]().

Sources: [semantica/explorer/routes/sparql.py:1-310]()

### 6.11 Vocabulary & SKOS Management (`vocabulary.py`)
- Provides SKOS concept scheme management, hierarchy browsing, and vocabulary alignment tools.

Sources: [semantica/explorer/routes/vocabulary.py]()

---

## 7. Natural Language & User Interactions Mapped to Backend Code Entities

```mermaid
graph TD
    User["UserInteraction"]
    TextInput["SemanticExtractionInput"]
    OntologyLoad["OntologyLoadRequest"]
    GraphQuery["GraphQueryAction"]
    SPARQLQuery["SPARQLQueryExecution"]
    ProvenanceView["ProvenanceLineageRequest"]
    LiveUpdates["WebSocketRealtimeFeed"]
    DecisionMgmt["DecisionIntelligenceRequest"]

    subgraph CodeEntitySpace["Explorer Backend Code Entities"]
        CG["ContextGraph"]
        GS["GraphSession"]
        API_APP["create_app"]
        DEP["require_auth"]
        SCHEMAS["PydanticSchemas"]
        WS["ConnectionManager"]
        ONT["ontology_router"]
        GRAPH["graph_router"]
        SPARQL["sparql_router"]
        PROV["provenance_router"]
        ENRICH["enrich_router"]
        DECISIONS["decisions_router"]
        TEMPORAL["temporal_router"]

        User --> TextInput
        User --> OntologyLoad
        User --> GraphQuery
        User --> SPARQLQuery
        User --> ProvenanceView
        User --> LiveUpdates
        User --> DecisionMgmt

        TextInput --> ENRICH
        OntologyLoad --> ONT
        GraphQuery --> GRAPH
        SPARQLQuery --> SPARQL
        ProvenanceView --> PROV
        LiveUpdates --> WS
        DecisionMgmt --> DECISIONS

        ONT --> GS
        GRAPH --> GS
        SPARQL --> GS
        PROV --> GS
        ENRICH --> GS
        DECISIONS --> GS
        TEMPORAL --> GS

        GS --> CG
        API_APP --> WS
        API_APP --> DEP
    end
```
Sources: [semantica/explorer/app.py:1-167](), [semantica/explorer/session.py:1-208](), [semantica/explorer/routes/ontology.py:1-213](), [semantica/explorer/routes/graph.py:1-35](), [semantica/explorer/routes/sparql.py:1-31](), [semantica/explorer/routes/provenance.py:1-21]()

---

## 8. Advanced Power-User Workflows & Code Entity Mapping

```mermaid
graph TD
    PowerUser["PowerUserOperation"]
    BatchImport["MultipartFileUpload"]
    SHACLValidate["SHACLValidationStudio"]
    LinkPredict["LinkPredictionQuery"]
    TemporalDiff["TemporalSnapshotDiff"]

    subgraph PowerUserCodeSpace["Advanced Router & Session Code Entities"]
        IMPORT_ROUTE["export_import_router"]
        ONT_ROUTE["ontology_router"]
        ENRICH_ROUTE["enrich_router"]
        TEMP_ROUTE["temporal_router"]
        GS_SESSION["GraphSession"]
        PROV_MGR["ProvenanceManager"]

        PowerUser --> BatchImport
        PowerUser --> SHACLValidate
        PowerUser --> LinkPredict
        PowerUser --> TemporalDiff

        BatchImport --> IMPORT_ROUTE
        SHACLValidate --> ONT_ROUTE
        LinkPredict --> ENRICH_ROUTE
        TemporalDiff --> TEMP_ROUTE

        IMPORT_ROUTE --> GS_SESSION
        ONT_ROUTE --> GS_SESSION
        ENRICH_ROUTE --> GS_SESSION
        TEMP_ROUTE --> GS_SESSION
        GS_SESSION --> PROV_MGR
    end
```
Sources: [semantica/explorer/routes/export_import.py:1-65](), [semantica/explorer/routes/ontology.py:133-168](), [semantica/explorer/routes/enrich.py:32-48](), [semantica/explorer/routes/temporal.py:1-183](), [semantica/explorer/session.py:40-198]()

---

## Conclusion
The Semantica Explorer Backend API provides a robust, secure FastAPI application exposing the full knowledge graph and intelligence capabilities. Through the `create_app()` factory, thread-safe `GraphSession`, modular routers, and robust security guardrails (SSRF, SHACL bounds, SPARQL query filtering), the backend delivers a reliable foundation for interactive knowledge exploration.

Sources: [semantica/explorer/app.py:62-131](), [semantica/explorer/session.py:40-208]()

---

