<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 2 System Architecture · fetched 2026-11-16 -->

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

