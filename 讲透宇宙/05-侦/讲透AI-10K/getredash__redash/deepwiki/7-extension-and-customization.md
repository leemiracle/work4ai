<!-- source: DeepWiki mcp.deepwiki.com · repo getredash/redash · page 7 Extension and Customization · fetched 2026-11-19 -->

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/release_manager.py](bin/release_manager.py)
- [client/app/assets/images/db-logos/excel.png](client/app/assets/images/db-logos/excel.png)
- [cypress.config.js](cypress.config.js)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [redash/query_runner/__init__.py](redash/query_runner/__init__.py)
- [redash/query_runner/csv.py](redash/query_runner/csv.py)
- [redash/query_runner/elasticsearch.py](redash/query_runner/elasticsearch.py)
- [redash/query_runner/excel.py](redash/query_runner/excel.py)
- [redash/query_runner/graphite.py](redash/query_runner/graphite.py)
- [redash/query_runner/jql.py](redash/query_runner/jql.py)
- [redash/query_runner/mongodb.py](redash/query_runner/mongodb.py)
- [redash/query_runner/mysql.py](redash/query_runner/mysql.py)
- [redash/query_runner/pg.py](redash/query_runner/pg.py)
- [redash/query_runner/python.py](redash/query_runner/python.py)
- [redash/query_runner/script.py](redash/query_runner/script.py)
- [redash/query_runner/sqlite.py](redash/query_runner/sqlite.py)
- [redash/query_runner/url.py](redash/query_runner/url.py)
- [redash/utils/human_time.py](redash/utils/human_time.py)
- [redash/utils/requests_session.py](redash/utils/requests_session.py)
- [tests/query_runner/__init__.py](tests/query_runner/__init__.py)
- [tests/query_runner/test_http.py](tests/query_runner/test_http.py)
- [tests/query_runner/test_jql.py](tests/query_runner/test_jql.py)
- [tests/query_runner/test_mongodb.py](tests/query_runner/test_mongodb.py)
- [tests/query_runner/test_python.py](tests/query_runner/test_python.py)
- [tests/query_runner/test_script.py](tests/query_runner/test_script.py)
- [viz-lib/package.json](viz-lib/package.json)
- [viz-lib/src/lib/value-format.tsx](viz-lib/src/lib/value-format.tsx)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/bar/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized-stacked.json)
- [viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json](viz-lib/src/visualizations/chart/plotly/fixtures/prepareData/line-area/normalized.json)
- [viz-lib/src/visualizations/chart/plotly/updateData.ts](viz-lib/src/visualizations/chart/plotly/updateData.ts)
- [viz-lib/src/visualizations/cohort/Cornelius.tsx](viz-lib/src/visualizations/cohort/Cornelius.tsx)
- [viz-lib/src/visualizations/counter/utils.ts](viz-lib/src/visualizations/counter/utils.ts)
- [viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx](viz-lib/src/visualizations/funnel/Renderer/FunnelBar.tsx)
- [viz-lib/src/visualizations/funnel/Renderer/index.tsx](viz-lib/src/visualizations/funnel/Renderer/index.tsx)
- [viz-lib/webpack.config.js](viz-lib/webpack.config.js)
- [viz-lib/yarn.lock](viz-lib/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This page describes the various ways you can extend and customize Redash to fit your specific needs. It covers creating custom query runners for connecting to different data sources, writing Python scripts for data transformation, using external scripts for data processing, and developing custom visualizations.

For information on contributing to the Redash project itself, see [Contributing Guidelines](#7.1).

## Extending Redash

Redash provides several mechanisms for extending its functionality:

```mermaid
flowchart TD
    subgraph "Extension Points"
        QR["Custom Query Runners"]
        PS["Python Scripting"]
        ES["External Scripts"]
        CV["Custom Visualizations"]
    end
    
    subgraph "Core Functionality"
        DP["Data Processing"]
        DV["Data Visualization"]
        DS["Data Sources Connection"]
    end
    
    QR --> DS
    PS --> DP
    ES --> DP
    CV --> DV
```

Sources: [redash/query_runner/__init__.py](), [redash/query_runner/python.py](), [redash/query_runner/script.py](), [viz-lib/package.json]()

## Custom Query Runners

Query runners are classes responsible for connecting to data sources, executing queries, and returning results in a format that Redash can process. You can extend Redash by creating custom query runners for data sources not supported out-of-the-box.

### Architecture of Query Runners

```mermaid
classDiagram
    class BaseQueryRunner {
        +should_annotate_query: bool
        +noop_query: str
        +run_query(query, user)
        +get_schema()
        +test_connection()
        +annotate_query(query, metadata)
        +fetch_columns(columns)
        +apply_auto_limit(query, should_apply)
    }
    
    class BaseSQLQueryRunner {
        +supports_auto_limit: bool
        +_get_tables(schema_dict)
        +_get_tables_stats(tables_dict)
    }
    
    class CustomQueryRunner {
        +configuration_schema()
        +type()
        +enabled()
        +run_query(query, user)
    }
    
    BaseQueryRunner <|-- BaseSQLQueryRunner
    BaseQueryRunner <|-- CustomQueryRunner
    
    class register {
        +register(query_runner_class)
    }
    
    register --> BaseQueryRunner: registers
```

Sources: [redash/query_runner/__init__.py:116-266](), [redash/query_runner/__init__.py:269-358](), [redash/query_runner/__init__.py:33-47]()

### Creating a Custom Query Runner

To create a custom query runner:

1. Create a Python class that inherits from `BaseQueryRunner` or `BaseSQLQueryRunner` (for SQL-based data sources)
2. Implement required methods:
   - `configuration_schema()` - defines the configuration options
   - `type()` - returns a unique identifier for the query runner
   - `run_query(query, user)` - executes the query and returns results
3. Register the query runner using the `register` function

Here's the basic structure of a query runner:

```python
# For BaseQueryRunner methods, see redash/query_runner/__init__.py:116-266
# For BaseSQLQueryRunner methods, see redash/query_runner/__init__.py:269-358

from redash.query_runner import BaseQueryRunner, register

class MyCustomQueryRunner(BaseQueryRunner):
    @classmethod
    def configuration_schema(cls):
        return {
            "type": "object",
            "properties": {
                "host": {"type": "string", "title": "Host"},
                "port": {"type": "number", "title": "Port"},
                # Additional configuration options
            },
            "required": ["host", "port"]
        }
    
    @classmethod
    def type(cls):
        return "my_custom_type"
    
    def run_query(self, query, user):
        # Connect to data source
        # Execute query
        # Process results
        # Return (data, error) tuple
        pass

# Register the query runner
register(MyCustomQueryRunner)
```

Sources: [redash/query_runner/__init__.py:454-525](), [redash/query_runner/pg.py:141-298](), [redash/query_runner/mongodb.py:145-292]()

### Examples from the Codebase

Studying existing query runners provides excellent references:

| Query Runner | Base Class | Purpose |
|--------------|------------|---------|
| PostgreSQL | BaseSQLQueryRunner | Connect to PostgreSQL databases |
| MongoDB | BaseQueryRunner | Connect to MongoDB databases |
| Elasticsearch | BaseQueryRunner | Connect to Elasticsearch |
| Python | BaseQueryRunner | Execute Python code |
| JQL | BaseHTTPQueryRunner | Execute JIRA JQL queries |
| Script | BaseQueryRunner | Execute external scripts |

Sources: [redash/query_runner/pg.py:141-298](), [redash/query_runner/mongodb.py:145-292](), [redash/query_runner/elasticsearch.py:52-148](), [redash/query_runner/python.py:67-443](), [redash/query_runner/jql.py:34-176](), [redash/query_runner/script.py:30-78]()

## Python Script Query Runner

The Python query runner enables you to write Python scripts directly in Redash queries, allowing for powerful data manipulation and transformation.

```mermaid
flowchart TD
    subgraph "Python Query Runner"
        PQR["Python Query Runner"]
        RPE["Restricted Python Environment"]
        CustomPrint["Custom Print"]
    end
    
    subgraph "Helper Functions"
        EQ["execute_query()"]
        ARC["add_result_column()"]
        ARR["add_result_row()"]
        GSS["get_source_schema()"]
        GQR["get_query_result()"]
    end
    
    subgraph "Other Data Sources"
        DS1["Data Source 1"]
        DS2["Data Source 2"]
    end
    
    User --> |"Writes Python Script"| PQR
    PQR --> |"Executes in"| RPE
    RPE --> |"Uses"| EQ
    RPE --> |"Uses"| ARC
    RPE --> |"Uses"| ARR
    RPE --> |"Uses"| GSS
    RPE --> |"Uses"| GQR
    RPE --> |"Writes to"| CustomPrint
    EQ --> DS1
    EQ --> DS2
    
    CustomPrint --> |"Outputs to"| User
```

Sources: [redash/query_runner/python.py:67-443]()

### Python Query Runner Features

The Python query runner:

1. Provides a restricted Python environment for security
2. Allows importing specific modules (configurable)
3. Offers helper functions for interacting with Redash
4. Enables running queries against other data sources
5. Supports pandas DataFrame operations (if pandas is installed)

### Helper Functions

The Python query runner provides several helper functions:

| Function | Description |
|----------|-------------|
| `execute_query(data_source, query, result_type=None)` | Execute a query against another data source |
| `add_result_column(result, column_name, friendly_name, column_type)` | Add a column to the results |
| `add_result_row(result, values)` | Add a row to the results |
| `get_source_schema(data_source)` | Get schema of a data source |
| `get_query_result(query_id)` | Get results of a previously executed query |

Sources: [redash/query_runner/python.py:178-297]()

### Example Python Query

```python
# Get data from PostgreSQL database
pg_data = execute_query("PostgreSQL", "SELECT * FROM users WHERE created_at > '2023-01-01'")

# Process the data
active_users = [row for row in pg_data['rows'] if row['last_login_at'] is not None]

# Create a new result set
add_result_column(result, "total_users", "Total Users", "integer")
add_result_column(result, "active_users", "Active Users", "integer")
add_result_column(result, "active_percentage", "Active %", "float")

# Calculate metrics
total = len(pg_data['rows'])
active = len(active_users)
percentage = (active / total * 100) if total > 0 else 0

# Add a row with the results
add_result_row(result, {
    "total_users": total,
    "active_users": active,
    "active_percentage": percentage
})
```

Sources: [redash/query_runner/python.py:322-550]()

## External Script Query Runner

The Script query runner allows executing external scripts and capturing their output as query results.

```mermaid
flowchart LR
    subgraph "Redash"
        SQR["Script Query Runner"]
    end
    
    subgraph "File System"
        SF["Script File"]
    end
    
    subgraph "Execution"
        SP["Subprocess"]
    end
    
    User --> |"Executes"| SQR
    SQR --> |"Reads"| SF
    SF --> |"Runs in"| SP
    SP --> |"Returns output to"| SQR
    SQR --> |"Formats and returns to"| User
```

Sources: [redash/query_runner/script.py:30-78]()

### Script Query Runner Features

1. Can execute any script accessible from the Redash server
2. Configurable script path for security
3. Option to execute through shell or directly
4. Returns script output as the query result

### Configuration

The Script query runner configuration:

```json
{
  "path": "/path/to/scripts/directory",
  "shell": true
}
```

When `path` is set to `*`, any script can be executed. Otherwise, only scripts within the specified directory can be run.

Sources: [redash/query_runner/script.py:30-50]()

### Example Usage

With the configuration above, your Redash query would simply be the name of the script to execute, with optional arguments:

```
my_script.sh arg1 arg2
```

The script should output data in a format Redash can parse (typically JSON).

Example script that outputs system information:

```bash
#!/bin/bash
# system_info.sh
echo '{"columns":[
  {"name":"metric", "type":"string"},
  {"name":"value", "type":"string"}
], "rows":[
  {"metric":"Hostname", "value":"'$(hostname)'"},
  {"metric":"Kernel", "value":"'$(uname -r)'"},
  {"metric":"Uptime", "value":"'$(uptime -p)'"}
]}'
```

Sources: [redash/query_runner/script.py:7-16](), [redash/query_runner/script.py:51-77]()

## Developing Custom Visualizations

Redash's visualization system is built using React and is designed to be extensible through the `viz-lib` package.

```mermaid
flowchart TD
    subgraph "Redash Frontend"
        QE["Query Editor"]
        QR["Query Results"]
    end
    
    subgraph "viz-lib"
        VS["Visualization System"]
        VR["Visualization Registry"]
        
        subgraph "Built-in Visualizations"
            ChartViz["Chart"]
            TableViz["Table"]
            CounterViz["Counter"]
            MapViz["Map"]
            BoxplotViz["Boxplot"]
            FunnelViz["Funnel"]
            SankeyViz["Sankey"]
            WordCloudViz["Word Cloud"]
            PivotTableViz["Pivot Table"]
        end
        
        subgraph "Custom Visualization"
            CV["Custom Viz Component"]
            CR["Renderer"]
            CE["Editor"]
            CT["TypeScript Definitions"]
        end
    end
    
    QR --> VS
    VS --> VR
    VR --> ChartViz
    VR --> TableViz
    VR --> CounterViz
    VR --> MapViz
    VR --> BoxplotViz
    VR --> FunnelViz
    VR --> SankeyViz
    VR --> WordCloudViz
    VR --> PivotTableViz
    VR --> CV
    
    CV --> CR
    CV --> CE
    CV --> CT
```

Sources: [viz-lib/package.json:1-119](), [viz-lib/src/visualizations/counter/utils.ts](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx](), [viz-lib/src/visualizations/cohort/Cornelius.tsx]()

### Visualization Library Overview

The visualization library (`viz-lib`) is built with:

1. React for UI components
2. TypeScript for type definitions
3. Various libraries for specific visualizations:
   - Plotly.js for charts
   - Leaflet for maps
   - D3 for custom visualizations

### Creating a Custom Visualization

To create a custom visualization:

1. Create a new directory under `viz-lib/src/visualizations/`
2. Create the following components:
   - `index.ts` - exports the visualization components
   - `Renderer.tsx` - responsible for rendering the visualization
   - `Editor.tsx` - provides configuration UI for the visualization
   - `utils.ts` - helper functions and utilities

3. Register your visualization in the visualization registry

Each visualization has:
- A renderer component that takes query results and renders the visualization
- An editor component that allows users to configure the visualization
- A schema that defines the configuration options
- Type definitions for visualization options and data

Sources: [viz-lib/package.json:77-99](), [viz-lib/src/visualizations/counter/utils.ts](), [viz-lib/src/visualizations/funnel/Renderer/index.tsx](), [viz-lib/webpack.config.js]()

## Conclusion

Redash offers multiple extension points that allow you to customize its functionality to meet your specific needs. Whether you're connecting to a new data source, transforming data with Python, executing external scripts, or creating custom visualizations, Redash's extensible architecture provides the flexibility required for a wide range of data analytics use cases.

By understanding these extension mechanisms, you can leverage Redash beyond its out-of-the-box capabilities and build a more tailored data analytics solution for your organization.

---

