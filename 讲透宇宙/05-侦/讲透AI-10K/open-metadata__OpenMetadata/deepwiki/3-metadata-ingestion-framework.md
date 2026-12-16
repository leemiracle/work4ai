<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 3 Metadata Ingestion Framework · fetched 2026-11-19 -->

# Metadata Ingestion Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/__version__.py](ingestion/src/metadata/__version__.py)
- [ingestion/src/metadata/ingestion/connections/source_api_client.py](ingestion/src/metadata/ingestion/connections/source_api_client.py)
- [ingestion/src/metadata/ingestion/ometa/client.py](ingestion/src/metadata/ingestion/ometa/client.py)
- [ingestion/src/metadata/ingestion/ometa/http_adapter.py](ingestion/src/metadata/ingestion/ometa/http_adapter.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/src/metadata/utils/streamable_logger.py](ingestion/src/metadata/utils/streamable_logger.py)
- [ingestion/src/metadata/workflow/application.py](ingestion/src/metadata/workflow/application.py)
- [ingestion/src/metadata/workflow/base.py](ingestion/src/metadata/workflow/base.py)
- [ingestion/src/metadata/workflow/workflow_status_mixin.py](ingestion/src/metadata/workflow/workflow_status_mixin.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/conftest.py](ingestion/tests/unit/conftest.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/test_ometa_client_resilience.py](ingestion/tests/unit/test_ometa_client_resilience.py)
- [ingestion/tests/unit/test_ometa_http_adapter.py](ingestion/tests/unit/test_ometa_http_adapter.py)
- [ingestion/tests/unit/test_version.py](ingestion/tests/unit/test_version.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [ingestion/tests/unit/utils/test_streamable_logger.py](ingestion/tests/unit/utils/test_streamable_logger.py)
- [ingestion/tests/unit/workflow/test_application_workflow.py](ingestion/tests/unit/workflow/test_application_workflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java](openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java)
- [openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java](openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts)

</details>



The Metadata Ingestion Framework is a Python-based system that extracts metadata from various data sources and ingests it into OpenMetadata. This framework serves as the primary mechanism for connecting external systems like databases, dashboards, pipelines, and storage systems to the OpenMetadata platform. The framework supports over 50 different connectors and provides both standalone execution and Airflow-orchestrated workflows.

For information about the backend services that receive and process this ingested metadata, see [Backend Services](#2). For details about the UI components that display the ingested metadata, see [User Interface](#4).

## Architecture Overview

The ingestion framework operates as a Python package (`openmetadata-ingestion`) [ingestion/pyproject.toml:8-9]() that can be deployed as standalone containers or integrated with Apache Airflow for orchestrated workflows. The framework follows a modular plugin architecture where each data source type has its own connector implementation.

```mermaid
graph TB
    subgraph "External Data Sources"
        DB["Database Sources<br/>MySQL, Snowflake, BigQuery"]
        DASH["Dashboard Sources<br/>Tableau, PowerBI, Looker"]
        PIPE["Pipeline Sources<br/>Airflow, Dagster"]
        STORAGE["Storage Sources<br/>S3, GCS, ADLS"]
    end
    
    subgraph "Ingestion Framework Core"
        MAIN["main.py<br/>Docker Entrypoint"]
        WORKFLOW_MAP["WORKFLOW_MAP<br/>Pipeline Type Router"]
        BASE_WF["BaseWorkflow<br/>ABC"]
        APP_WF["ApplicationWorkflow"]
    end
    
    subgraph "Plugin System"
        DB_PLUGINS["Database Plugins<br/>mysql, snowflake, bigquery"]
        DASH_PLUGINS["Dashboard Plugins<br/>tableau, powerbi, looker"]
        PIPE_PLUGINS["Pipeline Plugins<br/>airflow, dagster"]
    end
    
    subgraph "Deployment Options"
        DOCKER["Docker Container<br/>openmetadata/ingestion"]
        AIRFLOW["Airflow Integration<br/>OpenMetadataHook"]
        STANDALONE["Standalone Execution<br/>metadata CLI"]
    end
    
    subgraph "OpenMetadata Backend"
        REST_API["REST APIs<br/>Jersey/Dropwizard"]
        OMETA["OpenMetadata Client<br/>ometa_api.py"]
    end
    
    DB --> DB_PLUGINS
    DASH --> DASH_PLUGINS
    PIPE --> PIPE_PLUGINS
    STORAGE --> DB_PLUGINS
    
    DB_PLUGINS --> BASE_WF
    DASH_PLUGINS --> BASE_WF
    PIPE_PLUGINS --> BASE_WF
    
    BASE_WF --> WORKFLOW_MAP
    APP_WF --> WORKFLOW_MAP
    
    WORKFLOW_MAP --> MAIN
    
    MAIN --> DOCKER
    MAIN --> AIRFLOW
    MAIN --> STANDALONE
    
    DOCKER --> OMETA
    AIRFLOW --> OMETA
    STANDALONE --> OMETA
    
    OMETA --> REST_API
```

**Ingestion Framework Architecture**

Sources: [ingestion/src/metadata/workflow/base.py:82-106](), [ingestion/pyproject.toml:36-37](), [ingestion/src/metadata/ingestion/ometa/ometa_api.py:70-71]()

## Dependencies and Plugin System

The ingestion framework uses a sophisticated plugin system defined in `setup.py` that allows for modular installation of connectors. The framework supports over 50 different data source types through optional plugin dependencies.

### Base Dependencies

The core framework requires a set of base dependencies that provide essential functionality:

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Core | `pydantic~=2.0`, `sqlalchemy>=2.0.0,<3` | Data modeling and database abstraction [ingestion/setup.py:157-165]() |
| Authentication | `azure-identity`, `boto3`, `google-cloud-secret-manager` | Multi-cloud authentication [ingestion/setup.py:141-148]() |
| Parsing | `antlr4-python3-runtime==4.9.2`, `collate-sqllineage>=2.1.1` | SQL parsing and lineage [ingestion/setup.py:140-166]() |
| Workflow | `Jinja2>=2.11.3`, `PyYAML~=6.0` | Configuration templating [ingestion/setup.py:152-162]() |

### Plugin Architecture

Each data source is implemented as an optional plugin with specific dependencies. Common package groups like `datalake`, `hive`, and `kafka` are shared across multiple connectors [ingestion/setup.py:82-116]().

```mermaid
graph TB
    subgraph "Plugin Categories"
        DB_CAT["Database Plugins"]
        DASH_CAT["Dashboard Plugins"] 
        PIPE_CAT["Pipeline Plugins"]
        STORAGE_CAT["Storage Plugins"]
    end
    
    subgraph "Database Examples"
        MYSQL["mysql<br/>pymysql~=1.0"]
        SNOWFLAKE["snowflake<br/>snowflake-sqlalchemy>=1.6.1"]
        BIGQUERY["bigquery<br/>sqlalchemy-bigquery>=1.15.0"]
        POSTGRES["postgres<br/>psycopg2-binary, geoalchemy2"]
    end
    
    subgraph "Dashboard Examples"
        TABLEAU["tableau<br/>tableauserverclient==0.25"]
        POWERBI["powerbi<br/>msal~=1.2"]
        LOOKER["looker<br/>looker-sdk>=22.20.0"]
    end
    
    subgraph "Common Components"
        DATALAKE["datalake<br/>avro, boto3, pandas, pyarrow"]
        KAFKA["kafka<br/>confluent_kafka, fastavro"]
        HIVE["hive<br/>pyhive, pure-transport"]
    end
    
    DB_CAT --> MYSQL
    DB_CAT --> SNOWFLAKE
    DB_CAT --> BIGQUERY
    DB_CAT --> POSTGRES
    
    DASH_CAT --> TABLEAU
    DASH_CAT --> POWERBI
    DASH_CAT --> LOOKER
    
    STORAGE_CAT --> DATALAKE
    PIPE_CAT --> KAFKA
    DB_CAT --> HIVE
```

**Plugin System Organization**

Sources: [ingestion/setup.py:21-80](), [ingestion/setup.py:82-116](), [ingestion/pyproject.toml:7-10]()

## Containerization and Deployment

The ingestion framework is packaged as Docker containers to provide consistent execution environments. Multiple Dockerfile variants support different use cases.

### Container Variants

| Container Type | Dockerfile | Purpose |
|----------------|------------|---------|
| Airflow Integration | `ingestion/Dockerfile` | Full Airflow 3.x orchestration [ingestion/Dockerfile:3-124]() |
| CI/CD | `ingestion/Dockerfile.ci` | Continuous integration builds with sample data [ingestion/Dockerfile.ci:3-152]() |
| Docker Operator | `ingestion/operators/docker/Dockerfile` | Standalone container execution via DockerOperator [ingestion/operators/docker/Dockerfile:1-125]() |

### Base Container Setup

The containers are built on `apache/airflow:3.2.1-python3.10` [ingestion/Dockerfile:3]() and include comprehensive system dependencies like database drivers (MS SQL, Oracle, DB2) and build tools [ingestion/Dockerfile:8-49]().

```mermaid
graph TB
    subgraph "Base Image"
        AIRFLOW_BASE["apache/airflow:3.2.1-python3.10"]
    end
    
    subgraph "System Dependencies"
        DB_DRIVERS["Database Drivers<br/>msodbcsql18, oracle-instantclient"]
        BUILD_TOOLS["Build Tools<br/>gcc, build-essential, default-jdk"]
        CONN_LIBS["Connection Libraries<br/>libpq-dev, librdkafka-dev, unixodbc"]
    end
    
    subgraph "Python Installation"
        UPGRADE_PIP["pip upgrade<br/>setuptools<81"]
        BASE_DEPS["openmetadata-ingestion"]
        PLUGIN_DEPS["INGESTION_DEPENDENCY<br/>e.g. snowflake, s3"]
        MANAGED_APIS["openmetadata-managed-apis"]
    end
    
    subgraph "Runtime Configuration"
        DB_MIGRATE["airflow db migrate"]
        DAG_GEN["dag_generated_configs"]
        ENV_VARS["LD_LIBRARY_PATH<br/>PIP_NO_CACHE_DIR"]
    end
    
    AIRFLOW_BASE --> DB_DRIVERS
    AIRFLOW_BASE --> BUILD_TOOLS
    AIRFLOW_BASE --> CONN_LIBS
    
    DB_DRIVERS --> UPGRADE_PIP
    BUILD_TOOLS --> UPGRADE_PIP
    CONN_LIBS --> UPGRADE_PIP
    
    UPGRADE_PIP --> BASE_DEPS
    BASE_DEPS --> PLUGIN_DEPS
    PLUGIN_DEPS --> MANAGED_APIS
    
    MANAGED_APIS --> DB_MIGRATE
    DB_MIGRATE --> DAG_GEN
    DAG_GEN --> ENV_VARS
```

**Container Build Process**

Sources: [ingestion/Dockerfile:3-124](), [ingestion/operators/docker/Dockerfile:1-125](), [ingestion/Dockerfile.ci:3-152]()

## Execution Framework

The framework provides a `BaseWorkflow` class that handles initialization, `OpenMetadata` client creation, and status tracking [ingestion/src/metadata/workflow/base.py:82-144]().

### Workflow Lifecycle

```mermaid
graph LR
    subgraph "Initialization"
        INIT["__init__"]
        OM_CLIENT["create_ometa_client"]
        STREAM_LOG["setup_streamable_logging"]
    end

    subgraph "Execution"
        RUN["run()"]
        STEP_EXEC["Step.execute()"]
        METRICS["OperationMetricsState"]
    end

    subgraph "Completion"
        STOP["stop()"]
        STATUS["set_ingestion_pipeline_status"]
        CLEANUP["cleanup_streamable_logging"]
    end

    INIT --> OM_CLIENT
    OM_CLIENT --> STREAM_LOG
    STREAM_LOG --> RUN
    RUN --> STEP_EXEC
    STEP_EXEC --> METRICS
    METRICS --> STOP
    STOP --> STATUS
    STATUS --> CLEANUP
```

**Workflow Execution Lifecycle**

Sources: [ingestion/src/metadata/workflow/base.py:93-144](), [ingestion/src/metadata/workflow/base.py:166-177](), [ingestion/src/metadata/ingestion/ometa/client.py:151-177]()

## Child Pages

For detailed technical information on specific components, see the following child pages:

- [Ingestion Architecture and Core Framework](#3.1) — Explain the topology-driven ingestion framework, `Source` interface, and `TopologyRunnerMixin`.
- [Database Connectors](#3.2) — Detail `CommonDbSourceService`, SQLAlchemy dialect overrides, and multi-database management.
- [Dashboard and BI Connectors](#3.3) — Explain dashboard connector implementations like PowerBI, Tableau, and Looker.
- [Docker Build System and Deployment](#3.4) — Document Dockerfile configurations, `INGESTION_DEPENDENCY` build args, and multi-stage builds.
- [Airflow Integration](#3.5) — Cover the `openmetadata-managed-apis` package, `OpenMetadataHook`, and `OpenMetadataLineageOperator`.
- [Data Profiler and Quality Validations](#3.6) — Document the profiler framework (SQLAlchemy/Pandas), metric computation, and test validations.
- [Storage and Pipeline Connectors](#3.7) — Explain storage (S3, GCS) and pipeline (Airflow, Kafka) connectors, and SQL lineage parsing.

---

