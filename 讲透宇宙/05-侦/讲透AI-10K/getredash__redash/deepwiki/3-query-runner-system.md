<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 3 Query Runner System · fetched 2026-11-19 -->

# Query Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [client/app/assets/images/db-logos/drill.png](client/app/assets/images/db-logos/drill.png)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/big_query.py](redash/query_runner/big_query.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/google_analytics.py](redash/query_runner/google_analytics.py)
- [redash/query_runner/google_spreadsheets.py](redash/query_runner/google_spreadsheets.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/query_results.py](redash/query_runner/query_results.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_drill.py](tests/query_runner/test_drill.py)
- [tests/query_runner/test_google_spreadsheets.py](tests/query_runner/test_google_spreadsheets.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_query_results.py](tests/query_runner/test_query_results.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)
- [tests/query_runner/test_utils.py](tests/query_runner/test_utils.py)

</details>



The Query Runner System is the core component of Redash that enables connections to various data sources. It provides a unified interface for executing queries against different databases, APIs, and services while standardizing the results format for the Redash frontend. This page documents the architecture, components, and extension points of the query runner system.

For information about specific query runner implementations, see [SQL Database Query Runners](#3.1) and [NoSQL and API Query Runners](#3.2).

## Architecture Overview

The Query Runner System is designed with extensibility in mind, using a class hierarchy that makes it easy to add support for new data sources while maintaining consistent behavior across all implementations.

```mermaid
classDiagram
    class BaseQueryRunner {
        +__init__(configuration)
        +run_query(query, user) abstract
        +get_schema() 
        +test_connection()
        +configuration_schema() static
        +enabled() static
        +type() static
        +name() static
    }
    
    class BaseSQLQueryRunner {
        +get_schema()
        +_get_tables() abstract
        +_get_tables_stats()
        +supports_auto_limit
        +query_is_select_no_limit()
        +add_limit_to_query()
        +apply_auto_limit()
    }
    
    class BaseHTTPQueryRunner {
        +configuration_schema() static
        +get_auth()
        +get_response()
    }
    
    class PostgreSQL
    class MySQL
    class BigQuery
    class MongoDB
    class Python
    class ElasticSearch
    class Results
    class GoogleSpreadsheet
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseQueryRunner <|-- BaseHTTPQueryRunner
    BaseQueryRunner <|-- MongoDB
    BaseQueryRunner <|-- Python
    BaseQueryRunner <|-- Results
    BaseQueryRunner <|-- GoogleSpreadsheet
    BaseSQLQueryRunner <|-- PostgreSQL
    BaseSQLQueryRunner <|-- MySQL
    BaseSQLQueryRunner <|-- BigQuery
    BaseHTTPQueryRunner <|-- ElasticSearch
```

Sources: [redash/query_runner/__init__.py:116-266](). [redash/query_runner/__init__.py:269-327](). [redash/query_runner/__init__.py:330-371]().

### Core Components

1. **BaseQueryRunner**: Abstract base class that defines the interface all query runners must implement.
2. **BaseSQLQueryRunner**: Extends BaseQueryRunner with SQL-specific functionality like schema discovery and query limiting.
3. **BaseHTTPQueryRunner**: Extends BaseQueryRunner for HTTP-based data sources.
4. **Specific Implementations**: Concrete classes for various data sources (PostgreSQL, MongoDB, BigQuery, etc.).

### Registration System

The Query Runner System uses a registration mechanism to make query runners available to Redash. This allows for dynamic discovery of available data sources.

```mermaid
sequenceDiagram
    participant App as "Redash Application"
    participant Registry as "Query Runner Registry"
    participant Runner as "Query Runner Class"
    participant Instance as "Query Runner Instance"
    participant DataSource as "Data Source"
    
    App->>Registry: import_query_runners()
    Registry->>Runner: register(QueryRunnerClass)
    Runner->>Runner: enabled() check
    Runner-->>Registry: Store in query_runners dict if enabled
    
    App->>Registry: get_query_runner(type, configuration)
    Registry-->>App: query_runner_class
    App->>Instance: instantiate(configuration)
    
    App->>Instance: run_query(query, user)
    Instance->>DataSource: Execute query
    DataSource-->>Instance: Raw results
    Instance-->>App: Standardized results format
```

Sources: [redash/query_runner/__init__.py:408-446](). [redash/query_runner/__init__.py:411-425]().

## Query Runner Lifecycle

### Initialization

Every query runner is instantiated with a configuration that contains the necessary connection details and options. Each query runner class defines its own configuration schema that specifies required and optional parameters.

```mermaid
flowchart TD
    A["get_query_runner(type, configuration)"] --> B["Look up query_runner_class by type"]
    B --> C["Instantiate query_runner_class with configuration"]
    C --> D["Return query runner instance"]
```

Sources: [redash/query_runner/__init__.py:428-433]().

### Query Execution Flow

The core of the Query Runner System is the `run_query` method, which executes a query against a data source and returns standardized results.

```mermaid
flowchart TD
    A["run_query(query, user)"] --> B["Connect to data source"]
    B --> C["Execute query"]
    C --> D["Transform results"]
    D --> E["Return standardized format"]
    
    E --> F["{'columns': [...], 'rows': [...]}"]
    
    C -- "Error" --> G["Return error message"]
```

Sources: [redash/query_runner/__init__.py:212-214](). [redash/query_runner/pg.py:266-298](). [redash/query_runner/mongodb.py:293-394]().

### Result Format

All query runners return results in a standardized format with columns and rows, regardless of the data source:

```json
{
  "columns": [
    {"name": "column_name", "friendly_name": "Column Name", "type": "string"},
    ...
  ],
  "rows": [
    {"column_name": "value1", ...},
    ...
  ]
}
```

Sources: [redash/query_runner/pg.py:280-280](). [redash/query_runner/mongodb.py:391-391]().

## Data Type System

The Query Runner System provides a standardized type system to handle different data types across various data sources:

```mermaid
graph TD
    A["Data Source Types"] --> B["Redash Standard Types"]
    B --> C["Frontend Visualization"]
    
    subgraph "Standard Types"
    TYPE_STRING["TYPE_STRING"]
    TYPE_INTEGER["TYPE_INTEGER"]
    TYPE_FLOAT["TYPE_FLOAT"]
    TYPE_BOOLEAN["TYPE_BOOLEAN"]
    TYPE_DATE["TYPE_DATE"]
    TYPE_DATETIME["TYPE_DATETIME"]
    end
```

| Type Constant | Description | Used For |
|---------------|-------------|----------|
| TYPE_STRING   | Text values | Strings, IDs, complex types |
| TYPE_INTEGER  | Integer numbers | Whole numbers |
| TYPE_FLOAT    | Floating point numbers | Decimal values |
| TYPE_BOOLEAN  | Boolean values | True/false values |
| TYPE_DATE     | Date values | Date only |
| TYPE_DATETIME | Date and time values | Timestamps |

Sources: [redash/query_runner/__init__.py:40-45](). [redash/query_runner/pg.py:33-55](). [redash/query_runner/mongodb.py:35-42]().

## Schema Discovery

Many query runners implement the `get_schema()` method, which allows Redash to discover the structure of the data source for query auto-completion and data exploration.

```mermaid
sequenceDiagram
    participant Frontend as "Redash Frontend"
    participant Backend as "Redash Backend"
    participant Runner as "Query Runner"
    participant DataSource as "Data Source"
    
    Frontend->>Backend: Request schema
    Backend->>Runner: get_schema()
    Runner->>DataSource: Query metadata
    DataSource-->>Runner: Return metadata
    Runner-->>Backend: Process and format schema
    Backend-->>Frontend: Return schema
```

The schema is returned as a list of tables with their respective columns:

```json
[
  {
    "name": "table_name",
    "columns": ["column1", "column2", ...]
  },
  ...
]
```

Sources: [redash/query_runner/__init__.py:231-232](). [redash/query_runner/pg.py:206-250](). [redash/query_runner/mongodb.py:278-291]().

## SQL-based Query Runners

SQL-based query runners extend `BaseSQLQueryRunner` and provide additional functionality specific to SQL databases:

```mermaid
flowchart TD
    A["BaseSQLQueryRunner"] --> B["Schema Discovery"]
    A --> C["Auto-limiting queries"]
    A --> D["SQL syntax awareness"]
    
    B --> E["_get_tables()"]
    B --> F["_get_tables_stats()"]
    
    C --> G["query_is_select_no_limit()"]
    C --> H["add_limit_to_query()"]
    C --> I["apply_auto_limit()"]
```

Features specific to SQL query runners:
1. Schema discovery via metadata queries
2. Automatic query limiting to prevent large result sets
3. Type mapping from database-specific types to Redash standard types

Sources: [redash/query_runner/__init__.py:269-327](). [redash/query_runner/pg.py:141-185](). [redash/query_runner/big_query.py:101-142]().

## Example Query Runners

### PostgreSQL

The PostgreSQL query runner connects to PostgreSQL databases and supports custom SSL configurations.

```python
# Key features:
# - SSL configuration support
# - Async query execution
# - Advanced schema discovery
# - Type mapping for PostgreSQL types
```

Sources: [redash/query_runner/pg.py:141-298](). 

### MongoDB

The MongoDB query runner supports MongoDB-specific query syntax using JSON format.

```python
# Key features:
# - JSON query syntax
# - Support for MongoDB aggregation pipeline
# - Handling of MongoDB specific data types
# - Nested document flattening
```

Sources: [redash/query_runner/mongodb.py:145-395]().

### Python

The Python query runner allows executing Python code within Redash for data transformation or accessing APIs.

```python
# Key features:
# - Restricted Python execution environment
# - Access to predefined helper functions
# - Support for pandas DataFrames
# - Ability to execute queries against other data sources
```

Sources: [redash/query_runner/python.py:67-366]().

## Extending with Custom Query Runners

To create a custom query runner, developers need to:

1. Create a class that extends `BaseQueryRunner`, `BaseSQLQueryRunner`, or `BaseHTTPQueryRunner`
2. Implement the required methods (`run_query`, `configuration_schema`, etc.)
3. Register the query runner using the `register` function

```mermaid
flowchart TD
    A["Create new class"] --> B["Extend appropriate base class"]
    B --> C["Implement required methods"]
    C --> D["Define configuration_schema"]
    D --> E["Register with @register decorator"]
```

At minimum, a custom query runner must implement:

1. `run_query(query, user)` - Main method to execute queries
2. `configuration_schema()` - Class method returning configuration requirements
3. `enabled()` - Class method checking if required dependencies are available
4. `name()` - Class method returning a user-friendly name
5. `type()` - Class method returning a unique type identifier

Sources: [redash/query_runner/__init__.py:116-267](). [redash/query_runner/__init__.py:411-425]().

## Error Handling

The Query Runner System includes standardized error handling to provide consistent user feedback:

```mermaid
flowchart TD
    A["run_query(query, user)"] --> B{Execution successful?}
    B -- Yes --> C["Return (data, None)"]
    B -- No --> D["Return (None, error_message)"]
    
    E["test_connection()"] -- Exception --> F["Raise connection error"]
```

Common error types:
1. `InterruptException` - For handling query interruption
2. `JobTimeoutException` - For handling query timeouts
3. `NotSupported` - For unsupported operations
4. Database-specific exceptions - Handled and converted to error messages

Sources: [redash/query_runner/__init__.py:108-114](). [redash/query_runner/__init__.py:234-246]().

## Security Considerations

The Query Runner System includes several security features:

1. **Secret Configuration Values**: Password and credentials are marked as 'secret' in configuration schemas
2. **SSH Tunneling**: Support for secure connections via SSH tunnels
3. **Private Address Protection**: Optional blocking of requests to private network addresses
4. **Restricted Python Execution**: For the Python query runner

Sources: [redash/query_runner/__init__.py:487-522](). [redash/query_runner/python.py:70-96]().

---

