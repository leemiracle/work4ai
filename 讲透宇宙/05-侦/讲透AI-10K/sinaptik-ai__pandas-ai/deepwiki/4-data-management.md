<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 4 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/data_loader/loader.py](pandasai/data_loader/loader.py)
- [pandasai/data_loader/local_loader.py](pandasai/data_loader/local_loader.py)
- [pandasai/data_loader/semantic_layer_schema.py](pandasai/data_loader/semantic_layer_schema.py)
- [pandasai/query_builders/base_query_builder.py](pandasai/query_builders/base_query_builder.py)
- [pandasai/query_builders/local_query_builder.py](pandasai/query_builders/local_query_builder.py)
- [pandasai/query_builders/view_query_builder.py](pandasai/query_builders/view_query_builder.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/data_loader/test_loader.py](tests/unit_tests/data_loader/test_loader.py)
- [tests/unit_tests/dataframe/test_semantic_layer_schema.py](tests/unit_tests/dataframe/test_semantic_layer_schema.py)
- [tests/unit_tests/query_builders/test_group_by.py](tests/unit_tests/query_builders/test_group_by.py)
- [tests/unit_tests/query_builders/test_query_builder.py](tests/unit_tests/query_builders/test_query_builder.py)
- [tests/unit_tests/query_builders/test_view_query_builder.py](tests/unit_tests/query_builders/test_view_query_builder.py)

</details>



This document covers PandasAI's data management system, which provides schema-driven data loading, transformation, and query generation capabilities. The system supports multiple data sources including local files, SQL databases, and virtual views through a unified semantic layer approach.

For natural language processing and AI-driven code generation, see [Natural Language Processing](#5). For security aspects of data access and query validation, see [Security and Validation](#7).

## System Overview

PandasAI's data management system operates through a three-tier architecture: semantic schemas define data structure and metadata, loaders handle data source connectivity, and query builders generate optimized SQL for different backends.

```mermaid
graph TB
    subgraph "Schema Definition Layer"
        SemanticLayerSchema["SemanticLayerSchema"]
        Column["Column"]
        Source["Source"]
        Transformation["Transformation"]
        Relation["Relation"]
    end
    
    subgraph "Data Loader Layer"
        DatasetLoader["DatasetLoader (ABC)"]
        LocalDatasetLoader["LocalDatasetLoader"]
        SQLDatasetLoader["SQLDatasetLoader"]
        ViewDatasetLoader["ViewDatasetLoader"]
    end
    
    subgraph "Query Builder Layer"
        BaseQueryBuilder["BaseQueryBuilder"]
        LocalQueryBuilder["LocalQueryBuilder"]
        SqlQueryBuilder["SqlQueryBuilder"]
        ViewQueryBuilder["ViewQueryBuilder"]
    end
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        Parquet["Parquet Files"]
        MySQL["MySQL Database"]
        PostgreSQL["PostgreSQL Database"]
        Views["Virtual Views"]
    end
    
    SemanticLayerSchema --> DatasetLoader
    Column --> BaseQueryBuilder
    Source --> DatasetLoader
    Transformation --> BaseQueryBuilder
    Relation --> ViewQueryBuilder
    
    DatasetLoader --> LocalDatasetLoader
    DatasetLoader --> SQLDatasetLoader
    DatasetLoader --> ViewDatasetLoader
    
    LocalDatasetLoader --> LocalQueryBuilder
    SQLDatasetLoader --> SqlQueryBuilder
    ViewDatasetLoader --> ViewQueryBuilder
    
    BaseQueryBuilder --> LocalQueryBuilder
    BaseQueryBuilder --> SqlQueryBuilder
    BaseQueryBuilder --> ViewQueryBuilder
    
    LocalDatasetLoader --> CSV
    LocalDatasetLoader --> Parquet
    SQLDatasetLoader --> MySQL
    SQLDatasetLoader --> PostgreSQL
    ViewDatasetLoader --> Views
```

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-401](), [pandasai/data_loader/loader.py:22-93](), [pandasai/query_builders/base_query_builder.py:12-109]()

## Data Source Types and Integration

The system categorizes data sources into local and remote types, each handled by specialized loaders with appropriate connection management and security validation.

### Supported Data Sources

| Source Type | Loader Class | Query Builder | File Extensions |
|-------------|--------------|---------------|-----------------|
| CSV | `LocalDatasetLoader` | `LocalQueryBuilder` | .csv |
| Parquet | `LocalDatasetLoader` | `LocalQueryBuilder` | .parquet |
| MySQL | `SQLDatasetLoader` | `SqlQueryBuilder` | N/A |
| PostgreSQL | `SQLDatasetLoader` | `SqlQueryBuilder` | N/A |
| Virtual Views | `ViewDatasetLoader` | `ViewQueryBuilder` | N/A |

The loader factory pattern automatically selects the appropriate loader based on schema configuration:

```mermaid
graph TD
    schema_source["schema.source.type"]
    schema_view["schema.view"]
    
    factory["DatasetLoader.create_loader_from_schema()"]
    
    local_check{{"type in LOCAL_SOURCE_TYPES"}}
    view_check{{"schema.view exists"}}
    
    LocalDatasetLoader["LocalDatasetLoader"]
    ViewDatasetLoader["ViewDatasetLoader"]
    SQLDatasetLoader["SQLDatasetLoader"]
    
    schema_source --> factory
    schema_view --> factory
    factory --> local_check
    factory --> view_check
    
    local_check -->|"True"| LocalDatasetLoader
    view_check -->|"True"| ViewDatasetLoader
    local_check -->|"False"| SQLDatasetLoader
    view_check -->|"False"| SQLDatasetLoader
```

Sources: [pandasai/data_loader/loader.py:38-61](), [pandasai/constants.py:15-17](), [pandasai/data_loader/semantic_layer_schema.py:198-255]()

## Schema-Driven Data Management

The `SemanticLayerSchema` class serves as the central configuration object that defines data structure, transformations, relationships, and query parameters for each dataset.

### Core Schema Components

```mermaid
graph LR
    subgraph "SemanticLayerSchema Components"
        name["name: str"]
        source["source: Source"]
        columns["columns: List[Column]"]
        relations["relations: List[Relation]"]
        transformations["transformations: List[Transformation]"]
        group_by["group_by: List[str]"]
        order_by["order_by: List[str]"]
        limit["limit: int"]
    end
    
    subgraph "Column Definition"
        col_name["name: str"]
        col_type["type: str"]
        col_desc["description: str"]
        col_expr["expression: str"]
        col_alias["alias: str"]
    end
    
    subgraph "Source Configuration"
        src_type["type: str"]
        src_path["path: str"]
        src_connection["connection: SQLConnectionConfig"]
        src_table["table: str"]
    end
    
    columns --> col_name
    columns --> col_type
    columns --> col_desc
    columns --> col_expr
    columns --> col_alias
    
    source --> src_type
    source --> src_path
    source --> src_connection
    source --> src_table
```

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-302](), [pandasai/data_loader/semantic_layer_schema.py:46-74](), [pandasai/data_loader/semantic_layer_schema.py:198-255]()

### Schema Validation and Constraints

The schema system enforces several validation rules to ensure data integrity and query correctness:

- **Column uniqueness**: Duplicate column names are rejected
- **View constraints**: Views require properly formatted column names (`table.column`) and complete relationship definitions
- **Group-by validation**: Non-aggregated columns must be included in `group_by` when aggregations are present
- **Source compatibility**: View sources must be compatible for joining

Sources: [pandasai/data_loader/semantic_layer_schema.py:303-394](), [pandasai/data_loader/semantic_layer_schema.py:316-331]()

## Query Generation Pipeline

The query builder system generates optimized SQL queries based on semantic schemas, with different implementations for local files, remote databases, and virtual views.

```mermaid
graph TD
    subgraph "Query Generation Flow"
        schema_input["SemanticLayerSchema"]
        query_builder["BaseQueryBuilder._get_columns()"]
        transformation_mgr["SQLTransformationManager"]
        column_processing["Column Expression Processing"]
        sql_generation["SQL Query Generation"]
        security_validation["Security Validation"]
    end
    
    subgraph "Query Builder Types"
        LocalQueryBuilder["LocalQueryBuilder<br/>READ_CSV/READ_PARQUET"]
        SqlQueryBuilder["SqlQueryBuilder<br/>Standard SQL"]
        ViewQueryBuilder["ViewQueryBuilder<br/>Multi-table Joins"]
    end
    
    schema_input --> query_builder
    query_builder --> transformation_mgr
    transformation_mgr --> column_processing
    column_processing --> sql_generation
    sql_generation --> security_validation
    
    sql_generation --> LocalQueryBuilder
    sql_generation --> SqlQueryBuilder
    sql_generation --> ViewQueryBuilder
```

Sources: [pandasai/query_builders/base_query_builder.py:25-88](), [pandasai/query_builders/local_query_builder.py:13-28](), [pandasai/query_builders/view_query_builder.py:73-84]()

### Local Data Query Building

For local files, the `LocalQueryBuilder` generates DuckDB-compatible queries using `READ_CSV()` and `READ_PARQUET()` functions:

```mermaid
graph LR
    dataset_path["dataset_path"]
    schema_source_path["schema.source.path"]
    file_manager["ConfigManager.file_manager"]
    
    abs_path["filemanager.abs_path()"]
    source_type["schema.source.type"]
    
    csv_func["READ_CSV('path')"]
    parquet_func["READ_PARQUET('path')"]
    
    dataset_path --> abs_path
    schema_source_path --> abs_path
    file_manager --> abs_path
    
    abs_path --> source_type
    source_type -->|"csv"| csv_func
    source_type -->|"parquet"| parquet_func
```

Sources: [pandasai/query_builders/local_query_builder.py:13-28]()

## Data Loading and Execution

The data loading process combines schema-driven query generation with secure execution through specialized loaders.

### Loading Process Flow

```mermaid
sequenceDiagram
    participant Client
    participant DatasetLoader
    participant QueryBuilder
    participant Executor
    participant DataSource
    
    Client->>DatasetLoader: load()
    DatasetLoader->>QueryBuilder: build_query()
    QueryBuilder-->>DatasetLoader: SQL query
    DatasetLoader->>DatasetLoader: Security validation
    DatasetLoader->>Executor: execute_query(query)
    Executor->>DataSource: Execute SQL
    DataSource-->>Executor: Raw data
    Executor-->>DatasetLoader: DataFrame
    DatasetLoader-->>Client: Enhanced DataFrame with schema
```

Sources: [pandasai/data_loader/loader.py:84-93](), [pandasai/data_loader/local_loader.py:35-41](), [pandasai/data_loader/local_loader.py:53-67]()

### Security Integration

Local data loading includes malicious query detection before execution:

- SQL query sanitization through `is_sql_query_safe()`
- Pattern replacement for validation (e.g., `READ_PARQUET` blocks)
- DuckDB execution with error handling and runtime protection

Sources: [pandasai/data_loader/local_loader.py:53-67](), [pandasai/helpers/sql_sanitizer.py:11]()

## Virtual Views and Multi-Table Operations

Virtual views enable complex multi-table queries through relationship definitions, with automatic join generation and column aliasing.

### View Query Construction

The `ViewQueryBuilder` handles complex multi-table scenarios:

1. **Relationship processing**: Converts `relations` into SQL JOIN conditions
2. **Column aliasing**: Transforms `table.column` references to safe SQL identifiers
3. **Subquery nesting**: Creates nested queries for each dependent table
4. **Security sanitization**: Applies SQL injection protection to all identifiers

```mermaid
graph TD
    view_schema["View Schema"]
    relations["relations: List[Relation]"]
    dependencies["schema_dependencies_dict"]
    
    first_table["First table selection"]
    join_conditions["JOIN condition grouping"]
    subquery_gen["Subquery generation"]
    
    column_aliasing["Column aliasing<br/>table.column → table_column"]
    sql_sanitization["SQL identifier sanitization"]
    final_query["Final nested query"]
    
    view_schema --> relations
    view_schema --> dependencies
    
    relations --> first_table
    relations --> join_conditions
    dependencies --> subquery_gen
    
    first_table --> column_aliasing
    join_conditions --> column_aliasing
    subquery_gen --> column_aliasing
    
    column_aliasing --> sql_sanitization
    sql_sanitization --> final_query
```

Sources: [pandasai/query_builders/view_query_builder.py:100-148](), [pandasai/query_builders/view_query_builder.py:26-33](), [pandasai/helpers/sql_sanitizer.py:sanitize_view_column_name]()

---

