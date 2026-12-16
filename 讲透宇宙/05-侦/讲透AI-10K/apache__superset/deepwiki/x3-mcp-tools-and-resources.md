<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · extra page MCP Tools and Resources · fetched 2026-11-19 -->

# MCP Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset/mcp_service/app.py](superset/mcp_service/app.py)
- [superset/mcp_service/chart/ascii_charts.py](superset/mcp_service/chart/ascii_charts.py)
- [superset/mcp_service/chart/chart_helpers.py](superset/mcp_service/chart/chart_helpers.py)
- [superset/mcp_service/chart/chart_utils.py](superset/mcp_service/chart/chart_utils.py)
- [superset/mcp_service/chart/plugins/__init__.py](superset/mcp_service/chart/plugins/__init__.py)
- [superset/mcp_service/chart/plugins/big_number.py](superset/mcp_service/chart/plugins/big_number.py)
- [superset/mcp_service/chart/plugins/box_plot.py](superset/mcp_service/chart/plugins/box_plot.py)
- [superset/mcp_service/chart/plugins/gauge.py](superset/mcp_service/chart/plugins/gauge.py)
- [superset/mcp_service/chart/plugins/histogram.py](superset/mcp_service/chart/plugins/histogram.py)
- [superset/mcp_service/chart/plugins/table.py](superset/mcp_service/chart/plugins/table.py)
- [superset/mcp_service/chart/schemas.py](superset/mcp_service/chart/schemas.py)
- [superset/mcp_service/chart/tool/generate_chart.py](superset/mcp_service/chart/tool/generate_chart.py)
- [superset/mcp_service/chart/tool/get_chart_data.py](superset/mcp_service/chart/tool/get_chart_data.py)
- [superset/mcp_service/chart/tool/get_chart_info.py](superset/mcp_service/chart/tool/get_chart_info.py)
- [superset/mcp_service/chart/tool/get_chart_preview.py](superset/mcp_service/chart/tool/get_chart_preview.py)
- [superset/mcp_service/chart/tool/get_chart_sql.py](superset/mcp_service/chart/tool/get_chart_sql.py)
- [superset/mcp_service/chart/tool/get_chart_type_schema.py](superset/mcp_service/chart/tool/get_chart_type_schema.py)
- [superset/mcp_service/chart/tool/list_charts.py](superset/mcp_service/chart/tool/list_charts.py)
- [superset/mcp_service/chart/tool/update_chart.py](superset/mcp_service/chart/tool/update_chart.py)
- [superset/mcp_service/chart/tool/update_chart_preview.py](superset/mcp_service/chart/tool/update_chart_preview.py)
- [superset/mcp_service/chart/validation/dataset_validator.py](superset/mcp_service/chart/validation/dataset_validator.py)
- [superset/mcp_service/chart/validation/pipeline.py](superset/mcp_service/chart/validation/pipeline.py)
- [superset/mcp_service/chart/validation/runtime/__init__.py](superset/mcp_service/chart/validation/runtime/__init__.py)
- [superset/mcp_service/chart/validation/runtime/chart_type_suggester.py](superset/mcp_service/chart/validation/runtime/chart_type_suggester.py)
- [superset/mcp_service/chart/validation/schema_validator.py](superset/mcp_service/chart/validation/schema_validator.py)
- [superset/mcp_service/common/schema_discovery.py](superset/mcp_service/common/schema_discovery.py)
- [superset/mcp_service/dashboard/schemas.py](superset/mcp_service/dashboard/schemas.py)
- [superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py](superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py)
- [superset/mcp_service/dashboard/tool/generate_dashboard.py](superset/mcp_service/dashboard/tool/generate_dashboard.py)
- [superset/mcp_service/dashboard/tool/get_dashboard_info.py](superset/mcp_service/dashboard/tool/get_dashboard_info.py)
- [superset/mcp_service/dashboard/tool/list_dashboards.py](superset/mcp_service/dashboard/tool/list_dashboards.py)
- [superset/mcp_service/database/__init__.py](superset/mcp_service/database/__init__.py)
- [superset/mcp_service/database/schemas.py](superset/mcp_service/database/schemas.py)
- [superset/mcp_service/database/tool/__init__.py](superset/mcp_service/database/tool/__init__.py)
- [superset/mcp_service/database/tool/get_database_info.py](superset/mcp_service/database/tool/get_database_info.py)
- [superset/mcp_service/database/tool/list_databases.py](superset/mcp_service/database/tool/list_databases.py)
- [superset/mcp_service/dataset/schemas.py](superset/mcp_service/dataset/schemas.py)
- [superset/mcp_service/dataset/tool/get_dataset_info.py](superset/mcp_service/dataset/tool/get_dataset_info.py)
- [superset/mcp_service/dataset/tool/list_datasets.py](superset/mcp_service/dataset/tool/list_datasets.py)
- [superset/mcp_service/explore/schemas.py](superset/mcp_service/explore/schemas.py)
- [superset/mcp_service/explore/tool/generate_explore_link.py](superset/mcp_service/explore/tool/generate_explore_link.py)
- [superset/mcp_service/mcp_core.py](superset/mcp_service/mcp_core.py)
- [superset/mcp_service/sql_lab/schemas.py](superset/mcp_service/sql_lab/schemas.py)
- [superset/mcp_service/sql_lab/tool/execute_sql.py](superset/mcp_service/sql_lab/tool/execute_sql.py)
- [superset/mcp_service/sql_lab/tool/open_sql_lab_with_context.py](superset/mcp_service/sql_lab/tool/open_sql_lab_with_context.py)
- [superset/mcp_service/system/tool/get_schema.py](superset/mcp_service/system/tool/get_schema.py)
- [superset/mcp_service/utils/error_builder.py](superset/mcp_service/utils/error_builder.py)
- [superset/mcp_service/utils/schema_utils.py](superset/mcp_service/utils/schema_utils.py)
- [superset/mcp_service/utils/url_utils.py](superset/mcp_service/utils/url_utils.py)
- [tests/unit_tests/mcp_service/chart/test_ascii_charts.py](tests/unit_tests/mcp_service/chart/test_ascii_charts.py)
- [tests/unit_tests/mcp_service/chart/test_big_number_chart.py](tests/unit_tests/mcp_service/chart/test_big_number_chart.py)
- [tests/unit_tests/mcp_service/chart/test_chart_helpers.py](tests/unit_tests/mcp_service/chart/test_chart_helpers.py)
- [tests/unit_tests/mcp_service/chart/test_chart_schemas.py](tests/unit_tests/mcp_service/chart/test_chart_schemas.py)
- [tests/unit_tests/mcp_service/chart/test_chart_utils.py](tests/unit_tests/mcp_service/chart/test_chart_utils.py)
- [tests/unit_tests/mcp_service/chart/test_gauge_chart.py](tests/unit_tests/mcp_service/chart/test_gauge_chart.py)
- [tests/unit_tests/mcp_service/chart/test_histogram_boxplot_charts.py](tests/unit_tests/mcp_service/chart/test_histogram_boxplot_charts.py)
- [tests/unit_tests/mcp_service/chart/test_new_chart_types.py](tests/unit_tests/mcp_service/chart/test_new_chart_types.py)
- [tests/unit_tests/mcp_service/chart/tool/test_generate_chart.py](tests/unit_tests/mcp_service/chart/tool/test_generate_chart.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_data.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_data.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_preview.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_preview.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_sql.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_sql.py)
- [tests/unit_tests/mcp_service/chart/tool/test_get_chart_type_schema.py](tests/unit_tests/mcp_service/chart/tool/test_get_chart_type_schema.py)
- [tests/unit_tests/mcp_service/chart/tool/test_list_charts.py](tests/unit_tests/mcp_service/chart/tool/test_list_charts.py)
- [tests/unit_tests/mcp_service/chart/tool/test_update_chart.py](tests/unit_tests/mcp_service/chart/tool/test_update_chart.py)
- [tests/unit_tests/mcp_service/chart/tool/test_update_chart_preview.py](tests/unit_tests/mcp_service/chart/tool/test_update_chart_preview.py)
- [tests/unit_tests/mcp_service/chart/validation/test_column_name_normalization.py](tests/unit_tests/mcp_service/chart/validation/test_column_name_normalization.py)
- [tests/unit_tests/mcp_service/chart/validation/test_dataset_validator.py](tests/unit_tests/mcp_service/chart/validation/test_dataset_validator.py)
- [tests/unit_tests/mcp_service/chart/validation/test_pipeline_error_surface.py](tests/unit_tests/mcp_service/chart/validation/test_pipeline_error_surface.py)
- [tests/unit_tests/mcp_service/chart/validation/test_runtime_validator.py](tests/unit_tests/mcp_service/chart/validation/test_runtime_validator.py)
- [tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py](tests/unit_tests/mcp_service/dashboard/test_dashboard_schemas.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_add_chart_to_existing_dashboard.py](tests/unit_tests/mcp_service/dashboard/tool/test_add_chart_to_existing_dashboard.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_generation.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_generation.py)
- [tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py](tests/unit_tests/mcp_service/dashboard/tool/test_dashboard_tools.py)
- [tests/unit_tests/mcp_service/database/__init__.py](tests/unit_tests/mcp_service/database/__init__.py)
- [tests/unit_tests/mcp_service/database/tool/test_database_tools.py](tests/unit_tests/mcp_service/database/tool/test_database_tools.py)
- [tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py](tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py)
- [tests/unit_tests/mcp_service/explore/tool/test_generate_explore_link.py](tests/unit_tests/mcp_service/explore/tool/test_generate_explore_link.py)
- [tests/unit_tests/mcp_service/sql_lab/tool/test_execute_sql.py](tests/unit_tests/mcp_service/sql_lab/tool/test_execute_sql.py)
- [tests/unit_tests/mcp_service/system/tool/test_get_schema.py](tests/unit_tests/mcp_service/system/tool/test_get_schema.py)
- [tests/unit_tests/mcp_service/system/tool/test_mcp_core.py](tests/unit_tests/mcp_service/system/tool/test_mcp_core.py)
- [tests/unit_tests/mcp_service/test_url_utils.py](tests/unit_tests/mcp_service/test_url_utils.py)
- [tests/unit_tests/mcp_service/utils/test_schema_utils.py](tests/unit_tests/mcp_service/utils/test_schema_utils.py)

</details>



The purpose and scope of this document is to provide a comprehensive technical specification of the Model Context Protocol (MCP) tools and resources exposed by Apache Superset's MCP service (`superset/mcp_service/`). This subsystem bridges natural language requests from AI agents to Superset's internal Command-pattern based business logic, data models, and visualization engines.

---

## 1. Overview of Tool Categories and Discovery Mechanism

The MCP service organizes tools into functional domains governed by strict Pydantic schemas for request validation and response serialization (`superset/mcp_service/app.py` [127-136]()). 

| Category | Primary Tools | Key Responsibilities |
| :--- | :--- | :--- |
| **Charts** | `generate_chart`, `get_chart_data`, `update_chart`, `list_charts`, `get_chart_info`, `get_chart_preview`, `get_chart_sql`, `update_chart_preview` | Creation, data extraction, and modification of visual components. |
| **Dashboards** | `generate_dashboard`, `list_dashboards`, `add_chart_to_existing_dashboard`, `manage_native_filters`, `duplicate_dashboard`, `restore_dashboard` | Layout management, tab orchestration, and lifecycle operations. |
| **Datasets** | `list_datasets`, `get_dataset_info` | Metadata discovery, schema inspection, and virtual dataset creation. |
| **Explore** | `generate_explore_link` | Generating transient states (permalinks) for interactive UI redirection. |
| **SQL Lab** | `execute_sql`, `save_sql_query` | Executing direct SQL queries and persisting query context. |
| **System** | `get_schema`, `get_instance_info`, `health_check` | Discovery of tool capabilities, user identity, and instance metadata. |

The tool discovery mechanism relies on `get_schema` [superset/mcp_service/system/tool/get_schema.py]() and `get_instance_info` [superset/mcp_service/app.py` [39-43]()], which dynamically inspect user permissions and render available tools while omitting suppressed or unauthorized options (`superset/mcp_service/app.py` [64-83]()).

Sources: `superset/mcp_service/app.py` [64-136](), `superset/mcp_service/chart/tool/generate_chart.py` [67-77]().

---

## 2. Chart Tools and Visualization Logic

Chart tools manage the translation of simplified, LLM-friendly configuration payloads into Superset's internal `form_data` structure, handling validation, compilation, and persistence.

### Natural Language to Code Entity Space: Chart Generation Pipeline
The following sequence diagram bridges natural language input space to exact Python functions and classes in the codebase during chart generation.

**Chart Generation Code Entity Mapping**
```mermaid
sequenceDiagram
    participant NL as "Natural Language Request"
    participant Tool as "generate_chart(request, ctx)"
    participant Validator as "validate_chart_dataset(datasource_id)"
    participant Mapper as "map_config_to_form_data(config)"
    participant Comp as "_compile_chart(form_data)"
    participant DB as "DatasetDAO.find_by_id()"

    NL->>Tool: "GenerateChartRequest"
    Tool->>Validator: "validate_chart_dataset()"
    Validator->>DB: "find_by_id(skip_base_filter)"
    DB-->>Validator: "SqlaTable model"
    Validator-->>Tool: "DatasetValidationResult"
    
    Tool->>Mapper: "map_config_to_form_data()"
    Mapper-->>Tool: "form_data dict"
    
    alt save_chart=False (Preview Mode)
        Tool->>Comp: "_compile_chart(form_data)"
        Comp-->>Tool: "CompileResult (SQL + Sample)"
        Tool-->>NL: "GenerateChartResponse"
    else save_chart=True (Persist Mode)
        Tool->>DB: "session.add(Slice)"
        DB-->>Tool: "Saved Chart ID"
        Tool-->>NL: "GenerateChartResponse (Persistent URL)"
    end
```
Sources: `superset/mcp_service/chart/tool/generate_chart.py` [67-80](), `superset/mcp_service/chart/chart_utils.py` [80-168](), `superset/mcp_service/chart/compile.py` [41-46]().

### Configuration Mapping and Table Modifications
High-level configurations such as `XYChartConfig` and `TableChartConfig` are mapped via `map_config_to_form_data` in `superset/mcp_service/chart/chart_utils.py` [35-42](). 
*   **Metric Objects:** `create_metric_object` translates `ColumnRef` models into Superset's metric JSON dictionaries or plain strings for saved metrics [tests/unit_tests/mcp_service/chart/test_chart_utils.py:78-137]().
*   **Table Column Appending:** `update_chart` supports partial updates via `_append_table_columns`, merging new columns or metrics into table configurations without breaking existing width or formatting settings (`superset/mcp_service/chart/tool/update_chart.py` [144-184]()).

Sources: `superset/mcp_service/chart/chart_utils.py` [35-56](), `superset/mcp_service/chart/tool/update_chart.py` [144-184](), `tests/unit_tests/mcp_service/chart/test_chart_utils.py` [78-137]().

---

## 3. Dashboard and Layout Management

Dashboards are assembled using structural layout trees (`GRID > ROW > COLUMN > CHART`). 

### Dashboard Layout Generation and Filters
The tool `generate_dashboard` constructs container hierarchies using unique component IDs (`generate_id("ROW")`, `generate_id("COLUMN")`). Adding charts to existing layouts is handled by `add_chart_to_existing_dashboard` using `_find_next_row_position` (`superset/mcp_service/dashboard/tool/add_chart_to_existing_dashboard.py` [33-39]()).

### Natural Language Space to Code Entity Space: Dashboard Operations
The following diagram highlights the relationship between dashboard request schemas and persistence models.

**Dashboard Entity Mapping**
```mermaid
classDiagram
    class ListDashboardsRequest {
        +str deleted_state
        +bool published
        +List~DashboardFilter~ filters
    }
    class DashboardInfo {
        +int id
        +str dashboard_title
        +bool published
        +List~TagInfo~ tags
        +List~SubjectInfo~ editors
    }
    class DashboardDAO {
        +find_by_id(id)
        +get_paginated_list(request)
    }
    class Dashboard {
        +int id
        +str position_json
        +List~Slice~ slices
    }

    ListDashboardsRequest --> DashboardDAO : "queries via"
    DashboardDAO --> Dashboard : "fetches ORM instance"
    Dashboard --> DashboardInfo : "serializes into"
```
Sources: `superset/mcp_service/dashboard/schemas.py` [152-204](), `superset/mcp_service/dashboard/tool/list_dashboards.py` [1-40]().

---

## 4. Datasets, Explore, and SQL Lab Tools

### Dataset Inspection and Access Control
Dataset tools (`list_datasets`, `get_dataset_info`) require data model metadata access permissions verified via `user_can_view_data_model_metadata` (`tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [105-112]()). Restricted users receive a structured `DATA_MODEL_METADATA_ERROR_TYPE` denial payload (`tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [115-130]()).

### Explore Links and SQL Execution
*   `generate_explore_link` utilizes `CreateExplorePermalinkCommand` to generate database-backed ephemeral/durable URLs (`superset/mcp_service/chart/chart_utils.py` [180-189]()).
*   `execute_sql` executes queries against permitted database backends via `SQLLab`, returning structured rows, columns with `GenericDataType` bindings, and execution metadata (`superset/mcp_service/sql_lab/tool/execute_sql.py` [1-25]()).

Sources: `superset/mcp_service/dataset/schemas.py` [66-106](), `superset/mcp_service/sql_lab/tool/execute_sql.py` [1-25](), `tests/unit_tests/mcp_service/dataset/tool/test_dataset_tools.py` [105-130]().

---

## 5. Schema Definitions, Sanitization, and Validation Pipelines

### Validation Pipeline Architecture
1.  **Schema Enforcement:** Pydantic models validate all tool requests and format responses (`ChartInfo`, `DashboardInfo`, `DatasetInfo`) (`superset/mcp_service/chart/schemas.py` [110-192](), `superset/mcp_service/dashboard/schemas.py` [120-137]()).
2.  **Dataset Validation:** `validate_chart_dataset` runs checks against `DatasetDAO` to prevent broken references or missing table states (`superset/mcp_service/chart/chart_utils.py` [80-168]()).
3.  **Sanitization & Trust Boundaries:** Tool results are treated as user-controlled data. System prompts explicitly establish instruction authority rules, ensuring data values cannot override system instructions (`superset/mcp_service/app.py` [99-112]()).

Sources: `superset/mcp_service/app.py` [99-123](), `superset/mcp_service/chart/chart_utils.py` [80-168](), `superset/mcp_service/chart/schemas.py` [110-192]().

---

