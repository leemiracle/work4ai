<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [assets/scripts/build_gallery.py](assets/scripts/build_gallery.py)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/snippets/unexpected_row_expectation.py](docs/docusaurus/docs/snippets/unexpected_row_expectation.py)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [great_expectations/checkpoint/actions.py](great_expectations/checkpoint/actions.py)
- [great_expectations/checkpoint/checkpoint.py](great_expectations/checkpoint/checkpoint.py)
- [great_expectations/compatibility/google.py](great_expectations/compatibility/google.py)
- [great_expectations/compatibility/pip.py](great_expectations/compatibility/pip.py)
- [great_expectations/core/batch.py](great_expectations/core/batch.py)
- [great_expectations/core/batch_definition.py](great_expectations/core/batch_definition.py)
- [great_expectations/core/batch_manager.py](great_expectations/core/batch_manager.py)
- [great_expectations/core/expectation_suite.py](great_expectations/core/expectation_suite.py)
- [great_expectations/core/expectation_validation_result.py](great_expectations/core/expectation_validation_result.py)
- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/core/validation_definition.py](great_expectations/core/validation_definition.py)
- [great_expectations/data_context/data_context/abstract_data_context.py](great_expectations/data_context/data_context/abstract_data_context.py)
- [great_expectations/data_context/data_context/cloud_data_context.py](great_expectations/data_context/data_context/cloud_data_context.py)
- [great_expectations/data_context/data_context/context_factory.py](great_expectations/data_context/data_context/context_factory.py)
- [great_expectations/data_context/data_context/ephemeral_data_context.py](great_expectations/data_context/data_context/ephemeral_data_context.py)
- [great_expectations/data_context/data_context/file_data_context.py](great_expectations/data_context/data_context/file_data_context.py)
- [great_expectations/data_context/data_context/serializable_data_context.py](great_expectations/data_context/data_context/serializable_data_context.py)
- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/__init__.py](great_expectations/data_context/store/__init__.py)
- [great_expectations/data_context/store/checkpoint_store.py](great_expectations/data_context/store/checkpoint_store.py)
- [great_expectations/data_context/store/configuration_store.py](great_expectations/data_context/store/configuration_store.py)
- [great_expectations/data_context/store/datasource_store.py](great_expectations/data_context/store/datasource_store.py)
- [great_expectations/data_context/store/expectations_store.py](great_expectations/data_context/store/expectations_store.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/inline_store_backend.py](great_expectations/data_context/store/inline_store_backend.py)
- [great_expectations/data_context/store/store.py](great_expectations/data_context/store/store.py)
- [great_expectations/data_context/store/store_backend.py](great_expectations/data_context/store/store_backend.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/data_context/types/base.py](great_expectations/data_context/types/base.py)
- [great_expectations/data_context/types/resource_identifiers.py](great_expectations/data_context/types/resource_identifiers.py)
- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/__init__.py](great_expectations/expectations/__init__.py)
- [great_expectations/expectations/core/__init__.py](great_expectations/expectations/core/__init__.py)
- [great_expectations/expectations/expectation.py](great_expectations/expectations/expectation.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [great_expectations/expectations/model_field_types.py](great_expectations/expectations/model_field_types.py)
- [great_expectations/metrics/metric_results.py](great_expectations/metrics/metric_results.py)
- [great_expectations/render/renderer/email_renderer.py](great_expectations/render/renderer/email_renderer.py)
- [great_expectations/render/renderer/microsoft_teams_renderer.py](great_expectations/render/renderer/microsoft_teams_renderer.py)
- [great_expectations/render/renderer/opsgenie_renderer.py](great_expectations/render/renderer/opsgenie_renderer.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [great_expectations/render/renderer/slack_renderer.py](great_expectations/render/renderer/slack_renderer.py)
- [great_expectations/self_check/util.py](great_expectations/self_check/util.py)
- [great_expectations/util.py](great_expectations/util.py)
- [great_expectations/validator/metrics_calculator.py](great_expectations/validator/metrics_calculator.py)
- [great_expectations/validator/v1_validator.py](great_expectations/validator/v1_validator.py)
- [great_expectations/validator/validation_graph.py](great_expectations/validator/validation_graph.py)
- [great_expectations/validator/validator.py](great_expectations/validator/validator.py)
- [reqs/requirements-dev-mysql.txt](reqs/requirements-dev-mysql.txt)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)
- [tests/actions/test_core_actions.py](tests/actions/test_core_actions.py)
- [tests/checkpoint/test_checkpoint.py](tests/checkpoint/test_checkpoint.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_batch_definition.py](tests/core/test_batch_definition.py)
- [tests/core/test_expectation_suite.py](tests/core/test_expectation_suite.py)
- [tests/core/test_expectation_validation_result.py](tests/core/test_expectation_validation_result.py)
- [tests/core/test_serialization.py](tests/core/test_serialization.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/core/test_validation_definition.py](tests/core/test_validation_definition.py)
- [tests/data_context/store/test_configuration_store.py](tests/data_context/store/test_configuration_store.py)
- [tests/data_context/store/test_expectations_store.py](tests/data_context/store/test_expectations_store.py)
- [tests/data_context/store/test_store.py](tests/data_context/store/test_store.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/test_data_context.py](tests/data_context/test_data_context.py)
- [tests/data_context/test_data_context_config_ui.py](tests/data_context/test_data_context_config_ui.py)
- [tests/data_context/test_data_context_state_management.py](tests/data_context/test_data_context_state_management.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/data_context/test_get_data_context.py](tests/data_context/test_get_data_context.py)
- [tests/data_context/test_project_manager.py](tests/data_context/test_project_manager.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/expectations/test_expectation.py](tests/expectations/test_expectation.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)
- [tests/integration/test_script_runner.py](tests/integration/test_script_runner.py)
- [tests/integration/test_setup.py](tests/integration/test_setup.py)
- [tests/metrics/test_metric_results.py](tests/metrics/test_metric_results.py)
- [tests/render/test_EmailRenderer.py](tests/render/test_EmailRenderer.py)
- [tests/render/test_OpsgenieRenderer.py](tests/render/test_OpsgenieRenderer.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)
- [tests/render/test_microsoft_teams_renderer.py](tests/render/test_microsoft_teams_renderer.py)
- [tests/render/test_slack_renderer.py](tests/render/test_slack_renderer.py)
- [tests/test_deprecation.py](tests/test_deprecation.py)
- [tests/test_ge_utils.py](tests/test_ge_utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/validator/test_v1_validator.py](tests/validator/test_v1_validator.py)
- [tests/validator/test_validation_graph.py](tests/validator/test_validation_graph.py)
- [tests/validator/test_validator.py](tests/validator/test_validator.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts within the Great Expectations (GX) framework. It is intended to help onboarding engineers navigate the relationships between natural language concepts and their underlying code implementations.

## Core Concepts

### Data Context
The primary entry point for a GX project. It manages configurations, stores (for Expectations, Checkpoints, etc.), and provides the factory methods for creating other GX objects.
*   **Implementation**: `AbstractDataContext` [great_expectations/data_context/data_context/abstract_data_context.py:135-177]().
*   **Modes**:
    *   **Ephemeral**: In-memory context, non-persistent.
    *   **File**: Persisted to a local filesystem via a `great_expectations.yml` file [great_expectations/data_context/data_context/file_data_context.py:45-47]().
    *   **Cloud**: (Deprecated) Connected to the GX Cloud backend.

### Expectation
A verifiable assertion about data. Expectations are defined as Python classes that inherit from a base `Expectation` class and are grouped into Suites.
*   **Implementation**: `Expectation` [great_expectations/expectations/expectation.py:135-141]().
*   **Configuration**: Stored as `ExpectationConfiguration` objects [great_expectations/expectations/expectation_configuration.py:64-66]().

### Validation Definition
A pairing of a **Batch Definition** (what data to validate) and an **Expectation Suite** (what rules to apply).
*   **Implementation**: `ValidationDefinition` [great_expectations/core/validation_definition.py:32-32]().
*   **Usage**: Replaces older patterns where Suites were passed directly to Validators.

### Checkpoint
The primary means for validating data in a production environment. A Checkpoint bundles one or more `ValidationDefinitions` and triggers **Actions** (like Slack notifications or Data Docs updates) based on the results.
*   **Implementation**: `Checkpoint` [great_expectations/checkpoint/checkpoint.py:91-91]().

---

## Technical Jargon & Abbreviations

### Store & StoreBackend
The persistence abstraction layer. A `Store` manages a specific type of object (e.g., `ExpectationsStore`), while a `StoreBackend` handles the physical storage (Filesystem, S3, In-Memory).
*   **Implementation**: `Store` [great_expectations/data_context/store/store.py:60-60]() and `StoreBackend` [great_expectations/data_context/store/store_backend.py:28-28]().
*   **Key Logic**: `TupleStoreBackend` maps keys to hierarchical paths [great_expectations/data_context/store/tuple_store_backend.py:60-60]().

### Execution Engine
The component responsible for computing metrics against a specific data backend (Pandas, Spark, or SQLAlchemy).
*   **Implementation**: `ExecutionEngine` [great_expectations/execution_engine/execution_engine.py:127-129]().
*   **Specific Engines**: `SqlAlchemyExecutionEngine` [great_expectations/execution_engine/sqlalchemy_execution_engine.py:35-35](), `PandasExecutionEngine`, and `SparkDFExecutionEngine` [great_expectations/execution_engine/sparkdf_execution_engine.py:63-63]().

### Metric
A specific value computed from data (e.g., `column.mean`, `column.max`). Expectations use one or more metrics to determine success or failure.
*   **Implementation**: `MetricConfiguration` [great_expectations/validator/metric_configuration.py:76-76]().

---

## Natural Language to Code Mapping

### System Flow: Validation Orchestration
This diagram maps the conceptual "Run a Checkpoint" workflow to the specific classes and methods that handle the data flow.

Title: Validation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User triggers Validation"]
        Data["Raw Data Source"]
        Rules["Expectation Rules"]
    end

    subgraph "Code Entity Space"
        CP["Checkpoint.run()"]
        VD["ValidationDefinition.run()"]
        VAL["Validator.validate()"]
        EE["ExecutionEngine.resolve_metrics()"]
        AS["Action.run()"]
    end

    User --> CP
    CP --> VD
    VD --> VAL
    VAL --> EE
    Data -.-> EE
    Rules -.-> VAL
    VAL --> AS
    AS --> Results["ExpectationValidationResult"]
```
**Sources:** [great_expectations/checkpoint/checkpoint.py:91-91](), [great_expectations/core/validation_definition.py:32-32](), [great_expectations/validator/validator.py:77-77](), [great_expectations/execution_engine/execution_engine.py:127-129]().

### Persistence Mapping
This diagram shows how system concepts map to the Store architecture.

Title: Configuration and Persistence Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Suite["Expectation Suite"]
        Check["Checkpoint Config"]
        Res["Validation Result"]
    end

    subgraph "Code Entity Space"
        ES["ExpectationsStore"]
        CS["CheckpointStore"]
        VRS["ValidationResultsStore"]
        TSB["TupleStoreBackend"]
        FS["Filesystem / S3 / Cloud"]
    end

    Suite --> ES
    Check --> CS
    Res --> VRS

    ES --> TSB
    CS --> TSB
    VRS --> TSB
    TSB --> FS
```
**Sources:** [great_expectations/data_context/store/expectations_store.py:101-103](), [great_expectations/data_context/store/checkpoint_store.py:99-99](), [great_expectations/data_context/store/validation_results_store.py:111-113](), [great_expectations/data_context/store/tuple_store_backend.py:60-60]().

---

## Domain Concepts Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Batch** | A specific slice of data (e.g., a specific partition or file) retrieved for validation. | `Batch` [great_expectations/core/batch.py:41-41]() |
| **Data Asset** | A logical collection of data (e.g., a SQL table, a folder of CSVs). | `DataAsset` [great_expectations/datasource/fluent/interfaces.py:81-83]() |
| **Data Docs** | Human-readable HTML documentation generated from Expectations and Validation Results. | `SiteBuilder` [great_expectations/render/renderer/site_builder.py:122-122]() |
| **Mostly** | A parameter in Map Expectations defining the minimum percentage of rows that must succeed. | `MostlyField` [great_expectations/expectations/model_field_types.py:75-75]() |
| **Renderer** | A class or function that converts GX objects into specific formats (HTML, Slack blocks, etc.). | `@renderer` decorator [great_expectations/render/renderer/renderer.py:28-28]() |
| **Suite Parameter** | A placeholder in an Expectation that is resolved at runtime (e.g., using a value from a previous step). | `is_suite_parameter` [great_expectations/expectations/expectation.py:49-49]() |

**Sources:** [great_expectations/core/batch.py:41-41](), [great_expectations/datasource/fluent/interfaces.py:81-83](), [great_expectations/render/renderer/site_builder.py:122-122](), [great_expectations/expectations/expectation.py:49-49]().