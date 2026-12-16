<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 3 Core Libraries · fetched 2026-11-16 -->

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [include/Makefile.am](include/Makefile.am)
- [include/mdbtools.h.in](include/mdbtools.h.in)
- [src/extras/Makefile.am](src/extras/Makefile.am)
- [src/libmdb/Makefile.am](src/libmdb/Makefile.am)
- [src/odbc/Makefile.am](src/odbc/Makefile.am)
- [src/sql/Makefile.am](src/sql/Makefile.am)

</details>



This page provides an overview of the three main libraries that form the foundation of MdbTools. These libraries work together to provide comprehensive access to Microsoft Access database files, from low-level file operations to high-level SQL querying and ODBC connectivity.

For detailed information about individual utilities that use these libraries, see [Command-Line Utilities](#4). For build configuration and dependencies, see [Build System and Configuration](#5).

## Library Architecture

MdbTools consists of three core libraries that build upon each other in a layered architecture:

### Library Dependencies

```mermaid
graph TD
    subgraph "Core Libraries"
        LIBMDB["libmdb.la<br/>Core MDB File Access"]
        LIBMDBSQL["libmdbsql.la<br/>SQL Query Engine"]  
        LIBMDBODBC["libmdbodbc.la<br/>ODBC Driver"]
        LIBMDBODBCW["libmdbodbcW.la<br/>Unicode ODBC Driver"]
    end
    
    subgraph "External Dependencies"
        FLEX["flex<br/>Lexical Analyzer"]
        BISON["bison ≥3.0<br/>Parser Generator"]
        GLIB["GLib ≥2.68<br/>Data Structures"]
        ODBC_LIBS["ODBC Libraries<br/>unixODBC/iODBC"]
    end
    
    subgraph "Optional Components"
        FAKEGLIB["mdbfakeglib<br/>GLib Replacement"]
        ICONV["iconv<br/>Character Conversion"]
    end
    
    %% Core Dependencies
    LIBMDBSQL --> LIBMDB
    LIBMDBODBC --> LIBMDBSQL
    LIBMDBODBC --> LIBMDB
    LIBMDBODBCW --> LIBMDBODBC
    
    %% Build Dependencies
    LIBMDBSQL -.-> FLEX
    LIBMDBSQL -.-> BISON
    LIBMDB -.-> GLIB
    LIBMDB -.-> FAKEGLIB
    LIBMDB -.-> ICONV
    LIBMDBODBC -.-> ODBC_LIBS
```

Sources: [configure.ac:55-82](), [src/libmdb/Makefile.am:1-16](), [src/sql/Makefile.am:1-11](), [src/odbc/Makefile.am:1-19]()

## libmdb - Core MDB Access

The foundational library that provides direct access to Microsoft Access database files. It handles file format detection, schema reading, data access, and low-level operations.

### Key Responsibilities

| Component | Description | Key Functions |
|-----------|-------------|---------------|
| File I/O | Page-based file access and format detection | `mdb_open()`, `mdb_read_pg()`, `mdb_close()` |
| Schema Management | Table and column definitions | `mdb_read_catalog()`, `mdb_read_table()`, `mdb_read_columns()` |
| Data Access | Row reading and data type conversion | `mdb_fetch_row()`, `mdb_bind_column()`, `mdb_col_to_string()` |
| Index Support | B-tree index traversal | `mdb_read_indices()`, `mdb_index_find_next()` |

### Core Data Structures

```mermaid
graph TD
    subgraph "File Layer"
        MdbHandle["MdbHandle<br/>• File stream<br/>• Format constants<br/>• Page buffers<br/>• Locale settings"]
        MdbFile["MdbFile<br/>• Stream handle<br/>• JET version<br/>• Database key<br/>• Statistics"]
    end
    
    subgraph "Schema Layer"
        MdbCatalogEntry["MdbCatalogEntry<br/>• Object name<br/>• Object type<br/>• Table page<br/>• Properties"]
        MdbTableDef["MdbTableDef<br/>• Column definitions<br/>• Index definitions<br/>• Row count<br/>• Usage maps"]
        MdbColumn["MdbColumn<br/>• Data type<br/>• Size & precision<br/>• Binding info<br/>• Properties"]
        MdbIndex["MdbIndex<br/>• Column mappings<br/>• Page references<br/>• Key definitions"]
    end
    
    %% Relationships
    MdbHandle --> MdbFile
    MdbHandle --> MdbCatalogEntry
    MdbCatalogEntry --> MdbTableDef
    MdbTableDef --> MdbColumn
    MdbTableDef --> MdbIndex
```

Sources: [include/mdbtools.h.in:305-472](), [src/libmdb/Makefile.am:2]()

## libmdbsql - SQL Query Engine

Provides SQL parsing and query execution capabilities on top of libmdb. This library is conditionally compiled based on the availability of flex and bison.

### Key Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| SQL Parser | Yacc/Bison grammar for SQL parsing | `parser.y` |
| Lexical Analyzer | Flex-based tokenizer | `lexer.l` |
| Query Execution | SQL statement execution engine | `mdbsql.c` |
| Search Arguments | Query optimization and filtering | Integrated with libmdb sargs |

### SQL Features

```mermaid
graph LR
    subgraph "SQL Operators"
        COMPARISON["Comparison<br/>= < > <= >= <>"]
        PATTERN["Pattern Matching<br/>LIKE ILIKE"]
        LOGICAL["Logical<br/>AND OR NOT"]
        NULL_TEST["NULL Testing<br/>IS NULL IS NOT NULL"]
    end
    
    subgraph "SQL Statements"
        SELECT["SELECT<br/>Column projection"]
        WHERE["WHERE<br/>Row filtering"]
        CONNECT["CONNECT TO<br/>Database selection"]
    end
    
    subgraph "Query Processing"
        PARSER["Parser<br/>parser.y"]
        LEXER["Lexer<br/>lexer.l"] 
        EXECUTOR["Executor<br/>mdbsql.c"]
        SARGS["Search Args<br/>Query optimization"]
    end
    
    %% Processing Flow
    LEXER --> PARSER
    PARSER --> EXECUTOR
    EXECUTOR --> SARGS
```

Sources: [configure.ac:55-82](), [src/sql/Makefile.am:5](), [NEWS:41-46]()

## ODBC Driver

Provides standards-compliant ODBC connectivity, allowing any ODBC-compatible application to access MDB files. Two variants are built: ASCII (`libmdbodbc.la`) and Unicode (`libmdbodbcW.la`).

### ODBC Components

| Library | Purpose | Character Encoding |
|---------|---------|-------------------|
| `libmdbodbc.la` | Standard ODBC driver | UTF-8 |
| `libmdbodbcW.la` | Unicode ODBC driver | UTF-16 (SQL_C_WCHAR) |

### ODBC Architecture

```mermaid
graph TD
    subgraph "ODBC Interface Layer"
        SQL_API["SQL_API Functions<br/>• SQLConnect<br/>• SQLExecDirect<br/>• SQLFetch<br/>• SQLGetData"]
        HANDLE_MGT["Handle Management<br/>• Environment<br/>• Connection<br/>• Statement<br/>• Descriptor"]
    end
    
    subgraph "ODBC Implementation"
        ODBC_C["odbc.c<br/>Core ODBC functions"]
        CONNECTPARAMS["connectparams.c<br/>Connection parameters"]
        ODBCW["odbcw.c<br/>Unicode wrapper"]
        GETPROPERTIES["getproperties.c<br/>unixODBC properties"]
    end
    
    subgraph "Backend Libraries"
        LIBMDBSQL_DEP["libmdbsql.la<br/>SQL execution"]
        LIBMDB_DEP["libmdb.la<br/>Data access"]
    end
    
    %% Dependencies
    SQL_API --> ODBC_C
    HANDLE_MGT --> CONNECTPARAMS
    ODBC_C --> LIBMDBSQL_DEP
    ODBC_C --> LIBMDB_DEP
    ODBCW --> ODBC_C
```

Sources: [src/odbc/Makefile.am:7-16](), [configure.ac:147-209](), [NEWS:48-52]()

## Conditional Compilation

The libraries are built with different feature sets based on configure-time options:

### Build Conditions

```mermaid
graph TB
    subgraph "Always Built"
        LIBMDB_ALWAYS["libmdb.la<br/>Always available"]
    end
    
    subgraph "Conditional - SQL Engine"
        FLEX_CHECK{"flex available?"}
        BISON_CHECK{"bison ≥3.0?"}
        SQL_ENABLED["SQL=true<br/>CFLAGS += -DSQL"]
        LIBMDBSQL_BUILD["libmdbsql.la<br/>Built"]
    end
    
    subgraph "Conditional - ODBC"
        ODBC_LIBS_CHECK{"ODBC libraries?"}
        SQL_REQUIRED["SQL engine required"]
        ODBC_ENABLED["HAVE_ODBC=true"]
        LIBMDBODBC_BUILD["libmdbodbc.la<br/>libmdbodbcW.la<br/>Built"]
    end
    
    %% SQL Conditions
    FLEX_CHECK -->|Yes| BISON_CHECK
    BISON_CHECK -->|Yes| SQL_ENABLED
    SQL_ENABLED --> LIBMDBSQL_BUILD
    
    %% ODBC Conditions  
    ODBC_LIBS_CHECK -->|Yes| SQL_REQUIRED
    SQL_REQUIRED -->|Available| ODBC_ENABLED
    ODBC_ENABLED --> LIBMDBODBC_BUILD
    
    %% Dependencies
    LIBMDBSQL_BUILD -.-> LIBMDB_ALWAYS
    LIBMDBODBC_BUILD -.-> LIBMDBSQL_BUILD
```

Sources: [configure.ac:55-82](), [configure.ac:195-209]()

## Library Installation

The libraries are installed to different locations based on their purpose:

| Library | Install Location | Purpose |
|---------|-----------------|---------|
| `libmdb.la` | `${libdir}` | System library location |
| `libmdbsql.la` | `${libdir}` | System library location |
| `libmdbodbc.la` | `${libdir}/odbc` | ODBC driver location |
| `libmdbodbcW.la` | `${libdir}/odbc` | ODBC driver location |

The ODBC drivers are installed to a separate subdirectory to follow ODBC driver conventions and avoid conflicts with system libraries.

Sources: [src/odbc/Makefile.am:5](), [NEWS:26-28]()

---

