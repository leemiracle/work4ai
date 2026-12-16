# Page: MdbTools Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/backend.c](src/libmdb/backend.c)
- [src/libmdb/data.c](src/libmdb/data.c)
- [src/libmdb/file.c](src/libmdb/file.c)
- [src/libmdb/table.c](src/libmdb/table.c)
- [src/libmdb/write.c](src/libmdb/write.c)

</details>



This document provides a comprehensive overview of the MdbTools system architecture, focusing on the core data structures, file format handling, and component interactions that enable reading and manipulating Microsoft Access database files. This covers the fundamental building blocks that all MdbTools components rely on.

For information about specific command-line utilities, see [Command-Line Utilities](#4). For details about the SQL query engine implementation, see [libmdbsql - SQL Query Engine](#3.2). For backend database integration specifics, see [Database Backend System](#6.1).

## Core Data Structures

The MdbTools architecture is built around several key data structures that represent different aspects of MDB file organization and content access.

**Core Handle and File Management**

```mermaid
graph TB
    subgraph "File Access Layer"
        MdbHandle["MdbHandle<br/>• FILE *stream<br/>• MdbFormatConstants *fmt<br/>• MdbFile *f<br/>• unsigned char pg_buf[4096]<br/>• GPtrArray *catalog"]
        MdbFile["MdbFile<br/>• FILE *stream<br/>• gboolean writable<br/>• guint32 db_key<br/>• guint8 jet_version"]
        MdbFormatConstants["MdbFormatConstants<br/>• pg_size (2048/4096)<br/>• row_count_offset<br/>• tab_* offsets<br/>• col_* offsets"]
    end
    
    subgraph "Catalog Management"
        MdbCatalogEntry["MdbCatalogEntry<br/>• object_name<br/>• object_type<br/>• table_pg<br/>• flags<br/>• GPtrArray *props"]
    end
    
    subgraph "Table Schema"
        MdbTableDef["MdbTableDef<br/>• MdbCatalogEntry *entry<br/>• GPtrArray *columns<br/>• GPtrArray *indices<br/>• guint32 num_rows<br/>• guint32 first_data_pg"]
        MdbColumn["MdbColumn<br/>• col_type<br/>• col_size<br/>• col_num<br/>• is_fixed<br/>• fixed_offset<br/>• bind_ptr"]
        MdbIndex["MdbIndex<br/>• index_type<br/>• first_pg<br/>• num_keys<br/>• key_col_num[]"]
    end
    
    subgraph "Data Access"
        MdbField["MdbField<br/>• colnum<br/>• is_null<br/>• value *<br/>• siz<br/>• start<br/>• is_fixed"]
    end
    
    MdbHandle --> MdbFile
    MdbHandle --> MdbFormatConstants
    MdbHandle --> MdbCatalogEntry
    MdbCatalogEntry --> MdbTableDef
    MdbTableDef --> MdbColumn
    MdbTableDef --> MdbIndex
    MdbColumn --> MdbField
```

*Sources: [src/libmdb/file.c:126-197](), [src/libmdb/table.c:32-39](), [src/libmdb/data.c:88-113]()*

**JET Format Constants and Version Support**

The system supports multiple JET database format versions through the `MdbFormatConstants` structure, with compile-time constants defined for JET3 and JET4+ formats.

```mermaid
graph LR
    subgraph "Format Detection"
        JET3["MdbJet3Constants<br/>• pg_size: 2048<br/>• row_count_offset: 0x08<br/>• tab_col_entry_size: 18"]
        JET4["MdbJet4Constants<br/>• pg_size: 4096<br/>• row_count_offset: 0x0c<br/>• tab_col_entry_size: 25"]
    end
    
    subgraph "Version Detection"
        VERSION_CHECK["jet_version byte at 0x14<br/>• MDB_VER_JET3<br/>• MDB_VER_JET4<br/>• MDB_VER_ACCDB_*"]
    end
    
    VERSION_CHECK --> JET3
    VERSION_CHECK --> JET4
```

*Sources: [src/libmdb/file.c:24-67](), [src/libmdb/file.c:156-173]()*

## File Structure and Page Organization

MDB files are organized as a collection of fixed-size pages, with different page types serving specific purposes in the database structure.

**Page Types and File Layout**

```mermaid
graph TB
    subgraph "MDB File Structure"
        PAGE0["Page 0: Database Header<br/>• Format identification<br/>• Encryption key<br/>• Language/code page"]
        CATALOG_PAGES["Catalog Pages<br/>• MSysObjects entries<br/>• Object metadata<br/>• Table/query definitions"]
        TABLE_DEF_PAGES["Table Definition Pages<br/>• Column schemas<br/>• Index definitions<br/>• Usage maps"]
        DATA_PAGES["Data Pages (0x0101)<br/>• Row data<br/>• Row offset table<br/>• Free space tracking"]
        INDEX_PAGES["Index Pages (0x0104)<br/>• B-tree structure<br/>• Key values<br/>• Page/row references"]
    end
    
    subgraph "Page Structure"
        PAGE_HEADER["Page Header<br/>• page_type (bytes 0-1)<br/>• free_space (bytes 2-3)<br/>• table_pg (bytes 4-7)"]
        ROW_DATA["Row Data Area<br/>• Variable size<br/>• Grows downward"]
        ROW_OFFSETS["Row Offset Table<br/>• Fixed at page end<br/>• 2 bytes per row<br/>• Grows upward"]
    end
    
    PAGE0 --> CATALOG_PAGES
    CATALOG_PAGES --> TABLE_DEF_PAGES
    TABLE_DEF_PAGES --> DATA_PAGES
    TABLE_DEF_PAGES --> INDEX_PAGES
    
    DATA_PAGES --> PAGE_HEADER
    DATA_PAGES --> ROW_DATA  
    DATA_PAGES --> ROW_OFFSETS
```

*Sources: [src/libmdb/file.c:335-392](), [src/libmdb/data.c:166-184](), [src/libmdb/data.c:400-442]()*

## Data Access and Row Processing

The system provides a layered approach to data access, from low-level page reading to high-level row binding and field extraction.

**Data Flow Architecture**

```mermaid
graph TB
    subgraph "Low-Level File I/O"
        mdb_open["mdb_open()<br/>• File detection<br/>• Format identification<br/>• Handle initialization"]
        mdb_read_pg["mdb_read_pg()<br/>• Page buffering<br/>• Decryption<br/>• Cursor management"]
        mdb_find_row["mdb_find_row()<br/>• Row offset lookup<br/>• Bounds checking<br/>• Size calculation"]
    end
    
    subgraph "Schema Management"
        mdb_read_catalog["mdb_read_catalog()<br/>• MSysObjects parsing<br/>• Object enumeration"]
        mdb_read_table["mdb_read_table()<br/>• Table definition<br/>• Usage map loading"]
        mdb_read_columns["mdb_read_columns()<br/>• Column metadata<br/>• Property assignment"]
    end
    
    subgraph "Data Processing"
        mdb_crack_row["mdb_crack_row()<br/>• Row parsing<br/>• Field extraction<br/>• Null mask handling"]
        mdb_bind_column["mdb_bind_column()<br/>• Output binding<br/>• Type conversion"]
        mdb_fetch_row["mdb_fetch_row()<br/>• Row iteration<br/>• Page advancement<br/>• Index scanning"]
    end
    
    subgraph "High-Level Access"
        mdb_read_row["mdb_read_row()<br/>• Field binding<br/>• Data conversion<br/>• Boolean handling"]
        mdb_col_to_string["mdb_col_to_string()<br/>• Type-specific formatting<br/>• Character encoding"]
    end
    
    mdb_open --> mdb_read_pg
    mdb_read_pg --> mdb_read_catalog
    mdb_read_catalog --> mdb_read_table
    mdb_read_table --> mdb_read_columns
    mdb_read_columns --> mdb_fetch_row
    mdb_fetch_row --> mdb_find_row
    mdb_find_row --> mdb_crack_row
    mdb_crack_row --> mdb_read_row
    mdb_read_row --> mdb_bind_column
    mdb_bind_column --> mdb_col_to_string
```

*Sources: [src/libmdb/file.c:233-257](), [src/libmdb/data.c:313-378](), [src/libmdb/table.c:237-352](), [src/libmdb/write.c:197-305]()*

## Backend Abstraction System

MdbTools provides a flexible backend system that allows schema generation and data export to multiple target database systems through a unified interface.

**Backend Architecture**

```mermaid
graph TB
    subgraph "Backend Registry"
        mdb_init_backends["mdb_init_backends()<br/>• Hash table creation<br/>• Built-in registration"]
        mdb_register_backend["mdb_register_backend()<br/>• Type mapping<br/>• Capability flags<br/>• SQL templates"]
    end
    
    subgraph "Backend Implementations"
        ACCESS["access backend<br/>• MdbBackendType mdb_access_types[]<br/>• Bracket quoting<br/>• DROP TABLE support"]
        POSTGRES["postgres backend<br/>• MdbBackendType mdb_postgres_types[]<br/>• Schema support<br/>• SERIAL type mapping"]
        MYSQL["mysql backend<br/>• MdbBackendType mdb_mysql_types[]<br/>• Backtick quoting<br/>• AUTO_INCREMENT support"]
        SQLITE["sqlite backend<br/>• MdbBackendType mdb_sqlite_types[]<br/>• Simplified types<br/>• PRIMARY KEY constraints"]
    end
    
    subgraph "Type Conversion"
        mdb_get_colbacktype["mdb_get_colbacktype()<br/>• Column type lookup<br/>• Auto-increment detection<br/>• Date format selection"]
        quote_schema_name["quote_schema_name()<br/>• Backend-specific quoting<br/>• Namespace handling"]
        mdb_colbacktype_takes_length["mdb_colbacktype_takes_length()<br/>• Length requirement check<br/>• Precision/scale support"]
    end
    
    subgraph "Schema Generation"
        generate_table_schema["generate_table_schema()<br/>• DDL generation<br/>• Constraint creation<br/>• Comment handling"]
        mdb_print_indexes["mdb_print_indexes()<br/>• Index DDL<br/>• Primary key constraints"]
        mdb_get_relationships["mdb_get_relationships()<br/>• Foreign key DDL<br/>• MSysRelationships parsing"]
    end
    
    mdb_init_backends --> ACCESS
    mdb_init_backends --> POSTGRES  
    mdb_init_backends --> MYSQL
    mdb_init_backends --> SQLITE
    
    mdb_register_backend --> mdb_get_colbacktype
    mdb_get_colbacktype --> quote_schema_name
    quote_schema_name --> generate_table_schema
    generate_table_schema --> mdb_print_indexes
    generate_table_schema --> mdb_get_relationships
```

*Sources: [src/libmdb/backend.c:324-417](), [src/libmdb/backend.c:274-302](), [src/libmdb/backend.c:902-1091]()*

**Backend Type Mapping Example**

| MDB Type | Access | PostgreSQL | MySQL | SQLite |
|----------|---------|------------|-------|--------|
| `MDB_BOOL` | Boolean | BOOLEAN | boolean | INTEGER |
| `MDB_TEXT` | Text | VARCHAR | varchar | varchar |
| `MDB_LONGINT` | Long Integer | INTEGER | int | INTEGER |
| `MDB_DATETIME` | DateTime | TIMESTAMP | datetime | DateTime |
| `MDB_NUMERIC` | Numeric | NUMERIC | numeric | INTEGER |

*Sources: [src/libmdb/backend.c:27-146]()*

## Writing and Index Management

The system supports write operations with automatic index maintenance and row packing for different JET format versions.

**Write Operation Flow**

```mermaid
graph TB
    subgraph "Row Writing"
        mdb_insert_row["mdb_insert_row()<br/>• Row validation<br/>• Space allocation<br/>• Index updates"]
        mdb_pack_row["mdb_pack_row()<br/>• Field serialization<br/>• Format-specific packing<br/>• Null mask generation"]
        mdb_add_row_to_pg["mdb_add_row_to_pg()<br/>• Page modification<br/>• Offset table update<br/>• Free space tracking"]
    end
    
    subgraph "Format-Specific Packing"
        mdb_pack_row3["mdb_pack_row3()<br/>• JET3 format<br/>• Jump table handling<br/>• 8-bit column count"]
        mdb_pack_row4["mdb_pack_row4()<br/>• JET4 format<br/>• 16-bit offsets<br/>• Variable length support"]
    end
    
    subgraph "Index Maintenance"
        mdb_update_indexes["mdb_update_indexes()<br/>• Multi-index support<br/>• Key extraction"]
        mdb_update_index["mdb_update_index()<br/>• B-tree updates<br/>• Leaf page modification"]
        mdb_add_row_to_leaf_pg["mdb_add_row_to_leaf_pg()<br/>• Index entry creation<br/>• Page balancing"]
    end
    
    mdb_insert_row --> mdb_pack_row
    mdb_pack_row --> mdb_pack_row3
    mdb_pack_row --> mdb_pack_row4
    mdb_pack_row --> mdb_add_row_to_pg
    mdb_insert_row --> mdb_update_indexes
    mdb_update_indexes --> mdb_update_index
    mdb_update_index --> mdb_add_row_to_leaf_pg
```

*Sources: [src/libmdb/write.c:595-634](), [src/libmdb/write.c:460-481](), [src/libmdb/write.c:520-533]()*

This architecture provides a robust foundation for all MdbTools operations, from simple data extraction to complex schema migration and write operations, while maintaining compatibility across different JET database format versions.

---

# Page: Core Libraries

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

# Page: libmdb - Core MDB Access

# libmdb - Core MDB Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/catalog.c](src/libmdb/catalog.c)
- [src/libmdb/data.c](src/libmdb/data.c)
- [src/libmdb/file.c](src/libmdb/file.c)
- [src/libmdb/iconv.c](src/libmdb/iconv.c)
- [src/libmdb/index.c](src/libmdb/index.c)
- [src/libmdb/table.c](src/libmdb/table.c)
- [src/libmdb/write.c](src/libmdb/write.c)

</details>



This page covers libmdb, the foundational library that provides low-level access to Microsoft Access MDB database files. It handles file I/O, format detection, schema parsing, data reading/writing, and index management. For SQL query processing, see [libmdbsql - SQL Query Engine](#3.2). For ODBC connectivity, see [ODBC Driver](#3.3).

## Core Data Structures

libmdb operates through several key data structures that represent different aspects of the MDB file format:

```mermaid
graph TB
    MdbHandle["MdbHandle<br/>• f: MdbFile*<br/>• fmt: MdbFormatConstants*<br/>• pg_buf: page buffer<br/>• catalog: GPtrArray*"]
    
    MdbFile["MdbFile<br/>• stream: FILE*<br/>• jet_version<br/>• writable: bool<br/>• refs: int"]
    
    MdbCatalogEntry["MdbCatalogEntry<br/>• object_name<br/>• object_type<br/>• table_pg<br/>• flags<br/>• props: GPtrArray*"]
    
    MdbTableDef["MdbTableDef<br/>• columns: GPtrArray*<br/>• indices: GPtrArray*<br/>• num_rows<br/>• usage_map<br/>• first_data_pg"]
    
    MdbColumn["MdbColumn<br/>• col_type<br/>• col_size<br/>• col_num<br/>• bind_ptr<br/>• len_ptr<br/>• is_fixed"]
    
    MdbIndex["MdbIndex<br/>• first_pg<br/>• num_keys<br/>• key_col_num[10]<br/>• key_col_order[10]<br/>• flags"]
    
    MdbHandle --> MdbFile
    MdbHandle --> MdbCatalogEntry
    MdbCatalogEntry --> MdbTableDef
    MdbTableDef --> MdbColumn
    MdbTableDef --> MdbIndex
```

Sources: [src/libmdb/file.c:126-197](), [src/libmdb/table.c:32-39](), [src/libmdb/catalog.c:66-168]()

The `MdbHandle` serves as the central context object, containing file information, format constants, and page buffers. Each handle maintains a catalog of database objects through `MdbCatalogEntry` structures.

## File Operations

libmdb provides core file I/O operations for reading and writing MDB files:

```mermaid
graph TD
    mdb_open["mdb_open()<br/>Opens MDB file"]
    mdb_handle_from_stream["mdb_handle_from_stream()<br/>Creates handle from stream"]
    mdb_read_pg["mdb_read_pg()<br/>Reads 4KB pages"]
    mdb_write_pg["mdb_write_pg()<br/>Writes pages"]
    mdb_close["mdb_close()<br/>Closes file/handle"]
    
    subgraph "Format Detection"
        jet_version["jet_version detection<br/>JET3: 2KB pages<br/>JET4+: 4KB pages"]
        format_constants["MdbFormatConstants<br/>• pg_size<br/>• row_count_offset<br/>• tab_*_offset"]
    end
    
    subgraph "Encryption Support"
        db_key["db_key extraction"]
        rc4_decrypt["RC4 decryption<br/>mdbi_rc4()"]
    end
    
    mdb_open --> mdb_handle_from_stream
    mdb_handle_from_stream --> jet_version
    mdb_handle_from_stream --> db_key
    mdb_read_pg --> rc4_decrypt
    mdb_write_pg --> rc4_decrypt
```

Sources: [src/libmdb/file.c:233-257](), [src/libmdb/file.c:126-197](), [src/libmdb/file.c:335-392](), [src/libmdb/write.c:75-112]()

The library automatically detects JET3 vs JET4 format and applies appropriate constants. Pages are automatically decrypted using the database key if encryption is present.

## Schema Management

Schema operations provide access to database metadata through the system catalog:

```mermaid
graph LR
    mdb_read_catalog["mdb_read_catalog()<br/>Reads MSysObjects table"]
    mdb_read_table["mdb_read_table()<br/>Parses table definition page"]
    mdb_read_columns["mdb_read_columns()<br/>Extracts column metadata"]
    mdb_read_indices["mdb_read_indices()<br/>Parses index definitions"]
    
    subgraph "MSysObjects Fields"
        obj_id["Id: table page number"]
        obj_name["Name: object name"]
        obj_type["Type: object type"]
        obj_flags["Flags: object flags"]
        obj_props["LvProp: KKD properties"]
    end
    
    subgraph "Table Definition Page"
        tab_num_rows["num_rows offset"]
        tab_num_cols["num_cols offset"]
        tab_usage_map["usage_map reference"]
        tab_first_dpg["first_data_pg"]
    end
    
    mdb_read_catalog --> obj_id
    mdb_read_catalog --> obj_name
    mdb_read_catalog --> obj_type
    mdb_read_table --> tab_num_rows
    mdb_read_table --> tab_usage_map
    mdb_read_columns --> mdb_read_table
    mdb_read_indices --> mdb_read_table
```

Sources: [src/libmdb/catalog.c:66-168](), [src/libmdb/table.c:58-128](), [src/libmdb/table.c:237-352](), [src/libmdb/index.c:207-383]()

The catalog system reads the MSysObjects system table to enumerate all database objects, then parses individual table definition pages to extract detailed schema information.

## Data Access Operations

Data retrieval follows a structured pattern of binding columns and fetching rows:

```mermaid
graph TD
    mdb_bind_column["mdb_bind_column()<br/>Binds memory to column"]
    mdb_rewind_table["mdb_rewind_table()<br/>Reset to first page"]
    mdb_fetch_row["mdb_fetch_row()<br/>Read next row"]
    mdb_read_row["mdb_read_row()<br/>Process row data"]
    mdb_crack_row["mdb_crack_row()<br/>Parse row structure"]
    mdb_xfer_bound_data["mdb_xfer_bound_data()<br/>Convert data types"]
    
    subgraph "Row Structure"
        row_cols["Column count"]
        fixed_cols["Fixed-length columns"]
        var_cols["Variable-length columns"]
        null_mask["NULL bitmask"]
        var_offsets["Variable column offsets"]
    end
    
    subgraph "Data Conversion"
        mdb_col_to_string["mdb_col_to_string()<br/>Type-specific conversion"]
        mdb_unicode2ascii["mdb_unicode2ascii()<br/>Text encoding"]
        mdb_date_to_string["mdb_date_to_string()<br/>Date formatting"]
    end
    
    mdb_bind_column --> mdb_fetch_row
    mdb_rewind_table --> mdb_fetch_row
    mdb_fetch_row --> mdb_read_row
    mdb_read_row --> mdb_crack_row
    mdb_crack_row --> fixed_cols
    mdb_crack_row --> var_cols
    mdb_crack_row --> null_mask
    mdb_read_row --> mdb_xfer_bound_data
    mdb_xfer_bound_data --> mdb_col_to_string
    mdb_col_to_string --> mdb_unicode2ascii
```

Sources: [src/libmdb/data.c:88-138](), [src/libmdb/data.c:452-510](), [src/libmdb/data.c:313-378](), [src/libmdb/data.c:197-305](), [src/libmdb/data.c:272-312]()

The `mdb_crack_row` function is central to data access, parsing the binary row format into individual field components. It handles both fixed and variable-length columns, NULL masks, and compression.

## Data Writing and Modification

libmdb supports writing data back to MDB files through row packing and page management:

```mermaid
graph TD
    mdb_insert_row["mdb_insert_row()<br/>Insert new row"]
    mdb_pack_row["mdb_pack_row()<br/>Serialize row data"]
    mdb_add_row_to_pg["mdb_add_row_to_pg()<br/>Add to page"]
    mdb_update_row["mdb_update_row()<br/>Modify existing row"]
    mdb_replace_row["mdb_replace_row()<br/>Replace row data"]
    
    subgraph "Row Packing (JET4)"
        pack_fixed["Fixed columns first"]
        pack_variable["Variable columns"]
        pack_eod["End-of-data marker"]
        pack_offsets["Variable column offsets"]
        pack_null_mask["NULL bitmask"]
    end
    
    subgraph "Page Management"
        mdb_pg_get_freespace["mdb_pg_get_freespace()<br/>Check available space"]
        mdb_new_data_pg["mdb_new_data_pg()<br/>Create new page"]
        mdb_write_pg["mdb_write_pg()<br/>Write page to file"]
    end
    
    mdb_insert_row --> mdb_pack_row
    mdb_pack_row --> pack_fixed
    mdb_pack_row --> pack_variable
    mdb_pack_row --> pack_null_mask
    mdb_insert_row --> mdb_add_row_to_pg
    mdb_add_row_to_pg --> mdb_pg_get_freespace
    mdb_add_row_to_pg --> mdb_write_pg
    mdb_update_row --> mdb_replace_row
```

Sources: [src/libmdb/write.c:594-634](), [src/libmdb/write.c:460-481](), [src/libmdb/write.c:639-700](), [src/libmdb/write.c:701-764](), [src/libmdb/write.c:483-493]()

Row packing differs between JET3 and JET4 formats, with JET4 using 16-bit offsets and JET3 using a more complex compression scheme with jump tables.

## Index Management

libmdb provides index traversal and search capabilities:

```mermaid
graph TD
    mdb_index_find_next["mdb_index_find_next()<br/>Traverse index entries"]
    mdb_index_chain["MdbIndexChain<br/>• cur_depth<br/>• pages[MAX_DEPTH]<br/>• last_leaf_found"]
    mdb_find_next_leaf["mdb_find_next_leaf()<br/>Navigate to leaf pages"]
    mdb_index_unwind["mdb_index_unwind()<br/>Backtrack index tree"]
    
    subgraph "Index Page Structure"
        index_bitmap["Bitmap for entry positions"]
        index_entries["Index entries with:<br/>• Key data<br/>• Page/Row reference"]
        index_compression["Key compression"]
    end
    
    subgraph "Search Arguments"
        mdb_index_test_sargs["mdb_index_test_sargs()<br/>Apply search filters"]
        mdb_index_hash_text["mdb_index_hash_text()<br/>Text key hashing"]
        idx_to_text["Translation tables"]
    end
    
    mdb_index_find_next --> mdb_index_chain
    mdb_index_find_next --> mdb_find_next_leaf
    mdb_find_next_leaf --> mdb_index_unwind
    mdb_index_find_next --> index_bitmap
    mdb_index_find_next --> mdb_index_test_sargs
    mdb_index_test_sargs --> mdb_index_hash_text
    mdb_index_hash_text --> idx_to_text
```

Sources: [src/libmdb/index.c:814-889](), [src/libmdb/index.c:678-726](), [src/libmdb/index.c:775-801](), [src/libmdb/index.c:494-559](), [src/libmdb/index.c:384-426]()

Index traversal uses an `MdbIndexChain` to maintain state across page boundaries. Text keys are hashed using language-specific translation tables for efficient comparison.

## Character Encoding Support

libmdb handles character encoding conversion between MDB internal formats and UTF-8:

```mermaid
graph LR
    subgraph "JET3 Text"
        jet3_codepage["Code page encoding<br/>(1252, 850, etc.)"]
        jet3_iconv["iconv conversion<br/>to UTF-8"]
    end
    
    subgraph "JET4 Unicode"
        unicode_compressed["Unicode compression<br/>0xFF 0xFE prefix"]
        decompress_unicode["decompress_unicode()<br/>Expand to UCS-2"]
        ucs2_to_utf8["Convert UCS-2 to UTF-8"]
    end
    
    subgraph "API Functions"
        mdb_unicode2ascii["mdb_unicode2ascii()<br/>Read text from MDB"]
        mdb_ascii2unicode["mdb_ascii2unicode()<br/>Write text to MDB"]
        mdb_target_charset["mdb_target_charset()<br/>Get output encoding"]
    end
    
    jet3_codepage --> jet3_iconv
    unicode_compressed --> decompress_unicode
    decompress_unicode --> ucs2_to_utf8
    mdb_unicode2ascii --> jet3_iconv
    mdb_unicode2ascii --> ucs2_to_utf8
```

Sources: [src/libmdb/iconv.c:139-168](), [src/libmdb/iconv.c:174-249](), [src/libmdb/iconv.c:26-47](), [src/libmdb/iconv.c:327-362]()

The library automatically detects and handles Unicode compression in JET4 files, where alternating null bytes are omitted and restored during decompression.

## Memory Management and Resource Handling

libmdb uses GLib data structures for consistent memory management:

| Function | Purpose | Memory Handling |
|----------|---------|-----------------|
| `mdb_alloc_tabledef` | Allocate table structure | `g_malloc0` |
| `mdb_free_tabledef` | Free table and components | Recursive cleanup |
| `mdb_clone_handle` | Duplicate handle | Reference counting |
| `mdb_free_columns` | Free column array | `g_ptr_array_free` |
| `mdb_free_indices` | Free index array | Cleanup with sargs |

Sources: [src/libmdb/table.c:32-57](), [src/libmdb/file.c:297-330](), [src/libmdb/table.c:219-236]()

The library employs reference counting for `MdbFile` structures to support handle cloning, and uses GPtrArrays extensively for dynamic collections of objects.

---

# Page: libmdbsql - SQL Query Engine

# libmdbsql - SQL Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mdbsql.h](include/mdbsql.h)
- [src/libmdb/sargs.c](src/libmdb/sargs.c)
- [src/sql/lexer.l](src/sql/lexer.l)
- [src/sql/mdbsql.c](src/sql/mdbsql.c)
- [src/sql/parser.y](src/sql/parser.y)

</details>



The libmdbsql library provides SQL query parsing and execution capabilities for Microsoft Access (MDB) databases. It implements a complete SQL engine that can parse SQL statements, execute queries against MDB files, and return structured results. This library sits on top of libmdb and provides the SQL interface used by the ODBC driver and the `mdb-sql` command-line utility.

For information about the underlying MDB file access, see [libmdb - Core MDB Access](#3.1). For ODBC driver functionality, see [ODBC Driver](#3.3).

## Architecture Overview

The libmdbsql system consists of three main subsystems that work together to provide complete SQL query functionality:

```mermaid
graph TB
    subgraph "libmdbsql SQL Query Engine"
        subgraph "SQL Parser"
            LEXER["Lexer (lexer.l)<br/>Token Recognition"]
            PARSER["Parser (parser.y)<br/>Grammar Rules"]
            LEXER --> PARSER
        end
        
        subgraph "Query Execution"
            SQLENGINE["MdbSQL Engine<br/>mdb_sql_run_query()"]
            SELECTEXEC["Select Execution<br/>mdb_sql_select()"]
            BINDCOLS["Column Binding<br/>mdb_sql_bind_all()"]
            SQLENGINE --> SELECTEXEC
            SELECTEXEC --> BINDCOLS
        end
        
        subgraph "Search Arguments"
            SARGTREE["MdbSargNode Tree<br/>WHERE clause processing"]
            SARGTEST["Sarg Testing<br/>mdb_test_sargs()"]
            INDEXSCAN["Index Optimization<br/>mdb_find_indexable_sargs()"]
            SARGTREE --> SARGTEST
            SARGTREE --> INDEXSCAN
        end
    end
    
    subgraph "libmdb Core"
        MDBHANDLE["MdbHandle<br/>Database connection"]
        TABLEDEF["MdbTableDef<br/>Table structure"]
        INDEXSYS["Index System<br/>mdb_index_scan_init()"]
    end
    
    subgraph "External Interfaces"
        MDBSQLCLI["mdb-sql utility"]
        ODBCDRV["ODBC Driver"]
        CLIENTAPPS["Client Applications"]
    end
    
    PARSER --> SQLENGINE
    SQLENGINE --> SARGTREE
    SELECTEXEC --> MDBHANDLE
    SELECTEXEC --> TABLEDEF
    INDEXSCAN --> INDEXSYS
    
    MDBSQLCLI --> SQLENGINE
    ODBCDRV --> SQLENGINE
    CLIENTAPPS --> ODBCDRV
```

Sources: [src/sql/mdbsql.c:1-955](), [src/sql/lexer.l:1-148](), [src/sql/parser.y:1-258](), [src/libmdb/sargs.c:1-376](), [include/mdbsql.h:1-113]()

## Core Data Structures

The SQL engine is built around several key data structures that manage query state and execution:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `MdbSQL` | Main query context | `mdb`, `columns`, `tables`, `sarg_tree`, `cur_table` |
| `MdbSQLColumn` | Column metadata | `name`, `disp_size`, `bind_addr` |
| `MdbSQLTable` | Table reference | `name`, `alias` |
| `MdbSargNode` | Search argument tree node | `op`, `value`, `col`, `left`, `right` |

```mermaid
graph TB
    subgraph "MdbSQL Query Context"
        MDBSQL["MdbSQL<br/>• mdb: MdbHandle*<br/>• columns: GPtrArray*<br/>• tables: GPtrArray*<br/>• sarg_tree: MdbSargNode*<br/>• cur_table: MdbTableDef*<br/>• bound_values: GPtrArray*"]
        
        SQLCOL["MdbSQLColumn<br/>• name: char*<br/>• disp_size: int<br/>• bind_addr: void*<br/>• bind_type: int"]
        
        SQLTAB["MdbSQLTable<br/>• name: char*<br/>• alias: char*"]
        
        SARGNODE["MdbSargNode<br/>• op: int (MDB_EQUAL, MDB_GT, etc)<br/>• value: MdbSargValue<br/>• col: MdbColumn*<br/>• left/right: MdbSargNode*"]
    end
    
    MDBSQL --> SQLCOL
    MDBSQL --> SQLTAB  
    MDBSQL --> SARGNODE
    
    subgraph "Sarg Tree Structure"
        ROOTNODE["Root Node<br/>MDB_AND/MDB_OR"]
        LEFTNODE["Left Child<br/>Column comparison"]
        RIGHTNODE["Right Child<br/>Column comparison"]
        
        ROOTNODE --> LEFTNODE
        ROOTNODE --> RIGHTNODE
    end
    
    SARGNODE -.-> ROOTNODE
```

Sources: [include/mdbsql.h:30-69](), [src/sql/mdbsql.c:62-75]()

## SQL Parser Implementation

The SQL parser is implemented using flex and bison to provide robust SQL statement parsing:

### Lexical Analysis

The lexer tokenizes SQL statements and recognizes keywords, identifiers, operators, and literals:

```mermaid
graph LR
    subgraph "Token Types"
        KEYWORDS["SQL Keywords<br/>SELECT, FROM, WHERE<br/>AND, OR, NOT"]
        OPERATORS["Operators<br/>EQ, GT, LT, LIKE<br/>GTEQ, LTEQ, NEQ"]
        IDENTIFIERS["Identifiers<br/>NAME, IDENT<br/>quoted names"]
        LITERALS["Literals<br/>STRING, NUMBER<br/>PATH"]
    end
    
    SQLTEXT["SQL Text Input"] --> LEXER["Lexer (lexer.l)"]
    LEXER --> KEYWORDS
    LEXER --> OPERATORS  
    LEXER --> IDENTIFIERS
    LEXER --> LITERALS
    
    KEYWORDS --> PARSER["Parser (parser.y)"]
    OPERATORS --> PARSER
    IDENTIFIERS --> PARSER
    LITERALS --> PARSER
```

The lexer supports:
- Case-insensitive keywords
- Quoted identifiers with embedded quotes (`"name""with""quotes"`)
- Bracketed identifiers (`[table name with spaces]`)
- String literals with embedded quotes (`'text''with''quotes'`)
- Numeric literals including scientific notation

Sources: [src/sql/lexer.l:52-131]()

### Grammar Rules

The parser implements a complete SQL grammar supporting:

| SQL Feature | Grammar Rule | Implementation |
|-------------|--------------|----------------|
| SELECT queries | `SELECT column_list FROM table WHERE sarg_list` | `mdb_sql_select()` |
| Database connection | `CONNECT TO database` | `mdb_sql_open()` |
| Table description | `DESCRIBE TABLE table` | `mdb_sql_describe_table()` |
| Table listing | `LIST TABLES` | `mdb_sql_listtables()` |
| WHERE clauses | Complex sarg expressions with AND/OR/NOT | Sarg tree construction |
| LIMIT clauses | `LIMIT number` or `TOP number [PERCENT]` | `mdb_sql_add_limit()` |

Sources: [src/sql/parser.y:87-236]()

## Query Execution Engine

The query execution engine processes parsed SQL statements and coordinates data retrieval:

```mermaid
graph TB
    subgraph "Query Execution Flow"
        RUNQUERY["mdb_sql_run_query()<br/>Entry point"]
        PARSEQL["parse_sql()<br/>Parse SQL string"]
        BINDALL["mdb_sql_bind_all()<br/>Bind result columns"]
        
        RUNQUERY --> PARSEQL
        PARSEQL --> BINDALL
    end
    
    subgraph "Query Type Handlers"
        SELECT["mdb_sql_select()<br/>Handle SELECT queries"]
        DESCRIBE["mdb_sql_describe_table()<br/>Generate table schema"]
        LISTTABLES["mdb_sql_listtables()<br/>List database tables"]
        CONNECT["mdb_sql_open()<br/>Open database connection"]
    end
    
    subgraph "Data Processing"
        COLUMNRES["Column Resolution<br/>Match names to MdbColumn"]
        SARGPROC["Sarg Processing<br/>Build search tree"]
        INDEXOPT["Index Optimization<br/>Find indexable sargs"]
        FETCHROWS["Row Fetching<br/>mdb_sql_fetch_row()"]
    end
    
    PARSEQL --> SELECT
    PARSEQL --> DESCRIBE
    PARSEQL --> LISTTABLES 
    PARSEQL --> CONNECT
    
    SELECT --> COLUMNRES
    SELECT --> SARGPROC
    SARGPROC --> INDEXOPT
    COLUMNRES --> FETCHROWS
```

### SELECT Query Processing

The `mdb_sql_select()` function implements the core SELECT query logic:

1. **Table Resolution**: Locates the target table using `mdb_read_table_by_name()`
2. **Column Validation**: Verifies all requested columns exist in the table
3. **Sarg Resolution**: Maps column names in WHERE clauses to `MdbColumn` structures
4. **Index Optimization**: Identifies indexable search arguments for performance
5. **Query Setup**: Initializes table scanning and prepares for row fetching

Sources: [src/sql/mdbsql.c:748-853]()

## Search Arguments (Sargs) System

The search arguments system implements WHERE clause processing through a tree-based approach:

```mermaid
graph TB
    subgraph "Sarg Tree Construction"
        SARGADD["mdb_sql_add_sarg()<br/>Add leaf node"]
        SARGAND["mdb_sql_add_and()<br/>Add AND node"]
        SARGOR["mdb_sql_add_or()<br/>Add OR node"]
        SARGNOT["mdb_sql_add_not()<br/>Add NOT node"]
    end
    
    subgraph "Sarg Tree Evaluation"
        WALKFUNC["mdb_sql_walk_tree()<br/>Tree traversal"]
        TESTSARGS["mdb_test_sargs()<br/>Evaluate against row"]
        TESTNODE["mdb_test_sarg_node()<br/>Test single node"]
        TESTSARG["mdb_test_sarg()<br/>Test column value"]
    end
    
    subgraph "Optimization"
        FINDINDEX["mdb_find_indexable_sargs()<br/>Identify index-friendly sargs"]
        INDEXSCAN["Index Scanning<br/>Use indexes when possible"]
    end
    
    subgraph "Data Type Support"
        TESTSTRING["mdb_test_string()<br/>Text comparisons"]
        TESTINT["mdb_test_int()<br/>Integer comparisons"] 
        TESTDOUBLE["mdb_test_double()<br/>Float comparisons"]
    end
    
    SARGADD --> WALKFUNC
    SARGAND --> WALKFUNC
    SARGOR --> WALKFUNC
    SARGNOT --> WALKFUNC
    
    WALKFUNC --> TESTSARGS
    TESTSARGS --> TESTNODE
    TESTNODE --> TESTSARG
    
    WALKFUNC --> FINDINDEX
    FINDINDEX --> INDEXSCAN
    
    TESTSARG --> TESTSTRING
    TESTSARG --> TESTINT
    TESTSARG --> TESTDOUBLE
```

### Sarg Node Structure

Each `MdbSargNode` represents either a logical operator (AND, OR, NOT) or a comparison operation:

- **Logical Operators**: Have left and right children pointing to other nodes
- **Comparison Operators**: Have a column reference and comparison value
- **Unary Operators**: NOT operations have only a left child

### Supported Operators

| Operator | MDB Constant | Description |
|----------|--------------|-------------|
| `=` | `MDB_EQUAL` | Equality comparison |
| `>` | `MDB_GT` | Greater than |
| `<` | `MDB_LT` | Less than |
| `>=` | `MDB_GTEQ` | Greater than or equal |
| `<=` | `MDB_LTEQ` | Less than or equal |
| `<>` | `MDB_NEQ` | Not equal |
| `LIKE` | `MDB_LIKE` | Pattern matching (case-sensitive) |
| `ILIKE` | `MDB_ILIKE` | Pattern matching (case-insensitive) |
| `IS NULL` | `MDB_ISNULL` | Null value test |
| `IS NOT NULL` | `MDB_NOTNULL` | Non-null value test |

Sources: [src/libmdb/sargs.c:42-376](), [src/sql/mdbsql.c:200-295]()

## Integration with libmdb

libmdbsql integrates tightly with libmdb to provide SQL access to MDB databases:

```mermaid
graph TB
    subgraph "SQL Layer (libmdbsql)"
        MDBSQL["MdbSQL Context"]
        SARGPROCESSING["Sarg Processing"]
        COLUMNBINDING["Column Binding"]
    end
    
    subgraph "Core Layer (libmdb)"
        MDBHANDLE["MdbHandle<br/>Database connection"]
        TABLEDEF["MdbTableDef<br/>Table metadata"]
        MDBCOLUMN["MdbColumn<br/>Column definitions"]
        INDEXSYSTEM["Index System"]
        ROWFETCH["Row Fetching"]
    end
    
    subgraph "Data Flow"
        SQLQUERY["SQL Query"] --> MDBSQL
        MDBSQL --> SARGPROCESSING
        SARGPROCESSING --> TABLEDEF
        COLUMNBINDING --> MDBCOLUMN
        TABLEDEF --> INDEXSYSTEM
        INDEXSYSTEM --> ROWFETCH
    end
    
    MDBSQL -.-> MDBHANDLE
    TABLEDEF -.-> MDBCOLUMN
```

### Key Integration Points

1. **Database Connection**: `MdbSQL.mdb` holds the `MdbHandle` connection
2. **Table Access**: `MdbSQL.cur_table` references the active `MdbTableDef`
3. **Sarg Integration**: `MdbTableDef.sarg_tree` receives the compiled search tree
4. **Column Binding**: Uses `mdb_bind_column_by_name()` for result binding
5. **Row Fetching**: Delegates to `mdb_fetch_row()` with sarg filtering

### Memory Management

The SQL engine implements comprehensive memory management:

- **Initialization**: `mdb_sql_init()` allocates and initializes the `MdbSQL` structure
- **Reset**: `mdb_sql_reset()` clears query state while preserving the connection
- **Cleanup**: `mdb_sql_exit()` performs complete cleanup including database closure
- **Error Handling**: `mdb_sql_error()` provides centralized error reporting

Sources: [src/sql/mdbsql.c:147-184](), [src/sql/mdbsql.c:536-565]()

## Function Reference

### Core API Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `mdb_sql_init()` | Initialize SQL context | None |
| `mdb_sql_run_query()` | Parse and execute SQL | `MdbSQL*`, `query_string` |
| `mdb_sql_open()` | Open database connection | `MdbSQL*`, `database_path` |
| `mdb_sql_close()` | Close database connection | `MdbSQL*` |
| `mdb_sql_bind_all()` | Bind all result columns | `MdbSQL*` |
| `mdb_sql_fetch_row()` | Fetch next result row | `MdbSQL*`, `MdbTableDef*` |
| `mdb_sql_exit()` | Clean up SQL context | `MdbSQL*` |

### Query Building Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `mdb_sql_add_column()` | Add column to SELECT list | Called by parser for each column |
| `mdb_sql_add_table()` | Add table to FROM clause | Called by parser for table name |
| `mdb_sql_add_sarg()` | Add search argument | Called by parser for WHERE conditions |
| `mdb_sql_add_limit()` | Add LIMIT/TOP clause | Called by parser for result limiting |

Sources: [include/mdbsql.h:73-105](), [src/sql/mdbsql.c:482-520]()

---

# Page: ODBC Driver

# ODBC Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/odbc/getproperties.c](src/odbc/getproperties.c)
- [src/odbc/mdbodbc.h](src/odbc/mdbodbc.h)
- [src/odbc/odbc.c](src/odbc/odbc.c)
- [src/odbc/odbcw.c](src/odbc/odbcw.c)

</details>



## Purpose and Scope

The ODBC Driver component provides a standards-compliant ODBC interface for accessing Microsoft Access database files through MdbTools. This driver implements the core ODBC API functions, enabling any ODBC-compatible application (database tools, programming languages, ETL pipelines) to connect to and query MDB files transparently.

For information about the underlying SQL query processing, see [libmdbsql - SQL Query Engine](#3.2). For details about database connection parameters and configuration, see [Connection Management](#6.5).

## Architecture Overview

The ODBC driver is implemented as a shared library (`libmdbodbc.so`) that sits between ODBC client applications and the core MdbTools libraries. It translates ODBC API calls into corresponding MdbTools operations and provides the necessary handle management and state tracking required by the ODBC specification.

### ODBC Driver Architecture

```mermaid
graph TB
    subgraph "ODBC Client Applications"
        APP1["Database Tools"]
        APP2["Programming Languages<br/>(PHP, Python, etc.)"]
        APP3["ETL Pipelines"]
    end
    
    subgraph "ODBC Driver Manager"
        DM["unixODBC / iODBC<br/>Driver Manager"]
    end
    
    subgraph "MdbTools ODBC Driver (libmdbodbc.so)"
        subgraph "Handle Management"
            HENV["struct _henv<br/>SQLAllocEnv<br/>SQLFreeEnv"]
            HDBC["struct _hdbc<br/>SQLAllocConnect<br/>SQLFreeConnect"]
            HSTMT["struct _hstmt<br/>SQLAllocStmt<br/>SQLFreeStmt"]
        end
        
        subgraph "Connection Layer"
            CONN["SQLConnect<br/>SQLDriverConnect<br/>SQLDisconnect"]
            PARAMS["ConnectParams<br/>DSN/DBQ parsing"]
        end
        
        subgraph "SQL Execution"
            PREP["SQLPrepare<br/>SQLExecute<br/>SQLExecDirect"]
            META["SQLColumns<br/>SQLDescribeCol<br/>SQLNumResultCols"]
        end
        
        subgraph "Data Retrieval"
            FETCH["SQLFetch<br/>SQLExtendedFetch"]
            BIND["SQLBindCol<br/>SQLGetData"]
            CONVERT["Type conversion<br/>_odbc_get_client_type"]
        end
        
        subgraph "Unicode Support"
            UNICODE["SQLConnectW<br/>SQLExecDirectW<br/>unicode2ascii"]
        end
    end
    
    subgraph "MdbTools Core"
        LIBMDBSQL["libmdbsql<br/>MdbSQL struct<br/>mdb_sql_*"]
        LIBMDB["libmdb<br/>MdbHandle<br/>mdb_*"]
    end
    
    subgraph "Data Source"
        MDB["MDB Files<br/>MS Access Databases"]
    end
    
    APP1 --> DM
    APP2 --> DM
    APP3 --> DM
    DM --> HENV
    
    HENV --> HDBC
    HDBC --> HSTMT
    
    CONN --> PARAMS
    PREP --> META
    FETCH --> BIND
    BIND --> CONVERT
    
    CONN --> LIBMDBSQL
    PREP --> LIBMDBSQL
    FETCH --> LIBMDBSQL
    META --> LIBMDBSQL
    
    LIBMDBSQL --> LIBMDB
    LIBMDB --> MDB
```

Sources: [src/odbc/odbc.c:1-2970](), [src/odbc/mdbodbc.h:42-80](), [src/odbc/odbcw.c:1-266]()

## Handle Management System

The ODBC driver implements a three-tier handle hierarchy as required by the ODBC specification. Each handle type manages specific resources and maintains parent-child relationships to ensure proper cleanup and state management.

### ODBC Handle Hierarchy

```mermaid
graph TD
    subgraph "Environment Handle (_henv)"
        ENV["struct _henv<br/>• GPtrArray *connections<br/>• char sqlState[6]"]
        ENV_FUNCS["SQLAllocEnv()<br/>SQLFreeEnv()<br/>SQLSetEnvAttr()"]
    end
    
    subgraph "Connection Handle (_hdbc)"
        DBC["struct _hdbc<br/>• struct _henv *henv<br/>• MdbSQL *sqlconn<br/>• ConnectParams *params<br/>• GPtrArray *statements<br/>• mdb_locale_t locale"]
        DBC_FUNCS["SQLAllocConnect()<br/>SQLFreeConnect()<br/>SQLConnect()<br/>SQLDriverConnect()<br/>SQLDisconnect()"]
    end
    
    subgraph "Statement Handle (_hstmt)"
        STMT["struct _hstmt<br/>• MdbSQL *sql<br/>• struct _hdbc *hdbc<br/>• char query[4096]<br/>• _sql_bind_info *bind_head<br/>• int rows_affected"]
        STMT_FUNCS["SQLAllocStmt()<br/>SQLFreeStmt()<br/>SQLPrepare()<br/>SQLExecute()<br/>SQLFetch()"]
    end
    
    subgraph "Column Binding"
        BIND["struct _sql_bind_info<br/>• int column_number<br/>• int column_bindtype<br/>• SQLLEN column_bindlen<br/>• char *varaddr"]
    end
    
    ENV --> DBC
    DBC --> STMT
    STMT --> BIND
    
    ENV_FUNCS -.-> ENV
    DBC_FUNCS -.-> DBC
    STMT_FUNCS -.-> STMT
```

Sources: [src/odbc/mdbodbc.h:42-80](), [src/odbc/odbc.c:416-492]()

### Handle Allocation and Cleanup

The driver implements both ODBC 2.x individual allocation functions and ODBC 3.x unified `SQLAllocHandle`/`SQLFreeHandle` functions:

- **Environment**: Manages global driver state and contains a collection of database connections [src/odbc/odbc.c:441-451]()
- **Connection**: Maintains database connection state, SQL connection object, and locale settings [src/odbc/odbc.c:416-439]()  
- **Statement**: Handles query execution, result sets, and column bindings [src/odbc/odbc.c:453-471]()

Sources: [src/odbc/odbc.c:473-492](), [src/odbc/odbc.c:966-984]()

## Connection Management

### Connection String Processing

The driver supports two primary connection methods:

1. **DSN-based connections**: Using `SQLConnect` with a predefined Data Source Name
2. **Connection string connections**: Using `SQLDriverConnect` with explicit parameters

```mermaid
graph LR
    subgraph "Connection Input"
        DSN["DSN Name<br/>SQLConnect"]
        CONNSTR["Connection String<br/>SQLDriverConnect"]
    end
    
    subgraph "Parameter Processing"
        EXTRACT["ExtractDSN()<br/>ExtractDBQ()"]
        PARAMS["ConnectParams<br/>SetConnectString()"]
    end
    
    subgraph "Database Opening"
        GETPARAM["GetConnectParam()<br/>'Database' parameter"]
        DOCONNECT["do_connect()<br/>mdb_sql_open()"]
    end
    
    subgraph "Configuration"
        DATEFMT["mdb_set_date_fmt()<br/>'%F %H:%M:%S'"]
        REPIDMFT["mdb_set_repid_fmt()<br/>MDB_NOBRACES_4_2_2_2_6"]
    end
    
    DSN --> EXTRACT
    CONNSTR --> EXTRACT
    EXTRACT --> PARAMS
    PARAMS --> GETPARAM
    GETPARAM --> DOCONNECT
    DOCONNECT --> DATEFMT
    DOCONNECT --> REPIDMFT
```

Sources: [src/odbc/odbc.c:140-174](), [src/odbc/odbc.c:550-578](), [src/odbc/odbc.c:99-117]()

### Locale and Character Encoding

Each connection maintains a locale object for proper character conversion between Unicode and the system encoding:

- **Windows**: Uses `_create_locale()` and `_mbstowcs_l()` functions [src/odbc/odbc.c:432]()
- **Unix/Linux**: Uses `newlocale()` and `mbstowcs_l()` for UTF-8 conversion [src/odbc/odbc.c:434]()

Sources: [src/odbc/odbc.c:119-138](), [src/odbc/odbcw.c:39-65]()

## Query Execution Flow

### SQL Statement Processing

The driver implements both prepared and direct execution models:

```mermaid
graph TD
    subgraph "SQL Input"
        SQLSTR["SQL String<br/>(ANSI or Unicode)"]
    end
    
    subgraph "Statement Preparation"
        PREP["SQLPrepare()<br/>Store query in stmt->query"]
        LITERALS["_odbc_fix_literals()<br/>Process literal values"]
    end
    
    subgraph "Execution Engine"
        RESET["mdb_sql_reset()<br/>Clear previous state"]
        RUN["mdb_sql_run_query()<br/>Parse and execute"]
        ERROR["mdb_sql_has_error()<br/>Check for errors"]
    end
    
    subgraph "Result Processing"
        COLUMNS["sql->num_columns<br/>Column count"]
        FETCH["mdb_fetch_row()<br/>Row retrieval"]
        BIND["Column binding<br/>Data conversion"]
    end
    
    SQLSTR --> PREP
    PREP --> LITERALS
    LITERALS --> RESET
    RESET --> RUN
    RUN --> ERROR
    ERROR --> COLUMNS
    COLUMNS --> FETCH
    FETCH --> BIND
```

Sources: [src/odbc/odbc.c:812-831](), [src/odbc/odbc.c:833-840](), [src/odbc/odbc.c:1018-1031]()

### Metadata Retrieval

The driver provides comprehensive metadata through ODBC catalog functions:

- **`SQLColumns`**: Returns detailed column information including data types, sizes, and nullability [src/odbc/odbc.c:1077-1182]()
- **`SQLDescribeCol`**: Provides column names, types, and attributes [src/odbc/odbc.c:580-646]()
- **`SQLColAttributes`**: Returns specific column properties [src/odbc/odbc.c:648-751]()

Sources: [src/odbc/odbc.c:580-751](), [src/odbc/odbc.c:1077-1182]()

## Data Retrieval and Type Conversion

### Column Binding and Data Access

The driver supports both bound columns (`SQLBindCol`) and unbound data retrieval (`SQLGetData`):

```mermaid
graph TD
    subgraph "Data Binding Options"
        BINDCOL["SQLBindCol()<br/>Pre-bind columns"]
        GETDATA["SQLGetData()<br/>On-demand retrieval"]
    end
    
    subgraph "MDB Data Types"
        MDBTYPE["MDB_BYTE, MDB_INT<br/>MDB_LONGINT, MDB_FLOAT<br/>MDB_DOUBLE, MDB_DATETIME<br/>MDB_TEXT, MDB_MEMO<br/>MDB_OLE, MDB_BOOL"]
    end
    
    subgraph "ODBC C Types"
        CTYPE["SQL_C_CHAR, SQL_C_WCHAR<br/>SQL_C_LONG, SQL_C_SHORT<br/>SQL_C_DOUBLE, SQL_C_FLOAT<br/>SQL_DATE_STRUCT<br/>SQL_TIMESTAMP_STRUCT"]
    end
    
    subgraph "Type Conversion"
        CONVERT["_odbc_get_client_type()<br/>Type mapping"]
        NUMERIC["mdb_numeric_to_string()<br/>Precision handling"]
        UNICODE["_mdb_odbc_ascii2unicode()<br/>Character conversion"]
    end
    
    BINDCOL --> MDBTYPE
    GETDATA --> MDBTYPE
    MDBTYPE --> CONVERT
    CONVERT --> CTYPE
    CONVERT --> NUMERIC
    CONVERT --> UNICODE
```

Sources: [src/odbc/odbc.c:494-541](), [src/odbc/odbc.c:1193-1578](), [src/odbc/odbc.c:33-34]()

### Specialized Data Handling

- **Boolean fields**: Converted to '0'/'1' characters or boolean values [src/odbc/odbc.c:1240-1258]()
- **Date/Time fields**: Mapped to ODBC DATE_STRUCT and TIMESTAMP_STRUCT [src/odbc/odbc.c:1445-1473]()
- **OLE/Binary data**: Supports chunked retrieval for large objects [src/odbc/odbc.c:1475-1515]()
- **Numeric fields**: Precision-aware string conversion [src/odbc/odbc.c:1525-1531]()

Sources: [src/odbc/odbc.c:1240-1578]()

## Unicode Support

The driver provides full Unicode support through separate wide-character functions implementing the ODBC Unicode API:

### Unicode Function Implementation

- **`SQLConnectW`**: Unicode version of connection establishment [src/odbc/odbcw.c:101-127]()
- **`SQLDriverConnectW`**: Unicode connection string processing [src/odbc/odbcw.c:74-99]()
- **`SQLExecDirectW`**: Unicode SQL execution [src/odbc/odbcw.c:202-219]()
- **`SQLDescribeColW`**: Unicode column description [src/odbc/odbcw.c:129-150]()

The Unicode functions convert wide characters to ASCII using locale-aware conversion functions before delegating to their ANSI counterparts.

Sources: [src/odbc/odbcw.c:39-65](), [src/odbc/odbcw.c:67-72]()

## Error Handling

The driver implements comprehensive error reporting following ODBC standards:

### Error State Management

Each handle type maintains error state information:
- **SQL State codes**: 5-character ODBC standard error codes
- **Error messages**: Descriptive error text with context
- **Native error codes**: MdbTools-specific error information

```mermaid
graph LR
    subgraph "Error Sources"
        CONN_ERR["Connection Errors<br/>Invalid DSN/Database"]
        SQL_ERR["SQL Parse Errors<br/>mdb_sql_has_error()"]
        DATA_ERR["Data Conversion Errors<br/>Type mismatches"]
    end
    
    subgraph "Error Storage"
        HDBC_ERR["hdbc->lastError<br/>hdbc->sqlState"]
        HSTMT_ERR["hstmt->lastError<br/>hstmt->sqlState"]
    end
    
    subgraph "Error Retrieval"
        SQLERROR["SQLError()<br/>SQLErrorW()"]
        CODES["Standard SQL States<br/>22002, 07009, HY090, etc."]
    end
    
    CONN_ERR --> HDBC_ERR
    SQL_ERR --> HSTMT_ERR
    DATA_ERR --> HSTMT_ERR
    
    HDBC_ERR --> SQLERROR
    HSTMT_ERR --> SQLERROR
    SQLERROR --> CODES
```

Sources: [src/odbc/odbc.c:83-97](), [src/odbc/odbc.c:769-810](), [src/odbc/odbcw.c:174-200]()

The driver uses standard ODBC SQL state codes for error classification and provides detailed error messages to help diagnose connection, parsing, and data conversion issues.

Sources: [src/odbc/odbc.c:83-97](), [src/odbc/odbc.c:769-810]()

---

# Page: Command-Line Utilities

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

# Page: Data Export Tools

# Data Export Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [src/util/mdb-count.c](src/util/mdb-count.c)
- [src/util/mdb-export.c](src/util/mdb-export.c)
- [src/util/mdb-json.c](src/util/mdb-json.c)
- [src/util/mdb-schema.c](src/util/mdb-schema.c)
- [src/util/mdb-sql.c](src/util/mdb-sql.c)
- [src/util/mdb-tables.c](src/util/mdb-tables.c)

</details>



This document covers the command-line utilities for exporting data from Microsoft Access databases: `mdb-export`, `mdb-json`, and `mdb-count`. These tools provide different output formats and capabilities for extracting table data from MDB files.

For SQL query capabilities and interactive database exploration, see [Development and Deprecated Tools](#4.3). For database schema extraction and metadata inspection, see [Schema and Metadata Tools](#4.2).

## Overview

MdbTools provides three primary data export utilities, each optimized for different use cases:

| Tool | Primary Purpose | Output Format | Use Case |
|------|----------------|---------------|----------|
| `mdb-export` | General data export | CSV, SQL INSERT | ETL pipelines, database migration |
| `mdb-json` | JSON export | JSON objects | Web applications, NoSQL databases |
| `mdb-count` | Row counting | Plain text number | Quick table size verification |

## Architecture Integration

```mermaid
graph TB
    subgraph "Data Export Tools"
        EXPORT[mdb-export<br/>CSV & SQL Export]
        JSON[mdb-json<br/>JSON Export]
        COUNT[mdb-count<br/>Row Counter]
    end
    
    subgraph "Core Libraries"
        LIBMDB[libmdb<br/>Core MDB Access]
        BACKENDS[Backend System<br/>SQL Dialects]
    end
    
    subgraph "Output Targets"
        CSV_FILES[CSV Files]
        SQL_INSERTS[SQL INSERT Statements]
        JSON_DOCS[JSON Documents]
        ROW_COUNTS[Row Counts]
        TARGET_DBS[Target Databases<br/>PostgreSQL, MySQL, SQLite]
    end
    
    MDB_FILE[(MDB Database<br/>MS Access File)]
    
    %% Core dependencies
    EXPORT --> LIBMDB
    JSON --> LIBMDB
    COUNT --> LIBMDB
    EXPORT --> BACKENDS
    
    %% Data flow
    MDB_FILE --> LIBMDB
    EXPORT --> CSV_FILES
    EXPORT --> SQL_INSERTS
    JSON --> JSON_DOCS
    COUNT --> ROW_COUNTS
    SQL_INSERTS --> TARGET_DBS
    
    %% Styling
    classDef exportTool fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef coreLib fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    classDef output fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class EXPORT,JSON,COUNT exportTool
    class LIBMDB,BACKENDS coreLib
    class CSV_FILES,SQL_INSERTS,JSON_DOCS,ROW_COUNTS,TARGET_DBS output
```

**Sources:** [src/util/mdb-export.c:1-417](), [src/util/mdb-json.c:1-236](), [src/util/mdb-count.c:1-94]()

## mdb-export - Primary Data Export Tool

The `mdb-export` utility is the most comprehensive data export tool, supporting both CSV and SQL INSERT output formats with extensive customization options.

### Core Functionality

```mermaid
graph LR
    subgraph "mdb-export Processing Pipeline"
        INPUT[MDB File + Table]
        PARSE[Option Parsing<br/>GOptionContext]
        OPEN[mdb_open]
        BIND[Column Binding<br/>mdb_bind_column]
        FETCH[Row Fetching<br/>mdb_fetch_row]
        FORMAT[Value Formatting<br/>format_value]
        OUTPUT[CSV or SQL Output]
    end
    
    subgraph "Backend Support"
        POSTGRES[PostgreSQL Backend]
        MYSQL[MySQL Backend] 
        SQLITE[SQLite Backend]
        ORACLE[Oracle Backend]
    end
    
    subgraph "Output Options"
        CSV[CSV Format]
        BULK_INSERT[Bulk INSERT]
        SINGLE_INSERT[Single INSERT]
    end
    
    INPUT --> PARSE
    PARSE --> OPEN
    OPEN --> BIND
    BIND --> FETCH
    FETCH --> FORMAT
    FORMAT --> OUTPUT
    
    FORMAT --> POSTGRES
    FORMAT --> MYSQL
    FORMAT --> SQLITE
    FORMAT --> ORACLE
    
    OUTPUT --> CSV
    OUTPUT --> BULK_INSERT
    OUTPUT --> SINGLE_INSERT
```

**Sources:** [src/util/mdb-export.c:29-356]()

### Key Command-Line Options

The tool supports extensive customization through command-line arguments:

| Option | Purpose | Default | Code Reference |
|--------|---------|---------|----------------|
| `-d, --delimiter` | Column delimiter | `,` | [src/util/mdb-export.c:65]() |
| `-q, --quote` | Quote character | `"` | [src/util/mdb-export.c:68]() |
| `-I, --insert` | SQL INSERT mode | CSV mode | [src/util/mdb-export.c:71]() |
| `-N, --namespace` | Identifier prefix | None | [src/util/mdb-export.c:72]() |
| `-b, --bin` | Binary data handling | `raw` | [src/util/mdb-export.c:77]() |
| `-S, --batch-size` | INSERT batch size | 1000 | [src/util/mdb-export.c:73]() |

### Binary Data Handling

The tool provides four modes for handling binary data through the `--bin` option:

```mermaid
graph TD
    BINARY_DATA[Binary Data Input]
    BIN_MODE{Binary Mode}
    
    BINARY_DATA --> BIN_MODE
    
    BIN_MODE -->|strip| STRIP[Remove binary data]
    BIN_MODE -->|raw| RAW[Output raw bytes]
    BIN_MODE -->|octal| OCTAL[Octal escape sequences]
    BIN_MODE -->|hex| HEX[Hexadecimal format]
    
    HEX --> SQLITE_FORMAT[SQLite: X'...' format]
    HEX --> MYSQL_FORMAT[MySQL: 0x... format]
    HEX --> POSTGRES_FORMAT[PostgreSQL: decode('...', 'hex')]
```

**Sources:** [src/util/mdb-export.c:143-158](), [src/util/mdb-export.c:358-389]()

### Backend-Specific Formatting

The `format_value()` function handles database-specific binary data formatting:

- **SQLite**: Uses `X'hexdata'` notation for binary blobs
- **MySQL**: Uses `0xhexdata` notation  
- **PostgreSQL**: Uses `decode('hexdata', 'hex')` function calls

**Sources:** [src/util/mdb-export.c:358-389]()

## mdb-json - JSON Export Tool

The `mdb-json` utility exports table data as JSON objects, with special handling for binary data and Unicode characters.

### JSON Output Format

```mermaid
graph LR
    subgraph "JSON Export Process"
        TABLE_DATA[Table Row Data]
        COL_ITER[Column Iteration]
        TYPE_CHECK{Column Type Check}
        JSON_FORMAT[JSON Formatting]
        OUTPUT[JSON Object Output]
    end
    
    subgraph "Data Type Handling"
        TEXT_TYPES[Text Types<br/>quoted strings]
        BINARY_TYPES[Binary Types<br/>Base64 + MongoDB format]
        NUMERIC_TYPES[Numeric Types<br/>unquoted values]
    end
    
    TABLE_DATA --> COL_ITER
    COL_ITER --> TYPE_CHECK
    TYPE_CHECK --> TEXT_TYPES
    TYPE_CHECK --> BINARY_TYPES
    TYPE_CHECK --> NUMERIC_TYPES
    TEXT_TYPES --> JSON_FORMAT
    BINARY_TYPES --> JSON_FORMAT
    NUMERIC_TYPES --> JSON_FORMAT
    JSON_FORMAT --> OUTPUT
```

**Sources:** [src/util/mdb-json.c:89-101](), [src/util/mdb-json.c:75-86]()

### Binary Data Encoding

Binary data is exported using MongoDB-style binary object notation:

```json
{
  "$binary": "base64encodeddata",
  "$type": "00"
}
```

The implementation uses the `print_binary_value()` function which:
1. Encodes binary data to Base64 using `base64encode()`
2. Wraps it in MongoDB binary object format
3. Uses type `"00"` for generic binary data

**Sources:** [src/util/mdb-json.c:75-86]()

### Unicode and Control Character Handling

The tool provides two modes for handling non-printable characters:

| Mode | Option | Behavior | Code Reference |
|------|--------|----------|----------------|
| Escape | Default | `\u00XX` Unicode escapes | [src/util/mdb-json.c:66]() |
| Replace | `-U, --no-unprintable` | Replace with spaces | [src/util/mdb-json.c:62]() |

**Sources:** [src/util/mdb-json.c:60-67]()

## mdb-count - Row Counter Tool

The `mdb-count` utility provides a simple way to get the number of records in a table without reading all the data.

### Implementation

```mermaid
graph LR
    INPUT[MDB File + Table Name]
    OPEN[mdb_open]
    CATALOG[mdb_read_catalog]
    SEARCH[Find Table Entry]
    READ_META[mdb_read_table]
    OUTPUT[table->num_rows]
    
    INPUT --> OPEN
    OPEN --> CATALOG
    CATALOG --> SEARCH
    SEARCH --> READ_META
    READ_META --> OUTPUT
```

The tool works by:
1. Opening the database and reading the catalog
2. Searching for the specified table name (case-insensitive)
3. Reading table metadata using `mdb_read_table()`
4. Outputting the `num_rows` field from the `MdbTableDef` structure

**Sources:** [src/util/mdb-count.c:67-93]()

## Common Data Processing Patterns

All three export tools share common patterns for accessing MDB data:

### Standard Data Access Pattern

```mermaid
graph TD
    MDB_OPEN[mdb_open]
    SET_OPTIONS[Set format options<br/>date_fmt, bind_size]
    READ_TABLE[mdb_read_table_by_name]
    READ_COLUMNS[mdb_read_columns]
    REWIND[mdb_rewind_table]
    BIND_COLS[mdb_bind_column<br/>for each column]
    FETCH_LOOP[mdb_fetch_row loop]
    PROCESS[Process bound values]
    CLEANUP[Memory cleanup]
    
    MDB_OPEN --> SET_OPTIONS
    SET_OPTIONS --> READ_TABLE
    READ_TABLE --> READ_COLUMNS
    READ_COLUMNS --> REWIND
    REWIND --> BIND_COLS
    BIND_COLS --> FETCH_LOOP
    FETCH_LOOP --> PROCESS
    PROCESS --> FETCH_LOOP
    FETCH_LOOP --> CLEANUP
```

**Sources:** [src/util/mdb-export.c:164-342](), [src/util/mdb-json.c:161-233]()

### Memory Management

All tools follow the same memory management pattern:
- Allocate bound value buffers using `g_malloc()`
- Set bind size to `EXPORT_BIND_SIZE` (200,000 bytes)
- Free bound values and table definitions on exit
- Handle OLE data specially with `mdb_ole_read_full()`

**Sources:** [src/util/mdb-export.c:22](), [src/util/mdb-json.c:24](), [src/util/mdb-export.c:199-209](), [src/util/mdb-json.c:185-196]()

---

# Page: Schema and Metadata Tools

# Schema and Metadata Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/mdb-count.txt](doc/mdb-count.txt)
- [doc/mdb-export.txt](doc/mdb-export.txt)
- [doc/mdb-import.txt](doc/mdb-import.txt)
- [doc/mdb-json.txt](doc/mdb-json.txt)
- [doc/mdb-prop.txt](doc/mdb-prop.txt)
- [doc/mdb-queries.txt](doc/mdb-queries.txt)
- [doc/mdb-schema.txt](doc/mdb-schema.txt)
- [doc/mdb-sql.txt](doc/mdb-sql.txt)
- [doc/mdb-tables.txt](doc/mdb-tables.txt)
- [doc/mdb-ver.txt](doc/mdb-ver.txt)
- [src/util/mdb-queries.c](src/util/mdb-queries.c)

</details>



This document covers the MdbTools command-line utilities designed for inspecting and extracting metadata from Microsoft Access database files. These tools provide essential functionality for understanding database structure, object relationships, and version information without requiring data export.

For data export functionality, see [Data Export Tools](#4.1). For SQL querying capabilities, see [libmdbsql - SQL Query Engine](#3.2).

## Tool Overview

MdbTools provides five core utilities for schema and metadata inspection:

| Tool | Primary Function | Output Format | Key Use Cases |
|------|------------------|---------------|---------------|
| `mdb-schema` | DDL generation | SQL CREATE statements | Database migration, schema replication |
| `mdb-tables` | Object listing | Delimited text | Scripting, object discovery |
| `mdb-ver` | Version detection | Version string | Compatibility checking |
| `mdb-prop` | Property extraction | Key-value pairs | Object metadata analysis |
| `mdb-queries` | Query inspection | SQL statements, query lists | Query migration, analysis |

## Architecture Overview

```mermaid
graph TB
    subgraph "Schema & Metadata Tools"
        SCHEMA[mdb-schema<br/>"DDL Generation"]
        TABLES[mdb-tables<br/>"Object Listing"]
        VER[mdb-ver<br/>"Version Detection"]
        PROP[mdb-prop<br/>"Property Extraction"]
        QUERIES[mdb-queries<br/>"Query Analysis"]
    end
    
    subgraph "Core Library Functions"
        MDB_OPEN["mdb_open()"]
        MDB_READ_CATALOG["mdb_read_catalog()"]
        MDB_READ_TABLE["mdb_read_table()"]
        MDB_READ_COLUMNS["mdb_read_columns()"]
        MDB_BIND_COLUMN["mdb_bind_column_by_name()"]
        MDB_FETCH_ROW["mdb_fetch_row()"]
    end
    
    subgraph "System Tables & Metadata"
        MSYSOBJECTS["MSysObjects<br/>Object Catalog"]
        MSYSQUERIES["MSysQueries<br/>Query Definitions"]
        MSYSRELS["MSysRelationships<br/>Foreign Keys"]
        TABLE_SCHEMA["Table Definitions<br/>Columns & Types"]
        VERSION_INFO["File Header<br/>JET/ACE Version"]
    end
    
    %% Tool Dependencies
    SCHEMA --> MDB_OPEN
    SCHEMA --> MDB_READ_CATALOG
    SCHEMA --> MDB_READ_TABLE
    SCHEMA --> MDB_READ_COLUMNS
    
    TABLES --> MDB_OPEN
    TABLES --> MDB_READ_CATALOG
    
    VER --> MDB_OPEN
    
    PROP --> MDB_OPEN
    PROP --> MDB_READ_CATALOG
    PROP --> MDB_BIND_COLUMN
    PROP --> MDB_FETCH_ROW
    
    QUERIES --> MDB_OPEN
    QUERIES --> MDB_READ_CATALOG
    QUERIES --> MDB_READ_TABLE
    QUERIES --> MDB_BIND_COLUMN
    QUERIES --> MDB_FETCH_ROW
    
    %% Metadata Access
    MDB_READ_CATALOG --> MSYSOBJECTS
    QUERIES --> MSYSQUERIES
    SCHEMA --> MSYSRELS
    SCHEMA --> TABLE_SCHEMA
    VER --> VERSION_INFO
    PROP --> MSYSOBJECTS
```

*Sources: [doc/mdb-schema.txt:1-65](), [doc/mdb-tables.txt:1-51](), [doc/mdb-ver.txt:1-49](), [doc/mdb-prop.txt:1-41](), [doc/mdb-queries.txt:1-46](), [src/util/mdb-queries.c:42-128]()*

## Metadata Access Patterns

The schema tools follow consistent patterns for accessing different types of metadata:

```mermaid
graph TD
    subgraph "Common Access Pattern"
        OPEN["mdb_open(database, MDB_NOFLAGS)"]
        READ_CAT["mdb_read_catalog(mdb, MDB_ANY)"]
        ITERATE["Iterate catalog entries"]
        FILTER["Filter by object_type"]
    end
    
    subgraph "Object Type Filtering"
        TABLE_TYPE["MDB_TABLE<br/>entry->object_type == 1"]
        QUERY_TYPE["MDB_QUERY<br/>entry->object_type == 5"]
        FORM_TYPE["MDB_FORM<br/>entry->object_type == -32768"]
        SYSTABLE_TYPE["System Tables<br/>name starts with 'MSys'"]
    end
    
    subgraph "Specialized Access"
        QUERY_DETAILS["MSysQueries Table Access<br/>mdb_bind_column_by_name()"]
        PROP_DETAILS["MSysObjects LvProp Column<br/>Property parsing"]
        SCHEMA_DETAILS["Column Definitions<br/>mdb_read_columns()"]
        VERSION_DETAILS["File Header Analysis<br/>Direct format detection"]
    end
    
    OPEN --> READ_CAT
    READ_CAT --> ITERATE
    ITERATE --> FILTER
    
    FILTER --> TABLE_TYPE
    FILTER --> QUERY_TYPE
    FILTER --> FORM_TYPE
    FILTER --> SYSTABLE_TYPE
    
    QUERY_TYPE --> QUERY_DETAILS
    TABLE_TYPE --> PROP_DETAILS
    TABLE_TYPE --> SCHEMA_DETAILS
    OPEN --> VERSION_DETAILS
```

*Sources: [src/util/mdb-queries.c:116-128](), [src/util/mdb-queries.c:136-145](), [src/util/mdb-queries.c:257-269]()*

## mdb-schema: DDL Generation

`mdb-schema` generates Data Definition Language (DDL) statements to recreate database schema in target SQL databases.

### Key Features

- **Multi-backend support**: Generates DDL for `access`, `sybase`, `oracle`, `postgres`, `mysql`, and `sqlite`
- **Relationship preservation**: Exports foreign key constraints with `--relations`
- **Index generation**: Creates appropriate indexes with `--indexes`
- **Constraint options**: Supports `NOT NULL`, `DEFAULT`, and `CHECK` constraints

### Usage Examples

```bash
# Generate PostgreSQL schema for all tables
mdb-schema database.mdb postgres

# Generate schema for specific table with namespace
mdb-schema --table Orders --namespace myapp database.mdb postgres

# Include all constraints and relationships
mdb-schema --default-values --relations --indexes database.mdb mysql
```

*Sources: [doc/mdb-schema.txt:1-65]()*

## mdb-tables: Object Discovery

`mdb-tables` provides comprehensive listing of database objects with flexible filtering and formatting options.

### Object Type Support

The tool supports filtering by multiple object types through the `-t` parameter:

| Type | Description | object_type Value |
|------|-------------|-------------------|
| `table` | User tables (default) | `MDB_TABLE` |
| `query` | Stored queries | `MDB_QUERY` |
| `form` | Access forms | `MDB_FORM` |
| `systable` | System tables | Tables starting with "MSys" |
| `report` | Access reports | `MDB_REPORT` |
| `macro` | Access macros | `MDB_MACRO` |

### Usage Examples

```bash
# List all user tables (default)
mdb-tables database.mdb

# List queries with type indicators
mdb-tables --type query --showtype database.mdb

# List all objects, one per line
mdb-tables --type all --single-column database.mdb

# Custom delimiter for scripting
mdb-tables --delimiter ";" --type table database.mdb
```

*Sources: [doc/mdb-tables.txt:1-51]()*

## mdb-ver: Version Detection

`mdb-ver` identifies the Microsoft Access version and format of MDB files.

### Supported Formats

| Version String | Access Version | Page Size | Unicode Support |
|----------------|----------------|-----------|-----------------|
| `JET3` | Access 97 | 2KB | No |
| `JET4` | Access 2000/XP/2003 | 4KB | Yes |
| `ACE12` | Access 2007 | 4KB | Yes |
| `ACE14` | Access 2010 | 4KB | Yes |
| `ACE15` | Access 2013 | 4KB | Yes |
| `ACE16` | Access 2016+ | 4KB | Yes |

### Usage Examples

```bash
# Check database version
mdb-ver database.mdb
# Output: JET4

# Show MdbTools version instead
mdb-ver --version
```

*Sources: [doc/mdb-ver.txt:1-49]()*

## mdb-prop: Property Extraction

`mdb-prop` extracts object properties stored in the MSysObjects system table.

### Property System

Properties are stored in binary format within the `LvProp` column (or custom column specified by `propcol` parameter). The tool parses this binary data to extract key-value property pairs.

### Usage Examples

```bash
# Extract properties for a table
mdb-prop database.mdb TableName

# Use custom property column
mdb-prop database.mdb QueryName OtherProp
```

*Sources: [doc/mdb-prop.txt:1-41]()*

## mdb-queries: Query Analysis

`mdb-queries` provides comprehensive query inspection capabilities, from simple listing to complete SQL reconstruction.

### Query Reconstruction Process

The tool reconstructs SQL queries by analyzing the MSysQueries system table:

```mermaid
graph TD
    subgraph "Query Analysis Flow"
        GET_ID["mdb_get_query_id()<br/>Find ObjectId in MSysObjects"]
        READ_QUERIES["Read MSysQueries table<br/>Filter by ObjectId"]
        PARSE_ATTRS["Parse Attribute values<br/>3=predicate, 5=table, 6=column, 8=where, 11=sorting"]
        BUILD_SQL["Reconstruct SQL<br/>SELECT predicate columns FROM tables WHERE conditions ORDER BY sorting"]
    end
    
    subgraph "MSysQueries Columns"
        ATTR["Attribute<br/>Query component type"]
        EXPR["Expression<br/>SQL fragment"]
        FLAG["Flag<br/>Modifier flags"]
        NAME1["Name1<br/>Table/column name"]
        NAME2["Name2<br/>Join relationships"]
        OBJECTID["ObjectId<br/>Query identifier"]
        ORDER_COL["Order<br/>Sort sequence"]
    end
    
    GET_ID --> READ_QUERIES
    READ_QUERIES --> PARSE_ATTRS
    PARSE_ATTRS --> BUILD_SQL
    
    PARSE_ATTRS --> ATTR
    PARSE_ATTRS --> EXPR
    PARSE_ATTRS --> FLAG
    PARSE_ATTRS --> NAME1
    PARSE_ATTRS --> NAME2
    PARSE_ATTRS --> OBJECTID
    PARSE_ATTRS --> ORDER_COL
```

### Query Attribute Types

The MSysQueries table uses attribute codes to categorize query components:

| Attribute | Component | Usage |
|-----------|-----------|-------|
| 3 | Predicate | `TOP`, `DISTINCT`, `DISTINCTROW` |
| 5 | Table name | FROM clause tables |
| 6 | Column name | SELECT clause columns |
| 7 | Join clause | Table relationships |
| 8 | Where clause | WHERE conditions |
| 11 | Sorting | ORDER BY clauses |

### Usage Examples

```bash
# List all queries
mdb-queries database.mdb

# List queries with newline separator
mdb-queries --newline database.mdb

# Extract SQL for specific query
mdb-queries database.mdb "Customer Reports"

# Custom delimiter for query listing
mdb-queries --delimiter "," database.mdb
```

*Sources: [src/util/mdb-queries.c:1-319](), [doc/mdb-queries.txt:1-46](), [src/util/mdb-queries.c:166-217]()*

## Integration Workflows

These tools work together to provide complete database analysis:

### Database Assessment Workflow

```bash
# 1. Check version compatibility
mdb-ver database.mdb

# 2. Discover all objects
mdb-tables --type all --showtype database.mdb

# 3. Generate complete schema
mdb-schema --relations --indexes database.mdb postgres

# 4. Extract all queries
mdb-queries --newline database.mdb | while read query; do
    echo "-- Query: $query"
    mdb-queries database.mdb "$query"
done
```

### Migration Preparation

```bash
# Generate schema with full constraints
mdb-schema --default-values --not-null --relations database.mdb postgres > schema.sql

# Extract query definitions for manual conversion
mdb-queries --newline database.mdb > query_list.txt
```

*Sources: [doc/mdb-schema.txt:49-65](), [doc/mdb-queries.txt:20-35](), [doc/mdb-tables.txt:22-37]()*

---

# Page: Development and Deprecated Tools

# Development and Deprecated Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/mdb-array.c](src/util/mdb-array.c)
- [src/util/mdb-header.c](src/util/mdb-header.c)
- [src/util/mdb-parsecsv.c](src/util/mdb-parsecsv.c)
- [src/util/prdata.c](src/util/prdata.c)
- [src/util/prole.c](src/util/prole.c)
- [src/util/sargtest.c](src/util/sargtest.c)

</details>



This section covers specialized command-line utilities in MdbTools that fall into two categories: deprecated code generation tools and development/testing utilities. The deprecated tools (`mdb-header`, `mdb-array`, `mdb-parsecsv`) were originally designed for generating C code structures from MDB databases but are no longer maintained. The development tools (`sargtest`, `prdata`, `prole`) provide low-level debugging and testing capabilities for MdbTools functionality.

For information about the main production command-line utilities, see [Data Export Tools](#4.1) and [Schema and Metadata Tools](#4.2).

## Deprecated Code Generation Tools

Three utilities in MdbTools are officially deprecated and scheduled for removal in future versions. All three display deprecation warnings when executed, directing users to GitHub issue #197.

### Overview of Deprecated Tools

```mermaid
graph TD
    subgraph "Deprecated Code Generation Workflow"
        MDB_FILE["MDB Database File"]
        CSV_FILE["CSV Data File"]
        
        subgraph "Code Generation Tools (DEPRECATED)"
            MDB_HEADER["mdb-header<br/>C Header Generator"]
            MDB_ARRAY["mdb-array<br/>C Array Generator"]
            MDB_PARSECSV["mdb-parsecsv<br/>CSV to C Converter"]
        end
        
        subgraph "Generated C Files"
            TYPES_H["types.h<br/>Type Definitions"]
            DUMP_TYPES_H["dumptypes.h<br/>Function Declarations"]
            DUMP_TYPES_C["dumptypes.c<br/>Dump Functions"]
            ARRAY_C["table_array.c<br/>Static Data Arrays"]
        end
        
        MDB_FILE --> MDB_HEADER
        MDB_FILE --> MDB_ARRAY
        CSV_FILE --> MDB_PARSECSV
        
        MDB_HEADER --> TYPES_H
        MDB_HEADER --> DUMP_TYPES_H
        MDB_HEADER --> DUMP_TYPES_C
        
        MDB_ARRAY --> ARRAY_C
        MDB_PARSECSV --> ARRAY_C
    end
    
    classDef deprecated fill:#ffebee,stroke:#c62828,stroke-dasharray: 5 5
    classDef generated fill:#e8f5e8,stroke:#4caf50
    
    class MDB_HEADER,MDB_ARRAY,MDB_PARSECSV deprecated
    class TYPES_H,DUMP_TYPES_H,DUMP_TYPES_C,ARRAY_C generated
```

**Sources:** [src/util/mdb-header.c:1-160](), [src/util/mdb-array.c:1-130](), [src/util/mdb-parsecsv.c:1-171]()

### mdb-header - C Header Generator

The `mdb-header` utility generates C header files and implementation stubs for all user tables in an MDB database. It creates three files with predefined structures for each table.

| Generated File | Purpose | Content |
|---------------|---------|---------|
| `types.h` | Type definitions | C struct definitions for each table |
| `dumptypes.h` | Function declarations | Prototypes for dump functions |
| `dumptypes.c` | Implementation stubs | Basic printf-based dump functions |

**Key Functions:**
- `copy_header()` - Adds auto-generation warning to files
- Main loop iterates through `mdb->catalog` entries
- Generates C-compatible lowercase field names from column names
- Supports limited data types: `MDB_INT`, `MDB_LONGINT`, `MDB_TEXT`, `MDB_MEMO`

**Usage:** `mdb-header <database.mdb>`

**Sources:** [src/util/mdb-header.c:25-158]()

### mdb-array - Static Array Generator

The `mdb-array` utility exports table data as static C arrays, similar to the output format used by `mdb-parsecsv`. It reads all rows from a specified table and generates C array initialization code.

**Key Features:**
- Generates array declarations with `const` qualifier
- Includes row count as comments for debugging
- Handles text quoting for string fields
- Creates `<table>_array_length` constant

**Generated Structure:**
```c
const TableName TableName_array[] = {
    {               /* 0 */
        "field1_value",
        123,
        "field2_value"
    },
    // ... more rows
};
const int TableName_array_length = <count>;
```

**Usage:** `mdb-array <database.mdb> <table_name>`

**Sources:** [src/util/mdb-array.c:24-128]()

### mdb-parsecsv - CSV to C Array Converter

The `mdb-parsecsv` utility converts CSV files to C array definitions. Unlike the other deprecated tools, it operates on CSV input rather than MDB files directly.

**CSV Parsing Features:**
- Handles quoted strings with escape sequences
- Processes comma separators with proper state machine
- Converts `\` to `\\` and LF to `\n` in strings
- Manages empty fields between consecutive commas

**Usage:** `mdb-parsecsv <filename>` (assumes `.txt` extension)

**Sources:** [src/util/mdb-parsecsv.c:41-170]()

## Development and Testing Tools

MdbTools includes several utilities designed for development, debugging, and testing the core library functionality. These tools provide low-level access to MDB data structures and are primarily used by developers working on MdbTools itself.

### Development Tools Architecture

```mermaid
graph TD
    subgraph "Development & Testing Tools"
        SARGTEST["sargtest<br/>Search Arguments Test"]
        PRDATA["prdata<br/>Raw Data Dump"]
        PROLE["prole<br/>OLE Object Dump"]
    end
    
    subgraph "Core Library Functions"
        MDB_ADD_SARG["mdb_add_sarg_by_name()"]
        MDB_DATA_DUMP["mdb_data_dump()"]
        MDB_BUFFER_DUMP["mdb_buffer_dump()"]
        MDB_BIND_COLUMN["mdb_bind_column_by_name()"]
    end
    
    subgraph "Test Data Sources"
        NORTHWIND["Northwind.mdb<br/>Orders table"]
        USER_MDB["User MDB files"]
        OLE_COLUMNS["OLE Object columns"]
    end
    
    SARGTEST --> MDB_ADD_SARG
    SARGTEST --> NORTHWIND
    
    PRDATA --> MDB_DATA_DUMP
    PRDATA --> USER_MDB
    
    PROLE --> MDB_BIND_COLUMN
    PROLE --> MDB_BUFFER_DUMP
    PROLE --> OLE_COLUMNS
    
    classDef devTool fill:#e3f2fd,stroke:#1976d2
    classDef coreFunc fill:#fff3e0,stroke:#f57c00
    classDef testData fill:#f3e5f5,stroke:#7b1fa2
    
    class SARGTEST,PRDATA,PROLE devTool
    class MDB_ADD_SARG,MDB_DATA_DUMP,MDB_BUFFER_DUMP,MDB_BIND_COLUMN coreFunc
    class NORTHWIND,USER_MDB,OLE_COLUMNS testData
```

**Sources:** [src/util/sargtest.c:1-97](), [src/util/prdata.c:1-45](), [src/util/prole.c:1-88]()

### sargtest - Search Arguments Testing

The `sargtest` utility demonstrates and tests the search argument (sargs) functionality in MdbTools. It uses hardcoded test data to validate filtering operations.

**Hardcoded Test Configuration:**
- Database: `Northwind.mdb`
- Table: `Orders`
- Search: `ShipName = "Reggiani Caseifici"`
- Output: Tab-delimited format

**Key Operations:**
1. Creates `MdbSarg` structure with `MDB_EQUAL` operator
2. Calls `mdb_add_sarg_by_name()` to apply filter
3. Iterates through filtered results with `mdb_fetch_row()`
4. Outputs matching rows in tabular format

**Sources:** [src/util/sargtest.c:27-96]()

### prdata - Raw Data Dump

The `prdata` utility provides direct access to the low-level data dumping functionality in libmdb. It calls `mdb_data_dump()` to display raw table data structures.

**Functionality:**
- Opens specified MDB file and table
- Reads column definitions via `mdb_read_columns()`
- Calls `mdb_data_dump()` for low-level data inspection
- Useful for debugging data parsing issues

**Usage:** `prdata <database.mdb> <table_name>`

**Sources:** [src/util/prdata.c:22-44]()

### prole - OLE Object Dumper

The `prole` utility extracts and displays OLE (Object Linking and Embedding) objects from MDB columns. It supports optional search filtering and outputs binary data in hexadecimal format.

**OLE Processing Features:**
- Binds to specific column using `mdb_bind_column_by_name()`
- Allocates 200KB buffer for OLE data
- Supports search arguments for filtering rows
- Uses `mdb_buffer_dump()` for hex output with offsets

**Search Argument Format:**
`prole <file.mdb> <table.column> "<search_column> = <value>"`

**Example Usage:**
```bash
prole database.mdb Photos.ImageData "ID = 123"
```

**Sources:** [src/util/prole.c:61-86]()

## Integration with Core Libraries

These development tools demonstrate key integration patterns with MdbTools core libraries:

| Tool Category | Core Library Usage | Key Functions |
|--------------|-------------------|---------------|
| Deprecated Tools | libmdb table/column access | `mdb_read_catalog()`, `mdb_read_columns()`, `mdb_fetch_row()` |
| Development Tools | libmdb low-level debugging | `mdb_data_dump()`, `mdb_buffer_dump()`, `mdb_add_sarg_by_name()` |

**Sources:** [src/util/mdb-header.c:75-149](), [src/util/sargtest.c:55-90](), [src/util/prole.c:68-84]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [include/Makefile.am](include/Makefile.am)
- [include/mdbtools.h.in](include/mdbtools.h.in)
- [m4/ax_tls.m4](m4/ax_tls.m4)
- [test_script.sh](test_script.sh)
- [test_sql.sh](test_sql.sh)

</details>



This page covers the MdbTools build system architecture, configuration options, dependency management, and cross-platform support. The build system uses GNU Autotools (autoconf/automake) with extensive feature detection and conditional compilation.

For information about specific configuration options and their effects, see [Configuration Options](#5.1). For testing infrastructure and continuous integration setup, see [Testing and CI/CD](#5.2).

## Build System Overview

MdbTools uses a traditional autotools-based build system with sophisticated feature detection. The build process generates multiple libraries and executables based on available dependencies and configuration options.

```mermaid
graph TD
    subgraph "Input Files"
        CONFIGURE_AC["configure.ac<br/>Main Configuration"]
        MAKEFILE_AM["Makefile.am<br/>Build Rules"]
        MDBTOOLS_H_IN["mdbtools.h.in<br/>Header Template"]
        M4_MACROS["m4/ Directory<br/>Custom Macros"]
    end
    
    subgraph "Build Process"
        AUTORECONF["autoreconf -i -f<br/>Generate Build Scripts"]
        CONFIGURE["./configure<br/>Feature Detection"]
        MAKE["make<br/>Compilation"]
    end
    
    subgraph "Generated Files"
        CONFIGURE_SCRIPT["configure<br/>Generated Script"]
        MAKEFILES["Makefile<br/>Generated Rules"]
        MDBTOOLS_H["mdbtools.h<br/>Configured Header"]
        PKGCONFIG["*.pc Files<br/>pkg-config Data"]
    end
    
    subgraph "Output Libraries"
        LIBMDB["libmdb.so<br/>Core Library"]
        LIBMDBSQL["libmdbsql.so<br/>SQL Engine"]
        LIBMDBODBC["libmdbodbc.so<br/>ODBC Driver"]
    end
    
    subgraph "Output Utilities"
        MDB_EXPORT["mdb-export"]
        MDB_SCHEMA["mdb-schema"] 
        MDB_TABLES["mdb-tables"]
        MDB_SQL["mdb-sql"]
        OTHER_UTILS["Other mdb-* tools"]
    end
    
    CONFIGURE_AC --> AUTORECONF
    MAKEFILE_AM --> AUTORECONF
    M4_MACROS --> AUTORECONF
    
    AUTORECONF --> CONFIGURE_SCRIPT
    CONFIGURE_SCRIPT --> CONFIGURE
    CONFIGURE --> MAKEFILES
    CONFIGURE --> MDBTOOLS_H
    CONFIGURE --> PKGCONFIG
    
    MDBTOOLS_H_IN --> MDBTOOLS_H
    MAKEFILES --> MAKE
    
    MAKE --> LIBMDB
    MAKE --> LIBMDBSQL
    MAKE --> LIBMDBODBC
    MAKE --> MDB_EXPORT
    MAKE --> MDB_SCHEMA
    MAKE --> MDB_TABLES
    MAKE --> MDB_SQL
    MAKE --> OTHER_UTILS
```

Sources: [configure.ac:1-333](), [Makefile.am:1-13](), [include/mdbtools.h.in:1-683]()

## Feature Detection and Dependencies

The build system performs extensive feature detection to enable or disable components based on available dependencies. The configuration logic handles multiple optional features with graceful fallbacks.

```mermaid
graph TD
    subgraph "Core Dependencies"
        CC["C Compiler<br/>gcc/clang"]
        TLS_SUPPORT["Thread-Local Storage<br/>Required"]
        LIBTOOL["libtool<br/>Library Building"]
    end
    
    subgraph "SQL Engine Dependencies"
        FLEX["flex<br/>Lexical Analyzer"]
        BISON["bison ≥3.0<br/>Parser Generator"]
        SQL_CONDITIONAL{"SQL Engine<br/>Enabled?"}
    end
    
    subgraph "ODBC Dependencies"
        UNIXODBC["unixODBC<br/>--with-unixodbc"]
        IODBC["iODBC<br/>--with-iodbc"]
        ODBC_CONDITIONAL{"ODBC Driver<br/>Enabled?"}
    end
    
    subgraph "Optional Dependencies"
        GLIB["GLib ≥2.68<br/>--enable-glib"]
        ICONV["iconv<br/>--enable-iconv"]
        READLINE["GNU Readline<br/>Interactive Input"]
        GAWK["GNU awk<br/>Man Page Generation"]
    end
    
    subgraph "Fallback Implementations"
        FAKEGLIB["mdbfakeglib<br/>GLib Replacement"]
        LOCALE_FUNCS["wcstombs_l<br/>Character Conversion"]
    end
    
    FLEX --> SQL_CONDITIONAL
    BISON --> SQL_CONDITIONAL
    SQL_CONDITIONAL -->|"No"| ODBC_CONDITIONAL
    SQL_CONDITIONAL -->|"Yes"| ODBC_CONDITIONAL
    
    UNIXODBC --> ODBC_CONDITIONAL
    IODBC --> ODBC_CONDITIONAL
    
    GLIB -->|"Not Found"| FAKEGLIB
    ICONV -->|"Disabled"| LOCALE_FUNCS
```

Sources: [configure.ac:55-83](), [configure.ac:147-209](), [configure.ac:222-237](), [configure.ac:92-107]()

## Major Configuration Options

The build system supports numerous configuration options that control feature availability and library dependencies:

| Option | Purpose | Default | Dependencies |
|--------|---------|---------|--------------|
| `--enable-sql` / `--disable-sql` | SQL query engine | Enabled if flex+bison available | flex, bison ≥3.0 |
| `--with-unixodbc=PATH` | Build ODBC driver with unixODBC | Disabled | unixODBC, SQL engine |
| `--with-iodbc=PATH` | Build ODBC driver with iODBC | Disabled | iODBC, SQL engine |
| `--enable-glib` / `--disable-glib` | Use GLib data structures | Enabled if available | GLib ≥2.68 |
| `--enable-iconv` / `--disable-iconv` | Character encoding conversion | Enabled | iconv library |
| `--enable-fuzz-testing` | Fuzzing test targets | Disabled | Clang ≥6 with -fsanitize=fuzzer |
| `--enable-man` / `--disable-man` | Generate man pages | Enabled | GNU awk |
| `--with-bash-completion-dir` | Bash completion scripts | Enabled | bash-completion package |
| `--enable-as-needed` / `--disable-as-needed` | Link-time optimization | Enabled | GNU ld |

Sources: [configure.ac:55-83](), [configure.ac:147-209](), [configure.ac:222-237](), [configure.ac:92-107](), [configure.ac:109-123](), [configure.ac:261-269](), [configure.ac:275-290](), [configure.ac:130-145]()

## Generated Libraries and Components

The build system produces different sets of libraries and executables based on configuration. The conditional compilation is handled through automake conditionals.

```mermaid
graph LR
    subgraph "Always Built"
        LIBMDB_CORE["libmdb.so<br/>Core MDB Access<br/>mdb_open, mdb_read_catalog"]
        UTILITIES_BASIC["Basic Utilities<br/>mdb-export, mdb-tables<br/>mdb-schema, mdb-ver"]
    end
    
    subgraph "SQL Conditional"
        SQL_CONDITION{"SQL=true"}
        LIBMDBSQL["libmdbsql.so<br/>SQL Engine<br/>Generated from lexer.l/parser.y"]
        MDB_SQL_TOOL["mdb-sql<br/>Interactive SQL Shell"]
        LEXER_C["lexer.c<br/>Generated by flex"]
        PARSER_C["parser.c/parser.h<br/>Generated by bison"]
    end
    
    subgraph "ODBC Conditional"
        ODBC_CONDITION{"HAVE_ODBC=true"}
        LIBMDBODBC["libmdbodbc.so<br/>ASCII ODBC Driver"]
        LIBMDBODBCW["libmdbodbcW.so<br/>Unicode ODBC Driver"]
        ODBC_UNITTEST["unittest<br/>ODBC Test Program"]
    end
    
    subgraph "GLib Conditional"
        GLIB_CONDITION{"FAKE_GLIB=false"}
        GLIB_LINK["Link with GLib"]
        FAKE_GLIB_INCLUDE["Include mdbfakeglib.h"]
    end
    
    SQL_CONDITION -->|"Yes"| LIBMDBSQL
    SQL_CONDITION -->|"Yes"| MDB_SQL_TOOL
    SQL_CONDITION -->|"Yes"| LEXER_C
    SQL_CONDITION -->|"Yes"| PARSER_C
    
    ODBC_CONDITION -->|"Yes"| LIBMDBODBC
    ODBC_CONDITION -->|"Yes"| LIBMDBODBCW
    ODBC_CONDITION -->|"Yes"| ODBC_UNITTEST
    
    GLIB_CONDITION -->|"No"| FAKE_GLIB_INCLUDE
    GLIB_CONDITION -->|"Yes"| GLIB_LINK
```

Sources: [configure.ac:77-83](), [configure.ac:195-209](), [configure.ac:237](), [.gitignore:32-58]()

## Header Generation and API Configuration

The build system generates a platform-specific `mdbtools.h` header at configure time, replacing the template variables with detected feature availability:

```mermaid
graph TD
    subgraph "Template Processing"
        TEMPLATE["mdbtools.h.in<br/>Template Header"]
        SUBSTITUTIONS["Configure Substitutions<br/>@HAVE_ICONV_H@<br/>@HAVE_XLOCALE_H@<br/>@GLIB_INCLUDE_HEADER@<br/>@LOCALE_T@"]
        GENERATED["mdbtools.h<br/>Generated Header"]
    end
    
    subgraph "Feature Macros"
        ICONV_MACRO["MDBTOOLS_H_HAVE_ICONV_H<br/>0 or 1"]
        XLOCALE_MACRO["MDBTOOLS_H_HAVE_XLOCALE_H<br/>0 or 1"] 
        GLIB_HEADER["Include glib.h or<br/>mdbfakeglib.h"]
        LOCALE_TYPE["mdb_locale_t typedef<br/>locale_t or _locale_t"]
    end
    
    subgraph "Conditional Includes"
        ICONV_INCLUDE["#if MDBTOOLS_H_HAVE_ICONV_H<br/>#include <iconv.h><br/>#endif"]
        XLOCALE_INCLUDE["#if MDBTOOLS_H_HAVE_XLOCALE_H<br/>#include <xlocale.h><br/>#endif"]
    end
    
    TEMPLATE --> SUBSTITUTIONS
    SUBSTITUTIONS --> GENERATED
    GENERATED --> ICONV_MACRO
    GENERATED --> XLOCALE_MACRO
    GENERATED --> GLIB_HEADER
    GENERATED --> LOCALE_TYPE
    GENERATED --> ICONV_INCLUDE
    GENERATED --> XLOCALE_INCLUDE
```

Sources: [include/mdbtools.h.in:21-23](), [include/mdbtools.h.in:34-42](), [include/mdbtools.h.in:78](), [configure.ac:240-252]()

## Cross-Platform Build Support

The build system handles platform-specific differences through feature detection and conditional compilation:

| Platform | Special Handling | File References |
|----------|------------------|-----------------|
| Windows/MinGW | `-no-undefined` linker flag, `_spawnv` definition | [configure.ac:89]() |
| macOS | Homebrew paths for bison, gettext m4 macros | [.github/workflows/build.yml:65-70]() |
| Linux | Standard unixODBC paths, GNU-specific features | [.github/workflows/build.yml:26]() |
| Big-endian | Runtime byte order detection in MDB format constants | [NEWS:67]() |

The CI/CD system tests multiple configurations across platforms:

```mermaid
graph TD
    subgraph "GitHub Actions Matrix"
        LINUX_MATRIX["Linux (Ubuntu)<br/>gcc, clang, gcc-11, gcc-12<br/>×2 iconv options<br/>×2 glib options"]
        MACOS_UNIXODBC["macOS + unixODBC<br/>clang, gcc<br/>×2 iconv/glib options"]
        MACOS_IODBC["macOS + iODBC<br/>clang, gcc<br/>×2 glib options"]
        WINDOWS_MSYS2["Windows (MSYS2)<br/>gcc<br/>×2 iconv/glib options"]
    end
    
    subgraph "Test Execution"
        CLI_TESTS["CLI Tools Test<br/>test_script.sh"]
        SQL_TESTS["SQL Engine Test<br/>test_sql.sh"]
        ODBC_TESTS["ODBC Driver Test<br/>unittest"]
        PKG_CONFIG_TESTS["pkg-config Tests<br/>libmdb, libmdbsql"]
    end
    
    LINUX_MATRIX --> CLI_TESTS
    LINUX_MATRIX --> SQL_TESTS  
    LINUX_MATRIX --> ODBC_TESTS
    LINUX_MATRIX --> PKG_CONFIG_TESTS
    
    MACOS_UNIXODBC --> CLI_TESTS
    MACOS_UNIXODBC --> SQL_TESTS
    MACOS_UNIXODBC --> ODBC_TESTS
    
    MACOS_IODBC --> ODBC_TESTS
    
    WINDOWS_MSYS2 --> CLI_TESTS
    WINDOWS_MSYS2 --> SQL_TESTS
```

Sources: [.github/workflows/build.yml:8-156](), [test_script.sh:1-132](), [test_sql.sh:1-6]()

## pkg-config Integration

The build system generates pkg-config files for library discovery and linking:

| File | Library | Generated When | Key Variables |
|------|---------|----------------|---------------|
| `libmdb.pc` | Core library | Always | Includes GLib flags if enabled |
| `libmdbsql.pc` | SQL engine | SQL feature enabled | Depends on libmdb |

The pkg-config files include appropriate `--cflags` and `--libs` information, with conditional GLib support flags automatically included when the library was built with GLib support.

Sources: [Makefile.am:8-12](), [NEWS:31-33](), [NEWS:142]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [include/Makefile.am](include/Makefile.am)
- [include/mdbtools.h.in](include/mdbtools.h.in)

</details>



This document covers the build-time configuration options available in MdbTools, controlled through the GNU Autoconf `./configure` script. These options determine which features are enabled, which dependencies are required, and how the libraries are built.

For information about runtime configuration and environment variables, see the Connection Management section [6.5](#6.5). For testing and CI/CD setup including fuzz testing configuration, see [5.2](#5.2).

## Core Feature Configuration

MdbTools provides several major optional components that can be enabled or disabled at build time. Each component has specific dependencies and affects which libraries and utilities are built.

### SQL Engine Configuration

The SQL engine (`libmdbsql`) is automatically enabled if the required dependencies are available. The build system performs automatic detection of lexer and parser tools:

```mermaid
flowchart TD
    Configure["./configure"] --> CheckFlex["Check for flex lexer"]
    CheckFlex -->|"flex found"| FlexOK["Set LFLAGS=-i -8"]
    CheckFlex -->|"no flex"| DisableSQL["sql=false"]
    
    FlexOK --> CheckBison["Check for bison ≥3.0"]
    CheckBison -->|"bison 3.0+ found"| BisonOK["Set YFLAGS warnings"]
    CheckBison -->|"older bison"| DisableSQL
    
    BisonOK --> EnableSQL["sql=true<br/>CFLAGS += -DSQL<br/>OPTDIRS += sql"]
    DisableSQL --> NoSQLLib["libmdbsql not built<br/>mdb-sql not installed"]
    EnableSQL --> SQLLib["libmdbsql.so built<br/>mdb-sql installed"]
```

**Sources:** [configure.ac:55-82]()

The SQL engine requires both `flex` and `bison` version 3.0 or later. When enabled, it adds the `SQL` preprocessor define and builds the `sql` subdirectory containing `libmdbsql`.

### ODBC Driver Configuration

ODBC drivers can be built against either iODBC or unixODBC, but require the SQL engine to be available:

| Option | Purpose | Library Detection |
|--------|---------|-------------------|
| `--with-iodbc=/path` | Build against iODBC | Uses `iodbc-config` for flags |
| `--with-unixodbc=/path` | Build against unixODBC | Manual path configuration |

```mermaid
flowchart TD
    WithIODBC["--with-iodbc"] --> IODBCConfig["iodbc-config --cflags/--libs"]
    WithUnixODBC["--with-unixodbc"] --> ManualPaths["Manual CFLAGS/LIBS"]
    
    IODBCConfig --> CheckIODBCInst["Check libiodbcinst"]
    ManualPaths --> CheckODBCInst["Check libodbcinst"]
    
    CheckIODBCInst --> SQLCheck["Verify SQL engine enabled"]
    CheckODBCInst --> SQLCheck
    
    SQLCheck -->|"sql=true"| BuildODBC["HAVE_ODBC=true<br/>OPTDIRS += odbc"]
    SQLCheck -->|"sql=false"| ErrorODBC["Configuration Error:<br/>ODBC requires SQL engine"]
    
    BuildODBC --> ODBCLibs["libmdbodbc.so<br/>libmdbodbcW.so"]
```

**Sources:** [configure.ac:147-209]()

The ODBC configuration performs several checks including `SQLGetPrivateProfileString` function availability and sets up appropriate compiler and linker flags.

## Dependency Configuration

### Character Encoding Support

MdbTools supports multiple character encoding systems with fallback mechanisms:

| Option | Default | Fallback Behavior |
|--------|---------|-------------------|
| `--enable-iconv` | yes | Uses `wcstombs_l`/`mbstowcs_l` if available |
| `--disable-iconv` | - | Forces locale-based conversion |

```mermaid
flowchart TD
    EnableIconv["--enable-iconv (default)"] --> CheckIconv["AM_ICONV macro"]
    DisableIconv["--disable-iconv"] --> SetHaveIconv0["HAVE_ICONV_H=0"]
    
    CheckIconv -->|"working iconv"| SetHaveIconv1["HAVE_ICONV_H=1"]
    CheckIconv -->|"no iconv"| SetHaveIconv0
    
    SetHaveIconv1 --> IconvHeaders["Include iconv.h in mdbtools.h"]
    SetHaveIconv0 --> LocaleHeaders["Use locale_t functions"]
    
    LocaleHeaders --> CheckLocale["Check wcstombs_l, mbstowcs_l"]
    CheckLocale --> LocaleFallback["Fallback to standard locale functions"]
```

**Sources:** [configure.ac:93-107](), [include/mdbtools.h.in:21-22,36-38]()

### GLib Dependency Management

GLib provides enhanced data structures but can be replaced with a compatibility layer:

```mermaid
flowchart TD
    EnableGLib["--enable-glib (default)"] --> CheckGLib["PKG_CHECK_MODULES glib-2.0 ≥ 2.68"]
    DisableGLib["--disable-glib"] --> FakeGLib["Use mdbfakeglib"]
    
    CheckGLib -->|"found"| UseGLib["HAVE_GLIB=true<br/>GLIB_INCLUDE_HEADER=glib.h"]
    CheckGLib -->|"not found"| FakeGLib
    
    UseGLib --> GLibFeatures["Full GHashTable, GPtrArray, GString"]
    FakeGLib --> FakeFeatures["FAKE_GLIB=true<br/>GLIB_INCLUDE_HEADER=mdbfakeglib.h<br/>Limited compatibility layer"]
```

**Sources:** [configure.ac:222-237](), [configure.ac:247-252]()

When GLib is unavailable or disabled, MdbTools includes `mdbfakeglib.h` which provides minimal implementations of required GLib data structures.

## Optional Development Features

### Fuzz Testing Support

Fuzz testing requires Clang 6+ with fuzzer support:

| Option | Requirements | Output |
|--------|-------------|---------|
| `--enable-fuzz-testing` | Clang with `-fsanitize=fuzzer` | Builds `fuzz/` directory |
| `LIB_FUZZING_ENGINE` | External fuzzing engine | Used instead of compiler builtin |

**Sources:** [configure.ac:109-127]()

### Documentation Generation

| Option | Dependencies | Output |
|--------|-------------|---------|
| `--enable-man` (default) | GNU awk (`gawk`) | Man pages from source |
| `--disable-man` | None | Skip man page generation |

**Sources:** [configure.ac:261-269]()

### Shell Integration

| Option | Behavior | Install Location |
|--------|----------|------------------|
| `--with-bash-completion-dir=PATH` | Custom directory | `PATH` |
| `--with-bash-completion-dir=yes` (default) | Auto-detect via pkg-config | `$(pkg-config --variable=completionsdir bash-completion)` |
| `--with-bash-completion-dir=no` | Disable | Not installed |

**Sources:** [configure.ac:275-290]()

## Configuration Workflow

The complete configuration process follows this dependency chain:

```mermaid
flowchart TD
    Start["./configure"] --> BasicChecks["Basic compiler checks<br/>AC_PROG_CC, AC_PROG_CXX"]
    BasicChecks --> TLSCheck["Thread-local storage check<br/>AX_TLS"]
    TLSCheck --> HeaderChecks["Header file detection<br/>fcntl.h, limits.h, unistd.h, xlocale.h"]
    
    HeaderChecks --> FlexBison["Flex/Bison detection<br/>for SQL engine"]
    FlexBison --> IconvConfig["Iconv configuration"]
    IconvConfig --> GLibConfig["GLib configuration"]
    
    GLibConfig --> ODBCConfig["ODBC library detection"]
    ODBCConfig --> OptionalFeatures["Optional features<br/>(fuzz, man, bash-completion)"]
    
    OptionalFeatures --> Substitutions["AC_SUBST variable setup"]
    Substitutions --> FileGeneration["Generate Makefiles and headers"]
    FileGeneration --> Summary["Configuration summary display"]
```

**Sources:** [configure.ac:1-333]()

## Platform-Specific Configuration

### Windows/MinGW Support

The build system detects MinGW and applies Windows-specific settings:

- Adds `-no-undefined` to `LDFLAGS` for proper DLL linking
- Defines `_spawnv=_spawnv` for process spawning compatibility
- Sets up proper `locale_t` typedef handling

**Sources:** [configure.ac:88-90]()

### Linker Optimization

The `--as-needed` linker flag is enabled by default to prevent overlinking:

| Option | Default | Effect |
|--------|---------|--------|
| `--enable-as-needed` | yes | Adds `-Wl,--as-needed` if supported |
| `--disable-as-needed` | - | Skips linker optimization |

**Sources:** [configure.ac:128-145]()

## Configuration Variables and Output

The configuration process generates several key files and sets up build variables:

| Generated File | Purpose | Key Variables |
|----------------|---------|---------------|
| `include/mdbtools.h` | Runtime header | `HAVE_ICONV_H`, `HAVE_XLOCALE_H`, `GLIB_INCLUDE_HEADER` |
| `include/mdbver.h` | Version information | `MDBTOOLS_VERSION_*` |
| `libmdb.pc` | pkg-config for core library | Compiler and linker flags |
| `libmdbsql.pc` | pkg-config for SQL engine | SQL-specific dependencies |

**Sources:** [configure.ac:255](), [configure.ac:292-305]()

The final configuration displays a color-coded summary showing the status of all major features: SQL engine, ODBC driver, GLib support, iconv support, man pages, and bash completion.

**Sources:** [configure.ac:312-333]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [doc/Makefile.am](doc/Makefile.am)
- [m4/ax_tls.m4](m4/ax_tls.m4)
- [src/odbc/unittest.c](src/odbc/unittest.c)
- [test_script.sh](test_script.sh)
- [test_sql.sh](test_sql.sh)

</details>



This document covers the testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline for MdbTools. It details the automated testing framework, cross-platform build validation, and test data management systems that ensure code quality and compatibility across multiple operating systems and build configurations.

For information about build configuration options and dependencies, see [Configuration Options](#5.1). For development environment setup, see [Development Environment Setup](#7.1).

## Overview

MdbTools employs a comprehensive CI/CD strategy that validates functionality across multiple platforms, compilers, and feature configurations. The testing infrastructure consists of automated GitHub Actions workflows, multiple test suites, and external test data management to ensure reliable operation with real-world Microsoft Access database files.

## CI/CD Pipeline Architecture

The CI/CD pipeline is defined in [.github/workflows/build.yml]() and implements a matrix-based testing strategy across three primary platforms with various configuration combinations.

### CI/CD Pipeline Structure

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        TRIGGER["Trigger Events<br/>• push<br/>• pull_request"]
        
        subgraph "Platform Matrix"
            LINUX["linux<br/>ubuntu-latest"]
            MACOS["macos<br/>macos-latest"]
            MACOS_IODBC["macos-iodbc<br/>macos-latest"]
            WINDOWS["windows<br/>windows-latest<br/>msys2"]
        end
        
        subgraph "Compiler Matrix"
            CLANG["clang"]
            GCC["gcc"]
            GCC11["gcc-11"]
            GCC12["gcc-12"]
        end
        
        subgraph "Feature Matrix"
            GLIB_EN["enable-glib"]
            GLIB_DIS["disable-glib"]
            ICONV_EN["enable-iconv"]
            ICONV_DIS["disable-iconv"]
        end
    end
    
    subgraph "External Dependencies"
        TEST_DATA["mdbtestdata Repository<br/>TEST_DATA_URL"]
        PACKAGES["Platform Packages<br/>• gettext<br/>• unixodbc<br/>• bison<br/>• automake"]
    end
    
    TRIGGER --> LINUX
    TRIGGER --> MACOS
    TRIGGER --> MACOS_IODBC
    TRIGGER --> WINDOWS
    
    LINUX --> CLANG
    LINUX --> GCC
    LINUX --> GCC11
    LINUX --> GCC12
    
    MACOS --> CLANG
    MACOS --> GCC
    
    MACOS_IODBC --> CLANG
    MACOS_IODBC --> GCC
    
    WINDOWS --> GCC
    
    CLANG --> GLIB_EN
    CLANG --> GLIB_DIS
    GCC --> GLIB_EN
    GCC --> GLIB_DIS
    
    GLIB_EN --> ICONV_EN
    GLIB_EN --> ICONV_DIS
    GLIB_DIS --> ICONV_EN
    GLIB_DIS --> ICONV_DIS
    
    LINUX --> TEST_DATA
    MACOS --> TEST_DATA
    MACOS_IODBC --> TEST_DATA
    WINDOWS --> TEST_DATA
    
    LINUX --> PACKAGES
    MACOS --> PACKAGES
    WINDOWS --> PACKAGES
```

**Sources:** [.github/workflows/build.yml:1-156]()

### Build Steps Workflow

```mermaid
graph TD
    START["Workflow Start"] --> SETUP["Environment Setup"]
    
    SETUP --> PACKAGES["Install Packages<br/>gettext, unixodbc, gcc variants"]
    PACKAGES --> CHECKOUT["Checkout Source<br/>actions/checkout@v2"]
    CHECKOUT --> TESTDATA["Fetch Test Data<br/>curl mdbtestdata archive"]
    
    TESTDATA --> AUTOCONF["Generate Build System<br/>autoreconf -i -f"]
    AUTOCONF --> CONFIGURE["Configure Build<br/>./configure with matrix options"]
    CONFIGURE --> MAKE["Build Project<br/>make"]
    
    MAKE --> CLI_TESTS["CLI Tests<br/>./test_script.sh --github"]
    CLI_TESTS --> SQL_TESTS["SQL Tests<br/>./test_sql.sh"]
    SQL_TESTS --> ODBC_TESTS["ODBC Tests<br/>./src/odbc/unittest"]
    ODBC_TESTS --> PKG_TESTS["pkg-config Tests<br/>libmdb & libmdbsql"]
    
    PKG_TESTS --> END["Workflow Complete"]
    
    subgraph "Configuration Matrix Applied"
        CONFIGURE
    end
    
    subgraph "Test Suite Execution"
        CLI_TESTS
        SQL_TESTS
        ODBC_TESTS
        PKG_TESTS
    end
```

**Sources:** [.github/workflows/build.yml:14-46](), [.github/workflows/build.yml:72-88]()

## Test Suites

MdbTools implements four distinct test suites that validate different aspects of the system functionality.

### Test Suite Architecture

```mermaid
graph LR
    subgraph "Test Execution Framework"
        TEST_SCRIPT["test_script.sh<br/>CLI Test Runner"]
        TEST_SQL["test_sql.sh<br/>SQL Test Runner"]
        ODBC_UNITTEST["src/odbc/unittest<br/>ODBC Test Binary"]
        PKG_CONFIG["pkg-config<br/>Library Validation"]
    end
    
    subgraph "Test Data Sources"
        NWIND["test/data/nwind.mdb<br/>Northwind Database"]
        ASAMPLE["test/data/ASampleDatabase.accdb<br/>Sample Access Database"]
        SQL_SCRIPTS["test/sql/nwind.sql<br/>SQL Test Scripts"]
    end
    
    subgraph "Utilities Under Test"
        MDB_JSON["mdb-json"]
        MDB_COUNT["mdb-count"]
        MDB_PROP["mdb-prop"]
        MDB_SCHEMA["mdb-schema"]
        MDB_TABLES["mdb-tables"]
        MDB_VER["mdb-ver"]
        MDB_QUERIES["mdb-queries"]
        MDB_SQL["mdb-sql"]
    end
    
    TEST_SCRIPT --> MDB_JSON
    TEST_SCRIPT --> MDB_COUNT
    TEST_SCRIPT --> MDB_PROP
    TEST_SCRIPT --> MDB_SCHEMA
    TEST_SCRIPT --> MDB_TABLES
    TEST_SCRIPT --> MDB_VER
    TEST_SCRIPT --> MDB_QUERIES
    
    TEST_SQL --> MDB_SQL
    TEST_SQL --> SQL_SCRIPTS
    
    ODBC_UNITTEST --> NWIND
    
    MDB_JSON --> NWIND
    MDB_JSON --> ASAMPLE
    MDB_COUNT --> NWIND
    MDB_COUNT --> ASAMPLE
    MDB_PROP --> NWIND
    MDB_PROP --> ASAMPLE
    MDB_SCHEMA --> NWIND
    MDB_SCHEMA --> ASAMPLE
    MDB_TABLES --> NWIND
    MDB_TABLES --> ASAMPLE
    MDB_VER --> NWIND
    MDB_VER --> ASAMPLE
    MDB_QUERIES --> ASAMPLE
```

**Sources:** [test_script.sh:38-131](), [test_sql.sh:1-6](), [src/odbc/unittest.c:23-24]()

### CLI Test Suite

The CLI test suite ([test_script.sh]()) validates command-line utilities with different output modes and comprehensive error handling.

| Test Mode | Description | Output Handling |
|-----------|-------------|-----------------|
| `verbose` | Full output display | Direct stdout/stderr |
| `quiet` | Minimal progress reporting | Output redirected to `/dev/null` |
| `github` | CI-compatible formatting | GitHub Actions grouping |

The test suite validates these utilities with both JET3 (nwind.mdb) and JET4 (ASampleDatabase.accdb) formats:

| Utility | Test Parameters | Validation Focus |
|---------|----------------|------------------|
| `mdb-json` | Database + table name | JSON export functionality |
| `mdb-count` | Database + table name | Row counting accuracy |
| `mdb-prop` | Database + table name | Property extraction |
| `mdb-schema` | Database, optional table/backend | DDL generation |
| `mdb-tables` | Database only | Table enumeration |
| `mdb-ver` | Database only | Version detection |
| `mdb-queries` | Database + query name | Saved query access |

**Sources:** [test_script.sh:83-125](), [test_script.sh:38-78]()

### SQL Test Suite

The SQL test suite ([test_sql.sh]()) validates the SQL query engine using predefined SQL scripts against the Northwind test database.

```bash
./src/util/mdb-sql -i test/sql/nwind.sql test/data/nwind.mdb
```

**Sources:** [test_sql.sh:5]()

### ODBC Test Suite

The ODBC test suite ([src/odbc/unittest.c]()) implements a comprehensive C program that validates ODBC driver functionality through the standard ODBC API.

#### ODBC Test Flow

```mermaid
graph TD
    START["ODBC Test Start"] --> ALLOC_ENV["SQLAllocEnv<br/>Allocate Environment"]
    ALLOC_ENV --> ALLOC_CONN["SQLAllocConnect<br/>Allocate Connection"]
    ALLOC_CONN --> SET_READONLY["SQLSetConnectOption<br/>SQL_ACCESS_MODE=READ_ONLY"]
    SET_READONLY --> SET_AUTOCOMMIT["SQLSetConnectOption<br/>SQL_AUTOCOMMIT=ON"]
    SET_AUTOCOMMIT --> CONNECT["SQLDriverConnect<br/>DBQ=nwind.mdb"]
    CONNECT --> ALLOC_STMT["SQLAllocStmt<br/>Allocate Statement"]
    ALLOC_STMT --> PREPARE["SQLPrepare<br/>SELECT * FROM Shippers"]
    PREPARE --> EXECUTE["SQLExecute<br/>Execute Query"]
    EXECUTE --> BIND_COLS["SQLBindCol<br/>Bind Result Columns"]
    BIND_COLS --> FETCH_LOOP["SQLFetch Loop<br/>Retrieve All Rows"]
    FETCH_LOOP --> VALIDATE["Validate Results<br/>Print Data & Length"]
    VALIDATE --> END["Test Complete"]
    
    subgraph "Error Handling"
        ERROR_CHECK["SQLError<br/>Error State Reporting"]
    end
    
    ALLOC_ENV -.-> ERROR_CHECK
    ALLOC_CONN -.-> ERROR_CHECK
    SET_READONLY -.-> ERROR_CHECK
    SET_AUTOCOMMIT -.-> ERROR_CHECK
    CONNECT -.-> ERROR_CHECK
    ALLOC_STMT -.-> ERROR_CHECK
    EXECUTE -.-> ERROR_CHECK
    FETCH_LOOP -.-> ERROR_CHECK
```

**Sources:** [src/odbc/unittest.c:61-203]()

## Cross-Platform Testing

The CI/CD pipeline validates MdbTools across three major platforms with platform-specific configurations and dependencies.

### Platform Configuration Matrix

| Platform | OS Version | Compilers | ODBC Implementation | Special Features |
|----------|------------|-----------|-------------------|------------------|
| Linux | ubuntu-latest | clang, gcc, gcc-11, gcc-12 | unixODBC | Standard POSIX |
| macOS | macos-latest | clang, gcc | unixODBC | Homebrew dependencies |
| macOS iODBC | macos-latest | clang, gcc | iODBC | Alternative ODBC stack |
| Windows | windows-latest | gcc (msys2) | None | MSYS2 environment |

**Sources:** [.github/workflows/build.yml:6-14](), [.github/workflows/build.yml:47-54](), [.github/workflows/build.yml:89-96](), [.github/workflows/build.yml:120-127]()

### Platform-Specific Build Steps

Each platform requires different package installation and configuration steps:

#### Linux Dependencies
```bash
sudo apt install gettext unixodbc gcc-11 gcc-12
./configure --disable-silent-rules --${{ matrix.glib }} --${{ matrix.iconv }} --with-unixodbc=/usr
```

#### macOS Dependencies  
```bash
brew install bison gawk automake libtool unixodbc
./configure --disable-silent-rules --${{ matrix.glib }} --${{ matrix.iconv }} --with-unixodbc=/opt/homebrew/opt/unixodbc
```

#### macOS iODBC Dependencies
```bash
brew install bison gawk automake libtool libiodbc
./configure --disable-silent-rules --${{ matrix.glib }} --with-iodbc=/opt/homebrew/opt/libiodbc
```

#### Windows Dependencies (MSYS2)
```bash
# MSYS2 packages: autotools base-devel gcc git glib2-devel
./configure --${{ matrix.glib }} --${{ matrix.iconv }}
```

**Sources:** [.github/workflows/build.yml:15-28](), [.github/workflows/build.yml:56-70](), [.github/workflows/build.yml:97-113](), [.github/workflows/build.yml:131-149]()

## Test Data Management

MdbTools uses external test data from the `mdbtestdata` repository to ensure tests run against real-world Microsoft Access database files.

### Test Data Architecture

```mermaid
graph TD
    subgraph "External Repository"
        MDBTESTDATA["mdbtools/mdbtestdata<br/>GitHub Repository"]
        ARCHIVE["master.tar.gz<br/>Compressed Archive"]
    end
    
    subgraph "Local Test Directory"
        TEST_DIR["test/<br/>Local Directory"]
        DATA_DIR["test/data/<br/>Database Files"]
        SQL_DIR["test/sql/<br/>SQL Scripts"]
    end
    
    subgraph "Test Database Files"
        NWIND_MDB["nwind.mdb<br/>JET3 Northwind"]
        ASAMPLE_ACCDB["ASampleDatabase.accdb<br/>JET4 Sample"]
    end
    
    subgraph "Test SQL Scripts"
        NWIND_SQL["nwind.sql<br/>SQL Test Cases"]
    end
    
    MDBTESTDATA --> ARCHIVE
    ARCHIVE --> TEST_DIR
    TEST_DIR --> DATA_DIR
    TEST_DIR --> SQL_DIR
    DATA_DIR --> NWIND_MDB
    DATA_DIR --> ASAMPLE_ACCDB
    SQL_DIR --> NWIND_SQL
```

**Sources:** [.github/workflows/build.yml:4](), [.github/workflows/build.yml:18-22]()

### Test Data Fetching Process

The CI/CD pipeline automatically fetches test data during each build:

```bash
rm -rf test
mkdir test
curl -sSLf "$TEST_DATA_URL" | tar xz --strip-components=1 -C test
```

The `TEST_DATA_URL` environment variable points to: `https://github.com/mdbtools/mdbtestdata/archive/refs/heads/master.tar.gz`

**Sources:** [.github/workflows/build.yml:4](), [.github/workflows/build.yml:19-22]()

## Test Execution Flow

The complete test execution follows a standardized sequence across all platforms, with some platform-specific variations.

### Complete Test Execution Pipeline

```mermaid
graph TD
    BUILD_COMPLETE["Build Complete<br/>make success"] --> CLI_START["CLI Tests Start<br/>./test_script.sh --github"]
    
    CLI_START --> JSON_TESTS["mdb-json Tests<br/>ASampleDatabase.accdb & nwind.mdb"]
    JSON_TESTS --> COUNT_TESTS["mdb-count Tests<br/>Row counting validation"]
    COUNT_TESTS --> PROP_TESTS["mdb-prop Tests<br/>Property extraction"]
    PROP_TESTS --> SCHEMA_TESTS["mdb-schema Tests<br/>DDL generation"]
    SCHEMA_TESTS --> TABLE_TESTS["mdb-tables Tests<br/>Table enumeration"]
    TABLE_TESTS --> VER_TESTS["mdb-ver Tests<br/>Version detection"]
    VER_TESTS --> QUERY_TESTS["mdb-queries Tests<br/>Saved query access"]
    
    QUERY_TESTS --> SQL_START["SQL Tests Start<br/>./test_sql.sh"]
    SQL_START --> SQL_INTERACTIVE["mdb-sql Interactive<br/>nwind.sql execution"]
    
    SQL_INTERACTIVE --> ODBC_START["ODBC Tests Start<br/>./src/odbc/unittest"]
    ODBC_START --> ODBC_CONNECT["ODBC Connection<br/>nwind.mdb via DSN"]
    ODBC_CONNECT --> ODBC_QUERY["ODBC Query<br/>Shippers table"]
    ODBC_QUERY --> ODBC_FETCH["ODBC Fetch<br/>Result validation"]
    
    ODBC_FETCH --> PKG_START["pkg-config Tests<br/>Library validation"]
    PKG_START --> PKG_LIBMDB["libmdb.pc<br/>Core library validation"]
    PKG_LIBMDB --> PKG_LIBMDBSQL["libmdbsql.pc<br/>SQL library validation"]
    
    PKG_LIBMDBSQL --> TESTS_COMPLETE["All Tests Complete"]
    
    subgraph "Test Output Modes"
        GITHUB_OUTPUT["GitHub Actions<br/>Grouped output"]
        VERBOSE_OUTPUT["Verbose Mode<br/>Full command output"]
        QUIET_OUTPUT["Quiet Mode<br/>Progress only"]
    end
    
    CLI_START --> GITHUB_OUTPUT
```

**Sources:** [.github/workflows/build.yml:31-46](), [test_script.sh:57-77]()

### Test Result Validation

Each test suite employs different validation strategies:

| Test Suite | Exit Code Handling | Output Validation | Error Reporting |
|------------|-------------------|-------------------|-----------------|
| CLI Tests | `set -o errexit` in script | Command success/failure | `testCommand` function |
| SQL Tests | `bash -e -x` flags | Script execution success | Shell error handling |
| ODBC Tests | C return codes | `SQLError` API calls | Custom error functions |
| pkg-config | `pkg-config --exists` | Library detection | Shell exit codes |

**Sources:** [test_script.sh:6-7](), [test_sql.sh:1](), [src/odbc/unittest.c:41-54](), [.github/workflows/build.yml:39-46]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/backend.c](src/libmdb/backend.c)
- [src/libmdb/props.c](src/libmdb/props.c)
- [src/util/mdb-import.c](src/util/mdb-import.c)
- [src/util/mdb-prop.c](src/util/mdb-prop.c)
- [src/util/prindex.c](src/util/prindex.c)
- [src/util/updrow.c](src/util/updrow.c)

</details>



This section covers specialized subsystems and advanced functionality within MdbTools that extend beyond basic database access. These topics include database backend abstraction, character encoding handling, advanced data type processing, property extraction, and connection management.

For basic library usage and command-line tools, see [Core Libraries](#3) and [Command-Line Utilities](#4). For build configuration, see [Build System and Configuration](#5).

## Overview

MdbTools provides several advanced subsystems that handle complex aspects of Microsoft Access database processing:

- **Database Backend System** ([6.1](#6.1)) - Abstraction layer for generating SQL schemas and data compatible with different target databases
- **Character Encoding and Internationalization** ([6.2](#6.2)) - Text handling, character set conversion, and Unicode support across JET versions  
- **Data Type Conversion** ([6.3](#6.3)) - Processing of specialized MDB data types like money, numeric, OLE, and date fields
- **Property System** ([6.4](#6.4)) - Extraction and parsing of MDB object metadata from KKD/MR2 format structures
- **Connection Management** ([6.5](#6.5)) - ODBC connection parameters, DSN handling, and advanced library configuration

## Backend Architecture

The backend system provides database-agnostic schema generation and data export through the `MdbBackend` abstraction layer:

```mermaid
graph TD
    subgraph "Backend Registration"
        mdb_init_backends["mdb_init_backends()"]
        mdb_register_backend["mdb_register_backend()"]
        backends_hash["mdb->backends (GHashTable)"]
    end
    
    subgraph "Backend Types"
        MdbBackend["MdbBackend struct"]
        MdbBackendType["MdbBackendType arrays"]
        access_types["mdb_access_types[]"]
        oracle_types["mdb_oracle_types[]"] 
        postgres_types["mdb_postgres_types[]"]
        mysql_types["mdb_mysql_types[]"]
        sqlite_types["mdb_sqlite_types[]"]
        sybase_types["mdb_sybase_types[]"]
    end
    
    subgraph "Schema Generation"
        mdb_print_schema["mdb_print_schema()"]
        generate_table_schema["generate_table_schema()"]
        mdb_get_colbacktype_string["mdb_get_colbacktype_string()"]
        mdb_print_indexes["mdb_print_indexes()"]
        mdb_get_relationships["mdb_get_relationships()"]
    end
    
    subgraph "Quote Functions"
        quote_schema_name_dquote["quote_schema_name_dquote()"]
        quote_schema_name_bracket_merge["quote_schema_name_bracket_merge()"]
        quote_schema_name_rquotes_merge["quote_schema_name_rquotes_merge()"]
        quote_with_squotes["quote_with_squotes()"]
    end
    
    mdb_init_backends --> mdb_register_backend
    mdb_register_backend --> backends_hash
    MdbBackend --> MdbBackendType
    MdbBackendType --> access_types
    MdbBackendType --> oracle_types
    MdbBackendType --> postgres_types
    MdbBackendType --> mysql_types
    MdbBackendType --> sqlite_types
    MdbBackendType --> sybase_types
    
    mdb_print_schema --> generate_table_schema
    generate_table_schema --> mdb_get_colbacktype_string
    generate_table_schema --> mdb_print_indexes
    mdb_print_schema --> mdb_get_relationships
    
    MdbBackend --> quote_schema_name_dquote
    MdbBackend --> quote_schema_name_bracket_merge
    MdbBackend --> quote_schema_name_rquotes_merge
    MdbBackend --> quote_with_squotes
```

Sources: [src/libmdb/backend.c:27-146](), [src/libmdb/backend.c:324-417](), [src/libmdb/backend.c:456-483]()

## Property System Architecture

The property system extracts metadata from Access database objects stored in KKD/MR2 binary format:

```mermaid
graph TD
    subgraph "Property Extraction"
        MSysObjects["MSysObjects table"]
        LvProp["LvProp column (OLE)"]
        mdb_ole_read_full["mdb_ole_read_full()"]
        kkd_buffer["KKD/MR2 binary buffer"]
    end
    
    subgraph "KKD Parser"
        mdb_kkd_to_props["mdb_kkd_to_props()"]
        mdb_read_props_list["mdb_read_props_list()"]
        mdb_read_props["mdb_read_props()"]
        record_type_80["Record type 0x80 (names)"]
        record_type_00["Record type 0x00/0x01/0x02 (props)"]
    end
    
    subgraph "Data Structures"
        MdbProperties["MdbProperties struct"]
        props_hash["props->hash (GHashTable)"]
        GPtrArray_names["GPtrArray *names"]
        GPtrArray_result["GPtrArray *result"]
    end
    
    subgraph "Property Access"
        mdb_col_get_prop["mdb_col_get_prop()"]
        mdb_table_get_prop["mdb_table_get_prop()"]
        mdb_dump_props["mdb_dump_props()"]
    end
    
    MSysObjects --> LvProp
    LvProp --> mdb_ole_read_full
    mdb_ole_read_full --> kkd_buffer
    kkd_buffer --> mdb_kkd_to_props
    
    mdb_kkd_to_props --> record_type_80
    mdb_kkd_to_props --> record_type_00
    record_type_80 --> mdb_read_props_list
    record_type_00 --> mdb_read_props
    
    mdb_read_props_list --> GPtrArray_names
    mdb_read_props --> MdbProperties
    MdbProperties --> props_hash
    mdb_read_props --> GPtrArray_result
    
    MdbProperties --> mdb_col_get_prop
    MdbProperties --> mdb_table_get_prop
    MdbProperties --> mdb_dump_props
```

Sources: [src/libmdb/props.c:178-230](), [src/libmdb/props.c:21-52](), [src/libmdb/props.c:92-157](), [src/util/mdb-prop.c:106-137]()

## Data Type Mapping System

The backend system maps MDB data types to target database types through `MdbBackendType` structures:

| MDB Type | Access | PostgreSQL | MySQL | Oracle | SQLite |
|----------|---------|------------|--------|---------|---------|
| `MDB_BOOL` | Boolean | BOOLEAN | boolean | NUMBER(1) | INTEGER |
| `MDB_BYTE` | Byte | SMALLINT | tinyint | NUMBER(3) | INTEGER |
| `MDB_INT` | Integer | INTEGER | smallint | NUMBER(5) | INTEGER |
| `MDB_LONGINT` | Long Integer | INTEGER | int | NUMBER(11) | INTEGER |
| `MDB_MONEY` | Currency | NUMERIC(15,2) | float | NUMBER(15,2) | REAL |
| `MDB_FLOAT` | Single | REAL | float | FLOAT | REAL |
| `MDB_DOUBLE` | Double | DOUBLE PRECISION | double | FLOAT | REAL |
| `MDB_DATETIME` | DateTime | TIMESTAMP WITHOUT TIME ZONE | datetime | TIMESTAMP | DateTime |
| `MDB_BINARY` | Binary | BYTEA | blob | BINARY | BLOB |
| `MDB_TEXT` | Text | VARCHAR | varchar | VARCHAR2 | varchar |
| `MDB_OLE` | OLE | BYTEA | blob | BLOB | BLOB |
| `MDB_MEMO` | Memo/Hyperlink | TEXT | text | CLOB | TEXT |
| `MDB_REPID` | Replication ID | UUID | char(38) | NUMBER | INTEGER |
| `MDB_NUMERIC` | Numeric | NUMERIC | numeric | NUMBER | INTEGER |

Sources: [src/libmdb/backend.c:27-146]()

## Advanced Data Processing Pipeline

Complex data operations flow through multiple processing layers:

```mermaid
graph LR
    subgraph "Input Processing"
        MDB_File["MDB file data"]
        mdb_crack_row["mdb_crack_row()"]
        MdbField_array["MdbField array"]
    end
    
    subgraph "Type Conversion"
        convert_field["convert_field()"]
        mdb_col_to_string["mdb_col_to_string()"]
        mdb_unicode2ascii["mdb_unicode2ascii()"]
        data_validation["Data validation"]
    end
    
    subgraph "Output Generation"
        mdb_insert_row["mdb_insert_row()"]
        mdb_update_row["mdb_update_row()"]
        mdb_pack_row["mdb_pack_row()"]
        schema_export["Schema export"]
    end
    
    subgraph "Index Management"
        mdb_read_indices["mdb_read_indices()"]
        mdb_index_find_next["mdb_index_find_next()"]
        MdbIndexChain["MdbIndexChain"]
        index_traversal["Index traversal"]
    end
    
    MDB_File --> mdb_crack_row
    mdb_crack_row --> MdbField_array
    MdbField_array --> convert_field
    convert_field --> mdb_col_to_string
    mdb_col_to_string --> mdb_unicode2ascii
    mdb_unicode2ascii --> data_validation
    
    data_validation --> mdb_insert_row
    data_validation --> mdb_update_row
    mdb_insert_row --> mdb_pack_row
    mdb_update_row --> mdb_pack_row
    data_validation --> schema_export
    
    mdb_read_indices --> MdbIndexChain
    MdbIndexChain --> mdb_index_find_next
    mdb_index_find_next --> index_traversal
```

Sources: [src/util/mdb-import.c:34-105](), [src/util/prindex.c:75-114](), [src/util/updrow.c:69-103]()

## Key Implementation Details

### Backend Type Flags

Backend types use capability flags to control schema generation features:

- `MDB_SHEXP_DROPTABLE` - Generate DROP TABLE statements
- `MDB_SHEXP_CST_NOTNULL` - Generate NOT NULL constraints  
- `MDB_SHEXP_CST_NOTEMPTY` - Generate empty string checks
- `MDB_SHEXP_COMMENTS` - Include column/table comments
- `MDB_SHEXP_INDEXES` - Generate index definitions
- `MDB_SHEXP_RELATIONS` - Generate foreign key constraints
- `MDB_SHEXP_DEFVALUES` - Include default values
- `MDB_SHEXP_BULK_INSERT` - Support bulk insert optimizations

### Property Data Types

Properties are stored with type indicators in the KKD format:
- `dtype` field indicates the property data type
- Binary data gets special handling for GUID fields
- Boolean values are converted to "yes"/"no" strings
- Binary/OLE data shows length information only

### Quote Function Selection

Each backend uses specific identifier quoting:
- **Access/MySQL**: Bracket merging `[schema_table]` or backticks
- **PostgreSQL/Oracle**: Double quotes with schema support `"schema"."table"`
- **Sybase**: Double quotes for identifiers
- **SQLite**: Backticks with schema merging

Sources: [src/libmdb/backend.c:419-454](), [src/libmdb/backend.c:214-266](), [src/libmdb/props.c:137-151]()

---

# Page: Database Backend System

# Database Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/backend.c](src/libmdb/backend.c)

</details>



## Purpose and Scope

The Database Backend System in MdbTools provides abstraction for generating SQL DDL (Data Definition Language) and data export compatible with different target database systems. This system enables MdbTools to translate Microsoft Access database schemas and data into SQL statements tailored for specific database backends including Oracle, PostgreSQL, MySQL, SQLite, Sybase/MSSQL, and Access itself.

The backend system handles data type mapping, SQL dialect differences, naming conventions, quoting strategies, and feature capabilities across different database systems. For information about the core MDB file access layer, see [libmdb - Core MDB Access](#3.1). For details about data type conversion specifics, see [Data Type Conversion](#6.3).

## System Architecture

### Backend Abstraction Model

```mermaid
graph TB
    subgraph "MdbTools Core"
        MdbHandle["MdbHandle"]
        MdbTableDef["MdbTableDef"]
        MdbColumn["MdbColumn"]
    end
    
    subgraph "Backend System"
        MdbBackend["MdbBackend<br/>• capabilities<br/>• types_table<br/>• SQL templates<br/>• quoting functions"]
        
        BackendRegistry["Backend Registry<br/>mdb->backends<br/>GHashTable"]
        
        TypeMapping["Type Mapping<br/>MdbBackendType arrays"]
    end
    
    subgraph "Registered Backends"
        AccessBackend["access<br/>mdb_access_types"]
        OracleBackend["oracle<br/>mdb_oracle_types"]
        PostgresBackend["postgres<br/>mdb_postgres_types"]
        MySQLBackend["mysql<br/>mdb_mysql_types"]
        SybaseBackend["sybase<br/>mdb_sybase_types"]
        SQLiteBackend["sqlite<br/>mdb_sqlite_types"]
    end
    
    subgraph "Output Generation"
        SchemaGen["Schema Generation<br/>mdb_print_schema"]
        TypeConversion["Type Conversion<br/>mdb_get_colbacktype"]
        QuotingSystem["Quoting System<br/>quote_schema_name functions"]
    end
    
    MdbHandle --> BackendRegistry
    BackendRegistry --> MdbBackend
    MdbBackend --> TypeMapping
    
    AccessBackend --> TypeMapping
    OracleBackend --> TypeMapping
    PostgresBackend --> TypeMapping
    MySQLBackend --> TypeMapping
    SybaseBackend --> TypeMapping
    SQLiteBackend --> TypeMapping
    
    MdbBackend --> SchemaGen
    MdbColumn --> TypeConversion
    TypeConversion --> MdbBackend
    SchemaGen --> QuotingSystem
```

Sources: [src/libmdb/backend.c:324-417](), [src/libmdb/backend.c:419-454](), [src/libmdb/backend.c:511-536]()

### Data Type Mapping Architecture

```mermaid
graph LR
    subgraph "MDB Data Types"
        MDB_BOOL["MDB_BOOL"]
        MDB_BYTE["MDB_BYTE"]
        MDB_INT["MDB_INT"]
        MDB_LONGINT["MDB_LONGINT"]
        MDB_MONEY["MDB_MONEY"]
        MDB_FLOAT["MDB_FLOAT"]
        MDB_DOUBLE["MDB_DOUBLE"]
        MDB_DATETIME["MDB_DATETIME"]
        MDB_BINARY["MDB_BINARY"]
        MDB_TEXT["MDB_TEXT"]
        MDB_OLE["MDB_OLE"]
        MDB_MEMO["MDB_MEMO"]
        MDB_REPID["MDB_REPID"]
        MDB_NUMERIC["MDB_NUMERIC"]
    end
    
    subgraph "Backend Type Arrays"
        AccessTypes["mdb_access_types[]<br/>Boolean, Byte, Integer..."]
        OracleTypes["mdb_oracle_types[]<br/>NUMBER(1), NUMBER(3)..."]
        PostgresTypes["mdb_postgres_types[]<br/>BOOLEAN, SMALLINT..."]
        MySQLTypes["mdb_mysql_types[]<br/>boolean, tinyint..."]
        SQLiteTypes["mdb_sqlite_types[]<br/>INTEGER, REAL..."]
    end
    
    subgraph "MdbBackendType"
        TypeName["name: string"]
        Precision["needs_precision: bool"]
        CharLength["needs_char_length: bool"]
        ByteLength["needs_byte_length: bool"]
        Scale["needs_scale: bool"]
    end
    
    MDB_BOOL --> AccessTypes
    MDB_BOOL --> OracleTypes
    MDB_BOOL --> PostgresTypes
    MDB_BOOL --> MySQLTypes
    MDB_BOOL --> SQLiteTypes
    
    AccessTypes --> TypeName
    OracleTypes --> TypeName
    PostgresTypes --> TypeName
    MySQLTypes --> TypeName
    SQLiteTypes --> TypeName
    
    TypeName --> Precision
    TypeName --> CharLength
    TypeName --> ByteLength
    TypeName --> Scale
```

Sources: [src/libmdb/backend.c:27-42](), [src/libmdb/backend.c:45-60](), [src/libmdb/backend.c:84-100](), [src/libmdb/backend.c:107-122](), [src/libmdb/backend.c:131-146]()

## Backend Registration and Management

### Backend Initialization

The backend system initializes through `mdb_init_backends()` which creates a hash table registry and registers all built-in backends:

| Backend | Capabilities | Type Array | Special Features |
|---------|--------------|------------|------------------|
| `access` | DROP_TABLE, NOT_NULL, DEFAULT_VALUES | `mdb_access_types` | Square bracket quoting |
| `oracle` | DROP_TABLE, NOT_NULL, COMMENTS, INDEXES, RELATIONS | `mdb_oracle_types` | Schema support, TIMESTAMP vs DATE |
| `postgres` | All features including BULK_INSERT | `mdb_postgres_types` | Case normalization, SERIAL type |
| `mysql` | Most features except COMMENTS | `mdb_mysql_types` | Backtick quoting, auto_increment |
| `sybase` | DROP_TABLE, NOT_NULL, NOT_EMPTY, COMMENTS | `mdb_sybase_types` | nvarchar for Unicode |
| `sqlite` | Basic features, BULK_INSERT | `mdb_sqlite_types` | Simplified type system |

Sources: [src/libmdb/backend.c:324-417]()

### Backend Selection

The `mdb_set_default_backend()` function activates a specific backend:

```c
int mdb_set_default_backend(MdbHandle *mdb, const char *backend_name)
```

This function:
- Looks up the backend in the registry hash table
- Sets `mdb->default_backend` pointer
- Configures date formatting based on backend capabilities
- Resets relationships table for relationship-aware backends

Sources: [src/libmdb/backend.c:511-536]()

## Type Conversion System

### Column Type Resolution

The `mdb_get_colbacktype()` function resolves the appropriate backend type for an MDB column:

```mermaid
flowchart TD
    GetColType["mdb_get_colbacktype(col)"]
    CheckRange["col_type > MDB_NUMERIC?"]
    CheckAutonum["col_type == MDB_LONGINT<br/>AND col->is_long_auto<br/>AND backend->type_autonum?"]
    CheckShortDate["col_type == MDB_DATETIME<br/>AND backend->type_shortdate<br/>AND mdb_col_is_shortdate(col)?"]
    CheckTypeExists["backend->types_table[col_type].name[0]?"]
    
    ReturnNull["return NULL"]
    ReturnAutonum["return backend->type_autonum"]
    ReturnShortDate["return backend->type_shortdate"]
    ReturnStandard["return &backend->types_table[col_type]"]
    
    GetColType --> CheckRange
    CheckRange -->|Yes| ReturnNull
    CheckRange -->|No| CheckAutonum
    CheckAutonum -->|Yes| ReturnAutonum
    CheckAutonum -->|No| CheckShortDate
    CheckShortDate -->|Yes| ReturnShortDate
    CheckShortDate -->|No| CheckTypeExists
    CheckTypeExists -->|No| ReturnNull
    CheckTypeExists -->|Yes| ReturnStandard
```

Sources: [src/libmdb/backend.c:274-289]()

### Length and Precision Handling

Different backends require different length specifications:

- **Character Length**: Used for `VARCHAR`, `TEXT` types (divided by 2 for JET4+ Unicode)
- **Byte Length**: Used for `BINARY`, `VARBINARY` types  
- **Precision/Scale**: Used for `NUMERIC`, `DECIMAL` types

The functions `mdb_colbacktype_takes_length()` and `mdb_colbacktype_takes_length_in_characters()` determine length requirements.

Sources: [src/libmdb/backend.c:303-316](), [src/libmdb/backend.c:943-953]()

## SQL Generation System

### Schema Generation Pipeline

```mermaid
flowchart TD
    PrintSchema["mdb_print_schema()"]
    ClearOptions["export_options &= backend->capabilities"]
    PrintHeader["Print MDB Tools header"]
    PrintCharset["Print charset statement"]
    IterateTables["Iterate catalog entries"]
    
    subgraph "Per Table"
        GenTableSchema["generate_table_schema()"]
        DropTable["Print DROP TABLE"]
        CreateTable["Print CREATE TABLE"]
        PrintColumns["Print column definitions"]
        PrintConstraints["Print constraints"]
        PrintIndexes["mdb_print_indexes()"]
    end
    
    PrintRelations["Print relationships<br/>mdb_get_relationships()"]
    
    PrintSchema --> ClearOptions
    ClearOptions --> PrintHeader
    PrintHeader --> PrintCharset
    PrintCharset --> IterateTables
    IterateTables --> GenTableSchema
    
    GenTableSchema --> DropTable
    DropTable --> CreateTable
    CreateTable --> PrintColumns
    PrintColumns --> PrintConstraints
    PrintConstraints --> PrintIndexes
    
    IterateTables --> PrintRelations
```

Sources: [src/libmdb/backend.c:1094-1150](), [src/libmdb/backend.c:901-1091]()

### Quoting and Naming Strategies

Different backends use different identifier quoting strategies:

| Backend | Quote Character | Schema Handling | Function |
|---------|----------------|------------------|----------|
| Access | `[` `]` | Merge with underscore | `quote_schema_name_bracket_merge` |
| Oracle/PostgreSQL | `"` `"` | Native schema support | `quote_schema_name_dquote` |
| MySQL/SQLite | `` ` `` `` ` `` | Merge with underscore | `quote_schema_name_rquotes_merge` |
| Sybase | `"` `"` | Native schema support | `quote_schema_name_dquote` |

The `quote_generic()` function handles character escaping with configurable quote and escape characters.

Sources: [src/libmdb/backend.c:191-212](), [src/libmdb/backend.c:214-266]()

## Index and Constraint Generation

### Index Creation

The `mdb_print_indexes()` function generates index DDL with backend-specific syntax:

```mermaid
graph TD
    ReadIndices["mdb_read_indices(table)"]
    IterateIndexes["Iterate table->indices"]
    CheckPrimaryKey["idx->index_type == 1?"]
    CheckSQLite["backend == SQLITE?"]
    
    subgraph "Primary Key Handling"
        PostgresOracle["PostgreSQL/Oracle:<br/>ALTER TABLE ADD CONSTRAINT"]
        MySQL["MySQL:<br/>ALTER TABLE ADD PRIMARY KEY"]
        SQLiteSkip["SQLite: Skip<br/>(handled in CREATE TABLE)"]
    end
    
    subgraph "Regular Index Handling"
        StandardIndex["CREATE [UNIQUE] INDEX"]
        MySQLAlter["MySQL:<br/>ALTER TABLE ADD INDEX"]
    end
    
    ReadIndices --> IterateIndexes
    IterateIndexes --> CheckPrimaryKey
    CheckPrimaryKey -->|Yes| CheckSQLite
    CheckSQLite -->|Yes| SQLiteSkip
    CheckSQLite -->|No, PostgreSQL/Oracle| PostgresOracle
    CheckSQLite -->|No, MySQL| MySQL
    CheckPrimaryKey -->|No| StandardIndex
    StandardIndex -->|MySQL| MySQLAlter
```

Sources: [src/libmdb/backend.c:621-733](), [src/libmdb/backend.c:549-573]()

### Relationship Generation

The `mdb_get_relationships()` function reads the `MSysRelationships` table and generates foreign key constraints:

```c
static char *mdb_get_relationships(MdbHandle *mdb, const gchar *dbnamespace, const char* tablename)
```

Key relationship columns processed:
- `szColumn`: Child table column name
- `szObject`: Child table name  
- `szReferencedColumn`: Parent table column name
- `szReferencedObject`: Parent table name
- `grbit`: Integrity constraint flags

Integrity flags supported:
- `0x00000100`: ON UPDATE CASCADE
- `0x00001000`: ON DELETE CASCADE  
- `0x00000002`: No integrity enforcement

Sources: [src/libmdb/backend.c:753-899]()

## Data Export Integration

### Column Value Formatting

The `mdb_print_col()` function formats column values for export with backend-specific quoting:

```c
void mdb_print_col(FILE *outfile, gchar *col_val, int quote_text, int col_type, 
                   int bin_len, char *quote_char, char *escape_char, int flags)
```

Binary data export modes:
- `MDB_BINEXPORT_STRIP`: Remove binary data
- `MDB_BINEXPORT_OCTAL`: Octal escape sequences (`\nnn`)
- `MDB_BINEXPORT_HEXADECIMAL`: Hexadecimal format

Control character escaping for `MDB_EXPORT_ESCAPE_CONTROL_CHARS`:
- `\r` → `\\r`
- `\n` → `\\n`  
- `\t` → `\\t`
- `\\` → `\\\\`

Sources: [src/libmdb/backend.c:1156-1219]()

## Configuration and Capabilities

### Backend Capabilities Matrix

The backend system uses capability flags to determine feature support:

| Capability | Access | Oracle | PostgreSQL | MySQL | Sybase | SQLite |
|------------|--------|--------|------------|-------|--------|--------|
| `MDB_SHEXP_DROPTABLE` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `MDB_SHEXP_CST_NOTNULL` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `MDB_SHEXP_CST_NOTEMPTY` | - | - | ✓ | ✓ | ✓ | - |
| `MDB_SHEXP_COMMENTS` | - | ✓ | ✓ | - | ✓ | - |
| `MDB_SHEXP_INDEXES` | - | ✓ | ✓ | ✓ | - | ✓ |
| `MDB_SHEXP_RELATIONS` | - | ✓ | ✓ | ✓ | - | - |
| `MDB_SHEXP_DEFVALUES` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `MDB_SHEXP_BULK_INSERT` | - | - | ✓ | ✓ | - | ✓ |

Sources: [src/libmdb/backend.c:331-416]()

### Case Normalization

PostgreSQL backend includes case normalization through the `normalise_case` function pointer:
- `passthrough_unchanged()`: Default behavior
- `to_lower_case()`: Converts identifiers to lowercase using `g_utf8_strdown()`

The `mdb_normalise_and_replace()` utility function applies normalization and manages memory.

Sources: [src/libmdb/backend.c:160-188](), [src/libmdb/backend.c:387]()

---

# Page: Character Encoding and Internationalization

# Character Encoding and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/iconv.c](src/libmdb/iconv.c)
- [src/libmdb/index.c](src/libmdb/index.c)

</details>



This document covers MdbTools' character encoding and internationalization systems, including text conversion between MDB file formats and target character sets, Unicode handling, and locale-specific text processing. For database backend text handling, see [Database Backend System](#6.1). For data type conversion specifics, see [Data Type Conversion](#6.3).

## Overview

MdbTools handles character encoding differently depending on the JET database version:
- **JET3 databases** use legacy code pages (CP1252, IBM437, etc.)
- **JET4+ databases** use UCS-2LE Unicode with optional compression

The system provides bidirectional conversion between MDB file encodings and target character sets (typically UTF-8), with fallback mechanisms when iconv is unavailable.

## Character Encoding Architecture

```mermaid
graph TD
    subgraph "MDB File Formats"
        JET3["JET3 Files<br/>Code Page Encoded"]
        JET4["JET4+ Files<br/>UCS-2LE Unicode"]
        COMPRESSED["Compressed Unicode<br/>0xFF 0xFE prefix"]
    end
    
    subgraph "Core Conversion Layer"
        UNICODE2ASCII["mdb_unicode2ascii()<br/>MDB → Target Charset"]
        ASCII2UNICODE["mdb_ascii2unicode()<br/>Target Charset → MDB"]
        DECOMPRESS["decompress_unicode()<br/>Expand compressed text"]
    end
    
    subgraph "Conversion Backends"
        ICONV_BACKEND["iconv Backend<br/>Full charset support"]
        FALLBACK_BACKEND["Fallback Backend<br/>Basic Latin-1/locale"]
    end
    
    subgraph "Configuration"
        ENV_MDBICONV["MDBICONV env var<br/>Target charset"]
        ENV_JET3["MDB_JET3_CHARSET env var<br/>JET3 source charset"]
        CODE_PAGE["Database code_page<br/>Embedded in file"]
    end
    
    JET3 --> UNICODE2ASCII
    JET4 --> DECOMPRESS
    COMPRESSED --> DECOMPRESS
    DECOMPRESS --> UNICODE2ASCII
    
    UNICODE2ASCII --> ICONV_BACKEND
    UNICODE2ASCII --> FALLBACK_BACKEND
    ASCII2UNICODE --> ICONV_BACKEND
    ASCII2UNICODE --> FALLBACK_BACKEND
    
    ENV_MDBICONV --> ICONV_BACKEND
    ENV_JET3 --> ICONV_BACKEND
    CODE_PAGE --> ICONV_BACKEND
```

Sources: [src/libmdb/iconv.c:139-168](), [src/libmdb/iconv.c:174-249](), [src/libmdb/iconv.c:26-47]()

## Core Conversion Functions

### Text Reading Pipeline

The main conversion pathway for reading text from MDB files:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `mdb_unicode2ascii()` | Primary conversion entry point | Raw MDB text data | Null-terminated target charset string |
| `decompress_unicode()` | Expand compressed Unicode | Compressed Unicode bytes | Decompressed UCS-2LE |
| `decompressed_to_utf8_with_iconv()` | iconv-based conversion | Decompressed text | UTF-8 string |
| `decompressed_to_utf8_without_iconv()` | Fallback conversion | Decompressed text | Best-effort converted string |

### Text Writing Pipeline

The reverse pathway for writing text to MDB files:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `mdb_ascii2unicode()` | Primary conversion entry point | Target charset string | MDB format bytes |
| Unicode compression logic | Compress Unicode when beneficial | UCS-2LE bytes | Compressed Unicode with 0xFF 0xFE prefix |

Sources: [src/libmdb/iconv.c:139-168](), [src/libmdb/iconv.c:174-249]()

## JET Version Differences

```mermaid
graph LR
    subgraph "JET3 Processing"
        JET3_INPUT["Code Page Text<br/>Single/Multi-byte"]
        JET3_DETECT["Code Page Detection<br/>From mdb->f->code_page"]
        JET3_CONVERT["Direct Conversion<br/>Code Page → UTF-8"]
    end
    
    subgraph "JET4+ Processing"
        JET4_INPUT["UCS-2LE Text<br/>Unicode bytes"]
        JET4_CHECK["Compression Check<br/>0xFF 0xFE prefix?"]
        JET4_DECOMPRESS["decompress_unicode()<br/>Expand if compressed"]
        JET4_CONVERT["Unicode Conversion<br/>UCS-2LE → UTF-8"]
    end
    
    JET3_INPUT --> JET3_DETECT
    JET3_DETECT --> JET3_CONVERT
    
    JET4_INPUT --> JET4_CHECK
    JET4_CHECK -->|Compressed| JET4_DECOMPRESS
    JET4_CHECK -->|Uncompressed| JET4_CONVERT
    JET4_DECOMPRESS --> JET4_CONVERT
```

### JET3 Code Page Support

MdbTools supports numerous legacy code pages through iconv mappings:

```mermaid
graph TD
    subgraph "Common Code Pages"
        CP1252["CP1252<br/>Windows Latin-1"]
        CP437["CP437<br/>Original IBM PC"]
        CP850["CP850<br/>Western Europe"]
        ISO8859_1["ISO-8859-1<br/>Latin-1"]
    end
    
    subgraph "International Code Pages"
        CP932["CP932<br/>Shift-JIS (Japanese)"]
        CP936["CP936<br/>GBK (Chinese)"]
        CP1251["CP1251<br/>Cyrillic"]
        UTF8["UTF-8<br/>Unicode"]
    end
    
    CODE_PAGE_FUNC["mdb_iconv_name_from_code_page()"]
    
    CODE_PAGE_FUNC --> CP1252
    CODE_PAGE_FUNC --> CP437
    CODE_PAGE_FUNC --> CP850
    CODE_PAGE_FUNC --> ISO8859_1
    CODE_PAGE_FUNC --> CP932
    CODE_PAGE_FUNC --> CP936
    CODE_PAGE_FUNC --> CP1251
    CODE_PAGE_FUNC --> UTF8
```

Sources: [src/libmdb/iconv.c:268-324](), [src/libmdb/iconv.c:327-362]()

## Unicode Compression

JET4+ databases use a compression scheme for Unicode text to reduce storage space:

### Compression Format

- **Prefix**: `0xFF 0xFE` indicates compressed Unicode
- **Mode switching**: `0x00` byte toggles between compressed/uncompressed modes
- **Compressed mode**: Single-byte characters (ASCII range)
- **Uncompressed mode**: Full UCS-2LE character pairs

### Compression Algorithm

```mermaid
flowchart TD
    START["Start: UTF-8 Input"]
    CONVERT["Convert to UCS-2LE"]
    CHECK_SIZE["Size > 4 bytes?"]
    INIT_COMPRESS["Initialize compression<br/>Add 0xFF 0xFE prefix"]
    
    SCAN_CHAR["Scan next character"]
    CHECK_MODE["Current mode matches<br/>character type?"]
    SWITCH_MODE["Add 0x00<br/>Toggle mode"]
    ENCODE_COMPRESSED["Encode as single byte"]
    ENCODE_UNCOMPRESSED["Encode as UCS-2LE pair"]
    
    CHECK_BENEFIT["Compression beneficial?"]
    USE_COMPRESSED["Use compressed result"]
    USE_UNCOMPRESSED["Use uncompressed result"]
    
    START --> CONVERT
    CONVERT --> CHECK_SIZE
    CHECK_SIZE -->|No| USE_UNCOMPRESSED
    CHECK_SIZE -->|Yes| INIT_COMPRESS
    INIT_COMPRESS --> SCAN_CHAR
    SCAN_CHAR --> CHECK_MODE
    CHECK_MODE -->|No| SWITCH_MODE
    CHECK_MODE -->|Yes| ENCODE_COMPRESSED
    SWITCH_MODE --> ENCODE_COMPRESSED
    ENCODE_COMPRESSED --> SCAN_CHAR
    ENCODE_UNCOMPRESSED --> SCAN_CHAR
    SCAN_CHAR --> CHECK_BENEFIT
    CHECK_BENEFIT --> USE_COMPRESSED
    CHECK_BENEFIT --> USE_UNCOMPRESSED
```

Sources: [src/libmdb/iconv.c:209-246](), [src/libmdb/iconv.c:26-47]()

## Index Text Processing

Character encoding in indexes requires special handling for sorting and comparison:

### Index Character Translation Tables

| Table | Purpose | Usage |
|-------|---------|-------|
| `idx_to_text` | Basic character mapping | JET3 index hashing |
| `idx_to_text_ling` | Linguistic character mapping | JET4+ index hashing with collation rules |

### Index Text Hashing

```mermaid
graph TD
    subgraph "Index Text Processing"
        INPUT_TEXT["Input Text String"]
        CHECK_JET["IS_JET3(mdb)?"]
        
        subgraph "JET3 Path"
            SIMPLE_HASH["Use idx_to_text table<br/>Simple character mapping"]
        end
        
        subgraph "JET4+ Path"
            MSWSTR_CHECK["MSWSTR available?"]
            LINGUISTIC_HASH["DBLCMapStringW()<br/>Linguistic collation"]
            FALLBACK_HASH["Use idx_to_text_ling<br/>Approximation only"]
        end
        
        HASH_OUTPUT["Hashed Text for Index"]
    end
    
    INPUT_TEXT --> CHECK_JET
    CHECK_JET -->|Yes| SIMPLE_HASH
    CHECK_JET -->|No| MSWSTR_CHECK
    MSWSTR_CHECK -->|Yes| LINGUISTIC_HASH
    MSWSTR_CHECK -->|No| FALLBACK_HASH
    
    SIMPLE_HASH --> HASH_OUTPUT
    LINGUISTIC_HASH --> HASH_OUTPUT
    FALLBACK_HASH --> HASH_OUTPUT
```

Sources: [src/libmdb/index.c:384-426](), [src/libmdb/index.c:28-102]()

## Configuration and Environment Variables

### Primary Configuration

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `MDBICONV` | Target character set | `UTF-8` | `ISO-8859-1` |
| `MDB_JET3_CHARSET` | JET3 source encoding override | Auto-detect from code page | `CP1252` |

### Initialization Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "mdb_iconv_init()"
    participant Env as "Environment"
    participant CodePage as "Database Code Page"
    participant Iconv as "iconv Library"
    
    App->>Init: Initialize encoding
    Init->>Env: Check MDBICONV
    Init->>Env: Check MDB_JET3_CHARSET
    Init->>CodePage: Read mdb->f->code_page
    
    alt JET4+ Database
        Init->>Iconv: iconv_open("UCS-2LE", target)
        Init->>Iconv: iconv_open(target, "UCS-2LE")
    else JET3 Database
        Init->>Iconv: iconv_open(source_charset, target)
        Init->>Iconv: iconv_open(target, source_charset)
    end
    
    Init-->>App: Encoding ready
```

Sources: [src/libmdb/iconv.c:327-362](), [src/libmdb/iconv.c:252-264]()

## Fallback Mechanisms

When iconv is unavailable, MdbTools provides limited fallback support:

### JET3 Fallback
- **CP1252 support**: Basic Latin-1 to UTF-8 conversion via `latin1_to_utf8_without_iconv()`
- **Other code pages**: Simple byte-for-byte copy with potential mojibake

### JET4+ Fallback
- **Unicode conversion**: Uses system locale functions (`wcstombs_l()` or equivalent)
- **Platform-specific**: Windows `_wcstombs_l()`, POSIX `wcstombs_l()`, or `uselocale()`

### Locale Handling

```mermaid
graph TD
    subgraph "Fallback Locale System"
        PLATFORM_CHECK["Platform Detection"]
        
        subgraph "Windows"
            WIN_LOCALE["_create_locale(LC_CTYPE, '.65001')"]
            WIN_CONVERT["_wcstombs_l()"]
        end
        
        subgraph "POSIX"
            POSIX_LOCALE["newlocale(LC_CTYPE_MASK, 'C.UTF-8')"]
            POSIX_CONVERT["wcstombs_l() / uselocale()"]
        end
    end
    
    PLATFORM_CHECK --> WIN_LOCALE
    PLATFORM_CHECK --> POSIX_LOCALE
    WIN_LOCALE --> WIN_CONVERT
    POSIX_LOCALE --> POSIX_CONVERT
```

Sources: [src/libmdb/iconv.c:91-131](), [src/libmdb/iconv.c:357-361](), [src/libmdb/iconv.c:363-373]()

---

# Page: Data Type Conversion

# Data Type Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/money.c](src/libmdb/money.c)

</details>



This document covers how MdbTools handles the conversion of specialized Microsoft Access data types from their binary storage format to human-readable string representations. This includes the complex multi-precision arithmetic required for money and numeric fields, which cannot be directly represented using standard C data types.

For information about character encoding and text conversion, see [Character Encoding and Internationalization](#6.2). For details about general data reading operations, see [libmdb - Core MDB Access](#3.1).

## Overview

Microsoft Access stores certain data types in proprietary binary formats that require specialized conversion algorithms. MdbTools implements precise decimal arithmetic to ensure accurate conversion without floating-point precision loss, which is critical for financial and scientific data.

The conversion system operates on raw bytes read from MDB file pages and produces allocated string representations that can be safely used by client applications.

## Data Type Conversion Architecture

```mermaid
graph TD
    MDB_PAGE["MDB Page Buffer"] --> RAW_BYTES["Raw Binary Data"]
    
    RAW_BYTES --> MONEY_CONV["mdb_money_to_string()"]
    RAW_BYTES --> NUMERIC_CONV["mdb_numeric_to_string()"]
    
    MONEY_CONV --> MONEY_STRING["Money String\n(4 decimal places)"]
    NUMERIC_CONV --> NUMERIC_STRING["Numeric String\n(configurable precision)"]
    
    subgraph "Conversion Algorithm"
        TWOS_COMP["Two's Complement\nNegative Handling"]
        MULT_BYTE["multiply_byte()\nBase-256 Arithmetic"]
        DO_CARRY["do_carry()\nDigit Normalization"]
        ARRAY_TO_STR["array_to_string()\nDecimal Formatting"]
        
        TWOS_COMP --> MULT_BYTE
        MULT_BYTE --> DO_CARRY
        DO_CARRY --> ARRAY_TO_STR
    end
    
    MONEY_CONV --> TWOS_COMP
    NUMERIC_CONV --> TWOS_COMP
    ARRAY_TO_STR --> MONEY_STRING
    ARRAY_TO_STR --> NUMERIC_STRING
```

Sources: [src/libmdb/money.c:1-157]()

## Money Data Type Conversion

The `MDB_MONEY` data type is stored as an 8-byte signed integer representing currency values with 4 implied decimal places. The conversion process handles both positive and negative values using two's complement arithmetic.

### Money Conversion Process

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Read 8 bytes from page buffer | Extract raw binary data |
| 2 | Check sign bit (0x80 in last byte) | Determine if value is negative |
| 3 | Apply two's complement if negative | Convert to positive magnitude |
| 4 | Perform base-256 to decimal conversion | Convert binary to decimal digits |
| 5 | Format with 4 decimal places | Apply currency formatting |

```mermaid
graph LR
    BYTES_8["8-byte Binary\n0x12345678ABCDEFGH"] --> SIGN_CHECK["Check Sign Bit\nbytes[7] & 0x80"]
    SIGN_CHECK -->|Negative| TWOS_COMP["Two's Complement\n~bytes + 1"]
    SIGN_CHECK -->|Positive| MULT_ARRAY["Multiplication Array\nBase-256 conversion"]
    TWOS_COMP --> MULT_ARRAY
    MULT_ARRAY --> DECIMAL_STR["Decimal String\nwith 4 decimal places"]
```

The `mdb_money_to_string()` function at [src/libmdb/money.c:40-75]() implements this conversion using multi-precision arithmetic to avoid floating-point errors.

Sources: [src/libmdb/money.c:40-75]()

## Numeric Data Type Conversion

The `MDB_NUMERIC` data type stores arbitrary-precision decimal numbers in a 17-byte format: 1 byte for the sign and 16 bytes for the magnitude. This allows for much higher precision than money fields.

### Numeric Field Structure

| Byte Range | Purpose | Notes |
|------------|---------|-------|
| 0 | Sign byte | 0x80 bit indicates negative |
| 1-16 | Magnitude bytes | Little-endian 128-bit integer |

The `mdb_numeric_to_string()` function at [src/libmdb/money.c:77-100]() handles the conversion with configurable scale and precision parameters.

### Byte Ordering for Numeric Conversion

```mermaid
graph TD
    INPUT_BYTES["16 Magnitude Bytes\nbytes[0] to bytes[15]"] --> REORDER["Byte Reordering\nbytes[12-4*(i/4)+i%4]"]
    REORDER --> CONVERSION["Base-256 to Decimal\nMultiplication Array"]
    CONVERSION --> PRECISION["Apply Scale/Precision\nConfigurable decimal places"]
    PRECISION --> OUTPUT["Formatted String"]
    
    SIGN_BYTE["Sign Byte\nmdb->pg_buf[start] & 0x80"] --> NEG_FLAG["Negative Flag"]
    NEG_FLAG --> OUTPUT
```

The numeric conversion uses a different byte ordering algorithm compared to money fields, reflecting the specific storage format used by the Jet database engine.

Sources: [src/libmdb/money.c:77-100]()

## Multi-Precision Arithmetic Implementation

Both money and numeric conversions rely on a custom multi-precision arithmetic system that operates on arrays of decimal digits to avoid floating-point precision loss.

### Core Arithmetic Functions

| Function | Purpose | Max Precision |
|----------|---------|---------------|
| `multiply_byte()` | Multiply digit array by single byte | Based on array size |
| `do_carry()` | Normalize digits (handle values > 9) | N/A |
| `array_to_string()` | Format digit array as decimal string | Based on array size |

```mermaid
graph TD
    MULTIPLIER["unsigned char multiplier[]\nCurrent power of 256"] --> MULT_BYTE["multiply_byte()\nproduct += multiplier * byte"]
    
    CURRENT_BYTE["Current Input Byte\n0-255 value"] --> MULT_BYTE
    
    MULT_BYTE --> PRODUCT["unsigned char product[]\nAccumulated result"]
    PRODUCT --> DO_CARRY["do_carry()\nNormalize digits 0-9"]
    
    DO_CARRY --> NEXT_BYTE["Process Next Byte\nmultiplier *= 256"]
    NEXT_BYTE --> MULTIPLIER
    
    PRODUCT --> ARRAY_TO_STR["array_to_string()\nFormat with decimal point"]
    ARRAY_TO_STR --> FINAL_STRING["Allocated String Result"]
```

The `multiply_byte()` function at [src/libmdb/money.c:102-116]() implements digit-by-digit multiplication, while `do_carry()` at [src/libmdb/money.c:117-131]() ensures each array element contains only single decimal digits.

Sources: [src/libmdb/money.c:102-156]()

## Precision and Scale Handling

The conversion system uses different precision limits for different data types:

| Data Type | Precision Constant | Max Digits | Decimal Places |
|-----------|-------------------|------------|----------------|
| Money | `MAX_MONEY_PRECISION` (20) | 20 | Fixed at 4 |
| Numeric | `MAX_NUMERIC_PRECISION` (40) | 40 | Configurable |

The `array_to_string()` function at [src/libmdb/money.c:132-156]() handles decimal point placement and leading/trailing zero management based on the scale parameter.

## Integration with Data Reading

These conversion functions are called from the broader data reading system when bound columns are fetched. The conversion occurs after raw bytes are read from MDB pages but before the data is returned to client applications.

```mermaid
graph TD
    MDB_FETCH["mdb_fetch_row()"] --> CRACK_ROW["mdb_crack_row()"]
    CRACK_ROW --> TYPE_CHECK["Check Column Type"]
    
    TYPE_CHECK -->|MDB_MONEY| MONEY_CONV["mdb_money_to_string()"]
    TYPE_CHECK -->|MDB_NUMERIC| NUMERIC_CONV["mdb_numeric_to_string()"]
    TYPE_CHECK -->|Other Types| OTHER_CONV["Standard Conversion"]
    
    MONEY_CONV --> BIND_RESULT["Bind to Column Buffer"]
    NUMERIC_CONV --> BIND_RESULT
    OTHER_CONV --> BIND_RESULT
    
    BIND_RESULT --> CLIENT_APP["Client Application"]
```

The converted strings are allocated using `g_malloc()` and must be freed by the calling code to prevent memory leaks.

Sources: [src/libmdb/money.c:140](), [src/libmdb/money.c:40-100]()

---

# Page: Property System

# Property System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/props.c](src/libmdb/props.c)
- [src/util/mdb-import.c](src/util/mdb-import.c)
- [src/util/mdb-prop.c](src/util/mdb-prop.c)
- [src/util/prindex.c](src/util/prindex.c)
- [src/util/updrow.c](src/util/updrow.c)

</details>



The Property System in MdbTools handles extraction and parsing of object metadata stored within Microsoft Access databases. This system processes binary property data in KKD (Key-Key-Data) and MR2 formats, converting them into structured key-value pairs for programmatic access and user inspection.

For information about general metadata extraction, see [Schema and Metadata Tools](#4.2). For details about the MSysObjects system catalog, see [Core MDB Access](#3.1).

## Overview

The Property System provides functionality to read, parse, and display object properties that Microsoft Access stores in binary format within system tables. These properties contain metadata about database objects such as tables, queries, forms, and reports.

```mermaid
graph TB
    subgraph "MS Access Database"
        MSysObjects["MSysObjects Table"]
        LvProp["LvProp Column<br/>(Binary KKD/MR2 Data)"]
        OtherCols["Name, Type, etc."]
    end
    
    subgraph "Property System Core"
        Parser["mdb_kkd_to_props()<br/>KKD/MR2 Parser"]
        PropList["mdb_read_props_list()<br/>Property Name Lists"]
        PropReader["mdb_read_props()<br/>Property Block Reader"]
        PropStruct["MdbProperties<br/>name + hash table"]
    end
    
    subgraph "Output"
        HashTable["GHashTable<br/>Key-Value Pairs"]
        CLI["mdb-prop utility<br/>Human-readable output"]
    end
    
    MSysObjects --> LvProp
    LvProp --> Parser
    Parser --> PropList
    Parser --> PropReader
    PropReader --> PropStruct
    PropStruct --> HashTable
    PropStruct --> CLI
```

Sources: [src/libmdb/props.c:178-230](), [src/util/mdb-prop.c:24-149]()

## Core Data Structures

The Property System centers around the `MdbProperties` structure, which encapsulates a named collection of properties stored as key-value pairs.

### MdbProperties Structure

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `gchar*` | Optional name of the property block |
| `hash` | `GHashTable*` | Key-value storage for property pairs |

### Property Data Flow

```mermaid
graph LR
    subgraph "Binary Format"
        KKD["KKD/MR2 Header"]
        RecType["Record Types<br/>0x80: Name List<br/>0x00-0x02: Property Blocks"]
        BinaryData["Raw Property Data"]
    end
    
    subgraph "Parsing Layer"
        kkd_to_props["mdb_kkd_to_props()"]
        read_props_list["mdb_read_props_list()"]
        read_props["mdb_read_props()"]
    end
    
    subgraph "Structured Data"
        NameArray["GPtrArray of names"]
        PropArray["GPtrArray of MdbProperties"]
        HashEntries["Individual key-value pairs"]
    end
    
    KKD --> kkd_to_props
    RecType --> kkd_to_props
    BinaryData --> kkd_to_props
    
    kkd_to_props --> read_props_list
    kkd_to_props --> read_props
    
    read_props_list --> NameArray
    read_props --> PropArray
    PropArray --> HashEntries
```

Sources: [src/libmdb/props.c:82-90](), [src/libmdb/props.c:178-230]()

## KKD/MR2 Format Processing

The Property System handles two binary formats used by Microsoft Access to store property metadata:

### Format Detection and Structure

The parser first validates the format header and processes records sequentially:

```mermaid
graph TD
    subgraph "Format Validation"
        Header["Buffer Header<br/>KKD or MR2"]
        ValidCheck{"Valid Format?"}
    end
    
    subgraph "Record Processing Loop"
        RecordLen["Read record_len<br/>(4 bytes)"]
        RecordType["Read record_type<br/>(2 bytes)"]
        TypeSwitch{"Record Type"}
        
        Type80["0x80: Property Names<br/>mdb_read_props_list()"]
        Type00["0x00-0x02: Property Data<br/>mdb_read_props()"]
        TypeUnk["Unknown: Skip"]
    end
    
    subgraph "Data Extraction"
        NameList["Extract property names<br/>Unicode to ASCII conversion"]
        PropData["Extract property values<br/>Type-specific parsing"]
        HashInsert["Insert into hash table<br/>g_hash_table_insert()"]
    end
    
    Header --> ValidCheck
    ValidCheck -->|Yes| RecordLen
    ValidCheck -->|No| Return
    
    RecordLen --> RecordType
    RecordType --> TypeSwitch
    
    TypeSwitch -->|0x80| Type80
    TypeSwitch -->|0x00-0x02| Type00
    TypeSwitch -->|Other| TypeUnk
    
    Type80 --> NameList
    Type00 --> PropData
    PropData --> HashInsert
```

Sources: [src/libmdb/props.c:192-230](), [src/libmdb/props.c:21-52](), [src/libmdb/props.c:92-157]()

### Property Name List Processing

Property names are stored separately from values and referenced by index:

| Step | Function | Description |
|------|----------|-------------|
| 1 | `mdb_read_props_list()` | Extract Unicode property names |
| 2 | `mdb_unicode2ascii()` | Convert to ASCII strings |
| 3 | `g_ptr_array_add()` | Store in indexed array |

Sources: [src/libmdb/props.c:21-52]()

### Property Value Processing

Property values are processed with type-specific handling:

| Data Type | Processing Method | Output Format |
|-----------|------------------|---------------|
| `MDB_BOOL` | Direct value check | "yes" or "no" |
| `MDB_BINARY`/`MDB_OLE` | Size reporting | "(binary data of length N)" |
| `MDB_REPID` (GUID) | Special binary handling | String representation |
| Others | `mdb_col_to_string()` | Type-appropriate string |

Sources: [src/libmdb/props.c:137-151]()

## Property Extraction Workflow

The complete workflow for extracting properties from a database object:

```mermaid
sequenceDiagram
    participant Client
    participant mdb_prop as "mdb-prop utility"
    participant MSysObjects as "MSysObjects table"
    participant PropertySystem as "Property System"
    participant OLEReader as "OLE Reader"
    
    Client->>mdb_prop: mdb-prop database.mdb ObjectName
    mdb_prop->>MSysObjects: Query for object by name
    MSysObjects->>mdb_prop: Return LvProp column data
    mdb_prop->>OLEReader: mdb_ole_read_full()
    OLEReader->>mdb_prop: Binary KKD/MR2 data
    mdb_prop->>PropertySystem: mdb_kkd_to_props()
    PropertySystem->>PropertySystem: Parse format header
    PropertySystem->>PropertySystem: Process record chunks
    PropertySystem->>PropertySystem: Build property structures
    PropertySystem->>mdb_prop: GPtrArray of MdbProperties
    mdb_prop->>Client: Human-readable output
```

Sources: [src/util/mdb-prop.c:106-122](), [src/util/mdb-prop.c:138-148]()

## Command-Line Interface

The `mdb-prop` utility provides the primary interface for property inspection:

### Usage Syntax
```
mdb-prop <database.mdb> <object_name> [property_column]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `database.mdb` | Path to MDB file | Required |
| `object_name` | Name of database object | Required |
| `property_column` | Column containing properties | "LvProp" |

### Implementation Flow

The utility follows this execution pattern:

1. Open database and MSysObjects table
2. Bind to Name and property columns  
3. Search for matching object name
4. Extract binary property data via `mdb_ole_read_full()`
5. Parse properties via `mdb_kkd_to_props()`
6. Display results via `mdb_dump_props()`

Sources: [src/util/mdb-prop.c:76-136]()

## Memory Management

The Property System includes comprehensive memory management functions:

### Allocation and Deallocation

```mermaid
graph TB
    subgraph "Allocation"
        AllocProps["mdb_alloc_props()<br/>g_malloc0(sizeof(MdbProperties))"]
        CreateHash["g_hash_table_new()<br/>String key-value pairs"]
        AddEntry["g_hash_table_insert()<br/>Duplicate keys and values"]
    end
    
    subgraph "Cleanup"
        FreeProps["mdb_free_props()"]
        FreeEntries["free_hash_entry()<br/>Free keys and values"]
        DestroyHash["g_hash_table_destroy()"]
        FreeStruct["g_free(props)"]
    end
    
    AllocProps --> CreateHash
    CreateHash --> AddEntry
    
    FreeProps --> FreeEntries
    FreeEntries --> DestroyHash
    DestroyHash --> FreeStruct
```

### Memory Lifecycle Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `mdb_alloc_props()` | Allocate empty MdbProperties | [src/libmdb/props.c:82-90]() |
| `mdb_free_props()` | Complete cleanup of MdbProperties | [src/libmdb/props.c:59-70]() |
| `free_hash_entry()` | GHashTable cleanup callback | [src/libmdb/props.c:53-58]() |
| `free_names()` | Clean up name array | [src/libmdb/props.c:77-81]() |

Sources: [src/libmdb/props.c:53-90]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libmdb/options.c](src/libmdb/options.c)
- [src/odbc/connectparams.c](src/odbc/connectparams.c)
- [src/odbc/connectparams.h](src/odbc/connectparams.h)

</details>



This document covers connection management in MdbTools, focusing on ODBC connection parameter handling, Data Source Name (DSN) processing, and library configuration options. Connection management encompasses how MdbTools establishes and configures connections to Microsoft Access database files through various interfaces.

For information about the ODBC driver architecture itself, see [ODBC Driver](#3.3). For details about core library data structures, see [System Architecture](#2).

## Connection Parameter Management

The foundation of connection management in MdbTools is the `ConnectParams` structure, which provides a centralized mechanism for storing and managing ODBC connection parameters. This system handles connection strings, DSN lookups, and parameter validation.

### ConnectParams Structure

The `ConnectParams` structure serves as the primary container for all connection-related information:

```mermaid
graph TD
    subgraph "ConnectParams Structure"
        CP[ConnectParams]
        CP --> DSN["dsnName: GString*"]
        CP --> INI["iniFileName: GString*"]
        CP --> TABLE["table: GHashTable*"]
    end
    
    subgraph "Hash Table Contents"
        TABLE --> PARAMS["Key-Value Pairs"]
        PARAMS --> DBQ["DBQ: Database Path"]
        PARAMS --> DRIVER["DRIVER: mdbtools"]
        PARAMS --> UID["UID: Username"]
        PARAMS --> PWD["PWD: Password"]
        PARAMS --> OTHER["Other Parameters"]
    end
    
    subgraph "Management Functions"
        NEW["NewConnectParams()"]
        FREE["FreeConnectParams()"]
        SET["SetConnectString()"]
        GET["GetConnectParam()"]
        DUMP["DumpParams()"]
    end
    
    NEW --> CP
    CP --> FREE
    CP --> SET
    CP --> GET
    CP --> DUMP
```

The structure uses a hash table for efficient parameter storage and retrieval, with GLib data structures providing cross-platform compatibility.

**Sources:** [src/odbc/connectparams.h:32-37](), [src/odbc/connectparams.c:60-71]()

### Parameter Storage and Retrieval

Connection parameters are stored in a hash table that maps parameter names to values. The system provides functions for setting and getting parameters:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `NewConnectParams()` | Creates new parameter container | Initializes hash table and strings |
| `FreeConnectParams()` | Destroys parameter container | Cleans up all allocated memory |
| `SetConnectString()` | Parses connection string | Handles name=value pairs separated by semicolons |
| `GetConnectParam()` | Retrieves parameter value | Supports INI file lookup fallback |
| `DumpParams()` | Debug output of all parameters | Useful for troubleshooting connections |

**Sources:** [src/odbc/connectparams.c:60-105](), [src/odbc/connectparams.c:186-201]()

## Connection String Processing

MdbTools processes ODBC connection strings by parsing semicolon-separated name=value pairs. The parsing logic handles whitespace trimming, parameter replacement, and maintains parameter history.

### Connection String Format

Connection strings follow standard ODBC format with support for common Microsoft Access parameters:

```
DSN=myaccess;DBQ=/path/to/database.mdb;UID=user;PWD=pass;DRIVER=mdbtools
```

### Parsing Algorithm

```mermaid
flowchart TD
    START["SetConnectString() called"]
    COPY["Copy connection string"]
    PARSE["Find '=' separator"]
    
    EXTRACT_NAME["Extract parameter name"]
    EXTRACT_VALUE["Extract parameter value"]
    TRIM["Trim whitespace"]
    
    CHECK_EXISTS{"Parameter exists?"}
    REMOVE["Remove old value"]
    INSERT["Insert new value"]
    
    NEXT_PARAM{"More parameters?"}
    END["Processing complete"]
    
    START --> COPY
    COPY --> PARSE
    PARSE --> EXTRACT_NAME
    EXTRACT_NAME --> EXTRACT_VALUE
    EXTRACT_VALUE --> TRIM
    TRIM --> CHECK_EXISTS
    CHECK_EXISTS -->|Yes| REMOVE
    CHECK_EXISTS -->|No| INSERT
    REMOVE --> INSERT
    INSERT --> NEXT_PARAM
    NEXT_PARAM -->|Yes| PARSE
    NEXT_PARAM -->|No| END
```

The parsing algorithm ensures that duplicate parameters are properly replaced and memory is managed correctly through the GLib hash table interface.

**Sources:** [src/odbc/connectparams.c:111-180]()

## DSN and DBQ Handling

MdbTools supports two primary methods for specifying database files: Data Source Names (DSN) and Direct Database Queries (DBQ). Both methods are extracted from connection strings using specialized parsing functions.

### DSN Extraction

The `ExtractDSN()` function locates and extracts DSN information from connection strings:

```mermaid
graph LR
    subgraph "DSN Processing"
        CONN_STR["Connection String"]
        FIND_DSN["strcasestr('DSN')"]
        FIND_EQUALS["strchr('=')"]
        SKIP_SPACE["Skip whitespace"]
        SPLIT["g_strsplit(';')"]
        STORE["Store in dsnName"]
    end
    
    CONN_STR --> FIND_DSN
    FIND_DSN --> FIND_EQUALS
    FIND_EQUALS --> SKIP_SPACE
    SKIP_SPACE --> SPLIT
    SPLIT --> STORE
```

### DBQ Extraction

Similarly, `ExtractDBQ()` handles direct database file path specification:

```mermaid
graph LR
    subgraph "DBQ Processing"
        CONN_STR2["Connection String"]
        FIND_DBQ["strcasestr('DBQ')"]
        FIND_EQUALS2["strchr('=')"]
        SKIP_SPACE2["Skip whitespace"]
        SPLIT2["g_strsplit(';')"]
        STORE2["Store in dsnName"]
    end
    
    CONN_STR2 --> FIND_DBQ
    FIND_DBQ --> FIND_EQUALS2
    FIND_EQUALS2 --> SKIP_SPACE2
    SKIP_SPACE2 --> SPLIT2
    SPLIT2 --> STORE2
```

Both functions use case-insensitive searching and handle parameter separation correctly, storing the result in the `ConnectParams` structure for later use.

**Sources:** [src/odbc/connectparams.c:207-269]()

## Library Configuration Options

MdbTools provides global configuration through the `MDBOPTS` environment variable, which controls debugging output and feature toggles. This system complements the ODBC connection parameters by providing library-wide settings.

### MDBOPTS Environment Variable

The options system supports colon-separated option names:

| Option | Purpose | Notes |
|--------|---------|-------|
| `use_index` | Enable index usage | Requires libmswstr library |
| `no_memo` | Deprecated option | No longer functional |
| `debug_like` | Debug LIKE operations | Part of debug system |
| `debug_write` | Debug write operations | Part of debug system |
| `debug_usage` | Debug memory usage | Part of debug system |
| `debug_ole` | Debug OLE objects | Part of debug system |
| `debug_row` | Debug row operations | Part of debug system |
| `debug_props` | Debug property handling | Part of debug system |
| `debug_all` | Enable all debug options | Convenience option |

### Option Processing Flow

```mermaid
flowchart TD
    ACCESS["mdb_debug() or mdb_get_option() called"]
    CHECK_LOADED{"Options loaded?"}
    LOAD["load_options()"]
    GET_ENV["getenv('MDBOPTS')"]
    
    TOKENIZE["strtok_r(s, ':')"]
    MATCH["Match option name"]
    SET_FLAG["Set option flag"]
    NEXT_TOKEN{"More tokens?"}
    
    MARK_LOADED["Set optset = 1"]
    RETURN["Return option value"]
    
    ACCESS --> CHECK_LOADED
    CHECK_LOADED -->|No| LOAD
    CHECK_LOADED -->|Yes| RETURN
    
    LOAD --> GET_ENV
    GET_ENV --> TOKENIZE
    TOKENIZE --> MATCH
    MATCH --> SET_FLAG
    SET_FLAG --> NEXT_TOKEN
    NEXT_TOKEN -->|Yes| TOKENIZE
    NEXT_TOKEN -->|No| MARK_LOADED
    MARK_LOADED --> RETURN
```

The options are stored in a thread-local static variable and loaded once per thread when first accessed.

**Sources:** [src/libmdb/options.c:48-86](), [src/libmdb/options.c:87-92]()

## Architecture Overview

The connection management system integrates ODBC-specific parameter handling with global library configuration:

```mermaid
graph TB
    subgraph "Client Application Layer"
        APP["ODBC Client Application"]
        CONN_STR["Connection String"]
        DSN_FILE["odbc.ini / .odbc.ini"]
    end
    
    subgraph "MdbTools ODBC Driver"
        ODBC_ENTRY["SQLConnect / SQLDriverConnect"]
        CONN_PARAMS["ConnectParams Structure"]
        PARAM_PARSER["SetConnectString()"]
        DSN_EXTRACTOR["ExtractDSN() / ExtractDBQ()"]
        PARAM_LOOKUP["GetConnectParam()"]
    end
    
    subgraph "Library Configuration"
        ENV_VAR["MDBOPTS Environment"]
        OPT_LOADER["load_options()"]
        OPT_STORAGE["Thread-local opts variable"]
        DEBUG_SYSTEM["mdb_debug()"]
    end
    
    subgraph "Core MDB Library"
        MDB_OPEN["mdb_open()"]
        MDB_FILE["MDB File Access"]
    end
    
    APP --> CONN_STR
    CONN_STR --> ODBC_ENTRY
    DSN_FILE --> PARAM_LOOKUP
    
    ODBC_ENTRY --> CONN_PARAMS
    CONN_PARAMS --> PARAM_PARSER
    PARAM_PARSER --> DSN_EXTRACTOR
    
    ENV_VAR --> OPT_LOADER
    OPT_LOADER --> OPT_STORAGE
    OPT_STORAGE --> DEBUG_SYSTEM
    
    DSN_EXTRACTOR --> MDB_OPEN
    MDB_OPEN --> MDB_FILE
```

This architecture separates concerns between ODBC-specific connection parameter management and global library configuration, while providing a unified interface for database access.

**Sources:** [src/odbc/connectparams.c:1-300](), [src/libmdb/options.c:1-93]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [include/mdbfakeglib.h](include/mdbfakeglib.h)
- [include/mdbprivate.h](include/mdbprivate.h)
- [src/libmdb/fakeglib.c](src/libmdb/fakeglib.c)
- [src/libmdb/rc4.c](src/libmdb/rc4.c)

</details>



This document provides an overview of MdbTools' internal architecture and development practices for developers who want to contribute to or extend the project. It covers the key internal systems, codebase organization, and architectural decisions that shape how MdbTools is structured.

For detailed development environment setup and coding standards, see [Development Environment Setup](#7.1). For deep dives into specific internal APIs and implementation details, see [Internal APIs and Implementation Details](#7.2).

## Development Architecture Overview

MdbTools is designed with a layered architecture that separates public APIs from internal implementation details. The system includes several key internal components that handle cross-platform compatibility, memory management, and low-level database operations.

### Internal Component Architecture

```mermaid
graph TD
    subgraph "Public APIs"
        LIBMDB_API["libmdb Public API<br/>mdbtools.h"]
        LIBMDBSQL_API["libmdbsql Public API<br/>mdbsqltools.h"]
        ODBC_API["ODBC Standard API<br/>SQL_* functions"]
    end
    
    subgraph "Internal Infrastructure"
        MDBPRIVATE["mdbprivate.h<br/>Internal APIs<br/>• mdbi_rc4()<br/>• mdbi_register_backend2()"]
        FAKEGLIB["mdbfakeglib<br/>GLib Compatibility<br/>• GString, GHashTable<br/>• GPtrArray, GList<br/>• GOption parsing"]
        BACKENDS["Backend System<br/>Database abstraction<br/>• Oracle, PostgreSQL<br/>• MySQL, SQLite"]
    end
    
    subgraph "Core Implementation"
        FILE_IO["File I/O Layer<br/>• Page reading/writing<br/>• Format detection<br/>• Encryption handling"]
        SCHEMA_MGT["Schema Management<br/>• Catalog parsing<br/>• Column definitions<br/>• Index structures"]
        DATA_ACCESS["Data Access<br/>• Row reading/writing<br/>• Type conversion<br/>• Search operations"]
    end
    
    subgraph "Platform Adaptation"
        ICONV_COMPAT["Character Encoding<br/>iconv integration<br/>• wcstombs_l fallback<br/>• UTF-8 conversion"]
        LOCALE_SUPPORT["Locale Support<br/>• Character sets<br/>• Code page mapping<br/>• Regional formats"]
    end
    
    %% API Dependencies
    LIBMDB_API --> MDBPRIVATE
    LIBMDBSQL_API --> LIBMDB_API
    ODBC_API --> LIBMDBSQL_API
    
    %% Internal Dependencies
    MDBPRIVATE --> FAKEGLIB
    FAKEGLIB --> ICONV_COMPAT
    FAKEGLIB --> LOCALE_SUPPORT
    
    %% Core Dependencies
    FILE_IO --> MDBPRIVATE
    SCHEMA_MGT --> FILE_IO
    DATA_ACCESS --> SCHEMA_MGT
    BACKENDS --> DATA_ACCESS
```

Sources: [include/mdbprivate.h:1-52](), [src/libmdb/fakeglib.c:1-617](), [include/mdbfakeglib.h:1-194]()

## Key Internal Systems

### GLib Compatibility Layer

MdbTools includes a comprehensive GLib compatibility layer implemented in `mdbfakeglib` that provides essential data structures and utilities when GLib is not available on the target system.

```mermaid
graph TB
    subgraph "GLib Compatibility Components"
        GSTRING["GString<br/>String manipulation<br/>• g_string_new()<br/>• g_string_append()<br/>• g_string_free()"]
        
        GHASH["GHashTable<br/>Key-value storage<br/>• g_hash_table_new()<br/>• g_hash_table_lookup()<br/>• g_hash_table_insert()"]
        
        GPTR["GPtrArray<br/>Dynamic arrays<br/>• g_ptr_array_new()<br/>• g_ptr_array_add()<br/>• g_ptr_array_sort()"]
        
        GLIST["GList<br/>Linked lists<br/>• g_list_append()<br/>• g_list_remove()<br/>• g_list_free()"]
        
        GOPTION["GOption<br/>Command-line parsing<br/>• g_option_context_new()<br/>• g_option_context_parse()"]
        
        GCONV["Character Conversion<br/>• g_locale_to_utf8()<br/>• g_utf8_strdown()<br/>• g_unichar_to_utf8()"]
    end
    
    subgraph "Implementation Strategy"
        SIMPLE_IMPL["Simple Implementations<br/>Linear search in arrays<br/>Standard library usage"]
        FALLBACK_CONV["Conversion Fallbacks<br/>wcstombs_l for locale<br/>Manual UTF-8 encoding"]
    end
    
    GHASH --> SIMPLE_IMPL
    GPTR --> SIMPLE_IMPL
    GCONV --> FALLBACK_CONV
```

The fake GLib implementation provides simplified versions of essential GLib data structures using standard C library functions. Hash tables are implemented as linear arrays, and character conversion uses either `iconv` when available or manual `wcstombs_l` fallbacks.

Sources: [src/libmdb/fakeglib.c:296-374](), [src/libmdb/fakeglib.c:376-420](), [src/libmdb/fakeglib.c:225-294]()

### Internal vs Public APIs

MdbTools maintains a clear separation between public APIs exposed to applications and internal APIs used within the library itself.

| API Level | Header File | Purpose | Example Functions |
|-----------|-------------|---------|-------------------|
| Public | `mdbtools.h` | Application interface | `mdb_open()`, `mdb_read_table()`, `mdb_fetch_row()` |
| Internal | `mdbprivate.h` | Library internals | `mdbi_rc4()`, `mdbi_register_backend2()` |
| GLib Compat | `mdbfakeglib.h` | Cross-platform utilities | `g_string_new()`, `g_hash_table_lookup()` |

Internal functions use the `mdbi_` prefix to distinguish them from public `mdb_` functions. This convention prevents namespace pollution and makes it clear which functions are part of the stable public API.

Sources: [include/mdbprivate.h:24-46](), [include/mdbfakeglib.h:109-193]()

### Encryption and Security

MdbTools includes RC4 encryption support for reading password-protected Access databases. The encryption functionality is encapsulated in internal APIs to avoid exposing cryptographic details to application developers.

```mermaid
graph LR
    ENCRYPTED_DATA["Encrypted MDB Data"] --> RC4_DECRYPT["mdbi_rc4()<br/>RC4 decryption<br/>• Key setup<br/>• Stream cipher<br/>• In-place operation"]
    RC4_DECRYPT --> PLAINTEXT_DATA["Decrypted Pages"]
    
    subgraph "RC4 Implementation"
        RC4_KEY["RC4_KEY structure<br/>• state[256]<br/>• x, y counters"]
        RC4_SET_KEY["RC4_set_key()<br/>Key scheduling"]
        RC4_CRYPT["RC4()<br/>Encryption/Decryption"]
    end
    
    RC4_DECRYPT --> RC4_KEY
    RC4_KEY --> RC4_SET_KEY
    RC4_SET_KEY --> RC4_CRYPT
```

The RC4 implementation uses a standard key scheduling algorithm and stream cipher approach. The `mdbi_rc4()` function provides a simple interface that handles both encryption and decryption using the same algorithm.

Sources: [src/libmdb/rc4.c:21-85](), [include/mdbprivate.h:33]()

## Codebase Organization

The MdbTools source code is organized into distinct directories based on functionality and target audience.

### Source Tree Structure

```mermaid
graph TD
    ROOT["mdbtools/"] --> SRC["src/"]
    ROOT --> INCLUDE["include/"]
    ROOT --> TESTS["tests/"]
    ROOT --> DOCS["doc/"]
    
    SRC --> LIBMDB["libmdb/<br/>Core MDB access<br/>• File I/O<br/>• Schema parsing<br/>• Data operations"]
    
    SRC --> LIBMDBSQL["libmdbsql/<br/>SQL engine<br/>• Parser (lex/yacc)<br/>• Query execution<br/>• Search arguments"]
    
    SRC --> ODBC["odbc/<br/>ODBC driver<br/>• SQL_* functions<br/>• Handle management<br/>• Unicode support"]
    
    SRC --> UTIL["util/<br/>Command-line tools<br/>• mdb-export<br/>• mdb-schema<br/>• mdb-tables"]
    
    INCLUDE --> PUBLIC_H["Public headers<br/>• mdbtools.h<br/>• mdbsqltools.h"]
    INCLUDE --> PRIVATE_H["Internal headers<br/>• mdbprivate.h<br/>• mdbfakeglib.h"]
    
    LIBMDB --> FAKEGLIB_C["fakeglib.c<br/>GLib compatibility"]
    LIBMDB --> RC4_C["rc4.c<br/>Encryption support"]
    LIBMDB --> CORE_FILES["Core implementation<br/>• catalog.c<br/>• data.c<br/>• file.c"]
```

Each directory serves a specific role in the overall architecture:

- `src/libmdb/`: Core database access functionality, including the GLib compatibility layer
- `src/libmdbsql/`: SQL parsing and query execution engine
- `src/odbc/`: ODBC driver implementation
- `src/util/`: Command-line utilities built on top of the libraries
- `include/`: Public and private header files defining APIs

Sources: [src/libmdb/fakeglib.c:1](), [src/libmdb/rc4.c:1](), [include/mdbprivate.h:1]()

## Development Workflow Overview

Contributing to MdbTools involves understanding both the public API design principles and the internal implementation patterns. The project follows these key architectural principles:

1. **Layered Architecture**: Public APIs provide stable interfaces while internal APIs can evolve
2. **Cross-Platform Compatibility**: The GLib compatibility layer ensures portability
3. **Minimal Dependencies**: Core functionality works with just standard C libraries
4. **Modular Design**: Libraries can be used independently based on application needs

The build system automatically detects available dependencies and configures the appropriate compatibility layers. When GLib is unavailable, the fake GLib implementation provides equivalent functionality using standard C library functions.

For detailed information about setting up a development environment and following coding standards, see [Development Environment Setup](#7.1). For specific implementation details and internal API documentation, see [Internal APIs and Implementation Details](#7.2).

Sources: [src/libmdb/fakeglib.c:21-44](), [include/mdbprivate.h:24-28](), [HACKING:1-6]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)

</details>



## Purpose and Scope

This document covers setting up a development environment for contributing to MdbTools, including prerequisites, build configuration, testing setup, and development workflows. For information about build system configuration options, see [Configuration Options](#5.1). For details about internal APIs and implementation specifics, see [Internal APIs and Implementation Details](#7.2).

## Prerequisites and Dependencies

MdbTools uses the GNU Autotools build system and has several optional dependencies that affect which components can be built and tested.

### Required Dependencies

| Component | Purpose | Notes |
|-----------|---------|-------|
| autoconf | Build system generation | Required for building from git |
| automake | Makefile generation | Required for building from git |
| libtool | Shared library support | Required for building from git |
| make | Build execution | GNU Make recommended |
| C compiler | Compilation | GCC or Clang |

### Optional Dependencies

| Component | Purpose | Enables |
|-----------|---------|---------|
| flex | Lexical analysis | SQL engine (`libmdbsql`) |
| bison ≥3.0 | Parser generation | SQL engine (`libmdbsql`) |
| GLib ≥2.68 | Data structures | Enhanced functionality |
| iconv | Character encoding | Unicode support |
| unixODBC/iODBC | ODBC support | ODBC driver |
| GNU Readline | Interactive input | Enhanced `mdb-sql` shell |

### Development Build Configuration

The following diagram shows the build system's dependency resolution and component generation:

```mermaid
flowchart TD
    subgraph "Source Control"
        REPO["git repository"]
        AUTOGEN["autogen.sh"]
    end
    
    subgraph "Build Configuration"
        CONFIGURE_AC["configure.ac"]
        MAKEFILE_AM["Makefile.am files"]
        CONFIGURE_SCRIPT["./configure"]
    end
    
    subgraph "Dependency Detection"
        FLEX_CHECK["flex detection"]
        BISON_CHECK["bison >=3.0 detection"]
        GLIB_CHECK["GLib >=2.68 detection"]
        ICONV_CHECK["iconv detection"]
        ODBC_CHECK["ODBC libraries detection"]
    end
    
    subgraph "Feature Flags"
        SQL_ENABLE["--enable-sql"]
        ODBC_ENABLE["--enable-odbc"]
        GLIB_DISABLE["--disable-glib"]
    end
    
    subgraph "Generated Components"
        LIBMDB["libmdb.so"]
        LIBMDBSQL["libmdbsql.so"]
        LIBMDBODBC["libmdbodbc.so"]
        UTILITIES["mdb-* utilities"]
    end
    
    REPO --> AUTOGEN
    AUTOGEN --> CONFIGURE_SCRIPT
    CONFIGURE_AC --> CONFIGURE_SCRIPT
    MAKEFILE_AM --> CONFIGURE_SCRIPT
    
    CONFIGURE_SCRIPT --> FLEX_CHECK
    CONFIGURE_SCRIPT --> BISON_CHECK
    CONFIGURE_SCRIPT --> GLIB_CHECK
    CONFIGURE_SCRIPT --> ICONV_CHECK
    CONFIGURE_SCRIPT --> ODBC_CHECK
    
    SQL_ENABLE --> FLEX_CHECK
    SQL_ENABLE --> BISON_CHECK
    ODBC_ENABLE --> ODBC_CHECK
    GLIB_DISABLE --> GLIB_CHECK
    
    FLEX_CHECK --> LIBMDBSQL
    BISON_CHECK --> LIBMDBSQL
    GLIB_CHECK --> LIBMDB
    ICONV_CHECK --> LIBMDB
    ODBC_CHECK --> LIBMDBODBC
    
    LIBMDB --> UTILITIES
    LIBMDBSQL --> UTILITIES
```

Sources: [HACKING:1-6]()

## Getting the Source Code

### Clone Repository

```bash
git clone https://github.com/mdbtools/mdbtools.git
cd mdbtools
```

### Initialize Build System

For development builds from git, the autotools configuration must be generated:

```bash
./autogen.sh
```

This script runs the autotools chain to generate the `configure` script from `configure.ac` and process all `Makefile.am` files.

## Development Build Configuration

### Basic Development Build

```bash
./configure --enable-sql --enable-odbc --enable-debug
make
```

### Common Development Configure Options

| Option | Purpose | Development Impact |
|--------|---------|-------------------|
| `--enable-debug` | Debug symbols and assertions | Required for debugging |
| `--enable-sql` | Build SQL engine | Enables `libmdbsql` and `mdb-sql` |
| `--enable-odbc` | Build ODBC driver | Enables ODBC testing |
| `--disable-glib` | Use internal GLib replacement | Tests fallback implementation |
| `--prefix=/usr/local` | Install location | For system testing |

### Fallback Component Testing

MdbTools includes fallback implementations that can be tested by disabling external dependencies:

```mermaid
graph LR
    subgraph "External Dependencies"
        GLIB["GLib"]
        ICONV["iconv"]
        ODBC_LIBS["ODBC Libraries"]
    end
    
    subgraph "Fallback Implementations"
        FAKEGLIB["mdbfakeglib"]
        LOCALE_CONV["wcstombs_l fallback"]
        NO_ODBC["No ODBC driver"]
    end
    
    subgraph "Configuration Flags"
        DISABLE_GLIB["--disable-glib"]
        NO_ICONV["No iconv found"]
        NO_ODBC_FLAG["--disable-odbc"]
    end
    
    DISABLE_GLIB --> FAKEGLIB
    NO_ICONV --> LOCALE_CONV
    NO_ODBC_FLAG --> NO_ODBC
    
    GLIB -.-> FAKEGLIB
    ICONV -.-> LOCALE_CONV
    ODBC_LIBS -.-> NO_ODBC
```

Sources: [HACKING:1-6]()

## Testing Setup

### Running Tests

```bash
make check
```

### Test Categories

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Unit tests | `src/libmdb/tests/` | Core library functionality |
| SQL tests | `src/sql/tests/` | SQL engine validation |
| ODBC tests | `src/odbc/tests/` | ODBC driver compliance |
| Integration tests | `tests/` | End-to-end workflows |

### Test Database Files

MdbTools testing requires sample MDB files to validate functionality across different JET versions:

- JET3 format databases
- JET4 format databases  
- ACE format databases (Office 2007+)

## Development Workflow

### Code Organization

The following diagram maps development activities to source code locations:

```mermaid
graph TB
    subgraph "Core Library Development"
        LIBMDB_SRC["src/libmdb/"]
        MDB_H["include/mdbtools.h"]
        BACKEND_SRC["src/backends/"]
    end
    
    subgraph "SQL Engine Development"
        SQL_SRC["src/sql/"]
        LEX_FILE["src/sql/mdb-sql.l"]
        YACC_FILE["src/sql/mdb-sql.y"]
    end
    
    subgraph "ODBC Driver Development"
        ODBC_SRC["src/odbc/"]
        ODBC_H["include/mdbodbc.h"]
        UNICODE_SRC["src/odbc/unicode/"]
    end
    
    subgraph "Utilities Development"
        UTIL_SRC["src/util/"]
        EXPORT_C["src/util/mdb-export.c"]
        SCHEMA_C["src/util/mdb-schema.c"]
    end
    
    subgraph "Build System Maintenance"
        CONFIGURE_AC["configure.ac"]
        MAKEFILES["*/Makefile.am"]
        M4_MACROS["m4/"]
    end
    
    subgraph "Documentation"
        HACKING_MD["HACKING.md"]
        MAN_PAGES["man/"]
        README["README.md"]
    end
```

Sources: [HACKING:1-6]()

### Coding Standards

- Follow GNU coding style for C code
- Use consistent indentation (spaces vs tabs as per existing code)
- Include appropriate header comments
- Add test cases for new functionality
- Update man pages for utility changes

### Memory Management

MdbTools uses several memory management patterns:

- GLib memory functions when GLib is available
- Fallback to standard `malloc`/`free` via `mdbfakeglib`
- Proper cleanup in error paths
- Reference counting for shared structures

### Debugging Setup

For development debugging:

```bash
./configure --enable-debug --enable-sql --enable-odbc
make
gdb ./src/util/mdb-export database.mdb table_name
```

## Contributing Guidelines

### Before Contributing

1. Check existing issues and pull requests
2. Set up development environment as described above
3. Run full test suite: `make check`
4. Review coding standards in existing codebase

### Patch Submission

1. Create feature branch from master
2. Make focused, logical commits
3. Include tests for new functionality
4. Update documentation as needed
5. Submit pull request with clear description

### Areas for Contribution

| Component | Common Tasks |
|-----------|--------------|
| Core library | New data type support, performance improvements |
| SQL engine | Query optimization, additional SQL features |
| ODBC driver | Standards compliance, Unicode improvements |
| Utilities | New export formats, enhanced options |
| Testing | Cross-platform validation, edge case coverage |

Sources: [HACKING:1-6]()

---

# Page: Internal APIs and Implementation Details

# Internal APIs and Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mdbfakeglib.h](include/mdbfakeglib.h)
- [include/mdbprivate.h](include/mdbprivate.h)
- [src/libmdb/fakeglib.c](src/libmdb/fakeglib.c)
- [src/libmdb/rc4.c](src/libmdb/rc4.c)
- [src/libmdb/stats.c](src/libmdb/stats.c)

</details>



This document covers the internal APIs, implementation details, and subsystems that are used within MdbTools but are not part of the public API. This includes the GLib compatibility layer, private internal functions, encryption implementation, and internal data structures. For information about the public APIs and core data structures, see [System Architecture](#2). For build system configuration that controls these internal features, see [Configuration Options](#5.1).

## GLib Compatibility Layer

MdbTools can optionally use a custom GLib replacement called "fakeglib" when the full GLib library is not available or desired. This compatibility layer provides essential GLib data structures and functions with a minimal implementation.

### Core Data Structures

The fakeglib implementation provides lightweight versions of key GLib types:

```mermaid
graph TD
    subgraph "GLib Compatibility Types"
        GSTRING["GString<br/>• char *str<br/>• size_t len<br/>• size_t allocated_len"]
        GPTRARRAY["GPtrArray<br/>• void **pdata<br/>• guint len"]
        GHASHTABLE["GHashTable<br/>• GEqualFunc compare<br/>• GPtrArray *array"]
        GLIST["GList<br/>• gpointer data<br/>• GList *next<br/>• GList *prev"]
    end
    
    subgraph "Supporting Types"
        GERROR["GError<br/>• GQuark domain<br/>• gint code<br/>• gchar *message"]
        GOPTION["GOptionContext<br/>• const char *desc<br/>• const GOptionEntry *entries"]
    end
    
    subgraph "Implementation Details"
        MYNODE["MyNode (internal)<br/>• char *key<br/>• void *value"]
        QSORT["qsort() backing<br/>for array sorting"]
        GETOPT["getopt_long() backing<br/>for option parsing"]
    end
    
    GHASHTABLE --> GPTRARRAY
    GHASHTABLE --> MYNODE
    GPTRARRAY --> QSORT
    GOPTION --> GETOPT
```

Sources: [src/libmdb/fakeglib.c:21-617](), [include/mdbfakeglib.h:21-194]()

### String and Memory Functions

The compatibility layer implements essential string manipulation and memory management functions:

| Function Category | Key Functions | Implementation Notes |
|------------------|---------------|---------------------|
| String Duplication | `g_strdup`, `g_strndup`, `g_memdup` | Direct malloc/memcpy wrappers |
| String Manipulation | `g_strconcat`, `g_strsplit`, `g_strdelimit` | Custom implementations using variadic args |
| Format/Print | `g_strdup_printf`, `g_printerr` | Uses `vasprintf` or `vasnprintf` |
| UTF-8 Conversion | `g_locale_to_utf8`, `g_utf8_strdown` | Custom UTF-8 encoding logic |

Sources: [src/libmdb/fakeglib.c:40-295]()

### Hash Table Implementation

The fake GLib hash table uses a simple linear array backend rather than a true hash table:

```mermaid
graph TD
    subgraph "GHashTable Structure"
        TABLE["GHashTable"]
        COMPARE["GEqualFunc compare"]
        ARRAY["GPtrArray *array"]
    end
    
    subgraph "Node Storage"
        NODE1["MyNode[0]<br/>key: 'table1'<br/>value: ptr"]
        NODE2["MyNode[1]<br/>key: 'table2'<br/>value: ptr"]
        NODEN["MyNode[n]<br/>key: 'tableN'<br/>value: ptr"]
    end
    
    subgraph "Operations"
        LOOKUP["g_hash_table_lookup<br/>Linear search O(n)"]
        INSERT["g_hash_table_insert<br/>Append to array"]
        REMOVE["g_hash_table_remove<br/>Shift elements"]
    end
    
    TABLE --> COMPARE
    TABLE --> ARRAY
    ARRAY --> NODE1
    ARRAY --> NODE2
    ARRAY --> NODEN
    
    LOOKUP --> COMPARE
    INSERT --> ARRAY
    REMOVE --> ARRAY
```

Sources: [src/libmdb/fakeglib.c:296-374]()

### Option Parsing System

The GOption compatibility layer wraps standard `getopt_long()` functionality:

```mermaid
graph TD
    subgraph "Option Processing Flow"
        CONTEXT["GOptionContext<br/>desc + entries[]"]
        ENTRIES["GOptionEntry[]<br/>long_name, short_name<br/>arg_type, arg_data"]
        BUILD["Build getopt structures<br/>struct option[]<br/>char short_opts[]"]
        PARSE["getopt_long() loop<br/>Parse arguments"]
        ASSIGN["Assign values to<br/>arg_data pointers"]
    end
    
    subgraph "Argument Types"
        NONE["G_OPTION_ARG_NONE<br/>Boolean flags"]
        INT["G_OPTION_ARG_INT<br/>strtol() conversion"]
        STRING["G_OPTION_ARG_STRING<br/>UTF-8 conversion"]
        FILENAME["G_OPTION_ARG_FILENAME<br/>Direct string copy"]
    end
    
    CONTEXT --> ENTRIES
    ENTRIES --> BUILD
    BUILD --> PARSE
    PARSE --> ASSIGN
    
    ASSIGN --> NONE
    ASSIGN --> INT
    ASSIGN --> STRING
    ASSIGN --> FILENAME
```

Sources: [src/libmdb/fakeglib.c:469-617]()

## Private Internal Functions

MdbTools uses a naming convention where functions prefixed with `mdbi_` are internal-only and not exported to calling applications.

### Internal Function Categories

```mermaid
graph TD
    subgraph "Private API Namespace"
        MDBI["mdbi_* functions<br/>Internal use only"]
        MDB["mdb_* functions<br/>Public API"]
    end
    
    subgraph "Key Internal Functions"
        RC4["mdbi_rc4()<br/>Encryption/Decryption"]
        BACKEND["mdbi_register_backend2()<br/>Backend Registration"]
    end
    
    subgraph "Usage Context"
        CRYPTO["Database Encryption<br/>Password-protected MDBs"]
        BACKENDS["SQL Backend System<br/>Oracle, PostgreSQL, etc."]
    end
    
    MDBI --> RC4
    MDBI --> BACKEND
    
    RC4 --> CRYPTO
    BACKEND --> BACKENDS
```

Sources: [include/mdbprivate.h:24-51]()

### Backend Registration Function

The `mdbi_register_backend2` function is a complex internal API for registering SQL database backends:

| Parameter Category | Parameters | Purpose |
|-------------------|------------|---------|
| Core | `mdb`, `backend_name`, `capabilities` | Basic backend identification |
| Type Mapping | `backend_type`, `type_shortdate`, `type_autonum` | Data type conversions |
| SQL Formatting | `short_now`, `long_now`, `date_fmt`, `shortdate_fmt` | Date/time formatting |
| DDL Statements | `create_table_statement`, `drop_statement`, `constraint_not_empty_statement` | SQL DDL generation |
| Comment Support | `column_comment_statement`, `table_comment_statement` | Metadata handling |
| Function Pointers | `quote_schema_name`, `normalise_case` | Custom formatting functions |

Sources: [include/mdbprivate.h:34-45]()

## Encryption Implementation

MdbTools includes an internal RC4 implementation for handling password-protected Access databases.

### RC4 Algorithm Structure

```mermaid
graph TD
    subgraph "RC4 Key Scheduling"
        KEYDATA["Key Data<br/>unsigned char *key<br/>guint32 key_len"]
        STATE["RC4_KEY state<br/>unsigned char state[256]<br/>unsigned char x, y"]
        INIT["RC4_set_key()<br/>Initialize state array<br/>Key-dependent permutation"]
    end
    
    subgraph "RC4 Stream Cipher"
        BUFFER["Input Buffer<br/>unsigned char *buf<br/>guint32 buf_len"]
        ENCRYPT["RC4()<br/>Generate keystream<br/>XOR with buffer"]
        OUTPUT["Modified Buffer<br/>In-place encryption"]
    end
    
    subgraph "Public Interface"
        MDBI_RC4["mdbi_rc4()<br/>Public internal API"]
    end
    
    KEYDATA --> INIT
    INIT --> STATE
    STATE --> ENCRYPT
    BUFFER --> ENCRYPT
    ENCRYPT --> OUTPUT
    
    MDBI_RC4 --> INIT
    MDBI_RC4 --> ENCRYPT
```

Sources: [src/libmdb/rc4.c:21-85]()

### RC4 Implementation Details

The RC4 implementation uses several key characteristics:

- **In-place operation**: Encryption and decryption modify the buffer directly
- **State preservation**: The RC4_KEY structure maintains cipher state between calls
- **Byte swapping macro**: `swap_byte(x,y)` macro for efficient state permutation
- **Modular arithmetic**: All operations use modulo 256 for byte-level operations

The algorithm follows the standard RC4 specification with key scheduling and pseudo-random generation phases.

Sources: [src/libmdb/rc4.c:28-85]()

## Statistics Collection System

MdbTools includes an internal statistics collection system for performance monitoring and debugging.

### Statistics Architecture

```mermaid
graph TD
    subgraph "Statistics Control"
        STATS_ON["mdb_stats_on()<br/>Enable collection<br/>Allocate MdbStatistics"]
        STATS_OFF["mdb_stats_off()<br/>Disable collection<br/>Preserve data"]
        STATS_DUMP["mdb_dump_stats()<br/>Output to stdout"]
    end
    
    subgraph "MdbStatistics Structure"
        COLLECT["gboolean collect<br/>Collection flag"]
        PG_READS["gulong pg_reads<br/>Physical page reads"]
        OTHER["... other metrics"]
    end
    
    subgraph "Integration Points"
        MDBHANDLE["MdbHandle->stats<br/>Pointer to statistics"]
        PAGE_READ["Page read operations<br/>Increment counters"]
        CLEANUP["mdb_close()<br/>Free statistics"]
    end
    
    STATS_ON --> COLLECT
    STATS_OFF --> COLLECT
    STATS_DUMP --> PG_READS
    
    MDBHANDLE --> COLLECT
    MDBHANDLE --> PG_READS
    PAGE_READ --> PG_READS
    CLEANUP --> MDBHANDLE
```

Sources: [src/libmdb/stats.c:21-68]()

### Statistics Usage Pattern

The statistics system follows a simple lifecycle:

1. **Initialization**: `mdb_stats_on()` allocates and enables collection
2. **Collection**: File operations automatically increment counters when `collect` flag is true
3. **Reporting**: `mdb_dump_stats()` outputs current metrics to stdout
4. **Cleanup**: Statistics are automatically freed when the MdbHandle is closed

The system uses lazy allocation - statistics structures are only created when explicitly enabled.

Sources: [src/libmdb/stats.c:32-68]()

## Internal Memory Management

### Allocation Patterns

MdbTools uses several memory management patterns throughout the internal implementation:

| Pattern | Functions | Usage |
|---------|-----------|-------|
| GLib-style | `g_malloc0`, `g_free`, `g_realloc` | When GLib compatibility is needed |
| Standard C | `malloc`, `calloc`, `free` | Direct allocation in fakeglib |
| String duplication | `g_strdup`, `g_memdup` | Safe string copying with allocation |
| Variadic allocation | `g_strconcat`, `g_strdup_printf` | Dynamic string building |

### Error Handling Conventions

Internal functions use several error handling patterns:

- **GError structures**: For functions that need detailed error reporting
- **NULL returns**: Simple failure indication for allocation functions  
- **Boolean returns**: Success/failure flags for operations
- **Early returns**: `g_return_val_if_fail` macro for parameter validation

Sources: [src/libmdb/fakeglib.c:40-617](), [include/mdbfakeglib.h:113-128]()