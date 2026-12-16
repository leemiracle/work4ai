<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 3 SQL and Tables · fetched 2026-11-19 -->

# SQL and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/core/sql/column.h](osquery/core/sql/column.h)
- [osquery/core/tables.cpp](osquery/core/tables.cpp)
- [osquery/core/tests/tables_tests.cpp](osquery/core/tests/tables_tests.cpp)
- [osquery/sql/CMakeLists.txt](osquery/sql/CMakeLists.txt)
- [osquery/sql/benchmarks/sql_benchmarks.cpp](osquery/sql/benchmarks/sql_benchmarks.cpp)
- [osquery/sql/sql.cpp](osquery/sql/sql.cpp)
- [osquery/sql/sqlite_encoding.cpp](osquery/sql/sqlite_encoding.cpp)
- [osquery/sql/sqlite_util.cpp](osquery/sql/sqlite_util.cpp)
- [osquery/sql/sqlite_util.h](osquery/sql/sqlite_util.h)
- [osquery/sql/tests/sqlite_util_tests.cpp](osquery/sql/tests/sqlite_util_tests.cpp)
- [osquery/sql/tests/virtual_table.cpp](osquery/sql/tests/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp](osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.h](osquery/sql/virtual_table.h)
- [osquery/tables/applications/CMakeLists.txt](osquery/tables/applications/CMakeLists.txt)
- [osquery/tables/system/CMakeLists.txt](osquery/tables/system/CMakeLists.txt)
- [osquery/tables/system/darwin/connected_displays.mm](osquery/tables/system/darwin/connected_displays.mm)
- [osquery/tables/system/darwin/secureboot.mm](osquery/tables/system/darwin/secureboot.mm)
- [osquery/tables/system/tests/CMakeLists.txt](osquery/tables/system/tests/CMakeLists.txt)
- [osquery/tables/system/tests/windows/startup_items_tests.cpp](osquery/tables/system/tests/windows/startup_items_tests.cpp)
- [osquery/tables/system/windows/startup_items.cpp](osquery/tables/system/windows/startup_items.cpp)
- [osquery/tables/system/windows/startup_items.h](osquery/tables/system/windows/startup_items.h)
- [osquery/utils/CMakeLists.txt](osquery/utils/CMakeLists.txt)
- [osquery/utils/darwin/system_profiler.h](osquery/utils/darwin/system_profiler.h)
- [osquery/utils/darwin/system_profiler.mm](osquery/utils/darwin/system_profiler.mm)
- [osquery/utils/tests/darwin/system_profiler.mm](osquery/utils/tests/darwin/system_profiler.mm)
- [specs/CMakeLists.txt](specs/CMakeLists.txt)
- [specs/darwin/connected_displays.table](specs/darwin/connected_displays.table)
- [specs/secureboot.table](specs/secureboot.table)
- [specs/startup_items.table](specs/startup_items.table)
- [tests/integration/tables/CMakeLists.txt](tests/integration/tables/CMakeLists.txt)
- [tests/integration/tables/connected_displays.cpp](tests/integration/tables/connected_displays.cpp)
- [tests/integration/tables/wmi_filter_consumer_binding.cpp](tests/integration/tables/wmi_filter_consumer_binding.cpp)
- [tools/codegen/gentable.py](tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in](tools/codegen/templates/default.cpp.in)

</details>



This document explains how osquery's SQL interface works and how the table system retrieves operating system data for SQL queries. It covers the virtual table architecture, table plugins, and the query execution flow within osquery. For information about specific table implementations, see the corresponding wiki pages for those systems like [Filesystem and OS Integration](#7).

## Overview of SQL and Tables in osquery

Osquery's core functionality is the ability to query operating system data using standard SQL. This is achieved through a virtual table architecture that maps SQL operations to C++ code that retrieves system information. When a user runs a query like `SELECT * FROM processes`, osquery translates this into appropriate system calls to gather process information and presents it as a SQL result set.

```mermaid
graph TD
    subgraph "SQL Interface"
        sql_query["SQL Query"]
        sql_engine["SQLite Engine"]
        virtual_tables["Virtual Tables"]
    end
    
    subgraph "Table Plugin System"
        table_registry["Table Registry"]
        table_plugins["Table Plugins"]
        table_implementations["Table Implementations"]
    end
    
    subgraph "Operating System"
        os_apis["OS APIs"]
        system_data["System Data"]
    end
    
    sql_query --> sql_engine
    sql_engine --> virtual_tables
    virtual_tables --> table_registry
    table_registry --> table_plugins
    table_plugins --> table_implementations
    table_implementations --> os_apis
    os_apis --> system_data
```

Sources: 
- [osquery/sql/virtual_table.cpp:5-111](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/core/tables.cpp:21-161](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

## SQL Interface

Osquery uses SQLite as its SQL engine. When users issue SQL queries, they are processed through a chain of components:

1. The query is received by the osquery SQL interface
2. The query is parsed and processed by SQLite
3. The SQLite engine interacts with virtual tables to execute the query
4. Results are returned in a tabular format

The SQL interface is implemented in `SQLPlugin` and related classes that route SQL queries to the appropriate handlers.

```mermaid
sequenceDiagram
    participant User
    participant SQLPlugin
    participant SQLiteDBManager
    participant SQLite
    participant VirtualTable
    
    User->>SQLPlugin: query("SELECT * FROM processes")
    SQLPlugin->>SQLiteDBManager: get connection
    SQLiteDBManager->>SQLPlugin: return connection
    SQLPlugin->>SQLite: prepare query
    SQLite->>VirtualTable: xBestIndex
    VirtualTable->>SQLite: index info
    SQLite->>VirtualTable: xFilter
    VirtualTable->>TablePlugin: generate(context)
    TablePlugin->>VirtualTable: return rows
    VirtualTable->>SQLite: return data
    SQLite->>SQLPlugin: results
    SQLPlugin->>User: formatted results
```

Sources:
- [osquery/sql/sql.cpp:28-100](https://github.com/osquery/osquery/blob/main/osquery/sql/sql.cpp)
- [osquery/sql/sqlite_util.cpp:159-168](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

## Virtual Table Architecture

Osquery uses SQLite's virtual table mechanism to implement tables that represent operating system data. Virtual tables provide an interface between SQL queries and custom C++ code that retrieves data from the system.

### SQLite Integration

The virtual table mechanism consists of several key components:

1. **SQLiteDBManager**: Manages SQLite database connections and attaches virtual tables.
2. **VirtualTable**: Represents a virtual table in SQLite and maintains metadata about the table.
3. **BaseCursor**: Handles the iteration over table data during query execution.

When osquery starts, it initializes SQLite and registers all the table plugins as virtual tables.

```mermaid
graph TD
    subgraph "SQLite Integration"
        sqlite["SQLite Engine"]
        vtab_mod["Virtual Table Module"]
        callbacks["SQL Callbacks"]
    end
    
    subgraph "osquery Virtual Tables"
        vtab["VirtualTable"]
        cursor["BaseCursor"]
        content["VirtualTableContent"]
    end
    
    subgraph "Table Plugin System"
        table_plugin["TablePlugin"]
        table_registry["Registry"]
    end
    
    sqlite --> vtab_mod
    vtab_mod --> callbacks
    callbacks --> vtab
    vtab --> content
    vtab --> cursor
    content --> table_plugin
    table_plugin --> table_registry
```

Sources:
- [osquery/sql/virtual_table.cpp:296-372](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/sqlite_util.cpp:297-437](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

### Virtual Table Callbacks

SQLite interacts with virtual tables through a set of callbacks defined in the virtual table module. These callbacks handle operations like creating tables, filtering data, navigating results, and cleaning up resources.

The key callbacks implemented by osquery include:

- **xCreate/xConnect**: Creates a new instance of a virtual table
- **xBestIndex**: Helps SQLite optimize query execution
- **xFilter**: Begins a scan of the table with constraints
- **xNext**: Advances to the next row
- **xEof**: Checks if all rows have been processed
- **xColumn**: Retrieves column data
- **xRowid**: Gets the unique row ID
- **xClose**: Closes a cursor
- **xDestroy**: Destroys a virtual table instance

These callbacks form the bridge between SQL queries and osquery's table implementations.

Sources:
- [osquery/sql/virtual_table.cpp:304-382](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:553-686](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Table Plugins

Table plugins are the implementations of virtual tables in osquery. Each table plugin defines a schema and implements the data retrieval logic needed to populate the table.

### Table Definition

A table plugin defines its schema through the `columns()` method, which returns the columns, their types, and options. The schema definition includes:

- Column names
- Column types (INTEGER, TEXT, BIGINT, etc.)
- Column options (INDEX, REQUIRED, ADDITIONAL, etc.)

```cpp
// Example table definition (simplified)
TableColumns MyTablePlugin::columns() const {
  return {
    std::make_tuple("id", INTEGER_TYPE, ColumnOptions::INDEX),
    std::make_tuple("name", TEXT_TYPE, ColumnOptions::DEFAULT),
    std::make_tuple("path", TEXT_TYPE, ColumnOptions::DEFAULT),
  };
}
```

Tables can also specify attributes like `EVENT_BASED`, `USER_BASED`, or `CACHEABLE` to control their behavior.

Sources:
- [osquery/core/tables.cpp:42-75](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [osquery/core/tables.cpp:251-327](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

### Table Registration

Table plugins register themselves with the osquery registry system, which makes them available to the SQL engine. Registration can happen in two ways:

1. **Runtime Registration**: Table plugins explicitly register themselves at runtime using the `REGISTER` macro.
2. **Specification-based Generation**: Many tables are defined using table specifications (.table files) and generated code.

```mermaid
graph TD
    subgraph "Table Registration"
        table_plugin["TablePlugin Implementation"]
        register["REGISTER Macro"]
        registry["Registry"]
        sql_engine["SQL Engine"]
    end
    
    subgraph "Table Specification System"
        table_spec[".table Specification"]
        code_gen["Code Generator"]
        generated_plugin["Generated TablePlugin"]
    end
    
    table_plugin -->|"registers"| register
    register -->|"adds to"| registry
    sql_engine -->|"queries"| registry
    
    table_spec -->|"input to"| code_gen
    code_gen -->|"generates"| generated_plugin
    generated_plugin -->|"registers"| register
```

Sources:
- [tools/codegen/gentable.py:10-87](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in:10-142](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

## Query Execution Flow

When a SQL query is executed, it flows through several stages:

### 1. Query Planning

The query is first parsed by SQLite, which creates an execution plan. For virtual tables, this involves calling the `xBestIndex` callback to determine the most efficient way to scan the table.

During planning, osquery:
- Identifies tables referenced in the query
- Analyzes constraints (WHERE clauses)
- Determines which columns are needed
- Plans the query execution strategy

The `QueryPlanner` class helps analyze and optimize queries.

Sources:
- [osquery/sql/sqlite_util.cpp:545-620](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

### 2. Data Generation

Once the plan is created, SQLite begins executing the query by scanning tables. For each virtual table, this involves:

1. Calling `xFilter` with the constraints from the query
2. The virtual table implementation converts these constraints to a `QueryContext`
3. The table plugin's `generate()` method is called with this context
4. The plugin retrieves data from the operating system and returns rows
5. For event-based tables, a generator function is used instead of returning all rows at once

```mermaid
sequenceDiagram
    participant SQLite
    participant VTable as VirtualTable
    participant TableImpl as TablePlugin
    participant OS as Operating System
    
    SQLite->>VTable: xFilter(constraints)
    VTable->>VTable: Build QueryContext
    VTable->>TableImpl: generate(context)
    
    alt Normal Table
        TableImpl->>OS: Retrieve system data
        OS->>TableImpl: Return data
        TableImpl->>VTable: Return rows
    else Generator Table
        TableImpl->>VTable: Return generator
        loop For each row
            VTable->>TableImpl: Pull next row
            TableImpl->>OS: Retrieve system data
            OS->>TableImpl: Return data
            TableImpl->>VTable: Yield row
        end
    end
    
    VTable->>SQLite: Return data
```

Sources:
- [osquery/sql/virtual_table.cpp:860-1083](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/core/tables.cpp:115-161](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

### 3. Result Processing

As rows are generated, they flow back through the SQLite engine:

1. The `xNext` callback advances to the next row
2. The `xColumn` callback retrieves column values for each row
3. SQLite processes the results according to the query (joins, ordering, etc.)
4. The results are returned to the caller

Sources:
- [osquery/sql/virtual_table.cpp:349-359](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:688-703](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/sqlite_util.cpp:640-697](https://github.com/osquery/osquery/blob/main/osquery/sql/sqlite_util.cpp)

## Table Specifications

Many of osquery's tables are defined using a specification system rather than direct C++ code.

### Table Definition Files

Table specifications are defined in `.table` files, which use a simple declarative syntax to define:

- Table name
- Description
- Columns with types and options
- Platform compatibility

Example table definition file:
```
table_name("processes")
description("All running processes on the host system.")
schema([
    Column("pid", INTEGER_TYPE, "Process ID"),
    Column("name", TEXT_TYPE, "The process path or command line"),
    Column("cmdline", TEXT_TYPE, "Complete argv"),
    // Additional columns...
])
implementation("system/processes@genProcesses")
```

These specification files are organized in the `specs/` directory, grouped by platform or functionality.

Sources:
- [specs/processes.table](https://github.com/osquery/osquery/blob/main/specs/processes.table)
- [tools/codegen/gentable.py:306-400](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)

### Code Generation

The specifications are processed by a code generator (`gentable.py`), which creates C++ table plugin implementations. The generator:

1. Parses the table specification
2. Generates a TablePlugin subclass with the specified schema
3. Implements the necessary virtual methods
4. Registers the table with the osquery registry

This approach makes it easier to maintain and extend osquery's table library without writing repetitive C++ code.

```mermaid
graph TD
    subgraph "Table Generation Process"
        table_specs[".table Files"]
        gentable["gentable.py"]
        templates["C++ Templates"]
        generated_cpp["Generated C++ Files"]
        compilation["Compilation"]
        table_plugins["Table Plugins"]
    end
    
    table_specs -->|"input"| gentable
    templates -->|"templates"| gentable
    gentable -->|"generates"| generated_cpp
    generated_cpp -->|"compiled into"| compilation
    compilation -->|"produces"| table_plugins
    table_plugins -->|"register with"| registry["Registry"]
```

Sources:
- [tools/codegen/gentable.py:283-310](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [tools/codegen/templates/default.cpp.in:21-143](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)
- [specs/CMakeLists.txt:8-380](https://github.com/osquery/osquery/blob/main/specs/CMakeLists.txt)

## Query Context and Constraints

The `QueryContext` is a key structure that bridges SQL constraints and table implementations. It contains:

1. Query constraints (WHERE clauses)
2. Column requirements (which columns are used in the query)
3. Cache settings

### Constraints Processing

When a query contains WHERE clauses, these are converted into constraints that tables can use to optimize data retrieval:

1. SQLite passes constraints to the `xBestIndex` callback
2. Osquery converts these to a `ConstraintList` for each column
3. Table implementations use these constraints to filter data at the source
4. Tables with indexes can use constraints to perform more efficient lookups

```mermaid
flowchart TD
    subgraph "SQL Query"
        query["SELECT * FROM processes WHERE pid = 1"]
    end
    
    subgraph "Constraint Processing"
        parser["SQL Parser"]
        xbest["xBestIndex Callback"]
        constraints["Constraint List"]
        context["Query Context"]
    end
    
    subgraph "Table Implementation"
        table_plugin["Table Plugin"]
        generate["generate() Method"]
        filter["Filter Logic"]
        data_retrieval["OS Data Retrieval"]
    end
    
    query --> parser
    parser --> xbest
    xbest --> constraints
    constraints --> context
    context --> generate
    generate --> filter
    filter --> data_retrieval
```

Sources:
- [osquery/core/tables.cpp:383-489](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [osquery/sql/virtual_table.cpp:715-858](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Advanced Features

### Caching

Osquery supports caching table results to improve performance for frequently queried tables:

1. Tables can be marked as `CACHEABLE` in their attributes
2. When a cacheable table is queried, results are stored in osquery's internal database
3. Subsequent queries use the cached results until the cache expires
4. Caching is disabled for queries with complex constraints

Caching behavior is controlled by the `TablePlugin::kCacheInterval` and `TablePlugin::kCacheStep` settings.

Sources:
- [osquery/core/tables.cpp:198-249](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)
- [tools/codegen/templates/default.cpp.in:116-129](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

### Event-based Tables

Osquery supports event-based tables that monitor system events rather than providing point-in-time data:

1. Event-based tables implement a generator function instead of returning all rows at once
2. They are typically backed by an EventSubscriber that collects events over time
3. When queried, they yield events that have occurred since the last query
4. They cannot be cached as they represent a continuous stream of data

```mermaid
graph TD
    subgraph "Event-based Table System"
        event_sub["EventSubscriber"]
        event_pub["EventPublisher"]
        event_table["Event-based Table Plugin"]
        generator["Generator Function"]
    end
    
    subgraph "Query Execution"
        sql_query["SQL Query"]
        sql_engine["SQL Engine"]
        virtual_table["Virtual Table"]
    end
    
    event_pub -->|"publishes events"| event_sub
    event_sub -->|"stores events"| event_sub
    event_table -->|"uses"| generator
    generator -->|"calls"| event_sub
    
    sql_query --> sql_engine
    sql_engine --> virtual_table
    virtual_table -->|"calls"| event_table
```

Sources:
- [osquery/sql/virtual_table.cpp:1035-1049](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [tools/codegen/templates/default.cpp.in:99-113](https://github.com/osquery/osquery/blob/main/tools/codegen/templates/default.cpp.in)

### Column Options and Types

Osquery supports various column options and types to control table behavior:

#### Column Types

| Type | SQLite Affinity | C++ Type | Description |
|------|-----------------|----------|-------------|
| INTEGER_TYPE | INTEGER | int | 32-bit integer |
| BIGINT_TYPE | INTEGER | long long int | 64-bit integer |
| TEXT_TYPE | TEXT | std::string | Text string |
| BLOB_TYPE | BLOB | std::string | Binary data |
| DOUBLE_TYPE | REAL | double | Floating point |

#### Column Options

| Option | Description |
|--------|-------------|
| INDEX | Column is an index (primary key) |
| REQUIRED | Query must include this column in constraints |
| ADDITIONAL | Additional primary key column |
| HIDDEN | Column is not shown in schema |
| OPTIMIZED | Special optimization for constraints |

These options control how tables behave when queried and how constraints are processed.

Sources:
- [tools/codegen/gentable.py:42-98](https://github.com/osquery/osquery/blob/main/tools/codegen/gentable.py)
- [osquery/core/tables.cpp:252-327](https://github.com/osquery/osquery/blob/main/osquery/core/tables.cpp)

## Integration with Extensions

Osquery's table system is designed to be extended through the extension system:

1. External processes can register new tables with osquery
2. These tables follow the same virtual table architecture
3. Queries can join built-in tables with extension tables seamlessly
4. Extension tables can be read-only or read-write

For detailed information on the extension system, see [Extensions](#5).

Sources:
- [osquery/sql/virtual_table.cpp:40-50](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)
- [osquery/sql/virtual_table.cpp:553-618](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

## Common SQL Operations

### Basic Queries

```sql
-- List all running processes
SELECT pid, name, path FROM processes;

-- List users with a specific UID
SELECT * FROM users WHERE uid = 0;

-- Join tables
SELECT p.pid, p.name, u.username 
FROM processes p JOIN users u 
ON p.uid = u.uid;
```

### Using Table-Specific Options

Some tables support special query patterns or options:

```sql
-- Use file table with a path constraint (required)
SELECT * FROM file WHERE path = '/etc/passwd';

-- Use a LIKE constraint
SELECT * FROM processes WHERE name LIKE 'osquery%';
```

The SQL interface supports standard SQLite syntax with some osquery-specific extensions and constraints based on the underlying table implementations.

Sources:
- [osquery/sql/sql.cpp:94-136](https://github.com/osquery/osquery/blob/main/osquery/sql/sql.cpp)
- [osquery/sql/virtual_table.cpp:860-1083](https://github.com/osquery/osquery/blob/main/osquery/sql/virtual_table.cpp)

---

