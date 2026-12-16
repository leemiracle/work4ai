<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 6 Plugin Ecosystem · fetched 2026-11-19 -->

# Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datahub-actions/setup.py](datahub-actions/setup.py)
- [datahub-upgrade/src/main/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2.java](datahub-upgrade/src/main/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2.java)
- [datahub-upgrade/src/main/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2Step.java](datahub-upgrade/src/main/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2Step.java)
- [datahub-upgrade/src/test/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2StepTest.java](datahub-upgrade/src/test/java/com/linkedin/datahub/upgrade/system/browsepaths/BackfillIcebergBrowsePathsV2StepTest.java)
- [docker/airflow/local_airflow.md](docker/airflow/local_airflow.md)
- [docker/ingestion/ingestion.sh](docker/ingestion/ingestion.sh)
- [docker/snippets/ingestion/constraints.txt](docker/snippets/ingestion/constraints.txt)
- [docs/iceberg-catalog.md](docs/iceberg-catalog.md)
- [docs/lineage/airflow.md](docs/lineage/airflow.md)
- [metadata-ingestion-modules/airflow-plugin/README.md](metadata-ingestion-modules/airflow-plugin/README.md)
- [metadata-ingestion-modules/airflow-plugin/build.gradle](metadata-ingestion-modules/airflow-plugin/build.gradle)
- [metadata-ingestion-modules/airflow-plugin/setup.py](metadata-ingestion-modules/airflow-plugin/setup.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_airflow_shims.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_airflow_shims.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_config.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_config.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_sql_parsing_common.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/_sql_parsing_common.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_athena_openlineage_patch.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_athena_openlineage_patch.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_bigquery_openlineage_patch.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_bigquery_openlineage_patch.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_teradata_openlineage_patch.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/airflow3/_teradata_openlineage_patch.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/client/airflow_generator.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/client/airflow_generator.py)
- [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/datahub_listener.py](metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/datahub_listener.py)
- [metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_basic_iolets.json](metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_basic_iolets.json)
- [metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_simple_dag.json](metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_simple_dag.json)
- [metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_snowflake_operator.json](metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_snowflake_operator.json)
- [metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_sqlite_operator.json](metadata-ingestion-modules/airflow-plugin/tests/integration/goldens/v2_sqlite_operator.json)
- [metadata-ingestion-modules/airflow-plugin/tests/integration/test_plugin.py](metadata-ingestion-modules/airflow-plugin/tests/integration/test_plugin.py)
- [metadata-ingestion-modules/airflow-plugin/tests/unit/test_teradata_openlineage_patch.py](metadata-ingestion-modules/airflow-plugin/tests/unit/test_teradata_openlineage_patch.py)
- [metadata-ingestion-modules/airflow-plugin/tox.ini](metadata-ingestion-modules/airflow-plugin/tox.ini)
- [metadata-ingestion-modules/dagster-plugin/README.md](metadata-ingestion-modules/dagster-plugin/README.md)
- [metadata-ingestion-modules/dagster-plugin/build.gradle](metadata-ingestion-modules/dagster-plugin/build.gradle)
- [metadata-ingestion-modules/dagster-plugin/setup.py](metadata-ingestion-modules/dagster-plugin/setup.py)
- [metadata-ingestion-modules/gx-plugin/README.md](metadata-ingestion-modules/gx-plugin/README.md)
- [metadata-ingestion-modules/gx-plugin/build.gradle](metadata-ingestion-modules/gx-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/setup.cfg](metadata-ingestion-modules/gx-plugin/setup.cfg)
- [metadata-ingestion-modules/gx-plugin/setup.py](metadata-ingestion-modules/gx-plugin/setup.py)
- [metadata-ingestion-modules/prefect-plugin/README.md](metadata-ingestion-modules/prefect-plugin/README.md)
- [metadata-ingestion-modules/prefect-plugin/build.gradle](metadata-ingestion-modules/prefect-plugin/build.gradle)
- [metadata-ingestion-modules/prefect-plugin/setup.cfg](metadata-ingestion-modules/prefect-plugin/setup.cfg)
- [metadata-ingestion-modules/prefect-plugin/setup.py](metadata-ingestion-modules/prefect-plugin/setup.py)
- [metadata-ingestion/build.gradle](metadata-ingestion/build.gradle)
- [metadata-ingestion/constraints.txt](metadata-ingestion/constraints.txt)
- [metadata-ingestion/developing.md](metadata-ingestion/developing.md)
- [metadata-ingestion/docs/sources/sac/sac_post.md](metadata-ingestion/docs/sources/sac/sac_post.md)
- [metadata-ingestion/pyproject.toml](metadata-ingestion/pyproject.toml)
- [metadata-ingestion/setup.py](metadata-ingestion/setup.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py)
- [metadata-ingestion/src/datahub/utilities/logging_manager.py](metadata-ingestion/src/datahub/utilities/logging_manager.py)
- [metadata-ingestion/tests/integration/sac/test_sac.py](metadata-ingestion/tests/integration/sac/test_sac.py)
- [metadata-ingestion/uv.lock](metadata-ingestion/uv.lock)
- [metadata-io/src/main/java/com/linkedin/metadata/search/client/CacheEvictionService.java](metadata-io/src/main/java/com/linkedin/metadata/search/client/CacheEvictionService.java)
- [metadata-io/src/main/java/com/linkedin/metadata/search/client/CacheKeyMatcher.java](metadata-io/src/main/java/com/linkedin/metadata/search/client/CacheKeyMatcher.java)
- [metadata-io/src/main/java/com/linkedin/metadata/search/client/UrnCacheKeyMatcher.java](metadata-io/src/main/java/com/linkedin/metadata/search/client/UrnCacheKeyMatcher.java)
- [metadata-io/src/test/java/com/linkedin/metadata/search/client/CacheEvictionServiceTest.java](metadata-io/src/test/java/com/linkedin/metadata/search/client/CacheEvictionServiceTest.java)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/search/CachingEvictionServiceFactory.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/search/CachingEvictionServiceFactory.java)
- [metadata-service/iceberg-catalog/build.gradle](metadata-service/iceberg-catalog/build.gradle)
- [metadata-service/iceberg-catalog/pyproject.toml](metadata-service/iceberg-catalog/pyproject.toml)
- [metadata-service/iceberg-catalog/requirements.txt](metadata-service/iceberg-catalog/requirements.txt)
- [metadata-service/iceberg-catalog/src/integrationTest/integration_test.py](metadata-service/iceberg-catalog/src/integrationTest/integration_test.py)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubIcebergWarehouse.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubIcebergWarehouse.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubRestCatalog.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubRestCatalog.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/IcebergBatch.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/IcebergBatch.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/TableOrViewOpsDelegate.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/TableOrViewOpsDelegate.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/Utils.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/Utils.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/common/IcebergExceptionHandlerAdvice.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/common/IcebergExceptionHandlerAdvice.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/secure/AbstractIcebergController.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/secure/AbstractIcebergController.java)
- [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/secure/IcebergConfigApiController.java](metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/rest/secure/IcebergConfigApiController.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/DataHubIcebergWarehouseTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/DataHubIcebergWarehouseTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/DataHubRestCatalogTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/DataHubRestCatalogTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/TableOpsDelegateTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/TableOpsDelegateTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/UtilsTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/UtilsTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/ViewOpsDelegateTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/ViewOpsDelegateTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/common/IcebergExceptionHandlerAdviceTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/common/IcebergExceptionHandlerAdviceTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/secure/AbstractControllerTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/secure/AbstractControllerTest.java)
- [metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/secure/IcebergConfigApiControllerTest.java](metadata-service/iceberg-catalog/src/test/java/io/datahubproject/iceberg/catalog/rest/secure/IcebergConfigApiControllerTest.java)
- [smoke-test/requirements.txt](smoke-test/requirements.txt)

</details>



This page describes the optional DataHub plugin modules that extend the core ingestion framework for specific orchestration systems, data quality tools, and event-driven automation. These plugins live under `metadata-ingestion-modules/` and `datahub-actions/` and are distributed as separate Python packages.

---

## Overview

The DataHub plugin ecosystem consists of several standalone Python packages. These modules are built independently from the core `acryl-datahub` package, having their own `setup.py`, `build.gradle`, and CI workflows.

| Plugin | Package Name | Purpose |
|---|---|---|
| **Airflow** | `acryl-datahub-airflow-plugin` | Lineage from DAG/task runs, automatic SQL lineage, and task status capture. |
| **Dagster** | `acryl-datahub-dagster-plugin` | Metadata ingestion for Dagster assets and jobs. |
| **Prefect** | `acryl-datahub-prefect-plugin` | Flow and task metadata capture for Prefect. |
| **Great Expectations** | `acryl-datahub-gx-plugin` | Captures data quality assertion results from GX checkpoints. |
| **Actions** | `datahub-actions` | A framework for reacting to DataHub metadata changes (e.g., Slack alerts). |
| **Iceberg Catalog** | N/A (Java/REST) | A REST catalog implementation for Apache Iceberg integration. |

Sources: [metadata-ingestion/developing.md:28-102](), [datahub-actions/setup.py:193-206](), [metadata-ingestion-modules/airflow-plugin/setup.py:109-122]()

---

## Relationship to Core Package

The plugins depend on the core `acryl-datahub` package for metadata models and communication clients.

**Plugin Dependency and Entity Flow**

```mermaid
graph TD
    subgraph "Core Package (acryl-datahub)"
        GMS_Client["DataHubGraph / RestEmitter\n(datahub.ingestion.graph.client)"]
        MCE["MetadataChangeEvent\n(datahub.metadata.schema_classes)"]
    end

    subgraph "Orchestration Plugins"
        Airflow["acryl-datahub-airflow-plugin"]
        Dagster["acryl-datahub-dagster-plugin"]
        Prefect["acryl-datahub-prefect-plugin"]
    end

    subgraph "Data Quality"
        GX["acryl-datahub-gx-plugin"]
    end

    subgraph "Automation"
        Actions["datahub-actions"]
    end

    Airflow --> GMS_Client
    Dagster --> GMS_Client
    Prefect --> GMS_Client
    GX --> GMS_Client
    Actions --> GMS_Client
    
    Airflow -.-> MCE
    GX -.-> MCE
    Actions -.-> MCE
```

Sources: [metadata-ingestion-modules/airflow-plugin/setup.py:25-36](), [datahub-actions/setup.py:47-60](), [metadata-ingestion/setup.py:26-43]()

### Versioning and Build System

All plugins use a version-pinning strategy where production releases of the plugin are pinned to the exact version of `acryl-datahub` they were built with. This is managed via the `_self_pin` variable in `setup.py` files.

The build system for all plugins is Gradle-based, mirroring the core ingestion module. Common tasks include `environmentSetup` (venv creation via `uv`), `installDev` (development dependencies), and `testFull`.

Sources: [metadata-ingestion-modules/airflow-plugin/setup.py:17-23](), [metadata-ingestion-modules/airflow-plugin/build.gradle:31-71](), [datahub-actions/setup.py:24-29]()

---

## Airflow Plugin

The Airflow plugin provides deep integration for capturing lineage and execution metadata. It supports Airflow 3.0+ and utilizes a listener architecture to automatically capture events without modifying DAG code.

- **Automatic Lineage**: Built on OpenLineage support to extract column-level lineage from SQL operators (Snowflake, BigQuery, Postgres, etc.).
- **Metadata Generation**: The `airflow_generator` creates `DataJob` and `DataFlow` entities in DataHub.
- **Task Runs**: Captures successes and failures, surfaced in the DataHub UI "Runs" tab.

For details, see [Airflow Plugin](#6.1).

Sources: [docs/lineage/airflow.md:9-16](), [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/datahub_listener.py:1-8](), [metadata-ingestion-modules/airflow-plugin/src/datahub_airflow_plugin/client/airflow_generator.py:1-20]()

---

## DataHub Actions Framework

The `datahub-actions` framework is a standalone Python application that enables real-time reactions to metadata changes. It follows a pipeline architecture:
1. **EventSource**: Polls for events (e.g., Kafka, `pg_queue`).
2. **Filter**: Determines if an action should trigger.
3. **Transformer**: Modifies the event payload.
4. **Action**: Executes the logic (e.g., sending a Slack notification or propagating tags).

For details, see [DataHub Actions Framework](#6.2).

Sources: [datahub-actions/setup.py:175-190](), [datahub-actions/setup.py:76-102]()

---

## Iceberg Catalog Integration

The DataHub Iceberg Catalog is a Java-based implementation of the Iceberg REST Catalog spec. It allows Iceberg clients to use DataHub as their central catalog, automatically mapping Iceberg tables and namespaces to DataHub `Dataset` and `Container` entities.

- **Warehouse Management**: Managed via `DataHubIcebergWarehouse`.
- **Metadata Mapping**: Maps Iceberg schemas and snapshots to DataHub aspects.
- **REST API**: Implements the standard Iceberg REST endpoints in `DataHubRestCatalog`.

For details, see [Iceberg Catalog Integration](#6.3).

Sources: [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubRestCatalog.java:1-50](), [metadata-service/iceberg-catalog/src/main/java/io/datahubproject/iceberg/catalog/DataHubIcebergWarehouse.java:1-30]()

---

## Other Plugins

### Dagster Plugin
Captures metadata from Dagster's asset-based orchestration. It maps Dagster assets to DataHub datasets and jobs to DataJobs.
Sources: [metadata-ingestion/developing.md:60-69]()

### Prefect Plugin
Integrates with Prefect flows and tasks to provide visibility into data movement and pipeline health within DataHub.
Sources: [metadata-ingestion/developing.md:71-80]()

### Great Expectations (GX) Plugin
The `acryl-datahub-gx-plugin` allows Great Expectations validation results to be sent to DataHub as `Assertion` results, providing data quality visibility alongside lineage.
Sources: [metadata-ingestion-modules/gx-plugin/setup.py:1-50](), [metadata-ingestion/setup.py:84-85]()

---

