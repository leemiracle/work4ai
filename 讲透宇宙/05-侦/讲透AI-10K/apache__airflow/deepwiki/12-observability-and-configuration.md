<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 12 Observability and Configuration · fetched 2026-11-19 -->

# Observability and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/newsfragments/68917.bugfix.rst](airflow-core/newsfragments/68917.bugfix.rst)
- [airflow-core/newsfragments/71968.bugfix.rst](airflow-core/newsfragments/71968.bugfix.rst)
- [airflow-core/src/airflow/api_fastapi/main.py](airflow-core/src/airflow/api_fastapi/main.py)
- [airflow-core/src/airflow/configuration.py](airflow-core/src/airflow/configuration.py)
- [airflow-core/src/airflow/providers_manager.py](airflow-core/src/airflow/providers_manager.py)
- [airflow-core/src/airflow/secrets/__init__.py](airflow-core/src/airflow/secrets/__init__.py)
- [airflow-core/src/airflow/secrets/base_secrets.py](airflow-core/src/airflow/secrets/base_secrets.py)
- [airflow-core/tests/unit/always/test_providers_manager.py](airflow-core/tests/unit/always/test_providers_manager.py)
- [airflow-core/tests/unit/always/test_secrets.py](airflow-core/tests/unit/always/test_secrets.py)
- [airflow-core/tests/unit/always/test_secrets_backends.py](airflow-core/tests/unit/always/test_secrets_backends.py)
- [airflow-core/tests/unit/core/test_configuration.py](airflow-core/tests/unit/core/test_configuration.py)
- [airflow-core/tests/unit/serialization/definitions/test_deadline.py](airflow-core/tests/unit/serialization/definitions/test_deadline.py)
- [devel-common/src/tests_common/test_utils/fake_secrets_backend.py](devel-common/src/tests_common/test_utils/fake_secrets_backend.py)
- [providers/amazon/tests/unit/amazon/aws/transfers/test_s3_to_sql.py](providers/amazon/tests/unit/amazon/aws/transfers/test_s3_to_sql.py)
- [scripts/ci/prek/check_secrets_search_path_sync.py](scripts/ci/prek/check_secrets_search_path_sync.py)
- [scripts/ci/prek/check_shared_distributions_usage.py](scripts/ci/prek/check_shared_distributions_usage.py)
- [scripts/in_container/run_check_default_configuration.py](scripts/in_container/run_check_default_configuration.py)
- [shared/configuration/src/airflow_shared/configuration/parser.py](shared/configuration/src/airflow_shared/configuration/parser.py)
- [shared/configuration/tests/configuration/test_parser.py](shared/configuration/tests/configuration/test_parser.py)
- [shared/providers_discovery/src/airflow_shared/providers_discovery/providers_discovery.py](shared/providers_discovery/src/airflow_shared/providers_discovery/providers_discovery.py)
- [shared/providers_discovery/tests/providers_discovery/test_providers_discovery.py](shared/providers_discovery/tests/providers_discovery/test_providers_discovery.py)
- [shared/secrets_backend/src/airflow_shared/secrets_backend/base.py](shared/secrets_backend/src/airflow_shared/secrets_backend/base.py)
- [shared/secrets_backend/tests/secrets_backend/test_base.py](shared/secrets_backend/tests/secrets_backend/test_base.py)
- [task-sdk/src/airflow/sdk/bases/secrets_backend.py](task-sdk/src/airflow/sdk/bases/secrets_backend.py)
- [task-sdk/src/airflow/sdk/configuration.py](task-sdk/src/airflow/sdk/configuration.py)
- [task-sdk/src/airflow/sdk/execution_time/secrets/__init__.py](task-sdk/src/airflow/sdk/execution_time/secrets/__init__.py)
- [task-sdk/src/airflow/sdk/providers_manager_runtime.py](task-sdk/src/airflow/sdk/providers_manager_runtime.py)
- [task-sdk/tests/task_sdk/test_configuration.py](task-sdk/tests/task_sdk/test_configuration.py)
- [task-sdk/tests/task_sdk/test_providers_manager_runtime.py](task-sdk/tests/task_sdk/test_providers_manager_runtime.py)

</details>



This section provides a high-level overview of Apache Airflow’s internal systems responsible for controlling runtime behavior and system observability. As a PARENT page, it summarizes the architecture of Airflow's configuration management, logging pipeline, and metrics/tracing stack. For in-depth technical details, implementation specifics, and configuration references, refer to the child pages: [Configuration System](#12.1), [Logging Architecture](#12.2), and [Metrics and Tracing](#12.3).

---

## Configuration System

Airflow's configuration system is hierarchical and extensible, offering a robust mechanism for managing default values, provider-specific enhancements, environment variable overrides, and runtime dynamic changes. At its core, options are defined declaratively in a YAML template file [airflow-core/src/airflow/config_templates/config.yml:1-100](). 

Runtime configuration management is handled by `AirflowConfigParser`, which subclasses `_SharedAirflowConfigParser` from the shared configuration library [airflow-core/src/airflow/configuration.py:38-41](), [shared/configuration/src/airflow_shared/configuration/parser.py:34-45](). It supports dynamic loading of provider configurations via `ProvidersManager`, deprecation warnings, and environment variable overrides prefixed with `AIRFLOW__`. A parallel parser, `AirflowSDKConfigParser`, exists within the Task SDK to manage authoring and execution settings with a minimal footprint [task-sdk/src/airflow/sdk/configuration.py:119-150]().

### Diagram: Configuration Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInput["User sets env var AIRFLOW__CORE__PARALLELISM=64"]
    end

    subgraph "Code Entity Space"
        EnvVar["os.environ"]
        ConfigYML["airflow-core/src/airflow/config_templates/config.yml"]
        SharedParser["_SharedAirflowConfigParser"]
        AirflowParser["AirflowConfigParser"]
        ProvidersMgr["ProvidersManager"]
        SDKParser["AirflowSDKConfigParser"]
    end

    UserInput --> EnvVar
    ProvidersMgr --> ConfigYML
    SharedParser --> ConfigYML
    AirflowParser --> SharedParser
    AirflowParser --> EnvVar
    AirflowParser --> ProvidersMgr
    SDKParser --> SharedParser
```
Sources: [airflow-core/src/airflow/configuration.py:38-41](), [airflow-core/src/airflow/config_templates/config.yml:1-100](), [shared/configuration/src/airflow_shared/configuration/parser.py:34-45](), [task-sdk/src/airflow/sdk/configuration.py:119-150]()

For comprehensive details, see [Configuration System](#12.1).

---

## Logging Architecture

The logging subsystem in Airflow is designed to provide extensive visibility and durability of workflow and system logs with a focus on structured, secure, and extensible logging. It leverages `structlog` for structured key-value log emission [shared/logging/src/airflow_shared/logging/structlog.py:102-173]().

Task logs are captured via a handler hierarchy starting with `FileTaskHandler` for local disk writes [airflow-core/src/airflow/config_templates/airflow_local_settings.py:70-90](), while remote log backends (such as S3, GCS, CloudWatch, and Elasticsearch) are dynamically loaded to stream logs to cloud storage [airflow-core/src/airflow/config_templates/airflow_local_settings.py:170-190](). A secrets masker automatically redacts sensitive information prior to emission [task-sdk/src/airflow/sdk/log.py:50-85]().

### Diagram: Logging Pipeline Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        TaskRun["Task execution logs emitted"]
    end

    subgraph "Code Entity Space"
        TaskExecution["Task Execution Context"]
        StructlogLogger["structlog.get_logger()"]
        LogProcessors["logging_processors()"]
        SecretsMasker["mask_secret()"]
        RemoteHandler["RemoteLogIO"]
        LocalFileHandler["FileTaskHandler"]
    end

    TaskRun --> TaskExecution
    TaskExecution --> StructlogLogger
    StructlogLogger --> LogProcessors
    LogProcessors --> SecretsMasker
    SecretsMasker --> RemoteHandler
    SecretsMasker --> LocalFileHandler
```
Sources: [shared/logging/src/airflow_shared/logging/structlog.py:102-173](), [airflow-core/src/airflow/config_templates/airflow_local_settings.py:70-90](), [airflow-core/src/airflow/config_templates/airflow_local_settings.py:170-190](), [task-sdk/src/airflow/sdk/log.py:50-85]()

For full design and configurations, see [Logging Architecture](#12.2).

---

### UI Configuration and Observability

Airflow’s observability stack also incorporates emitting operational metrics and distributed tracing. Metrics track task successes/failures, scheduler heartbeats, and DAG processing events [shared/observability/src/airflow_shared/observability/metrics/metrics_template.yaml:1-50](). Tracing is implemented using OpenTelemetry (OTEL) standards for cross-component correlation.

The REST API exposes UI configuration parameters via the `/config` endpoint [airflow-core/src/airflow/api_fastapi/core_api/routes/ui/config.py:40-64]():

| Property Name           | Description                                       | Config Reference               |
|-------------------------|-------------------------------------------------|-------------------------------|
| `instance_name`          | Custom display name of the Airflow instance      | `[api] instance_name`          |
| `theme`                  | JSON object with UI design tokens (colors, etc.)| `[api] theme`                  |
| `auto_refresh_interval`  | UI polling interval in milliseconds              | `[api] auto_refresh_interval` |
| `enable_swagger_ui`      | Show/hide Swagger API documentation UI           | `[api] enable_swagger_ui`      |
| `hide_paused_dags_by_default` | Default filter setting in the DAGs view     | `[api] hide_paused_dags_by_default` |

Sources: [shared/observability/src/airflow_shared/observability/metrics/metrics_template.yaml:1-50](), [airflow-core/src/airflow/api_fastapi/core_api/routes/ui/config.py:40-64]()

For detailed information on metrics emission, tracing setup, and shared observability components, refer to [Metrics and Tracing](#12.3).

---

## Summary

Airflow's observability and configuration systems provide a modular foundation for managing runtime behavior and monitoring workflow execution. The configuration system unites declarative defaults, environment variable overrides, and provider extensions. Concurrently, the observability stack ensures robust local/remote logging, rich metric instrumentation, and distributed tracing capabilities.

---

## Links to Child Pages

- [Configuration System](#12.1) — Detailed documentation of `config.yml` layout, `AirflowConfigParser`, environment variable overrides, and the configuration API endpoint.
- [Logging Architecture](#12.2) — In-depth exploration of log handler hierarchy, structured logging via `structlog`, remote backends, and log reader API.
- [Metrics and Tracing](#12.3) — Covers StatsD metrics, OpenTelemetry tracing, shared observability libraries, and metric templates.

---

Sources:  
- [airflow-core/src/airflow/configuration.py:38-41]()  
- [airflow-core/src/airflow/config_templates/config.yml:1-100]()  
- [shared/configuration/src/airflow_shared/configuration/parser.py:34-45]()  
- [task-sdk/src/airflow/sdk/configuration.py:119-150]()  
- [task-sdk/src/airflow/sdk/log.py:50-85]()  
- [airflow-core/src/airflow/config_templates/airflow_local_settings.py:70-90]()  
- [airflow-core/src/airflow/config_templates/airflow_local_settings.py:170-190]()  
- [shared/logging/src/airflow_shared/logging/structlog.py:102-173]()  
- [shared/observability/src/airflow_shared/observability/metrics/metrics_template.yaml:1-50]()  
- [airflow-core/src/airflow/api_fastapi/core_api/routes/ui/config.py:40-64]()

---

