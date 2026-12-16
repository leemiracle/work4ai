<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 3 Metadata Ingestion Framework · fetched 2026-11-19 -->

# Metadata Ingestion Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/snippets/ingestion/constraints.txt](docker/snippets/ingestion/constraints.txt)
- [docs/advanced/api-tracing.md](docs/advanced/api-tracing.md)
- [docs/cli.md](docs/cli.md)
- [docs/how/delete-metadata.md](docs/how/delete-metadata.md)
- [metadata-ingestion-modules/airflow-plugin/build.gradle](metadata-ingestion-modules/airflow-plugin/build.gradle)
- [metadata-ingestion-modules/dagster-plugin/build.gradle](metadata-ingestion-modules/dagster-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/build.gradle](metadata-ingestion-modules/gx-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/setup.cfg](metadata-ingestion-modules/gx-plugin/setup.cfg)
- [metadata-ingestion-modules/prefect-plugin/build.gradle](metadata-ingestion-modules/prefect-plugin/build.gradle)
- [metadata-ingestion-modules/prefect-plugin/setup.cfg](metadata-ingestion-modules/prefect-plugin/setup.cfg)
- [metadata-ingestion/README.md](metadata-ingestion/README.md)
- [metadata-ingestion/adding-source.md](metadata-ingestion/adding-source.md)
- [metadata-ingestion/build.gradle](metadata-ingestion/build.gradle)
- [metadata-ingestion/constraints.txt](metadata-ingestion/constraints.txt)
- [metadata-ingestion/developing.md](metadata-ingestion/developing.md)
- [metadata-ingestion/docs/sources/sac/sac_post.md](metadata-ingestion/docs/sources/sac/sac_post.md)
- [metadata-ingestion/pyproject.toml](metadata-ingestion/pyproject.toml)
- [metadata-ingestion/setup.py](metadata-ingestion/setup.py)
- [metadata-ingestion/source-docs-template.md](metadata-ingestion/source-docs-template.md)
- [metadata-ingestion/src/datahub/cli/cli_utils.py](metadata-ingestion/src/datahub/cli/cli_utils.py)
- [metadata-ingestion/src/datahub/cli/delete_cli.py](metadata-ingestion/src/datahub/cli/delete_cli.py)
- [metadata-ingestion/src/datahub/cli/get_cli.py](metadata-ingestion/src/datahub/cli/get_cli.py)
- [metadata-ingestion/src/datahub/cli/ingest_cli.py](metadata-ingestion/src/datahub/cli/ingest_cli.py)
- [metadata-ingestion/src/datahub/cli/migrate.py](metadata-ingestion/src/datahub/cli/migrate.py)
- [metadata-ingestion/src/datahub/cli/migration_utils.py](metadata-ingestion/src/datahub/cli/migration_utils.py)
- [metadata-ingestion/src/datahub/cli/put_cli.py](metadata-ingestion/src/datahub/cli/put_cli.py)
- [metadata-ingestion/src/datahub/cli/timeline_cli.py](metadata-ingestion/src/datahub/cli/timeline_cli.py)
- [metadata-ingestion/src/datahub/configuration/common.py](metadata-ingestion/src/datahub/configuration/common.py)
- [metadata-ingestion/src/datahub/emitter/request_helper.py](metadata-ingestion/src/datahub/emitter/request_helper.py)
- [metadata-ingestion/src/datahub/emitter/response_helper.py](metadata-ingestion/src/datahub/emitter/response_helper.py)
- [metadata-ingestion/src/datahub/emitter/rest_emitter.py](metadata-ingestion/src/datahub/emitter/rest_emitter.py)
- [metadata-ingestion/src/datahub/entrypoints.py](metadata-ingestion/src/datahub/entrypoints.py)
- [metadata-ingestion/src/datahub/ingestion/api/incremental_lineage_helper.py](metadata-ingestion/src/datahub/ingestion/api/incremental_lineage_helper.py)
- [metadata-ingestion/src/datahub/ingestion/api/report.py](metadata-ingestion/src/datahub/ingestion/api/report.py)
- [metadata-ingestion/src/datahub/ingestion/api/report_helpers.py](metadata-ingestion/src/datahub/ingestion/api/report_helpers.py)
- [metadata-ingestion/src/datahub/ingestion/api/sink.py](metadata-ingestion/src/datahub/ingestion/api/sink.py)
- [metadata-ingestion/src/datahub/ingestion/api/source.py](metadata-ingestion/src/datahub/ingestion/api/source.py)
- [metadata-ingestion/src/datahub/ingestion/api/source_helpers.py](metadata-ingestion/src/datahub/ingestion/api/source_helpers.py)
- [metadata-ingestion/src/datahub/ingestion/api/workunit.py](metadata-ingestion/src/datahub/ingestion/api/workunit.py)
- [metadata-ingestion/src/datahub/ingestion/graph/client.py](metadata-ingestion/src/datahub/ingestion/graph/client.py)
- [metadata-ingestion/src/datahub/ingestion/graph/config.py](metadata-ingestion/src/datahub/ingestion/graph/config.py)
- [metadata-ingestion/src/datahub/ingestion/run/pipeline.py](metadata-ingestion/src/datahub/ingestion/run/pipeline.py)
- [metadata-ingestion/src/datahub/ingestion/sink/datahub_rest.py](metadata-ingestion/src/datahub/ingestion/sink/datahub_rest.py)
- [metadata-ingestion/src/datahub/ingestion/source/file.py](metadata-ingestion/src/datahub/ingestion/source/file.py)
- [metadata-ingestion/src/datahub/ingestion/source/mock_data/__init__.py](metadata-ingestion/src/datahub/ingestion/source/mock_data/__init__.py)
- [metadata-ingestion/src/datahub/ingestion/source/mock_data/datahub_mock_data.py](metadata-ingestion/src/datahub/ingestion/source/mock_data/datahub_mock_data.py)
- [metadata-ingestion/src/datahub/ingestion/source/mock_data/datahub_mock_data_report.py](metadata-ingestion/src/datahub/ingestion/source/mock_data/datahub_mock_data_report.py)
- [metadata-ingestion/src/datahub/ingestion/source/mock_data/table_naming_helper.py](metadata-ingestion/src/datahub/ingestion/source/mock_data/table_naming_helper.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py)
- [metadata-ingestion/src/datahub/ingestion/source/schema/__init__.py](metadata-ingestion/src/datahub/ingestion/source/schema/__init__.py)
- [metadata-ingestion/src/datahub/telemetry/telemetry.py](metadata-ingestion/src/datahub/telemetry/telemetry.py)
- [metadata-ingestion/src/datahub/testing/check_imports.py](metadata-ingestion/src/datahub/testing/check_imports.py)
- [metadata-ingestion/src/datahub/upgrade/upgrade.py](metadata-ingestion/src/datahub/upgrade/upgrade.py)
- [metadata-ingestion/src/datahub/utilities/ingest_utils.py](metadata-ingestion/src/datahub/utilities/ingest_utils.py)
- [metadata-ingestion/src/datahub/utilities/logging_manager.py](metadata-ingestion/src/datahub/utilities/logging_manager.py)
- [metadata-ingestion/src/datahub/utilities/perf_timer.py](metadata-ingestion/src/datahub/utilities/perf_timer.py)
- [metadata-ingestion/tests/integration/sac/test_sac.py](metadata-ingestion/tests/integration/sac/test_sac.py)
- [metadata-ingestion/tests/test_helpers/graph_helpers.py](metadata-ingestion/tests/test_helpers/graph_helpers.py)
- [metadata-ingestion/tests/unit/api/source_helpers/test_incremental_lineage_helper.py](metadata-ingestion/tests/unit/api/source_helpers/test_incremental_lineage_helper.py)
- [metadata-ingestion/tests/unit/api/source_helpers/test_incremental_lineage_pass_through.json](metadata-ingestion/tests/unit/api/source_helpers/test_incremental_lineage_pass_through.json)
- [metadata-ingestion/tests/unit/api/source_helpers/test_source_helpers.py](metadata-ingestion/tests/unit/api/source_helpers/test_source_helpers.py)
- [metadata-ingestion/tests/unit/cli/test_config_utils.py](metadata-ingestion/tests/unit/cli/test_config_utils.py)
- [metadata-ingestion/tests/unit/cli/test_migrate.py](metadata-ingestion/tests/unit/cli/test_migrate.py)
- [metadata-ingestion/tests/unit/cli/test_migration_utils.py](metadata-ingestion/tests/unit/cli/test_migration_utils.py)
- [metadata-ingestion/tests/unit/config/test_config_model.py](metadata-ingestion/tests/unit/config/test_config_model.py)
- [metadata-ingestion/tests/unit/datahub/emitter/test_request_helper.py](metadata-ingestion/tests/unit/datahub/emitter/test_request_helper.py)
- [metadata-ingestion/tests/unit/datahub/emitter/test_response_helper.py](metadata-ingestion/tests/unit/datahub/emitter/test_response_helper.py)
- [metadata-ingestion/tests/unit/mock_data/test_datahub_mock_data_report.py](metadata-ingestion/tests/unit/mock_data/test_datahub_mock_data_report.py)
- [metadata-ingestion/tests/unit/mock_data/test_mock_data_source.py](metadata-ingestion/tests/unit/mock_data/test_mock_data_source.py)
- [metadata-ingestion/tests/unit/mock_data/test_table_naming_helper.py](metadata-ingestion/tests/unit/mock_data/test_table_naming_helper.py)
- [metadata-ingestion/tests/unit/sdk/test_rest_emitter.py](metadata-ingestion/tests/unit/sdk/test_rest_emitter.py)
- [metadata-ingestion/tests/unit/test_packages.py](metadata-ingestion/tests/unit/test_packages.py)
- [metadata-ingestion/tests/unit/test_rest_sink.py](metadata-ingestion/tests/unit/test_rest_sink.py)
- [metadata-ingestion/tests/unit/test_source.py](metadata-ingestion/tests/unit/test_source.py)
- [metadata-ingestion/tests/unit/utilities/sample_demo.dhub.yaml](metadata-ingestion/tests/unit/utilities/sample_demo.dhub.yaml)
- [metadata-ingestion/tests/unit/utilities/sample_deploy_demo.dhub.yaml](metadata-ingestion/tests/unit/utilities/sample_deploy_demo.dhub.yaml)
- [metadata-ingestion/tests/unit/utilities/test_ingest_utils.py](metadata-ingestion/tests/unit/utilities/test_ingest_utils.py)
- [metadata-ingestion/tests/unit/utilities/test_perf_timer.py](metadata-ingestion/tests/unit/utilities/test_perf_timer.py)
- [metadata-ingestion/uv.lock](metadata-ingestion/uv.lock)
- [smoke-test/tests/restli/restli_test.py](smoke-test/tests/restli/restli_test.py)
- [smoke-test/tests/restli/test_restli_batch_ingestion.py](smoke-test/tests/restli/test_restli_batch_ingestion.py)

</details>



This page describes the Python-based metadata ingestion framework located in the `metadata-ingestion/` directory of the DataHub repository. It covers the pipeline execution model, core abstractions (`Source`, `Extractor`, `Transformer`, `Sink`), the plugin system, the `DataHubGraph` client, and the REST emitter.

For the **CLI commands** that invoke ingestion (e.g., `datahub ingest`), see [DataHub CLI](#3.1). For **SQL parsing and lineage extraction** used inside connectors, see [SQL Parsing and Lineage Engine](#3.2). For **building your own connector**, see [Developing Custom Connectors](#3.6).

---

## Overview

The ingestion framework is packaged as `acryl-datahub` on PyPI. It provides:

- A **pipeline execution model** that connects a source to a sink through optional transformers.
- A **plugin registry** where each connector is registered by a short type string (e.g., `bigquery`, `snowflake`, `datahub-rest`) and discovered at runtime.
- A **DataHubGraph client** that wraps the GMS REST API for both reading and writing metadata.
- A **REST emitter** that handles batching, retries, and async writes to GMS.

Integration can be either **pull-based** (the pipeline crawls a source on a schedule) or **push-based** (the SDK emits events directly when changes occur, e.g., from Airflow or Spark).

Sources: [metadata-ingestion/README.md:1-42](), [metadata-ingestion/pyproject.toml:14-20]()

---

## Pipeline Execution Model

The central class is `Pipeline` in [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:149-700](). A pipeline is defined by a **recipe** — a YAML or TOML file with the following top-level keys:

```yaml
source:
  type: <source-plugin-name>
  config: {}      # source-specific config

sink:
  type: datahub-rest
  config:
    server: "http://localhost:8080"

transformers:
  - type: <transformer-plugin-name>
    config: {}

pipeline_name: my-pipeline
run_id: my-run-001
```

`Pipeline.__init__()` [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:158-280]() accepts a `PipelineConfig` and constructs the full pipeline by:

1. Resolving each plugin name against the appropriate registry (e.g., `source_registry`).
2. Constructing a `PipelineContext` [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:192-199]() that carries the `run_id`, `DataHubGraph` reference, and shared state.
3. Initializing the `Source`, `Extractor`, `Sink`, and `Transformer` instances.

`Pipeline.run()` [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:461-570]() drives the execution loop:

**Pipeline Execution Flow**

```mermaid
flowchart TD
    A["Pipeline.run()"] --> B["source.get_workunits()"]
    B --> C["for wu in workunits"]
    C --> D["extractor.get_records(wu)"]
    D --> E["Pipeline.transform(records)"]
    E --> F["for t in transformers: t.transform(records)"]
    F --> G["sink.write_record_async(record, callback)"]
    G --> H["DatahubRestSink / FileSink"]
    C -->|"end of stream"| I["EndOfStream signal"]
    I --> J["Pipeline.process_commits()"]
    J --> K["stateful ingestion checkpoints"]
```

Sources: [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:461-582]()

---

## Core Abstractions

### Registries

Plugin types are discovered through four registries, each backed by Python entry points:

| Registry | Import Path | Config Key |
|---|---|---|
| `source_registry` | `datahub.ingestion.source.source_registry` | `source.type` |
| `sink_registry` | `datahub.ingestion.sink.sink_registry` | `sink.type` |
| `transform_registry` | `datahub.ingestion.transformer.transform_registry` | `transformers[].type` |
| `extractor_registry` | `datahub.ingestion.extractor.extractor_registry` | `source.extractor` |

**Core Class Relationships**

```mermaid
classDiagram
    class Pipeline {
        +config: PipelineConfig
        +ctx: PipelineContext
        +source: Source
        +extractor: Extractor
        +sink: Sink
        +transformers: List~Transformer~
        +run() void
        +transform(records) Iterable~RecordEnvelope~
        +process_commits() void
    }
    class Source {
        <<abstract>>
        +get_workunits() Iterable~MetadataWorkUnit~
        +get_report() SourceReport
        +close() void
    }
    class Extractor {
        <<abstract>>
        +get_records(wu: WorkUnit) Iterable~RecordEnvelope~
    }
    class Transformer {
        <<abstract>>
        +transform(records) Iterable~RecordEnvelope~
    }
    class Sink {
        <<abstract>>
        +write_record_async(record, callback) void
        +get_report() SinkReport
    }
    class PipelineContext {
        +run_id: str
        +graph: Optional~DataHubGraph~
        +pipeline_name: str
    }
    Pipeline --> Source
    Pipeline --> Extractor
    Pipeline --> Sink
    Pipeline --> Transformer
    Pipeline --> PipelineContext
```

Sources: [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:149-280](), [metadata-ingestion/src/datahub/ingestion/api/source.py:64-101](), [metadata-ingestion/src/datahub/ingestion/api/sink.py:1-100]()

---

### Source

`Source` [metadata-ingestion/src/datahub/ingestion/api/source.py:32-500]() is the primary abstract base class for all connectors. The key method is `get_workunits()`, which returns an iterable of `MetadataWorkUnit` objects. Each work unit wraps metadata events (`MetadataChangeEvent` or `MetadataChangeProposalWrapper`).

Sources declare their capabilities using the `SourceCapability` enum:

```python
class SourceCapability(Enum):
    PLATFORM_INSTANCE = "Platform Instance"
    DOMAINS = "Domains"
    DATA_PROFILING = "Data Profiling"
    USAGE_STATS = "Dataset Usage"
    LINEAGE_COARSE = "Table-Level Lineage"
    LINEAGE_FINE = "Column-level Lineage"
    DELETION_DETECTION = "Detect Deleted Entities"
    SCHEMA_METADATA = "Schema Metadata"
    CONTAINERS = "Asset Containers"
    CLASSIFICATION = "Classification"
    TEST_CONNECTION = "Test Connection"
```

[metadata-ingestion/src/datahub/ingestion/api/source.py:64-81]()

The `SourceReport` dataclass tracks warnings and errors. `StructuredLogs` [metadata-ingestion/src/datahub/ingestion/api/source.py:110-170]() separates log entries by level (ERROR, WARN, INFO) and stores them in `LossyDict` containers to prevent unbounded memory usage.

---

### Sink

`Sink` [metadata-ingestion/src/datahub/ingestion/api/sink.py:1-100]() is the abstract base for all output destinations. Its key method is `write_record_async(record_envelope, callback)`.

The most commonly used concrete sink is `DatahubRestSink` [metadata-ingestion/src/datahub/ingestion/sink/datahub_rest.py:164-300](). It supports three operating modes via `RestSinkMode`:

| Mode | Description |
|---|---|
| `SYNC` | Synchronous per-record writes |
| `ASYNC` | Async parallel writes using `PartitionExecutor` |
| `ASYNC_BATCH` | Async batched writes using `BatchPartitionExecutor` (default) |

In `ASYNC_BATCH` mode, the sink accumulates MCPs and sends them in batches of up to `max_per_batch` (default 100) records per request [metadata-ingestion/src/datahub/ingestion/sink/datahub_rest.py:84-94]().

---

### Transformer

Transformers [metadata-ingestion/src/datahub/ingestion/run/pipeline.py:156-157]() sit between the extractor and the sink. They receive a stream of `RecordEnvelope` objects and return a (possibly modified) stream. Multiple transformers chain together.

---

## Plugin Architecture

**Plugin Registration Model**

```mermaid
flowchart LR
    A["setup.py plugins dict"] -->|"pip install acryl-datahub[bigquery]"| B["Python env with bigquery deps"]
    B --> C["entry_points in setup.py"]
    C --> D["source_registry / sink_registry"]
    D -->|"source_registry.get('bigquery')"| E["BigQueryV2Source class"]
    E --> F["Pipeline instantiation"]
```

Sources: [metadata-ingestion/setup.py:489-753]()

### `setup.py` Extras

All plugins are defined in `metadata-ingestion/setup.py` as entries in the `plugins` dict [metadata-ingestion/setup.py:489-753](). Installing `acryl-datahub[<plugin>]` installs the framework and the plugin's additional deps.

Common dependency groupings reused across plugins:

| Variable | Purpose |
|---|---|
| `base_requirements` | Core Python deps (pydantic, avro, sentry-sdk) [metadata-ingestion/setup.py:26-43]() |
| `framework_common` | CLI framework deps (click, PyYAML, avro-gen3) [metadata-ingestion/setup.py:49-91]() |
| `sqlglot_lib` | sqlglot for SQL parsing [metadata-ingestion/setup.py:133-148]() |
| `kafka_common` | confluent_kafka, fastavro [metadata-ingestion/setup.py:100-118]() |

Selected plugin extras:

| Plugin Extra | Category | Key Deps |
|---|---|---|
| `datahub-rest` | Sink | `requests` [metadata-ingestion/setup.py:93-98]() |
| `bigquery` | Source | `google-cloud-bigquery`, `sqlalchemy-bigquery` [metadata-ingestion/setup.py:156-177]() |
| `snowflake` | Source | `snowflake-connector-python`, `snowflake-sqlalchemy` [metadata-ingestion/setup.py:539-562]() |

---

## DataHubGraph Client

`DataHubGraph` [metadata-ingestion/src/datahub/ingestion/graph/client.py:154-900]() is the primary Python client for interacting with the DataHub GMS REST API. It extends `DatahubRestEmitter` and adds high-level read/write methods.

**DataHubGraph API Surface**

```mermaid
classDiagram
    class DatahubRestEmitter {
        +emit(item) void
        +emit_mcp(mcp) void
        +test_connection() void
    }
    class DataHubGraph {
        +config: DatahubClientConfig
        +get_aspect(urn, aspect_type) Aspect
        +get_entity_semityped(urn) AspectBag
        +get_entity_raw(urn) dict
        +emit_all(items) void
        +make_rest_sink() DatahubRestSink
        +execute_graphql(query, variables) dict
        +search_entities(query, entity_types, filter) Iterable
    }
    DataHubGraph --|> DatahubRestEmitter
```

Sources: [metadata-ingestion/src/datahub/ingestion/graph/client.py:154-900]()

Key method notes:

- `get_aspect(entity_urn, aspect_type)` — fetches a single aspect [metadata-ingestion/src/datahub/ingestion/graph/client.py:193-195]().
- `emit_all(items)` — emits a batch of MCEs/MCPs using an internal sink.
- `execute_graphql(query, variables)` — sends arbitrary GraphQL queries to GMS.

The `DatahubClientConfig` contains: `server`, `token`, `timeout_sec`, and retry settings [metadata-ingestion/src/datahub/ingestion/graph/client.py:158-179]().

---

## REST Emitter

`DataHubRestEmitter` [metadata-ingestion/src/datahub/emitter/rest_emitter.py:30-700]() is the base HTTP transport class. It wraps a `requests.Session` with retry logic and handles serialization.

### Emit Modes

The `EmitMode` enum controls the consistency/performance tradeoff [metadata-ingestion/src/datahub/emitter/rest_emitter.py:48-58]():

| Mode | Behavior |
|---|---|
| `SYNC_PRIMARY` | Waits for SQL, async Elasticsearch update |
| `ASYNC` | Queues the change and returns immediately |

### Batching and Retries

Limits are controlled by environment variables [metadata-ingestion/src/datahub/emitter/rest_emitter.py:121-127]():
- `INGEST_MAX_PAYLOAD_BYTES` — max payload size per request (~15 MB).
- `BATCH_INGEST_MAX_PAYLOAD_LENGTH` — max number of MCPs per batch.

The `_WeightedRetry` class [metadata-ingestion/src/datahub/emitter/rest_emitter.py:194-203]() handles retries for status codes like 429 and 500.

---

## Build System

The `metadata-ingestion/` module uses Gradle as the outer build system, delegating to Python tooling (uv). Key Gradle tasks [metadata-ingestion/build.gradle:1-326]():

| Task | Description |
|---|---|
| `installPackage` | `uv pip install -e .` [metadata-ingestion/build.gradle:49-66]() |
| `codegen` | Runs `scripts/codegen.sh` to generate Python classes from Avro schemas [metadata-ingestion/build.gradle:68-75]() |
| `lint` | Runs `ruff` and `mypy` |
| `updateLockFile` | Regenerates `pyproject.toml` and `uv.lock` [metadata-ingestion/build.gradle:128-136]() |

The `codegen` task generates the `src/datahub/metadata/` package from `.avsc` files in `metadata-events/mxe-schemas/`. This package contains all typed Python classes for aspects (e.g., `DatasetPropertiesClass`).

Sources: [metadata-ingestion/build.gradle:68-75]()

---

