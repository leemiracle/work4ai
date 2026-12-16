<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 1 MdbTools Overview · fetched 2026-11-16 -->

# MdbTools Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [doc/mdb-export.txt](doc/mdb-export.txt)
- [doc/mdb-prop.txt](doc/mdb-prop.txt)
- [doc/mdb-schema.txt](doc/mdb-schema.txt)
- [doc/mdb-sql.txt](doc/mdb-sql.txt)
- [doc/mdb-tables.txt](doc/mdb-tables.txt)
- [doc/mdb-ver.txt](doc/mdb-ver.txt)
- [src/extras/mdb-dump.c](src/extras/mdb-dump.c)

</details>



## Purpose and Scope

MdbTools is a comprehensive toolkit for reading and manipulating Microsoft Access database files (.mdb and .accdb formats) on Unix-like systems. This document provides a high-level introduction to the MdbTools system architecture, core components, and typical usage patterns.

This overview covers the foundational concepts and entry points into the MdbTools ecosystem. For detailed information about specific subsystems, see [System Architecture](#2), [Core Libraries](#3), [Command-Line Utilities](#4), and [Build System and Configuration](#5).

## What is MdbTools

MdbTools enables access to Microsoft Access databases without requiring Microsoft Access or Windows. It provides both programmatic APIs and command-line utilities for extracting data, generating schema definitions, and performing SQL queries against MDB files.

The toolkit supports multiple Microsoft Access formats:
- **JET3**: Access 97 databases with 2KB page size
- **JET4**: Access 2000/XP/2003 databases with 4KB page size  
- **ACE12/14/15/16**: Access 2007+ databases

Sources: [README.md:5-7](), [doc/mdb-ver.txt:11-18]()

## Core Architecture Overview

MdbTools follows a layered architecture with three primary libraries and various client applications built on top:

### MdbTools System Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        CLI["Command-Line Tools<br/>mdb-export, mdb-schema, mdb-sql, etc."]
        ODBC_APPS["ODBC Applications<br/>PHP, Python, Database Tools"]
    end
    
    subgraph "MdbTools Core Libraries"
        LIBMDBSQL["libmdbsql<br/>SQL Query Engine<br/>• mdb_sql_run_query()<br/>• lex/yacc parser<br/>• Search arguments (sargs)"]
        LIBMDB["libmdb<br/>Core MDB Access<br/>• mdb_open()<br/>• mdb_read_table()<br/>• mdb_fetch_row()<br/>• File I/O & Schema"]
        LIBMDBODBC["libmdbodbc<br/>ODBC Driver<br/>• SQLConnect()<br/>• SQLExecDirect()<br/>• Unicode support"]
    end
    
    subgraph "Data Sources"
        MDB_FILES["Microsoft Access Files<br/>.mdb / .accdb<br/>JET3/JET4/ACE formats"]
    end
    
    subgraph "Output Targets"
        CSV_FILES["CSV/JSON Export"]
        SQL_DATABASES["SQL Databases<br/>PostgreSQL, MySQL, SQLite"]
        DDL_OUTPUT["DDL Schema Scripts"]
    end
    
    %% Dependencies
    LIBMDBSQL --> LIBMDB
    LIBMDBODBC --> LIBMDB
    CLI --> LIBMDB
    CLI --> LIBMDBSQL
    ODBC_APPS --> LIBMDBODBC
    
    %% Data flow
    LIBMDB <--> MDB_FILES
    CLI --> CSV_FILES
    CLI --> DDL_OUTPUT
    CLI --> SQL_DATABASES
```

Sources: [README.md:11-63]()

## Core Components

### libmdb - Foundation Library

The `libmdb` library provides the fundamental MDB file access capabilities. It handles low-level file operations, schema parsing, and data extraction.

**Key Functions:**
- `mdb_open()` - Opens MDB database files
- `mdb_read_catalog()` - Reads system catalog 
- `mdb_read_table()` - Loads table definitions
- `mdb_fetch_row()` - Retrieves data rows
- `mdb_bind_column()` - Binds output columns

**Core Data Structures:**
- `MdbHandle` - Database connection handle
- `MdbTableDef` - Table schema definition
- `MdbColumn` - Column metadata
- `MdbCatalogEntry` - Database object entries

Sources: [README.md:13-15]()

### libmdbsql - SQL Query Engine

Built on top of `libmdb`, this library provides SQL parsing and query execution capabilities using flex/bison-generated parsers.

**Key Functions:**
- `mdb_sql_run_query()` - Execute SQL statements
- SQL parser supporting SELECT, WHERE, JOIN operations
- Search argument processing for optimized queries

Sources: [README.md:17-19](), [doc/mdb-sql.txt:40-56]()

### ODBC Driver

Standards-compliant ODBC driver enabling MDB access from any ODBC-compatible application.

**Key Features:**
- Unicode support (`libmdbodbcW.so`)
- Full ODBC API implementation
- Compatible with unixODBC and iODBC driver managers

Sources: [README.md:56-58]()

## Command-Line Utilities

MdbTools provides a comprehensive set of command-line tools for various database operations:

### Command-Line Tool Architecture

```mermaid
graph TB
    subgraph "Data Export Tools"
        MDB_EXPORT["mdb-export<br/>CSV/SQL export<br/>main() in src/util/mdb-export.c"]
        MDB_JSON["mdb-json<br/>JSON export<br/>main() in src/util/mdb-json.c"]
        MDB_COUNT["mdb-count<br/>Row counting<br/>main() in src/util/mdb-count.c"]
    end
    
    subgraph "Schema Tools"
        MDB_SCHEMA["mdb-schema<br/>DDL generation<br/>main() in src/util/mdb-schema.c"]
        MDB_TABLES["mdb-tables<br/>Table listing<br/>main() in src/util/mdb-tables.c"]
        MDB_VER["mdb-ver<br/>Version detection<br/>main() in src/util/mdb-ver.c"]
        MDB_PROP["mdb-prop<br/>Properties extraction<br/>main() in src/util/mdb-prop.c"]
    end
    
    subgraph "Interactive Tools"
        MDB_SQL["mdb-sql<br/>SQL shell<br/>main() in src/util/mdb-sql.c"]
    end
    
    subgraph "Core Library Dependencies"
        LIBMDB_FUNCS["libmdb functions<br/>• mdb_open()<br/>• mdb_read_catalog()<br/>• mdb_bind_column()<br/>• mdb_fetch_row()"]
        LIBMDBSQL_FUNCS["libmdbsql functions<br/>• mdb_sql_run_query()<br/>• SQL parser (lex/yacc)"]
    end
    
    %% Dependencies
    MDB_EXPORT --> LIBMDB_FUNCS
    MDB_JSON --> LIBMDB_FUNCS  
    MDB_COUNT --> LIBMDB_FUNCS
    MDB_SCHEMA --> LIBMDB_FUNCS
    MDB_TABLES --> LIBMDB_FUNCS
    MDB_VER --> LIBMDB_FUNCS
    MDB_PROP --> LIBMDB_FUNCS
    MDB_SQL --> LIBMDBSQL_FUNCS
    MDB_SQL --> LIBMDB_FUNCS
```

**Primary Tools:**
- **mdb-export**: Exports table data to CSV, SQL, or other formats
- **mdb-schema**: Generates DDL statements for database schema
- **mdb-tables**: Lists tables and database objects  
- **mdb-sql**: Interactive SQL query interface
- **mdb-ver**: Identifies MDB file format version
- **mdb-json**: Exports data in JSON format
- **mdb-count**: Counts rows in tables

Sources: [README.md:23-42](), [doc/mdb-export.txt:1-6](), [doc/mdb-sql.txt:1-13](), [doc/mdb-schema.txt:1-12]()

## Typical Use Cases

### Data Migration Workflows

1. **Database Assessment**: Use `mdb-ver` and `mdb-tables` to analyze MDB structure
2. **Schema Generation**: Use `mdb-schema` to create target database schema
3. **Data Export**: Use `mdb-export` to extract data in target format
4. **ETL Integration**: Use `mdb-count` and other tools in automated pipelines

### Development Integration

1. **ODBC Applications**: Connect via standard ODBC interface
2. **Custom Applications**: Link against `libmdb` or `libmdbsql`
3. **Scripting**: Use command-line tools in shell scripts and automation

Sources: [README.md:5-7](), [doc/mdb-export.txt:10-16]()

## Build System and Dependencies

MdbTools uses autotools (autoconf/automake) for cross-platform builds with optional dependencies:

### Build Configuration Matrix

| Component | Required Dependencies | Optional Dependencies |
|-----------|----------------------|----------------------|
| libmdb | libtool, automake, autoconf | GLib ≥2.68, iconv |
| libmdbsql | + flex, bison ≥3.0 | GNU readline |
| ODBC driver | + unixODBC or iODBC | - |
| Man pages | + GNU awk | - |

**Configuration Options:**
- `--with-unixodbc` / `--with-iodbc`: Enable ODBC driver
- `--disable-glib`: Use internal GLib replacement  
- `--disable-sql`: Disable SQL engine

Sources: [README.md:71-162]()

## File Format Support

MdbTools handles the binary structure of Microsoft Access databases across format versions:

- **Page sizes**: 2KB (JET3) vs 4KB (JET4+)
- **Character encoding**: CP1252 (JET3) vs Unicode (JET4+)
- **Schema evolution**: Catalog structure changes between versions

For detailed information about data type handling and internationalization, see [Character Encoding and Internationalization](#6.2) and [Data Type Conversion](#6.3).

Sources: [doc/mdb-ver.txt:17-18]()

## Getting Started

1. **Installation**: See package managers (apt, brew, port) or build from source
2. **Basic Usage**: Start with `mdb-ver` and `mdb-tables` to explore databases
3. **Data Export**: Use `mdb-export` for data extraction
4. **Schema Migration**: Use `mdb-schema` for DDL generation
5. **Interactive Queries**: Use `mdb-sql` for ad-hoc data analysis

For comprehensive build instructions and configuration options, see [Build System and Configuration](#5).

Sources: [README.md:91-175]()

---

