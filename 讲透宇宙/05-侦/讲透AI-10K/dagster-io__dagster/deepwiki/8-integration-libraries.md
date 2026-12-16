<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 8 Integration Libraries · fetched 2026-11-19 -->

# Integration Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/docs_snippets/.gitignore](examples/docs_snippets/.gitignore)
- [examples/docs_snippets/docs_snippets_tests/integrations_tests/dagster_pipes_tests/test_databricks.py](examples/docs_snippets/docs_snippets_tests/integrations_tests/dagster_pipes_tests/test_databricks.py)
- [examples/docs_snippets/docs_snippets_tests/integrations_tests/test_dagstermill.py](examples/docs_snippets/docs_snippets_tests/integrations_tests/test_dagstermill.py)
- [python_modules/dagster-pipes/dagster_pipes/__init__.py](python_modules/dagster-pipes/dagster_pipes/__init__.py)
- [python_modules/dagster-pipes/dagster_pipes_tests/test_log_writer.py](python_modules/dagster-pipes/dagster_pipes_tests/test_log_writer.py)
- [python_modules/dagster/dagster/_core/pipes/client.py](python_modules/dagster/dagster/_core/pipes/client.py)
- [python_modules/dagster/dagster/_core/pipes/context.py](python_modules/dagster/dagster/_core/pipes/context.py)
- [python_modules/dagster/dagster/_core/pipes/subprocess.py](python_modules/dagster/dagster/_core/pipes/subprocess.py)
- [python_modules/dagster/dagster/_core/pipes/utils.py](python_modules/dagster/dagster/_core/pipes/utils.py)
- [python_modules/dagster/dagster/_core/utils.py](python_modules/dagster/dagster/_core/utils.py)
- [python_modules/dagster/dagster_tests/execution_tests/pipes_tests/in_process_client.py](python_modules/dagster/dagster_tests/execution_tests/pipes_tests/in_process_client.py)
- [python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_composite_message_reader.py](python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_composite_message_reader.py)
- [python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_log_writer.py](python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_log_writer.py)
- [python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_subprocess.py](python_modules/dagster/dagster_tests/execution_tests/pipes_tests/test_subprocess.py)
- [python_modules/dagster/dagster_tests/execution_tests/pipes_tests/utils.py](python_modules/dagster/dagster_tests/execution_tests/pipes_tests/utils.py)
- [python_modules/libraries/dagster-airbyte/dagster_airbyte_tests/integration/test_managed_elements.py](python_modules/libraries/dagster-airbyte/dagster_airbyte_tests/integration/test_managed_elements.py)
- [python_modules/libraries/dagster-aws/dagster_aws_tests/ecs_tests/test_stubbed_ecs.py](python_modules/libraries/dagster-aws/dagster_aws_tests/ecs_tests/test_stubbed_ecs.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/_test_utils.py](python_modules/libraries/dagster-databricks/dagster_databricks/_test_utils.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/components/databricks_workspace/schema.py](python_modules/libraries/dagster-databricks/dagster_databricks/components/databricks_workspace/schema.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/databricks.py](python_modules/libraries/dagster-databricks/dagster_databricks/databricks.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/databricks_pyspark_step_launcher.py](python_modules/libraries/dagster-databricks/dagster_databricks/databricks_pyspark_step_launcher.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/pipes.py](python_modules/libraries/dagster-databricks/dagster_databricks/pipes.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks/resources.py](python_modules/libraries/dagster-databricks/dagster_databricks/resources.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_databricks.py](python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_databricks.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_databricks_pyspark_step_launcher.py](python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_databricks_pyspark_step_launcher.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_pipes.py](python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_pipes.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_pyspark.py](python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_pyspark.py)
- [python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_serverless_pipes.py](python_modules/libraries/dagster-databricks/dagster_databricks_tests/test_serverless_pipes.py)
- [python_modules/libraries/dagster-databricks/pyproject.toml](python_modules/libraries/dagster-databricks/pyproject.toml)
- [python_modules/libraries/dagster-databricks/tox.ini](python_modules/libraries/dagster-databricks/tox.ini)
- [python_modules/libraries/dagster-dbt/dagster_dbt/asset_decorator.py](python_modules/libraries/dagster-dbt/dagster_dbt/asset_decorator.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/asset_specs.py](python_modules/libraries/dagster-dbt/dagster_dbt/asset_specs.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/asset_utils.py](python_modules/libraries/dagster-dbt/dagster_dbt/asset_utils.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_cli_event.py](python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_cli_event.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_cli_invocation.py](python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_cli_invocation.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_event_iterator.py](python_modules/libraries/dagster-dbt/dagster_dbt/core/dbt_event_iterator.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py](python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/core/utils.py](python_modules/libraries/dagster-dbt/dagster_dbt/core/utils.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/dagster_dbt_translator.py](python_modules/libraries/dagster-dbt/dagster_dbt/dagster_dbt_translator.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/dbt_manifest_asset_selection.py](python_modules/libraries/dagster-dbt/dagster_dbt/dbt_manifest_asset_selection.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt/utils.py](python_modules/libraries/dagster-dbt/dagster_dbt/utils.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/conftest.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/conftest.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/dbt_packages/test_columns_metadata.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/dbt_packages/test_columns_metadata.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_checks.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_checks.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_decorator.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_decorator.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_materialization_execution_duration.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_materialization_execution_duration.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_selection.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_selection.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_specs.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_specs.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_postprocessing.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_postprocessing.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_resource.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_resource.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_schedules.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_schedules.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_temp_selector.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_temp_selector.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/__init__.py](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/__init__.py)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/jaffle_shop/models/customers.sql](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/jaffle_shop/models/customers.sql)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/jaffle_shop/selectors.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/jaffle_shop/selectors.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/.gitignore](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/.gitignore)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/dbt_project.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/dbt_project.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/customers.sql](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/customers.sql)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/docs.md](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/docs.md)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/orders.sql](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/orders.sql)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/overview.md](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/overview.md)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/schema.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/schema.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/staging/schema.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/pre_packaged_jaffle_shop/models/staging/schema.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/dbt_project.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/dbt_project.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/models/schema.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/models/schema.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/models/semantic_model.yml](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_dbt_semantic_models/models/semantic_model.yml)
- [python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_metadata/models/incremental_orders.sql](python_modules/libraries/dagster-dbt/dagster_dbt_tests/dbt_projects/test_dagster_metadata/models/incremental_orders.sql)
- [python_modules/libraries/dagster-dbt/tox.ini](python_modules/libraries/dagster-dbt/tox.ini)
- [python_modules/libraries/dagster-docker/dagster_docker/ops/docker_container_op.py](python_modules/libraries/dagster-docker/dagster_docker/ops/docker_container_op.py)
- [python_modules/libraries/dagster-docker/dagster_docker/pipes.py](python_modules/libraries/dagster-docker/dagster_docker/pipes.py)
- [python_modules/libraries/dagster-docker/dagster_docker_tests/test_launcher_and_executor.py](python_modules/libraries/dagster-docker/dagster_docker_tests/test_launcher_and_executor.py)

</details>



## Purpose and Scope

This document covers Dagster's integration libraries that connect to external systems and frameworks. Integration libraries translate external tool concepts (dbt models, database tables, cloud services) into Dagster's asset model through pre-built connectors and resources.

This page is organized into the following main integration patterns:
1. **dbt Integration** ([dbt Integration](#8.1)) - Comprehensive coverage of `dagster-dbt` for translating dbt projects to Dagster assets.
2. **Pipes Framework** ([Pipes Framework](#8.2)) - Protocol for executing code in external processes (AWS, Databricks, etc.) with Dagster observability.
3. **Cloud and Database Integrations** ([Cloud and Database Integrations](#8.3)) - Overview of AWS, GCP, Snowflake, and other integration libraries.

For information about the core asset system these integrations build upon, see page 3.

## Integration Architecture Overview

Integration libraries translate external tool concepts into Dagster's asset model. The core pattern involves creating `AssetSpec` objects from external metadata and providing resources for executing operations against external systems.

**Common Integration Patterns**

```mermaid
graph TB
    subgraph "External_Systems"
        dbt["dbt project<br/>manifest.json"]
        cloud["Cloud Services<br/>Databricks, ECS, Glue"]
        databases["Databases<br/>Snowflake, BigQuery"]
    end
    
    subgraph "Translation_Layer"
        dbt_assets["@dbt_assets decorator"]
        translator["DagsterDbtTranslator"]
        pipes_client["PipesClient subclasses"]
        configurable_resource["ConfigurableResource"]
    end
    
    subgraph "Dagster_Core"
        asset_spec["AssetSpec"]
        assets_def["AssetsDefinition"]
        execution_context["AssetExecutionContext"]
    end
    
    dbt --> dbt_assets
    dbt --> translator
    cloud --> pipes_client
    databases --> configurable_resource
    
    dbt_assets --> asset_spec
    translator --> asset_spec
    pipes_client --> execution_context
    configurable_resource --> execution_context
    
    asset_spec --> assets_def
```

Sources: [python_modules/libraries/dagster-dbt/dagster_dbt/asset_decorator.py:30-46](), [python_modules/libraries/dagster-dbt/dagster_dbt/dagster_dbt_translator.py:84-165](), [python_modules/dagster/dagster/_core/pipes/client.py:21-26]()

**Integration Library Ecosystem**

| Library | Purpose | Key Components |
|---------|---------|----------------|
| `dagster-dbt` | dbt project orchestration | `@dbt_assets`, `DbtCliResource`, `DagsterDbtTranslator` |
| `dagster-databricks` | Databricks job orchestration | `PipesDatabricksClient`, `WorkspaceClient` |
| `dagster-aws` | AWS services (EMR, ECS, Glue) | `PipesS3MessageReader`, `PipesLambdaClient` |
| `dagster-snowflake` | Snowflake data warehouse | `SnowflakeResource`, `SnowflakeIOManager` |
| `dagster-duckdb` | DuckDB embedded database | `DuckDBResource`, `DuckDBPandasIOManager` |

Sources: [python_modules/libraries/dagster-dbt/tox.ini:27-45](), [python_modules/libraries/dagster-databricks/dagster_databricks/pipes.py:48-72]()

## Common Resource Pattern

Integration libraries use `ConfigurableResource` from Dagster core to provide type-safe, validated configuration and connection management to external systems. For example, `DbtCliResource` handles project directory paths and executable locations.

**Resource Lifecycle and Usage Pattern**

```mermaid
graph TB
    subgraph "Resource_Definition"
        resource_class["class DbtCliResource(ConfigurableResource)"]
        config_fields["project_dir: str<br/>profiles_dir: str<br/>dbt_executable: str"]
        action_methods["cli(), stream()"]
    end
    
    subgraph "Asset_Usage"
        asset_decorator["@dbt_assets"]
        asset_fn["def my_dbt_assets(context, dbt: DbtCliResource)"]
        resource_access["dbt.cli(['build'], context=context).stream()"]
    end
    
    subgraph "Dagster_Runtime"
        definitions["Definitions(assets=[...], resources={'dbt': DbtCliResource(...)})"]
        resource_init["Resource initialization with config"]
        context_binding["Resource bound to AssetExecutionContext"]
    end
    
    resource_class --> config_fields
    config_fields --> action_methods
    
    asset_decorator --> asset_fn
    asset_fn --> resource_access
    
    definitions --> resource_init
    resource_init --> context_binding
    context_binding --> asset_fn
```

Sources: [python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py:70-191](), [python_modules/libraries/dagster-dbt/dagster_dbt/asset_decorator.py:97-99]()

## Overview of Key Integration Patterns

Detailed documentation for each pattern is in the child pages.

### dbt Integration Pattern
The `dagster-dbt` library translates dbt projects into Dagster assets by parsing `manifest.json`. The `@dbt_assets` decorator creates a single multi-asset definition that represents all selected dbt models, seeds, and snapshots.

*   **Customization**: Use `DagsterDbtTranslator` to modify how dbt metadata (tags, descriptions) maps to Dagster. Classes like `DagsterDbtTranslatorSettings` enable features like asset checks and code references [python_modules/libraries/dagster-dbt/dagster_dbt/dagster_dbt_translator.py:53-82]().
*   **Execution**: `DbtCliResource` runs commands and captures dbt logs as Dagster events via `DbtCliInvocation.stream()` [python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py:205-230]().

For details, see [dbt Integration](#8.1).

Sources: [python_modules/libraries/dagster-dbt/dagster_dbt/asset_decorator.py:30-46](), [python_modules/libraries/dagster-dbt/dagster_dbt/dagster_dbt_translator.py:84-133]()

### Pipes Framework Pattern
The Pipes framework enables Dagster to orchestrate external compute (e.g., Python scripts on Databricks or AWS Lambda) while streaming metadata back to Dagster. It consists of a `PipesClient` on the Dagster side and a `dagster-pipes` library on the external side.

*   **Context Injection**: `PipesContextInjector` sends Dagster context (asset keys, partitions) to the external process [python_modules/dagster/dagster/_core/pipes/client.py:24-24]().
*   **Message Reading**: `PipesMessageReader` captures logs and materialization events from the external process [python_modules/dagster/dagster/_core/pipes/client.py:25-25]().

For details, see [Pipes Framework](#8.2).

Sources: [python_modules/dagster/dagster/_core/pipes/context.py:1-50](), [python_modules/libraries/dagster-databricks/dagster_databricks/pipes.py:48-72]()

### Cloud and Database Integrations
These integrations provide `ConfigurableResource` subclasses that wrap standard client libraries (e.g., Snowflake, BigQuery, AWS). They often include specialized `IOManager` implementations to handle data persistence between assets. For example, `DbtCliResource` manages the dbt executable environment [python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py:149-191]().

For details, see [Cloud and Database Integrations](#8.3).

Sources: [python_modules/libraries/dagster-dbt/dagster_dbt/core/resource.py:70-147]()

## Integration Testing and Development

Integration libraries include comprehensive test suites that verify compatibility with external tool versions using `tox`.

| Test Type | Purpose | Example Location |
|-----------|---------|------------------|
| Unit Tests | Verify manifest parsing and spec generation | [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_decorator.py:66-90]() |
| Integration Tests | Execute real dbt/Pipes commands | [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_checks.py:56-78]() |
| Metadata Tests | Verify column-level lineage and schema extraction | [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/dbt_packages/test_columns_metadata.py:81-96]() |

Sources: [python_modules/libraries/dagster-dbt/tox.ini:1-45](), [python_modules/libraries/dagster-dbt/dagster_dbt_tests/core/test_asset_checks.py:56-78]()

---

