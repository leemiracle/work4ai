<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 3 Data Acquisition System · fetched 2026-11-19 -->

# Data Acquisition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msticpy/data/core/data_providers.py](msticpy/data/core/data_providers.py)
- [msticpy/data/core/data_query_reader.py](msticpy/data/core/data_query_reader.py)
- [msticpy/data/core/query_provider_connections_mixin.py](msticpy/data/core/query_provider_connections_mixin.py)
- [msticpy/data/core/query_source.py](msticpy/data/core/query_source.py)
- [msticpy/data/core/query_store.py](msticpy/data/core/query_store.py)
- [msticpy/data/drivers/driver_base.py](msticpy/data/drivers/driver_base.py)
- [tests/data/test_async_queries.py](tests/data/test_async_queries.py)
- [tests/data/test_dataqueries.py](tests/data/test_dataqueries.py)
- [tests/data/test_query_source.py](tests/data/test_query_source.py)

</details>



The Data Acquisition System is a core component of MSTICPy that provides a unified interface for retrieving security data from various sources. It abstracts the complexity of connecting to different data services, executing queries, and processing results into a consistent pandas DataFrame format. This document covers the architecture and technical implementation of this system.

For specific information about implemented data sources, see:
- [Azure Data Sources](#3.1)
- [Microsoft Defender and OData Sources](#3.2)
- [Third-Party Security Products](#3.3)
- [Mordor Data Provider](#3.4)

## Architecture Overview

The Data Acquisition System is built around several key components that work together to provide a flexible and extensible data retrieval capability:

```mermaid
classDiagram
    class QueryProvider {
        +environment: str
        +query_store: QueryStore
        +connect(connection_str)
        +exec_query(query)
        +list_queries()
        +search(terms)
        +add_connection(connection_str, alias)
    }
    
    class DriverBase {
        <<abstract>>
        +loaded: bool
        +connected: bool
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
    }
    
    class QueryProviderConnectionsMixin {
        +exec_query(query)
        +add_connection(connection_str, alias)
        +list_connections()
        #_exec_additional_connections(query)
        #_exec_split_query(split_by, query_source, query_params)
    }
    
    class QueryProviderUtilsMixin {
        +list_queries()
        +search(search_term)
        +browse_queries()
        +query_help(query_name)
    }
    
    class QueryStore {
        +environment: str
        +data_families: dict
        +import_file(query_file)
        +get_query(query_name, query_path)
        +find_query(query_name)
    }
    
    class QuerySource {
        +name: str
        +description: str
        +query: str
        +params: dict
        +metadata: dict
        +create_query(formatters, **kwargs)
        +help()
    }
    
    QueryProvider --|> QueryProviderConnectionsMixin : inherits
    QueryProvider --|> QueryProviderUtilsMixin : inherits
    QueryProvider --> DriverBase : uses
    QueryProvider --> QueryStore : contains
    QueryStore o-- QuerySource : contains
    DriverBase <|-- ConcreteDrivers : implements
```

Sources: [msticpy/data/core/data_providers.py:50-476](), [msticpy/data/core/query_provider_connections_mixin.py:39-531](), [msticpy/data/drivers/driver_base.py:25-314](), [msticpy/data/core/query_source.py:45-558](), [msticpy/data/core/query_store.py:29-403]()

## Core Components

### QueryProvider Class

The `QueryProvider` class serves as the main interface for the Data Acquisition System. It's responsible for:

1. Loading and managing query definitions through a `QueryStore`
2. Initializing data source drivers based on the specified environment
3. Connecting to data sources using the appropriate driver
4. Executing queries and processing results
5. Providing utility methods for listing, searching, and executing queries

```mermaid
flowchart TD
    User["User/Notebook"] -->|"Creates"| QP["QueryProvider"]
    QP -->|"Loads queries from"| QS["QueryStore"]
    QP -->|"Initializes"| Driver["DriverBase Implementation"]
    QP -->|"Executes queries via"| Driver
    Driver -->|"Connects to"| DataSource["Data Source\n(Sentinel, Splunk, etc.)"]
    Driver -->|"Returns results to"| QP
    QP -->|"Returns DataFrame to"| User
    QS -->|"Provides query definitions to"| QP
```

The `QueryProvider` class is implemented as a facade that coordinates the interactions between various components of the system. It inherits from two mixin classes:
- `QueryProviderConnectionsMixin`: Provides connection management capabilities
- `QueryProviderUtilsMixin`: Provides utility methods for query management

Sources: [msticpy/data/core/data_providers.py:52-443]()

### Driver System

The driver system is built on the abstract `DriverBase` class, which defines the interface for all data source drivers. Specific driver implementations handle the details of connecting to and querying different data sources.

```mermaid
classDiagram
    class DriverBase {
        <<abstract>>
        +loaded: bool
        +connected: bool
        +current_connection
        +connect(connection_str)
        +query(query, query_source)
        +query_with_results(query)
        +schema
        +driver_queries
        +public_attribs
    }
    
    class KqlDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class SplunkDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class AzureMonitorDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class OData {
        <<abstract>>
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class MDATPDriver {
        +connect(connection_str)
        +query(query, query_source)
    }
    
    class MordorDriver {
        +connect()
        +query(query, query_source)
    }
    
    DriverBase <|-- KqlDriver : extends
    DriverBase <|-- SplunkDriver : extends
    DriverBase <|-- AzureMonitorDriver : extends
    DriverBase <|-- OData : extends
    DriverBase <|-- MordorDriver : extends
    OData <|-- MDATPDriver : extends
```

The `DriverBase` class defines properties and methods that all drivers must implement, including:
- Connection management (`connect` method, `loaded` and `connected` properties)
- Query execution (`query` and `query_with_results` methods)
- Schema information (`schema` property)
- Service-provided queries (`driver_queries` property)

Driver properties are managed through the `DriverProps` class, which defines standard properties and their types:

| Property | Type | Description |
|----------|------|-------------|
| `PUBLIC_ATTRS` | dict | Public attributes exposed by the driver |
| `FORMATTERS` | dict | Formatting functions for different data types |
| `USE_QUERY_PATHS` | bool | Whether the driver uses query paths |
| `HAS_DRIVER_QUERIES` | bool | Whether the driver provides its own queries |
| `EFFECTIVE_ENV` | str | The effective data environment |
| `SUPPORTS_THREADING` | bool | Whether the driver supports parallel execution |
| `SUPPORTS_ASYNC` | bool | Whether the driver supports async execution |
| `MAX_PARALLEL` | int | Maximum number of parallel queries |
| `FILTER_ON_CONNECT` | bool | Whether to filter queries when connecting |

Sources: [msticpy/data/drivers/driver_base.py:25-314]()

### Query Store and Query Source

The query system uses two main classes:
- `QueryStore`: A repository for query definitions, organized by data family
- `QuerySource`: Represents a specific query definition with its parameters and metadata

```mermaid
classDiagram
    class QueryStore {
        +environment: str
        +data_families: dict[str, dict[str, QuerySource]]
        +query_names: Iterable[str]
        +import_file(query_file)
        +import_files(source_path, recursive)
        +get_query(query_name, query_path)
        +find_query(query_name)
        +add_query(name, query, query_paths, description)
    }
    
    class QuerySource {
        +name: str
        +description: str
        +query: str
        +params: dict
        +metadata: dict
        +default_params: Dict[str, dict]
        +required_params: Dict[str, dict]
        +data_families: List[str]
        +create_query(formatters, **kwargs)
        +help()
        +validate()
        +create_doc_string()
    }
    
    QueryStore o-- QuerySource : contains
```

The `QueryStore` loads query definitions from YAML files and organizes them by data family. The `QuerySource` class handles:
- Parameter definitions and validation
- Parameter substitution in query templates
- Type-specific formatting for parameters
- Documentation generation for queries

Sources: [msticpy/data/core/query_store.py:29-403](), [msticpy/data/core/query_source.py:45-558]()

## Query Execution Flow

When a query is executed, several components work together to process the request:

```mermaid
sequenceDiagram
    participant User as User/Notebook
    participant QP as QueryProvider
    participant QS as QueryStore
    participant QSrc as QuerySource
    participant Driver as DriverBase Implementation
    participant DS as Data Source
    
    User->>QP: call query method (e.g., SecurityAlert.list_alerts)
    QP->>QS: get_query("SecurityAlert.list_alerts")
    QS->>QP: return QuerySource
    QP->>QSrc: extract and validate parameters
    QP->>QSrc: create_query(formatters, **parameters)
    QSrc->>QP: return formatted query string
    QP->>Driver: query(query_string)
    Driver->>DS: execute query
    DS->>Driver: return results
    Driver->>QP: return DataFrame
    QP->>User: return results
```

The process involves:
1. The user calls a query method on the `QueryProvider`
2. The provider retrieves the `QuerySource` from the `QueryStore`
3. Parameters are extracted and validated
4. The query string is created by substituting parameters
5. The query is executed through the driver
6. Results are returned as a pandas DataFrame

The `_execute_query` method in `QueryProvider` is responsible for orchestrating this process:

Sources: [msticpy/data/core/data_providers.py:237-325]()

## Connection Management

The `QueryProviderConnectionsMixin` adds connection management capabilities to the `QueryProvider`:

```mermaid
flowchart TD
    QP["QueryProvider"] -->|"Creates"| D1["Primary Driver"]
    QP -->|"add_connection()"| D2["Secondary Driver 1"]
    QP -->|"add_connection()"| D3["Secondary Driver 2"]
    QP -->|"exec_query(query)"| Exec["_exec_additional_connections()"]
    Exec -->|"Create task for each driver"| Tasks["Query Tasks"]
    Tasks -->|"Check threading support"| ThreadCheck{"Supports\nthreading?"}
    ThreadCheck -->|"Yes"| Threaded["_exec_queries_threaded()"]
    ThreadCheck -->|"No"| Sync["_exec_synchronous_queries()"]
    Threaded -->|"Execute tasks in parallel"| Results["Combined Results"]
    Sync -->|"Execute tasks sequentially"| Results
    Results -->|"Return DataFrame"| QP
```

Key features:
- Adding multiple connections with the `add_connection` method
- Listing connections with the `list_connections` method
- Executing queries across all connections
- Parallel execution when supported by the driver

Sources: [msticpy/data/core/query_provider_connections_mixin.py:56-156](), [msticpy/data/core/query_provider_connections_mixin.py:158-256]()

## Query Splitting

For large time ranges, the system can split queries into smaller chunks:

```mermaid
flowchart TD
    QP["QueryProvider._execute_query()"] -->|"Detects split_query_by"| Split["_exec_split_query()"]
    Split -->|"Calculate time ranges"| Ranges["_calc_split_ranges()"]
    Ranges -->|"Return list of start/end tuples"| TimeRanges["[(start1,end1), (start2,end2), ...]"]
    Split -->|"Create query for each range"| SubQueries["Dictionary of queries"]
    Split -->|"Check threading support"| ThreadCheck{"Supports\nthreading?"}
    ThreadCheck -->|"Yes"| Threaded["_exec_queries_threaded()"]
    ThreadCheck -->|"No"| Sync["_exec_synchronous_queries()"]
    Threaded -->|"Execute tasks in parallel"| Results["Combined Results"]
    Sync -->|"Execute tasks sequentially"| Results
    Results -->|"Return DataFrame"| QP
```

The process:
1. User specifies a `split_query_by` parameter (e.g., "1h", "1d")
2. The `_calc_split_ranges` function divides the time range into smaller chunks
3. A query is created for each time range
4. Queries are executed in parallel or sequentially
5. Results are combined into a single DataFrame

Sources: [msticpy/data/core/query_provider_connections_mixin.py:238-417](), [msticpy/data/core/query_provider_connections_mixin.py:499-531]()

## Parameter Handling

The `QuerySource.create_query` method handles parameter substitution and formatting:

```mermaid
flowchart TD
    Params["Parameters from user + defaults"] -->|"Resolve aliases"| Resolved["Resolved parameters"]
    Resolved -->|"Check for missing required params"| Missing{"Missing\nparams?"}
    Missing -->|"Yes"| Error["Raise ValueError"]
    Missing -->|"No"| Format["Format parameters"]
    Format -->|"Format datetime parameters"| DateTime["_convert_datetime()"]
    Format -->|"Format list parameters"| List["_parse_param_list()"]
    Format -->|"Apply custom formatters"| Custom["_format_parameter()"]
    Custom -->|"Substitute parameters in template"| Query["query.format(**param_dict)"]
    Query -->|"Return formatted query"| Result["Final query string"]
```

Parameter types supported:
- `string`: Basic string substitution
- `int` and `number`: Numeric values
- `datetime`: Date/time values with various input formats
- `list`: Arrays of values with proper formatting

Special datetime handling:
- ISO format strings
- Python datetime objects
- Numeric offsets (e.g., -1 for 1 day ago)
- String offsets (e.g., "-1d", "-7d@d" for 7 days ago rounded to day)

Driver-specific formatters can be provided to customize parameter formatting for different data sources.

Sources: [msticpy/data/core/query_source.py:211-296](), [msticpy/data/core/query_source.py:297-319](), [msticpy/data/core/query_source.py:405-426]()

## Query Definition Files

Query definitions are stored in YAML files and loaded by the `QueryStore`. A query definition includes:

- Query template with parameter placeholders
- Parameter definitions (name, type, description, default)
- Metadata (data families, data environments)
- Optional default parameter values

Example structure of a query definition file:
```yaml
metadata:
  version: 1
  description: Security Alert queries
  data_environments: [LogAnalytics]
  data_families: [SecurityAlert]
  
defaults:
  parameters:
    start:
      description: Query start time
      type: datetime
    end:
      description: Query end time
      type: datetime

sources:
  list_alerts:
    description: List security alerts
    args:
      query: |
        SecurityAlert
        | where TimeGenerated between(datetime({start})..datetime({end}))
    parameters:
      table:
        description: Table name
        type: str
        default: SecurityAlert
```

Query definition files are loaded from several locations:
1. Built-in queries in the MSTICPy package
2. Custom paths specified in the MSTICPy configuration
3. Paths provided when creating the `QueryProvider`

Sources: [msticpy/data/core/data_query_reader.py:1-141](), [msticpy/data/core/data_providers.py:341-374]()

## Conclusion

The Data Acquisition System provides a powerful and flexible way to retrieve security data from various sources. Its modular architecture allows for easy extension to new data sources while providing a consistent interface for users.

Key strengths of the system include:
- Unified interface across diverse data sources
- Parameter validation and type-specific formatting
- Multiple connection support
- Query splitting for large time ranges
- Parallel execution when supported by drivers

For more information about specific data sources and their implementation, refer to the linked wiki pages at the top of this document.

Sources: [msticpy/data/core/data_providers.py:50-476](), [msticpy/data/core/query_provider_connections_mixin.py:39-531](), [msticpy/data/drivers/driver_base.py:25-314]()

---

