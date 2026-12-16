<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 3 Core Data Pipeline · fetched 2026-11-19 -->

# Core Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/api/v1/add/add.py](cognee/api/v1/add/add.py)
- [cognee/api/v1/cognify/cognify.py](cognee/api/v1/cognify/cognify.py)
- [cognee/infrastructure/databases/provenance/markers.py](cognee/infrastructure/databases/provenance/markers.py)
- [cognee/modules/cognify/rollback.py](cognee/modules/cognify/rollback.py)
- [cognee/modules/pipelines/models/PipelineRunInfo.py](cognee/modules/pipelines/models/PipelineRunInfo.py)
- [cognee/modules/pipelines/operations/pipeline.py](cognee/modules/pipelines/operations/pipeline.py)
- [cognee/modules/pipelines/operations/run_tasks.py](cognee/modules/pipelines/operations/run_tasks.py)
- [cognee/modules/pipelines/utils/__init__.py](cognee/modules/pipelines/utils/__init__.py)
- [cognee/modules/pipelines/utils/iter_ingestion_entries.py](cognee/modules/pipelines/utils/iter_ingestion_entries.py)
- [cognee/tasks/ingestion/connectors/gmail.md](cognee/tasks/ingestion/connectors/gmail.md)
- [cognee/tests/integration/tasks/test_add_foreground_orphan_cleanup.py](cognee/tests/integration/tasks/test_add_foreground_orphan_cleanup.py)
- [cognee/tests/integration/tasks/test_dlt_background_mixed.py](cognee/tests/integration/tasks/test_dlt_background_mixed.py)
- [cognee/tests/integration/tasks/test_dlt_orphan_graph_vector_purge.py](cognee/tests/integration/tasks/test_dlt_orphan_graph_vector_purge.py)
- [cognee/tests/unit/api/v1/test_add_orphan_cleanup.py](cognee/tests/unit/api/v1/test_add_orphan_cleanup.py)
- [cognee/tests/unit/modules/cognify/test_rollback.py](cognee/tests/unit/modules/cognify/test_rollback.py)
- [cognee/tests/unit/modules/pipelines/test_pipeline_run_info_data_ids.py](cognee/tests/unit/modules/pipelines/test_pipeline_run_info_data_ids.py)
- [cognee/tests/unit/modules/pipelines/test_run_tasks_after_hooks.py](cognee/tests/unit/modules/pipelines/test_run_tasks_after_hooks.py)
- [cognee/tests/unit/modules/pipelines/test_run_tasks_data_item_regular_data_id.py](cognee/tests/unit/modules/pipelines/test_run_tasks_data_item_regular_data_id.py)

</details>



The Core Data Pipeline is Cognee's primary data processing engine that transforms raw input data into structured, queryable knowledge graphs. It orchestrates the end-to-end lifecycle from data ingestion (`cognee.add`) through routing (`cognify_route_for`), execution orchestration (`run_pipeline`), and graph construction (`cognee.cognify`), leveraging a task-based architecture that supports incremental updates, batch processing, dry-run cost estimation, and robust provenance tracking.

This page serves as a high-level overview of the core data processing subsystem. For detailed technical specifications, explore the child pages below:
- [Data Ingestion (cognee.add)](#3.1) — The `add` operation: supported data types, dataset management, loaders, incremental loading, and batch processing.
- [Pipeline Tasks and Execution](#3.2) — Task abstraction, `run_tasks` orchestration, batching, provenance stamping, locks, error handling, rollback, and recovery.
- [Knowledge Graph Generation (cognee.cognify)](#3.3) — Classification, chunking, entity extraction, relationship detection, graph construction, summarization, and dry-run estimation.
- [Temporal Knowledge Graphs](#3.4) — Temporal mode, event extraction, timestamps, bitemporal validity, and `TemporalRetriever`.
- [Custom Graph Models](#3.5) — Defining custom Pydantic graph models: `DataPoint` subclasses, `get_graph_from_model`, and custom extraction prompts.
- [Memify and Graph Enrichment](#3.6) — `memify`/improve pipeline: coding rule extraction, entity consolidation, session persistence, global context index, and feedback weights.
- [Web Scraping and URL Ingestion](#3.7) — Web scraper module: `DefaultUrlCrawler`, Tavily, robots.txt/SSRF protection, scheduled scraping, and `WebPage`/`WebSite` models.
- [Translation and Multilingual Support](#3.8) — `translate_content` pipeline task: language detection, providers, `TranslatedContent` model, and chunking integration.
- [Incremental Updates and Deletion](#3.9) — `cognee.update()`/incremental refresh, chunk diffing, delete/forget flows, and graph+vector cleanup.
- [Code Graph and Enola Integration](#3.10) — Deterministic code graph extraction: `enola-cli`, `.enola` snapshots, code repo resolution, `CodeGraphEntities`, and `SearchType.CODE`.
- [DLT Sources and Database Schema Ingestion](#3.11) — DLT source manifests, connector-based ingestion, relational DB migration, and schema graph extraction.

Sources: [cognee/api/v1/add/add.py:40-60](), [cognee/api/v1/cognify/cognify.py:137-157]()

## Pipeline Architecture & Execution Model

The Core Data Pipeline coordinates execution by wrapping task lists or task resolvers into single logical dataset runs via `run_pipeline` [cognee/modules/pipelines/operations/pipeline.py:58-77]() and `run_tasks` [cognee/modules/pipelines/operations/run_tasks.py:66-81](). Per-dataset locks serialize concurrent modifications to the same dataset while permitting parallel execution across independent datasets [cognee/modules/pipelines/operations/pipeline.py:28-31](). Pipeline execution states are tracked through `PipelineRunInfo` models [cognee/modules/pipelines/models/PipelineRunInfo.py:32-72](), supporting rollback handlers and automated hook execution such as vector store compaction via `compact_vector_store` [cognee/tests/unit/modules/pipelines/test_run_tasks_after_hooks.py:122-147]() and structure reconciliation.

### Pipeline Execution Architecture
Title: "Pipeline Execution Flow and Orchestration"
```mermaid
graph TB
    subgraph "Natural Language Space"
        API_ADD["User Add API"]
        API_COG["User Cognify API"]
    end

    subgraph "Code Entity Space"
        PIPE["cognee.modules.pipelines.operations.pipeline.run_pipeline"]
        TASKS_RUN["cognee.modules.pipelines.operations.run_tasks.run_tasks"]
        TASK_DEF["cognee.modules.pipelines.tasks.task.Task"]
        SELECT_DATA["cognee.modules.data.methods.get_selected_dataset_data.get_selected_dataset_data"]
    end

    subgraph "Persistent Storage"
        REL_ENGINE["cognee.infrastructure.databases.relational.get_relational_engine"]
        GRAPH_ENGINE["cognee.infrastructure.databases.graph.get_graph_engine"]
    end

    API_ADD --> PIPE
    API_COG --> PIPE
    PIPE --> SELECT_DATA
    SELECT_DATA --> TASKS_RUN
    TASKS_RUN --> TASK_DEF
    TASK_DEF --> REL_ENGINE
    TASK_DEF --> GRAPH_ENGINE
```
Sources: [cognee/api/v1/add/add.py:40-60](), [cognee/api/v1/cognify/cognify.py:137-157](), [cognee/modules/pipelines/operations/pipeline.py:58-77](), [cognee/modules/pipelines/operations/run_tasks.py:66-81](), [cognee/modules/pipelines/models/PipelineRunInfo.py:32-72]()

For details on task lifecycles, execution modes, error handling, and recovery, see [Pipeline Tasks and Execution](#3.2).

Sources: [cognee/modules/pipelines/operations/pipeline.py:28-77](), [cognee/modules/pipelines/operations/run_tasks.py:66-81](), [cognee/modules/pipelines/models/PipelineRunInfo.py:32-72]()

## Data Ingestion and Routing

Data ingestion begins with `add()` [cognee/api/v1/add/add.py:40-60](), which accepts multiple input formats—including raw text strings, absolute file paths, binary streams, S3 locations, web URLs, and Git repositories—and stores them as `Data` records linked to specific datasets [cognee/api/v1/add/add.py:79-94](). During `cognify()`, items are inspected by routing mechanisms to determine whether they target standard text extraction, DLT source manifests, or Enola code graph pipelines [cognee/api/v1/cognify/cognify.py:137-157]().

### Data Ingestion and Routing Flow
Title: "Ingestion and Routing Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_INPUT["User Payload Input"]
    end

    subgraph "Code Entity Space"
        ADD_FUNC["cognee.api.v1.add.add.add"]
        INGEST_TASK["cognee.tasks.ingestion.ingest_data"]
        CHUNK_TASK["cognee.modules.chunking.TextChunker.TextChunker"]
        CODE_TASK["cognee.tasks.code_graph.code_files.get_code_file_tasks"]
        DLT_TASK["cognee.tasks.ingestion.resolve_dlt_sources.resolve_dlt_sources"]
    end

    subgraph "Persistent Storage"
        SQL_DB["Dataset and Data Models"]
    end

    USER_INPUT --> ADD_FUNC
    ADD_FUNC --> INGEST_TASK
    INGEST_TASK --> SQL_DB
    SQL_DB --> CHUNK_TASK
    SQL_DB --> CODE_TASK
    SQL_DB --> DLT_TASK
```
Sources: [cognee/api/v1/add/add.py:40-94](), [cognee/api/v1/cognify/cognify.py:137-157]()

For full details on supported formats, loaders, and dataset organization, see [Data Ingestion (cognee.add)](#3.1).

Sources: [cognee/api/v1/add/add.py:40-94]()

## Knowledge Graph Generation and Dry-Run Estimation

The `cognify()` API orchestrates the extraction of entities, relationships, summaries, and graph structures from ingested document chunks [cognee/api/v1/cognify/cognify.py:137-157](). To manage operational costs and verify expected token consumption before execution, Cognee includes task orchestration that hooks into rollback handlers (`cognify_rollback_handler`) to ensure clean state recovery upon extraction failures [cognee/modules/cognify/rollback.py:109-134]().

For deeper information on extraction algorithms, Pydantic models, and prompts, see [Knowledge Graph Generation (cognee.cognify)](#3.3).

Sources: [cognee/api/v1/cognify/cognify.py:137-157](), [cognee/modules/cognify/rollback.py:109-134]()

## Incremental Updates and Custom Pipelines

Cognee supports incremental loading (`incremental_loading=True`) to avoid re-processing unmodified content by utilizing content hashing and chunk diffing [cognee/api/v1/add/add.py:40-60](). Furthermore, pipeline execution models support rollback handlers and deferred cleanups such as DLT orphan purging [cognee/tests/integration/tasks/test_add_foreground_orphan_cleanup.py:1-10]().

For instructions on update mechanisms, deletions, and custom model definitions, see [Incremental Updates and Deletion](#3.9) and [Custom Graph Models](#3.5).

Sources: [cognee/api/v1/add/add.py:40-60](), [cognee/tests/integration/tasks/test_add_foreground_orphan_cleanup.py:1-10]()

---

