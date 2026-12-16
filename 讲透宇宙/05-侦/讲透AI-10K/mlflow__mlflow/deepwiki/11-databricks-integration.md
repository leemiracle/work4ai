<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 11 Databricks Integration · fetched 2026-11-19 -->

# Databricks Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/generate_protos.py](dev/generate_protos.py)
- [examples/spark_udf/README.md](examples/spark_udf/README.md)
- [examples/spark_udf/spark_udf_with_prebuilt_env.py](examples/spark_udf/spark_udf_with_prebuilt_env.py)
- [mlflow/data/dataset_source_registry.py](mlflow/data/dataset_source_registry.py)
- [mlflow/entities/evaluation_dataset.py](mlflow/entities/evaluation_dataset.py)
- [mlflow/genai/datasets/__init__.py](mlflow/genai/datasets/__init__.py)
- [mlflow/genai/datasets/databricks_evaluation_dataset_source.py](mlflow/genai/datasets/databricks_evaluation_dataset_source.py)
- [mlflow/genai/datasets/entities.py](mlflow/genai/datasets/entities.py)
- [mlflow/genai/datasets/evaluation_dataset.py](mlflow/genai/datasets/evaluation_dataset.py)
- [mlflow/legacy_databricks_cli/configure/provider.py](mlflow/legacy_databricks_cli/configure/provider.py)
- [mlflow/protos/databricks_exception_with_details.proto](mlflow/protos/databricks_exception_with_details.proto)
- [mlflow/protos/databricks_exception_with_details_pb2.py](mlflow/protos/databricks_exception_with_details_pb2.py)
- [mlflow/protos/databricks_exception_with_details_pb2.pyi](mlflow/protos/databricks_exception_with_details_pb2.pyi)
- [mlflow/protos/databricks_tracing.proto](mlflow/protos/databricks_tracing.proto)
- [mlflow/protos/databricks_tracing_pb2.py](mlflow/protos/databricks_tracing_pb2.py)
- [mlflow/protos/databricks_tracing_pb2.pyi](mlflow/protos/databricks_tracing_pb2.pyi)
- [mlflow/protos/unity_catalog_prompt_messages_pb2.pyi](mlflow/protos/unity_catalog_prompt_messages_pb2.pyi)
- [mlflow/pyfunc/dbconnect_artifact_cache.py](mlflow/pyfunc/dbconnect_artifact_cache.py)
- [mlflow/store/artifact/artifact_repo.py](mlflow/store/artifact/artifact_repo.py)
- [mlflow/store/artifact/cloud_artifact_repo.py](mlflow/store/artifact/cloud_artifact_repo.py)
- [mlflow/store/artifact/databricks_artifact_repo.py](mlflow/store/artifact/databricks_artifact_repo.py)
- [mlflow/store/artifact/databricks_artifact_repo_resources.py](mlflow/store/artifact/databricks_artifact_repo_resources.py)
- [mlflow/store/artifact/databricks_models_artifact_repo.py](mlflow/store/artifact/databricks_models_artifact_repo.py)
- [mlflow/store/artifact/local_artifact_repo.py](mlflow/store/artifact/local_artifact_repo.py)
- [mlflow/store/tracking/databricks_rest_store.py](mlflow/store/tracking/databricks_rest_store.py)
- [mlflow/utils/databricks_utils.py](mlflow/utils/databricks_utils.py)
- [mlflow/utils/download_cloud_file_chunk.py](mlflow/utils/download_cloud_file_chunk.py)
- [mlflow/utils/file_utils.py](mlflow/utils/file_utils.py)
- [mlflow/utils/nfs_on_spark.py](mlflow/utils/nfs_on_spark.py)
- [mlflow/utils/request_utils.py](mlflow/utils/request_utils.py)
- [mlflow/utils/rest_utils.py](mlflow/utils/rest_utils.py)
- [mlflow/utils/spark_utils.py](mlflow/utils/spark_utils.py)
- [tests/entities/test_evaluation_dataset.py](tests/entities/test_evaluation_dataset.py)
- [tests/genai/datasets/__init__.py](tests/genai/datasets/__init__.py)
- [tests/genai/datasets/test_databricks_evaluation_dataset_source.py](tests/genai/datasets/test_databricks_evaluation_dataset_source.py)
- [tests/genai/datasets/test_evaluation_dataset.py](tests/genai/datasets/test_evaluation_dataset.py)
- [tests/genai/datasets/test_fluent.py](tests/genai/datasets/test_fluent.py)
- [tests/store/_unity_catalog/conftest.py](tests/store/_unity_catalog/conftest.py)
- [tests/store/artifact/test_artifact_repo.py](tests/store/artifact/test_artifact_repo.py)
- [tests/store/artifact/test_databricks_artifact_repo.py](tests/store/artifact/test_databricks_artifact_repo.py)
- [tests/store/artifact/test_databricks_models_artifact_repo.py](tests/store/artifact/test_databricks_models_artifact_repo.py)
- [tests/store/artifact/test_local_artifact_repo.py](tests/store/artifact/test_local_artifact_repo.py)
- [tests/store/tracking/test_databricks_rest_store.py](tests/store/tracking/test_databricks_rest_store.py)
- [tests/utils/test_databricks_utils.py](tests/utils/test_databricks_utils.py)
- [tests/utils/test_file_utils.py](tests/utils/test_file_utils.py)
- [tests/utils/test_request_utils.py](tests/utils/test_request_utils.py)
- [tests/utils/test_rest_utils.py](tests/utils/test_rest_utils.py)

</details>



This page covers how MLflow integrates with the Databricks platform at a foundational level: how it detects the execution context, resolves credentials, interprets Databricks-specific URIs, and communicates workspace identity through request headers.

This is a PARENT page. For detailed implementation mechanics, refer to the child pages:
- **[Authentication and SDK](#11.1)** — Explain Databricks authentication and SDK usage for API calls. Cover `databricks_utils.py` [mlflow/utils/databricks_utils.py:1-122](), legacy Databricks CLI configuration providers [mlflow/legacy_databricks_cli/configure/provider.py:1-387](), `DatabricksRestStore`, and workspace context management.
- **[Resource Dependencies Detection](#11.2)** — Document automatic detection of Databricks resources in LangChain models. Cover `_detect_databricks_dependencies` and Databricks resource types such as serving endpoints and vector search indexes.
- **[Inference Tables and Model Serving](#11.3)** — Explain Databricks-specific tracing to inference tables and model serving integration. Cover prediction context, `DatabricksModelsArtifactRepository`, Unity Catalog registry, and projects execution.

---

## Core Module: `databricks_utils.py`

The primary entry point for all Databricks integration logic is `mlflow/utils/databricks_utils.py`. It provides utilities for environment detection, credential resolution, and workspace metadata extraction [mlflow/utils/databricks_utils.py:1-122]().

Key entities include:
- **`MlflowCredentialContext`**: A context manager that sets and clears MLflow properties (host, token, username, password) within a Databricks notebook environment using `dbutils` [mlflow/utils/databricks_utils.py:102-121]().
- **`_use_repl_context_if_available`**: A decorator used to retrieve REPL context attributes [mlflow/utils/databricks_utils.py:53-90]().

Sources: [mlflow/utils/databricks_utils.py:1-122](), [tests/utils/test_databricks_utils.py:20-25]()

---

## Execution Context Detection

MLflow uses a layered detection strategy to determine the specific Databricks execution environment. This context dictates which credential providers are prioritized and which metadata is attached to tracking requests [mlflow/utils/databricks_utils.py:53-245]().

### Environment Detection Function Map

| Function | Detection Method | Source |
|---|---|---|
| `is_in_databricks_runtime()` | Checks `DATABRICKS_RUNTIME_VERSION` env var or `/databricks/DBR_VERSION` file | [mlflow/utils/databricks_utils.py:237-245]() |
| `is_in_databricks_notebook()` | Checks Spark property `spark.databricks.notebook.id` or ACL root path | [mlflow/utils/databricks_utils.py:196-203]() |
| `is_in_databricks_job()` | Validates both Job ID and Job Run ID are present | [mlflow/utils/databricks_utils.py:206-211]() |
| `is_in_databricks_model_serving_environment()` | Checks `IS_IN_DB_MODEL_SERVING_ENV` env var | [mlflow/utils/databricks_utils.py:213-219]() |
| `is_mlflow_tracing_enabled_in_model_serving()` | Checks `ENABLE_MLFLOW_TRACING` env var | [mlflow/utils/databricks_utils.py:222-227]() |

Sources: [mlflow/utils/databricks_utils.py:53-90](), [mlflow/utils/databricks_utils.py:196-227](), [mlflow/utils/databricks_utils.py:237-245]()

---

## Credential Resolution

MLflow supports multiple authentication mechanisms, prioritizing secure environment-based credentials and falling back to local profiles. It optionally leverages the `databricks-sdk` (`WorkspaceClient`) if `MLFLOW_ENABLE_DB_SDK` is enabled [mlflow/environment_variables.py:26-28]().

For deeper details on client authentication, config providers, and workspace context management, see [Authentication and SDK](#11.1).

### Credential Resolution Flow

Diagram: Credential resolution architecture flow
```mermaid
graph TD
    A["get_databricks_host_creds()"] --> B{"MLFLOW_ENABLE_DB_SDK?"}
    B -- "True" --> C["databricks.sdk.WorkspaceClient()"]
    C -- "Success" --> D["MlflowHostCreds(use_databricks_sdk=True)"]
    C -- "Fail" --> E["_get_databricks_creds_config() (Legacy)"]
    B -- "False" --> E
    E --> F["DatabricksConfigProvider Chain"]
    F --> G["SparkTaskContextConfigProvider"]
    F --> H["EnvironmentVariableConfigProvider"]
    F --> I["ProfileConfigProvider"]
    F --> J["DatabricksModelServingConfigProvider"]
    G -- "Valid" --> K["DatabricksConfig"]
    H -- "Valid" --> K
    I -- "Valid" --> K
    J -- "Valid" --> K
    K --> L["MlflowHostCreds(use_databricks_sdk=False)"]
    D --> M["Return MlflowHostCreds"]
    L --> M
```
Sources: [mlflow/utils/databricks_utils.py:737-827](), [mlflow/legacy_databricks_cli/configure/provider.py:194-387](), [tests/utils/test_databricks_utils.py:77-134]()

---

## URI and Workspace Handling

MLflow uses URI schemes to identify Databricks backends, profiles, and secret scopes [mlflow/utils/uri.py:42-45]().

- **`is_databricks_uri(uri)`**: Returns `True` if the scheme is `databricks` or starts with `databricks://` [mlflow/utils/uri.py:44-45]().
- **`get_db_info_from_uri(uri)`**: Extracts the profile and secret scope key prefix from a `databricks://` URI [mlflow/utils/uri.py:43-43]().

Workspace isolation is managed via `MLFLOW_ENABLE_WORKSPACES` [mlflow/environment_variables.py:116-116](). When enabled, the `WORKSPACE_HEADER_NAME` is attached to outgoing HTTP requests [mlflow/utils/rest_utils.py:165-167]().

Sources: [mlflow/utils/uri.py:42-45](), [mlflow/environment_variables.py:116-116](), [mlflow/utils/rest_utils.py:165-167]()

---

## Resource Detection, Tracing, and Model Serving

Databricks integrations extend beyond simple credential management into advanced GenAI feature detection, inference tables, and remote artifact repositories.

- **Resource Dependencies**: Automatic scanning of LangChain and GenAI models for Databricks serving endpoints, vector search indexes, and Unity Catalog functions. For details, see [Resource Dependencies Detection](#11.2).
- **Inference Tables & Tracing**: Capturing traces and streaming payloads to Databricks inference tables during model serving. For details, see [Inference Tables and Model Serving](#11.3).
- **Artifact Repositories**: The `DatabricksArtifactRepository` [mlflow/store/artifact/databricks_artifact_repo.py:98-109]() handles storage operations on access-controlled `dbfs:/databricks/mlflow-tracking` locations. It fetches signed access URIs for cloud storage from the MLflow service.

### Databricks Component Architecture

Diagram: Databricks component and storage architecture
```mermaid
graph TD
    subgraph "Tracking and Tracing"
        A["MlflowClient"] --> B["DatabricksRestStore"]
        B --> C["mlflow.utils.rest_utils.http_request()"]
    end

    subgraph "Artifact Management"
        D["mlflow.store.artifact.artifact_repo.ArtifactRepository"] --> E["mlflow.store.artifact.databricks_artifact_repo.DatabricksArtifactRepository"]
        E --> F["mlflow.store.artifact.cloud_artifact_repo.CloudArtifactRepository"]
        F --> G["_upload_to_cloud()"]
        F --> H["_download_artifacts()"]
    end

    subgraph "Environment Context"
        C --> I["mlflow.utils.workspace_context.get_request_workspace()"]
        E --> J["mlflow.utils.databricks_utils.get_databricks_host_creds()"]
    end

    subgraph "Artifact Transfer"
        G --> K["mlflow.utils.request_utils.cloud_storage_http_request()"]
        H --> K
        K --> L["mlflow.utils.request_utils.download_chunk()"]
    end
```
Sources: [mlflow/store/artifact/databricks_artifact_repo.py:98-109](), [mlflow/store/artifact/cloud_artifact_repo.py:96-105](), [mlflow/utils/request_utils.py:118-144]()

---

