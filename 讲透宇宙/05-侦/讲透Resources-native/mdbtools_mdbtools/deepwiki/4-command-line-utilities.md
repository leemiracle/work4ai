<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 4 Command-Line Utilities · fetched 2026-11-16 -->

# Command-Line Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [doc/mdb-count.txt](doc/mdb-count.txt)
- [doc/mdb-import.txt](doc/mdb-import.txt)
- [doc/mdb-json.txt](doc/mdb-json.txt)
- [doc/mdb-queries.txt](doc/mdb-queries.txt)
- [src/util/mdb-count.c](src/util/mdb-count.c)
- [src/util/mdb-export.c](src/util/mdb-export.c)
- [src/util/mdb-json.c](src/util/mdb-json.c)
- [src/util/mdb-queries.c](src/util/mdb-queries.c)
- [src/util/mdb-schema.c](src/util/mdb-schema.c)
- [src/util/mdb-sql.c](src/util/mdb-sql.c)
- [src/util/mdb-tables.c](src/util/mdb-tables.c)

</details>



MdbTools provides a comprehensive suite of command-line utilities for interacting with Microsoft Access database files. These utilities offer functionality ranging from data export and schema generation to database inspection and SQL execution. Each utility is built on top of the core libraries and provides a specific interface for common database operations.

For information about the underlying libraries that power these utilities, see [Core Libraries](#3). For details about building and configuring these tools, see [Build System and Configuration](#5).

## Architecture Overview

The command-line utilities form a layer above the core MdbTools libraries, providing user-facing interfaces for common database operations:

```mermaid
graph TB
    subgraph "Command-Line Interface Layer"
        subgraph "Data Export Tools"
            EXPORT["mdb-export<br/>CSV/SQL Export"]
            JSON["mdb-json<br/>JSON Export"]
            COUNT["mdb-count<br/>Row Counting"]
        end
        
        subgraph "Schema & Metadata Tools"
            SCHEMA["mdb-schema<br/>DDL Generation"]
            TABLES["mdb-tables<br/>Object Listing"]
            QUERIES["mdb-queries<br/>Query Export"]
            VER["mdb-ver<br/>Version Info"]
            PROP["mdb-prop<br/>Properties"]
        end
        
        subgraph "Interactive Tools"
            SQL["mdb-sql<br/>SQL Shell"]
        end
    end
    
    subgraph "Core Libraries"
        LIBMDB["libmdb<br/>Core MDB Access"]
        LIBMDBSQL["libmdbsql<br/>SQL Engine"]
    end
    
    subgraph "System Resources"
        MDB_FILE["MDB Database Files"]
        STDOUT["Standard Output"]
        FILES["Output Files"]
    end
    
    %% Dependencies
    EXPORT --> LIBMDB
    JSON --> LIBMDB
    COUNT --> LIBMDB
    SCHEMA --> LIBMDB
    TABLES --> LIBMDB
    QUERIES --> LIBMDB
    VER --> LIBMDB
    PROP --> LIBMDB
    SQL --> LIBMDBSQL
    SQL --> LIBMDB
    
    %% Data Flow
    LIBMDB <--> MDB_FILE
    EXPORT --> STDOUT
    EXPORT --> FILES
    JSON --> STDOUT
    SCHEMA --> STDOUT
    SQL --> STDOUT
    
    classDef exportTools fill:#e8f5e8,stroke:#4caf50
    classDef metadataTools fill:#e3f2fd,stroke:#2196f3
    classDef interactiveTools fill:#fff3e0,stroke:#ff9800
    classDef coreLibs fill:#f3e5f5,stroke:#9c27b0
    
    class EXPORT,JSON,COUNT exportTools
    class SCHEMA,TABLES,QUERIES,VER,PROP metadataTools
    class SQL interactiveTools
    class LIBMDB,LIBMDBSQL coreLibs
```

Sources: [src/util/mdb-export.c](), [src/util/mdb-sql.c](), [src/util/mdb-schema.c](), [src/util/mdb-tables.c]()

## Common Patterns and Architecture

All MdbTools utilities follow consistent architectural patterns implemented through shared code structures:

```mermaid
graph TD
    subgraph "Utility Initialization Pattern"
        ARGS["Command Line Arguments<br/>GOptionContext parsing"]
        LOCALE["Locale Setup<br/>setlocale() calls"]
        MDB_OPEN["Database Opening<br/>mdb_open()"]
        CATALOG["Catalog Reading<br/>mdb_read_catalog()"]
    end
    
    subgraph "Core Processing"
        TABLE_OPS["Table Operations<br/>mdb_read_table()<br/>mdb_read_columns()"]
        DATA_BIND["Data Binding<br/>mdb_bind_column()"]
        ITERATION["Row Iteration<br/>mdb_fetch_row()"]
        OUTPUT["Output Generation"]
    end
    
    subgraph "Cleanup Pattern"
        FREE_TABLE["mdb_free_tabledef()"]
        MDB_CLOSE["mdb_close()"]
        GLIB_FREE["g_free() calls"]
    end
    
    ARGS --> LOCALE
    LOCALE --> MDB_OPEN
    MDB_OPEN --> CATALOG
    CATALOG --> TABLE_OPS
    TABLE_OPS --> DATA_BIND
    DATA_BIND --> ITERATION
    ITERATION --> OUTPUT
    OUTPUT --> FREE_TABLE
    FREE_TABLE --> MDB_CLOSE
    MDB_CLOSE --> GLIB_FREE
```

### Common Features

| Feature | Implementation | Used By |
|---------|---------------|---------|
| **Version Display** | `--version` flag with `MDB_FULL_VERSION` | All utilities |
| **Locale Support** | `setlocale(LC_CTYPE, "")` and UTF-8 conversion | All utilities |
| **GLib Option Parsing** | `GOptionContext` with `GOptionEntry` arrays | All utilities |
| **Memory Management** | `g_malloc()`, `g_free()`, proper cleanup | All utilities |
| **Error Handling** | Consistent error messages and exit codes | All utilities |

Sources: [src/util/mdb-export.c:87-113](), [src/util/mdb-sql.c:354-368](), [src/util/mdb-schema.c:62-81]()

## Data Export Tools

### mdb-export

The primary data export utility, supporting multiple output formats and database backends.

**Key Functions:**
- **Main Processing:** [src/util/mdb-export.c:30-356]()
- **Value Formatting:** [src/util/mdb-export.c:358-389]()
- **Escape Processing:** [src/util/mdb-export.c:391-416]()

**Output Formats:**
- CSV with customizable delimiters and quoting
- SQL INSERT statements for various database backends
- Binary data handling (strip, raw, octal, hex)

**Backend Support:** The utility integrates with MdbTools' backend system [src/util/mdb-export.c:181-186]() to generate database-specific SQL:

```mermaid
graph LR
    subgraph "Backend-Specific Processing"
        BACKEND_SELECT["Backend Selection<br/>mdb_set_default_backend()"]
        SQLITE["SQLite<br/>X'hexdata' format"]
        MYSQL["MySQL<br/>0xhexdata format"] 
        POSTGRES["PostgreSQL<br/>decode('hex', 'hex')"]
        GENERIC["Generic SQL<br/>Standard quoting"]
    end
    
    subgraph "Format Functions"
        FORMAT_VALUE["format_value()<br/>Backend-specific formatting"]
        PRINT_COL["mdb_print_col()<br/>Core printing logic"]
    end
    
    BACKEND_SELECT --> SQLITE
    BACKEND_SELECT --> MYSQL
    BACKEND_SELECT --> POSTGRES
    BACKEND_SELECT --> GENERIC
    
    SQLITE --> FORMAT_VALUE
    MYSQL --> FORMAT_VALUE
    POSTGRES --> FORMAT_VALUE
    GENERIC --> FORMAT_VALUE
    
    FORMAT_VALUE --> PRINT_COL
```

**Key Options:**
- `--insert`: Generate INSERT statements instead of CSV
- `--bin`: Binary data handling modes (strip/raw/octal/hex)
- `--batch-size`: Control bulk INSERT batch sizes
- `--delimiter`, `--quote`, `--escape`: CSV formatting control

Sources: [src/util/mdb-export.c:63-81](), [src/util/mdb-export.c:358-389]()

### mdb-json

Specialized JSON export utility for modern data interchange.

**Key Functions:**
- **JSON Output:** [src/util/mdb-json.c:89-101]()
- **Binary Handling:** [src/util/mdb-json.c:75-86]() (Base64 encoding)
- **Quoted Values:** [src/util/mdb-json.c:40-73]()

**Features:**
- MongoDB-compatible binary data format using `$binary` and `$type` fields
- Unicode escape sequences for control characters
- Configurable date/time formatting

Sources: [src/util/mdb-json.c:102-235](), [doc/mdb-json.txt]()

### mdb-count

Simple row counting utility that provides quick table statistics.

**Core Logic:** [src/util/mdb-count.c:75-82]() - Directly accesses `table->num_rows` property after reading table metadata.

Sources: [src/util/mdb-count.c:22-93](), [doc/mdb-count.txt]()

## Schema and Metadata Tools

### mdb-schema

Generates DDL (Data Definition Language) statements for database schema recreation.

**Key Functions:**
- **Option Processing:** [src/util/mdb-schema.c:109-124]()
- **Schema Export:** [src/util/mdb-schema.c:125]() calls `mdb_print_schema()`

**Export Options Control:**
```mermaid
graph TD
    subgraph "Schema Export Flags"
        DROP["MDB_SHEXP_DROPTABLE<br/>DROP TABLE statements"]
        NOTNULL["MDB_SHEXP_CST_NOTNULL<br/>NOT NULL constraints"]
        DEFAULTS["MDB_SHEXP_DEFVALUES<br/>Default values"]
        NOTEMPTY["MDB_SHEXP_CST_NOTEMPTY<br/>Not empty constraints"]
        COMMENTS["MDB_SHEXP_COMMENTS<br/>COMMENT ON statements"]
        INDEXES["MDB_SHEXP_INDEXES<br/>Index definitions"]
        RELATIONS["MDB_SHEXP_RELATIONS<br/>Foreign key constraints"]
    end
    
    subgraph "Command Line Options"
        OPT_DROP["--drop-table / --no-drop-table"]
        OPT_NULL["--not-null / --no-not-null"]
        OPT_DEF["--default-values / --no-default-values"]
        OPT_EMPTY["--not-empty / --no-not-empty"]
        OPT_COMM["--comments / --no-comments"]
        OPT_IDX["--indexes / --no-indexes"]
        OPT_REL["--relations / --no-relations"]
    end
    
    OPT_DROP --> DROP
    OPT_NULL --> NOTNULL
    OPT_DEF --> DEFAULTS
    OPT_EMPTY --> NOTEMPTY
    OPT_COMM --> COMMENTS
    OPT_IDX --> INDEXES
    OPT_REL --> RELATIONS
```

Sources: [src/util/mdb-schema.c:23-136](), [src/util/mdb-schema.c:40-57]()

### mdb-tables

Lists database objects with filtering and formatting options.

**Object Type System:** [src/util/mdb-tables.c:24-41]() defines a mapping between string names and MDB object type constants:

| String Name | MDB Constant | Description |
|-------------|--------------|-------------|
| `table` | `MDB_TABLE` | User tables |
| `systable` | `MDB_SYSTEM_TABLE` | System tables |
| `query` | `MDB_QUERY` | Stored queries |
| `form` | `MDB_FORM` | Forms |
| `report` | `MDB_REPORT` | Reports |
| `macro` | `MDB_MACRO` | Macros |
| `module` | `MDB_MODULE` | VBA modules |

**Core Logic:** [src/util/mdb-tables.c:154-176]() iterates through `mdb->catalog` and filters by object type and system table status.

Sources: [src/util/mdb-tables.c:76-184](), [src/util/mdb-tables.c:24-41]()

### mdb-queries

Handles Access stored queries, both listing and SQL extraction.

**Query Processing Architecture:**
```mermaid
graph TD
    subgraph "Query Listing Mode"
        LIST_QUERIES["mdb_list_queries()<br/>Iterate catalog for MDB_QUERY"]
        PRINT_NAMES["Print query names"]
    end
    
    subgraph "Query Export Mode"
        GET_QUERY_ID["mdb_get_query_id()<br/>Find query ID in MSysObjects"]
        READ_MSYSQUERIES["Read MSysQueries table"]
        PARSE_ATTRIBUTES["Parse attribute records<br/>3=predicate, 5=table, 6=column, 8=where, 11=sort"]
        BUILD_SQL["Construct SQL statement"]
    end
    
    subgraph "MSysQueries Attribute Types"
        ATTR_3["Attribute 3: Predicate<br/>DISTINCT, TOP, etc."]
        ATTR_5["Attribute 5: Table names"]
        ATTR_6["Attribute 6: Column expressions"]
        ATTR_8["Attribute 8: WHERE clause"]
        ATTR_11["Attribute 11: ORDER BY"]
    end
    
    READ_MSYSQUERIES --> PARSE_ATTRIBUTES
    PARSE_ATTRIBUTES --> ATTR_3
    PARSE_ATTRIBUTES --> ATTR_5
    PARSE_ATTRIBUTES --> ATTR_6
    PARSE_ATTRIBUTES --> ATTR_8
    PARSE_ATTRIBUTES --> ATTR_11
    ATTR_3 --> BUILD_SQL
    ATTR_5 --> BUILD_SQL
    ATTR_6 --> BUILD_SQL
    ATTR_8 --> BUILD_SQL
    ATTR_11 --> BUILD_SQL
```

**Key Functions:**
- **Query Listing:** [src/util/mdb-queries.c:252-272]()
- **Query ID Resolution:** [src/util/mdb-queries.c:281-318]()
- **SQL Construction:** [src/util/mdb-queries.c:166-216]()

Sources: [src/util/mdb-queries.c:42-242](), [doc/mdb-queries.txt]()

## Interactive Tools

### mdb-sql

Full-featured SQL shell with readline support and query execution capabilities.

**Architecture:**
```mermaid
graph TD
    subgraph "Input Processing"
        READLINE["readline() / fgets()<br/>Command input"]
        BUFFER["Command buffer<br/>Multi-line SQL support"]
        TERM_CHECK["SQL terminator check<br/>find_sql_terminator()"]
    end
    
    subgraph "Command Types"
        SQL_CMD["SQL Commands<br/>SELECT, etc."]
        SET_CMD["SET Commands<br/>stats, showplan, noexec"]
        META_CMD["Meta Commands<br/>go, reset, :r file"]
        EXIT_CMD["Exit Commands<br/>exit, quit, bye"]
    end
    
    subgraph "Execution Engine"
        MDB_SQL_RUN["mdb_sql_run_query()"]
        SHOWPLAN["Query plan display"]
        RESULT_DUMP["Result formatting<br/>Pretty print or delimited"]
    end
    
    READLINE --> BUFFER
    BUFFER --> TERM_CHECK
    TERM_CHECK --> SQL_CMD
    BUFFER --> SET_CMD
    BUFFER --> META_CMD
    BUFFER --> EXIT_CMD
    
    SQL_CMD --> MDB_SQL_RUN
    MDB_SQL_RUN --> SHOWPLAN
    MDB_SQL_RUN --> RESULT_DUMP
```

**Key Features:**
- **Interactive Mode:** [src/util/mdb-sql.c:414-500]() with readline history support
- **File Input:** [src/util/mdb-sql.c:421-437]() for batch processing
- **Result Formatting:** [src/util/mdb-sql.c:243-294]() with pretty-print tables
- **Query Planning:** [src/util/mdb-sql.c:159-166]() shows execution strategy

**SET Commands:** [src/util/mdb-sql.c:94-150]()
- `set stats on/off`: Enable/disable performance statistics
- `set showplan on/off`: Display query execution plans
- `set noexec on/off`: Parse queries without executing

Sources: [src/util/mdb-sql.c:318-523](), [src/util/mdb-sql.c:152-176]()

## Utility Integration Patterns

The utilities demonstrate consistent integration with the core MdbTools libraries:

```mermaid
graph TD
    subgraph "Standard Initialization Sequence"
        PARSE_ARGS["g_option_context_parse()"]
        OPEN_DB["mdb_open(filename, MDB_NOFLAGS)"]
        READ_CAT["mdb_read_catalog(mdb, object_type)"]
        SET_OPTS["Configuration calls<br/>mdb_set_date_fmt()<br/>mdb_set_bind_size()"]
    end
    
    subgraph "Table Processing Pattern"
        FIND_TABLE["mdb_read_table_by_name()<br/>or iterate catalog"]
        READ_COLS["mdb_read_columns(table)"]
        BIND_COLS["mdb_bind_column() loops"]
        FETCH_ROWS["mdb_fetch_row() iteration"]
    end
    
    subgraph "Cleanup Pattern"
        FREE_BINDS["Free bound value arrays"]
        FREE_TABLE["mdb_free_tabledef(table)"]
        CLOSE_DB["mdb_close(mdb)"]
        FREE_OPTS["g_option_context_free()"]
    end
    
    PARSE_ARGS --> OPEN_DB
    OPEN_DB --> READ_CAT
    READ_CAT --> SET_OPTS
    SET_OPTS --> FIND_TABLE
    FIND_TABLE --> READ_COLS
    READ_COLS --> BIND_COLS
    BIND_COLS --> FETCH_ROWS
    FETCH_ROWS --> FREE_BINDS
    FREE_BINDS --> FREE_TABLE
    FREE_TABLE --> CLOSE_DB
    CLOSE_DB --> FREE_OPTS
```

Sources: [src/util/mdb-export.c:164-342](), [src/util/mdb-json.c:161-233](), [src/util/mdb-schema.c:90-130]()

---

