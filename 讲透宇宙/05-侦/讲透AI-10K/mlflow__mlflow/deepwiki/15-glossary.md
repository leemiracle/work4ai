<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/requirements.txt](dev/requirements.txt)
- [dev/update_ml_package_versions.py](dev/update_ml_package_versions.py)
- [dev/update_requirements.py](dev/update_requirements.py)
- [docs/api_reference/api_inventory.txt](docs/api_reference/api_inventory.txt)
- [docs/api_reference/source/conf.py](docs/api_reference/source/conf.py)
- [docs/api_reference/source/rest-api.rst](docs/api_reference/source/rest-api.rst)
- [docs/api_reference/source/testcode_block.py](docs/api_reference/source/testcode_block.py)
- [mlflow/__init__.py](mlflow/__init__.py)
- [mlflow/entities/__init__.py](mlflow/entities/__init__.py)
- [mlflow/entities/span.py](mlflow/entities/span.py)
- [mlflow/entities/span_event.py](mlflow/entities/span_event.py)
- [mlflow/entities/span_status.py](mlflow/entities/span_status.py)
- [mlflow/entities/trace.py](mlflow/entities/trace.py)
- [mlflow/entities/trace_data.py](mlflow/entities/trace_data.py)
- [mlflow/entities/trace_info.py](mlflow/entities/trace_info.py)
- [mlflow/entities/trace_status.py](mlflow/entities/trace_status.py)
- [mlflow/genai/evaluation/base.py](mlflow/genai/evaluation/base.py)
- [mlflow/genai/evaluation/constant.py](mlflow/genai/evaluation/constant.py)
- [mlflow/genai/evaluation/entities.py](mlflow/genai/evaluation/entities.py)
- [mlflow/genai/evaluation/harness.py](mlflow/genai/evaluation/harness.py)
- [mlflow/genai/evaluation/utils.py](mlflow/genai/evaluation/utils.py)
- [mlflow/genai/judges/__init__.py](mlflow/genai/judges/__init__.py)
- [mlflow/genai/judges/builtin.py](mlflow/genai/judges/builtin.py)
- [mlflow/genai/judges/instructions_judge/__init__.py](mlflow/genai/judges/instructions_judge/__init__.py)
- [mlflow/genai/judges/make_judge.py](mlflow/genai/judges/make_judge.py)
- [mlflow/genai/judges/prompts/tool_call_correctness.py](mlflow/genai/judges/prompts/tool_call_correctness.py)
- [mlflow/genai/judges/prompts/tool_call_efficiency.py](mlflow/genai/judges/prompts/tool_call_efficiency.py)
- [mlflow/genai/judges/utils/formatting_utils.py](mlflow/genai/judges/utils/formatting_utils.py)
- [mlflow/genai/scorers/__init__.py](mlflow/genai/scorers/__init__.py)
- [mlflow/genai/scorers/base.py](mlflow/genai/scorers/base.py)
- [mlflow/genai/scorers/builtin_scorers.py](mlflow/genai/scorers/builtin_scorers.py)
- [mlflow/genai/scorers/validation.py](mlflow/genai/scorers/validation.py)
- [mlflow/genai/utils/display_utils.py](mlflow/genai/utils/display_utils.py)
- [mlflow/genai/utils/trace_utils.py](mlflow/genai/utils/trace_utils.py)
- [mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java](mlflow/java/client/src/main/java/org/mlflow/api/proto/Service.java)
- [mlflow/ml-package-versions.yml](mlflow/ml-package-versions.yml)
- [mlflow/ml_package_versions.py](mlflow/ml_package_versions.py)
- [mlflow/models/model.py](mlflow/models/model.py)
- [mlflow/models/rag_signatures.py](mlflow/models/rag_signatures.py)
- [mlflow/models/resources.py](mlflow/models/resources.py)
- [mlflow/models/signature.py](mlflow/models/signature.py)
- [mlflow/models/utils.py](mlflow/models/utils.py)
- [mlflow/protos/service.proto](mlflow/protos/service.proto)
- [mlflow/protos/service_pb2.py](mlflow/protos/service_pb2.py)
- [mlflow/protos/service_pb2.pyi](mlflow/protos/service_pb2.pyi)
- [mlflow/pyfunc/__init__.py](mlflow/pyfunc/__init__.py)
- [mlflow/pyfunc/context.py](mlflow/pyfunc/context.py)
- [mlflow/pyfunc/model.py](mlflow/pyfunc/model.py)
- [mlflow/pyfunc/scoring_server/client.py](mlflow/pyfunc/scoring_server/client.py)
- [mlflow/pyfunc/utils/data_validation.py](mlflow/pyfunc/utils/data_validation.py)
- [mlflow/server/handlers.py](mlflow/server/handlers.py)
- [mlflow/store/tracking/abstract_store.py](mlflow/store/tracking/abstract_store.py)
- [mlflow/store/tracking/gateway/abstract_mixin.py](mlflow/store/tracking/gateway/abstract_mixin.py)
- [mlflow/store/tracking/gateway/config_resolver.py](mlflow/store/tracking/gateway/config_resolver.py)
- [mlflow/store/tracking/gateway/entities.py](mlflow/store/tracking/gateway/entities.py)
- [mlflow/store/tracking/gateway/rest_mixin.py](mlflow/store/tracking/gateway/rest_mixin.py)
- [mlflow/store/tracking/gateway/sqlalchemy_mixin.py](mlflow/store/tracking/gateway/sqlalchemy_mixin.py)
- [mlflow/store/tracking/rest_store.py](mlflow/store/tracking/rest_store.py)
- [mlflow/store/tracking/sqlalchemy_store.py](mlflow/store/tracking/sqlalchemy_store.py)
- [mlflow/tracing/constant.py](mlflow/tracing/constant.py)
- [mlflow/tracing/destination.py](mlflow/tracing/destination.py)
- [mlflow/tracing/export/inference_table.py](mlflow/tracing/export/inference_table.py)
- [mlflow/tracing/export/mlflow_v3.py](mlflow/tracing/export/mlflow_v3.py)
- [mlflow/tracing/fluent.py](mlflow/tracing/fluent.py)
- [mlflow/tracing/processor/base_mlflow.py](mlflow/tracing/processor/base_mlflow.py)
- [mlflow/tracing/processor/inference_table.py](mlflow/tracing/processor/inference_table.py)
- [mlflow/tracing/processor/mlflow_v3.py](mlflow/tracing/processor/mlflow_v3.py)
- [mlflow/tracing/provider.py](mlflow/tracing/provider.py)
- [mlflow/tracing/trace_manager.py](mlflow/tracing/trace_manager.py)
- [mlflow/tracing/utils/__init__.py](mlflow/tracing/utils/__init__.py)
- [mlflow/tracking/fluent.py](mlflow/tracking/fluent.py)
- [mlflow/types/schema.py](mlflow/types/schema.py)
- [mlflow/types/type_hints.py](mlflow/types/type_hints.py)
- [mlflow/types/utils.py](mlflow/types/utils.py)
- [mlflow/utils/proto_json_utils.py](mlflow/utils/proto_json_utils.py)
- [mlflow/utils/search_logged_model_utils.py](mlflow/utils/search_logged_model_utils.py)
- [requirements/core-requirements.yaml](requirements/core-requirements.yaml)
- [requirements/doc-requirements.txt](requirements/doc-requirements.txt)
- [requirements/extra-ml-requirements.txt](requirements/extra-ml-requirements.txt)
- [requirements/gateway-requirements.yaml](requirements/gateway-requirements.yaml)
- [requirements/skinny-requirements.yaml](requirements/skinny-requirements.yaml)
- [requirements/tracing-requirements.yaml](requirements/tracing-requirements.yaml)
- [tests/autologging/test_autologging_utils.py](tests/autologging/test_autologging_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/entities/test_span.py](tests/entities/test_span.py)
- [tests/entities/test_span_auto_extract_attachments.py](tests/entities/test_span_auto_extract_attachments.py)
- [tests/entities/test_span_event.py](tests/entities/test_span_event.py)
- [tests/entities/test_span_status.py](tests/entities/test_span_status.py)
- [tests/entities/test_trace.py](tests/entities/test_trace.py)
- [tests/entities/test_trace_data.py](tests/entities/test_trace_data.py)
- [tests/entities/test_trace_info.py](tests/entities/test_trace_info.py)
- [tests/genai/evaluate/test_entities.py](tests/genai/evaluate/test_entities.py)
- [tests/genai/evaluate/test_evaluation.py](tests/genai/evaluate/test_evaluation.py)
- [tests/genai/evaluate/test_pytest_integration.py](tests/genai/evaluate/test_pytest_integration.py)
- [tests/genai/evaluate/test_utils.py](tests/genai/evaluate/test_utils.py)
- [tests/genai/judges/test_builtin.py](tests/genai/judges/test_builtin.py)
- [tests/genai/judges/test_custom_prompt_judge.py](tests/genai/judges/test_custom_prompt_judge.py)
- [tests/genai/judges/test_make_judge.py](tests/genai/judges/test_make_judge.py)
- [tests/genai/judges/utils/test_formatting_utils.py](tests/genai/judges/utils/test_formatting_utils.py)
- [tests/genai/scorers/test_builtin_scorers.py](tests/genai/scorers/test_builtin_scorers.py)
- [tests/genai/scorers/test_validation.py](tests/genai/scorers/test_validation.py)
- [tests/genai/utils/test_display_utils.py](tests/genai/utils/test_display_utils.py)
- [tests/genai/utils/test_trace_utils.py](tests/genai/utils/test_trace_utils.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/models/test_resources.py](tests/models/test_resources.py)
- [tests/models/test_signature.py](tests/models/test_signature.py)
- [tests/models/test_utils.py](tests/models/test_utils.py)
- [tests/pyfunc/test_model_export_with_class_and_artifacts.py](tests/pyfunc/test_model_export_with_class_and_artifacts.py)
- [tests/pyfunc/test_model_export_with_loader_module_and_data_path.py](tests/pyfunc/test_model_export_with_loader_module_and_data_path.py)
- [tests/pyfunc/test_pyfunc_model_with_type_hints.py](tests/pyfunc/test_pyfunc_model_with_type_hints.py)
- [tests/pyfunc/test_pyfunc_schema_enforcement.py](tests/pyfunc/test_pyfunc_schema_enforcement.py)
- [tests/pyfunc/test_spark.py](tests/pyfunc/test_spark.py)
- [tests/server/test_handlers.py](tests/server/test_handlers.py)
- [tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py](tests/store/tracking/sqlalchemy_store/test_sqlalchemy_store_runs.py)
- [tests/store/tracking/test_gateway_sql_store.py](tests/store/tracking/test_gateway_sql_store.py)
- [tests/store/tracking/test_rest_store.py](tests/store/tracking/test_rest_store.py)
- [tests/tracing/export/test_inference_table_exporter.py](tests/tracing/export/test_inference_table_exporter.py)
- [tests/tracing/export/test_mlflow_v3_exporter.py](tests/tracing/export/test_mlflow_v3_exporter.py)
- [tests/tracing/helper.py](tests/tracing/helper.py)
- [tests/tracing/processor/test_inference_table_processor.py](tests/tracing/processor/test_inference_table_processor.py)
- [tests/tracing/processor/test_mlflow_v3_processor.py](tests/tracing/processor/test_mlflow_v3_processor.py)
- [tests/tracing/test_fluent.py](tests/tracing/test_fluent.py)
- [tests/tracing/test_provider.py](tests/tracing/test_provider.py)
- [tests/tracing/test_trace_manager.py](tests/tracing/test_trace_manager.py)
- [tests/tracing/utils/test_utils.py](tests/tracing/utils/test_utils.py)
- [tests/tracking/fluent/test_fluent.py](tests/tracking/fluent/test_fluent.py)
- [tests/tracking/fluent/test_fluent_autolog.py](tests/tracking/fluent/test_fluent_autolog.py)
- [tests/tracking/test_rest_tracking.py](tests/tracking/test_rest_tracking.py)
- [tests/types/test_schema.py](tests/types/test_schema.py)
- [tests/types/test_type_hints.py](tests/types/test_type_hints.py)
- [tests/utils/test_proto_json_utils.py](tests/utils/test_proto_json_utils.py)

</details>





## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the MLflow codebase, providing direct code pointers to relevant classes, functions, and files to assist developers and technical users navigating the repository.

---

## Core System Concepts

### Tracking Server
The centralized service that provides a REST API for logging and querying experiments, runs, metrics, parameters, and artifacts.
*   **Implementation**: The server uses Flask handlers to route requests to backend stores. Handlers parse Protobuf requests and interact with the tracking store implementations. [mlflow/store/tracking/sqlalchemy_store.py:122-132](), [mlflow/server/handlers.py:1-20]()
*   **REST Store**: A client-side implementation of the tracking store that communicates with a remote tracking server via HTTP. [mlflow/store/tracking/rest_store.py:1-1]()

### Fluent API
A high-level, stateful Python API designed for ease of use in notebooks and scripts. It manages an "active run" in the background using thread-local storage. [mlflow/tracking/fluent.py:1-4]()
*   **Key Functions**: `mlflow.start_run()`, `mlflow.log_param()`, `mlflow.set_experiment()`. [mlflow/tracking/fluent.py:144-194]()
*   **State Management**: Uses `_active_run_stack` (a `ThreadLocalVariable`) to handle nested runs. [mlflow/tracking/fluent.py:128-128]()

### MlflowClient
A low-level, stateless CRUD interface for MLflow entities. Unlike the Fluent API, it requires explicit IDs for most operations. [docs/api_reference/api_inventory.txt:31-31]()
*   **Initialization**: Manages sub-clients like `TrackingServiceClient`, `ModelRegistryClient`, and `WorkspaceProviderClient`. [mlflow/tracking/_tracking_service/client.py:124-127]()

Sources: [mlflow/store/tracking/sqlalchemy_store.py:122-132](), [mlflow/server/handlers.py:1-20](), [mlflow/store/tracking/rest_store.py:1-1](), [mlflow/tracking/fluent.py:1-4](), [mlflow/tracking/fluent.py:144-194](), [mlflow/tracking/fluent.py:128-128](), [docs/api_reference/api_inventory.txt:31-31](), [mlflow/tracking/_tracking_service/client.py:124-127]()

---

## Data Models and Entities

### Experiment
A group of runs for a specific task. Every run belongs to one experiment. [mlflow/tracking/fluent.py:144-149]()
*   **Database Model**: `SqlExperiment`. [mlflow/store/tracking/sqlalchemy_store.py:139-139]()

### Run
A single execution of data science code. Captures parameters, metrics, tags, and artifacts. [mlflow/tracking/fluent.py:29-32]()
*   **Database Model**: `SqlRun`. [mlflow/store/tracking/sqlalchemy_store.py:160-160]()

### Trace
A collection of Spans representing the execution flow of a GenAI application or complex function. [mlflow/entities/trace.py:74-74]()
*   **Trace Info**: Metadata about the trace stored in `SqlTraceInfo`. [mlflow/store/tracking/sqlalchemy_store.py:166-166]()
*   **Trace Data**: The actual span data (tree structure) associated with a trace. [mlflow/entities/trace.py:74-74]()

### Model Flavor
A convention for saving and loading models from specific ML libraries (e.g., `sklearn`, `pytorch`). [mlflow/ml-package-versions.yml:1-30]()
*   **PyFunc**: The "universal" flavor that allows any model to be loaded as a generic Python function. [mlflow/pyfunc/__init__.py:1-13]()
*   **Flavor Registry**: Flavors are defined by their `loader_module` in the `MLmodel` file. [mlflow/pyfunc/__init__.py:127-132]()

Sources: [mlflow/tracking/fluent.py:144-149](), [mlflow/store/tracking/sqlalchemy_store.py:139-139](), [mlflow/tracking/fluent.py:29-32](), [mlflow/store/tracking/sqlalchemy_store.py:160-160](), [mlflow/entities/trace.py:74-74](), [mlflow/store/tracking/sqlalchemy_store.py:166-166](), [mlflow/ml-package-versions.yml:1-30](), [mlflow/pyfunc/__init__.py:1-13](), [mlflow/pyfunc/__init__.py:127-132]()

---

## Storage Architecture and Concept Mapping

MLflow separates metadata storage from large file (artifact) storage.

### Tracking Store
Handles metadata like metrics, params, and run info.
*   **SqlAlchemyStore**: Uses SQLAlchemy to support SQL databases (SQLite, MySQL, PostgreSQL, MSSQL). [mlflow/store/tracking/sqlalchemy_store.py:1-30](), [mlflow/store/tracking/sqlalchemy_store.py:131-131]()
*   **FileStore**: A local filesystem-based storage implementation. [tests/tracking/test_rest_tracking.py:135-135]()
*   **AbstractStore**: The base class defining the interface for all tracking backends. [mlflow/store/tracking/abstract_store.py:130-130]()

### Artifact Repository
Handles large files like model weights, plots, and datasets.
*   **Implementations**: Includes `ArtifactRepository` base class and cloud-specific implementations. [mlflow/store/artifact/artifact_repository_registry.py:1-1]()
*   **Registry**: `artifact_repository_registry` routes URIs (e.g., `s3://`, `dbfs:/`) to the correct implementation. [mlflow/store/tracking/sqlalchemy_store.py:118-118]()

### Natural Language to Code Entity Mapping (Core Entities)

The following diagram bridges conceptual system names with their implementation classes and file locations.

**System to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Experiment["Experiment"]
        Run["Run"]
        Param["Parameter"]
        Metric["Metric"]
        Trace["Trace"]
        Prompt["Prompt"]
        Model["Logged Model"]
    end

    subgraph "Code Entity Space"
        SqlExp["SqlExperiment (mlflow/store/tracking/sqlalchemy_store.py)"]
        SqlR["SqlRun (mlflow/store/tracking/sqlalchemy_store.py)"]
        SqlP["SqlParam (mlflow/store/tracking/sqlalchemy_store.py)"]
        SqlM["SqlMetric (mlflow/store/tracking/sqlalchemy_store.py)"]
        SqlTI["SqlTraceInfo (mlflow/store/tracking/sqlalchemy_store.py)"]
        SqlLM["SqlLoggedModel (mlflow/store/tracking/sqlalchemy_store.py)"]
        
        EntExp["Experiment (mlflow/entities/experiment.py)"]
        EntRun["Run (mlflow/entities/run.py)"]
        EntTrace["Trace (mlflow/entities/trace.py)"]
        EntPrompt["PromptVersion (mlflow/entities/model_registry/prompt_version.py)"]
        EntLM["LoggedModel (mlflow/entities/logged_model.py)"]
    end

    Experiment --> EntExp
    EntExp --> SqlExp
    Run --> EntRun
    EntRun --> SqlR
    Param --> SqlP
    Metric --> SqlM
    Trace --> EntTrace
    EntTrace --> SqlTI
    Prompt --> EntPrompt
    Model --> EntLM
    EntLM --> SqlLM
```
Sources: [mlflow/store/tracking/sqlalchemy_store.py:1-172](), [tests/tracking/test_rest_tracking.py:135-135](), [mlflow/store/tracking/abstract_store.py:130-130](), [mlflow/store/artifact/artifact_repository_registry.py:1-1](), [mlflow/store/tracking/sqlalchemy_store.py:118-118](), [mlflow/entities/experiment.py:1-1](), [mlflow/entities/run.py:1-1](), [mlflow/entities/trace.py:1-1](), [mlflow/entities/model_registry/prompt_version.py:1-1](), [mlflow/entities/logged_model.py:1-1]()

---

## Infrastructure, Tooling, and Request Lifecycle

### Package Variants
MLflow is distributed in variants controlled by environment flags and separate package definitions. [mlflow/version.py:29]()
1.  **mlflow**: The full package. Defined in `pyproject.toml`. [mlflow/__init__.py:43-54]()
2.  **mlflow-skinny**: Lightweight version with minimal dependencies. [mlflow/version.py:29]()
3.  **mlflow-tracing**: SDK-only variant for observability. [mlflow/version.py:29]()
*   **Flags**: `IS_TRACING_SDK_ONLY` is used to determine if the full MLflow library or just the tracing SDK is available. [mlflow/tracking/fluent.py:99-99]()

### Dependency Management
*   **ml-package-versions.yml**: The source of truth for supported ML framework versions (min/max) used in CI and requirement inference. [mlflow/ml-package-versions.yml:1-222]()
*   **ml_package_versions.py**: Auto-generated Python dictionary mapping framework names to their version constraints. [mlflow/ml_package_versions.py:4-282]()

### Server Request Lifecycle and Component Mapping

This diagram shows how tracking requests and server infrastructure components map across client and server abstractions.

**CreateRun Request Flow and Component Mapping**
```mermaid
sequenceDiagram
    participant C as "MlflowClient / Fluent API"
    participant T as "TrackingServiceClient (mlflow/tracking/_tracking_service/client.py)"
    participant R as "RestStore (mlflow/store/tracking/rest_store.py)"
    participant H as "Handlers (mlflow/server/handlers.py)"
    participant S as "SqlAlchemyStore (mlflow/store/tracking/sqlalchemy_store.py)"
    participant DB as "SQL Database"

    C->>T: "create_run(experiment_id, ...)"
    T->>R: "create_run(...)"
    Note over R: "Encodes to Protobuf"
    R->>H: "POST /api/2.0/mlflow/runs/create"
    H->>S: "create_run(...)"
    S->>S: "Session (sqlalchemy.orm)"
    S->>DB: "INSERT INTO runs (...)"
    DB-->>S: "Success"
    S-->>H: "SqlRun Object"
    H-->>R: "JSON Response"
    R-->>T: "mlflow.entities.Run"
    T-->>C: "Run Object"
```
Sources: [mlflow/version.py:29](), [mlflow/tracking/fluent.py:99-99](), [mlflow/ml-package-versions.yml:1-222](), [mlflow/ml_package_versions.py:4-282](), [mlflow/tracking/_tracking_service/client.py:123-127](), [mlflow/store/tracking/rest_store.py:1-1](), [mlflow/server/handlers.py:203-210](), [mlflow/store/tracking/sqlalchemy_store.py:160-160]()

### Secondary Mapping: Infrastructure to Code Entities

**Infrastructure Space to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Infrastructure Concepts"
        Store["Tracking Store"]
        Server["REST API Server"]
        Autolog["Autologging Hook"]
        Gateway["AI Gateway"]
        Agent["Agent Server"]
    end

    subgraph "Code Implementation Space"
        SqlStore["SqlAlchemyStore (mlflow/store/tracking/sqlalchemy_store.py)"]
        Handlers["Server Handlers (mlflow/server/handlers.py)"]
        AutologUtil["autologging_utils (mlflow/utils/autologging_utils.py)"]
        GatewayMixin["SqlAlchemyGatewayStoreMixin (mlflow/store/tracking/gateway/sqlalchemy_mixin.py)"]
        AgentModel["ModelInfo & PyFunc (mlflow/models/model.py)"]
    end

    Store --> SqlStore
    Server --> Handlers
    Autolog --> AutologUtil
    Gateway --> GatewayMixin
    Agent --> AgentModel
```
Sources: [mlflow/store/tracking/sqlalchemy_store.py:1-172](), [mlflow/server/handlers.py:1-20](), [mlflow/utils/autologging_utils.py:1-10](), [mlflow/store/tracking/gateway/sqlalchemy_mixin.py:1-1](), [mlflow/models/model.py:116-118]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Autologging** | Automatic capture of metrics/params during framework training calls using post-import hooks. | [mlflow/utils/autologging_utils.py:1-10]() |
| **Model Registry** | Centralized repository for versioning and managing registered models. | [mlflow/tracking/_model_registry.py:1-1]() |
| **PyFunc** | A model abstraction that allows loading any model as a generic Python function with a `predict` method. | [mlflow/pyfunc/__init__.py:1-13]() |
| **Search Filter** | SQL-like syntax used to filter runs, experiments, and traces. | [mlflow/store/tracking/sqlalchemy_store.py:208-212]() |
| **Trace Span** | A single unit of work within a Trace, following OpenTelemetry specifications. | [mlflow/entities/span.py:1-1]() |
| **Flavor** | A framework-specific implementation for saving and loading models (e.g., `sklearn`, `keras`). | [mlflow/ml-package-versions.yml:1-10]() |
| **ML Package Versions** | A configuration file defining the supported version matrix for ML integrations. | [mlflow/ml-package-versions.yml:1-222]() |
| **Logged Model** | Metadata representation of a model that has been recorded to the tracking server. | [mlflow/models/model.py:116-118]() |
| **Prompt Registry** | System for storing and versioning prompts used in GenAI applications. | [mlflow/entities/model_registry/prompt_version.py:1-1]() |
| **Unity Catalog** | Databricks-specific governance layer for models and data. | [mlflow/entities/trace_location.py:37-37]() |
| **EvaluationDataset** | An abstraction representing a dataset used for model evaluation. | [mlflow/entities/EvaluationDataset.py:1-1]() |
| **ML_PACKAGE_VERSIONS** | Generated dictionary containing version constraints for various AI frameworks. | [mlflow/ml_package_versions.py:4-282]() |
| **UV** | Extremely fast Python package installer and resolver used in MLflow's build and test systems. | [mlflow/ml-package-versions.yml:6-6]() |
| **Scorer** | Base class for GenAI evaluation scorers. | [mlflow/genai/scorers/base.py:1-10]() |
| **MCP** | Model Context Protocol integration for exposing MLflow tools to AI assistants. | [mlflow/store/tracking/mcp_server_registry/sqlalchemy_mixin.py:1-1]() |
| **AgentServer** | FastAPI-based framework for hosting GenAI agents. | [mlflow/server/handlers.py:4-4]() |

Sources: [mlflow/utils/autologging_utils.py:1-10](), [mlflow/tracking/_model_registry.py:1-1](), [mlflow/pyfunc/__init__.py:1-13](), [mlflow/store/tracking/sqlalchemy_store.py:208-212](), [mlflow/entities/span.py:1-1](), [mlflow/ml-package-versions.yml:1-10](), [mlflow/ml-package-versions.yml:1-222](), [mlflow/models/model.py:116-118](), [mlflow/entities/model_registry/prompt_version.py:1-1](), [mlflow/entities/trace_location.py:37-37](), [mlflow/entities/EvaluationDataset.py:1-1](), [mlflow/ml_package_versions.py:4-282](), [mlflow/ml-package-versions.yml:6-6](), [mlflow/genai/scorers/base.py:1-10](), [mlflow/store/tracking/mcp_server_registry/sqlalchemy_mixin.py:1-1](), [mlflow/server/handlers.py:4-4]()