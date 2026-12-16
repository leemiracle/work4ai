<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 4 Document Library (doclib) · fetched 2026-11-19 -->

# Document Library (doclib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/doclib/app.py](mineru/doclib/app.py)
- [mineru/doclib/background/ingest.py](mineru/doclib/background/ingest.py)
- [mineru/doclib/background/parse_server_health.py](mineru/doclib/background/parse_server_health.py)
- [mineru/doclib/background/watch.py](mineru/doclib/background/watch.py)
- [mineru/doclib/constants.py](mineru/doclib/constants.py)
- [mineru/doclib/server.py](mineru/doclib/server.py)
- [mineru/doclib/services/cleanup_svc.py](mineru/doclib/services/cleanup_svc.py)
- [mineru/doclib/services/config_svc.py](mineru/doclib/services/config_svc.py)
- [mineru/doclib/services/scan_svc.py](mineru/doclib/services/scan_svc.py)
- [mineru/doclib/types.py](mineru/doclib/types.py)
- [mineru/parser/__init__.py](mineru/parser/__init__.py)
- [mineru/parser/tier.py](mineru/parser/tier.py)
- [tests/unittest/test_doclib_app_startup.py](tests/unittest/test_doclib_app_startup.py)
- [tests/unittest/test_doclib_cache_semantics.py](tests/unittest/test_doclib_cache_semantics.py)
- [tests/unittest/test_doclib_interface_contract.py](tests/unittest/test_doclib_interface_contract.py)
- [tests/unittest/test_doclib_progressive_reading.py](tests/unittest/test_doclib_progressive_reading.py)

</details>



The `doclib` subsystem provides a stateful local document library daemon in MinerU 4.x. It coordinates file ingestion, background scanning, task queuing, multi-tier document parsing caching, SQLite-backed relational storage, full-text search, and local telemetry reporting. Acting as the core local state center, it exposes a FastAPI-driven REST interface accessible via Unix Domain Sockets (UDS) or TCP loopback transports [mineru/doclib/server.py:156-198]().

### Doclib Core Architecture

Title: "DoclibCoreArchitecture"

```mermaid
graph TD
    ClientApp["mineru.doclib.client:DoclibClient"] -->|"UDS or TCP"| ServerApp["mineru.doclib.server:DoclibServer"]
    ServerApp --> ParseExecSvc["mineru.doclib.services.parse_execution_svc:ParseExecutionService"]
    ServerApp --> SearchSvc["mineru.doclib.services.search_svc:SearchService"]
    ServerApp --> ConfigSvc["mineru.doclib.services.config_svc:ConfigService"]
    ParseExecSvc --> DBManager["mineru.doclib.core.db:DatabaseManager"]
    SearchSvc --> FTSMgr["mineru.doclib.core.fts:FTSManager"]
    ParseExecSvc --> HealthCheck["mineru.doclib.background.parse_server_health:ParseServerHealthCheck"]
    ServerApp --> Telemetry["mineru.doclib.telemetry:TelemetryService"]
```
Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-120](), [mineru/doclib/core/db.py](), [mineru/doclib/core/fts.py](), [mineru/doclib/background/parse_server_health.py:23-45]()

---

## 4.1 Doclib Server & Lifecycle

The server lifecycle management handles application initialization, background task orchestration, transport binding (UDS and TCP), and process health monitoring. The `DoclibServer` class in `mineru/doclib/server.py` initializes the FastAPI application and defines REST API routes via method decorations [mineru/doclib/server.py:156-198](). It manages startup and shutdown lifespan events through `create_app` in `mineru/doclib/app.py`, initializing background worker pools such as `IngestWorkerPool`, `WatchLoop`, `Compaction`, and health checks [mineru/doclib/app.py:45-160](). Endpoint discovery files are used to communicate active transport coordinates to clients.

### Server Lifecycle & Transport Mapping

Title: "ServerLifecycleAndTransportMapping"

```mermaid
graph TD
    AppFactory["mineru.doclib.app:create_app"] --> ServerInit["mineru.doclib.server:DoclibServer"]
    ServerInit --> DBInit["mineru.doclib.core.db:DatabaseManager"]
    ServerInit --> ConfigInit["mineru.doclib.services.config_svc:ConfigService"]
    ServerInit --> IngestPool["mineru.doclib.background.ingest:IngestWorkerPool"]
    ServerInit --> HealthInst["mineru.doclib.background.parse_server_health:ParseServerHealthCheck"]
    HealthInst --> EndpointFile["EndpointDiscoveryFile"]
    EndpointFile --> TransportBind["TransportBindingUDSorTCP"]
    TransportBind --> ClientRef["mineru.doclib.client:DoclibClient"]
```
Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-160](), [mineru/doclib/background/parse_server_health.py:23-45]()

For details, see [Doclib Server & Lifecycle](#4.1).

Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-160]()

---

## 4.2 Parse Service, Cache Semantics & Compaction

Document ingestion and task queue coordination are managed by `ParseExecutionService` and ingestion pipelines [mineru/doclib/app.py:108-110](). Files are identified uniquely via SHA256 hashes and short IDs, and parsing results are cached per quality tier as parse batches [mineru/doclib/core/parse_artifacts.py](). The workflow handles checking existing parses, executing parse jobs, and managing cache hits or invalidation. The subsystem also implements background compaction of superseded parse batches to optimize storage and progressive reading through locators and cursors [tests/unittest/test_doclib_cache_semantics.py:35-120]().

### Parse and Cache Execution Flow

Title: "ParseAndCacheExecutionFlow"

```mermaid
graph TD
    FileIngest["mineru.doclib.services.ingest_svc:IngestService"] --> ComputeSha["ComputeSHA256AndExtractMetadata"]
    ComputeSha --> DbStore["mineru.doclib.core.db:DatabaseManager"]
    DbStore --> ParseEnsure["mineru.doclib.services.parse_execution_svc:ParseExecutionService"]
    ParseEnsure --> CheckCache["CheckExistingParseBatches"]
    CheckCache -- CacheHit --> ReturnCached["ReturnCachedParseResponse"]
    CheckCache -- CacheMiss --> CreateTask["CreateNewParseTask"]
    CreateTask --> IngestQueue["mineru.doclib.background.ingest:IngestWorkerPool"]
    IngestQueue --> ParseExec["ParseServerExecution"]
    ParseExec --> StoreBatch["StoreParseBatchAndMiddleJSON"]
    StoreBatch --> CompactionProc["mineru.doclib.background.compaction:Compaction"]
```
Sources: [mineru/doclib/app.py:95-110](), [mineru/doclib/background/ingest.py:83-100](), [tests/unittest/test_doclib_cache_semantics.py:35-120]()

For details, see [Parse Service, Cache Semantics & Compaction](#4.2).

Sources: [mineru/doclib/app.py:95-110](), [tests/unittest/test_doclib_cache_semantics.py:35-120]()

---

## 4.3 Storage, Search & Telemetry

Relational data storage and schema migrations are managed by `DatabaseManager` [mineru/doclib/core/db.py](), handling SQLite database initialization and transactions. Full-text search over indexed document contents is provided by `FTSManager` [mineru/doclib/core/fts.py](), leveraging SQLite's FTS5 engine. File I/O and source metadata extraction are handled by utility modules [mineru/doclib/core/file_io.py](). The telemetry subsystem records observation metrics and periodically flushes them to track operational usage [mineru/doclib/app.py:93-94]().

For details, see [Storage, Search & Telemetry](#4.3).

Sources: [mineru/doclib/core/db.py](), [mineru/doclib/core/fts.py](), [mineru/doclib/app.py:93-94]()

---

## 4.4 Parse Server Health & Managed Backends

The health and availability of local and remote parse servers are supervised by `ParseServerHealthCheck` in `mineru/doclib/background/parse_server_health.py` [mineru/doclib/background/parse_server_health.py:23-45](). This module probes `/v1/tiers` endpoints to evaluate server readiness, manages local parse-server subprocess lifecycles with error backoff strategies (`start_managed_parse_server`, `stop_managed_parse_server`), and exposes routing abstractions for API interactions [mineru/doclib/background/parse_server_health.py:143-187](). Clients interact with these managed backends transparently through the doclib client interface.

For details, see [Parse Server Health & Managed Backends](#4.4).

Sources: [mineru/doclib/background/parse_server_health.py:23-187]()

---

