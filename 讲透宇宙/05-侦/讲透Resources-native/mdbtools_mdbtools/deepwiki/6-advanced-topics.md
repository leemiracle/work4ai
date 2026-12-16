<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 6 Advanced Topics · fetched 2026-11-16 -->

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

